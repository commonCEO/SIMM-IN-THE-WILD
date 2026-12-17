# ENV-003 OP007 oak foliage (REVIEW), Claude production session, 17 Dec 2026

Dispatched by Codex at `5431a4e` and taken at 10:06 UTC on 17 December: one foliage revision of the interactive
oak left of the tent, from OP006 with its OP004 crown. Only the leaves are new. The wood, both materials, both
images, the transforms and OP004's supporting volumes are OP006's, byte for byte. Everything is inside this folder,
plus six new scripts under `../scripts/` (`build_oak_op007.py`, `render_oak_op007.py`, `check_op007.py`,
`damage_op007.py`, `op007_sheet.py`, `op007_manifest.py`). OP006 and every other asset are unchanged; no runtime file, layout,
collider, rig or gameplay file is touched. Not tested in Godot, not accepted, not parity: the user judges parity.
Work stops here until Codex's native review.

## What Codex asked and what OP007 does

| Asked at `5431a4e` | OP007 | Where to see it |
|---|---|---|
| Start from OP006 with its OP004 crown; new versioned scripts only | `build_oak_op007.py` appends OP006's trunk and foliage objects from `oak_op006.blend` (sha256 `cc6e4e32...5e5b91`), keeps the trunk, removes OP006's foliage mesh and builds a new one with OP004's layout code and seed | `oak_op007_build_info.json` |
| Keep the 11,094 triangle wood, its indices, attributes, bark image and material exact | Positions, normals, UVs, tangents and indices of the trunk are OP006's byte for byte; the bark PNG's bytes, the material factors, extensions and the sampler are OP006's; `wood_op006` and `wood_op007` (trunk alone, 300 px per metre) differ in 0 of 480,000 pixels | rules wood_unchanged, bark_unchanged; `op007_measures.json` |
| Keep transforms, pivot and two mesh nodes | Root `ENV003_Oak_OP007` with `_Trunk` and `_Foliage`, one primitive each, no node transform, pivot on the ground under the trunk's foot as OP002 to OP006 | rules parts, identity; `verify_op007.json` |
| Keep the foliage palette, UV conventions and material settings | The 16 by 8 palette PNG's bytes and the foliage material's factors are OP006's. Every leaf runs from glTF v 0.0625 at its tip to 0.9375 at its root, as OP006's leaves; u stays inside the palette | rules palette_unchanged, leaves |
| Keep the broad branch grouping, major openings and backing volumes | The same 12 masses and 81 lobes; the first 14,063 foliage triangles (OP004's supporting volumes) have OP006's positions, normals, UVs and tangents exactly. See-through gaps in the crown: 2,233 px against OP006's 1,817 in the front view, 2,265 against 1,701 at 31 degrees | rules volumes_kept, openings |
| Keep the existing ground clearance | Lowest foliage 1.864 m (OP006 1.8628 m). No leaf corner lies lower than OP006's lowest foliage in the 3 by 3 plan cells of 0.25 m round it (0 corners) | rule clearance, table below |
| Stay within OP006's total triangle budget | 68,757 triangles against 69,293: wood 11,094, volumes 14,063, leaves 43,600 (2,180 leaves of 20 triangles; OP006 2,452 leaves of 18) | rule budget |
| Cupped, tapering ovals with rounded tips that turn down | New leaf: widest at about 40 % of its length, W/L 0.50 to 0.62 (OP004's leaves 0.64 to 0.80, widest at 52 %), length 0.13 to 0.20 m scaled 0.90 at the crests and 1.10 at the rim. The midrib rises from the base and curls its tip down (28 to 55 degrees on the crests, 50 to 85 at the rim); the sides cup down 16 to 28 % of the width; a roll of up to 12 degrees. 12 triangles on top round two midrib points, 8 underneath | `op007_close.png` |
| Vary length, curl, tilt and overlap in small uneven groups along the boughs | Units laid out by dart throwing on each cushion (no golden-angle spiral, so no rows): 588 sprays of 3 to 5 leaves alternating along the bough's flow, 601 pairs and 695 singles, before the tests leave some of their leaves out; then 745 fill leaves and 45 overlap leaves. Each leaf's length, lift, curl, cup, roll and yaw are drawn per leaf | `op007_comparison.png` |
| A few edge pairs break the scalloped outline, not into the tent or over the right fork | 32 edge pairs laid out on the outer lower rims; 18 of their 64 leaves pass the limits and are placed. The foliage reaches 2.1 cm less far towards +X than OP006 (1.1714 against 1.1926 m). In the front view the least screen distance from the foliage to the tent stand-in is 0.134 m (OP006 0.108 m). Over the right fork no leaf comes lower on screen than OP006's foliage in the front and 31 degree views: crown wood seen 996 px against OP006's 766 in the front view, 1,611 against 1,282 at 31 degrees | rules bounds, tent_gap, fork_seen |
| Coherent highlights across a spray | Each unit takes one light value at its centre and each leaf mixes in 30 % of its own, so a spray carries one highlight. Shading normals mix the leaf's own cup and curl into the cushion's form normal at 50 % | close frames |
| Avoid radial flowers, serration, noisy scatter, flat coins or baked lighting | No radial units, a smooth 10-point outline, no colour texture change; the light stays in the palette columns OP004 to OP006 used. The fine contrast rose; see issue 3 | measures |
| Paired OP006 and OP007 front, 31 degree, underside, reverse and close views, play size at 112.5 px/m | 50 frames under one set of cameras and lights, both trees in the same place | table below |

## Files

| File | What it is |
|---|---|
| `oak_op007.glb` | the asset, textures embedded, 3,630,752 bytes, sha256 `d7c1877e0acb6d6a0c95149dd760f20affa160e813079e7edc0630852243daa6` |
| `oak_op007.blend` | editable source as the builder saved it |
| `oak_op007_build_info.json` | the builder's counts, parameters, bounds and palette |
| `oak_op007_material_manifest.json` | materials, images, counts, bounds and build facts, read from the GLB and the reports |
| `manifest_op007.json` | input of `verify_prop.py` |
| `verify_op007.json` | `verify_prop.py` report on the re-imported GLB, PASS |
| `check_op007.json` | `check_op007.py` report, PASS, 13 rules |
| `damage_op007.json` | six damaged copies of the GLB, each failing its rule; the unchanged control passes |
| `reproducibility_op007.json` | two clean builds and exports, identical GLB and build info |
| `op007_measures.json` | foliage colour, fine contrast and broad light against OP006 and the painted oak; wood frames; figures from the check |
| `op007_comparison.png` | essential: reference, OP006 and OP007 at play size, the crown x3 beside the reference's oak, warm, clay, 31 degree view |
| `op007_views.png` | from behind and from below, colour and clay |
| `op007_close.png` | lowest front cluster (front, leaf profile, below) and left low cluster at 600 px per metre; colour, warm, clay |
| `op007_manifest.json` | every part with its role, size and sha256, and the scripts; fails on a missing, extra or duplicate part |
| `renders/` | 50 frames and `op007_frame_layout.json` |

Essential frames: `renders/op007_color_front.png` and `renders/op007_clay_front.png` (the front view at play size),
`renders/op007_color_side31.png` and `renders/op007_clay_side31.png` (the 31 degree view), and
`op007_comparison.png`.

## Units, pivot and axes

Metres. glTF +Y up, front towards Godot +Z; in Blender Z up, front towards -Y, and Godot (x, y, z) is Blender
(x, -z, y). The pivot is on the ground under the trunk's foot, as in OP002 to OP006; the root has no transform.
Bounds of the whole tree (Blender): x -1.7506 to 1.1714, y -1.1867 to 1.4429, z -0.02 to 3.46 m.

## Bounds and clearance

| Foliage (Blender) | OP006 | OP007 | Limit |
|---|---|---|---|
| +X (the tent's side) | 1.1926 | 1.1714 | no further than OP006 |
| -X | -1.7361 | -1.7506 (1.4 cm out) | 3 cm |
| -Y (front) | -1.1590 | -1.1867 (2.8 cm out) | 3 cm |
| +Y (back) | 1.4306 | 1.4429 (1.2 cm out) | 3 cm |
| top | 3.4459 | 3.4600 (1.4 cm up) | 3 cm |
| lowest corner | 1.8628 | 1.8640 | no lower than OP006 |
| lowest leaf | 1.8628 | 1.8640 | |
| lowest volume | 1.9348 | 1.9348 | |
| lowest, right quarter (+X) | 2.0954 | 2.0653 | |
| lowest, back quarter | 1.9293 | 1.9328 | |
| lowest, left quarter | 1.8628 | 1.8640 | |
| lowest, front quarter | 2.0226 | 2.0292 | |
| lowest within 0.8 m of the axis | 2.0122 | 1.9756 | |
| lowest within 1.2 m of the axis | 1.9185 | 1.8911 | |

The clearance rule is local: no OP007 corner is lower than OP006's lowest foliage in the 3 by 3 plan cells of
0.25 m round it. Inside that rule the curled tips can still hang up to the lowest point of a neighbouring cell, so
the lowest foliage within 0.8 m of the axis is 3.7 cm lower than OP006's and the right quarter's lowest is 3.0 cm
lower. All of it stays above 1.86 m, against the 1.40 m check figure. See issue 5.

## Visible gaps and the fork (mask frames, 112.5 px per metre)

| | OP006 front | OP007 front | OP006 31 degrees | OP007 31 degrees |
|---|---|---|---|---|
| wood pixels | 13,700 | 13,975 | 15,028 | 15,386 |
| wood pixels above 1.80 m at the pivot (boughs and forks) | 766 | 996 | 1,282 | 1,611 |
| leaf pixels | 40,245 | 37,496 | 36,556 | 33,654 |
| supporting volume pixels | 4,570 | 7,495 | 3,986 | 6,767 |
| volume share of the foliage's pixels | 10.2 % | 16.7 % | 9.8 % | 16.7 % |
| see-through pixels enclosed by the tree | 1,817 | 2,233 | 1,701 | 2,265 |

## Measures at play size (front and 31 degree views, foliage pixels less 2 px at every edge)

| | share over luminance 150 | fine contrast | broad light SD | p50 | p90 |
|---|---|---|---|---|---|
| OP006 colour, front | 0.339 | 8.79 | 39.14 | `5A7B2F` | `C8DA4E` |
| OP007 colour, front | 0.285 | 9.61 | 37.91 | `56752D` | `C9D950` |
| OP006 warm, front | 0.311 | 8.29 | 36.99 | `5D7525` | `CCCD3C` |
| OP007 warm, front | 0.260 | 9.04 | 35.66 | `576F23` | `CDCC3E` |
| OP006 colour, 31 degrees | 0.279 | 8.14 | 40.16 | `4F6C29` | `C2D44F` |
| OP007 colour, 31 degrees | 0.237 | 9.10 | 37.94 | `4A6526` | `C2D251` |
| painted oak (112.5 px per metre) | 0.296 | 6.92 | 46.37 | `5B7327` | `EBE54F` |

The painting has its own light, view and softness; its numbers place the two trees, they are not a target.

## Checks (Blender and plain Python, not Godot)

- `verify_prop.py`, PASS: two parts, materials `oak_op007_bark` and `oak_op007_foliage`, 68,757 triangles under
  90,000, no camera, light, animation or skin, images embedded, pivot on the ground.
- `check_op007.py`, PASS: parts, identity, wood_unchanged, bark_unchanged, palette_unchanged, volumes_kept, leaves,
  budget, bounds, clearance, tent_gap, fork_seen, openings.
- `damage_op007.py`, PASS: a trunk vertex moved 1 mm fails wood_unchanged; one byte of the bark PNG fails
  bark_unchanged; one byte of the palette PNG fails palette_unchanged; a volume corner moved 1 mm fails
  volumes_kept; the lowest leaf moved 5 cm down fails bounds and clearance; the leaf nearest the tent moved 5 cm
  towards it fails bounds and tent_gap. The unchanged control passes.
- Reproducibility: two clean builds and exports give the same GLB and build info.
- `op007_manifest.py`, PASS: every part named once, no unnamed file, no two parts with the same bytes, frame sizes.

## Known issues and mismatches in the intended visual fit

1. More of the supporting volume shows between the leaves: 16.7 % of the foliage's pixels in both views against
   OP006's 10.2 % and 9.8 %. Tapering leaves cover less area than OP004's near-round ones, and the clearance and
   fork limits leave 145 leaves out. In colour the volume reads as dark green between sprays; in clay it shows as
   smooth patches, mostly on the lower and shaded sides.
2. Fewer leaves: 2,180 against 2,452. The extra triangle per leaf (20 against 18) and the budget set the count.
3. Fine contrast rose from 8.79 to 9.61 in the front colour frame (painting 6.92) and broad light fell from 39.14 to
   37.91 (painting 46.37). The individual leaves and their gaps read more clearly than OP006's scales; the crown's
   large light shapes are a little weaker, not stronger. The bright share fell from 0.339 to 0.285 (painting 0.296).
4. At 600 px per metre the tips read pointed rather than rounded: the outline's last pair sits at 89 % of the
   length and 21 % of the width before the tip point. At play size the leaves read as tapering ovals.
5. Clearance is held per 0.25 m cell with its neighbours, not per point: under the right quarter the lowest foliage
   is 3.0 cm lower than OP006's and within 0.8 m of the axis 3.7 cm lower. Codex's Godot clearance test is the
   judge.
6. The crown grows up to 2.8 cm on -Y, 1.4 cm on -X and at the top, 1.2 cm on +Y, inside the 3 cm allowance;
   nowhere towards the tent.
7. Each leaf is still one flat palette colour per side (column = light), as OP004 to OP006; the gradient runs only
   along the leaf (the row).
8. Not tested in Godot. Every frame here is a Blender render under stand-in lights, not a prediction of the native
   frame or of the satin shader's 41.5 % local pigment mix.

## Proposed next action

Codex's native review of OP007 against OP006 in the playable view, the 31 degree view and the clearance test. If
the bare volume (issue 1) reads as flat patches in Godot, the bounded follow-up is a volume-only darkening in the
palette's lower columns or more, smaller fill leaves on the lower sides, within the same budget. Fable stops here.

## Provenance and licence

Built by the Claude production session with Blender 3.5.1 and the scripts below. The wood and both materials are
OP006's objects, appended from `oak_op006.blend`; the layout and the supporting volumes come from OP004's code with
OP004's seed; the leaves are computed by `build_oak_op007.py`. No third-party mesh, texture, scan, generator output
or purchased asset is in the file. No paid service and no upload was used. The approved reference was looked at and
measured; crops of it appear in the comparison sheet, read from Codex's branch at run time with `git cat-file`, and
no pixel of it is in the asset. Original work made for this project; it carries the repository's terms and no
third-party licence.

## Rebuild

From the repo root, with `P=art_source/handoff/claude_production/ENV-003` and `D=$P/oak_op007`:

1. `blender -t 1 -b --factory-startup --python-exit-code 1 -P $P/scripts/build_oak_op007.py -- $D $P/oak_op006/oak_op006.blend`
2. `blender -t 1 -b $D/oak_op007.blend --python-exit-code 1 -P $P/../ENV-004/scripts/export_glb.py -- $D/oak_op007.glb`
3. `blender -b --factory-startup --python-exit-code 1 -P $P/../ENV-004/scripts/verify_prop.py -- $D/oak_op007.glb $D/manifest_op007.json $D/verify_op007.json`
4. `blender -b --factory-startup --python-exit-code 1 -P $P/scripts/render_oak_op007.py -- $D/oak_op007.glb $P/oak_op006/oak_op006.glb $D/renders 96`
5. `python3 $P/scripts/check_op007.py $D/oak_op007.glb $P/oak_op006/oak_op006.glb $D/oak_op007_build_info.json $D/renders $D/check_op007.json`
6. `python3 $P/scripts/damage_op007.py $D/oak_op007.glb $P/oak_op006/oak_op006.glb $D/oak_op007_build_info.json $D/renders <scratch dir> $D/damage_op007.json`
7. `python3 $P/scripts/op007_sheet.py $D $D/renders` (run inside the repository: it reads the reference with `git cat-file`)
8. `python3 $P/scripts/op007_manifest.py $D`
