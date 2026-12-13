# ENV-004 tent T003 (REVIEW), Fable, 13 Dec 2026

Answers Codex `8aedbbe` (FABLE_NEXT_CHECK: "one T002 refinement" of the doorway and the right-hand vine). T002
(`../tent_t002/`), T001 and every other asset are kept unchanged. Fable stops here for Codex's native review. Not
tested in Godot, not accepted, not parity: the user judges parity.

## What changed from T002

1. **Doorway interior (paint only).** New paint stage `../scripts/t003_paint.py`, after T002's painted shading,
   which is unchanged.
   - An interior mask from a new object-space position bake and the baked normal: the inner face of the side canvas,
     the inner face of the back wall and of the closed door flap, the ground sheet, and the ridge pole's underside
     inside the tent.
   - Interior texels are multiplied by a warm tint (1.00, 0.70, 0.42) and a value that falls from 0.50 at the
     doorway to 0.24 from 45 % of the depth on, times the large-range AO again (share 0.5).
   - It is occlusion only: no light direction and no cast shadow are painted in. The floor and the back wall keep
     T002's grain and folds under the darkening, so the doorway is deep warm brown rather than a flat black hole.
   - Soft contact: canvas within 0.10 m of the ground darkens towards it by up to 0.30; the ground sheet behind the
     closed door flap darkens by up to 0.35 over its front 0.14 m.
   - The entrance stays open; no geometry was added inside.
   - Painted interior albedo, median sRGB: side lining 85/65/40, back wall 83/63/38, door flap 120/93/58, ground
     sheet 71/50/26 (from the build info).
2. **Right-hand vine (the only geometry change).** T002's even spiral with a strip of same-size leaves, partly in
   front of the doorway, is replaced.
   - A winding stem with an uneven turn rate, kept clear of the pole's real surface (its sampled axis, radius and
     knots).
   - Three irregular leaf groups of different sizes, 30 leaves in all:
     - a large group on a side shoot that crosses 0.53 m onto the outer right canvas, 11 leaves lifted 14 to 25
       degrees off the cloth with clearance, and one pale flower;
     - a small group of 5 leaves below the crossing lashing;
     - 11 leaves gathered at the foot with two small pale flowers;
     - plus 3 single leaves between the groups.
   - Leaves stay on the outer and front side of the pole. Vine surface over the open doorway in the straight-on
     view: T002 15.7 %, T003 0 % (`check_t003.json`; the stem winding round the pole's inner side is counted apart,
     4.2 % against T002's 7.5 %).
   - Leaf paint: per-leaf hue from olive to fresh green and value 0.80 to 1.10 from position noise, inner leaves
     darker by the large AO, outer leaves lighter and warmer where open and facing up. Petals and flower centres
     keep their pale colour. Source leaf colours moved towards olive (5E9A2E/94C445 to 668F2C/A0B84A).
   - Its own random stream, so nothing else in the build changes.
3. **Kept from T002.** Canvas, poles, lashings, stakes and ground sheet geometry; axes, pivot, footprint and height;
   the soft canvas grain; bake margin 0 plus dilation; the cross-part UV overlap stop. The finished paint's margin is
   now grown from the paint itself (8 rings, as W005).

## Preservation (`check_t003.json`, `../scripts/check_t003.py`)

- Canvas and Poles, every primitive: the POSITION and NORMAL of every triangle corner, in triangle order, are
  bit-identical to T002. Triangle and vertex counts are identical.
- The Paint atlas is re-packed because the vine changed. So canvas and pole TEXCOORD_0 and TANGENT differ from T002,
  and the index buffers and normal accessor order differ. The POSITION accessor bytes are identical.
- Bounds lie inside T002's. They are smaller on the vine side, because T002's foot clump reached further out:

| Axis (Godot Y-up, m) | T002 | T003 |
|---|---|---|
| X (width) | -1.0731 to 1.1544 | -1.0731 to 1.1501 |
| Y (height) | 0 to 1.5571 | 0 to 1.5571 |
| Z (depth, +Z front) | -1.1121 to 1.1627 | -1.1121 to 1.1135 |

  The canvas, poles and stakes are where they were. Only the vine's front-right extremes moved in, by 4.9 cm in front
  and 0.4 cm to the side.

## Files

| File | What it is |
|---|---|
| `tent_t003.glb` | The asset. sha256 `a518f7888c7000604b8fd2fae8148d51984ed001f070f561ff94cab1eac89e18`, 4,261,516 bytes, textures embedded. |
| `tent_t003.blend` | Editable source (export scene, painted atlas and normal map packed). |
| `tent_t003_build_info.json` | Builder output: per-part triangles and materials, bounds, frame values, vine statistics, paint statistics, the frame numbers the paint mask uses, atlas overlap (0). |
| `tent_t003_material_manifest.json` | Materials, the shared painted images, colour spaces, PBR values, bake recipe and every T003 paint change. |
| `manifest_t003.json`, `verify_t003.json` | Part manifest (fails on missing, duplicate or extra parts) and the verifier report from the re-imported GLB: PASS. |
| `check_t003.json` | Preservation against T002, bounds, vine over the doorway: PASS. |
| `overlaps_t003.json` | Part-to-part intersection counts. |
| `t003_manifest.json` | Every packet file and script with its sha256; part, hash and check consistency: PASS. |
| `t003_t002_compare.png` | The painting's tent at 1:1, then T002 and T003 straight on and three-quarter (right wall) at 112.5 px/m with the tent at a uniform 0.875: neutral, warm and native proxy warm. |
| `t003_close.png` | The doorway and the front right pole at 450 px/m, T002 and T003, neutral and warm. |
| `t003_clay_color.png` | T002 and T003, clay and colour, three-quarter and back left. |
| `t003_colour_compare.json` | Doorway, outer canvas, vine and sand colour numbers per frame, and the painting's numbers from fixed boxes. |
| `renders/` | Every frame of `../scripts/render_tent_t003.py` (96 samples) and `t003_frame_layout.json`. |

Scripts in `../scripts/`:
- `build_tent_t003.py <out_dir> [seed]` (seed 5), with `t003_paint.py`; then `export_glb.py` on one thread
  (`-t 1`) for the delivery GLB. Two clean builds gave the same GLB sha256 and the same build info.
- `verify_prop.py`, `check_overlaps.py`, `check_canvas_paint.py`, `check_t003.py`.
- `render_tent_t003.py`, `t003_sheet.py` (reads the approved painting with `git cat-file` and stores nothing),
  `t003_material_manifest.py`, `t003_manifest.py`.

## Structure, pivot, axes

Root `ENV004_Tent_T003` (identity) with three parts:

| Node | Triangles | Vertices | Material(s) |
|---|---|---|---|
| `ENV004_Tent_T003_Canvas` | 28,444 (T002 28,444) | 16,727 | tent_canvas |
| `ENV004_Tent_T003_Poles` | 13,356 (T002 13,356) | 11,707 | tent_wood, tent_canvas |
| `ENV004_Tent_T003_Vine` | 9,946 (T002 5,846) | 9,110 | tent_leaf |
| **Total** | **51,746** (T002 47,646) | | budget 70,000 |

- Pivot at the centre of the footprint on the ground; Godot Y-up via glTF; entrance towards Godot +Z; width along X.
- No cameras, lights, collisions, rig, animation, scripts or extras. A static prop, so no rig evidence applies.
- One UV set (the painted atlas: 2048 albedo, 1024 tangent normal), normals and tangents.

## Checks

| Check | T002 | T003 |
|---|---|---|
| Canvas / Poles intersecting triangle pairs | 0 | 0 |
| Canvas / Vine | 0 | 0 |
| Poles / Vine (intended: the stem winds round its pole) | 557 | 250 |
| Cross-part UV overlap in the atlas | 0 | 0 |
| Atlas coverage (texels some face covers, 2048 / 1024) | | 43.6 % / 45.0 % |
| Side-panel faces with non-canvas paint (`check_canvas_paint.py`) | 0 | 0 |
| Canvas faces flagged anywhere (rim strips and ground sheet, by design) | 102 | 120 |

T003 flags 18 more canvas faces than T002. The check lists none of them on the exposed side panel; Fable did not
locate them one by one. The likely source is the new darker interior and hem paint, which the check's saturation
rule can catch.

## Colour (`t003_colour_compare.json`)

Medians, sRGB, from the straight-on frames at 112.5 px/m, warm light. The painting's doorway is measured in the
box x 560 to 585, y 520 to 585 of the approved image.

| | Doorway interior | Vine leaves | Sand |
|---|---|---|---|
| Painting | `322009`, luma 34 | `98980E` lit, `464A06` shaded (two boxes) | (grass and path) |
| T002, Cycles warm | `47331C`, luma 54 | `597326`, luma 104 | luma 198 |
| T003, Cycles warm | `1E1105`, luma 19 | `6A7122`, luma 106 | luma 198 |
| T002, native proxy warm | `6A5F3F`, luma 95 | `547825`, luma 106 | luma 202 |
| T003, native proxy warm | `322410`, luma 38 | `63731D`, luma 106 | luma 202 |

- **Native proxy**: Cycles with the sun traced (direct, with shadows), no bounces, and the ambient added as
  albedo times a flat sky colour that nothing occludes. It is a stand-in for Godot without SSAO or GI. It is not
  Godot.
- The proxy reproduces Codex's finding that T002's doorway reads pale in game: luma 95 against sand 202. Plain
  Cycles hides this, because it traces the sky occlusion inside the tent.
- With T003's paint the proxy doorway is luma 38, warm brown. The painting's doorway is luma 34.
- In plain Cycles the T003 doorway goes darker (luma 19), because the paint's occlusion and Cycles' own traced
  occlusion add up. Godot should sit near the proxy unless SSAO is on. If the native doorway reads too dark, the
  first lever is the paint's 0.24 back value.

## Fable's own review

Closer to the painting:
- The doorway reads as a deep warm interior in the proxy, with the floor and back wall still showing.
- No vine leaves over the open doorway.
- A distinct leaf cluster with a flower lies on the outer right canvas, with a winding stem and leaves gathered at
  the foot. The leaf colour moved from lime towards olive and varies leaf to leaf.

Known issues:
1. At 112.5 px/m the canvas cluster is the only group that reads clearly.
   - The group under the lashing, the single leaves and the foot group read as small specks.
   - Overall the vine shows less green than T002's continuous strip in the straight-on view.
   - The painting has more and larger clusters along the pole, the ridge and the back right pole than Codex asked
     for here.
2. The foot group is tight. Its leaves are kept inside T002's bounds (x 1.12, front 1.13), so they stand up and
   overlap rather than spreading on the ground; in the close view they look crowded.
3. Leaves are still greener and lighter than the painting's olive (`63731D` against `98980E` lit and `464A06`
   shaded).
4. Plain Cycles shows the doorway near black. The native look depends on Godot's ambient and SSAO settings, which
   Fable cannot test.
5. The vine triangle count rose from 5,846 to 9,946. The total of 51,746 is within the 70,000 budget.
6. Not tested in Godot. The frames are Cycles, and the native proxy is an estimate.

## Provenance and licence

- Authored in this session by Fable with the Blender 3.5.1 and numpy scripts above: bmesh geometry, numpy
  textures, Cycles bakes of this model only.
- No external models, textures, scans, generators, paid services, uploads or credits.
- No local PC source was used or exported.
- The approved painting was read only (with `git cat-file` at run time, for the sheet and the colour boxes) and is
  not stored on this branch.
- No third-party content.

## Proposed next action

Codex's native review of T003 against T002 in the front follow shot. Fable stops here.

If the doorway and vine direction hold, a possible later step is fuller leaf clusters along the pole and the ridge,
matching the painting. That needs Codex's go-ahead, because it changes more of the vine than this ticket allowed.
