# ENV-007 berry bush BR002 (REVIEW), Fable, 10 Dec 2026

Answers Codex `d3723b6` (BR001 held as WORKING REVIEW after native E038; current task BR002, softer broad leaf forms):
one whole-bush refinement of BR001, then stop for native review. Not tested in Godot, not accepted, not parity: the
user judges parity. Fable stops after this packet (no BR003, second prop, P006 or R004).

## Diagnosis first (what made BR001 read as folded paper)

Measured on BR001's own leaf code (`../scripts/br002_leaf_diagnose.py`, output in `leaf_diagnosis.txt`; section plot
in `br002_leaf_detail.png`):

- **Too few samples.** A 5 x 5 grid, 33 vertices per leaf: two flat facets per half across, so the section is a
  polyline with one crease per half (at 55 % of the half-width) and a V at the midrib. The facets are large (about
  3 cm), so each crease runs half the blade and reads at game size; smooth shading cannot invent curvature between
  so few points.
- **Knife rim.** Top and bottom share the rim vertices with zero thickness there: the angle between top and bottom faces
  at the rim is 166 degrees. Smooth shading across it gives the sharp paper edge.
- **Dart tip and open leaf.** The tip is one vertex closing a 5-point row, which makes a dart. The leaf mesh also has
  4 open edges and 2 degenerate triangles there.
- **Peaked top.** Not the leaves alone: the main group was a tall ellipsoid (0.27 x 0.53 m, crown radius of curvature
  about 14 cm) and the top sprays tilted 14 to 34 degrees up from it, so the crown came to a point.

Higher leaf count or more noise would not have fixed any of these, so BR002 changes the leaf section and the crown.

## What changed from BR001

Everything not listed is BR001's method, palette, materials and berry design.

- **Leaf section.** Rings round a lens section: 7 points across the top, a rounded rim of real thickness (2 points per
  side on a half circle, radius about a third of the thickness), 3 underneath. Outer leaves 7 rings along (100
  vertices, 196 tris); inner leaves, mostly hidden, 6 rings and 4 points across (62 vertices, 120 tris). Closed and
  manifold.
- **Leaf profile.** A continuous broad cup (rim raised 0.16 to 0.28 of the half-width) with a shallow, rounded central
  groove (0.03 to 0.07; BR001 0.05 to 0.14, with a sharp V), the halves curling up a little towards the tip. Broad
  rounded oval, width 0.64 to 0.76 of the length (BR001 0.58 to 0.70), a short petiole and a blunt rounded tip.
  Thickness 7 to 9 mm at the midrib.
- **Crown.** The three group domes are superellipsoids, (x/rx)^2 + (y/ry)^2 + (z/rz)^m = 1 with m 2.7 (main) and 2.4,
  so the top is a broad round mound. Upper sprays lie lower (tilt reduced by up to 55 %) and bend down at the tip.
- **Sprays.** 2 to 5 leaves (BR001 3 or 4), spray size varying by up to 15 %, wider placement jitter and roll, so the
  back is less like an even coat of scales. Leaves blocked by fruit are re-aimed up to 9 times, shortened after 5, and
  set deeper on later tries so they sit behind the berries rather than leave a pit. A fill pass samples each dome on a
  fixed grid and adds one single leaf, pointing up the surface, wherever no leaf vertex is within 5 cm (36 leaves), so
  the hidden core does not show through.
- **Berries.** The first berry of each cluster is seated 0.05 to 0.30 of its radius out from the dome (BR001 0.35 to
  0.65, which left the proud shoulder cluster); the others in a cluster sit 14 mm in from it (BR001 8 mm). Leaf
  clearance to a berry raised from 4 mm to 6 mm. Still 22 berries in 7 clusters plus deeper ones; no berries added.

## Files

| File | What it is |
|---|---|
| `berry_bush_br002.glb` | The asset. sha256 `6ec28de353d7e98f3eda0a692df4d0ce20032f5b9891a718c710aac13b4d261f`, 7,356,612 bytes, textures embedded (albedo and normal, 2048 px). |
| `berry_bush_br002.blend` | Editable source. |
| `berry_bush_br002_build_info.json`, `manifest_br002.json`, `verify_br002.json`, `overlaps_br002.json` | Build output (parts, counts, groups, composition log, bounds, coverage, UV overlap), verifier input and PASS report, overlaps. |
| `berry_bush_br002_material_manifest.json` | Materials, images, colour spaces, PBR, source colours, paint recipe (unchanged from BR001). |
| `leaf_diagnosis.txt` | Output of `../scripts/br002_leaf_diagnose.py` for both versions. |
| `renders/br002_{clay,color}_{ref,alt,front,low}.png` | Packet views (`../../ENV-003/scripts/render_tree.py`, box -0.45,-0.40,0,0.45,0.40,0.70, 1000 px, 128 samples), the same rig as BR001's packet views. |
| `renders/codex/br002_{clay,color}_{close,low}.png` | Codex's cameras (`../../ENV-005/scripts/render_codex_cams.py`): close at Godot (4, 11.5, 12) to (0, 2.4, 0), 35.7 degrees down; low at (4, 4, 8), 10.1 degrees down; orthographic 6.5 m, 1000 px, 96 samples, neutral rig. |
| `renders/br001_same_rig/br001_{clay,color}_{close,low}.png` | BR001 re-rendered at Codex's cameras with the same command (see the note below). |
| `renders/leaf_{three_quarter,grazing}.png` | One BR001 and one BR002 leaf in clay, same light (`../scripts/br002_leaf_detail.py`). |
| `br002_br001_matched.png` | BR001 and BR002, clay and colour, at the four packet views. |
| `br002_codex_cams.png` | BR001 and BR002, clay and colour, at Codex's close (35.7 degrees) and low cameras, cropped round the bush, 3x nearest. |
| `br002_reference_compare.png` | The two reference shrubs beside BR002 colour and clay. |
| `br002_gameplay_scale.png` | Reference crop at 1:1 beside BR001 and BR002 at about 174 px/m from the close camera, then all three at 2x nearest. |
| `br002_leaf_detail.png` | Matched leaf detail: the two leaves three-quarter and grazing, the same crop of both bushes in colour and clay, and the true cross-sections at 0.42 of the length plotted to scale from the vertices. |

**Note on BR001's packet.** In `berry_bush_br001/renders/`, Codex's low camera and the packet "low" view wrote the same
file name (`br001_{clay,color}_low.png`), so Codex's low frame was overwritten by the packet view, and the "low camera"
tiles of `br001_codex_cams.png` show a crop of the packet view. I have not edited the delivered BR001 packet; the
correct BR001 frames for comparison are in `renders/br001_same_rig/` here. BR002 keeps Codex's cameras in
`renders/codex/`.

Scripts in `../scripts/`: `build_berry_bush_br002.py <out_dir> [seed]` (seed 23) then
`../../ENV-004/scripts/export_glb.py` on one thread; `br002_leaf_detail.py`; `br002_sheet.py`;
`br002_material_manifest.py`; `br002_leaf_diagnose.py`; checks `../../ENV-004/scripts/verify_prop.py`,
`check_overlaps.py`. Two builds with `-t 1` gave byte-identical GLBs. Full build about 15 minutes.

## Structure, bounds, triangles

| Node | Triangles | Material |
|---|---|---|
| `ENV007_BerryBush_BR002_Foliage` | 41,582 (227 leaves: 140 outer, 51 inner, 36 fill; and the inner core) | bush_leaf |
| `ENV007_BerryBush_BR002_Berries` | 5,280 (22 berries) | bush_berry |
| `ENV007_BerryBush_BR002_Stems` | 2,384 | bush_stem |
| **Total** | **49,246** (BR001 22,876) | |

- Root `ENV007_BerryBush_BR002` (identity); pivot at the footprint centre on the ground; Godot Y-up; front = Godot +Z.
- Bounds (Godot x, y, z): 0.791 x 0.646 x 0.680 m (Blender min -0.376, -0.328, 0; max 0.415, 0.353, 0.646), against
  the guide 0.80 x 0.65 x 0.70. REVIEW bounds only: no collider, reach, placement, yield, regrowth or save-ID change.
- No colliders, cameras, lights, rig, actions or scripts in the GLB.

## Checks

- `verify_prop.py`: PASS against `manifest_br002.json` (max 55,000 triangles, target bounds 0.80 x 0.65 x 0.70).
- UV: one atlas over the three parts, 0 overlapping texels. Paint coverage 16.7 % of the atlas (BR001 25.0 %): more,
  larger leaf islands share the same 2048 px atlas, so each leaf gets fewer texels.
- Leaf geometry (`leaf_diagnosis.txt`, outer leaf at the middle of its ranges): closed, no open or degenerate edges
  (BR001: 4 open edges, 2 degenerate triangles). Angle between neighbouring faces on the upper face of the blade:
  median 1.3 degrees, 90th percentile 10.8, max 16.0 (BR001 upper face: median 3.8, 90th percentile 17.4, max 22.9, on
  edges about twice as long). The rim turns through about 90 degrees over a radius of about 3 mm instead of
  BR001's 166-degree knife edge. The sharpest edges left on BR002's upper face are in the first 1.5 cm, at the round
  petiole (up to 54 degrees).
- Overlaps (`check_overlaps.py`): Foliage/Stems 3,253 triangle pairs (twigs run into sprays and the core: intended);
  Berries/Stems 176 (BR001 76); Berries/Foliage 163 (BR001 93). See Issues.

## Issues (Fable's own read; Codex reviews natively)

1. **Section is a shallow rounded V, not a flat U.** The top curves continuously with no facet crease, but the midrib
   is still the lowest point of a gentle V (see the section plot), and the underside is a three-point keel. If native
   close views still read a fold, the next step is to drop the groove term and keep the cup alone.
2. **Inner leaves are coarser.** The 51 inner leaves use the lighter section (4 points across): at the top of their
   shape range the upper face has edges up to 35 degrees. They are mostly hidden behind the outer layer.
3. **Mounds weakly separated.** The crown is now round, but the bush reads as one rounded dome more than two or three
   distinct nested mounds. Separating the front groups further made a pear shape and exposed the core, so I reverted
   that.
4. **One spray hangs to the ground** at the front-right base (visible at ref, front and low), a stray drooping leaf.
5. **Berries spread more evenly across the front** than in the reference, where they group on the upper front and
   shoulders; seating them deeper made the clusters read less as clusters.
6. **More intersections.** Seating the berries deeper and setting blocked leaves behind them raised berry/leaf crossings
   (163 triangle pairs) and twig ends inside berries (176). I did not see them in the renders I checked, but have not
   ruled them out at every angle.
7. **Triangle count doubled** to 49,246, at the top of Codex's rough 30k to 50k REVIEW range. Most of it is the outer
   leaves (140 at 196 tris). The fill pass adds 36 leaves.
8. **Woody base still hard to see** at game size, as in BR001.
9. **Colour unchanged.** Codex said the warm green and blue read well under game light, so the paint is BR001's. Under
   the neutral rig the broader, more open leaves read lighter and more yellow-green than BR001.
10. **No highlight specks on the berries**, as in BR001 and as Codex asked.

Fable stops here for Codex's native review.
