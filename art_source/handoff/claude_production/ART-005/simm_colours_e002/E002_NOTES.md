# ART-005 Simm E002: colours of the key art on top of the eyes of E001 (Claude, 26 Dec 2026, corrected 27 Dec 2026)

Review candidate. Seen in Godot 4.7.2 on this Linux machine only, not on the PC, not accepted by anyone. G002, the runtime files and the save are
untouched. Codex's note `392c36d` names Simm as the style reference for the other faces. E002 changes no shape of Simm. If the user prefers the
colours of G002 or E001, those files stay valid and nothing else has to change.

Corrected on 27 December after an independent check of the packet: the shut lids showed as pale ovals. In the file only the normals of the blend shape
`blink` are new. The other 331 arrays and pictures are the same bytes as before, so the open face is unchanged. In KEYART-001 the lids now keep the
material of the file, like the body.

## What is different from G002

| Thing | G002 | E002 |
|---|---|---|
| Body mesh `SIMM_G001_BODY` | 49,968 triangles | the same bytes |
| Joints, rest pose, inverse binds, socket, `gather`, `idle`, `walk` | 17 joints, 51 channels per action | the same bytes, 313 arrays compared |
| Eyes | painted on the face | two domes over the painted eyes, `simm_eyes`, 396 triangles, bound to `head`, as in E001. New: the iris fills the visible eye, and the large light in it is wider |
| Lids | none | `simm_lids`, 384 triangles, bound to `head`, blend shape `blink`. New against E001: a wider line of lashes, and the shut lid has the colour and at its rim the normals of the skin beside it (measured below). |
| Colour picture | PNG of G002 | the same picture, every texel multiplied by the factor of its material, and the face cleaned (see below), JPEG quality 94 |
| File | 12,647,952 bytes | 9,537,068 bytes, the old picture is no longer inside |

## How the colours were changed

- `../../KEYART-001/tools/build_simm_e002.py` tells ten materials apart by hue, saturation, brightness and place on the body at rest: face, hands,
  jacket, hair, trousers, cuffs, straps, boots, shirt, backpack.
- Each material has one factor per colour channel in linear light and one number for how much ridges and grooves show. The factors were chosen until
  the render in KEYART-001 matched the colours measured in the key art.
- No direction of light is painted in, because Simm walks and turns.
- The red of the cheeks is weaker than in G002, so that Simm, Leina and Bronkings have cheeks of about the same strength.
- The face is cleaned in a view of it from the front. Three quarters of the colour noise of the generator is gone from the skin. The sides of the
  brows and the tip of one lock on the forehead had the colour of the skin and are brown now. The smile is a dark line on the groove and on the upper
  side of the lower lip, with round ends. From the camera of the game the old red line was hardly visible.
- The lids take the median colour of the new skin in a ring round both eyes. When shut, their normals at the rim are those of the skin beside it, and
  further in the mean of all sides, so that the light meets lid and skin in the same way.
- Brightness of the shut lids against the skin beside them, measured in `review/faces.jpg` in linear light (1.00 is equal; left and right eye in the
  picture):

| | before 27 December | now |
|---|---|---|
| Whole lid, from the front | 1.20 and 1.33 | 0.99 and 0.99 |
| Step at the upper rim, from the front | 1.46 and 1.54 | 1.07 and 1.08 |
| Whole lid, from 39.8 degrees above | 1.10 and 1.30 | 0.95 and 0.98 |
| Step at the upper rim, from 39.8 degrees above, where the fringe leaves the rim free | 1.20 and 1.55 | 0.94 and 1.08 |

```bash
python3 build_simm_e002.py ../../ART-005/image_to_3d_g001/packet_g002/simm_g002_game.glb simm_e002_game.glb
python3 packet.py check simm_e002_game.glb MANIFEST.json
```

The builder stops if one array of the body mesh, the skin or an action differs from G002. It writes the light picture beside the
model when `KEYART-001/tools/touch_simm.json` is there.

## The light picture is optional (added on 27 December, about 09:00 UTC)

`packet/simm_e002_game_key.png` has the same layout as the colour picture. It holds only how much lighter or darker the key art paints each
place in this one stance: natural logarithm of the factor plus 1.7, divided by 3.1. `KEYART-001/layer.gdshader` lays it over the figure in that
scene. The model is the same file as before and does not know the light picture. The game should not use it: it is right for one stance and one
direction of the sun. `MANIFEST.json` lists the file under `extra_files`, and `packet.py check` refuses a packet in which it is missing or different.

Mean colour difference from the key art in the KEYART-001 scene, camera of the painting, on a scale of 0 to 255:

| | without the light picture | with it |
|---|---|---|
| Inside the painted outlines of the parts, borders left out (10,080 pixels) | 19.9 | 5.8 |
| All pixels of the figure (20,363) | 22.7 | 11.9 |

The table is from the stance of 09:00 UTC. Version 14 of the scene moved the arms, and the light picture then still belonged to the old
stance: the jacket was 14.9 off, all pixels of the figure 14.2. Since about 19:30 UTC the places that belong together follow the arms and
the light picture is measured again. The jacket is 8.2 off with it, all pixels of the figure 12.8. The model is the same file.

Simm is wider in this scene than in the painting. For the comparison the painting is bent over the figure through 148 pairs of places
(`KEYART-001/tools/strokes_simm.json`), so that sleeve is compared with sleeve and hair with hair. The second row also counts the soft
borders between the parts, where nothing was measured.

## Eyes and brows as the measure for the other two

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

Simm's own brows rise outwards from the camera of the game. The fringe covers most of them there. I did not change them, because the shape is frozen.

## Numbers (triangles and bounds are the same after a fresh import in Blender 3.6.23)

- `packet/simm_e002_game.glb`: 9,537,068 bytes, sha256 `295b7860d720a8c7a6fdd9a000659dbed7bbd26087e08344402bcdc8c295f8b8`.
- 50,748 triangles in three named meshes, listed in `packet/MANIFEST.json`. `packet.py check` refuses a file with a missing, double or changed part.
- Metres, +Y up, +Z towards the front, origin on the ground between the feet. Height 1.400 m.
- `packet/simm_e002_game_key.png`: 1,620,598 bytes, sha256 `34e9b96536a00cbb265e3e46dce401e12ec5e7a3daccb93202343b62b08ac661`.
- Compared with G002 (sha256 `3c0bf7e7271550257babbc873b19bad76b55f2ecfe099950d7e3cac73eb26fad`): everything the contract protects is the same.

## Review pictures

Godot 4.7.2 Forward+ with a software Vulkan driver on Linux, made by `../../KEYART-001/tools/character_review.sh`. Colour pictures use the light
for people of KEYART-001 (`--people=1`), clay pictures do not. Body, lids and eyes of Simm keep the materials of the file; the shader for people
(`people.gdshader`) is on Leina and Bronkings only.

- `review/reference_colour.jpg`, `review/reference_clay.jpg`: from the painting's direction, yaw -40 and pitch 18 in the viewer.
  Calculated from `KEYART-001/layout.json`, the camera of the scene sees the face of Simm from -39.5 and 18.5.
- `review/alternate_colour.jpg`, `review/alternate_clay.jpg`: from behind.
- `review/comparison.jpg`: G002 left, E002 right, front and back.
- `review/faces.jpg`: columns eyes open, eyes shut, `walk`; rows from the front, from the side, from 39.8 degrees above.

## Open points

- The painted head is about 12 percent smaller than Simm's and sits higher. The shape is frozen, so this stays.
- A faint vertical crease of the mesh runs down the middle of the face. It comes from G002.
- One texel on the face is about 1 mm wide. Very close up the lower edge of the smile shows small steps.
- In the walk of the original rig the foot that comes forward drags 9 to 18 mm inside the ground until it passes the other foot, then rises up to
  30 mm in front. The standing foot sinks up to 18 mm. The prototype adds a small hop in code (`gameplay/GAME-008/demo/actor.gd`).
- The blink needs code that drives the blend shape, see `gameplay/GAME-008/demo/actor.gd`.
- Frame rate on the PC is not measured.

## Provenance and licence

The body mesh, its pictures and weights come from G002 and through it from the generator run of ART-005 G001. The open questions in
`coordination/claude_g001_licence_review.md` still apply. The eyes, the lids and the recolouring are own work by script. No generator, no download
and no upload was used for E002.

## Proposed next action

Codex puts E002 beside G002 in the clearing that does not save and looks at skin, jacket and hair in its own light. The factors were chosen under the
light of KEYART-001. The user decides whether Simm keeps the old colours.
