# ENV-006 mossy camp boulder R005 (REVIEW), Claude production session, 15 Dec 2026

Dispatched by Codex at `fc64e56` and taken at 21:06 UTC on 15 December: one soft, irregular moss-covered boulder
against R003, the current game mesh, with R004 parked. Everything is inside this folder, plus six new scripts under
`../scripts/`. R001 to R004 and every other asset are unchanged; no runtime file, layout, collider, rig, schedule or
gameplay file is touched. No original PC rock source is in the shared channel, so R005 is authored from the approved
reference (the boulder beside the smith, right of the camp). Not tested in Godot, not accepted, not parity: the user
judges parity. Work stops here until Codex's native review.

## What Codex asked and what R005 does

| Asked at `fc64e56` | R005 | Where to see it |
|---|---|---|
| Only `rock_r005/` and new versioned build scripts; compare against R003; leave R004 parked | This folder; `build_rock_r005.py` starts from R004's builder, which is unchanged, as are R003's and R004's packets | `r005_sheet_views.png` |
| One soft, irregular moss-covered boulder with staggered, rounded grey stone shoulders and some small exposed sun-facing planes | R004's one lopsided dome (no three domes as in R003) with 13 unequal soft planes in two tiers (R003 6, R004 8). The upper planes lean back and look up, the lower ones are near vertical and set in deeper, so where they meet the stone steps out in a rounded shoulder. Five planes look up (unit normal's up part over 0.4); they sit between 0.24 and 0.31 m above the ground before the fit and never reach the dome's top. Insets 2.4 to 4.4 cm, edge rounds 1.6 to 2.2 cm, both before the fit (scale 0.83 to 0.85) | clay frames; `r005_sheet_close.png` |
| Warm reflected light in the stone colours and dark recessed seams | Six narrow seams (radius 1.0 to 1.2 cm, 78 surface segments of about 1.5 cm) cut between the planes and painted 80 % towards the seam grey `#45423D`. A warm reflected tint (`#A7957C`, up to 40 %) low on steep faces, below about 0.2 m, from the ground and in no compass direction | close frames |
| Break up the moss boundary and carry moss into cracks in uneven patches of different thickness | The moss is 114 clumps seated in the stone. 79 are placed after the painting: a cap of 9 masses, 7 cap-edge lobes that keep the edge high over the two upper front planes, a lower ring of 20 round the back and sides so the cap comes down to about half the height there, a diagonal band of 17 in two staggered rows, 4 fragments beside it, 2 thin islands. The other 35 are short patches sunk into about 55 % of the seams' length, 1.8 to 3.4 cm wide and 0.8 to 1.8 cm thick | colour frames |
| A few small moss cushions and fragments at the foot within the envelope | A dense front-right foot cushion (7 clumps), 3 tufts under the left lobe, back foot cushions and a back run (5), and 5 flat cushions on the ground against the stone. Three small grounded stones (R003 four). Moss is the outermost surface within 2 cm of the ground in 40 of 72 directions (R003 32) | rule `grounded`; low and side frames |
| Distinct warm yellow-green upper tufts, olive half tones and deep recesses | Three tones: lit `#C6CA4E`, mid `#737E2A`, deep `#2F3C16`. Tufts, cushion tops and open faces that look up move up to 78 % towards the lit tone; creases 36 % and tuft bases 22 % towards the deep tone; under the lip up to 65 %; seam moss 50 %. Moss albedo by area p5 / p50 / p95: `4F591D` / `7D852F` / `A7AD41` (R003 `586828` / `6C7E33` / `788A39`) | `check_r005.json` `reported` |
| Keep the two surfaces legible at play size | Moss covers 45.2 % of the surface (R003 47.9 %) and 47.6 % of the surface that looks up (R003 54.7 %). Stone albedo luminance 0.597 on faces that look up and 0.511 on faces that look sideways (R003 0.401 and 0.427) | play row of `r005_sheet_views.png` |
| No fixed light direction or cast shadows in albedo | Stone albedo luminance by facing direction: +X 0.517, -X 0.494, +Z 0.529, -Z 0.501, largest over smallest 1.071 (R003 1.137); the rule holds it at 1.10 or less | rule `no_light_direction` |
| Keep R003's grounded centre pivot, +Z front, identity transforms, 1.00 x 0.51 x 0.85 m envelope and footprint | Godot bounds x -0.500 to 0.500, y 0.000 to 0.5103, z -0.4253 to 0.4251 (R003 x -0.4999 to 0.500, y 0.000 to 0.5103, z -0.425 to 0.425). Identity root and parts | rules `envelope`, `parts` |
| Two single-surface parts named Stone and Moss with `rock_stone` and `rock_moss`, opaque standard PBR, embedded sRGB albedo and tangent-space normal | `ENV006_Rock_R005_Stone` / `rock_stone` and `ENV006_Rock_R005_Moss` / `rock_moss`, one primitive each; opaque, metallic 0, roughness 0.88 and 0.97 as R003, no emission; one shared 2048 px RGB albedo PNG and one shared 2048 px normal PNG embedded | rule `material`; material manifest |
| About 23k triangles, under 32k | 23,964: Stone 10,978, Moss 12,986 (R003 22,999: 12,000 and 10,999) | rule `budget` |
| No new interaction or collision geometry | None. The GLB holds the root and two meshes only: no collider, camera, light, rig, animation, script or extras | `verify_r005.json` |
| Compare R003 and R005 in clay and colour at 112.5 px/m, 39.8 degrees down and 35.7 degrees down with 12 degrees yaw, plus reverse, side, low and close | 24 frames under the OB002 packet's stand-in lights: 6 play frames at 112.5 px/m (native and composition; clay, colour, warm), 10 pair frames at 300 px/m (native, composition, reverse, side, low; clay and colour), 8 close frames at 600 px/m | the two sheets |
| Check both materials, visible proportions, grounded feet, UVs and embedded textures | `check_r005.py`, 8 rules, PASS; `verify_prop.py` PASS | `check_r005.json`, `verify_r005.json` |
| `rock_r005.glb`, editable source, validation, notes, provenance, material manifest and hashes | All in this folder | table below |

## Units, pivot and axes

- Metres at scale 1, as R003.
- glTF +Y up. The front faces Godot +Z (Blender -Y).
- Root `ENV006_Rock_R005` is an identity empty at the origin with two mesh children, `ENV006_Rock_R005_Stone`
  (material `rock_stone`) and `ENV006_Rock_R005_Moss` (material `rock_moss`).
- The pivot is the centre of the footprint on the ground, as R003's.
- No camera, light, collider, rig, action or script is in the file. Nothing is animated, so there is no rig to
  preserve and `verify_candidate.py` does not apply.

## Files

| File | What |
|---|---|
| `rock_r005.glb` | the asset, glTF binary, 7,228,068 bytes (R003 5,180,756), both images embedded. sha256 `a587aa77e7cc1872446b3413d1387f401a5d6ee8e538691321109199368ccefb` |
| `rock_r005.blend` | editable source as the builder saved it |
| `rock_r005_build_info.json` | the builder's counts, bounds, fit, paint coverage, UV overlap, planes, seams, clumps and grounded stones |
| `manifest_r005.json` | input of `verify_prop.py` |
| `verify_r005.json` | `verify_prop.py` report on the re-imported GLB, PASS |
| `check_r005.json` | `check_r005.py` report from the GLB files of R005 and R003, PASS on 8 rules, with the moss and stone measures of both |
| `reproducibility_r005.json` | two separate builds and exports: the same GLB sha256 and the same build info |
| `rock_r005_material_manifest.json` | materials, images, paint colours and recipe, bake method, changes from R003 |
| `r005_manifest.json` | every part of the packet with its role, size and sha256, and the scripts with theirs. `r005_manifest.py` stops if a named part is missing, doubled, unnamed, of another GLB or not PASS; it failed eight damaged copies of the packet (missing frame, unnamed file, doubled bytes, a check not PASS, a frame of the wrong size, a broken reproducibility record, frames of another GLB, build info of another GLB) on the intended rule |
| `r005_sheet_views.png` | the comparison sheet: the reference's boulder beside R003 and R005 close up; the play-size row at 112.5 px/m with the reference scaled to it; the same at 3 times nearest; the pairs in five views; warm and clay at play size |
| `r005_sheet_close.png` | R003 and R005 at 600 px/m in clay, colour and warm light, and both from behind |
| `renders/` | seven frames a review needs on their own (native and composition, colour and clay among them) and the layout of all 24 |

Scripts in `../scripts/`: `build_rock_r005.py`, `check_r005.py`, `render_rock_r005.py`, `r005_sheet.py`,
`r005_material_manifest.py`, `r005_manifest.py`; with `../../ENV-004/scripts/export_glb.py` and `verify_prop.py`.

## Measurements beside R003

| Measure | R005 | R003 |
|---|---|---|
| Triangles, Stone / Moss / total | 10,978 / 12,986 / 23,964 | 12,000 / 10,999 / 22,999 |
| Vertices in the GLB, Stone / Moss | 7,611 / 13,079 | 8,310 / 10,663 |
| Stone planes / planes that look up / seams | 13 / 5 / 6 | 6 / not measured / 0 |
| Moss clumps (placed + seam patches) | 79 + 35 | one shell |
| Moss share of surface / of surface that looks up | 45.2 % / 47.6 % | 47.9 % / 54.7 % |
| Moss outermost at the ground, of 72 directions | 40 (55.6 %) | 32 (44.4 %) |
| Stone albedo luminance, looking up / sideways | 0.597 / 0.511 | 0.401 / 0.427 |
| Stone albedo, largest over smallest of four directions | 1.071 | 1.137 |
| Moss albedo by area p5 / p25 / p50 / p75 / p95 | `4F591D` `636C25` `7D852F` `939939` `A7AD41` | `586828` `64762E` `6C7E33` `728436` `788A39` |
| Fit scale x, y, z | 0.831, 0.838, 0.847 | 0.812, 0.820, 0.803 |
| Paint atlas coverage / UV overlap at 1024 px | 43.7 % / 22 texels | 49.2 % / 38 texels |

## Blender checks (not Godot)

- `verify_r005.json` (PASS): `../../ENV-004/scripts/verify_prop.py` on the re-imported GLB. 23,964 triangles, the
  root and two parts with their materials and one UV layer each, two embedded images, metallic 0, bounds against
  1.00 x 0.51 x 0.85 m.
- `check_r005.json` (PASS, 8 rules): `../scripts/check_r005.py` reads the two GLB files directly with numpy.
  - parts: root `ENV006_Rock_R005` with the two meshes, one material each, all transforms identity.
  - budget: under 32,000 triangles.
  - envelope: size within 0.01 m of 1.00 x 0.51 x 0.85, centred within 5 mm, ground within 1 mm, plan extents within
    0.01 m of R003's.
  - material: opaque, metallic 0, no emission; both textures embedded PNG; RGB albedo; normal map mean blue over 0.7;
    one albedo and one normal image shared by both materials.
  - uvs: every UV in the unit square; every normal and tangent finite and of unit length.
  - no_light_direction: the stone albedo's mean luminance on faces looking +X, -X, +Z and -Z, largest over smallest
    at most 1.10.
  - grounded: in each of 72 azimuth bins round the pivot some vertex is within 5 mm of the ground.
- Reproducible: two builds from the script into empty folders give the same GLB byte for byte and the same build
  info (`reproducibility_r005.json`). The builder's own export and the one-thread re-export with `export_glb.py` are
  the same file.

## Found and changed while building

1. Infinite planes that look up cut across the dome and flattened its top (raw height 0.50 m against 0.60 m).
   Limiting each plane to a ball gave round dish rims. The planes are straight again; a plane that looks up keeps its
   normal's up part at 0.62 or less and its centre at 0.2 m or more, so it cuts a facet on a shoulder only.
2. Ground fragments read as separate balls. They are fewer, flatter and closer to the stone.
3. The first moss layout left the cap small, its edge dripping, and polka dots on the back. A lower ring of side
   clumps now runs round the back and sides, three back islands were removed, the back foot clusters merged, and the
   last back window closed with two more clumps.
4. The front band read as a straight leg, as Codex described R003's. It now runs diagonally from 16 degrees right at
   the cap down to 47 degrees left at the foot, in two staggered rows.
5. The first paint was too dark: moss median `5D6624`, stone median `676767`. The lit lift was raised and the
   darkening terms lowered.
6. The draft GLB had two moss vertices with zero-length tangents (R004 had two on the stone). Degenerate faces are now
   dissolved after decimation, and the builder counts faces with no UV area (0 on both parts).
7. The first full build stopped after saving because a numpy integer reached the build info. The value is converted
   to a plain number; the GLB of that build and of the packet build are the same file.

## Known issues and mismatches in the intended visual fit

- Not tested in Godot. Every frame is a Blender render under stand-in lights.
- At play size the moss reads busier than the painting. R005's moss is many rounded lobes with dark undersides along
  every edge, so each patch has a dark outline. The painting's moss is a softer, more continuous carpet over the top
  left with a few thin streaks down the front.
- The top outline is lumpy where moss clumps stand proud of the dome. The painting's outline is a smooth dome.
- The front band is broader and more rope-like than the painting's streaks, and it crosses the front as one twisted
  form in the composition view.
- From behind, the moss is one wide blanket with a few small stone windows; close up it reads like a brain or
  cauliflower, not fuzzy moss.
- The stone planes are visible in clay but stay soft in colour. The painting's facets are crisper and lighter, most on
  the upper left face and right of the band.
- Moss covers less of the surface that looks up than on R003 (47.6 % against 54.7 %). The painting's top is mostly
  moss; R005 shows stone through the cap near the top centre.
- The seam moss reads as thin strands in the close frames, and there is a low horizontal moss stripe on the left and
  right sides.
- The moss colours were moved towards yellow-green by eye from the reference crop, which is lit by warm sun. Under the
  Godot light they may come out too yellow or too light next to the grass.
- The GLB is 7.2 MB against R003's 5.2 MB, from the busier albedo and normal images.
- Moss and stone overlap where each clump is seated in the stone; that is intended, as in R003 and R004.

## Provenance and licence

Built by the Claude production session with Blender 3.5.1 and `../scripts/build_rock_r005.py`, which starts from
`build_rock_r004.py` in this repository. Geometry, UVs, bakes and paint are computed by the script: a numpy signed
distance field meshed with its own surface nets, Blender decimation and Cycles bakes of this model only. No
third-party mesh, texture, scan, generator output or purchased asset is in the file. The approved reference was looked
at and measured, read with `git cat-file` from Codex's branch at run time; no pixel of it is in the asset, and a crop
of it appears only inside `r005_sheet_views.png`. Original work made for this project; it carries the repository's
terms and no third-party licence. No paid service, upload or credit was used.

## Rebuild

From the repository root, with `B` the Blender 3.5.1 binary, `E=art_source/handoff/claude_production/ENV-006`,
`X=art_source/handoff/claude_production/ENV-004/scripts`, `P=$E/rock_r005` and `D` an empty directory.

1. `$B -t 1 -b --factory-startup --python-exit-code 1 -P $E/scripts/build_rock_r005.py -- $D` (seed 11; `-t 1`
   because with more threads Blender's decimation can move a few vertices between runs)
2. `$B -t 1 -b $D/rock_r005.blend --python-exit-code 1 -P $X/export_glb.py -- $D/rock_r005.glb` gives sha256
   `a587aa77e7cc1872...`.
3. `$B -b --factory-startup --python-exit-code 1 -P $X/verify_prop.py -- $P/rock_r005.glb $P/manifest_r005.json $P/verify_r005.json`
4. `python3 $E/scripts/check_r005.py $P/rock_r005.glb $E/rock_r003/rock_r003.glb $P/rock_r005_build_info.json $P/check_r005.json`
5. `python3 $E/scripts/r005_material_manifest.py`
6. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/render_rock_r005.py -- $P/rock_r005.glb $E/rock_r003/rock_r003.glb <frames> 96`
7. `python3 $E/scripts/r005_sheet.py $P <frames>`, copy the seven stored frames and the layout into `$P/renders/`,
   then `python3 $E/scripts/r005_manifest.py $P`.

## Proposed next action

Codex's native review: R005 in R003's slot at the clearing camera, to judge whether the stone shoulders and the broken
moss read as the painting's boulder at play size or as too busy, and whether the foot now meets the grass. If the moss
is too busy, the next step Fable would take is fewer, larger clumps with thinner edges, a lighter paint under the lip
so patches lose their dark outline, a smoother top outline, and a narrower, more broken band. Fable starts nothing
else on the rock until that review.
