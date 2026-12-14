# ENV-007 berry bush BR004 (REVIEW), Fable, 14 Dec 2026

Answers Codex `27a9f94` (BR004 dispatched): fruit stalks from the twigs to every berry, separate checks for unsupported
fruit, through-crossings and blades through berries, fewer leaf piercings with the bunches and the silhouette kept, a
lower view, then stop for native review. Not tested in Godot or on Windows, not accepted, not parity: Codex reviews
natively and the user judges parity.

## What changed from BR003

Everything not listed is BR003's method: the 22 berries in the same five bunches and three deep berries at the same
centres and radii, the three domes, the hidden core, the lens leaf section, the palette, the materials and the paint
recipe. Berry roughness stays 0.35.

- **Fruit stalks.** Each bunch now hangs on a rachis that branches off the nearest base twig at radius 5.8 mm or more,
  bows inward first, runs 1.2 to 5.2 cm behind its berries (the first clear distance of 1.2, 2.0, 2.8, 3.8 and 5.2 cm;
  7 of 8 rachises use 2.0 cm) and tapers from 5.0 to 3.2 mm. Each berry has one pedicel from its rachis into the back
  of the berry, opposite the dimple, 2.0 to 3.6 cm long (median 3.0 cm), tapering from 2.7 to 2.0 mm, entering the
  skin 4 mm. The three deep berries each have their own short rachis. 8 rachises, 22 pedicels, 9 base twigs (BR003 12).
- **Leaves placed against each other.** BR003 placed leaves against fruit only. BR004 keeps a per-leaf index and tries
  up to 12 aims per leaf (turns of 15 and 30 degrees, flatter and steeper, diving 0 to 10 degrees, two shorter tries)
  and keeps the first aim that touches no other leaf, or else the one with the least contact. Leaves keep 1.5 mm off
  the pedicels and off the rachis away from its twig. A repair pass then ray-tests every contact from the front, side,
  alternate and a low view (12 degrees down) and re-aims the offender, five rounds: 184, 137, 112, 89 and 76 seen
  pairs.
- **Sprays.** Outer spray points keep 12 cm apart and 2 cm off berry skin. Sprays near a bunch point away from it so
  the leaves part round the fruit (28 of 64 sprays); crown sprays radiate. The leaves of one spray share one base
  vertex, so a spray is one welded piece. A spray's twig is built only if the spray kept a leaf.
- **Leaf surface.** A fainter central groove (0.010 to 0.030, BR003 0.03 to 0.07), less curl (0.05 to 0.25, BR003
  0.10 to 0.50) and less twist (within 0.12 radians, BR003 0.25) for rounder leaf surfaces and fewer hard edge-on
  folds.
- **Core cover.** The cover pass now tests all four views and lays each cover leaf close along the core where it
  shows (2.2 cm out, 4 to 12 degrees off the surface, falling back to 1.1 cm with a leaf 0.78 the size), five
  passes, 30 leaves. Leaves stay under the guide height.

The docstring of `build_berry_bush_br004.py` was re-wrapped after the two builds to state the rachis distances
exactly; the code after it is byte-identical to the built copy, and a preview build after the change gave the same
preview GLB hash.

## Files

| File | What it is |
|---|---|
| `berry_bush_br004.glb` | The asset. sha256 `48ab6973151e0e38eb11c11c9b0feac388b73a961136c3d90d8a12097bd8910b`, 7,344,288 bytes, albedo and normal (2048 px) embedded. |
| `berry_bush_br004.blend` | Editable source as the builder saved it. |
| `br004_manifest.json` | Packet manifest: the three named parts under the root (fails on a missing, duplicate or extra part, wrong materials or a transform), the support and berry-crossing counts, hashes of every packet file and script, reproducibility, pivot and axes, provenance, licence, checks. |
| `manifest_br004.json`, `verify_br004.json` | Verifier input and its PASS report (counts and bounds from the re-imported GLB). |
| `check_br004.json` | Fruit and support check for BR003 and BR004 from the re-imported GLBs: every berry's centre, radius, height, gaps, crossing pairs, the stem piece it hangs from, and pedicel and rachis crossings with leaves. |
| `leaf_contacts_br004.json` | Leaf piercing for BR002, BR003 and BR004 by Codex's method, with the pairs seen from each review view. |
| `overlaps_br004.json` | Part overlap check (triangle pairs and 0.1 m cells). |
| `berry_bush_br004_build_info.json`, `berry_bush_br004_material_manifest.json` | Build output (parts, bunches, berries, stalks, composition log with the repair rounds and contacts by pass, coverage, UV overlap) and the materials, images, PBR and paint recipe. |
| `br004_compare.png` | The comparison sheet: the painted bushes, BR003 and BR004 at play scale in the warm native proxy, front and side, the BR004 warm detail views and the measures. |
| `br004_play_scale.png` | BR003 and BR004 at 112.5 px per metre, front, side and low: warm, neutral, both native proxies, clay and part mask, 4x nearest, with the painting crop. |
| `br004_detail.png` | BR003 and BR004 at 600 px per metre, front, side and low: neutral, warm, clay, part mask. |
| `br004_low_stalks.png` | The low view (12 degrees down) at 600 and 112.5 px per metre in clay, warm and part mask, for the stalks. |
| `br004_br003_matched.png` | BR003 and BR004 packet views at 900 px per metre, colour and clay, front and alternate. |
| `br004_measures.json` | Every measure below, with its definition. |
| `renders/` | All 68 frames and `br004_frame_layout.json` (pixel of the pivot in each frame, the two GLB hashes). The five essential frames are `br004_packet_{clay,color}_{front,alt}.png` with `br004_compare.png`. |

Scripts in `../scripts/`: `build_berry_bush_br004.py <out_dir> [seed]` (seed 23), then
`../../ENV-004/scripts/export_glb.py` on one thread; `check_br004.py`; `check_leaf_contacts.py`;
`render_bush_br004.py` (96 samples); `br004_sheet.py`; `br004_material_manifest.py`; `br004_manifest.py`; with
`../../ENV-004/scripts/verify_prop.py` and `check_overlaps.py`. Two independent builds, each with `-t 1`, gave
byte-identical GLBs and identical build info. The two builds ran side by side in about 24 minutes.

## Structure, bounds, triangles

| Node | Triangles | Material |
|---|---|---|
| `ENV007_BerryBush_BR004_Foliage` | 38,842 (BR003 45,306): 118 outer, 69 inner, 3 fill and 30 core-cover leaves (BR003 130, 46, 35 and 54), and the hidden core | bush_leaf |
| `ENV007_BerryBush_BR004_Berries` | 5,280 (22 berries, as BR003) | bush_berry |
| `ENV007_BerryBush_BR004_Stems` | 4,752 (BR003 2,069): 9 base twigs, 8 rachises, 22 pedicels and the spray twigs | bush_stem |
| **Total** | **48,874** (BR003 52,655; ceiling 55,000) | |

- Root `ENV007_BerryBush_BR004` (identity); pivot at the footprint centre on the ground; Godot Y-up; front = Godot +Z;
  identity part transforms; metres.
- Bounds (Godot width x height x depth): 0.732 x 0.623 x 0.657 m (BR003 0.782 x 0.639 x 0.667), inside the guide
  0.80 x 0.65 x 0.70. Blender min -0.380, -0.319, 0; max 0.352, 0.338, 0.623. REVIEW bounds only: no collider, reach,
  placement, yield, regrowth or save-ID change.
- No colliders, cameras, lights, rig, actions or scripts in the GLB. No rig exists, so `verify_candidate.py` does not
  apply.

## Checks

- `verify_prop.py`: PASS against `manifest_br004.json`. `br004_manifest.py`: PASS.
- UV: one atlas over the three parts, 0 overlapping texels. Paint coverage 16.8 % of the atlas (BR003 14.4 %).

**Fruit support and blades through berries** (`check_br004.py`, from the re-imported GLBs)

| | BR003 | BR004 |
|---|---|---|
| Berries hanging from a stem piece | 0 of 22 | 22 of 22 |
| Berries with exactly one stalk | 0 | 22 |
| Berries crossed by more than one stem piece | 0 | 0 |
| Smallest gap, berry to a stem it does not hang from | 14.4 mm | 9.0 mm |
| Berry triangles crossing leaves | 0 | 0 |
| Berry triangles crossing the hidden core | 0 | 0 |
| Smallest gap, berry to leaf | 5.4 mm | 6.3 mm |
| Pedicels crossing leaves | | 0 of 22 |
| Rachises crossing leaves | | 8 of 8 (426 triangle pairs); 1 with a crossing seen from a review view |

The 484 berry/stem triangle pairs are the 22 pedicel insertions (4 mm into the back of each berry). Stem/foliage
triangle pairs are 5,142 (BR003 3,669): twigs and rachises run into their sprays and the core by design.

**Leaf piercing** (`check_leaf_contacts.py`, Codex's method: foliage welded by position, cores excluded, pairs of
pieces whose triangles cross; seen = a crossing point visible from the camera)

| | BR002 | BR003 | BR004 |
|---|---|---|---|
| Crossing pairs | 266 | 774 | 194 |
| Pairs seen from any review view | 111 | 232 | 73 |
| Seen front / side / alternate / low | | 150 / 115 / 56 / 122 | 32 / 51 / 25 / 37 |
| Leaf pieces (after welding) | 123 | 173 | 94 |

A BR004 spray welds into one piece, so the metric does not count leaves of the same spray crossing each other. The
builder counts those separately: 84 outer and 29 inner sibling pairs cross more than 3 cm from their shared base, 11
of them seen from a review view. By pass, most seen contacts are outer leaf on outer leaf (140 pairs, 35 seen) and
cover leaf on cover leaf (46 pairs, 11 seen).

## Measures

Cycles frames of the two GLBs under the same rig (`render_bush_br004.py`), not Godot frames. Native proxy as in
BR003. Play scale is 112.5 px per metre: front 39.8 degrees down, side 31 degrees right at 35 degrees down, low 12
degrees down. Painting figures as in the BR003 notes.

**Fruit placement** (part masks at 600 px per metre; height 0 at the lowest silhouette pixel, 1 at the top)

| BR003 / BR004 | Front | Side | Low |
|---|---|---|---|
| Berry pixel height in the silhouette, median (painting 0.50 / 0.44) | 0.39 / 0.48 | 0.50 / 0.53 | 0.40 / 0.55 |
| Share of berry pixels above half height (painting 45 % / 29 %) | 37 % / 47 % | 51 % / 56 % | 39 % / 56 % |
| Visible berry pixels | 23,387 / 29,087 | 21,908 / 29,574 | 20,823 / 28,307 |
| Separate berry patches | 19 / 18 | 16 / 13 | 14 / 16 |
| Visible hidden-core pixels | 592 / 2,222 | 1,207 / 2,489 | 746 / 2,528 |
| Silhouette intersection over union, BR003 with BR004 | 0.85 | 0.82 | 0.83 |

The berries did not move in 3D (centre height median 0.355 m in both). They rank higher in the silhouette because the
bush is 1.6 cm lower and fewer leaves cover the upper fruit.

**Blue** (pixels with b > max(r, g) + 10; median / 99th percentile of Rec. 709 luma; painting 81.6 / 188.7 left,
86.0 / 210.2 right)

| BR003 / BR004 | Front | Side | Low |
|---|---|---|---|
| Native warm, play scale | 76.3 / 160.0, 81.8 / 165.2 | 70.3 / 164.5, 72.3 / 168.7 | 70.1 / 156.1, 70.8 / 165.4 |
| Warm, 600 px per metre | 77.0 / 155.2, 81.3 / 159.8 | 72.1 / 148.2, 74.5 / 156.6 | 73.1 / 149.9, 75.1 / 155.3 |

**Leaves** (leaf pixels from the part mask; luma 10th / 50th / 90th percentile, share under 60; painting left
55 / 112 / 171, 13 %, right 57 / 98 / 159, 12 %)

| | Front | Side | Low |
|---|---|---|---|
| BR003 warm, play scale | 55 / 102 / 168, 14 % | 54 / 95 / 142, 15 % | 58 / 105 / 146, 12 % |
| BR004 warm, play scale | 64 / 128 / 205, 8 % | 60 / 114 / 160, 10 % | 62 / 124 / 182, 9 % |
| BR003 native warm, play scale | 71 / 107 / 171 | 69 / 102 / 142 | 72 / 107 / 145 |
| BR004 native warm, play scale | 81 / 126 / 203 | 77 / 113 / 159 | 77 / 121 / 179 |

## How the leaf placement was set

Previews on the same seed, read with Codex's metric. Strict placement (no leaf kept with any contact) left 39 outer
leaves and 461 exposed core points, so leaves are kept with the least contact and the repair pass cleans up the seen
ones. Fewer outer sprays were tried at 0.82 and 0.90 of BR003's outer spray count: 0.82 left more core showing, more
seen contacts and a height of 0.672 m over the guide; 0.90 gave 317 pairs and 126 seen. The full count gave 194 and
73 and is delivered; the height cap was added after the 0.82 preview.

## Provenance and licence

Built procedurally by Fable (Claude production session) with Blender 3.5.1 and numpy from BR003's builder, seed 23.
No third-party mesh, texture, scan, generator output or purchased asset; no paid service and no upload. The approved
reference is read from Codex's branch at run time for the sheet crop and the painting measures only; no pixel of it is
in the asset. Original work for this project under the repository's terms.

## Issues (Fable's own read; Codex reviews natively)

1. **Leaves lighter than BR003 and the painting.** Under warm light the leaf median at play scale is 128 front, 114
   side and 124 low (BR003 102, 95 and 105; painting 112 and 98). The paint recipe is unchanged; the likely cause,
   not yet separated, is that the paint follows the occlusion bake and the bush has 45 fewer leaves (220, BR003 265),
   so less is occluded. The gap shade and the share under 60 fell with it (8 %, BR003 14 %, painting 13 %).
2. **More of the hidden core shows.** 2,222 to 2,528 core pixels at 600 px per metre (BR003 592 to 1,207), mostly as
   red patches between the bunches in the part masks. The fifth cover pass still found 80 exposed core points.
3. **Narrower, boxier silhouette.** Width 0.732 m (BR003 0.782), height 0.623 m (BR003 0.639). The sides read flatter
   than BR003's and the painting's rounded mounds, and some low leaves splay out at the lower left in the low view.
4. **Stalks show between the berries.** The rachises read as thin dark lines above and between some bunches at 600 px
   per metre (yellow in the part masks); at play scale they are one or two pixels. Pedicels hide behind their berries.
5. **Blue exposure moved.** Visible berry pixels rose 24 to 36 % and the front blue median in the native warm proxy
   rose 5.5 points (side 2.0, low 0.7). The 99th percentile rose 4 to 9 points, still short of the painting's 189.
6. **Piercing is reduced, not gone.** 73 seen pairs remain by Codex's metric (BR003 232), most of them outer leaf on
   outer leaf; 11 more seen sibling crossings inside sprays are not counted by the welded metric. One rachis crossing
   with a leaf is seen from a review view.
7. **Outer spray count unchanged.** The ask was fewer, better spaced outer sprays. The spacing rule thins the sprays
   that keep leaves (36 of 55 planned outer sprays; 118 outer leaves, BR003 130), but the planned count is BR003's,
   because the two thinner settings tried were worse on core exposure and piercing.
8. **Stems up.** Stem triangles 4,752 (BR003 2,069) and stem/foliage crossings 5,142 (BR003 3,669), from the stalks.
9. **Berry insertion.** Every berry has 4 mm of pedicel inside its skin by design (484 triangle pairs); at play scale
   and at 600 px per metre the insertion is behind the berry.

## Proposed next action

Codex reviews BR004 natively against BR003 in the follow camera, front, from the right and low, with attention to
issues 1 to 3. If the stalks and piercing are right but the leaf value and core exposure are not, a BR005 would keep
the stalks and placement and restore leaf density and gap shade. Fable starts nothing else until then.
