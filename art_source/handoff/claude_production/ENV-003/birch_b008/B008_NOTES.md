# ENV-003 B008 background birch bark mapping (REVIEW), Claude production session, 16 Dec 2026

Dispatched by Codex at `26989aa` and taken at 05:06 UTC on 16 December: B004, the background birch in 13 slots, showed
black nested triangle patterns on its trunk. B008 is B004 with new texture coordinates on the wood and nothing else
changed. Everything is inside this folder, plus eight new scripts under `../scripts/`. B004, B005, B007 and every
other asset are unchanged; no runtime file, layout, collider, rig or gameplay file is touched. Not tested in Godot,
not accepted, not parity: the user judges parity. Work stops here until Codex's native review.

## The cause

`../scripts/build_birch_b004.py` (lines 487 to 533) works out each wood vertex's (u, v) and stores it under the
vertex's index, then cuts the mesh at -0.02 m with `bisect_plane(clear_inner=True)`, which deletes vertices and
renumbers the rest, and only then reads the stored values back by index. Most corners therefore took the texture
coordinates of some other vertex of the tree. In B004's GLB a wood triangle below 1.10 m spans a median of 5.5 bark
tiles in V (up to 6.8): each triangle squeezes five or six copies of the bark image's dark marks into nested
slivers. That is the black pattern. B005's builder lays coordinates per face after the cut and does not have the
fault.

## What Codex asked and what B008 does

| Asked at `26989aa` | B008 | Where to see it |
|---|---|---|
| Fix B004's black nested triangle patterns; investigate wrap jumps; check the entire wood mesh | Every one of the 4,782 wood triangles has new coordinates. Triangles that stretch the bark more than 10 times in one direction than the other (a corner with a far-away coordinate): B004 2,604, B008 0. More than 3 times: B004 4,153, B008 7 (59 cm² of 4.62 m²). Density outliers: B004 708, B008 1 | `check_b008.json` rules no_wrap_jumps, few_stretched, density_even; `b008_sheet_uv.png` |
| Bark flows along stem, branches and root grain, with soft horizontal dark marks on ivory | Each face follows its nearest skeleton segment: the trunk and second stem, each of the four roots, and each of the 82 branch and twig tubes. U runs round the segment, V along it, so the image's horizontal marks lie across the grain on every limb and root. One tile is as long as it is wide round the wood (2 tiles round the skinned wood, 1 round a tube), so the marks keep their shape on thick and thin wood: a tile is 0.30 m long at the foot, 0.09 m at the top of the trunk, 0.04 m on a twig | `b008_sheet_close.png`, `b008_sheet_uv.png` |
| No pinwheels, stripes or visible seam | No pinwheels: B004's slivers are gone. Stripes: with one tile per tile width the same marks stood straight above each other every tile and read as a ladder on the upper stems; B008 shifts u by half a tile per tile of height, so the rows alternate and each mark stays level. Seams: the wrap line of the trunk is at its back (+Y), the second stem continues the trunk's u and v at the fork, and roots and tubes start their own coordinates where they leave the trunk. 230 faces are laid flat in their own plane at the same scale: the 133 tube end caps and faces close to an axis, and 97 junction faces at the root collar and fork where wrapping would stretch the bark more. Those joins are the seams that remain; they show as broken cells in the check grid and as cut marks at the root collar | `b008_sheet_uv.png` |
| Change only the wood UVs and necessary derived tangents | Only the wood's TEXCOORD_0 changed. B004 has no tangents and B008 has none (same export settings) | rule structure_same |
| Use B005's mapping as guidance | B005's approach: per face after the cut, nearest segment from the face centre, t held to [-1, 2], the reference direction from the back, 2 tiles round. B008 keeps all four on the trunk and second stem; roots, branches and twigs take their reference from straight down, so their wrap line lies underneath. B005's fixed 1.4 m V tile fits B005's 256 by 512 image; B004's image is square, so B008 sets V by the tile's width instead | `birch_b008_build_info.json` params |
| Preserve B004's oriented wood triangles, corner positions, normals, original texture bytes, materials, transforms, pivot, dimensions and all foliage attributes and indices; vertex splits at intentional seams are fine | Every wood triangle in B004's order with the same corner positions and normals, float32 bit for bit. Wood vertices 3,308 in B004, 5,114 in B008: the extra ones are splits at seams. Foliage positions, normals, UVs and indices byte for byte; both images byte for byte; same materials, samplers, nodes, identity transforms, pivot and bounds | rules wood_corners_same, foliage_same_bytes, images_same_bytes, structure_same, wood_bounds_same |
| No changes to B004, B005, B007 or other art; no new texture, rig, animation or colliders | None changed, none added | `verify_b008.json`; `git diff` |
| Check each region for outliers in U and V spans and texel density, before and after | The table below, from `check_b008.py` | `check_b008.json` uv_by_band |
| Compare B004 with B008 on flat ground at 112.5 px/m, 39.8 down and 35.7 down with yaw 12, low and close views from several sides; exclude staging | 48 frames on one flat stand-in grass plane, no figure or ruler: both trees side by side in the native, composition, reverse and low views (clay, neutral, warm); the lower 1.6 m of each at 300 px/m from native, composition, reverse, east, west and low; the limbs; the whole wood; the check grid | the three sheets |
| `birch_b008.glb`, editable source, measurements, validation, provenance, material manifest, notes and hashes | All in this folder | table below |

## Files

| File | What |
|---|---|
| `birch_b008.glb` | the asset, glTF binary, 3,393,452 bytes (B004 3,335,660), both images embedded. sha256 `739c58e6acf865f3d2a84748e344ef7c2c1ee116b1b5aadc2d27443641288a01` |
| `birch_b008.blend` | editable source as the builder saved it |
| `birch_b008_build_info.json` | the builder's counts, parameters, and per segment of every chain its radius, tile length and starting v |
| `manifest_b008.json` | input of `verify_tree.py` (B004's limits: 65k triangles, 3 by 3 by 5 m) |
| `verify_b008.json` | `verify_tree.py` on the re-imported GLB, PASS: 63,732 triangles, root and two named parts with their materials |
| `check_b008.json` | `check_b008.py` on both GLBs read raw, PASS on 10 rules; U and V spans, density and stretch by height band and part for B004 and B008; open edges |
| `reproducibility_b008.json` | two builds and a re-export give the same GLB and build info; the same export script gives B004's GLB from B004's .blend |
| `birch_b008_material_manifest.json` | materials, images, counts, bounds, the frozen data and the bark mapping, read from the GLB and the reports |
| `b008_manifest.json` | every part of this folder with its role, size and sha256, and the scripts with theirs |
| `b008_sheet_views.png` | the comparison sheet: the painted lower-right birches beside B004 and B008 in the native, composition, reverse and low views at 112.5 px/m |
| `b008_sheet_close.png` | the lower 1.6 m of B004 and B008, foliage hidden, at 300 px/m from six sides, beside the painted trunks at that scale |
| `b008_sheet_uv.png` | the check grid through both trees' coordinates (lower 1.6 m from four sides, whole wood from two), the limbs from three, the whole wood in bark and clay, and the bark tile |
| `renders/` | the essential frames: `pair_color_native` and `pair_clay_native` (reference view), `pair_color_comp` and `pair_clay_comp` (alternate view), `pair_warm_native`, `close_warm_native_b4`, `close_warm_native_b8`, `grid_close_native_b8`; and `b008_frame_layout.json` for all 48 frames |

The other 40 frames are inside the three sheets and are not stored twice; the full set is committed when Codex accepts
a version as a baseline.

## Measurements before and after

Per wood triangle, grouped by the height of its centre and by part (the skinned trunk with its second stem and four
roots, or the branch and twig tubes). Spans are in bark tiles (the 256 px image tiles both ways). "U round the wood" is
B008's U less its stagger. Density is in pixels of the bark image per metre of surface. Stretch is the larger over
the smaller singular value of the map from surface to texture; B008's stagger alone makes 1.64 on every face.
Outliers have a density under a third or over three times the median of their own row.

| Band and part | Version | Triangles | U span median / max | U round the wood median / max | V span median / p95 / max | Density px/m median (p5 to p95) | Stretch median / p95 | Stretch over 3 / over 10 | Density outliers |
|---|---|---|---|---|---|---|---|---|---|
| skinned trunk, z<0.10 | B004 | 369 | 0.46 / 2.24 | 0.46 / 2.24 | 5.53 / 6.54 / 6.84 | 6825 (1032 to 27543) | 30.08 / 604.91 | 339 / 273 | 108 |
| skinned trunk, z<0.10 | B008 | 369 | 0.28 / 0.57 | 0.24 / 0.59 | 0.13 / 0.31 / 0.52 | 1099 (840 to 1428) | 1.67 / 2.36 | 4 / 0 | 1 |
| skinned trunk, 0.10-1.10 | B004 | 259 | 0.61 / 2.24 | 0.61 / 2.24 | 5.42 / 6.39 / 6.60 | 3659 (568 to 9941) | 19.23 / 309.42 | 239 / 184 | 48 |
| skinned trunk, 0.10-1.10 | B008 | 259 | 0.38 / 0.59 | 0.25 / 0.74 | 0.29 / 0.48 / 0.54 | 754 (601 to 1055) | 1.63 / 2.41 | 2 / 0 | 0 |
| skinned trunk, 1.10-2.50 | B004 | 595 | 0.47 / 1.85 | 0.47 / 1.85 | 1.96 / 6.20 / 6.35 | 3065 (523 to 8451) | 10.85 / 281.64 | 528 / 308 | 120 |
| skinned trunk, 1.10-2.50 | B008 | 595 | 0.42 / 0.65 | 0.25 / 0.66 | 0.36 / 0.55 / 0.95 | 1237 (856 to 1904) | 1.64 / 1.88 | 1 / 0 | 0 |
| skinned trunk, above 2.50 | B004 | 1623 | 0.38 / 1.32 | 0.38 / 1.32 | 1.13 / 2.84 / 6.39 | 4169 (1058 to 8569) | 6.42 / 54.30 | 1290 / 637 | 165 |
| skinned trunk, above 2.50 | B008 | 1623 | 0.43 / 0.49 | 0.25 / 0.26 | 0.36 / 0.45 / 0.48 | 2692 (1370 to 3579) | 1.63 / 1.69 | 0 / 0 | 0 |
| tubes, 1.10-2.50 | B004 | 600 | 0.39 / 1.31 | 0.39 / 1.31 | 0.14 / 0.76 / 3.98 | 1306 (318 to 4531) | 15.81 / 342.49 | 548 / 416 | 95 |
| tubes, 1.10-2.50 | B008 | 600 | 1.05 / 2.21 | 0.20 / 1.98 | 1.74 / 3.02 / 4.22 | 5350 (2459 to 5906) | 1.67 / 1.79 | 0 / 0 | 0 |
| tubes, above 2.50 | B004 | 1336 | 0.32 / 0.98 | 0.32 / 0.98 | 0.21 / 0.94 / 1.33 | 1522 (360 to 4872) | 13.22 / 345.96 | 1209 / 786 | 172 |
| tubes, above 2.50 | B008 | 1336 | 1.08 / 2.33 | 0.20 / 2.33 | 1.82 / 3.46 / 4.45 | 5366 (2546 to 5897) | 1.67 / 1.78 | 0 / 0 | 0 |

How to read the tube rows: a twig is about 1.4 cm thick, so one tile is about 4.4 cm long, and a twig triangle is long
and thin (median longest edge about 9 cm). Its V span of 1.7 to 4.5 tiles is the bark repeating along a
long thin triangle at an even rate (stretch 1.67), not a jump. B004's tubes have small spans because their tiles
were 0.7 m long round a 4.4 cm circumference: stretched about 16 times along the twig, which is where its streaks came from.
The skinned trunk's density rises from a median of 1,099 px/m below 0.10 m to 2,692 px/m above 2.50 m as the trunk
thins. The trunk's tile is 0.30 m long on its first segment and 0.09 m on its last, so at the native 112.5 px/m one
tile covers 33 screen pixels at the foot and 10 at the top.

## Checks

- `check_b008.py`, PASS on 10 rules: structure_same, images_same_bytes, foliage_same_bytes, wood_corners_same,
  wood_bounds_same, samplers_repeat (the bark sampler has no wrap set: glTF's default, repeat), no_wrap_jumps,
  few_stretched (7 of a 23 limit), density_even (1 of a 23 limit), build_info_matches.
- `verify_tree.py` on the re-imported GLB, PASS: 63,732 triangles (wood 4,782, foliage 58,950, as B004), identity
  root, the two named parts with their materials, pivot at the trunk base, bounds 2.953 by 2.995 by 5.011 m as B004.
- Reproducibility: two builds into empty folders and a re-export of the first .blend give the same GLB
  (`739c58e6...`) and the same build info. `export_birch_b008.py` (B004's export settings) gives B004's GLB
  byte for byte from B004's .blend (`611354a4...`), which is how B008 keeps every other byte of B004.
- `b008_manifest.py` writes the two manifests only when every part is present, named, unique and consistent;
  `damage_b008.py` damages copies of the packet in 19 ways and the manifest catches each.
- The builder checks the sha256 of `build_birch_b004.py` and `birch_b004_review.blend` before it runs, rebuilds
  B004's skeleton by running that script's own skeleton code (seed 11), and stops unless each of the 82 tube pieces
  of the wood matches one branch or twig chain and the chains cover every skeleton edge.

## Known issues and mismatches in the intended visual fit

- Not tested in Godot. Every frame is a Blender render under stand-in lights on a flat stand-in floor.
- The dark patch at the fork, 1.32 to 1.46 m up, is a hole in B004's skin mesh: 14 open edges through which the
  inside of the trunk shows. It is in B004 and in B008 alike (`check_b008.json` wood_open_edges) and looks the same
  with the check grid, so it is geometry, not bark. The ticket froze the geometry, so B008 keeps it. Closing it is a
  small geometry change that needs Codex's ask.
- The marks are B004's image: hard-edged near-black ellipses on ivory, about 20 % of the tile. Placed level and
  undistorted they read as bold black dashes, stronger than the painted birch's softer grey-brown marks. Softer marks
  need a new bark image, which the ticket ruled out.
- The rows of marks are staggered by half a tile; with one image tile the pattern still repeats every two rows on the
  upper stems. In the check grid the stagger makes the hue bands lean; the lightness rows stay level.
- On twigs the tile is about 4.4 cm, so at the native scale the marks fall below a pixel and twigs read as speckled
  pale grey.
- The root collar and the fork keep cut marks where a root's or stem's coordinates meet the trunk's and where 97
  junction faces are laid flat. They show in the close frames at 300 px/m and in the check grid as broken cells.
- 5 wood triangles in B004 have a winding that disagrees with their normals; B008 keeps them (geometry frozen).
- Wood vertices rose from 3,308 to 5,114 and the GLB from 3,335,660 to 3,393,452 bytes because of the seam splits.
- The slots' colliders and spacing are not known to this session.

## Provenance and licence

Built by the Claude production session with Blender 3.5.1 and `../scripts/build_birch_b008.py`. The meshes,
materials and both images are B004's, appended from `../birch_b004/birch_b004_review.blend` (sha256
`092fffd7...4075d1a`); the skeleton the new coordinates follow is B004's, rebuilt by running the skeleton section of
`../scripts/build_birch_b004.py` (sha256 `9fb49a1d...6e537711149`, seed 11); the texture coordinates are computed by
the script. No third-party mesh, texture, scan, generator output or purchased asset is in the file. The approved
reference was looked at, read with `git cat-file` from Codex's branch at run time; no pixel of it is in the asset,
and crops of it appear only inside the sheets. Original work made for this project; it carries the repository's
terms and no third-party licence. No paid service, upload or credit was used.

## Rebuild

From the repository root, with `B` the Blender 3.5.1 binary, `E=art_source/handoff/claude_production/ENV-003`,
`P=$E/birch_b008` and `D` an empty directory.

1. `$B -t 1 -b --factory-startup --python-exit-code 1 -P $E/scripts/build_birch_b008.py -- $D $E/birch_b004/birch_b004_review.blend $E/scripts/build_birch_b004.py`
   writes the .blend, the GLB (sha256 `739c58e6...`) and the build info.
2. `$B -t 1 -b $D/birch_b008.blend --python-exit-code 1 -P $E/scripts/export_birch_b008.py -- $D/again.glb` gives
   the same GLB.
3. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/verify_tree.py -- $P/birch_b008.glb $P/manifest_b008.json $P/verify_b008.json`
4. `python3 $E/scripts/check_b008.py $P/birch_b008.glb $E/birch_b004/birch_b004_review.glb $P/birch_b008_build_info.json $P/check_b008.json`
5. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/render_birch_b008.py -- $P/birch_b008.glb $E/birch_b004/birch_b004_review.glb <frames> 96`
6. Copy the eight stored frames and the layout into `$P/renders/`, then `python3 $E/scripts/b008_sheet.py $P <frames>`,
   `python3 $E/scripts/b008_manifest.py $P` and `python3 $E/scripts/damage_b008.py $P`.

## Proposed next action

Codex's native review: B008 in the 13 background slots in place of B004, from camp, to judge whether the trunks now
read as birch bark with level marks and no black triangles. If the marks read too bold, that is a softer bark image
(a new texture, which Codex would have to ask for). If the fork hole shows at play scale, closing it is a small
geometry ticket on B008. Fable starts nothing else on the trees until that review.
