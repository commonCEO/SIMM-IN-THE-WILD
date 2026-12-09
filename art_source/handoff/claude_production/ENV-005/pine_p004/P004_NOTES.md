# ENV-005 pine P004 (REVIEW), Fable, 9 Dec 2026

Answers Codex `703ee18` (P004, one whole-tree pass on P003's fused method, then native review). P001 to P003 are
unchanged. Built from the approved reference only. Not tested in Godot, not accepted, not parity: the user judges
parity. Fable stops after this packet (no P005).

## What changed from P003 and why

P003's native review: each bough was one broad smooth palm with a row of short, nearly equal round fingers on its rim
("green dripping tablecloths"), tiers were level circular skirts, the top was knobbly, and the paint was one
sage/mint value.

Same method underneath: a signed distance field meshed with surface nets as one fused surface, then decimated. No
separate shells, no noise to hide defects. What changed is what goes into the field: each bough is now a hierarchy.

- **Limb.** A short tapered round cone out of the trunk core (0.16 to 0.28 of the bough's reach), rising slightly. It
  carries the sprays, so the bough has a thick rounded join at the trunk.
- **Sprays.** 2 or 3 per bough (97 in all), unequal: one leading spray at full length, the others 0.58 to 0.90 of it,
  fanned over the bough's share of the circle and overlapping at their roots. Each is an arched sweep with a leaf
  outline (narrow at the limb, widest past the middle, tapering to the end) and a rounded thick section, so there is a
  convex ridge from the limb along the top into the tips and a valley between neighbouring sprays. This replaces the
  one broad palm.
- **Tips.** 2 to 4 per spray (271 in all). Each is a tapered chain of round cones that starts as a low ridge on top of
  the spray and runs out past its edge. Lengths 0.16 to 0.40 of the reach, radii varied by plus or minus 20 %,
  different start points and angles. About a quarter curl gently up and out; the rest droop by different amounts.
  Ends taper to about half the radius: softly rounded, not blunt. Blended into the spray (4.5 cm), so they grow out
  of the mass.
- **Tiers.** Six tiers, 8, 7, 6, 5, 5, 4 boughs (42 in all), with unequal gaps round the trunk and bough heights
  staggered by up to 17 cm (less near the top), so a tier is not one horizontal ring. Droop is lower than P003 (0.36
  to 0.56 of the reach) because the sprays carry their own downward curl.
- **Top.** Two small rings of short two-spray boughs and a narrow leader that leans slightly, instead of P003's three
  stacked tuft rings.
- **Process.** The lower two tiers were built and checked in clay at both of Codex's cameras first (`PINE_LOWER=1`),
  then propagated.
- **Trunk.** P003's trunk, root flare and bark, unchanged (separate part, `pine_bark`).
- **Paint.** P003's bake method and colour family, with more ridge-to-recess range: body #2E6650 to #2A6150, recess
  #0F2F2A to #0B2A27, open sky-facing surfaces 50 % towards yellow-green #6A9E57, convex ridge crests (more where they
  face up) 40 % towards #A6C66C. No light direction, blur, projection or painted needles. Roughness 0.80, specular
  0.18 as P003.

## Files

| File | What it is |
|---|---|
| `pine_p004.glb` | The asset. sha256 `987c5e4f953f716e336733d5ae7a031dc3b4090926395802e5e0d0ed8c59ff11`, 9,318,480 bytes, textures embedded (albedo and normal, 2048 px). |
| `pine_p004.blend` | Editable source. |
| `pine_p004_build_info.json`, `manifest_p004.json`, `verify_p004.json`, `overlaps_p004.json` | Build output (tiers, bough, spray and tip counts, blend radii), verifier input and PASS report, overlaps. |
| `pine_p004_material_manifest.json` | Materials, images, colour spaces, PBR, source colours, paint recipe, changes from P003. |
| `renders/p004_{clay,color}_{close,low}.png` | Codex's cameras (`../scripts/render_codex_cams.py`): close at Godot (4, 11.5, 12) to (0, 2.4, 0), 35.7 degrees down; low at (4, 4, 8) to the same target, 10.1 degrees down; orthographic 6.5 m, 1000 px, 96 samples, neutral rig. |
| `p003_same_rig/renders/p003_{clay,color}_{close,low}.png` | P003 rendered in the same run, same cameras and light. |
| `renders/p004_{clay,color}_{ref,alt,front}.png` | Packet views (`../../ENV-003/scripts/render_tree.py`, box -1.7,-1.7,0,1.7,1.7,5.6). |
| `p004_p003_matched.png` | P003 and P004, colour and clay, at the close and low cameras. |
| `p004_reference_compare.png` | Reference pine crop, P004 colour at the close camera and the ref view, P004 clay ref, alt and front. |
| `p004_gameplay_scale.png` | Gameplay-sized inset: reference crop at 1:1, P003 and P004 at about 174 px/m from the close camera, then at 2x nearest. |

Scripts in `../scripts/`: `build_pine_p004.py <out_dir> [seed]` (seed 17) then `../../ENV-004/scripts/export_glb.py`
on one thread; `render_codex_cams.py`; `p004_sheet.py`; `p004_material_manifest.py`; checks
`../../ENV-004/scripts/verify_prop.py`, `check_overlaps.py`. Full build about 9.5 minutes on 4 cores.

## Structure, bounds, triangles

| Node | Triangles | Material |
|---|---|---|
| `ENV005_Pine_P004_Crown` | 84,000 (surface nets 525,436, decimated) | pine_foliage |
| `ENV005_Pine_P004_Trunk` | 684 | pine_bark |
| **Total** | **84,684** (same as P003) | |

- Root `ENV005_Pine_P004` (identity); pivot at the trunk centre on the ground; Godot Y-up; front = Godot +Z.
- Bounds (Godot x, y, z): 3.032 x 5.493 x 3.257 m (Blender min -1.354, -1.546, 0; max 1.678, 1.711, 5.493). Inside
  Codex's 3.0 to 3.3 m REVIEW width and depth at about 5.5 m. REVIEW bounds only: no collider, footprint, layout or
  scale change.
- No colliders, cameras, lights, rig or scripts in the GLB.
- Field grid 1.6 cm; one connected crown piece, nothing dropped.

## Checks

- `verify_prop.py`: PASS against `manifest_p004.json` (max 85,000 triangles, target bounds 3.3 x 5.5 x 3.3).
- Overlaps: Crown/Trunk 125 triangle pairs, all where the trunk runs inside the crown core (intended, as P003).
- UV: one atlas over both parts, 0 overlapping texels between parts. Coverage 33.6 % of the atlas (P003 35.3 %); the
  crown's smart-project islands leave gaps, so texel density is lower than it could be.
- Determinism: two full builds in parallel. They differ only in one normal-map texel by 1/255 (multithreaded bake
  rounding, as P003 and R001). Geometry, UVs, albedo and every other buffer identical.

## Fable's own review (against the reference, not a parity claim)

- **Better than P003:** no broad featureless palms and no even scalloped hem. Each bough reads as two or three
  separate sprays with tapered tips of different lengths, some curling up. Tiers no longer read as level rings. The
  top is a narrower point with a leaning leader. Recesses are deeper teal.
- **Worse than P003 or still open:**
  - The crown reads busier and less layered than the reference. The reference keeps clear tier shelves with rows of
    long drooping tips; P004's staggering and up-curling tips blur that, especially at the close camera.
  - The lowest tier is narrower relative to the tiers above than in P003, so more trunk shows under the crown at the
    low camera, and the silhouette is slightly ragged on one side.
  - Some tip ends catch the ridge colour as small light spots at the close camera.
  - Value contrast is still below the concept: lit ridges are not as light and yellow as the reference, though part
    of that is the neutral rig.
  - At 5.5 m and 174 px/m the tree is larger on screen than the reference pine (as P001 to P003); size is a layout
    decision, not changed here.
- Suggested direction if Codex wants another pass: keep sprays and tapered tips, but reduce the up-curl share and the
  height stagger so the tier shelves read again, and give the lowest tier more reach.
- Not tested in Godot, not accepted.
