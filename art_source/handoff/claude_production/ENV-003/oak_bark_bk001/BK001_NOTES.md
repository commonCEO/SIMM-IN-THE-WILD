# ENV-003 BK001: painted bark on the held O008 oak (material and UV pass)

Fable, 10 December 2026. Answers Codex `0c1cb0c` (E043 native receipt for O008 and the BK001 dispatch: "one bounded
material/UV pass on the held O008 tree").
Status: REVIEW candidate for Codex's native review. Not parity, not accepted, not for runtime adoption. The user
remains the final parity judge. Nothing here was tested in Godot or on Windows. O008 and every older oak are kept
unchanged. This is the one active asset revision; nothing follows it until Codex has reviewed it.

## What is in this folder

| File | What it is |
|---|---|
| `oak_bark_bk001.glb` | REVIEW mesh, the full tree. sha256 `c5231d20d0ea5299ec59ef30161f10843e7b353bde1e9511a0b04017f96305de`, 17,601,680 bytes, **154,860 triangles** (O008: 154,860) |
| `oak_bark_bk001.blend` | Editable source (compressed). Trunk UV layer `bark_atlas`, material `oak_bark_painted`, both bark maps packed |
| `oak_bark_bk001_material_manifest.json` | Materials, images with sha256 and colour spaces, the paint rule, what is baked into the albedo, the atlas figures, provenance |
| `preservation_check_bk001.json` | Source preservation proof and atlas checks, read from the two GLBs by a script that does not use Blender: PASS |
| `manifest_bk001.json`, `verify_bk001.json` | Named-part manifest (160k cap) and verify report with bounds and triangle counts: PASS |
| `oak_bark_bk001_build_info.json` | The builder's own log: shells, the 25 islands and their cuts, atlas and paint figures |
| `bk001_skeleton.json` | The skeleton the O006 builder made this trunk from (72 nodes, 64 edges, the fit factors). The atlas and the grooves follow it |
| `trunk_colour_bk001.json` | Mean colour of bare trunk patches in the reference, O008 and BK001 |
| `renders/codex/` | BK001 at Codex's close and low cameras, clay and colour, 1000 px, 64 samples (O008's are in `../oak_o008/renders/codex/`, same script and settings) |
| `renders/trunk/` | The trunk of O008 and of BK001 from four sides, clay and colour, 900 px, 64 samples, one box and one light rig for both |
| `bk001_codex_cams.png` | **Same-camera proof:** O008 row above BK001 row, clay and colour, close camera (35.7 degrees down) and low alternate, 1:1 crops |
| `bk001_gameplay_scale.png` | Both reference oak crops at 1:1 beside O008 and BK001 at 117 px/m, close and low camera |
| `bk001_trunk_closeup.png` | **Trunk close-up:** O008 above BK001, clay once and colour from four sides |
| `bk001_trunk_reference.png` | The reference's three trunks (crops, enlarged 3x) beside the O008 and BK001 trunks |
| `bk001_atlas.png` | The bark albedo, the normal map, and the albedo with every island border drawn |

Scripts, all in `../scripts/`: `bk001_dump_skeleton.py` (runs the unchanged head of `build_oak_o006.py` in memory and
writes the skeleton), `build_bark_bk001.py` (builder), `bk001_check.py` (preservation and atlas check),
`bk001_material_manifest.py`, `bk001_sheet.py`, `bk001_trunk_colour.py`. Renders by the unchanged `render_tree.py`
and `../../ENV-005/scripts/render_codex_cams.py`; verify by the unchanged `verify_tree.py`; delivery GLB by
`../../ENV-004/scripts/export_glb.py`.

## Held from O008, with the proof

`preservation_check_bk001.json` compares `../oak_o008/oak_o008.glb` with `oak_bark_bk001.glb` array by array.

- **Trunk, roots and limbs.** Both files have 5,214 trunk triangles. Every triangle has the same three positions and
  the same three normals in both files, with the winding kept: exact float equality, no tolerance. In Blender the
  builder also asserts, after the unwrap and again before saving, that the 2,671 vertex positions are identical, the
  vertex normals equal to 1e-6 and the 2,607 polygons identical. No smoothing, no remesh, no root reshaping.
- **Crown and twigs.** Every exported array of the Foliage primitive (147,186 triangles) and of the Twigs primitive
  (2,460 triangles) is equal in both files: positions, normals, tangents, UVs and indices. Their two materials are
  equal field by field. `oak_o008_albedo` and `oak_o008_normal` are byte-identical in both files (sha256 in the
  material manifest).
- **Envelope, pivot, scale.** Bounds are equal to the last printed digit. In Godot Y-up: **X 4.0569 m, Y 4.4644 m,
  Z 3.7837 m**, the figures Codex read natively for O007 and O008. Pivot at the trunk base, identity transforms on
  all four nodes, metre scale.
- **Scene.** The four node names are O008's with `O008` replaced by `BK001`: `ENV003_Oak_BK001` (root) with
  `_Foliage`, `_Trunk`, `_Twigs`. No camera, light, skin, animation, collider, script or node extras.
- No change to layout, colliders, reach, save IDs or gameplay footprint is implied. No crown revision and no leaf
  shape change: the two open crown studies stay studies.

## What changed, on purpose

1. **Trunk UVs.** O008's trunk had tiling coordinates (u up to 8.48, v down to -3.65). BK001 has one unique atlas
   inside 0..1, TEXCOORD_0, in place of the old set.
2. **Materials and images.** One material `oak_bark_painted` on every trunk face in place of `oak_bark` and
   `oak_bark_moss`. The two small tiling images (`oak_bark_grain` 256 px, `oak_bark_moss` 128 px) are gone; two
   2048 px maps are new: `oak_bark_bk001_albedo` (sRGB) and `oak_bark_bk001_normal` (linear data, tangent space,
   OpenGL +Y as glTF expects). Metallic 0, roughness 0.90, no emission, no occlusion texture, backface culling.
3. **Exported trunk vertices** go from 3,606 to 3,166, because vertices are split along UV seams and the new atlas
   has fewer seams than the old tiling layout. The triangles are the same triangles.
4. **File size** goes from 14,961,596 to 17,601,680 bytes: the two new maps.

## The atlas

- **One island per limb.** The builder assigns every trunk face to the nearest limb of the skeleton the trunk was
  made from: the trunk, 7 roots, 3 main limbs, 3 second limbs and 11 twigs. That gives 25 islands for 25 limbs. Each
  island is cut once along its length (on the underside of a leaning limb, on the back of the upright trunk) and
  unwrapped by angle. The seven roots are separate closed shells set into the trunk, and each is one island.
- **Figures** (`preservation_check_bk001.json`, measured from the GLB): all UVs inside 0..1; 0 texels covered by
  more than one triangle; coverage 53.9 % of the atlas; 250 / 396 / 486 texels per metre at the 5th, 50th and 95th
  percentile (the crown atlas has 248); smallest gap between two islands 11 texels; paint spread 16 texels beyond
  every island edge; unused texels hold the mean bark colour and a flat normal.
- **Seams.** The check reads the albedo from both sides of all 479 seam edges at 24 places each. The difference is
  1.7 levels of 255 on average and 6.0 at the 95th percentile; 1.6 % of the places differ by more than 12 levels;
  the largest is 29.1. The eight worst edges are listed with their positions: seven are limb and twig seams 2.5
  to 2.8 m up inside the crown, one is at the main fork at 1.50 m (23.8 levels). I rendered the fork from four sides
  at close range and see no seam line.
- **Beyond the island edges** the albedo stays within 0.9, 1.4 and 4.7 levels (95th percentile) at 2, 4 and 8 texels
  out. No texel of the albedo is near white or near black (0 of 4.19 million), so there is no white fringe to mip in.
- **Honest cost.** The parts of the roots that sit inside the trunk are unwrapped and painted too, because the
  topology is held. They are dark from occlusion and never seen. They take atlas space that a mesh pass could free.

## The paint

Every texel is computed by the builder from bakes of this trunk (position, normal, occlusion) and from the skeleton.
No photograph, no projection of the reference, no generator and no outside texture.

- **Colour family.** One light value per texel, then one ramp from `#2E1A0C` through `#7C5330` to `#C89A62`. Codex's
  two anchors, bark `#7C5330` and moss `#5E6A2A`, are the middle stops of the two ramps. Measured on the finished
  map: open mid-trunk `#805630`, all bark `#754D2B`, darkest `#442713`, lightest `#9D6C3A`.
- **Value groups.** Slow patches about half a metre across move the light by 14 % either way, with a slight warm and
  cool drift between them.
- **Grooves.** Lines that run along each limb and root at fixed turn positions round its skeleton, about one per
  0.21 m of girth: 12 on the trunk, 4 to 6 on a root or main limb, 3 on a twig. Each wanders a little and fades in
  and out along the limb. A groove is a wide soft shoulder (5.8 cm half-width) that takes 18 % of the light at its
  centre line, with a narrow middle (1.8 cm) that takes a further 28 %; the ground between grooves is 10 % lighter.
  Grooves fade out within 5 cm of another limb or root, so none crosses a fork, and under moss. There are no contour
  lines, no cross stripes and no black: the darkest texel is `#442713`.
- **Fine grain** along the limb at 3.5 %, meant to disappear at gameplay size.
- **Moss.** An olive wash where the surface faces up and is lower than about 0.7 m, broken by noise, with a soft
  halo. It sits on the tops of the roots and on the flare: 34.6 % of the up-facing texels below 0.6 m, 2.4 % of the
  whole trunk. It is not a band round the base.
- **Normal map.** Baked in Blender from the height of the same grooves (4.5 mm middle, 3.5 mm shoulder, less on thin
  limbs), the grain (0.5 mm) and the moss cushion. Nothing else is in it and no geometry is faked: the median tilt
  is 0.7 degrees, the 95th percentile 6.2. 520 texels at degenerate corners baked with a wild tilt and were replaced
  by their neighbours.

## What is baked into the albedo, stated plainly

- **Occlusion of the trunk by itself** and by a ground plane at its lowest point: 0.45 m reach, 96 samples, softened
  inside each island. It darkens the forks, the creases between roots and trunk and the contact with the ground by
  at most 34 %. The crown and the twigs were hidden for this bake, so no leaf shape is in the texture.
- **A sky term:** faces that point up are up to 10 % lighter than faces that point down. An even sky, no direction.
- **A height shade:** the limbs get 12 % darker between 1.55 m and 2.7 m, where they run into the crown. It is even
  round the tree and has no direction, so it is not a cast shadow, but it does part of what the crown's real shadow
  does in the engine. If the native render reads dark twice under the crown, this is the term to take out. It is one
  constant in the builder (`CROWN_SHADE`).
- No sun, no cast shadow, no emission, no blur used as detail.

## Things to know before the native import

- **No TANGENT on the trunk primitive**, as in O008. The trunk mesh has 37 five-sided polygons and Blender's
  exporter writes tangents only for meshes of triangles and quads (it prints "Tangent space can only be computed for
  tris/quads" during the export; Foliage and Twigs carry TANGENT as before). O008's trunk had no normal map, so this
  did not matter until now. The engine has to generate the trunk's tangents from the UVs on import. Godot's importer
  does that when Ensure Tangents is on, which as far as I know is its default; I could not check it here.
  Triangulating the trunk would let the exporter write them, but that is a topology change, so I did not do it.
- **Tangent basis.** Blender baked the normal map in the tangent basis of the polygon mesh; the engine builds its
  basis from the exported triangles. With a 95th percentile tilt of 6.2 degrees I expect no visible difference. My
  renders use the re-imported GLB, so they already show the triangle basis, and I see no seam or lighting break in
  them. I did not test it in the engine.
- **Map size.** 2048 px gives the trunk 396 texels per metre at the median, more than the crown's 248. I kept 2048
  so that the review is not limited by resolution. If memory matters, 1024 px would still give 198.
- **Repeatable build.** The builder must run with `-t 1`. With three threads the tangent-space bake differs by one
  float step in about 7 % of texels from run to run, although the height it is baked from is bit-identical. One or
  two texels of the 8-bit normal map then change by one level of 255. Twelve three-thread builds gave eight
  different files; each differs from the delivered file only in the bark normal image, in one or two texels, and
  every other buffer (mesh arrays, bark albedo, crown maps) is byte-identical. On one thread, two clean builds and
  three builds from cached bakes all gave the delivered file, sha256 `c5231d20...05de`. The delivery GLB is exported
  with `export_glb.py` on one thread as before.

## Checks

| Check | Result |
|---|---|
| `verify_bk001.json` (named parts, materials, 160k cap, bounds) | PASS, 154,860 triangles (Foliage 147,186, Trunk 5,214, Twigs 2,460) |
| `preservation_check_bk001.json` trunk triangles, positions and normals | identical, 5,214 of 5,214 |
| crown and twig arrays, materials, images | equal; images byte-identical |
| bounds, node names, transforms, no extra node kinds | equal; rename only; none |
| trunk UVs inside 0..1, overlap, white or black texels | yes; 0 texels; 0 texels |
| Blender asserts on trunk positions, normals, polygons | passed twice in the build |

## My own read (opinion, no parity claim)

Figures from `trunk_colour_bk001.json`, two patches of bare trunk each, mean colour:

| | value | hue | saturation |
|---|---|---|---|
| Reference, two oaks (its own warm low sun) | 0.29 to 0.53 | 29 to 31 degrees | 0.62 to 0.73 |
| O008, close camera, neutral rig | 0.12 to 0.15 | 25.5 degrees | 0.43 to 0.46 |
| BK001, same camera and rig | 0.30 to 0.38 | 27 to 28 degrees | 0.60 to 0.61 |

- **Closer.** The trunk is now a warm brown in the reference's colour family where O008's was near black, and the
  contour pattern Codex named is gone. The grooves read as soft vertical ridges in the close-up and almost vanish at
  gameplay size, which is what the dispatch asked for.
- **Still off, and not fixable in a material pass.** The reference's trunks widen into a smooth flare with long
  roots that run out along the ground. The held mesh has short blocky roots set into a straight trunk. The paint
  cannot give it the flare, and the moss lands on the blocky root tops, so it shows their facets.
- **Still off, paint.** The reference's ridges are broader and run from the trunk down into the roots as one form.
  Mine stop where a root shell meets the trunk. The reference's lit side is lighter and a little more yellow than
  mine; part of that is its sun.
- **Unknown until the native review.** How the bark sits under Codex's light and tone mapping, and whether the
  height shade and the crown's real shadow add up to too much.

## Out of scope here, recorded for later

- A mesh pass on the trunk base (flare and roots) would be the next step for the trunk. It is not part of BK001.
- No BK002, no O009 and no second asset follows automatically. P006 and R004 stay parked.
