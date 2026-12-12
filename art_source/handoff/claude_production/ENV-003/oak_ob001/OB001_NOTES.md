# ENV-003 OB001 background oak (REVIEW), Claude production session, 12 Dec 2026

Dispatched by Codex at `e0a3a98` (committed 16:07 UTC on 12 December, taken at 17:06 UTC): one reusable, lighter
background oak for the 16 background slots, which now hold BK001. Everything is inside this folder, plus seven new
scripts under `../scripts/`. No runtime file, slot, layout, collider or gameplay file is touched. OP002, BK001, the
birches and every other asset are unchanged. Not tested in Godot, not accepted, not parity: the user judges
parity. Work stops here until Codex's native review. No OB002 and no other asset is started.

## What Codex asked and what OB001 does

| Asked at `e0a3a98` | OB001 | Where to see it |
|---|---|---|
| One shared mesh of about 25,000 to 40,000 triangles (BK001: 154,860 in each of 16 slots) | 33,271 triangles: 26,054 foliage, 7,217 wood. That is 21.5 % of BK001 and 52.9 % of OP002 | `check_ob001.json` rule budget |
| Match OP002's small grouped leaves and warm branching form | Leaves 0.120 to 0.155 m long, OP002's size, laid on rounded puffs. One trunk, forks at 1.50 and 1.75 m, four limbs and a leader | `ob001_sheet_views.png` |
| Broad softly modeled light and dark groups, curved normals, dark interlocking gaps | 13 leafed clusters on one dome and three dark inner masses behind the gaps. Each leaf's normal leans 0.70 towards its form's normal; 49 % of the foliage's corners are shaded more than 25 degrees off their own triangle | rule normals; clay frames |
| Avoid hot rosettes and repeated oversized plates | In the warm native frame 13.3 % of OB001's leaf pixels are over luminance 150, against 23.4 % for BK001 and 25.5 % for OP002 | `colour_compare_ob001.json` |
| A continuous root flare | The trunk widens into the ground all round. Its cross-section at 0.03 m is one piece, 0.40 m from the axis at the narrowest and 0.73 m at a root; the trunk's mean reach at 0.80 m is 0.28 m | rule flare; `ob001_sheet_detail.png` row 2 |
| Quiet bark | OP002's grain at 0.52 of its contrast on a darker base (`8E6238` against OP002's `9A6B3C`) | `ob001_sheet_detail.png` row 3 |
| Support arbitrary yaw: bake local occlusion and height, not a fixed sun direction | No term of a leaf's light knows a compass direction. Split into two halves along four axes, the crown's mean light differs by at most 0.0133 of the palette's width (OP002, which has a side term: 0.043) | rule any_yaw; the row frames |
| Retain the sRGB checks | Rule colours of `check_ob001.py`: both images hold the documented colours as sRGB bytes | `check_ob001.json` |
| Plausible occlusion and canopy depth with a narrower crown than BK001 | Crown 2.99 by 3.08 m (BK001 4.06 by 3.78 m), 1.83 m deep from top to underside, with inner masses | rule size; rule envelope |
| Judge in context before fixing the size | The first build was 4.13 m tall. Beside OP002 (3.43 m) at the slot transforms it stood over the hero oak, so the tree was lowered to 3.81 m. The size is one judgement made in Blender; scale per slot stays Codex's | "Found and changed" below |
| The key overlap test at the two given transforms, BK001 against OB001 | Rendered in clay, neutral and warm in both cameras, and counted on ID renders | `ob001_sheet_overlap.png`; `overlap/overlap_ob001.json` |
| Keep OP002's upper outline readable and let it dominate | Native camera: 86.3 % of OP002's foliage shows with OB001 as neighbours (68.7 % with BK001) and 78.8 % of its upper outline is kept (64.1 %) | table below |
| Back row with multiple rotations and a foreground edge close-up | Five OB001 at yaws 0, 72, 144, 216 and 288 degrees; the crown's lower front at 300 px per metre | `ob001_sheet_views.png` rows 4 and 5; `ob001_sheet_detail.png` row 1 |
| No slot changes; preserve the existing ground pivot | Pivot on the ground under the trunk, identity root. Nothing outside this folder and `../scripts/` is written | rule parts; rule trunk |
| Both cameras, E054 light, neutral and warm, clay, projection and overlap evidence, source, embedded PBR GLB, hashes, manifest, notes, provenance | All in this folder | `ob001_manifest.json` |

## What it is

An oak 3.81 m tall with a dome 2.99 m wide whose lowest leaves hang at
1.98 m. One trunk about 0.55 m across stands on the pivot and forks at 1.50 m into two
limbs and at 1.75 m into two more and a leader. 13 boughs and 26 twigs carry 13 clusters of
leaves: a lower ring of six at unequal heights, two that step up from it, an upper tier of four and a top. Three
inner masses without a ring of their own fill the middle, so a gap between clusters shows dark green and not the
ground behind the tree. The foot widens into the ground as one skirt with seven roots as its ridges.

| | BK001 | OB001 | OP002 |
|---|---|---|---|
| Triangles | 154,860 | 33,271 | 62,886 |
| Height | 4.44 m | 3.81 m | 3.43 m |
| Crown width | 4.06 m | 2.99 m | 2.91 m |
| Lowest foliage | 2.26 m | 1.98 m | 1.88 m |
| Crest on screen, native projection, px above the pivot | 453.8 | 342.2 | 338.0 |
| Foot across at 0.03 m | 1.34 by 1.14 m | 1.42 by 1.39 m | 1.00 by 1.05 m |

Sixteen slots hold 2,477,760 triangles with BK001 and 532,336 with OB001. BK001's foot is measured on its
vertices within 0.04 m of that height; the other two on the solid cross-section that rule flare cuts.

A leaf is a five-cornered plate. A leaf that lies on its puff has its top side only, 3 triangles; a leaf that
stands out from the puff (1,592 of 4,677) has an underside as well, 6 triangles.
Under the leaves every puff has a closed core, 7,247 triangles in all, which carries the dark colour seen
between leaves.

## Units, pivot and axes

Metres. glTF +Y up. Identity root `ENV003_Oak_OB001` with two meshes, `ENV003_Oak_OB001_Trunk` (material
`oak_ob001_bark`) and `ENV003_Oak_OB001_Foliage` (material `oak_ob001_foliage`). The pivot lies on the ground on
the trunk's axis: between 0.30 and 1.20 m the trunk's middle stays within 0.06 m of it (rule trunk). The mesh is
cut 0.02 m under the ground. Bounds in Blender Z-up metres: [-1.452, -1.61, -0.02] to [1.538, 1.465, 3.811]. The
tree has
no front. No camera, light, collider, rig, animation or script is in the file.

## The overlap test

OP002 at the origin, a near neighbour at Godot (-2.2, 0, -0.5) with the given basis and a further one at
(-2.7, 0, -2.5) with scale (1.0667, 1, 0.9667). Counted on ID renders at 225 px per metre
(`../scripts/ob001_overlap.py`).

| | Native, BK001 | Native, OB001 | Composition, BK001 | Composition, OB001 |
|---|---|---|---|---|
| OP002's foliage still visible | 68.7 % | 86.3 % | 74.5 % | 88.9 % |
| OP002's upper outline kept | 64.1 % | 78.8 % | 60.1 % | 81.2 % |
| Kept outline with a neighbour's crown right behind it | 0.0 % | 7.2 % | 0.0 % | 15.4 % |
| Neighbours' visible area over OP002's | 4.18 | 2.31 | 3.75 | 2.19 |
| Neighbour area higher on screen than OP002's crest | 7.67 m2 | 3.86 m2 | 8.29 m2 | 4.37 m2 |

With OB001 the near neighbour still stands in front of OP002's left edge. The two pivots are 2.26 m apart and
the crowns are 2.91 m and about 3.3 m wide (the slot scales the near neighbour by 1.10 along one axis), so some
overlap follows from the slots and not from the tree. The further neighbour stands 2.5 m behind and shows above
OP002's crest in both cameras.

## Colours against the reference

Leaf and bark pixels are classed and sorted by luminance as in the OP001 and OP002 packets
(`../scripts/ob001_colour_compare.py`). The three trees stand unscaled under one camera in `trio_warm_native`
and `trio_color_native`. Warm is the E054 stand-in light, neutral a white sun and white ambient.

| Leaves | p25 | p50 | p75 | p90 | p97 | over luminance 150 |
|---|---|---|---|---|---|---|
| Reference, upper right oak | `2B4318` | `4D6420` | `95A228` | `DDDC43` | `F8F679` | 25.0 % |
| Reference, lower left oak | `344B1B` | `4E6926` | `879730` | `C6C543` | `F2EE6C` | 21.5 % |
| BK001, warm | `283A11` | `4E601B` | `949A2D` | `DFD63C` | `FFF962` | 23.4 % |
| OB001, warm | `2C4115` | `465B1C` | `718429` | `A6AC33` | `CDCA3E` | 13.3 % |
| OP002, warm | `2E4317` | `5A7225` | `94A32F` | `C6C73A` | `E2DE44` | 25.5 % |
| OB001, neutral | `2E461A` | `496424` | `718D34` | `A4B742` | `C8D850` | 16.1 % |
| OP002, neutral | `314A1E` | `58792F` | `92AE3D` | `C1D44B` | `DCEB58` | 29.3 % |

| Bark | p5 | p50 | p95 |
|---|---|---|---|
| Reference, upper right oak | `35240E` | `5E3C17` | `CD9449` |
| Reference, lower left oak | `3A2811` | `553B1D` | `9A6C36` |
| BK001, warm | `4C2F18` | `58381C` | `784B25` |
| OB001, warm | `4A3119` | `56371B` | `613E1F` |
| OP002, warm | `4F341A` | `603F20` | `79532F` |

OB001 sits under OP002 at every leaf percentile from p50 up, which is the order Codex asked for. It also sits
under both of the painting's background oaks: in the painting the lower left oak has 21.5 % of its leaf
pixels over luminance 150 and the upper right oak 25.0 %, OB001 13.3 %. The level is one number in the
builder (`LOOK_MID`, 0.56); earlier trials measured 2.4 % at 0.40 and 11.0 % at 0.54. The palette's three upper
stops are darker and
less yellow than OP002's (`83A127`, `A6BC34`, `BFD044` against `8FB02A`, `BCD03A`, `D6E450`). The bark's
median is within a few steps of the painting's two trunks; its light end is flatter than theirs (p95
`613E1F` against `9A6C36` and `CD9449`), which is the quiet bark that was asked for.

One calibration point exists for the warm stand-in light: Codex measured OP002 in Godot at median leaf
`597621`, p90 `CACC3E`, 26.5 % over luma 150 and bark median `69401B`. The same tree in this packet's warm frame
gives `5A7225`, `C6C73A`, 25.5 % and `603F20`.

## Any yaw

A leaf's authored light is the palette column of its texture coordinates. It follows the leaf's height on its
cluster and on its puff, a small share for how far it faces up, the crown's rise towards the top, its cluster's
own offset, a random offset of at most 0.05, and a darkening by how far other puffs shut it in. The last is measured
at seven points round the leaf, four near the surface and three further up and out. None of these terms has a side.
Rule any_yaw measures it on the
GLB: over eight sectors of 45 degrees the mean column differs from the whole crown's (0.4766) by at most
0.0229, and the two halves of four splits differ by at most 0.0133. The differences that remain come from the
clusters' unequal heights. OP002 in the same measure: 0.036 and 0.043. The shading normals, the sun and the shadows
in the engine still give every placed tree a lit side; only the painted part is the same all round.

## Colour encoding

Both images are written as sRGB values (`make_image` in the builder) and read back from the GLB by rule colours:
palette darkest `153019` (documented `153019`), lightest `D0DC45` (documented `D0DC45`; OP002's lightest is
`E8F252`), bark mean `8E6339` (documented base `8E6238`). Every palette texel equals the builder's record
(worst difference 0 of 255).

## Blender checks (not Godot)

- `verify_ob001.json` (PASS): `../../ENV-004/scripts/verify_prop.py` on the re-imported GLB. 33,271 triangles,
  the root and two parts with their materials and one UV layer each, two embedded images, metallic 0.
- `check_ob001.json` (PASS, 13 rules): `../scripts/check_ob001.py` on the re-imported GLB.
  - budget: 33,271 triangles, inside 25,000 to 40,000.
  - size: top 3.811 m, 2.99 by 3.075 m in plan.
  - trunk: one piece on the axis at 19 heights from 0.30 to 1.20 m.
  - flare: one piece at 0.03 and at 0.10 m; mean reach 0.634, 0.593, 0.477, 0.375, 0.287 and 0.276 m at
    0.03, 0.10, 0.20, 0.35, 0.50 and 0.80 m; narrowest reach at the ground 1.44 times the trunk's mean reach at 0.80
    m.
  - fork: first at 1.6 m as the cut sees it; 5 pieces at 2.00 m.
  - clearance: wood reaches 0.302 m from the axis between 0.90 and 1.40 m (limit 0.31 m; BK001's trunk is
    0.52 by 0.60 m across at 1.30 m); lowest foliage 1.98 m.
  - any_yaw, normals, colours: as above.
  - bark_uv: no smeared triangle on the trunk from 0.30 to 1.20 m (250 triangles there); 341 wide triangles in
    all, 237 of them on twigs and boughs above 1.80 m and 86 below 0.30 m; v rises by 0.1791 per metre
    (expected 0.1786); u runs 3.002 tiles round a ring.
  - envelope: crest 342.2 px, lowest foliage 68.2 px, 2.991 m wide in the native projection.
  - wood_seen: 17.3 % of the tree's pixels are wood.
- `coverage/ob001_cover.json`: bare core 6.4 % from the level front, 3.7 % from 42 degrees down, 5.7 % in the
  alternate view; see-through 1.5 %, 0.8 %, 1.5 %.
- Reproducible: two builds from the script give the same GLB byte for byte, sha256
  `d4cfe4ca013a739cbb035124fe49942dd13d7bb3faa4225bc8ad589ee5410d8c`,
  2,579,352 bytes.
- 27 frames at 96 samples (`../scripts/render_oak_ob001.py`); eight are stored in `renders/`, the others are
  inside the three sheets.

The limits of flare, any_yaw, normals, bark_uv, envelope and wood_seen were set after a build was measured. They
guard a later build against losing what this one shows. The budget and the narrower crown are Codex's.

## Found and changed while building

1. Height. The first build had its fork at 1.72 m and its top at 4.13 m. In the overlap scene it stood over OP002
   (3.43 m). The fork came down to 1.50 m and the top to 3.81 m.
2. Stacked plates. The lower ring and the upper tier first read as two flat plates with a band between them.
   Each cluster's ring of puffs is now tilted, lower on its outer side: by 0.55 m per metre in the lower ring,
   0.45 in the two step clusters and 0.32 in the upper tier. Two clusters step up between the rings.
3. Roots. Five roots as separate tubes read as toes. A flare made by moving the wood outwards pushed each root's
   body against its tip and left blunt ends, and roots that arched over the ground stood apart from the trunk.
   Now the skirt is part of the trunk's skeleton (0.49 m skeleton radius at the ground), seven thinner roots lie
   on the ground along their whole length, and the flare adds 0.12 m.
4. Light. The first build measured 2.4 % of leaf pixels over luminance 150 in the warm frame and read as one dark
   mass. The middle of the light went from 0.40 to 0.56 and the darkening of shut-in leaves from 0.42 to 0.34.
5. Bark on the roots. Root faces first took the buried end of the bark image, which left jagged patches where a
   face changed from trunk to root. A root now takes its height above the ground as its place along the wood.
6. Trunk width. The first measured build reached 0.320 m from the axis between 0.90 and 1.40 m, over the 0.31 m
   rule. The trunk's radii were reduced; it now reaches 0.302 m.
7. Bare core. From the level front view 6.4 % of the visible foliage is bare core; the earlier trees were held to
   6 %. Four builds that differ only in the leaf area laid per unit of puff (1.0, 1.08, 1.25 and 1.45) measure
   6.4, 7.0, 6.4 and 6.4 % from the level front and 3.7, 4.6, 3.7 and 3.8 % from 42 degrees down. Leaves laid
   further under the puffs (to 160 degrees from the top) give 7.3 and 4.2 %. More leaves do not lower the share,
   because what shows is the cores of the inner masses through the gaps between clusters. The delivered build is
   the one at 1.0: it has the fewest triangles of the four, and against the build at 1.08 the wider margin on
   rule any_yaw (0.023 against 0.032; the limit is 0.035). The manifest holds OB001 to 6 % in the view from 42
   degrees down and to 8 % in the two level views.

## Tests of the checks

Both checks were also run on damaged copies, to see each rule fail on the fault it is named for. The scripts
that make the damaged copies are scratch files and are not in the packet.

**`check_ob001.py`.** Run on a re-exported untouched copy of the delivered GLB and on 20 damaged copies. The
untouched copy passed all thirteen rules, with and without the build info, and gave the delivered numbers (one count
of sample points differs by 14 in 122,089).
Every damaged copy ended with exit code 1:

| Damage to the copy | Rules that failed |
|---|---|
| All wood moved 0.12 m sideways | trunk, clearance |
| The foot drawn in to a plain column of 0.30 m | flare |
| The skirt removed near the ground, so that the root ends stand apart there (7 pieces at 0.03 m) | flare |
| All wood above 1.20 m lowered by 0.45 m (first fork at 1.00 m) | trunk, fork, clearance, bark_uv |
| Trunk 18 % wider from 0.6 to 1.4 m (0.356 m from the axis) | flare, clearance |
| Foliage lowered by 0.45 m | size, clearance, envelope |
| Foliage 15 % wider (3.44 m) | size, envelope |
| A sun side painted in: the +x half 0.05 of the palette lighter, the other half darker (the halves differ by 0.104) | any_yaw |
| Foliage normals reset to flat faces | normals |
| Bark UVs replaced by random values | bark_uv |
| Whole trunk mapped to one column of the bark image | bark_uv |
| Palette re-encoded the way the earlier packets' slip did it (darkest `020802`, lightest `A1B70F`) | colours, with and without the build info |
| Bark image re-encoded the same way (mean `46200A`) | colours, with and without the build info |
| Foliage subdivided once (111,433 triangles) | budget |
| 45 % of the foliage's faces removed (21,579 triangles) | budget |
| Bark material renamed | parts |
| Foliage part renamed | parts |
| Root node turned by 0.5 radians | parts |
| All wood drawn in to a fifth of its distance from the axis (2.5 % of the tree's pixels are wood) | flare, bark_uv, wood_seen |
| Whole tree scaled to 0.85 | size, flare, fork, clearance, bark_uv, envelope |

The damages are coarse. They show that each rule can fail and that it fails on the fault it is named for. They do
not show that a rule catches a small fault. The wider trunk also fails rule flare, because that rule compares the
foot with the trunk at 0.80 m.

**`ob001_manifest.py`.** Run on an untouched copy of this folder and on 22 damaged copies. The untouched copy gave
exit code 0 and wrote both manifests. Each damaged copy gave exit code 1, named its fault and wrote neither
manifest:

- a frame missing
- a file in `renders/` that the manifest does not name
- two frames holding the same bytes
- a frame at half size
- the notes missing
- `check_ob001.json` set to FAIL
- `verify_ob001.json` naming another sha256
- one byte appended to the GLB
- `check_ob001.json` made without the build info
- the coverage report naming another GLB
- the coverage report with a bare-core share of 8.5 % from the level front (limit 8 %)
- the coverage report with a bare-core share of 6.5 % from 42 degrees down (limit 6 %)
- the coverage report with five fewer leaf islands
- the build info with ten more foliage triangles
- the build info and the silhouette's build info with a side term of 0.1 in the light
- the silhouette's build info with another seed
- the silhouette's build info with another light parameter
- the overlap report naming another OB001 file
- the frame layout naming another OB001 file
- the frame layout naming another silhouette study
- the overlap report naming another OP002 file than the frames
- an ID render of the overlap measure missing

## Trade-offs

- Triangles against leaves. At 21.5 % of BK001's triangles a leaf has 3 or 6 triangles and no leaf lies on a puff's
  underside past 143 degrees from the top. From a camera below the crown the undersides show the cores.
- Size against the row. A crown 2.99 m wide leaves OP002's outline mostly free. In the row frames, five trees
  3 m apart, the crowns meet and ground shows between the trunks under them. Where two slots stand further apart
  than that, ground will show between crowns that BK001's 4.06 m crowns now close.
- Light level against the painting. OB001 is kept darker than the painting's background oaks so that OP002 leads.
- Trunk. The painting's background oaks have trunks about a quarter of their crown's width or more, as read from
  the crops and not measured. OB001's trunk is
  18 % of its crown's width, kept near BK001's trunk because the slots' colliders are not changed.

## Known issues and mismatches in the intended visual fit

- Not tested in Godot. Every frame is a Blender render under stand-in lights.
- With OB001 as neighbours 13.7 % of OP002's foliage and 21.2 % of its upper outline are still covered in
  the native camera.
- OB001 and OP002 are close in leaf size and hue. What separates them is brightness, measured only under the
  stand-in light.
- Against the painting's background oaks OB001 has more and smaller clusters (thirteen; the painted trees show
  fewer and larger rounded clumps), weaker contrast between a clump's lit top and the gap beside it, and
  no bough showing inside the crown from the native camera: the front cluster covers both forks.
- From the native camera the crown reads as two tiers with a dark gap between them at some yaws (the further
  neighbour in the overlap frames). In the low view the crown reads as stacked tiers that narrow to the top.
- At 300 px per metre single leaves read as flat chips (`ob001_sheet_detail.png` row 1). At the native scale they
  read as groups.
- The foot is built from shells that pass through each other: the trunk and the roots overlap under the surface,
  and their hidden faces stay in the mesh (86 of the wide bark triangles lie there). Small notches show where a root
  meets the skirt's rim, one front root ends as a blunt round stub, and the UV checker shows jagged patches on the
  root faces near the ground (`ob001_sheet_detail.png` rows 2 and 3).
- The leader leaves the second fork with a visible bulge (low view, `ob001_sheet_detail.png` row 3).
- The roots reach 0.73 m from the axis at the ground, as far as BK001's (0.72 m). A figure at contact
  stands over root ends, as it does now.
- The bark's v coordinate steps where a face changes from one skeleton segment to the next, as on OP002; the UV
  checker shows it at the forks.
- The slots' colliders and spacing are not known to this session. Clearance is ruled against BK001's trunk width
  only.
- Bare core from level views, item 7 above.

## Provenance and licence

Built by the Claude production session with Blender 3.5.1 and `../scripts/build_oak_ob001.py`. Geometry, bark
image and palette are computed by that script, which reuses the method of `build_oak_op002.py` from this
repository. No third-party mesh, texture, scan, generator output or purchased asset is in the file. The approved
reference was looked at and measured, read with `git cat-file` from Codex's branch at run time; no pixel of it is
in the asset, and crops of it appear only inside the sheets. Original work made for this project; it carries the
repository's terms and no third-party licence. No paid service, upload or credit was used.

## Rebuild

From the repository root, with `B` the Blender 3.5.1 binary, `E=art_source/handoff/claude_production/ENV-003`,
`X=art_source/handoff/claude_production/ENV-004/scripts`, `P=$E/oak_ob001` and `D` an empty directory. No
variable whose name starts with `OB001_` may be set, and `CHECK_STEM` must be unset.

1. `$B -t 1 -b --factory-startup --python-exit-code 1 -P $E/scripts/build_oak_ob001.py -- $D 1`
2. `$B -t 1 -b $D/oak_ob001.blend --python-exit-code 1 -P $X/export_glb.py -- $D/oak_ob001.glb` gives sha256
   `d4cfe4ca013a739c...`.
3. The same two steps with a third builder argument `silhouette` give the silhouette study.
4. `$B -b --factory-startup --python-exit-code 1 -P $X/verify_prop.py -- $P/oak_ob001.glb $P/manifest_ob001.json $P/verify_ob001.json`
5. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/check_ob001.py -- $P/oak_ob001.glb $P/check_ob001.json $P/oak_ob001_build_info.json`
6. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/birch_cover_pass.py -- $P/oak_ob001.glb ob001 $P/coverage <bounds>`
   with the six bounds of the build info, comma separated.
7. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/ob001_overlap.py -- $P/oak_ob001.glb $E/oak_op002/oak_op002.glb $E/oak_bark_bk001/oak_bark_bk001.glb $P/overlap`
8. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/render_oak_ob001.py -- $P/oak_ob001.glb $P/silhouette/oak_ob001_silhouette.glb $E/oak_op002/oak_op002.glb $E/oak_bark_bk001/oak_bark_bk001.glb <frames> 96`
9. `python3 $E/scripts/ob001_colour_compare.py $P <frames>`, copy the eight stored frames and the layout into
   `$P/renders/`, then `python3 $E/scripts/ob001_sheet.py $P <frames>` and `python3 $E/scripts/ob001_manifest.py $P`.

## Proposed next action

Codex's native review. Suggested order: OB001 in the two slots beside OP002 first, at the slot transforms as they
are, to judge size and brightness against the hero oak under E054; then the back row. If the crown should be
lighter or darker, that is one number in the builder. If it should be larger, slot scale does it without a new
mesh. Fable starts nothing else until that review.
