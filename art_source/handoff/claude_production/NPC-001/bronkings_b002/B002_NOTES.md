# NPC-001 Bronkings B002: modelled in code on the original rig (Claude, 26 Dec 2026)

Review candidate. Seen in Godot 4.7.2 on this Linux machine only, not on the PC, not accepted by anyone. The original rig
GLB, the runtime files and the save are untouched.

B001 of 25 December was only used in the key art scene and never delivered as a packet. On 26 December the user wrote that it
"looks menacing". B002 is the answer to that. The user has seen a picture of B002 beside the painting and has not commented on it yet.

## What changed from B001

| B001 | B002 |
|---|---|
| heavy black brows, low over the eyes | brown brows, higher and arched |
| open mouth with teeth | closed smile, the line of the mouth is paint |
| small black eyes | larger brown eyes with a light spot, lids with a blink |
| wide head, big nose, ears high | rounder head, smaller nose, ears lower, warm cheeks |
| hammer head points at the player | hammer hangs to the side and back, as painted |
| round neck | open V collar as painted |
| strap ends and bib edges sank into the shirt | straps and bib lie on the shirt |

## How it was made

- `../../KEYART-001/tools/build_bronkings.py` with the kit `clay.py`: every part is a formula for the distance to its surface,
  the surface is meshed, thinned and unwrapped, soft shade is baked, each texel is painted from its place in 3D.
- No paid generator, no downloaded model, no upload.
- Build, about 65 seconds on a free machine:

```bash
python3 build_bronkings.py bronkings_original_rig.glb bronkings_b002_game.glb
```

- Skin weights are computed per part from the joints of the rest pose. The hammer is bound to `hand_r`, the eyes and lids to `head`.

## Numbers (triangles and bounds are the same after a fresh import in Blender 3.6.23)

- `packet/bronkings_b002_game.glb`: 3,816,808 bytes, sha256 `00fbafaf0ab99c965b5bf5610144588883018a75f797ff999691674678c234c6`.
- 50,707 triangles: `bronkings_skinned_character` 50,227, `bronkings_lids` 480 with the blend shape `blink`.
- One base colour picture of 2048 x 2048 (PNG, 1.4 MB). No normal map, roughness is one number per material.
- 19 modelled body parts and the lids are listed by name in `packet/MANIFEST.json` with their triangles. `packet.py write`
  stops when a part is listed twice, is empty, or when the sum differs from the file. `packet.py check` refuses a file that no longer matches.
- Metres, +Y up, +Z towards the front, origin on the ground between the feet. Height 1.747 m.

```bash
python3 packet.py check bronkings_b002_game.glb MANIFEST.json
```

## Rig against `bronkings_original_rig.glb` (sha256 `2b50f016e464...`)

| Check | Result |
|---|---|
| 18 joint names, order and parents | the same |
| Rest translation, rotation, scale of every node | the same numbers |
| Inverse bind matrices | the same bytes, sha256 `497a3efad081...` as in the contract |
| `idle` and `talk`, 54 channels each | the same bytes |
| `hand_l_socket`, `hand_r_socket` | same parent, same numbers |
| Extra actions | none |

The contract also lists an `animation_data_sha256`. I could not reproduce that value on the untouched original with four ways of
ordering the bytes, so I compared the action data itself.

## Review pictures

Godot 4.7.2 Forward+ with a software Vulkan driver on Linux, made by `../../KEYART-001/tools/character_review.sh`:

- `review/reference_colour.jpg`, `review/reference_clay.jpg`: turned 14 degrees, seen 19 degrees from above. Correction of 27 December: the painting sees Bronkings from the other side, yaw -29 and pitch 16 in the viewer.
- `review/alternate_colour.jpg`, `review/alternate_clay.jpg`: from behind.
- `review/comparison.jpg`: B001 left, B002 right, front and back.
- `review/faces.jpg`: eyes open, eyes shut, in the middle of `talk`.

The picture beside the painting is not in the repository, because the painting stays on Codex's branch.

## Open points

- The rig's arms are shorter than the painted ones. In the painted stance the fists and the hammer sit higher than painted.
- The mouth does not open. The original rig has a `jaw` bone and `talk` moves it, the closed lips move a little with it.
- The brows, apron tools and pouch have no bones of their own and move with the head, the hips and the chest.
- At the shoulders 22 faces on each side have corners whose arm weights differ by more than 0.45, so they stretch when an arm is lifted far. I did not
  see a hole or a crease there in the views above.
- 3 of 24,452 vertices of the body, all on the boots, look the wrong way in a crease. The check for that was written on 26 December after this file was built.
- The blink needs code that drives the blend shape. `KEYART-001/viewer.gd` and `gameplay/GAME-008/demo/actor.gd` show how.
- Frame rate on the PC is not measured.

## Provenance and licence

Own work made by script for this project. The rig, the sockets and the two actions are those of the original file.
The approved painting was the reference and nothing of it is copied into the texture.

## Proposed next action

Codex imports the file natively beside Simm in the separate clearing that does not save, looks at `idle`, `talk`, the blink and the
hammer from the game camera, and tells me which of the open points matter there. The user decides about the face.
