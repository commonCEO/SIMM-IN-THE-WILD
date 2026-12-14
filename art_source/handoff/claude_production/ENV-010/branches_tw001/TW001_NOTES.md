# ENV-010 fallen branches TW001 (REVIEW), Fable, 14 Dec 2026

Answers Codex `3dd1de4` (WF001 kept in the preview; ENV-010 TW001 dispatched): one small modular wood pickup set after
the fallen wood in the approved painting near (580, 700), (1180, 882) and (1020, 964). Three weathered twigs in one
GLB, one shared opaque material, under 6,000 triangles, then stop for native review. Not tested in Godot or on
Windows, not accepted, not parity: Codex reviews natively and the user judges parity.

## What it is

- **`TW001_A`**: a stout crooked twig. One fork leaves at 58 % of the shaft towards the front right, a short
  broken stub rises at the back near the thick end, a pale break closes the thick end, two knots.
- **`TW001_B`**: a longer, thinner twig with an S bend. A long fork leaves at 34 % towards the back and a short one at
  68 % towards the front, so the two forks are on opposite sides at different lengths; a pale break at the thin end,
  three knots.
- **`TW001_C`**: a twig with an elbow. A fork leaves the elbow pointing back towards the thick end, a short blunt sprig
  rises at the front at 76 %, a pale break at the thin end, two knots.

Each piece is bare wood: warm brown, crooked in plan, tapering from about 7 cm to 4 to 5 cm across, with soft
lengthwise bark ridges, dark knots and a pale break with an irregular toothed edge. No leaves, no sawn ends, no pile,
no ground pad, no cast shadow in the mesh or the paint.

## Files

| File | What |
|---|---|
| `branches_tw001.glb` | REVIEW. sha256 `a01ed085df5f737896194cd1d8467fbdfeff36ff2c658f0b1248ad386f10f91d`, 749,204 bytes |
| `branches_tw001.blend` | editable source (the builder's saved scene) |
| `branches_tw001_build_info.json` | per piece: branches (kind, length, radii, ends, place on the parent, knots, centre line and radius), palette, bake settings |
| `manifest_tw001.json`, `verify_tw001.json` | input and report of the shared ENV-004 verifier (PASS) |
| `check_tw001.json` | geometry checks on the re-imported GLB (PASS) |
| `tw001_measures.json` | colour and luma measures, painting and frames |
| `branches_tw001_material_manifest.json` | material, image, palette, paint recipe |
| `tw001_manifest.json` | named part manifest, hashes of every file and script, pivot, provenance, licence (PASS) |
| `tw001_comparison.png` | comparison sheet: painting crops and each piece alone at the same scale (4x), the three together on dirt and in grass, each piece at 600 px per metre, measures |
| `tw001_play.png` | each piece alone at 112.5 px per metre: front, side and low views, warm, native warm, clay and mask, 4x nearest |
| `tw001_detail_{a,b,c}.png` | each piece at 600 px per metre: front, reverse and low views, warm and clay |
| `tw001_grounds.png` | the three together on clay, dirt and grass proxies at 112.5 px per metre, three views, with the painting crops |
| `renders/` | all 76 frames and `tw001_frame_layout.json` (pivot pixel per frame) |

Five essential frames: `renders/set_packet_color_front.png` and `renders/set_packet_clay_front.png` (reference view,
the play camera), `renders/set_packet_color_alt.png` and `renders/set_packet_clay_alt.png` (alternate, 25 degrees down
from the back left), and `tw001_comparison.png`. The three pieces are moved apart along x (0.75 m) for these frames
only.

Scripts in `../scripts/`: `build_branches_tw001.py` (builder), `check_tw001.py`, `render_branches_tw001.py`,
`tw001_sheet.py`, `tw001_material_manifest.py`, `tw001_manifest.py`; shared from `../../ENV-004/scripts/`:
`export_glb.py`, `verify_prop.py`.

## Dimensions, triangles, pivot

Godot metres from the re-imported GLB: width x (the long side), height y, depth z. Codex's range: 0.54 to 0.63 m
wide, 0.07 to 0.12 m tall, 0.18 to 0.33 m deep, main shaft about 5 to 9 px thick at 112.5 px per metre.

| Piece | Width | Height | Depth | Triangles | Shaft across (thick to thin end) | Shaft px, front: min / median / max | Shaft px, side |
|---|---|---|---|---|---|---|---|
| `TW001_A` | 0.603 | 0.079 | 0.290 | 1,900 | 7.2 to 4.7 cm | 3.88 / 6.55 / 7.88 | 5.23 / 6.61 / 7.88 |
| `TW001_B` | 0.606 | 0.073 | 0.220 | 1,900 | 6.8 to 4.1 cm | 5.12 / 6.64 / 7.43 | 5.12 / 6.61 / 7.82 |
| `TW001_C` | 0.611 | 0.094 | 0.284 | 1,898 | 7.2 to 4.3 cm | 5.01 / 7.48 / 8.10 | 5.01 / 7.00 / 8.10 |

Total 5,698 triangles (under 6,000). Shaft px is the visible thickness across the shaft from the camera at each
recorded centre sample, leaving out samples within 4 cm of a fork or knot (`check_tw001.py`). Each piece's pivot is
the centre of its own horizontal bounds on the ground (bounds centred on the origin within 0.5 mm, lowest point at
y = 0); glTF Y up, front towards +Z (Godot +Z), long side along x; identity transforms on the root `TW001` and on the
three parts; all three at the origin, so they overlap in the file as asked. One material `tw001_branches` (roughness
0.9, metallic 0, specular 0.15, no normal map, smooth vertex normals), one embedded 1024 px albedo, one UV atlas over
the three pieces (painted coverage 26.3 % of the atlas, islands packed with a margin of 0.006 of the atlas and an 8 px
dilation; at 1024 px one texel centre is covered by two faces). No scripts, colliders, cameras, lights, rig or animation.

## How it is built

`build_branches_tw001.py`, Blender 3.5.1 and numpy, seed 5, run on one thread (`-t 1`):

- Every branch is a centre line, a Catmull-Rom curve through four to six points, crooked in plan, with a radius that
  tapers and swells a little along it (noise of 10 %). Forks, the stub and the sprig leave their parent at a set place
  along it, with their own bend and taper.
- The surface is a distance field: the union of round cones between consecutive centre samples. Forks join their
  parent by a smooth minimum of 12 mm, the stub and the sprig by 8 mm and knots (small spheres sunk into the bark) by
  7 mm, so every joint is a fillet and each piece is one closed surface. A broken end is the branch cut by an irregular
  plane (three splinter teeth and noise) with a 3 mm soft edge; other ends are round.
- The field is sampled on a 2.5 mm grid and turned into triangles by marching tetrahedra, oriented by the field
  gradient, welded, smoothed twice lightly and reduced by Blender's collapse decimation to about 1,900 triangles per
  piece.
- Resting: each centre line sits at its radius above the ground plus a small lift that is zero at the support points
  along the shaft and at every fork tip, so each piece lies on several separate points. After meshing the piece is
  moved so its lowest point is at z = 0 and its horizontal bounds centre on 0.

## Paint

One albedo, composed in numpy from bakes (the pieces moved 1.2 m apart for the bake): ambient occlusion at 3 cm and
25 cm (96 samples), the object normal, the position and per-vertex records of the branch (place along it, direction,
kind, outside of a bend, piece). Palette (sRGB): mid `9A6E38`, light `CFA262`, dark `64401F`, groove `5A3A1E`, deep
`4A3018`, knot `3A2412`, knot ring `7A5430`, break `D9BE86`, break rim `8A6034`, tip `BE9658`.

- Bark: the mid colour, each branch varied in value by up to 8 %, a broad soft noise (6 per metre) of 20 %.
- Lighter on faces that look up and on the outside of bends (towards light, at most 80 %); darker on faces that look
  down (35 % towards dark).
- Ridges: noise stretched along the branch (120 and 260 per metre), grooves 45 % towards groove and ridge tops 18 %
  towards light. Round tips slightly lighter.
- Knots: a dark core with a lighter ring. Breaks: the pale break colour with faint growth rings and a darker rim.
- Soft local depth up to 45 % towards deep where both occlusion bakes are low. No light direction or cast shadow is
  painted.

The first paint read redder and flatter than the painting's wood (median `A46C34`, luma p5 77 and p95 150 in the
native warm front frame), so the light colour was made more yellow and stronger on the tops and the underside darker
before this build.

## Checks

`verify_tw001.json` (shared verifier on the GLB and a fresh import): PASS. One root, three named parts, one material,
no cameras, lights, animation or skins, no external image, UVs, normals and tangents present, grounded.

`check_tw001.json` (re-imported GLB, vertices joined by position): PASS.

| Piece | Shells | Open edges | Volume | Self-crossing pairs | Lowest point | Supports (gap between nearest two) | Fork lowest surface | Crease angle p99 / max |
|---|---|---|---|---|---|---|---|---|
| `TW001_A` | 1 | 0 | 1,916 cm3 | 0 | 0.0 mm | 3 (9.7 cm) | -0.1 mm | 54 / 117 degrees |
| `TW001_B` | 1 | 0 | 1,704 cm3 | 0 | 0.0 mm | 4 (10.4 cm) | -0.1 and 0.1 mm | 44 / 95 degrees |
| `TW001_C` | 1 | 0 | 1,846 cm3 | 0 | 0.0 mm | 4 (10.1 cm) | 0.2 mm | 44 / 111 degrees |

A support is a group of vertices within 3 mm of the ground, with groups closer than 4 cm counted as one. A fork fails
as buried below -1 mm and as floating at 15 mm or more (the fork figures are centre height minus radius from the build
record; the mesh's lowest point is at 0). The stub on A and the sprig on C rise on purpose: their lowest surface is
26 mm and 23 mm above the ground, their tops 77 mm and 91 mm.

Reproducibility: two separate builds, each run with `-t 1` and re-exported by `export_glb.py` with `-t 1`, give the
same GLB byte for byte. Earlier builds with 4 threads matched in three runs out of four; the fourth differed in one
albedo texel by one 8-bit level, and the decimated mesh also changes with the thread count, so the builder now runs on
one thread. The low frames (6 degrees down) show each
piece resting along its length with its forks down.

## Colour against the painting

Play scale (112.5 px per metre). Painting: wood pixels by colour inside boxes round Codex's three points (the
selection is in `tw001_measures.json`). Frames: the pixels the mask frame marks as wood, each piece alone on the dirt
proxy. Native warm is the T003 native proxy (warm sun with shadows plus unoccluded ambient, no bounces), the nearest
stand-in for Godot without SSAO. Luma 0.2126 r + 0.7152 g + 0.0722 b.

| Source | Pixels | Luma p5 / p25 / p50 / p75 / p95 | Median colour |
|---|---|---|---|
| painting wood, middle (x 1100 to 1260, y 830 to 920) | 3,160 | 57.6 / 80.7 / 111.2 / 148.8 / 167.3 | `926B38` |
| painting wood, low (x 950 to 1105, y 905 to 1015) | 2,173 | 57.6 / 79.1 / 121.8 / 157.9 / 168.1 | `A57332` |
| painting wood, left (x 525 to 640, y 655 to 740; includes soil and shadow) | 7,288 | 73.2 / 125.8 / 135.6 / 148.4 / 162.0 | `A5854E` |
| `TW001_A`, front, native warm | 520 | 80.6 / 100.4 / 128.4 / 146.1 / 162.1 | `AE7A3C` |
| `TW001_B`, front, native warm | 513 | 80.4 / 96.7 / 122.3 / 143.2 / 160.6 | `A47439` |
| `TW001_C`, front, native warm | 481 | 82.3 / 97.1 / 128.7 / 148.6 / 166.5 | `AE7A3B` |
| `TW001_A`, front, warm | 520 | 82.7 / 102.2 / 127.8 / 143.7 / 160.1 | `AE783B` |
| `TW001_B`, front, warm | 513 | 77.0 / 99.9 / 121.9 / 141.1 / 157.9 | `A87338` |
| `TW001_C`, front, warm | 481 | 84.7 / 102.6 / 128.4 / 145.1 / 162.1 | `B17A3A` |
| painting soil, middle and low | 10,468 and 7,805 | median 188.0 and 185.1 | `DFB97D`, `D5BC5E` |
| dirt proxy round the three, front, native warm | | | `DFBB73` |

## Size against the painting

At the same magnification (rows 1 and 2 of `tw001_comparison.png`), the painted wood is larger than TW001. The
selected wood pixels in the middle and low boxes span 122 and 124 px along their long axis (the selection can include
some shadow), and the painted shafts look about 10 px thick. Each TW001 piece spans 68 px in the front frame at 112.5
px per metre, with a shaft median of 6.6 to 7.5 px. TW001 follows Codex's range (0.54 to 0.63 m, 5 to 9 px). The
painting is in perspective and these boxes are in its lower half, nearer its camera, so the painting's scale there
may be more than 112.5 px per metre; Fable has not measured it.

## Frames

Blender Cycles, 96 samples, Standard view transform, orthographic cameras; light rig as the WF001 frames (warm sun
`ffe2b7` at 1.41 x pi from Godot rotation (-50, -109), shadowless fill, sky gradient). Cameras: front 39.8 degrees
down (the play camera), side 35 down turned 31 degrees right, low 6 down from the front, reverse 35 down from behind,
alt 25 down from the back left. Grounds (frame proxies, not in the GLB, not the game's ground): clay (grey plane,
pieces in grey clay), dirt (albedo `BEAD7C`, which renders near the painting's soil in the warm light) and grass (the
dirt under proxy blades 4 to 9 cm, albedo `8E9A3C`, with three bare patches). The three pieces are scattered for the
trio frames (A at x -0.70, B at 0.02 forward, C at 0.72 turned 168 degrees) and in a row 0.75 m apart for the set
frames.

## Issues

1. **Smaller than the painted wood.** See "Size against the painting": about 68 px long and 6 to 7.5 px thick
   against about 120 px and 10 px in the painting's middle and low boxes. The piece sizes follow Codex's range.
2. **Darkest wood lighter than the painting.** The darkest 5 % of the model's wood pixels are at luma 80 to 82
   against 58 in the painting's middle and low wood, where the painted twigs have dark undersides and shade lines.
   The medians are close in hue; the model's median is a little lighter (luma 122 to 129 against 111 and 122).
3. **Upright stub and sprig.** The stub on A and the sprig on C rise 23 to 91 mm above the ground. From the front and
   reverse cameras each reads as a short upright peg, so two of the three pieces have an upright nub.
4. **One thin shaft sample.** On A one of eight front samples measures 3.88 px; the others are 5.2 to 7.9 px. From
   the side all are 5.2 px or more.
5. **Sharp edges after decimation.** At 1,900 triangles per piece the largest angle between neighbouring faces is 117
   degrees on A, 95 on B and 111 on C (99th percentile 54, 44 and 44). Where these edges are has not been mapped; the
   600 px per metre frames show smooth shading.
6. **Forks in grass.** In the grass frames the proxy blades (4 to 9 cm) cover the thin fork tips; the shafts stay
   readable. The painting's low twig lies on short grass.
7. **Painting boxes.** The three boxes are Fable's, round Codex's points. The left box catches soil and shadow in the
   same colour range as wood, so its numbers are not wood alone.
8. **One shared texel.** At 1024 px one texel centre of the atlas is covered by two faces, so those two faces share
   one texel of paint.
9. **Not Godot.** All frames are Blender Cycles with stand-in grounds and proxy grass; the native look needs Codex's
   import.

## Proposed next action

Codex imports `branches_tw001.glb` natively, places the three pieces on dirt and at grass edges, and reviews them at
the play camera, including their size against the painted wood. If the painted size is the target, the next change
Fable would make is a rebuild of the same three pieces at that size inside the same triangle budget (a uniform scale
of about 1.6 to 1.8 on placement is a quick native test first). If the stub or the sprig reads as a peg, Fable would
lay it lower.

## Provenance and licence

Authored procedurally by Fable (Claude production session) in this repository with Blender 3.5.1 and numpy. No
external models, textures, scans or generators; no paid service. The approved painting is read from Codex's branch at
run time for measurement and comparison only; it is neither copied into this packet nor sent anywhere. Project-owned
work made for this repository; no third-party assets inside.
