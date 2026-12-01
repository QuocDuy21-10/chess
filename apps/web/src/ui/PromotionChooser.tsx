'use client';

import { AnimatePresence } from 'motion/react';
import { play } from '@/audio/audio';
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
          <h2 className="mb-4 font-display text-2xl font-bold text-ivory">{t.promoteTo}</h2>
          <div className="grid grid-cols-4 gap-2.5">
            {CHOICES.map((piece, i) => (
              <button
                key={piece}
                autoFocus={i === 0}
                onPointerEnter={() => play('hover')}
                onClick={() => {
                  play('click');
                  choose(piece);
                }}
                className="group flex min-h-24 cursor-pointer flex-col items-center justify-center gap-1.5 rounded-lg border border-line bg-surface-2/75 transition duration-150 hover:-translate-y-0.5 hover:border-gold/70 hover:bg-surface-3/85 hover:shadow-glow-gold active:scale-95"
              >
                <span aria-hidden className="text-4xl leading-none drop-shadow transition-transform group-hover:scale-110" style={{ color: TEAM[turn] }}>
                  {GLYPH[piece]}
                </span>
                <span className="text-xs font-medium text-muted group-hover:text-ivory">{t.piece[piece]}</span>
              </button>
            ))}
          </div>
          <button
            onClick={() => {
              play('click');
              cancel();
            }}
            className={`${BUTTON.ghost} mt-3 w-full`}
          >
            {t.cancel}
          </button>
        </Modal>
      )}
    </AnimatePresence>
  );
}
