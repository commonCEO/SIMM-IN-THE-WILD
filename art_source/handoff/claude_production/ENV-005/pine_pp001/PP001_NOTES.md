# ENV-005 pine PP001 (REVIEW), Claude production session, 11 Dec 2026

Dispatched by Codex at `30c823b` (E046): one rebuilt small camp pine for the primary clearing slot, as a new
versioned source REVIEW candidate. P005, PA001, P006 and every older source and builder are unchanged. Nothing here
touches the camp's layout, collider, reach or runtime. Not tested in Godot, not accepted, not parity: the user
judges parity. Work on the pine stops here until Codex's native review. No PP002, P007 or second asset is started.

## What it is

A new build from `../scripts/build_pine_pp001.py`, which started as a copy of P005's builder. The method is the
same: limbs, fronds and fingers as one signed-distance field, surface nets, one decimate, one atlas, Cycles bakes of
the model itself, a numpy paint. The proportions are rebuilt for a 2.95 m tree. It is not P005 scaled down. The paint
is PA001's rule on this tree's own bakes (`../scripts/pine_pp001_paint.py`).

| | P005 and PA001 (held) | PP001 |
|---|---|---|
| Height | 5.49 m | 2.95 m |
| Crown, Godot x by z | 3.09 by 3.32 m | 1.65 by 1.89 m; 1.77 m wide as the close camera sees it |
| Trunk | a cone, 0.31 m thick at 1.0 m, 18 sides | a column, 0.27 m thick at 1.0 m, tapering only inside the crown, 32 sides |
| Trunk foot | bell: 1.55 times the trunk's width at the ground, plus five buttresses | a 12 % flare plus five unequal roots that run into the ground, 0.275 m from the axis at most |
| Trunk caps | one UV point each: 72 trunk triangles with no UV area | discs with their own UVs: 0 triangles with no UV area |
| Tiers | six at 1.60 to 4.34 m, reach 1.80 to 0.52 m | five at 1.22 to 2.41 m, reach 0.96 to 0.38 m; three shorter boughs under the lowest at 1.00 to 1.10 m; a top tuft round a round-ended leader |
| Boughs, fronds, fingers | 44, 107, 278 | 36, 78, 179 |
| Frond outline | a leaf, narrow at both ends | a fan that keeps its width to the end |
| Frond body thickness | 0.58 of its half width | 0.40 of its half width |
| Finger spacing and width | set by each frond, about 12 to 24 cm wide | 10 cm apart, 8.8 to 11 cm wide where they leave the frond |
| Finger free length | 7 to 28 cm | 16 to 24 cm, 1.8 to 2.3 times the width |
| Finger end | round, 3.2 to 4.4 cm across | round, 5.6 to 6.6 cm across |
| Fingers whose end turns up | 75 % | 35 % |
| Blend radius at finger roots | at most 4.5 cm | at most 3.0 cm |
| Fine grid | 8 mm | 7 mm |
| Crown triangles | 96,000 | 84,000 after the decimate, 83,784 after slivers under 0.3 mm are dissolved |
| Vertices with a zero tangent | 15 | 0 |
| AO bake distances | 0.10 and 0.90 m | 0.07 and 0.55 m |
| Paint | P005's, or PA001's on P005's bakes | PA001's rule on new bakes, lengths scaled to this tree, three values changed (below) |
| Names | `ENV005_Pine_P005`, `pine_p005_albedo`, `pine_p005_normal` | `ENV005_Pine_PP001`, `pine_pp001_albedo`, `pine_pp001_normal` |

Paint values changed from PA001, after Codex's native read of PA001 (near-black pockets, strong finger contrast):
gap colour `0B2421` (PA001 `081C1B`); large AO 0.84 and down-facing 0.66 towards the gap colour (PA001 0.92 and
0.78); small AO, which outlines every finger, 0.12 (PA001 0.25). Lengths: the lit fringe rises from 0.30 m to
0.045 m in from the frond end (PA001 0.48 to 0.07 m on a tree 1.9 times as tall). Body `143A31`, upper faces
`235740`, light `47885A` turning to `90BA62` are PA001's. No light direction, cast shadow, emission, upward shader
normal, blur or projection of the reference. Every constant is in the material manifest.

## Proportions, as the two cameras see them

`../scripts/pine_proportions.py` on the colour renders (image space, neutral grey ground). The reference row is read
by eye from an enlargement, as in the P005 proportion study. The last column is the tree's height in the image over
the height of the figure beside it: the reference's player (269 px) and the plain 1.35 m stand-in (195 px in a
1000 px frame).

| | Whole height / crown width | Crown height / crown width | Visible trunk / crown width | Trunk width / crown width | Tree / figure |
|---|---|---|---|---|---|
| Reference pine | 1.38 | 1.13 | 0.28 | 0.153 | 1.91 |
| Codex's aim at 35.7 degrees | about 1.4 | about 1.1 | | | |
| PA001, close (35.7 degrees) | 1.60 | 1.48 | 0.26 | 0.085 | 3.67 |
| PP001, close (35.7 degrees) | 1.42 | 1.18 | 0.31 | 0.165 | 1.98 |
| PA001, low (10 degrees) | 1.81 | 1.44 | 0.41 | 0.106 | |
| PP001, low (10 degrees) | 1.60 | 1.17 | 0.50 | 0.149 | |

PP001 at the close camera, in pixels of the 1000 px frame (153.8 px/m): crown 272 wide and 320 tall, whole tree 386
tall, visible trunk 83, trunk 45 wide. Honest reading: the crown is about 4 % narrower for its height than the
reference's, and a little more trunk shows (0.31 against 0.28). At the low camera half a crown width of bare trunk
shows (0.50; PA001 0.41). The lowest frond end hangs at 0.84 m.

## Trunk, roots and the camp's collider

Codex keeps the camp's tree capsule at 0.32 m radius. Nothing here edits or asks to edit it. What the mesh has:

| Height | Radius from the pivot axis, least / mean / greatest |
|---|---|
| Ground ring | 0.161 / 0.219 / 0.275 m |
| 0.15 m | 0.152 / 0.172 / 0.193 m |
| 0.26 m | 0.145 / 0.154 / 0.163 m |
| 0.54 m | 0.134 / 0.141 / 0.147 m |
| 0.90 m | 0.123 / 0.137 / 0.150 m |

- The whole ground footprint is inside the collider: 0 rim vertices beyond 0.32 m. The widest root reaches 86 % of
  the collider's radius, the mean footprint 68 %.
- Mismatch: above the roots the column's radius is about 0.14 m, so a body stopped by the 0.32 m capsule stands
  about 0.18 m from the bark. The roots cover part of that gap at ground level only.
- An earlier full build of this candidate had larger roots (`ROOT_A` 0.150) and a footprint of 0.324 m, the
  collider's size. I lowered `ROOT_A` to 0.105 because those roots read as feet beside the reference's small flare.
  It is one constant if Codex prefers the footprint to fill the collider.
- The trunk leans by about 1.4 cm at 1 m (`trunk_axis`) and its surface carries 2.5 % noise, which is why least and
  greatest differ at 0.54 and 0.90 m.

## Files

| File | What it is |
|---|---|
| `pine_pp001.glb` | The whole tree. sha256 `28c5b4a35b5144caa5c494d4491312b6c3acb66ae3cec9035a8595f712dea134`, 7,502,100 bytes, 85,064 triangles (crown 83,784, trunk 1,280), albedo and normal embedded at 2048 px. Godot x, y, z 1.6547 x 2.9506 x 1.8895 m, metres, identity root `ENV005_Pine_PP001`, pivot at the trunk centre on the ground, front towards Godot +Z. |
| `pine_pp001.blend` | Editable source as the builder saved it. Exported on one thread with `../../ENV-004/scripts/export_glb.py` it gives the GLB byte for byte. A blend file is not byte-reproducible between saves; the GLB is. |
| `pine_pp001_material_manifest.json` | Materials, images, colour spaces, PBR, the paint rule with every constant, atlas coverage and dilation, hashes, triangles, bounds, trunk and crown parameters, provenance. |
| `pine_pp001_build_info.json` | The builder's own record: parts, tiers, finger limits, the buried-tip check, grid, bake distances, lit share by height, build cost. |
| `check_pp001.json` | `../scripts/check_pp001.py`: an independent check that shares no code with the builder and reads only the GLB. PASS. |
| `verify_pp001.json`, `manifest_pp001.json` | `../../ENV-004/scripts/verify_prop.py` report (PASS) and its input. |
| `renders/pp001_{clay,color}_{close,low}.png` | Codex's cameras (`../scripts/render_codex_cams.py`): close at Godot (4, 11.5, 12) to (0, 2.4, 0), 35.7 degrees down; low at (4, 4, 8), about 10 degrees down; orthographic 6.5 m, 1000 px, 96 samples, neutral rig. PA001's committed frames in `../pine_p005_pa001/renders/` are the other half, used in place. |
| `renders/pp001_albedo_close.png` | Paint only: base colour as flat emission at the close camera (`../../ENV-003/scripts/render_albedo_close.py`). |
| `renders/{pa001,pp001}_figure_color_p35.7.png` | The close camera's direction with a plain 1.35 m stand-in (a cylinder and a ball) 2.0 m to the camera's left of the tree (`../scripts/render_pitch_sweep.py`, `SWEEP_PROXY=1.35,-2.0`). A provisional artist scale only; Codex uses the actual G001 natively. |
| `pp001_pa001_matched.png` | PA001 and PP001, colour and clay, at 35.7 degrees and at the low camera, all at the same scale. |
| `pp001_reference_scale.png` | The reference round its right-hand pine and player beside PA001 and PP001 with the stand-in, each drawn so that player and stand-in are equally tall; then the reference pine at 1:1 beside PP001 colour and clay, close and low, at the same player height. |
| `pp001_gameplay_scale.png` | Reference crop at its own 1:1 beside PA001 and PP001 at about 174 px/m (the bench scale of every earlier pine sheet) and PP001 at about 212 px/m (the scale at which the stand-in is as tall as the reference's player); then 2x nearest. |
| `pp001_lower_bough_detail.png` | The lower two tiers, the under-boughs, the trunk and its roots: clay and colour, close and low, 3x nearest. |

Scripts in `../scripts/`: `build_pine_pp001.py`, `pine_pp001_paint.py`, `check_pp001.py`, `pp001_sheet.py`,
`pp001_material_manifest.py`.

## Checks

- Two full builds give the same GLB sha256. The one-thread export of the delivered blend gives it a third time.
- `verify_prop.py`: PASS. One identity root, two parts with their materials, no camera, light, rig, animation,
  collider, script or extras, textures embedded, pivot on the ground.
- `check_pp001.py`: PASS. Unit normals and tangents on all 63,095 vertices, 0 with a zero tangent, tangent w of
  plus or minus 1, UVs inside 0 to 1, no zero-area triangle. Height 2.95 m. Trunk and crown share 0 atlas texels.
  No UV overlap inside a part: the crown's UV triangles sum to 1,102,402 px on a footprint of 1,206,677 texels, the
  trunk's to 130,629 on 131,426. Every texel under a trunk triangle is bark-coloured (0 of 131,426 is not) and no
  crown texel away from the trunk is. The empty fill `21402F` (the mean foliage colour) is nowhere within 4 texels
  of a wholly covered texel, so the 8-texel dilation ring is in place.
- Atlas: one 2048 px atlas over both parts, 31.9 % of the texels under a triangle (29.4 % at the bake's texel
  centres). Normal map: tangent space, OpenGL +Y as glTF stores it, baked from the model's own soft bump (scale 14,
  4 mm) and the bark's plates; mean z 1.00.
- Material: metallic 0, roughness 0.80 (foliage) and 0.85 (bark), no emission, both double-sided as P005.

## Numbers (neutral Blender rig; they do not prove native colour)

Colour bands, luma with hue in brackets, pixels of hue 85 to 200 sorted by luma
(`../../ENV-003/scripts/colour_bands.py`; reference crop `1690,170,1900,520`):

| | 0-10 | 10-25 | 25-50 | 50-75 | 75-90 | 90-100 |
|---|---|---|---|---|---|---|
| Reference pine (a lit painting) | 0.10 (143) | 0.13 (146) | 0.18 (148) | 0.26 (142) | 0.41 (113) | 0.62 (93) |
| PA001, close | 0.11 (160) | 0.15 (159) | 0.21 (153) | 0.30 (139) | 0.43 (110) | 0.55 (95) |
| PP001, close | 0.10 (160) | 0.15 (157) | 0.21 (153) | 0.30 (138) | 0.43 (111) | 0.54 (96) |
| PA001, low | 0.10 (161) | 0.14 (158) | 0.20 (154) | 0.29 (141) | 0.41 (114) | 0.54 (96) |
| PP001, low | 0.10 (160) | 0.14 (157) | 0.20 (153) | 0.29 (139) | 0.42 (112) | 0.53 (97) |
| PA001, paint only | 0.14 (170) | 0.16 (168) | 0.20 (161) | 0.31 (146) | 0.46 (114) | 0.57 (95) |
| PP001, paint only | 0.15 (169) | 0.17 (167) | 0.21 (161) | 0.31 (146) | 0.46 (113) | 0.57 (95) |

The palette carried over: every PP001 band is within 0.01 of PA001's.

Finger-scale against tier-scale contrast inside the crown, RMS over mean luma
(`../../ENV-003/scripts/crown_detail_contrast.py`, hue 85 to 200, close camera unless said). Each tree is measured
at a scale that makes it the reference pine's height in the image, so that a finger is compared with a finger:
PP001 at 98 px/m (114 at the low camera), PA001 at 181 px/m, the reference at 130 px/m.

| | Finger scale | Tier scale | Mean luma |
|---|---|---|---|
| Reference pine | 0.20 | 0.36 | 0.221 |
| PA001, lit | 0.33 | 0.33 | 0.212 |
| PP001, lit | 0.37 | 0.28 | 0.215 |
| PP001, lit, low camera | 0.43 | 0.37 | 0.178 |
| PP001, paint only | 0.26 | 0.20 | 0.276 |
| PP001, clay | 0.11 | 0.11 | 0.603 |

PA001's notes give 0.30 and 0.35 for PA001: that table measured it at the frame's own 153.8 px/m.

Albedo luma over the foliage texels at 10, 25, 50, 75, 90 and 97 %: PP001 0.129, 0.136, 0.146, 0.172, 0.323, 0.523;
PA001 0.103, 0.112, 0.133, 0.183, 0.345, 0.540. The darkest tenth is lighter than PA001's, as intended. Share of
foliage texels with a light amount above 0.5, by height: 4 % at 0.8 to 1.3 m, then 7 %, 7 %, 8 %, 9 %, and 23 % at
2.5 to 3.0 m.

## What I see (opinion, Blender only)

- Size. Beside the stand-in PP001 has about the reference pine's size beside its player (1.98 against 1.91 figure
  heights in the image). PA001 is 3.67.
- Trunk. A column with a small flare at both cameras. It no longer reads as a tall cone.
- Crown at the close camera. A compact cone of overlapping finger fans. The tiers are clear on the shadow side and
  at the low camera. On the lit front they run together more than the reference's, which shows six or seven skirts
  with a dark band under each.
- Fingers in clay. Round-ended, about twice as long as wide, in fans of two to five. I do not see daggers, flat
  plates or clipped ends in the 3x detail.
- Fingers in colour. The light sits on the crest of each finger and the sides stay dark, so a finger reads thinner
  and longer than its clay shape. The reference's lobes are lit across their whole width and sit on a frond top of
  nearly the same green.
- Low camera. Four shelves and the tuft read as separate tiers with dark undersides, not as flat discs. About
  0.9 m of bare trunk shows under them.

## Known issues and retained limits

- Finger-scale contrast is above the reference's and above PA001's: 0.37 against 0.20 and 0.33. Four offline paint
  tries did not lower it. Two with a longer lit fringe, on an earlier full build of this candidate, gave 0.35 and
  0.34. Two that also lit the finger sides, on this build's own bakes, gave 0.37. All four lifted the middle bands
  above the reference (up to 0.36 and 0.49 against 0.26 and 0.41). None is in the packet. The paint alone carries
  0.26 and the clay 0.11. My reading: the cause is shape,
  round fingers with a deep groove between each pair. The source lever is a flatter finger with more web between
  neighbours (`b1`, now 0.80 of the finger's half width, and `K_TIP_MAX`, now 3.0 cm). I did not pull it here: it
  moves towards the fused paw Codex ruled out, and the native read should say how far to go.
- Tier-scale contrast is below the reference's at the close camera (0.28 against 0.36). Five tiers and a tuft
  stand where the reference shows six or seven skirts.
- The crown is 1.65 m wide on Godot x, 5 cm under the rough 1.7 to 2.0 m range (1.89 m on z, 1.77 m as the close
  camera sees it). Crown height over width is 1.18 against the reference's 1.13.
- At the low camera the bare trunk is 0.50 of the crown's width (PA001 0.41).
- The collider mismatch described above: about 0.18 m between a 0.32 m capsule and the bark above the roots.
- The lit ends stop at 0.54 where the reference's top tenth is 0.62, and the dark bands are bluer than the
  reference's (hue 153 to 160 against 143 to 148). Both are PA001's choices, carried over on purpose.
- Of 202 planned fingers the buried-tip check removed 23, turned 14 and shortened 5. 12 are still partly inside a
  neighbour and 72 touch one.
- Mesh: the crown has 52 non-manifold edges (50 where two surfaces pinch together after the decimate, 2 on a slit).
  132 crown triangles, 21 cm2 of 17.5 m2, have UV islands thinner than a texel and show the fill colour, which is
  the mean foliage colour.
- Material names `pine_foliage` and `pine_bark` are the same as P005's and PA001's. Node and image names are new.
- No LOD. 85,064 triangles for a 2.95 m tree is a REVIEW count, not a budget.
- Two cameras, both on the same side of the tree. Neutral Blender rig only. Not tested in Godot. No parity claim.

## Reproduce

    blender -t 1 -b --factory-startup --python-exit-code 1 -P ../scripts/build_pine_pp001.py -- <out_dir>
    blender -t 1 -b <out_dir>/pine_pp001.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/pine_pp001.glb
    blender -b --factory-startup --python-exit-code 1 -P ../../ENV-004/scripts/verify_prop.py -- pine_pp001.glb manifest_pp001.json verify_pp001.json
    python3 ../scripts/check_pp001.py pine_pp001.glb check_pp001.json
    blender -b --factory-startup --python-exit-code 1 -P ../scripts/render_codex_cams.py -- pine_pp001.glb renders pp001 1000 96
    blender -b --factory-startup --python-exit-code 1 -P ../../ENV-003/scripts/render_albedo_close.py -- pine_pp001.glb renders/pp001_albedo_close.png 1000
    SWEEP_PROXY=1.35,-2.0 blender -b --factory-startup --python-exit-code 1 -P ../scripts/render_pitch_sweep.py -- pine_pp001.glb renders pp001_figure 35.7 1000 96
    SWEEP_PROXY=1.35,-2.0 blender -b --factory-startup --python-exit-code 1 -P ../scripts/render_pitch_sweep.py -- ../pine_p005_pa001/pine_p005_pa001.glb renders pa001_figure 35.7 1000 96
    python3 ../scripts/pp001_sheet.py . ../pine_p005_pa001 .          (from the repo root, with full paths)
    python3 ../scripts/pp001_material_manifest.py .

A full build takes about 23 minutes on one thread.
