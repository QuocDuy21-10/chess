import { expect, test } from 'vitest';
import {
  DAIS_HALF, farView, flagstones, greatWallView, karstView, ownHalf, random, ring, terracottaRanks, WALL_INNER,
} from './courtyardLayout';
import { COURTYARD } from './theme';

test('random is the same sequence for the same seed, in [0, 1)', () => {
  const a = random(7);
  const b = random(7);
  const values = Array.from({ length: 50 }, () => a());
  expect(values).toEqual(Array.from({ length: 50 }, () => b()));
  for (const v of values) expect(v >= 0 && v < 1).toBe(true);
});

test('flagstones are the same on every load, around the dais and inside the wall', () => {
  const slabs = flagstones();
  expect(slabs).toEqual(flagstones());
  expect(slabs.length).toBeGreaterThan(100); // 140 with the default seed and a 1.2 grid
  for (const { x, z, w, d } of slabs) {
    expect(Math.max(Math.abs(x) - w / 2, Math.abs(z) - d / 2), `slab at ${x},${z} under the dais`).toBeGreaterThanOrEqual(DAIS_HALF);
    expect(Math.hypot(Math.abs(x) + w / 2, Math.abs(z) + d / 2), `slab at ${x},${z} through the wall`).toBeLessThanOrEqual(WALL_INNER);
  }
});

test('ring spaces points evenly, each turned so a box lies along the circle', () => {
  const [north, east] = ring(10, 4);
  expect(north).toEqual({ x: 0, z: 10, angle: 0 });
  expect(east.x).toBeCloseTo(10);
  expect(east.z).toBeCloseTo(0);
  expect(east.angle).toBeCloseTo(Math.PI / 2);
  expect(ring(10, 4, Math.PI / 4)[0].x).toBeCloseTo(10 * Math.SQRT1_2);
});

test('a half and its 180° turn draw every wall piece, tower and flagstone exactly once', () => {
  const R = 12;
  const key = ({ x, z }: { x: number; z: number }) => `${Math.round(x * 1000)},${Math.round(z * 1000)}`;
  const turn = ({ x, z }: { x: number; z: number }) => ({ x: -x, z: -z });
  const lists: { x: number; z: number }[][] = [ring(R, 32), ring(R, 64), ring(R, 4, Math.PI / 4), flagstones()];
  for (const items of lists) {
    const half = ownHalf(items);
    const drawn = [...half, ...half.map(turn)].map(key);
    expect(new Set(drawn).size, 'drawn twice').toBe(drawn.length);
    expect(drawn.sort()).toEqual(items.map(key).sort());
  }
});

test('the far view lies beyond the wall on its own side, the same on every load', () => {
  const { palms, pyramids } = farView();
  expect(farView()).toEqual({ palms, pyramids });
  expect(palms.length).toBeGreaterThanOrEqual(12);
  expect(pyramids).toHaveLength(2);
  for (const { x, z } of [...palms, ...pyramids]) {
    expect(z).toBeGreaterThan(COURTYARD.wallRadius + 2);
    expect(Math.hypot(x, z)).toBeLessThan(70); // inside the shared earth (radius 80), before the fog closes
  }
});

test('the karst view lies beyond the wall on its own side, its peaks apart, the same on every load', () => {
  const { peaks, tower } = karstView();
  expect(karstView()).toEqual({ peaks, tower });
  expect(peaks.length).toBeGreaterThanOrEqual(6);
  for (const { x, z } of [...peaks, tower]) {
    expect(z).toBeGreaterThan(COURTYARD.wallRadius + 2);
    expect(Math.hypot(x, z)).toBeLessThan(70); // inside the shared earth (radius 80), before the fog closes
  }
  for (const [i, a] of peaks.entries()) {
    for (const b of peaks.slice(i + 1)) expect(Math.hypot(a.x - b.x, a.z - b.z)).toBeGreaterThanOrEqual(a.radius + b.radius);
    expect(Math.hypot(a.x - tower.x, a.z - tower.z)).toBeGreaterThan(a.radius + 1.5);
  }
});

test('the terracotta ranks flank the dais on their own half, facing the enemy, the same on every load', () => {
  const ranks = terracottaRanks();
  expect(terracottaRanks()).toEqual(ranks);
  expect(ranks).toHaveLength(28);
  for (const { x, z, angle } of ranks) {
    expect(z, 'clear of the seam').toBeGreaterThan(0.5);
    expect(Math.abs(x) - 0.3, 'off the dais').toBeGreaterThanOrEqual(DAIS_HALF);
    expect(Math.hypot(Math.abs(x) + 0.3, z + 0.3), 'inside the gallery').toBeLessThanOrEqual(COURTYARD.wallRadius - 2.2);
    expect(angle).toBeCloseTo(Math.PI); // the half is authored for +z, so the enemy is at -z
  }
  for (const [i, a] of ranks.entries()) {
    // the files are exactly 0.8 apart, which floating point puts a hair under
    for (const b of ranks.slice(i + 1)) expect(Math.hypot(a.x - b.x, a.z - b.z)).toBeGreaterThanOrEqual(0.8 - 1e-9);
  }
});

test('the Great Wall runs beyond the wall on its own side, its segments joined, over the hills', () => {
  const { hills, wall, towers } = greatWallView();
  expect(greatWallView()).toEqual({ hills, wall, towers });
  for (const { x, z } of [...hills, ...wall]) {
    expect(z).toBeGreaterThan(COURTYARD.wallRadius + 2);
    expect(Math.hypot(x, z)).toBeLessThan(70); // inside the shared earth (radius 80), before the fog closes
  }
  for (const [i, b] of wall.slice(1).entries()) {
    const step = Math.hypot(b.x - wall[i].x, b.z - wall[i].z);
    expect(step).toBeGreaterThan(3);
    expect(step).toBeLessThan(6);
  }
  expect(wall.every(({ y }) => y >= 0)).toBe(true);
  expect(wall.some(({ y }) => y > 1)).toBe(true); // it climbs the hills
  expect(towers.length).toBeGreaterThanOrEqual(4);
  expect(towers.every((i) => i >= 0 && i < wall.length)).toBe(true);
});
