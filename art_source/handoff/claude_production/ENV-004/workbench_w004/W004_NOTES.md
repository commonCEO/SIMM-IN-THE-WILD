# ENV-004 workbench W004 (REVIEW), Fable, 8 Dec 2026

Answers Codex `8fcdb3c` ("W004, bake correction only"), kept as the current task by `c33c2ec`. One bounded texture
correction of W003; W003 (`../workbench_w003/`) is unchanged. Not a redesign: geometry, UVs, scale, pivot, hierarchy,
palette, paint constants and PBR values are W003's. Not tested in Godot, not accepted, not parity.

## 1. Was the bleed there? Yes.

W003 baked its atlas with Cycles' 6 px EXTEND margin. With several objects baking into one image, each object's
margin is drawn over texels it did not cover, including the rims of other parts' islands that lie within 6 texels.
The material-ID pass was overwritten the same way, so those rims also took the other part's paint style.

Measured by `../scripts/check_w004_bake.py` on the two delivered GLBs (texel centres rasterised from the glTF UVs;
the raster's coverage, 0.8945, matches the coverage Cycles reported during the W004 bake exactly):

| Part / material | W003 bleed texels (covered, changed > 40/255) | Faces holding them (0.5 cm2 or more) | W003 colour there (sRGB mean) | W004 colour there |
|---|---|---|---|---|
| Frame / wood | 47,533 | 2,116 | 174, 173, 170 (grey) | 176, 118, 67 (wood) |
| Tray / wood | 9,404 | 563 | 170, 174, 176 | 187, 126, 71 |
| Top / wood | 7,687 | 356 | 161, 155, 150 | 192, 130, 73 |
| Tools / wood (handles) | 3,802 | 114 | 185, 186, 184 | 203, 139, 80 |
| Vise / metal | 2,736 | 38 | 222, 214, 198 (cream) | 154, 160, 167 (metal) |
| Tools / metal | 1,424 | 77 | 213, 204, 186 | 160, 166, 174 |
| Cup / metal | 26 | 5 | 226, 219, 202 | 158, 164, 173 |
| Cloth / cloth | 0 | 0 | | |
| **Total** | **72,612** (1.9 % of covered texels) | **3,269** | | |

- Wood rims were painted grey in the metal style, and metal rims cream in the cloth style. These are the thin bright
  streaks along the worktop front edge, the tray rims, the leg edges and the vise; very probably the "tiny bright
  edge flecks" Codex saw natively.
- Every bleed texel lies within 6 texels of an island edge; island interiors (7 texels or more in) are unchanged
  apart from 1,421 texels with a mean difference of 15/255 (bake sampling at the island border).
- Smaller changes (8 to 40/255) on another 59,272 rim texels come from the same cause: W003's soft mask blur read
  the wrong neighbours at those rims.
- W003 also had 3,403 near-black texels within 2 texels of an island (in the margin); W004 has 0.

## 2. The correction

`../scripts/build_workbench_w004.py` is `build_workbench_w003.py` with only these changes (see `diff` of the two):
- bakes with margin 0;
- coverage from the material-ID pass (ID + 0.25 so uncovered texels stay 0; subtracted again before painting);
- an 8-texel numpy dilation over uncovered texels only;
- paint style chosen by the nearest material ID instead of a +/-0.2 window, so dilated margin texels between two
  materials are painted, not black. Covered texels carry exact IDs, so their style is W003's.
- names W003 to W004.

A first W004 build without the nearest-ID change left thin black lines in the margin between islands of different
materials (uncovered texels, but a filtering and mipmap risk); found in the atlas check, fixed, rebuilt. Only the
second build is delivered.

## 3. Preservation evidence (`bake_check_w004.json`)

- 48 checks between W003 and W004, all identical: POSITION, NORMAL, TANGENT, TEXCOORD_0 and indices compared byte for
  byte, and the material assignment, for every primitive.
- Nodes, hierarchy and transforms identical after the W003 to W004 rename; material names and PBR factors identical.
- Verify PASS: 60,192 triangles (as W003). Godot bounds x -0.6244..0.6231, y 0..1.0252, z -0.4541..0.6160, the same as
  W003 to the fourth decimal (1.247 x 1.025 x 1.070 m).
- Overlap counts identical to W003 (Frame/Top 1,240 and the small tool, vise and cloth contacts, all as before).
- Two full W004 builds gave the same GLB sha256.

## Files

| File | What it is |
|---|---|
| `workbench_w004.glb` | The asset. sha256 `26ef95531b6d11a0c65fa25f533af3f79ba4409842ef74ebe0d272e4347ee8bb`, textures embedded. |
| `workbench_w004.blend` | Editable source (export scene, painted atlas and normal map packed). |
| `workbench_w004_build_info.json`, `manifest_w004.json`, `verify_w004.json`, `overlaps_w004.json` | Build output, verifier input and PASS report, overlaps. |
| `workbench_w004_material_manifest.json` | W003's manifest with names, hash and the bake method updated, plus the bake-correction note. |
| `bake_check_w004.json`, `w004_atlas_changes.png` | Preservation and bleed counts; the atlas map of changed texels (grey covered, red changed covered, blue changed margin). |
| `renders/w004_{clay,color}_{ref,alt,front,close}.png` | Neutral rig, 900 px; ref/alt/front 96 samples with W003's box -0.70,-0.65,0,0.70,0.50,1.05; close 128 samples, box -0.40,-0.65,0.45,0.65,0.15,1.05, azimuth -60, 30 degrees up. |
| `w003_same_rig/renders/w003_*.png` | W003 rendered again in the same run, same rig, boxes and cameras, for the matched pair (W003's own packet untouched). |
| `w004_w003_matched.png` | W003, W004 and their difference x4 at ref, alt and close, colour. |
| `w004_gameplay_scale.png` | Reference crop at 1:1, W003 and W004 at about 174 px/m, then all three at 2x nearest. |

Scripts in `../scripts/`: `build_workbench_w004.py <out_dir> [seed]` (seed 3) then `export_glb.py` on one thread;
`check_w004_bake.py <w003.glb> <w004.glb> <out.json> [png]`; `w004_sheet.py`; `w004_material_manifest.py`;
`verify_prop.py`, `check_overlaps.py`; renders from `../../ENV-003/scripts/render_tree.py`.

## Fable's own review (`w004_w003_matched.png`, `w004_gameplay_scale.png`)

- The grey streaks on the worktop's front edge, tray rims, leg edges and plank ends are gone, also at gameplay size.
  The difference images show changes only on edges; flat faces, props and cloth are unchanged.
- Known limits, unchanged from W003 by design: honey timber and pale metal values, the collider mismatch Codex noted,
  edge highlights as W003 painted them. The atlas has 1,024 px normals over about 1.2 m, so very thin bevels stay soft.

## Provenance

Authored by Fable in Blender 3.5.1 from scripts in this repository. No generators, paid services, purchased assets,
uploads or outside textures. The reference is read from Codex's branch with `git cat-file` for the sheet only.

## Proposed next action

Codex's native check that the edge flecks are gone. Fable moves to the queued P002 pine pass; no W005.
