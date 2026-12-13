# ENV-005 PB001 framing pine (REVIEW), Claude production session, 13 Dec 2026

Dispatched by Codex at `b27a33d` (taken at 23:19 UTC on 12 December) after its native review of PP003: one
reusable smaller decorative pine for the four PP001 framing positions. Everything is inside this folder, plus six
new scripts under `../scripts/` and two shared ones that are unchanged. No runtime file, placement, collider,
schedule or gameplay file is touched. PP001, PP002, PP003, PA001 and every other asset are unchanged. Not tested
in Godot, not accepted, not parity: the user judges parity. Work stops here until Codex's native review. No other
asset is started.

## What Codex asked and what PB001 does

| Asked at `b27a33d` | PB001 | Where to see it |
|---|---|---|
| ONE reusable smaller decorative pine for the four PP001 framing positions, in `pine_pb001/` | One GLB. It is meant to be placed four times with Codex's four transforms; nothing here places it | `pine_pb001.glb` |
| Leave the primary tree, the 14 large PA001 pines and all other assets alone | Nothing outside this folder and `../scripts/` was written, apart from my two coordination files | the commit |
| About 2.95 m tall, 2 m wide | Top 2.95 m, crown 2.05 by 2.04 m | rule size |
| Ground pivot, +Y up, untransformed root | No node carries a rotation, scale, translation or matrix. The height runs along glTF +Y from -0.048 to 2.95 m. The wood's cut at the ground has wood in all twelve sectors of 30 degrees round the origin | rule axes |
| Separate opaque bark and foliage | Two meshes with one material each, both OPAQUE | rule parts |
| Target 25 to 40k triangles | 36,022 triangles (PP001 85,064, PP003 82,970) | rule budget |
| PP003's irregular overlapping groups, dark interior and draping silhouette | The fans are built as PP003's and droop along the same kind of line. 10 boughs are two overlapping fans of unequal length, 7 are a broad fan with a slim fan on its end, 14 are single palms. Dark cones stand under the five tiers and a dark sleeve round the stem. Upward faces in the inner half of the crown's radius are painted 0.053, in its outer quarter 0.594 (0 is the palette's dark end, 1 its light end) | rule occlusion; `pb001_sheet_detail.png` |
| A small bell-like terminal tuft | Partly. Five small fans leave a pointed leader steeply and flare at their ends; the tuft's rim is 0.209 m in radius at 2.66 to 2.76 m and the point 0.023 m above 2.90 m; its upward faces are 0.251 lighter than the rest. The crown widens steadily below it, so the bell is not set off by a waist (see "Open points" 4) | rule tuft; row 5 of `pb001_sheet_detail.png` |
| A few slimmer light ends | 7 boughs end in a slim fan of three fingers, 0.20 to 0.24 m across (the other fans' median is 0.35 m), painted 0.102 lighter on their upward faces | rule slim_ends |
| No rigid rings | The ends of a tier's boughs stand at different heights and distances (see "Tiers"). Measured as the mean correlation between the outlines of twelve sectors: PB001 0.145, PP001 0.367, PP003 0.044 | rule no_rings; the black shapes in `pb001_sheet_compare.png` |
| It must read from all sides under one world light | The tree has no front: sprays, slim ends, hooked ends and lifted boughs are spread round it and every bough of a kind has the same grid. From eight yaws in the native projection the crown is 1.98 to 2.17 m wide and its area stays within 4.6 % of the mean | rule all_sides; rows 1 to 4 of `pb001_sheet_compare.png` |
| Local occlusion and top-to-bottom variation, no fixed side key baked into the paint | The paint is computed from rays against the tree itself and has no key light. First harmonic of the paint round the trunk: 0.005 by place and 0.005 by the direction a face looks in (PP003 with its painted key: 0.063 and 0.065). Upward faces are 0.237 lighter than downward ones. The top third's upward faces are 0.160 lighter than the bottom third's | rules no_side, occlusion, top_down |
| Keep your palette | The palette image and the bark image equal PP003's pixel for pixel (0 and 0 pixels differ), and the two materials' factors and extensions are equal. The trunk is PP003's as stored | rule same |
| No unused tangents | The file carries no tangents and no material has a normal map. Every normal has length 1 within 0.001; every position, normal and texture coordinate is finite | rule vectors |
| Compare to PP001 with the native camera at 112.5 px/m, also close and in clay | Both trees under one orthographic camera at 112.5 px per metre and one sun, in warm light, neutral light, clay and as black shapes; close up at 225 px per metre | `pb001_sheet_compare.png`, `pb001_sheet_detail.png`, `renders/` |
| Test at yaw .52, 2.77, 1.10 and -.67 radians, with XYZ scale (1.13, .97, 1.13) times 1.04, 1.10, .86 and .73 | Both trees are rendered at the four transforms side by side, and PB001 close up at each. The check renders PB001 at the four yaws as well | "The four test transforms" below |
| "I will handle local fit and any cutaway" | Nothing was done for fit. The lowest foliage hangs at 0.54 m (PP001 0.84 m), so no figure passes under it (see "Open points" 2) | reported in `check_pb001.json` |
| Editable Blender source, embedded GLB, clay, warm, neutral, manifest, hashes, notes and provenance | `pine_pb001.blend`, `pine_pb001.glb` with both images embedded, 15 frames and two sheets, `pb001_manifest.json` with the sha256 of every part and script, this file | `pb001_manifest.json` |
| Stop after that packet for native review | Stopped. Previous versions, layout, gameplay, rigs and schedules are as they were | |

## What it is

`pine_pb001.glb`, sha256 `890c9fbd31408543bc53b73840c2eb103c3585c803923308ae2f3b7da66f33aa`, 874,364 bytes (PP001 7,502,100 bytes, PP003 1,909,660 bytes).

| | PB001 | PP001 | PP003 |
|---|---|---|---|
| Triangles | 36,022 (trunk 1,064, crown 34,958) | 85,064 | 82,970 |
| Lowest foliage | 0.538 m | 0.839 m | 1.130 m |
| Outlines of twelve sectors, mean correlation (1 is a rigid ring) | 0.145 | 0.367 | 0.044 |
| Whole crown over luminance 120, warm frames, four test transforms | 8.1 to 9.5 % | 4.2 to 5.2 % | not rendered here |

PB001 alone: crown 2.050 by 2.044 m across, top 2.95 m, the wood's lowest point -0.048 m.
53 fans with 374 lobes: 14 palms, 27 spray fans, 7 slim ends, 5 tuft fans. 59 closed pieces
(53 fans, five liners, the sleeve with the leader), 52,437 edges, each shared by exactly two triangles.
The crown's extent along x in bands 0.15 m deep, at 0.60, 0.90, 1.20, 1.50, 1.80, 2.10, 2.40 and 2.70 m:
2.03, 1.66, 1.71, 1.49, 1.14, 0.99, 0.73, 0.38 m.

### Tiers

The tiers' ends follow the painted mid-right pine of the approved reference, which shows a tuft over five tiers
with rims near 2.52, 2.08, 1.57, 1.05 and 0.56 m when the painted pine is taken as 2.95 m tall (assumed).

| Tier | Boughs | Fans | Boughs' ends, height | Boughs' ends, distance from the axis | Fans' half width |
|---|---|---|---|---|---|
| 1 | 8 | 14 | 0.64 to 0.95 m | 0.85 to 1.13 m | 0.15 to 0.33 m |
| 2 | 7 | 12 | 0.96 to 1.35 m | 0.73 to 0.98 m | 0.15 to 0.34 m |
| 3 | 6 | 10 | 1.54 to 1.77 m | 0.62 to 0.79 m | 0.13 to 0.31 m |
| 4 | 5 | 7 | 1.94 to 2.20 m | 0.45 to 0.58 m | 0.12 to 0.26 m |
| 5 | 5 | 5 | 2.38 to 2.51 m | 0.27 to 0.36 m | 0.15 to 0.18 m |
| tuft | 5 | 5 | 2.70 to 2.73 m | 0.14 to 0.16 m | 0.082 to 0.088 m |

Within a tier every other bough ends higher and shorter (1.8 times PP003's stagger) and every bough's end is moved
by its own random amount of up to 0.10 m times the root of the tier's size. 7 boughs end in a hook whose end points
44 to 50 degrees above level, and 3 boughs are lifted out of their tier.

A slim end is a fan of three fingers on the last part of its bough's line: the middle finger ends the bough, the
two beside it end 0.045 to 0.085 m short and stand 15 to 24 degrees off the axis. The broad fan under it ends
at 0.80 to 0.86 of the bough's length.

## Units, pivot and axes

Metres. Identity root `ENV005_Pine_PB001` with two mesh children, `ENV005_Pine_PB001_Trunk` (material
`pine_pb001_bark`) and `ENV005_Pine_PB001_Crown` (material `pine_pb001_foliage`). glTF +Y up, pivot on the ground
on the trunk's axis, as PP001 and PP003. Bounds in Godot's axes: x -1.0292 to 1.0208, y -0.048 to
2.95, z -1.0357 to 1.008 m. No camera, light, collider, rig, animation or script. There is no rig, so
there is no rig-preservation evidence to give. The tree has no front and the paint has no side, so any yaw is
as good as another. The trunk is PP003's: no wood lies further than 0.315 m from the axis (the camp's
tree collider is 0.32 m).

## The four test transforms

`render_pine_pb001.py` stands PP001 and PB001 at Codex's four transforms, 2.9 m apart, under one camera and one
sun. A Godot yaw about +Y is applied as the same turn about Blender's +Z. The colours are the whole crown box of
each tree in the warm frame: p50, p90 and the share of needle pixels over luminance 120.

| Test | Yaw | Times | Godot scale x, y, z | PB001's height | PB001's width | PB001 | PP001 |
|---|---|---|---|---|---|---|---|
| t1 | 0.52 rad (30 degrees) | 1.04 | 1.175, 1.009, 1.175 | 2.98 m | 2.41 m | `21402D`, `5B8350`, 9.5 % | `1C3322`, `4F723F`, 4.8 % |
| t2 | 2.77 rad (159 degrees) | 1.10 | 1.243, 1.067, 1.243 | 3.15 m | 2.55 m | `1C3A2A`, `5A8250`, 9.1 % | `1F3824`, `517441`, 5.2 % |
| t3 | 1.10 rad (63 degrees) | 0.86 | 0.9718, 0.8342, 0.9718 | 2.46 m | 1.99 m | `23402E`, `5B824F`, 9.1 % | `1A3121`, `4D6F3E`, 4.2 % |
| t4 | -0.67 rad (-38 degrees) | 0.73 | 0.8249, 0.7081, 0.8249 | 2.09 m | 1.69 m | `1E3C2B`, `587F4E`, 8.1 % | `1F3724`, `4F7240`, 4.6 % |

Over the four, PB001's share over luminance 120 runs from 8.1 to 9.5 % and its mean luminance from
60.5 to 63.4 of 255. The left third of each crown is lighter than the right third by
19.6, 23.4, 15.4, 20.8 points at the four yaws: the lit side is the sun's at every yaw, not the paint's.
The largest test tree (t2) is 3.15 m tall and the smallest (t4) 2.09 m.

## All sides

Rule all_sides, an ID render in the native projection at 225 px per metre, unscaled; pixels are given at
112.5 px per metre, above the pivot. Hole sizes are in pixels of the 225 px per metre render (100 px is about
20 cm2).

| Yaw | Crest, px | Lowest foliage, px | Width | Area | Wood's share of the tree | Narrower than 10 cm | Holes of 8 px or more |
|---|---|---|---|---|---|---|---|
| 0 deg | 253.9 | -17.1 | 2.049 m | 2.545 m2 | 7.0 % | 1.5 % | 89 |
| 90 deg | 256.9 | -17.1 | 2.044 m | 2.715 m2 | 4.5 % | 1.9 % | 19, 15, 8 |
| 180 deg | 256.4 | -13.6 | 2.049 m | 2.562 m2 | 7.0 % | 1.8 % | 233, 8 |
| 270 deg | 252.9 | -14.1 | 2.040 m | 2.591 m2 | 6.5 % | 1.8 % | 21, 14 |
| 0.52 rad | 254.9 | -27.1 | 2.173 m | 2.560 m2 | 3.8 % | 2.1 % | 99, 48, 16 |
| 2.77 rad | 256.9 | -5.6 | 2.107 m | 2.611 m2 | 6.5 % | 1.8 % | 29, 14 |
| 1.10 rad | 256.4 | -22.1 | 1.978 m | 2.628 m2 | 2.2 % | 1.8 % | 14 |
| -0.67 rad | 252.9 | -11.1 | 2.156 m | 2.548 m2 | 6.4 % | 1.5 % | 111, 31 |

## Paint

One 32 by 8 palette image, PP003's. A vertex's place in it is its light: value along the image, warmth across it.
The value comes from rays cast against the tree itself: 28 directions for the open surroundings within
0.5 m, 20 for the open sky all round, 17 for what stands overhead; from the place along the fan (dark at
the trunk, light at the end); and from a rise of 0.20 from the lowest tier to the top. There is no key
direction. Slim ends, the tuft and the leader carry an extra lift. Value percentiles 50 / 75 / 90 / 97 over the
crown's vertices: 0.082 / 0.378 / 0.82 / 0.968.

Measured on the delivered file (0 is the palette's dark end, 1 its light end):

- Upward faces 0.290, downward faces 0.052. 68.8 % of the area is darker than 0.10 and 1.2 %
  lighter than 0.95. Of 52,437 inner edges 0 step by more than 0.30.
- Upward faces by half metre of height, from 0.5 m up: 0.276, 0.246, 0.264, 0.427, 0.530. The rise is not even:
  the lower three bands are level and the top two are lighter (see "Open points" 5).
- Upward faces by sector of 30 degrees round the trunk: 0.28, 0.24, 0.37, 0.25, 0.25, 0.30, 0.33, 0.29, 0.28, 0.29, 0.28, 0.30. The sectors differ by up
  to 0.127 because the boughs differ; the first harmonic, which a painted side would raise, is 0.005.

## Colours against the reference

`colour_compare_pb001.json`, written by `pb001_colour_compare.py` with the method of PP003's script. Needle pixels
in the same share of each crown as the reference window holds of the painted crown; the unscaled pair stands in
one frame under one light.

| | p10 | p25 | p50 | p75 | p90 | Over luminance 120 | Left / middle / right third over 120 |
|---|---|---|---|---|---|---|---|
| Painting | `0F1D15` | `14281C` | `1E3B2C` | `355D3D` | `638B4F` | 11.4 % | 26.5 / 8.7 / 1.4 % |
| PP001, warm | `09140F` | `0C1B14` | `162C1E` | `2C482D` | `446438` | 2.4 % | 5.1 / 1.5 / 0.3 % |
| PB001, warm | `0C1713` | `10201A` | `1B3628` | `30553A` | `476E45` | 4.3 % | 8.4 / 4.3 / 0.0 % |
| PB001, warm, whole crown | `0D1915` | `12251E` | `203E2D` | `395F3E` | `557D4D` | 8.0 % | 21.4 / 5.6 / 0.6 % |
| PP001, neutral | `091613` | `0F1F1A` | `1A3428` | `32553B` | `53794B` | 7.2 % | 13.1 / 4.5 / 3.8 % |
| PB001, neutral | `0C1817` | `122522` | `1F4036` | `37654C` | `6E9768` | 13.3 % | 19.3 / 14.7 / 4.7 % |

Limits: these are Blender frames under stand-in lights. For PP003 the stand-in warm light and Codex's Godot
gameplay camera agreed closely on the whole crown (15.0 % over luminance 120 here, 15.28 % there), but PB001 has
not been measured in Godot. PB001's median equals the painting's within a few units; its highlights are darker:
p90 `557D4D` for the whole crown against the painting's `638B4F`, and 8.0 % over luminance 120 against 11.4 %.
Codex's local albedo trial on PP003 aimed at `#6E8751` and 13.15 %. See "Found and changed" 7 and "Open points" 6.

## Blender checks (not Godot)

- Two builds from an empty scene give the same GLB byte for byte and the same build info.
- `verify_pb001.json`: PASS. `../scripts/verify_prop_no_tangents.py` is the shared verifier with one rule changed:
  it does not demand tangents.
- `check_pb001.json`: PASS, 18 rules: parts, budget, axes, vectors, same, size, trunk, collider, shells, colours, no_side, occlusion, top_down, tuft, slim_ends, no_rings, all_sides, envelope. The rules and their limits are in the
  docstring of `../scripts/check_pb001.py`. The limits of no_side, occlusion (the outer lead and the two soft
  limits), top_down, tuft, slim_ends, no_rings, all_sides (the area) and envelope were set after the build was
  measured, so they guard a later build and are not a standard the look was derived from. Budget, height,
  spread, pivot, axes, no tangents and the palette are Codex's and were given before the tree was built.
- Reported and not ruled: a figure of 1.35 m stood 0.579 m from the axis meets foliage at 72 of 72 places, by up
  to 0.265 m. Lowest foliage by quarter of the plan: 0.601, 0.609, 0.538 and 0.629 m.

Nothing here was run in Godot or on Windows.

## Found and changed while building

Fourteen trial builds before the delivered parameters, and three paint trials after them.

1. Trial 1 (44,204 triangles, over the 40,000 asked). PP003's tier heights with fewer boughs: the crown started at
   1.21 m over a long bare trunk, the paint was too dark and the slim ends hung like straps.
2. Trial 2 (50,516 triangles). The tiers were set to the painted pine's rims, the lowest near 0.6 m. The tiers
   merged into one drape and the count rose.
3. Trials 3 and 4 (40,100, then 35,144 triangles). A slim end became a short fan on the last part of the bough's
   line; the boughs of two fans went from 12 to 10; the grid along a fan went from 0.055 to 0.072 m near the trunk
   and from 0.0255 to 0.029 m at the end; the liners from 14 to 12 sides; the turn-up at the boughs' ends from 22
   to 32 degrees, so that the tiers part; the paint got its gradient from a fan's root to its end.
4. Ribs. On the coarser grid PP003's ribs came out as a pattern like a grater. A rib is now 0.82 of its lobe's
   radius wide (PP003 0.66) and the grooves are 0.70 as deep. A zigzag line still shows where the two fans of a
   spray cross (see "Open points" 3).
5. Paint. Raising the light's weights bleached the fans' ends to pale patches. The light now has a knee at
   0.84 (above it the value rises at 0.20 of the rate), warmth on upward open faces, and an overhead cone of
   17 rays (straight up, six at 20 degrees and ten at 40 degrees) for a softer edge to the shade under a tier.
6. The leader and the tuft stayed dark: the lift was tied to a fan's outer part, and the leader has none. They
   now carry their own lift.
7. Highlights. With the delivered weights the whole crown has 8.0 % of its needle pixels over luminance 120 in
   the warm frame at 96 samples; a trial render at 32 samples gave 8.0 %. Three more trials at 32 samples raised
   the weights of the upward light and the lift, then the sky and the knee, then the warmth: 8.4 %, 8.1 % and
   6.8 %. The weights move the share by under one point. My reading, not measured further: the faces the sun reaches are near the palette's light
   end already (value percentiles 90 and 97 are 0.82 and 0.968), so the share follows the lit area more than
   the paint. I kept the delivered weights.
8. Rings. `check_pb001.py` ran for the first time on trial 14 and found the outline correlation at 0.29 against
   PP001's 0.367, a ratio of 0.79 against the limit of 0.60. The stagger went to 1.8 times PP003's, the random
   offset from 0.07 to 0.10 m, the reach to 0.98: 0.145, a ratio of 0.395. I had not seen the rings in the frames.
9. The check's rule slim_ends first told slim ends from other fans by width and could not: the small fans of
   tier 4 are as narrow. It now takes the fans that do not reach the trunk (nearest point more than 0.15 m from
   the axis; every other fan starts within 0.03 m of it). The tree was not changed for this.
10. The check stopped with an error on a damaged copy with the crown lowered 0.45 m (no foliage at the tuft's
    rim). It now reports FAIL for such a file. The delivered file's report was written again with the edited
    script and is byte for byte the report from before the edit.

## Tests of the checks

`check_pb001.py` was run on 54 damaged copies of the delivered GLB and on two controls. Every damaged copy ends
with exit 1.

Copies made by Blender (import, change, export) fail rule same even when nothing is changed: Blender writes the
trunk's normals again and they differ from PP003's stored ones. That control fails rule same and no other rule,
so for those copies rule same says nothing and the other rules are the finding. Copies made by editing the file
itself change nothing else in it, and their control passes all 18 rules.

The copies rougher and trunk_nudge fail rule same alone, as the control does. Their twins edited in the file
(rougher_file and trunk_nudge_file) fail rule same too, which shows that the rule catches the change itself.

Rule no_rings is about tiers: it fails the copy "ringed", where every bough swells and shrinks with height alike.
It does not fail the copy "star", where one outline is pressed on every height; that copy fails size, slim_ends,
all_sides and envelope.

| Copy | What was changed | Exit | Failing rules |
|---|---|---|---|
| control | nothing changed; imported and exported again by Blender | 1 | [same] |
| off_centre | trunk moved 0.12 m off the pivot | 1 | [same, trunk, collider, all_sides] |
| thin_trunk | trunk drawn in to three quarters of its radius | 1 | [same, collider] |
| fat_trunk | trunk 1.3 times as thick | 1 | [same, collider] |
| floating | trunk lifted 0.10 m | 1 | [axes, same, size, trunk] |
| low_crown | crown lowered 0.45 m | 1 | [axes, same, size, tuft, slim_ends, all_sides, envelope] |
| high_crown | crown raised 0.30 m | 1 | [axes, same, size, tuft, all_sides, envelope] |
| wide_crown | crown 1.15 times as wide in x | 1 | [same, size, tuft, all_sides] |
| narrow_crown | crown at 0.85 of its width | 1 | [same, size, all_sides, envelope] |
| flattened | crown at 0.6 of its depth in y | 1 | [same, size, slim_ends, all_sides, envelope] |
| scaled | whole tree at 0.85 | 1 | [axes, same, size, collider, tuft, slim_ends, all_sides] |
| over_budget | a quarter of the crown's edges subdivided | 1 | [budget, same, shells, tuft] |
| thinned | 45 % of the crown's faces removed | 1 | [budget, same, shells, slim_ends, all_sides] |
| open_shell | 200 faces removed from the crown | 1 | [same, shells] |
| inside_out | crown's faces reversed | 1 | [same, shells, occlusion, top_down, tuft, slim_ends] |
| one_sided | the half of the crown behind the trunk removed | 1 | [budget, same, size, shells, slim_ends, all_sides] |
| holes | eight tubes of 5 cm radius bored through the crown | 1 | [same, shells, slim_ends, all_sides] |
| star | the same five-pointed outline pressed on the crown at every height | 1 | [same, size, slim_ends, all_sides, envelope] |
| ringed | rigid rings: every bough's distance from the axis swells and shrinks with height alike, by 22 % every 0.5 m | 1 | [same, size, slim_ends, no_rings, all_sides] |
| flat_light | every face at the middle of the palette | 1 | [same, occlusion, top_down, tuft, slim_ends] |
| side_key | a lit side painted in: up to 0.10 lighter towards 135 degrees round the trunk | 1 | [same, no_side] |
| facing_key | a key painted in by the direction a face looks in, up to 0.10 | 1 | [same, no_side] |
| hot_specks | 8 % of the faces at the palette's light end | 1 | [same, occlusion] |
| bright | everything half the palette lighter | 1 | [same, occlusion, slim_ends] |
| dark_top | paint above 1.9 m taken down by 0.30 | 1 | [same, top_down, tuft] |
| dark_tuft | paint above 2.62 m taken down by 0.30 | 1 | [same, tuft] |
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
| z_up | exported with Z up | 1 | [axes, same, size, trunk, collider, no_side, occlusion, tuft, slim_ends, no_rings, all_sides, envelope] |
| patch_control | nothing changed; the file's JSON and binary written again by the file editor | 0 | PASS, no rule fails |
| short_normal | one crown normal at half its length, edited in the file | 1 | [vectors] |
| zero_normal | one crown normal of zero length, edited in the file | 1 | [vectors] |
| nan_uv | one texture coordinate not a number, edited in the file | 1 | [vectors] |
| node_scale | the root given a scale of exactly one, edited in the file | 1 | [axes] |
| trunk_nudge_file | one trunk position moved 2 mm, edited in the file | 1 | [same] |
| rougher_file | foliage roughness set to 0.5, edited in the file | 1 | [same] |
| info_fan_count | the untouched GLB with a build info that counts one fan more | 1 | [shells] |
| info_slim_ends | the untouched GLB with a build info that counts one slim end more | 1 | [slim_ends] |

`pb001_manifest.py` was run on an untouched copy of the packet and on 25 damaged copies (a missing frame, a
missing close-up, an unnamed file, two parts with the same bytes, a frame of the wrong size, no notes, no blend, a
missing sheet, a report that is not PASS, reports of another GLB, a check report without the build info, a check
made against another PP003 or PP001, a build info with other triangle counts or of a silhouette trial, a layout
or colour comparison of another GLB, another PP001 or another render run, a frame missing from the layout, a
changed PP001 or PP003 beside the packet). The untouched copy wrote both manifests; every damaged copy ended with
exit 1 and wrote neither.

## Open points

1. Not tested in Godot. Every frame here is a Blender render under stand-in lights.
2. Low boughs. The lowest foliage hangs at 0.54 m (PP001 0.84 m, PP003 1.13 m), as on the painted pine. Over the
   ring a figure would stand on (0.32 to 0.84 m from the axis) it lies at 0.58 to 0.85 m. A figure of 1.35 m
   placed 0.579 m from the axis stands 0.27 m deep in foliage at every one of 72 places. For a framing pine that
   nobody walks under this was not asked to be otherwise; where a figure can reach one, it needs Codex's cutaway
   or a higher lowest tier, which is one row of the builder's tier table.
3. Close up. The fans are PP003's construction on a grid 1.1 to 1.7 times as coarse (GX_IN, GX_OUT, PALM_GRID and
   SPRAY_GRID in the builder). At gameplay size they read as sprays. From about three times the gameplay scale
   they read as broad lobed leaves, facets show along the lobes, small creases show in the notches between
   lobes, and a zigzag line shows where the two fans of a spray cross. Row 5 of the detail sheet (600 px per
   metre) shows the facets on the tuft.
4. Tuft. It is pointed, flared and lighter, and the crown widens steadily below it: the greatest radius by band
   grows from 0.023 m above 2.90 m to 0.356 m at 2.46 m without a waist, so the outline does not set a bell
   apart from the tier under it. The paint sets it apart.
5. Top to bottom. The upward faces' mean light by half metre is 0.28, 0.25, 0.26, 0.43, 0.53: level over the lower
   1.5 m, then a step. My reading, not measured: the small upper tiers shade each other less. A more even rise
   would need a larger height term in the paint.
6. Highlights. Darker than the painting's and than Codex's PP003 trial target under the stand-in warm light
   (8.0 % of the whole crown over luminance 120; painting 11.4 %, the trial target 13.15 %). Without a painted key
   the share depends on the engine's sun and shader, which Codex said it will handle. The palette is unchanged, so
   the response Codex tunes for PP003 applies.
7. Holes. From some yaws the background shows through the crown between tiers: up to 3 holes, the largest
   233 px at 225 px per metre (about 46 cm2).
8. Scale. At test t4 the tree is 2.09 m tall and its lobes shrink with it; at t2 it is 3.15 m and
   the facets of point 3 are 1.24 times as large on screen.
9. Against the painted pine. The painted boughs end in rounded fingers, in an even mid green with soft light
   over whole boughs. PB001 has broad pads over a dark interior, and its light sits on the pads' ends with a
   fairly hard edge, so at gameplay size the ends read as pale patches. That is PP003's construction, which the
   dispatch asks for. PP001's fingers are closer to the painted fingers; the dispatch names its radial brushes
   and rigid rings as what to replace.
10. Budget. 36,022 of 40,000 triangles: 3,978 to spare.
11. `pine_pb001.blend` is not byte-reproducible between saves. The GLB is.

## Provenance and licence

Built by the Claude production session with the Blender 3.5.1 script `../scripts/build_pine_pb001.py`, seed 1.
Geometry, bark image and palette are computed by that script. No third-party mesh, texture, scan, generator
output or purchased asset is in the file. No paid service was used and nothing was uploaded anywhere. The
approved reference was looked at and measured; no pixel of it is in the asset. Crops of it appear inside the
two sheets for comparison; the sheet script reads it from Codex's branch at run time. Original work made for
this project; it carries the repository's terms and no third-party licence.

## Rebuild

From the repo root, with `B` the Blender 3.5.1 binary, `X=art_source/handoff/claude_production/ENV-005/scripts`
and `P=art_source/handoff/claude_production/ENV-005/pine_pb001`:

    $B -t 1 -b --factory-startup --python-exit-code 1 -P $X/build_pine_pb001.py -- <out> 1
    $B -t 1 -b <out>/pine_pb001.blend --python-exit-code 1 -P $X/export_glb_no_tangents.py -- <out>/pine_pb001.glb
    $B -b --factory-startup --python-exit-code 1 -P $X/verify_prop_no_tangents.py -- <out>/pine_pb001.glb $P/manifest_pb001.json <out>/verify.json
    $B -b --factory-startup --python-exit-code 1 -P $X/check_pb001.py -- <out>/pine_pb001.glb <out>/check.json <out>/pine_pb001_build_info.json $P/../pine_pp003/pine_pp003.glb $P/../pine_pp001/pine_pp001.glb
    $B -b --factory-startup --python-exit-code 1 -P $X/render_pine_pb001.py -- <out>/pine_pb001.glb $P/../pine_pp001/pine_pp001.glb <frames> 96
    python3 $X/pb001_colour_compare.py <packet dir> <frames>
    python3 $X/pb001_sheet.py <packet dir> <frames>
    python3 $X/pb001_manifest.py <packet dir>

The build takes about 12 s on one thread. The render script makes 30 frames at 96 samples; 15 of them are stored
in `renders/` and all that the sheets use are inside the sheets.

## Proposed next action

Codex's native review of PB001 at the four framing positions in Godot: the read at gameplay size beside the
primary pine, the brightness under the engine's sun, and the fit of the low boughs. I start nothing else until
that review.
