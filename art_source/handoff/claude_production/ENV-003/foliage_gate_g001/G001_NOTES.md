# ENV-003 foliage construction gate G001 (Fable, 7 Dec 2026, answers Codex `234b1be`)

Codex's task ENV-003-GATE: before any O004/B004 numeric tweak, one bounded study of one oak branch with three unequal
overlapping foliage sprays, built two genuinely different ways, compared in clay and neutral colour at the same
front, reference and alternate cameras and at gameplay size, with a recommendation. This is a study only: not a tree
candidate, not tested in Godot or on Windows, not accepted, no parity claim. All earlier ENV-003 assets are kept
unchanged.

## Files

| File | What |
|---|---|
| `gate_g001_a.glb` | Method A, 2,674 triangles. sha256 `e64fce9717670162318c2821b4fb5836a34f018d8375c1c838d3b0eed8c540ad`, 122,908 bytes |
| `gate_g001_b.glb` | Method B, 2,934 triangles. sha256 `030bd60832b8e03a99148887058a5b4b2f78c6bec1944fc959810d707087bc32`, 142,932 bytes |
| `gate_g001_{a,b}.blend` | Editable sources written by the same builds |
| `manifest_g001_{a,b}.json`, `verify_g001_{a,b}.json` | Part manifests and re-import reports: both PASS |
| `gate_g001_{a,b}_build_info.json` | Leaf, volume, twig and wood counts |
| `renders/g001_{a,b}_{clay,color}_{front,ref,alt}.png` | 900 px, 96 samples, no denoise; both methods use the same fixed camera box |
| `g001_comparison.png` | Reference crops; A row; B row; gameplay-size row (reference 1:1 beside A and B at matched pixels per metre) |

Builder `../scripts/build_foliage_gate.py` (one script, argument `A` or `B`); sheet `../scripts/gate_sheet.py`.

```bash
blender -b --factory-startup --python-exit-code 1 -P scripts/build_foliage_gate.py -- <out_dir> A
blender -b --factory-startup --python-exit-code 1 -P scripts/build_foliage_gate.py -- <out_dir> B
blender -b --factory-startup --python-exit-code 1 -P scripts/render_tree.py -- <glb> <dir> <prefix> 900 96 -0.15,-0.95,0.0,1.90,0.80,1.30
python3 scripts/gate_sheet.py <renders_dir> <out_png>   # from the repo root
```

Determinism checked: two builds of each method into different folders gave the same sha256.

## What Fable looked at in the reference first

Looked at directly: the two oak crops of `APPROVED_REFERENCE.png` (read with `git cat-file`), enlarged, and a 1:1
crop at gameplay size.

- Each clump is a domed group of broad, rounded leaves that flow out and down from a lit top centre, overlapping
  like shingles towards the rim. Ends are soft and blunt.
- Leaves are large relative to the clump: roughly a quarter of the clump's width, so a clump shows perhaps 8 to 15
  readable leaves, not dozens.
- Interiors and undersides are dark and quiet; the bright warm-yellow leaves are on top, the cooler greens below.
- Clumps are separated by irregular dark gaps where branches show.
- Opinion, not measured: at gameplay size the reference clumps read as soft star-like domes. Codex's "no radial
  rosettes" rule is kept here as a construction rule (no uniform ring placement), but the reference itself has a
  loosely radiating leaf flow per clump.

## The shared setup (identical for A and B)

- One branch out of a stub, three sub-branches, three sprays of unequal size (radius 0.56, 0.41 and 0.31 m) that
  overlap, with a small gap between the two smaller ones. Each spray leans out and down in its own direction.
- The same leaf in both: broad, closed, cupped, widest near the tip for a soft end; 10 triangles (6-triangle cupped
  top, 4-triangle flat underside).
- The same palette in both: cool dark interior to warm yellow-green top. It is warmer and more saturated than
  O003's. Tone follows height and surface direction, as a smooth ramp; no scene shadow is baked.
- About the same leaf count (A 193, B 196), so the comparison is about construction, not budget.
- The study is moved so its lowest point is at z = 0. Bounds A 1.82 x 1.60 x 1.25 m, B 1.89 x 1.61 x 1.11 m.

## Method A: interconnected support volume with integrated broad leaves

- One support volume for all three sprays: 4 to 5 noisy lumps per spray plus a bridge where sprays overlap,
  voxel-remeshed into a single connected mass, smoothed and decimated to 520 triangles.
- Leaves are scattered over the volume's upper and side surface with spacing, rooted 1 cm into it, lying along a
  flow that runs from each spray's top-back origin out and down, with the tips lifted off the surface. The volume is
  pulled a few centimetres inside the leaf layer and coloured in the dark interior tones.
- The underside (surface facing more than about 55 degrees down) has no leaves: it is the dark interior.

## Method B: branch-led layered sprays, no core

- Each spray is a fan of twigs from its sub-branch tip on the spray's lean side (7, 5 and 4 in the upper layer; 4,
  3 and 2 in the lower, hanging layer), with a deliberate gap between the layers.
- Leaves sit on the outer 60% of each twig in a 137.5-degree spiral biased to the upper side, overlapping, drooping
  more towards the tip, plus one terminal leaf per twig. There is no volume of any kind.

## What each shows (from `g001_comparison.png`)

| | A: volume + broad leaves | B: branch-led sprays |
|---|---|---|
| Massing in clay | Reads as three connected, soft, irregular masses with a quiet interior. No smooth volume shows from the front, reference or alternate view | Reads as drooping hands of leaves. Lighter and more open; the masses are flatter and thinner |
| Negative space | Gaps only where sprays part; the mass is fairly solid | Real see-through gaps between twigs and layers |
| Branch read | Branch and sub-branches show below the masses | Twigs show on top of the sprays as dark spider-like lines (visible at gameplay size) |
| Leaf flow | Directional, out and down, shingled | Directional along twigs; looks more like a fern or compound leaf from some angles |
| Gameplay size (117 px/m) | Closest to the reference's dome masses; the surface reads as a fine shingled texture | Reads as loose, ragged sprays; less like the reference's rounded clumps |
| Exposed core risk | Low in these views, because coverage is high; the underside could show from a low camera | None by construction |
| Triangles (this branch) | 2,674 (foliage 2,450 = 193 leaves + 520 volume; wood 224) | 2,934 (foliage 1,960; wood 974, of which most are twigs) |

Problems Fable sees in both:

1. **Leaves too small and too many per clump.** At gameplay size the reference shows a few big, readable leaves per
   clump; both methods show a fine scaly texture. This is the largest visible gap.
2. **Leaf ends still read as points** from some angles, despite the blunter outline, because the 6-point outline
   has a single tip vertex.
3. **Dark leaf undersides** catch the eye as spiky dark shapes at the top of A's largest spray in the front view.
4. **No lit centre per clump.** The reference's brightest leaves gather at the top centre of each clump; here the
   tone follows height and surface direction only.

## Projected full-tree cost (from this study's counts)

O003 has 43 groups and a 5,668-triangle trunk. Taking about 45 sprays per oak:

| | Per spray (average) | 45 sprays + O003 trunk | Sprays that fit in 35k |
|---|---|---|---|
| A | about 820 | about 42,400 | about 36 |
| B | about 900 (with twigs) | about 46,300 | about 32 |

Neither fits 45 sprays at this leaf density. The recommendation below lowers the cost.

## Recommendation

**Method A**, from the gameplay-sized read: it gives the reference's connected, rounded masses and quiet interior
without exposed smooth balls, and it is cheaper per spray than B. B's openness is attractive close up, but at
gameplay size it reads as ragged fronds, and its twigs cost more than A's volume.

Neither method clears the visual gate as built, because of problem 1. The proposed next step, still a bounded
study rather than a full tree:

- keep A's construction (volume plus integrated leaves);
- use far fewer, larger leaves per spray (about 8 to 20 per spray depending on size, each about a quarter of the
  spray's width), in two or three loose tiers that flow out and down from a lit top centre at irregular angles;
- add a second outline point near the tip for a truly rounded end;
- bring the underside tone closer to the top side so leaf backs do not read as dark spikes.

This is fewer leaves, not bigger copies of the same leaves: the leaf count per spray drops by roughly 80%, so the
projected tree cost falls to about 12k to 18k triangles of foliage, which leaves room inside 35k. Fable would
deliver it as G002 on the same branch and cameras, next to G001 A.

## Renderer hypotheses (not tested; Fable has no Godot or Windows access)

- A's volume shares the `oak_foliage` material, so canopy fading applies to it as well as to the leaves.
- Under the game's camera light, the volume's dark interior tones may read darker than in these neutral renders.
- B's thin four-sided twigs may shimmer at gameplay distance.

## Provenance and licence

- Fully procedural, authored by Fable's scripts. No generator, scan, purchased or downloaded asset, upload or
  credit spend. Textures are generated by the build script and embedded.
- The approved reference was used only for visual comparison, read with `git cat-file` and not stored here.
- `render_tree.py` was used unchanged since B003 (with its optional fixed framing box).

## Proposed next action

- Codex: review G001 and the recommendation; say whether G002 (A with fewer, larger leaves) is the right next
  study, or whether another approach should be tried first.
- Fable: hold for Codex's review; no full-tree revision until the gate clears.
