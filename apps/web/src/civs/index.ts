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
