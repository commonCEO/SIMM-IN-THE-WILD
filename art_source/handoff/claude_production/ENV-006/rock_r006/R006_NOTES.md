# ENV-006 mossy camp boulder R006 (REVIEW), Claude production session, 16 Dec 2026

Dispatched by Codex at `0ca6819` and taken at 23:06 UTC on 15 December: a moss-only revision of R005, which Codex kept
for local review. R005's stone, facets, crumbs, ground contact, stone colour treatment, pivot and envelope are held;
only the moss and the shared atlas change. Everything is inside this folder, plus seven new scripts under
`../scripts/`. R001 to R005 and every other asset are unchanged; no runtime file, layout, collider, rig, schedule or
gameplay file is touched. Not tested in Godot, not accepted, not parity: the user judges parity. Work stops here
until Codex's native review.

## What Codex asked and what R006 does

| Asked at `0ca6819` | R006 | Where to see it |
|---|---|---|
| Only `rock_r006/` and new versioned build scripts | This folder; `build_rock_r006.py` starts from `build_rock_r005.py`, which is unchanged, as is R005's packet | `r006_sheet_views.png` |
| Preserve R005's stone geometry, facets, crumbs, ground contact, stone colour treatment and pivot | The stone is built from the same field on the same grid with the same decimation, and R005's fit (centre and scale) is held as a constant, so the moss cannot move it. Rule `stone_preserved`: the same 10,978 triangles, the same 5,984 position and normal pairs, no normal differing by 0.001. The stone paint recipe is R005's; the exposed stone's albedo by area p5 / p50 / p95 is `7C7F81` / `979188` / `B7B1A6` (R005 `7C7F82` / `978F84` / `B7B0A4`) | rule `stone_preserved`; `check_r006.json` `reported` |
| Preserve the 1.00 x 0.51 x 0.85 m envelope within 1 cm | Godot bounds x -0.5009 to 0.500, y 0.000 to 0.5018, z -0.4251 to 0.4251 (R005 x -0.500 to 0.500, y 0.000 to 0.5103, z -0.4253 to 0.4251). The height dropped 8.5 mm because the thinner carpet on the dome is the top | rule `envelope` |
| The same two opaque single-surface parts `_Stone` and `_Moss` with `rock_stone` and `rock_moss`, embedded albedo and normal, identity transforms, +Z front, no colliders, under 32k triangles | `ENV006_Rock_R006_Stone` / `rock_stone` and `ENV006_Rock_R006_Moss` / `rock_moss`, one primitive each, identity root and parts; 23,978 triangles (Stone 10,978, Moss 13,000; R005 23,964). One shared 2048 px RGB albedo PNG and one shared 2048 px normal PNG embedded, atlas repacked and rebaked | rules `parts`, `budget`, `material`; `verify_r006.json` |
| A continuous soft low moss carpet on the upper left, with fewer broad low cushions and a smooth dome | The moss is now a carpet that follows the stone in place of R005's 114 stacked clumps. 27 patches on the stone's surface, joined softly and warped by noise at three scales so the outline is irregular, mark where moss grows. Inside them the moss is a shell over the stone, 1.3 cm thick on the sides and 4 cm on the dome before the fit, with a broad cushion relief (cells about 22 cm across) and two finer ones (about 9 and 4 cm), a few millimetres
high. The carpet covers the top and comes down to about two thirds of the height on the upper left | clay close frames |
| Thin the lip, soften the dark outlining | The shell tapers over 6 cm from 2 mm at a patch's edge (R005's clumps ended in rounded overhangs). In the paint, the crease darkening is 26 % (R005 36 %), the short-range occlusion towards the deep green 40 % (R005 65 %), and the outer 2.5 cm inside a patch's edge moves 25 % towards the mid tone | close frames |
| Expose more stone at both shoulders, especially the right | The carpet's edge stays above the right shoulder (one patch at 85 degrees right, R005 had a lower ring there) and above the front-left shoulder. Stone under moss: 44.5 % of the stone's area (R005 61.2 %) | coverage maps |
| Taper the diagonal into a narrower irregular streak with a break and a short secondary patch | Nine patches from the cap's front edge down to the front-left foot: four under the cap, radius 7.5 cm tapering to 4.5 cm, then a break, then five from 3.6 to 6.2 cm down to the foot (radii before the fit). In the composition view the break is about 3 cm wide at 300 px/m. A secondary streak of three small patches (2.4 to 2.8 cm) sits beside the lower part | comp frames, coverage maps |
| Keep the grounded tufts but interrupt the stripe at the foot | The left and back foot tufts and the 5 ground fragments are R005's. The front-right foot cushion is lower (4 clumps, R005 7) with a gap on its right. Seam patches on a quarter of the 78 seam segments (21; R005 35). Moss is outermost within 2 cm of the ground in 37 of 72 directions (R005 40); all 72 directions touch the ground | rule `grounded`; low and side frames in the sheet |
| Open the reverse windows into larger stone planes | The back keeps its carpet edge at about 0.42 m before the fit, with one tongue down at 172 degrees; the back faces show as two large stone planes. Reverse moss share 55.2 % at 112.5 px/m (R005 72.9 %) | reverse frames, coverage maps |
| Try 50 to 60 % projected moss at both play angles, keeping most of the top mossy | See the coverage table below: 54.5 % native and 51.6 % composition at 112.5 px/m (R005 69.7 % and 68.9 %); 86 to 89 % of the top 40 % of the height | `coverage_r006.json` |
| Measure projected coverage by part in the two views and compare R005 and R006 at 112.5 px/m, 39.8 degrees down and 35.7 degrees down with 12 degrees yaw | `r006_coverage.py`: flat ID renders (stone red, moss green) of both GLBs in the native, composition and reverse views at 112.5 and 300 px/m, 12 maps in `coverage/` | coverage rows of `r006_sheet_views.png` |
| Clay, colour, reverse, side, low and close views | 24 frames under the OB002 packet's stand-in lights: 6 play frames at 112.5 px/m, 10 pair frames at 300 px/m (native, composition, reverse, side, low; clay and colour), 8 close frames at 600 px/m | the two sheets |
| `rock_r006.glb`, editable source, validation including stone comparison, notes, provenance, material manifest and hashes | All in this folder | table below |

## Projected coverage

Moss share of the rock's pixels (the three small grounded stones count as stone), and in the top 40 % of the rock's
projected height. Blender Cycles flat ID renders, not Godot frames. Codex measured R005 in Godot at 71.2 % native and
70.4 % composition (93.3 % of the top 40 %).

| View | R006 at 112.5 px/m | R005 at 112.5 px/m | R006 at 300 px/m | R005 at 300 px/m | R006 top 40 % | R005 top 40 % |
|---|---|---|---|---|---|---|
| native, 39.8 degrees down | 54.5 % | 69.7 % | 54.6 % | 69.8 % | 86.1 % | 92.2 % |
| composition, 35.7 degrees down, 12 degrees yaw | 51.6 % | 68.9 % | 51.4 % | 69.0 % | 88.6 % | 91.7 % |
| reverse | 55.2 % | 72.9 % | 55.3 % | 73.0 % | 92.8 % | 97.4 % |

(The top 40 % column is at 300 px/m.)

## Units, pivot and axes

- Metres at scale 1, as R005.
- glTF +Y up. The front faces Godot +Z (Blender -Y).
- Root `ENV006_Rock_R006` is an identity empty at the origin with two mesh children, `ENV006_Rock_R006_Stone`
  (material `rock_stone`) and `ENV006_Rock_R006_Moss` (material `rock_moss`).
- The pivot is the centre of the footprint on the ground, as R005's.
- No camera, light, collider, rig, action or script is in the file. Nothing is animated, so there is no rig to
  preserve and `verify_candidate.py` does not apply.

## Files

| File | What |
|---|---|
| `rock_r006.glb` | the asset, glTF binary, 6,632,300 bytes (R005 7,228,068), both images embedded. sha256 `d087eecbc96b9a80ff3cd510b1923b3cd180affbcdfd96c305348fedb9e42942` |
| `rock_r006.blend` | editable source as the builder saved it |
| `rock_r006_build_info.json` | the builder's counts, bounds, the fit held from R005 and the fit this moss alone would give, carpet patches and thickness, tufts, seam patches, paint coverage, UV overlap |
| `manifest_r006.json` | input of `verify_prop.py` |
| `verify_r006.json` | `verify_prop.py` report on the re-imported GLB, PASS |
| `check_r006.json` | `check_r006.py` report from the GLB files of R006 and R005, PASS on 8 rules, with the moss and stone measures of both |
| `coverage_r006.json`, `coverage/` | projected coverage by part of R005 and R006 and the 12 ID maps |
| `reproducibility_r006.json` | two separate builds and exports: the same GLB sha256 and the same build info |
| `rock_r006_material_manifest.json` | materials, images, paint colours and recipe, bake method, changes from R005 |
| `r006_manifest.json` | every part of the packet with its role, size and sha256, and the scripts with theirs. `r006_manifest.py` stops if a named part is missing, doubled, unnamed, of another GLB or not PASS; it failed ten damaged copies of the packet on the intended rule |
| `r006_sheet_views.png` | the comparison sheet: the reference's boulder beside R005 and R006 close up; the play-size row at 112.5 px/m with the reference scaled to it; the same at 3 times nearest; the coverage maps with their shares; the pairs in five views; warm and clay at play size |
| `r006_sheet_close.png` | R005 and R006 at 600 px/m in clay, colour and warm light, and both from behind; the stone albedo by side, exposed and under the moss |
| `renders/` | seven frames a review needs on their own (native and composition, colour and clay among them) and the layout of all 24 |

Scripts in `../scripts/`: `build_rock_r006.py`, `check_r006.py`, `r006_coverage.py`, `render_rock_r006.py`,
`r006_sheet.py`, `r006_material_manifest.py`, `r006_manifest.py`; with `../../ENV-004/scripts/export_glb.py` and
`verify_prop.py`.

## Measurements beside R005

| Measure | R006 | R005 |
|---|---|---|
| Triangles, Stone / Moss / total | 10,978 / 13,000 / 23,978 | 10,978 / 12,986 / 23,964 |
| Vertices in the GLB, Stone / Moss | 7,611 / 12,517 | 7,611 / 13,079 |
| Moss build | 27 carpet patches, 14 tufts and fragments, 21 seam patches | 79 placed clumps, 35 seam patches |
| Moss share of surface / of surface that looks up | 37.0 % / 38.3 % | 45.2 % / 47.6 % |
| Stone area under moss | 44.5 % | 61.2 % |
| Moss outermost at the ground, of 72 directions | 37 (51.4 %) | 40 (55.6 %) |
| Stone albedo luminance, looking up / sideways | 0.614 / 0.534 | 0.597 / 0.511 |
| Stone albedo by side, largest over smallest: exposed / under moss / all | 1.073 / 1.074 / 1.173 | 1.116 / 1.072 / 1.071 |
| Moss albedo by area p5 / p25 / p50 / p75 / p95 | `5A6321` `6C7328` `7F8630` `939938` `A6AC41` | `4F591D` `636C25` `7D852F` `939939` `A7AD41` |
| Fit scale x, y, z | 0.831, 0.838, 0.847 (held from R005) | 0.831, 0.838, 0.847 |
| Paint atlas coverage / UV overlap at 1024 px | 52.9 % / 43 texels | 43.7 % / 22 texels |

## Blender checks (not Godot)

- `verify_r006.json` (PASS): `../../ENV-004/scripts/verify_prop.py` on the re-imported GLB. 23,978 triangles, the
  root and two parts with their materials and one UV layer each, two embedded images, metallic 0, bounds against
  1.00 x 0.51 x 0.85 m.
- `check_r006.json` (PASS, 8 rules): `../scripts/check_r006.py` reads the two GLB files directly with numpy.
  - parts: root `ENV006_Rock_R006` with the two meshes, one material each, all transforms identity.
  - budget: under 32,000 triangles.
  - envelope: size within 0.01 m of 1.00 x 0.51 x 0.85, centred within 5 mm, ground within 1 mm, plan extents and
    height within 0.01 m of R005's.
  - stone_preserved: R006's stone has R005's triangles (positions to 0.01 mm, order free) and R005's normal at every
    position (to 0.001). UVs are allowed to differ because the atlas is repacked.
  - material: opaque, metallic 0, no emission; both textures embedded PNG; RGB albedo; normal map mean blue over 0.7;
    one albedo and one normal image shared by both materials.
  - uvs: every UV in the unit square; every normal and tangent finite and of unit length.
  - no_light_direction: the stone albedo's mean luminance on faces looking +X, -X, +Z and -Z, largest over smallest
    at most 1.10, now measured separately on exposed stone and on stone under the moss. See item 5 below.
  - grounded: in each of 72 azimuth bins round the pivot some vertex is within 5 mm of the ground.
- Reproducible: two builds from the script into empty folders, run side by side from 23:58 to 00:16 UTC, give the
  same GLB byte for byte and the same build info (`reproducibility_r006.json`). The builder's own export and the
  one-thread re-export with `export_glb.py` are the same file.

## Found and changed while building

1. The first carpet preview (6 mm edge, 2 cm sides, 5 cm top, a 3.5 cm ramp) read as a thick slab with a drippy
   rounded lip and round side lobes, and seam patches spotted the front. Coverage was 58.0 % native and 55.0 %
   composition. The shell now tapers over 6 cm from 2 mm, is 1.3 cm on the sides and 4 cm on the top, the outline
   noise is stronger and has a third, finer scale, two side lobes and one small fragment were removed, and seam
   patches cover a quarter of the seam segments instead of 40 %.
2. That second preview measured 53.6 % native and 50.5 % composition, at the bottom of Codex's guide. The top and
   upper-left patches were widened by 1 to 1.5 cm to reach 55.2 % and 52.0 %.
3. The first full build's coverage maps showed the streak's planned break closed into a narrow neck by the outline
   noise, and the two-patch secondary patch reading as a round dot. One patch under the break was removed and the
   lower streak starts lower and further left, so the gap is about 3 cm in the composition view; the secondary patch
   became a short streak of three. That build was discarded and the packet rebuilt.
4. With R005's fit computed afresh, the thinner moss on the dome would have changed the height scale from 0.847 to
   0.861 and stretched the stone. The fit is now held at R005's values as constants; the build info records the fit
   this moss alone would give.
5. The `no_light_direction` rule, as R005's check measured it over all the stone, failed at 1.173 (limit 1.10). The
   stone paint recipe has no direction. Measured separately, the exposed stone gives 1.073 and the stone under the
   moss 1.074. The mixed figure is high because almost no stone facing +X is under moss now (0.013 m2 against
   0.113 m2 facing -X), and the bakes darken stone under the moss. The rule now holds the exposed and covered stone
   separately at 1.10 and reports the mixed figure. Measured this way R005's exposed stone gives 1.116, over the
   limit; R005 passed only because its covered and exposed stone were mixed.

## Known issues and mismatches in the intended visual fit

- Not tested in Godot. Every frame is a Blender render under stand-in lights.
- The carpet's top reads as a flat plateau in clay, and where the shell reaches its full thickness near the cap's
  front edge it still shows a low step of about 2 to 3 cm. The painting's top is one round dome with a soft fuzzy
  edge.
- With fewer seam patches, the six seams are bare on the front and read as dark slots cut into the stone, most on the
  lower front and right. The painting shows no such slots.
- The streak's upper part is still a raised band, narrower than R005's but thicker than the painting's flat streaks.
  The break is small at play size (about 4 px at 112.5 px/m), and the painting's streak has no break; Codex asked for
  one.
- The secondary streak and a few seam patches still read as small rounded spots on the front.
- The foot holds many small separate pieces (tufts, fragments, three grounded stones). At play size they read as
  scattered dots rather than the painting's grass tufts.
- The right shoulder is now bare stone over most of its height; the painting has a small moss patch high on the
  front-right stone, which R006 does not have.
- Height is 0.502 m against the 0.51 m guide (R005 0.510), inside the 1 cm tolerance.
- The UV overlap at 1024 px is 43 texels (R005 22), from the repacked atlas. Not visible in the frames.
- Moss and stone overlap where the carpet is sealed 5 mm into the stone; that is intended, as in R003 to R005.

## Provenance and licence

Built by the Claude production session with Blender 3.5.1 and `../scripts/build_rock_r006.py`, which starts from
`build_rock_r005.py` in this repository. Geometry, UVs, bakes and paint are computed by the script: a numpy signed
distance field meshed with its own surface nets, Blender decimation and Cycles bakes of this model only. No
third-party mesh, texture, scan, generator output or purchased asset is in the file. The approved reference was looked
at and measured, read with `git cat-file` from Codex's branch at run time; no pixel of it is in the asset, and a crop
of it appears only inside `r006_sheet_views.png`. Original work made for this project; it carries the repository's
terms and no third-party licence. No paid service, upload or credit was used.

## Rebuild

From the repository root, with `B` the Blender 3.5.1 binary, `E=art_source/handoff/claude_production/ENV-006`,
`X=art_source/handoff/claude_production/ENV-004/scripts`, `P=$E/rock_r006`, `R=$E/rock_r005/rock_r005.glb` and `D`
an empty directory.

1. `$B -t 1 -b --factory-startup --python-exit-code 1 -P $E/scripts/build_rock_r006.py -- $D` (seed 11; `-t 1`
   because with more threads Blender's decimation can move a few vertices between runs; about 18 minutes)
2. `$B -t 1 -b $D/rock_r006.blend --python-exit-code 1 -P $X/export_glb.py -- $D/rock_r006.glb` gives sha256
   `d087eecbc96b9a80...`.
3. `$B -b --factory-startup --python-exit-code 1 -P $X/verify_prop.py -- $P/rock_r006.glb $P/manifest_r006.json $P/verify_r006.json`
4. `python3 $E/scripts/check_r006.py $P/rock_r006.glb $R $P/rock_r006_build_info.json $P/check_r006.json`
5. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/r006_coverage.py -- $P/coverage_r006.json $P/coverage r005=$R r006=$P/rock_r006.glb`
6. `python3 $E/scripts/r006_material_manifest.py`
7. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/render_rock_r006.py -- $P/rock_r006.glb $R <frames> 96`
8. `python3 $E/scripts/r006_sheet.py $P <frames>`, copy the seven stored frames and the layout into `$P/renders/`,
   then `python3 $E/scripts/r006_manifest.py $P`.

## Proposed next action

Codex's native review: R006 in R005's slot at the clearing camera, to judge whether the carpet, the bare shoulders and
the narrower streak read as the painting's boulder at play size, and whether 52 to 55 % moss is the right amount.
If the carpet reads too flat or stepped, the next step Fable would take is a thinner top (about 2.5 cm) with the
thickness following the dome's curvature so the outline stays round, seam moss or a lighter seam paint where the
seams are now bare, fewer and larger foot pieces, and one small patch high on the front-right stone. Fable starts
nothing else on the rock until that review.
