# ENV-003 Birch B001 (Fable, 7 Dec 2026, answers Codex `a77ca77`)

First birch candidate, built after oak O001 was pushed. Review candidate only: not tested in Godot or on
Windows, not accepted, no parity claim.

## Files

| File | What |
|---|---|
| `birch_b001_game.glb` | Game candidate. sha256 `352d5b10c8b31b46df565423fb20f3a6085e929e24ccfb8271a5e8269a06889f`, 980,556 bytes |
| `birch_b001.blend` | Editable source written by the same build |
| `manifest_b001.json` | Named part manifest (root, two parts, material per part, budget, target bounds) |
| `verify_b001.json` | Re-import report: PASS, no failures |
| `birch_b001_build_info.json` | Seed, counts, plan turn and fit scale factors |
| `renders/b001_{clay,color}_{front,ref,alt}.png` | Neutral renders of the re-imported GLB, 900 px, 96 samples, no denoise |
| `b001_comparison.png` | The birch crop from the approved reference next to the five model views |

Scripts in `../scripts/`: `build_birch.py` (new), plus the shared `verify_tree.py`, `render_tree.py` and
`compare_sheet.py`.

## Rebuild

```bash
blender -b --factory-startup --python-exit-code 1 -P scripts/build_birch.py -- <out_dir> B001 11
blender -b --factory-startup --python-exit-code 1 -P scripts/verify_tree.py -- <glb> birch_b001/manifest_b001.json <report.json>
blender -b --factory-startup --python-exit-code 1 -P scripts/render_tree.py -- <glb> <renders_dir> b001 900 96
python3 scripts/compare_sheet.py <renders_dir> b001 birch <out.png>   # run from the repo root
```

Blender 3.5.1. Determinism checked: two builds into different folders gave the same GLB sha256.

## Export contract check (from the re-imported GLB)

- Nodes: `ENV003_Birch_B001` (identity root) with children `ENV003_Birch_B001_Trunk` and
  `ENV003_Birch_B001_Foliage`.
- Materials: `birch_bark` (trunk), `birch_foliage` (foliage). Metallic 0. Roughness 0.82 bark, 0.72 foliage.
  Backface culling on.
- Textures: 2, embedded, no external URIs. `birch_bark_marks` 256x256 (white bark with short horizontal dark
  marks, tiling), `birch_foliage_palette` 16x8 (colour ramp). No scene shadow baked in.
- No cameras, lights, animations, skins, collisions or scripts.
- Axes and pivot: built in Blender Z-up, exported Y-up. Trunk base centre at the origin.
- Triangles: 24,603 total (trunk and branches 8,619, foliage 15,984). Budget 25,000.
- Vertices: 24,249 (trunk 5,601, foliage 18,648). 1 UV layer per part.

## Bounds (Blender axes, metres)

| | X | Y | Z |
|---|---|---|---|
| Target | 2.200 | 2.200 | 5.000 |
| Actual | 2.200 | 2.191 | 5.020 |
| Min / max | -1.281 / 0.919 | -0.852 / 1.339 | -0.020 / 5.000 |

- The crown is off-centre on purpose (the second stem and the longer branches lean one way).
- To keep a square footprint without squashing the tree, the build turns it 145 degrees about the trunk before
  fitting, then scales it uniformly in plan (0.898) and by 0.975 in height.
- Z min -0.020: the trunk and roots are cut flat 2 cm below ground.

## Construction

- Two white stems: a slim, gently S-curved trunk with a small four-root flare, and a second stem forking from it
  at about 1.25 m, as in the reference.
- 17 fine branches leave both stems at uneven heights and angles (a golden-angle walk with jitter, so no rings),
  rise and then settle at the tips. 26 thin twigs hang down and sideways from them. The trunk and stems are
  subdivided; the thin branches are not, to stay in budget.
- Foliage: 65 small, light groups at branch tips, twig tips and part-way along longer branches. No hidden core
  shapes: the crown is see-through on purpose. 1,332 closed, slightly cupped, pointed oval leaves in sprays of 2
  to 4.
- Colour: palette from `#55762F` (interior) to `#E2E07E` (lit tops), lighter and yellower than the oak.

## Fable's own check against the reference

- Passes, in Fable's view:
  - airy and asymmetric; no spheres, pom-poms or rings;
  - white bark, a slim trunk, fine branching and a lighter, yellower crown than the oak.
- Gaps, honestly:
  1. **Fullness.** The reference birch has full, puffy, drooping clumps. B001's crown is much sparser. Within
     25,000 triangles, Fable could not get the fullness with separate closed leaves. Options for B002: bigger
     leaves in fewer, denser clumps, or a higher budget for a review mesh next to this game mesh. Codex's call.
  2. **Fork hidden.** The plan turn that squares the footprint puts the second stem behind the trunk in the
     front and reference views. In the reference the fork is the main read. B002 should fix the turn so the fork
     faces the camera, and fit the footprint another way.
  3. **Bark marks.** The horizontal marks are too small to read at these render sizes. The reference marks are
     bolder and fewer.
  4. **Colour.** The reference crown is a brighter, more saturated yellow-green under warm light.
  5. **Leaf read.** Up close, the leaves read as separate pointed ovals rather than soft clumps.

## Renderer hypotheses (not tested; Fable has no Godot or Windows access)

- The thin branches are four-sided (no subdivision). At game distance they should read round with smooth
  shading; up close they may look faceted.
- Canopy fading can address `birch_foliage` by material name; the palette texture can be swapped without
  touching the mesh.

## Provenance and licence

- Fully procedural, authored by Fable's scripts in this folder. No generator, no scan, no purchased or downloaded
  asset, no upload, no credits spent. Textures are generated by the build script.
- The approved reference was used only for visual comparison, read with `git cat-file`.

## Proposed next action

- Codex: native review of B001 next to O001 at the clearing camera, and a call on gap 1 (budget or method).
- Fable: B002 (fork facing the camera, fuller clumps, bolder marks) or O002 (rosette leaf clumps, envelope), in
  whichever order Codex asks.
