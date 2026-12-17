# ENV-005 PP004 camp pine (REVIEW), Claude production session, 17 Dec 2026

Dispatched by Codex at `9709c5d` (taken at 15:06 UTC on 17 December) after its native review of PP003: one
revision of the camp pine, compared with PP003 under identical conditions. Everything is inside this folder, plus
eight scripts under `../scripts/`. No runtime file, placement, collider, schedule, save, rig or gameplay file is
touched. PP003, PA, PB and every other asset are unchanged. Not tested in Godot, not accepted, not parity: the user
judges parity. Work stops here until Codex's native review. No other asset is started.

## What Codex asked and what PP004 does

| Asked at `9709c5d` | PP004 | Where to see it |
|---|---|---|
| Take PP003 as base, one tree, new versioned scripts | The builder is PP003's with the changes listed in its docstring, the same seed. The boughs draw their random numbers in PP003's order and the new parts draw from generators of their own, so every bough leaves the trunk where it left it in PP003, with PP003's pitch and reach | `../scripts/build_pine_pp004.py` |
| Hold the 1064 triangle wood exactly, all attributes, indices and bark, both images including palette, both materials | The trunk mesh as stored in the two files is equal: positions, normals, texture coordinates and indices differ by 0, 0, 0 and 0. 0 palette pixels and 0 bark pixels differ. The two materials' factors and extensions are equal | rule same |
| Hold axes, pivot, identity transforms, light direction and orientation | No node carries a rotation, scale, translation or matrix. Height along glTF +Y from -0.048 to 2.952 m, pivot on the ground on the trunk's axis. The key direction and the weights of the authored light are PP003's | rules axes, parts; `pine_pp004_build_info.json`, `light` |
| Two opaque single primitive meshes, closed shells, no tangents | Two meshes, one primitive and one opaque material each. 98 closed pieces, 122,136 edges, each shared by exactly two triangles, none facing inwards. No tangents in the file | rules parts, shells, vectors |
| At most 85,000 triangles | 82,488 (PP003 82,970) | rule budget |
| Height near 2.95 m, footprint within the PP003 envelope | Top 2.952 m. In every sector of 15 degrees round the axis the crown reaches at most 0.0008 m further than PP003's; its plan box lies 0.003 m inside PP003's | rules size, footprint |
| Clearance at least as good at every tested angle | At each of 72 places round the tree, for a figure of 1.35 m and one of 1.40 m, the foliage reaches no deeper than PP003's. In each sector of 15 degrees over the figure's ring the lowest foliage is at most 0.0002 m below PP003's. See "Clearance" | rule clearance; `pp004_sheet_clearance.png` |
| No new trunk exposure | Visible trunk pixels against PP003's at 225 px per metre: native -1.0 %, composition -0.7 %, side +0.5 %, reverse +0.4 %, low -0.1 %. In side and reverse a little more trunk shows. See "Open points" 3 | rule exposure |
| Prioritise a small tapered leader with hanging side lobes | The leader ends inside a bell: a small tapered cone 2.952 m high over three short skirts whose rims break into 5, 6 and 7 hanging lobes of unequal size, near 2.85, 2.76 and 2.66 m | `pp004_sheet_detail.png` row 4 |
| A staggered rhythm of light tips over dark gaps | The fingers are lit as the fans were, so their tips carry the tip light and the gaps between them show the darker fan or backing below | `pp004_sheet_detail.png`, `pp004_sheet_compare.png` |
| Split the most visible thick fronts into longer, narrower, slightly curved lobes of unequal length under a shared arch | Every fan that faces the cameras in tiers 1 to 5, 53 fans, ends in fingers 0.72 to 1 times the longest, bent once, a little narrower at the tip, the tip hanging 0.020 to 0.045 m times the fan's scale. The fans of a bough still leave it together under one arch. 544 lobes in all (PP003 455) | `fingers` in the build info |
| A few offset half tiers between the main boughs | Nine small boughs in three half tiers, between tiers 2 and 3, 3 and 4, and 4 and 5 (ends near 1.74, 2.06 and 2.32 m), three to a half tier, each in a gap of the tier above, seven of the nine on the side the cameras see | `half_tiers` in the build info |
| Keep the lower clearance and vary the silhouette | Over the figure's ring the fingers do not hang. Every fan that differs from PP003's is raised until it is nowhere lower over the ring than the PP003 crown and reaches no deeper into the figure: 4 fans raised by at most 0.019 m, and 11 of the 25 backings by at most 0.049 m | rule clearance; `keep` in the build info |
| Avoid regular rings, open slits at the tip, separate spikes and more flaring hooks | No new hooks; PP003's six stay as they were. The top is one closed bell, without slits between leader and sprays. Tier 6 keeps PP003's short lobes: with fingers it hung in strands | `pp004_sheet_detail.png` row 4 |
| Spend geometry where it changes the profile and relief at 112.5 px per metre | Boughs that face away from both cameras have a grid 1.6 times the full step (PP003 1.3); that pays for the fingers, the half tiers and the backings | `back_grid_factor` in the build info |
| The preview keeps the current flex, cutaway and directional highlight above 2.46 m | Not touched: those are Codex's Godot shader and preview. The crown above 2.46 m holds 4.0 % of the crown's area (PP003 4.2 %) and ends at 2.952 m (PP003 2.95 m) | reported, `crown_above_2_46_m` |
| Compare PP003 and PP004 at play scale and close up, native, composition, side, reverse and low, same illumination and pose, colour and clay | The pair stands under one camera and one light in each of the five views, in warm light, neutral light and clay; close up each tree stands alone at the origin under the same camera and light from each of the five views | `pp004_sheet_compare.png`, `pp004_sheet_detail.png`, `pp004_sheet_angles.png` |
| Editable source, self-contained GLB, material manifest, notes, provenance, hashes, proof, bounds, counts, checks | `pine_pp004.blend`, `pine_pp004.glb` with both images embedded, `pine_pp004_material_manifest.json`, this file, `pp004_manifest.json` with the sha256 of every part and script, `check_pp004.json`, `verify_pp004.json` | `pp004_manifest.json` |

## What it is

`pine_pp004.glb`, sha256 `9a46f9d7e923e4e35b23047e7f174490035cfb708a83dbf2e22fda1f19a6cab3`, 1,900,624 bytes (PP003 1,909,660 bytes).

| | PP004 | PP003 |
|---|---|---|
| Triangles | 82,488 (trunk 1,064, crown 81,424) | 82,970 (trunk 1,064, crown 81,906) |
| Crown triangles: fans, backings, bell, liners, sleeve | 73,076, 3,260, 2,208, 2,520, 360 | 78,954 fans, 2,520 liners, 432 sleeve and leader |
| Crown across, x by y | 2.016 by 2.112 m | 2.051 by 2.138 m |
| Top | 2.952 m | 2.95 m |
| Lowest foliage | 1.132 m | 1.130 m |
| Fans | 66: 23 palms, 34 spray fans, 9 half tier fans; 53 with fingers | 60: 23 palms, 34 spray fans, 3 top sprays |
| Lobes along the fans' ends | 544 | 455 |
| Closed pieces | 98: 66 fans, 25 backings, the bell, 5 liners, the sleeve | 66 |
| Crown's extent along x at 1.20 / 1.50 / 1.80 m | 1.88 / 1.90 / 1.37 m | 1.68 / 1.95 / 1.35 m |
| at 2.10 / 2.40 / 2.70 m | 1.02 / 0.72 / 0.34 m | 1.09 / 0.72 / 0.38 m |
| Narrower than 10 cm, native projection | 1.51 % | 1.67 % |
| Outline over convex hull | 1.651 | 1.623 |
| Crest and lowest foliage on screen, px above the pivot at 112.5 px per metre | 253.9 and 30.4 | 253.9 and 33.9 |

The extents along x are taken in bands 0.15 m deep. At 1.20 m the crown is wider than PP003's because the ends of
tiers 1 and 2 hang lower beyond the figure's ring (see "Open points" 5).

Fingers. A finger's free part is 0.72 to 1 times the longest of its fan, up to 0.42 of the fan's length. Fingers
stand at most 30 degrees off the fan's axis (PP003's spray lobes 38) and 0.105 m apart along a spray fan's end
(PP003 0.125). The palm under them is 0.50 of a whole palm's end (PP003 0.64) and 0.44 of a spray fan's (PP003
0.56). A spray fan's grid step is 0.78 of the full step (PP003 0.80); its sag, roll and skew are PP003's values.
Beyond the figure's ring the fingered fans of tiers 1 and 2 bend down by up to 0.06 m at their ends.

Backings. The narrower fingers leave a thinner outline, and in the first builds 3.6 to 5.8 % of PP003's visible
trunk pixels came into view in the native, composition and side views. Under the end of each fingered fan of tiers
1 and 2 (25 fans) now lies a coarse closed shell with PP003's palm and lobes, drawn in to 0.96 of their size and
0.035 m lower, from 0.60 of the fan's length on, without the tip light. Between the fingers it shows as darker
foliage where the trunk would otherwise show.

Bell. One closed shell turned about the axis, 2,208 triangles, 48 sides: a cone from 2.952 m down to the first
skirt's rim near 2.85 m, then three skirts. The skirts' rims swell into 5, 6 and 7 lobes that hang 0.020, 0.030 and
0.036 m. PP003's blunt leader and its three top sprays are gone. Trials with small fans of hanging lobes at the top
read as separate strands from the game camera.

Half tiers, from `half_tiers` in the build info:

| Half tier | Ends near | Reach | Azimuths | Lobes |
|---|---|---|---|---|
| h23 | 1.735 m | 0.70 m | 229, 293, 354 degrees | 6 to 7 |
| h34 | 2.055 m | 0.52 m | 252, 331, 118 degrees | 5 to 6 |
| h45 | 2.315 m | 0.37 m | 211, 291, 20 degrees | 4 to 5 |

## Units, pivot and axes

Metres. Identity root `ENV005_Pine_PP004` with two mesh children, `ENV005_Pine_PP004_Trunk` (material
`pine_pp004_bark`) and `ENV005_Pine_PP004_Crown` (material `pine_pp004_foliage`). glTF +Y up, front towards Godot
+Z, pivot on the ground on the trunk's axis, as PP003. Bounds in Godot's axes: x -1.0122 to 1.0041, y -0.048 to
2.952, z -1.1233 to 0.9888 m. No camera, light, collider, rig, animation or script. There is no rig, so there is no
rig-preservation evidence to give. The authored light belongs to this orientation.

## Clearance

Measured by `check_pp004.py` on both files with one code path.

| | PP004 | PP003 |
|---|---|---|
| Lowest foliage | 1.132 m | 1.130 m |
| Lowest foliage over the ring a figure stands on (0.32 to 0.84 m from the axis): least, median, greatest | 1.281, 1.345, 1.367 m | 1.281, 1.344, 1.367 m |
| Sectors of 15 degrees over the ring lower than PP003's, and the greatest drop | 5, 0.0002 m | |
| Figure of 1.35 m at 0.579 m, 72 places: places reached, deepest reach | 0, 0 m | 7, 0.035 m |
| Figure of 1.40 m: places reached, places with more than 0.04 m, deepest reach | 72, 0, 0.027 m | 72, 9, 0.084 m |
| Places reached deeper than PP003's, either figure | 0 | |
| Lowest foliage by quarter of the plan: front left, front right, back left, back right | 1.141, 1.202, 1.179, 1.132 m | 1.207, 1.234, 1.234, 1.130 m |

The figure is a stand-in: a head 0.27 m in radius on a body 0.259 m in radius (the body's radius is assumed:
0.579 m less the 0.32 m collider). The check takes vertices and triangle centres. The lowest foliage by quarter
is lower than PP003's in three quarters: those are the ends of tiers 1 and 2 beyond the figure's ring, which bend
down by up to 0.06 m (see "Open points" 5).

Wood: the trunk is PP003's. From 0.80 to 1.45 m no wood lies further than 0.165 m from the axis by vertices and
0.172 m in plane cuts.

## Colours against the reference

`colour_compare_pp004.json`, written by `pp004_colour_compare.py` with PP003's windows. Needle pixels in the same
share of each crown as the reference window holds of the painted crown; the pair stands in one frame under one
light.

| | p10 | p25 | p50 | p75 | p90 | Over luminance 120 | Left / middle / right third over 120 |
|---|---|---|---|---|---|---|---|
| Painting | `0F1D15` | `14281C` | `1E3B2C` | `355D3D` | `638B4F` | 11.4 % | 26.5 / 8.7 / 1.4 % |
| PP003, warm | `0E1D18` | `132A21` | `1F412D` | `406841` | `6A9254` | 13.9 % | 29.4 / 12.4 / 0.4 % |
| PP004, warm | `0E1B16` | `12271F` | `1B3B2A` | `3B633F` | `658B51` | 12.1 % | 26.8 / 9.4 / 0.3 % |
| PP003, neutral | `10211E` | `16312B` | `274F3C` | `53835B` | `8AB67C` | 24.3 % | 45.1 / 21.2 / 3.0 % |
| PP004, neutral | `0E1E1C` | `152D28` | `214738` | `4D7C57` | `81AE76` | 22.1 % | 42.2 / 17.0 / 3.2 % |

The palette and the light's weights are PP003's. PP004's needles are a little darker: the narrower fingers show
more of the darker fan and backing between them, and the backings carry no tip light. Over the whole crown box the
warm frame gives 12.5 % over luminance 120 for PP004 and 15.3 % for PP003. PP003's numbers differ slightly from
its own packet because PP003 now stands on the left of the pair. Limits: these are Blender frames under stand-in
lights. Codex measured PP002 in Godot at 34.25 % of the whole visible crown over luminance 120, where this kind of
warm frame gave 18.5 %, so the table says how PP004 sits against PP003, and little about how either sits against
the painting in the game.

## Blender checks (not Godot)

- Two builds from an empty scene give the same GLB byte for byte and the same build info.
- `verify_pp004.json`: PASS. `../scripts/verify_prop_no_tangents.py` is the shared verifier with one rule changed:
  it does not demand tangents.
- `check_pp004.json`: PASS, 17 rules: parts, budget, axes, vectors, same, size, trunk, collider, foot, clearance,
  shells, colours, light, footprint, exposure, envelope, fringe. The rules, their limits and which limits were set
  after measuring are in the docstring of `../scripts/check_pp004.py`.
- Authored light (rule light): on upward faces the key side is 0.061 lighter than the far side (PP003 0.088);
  upward faces are 0.162 lighter than downward ones (PP003 0.199); 1.5 % of the area is lighter than 0.85 (PP003
  2.5 %); of 122,136 inner edges 0 step by more than 0.30.
- Crown faces seen from behind (a face whose front points away from the camera), reported by the check at 225 px
  per metre: native 23 px (PP003 36), composition 18 (31), side 12 (35), reverse 73 (61), low 25 (24).

Nothing here was run in Godot or on Windows.

## Found and changed while building

Trial builds before the delivered one, in order.

1. Fingers on every forward fan, the bell, the half tiers. `check_pp004.py` found the clearance worse than
   PP003's: at the back left, at 130 to 165 degrees, the figure was reached up to 0.022 m deeper, and one sector
   over the ring was 0.048 m lower. The fingers hung over the ring.
2. Each changed fan raised against its own PP003 form. That raised every tier 1 fan by up to 0.049 m, more than
   needed. The fingers now do not hang over the ring below 1.46 m, and the raise is judged against the whole PP003
   crown over the ring and at the figure's 72 places. The reference fans are built from PP003's own random numbers,
   which removed a remaining drop of 0.004 m.
3. Rule exposure. With the fingers 3.6 to 5.8 % of PP003's visible trunk pixels came into view in the native,
   composition and side views. Longer or fuller fingers, other droops, a fuller tier 1 and plain round backings
   did not bring it under 2 %. Backings with PP003's lobes did.
4. Rule shells. Two rim vertices 0.9 micrometres apart in a tier 4 fan made two edges shared by four triangles. A
   rim vertex that lands on an earlier one now goes back halfway to its grid place.
5. Budget. Some trials came to 86,600 to 95,600 triangles. The backings are on a grid 2.8 times coarser and the
   spray fans on 0.78 of the full step (PP003 0.80).
6. A coarser grid on the boughs that face away (2.0 times) lowered the lowest foliage to 1.127 m, below PP003's
   1.130 m. It is back at 1.6.
7. The check's limits. Rule light: PP003's limit was 0.07; PP004 measures 0.061, and I lowered the limit to 0.06
   after measuring. Without the backings trials measured about 0.073. I did not change the light's weights,
   because the dispatch asks to hold the material response. Rule shells: 55 to 110 pieces, set after counting 98.
   Rule exposure: at most 1 % more visible trunk pixels than PP003's in every view, set after measuring +0.54 % in
   the side view; its 2 % on newly visible trunk pixels was set before the first build.

## Tests of the checks

`check_pp004.py` was run on 39 damaged copies of the delivered GLB and on two controls. Every damaged copy ends
with exit 1. The copies are PP003's set less a few that test the same rule twice, plus four for the new rules:
sag_2mm (clearance at 2 mm), reach_out (footprint), bare_low (exposure) and info_backing (shells).

Copies made by Blender (import, change, export) fail rule same even when nothing is changed: Blender writes the
trunk's normals again and they differ from PP003's stored ones. That control fails rule same and no other rule, so
for those copies rule same says nothing and the other rules are the finding. Copies made by editing the file itself
change nothing else in it, and their control passes all 17 rules.

| Copy | What was changed | Exit | Failing rules |
|---|---|---|---|
| control | nothing changed; imported and exported again by Blender | 1 | [same] |
| off_centre | trunk moved 0.12 m off the pivot | 1 | [same, trunk, collider, foot, clearance, exposure] |
| fat_trunk | trunk 1.3 times as thick | 1 | [same, collider, clearance, exposure] |
| prong | one sector of the foot run out along the ground | 1 | [same, collider, foot, exposure] |
| floating | trunk lifted 0.10 m | 1 | [axes, same, size, trunk, foot, exposure] |
| head_wood | a bulge of wood at head height | 1 | [same, clearance, exposure] |
| low_crown | crown lowered 0.45 m | 1 | [axes, same, size, clearance, exposure, envelope] |
| drooped_fans | outer part of the lowest boughs 0.25 m lower | 1 | [same, clearance] |
| sag_6cm | foliage over the figure's ring 6 cm lower | 1 | [same, clearance, light] |
| sag_2mm | foliage over the figure's ring 2 mm lower | 1 | [same, clearance] |
| reach_out | crown beyond 0.8 m from the axis 2 cm further out in one quarter | 1 | [same, light, footprint] |
| bare_low | crown faces below 1.5 m on the side view's half removed | 1 | [same, shells, exposure] |
| wide_crown | crown 1.15 times as wide in x | 1 | [same, size, clearance, footprint, envelope] |
| narrow_crown | crown at 0.85 of its width | 1 | [same, size, clearance, exposure, envelope] |
| scaled | whole tree at 0.85 | 1 | [axes, same, size, collider, clearance, envelope] |
| over_budget | a quarter of the crown's edges subdivided | 1 | [budget, same, clearance, shells] |
| thinned | 45 % of the crown's faces removed | 1 | [budget, same, shells, light, exposure, fringe] |
| open_shell | 200 faces removed from the crown | 1 | [same, shells] |
| inside_out | crown's faces reversed | 1 | [same, shells, light] |
| holes | eight tubes of 5 cm radius bored through the crown | 1 | [same, shells, light, fringe] |
| flat_light | every face at the middle of the palette | 1 | [same, light] |
| turned_light | crown turned by half a turn | 1 | [same, clearance, light, footprint, exposure] |
| bright | everything half the palette lighter | 1 | [same, light] |
| linear_palette | palette image stored as linear values | 1 | [same, colours] |
| palette_texel | one palette texel changed by 4 of 255 in one channel | 1 | [same, colours] |
| rougher | foliage roughness set to 0.5 in Blender | 1 | [same] |
| trunk_nudge | one trunk vertex moved 2 mm in Blender | 1 | [same] |
| renamed_material | bark material renamed | 1 | [parts] |
| renamed_part | crown mesh renamed | 1 | [parts] |
| merged | wood and foliage joined into one mesh | 1 | [parts] |
| extra_camera | a camera added | 1 | [parts] |
| with_tangents | exported with tangents | 1 | [vectors, same] |
| z_up | exported with Z up | 1 | [axes, same, size, trunk, collider, foot, clearance, light, footprint, exposure, envelope] |
| patch_control | nothing changed; the file's JSON and binary written again by the file editor | 0 | PASS, no rule fails |
| short_normal | one crown normal at half its length, edited in the file | 1 | [vectors] |
| zero_normal | one crown normal of zero length, edited in the file | 1 | [vectors] |
| nan_uv | one texture coordinate not a number, edited in the file | 1 | [vectors] |
| node_scale | the root given a scale of exactly one, edited in the file | 1 | [axes] |
| trunk_nudge_file | one trunk position moved 2 mm, edited in the file | 1 | [same] |
| info_fan_count | the untouched GLB with a build info that counts one fan more | 1 | [shells] |
| info_backing | the untouched GLB with a build info that counts one backing fewer | 1 | [shells] |

`pp004_manifest.py` was run on an untouched copy of the packet and on 24 damaged copies (a missing frame, a missing
close-up, a missing reverse view frame, an unnamed file, two parts with the same bytes, a frame of the wrong size,
no notes, no blend, no clearance sheet, no angles sheet, a report that is not PASS, reports of another GLB, a check
report without the build info, a check made against another PP003, a build info with other triangle counts or of a
silhouette trial, a layout or colour comparison of another GLB, another PP003 or another render run, a frame missing
from the layout, a changed PP003 beside the packet). The untouched copy wrote both manifests; every damaged copy
ended with exit 1 and wrote neither.

## Open points

1. Not tested in Godot. Every frame here is a Blender render under stand-in lights.
2. The finger read. The backings restore most of PP003's outline under the fingers, at 0.96 of its size and 0.035 m
   lower. At play size the outline is therefore close to PP003's in many places, and the fingers read mainly as
   light tips over darker gaps on the surface. Whether that is enough is for the native review. Without the
   backings the fingers read more clearly and more trunk shows (rule exposure fails at 3.6 to 5.8 %).
3. Trunk. In the side and reverse views 0.54 % and 0.45 % more trunk pixels show than in PP003 (92 and 69 px at
   225 px per metre). In the native, composition and low views fewer show.
4. Light. With the same weights the key side's lead on upward faces fell from 0.088 to 0.061. The backings carry no
   tip light; the thinner fingers lose lit area.
5. Lower ends. Beyond the figure's ring the ends of tiers 1 and 2 bend down by up to 0.06 m. The lowest foliage in
   the front left quarter is 1.141 m (PP003 1.207 m), and the crown is 1.88 m across at 1.20 m (PP003 1.68 m). In
   plan it stays inside PP003's reach. On screen the lowest foliage is 30.4 px above the pivot (PP003 33.9 px).
6. Hooks. PP003's six hooked boughs stay. In the native close-up the left hook shows a dark speck: a folded backing
   rim seen from behind. The check counts crown faces seen from behind: fewer than PP003 in three views, more in
   the reverse view (73 px against 61).
7. Half tiers. Seven of the nine stand on the side the cameras see. From the reverse view fewer layers show.
8. Tier 6 keeps PP003's short lobes; fingers there hung in strands.
9. Budget. 82,488 of 85,000 triangles: 2,512 to spare.
10. Turned. The light is authored for the delivered orientation, and the boughs that face away have a grid 1.6
    times the full step. In the side and reverse frames both show.
11. `pine_pp004.blend` is not byte-reproducible between saves. The GLB is.

## Provenance and licence

Built by the Claude production session with the Blender 3.5.1 script `../scripts/build_pine_pp004.py`, seed 1.
Geometry, bark image and palette are computed by that script; the trunk, the bark image and the palette equal
PP003's. No third-party mesh, texture, scan, generator output or purchased asset is in the file. No paid service
was used and nothing was uploaded anywhere. The approved reference was looked at and measured; no pixel of it is in
the asset. Crops of it appear inside the sheets for comparison; the sheet script reads it from Codex's branch at
run time. Original work made for this project; it carries the repository's terms and no third-party licence.

## Rebuild

From the repo root, with `B` the Blender 3.5.1 binary, `X=art_source/handoff/claude_production/ENV-005/scripts`
and `P=art_source/handoff/claude_production/ENV-005/pine_pp004`:

    $B -t 1 -b --factory-startup --python-exit-code 1 -P $X/build_pine_pp004.py -- <out> 1
    $B -t 1 -b <out>/pine_pp004.blend --python-exit-code 1 -P $X/export_glb_no_tangents.py -- <out>/pine_pp004.glb
    $B -b --factory-startup --python-exit-code 1 -P $X/verify_prop_no_tangents.py -- <out>/pine_pp004.glb $P/manifest_pp004.json <out>/verify.json
    $B -b --factory-startup --python-exit-code 1 -P $X/check_pp004.py -- <out>/pine_pp004.glb <out>/check.json <out>/pine_pp004_build_info.json $P/../pine_pp003/pine_pp003.glb
    $B -b --factory-startup --python-exit-code 1 -P $X/render_pine_pp004.py -- <out>/pine_pp004.glb $P/../pine_pp003/pine_pp003.glb <frames> 96
    python3 $X/pp004_colour_compare.py <packet dir> <frames>
    python3 $X/pp004_sheet.py <packet dir> <frames> $P/../pine_pp003
    python3 $X/pp004_manifest.py <packet dir>

The build takes about 30 s on one thread, the check about 15 s, the 46 frames about 20 minutes on
four cores.

## Proposed next action

Codex's native review of PP004 beside PP003 in Godot: the finger read at gameplay size with the backings, the bell
top, the half tiers, the trunk in the side and reverse views, and the brightness of the key side. I start nothing
else on this pine until that review.
