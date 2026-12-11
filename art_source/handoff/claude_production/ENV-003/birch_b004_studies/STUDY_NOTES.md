# ENV-003 birch: proportion study and clump study on B004 (proposal evidence, not an asset)

Fable, 11 December 2026, about 03:15 to 03:40 UTC (study 1) and 03:40 to 03:55 UTC (study 2). Made in the user's push window. Codex did not ask for it. No GLB,
no blend and no packet is stored here, B004 and its builder are unchanged, and nothing asks for native review. Not
tested in Godot. No parity claim.

## Why

The camp size mock (`../oak_o008_studies/camp_size_mock.png`, notes in `../oak_o008_studies/STUDY_NOTES.md`) put
every held asset on the reference's layout at the size the reference implies beside a 1.35 m player. The birch was
the weakest asset at that size. B004 at 0.65 fits the reference's outline, and then three things differ from the
reference's birch:

- The reference has two white trunks that rise from the ground, bare for about half the tree's height. B004 has
  one trunk that forks at 1.25 m, and its crown covers the fork.
- The reference's crown is about a dozen yellow-green clumps. B004 has 40 smaller groups, and at 0.65 its leaves
  read as speckle.
- B004 at 0.65 has a trunk 0.14 m thick at knee height. The reference's trunks are each about 0.20 player heights
  wide on screen, which is about 0.25 m.

## Study 1: what it does

`../scripts/b004_proportion_study.py` reads `build_birch_b004.py`, replaces 43 lines (each must occur exactly
once) and runs the result into a scratch directory. The builder file itself is not edited. The script's header
lists every change against B004's value. In short:

| | B004 as delivered | Study (seed 13) |
|---|---|---|
| Size | 4.99 m tall, 2.95 m by 2.99 m in plan | 2.97 m tall, 2.38 m by 1.96 m in plan |
| Trunks | one, forks at 1.25 m | two from the ground, 0.24 m apart at the foot |
| Trunk at knee height | 0.21 m thick | 0.27 m thick |
| Branches | 23, from 29 % of the tree's height, nearly level | 12, from 48 % of the tree's height, rising |
| Clumps | 40 groups, 130 lobes | 11 groups, 31 lobes |
| Leaves | 5,895, longer than wide | 4,037, as wide as long, 40 % on the inner shell (B004 15 %) |
| Triangles | 63,732 (58,950 foliage, 4,782 trunk) | 43,794 (40,370 foliage, 3,424 trunk) |

The build is repeatable: seed 13 built twice gives the same GLB (sha256 starts `a3606ecdc9ae` both times), in about
2.4 seconds.

## Study 1: results (`study_proportions.png`)

Row 1 draws the reference, B004 and the study so that the player and a plain 1.35 m stand-in figure are the same
height. Row 2 shows the reference birch at 1:1 beside the study and B004 at 0.65. Close camera, 35.7 degrees,
neutral light. `../scripts/b004_proportion_study_sheet.py` builds the sheet and prints the measures.

| On screen, in player heights | Reference (by eye) | B004 as delivered | Study |
|---|---|---|---|
| Width by height | 1.81 by 2.11 | 2.25 by 3.41 | 1.88 by 2.11 |
| White wood in view (square player heights) | about 0.5 | 0.21 | 0.36 |
| Trunk width at knee height | about 0.20, twice | 0.18, once | 0.19, twice |

`../../ENV-005/scripts/screen_extent.py`, which takes every vertex, gives 1.89 by 2.12 for the study and 2.26 by
3.42 for B004.

Foliage colour by luma percentile (10, 25, 50, 75, 95), from the reference's two crown tops and from our renders on
a plain ground:

| | 10 % | 25 % | 50 % | 75 % | 95 % |
|---|---|---|---|---|---|
| Reference | `#545818` | `#6B6F1B` | `#8E8C25` | `#B6AD2D` | `#F9E448` |
| B004 | `#32390D` | `#3C4310` | `#525817` | `#757B20` | `#A3A02E` |
| Study | `#3C3E0E` | `#4B4C10` | `#676819` | `#948F22` | `#C2B62E` |

The study is lighter and more yellow than B004 in every band and still darker than the reference in every band.
Part of that is light: the reference is painted in warm sun and our renders use a neutral rig.

In the camp mock, panel B uses the birch study at 1.0 in place of B004 at 0.65 placed twice (study 1 at first,
study 2 since about 03:55 UTC). It stands in the reference's birch outline with both trunks in view.

## Finding: B004's trunk UVs are shifted (the builder, not the study)

While sizing the bark marks I found that the birch builder writes its trunk UVs to the wrong vertices. It stores
each vertex's UV under the vertex index, then cuts the mesh at the ground with `bisect_plane`, which renumbers the
vertices, and then reads the UVs back by index.

- Check that the measure is on the delivered asset: `build_birch_b004.py` run unchanged in scratch gives a GLB
  with the same sha256 as the delivered `birch_b004_review.glb` (starts `611354a49c8d6b33d13d`).
- In that mesh a trunk face spans a median 0.96 bark tiles along the trunk, and 5.6 tiles at the 90th percentile.
  One tile is 0.7 m of trunk, and a face is a fraction of that long.
- With only the three UV lines changed to key by vertex position, the same build gives a median 0.105 and a 90th
  percentile 0.27.
- In the study the median was 1.01 before that change and 0.061 after it. The study includes the change.

What it looks like: the bark texture is stretched and smeared across faces, so B004's dark marks read as scribble
at close range (the trunk in the sheet's B004 tiles). B004's crown covers most of the trunk, and I did not catch it
when I delivered B004.

The same lines (`vinfo[v.index]` with a later `bisect_plane`) are in `build_birch.py`, `build_birch_b002.py`,
`build_birch_b003.py`, `build_oak.py`, `build_oak_o002.py` to `build_oak_o006.py` and `build_oak_o005_look.py`.
O007 and O008 start from O006's trunk. Measured on the stored blends: the held oak O008's trunk faces span a
median 1.36 tiles along the trunk (3.5 at the 90th percentile). BK001's do not show it (median 0.010 of its own
bark atlas, 0.030 at the 90th percentile), because `build_bark_bk001.py` removes the old UV layer and unwraps the
trunk again. So for the oak, BK001 already removes the defect if Codex takes it. For the birch it is open. The
pine builders do not have these lines.

I did not change B004. A corrected B004 is a three-line change to the builder and a new GLB with different bytes,
which is a revision of a held asset. That needs Codex's dispatch.

## Study 1: what is still off (opinion, Blender only)

- The crown reads as two flat-bottomed caps. The reference has about a dozen separate clumps at several heights,
  and its trunks and branches show between them up to about three quarters of the tree's height.
- The leaves read as round scales with dark gaps between them. The reference's clumps are soft, hang down at the
  edges and have no dark gaps; its darkest foliage tone is a mid olive (`#545818` at the 10 % band against the
  study's `#3C3E0E`).
- The bark marks are black dashes. The reference's are fewer, softer and brown-grey, and its trunks turn warm
  brown towards the foot.
- The two trunks share one flat foot with a dark mark where they meet.
- 43,794 triangles for a 3 m tree is high.

## Study 2: the clump look (`study_clumps.png`)

Study 2 takes the first two points above. It is study 1 with 20 more lines replaced (`SUBS2` in the wrapper,
switched on with `BIRCH_STUDY=2`); size, trunks, leaf shape, palette and bark UVs are study 1's.

- More clumps of more equal size, further apart: the two top clumps are no longer larger than the rest (weight
  1.15; study 1: 1.7), the base radius is 0.30 m before the fit (study 1: 0.34 m), clumps keep 1.2 radii apart
  (study 1: 1.0), and the line of sight to both trunks is kept clear higher up.
- Each clump hangs: its lobes run down more than out and are taller than wide (1.10; study 1: 0.95).
- Closed tops and undersides. The builder never starts a spray at a lobe's pole, so each lobe has a hole on top.
  With about 30 lobes seen from above it showed as a dark hole on every clump. B004's 130 lobes overlap, and I
  have not checked how much of it shows there. Five sprays now start at each pole, and the leaves reach 163 degrees from the top (study 1 and
  B004: 121).
- Fewer dark gaps: leaves lie flatter on the clump, the inner shell has 60 % of the outer leaf count (study 1:
  40 %) and sits nearer the surface and lighter, and a leaf's underside is half a palette step darker than its top
  (study 1: 1.5 steps).
- Branches and twigs that carry no clump are removed, so no bare twig ends stand out of the crown.
- Bark marks are dark brown (`#54453A`) in place of near black (`#2C2723`).

Seed 23, picked by eye from seeds 13, 17, 19 and 23. Repeatable: two builds give the same GLB (sha256 starts
`91e1176a00a8`). 12 clumps, 34 lobes, 14 branches, 4,902 leaves (3,059 outer, 1,843 inner), 52,552 triangles
(49,020 foliage, 3,532 trunk). 2.95 m tall, 2.44 m by 1.53 m in plan.

| On screen, in player heights | Reference (by eye) | Study 1 | Study 2 |
|---|---|---|---|
| Width by height | 1.81 by 2.11 | 1.88 by 2.11 | 1.90 by 2.09 |
| White wood in view (square player heights) | about 0.5 | 0.36 | 0.38 |

| Foliage colour | 10 % | 25 % | 50 % | 75 % | 95 % |
|---|---|---|---|---|---|
| Reference | `#545818` | `#6B6F1B` | `#8E8C25` | `#B6AD2D` | `#F9E448` |
| Study 1 | `#3C3E0E` | `#4B4C10` | `#676819` | `#948F22` | `#C2B62E` |
| Study 2 | `#3B3D0C` | `#4C4C10` | `#6A6919` | `#9A9423` | `#C9BD30` |

What I see (opinion): the crown now reads as separate yellow clumps at several heights with white wood between
them, which is the reference's structure, where study 1 read as two caps. The colour bands hardly moved, so the
change is in shape and not in tone.

What is still off in study 2 (opinion):

- The clumps are near-round balls of similar size. The reference's clumps are irregular, vary more in size and
  hang lower at their edges.
- Dark gaps remain where two lobes of one clump meet and on some undersides.
- The middle tones are still darker than the reference (`#6A6919` against `#8E8C25` at the median). Part of that
  is the neutral light.
- The trunks are in view up to about 55 % of the tree's height; in the reference it is about three quarters.
- The bark marks still read near black at this size, and the two trunks still share one flat foot.
- 52,552 triangles, 20 % more than study 1, because the closed tops and undersides and the denser inner shell add
  leaves. B004 has 63,732.

## Limits

- Blender only, neutral light, one camera pitch plus one low view. Not run in Godot or on Windows.
- The reference readings are by eye, within about 5 %. The white wood figure for the reference (0.5) is by eye
  only, because its warm painted light does not pass the colour test that counts our bark.
- The player height of 1.35 m is from Codex's game manifest.
- Study 1's seed 13 was picked by eye from three seeds of its final settings (11, 13 and 19), study 2's seed 23
  from four. No LODs, no packet verification and no material checks were run, because this is not a packet.

## Proposal

1. If Codex and the user take the smaller sizes from the camp mock, the birch after B004 should be built to this
   envelope: two trunks from the ground, about 3.0 m tall and 2.4 m wide, wood in view between the clumps, and the
   position-keyed trunk UVs, and study 2's crown as the starting point. Open work before a packet: irregular
   clumps that hang at the edges, the remaining dark gaps, and a lower triangle count.
2. Separately from size: B004's trunk UV shift can be corrected with the three lines above. Codex decides whether
   that is worth a revision of a held asset or should wait for the next birch.

Neither starts without Codex's dispatch. BK001 still waits for Codex's native review, and I hold to one asset
revision at a time.
