# 3D Combat Chess — Dark Luxury UI/UX Redesign

Date: 2026-11-29
Status: design approved in chat (§1–§4); spec awaiting review

## Goal

Make the game feel like a premium chess gaming product from the first second: a lobby that sells the game over the
live 3D courtyard, an in-game HUD that keeps the board central, consistent dialogs with motion, and a real mobile
layout. Theme: **Dark Luxury Chess** — navy/charcoal, walnut + ivory board, emerald and champagne gold accents.
Nothing that works today may break, and no control may exist without a real action behind it.

## Where things stand (observed on 2026-11-29)

- One route (`app/page.tsx` → `ui/Game.tsx`). The R3F `Scene` is always mounted; `MainMenu` is an overlay over the
  dimmed scene, `Hud` a column (landscape) or bar (portrait) beside it. Next 16.4, React 19.3, R3F 9, drei 10,
  Tailwind 4.3, zustand 5. No animation library. Bundle budget: 250 KB first load, 550 KB total
  (`bundle-budget.json`, `npm run size`).
- Identity: "Combat Chess". KayKit character pieces, Red vs Blue (`TEAM` in `scene/theme.ts`), medieval courtyard at
  dusk, captures play as cinematic fights with letterbox bars (`ui/Cinematic.tsx`).
- Working modes: two players on one device, vs computer (Stockfish worker, 4 levels, clocks), online (OAuth sign-in,
  rooms, invite link, rating, profile with history). No puzzles, practice or tutorial.
- Settings (`state/settings.ts`, persisted, sanitized): `lang` en/vi, `side`, `musicVolume`, `sfxVolume`, `muted`,
  `computerLevel`, `computerMinutes`.
- Existing behaviour to keep: native `<dialog>` modal (`ui/Modal.tsx`) with focus trap/Escape/focus return; Escape
  pauses; invite link `?room=` joins; online status drives the screen; engine failure returns to menu;
  `reducedMotion()` in `scene/tween.ts` already shortens tweens and camera moves; i18n in `ui/i18n.ts`.

## UI/UX problems found

1. No design tokens: stone/amber Tailwind defaults, button class strings copy-pasted in `MainMenu`, `Hud`,
   `PauseMenu`, `Settings`, `GameOverModal`, `PromotionChooser`.
2. The menu is a narrow card with a stack of equal-weight buttons: no hero, no hierarchy, modes are not explained,
   the 3D scene behind it is just dimmed.
3. No brand typography; system font everywhere.
4. HUD: plain text status, small clocks, no player identity, no captured material, no icon controls, check shown
   only as a small red word.
5. Dialogs: no motion, the game-over dialog is one line of text, promotion is four identical text buttons.
6. The board palette (sandstone/slate, yellow selection, green markers) does not match any UI colour.
7. Missing controls the brief expects: sound toggle and flip in game, fullscreen, reduce-motion setting, resign
   against the computer.

## Decisions made in chat

1. **Theme reach: UI + board.** Every DOM screen uses the new tokens; the 3D board is retinted (walnut/ivory,
   emerald/gold highlights) and the sky/fog go navy. The courtyard and the Red/Blue armies stay, so team names,
   i18n, piece materials and e2e tests are unchanged.
2. **Lobby shape: immersive + short scroll.** First viewport is the orbiting courtyard with hero + mode cards;
   scrolling reveals "How it plays" and a footer. One WebGL canvas only.
3. **New real controls:** HUD icon bar (sound, flip board, fullscreen), a Reduce motion setting, resign against the
   computer. (The answer also ticked "None of these"; read as a misclick, flagged in chat.)
4. **Motion library: Motion** (`motion` package, `motion/react`), loaded as `LazyMotion` + `m` + `domAnimation`, used
   only in DOM UI (lobby, HUD, dialogs), never inside the canvas.
5. **Hero "Play now"** starts a game against the computer with the saved level and time; with a game in progress
   it becomes **Continue** plus **New game**.

## §1 Design tokens

Declared once in `app/globals.css` with Tailwind 4 `@theme`, so they become utilities (`bg-surface`, `text-gold`,
`shadow-card`, …). No hex values in components except team colours read from `TEAM`.

| Token | Value | Use |
|---|---|---|
| `ink` | `#090D14` | page base, vignette |
| `navy` | `#0F1724` | app background |
| `surface` | `#151E2C` | cards, panels, dialogs |
| `surface-2` | `#1C2738` | raised / hover |
| `line` | `#2A3647` | borders, dividers |
| `emerald` | `#1F7A5C` | primary actions, active clock |
| `emerald-bright` | `#2FA37B` | hover, legal-move markers |
| `emerald-deep` | `#0F3D2E` | pressed, tinted backgrounds |
| `gold` | `#C9A961` | accents, headings, focus ring, selection |
| `gold-light` | `#E6CF94` | highlights on dark |
| `gold-deep` | `#8C7340` | pressed gold, hairlines |
| `ivory` | `#F3EDE0` | body text |
| `muted` | `#A3ACBA` | secondary text (AA on `surface`) |
| `subtle` | `#6E7889` | hints, disabled (decorative only, never sole carrier of info) |
| `danger` | `#E0605A` | check, errors, low time |

- **Type:** Cormorant Garamond 600 (display, headings) and Inter (UI, clocks with `tabular-nums`) via `next/font/google`,
  self-hosted at build, subsets `latin` + `vietnamese`, exposed as `--font-display` / `--font-sans`.
  Scale: display `clamp(2.5rem, 6vw, 4.5rem)`, h2 `1.75rem`, h3 `1.25rem`, body `1rem`, small `0.875rem`, micro `0.75rem`.
- **Radius:** `sm` 8 px, `md` 12 px, `lg` 20 px, `full`.
- **Shadows:** `card` (soft drop), `raised` (deeper drop), `glow-gold` (1 px gold ring + gold bloom) for the primary
  CTA and focus.
- **Borders:** hairline `gold/20` on cards and dialogs, `line` elsewhere.
- **Motion:** `--duration-fast` 150 ms, `--duration-base` 250 ms, `--duration-slow` 500 ms; `--ease-out`
  `cubic-bezier(.22,1,.36,1)`.
- **Spacing:** Tailwind's default 4 px scale; no arbitrary pixel values except safe-area insets.

### Board and scene palette (`scene/theme.ts` `PALETTE`)

| Key | New value |
|---|---|
| `lightTile` | `#E8DCC4` ivory |
| `darkTile` | `#6B4A2F` walnut |
| `base` | `#3A2617` dark walnut frame |
| `selected` | `#D9B86A` gold |
| `lastMove` | `#4E8F72` soft emerald |
| `check` | `#D2483F` (emissive glow kept) |
| `marker` | `#2FA37B` emerald |
| `background` (sky + fog) | `#1A2233` navy dusk |
| `skyFill` | `#7F93B8` cooler hemisphere |

`TEAM` (red/blue), `sun`, `flame` and courtyard stone stay.

## §2 Lobby

`ui/MainMenu.tsx` becomes the lobby; its panel logic (which panel shows, online/computer error states, `again`,
`twoPlayers`, `back`) is kept and moved into the new layout.

- **Stage:** full-viewport overlay, scrollable (`overflow-y-auto`), over the scene. Left-to-right gradient
  `ink/90 → transparent` on desktop, top-to-bottom on mobile. While the screen is `menu`, `CameraRig` runs a slow
  orbit around the board (about one turn per 90 s); it returns to its normal home on Play. Reduced motion: no orbit.
- **Top bar:** crown glyph + "Combat Chess" wordmark; right side: account chip (avatar, name, rating — opens the
  profile in the online card) when signed in, Settings icon button (accessible name "Settings").
- **Hero** (staggered fade + slide-up): eyebrow *Living pieces · Real fights · Rated online*; headline **"Every
  capture is a duel."**; one line *Command an army that fights for every square. Outthink your rival, then watch the
  clash.*; primary CTA **Play now** (vs computer, saved level/time; prefetches the engine on pointer hover, never on focus or load, which e2e relies on); with a game
  in progress: **Continue** (primary, autofocus) + **New game**; secondary links "Choose a mode" and "How it plays"
  scroll to their sections.
- **Mode cards** (stacked beside the hero ≥1024 px, 3 columns 768–1023 px, 1 column below): icon, name, one line, CTA, hover lift + scale 1.02 + gold
  hairline brighten.
  1. **Two players** — "A friend on this device". Setup: side (Segmented "Army nearest you"), **Start**.
  2. **Play the computer** — "Stockfish, four strengths". Setup: side, strength, time, **Start**.
  3. **Play online** — "Rated games with an invite link". Setup: the existing flow (sign in → time + **Create room**
     → waiting with copy link; Profile, Sign out).
  Choosing a card swaps the card list for that mode's setup panel (Motion `AnimatePresence` cross-fade and rise,
  `domAnimation` only, no `layout`, to keep Motion light); the panel's own **Back** returns to the cards. The
  "Two players" card adds one click before **Start** (e2e `local.spec.ts` gains that click). Online status other than `off`, or an online error, forces the online card open; an engine error forces the
  computer card open (same rules as today). The side choice is hidden once a room exists.
- **How it plays** (scroll reveal, `whileInView`, once): three tiles — *Captures are duels*, *Play anyone*,
  *Your keyboard, your language*.
- **Footer:** © Combat Chess, Stockfish credit with licence and source links.
- Not included: particles, Puzzles/Practice/Learn cards (no such features).

All accessible names used by e2e are kept: "Start" (exact), "Play the computer", "Play online", "Create room",
"Beginner", "Settings", "Profile", "Main menu".

## §3 In-game UI

`ui/Hud.tsx` is rebuilt from small components; `Status`, `MoveInput`, `MoveList`, `UndoButton` keep their logic.

- **Landscape / desktop side panel** (`w-72`, `xl:w-80`, `surface`, gold hairline on the inner edge):
  1. Icon bar: Pause (online: Menu), Sound on/off (`muted`), Flip board (`side` toggle; two-player games only, since
     the camera follows the seat against the computer and online; disabled while `phase === 'animating'`), Fullscreen (`document.fullscreenEnabled`; hidden otherwise). Each has a tooltip on
     hover and focus, and an `aria-label`; pressed state via `aria-pressed`.
  2. Two player cards, opponent on top, the near side at the bottom (follows `seat ?? side`): team dot; name (Red/Blue,
     "Computer · <level>", or online account name · rating, "(you)" kept); clock in large tabular digits when there
     is a time control; captured-pieces tray and material lead (+N). Side to move: emerald edge + soft glow. Clock
     under 30 s: `danger` + pulse. Computer thinking: shimmer "The computer is thinking…".
  3. Status line: "<Team> to move" / Check badge / result text; reconnecting and opponent-offline notices kept;
     the screen-reader live region kept.
  4. Move list: numbered two-column grid, latest move a gold pill, scrolled into view (list name "Moves" kept).
  5. Move input with existing validation (label "Type a move", button "Move").
  6. Actions: Undo; Resign (vs computer and online) behind a confirmation.
- **Clock isolation:** the 250 ms tick lives in a `Clock` leaf component, so cards and lists don't re-render with it.
- **Captured pieces:** derived from `pieces` against the starting set (8 pawns, 2 knights, 2 bishops, 2 rooks,
  1 queen per side; a promoted piece counts as its new type, a missing pawn is still a captured pawn). Values
  1/3/3/5/9; lead shown on the side ahead. Pure function in `game/material.ts` with tests.
- **Portrait / mobile:** opponent strip above the board (dot, name, clock, captured), board full width, "you" strip
  below (status, check badge, clock, captured), bottom action bar of five labelled icon buttons (Moves → existing
  drawer with list + input, Undo, Flip, Sound, Menu). Fullscreen and Resign live in the Menu dialog on mobile.
  Safe-area insets kept. Short landscape phones (height < 500 px): compact side panel (smaller cards, list scrolls).
- **3D feedback:** new palette colours (selected gold, emerald dot/ring markers, emerald last move, red check with
  glow). No new per-frame loops on the board.
- **Check toast:** a short "Check!" toast at the top of the board area (DOM, slides in, auto-hides after ~1.2 s,
  announced through the existing live region; not repeated by the toast).
- **Start transition:** the existing fade (now from navy) + camera descent.

## §4 Dialogs, motion, responsive, quality

### Dialogs

`ui/Modal.tsx` keeps the native `<dialog>` (`showModal`, focus trap, Escape → `onCancel`, focus return) and gains
the new look (`surface`, gold hairline, `lg` radius, backdrop `ink/70` + `backdrop-blur-sm`) and motion (fade +
scale .96→1 on open, fade on close). Callers wrap conditionally rendered modals in `AnimatePresence` so the exit
plays before unmount; the dialog is closed in the ref cleanup after the exit, as today.

- **Pause / Menu:** Resume (primary, autofocus), Restart (two players and vs computer, as today) and Resign (online
  and vs computer), each with the inline Yes/No confirmation kept, Settings, Fullscreen (mobile only, where supported), Main menu.
- **Resign confirmation (HUD):** "Resign this game?" with Yes / No.
- **Settings:** sections *Language* (Segmented, English / Tiếng Việt), *Sound* (toggle "Mute all sound", music and
  effects sliders styled gold, effects sample kept), *Motion* (toggle "Reduce motion"), *About* (Stockfish credit,
  licence, source). "Done" closes.
- **Promotion:** four large tiles — piece glyph (♛ ♜ ♝ ♞) in the team colour + name; first focused; Cancel kept.
- **Game over** (dialog name "Game over"): emblem with a one-shot gold ray burst; title **Victory** / **Defeat** when
  this device has a seat (vs computer, online), **Draw**, or "<Team> wins" in two-player games; the existing reason
  line; move count; buttons **New game** (online: **Main menu**) and **View board**. No confetti.

### New behaviour

- `reduceMotion: boolean` in settings (default `false`, sanitized). One `prefersReducedMotion()` = OS media query OR
  setting; `scene/tween.ts` `reducedMotion()` and the UI's Motion config (`MotionConfig reducedMotion`) both use it.
  Effect: no lobby orbit, no fight camera focus/close-ups, no UI transforms; opacity fades only.
- **Resign vs computer:** a `resign()` action on `useComputer` (`engine/computer.ts`) that stops the clocks and the
  search and calls the store's existing `finish({ reason: 'resign', winner: <computer's colour> })`; the game-over
  dialog follows from `result`. The `finish` doc comment is widened to cover it. Two-player games keep Restart only.
- **Flip board:** `update({ side })`; `CameraRig` already handles the side change. Two-player games only, disabled
  during a fight.
- **Fullscreen:** `document.documentElement.requestFullscreen()` / `document.exitFullscreen()`, state from
  `fullscreenchange`; hidden when `document.fullscreenEnabled` is false.
- New i18n strings in both `en` and `vi`.

### Motion inventory

| Where | Effect |
|---|---|
| Lobby | hero stagger (fade + 16 px rise), card hover lift, cards ↔ setup panel cross-fade, scroll reveal, CTA press scale .97 |
| Scene | slow lobby orbit (menu only) |
| HUD | active clock glow, low-time pulse, Check toast, latest-move pill |
| Dialogs | fade + scale open, fade close; game-over ray burst |
| Existing 3D | piece walks, fights, camera — unchanged, under the same reduced-motion rule |

Transforms and opacity only; no layout-thrashing properties animated.

### Responsive

Checked with Playwright screenshots at 320, 375, 390, 430, 768, 1024, 1280, 1440, 1920 px wide plus a landscape
phone (844×390): no horizontal overflow, no clipped text or buttons, every target ≥ 44 px, dialogs fit in `100dvh`
and scroll inside when needed, board never overflows the viewport.

### Accessibility

Gold `focus-visible` ring (2 px, 2 px offset) on every interactive element; tooltips on hover and focus backed by
`aria-label`; AA contrast for text; keyboard reachable lobby, HUD and dialogs; existing live regions kept; on/off toggles
are buttons with `aria-pressed` drawn as switches (e2e reads `aria-pressed` on "Mute all sound"); Segmented groups keep `role="group"` + `aria-pressed`.

### Performance

- Motion via `LazyMotion` + `domAnimation` (async feature load); no Motion in the canvas.
- Fonts self-hosted by `next/font`, two families, two subsets, `display: swap` with size-adjusted fallbacks (no
  layout shift).
- One WebGL canvas; the orbit runs in `CameraRig`'s existing frame loop.
- Clock tick isolated; zustand selectors kept narrow.
- No-WebGL fallback restyled; lobby, settings and the HUD still work without WebGL.
- `npm run size` must stay within `bundle-budget.json`.
- CSP (`src/csp.ts`) unchanged: fonts and Motion are same-origin.

## Files

- Add: `src/ui/kit.tsx` (Button, IconButton, Segmented, Switch, Card/Panel), `src/ui/icons.tsx` (inline SVG set),
  `src/ui/Lobby*` pieces as needed by `MainMenu.tsx`, `src/game/material.ts` + test, `src/ui/useFullscreen.ts`.
- Change: `app/globals.css`, `app/layout.tsx`, `ui/Game.tsx`, `ui/MainMenu.tsx`, `ui/Profile.tsx`, `ui/Hud.tsx`,
  `ui/Modal.tsx`, `ui/PauseMenu.tsx`, `ui/Settings.tsx`, `ui/PromotionChooser.tsx`, `ui/GameOverModal.tsx`,
  `ui/Cinematic.tsx`, `ui/i18n.ts`, `state/settings.ts` (+ test), `engine/computer.ts` (+ test) for resign, `state/store.ts` (comment only), `scene/theme.ts`, `scene/Scene.tsx`, `scene/CameraRig.tsx`, `scene/tween.ts`, `package.json` (+ `motion`).
- e2e: `local.spec.ts` clicks "Two players" before Start; `online.spec.ts` resigns from the HUD's Resign button;
  new test — resign against the computer. Player names render once in the DOM (the HUD rearranges with one CSS
  grid), because `getByText` also matches hidden copies.

## Testing and acceptance

- Unit (vitest): material/captured derivation; `sanitize` with `reduceMotion`; `useComputer.resign()` ends the game with
  the right winner and stops the clocks; existing suites green.
- e2e (Playwright, Node 22, free ports): existing specs green; new resign-vs-computer test.
- `npm run lint`, `npm run typecheck`, `npm test`, `npm run build`, `npm run size`, `npm run e2e`.
- Manual/visual: screenshots at every breakpoint above, lobby and in-game, plus each dialog on mobile; no console
  errors.

## Out of scope

Puzzles, practice, tutorials; board or piece style pickers; redo; rematch online; new 3D assets; recolouring the
armies; a separate marketing route.
