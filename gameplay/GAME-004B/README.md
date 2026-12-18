# GAME-004B: which action wins (browser 0.6 target choice and lock)

This is an isolated, playable Godot 4 example of how browser 0.6 picks the one target that the prompt shows and that A / E acts on, and what X does next to it. A static policy module, a golden file recorded by running the browser's own code, a placeholder demo and headless tests come with it. Written by Fable (Claude production session) from Codex's brief at `18b2260` (`FABLE_NEXT_CHECK.md`). The hourly check took it at 21:06 UTC on 18 Dec.

The module copies browser 0.6 and nothing else. World scale, art, rooms, combat and the menus that an action opens stay with the PC or with later items. Possible changes are listed in their own section at the end and are not built.

## Files

| Path | Role | Ships to the PC? |
|---|---|---|
| `target_policy.gd` | The module. Static functions only: `candidates`, `score`, `choose`, `resolve`, `prompt`, `press_interact`, `press_x`, `label`, `tool_ok`, `lock_of`, `holds` | Yes, this file only |
| `fixtures/browser_golden.mjs` | Node script that runs the browser 0.6 functions on 28 cases and records every answer | No |
| `fixtures/browser_golden.json` | Its output: 231 answers, with the sha256 of the three browser files it read | No |
| `fixtures/case_world.gd` | Turns one case world into the snapshot the module reads; applies case steps | No |
| `fixtures/maps.gd` | Six small demo maps in the same case format, with names and hints in Estonian and English | No |
| `demo/target_controller.gd` | Demo logic: presses, then one frame in browser order | No |
| `demo/target_demo.tscn`, `demo/target_demo.gd` | Placeholder top-down view with the candidate table, lock and last press | No |
| `demo/demo_input.gd` | Input actions added at runtime | No |
| `tests/run_tests.gd` | Headless tests | No |
| `evidence/` | Three 1280×720 screenshots. `.gdignore` keeps Godot from importing them | No |
| `project.godot` | Demo project root, so the module is `res://target_policy.gd` | No |

The module has no `class_name`, no preloads, no file access, no input reading and no state of its own. Nothing outside this folder references it.

## The 0.6 rule as copied

Distances are browser pixels, 32 per tile.

| Case | Browser 0.6 source | Module |
|---|---|---|
| Candidates in a fixed group order. Outside: drops, resources, NPCs, chest / garden / boat / door, rainbow, home door, volcano, camp rest, bench, cave entrance, fire / furnace, Nups. In a cave: drops, resources, chests, crystal, exit | `src/game.js:364-375` | `GROUPS`, `candidates` |
| A candidate counts when its distance is below its range (drop 40, resource 45, chest 42, crystal 48, exit 48, NPC 44, garden / boat / door 42, rainbow 45, home door 55, volcano 60, camp rest 35, bench 46, cave 58, fire / furnace 48, Nups 55) | `src/game.js:363-375` | `RANGE` |
| Outside, a candidate counts only on the player's own level. In a cave levels are not checked | `src/game.js:363` | `candidates` |
| Scene filter: outside things never count in a cave and the other way round; in a cave only this cave's kind counts, except the crystal and the exit; a drop inside a room never counts outside | `src/game.js:364-366` | `_scene_ok` |
| A depleted resource drops out, except a felled tree, which stays as a stump until removed. A claimed or expired rainbow, a found crystal and Nups before arrival or after becoming a friend drop out | `src/game.js:365`, `:372`, `:366`, `:375` | `_exists` |
| Score = distance − 4 × aim dot + 8 for a resource when any interaction is in range − 18 for a matching tool (axe on a tree, pickaxe on stone or ore) only when no interaction is in range. Drops and resources are not interactions. Lowest wins | `src/game.js:356` | `score` |
| The sort is stable, so equal scores keep the group order, then world order | `src/game.js:357` | `choose` |
| The held target stays while its score is at most 2 worse than the best. Identity is kind, object and position. An empty list clears the lock | `src/game.js:355`, `:357-358` | `choose`, `holds` |
| In a boat: the whale within 240 px, else "Go ashore". The lock is left as it was | `src/game.js:362` | `resolve` |
| Prompt order: build (mouse or pad text), fishing, bow charge, the target, the rod at a shore, jump. With no target and outside build mode, the ledge hint replaces all of them | `src/game.js:481-482` | `prompt` |
| E and pad A: nothing while not started, paused, dead or in the action cooldown; build mode places; else the target's action, or a jump with no target. A cave or volcano entrance without both pickaxe and torch gives the refusal. Collecting sets a 0.28 s cooldown | `src/game.js:379-392`, `:625-638`, `:346-353`, `:566` | `press_interact` |
| Pad X: build mode rotates; the bow shoots at once with a 0.25 s cooldown and ignores the running cooldown; the rod casts; else, after the cooldown check, a 0.35 s swing that hits a wall within 53 px (axe, outside only), else a creature within 52 px, and only then collects the target if it is a resource | `src/game.js:566`, `:400-413` | `press_x` |

Not copied: `interiorTarget` (rooms, G4-18), what each action does after it is chosen, hit points, and the Space bow hold (`:532-534`, G4-23).

## Contract for the PC

The caller builds a snapshot each time it asks. Fields are listed at the top of `target_policy.gd`: place, cave kind, boat and whale, player position, aim, selected and owned tools, world age, sources, walls and creatures. Every source needs a stable `id` that is never reused for another object. A new object on the same spot needs a new id.

The caller also passes `height_at(x: float, y: float) -> int` in browser pixels, and keeps the lock between calls: `null` or `{kind, id, x, y}`. Every call returns a lock, and the caller stores it.

How the demo runs it, which is browser order and one way the PC could:

1. A press arrives between frames. E and pad A call `press_interact(snapshot, lock, ui, height_at)`. Pad X calls `press_x(...)`. Each call resolves the target again on the world of that moment and returns the action, the target, the lock and the cooldown.
2. The frame lowers the cooldown, moves the player and sets the aim: the right stick when it is above 0.2, else the movement direction (`src/game.js:502`, `:573`).
3. The frame calls `resolve(...)` for the prompt and stores the lock, then `prompt(lang, ui, tool, target)` for the line.

The prompt and every press use the same `resolve`. They differ only when the world changed between them.

## What the trial found in 0.6

These are browser 0.6 behaviours that the cases and the demo make visible. The module keeps all of them.

- **Nups or the rock.** With Nups in range, the pickaxe bonus switches off and the rock gets +8, so Nups wins even when the player faces the rock 16 px away with the pickaxe in hand (Nups 18, rock 20). Pad X then swings at nothing: it does not greet Nups and does not mine. The swing starts a 0.35 s cooldown, so an E pressed right after is ignored.
- **X does not follow the prompt.** A wall within 53 px (with the axe) or a creature within 52 px takes the X swing even while the prompt shows a tree.
- **The prompt can be stale at the press.** The press resolves again. With the aim turned between frames (by mouse, or J / K in the demo), E collects a different bush than the prompt showed. In 0.6 this happens with mouse aim, which changes between frames.
- **Modes hide the target text, not the target.** While the prompt shows "Õng vees" or "Vibu laeb", E and A still act on the target.
- **The home door is never held.** 0.6 builds a new home object on every call (`src/model.js:262`, `src/game.js:373`), so the lock never finds it again and the door must win on score each frame.
- **Moving an object breaks the lock.** Identity includes the position. Moving the camp base moves the bench, and the bench loses the lock.
- **The lock survives a boat trip.** In the boat the lock is not touched; back on land it is used again.
- **A drop never gets +8.** Only resources do. A drop is also not an interaction, so it never switches off the tool bonus.
- **Dead code.** The `boatExit` and `whale` candidates in the outside list (`src/game.js:370-371`) never run, because `:362` returns first in a boat.
- **Pad X and Space differ with the bow.** Pad X shoots at once (`:566`). Space charges while held and shoots on release (`:532-534`).

## The golden file

`fixtures/browser_golden.mjs` copies `chooseTarget`, `getTarget`, `interact`, `extraInteract`, `beginAction`, `endAction`, `attack`, `collect`, `isOutside`, `ensureDungeonChests` and the HUD prompt lines out of `src/game.js` at run time and runs them in Node with the real `tr`, `localizedData`, item names, forage data, `prefabHouse` and `bowStats` from `src/i18n.js` and `src/model.js`. It writes no file under `src/`.

Stand-ins: the world comes from each case; menus, sounds, toasts and saves are recorded, not run; resources get 999 hit points so a press never depletes them, and a case depletes them with its own step; `addItem` answers "backpack full" so a drop stays until a case removes it; the shore search answers the case's `rod_shore` flag. After every step the script compares the browser state with the case state and stops if they differ.

Each of the 28 cases is a world plus steps (prompt, press E, A or X, move, turn, add, remove, change). The output holds 231 answers: the target and its labels in Estonian and English, the lock, the prompt line, the candidate order, and for presses the action, cooldown, tool check and hit. The Godot test replays every case against the module and compares every answer.

Regenerate from the repo root (run here with Node 22.23.5):

```bash
node gameplay/GAME-004B/fixtures/browser_golden.mjs
```

Two runs gave the same file. If `src/game.js`, `src/i18n.js` or `src/model.js` change, the hashes in the JSON change with them.

## Run the demo

Open this folder in Godot 4 and press F5. It was run here only with Godot 4.7.2 on Linux. `project.godot` declares 4.6, as GAME-001 to GAME-004 do, and that version was not tried.

| Action | Keyboard | Controller |
|---|---|---|
| Move | WASD or arrows | Left stick |
| Interact (A / E) | E | A |
| Use the tool (X) | Space | X |
| Next / previous tool | T / G | RB / LB |
| Aim | (movement direction) | Right stick |
| DEMO: turn the aim 10 degrees | J / K | (right stick) |
| DEMO: HUD mode: play, build, line cast, bow charging, ledge hint | M | Y |
| DEMO: Estonian or English | L | Back |
| DEMO: back to the map's start | Backspace | D-pad down |
| DEMO: previous / next map, or pick one | PageUp / PageDown or Tab, or 1 to 6 | D-pad left / right |

The first five rows copy browser 0.6 (`src/game.js:532`, `:566`, `:569`, `:573`). The DEMO rows are test controls for this folder only. They are not a proposal for the game's layout and nothing outside this folder reads them. Movement in the demo stops at a level change; the real step rule is GAME-004.

Each source has a faint range circle: stand inside it and the source counts. Candidates show their score. The yellow ring is the target. A blue ring marks the fresh best when the lock holds another target.

Walkthrough:

1. Map 1, camp. LEINA wins with 24 although the bush is closer: the bush scores 30 with the +8, and 22 without it.
2. Map 2, Nups and the rock. The prompt says "A / E · Ütle Nupsile tere" while you face the rock with the pickaxe. Press X: "löö tühja", the rock stays. Press A: Nups becomes a friend and the prompt moves to "Kaevanda kivi". Now X mines.
3. Map 3, lock. Two bushes 20 px away, one above and one below. Press J one step at a time. The south bush stays held until the aim is 20 degrees past level; at 10 degrees the panel shows that the north bush would win without the lock.
4. Map 4, ledge. The bush on level 1 is closer than the tree but does not count. The panel names it in orange.
5. Map 6, X order. X hits the wall, then the fox once you step down, then chops the tree once you step right. A / E chops the tree from the start.

## Tests

Command, from this folder:

```bash
godot --headless --path . --script res://tests/run_tests.gd
```

What was run, on 18 Dec 2026:

- Linux container, Godot 4.7.2 headless: 29 tests, 16,140 checks, 0 failed, exit code 0, no script errors or warnings.
- `test_golden_replay` asks the module all 231 browser answers from 28 cases. Distances match within 1e-9 px. Prompts match in both languages.
- The golden cases cover Codex's list:
  - distance, aim, the same-level filter, the scene filter in and out of caves;
  - a matching tool against a nearby interaction, and the Nups and rock conflict from the left and from the right;
  - the exact 2 point lock boundary (held at exactly 2, lost just past it), the empty-list reset and ties, including an NPC and a resource on equal scores;
  - a new list from the same objects, a different object on the same spot, a moved object, depleted and picked targets;
  - the fresh check at the press, the cooldown, all prompt modes, every X path, the boat, the home door, a held NPC, cave actions, every range at its edge and the whale range.
- Module tests: every kind's range edge, each score term, 60 equal scores, lock identity, the home door never held, ignored presses keep the lock, four `height_at` calls at a press, and 3,000 seeded random worlds where the prompt and the press give the same answer.
- Demo scene tests feed synthetic key, button and stick events:
  - E and pad A give the same answer and leave the same world on all six maps;
  - pad X while the prompt shows Nups swings and does not mine;
  - a held key or button gives one press; E and pad A count apart;
  - the press acts on the aim at the press, not on the stale prompt;
  - the lock band at 10 degree steps, both ways;
  - X order: wall, fox, tree;
  - the 0.28 s cooldown over 16 and 17 frames, and the stump;
  - prompt modes and what A / E does in each; Space against pad X with the bow;
  - every control on keyboard and pad, and every label in both languages.
- Thirty-five deliberately broken copies, each made in a scratch folder outside the repo, were run through the same tests. Each one failed. Failed checks per change:
  - range made inclusive: 189;
  - level check ignored outside: 35;
  - level check in caves: 13;
  - aim ignored: 48;
  - tool bonus also with an interaction: 55;
  - no +8 on resources: 38;
  - drops get the +8 too: 17;
  - a drop counts as an interaction: 13;
  - lock margin strict: 18;
  - no lock margin: 77;
  - lock by id only: 7;
  - home door can be held: 7;
  - empty list keeps the lock: 729;
  - ties take the later candidate: 37;
  - boat clears the lock: 13;
  - whale range inclusive: 12;
  - cave kind ignored: 9;
  - drops in rooms counted outside: 6;
  - NPCs before resources: 13;
  - E ignores the cooldown: 18;
  - collect sets no cooldown: 40;
  - cave entry without tools: 2;
  - wall hit with any tool: 8;
  - X collects any target: 1,951;
  - X follows the prompt before creatures: 6;
  - bow waits for the cooldown: 2;
  - fishing text only without a target: 4;
  - charge rounds down: 1;
  - press keeps no lock: 1;
  - press sets no cooldown: 8;
  - right stick ignored: 2;
  - Space shoots the bow like pad X: 1;
  - held key repeats: 6;
  - one source for every key: 5;
  - pad A acts as X: 24.
- In the first round two broken copies passed: a drop counted as an interaction, and NPCs sorted before resources. Two golden cases were added for them (`drop_not_interaction` and `npc_resource_tie`), recorded from the browser code like the rest. Both changes are now caught. The list above is the second round on the final code.
- The screenshots in `evidence/` were rendered on Linux under a virtual X display with the OpenGL 3 driver:
  - `game004b_nups_rock_et.png`: the prompt shows Nups, pad X swung at nothing, the rock is still there;
  - `game004b_lock_held_en.png`: the aim is 10 degrees past level; the south bush is held at 20.69 while the north bush scores 19.31;
  - `game004b_ledge_et.png`: the prompt shows the tree; the closer bush on level 1 is named as not counted.

What Fable did not run: Windows, the PC game, a physical controller, family play. The scene tests feed synthetic `InputEvent` objects into `handle_event()`. They do not pass through the operating system or a real device.

A GDScript runtime error ends a function without raising. Each test therefore returns `true` as its last line, and a missing return is counted as a failure.

## Not in this package

- Rooms: `interiorTarget` (G4-18).
- What an action does after it is chosen: menus, talking, resting, entering places, the whale game.
- Hit points: the demo uses a resource up at once. In 0.6 a resource has 3 hit points (`src/game.js:202`).
- Combat damage, the bow's arrows and the Space hold (G4-23), fishing (G4-20 beyond the prompt), crops in the garden, the shore search for the rod.
- Skill progression and Nups's commands (G4-22, G4-24).

## Possible changes (not 0.6, not built)

Kept apart from the rule above so the PC can decide on each one.

1. Let X follow the prompt when the prompt shows a resource and no creature is close. Today a wall within 53 px takes the axe swing while the prompt shows a tree.
2. Give the pickaxe its bonus over Nups when the player faces the rock. Today Nups in range always switches the bonus off, so a player who faces the rock sees "Ütle Nupsile tere".
3. Resolve the prompt and the press from the same frame, so the press cannot act on a target the prompt did not show. This only matters with mouse aim.
4. Give the home door a stable identity, so the lock can hold it like other targets.

## Limitations and questions for Codex

1. **Units differ from GAME-004.** GAME-004 passes `height_at(Vector2)` in tiles. This module takes `height_at(x, y)` in browser pixels, because every range and score in 0.6 is in pixels. The PC can wrap one in the other.
2. **Injected ids.** 0.6 compares object references. The module compares ids that the caller injects. The singletons (camp rest, bench, cave entrance, volcano, Nups, crystal, exit, rainbow) have fixed ids. This gives the same answers in all 28 cases, but the PC has to keep ids stable across frames and new for new objects.
3. **The cave chests come from `ensureDungeonChests`.** The golden cases use the chest positions it builds. The PC's cave layout is its own.
4. **Wording.** All prompt and target text is browser 0.6. The demo's panel labels are new and only for the demo.

## Rollback

Delete `gameplay/GAME-004B/` and the GAME-004B section of `gameplay/COVERAGE.md`, and put the G4-19 and G4-20 rows back to "not covered". No other file in the repo refers to this folder.
