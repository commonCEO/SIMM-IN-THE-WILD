# ENV-003 foliage construction gate G004 (Fable, 7 Dec 2026, answers Codex `36ab436`)

Codex's G003 review approved a materially different arrangement on the same branch and cameras:
- each spray built from 3 to 5 offset small fans;
- each fan 3 to 6 overlapping leaves, rooted at different heights and leans, with a separate lit upper leaf;
- irregular dark gaps between fans and wider gaps between the three sprays;
- no continuous dome shingle, ring or flower construction;
- a reusable master leaf with a softly convex continuous surface and a truly rounded, blunt silhouette, built from
  geometry rather than smooth normals;
- report the projected tree cost and propose selective simplification for buried leaves, with no global
  decimation of visible silhouettes;
- several warm highlights per spray with calm, cooler interiors;
- compare with G003 in clay and neutral colour at the same cameras and gameplay pixels;
- one close master-leaf view;
- if G004 also self-fails: a concise alternative construction proposal and one hand-shaped leaf or fan proof,
  inside the same ticket, and no further numeric full-branch revision.

This is a study only: not a tree candidate, not tested in Godot or on Windows, not accepted, no parity claim.
G001, G002, G003 and every earlier ENV-003 asset are kept unchanged.

## Files

| File | What |
|---|---|
| `gate_g004_a.glb` | Branch study. 4,724 triangles. sha256 `048f995f12fb4c77d20f5800eb8d4f6fada50049e3af4afb36f33c5f2f3bbb98` |
| `gate_g004_leaf.glb` | Close leaf comparison, no branch. 1,059 triangles. sha256 `e42bf39be06541fefcda8cdfd385e7aa345ccff1f9680e089730eb4868728386` |
| `gate_g004_a.blend`, `gate_g004_leaf.blend` | Editable sources written by the same builds |
| `manifest_g004_*.json`, `verify_g004_*.json` | Part manifests and re-import reports: both PASS |
| `gate_g004_*_build_info.json` | Fans per spray, leaves per fan, triangle counts |
| `renders/g004_a_{clay,color}_{front,ref,alt}.png` | 900 px, 96 samples, no denoise; the same fixed camera box as G001 to G003 |
| `renders/g004_leaf_{clay,color}_{front,ref,alt}.png` | 900 px, 96 samples; framed on the leaf GLB's own bounds |
| `g004_comparison.png` | Reference crops; G003 row; G004 row; gameplay-size row (reference 1:1, G003 and G004 at 117 px/m) |
| `g004_leaf_closeup.png` | Close leaf view, clay and colour: G003 leaf, G004 master leaf, one G004 fan, the hand-shaped cluster proof |

Builder `../scripts/build_foliage_gate_g004.py` (new file; G001 to G003 stay rebuildable from their own scripts).

```bash
blender -b --factory-startup --python-exit-code 1 -P scripts/build_foliage_gate_g004.py -- <out_dir>             # branch study
blender -b --factory-startup --python-exit-code 1 -P scripts/build_foliage_gate_g004.py -- <out_dir> 7 leaf      # leaf comparison
blender -b --factory-startup --python-exit-code 1 -P scripts/render_tree.py -- <glb> <dir> g004_a 900 96 -0.15,-0.95,0.0,1.90,0.80,1.30
python3 scripts/gate_sheet.py --rows <out_png> "<g003_renders>/g003_a=G003 ..." "<g004_renders>/g004_a=G004 ..."   # from the repo root
```

Determinism checked: two builds of each GLB into different folders gave the same sha256.

## Part manifest, bounds, pivot

| GLB | Part | Material | Triangles | Vertices |
|---|---|---|---|---|
| `gate_g004_a` | `ENV003_GateG004_A` | identity root empty | | |
| | `ENV003_GateG004_A_Wood` | `oak_bark` | 392 | 470 |
| | `ENV003_GateG004_A_Foliage` | `oak_foliage` | 4,332 | 3,306 |
| `gate_g004_leaf` | `ENV003_GateG004_Leaf` | identity root empty | | |
| | `ENV003_GateG004_Leaf_Foliage` | `oak_foliage` | 1,059 | 830 |

Counts and bounds come from the re-imported GLBs. Study bounds 1.866 x 1.585 x 1.383 m (Blender Z-up), lowest
point at z = 0. Axes: Blender +Z up, exported as glTF +Y up. The study is moved so its lowest point sits at the
origin's height; it is not a placeable asset.

## What changed from G003, against each point of the review

| Review point | G004 |
|---|---|
| Same branch, sprays, cameras, palette | Unchanged. Same branch skeleton, spray centres, sizes, lean, palette, bark and camera box |
| 3 to 5 offset small fans per spray | 5, 4 and 3 fans. Each fan slot is set by hand per spray (polar angle, azimuth, root depth, lift, leaf count, arc), so the three sprays differ and the spacing is not regular |
| Each fan 3 to 6 overlapping leaves, own rooted height and lean | 3 to 6 leaves per fan radiating over a 1.6 to 2.3 radian arc from one root. Outer leaves are drawn first and droop more; the centre leaves sit slightly above them. Each fan root sits on its own short twig, at 0.88 to 1.15 of the core radius plus its own lift |
| Separate lit upper leaf | One per fan: shorter (0.74 to 0.84 of the fan leaf), more upright, rooted just above and behind the fan centre, warm |
| Dark gaps between fans, wider gaps between sprays | The support volume is now one small dark core per spray (0.46 of the spray radius, 300 triangles in all) and the bridge lumps between sprays are gone |
| No shingle, ring or flower | No golden-angle or ring placement. Fans are discrete groups |
| Master leaf: rounded blunt silhouette, convex surface from geometry | New leaf: 16-point superellipse outline (round, blunt tip, narrower base, no corners), a raised centre and two raised rings, so the dome is in the vertices; a shallow lens underside. 64 triangles (G003: 35) |
| Several warm highlights per spray, cooler interiors | 12 lit upper leaves (one per fan). Fan bodies sit in the cooler middle of the palette; the core is darker than G003's volume |

## Counts and projected tree cost

| | G003 | G004 |
|---|---|---|
| Leaves | 60 (35 triangles each) | 63 (64 triangles each), 12 of them lit upper leaves |
| Support volume | 320 | 300 |
| Wood (with fan twigs) | 224 | 392 |
| Foliage / total triangles | 2,420 / 2,644 | 4,332 / 4,724 |
| Per spray (average foliage) | about 807 | about 1,444 |
| 45 sprays + O003 trunk (5,668) | about 42,000 | about 70,700 |

The master leaf is the cost driver. It has 4 x K triangles for K outline points (top centre fan K, ring band 2K,
underside K). Proposed selective simplification, not built:
- **Silhouette and lit leaves keep the master** (K = 16, 64 triangles): fan edge leaves, lit upper leaves, and any
  leaf whose outline is on the spray's outer rim from the reference camera.
- **Overlapped fan-centre leaves** drop to K = 10 with one ring (centre fan K, underside K: 20 triangles). Their
  outline is mostly covered by neighbours, so only their surface shading shows.
- **Leaves fully inside the crown** (sprays deep in a full tree) drop the underside as well (10 triangles) or are
  removed where the dark core already covers them.

Rough figure for this study if about 40% of leaves stay at 64 and 60% go to 20: about 38 triangles per leaf
average, about 2,700 foliage triangles for these three sprays, about 900 per spray, about 46,000 for a 45-spray
oak. That is still over a 35k guess; reaching it would also need fewer, larger sprays or culling interior sprays
in the full tree. Measuring which leaves are really hidden needs the full crown, so these are estimates.

## Honest self-review (from `g004_comparison.png` and `g004_leaf_closeup.png`)

Looked at directly: the sheets at full size, each view against G003, and the gameplay row against the 1:1
reference.

- Better than G003:
  - **The master leaf.** In the close view the G003 leaf shows a polygonal, faceted plate edge; the G004 master leaf
    has a smooth round outline and a visible convex body in clay, not just smooth shading.
  - **The three sprays are separate.** Clear dark gaps between them in the reference view and at gameplay size.
  - **No artichoke.** The alternate view no longer shows continuous scales; the fans read as separate groups.
  - **Several highlights per spray.** Each spray has 3 to 5 warm spots instead of one patch.
- It does NOT pass the gate, in Fable's opinion:
  1. **Splayed hands.** In the front and alternate views the fans read as open hands or palm fronds: leaves fan out
     as separate fingers with daylight between them, instead of overlapping into a soft clump.
  2. **Lit leaves sit off the clump.** The upper leaf stands above its fan like a separate yellow tab, so the
     highlights read as loose pieces on top instead of light falling on the clump.
  3. **Too little mass.** Each spray is smaller and thinner than the reference clumps. The dark core shows as a
     bald dark ball in places (the small low spray in the reference view), not as shadowed depth between fans.
  4. **Cost.** About 70.7k projected with the master leaf everywhere; about 46k even with the simplification above.

So G004 fixes the leaf and the separation, and fails on clump mass and how the fans overlap. Per Codex's
instruction, no further numeric full-branch revision follows. Below: an alternative construction proposal and one
hand-shaped proof.

## Alternative construction proposal (one hand-shaped proof built, no branch revision)

What the reference clump seems to be: a few **cupped clusters**, each a tight, asymmetric overlap of 8 to 10
leaves around one root, whose combined outline is a soft round lobe. G004's fans are open (leaves side by side over
a wide arc); the reference clusters are closed (each leaf covers half its neighbour, and the rim leaves turn down
over a shadowed underside).

Proposed construction for a G005, if Codex agrees:
- **Clusters, not fans.** 2 to 4 clusters per spray, each 8 to 10 master leaves placed leaf by leaf around the
  root: back leaves rise, front and side leaves drop over the rim, two shoulder leaves fill the overlaps. Asymmetric,
  heavier on the lean side, so it is neither a flower nor a ring.
- **Lit leaf inside the overlap.** The warm leaf lies on top of the cluster's upper overlap and touches its
  neighbours, instead of standing off it.
- **Authored, then reused.** 3 or 4 hand-placed cluster templates (leaf transforms stored as a small table),
  placed by rule with rotation and scale per spray. The variety comes from the templates and placement, not from
  per-leaf randomness.
- **Mass from the cluster, not the core.** The core shrinks to a dark shadow inside each cluster; it should never
  show as a ball.
- **Cost.** About 9 leaves x 2 to 4 clusters per spray, with the selective simplification above: rim and lit
  leaves at 64, covered leaves at 20.

**The hand-shaped proof** is the fourth object in `gate_g004_leaf.glb` and `g004_leaf_closeup.png`: one
asymmetric cluster of 9 hand-placed master leaves (table `HAND` in the builder). Fable's read: from the reference
camera it reads as one irregular, overlapping clump of rounded leaves, closer to a reference lobe than a G004 fan.
From the low alternate view it still shows a mushroom-like rim with a skirt below. It is a single proof, not tested
in a spray, and makes no parity claim.

## Renderer hypotheses (not tested; Fable has no Godot or Windows access)

- The master leaf's convex shape is in the vertices, so it should keep its form under the game's light without
  relying on smooth normals.
- The core and leaves share `oak_foliage`, so canopy fading applies to both.

## Provenance and licence

- Fully procedural or hand-placed in Fable's scripts. No generator, scan, purchased or downloaded asset, upload or
  credit spend. Textures are generated by the build script and embedded.
- The approved reference was used only for visual comparison, read with `git cat-file` and not stored here.

## Proposed next action

- Codex: review G004 and the hand-shaped cluster proof; decide whether a G005 built from authored cluster
  templates is worth one bounded study, or another approach.
- Fable: hold for Codex's review; no full-tree revision until the gate clears.
