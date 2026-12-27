# KEYART-001: the painted clearing in Godot

First saved 25 December 2026, last changed 27 December 2026, 05:40 UTC. Written by Claude. Not a parity claim and not a user approval.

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
Leina (NPC-001 L004) and Bronkings (NPC-001 B003) with their two light pictures, the understory plants (ENV-009 US001) and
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

`view.sh` shows single models. `--people=1` gives them the light of the people, `--key=1` adds the light layer (it needs
`--people=1`), `--clay=1` shows the bare shape and `--blend=blink` shuts the eyes.

## What is in it now

| Model | File in `assets/` | Triangles | Width x height x depth in m | Times in the scene |
|---|---|---|---|---|
| Oak | `oak` | 47,168 | 3.45 x 3.20 x 3.36 | 6 |
| Low oak | `oak_low` | 45,123 | 3.44 x 2.74 x 3.07 | 8 |
| Pine | `pine` | 37,878 | 2.31 x 3.22 x 2.11 | 16 |
| Twin birch | `birch` | 56,537 | 2.56 x 3.18 x 1.07 | 1 |
| Berry bush | `berry_bush` | 15,788 | 0.95 x 0.79 x 0.96 | 3 |
| Flower bed | `flower_mound` | 15,920 | 1.18 x 0.57 x 0.92 | 3 |
| Bush a | `mound_a` | 14,164 | 1.37 x 0.65 x 1.22 | 7 |
| Bush b | `mound_b` | 7,856 | 1.03 x 0.55 x 0.83 | 7 |
| Lime bush | `mound_lime` | 12,424 | 1.25 x 0.58 x 0.92 | 4 |
| Dark bush | `mound_dark` | 12,389 | 1.25 x 0.62 x 0.96 | 9 |
| Tent | `tent` | 15,508 | 1.67 x 1.58 x 1.01 | 1 |
| Workbench | `bench` | 11,632 | 1.07 x 0.86 x 0.86 | 1 |
| Boulder | `boulder` | 13,519 | 1.01 x 0.60 x 0.75 | 1 |
| Branch a | `log_a` | 1,900 | 0.38 x 0.09 x 0.31 | 1 |
| Branch b | `log_b` | 1,900 | 0.62 x 0.13 x 0.31 | 1 |
| Branch c | `log_c` | 1,898 | 0.61 x 0.19 x 0.34 | 1 |
| Stone a | `stone_a` | 1,100 | 0.32 x 0.17 x 0.25 | 1 |
| Stone b | `stone_b` | 1,060 | 0.42 x 0.20 x 0.29 | 1 |
| Pebble | `stone_c` | 400 | 0.14 x 0.08 x 0.11 | 2 |
| Meadow flowers, seven kinds | `posies` | 3,183 | seven pieces | 121 |
| Understory (ENV-009) | `understory_us001` | 11,776 | 1.10 x 0.29 x 0.63 | 26 |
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
of its own: one oak goes from yellow-green to a deep green, its neighbour hardly changes. The leaves of 22 plants therefore
get a factor that changes smoothly over the width and the height of the plant. For each of the three colours it has one gain
and five slopes. `lightfit.py` measures them: it compares a render with the painting in fields of 8 x 8 pixels at half size
and stops at the border of what the painting shows of a plant. It takes no pixel over, only these 18 numbers and the
measured part. The table belongs to this scene. The models and their textures do not know it, and wood is not touched. A tree
at another place needs new numbers. `layout.py --plain` leaves the table out.

**Light layer of the people**. The colour textures of the characters hold no direction of light. What the painting shows as
light on Leina and Bronkings is measured into `<name>_key.png` (`tools/touch.py`) and only this scene uses it.

**Poses** (`tools/posefit.py`, `poses.json`). The poses of the people are fitted to places measured in the painting. The rigs are
not changed.

**Instruments** (`ui/`). Level box, hearts, sun and tool bar are drawn by code with pictures photographed from the item models.
`hudtest.tscn` draws the same instruments over any picture. Fonts: Outfit (SIL OFL) and DejaVu Serif Bold.

## How close it is, in numbers

Average brightness and its spread (0 to 255) in `review/clearing_v6.png`:

| Part | Painting, light / contrast | Scene, light / contrast |
|---|---|---|
| whole picture | 110.5 / 57.4 | 109.7 / 57.1 |
| clearing in the middle | 169.2 / 46.5 | 169.8 / 45.5 |
| top | 91.5 / 54.6 | 87.6 / 50.5 |
| left | 100.6 / 52.6 | 100.8 / 50.0 |
| right | 106.3 / 53.8 | 111.9 / 55.6 |
| bottom | 95.1 / 52.5 | 90.6 / 52.6 |

Mean colour: painting 116, 115, 55; scene 116, 113, 54.

Mean colour of the crowns in 23 boxes on their leaves (red, green, blue), measured in the finished look with blur:

| Crown | Painting | Scene |
|---|---|---|
| Oak at the left | 125, 138, 47 | 117, 133, 48 |
| Oak at the smith | 91, 109, 35 | 81, 99, 30 |
| Oak behind Leina | 112, 125, 36 | 100, 111, 35 |
| Oak in front | 91, 111, 39 | 90, 108, 40 |
| Oak at the top left | 89, 95, 32 | 98, 100, 37 |
| Pine at the camp | 54, 82, 51 | 52, 78, 49 |
| Pine at the top | 40, 70, 45 | 39, 67, 43 |
| Pine at the right edge | 71, 100, 58 | 75, 98, 57 |
| Pine at the back | 49, 69, 40 | 46, 63, 30 |
| Pine at the lower left | 34, 60, 37 | 39, 64, 35 |
| Pine in front | 73, 94, 38 | 76, 89, 38 |
| Pine at the lower right | 62, 88, 47 | 68, 95, 49 |
| Birch | 155, 151, 37 | 167, 159, 44 |

`tools/rank.py` gives one number for the whole picture (lower is nearer): 1877 for this version, 2136 for the version of 27
December, 04:43 UTC, before the soft light. In 28 boxes that lie on single sides of plants the mean brightness is off by 8.0 of 255 on
average, before by 12.3.

The turf, sorted by brightness into eight steps, lies within 0.91 to 1.08 times the painted light in each colour. In the
shade its blue is too strong at the left (painted 0.84 times of it) and at the top (0.88).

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
python3 build_oak.py ../assets/oak.glb 11 && python3 build_oak.py ../assets/oak_low.glb 23 0.45
python3 build_pine.py ../assets/pine.glb 5 && python3 build_birch.py ../assets/birch.glb 8
python3 build_shrubs.py ../assets
python3 build_props.py ../assets tent mound boulder bench can daisies logs stones
python3 build_posies.py ../assets && python3 build_grass.py ../assets && python3 build_turf.py ../assets
python3 layout.py && python3 layout.py --game
python3 scene_manifest.py ../assets ../layout.json ../assets/manifest.json
```

All 24 models of the scene and both turf pictures were built again with these commands on 27 December and gave the same files.
`assets/manifest.json` lists parts, triangles, bounds, materials and sha256 of each, read back from the stored points. The
script stops when a model is missing, when the scene asks for a model that is in no list, when a part name appears twice or
when an index or a number is broken.

## How it was rendered

Godot 4.7.2 Forward+ on a software Vulkan driver (llvmpipe) on Linux under Xvfb. This is not the PC build and not the
PC's graphics card.

## Still open

- The small differences of the people are listed in their own packets (`ART-005/simm_colours_e002`, `NPC-001/leina_l004`,
  `NPC-001/bronkings_b003`).
- Forest outside the painted picture (behind, left and right) uses the same models at places I chose. The painting says
  nothing about it.
- The scene is crisper than the painting. Detail of 1.5 pixels is 2 to 5 times as strong in most parts, detail of 6 pixels
  0.86 to 1.6 times.
- Cast shadows are a little darker and less grey than painted. The ground between the pines at the right edge (1850 to
  1960, 740 to 810) is too light. A light strip of grass at (1450 to 1520, 1090 to 1110) is covered by a bush.
- Some models carry painted light in their colours, which Codex's brief for characters forbids and which I kept to trees and
  props: the crown of the oaks (yellow at the upper left, blue-green at the lower right), the boulder and the ivy on the tent.
  A turned oak turns that light with it. The oaks at the smith and behind Leina are turned and show it. The soft light of the
  scene hides a part of that. The leaves of all
  other plants are lighter on top of a bunch and darker between the bunches, without a side.
- Left oak: its upper left is a little too dark (brightness 144, painted 156), the lowest leaves at the left too light (117,
  painted 98). Lit leaves are larger, flatter and more angular than painted when seen close up.
- Oak at the smith: its sides have the painted light now (129 at the left, painted 125; 59 at the right, painted 58), the middle
  is too dark (95, painted 118). The shape is the largest difference among the trees: a closed umbrella of broad leaves, painted as
  about 17 round balls with dark gaps and three visible arms. The fork shows two branches in a V at (1502, 206), where the
  painting has one stem. The moss on its roots at (1453, 349) and (1529, 349) is missing. The trunk is narrower.
- Oak behind Leina: its left end (560 to 600, 20 to 65) is still less yellow than painted. Its trunk is about 85 pixels wide
  under the crown, painted 60 to 68.
- Front oak: its upper left is too dark (160, painted 186). The crown hangs lower and hides the painted arms and the gaps at
  (167, 963) and (60, 982).
- Birch: the left trunk is one piece of 22 to 28 pixels at y 860 to 910, where the painting has a slim branch of 11 to 15.
  Pale branch ends show at (1567, 847), (1615, 870) and (1662, 835). 81 percent of the painted leaf area is covered. The right
  rim hangs 15 to 20 pixels too low.
- Camp pine: its left side is darker than painted (85, painted 100), its right side a little lighter (62, painted 56). Between
  its tiers there are gaps where the painting has overlapping fans. The tips of the needles are paler and larger.
- Tent: the right cloth is too dark in its brightest part (602 to 650, 500 to 564). The ivy groups are smaller and tighter.
  The floor in the doorway is lighter.
- Berry bushes: the left one has a gap near (509, 777) and three extra berries at the top edge. The middle of the berries is
  lighter than painted (94, 148, 182; painted 50, 93, 148). The right one is flatter than the three painted tufts.
- Workbench: hammer head and handle are darker than painted, the rim of the mug and the stone lighter. The cloth folds harder.
- Branches and stones: the sawn end of `log_a` is larger and paler. `log_b` is lighter and more orange. The moss of `stone_a`
  is smoother.
- Bushes: the painted lumps at the lower right (1690 to 2048, 1080 to 1270) are few, big and smooth, mine are many small
  leaves in smaller bunches. The bush at the smith (1290 to 1450, 200 to 345) is a closed dome, painted loose and wide. The
  bush at the left edge (0 to 110, 480 to 660) is one even green without the painted yellow tips. The bush below the
  blossoms of the flower bed still looks like a smooth barrel and its middle stone like an egg. Close up the rims of the
  leaves show corners.
- Eight leaves of `mound_a` and `mound_lime` touch nothing, with gaps of 7 to 13 mm. In the pictures they do not stand out.
- Flowers stand bunch by bunch where the painting has them, but single blossoms differ in number and turn.
- Slot 5 of the tool bar: the painting shows a leaf. The playable prototype (GAME-008) has the torch there.
- The frame rate on the PC has not been measured.
- A felled tree would leave its painted shade on this ground, because the shade is in the table. The playable prototype
  keeps real tree shadows for that reason.
