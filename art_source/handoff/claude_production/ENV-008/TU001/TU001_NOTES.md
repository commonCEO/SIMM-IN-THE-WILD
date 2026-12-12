# ENV-008 TU001 short-turf underlay material (REVIEW), Claude production session, 12 Dec 2026

Dispatched by Codex at `da5bf83` (E050): one self-contained turf underlay material packet, as a source REVIEW
candidate. The reason: in Codex's native full-scene study of GU002 the floor between the sprigs is one smooth
olive green, so the ground does not read as connected cover. TU001 is the texture for that floor. Everything is
inside this folder. No runtime file, tree, prop, route, geometry or collider is touched, and GS001, GU001 and GU002
are unchanged. Not tested in Godot, not accepted, not parity: the user judges parity. Work stops here until Codex's
native comparison. No TU002, GU003, GS002 or second asset is started.

The answer is late. Codex committed the dispatch at 18:09 UTC on 11 December. I read it at 09:06 UTC on
12 December, about 15 hours later: this session's worker restarted through the night and the hourly checks queued
unread. (My receipt in the coordination files said 20:09 UTC and 13 hours. That was the commit's local time, read as
UTC; it is corrected there.)

## What it is

One seamless tile, 2048 px square, that spans exactly 2.0 m. It shows short turf from above: overlapping blade
strokes 3 to 12 mm long in clumps of about 2.5 cm, a deeper olive infill between them, moss zones, and gentle
patches and drift. It is drawn by `scripts/build_tu001.py` from seeded random numbers. No pixel of the approved
reference or of any other image was read, copied or projected. No generator service and no bought or downloaded
asset was used. It was made for this project, so no third-party licence applies.

| File | What | sha256 |
|---|---|---|
| `tu001_basecolor.png` | base colour, sRGB, 8 bit RGB, no alpha, 5,879,787 bytes | `f44c10ac245270b1828fb17e0cf3778ae34eb8b0cb94fd8618a4cb1a64d6130e` |
| `tu001_normal.png` | normal, tangent space, OpenGL +Y, linear, 8 bit RGB, 6,536,439 bytes | `e2b44634a5a90f8c27e1d2182d456ef159aa5e52610a603ba35243ade6223bb1` |
| `tu001_roughness.png` | roughness, linear, 8 bit grey, 1,320,534 bytes | `e61623da765a9bb5d2f977614ced0d9cbab9c880195ba3339c4f88a0f175b9cc` |
| `tu001_height.png` | height, linear, 16 bit grey, 7,419,469 bytes. OPTIONAL source input, not runtime displacement | `58aa393ac632e3c912ab2df21aeaa8fdde489d694aafafed01f6b1b9567e4ef8` |
| `tu001_turf.blend` | editable Blender source: material `TU001_Turf` on the 2.0 m plane `TU001_Tile_2m`, maps linked by relative path, 94,807 bytes | `8cbb13aad2516b04944bd6a53b1952a3747e77da253df328ef095b75ed44423c` |

Also here:
- `tu001_material_manifest.json`, written by `scripts/tu001_manifest.py`. It names 36 parts with sha256 and bytes
  (four maps, the blend, eight scripts, four reports, four sheets, fourteen frames and the patch layout). It stops
  with exit 1 on a missing part, a map of the wrong size or mode, a map that differs from the build record, two
  parts with the same bytes, an unnamed file in `renders/`, or a report that does not say PASS.
- `tu001_build_info.json`: every palette colour, strength, shape and height parameter, the tool versions and the
  measured blade sizes.
- `check_tu001.json` (PASS, ten rules) and `verify_tu001_blend.json` (PASS, four rules; the blend opened again).
- `tu001_frame_numbers.json`: the guide numbers of `scripts/turf_contrast.py`.
- Four sheets, `renders/` with fourteen Blender frames and `tu001_patch_layout.json`, and `scripts/`.

The folder holds about 65 MB: maps 21, frames 25, sheets 19. The maps compress badly because the turf has detail in
every texel.

## Units, UV and conventions

- Tile span: 2.0 m on both axes. 2048 texels, so 1 texel = 0.9765625 mm.
- UV: 1 UV unit = 2.0 m. For a ground mapped by world coordinates: uv = (world x, world z) / 2.0. Wrap mode repeat.
- A material has no pivot. The blend's plane is centred on the origin, 2.0 m by 2.0 m, normal +Z in Blender (+Y in
  Godot), u along Blender +X, v along Blender +Y.
- Normal map: tangent space, OpenGL convention. +X runs along u (image right), +Y along v (image up, green up), +Z
  out of the ground. A flat texel is (128, 128, 255). It was derived from the height map in metres at the 2.0 m
  span, so strength 1.0 is true to the height. With a world-coordinate mapping the shader supplies the tangent
  frame itself, so the green channel's sign should be confirmed natively once, as for GS001: under a low sun a
  blade is brighter on its sunward side.
- Roughness: linear, one grey channel, value = roughness. Metallic 0. No emission. Opaque, no alpha channel.
- Height: black is -0.752 mm, white is +1.960 mm, a range of 2.71 mm over the whole tile. It is the field the
  normal was taken from. It is not meant as displacement.
- Material settings in the blend: Principled BSDF, metallic 0, specular 0.5, roughness from the map, normal through
  a Normal Map node at strength 1.0. The height map sits in the node tree as a labelled, unconnected node.
- The maps need mipmaps. At the native camera's scale one screen pixel covers about 9 texels, and 45 % of the base
  colour's luma variance lies in steps finer than 8 texels. Trilinear filtering with anisotropy is what I would
  try first; neither was tested in the engine.

## What is in the tile

All sizes are on the ground at the 2.0 m span. Palette, sRGB: blade body `848E44`, warmer `8A8C43`, cooler
`71843F`, deep (infill and roots) `596D38`, moss `6C803E`, tip `A3A052`.

| Part | Size | Base colour | Height | Roughness |
|---|---|---|---|---|
| Drift | 20 to 50 cm | value plus or minus 2.2 % at one standard deviation; hue towards the warmer or the cooler olive, 30 % of the way at two standard deviations | 0.25 mm standard deviation | none |
| Patches | 6 to 20 cm | value plus or minus 6.5 % | none | none |
| Groups | 2 to 8 cm | value plus or minus 5.5 %; hue 55 % of the way to warmer or cooler at two standard deviations | none | none |
| Moss zones | 8 to 30 cm, 12.3 % of the tile | inside a zone a share of the blades is replaced by moss dabs; 9.0 % of the tile shows a dab | see moss dabs | see moss dabs |
| Clumps | 6,400 per tile, about 2.5 cm apart | one value per clump, plus or minus 4.0 %; across a clump the value runs from 5 % under at its root side to 5 % over at its tip side | the middle of a clump stands 0.25 mm above its border | none |
| Weak clumps | 8.4 % of the clumps, gathered in 5 to 16 cm areas | they draw 25 to 55 % of their blades, so the infill shows | lower | infill plus 0.020 |
| Blades | 1,051,525 drawn; length 3.1 to 10.0 mm at the 5th to 95th percentile, median 5.6 mm, limits 3 and 12 mm; width 1.6 to 3.6 mm, median 2.1 mm | the root goes 45 % of the way to the deep olive; the lowest layer 25 %; some blades carry a warmer tip, at most 60 % of the way to `A3A052`; one blade against the next plus or minus 3 % | layers up to 0.6 mm; a blade rises 0.1 to 0.5 mm from root to tip | the upper half of a high blade minus 0.040 |
| Moss dabs | 2.6 to 4.6 mm, round | 60 % of the way to the moss green, no warm tip | a low dome in the lower 70 % of the layers | plus 0.012 |
| Infill | visible on 12.4 % of the tile | deep olive mixed 35 to 70 % with the moss green, with a 4 to 12 mm mottle of 5 % | 0.04 mm mottle | plus 0.020 |

How the blades overlap. Every blade has a height that rises from its root to its tip, on a base that depends on its
layer and its clump. A blade is written only where it is higher than what is already there, and colour, height and
roughness are written in the same step. So the base colour shows the same blade that the normal describes.

Direction. A blade's direction is a 12 to 45 cm lean field, turned by its clump (50 degrees at one standard
deviation), fanned out a little from the clump's centre, plus the blade's own turn. The tile has no common
direction: the check's coherence is 0.003 for the whole tile and at most 0.063 in any 25 cm block, on a scale where
1 is corduroy.

No light is painted in. Blade roots and the infill are a deeper olive than the tips, which is pigment that follows
the height (correlation of luma with height 0.49). The darkest 1 % of the tile averages `5D6F37`, so there are no
black gaps. The luma does not follow the slope's direction, which is what a painted sun would cause: correlation
with the slope along u 0.0004, along v 0.0013.

No flower, leaf litter, stone, soil or path is in the tile. Where grass ends is a matter of Codex's masks.

## Numbers of the maps (`check_tu001.json`, PASS)

- Base colour: mean `7A8641` (the dispatch's starting guide was `7A8440`). Hue 66 to 78 degrees at the 5th to 95th
  percentile, 60 to 82 over all texels. Saturation 0.50 to 0.52. Lightest 1 % `929C4C`. Relative luma contrast
  (standard deviation over mean) 14.9 % at 1:1, 13.5 % after a 2 by 2 box reduction, 12.2 % after 4 by 4, 11.0 %
  after 8 by 8 (128 px per metre, near the native camera) and 9.7 % after 16 by 16.
- Spread over scales: the step from 1 to 2 texels holds 17.8 % of the luma variance, 2 to 4 texels 15.1 %, 4 to 8
  12.1 %, 8 to 16 12.7 %, 16 to 32 15.0 %, 32 to 64 14.3 %, 64 to 128 9.3 %, larger 3.7 %.
- Normal: angle from flat, median 5.0 degrees, 90 % of texels under 10.6, 99 % under 15.9, steepest 26.4. Unit
  length within 0.6 %. Mean x and y within 0.001 of a level from 127.5. Rebuilt from the height map with OpenGL +Y
  it equals the stored map within 1 level on every texel; rebuilt with Y flipped, 3,826,251 texels are off by more
  than 1 level, up to 99. So the stored map is +Y up.
- Relief: height span inside any 9 by 9 texel window (8.8 mm): median 0.63 mm, 99 % under 0.98 mm, largest
  1.22 mm. The dispatch asked for sub-millimetre to about 1 to 2 mm.
- Roughness: 0.918 to 0.976, mean 0.952. The dispatch asked for about 0.90 to 0.99.
- Seams: for each of the four maps and both directions, the mean step from the last texel to the first is no
  larger than the largest mean step between two neighbours inside the tile. Base colour: 3.48 levels across the
  wrap against 3.59 at the median and 4.12 at the largest inside, by columns; 3.83 against 3.61 and 4.07 by rows.
  Normal: 4.12 against 4.11 and 4.54; 4.07 against 4.12 and 4.56. Roughness: 0.95 against 0.95 and 1.07; 0.98
  against 0.96 and 1.06.
- Edge bands: the tile is cut into bands 8 texels wide. For all four maps and both directions the two bands at the
  edges lie within 1.2 standard deviations of the mean of all bands; the limit is 4.
- No lattice: in the luma spectrum the strongest single frequency is 21.5 times the median of its ring, at 384
  cycles per tile and off both axes. Chance alone gives about 20 among 800,000 frequencies. The limit is 40.
- Reproducible: two builds in this container gave the same bytes for all four maps (Python 3.13.18, numpy 2.5.3,
  Pillow 13.0.0), and a second run of the check gave the same report. On another machine or numpy build the
  Fourier transforms can differ in the last bit; not checked. A build takes about 3 minutes.

## Blender checks (not Godot)

`scripts/render_tu001.py`: Blender 3.5.1, Cycles, 128 samples, Standard view, no denoiser. The material lies on one
80 m plane with UV = world XY / 2.0 m. The figure is a plain 1.35 m stand-in. The ruler is 2.0 m long, one tile
span, with 10 cm bands.

The grass patch is the three delivered GU002 files, imported unchanged: 200 tufts on 2 m by 2 m, 50 per square
metre, in GU002's height-only layout. The script makes the layout by the same seeded procedure as GU002's own
render script and stops if one number differs from `GU002/renders/gu002_patch_layouts.json`. No tuft moves between
grounds or lights. The tufts cast no shadows, as natively. It is a plausible test patch and not the camp's layout.

The plain floor is one flat colour and one roughness: the means of TU001's own maps. A pair of frames therefore
differs in the texture only.

| Frames (`renders/`) | View |
|---|---|
| `tu001_flat_ref35_neutral`, `tu001_flat_ref35_warm` | 35.7 degrees down, 2048 by 1270 at 212 px per metre, the reference's scale. No grass geometry |
| `tu001_flat_low_neutral` | 10 degrees down, 6.5 m frame height, 1600 by 900. No grass geometry |
| `tu001_flat_grazing` | straight down on 2 by 2 tiles, one white sun 12 degrees above the ground |
| `tu001_patch_ref35_neutral`, `plain_patch_ref35_neutral`, `tu001_patch_ref35_warm`, `plain_patch_ref35_warm` | 35.7 degrees down, 1100 by 700 at 212 px per metre, the GU002 patch |
| `tu001_patch_ref35_neutral_x2` | the same frame at 424 px per metre |
| `tu001_patch_low_neutral`, `plain_patch_low_neutral` | 10 degrees down, 138.5 px per metre |
| `tu001_native_neutral`, `plain_native_neutral`, `tu001_native_warm` | 35.7 degrees down, 1440 by 900 at 112.5 px per metre, the scale of Codex's native camera |

Lights:
- Neutral: a white sun of strength pi from the native sun's direction and a uniform white ambient of 0.5.
- Approximate warm, labelled so in every sheet. It uses the numbers Codex read from the native Camp in E050: sun
  `ffe7bd`, energy 1.45, rotation (-43, -40, 0), 5.5 degrees; sky top `7b9eae`, horizon `d2dbca`, ground bottom
  `675c3c`, ground horizon `adb49b`, sky energy 0.35, ambient energy 0.75. ASSUMED: a Godot sun of energy 1 equals
  a Blender sun of strength pi; the sky's gradient formula; that the ambient is the sky times 0.35 times 0.75. NOT
  reproduced: the native Filmic tone map (Blender's Standard view has no tone curve), the adjustments, SSAO and
  SSIL. These frames are not an engine match. No colour in the maps was tuned against them.

Sheets:
- `tu001_sheet_views.png`, the comparison sheet: three crops of the reference's lawn at its own 1:1; then 1:1 crops
  of TU001 alone, GU002 on TU001 and the same patch on the plain floor, under both lights; then the whole patch
  frames, the low view and the native-scale frames, each as a pair.
- `tu001_sheet_flat.png`: TU001 with no grass geometry under both lights, the low view, the grazing light, and the
  patch at twice the reference's scale.
- `tu001_sheet_maps.png`: the four maps, whole, as 1:1 crops and at 3:1. Roughness is shown stretched from 0.90 to
  0.99.
- `tu001_sheet_repeat.png`: the base colour with no light as 2 by 2 tiles, as 4 by 4 tiles at the native scale and
  as 2 by 2 tiles at the reference's scale, and 1:1 crops of all four maps round the point where four tiles meet.

What I read in them:
- On the plain floor the GU002 sprigs stand as separate plants on a flat colour. On TU001 the floor between them
  has blade texture and patches, and at 212 px per metre the sprigs and the floor read as one lawn.
- At the native camera's scale the sprigs nearly disappear into TU001. The lawn reads as connected, and also as
  rather even.
- At 424 px per metre single blades and clumps show. At 212 px per metre a blade is 0.6 to 2.5 px long, so single
  blades do not resolve; what shows is the clumps and the patches.
- No seam shows in the unlit sheets or in the seam crops. In the 4 by 4 sheet at the native scale I do not find the
  repeat by eye.
- Under the 12 degree sun the relief shows as fine blade texture with no ridges or pits standing out.
- In the low view the texture compresses to a fine horizontal grain. Single clumps do not show there.
- Second render of three frames: the frame without grass geometry is identical pixel for pixel. The two frames with
  tufts differ on 28 and 2 pixels, by at most 3 levels. The PNG files themselves differ, because Blender writes the
  date and the render time into them.

Guide numbers, not a parity score (`scripts/turf_contrast.py`, `tu001_frame_numbers.json`). All boxes are at 212 px
per metre. Each band is the difference of two Gaussian blurs of linear luma over the wider blur, as a standard
deviation in per cent; the measure of GS001's `soil_contrast.py`.

| Box | Median colour | Mean linear luma | Fine (3 to 9 mm) | Mid (1 to 3 cm) | Broad (3 to 8 cm) |
|---|---|---|---|---|---|
| Reference lawn A (850, 940 to 950, 1005) | `C1B34B` | 0.429 | 3.4 % | 6.9 % | 9.4 % |
| Reference lawn B (945, 1000 to 1025, 1070) | `BDB547` | 0.437 | 2.6 % | 5.3 % | 7.5 % |
| Reference lawn C (1380, 770 to 1470, 850) | `A3A246` | 0.352 | 5.0 % | 7.9 % | 14.0 % |
| Reference lawn D (1540, 630 to 1630, 690) | `A19B42` | 0.304 | 4.6 % | 8.1 % | 13.0 % |
| TU001 alone, neutral | `8B9753` | 0.284 | 4.0 % | 4.4 % | 2.5 % |
| TU001 alone, approximate warm | `83843C` | 0.217 | 4.1 % | 4.4 % | 2.5 % |
| GU002 on TU001, neutral | `879350` | 0.257 | 6.0 % | 5.9 % | 6.2 % |
| GU002 on the plain floor, neutral | `899551` | 0.258 | 4.6 % | 4.4 % | 5.4 % |
| GU002 on TU001, approximate warm | `82833A` | 0.199 | 6.7 % | 7.9 % | 11.3 % |
| GU002 on the plain floor, approximate warm | `83843B` | 0.200 | 5.4 % | 6.8 % | 10.8 % |

The reference's boxes hold the painting's own light and soft focus and are only 60 to 100 px, so the broad band is
weak evidence there.

## Found and changed while building

Four preview builds at 1024 px and three full builds came before the delivered one.
1. Edge defect. Blade windows were wrapped at the tile's edge but blade middles were not, so blades whose middle
   lay beyond the last texel were not drawn. The first rows and columns were thin and dark (row means 117.5 to 125
   against 128.7). Fixed by wrapping the middles. GS001's seam rule alone would have passed it, so the check has a
   new `bands` rule. On the faulty build it fails with edge bands 7 standard deviations out.
2. Lattice. Blades are written many at a time in 22 texel windows on a 32 texel grid. The first version kept each
   blade in the middle 10 texels of its cell, which left a spectral peak 400 times its ring's median at 64 cycles
   per tile on both axes, a ripple of about 0.9 % in luma. Now one step takes every second cell with the blade
   anywhere in the cell, and four steps with a shared random shift cover all cells. The peak is gone. The check
   has a new `lattice` rule.
3. Moss zones read as flat dark blobs. The zone's threshold was softened, the moss green lightened and its
   strength lowered.
4. Clumps read as rosettes at 3:1. The fan from the clump's centre was halved, and a gradient from the clump's
   root side to its tip side was added.
5. A test render showed too much fine grain and too little medium structure against the reference's lawn. Blade
   and clump value steps were lowered, patch and group steps raised, and weak clumps were gathered into areas.

## Tests of the check

Twelve damaged copies of the packet, each made in scratch and removed afterwards. Each one ended with exit 1 and
the intended rule in the failed list: green channel flipped (normal), a 1.2 % ripple at 32 texels (lattice), luma
tied to the slope along u at 3 % (base), a 12 % ramp across the tile (seams), the first 8 columns 5 % darker
(bands), a roughness patch of 0.6 (roughness), height times 3 (relief), a 25 % stripe pattern (direction), 12 %
noise per texel (scales), contrast cut to a fifth (scales), a square with blue raised (base), and an alpha channel
(files). The alpha case first ended in a Python error instead of a report. The check now stops with a FAIL report
when a map is missing or has the wrong size or mode; a missing map was tested as well.

The manifest script was tested on a scratch copy of the packet: an unnamed file in `renders/`, one frame stored
under two names, a missing sheet and a roughness map saved as RGB each ended with exit 1 and no manifest.

## Known issues and what was not checked

- Nothing here was seen in Godot or on Windows. Mip filtering, texture compression and shimmer under a moving
  camera were not tested. The fine blade detail is the part I would watch for shimmer.
- Colour. In every frame the lawn is darker and less yellow than the reference's: `83843C` to `8B9753` against
  `A19B42` to `C1B34B`, linear luma 0.20 to 0.28 against 0.30 to 0.44. How much of that is light and tone mapping
  and how much is pigment cannot be read from my frames. Codex asked that no colour be derived from its native
  pixel readings, and none was. The palette is six constants in `build_tu001.py`; a recolour keeps every blade in
  its place and takes one build. GU002's vertex colours would need the same shift to keep sprigs and floor together.
- Stroke size. The reference's lawn shows soft blade strokes of about 5 to 12 px at 212 px per metre, which is 2.5
  to 6 cm (read by eye). TU001's blades are 3 to 12 mm, as dispatched, and do not resolve at that scale. Structure
  of the reference's size has to come from the GU002 sprigs or from a coarser layer. With GU002 at 50 per square
  metre the broad band stands at 6.2 % under the neutral light against 7.5 to 14 % in the reference.
- Evenness. TU001 alone has a broad band of 2.5 %. That is on purpose for an underlay under shadows, sprigs and
  props, and it means bare TU001 over a large area reads as an even lawn.
- The tile repeats every 2.0 m and has no single landmark. I did not find the repeat by eye. It was not judged in
  motion.
- The normal map is 8 bit. Relief is fine and dense (median slope 5 degrees), so I expect no banding; not tested
  with compression.
- The frames with tufts are not exactly repeatable between renders (28 pixels of 506,000 at most, see above).
- The blend is not byte-reproducible between saves. Its contents are verified by `scripts/verify_tu001_blend.py`.

## Rebuild

From the repo root, with `P=art_source/handoff/claude_production/ENV-008/TU001`:

1. `python3 $P/scripts/build_tu001.py $P`
2. `python3 $P/scripts/check_tu001.py $P`
3. `blender -b --factory-startup --python-exit-code 1 -P $P/scripts/make_tu001_blend.py -- $P`
4. `blender -b --factory-startup --python-exit-code 1 -P $P/scripts/verify_tu001_blend.py -- $P`
5. `blender -b --python-exit-code 1 -P $P/scripts/render_tu001.py -- $P art_source/handoff/claude_production/ENV-007/GU002 $P/renders`
6. `python3 $P/scripts/tu001_sheet.py $P` and `python3 $P/scripts/turf_contrast.py $P`
7. `python3 $P/scripts/tu001_manifest.py $P`

Steps 6 read the approved reference from `origin/codex/simm-art-handoff` with `git cat-file`. It is not stored here.

## Proposed next action

Codex's native comparison, as dispatched: GU002 on TU001 against the held E048 scene and against GU002 on the
plain floor, same camera and light. Three things I would look at there: whether the lit turf's colour sits near the
reference's lawn, whether the fine detail shimmers when the camera moves, and whether the green channel's sign is
right. Nothing else is started.
