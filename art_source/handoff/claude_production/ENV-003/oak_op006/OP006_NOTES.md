# ENV-003 OP006 oak clearance and footprint (REVIEW), Claude production session, 16 Dec 2026

Dispatched by Codex at `ed69bed` and taken at 22:06 UTC on 16 December: one clearance revision of the interactive
oak left of the tent, from OP005. The middle trunk is tucked in under Codex's two limits and the roots are shorter
and lower, inside OP004's ground box. Everything is inside this folder, plus six new scripts under `../scripts/`.
OP005 and every other asset are unchanged; no runtime file, layout, collider, rig or gameplay file is touched. Not
tested in Godot, not accepted, not parity: the user judges parity. Work stops here until Codex retests against G001.

## What Codex asked and what OP006 does

Directions below are Codex's: Godot XZ, X = cos(angle), Z = sin(angle). In Blender (Z up, front towards -Y) Godot
0, 75, 180 and 195 degrees are 0, 285, 180 and 165 degrees.

| Asked at `ed69bed` | OP006 | Where to see it |
|---|---|---|
| Start from OP005; new versioned scripts only | `build_oak_op006.py` is `build_oak_op005.py` with an op006 preset. With `OP006_PRESET=op005` it writes OP005's GLB byte for byte (sha256 `e8e68304...d53d337f18`), so every difference to OP005 comes from the preset's values | `reproducibility_op006.json` |
| Keep the OP005 unified flare and root asymmetry | The same six roots at the same directions (48, 118, 186, 243, 298 and 352 degrees in Blender), with the same turns and ridge heights; at the trunk each root is 0 to 10 mm thinner in radius. Each root's centre line now follows one flare profile up the trunk, scaled per root by 0.80 to 1.00, so trunk, flare and roots stay one smooth surface from a distance field. Reach, root height and width still differ per root | `op006_foot.png`, root sections below |
| Tuck in the middle trunk smoothly; radius from the pivot at most 0.264 m at 0.42 to 0.66 m | 0.2588 m at most, at 0.42 m, 5.2 mm inside the limit (OP005 0.2902 m). The trunk's own radius is drawn slimmer from 0.34 to 1.24 m; the builder's clamp is only a safety net and holds 0 % of the surface at every height | rule tuck |
| At most 0.257 m at 1.14 to 1.24 m | 0.2515 m at most, at 1.24 m, 5.5 mm inside (OP005 0.2742 m). The trunk widens again from 1.14 m into OP004's kept ring at 1.316 to 1.385 m, and the cut to the kept wood moves from 1.12 to 1.25 m | rule tuck |
| Blend back into the existing form; preserve the lower lobes; no narrow belt | The equal-area radius falls steadily from 0.401 m at 0.05 m to 0.223 m at 1.00 m and rises to 0.248 m at 1.40 m, with no dip over 2 mm between 0.30 and 1.00 m (OP005 from 0.446 m to 0.246 m). The lobes below 0.30 m stay but are smaller; see known issue 2 | rule no_belt, `op006_foot.png` |
| Keep the 0.29 m limit at 0.90 to 1.40 m | 0.2771 m (OP005 0.2771 m) | rule clearance |
| Keep the original upper attachments | Every corner of OP004's wood at 1.39 m or higher (2,657) is in OP006 at the same place, and no other; normals there within 0.08 degrees; UVs from 1.80 m up equal. Fork at 1.78 m, three pieces at 1.90 m, as OP005 | rules wood_kept, fork |
| Shorten and lower the outer toes; at ground level stay inside OP004's X -0.500 to +0.553 m and Z -0.555 to +0.551 m to 5 mm | At 0.00 m: X -0.501 to +0.529 m, Z -0.479 to +0.482 m. At 0.03 m: X -0.491 to +0.505 m, Z -0.448 to +0.456 m. OP005 at 0.00 m: X -0.692 to +0.624 m. OP004's box measured here matches Codex's numbers | rule ground_box |
| Keep the six roots unequal within that box | Reach at the ground 0.509 to 0.628 m, spread 0.119 m (OP005 0.496 to 0.731 m; OP004 0.522 to 0.576 m). The builder shortens five roots (reach 0.520 to 0.686 m against 0.520 to 0.800 m) and caps every toe lower beyond about 0.40 m from the axis; at the ground four reach less far than in OP005, and front left and back right reach 6 and 13 mm further, because the lower toe meets the ground at a different point | rule roots_unequal |
| Where radius exceeds 0.50 m, tops below 0.065 m | 0.051 m at most (OP005 0.105 m, OP004 0.071 m) | rule toes |
| Keep the proxy clearly labelled | The leg and boot proxy is labelled ASSUMED in the check, the frames and below | rule legs |
| Check ground and 3 cm sections, lower mesh winding, open edges, body and boot clearance, bark flow and stretched UVs | Tables below | rules ground_box, lower_wood, clearance, legs, grain |
| No change to foliage, bark image, palette, materials, transforms, layout, collision or shader | Read straight from both GLB files: the foliage's transform, positions, normals, tangents, UVs, indices, material factors and palette bytes equal OP005's; the bark material's factors and the bark image's bytes equal OP005's; every node has an identity transform. No collider, no file outside this folder and `../scripts/` | rules foliage_frozen, material |
| No independent paint study | None | |
| Editable source, self-contained `oak_op006.glb`, paired OP005 and OP006 renders at native, composition, reverse, low, clay and close-up, provenance, notes, validation, material manifest and hashes | All in this folder: 64 frames under one set of cameras and lights, both trees in the same place | table below |

## Files

| File | What |
|---|---|
| `oak_op006.glb` | the asset, glTF binary, 3,250,064 bytes, both images embedded. sha256 `19138d20a14da02328ed07eed0c890936f0de4c8b577fee231e89889cbd3c812` |
| `oak_op006.blend` | editable source as the builder saved it |
| `oak_op006_build_info.json` | the builder's counts, parameters, bark UV and bark image facts |
| `manifest_op006.json` | input of `verify_prop.py` |
| `verify_op006.json` | `verify_prop.py` report on the re-imported GLB, PASS |
| `check_op006.json` | `check_op006.py` report, PASS on 24 rules |
| `damage_op006.json` | 21 copies of the GLB from `damage_op006.py` and the check's result on each |
| `reproducibility_op006.json` | two separate builds and exports with the same GLB sha256 and build info, and the zero test |
| `op006_measures.json` | wood width on screen, wood colour against the painted trunk, wood frames, by `op006_sheet.py` |
| `oak_op006_material_manifest.json` | materials, images, counts, bounds, frozen foliage, kept wood, clearance, provenance and licence |
| `op006_manifest.json` | every part of the packet with its role, size and sha256, and the ten scripts with theirs. `op006_manifest.py` stops if a named part is missing, doubled, unnamed or not PASS |
| `op006_comparison.png` | the comparison sheet: the reference at 112.5 px per metre beside OP005 and OP006 native without stand-ins; the trunk and roots of all three magnified 3 times; warm, clay and the composition view |
| `op006_views.png` | with the stand-ins: native, composition view, from behind and low view, colour, warm and clay, OP005 beside OP006 |
| `op006_foot.png` | close-up: trunk and roots at 280 px per metre (shown at 210): native, composition, from behind and low, in colour, warm and clay |
| `op006_wood_clearance.png` | both trees' wood under one camera and their difference; the clearance frames; the leg and boot proxy at contact |
| `renders/` | all 64 frames and `op006_frame_layout.json` |

Essential frames: `renders/op006_clay_native_bare.png`, `renders/op006_color_native_bare.png` (reference
projection), `renders/op006_clay_comp_bare.png`, `renders/op006_color_comp_bare.png` (composition view as
alternate) and `op006_comparison.png`. The `_bare` frames leave out the check figures and the tent, which stand in
front of the trunk; the same frames with them are in `renders/` too.

## Units, pivot and axes

- Metres at scale 1. glTF +Y up, front towards Godot +Z. In Blender Z up, front towards -Y.
- Pivot on the ground under the trunk's foot, as OP002 to OP005. Root, trunk and foliage transforms identity.
- Bounds in Godot axes from the re-imported GLB: X -1.736 to +1.193, Y -0.020 to +3.446, Z -1.431 to +1.159 m,
  the same as OP005's: the crown sets them.
- No camera, light, collider, rig, action or script. No rig exists, so there is no rig-preservation evidence.
- The authored foliage light is OP004's and assumes the tree stands as delivered. Place it unrotated.

## Clearance

Radius is the horizontal distance from the pivot's vertical axis. Codex's two bands are measured exactly: every
vertex in the band plus every point where an edge crosses its top and bottom planes.

| Measure | Limit | OP005 | OP006 |
|---|---|---|---|
| Furthest wood, 0.42 to 0.66 m (Codex) | 0.264 m | 0.2902 m | 0.2588 m |
| Furthest wood, 1.14 to 1.24 m (Codex) | 0.257 m | 0.2742 m | 0.2515 m |
| Furthest wood, 0.90 to 1.40 m | 0.290 m | 0.2771 m | 0.2771 m |
| Furthest wood, 0.30 to 1.40 m | 0.309 m | 0.3004 m | 0.2880 m |
| Least gap between head and wood (check figure at 0.579 m) | 0.02 m | 0.036 m | 0.070 m |
| Least gap between body and wood above 0.30 m | 0.02 m | 0.029 m | 0.041 m |
| Lowest foliage | over 1.60 m | 1.863 m | 1.863 m |

Furthest wood within 15 degrees of each of Codex's contact directions, OP005 to OP006. Codex's figures are outward
shifts that cleared G001's sections, not depths, so they compare only roughly with these radial reductions.

| Godot direction | 0.42 to 0.66 m | 1.14 to 1.24 m | Codex's shift that cleared G001 on OP005 |
|---|---|---|---|
| 0 degrees | 0.2890 to 0.2549 m | 0.2325 to 0.2212 m | about 3 mm near 0.52 m |
| 75 degrees | 0.2902 to 0.2588 m | 0.2399 to 0.2246 m | about 1 mm at 0.62 m |
| 180 degrees | 0.2902 to 0.2476 m | 0.2742 to 0.2509 m | up to 19 mm at 0.44 to 0.58 m |
| 195 degrees | 0.2902 to 0.2467 m | 0.2742 to 0.2515 m | up to 12 mm at 0.43 to 0.56 m, up to 10 mm at 1.19 to 1.21 m |

## Legs and boots (proxy with ASSUMED sizes)

No player mesh is in this branch, so the check figure gets two legs and two boots of assumed size: legs 0.065 m in
radius from 0.12 to 0.55 m, their axes 0.085 m either side of the figure's axis; boots 0.10 m wide, 0.26 m long and
0.12 m tall, the toe 0.16 m ahead of the leg's axis. A leg can come to 0.429 m from the tree's axis and a toe to
0.419 m.

| Measure | OP005 | OP006 |
|---|---|---|
| Wood samples in the leg zone (0.12 to 0.55 m high, 0.429 m or more from the axis) | 0 | 0 |
| Highest wood 0.419 m or more from the axis (what a boot meets), boot 0.12 m tall | 0.121 m | 0.120 m |
| Highest wood 0.50 m or more from the axis | 0.105 m | 0.051 m |

## Ground sections and roots

| Section | OP004 | OP005 | OP006 |
|---|---|---|---|
| 0.00 m, Godot X | -0.500 to +0.553 m | -0.692 to +0.624 m | -0.501 to +0.529 m |
| 0.00 m, Godot Z | -0.555 to +0.551 m | -0.520 to +0.527 m | -0.479 to +0.482 m |
| 0.03 m, across X by Z | | 1.267 by 1.018 m | 0.996 by 0.904 m |

Root reach at the ground, Blender directions of the toes:

| Root | Toe direction | OP005 | OP006 |
|---|---|---|---|
| left | 196 degrees | 0.731 m | 0.528 m |
| front left | 234 degrees | 0.604 m | 0.610 m |
| front right | 305 degrees | 0.645 m | 0.591 m |
| right | 341 degrees | 0.677 m | 0.574 m |
| back right | 53 degrees | 0.496 m | 0.509 m |
| back | 128 degrees | 0.677 m | 0.628 m |

The top of the wood round the trunk at a given distance from the axis, as runs of azimuth (reported):

| Distance | OP005 | OP006 |
|---|---|---|
| 0.35 m | 4 runs (the flare joins neighbouring roots), arcs 0.17 to 0.59 m, tops 0.150 to 0.194 m | 6 runs, arcs 0.18 to 0.24 m, tops 0.169 to 0.197 m |
| 0.45 m | 6 runs, arcs 0.10 to 0.26 m, tops 0.066 to 0.113 m | 6 runs, arcs 0.13 to 0.19 m, tops 0.085 to 0.100 m |
| 0.55 m | 5 runs, arcs 0.13 to 0.20 m, tops 0.058 to 0.100 m | 4 runs, arcs 0.11 to 0.13 m, tops 0.027 to 0.039 m |
| 0.65 m | 4 runs, tops -0.006 to 0.064 m | none |

Trunk width (X by Y, Blender) at 0.45 m: 0.496 by 0.496 m (OP005 0.575 by 0.576 m, OP004 0.467 by 0.506 m); at
0.80 m 0.477 by 0.449 m (OP005 0.542 by 0.490 m).

## Lower wood: open edges, normals and crossings

| Measure (after welding the importer's seam splits) | OP005 | OP006 |
|---|---|---|
| Open edges | 495, all at the buried cut (-0.0199 m) | 452, all at the buried cut (-0.0198 m) |
| Edges with more than two triangles | 0 | 0 |
| Edges used twice the same way | 0 | 0 |
| Triangles below 1.40 m with the normal against the winding | 0 | 0 |
| Pairs of triangles that cross each other below 1.40 m (not neighbours) | 0 | 0 |

The builder records 0 new faces against the field, 0 holes closed by hand, and a top cut at 1.25 m whose 98
corners lie within 0.15 mm of the plane. Two rings join the new wood to OP004's kept ring at 1.316 to 1.385 m.

## Grain and stretched UVs

| Measure | OP005 | OP006 |
|---|---|---|
| UV seam metres below 1.40 m | 0 m | 0 m |
| UV seam metres 1.40 to 1.80 m (offset 2 texels or more) | 6.998 m (6.481 m) | 6.998 m (6.481 m) |
| Corners below 1.30 m off the documented trunk mapping, largest u / v difference | 0.008 tile / 0 texels | 0.010 tile / 0 texels |
| Texels per metre on the trunk 0.30 to 1.30 m, most / least stretched direction (median) | 243 / 477 | 243 / 511 |
| The same on the roots below 0.25 m beyond 0.35 m | 98 / 244 | 122 / 248 |
| Share of those root triangles under 60 px per metre one way | 38 % | 37 % |

The bark image and its mapping are OP005's: u three tiles round OP002's trunk axis, v the axis length over 4.2 m.
The distance field's axis moves by 8 mm at 1.14 m to meet the kept ring; the UVs keep OP002's axis.

## Measures at native size

Measured by `op006_sheet.py` in the native frames without stand-ins, as in OP005's packet: the pixels the mask frame
marks as wood, less 2 px at every edge, within 0.55 m of the trunk's column. The reference's trunk is the painted
bark between the lowest leaves and the root flare (x 170 to 235, y 490 to 580 of the 2,048 by 1,270 image), reduced
to 112.5 px per metre. Fine contrast and broad light 0 to 255.

| | p10 | p50 | p90 | fine contrast | broad light |
|---|---|---|---|---|---|
| reference trunk | `3A250C` | `533515` | `67441E` | 1.19 | 9.15 |
| OP005 neutral | `51381F` | `604326` | `8E643C` | 1.71 | 15.44 |
| OP006 neutral | `50371F` | `604326` | `8C633C` | 1.73 | 15.36 |
| OP005 warm | `55381C` | `624020` | `976131` | 1.64 | 15.11 |
| OP006 warm | `54381C` | `624020` | `966131` | 1.63 | 14.84 |

The wood counted falls from 12,759 to 11,575 px (OP004 11,145 px in OP005's packet). Its colour moves by at most 2
levels: the bark image and its mapping are OP005's.

Wood width on screen in the native projection (from `check_op006.json`):

| Height | OP005 | OP006 |
|---|---|---|
| 0.10 m | 0.898 m | 0.787 m |
| 0.20 m | 0.747 m | 0.658 m |
| 0.45 m | 0.693 m | 0.498 m |
| 0.80 m | 0.547 m | 0.480 m |
| 1.10 m | 0.502 m | 0.453 m |

Wood frames (`wood_op005` against `wood_op006`, low direction, 300 px per metre): 99,667 of 480,000 pixels differ.
In the top 100 rows (about 2.3 to 2.6 m, wood identical in both) 956 pixels differ, by light bounced from the new
lower wood; below about 1.3 m, where the wood is rebuilt, up to 26,727 per 100 rows, by up to 104 levels of 255.

## Checks (Blender, not Godot)

- `check_op006.py`, PASS on all 24 rules: OP005's 20 (parts, size, trunk, roots, fork, clearance, bark_uv, legs,
  lower_wood, grain, colours, envelope, tent_gap, wood_seen, budget, tangents, foliage_frozen, material, wood_kept,
  and the footprint rule replaced by ground_box) and tuck, toes, roots_unequal and no_belt. The same measures run on
  OP005's and OP004's GLB for every comparison above.
- `verify_prop.py`, PASS.
- Damage tests: `damage_op006.py` writes 21 copies of the GLB; the check passes the unchanged control and fails all
  20 damaged ones (`damage_op006.json`). Two cases passed on the first run and the check was tightened: a single
  vertex moved out at the ground (now a group of vertices, as a real toe would be) and a 4 % waist (2.2 mm deep,
  under the first 3 mm tolerance; the tolerance is now 2 mm and the case 6 %). Natural dips on OP004, OP005 and
  OP006 are at most 0.6 mm.
- `op006_manifest.py` stopped with exit 1 on 9 of 9 damaged copies of the packet and passed the unchanged copy: a
  frame missing, a stray file, two frames with the same bytes, the check report set to FAIL, a damage case recorded
  as passing, a frame of the wrong size, the zero test's sha256 changed, the build info's preset changed, and the
  tuck rule set to fail.
- Reproducibility: two builds into empty folders give the same GLB, sha256 `19138d20...89889cbd3c812`, and the same
  build info; the op005 preset gives OP005's delivered GLB.

## Known issues and mismatches in the intended visual fit

1. The trunk is narrower on screen than OP005's: in the native projection 0.498 m at 0.45 m (OP005 0.693 m, OP004
   0.467 m), 0.480 m at 0.80 m (0.547 m) and 0.453 m at 1.10 m (0.502 m). OP005's added weight at gameplay size is
   mostly given back; the limits at 0.42 to 0.66 m and 1.14 to 1.24 m set it.
2. The lower lobes are smaller: width at 0.25 m 0.606 by 0.584 m (OP005 0.632 by 0.629 m). At 0.35 m from the
   axis the flare now parts into six roots where OP005 showed four joined runs.
3. The margins under Codex's limits are 5.2 and 5.5 mm, measured here on the mesh. G001's rest mesh has not been
   run against OP006; Codex's retest decides whether the crossings are gone.
4. From 1.24 m the trunk widens from 0.2515 m to about 0.277 m at 1.30 to 1.40 m to meet OP004's kept ring and the
   fork. Within the 0.29 m limit, but the widening is quicker than OP005's.
5. On the roots the grain is still stretched along their length (median 122 px per metre in that direction against
   243 on the trunk); close up it reads as long streaks.
6. Under the proxy a boot can meet a root top of 0.120 m against a boot 0.12 m tall, so a boot placed over a root
   touches it.
7. Between 1.40 and 1.80 m, where the new mapping meets OP004's kept fork, 6.998 m of UV seams remain, as in OP005.
8. The bark stays lighter and less saturated than the painted trunk (bark image unchanged, as asked).
9. Nothing here was seen in Godot or with Codex's local shader. The warm frames approximate E054 with assumed
   Blender strengths. The tent stand-in's depth and height and the leg and boot proxy are assumed.

## Proposed next action

Codex retests OP006 against G001 at the four contact directions and the 1 to 15 cm samples, and looks at the
narrower trunk at the 8 m camera. If G001 still crosses, a bounded OP007 lowers the builder's radius at the
reported heights by the measured shift with everything else held. If the trunk reads too thin, the width can come
back only below 0.42 m (lobes and flare) or through the bark's value, since the two limits fix it in between.

## Provenance and licence

Built by the Claude production session with Blender 3.5.1 and the scripts below. The foliage and the upper wood are
OP004's objects, appended from `oak_op004.blend` (sha256 `578626d1...5b13c1`) as in OP005. The lower trunk and
roots are computed by `build_oak_op006.py` from a distance field along OP002's trunk axis; the bark image is
OP005's, computed by OP002's bark function with OP005's foot. No third-party mesh, texture, scan, generator output
or purchased asset is in the file. No paid service and no upload was used. The approved reference was looked at
and measured; crops of it appear in the comparison sheet, read from Codex's branch at run time with
`git cat-file`, and no pixel of it is in the asset. Original work made for this project; it carries the
repository's terms and no third-party licence.

## Rebuild

From the repo root, with `P=art_source/handoff/claude_production/ENV-003` and `D=$P/oak_op006`:

1. `blender -t 1 -b --factory-startup --python-exit-code 1 -P $P/scripts/build_oak_op006.py -- $D $P/oak_op004/oak_op004.blend`
2. `blender -t 1 -b $D/oak_op006.blend --python-exit-code 1 -P $P/../ENV-004/scripts/export_glb.py -- $D/oak_op006.glb`
3. `blender -b --factory-startup --python-exit-code 1 -P $P/../ENV-004/scripts/verify_prop.py -- $D/oak_op006.glb $D/manifest_op006.json $D/verify_op006.json`
4. `blender -b --factory-startup --python-exit-code 1 -P $P/scripts/check_op006.py -- $D/oak_op006.glb $D/check_op006.json $P/oak_op005/oak_op005.glb $P/oak_op004/oak_op004.glb $D/oak_op006_build_info.json`
5. `blender -b --factory-startup --python-exit-code 1 -P $P/scripts/render_oak_op006.py -- $D/oak_op006.glb $P/oak_op005/oak_op005.glb $D/renders 96`
6. `python3 $P/scripts/op006_sheet.py $D $D/renders` (run inside the repository: it reads the reference with `git cat-file`)
7. For each mode in `damage_op006.json`: `python3 $P/scripts/damage_op006.py <mode> $D/oak_op006.glb $P/oak_op005/oak_op005.glb <dir>` and step 4 on `<dir>/oak_op006.glb`
8. `python3 $P/scripts/op006_manifest.py $D`
9. Zero test: step 1 with `OP006_PRESET=op005` into an empty folder, then step 2 on its `oak_op005.blend`; the GLB equals `$P/oak_op005/oak_op005.glb`
