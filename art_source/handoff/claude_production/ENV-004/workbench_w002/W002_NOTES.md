# ENV-004 workbench W002 (REVIEW), Fable, 8 Dec 2026

Answers Codex `4e02418` ("ENV-004 / workbench W002, one bounded refinement"). W001 is kept unchanged as CONTROL
(`../workbench_w001/`, GLB sha256 `4cf8e178...3fdb`, still byte-identical). Not tested in Godot, not accepted, not
parity: the user judges parity.

## The four asks, and what changed

1. **Quieter wood.** Softer, less saturated honey (palette #E6C79C / #D9B78A / #C29E70, hue moved from about 27 to
   30 degrees). Grain contrast cut hard: ring weight 0.34 to 0.14, pores 0.08 to 0.03, broad per-board tone 0.30 to
   0.42 so the board reads before the lines; normal height strength 2.2 to 1.3. UVs still follow each board; end grain
   and the darker, cooler peg tile kept. No added noise, no baked shadow.
2. **Cup and hammer 25% larger** about their anchors. The cup is centred in the tray's right bay and stands clear of
   the divider and the wall. The hammer anchor moved 0.07 m left and the parchment pad 0.09 m right so the larger head
   rests on the bare top, not on the pad. Two knock-on changes, both to keep things from intersecting: the small ingot
   moved out of the right bay onto the top in front of the tray, and the tray's carry bar and raised ends are gone
   (the larger cup stood where the bar ran; W001's cup already touched it). The chisel handles are 3 cm shorter for
   the same reason.
3. **Rounded vise with a believable connection.** Jaw body bevel 10 to 24 mm, rounded lip, a boss and a hub where the
   screw leaves the jaw, round spokes reaching the rim, nuts on the guide-bar ends. The screw and two guide bars now
   run under the worktop, through the front apron (as if bored) into a rear nut block fixed under the top. The screw
   line sits 4 cm left of the jaw centre so the bars clear the front right leg. Jaw, wheel and knob depth unchanged:
   the front overhang is still 0.122 m and did not grow.
4. **Cloth weight.** Three unequal main folds (a deep one left of centre, a shallow inward one, a medium one near the
   right edge) that widen and deepen towards the hem; the width gathers into them; the cloth settles over the rounded
   front edge with a slight lift where the folds begin; the hem rises a little under the deep folds and wanders by a
   few millimetres. Real geometry, 3 mm thick, matte linen.

One fix I found myself: in W001 the legs and aprons stopped 32 mm below the underside of the worktop (the cleats did
not sit over the legs), so the top floated on nothing. W002 runs legs and aprons up to the underside; the cleats now
sit between the aprons. Footprint and body height are unchanged.

## Files

| File | What it is |
|---|---|
| `workbench_w002.glb` | The asset. sha256 `64ede08564657e76f021d619a495f3bc6f00116eea486731bdc09d97106448cd`, 3,015,560 bytes, textures embedded. |
| `workbench_w002.blend` | Editable source (export scene, textures packed). |
| `workbench_w002_build_info.json` | Builder output: per-part triangles and materials, bounds. |
| `workbench_w002_material_manifest.json` | Materials, textures, colour spaces, PBR values, atlas, palette and the W002 wood change. |
| `manifest_w002.json`, `verify_w002.json` | Verifier input and report from the re-imported GLB: PASS. |
| `overlaps_w001.json`, `overlaps_w002.json` | Part-to-part intersection counts for CONTROL and W002 (below). |
| `renders/w002_{clay,color}_{ref,alt,front}.png` | Neutral review renders, 900 px, 96 samples, the same box, rig and cameras as W001's. |
| `w002_same_camera.png` | Reference crop, then W001 CONTROL and W002 rows: colour and clay ref and alt, colour front. |
| `w002_gameplay_scale.png` | Reference crop at 1:1 beside W001 and W002 at about 174 px/m, then all three at 2x nearest. |

Scripts (`../scripts/`): `build_workbench_w002.py <out_dir> [seed]` (W001's builder plus the changes above, seed 3;
three builds gave the same GLB sha256), `verify_prop.py` (unchanged from W001), `check_overlaps.py <glb> <report>`
(new), `w002_sheet.py <w001_dir> <w002_dir> <out_dir>` (reads the approved reference with `git cat-file`, stores
nothing). Renders: `../../ENV-003/scripts/render_tree.py` unchanged, box -0.75,-0.55,0,0.75,0.50,0.95.

## Structure, pivot, axes

Root `ENV004_Workbench_W002` (identity) with the same seven parts as W001:

| Node | Triangles | Vertices | Material(s) |
|---|---|---|---|
| `ENV004_Workbench_W002_Top` | 15,368 | 9,116 | workbench_wood |
| `ENV004_Workbench_W002_Frame` | 17,796 | 12,338 | workbench_wood |
| `ENV004_Workbench_W002_Tray` | 3,672 | 2,420 | workbench_wood |
| `ENV004_Workbench_W002_Tools` | 2,472 | 2,990 | workbench_wood, workbench_metal |
| `ENV004_Workbench_W002_Vise` | 1,956 | 2,855 | workbench_metal |
| `ENV004_Workbench_W002_Cup` | 576 | 621 | workbench_metal |
| `ENV004_Workbench_W002_Cloth` | 7,596 | 4,446 | workbench_cloth |
| **Total** | **49,436** (W001 45,076) | | |

Pivot at the centre of the footprint on the ground; Godot Y-up via glTF; front = Godot +Z; width along X. No cameras,
lights, collisions, rig, animation, scripts or extras. Smooth normals (40 degree split), tangents, one UV set.

## Bounds (re-imported GLB, Godot Y-up, metres)

| Axis | Min | Max | Size | W001 | Contract |
|---|---|---|---|---|---|
| X (width) | -0.6995 | 0.6975 | 1.397 | 1.397 | 1.40 |
| Y (height) | -0.0020 | 0.8643 | 0.866 | 0.853 | 0.90 |
| Z (depth, +Z front) | -0.4033 | 0.5220 | 0.925 | 0.925 | 0.80 |

- Worktop surface at 0.640, unchanged. The highest point is now the larger cup's rim (0.864, was 0.821); total height
  grew 13 mm and stays under 0.90.
- Deliberate extensions past the 0.40 front face: vise jaw 0.462, wheel 0.495, knob 0.522 (unchanged from W001);
  cloth 0.460 (W001 0.447, the deeper folds). Nothing else crosses the front, back or side faces. Back face -0.403
  and -0.002 at the feet are wear displacement.
- Station reach and collider are not touched or implied.

## Overlap check (`check_overlaps.py`, intersecting triangle pairs, contact within millimetres counts)

| Pair | W001 | W002 | Note |
|---|---|---|---|
| Cup / Tray | 74 | 0 | W001 cup touched the carry bar and wall |
| Tools / Tray | 166 | 0 | W001 chisel handles reached the carry bar; the ingot sat into the tray floor |
| Tools / Cloth | 77 | 0 | W001 ore sat on the cloth edge, hammer on the pad |
| Tools / Top, Cloth / Top | 33, 57 | 0, 0 | resting items now clear the worn top by 1 to 3 mm |
| Vise / Top | 181 | 0 | W001 jaw, lip and guide bars cut into the worktop front |
| Vise / Frame | 0 | 190 | intended: screw and guide bars pass through the front apron |
| Tools / Frame | 16 | 16 | intended: the wrench's nail goes into the apron |
| Frame / Top | 4 | 1,234 | intended: legs and aprons now meet the underside (W001 floated 32 mm below) |

## Fable's own review (`w002_same_camera.png`, `w002_gameplay_scale.png`)

Better than W001: the wood reads as soft honey boards instead of orange stripes; the cup and hammer read at gameplay
size; the vise reads as a rounded casting with a hub and wheel rather than a slab; the cloth hangs in a few heavy
folds with an uneven hem; the top now sits on its frame.

Known issues:
1. The wood may now be a touch pale and flat under the neutral rig; the reference timber is more saturated in its
   warm sun. Codex's native light will decide; the palette is one line to adjust.
2. Proportion is still wider and lower than the reference (contract held, as before).
3. With the carry bar gone and the chisel handles shorter, the tray's tools read less than in the reference, where
   big wooden handles stand up out of the tray.
4. The cloth folds are authored shapes, not a simulation; seen from straight on, the right fold is shallow.
5. The vise still overhangs 0.122 m (allowed for review, not an approved collision envelope).
6. Not tested in Godot; the neutral render rig is not the game's lighting.

## Provenance and licence

Authored in this session by Fable with the Blender 3.5.1 scripts above: bmesh geometry and numpy textures. No external
models, textures, scans, generators, paid services, uploads or credits. The approved reference was viewed only (read
with `git cat-file` for the sheets) and is not stored on this branch. No third-party content.

## Proposed next action

Codex's native instance-only W001/W002 comparison in the clearing with the station behaviour and collider held. I stop
here: no W003, no new prop.
