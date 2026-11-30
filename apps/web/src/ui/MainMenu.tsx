'use client';

import { AnimatePresence, m } from 'motion/react';
import { useEffect, useState, type ReactNode } from 'react';
import { useComputer } from '@/engine/computer';
import { prefetchEngine } from '@/engine/prefetch';
import { useAccount } from '@/net/account';
import { useOnline } from '@/net/online';
import { prefersReducedMotion, useSettings } from '@/state/settings';
import { nearAndFar, useGame } from '@/state/store';
import { useT } from './i18n';
import { ChevronRight, Cpu, Crown, Gear, Globe, Users } from './icons';
import { BUTTON, CARD, IconButton } from './kit';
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
    newGame();
    onPlay();
  }

  /** A two-player game. Leaving the computer resets the board by itself. */
  function twoPlayers() {
    const { side, civ, otherCiv } = useSettings.getState();
    // While a move animates newGame() does nothing: that game goes on, and keeps its armies.
    if (computerOn || useGame.getState().phase !== 'animating') useGame.setState({ armies: nearAndFar(side, civ, otherCiv) });
    if (computerOn) stopComputer();
    else newGame();
    onPlay();
  }

  /** The fastest way in: the computer, at the strength and time chosen last. */
  function playNow() {
    prefetchEngine();
    void useComputer.getState().start();
    onPlay();
  }

  function back() {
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
      className="absolute inset-0 z-10 overflow-x-hidden overflow-y-auto"
    >
      {/* Keeps text readable over the orbiting scene. */}
      <div
        aria-hidden
        className="pointer-events-none fixed inset-0 bg-gradient-to-b from-ink/85 via-ink/55 to-ink/95 lg:bg-gradient-to-r lg:from-ink/95 lg:via-ink/70 lg:to-ink/10"
      />
      <div className="relative mx-auto flex min-h-dvh max-w-7xl flex-col px-4 pt-[max(0.75rem,env(safe-area-inset-top))] pb-[max(1.5rem,env(safe-area-inset-bottom))] sm:px-8">
        <header className="flex items-center justify-between gap-4 py-2">
          <span className="flex items-center gap-2 font-display text-2xl font-semibold text-gold-light">
            <Crown className="size-6 text-gold" />
            {t.title}
          </span>
          <div className="flex items-center gap-2">
            <AccountChip onOpen={() => setPanel('profile')} />
            <IconButton label={t.settings} icon={<Gear />} onClick={onSettings} />
          </div>
        </header>

        <section className="grid flex-1 items-center gap-10 py-8 lg:grid-cols-[minmax(0,1fr)_minmax(0,30rem)] lg:gap-16">
          <div className="flex flex-col items-start gap-6">
            <m.p {...rise(0)} className="text-xs font-semibold tracking-[0.2em] text-gold uppercase">
              {t.heroEyebrow}
            </m.p>
            <h1 className="font-display text-display font-semibold text-balance text-ivory">{t.heroTitle}</h1>
            <m.p {...rise(1)} className="max-w-md text-lg text-muted">
              {t.heroLead}
            </m.p>
            <div className="flex flex-wrap gap-3">
              {inProgress ? (
                <>
                  <button autoFocus onClick={onPlay} className={`${BUTTON.gold} px-6`}>
                    {t.resume}
                  </button>
                  <button onClick={again} disabled={animating} className={BUTTON.secondary}>
                    {t.newGame}
                  </button>
                </>
              ) : (
                <button
                  autoFocus
                  onPointerEnter={prefetchEngine}
                  onClick={playNow}
                  disabled={animating || status !== 'off'}
                  className={`${BUTTON.gold} px-6 text-base`}
                >
                  {t.playNow}
                </button>
              )}
            </div>
            <m.div {...rise(2)} className="flex gap-2 text-sm">
              <button onClick={() => scrollTo('modes')} className={BUTTON.ghost}>
                {t.chooseMode}
              </button>
              <button onClick={() => scrollTo('how')} className={BUTTON.ghost}>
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
                    <ModeCard icon={<Users className="size-6" />} title={t.twoPlayers} description={t.modeTwoDesc} onClick={() => setPanel('two')} />
                  </li>
                  <li>
                    <ModeCard
                      icon={<Cpu className="size-6" />}
                      title={t.playComputer}
                      description={t.modeComputerDesc}
                      onClick={() => {
                        prefetchEngine();
                        setPanel('computer');
                      }}
                    />
                  </li>
                  <li>
                    <ModeCard icon={<Globe className="size-6" />} title={t.playOnline} description={t.modeOnlineDesc} onClick={() => setPanel('online')} />
                  </li>
                </m.ul>
              ) : (
                <m.div
                  key={active}
                  initial={{ opacity: 0, y: 12 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -8 }}
                  transition={{ duration: 0.25, ease: EASE }}
                  className={`${CARD} flex flex-col gap-4 p-5 sm:p-6`}
                >
                  <h2 className="font-display text-2xl font-semibold text-ivory">{titles[active]}</h2>
                  {active === 'profile' ? (
                    <ProfilePanel onBack={() => setPanel('online')} />
                  ) : active === 'online' ? (
                    <OnlinePanel
                      onBack={back}
                      onProfile={() => {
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
                      <button autoFocus onClick={twoPlayers} className={BUTTON.primary}>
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
function ModeCard(props: { icon: ReactNode; title: string; description: string; onClick: () => void }) {
  return (
    <m.button
      whileHover={{ y: -3 }}
      whileTap={{ scale: 0.98 }}
      onClick={props.onClick}
      className="group flex w-full items-center gap-4 rounded-lg border border-gold/15 bg-surface/95 p-4 text-left shadow-card transition-colors duration-150 hover:border-gold/45 hover:bg-surface-2/95 md:h-full md:flex-col md:items-start lg:flex-row lg:items-center"
    >
      <span aria-hidden className="grid size-12 shrink-0 place-items-center rounded-md bg-emerald-deep text-emerald-bright ring-1 ring-emerald/40 transition-colors group-hover:text-gold-light">
        {props.icon}
      </span>
      <span className="min-w-0 flex-1">
        <span className="block font-display text-xl font-semibold text-ivory">{props.title}</span>
        <span className="block text-sm text-muted">{props.description}</span>
      </span>
      <ChevronRight className="size-5 text-gold transition-transform group-hover:translate-x-1 md:hidden lg:block" />
    </m.button>
  );
}
