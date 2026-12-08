# ENV-003 O005-LOOK: clump-level authored colour on the O005 REVIEW geometry

Fable, 8 December 2026. Answers Codex `bddfee8` ("NEXT bounded O005-LOOK packet").
Status: REVIEW study for Codex's native source-controlled comparison. Not parity, not accepted, not for runtime
adoption. The user remains the final parity judge. O005 (CONTROL) and O001 to O004 are kept unchanged.

## What is in this folder

| File | What it is |
|---|---|
| `oak_o005_look.glb` | VARIANT. sha256 `4be65bfc668112ba9315b37bcdfbad102e8856c6bfd4aff84d35dfd2723de1b0`, 2,347,120 bytes, 73,074 triangles |
| `oak_o005_look.blend` | Editable source (compressed), sha256 `326070ab91e04dd7a6667418bd21d7a6b4dbaa7fbe0a3efda0c6b42b6ea407af` |
| `oak_o005_clumps.json` | OPTIONAL clump metadata: 37 clumps, centre, radius and up axis in exported Godot Y-up metres |
| `oak_o005_look_build_info.json` | Build parameters and counts |
| `o005_look_same_geometry.json` | Byte comparison against `../oak_o005/oak_o005_review.glb` (the CONTROL) |
| `manifest_o005_look.json`, `verify_o005_look.json` | Named-part manifest (same as O005 review) and the verify report: PASS |
| `o005_look_color_metrics.json` | Warm-zone connectivity numbers, control against variant |
| `renders/o005look_*` | Clay and colour, front / ref / alt, 900 px, 96 samples, fixed box |
| `o005_control_vs_look_same_camera.png` | CONTROL row above VARIANT row, same cameras and light |
| `o005_control_vs_look_crown_crop.png` | 1:1 crown crops, ref and alt |
| `o005_look_gameplay_scale.png` | Reference oak crop at 1:1 beside control and variant at 117 px/m |

The control is the committed O005 review GLB (`../oak_o005/oak_o005_review.glb`, sha256 `f489cd49...`) and its
committed renders in `../oak_o005/renders/o005review_*`. Both were rendered by the unchanged `render_tree.py` with the
same camera box (-2.2,-1.8,-0.05 .. 2.2,2.2,4.6) and the same neutral light rig. No presentation light was changed.

## Geometry held, proven

`../scripts/check_same_geometry.py` compares the POSITION, NORMAL and index accessor bytes of every mesh node:
`geometry_identical: true` for both the trunk and the foliage. Only TEXCOORD_0 on the foliage differs (that is where
the colour lives: the G005b 16 x 8 palette is picked by UV). Trunk UVs are identical too.

Same as O005: 73,074 triangles (trunk 5,214, foliage 67,860), 37 clumps, 960 outer leaves, 297 inner-layer leaves,
6 interior volumes. Bounds 4.057 x 3.784 x 4.464 m (Blender Z-up), trunk base at origin, identity root, node and
material names unchanged (`ENV003_Oak_O005_Foliage`, `ENV003_Oak_O005_Trunk`; `oak_foliage`, `oak_bark`,
`oak_bark_moss`), textures embedded, no cameras, lights, skins or animation.

## Colour rule (authored albedo, not lighting)

Every outer leaf is graded by where it sits on ITS OWN clump, not by a world light direction:

1. Clump coordinate. For each leaf, `h` = height of the leaf centre along the clump's own up axis, divided by the
   clump radius (scaled by 1.4, clamped to -1..1), and `n` = how much the leaf faces up. Role
   `s = 0.55 h + 0.45 n`, then a gain of 1.6 (clamped), so a clump's whole upper half and shoulder land in one
   band instead of only its single topmost leaves.
2. Asymmetric ramp. Palette light = 0.52 + 0.40 s for s above zero (to about 0.92, the warm yellow-green) and
   0.52 + 0.26 s below zero (down to about 0.26, the cooler underside). Middle greens therefore link the warm cap to
   the underside on every clump.
3. Crown height. Plus 0.20 x (clump height in the crown, 0..1, minus 0.5): top clumps run warmer, low clumps cooler.
   Clumps in the lowest 35% of the crown are capped at 0.80, so no bright cap sits under the crown.
4. Hue. Warm leaves shift toward the yellow end of the palette (column shift -1.5 s); undersides keep the base
   green, so they read cooler, not just darker.
5. Small per-leaf jitter of 0.025 only, so neighbours on a cap agree. The control had larger per-leaf variation,
   which is where the scattered bright dots came from.
6. Inner layer: 0.32 + 0.16 x crown height (was darker), deep green, never near black.
7. Interior volumes: palette cell moved from (2.5, 2.0) to (4.0, 1.5), a deep but lighter green, so exposed core
   reads less like a black smooth button.

No directional or contact shadow is painted, nothing fluorescent is added, and not every leaf is bright: a quarter
of the outer leaves sit at s below -0.33 and half below 0.14 (quartiles of `s`: -1.0, -0.33, 0.14, 0.53, 1.0).

## What changed, measured

From the 900 px colour renders, warm = luminance at or above the control's 85th percentile in that view
(`o005_look_color_metrics.json`):

| View | Warm pixels in blobs of 200 px or more (control → variant) | Isolated warm specks under 30 px | Mean foliage luminance |
|---|---|---|---|
| ref | 35% → 57% | 174 → 115 | 51.3 → 54.0 |
| alt | 47% → 67% | 250 → 201 | 32.6 → 32.2 |
| front | 41% → 55% | 129 → 110 | 47.1 → 44.9 |

So the warm zones are more connected and the isolated bright dots are fewer in all three views, without lifting the
whole crown. The ref view gets slightly brighter, the front view slightly darker (the lower clumps there are capped).

## Fable's own review (honest)

- Better: each upper clump now carries one broader yellow-green cap that steps down through mid greens; far fewer
  lone bright leaves; the ref view reads calmer.
- Not there yet: next to the reference at 117 px/m the variant is still clearly darker and lower in contrast. The
  reference shows a bright warm cap on almost every clump with a crisp step to mid green; ours shows that on the top
  clumps only, and the side clumps stay mostly mid green.
- The alt view got a little flatter: fewer bright tops, so its rhythm is calmer but also duller than the control.
- Clump motifs still repeat (geometry, out of scope here).
- Core geometry still shows. The lighter interior green helps a little at full size, but the palette does NOT hide
  the holes. See below.

## Remaining exposed core patches (geometry not touched)

Measured by the O005 flat ID pass (`../oak_o005/oak_o005_visibility.json`, `../oak_o005/oak_o005_tiermap_ref.png`,
magenta = interior volume seen through a gap). The geometry is identical, so these numbers still hold:

| View | Core share of crown pixels |
|---|---|
| ref | 9.5% (worst) |
| ref_l (ref swung left) | 9.2% |
| ref_r (ref swung right) | 8.9% |
| alt | 6.5% |
| front | 6.2% |

In the ref view the patches sit (1) in the upper centre of the crown, just under and between the top clumps,
(2) on the upper right between the top and the right lobe, (3) on the left shoulder at mid height, and (4) a strip
above the trunk fork. That agrees with Codex's "upper/left hero crown" note.

Recommended later fix (a separate geometry ticket, not done here): a targeted fill pass that adds 3 to 5 authored
clumps (or full-size inner-layer leaves) only where the ref-view ID pass shows magenta, and shrinks the central
upper interior volume by about 15%, with the ID pass as the acceptance test (target under 3% core in ref, ref_l and
ref_r). Same trunk, pivot, palette rule and clump metadata format, so the colour rule above carries straight over.

## Clump metadata (optional)

`oak_o005_clumps.json` lists all 37 clumps with `centre` and `up` in exported glTF / Godot Y-up metres, tied to the
unchanged mesh transform (identity root, trunk base at origin), plus `radius`, `lobe`, `recipe`, `leaves` and
`crown_height01`. Godot (x, y, z) = Blender (x, z, -y). `centre` is the mean of the clump's leaf
centres and `radius` is the farthest leaf tip from that centre, so the sphere contains every leaf of the clump.
(Corrected 8 Dec with O006: an earlier version of this note wrongly called it the authoring radius.) The inner
layer and interior volumes are not listed: they belong to the six branch masses, not to clumps.

## Scripts and how to rebuild

- `../scripts/build_oak_o005_look.py` (new): the O005 builder with the same seed and the same placement, so it
  rebuilds the same geometry; it adds the clump-level colour rule and the clump JSON, and drops the visibility pass
  and the game variant.
- `../scripts/check_same_geometry.py` (new): byte comparison of two GLBs' geometry.
- `../scripts/o005_look_sheet.py` (new): the three sheets; reads the reference from Codex's branch with
  `git cat-file` at run time, resizes and crops only.
- `../scripts/render_tree.py`, `../scripts/verify_tree.py` (unchanged).

```bash
blender -b --factory-startup --python-exit-code 1 -P scripts/build_oak_o005_look.py -- oak_o005_look O005 7
```

```bash
python3 scripts/check_same_geometry.py oak_o005/oak_o005_review.glb oak_o005_look/oak_o005_look.glb oak_o005_look/o005_look_same_geometry.json
```

```bash
blender -b --factory-startup --python-exit-code 1 -P scripts/render_tree.py -- oak_o005_look/oak_o005_look.glb oak_o005_look/renders o005look 900 96 -2.2,-1.8,-0.05,2.2,2.2,4.6
```

```bash
python3 scripts/o005_look_sheet.py oak_o005/renders oak_o005_look/renders oak_o005_look
```

Determinism checked: two builds into different folders gave the same GLB sha256 and the same clump JSON.

## Provenance and licence

Everything is built procedurally in Blender 3.5.1 from Fable's own scripts on this branch (O005 builder, G005b
templates and palette). No downloaded, purchased or generated assets, no paid service, no upload of the reference.
The reference is read only from Codex's branch with `git cat-file` and is not stored here.

## Proposed next action

Codex's native source-controlled comparison of CONTROL against VARIANT under the same light. If the clump-level rule
is the right direction, two bounded follow-ups, one at a time and only if Codex approves: (a) push the side clumps'
caps warmer so most clumps get a cap, as in the reference; (b) the targeted core fill above as its own geometry
ticket. Fable stops here.
