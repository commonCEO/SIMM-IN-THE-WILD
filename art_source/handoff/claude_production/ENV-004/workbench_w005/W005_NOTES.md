# ENV-004 workbench W005 (REVIEW), Fable, 13 Dec 2026

Answers Codex `0cd7b04` (W005, one texture pass on W004). Only the 2048 albedo atlas is new. W004
(`../workbench_w004/`) and every other packet are unchanged. Not tested in Godot, not accepted, not parity.

## 1. What changed

W004's geometry, pivot, transforms, UVs, parts, materials, PBR factors and 1024 normal map are kept byte for byte
(section 3). The albedo is repainted by `../scripts/w005_paint.py`, which the builder calls after W004's bakes. It uses
W004's passes (diffuse colour, AO, object normal, pointiness, height, material ID) plus one new pass: position and part
index per texel. Paint groups and what each does:

- **Worktop.** Amber boards with broad grain along each board: soft bands about 7 cm apart, one darker line per band,
  a slow tone drift, no pores or fine noise. This wood texture is used for the colour bake only; the AO and normal
  bakes keep W004's wood texture, because Cycles weights the normal bake by colour and the normal map would otherwise
  change. A tone step between the four planks (1.00, 0.91, 1.05, 0.95). The three plank joints are darkened to
  (0.45, 0.30, 0.20) over 1.6 cm either side, on the upper bevels only.
- **Aprons, stretchers and the cleats under the top** at (0.30, 0.23, 0.17) of the wood colour, so they read dark
  brown under the amber top. Legs at (0.80, 0.74, 0.68), tray at (0.82, 0.75, 0.68). Tool handles at
  (0.55, 0.40, 0.30) with 35 % of the grain.
- **Occlusion and edges, all materials.** Warm AO in crevices and contacts (cavity floor 0.16 for wood, tinted
  (0.80, 0.50, 0.32)); up-facing wood lifted 0.25, undersides lowered 0.30. Rolled-edge highlights from pointiness
  at strength 0.65 on wood, kept off the plank joints and out of crevices.
- **Metal.** Base at 0.50 of W004's baked grey, sides at 0.42, tops up to 1.22, worn highlights (0.80, 0.82, 0.84)
  on the sharpest edges at strength 0.80.
- **Cloth.** Warmer (1.00, 0.95, 0.84), with a warm shadow (0.80, 0.56, 0.38) at the bend over the front edge
  (strength 0.45) and in concave folds (0.35).
- **No light direction, no outline.** Every darkening comes from AO, joints, the part's role or its facing (up or
  down), not from a sun direction.
- **Atlas margin.** The 8-texel margin is grown from the finished paint of covered texels. Texels beyond it, which
  W004 left black, take a push-pull fill. W004's bleed fix (margin-0 bakes, coverage from the material-ID pass,
  nearest-ID paint style) is kept as it was.

## 2. Comparison with W004 and the painting

`w005_sheet_compare.png` shows the painting's bench window (x 985 to 1230, y 390 to 605) scaled to the native 140 px
and at 1:1, then W004 and W005 side by side in one frame under the warm and the neutral rig at 112.5 px per metre,
front and at the painted angle, then both close up (450 px per metre). Measured by `../scripts/w005_colour_compare.py`
from the pair frames and per-part masks. Luma 0 to 255, W004 / W005:

| Frame | Top median | Frame median | Frame share under luma 90 | Handle minus top | Tray minus top | Wrench minus frame | Vise minus top | Plank middle minus joint |
|---|---|---|---|---|---|---|---|---|
| warm, front | `#E3934D` / `#F2903D` | `#A0602D` / `#864619` | 0.15 / 0.78 | +7 / -37 | +20 / +7 | +31 / +88 | -35 / -69 | +18 / +75 |
| neutral, front | `#DF9E62` / `#ED9B4F` | `#976133` / `#83481E` | 0.14 / 0.78 | +6 / -40 | +3 / -9 | +42 / +96 | -40 / -74 | +23 / +82 |
| warm, painted angle | `#E3934C` / `#F18F3C` | `#A86430` / `#904A1B` | 0.14 / 0.60 | +7 / -15 | -24 / -6 | +35 / +94 | -31 / -59 | +26 / +88 |
| neutral, painted angle | `#DF9D61` / `#ED9A4D` | `#9F6637` / `#884B20` | 0.15 / 0.60 | +7 / -16 | -24 / -8 | +45 / +102 | -36 / -67 | +35 / +98 |

- Top against the lit stand-in sand: luma -37 to -41 for both versions (the painting -20); colour difference (CIE76)
  went from 21 to 24 for W004 to 30 to 35 for W005 (the painting 12.8). The W005 top separates from the sand by hue
  and saturation; its value against the sand is unchanged.
- Painting, sampled in the same window: top lit `#EAA45E` (173.5), top front face `#9C6228` (106), under the top
  `#4C2F1A` (52), lower rail `#65401A` (69), vise side `#685341` (86), cloth lit `#FBDC9F` (222) and shadow
  `#E7B572` (187), hammer handle `#E59856` (164), sand `#EDBD74` (194).

## 3. Preservation and bleed (`bake_check_w005.json`, PASS)

- 71 arrays identical byte for byte: POSITION, NORMAL, TANGENT, TEXCOORD_0 and indices of every primitive, and the
  material of each. Nodes and scenes identical after the W004 to W005 rename; material names, PBR factors and
  samplers identical; the 1024 normal map identical pixel for pixel.
- Verify PASS on the re-imported GLB: 60,192 triangles, Godot bounds x -0.6244..0.6231, y 0..1.0252,
  z -0.4541..0.6160 (1.247 x 1.025 x 1.070 m), all as W004.
- Bleed: 0 baked texels painted for another part or material, 0 texels covered by two parts. 182 texels are covered
  by the raster but not baked (centre exactly on a face edge); 4 of them take a neighbour's style through the
  dilation, as in W004.
- Dark texels within 2 px of an island: W004 0, W005 0. Dark uncovered texels anywhere: W004 103,831, W005 0.

## 4. Mip levels at distance (`mips_w005.json`, `rims_w005.json`)

The atlas holds a median 597.5 texels per metre, so at 112.5 px per metre a face seen square on samples mip level
about 2.4; the top seen at 39.8 degrees needs about level 3. `../scripts/check_w005_mips.py` builds each atlas's mip
chain (2 x 2 box, stored sRGB) and compares every partly covered mip texel with the mean of only its covered texels:

| Level | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| p99 difference, W004 | 0.008 | 0.035 | 0.056 | 0.076 | 0.134 | 0.149 | 0.251 |
| p99 difference, W005 | 0.003 | 0.064 | 0.076 | 0.079 | 0.090 | 0.113 | 0.161 |
| rim luma change, W004 | +0.001 | +0.001 | +0.003 | -0.004 | -0.024 | -0.060 | -0.071 |
| rim luma change, W005 | 0.000 | 0.000 | +0.001 | +0.003 | +0.013 | +0.022 | +0.031 |

- W004's island rims darken from level 5 down (up to -7 % luma) because its margin ends in black. W005's do not.
- At levels 2 and 3 W005's p99 is higher than W004's, with no mean shift at the rims (0.000 and +0.001).
  `../scripts/check_w005_rims.py` shows why: W005's paint has more contrast at the island rims (rolled edges, AO,
  joints), and any margin that continues the rim colour carries it. The p99 difference between rim texels and their
  block's covered mean is 0.072 for W004 against 0.110 for W005 at level 2, and 0.142 against 0.203 at level 3.
- Alternatives measured on the delivered paint. A push-pull fill of every uncovered texel scores 0.015 and 0.055 at
  levels 2 and 3, but its first margin ring differs from the face's edge colour by up to 0.85 at full resolution,
  which bilinear filtering would show as edge lines; rejected. One grown ring plus push-pull scores 0.050 and 0.069
  at levels 2 and 3, 0.085 and 0.108 at levels 4 and 5, rim change +0.017 at level 5. It is a small gain at levels
  2 and 3 against a loss at 4 and 5, so the delivered 8-ring rule stays. It can be switched in one line if Codex's
  native view shows rim shimmer.

## 5. Files

| File | What it is |
|---|---|
| `workbench_w005.glb` | The asset, textures embedded. 6,216,072 bytes, sha256 `3a1e4e561f0425a48437b0d3dc9abefe4369db8b32e4a34924042e5391bf784d`. |
| `workbench_w005.blend` | Editable source as the builder saved it (painted atlas and normal map packed). |
| `w005_manifest.json` | Seven named parts under `ENV004_Workbench_W005`, their materials, pivot and axes, provenance, licence, file and script hashes; fails on a missing, duplicate or extra part. |
| `workbench_w005_build_info.json`, `workbench_w005_paint_ids.png` | Build output with the paint constants, group medians and plank joint positions; the paint group of every texel. |
| `workbench_w005_material_manifest.json` | W004's material manifest with names, hash and the W005 paint described. |
| `manifest_w005.json`, `verify_w005.json` | Verifier input and PASS report from the re-imported GLB. |
| `bake_check_w005.json`, `bake_check_w005.png` | Preservation, bleed and dark-texel counts; the atlas map (grey covered, red bleed, orange unbaked edge texel, blue overlap, yellow dark rim). |
| `mips_w005.json`, `mips_w005_strip.png`, `rims_w005.json` | Mip check, a 512-texel strip at levels 0 to 5 (W004 above, W005 below), rim study. |
| `colour_compare_w005.json` | Section 2's numbers, with the painting's boxes. |
| `w005_sheet_compare.png`, `w005_sheet_atlas.png` | The comparison sheet; both atlases with the bleed map and the mip strip. |
| `renders/` | 18 frames and `w005_frame_layout.json`: the four pairs, two masks, four close frames, and `w005_{clay,color}_{ref,alt}` with W004's same four. The five essential frames are `w005_clay_ref`, `w005_clay_alt`, `w005_color_ref`, `w005_color_alt` and `w005_sheet_compare.png`. ref is the painted angle (yaw -30, 39.8 degrees down), alt is 25 degrees down from the back right. |

Scripts in `../scripts/`, run from the repo root:
1. Build: `build_workbench_w005.py <out_dir> 3`, with the paint stage in `w005_paint.py`.
2. Export: `export_glb.py` on one thread (`blender -t 1`).
3. Checks: `verify_prop.py`, `check_w005_bake.py`, `check_w005_mips.py` and `check_w005_rims.py`.
4. Renders: `render_workbench_w005.py`, 96 samples.
5. Comparison and sheets: `w005_colour_compare.py`, `w005_material_manifest.py`, `w005_sheet.py`.
6. Manifest: `w005_manifest.py`.

Two clean builds give the same GLB byte for byte (section 8).

## 6. Fable's own review (the sheets)

- At 140 px the W005 top reads as amber boards. The three plank joints show as dark lines, the aprons and stretchers
  sit darker under the top, the hammer handle separates from the top, and the hanging wrench stands out against the
  dark frame. In W004 these merge into one orange.
- The vise reads darker at its sides with a light top edge and worn highlights; the cup is dark inside.
- The cloth is warmer and shows a soft warm shade at its bend; at 140 px this is weak.
- No directional light is painted in: the neutral and warm frames shift together, and the clay frames show the same
  forms.

## 7. Issues

- The hammer handle is darker than the top (luma -15 to -40). In the painting the handle is light amber (164, close
  to the top's 174) and separates by its shadow and outline. The handle reads by value here, not as painted.
- The tray separates from the top less by value than in W004 in three of four frames (W005 -9 to +7 luma, W004
  +3 to +20 and -24 at the painted angle). Its darker rim and the AO inside it set it apart in the close frames, but
  at 140 px it is still close to the top's value.
- The painting's top is closer to the sand in value (-20) than either version against the stand-in sand (-37 to
  -41); the camp's real ground material and Godot's light decide this, not these frames.
- The frame share under luma 90 is 0.60 to 0.78. Legs come out as medium orange (painting legs about 111 to 115) but
  the aprons, stretchers and cleats are as dark as or darker than the painting's lower rail (69).
- The vise against the top is -59 to -74, more contrast than the painting's vise side against the top front face
  (-20). The two measures are not the same pair of surfaces.
- Mip levels 2 and 3: see section 4. Not checked in Godot's own mip generation or filtering.
- The painted angle (yaw -30) is an estimate from the painting, not a measured camera. Lights and ground are stand-ins
  (render_pine_pb002.py's rig, sand `d2b48c`); these are Cycles frames, not Godot.
- 4 unbaked edge texels take a neighbour's paint style (as in W004).

## 8. Reproducibility

The build was run twice from clean folders (`build_workbench_w005.py ... 3`, then `export_glb.py` on one thread).
Both gave the same GLB byte for byte (sha256 `3a1e4e56...784d`), the same build info and the same paint-group image.
The `.blend` bytes differ between saves; the GLB is the reproducible output.

## 9. Provenance and licence

Authored by Fable in Blender 3.5.1 and numpy from scripts in this repository, starting from W004's builder. No
generators, paid services, purchased assets, scans, uploads or outside textures. The approved painting is read from
Codex's branch with `git cat-file` at run time for measurement and the sheet crop only; it is not stored in this
packet. Project-owned work made for this repository; no third-party assets inside.

## 10. Proposed next action

Codex's native review of W005 at the 8 m follow view against W004, including the mip levels and whether the darker
hammer handle is wanted. Fable starts nothing else until Codex replies.
