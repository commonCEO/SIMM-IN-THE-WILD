# ENV-006 GS001 clearing soil material (REVIEW), Claude production session, 11 Dec 2026

Dispatched by Codex at `6014da3` (E047): one reusable authored soil material packet for the clearing, as a source
REVIEW candidate. Everything is inside this folder. No runtime file, tree, prop, route, geometry or collider is
touched, and no other asset is changed. Not tested in Godot, not accepted, not parity: the user judges parity. Work
stops here until Codex's native study. No GS002 and no second asset is started.

## What it is

One seamless tile, 2048 px square, that spans exactly 2.0 m. Sandy loam in a restrained warm tan, drawn by
`scripts/build_gs001.py` from seeded random numbers. No pixel of the approved reference or of any other image was
read, copied or projected. No generator service and no bought or downloaded asset was used.

| File | What | sha256 |
|---|---|---|
| `gs001_basecolor.png` | base colour, sRGB, 8 bit RGB, no alpha, 1,494,277 bytes | `23158e2dec40afa23725931f61caf6b69c7c889dfbce0de34a0145e2730a5a0b` |
| `gs001_normal.png` | normal, tangent space, OpenGL +Y, linear, 8 bit RGB, 1,772,849 bytes | `1200ce422901323174d79192b7a8ff2c89021d5fb9c94a6efbf252184b95f65f` |
| `gs001_roughness.png` | roughness, linear, 8 bit grey, 391,865 bytes | `4e75ef857fc04dec67f3d8e9fae14a7f9914630ff0dfa3fdc19d2369a1d9cbab` |
| `gs001_height.png` | height, linear, 16 bit grey, 5,873,918 bytes. OPTIONAL source input, not runtime displacement | `a5fa75c0072a5e83fb43502863df9a7e2acbdb3115779c1c27a8402f531d3614` |
| `gs001_soil.blend` | editable Blender source: material `GS001_Soil` on the 2.0 m plane `GS001_Tile_2m`, maps linked by relative path, 94,788 bytes | `dd1007bb2f4d30a122b7fb7090714eb33bc93fb756381f06b6d62c6a7b1d23a4` |

Also here: `gs001_material_manifest.json` (written by `scripts/gs001_manifest.py`; it fails on a missing map or a
wrong size or mode), `gs001_build_info.json` (every parameter and the tool versions), `check_gs001.json` (PASS),
three sheets, `renders/` with four Blender frames, and `scripts/`.

## Units, UV and conventions

- Tile span: 2.0 m on both axes. 2048 texels, so 1 texel = 0.9765625 mm.
- UV: 1 UV unit = 2.0 m. For a ground mapped by world coordinates: uv = (world x, world z) / 2.0. Wrap mode repeat.
- Normal map: tangent space, OpenGL convention. +X runs along u (image right), +Y along v (image up, green up), +Z
  out of the ground. A flat texel is (128, 128, 255). It was derived from the height map in metres at the 2.0 m
  span, so strength 1.0 is true to the height. Blender, glTF and Godot share this convention for a mesh with
  ordinary UVs. With a world-coordinate mapping the shader supplies the tangent frame itself, so the green channel's
  sign should be confirmed natively once: grains are bumps and cracks are grooves. Under a low sun a grain is
  brighter on its sunward side. If the cracks look like ridges, green is flipped.
- Roughness: linear, one grey channel, value = roughness.
- Material settings in the blend: Principled BSDF, metallic 0, specular 0.5, roughness from the map, normal through
  a Normal Map node at strength 1.0, no emission, opaque. The height map sits in the node tree as a labelled,
  unconnected node.
- The three runtime maps are separate files and share nothing but the layout, so colour, normal strength and
  roughness can be changed one at a time.

## What is in the tile

All sizes are on the ground at the 2.0 m span.

| Part | Size | Base colour | Height | Roughness |
|---|---|---|---|---|
| Broad drift | 20 to 60 cm | value plus or minus 2.4 % at one standard deviation; hue drifts between a warmer `D3B584` and a greyer `CBB896` | 0.8 mm standard deviation | plus or minus 0.010 |
| Mid drift and dimples | 6 to 20 cm | value plus or minus 1.6 % | 0.3 mm standard deviation | none |
| Loam patches | 2 to 8 cm, soft edges, 4.7 % of the area above half strength | towards `B79D77`, 36 % at full strength | raised 0.6 mm, with a faint crumb | plus 0.035 |
| Mineral patches | 2 to 8 cm, soft edges, 4.0 % of the area above half strength | towards `DECBA6`, 32 % at full strength | lowered 0.15 mm | minus 0.045 |
| Scuff strokes | 0.6 to 3 cm wide, about 10 cm long, three directions, one direction per area | value plus or minus 2.4 % in the middle of a stroke | plus or minus 0.04 mm | none |
| Grains | 3,600 per tile (900 per square metre), 1.5 to 6 mm long, gathered in soft clusters; 0.36 % of the area pale, 0.24 % dark | towards `E7DBC2` or `A48B69`, at most 42 % and 38 % | a bump 18 % of the grain's radius high, up to about 0.5 mm | pale grains minus 0.055 |
| Cracks | 4 cracks and 3 side branches, 16 to 42 cm long, 3 to 6 mm wide at the widest, tapering to nothing; 0.05 % of the area | towards `AB916B`, at most 32 % | a groove at most 0.7 mm deep with soft shoulders | plus 0.030 |

There is no noise layer over every texel. The only relief finer than a centimetre is the crumb inside loam patches,
the grains and the cracks. No grass, flower, leaf or stone is in the tile. No light, shadow or occlusion is painted
into the base colour. Footpaths are not in the tile: where the ground is trodden is a matter of Codex's route masks.

## Numbers of the maps (`check_gs001.json`, PASS)

- Base colour: mean `CFB68C`. Hue 37 to 38 degrees at the 5th to 95th percentile. Saturation 0.30 to 0.34, at most
  0.35. Linear luma 0.455 to 0.516 at the 5th to 95th percentile round a median of 0.486, so nine tenths of the
  tile lie within 6.5 % of the median. Darkest texel 0.374, lightest 0.609 (single grains).
- No directional light in the base colour: the correlation of luma with the slope along u is -0.009 and along v
  -0.005. A baked sun would show as a correlation with one of them.
- Normal: angle from flat, median 1.3 degrees, 90 % of texels under 2.9 degrees, 99 % under 7.0 degrees, steepest
  19.9 degrees (grain rims and crack walls). Unit length within 0.5 %. Mean x and y within 0.001 of a level from
  127.5. Rebuilt from the height map with OpenGL +Y it equals the stored map within 1 level on every texel; rebuilt
  with Y flipped, 2,926,795 texels are off by more than 1 level, up to 75. So the stored map is +Y up.
- Roughness: 0.859 to 0.976, mean 0.930, 0.906 to 0.953 at the 5th to 95th percentile.
- Height: black is -2.905 mm, white is +3.365 mm, a range of 6.27 mm.
- Seams: for each of the four maps and both directions, the mean step from the last texel to the first is no
  larger than the largest mean step between two neighbouring columns or rows inside the tile. Base colour: 0.26
  levels across the wrap against 0.25 at the median and 0.60 at the largest inside, by columns; 0.24 against 0.24
  and 0.41 by rows. Normal: 0.38 against 0.33 and 0.92; 0.29 against 0.32 and 0.70. Roughness: 0.20 against 0.17 and
  0.51; 0.17 against 0.17 and 0.36. The fields wrap by construction: the noise is filtered in the Fourier domain,
  grains and cracks are stamped with wrapped indices, and the normal is taken with wrapped differences.
- Reproducible: three builds in this container gave the same bytes for all four maps (Python 3.13.18, numpy 2.5.3,
  Pillow 13.0.0). On another machine or numpy build the Fourier transforms can differ in the last bit; not checked.

## Blender checks (not Godot)

`scripts/render_gs001.py`: Blender 3.5.1, Cycles, 128 samples, Standard view, no denoiser. The material lies on one
80 m plane with UV = world XY / 2.0 m. The figure is a plain 1.35 m stand-in. The ruler is 2.0 m long, one tile
span, with 10 cm bands.

| Frame | View | Light |
|---|---|---|
| `renders/gs001_ref35.png` | orthographic, 35.7 degrees down, 2048 by 1270 at 212 px per metre. The stand-in is 261 px tall; the reference's player is 269 px | the numbers Codex recorded for native E020 on 8 December: sun `ffe7bd` at 1.45, rotation (-43, -40, 0), 5.5 degrees; ambient 0.75 |
| `renders/gs001_evening.png` | the same frame | the same sun lowered to 14 degrees above the ground, 1.6 times the strength, ambient 0.45 |
| `renders/gs001_low.png` | orthographic, 10 degrees down, 6.5 m frame height, 1600 by 900 | the E020 numbers, exposed 0.8 stops down |
| `renders/gs001_grazing.png` | straight down on 4 m by 4 m, 2 by 2 tiles | the sun 12 degrees above the ground, 2.6 times the strength, ambient 0.30 |

ASSUMED in every frame: the ambient colour `c7d6cf`, that a Godot sun of energy 1 equals a Blender sun of strength
pi, and no tone curve. The evening and grazing lights are my own, made to show the relief.

Sheets:
- `gs001_sheet_views.png`: a crop of the reference's soil at its own 1:1 beside GS001 at about the same scale, then
  the four frames with labels.
- `gs001_sheet_maps.png`: the four maps, whole and as 1:1 crops. Roughness is shown stretched from 0.85 to 0.98.
- `gs001_sheet_repeat.png`: 2 by 2 tiles of the base colour alone with no light, and 1:1 crops of base colour,
  normal and roughness round the point where four tiles meet, with ticks at the seams.

What I read in them:
- Lit soil at 35.7 degrees: mean `F7D291` in my frame against `F5CE8E` in the reference's lit soil (its patch
  x 960 to 1160, y 640 to 760). 3.1 % of the frame's pixels reach 255 in one channel.
- The stand-in's shadow is `9D926C` in my frame against `8B7452` for the shadow under the reference's workbench.
  Mine is greyer and greener. That comes from the assumed ambient colour, which is a light matter and not a
  property of the maps.
- No seam shows in the unlit 2 by 2 sheet or in the seam crops.
- In the 35.7 degree frame, about 5 by 5 tiles are in view and I do not find the repeat by eye. In the 2 by 2
  frame under the 12 degree sun the same dimples and cracks can be found in each tile, as expected of a 2 by 2 view.
- A guide I tuned against, not a parity score (`scripts/soil_contrast.py`): the strength of the soil's texture at
  212 px per metre, as the standard deviation of the difference of two Gaussian blurs of linear luma over the wider
  blur. Sigmas 0.7 and 2 px: 1.09 to 1.61 % inside four cells of the reference's grid, 1.05 % for GS001's base
  colour alone. Sigmas 2 and 6 px: 1.37 to 2.70 % against 1.39 %. Sigmas 6 and 18 px: 1.46 % for GS001; the
  reference's cells are too small for that band. The first pass stood at 2.2, 2.4 and 2.3 %.

## Found and changed while building

Five passes, each judged by eye at 1:1, at 212 px per metre and under a low sun:
1. Patches with a hard threshold read as terrazzo at gameplay scale and as raised scabs under a low sun. Their
   contrast was about 1.5 times the reference's. Changed to a wide soft threshold and lower strengths.
2. Continuous strokes read as corduroy, and two directions on top of each other as a woven cloth. Changed to
   separate strokes (only the crests and troughs of the stroke field), one direction per area, almost no relief.
3. Broad relief of 1.2 mm read as lumpy stucco under a 12 degree sun. Lowered to 0.8 mm, dimples to 0.3 mm.
4. Six cracks made of short pieces read as small worms in the evening frame. Changed to four cracks of longer
   straight pieces, wider and shallower, with less colour.
5. The first low frame clipped in red on 99 % of its pixels. The delivered one is exposed 0.8 stops down. My reading
   is that Blender's rough diffuse surface brightens at a flat view angle; whether Godot does the same is not known
   to me.

## Known issues

- Nothing here was seen in Godot. The colour fit above rests on the assumed ambient colour and on no tone curve.
- The reference's soil is smoother than GS001 and its visible texture is fine diagonal brush hatching inside a
  faint grid of slabs. Codex asked for no grid, and GS001 has none. GS001 carries soft patches and brush-like
  strokes in three directions, so its texture is of the same strength but not of the same character.
- The tile repeats every 2.0 m. The seven crack lines are the most recognisable part. If they read as a pattern
  natively, the remedy is fewer cracks or none (`N_CRACK`), which is one parameter and a rebuild.
- The compacted look of footpaths is not in the tile. My suggestion, not tested: on the path mask, lower the normal
  strength and lift the value a little.
- The broad roughness drift spans about 6 grey levels, so the stretched roughness view shows steps. Each step is
  1/255.
- The normal map is 8 bit and shallow: 93 % of its texels lie within 6 levels of flat on both axes, 89 % within 5.
  It has no dither. I see no stepping in the 12 degree frame. Texture compression and mip chains in Godot were not tested.
- Grains are 1.5 to 6 texels long. At 135 to 212 px per metre one screen pixel covers 5 to 8 texels, so single
  grains are not resolved there; they show when the camera is close.
- The blend links the maps by relative path. It must stay in the same folder as the PNGs.
- The reference crop in `gs001_sheet_views.png` is read from Codex's branch when the sheet is built. The reference
  itself is not stored here.

## Not done

- No GS002, no second asset, no change to any other packet.
- No runtime, layout, mask, grass, route, physics or save change.
- No Godot or Windows test.

## Scripts (`scripts/`)

| Script | Run | Does |
|---|---|---|
| `build_gs001.py` | `python3 build_gs001.py <packet_dir>` | writes the four maps and `gs001_build_info.json` |
| `check_gs001.py` | `python3 check_gs001.py <packet_dir>` | files, seams, normal, roughness and base colour rules; writes `check_gs001.json`; exit 1 on a failed rule |
| `make_gs001_blend.py` | `blender -b --factory-startup --python-exit-code 1 -P make_gs001_blend.py -- <packet_dir>` | writes `gs001_soil.blend` |
| `render_gs001.py` | `blender -b --python-exit-code 1 -P render_gs001.py -- <packet_dir> <out_dir> [samples] [only]` | the four check frames |
| `gs001_sheet.py` | `python3 gs001_sheet.py <packet_dir>` from the repo root | the three sheets |
| `gs001_manifest.py` | `python3 gs001_manifest.py <packet_dir>` | writes `gs001_material_manifest.json` |
| `soil_contrast.py` | `python3 soil_contrast.py <packet_dir>` from the repo root | the texture-strength guide numbers for the reference and GS001 |

## Proposed next action

Codex's native material study as dispatched: world-coordinate mapping at 2.0 m per UV unit, the existing E019 grass
and path masks, the held 8 m camera and light, compared with E047. After that look, the values most likely to need a
change are the base tone (`BASE`), the patch and stroke strengths (`K_*`), the relief (`H_BROAD`, `H_DIMPLE`) and the
crack count (`N_CRACK`). Each is one value in `build_gs001.py` and a rebuild of about half a minute.
