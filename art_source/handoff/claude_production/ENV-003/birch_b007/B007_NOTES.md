# ENV-003 B007 twin birch leaf tips (REVIEW), Claude production session, 15 Dec 2026

Dispatched by Codex at `ceff052` and taken at 19:06 UTC on 15 December: B006 with new leaf tips, crests and puffs
and the three low bunches tied to their branches. Everything is inside this folder, plus eight new scripts under
`../scripts/`. B005, B006, the 13 B004 background birches and every other asset are unchanged; no runtime file,
layout, collider, rig, schedule or gameplay file is touched. Not tested in Godot, not accepted, not parity: the user
judges parity. Work stops here until Codex's native review.

## What Codex asked and what B007 does

| Asked at `ceff052` | B007 | Where to see it |
|---|---|---|
| Preserve B005/B006 indexed wood, bark image and material, B006 palette and settings, identity transforms, pivot, slot and the two single-surface mesh split | The trunk object is B005's, appended from `birch_b005.blend` as in B006. Its transform, every vertex attribute, the triangle indices, the material and the bark image are byte for byte B006's, read from the two GLB files. The foliage material's factors equal B006's, and the palette image is B006's: the same PNG bytes (sha256 `d815e218...`), every texel equal. Identity transforms, B006's pivot. Every leaf stays inside B006's plan bounds grown by 0.04 m | rules `wood_frozen`, `material`, `parts`, `near_b006`; `b007_sheet_detail.png` wood row |
| Keep upper crown overlap and both pale stems | B006's 16 named groups and their places, with these changes: `l_outer` 0.12 m further in and 0.02 m smaller, `l_back` 0.04 m further in (both for the herb's limit), `l_side` 0.04 m higher and 0.02 m taller, and the three low bunches 0.01 to 0.02 m larger. Stems seen from 20 to 60 % of the height, composition: 0.196 and 0.267 m² (B006 0.202 and 0.278). The open upper crown grew, see the issue list | `stem_gap/stem_gap_b007.json` |
| Short, staggered, tapering sprays nestling inside the silhouette; shorten free-hanging tassels, vary their angles and spacing, break the long parallel ladders | B006's 240 tassels (2,679 leaves, 0.15 to 0.56 m per group) are replaced by 266 tips of 4 to 10 leaves (1,736 leaves). A group's tip length is 0.20 to 0.35 m (0.53 m on the two inner groups over the fork), each tip 0.40 to 1.30 of it, a tip from a group's underside up to half as long. Tips leave between 57 and 132 degrees from a group's top, start outward and 35 to 80 degrees down, bend towards straight down and stop where they meet a lower group. Their leaves sit round the stem in a spiral. Tip reach: median 0.186 m, 90th percentile 0.289 m, longest 0.346 m. Free leaves' axes from vertical: median 47 degrees (B006 24), 3.1 % under 20 degrees (B006 30.2 %). Leaves in one column (the ladder test): 65 % of the free leaves (B006 88 %). Joined chains of free leaves: 90th percentile 0.239 m tall (B006 0.412 m) | `flow_b007.json`; `detail_*` frames |
| Reconnect the low bunches visually to branches | Each bunch has two or three puffs and the same tips. Short hanging tips of 3 to 5 leaves run every 0.035 to 0.06 m along the twig and branch that carry `l_low` and `r_low`, and along `mid`'s branch to the left trunk, where that wood lies outside the groups (20 tips, 87 leaves). The smallest hop between leaves that joins each bunch to the crown's top leaf: `l_low` 0.06 m (B006 0.08), `r_low` 0.06 m (B006 0.25), `mid` 0.20 m (B006 0.12) | `flow_b007.json` `bunches`; `pair_*` frames |
| No exposed twig ends | All 22 trunk, branch and twig ends lie inside a group at 0.85 of its radius or less. Projected into the ID renders at 212 px/m, every end's pixel shows foliage in the native and the composition view, for B006 and B007 alike | `stem_gap/stem_gap_b007.json` `wood_ends` |
| Avoid a continuous skirt | Tip places along each rim are grouped in bunches of 1 to 3, with 28 % of the places left empty, and the tips differ in length and angle. The height profile shows no empty 0.1 m band in either cascade | `flow_b007.json` `profile` |
| Spend freed triangles softening bare dark undersides and breaking the two smooth domes with asymmetrical overlapping tips | Undersides: tips from each group's underside, shorter than its rim tips. Domes: 54 crest tips (266 leaves) stand out of `l_crown`, `r_crown` and their puffs and arch over, more on one side of each dome. Every group has 6 to 8 puffs (B006 4 to 6), higher and narrower, with dips between them; the shading normal follows the puffed surface and a puff's crown is lit 0.18 more than the dip beside it. Core showing on visible foliage: 18.6, 8.8 and 13.6 % in the three coverage views (B006 18.3, 11.1, 13.8) | `b007_sheet_views.png`, `coverage/` |
| Leave small gaps in the fork | Enclosed windows, native: 25, together 0.244 m², the largest 0.081 m² (B006 19, 0.345, 0.119). Composition: 27, 0.259, largest 0.094 m² (B006 10, 0.240, 0.109) | `stem_gap/`, `b007_sheet_cover.png` |
| Foliage minimum height at least 1.08 m; far left edge near X -0.95 m at the herb's screen height (1.6 to 1.95 m above the pivot at 39.8 degrees down) | No leaf corner may lie under 1.085 m, or left of X -0.95 m where its native screen height is 1.6 to 1.95 m; a leaf that would is left out (14 leaves) and the cores are held to the same limits. Measured from the GLB: lowest foliage 1.144 m (B006 1.003), left edge at the herb's height -0.943 m (B006 -1.073) | rule `limits`; `flow_b007.json` `clearance` |
| Keep total under 50k triangles | 43,917 (B006 48,249): wood 6,714, foliage 37,203 | rule `budget` |
| Compare B006 and B007 at 112.5 px/m, 39.8 degrees down and at 35.7 degrees down with 12 degrees yaw, plus reverse, side, clay and detail | 26 frames under the OB002 packet's lights: 12 pair frames at 112.5 px/m (native, composition, reverse, side, low; clay, neutral, warm), 8 single frames at the reference's 212 px/m, 4 detail frames at 300 px/m and 2 of the wood alone | the three sheets |
| Report silhouette coverage, stem visibility, tip clearance and leaf group flow | Silhouette and stems: `b007_stem_gap.py` and `birch_cover_pass.py`. Tip clearance and leaf group flow: `b007_flow.py`, read straight from the two GLB files | `stem_gap/`, `coverage/`, `flow_b007.json` |
| `birch_b007.glb`, editable source, validation including frozen wood, notes, provenance, material manifest and hashes | All in this folder | table below |

## Units, pivot and axes

- Metres at scale 1, as B006.
- glTF +Y up. The front faces Godot +Z (Blender -Y). The two feet stand side by side along X.
- Root `ENV003_Birch_B007` is an identity empty at the origin with two mesh children,
  `ENV003_Birch_B007_Trunk` (material `birch_bark`) and `ENV003_Birch_B007_Foliage` (material `birch_foliage`).
- The pivot is on the ground midway between the two feet, at X -0.136 m and +0.136 m, as B006's.
- Bounds in Godot axes: X -1.143 to +1.266 m, Y -0.020 to +3.011 m, Z -1.186 to +0.457 m (B006: X -1.103 to
  +1.228, Y -0.020 to +2.972, Z -1.182 to +0.418).
- No camera, light, collider, rig, action or script is in the file. Nothing is animated, so there is no rig to
  preserve and `verify_candidate.py` does not apply.

## Files

| File | What |
|---|---|
| `birch_b007.glb` | the asset, glTF binary, 3,236,728 bytes, both images embedded. sha256 `9c7da9246541326f3156fe6e6e0f7186209d59a7224b8afefefcc5bb59a4927e` |
| `birch_b007.blend` | editable source as the builder saved it |
| `birch_b007_build_info.json` | the builder's counts, parameters, the 42 groups with their tips and puffs, every tip, the wood ends and the palette it wrote |
| `manifest_b007.json` | input of `verify_prop.py` |
| `verify_b007.json` | `verify_prop.py` report on the re-imported GLB, PASS |
| `check_b007.json` | `check_b007.py` report, PASS on 11 rules |
| `reproducibility_b007.json` | two separate builds and exports: the same GLB sha256 and the same build info |
| `flow_b007.json` | `b007_flow.py`: free leaves, ladder test, chains, leaf angles, the bunches' joins, height profile and tip clearance of B006 and B007 |
| `colour_compare_b007.json` | leaf colours by percentile: four windows of the reference's lower right birch, and B006 and B007 in the single frames under neutral and warm light |
| `birch_b007_material_manifest.json` | materials, images, counts, bounds, wood proof, flow, provenance and licence |
| `b007_manifest.json` | every part of the packet with its role, size and sha256, and the scripts with theirs. `b007_manifest.py` stops if a named part is missing, doubled, unnamed, of another GLB or not PASS; it failed seven damaged copies of the packet (missing frame, unnamed file, doubled bytes, a check not PASS, a frame of the wrong size, a broken reproducibility record, a flow report of another GLB) on the intended rule |
| `b007_sheet_views.png` | the comparison sheet: the reference's lower right birch beside B006 and B007 at the composition angle, then the pair frames in every view and light |
| `b007_sheet_detail.png` | the crown, tips and low bunches of B006 and B007 at 300 px/m in neutral and warm light; both from behind at 212 px/m; the two woods alone and their difference |
| `b007_sheet_cover.png` | the stem and gap maps with the wood ends, the coverage maps, leaf colour swatches beside the reference's and the palette read from the GLB |
| `stem_gap/` | `stem_gap_b007.json` and the four ID renders it was counted on |
| `coverage/` | `birch_cover_pass.py` report and its three ID maps |
| `renders/` | eight frames a review needs on their own (native and composition, colour and clay among them) and the layout of all 26 |

## Measurements beside B006

Blender measurements of the re-imported GLBs and of the GLB files, and Blender renders under stand-in lights, not
Godot.

| | B006 | B007 |
|---|---|---|
| triangles (wood, foliage) | 48,249 (6,714, 41,535) | 43,917 (6,714, 37,203) |
| leaves | 6,058 (sprays 2,131, fill 1,248, tassels 2,679) | 5,361 (sprays 2,060, fill 1,212, tips 1,736, crest tips 266, tips on the low wood 87) |
| hanging pieces | 240 tassels | 266 tips, 54 crest tips, 20 tips on the low wood |
| size (x, depth, height) | 2.331, 1.600, 2.992 m | 2.409, 1.642, 3.031 m |
| lowest foliage; left edge at the herb's height | 1.003 m; -1.073 m | 1.144 m; -0.943 m |
| foliage masses in 0.05 m cells, largest share | 2, 98 % | 2, 97 % |
| free leaves over 0.12 m and over 0.25 m from a core | 1,970; 978 | 2,517; 875 |
| free leaves in one column (ladder test) | 88 % | 65 % |
| chains of free leaves: 90th percentile and tallest | 0.412, 0.935 m | 0.239, 0.888 m |
| free leaves' axes from vertical: median; under 20 degrees | 24 degrees; 30.2 % | 47 degrees; 3.1 % |
| hop that joins `l_low`, `mid`, `r_low` to the crown | 0.08, 0.12, 0.25 m | 0.06, 0.20, 0.06 m |
| open upper crown, native and composition | 0.159, 0.234 m² | 0.248, 0.317 m² |
| enclosed windows, native: count, total, largest | 19, 0.345, 0.119 m² | 25, 0.244, 0.081 m² |
| enclosed windows, composition: count, total, largest | 10, 0.240, 0.109 m² | 27, 0.259, 0.094 m² |
| dip in the top outline, native and composition | 0.038, 0.127 m | 0.066, 0.061 m |
| stems seen from 20 to 60 % of the height, left and right, composition | 0.202, 0.278 m² | 0.196, 0.267 m² |
| wood share of the tree's pixels, native and composition | 25.4, 25.4 % | 25.0, 25.7 % |
| wood ends showing wood, native and composition | 0 and 0 of 22 | 0 and 0 of 22 |
| core showing, share of visible foliage: front, 42 down, alternate | 18.3, 11.1, 13.8 % | 18.6, 8.8, 13.6 % |
| see-through inside the crown: front, 42 down, alternate | 5.0, 5.6, 5.4 % | 11.4, 10.1, 9.4 % |
| leaves under neutral light, composition at 212 px/m: median, brightest tenth, share over luminance 150 | `686920`, `D2CE48`, 24.1 % | `6A6A20`, `DAD44C`, 26.0 % |
| the same under approximate warm light | `5A5719`, `75701F`, 0.1 % | `5A5718`, `797321`, 1.7 % |
| leaves under neutral light: darkest twentieth, mean red over green | `2F3310`, 0.999 | `2F3211`, 1.006 |

The reference's lower right birch by the same rule, its four windows together: median `777E1C`, brightest tenth
`BCB52C`, 23.3 % over luminance 150, darkest twentieth `313E12`, red over green 0.971 (`colour_compare_b007.json`).
The palette is B006's, byte for byte. B007's leaves differ from B006's only through where they sit and face: the
crest tips and puffs put more leaves in the light, so the share of bright leaves rose 1.9 points and is now 2.7
points over the reference's.

## Blender checks (not Godot)

- `verify_b007.json` (PASS): `../../ENV-004/scripts/verify_prop.py` on the re-imported GLB. 43,917 triangles, the
  root and two parts with their materials and one UV layer each, two embedded images, metallic 0.
- `check_b007.json` (PASS, 11 rules): `../scripts/check_b007.py` on the re-imported GLB and the GLB files.
  - parts: one root `ENV003_Birch_B007` with the two meshes, each with its one material, all transforms identity.
  - budget: under 50,000 triangles.
  - size, near_b006: width 1.033 and height 1.013 of B006's, inside B006's bounds grown by 0.05 m; depth reported.
  - limits: lowest foliage at least 1.08 m, and the left edge at the herb's screen height between X -0.97 and
    -0.90 m.
  - twin, bark_uv: B006's rules on the wood.
  - wood_frozen: B007's trunk node transform, positions, normals, tangents, UVs, indices, material and bark image
    equal B006's, read straight from the two GLB files.
  - material: the foliage material's factors equal B006's, opaque, no emission, metallic 0, single-sided; the palette's
    texels equal B006's and the colours the builder wrote, worst difference 0.
  - tangents: every tangent and normal in the GLB is finite and of unit length.
  - wood_seen: the wood's share of the tree's pixels, how high it shows and how much shows above the lowest leaf,
    at the native angle and at the composition angle at 212 px/m, held to B006's limits.
- Reproducible: two builds from the script into empty folders give the same GLB byte for byte and the same build
  info (`reproducibility_b007.json`).
- B006's and B007's wood rendered alone under one camera differ in 0 of 480,000 pixels (`b007_sheet_detail.png`,
  wood row).
- Pixels darker than 24 in every channel, bark marks included, in the single frames at 212 px/m: composition
  neutral 314 (B006 278), reverse 446 (B006 218), composition warm 147 (B006 25). Seen at 3 times in the reverse
  frame, they are the shaded clefts between groups where the tips leave gaps, not leaves rendered black.

## Found and changed while building

1. The first trial closed every group into a ball. With tips of 0.12 to 0.22 m (median reach 0.14 m) and sprays
   reaching 2.15 radians below a group's top, the tips hardly showed. Sprays now stop at 1.75 radians, as in B006, and
   the tips are longer (0.20 to 0.35 m per group), 1.6 times as many, and leave from the rim and the underside.
2. Puffs widened the tree: one trial was 2.533 m wide against B006's 2.331 m. The surface now dips between puffs by
   0.10 of a group's radius, and no leaf may leave B006's plan bounds grown by 0.04 m (35 leaves left out).
3. Moving `l_outer` in for the herb's limit left a notch between it and `l_side`. `l_side` was raised 0.04 m and made
   0.02 m taller.
4. Tips under the low bunches read as dark scattered leaves. Their leaves now sit closer (0.8 of the step), and they
   and the tips along their wood are lit 0.06 more.
5. The first full packet run measured an open upper crown of 0.222 m² native and 0.310 m² at the composition angle
   (B006 0.159 and 0.234), the fork bare where B006's inner tassels hung, and the largest composition window 0.160 m².
   The two inner groups' tips were set to 0.53 m at 48 per metre of rim. The largest windows fell to 0.081 and 0.094
   m²; the open upper crown is still larger than B006's, see the issue list.
6. In one trial the build info gave a left edge of -1.002 m at the herb's height, past the limit. The cores are now
   held to both limits, and each leaf's raised midrib point is tested with its corners.

## Known issues and mismatches in the intended visual fit

- Not tested in Godot. Every frame is a Blender render under stand-in lights.
- The open upper crown is larger than B006's: 0.248 m² native and 0.317 m² at the composition angle, against 0.159
  and 0.234. Most of it is the space under the crown beside the trunks, where B006's long tassels hung. Codex's own
  measure of the top 45 % in Godot (9.74 % on B006) may rise.
- More background shows through the crown: 9.4 to 11.4 % of the crown region in the coverage views, against 5.0 to
  5.6 % on B006. These are the gaps between the shorter tips.
- 65 % of the free leaves still pass the column test (B006 88 %). The test counts any 3 neighbours within 0.035 m
  sideways and 0.02 to 0.20 m above or below, so a spiralled tip passes it as well; no two chains of 0.20 m or more
  hang side by side (parallel pairs 0, as in B006).
- The tallest chain of free leaves is 0.888 m (B006 0.935 m). The measure joins the tips of groups stacked down a
  cascade, so it is the cascade's height, not one tip's length.
- `mid` joins the crown only through 0.20 m hops (B006 0.12 m). It hangs from its own branch, and the tips on that
  branch run down to the left trunk, not up to the crown; no wood leads from `mid` up into the crown.
- The two domes are broken at the outline by crest tips and puffs, but they still read as rounded from the
  composition angle (`b007_sheet_views.png`).
- The lowest leaf is at 1.144 m, 0.06 m over the 1.08 m limit and 0.05 m over Codex's preview (1.093 m). The left
  edge at the herb's height is -0.943 m (Codex's preview about -0.95 m).
- Width 2.409 m, 1.033 of B006's; inside B006's bounds grown by 0.05 m.
- The highlights are paler than the reference's (brightest tenth `DAD44C` against `BCB52C`), 26.0 % of the leaves
  are over luminance 150 against 23.3 %, the leaves are a little warmer (red over green 1.006 against 0.971) and
  the darkest leaves less green (`2F3211` against `313E12`). The palette was not changed in this packet.
- Under the stand-in warm light both trees render dark: B007's median `5A5718`, B006's `5A5719`. How this reads in
  Godot is for the native review.
- From behind, the clefts between groups render darker than on B006 (446 near-black pixels in the reverse frame
  against 218), because the shorter tips leave more of the inside in shadow.
- The tips under the low bunches are darker than the crown and read as loose dark leaves in the detail frames
  (`b007_sheet_detail.png`); the painting's lower leaves are darker too, but denser.
- 43,917 triangles, 6,082 under the cap. The GLB is 3.2 MB against B006's 3.5 MB.
- Exposed wood ends were measured in the native and composition ID renders only; reverse, side and low are not
  measured.
- Leaf counts and the tips' places come from seed 5. Another seed gives a different but similar tree.

## Provenance and licence

Built by the Claude production session with Blender 3.5.1 and `../scripts/build_birch_b007.py`. The wood and its
bark image are B005's, appended from `../birch_b005/birch_b005.blend` as in B006; the foliage and palette are
computed by the script, which reuses the skeleton code of `build_birch_b005.py` from this repository unchanged. No
third-party mesh, texture, scan, generator output or purchased asset is in the file. The approved reference was
looked at and measured, read with `git cat-file` from Codex's branch at run time; no pixel of it is in the asset,
and crops of it appear only inside the views and cover sheets. Original work made for this project; it carries the
repository's terms and no third-party licence. No paid service, upload or credit was used.

## Rebuild

From the repository root, with `B` the Blender 3.5.1 binary, `E=art_source/handoff/claude_production/ENV-003`,
`X=art_source/handoff/claude_production/ENV-004/scripts`, `P=$E/birch_b007` and `D` an empty directory. No
variable whose name starts with `B007_` may be set: the builder reads its trial parameters from such variables.

1. `$B -t 1 -b --factory-startup --python-exit-code 1 -P $E/scripts/build_birch_b007.py -- $D $E/birch_b005/birch_b005.blend`
2. `$B -t 1 -b $D/birch_b007.blend --python-exit-code 1 -P $X/export_glb.py -- $D/birch_b007.glb` gives sha256
   `9c7da9246541326f...`.
3. `$B -b --factory-startup --python-exit-code 1 -P $X/verify_prop.py -- $P/birch_b007.glb $P/manifest_b007.json $P/verify_b007.json`
4. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/check_b007.py -- $P/birch_b007.glb $P/check_b007.json $E/birch_b006/birch_b006.glb $P/birch_b007_build_info.json`
5. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/birch_cover_pass.py -- $P/birch_b007.glb b007 $P/coverage -1.154,-0.559,-0.02,1.295,1.324,2.941`
6. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/b007_stem_gap.py -- $P/birch_b007.glb $E/birch_b006/birch_b006.glb $P/stem_gap $P/birch_b007_build_info.json`
7. `python3 $E/scripts/b007_flow.py $P/birch_b007.glb $P/birch_b007_build_info.json $E/birch_b006/birch_b006.glb $E/birch_b006/birch_b006_build_info.json $P/flow_b007.json`
8. `$B -b --factory-startup --python-exit-code 1 -P $E/scripts/render_birch_b007.py -- $P/birch_b007.glb $E/birch_b006/birch_b006.glb <frames> 96`
9. `python3 $E/scripts/b007_colour_compare.py $P <frames>`, `python3 $E/scripts/b007_sheet.py $P <frames> $E/birch_b006`,
   copy the eight stored frames and the layout into `$P/renders/`, then `python3 $E/scripts/b007_manifest.py $P`.

## Proposed next action

Codex's native review: B007 in B006's slot at the clearing camera, to judge whether the shorter tips read as the
painting's soft hanging sprays rather than chains or bells, whether the low bunches now read as part of their
branches, whether the domes read as broken, and whether the larger open area under the crown is acceptable. If the
crown is too open, longer tips on the side groups close it within the triangle cap (6,082 left); if `mid` still
floats, a short chain of leafy tips from `l_inner` down to it is the next step. Fable starts nothing else on the
trees until that review.
