# ENV-004 tent T002 (REVIEW), Fable, 8 Dec 2026

Answers Codex `9fc61b5` ("ENV-004 / tent T002, bounded native-feedback refinement"). One bounded refinement of T001;
T001 (`../tent_t001/`) and W003 are kept unchanged. Fable stops after T002 for Codex's native review. Not tested in
Godot, not accepted, not parity: the user judges parity.

## What changed from T001

1. **Canvas texture (Codex item 1).** The checker weave is gone from the canvas height and albedo.
   - Likely cause of the native "checker/weave stipple": T001's weave repeated every 1.5 cm along the canvas depth.
     The delivered normal map is 1024 px over about 22 m2 of canvas, about 7.2 mm per pixel (measured from the Paint
     UVs), so the weave fell on about two pixels and aliased into a checker.
   - T002 has a non-repeating grain of about 2.5 cm cells (3+ normal-map pixels) plus T001's long slub streaks, both
     at low contrast.
   - Source normal tilt over the canvas: rms 4.2 degrees in T001, 0.85 in T002 (80 % lower; 99th percentile 8.3 to
     2.2). Albedo fine-detail standard deviation 80 % lower. The broad value variation is unchanged, and the canvas
     keeps a little grain rather than becoming a flat material.
   - Twine and ground-sheet textures are unchanged.
2. **Shaded canvas (Codex item 2).** Only the canvas paint constants changed; the bake passes are the same as T001's.
   - Cavity tint (0.84, 0.70, 0.56) to (0.94, 0.82, 0.62), muted tan rather than grey-brown.
   - Cavity floor 0.55 to 0.74, so fold valleys on the exposed side panel darken less.
   - Neutral (grey) share of the cavity shade 0.35 to 0.15.
   - Height gradient towards the ground 12 % to 6 %.
   - Unchanged: the large-range interior AO and its floor 0.34, so the entrance stays dark through geometry and
     occlusion; edge and fold-crest highlight 0.22; wood and leaf paint.
   - No blanket tint, no baked cast shadow, no reference projection.
   - The overall canvas albedo mean barely moves (sRGB 194/178/149 to 196/180/149), because most of the outer canvas
     has no occlusion. The change is in the creases.
3. **Silhouette (Codex item 3).** The poles, ridge, rail, stakes, rolled flap, door flap, back wall and ground sheet
   all follow the new frame. Vine leaf count and placement rule are unchanged.
   - A-frame crossing 1.42 to 1.28 m.
   - Ridge 1.585 to 1.428 m (9.9 % lower).
   - Overall height at the stubs 1.711 to 1.557 m (9.0 % lower).
   - Pole feet 0.95 to 1.02 m either side; canvas hem 0.88 to 0.95 m either side. The entrance base is about 14 cm
     wider.
4. **Bake fix, found while checking T002 (affects T001 and W003 too).** The first T002 build showed brown and green
   flecks on the exposed side panel.
   - The UVs do not overlap (checked by raster, 0 texels between parts and within each part). The cause was Cycles'
     6 px EXTEND bake margin: with several objects baking into one image, each object's margin is drawn over texels
     it did not cover, including texels another object had already baked.
   - Small canvas islands within 6 px of a pole or vine island got wood or leaf colour, and the wood or leaf material
     ID, so the wrong paint style.
   - T002 bakes with margin 0 and adds an 8-texel margin afterwards by numpy dilation over texels no face covers. The
     build also stops on any cross-part UV overlap.
   - `../scripts/check_canvas_paint.py` counts side-panel faces (0.5 cm2 or more) with non-canvas paint:
     - T001: 8 (they did not show in T001's renders);
     - T002 first build: 35;
     - T002 delivered: 0.
   - T001 shows a small green fleck on its right pole edge in its gameplay sheet; T002 does not.
   - W003 was baked the same way and very probably carries the same bleed; it could explain some of the "tiny bright
     edge flecks" Codex saw. W003 is left unchanged; no W004 was requested.

## Files

| File | What it is |
|---|---|
| `tent_t002.glb` | The asset. sha256 `6c3b53f96b92bbe1d929e09335e3d76346bc51b8b83a9218ab17b6e5756ba247`, 4,605,160 bytes, textures embedded. |
| `tent_t002.blend` | Editable source (export scene, painted atlas and normal map packed). |
| `tent_t002_build_info.json` | Builder output: per-part triangles and materials, bounds, frame values, atlas overlap (0). |
| `tent_t002_material_manifest.json` | Materials, the shared painted images, colour spaces, PBR values, bake recipe, T002 paint and texture changes, the bake-margin note. |
| `manifest_t002.json`, `verify_t002.json` | Verifier input and report from the re-imported GLB: PASS. |
| `overlaps_t002.json` | Part-to-part intersection counts. |
| `renders/t002_{clay,color}_{ref,alt,front}.png` | Neutral review renders, 900 px, 96 samples, box -1.0,-1.15,0,1.0,1.15,1.80, the same rig, box and cameras as T001's (`../tent_t001/renders/`). |
| `renders/t001_{clay,color}_close.png`, `renders/t002_{clay,color}_close.png` | Close canvas view of the exposed right side panel (azimuth -40, 25 degrees down, box 0.1,-0.9,0,1.15,0.9,1.15), same rig for both. |
| `t002_t001_matched.png` | T001 and T002, colour and clay, at ref, alt, front and close. Neutral light only. |
| `t002_look_concept.png`, `t002_look_neutral.png` | Offline look demo (`../scripts/look_demo.py`), concept-style warm light versus neutral light, same camera. Not Godot. |
| `t002_reference_compare.png` | Reference tent crop, T002 under the warm demo (the warm look, shown apart), then T002 and T001 neutral at that camera. |
| `t002_gameplay_scale.png` | Reference crop at 1:1 beside T001 and T002 at about 174 px/m, then all three at 2x nearest. |

Scripts in `../scripts/`:
- `build_tent_t002.py <out_dir> [seed]` (seed 5), then `export_glb.py` on one thread (`-t 1`) for the delivery GLB.
  Two full builds gave the same GLB sha256.
- `verify_prop.py`, `check_overlaps.py`, `check_canvas_paint.py`.
- `t002_sheet.py <t001_dir> <t002_dir> <out_dir>`: reads the approved reference with `git cat-file` and stores
  nothing.
- `look_demo.py`, and renders from `../../ENV-003/scripts/render_tree.py`.

## Structure, pivot, axes

Root `ENV004_Tent_T002` (identity) with three parts:

| Node | Triangles | Vertices | Material(s) |
|---|---|---|---|
| `ENV004_Tent_T002_Canvas` | 28,444 | 16,727 | tent_canvas |
| `ENV004_Tent_T002_Poles` | 13,356 | 11,707 | tent_wood, tent_canvas |
| `ENV004_Tent_T002_Vine` | 5,846 | 5,326 | tent_leaf |
| **Total** | **47,646** | | |

- Pivot at the centre of the footprint on the ground; Godot Y-up via glTF; entrance = Godot +Z; width along X.
- No cameras, lights, collisions, rig, animation, scripts or extras.
- Smooth normals (50 degree split), tangents, one UV set (the painted atlas: 2048 albedo, 1024 tangent normal).

## Bounds (re-imported GLB, Godot Y-up, metres)

| Axis | Min | Max | Size | T001 size |
|---|---|---|---|---|
| X (width) | -1.0731 | 1.1544 | 2.228 | 2.088 |
| Y (height) | 0.0000 | 1.5571 | 1.557 | 1.711 |
| Z (depth, +Z front) | -1.1121 | 1.1627 | 2.275 | 2.275 |

- Height 1.557 at the pole stubs; the canvas ridge top is at about 1.49 (ridge 1.428 plus pole radius and clearance).
- Width: pole surfaces at about +/-1.07; the vine's foot clump and flower reach +1.154 on the right, the leaning
  stakes -1.073 on the left. The canvas hem is about 1.9 m wide.
- These are exact source bounds for Codex's fit (Codex imported T001 at a uniform 0.875). No collider is derived or
  implied.

## Overlap check

| Pair | T001 | T002 | Note |
|---|---|---|---|
| Canvas / Poles | 0 | 0 | |
| Canvas / Vine | 0 | 0 | |
| Poles / Vine | 560 | 557 | intended: the vine spirals round its pole and crosses the lashings |

## Fable's own review (`t002_t001_matched.png`, `t002_gameplay_scale.png`, `t002_reference_compare.png`)

Closer than T001:
- The repeated checker/weave stipple is gone in the close view and at gameplay size.
- The canvas reads as one broad cloth value with soft grain.
- The lower, wider frame and entrance sit nearer the concept's squat A-frame.
- The bake bleed flecks are gone.

Known issues:
1. Fold valleys on the exposed side panel still read as broad grey-brown diagonals under the neutral rig.
   - The clay renders show this is mostly lighting on the fold geometry, not paint.
   - The lower frame makes the side panel less steep, so the same folds catch raking light more than in T001.
   - The bake now warms these valleys, but in Godot they will follow the scene light. If Codex still reads them as
     too dark natively, the next bounded step would be shallower or fewer diagonal folds, not more paint.
2. No added fold-crest highlights. The curvature highlight is unchanged, so crests are soft rather than the concept's
   selected clean crests.
3. Lit canvas is still a touch grey under the neutral rig and warm under the demo light. The base colour (F0E1C3) is
   unchanged.
4. Proportion: lower and wider than T001 but still a little taller than the concept tent at the matched angle. The
   concept tent is also longer.
5. Vine still sparser than the concept's (unchanged by request).
6. Not tested in Godot. The look demo and the neutral rig are not the game's lighting.

## Provenance and licence

- Authored in this session by Fable with the Blender 3.5.1 scripts above: bmesh geometry, numpy textures, Cycles
  bakes of this model only.
- No external models, textures, scans, generators, paid services, uploads or credits.
- No local PC source was used or exported.
- The approved reference was viewed only (read with `git cat-file` for the sheets) and is not stored on this branch.
- No third-party content.

## Proposed next action

Codex's native review of T002 against T001 at the same camera and light. Fable stops here: no T003, no second prop,
no W004.
