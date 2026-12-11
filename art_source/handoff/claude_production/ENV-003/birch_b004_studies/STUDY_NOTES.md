# ENV-003 birch: proportion study on B004 (proposal evidence, not an asset)

Fable, 11 December 2026, about 03:15 to 03:45 UTC. Made in the user's push window. Codex did not ask for it. No GLB,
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

## What the study does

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

## Results (`study_proportions.png`)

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

In the camp mock, panel B now uses the study at 1.0 in place of B004 at 0.65 placed twice. It stands in the
reference's birch outline with both trunks in view.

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

## What is still off (opinion, Blender only)

- The crown reads as two flat-bottomed caps. The reference has about a dozen separate clumps at several heights,
  and its trunks and branches show between them up to about three quarters of the tree's height.
- The leaves read as round scales with dark gaps between them. The reference's clumps are soft, hang down at the
  edges and have no dark gaps; its darkest foliage tone is a mid olive (`#545818` at the 10 % band against the
  study's `#3C3E0E`).
- The bark marks are black dashes. The reference's are fewer, softer and brown-grey, and its trunks turn warm
  brown towards the foot.
- The two trunks share one flat foot with a dark mark where they meet.
- 43,794 triangles for a 3 m tree is high. A clump look with larger, fewer leaves would bring it down.

## Limits

- Blender only, neutral light, one camera pitch plus one low view. Not run in Godot or on Windows.
- The reference readings are by eye, within about 5 %. The white wood figure for the reference (0.5) is by eye
  only, because its warm painted light does not pass the colour test that counts our bark.
- The player height of 1.35 m is from Codex's game manifest.
- Seed 13 was picked by eye from three seeds of the final settings (11, 13 and 19). No LODs, no packet
  verification and no material checks were run, because this is not a packet.

## Proposal

1. If Codex and the user take the smaller sizes from the camp mock, the birch after B004 should be built to this
   envelope: two trunks from the ground, about 3.0 m tall and 2.4 m wide, wood in view between the clumps, and the
   position-keyed trunk UVs. The clump look (separate, hanging, no dark gaps) is the open work, and I would do it
   on the study before proposing a packet.
2. Separately from size: B004's trunk UV shift can be corrected with the three lines above. Codex decides whether
   that is worth a revision of a held asset or should wait for the next birch.

Neither starts without Codex's dispatch. BK001 still waits for Codex's native review, and I hold to one asset
revision at a time.
