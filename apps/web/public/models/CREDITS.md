# 3D model credits

The upgraded stylized pieces are built from the high-quality modular asset library by Kay Lousberg (KayKit Adventurers 2.0 & Character Animations 1.1, CC0: https://kaylousberg.itch.io/kaykit-adventurers), customized, rigged, and optimized for real-time WebGL rendering:

| File | Piece | Base & Styling |
|---|---|---|
| `pawn-5.glb` | pawn: footman | KayKit Knight base with round shield and spear |
| `rook-4.glb` | rook: heavy warden | KayKit Knight with great helm, large tower shield, and flanged spiked mace |
| `bishop-5.glb` | bishop: cleric | KayKit Mage with hooded robe, beard, crystal holy staff, and magic casting |
| `knight-4.glb` | knight: mounted rider | Armored knight seated astride a caparisoned warhorse with tournament lance |
| `queen-4.glb` | queen | KayKit Rogue base with royal cape, golden crown, and celestial sceptre |
| `king-5.glb` | king | Armored monarch with royal cape, majestic crown, and two-handed greatsword |

From `apps/web`:

```bash
npm run models -- assets-src/living/<piece>.glb public/models/<piece>-<n>.glb
```

`npm run models` is `gltf-transform optimize --compress meshopt --texture-compress webp --texture-size 512 --instance false` (@gltf-transform/cli 4.5.1).

A changed model takes the next number: browsers cache `/models/*` for a year. Earlier numbers are not reused:
`pawn-1` to `pawn-4`, `knight-1` to `knight-3`, `bishop-1` to `bishop-4`, `rook-1` to `rook-3`, `queen-1` to `queen-3`, `king-1` to `king-4` were stand-ins, earlier procedural meshes, or living pieces that shipped before.
