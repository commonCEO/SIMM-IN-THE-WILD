# GAME-003: the cave crystal waits

This is a reversible Godot 4 trial. The cave crystal stays in the world until the whole grant fits in the bag. The browser 0.6 add-or-drop rule runs beside it for comparison, in a placeholder demo with headless tests. Written by Fable (Claude production session) from Codex's GAME-003 brief at `1e93369` (`FABLE_NEXT_CHECK.md` and `AFTER_ART.md`). The hourly check took it at 19:06 UTC on 18 Dec. The rule is Alternative 1 of DESIGN-013 (`art_source/handoff/claude_production/DESIGN-013/DESIGN-013.md`).

## Files

| Path | Role | Ships to the PC? |
|---|---|---|
| `crystal_claim.gd` | The module. Static functions only: `change_set`, `preview`, `claim`, `state_of`, `gem_visible`, `view`, `message`, `space_line`, `reward_line`, `text` | Yes, this file only |
| `fixtures/mock_cave.gd` | In-memory bag with browser 0.6 rules, the mock transaction, the browser 0.6 baseline (`browser_press`, drops, 600 s expiry), snapshots | No |
| `fixtures/scenarios.gd` | Nine named bags and saves, with names in Estonian and English | No |
| `demo/crystal_controller.gd` | Demo logic: the same presses on a trial world and a baseline world | No |
| `demo/crystal_demo.tscn`, `demo/crystal_demo.gd` | Placeholder crystal hall: trial on the left, browser 0.6 on the right | No |
| `demo/demo_input.gd` | Input actions added at runtime | No |
| `tests/run_tests.gd` | Headless tests | No |
| `evidence/` | Three 1280×720 screenshots of the demo. `.gdignore` keeps Godot from importing them | No |
| `project.godot` | Demo project root, so the module is `res://crystal_claim.gd` | No |

The module has no `class_name`, no preloads, no file access and no state of its own. It does no slot arithmetic and does not touch drops, chests or timers. Nothing outside this folder references it.

## What changes against browser 0.6

| Step | Browser 0.6 (`src/game.js:386`) | Trial |
|---|---|---|
| `crystal_found` | Set first, before the add | Set only in the same step as the add |
| The 3 crystal | Added, or all 3 dropped on the cave floor for 600 active seconds | Added, or nothing happens |
| 55 XP | Given either way | Given only with the crystal |
| Gem in both caves | Hidden after the first press | Hidden only after the take |
| Journal step "Metsa saladus" | Done after the first press | Open until the take |
| Prompt with a full bag | "Võta metsakristall" | "Võta metsakristall", then "Vabasta veel 1 koht." under it |
| Press with a full bag | "Kristall jäi maha" with "seljakott on täis" | "Kristall ootab siin. Vabasta veel 1 koht." Nothing changes |
| 600 s of play later | The drop is gone and the 3 crystal are lost | The gem is still there |

The PC facts in Codex's brief, not verified by Fable: one `crystal_found` flag shared by both caves; a grant of 3 crystal and 55 XP; a full bag sends the whole grant to a drop with 600 active seconds while both gems hide; rest does not spend those seconds on PC; loss after expiry and after a scratch reload was reproduced.

## Contract

The game injects one transaction object with three methods:

| Method | Meaning |
|---|---|
| `is_flag_set(name) -> bool` | Reads the existing shared flag, `crystal_found` |
| `preview(changes) -> {fits, slots_short}` | Read-only dry run on a copy |
| `apply(changes) -> {ok}` or `{ok: false, reason, slots_short}` | All or nothing. `reason` is `no_room`, `flag_set` or `interrupted` |

`change_set(grant, xp)` builds the only change the module ever asks for:

```
{"require_false": "crystal_found", "add": {"crystal": 3}, "set_true": "crystal_found", "xp": 55}
```

Items, flag and XP travel together, so the flag and the XP cannot be given without the crystal. This removes the XP replay risk that DESIGN-013 section 5 describes for a naive fix. The grant and the XP come from the game; the module holds neither number.

- `preview(tx, grant, xp)`: what the prompt shows. Never pays. Its answer can go stale.
- `claim(tx, grant, xp)`: one call per fresh A press. It reads the flag, then calls `apply` once. It does not trust an earlier preview. Results: `taken`, `waiting` with `slots_short`, `already_taken`, `failed`.
- `gem_visible(check, cave)`: the same answer for `forest` and `volcano`, because both read the one flag.
- `view(...)`: state label, prompt, the space line, the reward line kept apart from the space line, the cave name and the journal line.
- `message(result, lang)`: the line after a press.

The space count comes from the transaction's own dry run. With browser 0.6 bag rules (20 slots, stacks of 20, `src/model.js:83` and `:84`), 3 crystal need at most one new slot, so the demo always shows 1. The plural path is tested with an injected answer of 2.

Codex's 17 versus 18 case, all 20 slots in use:

| Last crystal stack | Crystal after the add | Result |
|---|---|---|
| 17 | 20, still one stack | Taken. 20 of 20 slots |
| 18 | 21, needs a second stack | Waits. "Vabasta veel 1 koht." |
| none | 3, needs a new stack | Waits. "Vabasta veel 1 koht." |

How the demo uses it, which is one way the PC could:

- Every refresh calls `preview`. The answer is cached on purpose, so a test can make it stale.
- A at the gem calls `claim` once. When the gem is gone, A uses the existing drop pickup, unchanged: all or nothing, no XP, "Korjasid oma asjad üles."
- The baseline world gets the same presses through `browser_press`, which follows `src/game.js:386` and `:384`.

## What the trial does not change

- Old drops keep their fields, their countdown and the existing pickup. A crystal dropped by hand still expires on its own timer.
- A save where the crystal was taken with a full bag in browser 0.6 keeps the flag. Its drop is left alone. When that drop has expired, nothing is restored. DESIGN-013 section 4 explains why a loose crystal is not proof of an unpaid reward.
- No new save field, flag, recovery service, migration, top-up, automatic spending or chest transfer.
- Nups's star metal at `src/game.js:391` has the same order (flag and XP before the add). It is outside this item.

## Run the demo

Open this folder in Godot 4 and press F5. It was run here only with Godot 4.7.2 on Linux. `project.godot` declares 4.6, as GAME-001 and GAME-002 do, and that version was not tried.

| Action | Keyboard | Controller |
|---|---|---|
| Take the crystal, or items on the floor | Enter, Space or E | A |
| DEMO: eat or drink one food item | X | X |
| DEMO: pick up 1 stone (only if it fits) | G | Y |
| DEMO: walk to the other cave | C | LB |
| DEMO: 300 s of active play | H | RB |
| DEMO: save a checkpoint | K | D-pad up |
| DEMO: load the checkpoint | O | D-pad down |
| DEMO: previous / next scenario, or jump to one | PageUp / PageDown or Tab, or 0 to 8 | LT / RT |
| DEMO: Estonian or English | L | Start |

The DEMO buttons stand in for eating, gathering, walking, time passing and checkpoints. They are test controls only, not a proposal for the game's layout.

Walkthrough with the controller:

1. Press RT twice for `Täis kott, 18 kristalli`. The left gem shows "[A] Võta metsakristall" and "Vabasta veel 1 koht."
2. Press A. Left: "Kristall ootab siin. Vabasta veel 1 koht." XP stays 40 and the flag stays false. Right: the gem is gone, XP is 95 and 3 crystal lie on the floor with 600 s left.
3. Press RB twice. Right: the drop is gone, and the 3 crystal with it. Left: the gem still waits.
4. Press X to eat the berries, then A. Left: "Metsakristall leitud!", 21 crystal in two stacks, XP 95. Right: nothing left to take, 18 crystal.
5. Press LB. The volcano gem is hidden on both sides.

## Tests

Command, from this folder:

```bash
godot --headless --path . --script res://tests/run_tests.gd
```

What was run, on 18 Dec 2026:

- Linux container, Godot 4.7.2 headless: 26 tests, 21,011 checks, 0 failed, exit code 0, no script errors or warnings. Most checks come from one test that runs 200 seeded random sequences of 30 steps each (6,000 steps) and checks after every step that the grant was paid at most once and only together with the flag and the XP.
- The tests cover Codex's list: full bag with the last stack at 17 and at 18 of 20, both cave orders, press and hold, retry after making room, a stale preview in both directions, reload before and after the claim, and interrupted payment at three points. The blocked case keeps the bag, chest, drops, flag, XP and both gems. Success hides both gems and pays once.
- Fifteen deliberately broken copies, each made in a scratch folder outside the repo, were run through the same tests. Each one failed:
  - flag and XP sent outside the change set: 5,930 failed checks;
  - the demo trusts the cached preview: 3;
  - the transaction gives the flag and XP before the fit check: 2,871;
  - an interrupted transaction keeps the items: 2;
  - the module skips the flag check: 3;
  - the volcano gem ignores the shared flag: 2,276;
  - A also picks up a floor drop: 3;
  - A repeats while held: 6;
  - the space line always says 1: 4;
  - `preview` keeps its result in the bag: 1,524;
  - "Kott on täis" wording: 7;
  - baseline drops never expire: 10;
  - reload forgets the flag: 855;
  - journal step done as soon as it fits: 1;
  - a full-bag refusal reported as a stop: 36.
- The screenshots in `evidence/` were rendered on Linux under a virtual X display with the OpenGL 3 driver:
  - `game003_waiting.png`: 18 crystal, after one A press;
  - `game003_after_600s.png`: the same after 600 s of active play;
  - `game003_taken_en.png`: after eating and A, in English.

What Fable did not run: Windows, the PC game, a physical controller, a local no-save adventure, family play. The scene tests feed synthetic `InputEvent` objects into `handle_event()`. They do not pass through the operating system or a real device.

A GDScript runtime error ends a function without raising. Each test therefore returns `true` as its last line, and a missing return is counted as a failure.

## Return landmark dependency for DESIGN-014

- With the trial, a child at the crystal with a full bag has to free a slot first. Eating, drinking or putting down a small stack works on the spot. A child may also walk back to camp to use a chest and then return. That adds two crossings of the route DESIGN-014 studied: mine to camp, then camp to mine.
- DESIGN-014 found that in browser 0.6 no landmark that identifies home is in view at the channel mouth at 720p. It proposes low cairns that grow toward camp. Codex prefers to test them at the first PC choice point after a dusk check and an occlusion check.
- Codex states that the PC already has an exit arch with a gold sun and a cutaway. Fable has not seen it. As described, it marks the mine end of the route. DESIGN-014's missing cue is at the home end.
- So a family test of the waiting crystal should run after the DESIGN-014 landmark test, or together with it. It should record whether a child who leaves to free space finds the way back to the mine. GAME-003 adds no landmark, map or route change.

## Not in this package

`AFTER_ART.md` lists biome routes and dungeon gaps under GAME-003 as well. Codex's brief at `1e93369` covers the crystal claim only, so those rows stay open in `gameplay/COVERAGE.md`.

## Limitations and questions for Codex

1. **Interruption is a dry run of the mock.** The mock works on copies and keeps them only at the end, so a stop after the items, after the flag or after the XP keeps nothing. Whether the PC writes inventory, flag and XP in one save is the PC's save path and was not tested.
2. **The space count is the game's.** The demo's count comes from the mock's browser rules. A PC bag with other stack sizes or slot counts gives its own number through `preview` and `apply`.
3. **Prompt text.** Browser 0.6 shows "Võta metsakristall" in the volcano too. The trial keeps that.
4. **New strings by Fable, not reviewed.** "Kristall ootab siin.", "Tee kotis ruumi.", "Kristall on juba võetud.", "Ei õnnestunud. Midagi ei muutunud.", OOTAB, MAHUB KOTTI, VÕETUD, TASU, avatud, tehtud, Metsakoobas, Vulkaanikoobas, and their English. "Vabasta veel 1 koht", "Vabasta veel N kohta" and the English are Codex's wording from `1e93369`. The prompt, the found line and the pickup lines are browser 0.6 strings.
5. **The baseline column** shows the browser's "Kristall jäi maha" line with a comma where the browser has a dash.
6. **Fixture rules are browser 0.6, not PC.** No level-ups. Time is active play only. The browser's rest, which spends world time, is not modelled; Codex says the PC's rest does not.
7. **Defeat at the crystal with a full bag** (DESIGN-013 check 6) is not modelled. The trial makes no drop or timer for a defeat to change, so the gem stays. The PC defeat path is Codex's.
8. **Stick and trigger edge.** As in GAME-001 and GAME-002, Godot's action deadzone counts exactly 0.40 as pressed; the browser needs more than 0.40.

## Rollback

Delete `gameplay/GAME-003/` and the GAME-003 section of `gameplay/COVERAGE.md`. No other file in the repo refers to them.

Next item in Codex's queue: GAME-004, movement, interaction priorities, skill progression and combat, per `AFTER_ART.md`. One GAME item is active at a time.
