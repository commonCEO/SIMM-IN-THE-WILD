# GAME-004: browser 0.6 step, jump and Leap rule

This is an isolated, playable Godot 4 example of the browser 0.6 step rule. A small policy module takes height and obstruction checks from the caller and works on logical terrain levels. A placeholder grid demo and headless tests come with it. Written by Fable (Claude production session) from Codex's GAME-004 brief at `cea9dfa` (`FABLE_NEXT_CHECK.md` and `AFTER_ART.md`). The hourly check took it at 20:06 UTC on 18 Dec.

The module copies browser 0.6 and nothing else. Godot world scale, art and the real collision integration stay with the PC. Possible improvements are listed in their own section at the end and are not built.

## Files

| Path | Role | Ships to the PC? |
|---|---|---|
| `step_policy.gd` | The module. Static functions only: `new_body`, `allowance`, `ceiling`, `can_step`, `is_blocked`, `try_jump`, `press`, `tick`, `input_vector`, `rotate_vector`, `speed`, `move`, `hint_active`, `target_counts`, `boat_has_target`, `prompt` | Yes, this file only |
| `fixtures/terrain.gd` | Logical grid that answers `height_at` and `obstruction_at` | No |
| `fixtures/scenarios.gd` | Eight hand-made 12 by 12 maps, with names in Estonian and English | No |
| `fixtures/progress.gd` | Gathering and Leap nodes copied from `src/model.js:68`, `:73`, `:80-81` | No |
| `demo/step_controller.gd` | Demo logic: one frame in browser `update()` order, presses, targets, view turn, pause | No |
| `demo/step_demo.tscn`, `demo/step_demo.gd` | Placeholder top-down grid with a state panel | No |
| `demo/demo_input.gd` | Input actions added at runtime | No |
| `tests/run_tests.gd` | Headless tests | No |
| `evidence/` | Three 1280×720 screenshots of the demo. `.gdignore` keeps Godot from importing them | No |
| `project.godot` | Demo project root, so the module is `res://step_policy.gd` | No |

The module has no `class_name`, no preloads, no file access, no input reading and no state of its own. Nothing outside this folder references it.

## The 0.6 rule as copied

Units: one logical tile is 1.0, which is 32 browser pixels. Levels are integers.

| Case | Browser 0.6 source | Module |
|---|---|---|
| Walking may step onto the same level or any lower level | `src/model.js:124` | `ceiling`, `can_step` |
| A jump may land on any level up to the takeoff level + 1 + Leap rank. This also holds after the body has already climbed during the same jump, so a second rise is allowed while it stays within that bound | `src/model.js:124` | `allowance`, `ceiling` |
| The takeoff level is stored once, when the jump starts | `src/game.js:61` | `try_jump` |
| A jump lasts 0.65 s. No new jump while one runs, and none in a boat | `src/game.js:61` | `try_jump` |
| The jump timer counts down every frame before the pause check, so it also runs while paused | `src/model.js:151`, `src/game.js:492-493` | `tick`, demo `frame` |
| E or pad A: nothing during the action cooldown; a target in range wins; with no target it jumps | `src/game.js:382` | `press` |
| F always tries to jump, with or without a target or cooldown | `src/game.js:532` | `press` |
| A held key does not repeat (`e.repeat` is ignored). Pad A counts only on the change from released to pressed | `src/game.js:528`, `:547`, `:566` | demo `_edge` |
| Keys and the left stick add up. Each stick axis at 0.18 or less counts as 0. Input longer than 1 is shortened to 1 | `src/game.js:495`, `:497`, `:574-575` | `input_vector`, `move` |
| Outside, the input is turned by the view (four directions). Not in a cave | `src/game.js:497`, `src/model.js:125` | `rotate_vector`, `move` |
| Walking speed 105 px/s, boat 85 px/s, speed effect ×1.5 | `src/game.js:498` | `speed` |
| The x axis moves first. The y step is checked from the new x | `src/game.js:499` | `move` |
| Obstructions are checked before the ledge. In a cave only cave walls block. Outside the map edge blocks; a boat may only enter sea water; on foot water, prefabs and solid buildings block. Trees and rocks do not block | `src/game.js:457-462`, `:499` | `is_blocked`, `_step` |
| The ledge check runs only outside. A refused ledge starts a 1.2 s hint | `src/game.js:499` | `_step`, `hint_active` |
| A target counts when it is in range and, outside, on the body's own level. A thing on a ledge above or below is not a target | `src/game.js:363` | `target_counts` |
| In a boat there is always a target (go ashore, or the whale), so A / E never jumps there | `src/game.js:362` | `boat_has_target` |
| Prompts: "A / E · <target>", else "A / E · Hüppa"; the ledge hint "Kõrgusaste · A / E või F · Hüppa üles" shows only with no target | `src/game.js:481-482`, `src/i18n.js:217-218` | `prompt` |
| Collecting sets a 0.28 s cooldown; a tool swing sets 0.35 s | `src/game.js:383`, `:403` | constants, demo |
| Leap: max rank 2, needs Gathering rank 1 | `src/model.js:73`, `:80` | fixture `progress.gd` |

The GDD on Codex's branch (`docs/GAME-DESIGN-DOCUMENT.md:119` at `cea9dfa`) says that an object behind a ledge must not take a press meant for a jump. Browser 0.6 meets that through the same-level rule in `target_counts`: a bush on the ledge above is not a target, so E or A under it jumps. The tests cover this.

## Contract for the PC

The caller passes two callables:

| Callable | Answer |
|---|---|
| `height_at(Vector2) -> int` | The terrain level at a point |
| `obstruction_at(Vector2) -> String` | `""` free, `"edge"` past the map edge, `"water"` lake or river, `"sea"` sea water, `"solid"` prefab, building or cave wall. Any other answer blocks on foot |

A body is a Dictionary from `new_body(pos, place, in_boat)` with `pos`, `place` (`outside` or `cave`), `in_boat`, `camera`, `jump`, `jump_origin`, `jumps` and `hint_until`. The functions change it in place, as browser 0.6 changes `state.player` and `state.jump`. The Leap rank is passed in on each call; the module never reads or writes points or ranks.

How the demo runs one frame, which is one way the PC could:

1. Add `dt` to the clock and call `tick` (also while paused).
2. If paused, stop here.
3. Lower the action cooldown.
4. Call `move` with the input, `dt`, the Leap rank, the clock and the two callables.

Presses arrive between frames. E and pad A call `press(body, "interact", has_target, cooldown, height_at)`. F calls `press(body, "jump", ...)`.

## What the trial found in 0.6

These are browser 0.6 behaviours that the demo makes visible. The module keeps all of them.

- The pad has no jump button of its own. With a target on the same level in range, such as a tree at the foot of a ledge, pad A uses the target. A pad player has to step out of range (45 px for a resource) before A jumps. A keyboard player has F.
- The takeoff level stays fixed for the whole jump. A jump from level 1 that crosses a level 0 dip can still land on level 2.
- The jump timer and the ledge hint keep running during a pause. A jump pressed just before pausing is used up by the time play resumes.
- During the 0.28 s cooldown after collecting, E and A do nothing, not even a jump. F still jumps.
- One jump covers about 2.1 tiles at walking speed (0.65 s × 105 px/s, less one frame). Three rises in one jump over one-tile steps (0 to 3 with Leap 2) work only when the jump starts within about 2.5 browser pixels of the first step. Two rises in one jump (Leap 1 or 2) work from about a tile away.
- In a cave the jump still starts and the prompt still says "Hüppa", but levels are not checked there, so the jump changes nothing.

## What remains a fixture

- The eight maps are hand-made. None is a slice of the browser map; `heightAt` is not ported.
- The terrain answers: water and sea cells are level 0, as in 0.6; trees and bushes are free cells.
- Progress holds only Gathering and Leap. The demo's spend key buys Gathering first, then Leap. Health, XP gain, level-ups and the other eleven skills are not modelled.
- Target choice: only trees and berry bushes; the nearest one wins. The browser score by aim, tool and target lock (`src/game.js:354-358`), drops, chests, NPCs, stations, doors and the whale are not modelled. A target press is recorded; its action (chop, gather, go ashore) is not run.
- Rooms (interiors) are not modelled. The cave has walls only.
- Build mode, fishing and bow charge prompts are not modelled.
- The speed effect is a parameter only; the demo does not toggle it.
- The demo turns the drawn grid with the view so that up on the keys stays up on the screen. The browser projection is not ported.
- World scale, art, collision shapes and the camera are the PC's.

## Run the demo

Open this folder in Godot 4 and press F5. It was run here only with Godot 4.7.2 on Linux. `project.godot` declares 4.6, as GAME-001 to GAME-003 do, and that version was not tried.

| Action | Keyboard | Controller |
|---|---|---|
| Move | WASD or arrows | Left stick |
| Interact; jump when there is no target | E | A |
| Jump | F | (none in 0.6) |
| Swing the tool (0.35 s cooldown) | Space | X |
| Turn the view | Z / V | D-pad left / right |
| DEMO: spend a point (Gathering first, then Leap) | K | Y |
| DEMO: pause | P or Esc | Start |
| DEMO: Estonian or English | L | Back |
| DEMO: back to the map's start | Backspace | LB |
| DEMO: previous / next map, or pick one | PageUp / PageDown or Tab, or 1 to 8 | LT / RT |

The game rows copy browser 0.6. The DEMO rows are test controls only, not a proposal for the game's layout. Points and ranks stay the same across maps. The demo starts with 3 points and no ranks, which allows Codex's PC split: one point on Gathering, two on Leap.

Walkthrough with the controller:

1. Map 1 (`Astmed 1, 2, 3 ja 4 taset kõrgemal`). Walk right into the level 1 ledge: refused, and the prompt turns to "Kõrgusaste · A / E või F · Hüppa üles". Press A and walk right: you are on level 1.
2. Try the level 2 ledge the same way: refused. Press Y twice (Gathering, then Leap 1). Now the jump reaches level 2. Press Y again for Leap 2 and level 3. Level 4 stays out of reach from the floor.
3. Map 2 (`Teine tõus samas hüppes`) with Leap 1: run at the 0, 1, 2 stairs, press A close to the first step and keep going. You climb both steps in one jump.
4. Map 4 (`Puu jalamil, põõsas astme peal`). Stand by the tree at the foot of the ledge: A gives "Raiu puud" and does not jump. Walk down to the bush on the ledge: A jumps, because the bush is one level up. Once you are up there, A gives "Korja marju".
5. Map 6 (`Paat merel`): the boat moves on the sea only, A gives "Astu kaldale", F does nothing.

## Tests

Command, from this folder:

```bash
godot --headless --path . --script res://tests/run_tests.gd
```

What was run, on 18 Dec 2026:

- Linux container, Godot 4.7.2 headless: 28 tests, 114,838 checks, 0 failed, exit code 0, no script errors or warnings. Most checks come from one test that runs 57,600 seeded random frames over all eight maps and Leap ranks 0 to 2. After every frame it checks that walking never rises, that a jump never passes takeoff + 1 + Leap, that the body is never inside water, a wall or past the edge (a boat only on sea water) and that every ledge refusal starts the hint.
- The tests cover Codex's list:
  - Leap ranks 0, 1 and 2, the exact upper bound and one level over;
  - ordinary walking and descent of any size;
  - a second rise in the same jump, and a third with Leap 2;
  - expiry: still jumping at 0.64 s, over at 0.66 s, 19 jumping frames at 30 fps;
  - fresh input against hold: E with key repeat, held pad A and held F each start one jump; E and pad A count as separate buttons, as in 0.6;
  - a real target taking precedence over the jump, F jumping anyway, and the target range edge (exactly 45 px is out);
  - boats, obstacles, water, the map edge and diagonal axis order, including a slide along a ledge and a y refusal after x moved;
  - ET and EN prompts, the keyboard path and the pad path through the demo scene;
  - no point spending from walking, jumping, targets or map changes, with ranks, points, level and XP compared before and after.
- Thirty deliberately broken copies, each made in a scratch folder outside the repo, were run through the same tests. Each one failed. Failed checks per change:
  - walking allows one level up: 65;
  - the allowance ignores Leap: 48;
  - the upper bound made exclusive: 107;
  - the origin re-read during the jump: 6;
  - a new jump allowed mid-jump: 2,008;
  - a jump allowed in a boat: 134;
  - a target does not win over the jump: 12;
  - E ignores the cooldown: 4;
  - F treated like E: 3;
  - y axis moved first: 4;
  - y checked from the old x: 4;
  - diagonal input not shortened: 5;
  - ledge check in caves: 8;
  - a boat may enter lake water: 1;
  - ledge checked before the obstruction: 1;
  - no ledge hint: 382;
  - hint end inclusive: 2;
  - targets on any level count: 4;
  - target range inclusive: 1;
  - stick deadzone ignored: 4;
  - view turn ignored: 3;
  - view turn reversed: 2;
  - boat at walking speed: 1;
  - no target in a boat: 3;
  - jump timer stopped while paused: 3;
  - collecting sets no cooldown: 4;
  - a jump spends a point: 3;
  - the view turns in a cave: 1;
  - a held key repeats: 8;
  - one source for every key: 7.
- The screenshots in `evidence/` were rendered on Linux under a virtual X display with the OpenGL 3 driver:
  - `game004_ledge_et.png`: Leap 0, a jump refused at the level 2 ledge, ledge prompt in Estonian;
  - `game004_second_rise_en.png`: Leap 1, on level 2 with takeoff level 0 and 0.28 s of the jump left, in English;
  - `game004_tree_target_et.png`: the tree at the foot of the ledge took the A / E press, no jump.

What Fable did not run: Windows, the PC game, a physical controller, family play. The scene tests feed synthetic `InputEvent` objects into `handle_event()`. They do not pass through the operating system or a real device.

A GDScript runtime error ends a function without raising. Each test therefore returns `true` as its last line, and a missing return is counted as a failure.

## Not in this package

`AFTER_ART.md` puts movement, interaction priorities, skill progression and combat under GAME-004, with tests for all skill branches, enemies, weapons and Nups. Codex's brief at `cea9dfa` asks for the step rule first. The rest stays open as rows in `gameplay/COVERAGE.md`.

## Possible improvements (not 0.6, not built)

Kept apart from the rule above so the PC can decide on each one.

1. A pad jump that a target cannot take. Today a tree at the foot of a ledge blocks climbing on the pad until the player steps away. This needs a button decision on PC.
2. Hold the jump timer while paused, so a press just before pausing is not lost.

## Limitations and questions for Codex

1. **Float32 at the deadzone.** Godot stores stick values as 32-bit floats, so 0.18 arrives as slightly more than 0.18 and counts as movement. The browser compares doubles, so exactly 0.18 counts as zero there. The tests use 0.179 and 0.181.
2. **Frame order is the browser's.** The jump window is 0.65 s minus one frame because the timer ticks before the move. A PC physics step may order these differently.
3. **No world scale.** The browser's tile is 32 px and one level lifts the drawing by 12 px (`src/model.js:126`). How tall one level is on PC, and how a jump looks, are the PC's.
4. **Stick and trigger edge for demo actions.** As in GAME-001 to GAME-003, Godot's action deadzone counts exactly 0.40 as pressed for LT and RT; the browser needs more than 0.40.
5. **Wording.** All prompt text is browser 0.6. The demo's panel labels are new and only for the demo.

## Rollback

Delete `gameplay/GAME-004/` and the GAME-004 section of `gameplay/COVERAGE.md`. No other file in the repo refers to them.
