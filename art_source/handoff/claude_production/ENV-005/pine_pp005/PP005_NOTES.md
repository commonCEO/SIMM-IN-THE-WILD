# ENV-005 PP005 camp pine (REVIEW), Claude production session, 17 Dec 2026

Dispatched by Codex at `ecf1206` (taken at 17:06 UTC on 17 December) after its native review of PP004: one
revision of the camp pine's lower and middle sprays, compared with PP004 under identical conditions. Everything is
inside this folder, plus six new scripts under `../scripts/`. No runtime file, placement, collider, schedule, save,
rig or gameplay file is touched. PP003, PP004, PA, PB and every other asset are unchanged. Not tested in Godot, not
accepted, not parity: the user judges parity. Work stops here until Codex's native review. No other asset is
started.

The tolerances were declared in `coordination/claude_production.md` (PP005 ticket) at about 17:10 UTC, before the
first PP005 build. The delivered build misses two of them: rule exposure, in the side and reverse views, and the
warm native frame's share over luminance 120 (12.2 % against at least 12.9 %). The thresholds stay as declared and
the misses are reported below and in `pp005_manifest.json` under "misses".

## What Codex asked and what PP005 does

| Asked at `ecf1206` | PP005 | Where to see it |
|---|---|---|
| Take PP004 as base, one packet, new versioned scripts, no PA or PB changes | The builder is PP004's with the changes listed in its docstring, the same seed. The boughs draw their random numbers in PP004's order (PP004's fingers are still drawn and set aside) and the new parts draw from generators of their own, so every bough leaves the trunk where it left it in PP004, with PP004's pitch and reach | `../scripts/build_pine_pp005.py` |
| Three to five rounded, light, tapering tips separated by dark notches under one arch on each hero spray; front and left of tiers 1 to 4 first | The 28 hero fans (tiers 1 to 4, Blender azimuth 150 to 300 degrees: front and left) end in 3 to 5 tips: 14 with 3, 13 with 4, 1 with 5. All 55 fans that had fingers in PP004 now carry tips, 192 tips in all. The tips are short and rounded on one broad palm, so they share its arch; the palm's rim between them is a notch, darker by 0.06 on the palette. They are not tapered: tapered tips failed rule fringe at 4.5 to 5.0 % and read as drips (see "Found and changed while building" 6) | rule tips; `hero` and `tips` in the build info; `pp005_sheet_detail.png` |
| Compare the tree right of Bronkings in the painting at game size | The comparison sheet opens with the painted pine at 112.5 px per metre and at its own scale, beside PP004 and PP005 as black shapes at gameplay size from four views. The detail sheet sets the painted pine and its top beside the two close ups | `pp005_sheet_compare.png`, `pp005_sheet_detail.png` |
| Preserve the upper bell and the half tiers | Unchanged from PP004: the bell's 2,208 triangles and its profile, the nine half tier fans in three half tiers at their PP004 places | `bell`, `half_tiers` in the build info |
| Move the dark backings inward so they cover sightlines through the inner canopy and end well before the lit fingertips; fewer, smaller backings shaped to trunk sightlines | 6 backings (PP004 25), 892 triangles (PP004 3,260), only under tier 1 and 2 fans between azimuth 320 and 40 degrees, the side view's front. Each is the fan's own outline without its tips, drawn in to 0.80, 2.2 times as wide, from 0.10 to 0.55 of the fan's length and 0.015 m lower. Crown outline pixels whose nearest surface is a backing: native 0.46 %, composition 0.67 % (PP004 44.7 % and 42.9 %, limit 1 %) | rule backings; `backing` in the build info |
| Let the front fingers form the outer contour | The tier 1 and 2 fans that face a camera bend down by up to 0.13 m beyond the figure's ring (PP004 0.06 m), so their tips form the crown's lower edge over the trunk | `tip_drop_front` in the build info; `pp005_sheet_compare.png` |
| Break up the flat hooked paddle at screen left | Tier 1 bough 6 is now a spray of three fans with tips (PP004 one palm). Its hook ends at 34 degrees and rises 0.03 m (PP004 46 degrees and 0.06 m) | rule hooks; `hooks` in the build info |
| Avoid large exposed smooth liners | The dark cones under the tiers reach 0.40 of the tier's reach (PP004 0.56). Liner pixels in the low view: 517 (PP004 1,471, limit half of PP004's) | rule liners |
| Restore the warm light on the left-facing tips through geometry and authored UVs; keep the dark right side; hold palette, materials and light direction | Tips the key light reaches are lighter by up to 0.20 and warmer by up to 0.35 from 0.55 of their middle line on. The sky's weight is 0.42 (PP004 0.50) and the key's 0.56 (PP004 0.50). Palette, materials and the key's direction are PP003's. On upward faces the key side is 0.148 lighter than the far side (PP004 0.061, PP003 0.088, limit at least 0.080); the far side's upward faces measure 0.143 (PP004 0.158, limit 0.168). The warm native frame's share over luminance 120 is 12.2 %, as PP004's, against the declared 12.9 %: a miss | rule light; `light` in the build info; `colour_compare_pp005.json`; see "Colours against the reference" |
| PP003 or less visible trunk per view | Missed in two views. Visible trunk pixels against PP003's at 225 px per metre: native -0.70 %, composition -0.06 %, side +2.56 %, reverse +0.46 %, low -1.89 %. See "Open points" 1 | rule exposure (fails) |
| Declare the tolerances before building, report misses, keep the thresholds | Declared at about 17:10 UTC; the check's and the colour comparison's limits are those numbers. Two miss (exposure, warm share); their limits are unchanged | `coordination/claude_production.md`; docstring of `../scripts/check_pp005.py` |
| PP003 wood exact including every attribute, index and bark pixel | The trunk mesh as stored in the two files is equal: positions, normals, texture coordinates and indices differ by 0. 0 palette pixels and 0 bark pixels differ. The two materials' factors and extensions are equal | rule same |
| Two opaque single primitive meshes, closed shells, identity, pivot and axes, no tangents, at most 85,000 triangles | Two meshes, one primitive and one opaque material each. 81 closed pieces, 117,852 edges, each shared by exactly two triangles, none facing inwards. No node carries a transform. No tangents. 79,632 triangles (PP004 82,488) | rules parts, shells, axes, vectors, budget |
| PP004 clearance or better at all sampled angles | At each of 72 places round the tree, for a figure of 1.35 m and one of 1.40 m, the foliage reaches no deeper than PP004's. In no sector of 15 degrees over the figure's ring is the lowest foliage lower than PP004's. See "Clearance" | rule clearance; `pp005_sheet_clearance.png` |
| Height near 2.95 m and PP003 footprint | Top 2.952 m. In every sector of 15 degrees round the axis the crown reaches at most 0.0008 m further than PP003's; its plan box lies 0.0033 m inside PP003's | rules size, footprint |
| No new hooks | Six hooks, all PP004's; only tier 1 bough 6 changed | rule hooks |
| Compare to PP004 in play scale, composition, close, side, reverse and low, colour and clay | The pair stands under one camera and one light in each of the five views, in warm light, neutral light and clay; close up each tree stands alone at the origin under the same camera and light from each of the five views | `pp005_sheet_compare.png`, `pp005_sheet_detail.png`, `pp005_sheet_angles.png` |
| Editable source, self-contained GLB, material manifest, notes, provenance, hashes, wood and palette proof, bounds, counts, shell checks, per-angle clearance | `pine_pp005.blend`, `pine_pp005.glb` with both images embedded, `pine_pp005_material_manifest.json`, this file, `pp005_manifest.json` with the sha256 of every part and script, `check_pp005.json`, `verify_pp005.json` | `pp005_manifest.json` |

## What it is

`pine_pp005.glb`, sha256 `ee9397551d328f204950e8452cae25a190f3588819ce24ac680b8e466929138b`, 1,837,568 bytes (PP004 1,900,624 bytes).

| | PP005 | PP004 |
|---|---|---|
| Triangles | 79,632 (trunk 1,064, crown 78,568) | 82,488 (trunk 1,064, crown 81,424) |
| Crown triangles: fans, backings, bell, liners, sleeve | 72,588, 892, 2,208, 2,520, 360 | 73,076, 3,260, 2,208, 2,520, 360 |
| Crown across, x by y | 1.910 by 2.064 m | 2.016 by 2.112 m |
| Top | 2.952 m | 2.952 m |
| Lowest foliage | 1.132 m | 1.132 m |
| Fans | 68: 22 palms, 37 spray fans, 9 half tier fans; 55 with tips | 66: 23 palms, 34 spray fans, 9 half tier fans; 53 with fingers |
| Ends | 192 tips, 3 to 5 a fan | 544 finger lobes |
| Closed pieces | 81: 68 fans, 6 backings, the bell, 5 liners, the sleeve | 98: 66 fans, 25 backings, the bell, 5 liners, the sleeve |
| Crown's extent along x at 1.20 / 1.50 / 1.80 m | 1.91 / 1.72 / 1.40 m | 1.88 / 1.90 / 1.37 m |
| at 2.10 / 2.40 / 2.70 m | 1.07 / 0.73 / 0.34 m | 1.02 / 0.72 / 0.34 m |
| Narrower than 10 cm, native projection | 2.32 % (limit 3 %) | 1.51 % |
| Outline over convex hull | 1.634 | 1.651 |
| Crest and lowest foliage on screen, px above the pivot at 112.5 px per metre | 253.9 and 30.4 | 253.9 and 30.4 |
| Crown faces seen from behind, px at 225 px per metre: native, composition, side, reverse, low | 6, 2, 9, 54, 0 | 23, 18, 12, 73, 25 |
| Crown above 2.46 m, share of the crown's area | 4.4 % | 4.0 % |

The extents along x are taken in bands 0.15 m deep. At 1.50 m the crown is 0.18 m narrower than PP004's and at
1.20 m 0.03 m wider: the camera-facing ends of tiers 1 and 2 now bend lower. The crown is 1.910 m across in x; the
envelope rule's lower limit is 1.90 m (see "Open points" 3).

Tips. Each fan with tips ends in one broad palm, 0.81 of the end's width, with 3 to 5 tips set along its rim 0.15 m
apart within 70 degrees of the fan's axis. A tip is up to 0.075 m in radius and stands 0.2 to 0.45 of its radius
beyond the rim, untapered, and hangs 0.004 to 0.010 m times the fan's scale. A spray fan's grid step is 0.90 of the
full step (PP004 0.78). The paddle at screen left, tier 1 bough 6, is now a spray of three such fans.

Front drop. The tier 1 and 2 fans within 50 degrees of the native, side or reverse camera's direction, with a 30
degree ramp, bend down by up to 0.13 m beyond the figure's ring. The others keep PP004's 0.06 m: deeper, fans seen
edge on hang as thin strands in the native view. After the clearance raise every fan is lifted whole, if needed, so
that it reaches no lower than PP004's lowest foliage (1.132 m): 2 fans, by at most 0.024 m.

Backings. PP004's 25 backings followed the fingers' outline 0.035 m lower and formed 43 to 45 % of the crown's
outline in the native and composition views. PP005's six sit inside the fan they back, from 0.10 to 0.55 of its
length, and do not reach the tips. Inward backings cannot cover trunk that shows past the crown's own outline, so the
front drop does that work in the native, composition and low views; the six backings cover the gaps between
neighbouring fans in the side view.

## Units, pivot and axes

Metres. Identity root `ENV005_Pine_PP005` with two mesh children, `ENV005_Pine_PP005_Trunk` (material
`pine_pp005_bark`) and `ENV005_Pine_PP005_Crown` (material `pine_pp005_foliage`). glTF +Y up, front towards Godot
+Z, pivot on the ground on the trunk's axis, as PP003 and PP004. Bounds in Godot's axes: x -0.945 to 0.965, y -0.048
to 2.952, z -1.123 to 0.941 m. No camera, light, collider, rig, animation or script. There is no rig, so there is no
rig-preservation evidence to give. The authored light belongs to this orientation.

## Clearance

Measured by `check_pp005.py` on PP005 and PP004 with one code path.

| | PP005 | PP004 | PP003 |
|---|---|---|---|
| Lowest foliage | 1.132 m | 1.132 m | 1.130 m |
| Lowest foliage over the ring a figure stands on (0.32 to 0.84 m from the axis): least, median, greatest | 1.298, 1.351, 1.369 m | 1.281, 1.345, 1.367 m | 1.281, 1.344, 1.367 m |
| Sectors of 15 degrees over the ring lower than PP004's | 0 | | |
| Figure of 1.35 m at 0.579 m, 72 places: places reached, deepest reach | 0, 0 m | 0, 0 m | 7, 0.035 m |
| Figure of 1.40 m: places reached, places with more than 0.04 m, deepest reach | 19, 0, 0.025 m | 72, 0, 0.027 m | 72, 9, 0.084 m |
| Places reached deeper than PP004's, either figure | 0 | | |
| Lowest foliage by quarter of the plan: front left, front right, back left, back right | 1.132, 1.202, 1.195, 1.132 m | 1.141, 1.202, 1.179, 1.132 m | 1.207, 1.234, 1.234, 1.130 m |

The figure is a stand-in: a head 0.27 m in radius on a body 0.259 m in radius (the body's radius is assumed:
0.579 m less the 0.32 m collider). The check takes vertices and triangle centres. Every fan, backing and liner is
raised over the ring until it is nowhere lower than PP004's crown there and reaches no deeper into either figure:
11 fans by at most 0.022 m and 1 liner by 0.001 m. The front left quarter's lowest foliage is 0.009 m lower than
PP004's, at PP004's overall lowest, 1.132 m: those are the camera-facing ends beyond the figure's ring.

Wood: the trunk is PP003's. From 0.80 to 1.45 m no wood lies further than 0.165 m from the axis by vertices and
0.172 m in plane cuts.

## Colours against the reference

`colour_compare_pp005.json`, written by `pp005_colour_compare.py` with PP004's windows. Needle pixels in the same
share of each crown as the reference window holds of the painted crown; the pair stands in one frame under one
light, PP004 on the left.

| | p10 | p25 | p50 | p75 | p90 | Over luminance 120 | Left / middle / right third over 120 |
|---|---|---|---|---|---|---|---|
| Painting | `0F1D15` | `14281C` | `1E3B2C` | `355D3D` | `638B4F` | 11.4 % | 26.5 / 8.7 / 1.4 % |
| PP004, warm | `0E1B16` | `12271F` | `1B3B2A` | `3C643F` | `658B51` | 12.2 % | 27.0 / 9.4 / 0.3 % |
| PP005, warm | `0E1C17` | `132821` | `1E3E2C` | `416841` | `658B51` | 12.2 % | 28.1 / 9.5 / 0.5 % |
| PP004, neutral | `0E1E1B` | `152D28` | `214738` | `4D7C57` | `81AF76` | 22.0 % | 42.1 / 16.8 / 3.0 % |
| PP005, neutral | `10211E` | `17312B` | `274F3D` | `5A875C` | `8FB87E` | 25.7 % | 47.8 / 20.4 / 5.9 % |

Declared before the build: the warm native frame's share over luminance 120 at least 12.9 %. PP005 measures
12.2 %, the same as PP004, so this is a miss and the limit stays. The left third rose from 27.0 to 28.1 % and the
right third stayed under 1 %. Over the whole crown box the warm frame gives 13.4 % for PP005 and 12.7 % for PP004,
and the left third 32.0 % against 26.6 %. The tip light lifts the left-facing tips, while the lower sky weight
darkens the faces between them, so the window's share did not move. Under neutral light PP005 is lighter than
PP004 (25.7 % against 22.0 %).

Limits: these are Blender frames under stand-in lights. Codex measured PP004 in Godot at 9.26 % over luminance 120
(PP003 11.58 %), so the table says how PP005 sits against PP004 here, and little about the game.

## Blender checks (not Godot)

- Two builds from an empty scene give the same GLB byte for byte and the same build info.
- `verify_pp005.json`: PASS, 79,632 triangles. `../scripts/verify_prop_no_tangents.py` is the shared verifier with
  one rule changed: it does not demand tangents.
- `check_pp005.json`: FAIL on one rule of 21, exposure. Passed: parts, budget, axes, vectors, same, size, trunk,
  collider, foot, clearance, shells, colours, light, footprint, envelope, fringe, tips, backings, liners, hooks.
  The rules, their limits and which were declared before the build are in the docstring of
  `../scripts/check_pp005.py`. PP004 is measured beside PP005 in clearance, light, exposure, backings and liners.
- Authored light (rule light): on upward faces the key side is 0.148 lighter than the far side (PP004 0.061, PP003
  0.088); upward faces are 0.190 lighter than downward ones (PP004 0.162); 2.7 % of the area is lighter than 0.85
  (PP004 1.5 %); of 117,852 inner edges 14 step by more than 0.30.
- Visible trunk pixels (rule exposure) at 225 px per metre:

| View | PP005 | PP004 | PP003 | PP005 over PP003 (limit 0 %) | Newly visible, share of PP003's (limit 2 %) |
|---|---|---|---|---|---|
| native | 15,944 | 15,898 | 16,057 | -0.70 % | 1.22 % |
| composition | 15,923 | 15,818 | 15,933 | -0.06 % | 1.88 % |
| side | 17,529 | 17,183 | 17,091 | +2.56 % (miss) | 3.82 % (miss) |
| reverse | 15,434 | 15,432 | 15,363 | +0.46 % (miss) | 0.77 % |
| low | 23,919 | 24,353 | 24,380 | -1.89 % | 0.24 % |

Nothing here was run in Godot or on Windows.

## Found and changed while building

Trial builds before the delivered one, in order. Every trial was checked by `check_pp005.py` with the declared limits.

1. Tips on every fan that had fingers, backings inward under the fans, liners shorter. The tips are shorter than
   PP004's fingers, so the crown's lower edge rose: visible trunk was 2.1 to 5.9 % over PP003's in the native,
   composition and side views. The key side's lead on upward faces was 0.044 to 0.051, and backings formed 1.6 to
   3.8 % of the outline. A spray fan grid of 0.90 brought the first trial (87,748 triangles) under the budget.
2. Without any backings the trunk counts did not change: inward backings sit inside the fan's own outline and cannot
   cover trunk seen past it. The lead rose to 0.096, but the far side measured 0.178, over its limit of 0.168.
3. Tier 1 and 2 ends bent down 0.10 m. The lowest foliage fell to 1.108 m (PP004 1.132), and rule clearance failed.
   Since then every fan is lifted whole so it reaches no lower than PP004's lowest foliage.
4. Ends bent 0.14 m all round. Native passed (-0.4 %), the side view stayed +4.4 %, and rule fringe measured 4.5 %:
   fans seen edge on hung as thin strands. Sky 0.42 and key 0.56 instead of 0.50 and 0.50 brought the lead to 0.109.
5. Wide backings under all 27 forward fans of tiers 1 and 2. The side view came to +1.6 and +0.6 %, but the lead
   fell to 0.049 and 0.040 and backings formed 1.1 to 2.1 % of the outline.
6. The deep drop only on fans that face a camera, with longer tips that taper. Native -4.7 to -7.7 % and
   composition -6.7 to -10.0 %, but rule fringe measured 4.4 to 5.0 %: the long tapered ends read as drips. One
   trial reached 0.010 m beyond PP003's footprint.
7. Short untapered tips (0.2 to 0.45 of their radius beyond the rim) on a palm of 0.81: rule fringe 2.0 to 2.9 %,
   footprint back to 0.0008 m. One trial came to 1.895 m across, under the envelope's 1.90 m. With six side
   backings the side view measured +2.0 to +3.6 % over PP003. Backings that reached further out formed 1.0 to 1.6 %
   of the outline (limit 1 %). Drawn in to 0.80, 2.2 times as wide and from 0.10 to 0.55 of the fan's length, they
   form 0.5 to 0.7 %, with the side view at +2.56 %. That is the delivered build.
8. Backings also under side fans without tips (7, 9 and 13 backings): the side and reverse trunk counts changed by
   at most 1 px, and the lead rose to 0.160 to 0.177. Not kept.
9. The check crashed instead of failing when the build info's triangle ranges did not cover the crown (a damaged
   copy with faces removed). It now fails rules backings and liners and says why; the delivered GLB's results are
   unchanged by that edit.

## Tests of the checks

`check_pp005.py` was run on 43 damaged copies of the delivered GLB and on two controls. Every damaged copy ends
with exit 1. The copies are PP004's set less z_up and info_backing, plus six for the new rules: backing_out
(backings), liner_out (liners) and four build infos that misdescribe the untouched GLB (tips, hooks twice, triangle
ranges). Copies with faces added or removed also fail rules backings and liners, because the build info's triangle
ranges no longer cover the crown.

Two things limit what a row says. Copies made by Blender (import, change, export) fail rule same even when nothing
is changed: Blender writes the trunk's normals again. And the delivered GLB itself fails rule exposure, so a copy
that fails exposure says nothing new about exposure. The controls show both: the Blender control fails [same,
exposure], the file-edit control fails [exposure] only. For every other copy the finding is the rules beyond those.

| Copy | What was changed | Exit | Failing rules |
|---|---|---|---|
| control | nothing changed; imported and exported again by Blender | 1 | [same, exposure] |
| patch_control | nothing changed; the file's JSON and binary written again by the file editor | 1 | [exposure] |
| backing_out | the six backings 1.25 times as far from the axis | 1 | [same, exposure, backings] |
| liner_out | the liners 1.6 times as far from the axis | 1 | [same, clearance, exposure, backings, liners] |
| bare_low | crown faces below 1.5 m on the side view's half removed | 1 | [same, size, shells, exposure, envelope, backings, liners] |
| thinned | 45 % of the crown's faces removed | 1 | [budget, same, shells, exposure, fringe, backings, liners] |
| sag_2mm | foliage over the figure's ring 2 mm lower | 1 | [same, clearance, exposure] |
| sag_6cm | foliage over the figure's ring 6 cm lower | 1 | [same, clearance] |
| reach_out | crown beyond 0.8 m from the axis 2 cm further out in one quarter | 1 | [same, footprint, exposure] |
| open_shell | 200 faces removed from the crown | 1 | [same, shells, exposure, backings, liners] |
| flat_light | every face at the middle of the palette | 1 | [same, light, exposure] |
| turned_light | crown turned by half a turn | 1 | [same, clearance, light, footprint, exposure, backings, liners] |
| low_crown | crown lowered 0.45 m | 1 | [axes, same, size, clearance, exposure, envelope, backings] |
| over_budget | a quarter of the crown's edges subdivided | 1 | [budget, same, clearance, shells, exposure, backings, liners] |
| with_tangents | exported with tangents | 1 | [vectors, same, exposure] |
| renamed_part | crown mesh renamed | 1 | [parts] |
| short_normal | one crown normal at half its length, edited in the file | 1 | [vectors, exposure] |
| info_fan_count | the untouched GLB with a build info that counts one fan more | 1 | [shells, exposure] |
| info_tips | the untouched GLB with a build info that gives a hero fan 2 tips | 1 | [exposure, tips] |
| info_hook | the untouched GLB with a build info that lists a seventh hook | 1 | [exposure, hooks] |
| info_hook_back | the untouched GLB with a build info that gives tier 1 bough 6 PP004's hook | 1 | [exposure, hooks] |
| info_ranges | the untouched GLB with a build info whose backing range starts 40 triangles early | 1 | [exposure, backings] |
| off_centre | trunk moved 0.12 m off the pivot | 1 | [same, trunk, collider, foot, clearance, exposure] |
| fat_trunk | trunk 1.3 times as thick | 1 | [same, collider, clearance, exposure] |
| prong | one sector of the foot run out along the ground | 1 | [same, collider, foot, exposure] |
| floating | trunk lifted 0.10 m | 1 | [axes, same, size, trunk, foot, exposure] |
| head_wood | a bulge of wood at head height | 1 | [same, clearance, exposure] |
| drooped_fans | outer part of the lowest boughs 0.25 m lower | 1 | [same, clearance] |
| wide_crown | crown 1.15 times as wide in x | 1 | [same, size, clearance, footprint, exposure, envelope, backings] |
| narrow_crown | crown at 0.85 of its width | 1 | [same, size, clearance, exposure, envelope, fringe, backings] |
| scaled | whole tree at 0.85 | 1 | [axes, same, size, collider, clearance, envelope, fringe, backings] |
| inside_out | crown's faces reversed | 1 | [same, shells, light, exposure] |
| holes | eight tubes of 5 cm radius bored through the crown | 1 | [same, shells, exposure, fringe, backings, liners] |
| bright | everything half the palette lighter | 1 | [same, light, exposure] |
| linear_palette | palette image stored as linear values | 1 | [same, colours, exposure] |
| palette_texel | one palette texel changed by 4 of 255 in one channel | 1 | [same, colours, exposure] |
| rougher | foliage roughness set to 0.5 in Blender | 1 | [same, exposure] |
| trunk_nudge | one trunk vertex moved 2 mm in Blender | 1 | [same, exposure] |
| renamed_material | bark material renamed | 1 | [parts] |
| merged | wood and foliage joined into one mesh | 1 | [parts] |
| extra_camera | a camera added | 1 | [parts] |
| zero_normal | one crown normal of zero length, edited in the file | 1 | [vectors, exposure] |
| nan_uv | one texture coordinate not a number, edited in the file | 1 | [vectors, exposure] |
| node_scale | the root given a scale of exactly one, edited in the file | 1 | [axes, exposure] |
| trunk_nudge_file | one trunk position moved 2 mm, edited in the file | 1 | [same, exposure] |

`pp005_manifest.py` was run on an untouched copy of the packet and on 17 damaged copies (a missing frame, a missing
close-up, an unnamed file, two parts with the same bytes, no notes, no blend, a frame of the wrong size, a verify
report that is not PASS, a check report of another GLB, a check that fails a rule that is not a declared miss, a
check made against another PP004, a colour comparison of another GLB or without the declared warm share, a frame
missing from the layout, a colour comparison of another render run, a build info with other triangle counts or of
a silhouette trial). The untouched copy wrote both manifests; every damaged copy ended with exit 1 and wrote
neither.

## Open points

1. Trunk in the side and reverse views. In the side view 2.56 % more trunk pixels show than in PP003 (438 px at 225
   px per metre), and 3.82 % of PP003's trunk pixels are newly visible; in the reverse view 0.46 % more (71 px, the
   same as PP004). Both are misses of the declared limits. In the native, composition and low views fewer show than
   in PP003. The side view looks from Godot +X onto fans that the front drop does not reach. Longer tips there failed
   rule fringe, and larger backings formed part of the outline again (trials 5 to 7).
2. Tips. The tips are rounded and short but not tapered. Whether three to five short tips on one palm read as a
   sequence at 112.5 px per metre, and whether the notches read dark enough, is for the native review.
3. Width. The crown is 1.910 m across in x (PP004 2.016, PP003 2.051), 0.010 m inside the envelope rule's lower
   limit of 1.90 m. The short tips reach less far than PP004's fingers.
4. Warm share and light weights. The warm native frame's share over luminance 120 is 12.2 %, the same as PP004's,
   against the declared 12.9 % (PP003 13.9 %, painting 11.4 %). The sky's weight went from 0.50 to 0.42 and the
   key's from 0.50 to 0.56, and the tips the key reaches are lighter and warmer. The left third rose from 27.0 to
   28.1 %; the faces between the tips are darker. Palette, materials and the key's direction are unchanged.
5. Front drop. The camera-facing ends of tiers 1 and 2 hang up to 0.13 m beyond the figure's ring. At play size
   they may read as drooping ends rather than as level sprays. Rule fringe measures 2.32 % (PP004 1.51 %).
6. Tiers. In the close ups the painted pine shows separate tiers with dark bands between them. PP005, like PP004,
   shows overlapping fans with lit tips over the whole cone and no clear dark band between tiers 1 to 4.
7. Not tested in Godot. Every frame here is a Blender render under stand-in lights. Codex measured PP004 in Godot at
   a share over luma 120 of 9.26 %; this packet's warm frames do not predict that number.
8. `pine_pp005.blend` is not byte-reproducible between saves. The GLB is.

## Provenance and licence

Built by the Claude production session with the Blender 3.5.1 script `../scripts/build_pine_pp005.py`, seed 1.
Geometry, bark image and palette are computed by that script; the trunk, the bark image and the palette equal
PP003's. No third-party mesh, texture, scan, generator output or purchased asset is in the file. No paid service
was used and nothing was uploaded anywhere. The approved reference was looked at and measured; no pixel of it is in
the asset. Crops of it appear inside the sheets for comparison; the sheet script reads it from Codex's branch at
run time. Original work made for this project; it carries the repository's terms and no third-party licence.

## Rebuild

From the repo root, with `B` the Blender 3.5.1 binary, `X=art_source/handoff/claude_production/ENV-005/scripts`
and `P=art_source/handoff/claude_production/ENV-005/pine_pp005`. The builder reads PP004's GLB from
`$P/../pine_pp004/` for the clearance it keeps.

    $B -t 1 -b --factory-startup --python-exit-code 1 -P $X/build_pine_pp005.py -- <out> 1
    $B -t 1 -b <out>/pine_pp005.blend --python-exit-code 1 -P $X/export_glb_no_tangents.py -- <out>/pine_pp005.glb
    $B -b --factory-startup --python-exit-code 1 -P $X/verify_prop_no_tangents.py -- <out>/pine_pp005.glb $P/manifest_pp005.json <out>/verify.json
    $B -b --factory-startup --python-exit-code 1 -P $X/check_pp005.py -- <out>/pine_pp005.glb <out>/check.json <out>/pine_pp005_build_info.json $P/../pine_pp003/pine_pp003.glb $P/../pine_pp004/pine_pp004.glb $P/../pine_pp004/pine_pp004_build_info.json
    $B -b --factory-startup --python-exit-code 1 -P $X/render_pine_pp005.py -- <out>/pine_pp005.glb $P/../pine_pp004/pine_pp004.glb <frames> 96
    python3 $X/pp005_colour_compare.py <packet dir> <frames>
    python3 $X/pp005_sheet.py <packet dir> <frames> $P/../pine_pp004
    python3 $X/pp005_manifest.py <packet dir>

The check ends with exit 1 on the delivered GLB because of rule exposure; `pp005_manifest.py` accepts that miss
and the warm share miss, and no other.

## Proposed next action

Codex's native review of PP005 beside PP004 in Godot: the tips and notches at gameplay size, the front drop, the
backings' edge, the lower left spray that replaced the paddle, the left side's warm tips and the share over luma
120, the tier separation, and the trunk in the side and reverse views. I start nothing else on this pine until that review.
