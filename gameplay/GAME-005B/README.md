# GAME-005B: production and farming (browser 0.6 fire, furnace, fuel, garden beds and the clocks)

This is an isolated, playable Godot 4 slice that runs browser 0.6 production and farming: the garden bed (plant, grow, harvest), the campfire and the furnace (wood as fuel, cooking and smelting, materials from the bag and from chests nearby), the menus that drive them with keyboard and controller, and what each clock does to crops and fuel during active play, with a menu open, when Simm rests until morning, at dawn, through a defeat, and across a save and reload. One portable module, a golden file recorded by running the browser's own code, a placeholder demo with keyboard and pad, and headless tests come with it. Written by Fable (Claude production session). The hourly check took GAME-005B from the `AFTER_ART.md` queue (the rest of line 5) at 14:06 UTC on 19 Dec after Codex confirmed it at `b37fc89`.

Codex asked at `b37fc89` to start with production and farming and to cover elapsed versus active time at rest, dawn, defeat and reload, an interrupted harvest and a full inventory, including an actual controller route. Findings 1 to 6 answer the clock cases, findings 7 to 10 the harvest and full-bag cases, and the controller routes are `pad_garden_route`, `cook_pad_route`, `furnace_skills` and `menu_repeat_timing`, each also driven through the demo as Godot joypad events. No physical controller was used.

The module copies browser 0.6 and nothing else, including the behaviour listed under findings. The demo is placeholder art: flat colours, a square for the bed, circles for the stations and Simm, rings for each reach, and a dark menu panel drawn from the module's own view of the menu. Possible changes are listed in their own section and are not built.

## Files

| Path | Role | Ships to the PC? |
|---|---|---|
| `production_rules.gd` | The production and farming rule. Static functions over one world Dictionary: the bag (`add_item`, `used_slots`, `nearby_chests`, `available_inventory`, `pay_nearby`, `cost_for`, `craft_item`), the garden (`plant_crop`, `crop_progress`, `harvest_crop`, `garden_description`), the stations (`near_station`, `recipe_block`, `activate_recipe`, `add_fuel`, `burn_fuel`), the clock (`advance_time`, `rest_until_morning`, the defeat, `save`, `blur`, `reload_page`), interaction (`get_target`, `interact`), the menus (`open_menu`, `focus_menu`, `move_menu`, `activate_menu`, `change_filter`, `close_menu`), input (`key_down`, `key_up`, `read_pad`), the per-frame `frame`, and `view` and `menu_info`, which describe the open menu row by row | Yes, as the reference rule |
| `fixtures/make_scenarios.py` | Writes `production_scenarios.json`: 25 scripted cases (start state, inputs by frame, frame rate), 36,120 frames in all | No |
| `fixtures/browser_production.mjs` | Node 22 script that copies 67 functions, the keydown and keyup handlers and 15 statements out of `src/game.js` as text, imports `src/model.js`, and runs every scenario frame by frame | No |
| `fixtures/browser_production.json` | Its output: 1,046 recorded frames, the item names, the 8 cook and smelt recipes and the 5 crops as `src/model.js` has them, and the sha256 of the two browser files and of each copied piece | No |
| `fixtures/scenario_runner.gd` | Replays a scenario with `production_rules.gd` and records frames in the same shape | No |
| `demo/production_demo.tscn`, `demo/production_demo.gd` | DEMO ONLY. Placeholder scene: Godot keys and joypad turned into browser key codes and the standard pad layout, seven presets, an in-memory save | No |
| `demo/demo_text.gd` | DEMO ONLY. English beside the Estonian toasts, preset names, help lines | No |
| `tests/run_tests.gd` | Headless tests | No |
| `evidence/` | Nine 1280×720 screenshots. `.gdignore` keeps Godot from importing them | No |
| `project.godot` | Demo project root, so the module is `res://production_rules.gd` | No |

`production_rules.gd` has no `class_name`, no preloads, no file access, no input reading and no clock of its own, and its source is plain ASCII (Estonian text is written as `\u` escapes). The caller calls `frame(w, dt, pad, now_ms)` once per frame and passes key events to `key_down` and `key_up`. Events go to `w.log` as strings (`save`, `sound:<id>`, `notify:<toast>`, `jump`, `changeTab` and a few `unmodeled:<what>` markers for things other items own). Nothing outside this folder references it.

## The 0.6 rule as copied

Line numbers are `src/game.js` unless `model.js` is named. The browser source read is the tip of `codex/simm-art-handoff` (`b37fc89`); `src/game.js` sha256 `99a1b7ae…46ad` and `src/model.js` sha256 `65bcd567…9938` are recorded in the golden file. Both files are unchanged since `90eeba8`.

### Reach and targets

- E or pad A outside a menu picks a target (`:360`, `:369`, `:374`): a garden bed within 42 px of its centre, a fire or furnace within 48 px, the camp rest spot within 35 px of base + (−55, 6). All edges are strict (under 42, under 48). Inside a room (`:621`) a fire, furnace or bed counts within 45 px. With no target, E is a jump.
- Stations count only outdoors and in the room (and floor) they stand in; in a cave nothing counts (`nearStation`, `:219`).

### The garden

- Five crops (`model.js:143`), in menu order: carrot 180 s, yield 3; potato 240 s, yield 4; berries 210 s, yield 3; herbs 180 s, yield 3; magic flowers 300 s, yield 2. Seeds are free and there is no watering.
- `plantCrop` (`model.js:144`) stores the crop and `planted` = world age. `cropProgress` (`model.js:145`) is (world age − planted) / duration, capped at 1. Crops grow on world age only; the day clock plays no part.
- The bed's line (`gardenDescription`, `:580`): "Võrsed" under 0.33, "Kasvab" under 0.66, "Valmimas" under 1, "Saagiküps" at 1, with the percentage and, before ripe, "Saagini ~N min" where N is the remaining seconds / 60 rounded up.
- An empty bed's menu (`:602`) lists the five crops as "Name · D s · saak Y"; A or Enter plants, saves and reopens the menu. A planted bed's menu (`:601`) shows the line, a progress bar and "Korista saak", disabled until ripe, with the note "Kasv jätkub mängu ajal. Sulge menüü ja tule hiljem tagasi." while it grows.
- `harvestCrop` (`model.js:146`) adds the whole yield or nothing: if the yield needs a bag slot the bag does not have, the harvest is refused, the crop stays and the toast "Seljakott on täis. Tee ruumi või kasuta hoiukasti." shows. A harvest that fits clears the bed, gives 10 XP, counts one harvest, saves and reopens the menu on the crop list.

### The fire and the furnace

- The menu (`renderWorkbench`, `:272-281`) has three categories, all, tools and supplies (`:227`); every cook and smelt recipe is a supply. The fire lists roast, baked potato, stew and cooked fish; the furnace lists iron, copper, slab and glass (`model.js:27-34`, source order).
- Above the list is the fuel button "Lisa 1 puit · Kütust: N s" (`:277`), N = fuel rounded up. It is disabled when no wood is in the bag or a chest nearby. Pressed, it pays 1 wood and adds 120 s (240 s at the furnace and fire alike with the smelter skill), saves and reopens the menu.
- A recipe is blocked (`recipeBlock`, `:247-255`) first when the station has no fuel above 0 ("Lisa jaama kütust."), then when materials are missing ("Puudu: 1 Porgand, 1 Maitsetaim, 1 Joogivesi", in cost order, with the amount still needed).
- A recipe that is not blocked cooks or smelts (`activateRecipe`, `:265-270`): materials are paid from the bag first, then from chests within 120 px (`model.js:129-142`, the 120 is inclusive); the output goes to the bag; the station loses 5 s of fuel, never below 0; Simm gets 8 XP; the craft sound plays, the game saves, the menu reopens and the toast "<name> valmis!" shows. If the output does not fit in the bag, the bag and the chests are put back as they were, no fuel or XP is spent, and the full-bag toast shows.
- Costs (`costFor`, `:217`): each amount is max(1, ceil(amount × (1 − 0.1 × craft rank))). With the mason skill a slab smelt makes 2 slabs.
- Fuel burns 1 s per second of active play, only for stations in `state.buildings` (`:518`). Stations inside a room are in `state.roomItems` and never burn.
- The recipe detail (`showRecipeDetail`, `:257-259`) shows the description, each material with "Kotis: N · Kastis: N" and "have / need", the block reason or "Valmis meisterdamiseks", and "Kotis: N" for the output.

### Menus, focus and input

- Opening a menu (`openModal`, `:283-339`) pauses the game and clears held keys. It does nothing during the defeat. Focus goes to the row the menu had last time, if it had one; else to the first recipe that is ready; else to the first focusable row.
- Focusable rows (`cacheMenu`, `:160-161`): recipe rows always, other buttons only when enabled. The disabled fuel button and the disabled harvest button cannot be focused. With nothing focusable, the close button has the focus, and A or Enter closes the menu (`activateMenu`, `:189`).
- Keys in a menu (`:529`): Escape closes; arrows and WASD move; Enter and Space choose; PageUp and PageDown change the category. E does nothing in a menu.
- Pad in a menu (`readPad`, `:550-562`): B or Menu closes; D-pad, or the left stick past 0.40, moves; A chooses; LT and RT change the category at the fire and furnace; LB and RB change the main tab (logged here as `changeTab`, the tabs are not in this slice). A held direction moves at once, again after 260 ms, then every 85 ms.
- Outside a menu the left stick walks at 105 px a second past a dead zone of 0.18.

### The clocks, save and reload

- Active play (`:491-522`): time, world age and the autosave timer grow by `dt`; outdoor fuel burns. Any open menu or the defeat overlay stops the whole update (`:493`, `:882`).
- Dawn: at 360 s the time wraps to 0, the day goes up by 1, a night is counted, 20 XP and the toast "Algab uus päev! Elasid öö üle." Crops and fuel carry on.
- Resting until morning (`sleepUntilMorning`, `:808`): world age moves forward by 360 − time, the day goes up by 1, time 0, a night counted, the game saves. Fuel is not touched.
- The defeat (`updateDeath`, `:472`): at 1 s Simm is back at camp with full hearts, the day goes up by 1, time 0, the game saves; world age is not moved. At 2.7 s the overlay ends and "Uus hommik. Kõik asjad on alles." shows.
- Save (`:124`) writes the whole state: beds, crops, `planted`, fuel, world age, bag and chests. The autosave runs on the frame its timer passes 10 s (`> 10`, `:522`); window blur, a hidden page and page hide save (`:535`); planting, harvesting, cooking and adding fuel save. A reload (`:31-43`, `:125`) loads the last save. No wall clock is read, so time away from the game counts for nothing.

## Measured in 0.6

What each clock does to a growing carrot and a burning outdoor fire, from the recordings:

| Situation | World age (crop clock) | Outdoor fuel | Room fuel | Day and time | Scenario |
|---|---|---|---|---|---|
| Active play, 1 s | +1 s | −1 s | unchanged | time +1 s | `dawn_in_play`, `interior_fire` |
| Garden menu open for 30 s | unchanged | unchanged | unchanged | unchanged | `menu_open_freezes` |
| Rest at the camp spot at 100 s | +260 s, the carrot goes from 28% to ripe | unchanged | unchanged | day +1, time 0, one night | `rest_jumps_crops_not_fuel` |
| Dawn during play at 360 s | carries on | carries on | unchanged | day +1, time 0, one night, +20 XP | `dawn_in_play` |
| Defeat at 200 s (2.7 s overlay) | unchanged, also at the morning | unchanged | unchanged | day +1 and time 0 at 1 s | `defeat_freezes` |
| Reload 4.7 s after the last autosave | back to the save | back to the save | back to the save | back to the save | `reload_last_save` |
| Window blur, then reload | nothing lost | nothing lost | nothing lost | nothing lost | `reload_last_save` |

Reach and radius edges, each recorded on both sides:

| Edge | Refused at | Accepted at | Scenario |
|---|---|---|---|
| Garden bed | 42 px | 40.25 px (one frame of walking) | `garden_reach_edge` |
| Fire | 48 px | 46.25 px | `fire_reach_edge` |
| Chest for materials | 121.75 px | 120 px | `chest_radius_edge` |
| Menu stick | 0.399 | 0.401 | `menu_repeat_timing` |
| Autosave | the 640th frame at 64 fps (timer 10.000 s) | the 641st frame (timer 10.016 s) | `autosave_edge` |

Menu repeat at 1,000 frames a second (`menu_repeat_timing`, a frame recorded every 10 ms): D-pad down pressed at 20 ms moves at 20 ms, then at 280, 365 and 450 ms, and stops at the last crop.

## What the recordings found in 0.6

These are facts about browser 0.6, reproduced by the module. They are not proposals.

1. An open menu stops the world. With the garden menu open for 30 s, the carrot's progress and the fire's fuel do not change (`:493`, `:882`). Browsing recipes costs no fuel and grows no crops.
2. Resting until morning grows crops but burns no fuel. Resting at 100 s moves world age 260 s, so the carrot jumps from 28% to ripe; the outdoor fire keeps its 200 s (`:808`).
3. Dawn during play changes the day only. Crops and fuel carry on across 360 s as across any other second; 20 XP and the dawn toast come with it (`:508`).
4. A defeat keeps world age. The overlay freezes both clocks for 2.7 s, and the morning after it turns the day and the time but not world age, so crops gain nothing for the skipped night (`:472`). Resting gives the crops the skipped time; a defeat does not.
5. A reload returns to the last save and counts nothing in between. The autosave runs every 10 s of active play, so up to 10 s of play can be lost; in the recording a reload 4.7 s after the autosave put the carrot and the fire back to that save. Time with a menu open does not advance the autosave timer. A window blur saves, so a reload right after it loses nothing.
6. Fires and furnaces inside a room never burn fuel over time (`:518` burns only `state.buildings`). After 20 s the room fire still had 50 s and the outdoor fire 30 s. Cooking on a room fire still costs 5 s.
7. An interrupted harvest loses nothing. Opening a ripe bed and closing it with B or Menu, walking away and back, leaves the crop ripe; ripe crops never spoil (`cropProgress` caps at 1). The harvest later gives the full yield.
8. A harvest that does not fit is refused whole (`model.js:146`). With 19 stacks of stone and 19 carrots, a ripe carrot (yield 3) needs a new stack and is refused; the crop stays ripe and the menu stays open. With 17 carrots the 3 fill the last stack to 20 and the harvest is taken.
9. After a harvest the menu reopens on the crop list with carrot focused (`:601-602`), so a second A right after the harvest plants a carrot.
10. A full bag at the fire puts everything back (`model.js:137-142`): the meat paid from the bag or from a chest is returned, no fuel is spent and no XP is given.
11. On an unripe bed nothing can be focused, so the close button has the focus, and A or Enter closes the menu (`:161`, `:164`, `:189`).
12. The tools category replaces the whole list with "Selles kategoorias pole retsepte.", the fuel button included (`:279`). In that category fuel cannot be added and A closes the menu.
13. Any fuel above 0 lets a recipe run, and the 5 s cost stops at 0 (`:253`, `:268`). A fire at 3 s cooks one roast and goes to 0.
14. E does nothing inside a menu (`:529`). The keyboard chooses with Enter or Space.
15. The disabled fuel button cannot be focused. A furnace with 1 iron ore and no wood opens with the focus on iron, and A shows the toast "Puudu: 1 Rauamaak".
16. Materials come from the bag first, then from chests within 120 px, the 120 included (`model.js:129-131`).
17. The recipe detail at the fire and the furnace shows the default description "Valmista see laagri meisterdamislaual." (make it at the camp workbench), and the furnace menu's location line says "Kütus ja toiduvalmistamine" (fuel and cooking), as the fire's does (`:262-264`, `:275`).

## PC differences reported by Codex

Codex has not reported PC results for production and farming. The PC column in COVERAGE stays unknown for this item.

## Contract for the PC

The PC passes this item when, from the same start, it gives the same results as the measured tables and the findings above, or Codex records a deliberate change for a finding. In particular:

- the five crops, their durations and yields; growth on world age; the stage words and the minutes left;
- planting, the all-or-nothing harvest, 10 XP, the menu reopening on the crop list;
- the fuel button: 1 wood, 120 s, 240 s with the smelter skill, disabled without wood;
- the block order (fuel, then materials) and the "Puudu:" text; 5 s of fuel and 8 XP a cook, clamped at 0; the bag before chests; the 120 px chest radius; the full-bag rollback; the craft and mason skills;
- outdoor stations burn in active play only; room stations never burn;
- what a menu, a rest, dawn, a defeat, a blur and a reload do to world age, fuel, the day and the time;
- the reach edges (42, 48, 45 and 35 px), focus on open, focusable rows, the keys and pad buttons in a menu, the 0.40 stick and the 260 and 85 ms repeat.

## The golden file

`fixtures/browser_production.mjs` reads `src/game.js` and copies 67 functions, the keydown and keyup handlers and 15 statements out of it as text, each found by its start and checked to appear exactly once. The functions are the GAME-005 set (`rand`, `isOutside`, `save`, `selectTool`, `cycleTool`, `closeModal`, `respawnWildlife`, `showPickup`, `addOrDrop`, `beginAction`, `endAction`, `attack`, `dropLoot`, `hitEntity`, `damagePlayer`, `beginDeath`, `updateDeath`, `spawnZombies`, `slowed`, `moveEnemy`, `scaredByFire`, `moveAlienScene`, `updateAlien`, `updateArrows`, `update`, `readPad`, `updatePredator`, `start`, `eat`, `sleepUntilMorning`, `finishHouseOrder`, `clearHomeSpace`, `lakeWaterNear`) plus the menus and production: `openModal`, `drawTabs`, `renderWorkbench`, `recipeBlock`, `recipeOwned`, `activateRecipe`, `showRecipeDetail`, `recipeDescription`, `inventoryPanel`, `recipeGroup`, `filterOptions`, `filterLabel`, `changeRecipeFilter`, `cacheMenu`, `focusMenu`, `moveMenu`, `activateMenu`, `updateMenuDetail`, `costFor`, `nearStation`, `nearFire`, `nearBench`, `canPayLocal`, `missingMaterials`, `gardenDescription`, `extraMenu`, `getTarget`, `chooseTarget`, `interiorTarget`, `interact`, `extraInteract`, `worldItems`, `houseServiceRecipe`, `shorePoint`. The statements are the menu constants (`:221-225`, `:271`, `:51-53`), the blur handler, the frame's update call, the bats built on load and the load merge. It imports the real `src/model.js`: the names, recipes and crops, `craftItem`, `payNearby`, `availableInventory`, `nearbyChests`, `addItem`, `usedSlots`, `plantCrop`, `cropProgress`, `harvestCrop`, `gainXP`, `advanceTime` and `freshState`. The line and sha256 of each copied piece are in the output.

Stand-ins: a small page model parses the HTML strings the menus write and answers the selectors they use, and puts every button of a menu in one column in page order (the real layout is CSS); two element ids, `recipeList` and `startOverlay`, are looked up but never on the page, and the output lists them. Item icons and menu art are empty. The terrain is the world edge, one pond and the desert oasis as in GAME-005, plus a 10 by 7 tile room. `isSheltered` and `canStep` are stand-ins; sound, toasts, `refresh` and the HUD are logged or skipped; `regrowResources` and `tickRainbow` do nothing; `localStorage` is an in-memory string. The `hurt` event sets the hearts to 0 as a hit would, and the reload repeats the load steps of `:31-43` and `start()`. Each scenario runs at a fixed `dt` of 1/fps; inputs listed for a frame arrive before that frame's pad read and update. A frame is recorded every few frames, on the last frame, and on any frame with an event; numbers are rounded to 9 decimals.

Rerun from the repository root:

```bash
python3 gameplay/GAME-005B/fixtures/make_scenarios.py
```

```bash
node gameplay/GAME-005B/fixtures/browser_production.mjs
```

Two runs gave the same file, sha256 `b997ce7fb9b5becb1ec10a5e1a23f914e2c15228cecb3aab6c2a6b7db3f0759f`, 986,121 bytes. The scenario file is sha256 `a969689338c81a89b098e646c65a83c4633ae805447df79963ef0d2ea3e4e8d8`.

## Run the demo

Open `gameplay/GAME-005B/` in Godot 4.6 or later and run. Controls:

- Browser 0.6 keys: WASD or arrows move; E acts on a bed, fire, furnace or the camp rest spot. In a menu: arrows or WASD move the focus, Enter or Space chooses, PageUp and PageDown change the category, Esc closes.
- Browser 0.6 pad: left stick moves; A acts. In a menu: D-pad or stick moves the focus, A chooses, LT and RT change the category, B or Menu closes.
- Demo only: F1 to F4 and F6 to F8 load a preset; F5 saves to memory; F9 loads from memory (the reload); F10 sets the hearts to 0 (a defeat); F11 adds 2 wood and 2 meat; F12 plays 60 s at once.

The HUD shows the day, time, world age, hearts, XP, level, points, harvests, the autosave countdown and "PAUSED BY THE MENU", the bag with its slots, the fuel of each station, and the last events. English stands beside each Estonian toast.

Walkthrough:

1. F1 (camp garden). E at the bed, down to potato, Enter plants it. Esc, walk right to the fire, E: the fuel button has the focus. Enter adds 1 wood (120 s). Down to roast, Enter cooks it from the bag.
2. F2 (ripe potato). E, Enter harvests 4 potatoes; the menu reopens on carrot. Enter again plants a carrot (finding 9).
3. F3 (full bag at the fire). E, Enter on roast: the full-bag toast, nothing spent.
4. F4 (furnace with skills). E: iron costs 2 ore with craft 3. Enter smelts it and the fuel goes from 3 s to 0. Up to the fuel button, Enter adds 240 s (smelter). Down to slab, Enter makes 2 slabs (mason).
5. F6 (room fire). Wait: the room fire stays at 50 s while the outdoor fire burns. E, Enter cooks a roast for 5 s.
6. F7 (camp rest by day). E rests: day 2, the carrot is ripe, the far fire still has 200 s (finding 2).
7. F8 (fire at 3 s). E, Enter cooks one roast and the fire goes to 0 (finding 13). PageDown to tools: the list and the fuel button are gone (finding 12).
8. F10 at any time: the defeat. F5, play a few seconds, F9: back to the save.

Screenshots in `evidence/` were rendered with OpenGL under a virtual X display on Linux: the garden's crop list, resting into the morning, the fire menu with the fuel button, the roast that takes the fire to 0, the empty tools category, the furnace with skills, the room fire, the ripe potato and the full-bag refusal.

## Tests

From `gameplay/GAME-005B/`:

```bash
godot --headless --path . --import
```

```bash
godot --headless --path . --script res://tests/run_tests.gd
```

Result on Linux headless Godot 4.7.2: 21 tests, 849 checks, 0 failed, exit 0. A GDScript runtime error counts as a failed test: every test returns `true` as its last line.

| Test | What it checks |
|---|---|
| `test_golden_present`, `test_tables_match_browser` | The golden file belongs to this scenario file and names the production functions; the item names, the 8 recipes and the 5 crops equal what the recorder read from `src/model.js` |
| `test_replay_all_scenarios` | All 25 scenarios through `production_rules.gd`: the same recorded frames, every field of every frame within 1e-6 (position, pause, defeat, hearts, day, time, world age, nights, XP, level, points, harvests, the bag and its slots, each bed's crop, progress and line, each station's fuel, the autosave timer, the open menu with its focusable rows, focus and category, every row the menu shows, and the events) |
| `test_finding_menu_freezes_both_clocks`, `test_finding_rest_grows_crops_not_fuel`, `test_finding_defeat_keeps_world_age`, `test_finding_room_stations_never_burn`, `test_finding_reload_returns_to_last_save` | Findings 1, 2, 4, 5 and 6 on the recorded frames |
| `test_finding_harvest_all_or_nothing`, `test_finding_double_a_replants_carrot`, `test_finding_unripe_bed_a_closes`, `test_finding_tools_filter_drops_fuel_button`, `test_finding_low_fuel_cooks_to_zero` | Findings 8, 9, 11, 12 and 13 |
| `test_cooking_and_smelting_routes` | The pad and keyboard cooking routes, the chest routes, the furnace with skills, the stew and ore messages |
| `test_menu_focus_and_repeat` | Focus on open, the 260 and 85 ms repeat, the 0.40 stick |
| `test_direct_edges` | Module calls no recording reaches: stage boundaries at 33% and 66%, the minutes left, unknown items and negative amounts, stacks of 19 and 20, a station without a fuel field, caves, the cost floor of 1 past the skill's 3 ranks, a recipe that is neither cook nor smelt, the XP for a level, key repeats, menus during the defeat, a category change with no menu, max hearts |
| `test_state_is_in_memory_only` | No file, clock, OS, engine, scene tree or input access in the module; plain ASCII; two worlds share nothing; the tables are unchanged after a run |
| `test_scene_routes_match_browser` | All 25 scenarios driven through the demo as Godot `InputEventKey`, `InputEventJoypadButton` and `InputEventJoypadMotion` events, the focus-out notification, F9 for the reload and F10 for the hit: 1,046 recorded frames compared field by field |
| `test_scene_keyboard_route`, `test_scene_pad_route`, `test_scene_presets_and_demo_keys` | E, Enter, Space, Esc, arrows, PageUp and PageDown, a key echo, A, B, Menu, LT, RT, the D-pad, the stick walking through a key press, a pad that goes away, the seven presets, F5, F9, F10, F11, F12, and no long dash in the demo text |

Mutation check: deliberate one-line changes to `production_rules.gd` and `demo/production_demo.gd` (fuel per wood, the smelter, cook fuel and XP, harvest XP, reach and radius edges, stage boundaries, the cost formula and its floor, mason, which stations burn, what a menu, a rest and a defeat do to the clocks, the autosave edge, save and load, the full-bag rollback, the block order, focus on open, the repeat timings, the stick threshold, the tools category, the unripe bed, key repeats, the pad and key maps). In the first round, run against the replay alone, 34 of 45 failed; nine new scenarios (the reach and radius edges, the chest order and refund, the missing-material texts, the repeat timing at 1,000 frames a second, the autosave edge at 64 frames a second) were added for the survivors, and one change (craft at 15% a rank) turned out to give the same costs at every rank the game allows and was replaced. In the second round 59 of 64 failed. Five passed every test: a cost floor of 0 (the test used craft 3 on a cost of 1, where the ceiling is still 1), cooking any recipe (the test's bag had no wood, so the old rule refused it anyway), a level every 30 XP in the loop test only (30 + 10 XP gives the same result under both rules), the demo dropping the pad on a key press, and a key echo acting. Direct checks were added in `test_direct_edges`, `test_scene_keyboard_route` and `test_scene_pad_route`. In the third round all 64 failed, each with 1 to 46 failed checks.

## Not in this package

- The house, furniture and upgrades: the next slice.
- Crafting at the camp workbench: its recipes are tools, gear and buildings, and its readiness rule is GAME-001. This slice refuses any recipe that is not cook or smelt. The bench's build and furniture recipes go with the house slice.
- Building placement, chests' own menu, resources and their regrowth, water from the lake or a well, eating what is cooked (GAME-005), animals and fishing as sources of meat and fish, the real target choice beyond beds, stations and the camp rest spot (GAME-004B).
- The charm gear's extra heart in max hearts (GAME-005 holds the gear); the HUD, sound, icons and the menus' real layout.
- The pointer: the recipe confirm button is pointer-only in 0.6 and is not driven here.

## Possible changes (not 0.6, not built)

Each would change the rule copied above and needs a decision by Codex and the user. None is in the module.

1. Burn room stations like outdoor ones, or say in the menu that a fire indoors does not burn down (finding 6).
2. Use one rule for skipped time: resting grows crops, a defeat does not, and neither burns fuel (findings 2 and 4).
3. Take what fits from a harvest and leave the rest on the bed, or say how many slots the harvest needs (finding 8).
4. After a harvest, focus the harvested crop or the close button, so a second A does not plant a carrot (finding 9).
5. Keep the fuel button in every category, or hide the tools category at the fire and furnace (finding 12).
6. On an unripe bed, show the time left with the focus on a close button, so A does not close the menu unexpectedly (finding 11).
7. Let E choose inside a menu, as A does on the pad (finding 14).
8. Name the station in the recipe description and give the furnace its own location line (finding 17).
9. Save when a menu closes, so a reload loses less than 10 s (finding 5).

## Limitations and questions for Codex

- Only Linux headless Godot 4.7.2 was run, plus the nine screenshots under a virtual X display. No Windows run, no PC build, no physical controller and no family play. The controller routes are synthetic Godot joypad events.
- Godot stores a joypad axis as a 32-bit float, so a stick at exactly 0.40 arrives as 0.4000000060 and counts as past the browser's "over 0.40". The recorded stick values are 0.399 and 0.401 so both sides of the edge mean the same in Node and in Godot. A PC that reads the stick as a 32-bit float has the same effect at exactly 0.40.
- The menu layout is the recorder's one-column stand-in. Left and right in a menu move by page order here; the real CSS layout may put rows side by side.
- Workbench crafting is not in this slice (see "Not in this package"), although the DOING entry named it. Fable proposes to take it with the house slice, where most bench recipes are.
- Questions: does the PC burn fuel in room stations? Does the PC grow crops or burn fuel while a menu is open, while resting and through a defeat? Does the PC's menu stick use the same 0.40 threshold and the 260 and 85 ms repeat?

## Rollback

Delete `gameplay/GAME-005B/` and the GAME-005B section of `gameplay/COVERAGE.md`. Nothing else references this folder.
