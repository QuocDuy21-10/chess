'use client';

import { TIME_CONTROLS } from '@chess/shared/protocol';
import { AnimatePresence, m } from 'motion/react';
import { useEffect, useRef, useState, type ReactNode } from 'react';
import { useComputer } from '@/engine/computer';
import { prefetchEngine } from '@/engine/prefetch';
import { useAccount } from '@/net/account';
import { useOnline } from '@/net/online';
import { serverUrl } from '@/net/server';
import { prefersReducedMotion } from '@/state/settings';
import { useGame } from '@/state/store';
import { useT } from './i18n';
import { ChevronRight, Cpu, Crown, Gear, Globe, Users } from './icons';
import { BUTTON, CARD, FIELD, IconButton } from './kit';
import { ComputerPanel } from './lobby/ComputerPanel';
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
  const [panel, setPanel] = useState<Panel>('cards');
  // Each time the menu opens: the rating may have moved since.
  useEffect(() => void useAccount.getState().load(), []);

  const profile = panel === 'profile' && status === 'off';
  // The online panel also shows while a room is being set up, and to say why the last one ended.
  const online = !profile && (panel === 'online' || status !== 'off' || failed);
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
    useOnline.setState({ error: null });
    useComputer.setState({ error: null });
  }

  const titles: Record<Exclude<Panel, 'cards'>, string> = {
    two: t.twoPlayers,
    computer: t.playComputer,
    online: t.playOnline,
    profile: t.profile,
  };

  return (
    <m.div
      initial={{ opacity: 0 }}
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
            {/* AccountChip joins here in Task 7 */}
            <IconButton label={t.settings} icon={<Gear />} onClick={onSettings} />
          </div>
        </header>

        <section className="grid flex-1 items-center gap-10 py-8 lg:grid-cols-[minmax(0,1fr)_minmax(0,30rem)] lg:gap-16">
          <div className="flex flex-col items-start gap-6">
            <m.p {...rise(0)} className="text-xs font-semibold tracking-[0.2em] text-gold uppercase">
              {t.heroEyebrow}
            </m.p>
            <m.h1 {...rise(1)} className="font-display text-display font-semibold text-balance text-ivory">
              {t.heroTitle}
            </m.h1>
            <m.p {...rise(2)} className="max-w-md text-lg text-muted">
              {t.heroLead}
            </m.p>
            <m.div {...rise(3)} className="flex flex-wrap gap-3">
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
            </m.div>
            <m.div {...rise(4)} className="flex gap-2 text-sm">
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
      className="group flex w-full items-center gap-4 rounded-lg border border-gold/15 bg-surface/85 p-4 text-left shadow-card backdrop-blur-md transition-colors duration-150 hover:border-gold/45 hover:bg-surface-2/90 md:h-full md:flex-col md:items-start lg:flex-row lg:items-center"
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

/** Signing in; then choosing a time and creating a room, then waiting in it with the invite link. */
function OnlinePanel({ onBack, onProfile }: { onBack: () => void; onProfile: () => void }) {
  const t = useT();
  const account = useAccount((s) => s.status);
  const user = useAccount((s) => s.user);
  const providers = useAccount((s) => s.providers);
  const loginFailed = useAccount((s) => s.loginFailed);
  const logout = useAccount((s) => s.logout);
  const status = useOnline((s) => s.status);
  const roomId = useOnline((s) => s.roomId);
  const error = useOnline((s) => s.error);
  const create = useOnline((s) => s.create);
  const leave = useOnline((s) => s.leave);
  const animating = useGame((s) => s.phase === 'animating');
  const [minutes, setMinutes] = useState(10);
  const [copied, setCopied] = useState(false);
  const link = useRef<HTMLInputElement>(null);

  if (status === 'connecting') {
    return (
      <>
        <p role="status" className="text-center text-muted">
          {t.connecting}
        </p>
        <button autoFocus onClick={leave} className={BUTTON.secondary}>
          {t.cancel}
        </button>
      </>
    );
  }

  if (status === 'waiting' && roomId) {
    const url = `${location.origin}${location.pathname}?room=${roomId}`;
    const copy = async () => {
      try {
        await navigator.clipboard.writeText(url);
        setCopied(true);
      } catch {
        link.current?.select(); // no clipboard here (an http page, or permission refused): copy by hand
      }
    };
    return (
      <>
        <p role="status" className="text-center text-muted">
          {t.waitingOpponent}
        </p>
        <label className="flex flex-col gap-2 text-sm text-muted">
          {t.inviteLink}
          <input
            ref={link}
            readOnly
            value={url}
            onFocus={(event) => event.target.select()}
            className={FIELD}
          />
        </label>
        <button autoFocus onClick={copy} className={BUTTON.primary}>
          {copied ? t.copied : t.copyLink}
        </button>
        <button onClick={leave} className={BUTTON.secondary}>
          {t.cancel}
        </button>
      </>
    );
  }

  if (account !== 'signed-in' || !user) {
    // An invite link's ?room= rides along, so the sign-in comes back to the same room.
    const returnTo = encodeURIComponent(location.pathname + location.search);
    return (
      <>
        {account === 'loading' && (
          <p role="status" className="text-center text-muted">
            {t.loadingAccount}
          </p>
        )}
        {account === 'unreachable' && (
          <p role="alert" className="text-sm text-danger">
            {t.onlineError.unreachable}
          </p>
        )}
        {account === 'signed-out' && (
          <>
            <p role={loginFailed ? 'alert' : undefined} className={`text-sm ${loginFailed ? 'text-danger' : 'text-muted'}`}>
              {loginFailed ? t.loginFailed : t.onlineError['signed-out']}
            </p>
            {providers.map((name, index) => (
              <a
                key={name}
                autoFocus={index === 0}
                href={`${serverUrl()}/auth/${name}?returnTo=${returnTo}`}
                className={`${index === 0 ? BUTTON.primary : BUTTON.secondary}`}
              >
                {t.signInWith(t.provider[name] ?? name)}
              </a>
            ))}
          </>
        )}
        <button autoFocus={account !== 'signed-out'} onClick={onBack} className={BUTTON.secondary}>
          {t.back}
        </button>
      </>
    );
  }

  return (
    <>
      <div className="flex items-center gap-3">
        {user.avatar && (
          // eslint-disable-next-line @next/next/no-img-element -- any provider's host; next/image would need each one listed
          <img src={user.avatar} alt="" referrerPolicy="no-referrer" className="size-10 rounded-full" />
        )}
        <p className="min-w-0 flex-1">
          <span className="block truncate font-medium">{user.name}</span>
          <span className="block text-sm text-muted">{t.rating(user.rating)}</span>
        </p>
      </div>
      {error && error !== 'signed-out' && (
        <p role="alert" className="text-sm text-danger">
          {t.onlineError[error]}
        </p>
      )}
      <div role="group" aria-labelledby="time-label" className="flex flex-col gap-2">
        <span id="time-label" className="text-sm text-muted">
          {t.timeControl}
        </span>
        <div className="flex gap-2">
          {TIME_CONTROLS.map((value) => (
            <button
              key={value}
              aria-pressed={minutes === value}
              onClick={() => setMinutes(value)}
              className={`${BUTTON.secondary} flex-1 aria-pressed:border-gold`}
            >
              {t.minutes(value)}
            </button>
          ))}
        </div>
      </div>
      <button
        autoFocus
        onClick={() => {
          useComputer.getState().stop();
          create(minutes);
        }}
        disabled={animating}
        className={BUTTON.primary}
      >
        {t.createRoom}
      </button>
      <div className="flex gap-2">
        <button onClick={onProfile} className={`${BUTTON.secondary} flex-1`}>
          {t.profile}
        </button>
        <button onClick={() => void logout()} className={`${BUTTON.secondary} flex-1`}>
          {t.signOut}
        </button>
      </div>
      <button onClick={onBack} className={BUTTON.secondary}>
        {t.back}
      </button>
    </>
  );
}
