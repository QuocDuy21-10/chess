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
