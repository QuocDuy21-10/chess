import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { NodeIO, type Primitive, type Texture } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { getBounds } from '@gltf-transform/functions';
import { CIV_IDS, DEFAULT_CIV, type CivId } from '@chess/shared/civs';
import type { PieceSymbol } from 'chess.js';
import { MeshoptDecoder } from 'meshoptimizer';
import sharp from 'sharp';
import { expect, test } from 'vitest';
import { STATUE } from '../scene/courtyardLayout';
import { CIVS, civ, pickOpponent, type PieceModel } from './index';

// scripts/caddy-headers.ts caches /models/* as immutable for a year, so a changed model gets a new name:
// <piece>-<n>.glb for the medieval set, <civ>/<piece>-<n>.glb for the others.
const PUBLIC = fileURLToPath(new URL('../../public', import.meta.url));
const NAMES: Record<PieceSymbol, string> = { p: 'pawn', n: 'knight', b: 'bishop', r: 'rook', q: 'queen', k: 'king' };
const KB = 1024;
const folder = (id: CivId) => (id === DEFAULT_CIV ? '/models/' : `/models/${id}/`);

/** The JSON chunk of a binary glTF file: the scene description, without the binary buffers. */
function glbJson(file: Buffer): { animations?: { name?: string }[] } {
  if (file.readUInt32LE(0) !== 0x46546c67) throw new Error('not a binary glTF file');
  if (file.readUInt32LE(16) !== 0x4e4f534a) throw new Error('the first chunk is not JSON');
  return JSON.parse(file.toString('utf8', 20, 20 + file.readUInt32LE(12)));
}

/** A minimal binary glTF file holding `json`, to test the reader. */
function glb(json: object): Buffer {
  const text = Buffer.from(JSON.stringify(json));
  const chunk = Buffer.concat([text, Buffer.alloc((4 - (text.length % 4)) % 4, 0x20)]);
  const header = Buffer.alloc(20);
  header.writeUInt32LE(0x46546c67, 0); // "glTF"
  header.writeUInt32LE(2, 4);
  header.writeUInt32LE(20 + chunk.length, 8);
  header.writeUInt32LE(chunk.length, 12);
  header.writeUInt32LE(0x4e4f534a, 16); // "JSON"
  return Buffer.concat([header, chunk]);
}

const listed = CIV_IDS.flatMap((id) =>
  (Object.entries(CIVS[id].models) as [PieceSymbol, PieceModel][]).map(([type, model]) => ({ id, type, ...model })),
);
const dir = `${PUBLIC}/models`;
const onDisk = existsSync(dir)
  ? (readdirSync(dir, { recursive: true }) as string[]).filter((file) => file.endsWith('.glb'))
  : [];

test('glbJson reads the JSON chunk of a binary glTF file', () => {
  expect(glbJson(glb({ animations: [{ name: 'Walk' }] })).animations?.[0].name).toBe('Walk');
  expect(() => glbJson(Buffer.from('not a model, just text'))).toThrow('not a binary glTF file');
});

test('every civilization has a name, six models, six heights and its music', () => {
  for (const id of CIV_IDS) {
    const { name, models, height, music } = CIVS[id];
    expect(name.en && name.vi, id).toBeTruthy();
    expect(Object.keys(models).sort(), id).toEqual(['b', 'k', 'n', 'p', 'q', 'r']);
    for (const type of Object.keys(NAMES) as PieceSymbol[]) expect(height[type], `${id} ${type}`).toBeGreaterThan(0);
    expect(existsSync(PUBLIC + music), music).toBe(true);
  }
});

test('every listed model is on disk under its versioned name, and every model on disk is listed', () => {
  for (const { id, type, url } of listed) {
    expect(url).toMatch(new RegExp(`^${folder(id)}${NAMES[type]}-\\d+\\.glb$`));
    expect(existsSync(PUBLIC + url), url).toBe(true);
  }
  const scenery = [STATUE.slice('/models/'.length)]; // drawn by a courtyard half, not a piece: no clips or team colour
  expect([...onDisk].sort()).toEqual([...listed.map(({ url }) => url.slice('/models/'.length)), ...scenery].sort());
});

test('models stay small: 600 KB each, 3.5 MB per civilization (a game loads two)', () => {
  for (const id of CIV_IDS) {
    const sizes = listed.filter((model) => model.id === id).map(({ url }) => statSync(PUBLIC + url).size);
    sizes.forEach((size) => expect(size, id).toBeLessThanOrEqual(600 * KB));
    expect(sizes.reduce((sum, size) => sum + size, 0), id).toBeLessThanOrEqual(3.5 * KB * KB);
  }
});

test('the terracotta statue stays small too', () => {
  expect(statSync(PUBLIC + STATUE).size).toBeLessThanOrEqual(600 * KB);
});

test('every listed clip is an animation in its file', () => {
  for (const { url, clips } of listed) {
    const names = (glbJson(readFileSync(PUBLIC + url)).animations ?? []).map((animation) => animation.name);
    for (const name of Object.values(clips)) expect(names, `${url} has no clip named ${name}`).toContain(name);
  }
});

test('every model is a character: its clips include the hit', () => {
  for (const { url, clips } of listed) expect(clips.hit, url).toBe('hit');
});

/** A glTF reader that understands the meshopt compression `npm run models` applies. */
async function reader() {
  await MeshoptDecoder.ready;
  return new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
}

/** The share of a primitive's triangles painted magenta, which GlbPiece.tsx replaces with the team's colour. */
async function teamShare(primitive: Primitive, pixels: Map<Texture, { data: Buffer; width: number; height: number }>) {
  const texture = primitive.getMaterial()?.getBaseColorTexture();
  const uv = primitive.getAttribute('TEXCOORD_0');
  const indices = primitive.getIndices();
  if (!texture || !uv || !indices) return 0;
  let image = pixels.get(texture);
  if (!image) {
    const { data, info } = await sharp(texture.getImage()!).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
    pixels.set(texture, (image = { data, width: info.width, height: info.height }));
  }
  const linear = (byte: number) => (byte / 255) ** 2.2; // near enough to sRGB decoding for a threshold
  let keyed = 0;
  for (let i = 0; i < indices.getCount(); i += 3) {
    const corners = [0, 1, 2].map((k) => uv.getElement(indices.getScalar(i + k), []));
    const [x, y] = [0, 1].map((axis) => (corners[0][axis] + corners[1][axis] + corners[2][axis]) / 3);
    const at = (Math.floor(y * image.height) * image.width + Math.floor(x * image.width)) * 4;
    const [r, g, b] = [0, 1, 2].map((channel) => linear(image.data[at + channel]));
    if (Math.min(r, b) - g > 0.25) keyed++;
  }
  return keyed / (indices.getCount() / 3);
}

test('every model fits its square at its height: at most 1.15 wide and 1.6 deep', async () => {
  const io = await reader();
  const over: string[] = [];
  for (const { id, type, url } of listed) {
    const { min, max } = getBounds((await io.read(PUBLIC + url)).getRoot().listScenes()[0]);
    const scale = CIVS[id].height[type] / (max[1] - min[1]); // GlbPiece.tsx scales a model to its height the same way
    const [wide, deep] = [(max[0] - min[0]) * scale, (max[2] - min[2]) * scale];
    if (wide > 1.15 || deep > 1.6) over.push(`${url}: ${wide.toFixed(2)} wide, ${deep.toFixed(2)} deep`);
  }
  expect(over, 'these would stand on their neighbours').toEqual([]);
});

test('every model wears its team colour: one whole garment of it', async () => {
  const io = await reader();
  const without: string[] = [];
  for (const { url } of listed) {
    const pixels = new Map<Texture, { data: Buffer; width: number; height: number }>();
    const primitives = (await io.read(PUBLIC + url)).getRoot().listMeshes().flatMap((mesh) => mesh.listPrimitives());
    const shares = await Promise.all(primitives.map((primitive) => teamShare(primitive, pixels)));
    if (Math.max(...shares) < 0.9) without.push(url);
  }
  expect(without, 'both teams would see the same colours on these').toEqual([]);
});

test('an unknown civilization falls back to the default one', () => {
  expect(civ('atlantis')).toBe(CIVS[DEFAULT_CIV]);
  expect(civ('constructor')).toBe(CIVS[DEFAULT_CIV]);
  expect(civ(DEFAULT_CIV)).toBe(CIVS[DEFAULT_CIV]);
});

test("the computer's civilization differs from the player's whenever another exists", () => {
  const ids = ['medieval', 'egypt', 'china'] as const;
  for (const roll of [0, 0.4, 0.99]) expect(pickOpponent('egypt', ids, () => roll)).not.toBe('egypt');
  expect(pickOpponent('egypt', ids, () => 0)).toBe('medieval');
  expect(pickOpponent('egypt', ids, () => 0.99)).toBe('china');
  expect(pickOpponent('medieval', ['medieval'] as const)).toBe('medieval');
});
