# Civilizations Framework Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Let the game field a civilization per army (pieces, courtyard half, music), shipping with only today's medieval set so production looks unchanged.

**Architecture:** Civilization ids live in `packages/shared` so the server can validate them; the web keeps a data registry (`apps/web/src/civs`) of each civilization's models, heights, name and music, plus a map of courtyard-half components (`scene/halves.ts`). The game store holds `armies: Record<Color, CivId>`, set when a game starts (lobby pickers, the computer's random draw, or the server's room state); pieces, courtyard halves and music read it. Audio plays one looping track per civilization in play and crossfades to the one in focus.

**Tech Stack:** Next 16.4, React 19.3, @react-three/fiber 9 + drei 10, zustand 5, chess.js, socket.io 4, Vitest 5 (node environment), Playwright 1.64. No new dependency.

**Spec:** `docs/superpowers/specs/2026-11-30-civilizations-framework-design.md` (research: `docs/research/2026-11-30-civilizations-research.md`)

## Deviations from the spec (simplifications, same behaviour)

- The courtyard half is not a field of `Civ`: `scene/halves.ts` maps each `CivId` to its component, so the registry in
  `civs/index.ts` holds data only and its node-environment test never imports React Three Fiber.
- One audio function, `setMusic(urls, focus)`, does both jobs the spec gives `setMusic` and `focusMusic`: called again
  with the same tracks it only moves the focus.

## Global Constraints

- No new dependency anywhere.
- `CIV_IDS` stays `['medieval']` in this plan. With one civilization, production behaviour is unchanged: no picker, one track (`/audio/music.mp3`), today's courtyard. The existing Playwright suite must pass **unchanged**.
- Accessible names the e2e suite uses stay exactly as they are ("Start", "Create room", "Play the computer", "Play online", …). New button names must not contain any of them.
- Every new string exists in both `en` and `vi` in `apps/web/src/ui/i18n.ts` (the `Strings` type enforces it).
- Files in `packages/shared` and `apps/server` use `.ts` import specifiers and erasable TypeScript only: the server runs TypeScript directly on Node 22.
- Model files are cached as immutable for a year (`apps/web/scripts/caddy-headers.ts`): never change a `.glb` in place; this plan adds none.
- Nothing persisted on the server changes: no schema, migration or game-record change (so the NestJS/TypeORM database gate does not apply; this server uses Drizzle and is untouched at the data layer).
- Commands run from the repo root. Web Vitest (`net/online.test.ts`) and server Vitest (`app.test.ts`) need Postgres: start Docker (`open -a Docker`), then `npm run db:up -w @chess/server`. E2E needs Node 22 first on `PATH` (`export PATH=~/.nvm/versions/node/v22.23.2/bin:$PATH`), a fresh `npm run build`, and ports 3000/3001 free.
- Every task ends green on: `npm run lint && npm run typecheck && npm test`.

---

## File map

| File | Change | Responsibility |
|---|---|---|
| `packages/shared/src/civs.ts` | create | `CIV_IDS`, `CivId`, `DEFAULT_CIV`, `isCivId` |
| `packages/shared/src/civs.test.ts` | create | the id list's invariants |
| `packages/shared/package.json` | modify | export `./civs` |
| `packages/shared/src/protocol.ts` | modify | `Player.civ`; `civ` in `create`/`join` payloads |
| `apps/server/src/rooms.ts` (+ test) | modify | the civilization stored per seat and shown in state |
| `apps/server/src/game.ts`, `app.test.ts` | modify | validate `civ`; missing means the default |
| `apps/web/src/civs/index.ts` | create | `Civ`, `Clips`, `CIVS`, `civ()`, `pickOpponent()` (replaces `scene/pieces/models.ts`) |
| `apps/web/src/civs/civs.test.ts` | create (moved from `scene/pieces/models.test.ts`) | every civilization's files, clips, colours, budget |
| `apps/web/src/civs/music.ts` (+ test) | create | `musicFor()`: which civilizations' tracks play and which is heard |
| `apps/web/src/state/settings.ts` (+ test) | modify | `civ`, `otherCiv` |
| `apps/web/src/state/store.ts` (+ test) | modify | `armies`, `nearAndFar()`, the lobby preview |
| `apps/web/src/engine/computer.ts` | modify | the computer's army: `pickOpponent()` |
| `apps/web/src/scene/Piece.tsx`, `pieces/GlbPiece.tsx`, `Scene.tsx` | modify | pieces and preloading per army |
| `apps/web/src/scene/courtyardLayout.ts` (+ test) | modify | `ownHalf()` |
| `apps/web/src/scene/MedievalHalf.tsx` | create | today's courtyard scenery, one half |
| `apps/web/src/scene/halves.ts` | create | `HALVES: Record<CivId, Half>` |
| `apps/web/src/scene/Courtyard.tsx` | modify | shared part, two halves, the seam |
| `apps/web/src/audio/audio.ts` (+ test) | modify | `setMusic(urls, focus)`: several tracks, crossfade |
| `apps/web/src/ui/Game.tsx` | modify | music follows the game; the invite link |
| `apps/web/src/net/online.ts` (+ test) | modify | send `civ`; `armies` from the room state; `invite` |
| `apps/web/src/ui/lobby/CivPicker.tsx` | create | the picker, hidden with one civilization |
| `apps/web/src/ui/MainMenu.tsx`, `lobby/ComputerPanel.tsx`, `lobby/OnlinePanel.tsx`, `ui/i18n.ts` | modify | pickers in the three panels; Join room |
| `apps/web/scripts/caddy-headers.ts` | modify | comment points at the moved test |

---

### Task 0: Branch

**Files:** none changed.

- [ ] **Step 1: Keep the spike off this branch.** The working tree may still hold the pilot pawn from branch `spike/realistic-pawn` (`apps/web/scripts/blender/spike_egypt_pawn.py`, `apps/web/public/models/pawn-eg-spike.glb`, an edit to `apps/web/src/scene/pieces/models.ts`). Ask the owner, then either commit those three paths on `spike/realistic-pawn` or stash them:

```bash
git stash push --include-untracked -m spike apps/web/scripts/blender/spike_egypt_pawn.py apps/web/public/models/pawn-eg-spike.glb apps/web/src/scene/pieces/models.ts
```

- [ ] **Step 2: Branch from the up-to-date main and commit the design documents**

```bash
git fetch origin
git switch -c civilizations-framework origin/main
git add docs/research/2026-11-30-civilizations-research.md docs/superpowers/specs/2026-11-30-civilizations-framework-design.md docs/superpowers/plans/2026-11-30-civilizations-framework.md
git commit -m "docs: research civilizations; spec and plan the framework"
```

Expected: `git status --short` prints nothing.

---

### Task 1: Shared civilization ids

**Files:**
- Create: `packages/shared/src/civs.ts`
- Test: `packages/shared/src/civs.test.ts`
- Modify: `packages/shared/package.json` (exports)

**Interfaces:**
- Produces: `CIV_IDS: readonly ['medieval']`, `type CivId = 'medieval'`, `DEFAULT_CIV: CivId`, `isCivId(value: unknown): value is CivId`, importable as `@chess/shared/civs`.

- [ ] **Step 1: Write the failing test** — `packages/shared/src/civs.test.ts`:

```ts
import { expect, test } from 'vitest';
import { CIV_IDS, DEFAULT_CIV, isCivId } from './civs.ts';

test('the default is a shipped civilization, and ids are unique', () => {
  expect(CIV_IDS).toContain(DEFAULT_CIV);
  expect(new Set(CIV_IDS).size).toBe(CIV_IDS.length);
});

test('isCivId accepts the shipped ids and nothing else', () => {
  for (const id of CIV_IDS) expect(isCivId(id)).toBe(true);
  for (const value of ['atlantis', '', 'MEDIEVAL', 'constructor', 1, null, undefined, {}]) {
    expect(isCivId(value), String(value)).toBe(false);
  }
});
```

- [ ] **Step 2: Run it to see it fail**

Run: `npm test -w @chess/shared -- src/civs.test.ts`
Expected: FAIL, cannot resolve `./civs.ts`.

- [ ] **Step 3: Implement** — `packages/shared/src/civs.ts`:

```ts
// The civilizations a game can field. Both the browser and the game server import this file.
// A civilization joins CIV_IDS in the same pull request as its models, music and courtyard half,
// so every id listed here works.

export const CIV_IDS = ['medieval'] as const;
export type CivId = (typeof CIV_IDS)[number];
export const DEFAULT_CIV: CivId = 'medieval';

/** True for the id of a civilization this build ships. */
export const isCivId = (value: unknown): value is CivId => (CIV_IDS as readonly unknown[]).includes(value);
```

In `packages/shared/package.json`, add the export (keep the others):

```json
  "exports": {
    "./account": "./src/account.ts",
    "./civs": "./src/civs.ts",
    "./protocol": "./src/protocol.ts",
    "./result": "./src/result.ts",
    "./testing": "./src/testing/games.ts"
  },
```

- [ ] **Step 4: Run it to see it pass**

Run: `npm test -w @chess/shared -- src/civs.test.ts && npm run typecheck -w @chess/shared`
Expected: PASS, no type errors.

- [ ] **Step 5: Commit**

```bash
git add packages/shared/src/civs.ts packages/shared/src/civs.test.ts packages/shared/package.json
git commit -m "feat(shared): the civilization ids both ends agree on"
```

---

### Task 2: The web registry, holding today's set

Moves `scene/pieces/models.ts` into `apps/web/src/civs/index.ts` and its test into `civs/civs.test.ts`. Behaviour is unchanged: every piece still uses the medieval set.

**Files:**
- Create: `apps/web/src/civs/index.ts`
- Create: `apps/web/src/civs/civs.test.ts` (from `apps/web/src/scene/pieces/models.test.ts`)
- Delete: `apps/web/src/scene/pieces/models.ts`, `apps/web/src/scene/pieces/models.test.ts`
- Modify: `apps/web/src/scene/pieces/GlbPiece.tsx`, `apps/web/src/scene/Piece.tsx`, `apps/web/src/scene/Scene.tsx`, `apps/web/scripts/caddy-headers.ts` (comment)

**Interfaces:**
- Consumes: `CIV_IDS`, `CivId`, `DEFAULT_CIV` from `@chess/shared/civs`.
- Produces:
  - `interface Clips { idle: string; walk: string; attack: string; hit: string; die: string }`
  - `interface PieceModel { url: string; clips: Clips }`
  - `interface Civ { name: Record<Lang, string>; models: Record<PieceSymbol, PieceModel>; height: Record<PieceSymbol, number>; music: string }`
  - `CIVS: Record<CivId, Civ>`
  - `civ(id: string): Civ` (unknown ids give `CIVS[DEFAULT_CIV]`)
  - `pickOpponent<T extends string>(mine: T, ids: readonly T[], random?: () => number): T`
  - `GlbPiece` props become `{ model: PieceModel; height: number; color: string; ref }`.

- [ ] **Step 1: Move the test and make it cover every civilization** — `git mv apps/web/src/scene/pieces/models.test.ts apps/web/src/civs/civs.test.ts`, then replace its header and the `listed`/budget parts so the file reads:

```ts
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { NodeIO, type Primitive, type Texture } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { CIV_IDS, DEFAULT_CIV, type CivId } from '@chess/shared/civs';
import type { PieceSymbol } from 'chess.js';
import { MeshoptDecoder } from 'meshoptimizer';
import sharp from 'sharp';
import { expect, test } from 'vitest';
import { CIVS, civ, pickOpponent, type PieceModel } from './index';

// scripts/caddy-headers.ts caches /models/* as immutable for a year, so a changed model gets a new name:
// <piece>-<n>.glb for the medieval set, <civ>/<piece>-<n>.glb for the others.
const PUBLIC = fileURLToPath(new URL('../../public', import.meta.url));
const NAMES: Record<PieceSymbol, string> = { p: 'pawn', n: 'knight', b: 'bishop', r: 'rook', q: 'queen', k: 'king' };
const KB = 1024;
const folder = (id: CivId) => (id === DEFAULT_CIV ? '/models/' : `/models/${id}/`);

// (glbJson and glb stay exactly as they were in models.test.ts)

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
  expect([...onDisk].sort()).toEqual(listed.map(({ url }) => url.slice('/models/'.length)).sort());
});

test('models stay small: 600 KB each, 3.5 MB per civilization (a game loads two)', () => {
  for (const id of CIV_IDS) {
    const sizes = listed.filter((model) => model.id === id).map(({ url }) => statSync(PUBLIC + url).size);
    sizes.forEach((size) => expect(size, id).toBeLessThanOrEqual(600 * KB));
    expect(sizes.reduce((sum, size) => sum + size, 0), id).toBeLessThanOrEqual(3.5 * KB * KB);
  }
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

// (teamShare stays exactly as it was)

test('every model wears its team colour: one whole garment of it', async () => {
  await MeshoptDecoder.ready;
  const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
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
```

Keep `glbJson`, `glb` and `teamShare` byte for byte from the old file where the comments say so.

- [ ] **Step 2: Run it to see it fail**

Run: `npm test -w @chess/web -- src/civs/civs.test.ts`
Expected: FAIL, cannot resolve `./index` (no `src/civs/index.ts` yet).

- [ ] **Step 3: Implement the registry** — `apps/web/src/civs/index.ts`:

```ts
import { CIV_IDS, DEFAULT_CIV, type CivId } from '@chess/shared/civs';
import type { PieceSymbol } from 'chess.js';
import type { Lang } from '@/state/settings';

/** Animation names in a model's file, one for each pose the actor plays. */
export interface Clips {
  idle: string;
  walk: string;
  attack: string;
  hit: string;
  die: string;
}

export interface PieceModel {
  url: string;
  clips: Clips;
}

/** One civilization: its six pieces, their heights, its name in the lobby and its music. */
export interface Civ {
  name: Record<Lang, string>;
  models: Record<PieceSymbol, PieceModel>;
  height: Record<PieceSymbol, number>; // a model is scaled to this height, in squares
  music: string; // a looping mp3
}

// scripts/blender/living_pieces.py names every model's clips the same way.
const CLIPS: Clips = { idle: 'idle', walk: 'walk', attack: 'attack', hit: 'hit', die: 'die' };

export const CIVS: Record<CivId, Civ> = {
  medieval: {
    name: { en: 'Medieval Europe', vi: 'Châu Âu trung cổ' },
    models: {
      p: { url: '/models/pawn-5.glb', clips: CLIPS },
      n: { url: '/models/knight-5.glb', clips: CLIPS },
      b: { url: '/models/bishop-6.glb', clips: CLIPS },
      r: { url: '/models/rook-4.glb', clips: CLIPS },
      q: { url: '/models/queen-5.glb', clips: CLIPS },
      k: { url: '/models/king-6.glb', clips: CLIPS },
    },
    height: { p: 0.9, n: 1.2, b: 1.25, r: 1.3, q: 1.4, k: 1.55 },
    music: '/audio/music.mp3',
  },
};

/** The civilization `id` names; the default one for an id this build does not know (a newer server's). */
export const civ = (id: string): Civ => (Object.hasOwn(CIVS, id) ? CIVS[id as CivId] : CIVS[DEFAULT_CIV]);

/** The computer's civilization: any other than the player's, or the player's own when no other exists. */
export function pickOpponent<T extends string>(mine: T, ids: readonly T[], random: () => number = Math.random): T {
  const others = ids.filter((id) => id !== mine);
  return others.length ? others[Math.floor(random() * others.length)] : mine;
}

export { CIV_IDS, DEFAULT_CIV };
```

Copy the URLs and heights from the current `scene/pieces/models.ts` before deleting it; if they differ from the ones above, the file on `origin/main` wins.

- [ ] **Step 4: Point the scene at the registry and delete `models.ts`**

`apps/web/src/scene/pieces/GlbPiece.tsx`: replace `import { HEIGHT, MODELS, type Clips } from './models';` with `import type { Clips, PieceModel } from '@/civs';`, and change the component's head and its two uses of `HEIGHT[type]`:

```tsx
/** A piece drawn from its .glb model. Faces +z, like the built-in models. */
export function GlbPiece({ model: entry, height, color, ref }: PieceModelProps & { model: PieceModel; height: number }) {
  const gltf = useGLTF(entry.url, false, true);
  const root = useRef<Group>(null!);
  const size = useMemo(() => fit(gltf.scene, height), [gltf.scene, height]);
```

and at the bottom:

```tsx
      <mesh visible={false} position={[0, height / 2, 0]}>
        <cylinderGeometry args={[0.35, 0.35, height, 8]} />
      </mesh>
```

Remove the now unused `PieceSymbol` import from `GlbPiece.tsx` if nothing else uses it. `Clips` is still used by `animate()`.

`apps/web/src/scene/Piece.tsx`: replace `import { MODELS } from './pieces/models';` with `import { civ, DEFAULT_CIV } from '@/civs';`, and the model block with (every type now has a model; `ModelBoundary` still falls back to the built one):

```tsx
  const Built = BUILT[piece.type];
  const color = TEAM[piece.color];
  const built = <Built ref={rig} color={color} />;
  const army = civ(DEFAULT_CIV);
```

```tsx
      <group ref={model}>
        <ModelBoundary fallback={built}>
          <Suspense fallback={built}>
            <GlbPiece model={army.models[piece.type]} height={army.height[piece.type]} ref={rig} color={color} />
          </Suspense>
        </ModelBoundary>
      </group>
```

`apps/web/src/scene/Scene.tsx`: replace `import { MODELS } from './pieces/models';` with `import { civ, DEFAULT_CIV } from '@/civs';` and the preload line with:

```ts
// The default set is fetched as soon as the scene's code loads, so the pieces swap during the opening camera descent.
for (const { url } of Object.values(civ(DEFAULT_CIV).models)) useGLTF.preload(url, false, true);
```

`apps/web/scripts/caddy-headers.ts`: in the comment that names `src/scene/pieces/models.test.ts`, write `src/civs/civs.test.ts` instead.

Then: `git rm apps/web/src/scene/pieces/models.ts` and confirm nothing imports it: `grep -rn "pieces/models" apps/web` prints nothing.

- [ ] **Step 5: Run the tests and type check**

Run: `npm test -w @chess/web -- src/civs && npm run typecheck -w @chess/web && npm run lint -w @chess/web`
Expected: PASS (the team-colour test reads the six real models, as before).

- [ ] **Step 6: Commit**

```bash
git add -A apps/web/src/civs apps/web/src/scene apps/web/scripts/caddy-headers.ts
git commit -m "refactor(web): a civilization registry holding today's piece set"
```

---

### Task 3: The player's civilizations in Settings

**Files:**
- Modify: `apps/web/src/state/settings.ts`
- Test: `apps/web/src/state/settings.test.ts`

**Interfaces:**
- Consumes: `CivId`, `DEFAULT_CIV`, `isCivId` from `@chess/shared/civs`.
- Produces: `useSettings` values `civ: CivId` (the player's, every mode) and `otherCiv: CivId` (the other army on one device).

- [ ] **Step 1: Write the failing test** — in `settings.test.ts`, add the two fields to `DEFAULTS`:

```ts
const DEFAULTS = {
  lang: 'en',
  side: 'w',
  musicVolume: 1,
  sfxVolume: 1,
  muted: false,
  computerLevel: 'easy',
  computerMinutes: 0,
  reduceMotion: false,
  civ: 'medieval',
  otherCiv: 'medieval',
} as const;
```

and a test:

```ts
test('civilizations are kept when shipped, and fall back to the default otherwise', () => {
  expect(sanitize({ civ: 'medieval', otherCiv: 'medieval' })).toMatchObject({ civ: 'medieval', otherCiv: 'medieval' });
  expect(sanitize({ civ: 'atlantis', otherCiv: 3 })).toMatchObject({ civ: 'medieval', otherCiv: 'medieval' });
});
```

- [ ] **Step 2: Run it to see it fail**

Run: `npm test -w @chess/web -- src/state/settings.test.ts`
Expected: FAIL: `sanitize(undefined)` lacks `civ` and `otherCiv`.

- [ ] **Step 3: Implement** — in `settings.ts`: `import { DEFAULT_CIV, isCivId, type CivId } from '@chess/shared/civs';`, then add to `interface Values`:

```ts
  civ: CivId; // the player's civilization, in every mode
  otherCiv: CivId; // the other army's, for two players on one device
```

to the object `sanitize` returns:

```ts
    civ: isCivId(s.civ) ? s.civ : DEFAULT_CIV,
    otherCiv: isCivId(s.otherCiv) ? s.otherCiv : DEFAULT_CIV,
```

and to the store's initial values:

```ts
      civ: DEFAULT_CIV,
      otherCiv: DEFAULT_CIV,
```

- [ ] **Step 4: Run it to see it pass**

Run: `npm test -w @chess/web -- src/state/settings.test.ts && npm run typecheck -w @chess/web`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add apps/web/src/state/settings.ts apps/web/src/state/settings.test.ts
git commit -m "feat(web): remember the player's civilization and the other army's"
```

---

### Task 4: Armies in the game store, for each mode

**Files:**
- Modify: `apps/web/src/state/store.ts`, `apps/web/src/engine/computer.ts`, `apps/web/src/ui/MainMenu.tsx`
- Test: `apps/web/src/state/store.test.ts`

**Interfaces:**
- Consumes: `useSettings` (`side`, `civ`, `otherCiv`) from Task 3; `pickOpponent`, `CIV_IDS` from `@/civs` (Task 2).
- Produces: `useGame` state `armies: Record<Color, CivId>`; `nearAndFar(side: Color, near: CivId, far: CivId): Record<Color, CivId>`.

- [ ] **Step 1: Write the failing test** — append to `store.test.ts` (add `import type { CivId } from '@chess/shared/civs';` and `import { useSettings } from './settings';`, and import `nearAndFar` from `./store`):

```ts
test('nearAndFar puts the near civilization on the side nearest the player', () => {
  const [near, far] = ['near', 'far'] as CivId[];
  expect(nearAndFar('w', near, far)).toEqual({ w: 'near', b: 'far' });
  expect(nearAndFar('b', near, far)).toEqual({ w: 'far', b: 'near' });
});

test('before a local game moves, the board previews the pickers; after, and through a new game, the armies stay', async () => {
  const id = (name: string) => name as CivId; // made-up ids: the store copies whatever the settings hold
  useSettings.setState({ side: 'b', civ: id('mine'), otherCiv: id('theirs') });
  expect(game().armies).toEqual({ w: 'theirs', b: 'mine' });

  await play('e4');
  useSettings.setState({ civ: id('changed') });
  expect(game().armies).toEqual({ w: 'theirs', b: 'mine' });

  game().newGame();
  expect(game().armies).toEqual({ w: 'theirs', b: 'mine' });
  useSettings.setState({ side: 'w', civ: id('medieval'), otherCiv: id('medieval') }); // back to the defaults
});

test('a game against the computer or online is never overwritten by the pickers', () => {
  useGame.setState({ mode: 'computer', armies: { w: 'medieval', b: 'medieval' } });
  useSettings.setState({ otherCiv: 'x' as CivId });
  expect(game().armies).toEqual({ w: 'medieval', b: 'medieval' });
  useSettings.setState({ otherCiv: 'medieval' });
});
```

- [ ] **Step 2: Run it to see it fail**

Run: `npm test -w @chess/web -- src/state/store.test.ts`
Expected: FAIL: `nearAndFar` is not exported; `armies` is undefined.

- [ ] **Step 3: Implement** — `store.ts`. Imports:

```ts
import { DEFAULT_CIV, type CivId } from '@chess/shared/civs';
import { useSettings } from './settings';
```

In `interface GameState`, after `mode`:

```ts
  armies: Record<Color, CivId>; // each army's civilization, set when a game starts and kept for the whole game
```

In the store's initial state, after `mode: 'local',`:

```ts
  armies: { w: DEFAULT_CIV, b: DEFAULT_CIV },
```

`fresh()` stays without `armies`, so `newGame()` keeps them. After the `useGame` definition, add:

```ts
/** The armies when `near` stands nearest the player, on `side`, and `far` across the board. */
export const nearAndFar = (side: Color, near: CivId, far: CivId): Record<Color, CivId> =>
  side === 'w' ? { w: near, b: far } : { w: far, b: near };

// In the lobby, before a local game has moved, the board previews the civilizations picked there.
// A game in progress, against the computer or online, keeps the armies it started with.
useSettings.subscribe((s) => {
  const { mode, history, result, armies } = useGame.getState();
  if (mode !== 'local' || history.length > 0 || result) return;
  const next = nearAndFar(s.side, s.civ, s.otherCiv);
  if (next.w !== armies.w || next.b !== armies.b) useGame.setState({ armies: next });
});
```

`apps/web/src/engine/computer.ts` — in `start`, read the player's civilization and set both armies (add `import { CIV_IDS, pickOpponent } from '@/civs';` and `import { nearAndFar } from '@/state/store';` to the existing store import):

```ts
      const { computerLevel: level, computerMinutes: minutes, side, civ: mine } = useSettings.getState();
      engine = next;
      set({ active: true, level, minutes, error: null });
      // Nothing to send: the store's phase stops the player's clock. A function keeps `isLocked` open.
      useGame.setState({ mode: 'computer', seat: side, send: () => {}, armies: nearAndFar(side, mine, pickOpponent(mine, CIV_IDS)) });
```

`apps/web/src/ui/MainMenu.tsx` — `twoPlayers()` sets the armies from the pickers before the board resets (add `import { useSettings } from '@/state/settings';` next to the existing `prefersReducedMotion` import, and `nearAndFar` to the store import):

```ts
  /** A two-player game. Leaving the computer resets the board by itself. */
  function twoPlayers() {
    const { side, civ, otherCiv } = useSettings.getState();
    useGame.setState({ armies: nearAndFar(side, civ, otherCiv) });
    if (computerOn) stopComputer();
    else newGame();
    onPlay();
  }
```

- [ ] **Step 4: Run it to see it pass**

Run: `npm test -w @chess/web -- src/state src/engine && npm run typecheck -w @chess/web`
Expected: PASS (the computer tests keep passing: with one civilization both armies are `medieval`).

- [ ] **Step 5: Commit**

```bash
git add apps/web/src/state apps/web/src/engine/computer.ts apps/web/src/ui/MainMenu.tsx
git commit -m "feat(web): each game holds its two armies' civilizations"
```

---

### Task 5: Pieces and preloading follow the armies

**Files:**
- Modify: `apps/web/src/scene/Piece.tsx`, `apps/web/src/scene/Scene.tsx`

**Interfaces:**
- Consumes: `useGame` `armies` (Task 4), `civ()` (Task 2).

- [ ] **Step 1: Pieces read their army.** In `Piece.tsx` add `useDeferredValue` to the React import, drop `DEFAULT_CIV` from the `@/civs` import, and replace `const army = civ(DEFAULT_CIV);` with:

```tsx
  const armyId = useGame((s) => s.armies[piece.color]);
  // Deferred: while a new set loads, React keeps showing the old one instead of the Suspense fallback.
  const army = civ(useDeferredValue(armyId));
```

- [ ] **Step 2: Preload the armies in play.** In `Scene.tsx`, keep the module-level preload of the default set and add a component that preloads whatever the armies become (add `useEffect` to the React import):

```tsx
/** Fetches the models of both armies' civilizations as soon as they are chosen, before the pieces ask for them. */
function PreloadArmies() {
  const w = useGame((s) => s.armies.w);
  const b = useGame((s) => s.armies.b);
  useEffect(() => {
    for (const id of new Set([w, b])) for (const { url } of Object.values(civ(id).models)) useGLTF.preload(url, false, true);
  }, [w, b]);
  return null;
}
```

and render `<PreloadArmies />` next to `<TweenTicker />` inside the `Canvas`.

- [ ] **Step 3: Type check, lint, and run the scene and store tests**

Run: `npm run typecheck -w @chess/web && npm run lint -w @chess/web && npm test -w @chess/web -- src/scene src/state`
Expected: PASS. No component test covers rendering here; Task 11 checks it in the browser.

- [ ] **Step 4: Commit**

```bash
git add apps/web/src/scene/Piece.tsx apps/web/src/scene/Scene.tsx
git commit -m "feat(web): pieces take their army's models, preloaded when chosen"
```

---

### Task 6: The split courtyard

**Files:**
- Modify: `apps/web/src/scene/courtyardLayout.ts`, `apps/web/src/scene/Courtyard.tsx`
- Create: `apps/web/src/scene/MedievalHalf.tsx`, `apps/web/src/scene/halves.ts`
- Test: `apps/web/src/scene/courtyardLayout.test.ts`

**Interfaces:**
- Consumes: `armies` (Task 4).
- Produces: `ownHalf<T extends { x: number; z: number }>(items: T[]): T[]`; `type Half = ComponentType<{ side: 1 | -1 }>`; `HALVES: Record<CivId, Half>`; `MedievalHalf: Half`.

- [ ] **Step 1: Write the failing test** — append to `courtyardLayout.test.ts` (import `ownHalf` too):

```ts
test('a half and its 180° turn draw every wall piece, tower and flagstone exactly once', () => {
  const R = 12;
  const key = ({ x, z }: { x: number; z: number }) => `${Math.round(x * 1000)},${Math.round(z * 1000)}`;
  const turn = ({ x, z }: { x: number; z: number }) => ({ x: -x, z: -z });
  for (const items of [ring(R, 32), ring(R, 64), ring(R, 4, Math.PI / 4), flagstones()]) {
    const half = ownHalf(items);
    const drawn = [...half, ...half.map(turn)].map(key);
    expect(new Set(drawn).size, 'drawn twice').toBe(drawn.length);
    expect(drawn.sort()).toEqual(items.map(key).sort());
  }
});
```

- [ ] **Step 2: Run it to see it fail**

Run: `npm test -w @chess/web -- src/scene/courtyardLayout.test.ts`
Expected: FAIL: `ownHalf` is not exported.

- [ ] **Step 3: Implement `ownHalf`** — append to `courtyardLayout.ts`:

```ts
const SEAM = 1e-6; // how close to the x axis a placement counts as lying on the seam

/**
 * The items one courtyard half draws: those on its side (+z), and of those on the seam only the ones at +x.
 * The other half is the same list turned 180° about y, so between them every item is drawn exactly once.
 */
export const ownHalf = <T extends { x: number; z: number }>(items: T[]): T[] =>
  items.filter(({ x, z }) => z > SEAM || (Math.abs(z) <= SEAM && x > 0));
```

Run the test again: PASS.

- [ ] **Step 4: Move today's scenery into `MedievalHalf.tsx`** — create `apps/web/src/scene/MedievalHalf.tsx`: cut `Flagstones`, `RingBoxes`, the towers, the braziers and the banners out of `Courtyard.tsx`, keeping each one's code, and restrict each list with `ownHalf`:

```tsx
import { useLayoutEffect, useRef } from 'react';
import { Color, Object3D, type InstancedMesh } from 'three';
import { Banner } from './Banner';
import { Brazier } from './Brazier';
import { flagstones, noRaycast, ownHalf, ring, type Placement } from './courtyardLayout';
import { COURTYARD, PALETTE, TEAM } from './theme';

const { floorY, wallRadius: R, wallHeight: H, merlonHeight: M } = COURTYARD;
const SLABS = ownHalf(flagstones());
const WALL = ownHalf(ring(R, 32));
const MERLONS = ownHalf(ring(R, 64));
const TOWERS = ownHalf(ring(R, 4, Math.PI / 4));
const BRAZIERS = ownHalf([{ x: 5, z: 5 }, { x: -5, z: 5 }, { x: 5, z: -5 }, { x: -5, z: -5 }]); // the top step's corners
const dummy = new Object3D();

// function Flagstones() { … }   moved unchanged from Courtyard.tsx
// function RingBoxes(…) { … }   moved unchanged from Courtyard.tsx

/** The castle's half of the courtyard, authored for the first army's side (+z); Courtyard turns it for the other. */
export function MedievalHalf({ side }: { side: 1 | -1 }) {
  return (
    <group>
      <Flagstones />
      <RingBoxes items={WALL} size={[2.45, H, 0.8]} y={floorY + H / 2} />
      <RingBoxes items={MERLONS} size={[0.55, M, 0.8]} y={floorY + H + M / 2} />
      {TOWERS.map(({ x, z }) => (
        <group key={`${x},${z}`} position={[x, floorY, z]}>
          <mesh position={[0, 2.1, 0]} raycast={noRaycast}>
            <cylinderGeometry args={[1.3, 1.4, 4.2, 16]} />
            <meshStandardMaterial color={PALETTE.stone} roughness={0.95} />
          </mesh>
          <mesh position={[0, 5.1, 0]} raycast={noRaycast}>
            <coneGeometry args={[1.65, 1.8, 16]} />
            <meshStandardMaterial color={PALETTE.roof} roughness={0.8} />
          </mesh>
        </group>
      ))}
      {BRAZIERS.map(({ x, z }) => (
        <Brazier key={`${x},${z}`} x={x} z={z} />
      ))}
      {/* the banner stands behind this half's army, in its colour */}
      <Banner color={TEAM[side === 1 ? 'w' : 'b']} side={1} />
    </group>
  );
}
```

`Flagstones` and `RingBoxes` move over byte for byte: `Flagstones` already reads the module's `SLABS`, now filtered.

`apps/web/src/scene/halves.ts`:

```ts
import type { CivId } from '@chess/shared/civs';
import type { ComponentType } from 'react';
import { MedievalHalf } from './MedievalHalf';

/** A civilization's half of the courtyard, authored for +z within the wall circle, floor at COURTYARD.floorY,
 *  never raycast and casting no shadows. `side` says which army stands before it (1: the first). */
export type Half = ComponentType<{ side: 1 | -1 }>;

export const HALVES: Record<CivId, Half> = { medieval: MedievalHalf };
```

- [ ] **Step 5: Rebuild `Courtyard.tsx` from the shared part, the two halves and the seam**

```tsx
import { DEFAULT_CIV, type CivId } from '@chess/shared/civs';
import { RoundedBox } from '@react-three/drei';
import { useGame } from '@/state/store';
import { DAIS_HALF, noRaycast } from './courtyardLayout';
import { HALVES } from './halves';
import { COURTYARD, PALETTE } from './theme';

const { floorY, wallRadius: R, wallHeight: H, merlonHeight: M } = COURTYARD;

/** The courtyard half of `id`'s civilization; the default civilization's for an id this build does not know. */
const half = (id: string) => (Object.hasOwn(HALVES, id) ? HALVES[id as CivId] : HALVES[DEFAULT_CIV]);

/** Where two civilizations' halves meet, left and right of the board: a strip of plain paving and a pillar at the wall. */
function Seam() {
  const length = R - DAIS_HALF;
  return (
    <>
      {[1, -1].map((s) => (
        <group key={s}>
          <mesh position={[s * (DAIS_HALF + length / 2), floorY + 0.03, 0]} receiveShadow raycast={noRaycast}>
            <boxGeometry args={[length, 0.06, 1]} />
            <meshStandardMaterial color={PALETTE.stoneDark} roughness={0.95} />
          </mesh>
          <mesh position={[s * R, floorY + (H + M + 0.6) / 2, 0]} raycast={noRaycast}>
            <cylinderGeometry args={[0.75, 0.85, H + M + 0.6, 12]} />
            <meshStandardMaterial color={PALETTE.stone} roughness={0.95} />
          </mesh>
        </group>
      ))}
    </>
  );
}

/** The courtyard around the board: a shared dais and ground, and behind each army its civilization's half.
 *  Nothing here takes a click or casts a shadow. */
export function Courtyard() {
  const w = useGame((s) => s.armies.w);
  const b = useGame((s) => s.armies.b);
  const White = half(w);
  const Black = half(b);
  return (
    <group>
      {/* the dais's two RoundedBox steps, the grout disc and the earth disc: unchanged from today */}
      <White side={1} />
      {/* turned, not mirrored, so normals and lettering stay right */}
      <group rotation-y={Math.PI}>
        <Black side={-1} />
      </group>
      {w !== b && <Seam />}
    </group>
  );
}
```

Paste today's dais, grout and earth meshes where the comment says, exactly as they are. Remove the imports `Courtyard.tsx` no longer uses (`Banner`, `Brazier`, `flagstones`, `ring`, `TEAM`, `Color`, `Object3D`, `InstancedMesh`, `useLayoutEffect`, `useRef`); lint fails on any left over.

- [ ] **Step 6: Type check, lint and test**

Run: `npm run typecheck -w @chess/web && npm run lint -w @chess/web && npm test -w @chess/web -- src/scene`
Expected: PASS.

- [ ] **Step 7: Look at it.** Start the dev server (`preview_start` with `chess-dev`, or `npm run dev`), open a two-player game and compare with `origin/main`: the courtyard must look the same (four towers, four braziers, two banners, a closed wall). The flagstones on the far side now repeat the near side's pattern turned around; nothing else changes. Stop the server.

- [ ] **Step 8: Commit**

```bash
git add apps/web/src/scene
git commit -m "feat(web): a courtyard of two halves, one per army's civilization"
```

---

### Task 7: Several music tracks, one in focus

**Files:**
- Modify: `apps/web/src/audio/audio.ts`
- Test: `apps/web/src/audio/audio.test.ts`

**Interfaces:**
- Produces: `setMusic(urls: string[], focus: string): void`. Until it is first called the music is `['/audio/music.mp3']`, so today's behaviour holds without it.

- [ ] **Step 1: Write the failing tests.** In `audio.test.ts`, give the fakes what a removed track needs, and record sources:

```ts
class FakeAudio {
  loop = false;
  src: string;
  paused = false;
  constructor(src: string) {
    this.src = src;
    created.push(this);
  }
  play() {
    return Promise.resolve();
  }
  pause() {
    this.paused = true;
  }
  removeAttribute(name: string) {
    if (name === 'src') this.src = '';
  }
}

const node = () => ({ connect: vi.fn(), disconnect: vi.fn(), start: vi.fn(), gain: { value: 1, setTargetAtTime: vi.fn() } });
const sources: { element: FakeAudio; connect: ReturnType<typeof vi.fn> }[] = [];

class FakeAudioContext {
  currentTime = 0;
  destination = {};
  createGain = node;
  createBufferSource = node;
  createMediaElementSource = (element: FakeAudio) => {
    const source = { ...node(), element };
    sources.push(source);
    return source;
  };
  decodeAudioData = async () => ({});
}
```

Clear `sources` in `beforeEach` next to `created.length = 0;` (`sources.length = 0;`). Then add:

```ts
/** The level a track is heading for: the last target set on the gain its source feeds. */
function heading(url: string) {
  const source = sources.find((s) => s.element.src === url)!;
  const gain = source.connect.mock.calls[0][0] as ReturnType<typeof node>;
  return gain.gain.setTargetAtTime.mock.calls.at(-1)?.[0];
}

test('two tracks play together, the focused one heard; refocusing crossfades without restarting either', async () => {
  const audio = await firstClick((a) => a.setMusic(['/audio/a.mp3', '/audio/b.mp3'], '/audio/a.mp3'));
  expect(created.map((element) => element.src)).toEqual(['/audio/a.mp3', '/audio/b.mp3']);
  expect(created.every((element) => element.loop)).toBe(true);
  expect([heading('/audio/a.mp3'), heading('/audio/b.mp3')]).toEqual([1, 0]);

  audio.setMusic(['/audio/a.mp3', '/audio/b.mp3'], '/audio/b.mp3');
  expect(created).toHaveLength(2);
  expect([heading('/audio/a.mp3'), heading('/audio/b.mp3')]).toEqual([0, 1]);
});

test('a track no longer wanted stops and stops downloading', async () => {
  const audio = await firstClick((a) => a.setMusic(['/audio/a.mp3', '/audio/b.mp3'], '/audio/a.mp3'));
  const b = created[1];
  audio.setMusic(['/audio/a.mp3'], '/audio/a.mp3');
  expect(b.paused).toBe(true);
  expect(b.src).toBe('');
  expect(created).toHaveLength(2);
});

test('the music chosen before the first click waits for it, and the same track is never created twice', async () => {
  const audio = await import('./audio');
  audio.setMusic(['/audio/a.mp3', '/audio/a.mp3'], '/audio/a.mp3');
  expect(created).toHaveLength(0);
  window.dispatchEvent(new Event('pointerdown'));
  expect(created.map((element) => element.src)).toEqual(['/audio/a.mp3']);
});
```

The four existing tests stay as they are: they never call `setMusic`, so they still see one `/audio/music.mp3`.

- [ ] **Step 2: Run them to see them fail**

Run: `npm test -w @chess/web -- src/audio/audio.test.ts`
Expected: the three new tests FAIL (`setMusic` is not a function); the four old ones pass.

- [ ] **Step 3: Implement.** In `audio.ts`, replace `let track: HTMLAudioElement | null = null;` with:

```ts
const DEFAULT_TRACK = '/audio/music.mp3'; // the medieval track, played until setMusic names others
const FOCUS_MS = 1200; // how long a crossfade between two tracks takes

interface Track {
  element: HTMLAudioElement;
  source: MediaElementAudioSourceNode;
  gain: GainNode; // 1 for the track in focus, 0 for the others, which keep playing silently
}
const tracks = new Map<string, Track>();
let wanted = { urls: [DEFAULT_TRACK], focus: DEFAULT_TRACK };
```

Add the exported function after `fadeMusic`:

```ts
/** The music: one looping track per url, all running, `focus` the one heard. Remembered until it can be heard. */
export function setMusic(urls: string[], focus: string): void {
  wanted = { urls: [...new Set(urls)], focus };
  startMusic();
}
```

and replace `startMusic`:

```ts
/** Brings the tracks in line with `wanted` once music can be heard: after the first gesture, not muted, with some
 *  music volume. A muted player never downloads a track. */
function startMusic() {
  if (!ctx || muted || volume.music === 0) return;
  for (const [url, track] of tracks) {
    if (wanted.urls.includes(url)) continue;
    track.element.pause();
    track.element.removeAttribute('src'); // stops the download too
    track.source.disconnect();
    tracks.delete(url);
  }
  for (const url of wanted.urls) {
    if (tracks.has(url)) continue;
    // A track streams through an <audio> element instead of being decoded whole into memory.
    const element = new Audio(url);
    element.loop = true;
    const source = ctx.createMediaElementSource(element);
    const gain = ctx.createGain();
    gain.gain.value = url === wanted.focus ? 1 : 0;
    source.connect(gain);
    gain.connect(music);
    tracks.set(url, { element, source, gain });
    element.play().catch((error) => console.warn(`Music ${url} is unavailable:`, error));
  }
  for (const [url, { gain }] of tracks) {
    gain.gain.setTargetAtTime(url === wanted.focus ? 1 : 0, ctx.currentTime, FOCUS_MS / 3000);
  }
}
```

`duck`, `setPaused`, `setVolume`, `fadeMusic` and `setMuted` keep acting on the shared `music` gain, unchanged.

- [ ] **Step 4: Run them to see them pass**

Run: `npm test -w @chess/web -- src/audio/audio.test.ts && npm run typecheck -w @chess/web && npm run lint -w @chess/web`
Expected: all seven tests PASS.

- [ ] **Step 5: Commit**

```bash
git add apps/web/src/audio
git commit -m "feat(web): several looping music tracks, crossfading to the one in focus"
```

---

### Task 8: The music follows the game

**Files:**
- Create: `apps/web/src/civs/music.ts`
- Test: `apps/web/src/civs/music.test.ts`
- Modify: `apps/web/src/ui/Game.tsx`

**Interfaces:**
- Consumes: `armies`, `mode`, `seat`, `turn` (store), `civ` (settings), `setMusic` (Task 7), `civ()` (Task 2).
- Produces: `musicFor(s: { menu: boolean; mode: Mode; seat: Color | null; turn: Color; armies: Record<Color, CivId>; mine: CivId }): { play: CivId[]; focus: CivId }`.

- [ ] **Step 1: Write the failing test** — `apps/web/src/civs/music.test.ts`:

```ts
import type { CivId } from '@chess/shared/civs';
import { expect, test } from 'vitest';
import { musicFor } from './music';

const [red, blue, mine] = ['red', 'blue', 'mine'] as CivId[];
const armies = { w: red, b: blue };
const base = { menu: false, seat: null, turn: 'w' as const, armies, mine };

test('in the menu, the player hears their own civilization', () => {
  expect(musicFor({ ...base, menu: true, mode: 'local' })).toEqual({ play: [mine], focus: mine });
});

test('two players on one device: both tracks play, the side to move is heard', () => {
  expect(musicFor({ ...base, mode: 'local' })).toEqual({ play: [red, blue], focus: red });
  expect(musicFor({ ...base, mode: 'local', turn: 'b' })).toEqual({ play: [red, blue], focus: blue });
  expect(musicFor({ ...base, mode: 'local', armies: { w: red, b: red } })).toEqual({ play: [red], focus: red });
});

test("online and against the computer, only the player's own army plays", () => {
  expect(musicFor({ ...base, mode: 'online', seat: 'b', turn: 'w' })).toEqual({ play: [blue], focus: blue });
  expect(musicFor({ ...base, mode: 'computer', seat: 'w', turn: 'b' })).toEqual({ play: [red], focus: red });
});
```

- [ ] **Step 2: Run it to see it fail**

Run: `npm test -w @chess/web -- src/civs/music.test.ts`
Expected: FAIL, cannot resolve `./music`.

- [ ] **Step 3: Implement** — `apps/web/src/civs/music.ts`:

```ts
import type { CivId } from '@chess/shared/civs';
import type { Color } from 'chess.js';
import type { Mode } from '@/state/store';

interface Moment {
  menu: boolean; // the main menu is showing
  mode: Mode;
  seat: Color | null; // the army played on this device; null when both are
  turn: Color;
  armies: Record<Color, CivId>;
  mine: CivId; // the player's civilization in Settings
}

/** Whose music plays now, and whose is heard. On one device both armies' tracks run and the side to move is heard;
 *  online and against the computer only the player's army plays, so the other track is never downloaded. */
export function musicFor({ menu, mode, seat, turn, armies, mine }: Moment): { play: CivId[]; focus: CivId } {
  if (menu) return { play: [mine], focus: mine };
  if (mode === 'local') return { play: [...new Set([armies.w, armies.b])], focus: armies[turn] };
  const own = armies[seat ?? 'w'];
  return { play: [own], focus: own };
}
```

- [ ] **Step 4: Wire it into `Game.tsx`.** Add imports `import { setMusic } from '@/audio/audio';`, `import { civ } from '@/civs';`, `import { musicFor } from '@/civs/music';`, and next to the existing `setPaused` effect:

```tsx
  const mode = useGame((s) => s.mode);
  const seat = useGame((s) => s.seat);
  const turn = useGame((s) => s.turn);
  const white = useGame((s) => s.armies.w);
  const black = useGame((s) => s.armies.b);
  const mine = useSettings((s) => s.civ);
  // The tracks are set in the same task as the click that starts a game, which iOS needs to let a new one play.
  useEffect(() => {
    const { play, focus } = musicFor({ menu: screen === 'menu', mode, seat, turn, armies: { w: white, b: black }, mine });
    setMusic(
      play.map((id) => civ(id).music),
      civ(focus).music,
    );
  }, [screen, mode, seat, turn, white, black, mine]);
```

(`useGame` and `useSettings` are already imported in `Game.tsx`; add whichever is missing.)

- [ ] **Step 5: Run the tests and type check**

Run: `npm test -w @chess/web -- src/civs src/audio && npm run typecheck -w @chess/web && npm run lint -w @chess/web`
Expected: PASS. With one civilization `setMusic` always names `/audio/music.mp3`, the track today's code plays.

- [ ] **Step 6: Commit**

```bash
git add apps/web/src/civs/music.ts apps/web/src/civs/music.test.ts apps/web/src/ui/Game.tsx
git commit -m "feat(web): the music follows the armies and the side to move"
```

---

### Task 9: Each seat's civilization on the server

**Files:**
- Modify: `packages/shared/src/protocol.ts`, `apps/server/src/rooms.ts`, `apps/server/src/game.ts`
- Test: `apps/server/src/rooms.test.ts`, `apps/server/src/app.test.ts`

**Interfaces:**
- Consumes: `CivId`, `DEFAULT_CIV`, `isCivId` (Task 1).
- Produces: `Player { name: string; rating: number; civ: CivId }`; payloads `create({ color, minutes, civ? })`, `join({ roomId, civ? })`; `rooms.create(player, color, minutes, civ = DEFAULT_CIV)`, `rooms.join(roomId, player, civ = DEFAULT_CIV)`; `SeatPlayer` (the account: `id`, `name`, `rating`) no longer carries `civ`.

- [ ] **Step 1: Write the failing room tests.** In `rooms.test.ts` add `import type { CivId } from '@chess/shared/civs';`. The two existing expectations that spell out players gain the default:

```ts
    players: { w: { name: 'Bob', rating: 1620, civ: 'medieval' }, b: { name: 'Ann', rating: 1500, civ: 'medieval' } }, // no user ids
```

```ts
  expect(rooms.state(id, 'w')?.players).toEqual({ w: { name: 'Ann', rating: 1500, civ: 'medieval' }, b: null });
```

and a new test:

```ts
test('each seat keeps the civilization it was taken with, also when its player returns', () => {
  const [red, blue] = ['red', 'blue'] as CivId[]; // rooms.ts stores what game.ts has already validated
  const made = rooms.create(ANN, 'w', 5, red);
  if ('error' in made) throw new Error(made.error);
  rooms.join(made.roomId, ANN, blue); // the creator entering their own seat: the first choice stands
  rooms.join(made.roomId, BOB, blue);
  rooms.join(made.roomId, BOB, red); // Bob returning
  expect(rooms.state(made.roomId, 'w')?.players).toEqual({
    w: { name: 'Ann', rating: 1500, civ: 'red' },
    b: { name: 'Bob', rating: 1620, civ: 'blue' },
  });
});
```

- [ ] **Step 2: Run them to see them fail**

Run: `npm test -w @chess/server -- src/rooms.test.ts`
Expected: FAIL: `civ` is missing from the players.

- [ ] **Step 3: Implement the protocol and rooms.** `packages/shared/src/protocol.ts`:

```ts
import type { CivId } from './civs.ts';
```

```ts
/** A seated player, as both players see them. */
export interface Player {
  name: string;
  rating: number;
  civ: CivId; // the civilization this seat plays, chosen when the seat was taken
}
```

```ts
export interface ClientEvents {
  // civ: the sender's civilization; an older client sends none, which means the default one
  create(payload: { color: Color; minutes: number; civ?: CivId }, ack: (reply: CreateAck) => void): void;
  join(payload: { roomId: string; civ?: CivId }, ack: (reply: JoinAck) => void): void;
```

`apps/server/src/rooms.ts` — imports `import { DEFAULT_CIV, type CivId } from '@chess/shared/civs';`. The account loses `Player`'s new field, a seat gains it:

```ts
/** A signed-in player. `id` is their user id. */
export interface SeatPlayer extends Omit<Player, 'civ'> {
  id: string;
}

/** A player in a seat, with the civilization they took it with. */
type Seat = SeatPlayer & { civ: CivId };
```

In `interface Room`: `seats: Record<Color, Seat | null>;`. `shown` becomes:

```ts
const shown = (seat: Seat | null): Player | null => seat && { name: seat.name, rating: seat.rating, civ: seat.civ };
```

`create` takes the civilization and stores it on the seat:

```ts
    create(player: SeatPlayer, color: Color, minutes: number, civ: CivId = DEFAULT_CIV): { roomId: string } | { error: 'busy' | 'too-many-rooms' } {
```

```ts
      seats[color] = { ...player, civ };
```

`join` does the same for a free seat only (a held seat keeps its civilization):

```ts
    join(roomId: string, player: SeatPlayer, civ: CivId = DEFAULT_CIV): { color: Color } | { error: 'not-found' | 'full' } {
```

```ts
        room.seats[color] = { ...player, civ };
```

`record()` keeps returning `white: w, black: b`: a `Seat` is a `SeatPlayer`, and `saveGame` reads only ids.

Run: `npm test -w @chess/server -- src/rooms.test.ts` — PASS.

- [ ] **Step 4: Write the failing handler tests.** In `app.test.ts`, the players expectation in "two players create a room, join it and trade moves" gains the default:

```ts
  expect(bobState.players).toEqual({
    w: { name: 'Ann', rating: 1500, civ: 'medieval' },
    b: { name: 'Bob', rating: 1620, civ: 'medieval' },
  });
```

and "malformed requests get an answer and change nothing" gains:

```ts
  const createWith = (civ: unknown) =>
    new Promise<CreateAck>((resolve) => ann.emit('create', { color: 'w', minutes: 5, civ } as never, resolve));
  expect(await createWith('atlantis')).toEqual({ error: 'bad-request' });
  expect(await createWith(42)).toEqual({ error: 'bad-request' });
  const joinWith = (civ: unknown) =>
    new Promise<JoinAck>((resolve) => ann.emit('join', { roomId: 'abcdefgh', civ } as never, resolve));
  expect(await joinWith('atlantis')).toEqual({ error: 'bad-request' });
  expect(await joinWith('medieval')).toEqual({ error: 'not-found' }); // valid: reaches the room lookup
```

(The existing `create` and `join` helpers send no `civ`, so every other test already covers "missing means the default".)

Run: `npm run db:up -w @chess/server && npm test -w @chess/server -- src/app.test.ts`
Expected: FAIL: an unknown `civ` is accepted.

- [ ] **Step 5: Validate in `game.ts`** — import `import { DEFAULT_CIV, isCivId, type CivId } from '@chess/shared/civs';`, add next to `matches`:

```ts
/** The civilization a request names: the default when it names none (an older client), null when it is not one
 *  this server ships. */
const civOf = (value: unknown): CivId | null => (value === undefined ? DEFAULT_CIV : isCivId(value) ? value : null);
```

and use it in the two handlers:

```ts
    socket.on('create', (payload, ack) => {
      if (typeof ack !== 'function') return;
      const { color, minutes, civ } = Object(payload) as Record<string, unknown>;
      const army = civOf(civ);
      if ((color !== 'w' && color !== 'b') || typeof minutes !== 'number' || !timeControls.includes(minutes) || !army) {
        return ack({ error: 'bad-request' });
      }
      ack(rooms.create(socket.data.user, color, minutes, army));
    });

    socket.on('join', (payload, ack) => {
      if (typeof ack !== 'function') return;
      const { roomId, civ } = Object(payload) as Record<string, unknown>;
      const army = civOf(civ);
      if (!matches(roomId, ROOM) || !army) return ack({ error: 'bad-request' });
      vacate(socket); // a connection sits in one room at a time
      const seat = rooms.join(roomId, socket.data.user, army);
```

(the rest of `join` is unchanged).

- [ ] **Step 6: Run the server suite and type checks**

Run: `npm test -w @chess/server && npm run typecheck -w @chess/server && npm run typecheck -w @chess/shared && npm run lint -w @chess/server`
Expected: PASS.

- [ ] **Step 7: Commit**

```bash
git add packages/shared/src/protocol.ts apps/server/src
git commit -m "feat(server): each seat plays the civilization it was taken with"
```

---

### Task 10: The web online client sends and receives civilizations

**Files:**
- Modify: `apps/web/src/net/online.ts`
- Test: `apps/web/src/net/online.test.ts`

**Interfaces:**
- Consumes: `Player.civ` and the payloads (Task 9), `settings.civ` (Task 3), `armies` (Task 4).
- Produces: `useOnline` state `invite: string | null` (a room named by an invite link, waiting for the player's choice; used in Task 11).

- [ ] **Step 1: Write the failing test.** In `online.test.ts`, the players expectation (line ~104) gains the default:

```ts
  expect(online().players).toEqual({
    w: { name: 'Me', rating: 1500, civ: 'medieval' },
    b: { name: 'Bob', rating: 1500, civ: 'medieval' },
  });
```

and right after it:

```ts
  expect(game().armies).toEqual({ w: 'medieval', b: 'medieval' }); // the board follows the room's seats
```

In the same test, before its `online().create(5);`, put armies on the board that the room must replace (with one
civilization the default would pass without the code):

```ts
  useGame.setState({ armies: { w: 'stale', b: 'stale' } } as never);
```

- [ ] **Step 2: Run it to see it fail**

Run: `npm test -w @chess/web -- src/net/online.test.ts` (Postgres up)
Expected: FAIL: `armies` are still `stale` (the `players` expectation already passes, from Task 9).

- [ ] **Step 3: Implement.** In `online.ts` import `import { DEFAULT_CIV } from '@chess/shared/civs';`. Add to `OnlineState` and to `idle`:

```ts
  invite: string | null; // a room an invite link named, waiting for the player to pick their army and join
```

```ts
  invite: null,
```

In `onState`, set the armies with the seat:

```ts
    useGame.setState({
      seat: state.color,
      send: state.started ? send : null,
      mode: 'online',
      armies: { w: state.players.w?.civ ?? DEFAULT_CIV, b: state.players.b?.civ ?? DEFAULT_CIV },
    });
```

In `start`, send the player's civilization with both requests:

```ts
    const enter = (id: string) =>
      opened.emit('join', { roomId: id, civ: useSettings.getState().civ }, (reply) => {
```

```ts
      const { side: color, civ } = useSettings.getState();
      opened.emit('create', { color, minutes, civ }, (reply) => {
```

- [ ] **Step 4: Run it to see it pass**

Run: `npm test -w @chess/web -- src/net && npm run typecheck -w @chess/web && npm run lint -w @chess/web`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add apps/web/src/net
git commit -m "feat(web): online games take each seat's civilization from the server"
```

---

### Task 11: The pickers, and the invite link with a choice

All of this renders nothing while `CIV_IDS` has one entry; the end-to-end tests for it come with the second civilization (sub-project 3).

**Files:**
- Create: `apps/web/src/ui/lobby/CivPicker.tsx`
- Modify: `apps/web/src/ui/i18n.ts`, `apps/web/src/ui/MainMenu.tsx`, `apps/web/src/ui/lobby/ComputerPanel.tsx`, `apps/web/src/ui/lobby/OnlinePanel.tsx`, `apps/web/src/ui/Game.tsx`

**Interfaces:**
- Consumes: `CIVS`, `CIV_IDS` (Task 2), `useSettings` `civ`/`otherCiv`/`lang` (Task 3), `useOnline` `invite` (Task 10).
- Produces: `CivPicker({ setting }: { setting: 'civ' | 'otherCiv' })`.

- [ ] **Step 1: Strings.** In `i18n.ts`, next to `sideLabel` in `en`:

```ts
  yourArmy: 'Your army',
  otherArmy: 'Other army',
  joinRoom: 'Join room',
```

and in `vi`:

```ts
  yourArmy: 'Quân của bạn',
  otherArmy: 'Quân bên kia',
  joinRoom: 'Vào phòng',
```

- [ ] **Step 2: The picker** — `apps/web/src/ui/lobby/CivPicker.tsx`:

```tsx
'use client';

import { CIV_IDS, CIVS } from '@/civs';
import { useSettings } from '@/state/settings';
import { useGame } from '@/state/store';
import { useT } from '../i18n';
import { Segmented } from '../kit';

/** Which civilization an army fields. Shows nothing while there is only one to choose. */
export function CivPicker({ setting }: { setting: 'civ' | 'otherCiv' }) {
  const t = useT();
  const lang = useSettings((s) => s.lang);
  const value = useSettings((s) => s[setting]);
  const update = useSettings((s) => s.update);
  const animating = useGame((s) => s.phase === 'animating'); // a fight is using the camera
  if (CIV_IDS.length < 2) return null;
  return (
    <Segmented
      id={`${setting}-label`}
      label={setting === 'civ' ? t.yourArmy : t.otherArmy}
      value={value}
      columns={2}
      disabled={animating}
      onChange={(id) => update(setting === 'civ' ? { civ: id } : { otherCiv: id })}
      options={CIV_IDS.map((id) => ({ value: id, label: CIVS[id].name[lang] }))}
    />
  );
}
```

- [ ] **Step 3: Put it in the three panels.**

`MainMenu.tsx`, the two-player panel (import `CivPicker` from `./lobby/CivPicker`):

```tsx
                    <>
                      <SidePicker />
                      <CivPicker setting="civ" />
                      <CivPicker setting="otherCiv" />
                      <button autoFocus onClick={twoPlayers} className={BUTTON.primary}>
```

`ComputerPanel.tsx`, right after `<SidePicker />`: `<CivPicker setting="civ" />` (import from `./CivPicker`).

`OnlinePanel.tsx`, in the signed-in form right before the time control's `<Segmented id="time-label" …>`: `<CivPicker setting="civ" />` (import from `./CivPicker`).

- [ ] **Step 4: The invite link asks first when there is a choice.** `Game.tsx`, replacing the invite effect (import `CIV_IDS` from `@/civs`):

```tsx
  // An invite link names its room in the address. With one civilization it joins straight away; with a choice,
  // the online panel asks for the player's army first.
  useEffect(() => {
    const room = new URLSearchParams(window.location.search).get('room');
    if (!room) return;
    if (CIV_IDS.length > 1) useOnline.setState({ invite: room });
    else useOnline.getState().join(room);
  }, []);
```

`MainMenu.tsx`: read `const invite = useOnline((s) => s.invite);` and show the online panel for it:

```tsx
  const online = !profile && (panel === 'online' || status !== 'off' || failed || invite !== null);
```

`OnlinePanel.tsx`: in the signed-in branch, before the create form, answer the invite (read `const invite = useOnline((s) => s.invite);` and `const join = useOnline((s) => s.join);` with the other selectors):

```tsx
  if (invite) {
    return (
      <>
        <CivPicker setting="civ" />
        <button autoFocus onClick={() => join(invite)} disabled={animating} className={BUTTON.primary}>
          {t.joinRoom}
        </button>
        <button
          onClick={() => {
            useOnline.setState({ invite: null });
            history.replaceState(null, '', location.pathname); // the address stops naming the room
            onBack();
          }}
          className={BUTTON.secondary}
        >
          {t.back}
        </button>
      </>
    );
  }
```

`join` calls `start`, which resets the state with `...idle`, so `invite` clears itself once the player joins. A signed-out player still signs in first: the sign-in returns to the address with `?room=`, and the effect above asks again.

- [ ] **Step 5: Type check, lint, unit tests**

Run: `npm run typecheck -w @chess/web && npm run lint -w @chess/web && npm test -w @chess/web`
Expected: PASS.

- [ ] **Step 6: Look at it with two civilizations, without committing that.** Temporarily add a second id to see every piece of the framework work together:
  1. `packages/shared/src/civs.ts`: `CIV_IDS = ['medieval', 'test'] as const`.
  2. `apps/web/src/civs/index.ts`: `test: { ...medieval entry, name: { en: 'Test', vi: 'Thử' }, music: '/audio/music.mp3' }` (copy the medieval object into a `const MEDIEVAL` first).
  3. `apps/web/src/scene/halves.ts`: `test: MedievalHalf`.
  4. Start the dev server and the game server (`chess-dev`, `chess-server`), then check: the pickers appear in the three panels; picking "Test" for the other army in the two-player panel shows the seam's paving strip and pillars; the board and courtyard stay put while toggling; a two-player game plays.
  5. Do not run the unit tests in this state: the registry test rightly rejects a civilization that borrows another's files.
  6. Revert all three files: `git checkout packages/shared/src/civs.ts apps/web/src/civs/index.ts apps/web/src/scene/halves.ts`, and confirm `git status --short` lists only this task's files.

- [ ] **Step 7: Commit**

```bash
git add apps/web/src/ui
git commit -m "feat(web): civilization pickers in the lobby, and an invite link that asks"
```

---

### Task 12: Whole-repo verification

**Files:** none, unless a check fails.

- [ ] **Step 1: Everything static and unit**

Run: `npm run lint && npm run typecheck && npm test` (Postgres up)
Expected: PASS in every workspace.

- [ ] **Step 2: The bundle budget**

Run: `npm run build && npm run size -w @chess/web`
Expected: no line saying a size is over its budget.

- [ ] **Step 3: End to end, unchanged**

Run (Node 22 first on `PATH`, ports 3000/3001 free): `npm run e2e`
Expected: the existing suite passes with no test edited. Any failure means the framework is not invisible yet: fix the code, not the test.

- [ ] **Step 4: Production parity by eye.** With the dev server, compare a two-player game and a game against the computer with `origin/main`: same pieces, same courtyard, same music, no new control in the lobby.

- [ ] **Step 5: Report** what passed, with the commands' outputs, and anything skipped (for example the iPhone audio check, which belongs to sub-project 3).

---

## Notes for sub-project 3 (Egypt), found while planning

- The team-colour test ("one whole garment of it") wants a primitive that is at least 90% magenta. The pilot pawn is one mesh and one primitive, with the team colour on the shield and belt only, so it would fail. Either split the team-coloured garment into its own primitive or material in the Blender script, or change the test's rule in that pull request.
- Adding `'egypt'` means, in one pull request: the id in `CIV_IDS`, a `CIVS.egypt` entry with files under `/models/egypt/` and `/audio/music-egypt.mp3`, `HALVES.egypt`, `CREDITS.md` lines, and the end-to-end tests for the pickers, the seam, the crossfade and the invite link's choice.
