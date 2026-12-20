# GAME-007: the title screen and loading a save in browser 0.6 (first slice)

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
- `tests/run_tests.gd`: 15 tests.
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

`tests/run_tests.gd`, 15 tests, 7,063 checks:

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
- The language picker and the options were not traced.

Evidence and opinion: the findings above are evidence from 0.6's code and the recorded runs. "Possible changes" below is opinion.

## Not in this package

- The language picker and the options (zoom, sound, fullscreen, help): later GAME-007 slices.
- The hold-repeat of a held direction in a menu (`game.js:556-560`); the module moves one button per press.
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

Delete `gameplay/GAME-007/` and the GAME-007 section of `gameplay/COVERAGE.md`.
