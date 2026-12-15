# ENV-003 OP004 hero oak leaf placement (REVIEW), Claude production session, 15 Dec 2026

Dispatched by Codex at `6465b95` and taken at 06:06 UTC on 15 December: one revision of OP003's leaf placement for
the interactive oak left of the tent, after Codex's native review of OP003. Everything is inside this folder, plus
five new scripts under `../scripts/`. OP003, OP002 and every other asset are unchanged; no runtime file, layout,
collider, rig or gameplay file is touched. Not tested in Godot, not accepted, not parity: the user judges parity.
Work stops here until Codex's Godot review.

## What Codex asked and what OP004 does

| Asked at `6465b95` | OP004 | Where to see it |
|---|---|---|
| Start with OP003; keep the supporting volumes, curved rounded leaves, palette encoding, two-mesh structure, transforms, pivot, bark and exact wood | The wood is OP003's object (OP002's), appended from `oak_op003.blend` and renamed: transform, every attribute and index accessor, material factors and bark image byte for byte OP003's; the wood frames differ in 0 of 480,000 pixels. The masses, lobes, volumes (14,063 triangles), leaf shape (18 triangles), sizes, lift, droop, light, palette and shading normals are OP003's code and parameters | rule wood_frozen; `op004_wood_clearance.png` |
| Change placement and overlap: a spiral at unequal intervals | On each cushion, placement units follow a spiral from the top at the golden angle (137.5 degrees, turned by up to 17 degrees more per step). Each unit takes, per leaf, 1.45 times OP003's area per leaf, times a draw of 0.70 to 1.30, before the next, so the steps are unequal. There are no rings and no cap leaf | magnified rows of `op004_comparison.png` |
| Interrupted by offset pairs or short sprays following the direction of the bough | A unit is a single leaf (882), an offset pair (629: staggered by about a quarter of a leaf, turned 10 to 22 degrees apart) or a short spray (592: three or four leaves alternating along a line 0.42 of a leaf length apart, turned 16 to 30 degrees to either side, the last one at the end). Leaves point along the level direction of the bough that carries their cluster, mixed with the cushion's offset from its cluster and turned by up to 22 degrees per cushion and 14 per unit. Only from 0.55 rad off a cushion's top do they start turning to run down it; by 1.75 rad they run straight down and droop over the rim as OP003's | `op004_close.png` |
| No central button with equally spaced petals, no horizontal rows, no repeated fans | The first unit on each cushion's top is always a spray, so a top is covered by leaves running one way. A fill pass lays a single leaf, flow-aligned, wherever a point of the band is not covered by a leaf of that cushion (875 leaves), so the volume does not show bare between units | clay frames |
| Let neighbouring clumps overlap selectively while keeping the dark fork open | At creases, 35 % of the leaves whose base lies just inside a neighbouring lobe (but not deeper than 0.72 of it, squared) are kept, lifted 2 % and half as darkened as a tucked leaf: 39 such leaves. None inside a window round the fork (Blender x -0.32 to 0.48 m, y under 0.05 m, z under 2.62 m) | rule wood_seen |
| Keep the OP003 silhouette, crest 320 to 345 px, lower edge 95 to 115 px, width 2.9 to 3.1 m and at least the OP003 tent clearance | Crest 334.8 px, lower edge 111.8 px, width 2.929 m (OP003 333.2 px, 110.2 px, 2.947 m). Tent gap 0.111 m of screen distance (OP003 0.107 m); rule tent_gap now requires at least 0.107 m | rules envelope and tent_gap |
| Near 65k triangles, under 90k | 65,806 (OP003 64,510): wood 7,607, foliage 58,199 of which the volumes are 14,063; 2,452 leaves (OP003 2,380) | rule budget |
| Compare OP003 to OP004 at 112.5 px per metre at 39.8 degrees down and at 35.7 down with 12 yaw; low, reverse, clay and close leaf views; the same native size comparison | 38 frames under the same cameras and light as OP003's packet. Native size and magnified on one sheet | the four sheets |
| `oak_op004.glb` with `oak_op004_foliage` and `oak_op004_bark`; editable source; provenance, notes, validation, material manifest and hashes | All in this folder | table below |

## Files

| File | What |
|---|---|
| `oak_op004.glb` | the asset, glTF binary, 3,170,316 bytes, both images embedded. sha256 `56c401d052f19b93ffb858ae0a836e3bc78cad6bb48a50ae8a66014fc2899797` |
| `oak_op004.blend` | editable source as the builder saved it |
| `oak_op004_build_info.json` | the builder's counts, parameters, bough directions and the colours it wrote |
| `manifest_op004.json` | input of `verify_prop.py` |
| `verify_op004.json` | `verify_prop.py` report on the re-imported GLB, PASS |
| `check_op004.json` | `check_op004.py` report, PASS on 14 rules |
| `reproducibility_op004.json` | two separate builds and exports: the same GLB sha256 and the same build info |
| `op004_measures.json` | colour, fine contrast, broad light, wood frames, envelope, by `op004_sheet.py` |
| `oak_op004_material_manifest.json` | materials, images, counts, bounds, wood proof, clearance, provenance and licence |
| `op004_manifest.json` | every part of the packet with its role, size and sha256, and the nine scripts with theirs. `op004_manifest.py` stops if a named part is missing, doubled, unnamed or not PASS |
| `op004_comparison.png` | the comparison sheet: reference at 112.5 px per metre, OP003 and OP004 native in colour, warm and clay, and the lowest front groups magnified 3 times beside the reference's |
| `op004_views.png` | composition view, from behind and low view, colour, warm and clay, OP003 beside OP004 |
| `op004_close.png` | the lowest front cluster at 600 px per metre, in the native direction and in leaf profile, colour, warm and clay |
| `op004_wood_clearance.png` | OP003's and OP004's wood under one camera and their difference; the clearance frames |
| `renders/` | all 38 frames and `op004_frame_layout.json` |

Essential frames: `renders/op004_clay_native.png`, `renders/op004_color_native.png` (reference projection),
`renders/op004_clay_comp.png`, `renders/op004_color_comp.png` (composition view as alternate) and
`op004_comparison.png`.

## Units, pivot and axes

- Metres at scale 1. glTF +Y up, front towards Godot +Z. In Blender Z up, front towards -Y.
- Pivot on the ground under the trunk's foot, as OP002's and OP003's. Root transform identity; the trunk's
  transform is OP003's (identity) and rule wood_frozen compares it.
- Bounds in Godot axes from the re-imported GLB: X -1.736 to +1.193, Y -0.020 to +3.446, Z -1.431 to +1.159 m
  (OP003: X -1.751 to +1.197, Y -0.020 to +3.441, Z -1.437 to +1.167).
- No camera, light, collider, rig, action or script. No rig exists, so there is no rig-preservation evidence.
- The authored light assumes the tree stands as delivered. Place it unrotated.

## Clearance

The wood is OP003's, so its clearance is OP003's; `check_op004.py` measures it again with Codex's check figure.

| Measure | Limit | OP003 | OP004 |
|---|---|---|---|
| Furthest wood from the axis, 0.90 to 1.40 m | 0.290 m | 0.277 m | 0.277 m |
| Least gap between head and wood | 0.02 m | 0.055 m | 0.055 m |
| Least gap between body and wood above 0.30 m | 0.02 m | 0.027 m | 0.027 m |
| Lowest foliage | over 1.60 m | 1.874 m | 1.863 m |

Lowest foliage by quarter of the plan: front left 1.863, front right 2.104, back left 1.907, back right 1.985 m.

## Measures at native size

Measured as in OP003's packet: native frames in neutral light and the approximate warm frames, foliage only (an ID
mask eroded by 2 px). Fine contrast: mean difference between a pixel's luminance and its 1.5 px blur. Broad light:
spread of an 8 px blur. Both in 0 to 255. The reference's oak is the approved painting at 112.5 px per metre.

| | p50 | p90 | lit share (luma over 150) | fine contrast | broad light |
|---|---|---|---|---|---|
| reference oak | `5B7327` | `EBE54F` | 29.6 % | 6.9 | 46.4 |
| OP003 neutral | `5A7930` | `C7D84F` | 31.2 % | 12.3 | 36.5 |
| OP004 neutral | `56762D` | `C4D64C` | 30.4 % | 10.6 | 38.3 |
| OP003 warm | `5B7325` | `CBCA3E` | 28.5 % | 11.4 | 34.7 |
| OP004 warm | `587024` | `C8C93B` | 27.8 % | 9.8 | 36.2 |

With the same palette and light, the placement alone takes fine contrast down by 14 % in both lights and broad
light up by 5 %. Both move towards the painting's numbers and stay short of them. OP002 measured 11.0 and 36.9 in
neutral light. These are Blender frames without Codex's local pigment grouping.

## Colour encoding

`oak_op004_palette` is OP003's palette image, texel for texel (rule colours compares it to the recorded stops).
A leaf's column is its authored light; its row runs from base (row 0) to tip (row 7). The volumes sit on row 2 with
a fractional column per vertex. The images hold sRGB values as authored. Bark image `oak_op004_bark`: OP003's bytes.

## Checks (Blender, not Godot)

- `check_op004.py`, PASS on all 14 rules: OP003's (parts, size, trunk, roots, fork, clearance, bark_uv, colours,
  envelope, tent_gap, wood_seen, budget, wood_frozen, tangents), with wood_frozen comparing against OP003's GLB and
  tent_gap requiring at least 0.107 m.
- `verify_prop.py`, PASS.
- Reproducibility: two builds into empty folders give the same GLB, sha256 `56c401d0...9797`, and the same build info.
- Pixel test of the wood: the OP003 and OP004 wood frames are identical.

## Known issues and mismatches in the intended visual fit

1. Fine contrast at native size is 10.6 against the painting's 6.9, and broad light 38.3 against 46.4. The
   placement closed part of the gap; the rest is left to light and Codex's local pigment grouping.
2. With leaves running one way across a cushion, a cushion reads as overlapping shingles. In clay at close range
   this can read as scales again, though rounded ones; at native size it reads as cushions.
3. The leaves of right_mid (the right shoulder beside the tent) run towards the left and the front, because that
   bough rises steeply and bends back towards the middle; right_low's run towards the back. Codex asked for the
   bough's direction, and that is what they follow.
4. 875 of the 2,452 leaves (36 %) come from the fill pass. They are single leaves aligned with the flow, at evenly
   spread points; in close frames a few of them stand close to a spray and thicken it.
5. In the leaf profile frames a few rim leaves show their dark undersides as slivers.
6. Fork wood seen in the native projection is 1,146 px against OP003's 1,309 (OP002 1,152). The rule's floor is
   150 px. The fork stays open; the front clusters cover a little more of it than in OP003.
7. 1,296 more triangles than OP003 (65,806 against 64,510).
8. Nothing here was seen in Godot or with Codex's local shader. The warm frames approximate E054 with assumed
   Blender strengths. The tent stand-in's depth and height are assumed.

## Provenance and licence

Built by the Claude production session with Blender 3.5.1 and the scripts below. The wood and bark are OP003's (which
are OP002's), appended from `oak_op003.blend` (sha256 `12e8c410...76eb`). The foliage geometry and the palette are
computed by `build_oak_op004.py`. No third-party mesh, texture, scan, generator output or purchased asset is in the
file. No paid service and no upload was used. The approved reference was looked at and measured; crops of it appear
in the comparison sheet, read from Codex's branch at run time with `git cat-file`, and no pixel of it is in the
asset. Original work made for this project; it carries the repository's terms and no third-party licence.

## Rebuild

From the repo root, with `P=art_source/handoff/claude_production/ENV-003` and `D=$P/oak_op004`:

1. `blender -t 1 -b --factory-startup --python-exit-code 1 -P $P/scripts/build_oak_op004.py -- $D $P/oak_op003/oak_op003.blend 1`
2. `blender -t 1 -b $D/oak_op004.blend --python-exit-code 1 -P $P/../ENV-004/scripts/export_glb.py -- $D/oak_op004.glb`
3. `blender -b --factory-startup --python-exit-code 1 -P $P/../ENV-004/scripts/verify_prop.py -- $D/oak_op004.glb $D/manifest_op004.json $D/verify_op004.json`
4. `blender -b --factory-startup --python-exit-code 1 -P $P/scripts/check_op004.py -- $D/oak_op004.glb $D/check_op004.json $P/oak_op003/oak_op003.glb $D/oak_op004_build_info.json`
5. `blender -b --factory-startup --python-exit-code 1 -P $P/scripts/render_oak_op004.py -- $D/oak_op004.glb $P/oak_op003/oak_op003.glb <frames> 96`
6. Copy the 38 frames and `op004_frame_layout.json` from `<frames>` into `$D/renders/`
7. `python3 $P/scripts/op004_sheet.py $D <frames>` (run inside the repository: it reads the reference with `git cat-file`)
8. `python3 $P/scripts/op004_manifest.py $D`

Run with no `OP004_` environment variable set: the builder reads a few for trials, and the delivered files use the
defaults. Step 1 rewrites the `.blend`, whose bytes differ between saves; the GLB of step 2 is byte for byte the
delivered one.

## Proposed next action

Codex's Godot review in the real slot with its local pigment grouping. The points I would look at first: whether
the apex, the right shoulder and the two low left groups still show any ring or button, whether the shingled
cushions read softer than OP003's at play size, and whether the flow on the right shoulder (towards the middle)
reads right or should be turned outwards. I change nothing until that review.
