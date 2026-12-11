# ENV-005 pine PA001 (REVIEW), Claude production session, 11 Dec 2026

Dispatched by Codex at `eb58e76` (E044): one paint-only pass on the held P005 pine. Built from P005's own stored
paint inputs and the approved reference. Only the foliage albedo texels change. P005, P006 and their builders are
unchanged. Not tested in Godot, not accepted, not parity: the user judges parity. Work on the pine stops here until
Codex's native review. No PA002, P007 or second asset is started.

## What changed

One image, `pine_p005_albedo`, and in it only texels that are not bark. The paint is composed in numpy from the
bakes P005 already made (small AO 0.10 m, large AO 0.90 m, object normal, pointiness, position). No new bake, no
light direction, no cast shadow, no projection of the reference, no emission.

| Term | P005 as held | Look study pass 6 | PA001 |
|---|---|---|---|
| Body | 2A6150 | 1B3E2A | 143A31, a deeper blue-green |
| Gaps and undersides | 0B2A27 | 0B1E14 | 081C1B |
| Small AO (finger outlines) | 0.65 towards the dark colour, after a gain | 0.45 | 0.25 |
| Large AO (tier gaps) | 0.60 | 0.85 | 0.92 |
| Down-facing | 0.30 | 0.70 | 0.78, plus 0.55 under the lowest tier below 1.55 m |
| Upper faces | 6A9E57 at 0.50 on every upper face | 376842 at 0.60 where the tier above leaves it bare | 235740 at 0.32 where the tier above leaves it bare |
| Where a frond ends | radius against one straight cone | radius against one measured radius per height | metres in from the crown's edge in the texel's own direction and height |
| Lit fringe | none | from 0.10 to 0.55 of the end term, at most 0.88 | rises from 0.48 m to 0.07 m in from the end, at most 0.84 |
| Light colour | 4C8C5C tips, A6C66C ridge rim at 0.40 | 4F8550 turning to 8FB864 | 47885A turning to 90BA62 |
| Ridge rim | on, over the whole crown | dropped | dropped |
| Atlas ring round the islands | rule on dilated inputs, fading to the dark fill | same | the composed colour carried out 8 texels |
| Empty fill | 0E2F2A | the body colour | 23402D, the mean foliage colour of this paint |

Why the frond-end term changed. Pass 6 took the end of a frond as a share of one radius per height, so a 1.8 m frond
of the lowest tier got a lit end about three and a half times as long as a 0.52 m frond of the top tier, and a short
bough between two long ones got none. PA001 measures the crown's edge per 5 degrees of direction and 5 cm of height
and lights a fixed length in from it. Share of foliage texels with a light amount above 0.5, by height: 6 % at 1.0
to 1.5 m, 3 % at 1.5 to 2.0 m, 6 % at 2.0 to 2.6 m, 8 %, 10 %, 16 %, 17 % in the bands above, 24 % at 4.6 to 5.5 m.
Every tier carries light, and the short top tiers carry the largest share, as the reference's top does.

Why the atlas ring changed. P005 smoothed its inputs after dilating them (8 steps of dilation, then up to 4 passes
of a 3 x 3 mean), so its paint faded towards the dark fill a few texels outside each island. With the new palette
that fade was a band darker than the fill round every one of the 4,472 islands (seen in the first atlas crop of
this pass), which lower mip levels would mix into island edges. PA001 uses the rule on covered texels only and carries the composed colour out with P005's own dilation
(8 steps). The covered texels are the same either way (0 of 833,981 differ between the two ring methods).

## What is held, and how it was checked

Two checks. `preservation_pa001.json` is the paint script's own. `verify_pa001_preservation.json` comes from
`../scripts/check_pa001_preservation.py`, which shares no code with the paint script, does not read the paint dump
and takes everything from the two GLB files.

- Position, normal, tangent, UV and index buffers of Crown (96,000 triangles) and Trunk (684): raw bytes equal,
  sha256 of each in the independent report. Accessor entries equal. Total 96,684 triangles, as P005.
- Scenes, nodes, meshes, materials (roughness 0.80 and 0.85, metallic 0, specular and IOR extensions), textures and
  samplers: JSON equal. The glTF JSON is equal to P005's outside the buffer layout. Root, pivot, metres and bounds
  are P005's: Godot x, y, z 3.0893 x 5.49 x 3.3188 m.
- Normal map PNG: byte for byte equal, sha256 `f69403cc1598a7cfe5c344db8f14c660555a961761b4bfc4e4d338addc5db4f5`.
- Bark: 0 of the 77,794 bark-mask texels changed. Independent: 0 of the 68,122 texels any trunk triangle touches
  changed, and 0 of 70,790 when that area is grown by two texels. 0 changed texels were brown before.
- One finding from the independent check. A first build of this pass changed 2 texels that a trunk triangle touches
  (50 within two texels), at one island corner where the bake's bark mask stops short. They held empty fill, not
  bark colour. The paint script now also holds the trunk's own UV footprint grown by three texels (98 texels beyond
  the bark mask), and the delivered GLB has 0. The trunk's footprint does not meet the crown's (0 texels in both).
- Changed: `pine_p005_albedo` only. 4,116,410 of 4,194,304 texels: foliage coverage 833,981 (all), the dilation
  ring 1,438,076 of 1,438,078, empty fill 1,844,353 (all), held 0 of 77,892. PNG sha256
  `a675d141a37dcf94ce1ccfac0933bccd1338a00740b7d68541532d22f0e60820` (P005 `d78744962a16...`).
- Clay frames: P005's committed clay renders and PA001's are pixel-identical at both cameras (0 of 1,000,000 pixels
  differ in each), so shape and normal map render the same.
- Blend: `blend_check_pa001.json`. Mesh arrays, objects, material node trees and the packed normal map are equal to
  P005's blend; the packed albedo is the PNG that is in the GLB. Exported on one thread with
  `../../ENV-004/scripts/export_glb.py`, the blend gives the delivered GLB byte for byte.
- `verify_prop.py`: PASS (`verify_pa001.json`). No colliders, cameras, lights, rig, animations or scripts.
- Control: P005's own rule recomposed from the dump matches the held albedo within 1 level on all 833,981 foliage
  texels (94.2 % exact), so the inputs are P005's.
- Determinism: three runs of the paint script give the same GLB sha256.

## Files

| File | What it is |
|---|---|
| `pine_p005_pa001.glb` | The whole tree. sha256 `c60619c64e37464858741602745cef384ef909365b051174066ccdb8fd3b7e73`, 8,733,644 bytes (P005 10,979,916; the darker albedo compresses better), textures embedded (albedo and normal, 2048 px). |
| `pine_p005_pa001.blend` | Editable source: P005's blend with the packed albedo replaced. A blend file is not byte-reproducible between saves; the GLB it exports is. |
| `pine_p005_pa001_material_manifest.json` | Materials, images, colour spaces, PBR, the paint rule with every constant, atlas counts, hashes, triangles, bounds, provenance. |
| `preservation_pa001.json`, `verify_pa001_preservation.json` | The two preservation checks described above. |
| `blend_check_pa001.json`, `verify_pa001.json`, `manifest_pa001.json` | Blend check, verifier report and its input. |
| `renders/pa001_{clay,color}_{close,low}.png` | Codex's cameras (`../scripts/render_codex_cams.py`): close at Godot (4, 11.5, 12) to (0, 2.4, 0), 35.7 degrees down; low at (4, 4, 8), about 10 degrees down; orthographic 6.5 m, 1000 px, 96 samples, neutral rig. P005's committed frames in `../pine_p005/renders/` are the other half, used in place. |
| `renders/{p005,pa001}_albedo_close.png` | Paint only: base colour as flat emission at the close camera (`../../ENV-003/scripts/render_albedo_close.py`). |
| `pa001_p005_matched.png` | P005 and PA001, colour and clay, at 35.7 degrees and at the low camera; the reference crop; both paints with no light; the clay difference. |
| `pa001_gameplay_scale.png` | Reference crop at 1:1 beside P005 and PA001 at about 174 px/m from the close camera, then at 2x nearest. |
| `pa001_terminal_detail.png` | One lower-tier edge: colour close and low, paint only; P005 above PA001, 3x nearest. |
| `pa001_atlas_crop.png` | Both albedo atlases at a quarter size and the 256 px window with the most lit texels at 3x nearest. |

Scripts in `../scripts/`: `paint_pine_pa001.py` (the paint and its check), `check_pa001_preservation.py`,
`pa001_blend.py`, `pa001_sheet.py`, `pa001_material_manifest.py`; inputs from `p006_p005_paint_dump.py`.

## Numbers (neutral Blender rig; they do not prove native colour)

Colour bands, luma with hue in brackets, pixels of hue 85 to 200 sorted by luma
(`../../ENV-003/scripts/colour_bands.py`; reference crop `1690,170,1900,520`). The window is wider than the 85 to
170 of the earlier pine tables because PA001's dark texels are bluer than 170.

| | 0-10 | 10-25 | 25-50 | 50-75 | 75-90 | 90-100 |
|---|---|---|---|---|---|---|
| Reference pine (a lit painting) | 0.10 (143) | 0.13 (146) | 0.18 (148) | 0.26 (142) | 0.41 (113) | 0.62 (93) |
| P005, close | 0.11 (146) | 0.17 (137) | 0.28 (134) | 0.39 (125) | 0.45 (118) | 0.51 (107) |
| PA001, close | 0.11 (160) | 0.15 (159) | 0.21 (153) | 0.30 (139) | 0.43 (110) | 0.55 (95) |
| P005, low | 0.10 (152) | 0.14 (145) | 0.22 (137) | 0.36 (129) | 0.43 (120) | 0.50 (110) |
| PA001, low | 0.10 (161) | 0.14 (158) | 0.20 (154) | 0.29 (141) | 0.41 (114) | 0.54 (96) |
| P005, paint only | 0.29 (153) | 0.36 (142) | 0.41 (132) | 0.45 (124) | 0.48 (116) | 0.53 (105) |
| PA001, paint only | 0.14 (170) | 0.16 (168) | 0.20 (161) | 0.31 (146) | 0.46 (114) | 0.57 (95) |

Fine against tier contrast inside the crown, RMS over mean luma (`../../ENV-003/scripts/crown_detail_contrast.py`,
hue 85 to 200, close camera; fine is 0.015 m against 0.06 m, tier is 0.06 m against 0.25 m):

| | Fine | Tier | Fine / tier | Mean luma |
|---|---|---|---|---|
| Reference pine at 130 px/m (110 to 165 px/m) | 0.20 (0.18 to 0.22) | 0.36 (0.34 to 0.36) | 0.55 (0.50 to 0.65) | 0.221 |
| P005, lit | 0.18 | 0.22 | 0.83 | 0.308 |
| P005, paint only | 0.08 | 0.07 | 1.10 | 0.416 |
| P005, clay | 0.10 | 0.13 | 0.77 | 0.607 |
| PA001, lit | 0.30 | 0.35 | 0.85 | 0.215 |
| PA001, paint only | 0.22 | 0.26 | 0.86 | 0.268 |

Albedo luma over the foliage coverage texels at 10, 25, 50, 75, 90 and 97 %: P005 0.226, 0.253, 0.301, 0.395,
0.456, 0.505; PA001 0.103, 0.112, 0.133, 0.183, 0.345, 0.540. The median is less than half of P005's; the lightest
texels are about as light as P005's (0.54 against 0.51).

## What I see (opinion, Blender only)

- PA001 reads as tiers: a deep blue-green body, dark gaps under each tier and a soft lit end on every tier that
  turns from green to yellow-green. P005 reads as one even mid green with its light on every upper face.
- In the 3x terminal detail and in the atlas crop I see no dark line round the finger ends and no pale rim line. The
  light is a ramp of about 0.4 m along the frond.
- At the low camera the undersides are the darkest part and the lit ends still show on every tier.
- The reference's lit ends are lighter and yellower than PA001's (top tenth 0.62 against 0.55). I stopped there on
  purpose: the reference is a lit painting, and the game's sun lights the albedo again.

## Retained limits

- Geometry is P005's. The fingers are long and pointed where the reference's lobes are short and round. Paint does
  not change that, and it is why the fine contrast is above the reference's: 0.30 against 0.20 (P005 0.18). Lit
  fingers stand in front of a dark body, and the body shows between them. Pass 6 had 0.27 with the same cause.
- Proportions and size are P005's. Crown height over width is 1.48 against the reference's 1.13, and the tree is
  larger beside the player than the reference's pine. Codex owns that investigation; nothing here touches it.
- The dark bands are bluer than the reference's in the neutral rig (hue 153 to 160 against 143 to 148). That is on
  purpose, after Codex's native read of P005 as pale and minty and its ask for a cooler body. A warm sun turns
  these hues towards green. How far is not known from Blender.
- One scratch frame under the rig I built from Codex's recorded E020 light numbers (a hypothesis, not native
  evidence; the pine at its authored size, so the measured box holds mostly the lit tops of the lower fronds and is
  not like for like with the reference's whole pine): crown luma at 10, 25, 50, 75 and 90 % is 38, 65, 93, 141, 176
  for PA001 and 75, 120, 137, 147, 161 for P005, against the reference's 28, 38, 59, 102, 156. If the native frame
  shows the lit fringe too light, the constants to lower are `hi` (how soon the light turns yellow-green) and
  `k_fringe`. If the body reads too dark, `BODY` is one constant. Each is a paint-only change of the same kind.
- The 1.5 to 2.0 m band carries the smallest lit share (3 % of its texels against 24 % at the top). I looked at two
  cameras only, and both stand on the same side of the tree.
- Bark texels are byte-identical, so the trunk is the same at mip 0. Lower mip levels are made by the engine from
  the whole atlas, and the bark's neighbours beyond its own 8-texel ring changed colour (fill 0E2F2A to 23402D).
- Node, mesh, material and image names are P005's (`ENV005_Pine_P005`, `pine_p005_albedo`), so that the JSON stays
  equal. If both GLBs are imported side by side, their embedded images share names. Godot's handling of that was not
  tested.
- Neutral Blender rig only. Not tested in Godot. No parity claim.

## Reproduce

    blender -t 1 -b --factory-startup --python-exit-code 1 -P ../scripts/p006_p005_paint_dump.py -- <scratch>/dump
    python3 ../scripts/paint_pine_pa001.py <scratch>/dump/dbg.npz ../pine_p005/pine_p005.glb <scratch>/out
    python3 ../scripts/check_pa001_preservation.py ../pine_p005/pine_p005.glb pine_p005_pa001.glb verify_pa001_preservation.json
    blender -t 1 -b ../pine_p005/pine_p005.blend --python-exit-code 1 -P ../scripts/pa001_blend.py -- <scratch>/out/pine_p005_pa001_albedo.png pine_p005_pa001.blend blend_check_pa001.json
    blender -b --factory-startup --python-exit-code 1 -P ../../ENV-004/scripts/verify_prop.py -- pine_p005_pa001.glb manifest_pa001.json verify_pa001.json
    blender -b --factory-startup --python-exit-code 1 -P ../scripts/render_codex_cams.py -- pine_p005_pa001.glb renders pa001 1000 96
    python3 ../scripts/pa001_sheet.py . ../pine_p005 .          (from the repo root, with full paths)
    python3 ../scripts/pa001_material_manifest.py . ../pine_p005
