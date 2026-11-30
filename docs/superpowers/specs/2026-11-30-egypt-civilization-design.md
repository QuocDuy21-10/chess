# Egypt (New Kingdom) civilization: design

Date: 2026-11-30
Status: approved in chat, section by section, on 2026-11-30
Sub-project 3 of `docs/superpowers/specs/2026-11-30-civilizations-framework-design.md`
Research: `docs/research/2026-11-30-civilizations-research.md` (§5 Egypt, §6.1 the pilot pawn, §7 music licensing)

## Goal

Add the first realistic civilization, New Kingdom Egypt: six rigged pieces (the rook is a walking sphinx), its half
of the courtyard and its music. Also fix the framework gaps that only show once a second civilization exists.

## Decisions made in chat

1. **Two pull requests.** PR 1 fixes the framework and ships on its own (players see no change). PR 2 adds Egypt and
   the end-to-end tests that need two civilizations. Egypt's assets cannot land earlier: the registry test requires
   every `.glb` on disk to be listed in `CIVS`, which follows `CIV_IDS`, and the framework spec chose to have no
   "available" flag.
2. **Four-legged animals are built by Blender script**, like the pilot: our own mesh, bones and keyframed clips, flat
   palette colours. MPFB 2 is used for the human bodies only.
3. **The knight is a chariot with one horse and one archer** who drives with the reins tied round his waist, as on
   Ramesses II's temple reliefs.
4. **Music: an existing CC0 track**, "Desert Mystic" (PolygonDan, OpenGameArt), with "Desert Loop" as the fallback.
5. **The courtyard half is the Karnak hypostyle hall plus a far view** (the Nile, palms, pyramids).
6. **"Heroic realistic" heights**, taller than the medieval set: pawn 1.25, knight 1.3, rook 1.3, bishop 1.45,
   queen 1.55, king 1.7 squares.
7. **The queen wears the vulture crown** with two tall plumes and a sun disc, not Nefertiti's flat-topped cap (a
   generic queen, not a real person).
8. **The sphinx sits upright on guard** (on its haunches, forelegs straight, head high) when idle, so it is 1.3
   squares tall without spilling over its neighbours. A lying sphinx 1.3 tall would be about 2.6 squares deep.
9. **A pause after the sphinx:** the owner reviews it, rendered and in the game, before the chariot is built.

## Non-goals

- Đại Việt and China (sub-project 4).
- A sky, fog or lighting per civilization: the Egyptian half shares today's `PALETTE`.
- A far view for the medieval half.
- The sphinx cracking into stone when it dies (needs extra bones and fragments).
- Glow, bloom or new shaders for the bishop's and queen's light: their effects are meshes animated in the clip.
- Automated screenshot comparison of the courtyard (WebGL output differs per machine).
- Recording civilizations in game history or the database.

## PR 1: framework fixes

### 1.1 `ModelBoundary` forgets a failure when the model changes

Today a piece whose file failed keeps its fallback after its army changes civilization, because `ModelBoundary`
(`scene/pieces/GlbPiece.tsx`) never leaves its failed state. A `key` would reset it but remount the subtree, losing
the `useDeferredValue` behaviour in `scene/Piece.tsx` that keeps the old set on the board while the new one loads.

- `ModelBoundary` takes `resetKey: string` (the model's URL). State becomes `{ failed: boolean; key: string }`.
- `static getDerivedStateFromProps({ resetKey }, state)` returns `{ failed: false, key: resetKey }` when `resetKey`
  differs from `state.key`, else `null`. No remount, so the deferred render still keeps the old set.
- `Piece.tsx` passes `resetKey={army.models[piece.type].url}`.
- Switching back to a file that failed shows the fallback again (drei's cache keeps the rejection): intended.
- Test: call `ModelBoundary.getDerivedStateFromProps` directly (the web app has no React render library; none is
  added).

### 1.2 The lobby previews the settings again after an online or computer game

Leaving an online game (`net/online.ts`) or the computer (`engine/computer.ts`) sets `mode: 'local'` but leaves
`armies` as that game's, until a setting changes and the `useSettings.subscribe` in `state/store.ts` runs.

- Move that subscriber's body into an exported `previewArmies()` in `state/store.ts` (same rule: local mode, no
  moves, no result; `nearAndFar(side, civ, otherCiv)`), still called by the settings subscriber.
- Both ways out (`quit` in `net/online.ts`, `stop` in `engine/computer.ts`) already end with
  `sync([]).then(() => newGame())`; they call `previewArmies()` right after that `newGame()`. A subscriber on `mode`
  would run too early: `mode` turns `'local'` while the old game's moves are still on the board.
- Tests (`engine/computer.test.ts`, `net/online.test.ts`): after stopping or leaving, once the new game has started,
  `armies` are the settings' preview.

### 1.3 The duel close-up follows the pieces' height

`CameraRig.focus(a, b)` looks at the midpoint of the two squares at board height and moves `CAMERA.focusAmount` of
the way there; a 1.7-square king's head can leave the frame.

- `focus(a, b, ms?, lift = 0)`: the look-at point and the glide target both rise by `lift`. `lift` goes last because
  the checkmate close-up in `state/store.ts` already passes `ms`.
- `SequencerDeps` gains `heightOf?: (piece: Piece) => number`, which `state/store.ts` supplies as
  `civ(armies[piece.color]).height[piece.type]`. `sequencer.ts` passes half the taller of the two pieces' heights as
  `lift`; the checkmate close-up passes half the mated king's height.
- The medieval framing changes slightly (it now looks at mid-height instead of the floor).
- Test: a case in `sequencer.test.ts` that `focus` receives the lift of the taller piece.
- In PR 2, a screenshot of the Egyptian king taking a piece, at desktop and phone width, confirms the head stays in
  frame. `CAMERA.focusAmount` changes only if it does not.

### 1.4 End-to-end wording

`e2e/local.spec.ts`: "every piece model listed in civs/index.ts loads".

### PR 1 checks

`npm test` (unit, lint, typecheck) and `npm run e2e`, with no test edited apart from 1.4.

## PR 2: Egypt

### 2.1 Building the pieces

- `apps/web/scripts/blender/egypt.py`: what the Egyptian builds share, taken from the pilot
  (`spike_egypt_pawn.py` on branch `spike/realistic-pawn`): the 64×64 flat-swatch palette, the MPFB 2 body, the
  team-colour material, the export of the five clips `idle / walk / attack / hit / die` (`attack` hits at 0.6).
- `build_egypt_<piece>.py` per piece, run in the background like the KayKit builds, then `npm run models` into
  `apps/web/public/models/egypt/<piece>-1.glb`.
- **Team colour as its own primitive.** The team-coloured faces get a second material slot sharing the palette image,
  so glTF exports them as their own primitive: two draw calls per piece. The test "one whole garment of it" in
  `civs/civs.test.ts` stays as it is. (The pilot, one primitive with magenta on the shield and belt only, fails it.)
- **Four-legged animals**: a skin-modifier or joined-block mesh, hand-placed bones, keyframed four-beat walk.

### 2.2 The six pieces

Heights in squares; every piece is "heroic realistic": shoulders, weapons and headgear a little larger than life.

| Piece | Height | Figure | Team colour | Attack / hit / die |
|---|---|---|---|---|
| Pawn | 1.25 | The pilot's spearman (Mesehti tomb models): bare chest, white kilt, round-topped hide shield, bronze spear. Fix the pilot's loose grip and the kilt passing through the legs when walking | shield face, belt and apron | spear thrust / back behind the shield / falls sideways |
| Bishop | 1.45 | Priest: shaved head, white linen, leopard skin, censer | sash across the shoulder | raises the censer, a gold sun disc grows and fades / staggers / kneels and slumps |
| Queen | 1.55 | Pleated linen dress, broad *wesekh* collar, vulture crown with two plumes and a sun disc, sistrum | long shawl | shakes the sistrum, a ring of light spreads / steps back / sinks to her knees |
| King | 1.7 | *Khepresh* (blue war crown) with uraeus, false beard, *shendyt* kilt, wesekh, khopesh in hand, crook at the belt | royal apron and belt | swings the khopesh / steps back / falls face down |
| Rook | 1.3 | Walking sphinx: lion body, human head in a *nemes* headcloth, beard painted lapis blue, uraeus. Idle: sits upright on guard | the nemes stripes, alternating gold and team colour | rises and walks like a lion; roars and strikes with a forepaw / recoils, bows its head / slumps flat, head to the ground |
| Knight | 1.3 | Light two-wheeled chariot, one horse side-on, one archer with a composite bow and the reins round his waist, quiver on the chariot's side | horse's back cloth, chariot's sides | archer shoots / horse rears / horse sinks, chariot tilts |

- The sun disc and the ring of light are meshes in the file, scaled from zero by a bone in the `attack` clip.
- The sphinx is a sphinx throughout: no tower or statue cracking open and changing (research §1).
- No blood, as today.

**Order:** pawn, bishop, queen, king, rook, then **stop for the owner's review of the sphinx**, then the knight.

### 2.3 Courtyard half (`scene/EgyptHalf.tsx`)

Follows the `Half` contract in `scene/halves.ts` and `MedievalHalf`'s structure:

- Sandstone floor from `flagstones()`, recoloured.
- Sandstone wall, `wallHeight + merlonHeight` tall without merlons, so the seam's pillar covers the join. A painted
  frieze band (lapis, red ochre, gold) of abstract glyph-like marks drawn on a `CanvasTexture`, not readable
  hieroglyphs.
- Papyrus columns (shaft, closed-bud capital, painted bands) along the inside of the wall; two obelisks either side
  of the centre line; two braziers (the existing `Brazier`); in place of the medieval banner, a flagstaff with a
  pennant in the army's team colour, as at a temple pylon.
- Ring placements use `ring()` and the existing half-open ownership rule, so a placement on the seam belongs to one
  half only. Repeated parts (columns, wall segments) are one `InstancedMesh` each.
- **Far view.** The `Half` contract gains one clause: a half may also draw beyond the wall, within its own z > 0
  side, on or above the shared earth. Egypt draws a strip of the Nile parallel to the x axis (around z 25–35), a row
  of palm silhouettes and two pyramids fading into the fog. The medieval half has no far view, so across from Egypt
  there is earth and fog only: accepted.
- Light and fog are the shared `PALETTE`.
- New placement helpers get tests in `scene/courtyardLayout.test.ts`, as the medieval ones have.

### 2.4 Music

- Ask the owner before downloading "Desert Mystic"; check its page still says CC0, and note the date.
- Re-encode with the command already in `public/audio/CREDITS.md` (128 kbps stereo) to `/audio/music-egypt.mp3`.
- **The owner listens and approves the track and its loop point before it is committed.** If not, "Desert Loop".
- `public/audio/CREDITS.md` gains its line; `public/models/CREDITS.md` gains the Egyptian models (MPFB 2 bodies, CC0
  output; everything else made by our scripts).

### 2.5 Registry

- `packages/shared/src/civs.ts`: `CIV_IDS = ['medieval', 'egypt']`.
- `civs/index.ts`: `CIVS.egypt` with name `{ en: 'New Kingdom Egypt', vi: 'Ai Cập Tân Vương quốc' }`, the six models
  under `/models/egypt/`, the heights of 2.2 and `/audio/music-egypt.mp3`.
- `scene/halves.ts`: `HALVES.egypt = EgyptHalf`.
- With two ids the pickers appear and an invite link opens the online panel with a Join button, as the framework
  already does.

### 2.6 Tests

- **`civs/civs.test.ts`** (existing tests cover the new set unchanged: names, clips, versioned paths, sizes of 600 KB
  per model and 3.5 MB per civilization, team colour). One new test: **every model's footprint at its height is at
  most 1.15 squares wide and 1.6 deep**, read from the file's bounds. The medieval set passes today (queen 1.10 wide,
  knight 1.55 deep, measured on 2026-11-30).
- **End-to-end, new `e2e/civs.spec.ts`:**
  1. *Pickers and seam:* two players, Egypt against Medieval, Start: all twelve models load, no page error. The test
     attaches screenshots of the lobby for medieval/medieval, egypt/medieval and egypt/egypt to its report, **reviewed
     by eye in the pull request**.
  2. *Music:* an init script records every `HTMLMediaElement.play()` with its `src` and `currentTime`. Two players
     with different armies: both tracks play, and after a few moves neither has been played again from 0. Against the
     computer: only the player's track is downloaded. The crossfade levels stay with the existing unit tests.
  3. *Invite link* (real server, two browsers): the host creates a room as Egypt; the guest opens the link, sees the
     picker and Join, picks Medieval, joins. Each side loads both armies' models and only its own track.
- **Real iPhone** (the owner; no device here): dev server on the LAN, Safari. Both tracks start after tapping Start;
  the crossfade on each turn; mute, volume and pause; lock the phone and come back; an online game plays one track.
  Results go in PR 2's description. If iOS refuses the second track, the framework keeps the playing one and logs once;
  that is recorded as a known limit, not a blocker.
- **Close-up:** the screenshot check of 1.3.
- `npm test`, `npm run size -w @chess/web`, `npm run e2e`.

### 2.7 Rollout

The server validates `civ` against `CIV_IDS`, so a page sending `'egypt'` to an older server gets `bad-request`.
**Deploy the server before or with the web app**, in the same release. PR 1 deploys on its own.

## Errors

| Failure | Behaviour |
|---|---|
| An Egyptian model fails to load | the built-in model for that piece; changing civilization clears it (1.1) |
| The Egyptian track fails or iOS refuses it | that civilization is silent; the other track and the sound effects carry on |
| A page with `'egypt'` meets an older server | `bad-request`; avoided by the deploy order (2.7) |

## Risks

- **Four-legged rigs by script** are untried: hence the review after the sphinx. If it does not read well, the owner
  decides before the chariot.
- **Style mismatch** between the chibi medieval set and the taller realistic one, accepted in the framework spec; the
  height difference (pawn 0.9 against 1.25) makes it more visible.
- **iOS audio** with two tracks is checked only by hand.
- **Draw calls:** two per Egyptian piece (the pilot had one), against 9–11 per medieval piece, so an Egyptian army
  costs fewer than a medieval one.
- **The far view** shows on the Egyptian side only.
