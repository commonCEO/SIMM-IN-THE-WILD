# ENV-009 meadow wildflowers WF001 (REVIEW), Fable, 14 Dec 2026

Answers Codex `40f4c12` (US001 held as delivered; ENV-009 WF001 dispatched): one small modular wildflower set after
the painting's loose white and blush drifts (x 470 to 660, y 135 to 305 and x 460 to 600, y 820 to 990), the tiny gold
clusters below the rear oak and the cornflower blue at x 1690 to 1810, y 570 to 665. Four pieces in one GLB, one
shared opaque material, under 10,000 triangles, then stop for native review. Not tested in Godot or on Windows, not
accepted, not parity: Codex reviews natively and the user judges parity.

## What it is

- **`WF001_Cream`**: an open drift along a diagonal, three tufts; 6 cream heads with six
  rounded petals (three of them on one branched stem), 4 buds, 19
  soft oval basal and stem leaves.
- **`WF001_Blush`**: two loose groups leaning away from each other; 5 blush heads with five
  petals on separate leaning stems, 3 buds, 12 leaves.
- **`WF001_Gold`**: a low spreading mat of four small tufts; 8 small deep gold cups in forked
  twos and threes, 5 buds, 20 small round leaves.
- **`WF001_Blue`**: a compact upright clump leaning one way; 5 cornflower-blue heads with seven
  petals, 4 buds, 15 narrow leaves, some on the stems.

Every open head is a shallow cup of rounded petals with a raised warm centre; the heads nod at different angles, so
from the play camera some face the camera, some look sideways and a few show their backs. No hero bloom, no purple,
no rows, no ground pad, no cast shadow in the mesh or the paint.

## Files

| File | What |
|---|---|
| `wildflowers_wf001.glb` | REVIEW. sha256 `16a42e5123ea6314ac8ad6bcf382cd6a0fb13b952534ef92a6d199e2aa571018`, 2,450,104 bytes |
| `wildflowers_wf001.blend` | editable source (the builder's saved scene) |
| `wildflowers_wf001_build_info.json` | placement log per piece, head sizes, palette, bake settings |
| `manifest_wf001.json`, `verify_wf001.json` | input and report of the shared ENV-004 verifier (PASS) |
| `check_wf001.json` | geometry checks on the re-imported GLB (PASS) |
| `wf001_measures.json` | colour and luma measures, painting and frames |
| `wildflowers_wf001_material_manifest.json` | material, image, palette, paint recipe |
| `wf001_manifest.json` | named part manifest, hashes of every file and script, pivot, provenance, licence (PASS) |
| `wf001_comparison.png` | comparison sheet: painting crops, group test, each piece at play scale, measures |
| `wf001_play_{cream,blush,gold,blue}.png` | each piece at 112.5 px per metre, four views by four frame kinds, 3x nearest |
| `wf001_detail_{cream,blush,gold,blue}.png` | each piece at 600 px per metre, warm, clay and mask, four views |
| `wf001_group.png` | the group test next to US001 in a proxy meadow, play scale and 300 px per metre |
| `renders/` | all 126 frames and `wf001_frame_layout.json` (pivot pixel per frame) |

Five essential frames: `renders/set_packet_color_front.png` and `renders/set_packet_clay_front.png` (reference view,
the play camera), `renders/set_packet_color_alt.png` and `renders/set_packet_clay_alt.png` (alternate, 25 degrees down
from the back left), and `wf001_comparison.png`. The four pieces are moved apart along x for these frames only.

Scripts in `../scripts/`: `build_wildflowers_wf001.py` (builder), `check_wf001.py`, `render_wildflowers_wf001.py`,
`wf001_sheet.py`, `wf001_material_manifest.py`, `wf001_manifest.py`; shared from `../../ENV-004/scripts/`:
`export_glb.py`, `verify_prop.py`.

## Dimensions, triangles, pivot

Godot metres (width x, height y, depth z), from the re-imported GLB. Codex's range: 0.30 to 0.55 m across, 0.12 to
0.25 m tall, 3 to 8 readable heads.

| Piece | Size | Across (larger side) | Tall | Triangles | Heads | Buds | Stems | Leaves |
|---|---|---|---|---|---|---|---|---|
| `WF001_Cream` | 0.42 x 0.22 x 0.30 | 0.42 | 0.22 | 2,272 | 6 | 4 | 10 | 19 |
| `WF001_Blush` | 0.35 x 0.16 x 0.27 | 0.35 | 0.16 | 1,626 | 5 | 3 | 8 | 12 |
| `WF001_Gold` | 0.42 x 0.13 x 0.23 | 0.42 | 0.13 | 1,938 | 8 | 5 | 13 | 20 |
| `WF001_Blue` | 0.30 x 0.21 x 0.24 | 0.30 | 0.21 | 2,100 | 5 | 4 | 9 | 15 |

Total 7,936 triangles (under 10,000). Each piece's pivot is the centre of its own footprint on the
ground; glTF Y up, front towards +Z (Godot +Z); identity transforms on the root `WF001` and on the four parts; all
four at the origin, so they overlap in the file as asked. One material `wf001_wildflowers` (roughness
0.85, metallic 0, specular 0.2, no normal map, smooth vertex normals), one embedded
2048 px albedo, one UV atlas over the four pieces (painted coverage
18.6 % of the atlas, 0 overlapping texels at 1024 px, 10 px
dilation). No scripts, colliders, cameras, lights, rig or animation.

## How it is built

- **Head.** One closed shell. The upper skin is a cupped, scalloped corolla: N rounded petals (Cream 6, Blush 5, Gold
  5, Blue 7), each sampled at its notch, shoulders and tip, petal lengths a little uneven and the rim a little higher
  or lower at the tips, round a raised centre dome. The lower skin is the back of the petals and a rounded calyx under
  the centre where the stem enters. Every lower point is straight under an upper point (the matched-skin rule from
  ENV-007 BR006), so the shell cannot cross itself. The notches are shallow (petal notch at 64 to 80 % of the radius)
  and the cups deep enough that a head reads as a rounded flower and not a star; a first preview with deeper notches
  read as starbursts and was changed before the build.
- **Stem.** A square tube (1.4 to 3 mm across the flats, thinner towards the head and on pedicels) along a cubic curve, leaning from the ground and turning at
  the top into the head's axis, so the flower nods; its top sits inside the head's calyx. A forked stem's pedicel
  starts inside its parent stem.
- **Bud.** A five-sided closed spindle on a short pedicel, from a stem or from the ground.
- **Leaf.** A closed lens shell as in US001: Cream and Blush soft ovals, Gold small rounds, Blue narrow lances; basal
  leaves round each tuft 5 to 9 mm above the ground at the root, a few stem leaves.
- **Placement tests.** A part is kept only if it crosses nothing but its own parent (a head its stem, a pedicel its
  stem, a bud its pedicel, a stem leaf its stem), or, in the crown of one tuft below 2 cm, a leaf and a stem or two
  stems; it stays inside the piece's box; a head keeps clear of the other heads. The tests are BVH overlap tests on
  the triangulated parts. Kept and refused per piece: Cream 29 of 50,
  Blush 20 of 82, Gold 33 of
  61, Blue 24 of 37.
- **Ground.** Only stem feet touch the ground (their first ring at z = 0); every other vertex is 2 mm or more above it.
  No ground pad.
- **Seed and repeatability.** Seed 7. Two separate builds, each re-exported single-threaded, give the same
  GLB: `16a42e5123ea6314ac8ad6bcf382cd6a0fb13b952534ef92a6d199e2aa571018` and `16a42e5123ea6314ac8ad6bcf382cd6a0fb13b952534ef92a6d199e2aa571018` (equal).

## Paint

Baked from soft local depth only: ambient occlusion at 3 cm and 25 cm, object-space normal and per-vertex records of
the part, the place on the part and the skin. No light direction and no cast shadow are painted. Palette (sRGB):

| Petals | Base | Middle | Rounded end | Back | Centre | Centre ring |
|---|---|---|---|---|---|---|
| Cream | `#D8C9A4` | `#EADFC6` | `#F2EBDB` | `#D6D0B6` | `#D9A230` | `#B9782A` |
| Blush | `#D98C86` | `#EBB3AC` | `#F4D2CF` | `#EAD5CB` | `#D8A43A` | `#B87A2C` |
| Gold | `#D5A724` | `#E4CA36` | `#EDDC56` | `#DCCF60` | `#B9761A` | `#9E6418` |
| Blue | `#356FD3` | `#4B90F0` | `#68A9F8` | `#7EAEE8` | `#E0C060` | `#C79A3C` |

Greens: stem foot `#4E6A2A`, stem top `#6A8A34`, calyx `#6E8C38`, leaf `#748C38` and
`#7E8E30`, lit leaf `#9DB04C`, leaf shade `#556E2E`, deep `#3E5A30`.

- Petal fronts: deeper colour at the base, lighter towards the rounded ends, a warm gold centre with a darker ring;
  shaded only lightly by the cup (0.86 to 1.0).
- Petal backs: paler than the front, turning green over the calyx, so a head seen from behind reads as a flower back
  and not a dark disc.
- Stems and leaves: soft greens close to US001's, up to 45 % towards the deep green where both occlusion bakes are low.
  No texel darker than 0.92 x the deep green.
- Changed twice before delivery. After the first build the gold backs read muddy and the blush back mauve, so the
  backs were made paler, the calyx area smaller and the depth darkening weaker. After the first full render set
  (96 samples, all frames) the play-scale head medians, native warm, front, were Blue `728696` against the painting's
  `5E8CB2` and Gold `CE9B2B` against `CAB73B`: Blue grey-blue, Gold orange. Blue petals were moved the full way in
  linear light (base `416AB2` to `356FD3`, middle `5C8ACE` to `4B90F0`, end `7CA3DA` to `68A9F8`, back `92A9CC` to
  `7EAEE8`), Gold half way (base `D79A1E` to `D5A724`, middle `E6BA2E` to `E4CA36`, end `EFCB4A` to `EDDC56`, back
  `DCC65A` to `DCCF60`), and the Blush base and middle made a little warmer (`D98C92` to `D98C86`, `EBB3B4` to
  `EBB3AC`) against a lilac shade. Geometry did not change. The table below is from the rebuilt GLB.

## Checks

`verify_wf001.json` (shared verifier on the GLB and a fresh import): PASS. One root, four named parts, one material,
no cameras, lights, animation or skins, no external image, UVs, normals and tangents present, grounded.

`check_wf001.json` (re-imported GLB; parts are connected pieces with vertices joined by position): PASS.

| Piece | Open shells | Negative volume | Self-crossing shells | Crossings that are not joints | Parts not attached | Joint crossings a camera sees (triangle pairs) | Lowest non-stem point | Stem feet on the ground |
|---|---|---|---|---|---|---|---|---|
| `WF001_Cream` | 0 | 0 | 0 | 0 | 0 | bud-stem 36, head-stem 17, leaf-stem 40, stem-stem 54 | 2.6 mm | 4 |
| `WF001_Blush` | 0 | 0 | 0 | 0 | 0 | bud-stem 26, head-stem 30, leaf-stem 40, stem-stem 20 | 3.9 mm | 6 |
| `WF001_Gold` | 0 | 0 | 0 | 0 | 0 | bud-stem 62, head-stem 74, leaf-stem 65, stem-stem 53 | 2.4 mm | 6 |
| `WF001_Blue` | 0 | 0 | 0 | 0 | 0 | bud-stem 43, head-stem 14, leaf-stem 53, stem-stem 25 | 2.9 mm | 6 |

Cameras: front 39.8 degrees down (the play camera), side 35 down turned 31 degrees right, back 25 down, alt (back
left) 25 down at 220 degrees, low 12 down. A joint is a crossing between a part and its parent: a stem going into its
head's calyx, a pedicel into its stem, a leaf or stem into the crown. They are counted, not failed; the seen counts
are triangle pairs a camera ray reaches. The checks fail on an open, negative or self-crossing shell, a crossing that
is not a joint, a part not attached to its parent, a non-stem vertex below 2 mm, or a lowest point not at z = 0.

Heads (diameter from the re-imported mesh; size in pixels at 112.5 px per metre, min / median / max; back share is
the share of the seen head area that is petal back, from the back and alt cameras):

| Piece | Head diameter (cm) | Front px | Side px | Within 4 to 9 px | Back share, back / alt |
|---|---|---|---|---|---|
| `WF001_Cream` | 5.7 to 6.9 | 5.63 / 6.02 / 6.92 | 5.25 / 5.83 / 6.36 | 6 + 6 of 12 | 88 % / 50 % |
| `WF001_Blush` | 5.0 to 5.8 | 4.77 / 5.21 / 5.71 | 4.57 / 5.00 / 5.31 | 5 + 5 of 10 | 48 % / 35 % |
| `WF001_Gold` | 4.2 to 5.3 | 4.17 / 4.46 / 5.2 | 3.84 / 4.28 / 5.37 | 8 + 6 of 16 | 89 % / 70 % |
| `WF001_Blue` | 5.7 to 6.3 | 5.21 / 5.68 / 6.09 | 5.39 / 5.63 / 5.99 | 5 + 5 of 10 | 60 % / 78 % |

A head counts as seen when 40 % or more of it is seen. Every head is seen from every camera except: Cream 1 of 6 from the side.

## Colour against the painting

Play scale (112.5 px per metre), front camera. Painting: flower pixels by colour inside the regions (the selections
are in `wf001_measures.json`). Frames: the pixels the mask frame marks as head or leaf. Native warm is the T003 native
proxy (warm sun with shadows plus unoccluded ambient, no bounces), the nearest stand-in for Godot without SSAO. Luma
0.2126 r + 0.7152 g + 0.0722 b.

| Source | Pixels | Luma p5 / p25 / p50 / p75 / p95 | Median colour |
|---|---|---|---|
| painting cream heads, drift (x 470 to 660, y 135 to 305) | 114 px | 151.2 / 153.1 / 157.5 / 162.7 / 170.5 | `AE9B86` |
| painting cream heads, low drift (x 460 to 600, y 820 to 990) | 873 px | 158.6 / 184.3 / 202.4 / 218.9 / 238.6 | `D9CD94` |
| `WF001_Cream` heads, front, native warm | 120 px | 165.5 / 190.6 / 212.5 / 224.5 / 235.9 | `F0D29A` |
| `WF001_Cream` heads, front, warm | 120 px | 158.4 / 183 / 203.6 / 220 / 230.3 | `E9CA94` |
| painting blush heads, drift (x 470 to 660, y 135 to 305) | 656 px | 124.3 / 134 / 142.3 / 151.6 / 163.9 | `A08B77` |
| painting blush heads, low drift (x 460 to 600, y 820 to 990) | 1560 px | 148.9 / 179.2 / 196.2 / 212.4 / 228.5 | `DAC47E` |
| `WF001_Blush` heads, front, native warm | 65 px | 117.6 / 163 / 172.9 / 187.8 / 202 | `E5A27F` |
| `WF001_Blush` heads, front, warm | 65 px | 105.4 / 152.3 / 169.3 / 181.3 / 196.4 | `E29E79` |
| painting gold heads, gold (Fable's box) (x 1480 to 1640, y 380 to 520) | 1207 px | 157.7 / 168.2 / 176.9 / 187.5 / 204.5 | `CAB73B` |
| `WF001_Gold` heads, front, native warm | 88 px | 128.8 / 143 / 164.5 / 193.4 / 211.2 | `CCA72F` |
| `WF001_Gold` heads, front, warm | 88 px | 117.6 / 128.9 / 157.2 / 186.1 / 204.6 | `C29D2D` |
| painting blue heads, blue (x 1690 to 1810, y 570 to 665) | 394 px | 69.9 / 95.4 / 132 / 169.2 / 200.5 | `5E8CB2` |
| `WF001_Blue` heads, front, native warm | 74 px | 119.5 / 125.6 / 133.8 / 144.4 / 152.3 | `688AAE` |
| `WF001_Blue` heads, front, warm | 74 px | 113.2 / 120.9 / 130.4 / 139.6 / 146.5 | `6486A6` |
| painting leaf green, drift | 19792 px | 43.4 / 54.4 / 61.7 / 71.5 / 88.7 | `35441A` |
| painting leaf green, gold (Fable's box) | 18810 px | 74.5 / 114.7 / 136.6 / 150.4 / 190.1 | `908F35` |
| painting leaf green, blue | 8380 px | 48 / 78.5 / 110.2 / 144.6 / 188.9 | `6C7628` |
| `WF001_Cream` leaves, front, native warm | 159 px | 86.3 / 104 / 121.5 / 135.3 / 150.6 | `778230` |
| `WF001_Blush` leaves, front, native warm | 62 px | 90.7 / 111.8 / 128 / 140.1 / 151.9 | `7E8832` |
| `WF001_Gold` leaves, front, native warm | 109 px | 93.7 / 107.7 / 125.5 / 137.9 / 149.9 | `7B8630` |
| `WF001_Blue` leaves, front, native warm | 71 px | 96.9 / 120.8 / 135.2 / 143 / 151.5 | `888F35` |

Head share of the plant's pixels from the front: Cream 43 %, Blush 51 %,
Gold 45 %, Blue 51 %. The painting's flowers are soft dabs a few pixels
across, so the comparison is colour and value only, not petal shape.

## Frames

Blender Cycles, 96 samples, Standard view transform, orthographic cameras; light rig as the US001 frames (warm sun
`ffe2b7` at 1.41 x pi from Godot rotation (-50, -109), shadowless fill, sky gradient). Ground: the stand-in meadow
albedo `838e40` of the US001 frames; not the game's ground. Group test (not in the GLB): the US001 GLB as delivered,
the proxy tree base of the US001 frames, patches of proxy grass (thin tapered blades 5 to 11 cm, albedo `7d8c3a`) with
clear ground between, and the four drifts with a second Gold and a second Cream (linked copies, turned), in and beside
the grass.

## Issues

1. **Gold from the side.** All 8 Gold heads are 4.17 to 5.2 px from the front, but from the side camera
   2 of them measure 3.84 and 3.88 px, under the 4 px floor, because they nod
   away from that camera. Gold is the smallest flower by Codex's ask ("tiny gold clusters").
2. **Stems at play scale.** Stems are 1.4 to 3 mm thick, under half a pixel at 112.5 px per metre, so at play scale
   the heads read as floating over the leaves with faint stems. The painting shows no stems at this size either.
3. **Joints from behind.** From the back and alt cameras the stem can be seen entering the calyx (head-stem triangle
   pairs seen: Cream 17, Blush 30, Gold 74, Blue 14). At play scale this is under a pixel; at 600 px per metre it reads as a stem pushed
   into a smooth calyx.
4. **Square stems.** Stems are square tubes with smooth normals; at 600 px per metre a stem's edge can show as a
   flat face. At play scale it is under a pixel.
5. **Leaf and petal thickness.** Leaves are closed shells about 3 mm thick; Cream, Blush and Blue petals are 2 to 3 mm
   thick at half the radius and meet in an edge at the rim; Gold heads are a solid cup over a cone-shaped back. At 600
   px per metre a leaf rim shows as a thickness; at play scale it is under half a pixel.
6. **Shaded heads.** In the warm frames at 600 px per metre one Blush head (the lowest of the left group) still turns
   faintly lilac on its shaded side, where the pink meets the blue sky fill, after the warmer base; two Gold heads
   that face away read a darker gold, because the camera sees their backs in shade. At play scale each is a few
   pixels and neither reads as a purple silhouette, but Codex asked for none, so it is listed.
7. **Colour still apart from the painting.** After the palette change the Blue head median is `688AAE` (painting
   `5E8CB2`), Gold `CCA72F` (painting `CAB73B`, moved half way on purpose, because the painting's
   gold region is blurred into green); Cream and Blush heads are lighter and more saturated than the far drift's
   blurred dabs and close to the low drift's. The painting's selections mix flower and blur, so these are guides,
   not targets.
8. **Painting regions.** The gold region box (x 1480 to 1640, y 380 to 520) is Fable's choice round the clusters
   below the rear oak; Codex named the clusters without coordinates.
9. **Not Godot.** All frames are Blender Cycles with stand-in ground, proxy grass and proxy tree base; the native look
   needs Codex's import.

## Proposed next action

Codex imports `wildflowers_wf001.glb` natively, scatters the four pieces (and repeats) in and beside grass patches
next to US001, and reviews them at the play camera. If a piece is kept, the next step Fable would take is any change
to head size, count or colour Codex names from the native view, inside the same triangle budget; Gold heads could
nod less away from the side camera at no triangle cost.

## Provenance and licence

Authored procedurally by Fable (Claude production session) in this repository with Blender 3.5.1 and numpy. No
external models, textures, scans or generators; no paid service. The approved painting is read from Codex's branch at
run time for measurement and comparison only; it is neither copied into this packet nor sent anywhere. Project-owned
work made for this repository; no third-party assets inside.
