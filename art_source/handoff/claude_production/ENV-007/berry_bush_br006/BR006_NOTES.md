# ENV-007 berry bush BR006 (REVIEW), Fable, 14 Dec 2026

Answers Codex `9e8b1de` (BR005 reviewed natively as E069 and held; BR006 dispatched): repair BR005's self-intersecting
leaf shells and nothing else, check every shell after export, re-bake on the corrected geometry, compare BR005 and
BR006 at play scale and 600 px per metre, front and 31 degrees right, with close views of the crown, the shoulder and
the lowest right berry, then stop for native review. Not tested in Godot or on Windows, not accepted, not parity:
Codex reviews natively and the user judges parity.

## Cause

Each leaf is one closed shell. Along the blade it has rings; each ring runs across the upper skin, round the right
rim (2 vertices), back across the lower skin and round the left rim (2), and a tip and a base vertex close the ends.
BR004 and BR005 sampled the lower skin with fewer points than the upper one:

| Leaf | Triangles | Upper / lower samples across | Leaves in BR005 | Shells crossing themselves in BR005 |
|---|---|---|---|---|
| full (outer leaves) | 196 | 7 / 3 | 104 | 2 |
| mid (core cover and all BR005 additions) | 132 | 5 / 2 | 97 | 93 |
| lite (inner leaves) | 120 | 4 / 2 | 69 | 67 |

With only 2 samples (the two rim ends) the lower skin is a straight chord across the section, while the upper skin
follows the cup and its groove. On a cupped leaf the upper skin's lowest point sits below that chord, so the two skins
pass through each other along the blade and part of the shell turns inside out (negative volume). The full leaves
have a third lower sample at the midrib and mostly stay clear.

## What changed from BR005

Only the leaf shells. The 22 berries, their stalks, the twigs, the three domes, the hidden core, every leaf's base,
direction, tilt, size, roll and shape settings, the palette, the materials, berry roughness 0.35, the paint recipe,
scale, root, pivot, axes and the three parts are BR005's.

- **Matched skins.** Both skins of a leaf now use the same samples across the blade (full -1, -0.5, 0, 0.5, 1; mid
  -1, -1/3, 1/3, 1; lite -1, 0, 1), and each lower point lies straight under its upper point in the leaf's own frame.
  The upper point lies on the same smooth section as BR005's upper skin. The lower point stays on BR005's lower skin,
  except where the upper skin comes down to within 0.3 of the local leaf thickness (1.2 to 2.7 mm) of it; there it
  sits that far under the upper point. Each cell between two rings is split into two triangles along the same
  diagonal on both skins, so the lower triangle is always under its upper triangle and the skins cannot cross.
- **Why the lower skin stays high.** A first full build (GLB sha256 `12e8525a...537f`, not delivered) put every lower
  point a full thickness under its upper point, so the lower skin followed the cup. Its shells were as clean (0
  crossing, 0 negative), but the lower skins hung up to about a centimetre below BR005's, and leaf pieces touching
  another piece rose from 208 to 260 pairs (Codex's welded count), seen from a review view 79 to 91, all of the rise
  from the back left (35 to 48). Keeping the lower skin where BR005 had it, wherever the upper skin allows, brought
  that back down (numbers below).
- **Rebuilt in place.** All 270 leaves were placed, tested and repaired with BR005's meshes, exactly as in BR005, and
  then rebuilt from the base, direction, tilt, scale and roll each was kept with. As a control, each leaf is also
  rebuilt with BR005's sampling and compared with the kept mesh: 0 of 270 differ, so the placement is BR005's.
- **Ground.** BR005 clamped every vertex to 4 mm above the ground, which pressed both skins of a blade that ran into
  the ground onto one plane, where they crossed. A rebuilt leaf that reaches below 4 mm is now turned up about its own
  base, 1 degree at a time, until it clears: 5 leaves, by 2, 8, 9 and 26 degrees (outer) and 30 degrees (one inner
  leaf, at the limit).
- **Fruit and stalk clearance tested again.** Each rebuilt leaf goes through BR004's fruit and stalk test again;
  where the BR005 leaf passed and the rebuilt one does not, the leaf is rebuilt with a shallower cup (0.75, 0.5, 0.25
  or 0 of its cup), the first that clears. One core cover leaf needed it (cup x 0.75, clear of a stalk). No rebuilt
  leaf fails the test.
- **Triangles.** Full and lite leaves keep their counts (196 and 120). The mid leaf goes from 132 to 144 triangles,
  +1,164 over 97 leaves. The upper skin has fewer samples across than before (full 7 to 5, mid 5 to 4, lite 4 to 3);
  that is what keeps the total under the ceiling.
- **Bake.** The occlusion bake and the paint run on the corrected geometry with BR005's settings.

## Files

| File | What it is |
|---|---|
| `berry_bush_br006.glb` | The asset. sha256 `04e210b34c2a51ba7512a7bebb244f99973f00b955e07c10675c24650925a788`, 7,543,828 bytes, albedo and normal (2048 px) embedded. |
| `berry_bush_br006.blend` | Editable source as the builder saved it. |
| `br006_manifest.json` | Packet manifest: the three named parts under the root (fails on a missing, duplicate or extra part, wrong materials or a transform), the leaf shell result (fails on any crossing, negative or open shell), support and berry-crossing counts, the lowest right berry's backing, hashes of every packet file and script, reproducibility, pivot and axes, provenance, licence, checks. |
| `manifest_br006.json`, `verify_br006.json` | Verifier input and its PASS report (counts and bounds from the re-imported GLB). |
| `shells_br006.json` | Leaf shell check for BR004, BR005 and BR006 from the re-imported GLBs (`check_leaf_shells.py`, Codex's method). |
| `check_br006.json` | Fruit and support check for BR005 and BR006 from the re-imported GLBs. |
| `leaf_contacts_br006.json` | Leaf piercing for BR004, BR005 and BR006 by Codex's welded method, with the pairs seen from each review view. |
| `views_br006.json` | Ray cast of BR005 and BR006 from the four review views at 600 px per metre (`measure_bush_views.py`). |
| `overlaps_br006.json` | Part overlap check (triangle pairs and 0.1 m cells). |
| `berry_bush_br006_build_info.json`, `berry_bush_br006_material_manifest.json` | Build output (parts, composition log with the BR006 rebuild log under `br006`, coverage, UV overlap) and the materials, images, PBR and paint recipe. |
| `br006_compare.png` | The comparison sheet: the painted bushes, BR005 and BR006 at play scale in the warm native proxy, front and side, the BR006 warm detail views and the measures. |
| `br006_close.png` | BR005 and BR006 at 2400 px per metre: crown, right shoulder and lowest right berry, front and 31 degrees right, colour and clay. |
| `br006_play_scale.png` | BR005 and BR006 at 112.5 px per metre, front and side: warm, neutral, both native proxies, clay and part mask, 3x nearest, with the painting crop. |
| `br006_detail.png` | BR005 and BR006 at 600 px per metre, front and side: neutral, warm, clay, part mask. |
| `br006_low_stalks.png` | The low view (12 degrees down) at 600 and 112.5 px per metre in clay, warm and part mask. |
| `br006_br005_matched.png` | BR005 and BR006 packet views at 900 px per metre, colour and clay, front and alternate. |
| `br006_measures.json` | Every image measure below, with its definition, the ray-cast figures and the shell totals. |
| `renders/` | All 92 frames and `br006_frame_layout.json` (pixel of the pivot in each frame, the two GLB hashes). The five essential frames are `br006_packet_{clay,color}_{front,alt}.png` with `br006_compare.png`. |

Scripts in `../scripts/`: `build_berry_bush_br006.py <out_dir> [seed]` (seed 23), then
`../../ENV-004/scripts/export_glb.py` on one thread; `check_leaf_shells.py` (new); `check_br005.py`;
`check_leaf_contacts.py`; `measure_bush_views.py`; `render_bush_br006.py` (96 samples); `br006_sheet.py`;
`br006_material_manifest.py`; `br006_manifest.py`; with `../../ENV-004/scripts/verify_prop.py` and
`check_overlaps.py`. Two independent builds, each with `-t 1`, gave byte-identical GLBs and identical build info;
they ran side by side in about 23 minutes.

## Structure, bounds, triangles

| Node | Triangles | Material |
|---|---|---|
| `ENV007_BerryBush_BR006_Foliage` | 43,598 (BR005 42,434): the same 270 leaves and the hidden core; the 97 mid leaves at 144 triangles (BR005 132); 120 leaf pieces after welding (as BR005) | bush_leaf |
| `ENV007_BerryBush_BR006_Berries` | 5,280 (22 berries, as BR005) | bush_berry |
| `ENV007_BerryBush_BR006_Stems` | 4,997 (as BR005) | bush_stem |
| **Total** | **53,875** (BR005 52,711; ceiling 55,000) | |

- Root `ENV007_BerryBush_BR006` (identity); pivot at the footprint centre on the ground; Godot Y-up; front = Godot +Z;
  identity part transforms; metres.
- Bounds (Godot width x height x depth): 0.789 x 0.641 x 0.647 m, as BR005, inside the guide 0.80 x 0.65 x 0.70.
  Blender min -0.395, -0.306, 0; max 0.395, 0.341, 0.641. REVIEW bounds only: no collider, reach, placement, yield,
  regrowth or save-ID change.
- No colliders, cameras, lights, rig, actions or scripts in the GLB. No rig exists, so `verify_candidate.py` does not
  apply.

## Checks

- `verify_prop.py`: PASS against `manifest_br006.json`. `br006_manifest.py`: PASS (112 files, 12 scripts).
- UV: one atlas over the three parts, 0 overlapping texels. Paint coverage 14.1 % of the atlas (BR005 13.5 %).

**Leaf shells** (`check_leaf_shells.py` on the re-imported GLBs: Foliage welded at exact positions, split into shells
by shared edges, so leaves that share only a root vertex stay separate; per shell, triangle pairs sharing no vertex
tested for intersection, closed and consistently wound, signed volume)

| | BR004 | BR005 | BR006 |
|---|---|---|---|
| Shells (leaves and 3 cores) | 223 | 273 | 273 |
| Shells crossing themselves | 69 | 162 | 0 |
| Crossing triangle pairs | 1,905 | 4,739 | 0 |
| Negative volume | 34 | 74 | 0 |
| Open or inconsistently wound | 0 | 0 | 0 |
| Leaf volume, smallest / median (cm3) | -64.3 / 44.0 | -64.3 / 7.0 | 5.6 / 37.9 |

By leaf type in BR006: 0 of 104 full, 0 of 97 mid, 0 of 69 lite and 0 of 3 cores cross themselves. The shell and
type counts for BR005 match Codex's (162 crossing, 74 negative; 93 of 97, 67 of 69, 2 of 104); Codex counted 5,289
crossing pairs where this check counts 4,739, so the pair count is method-dependent and the shell count is the
figure to compare.

**Fruit and stalks** (`check_br005.py`, from the re-imported GLBs)

| | BR005 | BR006 |
|---|---|---|
| Berries hanging from one stalk | 22 of 22 | 22 of 22 |
| Berries crossed by more than one stem piece | 0 | 0 |
| Smallest gap, berry to a stem it does not hang from | 9.0 mm | 9.0 mm |
| Berry triangles crossing leaves / the hidden core | 0 / 0 | 0 / 0 |
| Smallest gap, berry to leaf | 5.2 mm | 5.2 mm |
| Pedicels crossing leaves | 0 of 22 | 0 of 22 |
| Rachises crossing leaves | 8 of 8 (400 pairs), 4 seen | 8 of 8 (398 pairs), 2 seen |
| Leaflet attachments on rachises | 79 triangle pairs | 85 triangle pairs |

The 484 berry/stem triangle pairs are the 22 pedicel insertions, as before. Stem/foliage pairs are 5,958 (BR005
5,511), spread over the bush in 0.1 m cells with no cell above +41: twigs and rachises run into their sprays and the
core by design, and the rebuilt lower skins meet them at slightly different places.

**Leaf piercing** (`check_leaf_contacts.py`, Codex's method: foliage welded by position, cores excluded)

| | BR004 | BR005 | BR006 first build (not delivered) | BR006 |
|---|---|---|---|---|
| Crossing pairs | 194 | 208 | 260 | 225 |
| Leaf pieces with a contact | 87 | 111 | 111 | 111 |
| Pairs seen from any review view | 73 | 79 | 91 | 79 |
| Seen front / side / alternate / low | 32 / 51 / 25 / 37 | 28 / 33 / 35 / 37 | 27 / 31 / 48 / 37 | 30 / 32 / 38 / 33 |

The builder's own census by pass finds the same contacting leaf pairs as BR005 in every pass (the rebuild moves no
leaf); what changes is where the new skins meet.

## Measures

**What the review cameras see** (`measure_bush_views.py`: orthographic ray cast of the re-imported GLBs at 600 px per
metre, no light)

| BR005 / BR006 | Front | Side | Low | Alternate |
|---|---|---|---|---|
| Lowest right berry: share of its pixels within 3 px of a leaf | 12.8 % / 12.8 % | 11.7 % / 11.7 % | 24.6 % / 22.8 % | not visible |
| Lowest right berry: visible pixels | 808 / 808 | 839 / 839 | 839 / 839 | |
| Hidden core pixels | 1,258 / 1,251 | 1,402 / 1,395 | 970 / 1,006 | 2,006 / 2,003 |
| Stem pixels | 2,244 / 2,256 | 1,284 / 1,292 | 1,717 / 1,731 | 844 / 840 |
| Outline width (px) | 474 / 474 | 491 / 491 | 474 / 474 | 479 / 479 |

Front outline width by tenth of the height is identical (190, 360 or 361, 439, 436, 446, 431, 403, 303, 255, 105 px).
Silhouette intersection over union of BR005 and BR006 in the Cycles masks: 0.999 front, side and low at play scale;
1.0, 0.999 and 0.999 at 600 px per metre.

Cycles frames of the two GLBs under the same rig (`render_bush_br006.py`), not Godot frames, with the native proxy as
before. Play scale is 112.5 px per metre.

**Leaves** (leaf pixels from the part mask; luma 10th / 50th / 90th percentile, share under 60; painting left
55 / 112 / 171, 13 %, right 57 / 98 / 159, 12 %)

| | Front | Side | Low |
|---|---|---|---|
| BR005 warm, play scale | 57 / 114 / 190, 12 % | 53 / 97 / 149, 16 % | 60 / 112 / 178, 10 % |
| BR006 warm, play scale | 64 / 129 / 203, 8 % | 59 / 112 / 165, 11 % | 67 / 124 / 191, 7 % |
| BR005 native warm, play scale | 70 / 115 / 189, 3.5 % | 64 / 100 / 148, 5.8 % | 69 / 113 / 174, 3.2 % |
| BR006 native warm, play scale | 82 / 127 / 203, 0.6 % | 79 / 113 / 165, 0.4 % | 82 / 123 / 190, 0.7 % |
| BR005 clay, play scale | 107 / 151 / 222, 0.2 % | 100 / 144 / 185, 0.5 % | 106 / 149 / 209, 0.2 % |
| BR006 clay, play scale | 107 / 151 / 223, 0.3 % | 99 / 144 / 185, 0.6 % | 106 / 148 / 210, 0.3 % |
| BR005 warm, 600 px per metre | 46 / 106 / 194, 21 % | 43 / 92 / 151, 24 % | 49 / 106 / 180, 19 % |
| BR006 warm, 600 px per metre | 53 / 124 / 203, 15 % | 51 / 110 / 169, 17 % | 55 / 120 / 192, 13 % |
| BR005 / BR006 clay, 600 px per metre, share under 40 | 0.2 % / 0.2 % | 0.4 % / 0.4 % | 0.1 % / 0.1 % |

In clay (no paint) the two bushes are within about one luma point at every percentile, so the leaf shapes and the
light they get did not change. In colour BR006's leaves are lighter: warm play-scale median front 114 to 129 and side 97 to
112. The paint recipe is the same; the difference is the occlusion bake. In BR005 the bake ran on inside-out shells,
which darkened the middle of most mid and lite leaves (in `br006_close.png` and `br006_br005_matched.png` BR005's
leaves show a dark green centre inside a light rim; BR006's do not). So part of BR005's darker leaf reading, which was
close to the painting (112 and 98), came from that defect. BR006 is back near BR004's leaf level (warm play-scale
median front 128, side 114).

**Blue** (pixels with b > max(r, g) + 10; median / 99th percentile of Rec. 709 luma; painting 81.6 / 188.7 left,
86.0 / 210.2 right)

| BR005 / BR006 | Front | Side | Low |
|---|---|---|---|
| Native warm, play scale | 78.3 / 163.7, 79.4 / 164.2 | 72.0 / 168.5, 72.3 / 168.9 | 70.4 / 161.2, 71.1 / 162.2 |
| Warm, 600 px per metre | 80.3 / 158.0, 80.6 / 158.0 | 74.8 / 155.5, 75.0 / 155.9 | 75.3 / 153.5, 75.5 / 153.5 |

**Fruit placement** (part masks at 600 px per metre): berry pixels 31,294 / 31,294 front, 31,650 / 31,650 side,
29,498 / 29,503 low; berry height in the silhouette 0.508, 0.536 and 0.537 in both; 17, 14 and 17 separate berry
patches in both. The berries did not move.

## Previews

Preview builds (geometry only, same seed), read with the shell check and Codex's piercing metric:

| | p1 | p2 | p3 | p4 (delivered) | p5 |
|---|---|---|---|---|---|
| Change | matched skins, lower skin a full thickness under the upper | ground: lift the lower skin | ground: tilt the leaf; shallower cup only for new contacts | lower skin kept at BR005's except under a dip, 0.3 of the thickness | as p4, 0.15 |
| Shells crossing (pairs) | 2 (21) | 2 (18) | 0 | 0 | 0 |
| Negative volume | 0 | 0 | 0 | 0 | 0 |
| Leaves inside a fruit or stalk clearance they did not touch in BR005 | 3 | | 2 | 0 | 0 |
| Piercing pairs, seen | | | 260, 91 (first full build) | 225, 79 | 218, 80 |

p1 and p2 left two leaves crossing where BR005 had clamped blades running into the ground onto one plane; p3 turns
those leaves up about their base instead. p3 was built in full (sha256 `12e8525a...537f`) and checked before
delivery; its piercing rise led to p4. p5's thinner shells gave 7 fewer pairs but one more seen pair, so p4's 0.3 is
kept.

## Provenance and licence

Built procedurally by Fable (Claude production session) with Blender 3.5.1 and numpy from BR005's builder, seed 23.
No third-party mesh, texture, scan, generator output or purchased asset; no paid service and no upload. The approved
reference is read from Codex's branch at run time for the sheet crop and the painting measures only; no pixel of it is
in the asset. Original work for this project under the repository's terms.

## Issues (Fable's own read; Codex reviews natively)

1. **Leaves lighter than BR005 and the painting.** With the dark cups gone, the warm leaf median at play scale is 129
   front and 112 side (BR005 114 and 97; painting 112 and 98) and the share under 60 is 8 % and 11 % (painting 13 %
   and 12 %). Codex asked for no shading compensation, so none is in the source. Codex's local leaf shade from BR004
   now has the defect-free leaves to work on; in Godot BR005 gave 120 / 101 authored and 97 / 82 with that shade.
2. **Upper skins are sampled more coarsely across the blade** (full 7 to 5 samples, mid 5 to 4, lite 4 to 3), to keep
   the total under 55,000. At 2400 px per metre the facets show on the larger leaves now that the dark centres are
   gone (right of the crown front close view); at 600 px per metre and play scale I see no difference. The light V
   line near the base of the top left crown leaf in the same view is also in BR005's frame.
3. **More welded contacts.** 225 pairs (BR005 208), with the same 79 seen from a review view; seen from the
   alternate view 35 to 38, from the low view 37 to 33.
4. **One small dark triangle** on a right shoulder leaf in the 2400 px per metre front and side close views (top
   right of those tiles). It is not in BR005's frame at the same place, where the leaf centre is dark all over. Not
   traced; it may be a neighbour's tip showing through a gap or a bake texel.
5. **Five leaves turned up off the ground** by 2 to 30 degrees, one inner leaf at the 30 degree limit; one core cover
   leaf with its cup at 0.75. They are small changes of pose, not placement, and are listed in the build info.
6. **Stem/foliage overlap pairs up** from 5,511 to 5,958; twigs and rachises run into their sprays by design, and
   rachis crossings fell (400 to 398 pairs, seen 4 to 2).
7. Everything BR005 listed and Codex did not ask to change stands: core from the back (2,003 px), few leaflets on the
   bare stalks, 0.789 x 0.641 m, the busier crown close up.

## Proposed next action

Codex reviews BR006 natively against BR005 in the follow camera, front and 31 degrees right, with and without its
local leaf shade, and re-runs its shell check on the GLB. Fable starts nothing else on the bush until Codex's review.
