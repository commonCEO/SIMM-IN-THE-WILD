# KEYART-001: the painted clearing in Godot

First saved 25 December 2026, last changed 27 December 2026, 17:22 UTC. Written by Claude. Not a parity claim and not a user approval.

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
Leina (NPC-001 L004) and Bronkings (NPC-001 B003), each with a light picture, the understory plants (ENV-009 US001) and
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
| Oak at the left | `oak` | 94,992 | 3.65 x 3.17 x 2.85 | 4 |
| Oak at the smith | `oak_smith` | 82,037 | 3.65 x 3.30 x 3.02 | 1 |
| Oak behind Leina | `oak_low` | 45,251 | 2.54 x 3.07 x 2.45 | 8 |
| Oak in front | `oak_front` | 74,892 | 3.42 x 3.07 x 2.86 | 1 |
| Pine | `pine` | 55,190 | 2.32 x 3.23 x 2.14 | 13 |
| Pine at the right edge | `pine_tall` | 68,406 | 2.33 x 3.24 x 2.12 | 1 |
| Pine in front | `pine_front` | 65,844 | 2.43 x 3.23 x 2.09 | 1 |
| Pine at the lower right | `pine_right` | 72,541 | 2.83 x 3.23 x 2.17 | 1 |
| Twin birch | `birch` | 74,228 | 2.55 x 3.20 x 1.04 | 1 |
| Berry bush at the left | `berry_bush` | 25,924 | 0.87 x 0.66 x 0.93 | 1 |
| Berry bush in front | `berry_bush_b` | 25,772 | 0.87 x 0.64 x 0.93 | 1 |
| Berry bush at the pine | `berry_small` | 11,449 | 0.60 x 0.39 x 0.52 | 1 |
| Bush at the left edge | `bush_left` | 9,483 | 1.42 x 0.79 x 1.13 | 1 |
| Bush behind the birch | `bush_birch` | 7,689 | 1.91 x 0.38 x 1.40 | 1 |
| Flower bed | `flower_mound` | 32,366 | 1.37 x 0.54 x 1.10 | 3 |
| Bush a | `mound_a` | 6,748 | 0.94 x 0.63 x 1.06 | 7 |
| Bush b | `mound_b` | 8,391 | 1.03 x 0.47 x 0.96 | 7 |
| Lime bush | `mound_lime` | 15,740 | 1.99 x 1.03 x 1.46 | 1 |
| Dark bush | `mound_dark` | 4,380 | 1.22 x 0.69 x 1.22 | 7 |
| Tent | `tent` | 28,621 | 1.67 x 1.58 x 1.03 | 1 |
| Workbench | `bench` | 11,632 | 1.07 x 0.86 x 0.86 | 1 |
| Boulder | `boulder` | 13,819 | 1.01 x 0.60 x 0.76 | 1 |
| Branch a | `log_a` | 1,900 | 0.38 x 0.09 x 0.31 | 1 |
| Branch b | `log_b` | 1,900 | 0.62 x 0.13 x 0.31 | 1 |
| Branch c | `log_c` | 1,898 | 0.61 x 0.19 x 0.34 | 1 |
| Stone a | `stone_a` | 1,100 | 0.32 x 0.17 x 0.25 | 1 |
| Stone b | `stone_b` | 1,060 | 0.42 x 0.20 x 0.29 | 1 |
| Pebble | `stone_c` | 400 | 0.14 x 0.08 x 0.11 | 2 |
| Meadow flowers, seven kinds | `posies` | 3,183 | seven pieces | 122 |
| Understory (ENV-009) | `understory_us001` | 11,776 | 1.10 x 0.29 x 0.63 | 40 |
| Watering can | `watering_can` | 4,000 | 0.31 x 0.37 x 0.20 | in a hand |
| Daisies | `daisies` | 5,096 | 0.21 x 0.45 x 0.08 | in a hand |

Characters: Simm E002, Leina L004 and Bronkings B003. Their notes and manifests are in their own packets.

## How it is made

**Shapes** (`tools/clay.py`). A shape is a formula for the distance to its surface, so parts melt into each other with soft
joins. The surface is meshed, thinned and unwrapped, soft contact shade is baked and every texel is painted from its place
in 3D. Blender does the thinning and the unwrapping, on one thread, so that a build gives the same file every time.

**Leaves** (`tools/foliage.py`). Leaves are thin shells whose colour comes from a small palette picture. `cushions` lays
overlapping rows of leaves over a crown and leaves out what the painting shows as a gap. `sky` darkens leaves that lie deep
inside. `save_plant(..., apart=True)` writes wood and leaves as two nodes, so that a light can shine on the wood alone.

**Soft foliage** (`tools/sculpt.py`). Oaks and pines have solid plump leaves and needles instead of thin shells. A branch of a
pine is one body: round needles and the skin between them, melted together like clay, meshed from the formula of the shape and
thinned. A leaf ball of an oak is a smooth ball with 45 leaves set into it, 67 on the large balls. Every leaf is a smooth oval with
a soft point. The leaves lie in rings like a rosette, and the middle of the rosette looks at the camera from a little above. On the
oak in front the rosette has its middle at the top of the ball and 42 broader leaves hang down from it, as painted. What lies
deep inside the neighbours is left out. Every point knows how open it lies, so the grooves can be darker.

**Oaks** (`tools/build_oak.py`). The four oaks of the painting have different builds, so each has a model of its own: `left`,
`smith`, `low` (behind Leina) and `front`. For each one the script holds a list of the round leaf balls the painting shows:
place and radius in pixels and how far in front of or behind the trunk. Trunk, arms and roots are measured the same way, and so
are the gaps where the painting lets the ground through. The trunks are closed columns, and the roots leave them close to the
ground. Their bark was measured with `tools/trunkfit.py`: about 200 colours per tree (48 at the one behind Leina), each a soft
patch 12 to 14 pixels from the next, and the builder adds the grain. What the painting cannot show, the sides and the back, is filled with
balls of the same kind. A fifth oak at the top left uses the model of the one behind Leina.

In the painting a leaf is either in the light and yellow, or in the shade and part of a calm dark green ball. The builder
follows that: leaves on the side of the light stand out one by one, the others melt into the ball, and the rim of a ball is
darker than its middle. Where the light comes from was measured for each of the four oaks. Four numbers per ball come from the
painting (`tools/ballfit.py`, `tools/leaf_tones.json`): how much of the ball is lit, how bright its lit leaves are, how light
its shade is and what hue the shade has. They are fitted on the finished look without blur and instruments. A ball that the
painting hides gets the light of the four measured balls next to it.

**Pines** (`tools/build_pine.py`). Four models. The plain one stands at the camp, at the top, at the back and at the lower left.
The one at the right edge has a tier more near the ground (`tall`). Its last number says how far the scene turns that tree, so
that the branches seen from the side are the ones drawn from the side. The pine in front and the one at the lower right have
their own (`front`, `right`): the end of every branch was read off in the painting, and at the lower right the branches are
broad soft bundles instead of single fingers.

**Birch** (`tools/build_birch.py`, `tools/birch_leaves.json`). 902 leaves stand at the places where the painting shows a leaf or a
soft dab, each with its measured size, turn and colour. 2,235 more fill the sides and the back. The trunks have the painted
width and the painted dark marks. `birchfit.py` measured the table. It is not needed to build the model.

**Soft bushes** (`tools/build_shrubs.py`, `tools/bush_light.json`). Six models of round leaf balls, made like the crowns of the oaks:
the bush at the left edge, the one behind the birch and four kinds that stand more than once. The light that the painting shows
on them is a small table, one pair of numbers for every 4 to 7 pixels: how light, how yellow.

**Berry bushes** (same script). The painting shows three bushes from one side each, so each has its own model. Leaves, sprays,
berries with their pale bloom, blossoms and twigs stand at their painted places. `build_bare_bush.py` builds the same three
without berries, for the time after picking.

**Flower bed** (`mound` in `tools/build_props.py`, `tools/touch_mound.json`). Moss, stones, leaves and blossoms at their painted places.

**Fallen branches** (`logs` in the same script, `tools/woodfit.py`, `tools/wood_tones.json`). The colour of the wood was measured in
short steps along every branch. The soft shade below has the shape of the branch and lies towards the lower right, as painted
(`assets/log_*_shade.png`, drawn by the same script).

**Light place by place** (`tools/placefit.py`, `tools/shown.py`, `tools/place_light.json`). For the four pine models a table with one pair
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
smoothed by 1.25 pixels. The faces are spared, because the eyes turned grey: `clearing.gd` looks up the head bones and tells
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
fell from 22.7 to 11.9. If a light picture is missing in `assets/`, the scene still runs and writes a warning.

**Poses** (`tools/posefit.py`, `poses.json`). The poses of the people are fitted to places measured in the painting. The rigs are
not changed. Simm followed as the last one: 24 places moved from 10.6 to 3.2 pixels away on average, the eyes to less than 1
pixel. The figure is set 2.6 cm lower along the line of sight, so that the boots meet the ground. The playable scene
(GAME-008) keeps Simm's calmer stance, because Simm turns every way there.

**Simm's shade.** In the painting it starts at both boots and runs down to the right, longer than the sun of this scene throws
it. It is laid on the ground as ten soft patches. `tools/shadefit.py` gave the start values, the rest was set by hand. At 19
places it differed from the painted colour by 8.7 of 255 on average. Four of the patches lie right at the soles and came last:
at 21 places around the boots the difference fell from 18.1 to 6.9. The sun throws no second shade of this figure here.

**Instruments** (`ui/`). Level box, hearts, sun and tool bar are drawn by code with pictures photographed from the item models.
`hudtest.tscn` draws the same instruments over any picture. Fonts: Outfit (SIL OFL) and DejaVu Serif Bold.

## How close it is, in numbers

Average brightness and its spread (0 to 255) in `review/clearing_v13.png`:

| Part | Painting, light / contrast | Scene, light / contrast |
|---|---|---|
| whole picture | 110.5 / 57.4 | 109.7 / 57.7 |
| clearing in the middle | 169.2 / 46.5 | 170.4 / 44.4 |
| top | 91.5 / 54.6 | 89.8 / 55.8 |
| left | 100.6 / 52.6 | 101.8 / 52.7 |
| right | 106.3 / 53.8 | 105.8 / 51.5 |
| bottom | 95.1 / 52.5 | 91.5 / 53.2 |

Mean colour: painting 116, 115, 55; scene 115, 114, 55.

Mean colour of the leaves of every tree (red, green, blue), over all pixels where the scene shows them, in the finished look
with blur:

| Leaves | Painting | Scene |
|---|---|---|
| Oak at the left | 115, 128, 45 | 110, 124, 49 |
| Oak at the smith | 104, 119, 39 | 105, 124, 43 |
| Oak behind Leina | 109, 120, 34 | 110, 126, 39 |
| Oak in front | 96, 114, 42 | 103, 121, 45 |
| Pine at the camp | 63, 93, 58 | 59, 92, 58 |
| Pine at the top | 44, 71, 43 | 40, 69, 42 |
| Pine at the right edge | 80, 108, 63 | 74, 105, 62 |
| Pine at the back | 33, 55, 37 | 24, 46, 31 |
| Pine at the lower left | 39, 63, 41 | 32, 58, 38 |
| Pine in front | 78, 98, 41 | 67, 89, 37 |
| Pine at the lower right | 65, 92, 49 | 61, 89, 48 |
| Birch | 151, 147, 32 | 149, 146, 30 |
| Berry bush at the left | 103, 110, 19 | 102, 109, 20 |
| Berry bush in front | 106, 110, 29 | 110, 114, 29 |
| Berry bush at the pine | 110, 118, 38 | 113, 120, 41 |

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
| this one (`review/clearing_v13.png`) | 1089 | trunks of the four oaks and crown of the front one modelled again, hue and calm of the turf, shades below the berry bushes |

In 28 boxes that lie on single sides of plants the mean brightness is off by 2.8 of 255 on average (v12: 2.6, v11: 3.1, v10: 4.6,
v9: 5.3, v6: 8.0, v5: 12.3). It rose because the yellow shoulder of the front oak is darker than before (176, painted 186) and the
lowest left part of the left oak lighter (106, painted 98).

The painted turf, sorted by brightness into eight steps, has 1.00 to 1.11 times the light of the scene in each colour. Its hue is off
by 2 percent at most, in the second darkest step by 5 percent in the blue. At the upper left the blue of the scene is 5 percent
too strong.

Seven checkers who had not worked on the scene compared version 12 with the painting on 27 December. They found light, colour and
places near and the shapes not: leaf clumps of three oaks that look at the viewer like flowers instead of hanging, boughs of the
pines like combs, missing plants at the forest edge, a light workbench with little iron, thin flowers, and shadows at the wrong
place below Leina, Bronkings and the workbench. The next versions follow that list.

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
python3 build_birch.py ../assets/birch.glb 8
python3 build_shrubs.py ../assets && python3 build_bare_bush.py ../assets
python3 build_props.py ../assets tent mound boulder bench can daisies logs stones
python3 build_posies.py ../assets && python3 build_grass.py ../assets && python3 build_turf.py ../assets
python3 layout.py && python3 layout.py --game
python3 scene_manifest.py ../assets ../layout.json ../assets/manifest.json
```

All models of the scene, the three picked berry bushes, the shade pictures of the branches and both turf pictures were built again
from an empty cache with these commands on 27 December and gave the same files.
`assets/manifest.json` lists parts, triangles, bounds, materials and sha256 of each, read back from the stored points. The
script stops when a model is missing, when the scene asks for a model that is in no list, when a part name appears twice or
when an index or a number is broken.

## How it was rendered

Godot 4.7.2 Forward+ on a software Vulkan driver (llvmpipe) on Linux under Xvfb. This is not the PC build and not the
PC's graphics card.

## Still open

- The small differences of the people are listed in their own packets (`ART-005/simm_colours_e002`, `NPC-001/leina_l004`,
  `NPC-001/bronkings_b003`).
- Simm's head is about 15 percent wider than the painted one. Face and skull are held on Codex's word, so only the user or
  Codex can reopen them. Eyes, mouth and chin sit where they are painted, the tips of the hair stand up to 12 pixels too far
  out. The hair lies in fewer and broader locks than painted, and less of the backpack shows.
- Forest outside the painted picture (behind, left and right) uses the same models at places I chose. The painting says
  nothing about it.
- Detail of 1.5 pixels is as strong as painted in the middle of all 141 fields, detail of 6 pixels 0.93 times. Single fields
  differ more: the finest detail is up to 1.6 times as strong as painted.
- Cast shadows are a little darker and less grey than painted. The shade of the boulder ends about 20 pixels lower than
  painted.
- Some models carry painted light in their colours, which Codex's brief for characters forbids and which I kept to trees and
  props: the leaf balls of the oaks (lit at the upper left, blue-green at the lower right), the boulder, the moss of the flower
  bed and the ivy on the tent. A turned oak turns that light with it. The four large oaks stand as they were measured, only
  the far one at the top left is turned. The upper branches of the birch are darker, as in the shade of the crown. The leaves
  of the pines, the birch, the bushes, the berry bushes and the flower bed carry the light that the painting shows at their place,
  on the side that looks at the viewer. Seen from behind they are lit evenly.
- Oak at the left, at the smith and behind Leina: their leaf clumps look at the viewer like rosettes. In the painting broad leaves
  hang down from the top of each clump. This is the next thing I change. Single leaves are more sharply cut than painted when seen close up. The hollows between the balls are lighter than
  the almost black green of the painting. Which leaf of a ball is lit is chance, only how many are lit was measured. The lit
  leaves of the oak at the smith are about 8 of 255 brighter than painted.
- Oak at the smith: its arms meet the leaves at a visible edge at (1333, 150) and (1590, 168).
- Oak behind Leina: its leaf balls are larger than painted.
- Far oak at the top left: a thin grey trunk that the painting shows far behind at (515 to 550, 60 to 150) is missing.
- Birch: single leaves are softer than painted, the lightest ones are 7 to 8 of 255 darker. The branches in the crown are 6 to 10
  percent too red. From the side the crown is about 1.05 m deep and 2.55 m wide.
- Pines: the one behind the camp pine is too dark (24, 46, 31; painted 33, 55, 37). The trunk of the camp pine stands about 14
  pixels to the left of the painted one, is wider and lighter. Its needles are cut deeper than painted, so the light tips are
  narrower. The branch at the lower left end of the pine at the right edge reaches about 10 pixels too far. The part of the
  pine in front that the tool bar covers in the painting is my guess.
- Tent: the edges of the ivy leaves are crisper. Three leaves at (643, 497) and (628, 434) are lighter and yellower. The tuft
  at the front foot (613, 622) reads as single leaves. The lit side of the front pole is 15 to 20 percent darker than painted.
- Berry bushes: the leaves in the lower half of the small one are rounder than the fine strokes of the painting. The crown of the
  one in front is a closed row, the painting shows separate spires. Berries are cleaner and rounder.
- Flower bed: the blossoms are more clearly drawn than the painted dabs. The plant below them at (460, 1010) is about 20 of 255
  too light, the pale stone at (511, 1027) 12 too dark. The far copy at (1222, 78) is lighter and yellower than the painted thing
  there.
- Workbench: hammer head and handle are darker than painted, the rim of the mug and the stone lighter. The cloth folds harder.
- Branches and stones: the moss of `stone_a` is smoother than painted. The left plant at the foot of the boulder is lighter. The
  painting has a faint seam and a lighter slab to the right of the workbench (1230 to 1311, 466 to 540), here there is none.
- Bushes: the yellow tips of the bush at the left edge run together. The meadow behind it is too dark (43, 59, 24 at (60, 512),
  painted 80, 92, 28). The bush to the right of the left oak has its gold mainly at the upper right.
- Trunks of the oaks: the grooves of the bark are softer than painted. Left oak: the end of the left root is a few pixels shorter
  and higher, from other sides it is almost white in the sun. Oak at the smith: left root 4 to 5 pixels too high, from above its
  two front roots look long. Oak in front: left root about 7 pixels too high and a little lighter, the fork is greyer in the
  painting.
- Oak in front: its shoulder at the upper left stands about 20 pixels too high and is less yellow than painted. Balls at (208, 784),
  (190, 800) and (6, 806) are too light, at (352, 846) and (170, 702) too dark.
- Flowers stand bunch by bunch where the painting has them, but single blossoms differ in number and turn.
- Slot 5 of the tool bar: the painting shows a leaf. The playable prototype (GAME-008) has the torch there.
- The frame rate on the PC has not been measured.
- A felled tree would leave its painted shade on this ground, because the shade is in the table. The playable prototype
  keeps real tree shadows for that reason.
