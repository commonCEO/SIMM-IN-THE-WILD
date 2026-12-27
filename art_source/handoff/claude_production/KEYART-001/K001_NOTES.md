# KEYART-001: the painted clearing in Godot

**Work in progress, 27 December, 11:40 UTC:** the oaks and the pines in `assets/` are newer than the picture
`review/clearing_v9.png` and than the tables in this file. They were modelled again after the painting and are not finished.
The next version of these notes comes with the finished scene.

First saved 25 December 2026, last changed 27 December 2026, about 09:00 UTC. Written by Claude. Not a parity claim and not a user approval.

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
| `--plain` | no blur and no vignette |
| `--crop=x0,y0,x1,y1` | the same camera, but only this part of the picture (pixels of the painting, 2048 x 1270) fills the window |
| `--set=hud:0` | without the painted instruments |
| `--set=key:0` | people without the light layer of the key picture |
| `--set=bare:1` | without oaks, pines and birch |
| `--set=only:oak` | one kind of model only |
| `--set=mask:1,tufts:0,talls:0` | everything that is not ground in one flat colour, for the measuring scripts. The log shows seven lines about a missing material in this mode. They are harmless |
| `--set=shadow:0` | no cast shadows |
| `--set=ids:1` | every model in one flat colour of its own, for `tools/lightfit.py` |

`view.sh` shows single models. `--people=1` gives them the light of the people, `--key=1` adds the light layer of Leina or
Bronkings (it needs `--people=1`), `--clay=1` shows the bare shape and `--blend=blink` shuts the eyes.

## What is in it now

| Model | File in `assets/` | Triangles | Width x height x depth in m | Times in the scene |
|---|---|---|---|---|
| Oak at the left | `oak` | 45,531 | 3.54 x 3.22 x 2.77 | 4 |
| Oak at the smith | `oak_smith` | 43,446 | 3.60 x 3.36 x 2.70 | 1 |
| Oak behind Leina | `oak_low` | 27,668 | 2.49 x 3.01 x 2.33 | 8 |
| Oak in front | `oak_front` | 43,029 | 3.38 x 3.18 x 2.79 | 1 |
| Pine | `pine` | 48,018 | 2.31 x 3.22 x 2.10 | 15 |
| Pine at the right edge | `pine_tall` | 58,938 | 2.34 x 3.22 x 2.12 | 1 |
| Twin birch | `birch` | 56,537 | 2.56 x 3.18 x 1.07 | 1 |
| Berry bush | `berry_bush` | 13,998 | 0.91 x 0.78 x 0.91 | 3 |
| Flower bed | `flower_mound` | 27,517 | 1.15 x 0.57 x 0.89 | 3 |
| Bush a | `mound_a` | 14,744 | 1.37 x 0.64 x 1.24 | 8 |
| Bush b | `mound_b` | 7,856 | 1.03 x 0.55 x 0.83 | 6 |
| Lime bush | `mound_lime` | 11,280 | 1.32 x 0.61 x 0.96 | 4 |
| Dark bush | `mound_dark` | 10,514 | 1.28 x 0.65 x 0.91 | 9 |
| Tent | `tent` | 28,621 | 1.67 x 1.58 x 1.03 | 1 |
| Workbench | `bench` | 11,632 | 1.07 x 0.86 x 0.86 | 1 |
| Boulder | `boulder` | 13,519 | 1.01 x 0.60 x 0.75 | 1 |
| Branch a | `log_a` | 1,900 | 0.38 x 0.09 x 0.31 | 1 |
| Branch b | `log_b` | 1,900 | 0.62 x 0.13 x 0.31 | 1 |
| Branch c | `log_c` | 1,898 | 0.61 x 0.19 x 0.34 | 1 |
| Stone a | `stone_a` | 1,100 | 0.32 x 0.17 x 0.25 | 1 |
| Stone b | `stone_b` | 1,060 | 0.42 x 0.20 x 0.29 | 1 |
| Pebble | `stone_c` | 400 | 0.14 x 0.08 x 0.11 | 2 |
| Meadow flowers, seven kinds | `posies` | 3,183 | seven pieces | 124 |
| Understory (ENV-009) | `understory_us001` | 11,776 | 1.10 x 0.29 x 0.63 | 30 |
| Watering can | `watering_can` | 4,000 | 0.31 x 0.37 x 0.20 | in a hand |
| Daisies | `daisies` | 5,096 | 0.21 x 0.45 x 0.08 | in a hand |

Characters: Simm E002, Leina L004 and Bronkings B003. Their notes and manifests are in their own packets.

## How it is made

**Shapes** (`tools/clay.py`). A shape is a formula for the distance to its surface, so parts melt into each other with soft
joins. The surface is meshed, thinned and unwrapped, soft contact shade is baked and every texel is painted from its place
in 3D. Blender does the thinning and the unwrapping, on one thread, so that a build gives the same file every time.

**Leaves** (`tools/foliage.py`). Leaves are thin shells whose colour comes from a small palette picture. `cushions` lays
overlapping rows of leaves over a crown and leaves out what the painting shows as a gap. `sky` darkens leaves that lie deep
inside. `build_birch.py` has hanging strands (`tassel`, `weep`). `save_plant(..., apart=True)` writes wood and leaves as two
nodes, so that a light can shine on the wood alone.

**Oaks** (`tools/build_oak.py`). The four oaks of the painting have different builds, so each has a model of its own: `left`,
`smith`, `low` (behind Leina) and `front`. For each one the script holds a list of the round leaf balls the painting shows:
place and radius in pixels, how far in front of or behind the trunk, how far down the light reaches. Trunk, arms and roots
are measured the same way, and so are the gaps where the painting lets the ground through. What the painting cannot show, the
sides and the back, is filled with balls of the same kind. A fifth oak at the top left uses the model of the one behind Leina.

**Pines** (`tools/build_pine.py`). All pines share one model except the one at the right edge: the painting shows it with one more
tier of branches, and the word `tall` adds that tier.

**Places** (`tools/layout.py`). Every item stands at the pixel where the painting has it. The size comes from the painted top.
The script writes `layout.json` and the ground mask (red: earth, green: soft border, blue: how light the turf is, alpha:
contact shade). Item keys: `tone` darkens or tints a model as a whole, `bark` only its wood, `blot` is a soft dark patch
below a thing, `soles` are patches under feet, `dim: false` switches the cast shadow of an item off. The trees and bushes at
the edge have a `tone` that was measured at their place, because their light in the painting differs from tree to tree.

**Ground** (`ground.gdshader`, `turf.gdshaderinc`, `tools/build_turf.py`). The turf is a painted picture of soft
overlapping dabs that repeats every 2 m, with a second picture for its slopes. 11,000 low tufts and 1,700 tall ones take their
colour from the same place of the ground. The earth has slabs with worn seams.

**Brightness of the ground** (`tools/tonefit.py`, `tone.json`, `sand.json`). Two tables of 40 by 26 fields say how light turf
and earth are in each part of the picture. The script compares a render with the painting where both show free ground and
corrects the tables. They hold brightness, no colour and no picture. The tables carry the pools of shade below the trees,
because the painting has no outlines of crowns on the ground.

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
of its own: one oak goes from yellow-green to a deep green, its neighbour hardly changes. The leaves of 35 plants therefore
get a factor that changes smoothly over the width and the height of the plant. For each of the three colours it has one gain
and five slopes. `lightfit.py` measures them: it compares a render with the painting in fields of 8 x 8 pixels at half size
and stops at the border of what the painting shows of a plant. It takes no pixel over, only these 18 numbers and the
measured part. The table belongs to this scene. The models and their textures do not know it, and wood is not touched. A tree
at another place needs new numbers. `layout.py --plain` leaves the table out.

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

Average brightness and its spread (0 to 255) in `review/clearing_v9.png`:

| Part | Painting, light / contrast | Scene, light / contrast |
|---|---|---|
| whole picture | 110.5 / 57.4 | 110.2 / 57.7 |
| clearing in the middle | 169.2 / 46.5 | 170.8 / 45.0 |
| top | 91.5 / 54.6 | 90.1 / 53.6 |
| left | 100.6 / 52.6 | 101.6 / 51.0 |
| right | 106.3 / 53.8 | 108.4 / 56.0 |
| bottom | 95.1 / 52.5 | 91.2 / 52.2 |

Mean colour: painting 116, 115, 55; scene 116, 114, 55.

Mean colour of the crowns in 23 boxes on their leaves (red, green, blue), measured in the finished look with blur:

| Crown | Painting | Scene |
|---|---|---|
| Oak at the left | 125, 138, 47 | 116, 131, 45 |
| Oak at the smith | 91, 109, 35 | 89, 108, 36 |
| Oak behind Leina | 112, 125, 36 | 112, 125, 37 |
| Oak in front | 91, 111, 39 | 90, 111, 39 |
| Oak at the top left | 89, 95, 32 | 69, 79, 24 |
| Pine at the camp | 54, 82, 51 | 52, 79, 48 |
| Pine at the top | 40, 70, 45 | 34, 60, 40 |
| Pine at the right edge | 71, 100, 58 | 68, 91, 54 |
| Pine at the back | 49, 69, 40 | 39, 55, 28 |
| Pine at the lower left | 34, 60, 37 | 37, 59, 36 |
| Pine in front | 73, 94, 38 | 63, 81, 34 |
| Pine at the lower right | 62, 88, 47 | 59, 87, 48 |
| Birch | 155, 151, 37 | 165, 157, 42 |

`tools/rank.py` gives one number for the whole picture (lower is nearer):

| Version of 27 December | Number | What changed |
|---|---|---|
| 04:43 UTC (`review/clearing_v5.png`) | 2136 | |
| 05:37 UTC (`review/clearing_v6.png`) | 1877 | soft light over each plant |
| 07:10 UTC (`review/clearing_v7.png`) | 1607 | four measured oaks, new pines, birch, bushes, flower bed and tent, light fitted again |
| 07:52 UTC (`review/clearing_v8.png`) | 1605 | Simm's stance and shade as painted |
| this one (`review/clearing_v9.png`) | 1592 | painted light on Simm, darker shade right at the soles |

In 28 boxes that lie on single sides of plants the mean brightness is off by 5.3 of 255 on average, before by 8.0 and by 12.3.

The turf, sorted by brightness into eight steps, lies within 0.91 to 1.04 times the painted light in each colour. In the
shade its blue is too strong at the left (painted 0.83 times of it) and at the top (0.86).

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
python3 build_oak.py ../assets/oak.glb 11 0 left && python3 build_oak.py ../assets/oak_low.glb 23 0 low
python3 build_oak.py ../assets/oak_smith.glb 31 0 smith && python3 build_oak.py ../assets/oak_front.glb 37 0 front
python3 build_pine.py ../assets/pine.glb 5 && python3 build_pine.py ../assets/pine_tall.glb 5 tall
python3 build_birch.py ../assets/birch.glb 8
python3 build_shrubs.py ../assets
python3 build_props.py ../assets tent mound boulder bench can daisies logs stones
python3 build_posies.py ../assets && python3 build_grass.py ../assets && python3 build_turf.py ../assets
python3 layout.py && python3 layout.py --game
python3 scene_manifest.py ../assets ../layout.json ../assets/manifest.json
```

All 27 models of the scene and both turf pictures were built again with these commands on 27 December and gave the same files.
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
- The scene is crisper than the painting. Detail of 1.5 pixels is 2 to 4 times as strong in most parts, detail of 6 pixels
  0.8 to 1.4 times.
- Cast shadows are a little darker and less grey than painted. The shade of the boulder ends about 20 pixels lower than
  painted. A light strip of grass at (1450 to 1520, 1090 to 1110) is covered by a bush. In the painting a lit meadow with a
  small dark shrub lies behind the bush at the left edge (90 to 160, 500 to 590), here the grass is dark there.
- Some models carry painted light in their colours, which Codex's brief for characters forbids and which I kept to trees and
  props: the leaf balls of the oaks (lit at the upper left, blue-green at the lower right), the boulder, the moss of the flower
  bed and the ivy on the tent. A turned oak turns that light with it. The four large oaks stand as they were measured, only
  the far one at the top left is turned. The upper branches of the birch are darker, as in the shade of the crown. The leaves
  of all other plants are lighter on top of a bunch and darker between the bunches, without a side.
- All oaks: single leaves are larger and more sharply cut than painted when seen close up.
- Left oak: the middle of the crown has less contrast than painted (42, painted 52). The leaves at the far left are a little
  too yellow.
- Oak at the smith: the balls of its right group run into each other. Its arms meet the leaves at a visible edge at (1333, 150)
  and (1590, 168). The trunk changes less from light to dark than painted (contrast 14, painted 20). The moss on its roots is
  weaker. Seen from its left side the lowest group hangs low.
- Oak behind Leina: the left end is too light (162, painted 139) and its leaf balls are larger than painted.
- Front oak: the middle of the crown has more contrast than painted (46, painted 33), its right side is darker (71, painted 83).
  The gap at the fork is a little wider and shows darker grass.
- Far oak at the top left: darker than painted (69, 79, 24; painted 89, 95, 32). A thin grey trunk that the painting shows far
  behind at (515 to 550, 60 to 150) is missing.
- Birch: the left trunk stays thick up to (1585, 855), where the painting has a slim branch from (1590, 900) on. The crown is
  fuller at the right and covers most of the dark gaps between the branches. The bush behind the trunks is lighter than
  painted.
- Pines: the tips of the needles are larger and paler, and the fans lie further apart. The camp pine is darker at its left
  (90, painted 100). The pine behind it is too dark (39, 55, 28; painted 49, 69, 40), and so is the front pine (63, 81, 34;
  painted 73, 94, 38). The lower left of the pine at the right edge is darker than painted, its lowest row lighter.
- Tent: the edges of the ivy leaves are crisper. Three leaves at (643, 497) and (628, 434) are lighter and yellower. The tuft
  at the front foot (613, 622) reads as single leaves. The lit side of the front pole is 15 to 20 percent darker than painted.
- Berry bushes: the painted ones have three spires each, mine are rounder. Two berries at the upper edge (440, 702) and (491, 714)
  are not in the painting. Some berries in front are partly covered. One narrow leaf stands alone at (685, 785). The small bush
  at the camp pine is brighter than painted, and the soft leaves at its left foot are missing.
- Flower bed: the moss has small sharp dents. The stones are smoother and darker than painted. The heads of the bouquet merge in
  pairs.
- Workbench: hammer head and handle are darker than painted, the rim of the mug and the stone lighter. The cloth folds harder.
- Branches and stones: the sawn end of `log_a` is larger and paler. `log_b` is lighter and more orange. The moss of `stone_a`
  is smoother.
- Bushes: the ones at the lower right are a little too light and yellow (197, 193, 71; painted 186, 180, 55). The bush at the smith is
  crisper, with darker gaps between its branches. The bush at the left edge has small leaves where the painting has a few
  large blurred lumps with bright yellow tops, and its top is too low.
- Flowers stand bunch by bunch where the painting has them, but single blossoms differ in number and turn.
- Slot 5 of the tool bar: the painting shows a leaf. The playable prototype (GAME-008) has the torch there.
- The frame rate on the PC has not been measured.
- A felled tree would leave its painted shade on this ground, because the shade is in the table. The playable prototype
  keeps real tree shadows for that reason.
