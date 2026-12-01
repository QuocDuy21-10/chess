'use client';

import { AnimatePresence } from 'motion/react';
import { useEffect, useId, useRef, useState, type FormEvent } from 'react';
import { play } from '@/audio/audio';
import { useComputer } from '@/engine/computer';
import { useOnline } from '@/net/online';
import { TEAM } from '@/scene/theme';
import { useSettings } from '@/state/settings';
import { isLocked, undoPlies, useGame } from '@/state/store';
import { PlayerCard } from './hud/PlayerCard';
import { resultText, useT } from './i18n';
import { Expand, Flag, Flip, List, Menu, Pause, Shrink, SoundOff, SoundOn, Undo } from './icons';
import { Badge, BUTTON, FIELD, IconButton } from './kit';
import { Modal } from './Modal';
import { useFullscreen } from './useFullscreen';

/**
 * Grid items for Game.tsx's layout, each rendered once. Landscape: a side panel (icons, opponent, status,
 * move input, move list, you, actions). Portrait: opponent strip, board, status, you, bottom bar; the move
 * list and input live in a drawer.
 */
export function Hud({ onPause }: { onPause: () => void }) {
  const t = useT();
  const side = useSettings((s) => s.side);
  const seat = useGame((s) => s.seat);
  const near = seat ?? side; // the army nearest the camera, as CameraRig places it
  const far = near === 'w' ? 'b' : 'w';
  const [drawer, setDrawer] = useState(false);
  const [resigning, setResigning] = useState(false);

  return (
    <>
      <div className="relative z-10 flex items-center justify-between gap-1 border-b border-line/50 px-3 py-2 [grid-area:icons] portrait:hidden">
        <PauseButton onPause={onPause} />
        <div className="flex gap-1">
          <SoundButton />
          <FlipButton />
          <FullscreenButton />
        </div>
      </div>
      <PlayerCard color={far} className="z-10 [grid-area:opp] portrait:pt-[max(0.5rem,env(safe-area-inset-top))]" />
      <Status />
      <div className="relative z-10 px-3 py-2 [grid-area:input] portrait:hidden short:landscape:py-1">
        <MoveInput />
      </div>
      <div className="relative z-10 flex min-h-0 flex-col px-3 [grid-area:moves] portrait:hidden">
        <MoveList />
      </div>
      <PlayerCard color={near} className="z-10 [grid-area:me]" />
      <div className="relative z-10 flex gap-2 border-t border-line/50 p-3 pb-[max(0.75rem,env(safe-area-inset-bottom))] [grid-area:actions] portrait:hidden short:landscape:py-2">
        <UndoButton />
        <ResignButton onResign={() => setResigning(true)} />
      </div>
      <nav
        aria-label={t.gameControls}
        className="relative z-10 flex justify-around border-t border-gold/20 bg-surface/95 px-2 pt-1 pb-[max(0.25rem,env(safe-area-inset-bottom))] backdrop-blur-lg [grid-area:bar] landscape:hidden"
      >
        <IconButton showLabel label={t.moves} icon={<List />} onClick={() => setDrawer(true)} />
        <UndoButton showLabel />
        <FlipButton showLabel />
        <SoundButton showLabel />
        <PauseButton onPause={onPause} showLabel />
      </nav>

      <AnimatePresence>
        {drawer && (
          <Modal key="moves" sheet label={t.moves} onCancel={() => setDrawer(false)}>
            <div className="flex max-h-[70dvh] flex-col gap-4">
              <div aria-hidden className="mx-auto h-1 w-10 rounded-full bg-line" />
              <MoveInput />
              <MoveList />
              <button
                onClick={() => {
                  play('click');
                  setDrawer(false);
                }}
                className={BUTTON.secondary}
              >
                {t.close}
              </button>
            </div>
          </Modal>
        )}
      </AnimatePresence>
      <AnimatePresence>{resigning && <ResignDialog key="resign" onClose={() => setResigning(false)} />}</AnimatePresence>
    </>
  );
}

function PauseButton({ onPause, showLabel }: { onPause: () => void; showLabel?: boolean }) {
  const t = useT();
  const online = useGame((s) => s.mode === 'online');
  // an online game cannot be paused: the clocks keep running
  return <IconButton showLabel={showLabel} label={online ? t.menu : t.pause} icon={online ? <Menu /> : <Pause />} onClick={onPause} />;
}

function SoundButton({ showLabel }: { showLabel?: boolean }) {
  const t = useT();
  const muted = useSettings((s) => s.muted);
  const update = useSettings((s) => s.update);
  return (
    <IconButton
      showLabel={showLabel}
      label={t.sound}
      pressed={!muted}
      icon={muted ? <SoundOff /> : <SoundOn />}
      onClick={() => update({ muted: !muted })}
    />
  );
}

/** Two-player games only: elsewhere the camera stays behind the player's own army. */
function FlipButton({ showLabel }: { showLabel?: boolean }) {
  const t = useT();
  const local = useGame((s) => s.mode === 'local');
  const animating = useGame((s) => s.phase === 'animating'); // a fight is using the camera
  const side = useSettings((s) => s.side);
  const update = useSettings((s) => s.update);
  if (!local) return null;
  return (
    <IconButton showLabel={showLabel} label={t.flip} icon={<Flip />} disabled={animating} onClick={() => update({ side: side === 'w' ? 'b' : 'w' })} />
  );
}

export function FullscreenButton({ showLabel }: { showLabel?: boolean }) {
  const t = useT();
  const { active, supported, toggle } = useFullscreen();
  if (!supported) return null;
  return (
    <IconButton
      showLabel={showLabel}
      label={active ? t.exitFullscreen : t.fullscreen}
      icon={active ? <Shrink /> : <Expand />}
      onClick={toggle}
    />
  );
}

function Status() {
  const t = useT();
  const turn = useGame((s) => s.turn);
  const inCheck = useGame((s) => s.inCheck);
  const latest = useGame((s) => s.history.at(-1));
  const result = useGame((s) => s.result);
  const online = useGame((s) => s.mode === 'online');
  const connected = useOnline((s) => s.connected);
  const opponentOnline = useOnline((s) => s.opponentOnline);
  const mover = t.team[turn === 'w' ? 'b' : 'w']; // who made the latest move
  const outcome = result && resultText(t, result);
  // Online, while the game is live: say so when either player has lost the server.
  const trouble = !online || result ? null : !connected ? t.reconnecting : !opponentOnline ? t.opponentOffline : null;

  return (
    <div className="relative z-10 border-b border-line/50 bg-surface/85 px-3 py-1.5 text-sm [grid-area:status] landscape:border-0 landscape:bg-transparent landscape:py-2 landscape:text-sm short:landscape:py-1">
      <div className="flex flex-wrap items-center justify-between gap-2 rounded-md border border-line/60 bg-ink/45 px-3 py-1.5 text-ivory">
        <p className="flex items-center gap-2 font-medium">
          {!result && <span aria-hidden className="size-2.5 shrink-0 rounded-full ring-1 ring-white/20" style={{ background: TEAM[turn] }} />}
          <span>{outcome ?? t.toMove(t.team[turn])}</span>
        </p>
        {!result && inCheck && <Badge tone="danger">{t.check}</Badge>}
      </div>
      {trouble && (
        <p role="status" className="mt-1 text-xs font-medium text-gold-light">
          {trouble}
        </p>
      )}
      <p aria-live="polite" className="sr-only">
        {latest && t.played(mover, latest)} {outcome}
      </p>
    </div>
  );
}

function UndoButton({ showLabel }: { showLabel?: boolean }) {
  const t = useT();
  const undo = useGame((s) => s.undo);
  const possible = useGame((s) => undoPlies(s) > 0);
  const online = useGame((s) => s.mode === 'online');
  if (online) return null; // a move made online cannot be taken back
  if (showLabel) return <IconButton showLabel label={t.undo} icon={<Undo />} onClick={undo} disabled={!possible} />;
  return (
    <button
      onPointerEnter={() => play('hover')}
      onClick={() => {
        play('click');
        undo();
      }}
      disabled={!possible}
      className={`${BUTTON.secondary} flex-1`}
    >
      <Undo />
      {t.undo}
    </button>
  );
}

/** Against the computer and online, while the game is on. Asks first: a resignation ends the game. */
function ResignButton({ onResign }: { onResign: () => void }) {
  const t = useT();
  const shown = useGame((s) => s.mode !== 'local' && s.result === null);
  const animating = useGame((s) => s.phase === 'animating');
  if (!shown) return null;
  return (
    <button
      onPointerEnter={() => play('hover')}
      onClick={() => {
        play('click');
        onResign();
      }}
      disabled={animating}
      className={`${BUTTON.ghost} flex-1 hover:text-danger`}
    >
      <Flag />
      {t.resign}
    </button>
  );
}

function ResignDialog({ onClose }: { onClose: () => void }) {
  const t = useT();
  const online = useGame((s) => s.mode === 'online');
  const over = useGame((s) => s.result !== null);
  // useComputer.resign() does nothing while a move animates, so Yes waits for the computer's move to land
  const waiting = useGame((s) => s.mode === 'computer' && s.phase === 'animating');
  // a mate or a flag can end the game while the question is still open
  useEffect(() => {
    if (over) onClose();
  }, [over, onClose]);
  function confirm() {
    play('click');
    if (online) useOnline.getState().resign(); // the server tells both players, and the game-over dialog follows
    else useComputer.getState().resign();
    onClose();
  }
  return (
    <Modal label={t.resignConfirm} onCancel={onClose}>
      <h2 className="font-display text-2xl font-bold text-ivory">{t.resignConfirm}</h2>
      <div className="mt-6 flex gap-2">
        <button onClick={confirm} disabled={waiting} className={`${BUTTON.danger} flex-1`}>
          {t.yes}
        </button>
        <button
          autoFocus
          onClick={() => {
            play('click');
            onClose();
          }}
          className={`${BUTTON.secondary} flex-1`}
        >
          {t.no}
        </button>
      </div>
    </Modal>
  );
}

function MoveInput() {
  const t = useT();
  const id = useId(); // the panel and the drawer can both be in the page
  const locked = useGame((s) => s.phase !== 'idle' || isLocked(s)); // online: also when it is not this device's turn
  const submitText = useGame((s) => s.submitText);
  const [text, setText] = useState('');
  const [error, setError] = useState('');

  function onSubmit(event: FormEvent) {
    event.preventDefault();
    if (locked) return;
    if (submitText(text)) {
      setText('');
      setError('');
    } else {
      play('error');
      setError(t.illegal(text));
    }
  }

  return (
    <form onSubmit={onSubmit} className="flex flex-col gap-1">
      <label htmlFor={id} className="text-xs font-medium tracking-wide text-muted uppercase short:landscape:sr-only">
        {t.typeMove}
      </label>
      <div className="flex gap-2">
        <input
          id={id}
          value={text}
          onChange={(event) => setText(event.target.value)}
          readOnly={locked} // not disabled: that would drop keyboard focus after every move
          autoComplete="off"
          aria-describedby={error ? `${id}-error` : undefined}
          aria-invalid={error ? true : undefined}
          placeholder="Nf3 / g1f3"
          className={`${FIELD} flex-1 text-sm`}
        />
        <button disabled={locked} className={`${BUTTON.primary} px-3 text-sm`}>
          {t.move}
        </button>
      </div>
      {error && (
        <p id={`${id}-error`} role="alert" className="text-xs text-danger">
          {error}
        </p>
      )}
    </form>
  );
}

function MoveList() {
  const t = useT();
  const history = useGame((s) => s.history);
  const rows = [];
  for (let i = 0; i < history.length; i += 2) rows.push(history.slice(i, i + 2));

  // Keep the latest move in view.
  const latest = useRef<HTMLLIElement>(null);
  useEffect(() => void latest.current?.scrollIntoView({ block: 'nearest' }), [history.length]);

  return (
    <div className="flex min-h-0 flex-1 flex-col overflow-hidden rounded-lg border border-line/70 bg-ink/45">
      <ol aria-label={t.moves} className="game-scroll min-h-0 flex-1 overflow-y-auto p-1.5 text-sm tabular-nums">
        {rows.map(([first, second], i) => (
          <li
            key={i}
            ref={i === rows.length - 1 ? latest : undefined}
            className="grid grid-cols-[2.25rem_1fr_1fr] items-center gap-1.5 rounded-sm px-1.5 py-0.5 odd:bg-white/[0.02]"
          >
            <span className="text-xs font-medium text-subtle">{i + 1}.</span>
            {[first, second].map(
              (san, j) =>
                san && (
                  <span
                    key={j}
                    aria-current={i * 2 + j === history.length - 1 ? 'step' : undefined}
                    className="rounded-sm px-1.5 py-0.5 font-medium text-ivory/90 aria-[current=step]:bg-gold/20 aria-[current=step]:text-gold-light aria-[current=step]:ring-1 aria-[current=step]:ring-gold/40"
                  >
                    {san}
                  </span>
                ),
            )}
          </li>
        ))}
      </ol>
      {rows.length === 0 && (
        <p className="px-3 pb-3 text-center text-xs text-subtle">{t.noMovesYet}</p>
      )}
    </div>
  );
}
