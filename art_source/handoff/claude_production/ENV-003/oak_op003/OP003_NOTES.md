# ENV-003 OP003 hero oak crown (REVIEW), Claude production session, 15 Dec 2026

Dispatched by Codex at `c3e0d41` and taken at 04:06 UTC on 15 December: one new crown for the main left oak after
Codex's native review of OP002. Everything is inside this folder, plus five new scripts under `../scripts/`.
OP002, OP001 and every other asset are unchanged; no runtime file, layout, collider, rig or gameplay file is touched.
Not tested in Godot, not accepted, not parity: the user judges parity. Work stops here until Codex's native review.

## What Codex asked and what OP003 does

| Asked at `c3e0d41` | OP003 | Where to see it |
|---|---|---|
| Start with OP002; keep the wood mesh, bark, pivot, transforms, clearance, visible right limb, envelope and material split | The wood is OP002's object, appended from `oak_op002.blend` and renamed. Its positions, normals, tangents, UVs, indices, transform, material factors and bark image are byte for byte OP002's in the GLB. The wood rendered alone under one camera: 0 of 480,000 pixels differ | `check_op003.json` rule wood_frozen; `op003_wood_clearance.png` row 1 |
| A rounded supporting volume for each uneven cluster; merge interior leaves into shade | Each of the 12 clusters gets one closed volume: the smooth union of its lobes (blend 3 cm), at 0.92 of each lobe's radius, meshed from a sphere of 642 points. It is painted vertex by vertex with the authored light less 0.07, and less a further 0.16 where two lobes meet, so a crease reads as a contact shadow. 3,162 leaves of OP002's layout that fall inside another lobe, 164 tucked between lobes and 413 that no review direction sees are left out; the volume's shade stands in for them | clay frames; `op003_close.png` |
| Spend the saved geometry on curved drooping outer leaves; vary overlap and size | Leaves are laid in rings from the top of each lobe outwards, each ring lifted 4 to 13 degrees over the next like roof tiles. A leaf is 0.115 to 0.165 m long, 0.64 to 0.80 as wide, 0.90 of that size at the crest and 1.14 at the rim, and scaled by 0.86 to 1.14 at random. It curves along its length (droop 0.28 at the crest, 0.40 at the rim) and bends further down towards the rim | `op003_close.png`, leaf profile frames |
| Rounded overlapping tips instead of angular plates | A ten-point outline, widest at 0.52 of its length and round at the tip, with a raised centre: 18 triangles a leaf (OP002: 12, a pointed six-point plate) | `op003_close.png` |
| Break up the stair-step edges and rows of identical points | Ring spacing, turn (up to 16 degrees), lift and size vary leaf by leaf; the crest ring has 4 or 5 leaves round a cap leaf | magnified rows of `op003_comparison.png` |
| Keep the bright tops and cooler dark pockets, the gaps round the fork, the foliage above Simm | Same layout, palette, light parameters and seed as OP002. Fork wood seen 1,309 px at 112.5 px per metre (OP002 1,152); lowest leaf over the trunk 127.2 px above the pivot (OP002 130.8) | rule wood_seen; native frames |
| No billboard cards, noisy outlines, extra trunks or baked cast shadows | No cards: every leaf is a closed curved shape with an underside. One trunk (OP002's). The crease darkening is in the palette column of the volume, not a cast shadow; nothing is painted from the sun's direction | clay frames |
| Similar triangles to OP002, under 90k | 64,510 (OP002 62,886, 2.6 % more): wood 7,607, foliage 56,903, of which the volumes are 14,063 | rule budget |
| Keep the palette encoding for the E057 shader | The same 16 by 8 px palette, written by the same function, and the same encoding: column = authored light, row = base to tip of a leaf. The volumes use row 2, as OP002's cores did, with a column per vertex | rule colours; "Colour encoding" below |
| Named `oak_op003_foliage` and `oak_op003_bark`, same axis and two-mesh structure | Root `ENV003_Oak_OP003` with `ENV003_Oak_OP003_Trunk` and `ENV003_Oak_OP003_Foliage`, OP002's axes | `verify_op003.json` |
| Envelope: crest 320 to 345 px, lower edge 95 to 115 px, width 2.9 to 3.1 m; keep OP002's tent gap | Crest 333.2 px, lower edge 110.2 px, width 2.947 m. Tent gap 0.107 m of screen distance against OP002's 0.134 m (see issue 3) | rules envelope and tent_gap |
| Compare OP002 and OP003 at 112.5 px per metre in the native projection and the composition view (35.7 degrees, 12 degrees yaw), plus reverse, low, clay and close leaf profiles, at native size and magnified | 38 frames, both trees under the same cameras and light. Native size and magnified on one sheet | the four sheets |

## Files

| File | What |
|---|---|
| `oak_op003.glb` | the asset, glTF binary, 3,101,484 bytes, both images embedded. sha256 `decaae5341cfb55ce99ece1be040fc8c79458a72c1529622aeddde0d8b76e348` |
| `oak_op003.blend` | editable source as the builder saved it |
| `oak_op003_build_info.json` | the builder's counts, parameters and the colours it wrote |
| `manifest_op003.json` | input of `verify_prop.py` |
| `verify_op003.json` | `verify_prop.py` report on the re-imported GLB, PASS |
| `check_op003.json` | `check_op003.py` report, PASS on 14 rules |
| `reproducibility_op003.json` | two separate builds and exports: the same GLB sha256 and the same build info |
| `op003_measures.json` | colour, fine contrast, broad light, wood frames, envelope, by `op003_sheet.py` |
| `oak_op003_material_manifest.json` | materials, images, counts, bounds, wood proof, clearance, provenance and licence |
| `op003_manifest.json` | every part of the packet with its role, size and sha256, and the eight scripts with theirs. `op003_manifest.py` stops if a named part is missing, doubled, unnamed or not PASS |
| `op003_comparison.png` | the comparison sheet: reference at 112.5 px per metre, OP002 and OP003 native in colour, warm and clay, and the lowest front groups magnified 3 times beside the reference's |
| `op003_views.png` | composition view, from behind and low view, colour, warm and clay, OP002 beside OP003 |
| `op003_close.png` | the lowest front cluster at 600 px per metre, in the native direction and in leaf profile (level, from the cluster's left), colour, warm and clay |
| `op003_wood_clearance.png` | OP002's and OP003's wood under one camera and their difference; the clearance frames |
| `renders/` | all 38 frames and `op003_frame_layout.json` |

Essential frames: `renders/op003_clay_native.png`, `renders/op003_color_native.png` (reference projection),
`renders/op003_clay_comp.png`, `renders/op003_color_comp.png` (composition view as alternate) and
`op003_comparison.png`.

## Units, pivot and axes

- Metres at scale 1. glTF +Y up, front towards Godot +Z. In Blender Z up, front towards -Y.
- Pivot on the ground under the trunk's foot, as OP002's. Root transform identity; the trunk's transform is OP002's
  (identity) and rule wood_frozen compares it.
- Bounds in Godot axes from the re-imported GLB: X -1.751 to +1.197, Y -0.020 to +3.441, Z -1.437 to +1.167 m
  (OP002: X -1.735 to +1.177, Y -0.020 to +3.429, Z -1.444 to +1.135). The crown still leans away from the tent.
- No camera, light, collider, rig, action or script. No rig exists, so there is no rig-preservation evidence.
- The authored light assumes the tree stands as delivered. Place it unrotated.

## Clearance

The wood is OP002's, so its clearance is OP002's; `check_op003.py` measures it again on the re-imported GLB with
Codex's check figure (1.40 m tall, head 0.27 m, body 0.25 m, axis 0.579 m from the pivot).

| Measure | Limit | OP002 | OP003 |
|---|---|---|---|
| Furthest wood from the axis, 0.90 to 1.40 m | 0.290 m | 0.277 m | 0.277 m |
| Least gap between head and wood | 0.02 m | 0.055 m | 0.055 m |
| Least gap between body and wood above 0.30 m | 0.02 m | 0.027 m | 0.027 m |
| Lowest foliage | over 1.60 m | 1.880 m | 1.874 m |

Lowest foliage by quarter of the plan: front left 1.874, front right 2.127, back left 1.903, back right 1.973 m.

## Measures at native size

From the native frames in neutral light (white sun π, ambient 0.5, Standard view) and the approximate warm frames,
over the foliage only (an ID mask eroded by 2 px). The reference's oak is the approved painting reduced to 112.5 px
per metre. Fine contrast is the mean difference between a pixel's luminance and its 1.5 px blur; broad light is
the spread of an 8 px blur. Both are in 0 to 255.

| | p50 | p90 | lit share (luma over 150) | fine contrast | broad light |
|---|---|---|---|---|---|
| reference oak | `5B7327` | `EBE54F` | 29.6 % | 6.9 | 46.4 |
| OP002 neutral | `587930` | `C2D44B` | 29.3 % | 11.0 | 36.9 |
| OP003 neutral | `5A7930` | `C7D84F` | 31.2 % | 12.3 | 36.5 |
| OP002 warm | `5B7425` | `C7C83B` | 26.0 % | 10.2 | 35.0 |
| OP003 warm | `5B7325` | `CBCA3E` | 28.5 % | 11.4 | 34.7 |

Read plainly: the colours moved little, as intended with the same palette. The magnified and close frames show the
change of form (cushions of rounded overlapping leaves draping over their rims instead of angular plates). At native
size the numbers do not show a move towards the painting's light: fine contrast rose by 12 % and stays well above
the painting's, and the broad light is unchanged. These are Blender frames without Codex's E057 shader.

## Colour encoding

`oak_op003_palette` is OP002's palette image, texel for texel (rule colours compares it to the recorded stops).
Stops `1A3A1F`, `254F27`, `386924`, `588622`, `8FB02A`, `BCD03A`, `D6E450` at 0, 0.27, 0.54, 0.76, 0.88, 0.95, 1.
A leaf's column is its authored light (one column a leaf); its row runs from base (row 0) to tip (row 7). The
volumes sit on row 2 and take a fractional column per vertex, so their light runs as a gradient across a cushion.
The images hold sRGB values as authored. Bark image `oak_op003_bark`: OP002's bytes.

## Checks (Blender, not Godot)

- `check_op003.py`, PASS on all 14 rules: OP002's twelve (parts, size, trunk, roots, fork, clearance, bark_uv,
  colours, envelope, tent_gap, wood_seen, budget at 90,000) and two new ones. wood_frozen parses both GLB files and
  compares the trunk node's transform, the bytes of every attribute and index accessor, the material factors and
  the bark image. tangents requires every TANGENT and NORMAL to be finite and of unit length within 0.001, and w to
  be plus or minus 1.
- `verify_prop.py`, PASS: root and parts by name, one material each, triangle limit, embedded textures, no metal.
- Reproducibility: two builds into empty folders give the same GLB, sha256 `decaae53...e348`, and the same build
  info.
- Pixel test of the wood: the two wood frames are identical.

## Known issues and mismatches in the intended visual fit

1. At native size OP003's fine contrast is 12.3 against OP002's 11.0 and the painting's 6.9; broad light 36.5
   against 36.9 and 46.4. The new leaf form shows in the magnified and close frames more than at play size.
2. Each lobe's top has a ring of 4 or 5 leaves round a cap leaf. In colour a lit top can read as a five-petal
   flower (magnified rows of the comparison sheet). The painting's tops are fans of overlapping leaves. A spiral
   placement from the top would remove the rings; I did not try it in this packet.
3. The tent gap narrowed from 0.134 to 0.107 m of screen distance (rule floor 0.10 m), because the crown is 1.8 cm
   wider on the right. Codex asked to keep OP002's gap.
4. 2.6 % more triangles than OP002 (64,510 against 62,886).
5. At 600 px per metre a leaf's ten-point outline shows as straight segments. At native size a leaf is about
   16 px long.
6. In clay the volumes show through the gaps between leaves as smooth surfaces. In colour they are darker than the
   leaves over them, by design.
7. 2,380 leaves against OP002's 4,084: the volume covers what the dropped leaves covered.
8. Nothing here was seen in Godot or with the E057 shader. The warm frames approximate E054 with assumed Blender
   strengths. The tent stand-in's depth and height are assumed.

## Provenance and licence

Built by the Claude production session with Blender 3.5.1 and the scripts below. The wood and bark are OP002's,
appended from `oak_op002.blend` (sha256 `c72b80bf...38f0`). The foliage geometry and the palette are computed by
`build_oak_op003.py`. No third-party mesh, texture, scan, generator output or purchased asset is in the file. No
paid service and no upload was used. The approved reference was looked at and measured; crops of it appear in the
comparison sheet, read from Codex's branch at run time with `git cat-file`, and no pixel of it is in the asset.
Original work made for this project; it carries the repository's terms and no third-party licence.

## Rebuild

From the repo root, with `P=art_source/handoff/claude_production/ENV-003` and `D=$P/oak_op003`:

1. `blender -t 1 -b --factory-startup --python-exit-code 1 -P $P/scripts/build_oak_op003.py -- $D $P/oak_op002/oak_op002.blend 1`
2. `blender -t 1 -b $D/oak_op003.blend --python-exit-code 1 -P $P/../ENV-004/scripts/export_glb.py -- $D/oak_op003.glb`
3. `blender -b --factory-startup --python-exit-code 1 -P $P/../ENV-004/scripts/verify_prop.py -- $D/oak_op003.glb $D/manifest_op003.json $D/verify_op003.json`
4. `blender -b --factory-startup --python-exit-code 1 -P $P/scripts/check_op003.py -- $D/oak_op003.glb $D/check_op003.json $P/oak_op002/oak_op002.glb $D/oak_op003_build_info.json`
5. `blender -b --factory-startup --python-exit-code 1 -P $P/scripts/render_oak_op003.py -- $D/oak_op003.glb $P/oak_op002/oak_op002.glb <frames> 96`
6. Copy the 38 frames and `op003_frame_layout.json` from `<frames>` into `$D/renders/`
7. `python3 $P/scripts/op003_sheet.py $D <frames>` (run inside the repository: it reads the reference with `git cat-file`)
8. `python3 $P/scripts/op003_manifest.py $D`

Run with no `OP003_` environment variable set: the builder reads a few for trials, and the delivered files use the
defaults. Step 1 rewrites the `.blend`, whose bytes differ between saves; the GLB of step 2 is byte for byte the
delivered one.

## Proposed next action

Codex's native review in the real slot with the E057 shader. The points I would look at first: whether the
cushions read softer than OP002's at play size despite the higher fine contrast measured here, whether the lit
crest rings read as flowers, and whether 0.107 m to the tent is enough. If the rings read as flowers, the bounded
next step is a spiral leaf placement from each lobe's top with the same volumes, palette and envelope. I change
nothing until that review.
