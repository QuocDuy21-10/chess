'use client';

import { AnimatePresence, LazyMotion, MotionConfig } from 'motion/react';
import dynamic from 'next/dynamic';
import { useEffect, useState } from 'react';
import { setPaused } from '@/audio/audio';
import { useComputer } from '@/engine/computer';
import { useOnline } from '@/net/online';
import { useSettings } from '@/state/settings';
import { Cinematic } from './Cinematic';
import { GameOverModal } from './GameOverModal';
import { Hud } from './Hud';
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

  // An invite link names its room in the address. Opening it joins that room straight away.
  useEffect(() => {
    const room = new URLSearchParams(window.location.search).get('room');
    if (room) useOnline.getState().join(room);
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
          <div inert={screen === 'menu'} className="flex h-full flex-col landscape:flex-row">
            <div className="relative min-h-0 min-w-0 flex-1">
              <Scene orbit={screen === 'menu'} />
              <Cinematic />
            </div>
            <Hud onPause={() => setScreen('paused')} />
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
