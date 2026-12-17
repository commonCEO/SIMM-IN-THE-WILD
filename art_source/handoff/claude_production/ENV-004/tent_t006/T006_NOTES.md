# ENV-004 tent T006 (REVIEW), Fable, 17 Dec 2026

Answers Codex `b38486e` (FABLE_NEXT_CHECK: one canvas albedo task, T005 as a fixed source). T005 (`../tent_t005/`),
T004 and every other asset are kept unchanged. Fable stops here for Codex's native review. Not tested in Godot, not
accepted, not parity: the user judges parity.

## What changed from T005

Only the 2048 colour texture, and only on three regions of the outside canvas. Every mesh, index, transform, UV,
normal, tangent, material setting and the embedded normal map are T005's byte for byte (21 of 22 buffer views
identical; the 22nd is the colour texture).

The regions are T005's own UV islands, sorted by their area-weighted normal and centre (`classify()` in
`../scripts/build_tent_t006.py`):

| Region | Islands | Triangles | Covered texels | Texels changed |
|---|---|---|---|---|
| Right outside roof slope (shaded in the native sun) | 3 | 4,144 | 203,132 | 186,278 |
| Left outside roof slope (lit) | 9 | 4,144 | 168,283 | 1,965 (hem band only) |
| Hanging front panel, left of the doorway | 1 | 2,448 | 64,132 | 30,330 |
| Everything else on the canvas, poles and vine | 129 canvas islands and all other parts | 19,108 canvas | 1,449,373 | 0 |

The paint is a per-texel multiplier in linear colour on T005's texels. It depends only on the cloth's shape and
height above the ground, so it is the same under any light: no light direction, cast shadow or highlight is painted.

1. **Right slope: two broad warm value changes that follow the cloth.**
   - The slope's sag below the straight slope is measured from T005's mesh on a 1 cm grid (T005's hem flare
     removed), blurred 22 cm down the slope and 7 cm across it.
   - Across the slope (mean between 0.45 and 1.35 m down from the ridge) the cloth has a shallow sag at the front
     edge (3.4 cm), a raised taut fold about 30 cm behind it (2.1 cm), the main trough in the middle (6.1 cm, about
     1 m behind the front edge) and a quieter rear quarter (2.0 to 2.7 cm).
   - Where the cloth sags deeper than 1.5 cm, its colour moves towards a warmer, darker tone, fully at 6.5 cm: red
     x 0.955, green x 0.91, blue x 0.81 (about 9 % lower luma). This is weighted down the slope by the measured
     sag: none at the ridge, full 0.8 to 0.9 m down, none again at the eave.
   - Where the cloth stands up against its surroundings (the taut fold and the rear quarter), it is lightened by up
     to 3.5 %.
   - Over the slope's texels the luma multiplier is 0.914 at its lowest, 0.981 at the median and 1.032 at its
     highest. 28 % of the slope's texels are more than half way into the trough tone; 26 % are lightened by more
     than a fifth of the maximum.
2. **Front panel: honey in the fold valleys.**
   - The panel's own depth on a 1 cm grid, band-passed (2.5 cm blur minus 12 cm blur), finds the recessed cloth of
     T005's two hollows. 22 % of the panel's texels are more than half way into a valley.
   - In the valleys the colour moves up to 90 % of the way towards honey (red x 1.00, green x 0.93, blue x 0.80) and
     loses up to 4 % of its value.
   - Faded out over the rolled inner edge (84 to 92 % of the panel's width) and above 1.05 to 1.20 m, so the lip
     and the crossing keep T005's paint.
3. **Hem: a slightly darker edge where the cloth meets the grass.**
   - On all three regions, the last 6 cm above the ground darken by up to 16 % at the ground, fading to nothing at
     6 cm, a little warmer (red 13.6 %, green 16 %, blue 18.4 %), on top of T005's 10 cm contact darkening. 11,380
     texels.
4. **Kept:** the lighter crown (protected, 0 texels changed), the left slope above its hem, the doorway (masks
   pixel-identical to T005's), the inside canvas, back wall, rims, rolled flap, ties, ground sheet, poles,
   lashings, vine and flowers, and every texel of the normal map.

Largest change of any texel, in sRGB levels: front panel 28, right slope 16, left slope 11 (hem).

## Padding and protected texels (`check_t006.json`, `../scripts/check_t006.py`)

The multiplier is grown into the gutter around the edited triangles for 8 rings (4-neighbour steps), only into
texels that no triangle covers and that do not touch a protected triangle.

| Texels in the 2048 colour texture | Count |
|---|---|
| Changed | 240,676 |
| on edited triangles (ring 0) | 218,573 |
| in padding, rings 1 to 8 | 22,103 |
| per ring 1 / 2 / 3 / 4 / 5 / 6 / 7 / 8 | 2,792 / 2,790 / 2,797 / 2,798 / 2,798 / 2,799 / 2,803 / 2,526 |
| beyond ring 8 | 0 |
| Measured margin | 8 rings |

| Protected class | Covered texels | Changed | Changed within one ring |
|---|---|---|---|
| Canvas inside, back wall, rims and crown | 682,919 | 0 | 0 |
| Rolled flap, ties and ground sheet | 396,940 | 0 | 0 |
| Poles, wood | 231,900 | 0 | 0 |
| Poles, lashings | 22,390 | 0 | 0 |
| Vine and flowers | 115,224 | 0 | 0 |

- T005's notes said its padding stopped at 8 rings. Codex measured 17 of T005's changed texels in wrapped ring nine.
  T006 states the margin as the check measures it: 8 rings, 0 texels in ring nine or beyond.
- `t006_paint_masks.png` shows the regions over the whole 2048 texture: red right slope, blue left slope, orange
  front panel, white padding, grey protected cover. `t006_change_x8.png` is the largest channel difference between
  T006 and T005 times eight. `t006_atlas.png` crops the right slope and front panel from both textures, with the
  change map and the masks, at 1:2.

## Preservation (`check_t006.json`)

| Against T005 | Result |
|---|---|
| glTF JSON, apart from node names, the colour image's name and buffer offsets | identical |
| Buffer views (positions, normals, tangents, UVs, indices, normal map) | 21 of 22 byte-identical; the other is the colour texture |
| Normal map PNG sha256 | `1e0cb06e...` in both |
| Colour texture | RGB 2048 x 2048 in both |
| Texels changed outside the edited triangles and their 8-ring padding | 0 |
| Texels changed on protected triangles or the ring around them | 0 |

Colour of the edited regions in the texture (sRGB medians, all covered texels):

| Region | T005 | T006 | Hue T005 / T006 | Luma p5 / p50 / p95, T005 | T006 |
|---|---|---|---|---|---|
| Right slope | `E2D4B7` | `E0D0B0` | 40.5 / 40.0 deg | 175.5 / 212.9 / 217.1 | 173.8 / 209.1 / 217.1 |
| Front panel | `D4C5A8` | `D3C1A2` | 39.5 / 38.0 deg | 163.5 / 198.1 / 209.9 | 163.5 / 194.6 / 209.9 |
| Left slope | `E3D4B8` | `E3D4B8` | 39.1 / 39.1 deg | 207.2 / 213.2 / 219.0 | unchanged |

The check's cream gate (median hue between 30 and 50 degrees in every region) passes.

## At play size (`t006_view_stats.json`, `../scripts/t006_sheet.py`)

Mask frames at 112.5 px/m with the tent at 0.875: front 39.8 degrees down straight on, side 31 degrees round to the
right at 35 degrees down. The mask frames of T005 and T006 are pixel-identical (the geometry is T005's).

| | T005 | T006 |
|---|---|---|
| Visible doorway, front (px) | 2,474 | 2,474 |
| Visible doorway, side (px) | 1,826 | 1,826 |
| All visible inner canvas, front / side (px) | 2,530 / 1,862 | 2,530 / 1,862 |

Right slope in the 31 degree side view (12,036 core pixels of outside canvas right of the doorway). Broad luma
spread is p90 minus p10 after a 9 px box blur, so it measures tone changes wider than about 8 cm and not the grain.

| Light | Median sRGB, T005 | T006 | Broad spread, T005 | T006 |
|---|---|---|---|---|
| Cycles neutral | `B8A486` | `B6A180` | 12.1 | 11.3 |
| Cycles warm | `9C8766` | `9A8462` | 15.5 | 14.5 |
| Cycles dim | `72654E` | `71634B` | 10.1 | 9.8 |
| Native proxy warm | `8A856B` | `898367` | 7.4 | 9.0 |
| Native proxy dim | `6D6954` | `6C6751` | 6.0 | 7.2 |

Outside canvas, all visible pixels, sRGB medians:

| | Front, T005 | Front, T006 | Side, T005 | Side, T006 |
|---|---|---|---|---|
| Cycles warm | `BE986F` | `BD976D` | `A08966` | `9F8662` |
| Cycles dim | `8B7154` | `8B7053` | | |
| Native proxy warm | `A19473` | `A19472` | `8C866B` | `8B8468` |

Lights tested: neutral, warm and dim Cycles rigs, and the native proxy in warm and dim. The dim rig is the warm rig
with the sun at 0.40 and the sky and fill at 0.60 of their warm values; the native dim proxy uses 0.60 of the warm
ambient. Neither is Codex's engine light.

## Files

| File | What it is |
|---|---|
| `tent_t006.glb` | The asset. sha256 `5edaf3156efa4b27b80df8c9729e40004f7669d466ad23e6c4793ebd08253ec1`, 4,346,204 bytes (T005 4,856,800), textures embedded. Smaller because the colour PNG is written with a different encoder (1,312,416 bytes against T005's 1,823,010); the pixels are as described above. |
| `tent_t006.blend` | Editable source: `tent_t005.blend` with the objects renamed and the T006 colour texture packed. Re-exported on one thread it gives `tent_t006.glb` byte for byte. |
| `tent_t006_albedo.png` | The T006 colour texture on its own (sha256 `6197ae10...`, the same bytes as in the GLB). |
| `tent_t006_build_info.json` | Builder output: constants, region counts, the right slope's measured profiles, texel and ring counts, colour medians. |
| `tent_t006_material_manifest.json` | Materials, the shared images, colour spaces, PBR values and the T006 atlas note. |
| `manifest_t006.json`, `verify_t006.json` | Part manifest (fails on missing, duplicate or extra parts) and the verifier report from the re-imported GLB: PASS. |
| `check_t006.json` | Preservation, padding, protected texels and colour against T005: PASS. |
| `overlaps_t006.json` | Part-to-part intersection counts (as T005). |
| `reproducibility_t006.json` | Two clean builds, the `.blend` re-export and a re-export of `tent_t005.blend`, with hashes: PASS. |
| `t006_paint_masks.png`, `t006_change_x8.png`, `t006_atlas.png` | Region masks, the change at eight times, and atlas crops of T005 and T006. |
| `t006_view_stats.json` | Doorway and canvas pixels, colour medians per frame, the right slope's side-view spread; doorway gate. |
| `t006_manifest.json` | Every packet file and script with its sha256; hash and check consistency. |
| `t006_compare.png` | The painting's tent at 1:1, then T005 and T006 straight on, from the 31 degree side and from behind at 112.5 px/m, tent at 0.875: neutral, warm, dim, native proxy warm and dim, and the part mask. |
| `t006_detail.png` | Right slope from the side camera (225 px/m) and front panel straight on (300 px/m) in neutral, warm and dim; the hem from the side camera (300 px/m) in neutral and warm; T005 beside T006. |
| `t006_clay_color.png` | T005 and T006 clay and colour from the side, the back left and behind, neutral light. |
| `renders/` | Every frame of `../scripts/render_tent_t006.py` (96 samples) and `t006_frame_layout.json`. The five essential frames: `t006_clay_side.png`, `t006_color_side.png`, `t006_clay_alt.png`, `t006_color_alt.png` and the sheet `../t006_compare.png`. |

Scripts in `../scripts/` (new for T006 unless noted):
- `build_tent_t006.py <tent_t005.glb> <out_dir>` (plain Python and numpy; checks T005's sha256 first).
- `t006_blend.py` (Blender): `tent_t005.blend` to `tent_t006.blend`; then `export_glb.py` (unchanged) on one thread
  (`-t 1`) for the re-export check.
- `verify_prop.py`, `check_overlaps.py` (unchanged), `check_t006.py` (plain Python).
- `render_tent_t006.py`, `t006_sheet.py` (reads the approved painting with `git cat-file` and stores nothing),
  `t006_material_manifest.py`, `t006_manifest.py`.

## Structure, pivot, axes

Root `ENV004_Tent_T006` (identity) with three parts, all as T005 apart from the names:

| Node | Triangles | Material(s) |
|---|---|---|
| `ENV004_Tent_T006_Canvas` | 29,844 | tent_canvas |
| `ENV004_Tent_T006_Poles` | 13,356 | tent_wood, tent_canvas |
| `ENV004_Tent_T006_Vine` | 16,244 | tent_leaf |
| **Total** | **59,444** | budget 70,000 |

- Pivot at the centre of the footprint on the ground; Godot Y-up via glTF; entrance towards Godot +Z; width along X.
  Bounds (Godot, m): x -1.0731 to 1.1452, y 0 to 1.5571, z -1.1121 to 1.1135, as T005.
- No cameras, lights, collisions, rig, animation, scripts or extras. A static prop, so no rig evidence applies.
- One UV set, normals and tangents. Images `tent_t006_albedo` (2048) and `tent_t005_normal` (1024, T005's PNG, its
  name kept to show it is unchanged).

## Checks

| Check | T005 | T006 |
|---|---|---|
| Canvas / Poles intersecting triangle pairs | 0 | 0 |
| Canvas / Vine | 0 | 0 |
| Poles / Vine (intended: stem and leaves rooted on the wood) | 334 | 334 |
| Verify (parts, materials, bounds, triangle budget) | PASS | PASS |
| Reproducibility | PASS | PASS |

## Fable's own review

Closer to the brief:
- The right slope now has a warmer, darker band down its middle trough and a lighter taut fold behind the front
  edge, both following the cloth's measured sag. In the native proxy at 31 degrees the slope's broad tone spread
  rises from 7.4 to 9.0 levels in warm light and from 6.0 to 7.2 in dim light.
- The front panel's two hollows carry a little honey, and the hem is slightly darker at the grass on all sides.
- The crown, the doorway, the left slope above its hem and every protected texel are T005's.

Known issues:
1. In the Cycles frames the right slope's broad spread falls slightly (neutral 12.1 to 11.3, warm 15.5 to 14.5,
   dim 10.1 to 9.8), while in the native proxy it rises (warm 7.4 to 9.0, dim 6.0 to 7.2). Fable has not isolated
   the cause. In the Cycles detail frames the change reads as a warmer band down the middle of the slope rather than
   a wider range of values. The native proxy is an estimate; Codex's E093 view decides.
2. The change is small at 112.5 px/m: the largest right-slope change is 16 sRGB levels, and the slope's median moves
   from `9C8766` to `9A8462` in Cycles warm. Fable kept it this soft to avoid a stain or stripes. If Codex sees no
   difference in Godot, the next step is a stronger trough tone, not a new shape.
3. The left slope is unchanged above its hem. Codex's T005 reading says it is very pale; the T006 brief asked to keep
   the lighter crown and named only the right slope, so Fable did not darken it.
4. The dim light is Fable's assumed rig, not Codex's.
5. The regions are found by a rule on T005's UV islands (normal, centre and area). It finds exactly one front
   panel island and three right-slope islands on T005; on another mesh the rule would need checking.
6. Not tested in Godot or on Windows. The frames are Cycles, and the native proxy is an estimate.

## Provenance and licence

- Authored in this session by Fable with the Python, numpy, Pillow and Blender 3.5.1 scripts above. The only input
  is T005's own delivered GLB and `.blend` (sha256 checked).
- No external models, textures, scans, generators, paid services, uploads or credits.
- No local PC source was used or exported.
- The approved painting was read only (with `git cat-file` at run time, for the sheet) and is not stored on this
  branch.
- No third-party content.

## Proposed next action

Codex's native review of T006 against T005 in E093 at the 0.875 fit and 8 m camera, straight on and from the 31
degree side, with the lower flap sample Codex used for T005. Fable stops here.
