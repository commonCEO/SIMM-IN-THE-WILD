# ENV-003 OP002 hero oak (REVIEW), Claude production session, 12 Dec 2026

Dispatched by Codex at `e72c8a4` (committed 14:44 UTC on 12 December, taken at 15:06 UTC): a new version of the
interactive oak left of the tent, after Codex's native review of OP001. Everything is inside this folder, plus six
new scripts under `../scripts/`. No runtime file, layout, collider or gameplay file is touched. OP001, O008, BK001
and every other asset are unchanged; OP001 stays available in `../oak_op001/`. Not tested in Godot, not accepted,
not parity: the user judges parity. Work stops here until Codex's native review. No OP003 and no other asset is
started.

## What Codex asked and what OP002 does

| Asked at `e72c8a4` | OP002 | Where to see it |
|---|---|---|
| Build round clearance first: wood inside about 0.29 m from 0.9 to 1.40 m, limbs sweeping out above Simm; check a 1.40 m figure with a 0.27 m head at 0.579 m all round | One trunk up to a fork at 1.44 m. Wood reaches 0.277 m from the axis between 0.9 and 1.40 m. The figure keeps 5.5 cm or more between its head and the wood at every azimuth | `check_op002.json` rule clearance; `op002_sheet_clearance.png` row 1 |
| Keep the pivot, root footprint and knee width close to OP001 | Same pivot. Roots 0.999 by 1.042 m across at 0.03 m (OP001 0.999 by 1.053 m). Knee 0.467 by 0.506 m (OP001 0.472 by 0.469 m) | rules trunk and roots |
| Round off the root ends into soil | Each root's last skeleton point is 0.066 m in radius and lies 0.13 m under the ground (OP001: 0.034 m in radius, 0.075 m under). A root tapers less and dives more steeply than OP001's, so it meets the ground as a rounded back; the mesh is cut 0.02 m under the ground | `op002_sheet_compare.png`, clay frame |
| Soften the joins where the limbs emerge | The fork is relaxed over 0.8 m of height with the relaxing fading in and out, and the relaxed wood is moved outwards again by 3 cm so the three limbs keep their thickness at the join | `op002_sheet_clearance.png` row 2 |
| Native projection: crest 320 to 345 px, underside 95 to 115 px above the pivot, 2.9 to 3.1 m wide | Crest 337.8 px, lowest foliage 108.2 px, 2.91 m wide (OP001: 247 px, 57 px, 2.56 m) | rule envelope |
| A little negative space to the tent | 0.13 m of screen distance to a 2.4 m wide stand-in at +2.5 m X, -1.8 m Godot Z | rule tent_gap; native frames |
| A broad broken dome with the high point off centre, overlapping irregular groups, a visible arch of wood on the right, an exposed fork | Ten clusters of radius 0.38 to 0.56 m in two tiers; the crest lies 0.27 m right of the pivot. The front of the lower tier is open in the middle and the right clusters sit higher than the left ones | rule wood_seen; native frames |
| Keep the leaves small; softer rounded surfaces and curved normals instead of stretched leaves | Leaves 0.120 to 0.155 m as in OP001, none stretched. Each leaf's normal leans 0.66 towards its form's normal, and that form is the puff with 0.30 of its whole cluster mixed in (OP001: 0.62 towards the puff alone) | clay frames |
| No even row of pointed puffs, no oversized bright plates; varied light across one broad crown. In Codex's trial a gentle cool shadow tint on the lower leaves let the yellow-green crests stand out | A leaf's authored light follows its height on its cluster and on its puff, the crown's own rise towards the top and the left, and a darkening where it is tucked between puffs. The three darkest palette stops are cooler than OP001's: `1A3A1F`, `254F27`, `386924` against `1E3A16`, `2A4F1C`, `3B691D` | "Colours against the reference" below |
| Compare to the approved left middle oak at gameplay size | Row 1 of the views sheet shows the reference reduced to 112.5 px per metre beside the native frames; row 2 shows its oak at OP002's crest height | `op002_sheet_views.png` |
| E054 daylight; also the composition view at 35.7 degrees with 12 degrees yaw | Warm frames use the E054 values as stand-in lights. Composition frames are in the views sheet. The yaw's sign is ASSUMED (towards +X) | `op002_sheet_views.png` |
| OP001 against OP002, neutral and warm, low and gameplay angles, clearance evidence, source, embedded PBR GLB, hashes, manifest, notes, provenance; keep the OP001 colour encoding checks | All in this folder. The encoding check is rule colours of `check_op002.py` | table below |

## What it is

An oak 3.43 m tall with a crown 2.91 m wide and 2.58 m deep on one trunk about 0.47 m across. The
trunk forks at 1.44 m into a left limb, a right limb and a leader; ten boughs and 17 twigs carry ten leaf
clusters and two dark inner masses. 62,886 triangles (55,279 foliage, 7,607 wood). OP001 is 2.52 m tall
with 44,401 triangles; BK001 (O008 with painted bark) is 4.46 m tall with 154,860.

| File | What |
|---|---|
| `oak_op002.glb` | the asset, glTF binary, 3,621,448 bytes, both images embedded. sha256 `b89855c9006b39fddfc33e8aa26735be8a30bad27a694034f0a6ea9c5bae7959` |
| `oak_op002.blend` | editable source as the builder saved it |
| `oak_op002_build_info.json` | the builder's counts and parameters, mass by mass, and the colours it wrote |
| `manifest_op002.json` | input of `verify_prop.py`: root, parts, materials, triangle limit |
| `verify_op002.json` | `verify_prop.py` report on the re-imported GLB, PASS |
| `check_op002.json` | `check_op002.py` report on the re-imported GLB, PASS on twelve rules |
| `coverage/` | `birch_cover_pass.py` report and three ID maps: how much of the visible foliage is leaf, bare core or hole |
| `colour_compare_op002.json` | leaf and bark colours by percentile: the reference's oak, OP001 and OP002 in the native projection |
| `oak_op002_material_manifest.json` | materials, images, counts, bounds, measurements, provenance and licence |
| `op002_manifest.json` | every part of the packet with its role, size and sha256, and the ten scripts with their hashes |
| `op002_sheet_views.png` | comparison sheet: the reference beside OP002 in the native projection, the composition view and the low view, clay and colour, neutral and approximate warm light, with the silhouette study |
| `op002_sheet_compare.png` | OP001 beside OP002 under one camera: native projection in colour, warm and clay, and the low view |
| `op002_sheet_clearance.png` | the check figure at contact on four sides, the bare trunk and fork with the bark and with a UV checker, the bark image, the reference's trunk |
| `silhouette/` | the silhouette study as a GLB (the crown's lobes at full radius on the finished wood) and every lobe in numbers |
| `renders/` | seven frames (native and low view in clay and colour, native in approximate warm light, the two clearance frames) and `op002_frame_layout.json` |

The render script makes 18 frames. The other eleven are inside the three sheets and are not stored a second time.

## Units, pivot and axes

- Metres at scale 1. Built at final size, no fit factor.
- glTF +Y up, front towards Godot +Z. In Blender: Z up, front towards -Y.
- Root `ENV003_Oak_OP002` (identity) with `ENV003_Oak_OP002_Trunk` (material `oak_op002_bark`) and
  `ENV003_Oak_OP002_Foliage` (material `oak_op002_foliage`).
- Pivot on the ground under the trunk's foot, as OP001's. The trunk's axis sways: at every cut from 0.25 to
  1.30 m the trunk's middle lies within 0.029 m of the pivot's axis.
- Bounds in Godot axes, from the re-imported GLB: X -1.735 to +1.177, Y -0.020 to +3.429, Z -1.444 to +1.135 m.
  The crown reaches 1.73 m to the left of the pivot and 1.18 m to the right: it leans away from the tent.
- No camera, light, collider, rig, action or script. No rig exists, so there is no rig-preservation evidence.
- The crown's shade is authored for this orientation (see "Trade-offs"). Place it unrotated.

## The native envelope

Codex gave the projection and the envelope at `e72c8a4`: orthographic, 39.8 degrees down, looking along Godot -Z,
112.5 px per metre, heights on screen above the pivot. `check_op002.py` renders an ID image in that projection at
twice the scale and measures it.

| Measure | Codex's aim | Codex's strongest trial | OP001 | OP002 |
|---|---|---|---|---|
| Foliage crest above the pivot | 320 to 345 px | 334 px | 247 px | 337.8 px |
| Lowest foliage above the pivot | 95 to 115 px | 94 px | 57 px | 108.2 px |
| Foliage width | 2.9 to 3.1 m | 2.88 m | 2.56 m | 2.91 m |
| Top of the tree | | 3.47 m | 2.52 m | 3.43 m |

OP001's and the trial's numbers are Codex's, from the dispatch. My formula for the projection reproduces Codex's
57 and 247 px on OP001's GLB, which is how I checked that I read the projection the same way.

One proportion follows from this envelope. The check figure (1.40 m tall) spans 146 px on screen in this
projection, so a crest at 338 px is 2.3 times the figure's height on screen. The reference's oak is 1.83 times
its player (492 against 269 px). OP002 is therefore a larger tree against the player than the painted one. That
follows Codex's native judgement of OP001, which was built to the painted proportion: "squat and flat beside" the
tent.

## Clearance

The check figure is Codex's: 1.40 m tall, head 0.27 m in radius, body 0.25 m in radius, its axis 0.579 m from the
pivot, where the player's centre is at contact with the tree's collider. The figure can stand at any azimuth, so
the gap from a point of the wood to the nearest figure depends only on that point's radius and height.
`check_op002.py` samples the wood's surface every 15 mm or closer (75,330 points) and rules on it.

| Measure | Limit | OP002 |
|---|---|---|
| Furthest wood from the axis, 0.90 to 1.40 m high | 0.290 m (Codex's aim) | 0.277 m |
| Furthest wood from the axis, 0.30 to 1.40 m high | 0.309 m (0.579 less the head's 0.27) | 0.302 m, at the bottom of that band, where a root ridge runs up the front right of the trunk |
| Least gap between the head and the wood | 0.02 m | 0.055 m, at 1.18 m height |
| Least gap between the body and the wood above 0.30 m | 0.02 m | 0.027 m |
| Lowest wood further than 0.309 m from the axis (above the roots) | over 1.40 m | 1.55 m |
| Lowest foliage | over 1.60 m | 1.88 m |

For OP001 Codex measured that Simm's mesh and the wood cross between about 1.07 and 1.39 m high at contact on
either side. Below 0.30 m the roots run under the figure's feet, up to 0.22 m high, as OP001's do; the root
footprint was to stay.

## What is in the tree

- **Trunk.** 0.47 m across at the knee, 0.45 m at 0.95 m, 0.50 m at 1.30 m: widest at the foot, a waist
  near 1 m and a flare into the fork. The axis sways 3 cm to the right at 0.6 m and 2 cm to the left at
  1.25 m. That is all the sway the clearance leaves at this trunk width.
- **Roots.** Six buttress roots that run up the trunk as soft ridges. Footprint as OP001's.
- **Fork and limbs.** The skeleton forks at 1.44 m; a level cut through the wood is one piece up to
  1.78 m and three pieces at 1.90 m. The left and right limbs leave at about 40 degrees from the vertical and
  bend outwards; the leader rises towards the back. Ten boughs split out of the limbs, part of the same skinned
  mesh. 17 finer twigs are five-sided tubes. All wood ends inside a leaf mass; the builder stops if one does not.
- **Crown.** Ten clusters: a lower ring of six and an upper tier of four, unequal (0.38 to 0.56 m in radius) and
  overlapping, on one dome about 2.9 m wide, 2.6 m deep and 1.5 m tall. Two inner masses hang inside the dome so a
  gap between clusters shows dark leaves and not the ground behind the tree. 81 lobes in all, each with a closed
  core under its leaves.
- **Leaves.** 4,084, each 12 triangles, 0.120 to 0.155 m long and 0.66 to 0.80 as wide, seven-point outline
  with a blunt tip. About a third tilt outwards, which feathers the outline.
- **Paint.** One 16 by 8 px palette, seven stops from `1A3A1F` to `D6E450`. A leaf is darker at its base and
  lighter at its tip (gain 0.82 to 1.06).
- **Bark.** OP001's warm grain: base `9A6B3C`, ridges `B58552`, grooves `6E4A2A`, an earthier foot. The image runs
  three times round a ring and once along the wood, 4.2 m (the longest path of wood is 3.35 m), so it does
  not repeat. The grain calms at the two forks.
- **Materials.** Two, both metallic 0: bark roughness 0.86, foliage roughness 0.72. Base colour textures only,
  embedded. No normal map, no occlusion map, no emission.

## Colours against the reference

`op002_colour_compare.py` takes the leaf pixels of each crown and the bark pixels of each trunk, sorts them by
luminance and gives the mean colour round each percentile. OP001 and OP002 are measured in the same frames
(`pair_color_native`, `pair_warm_native`), under one camera and one light.

Leaves, approximate warm light:

| | p25 | p50 | p75 | p90 | p97 | share of leaf pixels over luminance 150 |
|---|---|---|---|---|---|---|
| Reference oak | `344B1C` | `5A7126` | `A8AF2D` | `ECE650` | `FAF78A` | 29.5 % |
| OP001 | `354915` | `748729` | `B5BC34` | `D7D63F` | `F4EC4C` | 39.2 % |
| OP002 | `304518` | `5B7326` | `94A330` | `C6C73B` | `E2DE45` | 25.7 % |

Leaves, neutral light, at p50, p75 and p90: OP001 `779434`, `B4C944`, `D2E451` with a bright share of
43.9 %; OP002 `5A7B31`, `92AF3E`, `C2D54C` with 29.8 %.

Bark, approximate warm light, at p5, p50 and p95: reference `39250D`, `5A3B19`, `7B572E`; OP001
`4F3419`, `644120`, `AB723E`; OP002 `52361B`, `624020`, `A36D3C`.

What the numbers say. OP001's crown was lighter than the painting through the middle: its median leaf was
`748729` against `5A7126` and 39.2 % of its leaf pixels were bright against 29.5 %. OP002's lower quarter and
median are now close to the painting's (`304518` against `344B1C` at p25, `5B7326` against `5A7126` at p50).
Its upper quarter is darker and less yellow than the painting's
(`C6C73B` against `ECE650` at p90). The reference's window also holds lit lawn that passes the leaf rule,
and the painting has bloom on its crests, so I did not chase that last quarter with a lighter palette; the top stop
is unchanged from OP001. The limits of the method are in the script's header. These are Blender frames under
stand-in lights, not Godot frames.

## Colour encoding

OP002 writes sRGB values into its images, as OP001 does. Rule colours of `check_op002.py` keeps OP001's encoding
check: both images are tagged sRGB; the palette's darkest and lightest texels in the GLB are `153019` and
`E8F252`, equal to the documented end stops with the documented leaf gain; every one of the 128 palette texels
equals the builder's record; the bark image's mean is `996B3C` against the documented base `9A6B3C`. The slip in the
earlier palette-built packets is described in `../oak_op001/OP001_NOTES.md` and `../encoding_study_ec001/`.

## Blender checks (not Godot)

- **Reproducible.** Two builds in two folders gave byte-identical GLBs (sha256 above).
- **`verify_prop.py`: PASS** on the re-imported GLB. One identity root, two mesh parts with the named materials,
  no camera, light, animation or skin, no external image, metallic 0, UVs, normals and tangents present, pivot on
  the ground. 62,886 triangles against a limit of 70,000.
- **`check_op002.py`: PASS on twelve rules.**
  - parts, size (top 3.429 m, plan 2.912 by 2.579 m) and budget (62,886 of 70,000).
  - trunk: one closed piece at each of 22 cuts from 0.25 to 1.30 m, its middle within 0.029 m of the pivot's
    axis (limit 0.06 m); 0.467 by 0.506 m at knee height (limits 0.46 to 0.58 m, OP001's rule).
  - roots: the cut at 0.03 m is 0.999 by 1.042 m across, 2.06 to 2.14 times the width at knee height.
  - fork: the cut through the wood is one piece up to 1.78 m (limit: 1.40 m or more) and three pieces at 1.90 m.
  - clearance: the table above.
  - bark_uv: no triangle on the trunk between 0.30 and 1.30 m spans more than 0.80 of a bark tile round the wood
    (300 triangles there); below 1.80 m such triangles cover 0.6 % of the wood's area (limit 2.5 %); over the
    whole tree 2.1 % of the triangles and 1.6 % of the area (limits 5 % and 4 %). No triangle is stretched over 1.6
    along the wood. Up the trunk v rises by 0.2428 per metre against 0.2381 expected; u runs 3.0 round a ring.
  - colours: see "Colour encoding".
  - envelope: the table above.
  - tent_gap: 0.134 m of screen distance between foliage and the tent stand-in in the native projection
    (limit 0.10 m), no overlapping pixel. In plan the tree is 0.26 m from the stand-in.
  - wood_seen: in the native projection wood is 22.3 % of the tree's pixels; 1152 px of wood show round the
    axis above the lowest leaf over the trunk (the fork; limit 150), and 692 px of wood show right of the axis
    more than 150 px above the pivot (the right limb's arch; limit 100).
- **`birch_cover_pass.py`** (the script that measured the birches and OP001): bare core is 4.7, 3.6 and 3.9 % of
  the visible foliage in its three views (OP001: 5.2, 3.8 and 5.2 %; limit used in the manifest 6 %). See-through
  1.3, 0.9 and 1.0 %.
- **Limits set after measuring.** The limits of bark_uv, colours (bark mean), tent_gap and wood_seen were set
  after a build was measured. They guard a later build against losing what this one shows. The limits of clearance
  and envelope are Codex's and were given before the tree was built. Trunk and roots are OP001's rules, with one
  change: the trunk's middle may lie 0.06 m from the pivot's axis (OP001: 0.04 m), because Codex found OP001's trunk
  very straight. OP002 uses 0.029 m of it.

## Found and changed while building

- **The crown met the tent.** In the first clay block-out the crown overlapped the tent stand-in in the native
  projection. The crown was moved about 0.15 m to the left. With the finished leaves the check still measured only
  0.05 m of screen distance, so the two right clusters were pulled in by 0.08 m and the left one moved out by
  0.06 m. It now measures 0.13 m.
- **Light passes.** The second build had a bright cap on every puff: the crown read light and even, the fault Codex
  named in OP001. The light was rebuilt to follow the cluster and the crown before the puff, with a darkening where
  a leaf is tucked in. One pass overcorrected (14 % of leaf pixels bright against the reference's 29.5 %, measured
  in a scratch frame at twice the scale); two further passes brought it to 25.7 %
  in the delivered frames.
- **The right limb was hidden.** Two builds hid it behind the right clusters. Those clusters were raised until the
  limb showed as an arch.
- **The trunk bulged.** The first run of the check failed on the trunk: 0.457 m at the knee (limit 0.46 m), 0.53 m
  at 0.8 m and 0.43 m just under the fork, the opposite of the reference's flared foot and flared fork. Cause: the
  relaxing of the foot and of the fork ended abruptly and drew the wood in. Both now fade out with height, and the
  trunk is scaled about its axis height by height to the profile given above.
- **The leader was pinched.** In the first full set of frames the middle limb came out of the fork thinner than it
  continued. The relaxed wood at the fork is now moved outwards again by 3 cm, and the profile under the fork was
  set again so the clearance numbers held.
- **Jagged bark seams at the fork.** Faces took the mapping of the nearest limb one by one. A face now takes the
  mapping most of its neighbours have, and the grain is calmer at the forks.
- **A manifest rule changed after it failed.** The manifest tied the coverage report to the build by counting
  islands: leaves plus lobe cores. OP002's coverage report counted 4,085 small and 82 large islands against 4,084
  leaves and 81 lobes, because neighbouring lobes cut cores into pieces: 82 pieces of 30 triangles or more and
  1 smaller one. The builder now counts core pieces by size and the rule compares both classes
  exactly. The GLB did not change (byte-identical before and after).

## Tests of the checks

Both checks were also run on damaged copies, to see each rule fail on the fault it is named for. The scripts
that make the damaged copies are scratch files and are not in the packet.

**`check_op002.py`.** Run on a re-exported untouched copy of the delivered GLB and on 19 damaged copies. The
untouched copy passed all twelve rules with the delivered numbers. Every damaged copy ended with exit code 1:

| Damage to the copy | Rules that failed |
|---|---|
| Trunk 30 % thinner from 0.15 to 0.95 m | trunk |
| All wood moved 0.12 m sideways | trunk, clearance |
| All wood above 1.30 m lowered by 0.45 m, so the limbs cross the figure's head | trunk, fork, clearance, bark_uv |
| Trunk 18 % wider from 0.6 to 1.4 m | clearance |
| Trunk 9 % wider from 1.0 to 1.4 m: 0.302 m from the axis, over Codex's aim of 0.29 m and inside the hard limit of 0.309 m | clearance |
| Foliage lowered by 0.45 m | clearance, envelope, wood_seen |
| Foliage moved 0.20 m towards the tent (0.004 m of screen distance left) | tent_gap |
| Foliage 12 % wider | size, envelope, tent_gap |
| Right limb and its boughs removed | fork, wood_seen |
| All wood above 1.55 m removed | fork, wood_seen |
| Bark UVs replaced by random values | bark_uv |
| Whole trunk mapped to one column of the bark image | bark_uv |
| Palette re-encoded the way the earlier packets' slip did it (darkest `020802`, lightest `CEE216`) | colours, with and without the build info |
| Bark image re-encoded the same way (mean `51250C`) | colours, with and without the build info |
| Foliage subdivided once (228,723 triangles) | budget |
| Bark material renamed | parts |
| Foliage part renamed | parts |
| Whole tree scaled to 0.85 | size, trunk, roots, clearance, bark_uv, envelope, wood_seen |
| Roots removed | trunk, roots |

The damages are coarse. They show that each rule can fail and that it fails on the fault it is named for. They do
not show that a rule catches a small fault. Only the 9 % case is placed between an aim and a limit.

**`op002_manifest.py`.** Run on an untouched copy of this folder and on 14 damaged copies. The untouched copy gave
exit code 0 and wrote both manifests (26 parts, 10 scripts). Each damaged copy gave exit code 1, named its fault
and wrote neither manifest:

- a frame missing
- a file in `renders/` that the manifest does not name
- two frames holding the same bytes
- a frame at half size
- the notes missing
- `check_op002.json` set to FAIL
- `verify_op002.json` naming another sha256
- one byte appended to the GLB
- the coverage report naming another GLB
- the coverage report with a bare-core share of 7 % in one view
- the coverage report with five fewer leaf islands
- the build info with ten more foliage triangles
- the silhouette's build info with another seed
- the silhouette's build info with another light parameter

## Trade-offs

- **A tall stem.** Clearance for a 1.40 m figure all round means no wood wider than the trunk and no leaf below
  1.60 m near it. OP001, built to the painted proportion, had its lowest foliage 57 px above the pivot in the
  native projection; OP002's is at 108 px. In the native projection the front clusters hang over the trunk on
  screen and the tree reads compact; in the low view (10 degrees) it reads as a crown on a tall bare stem. The low
  view shows this most clearly.
- **Trunk against crown.** Codex asked to keep the knee width, and the collider and the clearance are set for it.
  The crown grew from 2.56 to 2.91 m and the tree from 2.52 to 3.43 m, so the trunk is thinner in proportion
  than OP001's and than the reference's: the reference's trunk is 0.50 m under a 2.32 m crest, OP002's is
  0.47 m on screen under a crest that would be about 3.0 m on the same measure.
- **Little sway.** The trunk's axis moves 5 cm in all. More sway needs either a thinner trunk or a wider limit.
- **Baked shade.** The crown's rise towards the left and the cluster offsets assume the tree stands as delivered.
  Rotated by 180 degrees the lighter side would face away from the sun.
- **One instance.** 62,886 triangles is sized for the single hero slot: 42 % more than OP001's 44,401 and
  41 % of BK001's 154,860.
- **Leaf light.** Top stop `D6E450` is OP001's. Under a stronger or warmer sun than my stand-in it will read
  yellower. The palette is a 16 by 8 px image; the upper two columns are the ones to pull down if it does.

## Known issues and mismatches in the intended visual fit

- Leaves read as flat angular cards close up. The reference's leaves are rounder and softer.
- The reference's clusters are separated by deeper dark gaps with boughs showing in them. OP002 shows the fork and
  the right limb; the left limb stays behind the front left cluster in the native projection.
- The crown's lit crests cover less of it than in the painting (bright share 25.7 % against 29.5 %).
- The bark is lighter than the painting's at each percentile measured in the warm frame: `52361B` against
  `39250D` at p5, `624020` against `5A3B19` at p50, `A36D3C` against `7B572E` at p95. The painting's trunk has deeper
  darks. The grain's contrast is OP001's and was not raised; Codex asked to keep the warm grain.
- The roots are still six separate toes, now thicker where they enter the ground. The reference shows a
  continuous flared skirt with four or five short buttresses.
- The UV checker shows small triangles at the fork that take a neighbouring limb's mapping. The grain turns there.
- On the trunk the bark steps sideways where the mapping passes from one skeleton segment to the next, because
  each segment measures round its own axis and the axis sways. The checker frame shows the steps; in the bark
  frame beside it one of them shows as a faint level line.
- The composition view's yaw sign, the tent stand-in's depth and height, and the Blender strength of a Godot light
  are assumed. The tent gap is measured against a 2.4 m stand-in; the delivered tent T002 is 2.23 m wide.
- Nothing here was seen in Godot. The warm frames are an approximation and are labelled so.

## Provenance and licence

Built by the Claude production session with Blender 3.5.1 and the scripts named below. Geometry, bark image and
palette are computed by `build_oak_op002.py`. No third-party mesh, texture, scan, generator output or purchased
asset is in the file. No paid service and no upload was used. The approved reference was looked at and measured;
crops of it appear in two of the sheets for comparison, read from Codex's branch at run time, and no pixel of it is
in the asset. Original work made for this project; it carries the repository's terms and no third-party licence.

## Rebuild

From the repo root, with `P=art_source/handoff/claude_production/ENV-003` and `D=$P/oak_op002`:

1. `blender -t 1 -b --factory-startup --python-exit-code 1 -P $P/scripts/build_oak_op002.py -- $D 1`
2. `blender -t 1 -b $D/oak_op002.blend --python-exit-code 1 -P $P/../ENV-004/scripts/export_glb.py -- $D/oak_op002.glb`
3. `blender -b --factory-startup --python-exit-code 1 -P $P/../ENV-004/scripts/verify_prop.py -- $D/oak_op002.glb $D/manifest_op002.json $D/verify_op002.json`
4. `blender -b --factory-startup --python-exit-code 1 -P $P/scripts/check_op002.py -- $D/oak_op002.glb $D/check_op002.json $D/oak_op002_build_info.json`
5. `blender -b --factory-startup --python-exit-code 1 -P $P/scripts/birch_cover_pass.py -- $D/oak_op002.glb op002 $D/coverage -1.735,-1.136,-0.02,1.177,1.444,3.429`
6. Silhouette study: `blender -t 1 -b --factory-startup --python-exit-code 1 -P $P/scripts/build_oak_op002.py -- <tmp> 1 silhouette`, then
   `blender -t 1 -b <tmp>/oak_op002_silhouette.blend --python-exit-code 1 -P $P/../ENV-004/scripts/export_glb.py -- $D/silhouette/oak_op002_silhouette.glb`
   and copy `<tmp>/oak_op002_silhouette_build_info.json` into `$D/silhouette/`
7. `blender -b --factory-startup --python-exit-code 1 -P $P/scripts/render_oak_op002.py -- $D/oak_op002.glb $D/silhouette/oak_op002_silhouette.glb $P/oak_op001/oak_op001.glb <frames> 96`
8. Copy the seven frames named in `op002_manifest.py` and `op002_frame_layout.json` from `<frames>` into `$D/renders/`
9. `python3 $P/scripts/op002_sheet.py $D <frames>`
10. `python3 $P/scripts/op002_colour_compare.py $D <frames>`
11. `python3 $P/scripts/op002_manifest.py $D`

Run with no `OP002_` environment variable set: the builder and the render script read a few of them for trials,
and the delivered files were made with the defaults. Steps 9 and 10 read the approved reference with `git cat-file`. Step 1 rewrites the `.blend`, whose bytes differ
between saves; the GLB of step 2 is byte for byte the delivered one.

## Proposed next action

Codex's native review of this packet in the real slot, with the real tent, player and light. The points I would
look at first there: whether the tall stem reads right at the playable camera, whether the crown's light holds
under Filmic and the real sun, and whether the trunk's width against the larger crown is acceptable or the knee
width should be allowed to grow with a matching collider. I change nothing until that review.
