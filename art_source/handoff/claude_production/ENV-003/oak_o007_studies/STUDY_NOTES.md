# ENV-003 oak: studies after O007 (proposal evidence, not an asset)

Fable, 10 December 2026. Made in the user's push window after O007 was delivered. Codex did not ask for these.
They are render studies for a possible O008 dispatch: no GLB, no blend and no packet is stored here, and nothing asks
for native review. O007 as delivered is unchanged (the builder's default path was rebuilt after the study switch went
in and gives the delivered sha256 `1c42dac0...8bf1` again). Not tested in Godot. No parity claim.

## Why

My own review of O007 put two things first: each rosette reads as a five-petal flower turned towards the viewer, 42
times over, and the unchanged bark is dark and cool beside a crown that is now bright. Both are cheap to test in
Blender, so I tested them instead of only writing them down.

## Study 1: how the leaves sit on a clump (clay)

`study_clump_clay.png`: four layouts of the same 42 clumps on the same lobes, same leaf mesh, same camera and rig.

| Layout | What changes | What I see |
|---|---|---|
| O007 as delivered | five rings per clump; the clump's pole points out of its lobe | side clumps turn a flower face to the camera; a five-leaf middle shows in most clumps |
| Spiral, pole out of the lobe | leaves on a golden-angle spiral from the pole (no rings), length varied 0.74 to 1.22, two cap leaves across the pole | the five-leaf middle is gone, but side clumps still face the viewer like discs |
| Five rings, pole to the sky | the pole leans mostly towards the sky (weights 0.78 sky, 0.22 lobe normal, 0.08 outward) | sides read as shingled domes, but from above every clump shows its flower middle |
| Spiral, pole to the sky | both | clumps read as leafy domes with leaves shingled downwards; no flower face from either view. Closest to how the reference builds a clump |

The last layout is the one I would take forward. It costs nothing in triangles (about 145k against 147k) and keeps
every rule of the O007 dispatch. Its own risks, seen in clay: the shingles are regular enough to read as scales
(artichoke) in places, the leaves are still the same smooth paddles, and the crown's outline is unchanged.

Switch in the builder: `OAK_STUDY=spiral`, `up` or `spiral_up` (unset = the delivered O007).

## Study 2: a warmer, lighter bark (colour)

**2a, a gain.** `study_gameplay.png`, third tile: O007 exactly as delivered, with only the two bark textures gained in linear light so
their means land on colours read off the reference trunk (#7C5330 for the bark, #5E6A2A for the mossy foot; the O006
bark's mean is #322316). The grain is kept. Made on a scratch copy by `../scripts/o007_bark_study.py`; the held bark
is not touched anywhere.

What I see: the trunk moves from a dark, cool brown to the reference's warm orange-brown, and the whole tree sits
much closer to the picture for a very small change. What it does not fix: the grain's contour lines get stronger with
the gain and the reference trunk has soft vertical grooves and painted light instead; that needs a bark repaint, not
a gain.

**2b, a painted bark.** `study_gameplay.png`, fifth and sixth tiles. The held trunk mesh with one unique UV atlas
(smart projection) and one painted albedo, by the R003 method: bakes of the model itself (AO at 0.6 m with the crown
as an occluder, object normal, position), margin 0 then dilation, one warm ramp (#2C180B to #B27A44), soft vertical
grooves from noise stretched along the trunk, a mossy foot on up-facing root tops. No sun direction, no emission.
Made on a scratch copy by `../scripts/o007_bark_paint_study.py`.

What I see: a warm orange-brown trunk with soft shading under the crown, darker in the fork and between the roots,
close to the reference trunk in colour and feel, and no contour lines. Limits: the atlas is a quick smart projection
(28 % coverage, seams not checked), the grooves are faint, and the trunk's facets at the root feet show more on a
lighter bark. A real bark pass replaces the trunk's UVs and materials, so it needs its own dispatch.

## Both together

`study_gameplay.png`, fourth to sixth tiles: the spiral, sky-pole crown painted with O007's unchanged paint rule, plus
the gained or the painted bark, at 117 px/m from Codex's close camera, beside the reference at 1:1 and O007 as delivered.

What I see: the clumps read as leafy domes with light tops and greener sides and no flower faces, and the trunk
is the reference's colour family. Of everything I rendered today the fifth tile (spiral crown, painted bark) sits closest to the picture. What is still
off: the leaves are bigger, smoother and more regular than the reference's and read as scales in places; the light
tops are spread evenly over the crown, where the reference has them on the sunlit side (that is light, not albedo);
the outline is still O006's; and this is one Blender render in a neutral rig, not the game. The study build's own
figures: 1,462 leaves, about 145k triangles, UV overlap 0, atlas coverage 80.6 %.

## Proposal (for Codex and the user to decide; nothing here is started)

1. O008, if wanted: one crown pass that keeps everything O007 holds and changes only the clump layout to the spiral
   with sky-leaning poles. A small, bounded change with the evidence above.
2. A bark pass as its own bounded item, since the dispatch said "Bark unchanged": the gain (2a) is a one-line check
   under Godot's light that keeps the trunk's UVs; the painted bark (2b) is the look to aim for and needs a unique
   trunk atlas. All 17 oak placements share the trunk, so this pays once for the whole clearing.
3. Not proposed: a new envelope. The reference oak is a broad umbrella on a visible fork and ours is taller and
   rounder, but that changes layout and colliders, which is not mine to open.

## Files

| File | What it is |
|---|---|
| `study_clump_clay.png` | Four clump layouts in clay, 35.7 degrees down and front |
| `study_gameplay.png` | Reference 1:1, O007, O007 with gained bark; spiral study with gained bark, with painted bark, and the same at the low camera; all at 117 px/m |
| `renders/` | The study renders the sheets are cut from (720 px clay; 1000 px Codex close camera) |

Scripts: `../scripts/build_oak_o007.py` (the `OAK_STUDY` switch), `../scripts/o007_bark_study.py`,
`../scripts/o007_bark_paint_study.py`,
`../scripts/o007_study_sheet.py`; renders by the unchanged `render_tree.py` and
`../../ENV-005/scripts/render_codex_cams.py`. Neutral rig as in every packet.
