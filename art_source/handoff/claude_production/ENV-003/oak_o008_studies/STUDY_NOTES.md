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
  Closed later on 11 December, in "Camera pitch and scale check" below: the objects in the reference are drawn
  from 35.7 degrees or lower, and no pitch brings BK001 to the reference's ratios.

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

## Camera pitch and scale check: `pitch_sweep.png` and `scale_check.png` (11 December 2026)

The trunk study left one limit open: I did not know the reference's camera pitch, so part of the height difference
could have been camera. This section closes it and adds a check of the trees' size against the reference's
characters. Evidence only: two sheets, this note and the scripts. No GLB or blend is stored. O008, BK001 and P005
are unchanged. Not tested in Godot. No parity claim.

Scripts: `../../ENV-005/scripts/render_pitch_sweep.py` (the close camera's direction at any pitch, with an optional
uniform scale and a plain stand-in figure), `../../ENV-005/scripts/pine_proportions.py` (the pine's version of the
measure), `../scripts/scale_pitch_sheets.py` (both sheets).

### The reference has no single camera pitch

Three things in the picture give a pitch, if the picture is read as an orthographic view:

| What | Reading on screen | Pitch it implies |
|---|---|---|
| Paving tiles in the clearing | about 0.9 as deep as wide (rows 76 to 80 px apart, columns about 83 px; the tiles are uneven) | 60 degrees or more, if the tiles are square |
| Rim of the mug on the workbench | minor over major axis 0.44 to 0.55 | 26 to 33 degrees |
| Workbench top, read as a right angle | its edges run at +18 and -23 degrees to the horizontal | about 22 degrees |

The ground is drawn almost from above and the objects from a low three-quarter view. One 3D camera cannot give
both. The objects agree with the close camera's 35.7 degrees to within the picture's own spread. A square paving
grid under the close camera comes out 0.58 as deep as wide on screen, where the reference's is about 0.9. That is
ground and camera, which are Codex's; I only record it.

### No pitch explains the trees' height

`pitch_sweep.png`: BK001 as delivered, the trunk study and P005, from the close camera's direction at 20, 28, 35.7,
45, 55 and 65 degrees. Ratios to the crown's width, from `oak_proportions.py`:

| | crown height | whole height | visible bole |
|---|---|---|---|
| Reference, left oak | 0.61 | 0.88 | 0.27 |
| BK001 at 20 degrees | 0.75 | 1.17 | 0.42 |
| BK001 at 28 degrees | 0.73 | 1.14 | 0.41 |
| BK001 at 35.7 degrees | 0.74 | 1.12 | 0.38 |
| BK001 at 45 degrees | 0.74 | 1.07 | 0.33 |
| BK001 at 55 degrees | 0.82 | 1.00 | 0.17 |
| BK001 at 65 degrees | 0.93 | 0.94 | 0.01 |
| Trunk study at 20 degrees | 0.57 | 0.89 | 0.32 |
| Trunk study at 28 degrees | 0.59 | 0.89 | 0.30 |
| Trunk study at 35.7 degrees | 0.61 | 0.90 | 0.28 |
| Trunk study at 45 degrees | 0.70 | 0.89 | 0.19 |

- BK001's crown is never flatter than 0.73 of its width at any pitch. The reference's is 0.61. A steeper camera
  shortens the trunk and makes the crown rounder; a lower one does the reverse. No pitch gives both.
- The trunk study has the reference's three ratios at 35.7 degrees (0.61, 0.90, 0.28 against 0.61, 0.88, 0.27) and
  stays within 0.05 of them from 20 to 35.7 degrees.
- So the height difference measured in the trunk study is in the asset and not in the camera.
- From 55 degrees up the crown hides most of the trunk and the trunk figures lose their footing. The study's rows
  at 55 and 65 degrees are on the sheet and left out of this table for that reason.

The pine's table is in `../../ENV-005/pine_p005_studies/STUDY_NOTES.md`. It says the same: P005's crown is 1.48
times as tall as wide at the close camera against the reference's 1.13, and no pitch that still shows the trunk
brings it there.

### Size beside the characters

Read by eye from enlargements of the reference with pixel rulers. A player height is the player's height on
screen, hair top to boot soles.

| In the reference | Pixels | Player heights |
|---|---|---|
| Player | 269 | 1.00 |
| Woman with the watering can | about 300 | 1.12 |
| Smith | 290 | 1.08 |
| Left oak: crown width, whole height, waist | 555, 485, 102 | 2.06, 1.80, 0.38 |
| Upper right oak: crown width, whole height, waist | about 480, about 370, 100 | 1.78, 1.38, 0.37 (the image's top edge may cut its crown) |
| Right-hand pine: crown width, whole height, trunk width | 373, 513, 57 | 1.39, 1.91, 0.21 |
| Workbench: corner to corner, top to foot | 241, 175 | 0.90, 0.65 |
| Tent: width, height | 318, 277 | 1.18, 1.03 |
| Mossy boulder: width | 175 | 0.65 |
| Berry bush: width, height | 162, 145 | 0.60, 0.54 |

Our side. Codex's game manifest gives the player a height of 1.35 m (`godot/assets/manifest.json` on Codex's
branch, which I read and did not change). A plain 1.35 m stand-in figure, a cylinder with a ball for a head, is
195 px tall at the close camera, where 1000 px is 6.5 m. In those player heights:

| | Ours at authored size | Reference | Ours over reference |
|---|---|---|---|
| Oak crown width | 2.97 (580 px) | 2.06 | 1.44 |
| Oak whole height | 3.33 (649 px) | 1.80 | 1.85 |
| Oak waist | 0.52 (101 px) | 0.38 | 1.37 |
| Pine crown width | 2.30 (448 px) | 1.39 | 1.65 |
| Pine whole height | 3.67 (715 px) | 1.91 | 1.92 |
| Pine trunk width where it leaves the crown | 0.19 (37 px) | 0.21 | 0.90 |

Reading:

- Beside a 1.35 m player, the reference's oak comes out at about 2.3 m tall and 2.8 m wide. BK001 is 4.44 m and
  4.05 m. The reference's pine comes out at about 2.9 m tall and 1.8 m wide. P005 is 5.49 m and about 3.2 m.
- Scaling alone does not finish it. BK001 at 0.69 of its size has the reference's crown width and waist and is
  still 28 % too tall (2.30 player heights against 1.80). The trunk study at 0.68 has both: 2.05 wide and 1.84
  tall against 2.06 and 1.80. P005 at 0.60 has the crown width, is 15 % too tall (2.19 against 1.91), and its
  trunk is then about half as thick as the reference's (0.11 against 0.21).
- (Superseded later the same day by the table under `camp_size_mock.png` below.) The props, from their bounds
  only and not rendered with the figure, so rougher: berry bush about 1.05 times the
  reference's size beside the player, rock about 1.2, workbench 1.1 to 1.3, tent 1.5 to 1.7. The trees are the
  large gap.
- P001's notes named the pine's size once, as about 1.4 times the reference pine's height at the workbench's
  scale. The player gives a larger factor than the workbench did because our workbench is itself larger than the
  reference's beside the player.

`scale_check.png` shows it: every tile is drawn so that the player and the stand-in figure are the same height.
Its right-hand column is the trunk study at 0.68 of its size and P005 at 0.60, each beside the figure.

Limits:

- 1.35 m is the manifest's figure. I have not seen the player's model or its height in the native scene, and the
  stand-in's head is my guess (a ball with a radius 0.21 of the height). Codex has the real figure and can replace
  the 195 px.
- The reference figures are by eye, within about 5 %. The picture has some perspective: things lower in the frame
  are drawn larger. The left oak stands between the woman and the player in depth, and the pine level with the
  smith, so the comparison is at about the characters' depth.
- The reference is not one projection (above). "The size the reference implies" holds for the close camera's
  view of upright things.
- Two of Codex's own native frames, measured by eye from the stored images: in the composition study of
  26 November (`coordination/reviews/clearing-reference-composition-study.png`) the left oak is about 2.2 player
  heights tall and the pine about 1.9. In the camp frame of 27 November (`fitted-simm-native-camp.png`, zoom 10)
  the oak is about 3 player heights tall. Both used earlier tree assets. How the current native scene sizes the
  trees I cannot see from here.

What it means (opinion): beside the characters, our oak and pine are 1.85 and 1.92 times as tall as the
reference's and 1.44 and 1.65 times as wide. That is larger than any difference in leaf, bark or paint that I have
measured on these trees, and it is an envelope question, which belongs to Codex and the user.

### The whole camp at both sizes: `camp_size_mock.png` (11 December 2026, about 03:15 UTC)

The size check above covers two trees. This sheet puts every held environment asset on the reference's layout in
one frame, at two sizes. Evidence only: one sheet, this note and three scripts. No GLB or blend is stored and no
delivered asset is changed. Not tested in Godot. No parity claim.

Scripts: `../scripts/camp_size_mock.py` (the render), `../scripts/camp_size_mock_sheet.py` (the sheet) and
`../../ENV-005/scripts/screen_extent.py` (a GLB's size on screen from its vertices, with no render).

How it is built:

- The frame has the reference's aspect, 2048 by 1270. The camera is orthographic at the close camera's pitch and
  azimuth. It is sized so that a 1.35 m stand-in player is 269 of 1270 rows tall, as the reference's player is.
  That makes the frame 9.65 m wide and 5.99 m tall on screen, 212 reference pixels to the metre.
- Each object stands where the reference shows one. The position is the pixel where the object meets the ground,
  read by eye and mapped to the ground plane with that camera. There are 20 placements: six oaks, six pines, the
  birch as two trunks, the tent, the workbench, the boulder and three berry bushes. The smaller pines and bushes of
  the reference are the same asset at a smaller factor in both panels.
- Panel A: every asset as delivered, at 1.0 (BK001, P005, B004, T002, W004, R003, BR002).
- Panel B: the sizes the reference implies beside the player. The oak is the trunk study's scratch tree at 0.68 and
  the pine is the pine proportion study's scratch tree at 1.0, because those two have the reference's proportions
  and the delivered trees do not at any scale. The other assets are the delivered GLBs at one factor each.
  Updated at about 03:45 UTC: the birch in panel B is now the birch proportion study's scratch tree at 1.0, one
  placement with both trunks (`../birch_b004_studies/STUDY_NOTES.md`). The first version of the sheet had B004 at
  0.65 placed twice. Panel A is unchanged. Since about 03:55 UTC the birch in panel B is the birch study's second
  version, the clump look (study 2 in the same notes).
- The white outlines are the reference's boxes for ten objects, read by eye. No pixel of the reference is on the
  sheet.
- The ground is two flat colours and the three people are plain stand-in figures. The yard's outline is traced from
  the reference; its shape on the ground is not meaningful, because the reference draws the ground from a steeper
  angle than the objects (above).

Size on screen at the close camera, in player heights, width by height. Ours is the extent of the GLB's vertices
from `screen_extent.py`; the reference is the box read by eye.

| Asset | Ours as delivered | Reference | Ours over reference, width and height | Panel B uses |
|---|---|---|---|---|
| Oak BK001 | 2.98 by 3.55 | 2.06 by 1.80 | 1.45 and 1.97 | trunk study at 0.68 |
| Pine P005 | 2.30 by 3.67 | 1.39 by 1.91 | 1.65 and 1.92 | proportion study at 1.0 |
| Birch B004 | 2.26 by 3.42 | 1.81 by 2.11, two trunks under one crown | 1.25 and 1.62 | birch study 2 at 1.0 (first version: B004 at 0.65, placed twice) |
| Tent T002 | 2.06 by 2.04 | 1.17 by 1.03 | 1.76 and 1.98 | 0.57 |
| Workbench W004 | 1.14 by 1.01 | 0.90 by 0.77, with the things on it | 1.27 and 1.31 | 0.77 |
| Rock R003 | 0.79 by 0.62 | 0.67 by 0.51 | 1.19 and 1.21 | 0.83 |
| Berry bush BR002 | 0.66 by 0.68 | 0.68 by 0.68 and 0.58 by 0.57 | 0.97 to 1.13 and 1.00 to 1.19 | 1.0, 0.86 and 0.53 |

- The oak's 3.55 is taller than the 3.33 in the table further up. The extent takes every vertex, with the roots
  nearest the camera and the back of the crown. The measure reads the crown's top and the trunk's foot from the
  render, which is how the reference's 1.80 was read, so 1.85 stays the fairer figure for the oak's height.
- The reference boxes in pixels: birch 486 by 567, tent 315 by 277, workbench 242 by 207, boulder 179 by 138,
  bushes 184 by 184 and 157 by 153. These replace the rougher prop figures in the bullet further up, which came
  from bounds only. The tent's factor there was too low.
- A width depends on how the object is turned. The tent and the workbench happen to face the camera at yaw 0 much
  as the reference's do.

Reading:

- The error grows with the object. The bush and the rock are within 20 % of the reference's size beside the
  player, the workbench is 1.3 times, the tent 1.8 to 2 times and the trees 1.5 to 2 times.
- So one factor for everything does not fix it, and neither do larger characters. With the characters 1.9 times
  larger the trees would fit, and the bush and the rock would be 0.5 to 0.65 of the reference's size.
- Panel A: at the delivered sizes the reference's layout does not fit in the reference's frame. The left oak's
  crown covers the tent's corner and reaches the top of the frame, and two pines and the birch cover the right
  half of the yard.
- Panel B: each object sits in its outline. The tent at 0.57 has its outline's width and is 13 % taller.

The native camera, from reading `godot/scripts/camp.gd` on Codex's branch (read, not run and not changed): an
orthographic follow camera at an offset of (0, 10, 12), which is 39.8 degrees down, with a size of 15 that the zoom
keeps between 9 and 23. If that size is the frame's height, which is Godot's default, a 1.35 m figure is 1.23 m on
screen and so 8 % of the frame's height at 15 and 14 % at the closest zoom. The reference's player is 21 % of the
frame's height. A frame like the reference's would need a size of about 5.8. That is Codex's camera and Codex's
call; I record it because the trees' size and the framing are one question.

What I see in panel B (opinion, Blender only, neutral light):

- The oak, the workbench, the boulder and the bushes hold up at this size.
- The birch did not in the first version of the sheet. B004's leaves are small, and at 0.65 they read as speckle
  where the reference has about a dozen chunky yellow-green clumps. With the birch proportion study in its place
  (about 03:45 UTC) the two white trunks and a yellow crown are in the outline. Study 1's crown read as two caps;
  study 2 (about 03:55 UTC, the one in the sheet now) has separate clumps with wood between them. The birch
  study's notes list what is still off.
- The pine's fingers are blunter and flatter than the reference's, as the pine study's notes say.
- The tent's canvas reads greyer than the reference's cream.
- What the frame lacks and Fable does not own: paving, grass tufts, flowers, sticks, small stones, the light.

### The same camp under a warm rig: `camp_light_mock.png` (11 December 2026, about 04:00 UTC)

The user asked earlier whether the soft look comes down to light and post-processing. This sheet separates the two
in Blender: panel B of the camp mock, once under the neutral review rig and once under a warm rig, with the ground
colours measured against the same patches of the reference. `../scripts/camp_size_mock.py` with `MOCK_LIGHT=warm`,
sheet by `../scripts/camp_light_mock_sheet.py`. Same scene, camera and assets in both panels.

- Warm rig: sun colour (1.0, 0.86, 0.62) at 3.4 with a 10 degree disc (soft shadow edges), fill (0.50, 0.55, 0.40)
  at 0.60, grass as two greens mixed by a soft noise, sand albedo (0.80, 0.62, 0.36). The sun's direction is
  unchanged: it already threw shadows to the right as the reference does.
- Neutral rig: sun (1.0, 0.98, 0.95) at 2.4 with a 4 degree disc, grey fill at 0.55, flat grass and sand.

| Ground patch | Reference | Neutral rig | Warm rig |
|---|---|---|---|
| Sand in the sun | `#FBD796` | `#BDA67E` | `#F5D28E` |
| Sand in shadow | `#9A8360` | `#6B5D46` | `#8E7F52` |
| Sand, shadow over sun (luma) | 0.61 | 0.56 | 0.60 |
| Grass, light patch | `#C3B952` | `#738B40` | `#ADAA4D` |
| Grass in tree shadow | `#3F5429` | `#2F3D19` | `#37401A` |

With the ground matched, the crowns can be compared in the same light. Luma (0 to 255) at the 10, 25, 50, 75 and
90 % points of a box inside the crown (oak: reference pixels 70 to 400 by 200 to 400; pine: 1690 to 1890 by 200 to
440):

| Crown | 10 % | 25 % | 50 % | 75 % | 90 % |
|---|---|---|---|---|---|
| Oak, reference | 38 | 64 | 103 | 161 | 220 |
| Oak study, neutral rig | 24 | 67 | 127 | 190 | 215 |
| Oak study, warm rig | 29 | 76 | 149 | 213 | 238 |
| Pine, reference | 28 | 38 | 59 | 102 | 156 |
| Pine study, neutral rig | 28 | 49 | 84 | 106 | 117 |
| Pine study, warm rig | 36 | 59 | 94 | 118 | 131 |

Reading:

- Light and ground colour do move the frame a long way. The warm rig brings the sand to within 3 % of the
  reference in the sun and 5 % in shadow (luma), with the same shadow depth (0.60 against 0.61). That part of the
  user's guess holds, and it is Codex's side in Godot.
- It does not close the crowns, and for the oak it opens the gap. The reference's oak crown is a mid green mass
  (`#577325` at the median) with bright yellow only in its top tenth. Ours is yellow-green through the middle
  (`#768933` neutral, `#989D37` warm): 1.2 times as light as the reference at the median under the neutral rig and
  1.45 times under the warm one. So the oak's paint has too much light area, and a warm sun makes it more so.
  The size of that figure depends on the crop: the whole-crown bands further up (neutral rig, close camera) put
  O008's 50 to 75 % band at 0.54 against the reference's 0.47, which is 1.15 times. The direction is the same in
  both measures. The oak in this frame is the trunk study's tree, which carries crown study 2's foliage and
  paint, so the figure is for study 2's paint. It agrees with study 2's own note that the yellow covers a little
  too much of each dome (0.34 against 0.30 in the 25 to 50 % band).
- The pine is the other way round at the top. Its middle is 1.4 to 1.6 times as light as the reference's
  (`#385E40` and `#436A3D` against `#224431`) and its lightest tenth is darker (117 and 131 against 156). The
  reference pine is a deep blue-green with light tips; ours is a flatter mid green. This repeats the pine colour
  study's finding in a second light.
- The reference's grass in shadow is a deeper green than the warm rig's olive. My mock grass is two flat colours
  and is not evidence about Codex's ground.

Limits: a Blender study with a mock ground and stand-in figures. The rig's numbers are Cycles values and do not
transfer to Godot as settings; what transfers is the target (the ground colours and the 0.6 shadow depth). The
boxes are picked by eye. The oak in the frame is the trunk study's scratch tree (crown study 2's foliage and paint,
squashed 20 % in height, on the rebuilt trunk with BK001's bark method). The pine is the proportion study's
scratch tree with P005's paint. Both stand smaller in this frame than in their own study sheets, so a leaf covers
fewer pixels here.

### The warm frame with the oak and pine paint re-toned: `camp_paint_mock.png` (11 December 2026, about 04:15 UTC)

The light mock ended with two paint targets: less light area in the oak crown's paint, and a deeper, bluer pine
body with lighter tips. This sheet tests how far paint alone moves the crown bands under the warm rig, with the
geometry and the light left as they are. `../scripts/reband_foliage_study.py` reads a scratch copy of a tree,
passes the foliage texels of one albedo image through a tone curve and writes a second scratch copy.
`../scripts/camp_paint_mock_sheet.py` stacks the warm frame before and after and prints the bands. No delivered
asset is read in place or changed, and no GLB is stored.

The curve is keyed on each texel's own luma (sRGB, 0 to 255). At each level it multiplies the texel's value by a
gain, in linear light, and turns its hue by a number of degrees towards blue-green. Between the levels both are
interpolated. The order of the texels by luma is kept (the script stops if a curve would change it). Foliage
texels are those with a hue from 40 to 170 degrees and a saturation above 0.2; bark and the atlas fill are left
as they are.

- Oak, image `oak_study_albedo` (95.4 % of its texels are foliage): levels 0, 30, 76, 149, 213, 238, 255; gains
  1.0, 1.0, 0.74, 0.33, 0.44, 0.88, 1.0; hue turns 0, 0, 8, 20, 15, 5, 0 degrees.
- Pine, image `pine_p005_albedo` (71.7 %): levels 0, 36, 59, 94, 118, 131, 170, 255; gains 0.75, 0.70, 0.29, 0.23,
  0.62, 1.6, 1.8, 1.2; hue turns 40, 40, 40, 40, 30, -5, -14, -14 degrees.

The gains come from three passes. The first took the ratio of the reference's band to ours at each level of the
warm frame. The second and third corrected it from the frame rendered with the result. Two runs of each final
pass write the same file (sha256 `f51745c4a04c9a16de6d...` for the oak copy, `ce287844eb8fd4074d83...` for the
pine copy).

Crown bands in the rendered frame, same boxes and points as in the light mock (luma, 0 to 255):

| Crown | 10 % | 25 % | 50 % | 75 % | 90 % | Colour at 50 % |
|---|---|---|---|---|---|---|
| Oak, reference | 38 | 64 | 103 | 161 | 220 | `#577325` |
| Oak study, warm rig | 29 | 76 | 149 | 213 | 238 | `#989D37` |
| Oak study, warm rig, re-toned | 21 | 55 | 106 | 174 | 218 | `#5F7423` |
| Pine, reference | 28 | 38 | 59 | 102 | 156 | `#224431` |
| Pine study, warm rig | 36 | 59 | 94 | 118 | 131 | `#436A3D` |
| Pine study, warm rig, re-toned | 17 | 37 | 66 | 98 | 139 | `#314833` |

What the paint itself became (the foliage texels of the albedo image, sorted by luma, same points; the script
prints these lines):

| Paint | 10 % | 25 % | 50 % | 75 % | 90 % | Hue at 50 % |
|---|---|---|---|---|---|---|
| Oak, crown study 2's paint | 54 | 61 | 79 | 145 | 209 | 103 degrees |
| Oak, re-toned | 49 | 54 | 64 | 85 | 150 | 112 degrees |
| Pine, P005's paint | 41 | 50 | 69 | 93 | 113 | 155 degrees |
| Pine, re-toned | 24 | 25 | 32 | 48 | 91 | 196 degrees |

Reading:

- Oak. Paint alone brings the crown's median to 106 against the reference's 103 (it was 149), the 75 % point to
  174 against 161 (it was 213) and the lightest tenth to 218 against 220 (it was 238). The cost in the paint is
  large: the texel at the 75 % point goes from luma 145 to 85 and the one at the 90 % point from 209 to 150. Put
  as area, a quarter of crown study 2's foliage texels are lighter than 145, and after the curve a tenth are
  lighter than 150. That is the size of "less light area" under this rig.
- The oak's dark end moves the wrong way: 21 against the reference's 38 (it was 29). The dark pixels of a rendered
  crown are mid paint in shadow, so darkening the mid paint deepens them. The reference's crown has shallower
  gaps between its leaves than ours. That part is shading (fill light, a lighter inner shell, fewer deep gaps),
  and this curve cannot reach it.
- Pine. The median comes to 66 against 59 (it was 94) and the 75 % point to 98 against 102 (it was 118). The
  lightest tenth rises only from 131 to 139 against 156, because P005's paint has few light texels to lift (its
  90 % point is 113). Light tips would have to be painted in a pine pass; a gain cannot make them.
- Pine hue depends on the light. On screen the median's hue moved from 112 to 125 degrees against the reference's
  146. To get those 13 degrees the paint was turned by 40, to a teal near 196 degrees, because the warm sun
  returns 0.62 of the blue it returns of the red. A pine painted to read right under this sun would read teal
  under a neutral one. So the pine's hue can only be set once the colour of Godot's light is fixed.
- By eye (opinion): in panel B the oak crowns read as a green mass with light tops, nearer to the reference's
  oak than panel A's yellow-green, and the pines read deeper with lighter tips. Each oak leaf now runs from a
  dark base to a yellow tip, which the reference does not show: its light sits on the top of a clump and its
  shade below. A tone curve moves levels and cannot choose where on a clump the light sits. I saw no banding in
  the frame at full size.

Limits: a tone curve on scratch copies under one Blender rig. The gains are fitted to one box per tree in one
frame, so they describe this frame and are not a paint recipe; what a crown pass can use are the band tables. The
boxes are picked by eye. The birch is not part of this sheet. The frame, trees, ground and figures are the light
mock's, with the same limits. Not tested in Godot.

### The frame under a rig built from Codex's E020 numbers: `camp_e020_rig_mock.png` (11 December 2026, about 04:50 UTC)

The light mock and the paint mock were judged under my own Blender rigs. Codex's note of 8 December (in
`FABLE_NEXT_CHECK.md` at commit `7793550` on Codex's branch) records the native E020 light in numbers: sun colour
ffe7bd, energy 1.45, rotation (-43, -40, 0), angular size 5.5; ambient 0.75; screen-space occlusion 0.4 at radius
0.35; screen-space indirect light 0.35 at radius 2; contrast and saturation 1.02. I had not used them, and the
question to Codex at the end of the paint mock's proposal is partly answered there. This sheet builds a Blender
rig from those numbers (`MOCK_LIGHT=e020` in `../scripts/camp_size_mock.py`) and renders the paint mock's frame
under it, once with no tone curve and once with a filmic curve. Sheet by
`../scripts/camp_e020_rig_mock_sheet.py`. Same scene, camera and assets in all three panels.

What the rig takes from the note, and what it assumes:

- Sun: colour, angular size and direction as recorded. Its strength in Blender is 1.45 times pi, because a Godot
  sun of energy 1 lights a white surface to 1 at normal incidence and a Blender sun needs a strength of pi for
  that (from memory of Godot's renderer, not checked in a build). It stands 43 degrees above the horizon and
  shines away from the camera towards the right.
- Ambient: a flat term, albedo times the ambient colour on every surface, which geometry does not shade. That is
  how Godot's ambient light works when its source is a colour. My neutral and warm rigs fill with a sky, and a
  crown shades itself from a sky: the inside of a clump receives little of it.
- Assumed: the ambient colour, c7d6cf. It is the value in the camp script on Codex's branch (dated 11 November);
  the E020 note gives only the energy.
- Assumed: the occlusion. A ray-traced occlusion of the ambient over 0.35 m at a strength of 0.2 stands in for
  the note's "0.4 at radius 0.35". The 0.2 is a guess.
- Assumed: the tone curve. Panel B has none. Panel C has Godot's filmic curve at white 1.0, which is the mode
  in the camp script on Codex's branch; the curve is written from memory of Godot's shader.
- Left out: the screen-space indirect term, all bounce light, and the contrast and saturation of 1.02.
- The ground is my mock ground with the warm rig's albedos, so the sand's colours say little about Codex's ground.

Crown luma at the 10, 25, 50, 75 and 90 % points (0 to 255). A is the warm rig (the paint mock's panel B), B the
E020 numbers with no tone curve, C the E020 numbers with the filmic curve:

| Box | | 10 % | 25 % | 50 % | 75 % | 90 % |
|---|---|---|---|---|---|---|
| Oak crown | reference | 38 | 64 | 103 | 161 | 220 |
| | A | 21 | 55 | 106 | 174 | 218 |
| | B | 42 | 68 | 120 | 192 | 240 |
| | C | 50 | 85 | 152 | 217 | 245 |
| | B, paint as in the studies | 51 | 94 | 167 | 233 | 245 |
| Pine crown | reference | 28 | 38 | 59 | 102 | 156 |
| | A | 17 | 37 | 66 | 98 | 139 |
| | B | 26 | 47 | 78 | 112 | 157 |
| | C | 31 | 57 | 98 | 143 | 189 |
| | B, paint as in the studies | 57 | 76 | 109 | 135 | 149 |
| Birch, one mass of leaves | reference | 107 | 130 | 161 | 203 | 225 |
| | A | 51 | 96 | 146 | 178 | 199 |
| | B | 96 | 126 | 168 | 202 | 224 |
| | C | 123 | 158 | 198 | 222 | 233 |

The two rows "B, paint as in the studies" are a fourth render, not on the sheet: rig B with crown study 2's oak
paint and P005's pine paint unchanged. The oak and pine boxes are the paint mock's. The birch boxes lie inside one mass of leaves each and are not in
the same place in the reference and in our frames (reference pixels 1650 to 1780 by 710 to 810; ours 1510 to 1620
by 720 to 820), because the two crowns do not overlap.

| Sand | In the sun | In shadow | Shadow over sun (luma) |
|---|---|---|---|
| Reference | `#FBD796` | `#9A8360` | 0.61 |
| A | `#F5D28E` | `#8E7E52` | 0.60 |
| B | `#FFEAA2` | `#A19973` | 0.65 |
| C | `#FFF5C4` | `#C3BC93` | 0.76 |

Reading:

- The dark end of the crowns came from my rig. Under a flat ambient the darkest tenth of the oak box is 42 against
  the reference's 38 (21 under the warm rig), the pine's 26 against 28 (17) and the birch's 96 against 107 (51).
  The black gaps between oak leaves and the dark holes in the birch clumps, which the earlier sections list as
  open, belong mostly to a sky fill that Godot's ambient light does not behave like. How deep they are in Godot
  depends on the strength of its screen-space occlusion, which I guessed.
- The birch clump study's paint stands as it is under B: four of the five points are within 4 % of the
  reference's, and the darkest tenth is 96 against 107.
- With E020's sun the re-toned oak and pine are light again at the median: the oak 120 against 103 in B (1.17
  times) and 152 in C (1.48 times), the pine 78 against 59 (1.32 times) and 98 (1.66 times). E020's sun is 1.34
  times the warm rig's (1.45 against 3.4 over pi, which is 1.08), and the flat ambient lights places the sky fill
  did not reach.
- Without the re-toning the gap under B is larger than under my rigs: the oak's median is 167 against 103 (1.62
  times) with crown study 2's paint, and the pine's 109 against 59 (1.85 times) with P005's paint. The tone
  curve of the paint mock closes 73 % of that gap for the oak (to 120) and 62 % for the pine (to 78).
- The pine's hue lands under B. The re-toned pine's median is `#365643`, a hue of 144 degrees against the
  reference's 146 (`#224431`); with P005's paint unchanged it is `#4E7A49`, 114 degrees. So the 40 degree turn
  towards blue fits a sun of colour ffe7bd with the assumed cool ambient.
- The tone curve is the largest unknown. C is 1.25 to 1.27 times as light as B at the oak's and pine's medians and
  takes the sand's shadow from 0.65 of the sunlit sand to 0.76. Whether a native frame looks like B or like C
  decides how much darker the next oak and pine paint has to be.
- Clipping. With these numbers a white surface that faces up receives 1.45 times sin 43 degrees, which is 0.99,
  from the sun and 0.43 in red from the assumed ambient. Without a tone curve any albedo above about 0.70 in red
  then clips on an upward face. My mock sand (0.80 in red) clips in B and C, and so would the lightest leaf
  colour of the birch paint (`F2EE74`, 0.89 in red).
- Shadow tint. B's shaded sand `#A19973` is greyer and greener than the reference's `#9A8360`. That follows from
  the assumed cool ambient colour. If the native ambient is still c7d6cf, a warmer ambient colour would move
  shaded ground towards the reference. A suggestion to test, not a measured result.
- By eye (opinion): B is the frame of mine nearest to the reference's softness. The crowns read as soft masses
  with no black gaps. C looks washed out. Codex describes the native oak trunk as very dark brown, which does
  not fit C, so I doubt that a native frame looks like C. That is a reason to confirm the tone curve and not to
  assume it.

Leaf-size against clump-size contrast in the oak box, by `../scripts/crown_detail_contrast.py` (each band as a
share of the mean luma; the reference at 130 px per metre and our 1536 px frames at 97.5, so the bands cover the
same size on screen):

| Oak box | Leaf band | Clump band | Leaf over clump |
|---|---|---|---|
| Reference | 0.17 | 0.25 | 0.69 |
| A, warm rig, crown study 2's paint | 0.24 | 0.23 | 1.07 |
| A, warm rig, re-toned | 0.28 | 0.26 | 1.09 |
| B, E020 numbers, crown study 2's paint | 0.20 | 0.20 | 1.01 |
| B, E020 numbers, re-toned | 0.24 | 0.24 | 1.02 |
| C, E020 numbers with the filmic curve, re-toned | 0.21 | 0.21 | 0.99 |

- The flat ambient lowers the leaf-size contrast by about a sixth (0.24 to 0.20 with crown study 2's paint) and
  does not bring it to the reference's 0.17. The ratio stays near 1.0 against 0.69, because the sun's shadow of
  one leaf on the next is in every panel. This part of the "busy" reading is in the asset and in the sun's
  shadows, not in the fill.
- The tone curve raises the leaf-size contrast (0.20 to 0.24 under B). It darkens the base of every leaf more
  than its tip. That is the number behind the opinion in the paint mock that each leaf now runs from a dark base
  to a yellow tip. A crown pass should reach the darker median by placing the light by height in the clump, and
  not by this curve.

Checked and set aside: a shadow hull (`MOCK_SHADOW_PROXY` in the mock script). The foliage casts no shadow, and
a voxel hull of the crown, shrunk by 0.05 m and unseen by the camera, casts it instead, so that leaves do not
shade each other. Under B with crown study 2's paint at 1024 px the oak's leaf band went from 0.19 to 0.20 and its
five band points moved by 4 levels at most. What shows through the gaps between the outer leaves lies inside the
hull and stays in its shadow, so the gaps stay dark. A hull shrunk by 0.18 m turned itself inside out and shaded
the whole crown; that run is not a result. The measure also shows where the remaining gap sits under B: the leaf
band is 0.19 against the reference's 0.17, and the clump band 0.20 against 0.25. The reference's clumps differ
more between their lit and shaded side than ours do under a flat ambient.

Limits: this is not a Godot frame and was not compared with one. It rests on three assumptions (ambient colour,
occlusion strength, tone curve), a mock ground and stand-in figures. Its use is to bring my review renders nearer
to what Codex sees, so that paint is not tuned against the wrong light. It needs one calibration against the
native scene before its numbers can serve as targets. Before the edit and after it the warm path of the mock
script gives the same frame except for 5 of 650,240 pixels, which differ by at most 2 levels (1024 px, 24
samples).

What would calibrate it, in text and with no image leaving Codex's machine: the ambient colour; the tone mapper's
mode, white and exposure; what the 0.4 of the occlusion is; and two colour readings as hex from a native frame at
a spot of known albedo, one in the sun and one in shadow. The tent canvas or the birch bark would do, because I
know their albedo from the textures.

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

Added later on 11 December, from the scale check: one decision sits above both steps, the size of the trees beside
the player. The reference's oak comes out at about 2.3 m by 2.8 m and its pine at about 2.9 m by 1.8 m beside a
1.35 m player, against 4.44 m by 4.05 m and 5.49 m by about 3.2 m as delivered. Codex can test this in the native
scene with no new asset: scale the held trees in a review frame, about 0.69 for the oak and about 0.60 for the
pine, and compare with the reference at the same framing. If the smaller size is taken, the next oak and pine
passes should be built to the new envelopes and not scaled, for two reasons: the height for the width is wrong at
any scale, and the sizes of leaf, clump, lobe and bark detail were chosen at the larger size and need a check at
the smaller one.

Added at about 03:15 UTC on 11 December, from the camp mock: the size question covers the birch, the tent and the
workbench as well as the oak and the pine, and it is not one factor. Per asset, the factors that put each object in
the reference's outline beside a 1.35 m player are about 0.69 for the oak, 0.60 for the pine, 0.65 for the birch,
0.57 for the tent, 0.77 for the workbench and 0.83 for the rock, with the berry bush as it is. Codex can try these
in one native review frame with no new asset, with the camera closer than the script's zoom allows today. If the
sizes are taken, the order I would propose for rebuilt assets is oak, pine, then birch, each to its new envelope.
The birch moves up the list because its leaves are the weakest read at the smaller size.

Added at about 03:45 UTC on 11 December: the birch now has its own proportion study in
`../birch_b004_studies/`, built at 2.97 m with two trunks from the ground. Its notes also record a trunk UV defect
in the held B004 and O008 that BK001 does not have.

Added at about 04:00 UTC on 11 December, from the light mock: under a rig that matches the reference's ground, the
oak crown's middle is 1.2 to 1.45 times as light as the reference's and the pine's middle 1.4 to 1.6 times. For
the next oak crown pass that means less light area than crown study 2's paint has (bright yellow in about the top
tenth, a mid green below it), and for the pine a deeper, bluer body with lighter tips. Both are paint changes that fit inside a crown
pass and need no new geometry.

Added at about 04:15 UTC on 11 December, from the paint mock: a tone curve on the paint alone brings the oak
crown's median to 106 against the reference's 103 and the pine's to 66 against 59 under the warm rig, so the band
tables in that subsection can serve as paint targets for the next oak and pine passes. Two things it does not
settle. The oak's light has to be placed by height in the clump, which is a paint layout step in the builder and
not a curve. And the pine's hue has to wait for the colour of Godot's light: the same P005 paint reads at 133
degrees under the neutral rig and at 112 under the warm one at the crown's median (`#385E40` and `#436A3D`). One
question for Codex follows from that: what colour the native scene's sun and fill have now, so the next paint
pass can be judged in a rig near it.

Added at about 04:50 UTC on 11 December, from the E020 rig mock: the paint mock's band tables are targets for
the warm rig only. Under a rig built from Codex's recorded E020 numbers the dark end of all three crowns lands
near the reference with no asset change, the birch clump study's paint is within 4 % at four of five points, and the
re-toned oak and pine are 1.17 and 1.32 times too light at the median with no tone curve, 1.48 and 1.66 times
with a filmic one. I would fit the oak and pine paint once more, under that rig, after Codex has confirmed the
ambient colour and the tone mapper and given two colour readings from a native frame, and not before. Until then
I would not start a paint pass on numbers from my own rigs.
