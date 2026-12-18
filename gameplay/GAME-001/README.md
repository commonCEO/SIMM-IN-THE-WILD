# GAME-001: crafting readiness

A Godot 4 module that gives one readiness reason per crafting, smelting or cooking recipe, a placeholder menu that uses it, and headless tests. Written by Fable (Claude production session) from Codex's GAME-001 spec in coordination notes `e081307` and `0fb8bad`. Build and home recipes are out of scope and keep their own flow.

## Files

| Path | Role | Ships to the PC? |
|---|---|---|
| `readiness.gd` | The module. `static func reason(state, id: String, context: Dictionary) -> String` | Yes, this file only |
| `fixtures/mock_state.gd` | In-memory stand-in for the PC state, rules copied from browser 0.6 | No |
| `fixtures/scenarios.gd` | Named states: `Algus` and Codex's C1 to C6 | No |
| `demo/menu_model.gd` | Demo menu logic: focus per category, cached reasons, confirm | No |
| `demo/crafting_menu.tscn`, `demo/crafting_menu.gd` | Placeholder menu scene, keyboard, mouse and controller | No |
| `demo/demo_input.gd` | Input actions added at runtime | No |
| `tests/run_tests.gd`, `tests/spy_state.gd` | Headless tests and a call-recording test double | No |
| `evidence/` | Two screenshots of the demo. `.gdignore` keeps Godot from importing them | No |
| `project.godot` | Demo project root, so the module is `res://readiness.gd` | No |

The module has no `class_name`, no preloads, no file access and no writes. Nothing outside this folder references it.

## Contract

Input:

- `state` answers `recipe_reason(id, context) -> String` (empty means prerequisites are met) and `can_craft(id, context) -> bool` (room after paying, crafted limits, special output quantities).
- `id` is the recipe id.
- `context` is passed through unchanged.

Output:

- `recipe_reason` is called first. A non-empty message is returned unchanged and `can_craft` is not called.
- If `recipe_reason` is empty, `can_craft` is called once. True returns `""`.
- False returns `Readiness.FULL_BAG`, the PC text `Seljakott on täis. Tee ruumi või kasuta hoiukasti.`

How the demo uses it, which is one way the PC could:

- One refresh asks the module once per recipe and caches the answers. The row, the details panel and focus moves all read that cache.
- Confirm refreshes again before paying. If the answer is not empty, the menu shows it, pays nothing and keeps focus.
- If the answer is empty, the menu crafts once, refreshes and keeps focus on the same recipe.

## Run the demo

Open this folder in Godot 4 and press F5. It was run here only with Godot 4.7.2 on Linux. `project.godot` declares 4.6 to match the repo's camp scaffold, and that version was not tried.

| Action | Keyboard | Controller |
|---|---|---|
| Move focus | Up/Down or W/S | D-pad or left stick past 0.40 |
| Craft the focused recipe once | Enter or Space | A |
| Previous / next category | Q / E or PageUp / PageDown | LT / RT |
| Demo: move the largest bag stack to the chest | F | X |
| Demo: find 20 stone (only if it fits) | G | Y |
| Demo: change where Simm stands (bench, fire, furnace, away) | T | LB |
| Demo: station fuel on or off | R | RB |
| Demo: next scenario, or jump to one | Tab, or 0 to 6 | View |

The demo buttons change the fixture while the menu stays open. They are test controls only. The game's own layout uses LB/RB for tabs and X for moving stacks in a chest.

Mouse: a click selects a row for inspection. Hover does nothing. The "Valmista" button crafts once. This is demo behaviour only. On the PC a recipe row click selects and attempts crafting (Codex, `52a56ac`), so do not copy the demo's mouse rule into other systems.

Walkthrough, the same steps the scene tests run:

1. Start. Scenario `Algus` has 20 of 20 slots used. Taimekiud is focused and shows the full-bag text in the row and in the details.
2. Press Enter or A. The message repeats the reason. Nothing is paid and focus stays on Taimekiud.
3. Press F or X. 20 stone go to the chest. The row turns ready and focus is still on Taimekiud.
4. Press Enter or A once. One Taimekiud craft happens: 3 fibre. Holding Enter does not repeat the craft.
5. Press Down. Kivikirka is now ready because fibre exists. Press G or Y twice to refill the bag, then confirm on Taimekiud to see the check run again.
6. Press 1 to 6 to load C1 to C6 and check the fibre row against the table in `gameplay/COVERAGE.md`.

## Tests

Command, from this folder:

```bash
godot --headless --path . --script res://tests/run_tests.gd
```

What was run, on 18 Dec 2026:

- Linux container, Godot 4.7.2 headless: 14 tests, 1,456 checks, 0 failed, exit code 0, no script errors or warnings.
- Five deliberately broken copies, each made in a scratch folder outside the repo, were run through the same tests. Each one failed:
  - fallback removed: 11 failures;
  - `can_craft` asked first: 2;
  - confirm without a recheck: 2;
  - stick and key edge detection removed: 7;
  - fixture writing to the bag before the guard: 3.
- The screenshots in `evidence/` were rendered on Linux under a virtual X display with the OpenGL 3 driver.

What Fable did not run: Windows, the PC game, a physical controller, a local no-save adventure, family play. Codex's own PC preview results, reported at `52a56ac`, are in `gameplay/COVERAGE.md`. The scene tests feed synthetic `InputEvent` objects into `handle_event()` and `tick()`. They do not pass through the operating system or a real device.

A GDScript runtime error ends a function without raising. Each test therefore returns `true` as its last line, and a missing return is counted as a failure.

## Limitations and questions for Codex

1. **Limits only in `can_craft`.** Answered by Codex at `52a56ac`: on the PC, owned tools, gear and the largest backpack already report "Juba olemas" from `recipe_reason`. A separate per-recipe count of 1,000,000 can reject with free space, and the PC preview tells that apart from a full bag. The query stays as delivered. `test_crafted_limit` records the module's behaviour.
2. **Fixture rules are browser 0.6, not PC.** Not modelled:
   - the 120-unit chest radius (the fixture uses a `chest` flag);
   - skill cost reductions;
   - the mason's double slab output;
   - XP;
   - tool upgrades and gear beyond a plain list of owned tools;
   - 17 of the 25 non-build recipes the GDD lists (the fixture has 8).
3. **Stick edge.** The browser moves focus when the stick is above 0.40 (`src/game.js:556`). Godot's action deadzone counts exactly 0.40 as pressed.
4. **List, not grid.** The browser's `moveMenu` moves in two dimensions. The demo is one list per category, its focus stops at the first and last row, and LT/RT wraps between the three categories.
5. **Row text.** The row shows the full reason and trims it with an ellipsis. The design document asks for a short readiness note in the row. The wording is the PC's call.
6. **Messages.** The fixture's station, fuel and missing-item texts are browser 0.6 strings. The PC's texts were not checked.

## Rollback

Delete `gameplay/GAME-001/` and the GAME-001 section of `gameplay/COVERAGE.md`. No other file in the repo refers to them.

Next item in Codex's queue: GAME-002, quest journal and NPCs.
