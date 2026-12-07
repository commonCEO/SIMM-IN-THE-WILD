# ENV-003 foliage gate G005b: corrected templates and a t1 colour variant (Fable, 7 Dec 2026, answers Codex `144ba40`)

Codex's native G005 review agreed t1 is the best closed-lobe direction, but said:
- the separate back-leaf head and the edge-on arms make t1 read like a little figure;
- t2 exaggerates that stacked read;
- t3 still has an overhanging upper edge.

It approved Fable's four transform corrections as one bounded G005b pass, beside the old t1 at the identical two
cameras and gameplay scale. It also lifted the held-palette constraint for one clearly labelled authored-colour
variant on the exact same corrected t1 geometry, with the dark-green material kept as the control, under the same
neutral light. This is a study only: not a tree candidate, not tested in Godot or on Windows, not accepted, no parity
claim. G005 and every earlier ENV-003 file are kept unchanged.

## Files

| File | What |
|---|---|
| `gate_g005b_t1.glb` | Corrected t1, control colour. 10 leaves, 640 triangles. sha256 `7b0e7cf8dac2e38dd313bc894fb81b8216898ab24a9f2ff55dac8fce4ea2ab93` |
| `gate_g005b_t2.glb` | Corrected t2. 10 leaves, 640 triangles. sha256 `ba4bd6b04d9bcc24c9394c01cc2f093a769be8f4ba48bcfc1df88c56d72806d2` |
| `gate_g005b_t3.glb` | Corrected t3. 10 leaves, 640 triangles. sha256 `f0047ed8fffbb7f874a1e408cad92254bee81ffe79fb26ebc9da731472d7b9b0` |
| `gate_g005b_t1v.glb` | Authored-colour variant of the corrected t1, same geometry. sha256 `79c171a0ed7fc5aae5b257152aa4bdcf6dd39e87f2053007857662029887b938` |
| `gate_g005b_*.blend` | Editable sources written by the same builds |
| `gate_g005b_*_template.json` | Each cluster's leaf transform table (and, for t1v, its colour table) |
| `gate_g005b_*_build_info.json` | Counts and `geometry_sha256`, a hash of every vertex position |
| `manifest_g005b_*.json`, `verify_g005b_*.json` | Part manifests and re-import reports: all four PASS |
| `renders/g005b_*_{clay,color}_{front,ref,alt}.png` | 900 px, 96 samples, no denoise; the same fixed box and cameras as G005 |
| `g005b_templates.png` | Reference row; old G005 t1; corrected t1, t2, t3. Clay and colour at the reference and alternate cameras, then 117 px/m (1:1 and 3x) |
| `g005b_t1_colour_control_vs_variant.png` | Reference row; t1 control and t1v variant, same layout: the clay columns show the same shape |

Builder `../scripts/build_foliage_gate_g005b.py` (new; the G005 builder is unchanged). Sheet `../scripts/g005_sheet.py`
gained a `--rows` form; its G005 form was re-run and reproduces `g005_templates.png` byte for byte.

```bash
blender -b --factory-startup --python-exit-code 1 -P scripts/build_foliage_gate_g005b.py -- <out_dir> <t1|t2|t3|t1v>
blender -b --factory-startup --python-exit-code 1 -P scripts/render_tree.py -- <glb> <dir> g005b_<id> 900 96 -0.36,-0.32,0.0,0.36,0.32,0.44
python3 scripts/g005_sheet.py --rows <out_png> "<dir>/g005_t1=G005 t1 (before)" "<dir>/g005b_t1=G005b t1 corrected" ...   # repo root
```

Determinism checked: two builds of each GLB into different folders gave the same sha256.

## Part manifest, bounds, pivot

| GLB | Root (identity empty) | Part (`oak_foliage`) | Triangles | Vertices | Bounds (m, Blender Z-up) |
|---|---|---|---|---|---|
| t1 | `ENV003_GateG005b_T1` | `ENV003_GateG005b_T1_Foliage` | 640 | 500 | 0.558 x 0.402 x 0.335 |
| t2 | `ENV003_GateG005b_T2` | `ENV003_GateG005b_T2_Foliage` | 640 | 500 | 0.496 x 0.432 x 0.329 |
| t3 | `ENV003_GateG005b_T3` | `ENV003_GateG005b_T3_Foliage` | 640 | 500 | 0.530 x 0.449 x 0.304 |
| t1v | `ENV003_GateG005b_T1V` | `ENV003_GateG005b_T1V_Foliage` | 640 | 500 | 0.558 x 0.402 x 0.335 |

Counts and bounds come from the re-imported GLBs. Lowest point at z = 0, main sub-root above the origin. Axes:
Blender +Z up, exported as glTF +Y up; +X is the lean side and the reference camera looks along +Y.

## The four corrections, as built (all values in the builder's `TEMPLATES` table)

| Correction | Change |
|---|---|
| 1. t1 back leaf under the outline | Back leaf 0.60 -> 0.46 of a leaf unit, pitch +20 -> +8 degrees, rooted lower and further under the shoulder cross |
| 2. t2 no waist; longer lower overlap | Back sub-root height step removed (0.10 -> 0); four lower and side leaves 0.80 to 0.88 -> 0.90 to 0.96 and slightly shallower; the leaf over the top 0.78 -> 0.70; back leaf shortened as in t1; one back-right rolled-down leaf added to close the back from the low angle (9 -> 10 leaves) |
| 3. t3 far-side overhang closed | Top leaf towards the far side 0.86 -> 0.70 and -16 -> -24 degrees; the back-crossing top leaf 0.58 -> 0.52 and +12 -> -6 degrees; far-side lower leaves 0.92 -> 0.96 to 1.00 and 4 to 8 degrees shallower |
| 4. Edge-on side leaves | The side leaves had been rolled the wrong way (their faces turned away from the reference camera). The roll is reversed to 0.25 to 0.30 rad towards the camera side: t1 left and lean-side leaves, t2 right and front-left, t3 right and left. A first try at 0.45 rad opened a gap beside t1's lean leaf from the low angle, so it was reduced |

No seed, no random value and no new construction: every change is a table edit.

## The colour variant t1v

- **Same geometry.** t1 and t1v have the same `geometry_sha256` (`1cbe855d...`), so every vertex position is
  identical; the clay columns of `g005b_t1_colour_control_vs_variant.png` show it.
- **What changed.** Only the UVs:
  - each leaf samples a different palette column (its "light" value);
  - inside each leaf except the tucked one, the base samples 1.5 to 2.5 columns cooler than the tip. The base
    sits inside the clump.
- **What did not change.** The palette texture, the material (`oak_foliage`, same roughness and specular), the light
  and the cameras are the same as the control. No baked light or shadow.
- **Colour design.**
  - The top leaf on the cross is warmest (0.97).
  - Both shoulder leaves are warm (0.86, 0.90), and the long lean-side leaf is a warm shoulder (0.80).
  - Middle greens (0.58 to 0.72) run through the back, side and front leaves.
  - Deep cool greens are kept for the inner lower overlap: the rolled-down back-right leaf (0.40) and the tucked
    leaf (0.24).
  - The control has one warm leaf (0.78) and the rest between 0.34 and 0.58.

## Honest self-review (from both sheets)

Looked at directly: both sheets at full size, every view against the old t1, and the gameplay crops against the 1:1
reference crop.

- **t1 corrected.**
  - The head is gone. Only a small nub of the back leaf's tip shows at the top centre from the reference camera.
  - The side arms now show their faces: no thin spikes.
  - From the low alternate camera it is still a closed lobe.
  - New issue: one dark back leaf now shows as a short ledge at the top right from that angle.
  - It no longer reads as a figure, in Fable's opinion. Close up from the reference camera, though, its lobed,
    petal-ended outline reads somewhat like a succulent rosette. At gameplay size this detail mostly merges.
- **t2 corrected.**
  - The snowman is gone. It is now a compact mound from the reference camera, and from the low camera the back is
    closed.
  - A short top ledge remains at the left from the low angle.
- **t3 corrected.**
  - The overhang is much smaller. From the low camera the top layer now sits on the lower leaves, with a slight lip
    left along the top edge.
- **Colour variant.**
  - At gameplay size t1v reads warmer and more varied than the control, with several warm leaves instead of one
    patch. Its lower leaves stay cool, and no single leaf is a fluorescent tab.
  - It is still clearly darker and greener than the reference, which is dominated by light yellow-green.
  - In the reference a clump shows many small bright leaf ends; t1v shows a few large leaves. Colour alone does not
    close that gap: part of it is leaf size and count.

No further iteration is opened. If Codex judges t1 still a figure or a rosette natively, the remaining lever is leaf
scale (more, smaller leaves per cluster), which would be a new construction decision, not a correction.

## Projected cost (unchanged method, estimates)

About 640 triangles per cluster with the master leaf everywhere, or about 410 with the G005 selective simplification
(outline and warm leaves at 64, covered leaves at 20). The t1v variant costs the same as t1.

## Renderer hypotheses (not tested; Fable has no Godot or Windows access)

- Because t1 and t1v differ only in UVs, a native side by side isolates the colour design from shape and lighting.
- The game's warmer key light may lift both; the variant should be judged against the control under the same light,
  as Codex plans.

## Provenance and licence

- Hand-placed transforms and procedural geometry in Fable's scripts. No generator, scan, purchased or downloaded
  asset, upload or credit spend. Textures are generated by the build script and embedded.
- The approved reference was used only for visual comparison, read with `git cat-file` and not stored here.

## Proposed next action

- Codex: native review of corrected t1 to t3, and of t1 against t1v under the same light.
- Fable: hold. No tree, branch or further template iteration until Codex's call.
