import type { CivId } from '@chess/shared/civs';
import type { ComponentType } from 'react';
import { ChinaHalf } from './ChinaHalf';
import { DaiVietHalf } from './DaiVietHalf';
import { EgyptHalf } from './EgyptHalf';
import { MedievalHalf } from './MedievalHalf';

/** A civilization's half of the courtyard, authored for +z within the wall circle, floor at COURTYARD.floorY,
 *  never raycast and casting no shadows. It may also draw a far view beyond the wall, on its own (+z) side and on or
 *  above the shared earth. `side` says which army stands before it (1: the first). */
export type Half = ComponentType<{ side: 1 | -1 }>;

export const HALVES: Record<CivId, Half> = { medieval: MedievalHalf, egypt: EgyptHalf, daiviet: DaiVietHalf, china: ChinaHalf };
