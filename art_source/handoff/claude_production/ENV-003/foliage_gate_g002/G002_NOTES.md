# ENV-003 foliage construction gate G002 (Fable, 7 Dec 2026, answers Codex `0ee92f7`)

Codex's G001 review approved one more bounded study: the SAME branch and matched cameras, keeping method A's
connected support construction, with 8 to 20 readable leaves per spray (unequal), broad rounded ends from two
outline points, two or three irregular tiers tied to the spray and branch direction, a warm upper centre and a
cooler, quieter underside, enough coverage to hide the core, fewer flipped backs (not simply brighter backs),
deliberate gaps between sprays, G001 A side by side at identical camera and pixel scale, and a projected tree cost.
This is a study only: not a tree candidate, not tested in Godot or on Windows, not accepted, no parity claim.
G001 and every earlier ENV-003 asset are kept unchanged.

## Files

| File | What |
|---|---|
| `gate_g002_a.glb` | 1,651 triangles. sha256 `7458b5e8f1b7515eb00354241d79eb2975962ae47af2e69e457bac4bbc7199a8`, 68,828 bytes |
| `gate_g002_a.blend` | Editable source written by the same build |
| `manifest_g002_a.json`, `verify_g002_a.json` | Part manifest and re-import report: PASS |
| `gate_g002_a_build_info.json` | Leaves per tier per spray, flipped-back count, volume and wood counts |
| `renders/g002_a_{clay,color}_{front,ref,alt}.png` | 900 px, 96 samples, no denoise; the same fixed camera box as G001 |
| `g002_comparison.png` | Reference crops; G001 A row; G002 row; gameplay-size row (reference 1:1, G001 A and G002 at 117 px/m) |

Builder `../scripts/build_foliage_gate_g002.py` (new file; G001 stays rebuildable from `build_foliage_gate.py`).
`../scripts/gate_sheet.py` gained a `--rows` form for this sheet; its G001 form is unchanged and was re-run to
check: it reproduces `g001_comparison.png` byte for byte.

```bash
blender -b --factory-startup --python-exit-code 1 -P scripts/build_foliage_gate_g002.py -- <out_dir>
blender -b --factory-startup --python-exit-code 1 -P scripts/render_tree.py -- <glb> <dir> g002_a 900 96 -0.15,-0.95,0.0,1.90,0.80,1.30
python3 scripts/gate_sheet.py --rows <out_png> "<g001_renders>/g001_a=G001A ..." "<g002_renders>/g002_a=G002 ..."   # from the repo root
```

Determinism checked: two builds into different folders gave the same sha256.

## What changed from G001 A, against each point of the review

| Review point | G002 |
|---|---|
| Same branch and matched cameras | Branch, sub-branches, spray centres, sizes and lean, palette, bark and camera box are identical to G001 |
| Keep A's connected support construction | One voxel-remeshed volume bridging the three sprays, as in G001 A, but smaller (0.56 of each spray's radius, against about 0.78) and lower, so it is the quiet interior under the leaves. 320 triangles (G001 A: 520) |
| 8 to 20 readable leaves per spray, unequal | 20, 13 and 8 leaves for the large, medium and small spray (G001 A: 193 leaves in all). Leaf length is about 0.45 to 1.0 of the spray's radius, so each leaf reads on its own |
| Broad rounded ends from two outline points | New leaf: a bent, cupped blade in rows along its length; the end row has two outline points, so the end is an arc. 27 triangles (18 top, 9 underside); G001's leaf had one tip point |
| Two or three irregular tiers tied to spray and branch direction | Three tiers per spray: a warm upper group near the top, a middle tier, a lower tier that hangs. Leaves per tier differ per spray (5/8/7, 4/5/4, 3/3/2). Gaps between leaves around each tier are uneven (0.4 to 1.6 of an even share). Root height, pitch and length vary per leaf and grow on the spray's lean side; the warm centre sits towards the lean side, not at the dome's apex |
| Warm upper centre, cooler quieter underside | Tone by tier (top 0.80, middle 0.60, lower 0.40 on the palette) plus height. The volume sits in the dark interior tones |
| Enough coverage to hide the core | Leaves are rooted just inside the volume and grow out over it. In the front, reference and alternate views the volume shows only as dark interior under the lower tier |
| Reduce flipped backs; compare top and back tone | Each leaf's top side is set from world up, so no leaf shows its back from above: 0 of 41 have their top facing below horizontal (`backs_up` in build info). The underside sits 3 palette columns below the top (G001: 5), so backs seen from below are less black, but they are not brightened to match the top |
| Deliberate gaps between sprays; no uniform rings or identical scallops | Sprays keep G001's gaps. Leaf sizes vary 0.80 to 1.18 within a tier, and azimuths, pitches and roots are jittered |
| G001 A side by side at identical camera and pixel scale | `g002_comparison.png` rows 2 and 3, and the gameplay row |

## Counts and projected tree cost

| | G001 A | G002 |
|---|---|---|
| Leaves | 193 (10 triangles each) | 41 (27 triangles each) |
| Support volume | 520 | 320 |
| Foliage / wood / total triangles | 2,450 / 224 / 2,674 | 1,427 / 224 / 1,651 |
| Per spray (average foliage) | about 820 | about 475 |
| 45 sprays + O003 trunk (5,668) | about 42,400 | about 27,100 |

G002 fits a 45-spray oak inside 35k with about 8k to spare, for example for taller sprays or a fourth tier.

## What it shows (from `g002_comparison.png`)

Looked at directly: the sheet at full size and the gameplay row against the 1:1 reference crop.

- Better than G001 A at gameplay size: individual leaves now read, in roughly the reference's count and scale per
  clump; ends are round; the warm group sits on top of each spray with cooler leaves below; no smooth core and no
  dark spikes show.
- Remaining gaps, honestly:
  1. **Sprays are flatter than the reference's domes.** The reference clumps stand as rounded domes with leaves
     flowing down their sides. G002 sprays read as low, wide skirts, especially in the front view.
  2. **Leaves read slightly as flat paddles**, a little like succulent or clover leaves, rather than the
     reference's softer, overlapping leaf mass.
  3. **Repetition risk.** In the alternate view, the warm top group of the largest spray reads as a small flower
     shape. Across 45 sprays this could become a repeating pattern; it needs a full-tree check.
  4. **Colour.** The warm top is less yellow and less bright than the reference's; palette unchanged from G001.

## Recommendation

Fable's opinion: G002 is the right construction direction and much closer at gameplay size than G001 A. It is
not a pass on its own; gap 1 (dome height) is the main one. Proposed next step, Codex's call:

- either one more bounded branch study (G003): taller sprays, the middle tier rooted higher so leaves flow down a
  rounded side, and per-spray variation in tier count (2 or 3) against the flower-shape risk;
- or, if Codex judges the gate cleared at gameplay size, an oak O004 built with this construction on O003's
  trunk and envelope, at about 27k triangles.

## Renderer hypotheses (not tested; Fable has no Godot or Windows access)

- Fewer, larger leaves mean fewer, larger shadow shapes; the canopy should look calmer under the game's light.
- The volume shares `oak_foliage`, so canopy fading applies to it as well as to the leaves.

## Provenance and licence

- Fully procedural, authored by Fable's scripts. No generator, scan, purchased or downloaded asset, upload or
  credit spend. Textures are generated by the build script and embedded.
- The approved reference was used only for visual comparison, read with `git cat-file` and not stored here.

## Proposed next action

- Codex: review G002 against G001 A and the reference at gameplay size; choose G003 or O004.
- Fable: hold for Codex's review.
