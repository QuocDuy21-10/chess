'use client';

import { AnimatePresence, LazyMotion, MotionConfig } from 'motion/react';
import dynamic from 'next/dynamic';
import { useEffect, useState } from 'react';
import { setMusic, setPaused } from '@/audio/audio';
import { civ, CIV_IDS } from '@/civs';
import { musicFor } from '@/civs/music';
import { useComputer } from '@/engine/computer';
import { useOnline } from '@/net/online';
import { useSettings } from '@/state/settings';
import { useGame } from '@/state/store';
import { Cinematic } from './Cinematic';
import { GameOverModal } from './GameOverModal';
import { Hud } from './Hud';
import { CheckToast } from './hud/CheckToast';
import { useT } from './i18n';
import { MainMenu } from './MainMenu';
import { PauseMenu } from './PauseMenu';
import { PromotionChooser } from './PromotionChooser';
import { Settings } from './Settings';

// The 3D scene needs the browser, so it is never rendered on the server.
const Scene = dynamic(() => import('@/scene/Scene'), {
  ssr: false,
  loading: () => <Loading />,
});

function Loading() {
  return <p className="grid h-full place-items-center text-muted motion-safe:animate-pulse">{useT().loading}</p>;
}

const loadMotion = () => import('./motionFeatures').then((mod) => mod.default);

export function Game() {
  // The scene stays mounted behind every screen, so switching screens never rebuilds it or loses a game.
  const [screen, setScreen] = useState<'menu' | 'playing' | 'paused'>('menu');
  const [settingsOpen, setSettingsOpen] = useState(false);
  const menu = screen === 'menu';

  // After mount, not at store creation, so the server and first client render agree.
  useEffect(() => void useSettings.persist.rehydrate(), []);

  const lang = useSettings((s) => s.lang);
  useEffect(() => {
    document.documentElement.lang = lang;
  }, [lang]);

  const reduceMotion = useSettings((s) => s.reduceMotion);
  // The CSS rule in globals.css that stills transitions reads this attribute.
  useEffect(() => void document.documentElement.toggleAttribute('data-reduce-motion', reduceMotion), [reduceMotion]);

  useEffect(() => setPaused(screen === 'paused'), [screen]);

  const mode = useGame((s) => s.mode);
  const seat = useGame((s) => s.seat);
  const turn = useGame((s) => s.turn);
  const white = useGame((s) => s.armies.w);
  const black = useGame((s) => s.armies.b);
  const mine = useSettings((s) => s.civ);
  // The tracks are set in the same task as the click that starts a game, which iOS needs to let a new one play.
  useEffect(() => {
    const { play, focus } = musicFor({ menu: screen === 'menu', mode, seat, turn, armies: { w: white, b: black }, mine });
    setMusic(
      play.map((id) => civ(id).music),
      civ(focus).music,
    );
  }, [screen, mode, seat, turn, white, black, mine]);

  // An invite link names its room in the address. With one civilization it joins straight away; with a choice,
  // the online panel asks for the player's army first.
  useEffect(() => {
    const room = new URLSearchParams(window.location.search).get('room');
    if (!room) return;
    if (CIV_IDS.length > 1) useOnline.setState({ invite: room });
    else useOnline.getState().join(room);
  }, []);

  // Online, the server decides when the board shows: once both players are in the room.
  useEffect(
    () =>
      useOnline.subscribe((now, before) => {
        if (now.status !== before.status) setScreen(now.status === 'playing' ? 'playing' : 'menu');
      }),
    [],
  );

  // The computer's clocks run, and it plays, only while the board is on screen.
  useEffect(() => {
    useComputer.getState().setOnScreen(screen === 'playing');
  }, [screen]);

  // An engine that fails sends the player to the menu, where the computer panel says so.
  useEffect(
    () =>
      useComputer.subscribe((now, before) => {
        if (now.error && !before.error) setScreen('menu');
      }),
    [],
  );

  // Escape pauses. An open dialog (promotion, game over, the pause menu itself) handles its own Escape.
  useEffect(() => {
    if (screen !== 'playing') return;
    const onKey = (event: KeyboardEvent) => {
      if (event.key !== 'Escape' || document.querySelector('dialog[open]')) return;
      event.preventDefault(); // or this same key press would close the pause menu it has just opened
      setScreen('paused');
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [screen]);

  return (
    <LazyMotion features={loadMotion} strict>
      <MotionConfig reducedMotion={reduceMotion ? 'always' : 'user'}>
        <main className="relative h-dvh overflow-hidden bg-navy text-ivory">
          {/* Behind the lobby the scene takes the whole window and the HUD is not drawn. */}
          <div
            inert={menu}
            className={
              menu
                ? 'h-full'
                : "grid h-full grid-rows-[auto_minmax(0,1fr)_auto_auto_auto] [grid-template-areas:'opp'_'board'_'status'_'me'_'bar'] landscape:grid-cols-[minmax(0,1fr)_19rem] landscape:grid-rows-[auto_auto_auto_auto_minmax(0,1fr)_auto_auto] landscape:[grid-template-areas:'board_icons'_'board_opp'_'board_status'_'board_input'_'board_moves'_'board_me'_'board_actions'] xl:landscape:grid-cols-[minmax(0,1fr)_21rem] short:landscape:grid-cols-[minmax(0,1fr)_15.5rem]"
            }
          >
            {/* the side panel's surface, behind its grid items */}
            {!menu && (
              <div
                aria-hidden
                className="pointer-events-none z-0 hidden border-l border-gold/20 bg-surface/95 shadow-[-12px_0_32px_-16px_rgb(0_0_0/0.6)] backdrop-blur-xl landscape:block landscape:[grid-area:1/2/-1/3]"
              />
            )}
            <div className="relative h-full min-h-0 min-w-0 [grid-area:board]">
              <Scene orbit={menu} />
              <Cinematic />
              <CheckToast />
            </div>
            {!menu && <Hud onPause={() => setScreen('paused')} />}
          </div>
          <AnimatePresence>
            {screen === 'menu' && <MainMenu key="menu" onPlay={() => setScreen('playing')} onSettings={() => setSettingsOpen(true)} />}
          </AnimatePresence>
          <AnimatePresence>
            {screen === 'paused' && (
              <PauseMenu
                key="pause"
                onResume={() => setScreen('playing')}
                onSettings={() => setSettingsOpen(true)}
                onMenu={() => setScreen('menu')}
              />
            )}
          </AnimatePresence>
          {/* Rendered after the pause menu so its dialog opens on top of it. */}
          <AnimatePresence>{settingsOpen && <Settings key="settings" onClose={() => setSettingsOpen(false)} />}</AnimatePresence>
          <PromotionChooser />
          <GameOverModal />
        </main>
      </MotionConfig>
    </LazyMotion>
  );
}
