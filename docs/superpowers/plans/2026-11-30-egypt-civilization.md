# Egypt (New Kingdom) Civilization Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fix the framework gaps a second civilization exposes (PR 1), then add New Kingdom Egypt: six realistic rigged pieces, its courtyard half, its music and the two-civilization end-to-end tests (PR 2).

**Architecture:** A civilization is data in `apps/web/src/civs/index.ts` (`CIVS`), keyed by `CIV_IDS` in `packages/shared/src/civs.ts`; its courtyard half is a component in `apps/web/src/scene/halves.ts`. Pieces are built by Blender scripts into raw `.glb` files under the git-ignored `apps/web/assets-src/egypt/`, and only the last task optimizes them into `public/models/egypt/` and adds `'egypt'` to `CIV_IDS`, because the registry test requires every model on disk to be listed.

**Tech Stack:** Next.js + React Three Fiber + drei + three.js, zustand, Vitest, Playwright, Blender 5.3 with MPFB 2.0.18 (user extension), gltf-transform 4.5.1, ffmpeg.

**Spec:** `docs/superpowers/specs/2026-11-30-egypt-civilization-design.md` (read it first; it argues the decisions this plan executes). Background: `docs/superpowers/specs/2026-11-30-civilizations-framework-design.md`, `docs/research/2026-11-30-civilizations-research.md` §5–§7.

## Global Constraints

- Two pull requests. PR 1 = Tasks 1–4 (branch `egypt-civ`, which already carries the spec and this plan). PR 2 = Tasks 5–15 (branch `egypt-assets`, cut from `origin/main` after PR 1 merges).
- Heights in squares: pawn 1.25, knight 1.3, rook 1.3, bishop 1.45, queen 1.55, king 1.7.
- Model files: `/models/egypt/<piece>-1.glb` (`pawn`, `knight`, `bishop`, `rook`, `queen`, `king`). Music: `/audio/music-egypt.mp3`.
- Budgets: 600 KB per model, 3.5 MB per civilization; footprint at its height at most 1.15 squares wide and 1.6 deep.
- Every model has the clips `idle`, `walk`, `attack`, `hit`, `die`; `attack` strikes at 0.6 of its length.
- Team colour: the magenta swatch `#ff00ff`, on its own material slot so glTF exports it as its own primitive (the existing "one whole garment of it" test needs a primitive ≥ 90% magenta).
- No blood. The sphinx is a sphinx throughout: no tower or statue cracking open or changing shape. Figures are generic (a pharaoh, a queen), not real people. Frieze marks are abstract, not readable hieroglyphs.
- Owner gates: stop after the sphinx (Task 10) for review; ask before downloading the music; the owner listens and approves the track before it is committed; ask before pushing or opening a pull request.
- Deploy the server before or with the web app once `'egypt'` is in `CIV_IDS`.
- Commit messages end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Commands run from `apps/web` unless a step says otherwise. End-to-end needs Node 22 first on `PATH` and ports 3000/3001 free.
- Blender: `BLENDER=/Applications/Blender.app/Contents/MacOS/Blender`. MPFB builds load user extensions, so **no** `--factory-startup` for them.

---

# PR 1: framework fixes

### Task 1: `ModelBoundary` forgets a failure when the model changes

**Files:**
- Create: `apps/web/src/scene/pieces/ModelBoundary.ts`
- Create: `apps/web/src/scene/pieces/ModelBoundary.test.ts`
- Modify: `apps/web/src/scene/pieces/GlbPiece.tsx` (delete the `warned` variable and the `ModelBoundary` class, ~lines 107–123; drop `Component` and `ReactNode` from the react import)
- Modify: `apps/web/src/scene/Piece.tsx:10` (import) and `:104` (the boundary)

**Interfaces:**
- Produces: `class ModelBoundary` with props `{ resetKey: string; fallback: ReactNode; children: ReactNode }` and `static getDerivedStateFromProps(props, state: { failed: boolean; key: string })`.

The class moves to its own file because it is the one part of `GlbPiece.tsx` that can be unit tested without three.js, and it needs no JSX, so the file is `.ts`.

- [ ] **Step 1: Write the failing test**

`apps/web/src/scene/pieces/ModelBoundary.test.ts`:

```ts
import { expect, test } from 'vitest';
import { ModelBoundary } from './ModelBoundary';

const props = (resetKey: string) => ({ resetKey, fallback: null, children: null });

test('a failed model is forgotten when the piece changes model, and only then', () => {
  const failed = { failed: true, key: '/models/rook-4.glb' };
  expect(ModelBoundary.getDerivedStateFromProps(props('/models/rook-4.glb'), failed)).toBeNull();
  expect(ModelBoundary.getDerivedStateFromProps(props('/models/egypt/rook-1.glb'), failed)).toEqual({
    failed: false,
    key: '/models/egypt/rook-1.glb',
  });
});

test('a failure is caught as a failure', () => {
  expect(ModelBoundary.getDerivedStateFromError()).toEqual({ failed: true });
});
```

- [ ] **Step 2: Run it to see it fail**

Run: `npx vitest run src/scene/pieces/ModelBoundary.test.ts`
Expected: FAIL, cannot resolve `./ModelBoundary`.

- [ ] **Step 3: Write the class**

`apps/web/src/scene/pieces/ModelBoundary.ts`:

```ts
import { Component, type ReactNode } from 'react';

interface Props {
  resetKey: string; // the model's URL: a new one is a new chance to load
  fallback: ReactNode;
  children: ReactNode;
}

interface State {
  failed: boolean;
  key: string;
}

let warned = false;

/** Shows `fallback` (the built-in model) when a model fails to load, so the game stays playable. A new `resetKey`
 *  forgets the failure without remounting, so a deferred render still keeps the old set on the board meanwhile. */
export class ModelBoundary extends Component<Props, State> {
  state: State = { failed: false, key: this.props.resetKey };

  static getDerivedStateFromProps({ resetKey }: Props, state: State): State | null {
    return resetKey === state.key ? null : { failed: false, key: resetKey };
  }

  static getDerivedStateFromError(): Pick<State, 'failed'> {
    return { failed: true };
  }

  componentDidCatch(error: unknown) {
    if (!warned) console.warn('A piece model failed to load; using the built-in model instead.', error);
    warned = true;
  }

  render() {
    return this.state.failed ? this.props.fallback : this.props.children;
  }
}
```

In `GlbPiece.tsx`, delete `let warned = false;` and the whole `ModelBoundary` class, and change the first react import to:

```ts
import { useEffect, useImperativeHandle, useMemo, useRef } from 'react';
```

In `Piece.tsx`, replace `import { GlbPiece, ModelBoundary } from './pieces/GlbPiece';` with:

```ts
import { GlbPiece } from './pieces/GlbPiece';
import { ModelBoundary } from './pieces/ModelBoundary';
```

and the boundary's opening tag with:

```tsx
<ModelBoundary resetKey={army.models[piece.type].url} fallback={built}>
```

- [ ] **Step 4: Run the tests and the type check**

Run: `npx vitest run src/scene/pieces/ModelBoundary.test.ts && npx tsc --noEmit -p .`
Expected: 2 passed; no type errors.

- [ ] **Step 5: Commit**

```bash
git add src/scene/pieces/ModelBoundary.ts src/scene/pieces/ModelBoundary.test.ts src/scene/pieces/GlbPiece.tsx src/scene/Piece.tsx
git commit -m "fix(web): a piece retries its model after its army changes civilization

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

### Task 2: The lobby previews the settings again after an online or computer game

**Files:**
- Modify: `apps/web/src/state/store.ts:227-235` (the `useSettings.subscribe` block)
- Modify: `apps/web/src/engine/computer.ts:174-178` (`stop`)
- Modify: `apps/web/src/net/online.ts:69-73` (`quit`)
- Test: `apps/web/src/engine/computer.test.ts`, `apps/web/src/net/online.test.ts`

**Interfaces:**
- Produces: `export function previewArmies(): void` in `state/store.ts`.

`mode` turns `'local'` before `sync([])` clears the old game's moves, so the call goes after `newGame()`, not in a subscriber on `mode`.

- [ ] **Step 1: Write the failing tests**

Append to `apps/web/src/engine/computer.test.ts` (add `import type { CivId } from '@chess/shared/civs';` at the top):

```ts
test('stopping brings the lobby back to the armies picked there', async () => {
  useSettings.setState({ civ: 'medieval', otherCiv: 'medieval' });
  const { engine } = fakeEngine();
  await computer().start(engine);
  useGame.setState({ armies: { w: 'x' as CivId, b: 'y' as CivId } }); // as if the computer had drawn others
  const id = game().gameId;
  computer().stop();
  await until(() => game().gameId !== id);
  expect(game().armies).toEqual({ w: 'medieval', b: 'medieval' });
});
```

Append to `apps/web/src/net/online.test.ts`:

```ts
test('leaving brings the lobby back to the armies picked there', async () => {
  await startGame();
  useGame.setState({ armies: { w: 'x' as CivId, b: 'y' as CivId } }); // as if the opponent had picked others
  const id = game().gameId;
  online().leave();
  await until(() => game().gameId !== id);
  expect(game().armies).toEqual({ w: 'medieval', b: 'medieval' });
});
```

- [ ] **Step 2: Run them to see them fail**

Run: `npx vitest run src/engine/computer.test.ts src/net/online.test.ts -t "brings the lobby back"`
Expected: 2 FAIL, `armies` is still `{ w: 'x', b: 'y' }`. (`online.test.ts` needs `TEST_DATABASE_URL`, from `apps/server/.env` or the environment.)

- [ ] **Step 3: Export `previewArmies` and call it on the way out**

In `state/store.ts`, replace the subscribe block with:

```ts
/** In the lobby, before a local game has moved, the board previews the civilizations picked there.
 *  A game in progress, against the computer or online, keeps the armies it started with. */
export function previewArmies() {
  const { mode, history, result, armies } = useGame.getState();
  if (mode !== 'local' || history.length > 0 || result) return;
  const { side, civ, otherCiv } = useSettings.getState();
  const next = nearAndFar(side, civ, otherCiv);
  if (next.w !== armies.w || next.b !== armies.b) useGame.setState({ armies: next });
}

useSettings.subscribe(() => previewArmies());
```

In `engine/computer.ts` `stop`, add `previewArmies` to the existing `@/state/store` import and change the chain to:

```ts
      void useGame
        .getState()
        .sync([])
        .then(() => {
          useGame.getState().newGame();
          previewArmies(); // the lobby shows the armies picked there again, not the computer's
        });
```

In `net/online.ts` `quit`, import `previewArmies` from `@/state/store` and make the same change:

```ts
    void useGame
      .getState()
      .sync([])
      .then(() => {
        useGame.getState().newGame();
        previewArmies(); // the lobby shows the armies picked there again, not this room's
      });
```

- [ ] **Step 4: Run the web tests**

Run: `npx vitest run src/engine src/net src/state`
Expected: all pass, including the two new tests and `store.test.ts`'s existing armies tests.

- [ ] **Step 5: Commit**

```bash
git add src/state/store.ts src/engine/computer.ts src/engine/computer.test.ts src/net/online.ts src/net/online.test.ts
git commit -m "fix(web): the lobby shows the picked armies again after an online or computer game

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

### Task 3: The duel close-up follows the pieces' height

**Files:**
- Modify: `apps/web/src/scene/cameraHandle.ts:5` (`focus` signature)
- Modify: `apps/web/src/scene/CameraRig.tsx:54-58` (`focus`)
- Modify: `apps/web/src/scene/sequencer.ts:10-17` (`SequencerDeps`) and `:49`, `:76` (`animate`)
- Modify: `apps/web/src/state/store.ts` (`animate`: the `runSteps` deps and the checkmate close-up)
- Test: `apps/web/src/scene/sequencer.test.ts`

**Interfaces:**
- Produces: `CameraRigHandle.focus(a: Point, b: Point, ms?: number, lift?: number): Promise<void>`; `SequencerDeps.heightOf?: (piece: Piece) => number` (squares).

- [ ] **Step 1: Write the failing test**

Append to `apps/web/src/scene/sequencer.test.ts`:

```ts
test('the close-up rises to half the taller fighter', async () => {
  const { deps } = setup('rnbqkbnr/ppp1pppp/8/3p4/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2');
  const lifts: (number | undefined)[] = [];
  await runSteps([{ kind: 'combat', attacker: 'w-p-e4', defender: 'b-p-d5' }], {
    ...deps,
    heightOf: (piece) => (piece.color === 'w' ? 1.25 : 0.9),
    camera: { focus: async (_a, _b, _ms, lift) => void lifts.push(lift), reset: async () => {} },
  });
  expect(lifts).toEqual([0.625]);
});
```

- [ ] **Step 2: Run it to see it fail**

Run: `npx vitest run src/scene/sequencer.test.ts -t "close-up rises"`
Expected: FAIL, a type error on `heightOf`, or `lifts` is `[undefined]`.

- [ ] **Step 3: Implement**

`cameraHandle.ts`:

```ts
  /** Glide in on the midpoint of two points, raised by `lift`. Locks manual camera control. */
  focus(a: Point, b: Point, ms?: number, lift?: number): Promise<void>;
```

`CameraRig.tsx`:

```ts
      async focus(a, b, ms = CAMERA.focusMs, lift = 0) {
        if (reducedMotion()) return;
        const mid = new Vector3((a.x + b.x) / 2, (a.y + b.y) / 2 + lift, (a.z + b.z) / 2);
        await glide(home.clone().lerp(mid, CAMERA.focusAmount), mid, ms);
      },
```

`sequencer.ts`, in `SequencerDeps`:

```ts
  heightOf?: (piece: Piece) => number; // a piece's height in squares, which the close-up frames
```

In `animate`, destructure `heightOf` with the other deps, and replace the focus line with:

```ts
  const lift = Math.max(heightOf?.(attackerPiece) ?? 0, heightOf?.(defenderPiece) ?? 0) / 2;
  void camera?.focus(origin, target, undefined, lift); // glides in while the attacker approaches
```

`state/store.ts`: add `import { civ } from '@/civs';`. In `animate`'s `runSteps` call, add the dep and pass the lift through:

```ts
    heightOf: (piece) => civ(get().armies[piece.color]).height[piece.type],
    camera: {
      focus(a, b, ms, lift) {
        set({ cinematic: true });
        duck(true);
        return cameraRig.focus(a, b, ms, lift);
      },
```

and the checkmate close-up:

```ts
      await cameraRig.focus(at, at, CAMERA.checkmateMs, civ(get().armies[king.color]).height.k / 2);
```

- [ ] **Step 4: Run the tests and the type check**

Run: `npx vitest run src/scene src/state && npx tsc --noEmit -p .`
Expected: all pass; no type errors.

- [ ] **Step 5: Commit**

```bash
git add src/scene/cameraHandle.ts src/scene/CameraRig.tsx src/scene/sequencer.ts src/scene/sequencer.test.ts src/state/store.ts
git commit -m "feat(web): the fight close-up frames the pieces at their height

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

### Task 4: End-to-end wording, PR 1 checks and the pull request

**Files:**
- Modify: `e2e/local.spec.ts:23`

- [ ] **Step 1: Fix the message**

```ts
  expect(failedModels, 'every piece model listed in civs/index.ts loads').toEqual([]);
```

- [ ] **Step 2: Run everything** (from the repository root)

Run: `npm test && npm run build && npm run size -w @chess/web`
Expected: every workspace's tests, lint and type checks pass; no size over budget.

Run (Node 22 first on `PATH`, ports 3000/3001 free): `npm run e2e`
Expected: the suite passes with no test edited apart from Step 1.

- [ ] **Step 3: Check the close-up by eye.** Start the dev server (`preview_start` or `npm run dev -w @chess/web`), play two players, capture a pawn with a pawn and give a checkmate; take a screenshot during each close-up at desktop width and at 375 × 812. The pieces stay in frame and the framing is close to `origin/main`'s.

- [ ] **Step 4: Commit and ask the owner before pushing**

```bash
git add e2e/local.spec.ts
git commit -m "test(e2e): name the registry the model check reads

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

With the owner's yes: `git push -u origin egypt-civ`, then open a pull request to `main` titled "Civilizations: fixes before the second civilization", listing Tasks 1–4, the command outputs and the screenshots. PR 2 starts after it merges.

---

# PR 2: Egypt

### Task 5: Branch, and the footprint test

**Files:**
- Modify: `apps/web/src/civs/civs.test.ts`

**Interfaces:**
- Produces: the test "every model fits its square at its height", which Task 14 runs on the Egyptian set.

- [ ] **Step 1: Branch from the merged PR 1** (repository root)

```bash
git fetch origin && git switch -c egypt-assets origin/main
```

- [ ] **Step 2: Write the test**

In `civs.test.ts`, add `import { getBounds } from '@gltf-transform/functions';`, move the reader out of the team-colour test into a module helper, and use it in both tests:

```ts
/** A glTF reader that understands the meshopt compression `npm run models` applies. */
async function reader() {
  await MeshoptDecoder.ready;
  return new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
}

test('every model fits its square at its height: at most 1.15 wide and 1.6 deep', async () => {
  const io = await reader();
  const over: string[] = [];
  for (const { id, type, url } of listed) {
    const { min, max } = getBounds((await io.read(PUBLIC + url)).getRoot().listScenes()[0]);
    const scale = CIVS[id].height[type] / (max[1] - min[1]); // GlbPiece.tsx scales a model to its height the same way
    const [wide, deep] = [(max[0] - min[0]) * scale, (max[2] - min[2]) * scale];
    if (wide > 1.15 || deep > 1.6) over.push(`${url}: ${wide.toFixed(2)} wide, ${deep.toFixed(2)} deep`);
  }
  expect(over, 'these would stand on their neighbours').toEqual([]);
});
```

In the team-colour test, replace its first two lines (`await MeshoptDecoder.ready;` and `const io = ...`) with `const io = await reader();`.

- [ ] **Step 3: Run it** (it guards the new set; the medieval set already passes: queen 1.10 wide, knight 1.55 deep)

Run: `npx vitest run src/civs/civs.test.ts`
Expected: all pass.

- [ ] **Step 4: Commit**

```bash
git add src/civs/civs.test.ts
git commit -m "test(web): every piece model fits its square at its height

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

### Task 6: The shared Egyptian build module and the pawn

**Files:**
- Create: `apps/web/scripts/blender/egypt.py` (shared), `apps/web/scripts/blender/build_egypt_pawn.py`, `apps/web/scripts/blender/test_egypt.py`
- Modify: `apps/web/package.json` (scripts `egypt`, `egypt:test`)
- Source to port: `git show spike/realistic-pawn:apps/web/scripts/blender/spike_egypt_pawn.py`

**Interfaces:**
- Produces, in `egypt.py`: `SWATCHES`, the swatch indices `SKIN, HAIR, EYE, LINEN, TEAM, HIDE, WOOD, BRONZE, GOLD, LAPIS, OCHRE, LEOPARD, BLACK`; `swatch_uv(i)`, `swatch_at(u, v)`, `set_uvs(obj, face_swatch)`, `palette_material(path)`, `split_team(obj)`, `finish_materials(obj, work)`; the human builders `make_human(macro)`, `finish_body(body)`; the bone helpers `pbone`, `rotate`, `turn`, `aim`, `shift`, `reset`, `make_rest`, `rigid`, `join`; `add_effect_bone(rig, parent, head, tail)`; `make_clips(rig, clips, animated, scaled=())`; `render(path, yaw_deg, action, frame, rig, dist)`; `export(path)`; `main(build)` (argument parsing, renders, export). Every `build_egypt_<piece>.py` calls `egypt.main(build)` where `build() -> (body, rig, clips, animated, scaled)`.
- Output: `assets-src/egypt/<piece>.glb` and renders in `assets-src/egypt/renders/<piece>/` (git-ignored).

- [ ] **Step 1: Write the helper test** (runs inside Blender, without MPFB)

`apps/web/scripts/blender/test_egypt.py`:

```python
"""Tests for egypt.py's pure helpers, run inside Blender: npm run egypt:test (from apps/web)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bmesh  # noqa: E402
import bpy  # noqa: E402

import egypt  # noqa: E402


class Swatches(unittest.TestCase):
    def test_a_swatch_centre_reads_back_as_that_swatch(self):
        for index in range(len(egypt.SWATCHES)):
            self.assertEqual(egypt.swatch_at(*egypt.swatch_uv(index)), index)

    def test_team_faces_move_to_the_second_material(self):
        mesh = bpy.data.meshes.new("t")
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=2, y_segments=1, size=1)
        bm.to_mesh(mesh)
        obj = bpy.data.objects.new("t", mesh)
        bpy.context.scene.collection.objects.link(obj)
        egypt.set_uvs(obj, lambda poly: egypt.TEAM if poly.index == 0 else egypt.LINEN)
        egypt.split_team(obj)
        self.assertEqual([p.material_index for p in mesh.polygons], [1, 0])


result = unittest.main(argv=["test_egypt"], exit=False).result
if not result.wasSuccessful():
    raise RuntimeError("egypt tests failed")  # --python-exit-code 1 turns this into exit status 1
```

Add to `apps/web/package.json` scripts:

```json
    "egypt": "sh -c '\"${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}\" --background --python-exit-code 1 --python scripts/blender/build_egypt_$0.py -- assets-src/egypt/$0.glb assets-src/egypt/renders/$0'",
    "egypt:test": "sh -c '\"${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}\" --background --factory-startup --python-exit-code 1 --python scripts/blender/test_egypt.py'"
```

- [ ] **Step 2: Run it to see it fail**

Run: `npm run egypt:test`
Expected: FAIL, `No module named 'egypt'`.

- [ ] **Step 3: Write `egypt.py`** by porting the pilot, with these changes:
  - The docstring says what the module is for (shared by the `build_egypt_*.py` scripts) and how to run a build (`npm run egypt pawn`).
  - MPFB is imported inside `make_human`, not at module level, so `egypt:test` runs with `--factory-startup`. `make_human(macro)` takes the macro-detail dict the pilot hard-codes, so each figure sets its own build.
  - `SWATCHES` grows to the 13 colours below; indices in that order. The texture stays 64×64 with 8×8 swatches.

    ```python
    SWATCHES = ["#8a5a3b", "#1b1410", "#120d0a", "#ece4d0", "#ff00ff", "#d9c7a3", "#6b4a2b", "#b07a3a",
                "#d4a017", "#1f4e9c", "#a4442a", "#c8a050", "#141414"]
    SKIN, HAIR, EYE, LINEN, TEAM, HIDE, WOOD, BRONZE, GOLD, LAPIS, OCHRE, LEOPARD, BLACK = range(13)
    ```
  - New helpers:

    ```python
    def swatch_at(u, v):
        """The swatch a UV falls in: swatch_uv's inverse."""
        return int(v * 8) * 8 + int(u * 8)


    def split_team(obj):
        """Moves the faces painted with the TEAM swatch to material slot 1, so glTF exports them as their own
        primitive: the team-colour test in src/civs/civs.test.ts wants one primitive that is all team colour."""
        uv = obj.data.uv_layers.active.data
        for poly in obj.data.polygons:
            poly.material_index = 1 if swatch_at(*uv[poly.loop_start].uv) == TEAM else 0


    def finish_materials(obj, work):
        """The palette twice: slot 0 for everything, slot 1 (a copy) for the team colour."""
        base = palette_material(os.path.join(work, "palette.png"))
        team = base.copy()
        team.name = "palette-team"
        obj.data.materials.clear()
        obj.data.materials.append(base)
        obj.data.materials.append(team)
        split_team(obj)


    def add_effect_bone(rig, parent, head, tail):
        """A bone named "Effect" for a light effect (a sun disc, a ring): its mesh is skinned rigidly to it, and the
        clips key its scale, nearly zero except during the attack."""
        activate(rig, "EDIT")
        bone = rig.data.edit_bones.new("Effect")
        bone.head, bone.tail = head, tail
        bone.parent = rig.data.edit_bones[parent]
        activate(rig, "OBJECT")
        return "Effect"
    ```
  - `make_clips(rig, clips, animated, scaled=())` takes the clip table and bone list as arguments (the pilot's module-level `CLIPS`/`ANIMATED` move into `build_egypt_pawn.py`), and also keys `scale` for the bones in `scaled`. `reset(rig)` sets those bones' scale to `(0.001, 0.001, 0.001)`, so the effect is hidden unless a pose scales it up.
  - `main(build)` holds the pilot's `main()` steps around a `build()` call: clear the scene, `build()`, `finish_materials`, `make_clips`, renders (front, three-quarter, back, the attack at 0.35 and 0.6, walk, hit, die), `export(OUT)` with the pilot's exporter options, and prints the triangle count and size.

  `build_egypt_pawn.py` holds the pilot's figure-specific parts (`guard`, `kilt`, `hair`, `shield`, `spear`, the poses, `CLIPS`, `ANIMATED`) and ends with `egypt.main(build)`. Two fixes over the pilot:
  - **Grip:** in `guard`, curl the right hand's finger bones round the spear and the left hand's round the shield grip. Turn every MPFB finger bone (names ending in `1`, `2` or `3` after the finger name, for example `RightHandIndex1`; read the names from `rig.data.bones` and print them once) about its local X by 35°, 50° and 40° for joints 1–3, and the thumbs by 25°.
  - **Kilt through the legs:** weight each kilt vertex to `LeftUpLeg` or `RightUpLeg` by its side of the body's centre plane (and to `Hips` within 3 cm of it), instead of rigid to `Hips`, and flare the hem 1.5 cm more.

  The shield face, the belt and the front apron are `TEAM`.

- [ ] **Step 4: Run the helper test and build the pawn**

Run: `npm run egypt:test`
Expected: `Ran 2 tests ... OK`.

Run: `npm run egypt pawn`
Expected: exits 0, prints the triangle count (about 9,000) and writes `assets-src/egypt/pawn.glb` and the renders.

Run: `npm run models assets-src/egypt/pawn.glb /tmp/pawn-check.glb && ls -l /tmp/pawn-check.glb`
Expected: under 600 KB (the pilot was 200 KB).

- [ ] **Step 5: Look at the renders** in `assets-src/egypt/renders/pawn/`: the hands close round the spear and the shield grip; the kilt does not pass through the legs in `walk.png`; the shield face, belt and apron show magenta.

- [ ] **Step 6: Commit**

```bash
git add scripts/blender/egypt.py scripts/blender/build_egypt_pawn.py scripts/blender/test_egypt.py package.json
git commit -m "feat(web): build the Egyptian spearman pawn from a shared Egyptian module

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

### Tasks 7–9: Bishop, queen, king

Each of these follows the same steps, one task and one commit per piece. The figure's modelling functions are written against the renders, so the steps give the parts, their sizes and swatches, the poses and the checks rather than every vertex.

**Files (per piece `<piece>`):** Create `apps/web/scripts/blender/build_egypt_<piece>.py`.

**Interfaces:** Consumes everything `egypt.py` produces (Task 6). Each script defines `build()` returning `(body, rig, CLIPS, ANIMATED, scaled)` and ends with `egypt.main(build)`. `CLIPS` uses the pilot's shape: `{name: (seconds, [(t, pose), ...])}` with `attack` lasting 0.7 s and striking at t = 0.6.

- [ ] **Step 1: Write the script** from the table below. Body from `make_human` with the macro shown; clothes, headgear and props as separate meshes joined into the body (`join`), skinned with `rigid` or by weights; poses as functions of `rig`.

| | Bishop (Task 7) | Queen (Task 8) | King (Task 9) |
|---|---|---|---|
| Macro | `gender 1.0, age 0.7, muscle 0.5, weight 0.5, height 0.55` | `gender 0.0, age 0.45, muscle 0.45, weight 0.4, height 0.6` | `gender 1.0, age 0.55, muscle 0.75, weight 0.45, height 0.65` |
| Head | shaved (no hair mesh) | vulture crown: a gold cap over the skull with wings down the sides, two tall plumes (0.25 m, `LINEN`) and a sun disc (`GOLD`) between them; uraeus | *khepresh*: a tall blue helmet-crown (`LAPIS`, gold dots) with a gold uraeus; false beard (`BLACK`) |
| Body | white linen robe to the ankles (`LINEN`); a leopard skin over the left shoulder (`LEOPARD`, spots as small `BLACK` faces) | pleated linen sheath dress (`LINEN`), broad *wesekh* collar (`GOLD`/`LAPIS` bands) | *shendyt* kilt (`LINEN`), wesekh collar, bare chest, gold armbands |
| Team colour | a sash across the right shoulder to the left hip | a long shawl from the shoulders to the knees | the royal apron at the front of the kilt and the belt |
| Prop | censer on a chain in the right hand (`BRONZE`) | sistrum in the right hand (`GOLD`) | khopesh in the right hand (`BRONZE`), crook at the belt (`GOLD`/`LAPIS`) |
| Effect | sun disc: a 0.22 m gold disc on the `Effect` bone in front of the chest | ring of light: a 0.35 m gold torus (tube 0.02 m) on the `Effect` bone at waist height | none |
| `attack` | 0.35 raise the censer; 0.6 censer high, `Effect` scale 1; 1.0 rest, `Effect` 0.001 | 0.35 sistrum up; 0.6 shake (wrist turned 30°), `Effect` scale 1; 1.0 rest | 0.35 khopesh drawn back over the shoulder; 0.6 swung down and across; 1.0 rest |
| `hit` | 0.3 stagger back, censer swinging | 0.3 step back, free arm up to shield the face | 0.3 step back, chest turned away |
| `die` | 0.4 buckle; 1.0 kneels and slumps forward | 0.4 knees give; 1.0 kneels, head bowed | 0.4 stagger; 1.0 falls face down |
| `scaled` | `("Effect",)` | `("Effect",)` | `()` |

- [ ] **Step 2: Build it**

Run: `npm run egypt <piece>`
Expected: exits 0; writes `assets-src/egypt/<piece>.glb` and renders.

- [ ] **Step 3: Check size and footprint**

Run: `npm run models assets-src/egypt/<piece>.glb /tmp/<piece>-check.glb && ls -l /tmp/<piece>-check.glb`
Expected: under 600 KB. In the renders the figure, its prop and its effect stay within a box about 0.7 × its height wide (that is 1.15 squares at the piece's height), so the footprint test in Task 14 passes.

- [ ] **Step 4: Look at the renders:** the headgear reads at a glance from the three-quarter view; the team colour is a whole garment; the attack at 0.6 is the strike; nothing passes through the body badly enough to see at board distance.

- [ ] **Step 5: Commit**

```bash
git add scripts/blender/build_egypt_<piece>.py
git commit -m "feat(web): build the Egyptian <piece>

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

### Task 10: The sphinx (rook), then stop for the owner

**Files:**
- Modify: `apps/web/scripts/blender/egypt.py` (add the quadruped builder)
- Create: `apps/web/scripts/blender/build_egypt_rook.py`
- Modify: `apps/web/scripts/blender/test_egypt.py`

**Interfaces:**
- Produces, in `egypt.py`: `QUADRUPED_BONES` and `make_quadruped(spec) -> (body, rig)` where `spec` is a dict `{"length", "height", "chest", "neck", "head", "leg", "tail"}` in metres; bones `Root, Spine1, Spine2, Spine3, Neck, Head, Tail1, Tail2` and per leg `{Front,Back}{Left,Right}{Upper,Lower,Foot}`. Task 11's horse uses the same builder.

- [ ] **Step 1: Write the failing test**

Append to `test_egypt.py`:

```python
class Quadruped(unittest.TestCase):
    def test_a_quadruped_has_its_bones_and_a_skinned_body(self):
        body, rig = egypt.make_quadruped({"length": 1.0, "height": 0.9, "chest": 0.35, "neck": 0.3, "head": 0.25,
                                          "leg": 0.5, "tail": 0.6})
        self.assertEqual(sorted(b.name for b in rig.data.bones), sorted(egypt.QUADRUPED_BONES))
        self.assertEqual(body.parent, rig)
        self.assertTrue(any(m.type == "ARMATURE" for m in body.modifiers))
        weighted = {g.name for g in body.vertex_groups}
        self.assertTrue({"FrontLeftLower", "BackRightFoot", "Head"} <= weighted)
```

Run: `npm run egypt:test`
Expected: FAIL, `egypt` has no attribute `make_quadruped`.

- [ ] **Step 2: Write `make_quadruped`** in `egypt.py`:

```python
LEGS = [f"{end}{side}{part}" for end in ("Front", "Back") for side in ("Left", "Right")
        for part in ("Upper", "Lower", "Foot")]
QUADRUPED_BONES = ["Root", "Spine1", "Spine2", "Spine3", "Neck", "Head", "Tail1", "Tail2", *LEGS]


def make_quadruped(spec):
    """A four-legged body: an armature built from `spec` (metres) and a mesh grown around its bones with a skin
    modifier, smoothed, applied and weighted automatically. Faces -Y (the piece's front), feet on z = 0."""
    L, H, leg = spec["length"], spec["height"], spec["leg"]
    rig = bpy.data.objects.new("Rig", bpy.data.armatures.new("Rig"))
    bpy.context.scene.collection.objects.link(rig)
    activate(rig, "EDIT")
    bones = rig.data.edit_bones

    def bone(name, head, tail, parent=None):
        b = bones.new(name)
        b.head, b.tail = Vector(head), Vector(tail)
        b.parent = bones[parent] if parent else None
        return b

    back, front = L / 2, -L / 2
    bone("Root", (0, back, leg), (0, back - L / 3, leg))
    bone("Spine1", (0, back, leg), (0, back - L / 3, leg + 0.02), "Root")
    bone("Spine2", (0, back - L / 3, leg + 0.02), (0, front + L / 3, leg + 0.04), "Spine1")
    bone("Spine3", (0, front + L / 3, leg + 0.04), (0, front, leg + 0.06), "Spine2")
    bone("Neck", (0, front, leg + 0.06), (0, front - spec["neck"] * 0.4, H - spec["head"]), "Spine3")
    bone("Head", (0, front - spec["neck"] * 0.4, H - spec["head"]), (0, front - spec["neck"] * 0.4 - spec["head"], H - spec["head"]), "Neck")
    bone("Tail1", (0, back, leg), (0, back + spec["tail"] / 2, leg - 0.1), "Spine1")
    bone("Tail2", (0, back + spec["tail"] / 2, leg - 0.1), (0, back + spec["tail"], leg - 0.25), "Tail1")
    for end, y, parent in (("Front", front + 0.05, "Spine3"), ("Back", back - 0.05, "Spine1")):
        for side, x in (("Left", spec["chest"] / 2), ("Right", -spec["chest"] / 2)):
            bone(f"{end}{side}Upper", (x, y, leg), (x, y, leg * 0.5), parent)
            bone(f"{end}{side}Lower", (x, y, leg * 0.5), (x, y, leg * 0.08), f"{end}{side}Upper")
            bone(f"{end}{side}Foot", (x, y, leg * 0.08), (x, y - 0.08, 0), f"{end}{side}Lower")
    activate(rig, "OBJECT")

    # One skin vertex per bone end; radii from the spec, thick at the chest, thin at the feet and tail tip.
    mesh = bpy.data.meshes.new("Body")
    body = bpy.data.objects.new("Body", mesh)
    bpy.context.scene.collection.objects.link(body)
    bm = bmesh.new()
    ends = {}
    for b in rig.data.bones:
        for point in (b.head_local, b.tail_local):
            key = tuple(round(c, 4) for c in point)
            if key not in ends:
                ends[key] = bm.verts.new(point)
        bm.edges.new((ends[tuple(round(c, 4) for c in b.head_local)], ends[tuple(round(c, 4) for c in b.tail_local)]))
    bm.to_mesh(mesh)
    bm.free()
    body.modifiers.new("Skin", "SKIN")
    for v, skin in zip(mesh.vertices, mesh.skin_vertices[0].data):
        z, chest = v.co.z, spec["chest"] / 2
        skin.radius = (chest, chest) if z > spec["leg"] * 0.9 else (0.045, 0.045) if z > 0.02 else (0.035, 0.035)
    body.modifiers.new("Smooth", "SUBSURF").levels = 1
    for name in ("Skin", "Smooth"):
        apply_modifier(body, name)
    activate(body)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    return body, rig
```

Run: `npm run egypt:test`
Expected: 3 tests OK. (If `ARMATURE_AUTO` leaves a leg bone without a group, the test names which; raise that leg's skin radius until the heat weighting reaches it.)

- [ ] **Step 3: Write `build_egypt_rook.py`.** The sphinx, 1.3 squares tall, sitting upright on guard:
  - Lion body: `make_quadruped({"length": 0.9, "height": 1.0, "chest": 0.36, "neck": 0.25, "head": 0.24, "leg": 0.45, "tail": 0.6})`, all faces `OCHRE` (painted stone), with a tuft at the tail tip.
  - Human head: a face sculpted from a UV sphere (brow, nose and chin pushed out; eyes as two dark insets), `SKIN` painted red-ochre like the Met sphinx; a *nemes* headcloth (a flat-topped cap with two lappets falling in front of the shoulders and a pigtail behind) whose stripes alternate `GOLD` and `TEAM`; a false beard `LAPIS`; a gold uraeus on the brow. Skinned rigidly to `Head`.
  - **Rest pose (bind pose and `idle`): seated on guard.** Hips down so the back legs fold under (`BackLeftUpper`/`BackRightUpper` turned 70° forward), forelegs straight, `Spine1`–`Spine3` raised 35° so the chest is high, head level. Make this the rest pose (`make_rest`), so the model's bounds (and the game's height fit) are taken seated.
  - `walk` (1.0 s): rises and walks with a four-beat lion gait: back left, front left, back right, front right, each leg lifting 0.12 m; spine level; tail sways.
  - `attack` (0.7 s): 0.35 rears back with the head up (a roar, jaw is not modelled); 0.6 the right forepaw strikes forward and down; 1.0 back to seated.
  - `hit` (0.5 s): 0.3 recoils, head bowed, ears of the nemes forward.
  - `die` (1.0 s): 0.4 the forelegs fold; 1.0 slumped flat, chin on the ground. No cracking, no change of shape.
  - `idle` (2.0 s): a slow breath of the chest and a flick of the tail.

- [ ] **Step 4: Build and check**

Run: `npm run egypt rook && npm run models assets-src/egypt/rook.glb /tmp/rook-check.glb && ls -l /tmp/rook-check.glb`
Expected: exits 0; under 600 KB. The renders show a seated sphinx no deeper than 1.2 × its height (1.6 squares at 1.3 tall).

- [ ] **Step 5: Show the owner in the game, without committing the swap.** Optimize into a scratch name and point the medieval rook at it for this check only:

```bash
mkdir -p public/models/egypt && npm run models assets-src/egypt/rook.glb public/models/egypt/rook-1.glb
```

Temporarily edit `CIVS.medieval.models.r` in `src/civs/index.ts` to `{ url: '/models/egypt/rook-1.glb', clips: CLIPS }` and `height.r` to `1.3`. Start the dev server, play a game where a rook walks and captures, and send the owner screenshots of the seated rook, its walk and its capture, together with the Blender renders.

- [ ] **Step 6: Undo the swap and stop.**

```bash
git checkout src/civs/index.ts && rm -r public/models/egypt
```

**Stop here and wait for the owner's review of the sphinx.** If the owner asks for changes, make them in `build_egypt_rook.py` and repeat Steps 4–5. If the owner decides the quadruped approach does not work, stop the plan and go back to brainstorming for the rook and the knight.

- [ ] **Step 7: Commit (after the owner's yes)**

```bash
git add scripts/blender/egypt.py scripts/blender/build_egypt_rook.py scripts/blender/test_egypt.py
git commit -m "feat(web): build the walking sphinx rook on a scripted four-legged rig

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

### Task 11: The chariot (knight)

**Files:**
- Create: `apps/web/scripts/blender/build_egypt_knight.py`

**Interfaces:**
- Consumes: `make_quadruped`, `make_human`, the bone helpers (Tasks 6 and 10).

- [ ] **Step 1: Write the script.** One horse side-on, a light two-wheeled chariot behind it, one archer standing in the car with the reins round his waist. 1.3 squares tall at the archer's head.
  - Horse: `make_quadruped({"length": 0.85, "height": 1.05, "chest": 0.28, "neck": 0.45, "head": 0.32, "leg": 0.62, "tail": 0.45})`, `HIDE` brown, a `BLACK` mane strip along the neck, a team-coloured back cloth (`TEAM`) over `Spine2`, a gold plume on the head. The horse is shortened from life so the whole piece is about 1.5 squares deep.
  - Chariot: a D-shaped open car (`WOOD`, sides `TEAM`), an axle at its back edge, two six-spoke wheels (0.42 m across, `WOOD` with `BRONZE` hubs), a pole curving forward to a yoke at the horse's withers. The car and wheels are rigid to a `Car` bone parented to the horse's `Root`; the wheels to `WheelLeft`/`WheelRight` bones so `walk` turns them.
  - Archer: `make_human` (macro as the king's, `height 0.55`), kilt `LINEN`, bare chest, a striped head cloth; standing in the car, his root bone parented to `Car`; the reins (two thin curves) run from the horse's head to his waist. A composite bow (`WOOD`/`BLACK`) in the left hand, a quiver on the car's right side (`OCHRE`).
  - Join everything into one skinned mesh on one armature (horse bones, `Car`, wheel bones and the archer's bones), as the pilot does.
  - `idle` (2.0 s): the horse shifts its weight and flicks its tail; the archer's chest breathes.
  - `walk` (1.0 s): the horse trots (diagonal pairs), the wheels turn one revolution, the car bobs 2 cm.
  - `attack` (0.7 s): 0.35 the archer draws the bow; 0.6 releases (the string arm snaps back); 1.0 rest. No arrow flies.
  - `hit` (0.5 s): 0.3 the horse rears (front legs up 25°), the archer leans back.
  - `die` (1.0 s): 0.4 the horse's forelegs buckle; 1.0 the horse down on its knees, the car tilted 20°, the archer slumped over its side.

- [ ] **Step 2: Build and check**

Run: `npm run egypt knight && npm run models assets-src/egypt/knight.glb /tmp/knight-check.glb && ls -l /tmp/knight-check.glb`
Expected: exits 0; under 600 KB; renders show the whole chariot no deeper than about 1.2 × its height and no wider than 0.85 × it (1.6 and 1.15 squares at 1.3 tall). If it is deeper, shorten the pole and the horse's body before anything else.

- [ ] **Step 3: Look at the renders:** the horse reads as a horse from the three-quarter view, the archer is visibly in the car, the team colour shows on the back cloth and the car's sides.

- [ ] **Step 4: Commit**

```bash
git add scripts/blender/build_egypt_knight.py
git commit -m "feat(web): build the Egyptian chariot knight

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

### Task 12: The Egyptian courtyard half

**Files:**
- Create: `apps/web/src/scene/EgyptHalf.tsx`, `apps/web/src/scene/halfParts.tsx` (the flagstones and ring boxes both halves draw)
- Modify: `apps/web/src/scene/MedievalHalf.tsx` (uses `halfParts.tsx`)
- Modify: `apps/web/src/scene/courtyardLayout.ts` (add `farView`), `apps/web/src/scene/courtyardLayout.test.ts`
- Modify: `apps/web/src/scene/halves.ts` (the contract comment only; `HALVES.egypt` comes in Task 14)
- Modify: `apps/web/src/scene/theme.ts` (`PALETTE` gains the Egyptian colours)

**Interfaces:**
- Produces: `export function EgyptHalf({ side }: { side: 1 | -1 })`; `export function farView(seed?: number): { palms: Placement[]; pyramids: Placement[] }` in `courtyardLayout.ts`.

- [ ] **Step 1: Write the failing test** (append to `courtyardLayout.test.ts`, importing `farView`):

```ts
test('the far view lies beyond the wall on its own side, the same on every load', () => {
  const { palms, pyramids } = farView();
  expect(farView()).toEqual({ palms, pyramids });
  expect(palms.length).toBeGreaterThanOrEqual(12);
  expect(pyramids).toHaveLength(2);
  for (const { x, z } of [...palms, ...pyramids]) {
    expect(z).toBeGreaterThan(COURTYARD.wallRadius + 2);
    expect(Math.hypot(x, z)).toBeLessThan(70); // inside the shared earth (radius 80), before the fog closes
  }
});
```

Run: `npx vitest run src/scene/courtyardLayout.test.ts`
Expected: FAIL, `farView` is not exported.

- [ ] **Step 2: Implement `farView`** in `courtyardLayout.ts`:

```ts
/** What an Egyptian half shows beyond its wall: a row of palms along the Nile's near bank and two pyramids far off. */
export function farView(seed = 11): { palms: Placement[]; pyramids: Placement[] } {
  const next = random(seed);
  const palms = Array.from({ length: 16 }, (_, i) => ({
    x: -30 + i * 4 + (next() - 0.5) * 2,
    z: 20 + next() * 3,
    angle: next() * Math.PI * 2,
  }));
  const pyramids = [
    { x: -18, z: 55, angle: Math.PI / 4 },
    { x: 8, z: 60, angle: Math.PI / 4 },
  ];
  return { palms, pyramids };
}
```

Run: `npx vitest run src/scene/courtyardLayout.test.ts`
Expected: pass.

- [ ] **Step 3: Add the colours** to `PALETTE` in `theme.ts`:

```ts
  sandstone: '#C9A66B',
  sandstoneDark: '#9C7B4A',
  lapis: '#1F4E9C',
  ochre: '#A4442A',
  nile: '#2E4A5A',
  palm: '#2F4A2A',
```

- [ ] **Step 4: Write `EgyptHalf.tsx`**, structured like `MedievalHalf.tsx`:
  - First move `Flagstones` and `RingBoxes` (with `SLABS` and `dummy`) out of `MedievalHalf.tsx` into a new `scene/halfParts.tsx`, each taking a `color: string` prop (`MedievalHalf` passes `PALETTE.stone`, so it looks as before). Then `<Flagstones color={PALETTE.sandstone} />`.
  - The wall: `RingBoxes` of `ownHalf(ring(R, 32))`, size `[2.45, H + M, 0.8]`, at `floorY + (H + M) / 2`, `PALETTE.sandstone`. No merlons.
  - The frieze: a second `RingBoxes`-like instanced band, size `[2.46, 0.45, 0.82]` at `floorY + H - 0.4`, with a `CanvasTexture` (256 × 32, made once at module level, `ClampToEdge`): bands of `PALETTE.lapis`, `PALETTE.ochre` and `PALETTE.gold` with rows of simple marks (circles, short bars, zig-zags, ankh-like crosses drawn as lines), not hieroglyphs.
  - Columns: `ownHalf(ring(R - 1.6, 24))`, each a cylinder (radius 0.45, height `H + 1.2`, 12 sides, `PALETTE.sandstone`) with a closed-bud capital (a cone 0.6 → 0.35, height 0.6), and a painted ring (`PALETTE.lapis`, height 0.2) at two thirds of the height. Shaft, capital and ring are three `InstancedMesh`es.
  - Obelisks at `{ x: ±3, z: R - 2.2 }`: a tapering box (0.6 → 0.35 square, 5 tall, `PALETTE.sandstoneDark`) with a gold pyramidion (cone, 4 sides, 0.5 tall).
  - Two braziers: `ownHalf([{ x: 5, z: 5 }, { x: -5, z: 5 }, { x: 5, z: -5 }, { x: -5, z: -5 }])` with the existing `Brazier`.
  - The flagstaff: a pole (radius 0.08, height 8, `PALETTE.wood`) at `{ x: 0, z: R - 0.9 }` with a pennant (a thin triangle 1.6 long, `TEAM[side === 1 ? 'w' : 'b']`) near the top.
  - The far view, beyond the wall: a Nile strip (a plane 140 × 10 at `z = 28`, `y = floorY - 0.03`, `PALETTE.nile`, roughness 0.3); a palm at each `farView().palms` placement (a trunk 0.15 × 5 and five drooping leaf cones, `PALETTE.palm`; two `InstancedMesh`es); a pyramid at each `pyramids` placement (a 4-sided cone, radius 9, height 12, `PALETTE.sandstone`).
  - Everything `raycast={noRaycast}`; nothing casts a shadow; the floor and wall `receiveShadow` as in `MedievalHalf`.

- [ ] **Step 5: Extend the contract comment** in `halves.ts`:

```ts
/** A civilization's half of the courtyard, authored for +z within the wall circle, floor at COURTYARD.floorY,
 *  never raycast and casting no shadows. It may also draw a far view beyond the wall, on its own (+z) side and on or
 *  above the shared earth. `side` says which army stands before it (1: the first). */
```

- [ ] **Step 6: Look at it in the game, without committing the swap.** Temporarily set `HALVES.medieval = EgyptHalf` in `halves.ts` (and import it), start the dev server, and screenshot the lobby orbit and the white and black home views. Check: the columns and wall close the half with no gap or overlap at the seam; the frieze is readable as decoration; the far view sits beyond the wall and fades into the fog; no console errors. Then `git checkout src/scene/halves.ts` and re-apply Step 5's comment.

- [ ] **Step 7: Run the checks and commit**

Run: `npx vitest run src/scene && npx tsc --noEmit -p . && npm run lint`
Expected: pass.

```bash
git add src/scene/EgyptHalf.tsx src/scene/halfParts.tsx src/scene/MedievalHalf.tsx src/scene/courtyardLayout.ts src/scene/courtyardLayout.test.ts src/scene/halves.ts src/scene/theme.ts
git commit -m "feat(web): the Egyptian half of the courtyard, a hypostyle hall above the Nile

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```


### Task 13: The music

**Files:**
- Create: `apps/web/public/audio/music-egypt.mp3`
- Modify: `apps/web/public/audio/CREDITS.md`

- [ ] **Step 1: Ask the owner before downloading.** Say: file "Desert Mystic (dynastic Egyptian theme)", source `https://opengameart.org/content/desertmystic-dynastic-egyptian-theme-cc0`, size as the page states. Wait for a yes.

- [ ] **Step 2: Download into its own empty folder and check the licence.** Open the page, confirm it still says CC0, and note today's date. Download into a new scratch folder (not the repository), for example `$SCRATCH/music/`.

- [ ] **Step 3: Re-encode**, with the command already in `CREDITS.md`:

```bash
ffmpeg -i "$SCRATCH/music/<downloaded file>" -map 0:a -c:a libmp3lame -b:a 128k -ac 2 -ar 44100 -id3v2_version 3 public/audio/music-egypt.mp3
ls -l public/audio/music-egypt.mp3
```

Expected: about 1–3 MB.

- [ ] **Step 4: The owner listens.** Send the owner `public/audio/music-egypt.mp3` and ask them to listen through the loop point (the end running into the start). If they turn it down, repeat Steps 1–3 with "Desert Loop" (`https://opengameart.org/content/desert-loop`). Do not commit until they approve one.

- [ ] **Step 5: Credit it.** Add a row to the table in `public/audio/CREDITS.md`:

```markdown
| `music-egypt.mp3` | `<original file name>` | PolygonDan | https://opengameart.org/content/desertmystic-dynastic-egyptian-theme-cc0 |
```

and a line under the re-encode note: `music-egypt.mp3` was downloaded on `<date>` (CC0 on the page that day) and re-encoded with the same command.

- [ ] **Step 6: Commit**

```bash
git add public/audio/music-egypt.mp3 public/audio/CREDITS.md
git commit -m "feat(web): the Egyptian music, a CC0 track

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

### Task 14: Egypt joins the registry

**Files:**
- Create: `apps/web/public/models/egypt/{pawn,knight,bishop,rook,queen,king}-1.glb`
- Modify: `packages/shared/src/civs.ts`, `apps/web/src/civs/index.ts`, `apps/web/src/scene/halves.ts`, `apps/web/public/models/CREDITS.md`

**Interfaces:**
- Consumes: the raw models (Tasks 6–11), `EgyptHalf` (Task 12), the music (Task 13), the footprint test (Task 5).
- Produces: `CIV_IDS = ['medieval', 'egypt']`; `CIVS.egypt`; `HALVES.egypt`.

- [ ] **Step 1: Optimize the six models**

```bash
mkdir -p public/models/egypt
for piece in pawn knight bishop rook queen king; do npm run models assets-src/egypt/$piece.glb public/models/egypt/$piece-1.glb; done
ls -l public/models/egypt
```

Expected: six files, each under 600 KB, together under 3.5 MB.

- [ ] **Step 2: Add the id and the entries**

`packages/shared/src/civs.ts`:

```ts
export const CIV_IDS = ['medieval', 'egypt'] as const; // only civilizations that have shipped
```

`apps/web/src/civs/index.ts`, after `medieval`:

```ts
  egypt: {
    name: { en: 'New Kingdom Egypt', vi: 'Ai Cập Tân Vương quốc' },
    models: {
      p: { url: '/models/egypt/pawn-1.glb', clips: CLIPS },
      n: { url: '/models/egypt/knight-1.glb', clips: CLIPS },
      b: { url: '/models/egypt/bishop-1.glb', clips: CLIPS },
      r: { url: '/models/egypt/rook-1.glb', clips: CLIPS },
      q: { url: '/models/egypt/queen-1.glb', clips: CLIPS },
      k: { url: '/models/egypt/king-1.glb', clips: CLIPS },
    },
    height: { p: 1.25, n: 1.3, b: 1.45, r: 1.3, q: 1.55, k: 1.7 },
    music: '/audio/music-egypt.mp3',
  },
```

Update the comment above `CLIPS` to say `scripts/blender/egypt.py` names its clips the same way.

`apps/web/src/scene/halves.ts`:

```ts
import { EgyptHalf } from './EgyptHalf';
...
export const HALVES: Record<CivId, Half> = { medieval: MedievalHalf, egypt: EgyptHalf };
```

`apps/web/public/models/CREDITS.md`: a section for `egypt/`: built by `scripts/blender/build_egypt_*.py`; the human bodies come from MPFB 2 (output CC0, makehumancommunity.org licence page); every other mesh, rig and clip is made by those scripts.

- [ ] **Step 3: Run the registry and unit tests** (repository root)

Run: `npm test`
Expected: all pass, including `civs.test.ts` on the Egyptian set (names, versioned paths, every file listed, sizes, clips, team colour, footprint) and the server's tests (which validate `civ` against the new list).

If the team-colour test lists an Egyptian file, its team faces did not reach slot 1: check that `finish_materials` ran after `join` in that build. If the footprint test lists one, fix the build script (Task 7–11 checks) and re-optimize; do not change the limits.

- [ ] **Step 4: Play it.** Dev server: two players, Egypt against Medieval; against the computer as Egypt; check the pickers, both halves, the music changing with the turn, and a capture by the Egyptian king (the close-up keeps the head in frame at desktop width and at 375 × 812; only if it does not, lower `CAMERA.focusAmount` in `scene/theme.ts` until it does, and say so in the PR).

- [ ] **Step 5: Commit**

```bash
git add public/models/egypt packages/shared/src/civs.ts src/civs/index.ts src/scene/halves.ts public/models/CREDITS.md
git commit -m "feat: New Kingdom Egypt joins the civilizations

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

(The `packages/shared` path is relative to the repository root: run `git add` from there, or use `../../packages/shared/src/civs.ts` from `apps/web`.)

### Task 15: End-to-end tests for two civilizations, the iPhone check and the pull request

**Files:**
- Create: `e2e/civs.spec.ts`
- Modify: `e2e/online.spec.ts` (an invite link now opens the picker and a Join button)

- [ ] **Step 1: Update the online test.** After `await bob.goto(page.url()); // the invite link`, add:

```ts
  await bob.getByRole('button', { name: 'Join room' }).click(); // with a civilization to choose, the link asks first
```

- [ ] **Step 2: Write `e2e/civs.spec.ts`**

```ts
import type { Page } from '@playwright/test';
import { expect, expectWebGL, test, typeMove, watch } from './fixtures.ts';

const EGYPT = 'New Kingdom Egypt';
const MEDIEVAL = 'Medieval Europe';

/** Starts the page with these civilizations already picked, as a returning player would. */
const pick = (page: Page, civ: string, otherCiv: string) =>
  page.addInitScript(
    ([civ, otherCiv]) =>
      localStorage.setItem('chess.settings', JSON.stringify({ state: { civ, otherCiv }, version: 0 })),
    [civ, otherCiv],
  );

/** Records every model and music request, and every failed model. */
function requests(page: Page) {
  const seen = { models: [] as string[], music: [] as string[], failed: [] as string[] };
  page.on('response', (response) => {
    const path = new URL(response.url()).pathname;
    if (path.startsWith('/models/')) (response.ok() ? seen.models : seen.failed).push(path);
    if (path.startsWith('/audio/music')) seen.music.push(path);
  });
  return seen;
}

/** Records every play() of a media element: the music tracks. */
const recordPlays = (page: Page) =>
  page.addInitScript(() => {
    const plays: string[] = ((window as unknown as { plays: string[] }).plays = []);
    const play = HTMLMediaElement.prototype.play;
    HTMLMediaElement.prototype.play = function () {
      plays.push(new URL(this.src).pathname);
      return play.call(this);
    };
  });
const plays = (page: Page) => page.evaluate(() => (window as unknown as { plays: string[] }).plays);

test('two players pick different civilizations: both armies load and both halves show', async ({ page }) => {
  const seen = requests(page);
  await page.goto('/');
  await expectWebGL(page);
  await page.getByRole('button', { name: 'Two players' }).click();
  await page.getByRole('group', { name: 'Your army' }).getByRole('button', { name: EGYPT }).click();
  await page.getByRole('group', { name: 'Other army' }).getByRole('button', { name: MEDIEVAL }).click();
  await page.getByRole('button', { name: 'Start', exact: true }).click();
  await typeMove(page, 'e4');
  await expect.poll(() => new Set(seen.models).size, { timeout: 30_000 }).toBe(12);
  expect(seen.failed).toEqual([]);
  expect(seen.models.filter((path) => path.startsWith('/models/egypt/'))).toHaveLength(6);
});

for (const [civ, otherCiv] of [['medieval', 'medieval'], ['egypt', 'medieval'], ['egypt', 'egypt']]) {
  test(`the lobby courtyard for ${civ} against ${otherCiv} (screenshot for review)`, async ({ page }) => {
    await pick(page, civ, otherCiv);
    await page.goto('/');
    await expectWebGL(page);
    await page.waitForLoadState('networkidle');
    await test.info().attach(`courtyard-${civ}-${otherCiv}.png`, { body: await page.screenshot(), contentType: 'image/png' });
  });
}

test('two players hear both tracks, and moves never restart them', async ({ page }) => {
  await recordPlays(page);
  await pick(page, 'egypt', 'medieval');
  await page.goto('/');
  await expectWebGL(page);
  await page.getByRole('button', { name: 'Two players' }).click(); // the first gesture: the lobby's track starts
  await expect.poll(() => plays(page)).toEqual(['/audio/music-egypt.mp3']);
  await page.getByRole('button', { name: 'Start', exact: true }).click();
  // the Egyptian track keeps playing; Start adds the other army's
  await expect.poll(() => plays(page)).toEqual(['/audio/music-egypt.mp3', '/audio/music.mp3']);
  const started = (await plays(page)).length;
  for (const move of ['e4', 'e5', 'Nf3']) await typeMove(page, move);
  expect((await plays(page)).length, 'no track played again after a move').toBe(started);
});

test('against the computer only the player’s track is downloaded', async ({ page }) => {
  const seen = requests(page);
  await pick(page, 'egypt', 'medieval');
  await page.goto('/');
  await expectWebGL(page);
  await page.getByRole('button', { name: 'Play the computer' }).click();
  await page.getByRole('button', { name: 'Start', exact: true }).click();
  await typeMove(page, 'e4');
  await expect.poll(() => seen.models.filter((path) => !path.startsWith('/models/egypt/')).length, { timeout: 30_000 }).toBe(6);
  expect(new Set(seen.music)).toEqual(new Set(['/audio/music-egypt.mp3']));
});

test('an invite link asks for the army, then joins', async ({ page, browser }) => {
  test.slow(); // two software-rendered scenes at once
  const ann = requests(page);
  await pick(page, 'egypt', 'medieval');
  await page.goto('/');
  await page.getByRole('button', { name: 'Play online' }).click();
  await page.getByRole('button', { name: 'Create room' }).click();
  await page.waitForURL(/\?room=/);

  const bobContext = await browser.newContext({ storageState: '.auth/bob.json', reducedMotion: 'reduce' });
  const bob = await bobContext.newPage();
  const bobProblems = watch(bob);
  const bobSeen = requests(bob);
  await bob.goto(page.url());
  await expect(bob.getByRole('group', { name: 'Your army' })).toBeVisible();
  await bob.getByRole('group', { name: 'Your army' }).getByRole('button', { name: MEDIEVAL }).click();
  await bob.getByRole('button', { name: 'Join room' }).click();
  await expect(page.getByText('E2E Bob')).toBeVisible();
  await expect(bob.getByText('E2E Ann')).toBeVisible();

  for (const seen of [ann, bobSeen]) {
    await expect.poll(() => new Set(seen.models).size, { timeout: 60_000 }).toBe(12);
    expect(seen.failed).toEqual([]);
  }
  expect(new Set(ann.music)).toEqual(new Set(['/audio/music-egypt.mp3']));
  expect(new Set(bobSeen.music)).toEqual(new Set(['/audio/music.mp3']));
  expect(bobProblems).toEqual([]);
  await bobContext.close();
});
```

The labels ("Two players", "Play the computer", "Start", "Play online", "Create room", "Join room", "Your army", "Other army") and the settings key (`chess.settings`, `version: 0`) are the ones the app and `e2e/settings.spec.ts` use on 2026-11-30. If one has changed by then, fix the test, not the app.

- [ ] **Step 3: Run the end-to-end suite** (repository root, Node 22, ports free)

Run: `npm run e2e`
Expected: every test passes in Chromium, Firefox and WebKit. Open the HTML report (`npx playwright show-report e2e/playwright-report`) and look at the three courtyard screenshots: the seam's strip and pillars show only when the two civilizations differ, the two halves meet without a gap, and two halves of one civilization look whole.

- [ ] **Step 4: Run every check** (repository root)

Run: `npm test && npm run build && npm run size -w @chess/web`
Expected: all pass; no size over budget.

- [ ] **Step 5: The owner checks a real iPhone.** Ask the owner to run the dev server on the LAN (`npm run dev -w @chess/web -- -H 0.0.0.0`, the server as usual) and open it in Safari on an iPhone:
  1. two players, Egypt against Medieval: both tracks start after tapping Start;
  2. the music changes smoothly on each turn;
  3. mute, the music volume and pause work;
  4. lock the phone, unlock: the music carries on;
  5. an online game plays one track.

  Record the answers for the PR description. A refused second track is a known limit to note, not a blocker.

- [ ] **Step 6: Commit and ask before pushing**

```bash
git add e2e/civs.spec.ts e2e/online.spec.ts
git commit -m "test(e2e): two civilizations: pickers, courtyard, music and the invite link

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

With the owner's yes: `git push -u origin egypt-assets` and open a pull request to `main` titled "New Kingdom Egypt", with the renders, the courtyard screenshots, the close-up screenshots, the iPhone results, the command outputs, and the deploy note: **deploy the server before or with the web app**.
