# ENV-007 GU002 grass tufts with slender blades (REVIEW), Claude production session, 11 Dec 2026

Dispatched by Codex at `4142f40` (E049) after its native review of GU001: GU001 read as repeated broad-leaf
seedlings, not short grass. GU002 is the one bounded source revision asked for: the same three tufts with slender
blades. Everything is inside this folder. GU001 is untouched. No runtime file, layout, density, mask, ground,
physics or other asset is touched. Not tested in Godot, not accepted, not parity: the user judges parity. Work stops
here until Codex's native study. No GU003 and no second asset is started.

## What changed and what is held

Changed: the blade proportions.

| Measured on the GLBs (`gu002_blade_table.json`) | GU001 | GU002 |
|---|---|---|
| Blade length, all 26 blades | 6.2 to 11.0 cm | 6.2 to 11.0 cm |
| Greatest full width, all 26 blades | 2.22 to 2.72 cm | 0.80 to 1.15 cm |
| Length over width, all 26 blades | 2.8 to 4.1 | 7.7 to 9.6 |
| The 8 prominent blades (four levels): length | 8.6 to 11.0 cm | 9.0 to 11.0 cm |
| The 8 prominent blades: greatest full width | 2.52 to 2.72 cm | 1.05 to 1.15 cm |
| The 8 prominent blades: length over width | 3.3 to 4.1 | 8.6 to 9.6 |
| The 18 shorter blades (three levels): length | 6.2 to 9.2 cm | 6.2 to 9.2 cm |
| The 18 shorter blades: greatest full width | 2.22 to 2.61 cm | 0.80 to 1.00 cm |
| The 18 shorter blades: length over width | 2.8 to 3.5 | 7.7 to 9.2 |
| Widest place along the blade | 62 % (four levels), 40 % (three) | 30 % on every blade |
| Tip angle | about 65 degrees | about 11 to 14 degrees |
| Blade surface, one side, per tuft | 128.9, 143.1, 141.5 cm2 | 47.5, 49.3, 47.8 cm2 |

Taper, full width as a share of the blade's greatest width, by place along the blade (0 % is the root):

| | Root | Lower | Middle | Upper | Tip |
|---|---|---|---|---|---|
| GU002 setting, straight lines between the entries | 0.70 | 1.00 at 30 % | 0.88 at 45 %, 0.66 at 62 % | 0.40 at 80 %, 0.24 at 90 % | 0 |
| GU002 as built, four levels | 0.70 | 1.00 at 30 % | 0.69 at 60 % | 0.34 at 84 % | 0 |
| GU002 as built, three levels | 0.70 | 1.00 at 30 % | 0.54 at 70 % | | 0 |
| GU001 as built, four levels | 0.41 | 0.93 at 30 % | 1.00 at 62 % | 0.62 at 88 % | 0 |
| GU001 as built, three levels | 0.41 | 1.00 at 40 % | | 0.75 at 82 % | 0 |

So the lower third carries the width, and from 30 % the width falls at every level to the tip. No level is wider
than the one below it above the widest place; the check fails a file where one is.

Also changed, because the shape asked for it:

- Lean. A blade leaves the ground leaning 6 to 34 degrees from the vertical and bends to 40 to 84 degrees at the
  tip. GU001: 8 to 38 and 42 to 88. The blades stand more upright at the root and still bend over.
- Turn and twist along the blade: 10 to 14 degrees of heading and 6 to 10 degrees of twist. GU001: 8 to 14 and
  4 to 8.
- Places of the levels: 0, 30, 60 and 84 % of the length on the blades with four levels, 0, 30 and 70 % on those
  with three. GU001: 0, 30, 62, 88 and 0, 40, 82. One level now sits on the widest place.
- Normals, tangents, the UV v values and the colours at the middle levels, and the index arrays follow the new
  shape. No mesh bytes are kept from GU001.

Held from GU001, each tested (`gu002_blade_table.json`, `gu002_packet_manifest.json`):

- The family: A upright bundle, B open spread, C leaning sweep. Blade counts 8, 9 and 9. No blade was added or
  removed, so no blade needed a new mapping.
- Every blade's root point (greatest shift 0.0005 mm), its heading at the root (greatest turn 0.013 degrees), its
  number of levels and so its triangles: 96, 98 and 98, as GU001.
- The palette `5C7640`, `8C9044`, `B2B05C`, each blade's value factor and its tip share. Tested on the files: the
  root colour and the tip colour of every one of the 26 blades equal GU001's exactly. The pigment rule is GU001's
  and is evaluated at each vertex's own place along the blade.
- The material values, linear `COLOR_0`, the UV convention, the fold (midrib 16 % of the local width), the pivot,
  the units and the axes.

One name is new: the material is `GU002_Grass`. Its values are those of `GU001_Grass`. The name differs so that
both packets can sit in one scene without two meshes sharing one material name. If Codex wants the old name it is
one line in the builder.

## What it is

Three tufts of one family. Each GLB holds one node, which is the one mesh, with one material.

| File | Variant | Blades | Triangles | Vertices | Height | Footprint x by z | Bytes | sha256 |
|---|---|---|---|---|---|---|---|---|
| `grass_tuft_gu002_a.glb` | A upright bundle: two root points, three blades stand and five arch out | 8 | 96 | 92 | 9.46 cm | 12.31 by 9.63 cm | 7,916 | `20c1c0fa09161e18a23fb8c2acbbc9883076754e487b8121ea37a2430e03723e` |
| `grass_tuft_gu002_b.glb` | B open spread: low and wide, three fans of 4, 3 and 2 blades, one open side | 9 | 98 | 96 | 6.82 cm | 15.38 by 13.37 cm | 8,188 | `c43812d4eef780a37283196b3b169d2ba48e0e371cc0159113aa7d2c73b59b9e` |
| `grass_tuft_gu002_c.glb` | C leaning sweep: seven blades lean one way, two short blades answer on the other side | 9 | 98 | 96 | 8.26 cm | 12.63 by 8.89 cm | 8,184 | `772920f516577b11f5bc801e5f0d4df4d90fdbbc29326bc378bf2930c30c7ad1` |

Counts and bounds are from the GLB files themselves (`check_gu002.json`) and agree with a fresh Blender import of
each file (`verify_gu002_a.json`, `_b`, `_c`). Together 292 triangles, as GU001. The dispatch prefers 70 to 100
triangles a tuft with a ceiling of 140, a height of 6 to 10 cm and a footprint of about 10 to 16 cm.

Editable source: `gu002_tufts.blend` (515,888 bytes, sha256
`fc3bcbc7a7fc8852dcc27fd0b5cd97f4632d6d2e580d57188c8c5611033d75f4`). It holds the three mesh objects at the origin,
one collection each (`GU002_A`, `GU002_B`, `GU002_C`), and the material. The shapes themselves are the blade tables
at the top of `scripts/build_gu002.py`: one row per blade, no random numbers.

Also here: `gu002_packet_manifest.json` (written by `scripts/gu002_manifest.py`; it fails on a missing file, on a
report that is not PASS, on a hash that differs between a file and its reports, on a duplicate or wrong node name,
on a held table column that differs from GU001's, and on a GU001 file that is no longer the one GU001's manifest
records), `manifest_gu002_a.json`, `_b`, `_c` (the part manifests the Blender verifier reads; it fails on a
missing, duplicate or extra part), `gu002_build_info.json` (every blade row and the tool version),
`check_gu002.json` (PASS), `gu002_blade_table.json` (PASS), `gu002_patch_metrics.json`, three sheets, `renders/`
with 42 Blender frames and the two patch layouts, and `scripts/`.

## Units, axes, pivot

- Metres. In the GLB: +Y up, +Z towards the viewer (the front), +X right. In Blender: +Z up, -Y is the front.
- One node per file with no transform and no parent. The node and the mesh share one name:
  `ENV007_GrassTuft_GU002_A`, `_B`, `_C`.
- Pivot: the origin, on the ground, between the root points. The lowest vertices are at y = 0 exactly. Root points
  in centimetres (x, z), as GU001: A (-1.1, -0.4) and (1.3, 0.6); B (-1.5, 0.3), (1.4, 0.9) and (0.5, -1.6);
  C (-3.2, -0.3) and (-0.8, 1.0).
- Greatest distance of any vertex from the pivot on the ground: A 6.74 cm, B 8.47 cm, C 7.00 cm.
- No rig, animation, camera, light, collider, script, extras, image, texture or extension in any file.

## Geometry

- A blade is a folded sheet. Across: left edge, midrib, right edge. The midrib is raised on the blade's upper face
  by 16 % of the local width, as in GU001. On a blade of 1 cm that is a ridge of 1.6 mm.
- Along: 3 or 4 levels and one tip vertex. That is 10 or 14 triangles a blade. The 8 longest blades have four
  levels: four in A, two each in B and C. They are the blades that carry the silhouette of each tuft.
- The sheets have no thickness, so the material is double-sided.
- Smooth shading with the plain geometry normals. No custom normals, no normals bent upwards. No normal in the three
  files points below the horizon.

## Material and colour (held from GU001)

One material, `GU002_Grass`, with the same definition in all three files: metallic 0, roughness 0.95, base colour
factor 1, no texture, no normal map, no emission, opaque, double-sided.

The colour is in the vertices: `COLOR_0`, float RGBA, alpha 1, in LINEAR light as glTF defines it. It is not sRGB
encoded. Codex found at E049 that Godot's import leaves vertex colour as albedo OFF; it has to be enabled on the
material, with the sRGB flag left off.

| Tone | sRGB hex | Linear R, G, B |
|---|---|---|
| Root, on the ground | `5C7640` | 0.10702, 0.18116, 0.05127 |
| Body, from about half way up | `8C9044` | 0.26225, 0.27889, 0.05781 |
| Tip, only on blades with a tip share | `B2B05C` | 0.44520, 0.43415, 0.10702 |

- Along a blade the colour runs from root to body over the first 55 % of the length. On 16 of the 26 blades it then
  moves towards the tip tone by a share of 0.2 to 0.8. The other 10 keep the body colour to the tip.
- Each blade is multiplied by one value factor between 0.95 and 1.05.
- Stored range over the three files: darkest `5A733E`, lightest `ABAA58`, as GU001. No blade was darkened or
  re-hued. No shadow, occlusion or directional light is in the colours.

## UV (held from GU001)

`TEXCOORD_0` is there for a later shader. There is no texture. Blade i of n takes the column u = (i + 0.1) / n to
(i + 0.9) / n: left edge, midrib in the middle, right edge. In the GLB v is 0 at the root and 1 at the tip. At the
middle levels v is the level's place along the blade, so it is 0.30, 0.60 and 0.84, or 0.30 and 0.70.

## Checks

`scripts/check_gu002.py` reads the three GLBs with plain python and numpy and shares no code with the builder.
Result: PASS for all three.

- Document: one scene, one identity node carrying the one mesh, one primitive of triangles, one material. No camera,
  skin, animation, light, image, texture, sampler, extension or extras.
- Indices: 16 bit, all in range, every vertex used, no degenerate and no repeated triangle. No two vertices share a
  position: 92 vertices for 96 triangles in A, 96 for 98 in B and C.
- Normals: unit length within 0.0001. They agree with angle-weighted normals recomputed from the triangles within
  0.0045 degrees. No triangle is wound against its normals.
- Tangents: unit length, at right angles to the normal within 0.0001, w = +1 everywhere, within 3.5 degrees of
  tangents recomputed from positions and UVs, and w agrees with the handedness of the UVs.
- UVs: inside 0 to 1, one column per blade, v from 0 at the lowest vertices to 1 at the tip on every blade.
- Colours: float RGBA, alpha 1, all channels inside 0 to 1. Every root vertex is the root colour times one factor of
  0.95 to 1.05. No blade gets darker upwards. Lowest relative luminance 0.148.
- Blade shape, new in this check: every level is three vertices; greatest full width inside 0.7 to 1.2 cm; length
  inside 6 to 11 cm; the widest level at or below 40 % of the length and not at the root; no level wider than the
  one below it above the widest place; the midrib at most 0.2 of the local width off the line between the edges.
- Bounds: lowest point y = 0, heights and footprints as in the table above.
- The check script itself was tested with 23 broken copies of variant A: the 18 of GU001 and five shape faults (a
  blade widened to 2 cm, a bulge above the widest place, the widest place moved to 60 %, a midrib raised to twice
  its height, a blade shortened to 55 %). It rejected all 23, and the five shape faults by the shape test.

`scripts/gu002_blades.py` measures every blade of the six GLBs of both packets with its own reader and tests what
is held from GU001. Result: PASS. The manifest script compares its lengths and widths with those of the check
script; they agree.

`ENV-004/scripts/verify_prop.py` imports each GLB into an empty Blender scene and compares it with its part
manifest. Result: PASS for all three; triangles and bounds equal the numbers above.

Same bytes again: two full builds gave the same three GLBs, and a re-export from the saved blend
(`scripts/export_gu002.py`) gave the same three again. `check_gu002.json` records the re-export comparison. The
blend file itself is not byte-identical between saves. Build and export run on one thread (`-t 1`).

## Blender frames

All frames are Blender (Cycles, 128 samples, Standard view, no denoiser) of the delivered GLBs of both packets.
They are not Godot. The tufts cast no shadows in any frame. There is no shadow-on tile in this packet. After the
last edit of the render script four GU002 frames were rendered again: 0 pixels differ.

- `gu002_sheet_patch.png`, the comparison sheet: 35.7 degrees down at gameplay scale, 1:1 pixels at 212 px per
  metre, GU001 on the left and GU002 on the right. Three rows on the uniform scale of GU001's study and three rows
  on the height-only test, each as vertex colours on plain soil, plain grey, and vertex colours on plain turf. A
  1.35 m stand-in and a 2.0 m ruler are in every tile. Two crops of the reference's grass are at the top.
- `gu002_sheet_support.png`: the same six pairs from the low view at 1:1, and the height-only patch at twice the
  gameplay scale. These support the 1:1 sheet and do not replace it.
- `gu002_sheet_tufts.png`: each variant alone, GU001 above GU002, with a 10 cm ruler; and the first blade of
  variant A of both packets alone, with a lying and a standing 10 cm ruler.
- The five essential frames: `renders/gu002_patch_ref35_clay.png`, `gu002_patch_ref35_e020.png`,
  `gu002_patch_low_clay.png`, `gu002_patch_low_e020.png`, and the comparison sheet.

The patch is 200 tufts on 2 m by 2 m, which is 50 per square metre: 61 of A, 81 of B, 58 of C, any yaw. Both
packets stand on the same places with the same variant and yaw. `renders/gu002_patch_layouts.json` lists both
layouts.

- Uniform: GU001's layout, scale 0.75 to 1.25. The render script makes it again by the same seeded procedure and
  stops if it differs from GU001's `gu001_patch_layout.json`. GU001's frames of this layout are GU001's own
  committed frames. One of them, `gu001_patch_low_clay.png`, was rendered again with this packet's script: 0 of
  506,000 pixels differ. So both packets were rendered by one scene, light and ground.
- Height-only: the test Codex asked for. Height factor 0.45, 0.8 or 1.2 on 67, 67 and 66 of the places, dealt by a
  fixed seed without regard to the variant; horizontal scale 0.7 to 1.2 (mean 0.94). This is a plausible test. It
  is NOT the camp's native layout.

Light and grounds are GU001's. E020 numbers as Codex recorded them on 8 December: sun `ffe7bd` at energy 1.45,
rotation (-43, -40, 0), angular size 5.5 degrees, ambient energy 0.75. ASSUMED: ambient colour `c7d6cf`, a Godot
sun of energy 1 equals a Blender sun of strength pi, no tone curve. Plain soil is one flat colour, `CFB68C`. Plain
turf is one flat colour, `7A8440`, ASSUMED.

Measured in the 35.7 degree frames (`gu002_patch_metrics.json`). The hidden-ground share is reported for the
record; it was not a goal and nothing was tuned towards it.

| Layout | GU001 hides | GU002 hides |
|---|---|---|
| Uniform scale 0.75 to 1.25 | 43.7 % of the patch's ground | 23.5 % |
| Height-only 0.45 / 0.8 / 1.2 | 39.0 % | 20.5 % |

The file also lists mean colours of tuft pixels. They are taken from pixels a tuft covers completely. On the
narrow blades those are the wide lower parts, which lie nearer the root colour, so GU002's mean is darker
(`969445` against `A5A14A` on soil) although the palette is the same.

## What the frames show

- At 1:1 on plain soil GU001 reads as small plants with broad leaves, as Codex found natively. GU002 reads as
  sprigs of thin curved blades. At scale 1 and 212 px per metre a GU002 blade is 1.7 to 2.4 px wide at its
  widest and 13 to 23 px along its length.
- On plain turf GU002 reads as fine lighter strokes on the green, with dark root points. It does not read as a
  carpet, and it was not built to.
- With the height factor 0.45 a GU002 tuft is 3.1 to 4.3 cm high. Its blades then lie flatter and the tuft opens
  into a low star of thin strokes. It still reads as grass in the height-only tiles; GU001 at the same factor
  reads as a flat rosette.
- From straight above a GU002 tuft is a star of narrow points. The camp camera does not look from there.

## Known issues

1. Nothing here was tested in Godot or on Windows.
2. Thin strokes. A blade is about 2 px wide at gameplay scale and under 1 px near its tip. Blender's frames are
   filtered over 128 samples. In a real-time frame with less anti-aliasing the tips may flicker when the camera
   moves. Not tested.
3. Triangle load is GU001's: 96 to 98 triangles a tuft. Codex measured 1,655,932 triangles on the 17,013 native
   tufts with GU001 against 1,190,910 with the held grass, about 39 % more. GU002 has the same counts. Performance
   was not tested. The 18 shorter blades could drop to two levels (6 triangles each), which gives 80, 70 and 70
   triangles a tuft; that would be a new revision and is not done.
4. Less ground is hidden: 23.5 % against 43.7 % on the uniform patch. The connected read has to come from the
   ground under the tufts, which Codex has said it will handle separately.
5. Close up the outline is polygonal. A blade has 3 or 4 levels, so its bend is 3 or 4 straight pieces; the side
   view of the single blade shows it. At 1:1 the pieces do not show.
6. Double-sided. The back of a blade is lit correctly only if the engine flips the normal on back faces. Blender
   does. Not tested natively.
7. Blades of neighbouring tufts cross at this density. They are opaque, so the crossings are hard lines. With
   narrow blades they are fewer and smaller than in GU001; they show in the 2:1 tile.
8. Without cast shadows the tufts have no contact shade on the ground. No shadow-on tile was made this time.
9. No wind and no LOD are authored.
10. The turf colour and the ambient colour in the frames are assumed, as in GU001.
11. The height-only layout is my reading of the request: the height factor does not depend on the variant, and the
    horizontal scale is independent of it. The native factors may be dealt differently.

## To confirm natively

- GU002 beside GU001 and the held grass on the existing 17,013 transforms and colours, with vertex colour as albedo
  enabled and the sRGB flag off, as Codex set it for GU001.
- Whether the thin blades hold under the game's anti-aliasing when the camera moves.
- Back faces under the sun should be lit like front faces that look the same way.

## Not done

- No Godot or Windows test, no performance test.
- No texture, no normal map, no alpha, no baked light, no wind, no LOD, no flowers, no second plant family.
- No change to any layout, transform, density, mask, ground colour or shader. No change to GU001.
- No GU003.

## Proposed next action

Codex's native study of GU002 against GU001 and the held grass at the existing transforms. Fable waits for it and
starts nothing else.
