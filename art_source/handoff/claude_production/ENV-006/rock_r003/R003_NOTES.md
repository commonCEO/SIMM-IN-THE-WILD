# ENV-006 mossy camp boulder R003 (REVIEW), Fable, 10 Dec 2026

Answers Codex `b02102c` (R003 queued after the pine tip gate) and `1bda273` (R003 current). One coherent refinement of
R002; R001 and R002 are unchanged. No original PC rock source is in the shared channel, so it is authored from the
approved reference (the boulder beside the smith). Not tested in Godot, not accepted, not parity: the user judges
parity. Fable stops after R003 for native review (no R004, no second prop). P005 comes next, as `1bda273` allows.

## What changed from R002 and why

Codex E034 on R002: the close view reads as a cut-off cone with a flat top, a bare window enclosed by a moss handle, a
straight long tongue and separate foot beads. Shape first, then moss:

- **Envelope.** Unchanged: 1.00 x 0.51 x 0.85 m (width x height x depth), grounded centre pivot, identity root.
- **Dome.** The three unequal masses (front-right A, lowest front-left B, highest back C) are now rounded domes
  (superellipsoids, exponent 2.1 to 2.4, centred 0.30 to 0.40 m below the ground) instead of tapered boxes. They
  overlap heavily and join with a 5 to 6.5 cm blend, so the upper third is one asymmetric dome with its peak towards
  the back and a little right, and there is no manufactured slot between the masses.
- **Stone planes.** Six unequal weathered planes replace R002's nine dome-wide cuts, on the lower sides and shoulders
  only: the broad front face of A (sloping up), A's right shoulder, B's front face, a small face on B's left, a
  back-left face and a narrow back-right face on C. Each is placed by finding the masses' surface at its own height
  (0.09 to 0.16 m before the fit) and moving in 3 to 5 cm, with a 1.2 to 2 cm rounded edge. Because the normals are near
  horizontal, each cut ends below the dome's shoulder and none clips the upper outline.
- **Moss blanket.** One shell over the whole top: no enclosed bare hole. Its lower edge is a height that wanders in
  large lobes, lower over the back and the right shoulder and down the creases. The planes are the stone windows,
  bare to unequal degrees (the two front faces and B's left face mostly bare, the back-left face broken, the
  back-right face mostly overgrown), and the blanket overgrows each face's top.
- **Front.** The long, narrow R002 tongue with a gap is gone. In its place a broad, uneven run (about 10 to 20 cm wide,
  wider at the foot) goes down the crease between the two front stones and joins the front-left foot patch, so the
  front reads as two bare stones with moss between them, as in the reference.
- **Foot.** Three connected low patches replace the five round clumps: one along the front-left, one round the
  front-right corner, one small back-left. Each is a chain of flattened blobs joined with a 6 cm blend, about 2 to 3 cm
  high, lumpy, wrapping the four grounded chips (their tops stay bare) and climbing a few centimetres up the stone.
- **Paint and PBR.** R002's recipe, colours, bake and PBR unchanged (restrained warm and cool grey stone, roughness
  0.88; muted moss, roughness 0.97). No light direction, projection or fine speckle.

Method as R002: a signed distance field in numpy, meshed with surface nets (5 mm grid), decimated in Blender and
fitted to the envelope (per-axis scale 0.812, 0.820, 0.803). Moss shell thickness is about 2 to 30 mm after the fit.

## Files

| File | What it is |
|---|---|
| `rock_r003.glb` | The asset. sha256 `30d5ff78c8e4904fd5ffe15f0088ef20cb903000d0a33e84721f010d2158b492`, 5,180,756 bytes, textures embedded (albedo and normal, 2048 px). |
| `rock_r003.blend` | Editable source. |
| `rock_r003_build_info.json`, `manifest_r003.json`, `verify_r003.json`, `overlaps_r003.json` | Build output, verifier input and PASS report, part overlaps. |
| `rock_r003_material_manifest.json` | Materials, images, colour spaces, PBR, paint recipe, changes from R002. |
| `renders/r003_{clay,color}_{ref,alt,front}.png` | Neutral rig (`../../ENV-003/scripts/render_tree.py`), box -0.56,-0.47,0 .. 0.56,0.47,0.6; ref 36 degrees down from front slightly left, alt back right 22 degrees, front 8 degrees. 1000 px, 128 samples. |
| `renders/r003_{clay,color}_{close,low}.png` | Codex's cameras (`../../ENV-005/scripts/render_codex_cams.py`): close at Godot (4, 11.5, 12) to (0, 2.4, 0), low at (4, 4, 8) to the same target; orthographic 6.5 m, 1000 px, 96 samples. |
| `r002_same_rig/renders/r002_*` | R002 rendered in the same run with the same rig, box and cameras. |
| `r003_r002_matched.png` | R002 and R003, colour and clay, at the ref and alt views. |
| `r003_reference_compare.png` | Reference boulder crop beside R003 colour and clay ref, colour alt and front, clay alt. |
| `r003_gameplay_scale.png` | Gameplay-sized inset: reference crop at 1:1, R002 and R003 at about 174 px/m from the close camera, then at 2x nearest. |

Scripts in `../scripts/`:
- `build_rock_r003.py <out_dir> [seed]` (seed 11), run with `blender -t 1`.
- `../../ENV-004/scripts/export_glb.py` on one thread.
- `r003_sheet.py` and `r003_material_manifest.py`.
- Checks: `../../ENV-004/scripts/verify_prop.py` and `check_overlaps.py`.

## Structure, bounds, triangles

| Node | Triangles | Vertices | Material |
|---|---|---|---|
| `ENV006_Rock_R003_Stone` | 12,000 | 8,310 | rock_stone |
| `ENV006_Rock_R003_Moss` | 10,999 | 10,663 | rock_moss |
| **Total** | **22,999** (R002 22,997) | | |

- Root `ENV006_Rock_R003` (identity); grounded centre pivot (footprint centre on the floor); Godot Y-up; front = Godot
  +Z. No cameras, lights, colliders, rig, animation, scripts or extras.
- Godot bounds from the re-imported GLB: x -0.500..0.500 (1.000), y 0..0.510, z -0.425..0.425 (0.850). REVIEW bounds
  only; the collider, mining reach, layout, save ids and rewards are not derived or changed.
- Overlap Moss/Stone 2,677 triangle pairs: intended (the moss shell's open inner edge and the foot patches sit just
  inside the stone).
- Paint atlas coverage 49.2 %. UV overlap 38 texels of 1,048,576 at 1024 px. Bakes use margin 0, an 8-texel dilation
  over texels no face covers, and the paint style chosen per texel by the nearest material ID (as R002).

## Determinism

Two full builds with `blender -t 1`, run side by side, gave byte-identical GLBs (sha256 above).

## Fable's own review (`r003_r002_matched.png`, `r003_reference_compare.png`, `r003_gameplay_scale.png`)

- **Better than R002:**
  - The top is a rounded asymmetric dome at every view; the cut-off cone and flat top are gone, most clearly at alt.
  - Moss is one blanket over the top and down the back and right shoulder; no enclosed bare window, no handle.
  - The front reads as two bare stones with moss in the crease between them, joined to the foot.
  - The foot moss is three connected patches, not beads.
- **Still off against the reference:**
  - The front run has straight, near-vertical edges where it meets the two bare faces, so at the front and low views
    it reads a little like a leg under an arch, with the bare faces in shade under the blanket's edge.
  - The bare front faces are large and very flat. The reference shows several smaller grey faces with moss between
    them, so the stone looks more broken.
  - The back is now almost entirely green: the back-left window is small and the back-right face is mostly covered.
    The brief asked to keep some broad back planes bare.
  - The blanket's surface is smooth. The reference moss has soft clumped volume with lighter tops.
  - The foot patches are low and flat. The reference's foot moss is fuller and runs into the grass.
  - The bare stone reads cool blue-grey under the neutral rig, as R002 did. Codex found the grey restrained under the
    Godot light.
- **Proposed next action** (only if Codex asks): split each front face into two or three smaller unequal faces with
  moss in the gaps; give the front run irregular, sloping edges and let it fan out into the blanket; open one or two
  broad windows on the back and left shoulder; add clumped thickness to the blanket's top surface.
- Not tested in Godot, not accepted.
