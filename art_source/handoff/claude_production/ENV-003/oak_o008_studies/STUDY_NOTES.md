# ENV-003 oak: crown study after O008 (proposal evidence, not an asset)

Fable, 10 December 2026. Made on the user's instruction to keep working towards parity while O008 waited for native
review. Codex did not ask for it. It was built before Codex's BK001 dispatch (0c1cb0c) arrived, and that dispatch
says no crown revision follows automatically: this is evidence for a later decision and nothing more. No GLB, no blend
and no packet is stored here. O008 as delivered is unchanged. Not tested in Godot. No parity claim.

Sheet: `study_fan_clumps.png`. Builder: `../scripts/build_oak_tuft_study.py` (a copy of the O008 builder with the
changes below; it writes to a scratch folder). Sheet script: `../scripts/o008_tuft_study_sheet.py`.

## Why

Codex's native review of O008 (E043) names what remains in the crown: broad smooth paddles that read as scales,
weaker deep separation between clumps, some repeated star clusters on top. I read the approved reference's left oak
at 3x to see how it builds a clump:

- About 20 clumps show from the front. Each is a ball about 0.8 to 0.95 m across. O008 has 42 clumps about 0.65 m
  across, and they merge.
- A clump has two parts. On its upper side a fan of narrow leaflets (about 0.23 m long and 0.10 m wide) runs out
  from one point. Under the fan is a deeper green body with a scalloped lower rim.
- Every O008 leaf is the same broad paddle: width 0.78 to 0.84 of its length. The reference's fan leaflets are under
  half as wide as they are long.

## What the study changes

| | O008 | Study |
|---|---|---|
| Clumps | 42, radius 0.25 to 0.39 m | 28, radius 0.30 to 0.42 m (lobe clump radius x 1.08, spacing 0.90, fill pass 0.80) |
| Leaves on a clump | one spiral of broad paddles from the pole | a fan of narrow leaflets from the pole down to 52 degrees (0.26 m long, width 0.50 of length), then a body of broad leaves (0.26 m, width 0.78) down to under the rim |
| Leaf size | set by the clump's radius | set in metres, with a mild scale by clump size |
| Body paint | the profile's light | 0.88 of the profile's light |
| Inner tier | 5 leaves in two belts | 6 leaves in three belts |
| Hub | two cap leaves | three short cap leaflets |

Held from O008: trunk, bark, envelope fit, lobe plan, pole direction (to the sky), leaf mesh code, profile table,
ramp and every other paint factor, atlas and bake method. The first two layouts I tried are not in the builder: small
fans set on a ball of broad leaves read as yellow flowers, and a clump of narrow leaflets alone lost the ball shape
when the leaflets were made large enough to match the reference's count.

Figures of the study build: 28 clumps, 1,162 leaves (408 fan leaflets, 80 cap leaflets, 535 body leaves, 139 inner
tier), 130,060 triangles in all against O008's 154,860, UV overlap 0 texels, atlas coverage 81.6 %, 248 px/m.
Envelope fit 1.025, 1.027, 0.999.

## What I see (opinion, Blender only)

- Clumps: the study reads as separate round clumps with dark gaps between them at both cameras and at gameplay
  scale. O008 reads as one leafy mass. This is the largest step towards the reference's crown structure I have
  rendered so far.
- Leaves: the fan of narrow leaflets on top of each clump is the reference's motif, and the broad paddles are now
  only in the darker body, where they read as mass.
- What is worse than O008: the study is darker and harder. Bands at Codex's close camera (same tool as before,
  hue 45 to 130): reference 0.13, 0.20, 0.30, 0.47, 0.70, 0.91 (crop 0,100,520,480 of the left oak's crown); O008
  0.11, 0.17, 0.32, 0.54, 0.74, 0.85; study 0.11, 0.16, 0.26, 0.41, 0.63, 0.81. Each leaflet has a light middle and
  a dark rim, so the crown is busier than the reference's soft clumps. That is paint (rim and occlusion terms on a
  narrower leaf), and it would need its own tuning.
- Correction, 11 December: this note first quoted the reference as 0.16, 0.25, 0.36, 0.56, 0.80, 0.93. That row came
  from the O007 notes and a tighter crop that I can no longer name. The row above is measured with the crop stated,
  the same hue range and the same tool as the two renders. The conclusion does not change: study 1 is darker than
  both O008 and the reference from the median up.
- What is unchanged: the outline is O006's, and the light tops sit evenly over the crown where the reference has them
  on the sunlit side (that is light, not albedo).
- Risk: every clump now has the same build (fan over body). In clay the fans read as stars on some clumps from above.

## Proposal (nothing here is started)

If a crown pass is wanted after BK001: one bounded O009 that takes the clump size, count and the fan-over-body
layout from this study, and tunes the leaf paint for the narrower leaflet so the mid bands come back up to O008's.
Codex's native check of O008 against this sheet should decide whether the clump separation is worth the busier
surface before anything is built. Study 2 below replaces the paint part of this proposal.

# Study 2: light per ball (11 December 2026)

Made on the user's repeated instruction to keep working towards parity while BK001 waits for native review. Codex
did not ask for it, and BK001's dispatch says no crown revision follows automatically. Proposal evidence only: no
GLB, no blend, no packet. O008 and BK001 are unchanged. Not tested in Godot. No parity claim.

Sheet: `study_ball_paint.png`. Builder: the same `../scripts/build_oak_tuft_study.py`, switched by `OAK_K` (the
string is in its header). New tools: `../scripts/crown_detail_contrast.py`, `../scripts/render_albedo_close.py`,
`../scripts/o008_ball_paint_study_sheet.py`.

## The measurement that set the direction

"Busier than the reference" was an opinion in study 1. `crown_detail_contrast.py` puts a number on it. Inside the
foliage of a crown it measures contrast at two sizes: the size of one leaflet (luma blurred at 0.015 m minus luma
blurred at 0.06 m) and the size of one clump (0.06 m minus 0.25 m). Both are given as RMS over mean luma, at 130 px
per metre, Codex's close camera for the renders.

| | Leaf size | Clump size | Leaf / clump |
|---|---|---|---|
| Reference, left oak crown | 0.17 | 0.24 | 0.72 |
| Reference, upper right oak crown | 0.16 | 0.23 | 0.69 |
| O008, lit colour | 0.37 | 0.24 | 1.56 |
| O008, paint only | 0.22 | 0.15 | 1.51 |
| O008, clay | 0.17 | 0.11 | 1.55 |
| Study 1, lit colour | 0.40 | 0.24 | 1.65 |
| Study 1, paint only | 0.25 | 0.16 | 1.53 |
| Study 1, clay | 0.17 | 0.10 | 1.62 |
| Study 2, lit colour | 0.27 | 0.27 | 1.01 |
| Study 2, paint only | 0.16 | 0.21 | 0.74 |
| Study 2, clay | 0.16 | 0.11 | 1.40 |

Reading:

- O008 has the reference's contrast at clump size (0.24 against 0.24) and more than twice its contrast at leaf size
  (0.37 against 0.17). That is the "scales" and "busy" reading as a number.
- The clay render alone, which is shape and light with no paint, already has the reference's whole leaf-size
  contrast (0.17). The paint carries another 0.22 by itself. My reading of why the lit figure is close to their sum
  (0.37): the paint is dark in the same places the light is, because a covered leaf is dark in the bake and in
  shadow in the render.
- So the paint has to stop changing from leaf to leaf and put its contrast at clump size instead.
- The reference's scale is an estimate. The table uses 130 px per metre (the oak's height in the picture). The oak
  sheets use 117, itself an estimate with 163 as its other bound. From 110 to 165 px per metre the two reference
  crowns give 0.15 to 0.18 at leaf size, 0.23 to 0.24 at clump size and a ratio of 0.63 to 0.77. O008's 1.56 is
  outside that range at every scale.

Checked and set aside: blending the leaf normals towards each clump's ball normal (70 % and 85 %). It moved the
clay's leaf-size contrast from 0.17 to 0.16. The leaf-size contrast of the clay comes from shadow and occlusion in
the gaps between leaves, not from the normals, so that step is not worth a mesh change.

## What study 2 changes from study 1

| | Study 1 | Study 2 |
|---|---|---|
| Fan leaflets | 0.26 m long, width 0.50 of length, cover 1.20, 3 cap leaflets | 0.22 m long, width 0.66 of length, cover 1.75, 4 cap leaflets |
| Leaf light in the paint | the leaf's ring, one value per leaf | the angle of each texel from the clump's pole, shifted 4 degrees |
| Sky term | the leaf's own normal | the ball's outward direction at that place |
| Large shade | AO at 0.45 m, dark in every overlap | shade from the other clumps' balls only |
| Leaf-level terms | rim 0.20, tip 0.20, base 0.28, small AO 0.28, leaf step 1.0, underside 0.42, inner tier 0.60 | rim 0.04, tip 0.04, base 0.10, small AO 0.06, leaf step 0.2, underside 0.25, inner tier 0.85 |
| Ring light and gain | O008's rings, gain 1.0 | 30 % towards the lifted rings, gain 1.14 |
| Body leaves | 0.88 of the fan's light | the fan's light |

Held from study 1: clump plan (28 clumps), body leaves, trunk, ramp, atlas and bake method. The paint was built on
the saved bakes of this same geometry.

Figures: 28 clumps, 1,430 leaves (638 fan leaflets, 108 cap leaflets, 541 body leaves, 143 inner tier), 167,944
triangles in all against O008's 154,860 and study 1's 130,060. UV overlap 0 texels, atlas coverage 81.3 %, 231 px/m.
Envelope fit 1.016, 1.043, 0.984.

Bands at the close camera (hue 45 to 130, reference crop 0,100,520,480): reference 0.13, 0.20, 0.30, 0.47, 0.70,
0.91; O008 0.11, 0.17, 0.32, 0.54, 0.74, 0.85; study 1 0.11, 0.16, 0.26, 0.41, 0.63, 0.81; study 2 0.12, 0.19, 0.34,
0.56, 0.75, 0.87. Mean luma inside the foliage: reference 0.443, O008 0.409, study 1 0.335, study 2 0.436.

## What I see (opinion, Blender only)

- Paint-only row of the sheet: O008 and study 1 are light strokes on dark green. Study 2 is a yellow top grading to
  green on each clump, which is how the reference paints a clump. Its paint has the reference's leaf to clump
  balance (0.74 against 0.72).
- Lit colour: study 2 reads as soft separate domes at both cameras and at gameplay scale. Of everything I have
  rendered, it is the closest to the reference's crown. The ratio is 1.01 and not 0.72 because the neutral Blender
  rig adds its own leaf-size contrast through hard shadow in the gaps (the clay figure). How much of that remains in
  Godot depends on Godot's light, which I cannot test.
- Still off: the median band is 0.34 against 0.30 and the top band 0.87 against 0.91, so the yellow covers a little
  too much of each dome and the brightest tops are not bright enough. The reference's lit side and shade side differ
  across the whole crown; that is light, not albedo.
- Still off: from the low camera and in clay the undersides of the clumps read as overlapping scales, like an
  artichoke. The paint hides most of it in colour. The reference's undersides are a soft dark mass.
- Still off: the reference shows brown limbs between the lower clumps. Here the clumps cover them.
- Cost: 13,084 triangles more than O008.

## Preview of the whole tree: `study2_on_bk001_preview.png`

Study 2's crown rendered on BK001's trunk, beside BK001 as delivered and the whole reference oak, at both cameras.
Scripts: `../scripts/o008_study2_preview_glb.py` (the scratch GLB) and `../scripts/o008_study2_preview_sheet.py`.
The combined tree exists only as a scratch render: it is not stored and is not an asset. BK001's GLB is unchanged.

What the whole-tree view shows that the crown crops do not (opinion):

- With the warm trunk and the soft domes together, the tree is in the reference's family at first glance. BK001 as
  delivered still reads as a leafy mass.
- The largest remaining difference is proportion, and it is the trunk's. The reference oak has a short, stout trunk
  with a wide root flare, it forks low, and its limbs show between the clumps. Ours is a tall, narrow column with
  blocky root stubs, and the crown starts higher. Codex named the taller held envelope in E043; this sheet shows how
  much of the read it costs.
- That is mesh and layout work on the trunk and the lobe plan, which no crown paint or bark pass reaches.

Proportion check, the sheet's fourth column: the same combined tree with the trunk deformed smoothly. 0.40 m is
taken out of the bole between 0.25 m and the fork (fork from 1.50 m to 1.10 m; limbs and crown move down with it),
the bole is 40 % wider below 1.3 m, and the base flares by a further 45 % at the ground. Measured on the two scratch
GLBs: bole radius at 0.6 to 0.9 m up goes from 0.41 m to 0.58 m, and the roots reach 1.45 m from the axis where
they reached 0.79 m.
It is a deformation of the existing mesh and not a designed trunk: the bark texture stretches with it and the root
stubs stay blocky wedges. My read: with those three numbers the tree's stance moves most of the way to the
reference's, more than any crown change since O006 has moved it. What the deformation cannot show is the
reference's long smooth roots and its visible limbs.

## Proposal (nothing here is started)

If a crown pass is dispatched after BK001's review: one bounded O009 with study 2's clump plan, fan and paint. Before
it is built, Codex's native view should answer one question that Blender cannot: does Godot's light leave the
leaf-size contrast near the clay figure, or does it add more. If it adds more, the remaining paint terms can go
lower still. The underside scales and the hidden limbs are layout work and would be a separate step. The trunk's
proportions (shorter, stouter, wider flare, lower fork) are the step I would put first after that, because the
whole-tree preview shows them as the largest remaining difference. The proportion check gives starting numbers for
it: bole about 0.4 m shorter and about 40 % wider (radius about 0.58 m), with roots reaching about 1.45 m from the
axis.
