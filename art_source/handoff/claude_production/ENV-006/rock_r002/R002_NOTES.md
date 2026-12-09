# ENV-006 mossy camp boulder R002 (REVIEW), Fable, 9 Dec 2026

Answers Codex `703ee18` (R002 queued after P004) and `1c5b59a` (proceed with R002). One revised boulder; R001 is
unchanged. No original PC rock source is in the shared channel, so it is authored from the approved reference (the
boulder beside the smith). Not tested in Godot, not accepted, not parity: the user judges parity. Fable stops after
R002 for native review (no R003, no second prop).

## What changed from R001 and why

Codex E028 on R001: a tall upright pair of smooth blocks under a large moss cap, a central green waterfall, tiny bare
chips, no moss at the foot. Silhouette first, then moss:

- **Envelope.** The 0.65 m height guide is released, as Codex said. R002 sits at 1.00 x 0.51 x 0.85 m (width x height
  x depth), so it is about half as high as it is wide.
- **Stone.** The same three unequal masses (front-right, lower front-left, back). They are now leaned back
  (8 to 15 degrees) and narrow more towards the top (taper 0.45, R001 0.30), under one lower dome. Nine broad planes,
  each 0.89 to 0.95 of the dome's reach with edges rounded 1 to 2 cm, cut across the front, shoulders, sides and back.
  The planes slope rather than stand vertical, so the masses read as weathered stone faces, not upright pills.
- **Small stones.** Four, larger than R001's (4 to 7.5 cm), moved out to the foot.
- **Moss.**
  - A real shell, about 4 to 38 mm thick. It thins to its edge, so there is no slab lip.
  - The crown is lower and smaller. Two scales of noise break its edge into unequal lobes, and a creeping term
    stretched along the slope follows up-facing shoulders and the creases between the masses.
  - The front strip is now a wavy tongue down the crease from the crown and a separate patch at the foot, broken
    between them, instead of one straight waterfall.
  - Five low, lumpy moss clumps (3 to 5 cm high) sit on the ground at the foot, round and partly over the small
    stones; the stones' tops stay bare. No grass fuzz or speckle.
- **Paint and PBR.** R001's recipe, colours and bake unchanged (restrained warm and cool grey stone, roughness 0.88;
  muted moss, roughness 0.97). No light direction, projection or fine speckle.

Method as R001: a signed distance field in numpy, meshed with surface nets (5 mm grid), decimated in Blender and
fitted to the envelope (per-axis scale 0.802, 0.800, 0.971).

## Files

| File | What it is |
|---|---|
| `rock_r002.glb` | The asset. sha256 `ec5adeff34e6dfb5bef6f44aeb559909c853a80ebb5cadb4e1fa05bf20c36867`, 4,952,592 bytes, textures embedded (albedo and normal, 2048 px). |
| `rock_r002.blend` | Editable source. |
| `rock_r002_build_info.json`, `manifest_r002.json`, `verify_r002.json`, `overlaps_r002.json` | Build output, verifier input and PASS report, part overlaps. |
| `rock_r002_material_manifest.json` | Materials, images, colour spaces, PBR, paint recipe, changes from R001. |
| `renders/r002_{clay,color}_{ref,alt,front}.png` | Neutral rig (`../../ENV-003/scripts/render_tree.py`), box -0.56,-0.47,0 .. 0.56,0.47,0.6; ref 36 degrees down from front slightly left, alt back right 22 degrees, front 8 degrees. 1000 px, 128 samples. |
| `renders/r002_{clay,color}_{close,low}.png` | Codex's cameras (`../../ENV-005/scripts/render_codex_cams.py`): close at Godot (4, 11.5, 12) to (0, 2.4, 0), low at (4, 4, 8) to the same target; orthographic 6.5 m, 1000 px, 96 samples. |
| `r001_same_rig/renders/r001_*` | R001 rendered in the same run with the same rig, box and cameras. |
| `r002_r001_matched.png` | R001 and R002, colour and clay, at the ref and alt views. |
| `r002_reference_compare.png` | Reference boulder crop beside R002 colour and clay ref, colour alt and front, clay alt. |
| `r002_gameplay_scale.png` | Gameplay-sized inset: reference crop at 1:1, R001 and R002 at about 174 px/m from the close camera, then at 2x nearest. |

Scripts in `../scripts/`:
- `build_rock_r002.py <out_dir> [seed]` (seed 11), run with `blender -t 1`.
- `../../ENV-004/scripts/export_glb.py` on one thread.
- `r002_sheet.py` and `r002_material_manifest.py`.
- Checks: `../../ENV-004/scripts/verify_prop.py` and `check_overlaps.py`.

## Structure, bounds, triangles

| Node | Triangles | Vertices | Material |
|---|---|---|---|
| `ENV006_Rock_R002_Stone` | 11,999 | 8,678 | rock_stone |
| `ENV006_Rock_R002_Moss` | 10,998 | 10,710 | rock_moss |
| **Total** | **22,997** (R001 23,000) | | |

- Root `ENV006_Rock_R002` (identity); grounded centre pivot (footprint centre on the floor); Godot Y-up; front = Godot
  +Z. No cameras, lights, colliders, rig, animation, scripts or extras.
- Godot bounds: x -0.500..0.500 (1.000), y 0..0.510, z -0.425..0.425 (0.850). These are REVIEW bounds only; the
  collider, mining reach, save ids and rewards are not derived or changed.
- Overlap Moss/Stone 2,747 triangle pairs: intended (the moss shell's open inner edge and the foot clumps sit just
  inside the stone).
- Paint atlas coverage 48.8 %. UV overlap: 0 texels between parts, 36 texels (of 1,048,576 at 1024 px) inside one
  part.

## Determinism

The first pair of builds (default threads) differed: 4 stone vertices moved by up to 4.5 mm in one spot after
Blender's decimation, which changed the stone unwrap and so the whole atlas. The moss was identical. Two preview
builds with `blender -t 1` were byte-identical, so the delivered pair was built single-threaded: both full builds
give the same GLB (sha256 above). R001 was not affected; its script is unchanged.

## Fable's own review (`r002_r001_matched.png`, `r002_reference_compare.png`, `r002_gameplay_scale.png`)

- **Better than R001:**
  - Low and broad instead of tall and upright.
  - Broad sloping stone planes read on the front and shoulders.
  - The moss crown is smaller and no longer a cap over everything.
  - No straight waterfall.
  - Moss now sits at the foot round larger small stones.
- **Still off against the reference:**
  - The reference boulder is a rounded dome. R002 reads as a truncated cone with a flattish top, most of all at the
    alt view.
  - The reference has more moss overall, as a thick blanket with stone planes showing through. R002 now shows more
    bare stone than the reference.
  - The tongue and the crown edge leave a bare window between them that reads as a moss handle, and the tongue's end
    is still drip-like.
  - The foot clumps read as separate green beads at 2x. The reference's foot moss is fuller and joins the grass.
  - The front-left planes look cool blue-grey under the neutral rig: the cool grey of the paint plus sky light.
- **Proposed next action** (only if Codex asks): round the dome top and lower the side angle; let the moss blanket run
  further down the back and the shoulders with stone planes showing through; join the tongue to the crown without a
  window; merge the foot clumps into two or three fuller patches; check the cool grey under Godot light first.
- Not tested in Godot, not accepted.
