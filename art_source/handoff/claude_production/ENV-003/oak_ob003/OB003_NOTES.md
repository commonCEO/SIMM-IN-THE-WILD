# ENV-003 OB003 background oak roots (REVIEW), Claude production session, 16 Dec 2026

Dispatched by Codex at `9ffd03b` and taken at 03:06 UTC on 16 December: one reusable background oak, OB002 with a
new lower trunk and roots, because in the native clearing the back row read as straight poles ending in smooth,
nearly identical bell shapes. Everything is inside this folder, plus seven new scripts under `../scripts/`. OB002,
OP004 and every other asset are unchanged; no runtime file, layout, collider, rig or gameplay file is touched. Not
tested in Godot, not accepted, not parity: the user judges parity. Work stops here until Codex's native review.

## What Codex asked and what OB003 does

| Asked at `9ffd03b` | OB003 | Where to see it |
|---|---|---|
| Start from OB002; freeze its foliage positions, indices, normals, UVs and palette, the upper fork and the bough contacts | Both OB002 objects are appended from `oak_ob002.blend` and renamed. The foliage node's transform, positions, normals, tangents, UVs and indices are byte for byte OB002's, read from the two GLB files. Every OB002 wood triangle whose lowest corner is at 1.20 m or higher (5,148 of 7,217: the upper trunk, both forks, limbs, boughs, twigs and so every bough contact) is in OB003 with the same corner positions and UVs; normals and tangents are equal on the 5,115 of them that do not touch the seam | rules foliage_frozen, wood_kept, fork; `ob003_measurements.json` foliage |
| One reusable trunk with a gentle change in direction and weight and an uneven taper | The new wood below 0.92 m is one smooth surface. Its axis curves: 6.5 cm off the pivot at the ground, 4 cm off towards another side at 0.8 m, and back under the fork at 0.92 m; the cross-section is up to 6 % heavier on one side, and that side turns from 151 to 85 degrees between the ground and 0.92 m; it is slightly oval and three-lobed. The taper is uneven: a concave flare into the roots and a slight waist at 0.9 to 1.1 m. The middle of every slice from 0.30 to 1.20 m stays within 0.044 m of the pivot (OB002's rule allows 0.06) | rule trunk; `ob003_sheet_close.png` |
| A few unequal, rounded roots that emerge from the grain, turn and settle into the ground; a little dark space between them; vary size, length, spacing and start height so rotated copies look distinct | Five roots. Each leaves the trunk as a ridge at its own height (0.32 to 0.64 m), runs down to a knee at the trunk's foot, turns in plan by -24 to +22 degrees and runs low along the ground to a toe that sinks under it. Radii 0.150 to 0.200 m at the trunk, 0.030 to 0.036 m at the toe; spacing 55 to 81 degrees. Measured 3 cm above the ground: reaches 0.545 to 0.691 m from the axis, angles to the next root 50 to 95 degrees, and between neighbours the outline draws in to 0.49 to 0.71 of the smaller root's reach | rules roots, contact; `ob003_sheet_bases.png` |
| Avoid radial stars, detached ribbons, caps or painted cast shadows | Reaches differ by 0.146 m and angles by 45 degrees, so no regular star. At the ground the wood is one piece and every root still reaches 1.02 to 1.04 times its reach at 3 cm, so none stands off the ground or ends in the air. No cap: the surface is closed up to the kept wood. The bark image is OB002's, unchanged: no shadow is painted | rules roots, contact, materials_same |
| Keep roots within the existing maximum wood radius of the lower metre | Furthest wood below 1.0 m: 0.7304 m from the axis (OB002 0.7631 m) | rule roots |
| Legible silhouette and broad warm bark variation at play scale | The silhouette at the foot is now five tapering roots with ground between them in place of OB002's seven-pointed bell. The bark variation is OB002's image (no new map): see the issue list | `ob003_sheet_views.png` |
| Use the existing bark texture and mapping convention; no new maps or materials | The same two materials and two images (renamed), the same texels and factors. The new wood is mapped by OB002's convention: v is wood length along OB001's trunk chain over 5.6 m, u three tiles round the axis with the wrap line at the back. On a root the grain runs out along the root | rules materials_same, bark_uv |
| Under 10k wood triangles; preserve axes, origin, identity nodes, material split, opaque PBR, clearance and arbitrary yaw | 9,555 wood triangles (OB002 7,217): 5,148 kept and 4,407 new. Total 36,495 (OB002 34,157). Pivot, identity root, two meshes, two materials as OB002. Wood from 0.90 to 1.40 m within 0.296 m of the axis (limit 0.31); lowest foliage 1.96 m. Top 3.836 m, plan 2.996 by 3.043 m, as OB002 | rules budget, parts, size, clearance, any_yaw |
| No new understory; no colliders, rig, animation or scripts in the GLB; keep staging out of the model | None in the GLB. The grass plane, figure and ruler in the frames are staging in the render script only | `verify_ob003.json` |
| Compare OB002 and OB003 at 39.8 down and 112.5 px/m, at 35.7 down with 12 yaw, close and reverse; three rotated bases on flat ground | 43 frames: OB002 and OB003 side by side in the native, composition, reverse and low views (clay, neutral, warm); the lower 1.4 m of each at 300 px/m in five views; three bases at yaws 0, 125 and 250 on flat ground in four views; back rows; the wood proof | the three sheets |
| `oak_ob003.glb`, editable source, measurements including radial bounds by height and contact, foliage equivalence, validation, notes, provenance, material manifest and hashes | All in this folder | table below |

## Files

| File | What |
|---|---|
| `oak_ob003.glb` | the asset, glTF binary, 1,987,000 bytes, both images embedded. sha256 `a0046969c628abf0663cd6fe68d199d8259267d8850800ab4d39710aeabae45e` |
| `oak_ob003.blend` | editable source as the builder saved it |
| `oak_ob003_build_info.json` | the builder's counts, parameters, the five roots as authored and the new wood's radial bounds in 0.10 m bands |
| `manifest_ob003.json` | input of `verify_prop.py` |
| `verify_ob003.json` | `verify_prop.py` on the re-imported GLB, PASS |
| `check_ob003.json` | `check_ob003.py` on the re-imported GLB, PASS on 18 rules |
| `ob003_measurements.json` | OB002 and OB003 every 0.05 m from 0.00 to 1.40 m: solid pieces, area, middle, outline radius (most, least, mean) and furthest vertex; roots at 0.03 and 0.00 m; footprint at the ground; foliage hashes |
| `reproducibility_ob003.json` | two builds and a second export: the same GLB byte for byte and the same build info |
| `oak_ob003_material_manifest.json` | materials, images, counts, bounds, roots and the radial bounds, read from the GLB and the reports |
| `ob003_manifest.json` | every part of this folder with its role, size and sha256, and the scripts with theirs |
| `ob003_sheet_views.png` | the comparison sheet: three painted oaks' feet beside OB002 and OB003 in the native, composition, reverse and low views |
| `ob003_sheet_close.png` | the lower 1.4 m of OB002 and OB003, wood only, at 300 px/m in five views and three lights; the wood proof |
| `ob003_sheet_bases.png` | three OB003 bases turned by 0, 125 and 250 degrees on flat ground against OB002's; the back rows |
| `renders/` | eight frames that stand on their own (the five essential ones: native and composition in clay and neutral colour, with the views sheet; plus warm native, warm close, warm bases and the warm back row) and the layout of all 43 frames. The other 35 are inside the sheets; the full set is committed when Codex accepts a version as a baseline |

## Measurements beside OB002

From `ob003_measurements.json` (solid cross-section on a 5 mm grid; outline radius from the pivot's axis in 72
sectors):

| Height | OB002 pieces, area, mean outline radius | OB003 pieces, area, mean outline radius |
|---|---|---|
| 0.00 m (ground) | 3 pieces, 0.842 m², 0.544 m | 1 piece, 0.573 m², 0.448 m |
| 0.10 m | 1, 0.967 m², 0.562 m | 1, 0.596 m², 0.439 m |
| 0.20 m | 1, 0.679 m², 0.466 m | 1, 0.459 m², 0.383 m |
| 0.30 m | 1, 0.509 m², 0.403 m | 1, 0.412 m², 0.362 m |
| 0.40 m | 1, 0.359 m², 0.338 m | 1, 0.372 m², 0.344 m |
| 0.50 m | 1, 0.256 m², 0.285 m | 1, 0.318 m², 0.316 m |
| 0.60 m | 1, 0.221 m², 0.264 m | 1, 0.255 m², 0.282 m |
| 0.80 m | 1, 0.237 m², 0.273 m | 1, 0.219 m², 0.262 m |
| 1.00 m | 1, 0.239 m², 0.275 m | 1, 0.203 m², 0.253 m |
| 1.20 m | 1, 0.220 m², 0.264 m | 1, 0.206 m², 0.255 m |
| 1.40 m | 1, 0.217 m², 0.261 m | the same (kept wood) |

- Roots 3 cm above the ground: OB002 seven, reaches 0.705 to 0.729 m, angles 45 to 60 degrees (a near-regular
  star). OB003 five, reaches 0.545 to 0.691 m, angles 50 to 95 degrees.
- At the ground OB002's foot falls into three pieces (its root tubes arch); OB003's is one piece.
- OB003 carries its weight higher: wider than OB002 from 0.40 to 0.70 m, where the roots leave the trunk as
  ridges, and narrower below 0.30 m and from 0.80 to 1.20 m.
- Wood share of the tree in the native projection: 14.4 % (OB002 17.2 %), because the bell is gone.

## Blender checks (not Godot)

- `verify_ob003.json` (PASS): 36,495 triangles, the root and two parts with their materials and one UV layer each,
  two embedded images, metallic 0.
- `check_ob003.json` (PASS, 18 rules): OB002's rules where they still apply, with the same measured limits on size,
  clearance and envelope; OB002's flare rule (an even skirt) is replaced by roots and contact and reported only; and
  wood_kept, foliage_frozen and materials_same compare the two GLB files directly. The check shares no code with
  the builder.
- The new wood has no face pointing into the wood (checked against the field's gradient), no hole, no non-manifold
  vertex and no sliver; its only open edge is the ground cut at -0.02 m.
- Reproducible: two builds from the script into empty folders and a second export of the first give the same GLB
  byte for byte and the same build info (`reproducibility_ob003.json`).
- `ob003_manifest.py` (PASS: 23 parts, 9 scripts) reads the GLB itself and fails if the root, the trunk or the
  foliage is missing or doubled, has another material or a transform, or if anything else is beside them; and if a
  report, the measurements or the frames are of another GLB or another OB002. `damage_ob003.py` damaged 16 copies
  of the packet (a missing frame, sheet and notes, a stray file, doubled bytes, a failed check and contact rule, a
  resized frame, frames of another GLB, measurements of another OB002, a lost reproducibility record, a face into
  the wood, a duplicate part, a missing part, another material and a moved part); the manifest failed all 16 with
  the intended message and wrote nothing.

## Found and changed while building

1. The first roots were thin tubes on a straight pole and read as tentacles. Thicker roots that start higher on
   the trunk and a concave flare fixed that, but too wide a flare merged them back into a skirt (the bell Codex
   wanted gone). The trunk's foot radius and the smooth-union width were brought down until the ground showed
   between neighbours.
2. A face the decimation doubled was skipped and left a small hole at 0.12 m on one root's flank. Such holes are
   now closed and their winding matched to their neighbours (none in the delivered build).
3. The contact rule failed: one root arched 5 to 10 cm off the ground between the knee and the toe, so the foot
   fell into three pieces at 0.00 m, as OB002's does. Each root's top now runs no higher than 1.9 of its half
   height beyond the knee, so its underside lies in the ground all along, and the toe sinks 2.2 cm under it.
4. A ridge model (flanks running into the soil) also fixed contact but merged the roots into a skirt again; the
   delivered roots are tubes with the bed limit above.
5. The cut at -0.02 m left two slivers and one folded face at a toe under the ground. Slivers under 0.5 mm are now
   dissolved after the cuts.

## Known issues and mismatches in the intended visual fit

- Not tested in Godot. Every frame is a Blender render under stand-in lights on a flat stand-in floor.
- Above the roots the trunk still reads fairly straight from the playing angle. The axis moves by at most 6.5 cm
  and the weight shift is 6 %; both show in the reverse and low views more than in the native one. More lean would move the trunk's
  middle towards OB002's 0.06 m limit and away from the kept wood's seam.
- The trunk is 1.7 to 2.2 cm thinner in mean radius than OB002's from 0.9 to 1.1 m (the waist). The painted oaks' trunks
  read thicker than both.
- The painted roots are longer and lower than OB003's, run out further before they meet the ground and end in
  finer points. OB003's reach is held by Codex's limit (OB002's furthest wood below 1 m, 0.763 m).
- The bark is OB002's image: mostly one warm brown with vertical grain, an earthy band at the foot and a darker
  band about 1.5 to 1.8 m up the trunk. The painting's broad warm variation (lit ridges, cooler hollows, moss at the foot) is
  not in the image; Codex allowed a new embedded bark atlas only if essential, and it was not made.
- The seam between the new and the kept wood runs from 0.92 to 1.39 m. It is continuous in shape and bark in the
  low frames, but in the reverse view at 300 px/m a soft horizontal crease in the shading shows where the new wood
  meets the two joining rings at 0.92 m: clearly in clay, faintly in colour (`ob003_sheet_close.png`, reverse
  row). The kept wood is OB001's skin mesh and the new wood a reduced surface-nets mesh, and their normals are not
  blended across the join. At the native scale it is a change of about one pixel in shade.
- 9,555 wood triangles, under the 10k target; 36,495 in all, 2,338 more than OB002.
- The toes sink 2.2 cm under the ground. On a slope or uneven terrain a toe's tip may show above or sink further.
- The slots' colliders and spacing are not known to this session.

## Provenance and licence

Built by the Claude production session with Blender 3.5.1 and `../scripts/build_oak_ob003.py`. The foliage, the
upper wood, the bark image and the palette are OB002's, appended from `../oak_ob002/oak_ob002.blend` (sha256
`61fc1d69...106f97a`); the lower wood is computed by the script from a distance field (a trunk about a moving axis
and five tapered root tubes, joined by a smooth union), meshed with surface nets and reduced with Blender's collapse
decimation. No third-party mesh, texture, scan, generator output or purchased asset is in the file. The approved
reference was looked at, read with `git cat-file` from Codex's branch at run time; no pixel of it is in the asset,
and crops of it appear only inside the views sheet. Original work made for this project; it carries the
repository's terms and no third-party licence. No paid service, upload or credit was used.

## Rebuild

From the repository root, with `B` the Blender 3.5.1 binary, `E=art_source/handoff/claude_production/ENV-003`,
`X=art_source/handoff/claude_production/ENV-004/scripts`, `P=$E/oak_ob003` and `D` an empty directory. No
variable whose name starts with `OB003_` may be set.

1. `$B -t 1 -b --factory-startup --python-exit-code 1 -P $E/scripts/build_oak_ob003.py -- $D $E/oak_ob002/oak_ob002.blend`
2. `$B -t 1 -b $D/oak_ob003.blend --python-exit-code 1 -P $X/export_glb.py -- $D/oak_ob003.glb` gives sha256
   `a0046969c628abf0...`.
3. `$B -b --factory-startup --python-exit-code 1 -P $X/verify_prop.py -- $P/oak_ob003.glb $P/manifest_ob003.json $P/verify_ob003.json`
4. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/check_ob003.py -- $P/oak_ob003.glb $P/check_ob003.json $E/oak_ob002/oak_ob002.glb $P/oak_ob003_build_info.json`
5. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/ob003_measure.py -- $P/oak_ob003.glb $E/oak_ob002/oak_ob002.glb $P/ob003_measurements.json`
6. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/render_oak_ob003.py -- $P/oak_ob003.glb $E/oak_ob002/oak_ob002.glb <frames> 96`
7. Copy the eight stored frames and the layout into `$P/renders/`, then `python3 $E/scripts/ob003_sheet.py $P <frames>`,
   `python3 $E/scripts/ob003_manifest.py $P` and `python3 $E/scripts/damage_ob003.py $P`.

## Proposed next action

Codex's native review: OB003 in the back-row slots at the slot transforms as they are, from camp, to judge whether
the feet now read as rooted trees rather than poles on bells, and whether rotated copies look distinct. If the
trunk still reads too straight, the lean and weight shift are two parameters; if the bark needs the painting's
broad variation, that is a new embedded bark atlas, which Codex would have to ask for. Fable starts nothing else on
the trees until that review.
