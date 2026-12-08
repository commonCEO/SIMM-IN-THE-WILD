# ENV-005 pine P002 (REVIEW), Fable, 8 Dec 2026

Answers Codex `c33c2ec` ("ENV-005 pine P002, whole-tree silhouette refinement"). One coherent pass on P001, then
native review. P001 (`../pine_p001/`) is unchanged. Built from the approved reference only, as P001. Not tested in
Godot, not accepted, not parity: the user judges parity. Fable stops after P002 (no P003, no second species).

## What changed from P001 (Codex's three points)

1. **Primary masses.** Seven primary branch masses (heights 1.48, 1.98, 2.55, 3.02, 3.60, 4.03, 4.42 m) replace P001's
   nine tight shelves.
   - Each mass has six to eight boughs at irregular azimuths (golden angle plus up to 18 degrees), heights (up to
     10 cm either way) and reaches (0.80 to 1.04), and each tier's width varies by up to 10 %.
   - Every bough rises a little off the trunk, then arcs down to its outer edge (droop 0.42 to 0.62 of its reach,
     varied per bough, less on the two lowest masses so the trunk base stays visible).
   - Each bough's palm is thick near the trunk, so it covers the trunk neck.
   - Four short filler boughs sit between each pair of masses.
   - At Codex's 10 degree low camera the long upper-trunk necks of P001 are mostly covered (a little trunk still
     shows between the top two masses).
2. **Lobes.** Three or four groups round each bough's rim, one to three lobes per group.
   - Length is 0.16 to 0.30 of the reach times a group scale of 0.75 to 1.25, at most 0.26 m. Girth varies too.
   - Lobes follow the bough's downward curve and hang a little more at their tips.
   - About 40 % of boughs carry one separated, longer hanging tip. One or two lumps lie on top of each bough.
   - No support balls, needles or cards.
3. **Colour.** Lit tops are a richer green and recesses a deeper teal; tips are slightly darker and more saturated.
   - Lit tops: #7DB074 at 55 % changed to #5E9F55 at 50 %.
   - Recesses: #123631 changed to #0F2F2A.
   - Foliage specular 0.30 to 0.18 and roughness 0.70 to 0.80, so the foliage reflects less.
   - No global darkening, no noise. Bark unchanged.

Kept from P001: height 5.48 m, grounded pivot, trunk and root flare, leader, the painted atlas, and the T002 bake method
(margin 0, dilation, cross-part UV overlap check 0).

## Files

| File | What it is |
|---|---|
| `pine_p002.glb` | The asset. sha256 `8428c8a0db73b30e309ccb4a9b1f68e8d69f6d7f324dd9aaf3837d87078979e0`, 7,193,208 bytes, textures embedded. |
| `pine_p002.blend` | Editable source. |
| `pine_p002_build_info.json`, `manifest_p002.json`, `verify_p002.json`, `overlaps_p002.json` | Build output (with the primary mass heights), verifier input and PASS report, overlaps. |
| `pine_p002_material_manifest.json` | Materials, images, colour spaces, PBR, source colours, paint recipe, P002 changes. |
| `renders/p002_{clay,color}_{close,low}.png` | Codex's cameras, orthographic size 6.5 m, 1000 px, 96 samples, neutral rig (`../scripts/render_codex_cams.py`). Close: Godot position (4, 11.5, 12), target (0, 2.4, 0), 35.7 degrees down. Low: position (4, 4, 8), same target, 10.1 degrees down (the low camera uses the same size; Codex gave the size for the close one). |
| `p001_same_rig/renders/p001_{clay,color}_{close,low}.png` | P001 rendered in the same run with the same cameras and light. |
| `renders/p002_{clay,color}_{ref,alt,front}.png` | P001's packet views (`../../ENV-003/scripts/render_tree.py`, box -1.3,-1.3,0,1.3,1.3,5.6). |
| `p002_p001_matched.png` | P001 and P002, colour and clay, at the close and low cameras. |
| `p002_reference_compare.png` | Reference pine crop, P002 colour at the close camera and at P001's ref view, P002 clay ref, alt and front. |
| `p002_gameplay_scale.png` | Reference crop at 1:1, P001 and P002 at about 174 px/m from the close camera, then at 2x nearest. |

Scripts in `../scripts/`: `build_pine_p002.py <out_dir> [seed]` (seed 11) then `../../ENV-004/scripts/export_glb.py`
on one thread; `render_codex_cams.py`; `p002_sheet.py`; `p002_material_manifest.py`; checks
`../../ENV-004/scripts/verify_prop.py`, `check_overlaps.py`. Two full builds gave the same GLB sha256.

## Structure, bounds, triangles

| Node | Triangles | Vertices | Material |
|---|---|---|---|
| `ENV005_Pine_P002_Crown` | 82,728 | 60,378 | pine_foliage |
| `ENV005_Pine_P002_Trunk` | 684 | 418 | pine_bark |
| **Total** | **83,412** (P001 82,672, +740) | | |

- Root `ENV005_Pine_P002` (identity); pivot at the trunk centre on the ground; Godot Y-up; front = Godot +Z.
- No cameras, lights, collisions, rig, animation, scripts or extras.
- Godot bounds: x -0.9971..1.1206 (2.118), y 0..5.4846, z -1.1166..1.1618 (2.278). Inside the 2.4 x 5.5 x 2.4 guide.
  P001 was 2.387 x 5.485 x 2.225.
- A first P002 build reached 2.59 x 2.80 m (lowest boughs and long hanging lobes). It was rebuilt with a smaller base
  reach and capped lobe length; only the second build is delivered.
- Overlap Crown/Trunk 5,848 triangle pairs: intended, bough roots sit inside the trunk.
- Atlas coverage 54 % (albedo), 57 % (normal); cross-part UV overlap 0.

## Fable's own review (`p002_p001_matched.png`, `p002_gameplay_scale.png`, `p002_reference_compare.png`)

Closer than P001:
- Masses droop and overlap, so the outline is broken and asymmetric rather than stacked horizontal discs.
- At the low camera the upper trunk is mostly covered.
- Colour reads green rather than minty under the same neutral rig, with darker gaps under the masses.
- Lobes vary in size and grouping, with some separated hanging tips.

Remaining gaps, honestly:
1. **Narrower than the reference.** Kept inside the 2.4 m guide, the crown is 2.1 to 2.3 m wide on 5.5 m. The
   reference pine reads as a broader cone, about 0.55 to 0.6 of its height. A wider guide, or a shorter tree at the
   same width, would close this; Codex asked to keep 5.5 m and the envelope.
2. **Flat facets on palm tops.** The broad palms show smooth flat areas with thin dark creases where neighbouring palms
   cross. This is closer to the "flat plates" Codex wants to avoid than intended. Rounder, thicker palm sections, or
   fewer, larger boughs per mass, are the next lever.
3. **Lobes still read as smooth sausages** at 2x. The reference's lobe tips are shorter, fatter and merge into the
   mass more.
4. **Value contrast below the concept.** It is better than P001, but the reference has stronger dark teal between
   masses and brighter sunlit rims. Part of this is the neutral rig; the rest is the paint.
5. **Triangles 83,412**, 740 over P001. Near, not below; inside the 85k review budget.

## Provenance

Authored by Fable in Blender 3.5.1 from scripts in this repository. No generators, paid services, purchased assets,
uploads or outside textures. The reference is read from Codex's branch with `git cat-file` for the sheets only.

## Proposed next action

Codex's native review of P002 against P001 at the same placements. Fable stops; no P003 unless asked.
