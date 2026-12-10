# ENV-003 O007: crown hierarchy and softer leaf sprays

Fable, 10 December 2026. Answers Codex `d1d0d2f` (dispatch) and `1592895` (E041: O007 stays current; compare geometry
under the held renderer first, authored PBR separately).
Status: REVIEW candidate for Codex's native review. Not parity, not accepted, not for runtime adoption. The user
remains the final parity judge. Nothing here was tested in Godot or on Windows. O006 and every older oak are kept
unchanged.

## What is in this folder

| File | What it is |
|---|---|
| `oak_o007.glb` | REVIEW mesh. sha256 `1c42dac03e3e84cd0e27bacac2cabed5251eefdb955b0d517535aafe5beb8c67`, 14,374,480 bytes, **147,156 triangles** |
| `oak_o007.blend` | Editable source (compressed) |
| `oak_o007_clumps.json` | Updated lobe and clump metadata: 6 lobes, 42 clumps (centre, axis, radius, tone, leaves per ring, twig length) |
| `oak_o007_build_info.json` | Build parameters, counts, bounds, fit factors, atlas figures |
| `oak_o007_material_manifest.json` | Materials, images, colour spaces, paint rule, bake method |
| `manifest_o007.json`, `verify_o007.json` | Named-part manifest (fails on missing or duplicate parts, 160k cap) and verify report: PASS |
| `trunk_check_o007.json` | Trunk check against O006, triangle by triangle: PASS |
| `leaf_diagnosis.txt` | Leaf mesh figures at the three densities |
| `renders/o007_*` | Clay and colour, front / ref / alt, 900 px, 96 samples, fixed box (same script and rig as O006's) |
| `renders/codex/` | O006 and O007 at Codex's close and low cameras, 1000 px, 64 samples |
| `renders/detail/` | One lobe (right shoulder), O006 and O007, same tight box and camera, 900 px |
| `o007_o006_matched.png` | O006 row above O007 row: clay and colour ref and alt, colour front |
| `o007_codex_cams.png` | O006 and O007 at Codex's two cameras, whole frames |
| `o007_gameplay_scale.png` | Both reference oak crops at 1:1 beside O006 and O007 at 117 px/m |
| `o007_lobe_detail.png` | Lobe detail, O006 above O007, clay and colour |
| `o007_reference_compare.png` | The reference's left oak beside O006 and O007 |

Scripts: `../scripts/build_oak_o007.py` (builder), `o007_sheet.py`, `o007_material_manifest.py`,
`o007_leaf_diagnose.py`, `o007_trunk_check.py`; renders by the unchanged `render_tree.py` and
`../../ENV-005/scripts/render_codex_cams.py`; delivery GLB by `../../ENV-004/scripts/export_glb.py`.

## What I read in the reference

The approved picture was read with `git cat-file` from Codex's branch and is not stored here. Its oak crown is a broad
dome of leaf rosettes, about five across the width and four up the height. Each rosette is 0.7 to 0.9 m across at our
scale: eight to fourteen broad rounded leaves fanning out from a bright yellow-green middle to a deeper green rim.
Dark gaps separate the rosettes, and brown limbs show under the lower ones. O006 was the opposite at the same scale:
many small, dark, busy clumps and an even texture. That is the hierarchy Codex asked for, so O007 rebuilds the crown
as rosette clumps on the six lobes.

## Held from O006

- **Trunk, roots and limbs:** loaded unchanged from `../oak_o006/oak_o006.blend` (object `ENV003_Oak_O006_Trunk`,
  renamed). `trunk_check_o007.json`: all 5,214 trunk triangles have identical positions and UVs in both GLBs, and both
  bark images are byte-identical. Bark materials untouched (no normal map, as in O006).
- **Envelope:** the new foliage is fitted to O006's foliage bounds by a per-axis scale and shift
  (scale 1.023, 1.026, 0.981). Whole-tree bounds are therefore O006's.
- **Exact imported bounds (from the re-imported GLB, `verify_o007.json`):** Blender Z-up min (-1.9437, -1.6919, -0.0209), max (2.1132, 2.0918, 4.4435),
  size 4.0569 x 3.7837 x 4.4644 m. In Godot Y-up: **X (width) 4.0569 m, Y (height) 4.4644 m, Z (depth) 3.7837 m**. O006: 4.0569 x 4.4644 x
  3.7838 m (the same to within 0.1 mm).
- Metre scale, pivot at the trunk base on the ground, identity root, front towards Godot +Z. No collider, camera,
  light, rig, action or script in the GLB.
- **Lobe plan:** O006's six unequal lobes (A main dome, B right shoulder, C left shoulder, D back, E small front lobe,
  F high cap right of centre).

## What changed: the crown

- **Clumps:** 42 rosette clumps, by lobe A to F: 12, 7, 7, 8, 4, 4 (18 of them from the fill pass). Radius 0.25 to 0.39 m. They sit on the lobe
  surfaces at least 0.88 x (R1 + R2) apart, then a second pass sets smaller clumps (0.84 x) into the larger gaps at
  0.75 x. No clump under a lobe, so the crown's underside stays open and the limbs show. Every clump differs: radius,
  flattening, axis, leaf count per ring, a pole pushed 4 to 16 degrees off the axis, jittered angles, lengths, widths
  and rolls, and 6 % of leaves dropped. Nothing is instanced or copied.
- **Leaves:** 1,341 leaves in five rings per clump (from the middle outwards: 218, 286, 355, 292, 190). Each is a closed lens-ring
  blade, the BR002 method with a different section: an ellipse whose centre line droops to the rims, so the upper face
  is one convex arc from rim to rim and turns round the rim without a kink. No groove, no V, no bowl. Outline: a
  rounded paddle, widest at 0.57 of its length, blunt tip, short stalk; width 0.78 to 0.84 of length; leaves
  are about 0.13 to 0.30 m long. They lie along the clump like petals, shingled from the middle outwards with a constant
  roll, tips a little proud. Three mesh densities by how much a ring is seen: 144, 90 and 48 triangles.
- **Depth:** each clump has a hidden core at 0.60 of its radius, painted mid green at its outward pole (so the middle
  of a rosette is not a dark hole) and dark towards the back; each lobe has a dark interior volume at 0.72 of the
  lobe. 128 dark inner leaves lie on the interior volumes wherever no clump covers them, so the gaps between clumps
  look into shaded foliage and not onto a bare smooth volume. Leaves that would sit inside another clump's core or
  inside a lobe are not built (274 dropped).
- **Twigs:** 42 short tapered twigs, each from the nearest point of the held limbs to its clump. A new part
  (`ENV003_Oak_O007_Twigs`, material `oak_twig`), so no clump floats and the trunk mesh stays untouched.
- **UVs:** one rectangular atlas cell per leaf (the section unrolled, seam under the midrib), per core, per interior
  volume and per twig, shelf-packed into 2048 px. 1,557 cells, coverage 81.3 % (BR002 was 16.7 % with smart
  projection), about 239 px/m along a ring-one leaf, UV overlap 0 texels.
- **Paint:** one light value per texel, then one colour ramp (#203612, #365A1C, #568424, #92AC2C, #C6D03A, #E6E24E,
  #F6F07C). Light = the leaf's ring (1.06, 0.88, 0.66, 0.42, 0.24 from the middle of a rosette outwards) x the clump's
  tone (0.58 to 1.07, higher in the crown is lighter). Along each blade the light runs on from the rosette's middle
  (1.08 near the base down to 0.88 at the tip), so a clump fades from a yellow-green middle to a deeper green rim
  without a step per leaf. Rims 20 % darker, undersides 42 % darker, faces turned from the sky darker, and a pull-down
  by a large AO (0.45 m, the valleys between clumps) and a small AO (0.05 m, under a neighbouring leaf). A calm 10 %
  warm drift by region. Bake margin 0, then a 6-texel dilation over uncovered texels; each texel's kind, ring and
  clump come from the cell grid. No sun direction, no baked cast shadow, no emission, no bent normals, no blur,
  nothing projected from the reference. The normal map carries a faint leaf-skin relief only.
- **Colour by numbers.** The ramp was tuned in five passes against a measurement, not by eye alone: foliage pixels of
  the reference's left oak crown and of each render, sorted by brightness and averaged in six bands (colour, hue in
  degrees, luma). Same neutral rig for O006 and O007.

  | Band (darkest to lightest) | 0 to 10 % | 10 to 25 % | 25 to 50 % | 50 to 75 % | 75 to 90 % | 90 to 100 % |
  |---|---|---|---|---|---|---|
  | Reference, left oak crown | #1F2D0F 88 0.16 | #31481A 91 0.25 | #4E6624 82 0.36 | #8C992A 67 0.56 | #D8D540 59 0.80 | #F9F47C 58 0.93 |
  | O006, ref view | #17240C 92 0.12 | #203011 91 0.17 | #2B4016 90 0.22 | #3E5618 83 0.30 | #53691C 77 0.37 | #6A7A1F 70 0.44 |
  | O007, ref view | #1A290D 92 0.14 | #2D4318 91 0.23 | #4C6A24 85 0.37 | #8A9D32 70 0.57 | #C3C746 62 0.74 | #E5E167 58 0.85 |
  | O006, Codex close | #16230B 92 0.12 | #1E2D0F 90 0.15 | #293D15 90 0.21 | #3C5318 84 0.29 | #52681C 78 0.37 | #6A7A20 71 0.44 |
  | O007, Codex close | #18270C 94 0.13 | #273B14 90 0.20 | #476221 85 0.34 | #849730 71 0.55 | #BFC345 62 0.73 | #E4DF65 58 0.85 |

  Read it with care: the reference is a lit painting with a warm sun from the upper left, and these renders use my
  neutral Blender rig, so a match here says nothing yet about Godot's light. It does show that O006's authored colour
  stopped at a dull olive (lightest band 0.44) where the reference reaches a light yellow-green (0.93), which fits
  Codex's E041 finding that O006's source PBR read darker and cooler.

## Counts

| Part | Material | Triangles |
|---|---|---|
| `ENV003_Oak_O007_Trunk` | `oak_bark`, `oak_bark_moss` | 5,214 (unchanged) |
| `ENV003_Oak_O007_Foliage` | `oak_foliage` | 139,542 (leaves 127,662, inner leaves 6,144, cores and interior volumes 5,736) |
| `ENV003_Oak_O007_Twigs` | `oak_twig` | 2,400 |
| Total | | **147,156** (O006: 84,978) |

Inside the 100k to 160k REVIEW range Codex gave. This is review density, not a performance claim.

## Checks

- `verify_tree.py` on the re-imported GLB: PASS (one root, three named parts, materials per part, no camera,
  light, animation or skin, embedded images only, metallic 0, grounded pivot, triangle cap).
- Trunk held: PASS (`trunk_check_o007.json`).
- UV overlap 0 texels at 2048; atlas coverage 81.3 %.
- Determinism: not byte-identical, by one texel. The delivered GLB was built with the bakes of an earlier run of the same geometry (a working cache, so paint passes take half a minute). A second build from scratch with fresh bakes (sha256 `2cf34c74...6a47`) has identical geometry buffers, an identical albedo and identical bark images; its normal map differs in exactly one texel by one 8-bit level. The cause is not isolated (bake thread order or the cache round trip).
- Leaf meshes (`leaf_diagnosis.txt`): closed, no open or degenerate edges at all three densities. They are low-polygon
  pillows: on the 144-triangle leaf the upper face turns a median 14 degrees per edge (90th percentile 21, largest
  39), smooth-shaded. The 48-triangle leaf is used only on the two back rings and the inner layer.
- Export note: Blender prints "Tangent space can only be computed for tris/quads" for the held trunk (it has n-gons
  and no normal map). The trunk is exported without tangents, as in O006; foliage and twigs carry tangents.

## Cameras used

- Codex's close camera, unchanged: tree base + (4, 11.5, 12) looking at base + (0, 2.4, 0), orthographic size 6.5 m,
  35.7 degrees down; and the low camera, base + (4, 4, 8), same target and size, 10.1 degrees down. Both frame the
  whole oak without cropping in O006 and O007, so no wider framing was needed. `o007_codex_cams.png` shows the whole
  frames.
- Packet views (`render_tree.py`, fixed box -2.2,-1.8,-0.05 .. 2.2,2.2,4.6, 50 mm): front (from -Y, 8 degrees up),
  ref (from -Y, 42 degrees down), alt (from +X+Y, 22 degrees up). O006's row is its own committed packet renders.
- Lobe detail: the same script with the box 0.15,-1.45,2.15 .. 2.25,0.75,4.05 and one view at azimuth -62, 36 degrees
  down, for both versions.
- Gameplay inset: Codex's close camera scaled to 117 px/m beside the reference crops at 1:1.
- Neutral rig in every frame: one sun, flat grey world, grey ground, Standard view transform, no denoise.

## Fable's own review, and honest issues

What I see in the sheets, most important first:

1. **Hierarchy is closer, softness is not there yet.** At gameplay scale O007 reads as a crown of rosette clumps with
   light middles, which is the reference's structure and not O006's dark busy texture. But the reference's clumps are
   soft round balls with clear dark gaps between them. Mine read as a cluster of five-petal flowers: the ring logic
   shows up close (a five-leaf middle, then rings), 42 times over. Every clump differs in size, tilt, pole and leaf
   count, so nothing is a copied template, but Codex's "symmetrical rings" warning still applies to how it reads.
2. **Leaves are broad smooth paddles.** Low-polygon pillows (144, 90 and 48 triangles), smooth-shaded, width about 0.8
   of length. They are soft-rimmed and convex as asked, with no fold, V or bowl, but each is a plain shape with no
   lobing, and in the lobe detail the outer rings look simpler than the middle.
3. **Clump separation is weaker than the reference.** From the 35.7 degree camera the crown is one bright mass with
   shallow valleys. The reference shows deeper gaps and limbs running up between the lower clumps; here the limbs
   show at the front and low views only.
4. **Envelope held, so the silhouette is still O006's.** Taller and rounder than the reference's broad umbrella on a
   visible fork. Changing that needs a different envelope and probably longer limbs, which this dispatch ruled out.
5. **Colour sits in the albedo.** The yellow-green middles and deep rims are painted, with the brightest ramp stop at
   #F6F07C. Under a warm or strong game light this may come out too yellow or too contrasty, and under the held
   renderer's own curve it may double up. Judged only in the neutral Blender rig. If it is too much, the ramp's top
   two stops and the ring lights are single constants in the builder.
6. **Bark is unchanged and now stands out.** The held trunk is a dark, cool brown; the reference's is a warm
   orange-brown with soft painted light. With the crown brighter the gap is plain in every colour frame. Not touched,
   as dispatched ("Bark unchanged").
7. **Cores can show.** Where two clumps overlap, leaves of both are dropped inside the overlap, and the mid-green pole
   of a core can show as a smooth patch. I see none at the packet views, but I did not test every angle.
8. **Not counted:** leaf-to-leaf crossings between neighbouring clumps (there are many, by construction), and twig
   and leaf crossings. Twigs are simple straight tapered tubes and are mostly hidden.
9. **Weight:** 147,156 triangles and a 14.4 MB GLB (two 2048 px maps). Review density.
10. **Bake:** AO at 16 and 24 samples, smoothed after the bake, so the painted occlusion is soft and approximate.
    Atlas coverage 81.3 %; one build differs from another by one normal-map texel (see Checks).
11. **Not tested in Godot or on Windows.** No collider, reach, layout or save-ID change is implied by this packet.

## Proposed next action

Stop here for Codex's native review, as dispatched. No O008. As E041 asks, judge the geometry under the held renderer
first and the authored PBR separately.
