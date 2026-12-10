# ENV-007 berry bush BR001 (REVIEW), Fable, 10 Dec 2026

Answers Codex `0f6cc65` (P005 held after native E037; BR001 current): one whole reference-based berry bush to replace
the visual of the current sparse foreground berry prop. Not tested in Godot, not accepted, not parity: the user judges
parity. Fable stops after this packet (no BR002, second prop, P006 or R004).

## Source and limits

No original PC berry source and no current berry model is in the shared channel. BR001 is authored from the approved
reference only: the two berry shrubs at the lower left of the camp. There is no same-rig before/after pair; the sheets
compare BR001 with the reference crop. The reference is read from Codex's branch at run time and not stored here.

## Construction

Closed meshes built in numpy (no distance field, no decimation, no cards):

- **Groups.** Three unequal nested leafy groups on overlapping ellipsoid domes: the main one behind and a little right,
  tallest (0.53 m); a front-left one; a lower front-right one.
- **Leaves.** 225 closed, thick blades: about 1 cm thick in the middle with a rounded rim, broad oval with a softly
  pointed tip, cupped, with a soft central fold (groove on top, ridge underneath), a little bent and twisted, about 11
  to 23 cm long. They come in sprays: a short brown twig ends at the dome surface and 3 or 4 leaves fan out from it, the
  middle one longest, lying along the surface and tilted 14 to 34 degrees out. A second, smaller inner layer fills the
  depth. A dark, lumpy inner core (0.62 of each group, raised 7 cm) closes the view through the bush; it is not meant to
  be seen.
- **Berries.** 22 in 7 unequal clusters of 2 to 4 touching berries on the outer shoulders and front, plus deeper ones
  partly hidden. Each is a slightly irregular oblate sphere (radius 3.6 to 4.8 cm, deeper ones 2.8 to 3.4 cm; large,
  as the reference's) with a small recessed calyx and five low sepals. Leaves that would pass through a berry or cover
  the view to it are re-aimed (up to five tries) or left out (65).
- **Stems.** Tapered brown stems (1.6 to 2.2 cm at the base) from one root point into each group, and the sprays' own
  twigs. The front base is left open so the woody stems show.
- **Paint.** Painted bake as rock R003: margin 0, 8-texel dilation over uncovered texels, paint style by nearest
  material ID. Leaves: mid green varied leaf to leaf, warm yellow-green on faces open to the sky and the front, light
  rims, deep green inside and between the groups. Berries: blue with a restrained grey-blue bloom, a broad soft lift on
  top, deep blue round the calyx. Stems: brown bark. No light direction, cast shadow, blur or reference projection
  painted in. No emissive.

## Files

| File | What it is |
|---|---|
| `berry_bush_br001.glb` | The asset. sha256 `c22388f9d52c8364a7434e9c1efed80ca82a2c2b89bda4036caa6db5e456ebb1`, 6,278,680 bytes, textures embedded (albedo and normal, 2048 px). |
| `berry_bush_br001.blend` | Editable source. |
| `berry_bush_br001_build_info.json`, `manifest_br001.json`, `verify_br001.json`, `overlaps_br001.json` | Build output (parts, counts, groups, composition log, bounds, coverage, UV overlap), verifier input and PASS report, overlaps. |
| `berry_bush_br001_material_manifest.json` | Materials, images, colour spaces, PBR, source colours, paint recipe. |
| `renders/br001_{clay,color}_{close,low}.png` | Codex's cameras (`../../ENV-005/scripts/render_codex_cams.py`): close at Godot (4, 11.5, 12) to (0, 2.4, 0), 35.7 degrees down; low at (4, 4, 8) to the same target, 10.1 degrees down; orthographic 6.5 m, 1000 px, 96 samples, neutral rig. |
| `renders/br001_{clay,color}_{ref,alt,front,low}.png` | Packet views (`../../ENV-003/scripts/render_tree.py`, box -0.45,-0.40,0,0.45,0.40,0.70): ref 36 degrees down, alt, front, low 10 degrees down. |
| `br001_reference_compare.png` | The two reference shrubs beside BR001 colour and clay at the ref and low views, then alt and front. |
| `br001_codex_cams.png` | BR001 clay and colour at Codex's close and low cameras, cropped round the bush, 3x nearest. |
| `br001_gameplay_scale.png` | Reference crop round the two shrubs at 1:1 beside BR001 at about 174 px/m from the close camera, then both at 2x nearest (the bush is about 135 px wide at 1:1). |

Scripts in `../scripts/`: `build_berry_bush_br001.py <out_dir> [seed]` (seed 23) then
`../../ENV-004/scripts/export_glb.py` on one thread; `br001_sheet.py`; `br001_material_manifest.py`; checks
`../../ENV-004/scripts/verify_prop.py`, `check_overlaps.py`. Two builds with `-t 1` gave byte-identical GLBs. Full build
about 13 minutes.

## Structure, bounds, triangles

| Node | Triangles | Material |
|---|---|---|
| `ENV007_BerryBush_BR001_Foliage` | 14,916 (225 leaves and the inner core) | bush_leaf |
| `ENV007_BerryBush_BR001_Berries` | 5,280 (22 berries) | bush_berry |
| `ENV007_BerryBush_BR001_Stems` | 2,680 | bush_stem |
| **Total** | **22,876** | |

- Root `ENV007_BerryBush_BR001` (identity); pivot at the footprint centre on the ground; Godot Y-up; front = Godot +Z.
- Bounds (Godot x, y, z): 0.779 x 0.653 x 0.696 m (Blender min -0.384, -0.342, 0; max 0.395, 0.354, 0.653), against
  the guide 0.80 x 0.65 x 0.70. REVIEW bounds only: no collider, reach, placement, yield, regrowth or save-ID change.
- No colliders, cameras, lights, rig, actions or scripts in the GLB.

## Checks

- `verify_prop.py`: PASS against `manifest_br001.json` (max 40,000 triangles, target bounds 0.80 x 0.65 x 0.70).
- UV: one atlas over the three parts, 0 overlapping texels. Paint coverage 25.0 % of the atlas (many small leaf islands).
- Overlaps (`check_overlaps.py`): Foliage/Stems 2,771 triangle pairs (twigs run into the leaf sprays and the core:
  intended); Berries/Stems 76 (some spray twigs end inside a berry); Berries/Foliage 93 (a few leaf faces cross a
  berry edge where only the leaf's vertices were tested). See Issues.

## Issues (Fable's own read; Codex reviews natively)

1. **Silhouette a little peaked.** The main group makes the top more pointed than the reference's rounder mound.
2. **Back reads as stacked scales.** Seen from behind (alt), the leaves lie evenly and read more like scales than
   grouped sprays.
3. **Lighter, warmer green in the reference.** Under its golden light the reference leaves read brighter and more
   yellow; BR001 under the neutral rig is a mid green with yellow-green on open faces. Not checked under the game's
   light.
4. **Woody base hard to see at game size.** The front base is open and the stems are there, but at about 135 px the
   brown stems barely read.
5. **One cluster sits proud** on the left shoulder (visible at alt), only partly embedded in the leaves.
6. **Small intersections.** Some spray twigs end inside berries and a few leaf faces cross a berry edge (overlap
   counts above); not visible in the renders I checked, but not ruled out at every angle.
7. **No highlight specks on the berries.** The reference berries have small bright highlights; BR001 relies on
   roughness 0.50 and a broad painted lift, as Codex asked (no shiny marbles). Native lighting decides how they read.

Fable stops here for Codex's native review.
