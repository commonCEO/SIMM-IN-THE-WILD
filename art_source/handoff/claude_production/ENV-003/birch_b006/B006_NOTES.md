# ENV-003 B006 twin birch foliage (REVIEW), Claude production session, 15 Dec 2026

Dispatched by Codex at `dbbb3d6` and taken at 17:06 UTC on 15 December: the B005 primary twin birch with only its
foliage changed, towards the birch at the lower right of the approved clearing art. Everything is inside this folder,
plus seven new scripts under `../scripts/`. B005, the 13 B004 background birches and every other asset are
unchanged; no runtime file, layout, collider, rig or gameplay file is touched. Not tested in Godot, not accepted, not
parity: the user judges parity. Work stops here until Codex's native review.

## What Codex asked and what B006 does

| Asked at `dbbb3d6` | B006 | Where to see it |
|---|---|---|
| B005 shows small isolated yellow balls at the ends of bare poles; aim for two uneven soft cascades | 16 named groups in two cascades, each with 1 to 3 smaller bumps (26 in all) and 4 to 6 soft puffs on its upper side, so no two outlines repeat. Left cascade from 2.63 to 1.33 m high, right from 2.91 to 1.57 m. In 0.05 m cells the foliage forms 2 masses, the largest holding 98 % of the cells; B005's forms 8, the largest holding 35 % | `b006_sheet_views.png`; `check_b006.json` reported `foliage_masses_0_05_m_cells` |
| The big central opening and the even spacing between lobes distract at the comparison angle | Open background inside the upper crown, from the top to 55 % of the height: 0.234 m² at the composition angle (B005 0.413 m²), 0.159 m² at the native angle (B005 0.399 m²) | `stem_gap/`, `b006_sheet_cover.png` |
| Carry foliage inward over the upper fork in loose overlapping sprays; keep both pale stems, small interior windows and the lower fork legible | Two inner groups sit over the fork, `l_inner` and `r_inner`, with the longest tassels (0.56 m). Stems seen between 20 and 60 % of the height, native: 0.215 and 0.287 m² (B005 0.205 and 0.277). Enclosed windows, native: 19, together 0.345 m², the largest 0.119 m² (B005 8, 0.423 and 0.256). Wood share of the tree's pixels from 20 to 40 % of the height: 50 % native (B005 46 %) | `stem_gap/stem_gap_b006.json`, `wood_clay_*` frames |
| Break the outer edge with tapered drooping leaf groups | 240 tassels hang from the rims in bunches of 2.5 on average, a quarter of the bunch places left empty. A tassel's leaves step down 0.32 of a leaf length, alternate to either side, end 40 % smaller and 0.20 of the light darker. Tassels are 0.15 to 0.56 m long by group. The three front branch ends carry weeping bunches (`l_low`, `mid`, `r_low`) | build info `group_list`; `detail_*` frames |
| Keep birch leaves lighter and narrower than oak | 6,058 leaves (B005 2,373), 0.078 to 0.104 m long and 0.58 to 0.68 as wide as long (B005 0.092 to 0.120 m and 0.92 to 1.05; OB002's oak leaves 0.135 to 0.180 m). A pointed diamond of 6 triangles | `b006_sheet_detail.png` |
| Let the underside cool into olive green | One palette with stops from `2B3812` to `F2EA62` (texels `283411` to `FCF162`). The lower half of every group, the cores, the lower ends of the tassels and every leaf's underside (2.2 columns under its top) fall in the olive columns | `b006_sheet_cover.png` palette row; `colour_compare_b006.json` |
| Avoid solid yellow, identical pompons or a dense curtain | Under neutral light 24.1 % of B006's leaf pixels are over luminance 150, against 23.3 % in the reference's birch and 6.9 % on B005. Background shows through 5.0 to 5.6 % of the crown region in the three coverage views (B005 1.7 to 2.8 %). The groups still read as rounded from some angles, see the issue list | `coverage/`, issue list |
| Freeze B005's indexed wood attributes, bark image and material, roots, identity transforms, pivot, slot and clearance | The trunk object is B005's, appended from `birch_b005.blend` and renamed. Its transform, every vertex attribute, the triangle indices, the material and the bark image are byte for byte B005's, read from the two GLB files. Identity transforms; the pivot on the ground midway between the two feet, as B005's. The lowest leaf hangs 0.07 m lower than B005's, see the issue list | rule `wood_frozen`, `parts`; `b006_sheet_detail.png` wood row |
| Two single-surface meshes, `birch_bark` and `birch_foliage`; opacity and day and night compatibility | `ENV003_Birch_B006_Trunk` with `birch_bark` and `ENV003_Birch_B006_Foliage` with `birch_foliage`. The foliage material's factors equal B005's: opaque, roughness 0.72, metallic 0, no emission, single-sided. A 16 by 8 palette image; the light painted into it follows height only, with no compass term | rule `material` |
| Stay close to B005's dimensions, under 50k triangles | 2.331 by 1.600 by 2.992 m (B005 2.448 by 1.884 by 2.961): width 0.952 and height 1.011 of B005's, inside B005's bounds grown by 0.05 m. 48,249 triangles (B005 38,365) | rules `near_b005`, `budget` |
| Compare B005 and B006 at 112.5 px/m, 39.8 degrees down and at 35.7 degrees down with 12 degrees yaw, plus reverse, side, clay and detail | 26 frames under the OB002 packet's lights: 12 pair frames at 112.5 px/m (native, composition, reverse, side, low; clay, neutral, warm), 8 single frames at the reference's 212 px/m, 4 detail frames of the upper fork at 300 px/m and 2 of the wood alone | the three sheets |
| Show visible stem and gap coverage, crown silhouette and palette against the reference | `b006_stem_gap.py` counts stems, windows, open crown and top dip in ID renders; `birch_cover_pass.py` counts core and see-through; `b006_colour_compare.py` compares leaf colours with four windows of the reference's lower right birch | `b006_sheet_cover.png`, `b006_sheet_views.png` |
| `birch_b006.glb`, editable source, validation including frozen wood, notes, provenance, material manifest and hashes | All in this folder | table below |

## Units, pivot and axes

- Metres at scale 1, as B005.
- glTF +Y up. The front faces Godot +Z (Blender -Y). The two feet stand side by side along X.
- Root `ENV003_Birch_B006` is an identity empty at the origin with two mesh children,
  `ENV003_Birch_B006_Trunk` (material `birch_bark`) and `ENV003_Birch_B006_Foliage` (material `birch_foliage`).
- The pivot is on the ground midway between the two feet, at X -0.136 m and +0.136 m, as B005's.
- Bounds in Godot axes: X -1.103 to +1.228 m, Y -0.020 to +2.972 m, Z -1.182 to +0.418 m (B005: X -1.154 to
  +1.295, Y -0.020 to +2.941, Z -1.324 to +0.559).
- No camera, light, collider, rig, action or script is in the file. Nothing is animated, so there is no rig to
  preserve and `verify_candidate.py` does not apply.

## Files

| File | What |
|---|---|
| `birch_b006.glb` | the asset, glTF binary, 3,536,896 bytes, both images embedded. sha256 `9a061abb7725d771e2c3619f9bea4ef1920b79dcc3eeac3250ea0da19ed50069` |
| `birch_b006.blend` | editable source as the builder saved it |
| `birch_b006_build_info.json` | the builder's counts, parameters, the 42 groups with their tassels and puffs, and the palette it wrote |
| `manifest_b006.json` | input of `verify_prop.py` |
| `verify_b006.json` | `verify_prop.py` report on the re-imported GLB, PASS |
| `check_b006.json` | `check_b006.py` report, PASS on 10 rules |
| `reproducibility_b006.json` | two separate builds and exports: the same GLB sha256 and the same build info |
| `colour_compare_b006.json` | leaf colours by percentile: four windows of the reference's lower right birch, and B005 and B006 in the single frames under neutral and warm light |
| `birch_b006_material_manifest.json` | materials, images, counts, bounds, wood proof, provenance and licence |
| `b006_manifest.json` | every part of the packet with its role, size and sha256, and the scripts with theirs. `b006_manifest.py` stops if a named part is missing, doubled, unnamed, of another GLB or not PASS; it failed six damaged copies of the packet (missing frame, unnamed file, doubled bytes, a check not PASS, a frame of the wrong size, a broken reproducibility record) on the intended rule |
| `b006_sheet_views.png` | the comparison sheet: the reference's lower right birch beside B005 and B006 at the composition angle, then the pair frames in every view and light |
| `b006_sheet_detail.png` | the upper fork of B005 and B006 at 300 px/m in neutral and warm light; both from behind at 212 px/m; the two woods alone and their difference |
| `b006_sheet_cover.png` | the stem and gap maps, the coverage maps, leaf colour swatches beside the reference's and the palette read from the GLB |
| `stem_gap/` | `stem_gap_b006.json` and the four ID renders it was counted on |
| `coverage/` | `birch_cover_pass.py` report and its three ID maps |
| `renders/` | eight frames a review needs on their own (native and composition, colour and clay among them) and the layout of all 26 |

## Measurements beside B005

Blender measurements of the re-imported GLBs and Blender renders under stand-in lights, not Godot.

| | B005 | B006 |
|---|---|---|
| triangles (wood, foliage) | 38,365 (6,714, 31,651) | 48,249 (6,714, 41,535) |
| leaves | 2,373 | 6,058 (sprays 2,131, fill 1,248, tassels 2,679) |
| size (x, depth, height) | 2.448, 1.884, 2.961 m | 2.331, 1.600, 2.992 m |
| lowest foliage | 1.073 m | 1.003 m |
| foliage masses in 0.05 m cells, largest share | 8, 35 % | 2, 98 % |
| open upper crown, native and composition | 0.399, 0.413 m² | 0.159, 0.234 m² |
| enclosed windows, native: count, total, largest | 8, 0.423, 0.256 m² | 19, 0.345, 0.119 m² |
| enclosed windows, composition: count, total, largest | 10, 0.245, 0.092 m² | 10, 0.240, 0.109 m² |
| dip in the top outline, native and composition | 0.146, 0.104 m | 0.038, 0.127 m |
| stems seen from 20 to 60 % of the height, left and right, composition | 0.206, 0.277 m² | 0.202, 0.278 m² |
| wood share of the tree's pixels, native and composition | 28.1, 29.0 % | 25.4, 25.4 % |
| wood share from 60 to 80 % of the height, native and composition | 18.3, 20.0 % | 7.3, 8.0 % |
| core showing, share of visible foliage: front, 42 down, alternate | 3.6, 3.7, 3.3 % | 18.3, 11.1, 13.8 % |
| see-through inside the crown: front, 42 down, alternate | 2.4, 1.7, 2.8 % | 5.0, 5.6, 5.4 % |
| leaves under neutral light, composition at 212 px/m: median, brightest tenth, share over luminance 150 | `525114`, `97902D`, 6.9 % | `686920`, `D2CE48`, 24.1 % |
| the same under approximate warm light | `46450F`, `5F5B16`, 0.0 % | `5A5719`, `75701F`, 0.1 % |
| leaves under neutral light: darkest twentieth, mean red over green | `282B08`, 1.012 | `2F3310`, 0.999 |

The reference's lower right birch by the same rule, its four windows together: median `777E1C`, brightest tenth
`BCB52C`, 23.3 % over luminance 150, darkest twentieth `313E12`, red over green 0.971 (`colour_compare_b006.json`).
B006's median lies between B005's and the reference's, its share of bright leaves is 0.8 points over the
reference's, its brightest tenth is paler and its leaves a little warmer. Under the stand-in warm light both trees
render dark, so the warm rows compare the two trees with each other only.

## Blender checks (not Godot)

- `verify_b006.json` (PASS): `../../ENV-004/scripts/verify_prop.py` on the re-imported GLB. 48,249 triangles, the
  root and two parts with their materials and one UV layer each, two embedded images, metallic 0.
- `check_b006.json` (PASS, 10 rules): `../scripts/check_b006.py` on the re-imported GLB.
  - parts: one root `ENV003_Birch_B006` with the two meshes, each with its one material, all transforms identity.
  - budget: under 50,000 triangles.
  - size, near_b005: width and height within 5 % of B005's, inside B005's bounds grown by 0.05 m; depth reported.
  - twin: two separate stems with air between them in all 16 slices from 0.25 to 1.00 m, the right one at least
    1.22 times as wide as the left.
  - bark_uv: B005's bark mapping rules.
  - wood_frozen: B006's trunk node transform, positions, normals, tangents, UVs, indices, material and bark image
    equal B005's, read straight from the two GLB files.
  - material: the foliage material's factors equal B005's, opaque, no emission, metallic 0, single-sided; the
    palette's texels equal the colours the builder wrote, worst difference 0.
  - tangents: every tangent and normal in the GLB is finite and of unit length.
  - wood_seen: the wood's share of the tree's pixels, how high it shows and how much shows above the lowest leaf,
    at the native angle and at the composition angle at 212 px/m, held to B005's limits.
- `coverage/b006_cover.json` and `stem_gap/stem_gap_b006.json`: as in the table above.
- Reproducible: two builds from the script into empty folders give the same GLB byte for byte and the same build
  info (`reproducibility_b006.json`).
- B005's and B006's wood rendered alone under one camera differ in 0 of 480,000 pixels (`b006_sheet_detail.png`,
  wood row).

## Found and changed while building

1. A twig end outside the crown. B005's twig 10 ends at (-0.47, -0.25, 1.38), which fell outside every group of the
   first layout. `l_low` was moved and resized; every wood end now lies inside a group at 0.85 of its radius or less,
   and every tip is at most 0.007 m from foliage (build info `wood_ends_inside_crown`, `wood_tip_gap_m`).
2. Over budget. The first build had about 55,000 triangles with B005's 10-triangle leaf. The leaf is now a 6-triangle
   diamond and the outer edge is made of tassels, which need fewer leaves than a full outer shell.
3. Dark specks on the crown's top: tassels from the top bumps lay on the neighbouring groups. A tassel is now left
   out when its start lies inside another group or when it would lie on one, and the cores sit at 0.84 of each
   group's size.
4. Groups that read as pompons in trial 7. The sprays now reach 1.70 radians from a group's top (1.60 on the three
   front bunches) and the tassels start between 1.20 and 1.75 radians at 1.5 times the earlier density.
5. A palette too pale and warm beside the reference. It was moved greener and less blue, and the light above a group's
   middle lowered to 0.42 of the palette's width.
6. Black tassels in the first full render. A leaf's underside used the top's shading normal, which points away from
   the camera when a rim tassel is seen from behind, and Blender renders that black: 85 near-black pixels on B006's
   half of the composition pair frame and 43 on the native one. The underside now has its own corners with a normal
   leant at least to 0.15 cosine towards its own side, and the top the same towards its side. In the delivered
   renders at 96 samples no pixel on B006's half of either frame is near black. The GLB has the same number of
   triangles and two fewer vertices, because the underside's UVs already split its corners.

## Known issues and mismatches in the intended visual fit

- Not tested in Godot. Every frame is a Blender render under stand-in lights.
- The groups still read as rounded balls from some angles, and the three front bunches look somewhat like bells in
  the composition frames (`b006_sheet_views.png`).
- The core shows on 11 to 18 % of the visible foliage in the coverage views, against 3 to 4 % on B005. It is dark
  olive and meant to read as the shade between groups; if it reads as bare interior in Godot, more fill leaves close
  it at a cost of triangles, and 1,750 are left under the cap.
- More background shows through the crown: 5.0 to 5.6 % of the crown region against 1.7 to 2.8 % on B005. These are
  the gaps between tassels.
- At the composition angle the largest enclosed window is 0.109 m² against B005's 0.092 m², and the dip in the top
  outline is deeper (0.127 against 0.104 m), while the open upper crown fell from 0.413 to 0.234 m².
- Depth is 0.85 of B005's (1.600 against 1.884 m). Width and height are within 5 %.
- The lowest leaf hangs at 1.003 m, 0.07 m lower than B005's 1.073 m, by the tassels of the front bunches. The wood,
  and so the trunk clearance, is B005's. If the crown's clearance must stay at B005's height, raising the builder's
  floor `Z_FLOOR` from 1.05 to about 1.12 m shortens those tassels; not done in this packet.
- Beside the reference crop (`b006_sheet_views.png`, top row) B006's tassels are longer and darker than the painting's
  hanging leaves, which are short and mostly inside the lit crown. Codex asked for tapered drooping groups; their
  length is for the native review.
- The highlights are paler than the reference's (brightest tenth `D2CE48` against `BCB52C`), the leaves a little
  warmer (red over green 0.999 against 0.971) and the darkest leaves less green (`2F3310` against `313E12`).
- Under the stand-in warm light, OB002's rig built from Codex's native light facts, both trees render dark: B006's
  median `5A5719`, B005's `46450F`. How this reads in Godot is for the native review.
- Up close a tassel's alternating leaves can read as a ladder (`b006_sheet_detail.png`).
- 48,249 triangles, 1,750 under the cap of 49,999. The GLB is 3.5 MB against B005's 2.1 MB.
- Rim leaves seen edge on still render darker than their neighbours, though none is near black in the pair frames.
- Leaf counts and the tassels' places come from seed 5. Another seed gives a different but similar tree.

## Provenance and licence

Built by the Claude production session with Blender 3.5.1 and `../scripts/build_birch_b006.py`. The wood and its
bark image are B005's, appended from `../birch_b005/birch_b005.blend`; the foliage and palette are computed by the
script, which reuses the skeleton code of `build_birch_b005.py` from this repository unchanged. No third-party mesh,
texture, scan, generator output or purchased asset is in the file. The approved reference was looked at and
measured, read with `git cat-file` from Codex's branch at run time; no pixel of it is in the asset, and crops of it
appear only inside the views and cover sheets. Original work made for this project; it carries the repository's
terms and no third-party licence. No paid service, upload or credit was used.

## Rebuild

From the repository root, with `B` the Blender 3.5.1 binary, `E=art_source/handoff/claude_production/ENV-003`,
`X=art_source/handoff/claude_production/ENV-004/scripts`, `P=$E/birch_b006` and `D` an empty directory. No
variable whose name starts with `B006_` may be set: the builder reads its trial parameters from such variables.

1. `$B -t 1 -b --factory-startup --python-exit-code 1 -P $E/scripts/build_birch_b006.py -- $D $E/birch_b005/birch_b005.blend`
2. `$B -t 1 -b $D/birch_b006.blend --python-exit-code 1 -P $X/export_glb.py -- $D/birch_b006.glb` gives sha256
   `9a061abb7725d771...`.
3. `$B -b --factory-startup --python-exit-code 1 -P $X/verify_prop.py -- $P/birch_b006.glb $P/manifest_b006.json $P/verify_b006.json`
4. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/check_b006.py -- $P/birch_b006.glb $P/check_b006.json $E/birch_b005/birch_b005.glb $P/birch_b006_build_info.json`
5. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/birch_cover_pass.py -- $P/birch_b006.glb b006 $P/coverage -1.154,-0.559,-0.02,1.295,1.324,2.941`
6. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/b006_stem_gap.py -- $P/birch_b006.glb $E/birch_b005/birch_b005.glb $P/stem_gap`
7. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/render_birch_b006.py -- $P/birch_b006.glb $E/birch_b005/birch_b005.glb <frames> 96`
8. `python3 $E/scripts/b006_colour_compare.py $P <frames>`, `python3 $E/scripts/b006_sheet.py $P <frames> $E/birch_b005`,
   copy the eight stored frames and the layout into `$P/renders/`, then `python3 $E/scripts/b006_manifest.py $P`.

## Proposed next action

Codex's native review: B006 in B005's slot at the clearing camera, to judge whether the two cascades and the tassels
read as the painting's birch, whether the dark core reads as shade or as bare interior, and whether the front bunches
read as bells. If the core shows too much, the fill pass closes it within the triangle cap; if the groups still read
as balls, the next step is fewer puffs and longer tassels on the crown groups. Fable starts nothing else on the trees
until that review.
