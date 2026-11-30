'use client';

import { TIME_CONTROLS } from '@chess/shared/protocol';
import { useRef, useState } from 'react';
import { useComputer } from '@/engine/computer';
import { useAccount } from '@/net/account';
import { useOnline } from '@/net/online';
import { serverUrl } from '@/net/server';
import { useGame } from '@/state/store';
import { useT } from '../i18n';
import { BUTTON, FIELD, Segmented } from '../kit';
import { CivPicker } from './CivPicker';

/** Signing in; then choosing a time and creating a room, then waiting in it with the invite link. */
export function OnlinePanel({ onBack, onProfile }: { onBack: () => void; onProfile: () => void }) {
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
  const invite = useOnline((s) => s.invite);
  const join = useOnline((s) => s.join);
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

  // An invite link, when there is a civilization to choose: the player picks theirs, then joins.
  if (invite) {
    return (
      <>
        <CivPicker setting="civ" />
        <button
          autoFocus
          onClick={() => {
            useComputer.getState().stop();
            join(invite);
          }}
          disabled={animating}
          className={BUTTON.primary}
        >
          {t.joinRoom}
        </button>
        <button
          onClick={() => {
            history.replaceState(null, '', location.pathname); // the address stops naming the room
            onBack(); // which forgets the invite
          }}
          className={BUTTON.secondary}
        >
          {t.back}
        </button>
      </>
    );
  }

  return (
    <>
      <div className="flex items-center gap-3 rounded-md border border-line bg-ink/40 p-3">
        {user.avatar ? (
          // eslint-disable-next-line @next/next/no-img-element -- any provider's host; next/image would need each one listed
          <img src={user.avatar} alt="" referrerPolicy="no-referrer" className="size-10 rounded-full ring-1 ring-gold/40" />
        ) : (
          <span aria-hidden className="grid size-10 place-items-center rounded-full bg-emerald-deep font-semibold text-gold-light">
            {user.name.slice(0, 1).toUpperCase()}
          </span>
        )}
        <p className="min-w-0 flex-1">
          <span className="block truncate font-medium text-ivory">{user.name}</span>
          <span className="block text-sm text-gold-light">{t.rating(user.rating)}</span>
        </p>
      </div>
      {error && error !== 'signed-out' && (
        <p role="alert" className="text-sm text-danger">
          {t.onlineError[error]}
        </p>
      )}
      <CivPicker setting="civ" />
      <Segmented
        id="time-label"
        label={t.timeControl}
        value={minutes}
        onChange={setMinutes}
        options={TIME_CONTROLS.map((value) => ({ value, label: t.minutes(value) }))}
      />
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

/** The signed-in player in the lobby's top bar; opens the profile. Its name is the player's, never "Profile". */
export function AccountChip({ onOpen }: { onOpen: () => void }) {
  const user = useAccount((s) => s.user);
  const signedIn = useAccount((s) => s.status === 'signed-in');
  const status = useOnline((s) => s.status);
  if (!signedIn || !user || status !== 'off') return null;
  return (
    <button
      onClick={onOpen}
      className="flex min-h-11 items-center gap-2 rounded-full border border-gold/20 bg-surface/95 py-1 pr-3 pl-1 text-sm transition-colors hover:border-gold/50"
    >
      {user.avatar ? (
        // eslint-disable-next-line @next/next/no-img-element -- any provider's host; next/image would need each one listed
        <img src={user.avatar} alt="" referrerPolicy="no-referrer" className="size-8 rounded-full" />
      ) : (
        <span aria-hidden className="grid size-8 place-items-center rounded-full bg-emerald-deep font-semibold text-gold-light">
          {user.name.slice(0, 1).toUpperCase()}
        </span>
      )}
      <span className="hidden max-w-32 truncate text-ivory sm:block">{user.name}</span>
      <span className="text-gold-light tabular-nums">{user.rating}</span>
    </button>
  );
}
