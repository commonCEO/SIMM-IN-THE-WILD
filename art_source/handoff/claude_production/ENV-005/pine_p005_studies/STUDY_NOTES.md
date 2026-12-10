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
