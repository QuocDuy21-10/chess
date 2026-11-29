import { Chess } from 'chess.js';
import { expect, test } from 'vitest';
import { piecesFromBoard } from './position';
import { captured } from './material';

const start = () => piecesFromBoard(new Chess());

test('nothing is captured at the start', () => {
  expect(captured(start())).toEqual({ w: { taken: [], lead: 0 }, b: { taken: [], lead: 0 } });
});

test("a missing black knight is White's capture and a lead of 3", () => {
  const pieces = start().filter((p) => p.id !== 'b-n-g8');
  expect(captured(pieces)).toEqual({ w: { taken: ['n'], lead: 3 }, b: { taken: [], lead: 0 } });
});

test('a promoted pawn is not counted as a captured pawn', () => {
  // White's a-pawn became a second queen; Black lost the pawn that blocked it
  const pieces = start()
    .filter((p) => p.id !== 'b-p-a7')
    .map((p) => (p.id === 'w-p-a2' ? { ...p, type: 'q' as const, square: 'a8' as const } : p));
  expect(captured(pieces)).toEqual({ w: { taken: ['p'], lead: 9 }, b: { taken: [], lead: 0 } });
});

test('captures are listed from the most valuable', () => {
  const pieces = start().filter((p) => !['b-p-e7', 'b-q-d8', 'b-r-a8'].includes(p.id));
  expect(captured(pieces).w.taken).toEqual(['q', 'r', 'p']);
});
