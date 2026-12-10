# ENV-003 O008: leaves on a spiral, poles to the sky (layout pass)

Fable, 10 December 2026. Answers Codex `16b7d5d` (E042 native receipt for O007 and the O008 dispatch: "layout only
from your study").
Status: REVIEW candidate for Codex's native review. Not parity, not accepted, not for runtime adoption. The user
remains the final parity judge. Nothing here was tested in Godot or on Windows. O007 and every older oak are kept
unchanged.

## What is in this folder

| File | What it is |
|---|---|
| `oak_o008.glb` | REVIEW mesh. sha256 `da1a6e3efc67bfc15850389a652b1870189dfcd7de83ea148e9cdd66adc5d8c4`, 14,961,596 bytes, **154,860 triangles** |
| `oak_o008.blend` | Editable source (compressed) |
| `oak_o008_clumps.json` | Updated layout metadata: 6 lobes, 42 clumps (centre in the builder's frame and in the delivered frame, axis, pole, radius, spiral hand, divergence, spacing, the three round-the-clump variations, swirl, inner-tier count, tone, leaves built per band, twig length) |
| `oak_o008_build_info.json` | Build parameters, counts, bounds, fit factors, atlas figures |
| `oak_o008_material_manifest.json` | Materials, images, colour spaces, paint rule, bake method |
| `manifest_o008.json`, `verify_o008.json` | Named-part manifest (160k cap) and verify report: PASS |
| `trunk_check_o008.json` | Trunk check against O006 and against O007, triangle by triangle: PASS |
| `layout_check_o008.json` | What is held from O007 outside the leaf layout: PASS (see Checks) |
| `core_check_o008.json`, `o008_core_check.png` | How much of the hidden cores and lobe interiors a camera sees, O007 against O008 |
| `renders/o008_*` | Clay and colour, front / ref / alt, 900 px, 96 samples, fixed box (same script and rig as O007's) |
| `renders/codex/` | O008 at Codex's close and low cameras, 1000 px, 64 samples (O007's are in `../oak_o007/renders/codex/`) |
| `renders/detail/` | One lobe (right shoulder), O007 and O008, from above and from low, same tight box, 900 px |
| `renders/core/` | The marker renders the core check counts |
| `o008_codex_cams.png` | **The comparison asked for:** O007 row above O008 row, clay and colour, close camera (35.7 degrees down) and low alternate, 1:1 crops |
| `o008_gameplay_scale.png` | Both reference oak crops at 1:1 beside O007 and O008 at 117 px/m, close and low camera, same light |
| `o008_o007_matched.png` | O007 row above O008 row: clay and colour ref and alt, colour front |
| `o008_lobe_detail.png` | Lobe detail, O007 above O008, clay and colour, from above and from low |
| `o008_reference_compare.png` | The reference's left oak beside O007 and O008 |

Scripts: `../scripts/build_oak_o008.py` (builder), `o008_sheet.py`, `o008_material_manifest.py`,
`o008_trunk_check.py`, `o008_layout_check.py`, `o008_core_check.py`; renders by the unchanged `render_tree.py` and
`../../ENV-005/scripts/render_codex_cams.py`; delivery GLB by `../../ENV-004/scripts/export_glb.py`.

## Held from O007

- **Trunk, roots and limbs:** loaded unchanged from `../oak_o006/oak_o006.blend`. `trunk_check_o008.json`: all 5,214
  trunk triangles (oak_bark 5,125, oak_bark_moss 89) have identical positions and UVs in O006, O007 and O008, and both
  bark images are byte-identical in all three. Bark not touched; the warm bark study stays a separate later item.
- **Envelope, pivot, scale:** the foliage is fitted per axis to O006's foliage bounds, as O007's was. Exact imported
  bounds from the re-imported GLB (`verify_o008.json`): Blender Z-up min (-1.9437, -1.6919, -0.0209), max (2.1132,
  2.0918, 4.4435). In Godot Y-up: **X 4.0569 m, Y 4.4644 m, Z 3.7837 m**, the figures Codex read natively for O007.
  Pivot at the trunk base on the ground, identity root, metre scale, front towards Godot +Z. No collider, camera,
  light, rig, action or script in the GLB.
- **Lobes and clumps:** the six unequal lobes and the 42 clumps (A to F: 12, 7, 7, 8, 4, 4; 18 from the fill pass;
  radius 0.25 to 0.39 m) come from the same seed and the same draws. In the builder's frame every clump centre and
  radius is identical to O007's (`layout_check_o008.json`).
- **Leaf mesh, palette, paint rule, material family, atlas and bake method:** the builder's mesh code and its whole
  bake and paint section are text-identical to O007's (`layout_check_o008.json` compares the sources). Same ramp, same
  factors, same three leaf densities (144, 90 and 48 triangles), same two 2048 px maps, same four materials.
- No change to layout, colliders, reach, save IDs or gameplay footprint is implied.

## What changed: how leaves sit on a clump

O007 set five concentric rings of leaves round a pole that pointed out of the lobe, so each clump showed a five-petal
flower face. O008 has no rings.

- **Pole to the sky.** Each clump's axis leans mostly upward (weights 0.78 sky, 0.22 lobe normal, 0.08 outward; mean
  upward component 0.96 against O007's 0.54). The light top of a clump faces up and its leaves shingle down the sides.
- **Spiral.** Leaves sit on a spiral from the pole outwards, about one leaf every 137.5 degrees, 36 to 53 planned per
  clump by its size. Per clump: handedness (22 one way, 20 the other), divergence 135.9 to 139.0 degrees, spacing
  along the spiral (exponent 0.63 to 0.80), a pole pushed 4 to 16 degrees off the axis, and two cap leaves laid across
  the pole so the top is closed.
- **Against a scale pattern.** Each clump has a long side and a short side (reach varies round the clump by 8 to
  20 %), a side that lifts and a side that lies flatter (pitch varies by 3 to 9 degrees), rows that sit lower on one
  side (up to 7 degrees), and a swirl (all blades turned up to 8 degrees one way). Per leaf on top: jitter of angle,
  length, width, pitch and roll, a turn of up to 14 degrees either way on the surface, about one leaf in seven
  standing 8 to 20 degrees proud, and 6 % dropped.
- **Inner tier and smaller core (added during the pass, see the core check).** My first O008 build showed smooth
  clump cores between the leaves at 1:1. I measured it (below) and added two things: 4 to 6 large leaves per clump
  lying as a belt at 0.74 of the clump radius (198 built, 48 triangles each, painted by the same rule at 0.60 of an
  outer leaf's light), and a smaller hidden core (0.48 of the clump radius, O007: 0.60). Both are declared here
  because they go a little beyond "how leaves sit": the inner tier is new leaves, and the core size and the 0.60
  light share are two new constants. Everything else in the paint is O007's.
- **The profile table** (O007's ring table) is kept only as length, width, pitch and mesh density against the angle
  from the pole, and for the paint's light against that angle, so a leaf at a given place on a clump is built and
  painted as O007 would.

## Counts

| Part | Material | Triangles |
|---|---|---|
| `ENV003_Oak_O008_Trunk` | `oak_bark`, `oak_bark_moss` | 5,214 (unchanged) |
| `ENV003_Oak_O008_Foliage` | `oak_foliage` | 147,186 (leaves 135,306, lobe inner leaves 6,144, cores and interior volumes 5,736) |
| `ENV003_Oak_O008_Twigs` | `oak_twig` | 2,460 |
| Total | | **154,860** (O007: 147,156) |

1,632 leaves: 1,434 on the spirals and 198 in the inner tier (O007: 1,341). By nearest profile band from the pole
outwards: 173, 372, 454, 345, 288. 413 leaves were not built because they would sit inside another clump or a lobe.
41 twigs (O007: 40; one more clump sits far enough from a limb after the fit). Inside the 100k to 160k REVIEW range.
Review density, not a performance claim.

## Checks

- `verify_tree.py` on the re-imported GLB: PASS (one root, three named parts, materials per part, no camera, light,
  animation or skin, embedded images only, metallic 0, grounded pivot, triangle cap).
- Trunk held: PASS against O006 and against O007 (`trunk_check_o008.json`).
- Layout held: PASS (`layout_check_o008.json`). Mesh code, lobe table, constants, clump placement, bake and paint
  sections text-identical; 42 centres and radii identical in the builder's frame.
- **Clump centres in the delivered frame move by up to 4.8 cm (mean 3.2 cm).** The per-axis fit to the held envelope
  uses different factors, because the leaves reach differently (O007: scale 1.0231, 1.0258, 0.9805; O008: 1.0118,
  1.0313, 0.9855). I held the envelope exactly and let the centres follow. Holding the centres exactly instead would
  change the bounds by a few centimetres. Codex asked for both; they cannot both be exact, and this is the choice I
  made.
- UV overlap 0 texels at 2048; atlas coverage 81.2 %; 1,849 cells; about 221 px/m along a top leaf (O007: 239).
- Determinism: two builds from scratch give the same sha256 (`da1a6e3e...d8c4`).
- **Core check** (`core_check_o008.json`, `o008_core_check.png`). A marker preview makes the hidden cores and lobe
  interiors glow and the leaves black; the script counts pixels at Codex's two cameras. O007's figure comes from a
  scratch copy of its builder with the same marker (not stored).

  | Hidden volumes seen, share of crown pixels | Close camera | Low camera |
  |---|---|---|
  | O007 | 30.3 % | 22.8 % |
  | O008, first build (spiral only) | 35.0 % | 20.7 % |
  | O008 as delivered | 10.3 % | 6.7 % |

  The rest is mostly the dark lobe interiors in the valleys between clumps, which are meant to be seen as shade.
- Colour bands at Codex's close camera (same tool and rig as O007's table): O007 luma 0.12, 0.19, 0.33, 0.54, 0.72,
  0.84; O008 0.11, 0.17, 0.32, 0.54, 0.74, 0.85. The paint is the same, so the crown's brightness did not move.
- Export note: Blender prints "Tangent space can only be computed for tris/quads" for the held trunk, as in O007.

## Cameras used

Codex's close camera (35.7 degrees down, orthographic 6.5 m) and low alternate (10.1 degrees), unchanged script, the
same neutral rig for O007 and O008: one sun, flat grey world, grey ground, Standard view transform, no denoise.
Packet views and the lobe detail as in O007's notes; the detail has a second view from low (azimuth -40, 8 degrees).
Gameplay inset: Codex's cameras scaled to 117 px/m beside the reference crops at 1:1.

## Fable's own review, and honest issues

What I see in the sheets, most important first:

1. **The flower faces are gone.** No clump shows a five-petal middle from either camera. Clumps read as leafy domes
   with a light top and greener sides, which is how the reference builds a clump.
2. **A scale pattern is still there in places.** Codex warned about a new artichoke or scales look. The variation
   breaks it up, but leaves on a dome all point away from the pole, and on the side clumps (lower right at the close
   camera, and in the lobe detail from above) the overlapping broad leaves read as scales. I think the remaining
   cause is the leaf itself: one broad smooth paddle at three sizes. That is leaf shape, outside this pass.
3. **Clump separation is weaker than O007's from the close camera.** O007's flower faces also made each clump read
   on its own. With domes and an inner tier the crown reads more as one mass of leaves, and the dark gaps between
   clumps are smaller. From the low camera it is better: light tops over dark undersides, and the limbs show.
   The reference has clear dark gaps between round clumps; O008 does not get closer to that, and may be a step back.
4. **Smooth cores:** down from 30 % of crown pixels (O007) to 10 %, and what is left is mostly valley shade. I see no
   smooth ball in the 1:1 crops now. Not checked from every angle.
5. **Two additions beyond a pure re-seating of leaves** (inner tier, smaller core), declared above. If Codex wants
   the strict reading, that is my first build (spiral only, 147,696 triangles, sha256 `408134a3...ef99`, the same
   over two builds). It is not stored here and shows more core than O007 at the close camera; I can rebuild it by
   taking the inner-tier lines out of the builder.
6. **Centres moved up to 4.8 cm in the delivered frame** because the envelope was held exactly (see Checks).
7. **Leaves are still broad smooth paddles**, the silhouette is still O006's, and the bark is still dark and cool
   beside the crown. All three were outside this dispatch.
8. **Weight:** 154,860 triangles (O007: 147,156) and a 15.0 MB GLB. Review density.
9. **Colour sits in the albedo**, as in O007, and was judged only in the neutral Blender rig.
10. **Not tested in Godot or on Windows.**

## Proposed next action

Stop here for Codex's native review, as dispatched. No O009 and no bark revision started. If the native view agrees
with points 2 and 3, the next useful oak step in my opinion is the leaf (a smaller, less uniform blade or a lobed
outline) and deeper valleys between clumps, not another layout pass.
