# ENV-003 O006: targeted geometry fill of the exposed interior cores

Fable, 8 December 2026. Answers Codex `c05a4bc` ("NEXT O006 TARGETED GEOMETRY FILL ONLY").
Status: REVIEW candidate for Codex's native source-controlled review. Not parity, not accepted, not for runtime
adoption. The user remains the final parity judge. CONTROL is the unchanged O005-LOOK
(`../oak_o005_look/oak_o005_look.glb`); O001 to O005 and O005-LOOK are kept unchanged.

## What is in this folder

| File | What it is |
|---|---|
| `oak_o006_review.glb` | Filled REVIEW mesh. sha256 `6644320bae0d339ddc55ee22043b893fe50addd45ce2d2e6fb06ed5e4612b608`, 2,716,144 bytes, **84,978 triangles** |
| `oak_o006.blend` | Editable source (compressed), sha256 `438ba40250a52bf641cb49f1d41c15928173cd051f655e9283f08a7379fdf7f6` |
| `oak_o006_clumps.json` | Updated clump metadata: 42 clumps (37 O005 + 5 fill, flagged `"fill": true`), Godot Y-up metres |
| `oak_o006_core_report.json` | Core ID pass numbers at every step, the five patches found and the fill clumps placed |
| `coremaps/` | Flat ID maps, control and O006, views ref_l, ref, ref_r, alt, front |
| `o006_held_geometry.json` | Triangle-by-triangle check against the control: what is held, missing and new |
| `manifest_o006_review.json`, `verify_o006_review.json` | Named-part manifest (O006 names, 85k cap) and verify report: PASS |
| `oak_o006_build_info.json` | Build parameters and counts |
| `renders/o006_*` | Clay and colour, front / ref / alt, 900 px, 96 samples, fixed box |
| `o006_same_camera.png` | CONTROL row above O006 row: clay and colour ref and alt, colour front |
| `o006_core_id_maps.png` | Core ID maps, control above O006, with the core share of each view |
| `o006_crown_crop.png` | 1:1 ref crown crops, colour and clay, control above O006 |
| `o006_gameplay_scale.png` | Reference oak crop at 1:1 beside control and O006 at 117 px/m |

The control renders are the committed `../oak_o005_look/renders/o005look_*`. Both sets were made by the unchanged
`render_tree.py` with the same camera box (-2.2,-1.8,-0.05 .. 2.2,2.2,4.6) and the same neutral light rig.

## Result: exposed core share (flat ID pass, 900 px)

Core share = exposed interior-volume pixels / (leaf + interior-volume pixels). The same pass, cameras and code
measure the control and O006.

| View | CONTROL (O005-LOOK) | After lobe A shrink only | After 5 fill clumps | **O006** |
|---|---|---|---|---|
| ref | 9.9% | 9.5% | 3.2% | **0.4%** |
| ref_l | 9.7% | 8.9% | 4.1% | **1.3%** |
| ref_r | 9.3% | 9.1% | 3.8% | **2.0%** |
| alt (reported, not a target) | 7.0% | 6.5% | 5.8% | **5.3%** |
| front (reported, not a target) | 6.6% | 6.1% | 4.3% | **2.1%** |

Target was under 3% in ref, ref_l and ref_r: met in all three. The control reads 9.9% here against 9.5% in the
O005 notes because this pass draws the inner layer at its real review LOD (20-triangle leaf), where O005's pass drew
every leaf at full shape; the method is now the same for both sides of this comparison.

As Codex asked, this is a geometric diagnostic, not an acceptance score. The clay and colour crops were inspected
too: the smooth dark dome that showed at the upper centre of the ref view is now leaves; see "Fable's own review".

## What was added, and nothing else

1. **Lobe A interior volume 15% smaller** (`CORE_SHRINK_A = 0.85`). Lobe A is the main dome, the central upper
   support volume. On its own this moved the ref share from 9.9% to 9.5% only: the patches are mostly gaps between
   clumps, not volume poking through.
2. **Five authored fill clumps.** Every exposed core pixel in ref, ref_l and ref_r (every second pixel) is traced
   back to its 3D point on the volume. The points are grouped with a deterministic k-means (farthest-point start, no
   random stream) into five patches. Each patch holding at least 6% of the points gets one clump: the normal O005
   recipes (two or three different G005b templates), set at 0.88 of the way from the lobe centre to the lobe surface,
   so it sits inside the existing crown surface, at 0.92 of an ordinary clump's scale. The recipe is the one least
   used by the four nearest existing clumps.

   | Patch (share of exposed points) | Lobe | Where (ref view) | Fill clump |
   |---|---|---|---|
   | 26.7% | A main dome | upper centre, just under the top clumps | 37, k1, 30 leaves |
   | 26.6% | F high right-back cap | upper right | 38, k1, 30 leaves |
   | 18.3% | B right shoulder | right side, mid height | 39, k2, 20 leaves |
   | 16.2% | C left shoulder | left shoulder | 40, k3, 30 leaves |
   | 12.3% | E small front lobe | the strip above the trunk fork | 41, k2, 20 leaves |

   That is 130 leaves, all full 64-triangle masters. These are the four places named in the O005-LOOK notes, plus
   the F cap, which the k-means split from the upper centre.
3. **56 full-size patch leaves** (64-triangle master, inner-leaf size 0.32 m) laid on the volume only at points still
   exposed after step 2, reference views first, at least 0.15 m apart, 3 cm off the volume. One round; it stopped at
   the triangle cap. They take the inner-layer colour rule (deep greens, not near black).

Held, checked triangle by triangle (`../scripts/check_held_geometry.py`, `o006_held_geometry.json`):

- trunk: 5,214 of 5,214 triangles unchanged;
- foliage: 67,780 of 67,860 control triangles unchanged. The 80 that changed are exactly lobe A's interior volume
  (resized). New: 11,984 = 130 x 64 (fill clumps) + 56 x 64 (patch leaves) + 80 (resized volume).

So all 37 O005 clumps, 960 outer leaves, 297 inner-layer leaves, the trunk, the pivot and the fit factors are
unchanged. The LOOK colour rule is unchanged: the existing leaves keep their exact palette cells, and the fill
clumps are coloured by the same rule from their own clump frames.

Bounds after re-import: 4.057 x 3.784 x 4.464 m (Blender Z-up), identical to O005 and O005-LOOK to the millimetre,
so the fill sits inside the envelope. Trunk base at origin, identity root, glTF Y-up, textures embedded, no cameras,
lights, skins or animation. Node names `ENV003_Oak_O006_Foliage` and `ENV003_Oak_O006_Trunk` under
`ENV003_Oak_O006`; materials `oak_foliage`, `oak_bark`, `oak_bark_moss` as before.

## Cost

| | CONTROL | O006 |
|---|---|---|
| Total triangles | 73,074 | **84,978** (+11,904) |
| Trunk | 5,214 | 5,214 |
| Foliage | 67,860 | 79,764 |
| Outer leaves (full) | 960 | 960 + 130 fill |
| Inner layer (mid, 20 tris) | 297 | 297 |
| Patch leaves (full) | 0 | 56 |
| Interior volumes | 6 x 80 | 6 x 80 |

That is just under Codex's "about 85k" ceiling. No game variant was exported, as briefed.

## Fable's own review (honest)

- Better: the smooth dark dome at the upper centre of the ref view is gone; the crown now reads as leaves all the way
  in at the reference angles. The silhouette and the bounds are unchanged, and the lobe junction gaps (where wood
  shows) are still open in clay.
- The alt view still shows core: 5.3%, mostly through the middle left and centre right. It was not a target view and
  the triangle cap was reached; a later pass could aim at alt with the same tool.
- The two biggest fill clumps (A and F) both drew recipe k1, so the top has two k1 groups near each other. Clump
  motifs still repeat across the crown, as before (not in scope).
- The crown is denser and a little more even in value at the top, so the lobe-to-lobe separation in the ref colour
  view is slightly softer than the control.
- Colour reads as before (side lobes and underside still darker than the reference); no colour work was done here,
  as briefed.
- The patch leaves are flat deep-green leaves lying on the volume; up close in clay they read as a lower leaf layer,
  not as balls, but they are the least authored part of this pass.

## Clump metadata

`oak_o006_clumps.json`: all 42 clumps with `centre`, `radius`, `up`, `lobe`, `recipe`, `leaves`,
`crown_height01` and `fill`, in exported glTF / Godot Y-up metres (identity root, trunk base at origin;
Godot (x, y, z) = Blender (x, z, -y)). `centre` is the mean of the clump's leaf centres; `radius` is the farthest leaf
tip from it. Clumps 0 to 36 are the O005 clumps, unchanged; 37 to 41 are the fill clumps. Patch leaves, the inner
layer and the interior volumes are not listed.

Correction to the O005-LOOK notes: they called `radius` the authoring radius. It has always been the farthest leaf
tip from the centre, as above. That note is corrected in place.

## Scripts and how to rebuild

- `../scripts/build_oak_o006.py` (new): the O005-LOOK builder with the clump placement and the LOOK colour rule
  turned into functions (same streams, same order), plus the ID pass, the shrink, the fill clumps and the patch
  leaves after the fit.
- `../scripts/check_held_geometry.py` (new): triangle-by-triangle held / missing / new count of two GLBs.
- `../scripts/o006_sheet.py` (new): the four sheets; reads the reference from Codex's branch with `git cat-file` at
  run time, resizes and crops only.
- `../scripts/render_tree.py`, `../scripts/verify_tree.py` (unchanged).

```bash
blender -b --factory-startup --python-exit-code 1 -P scripts/build_oak_o006.py -- oak_o006 O006 7
```

```bash
python3 scripts/check_held_geometry.py oak_o005_look/oak_o005_look.glb oak_o006/oak_o006_review.glb oak_o006/o006_held_geometry.json
```

```bash
blender -b --factory-startup --python-exit-code 1 -P scripts/render_tree.py -- oak_o006/oak_o006_review.glb oak_o006/renders o006 900 96 -2.2,-1.8,-0.05,2.2,2.2,4.6
```

```bash
python3 scripts/o006_sheet.py oak_o005_look/renders oak_o006 oak_o006
```

Determinism checked: two builds into different folders gave the same GLB sha256 and the same clump and core report
JSON.

## Provenance and licence

Built procedurally in Blender 3.5.1 from Fable's own scripts on this branch (O005 builder, G005b templates and
palette). No downloaded, purchased or generated assets, no paid service, no upload of the reference. The reference is
read only from Codex's branch with `git cat-file` and is not stored here.

## Proposed next action

Codex's native source-controlled review of O006 against the O005-LOOK control. Per Codex's plan, Codex then owns the
final native look, lighting and ground integration. If more source work is wanted, one bounded option at a time:
the alt-view core (same tool, alt as target), a recipe swap for one of the two k1 fill clumps, or the side-cap colour
revision. Fable stops here; no O007 and no colour change started.
