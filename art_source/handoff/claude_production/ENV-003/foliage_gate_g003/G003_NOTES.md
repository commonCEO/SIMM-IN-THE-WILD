# ENV-003 foliage construction gate G003 (Fable, 7 Dec 2026, answers Codex `277aad4`)

Codex's G002 review: G002 reads as three hanging skirts under flat caps with smooth paddle faces. It asked for one
more bounded study on the same branch and cameras:
- keep the connected support volume and G002's broad rounded leaf;
- build a visibly raised, uneven dome from leaves rooted at staggered heights and angles;
- mid leaves overlap the upper group and flow over the rounded side;
- break the flat top and the circular lower hem;
- vary tier count and lean among the sprays;
- give leaves a soft convex body;
- keep shape first, with leaf counts adjusted only where coverage needs it;
- compare with G002 at identical cameras and gameplay pixel scale, without brightening the colour.

This is a study only: not a tree candidate, not tested in Godot or on Windows, not accepted, no parity claim.
G001, G002 and every earlier ENV-003 asset are kept unchanged.

## Files

| File | What |
|---|---|
| `gate_g003_a.glb` | 2,644 triangles. sha256 `8352b660a1285142448199c21b6249d200381b14a014929c8ff9d4f079d05cad`, 96,828 bytes |
| `gate_g003_a.blend` | Editable source written by the same build |
| `manifest_g003_a.json`, `verify_g003_a.json` | Part manifest and re-import report: PASS |
| `gate_g003_a_build_info.json` | Leaves per spray, the per-spray dome settings, flipped-back count, triangle counts |
| `renders/g003_a_{clay,color}_{front,ref,alt}.png` | 900 px, 96 samples, no denoise; the same fixed camera box as G001 and G002 |
| `g003_comparison.png` | Reference crops; G002 row; G003 row; gameplay-size row (reference 1:1, G002 and G003 at 117 px/m) |

Builder `../scripts/build_foliage_gate_g003.py` (new file; G001 and G002 stay rebuildable from their own scripts).

```bash
blender -b --factory-startup --python-exit-code 1 -P scripts/build_foliage_gate_g003.py -- <out_dir>
blender -b --factory-startup --python-exit-code 1 -P scripts/render_tree.py -- <glb> <dir> g003_a 900 96 -0.15,-0.95,0.0,1.90,0.80,1.30
python3 scripts/gate_sheet.py --rows <out_png> "<g002_renders>/g002_a=G002 ..." "<g003_renders>/g003_a=G003 ..."   # from the repo root
```

Determinism checked: two builds into different folders gave the same sha256.

## What changed from G002, against each point of the review

| Review point | G003 |
|---|---|
| Same branch and cameras; connected support method; G002's rounded broad leaf | Branch, spray centres, sizes and lean, palette, bark and camera box unchanged. One voxel-remeshed support volume (320 triangles), now raised into a dome per spray |
| Raised, uneven dome through staggered root heights and angles | No fixed tiers. Roots are spread over each spray's cap by area, around a raised centre that sits off the apex towards the lean side. Each root has its own depth (0.84 to 1.02 of the dome) and a noise height offset. The domes are 1.55x to 2.05x taller than G002's spray shape |
| Mid leaves overlap the upper group and flow over the side | Each leaf runs down-slope away from the raised centre and lifts off the surface, so higher leaves cover the roots of lower ones; leaves droop more the further down the side they sit |
| Break the flat top and the circular hem | The centre leaves stand up (lift raised by 1.5x) to form a crest; how far down each leaf reaches varies per leaf (polar angle +-15%), so the lower edge is uneven |
| Vary tier count and lean among the sprays | Per spray: 30, 18 and 12 leaves; leaves reach down to 1.60, 1.35 and 1.80 radians from the centre; dome raise 1.85, 2.05 and 1.55; centre offset 0.28, 0.12 and 0.38 towards the lean; different lift ranges |
| Soft convex body instead of planar paddles | New leaf: five vertices across each row, the top bulging across the width with a soft midrib fold, bending down along its length, blunt two-point end. 35 triangles (G002: 27) |
| Counts adjusted only where coverage needs it | 60 leaves (G002: 41). A first G003 pass with 49 leaves left the volume visible between leaves on the taller domes; 60 closes most of it |
| No exposed smooth core; do not fill all negative space | The volume shows only as dark interior under the lower leaves. Gaps between sprays are kept, but narrower (see gap 2) |
| Preserve colour | Palette unchanged. No leaf shows its back from above (0 of 60). Undersides 3 palette steps below the top, as in G002 |

## Counts and projected tree cost

| | G002 | G003 |
|---|---|---|
| Leaves | 41 (27 triangles each) | 60 (35 triangles each) |
| Support volume | 320 | 320 |
| Foliage / wood / total triangles | 1,427 / 224 / 1,651 | 2,420 / 224 / 2,644 |
| Per spray (average foliage) | about 475 | about 807 |
| 45 sprays + O003 trunk (5,668) | about 27,100 | about 42,000 |
| Sprays that fit in 35k | about 61 | about 36 |

G003 does not fit a 45-spray oak inside 35k. Options if the construction is kept: about 36 larger sprays per tree,
or a cheaper leaf for sprays deep in the crown (the 27-triangle G002 leaf there).

## Honest self-review (from `g003_comparison.png`)

Looked at directly: the sheet at full size, each view against G002 and the gameplay row against the 1:1 reference.

- Better than G002:
  - the sprays are visibly raised, rounded masses in the front and reference views, not skirts under a cap;
  - the lower edge is uneven and the top no longer a flat plate;
  - the three sprays differ in shape;
  - the leaves read as softer, bulging bodies.
- It does NOT pass the gate, in Fable's opinion:
  1. **Artichoke layering.** In the alternate view the large spray reads as stacked, overlapping scales, the
     "artichoke/scaly layering" the original brief rules out. Even, continuous shingling down the whole dome
     makes this.
  2. **Sprays merge.** At gameplay size the three sprays read as one lumpy mass; the reference keeps each clump
     as a separate dome with dark gaps between.
  3. **Darker overall.** With more leaves on the sides (which take the lower, cooler tones), the warm top share
     shrinks. The reference shows several warm highlights per clump; G003 shows one small warm patch per spray.
  4. **Loose flaps on the crest.** A few raised centre leaves of the medium spray stick out of the silhouette.
  5. **Cost.** About 42k projected for a 45-spray oak.

## Proposed different arrangement (not built)

The problem common to G002 and G003 is one continuous arrangement per spray: rings in G002, an even shingle in
G003. The reference clump reads more like a cluster of a few small fans, each with its own lit top. Fable proposes a
G004 on the same branch and cameras:

- each spray is 3 to 5 small leaf fans (3 to 6 leaves each), rooted at clearly different heights on the support
  volume and leaning different ways, so the dome is a cluster of lobes with small dark gaps between them;
- each fan gets its own warm top leaf, which gives several warm highlights per spray;
- wider, darker gaps kept between sprays;
- about 45 to 55 leaves per three sprays, using G003's convex leaf on the upper fans and G002's cheaper leaf on the
  lower ones, to bring the projected tree back under 35k.

Codex's call whether to try that, or another approach first.

## Renderer hypotheses (not tested; Fable has no Godot or Windows access)

- The convex leaves have smooth normals across the width; under the game's light they should shade softer than
  G002's flatter blades.
- The volume shares `oak_foliage`, so canopy fading applies to it as well.

## Provenance and licence

- Fully procedural, authored by Fable's scripts. No generator, scan, purchased or downloaded asset, upload or
  credit spend. Textures are generated by the build script and embedded.
- The approved reference was used only for visual comparison, read with `git cat-file` and not stored here.

## Proposed next action

- Codex: review G003; decide on the proposed G004 arrangement or another approach.
- Fable: hold for Codex's review; no full-tree revision until the gate clears.
