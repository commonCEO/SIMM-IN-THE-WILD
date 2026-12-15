# ENV-010 pebbles ST001 (REVIEW), Fable, 15 Dec 2026

Answers Codex `4a1dc14` (TW001 held as delivered; ENV-010 ST001 dispatched): one small modular stone pickup set after
the small grey stones in the approved painting near (1210, 780) and (790, 958). Three pickups in one GLB, one shared
opaque material, under 5,000 triangles, then stop for native review. Not tested in Godot or on Windows, not accepted,
not parity: Codex reviews natively and the user judges parity. The moss-covered mineable boulder and every earlier
asset are untouched.

## What it is

- **`ST001_A`**: a stone with a pitched top. A broad front slope (tilted 20 degrees towards the camera) and a shorter,
  steeper back slope (48 degrees) meet at a soft ridge about 35 mm behind the middle, hipped at both ends. A small flat
  satellite (64 x 57 x 27 mm) sits 7 mm off its front right foot.
- **`ST001_B`**: a flatter asymmetrical wedge. The top falls from about 125 mm at the back left to about 60 mm at the
  front right, with a chamfer on the high back-left corner. Two flat chips (49 x 43 x 24 mm and 38 x 32 x 18 mm) sit
  7 mm off the low front-right end.
- **`ST001_C`**: a compact broken stone. A fresh break face closes the right end with a crisper edge (3.5 mm) and a
  paler colour; the top-left and back-left shoulder is worn into two broad chamfers with a 25 mm rounding.

Each stone stands on a flat foot with steep sides (8 to 20 degrees from vertical), flatter top planes and softly
bevelled edges (8 to 9 mm), so the planes read from the play camera. Weathered grey: blue-grey sides that the warm
light turns neutral, paler tops, warm pale rims on the upward edges, a darker foot. No moss, no ground pad, no cast
shadow in the mesh or the paint.

## Files

| File | What |
|---|---|
| `pebbles_st001.glb` | REVIEW. sha256 `0318d5bd84006d2b37347b0e055e3ec8523d1ba7e011eeac3ba8d995ba38dcb2`, 497,724 bytes |
| `pebbles_st001.blend` | editable source (the builder's saved scene) |
| `pebbles_st001_build_info.json` | per piece and shell: planes, soft maximum, ellipsoid, break and wear planes, grid, noise, triangles, translation, gap; palette; paint stats; bake settings |
| `manifest_st001.json`, `verify_st001.json` | input and report of the shared ENV-004 verifier (PASS) |
| `check_st001.json` | geometry checks on the re-imported GLB (PASS) |
| `st001_measures.json` | colour and luma measures, painting and frames |
| `pebbles_st001_material_manifest.json` | material, image, palette, paint recipe |
| `st001_manifest.json` | named part manifest, hashes of every file and script, pivot, provenance, licence (PASS) |
| `st001_comparison.png` | comparison sheet: painting crops and each piece alone at the same scale, the three together on dirt and in grass, each piece at 600 px per metre, measures |
| `st001_play.png` | each piece alone at 112.5 px per metre: front, side and low views, warm, native warm, clay and mask, 4x nearest |
| `st001_detail_{a,b,c}.png` | each piece at 600 px per metre: front, reverse and low views, warm and clay |
| `st001_grounds.png` | the three together on clay, dirt and grass proxies at 112.5 px per metre, three views, with the painting crops |
| `renders/` | all 76 frames and `st001_frame_layout.json` (pivot pixel per frame) |

Five essential frames: `renders/set_packet_color_front.png` and `renders/set_packet_clay_front.png` (reference view,
the play camera), `renders/set_packet_color_alt.png` and `renders/set_packet_clay_alt.png` (alternate, 25 degrees down
from the back left), and `st001_comparison.png`. The three pieces are moved apart along x (0.75 m) for these frames
only.

Scripts in `../scripts/`: `build_pebbles_st001.py` (builder), `check_st001.py`, `render_pebbles_st001.py`,
`st001_sheet.py`, `st001_material_manifest.py`, `st001_manifest.py`; shared from `../../ENV-004/scripts/`:
`export_glb.py`, `verify_prop.py`.

## Dimensions, triangles, pivot

Godot metres from the re-imported GLB: width x (the long side), height y, depth z, across the whole piece. Codex's
range: 0.34 to 0.43 m wide, 0.12 to 0.18 m tall, 0.21 to 0.31 m deep.

| Piece | Width | Height | Depth | Triangles | Shells | Stone alone (W x H x D) | Gap stone to chip |
|---|---|---|---|---|---|---|---|
| `ST001_A` | 0.352 | 0.152 | 0.233 | 1,610 | 2 | 0.302 x 0.152 x 0.233 | 7.0 mm |
| `ST001_B` | 0.359 | 0.126 | 0.270 | 1,614 | 3 | 0.343 x 0.126 x 0.261 | 7.0 and 7.0 mm |
| `ST001_C` | 0.360 | 0.157 | 0.276 | 1,550 | 1 | 0.360 x 0.157 x 0.276 | none |

Total 4,774 triangles (under 5,000): stones 1,400 to 1,550, satellite 160, chips 120 and 94. Each piece's pivot is the
centre of its own horizontal bounds on the ground (bounds centred on the origin within 0.5 mm), and every shell's
lowest point is at y = 0; glTF Y up, front towards +Z (Godot +Z), long side along x; identity transforms on the root
`ST001` and on the three parts; all three at the origin, so they overlap in the file. One material `st001_stone`
(roughness 0.88, metallic 0, specular 0.2, no normal map, smooth vertex normals), one embedded 1024 px albedo, one UV
atlas over the three pieces (painted coverage 58.6 % of the atlas, islands packed with a margin of 0.006 of the atlas
and an 8 px dilation; no texel centre is covered by two faces). No scripts, colliders, cameras, lights, rig or
animation.

## How it is built

`build_pebbles_st001.py`, Blender 3.5.1 and numpy, seed 3, run on one thread (`-t 1`):

- Each shell (a stone or a chip) is a convex polytope: 8 to 12 planes, each given by its outward direction (azimuth,
  elevation) and distance, joined by a soft maximum (log-sum-exp, k = 8 to 9 mm on the stones, 2.2 to 2.8 mm on the
  chips). On the stones 8 % of an ellipsoid field is blended in so the faces bulge a little. The flat bottom joins by
  a 6 mm polynomial soft maximum. C's worn shoulder is two chamfer planes joined by a 25 mm soft maximum; C's break
  plane joins last with 3.5 mm.
- Two octaves of smooth noise (about 1.5 and 0.6 mm on the stones, 0.3 to 0.5 mm on the chips) make the faces a little
  uneven, fading out over the lowest 25 mm so the foot stays flat.
- The field is sampled on a 2.5 mm grid (1.2 mm for chips), turned into triangles by marching tetrahedra, welded,
  smoothed twice lightly and reduced by Blender's collapse decimation.
- Each chip moves straight towards or away from its stone until the nearest vertex gap is 7 mm; then every shell is
  grounded (lowest point at 0) and the piece's horizontal bounds are centred.

## Paint

One albedo, composed in numpy for each painted texel (the pieces moved 1.0 m apart for the bake): ambient occlusion at
3 cm and 15 cm (96 samples), the object normal, the position and a per-vertex shell index. From the shell's own field
the builder computes the convexity at the texel (the Laplacian of the field without noise, 3 mm steps) and, on C, the
distance to the break plane. Palette (sRGB): mid `9CA0A4`, cool `74808B`, light `E0E2E0`, chip `F0E9D8`, break
`D2D0C8`, fleck `D4D4D0`, foot `55534E`, deep `43423F`.

- Stone: the mid colour times a set tone per shell (A 1.0, B 0.80, C 0.97, satellite and chips 0.96 to 1.04), a broad
  soft noise (7 per metre) of 12 %, a finer mottle of 4 % and a mineral tint of 3.5 % between a little warmer and a
  little cooler.
- Steep sides 60 % towards the blue-grey cool colour; faces that look up 45 % towards light. Faint pale flecks (12 %).
- Chipped rims: convex bevels (Laplacian 12 to 40 per metre) that face up, above the lowest 12 to 35 mm, 75 % towards
  the warm pale chip colour. Upright edges between side planes are left plain.
- C's break face 85 % towards the paler break colour. Chips and the satellite 25 % towards chip.
- Foot: the lowest 30 mm of a stone (10 mm of a chip) up to 55 % towards foot; soft local depth up to 50 % towards
  deep. No light direction or cast shadow is painted.

Four test builds before this one, each measured at play scale against the painting:

1. Specks and a warm mid grey: the stones read sandy and busy (A front warm median `B1A07F`, painting `A89E87`).
2. No specks, cooler sides, lighter tops: still cream under the warm light; B front median luma 187 against 158 and
   166 in the painting.
3. Blue-grey sides, pale rims on convex edges, a set tone per shell: A front `AC9D80`, close; B still light.
4. Cooler mid, B tone 0.80, rims only on upward edges (the upright side edges had read like cut facets). This is the
   delivered paint.

The geometry was also changed before painting: the first preview blended 25 % of an ellipsoid with gentler side
planes and gave soft domes; the delivered planes stand steeper with flatter tops and only 8 % ellipsoid.

## Checks

`verify_st001.json` (shared verifier on the GLB and a fresh import): PASS. One root, three named parts, one material,
no cameras, lights, animation or skins, no external image, UVs, normals and tangents present, grounded.

`check_st001.json` (re-imported GLB, vertices joined by position): PASS.

| Piece | Shells (recorded) | Open edges | Volumes | Stone share | Self-crossing pairs | Shell lowest points | Flat foot share | Crease angle p99 / max |
|---|---|---|---|---|---|---|---|---|
| `ST001_A` | 2 (2) | 0 | 5,586 and 55 cm3 | 99.0 % | 0 | 0.0 and 0.0 mm | 98.2 % | 48 / 61 degrees |
| `ST001_B` | 3 (3) | 0 | 5,978, 26 and 12 cm3 | 99.4 % | 0 | 0.0, 0.0 and 0.0 mm | 98.3 % | 48 / 62 degrees |
| `ST001_C` | 1 (1) | 0 | 8,687 cm3 | 100 % | 0 | 0.0 mm | 98.6 % | 50 / 63 degrees |

Self-crossing is tested over the whole piece, so a chip touching or entering its stone would count. The flat foot
share is the plan area of the stone's vertices within 2 mm of the ground as a share of the stone's whole plan
outline; the check fails under 20 %. The largest crease angles sit at the rim of the flat foot, where decimation
leaves long triangles.

Reproducibility: two separate builds, each run with `-t 1` and re-exported by `export_glb.py` with `-t 1`, give the
same GLB byte for byte.

## Colour against the painting

Play scale (112.5 px per metre). Painting: grey stone pixels inside tight boxes round Codex's two points (max - min
under 55, luma over 60, not green; the selection is in `st001_measures.json`). Frames: the pixels the mask frame marks
as stone, each piece alone on the dirt proxy. Native warm is the T003 native proxy (warm sun with shadows plus
unoccluded ambient, no bounces), the nearest stand-in for Godot without SSAO. Luma 0.2126 r + 0.7152 g + 0.0722 b.

| Source | Pixels | Luma p5 / p25 / p50 / p75 / p95 | Median colour |
|---|---|---|---|
| painting stone on the path (x 1178 to 1256, y 752 to 806) | 1,567 | 85.6 / 116.9 / 158.4 / 197.2 / 237.0 | `A89E87` |
| painting stone in the grass (x 752 to 850, y 926 to 990) | 2,157 | 93.4 / 109.5 / 165.6 / 190.6 / 237.5 | `B0A58B` |
| `ST001_A`, front, native warm | 677 | 92.1 / 100.5 / 151.3 / 200.1 / 221.2 | `9C9884` |
| `ST001_B`, front, native warm | 802 | 84.3 / 117.6 / 174.7 / 182.0 / 202.2 | `BAAE94` |
| `ST001_C`, front, native warm | 907 | 91.7 / 98.6 / 152.6 / 203.0 / 212.8 | `9E9986` |
| `ST001_A`, front, warm | 677 | 93.9 / 107.1 / 153.3 / 197.0 / 217.4 | `A49981` |
| `ST001_B`, front, warm | 802 | 88.1 / 120.1 / 171.7 / 177.9 / 198.6 | `B7AB92` |
| `ST001_C`, front, warm | 907 | 95.3 / 105.8 / 155.9 / 198.8 / 209.0 | `A69B84` |
| the three on dirt, front, native warm | | | `AAA089` |
| dirt proxy round the three, front, native warm | | | `DFBB74` |

## Size against the painting

Codex measured the game capture at 1440 px wide against the painting's 2048 (0.703), so the comparison sheet shows the
painting crops at 0.703 x 4 next to the frames at 4x. At that scale the painted stone on the path is 68 px wide
(0.425 m) and the one in the grass 82 px (0.512 m). ST001 follows Codex's range: 0.352 to 0.360 m across the whole
piece, the lower third of 0.34 to 0.43 m.

## Frames

Blender Cycles, 96 samples, Standard view transform, orthographic cameras; light rig as the TW001 frames (warm sun
`ffe2b7` at 1.41 x pi from Godot rotation (-50, -109), shadowless fill, sky gradient). Cameras: front 39.8 degrees
down (the play camera), side 35 down turned 31 degrees right, low 6 down from the front, reverse 35 down from behind,
alt 25 down from the back left. Grounds (frame proxies, not in the GLB, not the game's ground): clay (grey plane,
pieces in grey clay), dirt (albedo `BEAD7C`, the same plane as the TW001 frames; the painting's lit soil next to the
path stone measures `E7BE7E`) and grass (the dirt under proxy blades 4 to 9 cm, albedo `8E9A3C`, with three bare
patches). The three pieces are scattered for the trio frames (A at x -0.66 turned 8 degrees, B at 0.02 forward turned
-14, C at 0.68 turned -22) and in a row 0.75 m apart for the set frames.

## Issues

1. **Smaller than the painted stones.** 0.35 to 0.36 m across against 0.43 and 0.51 m at the capture scale. The
   sizes follow Codex's range; a local scale of about 1.2 to 1.4 on placement would match the painting.
2. **B lighter than the painting.** B's broad top faces the light, so its median luma is 172 to 175 against 158 and
   166. A and C sit at 151 to 156.
3. **Brightest tops below the painting.** Luma p95 is 198 to 221 against 237 in both painted stones, where the lit top
   planes are near `F4ECD5`.
4. **Faceted footprints.** Each stone has 7 or 8 side planes. From the front the upright edges between them show as
   soft vertical creases; the painted stones have smoother sides. The rims are no longer lit on those edges.
5. **Chips at play scale.** A 7 mm gap is under one pixel at 112.5 px per metre, so the satellite and the chips read
   as small bumps on the stone's outline at the play camera; they separate at 600 px per metre. In the proxy grass
   (4 to 9 cm blades) the chips are mostly hidden.
6. **Flat feet take atlas space.** The flat bottoms are about a third of the painted texels. Only the visible faces
   need paint, so a revision could shrink the bottom islands and raise texel density on the sides and tops.
7. **No moss or plants.** The painted path stone has a yellow-green tuft at its right foot and the grass stone yellow
   flowers at its foot; ST001 is bare stone, as asked.
8. **Single-pixel bright dots in a few clay frames.** Cycles noise on the shaded clay (no denoiser), for example in
   `renders/detail_c_clay_low.png`; the mesh has no loose parts there (one shell, check PASS).
9. **Not Godot.** All frames are Blender Cycles with stand-in grounds and proxy grass; the native look needs Codex's
   import.

## Proposed next action

Codex imports `pebbles_st001.glb` natively, places the three pickups on the path and at grass edges in place of the
repeated domes, and reviews them at the play camera, including size against the painted stones (a local scale of about
1.2 to 1.4 is a quick native test) and whether B's top reads too light. If B is too light or the side planes read as
facets, the next change Fable would make is a paint and plane revision of the same three pieces inside the same
triangle budget: B's tone lower, fewer and softer side planes. Stopped here for native review.

## Provenance and licence

Authored procedurally by Fable (Claude production session) in this repository with Blender 3.5.1 and numpy, seed 3.
No third-party mesh, texture, scan, generator output or purchased asset; no paid service. The approved painting is
read from Codex's branch at run time for measurement and comparison only; it is not copied into this packet and not
sent anywhere. Project-owned work made for this repository.
