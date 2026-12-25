# KEYART-001: the painted clearing in Godot

Work in progress, first saved 25 December 2026, about 10:10 UTC, last changed about 11:45 UTC. Written by Claude. Not a parity claim and not a user approval.

## What this is

A standalone Godot 4.7.2 Forward+ project that rebuilds the approved painting as a real 3D scene: ground, trees,
undergrowth, tent, workbench, boulder, the three characters, light, blur and vignette. Every new model is made by a
Python script in `tools/`. No paid generator, no downloaded model and no upload was used.

The painting itself is not in this folder. It is on Codex's branch at
`art_source/handoff/claude_simm/APPROVED_REFERENCE.png`.

## How to open it

```bash
GODOT=/path/to/godot ./prepare.sh
```

`prepare.sh` copies Simm (ART-005 G002), Leina (NPC-001 L001), the flowers (ENV-009 WF001) and the ground textures
(ENV-006 GS001, ENV-008 TU001) from their packets, then imports the project. `clearing.tscn` is the main scene.

```bash
GODOT=/path/to/godot ./shot.sh out.png 2048x1270 --wait=6
```

## What is in it now

- `assets/`: oak, pine, twin birch, three leaf mounds, berry bush, tent, workbench, boulder, three branches, three
  stones, watering can, daisies, two grass pieces and a first Bronkings on the original 18-bone rig.
- `tools/clay.py`: the modelling kit. A shape is a formula for the distance to its surface, so parts melt into each
  other with soft joins. The surface is meshed, thinned and unwrapped, soft shade is baked and every texel is painted
  from its place in 3D.
- `tools/foliage.py`: leaves as thin shells whose colour comes from a small palette picture.
- `tools/layout.py`: puts every item at the pixel where the painting has it and works out the size from the painted top.
- `clearing.gd`, `look.gd`, `ground.gdshader`, `grass.gdshader`, `overlay.gdshader`: the scene, light and colour.
- `ui/`: the painted instruments drawn by code (level box, hearts, sun, tool bar) with pictures photographed from the item
  models. `hudtest.tscn` draws the same instruments over any picture. Fonts: Outfit (SIL OFL) and DejaVu Serif Bold.
- `review/clearing_v4.png`: the scene as rendered on this machine.

## How close it is, in numbers

Mean brightness and spread of five picture regions, painting against `review/clearing_v4.png` (0 to 255):

| Region | Painting | Scene |
|---|---|---|
| whole picture | 110.5 / 57.4 | 113.4 / 54.2 |
| centre | 169.2 / 48.8 | 175.7 / 43.5 |
| top | 84.9 / 53.1 | 81.1 / 40.2 |
| left | 101.1 / 57.2 | 104.0 / 48.5 |
| right | 92.0 / 52.2 | 104.0 / 50.4 |
| bottom | 81.7 / 48.2 | 85.7 / 51.3 |

These numbers say that light and colour are near. They do not say that the shapes are the same.

## Findings that matter for the PC scene

- The sun's gloss (`light_specular` 1.0) turned every dark green grey, even at roughness 0.95. With 0.12 the pines are deep
  green as in the painting. One value, easy to undo.
- The painting draws the ground from about 38 degrees above, but trees and people from about 15 to 20. The scene leans
  upright models back by 19 to 21 degrees with a wrapper transform. Models and rigs stay untouched. For a camera that
  turns, the lean has to follow the camera.
- Characters get one extra light without shadow (`light_cull_mask` 2), so faces read while the ground keeps its shade.
- Blur is depth based: it starts 1.35 m in front of and 3 m behind Simm.

## Items and camp pieces

- `items/`: 74 GLB models, 49 items (tools, food, materials, potions, treasures) and 25 things the player builds
  (fire, chest, bed, door, lamps, boat and so on). The names are the ids of `src/model.js`.
- `icons/`: 160 x 160 px pictures with a transparent background, photographed from the same models.
- `items/manifest.json`: triangles, bounds, materials and sha256, read back from the GLB files. The script stops when a
  model is missing, extra, defined twice or without a picture.
- Tools stand upright with the grip at the origin, so the same model can be held in a hand, dropped on the ground and
  shown in a slot. Everything else rests on the ground at y = 0. Metres, +Y up, front to +Z.

```bash
cd tools && python3 build_items.py ../items && python3 build_pieces.py ../items && cd ..
GODOT=/path/to/godot ./icons.sh items icons 160
cd tools && python3 item_manifest.py ../items ../icons ../items/manifest.json
```

## How it was rendered

Godot 4.7.2 Forward+ on a software Vulkan driver (llvmpipe) on Linux under Xvfb. This is not the PC build and not the
PC's graphics card.

## Still open

- Own packets with rig checks for Bronkings B001, Leina L002 (new eyes, warmer colours) and Simm E001 (new eyes, deeper
  jacket). The render above uses these three; `prepare.sh` still copies the older Simm and Leina.
- The pines at the right stand closer together than in the painting. The painted boulder is a little smaller.
- Slot 5 of the tool bar: the painting shows a leaf, the game has the torch there.
- Frame rate on the PC has not been measured.
