# ENV-003 OP005 oak trunk and root flare (REVIEW), Claude production session, 16 Dec 2026

Dispatched by Codex at `ab25ce5` and taken at 20:06 UTC on 16 December: one revision of the interactive oak left of
the tent, from OP004: the lower trunk, the root flare, the wood's texture coordinates and the bark image. Everything
is inside this folder, plus six new scripts under `../scripts/`. OP004 and every other asset are unchanged; no
runtime file, layout, collider, rig or gameplay file is touched. Not tested in Godot, not accepted, not parity: the
user judges parity. Work stops here until Codex's review.

## What Codex asked and what OP005 does

| Asked at `ab25ce5` | OP005 | Where to see it |
|---|---|---|
| Start from OP004; change the wood mesh, its UVs and the bark albedo only | The foliage is OP004's object. OP004's wood faces whose lowest corner is at 1.30 m or higher are kept (5,185 faces, 5,270 of OP004's 7,607 triangles); everything below is new. The bark image changes in rows 0 to 117 of 1,024 only | rules foliage_frozen, wood_kept, colours |
| Keep OP004's foliage mesh (58,199 triangles), normals, palette, materials, pivot, two meshes, opaque bark, shader inputs, identity transforms and buried contact | Read straight from both GLB files, the foliage's transform, positions, normals, tangents, UVs, indices, material factors and palette bytes equal OP004's. The bark material's factors, alpha mode and sides equal OP004's; every node has an identity transform; two meshes with one primitive each. The new wood starts at -0.02 m, buried as OP004's | rules foliage_frozen, material, tangents |
| Give the trunk weight at the ground: a few unequal, softly rounded buttresses up the lower trunk | The trunk from -0.02 to 1.12 m is one smooth surface from a distance field. Its axis follows OP002's trunk points; its section narrows from 0.33 m in radius at the ground to 0.242 m at 0.70 to 0.85 m and carries three soft lobes in different directions (0.050, 0.030 and 0.014 m at the ground, gone by 1.05 m). Six roots join it with a smooth union and rise up it as buttresses: their ridges end 0.38 to 0.98 m up. Width at 0.45 m: 0.575 by 0.576 m (OP004 0.467 by 0.506 m) | `op005_foot.png`, rule trunk |
| Feet tapering into the grass at different lengths | Six roots at 48, 118, 186, 243, 298 and 352 degrees (54 to 70 degrees apart), reaching 0.52 to 0.80 m, each turning 9 to 19 degrees along its length and tapering from 0.13 to 0.20 m in radius to 0.040 to 0.050 m, the toe sunk 0.05 m into the ground. Root top at the knee 0.081 to 0.143 m. Across the roots at 0.03 m: 1.267 by 1.018 m in one piece (OP004 0.999 by 1.042 m in three pieces) | `op005_foot.png`, root sections below |
| Warm bark grain flowing round the fork and into the roots | Below 1.40 m every corner takes OP002's trunk mapping: u three tiles round the trunk axis from the back (+Y), v the axis length from the ground over 4.2 m. From 1.40 to 1.80 m OP004's own UVs blend into it; from 1.80 m up they are OP004's. UV seams below 1.40 m: 0 m (OP004 28.8 m). The bark image is OP002's bark function with a new foot: an earth band of 0.40 over 0.06 m (OP004 0.45 over 0.16 m) and an extra wander of the grain (0.035 at a period of 0.11 m, fading over the lowest 0.5 m) | rule grain, `op005_wood_clearance.png` |
| No skirt, radial spokes, stamped stripes or painted directional light | The roots differ in angle, reach, height, turn and taper, and the ground shows between them from 0.45 m out (root sections below). The bark image carries no light: its only change is at the foot. Its grain repeats three times round the trunk, as OP004's | root sections, clay frames |
| A visible improvement at gameplay size | Width of the wood on screen in the native projection at 0.45 m: 0.693 m (OP004 0.467 m); at 0.80 m 0.547 m (0.453 m); at 1.10 m 0.502 m (0.462 m) | `op005_comparison.png` |
| Keep OP004's root footprint envelope | Within 0.20 m of OP004's extent on every side: 0.186 m further to the left (-X), 0.082 m to the right, front and back inside OP004's. The wood below 0.30 m stays inside the foliage's plan bounds. See known issue 1 | rule footprint |
| Keep branch attachments | Every corner of OP004's wood at 1.39 m or higher is in OP005 at the same place, and no other; normals there within 0.08 degrees; UVs from 1.80 m up equal. Fork at 1.78 m, three pieces at 1.90 m, as OP004 | rules wood_kept, fork |
| Keep the tent gap | 0.111 m of screen distance, as OP004 (foliage unchanged) | rule tent_gap |
| Keep player and head clearance, including the 0.29 m radial limit at 0.9 to 1.4 m | 0.2771 m (OP004 0.2771 m). Clearance table below | rule clearance |
| Test leg and boot clearance round the new low roots; label any body proxy's assumptions | A leg and boot proxy with ASSUMED sizes (below). No wood in the leg zone (OP004: 208 samples, up to 0.139 m). Where a boot can stand the wood reaches 0.121 m (OP004 0.147 m) | rule legs, `op005_wood_clearance.png` |
| No collision or placement change | The GLB has no collider; nothing outside this folder and `../scripts/` changes | |
| Under 90k triangles | 69,356 (OP004 65,806): wood 11,157 (OP004 7,607), foliage 58,199 | rule budget |
| Report open edges, normals, root sections, grain continuity and unresolved crossings | Tables below | rule lower_wood, grain |
| Compare OP004 and OP005 at 112.5 px per metre, 39.8 degrees down and 35.7 down with 12 yaw, plus reverse, low, clay and close up | 64 frames under one set of cameras and lights, both trees in the same place | the four sheets |
| Editable source, self-contained `oak_op005.glb`, paired renders, provenance, notes, validation, material manifest and hashes | All in this folder | table below |

## Files

| File | What |
|---|---|
| `oak_op005.glb` | the asset, glTF binary, 3,255,100 bytes, both images embedded. sha256 `e8e68304dba3b1170a7a155591735f6791f3c7f624484e44952df5f53d337f18` |
| `oak_op005.blend` | editable source as the builder saved it |
| `oak_op005_build_info.json` | the builder's counts, parameters, bark UV and bark image facts |
| `manifest_op005.json` | input of `verify_prop.py` |
| `verify_op005.json` | `verify_prop.py` report on the re-imported GLB, PASS |
| `check_op005.json` | `check_op005.py` report, PASS on 20 rules |
| `damage_op005.json` | 16 copies of the GLB from `damage_op005.py` and the check's result on each |
| `reproducibility_op005.json` | two separate builds and exports: the same GLB sha256 and the same build info |
| `op005_measures.json` | wood width on screen, wood colour against the painted trunk, wood frames, by `op005_sheet.py` |
| `oak_op005_material_manifest.json` | materials, images, counts, bounds, frozen foliage, kept wood, clearance, provenance and licence |
| `op005_manifest.json` | every part of the packet with its role, size and sha256, and the nine scripts with theirs. `op005_manifest.py` stops if a named part is missing, doubled, unnamed or not PASS |
| `op005_comparison.png` | the comparison sheet: the reference at 112.5 px per metre beside OP004 and OP005 native without stand-ins; the trunk and roots of all three magnified 3 times; warm, clay and the composition view |
| `op005_views.png` | with the stand-ins: native, composition view, from behind and low view, colour, warm and clay, OP004 beside OP005 |
| `op005_foot.png` | trunk and roots at 280 px per metre (shown at 210): native, composition, from behind and low, in colour, warm and clay |
| `op005_wood_clearance.png` | both trees' wood under one camera and their difference; the clearance frames; the leg and boot proxy at contact |
| `renders/` | all 64 frames and `op005_frame_layout.json` |

Essential frames: `renders/op005_clay_native_bare.png`, `renders/op005_color_native_bare.png` (reference
projection), `renders/op005_clay_comp_bare.png`, `renders/op005_color_comp_bare.png` (composition view as
alternate) and `op005_comparison.png`. The `_bare` frames leave out the check figures and the tent, which stand in
front of the trunk; the same frames with them are in `renders/` too.

## Units, pivot and axes

- Metres at scale 1. glTF +Y up, front towards Godot +Z. In Blender Z up, front towards -Y.
- Pivot on the ground under the trunk's foot, as OP002 to OP004. Root, trunk and foliage transforms identity.
- Bounds in Godot axes from the re-imported GLB: X -1.736 to +1.193, Y -0.020 to +3.446, Z -1.431 to +1.159 m,
  the same as OP004's: the crown sets them, and the roots stay inside its plan.
- No camera, light, collider, rig, action or script. No rig exists, so there is no rig-preservation evidence.
- The authored foliage light is OP004's and assumes the tree stands as delivered. Place it unrotated.

## Clearance (check figure at contact, 0.579 m from the pivot)

| Measure | Limit | OP004 | OP005 |
|---|---|---|---|
| Furthest wood from the axis, 0.90 to 1.40 m | 0.290 m | 0.2771 m | 0.2771 m |
| Furthest wood from the axis, 0.30 to 1.40 m | 0.309 m | 0.3021 m | 0.3004 m |
| Least gap between head and wood | 0.02 m | 0.055 m | 0.036 m |
| Least gap between body and wood above 0.30 m | 0.02 m | 0.027 m | 0.029 m |
| Lowest foliage | over 1.60 m | 1.863 m | 1.863 m |

## Legs and boots (proxy with ASSUMED sizes)

No player mesh is in this branch, so the check figure gets two legs and two boots of assumed size: legs 0.065 m in
radius from 0.12 to 0.55 m, their axes 0.085 m either side of the figure's axis; boots 0.10 m wide, 0.26 m long and
0.12 m tall, the toe 0.16 m ahead of the leg's axis. The figure stands at contact at any azimuth and faces any way,
so a leg can come to 0.429 m from the tree's axis and a toe to 0.419 m.

| Measure | OP004 | OP005 |
|---|---|---|
| Wood samples in the leg zone (0.12 to 0.55 m high, 0.429 m or more from the axis) | 208 | 0 |
| Highest wood in the leg zone | 0.139 m | none |
| Highest wood 0.419 m or more from the axis (what a boot meets), boot 0.12 m tall | 0.147 m | 0.121 m |
| Highest wood 0.50 m or more from the axis | 0.071 m | 0.105 m |

The legs frames in `op005_wood_clearance.png` show the proxy at contact from the front and the side for both trees.

## Lower wood: open edges, normals and crossings

| Measure (after welding the importer's seam splits) | OP004 | OP005 |
|---|---|---|
| Open edges | 333, the highest at 0.234 m | 495, all at the buried cut (-0.0198 m) |
| Edges with more than two triangles | 8 | 0 |
| Edges used twice the same way | 0 | 0 |
| Triangles below 1.40 m with the normal against the winding | 0 | 0 |
| Pairs of triangles that cross each other below 1.40 m (not neighbours) | 119 | 0 |

The builder records 0 new faces against the field, 0 holes closed by hand, and a top cut at 1.12 m whose 103
corners lie on the plane. Two rings join the new wood to OP004's kept ring at 1.316 to 1.385 m.

## Root sections

The top of the wood round the trunk at a given distance from the axis, as runs of azimuth (0 degrees towards +X,
90 towards +Y, the back). From `check_op005.json`, reported.

| Distance | OP004 | OP005 |
|---|---|---|
| 0.35 m | 6 runs, arcs 0.18 to 0.26 m, tops 0.149 to 0.201 m | 4 runs (the flare still joins neighbouring roots), arcs 0.17 to 0.59 m, tops 0.150 to 0.194 m |
| 0.45 m | 6 runs, arcs 0.17 to 0.19 m, tops 0.112 to 0.123 m | 6 runs, arcs 0.10 to 0.26 m, tops 0.066 to 0.113 m |
| 0.55 m | 6 runs, arcs 0.08 to 0.12 m, tops -0.003 to 0.022 m | 5 runs, arcs 0.13 to 0.20 m, tops 0.058 to 0.100 m |
| 0.65 m | none | 4 runs, arcs 0.07 to 0.16 m, tops -0.006 to 0.064 m |
| 0.75 m | none | 1 run, a toe at the buried cut |

OP004's six roots are close to equal at 0.45 m and end by 0.55 m; OP005's differ in width and height and end
between 0.52 and 0.80 m.

## Grain continuity

| Measure | OP004 | OP005 |
|---|---|---|
| UV seam metres below 1.40 m | 28.8 m | 0 m |
| UV seam metres 1.40 to 1.80 m (offset 2 texels or more) | 6.998 m (6.710 m) | 6.998 m (6.481 m) |
| Corners below 1.30 m off the documented trunk mapping, largest u / v difference | 0.50 tile / 58.6 texels | 0.008 tile / 0 texels |
| Texels per metre on the trunk 0.30 to 1.30 m, most / least stretched direction (median) | 243 / 524 | 243 / 477 |
| The same on the roots below 0.25 m beyond 0.35 m | 38 / 1,495 | 98 / 244 |
| Share of those root triangles under 60 px per metre one way | 100 % | 38 % |

A seam here is an edge whose two triangles disagree in v, or in u by other than whole tiles (the image repeats
every tile in u). The bark image is 256 by 1,024 px.

## Measures at native size

Measured by `op005_sheet.py` in the native frames without stand-ins: the pixels the mask frame marks as wood, less 2
px at every edge, within 0.55 m of the trunk's column. The reference's trunk is the painted bark between the lowest
leaves and the root flare (x 170 to 235, y 490 to 580 of the 2,048 by 1,270 image), reduced to 112.5 px per metre.
Fine contrast and broad light as in OP004's packet, 0 to 255.

| | p10 | p50 | p90 | fine contrast | broad light |
|---|---|---|---|---|---|
| reference trunk | `3A250C` | `533515` | `67441E` | 1.19 | 9.15 |
| OP004 neutral | `4E361E` | `5E4226` | `86613A` | 1.84 | 15.70 |
| OP005 neutral | `51381F` | `604326` | `8E643C` | 1.71 | 15.44 |
| OP004 warm | `52371B` | `614020` | `8E5E2F` | 1.73 | 15.06 |
| OP005 warm | `55381C` | `624020` | `976131` | 1.64 | 15.11 |

The wood counted grows from 11,145 to 12,759 px. Its colour moves by 1 to 3 levels at p10 and p50: the bark image's
mean stays OP004's `996B3C` and only its foot changes. The painted trunk is darker and more saturated at every
percentile and evener (fine contrast 1.19 against 1.71). The painting has its own light, so these numbers place the
two trees and are not a target.

Wood frames (`wood_op004` against `wood_op005`, low direction, 300 px per metre): 135,844 of 480,000 pixels differ.
Above about 1.95 m by at most 3 levels of 255 (light bounced from the new lower wood); from 1.45 to 1.95 m, where
the texture coordinates blend, by at most 18; below, where the wood is new, by up to 107.

## Checks (Blender, not Godot)

- `check_op005.py`, PASS on all 20 rules: OP004's (parts, size, trunk, roots, fork, clearance, bark_uv, colours,
  envelope, tent_gap, wood_seen, budget, tangents) and seven new ones (legs, footprint, lower_wood, grain,
  foliage_frozen, wood_kept, material). The same measures run on OP004's GLB for every comparison above.
- `verify_prop.py`, PASS.
- Damage tests: `damage_op005.py` writes 16 copies of the GLB; the check passes the unchanged control and fails
  all 15 damaged ones, each on the rule it should (`damage_op005.json`). The first run missed one case: a u moved
  by 0.3 tile on a single vertex at 0.6 to 0.8 m passed, because the seam test only compares the two sides of an
  edge. The grain rule now also holds every corner below 1.30 m to the documented trunk mapping, and that copy fails.
- `op005_manifest.py` stopped with exit 1 on 6 of 6 damaged copies of the packet: a frame missing, a stray file,
  two frames with the same bytes, the check report set to FAIL, a damage case recorded as passing, a frame of the
  wrong size.
- Reproducibility: two builds into empty folders give the same GLB, sha256 `e8e68304...d53d337f18`, and the same
  build info.

## Known issues and mismatches in the intended visual fit

1. The roots reach 0.186 m beyond OP004's footprint on the left (-X) and 0.082 m on the right. The check allows
   0.20 m on any side; if "keep the footprint envelope" means OP004's extent exactly, the left root
   (reach 0.80 m) and the right root (0.74 m) are too long.
2. From 0.38 to 0.78 m the clearance limit holds the wood at 0.290 m from the axis: the buttresses and lobes that
   would reach further are cut flat there with a 12 mm blend. In the native frame the trunk's outline runs nearly
   straight over that height.
3. Between 1.40 and 1.80 m, where the new mapping meets OP004's kept fork, 6.998 m of UV seams remain, as in OP004.
4. On the roots the grain is stretched along their length (median 98 px per metre in that direction against 243 on
   the trunk); close up it reads as long streaks.
5. The toes taper to narrow tips; from the low view (10 degrees down) the left and front roots read as thin.
6. Under the proxy a boot can meet a root top of 0.121 m against a boot 0.12 m tall (OP004 0.147 m), so a boot
   placed over a root touches it.
7. The head gap falls from 0.055 to 0.036 m (limit 0.02 m).
8. The wood has 3,550 more triangles than OP004's (11,157 against 7,607).
9. The bark stays lighter and less saturated than the painted trunk (median `604326` against `533515`). Codex asked
   for warm grain at the foot, so the bark's value was not changed.
10. Nothing here was seen in Godot or with Codex's local shader. The warm frames approximate E054 with assumed
    Blender strengths. The tent stand-in's depth and height and the leg and boot proxy are assumed.

## Proposed next action

Codex reviews OP005 natively beside OP004 at the 8 m camera. If the footprint must equal OP004's exactly, a bounded
OP006 shortens the left and right roots by up to 0.19 and 0.08 m with everything else held; if the straight
outline at 0.38 to 0.78 m reads as a column in Godot, OP006 moves the lobes' widest point below 0.38 m. A darker,
more saturated bark towards the painted trunk would be a separate bark-only study.

## Provenance and licence

Built by the Claude production session with Blender 3.5.1 and the scripts below. The foliage and the upper wood are
OP004's objects, appended from `oak_op004.blend` (sha256 `578626d1...5b13c1`). The lower trunk and roots are computed
by `build_oak_op005.py` from a distance field along OP002's trunk axis; the bark image by OP002's bark function with a
new foot, copied into the builder. No third-party mesh, texture, scan, generator output or purchased asset is in the
file. No paid service and no upload was used. The approved reference was looked at and measured; crops of it appear
in the comparison sheet, read from Codex's branch at run time with `git cat-file`, and no pixel of it is in the
asset. Original work made for this project; it carries the repository's terms and no third-party licence.

## Rebuild

From the repo root, with `P=art_source/handoff/claude_production/ENV-003` and `D=$P/oak_op005`:

1. `blender -t 1 -b --factory-startup --python-exit-code 1 -P $P/scripts/build_oak_op005.py -- $D $P/oak_op004/oak_op004.blend`
2. `blender -t 1 -b $D/oak_op005.blend --python-exit-code 1 -P $P/../ENV-004/scripts/export_glb.py -- $D/oak_op005.glb`
3. `blender -b --factory-startup --python-exit-code 1 -P $P/../ENV-004/scripts/verify_prop.py -- $D/oak_op005.glb $D/manifest_op005.json $D/verify_op005.json`
4. `blender -b --factory-startup --python-exit-code 1 -P $P/scripts/check_op005.py -- $D/oak_op005.glb $D/check_op005.json $P/oak_op004/oak_op004.glb $D/oak_op005_build_info.json`
5. `blender -b --factory-startup --python-exit-code 1 -P $P/scripts/render_oak_op005.py -- $D/oak_op005.glb $P/oak_op004/oak_op004.glb $D/renders 96`
6. `python3 $P/scripts/op005_sheet.py $D $D/renders` (run inside the repository: it reads the reference with `git cat-file`)
7. For each mode in `damage_op005.json`: `python3 $P/scripts/damage_op005.py <mode> $D/oak_op005.glb $P/oak_op004/oak_op004.glb <dir>` and step 4 on `<dir>/oak_op005.glb`
8. `python3 $P/scripts/op005_manifest.py $D`
