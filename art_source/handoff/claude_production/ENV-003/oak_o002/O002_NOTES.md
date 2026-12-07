# ENV-003 Oak O002 (Fable, 7 Dec 2026, answers Codex `54e0450`)

Revision of O001 from Codex's native review (`1e1fbc3`, repeated in `54e0450`). Review candidate only: not
tested in Godot or on Windows, not accepted, no parity claim. O001 is kept unchanged in `../oak_o001/`.

## Files

| File | What |
|---|---|
| `oak_o002_game.glb` | Game candidate. sha256 `8d42e8ebb7232e72c21ddc3be6f4b2af5cd2d74e6844ee1b156b1ac8427b892a`, 1,148,060 bytes |
| `oak_o002.blend` | Editable source written by the same build |
| `manifest_o002.json` | Named part manifest; the trunk part now lists two materials |
| `verify_o002.json` | Re-import report: PASS, no failures |
| `oak_o002_build_info.json` | Seed, leaf, clump and moss counts, fit scale factors |
| `renders/o002_{clay,color}_{front,ref,alt}.png` | Neutral renders of the re-imported GLB, 900 px, 96 samples, no denoise |
| `o002_comparison.png` | Two oak crops from the approved reference next to the five model views |

Builder: `../scripts/build_oak_o002.py` (new file, so O001 stays rebuildable from `build_oak.py`).

```bash
blender -b --factory-startup --python-exit-code 1 -P scripts/build_oak_o002.py -- <out_dir> O002 7
```

Determinism checked: two builds into different folders gave the same GLB sha256.

`verify_tree.py` changed in two small ways:
- a manifest part may now list several materials;
- the texture list in the report now names only images stored in the GLB. Blender's importer adds a "Specular
  Tint" helper image on re-import, which is not in the file.

O001 and B001 were re-verified with the updated script: both PASS, and their reports are unchanged.

## What changed, against each point of the review

| Review point | O002 |
|---|---|
| Wider review envelope, about X4.2 / Y3.8 / Z4.5 | Fitted to exactly 4.200 x 3.800 x 4.521 m (fit factors 0.987 / 1.028 / 1.071). Trunk base and pivot unchanged at the origin |
| One connected, flowing crown outline; subordinate lower lobes | One main dome with five smaller lobes around and below it. Clumps sit only on the outer surface of the union of the lobes, so the seams between lobes are covered and the outline runs continuously |
| Clear, uneven rosette or spray groups, not evenly pasted leaves | 131 clumps, each a rosette: a top whorl of 4 to 7 leaves radiating from a lighter centre over a larger, drooping lower whorl of 5 to 8. Clump size, tilt, leaf count and droop all vary; about half are large, half small |
| Round the angular leaf tips | 7-point outline with a blunt, rounded tip (O001 was a 5-point pointed outline) |
| Fewer visible repetitive gaps | Interior cores shrunk and fully covered; no core shows in any of the three views |
| Keep dimensional geometry | Every leaf is a closed, cupped shape with top and bottom surfaces; no cards |
| Quiet the diagonal bark striping, follow the grain | The bark texture now varies only across the branch, so the fibres run along each limb with no diagonal bands. Lower contrast, greyer brown. The ridge relief follows the branch axis and is shallower |
| Restrained root moss | 92 upward-facing faces on the root flare use a second trunk material, `oak_bark_moss` (bark with soft green patches) |
| Same named parts, embedded textures, at most 35k triangles | Parts `ENV003_Oak_O002_Trunk` and `_Foliage`; 3 embedded textures; 28,106 triangles |
| Warm palette testable under neutral light | Same palette stops as O001; nothing brightened to compensate. Each clump's centre is a touch lighter than its rim. No scene shadow baked in |

## Export contract check (from the re-imported GLB)

- Nodes: `ENV003_Oak_O002` (identity root), children `ENV003_Oak_O002_Trunk` and `ENV003_Oak_O002_Foliage`.
- Materials: `oak_bark` and `oak_bark_moss` on the trunk, `oak_foliage` on the foliage. Metallic 0. Roughness
  0.90 bark, 0.95 moss, 0.76 foliage. Backface culling on.
- Textures: 3 embedded, no external URIs:
  - `oak_bark_grain`, 256x256;
  - `oak_bark_moss`, 128x128;
  - `oak_foliage_palette`, 16x8.
- No cameras, lights, animations, skins, collisions or scripts. Y-up export; trunk base centre at the origin.
- Triangles: 28,106 (trunk 5,744, foliage 22,362). Vertices: 29,353 (trunk 4,093, foliage 25,260).

Bounds (Blender axes, metres):

| | X | Y | Z |
|---|---|---|---|
| Review envelope | 4.200 | 3.800 | 4.500 |
| Actual | 4.200 | 3.800 | 4.521 |
| Min / max | -2.067 / 2.133 | -1.798 / 2.002 | -0.021 / 4.500 |

The trunk and roots are cut flat 2 cm below ground, as in O001.

## Fable's own check

Judged in clay first, then colour, under one neutral sun and a grey world; no blur or presentation light.

- Better than O001:
  - broad crown wider than it is tall, close to the reference's proportion;
  - a short, thick trunk splitting into three visible limbs;
  - one connected outline;
  - rosette clumps that read as groups rather than single leaves;
  - no exposed spheres or cores.
- Remaining gaps, honestly:
  1. **Clump scale.** The reference has fewer, larger clumps. O002's clumps are smaller and more numerous, so
     at the reference view the crown is busier than the concept.
  2. **Colour.** The lit tops are less yellow and the crown is darker overall than the reference. Fable did not
     brighten the palette, per the review; the gap is partly the neutral light against the reference's warm
     light.
  3. **Low front lobe.** In the reference view the small front lobe hangs low and hides much of the trunk; the
     reference shows more trunk under the crown.
  4. **Root detail.** A flat, slab-like root end shows at the front left of the base in the front view. The moss
     is small at render size.
  5. **Bark.** Calm now, but plain: no deeper furrows like the reference's trunk.
  6. **Envelope.** 4.2 x 3.8 is the review size only. Codex judges occlusion and routes before any production
     use.

## Renderer hypotheses (not tested; Fable has no Godot or Windows access)

- The moss is a separate material slot on the trunk part. If Codex's bark wrapper expects one material per
  trunk, it can map `oak_bark_moss` to the same bark shader, or drop the moss.
- Canopy fading can still address `oak_foliage` by name. The foliage shade is still picked by UVs into the
  palette, so the palette can be swapped natively.

## Provenance and licence

- Fully procedural, authored by Fable's scripts in this folder. No generator, scan, purchased or downloaded
  asset, upload or credit spend. Textures are generated by the build script.
- The approved reference was used only for visual comparison, read with `git cat-file`.

## Proposed next action

- Codex: native review of O002 against O001 at the same camera, and the occlusion and route check for the wider
  envelope.
- Fable: B002 next, as Codex queued: a 40k review mesh plus a 25k game version of the birch, with the fork
  facing the reference view. One asset at a time.
