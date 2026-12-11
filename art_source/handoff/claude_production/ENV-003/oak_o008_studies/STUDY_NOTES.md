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

Correction, 11 December, after measuring (the trunk proportion study below): the held trunk's girth is within about
5 % of the reference's for its crown. What differs is height: the crown sits too high and is too tall. "Stout" and
"narrow column" above describe the read and not the girth.

Proportion check, the sheet's fourth column: the same combined tree with the trunk deformed smoothly. 0.40 m is
taken out of the bole between 0.25 m and the fork (fork from 1.50 m to 1.10 m; limbs and crown move down with it),
the bole is 40 % wider below 1.3 m, and the base flares by a further 45 % at the ground. Measured on the two scratch
GLBs: bole radius at 0.6 to 0.9 m up goes from 0.41 m to 0.58 m, and the roots reach 1.45 m from the axis where
they reached 0.79 m.
It is a deformation of the existing mesh and not a designed trunk: the bark texture stretches with it and the root
stubs stay blocky wedges. My read: with those three numbers the tree's stance moves most of the way to the
reference's, more than any crown change since O006 has moved it. What the deformation cannot show is the
reference's long smooth roots and its visible limbs.

Correction, 11 December: measured in the next section, this deformation makes the trunk 44 % thicker than the
reference's for its crown, and the flare 2.85 waists against 1.77. Its three numbers are not starting values for a
trunk step.

## Trunk proportion study: `study_trunk_proportions.png` (11 December 2026)

The preview above named the trunk's proportion as the largest remaining difference and gave three numbers from a
deformation judged by eye. This section measures the proportions, corrects those numbers and tries a rebuilt trunk.
It is proposal evidence: a sheet, this note and the scripts. No GLB or blend is stored, and O008 and BK001 are
unchanged.

### The measure: `../scripts/oak_proportions.py`

It reads one image and reports, in image pixels: the bole's waist (the narrowest row of the trunk in the middle of
the visible bole), the width of the root flare at its widest row near the ground, the height of the visible bole
(from that row up to where the limbs split or the crown covers the trunk), and the crown's width and height.
Ratios compare across images.

Three limits of the reference figures:

- The reference's left oak is cut off by the image's left border and stands on green ground, so its crown cannot be
  found by colour. Its crown top (row 15 of crop `0,120,520,700`) and right edge (column 492) are read by eye from
  an enlargement, and the crown's width is taken as twice the distance from the trunk's axis to that right edge
  (555 px). The table gives every length in waists, so only the right half of the crown enters.
- A bush stands in front of the left side of the reference's root flare. Its flare figure is a lower bound.
- A height in the image is a foreshortened height. Our close camera looks down 35.7 degrees. I do not know the
  reference's pitch; if its camera is steeper, part of the height difference below is camera and not tree.

Close camera, 1000 px over 6.5 m. Lengths in waists (the waist itself in pixels):

| | waist | flare | visible bole | crown width | crown height | whole height |
|---|---|---|---|---|---|---|
| Reference, left oak | 102 px | 1.77 | 1.44 | 5.44 | 3.32 | 4.76 |
| BK001 as delivered | 101 px | 2.22 | 2.19 | 5.74 | 4.24 | 6.43 |
| Study 2's crown on BK001's trunk | 101 px | 2.22 | 2.19 | 5.80 | 4.12 | 6.31 |
| Deformation check (section above) | 145 px | 2.85 | 1.26 | 4.05 | 2.87 | 4.12 |
| Trunk study (this section) | 112 px | 1.90 | 1.48 | 5.24 | 3.22 | 4.71 |

What the first four rows say:

- The held trunk's girth is close to the reference's. The crown is 5.74 waists wide against 5.44, so the trunk is
  about 5 % thin for its crown.
- The tree is tall for its trunk: 6.43 waists against 4.76. The visible bole is 2.19 waists against 1.44 and the
  crown is 4.24 waists high against 3.32.
- The deformation check reached the reference's whole height in waists by making the trunk 44 % thicker (145 px
  against 101 px). Its crown is then 4.05 waists wide against 5.44 and its flare 2.85 waists against 1.77. So the
  numbers I gave above (bole 40 % wider, roots to 1.45 m) were wrong for girth and flare. The measured correction
  is a crown that sits lower and is flatter, on a trunk of nearly the held girth.

### What the trunk study changes

Scripts, in the order they run: `../scripts/o008_trunk_study_blend.py` (scratch blend and edited skeleton),
`../scripts/build_bark_bk001.py` unchanged (bark on the new trunk), `../scripts/o008_trunk_study_preview_glb.py`
(crown and trunk combined), `../scripts/o008_trunk_study_sheet.py`.

- Crown: study 2's foliage and twigs are moved by z' = 1.8 + (z - 1.8) x 0.80 - 0.50 m. The lowest leaf comes down
  from 2.26 m to 1.67 m and the top from 4.44 m to 3.41 m; the width stays 4.05 m. This squashes every leaf by
  20 % in height and does not rebuild normals. It is a proportion check of the crown, as the deformation was for
  the trunk, and not a rebuilt crown.
- Trunk: rebuilt from an edited copy of `bk001_skeleton.json` with O006's method (skin modifier, one subdivision
  level, ridges, ground cut, the same envelope factors). The fork is at 1.05 m (1.40 m in O008). The bole's
  skeleton radius at the fork is 0.40 m (0.34 m in O008) and the bole is a column above 0.3 m. The measured waist
  is 112 px against BK001's 101 px. Each limb is compressed in height between its start and its moved end, so the
  limbs leave the fork at a flatter angle.
- Round sections: the skin modifier gives a rounded square around each limb, which is the blocky read of the held
  trunk. Here every vertex is moved to one radius around its limb's axis, away from the joints.
- Roots: the seven root shells are gone. The bole goes on below the ground, is subdivided below the fork, and its
  own surface is drawn out into seven toes, one where each root was. The longest toe reaches 0.32 m beyond the
  bole at the ground; the toes start 0.60 m up and steepen downward.
- Bark: BK001's builder ran on the scratch blend and the edited skeleton without a change to the script: one
  shell, 17 islands, 480 px/m at the median (BK001: eight shells, 25 islands, 396 px/m). The atlas has 1,052
  overlapping texels where BK001 has 0; a real pass would have to remove them.
- Trunk triangles: 6,042 (BK001: 5,214).

Two root constructions were set aside on the way:

- Ridge roots as seven separate shells on a thicker bole (girth factor 1.25, roots 1.12 times as long, crown down
  0.58 m at 0.83 of its height): waist 116 px, flare 2.18 waists, visible bole 1.23, whole height 4.52. Clean, but
  each root meets the bole in a crease, and the trunk is about 7 % thick for the crown.
- The same shells at a girth factor of 1.16 with roots 0.90 times as long: the root shells lie almost in the
  bole's surface and cut through it in jagged pieces, and the bark atlas had 14,469 overlapping texels.

### Result

Four of the five ratios are within 4 % of the reference's: visible bole 1.48 waists against 1.44, crown width
5.24 against 5.44, crown height 3.22 against 3.32, whole height 4.71 against 4.76. The flare is 7 % wider, 1.90
against 1.77, and the reference's figure is a lower bound. BK001 as delivered is 35 % taller in waists than the
reference (6.43 against 4.76) and its visible bole is 52 % longer (2.19 against 1.44). With toes of 0.45 m the
flare was 2.21 waists; 0.32 m gives the 1.90 in the table.

Read (opinion, Blender only):

- This is the first render in which the whole oak has the reference's stance: a wide crown low on a short trunk,
  and from the low camera the limbs spread under it.
- The base is one surface that flares into toes, and the bark's grooves run down the bole and out along them. It
  is the reference's kind of base, where the held trunk has seven wedges set against a column.
- Still off, trunk: a faint ring shows where the subdivided bole meets the coarser mesh under the fork. The toes
  are regular lobes; the reference's are uneven, with one long root.
- Still off, crown: the limbs stay hidden from the close camera, and the undersides still read as scales in clay.
  The crown was squashed, so its clumps are flatter than study 2's.
- Not checked: whether study 2's twigs still meet the compressed limbs inside the crown. Neither camera shows it.

What it would mean for the asset: the whole tree goes from 4.44 m to 3.41 m at the same 4.05 m width. The held
envelope is Codex's (E043 names it as the taller one), and the gameplay scale boards and any collider assumption
follow from it. So this is a decision for Codex and the user and not a pass I can take on my own.

## Proposal (nothing here is started)

If a crown pass is dispatched after BK001's review: one bounded O009 with study 2's clump plan, fan and paint. Before
it is built, Codex's native view should answer one question that Blender cannot: does Godot's light leave the
leaf-size contrast near the clay figure, or does it add more. If it adds more, the remaining paint terms can go
lower still. The underside scales and the hidden limbs are layout work and would be a separate step.

The trunk and the tree's height are the step I would put first after that, because the measure shows them as the
largest remaining difference, and it needs a decision before it can be dispatched: whether the oak's envelope may
come down from 4.44 m to about 3.4 m at the same width. If yes, the trunk study gives the starting values: crown
underside near 1.7 m, crown height times 0.80, fork at 1.05 m, girth 5 to 10 % up, and the base as one surface
with toes in place of seven root shells. The crown would be rebuilt at the lower height, not squashed, and the bark
builder's atlas would need its overlap removed for the one-shell trunk.
