# 3D model credits

The upgraded stylized pieces are built from the high-quality modular asset library by Kay Lousberg (KayKit Adventurers 2.0 & Character Animations 1.1, CC0: https://kaylousberg.itch.io/kaykit-adventurers), customized, rigged, and optimized for real-time WebGL rendering:

| File | Piece | Base & Styling |
|---|---|---|
| `pawn-5.glb` | pawn: footman | KayKit Knight base with round shield and spear |
| `rook-4.glb` | rook: heavy warden | KayKit Knight with great helm, large tower shield, and flanged spiked mace |
| `bishop-6.glb` | bishop: cleric | KayKit Mage with hooded robe, beard, crystal holy staff, and magic casting |
| `knight-5.glb` | knight: mounted rider | Armored knight seated astride a caparisoned warhorse with tournament lance |
| `queen-5.glb` | queen | KayKit Rogue base with royal cape, golden crown, and celestial sceptre |
| `king-6.glb` | king | Armored monarch with royal cape, majestic crown, and two-handed greatsword |

Each is built by `scripts/blender/build_kaykit_<piece>.py` from the KayKit packs in `assets-src/` (not in git), then
optimized. From `apps/web`:

```bash
"${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" --background --factory-startup --python-exit-code 1 --python scripts/blender/build_kaykit_<piece>.py
npm run models -- assets-src/living/<piece>-upgraded.glb public/models/<piece>-<n>.glb
```

`npm run models` is `gltf-transform optimize --compress meshopt --texture-compress webp --texture-size 512 --instance false` (@gltf-transform/cli 4.5.1).

A changed model takes the next number: browsers cache `/models/*` for a year. Earlier numbers are not reused:
`pawn-1` to `pawn-4`, `knight-1` to `knight-4`, `bishop-1` to `bishop-5`, `rook-1` to `rook-3`, `queen-1` to `queen-4`, `king-1` to `king-5` were stand-ins, earlier procedural meshes, or living pieces that shipped before.

## `egypt/`: New Kingdom Egypt

`egypt/{pawn,knight,bishop,rook,queen,king}-1.glb` are built by `scripts/blender/build_egypt_<piece>.py` on
`scripts/blender/heroic.py`. The human bodies and the sphinx's face come from MPFB 2 (MakeHuman for Blender, whose
exported characters are CC0: https://static.makehumancommunity.org/about/license.html). Every other mesh, the
four-legged rigs and all the clips are made by these scripts. Blender 5.3 with the MPFB extension; from `apps/web`:

```bash
npm run egypt <piece>
npm run models -- assets-src/egypt/<piece>.glb public/models/egypt/<piece>-<n>.glb
```

## `daiviet/`: Đại Việt under the Trần

`daiviet/{pawn,knight,bishop,rook,queen,king}-1.glb` are built by `scripts/blender/build_daiviet_<piece>.py` on
`scripts/blender/heroic.py`. The human bodies come from MPFB 2 (MakeHuman for Blender, whose exported characters are
CC0: https://static.makehumancommunity.org/about/license.html). Every other mesh, the elephant's and the horse's
rigs and all the clips are made by these scripts. Blender 5.3 with the MPFB extension; from `apps/web`:

```bash
npm run daiviet <piece>
npm run models -- assets-src/daiviet/<piece>.glb public/models/daiviet/<piece>-<n>.glb
```

## `china/`: Qin–Han China

`china/{pawn,knight,bishop,rook,queen,king}-1.glb` are built by `scripts/blender/build_china_<piece>.py` on
`scripts/blender/heroic.py`; `china/statue-1.glb`, the pawn standing in bare clay for the courtyard's terracotta
ranks, is written by the pawn's build. The human bodies come from MPFB 2 (MakeHuman for Blender, whose exported
characters are CC0: https://static.makehumancommunity.org/about/license.html). Every other mesh, the horses' rigs and
all the clips are made by these scripts. Blender 5.3 with the MPFB extension; from `apps/web`:

```bash
npm run china <piece>
npm run models -- assets-src/china/<piece>.glb public/models/china/<piece>-<n>.glb
```
