# GAME-008: the clearing, playable, with the new interface

A Godot 4 project in which a player walks through the key art's clearing as Simm, gathers, makes, builds, sleeps, meets Nups, and helps Leina and Bronkings. It exists to try the interface proposals of the UX review (`coordination/claude_ux_review.md`) and the findings of the Stardew Valley research (`coordination/claude_stardew_research.md`) in a game that runs, not only on paper.

Written by Claude (production session) on 25 December 2026 for the user's requests of that day: parity with the key art, everything that is missing, an interface a PEGI 7 player understands, and what Stardew Valley players love. Codex wrote about the characters and the division of work on 26 December (392c36d, answered in `coordination/claude_production.md`). It has not reviewed anything in this folder. This prototype is not part of the PC build, and it is not a release.

On 27 December 2026 an independent check found faults in the rules, the scene and the documents. They were repaired, and the tests were extended. On the same day everything that stands in the clearing was replaced by the newer models of the key art scene (`art_source/handoff/claude_production/KEYART-001`): the people, all trees and bushes, the tent, the workbench, the boulder, branches, stones and flowers, with their places, the ground and the light. The new tent and trees take up other ground, so the border of the walkable ground and the footprints in `yard.gd` were measured again. Later on that day the oaks, the pine at the right edge, the birch, the berry bushes, the flower bed and the tent were replaced once more by the final models of that scene, and the plants got its soft light. All tests were run and all pictures and the map were made again after that. At about 14:00 UTC the oaks and pines were replaced by those of scene v11 (leaves and needles modelled one by one), and the finish of that scene came along: edges as soft as painted, faces and words sharp. At about 16:45 UTC the birch, the berry bushes, the soft bushes, the flower bed, two pines, the fallen branches and the seams of the ground of scene v12 followed. Each of the three berry bushes has its own model now, and its own picked twin. The tests were run again after both steps. At about 19:40 UTC scene v14 followed: Leina L005 and Bronkings B004 with redrawn faces, the pines with new boughs, the hanging clumps of the oaks, the new tent, workbench and boulder, the flowers in the grass, the plants at the edge of the forest, and one hue for each part of the turf. A picked berry bush keeps its soft dark patch on the ground now. At about 20:20 UTC scene v15 followed with new boughs on the four pines at the camp, at the right edge, at the back and in front. At about 22:25 UTC scene v16 followed: all seven pines, the bark and roots of the oaks with grass between the roots, the leaves of three oaks, the tent, the workbench, the boulder, two stones, the berry bushes, the flower bed, two more bushes at the left oak, and the ground. The crown sizes in `demo/world.gd` were measured again. Both suites were run again, and all pictures in `evidence/` and the map were made again.

## Start it

Open this folder in Godot 4.7 and press F5. The first start imports the models and takes about a minute.

```bash
godot --path gameplay/GAME-008
```

It was run here with Godot 4.7.2 on Linux only. Windows, the PC and a physical controller were not tried. The frame rate on a PC is not known.

## Controls

| Action | Controller | Keyboard | Mouse |
|---|---|---|---|
| Walk | Left stick, D-pad left, right and down | W A S D or arrows | Click or hold on the ground |
| Do what the sign says | A | E or Enter | Click on the thing: Simm walks there and does it |
| Swing the tool, also at a creature of the night, or lift what was built | X or RT | Space | Right button |
| Bag and making | View or D-pad up | I or Tab | Click on the bag |
| Things for the camp | Y | B | |
| Choose a tool | LB, RB | 1 to 6 | Wheel, or click on the tool |
| Eat | LT | R | Click on the food in the bag |
| Back | B | Esc or Backspace | Right button |
| Pause | Menu | Esc | |

Every sign on the screen shows the button of the device that was used last. The right tool comes into the hand by itself. This can be switched off in the settings, next to language, size of the signs (three steps), sound and "Rahulik öö" (calm night: nobody comes at night).

## What a player can do

1. Title: one large button. A new adventure starts in the middle of the clearing, with one goal: a pickaxe.
2. Gather branches, stones, herbs and berries. Chop trees (three hits, five wood) and break the boulder (three hits, four stone).
3. Make the pickaxe at the bench. The bag opens on it. The button says "Tee enne" with a picture of the fibre, then "Tee" with a picture of the pickaxe.
4. Build a fire, sleep in the tent, meet Nups, make a torch, build a raised bed, plant carrots, sleep, harvest, and bring three carrots to Leina.
5. From then on each day has a friend's small wish as its goal. The flower on the friend's card grows with every visit and every wish.
6. Build what the camp needs. There are 23 pieces: floors, walls, a door, a roof, furniture, a chest, a furnace, lamps and more. Everything can be lifted, turned, moved or taken apart, and all of its material comes back.
7. At night four small creatures of moss and mist come out of the forest. The light of a fire, a torch or a lamp makes them sink into mist. A touch costs one heart. Two hits send one away for the night. Whoever has no heart left wakes up the next morning at the tent with everything still there. With "Rahulik öö" in the settings nobody comes.

A scripted player with a controller needs 39 presses and 59 seconds from the title to Leina's carrots. It waits 0.9 to 1.6 seconds at every new page. A child will need longer.

## Files

| Path | Role | For the PC? |
|---|---|---|
| `camp.gd` | Rules and state: bag, chest, making, goals, friends, days. No nodes, no input, no files written | Can be read as a specification. It overlaps with GAME-001 to GAME-006 |
| `night.gd` | The creatures of the night: when they come, where they walk, light, touch, hits, calm night. No nodes, no input, no files | Yes, the rules, after a review. It asks `camp.gd` for the hour, the skills and the tool, and `yard.gd` for ways and free ground |
| `moss.gdshader`, `demo/moss.gd` | How a creature looks, moves and melts. The model is `NIGHT-001/moss/moss_m001.glb` | Yes, as a proposal |
| `yard.gd` | Where things stand, what Simm can walk past, which thing A works on, where a piece may be built | Idea and tests, not the code |
| `data/game.json` | Costs, items, foods, people, skills and goals, exported from browser 0.6 by `fixtures/export_data.mjs` | No, the PC has its own |
| `data/text.json` | The words of the interface, Estonian and English | Yes, as a proposal |
| `data/friends.json` | Daily lines, small wishes and morning gifts. My own content, marked as a proposal | Yes, as a proposal |
| `ui/kit.gd` | Colours, fonts, buttons, signs and the drawn controller and keyboard keys | Yes, as a proposal |
| `ui/pages.gd`, `ui/window.gd` | The pages (bag, goals, skills, map, chest, planting, cards, pause, settings, help) and how the focus moves | Yes, as a proposal |
| `ui/hud.gd` | What stands on the screen while playing: level, hearts, goal, signs, speech, tools | Yes, as a proposal |
| `demo/` | The playable scene, its sounds, Nups, a robot player and the tools that make pictures and films | No |
| `assets/`, `items/`, `icons/` | Copies of models and pictures from KEYART-001, NPC-001, NIGHT-001, ART-005, ENV-006, ENV-008, ENV-009 and ENV-010, and 18 files that were made for this prototype and are in no packet: 13 models by `KEYART-001/tools/build_crops.py` (`bed_empty`, `sprout`, `stump` and ten stages of the crops), the ground mask and the light of the earth by `KEYART-001/tools/layout.py --game`, and the faces of Simm, Leina and Bronkings by `KEYART-001/icons.gd` | Through their own packets. The 18 files need a packet first |
| `fixtures/manifest.json`, `fixtures/build_manifest.py` | The sha256 and the origin of all 189 files in `assets/`, `items/` and `icons/`, and the script that writes this list again after a file was replaced | No |
| `tests/run_tests.gd` | Rules, ground and pages without a scene | Yes, with what it tests |
| `tests/run_play.gd` | The scene played by controller, keyboard and mouse events | No |
| `fixtures/ux_route.cjs`, `.json` | The measured route through browser 0.6 that the review compares with | No |
| `research/` | Scripts and counts of the Stardew Valley research. No review texts | No |
| `evidence/` | Pictures of this project and of browser 0.6 | No |

## `camp.gd`: inputs and outputs

- The object is made with `Camp.new()`. It reads the three JSON files and starts a new adventure. `fresh()` starts another one. The state is the dictionary `s`, in memory only.
- Questions change nothing: `have(id)`, `used()`, `fits(id, n)`, `need(recipe)`, `status(recipe, places)`, `book(filter, places)`, `goal()`, `wanted()`, `friend(person)`, `wish(person)`, `can_give(person)`, `can_grant(person)`, `line(person)`, `sky()`. `friend(person)` answers with zeros for a person whom Simm has not met, and stores nothing.
- `status(recipe, places)` answers `{act, why, step, lack}`. `act` is `make`, `build`, `step` (a missing part can be made right now) or `none`. `why` names the first reason: `have`, `basic`, `missing`, `full`, or the place that is missing. `places` is the list of work places in reach: `bench`, `fire`, `furnace`, `water`.
- Actions return a dictionary with `ok` and, when refused, `why`: `make`, `place`, `eat`, `take`, `harvest_bed`, `give`, `grant`, `greet_nups`, `take_apart`. An action that is refused leaves the whole state as it was. The reasons besides those of `status()`:

  | `why` | Given by | Meaning |
  |---|---|---|
  | `build` | `make` | The thing is built with `place` |
  | `make` | `place` | The thing is made with `make` |
  | `missing` | `place`, `give`, `grant` | Material is missing. `place` does not make a missing part first |
  | `full` | `make`, `take`, `harvest_bed`, `give`, `grant`, `greet_nups`, `take_apart` | The bag has no room for what comes back |
  | `nothing` | `take_apart`, `grant` | Nothing is lifted, or the person has no wish now |
  | `given` | `give`, `greet_nups` | It was done before |
  | `gone` | `take`, `greet_nups` | The thing was picked already, or Nups has not come yet |
  | `growing` | `harvest_bed` | The plant is not ripe, or the bed is empty |
  | `no_food`, `not_hungry` | `eat` | Nothing in the bag can be eaten, or the food bar and the hearts are full |

- Time: `advance(seconds)` while playing, `rest()` for sleeping. `advance()` gives 20 XP at dawn and returns true when they fill a level. `rest()` returns what the morning card shows.
- `options` switches two proposals off: `auto_tool` and `discover`. `calm` switches the calm night on.
- For the night: `hurt(n)` takes hearts and returns true when none is left. `s.tufts` holds what creatures left behind, `{at, items}`, and `pick_tuft(i)` puts all of it into the bag or answers `full`.

## `night.gd`: inputs and outputs

- `Night.new(camp, yard)`. Each step: `night.step(dt, simm, lights, waiting)`. `lights` is a list of `{at, r}`, with `r` from `light_of(id)`. `waiting` is true while Simm talks or builds. Do not call it while a page is open.
- It returns what happened: `night` (with `calm`), `shape`, `oh` (the light has found one), `mist`, `touch` (one heart), `leave`. The caller takes the heart, shows the signs and plays the sounds.
- `list` holds who is there: `at`, `look`, `melt` from 0 (whole) to 1 (mist), `state`. `near(simm)` names the one that a swing would reach, `hit(simm)` is the swing. It returns `{at, last}`, and with `last` the caller gives `XP` and puts down `LEFT`.
- `clear()` for sleep and for a new adventure. The state is in memory only. A night that is loaded in the middle starts from the beginning, as in 0.6 (`game.js:125`).

## Rules: from browser 0.6, and changed

From browser 0.6 without a change: the start state, all costs and amounts, stacks of 20, 20 slots, the day of 360 seconds with night at 300, hunger, food values, XP and levels, the 13 skills, growing times and harvests, the requests and thanks of Leina and Bronkings, the time when Nups comes and its six pieces of star metal. XP is 8 for making, 5 for building and 20 for a night that Simm was awake, and the skill `mason` doubles the slabs, as in 0.6. Two tests compare with `src/`: `test_data_comes_from_browser_0_6` compares the hashes of `src/model.js` and `src/i18n.js` with those of the export, and `test_numbers_stand_in_the_source` looks for 14 lines with numbers in `src/game.js` and `src/model.js`. Both need `src/` in the place it has in the repository. Without it they print a note and compare nothing.

Changed. Each of these is a proposal for the user and Codex:

| Rule here | Browser 0.6 |
|---|---|
| The right tool comes into the hand by itself (`auto_tool`) | A wrong tool is refused with "Vali kirves." |
| One press makes the missing part when everything for it is there | The player finds and makes the part first |
| A recipe appears when all its materials have been in the bag once, or when a goal asks for it (`discover`) | All recipes are shown from the start |
| Any built thing can be lifted, turned, moved and taken apart, with all material back | Walls can be broken, half the wood comes back |
| The preview of a new thing starts on free ground: Simm turns to the nearest side on which it fits. In a row of walls, windows or floors this holds for the first piece. After it the preview waits on the piece that was just built until Simm walks on | The preview starts 48 px in front of Simm, free or not |
| A pebble at the foot of the boulder can be taken while Simm stands right at it. Everywhere else the boulder is chosen | Distance, aim and tool decide (G4B-04) |
| Whole stacks move between bag and chest. A chest has 20 slots | A moves one thing, X moves up to 20. No limit |
| The bench, building and wishes use every chest of the clearing | Making uses chests within 120 units. Gifts come from the bag |
| What was picked is back in the morning: trees after three nights, the rest after one, the big stone too | Trees after 1080 seconds, pebbles after 720, branches, berries and herbs after 360, at any hour. A big stone never. A stump can be taken out for two wood; here it only stands there |
| A card takes no press for its first 0.6 seconds, a talk for 0.3, and Simm gets up a step away from the bed | A press works at once. The player stays beside the tent |
| The morning card shows what grew, what is ripe, what came back and a friend's gift | A toast says "HEA HOMMIK!" |
| Friends have a flower with five petals, a new line each day and a small wish each day | One request per person |
| Nups can be petted | B lets Nups wait or follow. This is left out here |
| Dusk: from second 255 on the sun sinks, and the sign "Läheb pimedaks" comes once | Dark at once at second 300, no sign before it |
| One goal at a time, with a picture for each thing that is still missing | Eight steps, each with a full sentence |
| Holding A goes on with the work until the thing is taken | One press for each hit |
| At night: creatures of moss and mist | Four figures with a human shape (`game.js:473`) |
| In the light a creature sinks into mist, and ten seconds later it takes shape again somewhere in the dark | They run away from the light |
| After a touch the creature is mist for ten seconds | It stays and takes a heart every two seconds |
| Every lamp keeps the creatures away, as far as a torch | Fire and torch only |
| They wait while Simm talks or builds, and nobody is there in the first two seconds of the night | They go on, and they are there at once |
| What a creature had collected lies in a tuft of moss until Simm walks over it with room in the bag | It lies on the ground for 600 seconds and is picked up with A |
| "Rahulik öö" in the settings: nobody comes at night | No such switch |
| Without hearts: the morning card, with the food as after sleeping | An overlay, then the morning with full food and water |
| With a full bag the thing stays where it is | The thing is taken, and what it gives lies on the ground for 600 seconds (`game.js:345`) |

Friends' wishes follow the days of the game, never the real calendar, and nothing is lost by ignoring them. The reason is PEGI's change of 2026. It is explained in the UX review.

Left out to keep the test small: the animals, thirst, fuel for the fire and the furnace, the bow and the rod in use (both can be made), rooms, saving to disk. An empty food bar has no consequence. The camera stands still. The fire is the place to cook and gives light. It needs no fuel, so it always burns and always protects; in 0.6 it has to burn (`game.js:469`). Seven of the 13 skills can be learned but change nothing here, because their part of the game is left out: `quickdraw`, `smelter`, `angler`, `star`, `frost`, `leap` and `helper`.

## People, plants and light

- The textures of Simm, Leina and Bronkings hold no light. `people.gdshader` gives Leina, Bronkings and the things that people carry a soft border between light and shade, their metal included. Only eyes, glowing things, and Simm with the lids keep the materials of their files (`look.gd`, `people()`).
- Two lights without shadows reach only the people: one on the face, one from the ground. Their colours follow the hour. At night the face keeps the colour of skin.
- The light of the torch stands 0.8 m above its flame and 0.6 m towards the camera. Light from below made Simm's face look scary.
- The camera looks down on everybody. A person who talks lifts the head: Bronkings 7 degrees, Leina 5, Simm 6 (`demo/actor.gd`, `LIFT`). The bone `head` is turned after the action of the file has been played. Leina also lowers the hand with the flowers, or they hide the smile (`LOWER`). The files are not changed.
- A soft dark patch on the ground follows every person.
- The leaves of 34 plants get a factor for each colour that changes smoothly over the plant (`plant.gdshaderinc`; the numbers are the `light` entries of `layout.json`). They were measured in the painting and belong to these places. The models hold none of it. A bush keeps this light when its berries are picked.
- `overlay.gdshader` is the last touch over the drawn world: it softens edges by 1.25 pixels at a width of 2048, less in a smaller window, and darkens the corners. The heads of Simm, Leina, Bronkings and Nups keep clear eyes (`clearing.gd`, `_faces()`). Signs, tool bar and windows are drawn above it and stay sharp.
- The 9 trees around the walkable ground turn half open when they cover a good part of Simm (`veil.gdshader` for the leaves, the distance fade of the material for the wood). The outlines of their crowns are in `demo/world.gd`, `CROWN`. The oak at the left does it at the most places. On a net of 10 cm, 3,202 places are free to walk on. At none of them does a plant that stays closed cover three or more of the eight points of Simm's body that `hidden()` looks at.

## What was run

On Linux, headless, Godot 4.7.2, last run on 28 December 2026, 06:35 UTC, with the models named under Limits 5:

```bash
godot --headless --path . --import
```

```bash
godot --headless --path . --script res://tests/run_tests.gd
```

```bash
godot --headless --path . --script res://tests/run_play.gd
```

- `run_tests.gd`: 60 tests, 7942 checks, 0 failed. Without the folder `src/` beside `gameplay/` the comparison with the source is left out, and the test prints that.
- `run_play.gd`: 45 tests, 947 checks, 0 failed. It sends controller, keyboard and mouse events to the running scene and steps it without drawing.
- Both count a test that stops on a script error as failed.
- Words after `--` run only the tests with one of them in the name, for example `-- moss calm`. In one other order (`-- test_keyboard holding_a flowers`) Godot's renderer without pictures logs `Parameter "material" is null`, and that test counts it as an error. The version before the creatures does the same in that order. The cause was not looked for.

Measured by the tests, for every page in both languages, with three different bags, for controller and keyboard:

| Measure | Result | Compared with |
|---|---|---|
| Smallest text, letters on button pictures included | 31 units, 26.4 px at 1920 x 1080 | Xbox guideline 101: 26 px on a console |
| Lowest contrast of text | 5.2 to 1 | Xbox guideline 102: 4.5 to 1 |
| Words, numbers and button letters on the fullest page | 48 (chest, English, full bag) | 133 on the building page of browser 0.6 |
| The same while playing | 9 in the first second with a controller in Estonian, as browser 0.6 was measured, and up to 16 with another device or language; at most 23 in any of nine situations | 93 in the first second of browser 0.6 |
| Smallest thing to press, with the focus on it or with the mouse alone, on the pages and on the play screen | 92 units, 78 px at 1920 x 1080. The place that counts can be larger than the drawing: the answers in a speech bubble are drawn 42 px high | 16 px (volume) in browser 0.6 |
| First pickaxe, at the bench with everything in the bag | 4 presses | 10 presses on the measured route in browser 0.6, 5 on the shortest one |
| Everything reachable with four directions | yes | |
| A sign over the face it belongs to | 0 percent | |

Pictures were rendered with Forward+ on a software Vulkan driver (llvmpipe). Colours and light can differ on a real graphics card.

## Pictures and films

`evidence/play_*.jpg` are pictures of this project, `evidence/browser_*.jpg` of browser 0.6. `play_pages.jpg` shows every page except the title, which is in `play_title.jpg`. `play_signs.jpg` shows fifteen moments in the clearing. These were made on 27 December. `play_moss.jpg` is from 28 December: four creatures in front of Simm, three of them in the light of a fire, a touch that costs a heart, and the settings with "Rahulik öö". The settings page in `play_pages.jpg` is the one before, with four rows.

```bash
demo/film.sh 1920x1080 --view=camp,night --out=/tmp/pictures
```

```bash
demo/film.sh 1280x720 --film=/tmp/film --from=0 --to=63 --fps=20
```

`demo/film.sh` needs Xvfb and a Vulkan driver, and it makes the folders. `GODOT` names the program. `LIMIT` is the time in seconds after which the script stops Godot and says so: 600, and 6000 for `--film`. The film above has 1,261 pictures. One picture took 3.06 and 3.54 seconds in two earlier films on four cores with the software driver, so the whole film takes 64 to 74 minutes there. On 27 December 2026 the seconds 0 to 32 and 54 to 62.5 were drawn with the current models in two processes side by side: 813 pictures in 29 minutes, 4.0 to 4.4 seconds for each picture, while other pictures were drawn on the same four cores. The script takes this software driver (llvmpipe) unless `VK_ICD_FILENAMES` names another one. On a PC with a graphics card set it to the file of that card's driver. A robot plays the film (`demo/robot.gd`). `--view` shows one prepared situation. Such a situation is set up directly in the state, but every built piece stands where the game allows it.

## Limits

1. No child has played it. The numbers above say that text is large enough and that few presses are needed. They do not say that an eight-year-old understands it.
2. The sounds are made in code. Nobody has listened to them.
3. One clearing. The map shows only this clearing, and all recipes that need other regions stay out of reach.
4. The signs in the clearing were checked in windows of 1920 x 1080, 1280 x 720, 1024 x 768 and 2560 x 1080, the title and Simm's way to every edge also in 3840 x 1080. Behind the trees at the far left and right a window that wide shows only grass. Text grows and shrinks with the height of the window: 26.4 px at 1080 lines are 17.6 px at 720. The size in the settings makes the goal, the signs and the speech larger. The pages of the bag, the goals and the menus keep their size. Phones and touch are not covered.
5. Simm, Leina, Bronkings and Nups use versions that Codex has not reviewed (`simm.glb` is E002, `leina.glb` is L005, `bronkings.glb` is B004, `nups.glb` is N001). Each has a packet under `art_source/handoff/claude_production/` (ART-005/simm_colours_e002, NPC-001/leina_l005, NPC-001/bronkings_b004, NPC-001/nups_n001). The packets of the first three hold the comparison with the original rig; Nups has no rig.
6. The walk action has no lift of the foot. The scene bends the knee while the action plays (`demo/actor.gd`). A walk action with a lifted foot would be better.

## Rollback

1. Move `fixtures/ux_route.cjs`, `fixtures/ux_route.json`, `evidence/browser_*.jpg` and `research/` to `coordination/`, and correct the links in `claude_ux_review.md` and `claude_stardew_research.md` there. These measurements exist only here.
2. Delete `gameplay/GAME-008/` and the GAME-008 section of `gameplay/COVERAGE.md`.
3. Remove the entry G8-31 from `gameplay/GAME-007/fixtures/gap_ledger_src.py` and run `build_gap_ledger.py` there again, or the tests of GAME-007 fail.
4. These files mention GAME-008 and need a look: `coordination/claude_deliveries.md`, `claude_production.md`, `claude_stardew_research.md` and `claude_ux_review.md`, and under `art_source/handoff/claude_production/` the notes `E001_NOTES.md`, `E002_NOTES.md`, `B002_NOTES.md`, `B003_NOTES.md`, `L003_NOTES.md`, `L004_NOTES.md` and `N001_NOTES.md`.
