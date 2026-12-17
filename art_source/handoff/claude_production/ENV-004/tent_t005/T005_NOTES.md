# ENV-004 tent T005 (REVIEW), Fable, 17 Dec 2026

Answers Codex `60a8ae0` (FABLE_NEXT_CHECK: one canvas-only refinement of T004). T004 (`../tent_t004/`), T003, T002,
T001 and every other asset are kept unchanged. Fable stops here for Codex's native review. Not tested in Godot, not
accepted, not parity: the user judges parity.

## What changed from T004

Only the canvas cloth: the side canvas (both roof slopes and walls), the back wall and the closed front cloth left of
the doorway. The rolled right flap, its two ties and the ground sheet keep T004's positions vertex for vertex.

1. **Front cloth.** Codex's reading of T004 in the 8 m Godot view: a rigid triangle with an almost ruler-straight
   inner edge.
   - Three unequal soft folds spread down from the crossing, at 30, 55 and 76 % of the cloth's width: two hollows
     (8.5 cm and 6.2 cm deep) and a shallow ridge (3.0 cm) between them. Each fold starts at nothing under the
     crossing and widens and deepens towards the hem, so the folds fan out.
   - A 2 cm belly, the hem swinging out by 1.6 cm, and a slow wave along the outer side of the cloth.
   - The inner edge takes a soft S sweep: up to 2.5 cm towards the flap's outer side in the upper half and up to
     3.0 cm towards the doorway in the lower half. It rolls outwards into a small closing spiral, radius 0.9 cm under
     the crossing to 2.0 cm at the hem, turning 150 to 225 degrees.
   - A relaxed hem: an uneven wave of up to 1.1 cm, and the inner corner lifted 2.8 cm and pulled back 1.8 cm.
   - 36 columns across the cloth (T004 26) and 34 rows: front-cloth triangles 3,640 in T004, 5,040 in T005.
2. **Roof.** Codex's reading of T004: repeated diagonal ripples on the bright roof. T004's narrow diagonal folds are
   removed, and each slope now sags between its lash points.
   - Left (lit) slope, held by three stakes: a base sag of up to 5.5 cm, deepest halfway down the slope and halfway
     between the front and back poles; two broad uneven troughs between the stakes (10 cm and 7 cm deep, centred
     0.46 m and 1.17 m behind the front pole, leaning slightly downhill); four broad low tension lines (2.4 to 3.6 cm)
     running from the stakes up towards the ridge. Areas between them stay quiet.
   - Right (shaded) slope, held along the ground rail: a lighter sag (5.2 cm) and one broad shallow trough (4 cm), no
     tension lines.
   - Within 6 to 21 cm of any vine vertex the slope blends back to T004's shape, so the leaves lying on the cloth
     keep T004's clearance.
   - T004's hem flare and its hem line over stakes and rail are kept exactly.
3. **Back wall.** Its side edges follow the sagging side canvas at 1.6 cm horizontal clearance. T004's back wall used
   the straight slope, and its edge passed through T004's side canvas (796 back-to-side intersecting triangle pairs
   in T004, 0 in T005).
4. **Paint.** T004's bakes and `t003_paint.py` run unchanged on the new cloth, so the warm cavity tint (subtle
   honey) now follows the folds, the rolled edge and the roof sag. No light direction is painted: no baked
   directional shadow, no painted highlight.

Kept from T004: pivot, axes, bounds (inside T004's), poles, lashings, rail, stakes, vine and flowers (geometry,
normals, tangents and UVs bit-identical), the rolled right flap with its ties, the ground sheet, every non-canvas
texel, the three mesh roles, the materials and both texture sizes.

## How the canvas keeps T004's atlas

- The builder runs T004's code in T004's order, so every random stream and the vine placement are T004's. It then
  builds the T005 canvas with the same grids and tags each vertex with its T004 source vertex.
- Side canvas, back wall, roll, ties and ground sheet take T004's paint UVs vertex for vertex (12,348 polygons).
- The front cloth has more columns than T004's, so its UVs are interpolated inside T004's front-cloth islands by
  width fraction and row (2,448 shell and 140 rim polygons).
- UV stretch on the triangles that keep T004's UVs (texel density against T004, triangle by triangle): p5 / p50 /
  p95 0.986 / 1.001 / 1.052, smallest 0.921, largest 1.147. Front-cloth texels per metre at 2048, p5 / p50 / p95: T004
  264.1 / 279.5 / 282.3, T005 238.0 / 271.1 / 345.3. The folds stretch the cloth's
  lower part, and the rolled edge compresses it.
- Texels within 8 rings of the canvas take the T005 bake; every other texel is copied from `tent_t004.glb` (sha256
  checked). Cross-part UV overlap: 0 texels.

## Preservation (`check_t005.json`, `../scripts/check_t005.py`)

| Against T004 | Result |
|---|---|
| Poles and Vine: POSITION, NORMAL, TANGENT and TEXCOORD_0 per triangle corner, and their accessor bytes | bit-identical |
| Canvas | one primitive, 29,844 triangles (T004 28,444) |
| Roll, ties and ground sheet (3,772 triangles in four pieces) | positions identical |
| Canvas triangles without T004's UVs | all in the front-cloth zone |
| Albedo texels on poles or vine changed | 0 (of 2048 x 2048) |
| Albedo or normal texels changed outside the canvas and its 8-ring margin | 0 |
| Material-to-image wiring | as T004 |
| Bounds | inside T004's (identical extents) |

## Cloth (`check_t005_cloth.json`, `../scripts/check_t005_cloth.py`)

| Re-imported canvas | T004 | T005 |
|---|---|---|
| Canvas self-intersection, triangle pairs | 1,132 (back/side 796, side/side 18, roll/roll 318) | 318 (roll/roll 318 only) |
| Canvas against poles: intersecting pairs, smallest gap | 0, 8.6 mm | 0, 8.6 mm |
| Canvas against vine: intersecting pairs, smallest vine-vertex gap | 0, 1.5 mm | 0, 1.5 mm |
| Lowest canvas point at the front left and right feet | 5 mm, 6 mm | 5 mm, 6 mm |
| Front-cloth inner edge, largest distance from straight (0.15 to 1.20 m) | 0.9 cm | 1.9 cm |
| Front-cloth depth relief at 25 / 50 / 75 % of its height | 2.5 / 4.2 / 6.0 cm | 4.6 / 7.3 / 9.1 cm |
| Left slope, face normal against the straight slope, p50 / p90 / p99 | 10.7 / 29.3 / 37.8 deg | 11.1 / 22.6 / 29.5 deg |
| Right slope, same | 10.6 / 29.4 / 38.1 deg | 6.9 / 13.2 / 34.6 deg |

- The 318 roll/roll pairs are the ties pressed into the rolled right flap, the same in both.
- The roof's p90 falls on both slopes (left 29.3 to 22.6 deg, right 29.4 to 13.2 deg): T004's narrow ripples are
  gone. The left median stays about the same, where the broad sag and tension lines replace them; the right slope is
  the quieter one.
- Hem height per 0.2 m of depth along both sides is T004's within 3 mm.

## At play size (`t005_view_stats.json`, `../scripts/t005_sheet.py`)

Mask frames at 112.5 px/m with the tent at 0.875: front 39.8 degrees down straight on, side 31 degrees round to the
right at 35 degrees down.

| | T004 | T005 | T005 / T004 |
|---|---|---|---|
| Visible doorway, front (px) | 2,476 | 2,474 | 0.999 |
| Visible doorway, side (px) | 1,801 | 1,826 | 1.014 |
| All visible inner canvas, front (px) | 2,708 | 2,530 | 0.934 |
| All visible inner canvas, side (px) | 1,893 | 1,862 | 0.984 |
| Visible vine, front / side (px) | 1,657 / 2,279 | 1,653 / 2,279 | |

- Doorway gate: T005 within 3 % of T004, front and side: PASS.
- The visible doorway is the mask's inner canvas after a 3 by 3 opening, which removes lines one or two pixels wide.
  T004 shows such lines of inner canvas along the roof's front edges (180 px front); T005 does not. Counted raw,
  T005 / T004 is 0.934 front and 0.984 side; the front difference (178 px) is those lines. This measure was changed after the first T005 render,
  and both counts are reported.
- The first full T005 build had a side-view doorway 3.05 % larger than T004's: the inner edge's upper sweep opened
  more than its lower sweep closed. The upper lobe was halved (3.0 to 1.5 cm amplitude, rising back to 3.0 cm
  between 30 and 70 % of the height) and the canvas rebuilt.

## Colour (`t005_view_stats.json`)

Medians, sRGB, straight-on frames, warm light.

| | Doorway interior | Outer canvas |
|---|---|---|
| T004, native proxy warm | `322410`, luma 37.5 | `A19473` |
| T005, native proxy warm | `30230F`, luma 36.0 | `A19473` |
| T004, Cycles warm | `1D1105`, luma 18.7 | `C1996E` |
| T005, Cycles warm | `1C0F05`, luma 17.0 | `BE986F` |

## Files

| File | What it is |
|---|---|
| `tent_t005.glb` | The asset. sha256 `16d1aad30e132b0943ec943416a5033f936cb4ade699b99213014fdf78ba1b74`, 4,856,800 bytes, textures embedded. |
| `tent_t005.blend` | Editable source (export scene, painted atlas and normal map packed). |
| `tent_t005_build_info.json` | Builder output: per-part triangles and materials, bounds, the T005 canvas parameters, atlas and composite counts. |
| `tent_t005_material_manifest.json` | Materials, the shared painted images, colour spaces, PBR values, bake recipe and the T005 atlas note. |
| `manifest_t005.json`, `verify_t005.json` | Part manifest (fails on missing, duplicate or extra parts) and the verifier report from the re-imported GLB: PASS. |
| `check_t005.json` | Preservation against T004: PASS. |
| `check_t005_cloth.json` | Cloth measures and gates, T004 and T005: PASS. |
| `overlaps_t005.json` | Part-to-part intersection counts. |
| `reproducibility_t005.json` | Two clean builds, both re-exported on one thread: GLB sha256 and build info compared. |
| `t005_view_stats.json` | Visible doorway, inner canvas and vine pixels, colour medians per frame; doorway gate. |
| `t005_manifest.json` | Every packet file and script with its sha256; part, hash and check consistency. |
| `t005_compare.png` | The painting's tent at 1:1, then T004 and T005 straight on, from the 31 degree side and from behind at 112.5 px/m, tent at 0.875: neutral, warm, native proxy warm, and the part mask. |
| `t005_detail.png` | Front cloth straight on and from the side camera (300 px/m) and the lit left slope straight on (225 px/m), T004 and T005, neutral and warm. |
| `t005_clay_color.png` | T004 and T005 clay and colour from the side, the back left and behind. |
| `renders/` | Every frame of `../scripts/render_tent_t005.py` (96 samples) and `t005_frame_layout.json`. The five essential frames: `t005_clay_side.png`, `t005_color_side.png`, `t005_clay_alt.png`, `t005_color_alt.png` and the sheet `../t005_compare.png`. |

Scripts in `../scripts/`:
- `build_tent_t005.py <out_dir> [seed]` (seed 5), with `t003_paint.py`, `../tent_t003/tent_t003.glb` and
  `../tent_t004/tent_t004.glb` as inputs; then `export_glb.py` on one thread (`-t 1`) for the delivery GLB.
- `verify_prop.py`, `check_overlaps.py`, `check_t005.py` (plain Python), `check_t005_cloth.py`.
- `render_tent_t005.py`, `t005_sheet.py` (reads the approved painting with `git cat-file` and stores nothing),
  `t005_material_manifest.py`, `t005_manifest.py`.

## Structure, pivot, axes

Root `ENV004_Tent_T005` (identity) with three parts:

| Node | Triangles | Material(s) |
|---|---|---|
| `ENV004_Tent_T005_Canvas` | 29,844 (T004 28,444) | tent_canvas |
| `ENV004_Tent_T005_Poles` | 13,356 (T004 13,356) | tent_wood, tent_canvas |
| `ENV004_Tent_T005_Vine` | 16,244 (T004 16,244) | tent_leaf |
| **Total** | **59,444** (T004 58,044) | budget 70,000 |

- Pivot at the centre of the footprint on the ground; Godot Y-up via glTF; entrance towards Godot +Z; width along X.
- No cameras, lights, collisions, rig, animation, scripts or extras. A static prop, so no rig evidence applies.
- One UV set (the painted atlas: 2048 albedo, 1024 tangent normal), normals and tangents.

## Checks

| Check | T004 | T005 |
|---|---|---|
| Canvas / Poles intersecting triangle pairs | 0 | 0 |
| Canvas / Vine | 0 | 0 |
| Poles / Vine (intended: stem and leaves rooted on the wood) | 334 | 334 |
| Cross-part UV overlap in the atlas | 0 | 0 |
| Verify (parts, materials, bounds, triangle budget) | PASS | PASS |

## Fable's own review

Closer to the brief:
- The front cloth reads as hanging cloth at play size: three folds fan down from the crossing, the inner edge has a
  rolled lip and a soft S, and the hem dips and lifts at the corner.
- The left slope's repeated diagonal ripples are gone; the roof shows a broad sag with a few long tension lines
  from the stakes and quiet areas between them.
- The back wall no longer passes through the side canvas.

Known issues:
1. The left slope faces the native sun about 24 degrees off its normal, so its broad troughs change its brightness
   only a little; the sag reads mostly at the eaves and in the cavity tint. A deeper sag would read more but moves
   the cloth towards the vine and the doorway.
2. The front cloth is in the sun's shadow in the native light, so its folds read only through ambient light and the
   painted cavity tint. They are clear in the close frames and fainter at 112.5 px/m.
3. Front-cloth texel density spreads wider than T004's (p5 238 to p95 345 texels per metre against
   264 to 282): the folds and the roll stretch and compress the cloth inside T004's islands. The canvas
   grain is soft, and Fable sees no seam or smear in the close frames.
4. The rolled edge reads as a thin light strip along the doorway in the straight-on close frames, a little
   brighter than the cloth beside it. At 112.5 px/m it is one or two pixels wide. Fable cannot judge it in Godot.
5. The doorway measure changed after the first T005 render (see "At play size").
6. Not tested in Godot. The frames are Cycles, and the native proxy is an estimate.

## Provenance and licence

- Authored in this session by Fable with the Blender 3.5.1 and numpy scripts above: bmesh geometry, numpy
  textures, Cycles bakes of this model only. T003's and T004's own delivered GLBs are read for UVs and texels.
- No external models, textures, scans, generators, paid services, uploads or credits.
- No local PC source was used or exported.
- The approved painting was read only (with `git cat-file` at run time, for the sheet) and is not stored on this
  branch.
- No third-party content.

## Proposed next action

Codex's native review of T005 against T004 at the 0.875 fit, straight on and from the 31 degree side, with the 8 m
view Codex used for T004. Fable stops here.
