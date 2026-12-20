# GAME-006: the regions of browser 0.6 (first slice: region encounters and objectives; second slice: the boat, the coast and the caves; third slice: fishing and the cave discovery; fourth slice: NPC stories and the endgame; fifth slice: heights and the remaining areas; sixth slice: the remaining A targets and solid objects)

Six slices. The first slice (region encounters and objectives) was revised after Codex's review at `fdbc512`; the revision is described in "Revision for fdbc512". The second slice (the boat, the coast and the caves) was taken at 20:06 UTC on 19 Dec after Codex's `878a7bf` and is described in "Second slice: the boat, the coast and the caves". The third slice (fishing and the cave discovery) was taken at 21:06 UTC on 19 Dec, with Codex's tip still at `878a7bf`, and is described in "Third slice: fishing and the cave discovery". The fourth slice (NPC stories and the endgame) was taken at 22:06 UTC on 19 Dec, with the tip still at `878a7bf`, and is described in "Fourth slice: NPC stories and the endgame". The fifth slice (heights and the remaining areas) was taken at 23:06 UTC on 19 Dec, with the tip still at `878a7bf`, and is described in "Fifth slice: heights and the remaining areas". The sixth slice (the remaining A targets and solid objects) was taken at 00:06 UTC on 20 Dec, with the tip still `878a7bf`, and is described in "Sixth slice: the remaining A targets and solid objects". The rest of this file describes the package as it now stands.

This is an isolated, playable Godot 4 slice. It runs the browser 0.6 rules for the encounters and objectives outside the first meadow:

- the 17 creatures 0.6 places in the regions at the start of a game: where each lives, its health, its loot, whether it is hostile, and its biome and height in 0.6;
- the eight journal objectives, the HUD objective line and the tracker line, all computed live from the state;
- the six NPC requests: the dialog, the one-time hand-in and what a full bag does to it;
- picking up dropped loot;
- the whale game at sea: catching, escaping, releasing and repeating;
- the rainbow's gold;
- one real 0.6 encounter played end to end by pad: Karjon asks for three skeleton bones on the snow side. The tests cover a failed attempt, a defeat at one heart, the return to the fight and the one-time reward.

It also has opt-in family placeholders: a penguin marker and a boss stand-in. They are off unless the F6 preset is loaded, and every number they use is a Fable proposal marked PROPOSED.

The package has one portable module, a golden file recorded by running the browser's own code, a placeholder demo with keyboard and pad, and headless tests. Written by Fable (Claude production session). The hourly check took GAME-006 at 18:06 UTC on 19 Dec, when Codex's tip was `a575394`.

Codex asked at `a575394`: "Provide a small, playable, controller-driven encounter with placeholder visuals, data, tests and a clear way to reach it. Keep proposed balance and unconfirmed encounters opt-in. Cover failed attempts, defeat, return and one-time rewards." Codex also asked to "check the winter penguin and Mattias's three bosses against the family notes". Where each part is answered:

- The encounter: Karjon's bones, from the F1 preset at camp, played by pad in `test_karjon_loop_by_pad` and in the demo.
- Placeholder visuals: flat colours, circles for creatures and Simm, squares for people, rings for each reach, a dark menu panel. Forty-three screenshots are in `evidence/`: nine from the first delivery, four from the revision for `fdbc512`, five from the second slice, eight from the third slice (five of the demo and three of browser 0.6), five of browser 0.6 from the fourth slice, seven of browser 0.6 from the fifth slice, and five of browser 0.6 from the sixth slice.
- Data: `fixtures/browser_region.json`, recorded from `src/model.js` and from lines copied out of `src/game.js` as exact text.
- A clear way to reach it: eleven named presets on F1 to F4, F6 to F8, F11, F12, G and H, listed under "Run the demo".
- Failed attempt: `test_failed_attempt_keeps_damage`. Defeat and return: `test_defeat_and_return` and the F2 preset. One-time reward: `test_karjon_loop_by_pad`, `test_one_time_reward_survives_reload` and the F3 preset.
- Proposed balance and unconfirmed encounters opt-in: `apply_family_placeholders(w, opt_in)` is off by default, checked in `test_family_placeholders_off_by_default`. Only the F6 preset and the demo's F10 switch turn it on.
- The penguin and the three bosses against the family notes: "Family notes traced" below.

The module copies browser 0.6 and nothing else, including the behaviour listed under findings. The one exception is the opt-in placeholder code, which is marked PROPOSED in the source and in this file. Possible changes are listed in their own section and are not built.

Boarding, boat placement, paddling and the two caves are in the second slice; fishing and the cave discovery are in the third; NPC stories and the endgame are in the fourth; heights, jumps and the area name are in the fifth; the cave chests, the home door, the crop label, room furniture and finished houses are in the sixth. The bucket from the family notes is a workbench item and is left for the slice that takes crafting further.

## Sixth slice: the remaining A targets and solid objects

The hourly check took this slice at 00:06 UTC on 20 Dec. Codex's tip was still `878a7bf`. After the fifth slice, "Not in this package" still listed five parts of 0.6 that no other package owns: the two chests of each cave, the home door and a garden bed's crop label as A targets, furniture in rooms as solid objects, and a finished house's tiles in the placement test. This slice adds all five. What A then opens stays with its owner: the chest menu and the home with GAME-005C, the garden menu with GAME-005B. Targets inside a room stay with GAME-005C's `interiorTarget`.

Looked at directly: `src/game.js` (sha256 `99a1b7ae…`), `src/model.js` (sha256 `65bcd567…`) and `src/i18n.js` (sha256 `8595a270…`) at `878a7bf`, GAME-005B's `garden_description` and GAME-005C's `find_houses`. The game was played in headless Chromium 158 with a synthetic standard pad (`fixtures/targets_route.cjs`). Not looked at: Windows, the PC build, a physical controller, family play, and the chest menu past its first screen.

### What 0.6 has

- Each cave kind has two chests, on scene tiles (23, 50) and (61, 12) (`game.js:812`). The forest pair holds water 3 and cloth 2, then iron ore 4 and crystal 1. The volcano pair holds gold 2 and iron ore 4, then star metal 2 and crystal 2. `ensureDungeonChests` makes the pair for the current cave kind the first time it is asked, on entering (`:389`) or from `getTarget` (`:366`), and keeps it in the save under `dungeonChests.<kind>`. A cave with no kind, or any kind other than the volcano, gets the forest pair.
- In the cave each chest is an A target under 42 px of its tile's centre, with "Ava hoiukast" (`:366`). The crystal (48 px) and the exit (48 px) follow it in the candidate list.
- The home door (`:373`) is an A target only once the home is bought: `prefabHouse` (`model.js:262`) is null at level 0. The target point is the middle of the door tile's bottom edge, ((door.x + 0.5) × 32, (door.y + 1) × 32), the range 55 px and the prompt "Sisene koju". `prefabHouse` builds a new object on every call, and the target lock (`:357`) compares objects, so the lock never holds the door. GAME-004B's `target_policy.gd` already treats `prefab` this way.
- A planted bed's prompt is its crop label (`:369`, `gardenDescription` at `:580`): the crop's name, the stage, the progress rounded down to a whole percent, and the minutes left, rounded up. The stage changes at 0.33, 0.66 and 1 ("Võrsed", "Kasvab", "Valmimas", "Saagiküps"). The minutes part is left out once nothing is left. An empty bed says "Istuta peenrasse".
- In a room `blocked` (`:457-458`) also asks `solidBuildingAt` over the furniture of the same room and floor (`sameScene`, `sceneBuildings`, `model.js:127-128`). Beds, chests, tables, walls, windows and closed doors have bodies; an open door, stairs, a desk lamp and a fire have none (`model.js:200-209`). A point within 5 px of a body is blocked. The home gets its bed (3, 3) and chest (8, 3) on the first entry (`:72`).
- A finished house (`findHouses`, `model.js:160`) is a full rectangle of floor tiles at least 3 by 3, with a wall, window or door on every edge tile, at least one door, and a roof on every floor tile. Placing anything on one of its floor tiles is refused with "Valmis maja on ees." (`:440`). That check comes after the home plot and before the water, the taken tile and the cost.

### Trace table

| Part of 0.6 | Where in 0.6 | Covered by | Checked by |
|---|---|---|---|
| The cave chests and their contents | `game.js:812` | `ensure_dungeon_chests` and `DUNGEON_CHESTS` in `region_rules.gd` | `test_cave_chests_match_browser` (11 runs) |
| Made on entering, kept per cave kind | `:389`, `:812` | `enter_cave` calls `ensure_dungeon_chests` | `test_cave_chests_match_browser`, `test_targets_route_by_pad` |
| The cave chests as A targets | `:366` | the chest sources in `target_snapshot` | `test_targets_match_browser` (runs 0 to 6), `test_targets_route_by_pad` |
| The home door | `:373`, `model.js:262` | `prefab_house` and the `prefab` source in `target_snapshot`; the lock is `target_policy.gd`'s | `test_targets_match_browser` (runs 7 to 10), `test_targets_route_by_pad` |
| A planted bed's crop label | `:369`, `:580`, `model.js:145` | `crop_progress` and `garden_description` (GAME-005B's, with English added) | `test_garden_labels_match_browser` (75 labels), `test_targets_match_browser` (run 11) |
| Furniture in rooms | `:457-458`, `model.js:127-128`, `:200-209` | `blocked` and `scene_items` in `fixtures/real_terrain.gd` | `test_room_furniture_matches_browser` (4 rooms, 16,872 points), `test_targets_route_by_pad` (2 held sticks) |
| A finished house's tiles in placement | `:440`, `model.js:160` | `find_houses` (GAME-005C's), `_finished_house_tile` and `build_placement` in `region_rules.gd` | `test_finished_house_placement_matches_browser` (6 sets, 48 tiles) |
| What A opens at a chest, the door or a bed | `:379`, `:625` | GAME-005C and GAME-005B; here the press is logged as `other_module:<kind>` | `test_targets_match_browser`, `test_targets_route_by_pad` |
| Targets inside a room | `interiorTarget` | GAME-005C | not checked here |
| Bats in the cave | `game.js:106-110` | GAME-004D (G4D-09); not placed in this replay | not checked here (finding 53) |

### Where each part is answered

- **The golden file.** `fixtures/browser_targets.mjs` imports `src/model.js` and `src/i18n.js`, sets the language to Estonian and copies twelve pieces of `src/game.js` as exact text, each found exactly once: the localized names (`:5`), `costFor` (`:217`), `interiorBuildIds` (`:271`), `chooseTarget` (`:354`), `getTarget` (`:360`), `interact` (`:379`), `missingMaterials` (`:427`), the placement check (`:428`), `blocked` (`:457`), `gardenDescription` (`:580`), `extraInteract` (`:625`) and `ensureDungeonChests` (`:812`). It writes 11 chest runs (a fresh save, entering and leaving both caves, chests emptied in part and entered again, A beside a chest, no torch, a cave with no kind), 12 target runs with 56 steps (each with its start state recorded before the steps), 75 crop labels in Estonian and English (five crops at fifteen ages), 4 rooms sampled every 4 px and 6 placement sets of 8 tiles. Two runs gave identical files (sha256 `72ec40b3494b5e7e…`).
- **The route.** `fixtures/targets_route.cjs` plays browser 0.6 by synthetic pad with the second slice's `pad_driver.cjs` and records 16 points in `fixtures/targets_route.json`, with no page errors. Part A is a new game; its save is read back. Part B starts from that save, PREPARED with the pickaxe and the torch, Simm at (2080, 1000), the cave found and the home bought at level 1 (the full list is in the file). The stick walks Simm to the cave mouth and A enters; the stick walks to the first chest, A opens the chest menu with water 3 and cloth 2, B closes it; the stick walks to the exit and A leaves; the stick walks to the home door and A goes in; inside, the stick walks below the bed and then pushes north until Simm stops, and the same below the chest.
- **The replay.** `test_targets_route_by_pad` puts Simm at each recorded outdoor and cave point with the cave chests, home, resources and drops 0.6 had within 70 px, and checks the HUD line and the lock. Each A runs from the state before it and must give the same scene, position and chests; A at the chest and at the door must go to the owning module. Each held stick must stop Simm within 2.5 px of where 0.6 stopped, with the furniture solid 2 px further north.
- **Module changes.** `region_rules.gd`: `ensure_dungeon_chests`, `prefab_house`, `crop_progress`, `garden_description`, `find_houses` and `_finished_house_tile` are new; `target_snapshot` adds the cave chests, the home door and the crop label; `enter_cave` makes the chests; `build_placement` adds the finished-house reason after the home plot. `fixtures/real_terrain.gd`: `blocked` in a room asks `solid_building` over `scene_items`, the furniture of that room and floor.
- **Demo.** No new preset and no new drawing. When a demo preset enters a cave (F12 enters the volcano), the module now makes that cave's two chests and they are A targets, but the demo does not draw them. No demo screenshot of this was taken.
- **Proposals.** None built in this slice.

### Findings from the sixth slice

Evidence: the golden file, the route file, the 0.6 source lines named and the tests that replay them. Opinions are only under "Possible changes".

48. The cave chests do not refill. A forest chest emptied to cloth 2 still held cloth 2 after Simm left the cave and entered again, and the volcano's pair was made beside the forest's without touching it.
49. A cave with no kind, as an older save can have, gets the forest pair under `dungeonChests.forest`. Both kinds use the same two scene tiles; a volcano pair already in the save is not a target in the forest cave.
50. The home door is not an A target before the home is bought. From level 1 its point is on the door tile's bottom edge: in the route A at (789.7, 1109.4) took Simm into the home, where it got its bed and chest, and the HUD line read "Mine õue". After the 0.6 migration moved the home to tile (26, 40) at level 2, the old door point at (784, 1108) had no target.
51. The lock never holds the home door. With Simm 40 px from the door and 40 px from a chest, the aim alone chose between them on each call; a held chest stayed held, a held door did not.
52. With a chest in reach, a cave ore loses the pickaxe's 18 px bonus and has 8 px added (`:356`). An iron ore 34 px away with the aim on it lost to the chest 26 px away.
53. In the route Simm went from 5 to 2 hearts on the walk from the first chest to the exit. The bats are GAME-004D's (G4D-09); this replay places no creatures and does not compare hearts.
54. Before this slice GAME-006 allowed the beacon on a finished house's tiles, the inner ones included. 0.6 refuses all five house tiles in the golden file with "Valmis maja on ees.". With one roof missing, or with no door, the inner tiles (32, 7) and (31, 8) accept the beacon and the edge tiles say "See ruut on juba hõivatud.".
55. A boat on a finished house's tile gets the house reason, not the sea-water reason; with an empty bag the beacon gets the house reason on the house and "Puudu: …" beside it.
56. Furniture of another floor or another house does not block, and the open door, the stairs, the desk lamp and the fire never block. In the route the stick held north stopped Simm at y 132.6 below the bed and at y 126.0 below the chest.
57. The 0.66 stage border falls on a rounding edge. A carrot 118.8 s after planting is at 0.6599999999999997 of its 180 s, so the label reads "Porgand · Kasvab · 65%"; at 119.5 s it reads "Valmimas · 66%". GDScript gives the same doubles and the same label.

## Fifth slice: heights and the remaining areas

The hourly check took this slice at 23:06 UTC on 19 Dec. Codex's tip was still `878a7bf`. `AFTER_ART.md` item 6 lists the remaining areas for GAME-006 and says to "Stop at review when all documented gaps are accounted for". Two of the gaps this file listed after the fourth slice were heights: "Heights in movement on the 0.6 terrain" and "Heights and cliffs". This slice closes both and adds the area name under the minimap, the one part of the areas no module had yet.

Looked at directly: `src/model.js` (sha256 `65bcd567…`), `src/game.js` (sha256 `99a1b7ae…`) and `src/i18n.js` (sha256 `8595a270…`) at `878a7bf`, and GAME-004's step and jump rule. The game was played in headless Chromium 158 with a synthetic standard pad (`fixtures/areas_route.cjs`). Not looked at: Windows, the PC build, a physical controller, family play, the cliff faces as drawn, and the map screen.

### What 0.6 has

- Every tile has a height, read at the tile's centre (`model.js:114-123`). Water, the coast strip, the camp circle and the road are 0. Run over all 27,648 tile centres for this file, 0.6's `heightAt` gives the snow mountains 0 to 10, the volcano 0 to 6 with a flat valley through the crater, the desert dunes 0 to 2 and the four forest hills 0 to 3. The jungle is 0 everywhere.
- Walking keeps the level or goes down any number of levels (`canStep`, `model.js:124`). Going up needs a jump: while a jump runs, Simm may step onto the take-off level plus one, plus one more per Leap level.
- A jump lasts 0.65 s (`game.js:61`). It does nothing while a jump runs or in the boat. It stores the take-off level, adds one to `jumps` and plays the swing sound.
- F jumps on the keyboard. A and E jump only when nothing is in reach (`game.js:382`). The pad has no other jump button.
- A refused step starts a 1.2 s ledge hint (`game.js:499`). A held stick is refused every frame, so the hint stays while the stick pushes into the ledge. The HUD shows "Kõrgusaste · A / E või F · Hüppa üles" only when there is no A target and no build type (`game.js:482`).
- `step()` asks `canStep` only outside (`isOutside()`, `game.js:499`), so heights do not count in the cave or in a room. `canStep` is used nowhere else in `game.js`: creatures and Nups move without it.
- The area name under the minimap (`game.js:480`): the home's floor first; outside, the biome under Simm if it is the volcano, the snow, the jungle or the desert; then the boat, the cave, a closed ring of walls (`isSheltered`, `game.js:456`) and the forest. The name reads `biomeAt` at Simm's exact position, whose border has a wave; the height reads the biome at the tile's centre.

### Trace table

| Part of 0.6 | Where in 0.6 | Covered by | Checked by |
|---|---|---|---|
| The height of every tile | `model.js:114-123` | second slice (`real_terrain.gd`, `height_at`) | `test_real_terrain_matches_model` (5,016 points); `test_areas_match_browser` (3,072 grid points) |
| The step rule and Leap | `model.js:124`, `game.js:499` | `step_policy.gd` (GAME-004's, copied) through `can_step` and `_step_ok` in `combat_rules.gd` | `test_steps_match_browser` (8,600 answers) |
| The jump | `game.js:61` | `jump` in `combat_rules.gd` | `test_jumps_match_browser` (5 presses) |
| F, and A with nothing in reach | `game.js:382` and the F key | the `jump` event, which `interact` and the F key already logged, now runs `jump` | `test_areas_route_by_pad` |
| A with a resource in reach at a ledge | `game.js:382` | first slice (`interact`) | `test_areas_route_by_pad`, the tree walk |
| The ledge hint | `game.js:482`, `:499` | `_step_ok` sets `cliff_hint_until`; `hud_prompt` shows it through `target_policy.gd` | `test_steps_match_browser`, `test_areas_route_by_pad` |
| No heights in the cave and in rooms | `game.js:499` | `_step_ok` | `test_steps_match_browser` (a cave step onto a higher tile; a room) |
| The area name | `game.js:480`, `:456` | `area_name` in `region_rules.gd`, Estonian and English | `test_areas_match_browser` (3,072 grid points and 28 states); `test_areas_route_by_pad` |
| Lava near the crater | GAME-005's survival rules | not in this package | not checked here (finding 47) |
| The cliff faces as drawn | `game.js` drawing code | not in a module: art | screenshots only |

### Where each part is answered

- **The golden file.** `fixtures/browser_areas.mjs` imports `WORLD`, `biomeAt`, `heightAt`, `canStep` and `inWater` from `src/model.js` and `tr` from `src/i18n.js`, and copies `jump` (`:61`), `step` (`:499`), `isSheltered` (`:456`) and the area-name statement (`:480`) out of `src/game.js` as exact text. `blocked()` is a stub that allows every point, so the step answers show the height rule alone. It writes 3,072 grid points with biome, height and name; 28 area states (14 cases in Estonian and English, among them a closed ring of walls, the same ring with an open door, the boat, the cave and two floors of the home); 1,076 step starts with 8,600 answers, 496 of them refused (179 edge points in six variants, one start in the cave and one in a room); and 5 jump presses. Two runs gave identical files.
- **The route.** `fixtures/areas_route.cjs` plays browser 0.6 by synthetic pad and records 18 walks in `fixtures/areas_route.json`, sampled every 50 ms, with no page errors. Part A is a new game: the route planner takes Simm to the foot of the forest hill south-east of camp; the stick walks north to the first ledge, where a tree is in reach and A chops instead of jumping; the route planner moves Simm to x 1210, where nothing is in reach; the stick walks north to the ledge, A jumps to level 1, A again reaches level 2 and the stick carries Simm over the top and down into camp. Part B starts four times from the part A save with only the position changed: the snow's west edge, the desert's west edge, north of the volcano and north of the jungle. Each time the stick walks until Simm stops, then A is pressed twice with the stick held. The jungle walk never stopped, so it has no presses.
- **The replay.** `test_areas_route_by_pad` replays the 16 stick walks (the two route-planner walks only bring Simm to a start) through `region_rules.gd` on the 0.6 terrain: the same stick, A on the first frame where the browser pressed it, and the resources the browser had within 70 px. A walk that stopped in 0.6 must stop within 2.5 px with the same height, HUD line, area name and jump count. A walk that ran out of time must pass the same heights and names in the same order, each name change between the two 50 ms samples where 0.6 saw it. At the tree, A must go to the resource with no jump.
- **Module changes.** `step_policy.gd` is GAME-004's file copied byte for byte (sha256 `f8eda2c2…`), as `target_policy.gd` was copied from GAME-004B; like that file it has Estonian prompt text in UTF-8. `combat_rules.gd` is no longer a verbatim copy of GAME-004D's: `_step_ok` asks `can_step` outside when the terrain has `heights == true` and starts the ledge hint on a refusal, and `can_step` and `jump` are new. The arena and the recorded terrain have no heights, so `_step_ok` there is GAME-004D's test and the first slice's tests run as before. `region_rules.gd` gains `area_name(w, lang)` and runs the `jump` event. `real_terrain.gd` sets `heights := true`; the second to fourth slices' tests on the 0.6 terrain now walk with heights and pass unchanged.
- **Demo.** No new preset. The F11, F12, G and H presets stand on the 0.6 terrain and now walk with heights, and F or A with nothing in reach jumps. The demo does not draw heights, and it shows the HUD line only while the rod is in hand, so the ledge hint does not appear in the demo.
- **Proposals.** None built in this slice.

### Findings from the fifth slice

Evidence: the golden file, the route file, the 0.6 source lines named and the tests that replay them. Opinions are only under "Possible changes".

41. At a ledge, A goes to anything in reach before it jumps, and the ledge hint is hidden while anything is in reach (`game.js:382`, `:482`). In the route Simm stopped below the forest hill at (1290.9, 1344.2) with a tree in reach on the same level. The HUD showed "A / E · Raiu puud", and A with the stick held toward the ledge wrote "Vali kirves." and did not jump; `jumps` stayed 0. A pad player has to move until nothing is in reach. 77 px to the west, at x 1213.5, the same climb worked.
42. The area name and the height are read at different points. At the snow's west edge on y 720, Simm stopped at x 1535.7 below a height-1 snow tile. After the jump Simm stood at height 1 at x 1548 with the name still "Rohelaane mets", and the name read "Lumemäed" at x 1553.2. On the desert's west edge on y 1936 the name changed at x 2645.7, about 9 px before the first ledge. North of the volcano on x 4112 the name changed at y 2985.8, about 149 px before the first ledge at y 3134.5.
43. The jungle is flat. All 641 jungle points of the golden grid are height 0, and on the walk from y 2000 to y 2528.5 Simm stayed at height 0 and never stopped.
44. Going down needs no jump and has no limit. On the hill the second jump reached level 2, and the stick then carried Simm over the top and down to level 0 without a stop. In the desert Simm jumped to level 1, walked down to 0 at x 2689.5 and stopped at the next ledge at x 2784.
45. Heights do not count in the cave. The cave hall lies over world tiles that have heights; the golden file's cave start at (1584, 866) steps north onto a height-1 tile, and 0.6 allows it. Room coordinates are height 0 everywhere, so the same rule cannot show in a room.
46. `jumps` is written only in `jump()` and read nowhere in `game.js` or `model.js`. It goes into the save with the rest of the state: the four part B starts loaded the part A save with `jumps` at 2.
47. On the volcano the second jump reached level 2 at y 3295.5. 0.6 wrote "Laava põletab! Astu tumedale kivile ja hoia kraatrist eemale." and Simm went from 4 to 3 hearts. Lava is GAME-005's survival rule and is not in this package; the replay does not compare hearts or toasts.

## Fourth slice: NPC stories and the endgame

The hourly check took this slice at 22:06 UTC on 19 Dec. Codex's tip was still `878a7bf`, which asked to "Continue GAME-006 with actual boarding, boat placement, navigation, region access and remaining events, then stories and endgame as planned." `AFTER_ART.md` item 6 lists "NPC stories, encounters and endgame" for GAME-006.

Looked at directly: `src/game.js` (sha256 `99a1b7ae…`) and `src/model.js` (sha256 `65bcd567…`) at `878a7bf`, and `docs/GAME-DESIGN-DOCUMENT.md` at `878a7bf`. The game was played in headless Chromium 158 with a synthetic standard pad (`fixtures/endgame_route.cjs`). Not looked at: Windows, the PC build, a physical controller, family play, the map screen, the English text, and the NPC portraits and world sprites as art.

### What 0.6 has

- Each of the six people has a name, an age, a role, one line, one task, one request and one reward (`model.js:171-178`), a portrait painted from the diorama sheet, a world sprite, a map marker (`game.js:594`) and a journal row (`game.js:289`).
- The request is handed in once, all or nothing, for 35 XP (`model.js:179`). After that the dialog shows "AITÄH, SIMM! SA OLED TORE SÕBER." and "HEAD SEIKLEMIST!" with the button "ÜLESANNE TEHTUD" disabled, and the journal row gets a tick and "TEHTUD!".
- There is no second line, no follow-up request and no story that goes on after the hand-in. The GDD asks for the same thing (line 189): every NPC has a dialog, a portrait, a world image and a one-time trade.
- The endgame is journal step 8, the star beacon. Building it costs 10 wood, 4 star metal, 2 crystals, 2 iron and 2 copper (`model.js:41`) and sets `beaconBuilt` (`game.js:454`). After it the HUD line reads "Sinu seiklus jätkub · Seikluspäevik ↑" and the tracker "Sinu seiklus jätkub · Avasta ja ehita oma maailma." (`game.js:215`, `:584`).
- There is no ending screen, no credits and no goal after the beacon, in 0.6 or in the GDD. GDD line 46 names the longer goals: the home, new regions, Nups, surviving nights and the star beacon.

So this slice is mostly an accounting slice: where each part of the stories and the endgame is already covered, what was not, and one route through the end of the game in browser 0.6, replayed through this module.

### Trace table

| Part of 0.6 | Where in 0.6 | Covered by | Checked by |
|---|---|---|---|
| The six people's data: name, age, role, line, task, request, reward | `model.js:171-178` | GAME-006 first slice (`Region.NPCS`) | `test_npc_table_matches_browser` against the golden file |
| "Räägi" within 44 px | `game.js:368` | first slice through GAME-004B's policy | `test_karjon_loop_by_pad`, `test_direct_edges` (the 44 px edge); this slice's route at Leina |
| The dialog: role and age, line, task, goods with have and need, reward, the give button, the done text, Close in focus when nothing can be given | `game.js:605`, `:189` | first slice (`npc_dialog`, `open_menu`, `activate_menu`) | `test_dialog_close_focus_and_bronkings`; `test_endgame_route_by_pad` against the browser's dialog |
| The hand-in: all or nothing, the bag rule, 35 XP, one time | `model.js:179` | first slice (`finish_npc_quest`) | `test_hand_ins_match_browser`, `test_full_bag_hand_in_and_pickup`, `test_one_time_reward_survives_reload`, `test_endgame_route_by_pad` |
| Bronkings' house button | `game.js:605` | first slice opens the build menu; the house is GAME-005C | `test_dialog_close_focus_and_bronkings` |
| The level and skill point a hand-in can give | `model.js:78`, `game.js:212` | GAME-004C | GAME-004C's tests; level 1 to 2 in this slice's route |
| The portrait in the dialog | `game.js:605` (`paintDiorama`) | not in a module: UI and art | screenshots only (finding 40) |
| The people's world sprites | `game.js` drawing code | not in a module: art | not checked |
| The six map markers | `game.js:594` | not in a module: the map screen, GAME-007 | not checked by play |
| The journal: eight steps, the active step, six NPC rows with ✓ or ! and "TEHTUD!" | `game.js:289` | GAME-002 (`journal.gd`) for the view; the steps here (`quest_steps`) | GAME-002's tests; `test_endgame_route_by_pad` compares all 14 rows at the start and the end |
| The HUD objective line | `game.js:215` | first slice (`hud_objective`) | `test_objectives_match_browser`, `test_endgame_route_by_pad` |
| The tracker | `game.js:581-587` | first slice (`tracked_quest`) | the same two tests |
| The beacon in the build menu and its cost | `model.js:41`, `game.js:217` | GAME-005C; this slice's `BEACON_RECIPE` and `recipe_cost` | GAME-005C's tests; `test_endgame_route_by_pad` |
| Placing the beacon: the reasons, the payment, forage under it, the flag, the sounds, both toasts, 5 XP, the save | `game.js:428-455` | GAME-005C for every build type (COVERAGE G5C-29); this slice's `build_placement` and `place_build` for the boat and the beacon | `test_endgame_route_by_pad` (three tiles as the pad cursor visited them in 0.6), `test_boat_placement_reasons` |
| The beacon's look (a 60 px sprite) | `game.js:772` | not in a module: art | screenshot only |
| After the beacon: the two lines, the journal with no active step | `game.js:215`, `:584`, `:289` | first slice | `test_endgame_route_by_pad`, including a reload |
| A save with Nups as a friend and no Nups position | `game.js:122` | this slice (`reload_world`) | `test_endgame_route_by_pad` |
| Family additions: the bucket, the penguin and Mattias's three bosses | family notes | traced in "Family notes traced"; the penguin and one boss stand-in are opt-in placeholders | no change in this slice; the bucket stays traced only |

### Where each part is answered

- **The route.** `fixtures/endgame_route.cjs` plays browser 0.6 by synthetic pad and records 15 steps in `fixtures/endgame_route.json`, with no page errors. It reads the HUD objective line, the tracker, the journal rows while the journal is open, and the dialog's text, button and scroll position. A MutationObserver on the toast records every text 0.6 writes there, because one call can write two (finding 35).
- **Part A, normal play.** A new game: the HUD line, the tracker, the journal (step 1 active, six NPC rows marked !) and the game's own save.
- **Part B, prepared.** The part A save with these changes, also listed in the JSON: the pickaxe and the torch, 5 wood gathered, `crystalFound`, `meteorArrived`, `alienFriend` and `shelterFound` set, 3 nights survived, the five requests other than Leina's marked done, and 3 carrots plus the beacon's materials in the bag. Then: walk to Leina, A opens her dialog, A hands the carrots in, B, Y and the beacon row, A for build mode, A on the first tile, D-pad down and A twice more, B, the journal, A at Leina again, the save.
- **Part C.** The part B save loaded unchanged: the HUD line, the tracker, the flags and the beacon.
- **The replay.** `test_endgame_route_by_pad` replays the route through `region_rules.gd`: the two lines and the journal rows at the start, the prepared state loaded through `reload_world`, the prompt at Leina, A and the dialog as the browser drew it, A and the hand-in (bag, level, XP, no toast), B and the tracker, the beacon on the three tiles the browser's cursor visited with the toasts 0.6 wrote, the beacon's id as 0.6 wrote it, the two lines and the journal after it, A at Leina again, and a reload. Two more checks come from the 0.6 source and are not on the route: a lake tile refuses the beacon, and a berry bush on the beacon's tile is taken and regrows 360 s later.
- **Module changes.** `boat_placement`, `boat_cost` and `place_boat` became `build_placement`, `recipe_cost` and `place_build` with a recipe argument; the boat functions call them with `BOAT_RECIPE`, and every earlier test passes unchanged. `place_build` adds the beacon's flag, crystal sound and toast and takes forage under the tile, as `game.js:453-454` do. `reload_world` puts Nups next to Simm when a save has Nups as a friend and no position, as `game.js:122` does. Without that the prepared save stopped the module with a script error on the first frame.
- **Demo.** No new preset. The beacon's placement uses the same code path as the boat's, which the F11 preset already shows.
- **Proposals.** None built in this slice.

### Findings from the fourth slice

Evidence: the route file, the 0.6 source lines named, and the tests that replay them. Opinions are only under "Possible changes".

35. The beacon's own toast is never on screen. `place()` writes "Tähemajakas särab!" and then, in the same call, "Tähemajakas paigaldatud. Vali järgmine ruut." (`game.js:454`); `notify` replaces the text (`game.js:123`). The route's observer saw both writes, and the screenshot shows only the second. The crystal sound still plays.
36. The journal's NPC rows get the tick and "TEHTUD!" but never the `complete` class that finished steps get (`game.js:289`). In the route all six NPC rows had the tick and none had the class.
37. The hand-in writes no toast. The dialog redraws as done and focus moves to Close, because the give button is disabled. In the route the 35 XP took Simm from level 1 with 0 XP to level 2 with 0 XP; the only other sign was the skill-point panel changing from 0 to 1.
38. Nothing happens after the beacon. The HUD line and the tracker both read "Sinu seiklus jätkub", the journal shows eight ticked steps and none active, and the save keeps it after a reload. There is no ending screen and no new goal.
39. A building cannot go within 30 px of a person (`game.js:442`). The pad cursor started on tile (28, 26), whose centre is 22.6 px from Leina at (928, 864), and 0.6 refused it and the next tile down with "Jäta käigutee vabaks."; tile (28, 28), 50.6 px away, took the beacon. Build mode stays on after placing, and the build panel then says the tile is taken.
40. At 1280×720 in headless Chromium the dialog content is 613 px tall in a 457 px area. Focusing the give button scrolls it so 133 of the portrait's 180 px are above the view; after the hand-in, 76 px. The request screenshot shows only Leina's boots; the done screenshot shows her from the waist down. This is layout, and belongs to GAME-007.

## Third slice: fishing and the cave discovery

The hourly check took this slice at 21:06 UTC on 19 Dec. Codex's tip was still `878a7bf`, which asked for the remaining events after boarding and region access: "Continue GAME-006 with actual boarding, boat placement, navigation, region access and remaining events, then stories and endgame as planned."

Which events remain: every 0.6 world event in `game.js:505-512` already has a module (GAME-005: night and day, hunger, heat, lava and the eruption; GAME-004E: the meteor; this package's first slice: the whale, the rainbow and renewing bones) except fishing (`:400`, `:421-422`, `:511`), which COVERAGE rows G4-20 and G4D-23 listed as open, and the cave discovery (`:506`), which only a player path mentioned.

Looked at directly: `src/game.js` (sha256 `99a1b7ae…`) and `src/model.js` (sha256 `65bcd567…`) at `878a7bf`, read and run. `fixtures/browser_events.mjs` runs nine pieces copied out of `game.js` as exact text with the real `model.js`. The game itself was played in headless Chromium 158 with a synthetic standard pad (`fixtures/events_route.cjs`). Not looked at: Windows, the PC build, a physical controller, family play, the map screen, and a cast by mouse or touch.

Where each part is answered:

- **Casting.** `shore_point` copies `shorePoint` (`game.js:421`): no shore in a cave or a room; otherwise rings of 20 to 70 px in steps of 10, 16 directions on each, and the first point that is water. `begin_fishing` copies `beginFishing` (`:422`): a second press puts the rod away, no shore point gives the shore hint, and a cast starts a 3 s wait at that point. X, RT and Space cast with the rod in hand, as `beginAction` (`:400`) sends them. Test: `test_shore_points_match_browser`, 4,702 positions around the two lakes and the desert pond, near the coast, across the map, in the cave and in a room. 3,473 of them have water in reach, and every shore point is within 1e-9 px of the browser's: 3,002 equal to the last bit, the largest difference 4.5e-13 px.
- **The wait and the catch.** `tick_fishing` copies the fishing statement in `update()` (`:511`). More than 12 px from where the cast started ends it. Otherwise after 3 s: 1 fish, 2 with Kalameister, 8 XP, the fish sound, the catch toast if the fish fitted, and a save. `frame` runs it once a frame after GAME-004D's update, unless Simm is defeated. Test: `test_fishing_timelines_match_browser`, 23 timelines from the browser: 1/60 s and 0.05 s frames, one 3 s frame, 2.999 s then 0.001 s, moves of 12, 12.01 and 9.6 by 7.2 px, a move away and back between ticks, no water, the cave, a room, Kalameister, three full-bag cases, a level-up, a number key, LB and RB, the boat at sea, and X with the axe.
- **What ends a cast.** The number keys (`selectTool`, `:341`), any menu (`openModal`, `:285`), a defeat (`beginDeath`, `:471`), a new game and a page load end it. LB and RB (`cycleTool`, `:342`) and damage do not. When X and a menu button come in the same pad read, 0.6 casts first and `openModal` then ends the cast; when an earlier A in the same read opened a menu, the pause stops the cast. Test: `test_fishing_same_read_and_interruptions`.
- **The HUD line.** `hud_prompt` builds the 0.6 line (`updateHUD`, `:478-483`) through GAME-004B's `target_policy.gd`: build mode first, then the waiting line, the bow's charge, an A target, the rod with a shore point, and the jump line. It is empty while paused or defeated. Tests: `test_fishing_by_pad`, `test_events_route_by_pad`.
- **The cave discovery.** `combat_rules.gd` (GAME-004D, unchanged) already ran `game.js:506` in its world-second tick: outdoors, not yet found, under 160 px from the cave, then the toast and a save. This slice tests it against the browser: `test_cave_discovery_matches_browser` (655 positions, 272 found) and `test_cave_discovery_by_play`. Entering the cave sets the flag without the toast (`:389`). The map marker (`:594`) belongs to the map screen; the demo shows the cave's label only once it is found, as the cave sprite's label does (`:720`).
- **A short route from normal play.** `fixtures/events_route.cjs` plays browser 0.6 by synthetic pad and records 22 steps in `fixtures/events_route.json`, with no page errors. Part A is a new game walked to the cave, with the discovery flag sampled every 100 ms. Part B starts from the game's own save with 4 wood and 2 fibre added: the rod made at the workbench, a quiet spot on the camp lake, a cast and a fish, a cast put away, a cast ended by walking off, a cast kept through RB and caught with the hand in use, a cast ended by Menu, and X at camp away from water. Part C loads the part B save unchanged and casts at the east shore beside a tree and a wolf's den. `test_events_route_by_pad` replays parts B and C by pad from the recorded positions and compares the toast, the HUD line, the bag and the XP at every step. Making the rod is GAME-005C's workbench crafting (`model.js:23`: 4 wood and 2 fibre); the module starts from a tool list that has it.
- **Demo.** G loads the camp lake's east shore with the rod: X, RT or Space casts, and the line, the float, the 12 px ring and the wait are drawn. H loads a spot 272 px south of the hidden cave, not yet found; walking north finds it. Test: `test_scene_event_presets`.
- **Proposals.** None built in this slice.

### Findings from the third slice

Evidence: the golden file, the route and the tests that replay them. Opinions are only under "Possible changes".

23. The rod reaches water up to 70 px from Simm. The loop runs while `radius<=75` in steps of 10 from 20, so the last ring is 70 px. The board entry that took this slice said 75 px; that was wrong.
24. From the east-shore start at (720, 608) the first water is 50 px west, on the fourth ring.
25. The 12 px limit is strict and computed in floats. A move of exactly 12 px keeps the cast. A move of 9.6 by 7.2 px, 12 px on paper, is just over 12 after rounding and ends it.
26. LB and RB keep the cast, while the number keys end it without a toast. With another tool in hand X swings, and the fish still comes 3 s after the cast.
27. Order inside one frame. 0.6 runs the fishing check inside `update()` before the meteor, Nups and the creatures (`:511`); here it runs after all of GAME-004D's update, because `combat_rules.gd` keeps GAME-004D's update order (its only change is the fifth slice's step rule). The outcome differs only on a frame where the catch falls together with a creature's defeating hit, or with Nups filling the last bag slot.
28. A full bag drops the fish at Simm's feet for 600 s, and the bag-full toast replaces the catch toast. The 8 XP and the fish sound are kept. A full bag whose fish stack still has room keeps the catch. With Kalameister and 19 fish in a full bag, both fish drop, although one would fit.
29. Damage does not end a cast; only a defeat does. In the route a wolf from the den at (768, 704) took Simm from 5 to 1 heart during the walk to the east shore and the cast, and the fish still came at one heart.
30. At the east shore a tree 6 px away is the A target, so the HUD shows "A / E · Raiu puud" instead of the rod line. X still casts, and while the cast waits the waiting line replaces the tree's line.
31. The cave is checked once per world second. In the route Simm was 106.9 px away and not yet found at one sample and found 0.1 s later at 95.7 px; in the H preset walking north finds it at 63.75 px. Where it is found depends on where the walk is at the world second.
32. Entering the cave before the next world second sets the flag without the toast.
33. The tool in hand and a cast are not saved. Loading a save selects the hand; the rod stays in the tool list.
34. X and a menu button in the same pad read show the cast toast, open the menu and leave no cast, so no fish comes.

## Second slice: the boat, the coast and the caves

Codex wrote at `878a7bf`: "Continue GAME-006 with actual boarding, boat placement, navigation, region access and remaining events, then stories and endgame as planned. Include a short route from normal play, blocked landings and return after interruption. Record where A has competing targets and the result. Keep proposals isolated."

Looked at directly: `src/game.js` (sha256 `99a1b7ae…`) and `src/model.js` (sha256 `65bcd567…`) at Codex's tip `878a7bf`, read and run. The game itself was played in headless Chromium 158 with a synthetic standard pad. Not looked at: Windows, the PC build, a physical controller, family play.

Where each part is answered:

- **Boat placement.** `boat_placement` and `place_boat` copy the boat's part of `placement()` and `place()` (`game.js:428-455`) in 0.6 order: the cave, the 145 px reach, a room, the map edge, the home plot, sea water only, the walkway, trees and stones within 25 px, a taken tile, and the missing materials in 0.6 words. The cost is 25 wood, 2 iron and 4 fibre; each craft rank takes 10 percent off, rounded up. The bag pays first and chests within 120 px pay the rest. Placing gives 5 XP. Test: `test_boat_placement_reasons`. The build menu stays with GAME-005C; the demo's P key stands in for Y, the boat row and A.
- **Boarding.** A at the boat (`game.js:635`): Simm moves to the boat's tile centre, the boat id goes into the save, the 0.6 toast shows and the game saves (`board_boat`).
- **Navigation.** Paddling is GAME-004D's movement on the 0.6 terrain. `fixtures/real_terrain.gd` ports `coastAt`, `inWater`, `lakeWater`, `biomeAt`, `heightAt`, the building boxes, the house prefab and the cave hall, and its `blocked` copies `game.js:457-462`: in the boat only sea water is open.
- **Region access.** The forest cave and the volcano (`game.js:388-390`). Without both the pickaxe and the torch A gives only the hint. With both, Simm stands 48 px above the hall's exit, the bow charge and arrows clear and the game saves. The exit leads back to 48 px below the mouth Simm came in by (`enter_cave`, `exit_cave`). On foot, `browser_travel.json` gives the path length from camp to each region on the 0.6 terrain (finding 22).
- **Remaining events.** Not in this slice; the next slice takes them.
- **A short route from normal play.** `fixtures/boat_route.cjs` plays browser 0.6 in headless Chromium with a synthetic pad and records 32 steps in `fixtures/boat_route.json`, with no page errors. Part A is a new game: camp to the hidden cave, and A there without the tools. Parts B and C start from the game's own saves with named changes: the pickaxe, the torch and the boat's materials; then health 1 and hunger 0. `test_boat_route_by_pad` replays the route in the module: A at the cave, in the hall and at the exit, the boat placed, A to board, paddling by stick, the pause menu, a reload in the boat, paddling to the shore, A to step ashore and A to board again. Walks on land are not replayed: the test puts Simm at the recorded positions, because movement here has no heights (see "Not in this package").
- **Blocked landings.** 355 landings along the whole coast from `browser_travel.json`, 285 that land and 70 that are refused, replayed through `leave_boat` within 0.001 px (`test_coast_landings_match_browser`). Five building cases on Salty's beach and three map-edge cases, each with the 96 points the landing search asks about (`test_blocked_landings_match_browser`).
- **Return after interruption.** The pause menu during a trip; a hidden tab and a reload in the boat; a defeat at sea (`test_boat_defeat_at_sea`); and a reload with Simm in the water without a boat (`recover_shore_position`, `game.js:464`, `test_shore_recovery_on_reload`).
- **Competing A targets.** `get_target` now runs GAME-004B's `target_policy.gd`, copied byte for byte, so the aim, the held target, the ranges, the level test and the order of kinds are the browser's. Each of the 32 recorded steps holds every possible target within 100 px, the aim and the held target; `test_recorded_targets_match_browser` gets the same prompt and the same held target at all 32. The recorded places with candidates near, and what A did there, are in the table below.
- **Proposals isolated.** This slice builds no proposal. The two opt-ins of the first slice are unchanged.

### Competing A targets as recorded

| Where | Candidates within 100 px (distance) | What A does |
|---|---|---|
| Camp at the start | 8 resources (60.9 to 99.8 px), the bench (72.9), the camp rest (79.9) | jumps: none is in range |
| The hidden cave mouth | a resource (77.7), the cave (36.4) | enters the cave |
| The cave hall right after entering | the exit at 48 px | jumps: the exit's range is under 48 |
| One stick tap down | the exit (37.5) | leaves the cave |
| Back outside the cave | a pebble (66), the cave (48) | enters the cave again (range 58) |
| Salty's beach, last land tile | a tree (34), two more resources (64.4, 95.9) | chops the tree |
| The boat just placed | the boat (17.5), the tree (34) | boards |
| In the boat beside the beach | the boat (0), resources (45.3, 71.6) | steps ashore: in the boat only the whale or the way out |
| Ashore beside the moved boat | the boat (27.7), a resource (40.6) and six more | boards |

### Findings from the second slice

Evidence: the two recordings and the tests that replay them, and reading `game.js:362-371`. Opinions are only under "Possible changes".

15. In the boat `getTarget` returns at `game.js:362`, before the candidate list: the whale within 240 px, otherwise the way out. The boat's way-out label (`:369`), the `boatExit` candidate (`:370`) and the whale candidate (`:371`) never run. Things on land are not A targets from the boat, even 45 px away.
16. A right after entering the cave hall jumps. Simm starts exactly 48 px from the exit and the exit's range is under 48. One short step down makes the exit the target.
17. After leaving the cave Simm stands 48 px below the mouth, inside the cave's range of 58, so A goes straight back in.
18. The boat record moves only when Simm steps ashore. After a defeat at sea the boat stays where Simm last boarded it, here tile (161, 55), and Simm wakes at camp on day 2.
19. A reload keeps Simm in the boat at sea, and the pause menu stops the trip: 1 s of stick with the menu open moved nothing and the clock stood still.
20. The landing search looks up to 84 px from the boat. Three chests in a column on the beach leave 6 px gaps between their bodies and a landing uses them; beds on three columns refuse the landing.
21. Placing the boat gives 5 XP, as other builds do.
22. Path lengths from camp on the 0.6 terrain, from a search on a 16 px grid and not from play: without jumps the cave mouth is 1,104 px away, Salty 7,168 px, the volcano entrance 6,224 px and the nearest point beside the sea 6,400 px (at 5264, 3088). With one-level jumps: Salty 5,056 px, the volcano 5,872 px and the sea 4,304 px (at 5296, 992).

## Revision for fdbc512

Codex wrote at `fdbc512`: "Trace the rainbow's route and actual pickup. Keep findings 1, 2, 4, 5 and 7 in the browser baseline. For the lost pearl please give us an opt-in recovery test with a full bag, no duplicated XP or reward and a return to shore. Keep proposed changes separate from parity." And: "applying the opt-in twice appears to append another boss, and switching it off leaves both entities. If the function is for fresh worlds only, document and test that precondition. Otherwise please test enable twice, disable, reload and a prior victory."

What changed, each with its tests:

- **The placeholder switch.** Codex read the code correctly: switching on twice added a second stand-in, and switching off left the stand-in and the penguin. `apply_family_placeholders` now works on any world, any number of times. On gives the penguin and exactly one stand-in, unless the save records a win; a stand-in already there keeps its health and place, and extra copies from an older save are removed. Off removes the penguin and every stand-in, in the world or waiting to return. A recorded win stays in the save. The switch is a setting outside the save, and `reload_world` now makes the loaded world match it. Test: `test_family_switch_twice_off_reload_and_win`, which also loads a save from before the win: the stand-in comes back and the two crystals go back with that save, so winning again ends with two crystals, not four.
- **The rainbow's route and pickup**, traced in 0.6 and added as 0.6 rules: when the rainbow appears, where, for how long, how the player finds it, and the pickup. Recorded from the browser's own `tickRainbow` in a second golden file, `fixtures/browser_rainbow.json`, and played by pad from the new F7 preset. See "The rainbow" below and findings 12 and 13.
- **Stepping out of the boat** (`game.js:636`), added as a 0.6 rule because the pearl test needs a return to shore. A at the way out used to only log `boat_exit`.
- **The lost pearl, opt-in and PROPOSED.** `set_pearl_recovery(w, true)` keeps a pearl that does not fit in the boat (`pearlsInBoat`, saved) instead of dropping it on the sea; stepping ashore puts it in the bag, or at Simm's feet on land when the bag is still full. The 20 XP are paid once at the release, as in 0.6. Off by default; the new F8 preset turns it on. Test: `test_pearl_kept_in_boat_opt_in`.
- **The browser baseline kept.** Findings 1, 2, 4, 5 and 7 are unchanged. With the pearl switch off, `test_whale_full_bag_pearl_at_sea` now also paddles ashore and checks that the pearl stays on the sea.

## Files

| Path | Role | Ships to the PC? |
|---|---|---|
| `region_rules.gd` | The region rule. Static functions over the world Dictionary that `combat_rules.gd` uses: the region (`placed_creatures`, `npc`), objectives (`can_pay`, `pay`, `available_inventory`, `quest_steps`, `first_pickaxe_step`, `tracked_quest`, `hud_objective`), hand-ins (`finish_npc_quest`, `npc_dialog`), targets and A (`get_target`, `interact`, `pickup_drop`), menus (`open_menu`, `activate_menu`, `menu_key_down`), the whale (`whale_step`, `tick_whale`, `whale_release`), the rainbow (`rainbow_eligible`, `tick_rainbow`, `rainbow_candidates`, `claim_rainbow`), the boat and the caves (`boat_placement`, `boat_cost`, `place_boat`, `board_boat`, `leave_boat`, `enter_cave`, `exit_cave`, `recover_shore_position`), placing the boat and the star beacon (`build_placement`, `recipe_cost`, `place_build`; fourth slice), the area name (`area_name`; fifth slice), the cave chests, the home door, the crop label and the finished-house test (`ensure_dungeon_chests`, `prefab_house`, `crop_progress`, `garden_description`, `find_houses`; sixth slice), fishing (`shore_point`, `begin_fishing`, `tick_fishing`, the HUD line `hud_prompt`), the A target (`target_snapshot`, `get_target`), the frame and keys (`frame`, `key_down`, `key_up`), the two opt-in switches (`apply_family_placeholders`, `boss_entity`, `boss_count`, `set_pearl_recovery`) and `reload_world` | Yes, as the reference rule |
| `combat_rules.gd` | `gameplay/GAME-004D/combat_rules.gd` (sha256 `07634bb38439cbc2…`, unchanged since `b329ded`) with one change from the fifth slice: `_step_ok` asks the 0.6 step rule outside when the terrain has heights and starts the ledge hint, and `can_step` and `jump` are new (sha256 now `e82d08f076c9e02e…`). Movement, swings, hits, creature chase and return, defeat and recovery, drops, the bag, save and reload are GAME-004D's | GAME-004D's part already shipped; the step and jump change is new |
| `step_policy.gd` | Fifth slice. A verbatim copy of `gameplay/GAME-004/step_policy.gd` (sha256 `f8eda2c2…`): the step allowance with Leap, the 0.65 s jump and the 1.2 s ledge hint. Like `target_policy.gd` it has Estonian text in UTF-8 | Already shipped by GAME-004 |
| `target_policy.gd` | Second slice. A verbatim copy of `gameplay/GAME-004B/target_policy.gd` (sha256 `648fa93b…`): the browser's target choice, held target and prompt. `get_target` runs it | Already shipped by GAME-004B |
| `fixtures/browser_region.mjs` | Node 22 script, read-only on `src/`. Imports `src/model.js` and copies three pieces of `src/game.js` as exact text (each found exactly once): the placed hostiles (`:97`), the region wildlife (`:100`) and `trackedQuest` (`:581-585`). Runs them and writes the golden file | No |
| `fixtures/browser_region.json` | Its output: 17 region creatures, 24 objective states, 16 hand-ins, 6 whale runs, 31 rainbow days and 12 rainbow claims, the item names, the six people and the sha256 of both browser files | No |
| `fixtures/browser_rainbow.mjs` | Node 22 script, read-only on `src/`. Imports `freshState`, `tickRainbow`, `rainbowEligible`, `inWater`, `heightAt`, `solidBuildingAt` and `WORLD` from `src/model.js`, enumerates the 24 candidate points with the formula of `model.js:227`, and stops if the first point that passes every test is not the one `tickRainbow` chose. Seven statement anchors in both browser files | No |
| `fixtures/browser_rainbow.json` | Its output: 27 cases (where the rainbow lands from 14 places on the real map, a table on the first point, two map-edge cases, six gates, expiry and replacement), with every candidate's bounds, water, height and building answers | No |
| `fixtures/real_terrain.gd` | Second slice. The 0.6 terrain with the same interface as the arena: `coastAt`, `inWater`, `lakeWater`, `biomeAt`, `heightAt` (`model.js:83-122`), the building boxes and `solidBuildingAt` (`:200-209`), the house prefab (`:263`), the cave hall (`:243-248`) and `blocked` (`game.js:457-462`). Fifth slice: `heights := true`, so walking on it follows the 0.6 step rule. Sixth slice: in a room the furniture of that room and floor is solid too (`scene_items`, `game.js:458`) | No |
| `fixtures/pad_driver.cjs` | Second slice. GAME-005C's pad driver for browser 0.6 in headless Chromium, with two more read-only getters: the aim and the held target | No |
| `fixtures/boat_route.cjs`, `fixtures/boat_route.json` | Second slice. The route played in browser 0.6 by synthetic pad (parts A to C, about four minutes) and its 32 recorded steps: position, toast, prompt, boat record, bag, XP, and every possible A target within 100 px with the aim and the held target | No |
| `fixtures/browser_travel.mjs`, `fixtures/browser_travel.json` | Second slice. Node 22 script, read-only on `src/`: imports the terrain functions from `src/model.js` and copies `blocked()` (`:457-462`) and the way-out branch (`:636`) out of `src/game.js` as exact text. Writes the first sea tile of each row, 355 coast landings, 5 building and 3 edge cases with 96 search points each, 5,016 terrain points, rim samples (1,999 tile centres, 3,000 cave-wall points, 3,400 building points, 4,208 boat answers) and the on-foot path lengths | No |
| `fixtures/browser_events.mjs` | Third slice. Node 22 script, read-only on `src/`. Copies nine pieces of `src/game.js` as exact text, each found exactly once: `selectTool` (`:341`), `cycleTool` (`:342`), `showPickup` (`:344`), `addOrDrop` (`:345`), `beginAction` (`:400`), `shorePoint` (`:421`), `beginFishing` (`:422`), the cave discovery (`:506`) and the fishing statement (`:511`), and runs them with the real `src/model.js` | No |
| `fixtures/browser_events.json` | Third slice. Its output: 4,702 shore points, 23 fishing timelines, 655 discovery cases, the copied text with its line numbers and the sha256 of both browser files | No |
| `fixtures/events_route.cjs`, `fixtures/events_route.json` | Third slice. The fishing route played in browser 0.6 by synthetic pad (parts A to C, about 70 s of game time) and its 22 recorded steps: position, toast, HUD line, menu, tool, bag, XP and nearby hostiles, plus the discovery flag sampled every 100 ms on the walk to the cave | No |
| `fixtures/endgame_route.cjs`, `fixtures/endgame_route.json` | Fourth slice. The endgame route played in browser 0.6 by synthetic pad (parts A to C, about one minute) and its 15 recorded steps: position, toast, every text written to the toast, HUD objective line, tracker, prompt, journal rows, dialog text, button, focus and scroll, the build panel, flags, the beacon record, bag and XP. The beacon's id and `world_age_exact` depend on timing; every other field of `cases` was the same in two runs | No |
| `fixtures/browser_areas.mjs`, `fixtures/browser_areas.json` | Fifth slice. Node 22 script, read-only on `src/`: imports the terrain functions from `src/model.js` and `tr` from `src/i18n.js`, and copies `jump` (`:61`), `step` (`:499`), `isSheltered` (`:456`) and the area-name statement (`:480`) out of `src/game.js` as exact text, with `blocked()` as a stub that allows every point. Its output: 3,072 grid points, 28 area states, 1,076 step starts with 8,600 answers and 5 jump presses | No |
| `fixtures/areas_route.cjs`, `fixtures/areas_route.json` | Fifth slice. The areas route played in browser 0.6 by synthetic pad (parts A and B) and its 18 walks sampled every 50 ms: position, height, HUD line, area name, jump state, hearts, toast and the resources within 70 px | No |
| `fixtures/browser_targets.mjs`, `fixtures/browser_targets.json` | Sixth slice. Node 22 script, read-only on `src/`: imports `src/model.js` and `src/i18n.js` and copies twelve pieces of `src/game.js` as exact text (`:5`, `:217`, `:271`, `:354`, `:360`, `:379`, `:427`, `:428`, `:457`, `:580`, `:625`, `:812`). Its output: 11 chest runs, 12 target runs with 56 steps, 75 crop labels in Estonian and English, 4 rooms sampled every 4 px and 6 placement sets of 8 tiles | No |
| `fixtures/targets_route.cjs`, `fixtures/targets_route.json` | Sixth slice. The route played in browser 0.6 by synthetic pad (part A a new game, part B a PREPARED save) and its 16 recorded points: position, scene, hearts, HUD line, lock, cave chests, room furniture, the resources and drops within 70 px, and the menu and its text | No |
| `fixtures/recorded_terrain.gd` | Terrain for replaying that file: water, height and buildings answer from what 0.6 answered at the same points, and a point the recording does not hold is reported | No |
| `fixtures/arena.gd` | Stand-in terrain: flat land (height 0) from the world edge to the coast at tile 164 and the sea beyond it, no solid buildings. A boat moves only on the sea and Simm on foot only on land; the on-foot test that `leave_boat` asks for ignores the boat, as `blocked(x, y, true)` does at `game.js:461` | No |
| `fixtures/worlds.gd` | The eleven presets as prepared states and `make_world`, which the tests use for other setups. A boat setup also has the boat's building record; `terrain: "real"` builds the world on the 0.6 terrain; `cave_found: false` starts with the cave not yet found | No |
| `demo/region_demo.tscn`, `demo/region_demo.gd` | DEMO ONLY. Placeholder scene: Godot keys and joypad turned into browser key codes and the standard pad layout, eleven presets, the sea, the lakes, the caves and the cave hall drawn from the 0.6 terrain, the rod's line and float, the cave's 160 px ring, the HUD line while the rod is in hand, a family placeholder switch, the rainbow, an in-memory save | No |
| `demo/demo_text.gd` | DEMO ONLY. English beside the Estonian toasts, the preset notes, the help lines | No |
| `tests/run_tests.gd` | Headless tests | No |
| `evidence/` | Forty-three 1280×720 screenshots: twenty-three of the demo and twenty of browser 0.6 (`browser06_*.png`). `.gdignore` keeps Godot from importing them | No |
| `project.godot` | Demo project root, so the modules are `res://region_rules.gd` and `res://combat_rules.gd` | No |

`region_rules.gd` preloads only `combat_rules.gd` and `target_policy.gd`; `combat_rules.gd` preloads `step_policy.gd`. It has no `class_name`, no file access, no input reading and no clock of its own, and its source is plain ASCII (Estonian text is written as `\u` escapes). The caller calls `frame(w, dt, pad, now_ms)` once per frame and passes key events to `key_down` and `key_up`. Events go to `w.log` as strings (`save`, `sound:<id>`, `notify:<toast>`, `menu:<kind>`, `jump`). Nothing outside this folder references it.

## The 0.6 rule as copied

Line numbers are `src/game.js` unless `model.js` is named. `src/game.js` sha256 `99a1b7ae…46ad` and `src/model.js` sha256 `65bcd567…9938` are recorded in both golden files; both are the same at Codex's tips `a575394` and `fdbc512`.

### The region creatures

Five hostiles are placed at tile corners (`:97`), with health set on that line: 7 for the bear, 4 for the rest. Twelve wild animals are placed at tile centres (`:100`), with health from `creatureHealth`. Loot is `creatureLoot` (`model.js:222`).

| Creature | Tiles | Hostile | 0.6 biome | Health | Loot |
|---|---|---|---|---|---|
| wolf | (24, 22), (40, 32) | yes | forest | 4 | fang 1, fur 1, meat 1 |
| bear | (39, 12) | yes | forest | 7 | fur 3, meat 2 |
| skeleton | (49, 12), (52, 8) | yes | snow | 4 | bone 2, iron ore 1 |
| fox | (42, 45), (58, 48), (15, 68) | no | forest | 2 | fur 1 |
| snowHare | (66, 18), (77, 12) | no | snow | 1 | meat 1 |
| arcticFox | (86, 18) | no | snow | 2 | fur 1 |
| polarBear | (84, 10) | yes | snow | 8 | fur 3, frost shard 1 |
| ibex | (62, 12), (93, 13) | no | snow | 3 | fur 1, meat 2 |
| troll | (72, 20), (90, 9) | yes | snow | 4 | troll moss 2, stone 2 |
| jaguar | (43, 77) | yes | jungle | 5 | fang 2, fur 1 |

Ten of the 17 live on snow, six in forest and one in jungle. The snow ones stand at heights 1 to 8 in 0.6, both skeletons at height 1; the golden file has the height and water flag for each. The fight itself (the 52 px swing, damage 1 or 2 with the axe gear, the 0.35 s cooldown, 12 px knockback, the skeleton's and troll's 210 px walk-in at 29 px/s and bite under 25 px, +8 XP a kill) is `combat_rules.gd` from GAME-004D. A hostile's drop expires after 600 s. A killed creature comes back after 720 s with full health, near its home and in its own biome.

### Objectives

- `questSteps` (`model.js:91-100`) builds the eight steps from the state every time it is asked: wood gathered 5, the pickaxe, the torch, the crystal found, Nups met, the shelter found, three nights survived, the beacon built. Nothing is stored, so a step can open again (the golden file has "gathered wood back to 0" and "pickaxe lost"). Step 7's text counts the nights.
- The HUD line (`:215`) is the first open step's title and " · Seikluspäevik ↑", or "Sinu seiklus jätkub" when all eight are done.
- The tracker (`:581-585`) shows, in this order: `firstPickaxeStep` (`model.js:203-207`) until the pickaxe is made, counting wood, stone, herbs and fibre in the bag and in chests within 120 px (`model.js:129-130`); then the first person in the list whose request is open, with the counts from the bag; then the first open step; then "Sinu seiklus jätkub".

### People and their requests

| Person | At | Asks for | Pays |
|---|---|---|---|
| LEINA | (928, 864) | carrot 3 | herbs 4, wood 8 |
| BRONKINGS | (1120, 960) | iron 2 | crystal 2, copper 3 |
| SALTY | (4992, 2048) | fish 3 | iron 3, water 5 |
| KARJON | (1280, 832) | bone 3 | frost shard 2, wood 10 |
| ANYO | (1792, 896) | crystal 2 | star metal 4, magic flower 3 |
| DIEGO | (800, 2880) | berries 5 | banana 5, fibre 6 |

- A person is a target under 44 px (`:368`). A opens the dialog (`:605`).
- The hand-in button is enabled only when the request is open and the bag alone can pay it. A disabled button cannot take focus; then Close has focus and A closes the dialog. Bronkings also has the house button, which opens the build menu.
- `finishNPCQuest` (`model.js:179`) pays and adds the rewards on a copy of the bag, so it is all or nothing; then it sets the one-time flag and gives 35 XP. If a reward does not fit, nothing changes and the toast is "TEE SELJAKOTIS RUUMI.".
- After a hand-in the game plays the craft sound, saves and reopens the dialog on the thanks text with Close focused.

### Loot on the ground

A drop is a target under 40 px (`:365`). A takes the whole stack or nothing (`:384`): "Korjasid oma asjad üles." or "Seljakott on täis.". A does nothing while the 0.35 s swing cooldown runs (`:380`).

### The whale

- In a boat the target is only the whale, under 240 px of (5856, 2048), or the way out of the boat (`:362`). Drops are never targets from a boat.
- A at the whale opens a fresh game; B closes it and keeps it in memory, but the next A at the whale starts fresh again.
- `whaleStep` (`model.js:180`): the gold band's centre is 0.5 + sin(2t)·0.28. The marker rises 0.72 a second while held and falls 0.48 a second otherwise. Progress grows 0.32 a second while the marker is within 0.2 of the centre and shrinks 0.08 a second otherwise. Progress 1 catches the whale; 35 s without that and it swims off with "VAAL UJUS EDASI. PROOVI JÄLLE!".
- Holding: with a pad, RT down or Space down; with no pad, a fresh Space keydown during play (key repeats are ignored), released by Space up. Pad A does nothing during play.
- Release (`:611`): one more whale released, a pearl to the bag or to the ground, 20 XP, the menu closes and the game saves. The thanks toast shows only when the pearl went into the bag.
- Stepping out (`:636`): A at the way out looks for land on rings of 24, 36, 48, 60, 72 and 84 px around Simm, 16 directions each, starting east and turning clockwise on screen. The first point that is dry, open on foot and at height 0 is the landing spot. The boat stays on the tile Simm paddled to, Simm stands on the spot and the game saves. With no such point: "Väljumiseks aeruta ranna lähedale." and Simm stays in the boat.
- Opt-in, PROPOSED, not 0.6: with `set_pearl_recovery(w, true)` a pearl that does not fit waits in the boat (`state.pearlsInBoat`, written by the release's save) with a PROPOSED toast. Stepping ashore moves every waiting pearl into the bag, or onto the ground at Simm's feet when the bag is still full, as an ordinary drop that A picks up. Coming ashore pays no XP. A waiting pearl stays in the boat while the switch is off.

### The rainbow

`rainbowEligible` (`model.js:221`) is true from day 2 when the 32-bit hash of the day falls under 8 of 100: 31 of the days 1 to 400. `claimRainbow` (`model.js:232`) needs Simm within 45 px, outdoors and outside caves, a rainbow not claimed and not expired, and room for 3 gold; then 25 XP.

The route, traced at Codex's request:

1. Once a second of play (`:506`), `tickRainbow` (`model.js:224-229`) first clears a rainbow whose 120 s are over.
2. From 90 s into the 360 s day it checks the day once: it marks the day as checked, then stops if the day is not eligible or Simm is in a cave or a house.
3. It tries 24 points 320 px from Simm, at angles (day × 0.731 + i) × 2.4 radians, each rounded to a tile centre. It keeps the first point that is inside the bounds (x and y at least 80, x at most 162 tiles, y at most 141 tiles), dry, at Simm's own height and clear of solid buildings.
4. The new rainbow lasts 120 s of world time. The game shows "Haruldane vikerkaar! Selle lõpus peitub kuld." and saves.
5. The player finds it by sight. `drawRainbow` (`:793`) paints seven bands from 360 px left of the gold to the gold, plus a star and a gold ring on the ground while it is unclaimed. Nothing marks it on a map or the tracker.
6. Within 45 px the A prompt reads "Otsi vikerkaare lõpust kulda" (`:372`). A then runs `claimRainbow` (`:382`): 3 gold, 25 XP, the crystal sound, "Leidsid vikerkaare lõpust kulda!" and a save. With no room for the gold: "Seljakott on täis." and the rainbow stays.
7. Once the day is checked it is not checked again, so a claimed rainbow is not replaced that day.

In the arena, F7 starts at camp on day 10 at 89 s. The rainbow appears at (1104, 688), the same point the browser recording gives for camp on day 10, 324 px from Simm. At 105 px a second that is about 3 s of walking.

### Defeat, return and reload

These are GAME-004D's rules, run here unchanged: at 1 s into the defeat Simm is back at camp (992, 992) with full hearts on the next day at time 0; hostiles go home and stay calm for 12 s with their damage kept; the overlay ends at 2.7 s; the bag and the ground keep what they had. `reload_world` loads the last save; the one-time flags and the bag come back from it.

## What the recordings found in 0.6

Evidence: the two golden files and the module tests that replay them. Findings 12 and 13 come from the rainbow recording and from reading `:372`, `:506` and `:793`; finding 14 from reading `:362` and a module test. Opinions are only in "Possible changes".

1. The tracker shows people in list order. Karjon's bones only reach the tracker after Leina, Bronkings and Salty are done, even when Simm carries the bones (`test_karjon_loop_by_pad` ends with the tracker still on Leina).
2. Hand-ins count only the bag. Three bones in a chest about 50 px away do not enable Karjon's button, while the first pickaxe step and crafting count a chest that close.
3. When the hand-in button is disabled, A closes the dialog: Close is the only focusable button.
4. A whale pearl that does not fit falls on the sea where the boat is. From the boat a drop is never a target and on foot the sea is blocked, so the pearl cannot be picked up before it expires. The 20 XP are paid anyway.
5. The whale game has no limit: three games in a row gave three pearls, each with 20 XP.
6. Holding RT the whole time never catches the whale. The marker pins at 1 while the band's centre stays between 0.22 and 0.78, so progress never grows. The browser runs "always" and "never" both end with the whale swimming off at frame 2101.
7. On a keyboard the Space press that starts the whale game does not hold the marker. The player has to release Space and press it again.
8. Hostiles never heal while alive. A skeleton hit to 2 health walks home with 2 health and keeps it through Simm's defeat; it comes back with full health only after being killed and the 720 s wait.
9. Bones renew: the drop expires after 600 s and the skeleton comes back after 720 s. Karjon's reward stays one-time; three more bones after the hand-in buy nothing.
10. All eight objectives are computed live, so a done step opens again when its condition stops holding (wood gathered falling under 5, the pickaxe lost).
11. The hand-in saves the game. A save made before the hand-in and loaded after it still finds the request done, because the hand-in wrote a newer save.
12. A rainbow day can pass without a rainbow. The day is marked as checked before the indoor test, so being in a cave or a house at the check spends it ("in a cave at the check", "inside a house at the check"). The same happens when none of the 24 points fits: on the volcano slope on day 36 every point is at another height, and at sea on day 86 every point is past the bounds or in water.
13. The rainbow always appears about 320 px from where Simm stands at the check, and for 120 s. The only ways to find it are the arc on screen and the toast; the tracker, the journal and the map do not show it.
14. The gold of a rainbow can only be claimed on foot. From the boat, A only reaches the whale or the way out (`:362`), even with the gold 30 px away on land (`test_rainbow_expires_and_day_gates`).

## Family notes traced

Read from Codex's branch (`docs/MATTIAS-NEW-IDEAS.md` and `docs/MATTIAS-BOSS-CONCEPTS.md`, 25 Nov). Neither is browser 0.6 data; 0.6 has no penguin, no boss and no bucket.

| Note | What the note says | What it leaves undefined | What this slice does |
|---|---|---|---|
| Penguin | A new winter-region animal. "Ei looda võitlusreegleid vaikimisi." (no combat rules by default) | Behaviour, interaction, loot | Opt-in only: a marker at tile (70, 15), on snow in 0.6. It is not a creature, cannot be hit and does nothing. Position PROPOSED |
| Lavatron | Drawn by Mattias: yellow head, red cracked body, four armed hands. A boss is wanted at the end of the volcano; Lavatron there is a likely reading, not a confirmed placement | Scale, placement, attacks and warnings, health, weaknesses, rewards, the order of encounters | Opt-in only: one boss stand-in on the volcano's north side, tile (132, 100). It is a 0.6 troll with the troll's combat rules unchanged. Not Lavatron's look or attacks |
| Kristallkuningas | Purple head, dark body with crystal spikes, a purple weapon whose working needs Mattias's explanation | As above | Nothing |
| Puuboss (name still to be confirmed) | Trunk-shaped body, leaf crown, branch arms, a staff with a vine | As above | Nothing |
| All three | "Uut võitlusmehaanikat selle foto põhjal ei teostata." (no new combat mechanic from the photo) | | The stand-in adds no attack or movement rule. It adds two encounter rules, both PROPOSED and opt-in: full health again after Simm's defeat, and a one-time reward of 2 crystals with no return after the win |
| Bucket | Recipe 1 wood and 10 iron ore at the workbench; water carrying not defined | Use, water carrying, 3D model | Nothing in this slice |

The PROPOSED numbers (12 health, 2 crystals, the two positions) were chosen so the demo can be played in a few minutes. They are not balance advice. Removing the placeholders means deleting `apply_family_placeholders`, `boss_entity`, `_boss_heals_after_defeat`, `_boss_reward`, the `FAMILY_*` constants and the F6 preset; nothing else depends on them.

## The golden file

`node gameplay/GAME-006/fixtures/browser_region.mjs` rewrites `fixtures/browser_region.json`. Two runs on 19 Dec gave the same file (sha256 `9bfb9fb025dafa1f…`).

- Region: the 17 creatures with tile, position, health, the creature table's health, loot, hostile flag, biome, height and water flag.
- Objectives: 24 states from a fresh game to the beacon and back, each with the eight steps and the tracker line. The two chest states put 3 stone in a chest about 50 px and about 310 px from Simm.
- Hand-ins: 16 cases, among them the full bag (paying frees no slot, or frees one and two rewards need two), the level-up from the 35 XP, a repeat after the request is done and bones only in a chest.
- Whale: six holding policies at 1/60 s a frame (never, always, follow the band, follow from 10 s, a half-second pulse, follow for 2 s then let go), with a frame every 30 and the last frame. "follow" catches at frame 188, "follow from 10 s" at 827, the other four let the whale go at 2101.
- Rainbow: the eligible days from 1 to 400 and 12 claims: in range, the 45 px edge, just out, already claimed, expired, in a cave, in a room, a bag full of other things, three bag edges around the gold stack, and twice in a row.

`node gameplay/GAME-006/fixtures/browser_rainbow.mjs` rewrites `fixtures/browser_rainbow.json` (27 cases, sha256 `9075ce61c030…` as printed by the recorder on 19 Dec). Placement from camp on the eight eligible days 10 to 97, from the snow near the skeletons, near the coast, by the lake, on the volcano slope, from the world corner, in the jungle and at sea; a table on the point camp day 10 would use; a point refused only by the east bound and one refused only by the south bound, found by searching the map; and the gates: 89.9 s, a day already checked, a cave, a house, day 11, day 1, an expired rainbow, one a second before expiry, and a claimed rainbow replaced on the next eligible day. 17 of the 27 place a rainbow.

`node gameplay/GAME-006/fixtures/browser_events.mjs` rewrites `fixtures/browser_events.json` (third slice). Two runs on 19 Dec gave the same file (sha256 `c70884a8e784…`). Shore points: Simm at 4,702 positions, each with the point `shorePoint` returns: 900 around each of the camp lake, the second lake and the desert pond, 1,200 near the coast, 800 anywhere on the map, and one each in the cave and in a room. Timelines: 23 casts, each with the frames, the toasts, the bag, the XP and the drops. Discovery: 655 positions, found or not after one world second: 48 at 159.99, 160 and 160.01 px in 16 directions, four exact edges (160 px on the axes, 96 by 128 px, 96.01 by 128 px), 600 within 220 px of the cave, and one each in the cave, in a room and already found.

`node gameplay/GAME-006/fixtures/events_route.cjs` plays the route in headless Chromium with the second slice's `pad_driver.cjs` and rewrites `fixtures/events_route.json` (sha256 `485b3c9f22a0…` for the file delivered). It needs the browser game served from `src/` and Playwright's Chromium.

`node gameplay/GAME-006/fixtures/browser_targets.mjs` rewrites `fixtures/browser_targets.json` (sixth slice). Two runs on 20 Dec gave the same file (sha256 `72ec40b3494b5e7e…`). `node gameplay/GAME-006/fixtures/targets_route.cjs` plays the sixth slice's route with the same `pad_driver.cjs` and rewrites `fixtures/targets_route.json` (sha256 `6165cebc28b526af…` for the file delivered) in about two minutes. Like the earlier routes, the served copy of `src/game.js` gets one line of read-only getters, written out in the route file; `src/` itself is not edited.

## Run the demo

Open the folder in Godot 4.6 or later, or run:

```bash
godot --path gameplay/GAME-006
```

| Key | Preset | What to do |
|---|---|---|
| F1 | Karjon's bones from camp (prepared state: pickaxe and torch made) | Walk north-east to Karjon, A to read the request, then on to the two skeletons |
| F2 | At the first skeleton with one heart | Stand still or fight: one bite is a defeat, then camp, day 2, and the walk back |
| F3 | Back at Karjon with four bones | A, A: the hand-in. Talk again: the done dialog |
| F4 | In the boat beside the whale | A opens the game, A starts it, hold RT to lift the marker into the gold band, A releases the whale |
| F6 | OPT-IN family placeholders on the volcano | The boss stand-in is 264 px north, outside its 210 px walk-in range. The penguin is far north-west on the snow |
| F7 | A rainbow day at camp (day 10, 89 s) | Wait about 2 s: the rainbow appears to the north-north-east. Walk to its end and press A |
| F8 | OPT-IN pearl kept in the boat, full bag beside the whale | Catch the whale and release it: the pearl waits in the boat. Paddle west to the coast and A to step out: the pearl lies at Simm's feet. A on it gives the full-bag message, because the demo has no way to free a slot; the test frees one directly |
| F10 | | Switches the family placeholders on or off in the running world |
| F11 | Salty's beach with the boat's materials (prepared state, 0.6 terrain) | P places the boat on the first sea tile east of Simm, A boards, the stick paddles, A beside the shore steps out |
| F12 | The hidden cave mouth with pickaxe and torch (prepared state, 0.6 terrain) | A enters the cave hall, a short step down, A at the exit leaves |
| G | The camp lake's east shore with the rod in hand (prepared state, 0.6 terrain, no animals) | X, RT or Space casts 50 px west; keep still 3 s for a fish. X again puts the rod away; walking more than 12 px ends the cast |
| H | 272 px south of the hidden cave, not yet found (prepared state, 0.6 terrain) | Walk north: at the first world second within 160 px the cave is found, with the toast and its label |
| P | | DEMO ONLY: places the boat one tile east of Simm through `place_boat`, a stand-in for Y, the boat row and A |
| F5, F9 | | Save to memory, load from memory |

Browser 0.6 controls, as copied: left stick or WASD to move, right stick to aim, X or RT (Space held and released on a keyboard) to swing, A or E to talk and pick up, A or Enter or Space to press the focused menu button, B or Esc to close, RT or Space to hold the whale marker.

The demo draws the HUD objective, the tracker, hearts, XP, the day, the defeat count, the skeletons' health and Karjon's state, the bag, and the last nine events. Toasts show in Estonian with English below.

## Tests

```bash
cd gameplay/GAME-006 && godot --headless --path . --script res://tests/run_tests.gd
```

63 tests, 2,933 checks, 0 failed, on Linux headless Godot 4.7.2.

- Against the golden files: `test_golden_present`, `test_region_table_matches_browser`, `test_npc_table_matches_browser`, `test_objectives_match_browser`, `test_hand_ins_match_browser`, `test_whale_matches_browser` (every recorded frame within 1e-9), `test_rainbow_matches_browser`, `test_rainbow_placement_matches_browser` (all 27 cases: the 24 candidate points of each, the value returned, the checked day and the rainbow, with no point asked outside the recording).
- The rainbow by pad: `test_rainbow_route_by_pad` (the F7 preset: the rainbow appears at the first world second after 90 s at the browser's camp point, is announced and saved, is not a target from 324 px, the stick walks Simm there, A gives 3 gold and 25 XP once, no second rainbow that day), `test_rainbow_expires_and_day_gates` (cleared at the first world second after its 120 s, a cave at the check spends the day, the check runs on world seconds and not every frame, and from the boat a rainbow on land 30 px away is not a target).
- The encounter by pad: `test_karjon_loop_by_pad` (A at Karjon with no bones, Close focused, two skeletons fought with X, A ignored during the swing cooldown, four bones and two iron ore picked up, the hand-in, 16 + 35 XP, the done dialog, no second reward), `test_dialog_close_focus_and_bronkings`.
- Failed attempt, defeat, return and one-time reward: `test_failed_attempt_keeps_damage`, `test_defeat_and_return`, `test_one_time_reward_survives_reload`, `test_full_bag_hand_in_and_pickup`, `test_bones_expire_and_skeletons_return`.
- The whale and the boat: `test_whale_by_pad` (caught on frame 188, as the browser run), `test_whale_escape_close_and_repeat`, `test_whale_keyboard_without_pad`, `test_whale_full_bag_pearl_at_sea` (now also ashore with the switch off), `test_leave_boat` (the shore message 352 px out; the landing spot 12 px and 2 px from the coast, worked out by hand from the rule; the boat left on its tile; the save).
- The opt-in pearl: `test_pearl_kept_in_boat_opt_in` (F8: a full bag, the release pays 20 XP once and keeps the pearl in the boat, a reload keeps it waiting, the pad paddles to the coast, A steps ashore, the pearl lies at Simm's feet and the save written ashore has it there, A with a full bag leaves it, A with a free slot picks it up, a second reload brings no second pearl; with room the pearl goes straight to the bag as in 0.6; a pearl waiting while the switch is off stays in the boat).
- Placeholders: `test_family_placeholders_off_by_default`, `test_family_boss_opt_in` (the stand-in walks in and wins at one heart, heals after the defeat, is beaten on the return, pays 2 crystals once and stays beaten after a reload), `test_family_switch_twice_off_reload_and_win` (on twice, on mid-fight, off, off twice, on while one waits to return, saves made with the switch on and off and loaded the other way, a save holding two, a win followed by on, off, on and a reload, and a save from before the win).
- The 0.6 terrain (second slice): `test_real_terrain_matches_model` (5,016 points for water, biome and height, and the first sea tile on all 144 rows), `test_rims_match_browser` (1,999 tile centres on the beach strip and around both lakes and the pond, 3,000 points within 10 px of the cave walls, 3,400 points around walls, doors, a window, a chest, a table and beds, and 4,208 answers of `blocked` for Simm in a boat).
- Landings: `test_coast_landings_match_browser` (355 cases within 0.001 px), `test_blocked_landings_match_browser` (8 cases, 96 answers each).
- The route and the A targets: `test_recorded_targets_match_browser` (32 prompts and held targets), `test_boat_route_by_pad` (the boat id as 0.6 writes it, 2 s of paddling about 170 px, the pause menu, the reload in the boat, the stop at the shore, the landing within 2 px of 0.6 and the boat record moved to (161, 55)), `test_aim_and_level_reach_the_policy` (the aim picks between two stones; a stone on another level is no target).
- Placement, caves and interruptions: `test_boat_placement_reasons` (every 0.6 reason in order, the 145 px edge, the east edge, the craft discount, bag before chests, the save on boarding), `test_volcano_entry_and_exit` (no torch, the volcano hall and the way back), `test_boat_defeat_at_sea` (990 frames: camp, day 2, the boat left at sea), `test_shore_recovery_on_reload`.
- `test_direct_edges`: the 44 px and 40 px reach edges, the third night, the start button clearing the held flag, key repeats.
- Fishing and the cave discovery (third slice): `test_events_golden_present`; `test_shore_points_match_browser` (4,702 positions, within 1e-9 px, the farthest ring 70 px); `test_fishing_timelines_match_browser` (23 timelines: toasts, sounds, saves, bag, XP, drops and the frame of the catch); `test_cave_discovery_matches_browser` (655 positions, 272 found, each with its toast and save); `test_fishing_by_pad` (the G preset: the float 50 px west, the catch on frame 181, RT casts, X twice puts the rod away, walking south ends the cast past 12 px, the tree's line over the rod line, a hit keeps the cast, the jump line with the axe and at camp, a full bag drops the fish for 600 s, the cast from the boat); `test_fishing_same_read_and_interruptions` (X with Y and X with Menu in one read, A at Leina with X, RB keeps the cast and the hand swings, key 2 ends it, Space and its repeat, Esc, a defeat, a reload, and the HUD line hidden while paused and while defeated); `test_cave_discovery_by_play` (found once with a save, under 160 px; 160.5 px for 3 s does not find it; entering first gives no toast); `test_events_route_by_pad` (the browser route's parts B and C step by step, and part A's last spot before the discovery).
- NPC stories and the endgame (fourth slice): `test_endgame_route_by_pad` (26 checks: the browser route's three parts step by step, the HUD line, the tracker and all 14 journal rows at the start and the end, Leina's dialog before and after, the hand-in by pad, the beacon on three tiles with 0.6's toasts and id, a reload, a lake tile, and forage under the beacon).
- Heights and the area name (fifth slice): `test_areas_match_browser` (name, biome and height at 3,072 grid points, and 28 states in Estonian and English), `test_steps_match_browser` (8,600 step answers in six variants, the ledge hint after each refusal, a cave step onto a higher tile and a room), `test_jumps_match_browser` (5 presses: at height 0, on a snow slope, while a jump runs, in the boat, right after a jump), `test_areas_route_by_pad` (the 16 stick walks of the browser route replayed by pad).
- The remaining A targets and solid objects (sixth slice): `test_targets_golden_present`, `test_cave_chests_match_browser` (11 runs: the chests after each A, the toasts and saves, the target beside a chest is the saved chest record, a cave with no kind), `test_targets_match_browser` (12 runs, 56 steps: the target, its distance, both prompts and the lock, and A at a chest, the door or a bed going to its owner), `test_garden_labels_match_browser` (75 labels), `test_room_furniture_matches_browser` (4 rooms, 16,872 points), `test_finished_house_placement_matches_browser` (6 sets, 48 tiles), `test_targets_route_by_pad` (8 HUD lines, 4 presses and 2 held sticks of the browser route).
- The scene: `test_scene_pad_route`, `test_scene_keyboard_route`, `test_scene_presets_and_checkpoint` (now also F7, F8 and F10 on and off), `test_scene_travel_presets` (F11, P, A, the stick, A ashore; F12, A, a step down, A at the exit), `test_scene_event_presets` (G, X and a fish 185 frames later; H and the walk north to the toast), driven by Godot key and joypad events. These are synthetic events; no physical controller was used.

Mutation check: 52 deliberate one-line changes to `region_rules.gd` and `demo/region_demo.gd` (the reach edges, XP, gold and the chest radius, health and positions in the region tables, `canPay`, the hand-in's full-bag rule and one-time flag, the tracker order and the pickaxe step, the night count, the Bronkings button, Close focus and A on Close, the save after a hand-in, the whale's rates, band, swing, escape time, start, release and target rules, the rainbow's day, chance, hash and full-bag rule, key repeats, Space holding, the two PROPOSED boss rules, the opt-in default, the pickup amount, the swing cooldown, the defeat counter on reload, and five changes to the demo's keys and pad). In the first round 41 of 51 failed. Two of the ten survivors cannot be observed and were kept as such: pad A during the whale game reaches `activate_menu` with no button and Close unfocused, so it does nothing either way; and starting rainbows on day 1 instead of day 2 gives the same answers, because days 0 and 1 hash to 45 and 90, both over 8. A change of the rainbow chance from 8 to 9 in 100 was added beside it. The other eight survivors got direct checks (`test_direct_edges`, the trigger and echo checks in the scene tests). In the second round 49 of 52 failed: key repeats survived once more, because `combat_rules.gd` also ignores repeats, and got a check on a repeated Space during the whale game. In the third round 50 of 52 failed, each with 1 to 15 failed checks; the two that passed are the two above.

For this revision the 52 were run again (two anchors moved with the new code) together with 38 changes to the new code: the switch (off leaving the stand-in or the penguin, extra copies kept, on twice, on while one waits, a win ignored, reload with the switch off, the pearl switch forgotten on reload), the pearl (not kept, not cleared ashore, XP again ashore, ashore with the switch off, saved before it comes ashore), the boat exit (ring start, directions, search distance, the boat record, still in the boat, A not leaving, the arena's on-foot test), the rainbow (angle, distance, lifetime, check time, rounding, the four bounds, height, buildings, the order of the day mark and the indoor test, expiry, the day check, the world-second timing, the save) and two demo keys. 82 of 90 failed at first. Six survivors got direct checks: the two map-edge cases in the recording, the 89.5 s timing, the landing spot 2 px from the coast, the save written ashore, and a pearl waiting while the switch is off. Then 88 of 90 failed, each with at least one failed check; the two that passed are the two unobservable changes above.

For the second slice, 43 changes to the new code: the 0.6 terrain (the coast's wave, the camp lake, the desert pond, the biome border, the snow height, a hill, the flat beach strip, the cave hall's body test, the building radius, the bed box, water for the boat, the north edge), boarding (the tile centre, the save), the caves (the torch, where Simm stands inside and outside, the volcano's way back, the cave kind), placement (the reach, the XP, sea water, the home plot, trees, branches, the craft discount, the chest radius, the boat id, paying from the bag, the missing count, the east edge, a taken tile), the A target (the held target, the aim, resources, the cave mouth and the exit, the level test, A at the boat), the shore recovery (ties, the reload) and two demo keys. 30 of 43 failed at first. Ten survivors got browser data or direct checks: rim samples from the browser for the lakes, the cave walls, the buildings and the boat (`browser_travel.mjs` section 4b, with 400 points at the bed ends), the reach at exactly 145.003 px, the east edge, the torch, the save on boarding, the aim and the level test. Then 40 of 43 failed. Two of the three that pass cannot change an answer: the desert pond's radius from 56 to 64 px, because water is judged at tile centres and those lie 50.6 or 67.9 px from the pond's centre; and the flat beach strip from 3 to 2 tiles, because the browser's own `heightAt` edited the same way gives the same height on all 27,648 tiles. The third is a gap: which tile wins a tie in `recover_shore_position` is not tested. The first slice's 90 changes were run again on this code: 83 failed and seven did not. Two no longer apply: the old stand-in's boat rule is gone, and the pickaxe-step anchor now matches twice (run again with a unique anchor it fails, and so does the same change in the boat's missing-materials check). Three changed range constants that only the old stand-in read; those constants are removed and the demo's rings now read the policy's table, which left the five screenshots byte for byte the same. The last two are the first slice's two unobservable changes.

For the third slice, 32 changes to the new code: the rings (to 80 px, to 60 px, from 10 px), the directions (8 instead of 16, counter-clockwise, direction before ring), a room allowing a cast, the wait (2.5 s, strict), the 12 px limit (16 px, inclusive, plain `sqrt` instead of the V8 `hypot` copy), the time added after the checks, the XP, Kalameister ignored, the catch toast with a full bag, XP only when the fish fits, no save, no sound, a second press casting again, the origin at the float, two ticks a frame, no tick, the same-read menu rules (earlier menu ignored, later menu ignored, the cast taken as already cleared), the rod press not run, the HUD line (ignoring the cast, the rod line without water, shown while paused), the H preset already found, and the G key loading another preset. 29 of 32 failed at first, each with 1 to 110 failed checks. One survivor got a direct check: the HUD line while paused and while defeated; run again, it failed. The two that pass cannot change an answer here: `sqrt` gives the same result as the `hypot` copy at every distance the tests reach, the 9.6 by 7.2 px move included; and without the `menu_before` return, the paused guard two lines later returns the same way, because an A menu always pauses.

For the fourth slice, 12 changes to the new code: the beacon flag not set, no crystal sound, no beacon toast, the sea rule for every build, the beacon allowed on water, the people's path radius at 20 px, every building recorded as a boat, the boat's cost for every recipe, Nups placed 30 px right on load, no Nups on load, forage kept under the beacon, and 6 XP for placing. 10 of 12 failed at first, each with 1 to 10 failed checks. The two survivors (the beacon on water, forage under the beacon) are not on the recorded route, so two checks from the 0.6 source were added; run again, both failed.

For the fifth slice, 16 changes to the new code: walking climbs one level, Leap ignored, the take-off level ignored, no ledge hint, heights in the cave and rooms, a jump in the boat, a jump while one runs, no take-off level stored, no swing sound on a jump, the ledge hint at 1.0 s, no boat name, the home floor not plus one, no safe-home name, the jump event never run, no jungle name, and the 0.6 terrain without heights. At first 14 of 16 failed, each with 1 to 24 failed checks. The swing-sound change matched two lines (the same call is in the swing code) and was run again on the jump's line; it failed. Heights in the cave and rooms passed, because the golden file's cave and room start had no higher neighbour and the test only read the recording. The cave start moved to a hall floor point below a height-1 tile, and the test now runs the module's step there; run again, the change failed. A room cannot show it, because room coordinates are height 0 in 0.6. The earlier slices' changes were not run again on this code; every earlier test passes on it.

For the sixth slice, 18 changes to the new code: no chests made on entering, the volcano given the forest pair, chests made anew on every call, a cave with no kind counted as the volcano, cave chests not targets, a chest at its tile's corner, the door target half a tile higher, the door at level 0, no door target, no crop label, the ripening stage from 0.67, the Estonian crop name in English, the minutes rounded down, no finished-house check, a house finished without a roof, room furniture not solid, the furniture of every floor solid and the furniture of every house solid. All 18 failed at the first run, each with 1 to 75 failed checks. The earlier slices' changes were not run again on this code; every earlier test passes on it.

Screenshots in `evidence/` were rendered with OpenGL under a virtual X display on Linux: Karjon asking for the bones, the skeleton walking in at one heart, the defeat overlay, back at camp after the defeat, the hand-in ready, paid once, the whale game with Space held, the boss stand-in, and the penguin marker (Simm moved next to it by the screenshot script, not by play). Added for this revision, all driven by demo key events: the rainbow as it appears on day 10, its end in reach with the 0.6 prompt, the opt-in pearl waiting in the boat after a keyboard whale game, and the pearl at Simm's feet ashore after paddling west. Added for the second slice, driven by demo key and pad events on the 0.6 terrain: the tree as the A target on Salty's beach (F11), the boat placed with P and taking A from the tree, the boat paddled to the shore, Simm ashore with the boat record moved to the landing tile, and the cave hall right after entering with the exit 48 px away (F12). Added for the third slice, driven by demo key events on the 0.6 terrain: the rod at the camp lake's east shore with the rod line (G), the cast at 1.7 s with the line, the float 50 px west and the 12 px ring, the fish caught, the cave not yet found 272 px south with its 160 px ring and no label (H), and the cave found after walking north, with the toast. Three frames of browser 0.6 from the recorded route are beside them: the rod at the quiet shore, the cast with its toast and waiting line, and the east shore with the tree's A line and 3 of 5 hearts while the wolf stands at Simm. The demo's help line now lists G and H; the eighteen earlier screenshots were not rendered again and show the older help line. Added for the fourth slice, five frames of browser 0.6 from the endgame route: the prepared start at camp with the HUD naming step 8 and the tracker naming Leina, Leina's dialog with the request, the same dialog after the hand-in, the beacon just placed with the HUD's last line, and the journal with its first ticked steps. Added for the fifth slice, seven frames of browser 0.6 from the areas route, each taken with the stick still held: the tree in reach at the first ledge (`browser06_tree_at_ledge.png`), the ledge hint where nothing is in reach (`browser06_hill_ledge.png`), the far side of the hill after the second jump with Simm back at height 0 (`browser06_past_the_hill.png`), the snow's west edge with the ledge hint and the name still "Rohelaane mets" (`browser06_snow_edge.png`), the desert's first ledge (`browser06_desert.png`), the volcano's first ledge (`browser06_volcano.png`) and the jungle at the end of its walk (`browser06_jungle.png`). The route script names them `game006_j_browser_*`; its `hill_top` frame was renamed `past_the_hill` because it shows the far side. Added for the sixth slice, five frames of browser 0.6 from the targets route: Simm at the forest cave's first chest with "A / E · Ava hoiukast" (`browser06_cave_chest.png`), the chest menu with water 3 and cloth 2 (`browser06_cave_chest_menu.png`), Simm at the home door with "A / E · Sisene koju" (`browser06_home_door.png`), inside the home on the first entry with its new bed and chest (`browser06_home_inside.png`), and Simm stopped below the bed with the stick held north and "A / E · Puhka voodis" (`browser06_home_bed.png`).

## Not in this package

- Sixth slice, not modelled: the cave bats in the route's replay (GAME-004D's, G4D-09; finding 53), what A opens at a chest, the home door, a bed or a garden bed (GAME-005C and GAME-005B), targets inside a room (GAME-005C's `interiorTarget`), the chests and furniture as drawn, and the cave chests in the demo's drawing.
- Fifth slice, not modelled: lava and heat near the crater (GAME-005's survival rules; finding 47), the cliff faces as drawn, heights in the demo's drawing and the ledge hint in the demo's HUD, and creatures in the route's replay (its resources are placed, its creatures are not). In part A Simm went from 5 to 4 hearts on the walk into camp; the route does not record the cause, and the replay does not compare hearts.
- Fourth slice, not modelled: the NPC portraits, world sprites and map markers (UI and art; the map screen is GAME-007's), the build menu and the build cursor (GAME-005C), the beacon's look, and the English text. 0.6 has no NPC story after the hand-in and no ending after the beacon, so there is nothing more to model there.
- Third slice, not modelled: the map screen and its cave marker (`:594`; the module keeps `caveDiscovered`, which the map reads); a cast by mouse or touch (`:540`); the fishing line's look (`:862`; the demo draws a placeholder line); cooking the fish (GAME-005B's fire); making the rod (GAME-005C's workbench). Chests, the garden and the bench are `other_module` here and open no menu, so "A on a chest and X in the same read" was not exercised; a port that opens those menus through its menu call gets 0.6's answer from the same rule as the NPC menu, which was tested.
- The order of the fishing check inside one frame (finding 27). Running it at 0.6's place needs a change to the update order in `combat_rules.gd`, which keeps GAME-004D's.
- Second slice, not modelled: Nups following into the cave (`moveAlienScene`, GAME-004E) and the build cursor (P stands in for it). The other second-slice gaps (furniture in rooms, the cave chests, the home door and the crop label as A targets, finished-house tiles in placement) are covered by the sixth slice.
- The second slice's route test still puts Simm at the recorded positions and plays the cave, the boat and A by pad; walks on land are replayed in the fifth slice's route test.
- The rainbow on the real map. The placement rule is checked against the browser's answers at the recorded points; the arena is flat and has no water near camp, so it never refuses a point for height, water or a building.
- The order inside one world second. `game.js:506` runs the rainbow check before the cave discovery and the creature returns; here it runs after them, because `combat_rules.gd` keeps GAME-004D's update order (its only change is the fifth slice's step rule). The only visible difference: on a second when a rainbow appears and a creature also returns, the save written for the rainbow already holds that creature.
- The first slice's tests still run on the flat arena and the recorded terrain, so the skeleton fights are on flat ground while 0.6's skeletons stand at height 1. The F6 preset stands on the volcano in 0.6 (heights 2 and 6) and on flat ground here. The second to fifth slices' tests and the F11, F12, G and H presets use the 0.6 terrain, with heights.
- The craft menu, the build menu behind Bronkings' house button, the journal screen and the bucket.

## Possible changes (not 0.6, not built)

Opinions, for Codex and the family to weigh:

- Show the tracked person by distance or by what Simm carries, so Karjon's request shows once Simm holds bones (finding 1).
- Let hand-ins count nearby chests, as crafting does (finding 2).
- Put a full-bag whale pearl in the boat or keep the release button until the bag has room (finding 4). The first of these is now built as an opt-in for testing; it is not part of the 0.6 baseline.
- Cap the whale game per day, or pay the pearl once (finding 5).
- Count the held Space that started the whale game as holding (finding 7).
- Check the rainbow's day only when Simm is outdoors, or retry the 24 points later in the day (finding 12).
- Show the rainbow on the tracker or the compass while it lasts (finding 13).
- Move the boat with Simm after a defeat at sea, or show where it was left (finding 18).
- Let Simm leave the cave hall with A right after entering, or start Simm outside the cave's range after leaving, so one A does not undo the last (findings 16 and 17).
- Show the rod line beside the A target when the rod is in hand, so a tree at the shore does not hide that X will cast (finding 30).
- Treat LB and RB like the number keys, or keep the cast through both (finding 26).
- Keep the tool in hand in the save, so a load does not switch to the hand (finding 33).
- Give the toast also when Simm enters the cave before the world second finds it (finding 32).
- Show "Tähemajakas särab!" after the placed toast, or instead of it, so the beacon's own message is seen (finding 35).
- Give finished NPC rows the same `complete` style as finished steps (finding 36).
- A short toast on a hand-in that names the reward, and on a level-up (finding 37).
- A closing moment after the beacon, such as a night scene at the beacon or a line from each person. 0.6 and the GDD have none, so this needs the family's and Codex's decision before anyone designs it (finding 38).
- Let A jump when the stick pushes into a ledge even with something in reach, or give the pad its own jump button, and show the ledge hint beside the target's prompt (finding 41).
- Read the area name at the tile's centre, as the height is, so the name changes on the first tile of the new area (finding 42).
- Draw an emptied cave chest as open, so a player does not walk back to a chest that never refills (finding 48).
- Let the lock hold the home door as it holds other targets, so the prompt does not switch between the door and a chest at the same distance as the aim moves (finding 51).
- Bosses need the family's answers on health, attacks, warnings, rewards and whether a defeat resets the fight before any of the PROPOSED numbers here mean anything.

## Limitations and questions for Codex

- Only Linux headless Godot 4.7.2 was run, plus the twenty-three demo screenshots under a virtual X display, the six recorders in Node 22, and the boat route, the fishing route, the endgame route, the areas route and the targets route in headless Chromium 158 with a synthetic pad. No Windows run, no PC build, no physical controller and no family play. For the first slice no browser 0.6 game was played; its browser numbers come from the browser's own functions run by the recorder. For the second slice the route was played in the browser game by synthetic pad, from a new game and from two of the game's own saves with the changes named in `boat_route.json`. The third slice's route was played the same way; its prepared states are named in `events_route.json`. The fourth slice's route too; its prepared state is named in `endgame_route.json`. The fifth slice's route too: part A from a new game, part B from the part A save with only the position changed, as named in `areas_route.json`. The sixth slice's route too: part A from a new game, part B from the part A save PREPARED as named in `targets_route.json`.
- Codex answered at `fdbc512`: the PC keeps findings 1, 2, 4, 5 and 7 as 0.6 has them. They are unchanged here.
- The pearl switch is a test and demo setting kept outside the save, like the family switch. If the PC wants either as a player option, where it is stored is Codex's call.
- Is a boss fight that resets after Simm's defeat and pays once the shape the family wants? The stand-in does both only so the demo has a beginning and an end.
- Where should the penguin live, and should it be a creature at all?
- Findings 48 to 57 are 0.6 behaviour and kept as it is. Does the PC keep them, in particular the finished-house reason that now refuses the beacon and the boat on a house (findings 54 and 55), the lock that never holds the home door (finding 51) and the cave chests that never refill (finding 48)?
- Findings 41 to 47 are 0.6 behaviour and kept as it is. Does the PC keep them, in particular A at a ledge going to anything in reach (finding 41) and the area name changing away from the height border (finding 42)?
- Findings 35 to 40 are 0.6 behaviour and kept as it is. Does the PC keep them, in particular the beacon's toast that is never seen (finding 35) and the end of the game with no closing moment (finding 38)?
- Findings 23 to 34 are 0.6 behaviour and kept as it is. Does the PC keep them, in particular LB and RB keeping a cast while the number keys end it (finding 26), the tree hiding the rod line (finding 30) and the tool in hand not being saved (finding 33)? Should the PC run the fishing check at 0.6's place inside the frame (finding 27)?
- Findings 15 to 21 are 0.6 behaviour and kept as it is. Does the PC keep them, in particular the A target right after entering and leaving a cave (findings 16 and 17) and the boat left at sea after a defeat (finding 18)?

## Rollback

Delete `gameplay/GAME-006/` and the GAME-006 sections of `gameplay/COVERAGE.md`. To undo only the sixth slice, check out `gameplay/GAME-006/` and `gameplay/COVERAGE.md` from `82ff489` and delete `fixtures/browser_targets.mjs`, `fixtures/browser_targets.json`, `fixtures/targets_route.cjs`, `fixtures/targets_route.json` and the five sixth-slice screenshots (`browser06_cave_chest.png`, `browser06_cave_chest_menu.png`, `browser06_home_door.png`, `browser06_home_inside.png`, `browser06_home_bed.png`). To undo the fifth slice as well, check out `gameplay/GAME-006/` and `gameplay/COVERAGE.md` from `cc5abfd` and delete `step_policy.gd`, `fixtures/browser_areas.mjs`, `fixtures/browser_areas.json`, `fixtures/areas_route.cjs`, `fixtures/areas_route.json` and the seven fifth-slice screenshots (`browser06_tree_at_ledge.png`, `browser06_hill_ledge.png`, `browser06_past_the_hill.png`, `browser06_snow_edge.png`, `browser06_desert.png`, `browser06_volcano.png`, `browser06_jungle.png`). To undo the fourth slice as well, check out `gameplay/GAME-006/` and `gameplay/COVERAGE.md` from `dca25ef` and delete `fixtures/endgame_route.cjs`, `fixtures/endgame_route.json` and the five fourth-slice screenshots (`browser06_endgame_before_leina.png`, `browser06_leina_request.png`, `browser06_leina_done.png`, `browser06_beacon_placed.png`, `browser06_journal_done.png`). To undo the third slice as well, check out `gameplay/GAME-006/` and `gameplay/COVERAGE.md` from `5fbc1cd` and delete the files the Files table marks "Third slice" and the eight third-slice screenshots (`game006_g_*.png`, `game006_h_*.png`, `browser06_rod_at_shore.png`, `browser06_cast.png`, `browser06_east_shore.png`). To undo the second slice as well, check out `gameplay/GAME-006/` and `gameplay/COVERAGE.md` from `5233710` and delete the files the Files table marks "Second slice" and the five second-slice screenshots. To undo the revision as well, do the same from `6f75e34`.
