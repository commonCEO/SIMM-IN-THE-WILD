# ENV-005 pine: colour study on P005 (proposal evidence, not an asset)

Fable, 10 December 2026. Made in the user's push window. Codex did not ask for it. No GLB, no blend and no packet is
stored here, P005 is unchanged, and nothing asks for native review. Not tested in Godot. No parity claim.

## Why

The colour band table in `coordination/claude_production.md` (10 December) shows the held pine lighter than the
reference pine in its middle tones. Foliage pixels are sorted by luma and averaged in six bands (0 to 10, 10 to 25,
25 to 50, 50 to 75, 75 to 90, 90 to 100 %), neutral rig, Codex close camera:

| Band luma | 0-10 | 10-25 | 25-50 | 50-75 | 75-90 | 90-100 |
|---|---|---|---|---|---|---|
| Reference pine | 0.10 | 0.13 | 0.17 | 0.23 | 0.31 | 0.44 |
| P005 as held | 0.11 | 0.17 | 0.27 | 0.38 | 0.44 | 0.49 |
| Study: P005 re-banded | 0.11 | 0.16 | 0.23 | 0.33 | 0.39 | 0.45 |

## What the study does

`../scripts/p005_colour_study.py` works on a scratch copy of P005's GLB. It takes the green texels of the albedo
(the flat atlas fill colour is left out of the ranking), ranks them by luma, multiplies each by the ratio reference
band / P005 band for its rank (0.61 to 0.95) and turns the middle ranks up to 10 degrees towards blue-green.
Geometry, UVs, normal map, bark and every non-green texel are untouched.

## What I see (`study_colour_bands.png`)

The re-banded pine is a deeper, cooler green and sits closer to the reference pine in overall value. The middle
bands move about half of the way to the reference (0.27 to 0.23 against 0.17; 0.38 to 0.33 against 0.23), because
the neutral rig's light adds to whatever the albedo does. What it does not change: the reference pine has light
frond tips over dark frond bodies, tier by tier, and the held pine's light is spread evenly over each frond; that is
a paint rule (where the light sits), not a band gain. The study also looks flatter than P005, since a gain
compresses the albedo's own contrast.

## Proposal (nothing here is started)

If a pine colour pass is ever dispatched: repaint P005's albedo with a darker, cooler middle (the gains above are a
starting point) and keep the light for the frond tips and upper faces only. That is a paint-only change on the held
P005 geometry. It should wait for its own dispatch; the oak is the one active item.

# P005-LOOK: paint-only look study on P005 (proposal evidence, not an asset)

Fable, 10 December 2026, later in the same push window. Codex did not ask for it. No GLB, no blend and no renders
are stored here, P005 and its builder are unchanged, and nothing asks for native review. Not tested in Godot. No
parity claim. Sheet: `study_look.png`.

## What it is

P005 with only its foliage albedo repainted. `../scripts/p005_look_study.py` reads P005's own paint inputs (small
AO, large AO, normal z, position, pointiness, coverage, bark mask) from the dump that
`../scripts/p006_p005_paint_dump.py` takes from the unchanged P005 builder, composes a new foliage colour with a
different paint rule and replaces the albedo PNG inside a scratch copy of P005's GLB. No bake and no Blender for the
paint. Renders: `../scripts/render_codex_cams.py`, 1000 px, 96 samples, P005 and the study in the same run.

## Geometry, UVs, normal map and bark are held (checked, exact equality)

- Crown (96,000 triangles) and Trunk (684): position, normal, tangent, UV and index buffers are equal between the
  delivered `pine_p005.glb` and the study GLB.
- The normal map PNG bytes are equal. The glTF JSON is equal outside the buffer layout.
- Bark: 0 of the 77,794 bark-mask texels changed, and 0 of the 68,640 texels under the trunk's UV triangles (one
  texel added around them).
- Control: P005's own rule, recomposed from the dump, matches the held albedo within 1 level on all 833,981 foliage
  texels (94.2 % exact). The GLB written by the dump run has the same mesh buffers and image bytes as P005's.

## What changed in the paint rule

| Term | P005 | Study |
|---|---|---|
| Body | 2A6150 | 1B3E2A |
| Gaps and undersides | 0B2A27 | 0B1E14 |
| Small AO (0.10 m) | gain 0.72 to 1, then 0.65 towards the dark colour | 0.75 towards the dark colour |
| Large AO (0.90 m) | 0.60 | 0.85 |
| Down-facing | 0.30 | 0.70 |
| Upper faces | 6A9E57 at 0.50 on every upper face | 376842 at 0.60, only where the large AO is above 0.55 (full at 0.92): the part of a tier that the tier above does not cover |
| Frond ends | 4C8C5C at 0.45 on all sides of the end, radius against one straight cone (0.62 to 0.95) | light at 0.65 on ends that do not face down, radius against the crown's measured outer radius by height (0.58 to 0.97) |
| Upper outer fringe | none | light at 0.88 on open upper faces from 0.22 to 0.75 of the end term |
| Light colour | one colour per term | 4F8550 where the light is partial, turning to 8FB864 between light amounts 0.45 and 0.95 |
| Ridge rim | A6C66C at 0.40 on pointiness 0.506 to 0.56, over the whole crown | dropped. Pointiness (0.503 to 0.545, six more 3 x 3 passes) only sets how much of the light is 8FB864: all of it on crests, 40 % in the grooves between fingers |
| Atlas background | the rule's result for empty inputs | the body colour |

The measured outer radius: 99th percentile of the foliage texels' radius in 5 cm height bins, the largest value
within 0.35 m of height, smoothed. Light amount is above 0.5 on 5.4 % of the foliage texels. The albedo's median luma
falls from 0.30 to 0.15, its 97th percentile from 0.51 to 0.48.

## Bands (luma, hue in brackets; neutral rig; `../../ENV-003/scripts/colour_bands.py`)

Reference crop `1690,170,1900,520` (inside the right-hand pine, every pixel is pine), renders `full`. Hue window
105 to 170: the window that reproduces the recorded P005 row. The recorded reference row agrees within 0.01.

| Hue 105 to 170 | 0-10 | 10-25 | 25-50 | 50-75 | 75-90 | 90-100 |
|---|---|---|---|---|---|---|
| Reference pine | 0.10 (142) | 0.12 (144) | 0.16 (145) | 0.23 (143) | 0.31 (135) | 0.44 (121) |
| P005 as held, close | 0.11 (146) | 0.17 (138) | 0.27 (135) | 0.38 (126) | 0.44 (120) | 0.49 (113) |
| Study, close | 0.10 (141) | 0.14 (140) | 0.20 (137) | 0.27 (132) | 0.33 (128) | 0.41 (115) |
| P005 as held, low | 0.10 (152) | 0.14 (145) | 0.22 (137) | 0.35 (131) | 0.43 (122) | 0.48 (114) |
| Study, low | 0.10 (142) | 0.13 (140) | 0.19 (137) | 0.26 (133) | 0.32 (128) | 0.40 (116) |

A finding about the measure: 24.5 % of the crop's pine pixels (hue 85 to 170) lie between hue 85 and 105, and most
of the lightest ones are among them. The 105 to 170 window leaves them out, so it understates the reference's light.
Same crop, hue 85 to 170:

| Hue 85 to 170 | 0-10 | 10-25 | 25-50 | 50-75 | 75-90 | 90-100 |
|---|---|---|---|---|---|---|
| Reference pine | 0.10 (140) | 0.13 (141) | 0.18 (141) | 0.28 (132) | 0.43 (109) | 0.63 (93) |
| P005 as held, close | 0.11 (146) | 0.17 (137) | 0.28 (134) | 0.39 (125) | 0.45 (118) | 0.51 (107) |
| Study, close | 0.11 (141) | 0.15 (139) | 0.21 (136) | 0.29 (130) | 0.38 (116) | 0.52 (98) |
| P005 as held, low | 0.10 (152) | 0.14 (145) | 0.22 (137) | 0.36 (129) | 0.43 (120) | 0.50 (110) |
| Study, low | 0.10 (142) | 0.14 (139) | 0.20 (136) | 0.28 (131) | 0.37 (118) | 0.51 (99) |

## What I see (`study_look.png`, opinion)

At gameplay scale and both cameras the study reads closer to the reference pine than P005 does. The frond bodies are
a deep blue-green, the gaps and tier undersides are the darkest part, and the light sits on the frond ends and the
outer upper fringe as a ramp from green to yellow-green. P005 is a light, even green with its light on every upper
face. In the renders at 2x I see no dark terminal lines on the study's frond ends.

Five paint passes, each judged against the bands and by eye. Pass 1: darker body, one light colour, rim dropped.
Pass 2: body and dark colour turned 6 to 8 degrees towards green, which brought the lower four bands to within
5 degrees of the reference's hue. Pass 3: yellow-green light on a wide ramp, too broad and pale on the lowest tier. Pass 4: two light
colours on a narrower ramp, which left patches with a visible edge. Pass 5 is the one reported: softer ramps and the
crest term.

## What is still off

- Middle bands: 0.20 and 0.27 against the reference's 0.16 and 0.23 (P005 0.27 and 0.38).
- The reference's lit quarter is lighter and yellower: 0.43 and 0.63 at hue 109 and 93, against the study's 0.38 and
  0.52 at hue 116 and 98. I stopped there on purpose. The reference is a painting lit by a warm sun, and albedo that
  carries all of that light would be lit a second time in the game. How far to go is for Codex's native check.
- Where the light sits. The study's light follows the radius, so the long fronds of the lower tiers get most of it
  and the short upper tiers get less. The reference has a light crest on every lobe of every tier.
- Lobe shape is geometry. P005's fingers are narrow and pointed, the reference's lobes are short and round. Paint
  does not change that. P006 (parked) is the geometry answer.
- The E040 local contrast number at the frond ends rises: mean 3.08 to 5.69, 95th percentile 10.15 to 21.9 (7 x 7
  texels, sRGB levels, the same 82,075 texels). The study puts its light-to-dark ramp at the ends, and that measure
  does not separate a ramp from a line. That the lines are gone is judged by eye in the atlas and in the renders.
- Neutral Blender rig only. Not tested in Godot.

## Proposal (nothing here is started)

If a pine pass is dispatched: a paint-only revision of P005 with this rule. The rule uses only inputs the P005
builder already bakes, so it fits in the builder's paint section and leaves geometry, UVs, normal map and bark as
they are. Codex's native check should set the strength of 8FB864 under game light before any packet is built.
Whether the same rule goes on P006's fronds is a separate question.

## Reproduce (scratch directories only)

    blender -t 1 -b --factory-startup --python-exit-code 1 -P ../scripts/p006_p005_paint_dump.py -- <scratch>/dump
    python3 ../scripts/p005_look_study.py <scratch>/dump/dbg.npz ../pine_p005/pine_p005.glb <scratch>/look
    blender -b --factory-startup --python-exit-code 1 -P ../scripts/render_codex_cams.py -- <scratch>/look/pine_p005_look.glb <scratch>/look/codex look 1000 96
    blender -b --factory-startup --python-exit-code 1 -P ../scripts/render_codex_cams.py -- ../pine_p005/pine_p005.glb <scratch>/p005/codex p005 1000 96
    python3 ../scripts/p005_look_sheet.py <scratch>/p005/codex p005 <scratch>/look/codex look study_look.png

# P005-LOOK pass 6, with a fine against tier contrast measure (11 December 2026)

Fable. Made on the user's repeated instruction to keep working towards parity while the oak's BK001 waits for native
review. Codex did not ask for it. Proposal evidence only: no GLB, no blend and no renders are stored here, P005 and
its builder are unchanged, nothing asks for native review. Not tested in Godot. No parity claim.
Sheet: `study_look_pass6.png` (script `../scripts/p005_look_pass6_sheet.py`).

## The measure

`../../ENV-003/scripts/crown_detail_contrast.py` (written for the oak's study 2) measures contrast inside the
foliage at two sizes, as RMS over mean luma: fine (luma blurred at 0.015 m minus luma blurred at 0.06 m) and tier
(0.06 m minus 0.25 m). Hue window 85 to 170, reference crop `1690,170,1900,520` at 130 px per metre, renders at
Codex's close camera, neutral rig. Paint only: `../../ENV-003/scripts/render_albedo_close.py`.

| | Fine | Tier | Fine / tier | Mean luma |
|---|---|---|---|---|
| Reference pine | 0.21 | 0.38 | 0.55 | 0.234 |
| P005 as held, lit | 0.18 | 0.22 | 0.83 | 0.308 |
| P005, paint only | 0.08 | 0.07 | 1.10 | 0.416 |
| P005, clay | 0.10 | 0.13 | 0.76 | 0.608 |
| Look study as reported (pass 5), lit | 0.26 | 0.33 | 0.77 | 0.217 |
| Pass 5, paint only | 0.17 | 0.22 | 0.78 | 0.275 |
| Pass 6, lit | 0.27 | 0.36 | 0.75 | 0.237 |
| Pass 6, paint only | 0.20 | 0.26 | 0.75 | 0.298 |

Reading:

- The pine's gap is the opposite of the oak's. The held oak has the reference's clump contrast and too much leaf
  contrast. The held pine has the reference's fine contrast (0.18 against 0.21) and far too little at tier size
  (0.22 against 0.38).
- P005's paint is nearly flat (0.08 and 0.07). Almost all of its contrast in the lit render comes from shape and
  light. The reference's tiers, a lit fringe over a dark body and a darker underside, have to be painted.
- The look study does that: tier contrast 0.33 in pass 5 and 0.36 in pass 6, against 0.38.
- The reference's scale is an estimate (see the oak note). From 110 to 165 px per metre the reference pine gives
  0.19 to 0.23 (fine), 0.37 to 0.38 (tier) and a ratio of 0.50 to 0.64. P005's 0.22 at tier size is outside that
  range at every scale.
- The fine figure went above the reference with the darker paint (0.26 and 0.27 against 0.21). A pass 7 with the
  small-AO term at 0.25 and the down-facing term at 0.55 left it at 0.27, so what remains at that size is P005's
  long pointed fingers and their shadows, not paint. That is the lobe shape again (P006, parked).

## Pass 6

Rule overrides on the reported study (the script's fourth argument):
`{"k_cav": 0.45, "fringe_tip": [0.10, 0.55], "hi": [0.30, 0.80], "k_crest": 0.3}`.
The lit fringe starts further in on each frond, more of it reaches the yellow-green, the grooves between fingers
are darkened less, and the crest term changes the light's colour less. Geometry, UVs, normal map and bark are held:
the script's own check reports exact equality for the same items as before, and 0 bark texels changed.

Bands, hue 85 to 170, close camera:

| | 0-10 | 10-25 | 25-50 | 50-75 | 75-90 | 90-100 |
|---|---|---|---|---|---|---|
| Reference pine | 0.10 | 0.13 | 0.18 | 0.28 | 0.43 | 0.63 |
| P005 as held | 0.11 | 0.17 | 0.28 | 0.39 | 0.45 | 0.51 |
| Pass 5 | 0.11 | 0.15 | 0.21 | 0.29 | 0.38 | 0.52 |
| Pass 6 | 0.11 | 0.15 | 0.22 | 0.31 | 0.47 | 0.58 |

The two top bands now sit at hue 98 and 93 (reference 109 and 93). Pass 6 at the low camera: 0.10, 0.14, 0.21, 0.30,
0.45, 0.57.

## What I see (opinion, Blender only)

- Pass 6 reads as tiers with a lit outer fringe over a dark body at both cameras, and is closer to the reference
  pine than pass 5 in the two top bands and in tier contrast.
- Still off: on the lowest tier the light is one broad pale patch in the paint-only view. The reference keeps the
  light on the finger ends there too.
- Still off: the reference's body is a bluer green and its lit ends are short and round. The second is geometry.
- The caution from pass 5 stands: albedo that carries this much light is lit again in the game. How far to go is
  for a native check.

## Proposal (nothing here is started)

If a pine colour pass is dispatched: P005's geometry with pass 6's paint rule as the starting point, as a paint-only
change. The fine-size excess needs the rounder lobes and belongs to the geometry question.

# Pine proportions, camera pitch and size beside the characters (11 December 2026)

Made on the user's repeated instruction to keep working towards parity while BK001 waits for native review. Codex
did not ask for it. Evidence only: two sheets, this note and the scripts. No GLB or blend is stored. P005, P006 and
their builders are unchanged, and P006 stays parked. Not tested in Godot. No parity claim.

Sheets, stored with the oak's: `../../ENV-003/oak_o008_studies/pitch_sweep.png` (third row) and
`../../ENV-003/oak_o008_studies/scale_check.png` (second row). The pine's own sheet, added about 03:00 UTC:
`study_proportions.png`. Scripts: `../scripts/pine_proportions.py`,
`../scripts/render_pitch_sweep.py`, `../../ENV-003/scripts/scale_pitch_sheets.py`. The oak's side of the same check,
and the three readings that show the reference has no single camera pitch, are in
`../../ENV-003/oak_o008_studies/STUDY_NOTES.md`.

## The measure

`pine_proportions.py` reads a render on neutral ground: the crown is the bounding box of the foliage, the trunk
is the brown run under it, the trunk's width is taken where it leaves the crown (above the flared foot). For the
reference the ground is green, so its seven lengths are read by eye from an enlargement with pixel rulers (crop
`1560,40,2048,640`): tip row 82, crown from column 1592 to 1965, crown bottom row 505, trunk visible from row 492 to
595, trunk 57 px wide (72 px at the foot).

P005 from the close camera's direction at six pitches (1000 px over 6.5 m):

| | crown height / width | whole height / crown width | visible trunk / crown width | trunk width / crown width |
|---|---|---|---|---|
| Reference, right-hand pine (by eye) | 1.13 | 1.38 | 0.28 | 0.15 |
| P005 at 20 degrees | 1.53 | 1.81 | 0.39 | 0.11 |
| P005 at 28 degrees | 1.52 | 1.72 | 0.33 | 0.09 |
| P005 at 35.7 degrees (Codex's close camera) | 1.48 | 1.60 | 0.26 | 0.08 |
| P005 at 45 degrees | 1.40 | 1.42 | 0.18 | 0.08 |
| P005 at 55 degrees | 1.28 | 1.18 | 0.08 | 0.05 |
| P005 at 65 degrees | 1.16 | 1.16 | 0 | 0 |

Reading:

- At the close camera P005's crown is 1.48 times as tall as wide. The reference's is 1.13. That is 31 % too tall
  for its width.
- No pitch fixes it. The crown ratio only reaches 1.16 at 65 degrees, where the trunk is hidden; the reference
  shows a trunk 0.28 of the crown's width long. At 45 degrees the whole height matches (1.42 against 1.38) while
  the crown is still 1.40 against 1.13 and the visible trunk has dropped to 0.18.
- The trunk has a different shape. P005's visible trunk is a cone: 37 px wide where it leaves the crown and 122 px
  at the foot (0.08 and 0.27 of the crown's width). The reference's is a column: 57 px, and 72 px at the foot
  (0.15 and 0.19).
- Converted with the sweep's own fit (crown height on screen = 0.81 x crown height + 0.37 x crown width at
  35.7 degrees), the reference's crown is about 0.94 times as tall as it is wide. P005's is about 1.39.
- The lobes are finer than the reference's for the crown's size. Read by eye, a finger at a tier's edge is about
  20 px wide in the reference, 5 % of the crown's width. P005's hanging fingertips are 10 to 14 px at the close
  camera, 2.2 to 3.1 %. The earlier contrast measure pointed the same way (the fine-size excess is geometry).

## Size beside the characters

From the oak notes' scale check, in player heights (the player's height on screen; 269 px in the reference, 195 px
for a plain 1.35 m stand-in figure at the close camera, 1.35 m being the player's height in Codex's game manifest):

| | P005 at authored size | Reference | P005 over reference |
|---|---|---|---|
| Crown width | 2.30 (448 px) | 1.39 (373 px) | 1.65 |
| Whole height | 3.67 (715 px) | 1.91 (513 px) | 1.92 |
| Trunk width where it leaves the crown | 0.19 (37 px) | 0.21 (57 px) | 0.90 |

- Beside a 1.35 m player the reference's pine comes out at about 2.9 m tall and 1.8 m wide, with a crown about
  1.7 m tall that starts about 1.2 m up and a trunk about 0.27 m thick. P005 is 5.49 m tall and about 3.2 m wide.
- P005 scaled to 0.60 of its size has the reference's crown width, is still 15 % too tall (2.19 player heights
  against 1.91), and its trunk is then about half as thick as the reference's (0.11 against 0.21).
- P001's notes named the size once (about 1.4 times the reference pine's height at the workbench's scale) and kept
  the manifest's 5.5 m guide. The player gives the larger factor.

Limits: as in the oak notes. The manifest's 1.35 m and my stand-in's shape are assumptions that Codex can replace
with the native figure; the reference readings are by eye, within about 5 %; the picture has some perspective.

## The pine built at those proportions: `study_proportions.png`

A scratch build, to see the numbers above as a tree. `../scripts/p005_proportion_study.py` reads
`build_pine_p005.py`, replaces 20 listed lines (17 values and 3 output file names; each must occur exactly once)
and runs the result, so P005's builder is unchanged. `../scripts/p005_proportion_study_sheet.py` makes the sheet. The build went to a scratch directory:
no GLB or blend is stored, and it is not P006.

What changes from P005:

- Size: height 5.50 m to 2.90 m, base reach 1.80 m to 1.00 m.
- Crown: five tiers at 1.15 to 2.40 m (reach 1.00 to 0.44 m) in place of six at 1.60 to 4.34 m, sprays drooping
  0.66 to 0.86 of their length (P005 0.56 to 0.74), top tuft and leader moved down with it.
- Trunk: a column. Radius 0.137 m at the foot and 0.118 m at 1.2 m up (P005: 0.182 m and 0.148 m at the same
  heights) under a crown 0.61 as wide, foot flare 1.24 (P005 1.55), butt ridges 3.5 cm (P005 10 cm).
- Lobes: unchanged in metres. Sprays, tips and blends keep P005's absolute sizes.

Built: 2.89 m tall, 1.79 m by 1.58 m wide, 31 boughs, 63 sprays, 138 tips (P005: 44, 107, 278), 60,647 triangles
(crown 59,999, trunk 648), paint atlas overlap 0, build time 1,097 s. The builder's own buried-tip check removed 11
of 149 tips and left none buried (P005: 40 of 318 removed, 11 still buried). The tiers are 0.27 to 0.38 m apart
where P005's are 0.48 to 0.67 m.

On screen at the close camera:

| | Reference | P005 | Study |
|---|---|---|---|
| Crown height / width | 1.13 | 1.48 | 1.13 |
| Whole height / crown width | 1.38 | 1.60 | 1.40 |
| Trunk width / crown width | 0.15 | 0.08 | 0.15 |
| Visible trunk / crown width | 0.28 | 0.26 | 0.42 |
| Crown width in player heights | 1.39 | 2.30 | 1.39 |
| Whole height in player heights | 1.91 | 3.67 | 1.95 |

Read (opinion, Blender only):

- Beside the figure the study has the reference pine's mass: a crown about 1.4 player heights wide on a trunk
  column, the whole tree under two player heights.
- The visible trunk is longer than the reference's (0.42 against 0.28). The lowest tips hang at the right height;
  at this seed the front of the lowest tier leaves a gap over the trunk. A real pass would place a spray there.
- Fingers: with no change to the lobe code their thickness is near the reference's for the crown (by eye). They
  are short and blunt, about 1.5 times as long as wide where the reference's are about 3 times, so a tier reads as
  paddles with knuckles where the reference shows a row of fingers. Finger length and direction were settled with
  Codex for the larger tree (no downward claws at the low camera) and would need a new look at this size.
- Paint: the builder's P005 paint is nearly flat at this size. Pass 6's lit fringe was not applied; this study is
  about size and proportion.
- From the low camera the trunk is bare up to about 1.2 m, which is 40 % of the tree. The reference has no low
  view to compare with.

Not checked: Godot, colliders, anything beyond the two cameras. It is not an asset.

## Proposal (nothing here is started)

The pine's size beside the player and its height for its width are envelope questions for Codex and the user,
together with the oak's. Codex can test the size with no new asset by scaling P005 to about 0.60 in a native review
frame. If a smaller pine is wanted, it should be a rebuilt one and not a scaled one. The study's replaced lines are
the starting values. Three things would still be open for that pass: a spray over the trunk at the front of the
lowest tier, longer fingers, and pass 6's paint rule on the new geometry.
