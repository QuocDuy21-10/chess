import { COURTYARD } from './theme';

export interface Slab {
  x: number;
  z: number;
  w: number;
  d: number;
  y: number; // how far the slab's top sits above the floor
  shade: number; // multiplies the stone colour
}

export interface Placement {
  x: number;
  z: number;
  angle: number; // rotation about y that lays a box's x axis along the circle
}

export const DAIS_HALF = 6.5; // the lower step is 13 × 13
export const SLAB = 1.2; // the flagstones' grid pitch
export const WALL_INNER = COURTYARD.wallRadius - 0.4; // the wall is 0.8 thick, centred on its radius

/** Given to meshes that must never take a click, so a click off the board reaches onPointerMissed and deselects. */
export const noRaycast = () => {};

/** mulberry32: a small seeded generator, so the courtyard is the same on every load. */
export function random(seed: number): () => number {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Slightly uneven flagstones on a grid between the dais and the wall. */
export function flagstones(seed = 7): Slab[] {
  const next = random(seed);
  const slabs: Slab[] = [];
  const reach = Math.floor(COURTYARD.wallRadius / SLAB);
  for (let i = -reach; i <= reach; i++) {
    for (let j = -reach; j <= reach; j++) {
      const x = i * SLAB;
      const z = j * SLAB;
      if (Math.max(Math.abs(x), Math.abs(z)) - SLAB / 2 < DAIS_HALF) continue;
      if (Math.hypot(Math.abs(x) + SLAB / 2, Math.abs(z) + SLAB / 2) > WALL_INNER) continue;
      slabs.push({ x, z, w: SLAB - 0.06 - next() * 0.1, d: SLAB - 0.06 - next() * 0.1, y: next() * 0.04, shade: 0.85 + next() * 0.15 });
    }
  }
  return slabs;
}

/** What an Egyptian half shows beyond its wall: palms along the Nile and two pyramids behind them. They stand close
 *  and tall enough to show over the wall from the board's cameras. */
export function farView(seed = 11): { palms: Placement[]; pyramids: Placement[] } {
  const next = random(seed);
  const palms = Array.from({ length: 16 }, (_, i) => ({
    x: -18.75 + i * 2.5 + (next() - 0.5) * 1.4,
    z: 15.5 + next() * 3,
    angle: next() * Math.PI * 2,
  }));
  const pyramids = [
    { x: -11, z: 32, angle: Math.PI / 4 },
    { x: 7, z: 38, angle: Math.PI / 4 },
  ];
  return { palms, pyramids };
}

/** What a Đại Việt half shows beyond its wall: limestone peaks in the haze, as at Tràng An, and the Phổ Minh tower
 *  before them. Like farView's, tall and close enough to show over the wall from the board's cameras. The peaks are
 *  8 apart give or take 0.75, and none is wider than 3, so no two overlap. */
export function karstView(seed = 13): { peaks: (Placement & { radius: number; height: number })[]; tower: Placement } {
  const next = random(seed);
  const peaks = Array.from({ length: 9 }, (_, i) => ({
    x: -32 + i * 8 + (next() - 0.5) * 1.5,
    z: 30 + next() * 10,
    angle: next() * Math.PI * 2,
    radius: 2.2 + next() * 0.8,
    height: 7 + next() * 6,
  }));
  return { peaks, tower: { x: -7, z: 21, angle: 0 } };
}

/** `count` points evenly around a circle of `radius`, starting at +z and turning toward +x. */
export function ring(radius: number, count: number, offset = 0): Placement[] {
  return Array.from({ length: count }, (_, i) => {
    const angle = offset + (i / count) * Math.PI * 2;
    return { x: Math.sin(angle) * radius, z: Math.cos(angle) * radius, angle };
  });
}

const SEAM = 1e-6; // how close to the x axis a placement counts as lying on the seam

/**
 * The items one courtyard half draws: those on its side (+z), and of those on the seam only the ones at +x.
 * The other half is the same list turned 180° about y, so between them every item is drawn exactly once.
 */
export const ownHalf = <T extends { x: number; z: number }>(items: T[]): T[] =>
  items.filter(({ x, z }) => z > SEAM || (Math.abs(z) <= SEAM && x > 0));
