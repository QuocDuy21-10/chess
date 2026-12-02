'use client';

import { useState } from 'react';
import { useComputer } from '@/engine/computer';
import { useOnline } from '@/net/online';
import { useGame } from '@/state/store';
import { FullscreenButton } from './Hud';
import { useT } from './i18n';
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
    newGame();
    props.onResume();
  }

  function giveUp() {
    if (online) useOnline.getState().resign(); // the server tells both players, and the game-over dialog follows
    else useComputer.getState().resign();
    props.onResume();
  }

  // Neither can be undone, so both ask first: a restart loses the game, a resignation ends it.
  const confirm = confirming && (
    <div role="group" aria-label={confirming === 'resign' ? t.resignConfirm : t.restartConfirm} className="flex items-center gap-2 rounded-md border border-line bg-ink/40 p-2">
      <span className="flex-1 text-sm">{confirming === 'resign' ? t.resignConfirm : t.restartConfirm}</span>
      <button
        autoFocus
        onClick={confirming === 'resign' ? giveUp : restart}
        disabled={animating}
        className={confirming === 'resign' ? BUTTON.danger : BUTTON.secondary}
      >
        {t.yes}
      </button>
      <button onClick={() => setConfirming(null)} className={BUTTON.secondary}>
        {t.no}
      </button>
    </div>
  );

  return (
    <Modal label={title} onCancel={props.onResume}>
      <h2 className="mb-5 font-display text-3xl font-semibold text-ivory">{title}</h2>
      <div className="flex flex-col gap-2">
        <button autoFocus onClick={props.onResume} className={BUTTON.gold}>
          {t.resume}
        </button>
        {confirm ||
          (!(online && over) && (
            <>
              {!online && (
                <button onClick={hasMoves ? () => setConfirming('restart') : restart} disabled={animating} className={BUTTON.secondary}>
                  {t.restart}
                </button>
              )}
              {mode !== 'local' && !over && (
                <button onClick={() => setConfirming('resign')} disabled={animating} className={BUTTON.secondary}>
                  {t.resign}
                </button>
              )}
            </>
          ))}
        <button onClick={props.onSettings} className={BUTTON.secondary}>
          {t.settings}
        </button>
        <div className="flex justify-center landscape:hidden">
          <FullscreenButton showLabel />
        </div>
        {(!online || over) && (
          <button onClick={online ? leave : props.onMenu} className={BUTTON.ghost}>
            {t.mainMenu}
          </button>
        )}
      </div>
    </Modal>
  );
}
