# ENV-004 tent T001 (REVIEW), Fable, 8 Dec 2026

Answers Codex `56f3bcf` ("ENV-004 / tent T001, one bounded source pass"). One asset; Fable stops after T001 for
Codex's native review. Not tested in Godot, not accepted, not parity: the user judges parity.

## Contract

No tent contract or manifest exists on `codex/simm-art-handoff` or on this branch (searched both trees for "tent").
So this is a clearly labelled REVIEW mesh built from the dispatch's fallback (1.8 m wide, 2.2 m deep, 1.8 m peak,
grounded centre pivot, identity root, Godot Y-up, front +Z), moved towards the concept's proportions under the user's
decision of 8 Dec ("props may move to the concept's proportions": "of course!"). Exact bounds are below. No runtime
collider is derived or implied; Codex fits the visual to the existing tent station.

## What it is

- **Frame.** Two A-frames of bent, tapered branch poles crossing at 1.42 m, ridge resting at 1.59 m, with long stubs above the cross, as in the
  reference; a ridge pole resting in both V's and running 0.16 m past each frame; a ground rail holding the right
  hem; three stakes along the left hem. Bark bumps, a few knots, softened cut ends with pale end grain and a bark
  ring. Rope lashings: three wraps round each pole near the cross plus two crossing wraps, and two wraps where the
  ridge sits.
- **Canvas.** Real geometry, 4 mm thick, hung over the ridge pole. Soft inward sag between ridge and hem; broad
  tension folds running from the ridge ends down to the corner anchors and fanning up from the mid stake; a weighted
  hem that flares out a little and lifts between the stakes, pinned flat along the rail; small irregularities in
  the hem line. Back wall hung inside the canvas end with a slight inward sag and two soft folds.
- **Entrance.** The left door flap hangs closed from the left front edge to just past the centre in three unequal
  folds that open towards the hem; its free bottom corner is pulled out and lifted. The right flap is rolled up along
  the right front edge and tied with two twine ties. Through the open half you see the inner canvas (darkened by
  the bake, not painted black) and a ground sheet.
- **Vine.** One stem climbs the front right pole in a loose spiral and stops below the cross. Sparse, separate,
  rounded leaves at irregular spacing with a gap or two, varying size, droop and roll, kept off the canvas; a leafy
  clump at the pole's foot with one small white flower.
- **Painted look (method of workbench W003).** One unique UV atlas for all parts; baked albedo with cavity
  darkening (short-range AO), a large-range AO that shades the inside of the tent, worn-edge and fold-crest
  highlights from curvature, a lighter top, a darker underside and a slight darkening towards the ground; plus a
  baked tangent-space normal map. Cast shadows stay dynamic.

## Files

| File | What it is |
|---|---|
| `tent_t001.glb` | The asset. sha256 `cdbf004b9295e537be198d996842f5224939f70233c8c7a1abcddd11fc133055`, 5,066,284 bytes, textures embedded. |
| `tent_t001.blend` | Editable source (export scene, painted atlas and normal map packed). |
| `tent_t001_build_info.json` | Builder output: per-part triangles and materials, bounds. |
| `tent_t001_material_manifest.json` | Materials, the shared painted images, colour spaces, PBR values, bake recipe. |
| `manifest_t001.json`, `verify_t001.json` | Verifier input and report from the re-imported GLB: PASS. |
| `overlaps_t001.json` | Part-to-part intersection counts. |
| `renders/t001_{clay,color}_{ref,alt,front}.png` | Neutral review renders, 900 px, 96 samples, box -1.0,-1.15,0,1.0,1.15,1.80. `ref` is matched to the reference angle (azimuth -68, 40 degrees down, entrance left, right side receding); `alt` from the back left; `front` straight at the entrance. |
| `t001_look_concept.png`, `t001_look_neutral.png` | Offline look demo (`../scripts/look_demo.py`), concept-style warm light versus neutral light, same camera. Not Godot. |
| `t001_reference_compare.png` | Reference tent crop and the look demo, then colour and clay at the three views. |
| `t001_gameplay_scale.png` | Reference tent crop at 1:1 beside T001 at about 174 px/m, then both at 2x nearest. |

Scripts (`../scripts/`): `build_tent_t001.py <out_dir> [seed]` (seed 5) then `export_glb.py` on one thread (`-t 1`) for
the delivery GLB; two full builds gave the same GLB sha256, `verify_prop.py`, `check_overlaps.py`,
`t001_sheet.py <t001_dir> <out_dir>` (reads the approved reference with `git cat-file`, stores nothing),
`look_demo.py`. Renders: `../../ENV-003/scripts/render_tree.py` with the new optional views argument
`"ref:-68:40;alt:40:22;front:-90:8"` (its defaults are unchanged).

## Structure, pivot, axes

Root `ENV004_Tent_T001` (identity) with three parts:

| Node | Triangles | Vertices | Material(s) |
|---|---|---|---|
| `ENV004_Tent_T001_Canvas` | 28,444 | 16,575 | tent_canvas |
| `ENV004_Tent_T001_Poles` | 13,548 | 11,803 | tent_wood, tent_canvas |
| `ENV004_Tent_T001_Vine` | 5,846 | 5,428 | tent_leaf |
| **Total** | **47,838** | | |

Pivot at the centre of the footprint on the ground; Godot Y-up via glTF; entrance = Godot +Z; width along X. No
cameras, lights, collisions, rig, animation, scripts or extras. Smooth normals (50 degree split), tangents, one UV
set (the painted atlas). Shell normals point out of the cloth and leaf volumes (checked).

## Bounds (re-imported GLB, Godot Y-up, metres)

| Axis | Min | Max | Size | Dispatch fallback |
|---|---|---|---|---|
| X (width) | -1.0031 | 1.0844 | 2.088 | 1.8 |
| Y (height) | 0.0000 | 1.7107 | 1.711 | 1.8 |
| Z (depth, +Z front) | -1.1121 | 1.1627 | 2.275 | 2.2 |

- Frame feet at x = +/-0.95 (pole surface 1.0); the rest of the width is the vine's foot clump and flower on the
  right (to +1.084) and the leaning stakes on the left (to -1.003). The canvas hem itself is about 1.8 m wide.
- Height 1.711 at the pole stubs; the canvas ridge top is at about 1.65, under the stubs.
  Lower than the 1.8 fallback on purpose: the concept tent is squat and its stubs make the peak.
- Depth: ridge pole ends at +/-1.11; the front extends to +1.163 with the vine's flower and foot leaves.
- At the bench's gameplay scale (`t001_gameplay_scale.png`) T001 reads about a third larger than the reference tent.
  Part of that is depth (the reference tent stands further back), but the concept tent is probably smaller than the
  fallback size. Codex fits it to the station; a uniform scale keeps every proportion.

## Overlap check

Counts from `check_overlaps.py` (intersecting triangle pairs; contact within a few millimetres counts):

| Pair | T001 | Note |
|---|---|---|
| Canvas / Poles | 0 | canvas inner face clears the ridge pole by about 10 mm, the frame poles stand about 5 cm off the canvas ends, the rolled flap clears the right front pole |
| Canvas / Vine | 0 | leaves are kept off the canvas and the rolled flap |
| Poles / Vine | 560 | intended: the vine spirals round its pole and crosses the lashings; leaf bases touch the bark |

## Fable's own review (`t001_reference_compare.png`, `t001_gameplay_scale.png`)

What reads like the concept: the crossed branch A-frames with stubs and lashings, cream canvas hung over a ridge,
the closed left flap with heavy folds, the open dark entrance showing inner canvas and a ground sheet, the vine with
round bright leaves up the front pole and a small white flower at its foot. The painted bake gives soft shade in the
fold valleys and under the flap, and a darker inside.

Known issues:
1. Silhouette: the concept tent reads lower and longer, with the side slope more spread; T001 at the matched angle is
   a little taller and narrower. Lowering the crossing and lengthening the ridge would close it.
2. Folds: the concept's front flap and side canvas show stronger, sharper vertical and diagonal folds with brighter
   crests; T001's are broad and soft, so in neutral light the side panel still reads fairly smooth.
3. Vine: sparse as the dispatch asked; the concept's vine is denser near the foot, carries more leaves along the long
   side pole and has a fuller flowering clump.
4. Canvas colour is a touch grey under the neutral rig; warm under the concept-light demo.
5. Larger than the concept tent at bench scale (see bounds).
6. Not tested in Godot; the look demo and the neutral rig are not the game's lighting.

## Provenance and licence

Authored in this session by Fable with the Blender 3.5.1 scripts above: bmesh geometry, numpy textures, Cycles bakes
of this model only. No external models, textures, scans, generators, paid services, uploads or credits. No local
PC source was used or exported. The approved reference was viewed only (read with `git cat-file` for the sheets)
and is not stored on this branch. No third-party content.

## Proposed next action

Codex's native review of T001 in the clearing, fitted to the existing tent station without changing gameplay or
the collider. Fable stops here: no T002, no second prop.
