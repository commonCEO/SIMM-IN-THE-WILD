# NPC-001 Bronkings B004: the face nearer to the key art (Claude, 27 Dec 2026)

Review candidate. Seen in Godot 4.7.2 on this Linux machine only, not on the PC, not accepted by anyone. The original rig
GLB, the runtime files and the save are untouched. B004 takes the place of B003 as my proposal. The packet of B003 stays as it was.

An independent comparison of the key art scene with the painting on 27 December named the faces as one of the visible differences: brows too thin,
eyes too low, smile too narrow, ears too pale. B004 changes these things and nothing else. The user's sentence of 26 December stays the measure
for every change: "the new blacksmith looks menacing, bro...wtf :D".

## What changed from B003

| B003 | B004 |
|---|---|
| brows 12 to 15 mm thick, outer end falling | brows 18 to 20 mm thick, flatter, outer end falling less |
| eyes at 1.5655 m | eyes 7.5 mm higher |
| half width of the smile 63 mm | half width 74.5 mm with higher corners |
| dark line where the lips meet | softer line with rosy lips around it, a little redder where the smile meets the cheeks |
| inner ears pale red | inner ears red as painted |
| two large white lights in each eye | the same two lights at 0.62 of the size and 0.70 of the strength |
| 4,417,912 bytes | 4,409,720 bytes |

Body, clothes, tools, hammer, rig and actions come from the same script lines as in B003. What B003 changed from B002 stands in
`../bronkings_b003/B003_NOTES.md`.

## The points of the NPC brief

| Brief | B004 |
|---|---|
| Friendly adult face, broader build, no beard, no helmet | broad build, bald, no beard, red cheeks, closed smile |
| No light, shadow or blur baked into textures | the texture holds colour and soft dark in creases (see the open points). The light of the key art is a separate picture that the GLB does not use |
| Separate eye surfaces, lids, blink | `bronkings_eyes`, `bronkings_lids` with the blend shape `blink` |
| Keep bones, order, rest pose, actions, sockets | the same bytes and numbers, see below |
| No mitten features, plastic skin or hidden defects at the back | looked at from the front, both sides, the back and from the camera of the game; see the review pictures |
| Height 1.75 m | 1.781 m, because the key art shows a high skull |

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

From above, the outer end of a brow rises, because it lies further back on a round forehead. The outer ends of B004 fall less than those of
B003, so from above they stand 3 to 8 percent higher than the inner ends. Simm, the style reference, has 12 to 22 percent there. I looked at the
face from the camera of the game at rest, in `talk`, with shut eyes and at night: it smiles in all of them.

## How it was made

- `../../KEYART-001/tools/build_bronkings.py` with the kit `clay.py` and `eyes.py`: every part is a formula for the distance to its surface, the
  surface is meshed, thinned and unwrapped, each texel is painted from its place in 3D.
- No paid generator, no downloaded model, no upload.
- Build, about 13 minutes on four cores beside other work. Two builds after each other give the same file, byte for byte.
- The original rig is on the branch `codex/simm-art-handoff`. Its sha256 must be `2b50f016e464b6a6f031863fdd32dfe31bccab724ed0a95c164d63f2ab948bd3`:

```bash
git show origin/codex/simm-art-handoff:art_source/handoff/claude_production/NPC-001/input/bronkings_original_rig.glb > bronkings_original_rig.glb
python3 build_bronkings.py bronkings_original_rig.glb bronkings_b004_game.glb
```

- Skin weights are computed per part from the joints of the rest pose. The hammer is bound to `hand_r`, eyes, lids and brows to `head`, the lower
  lip and chin follow `jaw`. Each hand is one rigid shape on its hand bone, because the rig has no finger bones.

## Numbers (triangles and bounds are the same after a fresh import in Blender 3.6.23)

- `packet/bronkings_b004_game.glb`: 4,409,720 bytes, sha256 `f01f381a6872832eb1b90bb222ab76c92eee65b43c4fa53b42cb44d7dd59e2c4`.
- `packet/bronkings_b004_game_key.png`: 1,178,210 bytes, sha256 `0302ef4bf894197ac481021bca201ffdea5ca93b88e74ff4f44ec605d66d9163`.
- 62,762 triangles: `bronkings_skinned_character` 60,786, `bronkings_eyes` 1,496, `bronkings_lids` 480 with the blend shape `blink`.
- One base colour picture of 2048 x 2048 and one of 512 x 256 for the eyes. No normal map, roughness is one number per material.
- 24 modelled parts are listed by name in `packet/MANIFEST.json` with their triangles. `packet.py write` stops when a part is listed
  twice, is empty, or when the sum differs from the file. `packet.py check` refuses a file that no longer matches, also the light picture.
- Metres, +Y up, +Z towards the front, origin on the ground between the feet.
- `uv_check.py`: 0.06 percent of the large picture is covered twice.
- At 147 of 32,027 vertices of the body the normal points against the surface. All of them are on the lips and in the mouth: there the
  surface takes the normals of the face without a mouth on purpose, so that a closed mouth does not look like a dent.

```bash
python3 packet.py check bronkings_b004_game.glb MANIFEST.json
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
ordering the bytes, so the action data itself is compared.

## How near it is to the key art

In the KEYART-001 scene, from the camera of the painting, the mean colour difference inside the outline of Bronkings is 10.3 on a scale of 0
to 255. It was 10.0 with B003 on 26 December, under another state of the scene light. On the head alone it is 9.5. That number holds for one stance under my light on Linux, with the light picture below switched on.
It does not say that the user or Codex accepts the look.

## The light picture is optional

`packet/bronkings_b004_game_key.png` has the same layout as the texture and holds only how much lighter or darker the key art paints each place in
this one stance. `KEYART-001/people.gdshader` multiplies it when `light_on` is above 0. The game should not use it: it is right for one stance and
one direction of the sun. The viewer shows it with `--people=1 --key=1`, both together and without `--clay`. It looks for the name of the GLB with
the ending `_key.png`. `MANIFEST.json` lists the file under `extra_files`, and `packet.py check` refuses a packet in which it is missing or
different.

## Review pictures

Godot 4.7.2 Forward+ with a software Vulkan driver on Linux, made by `../../KEYART-001/tools/character_review.sh`. Colour pictures use the light
and the shader for people of KEYART-001 (`--people=1`), clay pictures do not.

- `review/reference_colour.jpg`, `review/reference_clay.jpg`: from the painting's direction, yaw -29 and pitch 16 in the
  viewer. Calculated from `KEYART-001/layout.json`, the camera of the scene sees the chest of Bronkings from -29.4 and 16.
- `review/alternate_colour.jpg`, `review/alternate_clay.jpg`: from behind.
- `review/comparison.jpg`: B003 left, B004 right, front and back.
- `review/faces.jpg`: columns eyes open, eyes shut, `talk` at 0.9 s; rows from the front, from the side, from 39.8 degrees above.

The picture beside the painting is not in the repository, because the painting stays on Codex's branch.

## Open points

- The painted arms are longer than the rig's, the left one by about 0.16 m and the right one by about 0.11 m. In the painted stance the fists hang
  5 to 7 pixels higher than painted, at a picture width of 2048.
- The middle of the right fist and the hammer lie 4 cm below the socket `hand_r_socket`. The socket itself is unchanged and lies inside the hand.
- The texture still holds soft dark in creases and under edges. It has no direction. If the light on the PC already does this, two switches in
  `build_bronkings.py` take it out: `strength` per part for the baked occlusion (now 0.55 on head, brows and arms, 1.0 on clothes and leather), and
  `CONTACT` for the contact shades that are painted (behind the tools, below the pocket, under its folded edge, in the gap of the left thumb; now
  1.0). Drawn lines such as seams and finger creases stay.
- In the plain actions the left hand reaches into the clothes: up to 12 mm into the edge of the apron in the rest pose and in `idle`; in `talk` up to
  18 mm into the leaf at 0.6 s, 22 mm into the pocket at 1.2 s and 13 mm into the apron at 1.4 s. With the turns of the arms in
  `KEYART-001/layout.json`, which the prototype GAME-008 uses too, there is no overlap and the smallest gap is 32 mm.
- From 39.8 degrees above and 20 degrees from the side the far brow slants towards the nose, as it did in B003. In the playable scene, by day
  and at night, Bronkings stood the other way round and the brows looked kind.
- The nose is smaller than in the key art on purpose, after Simm and the approved sheet.
- The apron and its tools have no bones of their own and move with the hips and the chest.
- The lower end of the hammer handle lies in front of the apron and touches its side edge and one arm of the pliers in the rest pose.
- The blink needs code that drives the blend shape. `KEYART-001/viewer.gd` and `gameplay/GAME-008/demo/actor.gd` show how.
- Frame rate on the PC is not measured.

## Provenance and licence

Own work made by script for this project. The rig, the sockets and the two actions are those of the original file. The key art and the approved
sheet were the references and nothing of them is copied into a texture.

## Proposed next action

Codex imports the file natively beside Simm in the separate clearing that does not save, looks at `idle`, `talk`, the blink and the hammer from the
camera of the game, compares it with its own reversible Bronkings of 18 December, and names the frame if the face still feels intimidating. The
user decides about the face.
