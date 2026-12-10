# ENV-005 TIP-G001: two-spray clay method gate (Fable)

Answers Codex `b02102c` (TIP-G001 approved). Geometry gate only: one limb with two unequal sprays, built P004's way
(baseline) and with the proposed tip method (candidate). No full tree, no P005, no texture bake, no new counts,
rotations or paint. P001 to P004 unchanged. Stop here for Codex's native clay review.

## Files

| File | What |
|---|---|
| `tip_gate_g001_baseline.glb` / `.blend` | P004 construction, unchanged, 5,222 triangles |
| `tip_gate_g001_candidate.glb` / `.blend` | proposed construction, 6,000 triangles |
| `tip_gate_g001_{variant}_build_info.json` | construction parameters, grid, counts, the seven tip paths |
| `tip_gate_g001_{variant}_measure.json` | checks and tip measurements on the re-imported GLB |
| `manifest_g001.json` | parts, units, axes, pivot, bounds, hashes, provenance, licence |
| `renders/{base,cand}_{close,low,close_game,low_game,detail_close,detail_low}.png` | neutral clay, same rig |
| `tip_gate_g001_matched.png` | baseline and candidate at both agreed cameras, framed on the branch, plus tip detail |
| `tip_gate_g001_gameplay.png` | the branch at the exact agreed cameras (6.5 m orthographic, 1000 px), 1:1 and 3x |

Scripts in `../scripts/`: `build_tip_gate_g001.py` (both variants; run with `blender -t 1`), `measure_tip_gate.py`,
`render_tip_gate.py`, `tip_gate_sheet.py`.

## Source branch (same for both)

The builder runs `build_pine_p004.py`'s own crown set-up (seed 17, everything before its mesher, code unchanged)
and takes bough 2: tier 1, limb base about 2.11 m up, azimuth 174 degrees. It splits into two unequal sprays,
1.07 m and 0.64 m long (0.69 m and 0.47 m wide), with 4 and 3 tips. A 0.6 m piece of P004's trunk core is fused in
so the root join reads as in the tree; it is context, not part of the method. Both variants use the same limb,
spray axes and tip paths (ridge start P0, leaving point P1, P2, end P3), so the branch envelope is the same: bounds
1.37 x 0.92 x 0.92 m (Blender x, y, z) for the candidate against 1.47 x 0.99 x 0.92 m for the baseline (the
baseline's fat tip ends reach further past the same path ends).

## Construction

Baseline (P004, unchanged): a spray body (leaf outline, convex arch, thick rounded section ending at 0.38 of its
width), plus each tip as a chain of three round cones, radius r = 8.9 to 12.2 cm on this bough, ending at 0.46 to
0.60 r (4.7 to 6.3 cm). Tips smooth-unioned into the body with a 4.5 cm blend, parts with 4 cm, 1.2 cm warp,
1.6 cm grid, then the same decimation ratio as the P004 crown (84,000 / 525,436).

Candidate:

1. Each spray body keeps P004's axis, leaf outline, arch and thickness up to where its tips leave it (the mean of
   their leaving points), narrows over its last 45 % (to 0.45 of its width and 0.55 of its thickness) and closes
   there under the tips. The spray divides into its tips instead of ending in a broad blunt rim.
2. Each tip is a lobe swept along a smooth curve through the same P0 to P3. Where it leaves the spray it has one
   tip's share of the spray width (half width 1.15 x the body half width / number of tips, 6 to 12 cm) and the
   spray's own thickness there (0.8 x the body half thickness). From there it tapers along its own length to an end
   radius of 1.0 to 1.5 cm with a rounded cap. Width follows (1 - u^3)^0.75 and thickness (1 - u^2.2)^0.85, so the
   lobe stays full and then narrows near its end like a pointed leaf, not a cone.
3. Blends follow the local size: k = 0.6 x the smaller local section radius, 0.6 cm minimum, 4.5 cm maximum for
   tips and 6 cm for limb, spray and core joins. So joins stay thick and the valleys between tip ends stay open.
   The carried radius is blended with the same weight as the union, so k never jumps where the nearest part changes
   (a jump left crease lines in an earlier try).
4. The warp is scaled by local size: the full 1.2 cm on thick parts, down to 0.36 cm at the ends, so it cannot
   pinch an end off.
5. One 5 mm field over the branch, evaluated only near the surface: a 2 cm coarse pass marks every coarse cell
   within 6 cm of the surface or crossing it, plus one cell of slack. That is 3,792,028 of 34,072,885 grid points.
   Surface nets gives 283,292 triangles, then the same collapse decimation down to 6,000.

No whole-tree adaptive mesher was built: the gate field is one block with a near-surface mask.

## Measured (on the re-imported GLBs; `measure_tip_gate.py`)

Terminal radius is the median section radius 1, 2 and 4 cm back from the actual apex. The apex is where a ray
along the tip's end direction leaves the surface. The section is measured with 16 rays across the tip, from a centre
re-estimated from the hits.

| Tip (spray, tip) | baseline 1 / 2 / 4 cm | candidate 1 / 2 / 4 cm |
|---|---|---|
| 0, 0 | 3.4 / 5.9 / 8.7 cm | 1.29 / 2.00 / 3.40 cm |
| 0, 1 | joined (5.7 / 6.8 / 8.4) | 1.16 / 2.18 / 3.42 cm |
| 0, 2 | joined (9.6 / 9.7 / 10.3) | 1.27 / 2.11 / 3.70 cm |
| 0, 3 | 8.4 / 9.5 / 10.9 cm | 1.23 / 2.05 / 3.58 cm |
| 1, 0 | joined (7.0 / 7.4 / 6.1) | hidden inside the long spray (see issues) |
| 1, 1 | 3.0 / 4.1 / 4.9 cm | 1.16 / 2.08 / 3.40 cm |
| 1, 2 | 6.5 / 7.4 / 9.5 cm | 1.23 / 2.57 / 4.61 cm |

"Joined": on the baseline, three tips' end rays run on 19 to 25 cm past their path end inside neighbouring tips,
so those tips have no end of their own. Their numbers are the merged mass.

Between neighbouring tips of the same spray (5 pairs):

| | baseline | candidate |
|---|---|---|
| Clear gap 3 cm behind the apexes | 0, 0, 0 (joined), 22.5, 6.5 cm | 4.4, 6.1, 6.0, 14.2, 8.4 cm (minimum 4.4 cm) |
| Gap between the tips' P2 points (mid-tip) | 0 for all (joined there) | 0 for all (joined there, as intended) |
| Valley at P2, depth below the lower crest | -0.8, -0.5, -0.8, 3.3, -0.7 cm | 1.1, 0.2, 0.7, 4.1, -0.2 cm |

A negative valley means the surface midway between two tips is higher than the lower crest: no groove. The baseline
has one groove in five pairs; the candidate has four, all shallow except one (1 to 4 cm deep).

Triangles: baseline 5,222. Candidate 283,292 from the 5 mm field, delivered at 6,000. A 12,000-triangle build of
the same field measured within 1 mm on every tip radius and gap and looked the same in the detail renders, so the
fine field is needed before decimation, not after. For a whole tree that suggests a crown near P004's 84,000
triangles. That is an estimate from one bough, not a measurement.

Checks: both GLBs have one root and one Branch mesh, an identity root, one connected piece, and no cameras,
lights, animations, skins or external images. Both builds are deterministic with `blender -t 1`: two runs each gave
byte-identical GLBs (sha256 in `manifest_g001.json`). No loose pieces were dropped by the mesher in either variant.

## Fable's own review (Blender clay, not native)

- Candidate: the sprays now divide into tapered, softly pointed lobes, and there is air between tip ends at the
  close camera. The joins at the limb and spray roots stay thick. No flat shells, detached fingers or beads in the
  delivered build. In the tip detail the ends read like pointed leaf tips; at the low camera most still droop, as
  P004 authored them.
- Baseline: reproduces the P004 paw. Fat round fingers 6 to 10 cm across at the end, joined to each other, no
  grooves.
- Gameplay size: at 154 px/m the candidate's tips are a few pixels wide. They read as a lighter, more broken edge
  rather than individual tips; the baseline reads as one lump.

## Issues (honest list)

- Small nub at some lobe ends: the steep final taper meets the 1.2 cm cap and leaves a little point, visible in the
  tip detail at both cameras. A gentler last few cm would fix it; not done in this gate.
- One candidate tip (small spray, tip 0) ends inside the long spray: P004's path for it runs into the other spray.
  The candidate makes this visible because tips are thin now; on the baseline it was simply merged. A whole tree
  would need tip paths checked against neighbouring sprays.
- Mid-tip valleys are shallow (0.2 to 1.1 cm on three pairs). The tips separate near their ends but are still one
  mass at P2. Deeper valleys would need the lobes to leave the body earlier, which changes the authored layout.
- Most tips droop as P004 authored them (about a quarter curl up). At the low camera some still read a little like
  hanging claws, less than the baseline's paws. The gate kept P004's directions on purpose.
- The 1.2 cm warp still crumples the thick upper body near the limb on both variants (P004's look, unchanged).
- The trunk stub is a context piece with rounded ends; it is not part of either method.
- Neutral Blender clay under one sun. Not tested in Godot or on Windows; not accepted; not parity.

## Proposed next action

Codex's native clay review of both GLBs at the agreed cameras. If the candidate's construction passes, a whole-tree
pass would need: tip paths checked so no tip ends inside another spray, the last few centimetres of taper softened
(no end nub), and the gate's near-surface 5 mm field run per bough, all on P003's lower envelope and P004's unequal
branching. Not started: no TIP-G002, no P005 without Codex's go-ahead.
