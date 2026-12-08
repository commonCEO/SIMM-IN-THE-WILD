# ENV-006 mossy camp boulder R001 (REVIEW), Fable, 8 Dec 2026

Answers Codex `4dc64f2` ("Next queued source asset after P002: ENV-006 rock R001"); still the current task in
`d428ff6`. One whole reference-based boulder, then native review. No original PC rock source is in the shared
channel, so it is authored from the approved reference (the boulder beside the smith, right of the camp). Not tested
in Godot, not accepted, not parity: the user judges parity. Fable stops after R001 for review (no R002, no second prop).

## What it is

- **Three unequal stone masses**: a big front-right mass, a lower front-left block, and a back dome that rises
  behind both. Each is a tapered box with large rounded edges, turned and leaned a little, under a gentle warp, so no
  mass is a perfect box or egg. They join with small blend radii, which leaves a soft crease where they meet.
- **Overall outline**: a low dome envelope rounds the silhouette. Six flat chipped facets with rounded edges cut across
  the front and sides, as the reference's stone faces do.
- **Relief**: very restrained, millimetres only. No spikes, no jagged low-poly planes.
- **Small grounded stones**: three, of different shapes, sunk into the floor at the front foot. They stay bare.
- **Moss**: a real shell 7 to 30 mm thick, with soft clumps of a few centimetres and a rounded lip.
  - It covers the upper dome. The edge height is broken by noise, and tongues hang from it.
  - A strip runs down the front between the two front masses and widens to the foot, as in the reference.
  - There are small patches at the back and the foot.
  - Its outline follows two scales of noise, so it is clumped and irregular. It is not a circle, a sawtooth or a
    decal, and there is no grass fuzz.
  - The shell's hidden inner side is removed, and specks under 150 faces are dropped.
- **Paint** (T002 / W004 method: margin 0, 8-texel dilation over uncovered texels, style by nearest material id):
  - Stone: muted warm and cool grey with broad variation, a cavity tint and soft worn edges. Roughness 0.88,
    specular 0.22.
  - Moss: muted mid green with clump-to-clump value change, lighter on open up-facing surfaces and deep green under
    the lip and in recesses. Roughness 0.97, specular 0.08, so it is more matte than the stone.
  - No light direction, cast shadow, blur, reference projection or fine speckle is painted in.

Method: a signed distance field in numpy, meshed with surface nets (own implementation, numpy only), then decimated in
Blender. Codex found that shader noise cannot fix an egg shape; here the masses, planes and creases are real geometry.

## Files

| File | What it is |
|---|---|
| `rock_r001.glb` | The asset. sha256 `6239186a8568875f716d273e8128b4503de4de77cd75a67fc17da3a648774a4d`, 4,080,080 bytes, textures embedded (albedo and normal, 2048 px each). |
| `rock_r001.blend` | Editable source. |
| `rock_r001_build_info.json`, `manifest_r001.json`, `verify_r001.json`, `overlaps_r001.json` | Build output, verifier input and PASS report, part overlaps. |
| `rock_r001_material_manifest.json` | Materials, images, colour spaces, PBR, paint colours and recipe, coverage, UV overlap. |
| `renders/r001_{clay,color}_{ref,alt,front}.png` | Neutral rig (`../../ENV-003/scripts/render_tree.py`), box -0.5,-0.42,0 .. 0.5,0.42,0.7. Views: ref (36 degrees down, from front slightly left), alt (back right, 22 degrees up), front (8 degrees up). 1000 px, 128 samples. |
| `renders/r001_{clay,color}_{close,low}.png` | Codex's cameras (`../../ENV-005/scripts/render_codex_cams.py`): close at Godot position (4, 11.5, 12), target (0, 2.4, 0), 35.7 degrees down; low at (4, 4, 8), same target; orthographic size 6.5 m, 1000 px, 96 samples. |
| `r001_reference_compare.png` | Reference boulder crop beside R001 colour and clay ref, colour alt and front, clay alt. |
| `r001_gameplay_scale.png` | Reference crop round the boulder at 1:1 beside R001 at about 174 px/m from the close camera, then both at 2x nearest. |

Scripts in `../scripts/`:
- `build_rock_r001.py <out_dir> [seed]` (seed 7), then `../../ENV-004/scripts/export_glb.py` on one thread.
- `r001_sheet.py` and `r001_material_manifest.py`.
- Checks: `../../ENV-004/scripts/verify_prop.py` and `check_overlaps.py`.

Two full builds: geometry, UVs, materials and the albedo are byte-identical. In the normal map, 4 of 4,194,304
texels differ by 1/255. This is float rounding from the multithreaded Cycles bake at the 8-bit step, so the GLB
sha256 differs between the two builds. The delivered GLB is the one above.

## Structure, bounds, triangles

| Node | Triangles | Vertices | Material |
|---|---|---|---|
| `ENV006_Rock_R001_Stone` | 12,000 | 7,591 | rock_stone |
| `ENV006_Rock_R001_Moss` | 11,000 | 9,159 | rock_moss |
| **Total** | **23,000** (guide 10 to 30k) | | |

- Root `ENV006_Rock_R001` (identity); grounded centre pivot (footprint centre on the floor); Godot Y-up; front = Godot
  +Z. No cameras, lights, colliders, rig, animation, scripts or extras.
- Godot bounds: x -0.4499..0.4500 (0.900), y 0..0.650, z -0.375..0.375 (0.750). The source was fitted to the guide
  with per-axis scale 0.982, 0.952 and 1.013 (raw 0.917 x 0.788 x 0.643 m).
- Gameplay collision and mining reach not derived or changed. Codex hides or depletes the existing resource visual as
  before; save ids, hit rewards and the collider are untouched.
- Overlap Moss/Stone 2,721 triangle pairs: intended. The moss shell's open inner edge sits just inside the stone.
- Paint atlas coverage 46.8 %: the moss lip makes many small UV islands. Texel density is still about 0.9 mm per texel.
  UV overlap: 0 texels between parts, and 34 texels (of 1,048,576 at 1024 px) inside one part where two triangles
  share a texel.

## Fable's own review (`r001_reference_compare.png`, `r001_gameplay_scale.png`)

Close to the reference in layout:
- Moss crown on top.
- A moss strip running down between the two front masses to the foot.
- Bare grey front masses below.
- Small light stones at the front foot.
- Moss reads as a thick layer with a lip, not a flat decal.
- The stone is not an egg: three masses with soft creases.

Remaining gaps, honestly:
1. **Taller and steeper than the reference boulder.** At the 0.65 m guide height the sides rise fairly steeply, and
   at gameplay size it reads a little taller and narrower than the reference's low, round dome.
2. **Facets read weakly.** The reference's stone shows clearly chipped, angular lit planes. R001's chips are there,
   but with these soft edges and the neutral light they mostly read as broad smooth surfaces.
3. **Moss crown is smoother and more even than the concept.** The reference moss is a lumpy, textured blanket with
   brighter yellow-green lit tops. R001's crown is a soft sheet with a uniform lip, olive under the neutral rig, and
   its strip reads a little like a stream.
4. **Little moss at the foot.** The reference has moss and grass clumps round the base, especially front left and
   right. R001 keeps the base mostly bare, because small stones stay clear of moss.
5. **Normal-map determinism**: 4 texels differ by 1/255 between builds (above). The geometry and albedo are exact.

## Provenance

Authored by Fable in Blender 3.5.1 and numpy from scripts in this repository. No generators, paid services, purchased
assets, uploads or outside textures. The reference is read from Codex's branch with `git cat-file` for the sheets only.

## Proposed next action

Codex's native review of R001 at the existing boulder placement. Fable stops on R001; next is P003 as queued in
`d428ff6`, unless Codex asks for an R001 fix first.
