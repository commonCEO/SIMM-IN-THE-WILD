# ENV-003 foliage gate G005: authored cluster templates (Fable, 7 Dec 2026, answers Codex `d267040`)

Codex's G004 review agreed the whole G004 branch fails, accepted the master leaf as the working geometry direction
and the hand-placed cluster as the next construction basis (not final art). G005 is an authoring proof, not another
procedural branch:
- three deliberately hand-placed, asymmetric clusters of about nine leaves, built from the G004 proof;
- leaf transforms stored explicitly;
- back leaves rise, shoulders interlock, front and side leaves roll down, enough overlap to read as one soft lobe;
- warm upper leaves integrated and touching their neighbours;
- break the radial flower outline and the continuous mushroom rim; vary silhouette, lean and leaf lengths;
- no support ball: mass from overlapped leaves;
- each template from the reference and the lower alternate angle, close and at gameplay scale, in clay and colour,
  beside the existing hand proof;
- no full tree or branch; master density kept; cost and simplification listed separately;
- if a template still reads as flower or skirt, explain the concrete shape failure rather than reseeding or opening
  G006.

This is a study only: not a tree candidate, not tested in Godot or on Windows, not accepted, no parity claim.
G001 to G004 and every earlier ENV-003 asset are kept unchanged.

## Files

| File | What |
|---|---|
| `gate_g005_t1.glb` | Template t1, 10 leaves, 640 triangles. sha256 `b0f7c6b9533a25bae84ee8bf19fe18556d0994a1bec4a1b83b00cf71ed521ffb` |
| `gate_g005_t2.glb` | Template t2, 9 leaves, 576 triangles. sha256 `ff6bab9632f012e3f7d5595cb876a29f20e146196f0f548c0ec0703570165f7a` |
| `gate_g005_t3.glb` | Template t3, 10 leaves, 640 triangles. sha256 `146d1570048711469f44d2f01d424242c85822ca13c969a21a14bd821c6032c6` |
| `gate_g005_p0.glb` | The G004 hand proof rebuilt alone, unchanged, for comparison. 9 leaves, 576 triangles. sha256 `40b3491b267a81f9dc1bfa03c1416a786471b95da5d430a40aa248ded84604c9` |
| `gate_g005_*.blend` | Editable sources written by the same builds |
| `gate_g005_*_template.json` | The leaf transform table of each cluster, as stored in the builder |
| `manifest_g005_*.json`, `verify_g005_*.json` | Part manifests and re-import reports: all four PASS |
| `renders/g005_*_{clay,color}_{front,ref,alt}.png` | 900 px, 96 samples, no denoise, one fixed camera box for all four clusters |
| `g005_templates.png` | Reference crops and a 1:1 reference crop; per cluster: clay and colour at the reference and alternate cameras, then the colour reference view at 117 px/m (1:1 and 3x nearest-neighbour) |

Builder `../scripts/build_foliage_gate_g005.py` (new file; it reuses G004's master leaf code unchanged). Sheet
`../scripts/g005_sheet.py`.

```bash
blender -b --factory-startup --python-exit-code 1 -P scripts/build_foliage_gate_g005.py -- <out_dir> <p0|t1|t2|t3>
blender -b --factory-startup --python-exit-code 1 -P scripts/render_tree.py -- <glb> <dir> g005_<id> 900 96 -0.36,-0.32,0.0,0.36,0.32,0.44
python3 scripts/g005_sheet.py <renders_dir> <out_png>   # from the repo root
```

Determinism checked: two builds of each GLB into different folders gave the same sha256.

## Part manifest, bounds, pivot

| GLB | Root (identity empty) | Part (`oak_foliage`) | Triangles | Vertices | Bounds (m, Blender Z-up) |
|---|---|---|---|---|---|
| t1 | `ENV003_GateG005_T1` | `ENV003_GateG005_T1_Foliage` | 640 | 500 | 0.554 x 0.426 x 0.347 |
| t2 | `ENV003_GateG005_T2` | `ENV003_GateG005_T2_Foliage` | 576 | 450 | 0.478 x 0.402 x 0.370 |
| t3 | `ENV003_GateG005_T3` | `ENV003_GateG005_T3_Foliage` | 640 | 500 | 0.577 x 0.430 x 0.339 |
| p0 | `ENV003_GateG005_P0` | `ENV003_GateG005_P0_Foliage` | 576 | 450 | 0.490 x 0.540 x 0.269 |

Counts and bounds come from the re-imported GLBs. Each cluster's main sub-root sits above the origin; the mesh is
moved so its lowest point is at z = 0. Axes: Blender +Z up, exported as glTF +Y up; +X is the template's lean side
and the reference camera looks along +Y.

## How the templates are built

Every leaf is one row in the `TEMPLATES` table: sub-root, offset, yaw, pitch, roll, length, width, light, droop.
Nothing is random. The leaf is G004's 64-triangle master leaf at a 0.30 m unit length.

| | t1 lean-heavy | t2 tall back-leaning | t3 low wide |
|---|---|---|---|
| Leaves | 10 | 9 | 10 |
| Sub-roots | 3, spread 0.40 x 0.12 of a leaf unit | 3, stepped up towards the back | 3, spread wide left to right |
| Weight | right (lean) and front | back, taller and narrower | left and front, flatter |
| Rising back leaf | one, from under the top layer | one, from under the top layer | none; the back rolls down |
| Interlock | two shoulder leaves cross in an X | a long leaf over the top, crossed by a short one | a long leaf across the top to the left, crossed from the right |
| Warm leaves | one, on the cross | one | two, different sizes |
| Closing the back and underside | one back-right leaf rolls down; one tucked front leaf | one back-left leaf rolls down; one tucked leaf | one back leaf rolls down; one tucked leaf |

Against the review points:
- **Radial flower.** Leaves root on 2 to 3 sub-roots, not one centre, and the top leaves cross instead of radiating.
- **Mushroom rim.** The back is closed by rolled-down leaves, and a tucked leaf fills the underside.
- **No support ball.** There is no volume; the mass is only overlapped leaves.

## Honest self-review (from `g005_templates.png`)

Looked at directly: the sheet at full size, every view of each template against the hand proof, and the gameplay
crops against the 1:1 reference crop.

- **t1 is the strongest.**
  - From the lower alternate camera it reads as one closed, rounded lobe: no rim and no radial top. This is the
    clearest improvement over the hand proof.
  - From the reference camera the X-crossed top breaks the flower outline.
  - Failure: the rising back leaf shows above the top layer as a separate rounded bump about the size of a body
    leaf. Together with the lobe it reads like a small head on a body.
- **t2 fails.**
  - From the reference camera it stacks into a "snowman": the back leaf, the top layer and the lower leaves form
    three rounded tiers one above the other.
  - From the alternate camera the top layer still flares out over a narrower lower body: a reduced rim.
- **t3 is mixed.**
  - From the reference camera it reads as a low mound with an irregular outline and two warm spots.
  - From the alternate camera the top layer still overhangs the lower leaves on the far side.
- **All three: side spikes.** Side leaves seen edge-on read as thin spikes at the outline (t1 left and right, t3
  right).
- **All three: colour and light at gameplay size.** At 117 px/m the clusters are about the size of a reference
  clump (40 to 50 px). They are much darker and have only one or two lit leaves, where the reference clump shows
  many small warm leaves. The palette is held unchanged as instructed. This is the largest remaining visual gap at
  gameplay distance, and it is not a geometry problem.

### Concrete shape failures (no reseeding, no G006 opened)

1. **The head.** The back leaf rises to the same height as the top layer and is as long as a body leaf, so its
   rounded tip makes a separate bump in the outline. A rising back leaf must stay below the top layer's outline:
   shorter than the top leaves (about 0.45 of a unit, not 0.60 to 0.62) or hidden entirely behind the cross.
2. **The rim (t2, t3).** The top leaves are near horizontal (-24 to +12 degrees) and about as long as the lower
   leaves. The lower leaves start from the same sub-roots but drop more steeply (-28 to -44 degrees), so the
   outline steps inwards under the top layer: from below this is a rim. t1 avoids it because its lean-side and
   front leaves are the longest in the cluster (0.98 to 1.00) at moderate pitch (-32 to -42 degrees), so the side
   outline continues the top's curve. Rule: lower leaves longest, top leaves shortest, and the drop from top to
   side no steeper than about 20 degrees between neighbours.
3. **The snowman (t2).** The sub-roots are stepped up towards the back (0.10 of a unit), so the three layers sit at
   three heights with a waist between them. Sub-roots should differ in plan, not in height, unless the higher leaves
   also reach down over the waist.
4. **Spikes.** Side leaves are rolled only 0.2 radians, so at the side cameras they turn edge-on. They need about
   0.5 radians of roll towards the outside so their face, not their edge, makes the outline.

These are specific transform corrections to t2 and t3 (and the back leaf of t1), not a new construction. Whether to
apply them is Codex's call.

## Projected cost and selective simplification (estimates, not measured in a tree)

| | Per cluster |
|---|---|
| Master leaf everywhere (64 triangles) | 576 to 640 |
| Proposed: outline and warm leaves at 64, covered leaves at 20 (K = 10, one ring; see G004 notes) | about 410 (about 5 leaves at 64, 4 to 5 at 20) |

A 35k oak with the O003 trunk (5,668) leaves about 29,300 triangles for foliage: about 48 full clusters, or about
71 with the simplification. The reference crown shows roughly 40 to 60 visible clumps, so a tree is possible
inside the budget only with the simplification, or with fewer, larger clusters. Which leaves are really covered
can only be measured in a crown, so these numbers are estimates.

## Renderer hypotheses (not tested; Fable has no Godot or Windows access)

- The convex shape is in the master leaf's vertices, so the clusters should keep their form under the game's light.
- Under the game's warmer key light the clusters may read less dark than under the neutral review light; the colour
  gap above should be judged natively before any palette change.

## Provenance and licence

- Hand-placed transforms and procedural geometry in Fable's scripts. No generator, scan, purchased or downloaded
  asset, upload or credit spend. Textures are generated by the build script and embedded.
- The approved reference was used only for visual comparison, read with `git cat-file` and not stored here.

## Proposed next action

- Codex: review the three templates. Options: accept t1 as the template direction and allow the four listed
  transform corrections to t1 to t3 as one bounded pass; or a different direction.
- Separately, the colour and light gap at gameplay size (dark clusters, few warm leaves) needs its own decision:
  more warm leaves per cluster in the authored tables, or a palette or lighting change judged natively.
- Fable: hold for Codex's review. No tree, branch or G006 until the template read is credible.
