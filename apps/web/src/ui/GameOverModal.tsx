'use client';

import { AnimatePresence, m } from 'motion/react';
import { useEffect, useState } from 'react';
import { play } from '@/audio/audio';
import { useOnline } from '@/net/online';
import { useGame } from '@/state/store';
import { resultText, useT } from './i18n';
import { Crown, Flag, RotateCcw, Trophy } from './icons';
import { Badge, BUTTON } from './kit';
import { Modal } from './Modal';
import { EASE } from './motion';

export function GameOverModal() {
  // A new key for every ending, including a second ending after an undo, so `closed` starts fresh each time.
  const ending = useGame((s) => (s.result ? `${s.gameId}-${s.history.length}` : null));
  return <AnimatePresence>{ending && <Ending key={ending} />}</AnimatePresence>;
}

function Ending() {
  const t = useT();
  // Read once: during the exit animation after an undo, the store's result is already gone.
  const [{ result, seat, moves }] = useState(() => {
    const s = useGame.getState();
    return { result: s.result!, seat: s.seat, moves: Math.ceil(s.history.length / 2) };
  });
  const newGame = useGame((s) => s.newGame);
  const online = useGame((s) => s.mode === 'online');
  const leave = useOnline((s) => s.leave);
  // Closing only hides the dialog so the final position can be studied.
  const [closed, setClosed] = useState(false);

  const draw = !('winner' in result);
  const won = !draw && (seat === null || result.winner === seat);
  const title = draw ? t.drawTitle : seat ? (won ? t.victory : t.defeat) : t.wins(t.team[result.winner]);

  useEffect(() => {
    if (draw) return;
    play(won ? 'victory' : 'defeat', 180);
  }, [draw, won]);

  // `propagate`: the dialog also fades out when this ending is removed (New game, Undo), not only on View board.
  return (
    <AnimatePresence propagate>
      {!closed && (
        <Modal key="over" label={t.gameOver} onCancel={() => setClosed(true)}>
          <div className="flex flex-col items-center gap-4 text-center">
            <div className="relative grid size-24 place-items-center">
              {won && (
                <m.span
                  aria-hidden
                  className="absolute inset-0 rounded-full bg-[conic-gradient(from_0deg,transparent,rgb(201_169_97/0.6),transparent_25%,transparent_50%,rgb(201_169_97/0.6),transparent_75%)]"
                  initial={{ opacity: 0, scale: 0.4, rotate: 0 }}
                  animate={{ opacity: [0, 1, 0], scale: 1.75, rotate: 90 }}
                  transition={{ duration: 1.2, ease: EASE }}
                />
              )}
              <m.span
                initial={{ scale: 0.6, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                transition={{ type: 'spring', stiffness: 260, damping: 18, delay: 0.1 }}
                className={`relative grid size-20 place-items-center rounded-full border bg-gradient-to-b from-surface-2 to-ink ${
                  won ? 'border-gold/60 text-gold-light shadow-glow-gold' : 'border-line text-muted'
                }`}
              >
                {draw ? (
                  <span className="font-display text-4xl font-bold">½</span>
                ) : won ? (
                  seat === null ? (
                    <Crown className="size-10" />
                  ) : (
                    <Trophy className="size-9" />
                  )
                ) : (
                  <Flag className="size-9" />
                )}
              </m.span>
            </div>
            <h2 className={`font-display text-4xl font-bold tracking-tight ${won ? 'text-gold-light' : 'text-ivory'}`}>{title}</h2>
            <p className="text-sm text-muted">{resultText(t, result)}</p>
            <Badge tone={won ? 'gold' : 'neutral'}>{t.moveCount(moves)}</Badge>
          </div>
          <div className="mt-6 flex flex-col gap-2 sm:flex-row">
            <button
              autoFocus
              onPointerEnter={() => play('hover')}
              onClick={() => {
                play('click');
                if (online) leave();
                else newGame();
              }} // online there is no rematch: the room is left
              className={`${BUTTON.gold} flex-1`}
            >
              <RotateCcw className="size-4" />
              {online ? t.mainMenu : t.newGame}
            </button>
            <button
              onPointerEnter={() => play('hover')}
              onClick={() => {
                play('click');
                setClosed(true);
              }}
              className={`${BUTTON.secondary} flex-1`}
            >
              {t.viewBoard}
            </button>
          </div>
        </Modal>
      )}
    </AnimatePresence>
  );
}
