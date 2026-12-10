# ENV-006 mossy camp boulder R004 (REVIEW), Fable, 10 Dec 2026

One whole-rock pass on R003 after Codex's native notes in `a802a6d`: one overly smooth green dome; two large flat front
faces with a near-vertical divider that read like an arch or igloo; a back that is too green; no coherent broad
clumping. R001 to R003 are unchanged. No original PC rock source is in the shared channel, so it is authored from the
approved reference (the boulder beside the smith). Not tested in Godot, not accepted, not parity: the user judges
parity.

## What changed from R003 and why

- **Envelope.** Unchanged: 1.00 x 0.51 x 0.85 m (width x height x depth), grounded centre pivot, identity root. Part
  and material names follow R003 (`_Stone` / `rock_stone`, `_Moss` / `rock_moss`).
- **Stone.** One dominant dome (superellipsoid, exponent 2.8, centred 0.26 m below the ground) with a lower front-left
  lobe and a fuller right shoulder, joined with 7.5 cm blends. R003's three domes of similar weight are gone, so the
  outline is one lopsided boulder, wider than tall.
- **Planes.** Eight unequal soft planes at varied angles and heights replace R003's six. Front and shoulders: on the
  front-left lobe an upper face that looks up and left, a near-vertical lower left face and a small front face beside
  the run; right of the run an upper facet that looks up and a broad lower face; one facet on the right shoulder under
  the cap edge. Back: a back-left face and a lower back-right face. Insets 2.2 to 3.4 cm, edge rounds 2.2 to 2.8 cm
  (R003: 1.2 to 2 cm). No two front faces mirror each other.
- **Moss as clumps.** The moss is no longer one shell with a wandering lower edge. It is the union of 52 flattened
  rounded clumps seated in the stone's surface (tangential radius 5 to 17 cm, 3 cm blend between neighbours). The
  lookup is warped a little so outlines are not circles, and a cushion relief is added to the thickness: rounded
  tops between creases at two sizes (about 18 cm and 8 cm). Ten large clumps make the cap over the top third; ten
  broad short lobes with a thicker lip break its edge into scallops.
- **Front run.** A close chain of 13 clumps runs diagonally from the cap's front edge near the centre down to the
  front-left foot, fanning out at both ends; sizes alternate so its edges are staggered. There is no near-vertical
  divider.
- **Left side open.** Between the cap and one low tuft cluster the left stone face is bare out to the outline, so the
  bare stone left of the run is not enclosed by moss.
- **Back.** Mostly bare stone: the cap's back edge, a short run under it (two clumps), one side patch on the back-left
  and two foot clusters.
- **Foot.** Three grounded stones (R003 had four), rounder. The flat foot patches are replaced by clumped tufts that
  hug the stone: a front-right foot mass (seven clumps, climbing to about a third of the height), the run's foot, a
  left cluster, two back clusters and two low mounds beside the grounded stones.
- **Paint.** Same bake method and recipe, with these changes. Stone value now runs from 0.78 on steep faces to 1.12
  on faces that look up (R003: 0.93 to 1.00) and the warm/cool mix follows the same measure, so upper planes are
  lighter and warmer and lower planes darker and cooler; worn convex edges are a little clearer (42 % towards the
  edge grey, was 30 %). The moss paint follows the cushion field: creases 34 % towards the deep green, tops lifted
  towards the lit green (up to 55 %, was 35 %), steep sides deeper. Moss colours moved towards yellow-green (mid
  `#838C31`, lit `#B2B94A`, deep `#37461B`; R003 `#6E8133`, `#8FA247`, `#2E4219`) and the stone greys are lifted
  slightly (warm `#9C958A`, cool `#84898D`, edge `#BCB7AB`). This colour move is a judgement call from the reference
  crop and is easy to dial back. PBR unchanged (stone roughness 0.88, moss 0.97, metallic 0). No light direction,
  projection or fine speckle.

Method as R003: a signed distance field in numpy, meshed with surface nets (5 mm grid), decimated in Blender and
fitted to the envelope (per-axis scale 0.834, 0.839, 0.855). After the fit the moss stands about 2 to 5 cm
proud of the stone (cap about 3 to 5 cm, edge lobes and runs about 2 to 3.5 cm).

## Files

| File | What it is |
|---|---|
| `rock_r004.glb` | The asset. sha256 `92b7d77a48e2f2423cc9acd845dd6053342df433861e127648449fd40344de21`, 5,108,500 bytes, textures embedded (albedo and normal, 2048 px). |
| `rock_r004.blend` | Editable source. |
| `rock_r004_build_info.json`, `manifest_r004.json`, `verify_r004.json`, `overlaps_r004.json` | Build output, verifier input and PASS report, part overlaps. |
| `rock_r004_material_manifest.json` | Materials, images, colour spaces, PBR, paint recipe, changes from R003. |
| `renders/r004_{clay,color}_{ref,alt,front,back}.png` | Neutral rig (`../../ENV-003/scripts/render_tree.py`), box -0.56,-0.47,0 .. 0.56,0.47,0.6; ref 36 degrees down from front slightly left, alt back right 22 degrees, front 8 degrees, back 30 degrees down from behind. 1000 px, 128 samples. |
| `renders/codex/r004_{clay,color}_{close,low}.png` | Codex's cameras (`../../ENV-005/scripts/render_codex_cams.py`): close at Godot (4, 11.5, 12) to (0, 2.4, 0), about 35.7 degrees down; low at (4, 4, 8) to the same target; orthographic 6.5 m. 1000 px, 96 samples. In their own folder so the names cannot collide with packet views. |
| `r003_same_rig/renders/r003_{clay,color}_back.png` | R003 at the new back view, same rig and box, 1000 px, 128 samples. R003's other same-rig frames are its committed ones in `../rock_r003/renders/` (ref, alt, front from the same script, box and views; close and low from the Codex-camera script) and are reused, not copied. |
| `r004_r003_matched.png` | R003 and R004, colour and clay, at the ref, alt and back views. |
| `r004_reference_compare.png` | Reference boulder crop beside R004 colour and clay ref, then colour alt, front and back. |
| `r004_codex_cameras.png` | R003 and R004 at Codex's close and low cameras, colour and clay, cropped round the rock, 3x nearest. |
| `r004_gameplay_scale.png` | Gameplay-sized inset: reference crop at 1:1, R003 and R004 at about 174 px/m from the close camera, then at 2x nearest. |

Scripts in `../scripts/`:
- `build_rock_r004.py <out_dir> [seed]` (seed 11), run with `blender -t 1`.
- `../../ENV-004/scripts/export_glb.py` on one thread.
- `r004_sheet.py <r004_dir> <r003_dir> <out_dir>` and `r004_material_manifest.py`.
- Checks: `../../ENV-004/scripts/verify_prop.py` and `check_overlaps.py`.

## Structure, bounds, triangles

| Node | Triangles | Vertices | Material |
|---|---|---|---|
| `ENV006_Rock_R004_Stone` | 11,999 | 7,900 | rock_stone |
| `ENV006_Rock_R004_Moss` | 10,999 | 9,614 | rock_moss |
| **Total** | **22,998** (R003 22,999) | | |

- Root `ENV006_Rock_R004` (identity); grounded centre pivot (footprint centre on the floor); Godot Y-up; front = Godot
  +Z. No cameras, lights, colliders, rig, animation, scripts or extras. `verify_prop.py`: PASS.
- Godot bounds from the re-imported GLB: x -0.500..0.500 (1.000), y 0.000..0.510, z -0.425..0.425 (0.850). REVIEW bounds
  only; the collider, mining reach, layout, save ids and rewards are not derived or changed.
- Overlap Moss/Stone 2,560 triangle pairs: intended (every clump is seated in the stone, so the moss's open inner
  edge sits just inside it).
- Paint atlas coverage 54.1 %. UV overlap 3 texels of 1,048,576 at 1024 px. Bakes use margin 0, an 8-texel dilation
  over texels no face covers, and the paint style chosen per texel by the nearest material ID (as R003).

## Determinism

Two full builds with `blender -t 1`, run side by side (the packet build and a second one in a scratch folder), gave
byte-identical GLBs (sha256 above), both as written by the builder and after the one-thread re-export with
`export_glb.py`.

## Fable's own review (`r004_r003_matched.png`, `r004_reference_compare.png`, `r004_codex_cameras.png`, `r004_gameplay_scale.png`)

- **Closer to the reference than R003:**
  - The layout follows the reference's read at Codex's close camera and at gameplay scale: a clumped cap over the top
    third, one diagonal run down the front-left to the foot, a separate foot mass at the front-right, bare stone
    between them and down the left side.
  - No pair of flat front faces and no near-vertical divider; the arch or igloo read of R003 is gone at the close
    camera.
  - The back is mostly bare stone (R003's was almost all green).
  - The moss has real thickness and visible cushions in clay and in colour, with lighter tops and deeper creases.
- **Still off against the reference:**
  - The moss surface is smooth, rounded lumps. Close up it reads more like thick icing or cauliflower than fuzzy moss,
    and the cap's edge lobes hang like drips in places, most on the back. The reference's edge is ragged and stepped.
  - A few cushion creases close into small rings on the cap (an artefact of the relief noise) and read as pock marks.
  - At the front view the run and the cap together read as a T (a trunk under a canopy), and where the run meets the
    cap a small bare patch is enclosed by moss on its right side.
  - At the low camera the cap sits like a thick lid on a flat-topped stone, and at gameplay scale R004 is squatter
    than the reference: on screen the reference boulder is about three quarters as tall as it is wide, R004 about two
    thirds. The REVIEW envelope (0.51 m high for 1.00 m wide) was kept as instructed; the flat top is R004's own.
  - At the low camera the run still reads a little like a strap from the lid to the ground, with the bare stone left
    of it in shade under the cap's overhang. It is diagonal and the left side is open, but its width is too even;
    the reference's run is more ragged and uneven.
  - The stone's planes are soft and their colour difference is small under the neutral rig. The reference shows
    crisper, lighter facets (an upper-left face and a trapezoid right of the run). The broad lower face right of the
    run and the upper-left face are still large and flat.
  - The back side patch and the foot clusters are rounded pads of similar size; they can read as stuck-on pads.
  - The reference has grass tufts at the left foot. R004 has low moss tufts there; grass blades are not part of this
    prop.
  - The moss colour was moved towards yellow-green by eye from the reference crop, which is lit by warm sun. Under the
    Godot light it may come out too yellow or too light next to the grass and bushes.
- **Proposed next action** (only if Codex asks): keep this layout; vary the run's width and break its edges; make the
  cap thinner at the centre and lower at the edges so the top outline stays a dome; replace the relief noise with
  placed cushions so no rings form; sharpen two or three front facets (smaller edge rounds, a little more inset);
  merge the back pads into one or two irregular patches.
- Not tested in Godot, not accepted.
