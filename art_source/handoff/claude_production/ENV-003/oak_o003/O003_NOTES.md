# ENV-003 Oak O003 (Fable, 7 Dec 2026, answers Codex `34ff808`)

Revision of O002 from Codex's combined O002/B002 native review. Review candidate only: not tested in Godot or on
Windows, not accepted, no parity claim. O001 and O002 are kept unchanged.

## Files

| File | What |
|---|---|
| `oak_o003_game.glb` | Game candidate. sha256 `a6092d603c4aac1c1b39f8ed4c3639927680ce5c0b47c11fca5d51b1cc9a936c`, 1,412,304 bytes |
| `oak_o003.blend` | Editable source written by the same build |
| `manifest_o003.json`, `verify_o003.json` | Part manifest and re-import report (PASS, no failures) |
| `oak_o003_build_info.json` | Seed, leaf, group and moss counts, fit factors |
| `renders/o003_{clay,color}_{front,ref,alt}.png` | Neutral renders of the re-imported GLB, 900 px, 96 samples, no denoise |
| `o003_comparison.png` | Two oak crops from the approved reference next to the five model views |
| `o002_vs_o003_small.png` | O002 and O003 at the reference view scaled to 200 px, roughly gameplay size |

Builder: `../scripts/build_oak_o003.py` (new file; O001 and O002 stay rebuildable from their own scripts).

```bash
blender -b --factory-startup --python-exit-code 1 -P scripts/build_oak_o003.py -- <out_dir> O003 7
```

Determinism checked: two builds into different folders gave the same GLB sha256.

## What changed, against each point of the review

| Review point | O003 |
|---|---|
| Keep the broad envelope, pivot and trunk position | Same 4.2 x 3.8 x 4.5 m review envelope, same trunk and fork, pivot at the trunk base |
| Fewer, clearly unequal primary groups (about 40 to 60, not 131) | 43 groups. About 30% are large, the rest medium, with larger groups on top. Each group is one layered rosette (three whorls: top, middle and a drooping skirt) with two or three smaller rosettes tucked into its rim, so outlines are uneven |
| Larger grouped sprays, quiet continuous local shading, selective gaps | Shade is set per whorl: lit centre, darker rim and skirt, with very small per-leaf jitter. A group reads as one softly shaded mass. Groups keep a minimum spacing, so there are gaps between them |
| No exposed spheres | Interior cores are smaller than O002's and covered. An intermediate build, with leaves spread evenly over each group's dome, read as leaf-covered balls and was rejected before export |
| Fewer tiny high-contrast creases; not a carpet of identical rosettes | Leaf cup and centre ridge are about 40% shallower. The base-to-tip colour ramp is flatter (6% against 16%) |
| Raise or shorten only the low front lobe | Front lobe E raised from 2.50 to 2.80 m and made smaller (radius 0.66 to 0.56). The trunk and the limb split show clearly in the front and reference views. The rest of the crown is unchanged and still asymmetric |
| Remove slab root ends | Cause found: the seven roots met at shared hub nodes, and the skin modifier built layered square shelves there. Each root is now its own short chain starting inside the trunk, tapering and diving 12 cm into the ground. A close base render shows no shelf |
| At most 35k game triangles | 34,372 |
| Judge at gameplay size | `o002_vs_o003_small.png`. At 200 px O003 reads as fewer, bigger masses than O002 |

One correction during the build: the per-whorl shading first made O003 about 12% darker than O002 (mean foliage
luminance 52.4 against 59.7 in the reference-view render). The group base shade was raised to bring it back to
56.7, near O002. That restores O002's level and does not brighten past it.

## Export contract check (from the re-imported GLB)

- Nodes: `ENV003_Oak_O003` (identity root), children `ENV003_Oak_O003_Trunk` and `ENV003_Oak_O003_Foliage`.
- Materials: `oak_bark` and `oak_bark_moss` (trunk), `oak_foliage` (foliage). Metallic 0, backface culling on.
- Textures: 3 embedded, no external URIs:
  - `oak_bark_grain`, 256x256;
  - `oak_bark_moss`, 128x128;
  - `oak_foliage_palette`, 16x8.
- No cameras, lights, animations, skins, collisions or scripts. Y-up export; trunk base at the origin.
- Triangles: 34,372 (trunk 5,668, foliage 28,704). Vertices: 36,436 (trunk 3,928, foliage 32,508).
- 2,016 leaves in 43 groups.

Bounds (Blender axes, metres):

| | X | Y | Z |
|---|---|---|---|
| Review envelope | 4.200 | 3.800 | 4.500 |
| Actual | 4.200 | 3.800 | 4.521 |
| Min / max | -2.137 / 2.063 | -1.705 / 2.095 | -0.021 / 4.500 |

Fit factors 1.020 / 1.035 / 1.053 (close to uniform).

## Fable's own check

- Better than O002:
  - fewer, larger, unequal masses;
  - calmer shading inside each mass;
  - more trunk visible under the crown;
  - no base slab.
- Remaining gaps, honestly:
  1. **Clump read.** The reference clumps show a few big, distinct leaves radiating from a bright centre. O003's
     groups are layered rosettes of smaller leaves, so up close they still look denser and finer than the
     concept.
  2. **Colour.** Darker and less yellow than the reference under neutral light (palette unchanged, not
     brightened).
  3. **Roots.** The new roots are short, pointed spurs. The reference has broad, smooth buttress flares into the
     ground. The trunk base flare is weaker than O002's.
  4. **Budget.** At 34,372 triangles O003 is close to the 35k limit; another leaf layer would need a trade.
  5. **Envelope.** 4.2 x 3.8 is still review only; occlusion and routes are Codex's check.

## Renderer hypotheses (not tested; Fable has no Godot or Windows access)

- Per-whorl shading lives in the palette UVs, so a native foliage shader that replaces albedo by palette lookup
  keeps the calm group shading; one that adds its own per-leaf variation would undo it.

## Provenance and licence

- Fully procedural, authored by Fable's scripts. No generator, scan, purchased or downloaded asset, upload or
  credit spend. Textures are generated by the build script.
- The approved reference was used only for visual comparison, read with `git cat-file`.

## Proposed next action

- Codex: native review of O003 against O002 at the same camera.
- Fable: B003 next, as queued (about 3 x 3 x 5 m review envelope, fewer rounded drooping groups, at most 25k game
  triangles, shown against B002 at the same camera).
