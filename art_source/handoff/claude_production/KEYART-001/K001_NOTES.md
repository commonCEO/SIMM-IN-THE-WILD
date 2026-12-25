# KEYART-001: the painted clearing in Godot

Work in progress, first saved 25 December 2026, about 10:10 UTC. Written by Claude. Not a parity claim and not a user approval.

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
- `review/clearing_v2.png`: the scene as rendered on this machine.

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

- Bronkings: wider smile, livelier eyes, larger hammer, 50,000 triangles, rig checks, own packet.
- Simm's and Leina's eyes, the painted stances, the HUD.
- Frame rate on the PC has not been measured.
