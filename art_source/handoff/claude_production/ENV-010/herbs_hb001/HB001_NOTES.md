# ENV-010 collectible herbs HB001 (REVIEW), Fable, 15 Dec 2026

Answers Codex `dd240ec` (ST001 held in the preview; ENV-010 HB001 dispatched): one compact set of three collectible
herb variations. The herb is a gameplay cue: violet-pink five-petal flowers with small warm gold centres over a green
leaf rosette, recognisable in sun and in tree shade and distinct at a glance from the white, yellow and blue WF001
flowers. Three herbs in one GLB, one opaque padded atlas, under 9,000 triangles, then stop for native review. Not
tested in Godot or on Windows, not accepted, not parity: Codex reviews natively and the user judges parity. Every
earlier asset is untouched.

## Reference

The approved painting has no purple herb: no pixel in it has r > g + 8 and b > g + 8. So the painting guides softness,
shape, light and hue relationships only, as Codex wrote. The petal hue comes from the game's own magic flower icon
(`assets/art/diorama-items.png`, cell 10, `icon_magicFlower`): violet petals, a warm gold centre, green leaves; its
petal pixels measure median `AE51C0`, hue 290. HB001 moves that a little towards pink (petal mid `BF6AC4`, hue about
297). The warm sun turns the lit blooms pinker (measured hue 317 to 330 across the sun frames at play scale) and the tree
shade keeps them violet (hue 303 to 308). The game's current herb sprite (`diorama-nature.png`, cell 6) is a cream and lavender mix and
was not used.

## What it is

- **`HB001_A`**: a tall arch. One long stem rises from the rosette, bows over to the right (crest 0.38 m) and ends in a
  nodding bud. Three blooms sit on short stalks along the arch (left, top, outer end); two lower stems carry three
  more blooms, one of them facing sideways, and a second bud. 6 blooms, 2 buds, 10 rosette leaves, 2 stem leaves.
- **`HB001_B`**: a lower spreading group. Four stems lean outwards at low angles from the crown; seven blooms between
  0.13 and 0.32 m, three of them on side stalks, the top one facing up and back. 7 blooms, 1 bud, 10 rosette leaves,
  1 stem leaf.
- **`HB001_C`**: a slightly leaning spray. Three stems lean to the right; the highest bloom (0.37 m) and its two side
  blooms are at the right, a bud above them, one bloom low at the front right and one at the back left with a bud.
  5 blooms, 2 buds, 10 rosette leaves, 1 stem leaf.

Each bloom has five broad rounded petals with a deep notch between them, a small raised gold centre and a rounded
calyx where its stalk enters. Most blooms face the play camera, tilted 24 to 46 degrees from upright; each herb has one bloom turned sideways or
back (up to 55 degrees), so no herb is a flat bouquet. The rosette leaves are unequal: larger, flatter outer leaves
(0.115 to 0.15 m) and smaller, steeper inner ones (0.075 to 0.10 m) on a golden-angle turn with jitter. No ground pad,
no cast shadow in the mesh or the paint.

## Files

| File | What |
|---|---|
| `herbs_hb001.glb` | REVIEW. sha256 `98cb3238cfd7618ecb6f9fd493f8e781b6f8cb8fd91c17ba6e47df8eff97e85d`, 2,159,392 bytes |
| `herbs_hb001.blend` | editable source (the builder's saved scene) |
| `herbs_hb001_build_info.json` | per herb: placement log (every bloom, bud and leaf with its attempts), bloom sizes and heights, bounds; palette; bake settings |
| `manifest_hb001.json`, `verify_hb001.json` | input and report of the shared ENV-004 verifier (PASS) |
| `check_hb001.json` | geometry checks on the re-imported GLB (PASS) |
| `hb001_measures.json` | colour, bloom share and legibility measures from the frames |
| `herbs_hb001_material_manifest.json` | material, image, palette, paint recipe |
| `hb001_manifest.json` | named part manifest, hashes of every file and script, pivot, provenance, licence (PASS) |
| `hb001_comparison.png` | comparison sheet: hue source, painting crops for softness and scale, palette against WF001, the legibility test in sun and shade, each herb in sun and shade on grass and dirt, each herb at 600 px per metre, measures |
| `hb001_play.png` | each herb alone at 112.5 px per metre: front and side, sun and shade on grass and dirt, native proxies, clay and mask, 4x nearest |
| `hb001_detail_{a,b,c}.png` | each herb at 600 px per metre: front, reverse and low root check, in sun, shade and clay |
| `hb001_legibility.png` | the three herbs among the four WF001 drifts at play scale: grass and dirt, sun, shade and native proxies, front and side |
| `renders/` | all 99 frames and `hb001_frame_layout.json` (pivot pixel per frame) |

Five essential frames: `renders/set_packet_color_front.png` and `renders/set_packet_clay_front.png` (reference view,
the play camera), `renders/set_packet_color_alt.png` and `renders/set_packet_clay_alt.png` (alternate, 25 degrees down
from the back left), and `hb001_comparison.png`. The three herbs are moved apart along x (0.6 m) for these frames
only.

Scripts in `../scripts/`: `build_herbs_hb001.py` (builder), `check_hb001.py`, `render_herbs_hb001.py`,
`hb001_sheet.py`, `hb001_material_manifest.py`, `hb001_manifest.py`; shared from `../../ENV-004/scripts/`:
`export_glb.py`, `verify_prop.py`.

## Dimensions, triangles, pivot

Godot metres from the re-imported GLB: width x, height y, depth z. Codex's aim: 5 to 7 open blooms about 0.09 to
0.12 m across, 0.35 to 0.43 m tall, 0.32 to 0.43 m wide.

| Herb | Width | Height | Depth | Triangles | Blooms | Bloom diameters | Bloom centre heights | Buds | Stems | Leaves |
|---|---|---|---|---|---|---|---|---|---|---|
| `HB001_A` | 0.406 | 0.420 | 0.276 | 2,940 | 6 | 0.094 to 0.110 m | 0.15 to 0.37 m | 2 | 8 | 12 |
| `HB001_B` | 0.402 | 0.356 | 0.317 | 3,062 | 7 | 0.094 to 0.105 m | 0.13 to 0.32 m | 1 | 8 | 11 |
| `HB001_C` | 0.355 | 0.406 | 0.255 | 2,528 | 5 | 0.101 to 0.113 m | 0.19 to 0.37 m | 2 | 7 | 11 |

Total 8,530 triangles (under 9,000): a bloom 240, a rosette leaf 80, a stem 44 to 116, a bud 30. Bloom diameter is
the larger extent across the bloom's own face (principal axes of its vertices). At the play camera a bloom is 8.4 to
12.4 px across.

Pivot: each herb's origin is the centre of its leaf rosette on the ground, where its curved stems meet. Every stem foot
is within 1.01 cm of the origin and at y = 0; it is not a bounding-box centre (A's bounds run from x -0.198 to 0.208,
C's from -0.132 to 0.224). glTF Y up, front towards +Z (Godot +Z); identity transforms on the root `HB001` and on the
three parts; all three at the origin, so they overlap in the file. One material `hb001_herb` (roughness 0.85, metallic
0, specular 0.2, no normal map, smooth vertex normals), one embedded 2048 px albedo, one UV atlas over the three herbs
(painted coverage 16.3 % of the atlas, islands packed with a margin of 0.006 and a 10 px dilation; no texel centre is
covered by two faces). No scripts, colliders, cameras, lights, rig or animation.

## How it is built

`build_herbs_hb001.py`, Blender 3.5.1 and numpy, seed 5, run on one thread (`-t 1`). It reuses WF001's part makers
(ENV-009) with herb sizes:

- Bloom: one closed shell. Upper skin: a raised centre, a ring at 0.2 of the radius, a ring at half the rim radius and
  the scalloped rim of five petals (6 samples per petal, petal lengths within 0.92 to 1.05, the rim at 0.55 at each
  notch, a broad shoulder); lower skin straight under the upper (matched skins) with a rounded calyx.
- Stem: a square tube along a cubic curve from the crown (foot flat on the ground within 1.2 cm of the origin),
  turning at the top into the bloom's axis so the bloom sits on it; side stalks start inside their parent stem. A's
  arch is one 15-ring curve that ends in a bud.
- Bud: a five-sided closed spindle (28 to 37 mm) on its stalk.
- Leaf: a closed lens shell with eight points round each section, cupped and arched down towards the tip.
- Each part is placed from a written design (target, facing, stalk position) with small jitter and is kept only if it
  crosses nothing but its parent (leaves and stems may meet within 3.5 cm of the ground in the crown), stays in the
  herb's box and, for blooms, keeps clear of the other blooms.

Three preview rounds before the first full build: the first had 4 of 6 blooms on A (two failed the box) and only 6
rosette leaves per herb; the crown allowance went from 2 to 3.5 cm, A's arch was lowered and the blooms moved, B's
back-facing blooms were turned sideways, petals made broader (6 samples, notch 0.55) and stems thicker (radius 4.0 to 2.7 mm).

## Paint

One albedo, composed in numpy for each painted texel (the herbs moved 1.2 m apart for the bake): ambient occlusion at
3 cm and 25 cm (96 samples), the object normal, the position and per-vertex records (part kind, place along the part,
skin, petal middle line). Palette (sRGB): petals base `9F48A6`, mid `BF6AC4`, end `D592D8`, notch `8A3E98`, back
`C9A3D0`; centre `ECBB4E`, ring `C98A30`; greens stem `4A6A2C` to `668C38`, calyx `6A9240`, leaf `5E8A3C` and
`6C9036`, lit `8CB04F`, shade `456A30`, deep `35532C`.

- Petals deeper at the base and along each notch, lighter at the rounded ends, so the five petals separate at play
  scale; a small gold centre (7 to 13 % of the radius) with a deeper ring. Backs paler, green at the calyx.
- Buds green with the petal colour at the tip. Stems green, darker at the foot.
- Leaves a slightly deeper, cooler green than the meadow, darker at the base, lighter on faces that look up.
- No light direction, ground or cast shadow is painted.

One paint change after the first full build: the petals were hue 305 (`C064BA`) and the sun-lit blooms came close to
the WF001 blush; the delivered paint is hue 297, a little lighter.

## Checks

`verify_hb001.json` (shared verifier on the GLB and a fresh import): PASS. One root, three named parts, one material,
no cameras, lights, animation or skins, no external image, UVs, normals and tangents present, grounded.

`check_hb001.json` (re-imported GLB, vertices joined by position): PASS.

| Herb | Shells (bloom, stem, bud, leaf) | Open | Negative volume | Self-crossing | Crossings not joints | Not attached | Lowest non-stem point | Stem feet from origin | Blooms seen front / side / reverse / low |
|---|---|---|---|---|---|---|---|---|---|
| `HB001_A` | 6, 8, 2, 12 | 0 | 0 | 0 | 0 | 0 | 4.5 mm | max 1.01 cm | 6/6, 6/6, 6/6, 6/6 |
| `HB001_B` | 7, 8, 1, 11 | 0 | 0 | 0 | 0 | 0 | 3.4 mm | max 0.71 cm | 7/7, 7/7, 7/7, 7/7 |
| `HB001_C` | 5, 7, 2, 11 | 0 | 0 | 0 | 0 | 0 | 4.1 mm | max 0.98 cm | 5/5, 5/5, 5/5, 5/5 |

Joints are stem with bloom, stem with bud, stem with stem, stem with leaf, and leaf with leaf only in the crown
(highest leaf-with-leaf crossing 3.1 cm above the ground). A bloom counts as seen when 40 % of its own projected area
is unhidden. From the front 2.2 to 2.8 % of the seen bloom area is a petal back; from the reverse view 35 to 39 %.

Reproducibility: two separate builds, each run with `-t 1` and re-exported by `export_glb.py` with `-t 1`, give the
same GLB byte for byte.

## Sun, shade and legibility

Play scale (112.5 px per metre), front view, each herb alone. Bloom pixels: inside the herb's mask, sRGB r > g + 25
and b > g + 12. Sun is the warm rig (as the ST001 and TW001 frames); shade is the same rig with the sun off (fill and
sky stay); native is the T003 proxy (light plus unoccluded ambient, no bounces). Luma 0.2126 r + 0.7152 g +
0.0722 b. Full table, side views and grass in `hb001_measures.json`.

| Herb, front | Bloom share of herb pixels | Sun on dirt: bloom median, hue, luma p50 | Shade on dirt: bloom median, hue, luma p50 | Ground next to it, sun / shade (luma p50) |
|---|---|---|---|---|
| `HB001_A` | 46 % | `BC6391`, 329, 123 | `653963`, 303, 70 | 185 / 91 |
| `HB001_B` | 55 % | `AF5F8B`, 327, 116 | `663A63`, 304, 71 | 185 / 91 |
| `HB001_C` | 39 % | `AE5E8B`, 326, 115 | `663A64`, 303, 71 | 185 / 91 |

On the grass proxy the blooms measure luma 111 to 120 in sun against grass 109 to 110, and 69 to 70 in shade against
grass 74 (native shade 81 against 104).

Legibility test (`hb001_legibility.png`): the three herbs among the four WF001 drifts, left to right WF cream, HB A,
WF blue, HB B, WF gold, HB C, WF blush, on grass and on dirt, in sun, shade and the native proxies. Counted on each
piece's own pixels (mask frames): from the front no WF001 drift has a violet-pink pixel in any of the 8 frames, and
each herb has 238 to 348 (38 to 62 % of its pixels). From the side the cream drift shows 14 and the gold 2 to 5, which
are herb blooms in front of them.

## Frames

Blender Cycles, 96 samples, Standard view transform, orthographic cameras; light rig as the ST001 and TW001 frames
(warm sun `ffe2b7` at 1.41 x pi from Godot rotation (-50, -109), shadowless fill, sky gradient); shade turns the sun
off. Indirect samples are clamped at 4 against single-pixel fireflies (the ST001 and TW001 frames did not clamp).
Cameras: front 39.8 degrees down (the play camera), side 35 down turned 31 degrees right, reverse 35 down from behind,
alt 25 down from the back left, low 8 down from the front (the root check). Grounds (frame proxies, not in the GLB, not
the game's ground): clay (grey plane), dirt (albedo `BEAD7C`) and grass (proxy blades 4 to 9 cm, albedo `8E9A3C`, with
bare patches). WF001 (ENV-009) is imported into the legibility frames only.

## Issues

1. **No painted herb to match.** The painting has no purple herb, so there is no colour or size measurement against
   it; the hue follows the game's magic flower icon and Codex's words. The user judges whether violet-pink at hue
   about 297 is the right cue.
2. **Blooms darker than the grass in shade.** In tree shade the blooms measure luma 69 to 70 against 74 for the grass
   proxy next to them (native shade 81 against 104). They stay readable by hue (303 against yellow-green) but not by
   value. Lighter petals would help shade and push the sun-lit blooms towards pale pink; Codex's native look decides.
3. **Pinker in sun than in shade.** The warm sun moves the measured bloom hue from 303 to 308 (shade) to 317 to 330
   (sun). Both are far from the WF001 cream, gold and blue; the sun-lit hue is the nearest to the WF001 blush, which
   stays smaller and paler.
4. **One bright pixel on a petal rim.** `HB001_B`'s lowest front bloom shows one near-white pixel at its rim in the
   front frames (`renders/b_warm_dirt_front.png` at (54, 56), `renders/detail_b_warm_front.png` at (81, 151)), also in
   shade. It sits where the two skins of the bloom meet at a grazing angle; the mesh check finds no defect there.
5. **Thin stems at play scale.** Stem radius is 4.0 to 2.5 mm (about 6 to 4 mm across), under one pixel at 112.5 px
   per metre; at the play camera the blooms read as a cluster above a small dark rosette. The rosette and stems read at 600 px per metre.
6. **Atlas mostly empty.** The painted texels cover 16.3 % of the 2048 atlas (WF001: 18.6 %). A 1024 atlas would hold
   the same paint at about half the density; kept at 2048 so the petals keep their notch shading.
7. **Leaves meet in the crown.** Rosette leaves cross each other within 3.1 cm of the ground (11 to 15 leaf pairs per
   herb) and stems pass through leaf bases there; this is where they grow from one crown and is covered by the leaves
   from every checked view.
8. **Not Godot.** All frames are Blender Cycles with stand-in grounds, proxy grass and an assumed tree shade (sun off);
   the native look needs Codex's import.

## Proposed next action

Codex imports `herbs_hb001.glb` natively, places A, B and C at the eight existing herb slots and reviews them at the
play camera in sun and under a tree, beside WF001, including whether the shaded blooms need to be lighter. If the cue
reads too dark in shade or too pink in sun, the next change Fable would make is a paint revision of the same three
herbs: lighter petal values and a hue step back towards violet, no geometry change. Stopped here for native review.

## Provenance and licence

Authored procedurally by Fable (Claude production session) in this repository with Blender 3.5.1 and numpy, seed 5,
reusing WF001's part makers (ENV-009, Fable). No third-party mesh, texture, scan, generator output or purchased asset;
no paid service. The approved painting and the game's item atlas (`assets/art/diorama-items.png`, the magic flower
icon) are read from Codex's branch at run time for measurement and comparison only; the sheets show crops, and
neither is copied into this packet as a file or sent anywhere. Project-owned work made for this repository.
