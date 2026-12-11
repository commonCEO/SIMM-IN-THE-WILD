# ENV-007 GU001 short groundcover grass tufts (REVIEW), Claude production session, 11 Dec 2026

Dispatched by Codex at `2a803b4` (E048): one grass-tuft family of three modest variants, each a separate GLB, as a
source REVIEW candidate. Everything is inside this folder. No runtime file, layout, physics, tree, prop or other
asset is touched. Not tested in Godot, not accepted, not parity: the user judges parity. Work stops here until
Codex's native study. No GU002 and no second asset is started.

## What it is

Three tufts of one family. Each GLB holds one node, which is the one mesh, with one material.

| File | Variant | Blades | Triangles | Vertices | Height | Footprint x by z | Bytes | sha256 |
|---|---|---|---|---|---|---|---|---|
| `grass_tuft_gu001_a.glb` | A upright bundle: two root points, three blades stand and five arch out | 8 | 96 | 92 | 9.37 cm | 13.83 by 10.83 cm | 7,916 | `513590de8428c91e528bf34e2c50a9f7b158a2fbd548a9d6f9ac64b6b8e458f8` |
| `grass_tuft_gu001_b.glb` | B open spread: low and wide, three fans of 4, 3 and 2 blades, one open side | 9 | 98 | 96 | 6.59 cm | 15.88 by 14.21 cm | 8,184 | `389455f1610dd2239fec0e7e2aefbe4d5e456b0969851feed663e9b2d75fdaa9` |
| `grass_tuft_gu001_c.glb` | C leaning sweep: seven blades lean one way, two short blades answer on the other side | 9 | 98 | 96 | 7.77 cm | 13.63 by 10.16 cm | 8,184 | `5d8d093a51efbf12332a60897882ced0eb83095b47c85dee164f0534b92512b5` |

Counts and bounds are from the GLB files themselves (`check_gu001.json`) and agree with a fresh Blender import of
each file (`verify_gu001_a.json`, `_b`, `_c`). Together 292 triangles. The dispatch asked for about 70 to 100
triangles a tuft with a ceiling of 140, a height of 6 to 10 cm and a footprint of 10 to 16 cm.

Editable source: `gu001_tufts.blend` (515,888 bytes, sha256
`1691b502c6485a57890961b39b17479c046460baa64380725c21a94a8d275ee3`). It holds the three mesh objects at the origin,
one collection each (`GU001_A`, `GU001_B`, `GU001_C`), and the material. The shapes themselves are the blade tables
at the top of `scripts/build_gu001.py`: one row per blade, no random numbers.

Also here: `gu001_packet_manifest.json` (written by `scripts/gu001_manifest.py`; it fails on a missing file, on a
report that is not PASS, on a hash that differs between a file and its reports, and on a duplicate or wrong node
name), `manifest_gu001_a.json`, `_b`, `_c` (the part manifests the Blender verifier reads; it fails on a missing,
duplicate or extra part), `gu001_build_info.json` (every blade row and the tool version), `check_gu001.json`
(PASS), `gu001_patch_metrics.json`, two sheets, `renders/` with 26 Blender frames and the patch layout, and
`scripts/`.

## Units, axes, pivot

- Metres. In the GLB: +Y up, +Z towards the viewer (the front), +X right. In Blender: +Z up, -Y is the front.
- One node per file with no transform and no parent. The node and the mesh share one name:
  `ENV007_GrassTuft_GU001_A`, `_B`, `_C`.
- Pivot: the origin, on the ground, between the root points. The lowest vertices are at y = 0 exactly. Root points
  in centimetres (x, z): A (-1.1, -0.4) and (1.3, 0.6); B (-1.5, 0.3), (1.4, 0.9) and (0.5, -1.6); C (-3.2, -0.3)
  and (-0.8, 1.0).
- Greatest distance of any vertex from the pivot on the ground: A 7.54 cm, B 8.47 cm, C 7.47 cm.
- No rig, animation, camera, light, collider, script, extras, image, texture or extension in any file.

## Geometry

- A blade is a folded sheet. Across: left edge, midrib, right edge. The midrib is raised on the blade's upper face
  by 16 % of the local width, so the cross-section is a shallow ridge and the smooth normals turn across it.
- Along: 3 or 4 levels and one tip vertex. That is 10 or 14 triangles a blade. A has four blades of each kind; B and
  C have two long blades of 14 and seven of 10.
- Blade length 6.2 to 11.0 cm. Width setting 2.3 to 2.8 cm; the widest level of the mesh carries 97 % of it, at
  40 % of the length on the blades with 3 levels and at 62 % on those with 4. The tip closes at about 65 degrees.
- Each blade leaves the ground leaning 8 to 38 degrees from the vertical and bends to 42 to 88 degrees at the tip.
  It also turns its heading by 8 to 14 degrees and twists by 4 to 8 degrees along its length, so no two blades in
  a tuft are copies.
- The sheets have no thickness, so the material is double-sided. A closed blade needs 6 triangles a level instead
  of 4. At about 100 triangles that would mean 6 blades instead of 9, or straight blades.
- Smooth shading with the plain geometry normals. No custom normals, no normals bent upwards. No normal in the three
  files points below the horizon.
- Blade surface, one side: A 128.9 cm2, B 143.1 cm2, C 141.5 cm2.

## Material and colour

One material, `GU001_Grass`, with the same definition in all three files: metallic 0, roughness 0.95, base colour
factor 1, no texture, no normal map, no emission, opaque, double-sided. Specular is Blender's default 0.5 and the
GLB carries no specular extension.

The colour is in the vertices: `COLOR_0`, float RGBA, alpha 1, in LINEAR light as glTF defines it. It is not sRGB
encoded. glTF multiplies it with the base colour factor of 1. In the blend it is the colour attribute `Col` (face
corner, float), wired to Base Color.

| Tone | sRGB hex | Linear R, G, B | Relative luminance |
|---|---|---|---|
| Root, on the ground | `5C7640` | 0.10702, 0.18116, 0.05127 | 0.156 |
| Body, from about half way up | `8C9044` | 0.26225, 0.27889, 0.05781 | 0.259 |
| Tip, only on blades with a tip share | `B2B05C` | 0.44520, 0.43415, 0.10702 | 0.413 |

- Along a blade the colour runs from root to body over the first 55 % of the length. On 16 of the 26 blades it then
  moves towards the tip tone by a share of 0.2 to 0.8. The other 10 keep the body colour to the tip.
- Each blade is multiplied by one value factor between 0.95 and 1.05, so neighbouring blades stay apart.
- Stored range over the three files: darkest `5A733E`, lightest `ABAA58`.
- The root is the darkest tone on purpose, at 60 % of the body's luminance. It is pigment, not occlusion. No shadow,
  occlusion or directional light is in the colours.
- The three variants share this one palette. They differ in shape only.

## UV

`TEXCOORD_0` is there for a later shader. There is no texture. Blade i of n takes the column u = (i + 0.1) / n to
(i + 0.9) / n: left edge, midrib in the middle, right edge. In the GLB v is 0 at the root and 1 at the tip. Tangents
are exported and valid, although nothing needs them without a normal map.

## Checks

`scripts/check_gu001.py` reads the three GLBs with plain python and numpy and shares no code with the builder.
Result: PASS for all three.

- Document: one scene, one identity node carrying the one mesh, one primitive of triangles, one material. No camera,
  skin, animation, light, image, texture, sampler, extension or extras.
- Indices: 16 bit, all in range, every vertex used, no degenerate and no repeated triangle. No two vertices share a
  position, so each blade's triangles share their vertices by index: 92 vertices for 96 triangles in A, 96 for 98
  in B and C.
- Normals: unit length within 0.0001. They agree with angle-weighted normals recomputed from the triangles within
  0.0044 degrees. No triangle is wound against its normals.
- Tangents: unit length, at right angles to the normal within 0.0001, w = +1 everywhere, within 3.4 degrees of
  tangents recomputed from positions and UVs, and w agrees with the handedness of the UVs.
- UVs: inside 0 to 1, one column per blade, v from 0 at the lowest vertices to 1 at the tip on every blade.
- Colours: float RGBA, alpha 1, all channels inside 0 to 1. Every root vertex is the root colour times one factor of
  0.95 to 1.05. No blade gets darker upwards. Lowest relative luminance 0.148.
- Bounds: lowest point y = 0, heights and footprints as in the table above.
- The check script itself was tested with 18 broken copies of variant A (a flipped triangle, a wrong root colour,
  normals forced upwards, a flipped tangent sign, a wrong roughness, a single-sided material, a renamed node, a
  moved node, extras, a second node, a vertex below the ground, a tuft 20 % too tall, a UV outside 0 to 1, a
  flipped v, an index out of range, emission, a camera, black roots). It rejected all 18.

`ENV-004/scripts/verify_prop.py` imports each GLB into an empty Blender scene and compares it with its part
manifest. Result: PASS for all three; triangles and bounds equal the numbers above.

Same bytes again: two full builds gave the same three GLBs, and a re-export from the saved blend
(`scripts/export_gu001.py`) gave the same three again. `check_gu001.json` records the re-export comparison. The
blend file itself is not byte-identical between saves. Build and export run on one thread (`-t 1`); on several
threads Blender's export tangents can differ in the last bit.

## Blender frames

All frames are Blender (Cycles, 128 samples, Standard view, no denoiser) of the delivered GLBs. They are not Godot.
The tufts cast no shadows in any frame except the one that says so, because Codex keeps grass shadows off natively.

- `gu001_sheet_tufts.png`: each variant alone, plain grey from the front, the side and above, then its vertex
  colours on plain soil at 35.7 and at 10 degrees down. A 10 cm ruler with 1 cm bands is in every tile.
- `gu001_sheet_patch.png`, the comparison sheet: a density preview at gameplay scale, shown at 1:1 pixels beside a
  crop of the reference's grass.
- The five essential frames: `renders/gu001_patch_ref35_clay.png`, `gu001_patch_ref35_e020.png`,
  `gu001_patch_low_clay.png`, `gu001_patch_low_e020.png`, and the comparison sheet.

The patch is 200 tufts on 2 m by 2 m, which is 50 per square metre: 61 of A, 81 of B, 58 of C, any yaw, uniform
scale 0.75 to 1.25 (mean 1.00). The places come from a fixed-seed dart throw with at least 8.5 cm between tufts;
`renders/gu001_patch_layout.json` lists every one. This is a plausible density. It is NOT the camp's seeded
transforms and NOT its height factors.

Light. E020 numbers as Codex recorded them on 8 December: sun `ffe7bd` at energy 1.45, rotation (-43, -40, 0),
angular size 5.5 degrees, ambient energy 0.75. ASSUMED: ambient colour `c7d6cf`, a Godot sun of energy 1 equals a
Blender sun of strength pi, no tone curve. Neutral light: a white sun of strength pi from the same direction and a
white ambient of 0.5. Plain soil is one flat colour, `CFB68C`, the mean of GS001's base colour. Plain turf is one
flat colour, `7A8440`, ASSUMED: Codex's turf colour is not in the dispatch.

Measured in the 35.7 degree frames at 212 px per metre (`gu001_patch_metrics.json`):

- The tufts hide 43.7 % of the patch's ground.
- Tuft pixels under the E020 numbers on plain soil: mean `A5A14A`, darkest tenth `6C6D2F`, lightest tenth `CBC15A`.
  The reference's lit grass, measured in two areas: means `A7A143` and `AEA545`.
- Tuft pixels under the neutral light: mean `969A52`.

## What I found and changed while building

- Pass 1 had a width setting of 1.3 to 1.7 cm and 7, 9 and 8 blades. At 212 px per metre the patch read as thin
  separate spikes on bare ground, which is the fault Codex named in the native grass.
- Pass 3 had a width setting of 2.0 to 2.6 cm and 8, 9 and 9 blades. The tufts hid 35.4 % of the ground.
- The final pass has a width setting of 2.3 to 2.8 cm and blades that arch further out. The tufts hide 43.7 % of
  the ground. On the plain turf the patch reads as lighter soft flecks on a green floor. On plain soil it still
  reads as separate tufts, only softer and closer.
- Variants B and C were 4.7 and 5.8 cm high in pass 1, under the 6 cm asked. They are 6.6 and 7.8 cm now.
- The first export had three vertices per triangle and wrong colours: a Blender layer handle had gone stale when
  the second layer was added, so UVs and colours were written to the wrong memory. Found by reading the GLB, fixed
  in the builder, and now guarded by the check (no two vertices at one position, root colour at the ground).

## Known issues

1. Nothing here was tested in Godot or on Windows.
2. Triangle load. The native grass is about 70 triangles a tuft. GU001 is 96 to 98. On 17,013 tufts that is about
   1.66 million triangles against about 1.19 million, 39 % more. Performance was not tested.
3. Coverage has a limit. With 9 blades inside a 16 cm footprint, 50 tufts per square metre hide 44 % of the ground
   at a mean scale of 1.0. The rest of the connected read has to come from the ground colour under the tufts.
   Instances scaled down towards 0.3 hide less.
4. Close up the outline is polygonal. A blade has 3 or 4 levels, so its edge shows a corner at each level and the
   tufts look like small broad leaves, not like fine grass. At 212 px per metre a tuft is about 22 to 42 px wide
   over the preview's scale range and the corners do not show.
5. The tip is one vertex, a point of about 65 degrees. It is soft, not round.
6. Double-sided. The back of a blade is lit correctly only if the engine flips the normal on back faces. Blender
   does. Not tested natively.
7. Vertex colours depend on the importer. They must be used as the albedo and read as linear values. Not tested
   natively; see the questions below.
8. Blades of neighbouring tufts pass through each other at this density. They are opaque, so the crossings are hard
   lines. They show in the 2:1 tile and not at 1:1.
9. Without cast shadows the tufts have no contact shade on the ground. One tile on the comparison sheet shows the
   same view with shadows on: the tufts sit on the ground better and the patch gets busier.
10. No wind and no LOD are authored. The v coordinate runs from root to tip if a later shader wants to sway them.
11. The turf colour in two tiles is assumed, and so is the ambient colour of the E020 frames.

## To confirm natively

- An unlit view of one tuft should show `8C9044` on the body and `5C7640` at the root. A white or grey tuft means
  the vertex colour is not used as albedo. Roots near black or a pale tuft mean the values were read as sRGB.
- If the engine stores vertex colours in 8 bits per channel, the darkest channel (blue at the root, 0.049 linear)
  keeps about 12 steps. Not tested.
- Back faces under the sun should be lit like front faces that look the same way.
- Whether the instance height factor scales height only or the whole tuft. At 1.35 on height only, A is 12.6 cm
  high on an unchanged footprint.

## Not done

- No Godot or Windows test, no performance test.
- No texture, no normal map, no alpha, no wind, no LOD, no flowers, no second plant family.
- No change to any layout, transform, density, mask, ground colour or shader.
- No GU002.

## Proposed next action

Codex's native study at the existing seeded transforms, with the three variants mixed. Fable waits for it and starts
nothing else.
