import { DEFAULT_CIV, isCivId, type CivId } from '@chess/shared/civs';
import type { Color } from 'chess.js';
import { create } from 'zustand';
import { createJSONStorage, persist } from 'zustand/middleware';
import { setMasterVolume, setMuted, setVolume } from '@/audio/audio';
import { COMPUTER_TIMES, LEVELS, type Level } from '@/engine/levels';

export type Lang = 'en' | 'vi';

interface Values {
  lang: Lang;
  side: Color; // the army nearest the camera
  masterVolume: number; // 0 to 1
  musicVolume: number; // 0 to 1
  sfxVolume: number; // 0 to 1
  muted: boolean;
  computerLevel: Level; // the strength last chosen against the computer
  computerMinutes: number; // the time a side last chosen against the computer; 0: no clock
  reduceMotion: boolean; // fewer camera moves and transitions, on top of the operating system's own setting
  civ: CivId; // the player's civilization, in every mode
  otherCiv: CivId; // the other army's, for two players on one device
}

interface Settings extends Values {
  update(patch: Partial<Values>): void;
}

const detectLang = (): Lang =>
  typeof navigator !== 'undefined' && navigator.language?.startsWith('vi') ? 'vi' : 'en';

/** Turns whatever was in storage into valid settings. Anything missing or out of range becomes the default. */
export function sanitize(stored: unknown): Values {
  const s = (typeof stored === 'object' && stored !== null ? stored : {}) as Record<string, unknown>;
  const volume = (value: unknown) =>
    typeof value === 'number' && Number.isFinite(value) ? Math.min(1, Math.max(0, value)) : 1;
  return {
    lang: s.lang === 'en' || s.lang === 'vi' ? s.lang : detectLang(),
    side: s.side === 'b' ? 'b' : 'w',
    masterVolume: volume(s.masterVolume),
    musicVolume: volume(s.musicVolume),
    sfxVolume: volume(s.sfxVolume),
    muted: s.muted === true,
    computerLevel: LEVELS.includes(s.computerLevel as Level) ? (s.computerLevel as Level) : 'easy',
    computerMinutes: COMPUTER_TIMES.includes(s.computerMinutes as number) ? (s.computerMinutes as number) : 0,
    reduceMotion: s.reduceMotion === true,
    civ: isCivId(s.civ) ? s.civ : DEFAULT_CIV,
    otherCiv: isCivId(s.otherCiv) ? s.otherCiv : DEFAULT_CIV,
  };
}

// localStorage is missing on the server and can throw in the browser when storage is blocked.
// Then the settings simply last for the visit.
const storage = createJSONStorage<Settings>(() => ({
  getItem(name) {
    try {
      return localStorage.getItem(name);
    } catch {
      return null;
    }
  },
  setItem(name, value) {
    try {
      localStorage.setItem(name, value);
    } catch {
      // not saved
    }
  },
  removeItem(name) {
    try {
      localStorage.removeItem(name);
    } catch {
      // nothing to remove
    }
  },
}));

export const useSettings = create<Settings>()(
  persist(
    (set) => ({
      lang: 'en',
      side: 'w',
      masterVolume: 1,
      musicVolume: 1,
      sfxVolume: 1,
      muted: false,
      computerLevel: 'easy',
      computerMinutes: 0,
      reduceMotion: false,
      civ: DEFAULT_CIV,
      otherCiv: DEFAULT_CIV,
      update: (patch) => set(patch),
    }),
    {
      name: 'chess.settings',
      storage,
      // Rehydrated from Game.tsx after mount, so the server and first client render agree.
      skipHydration: true,
      merge: (stored, current) => ({ ...current, ...sanitize(stored) }),
    },
  ),
);

/** The player asked for less motion, in Settings or in the operating system. */
export const prefersReducedMotion = () =>
  useSettings.getState().reduceMotion ||
  (typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches);

useSettings.subscribe((s) => {
  setMuted(s.muted);
  setMasterVolume(s.masterVolume);
  setVolume('music', s.musicVolume);
  setVolume('sfx', s.sfxVolume);
});
