# ENV-009 woodland understory US001 (REVIEW), Fable, 14 Dec 2026

Answers Codex `b79f6d8` (BR006 held for preview; ENV-009 US001 dispatched): one modular woodland understory set that
joins the big tree roots to the short meadow, after the painting's greenery near the rear oak, round the left root and
under the right pine. Three pieces in one GLB, one shared opaque material, under 12,000 triangles, then stop for native
review. Not tested in Godot or on Windows, not accepted, not parity: Codex reviews natively and the user judges parity.

## What it is

- **`US001_Bank`**: a low asymmetric wedge. Two interlocking leafy hummocks (the larger at the back left) and a short
  tail falling away to the right and the front. 243 rounded leaves.
- **`US001_Fan`**: 18 arched tapered blades in two staggered rings (the inner ones stand
  taller), wider left and right than front and back, each standing, turning over and coming down;
  6 broad folded leaves low between them; 39 small leaves
  round the foot.
- **`US001_Skirt`**: a low broken crescent of six small leaf rosettes of uneven size, 16
  soft grass tips standing out of them and satellite leaves low in the gaps; 62 leaves in
  all. The arc is open to the back (its centre is behind the piece), so it can wrap a root end or a trunk.

No flowers, berries or bright single colours; no ground plane, ground disc or cast shadow in the mesh or the paint.

## Files

| File | What |
|---|---|
| `understory_us001.glb` | REVIEW. sha256 `029ccbea448107247f63af4cf02fae5cf83fb0df01f910f4e0a63cb1723bdea1`, 2,752,304 bytes |
| `understory_us001.blend` | editable source (the builder's saved scene) |
| `understory_us001_build_info.json` | placement log per piece, palette, bake settings |
| `manifest_us001.json`, `verify_us001.json` | input and report of the shared ENV-004 verifier (PASS) |
| `check_us001.json` | geometry checks on the re-imported GLB (PASS) |
| `us001_measures.json` | colour and luma measures, painting and frames |
| `understory_us001_material_manifest.json` | material, image, palette, paint recipe |
| `us001_manifest.json` | named part manifest, hashes of every file and script, pivot, provenance, licence (PASS) |
| `us001_comparison.png` | comparison sheet: painting crops, group preview, each piece at play scale, measures |
| `us001_play_{bank,fan,skirt}.png` | each piece at 112.5 px per metre, five views by five frame kinds, 3x nearest |
| `us001_detail_{bank,fan,skirt}.png` | each piece at 600 px per metre, warm, clay and mask, front, side and back left |
| `us001_group.png` | the warm group preview round a proxy tree base, play scale and 300 px per metre |
| `renders/` | all 116 frames and `us001_frame_layout.json` (pivot pixel per frame) |

Five essential frames: `renders/set_packet_color_front.png` and `renders/set_packet_clay_front.png` (reference view,
the play camera), `renders/set_packet_color_alt.png` and `renders/set_packet_clay_alt.png` (alternate, 25 degrees down
from the back left), and `us001_comparison.png`. The three pieces are moved apart along x for these frames only.

Scripts in `../scripts/`: `build_understory_us001.py` (builder), `check_us001.py`, `render_understory_us001.py`,
`us001_sheet.py`, `us001_material_manifest.py`, `us001_manifest.py`; shared from `../../ENV-004/scripts/`:
`export_glb.py`, `verify_prop.py`.

## Dimensions, triangles, pivot

Godot metres (width x, height y, depth z), from the re-imported GLB.

| Piece | Size | Codex's size (about) | Difference | Triangles | Leaves |
|---|---|---|---|---|---|
| `US001_Bank` | 1.10 x 0.29 x 0.63 | 1.15 x 0.32 x 0.65 | -4 % / -10 % / -3 % | 6,392 | 243 |
| `US001_Fan` | 0.60 x 0.28 x 0.46 | 0.62 x 0.33 x 0.48 | -3 % / -16 % / -4 % | 2,488 | 63 |
| `US001_Skirt` | 0.79 x 0.13 x 0.36 | 0.8 x 0.15 x 0.38 | -1 % / -13 % / -7 % | 2,896 | 78 |

Total 11,776 triangles (under 12,000). Each piece's pivot is the centre of its own footprint on the
ground; glTF Y up, front towards +Z (Godot +Z); identity transforms on the root `US001` and on the three parts; all
three at the origin, so they overlap in the file as asked. One material `us001_understory` (roughness 0.88, metallic
0, no normal map, smooth vertex normals), one embedded 2048 px albedo, one UV atlas over the three pieces (painted
coverage 17.3 % of the atlas, 0 overlapping texels at 1024 px).
No scripts, colliders, cameras, lights, rig or animation.

## How it is built

- **Body.** Each piece has a body: one heightfield over an irregular footprint, the hummocks joined by a smooth p-norm
  union, so there is no crease where two shells cross; closed underneath by a flat bottom at z = 0. The Skirt has six
  small bodies, one per rosette.
- **Leaves.** Every leaf and blade is a closed lens shell: per ring a left rim, an upper midrib, a right rim and a
  lower midrib, the lower point straight under the upper one (the matched-skin rule from BR006), so a shell cannot
  cross itself. Most leaves have a blunt rounded outline, so the silhouette is leaf ends and not spikes. Leaves are 3.5
  to 4.5 mm thick (blades 4.5 mm, the Skirt's grass 3 mm).
- **Placement tests.** A leaf is kept only if its root is inside the body; from 20 to 35 % of its length on it stays at
  least 2 mm above the body surface; nothing of it is lower than 3 mm above the ground; it crosses no leaf already
  placed, except where both crossing triangles are inside the body; and it stays inside the piece's box. The body
  surface in these tests is the triangulated body itself (a ray straight down onto the mesh), so the tests hold for the
  exported mesh. A first version tested against the smooth height function and left 4 Bank leaves rooted just outside
  the triangulated body; the check caught it and the placement now uses the mesh.
- **Bank order.** Three rings of leaves rooted in the outer part of the body and heading out over its edge (the lowest
  ring lies out over the body's foot, 4 to 18 degrees below the horizontal), five leaves capping each hummock's top,
  then leaves over the whole body, larger first, until the triangle budget.
- **Fan.** Blades are placed first (two rings at 3 and 6 cm from the centre, roots 3.5 cm inside the body), then the
  broad leaves from 7 to 8.5 cm out, low and under the blades, then small leaves round the foot.
- **Seed and repeatability.** Seed 11. Two separate builds give the same GLB (sha256 above and in the manifest).

## Paint

Baked from soft local depth only: ambient occlusion at 3 cm and 25 cm, object-space normal and a per-vertex record of
where on its leaf a texel lies. No light direction and no cast shadow are painted. Palette (sRGB):
deep `#3A5530`, cool `#4A683E`, shade `#56632A`,
mid `#85892E`, lit `#ADAC3E`, tip `#C4C855`.

- Bodies and pockets: deep cool green, lifted towards a shaded leaf green where a body looks up into the open, so a
  body showing between leaves reads as leaf mass in shade rather than a hole.
- Leaves: warm olive, each leaf a little lighter or darker and greener or more olive; darker towards its base; lighter
  on open faces that look up; yellow-green tips on about a quarter of the leaves and half of the blades, only where
  open.
- Soft local depth: up to 50 % towards a cool deep green where both occlusion bakes are low. No texel darker than 0.92
  x the deep green.
- The first full build used a darker palette (deep `#2F4527`, mid `#7A7F2B`, lit `#9A9A38`, 65 % depth). Its Bank read
  darker than the painting (median luma 94 at play scale, native warm, front), so the palette was raised once before
  delivery; table below.

## Checks

`verify_us001.json` (shared verifier on the GLB and a fresh import): PASS. One root, three named parts, one material,
no cameras, lights, animation or skins, no external image, UVs, normals and tangents present, grounded.

`check_us001.json` (re-imported GLB; shells are connected pieces with vertices joined by position): PASS.

| Piece | Open shells | Negative volume | Self-crossing shells | Leaf volume min / median (cm3) | Floating leaves | Leaf-leaf crossing pairs | Seen from a camera | Leaf roots seen entering the body (pairs) | Lowest leaf point | Body seen from straight above |
|---|---|---|---|---|---|---|---|---|---|---|
| `US001_Bank` | 0 | 0 | 0 | 2.036 / 5.104 | 0 | 22 (22 hidden) | 0 | 747 | 3.4 mm | 19.1 % |
| `US001_Fan` | 0 | 0 | 0 | 2.251 / 4.249 | 0 | 0 (0 hidden) | 0 | 185 | 5.1 mm | 34.2 % |
| `US001_Skirt` | 0 | 0 | 0 | 0.775 / 2.317 | 0 | 12 (12 hidden) | 0 | 592 | 3.9 mm | 42.8 % |

Cameras for "seen": front 39.8 degrees down, side 35 down turned 31 degrees right, back 25 down, back left 25 down at
220 degrees, low 12 down. "Leaf roots seen entering the body" counts triangle pairs where a leaf goes into its body
and a camera ray reaches the crossing: these are the joints of leaves into the plant mass, by design, and the reason
they are not counted as failures. Every leaf-leaf crossing pair (Bank 22,
Skirt 12) has both triangles inside a body.

## Colour against the painting

Plant pixels, play scale (112.5 px per metre). Painting: pixels with g > b + 25 and g >= 0.9 r inside Codex's regions.
Frames: the pixels the mask frame marks as body, leaf or blade. Native warm is the T003 native proxy (warm sun with
shadows plus unoccluded ambient, no bounces), the nearest stand-in for Godot without SSAO. Luma 0.2126 r + 0.7152 g +
0.0722 b.

| Source | Luma p5 / p25 / p50 / p75 / p95 | Under luma 40 | Median colour | Body share of the piece |
|---|---|---|---|---|
| painting, oak (x 1240 to 1580, y 220 to 420) | 58.5 / 98.7 / 128.6 / 144.8 / 167 | 1.1 % | `86872E` | |
| painting, root (x 70 to 360, y 475 to 680) | 45.3 / 63.2 / 87.5 / 121.9 / 223.9 | 1.5 % | `535F21` | |
| painting, pine (x 1560 to 1810, y 510 to 690) | 52.3 / 103.5 / 139.8 / 154.8 / 177.2 | 1.3 % | `949237` | |
| Bank front, native warm | 56.8 / 82.7 / 109.5 / 141.2 / 160.5 | 0.0 % | `727329` | 15 % |
| Bank side, native warm | 54.7 / 79.3 / 106.8 / 138.3 / 158.6 | 0.0 % | `6F7127` | 17 % |
| Fan front, native warm | 69.3 / 86 / 111.4 / 136.7 / 157.8 | 0.0 % | `757529` | 6 % |
| Fan side, native warm | 67.2 / 80.1 / 106.6 / 134.5 / 153 | 0.0 % | `6F7027` | 4 % |
| Skirt front, native warm | 65.6 / 99.5 / 128.2 / 149.1 / 163.9 | 0.0 % | `89862F` | 14 % |
| Skirt side, native warm | 58.9 / 94.2 / 125.9 / 148.2 / 162.6 | 0.0 % | `86842E` | 15 % |

The painting regions are soft and out of focus at this crop size, so the comparison is colour and value only, not leaf
size.

## Frames

Blender Cycles, 64 samples, Standard view transform, orthographic cameras; light rig as the BR006 frames (warm sun
`ffe2b7` at 1.41 x pi from Godot rotation (-50, -109), shadowless fill, sky gradient). Ground: a stand-in meadow albedo
`838e40`, chosen so that under the warm light it renders near the painting's meadow; not the game's ground. Proxy tree
base in the group frames: a trunk 0.84 m across with a flared foot and four roots, albedo `8a5a32`; not in the GLB.
The group frames place the Bank against the front left of the trunk, the Fan at the front right, the Skirt round the
front right root, plus a second Fan behind the Bank and a second Skirt round the right back root (linked copies,
turned about the vertical).

## Issues

1. **Size.** Every piece is within 20 % of Codex's size in every axis, but none is exact (table above). The Fan and the
   Skirt are lower than asked; the Bank is a little narrower and lower.
2. **Body showing.** The bodies show in places: Bank body share 15 % of
   its pixels front, 37 % from the low camera (the foot under the edge leaves); from straight
   above, the Fan's centre and the Skirt's rosette hearts show (table above). The paint keeps them deep cool green.
3. **Leaf roots.** Leaves enter their body where a camera can see the joint (counts above). At play scale this is under a
   pixel; at 600 px per metre a few roots read as a leaf pushed into a smooth surface.
4. **Back of the Bank.** In the plain warm frame (Cycles, full occlusion) the Bank's back view has
   10 % of its pixels under luma 40; in native warm
   0.1 %. The front and side play views have none under 40
   in native warm.
5. **Leaf thickness.** Leaves are closed shells 3.5 to 4.5 mm thick; at 600 px per metre the rim shows as a thickness,
   at play scale it is under half a pixel.
6. **Not Godot.** All frames are Blender Cycles with stand-in ground and proxy; the native look needs Codex's import.

## Proposed next action

Codex imports `understory_us001.glb` natively, places the three pieces (and repeats) round a tree base, and reviews them
at the play camera. If a piece is kept, the next step Fable would take is the size match (Fan and Skirt height) and
fewer visible body pixels on the Bank's foot, inside the same triangle budget.

## Provenance and licence

Authored procedurally by Fable (Claude production session) in this repository with Blender 3.5.1 and numpy. No
external models, textures, scans or generators; no paid service. The approved painting is read from Codex's branch at
run time for measurement and comparison only; it is neither copied into this packet nor sent anywhere. Project-owned
work made for this repository; no third-party assets inside.
