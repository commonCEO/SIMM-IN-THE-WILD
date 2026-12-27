# KEYART-001: the painted clearing in Godot

First saved 25 December 2026, last changed 27 December 2026 UTC. Written by Claude. Not a parity claim and not a user approval.

## What this is

A standalone Godot 4.7.2 Forward+ project that rebuilds the approved painting as a real 3D scene: ground, trees,
undergrowth, tent, workbench, boulder, the three characters, light, blur and vignette. Every new model is made by a
Python script in `tools/`. No paid generator, no downloaded model and no upload was used.

The painting itself is not in this folder. It is on Codex's branch at
`art_source/handoff/claude_simm/APPROVED_REFERENCE.png`. Places and colours were measured in it. None of its pixels are in
a texture.

## How to open it

```bash
GODOT=/path/to/godot ./prepare.sh
```

`prepare.sh` copies what lives in other packets of this repository and then imports the project: Simm (ART-005 E002),
Leina (NPC-001 L005) and Bronkings (NPC-001 B004), each with a light picture, the understory plants (ENV-009 US001) and
the earth picture (ENV-006 GS001). Everything else is in `assets/`. `clearing.tscn` is the main scene.

```bash
GODOT=/path/to/godot ./shot.sh out.png 2048x1270 --wait=6
```

| Setting | What it does |
|---|---|
| `--plain` | no blur, no softness and no vignette |
| `--crop=x0,y0,x1,y1` | the same camera, but only this part of the picture (pixels of the painting, 2048 x 1270) fills the window |
| `--set=hud:0` | without the painted instruments |
| `--set=key:0` | people without the light layer of the key picture |
| `--set=bare:1` | without oaks, pines and birch |
| `--set=only:oak` | one kind of model only |
| `--set=mask:1,tufts:0,talls:0` | everything that is not ground in one flat colour, for the measuring scripts. The log shows seven lines about a missing material in this mode. They are harmless |
| `--set=shadow:0` | no cast shadows |
| `--set=soft:0` | without the softness of the last touch |
| `--set=ids:1` | every model in one flat colour of its own, for `tools/lightfit.py` |

`view.sh` shows single models. `--people=1` gives them the light of the people, `--key=1` adds the light layer of Leina or
Bronkings (it needs `--people=1`), `--clay=1` shows the bare shape and `--blend=blink` shuts the eyes.

## What is in it now

| Model | File in `assets/` | Triangles | Width x height x depth in m | Times in the scene |
|---|---|---|---|---|
| Oak at the left | `oak` | 89,314 | 3.57 x 3.11 x 2.68 | 4 |
| Oak at the smith | `oak_smith` | 83,017 | 3.60 x 3.23 x 2.99 | 1 |
| Oak behind Leina | `oak_low` | 46,897 | 2.47 x 2.81 x 2.35 | 8 |
| Oak in front | `oak_front` | 80,223 | 3.34 x 3.01 x 2.82 | 1 |
| Pine | `pine` | 38,658 | 2.13 x 3.22 x 2.15 | 10 |
| Pine at the right edge | `pine_tall` | 51,923 | 2.55 x 3.37 x 2.56 | 1 |
| Pine in front | `pine_front` | 37,326 | 2.42 x 3.26 x 2.41 | 1 |
| Pine at the lower right | `pine_right` | 30,142 | 2.62 x 3.23 x 2.19 | 1 |
| Pine behind Leina | `pine_leina` | 37,851 | 2.63 x 3.23 x 2.30 | 1 |
| Pine at the back | `pine_back` | 39,582 | 1.91 x 3.23 x 1.81 | 1 |
| Pine at the lower left | `pine_left` | 26,336 | 2.11 x 3.23 x 1.92 | 1 |
| Twin birch | `birch` | 74,012 | 2.56 x 3.20 x 1.04 | 1 |
| Berry bush at the left | `berry_bush` | 25,924 | 0.87 x 0.66 x 0.93 | 1 |
| Berry bush in front | `berry_bush_b` | 25,772 | 0.87 x 0.64 x 0.93 | 1 |
| Berry bush at the pine | `berry_small` | 11,449 | 0.60 x 0.39 x 0.52 | 1 |
| Bush at the left edge | `bush_left` | 9,483 | 1.42 x 0.79 x 1.13 | 1 |
| Bush behind the birch | `bush_birch` | 7,689 | 1.91 x 0.38 x 1.40 | 1 |
| Flower bed | `flower_mound` | 32,366 | 1.37 x 0.54 x 1.10 | 1 |
| Bush a | `mound_a` | 6,748 | 0.94 x 0.63 x 1.06 | 6 |
| Bush b | `mound_b` | 8,391 | 1.03 x 0.47 x 0.96 | 7 |
| Lime bush | `mound_lime` | 15,854 | 1.99 x 1.04 x 1.46 | 1 |
| Dark bush | `mound_dark` | 4,380 | 1.22 x 0.69 x 1.22 | 5 |
| Tent | `tent` | 31,177 | 1.67 x 1.58 x 0.98 | 1 |
| Workbench | `bench` | 26,187 | 1.06 x 0.85 x 0.91 | 1 |
| Boulder | `boulder` | 28,783 | 0.91 x 0.60 x 0.79 | 1 |
| Branch a | `log_a` | 1,900 | 0.38 x 0.09 x 0.31 | 1 |
| Branch b | `log_b` | 1,900 | 0.62 x 0.13 x 0.31 | 1 |
| Branch c | `log_c` | 1,898 | 0.61 x 0.19 x 0.34 | 1 |
| Stone a | `stone_a` | 1,100 | 0.32 x 0.17 x 0.25 | 1 |
| Stone b | `stone_b` | 1,060 | 0.42 x 0.20 x 0.29 | 1 |
| Pebble | `stone_c` | 400 | 0.14 x 0.08 x 0.11 | 2 |
| Meadow flowers | `posies` | 59,689 | 58 pieces | 55 |
| Round bush behind the birch | `bush_soft` | 7,665 | 1.05 x 0.77 x 1.04 | 1 |
| Forest edge, bush | `edge_bush` | 15,799 | 1.85 x 1.52 x 1.33 | 1 |
| Forest edge, young tree | `edge_sapling` | 9,278 | 1.12 x 1.84 x 1.16 | 1 |
| Forest edge, shrub | `edge_shrub` | 10,114 | 1.28 x 0.56 x 0.83 | 3 |
| Forest edge, sunny patch | `edge_glade` | 6,864 | 1.24 x 0.68 x 0.79 | 1 |
| Forest edge, rock | `edge_rock` | 1,406 | 0.53 x 0.66 x 0.59 | 1 |
| Forest edge, mound | `edge_mound` | 2,946 | 0.45 x 0.22 x 0.45 | 3 |
| Forest edge, tufts | `edge_tuft` | 2,080 | 0.58 x 0.51 x 0.44 | 1 |
| Forest edge, flowers | `edge_flowers` | 10,220 | 0.39 x 0.41 x 0.24 | 10 |
| Bulge of the backpack | `simm_pack` | 2,600 | 0.32 x 0.31 x 0.23 | on the back |
| Understory (ENV-009) | `understory_us001` | 11,776 | 1.10 x 0.29 x 0.63 | 38 |
| Watering can | `watering_can` | 4,000 | 0.31 x 0.37 x 0.20 | in a hand |
| Daisies | `daisies` | 5,096 | 0.21 x 0.45 x 0.08 | in a hand |

Characters: Simm E002, Leina L005 and Bronkings B004. Their notes and manifests are in their own packets.

## How it is made

**Shapes** (`tools/clay.py`). A shape is a formula for the distance to its surface, so parts melt into each other with soft
joins. The surface is meshed, thinned and unwrapped, soft contact shade is baked and every texel is painted from its place
in 3D. Blender does the thinning and the unwrapping, on one thread, so that a build gives the same file every time.

**Leaves** (`tools/foliage.py`). Leaves are thin shells whose colour comes from a small palette picture. `cushions` lays
overlapping rows of leaves over a crown and leaves out what the painting shows as a gap. `sky` darkens leaves that lie deep
inside. `save_plant(..., apart=True)` writes wood and leaves as two nodes, so that a light can shine on the wood alone.

**Soft foliage** (`tools/sculpt.py`). Oaks and pines have solid plump leaves and needles instead of thin shells. A branch of a
pine is one body: round needles and the skin between them, melted together like clay, meshed from the formula of the shape and
thinned. A clump of an oak is a smooth dome with broad leaves that hang down
from its top in overlapping rows, as painted. What lies deep inside the neighbours is left out. Every point knows how open it
lies, so the grooves can be darker.

**Oaks** (`tools/build_oak.py`). The four oaks of the painting have different builds, so each has a model of its own: `left`,
`smith`, `low` (behind Leina) and `front`. For each one the script holds a list of the round leaf balls the painting shows:
place and radius in pixels and how far in front of or behind the trunk. Trunk, arms and roots are measured the same way, and so
are the gaps where the painting lets the ground through. The trunks are closed columns, and the roots leave them close to the
ground. Their bark was measured with `tools/trunkfit.py`: about 200 colours per tree (48 at the one behind Leina), each a soft
patch 12 to 14 pixels from the next, and the builder adds the grain. What the painting cannot show, the sides and the back, is filled with
balls of the same kind. A fifth oak at the top left uses the model of the one behind Leina.

In the painting a leaf is either in the light and yellow, or in the shade and part of a calm dark green clump. The builder
follows that: leaves on the side of the light stand out one by one, the others melt into the clump. The light of the single
leaves was measured in the painting on the finished look (`tools/leaffit.py`, `tools/leaf_light.json`, `tools/leaf_tones.json`).
A clump that the painting hides gets the light of the measured clumps next to it.

**Pines** (`tools/build_pine.py`). Seven models, one for each pine of the painting: at the camp, behind Leina (`leina`), at the
right edge (`tall`), at the back (`back`), at the lower left (`left`), in front (`front`) and at the lower right (`right`). The tips
of the boughs were read off in the painting. Its last number says how far the scene turns that tree, so that the branches seen
from the side are the ones drawn from the side. At the lower right the branches are broad soft bundles.
Since version 15 the pines at the camp, at the right edge, at the back and in front have their visible boughs traced finger by
finger (`tools/pine_boughs.json`: middle line, width and the tips of the fingers in pixels of the painting). `tools/traced.py`
turns them into bodies, hangs every finger over the one below it and measures one mean colour for each (`pine_tones.json`).
Boughs that the painting hides, and all of them at the back, come from the older rule.

**Birch** (`tools/build_birch.py`, `tools/birch_leaves.json`). 902 leaves stand at the places where the painting shows a leaf or a
soft dab, each with its measured size, turn and colour. The colours of the bark and the thin branches are measured too
(`tools/birch_wood.json`). 2,235 more fill the sides and the back. The trunks have the painted
width and the painted dark marks. `birchfit.py` measured the table. It is not needed to build the model.

**Soft bushes** (`tools/build_shrubs.py`, `tools/bush_light.json`). Seven models of round leaf balls, made like the crowns of the oaks:
the bush at the left edge, the two behind the birch and four kinds that stand more than once. The light that the painting shows
on them is a small table, one pair of numbers for every 4 to 7 pixels: how light, how yellow.

**Berry bushes** (same script). The painting shows three bushes from one side each, so each has its own model. Leaves, sprays,
berries with their pale bloom, blossoms and twigs stand at their painted places. `build_bare_bush.py` builds the same three
without berries, for the time after picking.

**Flower bed** (`mound` in `tools/build_props.py`, `tools/touch_mound.json`). Moss, stones, leaves and blossoms at their painted places.

**Tent and boulder** (same script, `tools/ivy_tent.json`, `tools/moss_boulder.json`). Leaves of the vine, moss, its frayed rim and the
grey facets of the stone stand at their measured places.

**Workbench** (same script). Dark iron at the edge, the crate, the mug, the cloth, the stones and the dark space below the top
follow the painting piece by piece.

**Forest edge** (`tools/build_edge.py`, `tools/edgefit.py`, `tools/edge_light.json`). Eight models for what stands between the trees at
the border of the picture: bushes, a young tree, a shrub, a sunny patch, a rock, a mound, tufts and flowers.

**Meadow flowers** (`tools/build_posies.py`, `tools/posyfit.py`, `tools/posies.json`). 281 blossoms at measured places with their
measured colour, in 58 pieces.

**Fallen branches** (`logs` in the same script, `tools/woodfit.py`, `tools/wood_tones.json`). The colour of the wood was measured in
short steps along every branch. The soft shade below has the shape of the branch and lies towards the lower right, as painted
(`assets/log_*_shade.png`, drawn by the same script).

**Light place by place** (`tools/placefit.py`, `tools/shown.py`, `tools/place_light.json`). For the seven pine models a table with one pair
of numbers for every 12 pixels says how much lighter and how much yellower the painting shows the needles there than the build
script made them. It is laid on the half of the tree that looks at the viewer and fades out towards the sides. Behind the tool
bar and the other instruments nothing is measured and nothing is changed.

**Feet of the trees.** The foot goes over into the dark grass between the roots, and 12 tufts grow there.

**Places** (`tools/layout.py`). Every item stands at the pixel where the painting has it. The size comes from the painted top.
The script writes `layout.json` and the ground mask (red: earth, green: soft border, blue: how light the turf is, alpha:
contact shade). Item keys: `tone` darkens or tints a model as a whole, `bark` only its wood, `blot` is a soft dark patch
below a thing, `soles` are patches under feet, `dim: false` switches the cast shadow of an item off, `tilt` leans a tree
sideways by some degrees. The trees and bushes at
the edge have a `tone` that was measured at their place, because their light in the painting differs from tree to tree.

**Ground** (`ground.gdshader`, `turf.gdshaderinc`, `tools/build_turf.py`). The turf is a painted picture of soft
overlapping dabs that repeats every 2 m, with a second picture for its slopes. 11,000 low tufts and 1,700 tall ones take their
colour from the same place of the ground. The earth has slabs with worn seams. The 14 painted seams have their measured place,
slant and depth (`seam_x` and `seam_z` in `layout.json`), beyond the picture the slabs go on evenly.

**Brightness and hue of the ground** (`tools/tonefit.py`, `tone.json`, `sand.json`, `hue.json`). Tables of 40 by 26 fields say how
light turf and earth are in each part of the picture, how red and how blue the turf is there against its green, and how calm it
is, that is how much of the single blades shows. The script compares a render with the painting where both show free ground and
corrects the tables. A field is 51 by 49 pixels, so the tables hold no picture. They carry the pools of shade below the trees,
because the painting has no outlines of crowns on the ground. `layout.py` lays hue and calm on the ground as
`assets/turf_hue.png`, a soft picture of 512 pixels for the whole clearing. The shades below the three berry bushes were
measured with `tools/shadefit.py`.

**Painted shades of people and things** (`tools/shadetable.py`, `tools/shade.json`, `assets/ground_shade.png`). The painting throws the shades
of Leina, Bronkings, the workbench, the tent and one stone in other directions than one sun can. For these five the ground carries
the measured shade, three numbers for every field of 8 pixels, and the sun's own shadow is left out there. The playable
version does not use it.

`layout.py --game` writes the same places for the playable prototype (`gameplay/GAME-008`) into `game/`. There the trees
throw real shadows, so it has gentle tables of its own (`tone_game.json`, `sand_game.json`). Only outside the ground a player
can walk on (`yard_game.json`) they get the painted shade in full.

**Light** (`look.gd`). One warm sun with shadows, a fill and ambient light. Trees have a second sun with the same direction,
colour and energy on a render layer of their own: they shade themselves and each other and leave the clearing alone. People
get two more lights without shadow, a warm one from the front and a weak one from below, and a soft shader
(`people.gdshader`). The warm one from the front also lights the workbench, because the painting shows the sides of the wood
that face the viewer as bright. The trunks of the birch have a light of their own from the left (`_wood` nodes). It is not
physical: in the painting only these trunks shine. The strength of the cast shadows is 0.68.

**Soft light over each plant** (`plant.gdshader`, `tools/lightfit.py`, `tools/light.json`). In the painting every tree has a light
of its own: one oak goes from yellow-green to a deep green, its neighbour hardly changes. The leaves of 34 plants therefore
get a factor that changes smoothly over the width and the height of the plant. For each of the three colours it has one gain
and five slopes. `lightfit.py` measures them: it compares a render with the painting in fields of 8 x 8 pixels at half size
and stops at the border of what the painting shows of a plant. It takes no pixel over, only these 18 numbers and the
measured part. The trunks of seven oaks and pines have such a light of their own (key `wood`). At the oaks the light
is nearly flat, because there every ball brings its own: only their gain is fitted, on the lit leaves. The table belongs to this
scene. The models and their textures do not know it. A tree at another place needs new numbers. `layout.py --plain` leaves the
table out.

**The last touch** (`overlay.gdshader`). It works on the drawn picture, before the instruments are laid over it. Edges get as
soft as the painted ones: a painted edge is 1.7 to 2.0 pixels wide (one sigma), a drawn one was 0.8 to 1.0, so the picture is
smoothed by 1.25 pixels. The faces get 0.65 of that, because the eyes turned grey with the full amount: `clearing.gd` looks up the head bones and tells
the shader where the faces are. The same shader darkens the corners by up to 34 percent towards a dark olive. Bright places
are spared there, because the painting has almost white leaves right at the left edge.

**Light layer of the people**. The colour textures of the characters hold no direction of light. What the painting shows as
light on them is measured into `<name>_key.png` (`tools/touch.py`) and only this scene uses it. For Leina and Bronkings the
shader of the people multiplies it. Simm keeps the material of the file, so `layer.gdshader` lays it over the drawn figure.

Simm is wider in the scene than in the painting. `tools/strokes_simm.json` therefore holds the painted outlines of hair, face,
jacket and the other parts, and 148 pairs of places that belong together, such as the same corner of a sleeve in the painting
and in the scene. `touch.py` bends the painting over the figure through these pairs and then compares part with part. Only
the measured numbers are kept (`tools/touch_simm.json`). What lies outside the outlines takes the light of the nearest places.
`build_simm_e002.py` bakes the numbers into the light picture. It gives folds of the sleeves, the neck and the gaps between
the fingers to the part they lie on, because their colours look like other materials. The inside of the hood is darkened by
hand (0.67 times the light), because the painting shows hair at that place.

Inside the outlines (10,080 pixels, borders left out) the mean colour difference fell from 19.9 to 5.8 of 255: hair from 24.7
to 5.8, jacket from 25.1 to 7.6, face from 14.2 to 3.7, hands from 14.1 to 6.4, boots from 14.5 to 5.6, trousers from 6.0 to
2.2. The backpack shows only 48 pixels there and went from 15.9 to 11.8. Over all 20,363 pixels of the figure the difference
fell from 22.7 to 11.9. Version 14 moved the arms (below). For version 15 the pairs on the sleeves moved with them
(`tools/strokes_simm.json`) and the light was measured again: jacket 8.2, whole figure 12.8. If a light picture is missing in `assets/`, the scene still runs and writes a warning.

**Poses** (`tools/posefit.py`, `poses.json`). The poses of the people are fitted to places measured in the painting. The rigs are
not changed. Simm followed as the last one: 24 places moved from 10.6 to 3.2 pixels away on average, the eyes to less than 1
pixel. The figure is set 2.6 cm lower along the line of sight, so that the boots meet the ground. Since version 14 the
chest is turned by 10.7 degrees, the head turns back, and both arms are moved by up to 6.4 cm at the shoulder (`shift` in `layout.json`), so
that the far shoulder shows as painted. A small extra piece, `simm_pack.glb`, gives the backpack the painted bulge. Simm's own file is
unchanged. The playable scene
(GAME-008) keeps Simm's calmer stance, because Simm turns every way there.

**Simm's shade.** In the painting it starts at both boots and runs down to the right, longer than the sun of this scene throws
it. It is laid on the ground as ten soft patches. `tools/shadefit.py` gave the start values, the rest was set by hand. At 19
places it differed from the painted colour by 8.7 of 255 on average. Four of the patches lie right at the soles and came last:
at 21 places around the boots the difference fell from 18.1 to 6.9. The sun throws no second shade of this figure here.

**Instruments** (`ui/`). Level box, hearts, sun and tool bar are drawn by code with pictures photographed from the item models.
`hudtest.tscn` draws the same instruments over any picture. Fonts: Outfit (SIL OFL) and DejaVu Serif Bold.

## How close it is, in numbers

Average brightness and its spread (0 to 255) in `review/clearing_v15.png`:

| Part | Painting, light / contrast | Scene, light / contrast |
|---|---|---|
| whole picture | 110.5 / 57.4 | 110.6 / 57.6 |
| clearing in the middle | 169.2 / 46.5 | 169.1 / 46.1 |
| top | 91.5 / 54.6 | 91.9 / 55.0 |
| left | 100.6 / 52.6 | 100.8 / 51.9 |
| right | 106.3 / 53.8 | 107.0 / 53.5 |
| bottom | 95.1 / 52.5 | 94.1 / 53.8 |

Mean colour: painting 116, 115, 55; scene 116, 115, 56.

Mean colour of the leaves of every tree (red, green, blue), over all pixels where the scene shows them, in the finished look
with blur:

| Leaves | Painting | Scene |
|---|---|---|
| Oak at the left | 118, 132, 46 | 121, 133, 51 |
| Oak at the smith | 105, 120, 39 | 105, 123, 47 |
| Oak behind Leina | 114, 126, 36 | 121, 136, 46 |
| Oak in front | 94, 114, 42 | 98, 116, 42 |
| Pine at the camp | 62, 91, 56 | 61, 92, 57 |
| Pine at the top | 42, 70, 44 | 42, 70, 44 |
| Pine at the right edge | 80, 107, 63 | 78, 109, 62 |
| Pine at the back | 35, 56, 37 | 29, 51, 35 |
| Pine at the lower left | 45, 68, 41 | 40, 66, 41 |
| Pine in front | 80, 98, 43 | 72, 92, 40 |
| Pine at the lower right | 66, 94, 51 | 65, 92, 50 |
| Birch | 148, 145, 32 | 148, 145, 30 |
| Berry bush at the left | 102, 110, 20 | 102, 110, 17 |
| Berry bush in front | 105, 111, 31 | 106, 113, 29 |
| Berry bush at the pine | 108, 119, 44 | 108, 119, 41 |

`tools/rank.py` gives one number for the whole picture (lower is nearer):

| Version of 27 December | Number | What changed |
|---|---|---|
| 04:43 UTC (`review/clearing_v5.png`) | 2136 | |
| 05:37 UTC (`review/clearing_v6.png`) | 1877 | soft light over each plant |
| 07:10 UTC (`review/clearing_v7.png`) | 1607 | four measured oaks, new pines, birch, bushes, flower bed and tent, light fitted again |
| 07:52 UTC (`review/clearing_v8.png`) | 1605 | Simm's stance and shade as painted |
| 09:00 UTC (`review/clearing_v9.png`) | 1592 | painted light on Simm, darker shade right at the soles |
| 12:10 UTC (`review/clearing_v10.png`) | 1395 | oaks and pines modelled again with plump leaves and needles, light on their trunks |
| 13:36 UTC (`review/clearing_v11.png`) | 1371 | leaves of the oaks as rosettes that look at the camera, edges as soft as painted, dark rim spares bright leaves |
| 16:37 UTC (`review/clearing_v12.png`) | 1164 | birch, berry bushes, soft bushes, flower bed, two pines and the fallen branches modelled again, light of the pines measured place by place, painted seams of the slabs |
| 17:22 UTC (`review/clearing_v13.png`) | 1089 | trunks of the four oaks and crown of the front one modelled again, hue and calm of the turf, shades below the berry bushes |
| 19:18 UTC (`review/clearing_v14.png`) | 838 | crowns of the other oaks, seven pines, birch, flowers, forest edge, workbench, tent and boulder modelled again, painted shades of people and things, faces of Leina and Bronkings, stance and backpack of Simm |
| this one (`review/clearing_v15.png`) | 731 | boughs of four pines traced finger by finger, light on Simm for the new stance, ground fitted on the finished look with darkened corners, two trees moved out of the upper left corner |

In 28 boxes that lie on single sides of plants the mean brightness is off by 1.7 of 255 on average (v14: 2.4, v13: 2.8, v12: 2.6, v11: 3.1,
v10: 4.6, v9: 5.3, v6: 8.0, v5: 12.3).

The painted turf, sorted by brightness into seven steps, has 0.96 to 1.03 times the light of the scene in each colour. The lawn at the
lower left corner is still lighter than painted: (93, 81, 34) at (0 to 120, 1150 to 1260), painted (80, 71, 26).

Seven checkers who had not worked on the scene compared version 12 with the painting on 27 December. They found light, colour and
places near and the shapes not: leaf clumps of three oaks that look at the viewer like flowers instead of hanging, boughs of the
pines like combs, missing plants at the forest edge, a light workbench with little iron, thin flowers, and shadows at the wrong
place below Leina, Bronkings and the workbench. Versions 13 to 15 follow that list. Nobody else has compared version 15 yet.

These numbers say that light and colour are near. They do not say that the shapes are the same.

## Findings that matter for the PC scene

- The sun's gloss (`light_specular` 1.0) turned every dark green grey, even at roughness 0.95. With 0.12 the pines are deep
  green as in the painting. One value, easy to undo.
- The painting draws the ground from about 38 degrees above, but trees and people from about 15 to 20. The scene leans
  upright models back by 19 to 21 degrees with a wrapper transform. Models and rigs stay untouched. For a camera that
  turns, the lean has to follow the camera.
- `shadow_normal_bias` 2.0 swallowed the shadows of stones and branches. 0.7 keeps them.
- A larger near plane (8 m here) makes the shadow map finer, because less empty air is covered.
- Two-sided leaves need triangles that wind the same way as their normals. Otherwise Godot turns the normal and the lit side
  goes dark.
- A leaf whose place in the colour picture runs past the border took the colour of the far side: tiny yellow specks along the
  edges. `plant.gdshaderinc` therefore reads the picture without repeating it.
- Faces need light from above or from the front. A torch below a face made it look threatening.
- The two suns share one shadow map, so each has half of its width.
- Blur is depth based: it starts 1.0 m in front of and 2.3 m behind Simm.

## Items and camp pieces

- `items/`: 74 GLB models of tools, food, materials, potions, treasures and of the things the player builds. The names are
  the ids of `src/model.js`.
- `icons/`: 160 x 160 px pictures with a transparent background, photographed from the same models.
- `items/manifest.json`: triangles, bounds, materials and sha256, read back from the GLB files. The script stops when a
  model is missing, extra, defined twice or without a picture.
- Tools stand upright with the grip at the origin, so the same model can be held in a hand, dropped on the ground and
  shown in a slot. Everything else rests on the ground at y = 0. Metres, +Y up, front to +Z.

```bash
cd tools && python3 build_items.py ../items && python3 build_pieces.py ../items && cd ..
GODOT=/path/to/godot ./icons.sh items icons 160
cd tools && python3 item_manifest.py ../items ../icons ../items/manifest.json
```

## Build commands of the scene models

```bash
cd tools
python3 build_oak.py ../assets/oak.glb 11 left && python3 build_oak.py ../assets/oak_low.glb 23 low
python3 build_oak.py ../assets/oak_smith.glb 31 smith && python3 build_oak.py ../assets/oak_front.glb 37 front
python3 build_pine.py ../assets/pine.glb 5 && python3 build_pine.py ../assets/pine_tall.glb 5 tall 70
python3 build_pine.py ../assets/pine_front.glb 5 front && python3 build_pine.py ../assets/pine_right.glb 5 right
python3 build_pine.py ../assets/pine_leina.glb 5 leina && python3 build_pine.py ../assets/pine_back.glb 5 back
python3 build_pine.py ../assets/pine_left.glb 5 left && python3 build_edge.py ../assets && python3 build_simm_pack.py ../assets
python3 build_birch.py ../assets/birch.glb 8
python3 build_shrubs.py ../assets && python3 build_bare_bush.py ../assets
python3 build_props.py ../assets tent mound boulder bench can daisies logs stones
python3 build_posies.py ../assets && python3 build_grass.py ../assets && python3 build_turf.py ../assets
python3 layout.py && python3 layout.py --game
python3 scene_manifest.py ../assets ../layout.json ../assets/manifest.json
```

All models of the scene, the three picked berry bushes, the shade pictures of the branches and both turf pictures were built again
from an empty cache with these commands on 27 December for version 14 and gave the same files (54 of 54). The four pines that version 15 changed
were built once more in the same way and are the same too.
`assets/manifest.json` lists parts, triangles, bounds, materials and sha256 of each, read back from the stored points. The
script stops when a model is missing, when the scene asks for a model that is in no list, when a part name appears twice or
when an index or a number is broken.

## How it was rendered

Godot 4.7.2 Forward+ on a software Vulkan driver (llvmpipe) on Linux under Xvfb. This is not the PC build and not the
PC's graphics card.

## Still open

- The small differences of the people are listed in their own packets (`ART-005/simm_colours_e002`, `NPC-001/leina_l005`,
  `NPC-001/bronkings_b004`).
- Simm's head is about 15 percent wider than the painted one. Face and skull are held on Codex's word, so only the user or
  Codex can reopen them. Eyes, mouth and chin sit where they are painted, the tips of the hair stand up to 12 pixels too far
  out. The hair lies in fewer and broader locks than painted.
- Forest outside the painted picture (behind, left and right) uses the same models at places I chose. The painting says
  nothing about it.
- Some models carry painted light in their colours, which Codex's brief for characters forbids and which I kept to trees and
  props: the leaf clumps of the oaks (lit at the upper left, blue-green at the lower right), the boulder, the moss of the flower
  bed, the vine on the tent and the meadow flowers. A turned oak turns that light with it. The four large oaks stand as they were measured, only
  the far one at the top left is turned. The upper branches of the birch are darker, as in the shade of the crown. The leaves
  of the pines, the birch, the bushes, the berry bushes and the flower bed carry the light that the painting shows at their place,
  on the side that looks at the viewer. Seen from behind they are lit evenly.
- Oaks: the long ribs of the clumps at the smith look a little like a pumpkin close up. A few light leaves at (1503 to 1550, 100 to
  135) are weaker than painted. The oak behind Leina is too light and too green on its right. From other sides the ground shows
  through some gaps.
- Birch: the hanging strand at (1505 to 1530, 1010 to 1060) is too light. The bush behind it (`bush_soft`) is made for the view from the
  front.
- Pines: four have traced fingers now. Behind Leina, at the lower left and at the lower right the boughs still read as fans. A few
  short boughs of the camp pine at its left, about (1650, 330), stick out like thumbs. The part of the pine in front that the tool bar covers in the painting is my guess.
- Tent: the vine is thinner than painted along the back pole near the ridge, its larger leaves have cleaner edges, and the blossom in
  the rosette is paler. One fold at the left of the front canvas is too dark, the place below it too light.
- Boulder: the moss on the sand at (1222 to 1262, 720 to 732) is one smooth mat, the painting has loose grass there. The moss at the left
  of the cap is smoother than painted.
- Berry bushes: the leaves in the lower half of the small one are rounder than the fine strokes of the painting. The crown of the
  one in front is a closed row, the painting shows separate spires. Berries are cleaner and rounder.
- Flower bed: the blossoms are more clearly drawn than the painted dabs. The plant below them at (460, 1010) is about 20 of 255
  too light, the pale stone at (511, 1027) 12 too dark.
- Workbench: the log beside the crate is too dark. The foot of the mug hangs 3 cm over the far edge, which shows only from behind.
- Lower left corner (0 to 120, 1150 to 1260): about 10 of 255 too light.
- Branches and stones: the moss of `stone_a` is smoother than painted. The
  painting has a faint seam and a lighter slab to the right of the workbench (1230 to 1311, 466 to 540), here there is none.
- Bushes: the yellow tips of the bush at the left edge run together. The meadow behind it is too dark (43, 59, 24 at (60, 512),
  painted 80, 92, 28). The bush to the right of the left oak has its gold mainly at the upper right.
- Trunks of the oaks: the grooves of the bark are softer than painted. Left oak: the end of the left root is a few pixels shorter
  and higher, from other sides it is almost white in the sun. Oak at the smith: left root 4 to 5 pixels too high, from above its
  two front roots look long. Oak in front: left root about 7 pixels too high and a little lighter, the fork is greyer in the
  painting.
- Meadow flowers: the bunches in front are crisper than painted, the foot of the tuft to the right of Leina is too light. Two peach
  coloured spots on the ground at (415, 602) and (431, 627) are not painted.
- Slot 5 of the tool bar: the painting shows a leaf. The playable prototype (GAME-008) has the torch there.
- The frame rate on the PC has not been measured.
- A felled tree would leave its painted shade on this ground, because the shade is in the table. The playable prototype
  keeps real tree shadows for that reason.
