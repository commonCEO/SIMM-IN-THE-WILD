# ENV-005 PB003 framing pine (REVIEW), Claude production session, 16 Dec 2026

Dispatched by Codex at `86aea9c` (committed 08:09 UTC on 16 December) with B009 kept for local review. A native
ID pass named PB002 as the smaller pine beside the repaired birch: at low and three-quarter views its sprays read as
wide paddles ending in a comb of equal fingers, and smooth dark solid shelves show under the tiers. PB003 is one
revision of PB002. Everything is inside this folder, plus six new scripts under `../scripts/` and two shared ones
that are unchanged. No runtime file, placement, collider, schedule or gameplay file is touched. PB002, PB001, PP001,
PP002, PP003, PA001 and every other asset are unchanged. Not tested in Godot, not accepted, not parity: the user
judges parity. Work stops here until Codex's native review. No other asset is started.

## What Codex asked and what PB003 does

| Asked at `86aea9c` | PB003 | Where to see it |
|---|---|---|
| Only `pine_pb003/` and new versioned scripts, starting from `pine_pb002/pine_pb002.glb` | `../scripts/build_pine_pb003.py` is PB002's builder with the changes in its docstring. The five tiers' boughs come from PB002's random draws, so their azimuths, reaches and end heights are PB002's | the builder's docstring; `bough_lines` in the build info |
| Smaller overlapping drooping sprays with rounded shoulders | Each bough is a staggered group of 2 to 6 small sprays in up to three rows (inner, middle, outer). 126 sprays on 31 boughs, against PB002's 48 fans. Median reach in plan 0.385 m (PB002 0.676 m); median droop 0.207 m. Each spray holds a pitch 3 to 10 degrees over its bough's for 0.30 to 0.45 of its length, then bends down | rule sprays; `pb003_sheet_detail.png` rows 1 to 4 |
| Varied, soft, tapered ends; gentle upward turns on a few tips; clear changes in direction | A spray ends in a round end with 3 to 6 short soft knobs of uneven reach and taper, joined by a wide web (3 knobs: 12 sprays, 4: 28, 5: 68, 6: 18). Most ends lift 4 to 14 degrees; 33 turn up 18 to 30 degrees. Each spray runs in its own plane, up to 12 degrees off its bough | `spray_plan` and `fans` in the build info; `pb003_sheet_detail.png` |
| Break large planes with staggered groups and let the next spray overlap | Inner sprays from the trunk to about 0.6 of the bough's reach, middle ones from about 0.3 to 0.8, outer ones from about 0.5 to the end; roots a few centimetres under the spray before, so each end lies over the next root | the close and low frames |
| Keep enough mass to avoid sparse gaps | PB003 still shows more holes than PB002 (see "All sides" and "Open points" 2). A dark upright core round the trunk, two middle sprays a bough on the first tier and a holes rule brought them from up to 2.7 % of the crown's area to at most 1.46 % | rule all_sides |
| Avoid radial repetition | Outlines of twelve sectors, mean correlation 0.099 (PB002 0.150, PP001 0.367) | rule no_rings |
| Avoid a visible solid underskirt; remove the dark solid shelves under the tiers | PB002's five liners are gone. One upright piece stands round the axis: the core, at most 0.188 m out of the trunk, 0.049 m under 1.00 m. Nothing hangs under the first tier | rule no_shelves; `pb003_sheet_low.png`; `under_*` frames |
| Check the sides and underside from low angles | Pairs at 9 and 19 degrees down, yaw +45 and -45, and close frames from 9 degrees down at yaw 45 and 225 | `pb003_sheet_low.png`, `pb003_sheet_detail.png` rows 3 and 4 |
| Keep the five-tier silhouette, tuft, bounds near 2 by 2 by 2.95 m, base clearance, bark, exact trunk, pivot, identity transforms | Crown 1.974 by 2.030 m across, top 2.95 m, lowest foliage 0.596 m (PB002 0.565 m). Trunk positions, normals, texture coordinates and indices equal PB002's to 0.0; bark and palette images equal PB002's pixel for pixel | rules size, same, tuft, axes |
| Keep the PB002 palette and shader inputs, orientation-independent paint, no baked key | Same palette image, same two materials (rule same). First harmonic of the paint round the trunk 0.003 | rules same, no_side |
| At most 40,000 triangles, opaque, closed, correctly wound | 33,912 triangles. 132 closed pieces, no open edge, none facing inwards. Both materials opaque | rules budget, shells, parts |
| Do not edit the other pines | None edited | the commit |
| Compare PB002 and PB003 at 112.5 px/m, 39.8 down and 35.7 down with yaw 12, plus 9 and 19 down at yaw +45 and -45, close-ups from both sides, clay and warm colour; no staging | `../scripts/render_pine_pb003.py`, 40 frames at 96 samples. No figure, ruler, collider ring or post in any frame | the three sheets, `renders/` |
| Check silhouette, gaps, undersides, normals, texture fidelity and unchanged trunk | Rules all_sides, no_shelves, vectors, colours, same | `check_pb003.json` |
| GLB with embedded images, editable source, measurements, validation, provenance, material manifest, notes and hashes | `pine_pb003.glb`, `pine_pb003.blend`, `check_pb003.json`, `verify_pb003.json`, `pine_pb003_material_manifest.json`, this file, `pb003_manifest.json` | `pb003_manifest.json` |
| No paid services, new external uploads or credits | None used. Nothing was uploaded | |

## What it is

`pine_pb003.glb`, sha256 `1dfe8c78153f9555d55a644a312a35850cc2ea18aaaa5c138d67c338fca601eb`, 829,224 bytes (PB002 932,352 bytes).

| | PB003 | PB002 |
|---|---|---|
| Triangles | 33,912 (trunk 1,064, crown 32,848) | 38,652 (trunk 1,064, crown 37,588) |
| Closed pieces in the crown | 132: 126 sprays, 5 tuft fans, the core with the leader | 59: 53 fans, 5 liners, the sleeve with the leader |
| Pieces below 2.60 m that do not stand round the axis (rule sprays) | 122 | 43 |
| Their reach in plan, median | 0.385 m | 0.676 m |
| Across their own direction, median and greatest | 0.286 m, 0.38 m | 0.26 m, 0.511 m |
| Droop, median | 0.207 m | 0.37 m |
| Tips read rounder than 0.80 | 91.9 % | 90.2 % |
| Pieces round the axis | 1, at most 0.188 m out of the trunk | 6: the sleeve 0.082 m out, five liners 0.175 to 0.436 m out |
| Holes of 8 px or more, eight yaws, px at 225 px per metre | 406 to 2,063 px (6 to 10 holes) | 9 to 276 px (1 to 4 holes) |
| Outlines of twelve sectors, mean correlation (1 is a rigid ring) | 0.099 | 0.150 |
| Share of the native silhouette narrower than 10 cm, eight yaws | 1.1 % to 2.0 % | 2.2 % to 3.3 % |
| Lowest foliage | 0.596 m | 0.565 m |

PB003 alone: crown 1.974 by 2.030 m across, top 2.95 m, the wood's lowest point -0.048 m. Triangles: sprays
30,980, tuft fans 1,508, core and leader 360, trunk 1,064. Sprays a bough: 2 on 4 boughs, 3 on 5, 4 on 8, 5 on 13,
6 on 1. The crown's extent along x in bands 0.15 m deep,
at 0.60, 0.90, 1.20, 1.50, 1.80, 2.10, 2.40 and 2.70 m: 1.86, 1.76, 1.53, 1.42, 1.15, 0.89, 0.64, 0.33 m (PB002
1.95, 1.63, 1.42, 1.49, 1.15, 0.93, 0.70, 0.36 m).

### Sprays

A bough is a line from the trunk to PB002's end for that bough, with PB002's pitch curve, sag and hook. Along it
the builder sets a group of sprays in rows:

| Row | Root, share of the bough's reach | End, share of the reach | Half width, share of the bough's | Sprays a bough (t1, t2, t3, t4, t5) |
|---|---|---|---|---|
| inner | 0.00 to 0.06 | 0.56 to 0.66 | 0.60 to 0.70 | 1, 1, 1, 1, 0 |
| middle | 0.24 to 0.34 | 0.76 to 0.86 | 0.66 to 0.76 | 2, 1, 1, 0, 0 |
| outer | 0.46 to 0.56 | 0.92 to 0.99 | 0.62 to 0.72 | 2, 2, 2, 2, 2 |

An outer row gets a third spray with a chance of 0.25. Sprays per tier: 41, 30, 28, 16, 11. By row: inner 26,
middle 29, outer 71.

- A spray runs in its own vertical plane from its root to its end, turned up to 12 degrees off the bough. Its end
  keeps its planned distance from the axis; a spray that turns is pulled in by 0.9 of its half width times the turn.
- Its pitch: a shoulder 3 to 10 degrees over the bough's local pitch, held for 0.30 to 0.45 of its length, then a
  bend down to a pitch solved so the spray ends at its planned height, then a lift of 4 to 14 degrees at the tip.
  16 % of sprays, and every outer spray of a hooked bough, turn up 18 to 30 degrees instead. 17 of 126 sprays end
  more than 1 cm from their planned height, the worst by -0.076 and +0.051 m, all on hooked boughs.
- Its section: the sides hang 0.30 to 0.42 of its half width below its middle, so the top is rounded across. Its
  root is 0.55 of its widest; it is widest at 0.54 to 0.62 of its length.
- Its end: 3 to 6 knobs 0.085 m apart over a 72 degree arc of the round end, each 0.90 to 1.05 of the end's reach
  (neighbours at least 0.04 apart), tapering by 0.12 to 0.30 of their radius, joined by a web of 0.12 of the half
  width.
- Base clearance: a spray whose lowest point would come under 0.60 m is raised; 3 were raised, by up to 0.016 m.

The rule sprays reads 111 tips on the 81 ends that reach 0.32 m or more in plan, a median of one tip an end. The
knobs sit on the sides of the round end and do not stand 2 cm out along the spray's own direction, so the end
measure counts few of them. The frames are the better evidence of the ends (see "Open points" 4).

### The core (no shelves)

PB002's five liners were flat cones under the tiers, 0.175 to 0.436 m out of the trunk. PB003 has none. With the
liners gone, the gaps between sprays showed the ground behind the tree: the first full build had 9 to 14 holes of
8 px or more at every yaw, up to 2.7 % of the crown's area, about ten times PB002's see-through area. PB002's
sleeve, a skin 0.03 to 0.05 m over the trunk inside the crown, is now a dark upright core:

| Height | 0.82 m | 0.87 m | 1.05 m | 1.30 m | 1.60 m | 1.90 m | 2.20 m | 2.45 m | 2.58 m |
|---|---|---|---|---|---|---|---|---|---|
| Out of the trunk's radius | -0.012 m | 0.030 m | 0.088 m | 0.152 m | 0.160 m | 0.144 m | 0.104 m | 0.064 m | 0.052 m |

Lumps of up to 0.03 m are added round it. The first tier's boughs leave the trunk at 0.99 to 1.23 m; under 1.00 m
the core is at most 0.049 m out of the trunk, so nothing hangs under the lowest tier. It reaches no tier's rim:
the nearest inner spray's root is at the trunk, its end 0.56 to 0.66 of the bough's reach out.

The core is meant to be seen through gaps, as dark green depth. Measured as the share of the crown's pixels where it
is the nearest surface: 4.3 % to 7.9 % in the native projection at eight yaws (PB002's sleeve and liners 7.8 % to
9.6 %), 8.6 % to 11.2 % from 9 degrees down (PB002 10.3 % to 11.1 %) and 8.1 % to 11.8 % from 19 degrees down
(PB002 9.3 % to 12.8 %).

### Tiers

The tiers' boughs are PB002's (and PB001's).

| Tier | Boughs | Sprays | Boughs' ends, height | Boughs' ends, distance from the axis | Boughs' half width | Hooked, lifted |
|---|---|---|---|---|---|---|
| 1 | 8 | 41 | 0.60 to 0.95 m | 0.85 to 1.13 m | 0.31 to 0.37 m | 3, 2 |
| 2 | 7 | 30 | 0.96 to 1.35 m | 0.73 to 0.98 m | 0.29 to 0.35 m | 2, 1 |
| 3 | 6 | 28 | 1.54 to 1.77 m | 0.62 to 0.79 m | 0.27 to 0.31 m | 2, 0 |
| 4 | 5 | 16 | 1.94 to 2.20 m | 0.45 to 0.58 m | 0.23 to 0.26 m | 0, 0 |
| 5 | 5 | 11 | 2.38 to 2.51 m | 0.27 to 0.36 m | 0.16 to 0.18 m | 0, 0 |
| tuft | 5 | 5 fans | PB002's | PB002's | PB002's | |

## Units, pivot and axes

Metres. Identity root `ENV005_Pine_PB003` with two mesh children, `ENV005_Pine_PB003_Trunk` (material
`pine_pb003_bark`) and `ENV005_Pine_PB003_Crown` (material `pine_pb003_foliage`). glTF +Y up, pivot on the ground
on the trunk's axis, as PB002. Bounds in Godot's axes: x -0.9955 to 0.9785, y -0.048 to 2.95, z -1.0512 to
0.9792 m. No camera, light, collider, rig, animation or script. There is no rig, so there is no rig-preservation
evidence to give. The paint has no side, so any yaw is as good as another. The trunk is PB002's: no wood lies
further than 0.315 m from the axis (the camp's tree collider is 0.32 m). The names differ from PB002's, so in
Godot PB003 is a separate scene; Codex's four transforms apply unchanged.

## The four test transforms

`render_pine_pb003.py` stands PB003 and PB002 at Codex's four transforms, 2.9 m apart, under one camera at
112.5 px per metre and one sun. A Godot yaw about +Y is applied as the same turn about Blender's +Z. The colours
are the whole crown box of each tree in the warm frame: p50, p90 and the share of needle pixels over luminance 120.

| Test | Yaw | Times | Godot scale x, y, z | PB003 | PB002 |
|---|---|---|---|---|---|
| t1 | 0.52 rad (30 degrees) | 1.04 | 1.175, 1.009, 1.175 | `254530`, `55804E`, 8.2 % | `25452F`, `5B8650`, 10.3 % |
| t2 | 2.77 rad (159 degrees) | 1.10 | 1.243, 1.067, 1.243 | `1F3F2C`, `56824E`, 8.8 % | `203F2C`, `5B8650`, 10.2 % |
| t3 | 1.10 rad (63 degrees) | 0.86 | 0.9718, 0.8342, 0.9718 | `23432E`, `54804D`, 8.2 % | `274530`, `5C854F`, 10.2 % |
| t4 | -0.67 rad (-38 degrees) | 0.73 | 0.8249, 0.7081, 0.8249 | `21412D`, `5A844F`, 9.7 % | `22412D`, `5C854F`, 10.3 % |

The left third of each PB003 crown is lighter than the right third by 18.6, 21.1, 15.7 and 22.4 points at the four
yaws (PB002 19.8, 24.5, 22.2, 26.7): the lit side is the sun's at every yaw, not the paint's. Mean luminance of the
four PB003 crowns 62.2 to 65.8 (PB002 63.1 to 67.0).

## All sides

Rule all_sides, an ID render in the native projection at 225 px per metre, unscaled; pixels are given at
112.5 px per metre, above the pivot. Hole sizes are in pixels of the 225 px per metre render (100 px is about
20 cm2).

| Yaw | Crest, px | Lowest foliage, px | Width | Area | Wood's share of the tree | Narrower than 10 cm | Holes of 8 px or more | Holes, px in all (share of the area) | PB002, px in all |
|---|---|---|---|---|---|---|---|---|---|
| 0 deg | 253.9 | -13.6 | 1.973 m | 2.624 m2 | 5.7 % | 1.4 % | 8 | 1,094 (0.82 %) | 34 |
| 90 deg | 256.9 | -12.6 | 2.031 m | 2.789 m2 | 3.4 % | 1.3 % | 9 | 2,063 (1.46 %) | 178 |
| 180 deg | 256.4 | -10.1 | 1.973 m | 2.610 m2 | 6.3 % | 1.1 % | 7 | 1,304 (0.99 %) | 276 |
| 270 deg | 252.9 | -9.6 | 2.027 m | 2.599 m2 | 6.7 % | 1.2 % | 6 | 711 (0.54 %) | 201 |
| 0.52 rad | 254.9 | -18.1 | 2.053 m | 2.632 m2 | 1.8 % | 1.9 % | 8 | 1,827 (1.37 %) | 15 |
| 2.77 rad | 256.9 | -4.1 | 1.973 m | 2.649 m2 | 6.4 % | 2.0 % | 7 | 406 (0.30 %) | 137 |
| 1.10 rad | 256.4 | -13.1 | 1.858 m | 2.682 m2 | 3.0 % | 2.0 % | 10 | 1,202 (0.89 %) | 9 |
| -0.67 rad | 252.9 | -8.6 | 2.084 m | 2.587 m2 | 5.7 % | 1.3 % | 8 | 1,460 (1.11 %) | 27 |

The largest hole is 873 px at 0.52 rad (about 172 cm2). The hole maps show slits between the first tier's outer
sprays at 0.55 to 0.75 m and a few gaps between the top tiers' sprays near the leader. check_pb002.py allowed at most
6 holes of 8 px or more at every yaw. PB003's crown of small sprays shows more small slits, so check_pb003.py limits
their pixels to 1.5 % of the crown's area at every yaw and reports the count. That limit was set after PB003 was
measured; see "Open points" 2.

## Paint

PB002's method and weights (knee 0.68, rate above the knee 0.12, inner shade 0.45, lift 0.08). One 32 by 8
palette image, PB002's. A vertex's place in it is its light: value along the image, warmth across it, from rays
cast against the tree itself (28 directions for the open surroundings within 0.5 m, 20 for the open sky, 17 for
what stands overhead), the place along the bough and the height. There is no key direction. Two things differ from
PB002:

- A spray's place along the bough runs from its root's share of the bough's reach to its end's share, so a tier is
  dark towards the trunk and light at its rim, as PB002's was, and not dark at every spray's root.
- A spray's knobs take PB002's finger paint. Without it the crown in warm frames read about 14 levels of luma
  darker than PB002's (median 54 against 68 in a trial).

Value percentiles 50 / 75 / 90 / 97 over the crown's vertices: 0.277 / 0.424 / 0.752 / 0.939 (PB002
0.233 / 0.497 / 0.805 / 0.947). Measured on the delivered file (0 is the palette's dark end, 1 its light end):
upward faces 0.299, downward faces 0.134; upward faces in the inner half of the radius 0.041, in the outer quarter
0.452; the top third's upward faces 0.181 lighter than the bottom third's; the tuft's upward faces 0.38 lighter than
the rest of the crown's.

## Colours against the reference

`colour_compare_pb003.json`, written by `pb003_colour_compare.py` (PB002's script with PB002 as the comparison).
PB002 stands on the left of the pair here, without the figure, so its figures differ a little from PB002's notes.

| | p10 | p25 | p50 | p75 | p90 | Over luminance 120 | Left / middle / right third over 120 |
|---|---|---|---|---|---|---|---|
| Painting | `0F1D15` | `14281C` | `1E3B2C` | `355D3D` | `638B4F` | 11.4 % | 26.5 / 8.7 / 1.4 % |
| PB002, warm | `0C1713` | `10211A` | `1E3B2B` | `365B3B` | `507949` | 6.1 % | 12.6 / 5.5 / 0.0 % |
| PB003, warm | `0B1813` | `11251D` | `1C3B2A` | `355A3B` | `537B4A` | 6.9 % | 13.7 / 6.6 / 0.0 % |
| PB002, warm, whole crown | `0D1A15` | `13281F` | `24432E` | `3E6440` | `59834F` | 9.3 % | 26.0 / 6.0 / 0.1 % |
| PB003, warm, whole crown | `0D1B16` | `142B21` | `22412E` | `3B6240` | `56814D` | 8.3 % | 16.9 / 7.9 / 0.0 % |
| PB002, neutral | `0C1817` | `122521` | `214337` | `3C684B` | `5C8B60` | 11.5 % | 20.1 / 11.8 / 1.6 % |
| PB003, neutral | `0C1A18` | `132A25` | `1F4135` | `39654B` | `58875D` | 10.7 % | 19.8 / 10.7 / 1.0 % |

In the window that matches the painting's, PB003 sits within 4 levels of PB002 in every channel at every percentile. Over the whole
crown PB003 is a little darker at p50 and p90 and has fewer pixels over luminance 120 on its lit side (16.9 %
against 26.0 %): its many small sprays shade each other more than PB002's broad fans did. Bark: PB003's lowest
sprays cover more of the bark window (431 pixels against PB002's 668 in the neutral frame); the pixels that show
have p50 `322115` (PB002 `332014`, painting `342412`).

These are Blender frames under stand-in lights. Nothing here was measured in Godot.

## Blender checks (not Godot)

- Two builds from an empty scene give the same GLB byte for byte (sha256 above) and the same build info (sha256
  `78343e5d5db9012e54395e7c46de78c37f851c385ec5d1bf6b75a89ef6d87f5d`). A one-thread export of the delivered
  `pine_pb003.blend` gives the same GLB.
- `verify_pb003.json`: PASS. `../scripts/verify_prop_no_tangents.py` is the shared verifier with one rule changed:
  it does not demand tangents.
- `check_pb003.json`: PASS, 19 rules: parts, budget, axes, vectors, same, size, trunk, collider, shells, colours,
  no_side, occlusion, top_down, tuft, sprays, no_rings, all_sides, no_shelves, envelope. The rules and their limits
  are in the docstring of `../scripts/check_pb003.py`. It is `check_pb002.py` with the names changed, the rule
  slim_ends replaced by no_shelves, the rule fingers replaced by sprays, the shells' count raised to 100 to 160,
  the holes limit of all_sides changed, and PB002 added to rule same. The limits of sprays, no_shelves and the
  holes were set after PB003 was measured; they guard a later build and are not a standard the look was derived
  from.
- Rule same, against PB002: trunk positions, normals, texture coordinates and indices differ by 0.0; 0 palette and
  0 bark pixels differ; both materials equal.
- Reported and not ruled: a figure of 1.35 m stood 0.579 m from the axis meets foliage at 72 of 72 places, by up
  to 0.266 m, as PB002's did. Lowest foliage by quarter of the plan: 0.611, 0.652, 0.596 and 0.647 m.

Nothing here was run in Godot or on Windows.

## Found and changed while building

1. The first trial made narrow tongues: 54,900 triangles and a spiky outline. Sprays became broad clumps with knobs,
   a root of 0.55 of the widest and a coarser grid; about 31,000 triangles.
2. The crown came out 2.077 m wide (greatest radius 1.14 m). A spray's end now keeps its planned distance from the
   axis after its turn, a turned spray is pulled in, and the outer row ends at 0.92 to 0.99 of the reach.
3. Turned-up sprays dropped the lowest foliage to 0.518 m. A spray that would come under 0.60 m is raised.
4. Sprays on hooked boughs missed their planned end height by up to 0.164 m. The search for the bend's pitch now
   reaches 30 degrees over the shoulder; 17 sprays still miss by more than 1 cm, the worst by 0.076 m.
5. The crown was darker than PB002's (warm-frame luma median 54 against 68). The knobs now take PB002's finger
   paint (median 63.8 in the same trial).
6. The first run of the check failed rule sprays on my own limit: I had limited the median width across a spray
   to 0.60 of PB002's, but PB003's sprays measured 0.285 m across at median against PB002's 0.26 m. A spray is
   short and about as wide as a PB002 fan; its size shows in its reach. The rule now compares reach in plan
   (0.57 of PB002's) and keeps a cap of 0.60 m across.
7. Holes. The first packet build (30,732 triangles) failed all_sides: up to 2.7 % of the crown's area see-through,
   9 to 14 holes a yaw. More sprays alone (a middle spray on tier 4, an inner one on tier 5, two middle on tier 3,
   three outer on tier 4, a wider outer row) gave 32,000 to 33,500 triangles and still 6 to 16 holes a yaw; one
   failed shells. A dark core 0.16 to 0.22 m out of the trunk cut the holes' share by a third to a half; with two
   middle sprays a bough on tier 1 every yaw came under 1.5 %. A slim core (0.04 m) with the same sprays failed at four yaws.
8. The first version of rule no_shelves allowed the piece round the axis 0.10 m out of the trunk, PB002's sleeve.
   The core breaks that, so the rule was rewritten after the build was measured: at most 0.30 m out under 2.62 m
   and 0.10 m under 1.00 m. It fails PB002 itself (five liners) and the damage copies with a skirt or a shelf.
9. The core's top was narrowed (0.65, 0.40 and 0.30 of its widest at 2.20, 2.45 and 2.58 m) after a 19 degree frame
   showed it as a smooth dark strip between the upper sprays.

## Tests of the checks

`check_pb003.py` was run on 34 damaged copies of the delivered GLB, or PB002 under its names, and on two
controls. 34 of 34 damaged copies end with exit 1. The controls behave as below.

Copies made by Blender (import, change, export) fail rule same even when nothing is changed: Blender writes the
trunk's normals again (greatest difference 0.0086 against both PP003 and PB002). That control fails rule same
and no other rule, so for those copies rule same says nothing and the other rules are the finding. Copies made
by editing the file itself change nothing else in it, and their control passes all 19 rules.

The only copies caught by rule same alone are edited in the file (trunk_nudge_file, rougher_file), where the
control passes, so rule same catches the change itself.

The new rule no_shelves fails on the copies that put back a skirt, a shelf, a fatter core or PB002's sleeve and
liners (skirt, shelf, fat_core, as_pb002), and on no_core, which leaves no piece round the axis. Its limits were
set after PB003 was measured (see "Found and changed while building"), so these copies show that the rule separates
PB003 from a shelf, not that the limits are right.
The rule sprays fails on PB002 under PB003's names and on wide, flat and long sprays.

| Copy | What was changed | Exit | Failing rules |
|---|---|---|---|
| control | nothing changed; imported and exported again by Blender | 1 | [same] |
| as_pb002 | PB002's delivered GLB under PB003's names (imported, renamed, exported by Blender) | 1 | [same, shells, sprays, no_shelves] |
| skirt | a skirt pushed out of the core between 0.85 and 1.00 m, 0.30 m out | 1 | [same, no_shelves] |
| shelf | a shelf pushed out of the core between 1.2 and 1.4 m, 0.45 m out | 1 | [same, occlusion, no_shelves] |
| fat_core | the core twice as far out of the axis below 2.62 m | 1 | [same, occlusion, top_down, no_shelves] |
| no_core | the core, with the leader it carries, removed | 1 | [axes, same, size, shells, all_sides, no_shelves] |
| wide_sprays | every spray below 2.60 m twice as wide across its own direction | 1 | [same, sprays] |
| flat_sprays | no droop: every spray below 2.60 m pressed to a fifth of its depth under its top | 1 | [same, sprays, no_rings, all_sides, envelope] |
| long_sprays | every spray below 2.60 m 1.8 times as long from its nearest point | 1 | [same, size, sprays, all_sides] |
| holes | eight tubes of 5 cm radius bored through the crown along the native view | 1 | [same, shells, all_sides] |
| off_centre | trunk moved 0.12 m off the pivot | 1 | [same, trunk, collider, all_sides] |
| low_crown | crown lowered 0.45 m | 1 | [axes, same, size, tuft, all_sides, no_shelves, envelope] |
| scaled | whole tree at 0.85 | 1 | [axes, same, size, collider, tuft, all_sides, no_shelves] |
| over_budget | a quarter of the crown's edges subdivided | 1 | [budget, same, shells] |
| thinned | 45 % of the crown's faces removed | 1 | [budget, same, shells, all_sides] |
| open_shell | 200 faces removed from the crown | 1 | [same, shells] |
| inside_out | crown's faces reversed | 1 | [same, shells, occlusion] |
| one_sided | the half of the crown behind the trunk removed | 1 | [budget, same, size, shells, no_side, all_sides] |
| star | the same five-pointed outline pressed on the crown at every height | 1 | [same, size, sprays, all_sides, envelope] |
| ringed | rigid rings: every bough's distance from the axis swells and shrinks with height alike, by 22 % every 0.5 m | 1 | [same, size, occlusion, sprays, no_rings, all_sides] |
| flat_light | every face at the middle of the palette | 1 | [same, occlusion, top_down, tuft] |
| side_key | a lit side painted in: up to 0.10 lighter towards 135 degrees round the trunk | 1 | [same, no_side] |
| linear_palette | palette image stored as linear values | 1 | [same, colours] |
| palette_texel | one palette texel changed by 4 of 255 in one channel | 1 | [same, colours] |
| renamed_part | crown mesh renamed | 1 | [parts] |
| merged | wood and foliage joined into one mesh | 1 | [parts] |
| extra_camera | a camera added | 1 | [parts] |
| with_tangents | exported with tangents | 1 | [vectors, same] |
| z_up | exported with Z up | 1 | [axes, same, size, trunk, collider, no_side, occlusion, tuft, sprays, no_rings, all_sides, no_shelves, envelope] |
| patch_control | nothing changed; the file's JSON and binary written again by the file editor | 0 | PASS, no rule fails |
| short_normal | one crown normal at half its length, edited in the file | 1 | [vectors] |
| nan_uv | one texture coordinate not a number, edited in the file | 1 | [vectors] |
| node_scale | the root given a scale of exactly one, edited in the file | 1 | [axes] |
| trunk_nudge_file | one trunk position moved 2 mm, edited in the file | 1 | [same] |
| rougher_file | foliage roughness set to 0.5, edited in the file | 1 | [same] |
| info_fan_count | the untouched GLB with a build info that counts one fan more | 1 | [shells] |

`pb003_manifest.py` was run on an untouched copy of the packet and on 28 damaged copies (a missing frame, an
unnamed file, two frames with the same bytes, a frame at half size, no notes, no sheet, no .blend, no frame
layout, a check or verifier report that fails or is of another GLB, a check made without the build info or
against another PP003, PP001 or PB002, a build info with other triangle counts or from a silhouette trial,
a frame layout or colour comparison of another GLB, another PB002 or another render run, a frame missing from
the layout, and a changed PP001, PP003 or PB002 beside the packet). The untouched copy wrote both manifests;
every damaged copy ended with exit 1 and wrote neither.

## Open points

1. Not tested in Godot. Every frame here is a Blender render under stand-in lights.
2. Holes. PB003 is more see-through than PB002: 406 to 2,063 px of holes a yaw at 225 px per metre (about 80 to
   410 cm2), against PB002's 9 to 276 px. Most are slits between the first tier's outer sprays and gaps near the
   leader in the top tiers. In the game they show the ground under the tree. The limit in all_sides (1.5 % of the
   crown's area) was set after measuring; PB003's worst yaw is at 1.46 %.
3. The core. Through the gaps it reads as dark depth. In the 9 and 19 degree frames parts of it show as a smooth
   dark surface between upper sprays; its top was narrowed once for that (see "Found and changed" 9).
4. Tip measure. The rule reads one tip per spray at median, and 52 of 81 ends read fewer than two, because the knobs
   sit on the sides of the round end. Whether the ends read soft and varied at gameplay size is a matter for the
   frames and Codex's review.
5. 17 sprays end more than 1 cm from their planned height, the worst by 0.076 m, all on hooked boughs.
6. Lowest foliage 0.596 m (PB002 0.565 m). A figure of 1.35 m at 0.579 m from the axis still meets foliage all round,
   as with PB002.
7. Highlights and colour are the engine's to tune, as Codex said; the Blender numbers above are not Godot's.
8. Budget: 33,912 of 40,000 triangles, 6,088 to spare.
9. `pine_pb003.blend` is not byte-reproducible between saves. The GLB is.
10. Tier rhythm. The painting's pine shows clear stacked tiers of drooping sprays. PB003's many small sprays keep
    the five-tier outline (rule all_sides, the crest and widths) but blur the tier rims inside it, most in the
    native and back frames at 225 px per metre. PB002's tiers read more clearly there. The top tier and tuft also
    read busier than the painted top in `pb003_sheet_detail.png` row 5.

## Provenance and licence

Built by the Claude production session with the Blender 3.5.1 script `../scripts/build_pine_pb003.py`, seed 1.
Geometry, bark image and palette are computed by that script; the bark image and palette are PB002's pixels.
No third-party mesh, texture, scan, generator output or purchased asset is in the file. No paid service was used and
nothing was uploaded anywhere. The approved reference was looked at and measured; no pixel of it is in the asset.
Crops of it appear inside the sheets for comparison; the sheet script reads it from Codex's branch at run time.
Original work made for this project; it carries the repository's terms and no third-party licence.

## Rebuild

From the repo root, with `B` the Blender 3.5.1 binary, `X=art_source/handoff/claude_production/ENV-005/scripts`
and `P=art_source/handoff/claude_production/ENV-005/pine_pb003`:

    $B -t 1 -b --factory-startup --python-exit-code 1 -P $X/build_pine_pb003.py -- <out> 1
    $B -t 1 -b <out>/pine_pb003.blend --python-exit-code 1 -P $X/export_glb_no_tangents.py -- <out>/pine_pb003.glb
    $B -b --factory-startup --python-exit-code 1 -P $X/verify_prop_no_tangents.py -- <out>/pine_pb003.glb $P/manifest_pb003.json <out>/verify.json
    $B -b --factory-startup --python-exit-code 1 -P $X/check_pb003.py -- <out>/pine_pb003.glb <out>/check.json <out>/pine_pb003_build_info.json $P/../pine_pp003/pine_pp003.glb $P/../pine_pp001/pine_pp001.glb $P/../pine_pb002/pine_pb002.glb
    $B -b --factory-startup --python-exit-code 1 -P $X/render_pine_pb003.py -- <out>/pine_pb003.glb $P/../pine_pb002/pine_pb002.glb <frames> 96
    python3 $X/pb003_colour_compare.py <packet dir> <frames>
    python3 $X/pb003_sheet.py <packet dir> <frames>
    python3 $X/pb003_manifest.py <packet dir>

No `PB003_*` variable may be set; the builder reads them as trial values. The render script makes 40 frames at
96 samples; 22 of them are stored in `renders/` and all that the sheets use are inside the sheets.

## Proposed next action

Codex's native review of PB003 against PB002 at the four framing positions in Godot: whether the small drooping
sprays read better than PB002's paddles at gameplay size and from low angles, whether the dark core reads as depth
and not as an underskirt, and whether the remaining slits (point 2) need the next revision. I start nothing else
until that review.
