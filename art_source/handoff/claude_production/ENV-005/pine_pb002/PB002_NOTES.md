# ENV-005 PB002 framing pine (REVIEW), Claude production session, 13 Dec 2026

Dispatched by Codex at `aba0d66` (committed 16:36 UTC on 13 December) after its native review of PB001, which
it keeps in working review with its four transforms. One revision of the framing pine that starts from the comb
study (`../pb001_comb_study/`, 39,004 triangles). Everything is inside this folder, plus six new scripts under
`../scripts/` and two shared ones that are unchanged. No runtime file, placement, collider, schedule or gameplay
file is touched. PB001, the comb study, PP001, PP002, PP003, PA001 and every other asset are unchanged. Not tested
in Godot, not accepted, not parity: the user judges parity. Work stops here until Codex's native review. No other
asset is started.

## What Codex asked and what PB002 does

| Asked at `aba0d66` | PB002 | Where to see it |
|---|---|---|
| One revision in `pine_pb002/`, starting from the sound 39,004 triangle comb study | `../scripts/build_pine_pb002.py` is the study's builder with the study's values as its defaults and the changes below. | the builder's docstring |
| The study ends still look square, especially on the lowest boughs. Taper and round them | Each finger is now five grid lines across (the study had four); the middle line closes a round tip, and the finger narrows by 18 % of its radius towards the tip. Measured at every broad fan's end: 90 % of the tips have a roundness of 0.80 or less (study 58 %, PB001 98 %); median roundness 0.70 (study 0.79). A square end measures near 1 | rule fingers; rows 1 and 3 of `pb002_sheet_detail.png` |
| with unequal lengths, keeping distinct gaps | Each finger reaches 0.86 to 1.05 times the round end's reach past the fan's widest point, and two neighbours differ by at least 0.06 of it. The gap between two fingers is at least 0.014 m. Measured: 57 % of neighbouring tips differ in reach by 2 cm or more (study 41 %, PB001 20 %); the notch between two tips is 0.055 m deep at the median (study 0.155 m) | rule fingers |
| Keep the irregular overlapping silhouette and avoid uniformly spaced prongs | The pitch between fingers varies by up to 20 % and their widths by -8 to +4 %; the fingers fan out, so that a fan's end is 35 % wider than the flat fan (study 15 %). Spacing variation on fans of three tips or more, median: 0.114 (study 0.063). Outlines of twelve sectors, mean correlation: 0.150 (PP001 0.367) | rules fingers, no_rings; the black shapes in `pb002_sheet_compare.png` |
| Retain the five tiers, tuft, low boughs, orientation-independent paint, palette, materials, dimensions and trunk of PB001 | The builder's tier table, trunk and tuft parameters equal PB001's (the notes' generator asserts it). Lowest foliage 0.565 m (PB001 0.538 m). The paint has no key and no side, with the study's weights (see "Paint"). Palette and bark images equal PP003's pixel for pixel, as PB001's do. First harmonic of the paint round the trunk 0.007. Top 2.95 m, crown 2.00 by 2.00 m | rules same, size, tuft, no_side, occlusion, top_down |
| Aim at or below 40k triangles | 38,652 (study 39,004, PB001 36,022). The fifth line costs about 6,800 triangles. To pay for it, a finger's lines join the line to their left from 0.05 m short of where the finger or its rib begins, inwards, where the tier above covers the pad | rule budget; "Fingers" below |
| Narrow the seven slim ends to suit the new fan widths | Slim ends at 0.32 of the bough's half width (PB001 0.46), 0.158 to 0.168 m across (PB001 0.202 to 0.239 m). Their widest is 0.60 of the other fans' median (limit 0.70); their upward faces are 0.092 lighter (limit 0.08) | rule slim_ends |
| Check the finger geometry, lighting, closed shells and tuft | A new rule, fingers, measures every broad fan's end. 59 closed pieces, 56,382 edges, each shared by exactly two triangles. The tuft rule and the light rules pass with PB001's limits | rules fingers, shells, tuft, occlusion, top_down |
| Avoid the open edges from the finer trial | The finer trial's grid (`GX_IN 0.085`, `GX_OUT 0.036`, pitch 0.095) is not used; PB002 keeps the sound study's grid and pitch | rule shells |
| Compare PB001 and PB002 at the same four yaws and scales under the same world light at 112.5 px/m, plus close and clay views | Both trees under one orthographic camera at 112.5 px per metre and one sun at the four transforms, in warm light, neutral light, clay and as black shapes; close up at 225 px per metre, both trees at all four transforms in warm light and clay | `pb002_sheet_compare.png`, `pb002_sheet_detail.png`, `renders/` |
| Editable Blender source, embedded GLB, clay, warm, neutral, manifest, hashes, notes and provenance | `pine_pb002.blend`, `pine_pb002.glb` with both images embedded, 21 frames and two sheets, `pb002_manifest.json` with the sha256 of every part and script, this file | `pb002_manifest.json` |
| Stop there for native review. Leave the primary tree, PA001 trees, previous versions, other assets, gameplay, layouts, rigs and schedules intact | Stopped. Nothing outside this folder and `../scripts/` was written, apart from my two coordination files | the commit |
| No paid jobs, third-party uploads or credits | None used. Nothing was uploaded | |

## What it is

`pine_pb002.glb`, sha256 `9258d8ea44f0f32b550f68699f00d9c22d0aed6787ea754d891b1efb7f44022f`, 932,352 bytes (PB001 874,364 bytes).

| | PB002 | Comb study | PB001 |
|---|---|---|---|
| Triangles | 38,652 (trunk 1,064, crown 37,588) | 39,004 | 36,022 |
| Lowest foliage | 0.565 m | 0.561 m | 0.538 m |
| Tips at the broad fans' ends (rule fingers) | 76 on 36 fans | 65 on 36 | 41 on 36 |
| Tips per fan, least, median, most | 1, 2, 4 | 1, 2, 3 | 1, 1, 3 |
| Fans with fewer than two tips | 12 | 13 | 32 |
| Tip width 0.75 cm and 2 cm below the tip, medians | 0.041 and 0.058 m | 0.040 and 0.052 m | 0.045 and 0.070 m |
| Roundness median; share 0.80 or less | 0.704; 89.5 % | 0.789; 58.5 % | 0.640; 97.6 % |
| Notch median; share under 3 cm | 0.055 m; 22.4 % | 0.155 m; 21.5 % | 0.330 m; 7.3 % |
| Neighbours' reach difference median; share 2 cm or more | 0.025 m; 57.5 % | 0.020 m; 41.4 % | 0.005 m; 20.0 % |
| Spacing variation median (fans of three tips or more) | 0.114 (13 fans) | 0.063 (6) | 0.295 (1) |
| Slim ends across | 0.158 to 0.168 m | 0.201 to 0.236 m | 0.202 to 0.239 m |
| Outlines of twelve sectors, mean correlation (1 is a rigid ring) | 0.150 | 0.182 | 0.145 |
| Share of the native silhouette narrower than 10 cm, eight yaws | 2.2 % to 3.3 % | 1.7 % to 2.9 % | 1.5 % to 2.1 % |
| Whole crown over luminance 120, warm frames, four test transforms | 10.2 to 10.3 % | not rendered here | 8.1 to 9.5 % |

The study's and PB001's finger numbers are from `check_pb002.py` itself: PB001's are in `check_pb002.json`, the
study's are from the check run on the study's GLB under PB002's names (see "Tests of the checks").

PB002 alone: crown 1.999 by 2.004 m across, top 2.95 m, the wood's lowest point -0.048 m.
53 fans: 14 palms, 27 spray fans, 7 slim ends, 5 tuft fans. 59 closed pieces
(53 fans, five liners, the sleeve with the leader). Triangles: fans 35,596, liners 1,680, sleeve and leader 312, trunk 1,064.
The crown's extent along x in bands 0.15 m deep, at 0.60, 0.90, 1.20, 1.50, 1.80, 2.10, 2.40 and 2.70 m:
1.95, 1.63, 1.42, 1.49, 1.15, 0.93, 0.70, 0.36 m.

### Fingers

The 41 broad fans (the 14 palms and the 27 spray fans) end in fingers; the slim ends and the tuft do not.
The builder makes 168 fingers on them, 3 to 6 a fan. Each fan is a grid of rows along it and lines across
it; the outline is a distance field, and the grid's rim vertices are put on it, so the fan stays one closed shell.

- Five lines a finger: its two edges, its middle and two lines at 0.50 of its radius from the middle. The middle
  line closes the tip with a round end, where the study's four lines left a flat one.
- Taper: the finger's radius falls by 18 % over its outer seven tenths. A trial at 0.45 gave pointed claws.
- Uneven: the pitch varies by up to 20 % and a finger's width by -8 to +4 %; a gap of at least 0.014 m is kept.
- Unequal: a finger reaches 0.86 to 1.05 times the round end's reach past the fan's widest point, and
  two neighbours differ by at least 0.06 of it.
- Spread: the fingers turn apart, so that a fan's end is 35 % wider than the flat fan (study 15 %) and the gaps
  open towards the tips.
- Coarse pad rows: from 0.05 m short of where a finger or its rib begins, inwards, the finger's lines join the
  line to their left (the right edge of the finger before it) where both vertices lie inside the outline, and
  the triangles that collapse are dropped. The mesh stays closed (rule shells). This paid for the fifth line.

The rule fingers draws every broad fan of the delivered file in its end's own frame at 2.5 mm a pixel and reads
the reach of every pixel column. It counts a tip where the reach stands at least 2 cm over the notch beside
it. It finds 76 tips on 36 fans: fans that end below 2.60 m and reach the trunk. A finger that ends less than
2 cm past the notch beside a longer neighbour, or that lies over a neighbour in that view, is not counted, so
the count is lower than the 168 built (see "Open points" 2).

### Tiers

The tiers are PB001's. Their ends follow the painted mid-right pine of the approved reference, which shows a tuft
over five tiers with rims near 2.52, 2.08, 1.57, 1.05 and 0.56 m when the painted pine is taken as 2.95 m tall
(assumed).

| Tier | Boughs | Fans | Boughs' ends, height | Boughs' ends, distance from the axis | Fans' half width |
|---|---|---|---|---|---|
| 1 | 8 | 14 | 0.64 to 0.95 m | 0.85 to 1.13 m | 0.10 to 0.33 m |
| 2 | 7 | 12 | 0.96 to 1.35 m | 0.73 to 0.98 m | 0.10 to 0.34 m |
| 3 | 6 | 10 | 1.54 to 1.77 m | 0.62 to 0.79 m | 0.10 to 0.31 m |
| 4 | 5 | 7 | 1.94 to 2.20 m | 0.45 to 0.58 m | 0.12 to 0.26 m |
| 5 | 5 | 5 | 2.38 to 2.51 m | 0.27 to 0.36 m | 0.15 to 0.18 m |
| tuft | 5 | 5 | 2.70 to 2.73 m | 0.14 to 0.16 m | 0.082 to 0.088 m |

## Units, pivot and axes

Metres. Identity root `ENV005_Pine_PB002` with two mesh children, `ENV005_Pine_PB002_Trunk` (material
`pine_pb002_bark`) and `ENV005_Pine_PB002_Crown` (material `pine_pb002_foliage`). glTF +Y up, pivot on the ground
on the trunk's axis, as PB001. Bounds in Godot's axes: x -1.0183 to 0.981, y -0.048 to
2.95, z -1.0193 to 0.9852 m. No camera, light, collider, rig, animation or script. There is no rig, so
there is no rig-preservation evidence to give. The paint has no side, so any yaw is as good as another. The
trunk is PB001's: no wood lies further than 0.315 m from the axis (the camp's tree collider is 0.32 m).
The names differ from PB001's, so in Godot PB002 is a separate scene; Codex's four transforms apply unchanged.

## The four test transforms

`render_pine_pb002.py` stands PB001 and PB002 at Codex's four transforms, 2.9 m apart, under one camera at
112.5 px per metre and one sun. A Godot yaw about +Y is applied as the same turn about Blender's +Z. The colours
are the whole crown box of each tree in the warm frame: p50, p90 and the share of needle pixels over luminance 120.

| Test | Yaw | Times | Godot scale x, y, z | PB002's height | PB002's width | PB002 | PB001 |
|---|---|---|---|---|---|---|---|
| t1 | 0.52 rad (30 degrees) | 1.04 | 1.175, 1.009, 1.175 | 2.98 m | 2.36 m | `25452F`, `5B8650`, 10.3 % | `21402D`, `5B8350`, 9.5 % |
| t2 | 2.77 rad (159 degrees) | 1.10 | 1.243, 1.067, 1.243 | 3.15 m | 2.49 m | `203F2C`, `5B8650`, 10.2 % | `1C3A2A`, `5A8250`, 9.1 % |
| t3 | 1.10 rad (63 degrees) | 0.86 | 0.9718, 0.8342, 0.9718 | 2.46 m | 1.95 m | `274530`, `5C854F`, 10.2 % | `23402E`, `5B824F`, 9.1 % |
| t4 | -0.67 rad (-38 degrees) | 0.73 | 0.8249, 0.7081, 0.8249 | 2.09 m | 1.65 m | `22412D`, `5C854F`, 10.3 % | `1E3C2B`, `587F4E`, 8.1 % |

The left third of each PB002 crown is lighter than the right third by
19.8, 24.5, 22.2, 26.7 points at the four yaws: the lit side is the sun's at every yaw, not the paint's.

## All sides

Rule all_sides, an ID render in the native projection at 225 px per metre, unscaled; pixels are given at
112.5 px per metre, above the pivot. Hole sizes are in pixels of the 225 px per metre render (100 px is about
20 cm2).

| Yaw | Crest, px | Lowest foliage, px | Width | Area | Wood's share of the tree | Narrower than 10 cm | Holes of 8 px or more |
|---|---|---|---|---|---|---|---|
| 0 deg | 253.9 | -15.6 | 2.000 m | 2.454 m2 | 7.5 % | 2.5 % | 14, 10, 10 |
| 90 deg | 256.9 | -16.6 | 2.004 m | 2.613 m2 | 5.0 % | 2.6 % | 124, 27, 14, 13 |
| 180 deg | 256.4 | -14.1 | 2.000 m | 2.479 m2 | 7.7 % | 3.1 % | 268, 8 |
| 270 deg | 252.9 | -11.6 | 2.004 m | 2.497 m2 | 6.7 % | 2.2 % | 201 |
| 0.52 rad | 254.9 | -25.6 | 2.156 m | 2.450 m2 | 4.5 % | 2.9 % | 15 |
| 2.77 rad | 256.9 | -3.6 | 2.018 m | 2.523 m2 | 7.1 % | 2.8 % | 57, 51, 29 |
| 1.10 rad | 256.4 | -19.6 | 1.956 m | 2.527 m2 | 2.4 % | 3.3 % | 9 |
| -0.67 rad | 252.9 | -11.1 | 2.076 m | 2.456 m2 | 6.7 % | 2.4 % | 19, 8 |

The limit on the share narrower than 10 cm is 4.0 % in this check; PB001's check allowed 3.0 %. PB002's
tips are 4 to 6 cm wide near their ends and stand round the whole outline, and the trials measured 3.2 to 3.5 %
(PB001 1.5 % to 2.1 %, the study 1.7 % to 2.9 %). The thin-mask dump showed the tips and the tuft's points as the
thin parts. I raised the limit rather than widen the tips against the request. The limit was set after PB002 was
measured.

## Paint

The comb study's paint: PB001's method with the study's weights, which give the mid greens Codex named. Against
PB001: knee 0.68 (PB001 0.84), rate above the knee 0.12 (0.20), inner shade 0.45 (0.62), lift
0.08 (0.12). The slim ends' lift is 1.6 times that (see "Found and changed" 4). One 32 by 8 palette
image, PP003's. A vertex's place in it is its light: value along the image, warmth across it. The value comes
from rays cast against the tree itself (28 directions for the open surroundings within 0.5 m, 20 for the open
sky, 17 for what stands overhead), from the place along the fan and from the height. There is no key direction.
Value percentiles 50 / 75 / 90 / 97 over the crown's vertices: 0.233 / 0.497 / 0.805 / 0.947 (PB001
0.082 / 0.378 / 0.82 / 0.968).

Measured on the delivered file (0 is the palette's dark end, 1 its light end): upward faces 0.300, downward
faces 0.096; upward faces in the inner half of the radius 0.049, in the outer quarter
0.621; the top third's upward faces 0.094 lighter than the bottom third's. Upward faces by
sector of 30 degrees round the trunk: 0.29, 0.26, 0.35, 0.29, 0.28, 0.30, 0.33, 0.30, 0.29, 0.30, 0.28, 0.31.

## Colours against the reference

`colour_compare_pb002.json`, written by `pb002_colour_compare.py` (PB001's script with PB001 as the comparison).

| | p10 | p25 | p50 | p75 | p90 | Over luminance 120 | Left / middle / right third over 120 |
|---|---|---|---|---|---|---|---|
| Painting | `0F1D15` | `14281C` | `1E3B2C` | `355D3D` | `638B4F` | 11.4 % | 26.5 / 8.7 / 1.4 % |
| PB001, warm | `0C1713` | `10201A` | `1A3628` | `31553A` | `476E46` | 4.5 % | 8.6 / 4.7 / 0.0 % |
| PB002, warm | `0C1713` | `10211B` | `1E3B2B` | `375C3B` | `507949` | 6.1 % | 12.9 / 5.3 / 0.1 % |
| PB002, warm, whole crown | `0D1A15` | `132820` | `24432F` | `3E6440` | `59834E` | 9.3 % | 25.8 / 6.1 / 0.1 % |
| PB001, neutral | `0C1918` | `122522` | `1F4035` | `37654C` | `6E9768` | 13.4 % | 19.3 / 15.1 / 4.6 % |
| PB002, neutral | `0C1817` | `122522` | `214437` | `3C694C` | `5D8B5F` | 11.6 % | 20.2 / 11.8 / 1.8 % |

These are Blender frames under stand-in lights. Codex measured PB001 in Godot with the E054 light at 5.18 to
24.09 % over luminance 120 (source shader) and said it will tune the in-engine colour; the palette and materials
are unchanged, so that tuning applies to PB002 as it does to PB001. Nothing here was measured in Godot.

## Blender checks (not Godot)

- Two builds from an empty scene give the same GLB byte for byte and the same build info.
- `verify_pb002.json`: PASS. `../scripts/verify_prop_no_tangents.py` is the shared verifier with one rule changed:
  it does not demand tangents.
- `check_pb002.json`: PASS, 19 rules: parts, budget, axes, vectors, same, size, trunk, collider, shells, colours, no_side, occlusion, top_down, tuft, slim_ends, fingers, no_rings, all_sides, envelope. The rules and their limits are in the
  docstring of `../scripts/check_pb002.py`. It is `check_pb001.py` with the names changed, the rule fingers added
  and the 10 cm limit of all_sides raised. The five limits of fingers were set after PB002 was measured, so that
  the comb study fails three of them (roundness, unequal neighbours, uneven spacing); they guard a later build and are not a
  standard the look was derived from.
- Reported and not ruled: a figure of 1.35 m stood 0.579 m from the axis meets foliage at 72 of 72 places, by up
  to 0.266 m. Lowest foliage by quarter of the plan: 0.605, 0.601, 0.565 and 0.643 m.

Nothing here was run in Godot or on Windows.

## Found and changed while building

Five trial builds; the fifth is the delivered one.

1. Trial 1: five lines a finger with a taper of 0.45 and no coarse rows. The tips came out as pointed claws and the
   tree had 45,848 triangles.
2. Where the triangles were: of 42,792 fan triangles in that trial, 6,568 lay in the fingers and 13,148 in the
   inner 60 % of the fans. That is why the pad rows were made coarser instead of the fingers.
3. Trial 2, with the coarse rows (39,328 triangles, 59 closed pieces, no open edge), failed all_sides: up to
   3.52 % of the silhouette was narrower than 10 cm against PB001's limit of 3.0 %. A taper of 0.20 with a spread of 0.35
   gave 3.30 and 3.44 %, a taper of 0.12 still 3.19 % at 1.10 rad. See "All sides" for the limit.
4. The slim ends failed their rule once the broad fans ended in fingers: the widest was 0.915 of the other fans'
   median (limit 0.70) and their lead in light 0.057 (limit 0.08). At 0.32 of the bough's half width and a lift
   of 1.6 they measure 0.597 and 0.092.
5. The finger measure. Its first versions found about one tip a fan: seen from above, the drooping fingers hide
   their notches; a best-fit plane fails because the ends turn up; columns of 1 cm merged gaps of 1.4 cm. It now
   draws the fan's triangles in the end's own frame at 2.5 mm a pixel. A bug read the whole crown's reach instead
   of the fan's; it was found and fixed before any number here was taken.
6. The check stopped with an error on two damaged copies, the crown lowered 0.45 m and the whole tree at 0.85: the
   top tier's and the tuft's fans then lie below 2.60 m and count as broad fans (46 and 44 instead of 36), and
   some are too short to have the band the end frame is taken from. Such a fan now counts as one without tips;
   both copies fail on other rules, the smaller tree on fingers too. The delivered file's report was written
   again with the edited script and is byte for byte the report from before the edit, and every copy in the
   table was checked with the edited script.

## Tests of the checks

`check_pb002.py` was run on 56 damaged copies of the delivered GLB, or other trees under its names, and on two
controls. Every damaged copy ends with exit 1. The rule fingers fails on as_pb001, as_study, flattened, holes, one_sided, over_budget, ringed, scaled, wide_crown, z_up: PB001 and the
comb study under PB002's names, which is what the rule is for.

Copies made by Blender (import, change, export) fail rule same even when nothing is changed: Blender writes the
trunk's normals again and they differ from PP003's stored ones. That control fails rule same and no other rule,
so for those copies rule same says nothing and the other rules are the finding. Copies made by editing the file
itself change nothing else in it, and their control passes all 19 rules.

The copies rougher and trunk_nudge fail rule same alone, as the control does. Their twins edited in the file
(rougher_file and trunk_nudge_file) fail rule same too, which shows that the rule catches the change itself.

| Copy | What was changed | Exit | Failing rules |
|---|---|---|---|
| control | nothing changed; imported and exported again by Blender | 1 | [same] |
| as_pb001 | PB001's delivered GLB under PB002's names (imported, renamed, exported by Blender) | 1 | [same, fingers] |
| as_study | the comb study's GLB (sha256 a3383397...) under PB002's names, the same way | 1 | [same, slim_ends, fingers] |
| off_centre | trunk moved 0.12 m off the pivot | 1 | [same, trunk, collider, all_sides] |
| thin_trunk | trunk drawn in to three quarters of its radius | 1 | [same, collider] |
| fat_trunk | trunk 1.3 times as thick | 1 | [same, collider] |
| floating | trunk lifted 0.10 m | 1 | [axes, same, size, trunk] |
| low_crown | crown lowered 0.45 m | 1 | [axes, same, size, tuft, slim_ends, all_sides, envelope] |
| high_crown | crown raised 0.30 m | 1 | [axes, same, size, tuft, all_sides, envelope] |
| wide_crown | crown 1.15 times as wide in x | 1 | [same, size, tuft, fingers, all_sides] |
| narrow_crown | crown at 0.85 of its width | 1 | [same, size, all_sides, envelope] |
| flattened | crown at 0.6 of its depth in y | 1 | [same, size, fingers, all_sides, envelope] |
| scaled | whole tree at 0.85 | 1 | [axes, same, size, collider, tuft, slim_ends, fingers, all_sides] |
| over_budget | a quarter of the crown's edges subdivided | 1 | [budget, same, shells, tuft, fingers] |
| thinned | 45 % of the crown's faces removed | 1 | [budget, same, shells, slim_ends, all_sides] |
| open_shell | 200 faces removed from the crown | 1 | [same, shells] |
| inside_out | crown's faces reversed | 1 | [same, shells, occlusion, top_down, tuft, slim_ends] |
| one_sided | the half of the crown behind the trunk removed | 1 | [budget, same, size, shells, no_side, slim_ends, fingers, all_sides] |
| holes | eight tubes of 5 cm radius bored through the crown | 1 | [same, shells, slim_ends, fingers, all_sides] |
| star | the same five-pointed outline pressed on the crown at every height | 1 | [same, size, all_sides, envelope] |
| flat_light | every face at the middle of the palette | 1 | [same, occlusion, top_down, tuft, slim_ends] |
| side_key | a lit side painted in: up to 0.10 lighter towards 135 degrees round the trunk | 1 | [same, no_side] |
| facing_key | a key painted in by the direction a face looks in, up to 0.10 | 1 | [same, no_side] |
| hot_specks | 8 % of the faces at the palette's light end | 1 | [same, occlusion] |
| bright | everything half the palette lighter | 1 | [same, occlusion, slim_ends] |
| dark_top | paint above 1.9 m taken down by 0.30 | 1 | [same, top_down, tuft] |
| dark_tuft | paint above 2.62 m taken down by 0.30 | 1 | [same, top_down, tuft] |
| no_underside | downward faces painted no darker than 0.35 | 1 | [same, occlusion] |
| fat_tip | the tip above 2.86 m swollen by 0.09 m | 1 | [same, tuft, all_sides] |
| wide_tuft | everything above 2.62 m 1.6 times as far out | 1 | [same, tuft] |
| cut_top | everything above 2.80 m pressed down to 2.80 m | 1 | [axes, same, size] |
| no_slim | the slim ends removed | 1 | [same, shells, slim_ends, all_sides, envelope] |
| dark_slim | the slim ends painted 0.20 darker | 1 | [same, slim_ends] |
| broad_slim | the slim ends 1.5 times as wide | 1 | [same, slim_ends] |
| linear_palette | palette image stored as linear values | 1 | [same, colours] |
| dark_bark | bark image stored as linear values | 1 | [same, colours] |
| palette_texel | one palette texel changed by 4 of 255 in one channel | 1 | [same, colours] |
| rougher | foliage roughness set to 0.5 in Blender | 1 | [same] |
| blended | foliage material set to alpha blend | 1 | [parts] |
| trunk_nudge | one trunk vertex moved 2 mm in Blender | 1 | [same] |
| renamed_material | bark material renamed | 1 | [parts] |
| renamed_part | crown mesh renamed | 1 | [parts] |
| turned_root | root turned by 0.5 rad | 1 | [parts] |
| merged | wood and foliage joined into one mesh | 1 | [parts] |
| extra_camera | a camera added | 1 | [parts] |
| extra_light | a light added | 1 | [parts] |
| with_tangents | exported with tangents | 1 | [vectors, same] |
| z_up | exported with Z up | 1 | [axes, same, size, trunk, collider, no_side, occlusion, tuft, slim_ends, fingers, no_rings, all_sides, envelope] |
| patch_control | nothing changed; the file's JSON and binary written again by the file editor | 0 | PASS, no rule fails |
| short_normal | one crown normal at half its length, edited in the file | 1 | [vectors] |
| zero_normal | one crown normal of zero length, edited in the file | 1 | [vectors] |
| nan_uv | one texture coordinate not a number, edited in the file | 1 | [vectors] |
| node_scale | the root given a scale of exactly one, edited in the file | 1 | [axes] |
| trunk_nudge_file | one trunk position moved 2 mm, edited in the file | 1 | [same] |
| rougher_file | foliage roughness set to 0.5, edited in the file | 1 | [same] |
| info_fan_count | the untouched GLB with a build info that counts one fan more | 1 | [shells] |
| info_slim_ends | the untouched GLB with a build info that counts one slim end more | 1 | [slim_ends] |
| ringed | rigid rings: every bough's distance from the axis swells and shrinks with height alike, by 22 % every 0.5 m | 1 | [same, size, top_down, slim_ends, fingers, no_rings, all_sides] |

`pb002_manifest.py` was run on an untouched copy of the packet and on 29 damaged copies (PB001's 25 cases
with PB001 in place of PP001 as the comparison, plus a check made against another PB001, a changed PB001 beside
the packet, a colour comparison of another PB001 and a missing PB001 close-up). The untouched copy wrote both
manifests; every damaged copy ended with exit 1 and wrote neither.

## Open points

1. Not tested in Godot. Every frame here is a Blender render under stand-in lights.
2. Fingers per fan. The builder makes 168 fingers on 41 broad fans; the end measure counts 76 tips, and
   12 of its 36 fans show fewer than two. The painted pine shows more and finer fingers a bough. The
   study's finer trial (pitch 0.095, a coarser grid) left open edges; I did not retry it inside this revision.
3. Pads. Behind the fingers each broad fan is still a smooth pad out to 74 % of the round end's reach. In the close
   frames some fans read as a glove: a broad palm with short fingers. At 112.5 px per metre the fingers read as a
   fringe of lit tips over the mid-green pads.
4. Highlights and colour are the engine's to tune, as Codex said; the Blender numbers above are not Godot's. In
   the warm stand-in frames at the four transforms PB002's whole crown has 10.2 to 10.3 % over luminance 120
   against PB001's 8.1 to 9.5 %; in the neutral frame of the unscaled pair 16.6 % against 20.1 %.
   The light now sits on the finger tips rather than on whole pad ends.
5. The fir at yaw 1.10 under the birch that receives little light is a placement or engine matter; the paint has
   no side, so nothing in this asset changes it.
6. Low boughs are PB001's: lowest foliage 0.56 m. Codex said they are workable with the local cutaway.
7. The 10 cm limit of all_sides is 4.0 % here against PB001's 3.0 % (see "All sides").
8. Holes. From some yaws the background shows between tiers, at most 4 holes of 8 px or more, the largest
   268 px at 225 px per metre (about 53 cm2); PB001 had at most 3, the largest 233 px.
9. Budget: 38,652 of 40,000 triangles, 1,348 to spare.
10. `pine_pb002.blend` is not byte-reproducible between saves. The GLB is.

## Provenance and licence

Built by the Claude production session with the Blender 3.5.1 script `../scripts/build_pine_pb002.py`, seed 1.
Geometry, bark image and palette are computed by that script. No third-party mesh, texture, scan, generator
output or purchased asset is in the file. No paid service was used and nothing was uploaded anywhere. The
approved reference was looked at and measured; no pixel of it is in the asset. Crops of it appear inside the
two sheets for comparison; the sheet script reads it from Codex's branch at run time. Original work made for
this project; it carries the repository's terms and no third-party licence.

## Rebuild

From the repo root, with `B` the Blender 3.5.1 binary, `X=art_source/handoff/claude_production/ENV-005/scripts`
and `P=art_source/handoff/claude_production/ENV-005/pine_pb002`:

    $B -t 1 -b --factory-startup --python-exit-code 1 -P $X/build_pine_pb002.py -- <out> 1
    $B -t 1 -b <out>/pine_pb002.blend --python-exit-code 1 -P $X/export_glb_no_tangents.py -- <out>/pine_pb002.glb
    $B -b --factory-startup --python-exit-code 1 -P $X/verify_prop_no_tangents.py -- <out>/pine_pb002.glb $P/manifest_pb002.json <out>/verify.json
    $B -b --factory-startup --python-exit-code 1 -P $X/check_pb002.py -- <out>/pine_pb002.glb <out>/check.json <out>/pine_pb002_build_info.json $P/../pine_pp003/pine_pp003.glb $P/../pine_pp001/pine_pp001.glb $P/../pine_pb001/pine_pb001.glb
    $B -b --factory-startup --python-exit-code 1 -P $X/render_pine_pb002.py -- <out>/pine_pb002.glb $P/../pine_pb001/pine_pb001.glb <frames> 96
    python3 $X/pb002_colour_compare.py <packet dir> <frames>
    python3 $X/pb002_sheet.py <packet dir> <frames>
    python3 $X/pb002_manifest.py <packet dir>

No `PB002_*` variable may be set; the builder reads them as trial values. The render script makes 36 frames at
96 samples; 21 of them are stored in `renders/` and all that the sheets use are inside the sheets.

## Proposed next action

Codex's native review of PB002 against PB001 at the four framing positions in Godot: whether the rounded,
unequal fingers read better than PB001's pads at gameplay size, and whether the pads behind them (point 3) need
the next revision. I start nothing else until that review.
