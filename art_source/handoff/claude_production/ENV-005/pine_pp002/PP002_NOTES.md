# ENV-005 PP002 primary camp pine (REVIEW), Claude production session, 12 Dec 2026

Dispatched by Codex at `528a80e` (taken at 19:06 UTC on 12 December): one new candidate for the primary camp pine,
compared with PP001. Everything is inside this folder, plus six new scripts under `../scripts/`. No runtime file,
placement, collider, schedule or gameplay file is touched. PP001, PA001 and every other asset are unchanged. Not
tested in Godot, not accepted, not parity: the user judges parity. Work stops here until Codex's native review. No
PP003 and no other asset is started.

## What Codex asked and what PP002 does

| Asked at `528a80e` | PP002 | Where to see it |
|---|---|---|
| A small number of overlapping, irregularly staggered, drooping branch fans | 35 fans in six loose tiers of 8, 7, 6, 5, 5 and 4. Each fan is one closed shell that leaves the trunk and droops. In a tier every other fan ends up to 0.10 m higher and 8 % short of the tier's reach, the others 3 % past it; the directions are jittered by up to a fifth of the spacing, and each tier starts at another direction | `pp002_sheet_compare.png`; `pine_pp002_build_info.json`, `fans` |
| Make the broad boughs readable first, then group a few soft tips per fan | A fan is a palm 0.23 to 0.69 m wide with 5 to 10 round lobes along its end, each lobe 0.03 to 0.07 m in radius, and a soft rib along the palm and along every lobe | `pp002_sheet_detail.png` rows 1 and 2 |
| PP001's fringe looks like many straight, luminous fingers with black gaps | In the native projection 1.1 % of PP002's shape is narrower than 10 cm, against 5.0 % of PP001's; narrower than 8 cm: 0.7 % against 3.5 %. Under five of the six tiers a dark cone closes the gaps between fans, so a gap shows deep green. No hole of 3.6 cm or more (8 px at 225 px per metre) shows through the crown | rule fringe; the black shapes in `pp002_sheet_compare.png` |
| It narrows too fast up top | Width along x in bands of 0.3 m: at 2.4 m PP002 is 0.97 m wide (PP001 0.79 m), at 2.1 m 1.27 m (0.91 m), at 1.8 m 1.50 m (1.24 m). Only the top band at 2.7 m is narrower, 0.51 m against 0.62 m, where the leader ends the tree | table under "What it is" |
| Its root prongs run out along the lawn | The foot is one bell with five low ridges. At the ground it reaches 0.272 to 0.295 m from the axis, greatest over least 1.09. PP001's five roots: 0.161 to 0.274 m, 1.71 | rule foot; `pp002_sheet_clearance.png` row 3 |
| Deep petrol interiors, cool green middles, selective golden sage light at the top left | One 32 by 8 palette from `0B2627` to `BCD698`: value along it, from a cool row to a warm row across it. In the warm native frame the needles' median is `1E3F2C` (painting `1E3B2C`); 34.8 % of the needle pixels in the left third of the crown are over luminance 120, 13.7 % in the middle, 0.0 % on the right (painting 26.5, 8.7 and 1.4 %) | "Colours against the reference" below |
| Let one or two lower branches break the cone and lift back up at their tips | Three: two in the lowest tier and one in the second. Each reaches 5 % further than its tier and its end lifts by 40, 40 and 34 degrees | `pine_pp002_build_info.json`, `breakers` |
| Avoid evenly spaced tier shelves | Tiers hold 8, 7, 6, 5, 5, 4 fans and start at 246, 276, 258, 288, 250 and 296 degrees. Tip heights inside the lowest tier run from 1.14 to 1.33 m, inside the second from 1.46 to 1.68 m. In the level view six layers can still be counted (see "Trade-offs", point 8) | `pp002_sheet_compare.png` row 5 |
| Look at silhouette at actual gameplay size before adding detail | The first four trials were built without light and judged as shapes at 112.5 px per metre, and two more after the lobes changed. The delivered shapes are on the comparison sheet as black on white | `renders/mask_native.png` |
| Keep the PP001 ground pivot, orientation and roughly 2.95 m height, around 1.9 to 2.15 m full spread | Top 2.95 m. Crown 2.05 by 2.13 m. Pivot on the ground on the trunk's axis, identity root, front towards Godot +Z | rule size; rule trunk |
| Collider radius .32 m: bring the trunk closer to that contact at knee level | The trunk's mean radius is 0.194, 0.186 and 0.178 m at 0.35, 0.45 and 0.55 m. The gap to the collider there is 0.126, 0.134 and 0.142 m; PP001's is 0.173, 0.177 and 0.180 m. No wood lies further than 0.315 m from the axis | rule collider |
| Keep roots grounded and taper them smoothly into soil | Round the axis in 24 sectors the wood's reach never grows on the way up from the ground to 0.45 m: mean reach 0.283, 0.259, 0.232, 0.212, 0.196, 0.186 m at 0.00, 0.05, 0.12, 0.22, 0.34, 0.45 m. The wood ends 0.048 m under the ground | rule foot |
| No head-level wood outside the cylinder near Simm | From 0.80 to 1.45 m no wood lies further than 0.165 m from the axis | rule clearance |
| Check the lowest branches and report clearance near a 1.35 m figure at .579 m | Lowest foliage 1.07 m (PP001 0.84 m). The figure, stood at 72 places round the tree, is reached by foliage at 10 places, by at most 0.042 m; 62 places are clear. PP001: all 72 places, up to 0.262 m | "Clearance" below; `pp002_sheet_clearance.png` |
| Keep wood and foliage separable for canopy fading | Two meshes, `ENV005_Pine_PP002_Trunk` and `ENV005_Pine_PP002_Crown`, one material each | rule parts |
| Check proper sRGB conversion | Both images hold the documented colours as sRGB bytes; every palette texel in the GLB equals the builder's record | rule colours |
| Avoid etched dark seams and tiny hot tips | Of 106,575 edges inside the crown's pieces none steps by more than 0.30 of the palette's width, and 3.1 % of the area is lighter than 0.85. At 300 px per metre single light pixels still show on some rims (see "Trade-offs", point 6) | rule light |
| Stay around or below the old 85k triangles | 72,114 triangles, 84.8 % of PP001's 85,064 | rule budget |
| No changes to PP001, PA001, other art, rigs, gameplay, placements or schedules | Nothing outside this folder, `../scripts/` and the two coordination files is written | `git show --stat` |
| Both cameras, E054 light, matched neutral and warm comparisons, clay, projection and clearance evidence, source, hashes, manifest, notes, provenance | All in this folder. The warm frames use a Blender stand-in for the E054 light, not Godot's | `pp002_manifest.json` |

## What it is

A pine 2.95 m tall whose crown is 2.05 by 2.13 m across and starts 1.07 m above the ground. 35 branch fans
stand in six loose tiers round one trunk; three low fans reach past the cone and lift at their ends. A fan is a
flat outline of a palm and its lobes, raised into a soft cushion with ribs and bent along a drooping spine, so
its top and its underside are one closed shell. Under each of the five lower tiers lies a dark cone, and a dark
sleeve covers the trunk inside the crown and ends in a short leader: 41 closed pieces in all. The trunk is one
lathe that widens into the ground as a bell.

| | PP001 | PP002 |
|---|---|---|
| Triangles | 85,064 | 72,114 (crown 71,050, trunk 1,064) |
| Height | 2.95 m | 2.95 m |
| Crown across, x by y | 1.66 by 1.89 m | 2.05 by 2.13 m |
| Lowest foliage | 0.84 m | 1.07 m |
| Trunk's mean radius at 0.45 m | 0.143 m | 0.186 m |
| Foot's reach at the ground, least to greatest | 0.161 to 0.274 m | 0.272 to 0.295 m |
| Shape narrower than 10 cm, native projection | 5.0 % | 1.1 % |
| Crest on screen, native projection, px above the pivot | 254.4 | 253.9 |
| Crown as geometry | one open mesh, 52 open edges | 41 closed pieces, 0 open edges |

Crown width along x in bands of 0.3 m, measured on the GLBs' vertices:

| Band centred at | 2.7 m | 2.4 m | 2.1 m | 1.8 m | 1.5 m | 1.2 m | 0.9 m |
|---|---|---|---|---|---|---|---|
| PP001 | 0.62 m | 0.79 m | 0.91 m | 1.24 m | 1.52 m | 1.61 m | 1.63 m |
| PP002 | 0.51 m | 0.97 m | 1.27 m | 1.50 m | 1.81 m | 2.05 m | no foliage |

The painted pine, taken as 2.95 m tall, has tiers that end at about 2.45, 1.96, 1.47, 0.98 and 0.49 m with full
widths of about 0.72, 1.22, 1.76, 2.15 and 1.86 m. Those are measured on a painting seen from a lower camera, so
they are rough. PP002 is wider than that near the top (0.97 m at 2.4 m against about 0.72 m at 2.45 m) and close
to it lower down (1.81 m at 1.5 m against about 1.76 m at 1.47 m; 2.05 m at 1.2 m against about 2.15 m at 0.98 m).
Then it stops: its lowest tier ends at about 1.2 m, the painting's at about 0.5 m. The reason is the clearance
Codex asked for (see "Trade-offs", point 1).

## Units, pivot and axes

Metres. glTF +Y up. Identity root `ENV005_Pine_PP002` with two meshes, `ENV005_Pine_PP002_Trunk` (material
`pine_pp002_bark`) and `ENV005_Pine_PP002_Crown` (material `pine_pp002_foliage`). The pivot lies on the ground on
the trunk's axis, as PP001's does: at 20 heights from 0.05 to 1.00 m the trunk's cut is one closed loop whose
middle lies within 0.03 m of the axis (rule trunk). Front is Godot +Z. Bounds in Blender Z-up metres:
[-1.0046, -1.0072, -0.048] to [1.0488, 1.1262, 2.95]. The authored light belongs to this orientation. No camera, light, collider, rig, animation or
script is in the file. There is no rig, so no rig-preservation check applies.

## Clearance

Codex gave the figure's height (1.35 m) and its distance from the pivot (0.579 m). The stand-in is a head 0.27 m
in radius on a body 0.259 m in radius. The body's radius is assumed: 0.579 m less the 0.32 m collider, so the
figure stands in contact with the collider. `check_pp002.py` stands it at 72 places round the tree and tests the
foliage's vertices and triangle middles against it.

| | PP001 | PP002 |
|---|---|---|
| Lowest foliage | 0.84 m | 1.07 m |
| Deepest reach of foliage into the figure | 0.262 m | 0.042 m |
| Places of 72 where foliage reaches the figure at all | 72 | 10 |
| Places with more than 0.04 m | 72 | 1 |
| Lowest foliage over the ring a figure stands on (0.32 to 0.84 m from the axis), least / median / greatest | 0.84 / 0.89 / 1.04 m | 1.27 / 1.32 / 1.37 m |
| Greatest wood radius from 0.80 to 1.45 m | 0.150 m | 0.165 m |

Lowest foliage by quarter of the plan: front left 1.16 m, front right 1.23 m, back left 1.07 m, back right
1.13 m. The 10 places where foliage reaches the figure form two groups, of 4 and of 6 neighbouring places; the
deepest reach is 0.042 m into the head, which is a sphere with its top at 1.35 m. Over the ring the lowest foliage
is at 1.27 m or higher. At the other 62 places nothing touches the figure.

## Colours against the reference

`../scripts/pp002_colour_compare.py` classes needle and bark pixels and sorts them by luminance. The painting's
window is the middle of the mid-right pine. PP001 and PP002 are measured in the same share of their crowns, in
frames that hold both trees under one camera and one light. Warm is the E054 stand-in light, neutral a white sun
and white ambient. The last column gives the share over luminance 120 in the left, middle and right third of the
window: the painting's light comes from the upper left.

| Needles | p10 | p25 | p50 | p75 | p90 | p97 | over luminance 120 | left / middle / right |
|---|---|---|---|---|---|---|---|---|
| Painting, mid-right pine | `0F1D15` | `14281C` | `1E3B2C` | `355D3D` | `638B4F` | `8DB669` | 11.4 % | 26.5 / 8.7 / 1.4 % |
| PP001, warm | `09140F` | `0C1B14` | `162C1E` | `2C482D` | `446438` | `608245` | 2.3 % | 5.1 / 1.5 / 0.3 % |
| PP002, warm | `0F1E18` | `132820` | `1E3F2C` | `426A41` | `729757` | `8BAE65` | 16.2 % | 34.8 / 13.7 / 0.0 % |
| PP001, neutral | `091613` | `0F1F1A` | `1A3428` | `32553B` | `53794B` | `759F5E` | 7.3 % | 13.1 / 4.5 / 3.8 % |
| PP002, neutral | `10201E` | `152E29` | `244C3B` | `54845A` | `86B37B` | `A7D092` | 24.7 % | 47.9 / 21.2 / 0.2 % |

| Bark | p5 | p50 | p95 |
|---|---|---|---|
| Painting | `2A1C09` | `342412` | `553819` |
| PP001, warm | `311C10` | `432614` | `754A2E` |
| PP002, warm | `321E10` | `3F2513` | `613D22` |

In the warm frame PP002's needles are within 4 of 255 per channel of the painting's at p10, p25 and p50, and
within 8 at p97. Between them PP002 is lighter: p75 `426A41` against `355D3D` (up to 13 of 255), p90 `729757` against `638B4F`
(up to 15), and 16.2 % of its needle pixels are over luminance 120 against the painting's 11.4 %. The light is on
the painting's side, but it covers more of the left and the middle than the painting's does (34.8 and 13.7 %
against 26.5 and 8.7 %), and none reaches the right third, where the painting has 1.4 %. PP001 in the same frame
is darker than the painting at every percentile and has 2.3 % over luminance 120. PP002's bark is lighter than
the painting's by up to 11 of 255 per channel at the median (`3F2513` against `342412`) and up to 12 at p95 (`613D22` against
`553819`); PP001's bark is `432614` and `754A2E`.

These numbers compare a painting with Blender renders under a stand-in light. One calibration point exists for
that light, on an oak (OP002 in Godot against OP002 in the warm frame). No pine has been calibrated, so the
comparison says how the authored colours sit against the painting and against PP001 under those lights, no more.

## Authored light

Every crown vertex carries its light as a place in the palette image: value along it, warmth across it. The
builder casts rays from each vertex against the tree itself and takes four measures: how open the surroundings are
(28 rays within 0.50 m), how much sky is seen (20 rays within 62 degrees of up), how much of a key light from the
upper left front arrives (7 rays in a cone of 9 degrees), and how much of the zenith is seen (7 rays). The last
one darkens the band under each tier. Lobe ends get a small share more, and the result is smoothed over the mesh.
Liners and sleeve are kept dark. Measured on the GLB by rule light: upward faces on the key side are 0.153 lighter
than on the far side, upward faces 0.217 lighter than downward ones, and 70.7 % of the area is darker than 0.10 of the
palette's width.

The light is fixed to the tree. `pp002_sheet_detail.png` rows 3 and 4 show PP002 turned by 0, 90, 180 and 270
degrees: turned, its light side faces away from the scene's sun. PP002 is one tree for one placement at the
delivered orientation. A pine that must be turned needs a light without a side.

## Colour encoding

Both images are written as sRGB values (`make_image` in the builder) and read back from the GLB by rule colours:
palette darkest `0B2627` (documented `0B2627`), lightest `BCD698` (documented `BCD698`), bark mean `50341F` (documented mean `50341F`; the
base colour is `5F3D24`, and grooves and the darkening up the trunk bring the mean down). Every palette texel equals
the builder's record (worst difference 0 of 255). A copy whose palette was re-encoded as linear values fails the
rule, with and without the build info (see "Tests of the checks").

## Blender checks (not Godot)

- `verify_pp002.json` (PASS): `../../ENV-004/scripts/verify_prop.py` on the re-imported GLB. 72,114 triangles, the root
  and two parts with their materials, two embedded images, metallic 0, lowest point -0.048 m.
- `check_pp002.json` (PASS, 12 rules): `../scripts/check_pp002.py` on the re-imported GLB.
  - parts: one root, two meshes with one material each, identity transforms, nothing else in the file.
  - budget: 72,114 triangles, inside 55,000 to 85,000.
  - size: top 2.950 m, crown 2.053 by 2.133 m, wood down to -0.048 m.
  - trunk: one piece; one closed loop on the axis at 20 heights from 0.05 to 1.00 m.
  - collider: greatest wood radius 0.315 m; mean radius 0.194, 0.186 and 0.178 m at 0.35, 0.45 and 0.55 m.
  - foot: every one of 24 sectors falls or holds from the ground to 0.45 m; least reach at the ground 1.55 times
    the trunk's radius at 0.60 m; greatest over least 1.09.
  - clearance: as in the table above.
  - shells: 41 closed pieces, 106,575 edges, each shared by exactly two triangles, every piece facing outwards.
  - colours, light: as above.
  - envelope: crest 253.9 px, lowest foliage 28.4 px above the pivot, crown 2.053 m wide in the native projection,
    12.2 % of the tree's pixels are wood.
  - fringe: 1.1 % of the shape narrower than 10 cm (limit 2.5 %), 0 holes of 8 px or more at 225 px per metre.
- `measures_pp001.json`: the same script with `CHECK_STEM=PP001` on PP001's GLB. Its rules are not expected to
  pass; its numbers are the PP001 columns of these notes.
- Reproducible: two builds from the script give the same GLB byte for byte, sha256
  `97d0fddc48012760626714444bd5cee831955a96eb0b7c94c98169484faf8f61`,
  2,995,264 bytes.
- 21 frames at 96 samples (`../scripts/render_pine_pp002.py`); eight are stored in `renders/`, the others are
  inside the three sheets.

The limits of collider (the radius band), foot, clearance (the figure), shells (the count), colours (the bark's
mean), light, envelope and fringe were set after a build was measured. They guard a later build against losing
what this one shows. Budget, height, spread, the 0.32 m collider and the figure's height and distance are Codex's.

## Found and changed while building

Sixteen trial builds came before the delivered one. Six of them were built without light, as shapes only.

1. First shape. Tips were long fingers, the trunk (0.215 m at the knee) read as a mushroom stem under a dome, and
   the build had 92,584 triangles. Tiers were then set by tip height and reach, fans became wedges, liners and a
   sleeve went in behind them, the trunk went down to 0.186 m at the knee and the grid was made coarser.
2. Skirts. Tiers then read as closed bell skirts with a fringe of fingers. Fans were made narrower, every other
   fan of a tier was set higher and shorter, the sideways sag was raised and the wrap round the trunk reduced.
3. Tongues. Fans hung as long steep tongues. The droop was flattened and the ends given a lift, so tiers step
   outwards.
4. Hands. Tips only at the far edge read as hands. A fan now carries round lobes all along a round end, as the
   painted boughs do; the lobes were then made longer and fewer.
5. Leader and liners rendered inside out. The lathe now turns its triangles round when its volume is negative, and
   the builder stops if any piece has a negative volume.
6. Paint. The first paint was one even grass green. The zenith measure was added (dark under each tier), the key
   light's direction was raised, the warm row's middle stops were cooled, and the bark's base went from `7A4A2C`
   to `5F3D24` after the painted trunk was measured (median `342412`).
7. Beaded rims at 300 px per metre. Vertices nearer the outline than a third of a grid step are now moved onto it.
8. Spread. The crown measured 2.161 m along y, over Codex's 2.15 m. The lifted fans' reach went down to 1.05 times
   their tier's; the crown is now 2.133 m along y.
9. Clearance. The figure's head stood up to 0.168 m inside the lowest fans, at all 72 places. The lowest tier was
   raised and reshaped (it leaves the trunk 4 degrees upwards, holds that for about a third of its length and
   then droops), and the tiers above moved up with it. Now 0.042 m at 10 places.
10. Open shells. The first run of rule shells found 724 edges not shared by exactly two triangles. Three causes:
    rim vertices in the notch between two lobes were joined top to underside though sheet lay on both sides (they
    now stay apart as a thin web); 688 triangles of no area at the fans' roots, because the spine was held
    constant before the root (it now runs on); and a hole in the sheet one grid step from a notch, which pinched
    top and underside along one edge. A first fix for the last one, leaving a grid cell out, opened 4 edges. Now
    one end of such an edge is opened by about a centimetre and a low wall closes it. Seeds 0, 1, 2 and 3 were
    built to see that this holds beyond the one tree: 0 such edges in each.
11. Two limits of the check were changed after the build failed them. The bark's mean was compared with the base
    colour within 12 of 255 and measured 15 from it, because grooves and the darkening up the trunk lower the mean;
    it is now compared with the documented mean within 6. The upward faces had to be 0.25 lighter than the
    downward ones and measured 0.217; the limit is now 0.15. Both are named among the limits set after measuring.
12. The verifier's ground rule. The wood first ended 0.050 m under the ground and the verifier read the stored
    value as just under its limit of 0.05 m. It now ends at 0.048 m.
13. The ruler. In the first full set of frames the 2 m ruler lay outside the native and composition frames. It now
    lies 0.75 m in front of the pivots; the six frames were rendered again.
14. The check stopped with an error on a damaged copy whose trunk floats, and wrote no report. It now fails rules
    size, trunk and foot on that copy.
15. A steeper value curve was tried to bring the upper quartile down to the painting's: exponents of 1.25 and 1.5
    lowered the share over luminance 120 from 16.2 to 15.0 and 14.1 % and pushed the median under the painting's.
    The delivered build has none.
16. Rim normals. Light dots on rims in the close frames were first put down to the shading normals (815 of 213,150
    corners stand more than 90 degrees off their face), and a build with the bisector of top and underside at every
    rim vertex was tried. It had 1,008 such corners and the dots stayed, so that build and a rule written for it
    were dropped. A rebuild then gave the delivered GLB byte for byte. The dots are described under
    "Trade-offs", point 6.

## Tests of the checks

Both checks were also run on damaged copies, to see each rule fail on the fault it is named for. The scripts
that make the damaged copies are scratch files and are not in the packet.

**`check_pp002.py`.** Run on a re-exported untouched copy of the delivered GLB and on 31 damaged copies. The
untouched copy passed all twelve rules, with and without the build info, and gave the delivered numbers exactly.
Every damaged copy ended with exit code 1:

| Damage to the copy | Rules that failed |
|---|---|
| All wood moved 0.12 m sideways (wood reaches 0.429 m from the axis) | trunk, collider, foot, clearance |
| Trunk drawn in to three quarters of its radius (0.140 m at 0.45 m) | collider |
| Trunk 30 % wider (0.409 m from the axis at the foot, 0.215 m at head height) | collider, clearance |
| One sector of the foot pushed out by a quarter: a prong (0.39 m from the axis, greatest over least reach 1.35) | collider, foot |
| One sector of the foot drawn in by a fifth (greatest over least reach 1.33) | foot |
| The foot drawn in to a plain column of 0.19 m (least reach at the ground 1.08 times the radius at 0.60 m) | foot |
| All wood lifted by 0.10 m (lowest wood at +0.052 m) | size, trunk, foot |
| A bulge of wood at head height on one side (0.304 m from the axis between 0.80 and 1.45 m) | clearance |
| Crown lowered by 0.45 m (lowest foliage 0.62 m, 0.267 m into the figure) | size, clearance, envelope |
| The outer part of the lowest fans hung 0.25 m lower (lowest foliage 0.82 m, 0.262 m into the figure at 72 of 72 places) | clearance |
| Crown 15 % wider along x (2.36 m) | size, envelope |
| Crown 15 % narrower (1.75 by 1.81 m) | size, envelope |
| Whole tree scaled to 0.85 (top 2.51 m) | size, collider, clearance, envelope |
| A quarter of the crown's edges subdivided (125,363 triangles; 14,799 edges no longer shared by exactly two triangles) | budget, shells |
| 45 % of the crown's faces removed (39,991 triangles, 227 holes) | budget, shells, fringe |
| 200 faces removed from the crown (598 open edges) | shells |
| Crown turned inside out (41 pieces face inwards) | shells, light |
| Beyond 0.5 m from the axis only strips 2.5 degrees wide every 7 degrees kept: a fringe of fingers (11.9 % of the shape narrower than 10 cm, 79 holes) | budget, shells, fringe |
| Eight tubes of 5 cm radius bored through the crown along the native view (13 holes of 8 px or more; limit 6) | shells, fringe |
| Every face given the middle of the palette (key side less far side 0.000) | light |
| Crown turned by half a turn, so the light side faces away (key side less far side -0.153) | light |
| 3 % of the faces given the palette's light end: specks (9.6 % of the edges step by more than 0.30) | light |
| Everything half the palette lighter (16.1 % of the area lighter than 0.85) | light |
| Palette re-encoded as linear values in an sRGB image (darkest `010504`, lightest `80AB50`) | colours, with and without the build info |
| Bark image re-encoded the same way (mean `150903`) | colours, with and without the build info |
| Bark material renamed | parts |
| Crown part renamed | parts |
| Root node turned by 0.5 radians | parts |
| Wood and foliage joined into one mesh | parts |
| A camera added under the root | parts |
| A light added under the root | parts |

The damages are coarse. They show that each rule can fail and that it fails on the fault it is named for. They do
not show that a rule catches a small fault. Rule fringe was set so that PP001 itself fails it: PP001 loses
5.0 % of its shape to a 10 cm opening, the limit is 2.5 %, PP002 loses 1.1 %. The first run of these tests
found a fault in the check itself: with the wood lifted off the ground the script stopped with an error at an
empty cut and wrote no report. It now reports a reach of zero there and fails rules size, trunk and foot.

**`pp002_manifest.py`.** Run on an untouched copy of this folder (with PP001's GLB beside it) and on 20 damaged
copies. The untouched copy gave exit code 0 and wrote both manifests. Each damaged copy gave exit code 1, named
its fault and wrote neither manifest:

- a frame missing
- a file in `renders/` that the manifest does not name
- two frames holding the same bytes
- a frame at half size
- the notes missing
- `check_pp002.json` set to FAIL
- `verify_pp002.json` naming another sha256
- one byte appended to the GLB
- `check_pp002.json` made without the build info
- `measures_pp001.json` naming another sha256
- `measures_pp001.json` naming another file
- the build info with ten more crown triangles
- the build info marked as a silhouette trial
- the frame layout naming another PP002 file
- the frame layout naming another PP001 file
- the colour comparison naming another PP002 file
- the colour comparison from another render run than the frame layout
- a stored frame that the frame layout does not hold
- a sheet missing
- one byte appended to the PP001 file beside the packet

## Trade-offs and open points

1. Lowest tier and clearance. The painted pine's lowest boughs end about 0.5 m above the ground. Codex asked for
   clearance near a 1.35 m figure at 0.579 m, and a bough that low stands in that figure. PP002's lowest foliage is
   at 1.07 m, so in the level view the tree is a crown on about a metre of bare trunk. From the native camera the
   wood is 12.2 % of the tree's pixels (PP001: 7.3 %). Which of the two matters more is Codex's and the user's call.
2. Trunk width. Codex asked for the trunk nearer the collider at knee height: 0.186 m in radius at 0.45 m. The
   painted trunk is about 0.15 m there and PP001's is 0.143 m. The wider trunk is visible in every frame.
3. Projection. The painting looks at its pine from a lower camera than the game's 39.8 degrees. From 39.8 degrees
   PP002 reads squatter than the painting: its crest is as high on screen as PP001's (253.9 against 254.4 px) and its
   crown is 0.40 m wider.
4. Orientation. The authored light has a side. Turned by 90 degrees or more the tree is lit from the wrong side.
5. Upper quartile. In the warm frame 16.2 % of PP002's needle pixels are over luminance 120, the painting's 11.4 %.
   The painting's light sits on tips and ridges; PP002's covers whole fans on the left. If the native frame reads
   too light on the left, the key light's weight (`key`, 0.50, in the builder's `LOOK`) is the one number to lower.
6. Light pixels at 300 px per metre. In the close frames single pixels on some rims are much lighter than what
   surrounds them. Some are grey and absent from the clay frame at the same pixel: render noise. The others sit
   where one rim vertex carries the top's light onto the first row of underside triangles, and at a few vertices
   at the palette's light end. A detector for such pixels, run in the session at 112.5 px per metre, counted 27
   inside PP002's crown and 28 inside PP001's in the neutral native frame, 21 and 27 in the warm one and 19 and 45
   in clay; those counts are not stored in a report. At gameplay size PP002 shows no more of them than PP001. They
   may still show in a close shot or as sparkle in motion; Godot will tell.
7. Ribs at 300 px per metre. The ribs along the lobes are sampled on a grid with a step of up to 4.2 cm and show
   as rows of beads in the close frames (`pp002_sheet_detail.png`, rows 1 and 2).
8. Tiers. From the native camera the fans overlap and stagger. In the level view six layers can still be counted.
9. The leader is a smooth cone about 0.3 m tall. The painting's top is a tuft of short lobes round a small tip.
10. Size of the fans. Codex asked for a small number of broad fans. The painted pine shows about eight layers of
    smaller boughs with finger-wide lobes; PP002 has six tiers of fans up to 0.69 m wide with lobes 0.03 to 0.07 m
    in radius. At 300 px per metre a single fan reads as one large lobed leaf. Whether that holds at gameplay size
    is for the native review.
11. A small dark gap shows between two fans of the top tier, left of the leader, in the close frames.
12. Stand-ins. The figure's body radius and the warm light are assumptions, named in the render script.
13. Not tested in Godot. No canopy fade, no collision, no native frame. Nothing here is a parity claim.

## Provenance and licence

Built by the Claude production session with Blender 3.5.1 and `../scripts/build_pine_pp002.py` (seed 1). Geometry,
bark image and palette are computed by that script. No third-party mesh, texture, scan, generator output or
purchased asset is in the file. No paid service, no upload and no credits were used. The approved reference was
looked at and measured, and crops of it appear in the sheets for comparison; no pixel of it is in the asset, and
the reference file is not stored on this branch. Original work made for this project; it carries the repository's
terms and no third-party licence.

## Rebuild

From the repo root, with Blender 3.5.1 as `blender`:

```bash
blender -t 1 -b --factory-startup --python-exit-code 1 -P art_source/handoff/claude_production/ENV-005/scripts/build_pine_pp002.py -- out 1
```

```bash
blender -t 1 -b out/pine_pp002.blend --python-exit-code 1 -P art_source/handoff/claude_production/ENV-004/scripts/export_glb.py -- out/pine_pp002.glb
```

```bash
blender -b --factory-startup --python-exit-code 1 -P art_source/handoff/claude_production/ENV-005/scripts/check_pp002.py -- out/pine_pp002.glb out/check_pp002.json out/pine_pp002_build_info.json
```

The GLB that comes out has the sha256 given above. Frames, colour comparison, sheets and manifests follow with
`render_pine_pp002.py`, `pp002_colour_compare.py`, `pp002_sheet.py` and `pp002_manifest.py`; each script's first
lines give its arguments.

## Proposed next action

Codex's native review: PP002 in the camp at PP001's transform under E054, from the playable camera, with the
canopy fade and the 0.32 m collider. Four things to look at first: whether the bare trunk under the crown is
acceptable from the playable camera (point 1), whether the left side reads too light (point 5), whether any rim
sparkles in motion (point 6), and whether the fans read as boughs or as large leaves at gameplay size (point 10).
Each has one bounded revision behind it: a lower, shorter first tier that stays clear of the figure's ring; `key`
lowered; rim vertices given the underside's value on their underside triangles; more and smaller fans per tier
inside the same budget.
PP001 stays in the camp until Codex decides.
