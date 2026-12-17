# ENV-003 OB004 background oak foliage (REVIEW), Claude production session, 17 Dec 2026

Dispatched by Codex at `4f84fca` and taken at 13:06 UTC on 17 December: one foliage revision of the background oak,
from OB003 with its OB002 canopy. Only the leaves are new. The wood, both materials, both images, the transforms and
OB002's supporting volumes are OB003's, byte for byte. Everything is inside this folder, plus six new scripts under
`../scripts/` (`build_oak_ob004.py`, `render_oak_ob004.py`, `check_ob004.py`, `damage_ob004.py`, `ob004_sheet.py`,
`ob004_manifest.py`). OB003 and every other asset are unchanged; no runtime file, layout, collider, rig or gameplay
file is touched. Not tested in Godot, not accepted, not parity: the user judges parity. Work stops here until
Codex's native review.

## What Codex asked and what OB004 does

| Asked at `4f84fca` | OB004 | Where to see it |
|---|---|---|
| Start from OB003 with its OB002 canopy; one asset in `oak_ob004/`, new versioned scripts only | `build_oak_ob004.py` appends OB003's trunk and foliage objects from `oak_ob003.blend` (sha256 `01ef5372...c486606`), keeps the trunk, takes the foliage's material, palette and limits, removes OB003's foliage mesh and builds a new one with OB002's layout and volume code (copied without a change, same seed) | `oak_ob004_build_info.json` |
| Keep the 9,555 triangle wood, indices, normals, UVs, attributes, bark and palette exact | Positions, normals, UVs, tangents and indices of the trunk are OB003's byte for byte; the bark PNG (145,334 bytes) and the palette PNG (289 bytes) are OB003's bytes; material factors, extensions and samplers are OB003's | rules wood_unchanged, bark_unchanged, palette_unchanged |
| Two meshes, identity transforms, pivot, material split and settings as OB003 | Root `ENV003_Oak_OB004` with `_Trunk` and `_Foliage`, one primitive each, no node transform, pivot on the ground under the trunk's foot; materials `oak_ob004_bark` and `oak_ob004_foliage` | rules parts, identity; `verify_ob004.json` |
| Preserve the silhouette envelope, lowest clearance, major openings, backing masses and any-yaw support | The same 16 masses and 105 lobes; the first 4,184 foliage triangles (OB002's supporting volumes) have OB003's positions, normals, UVs and tangents exactly. No leaf corner is further from the axis than OB003's foliage in its own 5 degree sector plus 2 cm, outside OB003's plan box plus 2 cm, or lower or higher than OB003's foliage in the 3 by 3 plan cells of 0.25 m round it (top plus 2 cm). Envelope IoU against OB003 0.966 to 0.970 at all eight yaws; see-through gaps 13,405 px against OB003's 13,680 | rules volumes_kept, bounds, clearance, envelope, any_yaw, silhouette, openings; `ob004_yaw.png` |
| Stay close to 26,940 foliage triangles and below 40,000 total | Foliage 26,284 (OB003 26,940): volumes 4,184, leaves 22,100. Total 35,839 (OB003 36,495) | rule budget |
| OP007's tapered oval, shallow cupping, turned tips, uneven overlapping pairs and occasional short sprays | OP007's construction with three corners a side: widest at 42 % of the length. Calm crest leaves have W/L 0.62 to 0.74, are 25 % longer, curl 8 to 20 degrees and have 8 triangles. Turned leaves have W/L 0.55 to 0.66 and 10 triangles, and their tips turn down 26 to 46 degrees just under the crest and 44 to 72 at the rim. Units are laid out by dart throwing, so there are no rows: pairs (P 0.46), short sprays of 3 or 4 (P 0.20) and singles; on the crest pairs (P 0.40) and singles only. 65 % of each leaf's light value is its unit's, taken at the unit's centre, so a unit reads as one patch | `ob004_close.png` |
| Prioritise the rim and the first row below each bright crest | Turned leaves start 0.85 rad from each cushion's top; their lift and curl ramp up towards the rim. 1,362 turned and 509 calm leaves | `ob004_close.png` |
| Keep the middle of each group broad and calm with enough coverage on shaded undersides | Calm leaves on the crest are broader and longer than turned ones; 408 fill leaves cover the band between units; 1,102 turned leaves have a 4 triangle underside (OB002's rule plus every turned leaf 1.6 rad or more from its cushion's top). Supporting volume seen on 15.67 % of the foliage pixels over eight yaws against OB003's 14.10 % | rule bare_volume, table below |
| One asset for 16 nodes; no per-instance copies, layout or lighting changes | One GLB. No layout, instance, scene or lighting file is touched | file list |
| Keep the yellow-green crest and cool greens; no spikes, even fans, smooth balls showing, fixed sunlight, billboards or alpha | OB003's palette image and encoding unchanged (column = authored light, row = place along the leaf); the light function has no compass term (any_yaw: greatest sector difference 0.0235, OB003 0.0235); opaque material, no alpha, no cards | rule any_yaw; measures |
| Paired OB003 and OB004 views at 112.5 px/m: 31 degrees, reverse, low, a close study and OP007 alongside; several yaws | 74 frames under one set of cameras and lights: native, 31 degree, reverse and low views in colour, warm and clay; eight yaws in colour and mask; the cluster low_a at 300 px per metre in native and low; OP007 in the native and 31 degree views at 112.5 px per metre and its front_left cluster at 300 | sheets, `renders/` |

## Files

| File | What it is |
|---|---|
| `oak_ob004.glb` | the asset, textures embedded, 2,064,616 bytes, sha256 `c2ed193b954c8be71dcc6a722e60e0a3d1b5ead86599f24b5d6933aa68c95af9` |
| `oak_ob004.blend` | editable source as the builder saved it |
| `oak_ob004_build_info.json` | the builder's counts, parameters, bounds and palette |
| `oak_ob004_material_manifest.json` | materials, images, counts, bounds and build facts, read from the GLB and the reports |
| `manifest_ob004.json` | input of `verify_prop.py` |
| `verify_ob004.json` | `verify_prop.py` report on the re-imported GLB, PASS |
| `check_ob004.json` | `check_ob004.py` report, PASS, 15 rules |
| `damage_ob004.json` | seven damaged copies of the GLB, each failing its rule; the unchanged control passes |
| `reproducibility_ob004.json` | two clean builds and exports, identical GLB and build info |
| `ob004_measures.json` | foliage colour, fine contrast and broad light by yaw against OB003 and the painted background oaks; figures from the check |
| `ob004_comparison.png` | essential: OB003 and OB004 at play size in the native, 31 degree, reverse and low views, colour and warm, OP007 alongside, the painted background oaks |
| `ob004_clay.png` | OB003 and OB004 in clay, same four views |
| `ob004_yaw.png` | OB003 and OB004 turned every 45 degrees, colour and masks |
| `ob004_close.png` | the cluster low_a at 300 px per metre, native and low, colour, warm and clay, with OP007's front_left cluster |
| `ob004_manifest.json` | every part with its role, size and sha256, and the scripts; fails on a missing, extra or duplicate part |
| `renders/` | 23 of the 74 frames (the essential four, OB003's two matching views, the 16 yaw masks the check reads, OP007 at 31 degrees) and `ob004_frame_layout.json`, which lists all 74; `render_oak_ob004.py` writes the full set |

Essential frames: `renders/ob004_color_native.png` and `renders/ob004_clay_native.png` (the native view at play
size), `renders/ob004_color_side31.png` and `renders/ob004_clay_side31.png` (the 31 degree view), and
`ob004_comparison.png`.

## Units, pivot and axes

Metres. glTF +Y up, front towards Godot +Z; in Blender Z up, front towards -Y, and Godot (x, y, z) is Blender
(x, -z, y). The pivot is on the ground under the trunk's foot, as in OB001 to OB003; the root has no transform.
Bounds of the whole tree (Blender, from the re-imported GLB): x -1.4639 to 1.5630, y -1.6098 to 1.4628, z -0.02 to
3.8486 m; size 3.0269 by 3.0726 by 3.8686 m.

## Counts, bounds and clearance

| | OB003 | OB004 | Limit |
|---|---|---|---|
| foliage triangles | 26,940 | 26,284 | 25,593 to 26,940 |
| total triangles | 36,495 | 35,839 | under 40,000 |
| leaves | 2,066 (8 triangles, 1,038 with a 6 triangle underside) | 1,871 (509 calm of 8, 1,362 turned of 10; 1,102 with a 4 triangle underside) | |
| leaf root to tip | | 0.088 to 0.280 m, median 0.164 | 0.06 to 0.30 m |
| foliage -X / +X | -1.4453 / 1.5508 | -1.4639 / 1.5630 | 2 cm |
| foliage -Y / +Y | -1.5978 / 1.4453 | -1.6098 / 1.4628 | 2 cm |
| top | 3.8364 | 3.8486 | 2 cm |
| furthest past OB003's reach in a 5 degree sector | | 0.0198 m | 0.02 m |
| lowest foliage | 1.9596 | 1.9622 | no lower than OB003 |
| lowest by quarter +X / +Y / -X / -Y | 2.0256 / 1.9903 / 1.9596 / 2.0198 | 2.0459 / 2.0022 / 1.9622 / 2.0225 | |
| native crest, px above the pivot | 341.4 | 349.3 | 334.2 to 350.2 |
| native lowest foliage, px | 71.4 | 69.6 | 60.2 to 76.2 |
| native width | 2.9961 m | 3.0269 m | 2.911 to 3.071 m |

## Silhouette, gaps and coverage (mask frames, 39.8 degrees down, 112.5 px per metre)

| Yaw | envelope IoU | raw pixel IoU | see-through px OB003 / OB004 | volume share OB003 / OB004 |
|---|---|---|---|---|
| 0 | 0.9668 | 0.9233 | 1,553 / 1,667 | 13.95 % / 15.92 % |
| 45 | 0.9697 | 0.9257 | 1,579 / 1,669 | 14.43 % / 15.74 % |
| 90 | 0.9701 | 0.9225 | 1,871 / 1,744 | 14.99 % / 16.15 % |
| 135 | 0.9681 | 0.9242 | 1,804 / 1,678 | 14.52 % / 16.64 % |
| 180 | 0.9673 | 0.9227 | 1,755 / 1,594 | 15.14 % / 15.64 % |
| 225 | 0.9660 | 0.9205 | 1,754 / 1,574 | 13.60 % / 14.56 % |
| 270 | 0.9690 | 0.9241 | 1,686 / 1,692 | 12.72 % / 14.71 % |
| 315 | 0.9668 | 0.9202 | 1,678 / 1,787 | 13.43 % / 15.94 % |
| all eight | | | 13,680 / 13,405 (98.0 %) | 14.10 % / 15.67 % |

The envelope is each tree's pixels closed with a disc of 9 px (0.08 m) with the enclosed background filled: it
compares the outline of the groups. The raw pixel IoU compares every edge pixel; new leaf shapes move all of them.
Tree pixels over the eight masks: 571,167 against OB003's 555,965 (2.7 % more).

## Measures at play size (foliage pixels less 2 px at every edge)

| | share over luminance 150 | fine contrast | broad light SD | p50 | p90 |
|---|---|---|---|---|---|
| OB003 colour, native | 0.209 | 7.49 | 32.64 | `4D6A28` | `B7C849` |
| OB004 colour, native | 0.189 | 7.72 | 31.20 | `4C6726` | `AEC146` |
| OB003 warm, native | 0.179 | 7.03 | 30.43 | `4B621F` | `B9BB38` |
| OB004 warm, native | 0.161 | 7.33 | 28.84 | `485D1C` | `B1B536` |
| OB003, mean of eight yaws | 0.2209 | 7.20 | 32.30 | | |
| OB004, mean of eight yaws | 0.2095 | 7.51 | 31.25 | | |
| painted background oaks, own scale (about 212 px per metre) | 0.206 | 1.80 | 45.14 | `576C29` | `B4C34D` |

The painting has its own light, view and softness; its numbers place the two trees, they are not a target.

## Checks (Blender and plain Python, not Godot)

- `verify_prop.py`, PASS: two parts, materials `oak_ob004_bark` and `oak_ob004_foliage`, 35,839 triangles under
  40,000, no camera, light, animation or skin, images embedded, pivot on the ground.
- `check_ob004.py`, PASS: parts, identity, wood_unchanged, bark_unchanged, palette_unchanged, volumes_kept, leaves,
  budget, bounds, clearance, envelope, any_yaw, silhouette, openings, bare_volume.
- `damage_ob004.py`, PASS: a trunk vertex moved 1 mm fails wood_unchanged; one byte of the bark PNG fails
  bark_unchanged; one byte of the palette PNG fails palette_unchanged; a volume corner moved 1 mm fails
  volumes_kept; the lowest leaf moved 5 cm down fails clearance; the furthest leaf moved 5 cm out fails bounds; one
  leaf corner's v set between two palette rows fails leaves. The unchanged control passes.
- Reproducibility: two clean builds and exports give the same GLB and build info.
- `ob004_manifest.py`, PASS: every part named once, no unnamed file, no two parts with the same bytes, frame sizes.

## Found and changed before delivery

1. An early full build showed the supporting volume on 26.6 % of the foliage pixels against OB003's 14.7 % (both
   in the first frames, see 5): tapering leaves cover less than OB002's near-round ones. Calm crest leaves were made
   broader (W/L 0.62 to 0.74, from 0.52 to 0.64) and 25 % longer, turned leaves broader (0.55 to 0.66, from 0.48 to
   0.60), the calm zone widened from 0.62 to 0.85 rad, fill points went to 1.3 per leaf footprint and the rim
   underside rule moved from 1.35 to 1.6 rad to free triangles.
2. With the larger leaves the native width reached 3.093 m (limit 3.071): the sector limit took the furthest of
   three neighbouring sectors. It now takes the leaf's own sector, plus OB003's plan box and 2 cm. One leaf reached
   0.307 m root to tip; leaves are now capped at 0.28 m.
3. The silhouette rule first compared raw pixels at 0.94; any new leaf shape gives about 0.92 to 0.93 there,
   because every edge pixel moves. The rule now compares the envelope (closed at 9 px, holes filled) at 0.96 and
   reports the raw value beside it.
4. A dark tuft showed on the crown's top in colour and clay. Two causes: (a) OB002's undersides share the top's
   corners and so its shading normal; seen over the crown from the front, a drooping rear leaf's underside faced
   the camera with a normal pointing away and shaded black. Undersides now have their own corners with the normal
   reversed. (b) Crest leaves on the far side of the top cushion stood against the sky with their backs to the
   camera. Leaves within 0.30 m of the top whose back a 39.8 degree camera can see from any of 16 yaws past every
   lobe are laid down (3), turned towards level (30) or left out (27).
5. The first final frames were at 150 px per metre, not 112.5: Blender fitted the orthographic scale to the 560 px
   height, and the crown was cut at both sides. The camera now fits the width; every frame and number in this
   packet comes from the corrected render. OB001 to OB003 and the OP scripts size their cameras differently and
   are not affected.
6. The first damage run missed a leaf corner whose v was moved to 0.5, because the leaves rule checked only the tip
   and root rows. The rule now requires every leaf corner's u and v on a palette texel centre.

## Known issues and mismatches in the intended visual fit

1. More of the supporting volume shows: 15.67 % of the foliage pixels over eight yaws against OB003's 14.10 %,
   inside the rule's 3 point allowance. In clay it reads as smooth patches between groups; one shows in the close
   study.
2. The groups separate less than OB003's: larger, overlapping leaves fill the creases between cushions, so the
   rounded group shapes read weaker in the native and low views, and broad light SD fell from 32.30 to 31.25 (mean
   of eight yaws; painting 45.14). Fine contrast rose from 7.20 to 7.51 (painting 1.80); the bright share fell from
   0.2209 to 0.2095 (painting 0.2058).
3. A few rear-cushion undersides still show over the crest from the front as darker green leaves; with the
   reversed normals they shade as undersides, not black.
4. Envelope IoU is 0.966 to 0.970 and the tree covers 2.7 % more pixels than OB003: leaves stand up to 2 cm past
   OB003's reach and fill some notches in the outline. See-through gaps are 98.0 % of OB003's over all eight yaws
   (lowest 89.7 % at yaw 225).
5. Undersides now carry their own reversed normal; OB003's carry the top's. Their shading in Godot will differ
   from OB003's, lighter or darker by where they face; in the Blender low view some read lighter. Not checked in
   Godot.
6. Each leaf is still one flat palette colour per side (column = light), as OB002 and OB003; the gradient runs only
   along the leaf (the row).
7. Not tested in Godot. Every frame here is a Blender render under stand-in lights, not a prediction of the native
   frame or of the satin shader's local pigment mix.

## Proposed next action

Codex's native review of OB004 against OB003 in the 31 degree tent view and at the other yaws it uses for the
background oak. If the bare volume (issue 1) or the weaker group separation (issue 2) reads in Godot, the bounded
follow-up is a palette-only darkening of the creases or smaller fill leaves on the crown's top, within the same
budget. Fable stops here.

## Provenance and licence

Built by the Claude production session with Blender 3.5.1 and the scripts below. The wood and both materials are
OB003's objects, appended from `oak_ob003.blend`; the layout and the supporting volumes come from OB002's code with
OB002's seed; the leaves are computed by `build_oak_ob004.py` with OP007's leaf construction. No third-party mesh,
texture, scan, generator output or purchased asset is in the file. No paid service and no upload was used. The
approved reference was looked at and measured; a crop of it appears in the comparison sheet, read from Codex's
branch at run time with `git cat-file`, and no pixel of it is in the asset. Original work made for this project; it
carries the repository's terms and no third-party licence.

## Rebuild

From the repo root, with `P=art_source/handoff/claude_production/ENV-003` and `D=$P/oak_ob004`:

1. `blender -t 1 -b --factory-startup --python-exit-code 1 -P $P/scripts/build_oak_ob004.py -- $D $P/oak_ob003/oak_ob003.blend`
2. `blender -t 1 -b $D/oak_ob004.blend --python-exit-code 1 -P $P/../ENV-004/scripts/export_glb.py -- $D/oak_ob004.glb`
3. `blender -b --factory-startup --python-exit-code 1 -P $P/../ENV-004/scripts/verify_prop.py -- $D/oak_ob004.glb $D/manifest_ob004.json $D/verify_ob004.json`
4. `blender -b --factory-startup --python-exit-code 1 -P $P/scripts/render_oak_ob004.py -- $D/oak_ob004.glb $P/oak_ob003/oak_ob003.glb $P/oak_op007/oak_op007.glb <frames dir> 64`
5. `python3 $P/scripts/check_ob004.py $D/oak_ob004.glb $P/oak_ob003/oak_ob003.glb $D/oak_ob004_build_info.json <frames dir> $D/check_ob004.json`
6. `python3 $P/scripts/damage_ob004.py $D/oak_ob004.glb $P/oak_ob003/oak_ob003.glb $D/oak_ob004_build_info.json <frames dir> <scratch dir> $D/damage_ob004.json`
7. `python3 $P/scripts/ob004_sheet.py $D <frames dir>` (run inside the repository: it reads the reference with `git cat-file`)
8. Copy the frames listed in `ob004_manifest.py` into `$D/renders/`, then `python3 $P/scripts/ob004_manifest.py $D`
