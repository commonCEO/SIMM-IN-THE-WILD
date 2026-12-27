# NPC-001 Leina L005: the face nearer to the key art (Claude, 27 Dec 2026)

Review candidate. Seen in Godot 4.7.2 on this Linux machine only, not on the PC, not accepted by anyone. The original rig
GLB, the runtime files and the save are untouched. L005 takes the place of L004 as my proposal. The packet of L004 stays as it was.

An independent comparison of the key art scene with the painting on 27 December named the faces as one of the visible differences: brows too thin,
smile too narrow and too dark, lights in the eyes too large. L005 changes these four things and nothing else.

## What changed from L004

| L004 | L005 |
|---|---|
| brows 8 to 13 mm thick, dark brown | brows 11 to 17 mm thick, the brown of the hair |
| half width of the smile 45 mm | half width 52.5 mm, 5.5 mm higher, corners a little higher |
| dark line where the lips meet | softer line with rosy lips around it |
| two large white lights in each eye | the same two lights at 0.62 of the size and 0.70 of the strength |
| 5,265,552 bytes | 5,256,328 bytes |

Body, clothes, hair, hands, rig and actions come from the same script lines as in L004. What L004 changed from L003 stands in
`../leina_l004/L004_NOTES.md`.

## The points of the NPC brief

| Brief | L005 |
|---|---|
| Do not copy Simm's face, age or proportions | own head: narrower jaw, longer neck, smaller nose, freckles, brows of the hair colour. Only the way of building eyes, lids, smile and locks is Simm's |
| No light, shadow or blur baked into textures | the texture holds colour and soft dark in creases (see the open points). The light of the key art, with the shade on one leg, is a separate picture that the GLB does not use |
| Separate eye surfaces, lids, blink | `leina_eyes`, `leina_lids` with the blend shape `blink` |
| Keep bones, order, rest pose, actions, sockets | the same bytes and numbers, see below |
| No procedural leaf hair, mitten features, plastic skin or hidden defects at the back | looked at from the front, both sides, the back and from the camera of the game; see the review pictures |
| Height 1.50 m | 1.454 m at the crown of the head, 1.520 m with the ponytail |

## Face compared with Simm

Measured in the viewer of KEYART-001 from the front and from 39.8 degrees above, the angle of the camera on the PC.

| | Simm E002 | Leina L005 | Bronkings B004 |
|---|---|---|---|
| Eye white in the visible eye, from the front | none | none | none |
| Eye white, the most in four views from the front to 39.8 degrees above | none | none | none |
| Pupil as a share of the visible eye, from the front | 42 percent | 50 percent | 51 percent |
| Width of one eye against the width of the face at eye height, read off the picture | 17 percent | 17 percent | 19 percent |
| Middle of the pupil away from the middle of the eye, from the front (0 looks straight ahead) | 7 percent of the eye | 5 percent of the eye | 3 percent of the eye |
| Outer end of a brow against its inner end, from the front, in percent of its width | between 1 percent lower and 4 percent higher | 29 to 31 percent lower | 18 to 20 percent lower |
| The same from 39.8 degrees above | 12 to 22 percent higher | 3 to 5 percent lower | 3 to 8 percent higher |
| Smile at rest | closed, corners up | closed, corners up | closed, corners up |

## Where the key art and the approved sheet disagree

- Between the straps the key art reads as skin. The sheet shows a closed yellow shirt with a round neck. L005 follows the sheet.
- The gloves are golden in the key art and green on the sheet. L005 follows the key art.
- At the belt the key art shows a row of brown and green lumps, the sheet a plain belt with a square buckle. L005 has the belt with the buckle and
  four soft bags where the lumps are. In an earlier build the row was even and could be taken for a belt of cartridges, so it is gone.
- The far half of the hair, the straps, sleeves, trouser legs and boots differ from the near half, because the key art paints them so.
- The key art shows the ponytail from its side only. From the front I made it about 26 cm wide below the tie and
  38 cm where the loose tips are, so that it can be seen beside the head.

## How it was made

- `../../KEYART-001/tools/build_leina.py` with the kit `clay.py` and `eyes.py`: every part is a formula for the distance to its surface, the
  surface is meshed, thinned and unwrapped, each texel is painted from its place in 3D.
- No paid generator, no downloaded model, no upload.
- Build, about 13 minutes on four cores beside other work. Two builds after each other give the same file, byte for byte.
- The original rig is on the branch `codex/simm-art-handoff`. Its sha256 must be `32fe4f8ed7944d603cc0b550d7339fe5802409305a46ccd5e983b7e81a189011`:

```bash
git show origin/codex/simm-art-handoff:art_source/handoff/claude_production/NPC-001/input/leina_original_rig.glb > leina_original_rig.glb
python3 build_leina.py leina_original_rig.glb leina_l005_game.glb
```

- Skin weights are computed per part from the joints of the rest pose. Hair, brows, eyes and lids follow `head`, the ponytail follows
  `pony_base` and `pony_tip`, the lower lip and chin follow `jaw`.
- Each hand is one rigid shape on its hand bone, because the rig has no finger bones.

## Numbers (triangles and bounds are the same after a fresh import in Blender 3.6.23)

- `packet/leina_l005_game.glb`: 5,256,328 bytes, sha256 `13ab40cd5f440b171759fe26c71925be2f000f03fefd51678d272e51d698eef6`.
- `packet/leina_l005_game_key.png`: 1,394,676 bytes, sha256 `a2a91155d27560df7ed007cc300cd0ef83e457315e3f3498d117913a9d0f92f7`.
- 66,495 triangles: `leina_skinned_character` 64,519, `leina_eyes` 1,496, `leina_lids` 480 with the blend shape `blink`.
- One base colour picture of 2048 x 2048 and one of 512 x 256 for the eyes. No normal map, roughness is one number per material.
- 24 modelled parts are listed by name in `packet/MANIFEST.json` with their triangles. `packet.py write` stops when a part is listed
  twice, is empty, or when the sum differs from the file. `packet.py check` refuses a file that no longer matches, also the light picture.
- Metres, +Y up, +Z towards the front, origin on the ground between the feet.
- `uv_check.py`: 0.01 percent of the large picture is covered twice.
- At 93 of 33,772 vertices of the body the normal points against the surface. 88 of them are on the lips and in the mouth: there the
  surface takes the normals of the face without a mouth on purpose, so that a closed mouth does not look like a dent. The other 5 are in
  deep creases of the hair. I looked at these places and saw no hole.

```bash
python3 packet.py check leina_l005_game.glb MANIFEST.json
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

## How near it is to the key art

In the KEYART-001 scene, from the camera of the painting, the mean colour difference inside Leina's outline is 12.3 on a scale of 0 to 255.
It was 12.3 with L004 as well: the face is a small part of the figure. On the head alone it is 7.6. That number holds for one stance under my light on Linux, with the light picture below switched on.
It does not say that the user or Codex accepts the look.

## The light picture is optional

`packet/leina_l005_game_key.png` has the same layout as the texture and holds only how much lighter or darker the key art paints each place in this
one stance. `KEYART-001/people.gdshader` multiplies it when `light_on` is above 0. The game should not use it: it is right for one stance and one
direction of the sun. The viewer shows it with `--people=1 --key=1`, both together and without `--clay`. It looks for the name of the GLB with the
ending `_key.png`. `MANIFEST.json` lists the file under `extra_files`, and `packet.py check` refuses a packet in which it is missing or different.

## Things in the hands

Both hands are closed around a bar whose middle is at (0, -0.042, -0.002) from `hand_l_socket` and `hand_r_socket`, in metres. At rest the axes of
the sockets are those of the figure. The joints `hand_l` and `hand_r` are turned by 176.7 degrees at rest; as a child of a joint the same place is
(0, 0.1024, -0.0021).
The watering can and the flowers are files of their own (`../../KEYART-001/assets/watering_can.glb`, `daisies.glb`). `KEYART-001/layout.json`
holds the painted stance.

## Review pictures

Godot 4.7.2 Forward+ with a software Vulkan driver on Linux, made by `../../KEYART-001/tools/character_review.sh`. Colour pictures use the light
and the shader for people of KEYART-001 (`--people=1`), clay pictures do not.

- `review/reference_colour.jpg`, `review/reference_clay.jpg`: from the painting's direction, yaw -9 and pitch 11 in the viewer.
  Calculated from `KEYART-001/layout.json`, the camera of the scene sees the chest of Leina from -8.9 and 11.
- `review/alternate_colour.jpg`, `review/alternate_clay.jpg`: from behind.
- `review/comparison.jpg`: L004 left, L005 right, front and back.
- `review/faces.jpg`: columns eyes open, eyes shut, `talk` at 0.9 s; rows from the front, from the side, from 39.8 degrees above.

The picture beside the painting is not in the repository, because the painting stays on Codex's branch.

## Open points

- The texture still holds soft dark in creases and under edges. It has no direction. If the light on the PC already does this, two switches in
  `build_leina.py` take it out: `strength` per part for the baked occlusion (now 0.55 on head and hair, 0.70 on the ponytail, 1.0 on the rest), and
  `CONTACT` for the contact shades that are painted (the stem in the raised glove, under the flaps of the small bags, under the roll on the olive
  bag; now 1.0). Drawn lines such as seams and finger creases stay.
- In the plain actions the left glove reaches into the olive bag: up to 16 mm deep in the rest pose, in `idle` and in `talk`. With the turns of the
  arms in `KEYART-001/layout.json`, which the prototype GAME-008 uses too, there is no overlap: the gloves stay 56 mm or more away from bag, pocket
  and herbs.
- In `talk` the right hand passes the pocket at 10 mm (0.50 s) and the herbs in it at 20 mm (0.52 s) without touching them.
- The hair is one shape per lock. The painting has more loose hair at the ponytail and a lighter band on the crown.
- The boots have no laces. The sheet shows laces, the key art plain shafts.
- The far mouth corner ends in a short uneven line that shows only very close up.
- The blink needs code that drives the blend shape. `KEYART-001/viewer.gd` and `gameplay/GAME-008/demo/actor.gd` show how.
- Frame rate on the PC is not measured.

## Provenance and licence

Own work made by script for this project. The rig, the sockets and the two actions are those of the original file. The key art and the approved
sheet were the references and nothing of them is copied into a texture. The open licence question about generated meshes in
`coordination/claude_g001_licence_review.md` does not touch L005.

## Proposed next action

Codex imports the file natively beside Simm in the separate clearing that does not save, looks at `idle`, `talk`, the blink and both hands from
the camera of the game, and names the frame if the face still feels intimidating. The user decides about the face.
