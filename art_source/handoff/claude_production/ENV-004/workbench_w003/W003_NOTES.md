# ENV-004 workbench W003 (REVIEW, painted-method proof), Fable, 8 Dec 2026

Made on the user's direct decisions of 8 Dec, about 14:40 UTC (`coordination/claude_look_parity.md`): the painted
look across assets ("absolutely. parity, parity, parity"), props may take the concept's proportions instead of the
runtime footprint ("of course!"), and order left to the agents. Codex `56f3bcf` holds W002 as the working workbench
baseline and asked for no W003; W003 does not replace W002 in Codex's queue. It is the proof of the method that tent
T001 now uses, and it is the bench the user can judge for proportion. W001 and W002 are unchanged. Not tested in
Godot, not accepted, not parity: the user judges parity.

## What changed from W002

1. **Concept proportions.** Worktop 1.25 x 0.90 m (W002 1.40 x 0.80), surface at 0.74 m (0.64), top 130 mm thick
   (thicker slab), block legs 205 mm and nearly straight, deeper aprons. Props 1.4 to 1.55 times larger about their
   anchors: cup close to a small bucket, hammer, three big chisel handles standing in the tray, wrench, ore, pad.
   Squat, chunky and deep like the concept bench instead of a wide low table.
2. **Painted bake.** One unique UV atlas ("Paint") for all seven parts. Baked from the W002-style materials, then
   composed per material in numpy: cavity darkening with a warm (wood), cool (metal) or soft (cloth) tint from a
   short-range AO, worn-edge highlights from curvature (Cycles pointiness), a lighter top and darker underside from
   the object-space normal, and legs darkening a little towards the ground. Both masks are softened so they read as
   painted strokes, not grain. Result: `workbench_w003_albedo` (2048, sRGB) and `workbench_w003_normal` (1024,
   tangent space, OpenGL +Y). The three materials keep their names and share the two images. Cast shadows stay
   dynamic; no light direction is painted in beyond top-lighter and underside-darker.
3. **Albedo encoding fixed (also affects W001 and W002, see below).**
4. **Grounding.** Leg-foot surface noise is clamped to the floor plane, so min height is exactly 0.

## Encoding bug found in W001 and W002 (reported, not changed)

W001 and W002 converted their sRGB palettes to linear before writing them into 8-bit images. Blender stores those
floats as they are, so the stored albedo is darker and more saturated than the stated palette: W002's wood mean is
about (163, 111, 60) in the GLB against a stated palette near (217, 183, 138). The material manifests of W001 and
W002 describe the intended palette, not the pixels. Their GLBs stay byte-identical (no silent change to a reviewed
asset); this note is the correction. W003 and T001 write sRGB values straight into the image.

## Files

| File | What it is |
|---|---|
| `workbench_w003.glb` | The asset. sha256 `4861a30cc128da5d0a81b980897df3c65954d2907f102ed18facafe35f4c3a78`, 6,004,064 bytes, textures embedded. |
| `workbench_w003.blend` | Editable source (export scene, painted atlas and normal map packed). |
| `workbench_w003_build_info.json` | Builder output: per-part triangles and materials, bounds. |
| `workbench_w003_material_manifest.json` | Materials, the shared painted images, colour spaces, PBR values, bake recipe. |
| `manifest_w003.json`, `verify_w003.json` | Verifier input and report from the re-imported GLB: PASS. |
| `overlaps_w003.json` | Part-to-part intersection counts. |
| `renders/w003_{clay,color}_{ref,alt,front}.png` | Neutral review renders, 900 px, 96 samples, box -0.70,-0.65,0,0.70,0.50,1.05. |
| `w003_look_concept.png`, `w003_look_neutral.png` | Offline look demo (`../scripts/look_demo.py`): the same GLB under concept-style warm light and under neutral light, same camera. Not Godot. |
| `w003_reference_compare.png` | Reference crop and the concept-light demo, then W002 colour, W003 colour and W003 clay at the ref and alt views. |
| `w003_gameplay_scale.png` | Reference crop at 1:1 beside W002 and W003 at about 174 px/m, then all three at 2x nearest. |

Scripts (`../scripts/`): `build_workbench_w003.py <out_dir> [seed]` (seed 3) then `export_glb.py` on one thread (`-t 1`)
for the delivery GLB; two full builds gave the same GLB sha256 (multi-threaded tangent export alone varied in the
last bit of 251 frame tangents, so the export step is single-threaded),
`verify_prop.py` and `check_overlaps.py` (unchanged checks; the overlap script now also handles non-bench parts),
`w003_sheet.py <w002_dir> <w003_dir> <out_dir>` (reads the approved reference with `git cat-file`, stores nothing),
`look_demo.py`. Renders: `../../ENV-003/scripts/render_tree.py` (defaults unchanged; an optional views argument was
added for T001).

## Structure, pivot, axes

Root `ENV004_Workbench_W003` (identity) with the same seven parts as W001 and W002:

| Node | Triangles | Vertices | Material(s) |
|---|---|---|---|
| `ENV004_Workbench_W003_Cloth` | 7,596 | 4,723 | workbench_cloth |
| `ENV004_Workbench_W003_Cup` | 720 | 654 | workbench_metal |
| `ENV004_Workbench_W003_Frame` | 22,984 | 14,787 | workbench_wood |
| `ENV004_Workbench_W003_Tools` | 4,060 | 3,456 | workbench_wood, workbench_metal |
| `ENV004_Workbench_W003_Top` | 16,896 | 9,756 | workbench_wood |
| `ENV004_Workbench_W003_Tray` | 5,672 | 3,578 | workbench_wood |
| `ENV004_Workbench_W003_Vise` | 2,264 | 1,889 | workbench_metal |
| **Total** | **60,192** (W002 49,436) | | |

Pivot at the centre of the footprint on the ground; Godot Y-up via glTF; front = Godot +Z; width along X. No cameras,
lights, collisions, rig, animation, scripts or extras. Smooth normals (40 degree split), tangents, one UV set (the
painted atlas).

## Bounds (re-imported GLB, Godot Y-up, metres)

| Axis | Min | Max | Size | W002 |
|---|---|---|---|---|
| X (width) | -0.6244 | 0.6231 | 1.248 | 1.397 |
| Y (height) | 0.0000 | 1.0252 | 1.025 | 0.866 |
| Z (depth, +Z front) | -0.4541 | 0.6160 | 1.070 | 0.925 |

- Worktop surface at 0.740 (W002 0.640). The highest point is the cup rim.
- Past the front face (bench body front at 0.45): vise jaw, wheel and knob, the hanging wrench and the cloth. Codex
  decides the collider and station reach; nothing here implies them.

## Overlap check

Counts from `check_overlaps.py` (intersecting triangle pairs; contact within a few millimetres counts):

| Pair | W003 | Note |
|---|---|---|
| Cup / Tray, Cup / Tools, Tools / Top, Tools / Cloth, Cloth / Frame, Vise / Top | 0 | clear |
| Tools / Tray | 30 | chisel handles touch the tray wall or divider in the left bay (cells around 0.2, 0.2, 0.8 to 0.9). Not intended; small |
| Cloth / Top | 32 | the hanging cloth touches the worktop's front face below the edge (left front); the 3 mm cloth sits about 2 mm off a face with up to 3 mm wear noise. Reads as resting against it |
| Vise / Frame | 78 | intended: screw and guide bars pass through the front apron into the leg |
| Tools / Frame | 20 | intended: the wrench's nail goes into the apron |
| Frame / Top | 1,240 | intended: legs and aprons meet the underside |

## Fable's own review (`w003_reference_compare.png`, `w003_gameplay_scale.png`)

Closer to the concept than W002 in proportion and in how it is painted:
- Proportion: squat, deep and chunky; thick slab top, block legs, big props. At gameplay size (`w003_gameplay_scale.png`)
  the tray, cup, hammer, pad and vise read as clearly as in the reference; W002 reads as a wide low table beside it.
- Painted look: soft cavity shade in the board joints, under the tray and round the props; light worn edges on boards,
  tray rim and metal; lighter top, darker legs. Under the concept-light demo it moves towards the reference's warm,
  soft look. The wood is warmer and more orange than W002 (W002 also suffered the encoding bug above).

Known issues:
1. The wood is still a little lighter and more yellow than the reference's orange-brown, and the grain is quieter
   than the concept's visible plank lines. One palette line and the grain weight would move it.
2. Edge highlights are fine and even; the concept's are broader and brighter on the top corners only.
3. Tray tools: three big handles now stand up, but the concept's tray also shows a round grey stone beside the cup; the cup still
   reads as a grey bucket rather than the concept's lighter metal.
4. The hammer lies flat; in the concept it is bigger and angled across the top.
5. The two small contacts in the overlap table (chisel handle and tray divider, cloth and worktop front).
6. Bounds are larger than the old runtime footprint in depth and height (front items reach 0.616; the tallest item in the tray reaches
   1.025); the collider and station reach are Codex's call.
7. Not tested in Godot; the look demo and the neutral rig are not the game's lighting.

## Provenance and licence

Authored in this session by Fable with the Blender 3.5.1 scripts above: bmesh geometry, numpy textures, Cycles bakes
of this model only. No external models, textures, scans, generators, paid services, uploads or credits. The approved
reference was viewed only (read with `git cat-file` for the sheets) and is not stored on this branch. No third-party
content.
