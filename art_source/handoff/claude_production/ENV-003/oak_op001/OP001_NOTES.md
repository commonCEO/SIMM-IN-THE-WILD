# ENV-003 OP001 hero oak (REVIEW), Claude production session, 12 Dec 2026

Dispatched by Codex at `26dea96` (committed 12:19 UTC on 12 December, taken at 13:06 UTC): one purpose-made hero
oak for the interactive slot left of the tent, designed from the approved reference's left middle oak. Everything
is inside this folder, plus seven new scripts under `../scripts/`. No runtime file, layout, collider or gameplay
file is touched. O008, BK001 and every other asset are unchanged. Not tested in Godot, not accepted, not parity:
the user judges parity. Work stops here until Codex's native review. No OP002 and no other asset is started.

## What it is

An oak built at the size the approved reference shows beside the player: 2.52 m tall and 2.56 m wide, one trunk on
the pivot about 0.5 m across, six roots, a fork at about 1 m into two side limbs and a leader, and a domed crown of
nine leaf clusters. It is a new tree, not a scaled O008. BK001 (O008 with painted bark), the baseline, is 4.46 m
tall and has 154,860 triangles; OP001 has 44,401.

| File | What |
|---|---|
| `oak_op001.glb` | the asset, glTF binary, 2,732,672 bytes, both images embedded. sha256 `4d0f98a694d23b61deeeac8505fd214a4a6bd6ca0b4ea8039317721374c1cc97` |
| `oak_op001.blend` | editable source as the builder saved it |
| `oak_op001_build_info.json` | the builder's counts and parameters, mass by mass, and the colours it wrote |
| `manifest_op001.json` | input of `verify_prop.py`: root, parts, materials, triangle limit |
| `verify_op001.json` | `verify_prop.py` report on the re-imported GLB, PASS |
| `check_op001.json` | `check_op001.py` report on the re-imported GLB, PASS on ten rules |
| `coverage/` | `birch_cover_pass.py` report and three ID maps: how much of the visible foliage is leaf, bare core or hole |
| `colour_compare_op001.json` | leaf and bark colours by percentile: the reference's oak and OP001's two close frames |
| `oak_op001_material_manifest.json` | materials, images, counts, bounds, measurements, provenance and licence |
| `op001_manifest.json` | every part of the packet with its role, size and sha256, and the ten scripts with their hashes |
| `op001_sheet_views.png` | comparison sheet: the reference oak beside OP001 in both review views, clay and colour, neutral and approximate warm light, at 212 px per metre |
| `op001_sheet_gameplay.png` | silhouette study and gameplay size at 112.5 px per metre: the reference, the slot with a 1.35 m figure and a tent stand-in, and BK001 beside OP001 under one camera |
| `op001_sheet_bark.png` | bark: reference trunk, delivered bark, UV checker, the bark image |
| `silhouette/` | the silhouette study as a GLB (the crown's lobes at full radius on the finished wood) and every lobe in numbers |
| `renders/` | five frames (close and low view in clay and colour, close view in approximate warm light) and `op001_frame_layout.json` |

The render script makes 19 frames. The other 14 are inside the three sheets and are not stored a second time.

## Units, pivot and axes

- Metres at scale 1. Built at final size, no fit factor.
- glTF +Y up, front towards Godot +Z. In Blender: Z up, front towards -Y.
- Root `ENV003_Oak_OP001` (identity) with `ENV003_Oak_OP001_Trunk` (material `oak_op001_bark`) and
  `ENV003_Oak_OP001_Foliage` (material `oak_op001_foliage`).
- Pivot on the ground under the trunk's axis. At every cut from 0.25 to 0.80 m the trunk's middle lies within
  0.015 m of the pivot.
- Bounds in Godot axes, from the re-imported GLB: X -1.182 to +1.374, Y -0.020 to +2.524, Z -1.111 to +1.103 m.
  The crown reaches 0.19 m further to the right than to the left.
- No camera, light, collider, rig, action or script. No rig exists, so there is no rig-preservation evidence.
- The crown's shade is authored for this orientation (see "Trade-offs"). Place it unrotated.

## The envelope against the reference

The silhouette was set first, as the dispatch asks. The reference's oak was measured in its own pixels (212 px per
metre, trunk foot at pixel 213, 620) before any geometry existed. The crown's outline fits an ellipsoid about 2.6 m
wide, 2.0 m deep and 1.2 m tall, centred 1.88 m above the foot. The lobes were placed on that dome and checked as a
clay silhouette beside the 1.35 m figure and the tent stand-in (`op001_sheet_gameplay.png`, row 1). The finished
tree measures as follows in the 35.7 degree view. Heights are on screen, above the pivot.

| Measure | Reference | OP001 |
|---|---|---|
| Crown width | 2.32 m up to the image's left edge: 1.00 m left of the foot (cut by the image), 1.32 m right | 2.66 m: 1.26 m left, 1.40 m right |
| Top of the crown | 2.32 m | 2.29 m |
| Crown underside over the trunk | 0.73 m | 0.76 m |
| Trunk width 0.30 m up | 0.50 m | 0.51 m |
| Root flare | 1.04 m | 1.15 m |

The on-screen trunk width includes the shoulders of the two back roots. The wood itself, cut level, is 0.45 to
0.52 m across between 0.30 and 0.80 m (0.47 m at knee height, 0.45 m). The player's collision cylinder is 0.64 m
across, so the trunk is narrower than the player's cylinder by 0.17 m at knee height.

Tent stand-in: a ridge tent 2.4 m wide, its centre 2.5 m right of the oak and 1.8 m behind it, as Codex gave. Its
depth (2.0 m) and height (1.5 m) are ASSUMED. In plan the crown ends 0.30 m short of that stand-in.

## What is in the tree

- **Trunk and roots.** One skinned mesh. The trunk is 0.49 m across at 0.25 m, 0.45 m at 0.35 m, 0.52 m at 0.55 m
  and 0.46 m at 0.80 m. Six buttress roots leave the foot and the shin by turns, run up the trunk as soft ridges
  and dive 7.5 cm under the ground; the mesh is cut at -0.02 m. The cut at 0.03 m is 1.00 by 1.05 m across.
- **Fork, limbs and boughs.** At 0.96 m the trunk divides into a left limb, a right limb and a leader that rises
  towards the back. The cut at 1.30 m shows three separate pieces of wood, 0.27, 0.20 and 0.28 m wide. Nine boughs
  leave the limbs and arch out and up into the clusters. Fifteen twigs are five-sided tubes. The builder stops if
  any wood ends outside a leaf mass.
- **Crown.** Eleven leaf masses of 71 lobes. Nine are the clusters seen from outside, radius 0.34 to 0.50 m, each a
  pile of four to six puffs round a smaller body. Two are dark inner masses that hang low inside the dome, so a gap
  between clusters shows dark leaves and not the ground behind the tree. The front cluster hangs in front of the
  trunk's top, left of the fork. The fork, the foot of the leader and the right limb show under the crown from the
  35.7 degree direction.
- **Leaves.** 2,760 leaves of 12 triangles, 0.120 to 0.155 m long and 0.66 to 0.80 as wide, with a seven-point
  outline and a blunt tip. 1,125 of them are fill leaves laid where a lobe's surface was still bare. About a third
  are tilted outwards, which feathers the outline. Every lobe has a closed core behind its leaves.
- **Shading normals.** Each leaf vertex carries a custom normal that leans 0.62 towards its puff's normal. A puff
  shades as one soft form and a single leaf catches less light of its own.
- **Leaf paint.** One 16 by 8 px palette, stops `1E3A16`, `2A4F1C`, `3B691D`, `588622`, `8FB02A`, `BCD03A`,
  `D6E450`. A leaf's column is its height on its puff and on its cluster, a small share for facing, and its
  cluster's offset. The two inner masses are darker by 0.20 of the range; the clusters on the right and at the
  back right, away from the native sun, by 0.05 to 0.13.
- **Bark.** One 256 by 1024 px image: warm brown (`9A6B3C` base, `B58552` ridge, `6E4A2A` groove) with a soft grain
  along the wood. It runs three times round every ring and once along the wood from the foot to the twig tips
  (3.2 m), so it does not repeat along the wood. The roots take the earthy foot of the image (`6A5830`), and the
  wood darkens gently at the two forks. No light, shadow or ambient occlusion is painted in.

## Colours against the reference

`op001_colour_compare.py` cuts the same window, relative to the trunk's foot, from the reference and from the two
close frames, keeps the leaf-coloured pixels (and, in a second window, the bark-coloured ones), sorts them by
luminance and reports the mean colour round each percentile.

| Leaves | p5 | p25 | p50 | p75 | p90 | p97 |
|---|---|---|---|---|---|---|
| Reference | `1E2A0D` | `344B1C` | `5A7126` | `A8AF2D` | `ECE650` | `FAF78A` |
| OP001, neutral light | `1B2A11` | `334B1A` | `6D882F` | `B2C745` | `D2E454` | `EFF963` |
| OP001, approximate warm light | `1D2A0D` | `2D4214` | `657823` | `B2B935` | `D6D541` | `F3EC4E` |

| Bark | p5 | p25 | p50 | p75 | p95 |
|---|---|---|---|---|---|
| Reference | `39250D` | `4E3213` | `5A3B19` | `684824` | `7B572E` |
| OP001, neutral light | `503720` | `583D23` | `5D4025` | `624528` | `8F6741` |
| OP001, approximate warm light | `4C341B` | `593B1E` | `613F20` | `684422` | `996738` |

The palette's upper stops were set from this comparison. With the first palette (top stop `B8CC34`) the brightest
tenth of the crown read `C2C739` under the warm light against the reference's `ECE650`. With the delivered palette
it reads `D6D541`. The reference's brightest leaves are still lighter and yellower than OP001's, and its darkest
bark is darker. Limits of the method: the reference's window also holds lawn and shrubs behind the tree, and the
frames are Blender renders under stand-in lights. The table says how the authored colours sit against the painting
under those lights. It does not predict the Godot frame.

## Colour encoding: a slip in the earlier palette-built packets

While choosing the bark colour I found that my earlier tree builders write their colours darker and more saturated
than the hex values in their notes.

- Mechanism: `bpy.data.images.new(name, w, h, alpha=False)` makes an 8-bit image tagged sRGB, and Blender stores
  what is written to its `pixels` unchanged. Those builders converted every authored colour from sRGB to linear
  first (`srgb_to_lin`) and then wrote it. The GLB therefore holds the linear numbers in an image that every
  renderer reads as sRGB.
- Evidence, from `python3 ../scripts/embedded_colours.py <glb> --stops <hex,...>`:

| GLB, image | Authored | Authored colour written as linear values | Embedded |
|---|---|---|---|
| `birch_b005.glb`, bark | ivory `ECE6D8` | `D6CAAF` | lightest texel `D6CAAF`, mean `C9BC9F` |
| `birch_b005.glb`, palette | top stop `ECE570` | `D6C829` | lightest texel `F5DA29` |
| `birch_b004_review.glb`, bark | white `EAE6DC` | `D2CAB7` | lightest texel `CCC3AF` |
| `oak_o006_review.glb`, palette | first stop `2E4322`, last stop `DCD558` | `070E04`, `B7AA19` | darkest `070D04`, lightest `BFB11A` |
| `oak_o008.glb`, bark grain (O006's image) | `625040` to `9C8A70` | `1F140D` to `554129` | `271A11` to `42301E` |

  A palette's rows vary a little round each stop, so its lightest texel is not exactly the stop. B005's bark is the
  exact case: its lightest texel equals the linear form of the authored ivory in all three channels.
- Affected, by reading the code: `build_birch.py` and `build_birch_b002.py` to `_b005.py` (palette and bark),
  `build_foliage_gate.py` to `_g005b.py` (palette), `build_oak.py` to `build_oak_o006.py` and
  `build_oak_o005_look.py` (palette, bark grain, moss). O008's GLB still carries O006's bark grain and moss images.
- Not affected: O008's leaf albedo and normal map, BK001's bark albedo and normal map (both builders convert to
  sRGB before writing), and OP001. I did not audit the builders of other tickets.
- What it means for B005: the lit leaves in the GLB are `F5DA29` where the notes say `ECE570`. That is a darker,
  more saturated yellow with less than half the blue. Codex reported that B005's foliage read mustard in the first
  warm-light render and corrected it with a palette adjustment of its own. This slip is the likely cause.
- OP001 writes sRGB values. `check_op001.py` rules on it: every palette texel in the GLB equals the builder's
  record, and the ends of the palette and the bark's mean lie at the documented colours.
- Nothing delivered was rebuilt. Codex judged those assets natively with the colours they hold, so a silent
  re-encode would change looks Codex has already tuned. See "Proposed next action".

## Blender checks (not Godot)

- **Reproducible.** Two builds in two folders gave byte-identical GLBs (sha256 above), build info included.
- **`verify_prop.py`: PASS** on the re-imported GLB. One identity root, two mesh parts with the named materials,
  no camera, light, animation or skin, no external image, metallic 0, UVs, normals and tangents present, pivot on
  the ground. 44,401 triangles (38,534 foliage, 5,867 wood) against a limit of 45,000.
- **`check_op001.py`: PASS on ten rules.**
  - parts, size (top 2.524 m, plan 2.556 by 2.214 m) and budget (44,401 of 45,000).
  - trunk: one closed piece at each of twelve cuts from 0.25 to 0.80 m, its middle within 0.015 m of the pivot
    (limit 0.04 m); 0.472 by 0.469 m at knee height (limits 0.46 to 0.58 m).
  - roots: the cut at 0.03 m is 0.999 by 1.053 m across, 2.1 to 2.2 times the width at knee height.
  - fork: three pieces of wood at 1.30 m.
  - bark_uv: no triangle on the trunk between 0.30 and 0.90 m spans more than 0.80 of a bark tile round the wood
    (198 triangles there); below 1.30 m such triangles cover 1.6 % of the wood's area (limit 2.5 %); over the whole
    tree 3.2 % of the triangles and 2.4 % of the area (limits 5 % and 4 %). No triangle is stretched over 1.6 along
    the wood. Up the trunk v rises by 0.3116 per metre against 0.3125 expected; u runs 3.0 round a ring.
  - colours: palette darkest `1B3414` and lightest `E4ED50` against the documented end stops `1E3A16` and
    `D6E450`; bark mean `986A3C` against the documented base `9A6B3C`; both images sRGB; every palette texel equals
    the builder's record.
  - envelope: the five measures in the table above, each inside its limits.
  - wood_seen: wood is 19.8 % of the tree's pixels in the close view and 32.7 % in the low view; 14.8 % and 9.8 %
    of the wood pixels lie above the lowest foliage pixel, which is the wood seen under and through the crown.
- **`birch_cover_pass.py`** (the script that measured the birches): bare core is 5.2, 3.8 and 5.2 % of the visible
  foliage in its three views (B005: 3.3 to 3.7 %; limit used in the manifest 6 %). See-through 1.4, 0.8 and 0.9 %.
- **Limits set after measuring.** The limits of bark_uv, colours (bark mean), envelope and wood_seen were set after
  a build was measured. They guard a later build against losing what this one shows. The reference's numbers under
  envelope were measured before the tree was built.

## Found and changed while building

- **Trunk too thin.** The first run of the check failed: the trunk measured 0.40 by 0.42 m at knee height against
  the reference's 0.50 m. The skin's radii were widened and the build repeated. It now measures 0.47 m there and
  0.51 m on screen.
- **A rule changed after it failed.** bark_uv first allowed wide triangles on 3 % of all the wood's triangles. The
  widened build measured 3.16 %. Of those 184 triangles, 136 lay above 1.30 m on twigs a few centimetres thick
  inside the crown, 42 on the roots and none on the trunk between 0.30 and 0.90 m. The rule now asks most where the
  wood is seen (none on the trunk, 2.5 % of the area below 1.30 m) and reports the whole tree as well. The check's
  header records the change.
- **The fork was hidden.** In the 35.7 degree view the front cluster first hung in front of the fork and hid the
  limbs. It was moved 0.18 m to the left and made narrower. The share of wood pixels above the lowest foliage pixel
  rose from 12.9 to 14.8 % in the close view and from 5.7 to 9.8 % in the low view.
- **Holes through the crown.** That move opened two holes to the ground behind the tree. A second dark inner mass
  closes them.
- **Colour encoding.** See the section above.

## Tests of the checks

- `check_op001.py` on an untouched re-export of the GLB: PASS. On fifteen damaged copies it exits 1 each time:
  thinned trunk (trunk), trunk moved 0.12 m (trunk), wood above 1.15 m removed (fork, wood_seen), shuffled UVs
  (bark_uv), all UVs in one column (bark_uv), palette converted to linear (colours, with and without the build
  info), bark converted to linear (colours, both ways), crown squashed (size, envelope), foliage subdivided
  (budget), renamed material (parts), renamed part (parts), scaled by 1.15 (size, bark_uv, envelope), roots removed
  (trunk, roots, envelope), crown flattened (size, envelope), crown widened (size, envelope).
- `op001_manifest.py` on an untouched copy of the packet: OK. On twelve damaged copies it exits 1 each time and
  writes neither manifest: a frame missing, a file with no name in the manifest, two frames with the same bytes,
  a check report set to FAIL, a verify report of another GLB, one byte added to the GLB, bare core raised to 7 %,
  a coverage report with five islands fewer, a build info with ten triangles more, a silhouette study of another
  seed, a frame at half size, the notes missing.

## Trade-offs

- **Clearance under the side limbs.** The two side limbs leave the trunk at about 1 m, as in the reference. Their
  underside is at 1.16 m at 0.45 m from the trunk's axis, 1.25 m at 0.55 m, 1.34 m at 0.65 m and 1.46 m at 0.80 m.
  These are the right limb's numbers; it is the lower of the two. A 1.35 m player whose axis comes closer than
  about 0.66 m on the left or right side puts its head into a limb.
  A trunk collider of radius 0.34 m or more, with the player's 0.32 m, keeps the player outside that. A collider
  that hugs the wood (0.24 m) does not. The collider is Codex's.
- **Lowest leaves.** The lowest leaf is 1.37 m above the ground (back left), 2 cm over the 1.35 m figure. The other
  quarters start at 1.43 to 1.47 m.
- **Baked shade.** The cluster offsets darken the side away from the native sun and assume the tree stands as
  delivered. Rotated by 180 degrees the darker clusters would face the sun.
- **One instance.** 44,401 triangles is sized for the single hero slot. It is 29 % of BK001's count, and still too
  many to scatter as a background tree.
- **Leaf light.** Top stop `D6E450` follows the reference's brightest leaves. Under a stronger or warmer sun than
  my stand-in it will read yellower. The palette is a 16 by 8 px image; the upper two columns are the ones to pull
  down if it does.

## Known issues and mismatches in the intended visual fit

- Leaves read as flat angular cards close up. The reference's leaves are rounder and softer.
- The clusters are more even in size than the reference's, and the crown's upper half is more uniformly lit.
- The roots read as six separate toes. The reference shows a continuous flared skirt with four or five short
  buttresses. Root flare is 1.15 m on screen against 1.04 m.
- The trunk has a slight waist: 0.45 m across at 0.35 m under 0.52 m at 0.55 m.
- The crown is 2.66 m wide on screen against about 2.6 m if the reference's crown is symmetric about its trunk; the
  reference's left edge is outside the image, so its true width is not known.
- In the 35.7 degree view the left limb stays behind the front cluster. The reference shows boughs on both sides.
- The UV checker shows a few small triangles at the fork that take a neighbouring limb's mapping. The grain turns
  there; no smear is visible in the colour frame.
- Bare core is 5.2 % of the visible foliage in two views, above B005's 3.7 %. The dark inner masses account for
  most of it; they are meant to read as shade.
- Bark under neutral light is lighter in its shadows than the painting (`503720` against `39250D` at the fifth
  percentile).
- The tent stand-in's depth and height are assumed, so the 0.30 m gap to it is indicative only.
- Nothing here was seen in Godot. The warm frames are an approximation and are labelled so.

## Provenance and licence

Built by the Claude production session with Blender 3.5.1 and the scripts named below. Geometry, bark image and
palette are computed by `build_oak_op001.py`. No third-party mesh, texture, scan, generator output or purchased
asset is in the file. No paid service and no upload was used. The approved reference was looked at and measured;
crops of it appear in the three sheets for comparison, read from Codex's branch at run time, and no pixel of it is
in the asset. Original work made for this project; it carries the repository's terms and no third-party licence.

## Rebuild

From the repo root, with `P=art_source/handoff/claude_production/ENV-003` and `D=$P/oak_op001`:

1. `blender -t 1 -b --factory-startup --python-exit-code 1 -P $P/scripts/build_oak_op001.py -- $D`
2. `blender -t 1 -b $D/oak_op001.blend --python-exit-code 1 -P $P/../ENV-004/scripts/export_glb.py -- $D/oak_op001.glb`
3. `blender -b --factory-startup --python-exit-code 1 -P $P/../ENV-004/scripts/verify_prop.py -- $D/oak_op001.glb $D/manifest_op001.json $D/verify_op001.json`
4. `blender -b --factory-startup --python-exit-code 1 -P $P/scripts/check_op001.py -- $D/oak_op001.glb $D/check_op001.json $D/oak_op001_build_info.json`
5. `blender -b --factory-startup --python-exit-code 1 -P $P/scripts/birch_cover_pass.py -- $D/oak_op001.glb op001 $D/coverage -1.182,-1.103,-0.02,1.374,1.111,2.524`
6. Silhouette study: `blender -t 1 -b --factory-startup --python-exit-code 1 -P $P/scripts/build_oak_op001.py -- <tmp> 1 silhouette`, then
   `blender -t 1 -b <tmp>/oak_op001_silhouette.blend --python-exit-code 1 -P $P/../ENV-004/scripts/export_glb.py -- $D/silhouette/oak_op001_silhouette.glb`
   and copy `<tmp>/oak_op001_silhouette_build_info.json` into `$D/silhouette/`
7. `blender -b --factory-startup --python-exit-code 1 -P $P/scripts/render_oak_op001.py -- $D/oak_op001.glb $D/silhouette/oak_op001_silhouette.glb $P/oak_bark_bk001/oak_bark_bk001.glb $D/renders 96`
8. `python3 $P/scripts/op001_sheet.py $D`
9. `python3 $P/scripts/op001_colour_compare.py $D`
10. `python3 $P/scripts/op001_manifest.py $D`

Step 7 writes all 19 frames; the packet keeps five of them, so remove the other fourteen before step 10 or the
manifest stops on files it has no name for. Steps 8 and 9 read the approved reference with `git cat-file`. Step 1
rewrites the `.blend`, whose bytes differ between saves; the GLB of step 2 is byte for byte the delivered one.

## Proposed next action

1. Codex reviews OP001 natively in the slot left of the tent. I start nothing else until then.
2. Points where I expect a bounded revision could be asked: the six separate root toes, the evenness of the
   clusters, the left limb hidden in the 35.7 degree view, and the top of the palette under the native sun.
3. Colour encoding: Codex decides whether any delivered asset should be re-encoded. My proposal is to leave the
   kept assets as they are, because Codex tuned the scene with the colours they hold, with one exception to
   consider: B005, where Codex had to correct the palette by hand. If Codex asks, I deliver B005 with the same mesh
   and UVs and its two images written as authored, for a side-by-side in Godot. I do not start it unasked.
