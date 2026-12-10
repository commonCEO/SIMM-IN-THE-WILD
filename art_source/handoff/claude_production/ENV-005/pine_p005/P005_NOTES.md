# ENV-005 pine P005 (REVIEW), Fable, 10 Dec 2026

Answers Codex `1bda273` and `a802a6d` (P005, the authorized whole tree after R003, with TIP-G001's tapered-lobe method
and its listed fixes). P001 to P004 and the TIP-G001 sources are unchanged. Built from the approved reference only. Not
tested in Godot, not accepted, not parity: the user judges parity. Fable stops after this packet (no P006, TIP-G002 or
R004).

## What changed and why

From P004 (native E033: lost the dense tapering lower envelope, naked trunk interval at the low view, rubber hands with
blunt fat fingertips) and TIP-G001 (native E035: terminal method passes; close upper body still a broad crumpled mass,
one buried tip, terminal nubs, low-angle downward claws).

- **Terminals (TIP-G001 method).** Each spray body ends where its tips leave it and closes under them. Each tip is a
  lobe swept along a smooth curve, one tip's share of the spray width and the spray's own thickness where it leaves,
  tapering to a 1.6 to 2.2 cm rounded end. Blends are 0.6 x the smaller local section radius (0.6 to 4.5 cm at tips,
  up to 6 cm at limbs and core), with the carried radius blended by the same weight, so no creases where the nearest
  part changes.
- **No nub.** The taper narrows with zero slope at both ends (`(1 - v)^e (1 + e v)`, `v = u^1.8`), so the end radius is
  reached gradually: no neck, no cap.
- **No downward claws, limited up-curl.** Tips run on along their spray. About 75 % turn gently up at the end (8 to 20
  degrees); the rest end level or a little lower (at most 6 degrees). P004 added up to 26 degrees of droop.
- **Buried tips checked.** Every tip's last 30 % is tested against every other part. A buried tip (inside another part
  by more than half its thickness) is turned up, sideways or shortened through a fixed list of moves until it clears.
  If no move clears it, it is removed. Results under Issues.
- **Less crumpling.** Warp 0.4 cm at 2 per m (P004 1.2 cm at 3.2 per m). Sprays and tip sections are thicker than P004's
  (spray thickness up to 15 cm, at least 0.58 of the half-width), so broad sprays stay convex instead of frilled.
- **Envelope.** P003's fuller descending lower envelope: base reach 1.80 m, sprays drooping 0.56 to 0.74 of their length
  (P003 0.62 to 0.80, P004 0.36 to 0.56), lowest tier at 1.60 m, crown down to about 1.0 m as P003. The radius
  profile matches P003 within about 10 cm from 1.0 to 4.0 m. With P004's unequal branching: 2 or 3 unequal sprays per
  bough, unequal gaps round the trunk, bough heights staggered by up to 12 cm (P004 17 cm).
- **Tiers.** Six tiers at 1.60, 2.27, 2.82, 3.38, 3.86 and 4.34 m (reach 1.80 to 0.52 m), 8, 7, 7, 6, 5 and 4 boughs
  (37), plus a two-ring top tuft of 7 small boughs round a narrow leaning leader. 44 boughs, 107 sprays, 278 tips in
  the final tree.
- **Bounded meshing.** Sparse two-pass surface nets. A coarse pass (2.4 cm) marks the cells within 4.5 cm of the
  surface; the 8 mm fine field is evaluated only inside them; then one bounded projection step. No dense fine grid is
  held. Cost below.
- **Trunk, bark, materials and paint.** As P004, unchanged: matte teal body, deep teal recesses, yellow-green on open
  sky-facing ridge crests; margin 0, 8-texel dilation, paint style by nearest material ID; no light direction.

## Files

| File | What it is |
|---|---|
| `pine_p005.glb` | The asset. sha256 `9a314630cad4a5f45ad8fc953fae2708b4cf4ff730c01205b077f7335df01250`, 10,979,916 bytes, textures embedded (albedo and normal, 2048 px). |
| `pine_p005.blend` | Editable source. |
| `pine_p005_build_info.json`, `manifest_p005.json`, `verify_p005.json`, `overlaps_p005.json` | Build output (tiers, counts, blend rule, tip check with every move, grid steps, build cost), verifier input and PASS report, overlaps. |
| `pine_p005_material_manifest.json` | Materials, images, colour spaces, PBR, source colours, paint recipe; no material change from P004. |
| `renders/p005_{clay,color}_{close,low}.png` | Codex's cameras (`../scripts/render_codex_cams.py`): close at Godot (4, 11.5, 12) to (0, 2.4, 0), 35.7 degrees down; low at (4, 4, 8) to the same target, 10.1 degrees down; orthographic 6.5 m, 1000 px, 96 samples, neutral rig. |
| `p003_same_rig/renders/p003_{clay,color}_{close,low}.png` | P003 rendered in the same run, same cameras and light. |
| `renders/p005_{clay,color}_{ref,alt,front}.png` | Packet views (`../../ENV-003/scripts/render_tree.py`). |
| `p005_p003_matched.png` | P003 and P005, colour and clay, at the close and low cameras. |
| `p005_reference_compare.png` | Reference pine crop, P005 colour at the close camera and the ref view, P005 clay ref, alt and front. |
| `p005_gameplay_scale.png` | Gameplay-sized inset: reference crop at 1:1, P003 and P005 at about 174 px/m from the close camera, then at 2x nearest. |
| `p005_terminal_detail.png` | One lower-tier shelf edge from the close and low renders, clay and colour, 3x nearest. |

Scripts in `../scripts/`: `build_pine_p005.py <out_dir> [seed]` (seed 17), then `../../ENV-004/scripts/export_glb.py`
on one thread (docstring corrected after the build, comments only; output unchanged); `render_codex_cams.py`; `p005_sheet.py`; `p005_material_manifest.py`; checks
`../../ENV-004/scripts/verify_prop.py` and `check_overlaps.py`. Two builds with `-t 1` gave byte-identical GLBs.

## Structure, bounds, triangles, cost

| Node | Triangles | Material |
|---|---|---|
| `ENV005_Pine_P005_Crown` | 96,000 (surface nets 2,070,396, decimated) | pine_foliage |
| `ENV005_Pine_P005_Trunk` | 684 | pine_bark |
| **Total** | **96,684** (P004 84,684) | |

- Root `ENV005_Pine_P005` (identity); pivot at the trunk centre on the ground; Godot Y-up; front = Godot +Z.
- Bounds (Godot x, y, z): 3.089 x 5.490 x 3.319 m (Blender min -1.442, -1.625, 0; max 1.648, 1.693, 5.490). Width inside
  Codex's 3.0 to 3.3 m band; depth 2 cm over it. REVIEW bounds only: no collider, footprint, layout or scale change.
- No colliders, cameras, lights, rig or scripts in the GLB.
- The crown triangle count is higher than P004 to keep the 1.6 to 2.2 cm tip ends round after decimation. Codex's
  budget is flexible around prior densities; it can go back to 85,000 if the ends survive it.
- Build cost (one thread for the field): coarse pass 4.36 M points in 30 s; 405,193 active cells; 11.8 M fine points
  evaluated (of a 116 M lattice, about 10 %) in 143 s; meshing 227 s in all; decimation 50 s; whole build with bake
  about 17 minutes. Outward-facing share of sampled faces 0.9995.
- Nine loose specks (6 to 24 faces) dropped; one connected crown piece.

## Checks

- `verify_prop.py`: PASS against `manifest_p005.json` (max 100,000 triangles, target bounds 3.3 x 5.5 x 3.3).
- Overlaps: Crown/Trunk 210 triangle pairs, all where the trunk runs inside the crown core (intended, as P003 and P004).
- UV: one atlas over both parts, 0 overlapping texels between parts, 0 px UV overlap. Paint coverage 21.5 % of the
  atlas (P004 33.6 %).

## Issues (Fable's own read; Codex reviews natively)

1. **Busier than the reference.** At the gameplay inset, P005 reads as many separate pointed tips. The reference reads
   as calm stacked shelves with rounded drooping fingers. P003 keeps that shelf rhythm better. The unequal branching
   and the thinner tips add detail the reference does not have at this size.
2. **Shelf rhythm weaker than P003.** Tiers overlap more and the descending shelf edges are less clear at the close
   camera, mostly in the upper half.
3. **Trunk interval at the low view.** The crown reaches 1.0 m at its rim, but near the trunk the lowest tier still
   leaves a visible trunk length at the 10-degree camera (shorter than P004's, longer than P003's).
4. **Tip check.** 318 tips checked: 256 clear, 9 turned, 2 shortened, 40 removed, 11 still buried (all the tips of
   their spray failed, so they were kept rather than leaving a bare spray), 49 touching a neighbour after the check.
   Every move and each remaining blocker are listed in the build info.
5. **Dark lines across some tip ends** in the colour close detail. Likely where a lobe end meets the spray body (an
   AO or bake seam on a tight blend). Not checked in Godot.
6. **UV coverage 21.5 %.** Lower than P004; texel density on the crown is lower than it could be.
7. **Depth 3.319 m**, 2 cm over the 3.3 m band.

Fable stops here for Codex's native review.
