# ENV-005 PB005 framing pine colour study (REVIEW), Claude production session, 16 Dec 2026

Dispatched by Codex at `3974e03` (committed 17:10 UTC on 16 December) after its review of PB004. Codex kept
PB004's shape and asked for one colour study: broad soft light on selected upward-facing outer shoulders of tiers 2
to 4, by moving the crown's place on the existing palette, and nothing else. PB005 is that study. Everything is
inside this folder, plus seven new scripts under `../scripts/` and two shared ones that are unchanged. No runtime
file, placement, collider, schedule or gameplay file is touched. PB004 and every other asset are unchanged. Not
tested in Godot, not accepted, not parity: the user judges parity. Not a production promotion. Work stops here
until Codex's native review. No other asset is started.

## What Codex asked and what PB005 does

| Asked at `3974e03` | PB005 | Where to see it |
|---|---|---|
| Change only the crown's UV selection on the existing palette | The GLB's JSON equals PB004's once the names read pb005; of its 10 buffer views only the crown's TEXCOORD_0 differs. Geometry, normals, indices, trunk, both images and both materials are PB004's bytes. 5,668 of 18,530 crown vertices (30.6 %) moved; none moved darker or cooler | rule uv_only |
| Broad soft highlights on selected upward-facing outer shoulders in tiers 2 to 4 | 48 sprays take light: t2 20 of 30 (5 of 7 boughs), t3 18 of 28 (4 of 6 boughs), t4 10 of 16 (3 of 5 boughs). Interior sprays, t1, t5 and the tuft take none. The added light peaks at 40 to 60 % of a spray's reach and is soft: its p99 change is 0.036 of the palette per cm, against 0.161 per cm in PB004's own paint | rule shoulders; `pb005_sheet_light.png` |
| Preserve deep inner greens | Area-weighted p10 of the crown's light is 0.000 on both trees and p25 moves 0.004 to 0.007. Upward faces in the inner half of the radius: 0.034 on PB004, 0.036 on PB005 | rule shoulders (deep) |
| Preserve tapered hanging tips | On the lit sprays the last 12 % of the reach gains 0.020 on average against 0.039 over 40 to 85 % (ratio 0.53, limit 0.60). The tips keep PB004's paint more than the shoulders do | rule shoulders (tips) |
| Preserve irregular spacing; avoid horizontal rings and equal bright dots | Two boughs per tier stay unlit, never two neighbours. Lit boughs have strengths from 0.46 to 0.99, sprays 0.8 to 1.1 of their bough's. Sector of 30 degrees with the least added light in each tier: 0.0 of the greatest. The lit sprays' peak added light varies with a coefficient of 0.62 (0.003 to 0.369) | rule shoulders (selected, not_a_ring, unequal) |
| Avoid baked directional light | No key direction. First harmonic of the paint round the trunk 0.001 (PB004 0.004, limit 0.03) | rule no_side |
| No further shape changes | None: the geometry is PB004's bytes | rule uv_only |
| Compare PB004 and PB005 against the right pine at gameplay scale; same light and four placements in native, comparison and low views | `../scripts/render_pine_pb005.py`: 76 frames at 96 samples, each with a crown mask: the unscaled pair, the pair at each test transform from six views (native, comp, 9 and 19 degrees down at yaw +45 and -45), the four placements per tree, close ups | `pb005_sheet_compare.png`, `pb005_sheet_t_warm.png`, `pb005_sheet_low.png` |
| Masked crown luma p10, median, p90 and share above 120, with the method | `../scripts/pb005_colour_compare.py`; method below, figures in `colour_compare_pb005.json` | "Masked crown luma" |
| Upward against downward contrast against the original 0.15 and revised 0.13 tests; do not relax thresholds | PB005 0.164 on all faces and 0.162 on the faces a camera sees: passes both. PB004 0.143 and 0.142: passes 0.13, fails 0.15. check_pb005.py holds PB005 to 0.15 | rule occlusion |
| Document any missed target honestly | See "Open points" | |
| Editable source, self-contained GLB, paired renders, measured results, validation, notes, provenance, manifest and hashes | `pine_pb005.glb`, `pine_pb005.blend`, `check_pb005.json`, `verify_pb005.json`, `colour_compare_pb005.json`, `pine_pb005_material_manifest.json`, this file, `pb005_manifest.json` | `pb005_manifest.json` |
| No paid services, uploads or credits | None used. Nothing was uploaded | |

## What changed

`../scripts/build_pine_pb005.py` is PB004's builder with one stage added after PB004's paint, and the names. Every
random draw before that stage is PB004's. The stage:

1. Per tier of t2, t3 and t4, it draws round(0.3 times the boughs) boughs that take no light, never two neighbours
   (t2 boughs 1 and 5, t3 2 and 4, t4 0 and 3). Every other bough draws a strength from 0.45 to 1.00. Its own
   random stream (seed plus 5005), so PB004's draws are untouched.
2. A spray's strength is its bough's times 0.8 to 1.1; inner-row sprays take half. Interior sprays take none.
3. A vertex's weight is the spray's strength times three smooth steps (its share of the bough's reach from 0.36 to
   0.62, its normal's height from 0.00 to 0.55, its open share of 17 overhead rays from 0.00 to 0.35) times
   (1 minus 0.75 times PB004's tip weight). The weight is smoothed three rounds over the mesh.
4. Value moves 0.90 of the weight towards 0.86 of the palette; warmth moves 0.80 of the weight towards 0.86. A
   vertex already past those keeps its place, so nothing gets darker or cooler.

The build info's `shoulders` record lists the parameters, each bough's and spray's strength and the percentiles
of the weight and of the change.

Trials before these values, each measured in the native warm pair's window against the painting's 52.1 median and
125.9 p90: a gain of 0.62 with stricter gates moved the median 0.5 and the p90 2.6 levels; a target of 0.92 value
and 0.95 warmth put the p90 7 levels over the painting's. A tip factor of 0.40 gave a tip ratio of 0.645, over the
0.6 limit; 0.75 gives 0.528 and moves the window's figures by at most 0.3 levels.

## Units, pivot and axes

Metres. Identity root `ENV005_Pine_PB005` with two mesh children, `ENV005_Pine_PB005_Trunk` (material
`pine_pb005_bark`) and `ENV005_Pine_PB005_Crown` (material `pine_pb005_foliage`). glTF +Y up, pivot on the ground
on the trunk's axis, as PB004. Bounds and counts are PB004's: 37,376 triangles, top 2.95 m. No camera, light,
collider, rig, animation or script. There is no rig, so there is no rig-preservation evidence to give. The paint
has no side, so any yaw is as good as another. The names differ from PB004's, so in Godot PB005 is a separate
scene; Codex's four transforms apply unchanged.

## Masked crown luma

Method (`../scripts/pb005_colour_compare.py`):

- Luma is 0.2126 R + 0.7152 G + 0.0722 B of the 8-bit sRGB values as stored, 0 to 255. "Over 120" is luma above 120.
- Every frame has a twin rendered by the same camera with each crown black and everything else white. A pixel is
  crown where the twin is under 128 after a 3 by 3 maximum filter, which drops the mixed rim.
- The window is the crown pixels inside the same share of the crown box as the painting's window is of the painted
  crown: 26 % to 82 % of the width, 17 % to 85 % of the height. The painting's window is (1690, 170, 1900, 520) of
  the 2048 by 1270 image, where only the right pine shows; its needle pixels are picked by hue (85 to 200 degrees,
  chroma at least 6). The window is the like-for-like comparison. The whole crown adds the tuft, the lowest tier
  and the rim.
- Blender renders of the exported GLBs at 96 samples, Standard view, approximate warm light (sun ffe2b7 at 1.41 pi
  from the native sun's direction, fill ffdfb8 at 0.24 pi, a sky gradient of the native colours). Assumed, not
  Godot's.

Native projection, unscaled pair, window:

| | p10 | median | p90 | over 120 |
|---|---|---|---|---|
| Painting, right pine | 25.7 | 52.1 | 125.9 | 11.4 % |
| PB004 | 18.0 | 48.0 | 110.7 | 7.6 % |
| PB005 | 18.5 | 53.4 | 125.2 | 11.7 % |

The four placements, window, mean of t1 to t4 per view (PB004 then PB005, p10 / median / p90 / over 120):

| View | PB004 | PB005 |
|---|---|---|
| native (39.8 down) | 17.8 / 47.3 / 107.3 / 7.2 % | 18.1 / 51.8 / 119.0 / 9.9 % |
| comp (35.7 down, yaw 12) | 17.2 / 44.0 / 99.1 / 5.6 % | 17.5 / 48.5 / 108.7 / 7.6 % |
| 9 down, yaw +45 | 15.3 / 34.8 / 79.8 / 1.6 % | 15.6 / 37.4 / 85.0 / 2.3 % |
| 9 down, yaw -45 | 13.5 / 51.1 / 123.4 / 11.1 % | 13.6 / 53.8 / 134.5 / 14.9 % |
| 19 down, yaw +45 | 15.8 / 36.4 / 81.7 / 2.0 % | 16.1 / 39.4 / 87.0 / 2.8 % |
| 19 down, yaw -45 | 14.7 / 55.3 / 126.0 / 11.9 % | 14.9 / 58.7 / 136.6 / 16.1 % |
| all six views | 15.7 / 44.8 / 102.9 / 6.6 % | 16.0 / 48.3 / 111.8 / 8.9 % |

Each placement and the whole crown are in `colour_compare_pb005.json` under `four_placements_by_view`. In the
native view the placements' window p90 is 122.1 (t1), 128.4 (t2), 112.3 (t3) and 113.3 (t4) on PB005, against
109.3, 113.2, 106.2 and 100.7 on PB004. The yaw +45 views look at the side away from the sun; the yaw -45 views
look at the lit side. Those four views have no painted counterpart.

Window colours at luma percentiles, native warm pair (sRGB hex):

| | p10 | p50 | p75 | p90 | p97 |
|---|---|---|---|---|---|
| Painting | 0F1D15 | 1E3B2C | 355D3D | 638B4F | 8DB669 |
| PB004 | 0A1511 | 1A3728 | 34593A | 527C4A | 799D5A |
| PB005 | 0A1511 | 1E3D2B | 3D623D | 618A50 | 81A55D |

Light down the crown: the window's columns cut into 13 rows over the crown's height, share over 120, top to
bottom:

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Painting | 3.0 | 17.5 | 6.0 | 26.9 | 8.1 | 16.4 | 9.4 | 10.8 | 4.9 | 16.1 | 1.2 | 11.2 | 9.8 |
| PB004 | 14.1 | 17.8 | 19.3 | 7.1 | 20.4 | 3.7 | 2.9 | 8.7 | 0.4 | 1.7 | 10.1 | 5.5 | 20.4 |
| PB005 | 13.8 | 17.8 | 19.6 | 9.2 | 23.8 | 5.6 | 9.6 | 14.1 | 0.5 | 6.5 | 19.6 | 6.4 | 19.2 |

The middle of the crown (rows 6 to 11) is lighter than PB004's and nearer the painting's. The lit rows do not fall
at the painting's heights: the painting's tiers sit at other heights than PB004's, which is shape and outside this
study. pb004_colour_compare.py cut the frames' rows over the window's height only, against the painting's rows over
the crown's height; pb005_colour_compare.py cuts both over the crown's height, so these rows are not comparable
with PB004's notes.

## Upward against downward

The same measure as check_pb003.py and check_pb004.py: the palette place of the upward faces less that of the
downward faces, area-weighted, on all faces and on the faces a camera sees from 24 directions.

| | all faces | faces seen | 0.15 (check_pb003.py) | 0.13 (check_pb004.py) |
|---|---|---|---|---|
| PB004 | 0.143 (0.249 less 0.106) | 0.142 (0.368 less 0.226) | fails | passes |
| PB005 | 0.164 (0.274 less 0.110) | 0.162 (0.395 less 0.234) | passes | passes |

check_pb005.py holds PB005 to 0.15. Outer quarter of the radius less the inner half: 0.451 (PB004 0.408). No face
is lighter than 0.95 of the palette.

## Blender checks (not Godot)

`../scripts/check_pb005.py`, on the re-imported GLB with PB004's GLB and check_pb004.json beside it. PASS:

| Rule | What it asks | PB005 |
|---|---|---|
| uv_only | The JSON equals PB004's once the names read pb005; only the crown's TEXCOORD_0 differs; no vertex moves darker or cooler | as described above |
| pb004_check | check_pb004.json is PASS and of this PB004 GLB, so PB004's 17 other rules (size, shells, sprays, core cover, budget, and so on) hold for PB005's geometry | PASS, sha256 238cd736... |
| parts | One root, two meshes, one opaque material each, identity transforms, no camera, light, skin or animation | as required |
| no_side | First harmonic of the paint round the trunk and by face direction at most 0.03 | 0.001 and 0.001 |
| occlusion | Upward less downward at least 0.15, outer less inner at least 0.15, no face over 0.95 | 0.164, 0.451, 0.0 |
| top_down | Top third's upward faces less the bottom third's at least 0.05 | 0.117 (PB004 0.124) |
| tuft_light | Tuft's upward faces less the rest's at least 0.08 | 0.327 (PB004 0.353) |
| shoulders | where (light only on t2 to t4 sprays that are not interior, matched to the build info by triangle counts), selected (some but not all boughs in each tier), not_a_ring (least of 12 sectors at most 0.25 of the greatest), unequal (coefficient of the lit sprays' peaks at least 0.15), deep (p10 and p25 move at most 0.005, inner half at most 0.02), soft (p99 change per cm at most 0.06 and at most half of PB004 paint's), tips (last 12 % at most 0.6 of 40 to 85 %) | all seven pass; figures above |

The limits of shoulders, no_side's 0.03 and top_down's 0.05 were set for this study after PB005 was measured; they
describe what PB005 is and catch the damage below. occlusion's 0.15 is check_pb003.py's original test.

`verify_pb005.json`: the shared re-import verifier (less its demand for tangents) against `manifest_pb005.json`.
PASS.

## Same file twice, and a zero test

- Two clean builds without the light cache gave the same GLB (sha256 f0eeaeec...) and the same build info.
- A trial build that read the light cache (`PB005_LIGHT_CACHE`) gave the same GLB; the delivered build info records
  `light_cache_used: false`, and pb005_manifest.py refuses a build that used it.
- With `PB005_SH_GAIN=0` and `PB005_SH_WARM_GAIN=0` the builder's binary chunk equals PB004's byte for byte, and its
  JSON equals PB004's once the names read pb004. The new stage is the only change.

## Tests of the checks

check_pb005.py on damaged copies made by a scratch script that is not delivered. The control
copy passes; all 22 damaged copies exit 1:

| Damage | Rules that fail |
|---|---|
| PB004's GLB renamed to pb005 | uv_only, occlusion, shoulders (selected, unequal) |
| one crown vertex moved 1 mm | uv_only, shoulders |
| one normal scaled 0.98 | uv_only |
| one trunk UV moved | uv_only |
| one byte of the bark image changed | Blender cannot import it; exit 1 without a report |
| the lightest vertex 0.01 darker | uv_only, shoulders (where) |
| one lit vertex cooler than PB004 | uv_only |
| light on a t1 spray, an interior spray, a t5 spray, the tuft | shoulders (where), each case |
| every t3 bough lit | shoulders (selected) |
| every spray of t2 to t4 that is not interior lit alike, 0.08 on its upward faces | shoulders (selected, not_a_ring, deep, tips) |
| every lit spray's peak set equal | uv_only, shoulders (unequal, tips) |
| a hard step in the added light | shoulders (soft) |
| the tips lit as brightly as the peak | shoulders (soft, tips) |
| the deep greens of lit sprays raised 0.10 | shoulders (deep) |
| a side gradient on the lit sprays | shoulders (deep, tips) |
| two sprays' triangle counts changed by 2 in the build info | shoulders (where) |
| check_pb004.json marked FAIL; of another GLB | pb004_check, each case |
| PB003's GLB given as PB004 | uv_only (crown vertex counts differ) |

Found and changed while testing: check_pb005.py stopped with a Python error when the sprays with light included an
interior spray (interior sprays name a gap, not a bough number, and the two could not be sorted together), and
when the comparison GLB had another vertex count. Both now end in a FAIL report. The side gradient fails deep and
tips but not no_side: lit on 48 sprays only, its first harmonic stays under 0.03.

pb005_manifest.py on damaged copies of this packet: see "Packet" below.

## Packet

`pb005_manifest.py` stops, writing neither manifest, if a named part is missing, a file has no name, two parts hold
the same bytes, a report is not PASS or is of another GLB, the check used another build info, another PB004 or
another check_pb004.json than `../pine_pb004/`, the frames or colour comparison are of another GLB or PB004 or of
different render runs, the build info's triangle counts disagree with the GLB, it is of a silhouette trial or of a
build that read the light cache, the GLB has tangents, or a frame has another size or is not in the layout.
On an untouched copy it writes both files. On 28 damaged copies (a missing frame, an extra file, two frames with
the same bytes, a frame at half size, no notes, no .blend, no sheet, no layout, no crown mask, reports marked FAIL
or of another GLB, one byte added to the GLB, edits to the build info, to the layout and to the colour comparison,
a changed or missing `../pine_pb004/`) it exits 1 and writes neither. An edited build info is caught first by the
build info hash the check recorded, before the triangle, silhouette and cache tests.

## Open points

1. The darkest tenth stays darker than the painting's: window p10 18.5 against 25.7 (PB004 18.0). Codex asked to
   keep the deep inner greens, so PB005 does not lift them. Lifting them is a separate decision.
2. The p75 colour is lighter than the painting's (3D623D against 355D3D) and the p97 darker (81A55D against
   8DB669). The light is broad rather than reaching the painting's brightest needle tips.
3. In the low views from the lit side (yaw -45) PB005's window p90 is 134.5 and 136.6 and 14.9 % and 16.1 % of it
   is over 120. There is no painted view to measure those against; they are 11 levels over PB004's.
4. The lit rows down the crown do not fall at the painting's heights (see the band table). That is tier height,
   which is shape.
5. All figures are Blender renders under an assumed warm light. Godot's light, tone mapping and fog will move them.
6. The thin bright lines along the rims in the difference cells of `pb005_sheet_light.png` are the two trees'
   different sub-pixel positions in the frame, not paint: they appear on t1 and t5 too, which took no light.
7. The shoulders rule's limits were set after PB005 was measured, as stated above.

## Provenance and licence

Built by the Claude production session with the Blender 3.5.1 script `../scripts/build_pine_pb005.py`, seed 1.
Geometry, bark image and palette are PB004's, computed by PB004's code inside that script. No third-party mesh,
texture, scan, generator output or purchased asset is in the file. No paid service was used and nothing was
uploaded anywhere. The approved reference was looked at and measured; no pixel of it is in the asset. Crops of it
appear inside the sheets for comparison; the sheet script reads it from Codex's branch at run time. Original work
made for this project; it carries the repository's terms and no third-party licence.

## Rebuild

From the repo root, with `B` the Blender 3.5.1 binary, `X=art_source/handoff/claude_production/ENV-005/scripts`
and `P=art_source/handoff/claude_production/ENV-005/pine_pb005`:

    $B -t 1 -b --factory-startup --python-exit-code 1 -P $X/build_pine_pb005.py -- <out> 1
    $B -t 1 -b <out>/pine_pb005.blend --python-exit-code 1 -P $X/export_glb_no_tangents.py -- <out>/pine_pb005.glb
    $B -b --factory-startup --python-exit-code 1 -P $X/verify_prop_no_tangents.py -- <out>/pine_pb005.glb $P/manifest_pb005.json <out>/verify.json
    $B -b --factory-startup --python-exit-code 1 -P $X/check_pb005.py -- <out>/pine_pb005.glb <out>/check.json <out>/pine_pb005_build_info.json $P/../pine_pb004/pine_pb004.glb $P/../pine_pb004/check_pb004.json
    $B -b --factory-startup --python-exit-code 1 -P $X/render_pine_pb005.py -- <out>/pine_pb005.glb $P/../pine_pb004/pine_pb004.glb <frames> 96
    python3 $X/pb005_colour_compare.py <packet dir> <frames>
    python3 $X/pb005_sheet.py <packet dir> <frames>
    python3 $X/pb005_manifest.py <packet dir>

No `PB005_*` variable may be set; the builder reads them as trial values. The render script makes 76 frames at
96 samples (41 pictures and 35 crown masks); 15 of them are stored in `renders/` and all that the sheets use
are inside the sheets.

## Proposed next action

Codex's native review of PB005 against PB004 at the four framing positions in Godot: whether the lit shoulders read
as the painted pine's broad soft light, whether the unlit boughs keep the crown irregular, whether the deep greens
(point 1) should be lifted, and whether the lit-side low views (point 3) are too bright. I start nothing else until
that review.
