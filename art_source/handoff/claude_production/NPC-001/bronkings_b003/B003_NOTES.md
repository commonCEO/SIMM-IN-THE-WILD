# NPC-001 Bronkings B003: rebuilt after the key art, face in the style of Simm (Claude, 26 Dec 2026, corrected 27 Dec 2026)

Review candidate. Seen in Godot 4.7.2 on this Linux machine only, not on the PC, not accepted by anyone. The original rig
GLB, the runtime files and the save are untouched. B003 takes the place of B002 as my proposal. The packet of B002 stays as it was.

Three messages of the user from 26 December led to B003: "the new blacksmith looks menacing, bro...wtf :D", "NPC art parity is still kinda shit.
not sure how to fix it, either" and "check git as well, gpt left u some notes on character design". Codex's note `392c36d` names Simm as the style
reference and asks to compare the resting smile, the eye white, the gaze and the brows with Simm.

Corrected on 27 December after an independent check of the packet: the GLB and the light picture are the same bytes as before. The light picture has
the name that the viewer expects, and the manifest lists it. The two reference pictures show the figure from the side from which the painting sees it.

## What changed from B002

| B002 | B003 |
|---|---|
| outline and stance set by eye | outline, stance and colours measured in the key art and compared pixel by pixel |
| small eyes with white | the eye construction of Simm: a dome, the iris fills the visible eye, one large light at the upper left, a small one at the lower right |
| arched brows | thick soft brows, nearly level as on the approved sheet, with the outer end falling, set so that they also look friendly from the camera of the game |
| pale smile without a line | broad jaw as on the sheet, a clear closed smile with raised corners |
| smile painted on, mouth stays shut | mouth modelled open and closed at rest, `jaw` opens it in `talk`, dark red inside with a tongue, no teeth |
| closed mittens | both hands have four fingers and a thumb; the left one is a relaxed fist, the right one holds the hammer |
| apron, pocket and tools simplified | apron with stitches, straps with buckles that cross on the back, a pocket with a folded edge and five wooden pegs, and a wrench, a chisel, a small hammer and pliers in a loop: the shapes of the approved sheet at the places of the key art |
| laced boots with thin soles | laced boots with toe caps, thick soles and heels |
| 3,816,808 bytes | 4,417,912 bytes |

## The points of the NPC brief

| Brief | B003 |
|---|---|
| Friendly adult face, broader build, no beard, no helmet | broad build, bald, no beard, red cheeks, closed smile |
| No light, shadow or blur baked into textures | the texture holds colour and soft dark in creases (see the open points). The light of the key art is a separate picture that the GLB does not use |
| Separate eye surfaces, lids, blink | `bronkings_eyes`, `bronkings_lids` with the blend shape `blink` |
| Keep bones, order, rest pose, actions, sockets | the same bytes and numbers, see below |
| No mitten features, plastic skin or hidden defects at the back | looked at from the front, both sides, the back and from the camera of the game; see the review pictures |
| Height 1.75 m | 1.781 m, because the key art shows a high skull |

## Face compared with Simm

Measured in the viewer of KEYART-001 from the front and from 39.8 degrees above, the angle of the camera on the PC.

| | Simm E002 | Leina L004 | Bronkings B003 |
|---|---|---|---|
| Eye white in the visible eye, from the front | none | none | none |
| Eye white, the most in four views from the front to 39.8 degrees above | none | none | none |
| Pupil as a share of the visible eye, from the front | 42 percent | 50 percent | 49 percent |
| Width of one eye against the width of the face at eye height, read off the picture | 17 percent | 17 percent | 19 percent |
| Middle of the pupil away from the middle of the eye, from the front (0 looks straight ahead) | 7 percent of the eye | 5 percent of the eye | 8 percent of the eye |
| Outer end of a brow against its inner end, from the front, in percent of its width | between 2 percent lower and 7 percent higher | 33 to 34 percent lower | 25 to 27 percent lower |
| The same from 39.8 degrees above | 13 to 19 percent higher | 5 percent lower | between 1 percent lower and 4 percent higher |
| Smile at rest | closed, corners up | closed, corners up | closed, corners up |

From above, the outer end of a brow rises, because it lies further back on a round forehead. An earlier build of 26 December had a kind brow from
the front and a stern one from the camera of the game. That is why the outer ends of the brows now fall.

## How it was made

- `../../KEYART-001/tools/build_bronkings.py` with the kit `clay.py` and `eyes.py`: every part is a formula for the distance to its surface, the
  surface is meshed, thinned and unwrapped, each texel is painted from its place in 3D.
- No paid generator, no downloaded model, no upload.
- Build, about 5.5 minutes on four cores with a second build of the same model beside it. Two builds after each other give the same file, byte for byte.
- The original rig is on the branch `codex/simm-art-handoff`. Its sha256 must be `2b50f016e464b6a6f031863fdd32dfe31bccab724ed0a95c164d63f2ab948bd3`:

```bash
git show origin/codex/simm-art-handoff:art_source/handoff/claude_production/NPC-001/input/bronkings_original_rig.glb > bronkings_original_rig.glb
python3 build_bronkings.py bronkings_original_rig.glb bronkings_b003_game.glb
```

- Skin weights are computed per part from the joints of the rest pose. The hammer is bound to `hand_r`, eyes, lids and brows to `head`, the lower
  lip and chin follow `jaw`. Each hand is one rigid shape on its hand bone, because the rig has no finger bones.

## Numbers (triangles and bounds are the same after a fresh import in Blender 3.6.23)

- `packet/bronkings_b003_game.glb`: 4,417,912 bytes, sha256 `fc2d3b1222512092805c8365e50fc070f039cd9897b1178329426ef6177d51e4`.
- `packet/bronkings_b003_game_key.png`: 1,175,443 bytes, sha256 `c46b3d84b3403924bab124488a151da2e9e2b81f5ab7e1e4f12794b0389f4375`.
- 62,747 triangles: `bronkings_skinned_character` 60,771, `bronkings_eyes` 1,496, `bronkings_lids` 480 with the blend shape `blink`.
- One base colour picture of 2048 x 2048 and one of 512 x 256 for the eyes. No normal map, roughness is one number per material.
- 24 modelled parts are listed by name in `packet/MANIFEST.json` with their triangles. `packet.py write` stops when a part is listed
  twice, is empty, or when the sum differs from the file. `packet.py check` refuses a file that no longer matches, also the light picture.
- Metres, +Y up, +Z towards the front, origin on the ground between the feet.
- `uv_check.py`: 0.06 percent of the large picture is covered twice.
- At 112 of 31,963 vertices of the body the normal points against the surface. All of them are on the lips and in the mouth: there the
  surface takes the normals of the face without a mouth on purpose, so that a closed mouth does not look like a dent.

```bash
python3 packet.py check bronkings_b003_game.glb MANIFEST.json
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

In the KEYART-001 scene, from the camera of the painting, the mean colour difference inside the outline of Bronkings is 10.0 on a scale of 0
to 255. It was 19.6 when this round started. That number holds for one stance under my light on Linux, with the light picture below switched on.
It does not say that the user or Codex accepts the look.

## The light picture is optional

`packet/bronkings_b003_game_key.png` has the same layout as the texture and holds only how much lighter or darker the key art paints each place in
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
- `review/comparison.jpg`: B002 left, B003 right, front and back.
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
- Nose and smile are smaller than in the key art on purpose, after Simm and the approved sheet.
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
