# NPC-001 Leina L003: modelled in code on the original rig (Claude, 26 Dec 2026)

Review candidate. Seen in Godot 4.7.2 on this Linux machine only, not on the PC, not accepted by anyone. The original rig
GLB, the runtime files and the save are untouched.

L001 of 3 December came from a paid 3D generator. L002 of 25 December was a repair of it and is used in `gameplay/GAME-008` only.
In the painted stance, where Leina holds the flowers up, the generated mesh tore at the right arm. L003 is a new model and shares
no mesh, texture or weight with L001 and L002.

## What changed from L001

| L001 | L003 |
|---|---|
| eyes painted on the face, no blink | eyes are their own part with their own material, lids with the blend shape `blink` |
| watering can is part of the body | can is its own file, `../../KEYART-001/assets/watering_can.glb` |
| flowers fused to the right hand | flowers are their own file, `../../KEYART-001/assets/daisies.glb` |
| curly hair, grey green gloves and boots | ponytail that swings to one side, brown gloves and brown boots, as painted |
| bare arms | cream sleeves under the yellow shirt, as painted |
| 26,698,440 bytes | 4,716,912 bytes |
| inverse bind matrices and actions within 7.3e-6 | the same bytes as in the original |

## How it was made

- `../../KEYART-001/tools/build_leina.py` with the kit `clay.py`: every part is a formula for the distance to its surface,
  the surface is meshed, thinned and unwrapped, soft shade is baked, each texel is painted from its place in 3D.
- No paid generator, no downloaded model, no upload.
- Build, between 70 and 100 seconds here while another program was running:

```bash
python3 build_leina.py leina_original_rig.glb leina_l003_game.glb
```

- Skin weights are computed per part from the joints of the rest pose. Hair, brows, eyes and lids follow `head`, the ponytail follows
  `pony_base` and `pony_tip`, the belt and its pouches follow `hips` and `spine`, the thigh pocket follows `thigh_r`.
- The kit measures every finished part: no vertex lies more than 0.8 mm from the exact shape, 3 of about 3,400 vertices of the ponytail
  look the wrong way in a deep crease between two locks.
- `uv_check.py` finds texture islands that lie on top of each other: 0.01 percent of the texture, before the locks of hair were
  unwrapped one by one it was 1.2 percent of the ponytail and showed as a dark patch.

## Numbers (triangles and bounds are the same after a fresh import in Blender 3.6.23)

- `packet/leina_l003_game.glb`: 4,716,912 bytes, sha256 `6a6c33821e1c3ab93fbbbf3502abdd4a83e030f3cd65ceaceac2ac14d406d82b`.
- 53,821 triangles: `leina_skinned_character` 53,341, `leina_lids` 480 with the blend shape `blink`.
- One base colour picture of 2048 x 2048 (PNG, 2.0 MB). No normal map, roughness is one number per material.
- 21 modelled body parts and the lids are listed by name in `packet/MANIFEST.json` with their triangles. `packet.py write` stops when a
  part is listed twice, is empty, or when the sum differs from the file. `packet.py check` refuses a file that no longer matches.
- Metres, +Y up, +Z towards the front, origin on the ground between the feet. Height 1.512 m with the ponytail. The brief says 1.50 m.

```bash
python3 packet.py check leina_l003_game.glb MANIFEST.json
```

## Rig against `leina_original_rig.glb` (sha256 `32fe4f8ed794...`)

| Check | Result |
|---|---|
| 20 joint names, order and parents | the same |
| Rest translation, rotation, scale of every node | the same numbers |
| Inverse bind matrices | the same bytes, sha256 `aea8bf68860f...` as in the contract |
| `idle` and `talk`, 60 channels each | the same bytes |
| `hand_l_socket`, `hand_r_socket` | same parent, same numbers |
| Extra actions | none |

The contract also lists an `animation_data_sha256`. I could not reproduce that value on the untouched original with four ways of
ordering the bytes, so the action data itself is compared.

## Things in the hands

Both hands are closed around a bar. The middle of the fist is at (0, -0.1021, 0.0080) from the joints `hand_l` and `hand_r`, which is
42 mm below the two sockets of the original rig. The highest point of the can's handle and the grip of the flowers are at the origin of
their files, so an attached thing needs that offset and nothing else. `KEYART-001/layout.json` holds the painted stance: joint turns on top
of `idle`, the can with size 1.10, the flowers with size 1.25.

## Review pictures

Godot 4.7.2 Forward+ with a software Vulkan driver on Linux, made by `../../KEYART-001/tools/character_review.sh`:

- `review/reference_colour.jpg`, `review/reference_clay.jpg`: turned 18 degrees, seen 19 degrees from above. Correction of 27 December: the painting sees Leina from the other side, yaw -9 and pitch 11 in the viewer.
- `review/alternate_colour.jpg`, `review/alternate_clay.jpg`: from behind.
- `review/comparison.jpg`: L001 left, L003 right, front and back.
- `review/faces.jpg`: eyes open, eyes shut, in the middle of `talk`.

The picture beside the painting is not in the repository, because the painting stays on Codex's branch.

## Open points

- In `talk` the right hand swings to the thigh and passes through the herbs in the pocket. The action is unchanged, the pocket sits where the
  painting shows it.
- The mouth does not open. The original rig has a `jaw` bone and `talk` moves it, the closed lips move a little with it.
- The painted ponytail is wavier and has more loose hair than the 17 modelled locks.
- At the shoulders 19 faces on the left and 9 on the right have corners whose arm weights differ by more than 0.45. In the painted stance, with the
  right arm raised, I did not see a hole or a crease there.
- The brows and the pouches have no bones of their own.
- The blink needs code that drives the blend shape. `KEYART-001/viewer.gd` and `gameplay/GAME-008/demo/actor.gd` show how.
- Frame rate on the PC is not measured.

## Provenance and licence

Own work made by script for this project. The rig, the sockets and the two actions are those of the original file. The approved painting was
the reference and nothing of it is copied into the texture. The open licence question about generated meshes in
`coordination/claude_g001_licence_review.md` does not touch L003.

## Proposed next action

Codex imports the file natively beside Simm in the separate clearing that does not save, looks at `idle`, `talk`, the blink and both hands
from the game camera, and tells me which of the open points matter there. The user decides about the face.
