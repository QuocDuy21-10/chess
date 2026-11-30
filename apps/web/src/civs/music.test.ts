import type { CivId } from '@chess/shared/civs';
import { expect, test } from 'vitest';
import { musicFor } from './music';

const [red, blue, mine] = ['red', 'blue', 'mine'] as unknown as CivId[];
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
