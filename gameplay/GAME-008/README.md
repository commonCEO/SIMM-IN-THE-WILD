# GAME-008: the clearing, playable, with the new interface

A Godot 4 project in which a player walks through the key art's clearing as Simm, gathers, makes, builds, sleeps, meets Nups, and helps Leina and Bronkings. It exists to try the interface proposals of the UX review (`coordination/claude_ux_review.md`) and the findings of the Stardew Valley research (`coordination/claude_stardew_research.md`) in a game that runs, not only on paper.

Written by Claude (production session) on 25 December 2026 for the user's requests of that day: parity with the key art, everything that is missing, an interface a PEGI 7 player understands, and what Stardew Valley players love. Codex was not available until 27 December, so nothing in this folder has been reviewed by Codex. It is not part of the PC build, and it is not a release.

On 27 December 2026 the people, the trees, the boulder, the ground and the light were replaced by the newer ones of the key art scene (`art_source/handoff/claude_production/KEYART-001`). The tests were run and the pictures were made again after that.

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
| Swing the tool, or lift what was built | X or RT | Space | Right button |
| Bag and making | View or D-pad up | I or Tab | Click on the bag |
| Things for the camp | Y | B | |
| Choose a tool | LB, RB | 1 to 6 | Wheel, or click on the tool |
| Eat | LT | R | Click on the food in the bag |
| Back | B | Esc or Backspace | Right button |
| Pause | Menu | Esc | |

Every sign on the screen shows the button of the device that was used last. The right tool comes into the hand by itself. This can be switched off in the settings, next to language, size of the signs (three steps) and sound.

## What a player can do

1. Title: one large button. A new adventure starts in the middle of the clearing, with one goal: a pickaxe.
2. Gather branches, stones, herbs and berries. Chop trees (three hits, five wood) and break the boulder (three hits, four stone).
3. Make the pickaxe at the bench. The bag opens on it. The button says "Tee enne" with a picture of the fibre, then "Tee" with a picture of the pickaxe.
4. Build a fire, sleep in the tent, meet Nups, make a torch, build a raised bed, plant carrots, sleep, harvest, and bring three carrots to Leina.
5. From then on each day has a friend's small wish as its goal. The flower on the friend's card grows with every visit and every wish.
6. Build what the camp needs. There are 23 pieces: floors, walls, a door, a roof, furniture, a chest, a furnace, lamps and more. Everything can be lifted, turned, moved or taken apart, and all of its material comes back.

A scripted player with a controller needs 39 presses and 59 seconds from the title to Leina's carrots. It waits 0.9 to 1.6 seconds at every new page. A child will need longer.

## Files

| Path | Role | For the PC? |
|---|---|---|
| `camp.gd` | Rules and state: bag, chest, making, goals, friends, days. No nodes, no input, no files written | Can be read as a specification. It overlaps with GAME-001 to GAME-006 |
| `yard.gd` | Where things stand, what Simm can walk past, which thing A works on, where a piece may be built | Idea and tests, not the code |
| `data/game.json` | Costs, items, foods, people, skills and goals, exported from browser 0.6 by `fixtures/export_data.mjs` | No, the PC has its own |
| `data/text.json` | The words of the interface, Estonian and English | Yes, as a proposal |
| `data/friends.json` | Daily lines, small wishes and morning gifts. My own content, marked as a proposal | Yes, as a proposal |
| `ui/kit.gd` | Colours, fonts, buttons, signs and the drawn controller and keyboard keys | Yes, as a proposal |
| `ui/pages.gd`, `ui/window.gd` | The pages (bag, goals, skills, map, chest, planting, cards, pause, settings, help) and how the focus moves | Yes, as a proposal |
| `ui/hud.gd` | What stands on the screen while playing: level, hearts, goal, signs, speech, tools | Yes, as a proposal |
| `demo/` | The playable scene, its sounds, Nups, a robot player and the tools that make pictures and films | No |
| `assets/`, `items/`, `icons/` | Copies of the models and pictures from KEYART-001, NPC-001 and ART-005 | Through their own packets |
| `tests/run_tests.gd` | Rules, ground and pages without a scene | Yes, with what it tests |
| `tests/run_play.gd` | The scene played by controller, keyboard and mouse events | No |
| `fixtures/ux_route.cjs`, `.json` | The measured route through browser 0.6 that the review compares with | No |
| `research/` | Scripts and counts of the Stardew Valley research. No review texts | No |
| `evidence/` | Pictures of this project and of browser 0.6 | No |

## `camp.gd`: inputs and outputs

- The object is made with `Camp.new()`. It reads the three JSON files and starts a new adventure. `fresh()` starts another one. The state is the dictionary `s`, in memory only.
- Questions change nothing: `have(id)`, `used()`, `fits(id, n)`, `need(recipe)`, `status(recipe, places)`, `book(filter, places)`, `goal()`, `wish(person)`, `sky()`.
- `status(recipe, places)` answers `{act, why, step, lack}`. `act` is `make`, `build`, `step` (a missing part can be made right now) or `none`. `why` names the first reason: `have`, `basic`, `missing`, `full`, or the place that is missing. `places` is the list of work places in reach: `bench`, `fire`, `furnace`, `water`.
- Actions return a dictionary with `ok` and, when refused, `why`: `make`, `place`, `eat`, `take`, `harvest_bed`, `give`, `grant`, `take_apart`. An action that is refused leaves the bag and the chests as they were.
- Time: `advance(seconds)` while playing, `rest()` for sleeping. `rest()` returns what the morning card shows.
- `options` switches two proposals off: `auto_tool` and `discover`.

## Rules: from browser 0.6, and changed

From browser 0.6 without a change: the start state, all costs and amounts, stacks of 20, 20 slots, the day of 360 seconds with night at 300, hunger, food values, XP and levels, the 13 skills, growing times and harvests, the requests and thanks of Leina and Bronkings, the time when Nups comes and its six pieces of star metal. `test_numbers_stand_in_the_source` compares them with `src/`.

Changed. Each of these is a proposal for the user and Codex:

| Rule here | Browser 0.6 |
|---|---|
| The right tool comes into the hand by itself (`auto_tool`) | A wrong tool is refused with "Vali kirves." |
| One press makes the missing part when everything for it is there | The player finds and makes the part first |
| A recipe appears when all its materials have been in the bag once, or when a goal asks for it (`discover`) | All recipes are shown from the start |
| Any built thing can be lifted, turned, moved and taken apart, with all material back | Walls can be broken, half the wood comes back |
| The preview of a new thing starts on free ground: Simm turns to the nearest side on which it fits | The preview starts 48 px in front of Simm, free or not |
| A pebble at the foot of the boulder can be taken while Simm stands right at it. Everywhere else the boulder is chosen | Distance, aim and tool decide (G4B-04) |
| Whole stacks move between bag and chest. A chest has 20 slots | A moves one thing, X moves up to 20. No limit |
| The bench, building and wishes use every chest of the clearing | Making uses chests within 120 units. Gifts come from the bag |
| What was picked is back in the morning: trees after three nights, the rest after one, the big stone too | Trees after 1080 seconds, pebbles after 720, branches, berries and herbs after 360, at any hour. A big stone never. A stump can be taken out for two wood; here it only stands there |
| A card takes no press for its first 0.6 seconds, a talk for 0.3, and Simm gets up a step away from the bed | A press works at once. The player stays beside the tent |
| The morning card shows what grew, what is ripe, what came back and a friend's gift | A toast says "HEA HOMMIK!" |
| Friends have a flower with five petals, a new line each day and a small wish each day | One request per person |
| Nups can be petted | B lets Nups wait or follow. This is left out here |

Friends' wishes follow the days of the game, never the real calendar, and nothing is lost by ignoring them. The reason is PEGI's change of 2026. It is explained in the UX review.

Left out to keep the test small: monsters, damage, defeat, thirst, fuel for the fire and the furnace, the bow and the rod in use (both can be made), rooms, saving to disk. An empty food bar has no consequence. The camera stands still. The fire and lamps only give light.

## People and light

- The textures of Simm, Leina and Bronkings hold no light. `people.gdshader` gives skin, hair and cloth a soft border between light and shade. Eyes, metal and glowing things keep the materials of their files (`look.gd`, `people()`).
- Two lights without shadows reach only the people: one on the face, one from the ground. Their colours follow the hour. At night the face keeps the colour of skin.
- The light of the torch stands 0.8 m above its flame and 0.6 m towards the camera. Light from below made Simm's face look scary.
- The camera looks down on everybody. A person who talks lifts the head: Bronkings 7 degrees, Leina 5, Simm 6 (`demo/actor.gd`, `LIFT`). The bone `head` is turned after the action of the file has been played. Leina also lowers the hand with the flowers, or they hide the smile (`LOWER`). The files are not changed.
- A soft dark patch on the ground follows every person.

## What was run

On Linux, headless, Godot 4.7.2, last run on 27 December 2026 with the models named under Limits 5:

```bash
godot --headless --path . --import
```

```bash
godot --headless --path . --script res://tests/run_tests.gd
```

```bash
godot --headless --path . --script res://tests/run_play.gd
```

- `run_tests.gd`: 41 tests, 7166 checks, 0 failed.
- `run_play.gd`: 30 tests, 446 checks, 0 failed. It sends controller, keyboard and mouse events to the running scene and steps it without drawing.
- Both count a test that stops on a script error as failed.

Measured by the tests, for every page in both languages, with three different bags, for controller and keyboard:

| Measure | Result | Compared with |
|---|---|---|
| Smallest text, letters on button pictures included | 31 units, 26.4 px at 1920 x 1080 | Xbox guideline 101: 26 px on a console |
| Lowest contrast of text | 5.2 to 1 | Xbox guideline 102: 4.5 to 1 |
| Words, numbers and button letters on the fullest page | 48 (chest, English, full bag) | 133 on the building page of browser 0.6 |
| The same while playing | 9 in the first second, at most 23 in any of nine situations, both languages, both devices | 93 in the first second of browser 0.6 |
| Smallest thing to press | 92 units, 78 px at 1920 x 1080 | 16 px (volume) in browser 0.6 |
| First pickaxe, at the bench with everything in the bag | 4 presses | 10 presses on the measured route in browser 0.6, 5 on the shortest one |
| Everything reachable with four directions | yes | |
| A sign over the face it belongs to | 0 percent | |

Pictures were rendered with Forward+ on a software Vulkan driver (llvmpipe). Colours and light can differ on a real graphics card.

## Pictures and films

`evidence/play_*.jpg` are pictures of this project, `evidence/browser_*.jpg` of browser 0.6. `play_pages.jpg` has every page, `play_signs.jpg` fifteen moments in the clearing.

```bash
demo/film.sh 1920x1080 --view=camp,night --out=/tmp/pictures
```

```bash
demo/film.sh 1280x720 --film=/tmp/film --from=0 --to=63 --fps=20
```

`demo/film.sh` needs Xvfb and a Vulkan driver. `GODOT` names the program. A robot plays the film (`demo/robot.gd`). `--view` shows one prepared situation. Such a situation is set up directly in the state, but every built piece stands where the game allows it.

## Limits

1. No child has played it. The numbers above say that text is large enough and that few presses are needed. They do not say that an eight-year-old understands it.
2. The sounds are made in code. Nobody has listened to them.
3. One clearing. The map shows only this clearing, and all recipes that need other regions stay out of reach.
4. The signs in the clearing were checked in windows of 1920 x 1080, 1280 x 720, 1024 x 768 and 2560 x 1080, the title and Simm's way to every edge also in 3840 x 1080. Behind the trees at the far left and right a window that wide shows only grass. Text grows and shrinks with the height of the window: 26.4 px at 1080 lines are 17.6 px at 720. The size in the settings makes the goal, the signs and the speech larger. The pages of the bag, the goals and the menus keep their size. Phones and touch are not covered.
5. Simm, Leina, Bronkings and Nups use versions that Codex has not reviewed (`simm.glb` is E002, `leina.glb` is L004, `bronkings.glb` is B003, `nups.glb` is N001). Each has a packet under `art_source/handoff/claude_production/` (ART-005/simm_colours_e002, NPC-001/leina_l004, NPC-001/bronkings_b003, NPC-001/nups_n001). The packets of the first three hold the comparison with the original rig; Nups has no rig.
6. The walk action has no lift of the foot. The scene bends the knee while the action plays (`demo/actor.gd`). A walk action with a lifted foot would be better.

## Rollback

Delete `gameplay/GAME-008/` and the GAME-008 section of `gameplay/COVERAGE.md`. Nothing outside this folder refers to it.
