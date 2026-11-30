'use client';

import { AnimatePresence } from 'motion/react';
import { GLYPH } from '@/game/material';
import type { PromotionPiece } from '@/game/types';
import { TEAM } from '@/scene/theme';
import { useGame } from '@/state/store';
import { useT } from './i18n';
import { BUTTON } from './kit';
import { Modal } from './Modal';

const CHOICES: PromotionPiece[] = ['q', 'r', 'b', 'n'];

export function PromotionChooser() {
  const t = useT();
  const promoting = useGame((s) => s.phase === 'promoting');
  const turn = useGame((s) => s.turn); // the side promoting
  const choose = useGame((s) => s.choosePromotion);
  const cancel = useGame((s) => s.cancelPromotion);

  return (
    <AnimatePresence>
      {promoting && (
        <Modal key="promotion" label={t.promoteLabel} onCancel={cancel}>
          <h2 className="mb-4 font-display text-2xl font-semibold text-ivory">{t.promoteTo}</h2>
          <div className="grid grid-cols-4 gap-2">
            {CHOICES.map((piece, i) => (
              <button
                key={piece}
                autoFocus={i === 0}
                onClick={() => choose(piece)}
                className="flex min-h-24 flex-col items-center justify-center gap-1 rounded-md border border-line bg-surface-2/60 transition duration-150 hover:-translate-y-0.5 hover:border-gold/60 hover:bg-surface-2 active:scale-95"
              >
                <span aria-hidden className="text-4xl leading-none" style={{ color: TEAM[turn] }}>
                  {GLYPH[piece]}
                </span>
                <span className="text-xs text-muted">{t.piece[piece]}</span>
              </button>
            ))}
          </div>
          <button onClick={cancel} className={`${BUTTON.ghost} mt-3 w-full`}>
            {t.cancel}
          </button>
        </Modal>
      )}
    </AnimatePresence>
  );
}
