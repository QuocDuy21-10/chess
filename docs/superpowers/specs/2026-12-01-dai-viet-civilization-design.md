# Đại Việt (Trần dynasty) civilization: design

Date: 2026-12-01
Status: approved in chat, section by section, on 2026-12-01
Sub-project 4a of `docs/superpowers/specs/2026-11-30-civilizations-framework-design.md` (China is 4b, its own spec)
Research: `docs/research/2026-11-30-civilizations-research.md` (§3 Đại Việt, §6 models, §7 music licensing)
Follows: `docs/superpowers/specs/2026-11-30-egypt-civilization-design.md`, whose pipeline this reuses

## Goal

Add the second realistic civilization, Đại Việt under the Trần (1225–1400): six rigged pieces (the rook is a war
elephant), its half of the courtyard and its music. Building it turns the Egyptian Blender module into one that every
realistic civilization shares.

## Decisions made in chat

1. **Music: "Trống cơm", arranged and synthesised by our own script.** The research picked *Thịnh vượng Việt Nam
   sáng ngời* (Bùi Trường Linh, 2023), which is under copyright and has no licence. Discussed and settled:
   - Being non-commercial or for study does not allow it on a public site: Vietnam's IP law exceptions (Article 25)
     cover a personal copy for study, quotation and classroom teaching, not playing the song in a loop to anyone who
     opens chess.duydq.cloud.
   - Re-arranging or re-synthesising the same melody, or a "sound-alike" whose melody can be recognised, still copies
     the protected work. Only an original melody that borrows the style (pentatonic scale, war drums, plucked zither,
     bamboo flute) is free to use, and it is then no longer that song.
   - A first draft with an original melody was turned down by the owner (melody, instruments and rhythm all), who
     asked for **"Trống cơm"** instead, synthesised by `scripts/music/daiviet.py` from no one else's recording or
     arrangement.
   - **Its authorship is not settled.** Most sources give "Trống cơm" as a folk song of northern Vietnam (dân ca Bắc
     Bộ, often called quan họ). The 1973 Saigon sheet its melody is transcribed from (Sơn Châu press, permit
     2165-PTUDV/KBCNT/KSALP of 18-6-1973, found on truongca.com) reads "Nhạc và lời: Y-VÂN"; Thúy Nga's wiki notes the
     same pre-1975 cover credit. Y Vân died in 1992, so if the melody is his it is protected until the end of 2042. The
     owner chose on 2026-12-01 to use it knowing this. If Y Vân's heirs object, the mp3 and its credit line are
     replaced, with no code change.
   - Whichever it is, the credit names the folk origin and the 1973 credit to Y Vân, and the melody is kept as the
     sheet gives it (Vietnam's IP law, Article 23, asks users of folk works to cite their origin and keep them
     undistorted).
   - If the owner later gets a licence for *Thịnh vượng Việt Nam sáng ngời*, likewise only the mp3 and its credit
     change. For a demo on their own machine the owner may overwrite the file locally and must not commit it.
2. **Approach A: one shared Blender module.** `scripts/blender/egypt.py` becomes `scripts/blender/heroic.py`, shared
   by the Egyptian and Đại Việt builds (and China's later). The horse moves into it from the Egyptian knight's build.
   Rejected: importing `egypt.py` as it is (a misleading name, Vietnamese colours in an "egypt" file, the horse
   copied) and Mixamo clips (manual downloads, unverified terms, no animals).
3. **One pull request.** The framework has not changed since Egypt. The models cannot land before `daiviet` joins
   `CIV_IDS`, because the registry test requires every `.glb` on disk to be listed in `CIVS`.
4. **The rook is a war elephant with one rider**, a soldier in the howdah with a spear. The mahout on the neck is left
   out: one human per piece, like the Egyptian chariot.
5. **No "Sát Thát" tattoo** and no dragon or bronze-drum patterns on garments: a tattoo cannot be seen at board
   distance and its words are sensitive, and the palette holds flat colours only (gold trim stands in for patterns).
6. **The elephant is built second and the owner reviews it** (rendered and in the game) before the other pieces.
7. **The courtyard half draws only what rises above the wall**: in the Egyptian half the ground beyond the wall
   never shows (the Nile is hidden), so the river, the Bạch Đằng stakes, bamboo and lotus ponds are left out.
8. **The spec is in English** like the other specs; the chat was in Vietnamese.

## Non-goals

- China (sub-project 4b).
- *Thịnh vượng Việt Nam sáng ngời*; any recording or arrangement made by someone else.
- Tattoos, dragon or bronze-drum patterns on the pieces; a mahout on the elephant.
- The river, the Bạch Đằng stakes, bamboo or lotus ponds in the far view.
- A sky, fog or lighting per civilization: the Đại Việt half shares today's `PALETTE` light and fog.
- The iPhone check left open by Egypt (two tracks, crossfade, lock and unlock): done separately.
- Recording civilizations in game history or the database.

## 1. Shared Blender module (`scripts/blender/heroic.py`)

- `git mv scripts/blender/egypt.py scripts/blender/heroic.py`, and `test_egypt.py` to `test_heroic.py`. Every
  caller changes with it: the six `build_egypt_*.py` (`import heroic as E`, `from heroic import ...`), the test's
  import and `unittest.main(argv=["test_heroic"])`, `package.json` (`egypt:test` becomes `heroic:test`), the comment
  above `CLIPS` in `src/civs/index.ts`, and the module's name in `public/models/CREDITS.md`. CI does not run the
  Blender tests (`.github/workflows/ci.yml`), so no workflow changes. The committed Egyptian `.glb` files are not
  rebuilt.
- **Palette.** The Đại Việt swatches are appended to `SWATCHES` after Egypt's thirteen, so Egypt's indices do not
  move: lacquer red (sơn son), black lacquer, brown robe (nâu sồng), celadon, elephant grey, ivory, rattan, and an
  imperial yellow. The 64×64 texture holds 64 swatches.
- **Skin and features.** Đại Việt figures are mostly Asian MPFB humans with their own lighter skin swatch (`TAN`),
  appended last; the Egyptian figures keep theirs. Chosen by the owner on 2026-12-01 from two renders, when the
  elephant was reviewed.
- **The horse.** `HORSE` (the spec dict), `ANKLE` and the horse's posing helpers `horse()`, `hoof()` and `stand()`
  move from `build_egypt_knight.py` into `heroic.py`; the Egyptian knight imports them. The chariot's own parts and
  poses stay in its build. Check: after the move,
  `npm run egypt knight` prints the same triangle and bone counts as before; its output is not committed.
- **The elephant's trunk.** `make_quadruped(spec)` reads an optional `spec["snout"]` (the trunk's length and radii)
  and, when present, adds three bones `Snout1`, `Snout2`, `Snout3`, chained from `Head`, with mesh skinned to them.
  They are called `Snout` because `TRUNK` already names the body's spine chain. Without the key nothing changes, so
  the sphinx and the horse build as before.
- `package.json` gains `"daiviet"`, a copy of the `"egypt"` script that runs `build_daiviet_$0.py` into
  `assets-src/daiviet/`.

## 2. The six pieces

`build_daiviet_<piece>.py` per piece, run in the background like the Egyptian builds, then `npm run models` into
`apps/web/public/models/daiviet/<piece>-1.glb`. Each piece is one skinned mesh with two materials sharing the palette
image (slot 1 is the team colour, its own primitive), and the five clips `idle / walk / attack / hit / die` with
`attack` striking at 0.6, all as in Egypt.

Heights in squares, "heroic realistic" like Egypt: pawn 1.25, knight 1.3, rook 1.3, bishop 1.45, queen 1.55,
king 1.7.

| Piece | Figure | Team colour | Attack / hit / die |
|---|---|---|---|
| Pawn | Trần foot soldier: head wrap, short fitted tunic, rolled trousers, barefoot, long spear, round rattan shield | shield face and belt | spear thrust / back behind the shield / falls sideways |
| Rook | War elephant: grey skin, large ears, ivory tusks, a three-bone trunk, a howdah of red-lacquered wood, one soldier in the howdah with a spear. Faces forward, so its length runs along the square's depth | the cloth over the elephant's back | the trunk lashes down as the forelegs lift / steps back, shakes its head / kneels on its forelegs, then sinks; the rider slumps |
| Knight | Trần cavalryman on a small horse (the shared `HORSE`): bronze helmet, scale armour in flat colour, a glaive (phác đao) | saddle cloth and the rider's belt | lowers the glaive as the horse lunges / the horse rears / the horse sinks, the rider slumps |
| Bishop | Trúc Lâm Zen master: shaved head, brown robe, prayer beads, a ringed monk's staff | the kasaya over one shoulder | raises the staff, a lotus of light grows and fades / staggers, leaning on the staff / sits and slumps |
| Queen | Cross-collared robe (giao lĩnh), long skirt, sash, hair in a bun with a phoenix pin, a fan | the outer robe | sweeps the fan, a stroke of light spreads / raises a hand to shield herself / sinks to her knees |
| King | Helmet, imperial yellow robe with gold trim, breastplate, sword | the cloak | raises the sword, cuts down / steps back, robe flying / falls face down |

- The lotus and the stroke of light are meshes in the file, scaled from zero by the `Effect` bone in `attack`, like
  Egypt's sun disc.
- Generic figures, not portraits: a Trần king, a Trần queen, not named historical people (research §2.4).
- No blood, as today.
- **Order:** pawn, rook (elephant), then **stop for the owner's review of the elephant**, then bishop, queen, king,
  knight. If the elephant does not read well, the owner decides how to go on before the rest are built.

## 3. Courtyard half (`scene/DaiVietHalf.tsx`)

A Trần palace courtyard. Follows the `Half` contract in `scene/halves.ts` and `EgyptHalf`'s structure, built from
`Flagstones`, `RingBoxes` and `RingColumns` (`scene/halfParts.tsx`) with `ring()` and `ownHalf()`:

- **Floor:** `Flagstones` in fired-brick red-brown (the colour of Lý–Trần lotus tiles; no pattern).
- **Wall:** brick, `wallHeight + merlonHeight` tall without merlons, so the seam's pillar covers the join (as Egypt).
  On top, a **tiled roof**: a ring of dark boxes wider than the wall (the eaves) and a ring of narrow boxes (the
  ridge).
- **A gallery of red-lacquered columns** along the inside of the wall, in place of Egypt's papyrus columns: red
  shafts on grey stone bases, and a continuous ring of tiled roof on top of them, so the camera sees a roofed
  walkway.
- **Two bronze drums on plinths** either side of the centre line like Egypt's obelisks, but in front of the gallery
  (z = R − 3.6), since the gallery's roof would hide them at Egypt's spot. Their top face is a `CanvasTexture`: a many-pointed
  star in the centre, concentric rings, and a ring of stylised birds flying anticlockwise, after the Đông Sơn drums
  but not a copy of any one drum. The camera looks down, so the top face is what shows.
- **The four `Brazier`s stay** on the top step's corners: the board's light comes from them, and a fire bowl on a
  stand belongs to no one culture.
- **A flagstaff** with a rectangular, swallow-tailed flag in the army's team colour, in place of Egypt's pennant.
- **Far view:** limestone karst peaks like Tràng An (cones of few sides, of different heights, coloured halfway into
  the haze and drawn with `fog={false}`, like the pyramids) and the **Phổ Minh tower** (tiers of boxes narrowing
  upward, a lotus-bud top), on the half's own z > 0 side.
- **Colours** added to `PALETTE` in `scene/theme.ts`: brick, lacquer red, roof tile, bronze, far limestone.
- A new seeded placement helper in `scene/courtyardLayout.ts` places the peaks and the tower beyond the wall, with
  tests in `scene/courtyardLayout.test.ts` (on the +z side, beyond the wall, not overlapping each other). Repeated
  parts (columns, wall segments, roof rings) are one `InstancedMesh` each.

## 4. Music (`scripts/music/daiviet.py`)

- **A Python script** using only `numpy` and the standard `wave` module. It writes
  `assets-src/music/daiviet.wav` (44.1 kHz stereo; `assets-src/` is gitignored), and ffmpeg encodes it to
  `public/audio/music-daiviet.mp3` with the command already in `public/audio/CREDITS.md` (128 kbps stereo).
  `package.json` gains `"music:daiviet"`, running both steps, and `"music:test"`. A fixed seed makes every run produce
  the same wav. The mp3 is committed; CI does not run the script, as with the Blender builds.
- **The melody** is "Trống cơm" as the 1973 sheet gives it (decision 1): G major, "nhanh hoạt", 28 bars of 4/4 whose
  pickup ends bar 28, so the loop runs straight back into bar 1. Its notes are G A B C D E (C only as a passing
  note). The script holds it as note lists, bar by bar, with the sheet's two grace notes as slides into the note.
- **Four synthesised instruments:**
  - **đàn tranh** (zither): a steel string plucked near its end, many harmonics dying high ones first, the scratch of
    the pick; a press-and-release bend (nhấn) on three long notes;
  - **đàn bầu** (monochord): a nearly pure harmonic tone that glides from note to note, with a slow, wide vibrato;
  - **trống cơm** (rice drum): a short pitched thud, high ("tang") and low ("tình");
  - **mõ** (wood block): a short knock.
- **The arrangement:** 120 BPM, the tune played twice, 112 seconds in all. First the đàn tranh leads over a light drum
  (beats 1 and 3) and its own low accompaniment (root, fifth, octave, fifth in each bar); then the đàn bầu leads an
  octave up, the zither following softly at pitch, over the full drum pattern and the wood block on beats 2 and 4.
  Each note is nudged a few milliseconds and played a little louder or softer, so it is not machine-even. A small
  room (a cloud of short reflections) replaces the first draft's slapback echoes.
- **A seamless loop:** whatever rings past the last bar is added onto the start of the buffer, so the join has no
  gap. The short silence mp3 encoding adds at the edges is in every track today and stays.
- **Loudness:** measure `music.mp3`'s integrated loudness with ffmpeg's `ebur128` filter and bring the new track to
  it, within ±1 LU, so a crossfade between the two does not jump (Egypt needed −8.9 dB for the same reason). The
  script exits with an error if it misses.
- **Approved:** the owner listened to the track this script generates (the run of 2026-12-01: 112.0 s, −18.3 LUFS
  against −17.8) and approved it. If a later run prints other figures (another numpy or ffmpeg), the owner listens
  again before it is committed.
- `public/audio/CREDITS.md` gains a line and a paragraph: "Trống cơm", a song of northern Vietnam usually given as a
  folk song, whose 1973 sheet credits Y Vân with music and lyrics; arranged and synthesised by
  `scripts/music/daiviet.py`, using no one else's recording or arrangement; the owner's decision of 2026-12-01; not
  music of the Trần era.
- `/audio/*` is cached for 7 days (`scripts/caddy-headers.ts`), so replacing the file later reaches returning
  players within a week.

## 5. Registry

- `packages/shared/src/civs.ts`: `CIV_IDS = ['medieval', 'egypt', 'daiviet']`.
- `src/civs/index.ts`: `CIVS.daiviet` with name `{ en: 'Đại Việt (Trần)', vi: 'Đại Việt nhà Trần' }`, the six models
  under `/models/daiviet/`, the heights of section 2 and `/audio/music-daiviet.mp3`.
- `scene/halves.ts`: `HALVES.daiviet = DaiVietHalf`.
- The lobby pickers list three civilizations; the computer takes one of the two the player did not pick
  (`pickOpponent`, unchanged).

## 6. Tests

- **`src/civs/civs.test.ts`:** the existing tests cover the new set unchanged (name, six models and heights, music,
  clips, versioned paths, 600 KB per model and 3.5 MB per civilization, the 1.15 × 1.6 footprint, the team colour as
  one whole garment). No new test here.
- **`scripts/blender/test_heroic.py`:** a spec with `snout` gets `Snout1–3` chained from `Head`; a spec without it
  gets none.
- **`scripts/music/test_daiviet.py`** (`npm run music:test`): a phrase reads as notes, rests, slides and bends;
  every bar of the tune has four beats and a root (catches a mistyped length); every note is in the scale the sheet
  uses (catches a mistyped pitch); the loop lasts 80–120 seconds; a sound ringing past the end comes back at the
  start.
- **`scene/courtyardLayout.test.ts`:** the far-view helper of section 3.
- **`e2e/civs.spec.ts`:**
  - the lobby screenshots gain daiviet/medieval, daiviet/egypt and daiviet/daiviet, at desktop and **phone width**,
    to see that three names fit the picker; reviewed by eye in the pull request;
  - a game of Đại Việt against Egypt: all twelve models load, no page error;
  - the computer test's comment changes (the computer now fields Medieval or Đại Việt; still twelve models). The
    music tests stay with Egypt: they test the framework, not a civilization.
- **Close-up:** screenshots of the elephant and the king taking a piece, at desktop and phone width, confirm that the
  king's head and the elephant's rider stay in frame.
- **Horse move:** the check in section 1.
- `npm test`, `npm run size -w @chess/web`, `npm run e2e`.

## 7. Rollout

The server validates `civ` against `CIV_IDS`, so a page sending `'daiviet'` to an older server gets `bad-request`.
The server and the web app deploy together, as the main run does today.

## Errors

| Failure | Behaviour |
|---|---|
| A Đại Việt model fails to load | the built-in model for that piece; changing civilization clears it |
| The Đại Việt track fails to load | that civilization is silent; the other track and the sound effects carry on |
| A page with `'daiviet'` meets an older server | `bad-request`; avoided by deploying both together |
| Y Vân's heirs object to "Trống cơm" | replace `music-daiviet.mp3` and its credit line; no code changes |

## Risks

- **The elephant** is the first animal with a trunk and the bulkiest body to fit in a square: hence the review after
  it.
- **Authorship of "Trống cơm"**: the 1973 sheet credits Y Vân (decision 1). Accepted by the owner; the remedy is
  replacing one file and its credit line.
- **Transcription**: a few low notes on ledger lines were read from a scan; the owner listened to the result.
- **Style mismatch** between the chibi medieval set and the realistic ones, accepted in the framework spec.
- **Three names in the picker** at phone width: checked by the lobby screenshots.
- **Renaming `egypt.py`** touches every Egyptian build: checked by the rebuild of the Egyptian knight in section 1.
