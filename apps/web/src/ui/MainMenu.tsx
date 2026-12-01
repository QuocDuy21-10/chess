'use client';

import { AnimatePresence, m } from 'motion/react';
import { useEffect, useState, type ReactNode } from 'react';
import { play } from '@/audio/audio';
import { useComputer } from '@/engine/computer';
import { prefetchEngine } from '@/engine/prefetch';
import { useAccount } from '@/net/account';
import { useOnline } from '@/net/online';
import { prefersReducedMotion, useSettings } from '@/state/settings';
import { nearAndFar, useGame } from '@/state/store';
import { BrandLogo } from './BrandLogo';
import { useT } from './i18n';
import { ChevronRight, Cpu, Gear, Globe, PlayIcon, RotateCcw, Sparkles, Users } from './icons';
import { Badge, BUTTON, CARD, IconButton } from './kit';
import { CivPicker } from './lobby/CivPicker';
import { ComputerPanel } from './lobby/ComputerPanel';
import { AccountChip, OnlinePanel } from './lobby/OnlinePanel';
import { Showcase } from './lobby/Showcase';
import { SidePicker } from './lobby/SidePicker';
import { EASE, rise } from './motion';
import { ProfilePanel } from './Profile';

type Panel = 'cards' | 'two' | 'computer' | 'online' | 'profile';

const scrollTo = (id: string) =>
  document.getElementById(id)?.scrollIntoView({ behavior: prefersReducedMotion() ? 'auto' : 'smooth', block: 'start' });

/** The opening screen over the orbiting scene. `onPlay` shows the board. */
export function MainMenu({ onPlay, onSettings }: { onPlay: () => void; onSettings: () => void }) {
  const t = useT();
  const computerOn = useComputer((s) => s.active);
  const computerFailed = useComputer((s) => s.error !== null);
  const stopComputer = useComputer((s) => s.stop);
  // A game against the computer can be resumed even before its first move.
  const inProgress = useGame((s) => s.history.length > 0 || s.result !== null) || computerOn;
  const animating = useGame((s) => s.phase === 'animating');
  const newGame = useGame((s) => s.newGame);
  const status = useOnline((s) => s.status);
  const failed = useOnline((s) => s.error !== null);
  const invite = useOnline((s) => s.invite);
  const [panel, setPanel] = useState<Panel>('cards');
  // Each time the menu opens: the rating may have moved since.
  useEffect(() => void useAccount.getState().load(), []);

  const profile = panel === 'profile' && status === 'off';
  // The online panel also shows while a room is being set up, to say why the last one ended, and for an invite.
  const online = !profile && (panel === 'online' || status !== 'off' || failed || invite !== null);
  // The computer panel also shows to say why the last game against the computer ended.
  const computer = !online && !profile && (panel === 'computer' || computerFailed);
  const active: Panel = profile ? 'profile' : online ? 'online' : computer ? 'computer' : panel === 'two' ? 'two' : 'cards';

  /** A new game in the current mode. Also plays the fade from black and the camera descent. */
  function again() {
    play('click');
    newGame();
    onPlay();
  }

  /** A two-player game. Leaving the computer resets the board by itself. */
  function twoPlayers() {
    play('click');
    const { side, civ, otherCiv } = useSettings.getState();
    // While a move animates newGame() does nothing: that game goes on, and keeps its armies.
    if (computerOn || useGame.getState().phase !== 'animating') useGame.setState({ armies: nearAndFar(side, civ, otherCiv) });
    if (computerOn) stopComputer();
    else newGame();
    onPlay();
  }

  /** The fastest way in: the computer, at the strength and time chosen last. */
  function playNow() {
    play('click');
    prefetchEngine();
    void useComputer.getState().start();
    onPlay();
  }

  function back() {
    play('click');
    setPanel('cards');
    useOnline.setState({ error: null, invite: null });
    useComputer.setState({ error: null });
  }

  const titles: Record<Exclude<Panel, 'cards'>, string> = {
    two: t.twoPlayers,
    computer: t.playComputer,
    online: t.playOnline,
    profile: t.profile,
  };

  // No fade in, and a plain headline and call to action: the static page shows them before any script has run.
  return (
    <m.div
      initial={false}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.25 }}
      className="game-scroll absolute inset-0 z-10 overflow-x-hidden overflow-y-auto"
    >
      {/* Atmospheric vignette keeping text readable while framing the orbiting 3D courtyard. */}
      <div
        aria-hidden
        className="pointer-events-none fixed inset-0 bg-[radial-gradient(ellipse_at_75%_45%,transparent_12%,rgb(9_13_20/0.65)_62%,rgb(9_13_20/0.94)_100%)] lg:bg-[linear-gradient(90deg,rgb(9_13_20/0.95)_0%,rgb(9_13_20/0.78)_44%,rgb(9_13_20/0.22)_100%)]"
      />
      <div className="relative mx-auto flex min-h-dvh max-w-7xl flex-col px-4 pt-[max(0.75rem,env(safe-area-inset-top))] pb-[max(1.5rem,env(safe-area-inset-bottom))] sm:px-8">
        <header className="flex items-center justify-between gap-4 rounded-xl border border-gold/15 bg-surface/55 px-4 py-2.5 shadow-card backdrop-blur-md">
          <BrandLogo />
          <div className="flex items-center gap-2">
            <AccountChip onOpen={() => setPanel('profile')} />
            <IconButton label={t.settings} icon={<Gear />} onClick={onSettings} />
          </div>
        </header>

        <section className="grid flex-1 items-center gap-10 py-8 lg:grid-cols-[minmax(0,1.05fr)_minmax(0,30rem)] lg:gap-16">
          <div className="flex flex-col items-start gap-6">
            <m.div {...rise(0)}>
              <Badge tone="gold" className="py-1 pr-3 pl-2.5">
                <Sparkles className="size-3.5" />
                {t.heroEyebrow}
              </Badge>
            </m.div>
            <h1 className="font-display text-display font-bold tracking-tight text-balance text-ivory drop-shadow-[0_4px_24px_rgb(0_0_0/0.75)]">
              {t.heroTitle}
            </h1>
            <m.p {...rise(1)} className="max-w-md text-base leading-relaxed text-muted sm:text-lg">
              {t.heroLead}
            </m.p>
            <div className="flex flex-wrap items-center gap-3">
              {inProgress ? (
                <>
                  <button
                    autoFocus
                    onPointerEnter={() => play('hover')}
                    onClick={() => {
                      play('click');
                      onPlay();
                    }}
                    className={`${BUTTON.gold} px-7 text-base`}
                  >
                    <PlayIcon className="size-4 fill-current" />
                    {t.resume}
                  </button>
                  <button
                    onPointerEnter={() => play('hover')}
                    onClick={again}
                    disabled={animating}
                    className={`${BUTTON.secondary} px-5`}
                  >
                    <RotateCcw className="size-4" />
                    {t.newGame}
                  </button>
                </>
              ) : (
                <button
                  autoFocus
                  onPointerEnter={() => {
                    play('hover');
                    prefetchEngine();
                  }}
                  onClick={playNow}
                  disabled={animating || status !== 'off'}
                  className={`${BUTTON.gold} px-7 text-base`}
                >
                  <PlayIcon className="size-4 fill-current" />
                  {t.playNow}
                </button>
              )}
            </div>
            <m.div {...rise(2)} className="flex flex-wrap gap-2 text-sm">
              <button
                onPointerEnter={() => play('hover')}
                onClick={() => {
                  play('click');
                  scrollTo('modes');
                }}
                className={BUTTON.ghost}
              >
                {t.chooseMode}
              </button>
              <button
                onPointerEnter={() => play('hover')}
                onClick={() => {
                  play('click');
                  scrollTo('how');
                }}
                className={BUTTON.ghost}
              >
                {t.howItPlays}
              </button>
            </m.div>
          </div>

          <div id="modes" className="scroll-mt-6">
            <AnimatePresence mode="wait" initial={false}>
              {active === 'cards' ? (
                <m.ul
                  key="cards"
                  initial={{ opacity: 0, y: 12 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -8 }}
                  transition={{ duration: 0.25, ease: EASE }}
                  className="grid gap-3 md:grid-cols-3 lg:grid-cols-1"
                >
                  <li>
                    <ModeCard
                      icon={<Users className="size-6" />}
                      badge={t.localBadge}
                      tone="emerald"
                      title={t.twoPlayers}
                      description={t.modeTwoDesc}
                      onClick={() => {
                        play('click');
                        setPanel('two');
                      }}
                    />
                  </li>
                  <li>
                    <ModeCard
                      icon={<Cpu className="size-6" />}
                      badge={t.aiBadge}
                      tone="gold"
                      title={t.playComputer}
                      description={t.modeComputerDesc}
                      onClick={() => {
                        play('click');
                        prefetchEngine();
                        setPanel('computer');
                      }}
                    />
                  </li>
                  <li>
                    <ModeCard
                      icon={<Globe className="size-6" />}
                      badge={t.onlineBadge}
                      tone="neutral"
                      title={t.playOnline}
                      description={t.modeOnlineDesc}
                      onClick={() => {
                        play('click');
                        setPanel('online');
                      }}
                    />
                  </li>
                </m.ul>
              ) : (
                <m.div
                  key={active}
                  initial={{ opacity: 0, y: 12 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -8 }}
                  transition={{ duration: 0.25, ease: EASE }}
                  className={`${CARD} relative flex flex-col gap-4 overflow-hidden p-5 sm:p-6`}
                >
                  <div aria-hidden className="pointer-events-none absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-gold/60 to-transparent" />
                  <h2 className="font-display text-2xl font-bold tracking-wide text-ivory">{titles[active]}</h2>
                  {active === 'profile' ? (
                    <ProfilePanel onBack={() => setPanel('online')} />
                  ) : active === 'online' ? (
                    <OnlinePanel
                      onBack={back}
                      onProfile={() => {
                        play('click');
                        useOnline.setState({ error: null });
                        setPanel('profile');
                      }}
                    />
                  ) : active === 'computer' ? (
                    <ComputerPanel onBack={back} onPlay={onPlay} />
                  ) : (
                    <>
                      <SidePicker />
                      <CivPicker setting="civ" />
                      <CivPicker setting="otherCiv" />
                      <button autoFocus onClick={twoPlayers} className={BUTTON.gold}>
                        {t.start}
                      </button>
                      <button onClick={back} className={BUTTON.secondary}>
                        {t.back}
                      </button>
                    </>
                  )}
                </m.div>
              )}
            </AnimatePresence>
          </div>
        </section>

        <Showcase />
      </div>
    </m.div>
  );
}

/** One way to play. Its accessible name is its title followed by its description. */
function ModeCard(props: {
  icon: ReactNode;
  badge: string;
  tone: 'emerald' | 'gold' | 'neutral';
  title: string;
  description: string;
  onClick: () => void;
}) {
  return (
    <m.button
      whileHover={{ y: -3 }}
      whileTap={{ scale: 0.985 }}
      onPointerEnter={() => play('hover')}
      onClick={props.onClick}
      className="group relative flex w-full cursor-pointer items-center gap-4 overflow-hidden rounded-lg border border-gold/20 bg-surface/85 p-4 text-left shadow-card backdrop-blur-lg transition-colors duration-150 hover:border-gold/55 hover:bg-surface-2/90 md:h-full md:flex-col md:items-start lg:flex-row lg:items-center"
    >
      <span
        aria-hidden
        className="grid size-12 shrink-0 place-items-center rounded-md border border-emerald/40 bg-gradient-to-b from-emerald-deep to-ink text-emerald-bright shadow-inner transition-colors group-hover:border-gold/50 group-hover:text-gold-light"
      >
        {props.icon}
      </span>
      <span className="min-w-0 flex-1">
        <span className="flex flex-wrap items-center gap-2">
          <span className="font-display text-xl font-bold text-ivory">{props.title}</span>
          <Badge tone={props.tone}>{props.badge}</Badge>
        </span>
        <span className="mt-0.5 block text-sm text-muted">{props.description}</span>
      </span>
      <ChevronRight className="size-5 text-gold/70 transition-transform group-hover:translate-x-1 group-hover:text-gold-light md:hidden lg:block" />
    </m.button>
  );
}
