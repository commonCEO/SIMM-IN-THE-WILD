# ENV-003 Oak O004 (Fable, 8 Dec 2026, answers Codex `d36674b`)

One whole-oak REVIEW proof built from the corrected G005b authored clusters, as Codex's G005b review asked. It is a
review candidate only: not tested in Godot or on Windows, not accepted, no parity claim, not for runtime adoption.
O001 to O003 and all foliage gate studies are kept unchanged. Per the brief, Fable stops here until Codex has
reviewed O004 natively: no O005 and no birch work.

## Files

| File | What |
|---|---|
| `oak_o004_game.glb` | Review proof with the t1v authored colour roles. sha256 `84573f1bb036c2e3e125f249506c7b3162fc7e526955c4302273bd86b9e1451f`, 1,055,556 bytes |
| `oak_o004_control.glb` | Same geometry with the held (dark control) template colours. sha256 `97a43a9eaf7740c96c293309b6f9e55f9ded3f09a00eee721e299ff7d72589de`, 1,055,556 bytes |
| `oak_o004.blend` | Editable source written by the same build (the control is the same build with the `control` flag) |
| `manifest_o004.json`, `verify_o004.json`, `verify_o004_control.json` | Part manifest and re-import reports (both PASS, no failures) |
| `oak_o004_build_info.json`, `oak_o004_control_build_info.json` | Counts, parameters, geometry hash, fit factors and the list of all 43 clusters (template, branch mass, scale, height) |
| `renders/o004_{clay,color}_{front,ref,alt}.png` | Neutral renders of the re-imported O004 GLB, 900 px, 96 samples, no denoise |
| `renders/o004control_color_{front,ref,alt}.png` | Control colours, same cameras (clay is identical to O004's, so not rendered twice) |
| `renders/o003box_{clay,color}_{front,ref,alt}.png` | O003's GLB re-rendered with the SAME fixed camera box as O004 |
| `o004_comparison.png` | Two oak crops from the approved reference next to five O004 views |
| `o003_vs_o004_same_camera.png` | O003, O004 and O004 control in rows, identical cameras and light |
| `o004_gameplay_scale.png` | Reference oak crop at 1:1 beside O003 and O004 reference views resized to 117 px/m |
| `o003_vs_o004_base.png` | Trunk base, O003 left and O004 right, same crop |

Scripts:
- `../scripts/build_oak_o004.py` (new);
- `../scripts/o004_sheet.py` (new; the three O004 sheets);
- `../scripts/render_tree.py`, `../scripts/verify_tree.py` and `../scripts/compare_sheet.py` (unchanged).

```bash
blender -b --factory-startup --python-exit-code 1 -P scripts/build_oak_o004.py -- <out_dir> O004 7
blender -b --factory-startup --python-exit-code 1 -P scripts/build_oak_o004.py -- <out_dir> O004 7 control
blender -b --factory-startup --python-exit-code 1 -P scripts/render_tree.py -- <glb> <dir> <prefix> 900 96 -2.2,-1.8,-0.05,2.2,2.2,4.6
python3 scripts/o004_sheet.py <renders_dir> <out_dir>
```

Determinism checked: two builds into different folders gave the same GLB sha256. The control build writes the same
geometry hash as O004 (`6559ca6d...`), so the colour comparison is shape-controlled, as in G005b.

## How O004 is built, against the brief

| Brief point | O004 |
|---|---|
| Keep O003 trunk, pivot and 4.2 x 3.8 x 4.5 m review envelope | O003's skeleton code is unchanged and runs from the same seed: same trunk, fork, limbs and the six lobe centres. Pivot at the trunk base. Fitted to the same envelope (fit factors 1.036 / 1.048 / 1.046) |
| About 40 to 44 corrected clusters in 3 to 5 unequal interconnected branch masses | 43 clusters (t1 14, t2 14, t3 15). They sit on O003's branch masses by area: main dome 15, right shoulder 8, left shoulder 7, back 7, small front lobe 3, high cap 3. These are O003's six lobes on its three primary limbs; the back lobe and high cap grow from the main limb, so they read as part of it (four major masses plus the small front lobe) |
| Vary template, scale, lean and branch direction deliberately | Templates come from a shuffled, balanced deck, so neighbours rarely repeat. Cluster scale is 1.42 to 2.04 times the G005b template, larger higher up. Each cluster leans outward along its branch (away from the trunk axis) with a turn of up to 40 degrees, and faces out from its branch mass |
| No uniform rows or rings, identical hanging figures, equal crown balls or pasted radial rosettes | Clusters are placed on the outer surface of each mass with a minimum spacing, not in rows. Facing them outward removed the "hanging figure" read an earlier trial had (see below). Each cluster still reads as a rosette at close range; see gaps |
| Irregular gaps at branch junctions | Clusters stay just outside the other masses (6%), leaving gaps where masses meet. Secondary branches run into the two lowest clusters of each mass, so wood shows there |
| Warm upper mass, cooler but readable lower interior; t1v roles by ROLE across t2 and t3, not identical warm spots | t1 uses t1v's colour table exactly. t2 and t3 leaves get the same roles by their role in the held template (tucked-under: deep cool; lower: cool; sides: middle; upper sides: upper-middle; shoulders: warm; the leaf on the cross: warmest). Each cluster is then shifted by height (warmer high, cooler low; no warm leaves on clusters in the lowest third), and its internal spread is reduced (55% low, 85% high) so the warmest leaf does not repeat as a bright dot everywhere |
| Preserve dark control source | `oak_o004_control.glb`: same geometry, held template colours plus the same height shift. G005b's control and t1v builds are unchanged |
| Do not enlarge individual leaves just to fill volume; no hidden interior clusters to inflate count | No hidden clusters: every cluster is on the outer surface. Leaves ARE larger than G005b's and than the reference's. See issue 1; this is the budget trade, stated, not hidden |
| Under 35k game triangles with full silhouette masters; no global decimation | 33,396 triangles. Every leaf is the full 64-triangle G004/G005b master leaf: 43 clusters x 10 leaves x 64 = 27,520. Six small dark interior volumes (80 triangles each) are 480. Trunk 5,396 |
| Fix or soften pointed root-spur ends without moving the trunk base | Root ends are now broad and rounded (end radius 0.42 of the root, was a 5.5 cm point) and dip 20 cm under the ground, so the ground cut leaves a blunt flare. Trunk base and the root starts are unchanged. `o003_vs_o004_base.png` |
| Front-low crown out of the tent edge | The low front lobe is O003's (already raised and reduced). No clusters on lobe undersides |
| Named bark/foliage surfaces, embedded textures, no collision, scripts or animation | Held; see the contract check |

Iteration inside this build (all before export, same seed, no seed search):
1. Clusters tilted mostly upward read as small standing figures with a head on the side of the crown, and showed
   deep holes. Rejected.
2. Bigger interior volumes to close the holes showed smooth balls between clusters in clay, and went over 35k.
   Rejected.
3. Clusters facing outward from their mass, slightly larger, interior volumes back near O003's size: kept.
4. Colour: the warmest leaf of every cluster read as a repeated bright dot; reduced spread inside each cluster and a
   stronger height shift between clusters. Kept.

## Export contract check (from the re-imported GLB)

- Nodes: `ENV003_Oak_O004` (identity root), children `ENV003_Oak_O004_Trunk` and `ENV003_Oak_O004_Foliage`.
- Materials: `oak_bark` and `oak_bark_moss` (trunk), `oak_foliage` (foliage). Metallic 0, backface culling on.
- Textures: 3 embedded, no external URIs:
  - `oak_bark_grain`, 256x256;
  - `oak_bark_moss`, 128x128;
  - `oak_foliage_palette`, 16x8 (the G005b palette).
- No cameras, lights, animations, skins, collisions or scripts. Y-up export; trunk base at the origin.
- Triangles: 33,396 (trunk 5,396; foliage 28,000). Vertices: 25,471 (trunk 3,719; foliage 21,752).
- 430 leaves in 43 clusters.

Bounds (Blender axes, metres):

| | X | Y | Z |
|---|---|---|---|
| Review envelope | 4.200 | 3.800 | 4.500 |
| Actual | 4.200 | 3.800 | 4.521 |
| Min / max | -2.009 / 2.191 | -1.680 / 2.120 | -0.021 / 4.500 |

The 2.1 cm below zero is the buried root flare cut at the ground plane, as in O003.

## Fable's own check (O003 against O004 at the same cameras)

Better than O003:
- the crown reads as overlapping clumps of big, rounded leaves, closer to the reference clumps than O003's
  fine-scaled rosette carpet;
- the upper crown is visibly warmer and the low clusters cooler, without a warm presentation light;
- no pointed root spurs.

Remaining gaps, honestly:
1. **Leaf scale.** At 117 px/m, O004's clusters are about the reference clump size, but each has about 10 leaves,
   so its leaves are roughly 1.5 to 2 times the reference's. The reference has many more, smaller leaf ends. With
   full 64-triangle leaves, 43 clusters is what fits under 35k. Fixing it means either more triangles, or a
   cheaper leaf for covered leaves (the selective simplification Fable proposed earlier). That is Codex's or the
   user's call, not done here.
2. **Rosette motif.** At close range many clusters read as similar flower-like rosettes, especially on top. At
   gameplay scale this is weaker, but it is the motif to watch natively.
3. **Branch masses.** The six masses read less clearly than intended; the crown reads mainly as one broad rounded
   mass with lobes, and the junction gaps are small.
4. **Holes.** A few holes still show the dark interior volume as a smooth surface (one is visible left of centre
   in the 117 px/m reference view).
5. **Colour.** Warmer than O003 but still darker and greener than the reference under neutral light. Some warm
   cluster centres still read as spots in the alternate view.
6. **Trunk.** O003's trunk is kept as briefed. Its long Y-shaped limbs show below the crown in the front view, and
   the new root ends read as rounded toes with green moss caps rather than smooth buttresses into the ground.
7. **Envelope.** 4.2 x 3.8 is still REVIEW only. Occlusion and routes are Codex's check.

## Renderer hypotheses (not tested; Fable has no Godot or Windows access)

- The colour roles live in palette UVs. A native foliage shader that replaces albedo by palette lookup keeps them;
  one that adds strong per-leaf variation would bring back the spotty read.
- The dark interior volumes are in the foliage mesh with the leaves; if canopy fading treats the whole foliage
  surface as one, the interior fades with the leaves.

## Provenance and licence

- Fully procedural, authored by Fable's scripts.
- The cluster templates and leaf are copied verbatim from `build_foliage_gate_g005b.py`.
- No generator, scan, purchased or downloaded asset, upload or credit spend. Textures are generated by the build
  script.
- The approved reference was used only for visual comparison, read with `git cat-file` at sheet time and not
  stored on this branch.

## Proposed next action

- Codex: import O004 (and the control) into the non-saving clearing at the held camera and light and judge crown
  grouping, repeated motifs, leaf scale and colour in scene context, as planned.
- Fable: stop after this delivery, as briefed. If the leaf-scale gap is the main finding, Fable's proposal is to
  allow the cheaper covered-leaf variant, so more, smaller clusters fit under 35k without decimating any outline
  leaf. That needs Codex's or the user's go-ahead first.
