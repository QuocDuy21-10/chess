import type { Color, PieceSymbol } from 'chess.js';
import type { Piece } from './types';

const VALUE: Record<PieceSymbol, number> = { p: 1, n: 3, b: 3, r: 5, q: 9, k: 0 };
const START = { q: 1, r: 2, b: 2, n: 2 } as const; // and 8 pawns

// U+FE0E asks for the text form: iOS would otherwise draw the pawn as an emoji and ignore the team colour.
export const GLYPH: Record<PieceSymbol, string> = { k: '♚', q: '♛', r: '♜', b: '♝', n: '♞', p: '♟\uFE0E' };

/** The pieces `color` has lost, most valuable first. A promoted pawn shows up as an extra piece, not a loss. */
function lost(pieces: Piece[], color: Color): PieceSymbol[] {
  const count = (type: PieceSymbol) => pieces.filter((p) => p.color === color && p.type === type).length;
  const out: PieceSymbol[] = [];
  let promoted = 0;
  for (const type of ['q', 'r', 'b', 'n'] as const) {
    const missing = START[type] - count(type);
    if (missing > 0) out.push(...Array<PieceSymbol>(missing).fill(type));
    else promoted -= missing;
  }
  const pawns = 8 - count('p') - promoted;
  if (pawns > 0) out.push(...Array<PieceSymbol>(pawns).fill('p'));
  return out;
}

/** For each side: the opponent's pieces it has taken, and its material lead (0 unless it is ahead). */
export function captured(pieces: Piece[]): Record<Color, { taken: PieceSymbol[]; lead: number }> {
  const material = (color: Color) => pieces.reduce((sum, p) => (p.color === color ? sum + VALUE[p.type] : sum), 0);
  const diff = material('w') - material('b');
  return {
    w: { taken: lost(pieces, 'b'), lead: Math.max(0, diff) },
    b: { taken: lost(pieces, 'w'), lead: Math.max(0, -diff) },
  };
}
