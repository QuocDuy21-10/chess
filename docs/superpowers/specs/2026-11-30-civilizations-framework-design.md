# Civilizations framework: design

Date: 2026-11-30
Status: approved in chat, section by section, on 2026-11-30
Research: `docs/research/2026-11-30-civilizations-research.md` (eras, piece mappings, music, licensing, the pilot pawn)

## Goal

Before a game, each player picks a civilization. A civilization is a set of six piece models, a half of the courtyard
and a music track. Two different civilizations share one board: each army stands in front of its own half of the
courtyard, and each player hears their own music.

This spec is the **framework** only: the code that lets the game hold several civilizations. It ships with one
civilization, the current set, so players see no change until the second set lands.

## The whole feature, as four sub-projects

1. **Pilot pawn** (done, a spike on branch `spike/realistic-pawn`, not merged): one realistic Egyptian spearman. It
   came out at 200 KB and one draw call, at 60 fps on an M1; it reads well only when scaled up (research doc §6.1).
2. **This framework.**
3. **Egypt** (New Kingdom): six realistic pieces (the rook is a walking sphinx), its courtyard half, its music. Adds
   `'egypt'` to the civilization list and the end-to-end tests for two-civilization games.
4. **Đại Việt** (Trần dynasty) and **China** (Qin–Han), each its own spec.

## Decisions made in chat

1. Approach A: a civilization is **data** in a registry, not a separately loaded code bundle, and the choice belongs
   to a game (a room online), not to the account.
2. **Two players on one device** with different civilizations: the music follows the side to move, crossfading on
   each turn without restarting the tracks.
3. **Split courtyard:** each half of the courtyard shows the civilization of the army standing on that side.
4. **The current medieval set stays** as a fourth civilization, "Medieval Europe", and is the default. The style
   mismatch between it and the realistic sets is accepted.
5. **Team colours stay red and blue** for every civilization (the existing magenta recolour shader).
6. **Against the computer**, the computer takes a random civilization other than the player's.
7. **Online**, each player picks in the lobby; the server keeps the choice per seat and locks it when the seat is
   taken.

## Non-goals

- Any Egyptian, Vietnamese or Chinese asset, and the music licence for *Thịnh vượng Việt Nam sáng ngời*.
- A sky, fog or lighting per civilization: the courtyard halves share today's `PALETTE`.
- Recording the civilizations in game history or the database. Nothing persisted on the server changes.
- Changing a civilization during a game.
- Retuning the duel close-up for taller pieces (sub-project 3 checks it).

## 1. Registry and state

### Civilization ids (shared)

New `packages/shared/src/civs.ts`:

```ts
export const CIV_IDS = ['medieval'] as const; // only civilizations that have shipped
export type CivId = (typeof CIV_IDS)[number];
export const DEFAULT_CIV: CivId = 'medieval';
export const isCivId = (value: unknown): value is CivId => CIV_IDS.includes(value as CivId);
```

A civilization joins `CIV_IDS` in the same pull request as its assets, so there is no "available" flag: what is in
the list works. The server validates against this list.

### Registry (web)

New `apps/web/src/civs/` holds `CIVS: Record<CivId, Civ>`:

```ts
interface Civ {
  name: Record<Lang, string>;           // shown in the lobby
  models: Record<PieceSymbol, { url: string; clips: Clips }>;
  height: Record<PieceSymbol, number>;  // in squares; realistic sets stand taller (pilot: pawn 1.25)
  music: string;                         // a looping mp3
  Half: ComponentType<{ side: 1 | -1 }>; // its half of the courtyard (section 4)
}
```

`medieval` takes today's `MODELS` and `HEIGHT` from `scene/pieces/models.ts` (which moves into the registry), today's
`/audio/music.mp3`, and today's courtyard cut in half. Its files keep their paths. Later civilizations put their files
under `/models/<civ>/<piece>-<n>.glb` and `/audio/music-<civ>.mp3`; Caddy's `/models/*` rule already covers
subfolders.

A lookup helper `civ(id: string): Civ` returns `CIVS[DEFAULT_CIV]` for an unknown id, so a client older than the
server shows an unknown civilization as the medieval set instead of failing.

### Settings

`state/settings.ts` gains two persisted values:

- `civ: CivId`: the player's civilization, in every mode;
- `otherCiv: CivId`: the other army's civilization, used only for two players on one device.

`sanitize()` turns any value that is not in `CIV_IDS` into `DEFAULT_CIV`, as it does for the other settings.

### Game state

`state/store.ts` gains `armies: Record<Color, CivId>`. It is set when a game starts and stays for the whole game.
Pieces, courtyard halves and music read `armies`, never the settings, so an online opponent's choice shows correctly.
`newGame()` keeps `armies` (the pause menu's New game replays the same pairing). In the lobby, before any game,
`armies` follows the settings (`civ` on the side nearest the player, `otherCiv` on the other), so the orbiting lobby
scene previews the choice.

## 2. Choosing in the lobby

A new `ui/lobby/CivPicker.tsx` follows `SidePicker`: a `Segmented` row of civilization names. **It renders nothing
while `CIV_IDS` has one entry**, which is how the framework ships invisibly.

- **Two players:** the side picker as today ("Army nearest you"), then "Your army" (`civ`) and "Other army"
  (`otherCiv`). Start sets `armies[side] = civ` and `armies[other] = otherCiv`.
- **Against the computer:** "Your army". Start sets the computer's army to a random civilization other than the
  player's (the same one when only one exists): `pickOpponent(mine: CivId, ids: readonly CivId[], random = Math.random)`.
  Going back to the lobby and starting again draws again.
- **Online:** "Your army" above Create room. An invite link joins its room straight away today (`ui/Game.tsx`). When
  `CIV_IDS` has more than one entry, the link instead opens the online panel with the picker and a Join button, one
  extra click; with one entry it joins straight away as now.

Changing a picker mid-game changes only the next game.

## 3. Online and the server

### Protocol (`packages/shared/src/protocol.ts`)

- `Player` gains `civ: CivId`, so every `RoomState` names both seats' civilizations.
- `create(payload: { color; minutes; civ })` and `join(payload: { roomId; civ })`.

### Server (`apps/server/src/game.ts`, `rooms.ts`)

- The handlers check `civ` where they check `color` and `minutes`: a value that is present but not a valid id is a
  `bad-request`. **A missing `civ` means `DEFAULT_CIV`**, so tabs still running the previous JavaScript after a deploy
  keep working.
- The choice is stored on the seat, not the account: `rooms.create` and `rooms.join` take the civilization and put it
  on `room.seats[color]` (`SeatPlayer` gains `civ`).
- A player rejoining a seat they already hold keeps the civilization they took it with; the `civ` they send is
  ignored.
- `shown()` passes `civ` along with the name and rating; the user id stays private.
- No database change, no change to the game record, no change to rate limits.

### Web (`net/online.ts`)

`create` and `join` send `settings.civ`. Each state sets `armies` from `players.w.civ` and `players.b.civ`, through the
`civ()` fallback; an empty seat counts as `DEFAULT_CIV` (the board shows only once both seats are taken).

## 4. Scene

### Pieces (`scene/Piece.tsx`, `scene/pieces/GlbPiece.tsx`)

- A piece takes its model and height from `civ(armies[piece.color])`; a promoted pawn becomes its own civilization's
  piece.
- The recolour shader is unchanged; `ModelBoundary` still falls back to the built-in model when a file fails.
- Preloading: `Scene.tsx` preloads every listed model at module load today, so the pieces arrive during the opening
  camera descent. Instead it preloads the default civilization's models at module load and the models of the
  civilizations in `armies` whenever `armies` changes. While a new set loads, the old one stays on
  the board (the lobby picker must not blank the board).

### Split courtyard (`scene/Courtyard.tsx`)

The courtyard splits into a shared part and two halves.

- **Shared, always drawn:** the dais's two steps, the earth beyond the wall, the lights, fog and background colour.
- **Halves:** `civ(armies.w).Half` draws `side={1}`, `civ(armies.b).Half` draws `side={-1}`. A half is authored for
  the white side (z > 0, where `CameraRig` puts the white camera) and turned 180° about Y for black: a rotation, not a
  mirror, so normals and lettering stay right. Its contract: within the wall circle (`COURTYARD.wallRadius`), floor at
  `COURTYARD.floorY`, nothing raycast (`noRaycast`) and, as today, no shadows cast by the scenery.
- **The medieval half** is today's courtyard restricted to z > 0: its half of the flagstones, wall and merlons, two of
  the four towers, two of the four braziers, and its army's banner.
- **The seam** runs along the x axis, from the board's edge to the wall on the left and the right. **Only when the two
  civilizations differ**, the shared part draws a neutral paving strip along it and a pillar where the two walls meet
  on each side. Two halves of one civilization look like today's courtyard (the flagstones' pattern repeats instead of
  continuing, which the board hides).
- **No double drawing on the seam:** a half owns the ring placements (wall segments, merlons, towers) in a half-open
  angle range, so a segment lying on the seam belongs to exactly one half. Today's wall, merlon, tower and brazier
  layouts are symmetric under the 180° turn, so the two halves close the ring.

The orbiting lobby camera sees both halves.

## 5. Music (`audio/audio.ts`)

- The single `track` becomes one looping `<audio>` per civilization in play, each through its own `GainNode` into
  the existing music gain. Mute, volume, `duck` and `setPaused` keep acting on the shared music gain.
- `setMusic(urls: string[], focus: string)` creates the tracks it needs (one or two), stops and drops the rest, and
  plays them together. `focusMusic(url)` moves the level to that track over about 1.2 s; the other falls to zero but
  keeps playing, so returning to it does not restart it.
- Which track is heard:
  - **two players:** the side to move's civilization, crossfading on every turn;
  - **online and against the computer:** the player's own civilization only; the other track is never downloaded;
  - **lobby:** `settings.civ`;
  - one civilization on both sides: one track.
- Unchanged: nothing is fetched before the first gesture, while muted, or with the music volume at zero.
- iOS Safari may refuse `play()` for a track created outside a gesture, so tracks are created in the Start click's
  handler. If `play()` is still refused, the current track keeps playing and the refusal is logged once.

## 6. Errors

| Failure | Behaviour |
|---|---|
| A model fails to load | the built-in model for that piece (existing `ModelBoundary`) |
| A track fails to load or play | that civilization is silent; the other track and the sound effects carry on |
| An unknown civilization id in storage or from the server | `DEFAULT_CIV` |
| An invalid `civ` sent to the server | `bad-request`; a missing one means `DEFAULT_CIV` |

## 7. Testing

- **Web unit tests (Vitest):**
  - `sanitize` keeps valid `civ`/`otherCiv` and replaces anything else with `DEFAULT_CIV`;
  - `armies` per mode: from the two pickers on one device, from the server's state online, mine plus `pickOpponent`
    against the computer; `newGame()` keeps `armies`;
  - `pickOpponent` never returns the player's civilization when another exists, tested with a two-id list;
  - `civ()` falls back for an unknown id;
  - the music crossfade (`setMusic`, `focusMusic`), with the mocked `AudioContext` already used in `audio.test.ts`.
- **Registry test** (extends `scene/pieces/models.test.ts`): every civilization lists six models with the five clips,
  each under its versioned name (`/models/<piece>-<n>.glb` for medieval, `/models/<civ>/<piece>-<n>.glb` otherwise),
  every model on disk is listed, every civilization has its music file and six heights. The size budget becomes
  600 KB per model and 3.5 MB **per civilization** (a game loads two).
- **Server tests:** `civ` is stored per seat and shown in both players' states; a rejoin keeps the first choice; an
  unknown id is a `bad-request`; a missing one means `DEFAULT_CIV`.
- **`net/online.test.ts`:** `create` and `join` send `civ`; a state sets `armies`.
- **End-to-end:** the existing Playwright tests pass unchanged, which shows the framework is invisible with one
  civilization. The picker, split courtyard and crossfade get end-to-end tests in sub-project 3, when a second
  civilization exists.

## 8. Rollout

The framework merges with `CIV_IDS = ['medieval']`. Production shows no change: no picker, one track, today's
courtyard. The bundle-size budget still holds. Deploy the server before or with the web app; the missing-`civ` rule
covers tabs left open across the deploy.

## Risks

- **iOS audio:** two media elements on one `AudioContext` and `play()` outside a gesture are the least certain part;
  check on a real iPhone in sub-project 3.
- **Two track downloads** on one device (about 2 MB each) for two-player games only.
- **The duel close-up** is framed for today's piece heights; taller realistic sets may need it adjusted (sub-project 3).
- **The lobby preview** loads a new set (1.2–1.5 MB) each time the picker changes; the old set stays until it arrives.
