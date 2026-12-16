# ENV-003 B009 background birch fork and bark (REVIEW), Claude production session, 16 Dec 2026

Dispatched by Codex at `9d54c5a` and taken at 07:06 UTC on 16 December. Codex kept B008's bark mapping for local
review and asked for two more fixes. First, grass showed through a hole in the fork. Second, the black marks read as
zebra stripes. B009 is B008 with the fork rebuilt as one rounded surface and a new bark image in the same material.
Nothing else changed. Everything is inside this folder, plus six new scripts under `../scripts/`. B004, B005,
B007, B008 and every other asset are unchanged; no runtime file, layout, collider, rig or gameplay file is touched.
Not tested in Godot, not accepted, not parity: the user judges parity. Work stops here until Codex's native review.

## The cause of the hole

B004's skin modifier made the trunk and the second stem as two separate tubes. From about 1.36 to 1.64 m they run
through each other, and on the front a gap between them is left open: 14 open edges between 1.32 and 1.46 m. B008
kept that geometry, so the hole was in B004 and B008 alike.

## What Codex asked and what B009 does

| Asked at `9d54c5a` | B009 | Where to see it |
|---|---|---|
| Use B008. Close the fork with a continuous rounded crotch, correct winding and smooth normals | The wood between three of B008's own 8-vertex rings is replaced: the trunk ring at 0.951 m, the trunk ring at 1.845 m and the second stem's ring at 1.889 m. 141 faces go (282 triangles, 134 vertices) and 228 come in (436 triangles, 205 vertices), on one surface: a smooth union of a trunk tube and a stem tube along B004's skeleton, blended over 0.035 m. The crotch is a rounded V at 1.730 m. Open edges above the ground cut: B008 14, B009 0. No new face is wound against its neighbours or against its normals. Normals are smooth across the join | rules closed_above_ground, junction_wound_right; `b009_sheet_fork.png` |
| Do not mask the gap with a two-sided material or a plug | The material is B008's (single-sided, settings unchanged). There is no extra piece: the trunk is still one connected skin, and the new faces share every edge with the kept rings | rule structure_same; `check_b009.json` wood_pieces (83 in B008 and B009) |
| Keep geometry changes local to the junction | 4,500 of B008's 4,782 wood triangles are in B009 with the same corner positions and texture coordinates, float32 bit for bit. Every removed and every new triangle lies between 0.96 and 1.88 m. Corner normals of kept triangles change only at the 24 vertices of the three kept rings (72 corners), because the faces next to them changed | rule wood_kept_outside_junction |
| Preserve the open buried base | The 60 open edges at the ground cut (-0.02 m) are B008's, unchanged | rule closed_above_ground |
| Report any suspect winding elsewhere | 8 edges at the root collar are shared by two B004 faces wound the same way, and 4 triangles there have a winding that disagrees with their normals. They are 0.11 to 0.17 m from the axis, between -0.02 and 0.17 m up. Kept, because they are outside the join. B008 had 5 such triangles; the fifth, at 1.37 m, was inside the junction and is gone | `check_b009.json` wood_topology |
| Repaint only the bark image to echo B005 and the lower-right reference birches: warm ivory, fewer soft grey-brown, irregular, broken lenticels, occasional darker accents, quiet thin twigs; no ink-black stacks or obvious tiling | A new 256 by 256 image, `birch_b009_bark`, replaces `birch_bark_marks` in the same texture slot. Warm ivory ground with faint vertical streaks. Eight marks per tile, each two or three soft overlapping pieces, 60 % of them broken by an offset; grey-brown (108, 90, 76); three of the eight with a darker core (74, 60, 52). Texels darker than luma 100: B008 21.6 %, B009 0.65 %, B005 1.44 %. Mean luma of the tile: B008 156, B009 205, B005 188. On twigs the tile is about 4 cm, so at native scale they average to that pale mean | rule bark_softer; `b009_sheet_bark.png` |
| Keep the successful mapping outside the repair | Outside the junction every texture coordinate is B008's. The new faces are mapped by B008's own rule: the builder re-maps all of B008's skinned faces with the same code first and stops if any differs by more than 1e-5 (largest difference 9.5e-7). 227 new faces wrap round their segment and 1 at the crotch is laid flat | rule junction_bark_even; check grid in `b009_sheet_fork.png` |
| Keep material settings, all foliage, hierarchy, pivot, transforms, bounds, roots and other tree versions unchanged | Foliage positions, normals, UVs and indices byte for byte; the palette byte for byte; the same materials, samplers, nodes, identity transforms, pivot and bounds; roots untouched | rules structure_same, palette_same_bytes, foliage_same_bytes, wood_bounds_same |
| Check exposed boundaries on the welded wood, oriented triangles outside the join, UV distortion, bark contrast, tile coverage and original foliage identity | `check_b009.py`, 15 rules, PASS. Exposed boundaries: welded by position, open edges per height. UV distortion: stretch and density per new face and per height band. Tile coverage: the wood's coordinates reach 85 % of the tile's texels | `check_b009.json` |
| Compare B008 and B009 at 112.5 px/m, 39.8 down and 35.7 down with yaw 12, plus oblique fork and root close-ups against grass from several sides; exclude staging | 76 frames on one flat stand-in grass plane, no figure or ruler: both trees side by side in the native, composition, reverse and low views (clay, neutral, warm); the fork at 300 px/m from native, reverse, east, west, low and the four oblique corners at 20 degrees down; the root collar from the four corners; the lower 1.6 m from six sides; the limbs; the whole wood; the check grid | the three sheets |
| `birch_b009.glb` with embedded images, editable source, measurements, validation, provenance, material manifest, notes and hashes | All in this folder | table below |

## Files

| File | What |
|---|---|
| `birch_b009.glb` | the asset, glTF binary, 3,390,756 bytes (B008 3,393,452), both images embedded. sha256 `c5b45469b96273a6821e6582e39eaca7430a97c88802761f3323c01924e30fed` |
| `birch_b009.blend` | editable source as the builder saved it |
| `birch_b009_bark.png` | the new bark image as the builder wrote it, 32,978 bytes; the same bytes are inside the GLB |
| `birch_b009_build_info.json` | the builder's counts, the kept rings, the crotch, the relaxation, its own checks, and the bark image's colours and marks |
| `manifest_b009.json`, `verify_b009.json` | `verify_tree.py`'s input and its report on the re-imported GLB |
| `check_b009.json` | `check_b009.py`'s report on B009, B008 and the foreground B005 read raw |
| `reproducibility_b009.json` | two builds and a one-thread re-export: the same GLB, build info and bark image |
| `b009_sheet_views.png` | the comparison sheet: the painted birches, then B008 (left) and B009 (right) in the native, composition, reverse and low views at 112.5 px/m |
| `b009_sheet_fork.png` | the fork of both trees at 300 px/m from five directions and the four oblique corners, clay from three, and the check grid |
| `b009_sheet_bark.png` | the bark images of B008, B009 and B005, alone and tiled; the lower 1.6 m from six sides; the root collar from four corners; the limbs and all the wood |
| `renders/` | eleven frames: the four essential ones (native and composition, colour and clay), the warm native pair, B008's and B009's fork from yaw 45, B009's fork in clay and from the native direction, B009's root collar and lower trunk; plus the layout of all 76 |
| `birch_b009_material_manifest.json`, `b009_manifest.json` | written by `../scripts/b009_manifest.py`: materials, images, junction and bark facts; every part with its role, size and sha256 |

## Measurements before and after

| | B008 | B009 |
|---|---|---|
| Wood triangles | 4,782 | 4,936 |
| Foliage triangles | 58,950 | 58,950 (byte for byte) |
| Total triangles (limit 65,000) | 63,732 | 63,886 |
| Wood vertices (glTF) | 5,114 | 5,161 |
| Open edges above the ground cut | 14 (1.32 to 1.46 m) | 0 |
| Open edges at the ground cut | 60 | 60 |
| Bounds, Blender Z-up, m | 2.953 by 2.995 by 5.011 | the same |
| Skinned trunk 1.10 to 2.50 m: triangles; median V span (tiles); median density (px/m); stretch over 3 | 595; 0.364; 1,237; 1 | 697; 0.292; 1,115; 0 |
| New faces: stretch median and max; density min to max (px/m) | | 1.64 and 2.92; 821 to 1,585 (kept trunk at the same height: median 1,039) |
| Wood triangles stretching the bark over 3 times; over 10 times | 7; 0 | 6; 0 |
| Bark tile: median sRGB; mean luma; luma spread (std) | (199, 190, 170); 156; 66.5 | (221, 210, 187); 205; 23.8 |
| Bark texels darker than luma 100; than 150 | 21.6 %; 23.3 % | 0.65 %; 6.1 % |
| Foreground B005's tile, for comparison | | (204, 190, 161); 188; 18.3; 1.44 %; 1.8 % |

Stretch 1.64 is the value B008's half-tile stagger gives on every face it maps round the wood; it is the floor, not
a distortion. The kept trunk below 1.10 m and all tubes measure the same in both versions (`check_b009.json`
uv_by_band).

## Checks

- `check_b009.py`, PASS on 15 rules: structure_same, palette_same_bytes, bark_image_is_new, foliage_same_bytes,
  wood_kept_outside_junction, wood_bounds_same, closed_above_ground, junction_wound_right, junction_bark_even,
  no_wrap_jumps, few_stretched (6 of a 24 limit), density_even (1 of a 24 limit), bark_softer, budget,
  build_info_matches.
- `verify_tree.py` on the re-imported GLB, PASS: 63,886 triangles (wood 4,936, foliage 58,950), identity root, the
  two named parts with their materials, pivot at the trunk base, bounds as B008. A manifest that names a part the
  GLB lacks fails with exit 1.
- Reproducibility: two builds into empty folders and a one-thread re-export of the first .blend give the same GLB
  (`c5b45469...`), the same build info and the same bark PNG.
- `b009_manifest.py` writes the two manifests only when every part is present, named, unique and consistent;
  `damage_b009.py` damages copies of the packet in 20 ways and the manifest catches each.
- The builder checks the sha256 of `build_birch_b008.py` before it runs it, and stops if: B008's mapping is not
  reproduced on its own faces, a new face points into the wood, an edge at the junction is not shared by exactly two
  opposite faces, or an open edge remains above the ground cut.

## Known issues and mismatches in the intended visual fit

- Not tested in Godot. Every frame is a Blender render under stand-in lights on a flat stand-in floor, at 64 samples
  (B008's packet used 96). Cycles draws both sides of a face, so these frames cannot show what Godot's back-face
  culling does to the root collar faces listed below.
- The new marks are grey-brown (108, 90, 76). The lower-right reference birches have darker brown marks, so at
  112.5 px/m B009's trunk reads a little paler and quieter than the painted ones. If Codex wants more presence, the
  lever is the three darker cores, not more marks.
- The tile holds eight marks. Tiled straight it shows as a regular grid; on the wood B008's half-tile stagger
  alternates the rows, but at 300 px/m the marks still form an even scatter rather than the painting's irregular
  groups.
- The blend fills the bottom of the notch between the two stems, so the crotch sits at 1.730 m. A trial with a
  0.020 m blend put it at 1.710 m with a visible facet; 0.035 m was kept because it is rounder.
- Below the crotch the new section uses rings of 12 vertices where B008's trunk has 8. A band of triangles joins them
  at 0.95 m. No kink shows in clay at 300 px/m, but the new section is more finely faceted than the trunk below it.
- One new face at the crotch is laid flat by B008's junction rule, so the check grid shows a small seam there.
- The 8 edges and 4 triangles at the root collar with suspect winding are B004's and are kept, because they are
  outside the join. They lie below 0.17 m, within the root flare.
- The wood's texture coordinates reach 85 % of the bark tile; the rest of the tile never shows.
- The slots' colliders and spacing are not known to this session.

## Provenance and licence

Built by the Claude production session with Blender 3.5.1 and `../scripts/build_birch_b009.py`. The meshes,
materials and palette are B008's, made by running `../scripts/build_birch_b008.py` (sha256 `55c02c60...b72737a`) up
to its export, which in turn appends B004's objects from `../birch_b004/birch_b004_review.blend`. The new junction
faces are computed by the script from B004's skeleton and the three kept rings. The bark image is painted by the
script from fixed numbers and a seeded random generator (seed 9009) and written by its own PNG encoder. No
third-party mesh, texture, scan, generator output or purchased asset is in the file. The approved reference was
looked at, read with `git cat-file` from Codex's branch at run time; no pixel of it is in the asset, and crops of it
appear only inside the sheets. Original work made for this project; it carries the repository's terms and no
third-party licence. No paid service, upload or credit was used.

## Rebuild

From the repository root, with `B` the Blender 3.5.1 binary, `E=art_source/handoff/claude_production/ENV-003`,
`P=$E/birch_b009` and `D` an empty directory.

1. `$B -t 1 -b --factory-startup --python-exit-code 1 -P $E/scripts/build_birch_b009.py -- $D $E/birch_b004/birch_b004_review.blend $E/scripts/build_birch_b004.py $E/scripts/build_birch_b008.py`
   writes the .blend, the GLB (sha256 `c5b45469...`), the bark PNG and the build info.
2. `$B -t 1 -b $D/birch_b009.blend --python-exit-code 1 -P $E/scripts/export_birch_b008.py -- $D/again.glb` gives
   the same GLB.
3. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/verify_tree.py -- $P/birch_b009.glb $P/manifest_b009.json $P/verify_b009.json`
4. `python3 $E/scripts/check_b009.py $P/birch_b009.glb $E/birch_b008/birch_b008.glb $E/birch_b005/birch_b005.glb $P/birch_b009_build_info.json $P/birch_b009_bark.png $P/check_b009.json`
5. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/render_birch_b009.py -- $P/birch_b009.glb $E/birch_b008/birch_b008.glb <frames> 64`
6. Copy the eleven stored frames and the layout into `$P/renders/`, then
   `python3 $E/scripts/b009_sheet.py $P <frames> $E/birch_b005/birch_b005.glb`, `python3 $E/scripts/b009_manifest.py $P`
   and `python3 $E/scripts/damage_b009.py $P`.

## Proposed next action

Codex's native review: B009 in the 13 background slots in place of B008, from camp and from the oblique angle where
the grass showed, to judge whether the fork is closed and the trunks read as warm ivory birch with soft marks. Fable
starts nothing else on the trees until that review.
