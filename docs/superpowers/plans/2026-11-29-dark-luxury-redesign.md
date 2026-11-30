# Dark Luxury UI/UX Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Restyle every screen of Combat Chess as "Dark Luxury Chess" (navy/charcoal, walnut + ivory board, emerald + champagne gold), with an immersive lobby, a board-first HUD, animated dialogs, a real mobile layout, and three small new controls (sound/flip/fullscreen bar, reduce motion, resign vs computer).

**Architecture:** Design tokens live once in a Tailwind 4 `@theme` block; a tiny house kit (`ui/kit.tsx`, `ui/icons.tsx`) replaces copy-pasted class strings. Motion (`motion/react`) runs only in DOM UI through `LazyMotion` + `domAnimation`. The 3D scene stays one canvas; it gets a new palette and a lobby orbit in `CameraRig`. The game container becomes one CSS grid so every HUD element renders once and is rearranged between portrait and landscape.

**Tech Stack:** Next 16.4 (static export), React 19.3, @react-three/fiber 9 + drei 10, Tailwind 4.3, zustand 5, chess.js, vitest 5 (node env), Playwright 1.64, new: `motion` ^14.14.0.

**Spec:** `docs/superpowers/specs/2026-11-29-dark-luxury-redesign-design.md`

## Global Constraints

- Only new dependency: `motion@^14.14.0` in `apps/web`. Nothing else.
- Accessible names the e2e suite uses stay exactly: "Start" (exact), "Play the computer", "Play online", "Create room", "Beginner", "Settings", "Profile", "Main menu", "Undo", "Move" (exact), "Moves" (list), "Type a move" (label), "Game over" (dialog), "View board", "Resign", "Yes", "Mute all sound", "Tiếng Việt", "Cài đặt", "Menu".
- No other button's accessible name may contain "Profile", "Settings", "Play the computer", "Play online" or "Resign" (Playwright name matching is substring and strict).
- Text the e2e suite finds with `getByText` (player names in the HUD, profile history rows) is rendered **once** in the DOM; layouts move it with CSS, never duplicate it.
- On/off toggles are `<button aria-pressed>` (e2e reads `aria-pressed` on "Mute all sound"); never `role="switch"`.
- The engine is never prefetched on page load or on focus (computer.spec waits for the prefetch after clicking "Play the computer"). Prefetch only on: opening the computer card, `pointerenter` on Play now, clicking Play now.
- Colours come from tokens (`bg-surface`, `text-gold`, …) or `TEAM` for army colours. No new hex values in components.
- Every new string exists in both `en` and `vi` in `src/ui/i18n.ts` (`Strings` type enforces it).
- Reduced motion: one source, `prefersReducedMotion()` in `src/state/settings.ts` = Settings toggle OR OS `prefers-reduced-motion`.
- Do not change rules, store game logic (beyond the `finish` doc comment), server code, CSP, `.env` files.
- Commands run from the repo root unless a `cd` is shown. e2e needs Node 22, free ports 3000/3001, Docker, `TEST_DATABASE_URL` (see memory note on E2E).
- Every task ends green on: `npm run lint && npm run typecheck && npm test`.

---

## File map

| File | Responsibility | Task |
|---|---|---|
| `apps/web/src/state/settings.ts` (+test) | `reduceMotion` setting, `prefersReducedMotion()` | 1 |
| `apps/web/src/scene/tween.ts` | `reducedMotion` re-exports `prefersReducedMotion` | 1 |
| `apps/web/src/game/material.ts` (+test) | captured pieces and material lead from `pieces` | 2 |
| `apps/web/src/engine/computer.ts` (+test) | `resign()` vs computer | 3 |
| `apps/web/src/state/store.ts` | `finish` doc comment only | 3 |
| `apps/web/src/app/globals.css` | tokens, base styles, keyframes, `short` variant, reduced-motion CSS | 4 |
| `apps/web/src/app/layout.tsx` | fonts, theme colour | 4 |
| `apps/web/src/ui/motion.ts`, `ui/motionFeatures.ts` | easing/`rise` helper, lazy Motion features | 4 |
| `apps/web/src/ui/kit.tsx` | `BUTTON`, `CARD`, `FIELD`, `Button`, `IconButton`, `Segmented`, `Toggle` | 4 |
| `apps/web/src/ui/icons.tsx` | inline SVG icon set | 4 |
| `apps/web/src/ui/EngineCredit.tsx` | Stockfish credit (Settings + footer) | 4 |
| `apps/web/src/ui/Modal.tsx` | restyled native dialog with Motion panel | 4 |
| `apps/web/src/ui/Game.tsx` | Motion root, grid layout, AnimatePresence wiring | 4, 5, 8, 9 |
| `apps/web/src/scene/theme.ts`, `Scene.tsx`, `CameraRig.tsx` | palette, `orbit` prop, lobby orbit | 5 |
| `apps/web/src/ui/MainMenu.tsx` | lobby layout, hero, mode cards, panel routing | 6 |
| `apps/web/src/ui/lobby/SidePicker.tsx`, `ComputerPanel.tsx`, `Showcase.tsx` | lobby parts | 6 |
| `apps/web/src/ui/lobby/OnlinePanel.tsx`, `apps/web/src/ui/Profile.tsx` | online card, account chip, profile | 7 |
| `apps/web/src/ui/Hud.tsx`, `ui/hud/PlayerCard.tsx`, `ui/hud/CheckToast.tsx`, `ui/useFullscreen.ts` | in-game UI | 8 |
| `apps/web/src/ui/PauseMenu.tsx`, `Settings.tsx`, `PromotionChooser.tsx`, `GameOverModal.tsx`, `Cinematic.tsx` | dialogs | 9 |
| `apps/web/src/ui/i18n.ts` | new strings | 4, 6, 8, 9 |
| `e2e/local.spec.ts`, `e2e/online.spec.ts`, `e2e/computer.spec.ts` | flow updates + resign test | 10 |

---

### Task 1: Reduce-motion setting

**Files:**
- Modify: `apps/web/src/state/settings.ts`
- Modify: `apps/web/src/scene/tween.ts:10-11`
- Test: `apps/web/src/state/settings.test.ts`

**Interfaces:**
- Produces: `Values.reduceMotion: boolean` (default `false`); `export const prefersReducedMotion: () => boolean` from `@/state/settings`; `reducedMotion` in `@/scene/tween` keeps its name and now equals `prefersReducedMotion`.

- [ ] **Step 1: Write the failing tests**

In `apps/web/src/state/settings.test.ts`, add `reduceMotion: false,` to `DEFAULTS` (after `computerMinutes: 0,`), change the import to `import { prefersReducedMotion, sanitize, useSettings } from './settings';`, and append:

```ts
test('reduce motion is stored only when it is exactly true', () => {
  expect(sanitize({ reduceMotion: true }).reduceMotion).toBe(true);
  expect(sanitize({ reduceMotion: 'yes' }).reduceMotion).toBe(false);
});

test('reduced motion follows the setting or the operating system', () => {
  vi.stubGlobal('matchMedia', () => ({ matches: false }));
  expect(prefersReducedMotion()).toBe(false);
  useSettings.setState({ reduceMotion: true });
  expect(prefersReducedMotion()).toBe(true);
  useSettings.setState({ reduceMotion: false });
  vi.stubGlobal('matchMedia', () => ({ matches: true }));
  expect(prefersReducedMotion()).toBe(true);
});
```

- [ ] **Step 2: Run them to see them fail**

Run: `cd apps/web && npx vitest run src/state/settings.test.ts`
Expected: FAIL (`prefersReducedMotion` is not exported; defaults lack `reduceMotion`).

- [ ] **Step 3: Implement**

In `apps/web/src/state/settings.ts`:
- In `interface Values` add after `computerMinutes`:
  ```ts
  reduceMotion: boolean; // fewer camera moves and transitions, on top of the operating system's own setting
  ```
- In `sanitize`'s returned object add `reduceMotion: s.reduceMotion === true,`.
- In the store's initial state add `reduceMotion: false,` after `computerMinutes: 0,`.
- After the `useSettings` definition add:
  ```ts
  /** The player asked for less motion, in Settings or in the operating system. */
  export const prefersReducedMotion = () =>
    useSettings.getState().reduceMotion ||
    (typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches);
  ```

In `apps/web/src/scene/tween.ts` replace lines 10–11 with:

```ts
import { prefersReducedMotion } from '@/state/settings';
```
(at the top of the file) and

```ts
export const reducedMotion = prefersReducedMotion;
```
in place of the old `reducedMotion` definition.

- [ ] **Step 4: Run the whole web test suite**

Run: `cd apps/web && npx vitest run src/state src/scene`
Expected: PASS (tween, camera, sequencer tests unaffected).

- [ ] **Step 5: Commit**

```bash
git add apps/web/src/state/settings.ts apps/web/src/state/settings.test.ts apps/web/src/scene/tween.ts
git commit -m "feat(web): a Reduce motion setting that the scene obeys"
```

---

### Task 2: Captured pieces and material lead

**Files:**
- Create: `apps/web/src/game/material.ts`
- Test: `apps/web/src/game/material.test.ts`

**Interfaces:**
- Produces: `export function captured(pieces: Piece[]): Record<Color, { taken: PieceSymbol[]; lead: number }>` — for each side, the opponent's pieces it has taken (queen, rook, bishop, knight, pawn order) and its material lead (0 unless ahead). `export const GLYPH: Record<PieceSymbol, string>`.

- [ ] **Step 1: Write the failing test**

```ts
import { Chess } from 'chess.js';
import { expect, test } from 'vitest';
import { piecesFromBoard } from './position';
import { captured } from './material';

const start = () => piecesFromBoard(new Chess());

test('nothing is captured at the start', () => {
  expect(captured(start())).toEqual({ w: { taken: [], lead: 0 }, b: { taken: [], lead: 0 } });
});

test("a missing black knight is White's capture and a lead of 3", () => {
  const pieces = start().filter((p) => p.id !== 'b-n-g8');
  expect(captured(pieces)).toEqual({ w: { taken: ['n'], lead: 3 }, b: { taken: [], lead: 0 } });
});

test('a promoted pawn is not counted as a captured pawn', () => {
  // White's a-pawn became a second queen; Black lost the pawn that blocked it
  const pieces = start()
    .filter((p) => p.id !== 'b-p-a7')
    .map((p) => (p.id === 'w-p-a2' ? { ...p, type: 'q' as const, square: 'a8' as const } : p));
  expect(captured(pieces)).toEqual({ w: { taken: ['p'], lead: 9 }, b: { taken: [], lead: 0 } });
});

test('captures are listed from the most valuable', () => {
  const pieces = start().filter((p) => !['b-p-e7', 'b-q-d8', 'b-r-a8'].includes(p.id));
  expect(captured(pieces).w.taken).toEqual(['q', 'r', 'p']);
});
```

Piece ids are `${color}-${type}-${square}` of the starting square (`position.ts`), e.g. `b-n-g8`.

- [ ] **Step 2: Run it to see it fail**

Run: `cd apps/web && npx vitest run src/game/material.test.ts`
Expected: FAIL (cannot resolve `./material`).

- [ ] **Step 3: Implement**

```ts
import type { Color, PieceSymbol } from 'chess.js';
import type { Piece } from './types';

const VALUE: Record<PieceSymbol, number> = { p: 1, n: 3, b: 3, r: 5, q: 9, k: 0 };
const START = { q: 1, r: 2, b: 2, n: 2 } as const; // and 8 pawns

export const GLYPH: Record<PieceSymbol, string> = { k: '♚', q: '♛', r: '♜', b: '♝', n: '♞', p: '♟' };

/** The pieces `color` has lost, most valuable first. A promoted pawn shows up as an extra piece, not a loss. */
function lost(pieces: Piece[], color: Color): PieceSymbol[] {
  const count = (type: PieceSymbol) => pieces.filter((p) => p.color === color && p.type === type).length;
  const out: PieceSymbol[] = [];
  let promoted = 0;
  for (const type of ['q', 'r', 'b', 'n'] as const) {
    const missing = START[type] - count(type);
    if (missing > 0) out.push(...Array<PieceSymbol>(missing).fill(type));
    else promoted -= missing;
  }
  const pawns = 8 - count('p') - promoted;
  if (pawns > 0) out.push(...Array<PieceSymbol>(pawns).fill('p'));
  return out;
}

/** For each side: the opponent's pieces it has taken, and its material lead (0 unless it is ahead). */
export function captured(pieces: Piece[]): Record<Color, { taken: PieceSymbol[]; lead: number }> {
  const material = (color: Color) => pieces.reduce((sum, p) => (p.color === color ? sum + VALUE[p.type] : sum), 0);
  const diff = material('w') - material('b');
  return {
    w: { taken: lost(pieces, 'b'), lead: Math.max(0, diff) },
    b: { taken: lost(pieces, 'w'), lead: Math.max(0, -diff) },
  };
}
```

- [ ] **Step 4: Run it to see it pass**

Run: `cd apps/web && npx vitest run src/game/material.test.ts`
Expected: PASS (4 tests).

- [ ] **Step 5: Commit**

```bash
git add apps/web/src/game/material.ts apps/web/src/game/material.test.ts
git commit -m "feat(web): work out captured pieces and the material lead"
```

---

### Task 3: Resign against the computer

**Files:**
- Modify: `apps/web/src/engine/computer.ts` (interface + store body)
- Modify: `apps/web/src/state/store.ts:47` (doc comment)
- Test: `apps/web/src/engine/computer.test.ts`

**Interfaces:**
- Produces: `useComputer.getState().resign(): void` — ends an active, unfinished, idle-or-promoting game with `{ reason: 'resign', winner: <the computer's colour> }`, stops the clocks. No-op while a move animates, when no game is on, or when it is already over.

- [ ] **Step 1: Write the failing test**

Append to `apps/web/src/engine/computer.test.ts`:

```ts
test('resigning hands the game to the computer and stops the clocks', async () => {
  useSettings.setState({ computerMinutes: 5 });
  const { engine } = fakeEngine();
  await computer().start(engine);
  expect(computer().running).toBe('w'); // the player's clock runs
  computer().resign();
  expect(game().result).toEqual({ reason: 'resign', winner: 'b' });
  expect(game().phase).toBe('gameOver');
  expect(computer().running).toBeNull();
});

test('resigning does nothing outside a game against the computer', () => {
  computer().resign();
  expect(game().result).toBeNull();
});
```

- [ ] **Step 2: Run it to see it fail**

Run: `cd apps/web && npx vitest run src/engine/computer.test.ts`
Expected: FAIL (`computer().resign is not a function`).

- [ ] **Step 3: Implement**

In `interface ComputerState` (after `stop`):

```ts
  /** The player gives up: the computer wins. */
  resign(): void;
```

In the returned object, after `stop(error) { … },`:

```ts
    resign() {
      const g = useGame.getState();
      // While a move animates the store is about to publish a position, which would wipe the result.
      if (!get().active || g.result || !g.seat || g.phase === 'animating') return;
      clearTimeout(flagTimer);
      reply = null; // an answer still on its way finds the game over and is dropped
      set({ ...runClock(get(), null, performance.now()), thinking: false });
      g.finish({ reason: 'resign', winner: g.seat === 'w' ? 'b' : 'w' });
    },
```

In `apps/web/src/state/store.ts` change the `finish` doc comment to:

```ts
  /** Ends the game with a result the board cannot see: online a flag or a resignation, against the computer a resignation or a flag. */
```

- [ ] **Step 4: Run it to see it pass**

Run: `cd apps/web && npx vitest run src/engine/computer.test.ts src/state/store.test.ts`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add apps/web/src/engine/computer.ts apps/web/src/engine/computer.test.ts apps/web/src/state/store.ts
git commit -m "feat(web): resign a game against the computer"
```

---

### Task 4: Tokens, fonts, Motion, kit, icons, Modal

**Files:**
- Modify: `apps/web/package.json` (dependency), `package-lock.json`
- Modify: `apps/web/src/app/globals.css`, `apps/web/src/app/layout.tsx`
- Create: `apps/web/src/ui/motion.ts`, `apps/web/src/ui/motionFeatures.ts`, `apps/web/src/ui/kit.tsx`, `apps/web/src/ui/icons.tsx`, `apps/web/src/ui/EngineCredit.tsx`
- Modify: `apps/web/src/ui/Modal.tsx`, `apps/web/src/ui/Game.tsx` (Motion root only)

**Interfaces:**
- Consumes: `useSettings` `reduceMotion` (Task 1).
- Produces:
  - `EASE`, `rise(step: number)` from `@/ui/motion`.
  - From `@/ui/kit`: `BUTTON: Record<'primary'|'gold'|'secondary'|'ghost'|'danger', string>`, `CARD: string`, `FIELD: string`, `IconButton(props: ButtonHTMLAttributes & { label: string; icon: ReactNode; pressed?: boolean; showLabel?: boolean })`, `Segmented<T extends string|number>(props: { id: string; label: string; value: T; options: { value: T; label: ReactNode; lang?: string }[]; onChange(v: T): void; disabled?: boolean; columns?: 2 })`, `Toggle(props: { label: string; pressed: boolean; onChange(v: boolean): void })`.
  - From `@/ui/icons`: `Crown, Pause, Menu, SoundOn, SoundOff, Flip, Expand, Shrink, Undo, Flag, List, Gear, Users, Cpu, Globe, Swords, Keyboard, ChevronRight` — each `(props: SVGProps<SVGSVGElement>) => JSX.Element`, default class `size-5`.
  - `EngineCredit()` from `@/ui/EngineCredit`.
  - `Modal` keeps its props `{ label; onCancel; sheet?; children }`; callers may wrap it in `AnimatePresence` for an exit animation.

- [ ] **Step 1: Add Motion**

Run: `npm install motion@^14.14.0 -w @chess/web`
Expected: `apps/web/package.json` lists `"motion": "^14.14.0"`; no peer warnings for React 19.

- [ ] **Step 2: Tokens and base styles**

Replace `apps/web/src/app/globals.css` with:

```css
@import 'tailwindcss';

/* Phones held sideways: the side panel goes compact. */
@custom-variant short (@media (max-height: 500px));

@theme {
  --color-ink: #090d14;
  --color-navy: #0f1724;
  --color-surface: #151e2c;
  --color-surface-2: #1c2738;
  --color-line: #2a3647;
  --color-emerald: #1f7a5c;
  --color-emerald-bright: #2fa37b;
  --color-emerald-deep: #0f3d2e;
  --color-gold: #c9a961;
  --color-gold-light: #e6cf94;
  --color-gold-deep: #8c7340;
  --color-ivory: #f3ede0;
  --color-muted: #a3acba;
  --color-subtle: #6e7889;
  --color-danger: #e0605a;

  --font-display: var(--font-cormorant), Georgia, serif;
  --font-sans: var(--font-inter), ui-sans-serif, system-ui, sans-serif;

  --text-display: clamp(2.5rem, 6vw, 4.5rem);
  --text-display--line-height: 1.05;

  --radius-sm: 0.5rem;
  --radius-md: 0.75rem;
  --radius-lg: 1.25rem;

  --shadow-card: 0 12px 32px -12px rgb(0 0 0 / 0.6);
  --shadow-raised: 0 24px 48px -16px rgb(0 0 0 / 0.7);
  --shadow-glow-gold: 0 0 0 1px rgb(201 169 97 / 0.5), 0 8px 28px -6px rgb(201 169 97 / 0.35);

  --ease-out: cubic-bezier(0.22, 1, 0.36, 1);

  --animate-pulse-danger: pulse-danger 1s var(--ease-out) infinite;
  --animate-shimmer: shimmer 1.6s linear infinite;

  @keyframes pulse-danger {
    50% {
      opacity: 0.55;
    }
  }
  @keyframes shimmer {
    to {
      background-position: -200% 0;
    }
  }
}

@layer base {
  html {
    color-scheme: dark;
    background: var(--color-ink);
  }
  body {
    @apply bg-ink font-sans text-ivory antialiased;
  }
  :focus-visible {
    outline: 2px solid var(--color-gold);
    outline-offset: 2px;
  }
  ::selection {
    background: rgb(201 169 97 / 0.35);
  }
  dialog::backdrop {
    transition: opacity 250ms var(--ease-out);
    @starting-style {
      opacity: 0;
    }
  }
}

/* The OS setting, or Settings › Reduce motion (Game.tsx sets the attribute). Motion's own animations follow MotionConfig. */
@media (prefers-reduced-motion: reduce) {
  *,
  ::before,
  ::after,
  ::backdrop {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
:root[data-reduce-motion] *,
:root[data-reduce-motion] ::before,
:root[data-reduce-motion] ::after,
:root[data-reduce-motion] ::backdrop {
  animation-duration: 0.01ms !important;
  animation-iteration-count: 1 !important;
  transition-duration: 0.01ms !important;
  scroll-behavior: auto !important;
}

.fade-from-black {
  animation: fade-from-black 800ms ease-out forwards;
}

@keyframes fade-from-black {
  to {
    opacity: 0;
  }
}
```

- [ ] **Step 3: Fonts**

Replace `apps/web/src/app/layout.tsx` with:

```tsx
import type { Metadata, Viewport } from 'next';
import { Cormorant_Garamond, Inter } from 'next/font/google';
import type { ReactNode } from 'react';
import './globals.css';

// Downloaded at build and served from this site: no request to Google, and the CSP's font-src 'self' holds.
const display = Cormorant_Garamond({
  subsets: ['latin', 'vietnamese'],
  weight: ['600', '700'],
  variable: '--font-cormorant',
  display: 'swap',
});
const sans = Inter({ subsets: ['latin', 'vietnamese'], variable: '--font-inter', display: 'swap' });

export const metadata: Metadata = {
  title: 'Combat Chess',
  description: 'Chess where every capture is a fight.',
};

// `cover` lets the page reach under a phone's notch and home bar; the HUD pads itself with env(safe-area-inset-*).
export const viewport: Viewport = {
  width: 'device-width',
  initialScale: 1,
  viewportFit: 'cover',
  themeColor: '#090D14', // the `ink` token: the browser's bar matches the page
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" className={`${display.variable} ${sans.variable}`}>
      <body>{children}</body>
    </html>
  );
}
```

- [ ] **Step 4: Motion helpers**

`apps/web/src/ui/motionFeatures.ts`:

```ts
// Loaded after the first paint by LazyMotion in Game.tsx, so Motion's animation code stays out of the first load.
export { domAnimation as default } from 'motion/react';
```

`apps/web/src/ui/motion.ts`:

```ts
export const EASE = [0.22, 1, 0.36, 1] as const; // the `--ease-out` token

/** Props for one line of a staggered entrance: fade in and rise 16 px, `step` beats after the first. */
export const rise = (step: number) => ({
  initial: { opacity: 0, y: 16 },
  animate: { opacity: 1, y: 0 },
  transition: { duration: 0.5, ease: EASE, delay: 0.08 * step },
});
```

- [ ] **Step 5: Icons**

`apps/web/src/ui/icons.tsx`:

```tsx
import type { ReactNode, SVGProps } from 'react';

type IconProps = SVGProps<SVGSVGElement>;

const icon = (paths: ReactNode) =>
  function Icon({ className = 'size-5', ...props }: IconProps) {
    return (
      <svg
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth={1.75}
        strokeLinecap="round"
        strokeLinejoin="round"
        aria-hidden
        className={className}
        {...props}
      >
        {paths}
      </svg>
    );
  };

export const Crown = icon(<path d="M3 8l4.5 4L12 5l4.5 7L21 8l-2 11H5L3 8z" />);
export const Pause = icon(<path d="M9 5v14M15 5v14" />);
export const Menu = icon(<path d="M4 7h16M4 12h16M4 17h16" />);
export const SoundOn = icon(
  <>
    <path d="M4 9v6h4l5 4V5L8 9H4z" />
    <path d="M16.5 8.5a5 5 0 010 7M19 6a8.5 8.5 0 010 12" />
  </>,
);
export const SoundOff = icon(
  <>
    <path d="M4 9v6h4l5 4V5L8 9H4z" />
    <path d="M17 9l5 5M22 9l-5 5" />
  </>,
);
export const Flip = icon(<path d="M7 4v14M7 4L4 7M7 4l3 3M17 20V6M17 20l-3-3M17 20l3-3" />);
export const Expand = icon(<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5" />);
export const Shrink = icon(<path d="M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5" />);
export const Undo = icon(
  <>
    <path d="M9 14L4 9l5-5" />
    <path d="M4 9h10a6 6 0 010 12h-3" />
  </>,
);
export const Flag = icon(<path d="M5 21V4M5 4h11l-2 4 2 4H5" />);
export const List = icon(<path d="M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01" />);
export const Gear = icon(
  <>
    <circle cx="12" cy="12" r="3" />
    <path d="M12 2v3M12 19v3M4.2 4.2l2.1 2.1M17.7 17.7l2.1 2.1M2 12h3M19 12h3M4.2 19.8l2.1-2.1M17.7 6.3l2.1-2.1" />
  </>,
);
export const Users = icon(
  <>
    <circle cx="9" cy="8" r="3.5" />
    <path d="M2.5 20a6.5 6.5 0 0113 0M16 4.5a3.5 3.5 0 010 7M18 14a6.5 6.5 0 013.5 6" />
  </>,
);
export const Cpu = icon(
  <>
    <rect x="6" y="6" width="12" height="12" rx="2" />
    <path d="M10 10h4v4h-4zM9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4" />
  </>,
);
export const Globe = icon(
  <>
    <circle cx="12" cy="12" r="9" />
    <path d="M3 12h18M12 3a14 14 0 010 18M12 3a14 14 0 000 18" />
  </>,
);
export const Swords = icon(
  <path d="M14.5 17.5L3 6V3h3l11.5 11.5M13 19l6-6M16 16l4 4M19 21l2-2M9.5 6.5L14 2h3v3l-4.5 4.5M5 14l-2 2 3 3 2-2" />,
);
export const Keyboard = icon(
  <>
    <rect x="2" y="6" width="20" height="12" rx="2" />
    <path d="M6 10h.01M10 10h.01M14 10h.01M18 10h.01M7 14h10" />
  </>,
);
export const ChevronRight = icon(<path d="M9 6l6 6-6 6" />);
```

- [ ] **Step 6: Kit**

`apps/web/src/ui/kit.tsx`:

```tsx
'use client';

import type { ButtonHTMLAttributes, ReactNode } from 'react';

// 44 px minimum in both directions, for fingers.
const base =
  'inline-flex min-h-11 items-center justify-center gap-2 rounded-md px-4 py-2 font-medium transition duration-150 ease-out active:scale-[.97] disabled:pointer-events-none disabled:opacity-45';

/** Button looks, also used on links that act as buttons (the sign-in providers). */
export const BUTTON = {
  primary: `${base} bg-emerald text-ivory shadow-card hover:bg-emerald-bright`,
  gold: `${base} bg-gold text-ink shadow-glow-gold hover:bg-gold-light`,
  secondary: `${base} border border-line bg-surface-2/60 text-ivory hover:border-gold/40 hover:bg-surface-2`,
  ghost: `${base} text-muted hover:bg-surface-2 hover:text-ivory`,
  danger: `${base} bg-danger text-ink hover:brightness-110`,
} as const;

/** A raised glass card over the scene. */
export const CARD = 'rounded-lg border border-gold/15 bg-surface/90 shadow-card backdrop-blur-md';

/** Text inputs. */
export const FIELD =
  'min-h-11 min-w-0 rounded-md border border-line bg-ink/60 px-3 py-2 text-ivory placeholder:text-subtle focus:border-gold/60 read-only:opacity-50 aria-invalid:border-danger';

const pressed = 'aria-pressed:border-gold aria-pressed:bg-gold/10 aria-pressed:text-gold-light';

/**
 * An icon button. Without `showLabel` the label is its accessible name and a tooltip on hover and focus;
 * with it, the label is written under the icon (the phone's bottom bar).
 */
export function IconButton({
  label,
  icon,
  pressed: isPressed,
  showLabel = false,
  className = '',
  ...props
}: Omit<ButtonHTMLAttributes<HTMLButtonElement>, 'children'> & {
  label: string;
  icon: ReactNode;
  pressed?: boolean;
  showLabel?: boolean;
}) {
  return (
    <button
      {...props}
      aria-label={showLabel ? undefined : label}
      aria-pressed={isPressed}
      className={`group relative inline-flex min-h-11 min-w-11 flex-col items-center justify-center gap-0.5 rounded-md px-1 text-muted transition duration-150 hover:bg-surface-2 hover:text-ivory active:scale-95 aria-pressed:text-gold disabled:pointer-events-none disabled:opacity-45 ${className}`}
    >
      {icon}
      {showLabel ? (
        <span className="text-[0.6875rem] leading-none">{label}</span>
      ) : (
        <span
          aria-hidden
          className="pointer-events-none absolute top-full left-1/2 z-30 mt-1 -translate-x-1/2 rounded-sm border border-line bg-ink px-2 py-1 text-xs whitespace-nowrap text-ivory opacity-0 shadow-card transition-opacity duration-150 group-hover:opacity-100 group-focus-visible:opacity-100"
        >
          {label}
        </span>
      )}
    </button>
  );
}

/** A labelled group of buttons where one is pressed: sides, strengths, times, languages. */
export function Segmented<T extends string | number>(props: {
  id: string;
  label: string;
  value: T;
  options: { value: T; label: ReactNode; lang?: string }[];
  onChange: (value: T) => void;
  disabled?: boolean;
  columns?: 2;
}) {
  return (
    <div role="group" aria-labelledby={props.id} className="flex flex-col gap-2">
      <span id={props.id} className="text-sm text-muted">
        {props.label}
      </span>
      <div className={`grid gap-2 ${props.columns === 2 ? 'grid-cols-2' : 'auto-cols-fr grid-flow-col'}`}>
        {props.options.map((option) => (
          <button
            key={option.value}
            lang={option.lang}
            aria-pressed={props.value === option.value}
            disabled={props.disabled}
            onClick={() => props.onChange(option.value)}
            className={`${BUTTON.secondary} ${pressed} px-3`}
          >
            {option.label}
          </button>
        ))}
      </div>
    </div>
  );
}

/** An on/off setting drawn as a switch. A pressed button, so assistive tech and the e2e suite read aria-pressed. */
export function Toggle({ label, pressed: isPressed, onChange }: { label: string; pressed: boolean; onChange: (value: boolean) => void }) {
  return (
    <button
      aria-pressed={isPressed}
      onClick={() => onChange(!isPressed)}
      className="group flex min-h-11 w-full items-center justify-between gap-4 rounded-md px-2 text-left text-ivory hover:bg-surface-2/60"
    >
      <span>{label}</span>
      <span aria-hidden className="relative h-6 w-11 shrink-0 rounded-full bg-line transition-colors duration-150 group-aria-pressed:bg-emerald">
        <span className="absolute top-0.5 left-0.5 size-5 rounded-full bg-ivory shadow transition-transform duration-150 group-aria-pressed:translate-x-5" />
      </span>
    </button>
  );
}
```

- [ ] **Step 7: Engine credit (shared by Settings and the lobby footer)**

`apps/web/src/ui/EngineCredit.tsx`:

```tsx
'use client';

import { useT } from './i18n';

/** Stockfish is GPL-3.0: the game serves its licence and says where its source is. */
export function EngineCredit() {
  const t = useT();
  const link = 'inline-flex min-h-11 items-center underline decoration-gold/40 underline-offset-2 hover:text-gold-light';
  return (
    <p className="text-xs text-muted">
      {t.engineCredit}{' '}
      <a href="/engine/Copying.txt" target="_blank" className={link}>
        {t.engineLicense}
      </a>
      {' · '}
      <a href="https://github.com/nmrugg/stockfish.js" target="_blank" rel="noreferrer" className={link}>
        {t.engineSource}
      </a>
    </p>
  );
}
```

- [ ] **Step 8: Modal**

Replace `apps/web/src/ui/Modal.tsx` with:

```tsx
'use client';

import { m } from 'motion/react';
import type { ReactNode } from 'react';
import { EASE } from './motion';

// Defined once, so React calls it only when the dialog mounts and its cleanup only when it unmounts.
// Closing the dialog, rather than just removing it, hands keyboard focus back to where it was.
// Inside AnimatePresence the unmount waits for the panel's exit animation.
function open(dialog: HTMLDialogElement) {
  dialog.showModal();
  return () => dialog.close();
}

/**
 * A native modal <dialog>: the browser traps focus and reports Escape through onCancel.
 * `sheet` anchors it to the bottom edge as a drawer, and lets a tap on the backdrop close it.
 * The <dialog> itself is a transparent frame; the animated panel inside is what shows.
 */
export function Modal(props: { label: string; onCancel: () => void; sheet?: boolean; children: ReactNode }) {
  const motion = props.sheet
    ? { initial: { y: '100%' }, animate: { y: 0 }, exit: { y: '100%' } }
    : { initial: { opacity: 0, scale: 0.96 }, animate: { opacity: 1, scale: 1 }, exit: { opacity: 0, scale: 0.98 } };
  return (
    <dialog
      ref={open}
      aria-label={props.label}
      onCancel={(event) => {
        event.preventDefault();
        props.onCancel();
      }}
      // A click on the backdrop lands on the dialog itself; a click on the panel lands on a child.
      onClick={(event) => {
        if (props.sheet && event.target === event.currentTarget) props.onCancel();
      }}
      className={`overflow-visible bg-transparent p-0 text-ivory backdrop:bg-ink/70 backdrop:backdrop-blur-sm ${
        props.sheet ? 'mx-0 mt-auto mb-0 w-full max-w-none' : 'm-auto w-[min(calc(100%-2rem),28rem)]'
      }`}
    >
      <m.div
        {...motion}
        transition={{ duration: 0.25, ease: EASE }}
        className={`max-h-[calc(100dvh-2rem)] overflow-y-auto border border-gold/20 bg-surface shadow-raised ${
          props.sheet ? 'rounded-t-lg p-4 pb-[max(1rem,env(safe-area-inset-bottom))]' : 'rounded-lg p-6'
        }`}
      >
        {props.children}
      </m.div>
    </dialog>
  );
}
```

- [ ] **Step 9: Motion root in Game.tsx**

In `apps/web/src/ui/Game.tsx`:
- Add imports: `import { AnimatePresence, LazyMotion, MotionConfig } from 'motion/react';`
- Above `export function Game()` add:
  ```ts
  const loadMotion = () => import('./motionFeatures').then((mod) => mod.default);
  ```
- Inside `Game()` add, after the `lang` effect:
  ```ts
  const reduceMotion = useSettings((s) => s.reduceMotion);
  // The CSS rule in globals.css that stills transitions reads this attribute.
  useEffect(() => void document.documentElement.toggleAttribute('data-reduce-motion', reduceMotion), [reduceMotion]);
  ```
- Wrap the returned `<main>` in:
  ```tsx
  <LazyMotion features={loadMotion} strict>
    <MotionConfig reducedMotion={reduceMotion ? 'always' : 'user'}>
      {/* existing <main> … </main> */}
    </MotionConfig>
  </LazyMotion>
  ```
- Change `<main className="relative h-dvh bg-stone-950">` to `<main className="relative h-dvh overflow-hidden bg-navy text-ivory">`.
- Wrap the pause menu and settings conditionals so their exits play:
  ```tsx
  <AnimatePresence>
    {screen === 'paused' && (
      <PauseMenu key="pause" onResume={() => setScreen('playing')} onSettings={() => setSettingsOpen(true)} onMenu={() => setScreen('menu')} />
    )}
  </AnimatePresence>
  {/* Rendered after the pause menu so its dialog opens on top of it. */}
  <AnimatePresence>{settingsOpen && <Settings key="settings" onClose={() => setSettingsOpen(false)} />}</AnimatePresence>
  ```
- Restyle `Loading`:
  ```tsx
  function Loading() {
    return <p className="grid h-full place-items-center text-muted motion-safe:animate-pulse">{useT().loading}</p>;
  }
  ```
`strict` makes a stray `motion.div` (instead of `m.div`) throw in development, which keeps the full bundle out.

- [ ] **Step 10: Verify**

Run: `npm run lint && npm run typecheck && npm test && npm run build`
Expected: all pass. The build downloads both fonts; if it reports that a subset does not exist for a family, drop only that subset from that family and note it in the commit.

Run: `npm run size -w @chess/web`
Expected: within `{ "firstLoadKb": 250, "totalKb": 550 }`. If `firstLoadKb` grew by more than ~8 KB, check that only `m`/`LazyMotion` are imported (no `motion.` components).

- [ ] **Step 11: Commit**

```bash
git add apps/web/package.json package-lock.json apps/web/src/app apps/web/src/ui/motion.ts apps/web/src/ui/motionFeatures.ts apps/web/src/ui/kit.tsx apps/web/src/ui/icons.tsx apps/web/src/ui/EngineCredit.tsx apps/web/src/ui/Modal.tsx apps/web/src/ui/Game.tsx
git commit -m "feat(web): Dark Luxury tokens, fonts, Motion and the house kit"
```

---

### Task 5: Board palette and lobby orbit

**Files:**
- Modify: `apps/web/src/scene/theme.ts` (`PALETTE`, `CAMERA`)
- Modify: `apps/web/src/scene/Scene.tsx` (prop, fallback)
- Modify: `apps/web/src/scene/CameraRig.tsx`
- Modify: `apps/web/src/ui/Game.tsx` (pass `orbit`)

**Interfaces:**
- Consumes: `reducedMotion` (Task 1).
- Produces: `Scene` default export takes `{ orbit: boolean }`; `CameraRig` takes `{ orbit: boolean }`; `CAMERA.orbitSecondsPerTurn = 90`. `cameraRig.intro()` under reduced motion now snaps the camera home and re-enables the controls (it used to return without touching them).

- [ ] **Step 1: Palette**

In `apps/web/src/scene/theme.ts` set these `PALETTE` values (leave the others):

```ts
  lightTile: '#E8DCC4', // ivory
  darkTile: '#6B4A2F', // walnut
  base: '#3A2617', // dark walnut frame
  selected: '#D9B86A', // gold
  lastMove: '#4E8F72', // soft emerald
  check: '#D2483F',
  marker: '#2FA37B', // emerald
  background: '#1A2233', // navy dusk; the fog fades the earth beyond the wall into it
  skyFill: '#7F93B8',
```

and add to `CAMERA`:

```ts
  orbitSecondsPerTurn: 90, // the slow circle behind the lobby
```

- [ ] **Step 2: Orbit in CameraRig**

In `apps/web/src/scene/CameraRig.tsx`:
- Import `useFrame` too: `import { useFrame, useThree } from '@react-three/fiber';` and `import { useGame } from '@/state/store';` is already there.
- Signature: `export function CameraRig({ orbit }: { orbit: boolean }) {`
- Add after `const settled = useRef(false);`:
  ```ts
  const gliding = useRef(false); // a glide owns the camera; the orbit waits
  ```
- Make `glide` mark itself:
  ```ts
  const glide = async (position: Vector3, target: Vector3, ms: number) => {
    const fromPosition = camera.current.position.clone();
    const fromTarget = controls.current.target.clone();
    controls.current.enabled = false;
    gliding.current = true;
    try {
      await tween(ms, (t) => {
        if (!camera.current || !controls.current) return;
        const eased = t * t * (3 - 2 * t);
        camera.current.position.lerpVectors(fromPosition, position, eased);
        controls.current.target.lerpVectors(fromTarget, target, eased);
        camera.current.lookAt(controls.current.target);
      });
    } finally {
      gliding.current = false;
    }
  };
  ```
- Replace `intro()` with:
  ```ts
  async intro() {
    if (reducedMotion()) {
      // no descent: stand at home at once (the lobby orbit may have left the camera elsewhere)
      camera.current.position.copy(home);
      controls.current.target.copy(centre);
      camera.current.lookAt(centre);
      unlock();
      return;
    }
    camera.current.position.copy(home).multiplyScalar(CAMERA.introScale);
    await glide(home, centre, CAMERA.introMs);
    unlock();
  },
  ```
- After the `gameId` effect add:
  ```ts
  // Behind the lobby the camera circles the board; leaving it descends to the player's side as a new game does.
  useSettings((s) => s.reduceMotion); // re-render when the setting changes, so the orbit stops at once
  const orbiting = orbit && !reducedMotion();
  useEffect(() => {
    if (!orbiting) return;
    return () => void cameraRig.intro();
  }, [orbiting]);

  useFrame((_, delta) => {
    if (!orbiting || gliding.current || useGame.getState().cinematic) return;
    controls.current.enabled = false; // or its angle limits would clamp the circle
    const target = controls.current.target;
    const p = camera.current.position;
    const a = (delta * 2 * Math.PI) / CAMERA.orbitSecondsPerTurn;
    const [c, s] = [Math.cos(a), Math.sin(a)];
    const [dx, dz] = [p.x - target.x, p.z - target.z];
    p.x = target.x + dx * c - dz * s;
    p.z = target.z + dx * s + dz * c;
    camera.current.lookAt(target);
  });
  ```
  (Play now starts a new game, whose `gameId` effect also calls `intro()`; both glides share start and end, so they agree.)

- [ ] **Step 3: Scene prop and fallback**

In `apps/web/src/scene/Scene.tsx`:
- `export default function Scene({ orbit }: { orbit: boolean }) {`
- `<CameraRig orbit={orbit} />`
- Replace the no-WebGL return with:
  ```tsx
  return (
    <div className="grid h-full place-items-center p-6">
      <p role="alert" className="max-w-sm rounded-lg border border-gold/20 bg-surface p-6 text-center text-muted shadow-card">
        {t.noWebGL}
      </p>
    </div>
  );
  ```

In `apps/web/src/ui/Game.tsx` change `<Scene />` to `<Scene orbit={screen === 'menu'} />`.

- [ ] **Step 4: Verify**

Run: `npm run lint && npm run typecheck && npm test`
Expected: PASS (`camera.test.ts` tests the field-of-view maths, not `intro()`).

Run the app: `npm run dev`, open http://localhost:3000. Expected: walnut/ivory board, navy sky, the camera slowly circling behind the menu; clicking the old Start descends to the board. Check DevTools console: no errors.

- [ ] **Step 5: Commit**

```bash
git add apps/web/src/scene apps/web/src/ui/Game.tsx
git commit -m "feat(web): walnut and ivory board, navy dusk, and a lobby orbit"
```

---

### Task 6: Lobby — layout, hero, mode cards, two players, computer, showcase

**Files:**
- Modify: `apps/web/src/ui/MainMenu.tsx` (rewrite; online panel moves out in Task 7 — until then keep the old `OnlinePanel` function in this file, restyled only by swapping class constants)
- Create: `apps/web/src/ui/lobby/SidePicker.tsx`, `apps/web/src/ui/lobby/ComputerPanel.tsx`, `apps/web/src/ui/lobby/Showcase.tsx`
- Modify: `apps/web/src/ui/i18n.ts`, `apps/web/src/ui/Game.tsx` (AnimatePresence around the menu)

**Interfaces:**
- Consumes: kit, icons, `rise`, `EASE`, `EngineCredit` (Task 4); `useComputer.start`, `prefetchEngine`.
- Produces: `MainMenu({ onPlay, onSettings })` unchanged props; `SidePicker()`; `ComputerPanel({ onBack, onPlay })`; `Showcase()`.

- [ ] **Step 1: Strings**

In `en` add:

```ts
  heroEyebrow: 'Living pieces · Real fights · Rated online',
  heroTitle: 'Every capture is a duel.',
  heroLead: 'Command an army that fights for every square. Outthink your rival, then watch the clash.',
  playNow: 'Play now',
  chooseMode: 'Choose a mode',
  howItPlays: 'How it plays',
  modeTwoDesc: 'A friend on this device',
  modeComputerDesc: 'Stockfish, four strengths',
  modeOnlineDesc: 'Rated games with an invite link',
  features: [
    { title: 'Captures are duels', body: 'Every capture plays out as a fight, filmed up close.' },
    { title: 'Play anyone', body: 'A friend beside you, the computer at four strengths, or a rated game online.' },
    { title: 'Your keyboard, your language', body: 'Type moves like Nf3, and play in English or Tiếng Việt.' },
  ],
  footerRights: (year: number) => `© ${year} Combat Chess`,
```

In `vi` add:

```ts
  heroEyebrow: 'Quân cờ sống · Giao tranh thật · Xếp hạng online',
  heroTitle: 'Mỗi nước ăn quân là một trận đấu.',
  heroLead: 'Chỉ huy đạo quân chiến đấu vì từng ô cờ. Đi trước đối thủ một nước, rồi xem trận giao tranh.',
  playNow: 'Chơi ngay',
  chooseMode: 'Chọn chế độ',
  howItPlays: 'Cách chơi',
  modeTwoDesc: 'Hai người trên cùng thiết bị',
  modeComputerDesc: 'Stockfish, bốn mức độ',
  modeOnlineDesc: 'Ván xếp hạng qua link mời',
  features: [
    { title: 'Ăn quân là giao đấu', body: 'Mỗi lần ăn quân là một trận đấu được quay cận cảnh.' },
    { title: 'Chơi với bất kỳ ai', body: 'Bạn bè bên cạnh, máy với bốn mức độ, hoặc ván xếp hạng online.' },
    { title: 'Bàn phím và ngôn ngữ của bạn', body: 'Gõ nước đi như Nf3, chơi bằng tiếng Anh hoặc tiếng Việt.' },
  ],
  footerRights: (year) => `© ${year} Combat Chess`,
```

- [ ] **Step 2: SidePicker**

`apps/web/src/ui/lobby/SidePicker.tsx`:

```tsx
'use client';

import { TEAM } from '@/scene/theme';
import { useSettings } from '@/state/settings';
import { useGame } from '@/state/store';
import { useT } from '../i18n';
import { Segmented } from '../kit';

/** Which army stands nearest the player. */
export function SidePicker() {
  const t = useT();
  const side = useSettings((s) => s.side);
  const update = useSettings((s) => s.update);
  const animating = useGame((s) => s.phase === 'animating'); // a fight is using the camera
  return (
    <Segmented
      id="side-label"
      label={t.sideLabel}
      value={side}
      disabled={animating}
      onChange={(value) => update({ side: value })}
      options={(['w', 'b'] as const).map((color) => ({
        value: color,
        label: (
          <>
            <span aria-hidden className="size-3 rounded-full" style={{ background: TEAM[color] }} />
            {t.team[color]}
          </>
        ),
      }))}
    />
  );
}
```

- [ ] **Step 3: ComputerPanel**

`apps/web/src/ui/lobby/ComputerPanel.tsx` (logic copied from the old `ComputerPanel` in `MainMenu.tsx`):

```tsx
'use client';

import { useComputer } from '@/engine/computer';
import { COMPUTER_TIMES, LEVELS } from '@/engine/levels';
import { useSettings } from '@/state/settings';
import { useGame } from '@/state/store';
import { useT } from '../i18n';
import { BUTTON, Segmented } from '../kit';
import { SidePicker } from './SidePicker';

/** Choosing the side, the computer's strength and the time, then starting. */
export function ComputerPanel({ onBack, onPlay }: { onBack: () => void; onPlay: () => void }) {
  const t = useT();
  const level = useSettings((s) => s.computerLevel);
  const minutes = useSettings((s) => s.computerMinutes);
  const update = useSettings((s) => s.update);
  const failed = useComputer((s) => s.error !== null);
  const start = useComputer((s) => s.start);
  const animating = useGame((s) => s.phase === 'animating');

  function begin() {
    void start(); // the engine loads behind the camera's descent; the machine moves once it is ready
    onPlay();
  }

  return (
    <>
      {failed && (
        <p role="alert" className="text-sm text-danger">
          {t.engineError}
        </p>
      )}
      <SidePicker />
      <Segmented
        id="level-label"
        label={t.strength}
        value={level}
        columns={2}
        onChange={(value) => update({ computerLevel: value })}
        options={LEVELS.map((value) => ({ value, label: t.level[value] }))}
      />
      <Segmented
        id="computer-time-label"
        label={t.timeControl}
        value={minutes}
        columns={2}
        onChange={(value) => update({ computerMinutes: value })}
        options={COMPUTER_TIMES.map((value) => ({ value, label: value ? t.minutes(value) : t.unlimited }))}
      />
      <button autoFocus onClick={begin} disabled={animating} className={BUTTON.primary}>
        {t.start}
      </button>
      <button onClick={onBack} className={BUTTON.secondary}>
        {t.back}
      </button>
    </>
  );
}
```

- [ ] **Step 4: Showcase**

`apps/web/src/ui/lobby/Showcase.tsx`:

```tsx
'use client';

import { m } from 'motion/react';
import { EngineCredit } from '../EngineCredit';
import { useT } from '../i18n';
import { Keyboard, Swords, Users } from '../icons';
import { CARD } from '../kit';
import { EASE } from '../motion';

const ICONS = [Swords, Users, Keyboard];

/** "How it plays", revealed on scroll, and the footer. */
export function Showcase() {
  const t = useT();
  return (
    <>
      <section id="how" aria-labelledby="how-title" className="scroll-mt-6 py-16">
        <h2 id="how-title" className="font-display text-3xl font-semibold text-ivory sm:text-4xl">
          {t.howItPlays}
        </h2>
        <ul className="mt-8 grid gap-4 md:grid-cols-3">
          {t.features.map((feature, i) => {
            const Icon = ICONS[i];
            return (
              <m.li
                key={feature.title}
                initial={{ opacity: 0, y: 24 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true, amount: 0.4 }}
                transition={{ duration: 0.5, ease: EASE, delay: i * 0.08 }}
                className={`${CARD} p-6`}
              >
                <span aria-hidden className="grid size-11 place-items-center rounded-md bg-gold/10 text-gold">
                  <Icon className="size-6" />
                </span>
                <h3 className="mt-4 font-display text-xl font-semibold text-ivory">{feature.title}</h3>
                <p className="mt-2 text-sm text-muted">{feature.body}</p>
              </m.li>
            );
          })}
        </ul>
      </section>
      <footer className="flex flex-col gap-1 border-t border-line/60 pt-4 text-xs text-muted sm:flex-row sm:items-center sm:justify-between">
        {/* the year at build and in the browser can differ on New Year's Eve */}
        <p suppressHydrationWarning>{t.footerRights(new Date().getFullYear())}</p>
        <EngineCredit />
      </footer>
    </>
  );
}
```

- [ ] **Step 5: MainMenu rewrite**

Replace the `MainMenu` function and the file's imports with the code below, then re-add the imports the kept `OnlinePanel` still needs (`TIME_CONTROLS` from `@chess/shared/protocol`, `useRef` from react, `serverUrl` from `@/net/server`, `FIELD` from `./kit`). Keep `OnlinePanel` below it for now, swapping its `primary`/`secondary` constants for `BUTTON.primary`/`BUTTON.secondary` and `text-stone-300` → `text-muted`, `text-red-400` → `text-danger`, `bg-stone-800` input → `FIELD`; delete the old `ComputerPanel` and the `primary`/`secondary`/`pressed` constants):

```tsx
'use client';

import { AnimatePresence, m } from 'motion/react';
import { useEffect, useState, type ReactNode } from 'react';
import { useComputer } from '@/engine/computer';
import { prefetchEngine } from '@/engine/prefetch';
import { useAccount } from '@/net/account';
import { useOnline } from '@/net/online';
import { prefersReducedMotion } from '@/state/settings';
import { useGame } from '@/state/store';
import { useT } from './i18n';
import { ChevronRight, Cpu, Crown, Gear, Globe, Users } from './icons';
import { BUTTON, CARD, IconButton } from './kit';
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
```

- [ ] **Step 6: Exit animation for the menu**

In `apps/web/src/ui/Game.tsx` wrap the menu:

```tsx
<AnimatePresence>
  {screen === 'menu' && <MainMenu key="menu" onPlay={() => setScreen('playing')} onSettings={() => setSettingsOpen(true)} />}
</AnimatePresence>
```

- [ ] **Step 7: Verify**

Run: `npm run lint && npm run typecheck && npm test`
Expected: PASS.

`npm run dev`, then in the browser: hero text staggers in, three cards; "Two players" → side picker + Start → board; menu (Escape → Main menu) shows Continue + New game; "Play the computer" → setup → Start → the computer answers `e4`; "Play now" starts a computer game; "How it plays" scrolls, tiles rise in once. No console errors.

Also reload with the network throttled to "Fast 4G": the hero starts at `opacity: 0` in the static HTML and must appear as soon as the page hydrates (well under a second after the first paint). If it lags noticeably, make the headline and the CTA plain elements (keep the stagger on the eyebrow and the lead line), so the call to action never waits on JavaScript.

- [ ] **Step 8: Commit**

```bash
git add apps/web/src/ui
git commit -m "feat(web): the lobby — hero, mode cards and how it plays"
```

---

### Task 7: Online card, account chip, profile

**Files:**
- Create: `apps/web/src/ui/lobby/OnlinePanel.tsx` (moved out of `MainMenu.tsx`, restyled)
- Modify: `apps/web/src/ui/MainMenu.tsx` (import it, add the chip), `apps/web/src/ui/Profile.tsx`

**Interfaces:**
- Consumes: `BUTTON`, `FIELD`, `Segmented` (Task 4).
- Produces: `OnlinePanel({ onBack, onProfile })`, `AccountChip({ onOpen })` from `@/ui/lobby/OnlinePanel`.

- [ ] **Step 1: Move and restyle the online panel**

Create `apps/web/src/ui/lobby/OnlinePanel.tsx` containing the old `OnlinePanel` function verbatim in logic, with these exact style changes, plus `AccountChip`:
- imports: `'use client';`, `TIME_CONTROLS` from `@chess/shared/protocol`, `useRef, useState` from react, `useComputer`, `useAccount`, `useOnline`, `serverUrl`, `useGame`, `useT` from `../i18n`, `BUTTON, FIELD, Segmented` from `../kit`.
- every `primary` → `BUTTON.primary`, `secondary` → `BUTTON.secondary`; `text-stone-300` → `text-muted`; `text-red-400` → `text-danger`; the invite `<input>` class → `FIELD`; provider links: `` className={index === 0 ? BUTTON.primary : BUTTON.secondary} ``.
- the time-control group becomes:
  ```tsx
  <Segmented
    id="time-label"
    label={t.timeControl}
    value={minutes}
    onChange={setMinutes}
    options={TIME_CONTROLS.map((value) => ({ value, label: t.minutes(value) }))}
  />
  ```
- the signed-in header becomes:
  ```tsx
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
  ```

Append `AccountChip`:

```tsx
/** The signed-in player in the lobby's top bar; opens the profile. Its name is the player's, never "Profile". */
export function AccountChip({ onOpen }: { onOpen: () => void }) {
  const user = useAccount((s) => s.user);
  const signedIn = useAccount((s) => s.status === 'signed-in');
  const status = useOnline((s) => s.status);
  if (!signedIn || !user || status !== 'off') return null;
  return (
    <button
      onClick={onOpen}
      className="flex min-h-11 items-center gap-2 rounded-full border border-gold/20 bg-surface/80 py-1 pr-3 pl-1 text-sm backdrop-blur-md transition-colors hover:border-gold/50"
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
```

- [ ] **Step 2: Wire into MainMenu**

In `MainMenu.tsx`: delete the local `OnlinePanel`, remove now-unused imports (`TIME_CONTROLS`, `useRef`, `serverUrl`, `useAccount` stays for `load()`), add `import { AccountChip, OnlinePanel } from './lobby/OnlinePanel';`, and replace the `{/* AccountChip joins here in Task 7 */}` comment with `<AccountChip onOpen={() => setPanel('profile')} />`.

- [ ] **Step 3: Restyle Profile**

In `apps/web/src/ui/Profile.tsx`:
- delete the `primary`/`secondary` constants; `import { BUTTON, FIELD } from './kit';`
- buttons: `className={BUTTON.primary}` (Save), `className={BUTTON.secondary}` (Load more, Back).
- input: `` className={`${FIELD} flex-1`} `` (drop the old outline classes; `FIELD` handles `aria-invalid`).
- `text-stone-300` → `text-muted`, `text-stone-400` → `text-muted`, `text-red-400` → `text-danger`.
- history row `<li>`: `className="flex items-center gap-3 rounded-md border border-line bg-ink/40 px-3 py-2 text-sm"`; the delta `<span>`: `` className={`font-semibold tabular-nums ${game.delta > 0 ? 'text-emerald-bright' : game.delta < 0 ? 'text-danger' : 'text-muted'}`} ``.
- history heading: `className="text-sm font-semibold tracking-wide text-gold uppercase"`.

The row text `{outcome(t, game)} · {game.opponent.name}` must stay in one element (e2e: `getByText('Win · E2E Bob')`).

- [ ] **Step 4: Verify**

Run: `npm run lint && npm run typecheck && npm test`
Expected: PASS. `grep -rn "stone-\|amber-" apps/web/src/ui/lobby apps/web/src/ui/MainMenu.tsx apps/web/src/ui/Profile.tsx` → no output.

- [ ] **Step 5: Commit**

```bash
git add apps/web/src/ui
git commit -m "feat(web): online card, account chip and profile in the new style"
```

---

### Task 8: In-game HUD

**Files:**
- Modify: `apps/web/src/ui/Game.tsx` (grid layout, toast)
- Modify: `apps/web/src/ui/Hud.tsx` (rewrite)
- Create: `apps/web/src/ui/hud/PlayerCard.tsx`, `apps/web/src/ui/hud/CheckToast.tsx`, `apps/web/src/ui/useFullscreen.ts`
- Modify: `apps/web/src/ui/i18n.ts`

**Interfaces:**
- Consumes: `captured`, `GLYPH` (Task 2); `useComputer.resign` (Task 3); kit/icons/Modal (Task 4).
- Produces: `Hud({ onPause })` (renders a fragment of grid items); `PlayerCard({ color, className })`; `CheckToast()`; `useFullscreen(): { active: boolean; supported: boolean; toggle(): void }`; `FullscreenButton({ showLabel?: boolean })` exported from `Hud.tsx` for the pause menu.

- [ ] **Step 1: Strings**

`en`:

```ts
  sound: 'Sound',
  flip: 'Flip board',
  fullscreen: 'Full screen',
  exitFullscreen: 'Exit full screen',
  computerName: (level: string) => `Computer · ${level}`,
  captured: 'Captured',
  gameControls: 'Game controls',
```

`vi`:

```ts
  sound: 'Âm thanh',
  flip: 'Lật bàn cờ',
  fullscreen: 'Toàn màn hình',
  exitFullscreen: 'Thoát toàn màn hình',
  computerName: (level) => `Máy · ${level}`,
  captured: 'Đã ăn',
  gameControls: 'Điều khiển ván cờ',
```

- [ ] **Step 2: useFullscreen**

`apps/web/src/ui/useFullscreen.ts`:

```ts
import { useSyncExternalStore } from 'react';

const subscribe = (onChange: () => void) => {
  document.addEventListener('fullscreenchange', onChange);
  return () => document.removeEventListener('fullscreenchange', onChange);
};
const never = () => () => {};

/** Whether the page is full screen, and whether it can be (iPhone Safari, for one, cannot). */
export function useFullscreen() {
  const active = useSyncExternalStore(subscribe, () => document.fullscreenElement !== null, () => false);
  const supported = useSyncExternalStore(never, () => document.fullscreenEnabled === true, () => false);
  const toggle = () =>
    void (active ? document.exitFullscreen() : document.documentElement.requestFullscreen()).catch(() => {
      // refused (no user gesture, or a policy): the page simply stays as it is
    });
  return { active, supported, toggle };
}
```

- [ ] **Step 3: PlayerCard with an isolated clock**

`apps/web/src/ui/hud/PlayerCard.tsx`:

```tsx
'use client';

import type { Color } from 'chess.js';
import { useEffect, useState } from 'react';
import { useComputer } from '@/engine/computer';
import { captured, GLYPH } from '@/game/material';
import { useOnline } from '@/net/online';
import { TEAM } from '@/scene/theme';
import { useGame } from '@/state/store';
import { useT } from '../i18n';

const other = (color: Color): Color => (color === 'w' ? 'b' : 'w');

/** One army: who plays it, what it has taken, its clock. The side to move glows. Each name is rendered once. */
export function PlayerCard({ color, className = '' }: { color: Color; className?: string }) {
  const t = useT();
  const mode = useGame((s) => s.mode);
  const seat = useGame((s) => s.seat);
  const toMove = useGame((s) => s.result === null && s.turn === color);
  const inCheck = useGame((s) => s.result === null && s.inCheck && s.turn === color);
  const pieces = useGame((s) => s.pieces);
  const player = useOnline((s) => (mode === 'online' ? s.players[color] : null)); // online: the account in that seat
  const level = useComputer((s) => s.level);
  const machine = mode === 'computer' && color !== seat;
  const thinking = useComputer((s) => s.thinking) && machine;
  const { taken, lead } = captured(pieces)[color];
  const name = player ? `${player.name} · ${player.rating}` : machine ? t.computerName(t.level[level]) : t.team[color];

  return (
    <section
      aria-label={t.team[color]}
      data-active={toMove}
      className={`relative flex min-w-0 items-center gap-3 bg-surface px-3 py-2 transition-[box-shadow,border-color] duration-250 data-[active=true]:shadow-[inset_3px_0_0_var(--color-emerald-bright)] landscape:mx-3 landscape:my-1 landscape:rounded-md landscape:border landscape:border-line landscape:bg-surface-2/60 landscape:data-[active=true]:border-emerald/60 short:landscape:py-1 ${className}`}
    >
      <span
        aria-hidden
        data-check={inCheck}
        className="size-3 shrink-0 rounded-full ring-2 ring-ink data-[check=true]:animate-pulse-danger data-[check=true]:ring-danger"
        style={{ background: TEAM[color] }}
      />
      <div className="min-w-0 flex-1">
        <p className="truncate text-sm font-medium text-ivory">
          {name}
          {color === seat && <span className="text-muted"> ({t.you})</span>}
        </p>
        <p className="flex min-h-4 items-center gap-1.5 text-xs text-muted">
          {taken.length > 0 && (
            <span className="truncate tracking-tighter" style={{ color: TEAM[other(color)] }}>
              <span className="sr-only">{t.captured}: </span>
              {taken.map((type) => GLYPH[type]).join('')}
            </span>
          )}
          {lead > 0 && <span className="font-semibold text-gold-light">+{lead}</span>}
          {thinking && (
            <span
              role="status"
              className="animate-shimmer bg-[linear-gradient(90deg,var(--color-muted),var(--color-ivory),var(--color-muted))] bg-[length:200%_100%] bg-clip-text text-transparent"
            >
              {t.thinking}
            </span>
          )}
        </p>
      </div>
      <Clock color={color} />
    </section>
  );
}

/** A time is known when something happens; in between, this counts down. Only the running clock ticks. */
function Clock({ color }: { color: Color }) {
  const mode = useGame((s) => s.mode);
  const online = useOnline((s) => s);
  const computer = useComputer((s) => s);
  const { clocks, clocksAt, running } = mode === 'computer' ? computer : online;
  const [now, setNow] = useState(0);
  useEffect(() => {
    if (running !== color) return;
    const timer = setInterval(() => setNow(performance.now()), 250);
    return () => clearInterval(timer);
  }, [running, color]);
  if (mode === 'local' || (mode === 'computer' && !computer.minutes)) return null;

  // `now` is older than `clocksAt` until the first tick after a change, hence the floor at zero
  const elapsed = color === running ? Math.max(0, now - clocksAt) : 0;
  const seconds = Math.ceil(Math.max(0, clocks[color] - elapsed) / 1000);
  return (
    <span
      data-running={color === running}
      data-low={seconds <= 30}
      className="rounded-sm px-2 py-0.5 text-lg font-semibold text-ivory tabular-nums data-[low=true]:text-danger data-[running=true]:bg-emerald/20 data-[running=true]:data-[low=true]:animate-pulse-danger data-[running=true]:data-[low=false]:text-emerald-bright landscape:text-2xl short:landscape:text-lg"
    >
      {Math.floor(seconds / 60)}:{String(seconds % 60).padStart(2, '0')}
    </span>
  );
}
```

- [ ] **Step 4: CheckToast**

`apps/web/src/ui/hud/CheckToast.tsx`:

```tsx
'use client';

import { AnimatePresence, m } from 'motion/react';
import { useEffect, useState } from 'react';
import { useGame } from '@/state/store';
import { useT } from '../i18n';
import { EASE } from '../motion';

/** "Check!" over the top of the board for a moment. Screen readers already hear it in the move ("Qh4+"). */
export function CheckToast() {
  const t = useT();
  const check = useGame((s) => (s.inCheck && !s.result ? s.history.length : null)); // one toast per checking move
  const [hidden, setHidden] = useState<number | null>(null);
  useEffect(() => {
    if (check === null) return;
    const timer = setTimeout(() => setHidden(check), 1200);
    return () => clearTimeout(timer);
  }, [check]);

  return (
    <div aria-hidden className="pointer-events-none absolute inset-x-0 top-4 flex justify-center">
      <AnimatePresence>
        {check !== null && check !== hidden && (
          <m.p
            key={check}
            initial={{ opacity: 0, y: -12, scale: 0.96 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -8 }}
            transition={{ duration: 0.25, ease: EASE }}
            className="rounded-full border border-danger/50 bg-ink/85 px-5 py-1.5 font-display text-xl font-semibold tracking-wide text-danger shadow-raised backdrop-blur"
          >
            {t.check}!
          </m.p>
        )}
      </AnimatePresence>
    </div>
  );
}
```

- [ ] **Step 5: Hud rewrite**

Replace `apps/web/src/ui/Hud.tsx` with (the bodies of `MoveInput`, `MoveList`, `Status`'s live region and `trouble` logic are the old ones, restyled):

```tsx
'use client';

import { AnimatePresence } from 'motion/react';
import { useEffect, useId, useRef, useState, type FormEvent } from 'react';
import { play } from '@/audio/audio';
import { useComputer } from '@/engine/computer';
import { useOnline } from '@/net/online';
import { useSettings } from '@/state/settings';
import { isLocked, undoPlies, useGame } from '@/state/store';
import { PlayerCard } from './hud/PlayerCard';
import { resultText, useT } from './i18n';
import { Expand, Flag, Flip, List, Menu, Pause, Shrink, SoundOff, SoundOn, Undo } from './icons';
import { BUTTON, FIELD, IconButton } from './kit';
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
      <div className="flex items-center justify-between gap-1 px-2 pt-2 [grid-area:icons] portrait:hidden">
        <PauseButton onPause={onPause} />
        <div className="flex gap-1">
          <SoundButton />
          <FlipButton />
          <FullscreenButton />
        </div>
      </div>
      <PlayerCard color={far} className="[grid-area:opp] portrait:pt-[max(0.5rem,env(safe-area-inset-top))]" />
      <Status />
      <div className="px-3 py-2 [grid-area:input] portrait:hidden short:landscape:py-1">
        <MoveInput />
      </div>
      <div className="flex min-h-0 flex-col px-3 [grid-area:moves] portrait:hidden">
        <MoveList />
      </div>
      <PlayerCard color={near} className="[grid-area:me]" />
      <div className="flex gap-2 p-3 pb-[max(0.75rem,env(safe-area-inset-bottom))] [grid-area:actions] portrait:hidden short:landscape:py-2">
        <UndoButton />
        <ResignButton onResign={() => setResigning(true)} />
      </div>
      <nav
        aria-label={t.gameControls}
        className="flex justify-around border-t border-gold/15 bg-surface px-2 pt-1 pb-[max(0.25rem,env(safe-area-inset-bottom))] [grid-area:bar] landscape:hidden"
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
              <MoveInput />
              <MoveList />
              <button onClick={() => setDrawer(false)} className={BUTTON.secondary}>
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
    <div className="bg-surface px-3 py-1.5 text-sm [grid-area:status] landscape:bg-transparent landscape:py-2 landscape:text-base short:landscape:py-1 short:landscape:text-sm">
      <p className="flex flex-wrap items-center gap-2 text-ivory">
        {outcome ?? t.toMove(t.team[turn])}
        {!result && inCheck && (
          <span className="rounded-sm bg-danger/15 px-1.5 py-0.5 text-xs font-semibold tracking-wide text-danger uppercase">{t.check}</span>
        )}
      </p>
      {trouble && (
        <p role="status" className="text-xs text-gold-light">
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
    <button onClick={undo} disabled={!possible} className={`${BUTTON.secondary} flex-1`}>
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
    <button onClick={onResign} disabled={animating} className={`${BUTTON.ghost} flex-1 hover:text-danger`}>
      <Flag />
      {t.resign}
    </button>
  );
}

function ResignDialog({ onClose }: { onClose: () => void }) {
  const t = useT();
  const online = useGame((s) => s.mode === 'online');
  function confirm() {
    if (online) useOnline.getState().resign(); // the server tells both players, and the game-over dialog follows
    else useComputer.getState().resign();
    onClose();
  }
  return (
    <Modal label={t.resignConfirm} onCancel={onClose}>
      <h2 className="font-display text-2xl font-semibold text-ivory">{t.resignConfirm}</h2>
      <div className="mt-6 flex gap-2">
        <button onClick={confirm} className={`${BUTTON.danger} flex-1`}>
          {t.yes}
        </button>
        <button autoFocus onClick={onClose} className={`${BUTTON.secondary} flex-1`}>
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
      <label htmlFor={id} className="text-xs text-muted short:landscape:sr-only">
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
          className={`${FIELD} flex-1`}
        />
        <button disabled={locked} className={`${BUTTON.primary} px-3`}>
          {t.move}
        </button>
      </div>
      {error && (
        <p id={`${id}-error`} role="alert" className="text-sm text-danger">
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
    <ol aria-label={t.moves} className="min-h-0 flex-1 overflow-y-auto rounded-md border border-line/60 bg-ink/30 p-2 text-sm tabular-nums">
      {rows.map(([first, second], i) => (
        <li key={i} ref={i === rows.length - 1 ? latest : undefined} className="grid grid-cols-[2rem_1fr_1fr] gap-2 py-0.5">
          <span className="text-subtle">{i + 1}.</span>
          {[first, second].map(
            (san, j) =>
              san && (
                <span
                  key={j}
                  aria-current={i * 2 + j === history.length - 1 ? 'step' : undefined}
                  className="rounded-sm px-1 text-ivory aria-[current=step]:bg-gold/20 aria-[current=step]:text-gold-light"
                >
                  {san}
                </span>
              ),
          )}
        </li>
      ))}
    </ol>
  );
}
```

The `MoveList` row structure (`li > span` with the number first) must stay: `e2e/fixtures.ts` counts `li > span:nth-child(n+2)`.

- [ ] **Step 6: Grid layout in Game.tsx**

Replace the `<div inert=…>` block in `apps/web/src/ui/Game.tsx` with:

```tsx
<div
  inert={screen === 'menu'}
  className="grid h-full grid-rows-[auto_minmax(0,1fr)_auto_auto_auto] [grid-template-areas:'opp'_'board'_'status'_'me'_'bar'] landscape:grid-cols-[minmax(0,1fr)_18rem] landscape:grid-rows-[auto_auto_auto_auto_minmax(0,1fr)_auto_auto] landscape:[grid-template-areas:'board_icons'_'board_opp'_'board_status'_'board_input'_'board_moves'_'board_me'_'board_actions'] xl:landscape:grid-cols-[minmax(0,1fr)_20rem] short:landscape:grid-cols-[minmax(0,1fr)_15rem]"
>
  {/* the side panel's surface, behind its grid items */}
  <div aria-hidden className="hidden border-l border-gold/15 bg-surface landscape:block landscape:[grid-area:1/2/-1/3]" />
  <div className="relative min-h-0 min-w-0 [grid-area:board]">
    <Scene orbit={screen === 'menu'} />
    <Cinematic />
    <CheckToast />
  </div>
  <Hud onPause={() => setScreen('paused')} />
</div>
```

and add `import { CheckToast } from './hud/CheckToast';`.

- [ ] **Step 7: Verify**

Run: `npm run lint && npm run typecheck && npm test`
Expected: PASS. If `react-hooks` flags `useOnline((s) => s)` / `useComputer((s) => s)` in `Clock`, keep it (it is the old pattern) unless the rule is an error; if it is, select the three fields with `useShallow` from `zustand/react/shallow`.

`npm run dev`: start a two-player game at 1280×720 — side panel with icons, two cards, status, input, list, Undo; play `f3 e5 g4 Qh4` → "Check!" toast never shows for mate (result set), Check badge + toast on a plain check (`e4 f6 Qh5+`); Flip swaps the camera; Sound toggles; Fullscreen works. Resize to 390×844 — opponent strip, board, status, you strip, bottom bar; Moves opens the drawer. Against the computer with 5 min: clocks, "Computer · Easy", Resign → Yes → Game over "Resignation — Blue wins".

- [ ] **Step 8: Commit**

```bash
git add apps/web/src/ui
git commit -m "feat(web): board-first HUD with player cards, icon bar and mobile layout"
```

---

### Task 9: Dialogs — pause, settings, promotion, game over, cinematic

**Files:**
- Modify: `apps/web/src/ui/PauseMenu.tsx`, `apps/web/src/ui/Settings.tsx`, `apps/web/src/ui/PromotionChooser.tsx`, `apps/web/src/ui/GameOverModal.tsx`, `apps/web/src/ui/Cinematic.tsx`, `apps/web/src/ui/i18n.ts`

**Interfaces:**
- Consumes: kit, Modal, `EngineCredit`, `FullscreenButton` (Task 8), `useComputer.resign` (Task 3), `GLYPH` (Task 2).
- Produces: same component props as before.

- [ ] **Step 1: Strings**

`en`:

```ts
  victory: 'Victory',
  defeat: 'Defeat',
  drawTitle: 'Draw',
  wins: (team: string) => `${team} wins`,
  moveCount: (count: number) => `${count} moves`,
  reduceMotion: 'Reduce motion',
  motion: 'Motion',
  about: 'About',
```

`vi`:

```ts
  victory: 'Chiến thắng',
  defeat: 'Thất bại',
  drawTitle: 'Hòa',
  wins: (team) => `${team} thắng`,
  moveCount: (count) => `${count} nước`,
  reduceMotion: 'Giảm chuyển động',
  motion: 'Chuyển động',
  about: 'Thông tin',
```

(`sound` exists from Task 8 and heads the Sound section.)

- [ ] **Step 2: PauseMenu**

Replace `apps/web/src/ui/PauseMenu.tsx` with:

```tsx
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
        <div className="landscape:hidden">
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
```

- [ ] **Step 3: Settings**

Replace `apps/web/src/ui/Settings.tsx` with:

```tsx
'use client';

import type { ReactNode } from 'react';
import { play } from '@/audio/audio';
import { useSettings, type Lang } from '@/state/settings';
import { EngineCredit } from './EngineCredit';
import { useT } from './i18n';
import { BUTTON, Segmented, Toggle } from './kit';
import { Modal } from './Modal';

const LANGUAGES: { value: Lang; label: string; lang: string }[] = [
  { value: 'en', label: 'English', lang: 'en' },
  { value: 'vi', label: 'Tiếng Việt', lang: 'vi' },
];

function Section({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="flex flex-col gap-2 border-t border-line/60 pt-4 first:border-0 first:pt-0">
      <h3 className="text-xs font-semibold tracking-[0.15em] text-gold uppercase">{title}</h3>
      {children}
    </section>
  );
}

export function Settings({ onClose }: { onClose: () => void }) {
  const t = useT();
  const { lang, musicVolume, sfxVolume, muted, reduceMotion, update } = useSettings();
  const sample = () => play('select'); // lets the player hear the new effects level
  const slider = 'h-11 w-full accent-gold';

  return (
    <Modal label={t.settings} onCancel={onClose}>
      <h2 className="mb-5 font-display text-3xl font-semibold text-ivory">{t.settings}</h2>
      <div className="flex flex-col gap-4">
        <Section title={t.language}>
          <Segmented id="language-label" label={t.language} value={lang} onChange={(value) => update({ lang: value })} options={LANGUAGES} />
        </Section>

        <Section title={t.sound}>
          <Toggle label={t.mute} pressed={muted} onChange={(value) => update({ muted: value })} />
          <label className="flex flex-col text-sm text-muted">
            {t.musicVolume}
            <input type="range" min={0} max={100} value={Math.round(musicVolume * 100)} onChange={(event) => update({ musicVolume: Number(event.target.value) / 100 })} className={slider} />
          </label>
          <label className="flex flex-col text-sm text-muted">
            {t.sfxVolume}
            <input
              type="range"
              min={0}
              max={100}
              value={Math.round(sfxVolume * 100)}
              onChange={(event) => update({ sfxVolume: Number(event.target.value) / 100 })}
              onPointerUp={sample}
              onKeyUp={(event) => event.key !== 'Tab' && sample()}
              className={slider}
            />
          </label>
        </Section>

        <Section title={t.motion}>
          <Toggle label={t.reduceMotion} pressed={reduceMotion} onChange={(value) => update({ reduceMotion: value })} />
        </Section>

        <Section title={t.about}>
          <EngineCredit />
        </Section>

        <button autoFocus onClick={onClose} className={BUTTON.gold}>
          {t.done}
        </button>
      </div>
    </Modal>
  );
}
```

Note: the Language section shows the `Segmented` label too; that is the group's accessible name (`aria-labelledby`), keep it.

- [ ] **Step 4: PromotionChooser**

Replace with:

```tsx
'use client';

import { AnimatePresence } from 'motion/react';
import { GLYPH } from '@/game/material';
import type { PromotionPiece } from '@/game/types';
import { TEAM } from '@/scene/theme';
import { useGame } from '@/state/store';
import { useT } from './i18n';
import { BUTTON } from './kit';
import { Modal } from './Modal';

const CHOICES: PromotionPiece[] = ['q', 'r', 'b', 'n'];

export function PromotionChooser() {
  const t = useT();
  const promoting = useGame((s) => s.phase === 'promoting');
  const turn = useGame((s) => s.turn); // the side promoting
  const choose = useGame((s) => s.choosePromotion);
  const cancel = useGame((s) => s.cancelPromotion);

  return (
    <AnimatePresence>
      {promoting && (
        <Modal key="promotion" label={t.promoteLabel} onCancel={cancel}>
          <h2 className="mb-4 font-display text-2xl font-semibold text-ivory">{t.promoteTo}</h2>
          <div className="grid grid-cols-4 gap-2">
            {CHOICES.map((piece, i) => (
              <button
                key={piece}
                autoFocus={i === 0}
                onClick={() => choose(piece)}
                className="flex min-h-24 flex-col items-center justify-center gap-1 rounded-md border border-line bg-surface-2/60 transition duration-150 hover:-translate-y-0.5 hover:border-gold/60 hover:bg-surface-2 active:scale-95"
              >
                <span aria-hidden className="text-4xl leading-none" style={{ color: TEAM[turn] }}>
                  {GLYPH[piece]}
                </span>
                <span className="text-xs text-muted">{t.piece[piece]}</span>
              </button>
            ))}
          </div>
          <button onClick={cancel} className={`${BUTTON.ghost} mt-3 w-full`}>
            {t.cancel}
          </button>
        </Modal>
      )}
    </AnimatePresence>
  );
}
```

- [ ] **Step 5: GameOverModal**

Replace with:

```tsx
'use client';

import { AnimatePresence, m } from 'motion/react';
import { useState } from 'react';
import { useOnline } from '@/net/online';
import { useGame } from '@/state/store';
import { resultText, useT } from './i18n';
import { Crown, Flag } from './icons';
import { BUTTON } from './kit';
import { Modal } from './Modal';
import { EASE } from './motion';

export function GameOverModal() {
  // A new key for every ending, including a second ending after an undo, so `closed` starts fresh each time.
  const ending = useGame((s) => (s.result ? `${s.gameId}-${s.history.length}` : null));
  return <AnimatePresence>{ending && <Ending key={ending} />}</AnimatePresence>;
}

function Ending() {
  const t = useT();
  // Read once: during the exit animation after an undo, the store's result is already gone.
  const [{ result, seat, moves }] = useState(() => {
    const s = useGame.getState();
    return { result: s.result!, seat: s.seat, moves: Math.ceil(s.history.length / 2) };
  });
  const newGame = useGame((s) => s.newGame);
  const online = useGame((s) => s.mode === 'online');
  const leave = useOnline((s) => s.leave);
  // Closing only hides the dialog so the final position can be studied.
  const [closed, setClosed] = useState(false);

  const draw = !('winner' in result);
  const won = !draw && (seat === null || result.winner === seat);
  const title = draw ? t.drawTitle : seat ? (won ? t.victory : t.defeat) : t.wins(t.team[result.winner]);

  return (
    <AnimatePresence>
      {!closed && (
        <Modal key="over" label={t.gameOver} onCancel={() => setClosed(true)}>
          <div className="flex flex-col items-center gap-4 text-center">
            <div className="relative grid size-24 place-items-center">
              {won && (
                <m.span
                  aria-hidden
                  className="absolute inset-0 rounded-full bg-[conic-gradient(from_0deg,transparent,rgb(201_169_97/0.55),transparent_25%,transparent_50%,rgb(201_169_97/0.55),transparent_75%)]"
                  initial={{ opacity: 0, scale: 0.4, rotate: 0 }}
                  animate={{ opacity: [0, 1, 0], scale: 1.7, rotate: 90 }}
                  transition={{ duration: 1.2, ease: EASE }}
                />
              )}
              <m.span
                initial={{ scale: 0.6, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                transition={{ type: 'spring', stiffness: 260, damping: 18, delay: 0.1 }}
                className={`relative grid size-20 place-items-center rounded-full border bg-gradient-to-b from-surface-2 to-ink ${
                  won ? 'border-gold/50 text-gold shadow-glow-gold' : 'border-line text-muted'
                }`}
              >
                {draw ? <span className="font-display text-4xl">½</span> : won ? <Crown className="size-10" /> : <Flag className="size-9" />}
              </m.span>
            </div>
            <h2 className={`font-display text-4xl font-semibold ${won ? 'text-gold-light' : 'text-ivory'}`}>{title}</h2>
            <p className="text-muted">{resultText(t, result)}</p>
            <p className="text-xs tracking-wide text-subtle uppercase">{t.moveCount(moves)}</p>
          </div>
          <div className="mt-6 flex flex-col gap-2 sm:flex-row">
            <button
              autoFocus
              onClick={online ? leave : newGame} // online there is no rematch: the room is left
              className={`${BUTTON.gold} flex-1`}
            >
              {online ? t.mainMenu : t.newGame}
            </button>
            <button onClick={() => setClosed(true)} className={`${BUTTON.secondary} flex-1`}>
              {t.viewBoard}
            </button>
          </div>
        </Modal>
      )}
    </AnimatePresence>
  );
}
```

`resultText` keeps "Checkmate — Blue wins" in the dialog (e2e `toContainText`). `text-subtle` on the move count is decorative extra info; the count is also in the move list.

- [ ] **Step 6: Cinematic**

In `apps/web/src/ui/Cinematic.tsx` change the bar colour `bg-black` → `bg-ink` and the fade `bg-black` → `bg-navy`.

- [ ] **Step 7: Verify**

Run: `npm run lint && npm run typecheck && npm test`
Expected: PASS. `grep -rn "stone-\|amber-\|bg-black" apps/web/src` → no output.

`npm run dev`: Escape → pause menu fades and scales in, fades out on Resume; Restart asks; Settings shows the four sections, Mute and Reduce motion toggle (with Reduce motion on, the lobby orbit stops and dialogs only fade); promote a pawn (`a4 b5 axb5 a6 bxa6 Nc6 a7 Rb8 axb8`) → four glyph tiles; mate → Game over with emblem burst. No console errors.

- [ ] **Step 8: Commit**

```bash
git add apps/web/src/ui
git commit -m "feat(web): restyled, animated dialogs and a game-over moment"
```

---

### Task 10: End-to-end updates

**Files:**
- Modify: `e2e/local.spec.ts`, `e2e/online.spec.ts`, `e2e/computer.spec.ts`

**Interfaces:**
- Consumes: the accessible names in Global Constraints.

- [ ] **Step 1: Local game opens from its card**

In `e2e/local.spec.ts`, before `await page.getByRole('button', { name: 'Start', exact: true }).click();` add:

```ts
  await page.getByRole('button', { name: 'Two players' }).click();
```

- [ ] **Step 2: Online resignation from the HUD**

In `e2e/online.spec.ts` replace:

```ts
  await bob.getByRole('button', { name: 'Menu' }).click({ force: true });
  await bob.getByRole('button', { name: 'Resign' }).click({ force: true });
```

with:

```ts
  await bob.getByRole('button', { name: 'Resign' }).click({ force: true }); // the side panel's Resign
```

(The following `Yes` click stays.)

- [ ] **Step 3: New test — resign against the computer**

Append to `e2e/computer.spec.ts`:

```ts
test('a player can resign against the computer', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('button', { name: 'Play the computer' }).click();
  await page.getByRole('button', { name: 'Beginner' }).click();
  await page.getByRole('button', { name: 'Start', exact: true }).click();
  await page.getByRole('button', { name: 'Resign' }).click();
  await page.getByRole('button', { name: 'Yes' }).click();
  await expect(page.getByRole('dialog', { name: 'Game over' })).toContainText('Resignation — Blue wins');
});
```

- [ ] **Step 4: Build the image and run the suite**

Run (repo root, Node 22, Docker running):

```bash
docker build -f apps/web/Dockerfile --build-arg NEXT_PUBLIC_SERVER_URL=http://localhost:3000 -t chess-web:e2e .
```

```bash
npm run e2e -- --project=chromium
```

Expected: all specs pass on chromium. Then run `npm run e2e` for all three browsers. If a spec fails with "strict mode violation", find which button names collide and rename the non-e2e one (never the e2e name).

- [ ] **Step 5: Commit**

```bash
git add e2e
git commit -m "test(e2e): follow the lobby's cards and the HUD's Resign; resign against the computer"
```

---

### Task 11: Responsive pass and full verification

**Files:**
- Modify: whatever the checks below expose (styles only).

- [ ] **Step 1: Screenshots at every size**

With `npm run dev` running, use the Playwright MCP (or the built-in browser's `resize_window`) to load http://localhost:3000 and capture the lobby and a two-player game at widths 320, 375, 390, 430, 768, 1024, 1280, 1440, 1920 (heights 640/812/844/932/1024/768/720/900/1080) and a landscape phone 844×390. Also open Settings, Pause, Promotion and Game over at 375×667.

At each size check in the page:

```js
document.documentElement.scrollWidth <= window.innerWidth // no horizontal overflow
```

and visually: no clipped text or buttons, the board fully visible, dialogs fully on screen (scrolling inside when taller than the viewport), bottom bar above the home indicator, every button at least 44 px.

- [ ] **Step 2: Fix what broke**

Fix only with Tailwind classes in the component that broke (e.g. `text-balance`, `min-w-0`, `truncate`, breakpoints). Re-check that size.

- [ ] **Step 3: Contrast spot-check**

In DevTools, check text contrast for `text-muted` on `bg-surface`, `text-gold` on `bg-surface`, `text-ink` on `bg-gold`, `text-ivory` on `bg-emerald`. Each must be ≥ 4.5:1 for normal text (≥ 3:1 for ≥ 18.66 px bold). If `text-ivory` on `bg-emerald` falls short, darken `--color-emerald` toward `#1a6b50` and recheck.

- [ ] **Step 4: Full checks**

Run each and record the output:

```bash
npm run lint
```

```bash
npm run typecheck
```

```bash
npm test
```

```bash
npm run build
```

```bash
npm run size -w @chess/web
```

```bash
npm run e2e
```

Expected: all green; size within budget; no console errors on any page (the e2e fixture fails on any).

- [ ] **Step 5: Commit**

```bash
git add apps/web/src
git commit -m "fix(web): responsive and contrast fixes from the screen-size pass"
```

(Skip the commit if nothing changed.)
