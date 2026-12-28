# GAME-007: the title screen, loading a save, the pause menu, the options, the HUD, the input, localization and accessibility in browser 0.6 (twelve slices)

The first slice (below up to "Rollback") covers the title screen and loading a save. The second slice, in its own section, covers the pause menu, the language picker, zoom, sound, fullscreen and the help page. The third slice, in its own section, covers the HUD and its toasts. The fourth slice, in its own section, covers the pointer, key up, blur and a hidden page, Alt and Meta, the camera turn, and the pad and the keys in the chest menu and the whale game. The fifth slice, in its own section, covers localization and accessibility: the phrase table, `tr` and `localizedData`, the static copy, the accessibility attributes, the focus outline and reduced motion. The sixth to twelfth slices follow, each in its own section: the gap ledger, the other menus, the 12 tr calls and the scrolls, chest moves and regrowth, drops in a room, the demo scene, and the shore tie on a page load with A and X at a chest.

Written by Fable (Claude production session). The hourly check took this slice at 01:06 UTC on 20 Dec, when Codex's tip was `878a7bf` and nothing was DOING. `AFTER_ART.md` item 7 (at `878a7bf`): "GAME-007 title, options, UI, input, accessibility, localization and checkpoint compatibility fixtures. Include earlier menu and input coverage here. Close gaps across the entire trace, then verify the campaign in order with Codex."

The gap this slice closes: no package covered how 0.6 reads a save written by an older build (`migrateWorld`, `src/model.js:233-237`), and the title screen started every recorded route without rows of its own. G4D-16 covers what a save keeps, not how an older save is read.

This package has two portable modules, a golden file from the browser's own code, a route played in browser 0.6 by a synthetic pad, and headless tests that replay both through the modules. There is no demo scene in this slice: the title screen is rules and text, and the browser route with its nine screenshots shows the real screen.

## What 0.6 has

- **The load guard** (`src/game.js:33-43`). The page reads the text under `simm-save-v1`. A save is used only when it parses, has `state.inventory` that is truthy and a finite `state.player.x`. Then the state is merged over the fresh one, the inventory and skills are spread over the fresh ones, drops and removed stumps default to empty lists, `alienFollowing` null becomes true, the camera is wrapped into 0 to 3, the jump is reset, and `migrateWorld` runs with the save's version (missing or 0 reads as 1). Anything that throws inside is caught silently.
- **migrateWorld** for saves below version 6 (`src/model.js:233-237`, with `homeState`, `homePlotTile` and `homePlotOccupied` at `:257-259`):
  - a home at level 0 whose plot has a building on it moves to the first of 75 candidate plots that is dry, flat and free;
  - Simm on board a boat goes to the 0.6 sea at tile (165.5, 50.5), and that boat to (165, 50);
  - any boat at x 58 to 163 goes to (165, 50);
  - for every version: the cave kind (forest when inside the cave), the discovery flag (also set by a found crystal) and the rainbow fields.
- **The animals after a load** (`src/game.js:97-105`). A saved animal list replaces the start list, keeping animals with finite x and y, a known kind and not in water. Below version 4 the start list's hostiles are added again. With a found save below version 5 the 12 animals of the 0.5 regions are added again.
- **The art gate** (`src/game.js:880-881`). Both title buttons are off until the ground and diorama art has loaded. Then the status line reads "WASD + hiir või Xboxi pult · A alustab · Y uus mäng". If the art fails it reads "Uus kunst ei laadunud. Värskenda lehte." and the buttons stay off.
- **The two title actions.**
  - A, the start button, or Enter when no button has focus: `start()` (`:125`). The toast is "Tere tagasi, Simm!" with a found save and "Karjon teab, kus koobas peitub. A / E suhtleb või hüppab. View / I avab menüü." without one.
  - Y or the new-game button (`:126`, `:564`): without a save, `startNewGame` (`:199-207`) at once; with a save, the question (`:291`).
  - The pad lines run only after the art has loaded (`:549`); a button held through loading needs a new press.
- **The new-game question** (`:291`, `:132`, `:189`, `:529`, `:552-561`). "UUS ALGUS", "Alustame uut seiklust?", with "Jäta praegune seiklus alles" focused and "Jah, alusta uut mängu" to its right. B, Menu, Escape and the keep button close it. The replace button resets the state, writes the save at once, starts and shows "Uus seiklus algab. Tere tulemast Rohelaande, Simm!".
- **The found-save title** (`:127`): "Jätka seiklust →" and "Sinu mets, varud ja ehitised on alles. Versioon 0.6.0 ootab uut seiklust."
- All of the above in Estonian and in English (`src/i18n.js`, `src/index.html`).

## Trace table

| Part | 0.6 source | Module | Evidence |
|---|---|---|---|
| Load guard and merges | `game.js:30-43` | `save_rules.gd` `load_save` | 33 guard and merge cases in `browser_saves.json`; `test_load_cases_match_browser`, `test_guard_findings` |
| Home plot move | `model.js:233-234`, `:257-259` | `migrate_world`, `home_candidates`, `plot_dry_and_flat`, `home_plot_occupied` | 24 home cases (4 per version), `home_all_candidates_v5`, 100 dry-and-flat cases on stand-in terrains; route `v5_boat_and_plot` |
| Boats to the 0.6 sea | `model.js:235-236` | `migrate_world` | 18 boat cases (3 per version); routes `v5_boat_and_plot`, `v5_moored_boats` |
| Cave and rainbow fields | `model.js:234` | `migrate_world` | 18 cave cases (3 per version) |
| Animals after a load | `game.js:97-105` | `start_animals`, `expanded_animals`, `animals_after_load` | every load case; 4 wildlife cases; routes `v1_animals`, `v3_animals`, `v6_animals` |
| A save that throws | `game.js:33-43`, `:119`; `model.js:259` | `load_save` (`threw`), `TitleScreen.script_stopped` | 6 corrupt cases (versions 1 to 6); route `corrupt_buildings_null` |
| Art gate | `game.js:880-881` | `art_loaded`, `art_failed` | title cases `before_art`, `art_failed`; routes `no_save_art_held`, `art_fails` |
| Title by pad | `game.js:547-572` | `pad_frame` | 34 title cases; 9 of the 14 routes |
| Title by keyboard and click | `game.js:126`, `:526-530` | `key`, `click` | title cases `keys_*`, `clicks_*`; routes `keyboard_enter`, `no_save_art_held`, `corrupt_buildings_null` |
| New-game question | `game.js:132`, `:189`, `:291` | `open_new_game_question`, `move_menu`, `activate_menu`, `close_modal` | title cases `save_pad_y_*`, `keys_save_buttons`; routes `v6_save_y_keep_then_replace`, `v6_save_b_menu_continue`, `en_save_continue` |
| start and startNewGame | `game.js:124-125`, `:199-207` | `start`, `start_new_game`, `save_text` | `test_new_game_save_matches_browser`, `test_save_reloads`; routes `no_save_y`, `en_no_save_y` |
| Texts in two languages | `game.js:125`, `:127`, `:206`, `:291`, `:881`; `i18n.js`; `index.html` | `TitleScreen.TEXT` | `test_tables_match_browser`; every title case in both languages; routes `en_save_continue`, `en_no_save_y` |

## Findings

All of these were reproduced in Node 22 from 0.6's own code, and those marked "browser" were also seen in browser 0.6 in headless Chromium 158.

1. **Saves of versions 1 to 3 load with doubled animals.**
   - Version 1 saves no animal list. 0.6 keeps its start list (the 5 start hostiles, the 12 animals of the 0.5 regions and the 14 random rabbits and deer: 31) and then adds the 12 again: 43 animals in the browser. Each of the 12 is there twice: trolls 4 instead of 2, polar bears 2 instead of 1, jaguars 2 instead of 1, foxes 6 instead of 3, snow hares 4, arctic foxes 2, ibexes 4. Browser.
   - Versions 2 and 3: the saved list, plus the 9 hostiles of the start list (which include the polar bear, the two trolls and the jaguar of the 0.5 regions), plus the 12 again. With the prepared four-animal list of the version 3 save: 25 animals; trolls 4, polar bears 2, jaguars 2. Browser.
   - Versions 4 to 6: no doubles. Browser for 6.
2. **Two moored boats can end on one tile.** In a version 5 save, boats at x 58 and 163 both move to (165, 50). Boats at x 57 and 164 stay. Browser.
3. **A home plot with a building on it moves.** A version 5 save with a fire at (24, 32) and no home record: the home moves to (26, 40). The first candidate, (38, 35), is not dry and flat on the 0.6 map. A version 6 save with the same fire keeps its home at (24, 33). A home at level 1 never moves. Browser for the version 5 save.
4. **When every candidate is taken**, the home ends on (32, 43), the last dry and flat candidate, and that plot is still occupied.
5. **On the 0.6 map the middle column of the dry-and-flat test never decides a candidate** (0 of 75); 55 of the 75 candidates are dry and flat. The test still reads all nine points: the 100 stand-in terrain cases show it.
6. **Simm on board in an older save goes to the 0.6 sea.** A version 5 save with Simm on a boat at (104, 40): Simm at (5296, 1616), the boat at (165, 50), the welcome toast, and Simm sitting in the boat at sea after A. Browser (screenshot `g7_06`).
7. **A `boatId` whose boat is missing still moves Simm to (5296, 1616)**, with no boat there. What happens after the start was not played in the browser.
8. **The guard.** Refused: no save, an empty string, text that does not parse, `null`, `[]`, no state, no inventory, inventory 0, no player, x null, x as a string. Accepted: inventory `{}` and a fractional x. A missing version or version 0 reads as 1. Version 7 loads and runs no version step. The camera is wrapped into 0 to 3 and 2.5 stays 2.5. `alienFollowing` null or missing becomes true, false stays false. Unknown top-level fields are kept.
9. **A save with `buildings: null` leaves a dead title.** It passes the guard and throws inside it: in `homePlotOccupied` for versions 1 to 5, in the boat loop for version 6. The throw is caught silently, so `saveFound` stays false while half the save is already merged. Then `game.js:119` throws "TypeError: Cannot read properties of null (reading 'some')" and the script stops. The title stays on "Mets ärkab… kohe algab seiklus." with both buttons off, and A, Y and Enter do nothing. There is no way from the page to start a new game. Browser for version 6 (screenshot `g7_09`).
10. **A button held through loading does not count.** Browser: A held from before the art loaded did nothing; after a release, A started.
11. **Y without a save starts a new game at once**, with no question, and writes the save at once. The last toast is "Uus seiklus algab. Tere tulemast Rohelaande, Simm!" (the welcome toast comes first). A without a save starts without writing a save. Browser.
12. **The question opens on keep** (screenshot `g7_04`). B and Menu close it, and so does A on keep. Right then A replaces the save: day 1, 0 wood, Simm at (992, 992), stored as version 6. Browser.
13. **The two buttons of the question sit side by side**: the D-pad and stick left and right, the arrow keys and A and D move between them; up and down do nothing. Browser: D-pad down kept the focus on keep.
14. **On the title, Escape and the Y key do nothing.** Enter starts when no button has focus. Enter on a focused button is the browser's own click on that button. Browser for Escape, the Y key and Enter.
15. **A start at night** (time 300 or later) calls `spawnZombies`. Recorded in Node, not played in the browser; the zombies are GAME-004D's.

## Files

- `save_rules.gd`: the load guard (`load_save`), `migrate_world` and its helpers, the animal steps (`start_animals`, `expanded_animals`, `animals_after_load`) and `save_text`. JavaScript rules the 0.6 code relies on (truthiness, `||`, `Number.isFinite`, object spread) are copied as small helpers, so a broken save is kept or refused as 0.6 does it. No scene, input or files.
- `title_rules.gd`: `TitleScreen`, one object per page load. It takes the stored text, the language, the fresh state, Simm's start point, the start animals and a terrain; then art, pad frames, keys and clicks; `view()` reads the screen and the stored save; `take_events()` lists what 0.6 does that this module does not run (toasts, the shore check, night zombies, clearing the NPC space, a console error). Texts in Estonian and English.
- `project.godot`: a test project with no main scene.
- `tests/run_tests.gd`: 15 tests of the first slice and 17 of the second.
- `fixtures/browser_saves.mjs` and `fixtures/browser_saves.json`: the golden file. Node 22, no packages, no network. `src/model.js` and `src/i18n.js` are imported; 41 pieces of `src/game.js` are copied at run time as exact text, each found once (the list and their lines are in the file's `copied` field); the dry-and-flat test is copied from `src/model.js:234`; `freshState()` of the five builds that wrote save versions 1 to 5 is imported from git history. The header of the `.mjs` names every stand-in. 110 load cases, 34 title cases (17 in each language), 100 dry-and-flat cases, a new-game save of each version 1 to 6. Two runs gave the same bytes (726,630 bytes, sha256 `2e22d347…5e74`).
- `fixtures/title_route.cjs` and `fixtures/title_route.json`: the route in browser 0.6, headless Chromium 158 (158.0.8127.36) on Linux with one synthetic standard pad (the keyboard in three runs), the served `src/index.html` and one line appended to the served copy of `src/game.js` that only reads state. 14 runs, 37 recorded steps; each run lists the inputs it sent and the prepared save it started from (by id in `browser_saves.json`, whose sha256 the route records). One page error, the expected one in the `buildings: null` run.
- `fixtures/real_terrain.gd`: a byte copy of `gameplay/GAME-006/fixtures/real_terrain.gd` (sha256 `4113744a…8137`), for `inWater` and `heightAt` on the 0.6 map. Its header still names GAME-006's tests.
- `evidence/`: nine 1280×720 screenshots of browser 0.6 from the route.
  - `g7_01_title_loading.png`: no save, art held, both buttons off.
  - `g7_02_title_ready.png`: the art loaded.
  - `g7_03_title_save_found.png`: "Jätka seiklust →" with a day 4 save.
  - `g7_04_new_game_question.png`: the question with keep focused.
  - `g7_05_continued.png`: after A on the found save.
  - `g7_06_v5_boat_at_sea.png`: the version 5 save, Simm in the boat at the 0.6 sea, "Tere tagasi, Simm!".
  - `g7_07_art_failed.png`: the art answered 404.
  - `g7_08_title_english.png`: the found-save title in English.
  - `g7_09_buildings_null.png`: the dead title after a save with `buildings: null`.

## Tests

`tests/run_tests.gd`, the first slice's 15 tests (7,063 checks when they were delivered; the file now has 32 tests and 11,004 checks with the second slice):

- `test_golden_present`: the sizes of both fixtures; the route read the same four 0.6 files and loaded its prepared saves from this `browser_saves.json`.
- `test_sources_unchanged`: `src/game.js`, `src/model.js`, `src/i18n.js` and `src/index.html` have the sha256 the golden file recorded; the 41 copied pieces name lines of `game.js`.
- `test_tables_match_browser`: hostile kinds, creature health, the 75 candidates in 0.6's order, the sea column, 13 texts in each language and the page before the art loads.
- `test_load_cases_match_browser`: all 110 load cases: save found, version, the whole state after the guard, every animal as (kind, x, y, health) and the count per kind.
- `test_dry_test_matches_browser`: the 100 stand-in terrain cases.
- `test_guard_findings`, `test_migration_findings`, `test_animal_doubles_by_version`: findings 1 to 4 and 6 to 8 as named checks.
- `test_corrupt_save_stops_the_title`: finding 9 for versions 1, 3, 5 and 6.
- `test_new_game_save_matches_browser`: the module's new-game save has the same JSON value as the 0.6 new-game save written in Node. The text is not byte for byte the same: Godot writes 992 as 992.0.
- `test_save_reloads`: replace a version 5 save, then load the result as version 6 with the 17 start animals.
- `test_title_cases_match_browser`: all 34 title cases, every screen field and every recorded side effect after each step.
- `test_title_route_by_pad`: the 14 browser runs. The same inputs go into the module in the same order, and at each of the 37 recorded steps the module's screen, focus, toast, question, day, position, wood, home, boats, cave fields, animal counts and stored save are compared with the browser's. Two mappings: the browser's `BODY` focus is the module's none and `game` is `canvas`; the browser's new-game button text ends with its "Y" hint. The 14 random rabbits and deer are added to the module's count wherever the browser's list is the start list.
- `test_held_a_needs_a_new_press`, `test_menu_moves_left_and_right_only`: findings 10 and 13 as named checks.

Mutation check: 20 one-line changes, each in its own copy of the package, all 20 caught, each with 2 to 276 failed checks. The first round caught 18 of 20; the two misses led to the 100 stand-in terrain cases (finding 5) and the corrupt saves of versions 1 to 4. The changes:

- `save_rules.gd`: numbers 0 count as true; a missing version reads as 6; the camera without the +4 wrap; `alienFollowing` false becomes true; version 5 counts as new; candidate rows every 2 tiles; the dry test skips the middle column; no stop at the first free plot; moored boats from x 59; Simm seated at y 50; hostiles added only below version 3; the 12 added without a found save; animals in water kept.
- `title_rules.gd`: the two welcome toasts swapped; a held button counts after loading; Y never asks; down moves the question; a broken save does not stop the script; the question opens on replace; Enter starts also on a focused button.

## Run

From the repository root, Node 22:

```bash
node gameplay/GAME-007/fixtures/browser_saves.mjs
```

The route needs Playwright with its Chromium (it serves the repository itself on a local port):

```bash
node gameplay/GAME-007/fixtures/title_route.cjs
```

The tests, from `gameplay/GAME-007` with Godot 4:

```bash
godot --headless --path . --script res://tests/run_tests.gd
```

## What was looked at directly and what was not

Looked at directly: `src/game.js`, `src/model.js`, `src/i18n.js` and `src/index.html` at the hashes above; `src/model.js` and `src/game.js` of the five older builds through `git show` (`bd6f048`, `2e40388`, `bca36da`, `5686385`, `ee44a96`); browser 0.6 itself in headless Chromium 158 on Linux, driven by a synthetic pad in 9 runs and the keyboard in 3; the nine screenshots.

Not looked at:

- The older builds were not played. Their saves here are each build's `freshState()` with Simm's start point, the lists that build's `save()` writes, and a prepared animal list (`wildlifeFor` in the `.mjs`).
- No real save from anyone's browser was used or asked for.
- Windows, the PC, a physical controller and family play were not run.
- The language picker and the options were not traced in this slice (see the second slice).

Evidence and opinion: the findings above are evidence from 0.6's code and the recorded runs. "Possible changes" below is opinion.

## Not in this package

- The language picker and the options (zoom, sound, fullscreen, help): the second slice.
- The hold-repeat of a held direction in a menu (`game.js:556-560`) on the title's question; the module moves one button per press. The second slice models the repeat in the pause menu.
- The body text of the question ("Üks mets. Tuhat uut võimalust." and the line under it), the title portrait, the diorama and the HUD buttons under the overlay.
- The 14 random rabbits and deer of a new game (`game.js:92-96`, a seeded random walk over the forest layout). The tests account for them by count.
- `recoverShorePosition` (GAME-006) and `spawnZombies` (GAME-004D): recorded as events, not run.
- The menu tabs: the bag, crafting and building with GAME-005C, the skills with GAME-004C, the journal with GAME-002.
- A demo scene.

## Possible changes (not 0.6, not built)

- Check the lists of a save in the guard, or replace a list that is not a list with an empty one, so a broken save shows the title with a working new-game button instead of a dead page (finding 9).
- Do not add the start hostiles and the 0.5 animals again for saves of versions 1 to 3 (finding 1).
- Spread moored boats over free sea tiles instead of one tile (finding 2).
- When `boatId` names a missing boat, clear it and leave Simm where the save had him (finding 7).

## Limitations and questions for Codex

- The older saves are built from each build's `freshState()`, not played in that build. A save from a real play of 0.1 to 0.5 would carry more fields; the guard and `migrateWorld` read only those listed above.
- Does the PC port keep findings 1, 2, 7 and 9 as 0.6 has them, or take the possible changes? If Codex knows which save version the family's browser holds, the version number alone says whether finding 1 or 3 applies there; Fable does not need the save itself.

## Rollback

The whole item: delete `gameplay/GAME-007/` and the GAME-007 sections of `gameplay/COVERAGE.md`. The second slice only: see its own rollback at the end.

# Second slice: the pause menu, the language picker and the options

The hourly check took this slice at 02:06 UTC on 20 Dec (receipt `c4fdf46`), when Codex's tip was still `878a7bf`. It is `AFTER_ART.md` item 7 again: the options, the input and the localization of the menus.

The gap this slice closes: row G7-16 left the language picker and the options unmodelled, and no package covered how the pause menu is reached by pad, keyboard and click, how its focus moves, or what the screen shows after the language changes.

This slice has one portable module, a golden file from 0.6's own functions, a route played in browser 0.6 by a synthetic pad, the keyboard and clicks, and headless tests that replay both through the module. There is no demo scene: the route and its 12 screenshots show the real menus.

## What 0.6 has (second slice)

- **The pause menu** (`src/game.js:290`). Nine buttons in two columns: Continue adventure and My skills, How to play and New game, Adventure journal and English / Eesti, then under a note − Zoom and + Zoom, with Default zoom below them. Opening it saves the game. Menu on the pad, Escape on the keyboard and the HUD's pause button open it.
- **The language list** (`:289`): English and Eesti, the current one marked with `aria-pressed`, and a note. `changeLanguage` (`:23`) sets and stores the language, translates the page and the sound button again, rewrites the title's continue text when a save was found and the load line when the art has loaded, and reopens the open menu. The title has its own English and Eesti buttons.
- **The zoom.** At load, the stored `simm-zoom` is read with `Number()` and used only from 0.55 to 1.5, else 0.85 (`:11`). `setZoom` holds the value to that range, stores it as JavaScript prints it and resizes the view (`:12`, `:872-873`). The steps:
  - 0.1 from the HUD buttons (`:538`), the Equal, NumpadAdd, Minus and NumpadSubtract keys (`:532`) and the pause menu's zoom row;
  - 0.075 a wheel notch, by the sign of the wheel only (`:537`);
  - R3 held with the right stick pushed up or down past 0.25: 0.6 a second at full tilt, with the frame time held to 50 ms (`:543`, `:573`).
- **Sound and fullscreen** (`:128-130`): the sound button turns the audio on and off and shows the result, the volume slider sets the volume, and the fullscreen button enters or leaves fullscreen. Each shows a toast when the browser refuses.
- **The help page** (`:310`): nine paragraphs, scrolled 110 px a d-pad step or 12 px a frame by the right stick at full tilt.
- **Moving in a menu** (`:173-188`, `:551-560`). The d-pad, the left stick past 0.4, the arrow keys and WASD move the focus to the button ahead with the least distance ahead plus 2.8 times the distance to the side. A held direction moves again after 260 ms, then every 85 ms. A, Enter and Space press the focused button. B, Menu and Escape close any menu.
- All of the above in Estonian and in English (`src/i18n.js`, `src/index.html`).

## Trace table (second slice)

| Part | 0.6 source | Module | Evidence |
|---|---|---|---|
| Language at load and `setLanguage` | `i18n.js:523-529` | `read_language`, `set_language_value` | 12 load and 9 set cases; route run 4 (7 loads) |
| `changeLanguage` | `game.js:23` | `change_language` | 4 cases; routes `pad_pause_menu`, `keys_wheel_clicks` |
| Zoom at load, `setZoom`, the view size | `game.js:11-12`, `:872-873` | `read_zoom`, `clamp_zoom`, `set_zoom`, `view_size`, `zoom_text` | 29 load cases, 5 sequences of 36 steps; route run 4 |
| Zoom keys, wheel and HUD buttons | `game.js:532`, `:537-538` | `key`, `wheel`, `click` | 351 key cases, 5 wheel gates; route `keys_wheel_clicks` |
| R3 zoom | `game.js:541-543`, `:573` | `pad_frame` | 6 pad logs replayed to the bit, 8 frame gaps; routes `pad_pause_menu`, `keys_wheel_clicks` |
| Pause menu, language list, help page | `game.js:287-290`, `:310`, `:338` | `open_modal`, `view`, `TEXT` | the menus of 8 kinds in both languages; all three routes |
| Pressing the menu buttons | `game.js:289-290` | `press_button`, `activate_menu` | 22 button presses in two languages; all three routes |
| Moving the focus | `game.js:173-188`, `:551-560` | `move_menu`, `move_menu_focus`, `_menu_step` | 52 moves on the browser's button positions, 236 on 6 made-up layouts, 40 frames of a held d-pad; the 20-press walk in `pad_pause_menu` |
| The pad in every state | `game.js:542-575` | `pad_frame` | 189 pad cases over 9 states |
| The keyboard in every state | `game.js:526-532` | `key` | 351 key cases over 9 states |
| Sound, volume, fullscreen | `game.js:128-130` | `click_audio`, `set_volume`, `click_fullscreen` | 5, 5 and 4 cases; route `keys_wheel_clicks` |

## Findings (second slice)

The source of each finding is in brackets: "browser" means browser 0.6 in headless Chromium 158; "Node" means 0.6's own functions run in Node 22.

1. The pause menu always opens on Continue adventure, also after the focus was moved elsewhere and the menu closed (browser: 7 opens recorded before any move).
2. At 1280 × 720 the pause menu's content is taller than its box by 300 px. Default zoom is below the fold until it gets the focus; then the content scrolls 192 px to show it (browser, screenshot `g7_13`).
3. A on English / Eesti, How to play, My skills or Adventure journal replaces the pause menu with that menu, and closing it goes back to the game, not to the pause menu (browser: B from My skills and from the language list, Menu from the journal, A on the help page).
4. The language list always opens on English. A on Eesti switches the language, the list reopens and the focus is back on English, so a second A switches back to English (browser, screenshots `g7_14`, `g7_15`).
5. On the title only A, Y and R3 with the right stick act by pad. The d-pad, B, X, the shoulders, the triggers, View and Menu do nothing there (Node, 21 inputs). The title's English and Eesti buttons are reached by click only (browser).
6. R3 with the right stick zooms on the title (browser: 85% to 109% in about 0.4 s) and while Simm is down (Node). It does nothing in a menu (browser for the pause menu, Node for 4 menus) or while building (Node). The keys and the wheel zoom only in a started game with no menu open and Simm up, and also while building (Node; browser for the title and the pause menu).
7. The R3 dead zone is 0.25: the stick at 0.2 did nothing, at 0.6 it zoomed (browser). A frame zooms as much after a 51 ms gap as after 50 ms, and so on up to 100 s (Node, 8 gaps).
8. A wheel notch moves the zoom 0.075 by its sign only: a `deltaY` of 3 moved it as far as 100 (browser). A `deltaY` of 0 stores the same zoom again (Node).
9. The zoom is held to 55% to 150%. From 85.3%, A on + Zoom reached 150% on the 7th press and the 8th left it there; from 150%, A on − Zoom reached 55% on the 10th press and the 11th and 12th left it there (browser). The sums do not land on round numbers: after 3 presses down from 150% the stored text is "1.1999999999999997" while the HUD shows 120% (browser).
10. A stored zoom is read with `Number()`: "0x1", "0b1", "0o1", "1e0", " 1.2 " and a no-break space before "1.1" all read as numbers (Node; browser for "0x1", " 0.6 " and "1e0"). "2" and "abc" give 85% (browser).
11. The stored language must be exactly "et" or "en": "EN", "Et", "fr", " et", "" and "eesti" read as English (Node; browser for "EN", "fr" and ""). A page load writes neither value back (browser).
12. A on the help page closes it. The d-pad scrolls it 110 px a step and stops at the end: 110, then 207 of 207, then 97 after one step up (browser, screenshot `g7_18`).
13. The English help page keeps two Estonian headings, "Liikumine" and "Seljakott" (browser and Node).
14. The sound button turned on and then off in headless Chromium, with `aria-pressed` following (browser). When the audio cannot start, a toast shows and the button stays as it was (Node).
15. Fullscreen worked in headless Chromium, with no toast (browser, screenshot `g7_20`). When it is refused, the F11 toast shows (Node).
16. A clicked HUD button keeps the focus: the zoom, sound and fullscreen buttons (browser).
17. Escape with key repeat does nothing. Escape while building cancels the build. Menu while building opens the pause menu (Node).
18. A held d-pad in a menu moves at once, then at 272 ms and then every 96 ms on 16 ms frames: the code's 260 ms and 85 ms, rounded up to the next frame (Node).
19. After a reload the zoom and the language stay, and the start button reads "Continue adventure →" (browser, screenshot `g7_21`).
20. Enter on the title before the art has loaded calls `start()`, which returns at once (`:125`); the Node run's stand-in `start()` has no such check, so the tests correct for it.

## Files (second slice)

- `options_rules.gd`: the rules as static functions (`read_language`, `set_language_value`, `read_zoom`, `clamp_zoom`, `zoom_text`, `view_size`, `hint_key`, `move_menu`, `js_number`, `js_number_text`, `js_hypot`), and one object per page load: `load_page`, `reload`, `view`, `set_zoom`, `open_modal`, `close_modal`, `change_tab`, `press_button`, `change_language`, `click_audio`, `set_volume`, `click_fullscreen`, `click`, `wheel`, `start`, `key` and `pad_frame`. What 0.6 does that the module does not run (the bag, the skills, building, tools, the camera) is recorded in `events`. The caller gives the button positions and the scroll heights, since they come from the page layout. Texts in Estonian and English.
  - JavaScript numbers: 0.6 stores the zoom as JavaScript prints it and reads it back with `Number()`. Godot prints floats differently, and its own text-to-float parse misses by one bit on 36 of the 179 fractions in the golden file and 47 of the 468 in the route file. So `js_number` and `js_number_text` work with exact decimal digit lists. `js_hypot` follows V8's `Math.hypot`, because Godot's `Vector2` is single precision and puts (0, 0.2) above 0.2.
- `fixtures/browser_options.mjs` and `fixtures/browser_options.json`: the golden file. Node 22, no packages, no network. `src/i18n.js` is imported; 26 pieces of `src/game.js` are copied at run time as exact text, each found once (their lines are in the file's `copied` field). The header of the `.mjs` names every stand-in. It reads the button positions and the pad reads that the browser recorded in `options_route.json`, and records that file's sha256. Two runs gave the same bytes (140,670 bytes, sha256 `04c56d32…5b97`). Every number that is not a whole number is also listed in an `f64` table with its exact 64-bit pattern.
- `fixtures/options_route.cjs` and `fixtures/options_route.json`: the route in browser 0.6, headless Chromium 158 (158.0.8127.36) on Linux with one synthetic standard pad, the keyboard, mouse clicks and the wheel, serving the repository on a local port with one read-only line appended to the served copy of `src/game.js`. 4 runs: `pad_pause_menu` (223 inputs, 73 recorded steps), `keys_wheel_clicks` (73 inputs, 37 steps), `pause_buttons` (57 inputs, 15 steps) and `stored_values` (7 page loads). No page errors. It has its own `f64` table.
- `evidence/`: twelve 1280×720 screenshots from the route.
  - `g7_10_title_default_english.png`: the title with nothing stored.
  - `g7_11_title_eesti.png`: after a click on Eesti.
  - `g7_12_pause_menu_english.png`: the pause menu on Continue adventure.
  - `g7_13_pause_zoom_row.png`: Default zoom focused, the content scrolled.
  - `g7_14_language_list_english.png`: the language list on English.
  - `g7_15_language_list_after_eesti.png`: after A on Eesti, the focus back on English.
  - `g7_16_hud_estonian.png`: the HUD in Estonian.
  - `g7_17_pause_menu_estonian.png`: the pause menu in Estonian.
  - `g7_18_help_estonian.png`: the help page in Estonian, scrolled.
  - `g7_19_language_list_estonian.png`: the language list from the HUD, in Estonian.
  - `g7_20_after_fullscreen_click.png`: after the fullscreen button.
  - `g7_21_reloaded.png`: after a reload, "Continue adventure →".

## Tests (second slice)

17 tests in `tests/run_tests.gd`; with the first slice the file has 32 tests and 11,004 checks, all passing. Both fixtures are read with every fraction taken out of the text before Godot parses it and read back through the file's `f64` table, and the module's `js_number` must read every one of them to the same bit.

- `test_options_golden_present`, `test_options_sources_unchanged`, `test_options_constants_exact`: the sizes of both fixtures, Node 22 and Chromium 158, no page errors, the golden file read this `options_route.json`, the four 0.6 files have the recorded sha256, and the module's constants are the same doubles as 0.6's literals.
- `test_options_texts_match_browser`: 20 HUD and toast texts in each language; the heading, hint, buttons and notes of the pause menu, the language list and the help page; the hints of the new game question, the skills, the journal, the bag and the bench.
- `test_language_load_and_set`, `test_zoom_load_matches_browser`: the 12 and 9 language cases, the 29 zoom loads and the 7 browser loads with the view size to the bit.
- `test_zoom_text_matches_js`: 161 zoom values against JavaScript's own text; 3,000 seeded doubles from 0.55 to 1.5 read back exactly from the module's text; 8 edge values of JavaScript's number format.
- `test_zoom_sequences_match_browser`: the 5 sequences (36 steps) and the 5 wheel gates.
- `test_key_cases_match_browser`, `test_pad_cases_match_browser`: the 351 key cases and the 189 pad cases (calls, zoom, menu, flags, `preventDefault`, the returned stick), the 8 frame gaps, and Enter before the art.
- `test_dpad_repeat_matches_browser`: 40 frames of a held d-pad.
- `test_pad_zoom_logs_match_browser`: the 6 logs of the browser's own pad reads (16 to 44 reads each); the module's zoom after each read equals the browser's to the bit.
- `test_menu_moves_match_browser`: 52 moves on the browser's button positions and 236 on 6 made-up layouts.
- `test_menu_actions_match_browser`, `test_change_language_matches_browser`, `test_sound_and_fullscreen_match_browser`: the 22 button presses, the 4 language changes, and the 5 sound, 5 volume and 4 fullscreen cases.
- `test_options_route_replay`: the three browser runs. The same inputs go into the module in the same order, and at each of the 125 recorded steps the module's flags, zoom, stored values, view size, HUD texts, labels, title buttons, focus, pad focus, menu buttons, menu heading, notes, hint and help scroll are compared with the browser's.

Mutation check: 29 changes to the module, each in its own copy of the package, with the full test file run on each. 28 of 29 were caught, each with 1 to 138 failed checks. Two were caught only after the 236 moves on made-up layouts were added, since the browser's own button positions do not tell them apart: the side distance weighed 2 instead of 2.8, and a button level with the focus counted as ahead. The one missed: a reload that forgets the save. The route opened the pause menu, which saves, before it reloaded, so the save was there either way (see "Not in this package"). The changes:

- The zoom held from 50%; a wheel step of 0.1; an R3 dead zone of 0.2; the frame time not held to 50 ms; R3 zooms in a menu; the wheel works while paused; the wheel steps by its size; the zoom stored as Godot's text; the zoom percent rounded down.
- The first menu repeat at 200 ms; the repeat every 100 ms; the help page scrolled 100 px a step; the side distance weighing 2; a button level with the focus counted as ahead.
- A stored " et" read as Estonian; the language list opened on the current language; `changeLanguage` leaving the menu as it was.
- Escape back to the pause menu; B back to the pause menu; Enter starting while a title button has the focus; `start()` ignoring the art gate; the pause menu not saving; a reload forgetting the save.
- The sound button always turning on; no toast when fullscreen fails.
- `Number()` trusting Godot's parse; `String()` taking the shorter digits when both read back; hex text not read as a number; the aim worked out in Godot's single precision.

## Run (second slice)

The route first, since the golden file reads it. From the repository root, with Playwright and its Chromium:

```bash
node gameplay/GAME-007/fixtures/options_route.cjs
```

Then the golden file with Node 22:

```bash
node gameplay/GAME-007/fixtures/browser_options.mjs
```

The tests are the same command as for the first slice.

## What was looked at directly and what was not (second slice)

Looked at directly: `src/game.js`, `src/i18n.js`, `src/index.html` and `src/audio.js` at the hashes in the golden file; browser 0.6 in headless Chromium 158 on Linux in 4 runs, driven by a synthetic pad, the keyboard, clicks and the wheel; the 12 screenshots.

Not looked at:

- Windows, the PC, a physical controller and family play were not run.
- Real sound was not heard: headless Chromium has an audio context but no speakers, and the route read only the button and the slider.
- Fullscreen was seen only as the page's own fullscreen flag in headless Chromium, not on a screen.
- The menus of other packages (the bag, the skills, the journal, crafting) were opened and closed but not looked into.

Evidence and opinion: the findings are evidence from 0.6's code and the recorded runs. "Possible changes" below is opinion.

## Not in this package (second slice)

- The scroll that focusing a button below the fold causes in the pause menu (finding 2); the module scrolls only the help page.
- Toasts, `refresh`, `updateHUD`, `draw` and `applyStaticLanguage` are recorded as events, not run.
- The contents and buttons of the bag, the skills, the journal and the benches: GAME-005C, GAME-004C and GAME-002. The skill tree's own up and down rule (`:176-180`).
- The whale game's Space key (`:529`) and the chest's X (`:562`): GAME-006.
- The new game question's body text (slice 1).
- Saving on `pagehide` (`:535`) is modelled as a flag; the route opened the pause menu, which saves, before its reload, so no test tells the two apart.
- A demo scene.

## Possible changes (second slice; not 0.6, not built)

- Open the language list on the current language, so A on the focused button does not switch back (finding 4).
- Let B from a menu opened from the pause menu go back to the pause menu (finding 3).
- Round the stored zoom to two decimals, so the stored text matches the HUD (finding 9).
- Translate the two Estonian headings of the English help page (finding 13).
- Let the pad reach the title's language buttons (finding 5).

## Limitations and questions for Codex (second slice)

- Does the PC port keep findings 3, 4 and 5 as 0.6 has them, or take the possible changes? The PC port's own menus may already differ; Fable has not seen them.
- The button positions come from one window size (1280 × 720). A smaller window gives the pause menu a different scroll, and the moves are worked out from whatever positions the caller gives.

## Rollback (second slice)

Check out `gameplay/GAME-007/` and `gameplay/COVERAGE.md` from `9c9356e`, and delete `options_rules.gd`, `fixtures/browser_options.mjs`, `fixtures/browser_options.json`, `fixtures/options_route.cjs`, `fixtures/options_route.json` and `evidence/g7_10` to `g7_21`.

# Third slice: the HUD and its toasts

The hourly check took this slice at 03:06 UTC on 20 Dec (receipt `3cef661`), when Codex's tip was still `878a7bf`. It is `AFTER_ART.md` item 7 again: the UI.

The gap this slice closes: no COVERAGE row covered what the HUD itself shows (the hearts, the food bar, the clock, the effect lines, the protection line, the damage overlay), the toast's 4 s, the hotbar, the bag count, the points and level lines, the journal line or the controller line. The prompt's order is in G4B-13, the area name in the GAME-006 fifth slice, and the tracker's order in G6-23 and G6-86.

This slice has one portable module, a golden file from 0.6's own functions, a route played in browser 0.6 by a synthetic pad (with two clicks for the language list), and headless tests that replay both through the module. There is no demo scene: the route's 7 screenshots show the real HUD.

## What 0.6 has (third slice)

- **The hearts** (`src/game.js:479`, `:487`). One heart per point of the most health, which is 5, plus the combat skill, plus 1 for the charm, plus 3 for the guardian skill (`src/model.js:79`). A heart is full while its index is below the health. The `hurt` mark shows while the damage flash runs; the `protected` mark and the label "Ajutine kaitse" show while the protection runs, else the label says "Elupunktid". The label gives the health as JavaScript prints it.
- **The food bar** (`:479`): the width is the hunger as JavaScript prints it; the text is rounded up.
- **The clock** (`:480`): ☀ and "Päev" until 300 s, then ☾ and "Öö" until 360 s, with the time to the next change rounded up to the second; "N. päev" in Estonian and "Day N" in English.
- **The effect lines** (`:480`):
  - the speed potion and the animal friend potion, with their seconds rounded up;
  - outdoors on volcano ground, the volcano warning from 215 s and "VULKAAN PURSKAB!" from 225 s of the 240 s eruption cycle (`model.js:250`);
  - outdoors on desert ground, the heat and the water, rounded up.
- **The protection line** (`:488`) and **the damage overlay** (`:489`). The overlay's opacity is the flash divided by 0.55. 0.6 sets the flash only to 0.55 (`:470`), so in play the opacity runs from 1 down to 0.
- **The prompt line** (`:483`): hidden in a menu and while Simm is down. Its text is GAME-004B's.
- **The toast** (`:123`, `:492`): a notify shows the text and sets 4 s; every game frame takes its time off; at 0 or below it hides. The flash and the protection count down in the same statement.
- **refresh** (`:208-216`):
  - six tool slots, the selected one active and the ones not owned locked;
  - the bag count, one slot per 20 of each item, rounded up (`model.js:83`);
  - "N OSKUSPUNKTI", with the `has-points` mark above 0;
  - "Tase N · I / View";
  - the first open journal step's title, or "Sinu seiklus jätkub", then " · Seikluspäevik ↑".
- **Tools by number and shoulder** (`:341-342`, `:569`): a tool not owned is refused with "Meisterda kõigepealt see tööriist."; LB and RB step through the owned tools.
- **The controller line** (`:545-546`) and **the tracker** (`:587`): each is written only when its text changes. `changeLanguage` clears the tracker's cache (`:23`).
- **When the HUD is drawn.** `update` ends with `updateHUD` (`:523`). `frame` runs `update` only with the game started, no menu open and the art loaded (`:882`). `changeLanguage` also draws the HUD (`:23`), and so do death (`:493`) and the end of loading (`:881`). Opening a menu does not (`:283`).
- All of the above in Estonian and in English (`src/i18n.js`).

## Trace table (third slice)

| Part | 0.6 source | Module | Evidence |
|---|---|---|---|
| Hearts, their label and marks | `game.js:479`, `:487`; `model.js:79` | `max_health`, `hearts_text`, `hearts_label`, `hud` | 116 Node cases; 58 browser steps |
| Food bar | `game.js:479` | `food` | 116 Node cases; 58 browser steps, as Chromium keeps them |
| Clock and day | `game.js:480` | `clock` | 13 clock cases in 2 languages; nightfall in the browser |
| Effect lines | `game.js:480`; `model.js:250` | `effect_lines`, `eruption_phase` | the potion, desert, volcano, snow, cave and indoor cases; the desert and volcano runs |
| Protection line, overlay | `game.js:488-489` | `protection_line`, `overlay_opacity` | 6 protection cases; the desert run |
| Prompt line hidden | `game.js:483` | `hud` | the menu and the down case; the pause menu and the language change in the browser |
| Toast and countdowns | `game.js:123`, `:492` | `Hud.notify`, `Hud.frame` | 16 scripts, 2,666 steps to the bit; 58 browser steps |
| refresh | `game.js:208-216`; `model.js:83` | `refresh`, `hotbar`, `bag_count` | 20 cases; 58 browser steps |
| Selecting and cycling tools | `game.js:341-342`, `:569` | `select_tool`, `cycle_tool` | 10 and 72 cases; 6 shoulder presses in the browser |
| Controller line | `game.js:545-546` | `Hud.controller` | 2 sequences of 9 reads; 3 browser runs |
| Tracker cache | `game.js:587`, `:23` | `Hud.track`, `Hud.language_changed` | 6 steps; 3 browser runs |

## Findings (third slice)

The source of each finding is in brackets: "browser" means browser 0.6 in headless Chromium 158; "Node" means 0.6's own functions run in Node 22.

1. The toast stays up one frame longer than 4 s. After a notify, 240 frames of 1/60 s leave 9.2e-15 s, so it hides on the 241st frame, at 4.017 s. At the 50 ms frame cap it hides on the 81st frame (4.05 s); at 144 frames a second on the 576th, at 4 s (Node).
2. In a menu nothing counts down. After 1.5 s in the pause menu, the game time, the toast (1.433 s left), the potions and the clock were as before (browser). The welcome toast stays up while the menu is open; the menu covers it at 1280 × 720 (browser, screenshot `g7_23`).
3. The HUD is not drawn while a menu is open, so the prompt line stays shown behind the pause menu, as the last frame left it. The `paused` check in `updateHUD` takes effect only when `changeLanguage` draws the HUD: after English was chosen in the open list, the HUD was in English with the prompt hidden, and the next game frame showed the prompt again (browser). The menus cover the HUD at 1280 × 720, so this is not seen on screen (screenshots `g7_23`, `g7_25`).
4. The points line takes the plural after 1: "1 OSKUSPUNKTI" and "1 SKILL POINTS" (Node).
5. Chromium keeps 6 significant digits of the food bar width and the overlay opacity that 0.6 writes. 0.6 writes "33.38349850000002%" and the page reads back "33.3835%" (browser). At values within a hair of halfway, Chromium's 6th digit went either way (browser: 33.30325000000015 kept as 33.3032, 33.288251500000165 as 33.2883).
6. A selected tool that is not owned shows as both active and locked (Node). In play the number keys refuse such a tool and LB and RB skip it, so this needs the tool list to lose the selected tool. This slice did not look for a way that happens.
7. Health that is not a whole number rounds the hearts up: 2.5 shows three full hearts, and the label says "2.5 / 5" (Node).
8. The controller line is written only when its text changes: 4 writes in the 25 steps of the camp run (pad in, pad out, pad in, English); the frames with the pad out after the first one wrote nothing (browser). In Estonian with no pad nothing is written at load, since the page already says "KLAVIATUUR + HIIR"; in English the first frame writes (Node; browser for Estonian).
9. The tracker is written only when its text changes: 2 writes in the 25 steps of the camp run, the second after the language change (browser).
10. LB and RB skip the tools not owned. With the hand, the axe, the pickaxe and the torch, RB went from slot 1 to 2, 3, 5 and back to 1; LB went to 5, then 3 (browser).
11. At load `refresh` replaces the page's own "Tase 1 · K / Menu" with "Tase N · I / View" while the title is still showing (browser: "Tase 4 · I / View" on the title).
12. A new toast replaces the old one and gets the full 4 s: the night toast came while the welcome toast was still up (1.117 s left at the step before) and started at 4 s (browser, screenshot `g7_24`).
13. In the desert with no water, the heat hurt once the save's 7.7 s of heat damage passed 8 s: one heart lost, both marks, "◈ Temporary protection · 2 s" and the toast "HOT! DRINK WATER OR FIND THE OASIS." The flash was over within 0.55 s while the protection ran on to 2 s (browser, screenshot `g7_26`).
14. On the volcano, the warning came between the 2nd and 3rd second after the save continued at 212.5 s of the cycle, and "VULKAAN PURSKAB!" 10 s later (browser, screenshots `g7_27`, `g7_28`). Indoors or in a cave on volcano or desert ground, neither line shows (Node).

## Files (third slice)

- `hud_rules.gd`: the rules as static functions (`max_health`, `hearts_text`, `hearts_label`, `food`, `clock`, `eruption_phase`, `effect_lines`, `protection_line`, `overlay_opacity`, `hud`, `hotbar`, `bag_count`, `refresh`, `cycle_tool`, `select_tool`), and one `Hud` object per page load for what 0.6 keeps between frames: `notify`, `frame`, `controller`, `track` and `language_changed`. It uses `options_rules.gd` for JavaScript's number text. Texts in Estonian and English.
- `fixtures/browser_hud.mjs` and `fixtures/browser_hud.json`: the golden file. Node 22, no packages, no network. `src/model.js` and `src/i18n.js` are imported; 10 pieces of `src/game.js` are copied at run time as exact text, each found once (their lines are in the file's `copied` field). The header of the `.mjs` names every stand-in. It holds 116 HUD cases (58 states in both languages), 20 refresh cases, 72 cycling cases, 10 selecting cases, 16 toast scripts, 2 controller sequences, 1 tracker sequence and the texts. Two runs gave the same bytes (306,525 bytes, sha256 `5afd7d8a…6b16`). Every number that is not a whole number is also listed in an `f64` table (1,876 entries).
- `fixtures/hud_route.cjs` and `fixtures/hud_route.json`: the route in browser 0.6, in headless Chromium 158 (158.0.8127.36) on Linux. It uses one synthetic standard pad that can be plugged in and out, and two clicks. The repository is served on a local port with one read-only line appended to the served copy of `src/game.js`; three MutationObservers list every text written to the controller line, the tracker and the toast. The prepared saves are the version 6 save from `browser_saves.json` (title case `save_pad_a`) with the fields each run names changed. 3 runs, no page errors:
  - `camp_nightfall_et`: 51 inputs, 25 recorded steps;
  - `desert_heat_en`: 19 inputs, 17 steps;
  - `volcano_et`: 18 inputs, 16 steps.
  The route was recorded twice and both recordings pass the replay; the second is committed (249,996 bytes). It has its own `f64` table.
- `evidence/`: seven 1280×720 screenshots from the route.
  - `g7_22_hud_estonian_before_night.png`: the HUD in Estonian after A, 3 s before night.
  - `g7_23_pause_menu_hud_kept.png`: the pause menu after 1.5 s; the HUD is behind it.
  - `g7_24_night_toast.png`: the night toast, the moon and "Öö · 0:59".
  - `g7_25_english_chosen_in_menu.png`: the language list after English was chosen.
  - `g7_26_desert_heat_hurt.png`: the desert line, 2 of 5 hearts and the heat toast in English.
  - `g7_27_volcano_warning.png`: the volcano warning.
  - `g7_28_volcano_erupting.png`: "VULKAAN PURSKAB!".

## Tests (third slice)

16 tests in `tests/run_tests.gd`; with the first two slices the file has 48 tests and 12,804 checks, all passing.

- `test_hud_golden_present`, `test_hud_sources_unchanged`: the case counts, Node 22, the four 0.6 files have the recorded sha256, and the 10 copied pieces name lines of `game.js`.
- `test_hud_texts_match_browser`: 14 pieces of text in each language, the volcano warning, the six tool names, and the points, level and protection lines.
- `test_max_health_matches_browser`, `test_hud_cases_match_browser`, `test_hud_findings`: the most hearts and the whole HUD for the 116 cases, and findings 7 and 14 with the clock, overlay and prompt cases.
- `test_refresh_cases_match_browser`, `test_tool_cycle_matches_browser`, `test_tool_select_matches_browser`: the 20 refresh cases (findings 4 and 6), the 72 cycling cases and the 10 selecting cases with their toast.
- `test_toast_countdowns_match_browser`, `test_toast_findings`: the 16 scripts; at each of the 2,666 steps the toast's shown state, its time, the flash and the protection are the same doubles as 0.6's (finding 1).
- `test_controller_line_matches_browser`, `test_tracker_writes_match_browser`: the text and the number of writes after each read (finding 8), and the tracker's cache cleared by a language change.
- `test_hud_route_present`, `test_hud_route_replay`, `test_hud_route_findings`: the three browser runs. At each of the 58 recorded steps:
  - the module computes the HUD and the refresh lines from the game's values the browser recorded, and they are compared with the page;
  - the food bar width and the overlay are compared as Chromium keeps them: at most 6 significant digits and at most half a unit of the 6th digit from what 0.6 writes;
  - the toast shows exactly while its time is above 0, with the text written last;
  - the module's toast, fed the same notifies and the game time between steps, has the browser's time left to within 1e-9 s;
  - the controller line and the tracker match the browser's texts and write counts;
  - after LB and RB, the module's tool is the browser's.
  `test_hud_route_findings` checks findings 2, 3, 5, 8, 9, 12, 13 and 14 on the recorded steps.

Mutation check: 40 changes to `hud_rules.gd`, each in its own copy of the package, with the full test file run on each. 40 of 40 were caught, each with 1 to 172 failed checks. In the first run of the check two were missed, "the volcano line indoors too" and "the desert line indoors too", because no case put Simm indoors on volcano or desert ground; the two cases were added to the golden file and both were then caught. The changes:

- The toast at 3.5 s; night at 290 s and only after 300 s; the overlay full at a flash of 0.5; stacks of 10 in the bag; the volcano warning at 210 s and the eruption at 230 s; the eruption clock not repeating.
- A part heart shown empty; the guardian adding 2 hearts; the charm adding none; the hearts label in Godot's number text.
- The food text and the clock rounded down; the food bar width rounded; the Estonian day label in English; the English clock saying "Daytime".
- The volcano and desert lines indoors; the speed line rounded down; the animal friend line showing the speed time; the effect lines on one row; the protection line rounded down; the overlay held at 1; the prompt shown in a menu; the hurt mark following the protection.
- A selected tool never shown locked; the bag counting whole stacks only; one point in the singular; the points mark at 0 points; no text when the journal is done; cycling stopping on a locked tool; a locked tool selectable.
- A new toast adding to the time left; the toast hiding only below 0; the flash going below 0.
- The controller line and the tracker written every frame; a language change keeping the tracker cache; the page starting the controller line in English.

## Run (third slice)

From the repository root, the golden file with Node 22:

```bash
node gameplay/GAME-007/fixtures/browser_hud.mjs
```

Then the route, with Playwright and its Chromium. It reads the desert and volcano points from `browser_hud.json`:

```bash
node gameplay/GAME-007/fixtures/hud_route.cjs
```

The tests are the same command as for the first slice.

## What was looked at directly and what was not (third slice)

Looked at directly: `src/game.js`, `src/model.js`, `src/i18n.js` and `src/index.html` at the hashes in the golden file; browser 0.6 in headless Chromium 158 on Linux in 3 runs, recorded twice; the 7 screenshots.

Not looked at:

- Windows, the PC, a physical controller and family play were not run.
- The HUD at other window sizes than 1280 × 720.
- The frame counts in finding 1 come from Node with fixed frame times. The browser runs read the time left, not each frame.
- Sound.

Evidence and opinion: the findings are evidence from 0.6's code and the recorded runs. "Possible changes" below is opinion.

## Not in this package (third slice)

- The prompt's text and its target: GAME-004B (G4B-13). The build panel: GAME-005C. The area name: GAME-006 fifth slice. The tracker's text and which request it follows: GAME-006 (G6-23, G6-86). The text of each toast: the package that raises it. The tool and item art.
- Death and the morning: GAME-005. One zombie hit took a heart in the camp run; the run ends before Simm is down, since `openModal` returns at once while Simm is down (`:283`) and the language list could not be opened. The HUD with Simm down is checked in Node only.
- A demo scene.

## Possible changes (third slice; not 0.6, not built)

- Use the singular for one point: "1 OSKUSPUNKT" and "1 SKILL POINT" (finding 4).
- Hide the prompt line when a menu opens (finding 3). At 1280 × 720 the menus cover it, so this matters only if a PC menu leaves the HUD visible.

## Limitations and questions for Codex (third slice)

- Does the PC port keep the toast's count in game time, so that it holds in menus (finding 2), and the plural after 1 (finding 4)? Fable has not seen the PC HUD.
- The route ran at one window size and in Chromium only; finding 5 is about Chromium's style values and says nothing about the PC.

## Rollback (third slice)

Check out `gameplay/GAME-007/` and `gameplay/COVERAGE.md` from `5d3c861`, and delete `hud_rules.gd`, `fixtures/browser_hud.mjs`, `fixtures/browser_hud.json`, `fixtures/hud_route.cjs`, `fixtures/hud_route.json` and `evidence/g7_22` to `g7_28`.

# Fourth slice: the pointer, key up, blur, the camera turn, the chest menu and the whale game

The hourly check took this slice at 04:06 UTC on 20 Dec (receipt `7b9a208`, scope corrected in `c37697c`), when Codex's tip was still `878a7bf`. It is `AFTER_ART.md` item 7 again: the input.

The gap this slice closes: G7-24 covers the keys and the pad in nine states, with Ctrl as the only modifier tried. No row covered:

- the pointer on the canvas and on menu buttons;
- key up, blur, a hidden page and pagehide;
- Alt and Meta;
- the camera turn's own step, refusal and toast;
- the pad and the keys in the chest menu and the whale game.

This slice has one new portable module, two branches added to the second slice's `options_rules.gd`, a golden file from 0.6's own code, a route played in browser 0.6 by mouse, keyboard and a synthetic pad, and headless tests that replay both. There is no demo scene: the route's 4 screenshots show the real screens.

## What 0.6 has (fourth slice)

- **Modifiers** (`src/game.js:526`). With Ctrl, Alt or Meta held, keydown returns before anything else: no action, the key is not held and the page default is not prevented.
- **Key up** (`:534`). Any key up writes `false` for that key. Space up also clears `whaleHeld` and calls `endAction`, in every state.
- **Blur, a hidden page and pagehide** (`:535`). Blur empties the keys, drops the bow's charge and saves. A visibility change does the same and sets the frame clock `last` to 0, and saves only when the page is hidden. pagehide only saves.
- **The pointer point** (`:536`). The client point, scaled from the canvas box to the world view and offset by `cam`. Outdoors it is turned back by the camera (`model.js:125`) and then lifted three times by the height under it times 12 (`model.js:114`). In a cave or a room there is no turn and no height.
- **Pointer move** (`:539`). A move with no movement does nothing. Otherwise the mouse becomes the input, the aim is the unit vector from Simm to the point (length 0 counts as 1), Simm faces the side when the aim is more than 0.15 to it, and the point is kept as `canvas._pointer`.
- **Pointer down, up and cancel** (`:540`). A press does nothing before the start, in a menu or with Simm down. Otherwise the mouse becomes the input, the canvas takes the focus and the pointer, and the press places at the point while building or else calls `beginAction`. pointerup is `endAction` itself. pointercancel drops the charge.
- **The menu buttons' pointer move** (`:162`). Moving over a button that is not the focused one focuses it without scrolling; a move with no movement does nothing.
- **The camera turn** (`:60`). In a cave or a room it is refused with no toast. Otherwise the camera steps by one of four views, the pointer point is forgotten, the scene is drawn and the toast says "Vaade: " and the view's name, then " · Z/V või D-pad ←/→". Z and d-pad left turn by −1, V and d-pad right by 1.
- **The whale game and the chest menu** (`:529`, `:550`, `:561`, `:562`). In any menu, each pad read sets `whaleHeld` from RT or a held Space key. During the whale game, Space down sets `whaleHeld` and does nothing else, and A presses no button. In the chest menu X moves the focused stack.

## Trace table (fourth slice)

| Part | 0.6 source | Module | Evidence |
|---|---|---|---|
| Alt and Meta | `game.js:526` | `Options.key` (one flag for Ctrl, Alt and Meta) | 792 Node cases; Alt+Z, Meta+V, Alt+4 in the browser |
| Key up | `game.js:534` | `key_up` | 12 Node cases; Space up with the bow in the browser |
| Blur, hidden, shown, pagehide | `game.js:535` | `blur`, `visibility_change`, `page_hide` | 12 Node cases; 4 dispatched events in the browser |
| The pointer point | `game.js:536`; `model.js:114`, `:125` | `pointer_world`, `rotate_vector` | 480 Node points and 48 quarter turns; 9 browser moves |
| Pointer move | `game.js:539` | `pointer_move` | 98 Node cases; 9 browser moves |
| Pointer down, up, cancel | `game.js:540` | `pointer_down`, `pointer_up`, `pointer_cancel` | 6 states in Node; 3 presses and 1 dispatched cancel in the browser |
| Menu buttons by pointer | `game.js:162` | `menu_pointer_move` | 5 Node cases |
| Camera turn | `game.js:60` | `rotate_camera` | 60 Node cases; 5 turns and 2 refusals in the browser |
| Chest menu and whale game | `game.js:529`, `:550`, `:561-562` | `Options.key`, `Options.pad_frame` (`whale_playing`, `whale_held`) | 198 key and 78 pad cases, 5 RT reads in Node; the cave and whale runs |

## Findings (fourth slice)

"Browser" means browser 0.6 in headless Chromium 158; "Node" means 0.6's own code run in Node 22.

1. With Alt or Meta held, no key acts, is held or has its default prevented, in all 12 states and 33 key codes (792 of 792 cases, Node). In the browser Alt+Z and Meta+V left the camera at 1 with no toast, and Alt+4 left the hand selected.
2. Key up writes `false` for every key, pressed before or not, so the key table keeps every key it has seen (Node: KeyQ false after a key up with no key down). In the browser the table held AltLeft and MetaLeft as `false` after the Alt and Meta presses.
3. Space up calls `endAction` on the title and in menus too, and lets go of the whale (Node). With the bow drawn 0.65 s, Space up shot one arrow (browser).
4. Blur with the bow drawn drops the charge: after a blur with Space held and the charge at 0.47 s, the charge was empty, letting go of Space shot nothing, and the save was written once (browser). Blur keeps `last` and does not pause (Node and browser).
5. A hidden page empties the keys while the key is still physically down. With W held, Simm walked from x 1200 to 1142.25; after the hidden page Simm stood at 1140.4965 for the next 0.4 s with W still down (browser). The hidden page wrote the save once and set `last` to 0; the shown page set `last` to 0 and wrote nothing; pagehide wrote once and kept the keys (browser, each read in the same call as the dispatch).
6. pointercancel drops the charge and writes nothing; the mouse up after it shot nothing (browser).
7. pointerup calls `endAction` with the pointer event in every state; `endAction` (`:401`) reads no parameter, so the event has no effect (Node).
8. A pointer press with the hand called `attack`, which sets the swing to 0.2 s and the action cooldown to 0.35 s; the read 0.15 s later found 0.05 s and 0.2 s, and the canvas had the focus (browser). The press does nothing on the title, in a menu or with Simm down (Node).
9. A pointer on Simm's own point aims 0, 0 (Node). The aim keeps its last value when the pointer does not move.
10. Chromium's first mouse move reports the whole distance from 0, 0 as movement: the move to 640, 360 came with movement 640, 360 (browser). Every move in the route had movement, so none was skipped.
11. Outdoors the pointer point is lifted by the height under it. The 480 Node points cover heights 0 to 9; the module with GAME-006's terrain (`fixtures/real_terrain.gd`) gives the same 480 points, bit for bit. The camp route points were all at height 0.
12. In the cave the camera turn is refused with no toast: Z and d-pad right left the camera at 1 (browser). The pointer point in the cave was not turned, at camera 1 (browser).
13. A camera between views turns by 1 and names the view "undefined": 1.5 turned to 0.5 or 2.5 with the toast "Vaade: undefined" and the tail (Node). Only a save can hold such a camera (G7-02).
14. During the whale game Enter calls `activateMenu`, which finds no shown button, because the start button is hidden (`:610`, `:160-161`), so nothing happens (browser). Pad A presses nothing there (Node and browser).
15. RT and Space raise the whale marker by 0.72 a second and it falls by 0.48 a second when let go (`model.js` `whaleStep`): RT held 0.5 s took it from 0 to 0.36, and let go 0.5 s back to 0.12 (browser).
16. `whaleHeld` is set from RT or Space in every menu, not only the whale's: RT in the chest menu set it (Node and browser). It has no effect there, since the whale game runs only in the whale menu (`:615`).
17. Escape during the whale game closes the menu and leaves the game object at status `playing` (browser). The next press at the whale makes a new game (`:637`).
18. Pad X in the chest menu moved the focused stack, 12 wood, into the chest and wrote the save once (browser, screenshot `g7_31`).

## Files (fourth slice)

- `input_rules.gd`: the rules as static functions (`rotate_vector`, `pointer_world`, `pointer_move`, `pointer_down`, `pointer_up`, `pointer_cancel`, `menu_pointer_move`, `key_up`, `blur`, `visibility_change`, `page_hide`, `rotate_camera`) and the camera toast's texts in Estonian and English. Points are pairs of floats, not `Vector2`, which is single precision. The height is the caller's: `pointer_world` takes a Callable.
- `options_rules.gd` (second slice, in REVIEW) gained two fields and two branches for this slice: `whale_playing` and `whale_held`; in `key`, Space during the whale game sets `whale_held` and returns; in `pad_frame`, each read in a menu sets `whale_held` from RT or a held Space, and A presses a button only when the whale game is not playing. The 48 tests of the first three slices pass unchanged.
- `fixtures/browser_input.mjs` and `fixtures/browser_input.json`: the golden file. Node 22, no packages, no network. `src/model.js` and `src/i18n.js` are imported; 34 pieces of `src/game.js` are copied at run time as exact text, each found once (the second slice's 26 and 8 new ones; their lines are in the file's `copied` field). Each `heightAt` call is listed with its point and its height. The header of the `.mjs` names every stand-in. It holds 792 modifier cases, 198 key and 78 pad cases in the chest menu and the whale game, 5 RT reads, 12 key up and 12 focus cases, 60 camera cases, 480 pointer points, 48 quarter turns, 98 pointer moves, 6 button states, 5 menu pointer cases and the texts. Two runs gave the same bytes (417,997 bytes, sha256 `6a25a5fd…5c87`). Every number that is not a whole number is also listed in an `f64` table (1,033 entries).
- `fixtures/input_route.cjs` and `fixtures/input_route.json`: the route in browser 0.6, in headless Chromium 158 (158.0.8127.36) on Linux, with Playwright's mouse and keyboard and one synthetic standard pad. The repository is served on a local port with one read-only line appended to the served copy of `src/game.js`. A listener on the canvas logs each pointer move, a MutationObserver lists the toast texts, and `Storage.setItem` is wrapped to count the save's writes. Four events are dispatched by the script, since headless Chromium does not lose the focus or hide the page: blur, the visibility change (hidden, then shown), pagehide and pointercancel. For these four, the state just before and just after is read in the same call as the dispatch, so no frame runs in between. The prepared saves are the version 6 save from `browser_saves.json` (title case `save_pad_a`) with the fields each run names changed. 3 runs, no page errors:
  - `camp_mouse_et`: 71 inputs, 34 recorded steps;
  - `cave_chest_en`: 24 inputs, 10 steps;
  - `whale_et`: 24 inputs, 10 steps.
  The route was recorded twice after its last change and both recordings pass the replay; the second is committed (124,124 bytes). It has its own `f64` table.
- `evidence/`: four 1280×720 screenshots from the route.
  - `g7_29_pointer_aim_camp.png`: the camp at camera 0 after the fourth pointer move, with the welcome toast.
  - `g7_30_camera_turn_toast.png`: the camp after Z, camera 3, with the view toast.
  - `g7_31_cave_chest_menu.png`: the first chest of the forest cave in English, 12 wood focused.
  - `g7_32_whale_game_started.png`: the whale game after A started it, in Estonian.

## Tests (fourth slice)

19 tests in `tests/run_tests.gd`; with the first three slices the file has 67 tests and 13,690 checks, all passing.

- `test_input_golden_present`, `test_input_sources_unchanged`: the case counts, Node 22, the four 0.6 files have the recorded sha256 (`game.js` the same as the second slice's), the 34 copied pieces name lines of `game.js`, and 8 of them start with the expected text.
- `test_modifier_cases_match_browser`: the 792 Alt and Meta cases through `Options.key` with its modifier flag (finding 1).
- `test_menu_key_cases_match_browser`, `test_menu_pad_cases_match_browser`: the 198 keys and 78 pad reads in the chest menu and the whale game, with `whale_held`, and the 5 RT reads on one whale game.
- `test_keyup_and_focus_match_browser`: key up, blur, hidden, shown and pagehide (findings 2 to 5), and the same result in each of the three states.
- `test_camera_cases_match_browser`, `test_input_texts_match_browser`: the 60 camera cases with their toasts (findings 12, 13) and the texts in both languages.
- `test_rotate_vector_matches_browser`, `test_pointer_world_matches_browser`: the 48 quarter turns, and the 480 points to the bit, each height asked at 0.6's point and in 0.6's order, then again with the real terrain's heights (finding 11).
- `test_pointer_move_matches_browser`, `test_pointer_buttons_match_browser`, `test_menu_pointer_matches_browser`: the 98 moves, the 6 button states (finding 7) and the 5 menu pointer cases.
- `test_input_findings`: findings 2, 3, 4, 9, 12, 13, 14, 16 and 18 on the golden cases.
- `test_input_route_present`, `test_input_route_pointer`, `test_input_route_camera`, `test_input_route_keys_and_buttons`, `test_input_route_chest_and_whale`: the three browser runs.
  - Each of the 9 moves the canvas saw goes through `pointer_world`, with the real terrain's heights, and `pointer_move`; the aim, the face and the kept point are compared with the browser's doubles.
  - Each Z, V and d-pad turn goes through `rotate_camera`; the camera, the toast written and the forgotten pointer are compared. The Alt and Meta presses go through `Options.key`.
  - The bow by Space and by mouse, the hand press, and the four dispatched events are compared with the module's results (findings 3 to 6, 8).
  - The chest menu and the whale game go through `Options.key` and `Options.pad_frame` (findings 14 to 18).

Mutation check: 44 changes, 39 to `input_rules.gd` and 5 to the whale branches in `options_rules.gd`, each in its own copy of the package, with the full test file run on each. 44 of 44 were caught, each with 1 to 527 failed checks. The first run of the check was stopped after "Simm turns at an aim of 0.1" was missed, since no pointer move had an aim between 0.1 and 0.15 to the side. Three moves near that edge (aims 0.119, 0.148 and 0.158 to the side) and the 48 quarter turns were added to the golden file, one change was added for the turns, and the check was run again from the start; the change was then caught with 7 failed checks. The changes:

- The pointer point: the height lifting 10 px a step; two height passes; the turn the wrong way; quarter 1 turned the wrong way; a part turn rounded to a whole turn; the turn and the heights also indoors; the canvas left edge ignored; the canvas height used for x.
- Pointer move: Simm turning at an aim of 0.1, and at any aim; the face left and right swapped; the aim on Simm not a number; a move with no movement still aiming; only a sideways move counting; the point not kept.
- The buttons: a press acting in a menu or with Simm down; no pointer capture; a press while building starting the action; pointercancel keeping the charge; pointerup saving; the menu pointer acting with no movement or on the focused button.
- Key up and focus: key up forgetting the key; Space up keeping the whale held; every key up ending the action; blur keeping the keys or resetting the frame clock; a shown page saving; a hidden page keeping the frame clock; pagehide emptying the keys.
- The camera: turning in a cave; keeping the pointer point; a camera between views named as north, or rounded; the turn without the added 4; the English view word; the English toast without the d-pad.
- The whale branches in `options_rules.gd`: Space in the whale game pressing the button; Space holding in the whale menu before the game; RT holding only in the whale menu; a held Space key not holding; A pressing the button in the whale game.

## Run (fourth slice)

From the repository root, the golden file with Node 22:

```bash
node gameplay/GAME-007/fixtures/browser_input.mjs
```

Then the route, with Playwright and its Chromium:

```bash
node gameplay/GAME-007/fixtures/input_route.cjs
```

The tests are the same command as for the first slice.

## What was looked at directly and what was not (fourth slice)

Looked at directly: `src/game.js`, `src/model.js`, `src/i18n.js` and `src/index.html` at the hashes in the golden file; browser 0.6 in headless Chromium 158 on Linux in 3 runs, recorded twice after the last change to the route; the 4 screenshots.

Not looked at:

- Windows, the PC, a physical controller, a physical mouse and family play were not run.
- A real loss of focus, a real hidden page and a real pointer cancel: the script dispatched these four events. The listeners ran as they would, but what a browser does around a real one (the order of events, frames while hidden) was not seen.
- A press while building in the browser: the place call at the pointer is checked in Node only.
- Heights above 0 under the pointer in the browser: the route's outdoor points were at the camp.
- Touch and pen input; other window sizes than 1280 × 720.

Evidence and opinion: the findings are evidence from 0.6's code and the recorded runs. "Possible changes" below is opinion.

## Not in this package (fourth slice)

- What each call does: the action and the bow (GAME-004D), placing (GAME-005C), the whale game's rules (GAME-006), the chest's stack moves (GAME-006 sixth slice), the menus (their packages).
- The keys and the pad in the nine states of G7-24, and the view, bag and tab keys and the pad's art gate: G7-24.
- The draw that follows a camera turn, and how `cam` follows Simm.

## Possible changes (fourth slice; not 0.6, not built)

- Pause on blur or a hidden page (finding 5). 0.6 empties the keys but keeps the game running, so night and its zombies go on while the window is in the background.
- Round the camera when a save is read, so a camera between views cannot reach the toast (finding 13).

## Limitations and questions for Codex (fourth slice)

- Does the PC port read a pointer at all, and if it does, does it follow 0.6's point (finding 11) and the 0.15 face turn? Fable has not seen the PC input code.
- `options_rules.gd` changed after its REVIEW delivery; the change adds the whale branches and leaves the 48 earlier tests passing. If Codex has reviewed the second slice already, the diff in this slice's commit is what to look at.

## Rollback (fourth slice)

Check out `gameplay/GAME-007/` and `gameplay/COVERAGE.md` from `c37697c`, and delete `input_rules.gd`, `fixtures/browser_input.mjs`, `fixtures/browser_input.json`, `fixtures/input_route.cjs`, `fixtures/input_route.json` and `evidence/g7_29` to `g7_32`.

## Fifth slice: localization and accessibility

Written by Fable (Claude production session). The hourly check took this slice at 05:06 UTC on 20 Dec, when Codex's tip was `878a7bf` and the fourth slice was in REVIEW. `AFTER_ART.md` item 7 names "accessibility, localization" among GAME-007's fixtures.

The gap this slice closes: the second slice covered the language store and the picker (G7-17), and each slice compared its own texts (G7-26, G7-39). No package covered how `tr` turns a text into English, which texts it misses, or what the page gives a screen reader and shows a keyboard or pad user.

This slice has two portable modules, a golden file from 0.6's own code, a route played in browser 0.6 by a synthetic pad, the keyboard and clicks, and headless tests that replay both. There is no demo scene: the route's 5 screenshots show the real screens.

## What 0.6 has (fifth slice)

- **The phrase table** (`src/i18n.js:1-522`): 584 Estonian phrases with their English text, counted in Node. Two `Object.assign` blocks add phrases after the main table. Three keys are written twice (`kasuta`, `Kasuta`, `Sisustus`).
- **tr** (`i18n.js:530-537`). In Estonian it returns the text unchanged. In English it cuts the text at tags (`/(<[^>]*>)/g`), keeps every piece that starts with `<`, and replaces each phrase of the table in the other pieces:
  - longer phrases first (the keys sorted by length, the table's order kept between keys of the same length);
  - a phrase counts only when the characters before and after it are not letters (`\p{L}`);
  - case-sensitive, left to right, and a replaced phrase is not read again.
  The tagged template form joins its pieces and arguments first and then translates the whole text. A cache of up to 1,500 texts saves time and does not change results.
- **localizedData** (`i18n.js:538-545`): every string field of a record gets a getter that runs `tr` at each read; other fields are the same objects as in the source. `game.js:5-6` uses it for the item names, tools, recipes, skills, crops, NPCs, forage, quest steps and the first pickaxe step.
- **The static copy** (`game.js:17-22`): every text node of the body outside script, style and canvas, every `aria-label` and `title`, and the page title are kept as their Estonian source and run through `tr` at each language change. Then the page's `lang` is set to the game's language and the title's language buttons get `aria-pressed`. `index.html` itself says `lang="et"`.
- **The accessibility attributes**:
  - menu tabs (`game.js:59`): role `tab`, `aria-selected`, tabIndex 0 on the open tab and -1 on the others, drawn only for the six main menus, inside `nav` role `tablist`;
  - tool slots (`:210`): `title` and `aria-label` are the tool's name, `aria-pressed` is the tool in hand;
  - bag slots (`:69`): `aria-label` is the item's name and the stack's count, at most 20 (`model.js:3`);
  - the bag's feedback line (`:65`): role `status`, `aria-live` polite; the recipe's state line (`:259`): role `status`; `#toast` and `#protectionStatus` (`index.html`): role `status`;
  - recipes (`:278`): `aria-disabled` and `data-available` from the recipe's blocking reason; filters (`:275`) and language rows (`:289`): `aria-pressed`;
  - skills (`:304`): `aria-label` is the skill's name; hearts (`:486`): the label of the third slice's `hearts_label`;
  - icons: item icons are canvases or svgs with `aria-hidden` (`:231`), as are the title portrait (`index.html`), the NPC portraits (`:605`) and the dioramas (`:682`).
- **The focus outline** (`src/style.css:2`, `:7`, `:61`): `button:focus-visible,.pad-focused{outline:3px solid #f7d678!important;outline-offset:3px}`, a later `.pad-focused` rule with `#f2d787` and offset 2 px, the pause grid's `#f6d58b`, the recipe's `#ffe6a1` with offset 0, and `canvas{outline:none}`.
- **Reduced motion** (`style.css:16`): one rule, `.intro-art canvas{animation:none}`. `game.js` does not read the setting.

## Trace table (fifth slice)

| Part | 0.6 source | Module | Evidence |
|---|---|---|---|
| Phrase table and order | `i18n.js:1-522`, `:526` | `I18n.Table` (`keys`, `order`, `by_first`, `contained_pairs`) | 584 table cases, the order, 250 pairs where one key holds another |
| tr | `i18n.js:530-537` | `tr_text`, `tr_parts`, `translate`, `split_tags`, `replace_phrases` | 76 designed cases (40 of them longest first); 384 texts of `game.js`; 337 strings of `model.js` |
| localizedData | `i18n.js:538-545` | `localized` | 3 Node cases |
| setLanguage | `i18n.js:529` | `Options.set_language_value` (second slice) | 6 Node cases |
| Static copy and page language | `game.js:17-22`; `index.html` | `tr_text`, `A11y.page_lang` | 177 text nodes, every label and title, and the page title in 3 pairs of title steps |
| Menu tabs | `game.js:59` | `A11y.tabs` | 48 shown tabs in 8 steps, none in 22 others |
| Tool slots | `game.js:210` | `A11y.tool_slots` | 180 slots in 30 steps |
| Bag slots and live regions | `game.js:65`, `:69`, `:259`; `model.js:3` | `bag_labels`, `STACK_SIZE`, `STATUS_IDS`, `STATUS_CLASSES`, `LIVE_POLITE` | the bag and bench steps in both languages; every role `status` in 30 steps |
| Recipes and filters | `game.js:275`, `:278` | `recipe_attrs`, `filter_pressed` | 17 recipes and 3 filters in each language |
| Skills, language buttons, hearts | `game.js:22`, `:304`, `:486` | skill names from the golden file, `language_pressed`, `Hud.hearts_label` | 13 skills in each language; the title steps; every started step |
| Focus outline | `style.css:2`, `:7`, `:61` | `FOCUS_BUTTON`, `FOCUS_RECIPE`, `PAD_FOCUSED_UNFOCUSED`, `outline` | 12 focused and 8 hidden pad-focused elements; the canvas; 2 clicked buttons |
| Reduced motion | `style.css:16` | `title_art_animation` | 30 steps, the setting on in 4 and off in 26 |
| The fuel button | `game.js:277` | `tr_parts` | 4 fire steps |

## Findings (fifth slice)

"Browser" means browser 0.6 in headless Chromium 158; "Node" means 0.6's own code run in Node 22.

1. The fire's fuel button stays half Estonian in English. `game.js:277` writes `tr` of "Lisa 1 puit · Kütust: N s". The table has "Lisa 1 puit · süüta tuli" but no "Lisa 1 puit", so English shows "Lisa 1 puit · Fuel: 29 s" (browser, screenshot `g7_37`; Node with 7 s).
2. Of the 384 texts `game.js` passes to `tr` (357 literal and 27 tagged templates), 6 English results keep a source word of three letters or more that no English text of the table uses (Node):
   - the fuel button (finding 1);
   - the help page's two headings, "Liikumine" and "Seljakott" (`:310`, already G7-27);
   - "Eesti", the language's own name, on the language list and in the pause grid (`:289`, `:290`);
   - "min", which is also English (`:580`).
   No English result has an Estonian letter (õ, ä, ö, ü, š, ž). Words of one or two letters are not looked at.
3. Of the 337 strings `localizedData` translates, 109 stay exactly as written: 103 identifiers and the 6 NPC names. None has an Estonian letter in English (Node).
4. 170 of the 337 are identifiers or icons (`id`, `branch`, `requires`, `gear`, `output`, `item`, `icon`). They go through `tr` too, because every string field gets a getter, and none changes today (Node).
5. A phrase counts only between characters that are not letters in Unicode: "IDAS", "xIDA" and "ÕIDA" stay; "IDA1", "_IDA_", "-IDA-" and an emoji before it give "EAST". Matching is case-sensitive: "ida" stays (Node).
6. A text that starts with `<` and has no `>` is kept whole: "<3 IDA" stays in English, while "a < IDA" gives "a < EAST" (Node). None of the 384 texts is such a text: 17 start with `<`, and all of them have tags.
7. The template form translates after joining, so an argument that is a phrase is translated too: the pieces "", "" with the argument "IDA" give "EAST" (Node).
8. The page's `lang` is "et" in `index.html`. After load it was "en" with nothing stored and "et" with "et" stored, and it followed each language click (browser).
9. On the title, the English text of every one of 59 text nodes, every `aria-label` and `title`, and the page title is `tr` of the same node in Estonian, in 3 pairs of steps (177 nodes, browser). The one exception is the day label, which `updateHUD` writes in each language itself (third slice, 3 nodes). Names and key labels stay the same, for example "EN / ET", "Y" and "I / View".
10. The play area canvas has the keyboard keys as its label. In English it is "WASD move, E interact, Space use tool, I backpack, B build, K skills." It names no pad button (browser).
11. Tab on the title puts the keyboard focus on the play area canvas, which shows no outline, because of `canvas{outline:none}` (browser).
12. Every focus outline shown was 3 px solid rgb(247, 214, 120) (`#f7d678`): offset 3 px, and 0 px on a recipe (12 focused elements, browser, screenshots `g7_34` and `g7_36`). The pause grid's own `#f6d58b` and the recipe's `#ffe6a1` never show, because the outline at `style.css:2` is `!important`.
13. A title language button clicked with the mouse had the focus and showed no outline (browser). This is Chromium's focus-visible rule.
14. After B or Escape closes a menu, the last pad-focused element keeps the class while hidden, so nothing shows (8 cases, browser). Its outline is then rgb(242, 215, 135), offset 2 px (0 px on a recipe).
15. Menu tabs had role `tab`, `aria-selected` and tabIndex 0 or -1 in the bag, bench and skills steps (48 tabs). The pause and fire menus had no tabs. No element has role `tabpanel` (browser).
16. A locked tool slot is a button with the class `locked` only: it is not disabled and has no `aria-disabled`, so its label and `aria-pressed` read like an owned tool's (browser: Pickaxe, Bow, Torch and Fishing rod).
17. `aria-disabled` was the opposite of `data-available` on all 17 recipes in each language. With 2 herbs only plant fibre was open, and the owned stone axe was `aria-disabled`. The recipe's state line read "Ready to craft" with role `status` (browser).
18. The bag slots read "Wood 9" and "Herb 2". The bag's feedback line is the only element with `aria-live`; the toast and the protection line have role `status` (browser).
19. With Chromium's reduced-motion setting on, `matchMedia` read true and the title art's animation was `none`; with it off, `title-float` (browser). That is the only rule for the setting (source).
20. In both fire runs the hearts read 4 / 5 with the protection label, which matches the third slice's `hearts_label`. Simm stood 16 px from the fire's centre; why a heart was lost was not traced.

## Files (fifth slice)

- `i18n_rules.gd`: the class `Table`, made from the table's pairs: `tr_text`, `tr_parts`, `translate`, `split_tags`, `replace_phrases`, `localized`, `judge` (the golden file's look at a result) and `contained_pairs`. The letter test is Godot's RegEx `\p{L}`, cached per character. The table is data: the pairs are in the golden file.
- `a11y_rules.gd`: the attribute rules (`page_lang`, `tabs`, `tool_slots`, `bag_labels`, `recipe_attrs`, `filter_pressed`, `language_pressed`), the live regions, the focus outlines as Chromium computes them, and `title_art_animation`.
- `fixtures/browser_i18n.mjs` and `fixtures/browser_i18n.json`: the golden file. Node 22, no packages, no network. `src/i18n.js` and `src/model.js` are imported; the table is read from `i18n.js`'s own text; `localStorage` is a stand-in that records writes. It holds the table and its order, the 3 repeated keys, 584 table cases, 250 containing pairs, 76 designed `tr` cases with the look at each English result, 384 texts of `game.js` (each `${}` filled with "7"), the 12 `tr` calls with other arguments (listed by line, not run), 337 data strings, 3 `localizedData` cases, the cache flags and 6 `setLanguage` cases. Two runs gave the same bytes (295,598 bytes, sha256 `f28da6cd…cbdd`).
- `fixtures/a11y_route.cjs` and `fixtures/a11y_route.json`: the route in browser 0.6, in headless Chromium 158 (158.0.8127.36) on Linux, with one synthetic standard pad and Playwright's keyboard and clicks. Serving is as in the fourth slice: one read-only line appended to the served copy of `src/game.js`. Each step reads the page: `lang`, the title, every element with a role, an `aria-*` attribute, a tabindex or a title, the focused and pad-focused elements with their computed outline, `matchMedia` and the title art's animation, and on the title every text node. 5 runs, no page errors:
  - `title_reduced_en`: nothing stored, reduced motion on; 4 steps (the title, Tab, a click on Eesti, a click on English);
  - `bench_et`, `bench_en`: the `save_pad_a` save at the camp bench (1027, 952) with 2 herbs added; 10 steps each (the title, A, A at the bench, d-pad down, B, View, RB four times, B, Menu, Escape);
  - `fire_en`, `fire_et`: the same save with a fire at tile (37, 30) with 30 s of fuel and Simm at (1200, 992); 3 steps each.
  The route was recorded twice after its last change. The two differ only in the clock text (4:59 or 5:00) and the fuel (29 or 30 s); both pass the replay, and the second is committed (834,805 bytes, sha256 `776d998e…af27`).
- `evidence/`: five 1280×720 screenshots from the route.
  - `g7_33_title_english_reduced_motion.png`: the title in English with reduced motion on.
  - `g7_34_bench_estonian_focus.png`: the bench in Estonian with plant fibre focused.
  - `g7_35_skills_english.png`: the skill tree in English.
  - `g7_36_pause_menu_focus_english.png`: the pause menu in English with "Continue adventure" focused.
  - `g7_37_fire_menu_english.png`: the fire menu in English with the fuel button focused.

## Tests (fifth slice)

14 tests in `tests/run_tests.gd`; with the first four slices the file has 81 tests and 14,869 checks, all passing, on both route recordings.

- `test_i18n_golden_present`, `test_i18n_sources_unchanged`: the counts, Node 22, the four 0.6 files at the recorded sha256 (the same as the fourth slice's), `i18n.js:526`, `:535` and `:536` as quoted above, and each repeated key written twice.
- `test_table_and_order_match_browser`: the 584 keys, their order, the 250 containing pairs, and each phrase alone in both languages.
- `test_tr_cases_match_browser`: the 76 designed cases in both languages, and the golden file's look at each English result (findings 5 to 7).
- `test_game_texts_match_browser`, `test_data_texts_match_browser`: the 384 texts and the 337 strings in both languages, and the golden file's look at each (findings 2 to 4).
- `test_localized_data_matches_browser`, `test_i18n_language_and_cache`: the 3 `localizedData` cases, the 6 `setLanguage` cases and the cache flags.
- `test_i18n_findings`: findings 1, 2, 3, 5 and 6, and the 12 lines with other `tr` calls.
- `test_a11y_route_present`: Chromium 158, the files the route read, 5 runs, 30 steps, no page errors.
- `test_a11y_static_copy`: findings 8 to 10 on the 3 pairs of title steps.
- `test_a11y_menus`: the tabs, tool slots, language buttons, hearts and live regions in each of the 30 steps, the 120 shown locked tool slots, none disabled and none with `aria-disabled`, and the recipes, filters, bag slots and skills in both bench runs (findings 15 to 18, 20).
- `test_a11y_focus_and_motion`: the outline of every focused and pad-focused element, the canvas, the clicked buttons, reduced motion in every step, and the rules in `style.css` (findings 11 to 14, 19).
- `test_a11y_fuel_text`: the fuel button in the 4 fire steps through `tr_parts` (finding 1).

Mutation check: 39 changes, 21 to `i18n_rules.gd` and 18 to `a11y_rules.gd`, each in its own copy of the package, with the full test file run on each. 39 of 39 were caught, each with 1 to 659 failed checks. The first run of the check caught 38 of 39: "the look counts two-letter words" was missed, because no recorded text keeps a source word of one or two letters. The golden file's look at each English result was added to the 76 designed cases, where "an array with arguments" gives "You have 3 ja EAST", and the check was run again from the start; the change was then caught with 1 failed check. The changes:

- The order: keys in the table's order, shortest first, or the same length in reverse.
- The letter test: none before or after a phrase; a digit counting as a letter; only ASCII letters counting.
- Tags: tags translated; a piece that starts with `<` and has no `>` translated; a `<` with no `>` after it cut as a tag.
- The languages and arguments: Estonian translated; the template form not translated; arguments left out; a null argument giving nothing; a null value giving "null"; false giving nothing; the scan reading a replaced phrase again.
- `localizedData`: nested records translated; other fields copied.
- The golden file's look: two-letter words counted; the English words ignored.
- The attributes: tabs for any open menu; every tab focusable; tab names not translated; locked tools or the tool in hand not marked; every tool slot pressed; stacks of 25; a slot for an empty item; `aria-disabled` the wrong way; every filter pressed; the language buttons swapped.
- The outline and motion: a focused recipe at 3 px; the pause menu's colour shown; a hidden pad focus keeping the focus outline; reduced motion ignored; the page language staying Estonian; the bag's feedback not live; the recipe's state line not a status.

## Run (fifth slice)

From the repository root, the golden file with Node 22:

```bash
node gameplay/GAME-007/fixtures/browser_i18n.mjs
```

Then the route, with Playwright and its Chromium:

```bash
node gameplay/GAME-007/fixtures/a11y_route.cjs
```

The tests are the same command as for the first slice.

## What was looked at directly and what was not (fifth slice)

Looked at directly: `src/game.js`, `src/model.js`, `src/i18n.js` and `src/index.html` at the hashes in the golden file, and `src/style.css` at the hash in the route; browser 0.6 in headless Chromium 158 on Linux in 5 runs, recorded twice after the last change to the route; the 5 screenshots.

Not looked at:

- Windows, the PC, a physical controller and family play were not run.
- No screen reader was run. The attributes are what the page sets, not what a screen reader says.
- Colour contrast and text size were not measured.
- The journal, build, map, NPC, chest, whale and help menus and the language list were not read in this route; the language list's `aria-pressed` is in the source only.
- The 12 `tr` calls with other arguments (`game.js:22`, `:23`, `:59`, `:123`, `:228`, `:262`, `:480`, `:605`, `:809`, `:826`, `:828`) are listed, not run in Node. Their texts come from the table or the data.
- Which letters count as `\p{L}` depends on the Unicode version of V8 and of Godot's PCRE2; every recorded case agrees.
- Other window sizes than 1280 × 720, and browser zoom.

Evidence and opinion: the findings are evidence from 0.6's code and the recorded runs. "Possible changes" below is opinion.

## Not in this package (fifth slice)

- The language store, the picker and `changeLanguage`: second slice (G7-17).
- The HUD's texts, including the day label and the hearts: third slice.
- Each menu's own texts and actions: their packages.

## Possible changes (fifth slice; not 0.6, not built)

- Add "Lisa 1 puit" to the table, or write the fuel button from two texts (finding 1).
- Mark a locked tool slot as disabled for a screen reader, or name the lock in its label (finding 16).
- Show an outline on the play area canvas when it has the keyboard focus (finding 11).
- In the port, translate only the fields that are shown, so a future phrase equal to an identifier cannot change it (finding 4).

## Limitations and questions for Codex (fifth slice)

- Does the PC port use Godot's own translation system or 0.6's phrase scan? Findings 5 to 7 only matter for the second. Fable has not seen the PC's text code.
- Should the port's focus outline keep 0.6's one shown colour, or use the per-menu colours `style.css` writes but never shows (finding 12)?

## Rollback (fifth slice)

Check out `gameplay/GAME-007/` and `gameplay/COVERAGE.md` from `7fede71`, and delete `i18n_rules.gd`, `a11y_rules.gd`, `fixtures/browser_i18n.mjs`, `fixtures/browser_i18n.json`, `fixtures/a11y_route.cjs`, `fixtures/a11y_route.json` and `evidence/g7_33` to `g7_37`.

## Sixth slice: the gap ledger

Written by Fable (Claude production session). The hourly check took this slice at 06:06 UTC on 20 Dec, when Codex's tip was `878a7bf` and the fifth slice was in REVIEW. `AFTER_ART.md` item 7 lists GAME-007's fixtures; this slice adds one that spans every package: what each row of `gameplay/COVERAGE.md` still leaves open.

The gap this slice closes: before it, COVERAGE.md had 525 rows. 290 said a plain "pass", 98 a pass with a note on the method (such as "demo" or "synthetic events"), and 72 were proposals not built. The other 65 rows qualified their status, for example "pass (mock dry run only)", "not tested" or "gap: not planned", and nothing said which part of each row was open or who could close it.

## The ledger (sixth slice)

`fixtures/gap_ledger.json` lists the 65 rows in COVERAGE.md's order, each with its exact status and the parts it leaves open. Each of the 211 parts has one kind:

- rows (128 parts): covered by other rows that pass, named by ID;
- here (1): closed in this slice by a named test;
- pc (10): needs the PC build or Codex's port;
- art (14): drawing, layout or look, not a rule;
- family (4): a decision for the family;
- design (6): design work or new content with no 0.6 rule;
- measure (1): a measurement kept for reference, not a rule;
- limit (22): a limit of the evidence that the row already names;
- open (25): nothing covers it yet; the note says who or what could.

With GAME-009, the night of GAME-008 and GAME-010 (28 December) COVERAGE.md has 676 rows: 424 say a plain pass, 110 a pass with a note on the method, 77 are proposals not built and 65 are qualified. The ledger lists 213 parts.

The ledger is written by hand in `fixtures/gap_ledger_src.py` and built by `fixtures/build_gap_ledger.py`. The tests compare it with COVERAGE.md on every run, so a row added, changed or removed later fails the tests until the ledger is updated.

## What is still open (sixth slice)

The 25 open parts are 12 distinct items:

1. A drop inside a room as a target, under 40 px (G4-18, G4-19, G4B-16, G6-112). No package replays a drop in a room.
2. What "dungeon gaps" means (G3-23). Neither `AFTER_ART.md` nor a brief defines it.
3. The speed potion in play (G4-21, G5-38). Only the factor 1.5 is tested; the HUD line is G7-32.
4. Regrowth of resources (G5-38, G5B-28, G5C-44). `regrowResources` (`model.js:152`) is not replayed by any package; only the beacon's regrowth time is (G6-87).
5. The chest menu's stack moves (G5B-28, G5C-44, G6-105, G7-54).
6. Which tile wins a tie (G6-66). No recorded load had two tiles at the same distance.
7. A on a chest with X in the same pad read (G6-77).
8. A GAME-007 demo scene (G7-16, G7-29, G7-42, G7-54, G7-70).
9. The pause menu's own scroll (G7-29). It needs a browser route with a short window.
10. The language list's `aria-pressed` in the browser (G7-64). It is read from the source only.
11. The attributes of the journal, build, map, NPC, chest, whale and help menus and of the language list (G7-70).
12. The 12 `tr` calls with other arguments (G7-70). They are listed, not run.

Items 1, 3 to 5 and 8 to 12 fit later GAME-007 slices. Items 6 and 7 are in GAME-006's module and would be a GAME-006 revision. Item 2 needs Codex's definition.

The other kinds, by row:

- pc: G3-10 (a stop inside a real save write), G4-17 (world scale and collision), G4C-12 (a physical pad), G5-37 (Codex's PC results), G6-54 and G6-80 (the order of two checks inside one world second), G7-25 (sound heard), G7-54 (touch and pen), and in G7-70 a screen reader and Godot's own translation system.
- family: G6-37 (the bucket, Kristallkuningas and the tree boss), G6-40 (keeping the release button until the bag has room) and G6-43 (the boss's health, attacks, warnings, rewards and reset).
- design: G3-20, G3-21 and G3-22 (DESIGN-004 and DESIGN-014 inputs), G4C-21 and G4E-27 (Nups's speech: 0.6 has no speech code for Nups) and G5-38 (a well: neither "well" nor "kaev" is in `src/game.js` or `src/model.js`).
- measure: G6-71 (path lengths, kept for DESIGN-004).

## Closed in this slice (sixth slice)

G5C-41 said that the fire, furnace, craft and build branches of `openModal` at `:311-335` are never reached, from source reading with no test. `test_gap_menu_branches_unreachable` now reads this from the recorded `game.js` (sha256 `99a1b7ae…46ad`, the fifth slice's file):

- `:221` sets `workbenchKinds` to the four kinds. Its 7 other uses all call `.includes(`, so nothing adds a kind.
- `renderWorkbench` (`:272-281`) has four `return` statements: `return false;` when the kind is not in the list, two inside the recipe sort's comparator, and `return true;` at the end. It has no `throw`.
- It is called only at `:289`, as `if(renderWorkbench(kind,content)){}else if(kind==='language'){`, so for the four kinds the branch chain stops at the empty block.
- `openModal` does not change `kind` between `:283` and `:289`.
- The branches at `:311` (fire and furnace), `:322` (craft away from a bench) and `:326` (the last `else`, which holds the build text at `:327`) come later in the same chain.

This shows that the four kinds never reach those branches. It does not show whether another kind reaches the last `else`. G5C-41's status is now "pass (source check in GAME-007)", and the row stays in the ledger with its one part of kind "here", because a source check is not a run.

## Files (sixth slice)

- `gap_rules.gd`: reads COVERAGE.md's rows (`parse_coverage`), checks the numbering in each package, sorts a status into pass, method note, proposal or qualified, expands ranges (`G4B-01..G4B-03` in the ledger, "G4-01 to G4-03" in the text), counts, and lists every mismatch between the ledger and the rows (`ledger_problems`). Pure functions on strings and dictionaries.
- `fixtures/gap_ledger_src.py`: the ledger as written, one Python list of parts per row.
- `fixtures/build_gap_ledger.py`: Python 3, standard library only. It checks the source against COVERAGE.md and writes the JSON only when every qualified row is listed and every row a part points at exists and passes.
- `fixtures/gap_ledger.json`: the ledger, the nine kinds, the seven method notes and the counts (35,386 bytes, sha256 `9af467de…0a2c`). Two builds gave the same bytes.

## Tests (sixth slice)

4 tests in `tests/run_tests.gd`; with the first five slices the file has 85 tests and 14,949 checks, all passing. Before this slice it had 81 tests and 14,869 checks.

- `test_gap_rules_made_up`: a made-up table of five rows with a matching ledger gives no problems, and 16 changed ledgers each give the expected problem: a row left out, a status changed, a row that passes, a row listed twice, a row not in the table, a row with no parts, a pointer at a proposal, at a qualified row, at a missing row or at its own row, a range across packages, a part naming no rows, a closing test that does not run, an open part with no note, a part with no text, and an unknown kind. It also checks ranges, the numbering, the four status classes and duplicate or short rows.
- `test_gap_ledger_present`: the nine kinds explained, the seven method notes, the counts adding up, one part closed in this slice, and some rows still open.
- `test_gap_ledger_matches_coverage`: COVERAGE.md has no ID twice, no row without six cells, numbering 1, 2, 3 in each package, and no ID named that is not a row; the ledger has no problems, its counts match, its rows are in COVERAGE.md's order, and G5C-41 names its test.
- `test_gap_menu_branches_unreachable`: the source check above.

Mutation check: 32 changes, each in its own copy of the package with its own copy of `src/` and `COVERAGE.md`, with the full test file run on each: 17 to `gap_rules.gd`, 5 to the ledger, 4 to `COVERAGE.md` and 6 to `game.js`. 32 of 32 were caught on the first run, each with 1 to 9 failed checks. A change to `game.js` also changes its hash, which six tests check; each of the 6 also failed 1 or 2 line checks in `test_gap_menu_branches_unreachable` past the hash. The changes:

- `gap_rules.gd`: method notes ignored; proposals not recognised; a pointer at a row that does not pass, or at its own row, allowed; a qualified row left out, a changed status, a row that no longer qualifies, or a row listed twice allowed; a range one short or without its zero padding; the numbering not checked; a closing test that does not run, or an empty note, allowed; ranges written in words not expanded; duplicate IDs not noted; the status read from the Test column; parts counted twice.
- The ledger: a row dropped (G7-70); a status changed (G3-10); a pointer moved to a proposal (G5C-33 to G7-15); a count changed (open parts 25 to 24); the closing test renamed.
- `COVERAGE.md`: a qualified status changed (G7-70); a row the ledger points at stops passing (G5C-33); a new qualified row; G5C-41 back to "not tested".
- `game.js`: `renderWorkbench` returning false for the fire, or returning the list's length; `openModal` ignoring the result; a kind pushed onto the list; `openModal` changing `kind`; a second call to `renderWorkbench`.

## Run (sixth slice)

From the repository root, the ledger with Python 3:

```bash
python3 gameplay/GAME-007/fixtures/build_gap_ledger.py
```

The tests are the same command as for the first slice.

## What was looked at directly and what was not (sixth slice)

Looked at directly: all 525 rows of `gameplay/COVERAGE.md` before this slice, with the 65 qualified rows read one by one; `src/game.js` lines 221 to 337 at the recorded hash; `src/model.js` for `regrowResources`, "well" and "kaev".

Not looked at:

- Windows, the PC, a physical controller and family play were not run.
- No browser was run in this slice. The open items need routes that are not recorded.
- Each "rows" part says that other rows cover that part. That was judged by reading the rows. The tests check that the named rows exist and pass, not that they cover the part.
- The split of a row into parts and the kind of each part are Fable's reading. Another reader may put a part under another kind.

Evidence and opinion: the counts, the source check and the mismatch checks are evidence. The parts, their kinds and the suggested owners are opinion.

## Limitations and questions for Codex (sixth slice)

- Items 6 and 7 are in GAME-006's module, which Fable changes only as a bounded revision. Should they be a GAME-006 revision, or wait?
- Item 2: what does "dungeon gaps" mean in G3-23?
- Should the ledger stay in GAME-007, or move to a place Codex owns once GAME-007 is accepted?

## Rollback (sixth slice)

Check out `gameplay/GAME-007/` and `gameplay/COVERAGE.md` from `5373cf0`, and delete `gap_rules.gd`, `fixtures/gap_ledger_src.py`, `fixtures/build_gap_ledger.py` and `fixtures/gap_ledger.json`.

## Seventh slice: the other menus, the language list and the pause menu's scroll

Written by Fable (Claude production session). The hourly check took this slice at 07:06 UTC on 20 Dec, when Codex's tip was `878a7bf` and the sixth slice was in REVIEW. `AFTER_ART.md` item 7 lists GAME-007's fixtures; this slice closes items 9 to 11 of the sixth slice's open list:

- item 9, the pause menu's own scroll (G7-29), which needed a browser route with a short window;
- item 10, the language list's `aria-pressed` in the browser (G7-64), which was read from the source only;
- item 11, the attributes of the journal, build, map, NPC, chest, whale and help menus and of the language list (G7-70).

## The route (seventh slice)

`fixtures/menus_route.cjs` serves `src/` from this checkout and plays browser 0.6 in headless Chromium 158 with a synthetic pad only: no keyboard and no clicks. It reads the same attributes as the fifth slice's route and, for each step, the open menu, the pad's button list (`menuCache`), the window size and the scroll of the box that holds the pad focus. It wrote `fixtures/menus_route.json`: 8 runs, 69 steps.

1. `menus_en` and `menus_et`: at the camp bench, View and RB six times (the journal, crafting, building, skills, the map and the bag again), then the pause menu, the language list, the help page and the new game question.
2. `npc_en` and `npc_et`: 35 px south of Bronkings, A.
3. `chest_en`: in front of the forest cave's first chest, A.
4. `whale_et`: in a boat 196 px from the whale, A.
5. `short_pause_en`: a 1280 × 360 window. Menu, down four times, right twice, up four times, B.
6. `map_false_en`: the bench save with `interior` set to false, as the fifth slice's route sets it. View, LB to the map, B.

Screenshots: `evidence/g7_38_map_english.png`, `g7_39_language_list_english.png`, `g7_40_npc_english.png` and `g7_41_pause_short_window_scrolled.png`.

## Rules added (seventh slice)

`a11y_rules.gd` gains the scroll rule of `focusMenu` (`game.js:170`) and the menu facts the route confirmed:

- `menu_scroll` and `menu_scroll_raw`: the box scrolls only when the pad-focused button is less than 8 px inside it, and then so that the button ends 12 px inside. The browser keeps the result between 0 and the content's height less the box's, in whole pixels.
- `pad_move_scroll`: a d-pad move that finds no button in that direction does not call `focusMenu` (`game.js:187`), so nothing moves and nothing scrolls.
- `scrolls_on_open`: every menu but help and the journal scrolls to the pad focus on opening (`game.js:338`), from the scroll it was left at.
- `MAP_LABEL`, `HIDDEN_CANVAS_IDS`, `NO_BUTTON_MENUS`, `PLAIN_BUTTON_MENUS` and `PLAIN_BAG_BUTTONS`: see the findings.

## Findings (seventh slice)

1. The tabs are the same in all six main menus as in the four the fifth slice opened: role `tab`, `aria-selected` true and tabIndex 0 on the open tab, false and -1 on the other five. 84 tabs in 14 steps, both languages (G7-72).
2. The language list's two rows have `aria-pressed` true on the language in use and false on the other, in both languages (G7-64, G7-73).
3. The map canvas's `aria-label` is "Maailmakaart" in English too. `tr()` keeps every piece that is a tag, and the table has no entry for the word; its "Maailm" (`i18n.js:516`) does not match inside a longer word (`i18n.js:526`) (G7-73, G7-75).
4. The NPC portrait has `aria-hidden`, as do the title portrait and every item icon (G7-73).
5. The journal, the map and the help page have no pad-focusable button. `focusMenu` then puts the focus on Close (`game.js:165`) (G7-73).
6. The buttons of the pause, new game, NPC, chest and whale menus and the bag's drop button carry no `role`, `aria-*`, `tabindex` or `title`: 186 of them in the recorded steps, plus 4 drop buttons. The route did not read their accessible names (G7-73, G7-75).
7. The scroll rule matches all 27 menu opens by one press and all 12 d-pad moves; 13 of those presses scrolled. Before rounding, the rule is within 0.44 px of the browser's whole pixels (G7-74):
   - building opens with its first ready recipe, the table, focused and the list scrolled 58 px;
   - Bronkings's menu opens with the housing button focused and the box scrolled 244 px;
   - crafting opens with plant fibre 5 px below the list's top. The rule asks for 7 px up and the clamp keeps it at 0, in both languages;
   - the pause menu at 1280 × 360 opens scrolled 42 px, although its first button is focused.
8. In the 1280 × 360 window the pause menu's box is 118 px tall and its six large buttons are 110 px, more than 118 less twice 8. After each move onto one of them, one edge is 3.8 to 4 px outside the box. The zoom buttons, 54 px, sit fully inside. The zoom row wraps: the default zoom button is below the other two (G7-75, screenshot `g7_41`).
9. Up from the top row finds no button, so the scroll stays at 26 px. The rule alone would give 42 px (G7-74).
10. The fifth slice's route sets `interior` to false in its prepared saves. No 0.6 code writes false: a new state has null (`model.js:9`) and leaving a house writes null (`game.js:73`). The map's marker reads `state.interior?.outside.x` (`game.js:594`), which throws on false and not on null. In `map_false_en` the map tab throws there (`extraMenu`, `game.js:594:341`), B no longer closes the map, and the pad's button list still holds the bag's three buttons (G7-75). The fifth slice's route never opened the map, and the other reads of `interior` in `game.js` and `model.js` use `?.id`, `?.level` or plain truthiness, where false and null act the same. This slice's route uses null.

## The ledger after this slice (seventh slice)

- G7-29: the part "the pause menu's own scroll" now points at G7-74.
- G7-64: now a plain pass, so it left the ledger.
- G7-70: the part on the other menus' attributes now points at G7-72 and G7-73. Two parts are new and open: the right stick's scroll of the journal, map and help pages, and a menu that opens again at a remembered scroll above 0. The route reached neither.

COVERAGE.md now has 531 rows: 295 plain passes, 99 with a method note, 73 proposals and 64 qualified. The ledger's 212 parts are 130 rows, 1 here, 10 pc, 14 art, 4 family, 6 design, 1 measure, 22 limit and 24 open. The 24 open parts are 11 distinct items: the sixth slice's items 1 to 8 and 12, and the two new ones. `fixtures/gap_ledger.json` is 35,507 bytes, sha256 `17bf859b…26f1`; two builds gave the same bytes.

## Files (seventh slice)

- `a11y_rules.gd`: the scroll rule and the menu constants above.
- `fixtures/menus_route.cjs`: the route. Its reading code is the fifth slice's with more fields.
- `fixtures/menus_route.json`: the 8 runs, with the sources' hashes, the inputs, the steps and the page errors.
- `evidence/g7_38` to `g7_41`: the four screenshots.
- `fixtures/gap_ledger_src.py`, `fixtures/build_gap_ledger.py`, `fixtures/gap_ledger.json`: the ledger update.
- `tests/run_tests.gd`: four tests.

## Tests (seventh slice)

4 tests in `tests/run_tests.gd`; with the first six slices the file has 89 tests and 16,208 checks, all passing. Before this slice it had 85 tests and 14,949 checks.

- `test_menus_route_present`: Chromium 158, the same `src/` hashes as the fifth slice's route, this package's `browser_saves.json`, 8 runs and 69 steps, no page errors except in `map_false_en`, pad inputs only, the window size of each step, the four screenshots, and the route's save edits.
- `test_menus_attributes`: the findings 1 to 6, step by step, and each recipe's `aria-disabled` against `data-available` in the craft and build lists (66 recipes).
- `test_menus_scroll_rule`: finding 7 and 9, each press from the box's scrollTop before it and the button's box before the scroll, which is the box after the scroll moved back by the scroll's change; and the short window's scrollTop, pad focus and button after each press.
- `test_menus_findings`: the source lines the rules come from, the map's label through the i18n module, finding 8, and finding 10 from the source and the `map_false_en` run.

Mutation check: 36 changes, each in its own copy of the package with its own copy of `src/` and `COVERAGE.md`, with the full test file run on each: 14 to `a11y_rules.gd`, 11 to the route's recording, 3 to `COVERAGE.md` and 8 to `game.js`. 36 of 36 were caught on the first run, each with 1 to 202 failed checks. The change of the 8 px threshold to 7 was caught only by the check on the constant, with 1 failed check: no recorded button ends between 7 and 8 px inside the box, so the data does not pin that number. A change to `game.js` also changes its hash, which eight tests check; each of the 8 changes also failed 1 or 2 checks in `test_menus_findings` past the hash. The changes:

- `a11y_rules.gd`: the 8 px inside changed to 7; the 12 px margin changed to 13; no margin when scrolling up; no clamp; floor in place of round; a move that finds nothing still scrolls; the bag opens without the scroll; the map label translated; the NPC portrait not hidden; the map has pad buttons; the chest buttons have attributes; the bag drop button has attributes; every tab with tabIndex 0; the language buttons swapped.
- The recording: up 4 scrolls to 42; the build list opens at 0; QUESTS not selected in the journal; the map labelled "World map" in English; the NPC portrait without `aria-hidden`; Eesti pressed in English; a chest button with a label; no page error in `map_false_en`; the box 1 px lower after down 1; the help page's focus on a pause button; a 720 px step read at 360 px.
- `COVERAGE.md`: G7-64 back to the language list by source only; G7-74 no longer passes; G7-72 removed.
- `game.js`: the scroll starts 9 px inside; a 10 px margin below; `moveMenu` focuses even with no button that way; the help page scrolls on opening; the map labelled "Kaart"; the NPC portrait not hidden; an empty menu focuses nothing; leaving a house writes false.

## Run (seventh slice)

From the repository root, with Node 22 and the pre-installed Playwright and Chromium, no network:

```bash
node gameplay/GAME-007/fixtures/menus_route.cjs
```

The tests are the same command as for the first slice.

## What was looked at directly and what was not (seventh slice)

Looked at directly: the 8 runs in headless Chromium 158 (158.0.8127.36) on Linux with a synthetic pad; the four screenshots; `src/game.js` lines 73, 158 to 187, 289, 338, 591, 594 and 605; `src/model.js:9`; `src/i18n.js:516` and `:526`; the tests in Linux headless Godot 4.7.2; the ledger build in Python 3.13.

Not looked at:

- Windows, the PC, a physical controller and family play were not run.
- No screen reader was run, and the accessible names were not read.
- The right stick's scroll of the journal, map and help pages, and a menu that opens again at a scroll above 0.
- Window sizes other than 1280 × 720 and, for the pause menu only, 1280 × 360; browser zoom.

Evidence and opinion: the attributes, the scroll values, the page error and the source lines are evidence. That an edge cut by 4 px matters to a player, and the possible changes below, are opinion.

## Possible changes (seventh slice; not 0.6, not built)

- An English label for the map, for example "World map".
- A pause menu that fits a 360 px window, or a scroll that shows a button taller than the box from its top.

## Limitations and questions for Codex (seventh slice)

- The recorded presses do not pin the 8 px threshold: no button landed between 7 and 8 px of an edge. Only the check of the constant against `game.js:170` catches a change from 8 to 7.
- The fifth slice's `a11y_route.json` was recorded with `interior` false. Its readings do not depend on it (finding 10). Should Fable record it again with null as a GAME-007 revision?

## Rollback (seventh slice)

Check out `gameplay/GAME-007/` and `gameplay/COVERAGE.md` from `107d5f1`, and delete `fixtures/menus_route.cjs`, `fixtures/menus_route.json` and `evidence/g7_38` to `g7_41`.

## Eighth slice: the 12 tr calls, the right stick's scroll and menus opened again

Written by Fable (Claude production session). The hourly check took this slice at 08:06 UTC on 20 Dec, when Codex's tip was `878a7bf` and the seventh slice was in REVIEW. `AFTER_ART.md` item 7 lists GAME-007's fixtures; this slice closes the three open parts of G7-70:

- the sixth slice's item 12, the 12 `tr` calls with other arguments, which were listed and not run;
- the right stick's scroll of the journal, map and help pages, which the seventh slice's route did not use;
- a menu that opens again at a remembered scroll above 0, which the seventh slice's route did not reach.

## The route (eighth slice)

`fixtures/scroll_route.cjs` serves `src/` from this checkout and plays browser 0.6 in headless Chromium 158 with a synthetic pad only: buttons and sticks, no keyboard and no clicks. It reads the seventh slice's fields, the scroll of `#modalContent`, `#recipeList`, `#recipeDetail` and `#modalDetail` at each step, and in two runs a frame log: after each animation frame, the sticks, the d-pad, the open menu and the four scrolls. It wrote `fixtures/scroll_route.json`: 5 runs, 64 steps, no page errors.

1. `tr_calls_en` and `tr_calls_et`: an English and an Estonian boot at the bench. The 12 calls run in the page through the game's own `tr`, imported from `src/i18n.js` by the URL `game.js` uses. In the Estonian run the pad then switches to English in the language list, and the static copy is read again.
2. `stick_en`: View, then RB through the journal, crafting, building, skills and the map, with the right stick held at set values. 1115 frames.
3. `pages_en`: the help page, the journal and the map with the d-pad and the left stick. 813 frames.
4. `remember_en`: crafting and building left at a scroll and opened again, also by LB and RB; the pause menu left at 192 px and opened again.

The arguments of the 12 calls come from the source text, read by the route, and from `model.js`'s data. Each `notify` site is filled with every value the source gives it: each recipe name, each item name, the 7 foods with their values, the 4 camera directions, floors 1 to 3 and the forage finds, and for `recipeBlock` and `placement` each fixed text, with numbers as 7, as `browser_i18n.mjs` does.

Screenshots: `evidence/g7_42_journal_right_stick.png`, `g7_43_crafting_opened_again.png` and `g7_44_pause_opened_again.png`.

## Rules added (eighth slice)

`a11y_rules.gd` gains the paused pad's scroll (`game.js:553` to `:560`) and the reopen rule (`game.js:338`):

- `stick_panel`: the panel the right stick moves: the skill detail in skills, the recipe detail in crafting, building, the fire and the furnace, else `#modalContent`.
- `stick_scroll`: past 0.25, 12 × the stick's value per pad read, to the nearest whole pixel, between 0 and the panel's height less its box.
- `pad_direction`: the d-pad first, else the left stick past 0.40 along its larger axis, the vertical one on a tie.
- `page_scroll`: 110 px a step in a menu with no pad button.
- `repeat_step`: a new direction moves at once, again 260 ms later, then every 85 ms; `openModal` resets it (`game.js:286`).
- `reopen_index`: the button with the saved key, else the first ready one, else the first.
- `UNKEYED_MENUS`: the pause menu, whose buttons have no `data-key`.

`i18n_rules.gd` needed no change: its `tr_text` gives the page's result for every text. The DOING entry said both modules would get rules; only `a11y_rules.gd` did.

## Findings (eighth slice)

1. The module's `tr` gives the page's result for every argument of the 12 calls: 565 arguments, 820 distinct texts through `tr` in English and 544 in Estonian. In Estonian `tr` returns each text unchanged. No English result keeps an Estonian letter (G7-77).
2. `notify` (`game.js:123`) runs `tr` on its text, and each of its 74 callers passes a text that went through `tr` already. The second `tr` changed none of the 425 arguments (G7-77, G7-82).
3. `npcData` is `localizedData`, so `game.js:605` runs `tr` on a role that is English already. The result is the same role for all 6 (G7-77).
4. The static copy after an English boot: 43 of the 51 texts show `tr` of index.html's text. The game writes the other 8: the day ("Day 4", where the static text gives "1. day"), the clock, the skill line, the intro line, the start button, the load line, the controller line and the bag count. After an Estonian boot 44 match, as the clock still read 5:00. After the pad switched Estonian to English 42 match, as `openModal` also wrote the menu hint. 8 of 9 attributes match; the HUD writes the hearts' label with the count, "5 / 5 · Health". The page title and the sound button, "♫ Sound off", are `tr` of their sources (G7-78).
5. The right stick moves 12 × its value px per pad read, and the pad is read once per animation frame (`game.js:882`). The browser keeps the nearest whole pixel: rounding fits all 1110 frame pairs, cutting off misses 33, rounding up 34 and keeping the fraction 67. In the journal 1 gives 12 px a frame, 0.5 gives 6, 0.35 and 0.3 give 4, 0.26 gives 3, 0.25 and 0.2 give 0, -0.35 gives -4 and -1 gives -12 (G7-79, screenshot `g7_42`).
6. The stick's speed follows the frame rate. Frames came every 16.5 to 50 ms in the headless run, 19.2 ms on average; at full tilt that is 240 to 727 px a second (G7-82).
7. In crafting and building the right stick moves the recipe detail, which could scroll 64 and 88 px, not the recipe list, which could scroll 681 and 576 px. In skills it moves the skill detail, 24 px; in the map, 3 px (G7-79, G7-82).
8. The d-pad and the left stick in help, the journal and the map: 110 px a step. Held, the second step comes 267 ms after the first and then one each 100 ms: 260 and 85 ms, plus the wait for the next frame. The left stick up at 0.6 moves the help page from 166 to 56 px, and to 0 267 ms later; down at 0.35 does not move it. The rules match all 54 page steps in the frame log (G7-80).
9. Crafting opened again from the bag focuses peacePotion with the list at 681 px, building goldLamp at 576 px, and LB and RB between the two keep both (G7-81, screenshot `g7_43`).
10. The pause menu's buttons have ids and no `data-` attribute (`game.js:290`), so `closeModal` saves no key, only the scroll, 192 px. Opened again, the scroll is set to 192, no button has the key or `data-available`, and the focus goes to the first, "Continue adventure". Its box is then above the top, so `focusMenu` scrolls to 26 px. A player who closed the menu on the default zoom button comes back to the top button with the menu scrolled 26 px (G7-81, G7-82, screenshot `g7_44`).

## The ledger after this slice (eighth slice)

- G7-70: its three open parts now point at G7-77 and G7-78 (the 12 `tr` calls), G7-79 and G7-80 (the scroll of the journal, map and help pages) and G7-81 (a menu opened again).

COVERAGE.md now has 538 rows: 300 plain passes, 100 with a method note, 74 proposals and 64 qualified. The ledger's 212 parts are 133 rows, 1 here, 10 pc, 14 art, 4 family, 6 design, 1 measure, 22 limit and 21 open. The 21 open parts are 8 distinct items: the sixth slice's items 1 to 8. `fixtures/gap_ledger.json` is 35,471 bytes, sha256 `3e3b2b0e…f81c`; two builds gave the same bytes.

## Files (eighth slice)

- `a11y_rules.gd`: the rules above.
- `fixtures/scroll_route.cjs`: the route. Its serving and reading code is the seventh slice's, with the four scrolls and the frame log.
- `fixtures/scroll_route.json`: the 5 runs, with the sources' hashes, the arguments taken from the source, the inputs, the steps, the calls, the pairs, the frame logs and the page errors.
- `evidence/g7_42` to `g7_44`: the three screenshots.
- `fixtures/gap_ledger_src.py`, `fixtures/build_gap_ledger.py`, `fixtures/gap_ledger.json`: the ledger update.
- `tests/run_tests.gd`: five tests.

## Tests (eighth slice)

5 tests in `tests/run_tests.gd`; with the first seven slices the file has 94 tests and 16,396 checks, all passing. Before this slice it had 89 tests and 16,208 checks.

- `test_scroll_route_present`: Chromium 158, the six source hashes of the seventh slice's route, 5 runs and 64 steps, no page errors, pad inputs only and stick inputs only in the two runs with a frame log, the window size, the three screenshots, the frame counts and rising frame times.
- `test_tr_calls`: findings 1 to 4. Every pair through `I18n.Table.tr_text` in both languages, the 12 call lines against the fifth slice's list, the arguments per call, the 74 `notify` sites by kind, the count of `notify(` in `game.js`, and the static copy in all three reads.
- `test_stick_scroll_rule`: findings 5 to 7, frame pair by frame pair, for each of the four panels.
- `test_page_scroll_rule`: finding 8. `pad_direction`, `repeat_step` and `page_scroll` over the frame log, the scroll after each of the 14 steps in those menus, and the held journal step's timing.
- `test_remembered_scroll`: findings 9 and 10, and the source lines `game.js:132`, `:221`, `:284`, `:286`, `:290`, `:338`, `:553`, `:556`, `:558`, `:559` and `:882`.

Mutation check: 42 changes, each in its own copy of the package with its own copy of `src/` and `COVERAGE.md`, with the full test file run on each: 15 to `a11y_rules.gd`, 12 to the route's recording, 3 to `COVERAGE.md` and 12 to `game.js`. 42 of 42 were caught on the first run, each with 1 to 10 failed checks. Many were caught by a single check, as one check covers all frame pairs or all texts of a run. A change to `game.js` also changes its hash, which eight tests check; each of the 12 changes also failed the check on its source line in the eighth slice's tests. The recording was made from the unchanged file, so for `game.js` these checks tie the rules to the source text, not to a new run. The changes:

- `a11y_rules.gd`: the dead zone 0.20; the stick step 11 px; the stick scroll cut off; the stick scroll not clamped; skills moves `#modalContent`; building not a workbench; the page step 100 px; the left stick moves past 0.30; the first repeat after 200 ms; the next repeats every 100 ms; a tie goes to the horizontal axis; a held direction never repeats; the saved key ignored; the first button, not the first ready one; the pause buttons keyed.
- The recording: an English result changed; an Estonian result translated; `notify` changes an argument; the bag count shows the static text; the hearts' label without the count; a journal frame 1 px off; the first help step a frame late; crafting opens again at the first recipe; the pause menu opens again at the saved 192 px; a page error in the stick run; a stick input in a run with no frame log; the held journal step ends at 550 px.
- `COVERAGE.md`: G7-81 removed; G7-79 no longer passes; G7-77 removed.
- `game.js`: the dead zone 0.2; the stick moves 10 px; the first repeat after 250 ms; the next repeats every 90 ms; the left stick past 0.30; the saved key ignored; a pause button with a `data-key`; `closeModal` saves no scroll; one `notify` call fewer; two pad reads a frame; the chest a workbench; `openModal` keeps the held direction.

## Run (eighth slice)

From the repository root, with Node 22 and the pre-installed Playwright and Chromium, no network:

```bash
node gameplay/GAME-007/fixtures/scroll_route.cjs
```

The tests are the same command as for the first slice.

## What was looked at directly and what was not (eighth slice)

Looked at directly: the 5 runs in headless Chromium 158 (158.0.8127.36) on Linux with a synthetic pad, run by Node 22 (v22.23.5); the three screenshots; `src/game.js` lines 15 to 24, 52, 59, 123, 132, 221, 228, 247, 262 to 265, 284 to 290, 338, 420, 427, 428, 480, 542 to 561, 605, 809, 826, 828 and 882; `src/i18n.js:530` and `:538`; `src/model.js:252`; the tests in Linux headless Godot 4.7.2; the ledger build in Python 3.13.

Not looked at:

- Windows, the PC, a physical controller and family play were not run. The route set the sticks to exact values; a physical stick drifts and does not hold a value.
- Frame rates other than the headless browser's.
- No screen reader was run.
- The `notify` arguments built from the game's state in play, such as the counts in `recipeBlock`; they were filled with 7 and the source's fixed texts.

Evidence and opinion: the `tr` results, the scroll values, the frame times and the source lines are evidence. That the pause menu should open again on the button it was left on, that the stick's speed should not follow the frame rate, and the possible changes below, are opinion.

## Possible changes (eighth slice; not 0.6, not built)

- A saved key for the pause menu's buttons, their id, so the menu opens again on the button it was left on.
- A right-stick scroll in px a second, not px a frame.
- The right stick moving the recipe list in the workbench menus.

## Limitations and questions for Codex (eighth slice)

- The repeat timing was checked against the frame times the browser gave the frame callback, not against `performance.now()`, which the game reads. All 54 page steps fit; a step that fell within a few ms of 260 or 85 could land one frame apart on the PC.
- For the port: should the pad's scroll copy the 0.6 numbers in `a11y_rules.gd`, or use Godot's own focus and scroll containers, which follow their own rules?

## Rollback (eighth slice)

Check out `gameplay/GAME-007/` and `gameplay/COVERAGE.md` from `1d06746`, and delete `fixtures/scroll_route.cjs`, `fixtures/scroll_route.json` and `evidence/g7_42` to `g7_44`.

## Ninth slice: the chest menu's stack moves, the regrowth of resources and the speed potion in play

Written by Fable (Claude production session). The hourly check took this slice at 09:06 UTC on 20 Dec, when Codex's tip was `878a7bf` and the eighth slice was in REVIEW. `AFTER_ART.md` item 7 lists GAME-007's fixtures; this slice closes three of the ledger's 8 open items, 9 parts in all:

- the chest menu's stack moves (G5B-28, G5C-44, G6-105, G7-54), which no package replayed;
- the regrowth of resources (G5-38, G5B-28, G5C-44): `regrowResources` (`model.js:152`) was not replayed by any package;
- the speed potion in play (G4-21, G5-38): only the factor 1.5 was tested.

## The route (ninth slice)

`fixtures/play_route.cjs` serves `src/` from this checkout and plays browser 0.6 in headless Chromium 158 with a synthetic pad only: buttons and sticks, no keyboard and no clicks. Its serving and reading code is the eighth slice's, with read-only getters for the resources, the world age, `worldTick`, the open chest, the NPCs and the bag's note. At each step it reads the bag, the used slots, the open chest, the toast and how many times the page wrote it (a page observer on `#toast`), the effects, the world age, the day, the time, Simm's place, the boat, the open menu, the focused key, the chest menu's rows, stack buttons and hint. In three runs it logs the state after each animation frame: 541 frames at camp and 648 with the potion, 539 of them with Simm moving. It wrote `fixtures/play_route.json`: 5 runs, 58 steps, no page errors.

1. `chest_en`: in front of the forest cave's first chest at (752, 1596). The bag has 25 wood and 5 stone, the chest 45 cloth and 3 water. Single moves and stack moves both ways, by A on a row, A on a stack button and X. 13 steps.
2. `chest_full_en`: the same chest. The bag has 380 fibre and 15 cloth, 20 of 20 slots; the chest 30 cloth and 3 water. A stack move into the full bag, three refused moves, a stack out of the bag and a stack into the freed slot. 19 steps.
3. `regrow_en`: at the camp rest place (937, 934), world age 5000 and time 100. The save lists 18 picked resources as dead, 14 of them with a regrowth time, wood 52 and 260 as removed stumps, and two chests at tiles (17, 38) and (26, 49). Simm stands still for 8 seconds, 541 frames logged, then rests until morning.
4. `speed_en`: on the meadow at (700, 952) with 2 speed potions. Walking before, the first potion from the bag, walking during, the second potion, standing until under 1.2 seconds are left and walking across the end. 14 steps and three frame logs.
5. `speed_boat_en`: in the boat at (5660, 2096) with 2 speed potions. Sailing before and after a potion. 8 steps and two frame logs.

Screenshots: `evidence/g7_45_chest_full_bag.png` and `evidence/g7_46_speed_potion_used.png`.

## Rules added (ninth slice)

A new module, `play_rules.gd`, with the rules the recordings show:

- The bag and the chest (`model.js:3`, `:83`, `:84`, `:132` to `:135`; `game.js:562`, `:578`, `:579`, `:598`): `used_slots`, `can_add`, `transfer`, `stack_amount`, `move`, `key_parts`, `press`, `chest_keys`, `stack_label_count` and `focus_after`.
- Regrowth (`model.js:152` to `:156`, `:185`, `:198`, `:263`; `game.js:352`, `:453`, `:506`, `:808`): `first_due`, `death_due`, `in_yard`, `prefab_blocked`, `regrow_block`, `regrow`, `world_tick` and `sleep`.
- The speed potion (`model.js:149`, `:151`; `game.js:492`, `:498`, `:882`): `move_speed`, `drink`, `tick_effects` and `frame`.

No other module changed.

## Findings (ninth slice)

1. A on a row moves 1 item. A on a stack button, and X on a row or on its stack button, move min(20, the count); a withdrawal counts down from that until the bag takes it. A move that works saves and opens the menu again on the same button while it is still there (G7-84, G7-85).
2. With a full bag (380 fibre and 15 cloth), X on the chest's cloth moved 5, what the open stack still holds, with no toast. The next X, A on cloth and A on water each moved nothing, wrote "Backpack full. Make room or use a storage chest." once (the page's writes went 1, 2, 3, 4) and left the menu and the focus as they were. X on the bag's fibre put 20 in the chest and freed a slot; X on cloth then took 20, to 40 (G7-86, screenshot `g7_45`).
3. The stack button said "Move stack (20)" at 20 of 20 slots, when it moved 0: the label is min(20, the count) and does not look at the bag (G7-87).
4. The chest menu's hint line read "Left stick / D-pad: select · A: confirm · B: back" in all 28 reads, with no X. The menu's own note (`game.js:597`) names X (G7-87).
5. A move that empties the focused row sends the focus to the first button, 3 times in the run. An emptied chest item stays in the chest at 0 and gets no row (G7-87).
6. The toast's 4 seconds did not count down while the chest menu was open, as the game is paused there (G7-87).
7. Regrowth's first check: the 4 dead picks with no time got the world age of that check plus 360 (branch 8002, herb 148), 1080 (wood 105) and 720 (pebble 10398) (G7-88).
8. Kept dead: cave ore 600; stone 215 and iron ore 60082, whose kinds do not regrow; picks whose time was not reached; wood 52, 50.8 px from Anyo, under the 56 px for wood; herb 94, inside a chest's 60 × 60 box. Back: wood 188 at 64.9 px from Anyo, pebble 10784 at 22.6 px, over the 18 px for the rest, and herb 49435, 32 px off a chest's centre on x. A pick that came back had 3 hp and was no longer a removed stump. 7 came back in the first 8 seconds, 1 more at the sleep and 10 stayed dead (G7-90).
9. `worldTick` is set to 0 when it reaches 1, not reduced by 1, so the 8 checks came 1.0 to 1.017 s apart, each 1 s plus the part of a frame over it. The check reads the world age before the frame's time is added. Resting added 360 minus the time of day, day 4 became day 5, berries 182 (due 5200) came back and berries 101 (due 7000) did not; the toast said "GOOD MORNING!" (G7-91).
10. The speed potion sets the effect to 90 seconds; a second potion at 87.15 seconds left set it back to 90, not to 177.15. The 90 stood still for 1 second in the open bag. Simm moved at 105 px a second on foot and 85 in the boat, and at 157.5 and 127.5 with the effect: 539 moving frames, 243 at 105, 178 at 157.5, 59 at 85 and 59 at 127.5. The effect counts down before the frame's speed is read, so the frame where 90 seconds have passed already moves at 105. After the first potion the focus stayed on Use; after the last it went to the first bag slot, wood. The bag's note said "Used Speed potion" (G7-92, screenshot `g7_46`).

Not driven in the run: chopping, gathering and placing a building, so the times a resource gets when it dies, the yard and the prefab house's box are direct module tests against the source lines (G7-89).

## The ledger after this slice (ninth slice)

- G4-21: the speed potion in play now points at G7-92.
- G5-38: the regrowth of resources at G7-88 to G7-91, the potions in play at G7-92.
- G5B-28: the chest menu's stack moves at G7-85 and G7-86, regrowth at G7-88 to G7-91.
- G5C-44: the chest menu's stack moves at G7-85 and G7-86, the regrowth timing at G7-88 to G7-91.
- G6-105 and G7-54: the chest's stack moves at G7-85 and G7-86.

COVERAGE.md now has 548 rows: 307 plain passes, 102 with a method note, 75 proposals and 64 qualified. The ledger's 212 parts are 142 rows, 1 here, 10 pc, 14 art, 4 family, 6 design, 1 measure, 22 limit and 12 open. The 12 open parts are 5 distinct items: what "dungeon gaps" means, a drop inside a room, which tile wins a tie, A on a chest with X in one pad read, and a GAME-007 demo scene. `fixtures/gap_ledger.json` is 35,481 bytes, sha256 `3317d73e…45c7`; two builds gave the same bytes.

## Files (ninth slice)

- `play_rules.gd`: the rules above.
- `fixtures/play_route.cjs`: the route.
- `fixtures/play_route.json`: the 5 runs, with the sources' hashes, the inputs, the steps, the frame logs, the picks, the NPCs and the page errors. 1,830,138 bytes.
- `evidence/g7_45_chest_full_bag.png` and `g7_46_speed_potion_used.png`: the two screenshots.
- `fixtures/gap_ledger_src.py`, `fixtures/build_gap_ledger.py`, `fixtures/gap_ledger.json`: the ledger update.
- `tests/run_tests.gd`: five tests.

## Tests (ninth slice)

5 tests in `tests/run_tests.gd`; with the first eight slices the file has 99 tests and 16,892 checks, all passing. Before this slice it had 94 tests and 16,396 checks.

- `test_play_route_present`: Chromium 158, the six source hashes of the eighth slice's route, 5 runs and 58 steps, no page errors, pad inputs only, one record input per step, the window size, the toast's write count at each step, the two screenshots and rising frame times.
- `test_chest_moves`: findings 1 and 2. Each of the 14 moves by A and X replayed through `move` from the inputs the run sent: the bag, the chest, the used slots, the toast, the keys of the menu opened again and the focus; the 12 d-pad steps move no item; the 115 stack labels and every row's count; direct cases for a full bag, an unknown id, an amount under 1 and a deposit of more than the bag holds.
- `test_regrowth_rule`: findings 7 to 9. `world_tick` and `regrow` frame by frame over the 541 logged frames, the 8 checks and their gaps, the 4 first times, the picks after 8 seconds, the sleep and the picks after it, the reason each pick is or is not back, the NPC and building distances, and the direct cases for the yard, the prefab box and the death times.
- `test_speed_potion_rule`: finding 10. `frame` over every logged frame on foot and in the boat, the moving frames by speed, both potions, the second potion's reset, the end frame, the focus, the bag's note, and direct cases for a heal potion, a peace potion and a paused frame.
- `test_play_findings`: findings 2 to 6 and the source lines `model.js:3`, `:83`, `:84`, `:133` to `:135`, `:149`, `:151` to `:153`, `:155`, `:156`, `:185`, `:198`, `:263` and `game.js:63`, `:338`, `:352`, `:453`, `:492`, `:498`, `:506`, `:508`, `:562`, `:578`, `:579`, `:597`, `:598`, `:628`, `:808`, `:882`.

Mutation check: 62 changes, each in its own copy of the package with its own copy of `src/` and `COVERAGE.md`, with the full test file run on each: 29 to `play_rules.gd`, 16 to the route's recording, 3 to `COVERAGE.md`, 8 to `game.js` and 6 to `model.js`. 61 of 62 were caught on the first run, each with 1 to 191 failed checks. The miss was a deposit of more than the bag holds: the menu offers a row only for an item the bag has and a stack of at most what it has, so no recorded step reaches that check in `transferItem` (`model.js:134`). A direct check was added to `test_chest_moves`, and the same change, run again, failed it. A change to `game.js` also changes its hash, which eight tests check, and a change to `model.js` changes its hash, which five tests check; each of the 14 also failed the check on its source line in `test_play_findings`. The recording was made from the unchanged files, so for `game.js` and `model.js` these checks tie the rules to the source text, not to a new run. The changes:

- `play_rules.gd`: stacks of 25; used slots rounded down; the bag full one slot early; a deposit with too few (caught on the second run); a withdrawal that does not count down; A on a row moves 2; X on a row moves one; the chest's column first; rows at 0 shown; the focus always to the first button; the stack label looks at the bag; a pebble first due at +360; wood first due at +1000; the NPC gap for wood 50 px; the NPC gap 23 px; the building box 68 px; pebbles do not regrow; back with 2 hp; the time kept after regrowing; `worldTick` reduced by 1; the rest adds 360; the yard needs a built house; the prefab box at level 0; a chopped tree 360; the factor 1.4; the boat at 90; a second potion adds 90; the speed read before the count down; a paused frame counts down.
- The recording: a stack move leaves 5 wood; no toast on a refused A; the stack label shows what fits; the hint names X; the focus kept in the column; a pick alive in one frame; a regrowth time 1 s later; the rest 1 s longer; Anyo 10 px east; a frame 0.5 px off; a second potion added; the effect runs in the bag; the potion off the boat; a page error in the speed run; a key press in the chest run; the last effect frame at 157.5.
- `COVERAGE.md`: G7-85 removed; G7-90 removed; G7-92 no longer passes.
- `game.js`: a stack of 10; walking at 110; `worldTick` reduced by 1; Y moves the stack; the rest adds 360; a chopped tree 1000; the stack label shows n; `update` runs while paused.
- `model.js`: a speed potion of 60 s; a pebble first due at +360; the NPC gap for wood 50 px; back with 2 hp; the bag full one slot early; the prefab box at level 0.

## Run (ninth slice)

From the repository root, with Node 22 and the pre-installed Playwright and Chromium, no network:

```bash
node gameplay/GAME-007/fixtures/play_route.cjs
```

It takes about 2.5 minutes, most of it the 90 seconds of the potion. The tests are the same command as for the first slice.

## What was looked at directly and what was not (ninth slice)

Looked at directly: the 5 runs in headless Chromium 158 (158.0.8127.36) on Linux with a synthetic pad, run by Node 22 (v22.23.5); the two screenshots; `src/game.js` lines 63, 338, 352, 453, 492, 498, 506, 508, 562, 578, 579, 597, 598, 626, 628, 808 and 882; `src/model.js` lines 3, 9, 83, 84, 132 to 135, 149, 151 to 156, 185, 198 and 263; the tests in Linux headless Godot 4.7.2; the ledger build in Python 3.13.

Not looked at:

- Windows, the PC, a physical controller and family play were not run. The route set the sticks to exact values.
- Chopping, gathering and placing a building in play; the yard and the prefab house's box with a house built or ordered. These are direct module tests against the source lines.
- The Estonian page; the runs are in English, and the tests translate the Estonian texts through the fifth slice's table.
- Window sizes other than 1280 × 720 and frame rates other than the headless browser's.

Evidence and opinion: the moves, the counts, the toasts, the frame logs, the distances and the source lines are evidence. That the stack button should show what the bag can take, that the hint should name X, and the possible changes below, are opinion.

## Possible changes (ninth slice; not 0.6, not built)

- A stack button that shows what the bag can take.
- X in the chest menu's hint line.
- After a row empties, the focus kept in the same column.
- A second speed potion that adds its 90 seconds or is refused while the effect runs.

## Limitations and questions for Codex (ninth slice)

- The regrowth check drifts by the part of a frame over 1 second, so its timing follows the frame rate, as the right stick's scroll does (G7-82). For the port: should the check run on a fixed 1 second timer, or copy 0.6's frame count?
- The toast's writes were counted by an observer the route adds to the page; it counts each time the game writes `#toast`, which `notify` does once per call.

## Rollback (ninth slice)

Check out `gameplay/GAME-007/` and `gameplay/COVERAGE.md` from `c43c20b` (the same files as `226f2a7`), and delete `play_rules.gd`, `fixtures/play_route.cjs`, `fixtures/play_route.json` and `evidence/g7_45` and `g7_46`.

## Tenth slice: a drop inside a room

Written by Fable (Claude production session). The hourly check took this slice at 10:06 UTC on 20 Dec, when Codex's tip was `878a7bf` and the ninth slice was in REVIEW. `AFTER_ART.md` item 7 lists GAME-007's fixtures; this slice closes one of the ledger's 5 open items, in 4 parts: a drop inside a room as a target (G4-18, G4-19, G4B-16, G6-112). No package had replayed a drop in a room: GAME-004B tested the target choice outside, in caves and in the boat, and GAME-005C and GAME-005B the room's furniture and the way out.

## The route (tenth slice)

`fixtures/room_route.cjs` serves `src/` from this checkout and plays browser 0.6 in headless Chromium 158 with a synthetic pad only: buttons and sticks, no keyboard and no clicks. Its serving, the synthetic pad and the save edits are those of `menus_route.cjs`, with read-only getters added for the open chest, the bag's note, the current target, the target lock and the elapsed time. At each step it reads the room and floor, Simm's place and aim, the target and its prompt, the lock, the drops, the bag and the used slots, the chest, the toast and how many times the page wrote it, the bag's note, the world age, the day, the time, the home, whether the game is paused, the open menu and the focused key. In 22 parts of the first run and 2 of the second it logs the state after each animation frame, 2123 and 43 frames, each with the target, the lock and an index into the run's list of drop sets. It wrote `fixtures/room_route.json`: 2 runs, 99 steps, no page errors.

1. `room_en`: at the home's door (784, 1112). The home is level 2; its room has the bed at tile (3, 3), a chest with 40 cloth at (8, 3) and, from `enterHouse`, the stairs at (9, 6). The bag has 340 fibre, 3 wood and 1 stone, 19 of 20 slots; world age 5000, time 10; one berries drop lies in the room and ends at 5008. Into the home, six drops from the bag, the bed and the chest with drops on their tiles, a full bag, floor 2, outside and back, and two nights in the bed. 95 steps and 22 frame logs.
2. `outdoor_en`: on the meadow at (700, 952), with a stone that has the home's room id at (700, 930) and a wood with no room at (720, 952). 4 steps and two frame logs.

Screenshots: `evidence/g7_47_room_below_bed.png`, `g7_48_room_left_of_chest.png`, `g7_49_room_first_floor_after_down.png`, `g7_50_room_second_floor_drop.png` and `g7_51_room_drop_outdoors.png`.

## Rules added (tenth slice)

In `play_rules.gd`, a section after the ninth slice's rules:

- The bag's Drop (`game.js:66`, `model.js:4`, `:86`): `drop_item`, 20 px ahead along the aim, with the room, the floor, the cave flag and kind, and an end 600 world seconds on.
- The lifetime (`model.js:82`): `keep_drops`.
- The targets inside a room (`game.js:619` to `:623`) and the choice among them (`game.js:354` to `:358`): `in_room`, `room_candidates`, `score` and `choose`.
- A on a drop (`game.js:384`, `model.js:84`): `pick_up`.
- Outside (`game.js:364`, `:855`): `outdoor_drop`, `outdoor_label` and `drawn`.

No other module changed.

## Findings (tenth slice)

1. Drop in the bag's detail puts one item 20 px ahead along the aim, with the room's id, its floor and an end at the world age plus 600. The bag's note says "Dropped one on the ground. Pick it up again with A / E." and the bag opens again on the same item while one is left; the stone was the last one, and the focus went to the wood slot (G7-94).
2. Inside, the drops of the same room and floor under 40 px come first, then the chest, stairs, bed, fire and furnace under 45 px from their tile centres, then the way out at (192, 256) under 50 px. `chooseTarget` scores each by its distance less 4 times its dot with the aim and keeps a locked target while it is at most 2 above the best. The module's target and lock equal the browser's on all 2041 logged frames inside after the first of each log (G7-95).
3. The pick-up label inside is "Pick up Wood": two tr calls, the name with its capital and no amount. Outside it is "Pick up wood (1)": one template with the name in lower case and the amount. `game.js:5` reads the names through `localizedData`, so the name is in the language before `toLowerCase`; the module gives "Korja puit (1)" in Estonian (G7-95, G7-100).
4. A drop on the bed's tile scored 16.00 against the bed's 17.21 from below; the bed held the lock within 2, so A rested and the wood stayed. From the bed's right side the wood scored 30.21 against 32.99 and A picked it up (G7-96, screenshot `g7_47`).
5. A stone dropped under the chest scored 16.00 against the chest's 10.73 from below, so A opened the chest. From the left the stone scored 10.35 against 17.19 and was the target (G7-96, screenshot `g7_48`).
6. A on a drop that fits the bag takes it whole and says "You picked up your items."; with 20 of 20 slots the stone was refused with "Backpack full." and stayed, while the wood, which had a stack, was taken. The chest menu writes another text for a full bag, "Backpack full. Make room or use a storage chest." (G7-97).
7. The wood dropped on floor 2 lay 20.00 px from Simm's place on floor 1 after "Go downstairs"; without the floor filter it would have scored 21.54 against the way out's 28, so the filter is what made A go outside. While Simm was outside, the fibre and the wood stayed in the drops, neither drawn nor targeted; back on floor 2 the wood was the target again (G7-98, screenshots `g7_49`, `g7_50`).
8. The berries were there at world age 5007.9996 and gone at 5008.0162. Resting adds 360 minus the time of day to the world age without removing drops; the same frame's update removes the ones that have ended, as A is read before the update. The first night (5018.03 to 5350.02) kept the fibre, which ends at 5609.67; the second (5381.82 to 5710.02) removed it in that frame (G7-99).
9. Outside, the stone with the home's room id lay 6.25 px from Simm and was no candidate; the wood with no room, 25.46 px away, was the target. After A the HUD said "A / E · Jump" and the stone stayed (G7-100, screenshot `g7_51`).

Not driven in the run: `addOrDrop` inside a room, a drop past a wall, the rooms of the door houses, saving and loading with drops in a room and the Estonian labels in play. A pick-up of 3 at once, as `addOrDrop` makes, is a direct module case in `test_room_pickup_rule`.

## The ledger after this slice (tenth slice)

- G4-18 and G6-112: a drop inside a room now points at G7-94 to G7-99.
- G4-19 and G4B-16: a drop inside a room now points at G7-95, G7-96 and G7-98.

COVERAGE.md now has 557 rows: 314 plain passes, 103 with a method note, 76 proposals and 64 qualified. The ledger's 212 parts are 146 rows, 1 here, 10 pc, 14 art, 4 family, 6 design, 1 measure, 22 limit and 8 open. The 8 open parts are 4 distinct items: what "dungeon gaps" means, which tile wins a tie, A on a chest with X in one pad read, and a GAME-007 demo scene. `fixtures/gap_ledger.json` is 35,583 bytes, sha256 `411797bd…2d1d`; two builds gave the same bytes.

## Files (tenth slice)

- `play_rules.gd`: the rules above.
- `fixtures/room_route.cjs`: the route.
- `fixtures/room_route.json`: the 2 runs, with the sources' hashes, the inputs, the steps, the frame logs, the drop sets and the page errors. 1,155,450 bytes.
- `evidence/g7_47` to `g7_51`: the five screenshots.
- `fixtures/gap_ledger_src.py`, `fixtures/build_gap_ledger.py`, `fixtures/gap_ledger.json`: the ledger update.
- `tests/run_tests.gd`: six tests.

## Tests (tenth slice)

6 tests in `tests/run_tests.gd`; with the first nine slices the file has 105 tests and 17,086 checks, all passing. Before this slice it had 99 tests and 16,892 checks.

- `test_room_route_present`: Chromium 158, the six source hashes of the ninth slice's route, 2 runs and 99 steps, no page errors, pad inputs only, one record input per step, the window size, the toast's write count at each step, 2166 logged frames with rising times and world ages, none paused, the five screenshots and the prepared state of both runs.
- `test_room_drop_rule`: finding 1. Each of the 6 drops replayed through `drop_item` from the step before: the bag, the place, the room, the floor and the end; the bag's note and the menu; the room's furniture on each floor; direct cases for an item not in the bag and a drop in a cave.
- `test_room_targets_rule`: findings 2, 3 and 9. `room_candidates` and `choose` over every logged frame inside, with the lock carried from frame to frame; the 36 step records with a target, their distances, labels and prompts; the 8 labels in English; outside, the room filter, the template label in both languages and the HUD after A; direct cases for the first floor's bed seen from the second floor and for two drops in range with a lock on the second.
- `test_room_pickup_rule`: finding 6. Each of the 7 presses of A on a drop replayed through `pick_up`: the bag, the drops and the toast with its write count; the refused stone at 20 of 20, the wood into its stack, the two full-bag texts and a direct case of 3 at once.
- `test_room_lifetime_rule`: finding 8. `keep_drops` over every frame of `room_en`, the berries' last and first frames, the two nights frame by frame and the fibre's end.
- `test_room_findings`: findings 3 to 5, 7 and the ledger's four parts, and the source lines `model.js:4`, `:82`, `:86`, `:127` and `game.js:66`, `:356` to `:358`, `:364`, `:384`, `:566`, `:620` to `:623`, `:855`, `:882`.

Mutation check: 61 changes, each in its own copy of the package with its own copy of `src/` and `COVERAGE.md`, with the full test file run on each: 28 to `play_rules.gd`, 17 to the route's recording, 3 to `COVERAGE.md`, 8 to `game.js` and 5 to `model.js`. 58 of 61 were caught on the first run, each with 1 to 18 failed checks. The three misses were states the run did not reach: no place on floor 2 lay within 45 px of the first floor's furniture, so the furniture's floor check was never needed; no two drops were in range at once, so a lock matched by kind alone chose the same; and the route test checked the frames' clock but not the world age. Direct checks were added to `test_room_targets_rule` and `test_room_route_present`, and each of the three changes, run again, failed them. A change to `game.js` also changes its hash, which eight tests check, and a change to `model.js` changes its hash, which five tests check; each of the 13 also failed the check on its source line in `test_room_findings`. The recording was made from the unchanged files, so for `game.js` and `model.js` these checks tie the rules to the source text, not to a new run. The first pass stopped at the 42nd change, which named a step label the run uses twice; that change was fixed and the last 20 ran on a frozen copy of the same files. The changes:

- `play_rules.gd`: drops last 610; a drop 22 px ahead; drops under 30 px; furniture under 40 px; the way out under 30 px; the way out at y 250; furniture at the tile corner; the way out's labels swapped; the room label in lower case; no floor filter for drops; furniture of every floor (caught on the second run); the aim weighs 3; the lock margin 1; no lock; the lock matched by kind only (caught on the second run); drops end 1 s early; a drop of 2; a drop with no room; a drop on floor 0; the cave kind default volcano; a full bag takes nothing; the refused toast says picked up; outside, drops with a room count; the outdoor label keeps the capital; the outdoor label without the amount; drawn on every floor; the bed's label; the full-bag text.
- The recording: a frame targets the drop below the bed; a frame without its lock; the drop on the bed as the target; the wood on the bed 1 px east; a full bag takes the stone; a full bag leaves the wood; the fibre ends at 5709; the fibre kept after the second night; the berries gone a frame early; the outdoor stone with no room; the outdoor label with a capital; a page error; a key press; floor 1 targets the floor 2 wood; room drops gone outside; another bag note; two frames at one world age (caught on the second run).
- `COVERAGE.md`: G7-95 removed; G7-99 removed; G7-96 no longer passes.
- `game.js`: a drop 24 px ahead; outside, drops with a room; a pick-up adds one more; room drops under 30 px; furniture under 40 px; the way out under 40 px; drawn on every floor; the lock margin 1.
- `model.js`: drops last 610; drops kept at their end; a drop of 2; a drop with no room; `sameScene` without the floor.

## Run (tenth slice)

From the repository root, with Node 22 and the pre-installed Playwright and Chromium, no network:

```bash
node gameplay/GAME-007/fixtures/room_route.cjs
```

The tests are the same command as for the first slice.

## What was looked at directly and what was not (tenth slice)

Looked at directly: the 2 runs in headless Chromium 158 (158.0.8127.36) on Linux with a synthetic pad, run by Node 22 (v22.23.5); the five screenshots; `src/game.js` lines 5, 66, 72, 73, 173, 354 to 358, 360, 364, 384, 457, 458, 481, 508, 566, 619 to 623, 632, 633, 808, 855 and 882; `src/model.js` lines 4, 5, 82, 84, 86, 127, 257 and 262; the tests in Linux headless Godot 4.7.2; the ledger build in Python 3.13.

Not looked at:

- Windows, the PC, a physical controller and family play were not run. The route set the sticks to exact values.
- `addOrDrop` inside a room, a drop past a wall, the rooms of the door houses, and saving and loading with drops in a room.
- The Estonian page; the runs are in English, and the tests translate the Estonian texts through the fifth slice's table.
- Window sizes other than 1280 × 720 and frame rates other than the headless browser's.

Evidence and opinion: the drops, the scores, the targets, the toasts, the frame logs and the source lines are evidence. That the two labels should match, that a drop should not land on furniture, and the possible changes below, are opinion.

## Possible changes (tenth slice; not 0.6, not built)

- The same pick-up label inside and outside a room.
- A drop that does not land on a furniture tile.
- One full-bag text for the pick-up and the chest menu.

## Limitations and questions for Codex (tenth slice)

- A drop on a furniture tile can be reached only from a side where the furniture scores worse. For the port: keep 0.6's choice, or move a drop off furniture when it is made?
- Drops in a room count down while Simm is outside and asleep; each of the run's two nights in the bed used about 330 of a drop's 600 world seconds. For the port: is that the intended lifetime?

## Rollback (tenth slice)

Check out `gameplay/GAME-007/` and `gameplay/COVERAGE.md` from `e20718a` (the same files as `7432b15`), and delete `fixtures/room_route.cjs`, `fixtures/room_route.json` and `evidence/g7_47` to `g7_51`.

## Eleventh slice: a demo scene

Written by Fable (Claude production session). The hourly check took this slice at 11:06 UTC on 20 Dec, when Codex's tip was `878a7bf` and the tenth slice was in REVIEW. `AFTER_ART.md` item 7 asks for GAME-007's modules to be driven by keyboard and pad. Before this slice GAME-007 had no scene: its modules were replayed against the browser in tests only, and the ledger held one open item for it in 5 parts (G7-16, G7-29, G7-42, G7-54, G7-70). This slice adds a placeholder page, `demo/page_demo.tscn`, now the project's main scene, that drives the eight modules by keyboard, pad and mouse, and tests that drive the page by Godot input events and check that what it shows is what the modules give.

## The page (eleventh slice)

Boxes and text only, 1280 × 720. One page has the title, the new game question, one room of the home (the prefab home's first floor with its bed and chest), the HUD, the pause menu with its language page, help page and zoom buttons, the bag and the chest menu. Other menus open to a placeholder line. The save and the settings live in a dictionary in place of localStorage; nothing is written to disk.

The modules do the rules, unchanged: `title_rules.gd` and `save_rules.gd` (the art gate, the save, the question), `options_rules.gd` (the keys and the pad in each state, the pause menu, the language, the zoom, sound, fullscreen, help), `hud_rules.gd` (the HUD, the toast, the controller line), `input_rules.gd` (the pointer, key up, blur, the camera turn), `i18n_rules.gd` with 0.6's table in `fixtures/browser_i18n.json`, `a11y_rules.gd` (the page language, the focus outline, the bag's labels) and `play_rules.gd` (the bag's Drop, the room's targets, A on a drop, the drop lifetime, the bed's clock). The walls and solid furniture are `fixtures/real_terrain.gd`'s copy of `game.js:458`. The menus' button boxes are 0.6's own, from `fixtures/browser_options.json`, so the d-pad moves as in 0.6; the drawing scales them into the page's panel.

Page code in `page_demo.gd` that is not in a module, each from the 0.6 lines named in the script:

- The frame (`game.js:882`, `:495` to `:508`, `model.js:82`): the clock and the day turn, hunger, the night and new day toasts, the walk (keys and the left stick, normalised above 1, `move_speed`, the x step and then the y step against the walls) and the aim following the walk.
- The right stick's aim (`game.js:573` to `:574`): the aim, Simm's turn past 0.15 and letting go of the pointer. There is no camera turn here, since the page has no outside.
- `enterHouse` for the prefab home (`game.js:72`), without its toast: the page starts Simm in the home.
- The bed (`game.js:808`): health to the maximum, hunger at least 25, thirst at least 50, one more night, the save and "GOOD MORNING!". `play_rules.gd`'s `sleep` moves the clock.
- The prompt line (`game.js:481`) and the save points: the pause menu, blur, the bed and F5 in place of pagehide, through `save_rules.gd`'s `save_text`.
- Reading Godot's input into the modules: Godot key codes to the browser's codes, Godot's pad buttons to the standard layout, a trigger counts as held past a quarter of its travel.

The tests check the clock and hunger against `model.js:82`'s numbers, the sleep against `sleep`, the right stick's aim against `game.js:573`'s formula and the walk against the walls. The bed's health, hunger and thirst changes are not checked: health was already full in the runs.

## Keyboard and pad (eleventh slice)

As in 0.6. Title: Enter or pad A starts or continues; pad Y starts a new game, and asks first when a save is there; a click presses a button. In the question: left and right or the d-pad move, Enter, Space or A press, Esc or B close. Playing: WASD, the arrows or the left stick move; the mouse or the right stick aim; E or pad A uses the target; Esc or pad Menu pauses; I, C, K, J or pad View open the bag; 1 to 6 or LB and RB pick a tool; Z and V or the d-pad left and right turn the camera, which is refused in a room; + and -, the wheel, or R3 with the right stick zoom. In a menu: the arrows, WASD, the d-pad or the left stick move; Enter, Space or A press; Esc, B or Menu close; [ and ] or LB and RB change a main menu's tab.

Demo shortcuts, not in 0.6, also listed on the page's bottom strip:

- F1 to F4 load a preset: a fresh page with nothing stored (the default); the checkpoint_v6 save of `fixtures/browser_saves.json`; a page whose art fails; the tenth slice's room with 19 of 20 slots and a berries drop that ends at world age 5008.
- F5 saves the page to memory, as 0.6 does on pagehide. F9 saves and reloads the page from memory. F6 moves the world age 600 s on.
- In the bag, up and down pick an item and Enter or pad A drop one; 0.6 has a Drop button per item (`game.js:66`).
- Simm starts in the home's first floor, and the way out shows a note in place of the outside.

## Findings (eleventh slice)

1. 0.6's two language boxes are one above the other, so d-pad right does nothing on the language page; down moves to Eesti (G7-105).
2. Before the first frame the controller line is the page's own Estonian text, also with English chosen; the first frame writes the line in the language (G7-106).
3. Right after a drop at the entry facing right, the stone and the way out both score 16, so the locked way out stays the target and A there would go outside. This is `play_rules.gd`'s rule shown in the page, not a new browser run (G7-107).
4. A script error in Godot stops only the function it is in; the caller goes on. A draw counter at the end of `_draw` did not see an error in a helper (the first run of the mutation check missed it). Both runners now count logged errors with a `Logger` (G7-109).

## The ledger after this slice (eleventh slice)

- G7-16: a GAME-007 demo scene now points at G7-103 and G7-104.
- G7-29 and G7-70: at G7-105. G7-42: at G7-106. G7-54: at G7-104 and G7-108.

COVERAGE.md now has 564 rows: 314 plain passes, 110 with a method note, 76 proposals and 64 qualified. The ledger's 212 parts are 151 rows, 1 here, 10 pc, 14 art, 4 family, 6 design, 1 measure, 22 limit and 3 open. The 3 open parts are 3 distinct items: what "dungeon gaps" means (G3-23), which tile wins a tie (G6-66) and A on a chest with X in one pad read (G6-77). `fixtures/gap_ledger.json` is 35,702 bytes; two builds gave the same bytes.

## Files (eleventh slice)

- `demo/page_demo.gd` and `demo/page_demo.tscn`: the page.
- `project.godot`: the page as the main scene, a 1280 × 720 window.
- `tests/run_tests.gd`: seven tests, an error counter for the demo tests, and the tenth slice's open-part count made to follow the ledger.
- `tests/run_demo_frames.gd`: the page over real frames.
- `fixtures/gap_ledger_src.py`, `fixtures/build_gap_ledger.py`, `fixtures/gap_ledger.json`: the ledger update.
- No module changed.

## Tests (eleventh slice)

7 tests in `tests/run_tests.gd`; with the first ten slices the file has 112 tests and 17,237 checks, all passing. Before this slice it had 105 tests and 17,086 checks. The demo tests put the scene in the tree with its own frames off, send it key, pad button, pad axis, mouse move, click and wheel events through `handle_event`, step its frames at 60 a second and fail on any error Godot logs meanwhile.

- `test_demo_scene_present`: the main scene; the script ASCII, its loads (the eight modules, the terrain copy, three fixtures), no random numbers, clock or disk writes; the default path; the title texts and buttons of F1 to F4 against `title_rules.gd`; F4's save loaded by `save_rules.gd`.
- `test_demo_title_by_keys_and_pad`: Enter, pad A and a click start; A held on from the title; Y and the question by d-pad, arrows, B, Esc, A and clicks; the new game saved at once; the art failure; Eesti on the title and a reload.
- `test_demo_pause_and_options`: the pause menu by pad, its save and labels; the outline; 10 d-pad and 5 key moves against `move_menu` on 0.6's boxes; the language page by pad; Esc and the close cross; zoom by keys, wheel and buttons with the stored zoom and view; sound; fullscreen; help closed by A; the pause zoom buttons; a reload.
- `test_demo_hud_and_toasts`: the HUD against `hud_rules.gd`; the toast against its Hud; nothing counts in a menu; the clock and hunger; night and the new day; tools by number and shoulder; the controller line; the camera turn refused in a room.
- `test_demo_room_play`: the bag's Drop against `drop_item`; the lock at the tie; 578 walking frames with the target and lock against `choose` each frame and no frame in a wall; the slide up a wall; the full bag and the pick-up; the berries' end; the bed against `sleep` and its save; the chest; the way out.
- `test_demo_pointer_and_reload`: the mouse aim against `pointer_world` and `pointer_move`; a move of 0, 0; the right stick's aim; the left stick; key up; blur; menu hover and click; the wheel in a menu and in play; F5, F6 and F9.
- `test_demo_ledger`: the five demo parts and the 3 open parts.

`tests/run_demo_frames.gd` runs the page over real headless frames through 15 screens: the title, the art failure, a save that stops 0.6 at load, the question, the room, the pause menu, the language page, the skills menu, the help page, the bag before and after a Drop, the chest, Estonian at the largest zoom, night at the smallest zoom and walking by pad. Each step checks that its screen was drawn to the end of `_draw` and that no error was logged: 15 steps, 16 checks, 66 draws, all passing.

Mutation check: 32 changes to `page_demo.gd`, each in its own copy of the package with its own copy of `src/` and `COVERAGE.md`, with both runners run on each. 28 of 32 were caught on the first run. The four misses were a lock not carried from frame to frame (the walk took its expected lock from the page itself, and no frame of the walks had two targets within 2), hunger at 0.05 (the test used the page's own constant), an error in a draw helper (finding 4) and the y step checked at the new x (no walk went diagonally into a wall). The lock at the tie, 0.6's 0.045, the error counter and the slide up a wall were added, and the check was run again from the start: 32 of 32 were caught, each with 1 to 13 failed checks. The changes: the pad history not shared; the lock not carried; no wall check on x; hunger at 0.05; night at 299; the toast counting down in a menu; the pause menu not saving; the language not stored; the zoom not stored; no right stick aim; the pointer not kept; key up ignored; blur not saving; F9 not saving first; a menu draw stopping on an error; the bed not saving; the bag's note not translated; the title texts staying English; the bag's moves reversed; the wheel swapped; drops never ending; the day not turning; no new day toast; the walk ignoring the stick; the camera turning in a room; the controller line not written; the title's pad not starting play; the tool refusal silent; the menu hover ignoring movement; a drop with no aim; the pick-up toast not translated; the y step checked at the new x.

## Run (eleventh slice)

From `gameplay/GAME-007`, the page in a window:

```bash
godot --path .
```

The tests, headless:

```bash
godot --headless --path . --script res://tests/run_tests.gd
```

```bash
godot --headless --path . --script res://tests/run_demo_frames.gd
```

## What was looked at directly and what was not (eleventh slice)

Looked at directly: the two runners and the mutation check in Linux headless Godot 4.7.2; the ledger build in Python 3.13; `src/game.js` lines 66, 72, 458, 481, 495 to 508, 545 to 546, 573 to 574, 808 and 882; `src/model.js` lines 5 and 82. No browser was run in this slice; the browser facts the page uses come from the first ten slices' fixtures.

Not looked at:

- The page in a window. The headless runs draw to no window, so what the boxes look like, the text sizes and the layout were not seen, and there is no screenshot.
- Windows, the PC, a physical controller, a real mouse and family play were not run. The pad and the mouse were Godot input events sent by the tests.
- The outside world, the other menus' contents (bag tabs, crafting, building, skills, journal, map), the chest's moves, the second floor, sound output, a real fullscreen window and a screen reader.
- Window sizes other than 1280 × 720 and frame rates other than 60 a second.

Evidence and opinion: the tests' results, the mutation check and the source lines are evidence. That the page is useful for the port, and the questions below, are opinion.

## Limitations and questions for Codex (eleventh slice)

- The page reads Godot's input itself (key codes, the pad layout, a trigger past 0.25). For the port: should Codex's input map take this over, with the modules fed the same browser codes?
- The page is a placeholder for checking the modules by hand. For the port: is it useful to keep as a test bed beside the PC scenes, or should the next GAME-007 work stay in modules and tests?

## Rollback (eleventh slice)

Check out `gameplay/GAME-007/` and `gameplay/COVERAGE.md` from `37ff3ac` (the same files as `4ffc4ec`), and delete `demo/` and `tests/run_demo_frames.gd`.

## Twelfth slice: the 2 open GAME-006 parts

Written by Fable (Claude production session). The hourly check took this slice at 12:06 UTC on 20 Dec, when Codex's tip was `878a7bf` and the eleventh slice was in REVIEW. `AFTER_ART.md` item 7 lists GAME-007's fixtures. After the eleventh slice the ledger had 3 open parts; this slice closes the two that GAME-006 left open: which tile wins a tie when a page load moves Simm out of the water (G6-66), and A on a chest with X in one pad read (G6-77). GAME-006's files are not changed; the rules are in GAME-007's `play_rules.gd`.

## The route (twelfth slice)

`fixtures/shore_chest_route.cjs` serves `src/` from this checkout and plays browser 0.6 in headless Chromium 158 with a synthetic pad only. Its serving, the synthetic pad and the save edits are those of `room_route.cjs`, with read-only getters added for the cast, the tool in hand, `blocked`, `water`, the current target and `shorePoint`. It wrote `fixtures/shore_chest_route.json`: 26 runs, 45 steps, no page errors.

1. `scan`: one page load that reads, for every place in the map's bounds at a wet tile next to dry land (the tile's centre, the middles of two edges and a corner), the open tile centres within 5 tiles in 0.6's order, with their `Math.hypot` distances, the bits of each distance as hex and the squared distances. It sorts the places into kinds by their nearest centres and keeps the first place of each kind in each water body: the camp lake, the second lake, the pond and the sea.
2. 24 `shore_` runs: 23 put Simm, in a version 6 save, at the first place of one kind in one water body and load it by pad A on the title. The 24th, `shore_tie_row_first_blocked_lake`, also puts a chest on the row-first tile of the camp lake's row tie.
3. `chest_rod_en`: Simm on the camp lake shore at (368, 304) with 3 stone, the camp chest with 5 wood on tile (12, 9) and the rod one LB away. 21 records: A continues, LB, then A with X, A with RT, X alone, A during the cast, A with X during a cast, A with View, A with Y, A with Menu and X with View. Each pair is pressed in one pad write and each menu is closed by B.

Screenshots: `evidence/g7_52_shore_tie_row_lake.png`, `g7_52_shore_float_broken_sea.png`, `g7_53_chest_rod_at_the_lake.png` and `g7_54_chest_after_a_and_x.png`.

## Rules added (twelfth slice)

In `play_rules.gd`, a section after the tenth slice's rules:

- `js_hypot`: `Math.hypot` as V8 computes it for two values.
- `shore_points` and `recover_shore`: `recoverShorePosition` (`game.js:464` to `:468`), run by `start()` (`:125`), with `blocked` (`:457` to `:462`) and `water` passed in as Callables.
- `apply_read`: one pad read in play, as far as the chest, the menu and the cast go, applied in the order of `options_rules.gd`'s `pad_frame` events (`game.js:566` to `:570`, `:379`, `:628`, `:283` to `:285`, `:400`, `:422`), with the three toasts of `beginFishing` as tr sources.

No other module changed. The tests' map for the shore is `fixtures/real_terrain.gd`, the same copy as GAME-006's.

## Findings (twelfth slice)

1. A tie goes to the upper row, and in a row to the left tile: `recoverShorePosition` lists the centres row by row, and `Array.prototype.sort` is stable. All 15 tie runs went to the row-order first (G7-110, screenshot `g7_52_shore_tie_row_lake`).
2. `Math.hypot` decides some ties by its last bit. V8 divides both values by the larger one, sums the squares and multiplies the root back, so (112, 96) and (144, 32), both at squared distance 21760, come out as 147.5127113166862 and 147.51271131668622. The scan found 24 such places of 4,498: 4 in each lake and 16 in the sea. In the sea at (5472, 112) Simm goes to (5360, 208), second in row order; in the two lakes the smaller value happens to be the row-first (G7-110, G7-111, screenshot `g7_52_shore_float_broken_sea`).
3. A blocked row-first tile passes the tie to the next one: with a chest on tile (13, 10), Simm went to (464, 336). With no open centre within 5 tiles, Simm stays in the water (G7-110).
4. A and X in one pad read on a chest open the chest and cast nothing: A is read first, the chest menu pauses the game, and `beginAction` returns while paused. A and RT do the same. A during a cast, alone or with X, opens the chest and ends the cast with no toast (G7-112, screenshot `g7_54`).
5. chestOpen stays set after B closes the chest menu, since `closeModal` does not clear it. This slice did not check whether anything reads it later (G7-112).
6. The order inside one read matters. `pad_frame` gives the events in 0.6's order and opens each menu as it goes; applied against the state after the read, A's interact would be refused by the bag that View opened later in the same read. `apply_read` takes the events in order (G7-113).
7. X with View writes the cast toast, then the bag opens and ends the cast. RT with View, a module case: View's bag opens before RT is read, so RT casts nothing (G7-113).

## The ledger after this slice (twelfth slice)

- G6-66: which tile wins a tie now points at G7-110 and G7-111.
- G6-77: A on a chest with X in one pad read now points at G7-112 and G7-113.

COVERAGE.md now has 569 rows: 318 plain passes, 110 with a method note, 77 proposals and 64 qualified. The ledger's 212 parts are 153 rows, 1 here, 10 pc, 14 art, 4 family, 6 design, 1 measure, 22 limit and 1 open. The open part is what "dungeon gaps" means (G3-23), which needs Codex's definition. `fixtures/gap_ledger.json` is 35,688 bytes, sha256 `61cc577e…4b2c`; two builds gave the same bytes.

## Files (twelfth slice)

- `play_rules.gd`: the rules above.
- `fixtures/shore_chest_route.cjs`: the route.
- `fixtures/shore_chest_route.json`: the 26 runs, with the sources' hashes, the inputs, the steps, the scan and the page errors. 222,905 bytes.
- `evidence/g7_52` to `g7_54`: the four screenshots.
- `fixtures/gap_ledger_src.py`, `fixtures/build_gap_ledger.py`, `fixtures/gap_ledger.json`: the ledger update.
- `tests/run_tests.gd`: six tests.

## Tests (twelfth slice)

6 tests in `tests/run_tests.gd`; with the first eleven slices the file has 118 tests and 17,735 checks, all passing. Before this slice it had 112 tests and 17,237 checks. `tests/run_demo_frames.gd` still gives 15 steps and 16 checks, all passing.

- `test_shore_route_present`: Chromium 158, the same six source hashes as the tenth slice's route, 26 runs and 45 steps, no page errors, pad and record inputs only, the four screenshots and the scan's counts.
- `test_shore_tie_rule`: findings 1 to 3. Each shore run through `recover_shore` over `real_terrain.gd` with the run's chests; the first 6 centres and their bits as hex against the page's; each tie to the row-order first; the float-broken places differ in their bits and not as plain square roots; 23 runs moved; only the sea's float-broken run differs from row order; the blocked run; the guards for indoors, the boat, open ground and dry ground off a tile centre.
- `test_shore_scan_counts`: the module's own scan of the map against the page's counts by kind and water body, and the first place and winner of each kind.
- `test_chest_pad_read_rule`: findings 4 to 6. The chest run replayed write by write through `options_rules.gd`'s `pad_frame` and `apply_read`, with the menu, the cast, chestOpen, the tool, the pause and the toasts at each of the 21 records; the events of the six two-button reads; A and View applied against the state after the read.
- `test_chest_pad_read_cases`: module cases from `game.js:379` to `:400` and `:422`: RT and View; X away from water; X during a cast; the cooldown after a hit; Simm down; no target; a tree as the target; the axe; A on the chest during a cast; `js_hypot` values.
- `test_shore_chest_ledger`: the ledger's G6-66 and G6-77 parts and the one open part.

Mutation check: 29 changes to the new section of `play_rules.gd`, each in its own copy of the package with its own copy of `src/` and `COVERAGE.md`, with the full test file run on each. 25 of 29 were caught on the first run. Two of the misses cannot change a result for two values: V8's compensation is 0 after the first square and is not used after the second, and two addends give the same IEEE sum in either order. They stay in `js_hypot` to follow V8's steps. The other two were states no test reached: every dry case stood on a tile centre, which is its own nearest open centre, so dropping the water guard moved no one; and no case had a target other than a chest or none. A dry place off a tile centre and a tree as the target were added, and the check was run again from the start: 27 of 29 were caught, each with 1 to 64 failed checks, and the same two could not be. The changes: `Math.hypot` without the compensation; as the plain square root; summed in the other order; the centres column by column; the rows from the bottom; a tie to the later centre; no tie-break (GDScript's sort is not stable); 4 tiles, not 5; tile corners, not centres; `blocked` ignored; squared distance, then row order; a move in a boat; a move indoors; a move on land; the farthest centre; A not refused in a menu; A in the cooldown; A opening a chest on any target; chestOpen not set; X not refused in a menu; X not refused while down; X during a cast casting again; no shore check; no cast toast; a menu not ending the cast; a menu not pausing; a menu opening while down; the events in reverse; the menus before the buttons.

## Run (twelfth slice)

From the repository root, with Node 22 and the pre-installed Playwright and Chromium, no network:

```bash
node gameplay/GAME-007/fixtures/shore_chest_route.cjs
```

The tests are the same commands as for the eleventh slice.

## What was looked at directly and what was not (twelfth slice)

Looked at directly: the 26 runs in headless Chromium 158 (158.0.8127.36) on Linux with a synthetic pad, run by Node 22 (v22.23.5); the four screenshots; `src/game.js` lines 125, 283 to 285, 379, 400, 421, 422, 457 to 462, 464 to 468, 566 to 570 and 628; the tests and the mutation check in Linux headless Godot 4.7.2; the ledger build in Python 3.13. GAME-006's `region_rules.gd` `recover_shore_position` was read and not run: it keeps the first centre in the same scan order whose `Combat.hypot` distance is smaller, with `<`, which by reading gives the same choice as `recover_shore` here. No test in this slice runs it.

Not looked at:

- Windows, the PC, a physical controller and family play were not run. The pad was synthetic; each pair of buttons was pressed in one write, which two thumbs may not do in one frame.
- A page load in a cave or a room, and a page load in water with a boat nearby.
- A bite: no cast was left long enough.
- The Estonian page. The chest run is in English, and the tests translate the toasts through the fifth slice's table.
- Whether anything reads chestOpen after the menu closes.

Evidence and opinion: the runs, the bits, the counts, the toasts and the source lines are evidence. That the last bit of `Math.hypot` should not decide where Simm lands, and that chestOpen should be cleared on close, are opinion.

## Possible changes (twelfth slice; not 0.6, not built)

- Pick the shore tile by squared distance and then row order, so the last bit of `Math.hypot` does not decide (G7-114).
- Clear chestOpen when the chest menu closes (G7-114).

## Limitations and questions for Codex (twelfth slice)

- GAME-006's `recover_shore_position` uses `Combat.hypot`, V8's steps, so it keeps 0.6's choice at the sea's float-broken places. For the port: keep V8's bits, or pick by squared distance and row order?
- A and X in one read at a chest open the chest and cast nothing. For the port: is that the wanted result with the rod in hand?
- chestOpen stays set after the chest menu closes. For the port: clear it on close?

## Rollback (twelfth slice)

Check out `gameplay/GAME-007/` and `gameplay/COVERAGE.md` from `6192567` (the same files as `f2a044c`), and delete `fixtures/shore_chest_route.cjs`, `fixtures/shore_chest_route.json` and `evidence/g7_52` to `g7_54`.
