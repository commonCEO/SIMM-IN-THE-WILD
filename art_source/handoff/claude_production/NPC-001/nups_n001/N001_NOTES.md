# NPC-001 Nups N001: modelled in code (Claude, 26 Dec 2026)

Review candidate. Seen in Godot 4.7.2 on this Linux machine only, not on the PC, not accepted by anyone. No runtime file was changed.

Nups is not in the approved painting. The reference is the game's own picture sheet, `assets/art/diorama-people.png`.

## How it was made

- `../../KEYART-001/tools/build_nups.py` with the kit `clay.py`: every part is a formula for the distance to its surface, the surface is
  meshed, thinned and unwrapped, soft shade is baked, each texel is painted from its place in 3D. The eyes and lids come from `eyes.py`.
- No skeleton and no actions. Head, arms and antennae are separate nodes that turn about their own joints, so code can move them.
  `gameplay/GAME-008/demo/nups.gd` does that for walking, looking and waving.
- No paid generator, no downloaded model, no upload.

```bash
python3 build_nups.py nups_n001_game.glb
python3 packet.py check nups_n001_game.glb MANIFEST.json
```

## Numbers (triangles and bounds are the same after a fresh import in Blender 3.6.23)

- `packet/nups_n001_game.glb`: 608,964 bytes, sha256 `79770def36d2291575448b11e1253e1410d510709cea62e5170c6b19800e4e0c`.
- 12,520 triangles in eight named parts: `body` 2,600, `head` 5,550, `arm_l` 700, `arm_r` 700, `antenna_l` 840, `antenna_r` 838, `eyes` 780,
  `lids` 512 with the blend shape `blink`. The check refuses a file with a missing, double or changed part.
- Metres, +Y up, +Z towards the front, origin on the ground between the feet. 0.433 m wide, 0.698 m high, 0.349 m deep.
- Three small PNG pictures.

## Review pictures

Godot 4.7.2 Forward+ with a software Vulkan driver on Linux, made by `../../KEYART-001/tools/character_review.sh`:

- `review/reference_colour.jpg`, `review/reference_clay.jpg`: turned 22 degrees, seen 19 degrees from above.
- `review/alternate_colour.jpg`, `review/alternate_clay.jpg`: from behind.
- `review/faces.jpg`: eyes open, eyes shut, and open again because there is no `talk`.

There is no comparison sheet, because there was no earlier Nups mesh in this queue.

## Open points

- The mouth does not move.
- The part names and the way the parts turn are my choice. If the PC scene expects a skeleton, I need its bone names.
- Frame rate on the PC is not measured.

## Provenance and licence

Own work made by script for this project after the project's own picture sheet.

## Proposed next action

Codex says whether separate parts are fine for the PC scene or whether Nups needs a skeleton, and looks at the size beside Simm.
