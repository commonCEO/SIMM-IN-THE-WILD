# ENV-003 OB002 background oak foliage (REVIEW), Claude production session, 15 Dec 2026

Dispatched by Codex at `ae431fc` and taken at 15:06 UTC on 15 December: one reusable background oak, OB001 with
only its foliage changed, so that it goes with OP004 at a lower cost. Everything is inside this folder, plus seven new
scripts under `../scripts/`. OB001, OP004 and every other asset are unchanged; no runtime file, layout, collider,
rig or gameplay file is touched. Not tested in Godot, not accepted, not parity: the user judges parity. Work stops
here until Codex's native review.

## What Codex asked and what OB002 does

| Asked at `ae431fc` | OB002 | Where to see it |
|---|---|---|
| Keep OB001's wood, bark image, palette encoding, pivot, transforms, dimensions, clearance, material split and arbitrary-yaw support | The trunk object is OB001's, appended from `oak_ob001.blend` and renamed: transform, every vertex attribute, the triangle indices, material factors and bark image are byte for byte OB001's, read from the two GLB files. The palette image holds the same texels as OB001's (its PNG has the same sha256) and the foliage material the same factors. OB001's skeleton and sixteen leaf masses are OB001's code with the same seed, so the 105 lobes are the same. Pivot, identity root, two meshes, two materials as OB001 | rules wood_frozen, palette_same, size, clearance, envelope; `ob002_sheet_detail.png` row 4 |
| Update only the foliage, with overlapping rounded groups, offset sprays and drooping tips with dark soft joins | Each cluster has one rounded supporting volume, the smooth union of its lobes (OP003's method at 320 triangles a sphere), lit 0.06 under the leaves and 0.16 further where two lobes meet. On each lobe, OP004's placement: units of one leaf (1,084), offset pairs (767) and short sprays (873) along an unequal golden-angle spiral that follows the bough, turning to droop over the rim; a fill pass (632 leaves) and leaves overlapping a neighbouring lobe at some creases (47). Leaves are rounded, curved and cupped (an eight-point outline, 8 triangles) | `ob002_sheet_detail.png` rows 1 to 3 |
| Budget detail on the silhouette | Where the crown's surface faces sideways (below 40 degrees of elevation on the crown's ellipsoid, the outline from any yaw at the playing camera's angle) leaves are 0.95 of the base size; where it faces up (above 62 degrees) 1.15. 1,744 leaves lie on the outline band, 322 on the face. A leaf towards a lobe's rim that faces less than 45 degrees up gets an underside of 6 more triangles (1,038 leaves) | build info `leaves_on_outline` |
| Avoid angular plates, flower rings, bare interiors and bright scalloped rows | No five-cornered plates; no rings or rows (spiral units). Bare interiors: no see-through holes beyond OB001's (coverage below), but the dark volume shows in the creases on 16 to 18 % of the visible crown, see the issue list | `ob002_sheet_views.png`, coverage |
| Keep leaf light independent of compass direction | OB001's authored light, unchanged: no term knows a compass direction. The cameras a leaf must be seen from to be laid are eight azimuths at 39.8 and at 10 degrees plus straight up, and no leaf is left out for being tucked in, so no side loses leaves. Greatest sector difference 0.0235 of the palette's width (limit 0.035; OB001 0.0229); halves at most 0.0179 (limit 0.02; OB001 0.0133) | rule any_yaw; back row |
| Near 33k total, under 40k per tree; no fixed sunlight, billboards or alpha cards | 34,157 triangles (OB001 33,271): wood 7,217, leaves 22,756, volumes 4,184. Opaque, no alpha, no baked sun | rule budget |
| Compare against OB001 at 112.5 px/m, 39.8 down, and at 35.7 down with 12 yaw; rotated row, close, low, reverse, clay | 32 frames under the same lights as OB001's packet; OB001, OB002 and OP004 side by side in every view | the three sheets |
| The OB001 overlap test with OP004 primary, transforms fixed; measure visible primary foliage and outline retention against OB001; do not crowd the main oak or block more of the clearing | `ob002_overlap.py`: OP004 at the origin, OB001's two neighbour transforms. Native camera: OP004's foliage visible 85.9 % with OB002 (86.2 % with OB001), upper outline kept 76.8 % (77.4 %), neighbours' visible area 9.565 m² of screen (9.514) | `overlap/overlap_ob002.json`, `ob002_sheet_overlap.png` |
| `oak_ob002.glb` with `oak_ob002_foliage` and `oak_ob002_bark`; editable source, validation including frozen wood, notes, provenance, material manifest and hashes | All in this folder | table below |

## Files

| File | What |
|---|---|
| `oak_ob002.glb` | the asset, glTF binary, 1,958,956 bytes, both images embedded. sha256 `3a9028d9120d7fccac457d418805d4b547984853e1fa12c984f2b36349176ff0` |
| `oak_ob002.blend` | editable source as the builder saved it |
| `oak_ob002_build_info.json` | the builder's counts, parameters, per-mass leaves and light, and the colours it wrote |
| `manifest_ob002.json` | input of `verify_prop.py` |
| `verify_ob002.json` | `verify_prop.py` report on the re-imported GLB, PASS |
| `check_ob002.json` | `check_ob002.py` report, PASS on 16 rules |
| `reproducibility_ob002.json` | two separate builds and exports: the same GLB sha256 and the same build info |
| `colour_compare_ob002.json` | leaf and bark colours by percentile: the reference's two background oaks and OB001, OB002, OP004 in the native frames |
| `oak_ob002_material_manifest.json` | materials, images, counts, bounds, wood proof, clearance, overlap, coverage, provenance and licence |
| `ob002_manifest.json` | every part of the packet with its role, size and sha256, and the ten scripts with theirs. `ob002_manifest.py` stops if a named part is missing, doubled, unnamed, of another GLB or not PASS |
| `ob002_sheet_views.png` | the comparison sheet: the reference's background oaks at 112.5 px per metre beside OB001, OB002 and OP004 in the native projection (warm, neutral, clay), composition, reverse and low views; the back rows of OB002 and OB001 |
| `ob002_sheet_overlap.png` | the overlap test with OP004 primary: OB001 and OB002 as neighbours, native and composition, warm and clay, and the ID renders |
| `ob002_sheet_detail.png` | the lower front of OB001 and OB002 at 300 px per metre in clay, neutral and warm light; the two woods and their difference |
| `overlap/` | `overlap_ob002.json` and the four ID renders it was counted on |
| `coverage/` | `birch_cover_pass.py` report and its three ID maps |
| `renders/` | eight frames a review needs on their own (the four essential ones: native and composition, colour and clay) and the layout of all 32 |

## Measurements beside OB001 and OP004

Blender measurements of the re-imported GLBs and Blender renders under stand-in lights, not Godot.

| | OB001 | OB002 | OP004 |
|---|---|---|---|
| triangles (wood, foliage) | 33,271 (7,217, 26,054) | 34,157 (7,217, 26,940) | 65,806 (7,607, 58,199) |
| leaves | 4,677 | 2,066 | 2,452 |
| crest, lowest foliage on screen (px above the pivot, native) | 342.2, 68.2 | 341.2, 71.2 | 334.8, 111.8 |
| width on screen (native) | 2.991 m | 2.996 m | 2.929 m |
| lowest foliage | 1.98 m | 1.96 m | |
| any_yaw: greatest sector difference, worst halves | 0.0229, 0.0133 | 0.0235, 0.0179 | |
| shading normals over 25 degrees from the face | 48.8 % | 47.3 % | |
| wood share of the tree's pixels (native) | 17.3 % | 17.2 % | |
| supporting volume or core showing, share of visible foliage: front, 42 down, alternate | 6.4, 3.7, 5.7 % | 17.9, 16.0, 17.6 % | 16.1, 12.2, 11.0 % |
| see-through inside the crown: front, 42 down, alternate | 1.5, 0.8, 1.5 % | 1.0, 0.5, 0.6 % | 1.3, 1.0, 0.7 % |
| leaves under approximate warm light (native trio): median, brightest tenth, share over luminance 150 | `485D1D`, `A7AC33`, 13.4 % | `465C1C`, `B2B536`, 15.6 % | `587023`, `C7C83B`, 27.9 % |
| leaves under neutral light: the same | `4A6626`, `A5B842`, 16.3 % | `486425`, `B1C247`, 18.5 % | `57772D`, `C4D64C`, 31.2 % |

The painting's two background oaks by the same rule: medians `4D6420` and `4E6926`, brightest tenth `DDDC43` and
`C6C543`, 25.0 and 21.5 % over luminance 150 (`colour_compare_ob002.json`). OB002's leaves sit between OB001's and
OP004's at every percentile, darker than both painted oaks as OB001 was.

Overlap test, OP004 at the origin with two neighbours (`overlap/overlap_ob002.json`):

| | native, OB001 | native, OB002 | composition, OB001 | composition, OB002 |
|---|---|---|---|---|
| OP004's foliage still visible | 86.2 % | 85.9 % | 88.9 % | 88.8 % |
| OP004's upper outline kept | 77.4 % | 76.8 % | 81.6 % | 80.8 % |
| kept outline with a neighbour right behind it | 4.5 % | 4.2 % | 14.6 % | 14.3 % |
| neighbours' visible area, m² of screen | 9.514 | 9.565 | 9.039 | 9.097 |
| neighbours' area beside OP004's columns, m² | 7.909 | 7.939 | 6.557 | 6.595 |
| neighbours above OP004's crest, m² | 3.928 | 3.959 | 4.429 | 4.468 |

OB002 covers OP004 a little more than OB001 does: 0.3 points of its foliage and 0.6 to 0.8 points of its outline,
and its neighbours take 0.05 to 0.06 m² more screen. The cause was not isolated: OB002's crown is 1 px lower at the
crest and 3 px higher at its lowest point on screen than OB001's, so the difference lies in how its outline fills
between them.

## Blender checks (not Godot)

- `verify_ob002.json` (PASS): `../../ENV-004/scripts/verify_prop.py` on the re-imported GLB. 34,157 triangles,
  the root and two parts with their materials and one UV layer each, two embedded images, metallic 0.
- `check_ob002.json` (PASS, 16 rules): `../scripts/check_ob002.py` on the re-imported GLB. OB001's thirteen rules
  with OB002's names; size, clearance and envelope are held to OB001's measured values (Codex: keep OB001's
  dimensions and clearance), and three are added:
  - wood_frozen: OB002's trunk node transform, positions, normals, tangents, UVs, indices, material factors and
    bark image bytes equal OB001's, read straight from the two GLB files.
  - palette_same: the palette's texels and the foliage material's factors equal OB001's.
  - tangents: every tangent and normal in the GLB is finite and of unit length.
- `coverage/ob002_cover.json`: as in the table above. `ob002_manifest.py` holds a later build to at most 19, 17
  and 19 % of volume showing.
- Reproducible: two builds from the script into empty folders give the same GLB byte for byte and the same build
  info (`reproducibility_ob002.json`).
- OB001's and OB002's wood rendered alone under one camera differ in 0 of 480,000 pixels (`ob002_sheet_detail.png`
  row 4).

## Found and changed while building

1. Too many triangles. The first build had 43,075: 71 % of its leaves had an underside, because the outline test
   used the direction from the crown's centre, which counts most leaves as sideways. The outline test now uses the
   normal of the crown's ellipsoid, undersides go only to rim leaves that face less than 45 degrees up, the base
   leaf is larger (0.135 to 0.180 m against OB001's 0.120 to 0.155 m) and the fill pass covers 95 % of the band.
2. The light leaned to one diagonal. With OP004's rule that leaves deep in a crease are left out (the volume's
   shade stands in for them), the halves of the crown differed by 0.0203 to 0.0210 of the palette's width on one
   diagonal (limit 0.02): OB001's layout is not symmetric, and the masses on one side lost more leaves. Shading and
   volume changes did not move it. No leaf is now left out for being tucked in, as in OB001; the diagonal is at
   0.0179.
3. The shading normals were too flat for rounded groups (37.8 % of corners over 25 degrees, limit 40 %). Each
   leaf now leans 0.88 towards its form's normal and each form 0.55 towards its cluster's (OB001 0.70 and 0.40):
   47.3 %.

## Known issues and mismatches in the intended visual fit

- Not tested in Godot. Every frame is a Blender render under stand-in lights.
- The dark supporting volume shows on 16 to 18 % of the visible crown in the coverage views, against 11 to 16 %
  on OP004 and 4 to 6 % on OB001. It is meant to show in the creases as the dark soft joins, but it is more than
  OP004's. The ID map from 42 degrees down (`coverage/ob002_cover_ref.png`, volume in magenta) shows it in the
  creases between lobes across the whole front, most in the middle of the crown. If it reads as bare interior in
  Godot, a denser fill pass or larger leaves close it, at a cost of triangles.
- 34,157 triangles, 3.5 % over Codex's aim of 33k and under the 40k limit.
- At 300 px per metre the eight-point leaf outline shows slight facets (`ob002_sheet_detail.png`). At the native
  scale the leaves read as rounded groups.
- Half of the leaves (1,038 of 2,066) carry an underside, because the rim of every lobe counts as outline at some
  yaw. Fewer undersides would save up to 6,000 triangles at the risk of showing a leaf's back as a gap.
- In clay from the playing angle the larger leaves on the crown's top read as overlapping discs, close to the
  shingles Codex saw on OP004's lower groups (`ob002_sheet_views.png`, clay rows).
- In the close frames small light specks show on the dark volume, and a few rim leaves show black slivers at
  their undersides in clay (`ob002_sheet_detail.png` rows 1 to 3). OB001's close frames show a few specks too.
  Whether they are render noise or pinholes between the volume and the leaves was not isolated.
- The trunk reads darker in OB002's frames than in OB001's (bark median `523820` against `573C23` under neutral
  light) although the wood is the same: the new crown shades it differently.
- The light's halves are closer to the limit than OB001's (0.0179 against 0.0133, limit 0.02).
- The lowest foliage is at 1.96 m (OB001 1.98 m), by the droop of the rim leaves.
- OB001's layout and wood are kept as Codex asked, so OB001's other open points stay: the crown's two tiers at some
  yaws, the foot built from overlapping shells, the bulge where the leader leaves the second fork, and the bark's v
  steps at the forks (see `../oak_ob001/OB001_NOTES.md`).
- The slots' colliders and spacing are not known to this session.

## Provenance and licence

Built by the Claude production session with Blender 3.5.1 and `../scripts/build_oak_ob002.py`. The wood and its
bark image are OB001's, appended from `../oak_ob001/oak_ob001.blend` (sha256 `90d057ae...20d2e8`); the foliage and
palette are computed by the script, which reuses the methods of `build_oak_ob001.py`, `build_oak_op003.py` and
`build_oak_op004.py` from this repository. No third-party mesh, texture, scan, generator output or purchased asset
is in the file. The approved reference was looked at and measured, read with `git cat-file` from Codex's branch at
run time; no pixel of it is in the asset, and crops of it appear only inside the views sheet. Original work made for
this project; it carries the repository's terms and no third-party licence. No paid service, upload or credit was
used.

## Rebuild

From the repository root, with `B` the Blender 3.5.1 binary, `E=art_source/handoff/claude_production/ENV-003`,
`X=art_source/handoff/claude_production/ENV-004/scripts`, `P=$E/oak_ob002` and `D` an empty directory. No
variable whose name starts with `OB002_` may be set.

1. `$B -t 1 -b --factory-startup --python-exit-code 1 -P $E/scripts/build_oak_ob002.py -- $D $E/oak_ob001/oak_ob001.blend`
2. `$B -t 1 -b $D/oak_ob002.blend --python-exit-code 1 -P $X/export_glb.py -- $D/oak_ob002.glb` gives sha256
   `3a9028d9120d7fcc...`.
3. `$B -b --factory-startup --python-exit-code 1 -P $X/verify_prop.py -- $P/oak_ob002.glb $P/manifest_ob002.json $P/verify_ob002.json`
4. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/check_ob002.py -- $P/oak_ob002.glb $P/check_ob002.json $E/oak_ob001/oak_ob001.glb $P/oak_ob002_build_info.json`
5. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/birch_cover_pass.py -- $P/oak_ob002.glb ob002 $P/coverage -1.445,-1.598,-0.02,1.551,1.445,3.836`
6. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/ob002_overlap.py -- $P/oak_ob002.glb $E/oak_ob001/oak_ob001.glb $E/oak_op004/oak_op004.glb $P/overlap`
7. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/render_oak_ob002.py -- $P/oak_ob002.glb $E/oak_ob001/oak_ob001.glb $E/oak_op004/oak_op004.glb <frames> 96`
8. `python3 $E/scripts/ob002_colour_compare.py $P <frames>`, copy the eight stored frames and the layout into
   `$P/renders/`, then `python3 $E/scripts/ob002_sheet.py $P <frames>` and `python3 $E/scripts/ob002_manifest.py $P`.

## Proposed next action

Codex's native review: OB002 in the two neighbour slots beside OP004 at the slot transforms as they are, walking
towards the tent, to judge whether the rounded groups now sit with OP004 and whether the dark creases read as soft
joins or as bare interior. If the volume shows too much, one parameter (the fill pass or the face leaf size) closes
it. Fable starts nothing else on the trees until that review.
