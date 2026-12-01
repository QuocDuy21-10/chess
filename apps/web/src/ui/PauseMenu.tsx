'use client';

import { useState } from 'react';
import { play } from '@/audio/audio';
import { useComputer } from '@/engine/computer';
import { useOnline } from '@/net/online';
import { useGame } from '@/state/store';
import { FullscreenButton } from './Hud';
import { useT } from './i18n';
import { ChevronLeft, Flag, Gear, PlayIcon, RotateCcw } from './icons';
import { BUTTON } from './kit';
import { Modal } from './Modal';

/**
 * Two players and vs computer: Resume, Restart, Settings, Main menu; vs computer also Resign. Online the clocks
 * keep running behind it, Restart becomes Resign, and the main menu is offered only once the game is over, where
 * it leaves the room. On phones it also holds Full screen.
 */
export function PauseMenu(props: { onResume: () => void; onSettings: () => void; onMenu: () => void }) {
  const t = useT();
  const hasMoves = useGame((s) => s.history.length > 0);
  const animating = useGame((s) => s.phase === 'animating');
  const newGame = useGame((s) => s.newGame);
  const mode = useGame((s) => s.mode);
  const over = useGame((s) => s.result !== null);
  const leave = useOnline((s) => s.leave);
  const [confirming, setConfirming] = useState<'restart' | 'resign' | null>(null);
  const online = mode === 'online';
  const title = online ? t.menu : t.paused;

  function restart() {
    play('click');
    newGame();
    props.onResume();
  }

  function giveUp() {
    play('click');
    if (online) useOnline.getState().resign(); // the server tells both players, and the game-over dialog follows
    else useComputer.getState().resign();
    props.onResume();
  }

  // Neither can be undone, so both ask first: a restart loses the game, a resignation ends it.
  const confirm = confirming && (
    <div role="group" aria-label={confirming === 'resign' ? t.resignConfirm : t.restartConfirm} className="flex items-center gap-2 rounded-lg border border-gold/25 bg-ink/60 p-2.5">
      <span className="flex-1 text-sm font-medium text-ivory">{confirming === 'resign' ? t.resignConfirm : t.restartConfirm}</span>
      <button
        autoFocus
        onClick={confirming === 'resign' ? giveUp : restart}
        disabled={animating}
        className={confirming === 'resign' ? BUTTON.danger : BUTTON.secondary}
      >
        {t.yes}
      </button>
      <button
        onClick={() => {
          play('click');
          setConfirming(null);
        }}
        className={BUTTON.secondary}
      >
        {t.no}
      </button>
    </div>
  );

  return (
    <Modal label={title} onCancel={props.onResume}>
      <h2 className="mb-5 font-display text-3xl font-bold text-ivory">{title}</h2>
      <div className="flex flex-col gap-2.5">
        <button
          autoFocus
          onPointerEnter={() => play('hover')}
          onClick={() => {
            play('click');
            props.onResume();
          }}
          className={BUTTON.gold}
        >
          <PlayIcon className="size-4 fill-current" />
          {t.resume}
        </button>
        {confirm ||
          (!(online && over) && (
            <>
              {!online && (
                <button
                  onPointerEnter={() => play('hover')}
                  onClick={() => {
                    play('click');
                    if (hasMoves) setConfirming('restart');
                    else restart();
                  }}
                  disabled={animating}
                  className={BUTTON.secondary}
                >
                  <RotateCcw className="size-4" />
                  {t.restart}
                </button>
              )}
              {mode !== 'local' && !over && (
                <button
                  onPointerEnter={() => play('hover')}
                  onClick={() => {
                    play('click');
                    setConfirming('resign');
                  }}
                  disabled={animating}
                  className={`${BUTTON.secondary} hover:border-danger/50 hover:text-danger`}
                >
                  <Flag className="size-4" />
                  {t.resign}
                </button>
              )}
            </>
          ))}
        <button
          onPointerEnter={() => play('hover')}
          onClick={() => {
            play('click');
            props.onSettings();
          }}
          className={BUTTON.secondary}
        >
          <Gear className="size-4" />
          {t.settings}
        </button>
        <div className="flex justify-center landscape:hidden">
          <FullscreenButton showLabel />
        </div>
        {(!online || over) && (
          <button
            onPointerEnter={() => play('hover')}
            onClick={() => {
              play('click');
              if (online) leave();
              else props.onMenu();
            }}
            className={BUTTON.ghost}
          >
            <ChevronLeft className="size-4" />
            {t.mainMenu}
          </button>
        )}
      </div>
    </Modal>
  );
}
