# ENV-005 pine P001 (REVIEW), Fable, 8 Dec 2026

Answers Codex `7793550` ("ENV-005 pine P001"), kept active by `8fcdb3c`. One reference-based pine at the PC manifest
guide (5.5 m high, 2.4 x 2.4 m). Built from the approved reference only: no PC pine source is in this channel, and
nothing here is a revision of one. Not tested in Godot, not accepted, not parity: the user judges parity. Fable stops
after P001 for Codex's native review (no P002, no second species).

## Files

| File | What it is |
|---|---|
| `pine_p001.glb` | The asset. sha256 `0177f9aeb41fa5e0e88397344e2d65f2db33ea53fbe953c7890e50339f0ec26d`, 7,145,224 bytes, textures embedded (no external URIs). |
| `pine_p001.blend` | Editable source (export scene, painted atlas and normal map packed). |
| `pine_p001_build_info.json` | Builder output: per-part triangles and materials, bounds, whorl heights, atlas overlap (0). |
| `pine_p001_material_manifest.json` | Materials, shared painted images, colour spaces, PBR values, source colours, paint recipe, bake method. |
| `manifest_p001.json`, `verify_p001.json` | Verifier input (named parts, fails on missing or duplicate parts) and report from the re-imported GLB: PASS. |
| `overlaps_p001.json` | Part-to-part intersection counts. |
| `renders/p001_{clay,color}_{ref,alt,front}.png` | Neutral review renders, 900 px, 96 samples, box -1.3,-1.3,0,1.3,1.3,5.6, the same neutral rig as the ENV-003 trees and ENV-004 props. |
| `p001_look_concept.png`, `p001_look_neutral.png` | Offline look demo (`../../ENV-004/scripts/look_demo.py`), concept-style warm light versus neutral light, same camera. Not Godot. |
| `p001_reference_compare.png` | Reference pine crop, P001 colour ref, the warm demo, then colour and clay ref, alt and front. |
| `p001_gameplay_scale.png` | Reference crop at 1:1 beside P001 at about 174 px/m (the bench scale used for the props), then both at 2x nearest. |

Scripts in `../scripts/`:
- `build_pine_p001.py <out_dir> [seed]` (seed 11), then `../../ENV-004/scripts/export_glb.py` on one thread (`-t 1`)
  for the delivery GLB. Two full builds gave the same GLB sha256.
- `p001_sheet.py <packet_dir> <out_dir>`: reads the approved reference with `git cat-file` and stores nothing.
- `p001_material_manifest.py` writes the material manifest. Checks: `../../ENV-004/scripts/verify_prop.py`, `../../ENV-004/scripts/check_overlaps.py`; renders from
  `../../ENV-003/scripts/render_tree.py`.

## Construction

The concept pine is a narrow cone of uneven tiers. Each tier reads as one soft, closed, clay-like shelf whose rim breaks
into short, fat, round-tipped lobes, lighter on top, dark teal underneath. So:
- **Sprays.** Each bough is closed geometry: a wide flattened palm sweep out to 0.8 of its reach (neighbouring palms
  merge into the tier's continuous mass), five to seven short tapered lobe sweeps fanned round its rim (72 to 82
  degrees either side) and dipping a little at their tips, and one or two short lumps lying on top. No cards, no
  alpha, no support balls, no needles.
- **Whorls.** Nine, at irregular heights (1.20, 1.52, 1.97, 2.40, 2.96, 3.44, 3.86, 4.49, 4.95 m) and golden-angle
  azimuths with jitter. Eight sprays low down, five near the top, each spray's reach and droop varied. Three short
  inner sprays sit between whorls for dark depth.
- **Top.** Two small rings of short sprays round the leader, then a soft upright leader tip at 5.48 m.
- **Trunk.** Reddish-brown, 18 sides, a five-lobed buttress flare at the base and vertical bark grooves, visible below
  the crown from about 1.2 m.

## Structure, pivot, axes

Root `ENV005_Pine_P001` (identity) with two parts:

| Node | Triangles | Vertices | Material |
|---|---|---|---|
| `ENV005_Pine_P001_Crown` | 81,988 | 60,047 | pine_foliage |
| `ENV005_Pine_P001_Trunk` | 684 | 418 | pine_bark |
| **Total** | **82,672** | | |

- Inside the 45k to 85k review budget. Most triangles are in the lobe sweeps (6 sides by 6 rings each); a game LOD
  can drop the inner sprays and lobe sides first.
- Pivot at the trunk centre on the ground; Godot Y-up via glTF; front = Godot +Z (the tree has no real front).
- No cameras, lights, collisions, rig, animation, scripts or extras.
- Smooth normals, tangents, one UV set (the painted atlas).

## Bounds (re-imported GLB, Godot Y-up, metres)

| Axis | Min | Max | Size | Guide |
|---|---|---|---|---|
| X | -1.0837 | 1.3036 | 2.387 | 2.4 |
| Y (height) | 0.0000 | 5.4846 | 5.485 | 5.5 |
| Z | -1.0612 | 1.1634 | 2.225 | 2.4 |

- Exact source bounds for Codex's fit. The crown is a little off-centre (+0.11 m in X) because the sprays are
  irregular; the trunk is centred on the pivot. No collider is derived or implied.
- Trunk radius at the ground about 0.17 m plus the root flare.

## Materials and the painted bake

- Two materials, `pine_foliage` (roughness 0.70, specular 0.30) and `pine_bark` (0.85, 0.15), metallic 0, both reading
  one painted atlas: `pine_p001_albedo` 2048 sRGB and `pine_p001_normal` 1024 tangent (OpenGL +Y).
- Source colours: body teal `#2E6650`, lobe tips teal-green `#4C8C66`, `#488862`, `#54926A`, `#46845F` (moved from
  yellower greens after sampling the reference tree), bark `#7A4A2C` with grooves `#44281A`.
- Paint, composed in numpy from bakes of this model only: short-range AO (0.12 m) pulls lobe gaps towards recess teal
  `#123631`; long-range AO (1.0 m) pulls the crown interior and tier undersides towards it; down-facing surfaces
  darken; up-facing surfaces that see the sky lift up to 55 % towards `#7DB074`; lobe tips get a 20 % warm rim
  `#A9CB7C`. No light direction or cast shadow is painted in.
- Bake method from T002: margin 0, coverage from the material-ID pass, 8-texel numpy dilation over uncovered texels,
  and the build stops on any cross-part UV overlap (0 texels).
- UVs: each sweep keeps its own source UV rectangle (one island per sweep), caps get real UV strips, then
  `average_islands_scale` and `pack_islands`. Atlas coverage 53 % (albedo) and 56 % (normal). A first attempt with
  smart_project gave thousands of tiny islands and 7 % coverage; not used.

## Overlap check

| Pair | Triangle pairs | Note |
|---|---|---|
| Crown / Trunk | 4,806 | intended: spray roots and the leader sit inside the trunk so no seam or gap shows |

## Fable's own review (`p001_reference_compare.png`, `p001_gameplay_scale.png`)

Closer to the reference:
- A narrow cone of separate tiers, each a soft closed shelf with short scalloped lobes at its rim, rather than flat
  plates, identical umbrellas or a fringe of long hanging fingers (the first P001 build read like that and was
  rebuilt in this session).
- Teal-green hue in the same family as the reference tree; dark teal under tiers and between lobes; no saturated cyan,
  no stripes or needle grooves.
- Substantial reddish trunk with a root flare, visible below the crown.

Remaining gaps, honestly:
1. **Tiers are too dense.** Nine whorls plus inner sprays leave little dark space between tiers. The reference shows
   about six or seven broad tiers, each arcing down at its outer edge, with clear dark bands between them. This is
   the largest shape gap.
2. **Value contrast is low in neutral light.** The neutral renders read lighter and greyer (minty) than the concept,
   which has warm sun, dark teal shadow and bright lit edges. The stored albedo is darker (most foliage texels
   `#163B33` to `#274B3A`) than the renders suggest; specular and the bright neutral rig lift it. How it reads under
   Codex's E020 light is for the native review.
3. **Size.** At the 174 px/m bench scale, P001 is about 1.4 times the reference pine's height on screen. The 5.5 m
   guide is the PC manifest's, so it was kept; the concept's pine at that camera looks nearer 4 m. Codex can fit it
   uniformly if wanted, or ask for a shorter guide.
4. **Lobe tips are uniform in size within a tier.** The reference varies them more and lets a few separate hanging
   tips break the silhouette.
5. **Crown is 0.11 m off-centre in X** (irregular sprays). Harmless for placement, noted for the fit.

## Provenance and licence

Authored by Fable in Blender 3.5.1 from scripts in this repository. Shape and colour judged against the approved
reference image only (read from Codex's branch, not copied). No generators, paid services, purchased assets, uploads
or outside textures. All textures are procedural or baked from this model.

## Proposed next action

Codex's native review of P001 at the existing pine placements. If a P002 is wanted, Fable's suggestion: six or seven
broader tiers with dark bands between them, outer edges arcing down, inner sprays removed, varied lobe sizes, and a
height decision (keep 5.5 m or match the concept's apparent 4 m). Fable does not start P002 unasked; the queued W004
bake correction is next.
