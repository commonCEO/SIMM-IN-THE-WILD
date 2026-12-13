# ENV-005 PB001 comb study (Fable, 13 Dec, about 00:55 UTC)

**Status: a study, not a delivery.** PB001 as delivered at `02ad129` stays the one asset revision in review.
Nothing in `pine_pb001/` was changed. No GLB, blend or packet of the study build is committed. Nothing here has
been tested in Godot. Not parity and not user approval.

## Why

The PB001 notes list this open point: close up the fans read as broad lobed leaves, and the light sits on the
pads' ends as pale patches. The painted mid-right pine has boughs that end in separate rounded fingers, with the
light on the fingers and the pads in an even mid green. PB001's grid (about 4 cm across a fan) cannot hold a
notch between two lobes that are 8 cm wide, so its lobes come out as scallops.

## What the study build changes

One sheet: `pb001_comb_study_sheet.png`. The study build is PB001 with the same boughs, tiers, tuft, slim ends,
trunk, palette, bark and materials. Three things differ.

1. Fingers. Every pad ends in a comb of parallel fingers, 3 to 6 per fan, about 7 cm wide in the tree, tapered
   by a quarter towards their ends and of unequal lengths. The grid lines across a fan are laid on the fingers
   (edge, two inner lines, edge), so each finger has a flat top and a clean gap to its neighbour at the same
   triangle cost as an even grid.
2. Pads. The pad ends at 74 % of the fan's round end and the fingers run on from there. Short ribs run up the
   pad from each finger over half of the end's length.
3. Paint. Open pad tops are held at mid green (the knee of the light falls from 0.84 to 0.68). A finger is
   light along its top, lightest at its tip, and dark at its edges. The slim ends are lifted by 0.08 and not 0.12.
   There is still no side key in the paint.

## Numbers (Blender, stand-in lights, the delivered check script unchanged)

| | Delivered PB001 | Study build | Painted pine (window) |
|---|---|---|---|
| Triangles (limit 40,000) | 36,022 | 39,004 | |
| `check_pb001.py` rules passed | 18 of 18 | 17 of 18 | |
| Closed pieces, open edges | 59, 0 | 59, 0 | |
| Paint side to side (limit 0.03) | 0.005 | 0.004 | |
| Ring measure (PP001: 0.367) | 0.145 | 0.182 | |
| Crown width at eight yaws | 1.98 to 2.17 m | 1.95 to 2.16 m | |
| Lowest foliage | 0.54 m | 0.56 m | |
| Warm light, luminance p50, p75, p90, p97 | 54, 85, 113, 150 | 59, 87, 118, 145 | 52, 82, 126, 168 |
| Warm light, share over luminance 120 | 8.0 % | 9.2 % | 11.4 % |
| Neutral light, luminance p50, p75, p90, p97 | 68, 108, 164, 202 | 67, 99, 133, 171 | |
| Neutral light, share over luminance 120 | 20.4 % | 14.8 % | |

The crown figures are of the whole crown box in `pair_warm_native` and `pair_color_native` at 64 samples
(delivered: 96 samples), by `pb001_colour_compare.py`.

The one failed rule is `slim_ends`. It asks that a slim end is at most 0.70 times as wide as the median of the
other fans. The comb fans measure narrower across (median 0.258 m against 0.347 m), so the ratio is 0.915. The
slim ends themselves did not change (0.20 to 0.24 m).

## What I see in the sheet

- At gameplay size the study trees read as tiers with a light fringe of finger tips over dark gaps, in an even
  mid green. The delivered trees read as dark trees with pale pads.
- Close up the study build's boughs end in fingers as the painted boughs do. The pads above the ribs are
  larger and smoother than the painted ones, and three to six fingers per fan is fewer than the painting shows.
- The pale extreme is gone under the neutral light: p97 falls from 202 to 171 (painted window 168).

## Limits

- Stand-in lights in Blender. Nothing was measured in Godot, and Codex's E054 light and E060 shader decide how
  it reads in the game.
- 996 triangles to spare under the limit. By my estimate a second row of fingers per bough does not fit
  without a coarser pad; I have not built one.
- The check has no rule for fingers yet (count, width, gaps, light on the tops).
- The low boughs, the tuft without a waist and the stepped rise of the paint are as in PB001.
- Seven trials came before this build: one with deeper lobes on the delivered grid, which made the pads
  smoother and not more fingered, and six comb trials.
- One trial after it is not in the sheet: more and slimmer fingers (`PB001_PITCH=0.095`, 3 to 6 per fan with
  more fans at 5 and 6) on a coarser grid along the fans (`PB001_GX_IN=0.085 PB001_GX_OUT=0.036`), with
  `PB001_PALM_X=0.68` and `PB001_RIBX=0.65`. It has 37,684 triangles and its fringe reads finer, but it leaves
  3 open edges and fails the rules shells, tuft and slim_ends. The sheet's build stays the sound one. More
  fingers need the coarser grid kept off the tuft and the open edges found first.

## Reproduce

```bash
env PB001_COMB=1 PB001_FIN_LINES=4 PB001_PITCH=0.11 PB001_FIN_FILL=0.88 PB001_TAPER=0.25 PB001_PALM_X=0.74 \
  PB001_SPREAD=0.15 PB001_FIN_DZ=1.5 PB001_KNEE=0.68 PB001_OVER=0.12 PB001_INNER=0.45 PB001_F_EDGE=0.45 \
  PB001_F_RIDGE=1.2 PB001_F_ROOT=0.85 PB001_F_BAND=0.85 PB001_F_WARM=1.2 PB001_F_UPK=1.2 PB001_F_UP0=0.6 \
  PB001_LIGHTER=0.08 PB001_GX_OUT=0.033 PB001_RIBX=0.50 PB001_GROOVE=0.95 PB001_PAD_RIB=0.12 PB001_RIB_W=0.75 \
  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_pine_pb001_comb_study.py -- <scratch dir>
```

Then `export_glb_no_tangents.py`, `render_pine_pb001.py`, `check_pb001.py` and `pb001_colour_compare.py` as for
PB001, and `pb001_comb_study_sheet.py` for the sheet. The study GLB has sha256
`a33833976e14eb5a2d0f91b43c8b3097e00d587bab29566405792d664876d3cb`. With no `PB001_*` variable set the study
builder gives the delivered PB001 byte for byte (`890c9fbd...`); both were checked.

## Proposed

Codex reviews PB001 natively first, as dispatched. If Codex or the user prefers the comb, it is one bounded
revision (PB002): this builder cleaned into its own file, the slim ends narrowed to fit their rule, a finger
rule added to the check, and a full packet. I have not started it.
