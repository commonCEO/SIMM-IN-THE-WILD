# ENV-009 short meadow grass MG001 (REVIEW), Fable, 16 Dec 2026

Answers Codex `5d70a08` (R006 kept for local review; ENV-009 MG001 dispatched): one compact, reusable set of three
short grass meshes to anchor the painted boulder and soften bare edges round the clearing, after the small olive tufts
touching the rock, the short sunlit grass towards the tent and the broken grassy lip along the bottom of the approved
clearing. Three pieces in one GLB, one shared opaque material, under 6,000 triangles, then stop for native review.
Codex places and shades the set. Not tested in Godot or on Windows, not accepted, not parity: Codex reviews natively
and the user judges parity.

## What it is

- **`MG001_Tuft`**: one soft clump of 81 blades in 10 directional families leaning out from the middle, the outer
  blades drooping, the tallest a little behind the centre. For the boulder's foot.
- **`MG001_Crescent`**: 125 blades in 13 families along an arc that bows to the front (Godot +Z) and is open at the
  back (Godot -Z), so it nests against a prop; tallest at the middle of the arc, short at its ends, with a few low
  blades inside the arc. Towards the middle the families lean along the arc instead of outward.
- **`MG001_Fringe`**: 221 blades. A broken band of 16 families along the back with two gaps, a thinner middle row of
  7 families, then 7 sparse groups of short tips towards the front (Godot +Z) for the sand transition. The band leans
  left or right, not towards the camera.

No flower heads, base disk, embedded ground, ground plane or painted shadow. US001's banks and WF001's flowers are
not used or changed.

## Files

| File | What |
|---|---|
| `meadow_mg001.glb` | REVIEW. sha256 `8435fe99b9533795141767045ce03b4f735f9dd6ccb2d79eed5f8b4faa9761a4`, 450,068 bytes |
| `meadow_mg001.blend` | editable source (the builder's saved scene) |
| `meadow_mg001_build_info.json` | per piece blade and triangle counts, fit factors, bounds; palette and material values |
| `manifest_mg001.json`, `verify_mg001.json` | input and report of the shared ENV-004 verifier (PASS) |
| `check_mg001.json` | 12 geometry and material rules on the re-imported GLB (PASS), with measures |
| `mg001_colour_measures.json` | plant-pixel colour and luma, painting regions and model frames |
| `meadow_mg001_material_manifest.json` | material, image, palette, paint recipe, notes on normals and two sheets |
| `mg001_manifest.json` | named part manifest, size against Codex's, hashes of every file and script, reproducibility, pivot, provenance, licence (PASS) |
| `mg001_sheet_comparison.png` | painting crops on top; the temporary arrangement beside R006 at play scale and close below |
| `mg001_sheet_views.png` | the arrangement in clay and colour from native, comp, reverse and low at 300 px per metre |
| `mg001_sheet_pieces.png` | the three pieces from four directions, and each piece close from the front and from behind |
| `renders/` | all 44 frames and `mg001_frame_layout.json` (pivot pixel of every placed piece per frame) |

Five essential frames: `renders/set_clay_native.png` and `renders/set_color_native.png` (reference view, the play
camera at 112.5 px per metre), `renders/set_clay_comp.png` and `renders/set_color_comp.png` (alternate, 35.7 degrees
down with 12 degrees of yaw), and `mg001_sheet_comparison.png`.

Scripts in `../scripts/`: `build_meadow_mg001.py` (builder), `check_mg001.py`, `render_meadow_mg001.py`,
`mg001_sheet.py`, `mg001_material_manifest.py`, `mg001_manifest.py`, `damage_mg001.py`; shared from
`../../ENV-004/scripts/`: `export_glb.py`, `verify_prop.py`.

## Dimensions, triangles, pivot

Godot metres (width x, height y, depth z), from the re-imported GLB.

| Piece | Size | Codex's size | Triangles | Blades |
|---|---|---|---|---|
| `MG001_Tuft` | 0.20 x 0.13 x 0.19 | about 0.20 wide, 0.10 to 0.14 tall | 1,188 | 81 |
| `MG001_Crescent` | 0.45 x 0.14 x 0.20 | about 0.45 x 0.22 in plan, 0.09 to 0.15 tall | 1,804 | 125 |
| `MG001_Fringe` | 0.75 x 0.095 x 0.29 | about 0.75 x 0.30, 0.05 to 0.11 tall | 2,636 | 221 |

Total 5,628 triangles (limit under 6,000). Each piece's pivot is the centre of its own footprint on the ground (the
middle of its x and z bounds, y = 0); glTF Y up, front towards +Z (Godot +Z); identity transforms on the root
`MG001` and on the three parts; all three at the origin, so they overlap in the file. One material `mg001_grass`
(opaque, single-sided, roughness 0.92, metallic 0, no normal map), one embedded 512 px sRGB albedo. No scripts,
colliders, cameras, lights, rig or animation.

## How it is built

- **Blade.** A tapered strip along a centre line from a root on the ground. It leans 6 to 52 degrees at the root and
  bends further towards the tip, more on long blades; the angle from vertical is capped at 84 degrees and a blade
  whose tip would end below 35 % of its length is relaxed. Each row holds a left edge, a midrib and a right edge; the
  edges stand 15 % of the width off the midrib, a shallow V fold. Width tapers as 1 - t^1.35 to a point. Blades over
  11 cm (before the fit) have three rows and a tip (20 triangles), 4.5 to 11 cm two rows (12), shorter ones one row (4).
- **Two sheets.** Each blade is a front and a back sheet 0.4 mm apart and wound opposite ways, so the material stays
  single-sided and opaque and every blade shows from both sides. The check pairs every sheet with its twin.
- **Shading normals.** 30 % the sheet's own normal and 70 % straight up (at least 0.3 up), so neither side of a blade
  turns dark. Measured on the import: lowest up component 0.82 (Tuft), 0.86 (Crescent), 0.87 (Fringe).
- **Families.** 2 to 13 blades from roots within 1.2 to 3 cm of a family centre share a lean direction, each varied
  in height, lean, bend, width, twist and spacing. Families deep in a piece and low blades take darker, cooler tone
  columns; tall outer blades and the Fringe's front tips the lighter ones.
- **Fit.** Each piece is scaled by one factor across the plan to its width (Tuft 0.75, Crescent 0.88, Fringe 0.97, so
  the lean is kept) and by another on height (1.12, 1.08, 1.16), then centred on its footprint.
- **Seed and repeatability.** Seed 11. Two separate builds and a `-t 1` re-export of the first build's .blend give
  the same GLB (sha256 above).

## Paint

16 tone columns in one 512 px atlas. A blade's UVs run across one column and from root (v = 0) to tip (v = 1). Each
column: root olive, then mid_low at 12 %, mid at 36 %, high at 66 % and the tip, smoothstep between keys, scaled 0.88
to 1.08 in value, with a faint streak along the blade and a 6 % lighter midrib. Palette (sRGB): root `#474619`, root
cool `#3D441D`, mid_low `#767830`, mid `#9A9A40`, mid warm `#A6A03A`, high `#B0B652`, tip `#C2BC50`, tip warm
`#CEC254`. Measured on the embedded image: root row median `44451b`, middle row `a8a847`, tip row `c3bd52`, lightest
tip column `ddd15b`; darkest texel's largest channel 68 of 255. No light direction, cast shadow or occlusion painted.

## Checks

`verify_mg001.json` (shared verifier on the GLB and a fresh import): PASS. One root, three named parts, one material,
no cameras, lights, animation or skins, embedded image, UVs, normals and tangents present, grounded.

`check_mg001.json` (re-imported GLB, Godot axes): PASS on 12 rules.

| Rule | Result |
|---|---|
| parts | root `MG001`, exactly the three named parts, identity transforms |
| budget | 5,628 triangles, limit under 6,000 |
| size | all three inside their windows (see the table above) |
| grounded | lowest point y = 0 on all three, nothing below; footprint centres at (0, 0) |
| rooted | 0 floating sheets of 854 |
| no_base | 0 triangles with all three vertices under 5 mm |
| two_sided | every sheet has a twin; largest vertex gap 0.46 mm; paired face normals opposite (mean dot -1.0) |
| normals | unit length (largest error 0.0); lowest up component 0.82 |
| material | one `mg001_grass`, opaque, not double-sided, metallic 0, roughness 0.92, embedded PNG, no other textures |
| albedo | 0 near-black texels, 0 texels with alpha under 255 |
| crescent_open | middle roots 0.065 m in front of the end roots; 0 % of roots in the mouth behind the middle |
| fringe_sparse | front third 506 roots per square metre against 1,915 in the back third (ratio 0.26) |

`mg001_manifest.json`: PASS (3 named parts, 57 files, 9 scripts). `damage_mg001.py` damaged 12 copies of the packet
(a missing frame, a missing sheet, an unnamed file, two frames with the same bytes, a failed check, a frame at the
wrong size, a layout of another GLB, a duplicate part, a missing part, an extra part, another material, a moved
part); the manifest failed all 12 on the intended rule and wrote no manifest.

Silhouette at 39.8 degrees down, projected area on a 2 mm grid, from the front (the play camera) and from behind:

| Piece | Front | Behind | Front over behind |
|---|---|---|---|
| `MG001_Tuft` | 0.0141 m2 | 0.0122 m2 | 1.16 |
| `MG001_Crescent` | 0.0214 m2 | 0.0328 m2 | 0.65 |
| `MG001_Fringe` | 0.0423 m2 | 0.0398 m2 | 1.06 |

A blade that leans towards the play camera by about 50 degrees lies along the view direction and nearly vanishes.
In the build before this one the Fringe and the Crescent leaned outward and to the front and measured 0.0228 and
0.0186 m2 from the front (0.0595 and 0.0414 from behind); the families were turned to lean sideways and along the
arc, which nearly doubled the Fringe's front area and raised the Crescent's by 15 %.

## Colour against the painting

Plant pixels: g > b + 25 and g >= 0.9 r (the sand, stone and shadows on the sand are out). Luma 0.2126 r + 0.7152 g
+ 0.0722 b. Model: the three pieces alone on the stand-in sand under the approximate warm light.

| Source | Luma p5 / p25 / p50 / p75 / p95 | Median colour |
|---|---|---|
| painting, rock foot tuft (x 1205 to 1245, y 665 to 715) | 76.7 / 147.5 / 175.6 / 196.5 / 225.8 | `C6B444` |
| painting, meadow beside the boulder (x 1340 to 1480, y 740 to 820) | 132.3 / 144.3 / 152.1 / 160.3 / 177.3 | `A39E42` |
| painting, lip (x 640 to 1000, y 840 to 960) | 51.5 / 83.3 / 119.0 / 161.6 / 205.0 | `7B7D32` |
| painting, lip right (x 1000 to 1360, y 820 to 940) | 76.3 / 148.3 / 169.1 / 180.1 / 191.8 | `B7AF48` |
| painting, grass towards the tent, in its shade (x 560 to 800, y 560 to 700) | 43.7 / 65.7 / 82.9 / 100.3 / 140.4 | `57580D` |
| MG001, play scale, native, warm | 82.6 / 113.2 / 135.5 / 157.1 / 172.6 | `988B33` |
| MG001, play scale, comp, warm | 81.4 / 109.4 / 131.0 / 153.2 / 170.8 | `928731` |
| MG001, 600 px per metre, native, warm | 54.1 / 92.5 / 144.4 / 172.6 / 190.7 | `A29536` |

A first palette (mid `#88893A`, high `#A0AA4C`, tip `#B6B04A`) measured median luma 116 at play scale; it was raised
once before delivery to the values above (135.5). The model now sits between the painting's lip (119) and its meadow
(152), below the lit rock-foot tuft (176) and the lip's right half (169).

## Frames

Blender Cycles, 96 samples, Standard view transform, orthographic cameras; the R006 light rig (white sun of strength
pi from Godot rotation (-50, -109) with white ambient 0.5 for clay and colour; the approximate warm set-up with sun
`ffe2b7` at 1.41 x pi, a shadowless fill and a sky gradient for warm). Ground: a stand-in sand albedo `c4a46e`, not
the game's ground material. Temporary arrangement round R006 (not in the GLB, not a placement proposal): a Crescent
in front of the rock with its mouth to the rock, two Tufts at the foot (one turned), a Fringe further out and a
second Crescent behind the left shoulder, each placed by its own origin and turned about the vertical only. Frame
list and pivot pixels in `renders/mg001_frame_layout.json`.

## Iterations before delivery

- First previews used 7 to 11 mm blades, normals 55 % up and a darker palette; at play scale the pieces read as thin
  dark scratches with heavy shadows. Tuft and Crescent blades were widened to 16 to 34 mm (before the fit), the shading normals moved
  to 70 % up and the families made denser.
- With 18 to 27 mm Fringe blades the short blades read as leaves; the Fringe went back to 8 to 17 mm and more blades.
- The colour measure led to one palette raise (above), and the silhouette measure to the sideways lean (above).

## Reproducibility, provenance, licence

Two builds, each writing its GLB directly, and a `-t 1` re-export of the first .blend: all sha256 `8435fe99...61a4`.
Authored procedurally by Fable (Claude production session) in this repository with Blender 3.5.1 and numpy; no
external models, textures, scans or generators; no paid service. The approved painting is read from Codex's branch
at run time for measurement and the comparison sheet only, and is neither copied into this packet nor sent anywhere.
Project-owned work made for this repository; no third-party assets inside. No rig, so `verify_candidate.py` does not
apply.

## Open issues

- Close up, the Tuft reads as a spiky fan of pointed blades (see the close frames), nearer the rigid starburst the
  brief rules out than the painting's soft clump. At play scale it reads as a soft patch.
- Darker than the painting's lit grass: median luma 135.5 at play scale against 176 for the rock-foot tuft and 152 for
  the meadow beside the boulder. The painting has almost no shadow inside its grass; these frames have sun and
  self-shadow.
- The blades cast clear shadows on the sand in these frames, which read as dark marks next to each piece at play
  scale. Whether the grass casts shadows in game is a Godot setting on Codex's side.
- The Crescent from the front shows 65 % of the area it shows from behind (0.0214 against 0.0328 m2).
- The Crescent is 0.20 m deep against Codex's about 0.22, the Fringe 0.29 against about 0.30.
- The bent-up shading normals are in the GLB. A Godot import that recomputes normals would lose them and bring back
  darker undersides.
- Two sheets per blade double the triangle count of each blade; the alternative, a double-sided material, can show a
  dark back face in Godot.
- Cycles frames on a stand-in sand plane, not Godot. The arrangement is for review only.

## Proposed next action

Codex's native review with the set placed and shaded in its own scene. If the Tuft reads too spiky in Godot, Fable
would shorten and soften its outer blades (fewer points, more droop, rounder clump outline); if the grass reads dark,
one more lift of the mid and tip columns towards the rock-foot tuft's `C6B444`. Nothing else on MG001 until then.
