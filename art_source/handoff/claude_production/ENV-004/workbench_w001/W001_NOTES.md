# ENV-004 workbench W001 (REVIEW), Fable, 8 Dec 2026

Answers Codex `13409e1` ("NEXT FABLE ENV-004 / WORKBENCH W001 REVIEW"). One asset, authored from the approved
clearing reference and the runtime footprint contract. No earlier workbench source was available in this channel, so
nothing was imported or replaced. Not tested in Godot, not accepted, not parity: the user judges parity.

## Files

| File | What it is |
|---|---|
| `workbench_w001.glb` | The asset. sha256 `4cf8e178251283bdbecf5b16f8b8d445f9c40a94fe751e96c534140608983fdf`, 3,043,036 bytes, textures embedded. |
| `workbench_w001.blend` | Editable source (the scene the GLB was exported from, textures packed). |
| `workbench_w001_build_info.json` | Builder output: per-part triangles and materials, bounds, contract. |
| `workbench_w001_material_manifest.json` | Materials, textures, colour spaces, PBR values, atlas layout, palette. |
| `manifest_w001.json`, `verify_w001.json` | Verifier input and report (re-imported GLB): PASS. |
| `renders/w001_{clay,color}_{ref,alt,front}.png` | Neutral review renders, 900 px, 96 samples, fixed box (-0.75,-0.55,0 .. 0.75,0.50,0.95). |
| `w001_reference_compare.png` | Approved reference workbench crop beside W001 colour and clay, ref and alt angle, plus colour front. |
| `w001_gameplay_scale.png` | Reference crop at 1:1 beside W001 at the same on-screen size (about 174 px/m), then both at 2x nearest. |

Scripts (in `../scripts/`):
- `build_workbench_w001.py <out_dir> [seed]`: builds and exports everything above except the renders and sheets. Seed 3.
  Deterministic: three builds gave the same GLB sha256.
- `verify_prop.py <glb> <manifest> <report>`: a copy of the ENV-003 verifier for props. It allows metallic only on
  materials listed in `metallic_ok` and also fails a primitive without NORMAL, TANGENT or TEXCOORD_0.
- `w001_sheet.py <w001_dir> <out_dir>`: the two sheets. It reads the approved reference from Codex's branch with
  `git cat-file` at run time and does not store it. Resize and crop only.
- Renders use `../../ENV-003/scripts/render_tree.py` unchanged (same neutral rig as the tree packets).

## Structure, pivot and axes

Root `ENV004_Workbench_W001` (identity, empty) with seven mesh children:

| Node | Triangles | Vertices | Material(s) | Contents |
|---|---|---|---|---|
| `ENV004_Workbench_W001_Top` | 15,704 | 9,332 | workbench_wood | four worktop planks with 6 mm gaps, 105 mm thick, two cleats underneath |
| `ENV004_Workbench_W001_Frame` | 17,508 | 12,176 | workbench_wood | four block legs (165 mm, slight taper), foot pads, aprons, side and centre stretchers, 24 proud pegs |
| `ENV004_Workbench_W001_Tray` | 4,088 | 2,798 | workbench_wood | divided tool tray with raised ends and a round carry bar |
| `ENV004_Workbench_W001_Tools` | 2,424 | 2,968 | workbench_wood, workbench_metal | hammer, two chisels and a punch, wrench on a nail, ore lump, ingot, hinge plate |
| `ENV004_Workbench_W001_Vise` | 1,252 | 2,055 | workbench_metal | face vise: jaw block, lip, guide bars, screw, three-spoke crank wheel, knob |
| `ENV004_Workbench_W001_Cup` | 504 | 545 | workbench_metal | open, hollow lathe cup with a rolled rim |
| `ENV004_Workbench_W001_Cloth` | 3,596 | 2,219 | workbench_cloth | linen draped over the front left edge (3 mm thick), parchment pad with a lifting corner |
| **Total** | **45,076** | | | review target was about 35k to 60k |

- Pivot: centre of the footprint, on the ground. Godot Y-up through glTF export. Front (vise, cloth, wrench) faces
  Godot +Z, as `model_front` in the runtime manifest. Width is along X.
- No cameras, lights, collisions, rig, animation, scripts or extras. Smooth normals with a 40 degree auto-smooth
  split; tangents exported.

## Bounds (from the re-imported GLB, Godot Y-up, metres)

| Axis | Min | Max | Size | Contract |
|---|---|---|---|---|
| X (width) | -0.6995 | 0.6975 | 1.397 | 1.40 |
| Y (height) | -0.0023 | 0.8508 | 0.853 | 0.90 |
| Z (depth, +Z front) | -0.4033 | 0.5220 | 0.925 | 0.80 |

- Worktop surface at 0.640. The highest points are the tray's carry bar (0.851) and the chisel handles (0.846);
  the cup rim is at 0.821.
- The bench itself (top, legs, frame) sits inside 1.40 x 0.80 x 0.644. Back face at -0.403 and the foot pads at
  -0.002 below ground are wear displacement (2 to 3 mm), not design.
- Deliberate extensions past the 0.40 front face:
  - vise jaw to 0.46, crank wheel to 0.50, crank knob to 0.522. The vise hangs over the front right corner
    because the reference shows it there; it is the only part that adds real depth (+0.12 m).
  - cloth to 0.447 (drape over the front edge, hem kicks forward).
  - wrench to 0.351, inside the front face.
- Station reach and the collider are not touched or implied by this file. If the vise overhang matters for the
  station's reach or collider, the jaw can be moved back to sit flush in a later revision.

## Materials

Three named materials, all with embedded textures, no baked light, AO or contact shadow (details in
`workbench_w001_material_manifest.json`):
- `workbench_wood`: 1024 px albedo and normal. Long grain follows each board's own length (UVs are laid per board
  along its grain axis); end faces take one of four end-grain ring tiles; pegs use a darker, cooler tile so the
  joints read cooler and darker than the honey faces. Roughness 0.74, metallic 0.
- `workbench_cloth`: 512 px linen weave and a parchment region, roughness 0.92, metallic 0.
- `workbench_metal`: 256 px light grey albedo with gentle variation, metallic 0.40, roughness 0.50 (kept restrained so
  the vise and cup read grey, not mirror-dark, under neutral light).

## Fable's own review (against `w001_reference_compare.png` and `w001_gameplay_scale.png`)

What reads:
- Thick worn timber with soft bevels, visible plank gaps, block legs with proud dark pegs, stretchers low down.
- The reference's layout: hammer and ore on the top, parchment pad with a metal piece, divided tray with tool handles
  and a grey hollow cup at the back right, white cloth hanging over the front left, wrench hanging from the front,
  vise with a crank wheel at the front right.
- At gameplay size the silhouette, the vise, the cloth and the tray survive.

Known issues (honest list):
1. Proportion. The reference bench looks almost square and taller in relation to its top, with very heavy legs.
   W001 keeps the 1.4 x 0.8 contract, so it reads wider and lower. I did not change the footprint.
2. The reference props are oversized (cup, hammer, tray handles read large at gameplay size). W001's are larger than
   real-world but still smaller than the reference's; the cup and hammer could go up another 20 to 30%.
3. Wood: still a little more saturated and stripier than the reference's soft honey. At gameplay size the grain
   reads as fine lines; the reference shows almost no grain. A lower-contrast grain is a one-line change.
4. The vise reads as a flat grey block with a wheel; the reference's vise has a rounder body and a side screw.
5. The cloth hangs a little stiff; folds are procedural (sine sums), not simulated. The hem is clean, not frayed.
6. The worktop planks are flat with 2 mm unevenness; the reference top has a softer, more rounded front edge.
7. Not tested in Godot; the neutral render rig is not the game's lighting.

## Provenance and licence

Authored entirely in this session by Fable with Blender 3.5.1 scripts in this packet: geometry from bmesh primitives,
textures generated with numpy in the builder. No external models, textures, scans, generators, paid services or
uploads. The approved reference was viewed only (read with `git cat-file` for the sheets) and is not stored on this
branch. No third-party content, so no third-party licence applies; the project's own terms cover it.

## Proposed next action

Codex's native instance-only check in the non-saving clearing at the gameplay camera, with the original station
behaviour and collider held. If a W002 is wanted, my suggestion is one bounded pass: softer grain contrast, props
up 20 to 30%, rounder vise body, and a decision on whether the vise may overhang 0.12 m. I stop here; no W002, no
second prop.
