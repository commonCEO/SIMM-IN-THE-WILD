# ENV-003 B005 foreground birch (REVIEW), Claude production session, 12 Dec 2026

Dispatched by Codex at `7366533` (committed 10:10 UTC on 12 December, taken at 11:07 UTC): one compact, twin-trunk
birch for the primary foreground birch slot, as a source REVIEW candidate. The reason Codex gave: the key scene gap
is visible pale branching between distinct hanging groups. Everything is inside this folder, plus five new scripts
under `../scripts/`. No runtime file, layout, collider or gameplay file is touched. B004 and the background birches
are unchanged. Not tested in Godot, not accepted, not parity: the user judges parity. Work stops here until Codex's
native review. No B006 and no other asset is started.

## What it is

A birch built at the size the approved reference shows beside the player: 2.94 m tall, 2.45 m wide, two ivory
trunks that stand 0.27 m apart at the ground and lean apart in a V, nine pale branches that split out of the trunks,
and ten separate leaf masses. It is a rebuild, not a scaled B004. B004 is 5.01 m tall with one trunk.

| File | What |
|---|---|
| `birch_b005.glb` | the asset, glTF binary, 2,134,440 bytes, both images embedded. sha256 `4929e603f4e5e84fb6ec6677fbb109d63f605a05e1cdd9f4034c4bc205517962` |
| `birch_b005.blend` | editable source as the builder saved it |
| `birch_b005_build_info.json` | the builder's counts and parameters, mass by mass |
| `manifest_b005.json` | input of `verify_prop.py`: root, parts, materials, triangle limit |
| `verify_b005.json` | `verify_prop.py` report on the re-imported GLB, PASS |
| `check_b005.json` | `check_b005.py` report on the re-imported GLB, PASS on seven rules |
| `coverage/` | `birch_cover_pass.py` report and three ID maps: how much of the visible foliage is leaf, bare core or hole |
| `birch_b005_material_manifest.json` | materials, images, counts, bounds, provenance and licence |
| `b005_manifest.json` | every part of the packet with its role, size and sha256, and the eight scripts with their hashes |
| `b005_sheet_views.png` | comparison sheet: the reference birch beside B005 in both review views, clay and colour, at 212 px per metre |
| `b005_sheet_gameplay.png` | gameplay size: the reference beside B004 and B005 under one camera at 112.5 px per metre |
| `b005_sheet_bark.png` | bark: reference trunks, delivered bark, UV checker, the bark tile |
| `renders/` | 13 frames and `b005_frame_layout.json` |

The five essential frames are `renders/b005_color_close.png`, `renders/b005_clay_close.png`,
`renders/b005_color_low.png`, `renders/b005_clay_low.png` and `b005_sheet_views.png`.

## Units, pivot and axes

- Metres at scale 1. The tree is built at its final size, so it is meant to be placed without a fit factor.
- glTF +Y up. The front faces Godot +Z (Blender -Y). The two feet stand side by side along X.
- Root `ENV003_Birch_B005` is an identity empty at the origin with two mesh children,
  `ENV003_Birch_B005_Trunk` (material `birch_bark`) and `ENV003_Birch_B005_Foliage` (material `birch_foliage`).
- The pivot is on the ground midway between the two feet. The feet are at X -0.136 m and +0.136 m.
- Bounds in Godot axes: X -1.154 to +1.295 m, Y -0.020 to +2.941 m, Z -1.324 to +0.559 m. The roots are cut 2 cm
  below the ground plane.
- No camera, light, collider, rig, action or script is in the file. Nothing is animated.

## What is in the tree

**Trunks.** Two trunks with their own feet and three low roots each. Measured on the mesh at 0.4 m the right trunk
is 0.261 m wide and the left 0.208 m (ratio 1.25). The reference measures about 0.27 m and 0.20 m at knee height.
Air between the trunks is 0.053 m at 0.25 m, 0.088 m at 0.4 m and 0.262 m at 1.0 m. The left trunk ends at 2.37 m
and the right at 2.54 m, both inside a mass.

**Branches.** Nine main branches are part of the skinned trunk mesh, so each splits out of its trunk. The first
leave at 1.15 m (reference: about 1.2 m), the next at 1.50 m, the top forks at 1.80 m and 1.85 m (reference: about
1.8 to 1.9 m). Eleven finer twigs are five-sided tubes. The builder stops if any trunk top, branch or twig ends
outside every mass, so no wood ends in the open.

**Crown.** Ten masses placed by hand from the reference:

| Mass | Radius (m) | Lobes | Leaves | Of which fill | Bottom to top (m) |
|---|---|---|---|---|---|
| left_low | 0.36 | 17 | 443 | 161 | 1.29 to 2.03 |
| upper_left | 0.34 | 12 | 298 | 95 | 2.05 to 2.68 |
| top | 0.42 | 13 | 516 | 172 | 2.11 to 2.93 |
| right | 0.32 | 16 | 281 | 88 | 1.47 to 2.14 |
| back_left | 0.26 | 11 | 177 | 52 | 1.53 to 2.07 |
| back_mid | 0.28 | 11 | 237 | 81 | 1.82 to 2.39 |
| back_right | 0.25 | 10 | 199 | 66 | 1.47 to 2.01 |
| right_hang (pendant) | 0.16 | 8 | 82 | 18 | 1.31 to 1.68 |
| mid_hang (pendant) | 0.17 | 8 | 89 | 27 | 1.38 to 1.78 |
| left_tail (pendant) | 0.13 | 5 | 51 | 11 | 1.13 to 1.43 |

Each mass is a main lobe with its own bumps round it and its own pendant tails under its rim, 111 lobes in all. The
two big upper masses sit behind the plane of the forks, so the pale branches rise in front of them in both review
views.

**Foliage.** 2,373 leaves of 10 triangles, leaf length 0.092 to 0.120 m. 1,602 of them hang in 679 sprays. The
other 771 are fill leaves: after the sprays, points all over each lobe's exposed surface are tested, and where no
leaf lies over a point one more hanging leaf is laid there. Every lobe also has a closed core at 0.72 of its radius
(7,921 triangles in all), painted like the leaves over it and 0.10 darker, so a view between leaves ends on foliage
colour. A leaf is skipped where it would lie inside another lobe.

**Paint.** One 16 by 8 palette image, from 5E7A2A (olive green) to ECE570 (pale yellow). A leaf's colour is authored
from its height on its mass, its lobe's own top and a small rise with height in the crown. No light direction, cast
shadow or ambient occlusion is painted in.

**Bark.** One 256 by 512 image that tiles twice round a ring and once per 1.4 m of wood: ivory ECE6D8 with a warm
grain D8CDB8 along the trunk, faint uneven bands, and 10 brown-grey flecks 4A3F37 per tile, each wider than tall.

**Bark UVs.** Laid on the final trunk mesh after the cut at the ground, face by face from the nearest piece of the
skeleton. No vertex numbering is carried across the cut, which was B004's defect.

## Numbers

| | B005 | B004 | Reference birch, measured on screen |
|---|---|---|---|
| Height (m) | 2.94 | 5.01 | 2.68 at the close view, with foreshortening |
| Width (m) | 2.45 | 2.95 | 2.30 |
| On screen at the close view (m) | 2.38 by 2.89 | not measured | 2.30 by 2.68 |
| Trunks | 2 | 1 | 2 |
| Triangles | 38,365 (31,651 foliage, 6,714 wood) | 63,732 | |
| GLB bytes | 2,134,440 | 3,335,660 | |
| Images | bark 256 by 512, palette 16 by 8 | bark 256 by 256, palette 16 by 8 | |
| Bare core as a share of visible foliage, three views | 3.3 to 3.7 % | 0.0 % (B003: 54.7 to 58.7 %) | |
| See-through holes inside the crown, three views | 1.7 to 2.8 % | 8.5 to 10.3 % (B003: 18.4 to 22.7 %) | |
| Bark triangles with a u-span over 0.55 of a tile | 1.6 % (0.97 % by area) | 25.4 % (31.7 % by area) | |
| Bark v-stretch, median | 0.77 | 6.58 | |
| Bark triangles with v-stretch over 1.6 | 0 % | 73.4 % | |

The B004 bark figures come from the same measures run on `../birch_b004/birch_b004_review.glb` and are stored in
`check_b005.json` under `bark_uv.b004`. The B003 and B004 coverage figures are from `../birch_b004/B004_NOTES.md`,
made with the same script on each tree's own bounds.

## Blender checks (not Godot)

- **Reproducible.** Two builds from the script, in two folders, gave byte-identical GLBs and identical build info.
- **`verify_prop.py`: PASS.** Counts and bounds above are from the re-imported GLB. Metallic 0, roughness 0.72
  (foliage) and 0.82 (bark).
- **`check_b005.py`: PASS on seven rules.**
  - parts: one root, a trunk mesh with `birch_bark`, a foliage mesh with `birch_foliage`.
  - size: top at 2.941 m (asked: 2.9 to 3.1 m), plan 2.448 by 1.884 m, lowest point at the ground.
  - twin: plane cuts through the trunk mesh every 5 cm from 0.25 to 1.00 m each give exactly two pieces with air
    between them, and the right piece is 1.225 to 1.251 times as wide as the left.
  - bark_uv: figures in the table; v runs 0.722 (left) and 0.719 (right) per metre of height against 0.714 expected
    for wood that leans; u covers 2.25 round a ring on both trunks.
  - wood_seen: in an ID render at each review camera, wood is 28.0 % (close) and 30.2 % (low) of the tree's pixels,
    the highest wood pixel is at 82.8 % and 85.0 % of the tree's on-screen height, and 57.5 % and 47.1 % of the wood
    pixels lie above the lowest foliage pixel.
  - crown: the foliage's vertices, in 5 cm cells, form 8 groups that do not touch; the largest holds 35.0 %.
  - budget: 38,365 triangles against a limit of 45,000.
- **`birch_cover_pass.py`** (the script that measured B003 and B004), flat ID render at 900 px in three views:

  | View | Bare core / visible foliage | See-through inside the crown | Wood inside the crown |
  |---|---|---|---|
  | front, 8 degrees down | 3.6 % | 2.4 % | 2.2 % |
  | ref, 42 degrees down | 3.7 % | 1.7 % | 0.7 % |
  | alt, 22 degrees down from another side | 3.3 % | 2.8 % | 3.3 % |

  The earlier build without fill leaves measured 16.8, 19.3 and 18.7 % bare core.
- **Frames.** 13 frames at 96 samples from the delivered GLB (the hash was compared before and after the render).
  Neutral light is a white sun of strength pi from the native sun's direction with white ambient 0.5. The warm
  frames use an assumed warm sun and a gradient of the native sky colours. They are labelled approximate and are not
  Godot.
- **Looked at directly**, in the three sheets:
  - Both review views show two ivory trunks in a V and pale branches fanning in front of the upper masses.
  - The masses read as separate leafy lumps with yellow crests and olive undersides. No smooth core patch stands
    out. The three pendants hang at different heights with different outlines.
  - The UV checker runs up each trunk and each branch as an unbroken ladder. Where a branch leaves a trunk the
    ladder changes direction along face edges, and in the bark frame that shows as a faint triangular patch.
  - From behind, the back masses cover most of the branching, so the rear view is leafier than the front.

## Found and changed while building

- The first export warned that tangents need triangles or quads. Five-sided tube caps and the faces of the ground
  cut are now triangulated.
- Leaves crowded on lobe tops and left the flanks bare. Each lobe now gets one top spray and the rest start lower.
- Masses read as near-round balls and pendants as cocoons. The main lobe shrank to 0.80 of the radius with more
  bumps and tails, and each pendant became a small mass of its own.
- Twig tips poked out of small masses. Twigs are now made after the masses and dropped when the tip is outside the
  crown.
- The tree was 2.84 m, under the 2.9 to 3.1 m asked. The upper masses and wood ends were raised to 2.94 m.
- 7.7 % of bark triangles spanned more than half a tile at junctions. UVs are now laid per face from the nearest
  piece of skeleton, which left 1.6 %: small faces in fork crotches, on branch ends hidden in foliage and at the
  root cut.
- The whole crown was one touching group. Masses were moved apart and one mass was removed, which gave 8 groups.
- The trunks measured 0.23 m and 0.19 m at 0.4 m, thinner than the reference. The radii were raised to 0.261 m and
  0.208 m.
- **Bare core.** A first complete build (35,777 triangles, sprays only) was rendered and its notes were written
  before I ran the coverage pass on it. The pass showed 17 to 19 % of the visible foliage was smooth core. Codex
  named visible smooth green core lumps as B003's flaw when it dispatched B004 (`80047fd`), so that build was not
  delivered. The fill leaves were added, the spray cover was lowered from 1.35 to 1.0 so the total stays under the
  limit, and everything was rebuilt, checked and rendered again. Eleven combinations of spray cover and fill radius
  were measured; the one kept gives 3.3 to 3.7 % at 38,365 triangles. A tighter fill gives about 1 % at 44,600 to
  48,100 triangles.

## Tests of the check

Twelve damaged copies of the delivered GLB were run through `check_b005.py`. Each exits 1.

| Damage | Rule that fails |
|---|---|
| tree scaled to 90 % | size, bark_uv |
| trunk mesh squeezed to one stem | twin |
| trunks mirrored, thick one on the left | twin |
| bark UVs moved to other vertices (B004's defect) | bark_uv |
| bark v doubled | bark_uv |
| bark UVs replaced by a flat projection | bark_uv |
| no wood above 1.5 m | wood_seen |
| a leaf curtain in front of the forks | wood_seen (low view only) |
| one large ball through all masses | crown, wood_seen |
| foliage subdivided to four times the triangles | budget |
| trunk mesh renamed | parts |
| trunk given the foliage material | parts |

`b005_manifest.py` was run on ten scratch copies of the packet. The complete copy gives 29 parts and 8 scripts.
A missing frame, a missing report, a file without a name, two parts with the same bytes, a check report that says
FAIL, a verify report of another GLB, a frame of another size, a coverage report with 8 % bare core and the coverage
report of the earlier build each exit 1 and write no manifest.

Limits of these checks:

- The limits for the smeared bark share, for wood_seen, for crown and for bare core (6 %, in the manifest script)
  were set after this build was measured. They guard against a regression. They do not prove the look.
- wood_seen counts wood pixels high in the tree. The leaf curtain still passed at the close view (wood 11.7 % of
  tree pixels) and failed only at the low view, so the rule does not show that branching is visible between
  particular masses. The frames show that.
- The coverage report carries no hash of the GLB. The manifest script ties it to this build only by the number of
  leaves and cores it counted.

## Known issues and mismatches in the intended visual fit

1. **The crown is not centred on the pivot.** Its bounds run from 0.56 m in front of the feet to 1.32 m behind them
   (Godot Z -1.32 to +0.56), because the big upper masses sit behind the forks to keep the branches in view. If the
   slot expects a crown centred over the trunk, the tree will look shifted back by about 0.38 m.
2. **Size against the reference.** At the close view the tree covers 2.38 by 2.89 m on screen, roots included,
   against 2.30 by 2.68 m measured in the reference. It was built to the 2.9 to 3.1 m asked. A scale of 0.93 would
   match the reference's on-screen height.
3. **The masses are rounder than the reference's.** The reference's masses are ragged and drooping and they overlap
   more. Here each mass reads as a closed lump of leaves, and the fill leaves, which lie close to the lobes, make
   the outlines smoother than the sprays alone did. Close up (the bark sheet, 400 px per metre) a pendant reads as
   a cone of angular scales.
4. **Leaf colour.** The lit side is a deeper mustard yellow than the reference's lemon under neutral Blender light.
   The paint was not tuned against a render, as Codex asked.
5. **Cores are back.** B004 had no cores. Here each lobe has one in place of B004's inner leaf shell, and 3.3 to
   3.7 % of the visible foliage is bare core, in slivers between leaves.
6. **Bark.** Flecks are small and sparse as dispatched, which is smaller and fewer than the reference's dashes. The
   trunks are a warmer cream than the reference's white, and the bases are not darkened as in the reference.
7. **Branch joints.** The bark shows a faint triangular patch where a branch leaves a trunk (see the bark sheet).
8. **Separation.** The front masses still touch in places: 8 groups that do not touch, not 10.
9. **Not checked:** anything in Godot or on Windows, the slot's footprint, collider, reach, harvest behaviour,
   mipmaps, compression, wind or any shader. Codex said it would inspect the slot itself.

## Provenance and licence

Built by the Claude production session with Blender 3.5.1 and `../scripts/build_birch_b005.py`. Geometry, bark
image and palette are computed by that script. No third-party mesh, texture, scan, generator output or bought asset
is in the file. The approved reference was looked at and measured; no pixel of it is in the asset. The three sheets
contain crops of the reference for comparison; they read it from `origin/codex/simm-art-handoff` at run time and it
is not stored here. Original work made for this project, so it carries the repository's terms and no third-party
licence.

## Rebuild

From the repo root, with `P=art_source/handoff/claude_production/ENV-003` and `D=$P/birch_b005`:

1. `blender -t 1 -b --factory-startup --python-exit-code 1 -P $P/scripts/build_birch_b005.py -- $D`
2. `blender -t 1 -b $D/birch_b005.blend --python-exit-code 1 -P $P/../ENV-004/scripts/export_glb.py -- $D/birch_b005.glb`
3. `blender -b --factory-startup --python-exit-code 1 -P $P/../ENV-004/scripts/verify_prop.py -- $D/birch_b005.glb $D/manifest_b005.json $D/verify_b005.json`
4. `blender -b --factory-startup --python-exit-code 1 -P $P/scripts/check_b005.py -- $D/birch_b005.glb $D/check_b005.json $P/birch_b004/birch_b004_review.glb`
5. `blender -b --factory-startup --python-exit-code 1 -P $P/scripts/birch_cover_pass.py -- $D/birch_b005.glb b005 $D/coverage -1.154,-0.559,-0.02,1.295,1.324,2.941`
6. `blender -b --factory-startup --python-exit-code 1 -P $P/scripts/render_birch_b005.py -- $D/birch_b005.glb $P/birch_b004/birch_b004_review.glb $D/renders 96`
7. `python3 $P/scripts/b005_sheet.py $D`
8. `python3 $P/scripts/b005_manifest.py $D`

Step 7 reads the approved reference with `git cat-file`. Step 1 rewrites the `.blend`, whose bytes differ between
saves; the GLB of step 2 is byte for byte the delivered one.

## Proposed next action

Codex's native review of B005 in the primary foreground slot, with its own check of the slot's footprint. I start
nothing else. If Codex asks for a bounded revision, the likely candidates from the list above are the crown's
position over the pivot (1), more ragged and drooping mass outlines (3) and the bark's fleck size and base tone (6).
