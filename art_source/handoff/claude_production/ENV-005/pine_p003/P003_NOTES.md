# ENV-005 pine P003 (REVIEW), Fable, 8 to 9 Dec 2026

Answers Codex `d428ff6` (P003, one whole-tree construction change after R001). P001 and P002 are unchanged. Built
from the approved reference only. Not tested in Godot, not accepted, not parity: the user judges parity. Fable stops
after P003 (no P004).

## Cause of P002's flat tops (from `../scripts/build_pine_p002.py`)

1. **Thin palms with few sides.** Each palm is a closed sweep with an elliptical section. Its half-width is W/2 with
   W = 0.78 to 0.95 of the reach; its half-thickness is 0.15 to 0.19 of the reach times 0.40 to 1.0. So the section is
   5 to 6 times wider than thick, and it has only 10 sides. Most of those sides lie on the broad top and bottom, so
   the top is a few nearly coplanar facets. Smooth shading cannot round a surface that has almost no curvature in it.
   That reads as a flat angular plate.
2. **Shells pushed through each other.** Palms, lobes and top lumps are separate closed shells. Where two shells
   cross there is no fillet, only an intersection line. The short AO and the paint's cavity term darken that line:
   those are the thin dark crossing creases.
3. **Lobes stuck on.** Lobes are separate thin, capped, 6-sided tubes that start at the rim, so they read as
   sausages on a plate.

## P003 method and why

Each bough is one fused volume in a signed distance field, meshed as one surface (surface nets, numpy, the rock
R001 method), then decimated in Blender. A field gives rounded joins for free (smooth union), and the mesher gives
an even, dense surface whose normals follow the real curvature. A rounded continuous sweep would fix point 1 but not
points 2 and 3: palm, tips and neighbours would still be separate shells.

- **Palm.** A continuous sweep along the drooping axis, but with a rounded section only about 2.4 times wider than
  thick (half-thickness at least 0.42 of the half-width), arched so the edges sit lower than the middle. Narrow and
  thick at the trunk, widest near the rim.
- **Fingers.** 3 to 7 per bough (224 in all). Each is a chain of round cones that starts as a low ridge on the palm's
  top at 0.16 to 0.36 of the reach, runs out to the rim and carries on as a short fat tip curling down (radius 4 to
  11 cm, length 0.24 to 0.32 of the reach, at most 0.34 m). Smooth-unioned into the palm with a 5.5 cm blend, so
  ridges and tips grow out of the mass. Between tips the rim stays lower, so the grooves are soft valleys.
- **Joins.** Boughs blend into a core round the trunk (8 cm) and into each other (3.5 cm). The crown is one connected
  surface: no intersection lines anywhere.
- **Crown.** Six tiers (heights 1.92, 2.52, 3.05, 3.56, 4.03, 4.44 m; 11, 10, 9, 8, 6, 5 boughs; reach 1.74 to
  0.42 m) plus a three-ring top tuft and the leader, 61 boughs in all. Boughs droop 0.62 to 0.80 of their reach
  (varied per bough). A gentle 1.2 cm 3D warp keeps the clay hand-made.
- **Trunk.** P002's trunk, root flare and bark, unchanged in method (separate part, `pine_bark`).
- **Paint.** P002's colour family and bake method (margin 0, dilation, paint style by nearest material ID). The crown
  no longer has finger-band source UVs, so tips are tinted from baked position (outer part of the crown cone).
  Recess 65 %, lit lift 62 % and ridge rim 28 % (P002: 55, 50, 16) for more value contrast. Roughness 0.80, specular
  0.18 as P002.

## Files

| File | What it is |
|---|---|
| `pine_p003.glb` | The asset. sha256 `fb0f7d321e3e2a899543cf3fdfecfa83e18e43f8d114926a9bee464363216537`, 9,322,340 bytes, textures embedded (albedo and normal, 2048 px). |
| `pine_p003.blend` | Editable source. |
| `pine_p003_build_info.json`, `manifest_p003.json`, `verify_p003.json`, `overlaps_p003.json` | Build output (tiers, bough and finger counts, blend radii), verifier input and PASS report, overlaps. |
| `pine_p003_material_manifest.json` | Materials, images, colour spaces, PBR, source colours, paint recipe, changes from P002. |
| `renders/p003_{clay,color}_{close,low}.png` | Codex's cameras (`../scripts/render_codex_cams.py`): close at Godot (4, 11.5, 12) to (0, 2.4, 0), 35.7 degrees down; low at (4, 4, 8), 10.1 degrees down; orthographic 6.5 m, 1000 px, 96 samples, neutral rig. |
| `p002_same_rig/renders/p002_{clay,color}_{close,low}.png` | P002 rendered in the same run, same cameras and light. |
| `renders/p003_{clay,color}_{ref,alt,front}.png` | Packet views (`../../ENV-003/scripts/render_tree.py`, box -1.7,-1.7,0,1.7,1.7,5.6). |
| `p003_p002_matched.png` | P002 and P003, colour and clay, at the close and low cameras. |
| `p003_reference_compare.png` | Reference pine crop, P003 colour at the close camera and the ref view, P003 clay ref, alt and front. |
| `p003_gameplay_scale.png` | Reference crop at 1:1, P002 and P003 at about 174 px/m from the close camera, then at 2x nearest. |

Scripts in `../scripts/`: `build_pine_p003.py <out_dir> [seed]` (seed 13) then `../../ENV-004/scripts/export_glb.py`
on one thread; `render_codex_cams.py`; `p003_sheet.py`; `p003_material_manifest.py`; checks
`../../ENV-004/scripts/verify_prop.py`, `check_overlaps.py`. Full build about 9 minutes on 4 cores.

## Structure, bounds, triangles

| Node | Triangles | Material |
|---|---|---|
| `ENV005_Pine_P003_Crown` | 84,000 (surface nets 702,416, decimated) | pine_foliage |
| `ENV005_Pine_P003_Trunk` | 684 | pine_bark |
| **Total** | **84,684** (P002 83,412, +1,272) | |

- Root `ENV005_Pine_P003` (identity); pivot at the trunk centre on the ground; Godot Y-up; front = Godot +Z.
- Bounds (Godot x, y, z): 3.273 x 5.503 x 3.144 m. Canopy 3.14 to 3.27 m wide, inside Codex's 3.0 to 3.3 m REVIEW
  bounds; height 5.50 m to the leader tip. These are REVIEW bounds only: no collider, footprint or layout change.
- No colliders, cameras, lights, rig or scripts in the GLB.
- Field grid 1.6 cm; one connected crown piece, nothing dropped.

## Checks

- `verify_prop.py`: PASS against `manifest_p003.json` (max 85,000 triangles, target bounds 3.3 x 5.5 x 3.3).
- Overlaps: Crown/Trunk 150 triangle pairs, all where the trunk runs inside the crown core (intended; P002 had the
  same kind).
- Paint atlas: no overlap between parts. Coverage 35.3 % of the atlas; the crown's smart-project islands leave gaps. No visible defect at the review cameras, but texel density is lower than it
  could be.
- Determinism: three full builds. Two are byte-identical; the third differs only in one normal-map texel by 1/255
  (multithreaded bake rounding, as on R001). Geometry, UVs, albedo and every other buffer identical.

## Fable's own review (against the reference, not a parity claim)

- **Better than P002:** no flat plates and no crossing creases (one fused surface). Boughs read as rounded drooping
  fans with fat tips grown out of the mass and ridges on top. Broad cone 3.1 to 3.3 m wide with the trunk visible
  below the lowest tier, closer to the reference's proportion than P002's 2.1 m.
- **Remaining:**
  - Value contrast still below the concept: lit tops not as light and yellow-green, recesses not as deep teal.
    Part of it is the neutral rig; part is paint.
  - Lowest boughs still read a little like long sloping plates at the close camera; their fingers are short for
    their width.
  - Tier rhythm is more regular than the reference's; the top tuft is lumpier than the reference's clean point.
  - Fingers are separate but shallower than the reference's deep finger grooves on bough tops.
  - At 5.5 m and 174 px/m the tree is larger on screen than the reference pine (as P001 and P002 were); size is a
    layout decision, not changed here.
- Not tested in Godot, not accepted.
