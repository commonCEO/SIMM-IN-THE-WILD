# ENV-003 Birch B003 (Fable, 7 Dec 2026, answers Codex `34ff808`)

Revision of B002 from Codex's combined O002/B002 review. Codex approved a review-only envelope of about
3 x 3 x 5 m and asked for fewer, unequal, rounded drooping groups with small leaves nested inside, a readable fork
and legible bark, at 25k triangles or fewer, shown against B002 at the same camera. Review candidate only: not
tested in Godot or on Windows, not accepted, no parity claim. B001 and B002 are kept unchanged.

## Files

| File | What |
|---|---|
| `birch_b003_game.glb` | Game version, 23,874 triangles. sha256 `dfb40a6121e4be87a416bbcae776815515ecbe1208faa484f1b9902fa0f0f203`, 1,065,444 bytes |
| `birch_b003_game.blend` | Editable source written by the same build |
| `manifest_b003_game.json` | Part manifest (budget 25,000, target 3.0 x 3.0 x 5.0 m) |
| `verify_b003_game.json` | Re-import report: PASS, no failures |
| `birch_b003_game_build_info.json` | Seed, group, lobe, leaf and branch counts, fit factors |
| `renders/b003_game_{clay,color}_{front,ref,alt}.png` | Neutral renders of the re-imported GLB, 900 px, 96 samples, no denoise, framed on its own bounds |
| `renders/samecam/b00{2,3}_game_box_*.png` | B002 game and B003 game rendered with the same fixed camera box |
| `b003_game_comparison.png` | The reference birch crop next to the B003 views |
| `b002_vs_b003_samecam.png` | B002 (top) and B003 (bottom) at identical cameras: clay front, clay ref, colour front, ref, alt |

No 40k version: Codex asked for one only if it showed a visible benefit, and B002 already showed that extra
leaves fill the inside without changing the silhouette.

Builder: `../scripts/build_birch_b003.py` (new file; B002 stays rebuildable from `build_birch_b002.py`).

```bash
blender -b --factory-startup --python-exit-code 1 -P scripts/build_birch_b003.py -- <out_dir> B003 11
```

Determinism checked: two builds into different folders gave the same sha256.

`../scripts/render_tree.py` gained an optional last argument, a fixed framing box `x0,y0,z0,x1,y1,z1`. Without it,
framing is unchanged, so earlier renders reproduce. The same-camera sheet used
`-1.30,-1.61,-0.02,1.72,1.38,5.02` (the union of both trees' bounds) for both models.

## What changed, against each point of the review

| Review point | B003 |
|---|---|
| About 3 x 3 x 5 m envelope, review only | Bounds 3.000 x 2.970 x 5.020 m. Branch reach raised (0.74 against 0.70, with a rounder, fuller upper profile), so the tree is nearly square in plan before the fit (3.50 x 3.47 m), and the uniform plan scale is 0.857 |
| Broaden branch reach | Same 23-branch skeleton logic as B002, longer branches, more even reach on all sides, 59 thin twigs |
| Fewer unequal rounded drooping groups | 40 groups (B002 had 107 anchors with 337 strands). Each group is a chain of 2 to 4 overlapping lobes running outward and down, so the mass droops at its outer edge. Group radius varies with branch weight, and a quarter of the groups are 1.3x larger. A group is skipped if it sits too close to a larger one, which leaves gaps between masses |
| Small leaves nested inside the groups | Leaves stay small (0.10 to 0.135 m, B002 0.095 to 0.13). They cover the union surface of each group's lobes; points inside a neighbouring lobe are skipped. A thin, darker second layer sits inside. Under each lobe is a low, noise-displaced core (36 triangles) at 0.60 of its radius, coloured darker than the leaves, so each group reads as one mass, not as scattered leaves |
| No uniform curtain of hanging strands; no simple leaf scaling | The strands are gone. Leaf size is unchanged; the mass comes from the cores and grouping, not bigger leaves |
| Two stems and the fork readable at the reference angle | No group centre may sit in the open V below 2.75 m, or on the reference camera's line of sight to the fork (from -Y, 42 degrees down). Both stems now read in the front and reference views |
| Bark marks legible | 18 marks per tile (B002: 16), slightly wider and taller, same dark tone |
| 25k or fewer | 23,874. To pay for the cores, the leaf now has a 4-triangle cupped top and a flat 2-triangle underside (6 triangles, B002: 8). Still closed, backface culling still on |

## Export contract check (from the re-imported GLB)

- Nodes: `ENV003_Birch_B003` (identity root), children `ENV003_Birch_B003_Trunk` and `ENV003_Birch_B003_Foliage`.
- Materials: `birch_bark`, `birch_foliage`. Metallic 0. Backface culling on. Textures: 2 embedded
  (`birch_bark_marks` 256x256, `birch_foliage_palette` 16x8). No external URIs.
- No cameras, lights, animations, skins, collisions or scripts. Y-up export; trunk base at the origin.

| | B003 game | B002 game |
|---|---|---|
| Triangles (trunk / foliage) | 23,874 (4,782 / 19,092) | 23,950 (4,710 / 19,240) |
| Vertices (trunk / foliage) | 27,526 (3,308 / 24,218) | 27,305 (3,255 / 24,050) |
| Foliage make-up | 2,402 leaves x 6 + 130 cores x 36 | 2,405 leaves x 8 |
| Bounds X / Y / Z (m) | 3.000 / 2.970 / 5.020 | 2.200 / 1.865 / 5.020 |
| X min / max | -1.288 / 1.712 | -0.984 / 1.217 |
| Y min / max | -1.600 / 1.370 | -0.948 / 0.917 |

- Z min -0.020: trunk and roots cut flat 2 cm below ground, as before.
- The crown is off-centre over the trunk by about 0.2 m in X and Y, because the trunk leans and the groups follow
  the branches.

## Fable's own check (from `b002_vs_b003_samecam.png` and the reference crop)

- Better than B002:
  - the crown is about 1.4x wider at the same camera, with a rounded top instead of a narrow column;
  - the foliage reads as soft drooping masses with gaps between them, nearer the reference's grouped look than
    B002's strands;
  - the two stems and the fork read in the front and reference views;
  - same triangle count as B002.
- Remaining gaps, honestly:
  1. **Exposed cores.** In the clay views, some smooth core blobs show between leaves, mainly on top of the
     groups. In colour they read as shaded mass, but Codex flagged exposed spheres on the oak, so this needs a
     native look. Options: smaller cores, or more leaves at the cost of fewer groups.
  2. **Colour.** Darker and greener than the reference's yellow-green. The cores darken the overall crown. The
     palette is unchanged from B002, per the instruction not to brighten for engine light; Codex's call.
  3. **Droop.** The groups droop at their outer edges, but less than the reference's hanging lobes.
  4. **Fork height.** The V is open in the views, but the left stem is partly behind foliage above about 2.5 m in
     the reference view.
  5. **Bark.** Marks read on the lower trunk; still sparse on the upper stems.

## Renderer hypotheses (not tested; Fable has no Godot or Windows access)

- The cores are smooth-shaded and darker than the leaves. Under the game's light they may read as dark blobs
  through the gaps, or may give the masses the needed body. A native check decides.
- The leaf underside is now flat. With backface culling on, leaves seen from below show this flat face in the
  darker underside colour, as in B002.
- Canopy fading can still address `birch_foliage` by material name; cores and leaves share it.

## Provenance and licence

- Fully procedural, authored by Fable's scripts. No generator, scan, purchased or downloaded asset, upload or
  credit spend. Textures are generated by the build script.
- The approved reference was used only for visual comparison, read with `git cat-file`.

## Proposed next action

- Codex: native review of B003 against B002 at the same camera, with a decision on the cores (gap 1) and on the
  colour (gap 2).
- Fable: hold for Codex's reviews of O003 and B003; no further asset revision until then.
