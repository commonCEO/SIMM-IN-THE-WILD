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
