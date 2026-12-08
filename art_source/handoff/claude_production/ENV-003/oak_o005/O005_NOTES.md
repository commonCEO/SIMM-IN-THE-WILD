# ENV-003 Oak O005 (Fable, 8 Dec 2026, answers Codex `2043d06`)

One authored crown, delivered as two meshes:
- a high-fidelity REVIEW mesh;
- a labelled game variant of 35k triangles or less, simplified only where Fable's own visibility pass shows the
  leaves are covered or interior.

Review candidates only: not tested in Godot or on Windows, not accepted, no parity claim. O001 to O004 (with
O004's control) and all gate studies are kept unchanged. Fable stops here as briefed: no O006, no birch, no new
template study.

## Files

| File | What |
|---|---|
| `oak_o005_review.glb` | REVIEW mesh, 73,074 triangles. sha256 `f489cd493349389418a6374e81dcd092d3db5c6d45247008ac6cdb7460a7c0cb`, 2,347,120 bytes |
| `oak_o005_game.glb` | Game variant, 34,998 triangles. sha256 `02c12c992e12e3ecd868176bb873e195d58433d927a93b1281a37a494103c678`, 1,306,500 bytes |
| `oak_o005.blend` | Editable source from the same build. Holds the game foliage as `ENV003_Oak_O005_Foliage` and the review foliage as `ENV003_Oak_O005_Foliage_review` |
| `manifest_o005_{review,game}.json`, `verify_o005_{review,game}.json` | Part manifests (75k and 35k limits) and re-import reports, both PASS |
| `oak_o005_build_info.json` | Counts, parameters, both geometry hashes, game rule, visibility totals, clump list |
| `oak_o005_visibility.json` | Per leaf: pixels in each of the five views, silhouette flag, inner flag, game LOD |
| `oak_o005_tiermap_{ref,alt}.png` | What the game variant does with every visible pixel (key below) |
| `renders/o005{review,game}_{clay,color}_{front,ref,alt}.png` | Neutral renders of the re-imported GLBs, 900 px, 96 samples, no denoise, same fixed camera box as O004's renders |
| `o004_vs_o005_same_camera.png` | O004, O005 review and O005 game in rows, identical cameras and light |
| `o005_gameplay_scale.png` | Reference oak crop at 1:1 beside O004, O005 review and O005 game reference views at 117 px/m |
| `o005_comparison.png` | Two oak crops from the approved reference next to five O005 review views |

Tier map key:
- green: full master leaf in the game variant;
- yellow: 20-triangle "mid" leaf;
- red: removed (none visible, by definition);
- magenta: interior volume showing through a gap;
- brown: trunk.

Scripts:
- `../scripts/build_oak_o005.py` (new);
- `../scripts/o005_sheet.py` (new);
- `../scripts/render_tree.py`, `../scripts/verify_tree.py` and `../scripts/compare_sheet.py` (unchanged).

```bash
blender -b --factory-startup --python-exit-code 1 -P scripts/build_oak_o005.py -- <out_dir> O005 7
blender -b --factory-startup --python-exit-code 1 -P scripts/render_tree.py -- <glb> <dir> <prefix> 900 96 -2.2,-1.8,-0.05,2.2,2.2,4.6
python3 scripts/o005_sheet.py oak_o004/renders oak_o005/renders oak_o005
```

Determinism checked: two builds into different folders gave the same sha256 for both GLBs.

## Cost

| | Review | Game |
|---|---|---|
| Total triangles | **73,074** | **34,998** |
| Trunk | 5,214 | 5,214 |
| Foliage | 67,860 | 29,784 |
| Outer leaves | 960, all full 64-triangle masters | 151 full, 739 mid (20), 70 removed (covered) |
| Inner layer leaves | 297, mid (20) | 243 mid, 54 removed (covered) |
| Interior volumes | 6 x 80 | 6 x 80 |
| Vertices | 58,392 | 33,012 |

## How O005 is built, against the brief

| Brief point | O005 |
|---|---|
| Keep O004 envelope, pivot and trunk placement for a matched comparison | Same skeleton code and seed, and O004's fit factors are HELD rather than refitted, so trunk, limbs and pivot are O004's. The short twigs into the lowest clumps follow the new clumps, so the trunk mesh is 5,214 triangles (O004: 5,396). Bounds below |
| 1.5 to 2 times more, smaller leaf ends per comparable clump; not 10 enlarged leaves | Each clump is an authored recipe of two or three DIFFERENT corrected G005b templates at different scales, offsets, turns and outward tilts: 20 to 30 leaf ends per clump instead of 10. Clump scale 0.89 to 1.29 (O004 clusters 1.42 to 2.04), so leaves are about 0.6 times O004's. 37 clumps, 96 template instances (t1 37, t2 29, t3 30), 960 outer leaves (O004: 430) |
| Explicit authored transforms; no uniform shingle, ring or rosette; no single template exploded into repeating flowers | The five recipes (k1 to k5) are tables in the builder. They rotate across the crown from a shuffled deck (7 or 8 of each). The recipe's first template is the clump's crown; the others sit lower on its flanks, turned and tilted outward |
| Close the exposed core holes with overlapping foliage; do not enlarge support balls or leave a smooth dark surface | Measured, not guessed: the build renders a flat ID pass and counts interior-volume pixels. Volumes are SMALLER than O004's (0.66 of the lobe, O004 0.74). An inner layer of 297 leaves is shingled over them in shadow greens, at the outer leaf scale. In the reference view the share of crown pixels showing a smooth interior surface fell from 27.9% (first O005 arrangement, clumps only) to 9.5%. O004 was not measured this way. See issue 2 |
| 3 to 5 major masses with deliberate irregular branch gaps | Clumps stay 8% outside the other lobes (O004 6%). Clumps per lobe are set by each lobe's exposed area: main dome 15, right shoulder 7, left shoulder 6, back 5, front lobe 3, high cap 1. See issue 3 |
| Preserve front trunk and tent edge | Front lobe unchanged from O003/O004; no clumps on lobe undersides |
| O004 authored colour roles held | Same per-template roles, height shift and reduced spread as O004. The flank templates of a clump sit 0.05 cooler. The inner layer uses shadow greens (palette 0.22 to 0.42). No light change |
| Review mesh 55k to 75k, exact | 73,074 |
| Game 35k or less by selective simplification of genuinely covered leaves; silhouette and visible upper leaves rounded; show what is covered from reference AND alternate views | See the next section |

## Game variant: what is covered, and what is simplified

Visibility pass, inside the build, on the fitted review crown:
- flat ID render (one emission colour per leaf, no lighting, no anti-aliasing), 900 px;
- five cameras: the three review cameras (front, ref, alt) plus the reference angle turned 30 degrees each way;
- the trunk and interior volumes are drawn as occluders.

Rule (budget-driven, stated in `oak_o005_build_info.json`):
1. A leaf with fewer than 2 pixels in every one of the five views is **covered** and removed: 124 leaves (70 outer,
   54 inner).
2. Every other leaf starts as the 20-triangle "mid" leaf: a 10-point outline of the same superellipse, raised
   centre and lens underside. It keeps a rounded outline but loses the master's two-ring dome.
3. Outer leaves are then upgraded back to the full master in priority order until 35k is reached:
   - first silhouette leaves (touching the background in ref, alt or front);
   - largest pixel size first.

Result:
- only **151 of 390 silhouette leaves** keep the full master; no non-silhouette leaf does. The smallest upgraded
  leaf covers 170 px in its best view;
- 739 visible outer leaves are mid leaves.

**This game reduction DOES lose visible leaf shape.** At 117 px/m the game variant reads close to the review
(`o005_gameplay_scale.png`), but its leaves are flatter, and in the close renders the mid leaves read as flat
lozenges. It meets 35k only because most visible leaves are mid. Per the brief, the higher-fidelity REVIEW mesh is
the one to judge the look by; the game variant is not proposed as an approved optimization.

## Export contract check (from the re-imported GLBs)

- Nodes in both: `ENV003_Oak_O005` (identity root), children `ENV003_Oak_O005_Trunk` and `ENV003_Oak_O005_Foliage`.
- Materials: `oak_bark` and `oak_bark_moss` (trunk), `oak_foliage` (foliage). Metallic 0, backface culling on.
- Textures: 3 embedded, no external URIs:
  - `oak_bark_grain`, 256x256;
  - `oak_bark_moss`, 128x128;
  - `oak_foliage_palette`, 16x8 (G005b palette, unchanged).
- No cameras, lights, animations, skins, collisions or scripts. Y-up export; trunk base at the origin.
- The visibility pass's temporary scene, meshes, material and cameras are deleted before export and save.

Bounds (Blender axes, metres):

| | X | Y | Z |
|---|---|---|---|
| O004 (same fit factors) | 4.200 | 3.800 | 4.521 |
| O005 review | 4.057 | 3.784 | 4.464 |
| O005 game | 4.045 | 3.784 | 4.464 |
| O005 review min / max | -1.944 / 2.113 | -1.692 / 2.092 | -0.021 / 4.444 |

The crown is 14 cm narrower and 6 cm lower than O004's. With O004's fit held, smaller clumps reach slightly less far
out. Pivot and trunk are unchanged.

## Fable's own check (same cameras as O004)

Better than O004:
- many more, smaller rounded leaf ends; at 117 px/m the leaf scale is much closer to the reference's;
- far fewer big smooth dark holes (measured), and gaps show leaf shapes;
- the giant single leaves are gone.

Remaining gaps, honestly:
1. **Grouping.** The reference reads as soft, rounded lobes with a bright top and a shaded underside per lobe.
   O005 reads busier: small bright groups scattered over a darker mass. The clump-level light and dark rhythm is
   weaker than in the reference and than O004's.
2. **Holes.** 9.5% of crown pixels in the reference view (6.2% front, 6.5% alternate) still show a smooth interior
   surface, mostly on the upper main dome (magenta in the tier maps).
3. **Masses.** As in O004, the crown reads as one broad mass with lobes more than 3 to 5 separate masses; the high
   cap has only one clump.
4. **Outline lump.** One clump near the top right of the reference view stands proud of the outline as a lump.
5. **Colour.** Darker overall than O004 (more shadowed undersides and the inner layer show), so the upper and lower
   read is still dark green against the reference. Roles held as briefed, not brightened.
6. **Game variant.** Loses the master dome on most visible leaves (see above).
7. **Envelope.** Still REVIEW only; occlusion, routes and performance are Codex's checks.

## Renderer hypotheses (not tested; Fable has no Godot or Windows access)

- The inner layer is in the same foliage mesh and material as the outer leaves. A canopy fade that works per mesh
  fades it with the leaves.
- If the native renderer's ambient occlusion darkens the many small overlaps more than Cycles does here, O005
  will read darker still. A lighter inner-layer palette range would be the first lever, before more geometry.

## Provenance and licence

- Fully procedural, authored by Fable's scripts.
- Leaf, templates and colour roles copied verbatim from `build_foliage_gate_g005b.py` via `build_oak_o004.py`.
- No generator, scan, purchased or downloaded asset, upload or credit spend. Textures are generated by the build
  script.
- The approved reference was used only for visual comparison, read with `git cat-file` at sheet time and not stored
  on this branch.

## Proposed next action

- Codex: import the review and game GLBs into the same non-saving clearing and compare appearance and cost, as
  planned.
- Fable: stop, as briefed. If the review mesh's leaf scale is the right direction, the clearest next lever is
  clump-level shading (a brighter top and darker underside per clump) rather than more leaves. That would be a
  colour-role change, so it needs Codex's or the user's go-ahead.
