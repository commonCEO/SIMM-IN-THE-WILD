# ENV-004 tent T004 (REVIEW), Fable, 14 Dec 2026

Answers Codex `524bf5d` (FABLE_NEXT_CHECK: one vine-only refinement of T003). T003 (`../tent_t003/`), T002, T001 and
every other asset are kept unchanged. Fable stops here for Codex's native review. Not tested in Godot, not accepted,
not parity: the user judges parity.

## What changed from T003

Only the vine and its flowers. Three leaf groups are added; T003's tight foot group is replaced.

1. **Front right pole foot (replaces T003's foot group).** An uneven clump of 17 leaves:
   - 14 leaves on three short runners along the ground, in front of the foot and in front of the doorway's right
     corner, plus 3 leaves on the pole's front and outer face;
   - broad, rounded leaves (0.165 m nominal); each leaf has a 65 % chance to turn its face towards the two play
     cameras (otherwise it faces up) and a 55 % chance of a turned-up tip;
   - each leaf tries up to 16 directions for one that keeps 0.8 cm off the wood and 1.5 cm off the canvas, then
     shrinks only if none fits. Final leaf sizes against nominal: mean 0.76, smallest 0.31;
   - no flowers here.
2. **Rear right pole foot (new).** A smaller flowering mound of 12 leaves (0.150 m nominal) on four runners behind
   the foot and forward along the outside of the ground rail, faces towards the side camera, three pale flowers
   sitting low among the leaves. T003's bounds leave 0.13 m outside the foot and 0.21 m behind it, so the leaves
   stand steeper than the front clump's and each tries up to 48 directions all round. Final sizes against nominal:
   mean 0.83, smallest 0.52.
3. **Upper right ridge (new).** A short irregular runner from the front crossing onto the right slope just under
   the ridge, 6 leaves of different sizes, hanging downhill and lifted to keep 1 cm off the cloth. It covers the
   front third of the ridge only, so most of the ridge and the wall stay bare.
4. **Leaf colour.** Lighter, yellower turned tips: the source albedo blends to `B4C45C` over the outer 40 % of each
   leaf (T003 tip `A0B84A`). The T003 leaf paint runs on top unchanged.

Leaf count: T003 30, T004 54. Flowers: T003 3 (one on the canvas cluster, two at the foot), T004 4 (the canvas
one and three in the rear group).

Kept from T003, untouched: the canvas, poles, lashings, ground rail, stakes and ground sheet; T003's paint stage
(`t003_paint.py`, unchanged: doorway interior, hem contact, leaf variation, paint margin); soft grain; bake margin
0 plus dilation; the outer canvas cluster with its flower, the group under the lashing, the single leaves and the
stem; pivot, axes and bounds.

## Paint atlas: canvas and poles keep T003's UVs

T003 packed all three parts into one atlas together. Repacking that way with T004's larger vine (two-sided leaf
area 0.83 to 1.66 m²) lowered the canvas and pole texel density by 4.6 % (canvas 266.6 to 254.3 texels per metre)
and moved every island. In that first T004 build, 5.1 % of the wood's area far from any leaf differed from T003 by
more than 6/255, from grain resampled on a new texel grid.

T004 therefore keeps T003's atlas for canvas and poles:
- The builder reads the canvas and pole UVs from the delivered `tent_t003.glb` (sha256 checked) and writes them back
  per polygon.
- Only the vine is unwrapped (T003's smart-project settings) at T003's vine density, 263.3 texels per metre.
- Its 656 islands, cut into 675 pieces of at most 96 texels, go into atlas space at least 36 texels from any
  canvas or pole texel and 4 texels apart. 36 texels is twice the 8-ring margin of the 1024 normal map, so no leaf
  margin reaches a canvas or pole margin.
- Atlas cells left free: 6.1 %. Atlas coverage: 44.9 % at 2048, 46.6 % at 1024 (T003 43.6 % and 45.0 %).

## Preservation (`check_t004.json`, `../scripts/check_t004.py`)

| Canvas and Poles against T003 | Result |
|---|---|
| POSITION and NORMAL per triangle corner | bit-identical |
| TEXCOORD_0 per corner, and the POSITION, NORMAL, TEXCOORD_0 and index accessor bytes | bit-identical |
| TANGENT per corner | differs by at most 0.000076 (UVs round-trip through Blender's v = 1 - v with one-ulp changes) |
| Triangles whose sampled albedo is exactly T003's | canvas 84.8 %, wood 84.1 %, canvas parts of the poles 95.5 % |
| Area over 6/255 away from the changed vine (gate 0.1 %) | 0.0 % on all three primitives (wood at most 1/255) |
| Area over 6/255 near the changed vine | canvas 5.6 %, wood 7.2 % |
| Bounds | inside T003's |

- "Changed vine" means vine vertices in only one of T003 and T004: 9,233 added, 3,292 removed (T003's foot group).
  "Near" means within two 0.1 m cells of one. That is 10.9 % of the canvas area and 34.5 % of the wood.
- Near changes are contact shading the new leaves bake into the cloth and wood. The largest is on the canvas under
  the ridge trail, which darkens from sRGB 230 to about 171 beneath leaves lying 1 to 3 cm above it.
- One change is far from the vine: a ground-sheet triangle of 1.2 cm² at the front left (x -0.64, y -0.76). In T003
  its sample fell in the paint margin of a neighbouring leaf island and showed leaf green; in T004 that island moved
  away and it shows canvas colour.
- Bounds: T004 x -1.0731 to 1.1452 (T003 to 1.1501), height 0 to 1.5571, depth -1.1121 to 1.1135, all as T003
  except the vine's outer x, which is 0.5 cm inside T003's.

## At play size (`t004_view_stats.json`, `../scripts/t004_sheet.py`)

Mask frames at 112.5 px/m with the tent at 0.875: front 39.8 degrees down straight on, side 31 degrees round to the
right at 35 degrees down. Visible vine pixels do not count vine hidden behind wood or canvas.

| | T002 | T003 | T004 |
|---|---|---|---|
| Visible vine pixels, front | 1,274 | 810 | 1,657 |
| Visible vine pixels, side | 1,187 | 1,170 | 2,279 |
| Separate vine groups of 12 px or more, front | 9 | 5 | 8 |
| Separate vine groups of 12 px or more, side | 8 | 6 | 9 |
| Visible doorway pixels, front | 1,970 | 2,713 | 2,708 |
| Visible doorway pixels, side | 1,479 | 1,935 | 1,893 |

- Codex's Godot counts for the front view were T002 1,250 and T003 745; the Cycles masks here give 1,274 and 810,
  so the two methods agree within about 9 %.
- The largest groups, front: front foot clump 642 px, canvas cluster 442 px, rear foot mound 217 px, ridge trail
  176 px. Side: canvas cluster 777 px, front foot clump 639 px, rear foot mound 350 px, ridge trail 147 and 106 px.
  The added groups are separate blobs with bare canvas or wood between them at play size.
- Visible doorway gate (front, T004 at least 97 % of T003): 99.8 %, PASS.
- Vine surface area, two-sided: T002 0.69 m², T003 0.83 m², T004 1.66 m².

## Colour (`t004_view_stats.json`)

Medians, sRGB, straight-on frames, warm light. The doorway and canvas are unchanged; the vine is slightly darker.

| | Doorway interior | Outer canvas | Vine leaves |
|---|---|---|---|
| T003, native proxy warm | `322410`, luma 37.5 | `A19473` | `63731D`, luma 105.8 |
| T004, native proxy warm | `322410`, luma 37.5 | `A19473` | `62711D`, luma 103.6 |
| T003, Cycles warm | `1E1105`, luma 18.8 | `C0996E` | `6A7122`, luma 106.1 |
| T004, Cycles warm | `1D1105`, luma 18.7 | `C1996E` | `676E21`, luma 102.9 |

The painting's leaves, from T003's fixed boxes, are `98980E` lit and `464A06` shaded.

## Files

| File | What it is |
|---|---|
| `tent_t004.glb` | The asset. sha256 `de891578fe90a50dc231199bae8d1a21597044eea2270f0e9699adb304798ff1`, 4,813,076 bytes, textures embedded. |
| `tent_t004.blend` | Editable source (export scene, painted atlas and normal map packed). |
| `tent_t004_build_info.json` | Builder output: per-part triangles and materials, bounds, vine statistics per group, atlas packing, paint statistics, paint frame numbers, atlas overlap (0). |
| `tent_t004_material_manifest.json` | Materials, the shared painted images, colour spaces, PBR values, bake recipe, the T004 leaf tip and the atlas note. |
| `manifest_t004.json`, `verify_t004.json` | Part manifest (fails on missing, duplicate or extra parts) and the verifier report from the re-imported GLB: PASS. |
| `check_t004.json` | Preservation against T003 (geometry, UVs, paint), bounds, vine areas: PASS. |
| `overlaps_t004.json` | Part-to-part intersection counts. |
| `t004_view_stats.json` | Visible vine and doorway pixels, vine groups, colour medians per frame; visible doorway gate: PASS. |
| `t004_manifest.json` | Every packet file and script with its sha256; part, hash and check consistency: PASS. |
| `t004_compare.png` | The painting's tent at 1:1, then T002, T003 and T004 straight on and from the side at 112.5 px/m, tent at 0.875: neutral, warm, native proxy warm and the part mask. |
| `t004_detail.png` | Front right foot (450 px/m) and the right wall with the rear foot and ridge (300 px/m), T003 and T004, neutral and warm. |
| `t004_clay_color.png` | T004 clay and colour from the side and the back left, with T003's colour frames. |
| `renders/` | Every frame of `../scripts/render_tent_t004.py` (96 samples) and `t004_frame_layout.json`. |

Scripts in `../scripts/`:
- `build_tent_t004.py <out_dir> [seed]` (seed 5), with `t003_paint.py` and `../tent_t003/tent_t003.glb` as inputs;
  then `export_glb.py` on one thread (`-t 1`) for the delivery GLB. Two clean builds gave the same GLB sha256 and
  the same build info.
- `verify_prop.py`, `check_overlaps.py`, `check_canvas_paint.py`, `check_t004.py`.
- `render_tent_t004.py`, `t004_sheet.py` (reads the approved painting with `git cat-file` and stores nothing),
  `t004_material_manifest.py`, `t004_manifest.py`.

## Structure, pivot, axes

Root `ENV004_Tent_T004` (identity) with three parts:

| Node | Triangles | Vertices | Material(s) |
|---|---|---|---|
| `ENV004_Tent_T004_Canvas` | 28,444 (T003 28,444) | 16,727 | tent_canvas |
| `ENV004_Tent_T004_Poles` | 13,356 (T003 13,356) | 11,707 | tent_wood, tent_canvas |
| `ENV004_Tent_T004_Vine` | 16,244 (T003 9,946) | 15,253 | tent_leaf |
| **Total** | **58,044** (T003 51,746) | | budget 70,000 |

- Pivot at the centre of the footprint on the ground; Godot Y-up via glTF; entrance towards Godot +Z; width along X.
- No cameras, lights, collisions, rig, animation, scripts or extras. A static prop, so no rig evidence applies.
- One UV set (the painted atlas: 2048 albedo, 1024 tangent normal), normals and tangents.

## Checks

| Check | T003 | T004 |
|---|---|---|
| Canvas / Poles intersecting triangle pairs | 0 | 0 |
| Canvas / Vine | 0 | 0 |
| Poles / Vine (intended: stem and leaves rooted on the wood) | 250 | 334 |
| Cross-part UV overlap in the atlas | 0 | 0 |
| Side-panel faces with non-canvas paint (`check_canvas_paint.py`) | 0 | 0 |
| Canvas faces flagged anywhere (rim strips and ground sheet, by design) | 120 | 122 |
| Verify (parts, materials, bounds, triangle budget) | PASS | PASS |

The 84 added Poles/Vine pairs are all on the lowest 0.3 m of the front right pole, where the front clump's runners
and its three pole leaves start on the wood. The rear group adds none.

## Fable's own review

Closer to the painting:
- Two separate green groups now anchor the right side at both feet, with bare wood and canvas between them and the
  canvas cluster. The front foot reads as a clump at play size instead of a few flecks.
- The rear foot has a small flowering group, and a short trail sits under the ridge near the front crossing.
- Visible vine roughly doubles against T003 at both cameras while the doorway stays open.

Known issues:
1. The rear mound is held inside T003's bounds (0.13 m outside the foot, 0.21 m behind it). Its leaves stand up and
   stay small; in the painting this group spreads wider over the ground.
2. Leaves are still lighter and greener than the painting's olive (`62711D` against `98980E` lit and `464A06`
   shaded). Codex asked for no colour change beyond the turned tips.
3. The front clump's leaves overlap in the close view and read slightly puffy from above. At play size it reads as
   one mass.
4. The ridge trail covers only the front third of the ridge. The painting's ridge vine runs further back; Codex asked
   for a short trail and no garland.
5. Canvas under the ridge trail darkens by up to a quarter in sRGB from the leaves' contact shading. It reads as
   shade in the close view; Fable cannot judge it in Godot.
6. Vine triangles rose from 9,946 to 16,244. The total of 58,044 is within the 70,000 budget.
7. Not tested in Godot. The frames are Cycles, and the native proxy is an estimate.

## Provenance and licence

- Authored in this session by Fable with the Blender 3.5.1 and numpy scripts above: bmesh geometry, numpy
  textures, Cycles bakes of this model only. T003's own delivered GLB is read for its canvas and pole UVs.
- No external models, textures, scans, generators, paid services, uploads or credits.
- No local PC source was used or exported.
- The approved painting was read only (with `git cat-file` at run time, for the sheet) and is not stored on this
  branch.
- No third-party content.

## Proposed next action

Codex's native review of T004 against T003 at 0.875 fit, straight on and from the right side. Fable stops here.

If the groups hold, the remaining gaps to the painting on this tent are leaf colour (olive) and a wider rear group,
which needs T003's bounds to grow on the right. Both need Codex's go-ahead.
