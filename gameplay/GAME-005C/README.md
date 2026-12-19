# GAME-005C: house, building and workbench crafting (browser 0.6 house service, prefab home, build mode, placement and the craft menu)

This is an isolated, playable Godot 4 slice that runs browser 0.6 house, building and crafting. It covers:

- the camp workbench's craft menu: tools, gear, potions, items and the bag upgrade, at the bench or by hand;
- the build menu outdoors and indoors;
- the house service: Bronkings builds the prefab home and upgrades it twice, three game days each time;
- the prefab home with its upper floors;
- build mode with its cursor, the placement rules and placing;
- what a menu, a defeat, a rest and a reload do to build mode, the room and a house order.

One portable module, a golden file recorded by running the browser's own code, a placeholder demo with keyboard and pad, and headless tests come with it. Written by Fable (Claude production session). The hourly check took GAME-005C from the `AFTER_ART.md` queue (the rest of line 5) at 15:06 UTC on 19 Dec, when Codex's tip was `b37fc89`. It starts from GAME-005B's `production_rules.gd` at `ce0e0d2`.

Codex asked at `8db54e0` to continue the slice with the remaining workbench recipes, to check room identity, stairs and order arrival across sleep and reload, interrupted placement, a full inventory and a real input sequence, and to include the PC's station difference. Where each is answered:

- Room identity, stairs and order arrival across a rest and a reload: the scenarios `order_arrives_after_reload`, `house_rest_then_reload` and `room_floors_reload`, checked in `test_across_rest_and_reload` and in the table "Across a rest and a reload" below.
- Interrupted placement: `defeat_in_build_mode`, `menu_during_build_mode`, `reload_in_build_mode`, `pad_mode_keyboard_place` and `build_runs_out`.
- A full inventory: `craft_full_bag` (a full bag refuses a potion and still takes plant fibre).
- Real input sequences: every scenario is also driven through the demo as Godot key and joypad events (`test_scene_routes_match_browser`). These are synthetic events; no physical controller was used.
- The PC's station difference: finding 11 and "PC differences reported by Codex".
- The player paths Codex asked for are in `gameplay/COVERAGE.md`: a fresh start through the first night, the first skill and the bag upgrade, played in browser 0.6 with a synthetic pad by `fixtures/fresh_start_path.cjs`, and one path per slice, with the first house closing the GAME-005C section.
- The bridge Codex asked for at `11c545c` and `e1565b5` is under "First house bridge" in `gameplay/COVERAGE.md`: one fresh browser 0.6 game played by `fixtures/first_house_bridge.cjs` from an empty bag through gathering, the first house, the whole first night with the torch, the furnace, the forest cave's iron ore and the large forest house with its stairs, with yields, costs, pad steps, nine failure cases and the night set against Codex's PC numbers; and the full-bag case from a prepared save, played by `fixtures/full_bag_case.cjs`.

The module copies browser 0.6 and nothing else, including the behaviour listed under findings. The demo is placeholder art: flat colours, squares for buildings, a circle for Simm, rings for each reach, a dashed square for the build tile and a dark menu panel drawn from the module's own view of the menu. Possible changes are listed in their own section and are not built.

Player-built houses (walls, floors, doors, windows and roofs) are split off as GAME-005D, as the DOING entry allowed. A new 0.6 game has no menu entry for those parts (finding 1), so only old saves can hold them.

## Files

| Path | Role | Ships to the PC? |
|---|---|---|
| `house_rules.gd` | The house, building and crafting rule. Static functions over one world Dictionary: the bag and chests (`add_item`, `used_slots`, `nearby_chests`, `available_inventory`, `pay_nearby`, `cost_for`, `craft_item`, `missing_materials`), the house (`home_state`, `home_plot_tile`, `home_plot_occupied`, `order_house`, `complete_house`, `prefab_house`, `prefab_blocked`, `house_exit_point`, `finish_house_order`, `clear_home_space`, `enter_house`, `leave_house`, `can_ascend`, `find_houses`), build mode (`rotate_build`, `ensure_build_cursor`, `move_build_cursor`, `build_point`, `placement`, `place`), the recipes and menus (`recipe_group`, `filter_options`, `recipe_owned`, `recipe_block`, `activate_recipe`, `add_fuel`, `workbench_content`, `open_menu`, `focus_menu`, `move_menu`, `activate_menu`, `change_filter`, `close_menu`), the clock (`update`, `rest_until_morning`, the defeat, `save`, `blur`, `reload_page`), interaction (`get_target`, `choose_target`, `interact`, `begin_action`), input (`key_down`, `key_up`, `read_pad`), the per-frame `frame`, and `view` and `menu_info`, which describe the open menu row by row | Yes, as the reference rule |
| `fixtures/make_scenarios.py` | Writes `house_scenarios.json`: 38 scripted cases (start state, inputs by frame, frame rate), 5,860 frames in all, and 11 placement probes | No |
| `fixtures/browser_house.mjs` | Node 22 script that copies 77 functions, the keydown and keyup handlers and 17 statements out of `src/game.js` as text, imports `src/model.js`, runs every scenario frame by frame and asks `placement` directly for each probe | No |
| `fixtures/browser_house.json` | Its output: 1,538 recorded frames, 6,325 probe answers, the item names, the 48 recipes, the 3 house plans and the 6 people as `src/model.js` has them, and the sha256 of the two browser files and of each copied piece | No |
| `fixtures/scenario_runner.gd` | Replays a scenario or a probe with `house_rules.gd` and records frames in the same shape | No |
| `demo/house_demo.tscn`, `demo/house_demo.gd` | DEMO ONLY. Placeholder scene: Godot keys and joypad turned into browser key codes and the standard pad layout, seven presets, an in-memory save | No |
| `demo/demo_text.gd` | DEMO ONLY. English beside the Estonian toasts, preset names, help lines | No |
| `tests/run_tests.gd` | Headless tests | No |
| `fixtures/fresh_start_path.cjs` | Node 22 and Playwright script that plays a fresh browser 0.6 game in headless Chromium with a synthetic standard pad: the first tools, the first skill, the first night with the torch, a rest and the bag upgrade. It reads the state through one line appended to the served copy of `src/game.js` (read-only getters) and does not edit `src/` | No |
| `fixtures/fresh_start_path.json` | Its output: 19 recorded steps with position, clock, hearts, hunger, XP, level, points, skills, bag, tools, zombies, the open menu and focus, the tracker and the toast, plus the source hashes | No |
| `fixtures/pad_driver.cjs` | Shared Node 22 and Playwright driver for the browser 0.6 runs: serves the repository, appends the one read-only line to the served `src/game.js`, installs the synthetic standard pad, reads and records the state, and plans walks on a 16 px grid with the game's own `blocked` and height tests, keeping 190 px from predator homes outdoors | No |
| `fixtures/first_house_bridge.cjs` | Plays one fresh browser 0.6 game from an empty bag to the large forest house: gathering, the first house, the whole first night with the torch, rests, the furnace, the forest cave, iron bars and the upgrade, with the failure cases on the way. `FAST=1` skips the wait for nightfall (for trials only) | No |
| `fixtures/first_house_bridge.json` | Its output: 44 recorded steps, 9 failure cases, 31 yield records and 51 night samples, the source hashes and `fast: false` | No |
| `fixtures/full_bag_case.cjs` | The full-bag case: a new game saved by the game itself, with only the bag replaced by a full one (named as prepared state), then the drop, the refused pickup and craft, eating to free a slot, the pickup and the drop's expiry | No |
| `fixtures/full_bag_case.json` | Its output: the prepared bag and 9 cases with the message, the bag change, slots, drops and world age | No |
| `evidence/` | Seventeen 1280×720 screenshots: nine of the demo, three of browser 0.6 from the fresh-start run (`browser06_fresh_*.png`), four from the bridge (`browser06_bridge_*.png`) and one from the full-bag case (`browser06_full_bag.png`). `.gdignore` keeps Godot from importing them | No |
| `project.godot` | Demo project root, so the module is `res://house_rules.gd` | No |

`house_rules.gd` has no `class_name`, no preloads, no file access, no input reading and no clock of its own, and its source is plain ASCII (Estonian text is written as `\u` escapes). The caller calls `frame(w, dt, pad, now_ms)` once per frame and passes key events to `key_down` and `key_up`. Events go to `w.log` as strings (`save`, `sound:<id>`, `notify:<toast>`, `jump`, `openMain`, `changeTab`, `collect`, `alien` and `unmodeled:<what>` markers for things other items own). Nothing outside this folder references it.

## The 0.6 rule as copied

Line numbers are `src/game.js` unless `model.js` is named. `src/game.js` sha256 `99a1b7ae…46ad` and `src/model.js` sha256 `65bcd567…9938` are recorded in the golden file; both are the same at Codex's tip `8db54e0`.

### Targets and reach

- E or pad A outside a menu picks a target (`chooseTarget`, `:354`; `getTarget`, `:360-378`): the workbench under 46 px from (1027, 928), the prefab home's door under 55 px, the camp rest spot, a resource under 45 px, a person under 44 px, a building under 42 px, a fire or furnace under 48 px. Inside a room (`interiorTarget`, `:619-622`) room items count under 45 px and the way out at (192, 256) under 50 px.
- The house service is a row of the outdoor build menu, not a dialogue. It needs Simm outdoors and at most 65 px from Bronkings at (1120, 960) (`:248`).

### The workbench menus

- B or pad Y opens the build menu; E or A at the workbench opens the craft menu. The craft tab can also be opened away from the bench (the demo's F11 does what the tab bar does).
- The lists (`renderWorkbench`, `:272-281`): every recipe that is not a building, plus, outdoors, every building but the eight house parts (`floor`, `stoneFloor`, `wall`, `window`, `door`, `roof`, `ceiling`, `stairs`), or, indoors, only the 13 indoor ids (`:271`). Outdoors the build list adds the house service. Rows are sorted by `basicRecipeOrder` (`:223`), unknown ids last, ties in recipe order.
- Categories (`filterOptions`, `:227`): craft all, tools, supplies; build outdoors all, house, furniture, lighting; build indoors all, furniture, lighting, structure. A recipe's group (`recipeGroup`, `:226`): the service is house; a non-building is tools if it is gear or a plain tool, otherwise supplies; ids ending in Lamp are lighting; the eight house parts are structure; the rest is furniture.
- The location line (`:275`): at the bench "Meisterdamislaud lähedal"; away from it `TXT_BY_HAND` (hand crafting, tools need the bench); in the build menu "Telli maja Bronkingsilt või vali paigutamiseks sisustus."
- Focus on open, the focusable rows, the keys and the pad in a menu are GAME-005B's: Escape, B or Menu close; arrows, WASD, the D-pad or the stick past 0.40 move, with the 260 and 85 ms repeat; Enter, Space or A choose; PageUp and PageDown or LT and RT change the category.

### Crafting

- The block order (`recipeBlock`, `:247-255`), first reason wins: for the house service the open order ("Ehitus valmib päeval N"), level 3 ("Kodu on täielikult uuendatud."), the plot ("Maja platsil on ehitis. Vabasta plats enne tellimist."), the distance to Bronkings ("Vii materjalid Bronkingsile laagris.") and the materials; for anything else: owned ("Juba olemas"), a craft recipe that is not a hand recipe away from the bench ("Vajad meisterdamislauda."), a gear upgrade of the axe, pickaxe or bow without the base tool ("Meisterda esmalt põhitööriist."), water away from a shore ("Vee võtmiseks mine veekogu kaldale."), a station without fuel, and missing materials ("Puudu: …").
- Owned (`recipeOwned`, `:246`): the service at home level 3; gear once made; the bag at 40 slots; a tool once in `state.tools`.
- Costs (`costFor`, `:217`): each amount is max(1, ceil(amount × (1 − 0.1 × craft rank))). The house service keeps its full price.
- Choosing a recipe (`activateRecipe`, `:265-270`): a building starts build mode (finding 2 onwards); an item pays and adds the output all or nothing, and a full bag refuses it with "Seljakott on täis. Tee ruumi või kasuta hoiukasti." (`model.js:137-142`); gear sets the gear flag and raises the hearts by the change in max hearts (the charm: 5 to 6); the bag upgrade adds 5 slots (four upgrades take 20 to 40); a tool joins `state.tools`. Each craft gives 8 XP, plays the craft sound, saves, reopens the menu and shows "<name> valmis!". Materials come from the bag first, then from chests within 120 px.
- Water (`shorePoint`, `:421`): the first water point on rings of 20 to 70 px round Simm, 16 directions each; outdoors only.

### The house service

- The plan (`model.js:252`): level 1 Metsamaja for 25 wood, 15 stone and 6 fibre; level 2 Suur metsamaja for 45 wood, 12 slabs and 4 iron; level 3 Tähekodu for 60 wood, 20 slabs, 8 glass and 3 crystal; three days each. The service row offers the next plan, or the last one at level 3 (`:809`).
- The plot (`model.js:257-259`): the home stands at tile (24, 33); its plot is five tiles wide, from three rows above the door to one row below it. Any outdoor building on those tiles blocks an order.
- Ordering (`model.js:260`, `:265`): pays from the bag and chests, sets `readyDay` = day + 3, clears every camp resource in a 7 by 9 tile box round the plot for good (`clearHomeSpace`, `:810`), plays the build sound, saves, reopens the menu and shows "Bronkings alustas tööd. Valmis kolme päeva pärast."
- Completing (`completeHouse`, `model.js:261`; `finishHouseOrder`, `:811`): once the day is at least `readyDay`, the level goes up, the order is cleared, the build sound plays, "Sinu maja on valmis! Uks ootab laagrist edelas." shows and the game saves. This runs on every frame of play (`:508`), on entering the house (`:72`) and on resting (`:808`).

### The prefab home

- Walking is blocked inside the house's box (`prefabBlocked`, `model.js:263`): x strictly between (24 − 2) × 32 and (24 + 3) × 32, y strictly between (33 − 3) × 32 and (33 + 0.4) × 32.
- Entering (`enterHouse`, `:72`): on the first visit, if nothing is in the room yet, a bed at tile (3, 3) and a chest at (8, 3) appear; each floor below the top gets stairs at (9, 6). Simm stands at (192, 240); the way back out leads 42 px out of the door side, to (784, 1114) (`houseExitPoint`, `model.js:182`). The toast is "Sinu kodu. Puhka voodis või sisusta tuba." A due order completes, and the game saves.
- Floors (`:632-633`): E on the stairs goes up a floor when the room's 8 by 6 area (tiles 2 to 9 by 2 to 7) has a ceiling on every tile and stairs (`canAscend`, `model.js:170`), or in the prefab home while the floor is below level − 1. Simm then stands at (192, 224) and "KORRUS N" shows. Otherwise "Üles minekuks täida 8×6 ehitusala vahelagedega." E at the way out on an upper floor goes down one floor; on floor 1 it leaves the house (`leaveHouse`, `:73`).
- Room items carry the room id and the floor (`level`); only the items of Simm's room and floor count for targets and placement (`model.js:127-128`).

### Build mode and the cursor

- Choosing a building in the build menu closes the menu, sets the type, rotation "auto" and no cursor, and shows "Parem kang / ristnupud valivad ruudu. A paigaldab. B lõpetab." In pad mode the cursor appears at once.
- The build point (`buildPoint`, `:426`): in pad mode the centre of the cursor tile; otherwise 48 px along the aim. The cursor starts at the tile 48 px along the aim (`ensureBuildCursor`, `:424`).
- The cursor (`readPad`, `:566`; `moveBuildCursor`, `:425`): the D-pad is read up, down, left, right, in that order, then the right stick past 0.5 on its larger axis. A new direction moves at once, the same one again after 280 ms, then every 140 ms. In a room the cursor stays in tiles 2 to 9 by 2 to 7; outdoors in tiles 2 to 189 by 2 to 141. Moving the cursor, or the left stick past 0.18, sets pad mode; only a mouse move ends it (not in this slice).
- Placing: keyboard E, pad A or RT. Rotating (`rotateBuild`, `:423`): Q, Space or pad X, for a wall or a door only. Ending: Escape or pad B. B or pad Y opens the build menu again without ending build mode.

### Placement

`placement` (`:428-449`) gives the first reason a tile is refused, in this order:

1. No type chosen: "Vali ehitusosa."
2. In a cave: "Koopas ei saa ehitada."
3. The tile centre 145 px or more from Simm: `MSG_FAR` (too far, move closer).
4. In a room, a tile outside 2 to 9 by 2 to 7: "Väljaspool toa ehitusala."
5. In a room, a type that is not one of the 13 indoor ids: "See osa sobib ainult õue."
6. Outdoors, in this order: within 2 tiles of the world edge ("Väljaspool ehitusala."); on the home plot ("Jäta maja ehitusplats ja ukseesine vabaks."); on a player-built house's tiles ("Valmis maja on ees."); on water, or for the boat anywhere but sea water ("Siin on vesi.", "Paat vajab merevett."); within 75 px of the cave mouth, within 32 px of the workbench (inclusive) or under 30 px from a person ("Jäta käigutee vabaks."); under 25 px from a living tree, stone or other resource that is not forage, or a felled tree's stump ("Eemalda esmalt puu, känd või kivi.").
7. Something of the same layer on the tile: "See ruut on juba hõivatud." Layers: floors, roofs, ceilings, the desk and wall lamps, and everything else.
8. A roof, wall, door or window without a floor under it: "Paigalda esmalt põrand."
9. A wall, window, door, chest, table or bed whose body would hold Simm: `MSG_ON_SIMM` (Simm is in the way). Lamps, fires, furnaces, gardens, beacons and nests have no body and may go on Simm's tile.
10. Missing materials at the skill-adjusted cost: "Puudu: …".

### Placing

`place` (`:451-454`) pays from the bag and chests, adds the building (to `roomItems` with the room and floor when inside), stores a wall's, door's or window's rotation when it is not "auto", gives a fire or furnace 0 fuel and a chest an empty store. Outdoors, berries, herbs, branches, pebbles and sand under 25 px are removed and regrow 360 s later. The beacon sets `beaconBuilt`, plays the crystal sound and shows "Tähemajakas särab!". Each placement gives 5 XP, plays the build sound, saves and shows "<name> paigaldatud. Vali järgmine ruut."; build mode stays on.

### Rest, the clock, save and reload

- Resting (`sleepUntilMorning`, `:808`) at the camp rest spot or a bed: world age jumps to the next morning, the day goes up by 1, time 0, one night counted, full hearts; a due order completes first, and then the house toast replaces "HEA HOMMIK!" (finding 6).
- Play (`:491-524`): an open menu or the defeat stops the world; time, world age and the autosave timer grow by `dt`; the order check runs every frame; night starts at 300 s (zombies are logged as `unmodeled:night monsters`); dawn at 360 s gives 20 XP.
- The defeat (`:471-472`): at 1 s Simm is back at (992, 992) with full hearts, the next day, time 0, a save; at 2.7 s "Uus hommik. Kõik asjad on alles."
- Save (`:124`) writes the whole state with the room items, the order and the room Simm is in. The autosave runs past 10 s of play; a window blur saves. A reload (`:28-43`, `:91`, `:121`, `:125`) loads the last save, rebuilds the camp resources, clears round the people and the home and calls `start()`, which calls `spawnZombies` at night and shows "Tere tagasi, Simm!". Build mode, the cursor, the input mode, the categories and the remembered menu rows are page memory and start over.

## Measured in 0.6

The house service, from the recordings:

| Situation | Result | Scenario |
|---|---|---|
| Enter at Bronkings (50 px) with 30 wood, 15 stone, 6 fibre on day 1 | 25 wood, 15 stone and 6 fibre paid, order level 1 for day 4, yard tree 900 gone for good | `house_order_at_bronkings` |
| A second Enter | "Ehitus valmib päeval 4" | `house_order_at_bronkings` |
| A chest at tile (24, 32) | "Maja platsil on ehitis. Vabasta plats enne tellimist." | `house_order_plot_occupied` |
| 10 wood and 6 fibre | "Puudu: 15 Puit, 15 Kivi" | `house_order_missing` |
| Level 1 home | orders level 2 for 45 wood, 12 slabs and 4 iron | `house_upgrade_order` |
| Level 3 home | "Kodu on täielikult uuendatud." | `house_fully_upgraded` |
| Day 3 at 359.5 s, order for day 4 | at frame 30: build sound, house toast, save, dawn toast; day 4, level 1, 20 XP | `house_completes_at_midnight` |
| Rest at the camp on day 3 at 100 s | build sound, house toast, save, save, house toast; day 4, level 1 | `house_completes_on_rest` |
| E at the door of a level 1 home | inside at (192, 240) with one bed and one chest; out at (784, 1114); a second visit adds nothing | `prefab_enter_leave` |
| Level 3 home | stairs to floors 2 and 3; the way out goes down one floor at a time | `prefab_upper_floors` |
| Stairs built in a level 1 home (8 wood) | refused without ceilings; with 48 ceilings they lead up | `stairs_need_ceilings`, `stairs_with_ceilings` |

Across a rest and a reload (asked by Codex at `8db54e0`):

| Situation | Result | Scenario |
|---|---|---|
| Order for day 4; a blur saves on day 3 at 358.1 s; reload 15 frames later | back to 358.1 s with the order open; the reload calls `spawnZombies` (night) and shows the welcome toast | `order_arrives_after_reload` |
| The same, played on | the house arrives on the first frame of day 4 (frame 135, 15 frames later than without the reload) and is saved at once | `order_arrives_after_reload` |
| A reload after the arrival | day 4, level 1, no order | `order_arrives_after_reload` |
| Rest completes the order, then a reload | day 4, level 1, no order | `house_rest_then_reload` |
| Inside on floor 2 with a table at tile (6, 5); blur, reload | still inside on floor 2 at (192, 240), the table there | `room_floors_reload` |
| E at the way out, then a table placed at tile (6, 5) on floor 1 | the tile is free on floor 1; two tables at (6, 5), one per floor | `room_floors_reload` |
| A last reload | still on floor 1, both tables kept with their floors | `room_floors_reload` |
| Materials for two fires, E a third time | "Puudu: 5 Puit, 4 Kivi"; build mode stays on through the refusal and through B and Escape | `build_runs_out` |

Placement and its edges:

| Case | Result | Where |
|---|---|---|
| 11 probes, 23 build types on up to 121 tiles each | 6,325 answers, every reason text equal in Node and Godot | `test_probes_match_browser` |
| The 145 px reach | tiles on both sides of it in `open_ground`; a tile 160 px away refused | probes; `test_placement_rules` |
| Room area | columns 1 and 10 refused, 2 and 9 allowed | `room` probe |
| Simm's tile (37, 33) | chest, table, bed refused; lamps, fire, furnace, garden, beacon, nest allowed; wall, window, door need a floor first | `open_ground` probe |
| A garden over berry bush 502 | the bush is removed and regrows at world age 360.33 | `build_garden_berries` |
| A chest on the yard tree | "Eemalda esmalt puu, känd või kivi." | `build_refused_tree` |
| Pad cursor held right for 333 ms | moves at 0 and 280 ms | `build_chest_pad` |
| Cursor 5 tiles right of the first tile | too far | `build_too_far_pad` |

Crafting:

| Case | Result | Scenario |
|---|---|---|
| Pickaxe, torch, bow at the bench | each pays, joins the tools, 8 XP; Enter on an owned tool says "Juba olemas" | `craft_tools_keyboard` |
| The craft menu away from the bench | all 17 craft recipes listed, only the hand recipes ready | `craft_away_from_bench` |
| Water away from the pond, then by it | refused with the shore text; by the pond two bottles for no cost | `craft_away_from_bench`, `craft_water_shore` |
| Gear with the pad | iron axe and charm made (max hearts 5 to 6, hearts with it); the bone bow refused without the base bow | `craft_gear_pad` |
| Four bag upgrades | 20 to 40 slots, then "Juba olemas" | `craft_bag_upgrades` |
| Craft skill 2 | the bag costs 10 fibre and 2 herbs instead of 12 and 2 | `craft_skill_discount` |
| A full bag | the healing potion refused with the full-bag toast; plant fibre still made | `craft_full_bag` |
| The torch with wood in a chest | paid from the bag, then the chest | `craft_chest_materials` |

## What the recordings found in 0.6

These are facts about browser 0.6, reproduced by the module. They are not proposals. Findings 1 to 8 and 11 are recorded; 9 and 10 are from reading the source and a direct module test.

1. The build menus never offer floor, stone floor, wall, window, door or roof. Outdoors the list is the house service, fire, chest, garden, bed, table, furnace, the six lamps, boat, nest and beacon; indoors it is ceiling, stairs, fire, chest, bed, table, furnace and the six lamps (`:271`, `:274`). A new game cannot build its own house; entering a player-built house and opening its door matter only for saves that already hold those parts. This is why that part is split off as GAME-005D.
2. Rotation does nothing for any part the menus offer. Q, Space and pad X turn only a wall or a door (`:423`). In `build_fire_keyboard` Q at frame 120 and Space at frame 130, and in `build_chest_pad` X at frame 105, give no event and the rotation stays "auto".
3. A defeat does not end build mode (`:472`). In `defeat_in_build_mode` Simm is back at (992, 992) at frame 100 with the fire still chosen; the morning toast comes at frame 203, and E at frame 240 places a fire next to the camp return point.
4. Once the pad has been used, keyboard E places at the pad cursor, not 48 px ahead (`:426`). Only a mouse move ends pad mode. In `pad_mode_keyboard_place` the pad goes away, and E at frame 70 places a fire at the cursor tile (41, 33); after walking, E at frame 120 aims at the same tile and is refused as taken.
5. With D-pad right and down held together, only down moves (`:566` reads up, down, left, right in that order). In `build_interior_pad_clamp` the cursor goes from (6, 6) at frame 115 to (6, 7) at frame 130, to (7, 7) at frame 150 with right alone, and stops at (9, 7); RT places a desk lamp there at frame 260.
6. Resting on the ready day shows the house toast twice and saves twice, and the morning toast is not shown (`:808`). `house_completes_on_rest` frame 5: build sound, house toast, save, save, house toast.
7. An order completes on the first frame of the ready day wherever Simm is, before the dawn toast (`:508`). `house_completes_at_midnight` frame 30: build sound, house toast, save, dawn toast.
8. Anything already in the room at the first entry stops the free bed and chest (`:72` checks for any item of the room). `stairs_with_ceilings` ends with 48 ceilings and the stairs, and no bed or chest. An empty room gets one bed and one chest, also after a second visit.
9. The fire, furnace, craft and build branches of `openModal` from `:311` to `:335` are never reached, because `:289` hands those four menus to `renderWorkbench` first. Their notes (the old build help with mouse and Q, the hand-crafting note) are never shown. Source reading only.
10. The house service ignores the craft skill (`costFor`, `:217`, returns the service's own cost). At craft 3 the first house still costs 25 wood, 15 stone and 6 fibre (direct module test in `test_direct_edges`; no recording has the skill at Bronkings).
11. A fire and a furnace can be built indoors: both are among the 13 indoor ids (`:271`), and the `room` probe accepts them. Codex reported at `8db54e0` that PC room furniture excludes both. In 0.6 a fire indoors also burns no fuel over time (GAME-005B, finding 6).

## PC differences reported by Codex

Codex has not reported PC results for this item. At `8db54e0`, in the GAME-005B review, Codex reported that PC room furniture currently excludes both the fire and the furnace, so interior fuel could not be checked on the PC. In 0.6 both are offered indoors (finding 11). The rest of that review is quoted in the GAME-005B section of `gameplay/COVERAGE.md`.

## Contract for the PC

The PC passes this item when, from the same start, it gives the same results as the measured tables and the findings above, or Codex records a deliberate change for a finding. In particular:

- the three house plans, their costs and three days; the plot and its five-by-five tiles; the order's block order and texts; the clearing round the plot; completion on the first frame of the ready day, on entering and on resting;
- the prefab home: the free bed and chest only for an empty room, stairs per floor, the arrival and exit points, the way out going down one floor at a time, the ceiling rule for built stairs;
- the room and floor kept through a save and a reload, and room items that belong to one room and one floor;
- the build lists indoors and outdoors, the categories and the sort order;
- build mode: the build point, the cursor and its 280 and 140 ms repeat, the 0.5 stick, the clamp, the place, rotate and end inputs, build mode through a menu and a defeat and not through a reload;
- the placement order and texts, the 145 px reach, the layers, the bodies on Simm's tile, the forage removed under a placement, 5 XP;
- crafting: the block order, the cost formula, the full-bag refusal, the bag upgrade to 40, gear and the charm's heart, the shore rule for water, 8 XP.

## The golden file

`fixtures/browser_house.mjs` reads `src/game.js` and copies 77 functions, the keydown and keyup handlers and 17 statements out of it as text, each found by its start and checked to appear exactly once. The functions are GAME-005B's 67 (the GAME-005 set and the menus and production) plus `rotateBuild`, `ensureBuildCursor`, `moveBuildCursor`, `buildPoint`, `placement`, `place`, `enterHouse`, `leaveHouse`, `blocked` and `clearNPCSpace`. The statements are the menu constants (`:221-225`, `:271`, `:51-53`), the blur handler, the frame's update call, the bats built on load, the six camp resources (`:91`), the clearing after a load (`:121`) and the load merge. It imports the real `src/model.js` and binds 53 of its exports, among them the names, recipes, house plans and people, `homeState`, `orderHouse`, `completeHouse`, `prefabHouse`, `prefabBlocked`, `houseExitPoint`, `homePlotTile`, `homePlotOccupied`, `findHouses`, `canAscend`, `sceneBuildings`, `solidBuildingAt`, `forageDefs`, `heightAt`, `craftItem`, `payNearby`, `availableInventory`, `nearbyChests`, `addItem`, `usedSlots`, `gainXP`, `advanceTime` and `freshState`. The line and sha256 of each copied piece are in the output.

Stand-ins: a small page model parses the HTML strings the menus write and answers the selectors they use, and puts every button of a menu in one column in page order (the real layout is CSS); one element id, `startOverlay`, is looked up but never on the page, and the output lists it. Item icons and menu art are empty. The terrain is the world edge, one pond, the desert oasis, the sea east of `WORLD.seaX` and a 10 by 7 tile cave room, plus one extra tree in the house plot's yard (id 900) in place of the generated forest. `isSheltered` and `canStep` are stand-ins; sound, toasts, `refresh` and the HUD are logged or skipped; `regrowResources` and `tickRainbow` do nothing; `localStorage` is an in-memory string. `spawnZombies` runs as copied and is also logged as `unmodeled:night monsters`. The `hurt` event sets the hearts to 0 as a hit would, `open` calls `openModal` as the tab bar would, and the reload repeats the load steps of `:28-43`, `:91` and `:121` and `start()`. Each scenario runs at a fixed `dt` of 1/fps; inputs listed for a frame arrive before that frame's pad read and update. A frame is recorded every few frames, on the last frame, and on any frame with an event; numbers are rounded to 9 decimals.

Rerun from the repository root:

```bash
python3 gameplay/GAME-005C/fixtures/make_scenarios.py
```

```bash
node gameplay/GAME-005C/fixtures/browser_house.mjs
```

Two runs gave the same file, sha256 `30c14e23cfe774ccf61ee554213b25b69a1e8c44e69cbe92d1ca16f09063ca2a`, 1,281,556 bytes. The scenario file is sha256 `81481678c85be8f3c22f01e7cfb47f130182815e393af0b151ccbb211962cb85`, 87,652 bytes.

## Run the demo

Open `gameplay/GAME-005C/` in Godot 4.6 or later and run. Controls:

- Browser 0.6 keys: WASD or arrows move; E acts, or places in build mode; B opens the build menu; Q or Space rotates (walls and doors only); Escape ends build mode. In a menu: arrows or WASD move the focus, Enter or Space chooses, PageUp and PageDown change the category, Escape closes.
- Browser 0.6 pad: left stick moves; A acts; Y opens the build menu. In build mode: D-pad or right stick moves the tile, A or RT places, X rotates, B ends. In a menu: D-pad or stick moves the focus, A chooses, LT and RT change the category, B closes.
- Demo only: F1 to F4 and F6 to F8 load a preset; F5 saves to memory; F9 loads from memory (the reload); F10 sets the hearts to 0 (a defeat); F11 opens the craft tab as the tab bar would; F12 plays 60 s at once.

The HUD shows the day, time, hearts, XP, level, the home level and the order, build mode with its type, input mode and cursor tile, "PAUSED BY THE MENU", the bag with its slots, tools, gear, the pad's buttons and the last events. English stands beside each Estonian toast. The menu panel shows up to 9 rows round the focus, with "N more above" and "N more below".

Walkthrough:

1. F1 (camp bench). E opens the craft menu. Arrows and Enter craft tools; each pays, gives 8 XP and reopens the menu; Enter on an owned tool says "Juba olemas". PageDown changes the category.
2. F2 (at Bronkings, 50 px away). B opens the build menu; the house service row orders the first house for 25 wood, 15 stone and 6 fibre, ready on day 4. Enter again shows the ready day.
3. F3 (order due tonight, at the camp rest spot). Wait about 5 s: the house toast, then dawn. Or E at once: the rest completes it and the house toast shows twice (finding 6).
4. F4 (home level 3, at the door). E enters; walk right to the stairs, E: floor 2, again floor 3; E at the way out goes down a floor; on floor 1 it leaves.
5. F6 (open ground east of the camp). B, choose the fire, E places it 48 px ahead; E again: the tile is taken. With the pad: Y, A on the chest, the D-pad moves the tile, A places, X does nothing, B ends.
6. F7 (inside the level 1 home). B: the indoor list starts with the ceiling. Place a table or a lamp with E or the pad cursor; the cursor stops at column 9 and row 7.
7. F8 (gear at the bench). E, then the tools category: the iron axe and the charm (5 to 6 hearts).
8. F10 in build mode: the defeat; build mode is still on after the morning (finding 3). F5, play a little, F9: back to the save, build mode ended.

Screenshots in `evidence/` were rendered with OpenGL under a virtual X display on Linux: the craft menu at the bench, the house service at Bronkings, the order placed, the house done at midnight, inside the level 3 home, build mode with the fire preview, the fire placed and the tile taken, the indoor build list, and the tools category with gear.

## Tests

From `gameplay/GAME-005C/`:

```bash
godot --headless --path . --import
```

```bash
godot --headless --path . --script res://tests/run_tests.gd
```

Result on Linux headless Godot 4.7.2: 24 tests, 1,808 checks, 0 failed, exit 0. A GDScript runtime error counts as a failed test: every test returns `true` as its last line.

| Test | What it checks |
|---|---|
| `test_golden_present`, `test_tables_match_browser` | The golden file belongs to this scenario file and names the copied functions; the item names, the 48 recipes, the house plans and the people equal what the recorder read from `src/model.js` |
| `test_replay_all_scenarios` | All 38 scenarios through `house_rules.gd`: the same recorded frames, every field of every frame within 1e-6 (position, pause, defeat, hearts, day, time, world age, XP, level, the bag, tools, gear, the home and its order, buildings, room items, the room and floor, build type, rotation, cursor and input mode, resources, the open menu with its rows, focus and category, and the events) |
| `test_probes_match_browser` | All 11 probes: 6,325 placement answers |
| `test_finding_build_menus_list_no_house_parts`, `test_finding_rotation_does_nothing`, `test_finding_defeat_keeps_build_mode`, `test_finding_keyboard_e_uses_pad_cursor`, `test_finding_dpad_reads_down_before_right`, `test_finding_rest_shows_house_toast_twice`, `test_finding_order_completes_on_first_frame_of_day`, `test_finding_room_items_stop_bed_and_chest` | Findings 1 to 8 on the recorded frames |
| `test_build_mode_survives_menu_ends_on_reload`, `test_across_rest_and_reload` | Build mode through a menu and a reload; the order, the room, the floors and running out of materials across a rest and a reload |
| `test_house_service_orders`, `test_house_entry_and_floors`, `test_placement_rules`, `test_workbench_crafting` | The measured tables above |
| `test_direct_edges` | Module calls no recording reaches: the prefab box edges, the exit point, the service cost with craft 3, `orderHouse` on an occupied plot, level 3, `completeHouse` timing, a second order, key repeats, the pick reason, wall rotation, cursor clamps, `canAscend`, menus other slices own, the defeat, a category change, max hearts with the charm, a full bag |
| `test_state_is_in_memory_only` | No file, clock, OS, engine, scene tree or input access in the module; plain ASCII; `save` writes a string into the world; two worlds share nothing |
| `test_scene_routes_match_browser` | All 38 scenarios driven through the demo as Godot `InputEventKey`, `InputEventJoypadButton` and `InputEventJoypadMotion` events, the focus-out notification, F9 for the reload, F10 for the hit and F11 for the craft tab: 1,538 recorded frames compared field by field |
| `test_scene_keyboard_route`, `test_scene_pad_route`, `test_scene_presets_and_demo_keys` | The keys and pad buttons above, a key echo, a pad that goes away, the seven presets and their targets, F5, F9, F10, F11, F12, the English toasts, and no long dash in the demo text |

Mutation check: deliberate one-line changes to `house_rules.gd` and `demo/house_demo.gd` (the build, aim, Bronkings and bench reach, the tree gap, the path distances to the bench and to people, the XP for placing and for crafting, regrowth, the cursor repeat timings and stick threshold, the prefab box edges, the order rules (the yard tree, a bed per visit, stairs on the top floor, the per-frame house check, the toast after a rest, the day the house completes, the plot check, payment, the two-day wait, the service cost), the lamp layers, the chest's body, the floor rule for walls, the placement order, rotation, the room cursor, the D-pad order, keyboard E, what a defeat, a reload and a menu do to build mode, the beacon toast, the save after placing, berries as forage, stairs and ceilings, the way out and its distance from the door, the room spawn, key repeats, the menu in a defeat, the clock, the level step, the charm, and ten changes to the demo's key and pad handling). In the first round, against 34 scenarios, 54 of 59 failed. Five passed. Two cannot be observed: the browser draws a path within 32 px of the bench point (1027, 928) and within 30 px of a person (`game.js:442`), and every tile centre is 20.6, 24.8 or at least 47.8 px from the bench point and 22.6 or at least 50.6 px from a person, so 34 and 32 give the same answer at every tile. Two more could not be observed and were replaced: giving the fire a body changed nothing because `building_bounds` gives a fire no body, so it became taking the chest's body away; checking the plot before the world edge changed nothing because the plot never touches the edge, so it became checking the tree before the path. The fifth, skipping the plot check inside `order_house`, is reached only by a direct call, because the workbench checks the plot first (`game.js:248`); a direct check was added to `test_direct_edges`. Those three then failed with 2, 6 and 2 failed checks. In the second round, against the 38 scenarios here, 57 of 59 failed, each with 1 to 40 failed checks; the two that passed are the two path distances above.

## Not in this package

- Player-built houses, proposed as GAME-005D: entering a house built from floors, walls, a door and roofs (`findHouses`), opening and closing its door, the walls' bodies and orientation, rotating walls and doors, and the floor rule for roofs, walls, doors and windows. `find_houses`, `wall_orientation` and `building_bounds` are in the module because placement and walking ask them, and the probes reach the floor rule, but no recording enters such a house or opens its door. No 0.6 menu offers the parts (finding 1).
- The chest's own menu, the garden menu and the fire and furnace beyond what the workbench draws (GAME-005B); talking to Bronkings (GAME-002); gathering and resource regrowth timing; zombies at night (GAME-005); eating.
- The pointer: the mouse build point, pointer-only buttons and leaving pad mode; the camera turn (0 here); height (every place used is within 12 tiles of the camp, where `heightAt` is 0); the HUD, sound, icons and the menus' real layout.

## Possible changes (not 0.6, not built)

Each would change the rule copied above and needs a decision by Codex and the user. None is in the module.

1. Offer the house parts in the outdoor build menu again, or drop player-built houses (finding 1).
2. Hide the rotate input when the chosen part cannot turn (finding 2).
3. End build mode on a defeat (finding 3).
4. Let keyboard E place at the aim point again after a key press (finding 4).
5. Move the cursor diagonally, or by the last pressed direction, when two D-pad directions are held (finding 5).
6. Show the house toast once and save once when a rest completes the order, or show the morning toast after it (finding 6).
7. Furnish the first visit even when the room already has items, or say why no bed appears (finding 8).
8. Remove the unreachable menu branches (finding 9).
9. Let the craft skill lower the house price, or say in the menu that it does not (finding 10).
10. Decide for the PC whether a fire and a furnace may stand indoors, and if so whether they burn fuel there (finding 11).

## Limitations and questions for Codex

- Only Linux headless Godot 4.7.2 was run, plus the nine demo screenshots under a virtual X display and the fresh-start run in headless Chromium. No Windows run, no PC build, no physical controller and no family play. The controller routes are synthetic Godot joypad events.
- The terrain is the recorder's stand-in, not the generated 0.6 map: no forest beyond the camp resources and one yard tree.
- The menu layout is the recorder's one-column stand-in. Left and right in a menu move by page order here; Codex reported that the PC's two-column navigation needs its own coverage.
- No pointer: after the pad is used, input stays in pad mode for the rest of a recording (finding 4 depends on this and is what 0.6 does without a mouse).
- Each slice's golden starts from a prepared state. The fresh-start run in `fixtures/fresh_start_path.json` plays browser 0.6 from a new game through the first night and the bag upgrade, but it is not replayed by `house_rules.gd`, and no recording runs a fresh game to the first house; the player paths in `gameplay/COVERAGE.md` name which recording covers each step.
- Questions: Does the PC keep build mode through a defeat? Does the PC furnish the first visit when the room already has items? Does a PC order complete at midnight wherever Simm is, and does a rest show the house toast twice? Does the PC offer floors, walls, doors, windows and roofs anywhere? Does the PC keep the room and floor through a checkpoint reload?

## Rollback

Delete `gameplay/GAME-005C/` and the GAME-005C section of `gameplay/COVERAGE.md`. Nothing else references this folder.
