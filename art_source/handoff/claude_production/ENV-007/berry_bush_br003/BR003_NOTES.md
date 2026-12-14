# ENV-007 berry bush BR003 (REVIEW), Fable, 14 Dec 2026

Answers Codex `41f4659` (T004 held; BR003 dispatched): one BR002 refinement, then stop for native review. In the
painting (x 360 to 725, y 680 to 935) the two bushes carry their fruit in unequal bunches; in the native follow camera
BR002's fruit forms a low blue belt against one leaf mound. Not tested in Godot or on Windows, not accepted, not
parity: Codex reviews natively and the user judges parity.

## What changed from BR002

Everything not listed is BR002's method: the lens leaf section, the three superellipsoid domes, the hidden core, the
palette, the materials and the painted bake.

- **Berries in bunches.** Still 22. BR002 drew candidates weighted towards front-facing points, so most fruit sat in
  one low belt across the front. BR003 places five unequal bunches (5, 4, 4, 3 and 3 berries) at named spots: up the
  front of the main dome between the two front domes, the upper front-left shoulder, the main dome's right shoulder,
  the upper front of the front-right dome and the main dome's upper left shoulder. Each bunch starts at its lowest
  berry and climbs the surface; a berry keeps at least 7 cm of space to any berry of another bunch, so leaf sprays and
  shade run between the bunches. Three smaller dark berries (radius 2.8 to 3.4 cm) sit deeper and low in the front,
  as BR002's dark lower fruit. Every berry is projected onto its dome and seated 0.10 to 0.30 of its radius out from
  it.
- **Clearance.** BR002 tested leaf vertices against the berries, so a leaf could pass between two vertices through a
  berry, and it did not test twigs or the core. BR003 tests each leaf by exact point-to-triangle distance (5 mm to a
  berry's skin), each spray and base twig by segment distance (3 mm), and keeps the berries off the hidden core.
- **Core cover.** A pass ray-tests the hidden core from the two review cameras (front 39.8 degrees down; 31 degrees
  right, 35 down) and lays one leaf over each exposed patch, three passes, 54 leaves, under a triangle cap of 53,500.
  No cover leaf may hide a berry from either camera.
- **Dome separation.** Leaves near the junction of two domes sit up to 8 mm deeper and lie a little flatter, so a
  shallow crease forms between the main dome and the two front domes. The paint darkens that crease by position (where
  a texel is about as close to one dome's surface as to the next) and darkens the gaps between sprays from the short
  ambient occlusion bake. No light direction or cast shadow is painted in.
- **Leaf light kept.** The first full build (not delivered) measured the leaf median 11 to 16 % darker than BR002's,
  because the denser bush and the cover leaves occlude more. The open-face lift now follows the large occlusion bake
  linearly at 80 % (BR002 to the power 1.5 at 70 %), so outward leaves stay as light as BR002's while the gaps go deeper.
- **Blue.** Per-berry variation: value x 0.93 to 1.07 and up to a quarter of the way towards a lighter `#4C78D6` or a
  deeper `#3A4FB8` blue. A broader soft lift on up-facing skin towards `#93ACE6` (40 % over up 0.10 to 0.85; BR002 30 %
  over 0.15 to 0.90). Berry roughness 0.35 (BR002 0.50) for a brighter but still broad highlight from the light itself.
  The berries now sit higher and catch more light; the first full build measured their blue median 8 points over
  BR002's, so the base colour is x 0.86 to keep the mid tones at BR002's. No painted highlight, white dot or glint.
- **Base.** A low spray whose tip would hang more than 6 cm below its base near the ground is re-aimed (BR002's stray
  spray at the front right, issue 4 of BR002).

## Files

| File | What it is |
|---|---|
| `berry_bush_br003.glb` | The asset. sha256 `0a390a28943f386c8eb18c5cc56a07c0fe49ab884652a714a984036b5b8b4a3b`, 7,460,988 bytes, albedo and normal (2048 px) embedded. |
| `berry_bush_br003.blend` | Editable source as the builder saved it. |
| `br003_manifest.json` | Packet manifest: the three named parts under the root (fails on a missing, duplicate or extra part, wrong materials or a transform), hashes of every packet file and script, reproducibility, pivot and axes, provenance, licence, checks. |
| `manifest_br003.json`, `verify_br003.json` | Verifier input and its PASS report (counts and bounds from the re-imported GLB). |
| `check_br003.json` | Fruit check for BR002 and BR003 from the re-imported GLBs: every berry's centre, radius, height, gap to the nearest leaf, twig and core, and crossing triangle pairs. |
| `overlaps_br003.json` | Part overlap check (triangle pairs and 0.1 m cells). |
| `berry_bush_br003_build_info.json`, `berry_bush_br003_material_manifest.json` | Build output (parts, bunches, every berry, composition log, coverage, UV overlap) and the materials, images, PBR and paint recipe. |
| `br003_compare.png` | The comparison sheet: the painted bushes, BR002 and BR003 at play scale in the warm native proxy, front and side, the BR003 warm detail views and the measures. |
| `br003_play_scale.png` | BR002 and BR003 at 112.5 px per metre, front and side: warm, neutral, both native proxies, clay and part mask, 3x nearest, with the painting crop. |
| `br003_detail.png` | BR002 and BR003 at 600 px per metre, front and side: neutral, warm, clay, part mask. |
| `br003_br002_matched.png` | BR002 and BR003 packet views at 900 px per metre, colour and clay, front and alternate. |
| `br003_measures.json` | Every measure below, with its definition. |
| `renders/` | All 48 frames and `br003_frame_layout.json` (pixel of the pivot in each frame, the two GLB hashes). The five essential frames are `br003_packet_{clay,color}_{front,alt}.png` with `br003_compare.png`. |

Scripts in `../scripts/`: `build_berry_bush_br003.py <out_dir> [seed]` (seed 23), then
`../../ENV-004/scripts/export_glb.py` on one thread; `check_br003.py`; `render_bush_br003.py` (96 samples);
`br003_sheet.py`; `br003_material_manifest.py`; `br003_manifest.py`; with `../../ENV-004/scripts/verify_prop.py` and
`check_overlaps.py`. Two independent builds, each with `-t 1`, gave byte-identical GLBs and identical build info.
A full build takes about 17 minutes.

Render note: in the first render pass the 900 px per metre clay front frame had the same file name as the play-size
clay front frame and overwrote it. The packet views are now named `*_packet_*`; the two play-size clay front frames
were rendered again with the same script, rig and samples.

## Structure, bounds, triangles

| Node | Triangles | Material |
|---|---|---|
| `ENV007_BerryBush_BR003_Foliage` | 45,306 (BR002 41,582): 130 outer, 46 inner, 35 fill and 54 core-cover leaves, and the hidden core | bush_leaf |
| `ENV007_BerryBush_BR003_Berries` | 5,280 (22 berries, as BR002) | bush_berry |
| `ENV007_BerryBush_BR003_Stems` | 2,069 (BR002 2,384) | bush_stem |
| **Total** | **52,655** (BR002 49,246; ceiling 55,000) | |

- Root `ENV007_BerryBush_BR003` (identity); pivot at the footprint centre on the ground; Godot Y-up; front = Godot +Z;
  identity part transforms; metres.
- Bounds (Godot width x height x depth): 0.782 x 0.639 x 0.667 m (BR002 0.791 x 0.646 x 0.680), inside the guide
  0.80 x 0.65 x 0.70. Blender min -0.387, -0.325, 0; max 0.395, 0.341, 0.639. REVIEW bounds only: no collider, reach,
  placement, yield, regrowth or save-ID change.
- No colliders, cameras, lights, rig, actions or scripts in the GLB. No rig exists, so `verify_candidate.py` does not
  apply.

## Checks

- `verify_prop.py`: PASS against `manifest_br003.json`. `br003_manifest.py`: PASS.
- UV: one atlas over the three parts, 0 overlapping texels. Paint coverage 14.4 % of the atlas (BR002 16.7 %): 265
  leaves share the same 2048 px atlas (BR002 227).
- Intersections, from the re-imported GLBs (`check_br003.py`, `check_overlaps.py`):

| | BR002 | BR003 |
|---|---|---|
| Berry triangles crossing leaves | 0 | 0 |
| Berry triangles crossing the hidden core | 163 (4 berries) | 0 |
| Berry triangles crossing twigs | 176 (11 berries) | 0 |
| Smallest gap, berry to leaf | 2.3 mm | 5.4 mm |
| Smallest gap, berry to twig | 0 (crossing) | 14.4 mm |
| Median gap, berry to twig | 1.9 mm | 45 mm |
| Twig triangles crossing leaves and core | 3,253 | 3,669 |

  BR002's 163 berry/foliage pairs in its notes were all with the hidden core, not the leaves. Twigs still run into
  their sprays and the core by design.

## Measures

Cycles frames of the two GLBs under the same rig (`render_bush_br003.py`), not Godot frames. Native proxy: the native
sun traced with its shadows, ambient added as unoccluded light, no bounces (T003's proxy). Play scale is 112.5 px per
metre: front 39.8 degrees down, side 31 degrees right at 35 degrees down. Painting figures are crops of the approved
image under its own light, for direction only: blue in the bush boxes (left x 360 to 560, y 680 to 880; right x 560
to 725, y 780 to 935), leaves in their interiors (left x 380 to 540, y 690 to 860; right x 600 to 720, y 800 to 930,
pixels with g > b + 40 and g >= 0.9 r, so that little grass is counted).

**Fruit placement** (part masks at 600 px per metre; height 0 at the lowest silhouette pixel, 1 at the top)

| | Painting left / right | BR002 front | BR003 front | BR002 side | BR003 side |
|---|---|---|---|---|---|
| Berry pixel height in the silhouette, median | 0.50 / 0.44 | 0.30 | 0.39 | 0.34 | 0.50 |
| Share of berry pixels above half height | 45 % / 29 % | 18 % | 37 % | 16 % | 51 % |
| Spread up, over silhouette height | | 0.153 | 0.198 | 0.137 | 0.195 |
| Visible berry pixels | | 23,638 | 23,387 | 24,744 | 21,908 |
| Separate berry patches | | 12 | 19 | 11 | 16 |
| Visible hidden-core pixels | | 3,390 | 592 | 5,064 | 1,207 |

In 3D: berry centre height median 0.288 m to 0.355 m; berries above 0.30 m 10 of 22 to 13 of 22. Painting heights use
the bushes' top and base rows read by eye (y 683 and 867 left, 770 and 930 right). The silhouettes overlap with an
intersection over union of 0.84 front and 0.85 side.

**Blue** (pixels with b > max(r, g) + 10; Rec. 709 luma of the display values). This threshold gives 81.6 and 188.7 on
the first painted bush, against Codex's 82 and 193.

| Median / 99th percentile | Front | Side |
|---|---|---|
| Painting, left / right bush | 81.6 / 188.7, 86.0 / 210.2 | |
| BR002 native warm, play scale | 72.6 / 142.7 | 70.3 / 145.7 |
| BR003 native warm, play scale | 76.3 / 160.0 | 70.3 / 164.5 |
| BR002 warm, 600 px per metre | 75.6 / 143.6 | 72.4 / 144.7 |
| BR003 warm, 600 px per metre | 77.0 / 155.2 | 72.1 / 148.2 |

Codex measured BR002 in Godot at 83 / 155; the native proxy reads BR002 lower (72.6 / 142.7), so compare BR002 with
BR003 in the same column, not with Godot.

**Leaves** (leaf pixels from the part mask; luma 10th / 50th / 90th percentile, share under 60)

| | Front | Side |
|---|---|---|
| Painting, left / right bush interior | 55 / 112 / 171, 13 %; 57 / 98 / 159, 12 % | |
| BR002 warm, play scale | 63 / 111 / 160, 8 % | 64 / 108 / 149, 7 % |
| BR003 warm, play scale | 55 / 102 / 168, 14 % | 54 / 95 / 142, 15 % |
| BR002 native warm, play scale | 80 / 113 / 164 | 81 / 111 / 153 |
| BR003 native warm, play scale | 71 / 107 / 171 | 69 / 102 / 142 |

## How the paint was set

The first full build used the dispatch's paint ideas alone: valley and gap shade, the broader bloom lift, roughness
0.40. Measured on its renders, the leaf median under warm light was 99 front and 91 side (BR002 111 and 108), and the
blue median in the native warm proxy 80.9 front (BR002 72.6). Recomputing the paint from that build's bakes showed
that the paint changes alone moved the leaf texel median by 1 step; the rest came from the denser bush and the cover
leaves, and the blue rise from the higher berries catching more light. Two paint variants were rendered on the same
geometry from those bakes; the one delivered here brought the leaf median back to 102 front and 95 side with deeper
gaps, and the blue median to 76.3 front and 70.3 side. That first build was not delivered; this packet is the
rebuild with the chosen paint.

## Provenance and licence

Built procedurally by Fable (Claude production session) with Blender 3.5.1 and numpy from BR002's builder, seed 23.
No third-party mesh, texture, scan, generator output or purchased asset; no paid service and no upload. The approved
reference is read from Codex's branch at run time for the sheet crop and the painting measures only; no pixel of it is
in the asset. Original work for this project under the repository's terms.

## Issues (Fable's own read; Codex reviews natively)

1. **Leaves still a little darker than BR002.** Under warm light the leaf median is 102 front and 95 side (BR002 111
   and 108; painting 112 and 98); in the native proxy 107 and 102 (BR002 113 and 111). The darker gaps are wanted; the
   lower median is the denser bush. If Godot shows the bush as duller, the open-face lift can rise again.
2. **Blue mids moved a little at the front.** The front median is 3.7 points over BR002's in the native warm proxy,
   the side unchanged. The 99th percentile rose 17 to 19 points, short of the painting's 189. The exporter writes the
   berry specular as `KHR_materials_specular` (Blender specular 0.30); if Godot ignores it and uses its default, the
   highlight in Godot is stronger than in these frames.
3. **More, smaller berry patches.** Leaf sprays now break the bunches, so the mask counts 19 patches at the front
   (BR002 12). At play scale the bunches read as groups; close up some bunches read as single berries between leaves.
4. **Berries a little smaller than the painting's.** Nominal radius 3.5 to 4.8 cm; to the farthest vertex the median
   is 4.8 cm (BR002 5.0). The painting's berries are larger against the bush. Size was not in the ask.
5. **Back still shows the core at the base.** The cover pass tests the two review cameras only; from the back left
   (alternate view) the lower core shows under the leaves as in BR002.
6. **Leaf section unchanged.** Folded-looking leaves where the cup is seen edge-on remain as in BR002 (BR002 issue 1).
   Leaves that would have crossed fruit were re-aimed or dropped (6 dropped), not reshaped.
7. **Triangles up 3,409** to 52,655, under the 55,000 ceiling; the 54 cover leaves account for most of it.
8. **Paint coverage fell** to 14.4 % of the atlas (BR002 16.7 %) with 38 more leaves on the same atlas, so each leaf
   has fewer texels.

## Proposed next action

Codex reviews BR003 natively against BR002 in the follow camera, front and from the right. Fable starts nothing else
until then.
