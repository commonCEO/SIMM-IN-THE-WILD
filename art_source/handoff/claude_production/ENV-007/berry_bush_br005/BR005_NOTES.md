# ENV-007 berry bush BR005 (REVIEW), Fable, 14 Dec 2026

Answers Codex `fda9629` (BR005 dispatched): one focused BR004 refinement with a fan of leaves behind the lowest right
berry, a rounder and lower outline of smaller overlapping oval leaves, shoulder width back, exposed core patches
recessed and bare stalk lines broken up, BR004's fruit, stalks, palette, roughness and paint kept, then stop for
native review. Not tested in Godot or on Windows, not accepted, not parity: Codex reviews natively and the user judges
parity.

## What changed from BR004

Everything not listed is BR004's method and output up to the core cover: the same 22 berries at the same centres and
radii, the 8 rachises and 22 pedicels, the three domes, the hidden core, the outer and inner layers, the palette, the
materials, berry roughness 0.35 and the paint recipe. No blanket occlusion change and no vertex colour shade: Codex's
local leaf shade in its preview is not duplicated in the source. The new passes run after BR004's core cover, in this
order, and every new leaf goes through BR004's piercing test and the play cameras' fruit sight test.

- **Crown.** The 6 outer sprays based above 45 cm held 17 large blades (19 to 25 cm) that stacked like cards at the
  crown centre, with one broad blade exposed at the top left. Their leaves are replaced, from the same bases and
  twigs, by 23 smaller ovals of 12 to 15.5 cm, spread 32 to 42 degrees apart and tilted 4 to 24 degrees off the dome
  at alternating angles, so neighbours are not parallel. No new crown leaf rises above 1.5 cm under the old crown's
  top (0.611 m).
- **Shoulders.** 6 new sprays (3 a side) of 2 to 4 leaves of 14 to 18 cm, 21 leaves in all, at 19 to 26 cm up on the
  widest part of the domes, fanned between out and up and turned half way towards the two play cameras, each on its
  own short twig.
- **Fan behind the lowest right berry** (berry 20, Godot 0.249, 0.066, 0.206). 30 candidate bases (1.8, 3.2 or 4.5 cm
  behind the berry, from 3 cm to one side to 3.5 cm to the other, level or 2.5 cm up) each got a fan of up to 5
  leaves of 10 to 13 cm. Each was scored by a ray cast at 600 px per metre from the front and the 31 degree side
  camera: the share of the berry's visible pixels within 3 px of a leaf pixel, keeping the smaller of the two and
  keeping at least 90 % of the berry visible. The best (1.8 cm behind, 1.5 cm off centre, 4 leaves) is kept on a
  twig. In the builder's ray cast the share went from 2.5 % front and 0 % side to 20.4 % and 11.9 %, and 13.2 % and
  11.1 % after the piercing repair moved some leaves.
- **Leaflets on bare stalks.** Small leaves of 8 to 11 cm laid along the longest runs of rachis seen from the play
  cameras, facing them. Up to 10 were allowed; 3 found room clear of the fruit and its lines of sight. Their bases
  are in the build info, and the check script counts a leaflet's contact with its own rachis as an attachment.
- **Core.** The BR004 core cover leaves now use a 132-triangle leaf (BR004 196) to free triangles. Then 14 small
  leaves of 9 to 12 cm are laid 1.6 cm off the core where it still shows from any of the four review views (66, 54
  and 35 exposed points over three passes), and the core is pushed in by up to 2.5 cm, fading out over 5 cm, round
  the 32 points that still showed, so what shows through a gap sits deeper.
- **Repair.** BR004's piercing repair, 8 rounds (BR004 5).

How the settings were chosen is under "Previews" below.

## Files

| File | What it is |
|---|---|
| `berry_bush_br005.glb` | The asset. sha256 `777c95fb904fee2f6a9794be2e0864463147ed27c1c4374b29aff348168bf4d9`, 7,499,964 bytes, albedo and normal (2048 px) embedded. |
| `berry_bush_br005.blend` | Editable source as the builder saved it. |
| `br005_manifest.json` | Packet manifest: the three named parts under the root (fails on a missing, duplicate or extra part, wrong materials or a transform), support and berry-crossing counts, the lowest right berry's backing, hashes of every packet file and script, reproducibility, pivot and axes, provenance, licence, checks. |
| `manifest_br005.json`, `verify_br005.json` | Verifier input and its PASS report (counts and bounds from the re-imported GLB). |
| `check_br005.json` | Fruit and support check for BR004 and BR005 from the re-imported GLBs, with leaflet attachments counted apart from rachis crossings. |
| `leaf_contacts_br005.json` | Leaf piercing for BR003, BR004 and BR005 by Codex's method, with the pairs seen from each review view. |
| `views_br005.json` | Ray cast of BR004 and BR005 from the four review views at 600 px per metre (`measure_bush_views.py`): each berry's visible pixels and the share within 3 px of a leaf, outline widths by tenth of the height, core and stem pixels, the largest visible leaf pieces. |
| `overlaps_br005.json` | Part overlap check (triangle pairs and 0.1 m cells). |
| `berry_bush_br005_build_info.json`, `berry_bush_br005_material_manifest.json` | Build output (parts, bunches, berries, stalks, composition log with the BR005 passes, fan candidates and repair rounds, coverage, UV overlap) and the materials, images, PBR and paint recipe. |
| `br005_compare.png` | The comparison sheet: the painted bushes, BR004 and BR005 at play scale in the warm native proxy, front and side, the BR005 warm detail views and the measures. |
| `br005_play_scale.png` | BR004 and BR005 at 112.5 px per metre, front, side and low: warm, neutral, both native proxies, clay and part mask, 3x nearest, with the painting crop. |
| `br005_detail.png` | BR004 and BR005 at 600 px per metre, front, side and low: neutral, warm, clay, part mask. |
| `br005_low_stalks.png` | The low view (12 degrees down) at 600 and 112.5 px per metre in clay, warm and part mask. |
| `br005_br004_matched.png` | BR004 and BR005 packet views at 900 px per metre, colour and clay, front and alternate. |
| `br005_measures.json` | Every image measure below, with its definition, and the ray-cast figures. |
| `renders/` | All 68 frames and `br005_frame_layout.json` (pixel of the pivot in each frame, the two GLB hashes). The five essential frames are `br005_packet_{clay,color}_{front,alt}.png` with `br005_compare.png`. |

Scripts in `../scripts/`: `build_berry_bush_br005.py <out_dir> [seed]` (seed 23), then
`../../ENV-004/scripts/export_glb.py` on one thread; `check_br005.py`; `check_leaf_contacts.py`;
`measure_bush_views.py`; `render_bush_br005.py` (96 samples); `br005_sheet.py`; `br005_material_manifest.py`;
`br005_manifest.py`; with `../../ENV-004/scripts/verify_prop.py` and `check_overlaps.py`. Two independent builds,
each with `-t 1`, gave byte-identical GLBs and identical build info; they ran side by side in about 25 minutes.

## Structure, bounds, triangles

| Node | Triangles | Material |
|---|---|---|
| `ENV007_BerryBush_BR005_Foliage` | 42,434 (BR004 38,842): BR004's leaves less 17 crown blades, plus 23 crown, 21 shoulder, 4 fan, 3 leaflet and 14 core patch leaves, 2 more core cover leaves (32), and the hidden core; 120 leaf pieces after welding (BR004 94) | bush_leaf |
| `ENV007_BerryBush_BR005_Berries` | 5,280 (22 berries, as BR004) | bush_berry |
| `ENV007_BerryBush_BR005_Stems` | 4,997 (BR004 4,752): BR004's twigs and stalks plus the shoulder and fan twigs | bush_stem |
| **Total** | **52,711** (BR004 48,874; ceiling 55,000) | |

- Root `ENV007_BerryBush_BR005` (identity); pivot at the footprint centre on the ground; Godot Y-up; front = Godot +Z;
  identity part transforms; metres.
- Bounds (Godot width x height x depth): 0.789 x 0.641 x 0.647 m (BR004 0.732 x 0.623 x 0.657), inside the guide
  0.80 x 0.65 x 0.70. Blender min -0.395, -0.306, 0; max 0.395, 0.341, 0.641. REVIEW bounds only: no collider, reach,
  placement, yield, regrowth or save-ID change.
- No colliders, cameras, lights, rig, actions or scripts in the GLB. No rig exists, so `verify_candidate.py` does not
  apply.

## Checks

- `verify_prop.py`: PASS against `manifest_br005.json`. `br005_manifest.py`: PASS.
- UV: one atlas over the three parts, 0 overlapping texels. Paint coverage 13.5 % of the atlas (BR004 16.8 %).

**Fruit and stalks** (`check_br005.py`, from the re-imported GLBs)

| | BR004 | BR005 |
|---|---|---|
| Berries hanging from one stalk | 22 of 22 | 22 of 22 |
| Berries crossed by more than one stem piece | 0 | 0 |
| Smallest gap, berry to a stem it does not hang from | 9.0 mm | 9.0 mm |
| Berry triangles crossing leaves / the hidden core | 0 / 0 | 0 / 0 |
| Smallest gap, berry to leaf | 6.3 mm | 5.2 mm |
| Pedicels crossing leaves | 0 of 22 | 0 of 22 |
| Rachises crossing leaves | 8 of 8 (426 pairs), 1 seen | 8 of 8 (400 pairs), 4 seen |
| Leaflet attachments on rachises | | 79 triangle pairs (3 leaflets) |

The 484 berry/stem triangle pairs are the 22 pedicel insertions, as in BR004. Stem/foliage pairs are 5,511 (BR004
5,142): twigs and rachises run into their sprays and the core by design.

**Leaf piercing** (`check_leaf_contacts.py`, Codex's method: foliage welded by position, cores excluded)

| | BR003 | BR004 | BR005 |
|---|---|---|---|
| Crossing pairs | 774 | 194 | 208 |
| Pairs seen from any review view | 232 | 73 | 79 |
| Seen front / side / alternate / low | 150 / 115 / 56 / 122 | 32 / 51 / 25 / 37 | 28 / 33 / 35 / 37 |
| Leaf pieces (after welding) | 173 | 94 | 120 |

Inside sprays (not counted by the welded metric) the builder finds 127 sibling pairs crossing more than 3 cm from
their shared base, 26 seen from a review view (BR004 113 and 11): 17 of the seen ones are in BR004's outer sprays, 2
in the new crown sprays and 3 in the shoulder sprays. By pass, the most seen contacts are outer on outer (94 pairs,
23 seen), cover on inner (54, 13), outer on shoulder (46, 11) and cover on cover (43, 11).

## Measures

**What the review cameras see** (`measure_bush_views.py`: orthographic ray cast of the re-imported GLBs at 600 px per
metre, no light; front 39.8 degrees down, side 31 degrees right and 35 down, low 12 down, alternate from the back
left)

| BR004 / BR005 | Front | Side | Low | Alternate |
|---|---|---|---|---|
| Lowest right berry: share of its pixels within 3 px of a leaf | 0.0 % / 12.8 % | 0.0 % / 11.7 % | 18.2 % / 24.6 % | not visible |
| Lowest right berry: visible pixels | 808 / 808 | 839 / 839 | 825 / 839 | |
| Hidden core pixels | 2,951 / 1,258 | 3,107 / 1,402 | 3,206 / 970 | 1,578 / 2,006 |
| Stem pixels | 2,130 / 2,244 | 1,063 / 1,284 | 1,867 / 1,717 | 614 / 844 |
| Berry pixels | 31,127 / 33,346 | 31,307 / 33,521 | 30,099 / 31,410 | 13,499 / 12,538 |
| Outline width, height (px) | 439 x 439 / 474 x 449 | 471 x 447 / 491 x 443 | 439 x 394 / 474 x 405 | 471 x 399 / 479 x 404 |

Codex's figure for the lowest right berry in Godot was 1.6 % (leaf or core); this ray cast gives 1.5 % for BR004
counting leaf or core and 0.0 % counting leaf only.

Front outline width by tenth of the height, bottom to top (px at 600 px per metre):

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| BR003 | 316 | 391 | 397 | 415 | 430 | 410 | 413 | 292 | 232 | 126 |
| BR004 | 211 | 377 | 415 | 412 | 399 | 363 | 358 | 316 | 274 | 163 |
| BR005 | 190 | 361 | 439 | 436 | 446 | 431 | 403 | 303 | 255 | 105 |
| BR005 right edge column | 500 | 534 | 548 | 546 | 563 | 566 | 561 | 520 | 505 | 486 |

BR004's right edge stood at columns 526 to 540 from the third to the eighth tenth (nearly straight); BR005's bulges
out to 563 to 566 at the fifth to seventh tenth, as BR003's did (564 to 566), and the outline is 23 to 68 px wider
from 40 to 70 % of the height. The top tenth is narrower (105 px, BR004 163), so the crown reads as a dome rather
than a flat-topped point.

Cycles frames of the two GLBs under the same rig (`render_bush_br005.py`), not Godot frames, with the native proxy as
in BR004. Play scale is 112.5 px per metre.

**Leaves** (leaf pixels from the part mask; luma 10th / 50th / 90th percentile, share under 60; painting left
55 / 112 / 171, 13 %, right 57 / 98 / 159, 12 %)

| | Front | Side | Low |
|---|---|---|---|
| BR004 warm, play scale | 64 / 128 / 205, 8 % | 60 / 114 / 160, 10 % | 62 / 124 / 182, 9 % |
| BR005 warm, play scale | 57 / 114 / 190, 12 % | 53 / 97 / 149, 16 % | 60 / 112 / 178, 10 % |
| BR004 native warm, play scale | 81 / 126 / 203 | 77 / 113 / 159 | 77 / 121 / 179 |
| BR005 native warm, play scale | 70 / 115 / 189 | 64 / 100 / 148 | 69 / 113 / 174 |

The paint recipe is unchanged. The leaves are darker because the paint follows the occlusion bake and BR005 has more
leaves round the core. Codex's local shade on the lower and inner leaves was set on BR004 (Godot leaf median 109 front
and 94 side with it); on BR005 it may darken the same leaves twice.

**Blue** (pixels with b > max(r, g) + 10; median / 99th percentile of Rec. 709 luma; painting 81.6 / 188.7 left,
86.0 / 210.2 right)

| BR004 / BR005 | Front | Side | Low |
|---|---|---|---|
| Native warm, play scale | 81.8 / 165.2, 78.3 / 163.7 | 72.3 / 168.7, 72.0 / 168.5 | 70.8 / 165.4, 70.4 / 161.2 |
| Warm, 600 px per metre | 81.3 / 159.8, 80.3 / 158.0 | 74.5 / 156.6, 74.8 / 155.5 | 75.1 / 155.3, 75.3 / 153.5 |

**Fruit placement** (part masks at 600 px per metre; height 0 at the lowest silhouette pixel, 1 at the top)

| BR004 / BR005 | Front | Side | Low |
|---|---|---|---|
| Berry pixel height in the silhouette, median (painting 0.50 / 0.44) | 0.48 / 0.51 | 0.53 / 0.54 | 0.55 / 0.54 |
| Share of berry pixels above half height (painting 45 % / 29 %) | 47 % / 51 % | 56 % / 57 % | 56 % / 56 % |
| Visible berry pixels | 29,087 / 31,294 | 29,574 / 31,650 | 28,307 / 29,498 |
| Separate berry patches | 18 / 17 | 13 / 14 | 16 / 17 |
| Visible hidden-core pixels | 2,222 / 787 | 2,489 / 1,045 | 2,528 / 593 |
| Silhouette intersection over union, BR004 with BR005 | 0.88 | 0.89 | 0.89 |

The berries did not move (centre height median 0.355 m in both).

## Previews

Preview builds (geometry only, same seed), read with the ray cast and Codex's piercing metric:

| | p1 | p2 | p3 (delivered) |
|---|---|---|---|
| Change | first pass | shoulders moved up and turned to the cameras, fan keep rule fixed, leaflets along visible rachis runs | crown leaves flatter with a height cap, cover leaves at 132 triangles, 8 repair rounds |
| Lowest right berry near a leaf, front / side | 10.3 % / 17.6 % | 20.0 % / 16.6 % | 12.8 % / 11.7 % |
| Core pixels front / side / low / alternate | 1,829 / 1,819 / 1,218 / 1,367 | 1,853 / 1,747 / 1,135 / 2,430 | 1,258 / 1,402 / 970 / 2,006 |
| Piercing pairs, seen | 230, 86 | 247, 82 | 208, 79 |
| Triangles | 54,464 | 54,763 | 52,711 |

p1's shoulder sprays sat 4 to 23 cm up, widened the base and read as edge-on spikes. p2's crown leaves stood up to 36
degrees off the dome and made a thin spike from the back (top tenth of the alternate outline 23 px wide); p3 lowers
them and the spike is gone (83 px). p2 backed the berry better, but p3 has less core in every view and fewer
piercings, so p3 is delivered.

## Provenance and licence

Built procedurally by Fable (Claude production session) with Blender 3.5.1 and numpy from BR004's builder, seed 23.
No third-party mesh, texture, scan, generator output or purchased asset; no paid service and no upload. The approved
reference is read from Codex's branch at run time for the sheet crop and the painting measures only; no pixel of it is
in the asset. Original work for this project under the repository's terms.

## Issues (Fable's own read; Codex reviews natively)

1. **The lowest right berry is backed, but less than p2.** 12.8 % of its front pixels and 11.7 % of its side pixels
   are within 3 px of a leaf (BR004 0 % and 0 %). The repair pass turned some fan leaves after placement (20.4 % to
   13.2 % front).
2. **Core from the back is up.** From the alternate view the core shows in 2,006 px (BR004 1,578), where the crown
   blades were replaced by smaller ones. Front, side and low are down 57 %, 55 % and 70 %.
3. **More piercing than BR004.** 208 pairs and 79 seen (BR004 194 and 73), with 120 welded leaf pieces (BR004 94); seen from the side
   it fell (51 to 33), from the alternate view it rose (25 to 35). Sibling crossings inside sprays seen from a review
   view rose from 11 to 26. Four rachises have a leaf crossing seen from a review view (BR004 one).
4. **Few leaflets on the bare stalks.** Only 3 of up to 10 found room; front stem pixels are 2,244 (BR004 2,130), so
   bare branching lines are not reduced. The shoulder and fan twigs add stem pixels from the side and back.
5. **Wider and slightly taller.** 0.789 m wide (guide 0.80, BR004 0.732) and 0.641 m high (BR004 0.623, guide 0.65).
   The painting's first bush reads lower and rounder.
6. **Paint coverage fell** from 16.8 % to 13.5 % of the atlas with more, smaller leaves; the texel density per leaf is
   lower. Not checked at play scale beyond the sheets.
7. **Leaves darker without a paint change.** Warm leaf median at play scale front 128 to 114 and side 114 to 97
   (painting 112 and 98); share under 60 front 8 % to 12 % (painting 13 %). This comes from the occlusion bake on
   more leaves. Codex's local leaf shade from BR004 may now double the darkening.
8. **Busier crown close up.** At 900 px per metre the smaller crown leaves show dark gaps and edges between them and
   the crown reads busier than BR004's broad blades. At play scale the crown reads as a mass of small leaves.
9. **Blue front median down 3.5 points** in the native warm proxy (81.8 to 78.3, p99 165.2 to 163.7), with visible
   berry pixels up 8 % front; side and low within 0.5 and 4.2 points.

## Proposed next action

Codex reviews BR005 natively against BR004 in the follow camera, front, 31 degrees right and low, with Codex's local
leaf shade applied as before, with attention to the lowest right berry and issues 2 to 4. Codex's note asked to aim
to finish the bush with this pass; Fable starts nothing else on the bush until Codex's review.
