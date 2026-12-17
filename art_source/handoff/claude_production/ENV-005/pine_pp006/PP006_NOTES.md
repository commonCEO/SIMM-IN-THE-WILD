# ENV-005 PP006 camp pine (REVIEW), Claude production session, 17 Dec 2026

Dispatched by Codex at `e5d5585` (taken at 19:06 UTC on 17 December) after its Godot review of PP005: one revision
of the camp pine's lower branches only, compared with PP005 under identical conditions. Everything is inside this
folder, plus six new scripts under `../scripts/`. No runtime file, placement, collider, schedule, save, rig or
gameplay file is touched. PP003, PP004, PP005, PA, PB and every other asset are unchanged. Not tested in Godot, not
accepted, not parity: the family judges parity. Work stops here until Codex's native review. No other asset is
started. Codex's later commit `e8c067d` adds `coordination/AFTER_ART.md`, a plan for after the art review; it keeps
PP006 as the only active brief and asks for nothing new here.

The tolerances were declared in `coordination/claude_production.md` (PP006 ticket) at about 19:10 UTC, before the
first PP006 build, with every PP005 threshold kept. The delivered build passes all 23 rules of
`../scripts/check_pp006.py`, including rule exposure, which PP005 missed in the side and reverse views. It misses
one declared threshold, the warm native frame's share over luminance 120 (11.5 % against at least 12.9 %; PP005
12.3 % in the same run), a Blender proxy that Codex reports apart from its Godot measure. The threshold stays as declared and the miss is listed in
`pine_pp006_material_manifest.json` under "misses".

## What Codex asked and what PP006 does

| Asked at `e5d5585` | PP006 | Where to see it |
|---|---|---|
| Start from PP005; versioned new scripts; no PA or PB changes | The builder is PP005's with the changes listed in its docstring, the same seed. Every random number is drawn as PP005 drew it and the new parts draw from generators of their own, so every bough leaves the trunk where it left it in PP005, with PP005's pitch and reach, and every fan not named below is PP005's fan | `../scripts/build_pine_pp006.py` |
| Use projected masks to find the fans behind the two trunk gaps | Each fan was rendered in its own flat colour in the side and reverse views, and the fan whose edge borders each of Codex's windows was read from those renders. The +X windows lie under tier 1 bough 3 (azimuth 18.2 degrees) and tier 2 bough 2 (16.5 degrees); the reverse window under tier 1 bough 5 (102.7 degrees) | `swing` in the build info |
| Close the +X gap by shifting the edge of an existing first tier fan into the ray bundle, outside the clearance ring | Tier 1 bough 3 turns its outer part 9 degrees towards azimuth 0 from 0.84 m (whole by 0.90 m), outside the 0.838 m ring. Tier 2 bough 2 turns 10 degrees from 0.62 m (whole by 0.80 m); it lies above 1.47 m everywhere over the ring, above both figures' heads. Newly visible trunk px in Codex's side windows: 259 (PP005 590). Side view trunk: 5.01 % under PP003's (PP005 2.56 % over), newly visible 1.59 % of PP003's (PP005 3.82 %) | rule exposure; `newly_visible_trunk_px_in_codex_windows` in `check_pp006.json` |
| Close the smaller reverse gap | Tier 1 bough 5 turns its outer part 7 degrees from 0.84 m (whole by 0.92 m). Beyond 0.885 m the turned part is held at azimuth 93.5 degrees or more and inside 1.120 m towards +Y, so it reaches no further into PP003's footprint (see "Found and changed while building" 7). Newly visible trunk px in Codex's reverse window: 43 (PP005 59). Reverse view trunk: 1.89 % under PP003's (PP005 0.46 % over), newly visible 0.74 % | rule exposure; rule footprint |
| Preserve the recessed backings and narrowed liners | The six backings are PP005's, 892 triangles. Outline px whose nearest surface is a backing: native 0.50 %, composition 0.71 % (PP005 0.46 %, 0.67 %; limit 1 %). Liner px in the low view: 477 (PP005 517, PP004 1,471; limit half of PP004's) | rules backings, liners |
| On the central front sprays of tiers 1 to 3, vary tip lengths and spacing asymmetrically: one shallow diagonal line of slender ends swept out from the trunk per arch | 12 fans (tier 1 boughs 0 and 1, tier 2 bough 0, tier 3 bough 0) keep PP005's tips on PP005's rim points and get new lengths and directions. From the tip on the trunk's side to the one on the far side each reaches further beyond the rim (1.2 to 1.9 times its radius) and turns less towards the fan's axis (0.45 to 0.05), so the ends form one diagonal row leaning out from the trunk. The longest tip is an outer one on all 12; the longest is 1.47 to 1.70 times the shortest (limit at least 1.4). The spacing along the rim is PP005's, and the tips are not tapered (tapered tips failed rule fringe in PP005) | rule sweep; `sweep` in the build info; `pp006_sheet_detail.png` |
| A shadow break under the row above | Not done. The light's weights stay PP005's by the declared tolerance and Codex's "keep this light balance"; no geometry was added for it | Open points 3 |
| Keep the end height by cutting notches further into the palm and pinching the sides of each lobe | Notches between the tips in the tier 2 and 3 fans beside the trunk: 7 notches on 3 fans, 0.011 to 0.020 m deep. In tier 1 they parted the lowest tips into thin strands (rule fringe 4.78 %) and are left out. Pinched lobes read as teardrop bulbs and were dropped. No tip reaches further along its fan than PP005's furthest. Each changed fan's lowest point lies at most 0.0049 m below the same fan's in PP005 (limit 0.010 m) | rule ends; "Found and changed while building" |
| Avoid elongating the centre into a drip | PP005's long middle toe on the lowest left fan (tier 1 bough 0, azimuth 239.4 degrees) is gone: tips in the fans well to the side that reach further along the steep end than the others are lifted, and that fan's lowest point is 0.091 m higher than in PP005 | rule ends, rule sweep |
| Keep the new left spray, top bell, half tiers, palette, key direction and material settings; no new hooks | All PP005's. Light weights: sky 0.42, key 0.56, tip key 0.20, warm tip 0.35, notch 0.06, as PP005. Six hooks, the same as PP005's | rules same, light, hooks |
| Judge at gameplay size first | The comparison sheet opens with the painted pine, PP005 and PP006 as black shapes at gameplay size from four views | `pp006_sheet_compare.png` |
| Declare thresholds before building; retain PP005's, including misses; report exceptions as measured | Declared at about 19:10 UTC. All 23 rules pass; the warm share misses (see the top of this file) | `coordination/claude_production.md`; docstring of `../scripts/check_pp006.py` |
| Preserve PP005 figure clearance at each angle | At each of 72 places, for a figure of 1.35 m and one of 1.40 m, the foliage reaches no deeper than PP005's beyond the 0.001 m tolerance (2 places by less than 0.0001 m with the 1.40 m figure); no ring sector of 15 degrees is lower than PP005's | rule clearance; `pp006_sheet_clearance.png` |
| PP003 footprint, exact PP003 wood, pixels and axes | In every sector of 15 degrees the crown reaches at most 0.0008 m further than PP003's; the plan box lies 0.007 m inside PP003's. Trunk positions, normals, texture coordinates and indices differ by 0; 0 palette and 0 bark pixels differ | rules footprint, same, axes |
| At most 85,000 triangles, opaque, closed, two single primitive meshes, identity, no tangents | 79,788 triangles (PP005 79,632). Two meshes, one primitive and one opaque material each. 81 closed pieces, 118,086 edges, each shared by exactly two triangles, none facing inwards. No node carries a transform. No tangents | rules budget, parts, shells, axes, vectors |
| Compare to PP005 in play, detail, composition, side, reverse and low views, colour and clay | The pair under one camera and one light in each view, warm light, neutral light and clay; close ups of each tree alone from each view | `pp006_sheet_compare.png`, `pp006_sheet_detail.png`, `pp006_sheet_angles.png` |
| Wood exposure against PP003 in all five projections | Fewer trunk pixels than PP003 in all five; newly visible at most 1.59 % | rule exposure; "Blender checks" |
| One packet with editable source, self-contained GLB, material manifest, notes, provenance, hashes, clearance and geometry evidence | `pine_pp006.blend`, `pine_pp006.glb` with both images embedded, `pine_pp006_material_manifest.json`, this file, `pp006_manifest.json` with the sha256 of every part and script, `check_pp006.json`, `verify_pp006.json` | `pp006_manifest.json` |

## What it is

`pine_pp006.glb`, sha256 `38988f9fb791da719581e395f4264cbca60e1e4b7ff576e56fcdd2b0e6e3e856`, 1,840,904 bytes (PP005
1,837,568 bytes).

| | PP006 | PP005 |
|---|---|---|
| Triangles | 79,788 (trunk 1,064, crown 78,724) | 79,632 (trunk 1,064, crown 78,568) |
| Crown triangles: fans, backings, bell, liners, sleeve | 72,744, 892, 2,208, 2,520, 360 | 72,588, 892, 2,208, 2,520, 360 |
| Crown across, x by y | 1.910 by 2.058 m | 1.910 by 2.064 m |
| Top | 2.952 m | 2.952 m |
| Lowest foliage | 1.132 m | 1.132 m |
| Fans | 68: 22 palms, 37 spray fans, 9 half tier fans; 55 with tips | the same |
| Ends | 192 tips, 3 to 5 a fan; 12 fans with swept tips | 192 tips |
| Closed pieces | 81: 68 fans, 6 backings, the bell, 5 liners, the sleeve | the same |
| Crown's extent along x at 1.20 / 1.50 / 1.80 m | 1.91 / 1.75 / 1.40 m | 1.91 / 1.72 / 1.40 m |
| at 2.10 / 2.40 / 2.70 m | 1.07 / 0.73 / 0.34 m | 1.07 / 0.73 / 0.34 m |
| Narrower than 10 cm, native projection | 2.28 % (limit 3 %) | 2.32 % |
| Outline over convex hull | 1.668 | 1.634 |
| Crest and lowest foliage on screen, px above the pivot at 112.5 px per metre | 253.9 and 36.4 | 253.9 and 30.4 |
| Crown faces seen from behind, px at 225 px per metre: native, composition, side, reverse, low | 6, 2, 36, 153, 0 | 6, 2, 9, 54, 0 |
| Crown above 2.46 m, share of the crown's area | 4.4 % | 4.4 % |

The extents along x are taken in bands 0.15 m deep. The crown is unchanged above 1.80 m. The lowest foliage on
screen rose from 30.4 to 36.4 px above the pivot: the lifted toe of the lowest left fan was the lowest point in the
native projection.

Swept tips. Per fan the tips are ordered from the trunk's side to the far side in the native view. Fans at azimuth
267 degrees or more (right of the front, or less than 3 degrees left of it) grow towards their +Y side, screen right
in the native view; the others towards their -Y side. A tip's free length goes from 1.2 times its radius for the
first to 1.9 times for the last, times a random 0.97 to 1.03, unless that would take it further along the fan than
PP005's furthest tip. Each changed fan's tips, in order:

| Fan | Azimuth | Free lengths, m | Longest over shortest | Notches | Lowest point against PP005 |
|---|---|---|---|---|---|
| tier 1 bough 0 | 239.4 | 0.081, 0.091, 0.093, 0.116, 0.129 | 1.593 | 0 | 0.091 m higher |
| tier 1 bough 0 | 251.1 | 0.080, 0.101, 0.095, 0.132 | 1.655 | 0 | 0.001 m higher |
| tier 1 bough 0 | 228.0 | 0.091, 0.103, 0.091, 0.134 | 1.475 | 0 | 0.070 m higher |
| tier 1 bough 1 | 285.4 | 0.093, 0.099, 0.087, 0.140 | 1.610 | 0 | 0.0049 m lower |
| tier 1 bough 1 | 297.2 | 0.098, 0.092, 0.149 | 1.623 | 0 | 0.015 m higher |
| tier 1 bough 1 | 274.8 | 0.080, 0.100, 0.089, 0.130 | 1.630 | 0 | 0.0003 m higher |
| tier 2 bough 0 | 270.5 | 0.085, 0.095, 0.098, 0.126 | 1.477 | 0 | 0.003 m higher |
| tier 2 bough 0 | 285.1 | 0.086, 0.101, 0.140 | 1.639 | 2 | 0.002 m higher |
| tier 2 bough 0 | 257.7 | 0.074, 0.090, 0.095, 0.122 | 1.650 | 3 | 0.005 m higher |
| tier 3 bough 0 | 263.1 | 0.090, 0.098, 0.133 | 1.473 | 0 | 0.019 m higher |
| tier 3 bough 0 | 243.7 | 0.082, 0.082, 0.128 | 1.561 | 2 | 0.016 m higher |
| tier 3 bough 0 | 279.9 | 0.080, 0.089, 0.136 | 1.702 | 0 | 0.0001 m higher |

Notches are cut only in tiers 2 and 3, and not in the three fans of those tiers within 11 degrees of the front:
notches there show the trunk. In the four fans 20 degrees or more from the front, a tip whose end lies further along
the fan's axis than the mean of the tips' ends is lifted by that difference; that takes out the long middle toe.

Swing. The three turned fans and how much each was raised to keep PP005's clearance: tier 1 bough 3, 0.019 m; tier 1
bough 5, 0.013 m; tier 2 bough 2, none.

## Units, pivot and axes

Metres. Identity root `ENV005_Pine_PP006` with two mesh children, `ENV005_Pine_PP006_Trunk` (material
`pine_pp006_bark`) and `ENV005_Pine_PP006_Crown` (material `pine_pp006_foliage`). glTF +Y up, front towards Godot
+Z, pivot on the ground on the trunk's axis, as PP003 to PP005. Bounds in Godot's axes: x -0.945 to 0.965, y -0.048
to 2.952, z -1.120 to 0.939 m. No camera, light, collider, rig, animation or script. There is no rig, so there is no
rig-preservation evidence to give. The authored light belongs to this orientation.

## Clearance

Measured by `check_pp006.py` on PP006 and PP005 with one code path.

| | PP006 | PP005 | PP003 |
|---|---|---|---|
| Lowest foliage | 1.132 m | 1.132 m | 1.130 m |
| Lowest foliage over the ring a figure stands on (0.32 to 0.84 m from the axis): least, median, greatest | 1.298, 1.356, 1.369 m | 1.298, 1.351, 1.369 m | 1.281, 1.344, 1.367 m |
| Sectors of 15 degrees over the ring lower than PP005's | 0 | | |
| Figure of 1.35 m at 0.579 m, 72 places: places reached, deepest reach | 0, 0 m | 0, 0 m | 7, 0.035 m |
| Places reached deeper than PP005's, either figure | 0 | | |
| Lowest foliage by quarter of the plan: front left, front right, back left, back right | 1.217, 1.197, 1.195, 1.132 m | 1.132, 1.202, 1.195, 1.132 m | 1.207, 1.234, 1.234, 1.130 m |

| Figure of 1.40 m: places reached, places with more than 0.04 m, deepest reach | 19, 0, 0.025 m | 19, 0, 0.025 m | 72, 9, 0.084 m |

With the 1.40 m figure the check counts 2 places as deeper than PP005, by less than 0.0001 m each (tolerance
0.001 m); the greatest extra depth rounds to 0.0000 m.

The figure is a stand-in: a head 0.27 m in radius on a body 0.259 m in radius (the body's radius is assumed:
0.579 m less the 0.32 m collider). Every fan, backing and liner is raised over the ring until it is nowhere lower
than PP005's crown there and reaches no deeper into either figure. The front left quarter's lowest foliage rose from
1.132 to 1.217 m: that was the long middle toe. The front right quarter's fell by 0.005 m, beyond the ring: the
tier 1 bough 1 fan at 285.4 degrees (see the swept tips table).

Wood: the trunk is PP003's. From 0.80 to 1.45 m no wood lies further than 0.165 m from the axis by vertices and
0.172 m in plane cuts.

## Colours against the reference

`colour_compare_pp006.json`, written by `pp006_colour_compare.py` with PP005's windows. Needle pixels in the same
share of each crown as the reference window holds of the painted crown; the pair stands in one frame under one
light, PP005 on the left.

| | p10 | p25 | p50 | p75 | p90 | Over luminance 120 | Left / middle / right third over 120 |
|---|---|---|---|---|---|---|---|
| Painting | `0F1D15` | `14281C` | `1E3B2C` | `355D3D` | `638B4F` | 11.4 % | 26.5 / 8.7 / 1.4 % |
| PP005, warm | `0E1C17` | `132820` | `1E3E2C` | `426841` | `658B51` | 12.3 % | 28.3 / 9.6 / 0.6 % |
| PP006, warm | `0E1C17` | `132820` | `1C3D2B` | `3E653F` | `648A51` | 11.5 % | 27.3 / 8.4 / 0.4 % |
| PP005, neutral | `10211E` | `17312B` | `28503D` | `5B875C` | `90B97F` | 26.0 % | 48.3 / 20.7 / 5.9 % |
| PP006, neutral | `0F201D` | `17302A` | `254C3B` | `58835A` | `8FB87E` | 24.6 % | 46.3 / 19.3 / 5.9 % |

Declared before the build: the warm native frame's share over luminance 120 at least 12.9 %, kept from PP005.
PP006 measures 11.5 %, 0.8 points under PP005 in the same run (PP005 measured 12.2 % in its own packet), so this is
a miss and the limit stays. The light's weights and the palette are PP005's, so the drop comes from the geometry:
the middle third fell from 9.6 to 8.4 % and the left third from 28.3 to 27.3 %, the two thirds that hold the swept
fans. Which tips lost light was not measured. The painting measures 11.4 %.

Limits: these are Blender frames under stand-in lights. Codex measured PP005 in Godot at 12.89 % over luminance 120
(PP003 11.58 %) and asked to keep that balance; this table says how PP006 sits against PP005 here, and Codex's
Godot measure is the one that counts.

## Blender checks (not Godot)

- Two builds from an empty scene give the same GLB byte for byte and the same build info.
- `verify_pp006.json`: PASS, 79,788 triangles. `../scripts/verify_prop_no_tangents.py` is the shared verifier with
  one rule changed: it does not demand tangents.
- `check_pp006.json`: PASS on all 23 rules: parts, budget, axes, vectors, same, size, trunk, collider, foot,
  clearance, shells, colours, light, footprint, exposure, envelope, fringe, tips, backings, liners, hooks, sweep,
  ends. The rules, their limits and which were declared before the build are in the docstring of
  `../scripts/check_pp006.py`. PP005 is measured beside PP006 in clearance, light, exposure, backings, liners,
  hooks and ends.
- Authored light (rule light): on upward faces the key side is 0.143 lighter than the far side (PP005 0.148, limit at
  least 0.080); the far side's upward faces measure 0.148 (PP005 0.143, limit 0.168); upward faces are 0.189 lighter
  than downward ones; 2.8 % of the area is lighter than 0.85; of 118,086 inner edges 7 step by more than 0.30.
- Visible trunk pixels (rule exposure) at 225 px per metre:

| View | PP006 | PP005 | PP003 | PP006 over PP003 (limit 0 %) | Newly visible, share of PP003's (limit 2 %) |
|---|---|---|---|---|---|
| native | 15,905 | 15,944 | 16,057 | -0.95 % | 1.30 % |
| composition | 15,763 | 15,923 | 15,933 | -1.07 % | 1.20 % |
| side | 16,234 | 17,529 | 17,091 | -5.01 % | 1.59 % |
| reverse | 15,073 | 15,434 | 15,363 | -1.89 % | 0.74 % |
| low | 23,889 | 23,919 | 24,380 | -2.01 % | 0.09 % |

- Newly visible trunk px inside Codex's windows (against PP003, measured from the pivot in metres of screen):

| Window | right, up | PP006 | PP005 |
|---|---|---|---|
| side (Godot +X) | -0.091 to 0.118, 0.513 to 0.736 | 259 | 590 |
| reverse (Godot -Z) | -0.073 to -0.002, 0.451 to 0.513 | 43 | 59 |

  In the whole side view 272 px are newly visible (PP005 653), in the whole reverse view 114 (PP005 119).

Nothing here was run in Godot or on Windows.

## Found and changed while building

Trial builds before the delivered one, in order. The trials were measured with the check's code on ID renders and
the delivered build with `check_pp006.py`.

1. Tips in rows across the fan's end, each row one length. The ends read as separate strands and the native view
   showed more trunk. Replaced by tips that keep PP005's rim points (rim mode).
2. A neck pinched into each tip's root, as Codex suggested. Each tip became a teardrop bulb on a thin stalk. The
   pinch was set to 0 and its code taken out.
3. Swept fans whose outer tips reached further along the fan's axis than PP005's hung 0.020 to 0.035 m lower at the
   end, because the end pitches down about 1.3 m per m. Since then no tip reaches further along the axis than
   PP005's furthest (rule ends: at most 0.010 m lower).
4. Notches on every swept fan. In the three fans straight over the trunk they opened sightlines to it, and in tier 2
   they made teardrops. Notches are left out within 11 degrees of the front.
5. The lower left drip. It was PP005's own long central toe on tier 1 bough 0 at 239.4 degrees: the palm's end and
   the steep pitch together. Shortening the axis and shortening tier 1 did not move it. Lifting the tips that reach
   past the fan's mean did; on all fans that cost 0.39 % more trunk in the native view, so it applies only to fans
   more than 20 degrees from the front.
6. The longest over shortest tip ratio came to 1.395 to 1.399 on three fans against 1.4. The far tip's free length
   went from 1.8 to 1.9 times its radius; the least ratio is now 1.473.
7. The first full check of that build failed three rules: footprint (0.145 m beyond PP003 in the sector from 75 to
   90 degrees, from the turned tier 1 bough 5), exposure (composition view 1.9 % over PP003, 3.9 % newly visible)
   and fringe (4.78 %). The composition and fringe misses came from the tier 1 notches: they parted the lowest tips
   into strands. Without them composition is 1.07 % under PP003 and fringe 2.28 %. Without the turn on tier 1
   bough 5 the footprint held but the reverse view came to 0.49 % over PP003. The turn is now held beyond 0.885 m at
   azimuth 93.5 degrees or more (a soft maximum over 2 degrees, phased in over 0.02 m), and inside 1.120 m towards
   +Y: at azimuth 90.4 degrees the shell's thickness still reached 0.112 m beyond PP003, at 92.5 degrees 0.006 m;
   without the +Y hold the plan box reached 0.014 m beyond PP003's. That is the delivered build.
8. The check's rule ends crashed on a damaged copy with faces removed (see "Tests of the checks"). Fixed in the
   check; the delivered build's results are the same.

## Tests of the checks

`check_pp006.py` was run on 18 damaged copies of the delivered GLB and on two controls, 20 runs in all: PP005's set
narrowed to 14 runs that cover every rule family, plus six for the new rules. Every damaged copy ends with exit 1.

Copies made by Blender (import, change, export) fail rule same even when nothing is changed, because Blender writes
the trunk's normals again; the Blender control shows that, and the file-edit control passes every rule. For a copy
made by Blender the finding is the rules beyond same. Unlike PP005, the delivered GLB passes rule exposure, so
exposure in a row is a finding too.

| Copy | What was changed | Exit | Failing rules |
|---|---|---|---|
| control | nothing changed; imported and exported again by Blender | 1 | [same] |
| patch_control | nothing changed; the file's JSON and binary written again by the file editor | 0 | none |
| swept_low | the 12 swept fans 2 cm lower beyond 0.6 m from the axis | 1 | [same, clearance, ends] |
| swing_out | tier 1 bough 5 turned 4 degrees further beyond 0.885 m | 1 | [same, footprint] |
| info_sweep_middle | the untouched GLB with a build info that makes a swept fan's middle tip its longest | 1 | [sweep] |
| info_sweep_even | the untouched GLB with a build info that gives a swept fan's tips one length | 1 | [sweep] |
| info_sweep_none | the untouched GLB with a build info that lists no swept fan | 1 | [sweep, ends] |
| info_fan_swap | the untouched GLB with a build info in which two swept fans' records are exchanged | 1 | [ends] |
| reach_out | crown beyond 0.8 m from the axis 2 cm further out in one quarter | 1 | [same, footprint] |
| sag_2mm | foliage over the figure's ring 2 mm lower | 1 | [same, clearance] |
| thinned | 45 % of the crown's faces removed | 1 | [budget, same, shells, exposure, fringe, backings, liners, ends] |
| holes | eight tubes of 5 cm radius bored through the crown | 1 | [same, shells, fringe, backings, liners, ends] |
| flat_light | every face at the middle of the palette | 1 | [same, light] |
| renamed_part | crown mesh renamed | 1 | [parts] |
| info_hook | the untouched GLB with a build info that lists a seventh hook | 1 | [hooks] |
| info_tips | the untouched GLB with a build info that gives a hero fan 2 tips | 1 | [tips] |
| off_centre | trunk moved 0.12 m off the pivot | 1 | [same, trunk, collider, foot, clearance, exposure] |
| with_tangents | exported with tangents | 1 | [vectors, same] |
| palette_texel | one palette texel changed by 4 of 255 in one channel | 1 | [same, colours] |
| trunk_nudge_file | one trunk position moved 2 mm, edited in the file | 1 | [same] |

The first run on `thinned` stopped with an error in rule ends instead of failing: the build info's fan ranges ran
past the thinned crown. The rule now reads a fan with no triangles left as having no lowest point, and fails. On the
delivered GLB that edit changes nothing but one new count in the report (`fans_without_a_lowest_point`: 0).

`pp006_manifest.py` was run on an untouched copy of the packet and on 9 damaged copies: a missing frame, an unnamed
file, two parts with the same bytes, no notes, no blend, a check that fails a rule that is not a declared miss, a
verify report that is not PASS, a check report of another GLB, and a colour comparison without the declared warm
share. The untouched copy wrote both manifests; every damaged copy ended with exit 1 and wrote neither.

## Open points

1. Tier 1 bough 5 in plan. Beyond 0.885 m its two outer lobes lie along the line at azimuth 93.5 degrees, which
   flattens that side of the fan into a straight edge seen from above. From the reverse camera that edge points at
   the camera. Crown faces seen from behind rose in the reverse view from 54 to 153 px and in the side view from 9
   to 36 px: the turned fans show more of their undersides.
2. Reverse window. Inside Codex's reverse window 43 trunk px are still newly visible against PP003 (PP005 59). The
   whole reverse view shows 1.89 % less trunk than PP003.
3. Shadow break. Codex asked for a shadow break under the row above the swept ends. It is not built: the light's
   weights are PP005's by the declared tolerance, and no geometry was added for it.
4. Spacing and slender ends. The tips keep PP005's spacing on the rim and are not tapered. Whether one row of
   rounded tips that grow longer outwards reads as swept out at 112.5 px per metre is for the native review.
5. Notches. Only three fans carry notches (7 in all). In tier 1 notches parted the lowest tips into strands.
6. Warm share. The warm native frame's share over luminance 120 fell from 12.3 to 11.5 % against PP005 in the same
   run (declared at least 12.9 %, painting 11.4 %). Codex asked to keep PP005's light balance, measured in Godot at
   12.89 %. The light's weights are unchanged, so a fall in Godot would come from the changed fans.
7. Likeness. At 300 px per metre PP006 reads close to PP005. The painted pine's separate tiers with dark bands
   between them are still missing (PP005's open point 6), and the swept ends change the lower edge more than the
   inner crown.
8. Not tested in Godot. Every frame here is a Blender render under stand-in lights.
9. `pine_pp006.blend` is not byte-reproducible between saves. The GLB is.

## Provenance and licence

Built by the Claude production session with the Blender 3.5.1 script `../scripts/build_pine_pp006.py`, seed 1.
Geometry, bark image and palette are computed by that script; the trunk, the bark image and the palette equal
PP003's. No third-party mesh, texture, scan, generator output or purchased asset is in the file. No paid service
was used and nothing was uploaded anywhere. The approved reference was looked at and measured; no pixel of it is in
the asset. Crops of it appear inside the sheets for comparison; the sheet script reads it from Codex's branch at
run time. Original work made for this project; it carries the repository's terms and no third-party licence.

## Rebuild

From the repo root, with `B` the Blender 3.5.1 binary, `X=art_source/handoff/claude_production/ENV-005/scripts`
and `P=art_source/handoff/claude_production/ENV-005/pine_pp006`. The builder reads PP005's GLB from
`$P/../pine_pp005/` for the clearance it keeps.

    $B -t 1 -b --factory-startup --python-exit-code 1 -P $X/build_pine_pp006.py -- <out> 1
    $B -t 1 -b <out>/pine_pp006.blend --python-exit-code 1 -P $X/export_glb_no_tangents.py -- <out>/pine_pp006.glb
    $B -b --factory-startup --python-exit-code 1 -P $X/verify_prop_no_tangents.py -- <out>/pine_pp006.glb $P/manifest_pp006.json <out>/verify.json
    $B -b --factory-startup --python-exit-code 1 -P $X/check_pp006.py -- <out>/pine_pp006.glb <out>/check.json <out>/pine_pp006_build_info.json $P/../pine_pp003/pine_pp003.glb $P/../pine_pp005/pine_pp005.glb $P/../pine_pp005/pine_pp005_build_info.json $P/../pine_pp005/check_pp005.json
    $B -b --factory-startup --python-exit-code 1 -P $X/render_pine_pp006.py -- <out>/pine_pp006.glb $P/../pine_pp005/pine_pp005.glb <frames> 96
    python3 $X/pp006_colour_compare.py <packet dir> <frames>
    python3 $X/pp006_sheet.py <packet dir> <frames> $P/../pine_pp005
    python3 $X/pp006_manifest.py <packet dir>

The check ends with exit 0 on the delivered GLB. `pp006_manifest.py` accepts the warm share miss and no other.

## Proposed next action

Codex's native review of PP006 beside PP005 in Godot: the trunk in its side and reverse windows, the swept ends of
the central front sprays at gameplay size, and whether the lower left fan without its middle toe still reads as
part of the arch. If the side and reverse gaps are closed there and the swept ends read, PP006 can replace PP005 as
the development base. If the ends still read as feet, the next step is a shadow break under the row above, which
needs a change to the light's weights or new geometry, and a new declaration.
