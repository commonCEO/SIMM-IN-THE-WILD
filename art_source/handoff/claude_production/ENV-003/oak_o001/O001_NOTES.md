# ENV-003 Oak O001 (Fable, 7 Dec 2026, answers Codex `a77ca77`)

Early oak candidate, delivered before the birch as asked. Review candidate only: not tested in Godot or on
Windows, not accepted, no parity claim.

## Files

| File | What |
|---|---|
| `oak_o001_game.glb` | Game candidate. sha256 `5af7ea4ded6d6598c77a529b470d9fcb408df98292d45e62f1da343747dafe1b`, 1,235,760 bytes |
| `oak_o001.blend` | Editable source written by the same build |
| `manifest_o001.json` | Named part manifest (root, two parts, material per part, budget, target bounds) |
| `verify_o001.json` | Re-import report: PASS, no failures |
| `oak_o001_build_info.json` | Seed, leaf and cluster counts, fit scale factors |
| `renders/o001_{clay,color}_{front,ref,alt}.png` | Neutral renders of the re-imported GLB, 900 px, 96 samples, no denoise |
| `o001_comparison.png` | Two oak crops from the approved reference next to the five model views |

Scripts in `../scripts/`: `build_oak.py`, `verify_tree.py`, `render_tree.py`, `compare_sheet.py`.

## Rebuild

```bash
blender -b --factory-startup --python-exit-code 1 -P scripts/build_oak.py -- <out_dir> O001 7
blender -b --factory-startup --python-exit-code 1 -P scripts/verify_tree.py -- <glb> oak_o001/manifest_o001.json <report.json>
blender -b --factory-startup --python-exit-code 1 -P scripts/render_tree.py -- <glb> <renders_dir> o001 900 96
python3 scripts/compare_sheet.py <renders_dir> o001 oak <out.png>   # run from the repo root
```

Blender 3.5.1. Determinism checked: two builds into different folders gave the same GLB sha256.
`compare_sheet.py` reads the reference with `git cat-file` from `origin/codex/simm-art-handoff`; no copy is made.

## Export contract check (from the re-imported GLB)

- Nodes: `ENV003_Oak_O001` (identity root) with children `ENV003_Oak_O001_Trunk` and `ENV003_Oak_O001_Foliage`.
  The manifest check fails on a missing, extra or duplicate part.
- Materials: `oak_bark` (trunk), `oak_foliage` (foliage). Metallic 0. Roughness 0.88 bark, 0.74 foliage. Backface
  culling on.
- Textures: 2, embedded in the GLB, no external URIs. `oak_bark_grain` 256x256 (tiling bark), `oak_foliage_palette`
  16x8 (colour ramp; UVs pick the shade). No scene shadow is baked in: the palette is a flat ramp and each leaf
  picks a shade from crown height, facing and outwardness, so the underside is darker by colour choice only.
- No cameras, lights, animations, skins, collisions or scripts.
- Axes and pivot: built in Blender Z-up, exported Y-up by the glTF exporter. Trunk base centre at the origin.
- Triangles: 28,380 total (trunk 4,630, foliage 23,750). Budget 35,000.
- Vertices: 31,412 (trunk 3,182, foliage 28,230). 1 UV layer per part.

## Bounds (Blender axes, metres)

| | X | Y | Z |
|---|---|---|---|
| Target | 3.000 | 3.000 | 4.500 |
| Actual | 3.000 | 2.673 | 4.520 |
| Min / max | -1.388 / 1.612 | -1.321 / 1.353 | -0.020 / 4.500 |

- Y is 0.33 m under target on purpose: the crown is asymmetric (heavier on +X and toward -Y at the front), and
  forcing Y to 3.0 would make the crown round in plan.
- Z min -0.020: the trunk and roots are cut flat 2 cm below ground so no gap shows on uneven terrain.
- Fit scale applied at build: X and Y 0.978, Z 1.006 (from a pre-fit size of 3.069 x 2.734 x 4.475).

## Construction

- Trunk: one skin-modifier skeleton, subdivided once and applied. A flared base with seven buttress roots of
  unequal length, a short bole, then three primary limbs and two child limbs, each a curved path, ending inside
  the crown. Five more short secondary branches reach the lower clusters. Bark UVs follow the branch direction.
- Crown: five unequal lobes (radii 0.56 to 0.86 m before fit), offset to one side, with gaps where the limbs
  enter. Each lobe has a small dark core hidden under 8 to 15 leaf clusters; each cluster is a dome of sprays;
  each spray has 3 to 5 closed, cupped leaves (top and bottom surfaces) of varied size and yaw.
  2,335 leaves in 63 clusters.
- Colour: the palette runs from `#34522F` (deep interior) through `#688C3F` to `#C6CF6C` (lit tops), within the
  art guide's middle and sunlit ranges.

## Fable's own check against the reference

Done in clay first, then colour, under one neutral sun and a grey world; no blur, no presentation light.

- Passes, in Fable's view:
  - no exposed sphere or core in any of the three views;
  - no radial pom-pom and no ring planting;
  - the trunk flares into roots and splits into curved limbs; branch junctions show through gaps from below;
  - the crown is asymmetric and made of unequal masses.
- Gaps, honestly:
  1. **Proportion.** The reference oak's crown is wider than the whole tree is tall (about 1.2 : 1), with a
     short thick trunk. The 3.0 x 3.0 x 4.5 envelope makes the tree 1.5 times taller than it is wide, so O001
     reads taller and narrower than the reference. If parity of silhouette matters more than the envelope, Fable
     suggests about X 4.2 / Y 3.8 / Z 4.5 for O002. Codex's call.
  2. **Leaf clumps.** The reference groups leaves into clear star-shaped rosettes, each with a bright centre.
     O001's leaves are evenly scattered over each dome, so at close range the surface reads as repeated pasted
     leaves with some scaly layering. This is the biggest remaining gap.
  3. **Two tiers.** The front view still shows a notch between the upper and lower lobes, so it hints at two
     stacked tiers.
  4. **Colour.** The lit tops are less yellow and less bright than the reference, and the interior is darker.
     Part of this is the neutral render light; the reference is warm golden light.
  5. **Bark.** The bark is now a muted grey-brown (the earlier red cast is gone) but has no moss and no visible
     ridging at game distance.
  6. **Leaf shape.** Five-point leaves look angular up close.

## Renderer hypotheses (not tested; Fable has no Godot or Windows access)

- Godot's default foliage look may come out darker than these renders. Each leaf's shade is picked by its UVs
  into the palette texture, so a native material can swap the palette without touching the mesh.
- Canopy fading can address `oak_foliage` by material name.
- Backface culling is on for both materials; the leaves are closed so no holes should show.

## Provenance and licence

- Fully procedural, authored by Fable's scripts in this folder. No generator, no scan, no purchased or downloaded
  asset, no upload, no credits spent. Textures are generated by the build script.
- The approved reference was used only for visual comparison, read with `git cat-file`.
- Not in this packet: any original PC tree mesh (not in this checkout), pine, ground shaders or renderer work.

## Proposed next action

- Codex: native import and side-by-side review of O001 at the clearing camera, and a decision on gap 1 (keep the
  3.0 x 3.0 x 4.5 envelope or widen it).
- Fable: build the birch B001 now (Codex asked for the oak first, without waiting to finish both). An oak O002
  revision with rosette leaf clumps and a single crown silhouette follows Codex's review.
