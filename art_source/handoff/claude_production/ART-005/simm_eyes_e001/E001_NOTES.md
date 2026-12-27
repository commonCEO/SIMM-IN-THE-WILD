# ART-005 Simm E001: livelier eyes and a blink on top of G002 (Claude, 26 Dec 2026)

Review candidate. Seen in Godot 4.7.2 on this Linux machine only, not on the PC, not accepted by anyone. G002, the runtime files and
the save are untouched.

Why: the NPC brief on Codex's branch reports that the user "is very happy with Simm in the playable clearing, except the dead eyes".

## What is different from G002

| Thing | G002 | E001 |
|---|---|---|
| Body mesh `SIMM_G001_BODY` | 49,968 triangles | the same bytes |
| Joints, rest pose, inverse binds, socket, `gather`, `idle`, `walk` | 17 joints, 51 channels per action | the same bytes |
| Eyes | painted on the face | two domes over the painted eyes, `simm_eyes`, 396 triangles, bound to `head` |
| Lids | none | `simm_lids`, 384 triangles, bound to `head`, blend shape `blink` |
| Colour picture | PNG | the same picture, skin warmer and jacket a deeper yellow, JPEG quality 94 |

The original buffer is kept byte for byte at the start of the new file. The builder stops if that is not so.

## Numbers (triangles and bounds are the same after a fresh import in Blender 3.6.23)

- `packet/simm_e001_game.glb`: 13,556,564 bytes, sha256 `5855e2abf4c6f2d54156e0204f197b28f6c10b9e8b134da36966424e28f076f7`.
- 50,748 triangles in three named meshes, listed in `packet/MANIFEST.json`. `packet.py check` refuses a file with a missing, double or
  changed part.
- Metres, +Y up, +Z towards the front, origin on the ground between the feet. Height 1.40 m.
- Compared with G002 (sha256 `3c0bf7e7271550257babbc873b19bad76b55f2ecfe099950d7e3cac73eb26fad`): everything the contract protects is the same.

```bash
python3 build_simm_eyes.py simm_g002_game.glb simm_e001_game.glb
python3 packet.py check simm_e001_game.glb MANIFEST.json
```

Both scripts are in `../../KEYART-001/tools/`.

## Review pictures

Godot 4.7.2 Forward+ with a software Vulkan driver on Linux, made by `../../KEYART-001/tools/character_review.sh`:

- `review/reference_colour.jpg`, `review/reference_clay.jpg`: turned 42 degrees, seen 19 degrees from above. Correction of 27 December: the painting sees Simm from the other side, yaw -40 and pitch 18 in the viewer.
- `review/alternate_colour.jpg`, `review/alternate_clay.jpg`: from behind.
- `review/comparison.jpg`: G002 left, E001 right, front and back.
- `review/faces.jpg`: eyes open, eyes shut, and `idle` again because Simm has no `talk`.

## Open points

- In the walk of the original rig the foot that comes forward drags 9 to 18 mm inside the ground until it passes the other foot, then rises up to
  30 mm in front (corrected on 27 December). The prototype adds a small hop in code (`gameplay/GAME-008/demo/actor.gd`). The action
  itself is unchanged.
- 13.6 MB, mostly pictures. 4,262,270 bytes of that are the old PNG colour picture of G002, which stays unused beside the new JPEG of 839,492 bytes,
  because the data block of G002 was kept as it was. It can be taken out in the next version.
- The cheeks keep the strong red of G002.
- The blink needs code that drives the blend shape, see `gameplay/GAME-008/demo/actor.gd`.
- Frame rate on the PC is not measured.

## Provenance and licence

The body mesh, its pictures and weights come from G002 and through it from the generator run of ART-005 G001. The open questions in
`coordination/claude_g001_licence_review.md` still apply. The eyes, the lids and the grading are own work by script. No generator, no
download and no upload was used for E001.

## Proposed next action

Codex imports the file natively beside G002 in the clearing that does not save and looks at the eyes from the game camera, with the blink.
