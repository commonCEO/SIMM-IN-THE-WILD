# GAME-002: quest journal and friends

A read-only Godot 4 view model for the six friend trades, a placeholder journal and dialog that use it, and headless tests. Written by Fable (Claude production session) from Codex's GAME-002 brief at `52a56ac` (`FABLE_NEXT_CHECK.md` and `AFTER_ART.md`) after Marten said "Start GAME-002" in this session. Codex's PC findings at `5e784db` are quoted in `gameplay/COVERAGE.md`.

## Files

| Path | Role | Ships to the PC? |
|---|---|---|
| `journal.gd` | The module. Static functions only: `state_of`, `ordered_ids`, `rows`, `details`, `summary`, `move_focus`, `keep_focus`, plus `find`, `item_list`, `request_lines`, `text` | Yes, this file only |
| `fixtures/mock_world.gd` | In-memory bag and the six trades from browser 0.6, with `offer`, `preview`, `complete`, `records`, snapshots | No |
| `fixtures/scenarios.gd` | Named bags: the empty start, Codex's Anyo, four-ready and all-six cases, and four more | No |
| `demo/journal_controller.gd` | Demo logic: focus by id, mock dialog, the one call to `complete`, DEMO shortcuts | No |
| `demo/journal_demo.tscn`, `demo/journal_demo.gd` | Placeholder journal scene: keyboard, mouse and controller | No |
| `demo/demo_input.gd` | Input actions added at runtime | No |
| `tests/run_tests.gd` | Headless tests | No |
| `evidence/` | Three 1280×720 screenshots of the demo. `.gdignore` keeps Godot from importing them | No |
| `project.godot` | Demo project root, so the module is `res://journal.gd` | No |

The module has no `class_name`, no preloads, no file access and no state of its own. It does no slot arithmetic. Nothing outside this folder references it.

## Contract

Input: an Array of records, one Dictionary per friend, built by the game.

| Field | Type | Meaning |
|---|---|---|
| `id` | String | `ranger`, `miner`, `trader`, `karjon`, `anyo` or `diego` |
| `name` | String | Display name, for example `ANYO` |
| `request` | {item: need} | What the friend asks for |
| `have` | {item: count} | Bag counts for the requested items, shown only |
| `reward` | {item: count} | What the friend gives, or gave |
| `completed` | bool | The game's saved one-time flag |
| `offer_ok` | bool | The game's own ingredient check (PC offer) |
| `fits_after_payment` | bool | The game's dry run on a copy: pay, then add both rewards |
| `slots_short` | int, optional | Free slots still needed after payment |
| `role`, `task`, `where`, `follow_up` | String, optional | Display text in the chosen language |

The state comes only from the three flags, in this order:

1. `completed` gives **completed**.
2. Otherwise, `offer_ok` false gives **missing**.
3. Otherwise, `fits_after_payment` true gives **ready**.
4. Otherwise **space blocked**.

The `have` counts never decide the state. A record with five crystals in `have` and `offer_ok` false is missing.

Output, all plain data:

- `rows(records, names, lang)`: one line per friend, the six canonical ids first in the order above, then unknown ids in input order. Repeated and empty ids are skipped.
- `details(record, names, lang)`: the selected friend's target (`Kristall 2/2`), remaining quantity per item and in total, reward or the reward already given, one action line for the state, and the follow-up.
- `summary(records, lang)`: counts per state, `ready_ids`, `blocked_ids`, the journal header and the HUD tracker. The tracker names nobody. It is empty when nothing can be handed in or made ready by freeing space.
- `move_focus(ids, focus_id, delta)` clamps at both ends. `keep_focus(ids, focus_id)` keeps the same id and falls back to the first row only when that id is gone. Neither moves focus to a ready friend on its own.

Row examples, Estonian and English:

| State | Row |
|---|---|
| missing | `LEINA · Porgand 1/3 · PUUDU` |
| space blocked | `ANYO · Kristall 2/2 · KOTT ON TÄIS · VAJA 2 KOHTA` |
| ready | `ANYO · Kristall 2/2 · VALMIS ANDMA` |
| completed | `ANYO · TEHTUD · ANDIS: Tähemetall ×4, Võlulill ×3` |
| completed, English | `ANYO · DONE · GAVE: Star metal ×4, Magic flower ×3` |

Counts are shown the browser 0.6 way, `min(have, need)/need`. With three crystals Anyo shows 2/2 in all three of Codex's space cases. The state word and the slot count are what tell them apart:

| Case (20 slots, 40 wood) | Row ends with | Action line |
|---|---|---|
| 340 stone, 3 crystal | `KOTT ON TÄIS · VAJA 2 KOHTA` | `KOTT ON TÄIS. TASU JAOKS TEE VEEL 2 KOHTA VABAKS.` |
| 320 stone, 3 crystal | `KOTT ON TÄIS · VAJA 1 KOHT` | `KOTT ON TÄIS. TASU JAOKS TEE VEEL 1 KOHT VABAKS.` |
| 320 stone, 2 crystal | `VALMIS ANDMA` | `VALMIS ANDMA. MINE TEMA JUURDE.` |

A completed friend shows the reward from the record's `reward` field, never from the bag, so the history stays after the player spends it.

How the demo uses it, which is one way the PC could:

- `records()` in the fixture calls `offer` and `preview` per friend. It never calls `complete`.
- Every refresh rebuilds the records and keeps focus by id.
- A in the journal inspects. It shows a message and pays nothing.
- A in the dialog refreshes first. Missing or completed: it explains and does not call the game. Ready or space blocked: it calls `complete` once, as the browser button does when the items are in the bag. A refusal shows the refreshed action line.

## Run the demo

Open this folder in Godot 4 and press F5. It was run here only with Godot 4.7.2 on Linux. `project.godot` declares 4.6 to match GAME-001, and that version was not tried.

| Action | Keyboard | Controller |
|---|---|---|
| Move focus | Up/Down or W/S | D-pad or left stick past 0.40 |
| Inspect (journal) or hand in once (dialog) | Enter or Space | A |
| Back: close the dialog, then the journal | Esc or Backspace | B |
| Open or close the journal | J or I | View |
| DEMO: talk to the focused friend | T | X |
| DEMO: gather 1 of the focused friend's missing items | G | Y |
| DEMO: move 20 of the largest stack to a chest | F | RB |
| DEMO: find 20 stone (only if it fits) | R | LB |
| DEMO: previous / next scenario, or jump to one | PageUp / PageDown or Tab, or 0 to 8 | LT / RT |
| DEMO: Estonian or English | L | Start |

The DEMO buttons stand in for walking to a friend, gathering and loading a bag. They are test controls only, not a proposal for the game's layout.

Mouse: a left click on a row selects it. It never pays, and it does nothing while the dialog is open. This is demo behaviour only.

Unseeded walkthrough, the same steps `test_scene_unseeded_path` runs:

1. Start. Scenario `Tühi` has an empty bag. All six rows say PUUDU and the HUD has no tracker count.
2. Leina is focused. Press Y or G three times. Each press adds one carrot. Leina's row turns `LEINA · Porgand 3/3 · VALMIS ANDMA`.
3. Press Y or G again. The message says Leina needs nothing more, and the bag still has three carrots.
4. Press X or T to talk, A or Enter to hand in, B or Esc to go back. Leina's row now says TEHTUD and lists what she gave. XP is 35.
5. Press Down four times to reach Anyo, gather two crystals, talk and hand in. XP is 70 and focus is still on Anyo.

Codex's cases:

1. Press 1 for `Neli valmis`. The header says VALMIS ANDMA: 4. Press Down four times to reach Anyo, the fourth ready friend.
2. Press 3, 4 and 5 for the three Anyo space cases. Talk and press A in each. The first two refuse and pay nothing. RB or F twice makes room in the first one.
3. Press 2 for `Kõik kuus`. All six rows say VALMIS ANDMA.
4. Press 7 for `Anyo tehtud`. Anyo's row keeps the reward as history although the bag only has stone.

## Tests

Command, from this folder:

```bash
godot --headless --path . --script res://tests/run_tests.gd
```

What was run, on 18 Dec 2026:

- Linux container, Godot 4.7.2 headless: 26 tests, 623 checks, 0 failed, exit code 0, no script errors or warnings.
- Twelve deliberately broken copies, each made in a scratch folder outside the repo, were run through the same tests. Each one failed:
  - state worked out from `have` instead of `offer_ok`: 6 failures;
  - fit after payment ignored: 29;
  - rows in input order: 4;
  - focus jumps to the first ready friend: 27;
  - A in the journal hands in: 2;
  - `complete` ignores the done flag: 2;
  - the fixture pays before the fit check: 33;
  - buttons repeat while held: 4;
  - done row reads the bag instead of the reward: 5;
  - count shows `have` instead of `min(have, need)`: 6;
  - `preview` changes the bag: 137;
  - tracker names the first ready friend: 2.
- The screenshots in `evidence/` were rendered on Linux under a virtual X display with the OpenGL 3 driver:
  - `game002_four_ready.png`: four ready, Anyo focused;
  - `game002_anyo_blocked.png`: 340 stone and three crystals, dialog after A, two slots short;
  - `game002_done_history_en.png`: Anyo done with the reward spent, in English.

What Fable did not run: Windows, the PC game, a physical controller, a local no-save adventure, family play. The scene tests feed synthetic `InputEvent` objects into `handle_event()` and `tick()`. They do not pass through the operating system or a real device. No simulated test here counts as family play.

A GDScript runtime error ends a function without raising. Each test therefore returns `true` as its last line, and a missing return is counted as a failure.

## Limitations and questions for Codex

1. **Interrupted completion is modelled three ways, not as a crash.** A stop after the copy is built and before anything is kept leaves the world unchanged. A reload from a snapshot taken before or after the trade pays once in total. A bag change while the dialog is open is rechecked on A. A crash between the PC's payment and its save was not tested; that is the PC's save path.
2. **Location phrases are empty in the fixture.** DESIGN-005 says they are per build. The module shows `where` when the PC supplies it.
3. **Follow-up texts.** The fixture uses the second sentence of the browser task for Bronkings, Salty and Karjon. Leina, Anyo and Diego have none. What the PC shows, for example Bronkings' house ordering, is Codex's call.
4. **Tracker.** DESIGN-005 counted every friend whose items are in the bag. The module counts ready and space-blocked friends separately (`VALMIS ANDMA: 2 · KOTT ON TÄIS: 1 · Seikluspäevik`), so the first number matches what can be handed in now. DESIGN-005's arrow is left out because it points at a HUD element the demo does not have.
5. **New strings by Fable, not reviewed.** PUUDU, KOTT ON TÄIS, VAJA 1 KOHT and VAJA N KOHTA, TOO VEEL, MINE TEMA JUURDE, ANDIS, the header, and their English. Item names, roles, tasks, TASU, the button text and the thanks line are browser 0.6 strings. "ANDSIN SULLE" is DESIGN-005's past-tense receipt.
6. **Fixture rules are browser 0.6, not PC.** The fixture adds 35 XP per trade and does not model level-ups, chests near the player, or the PC's own offer and save code.
7. **The demo keeps the journal open behind the dialog** and uses X or T for talking. In the game the player walks to the friend.
8. **Stick edge.** As in GAME-001, Godot's action deadzone counts exactly 0.40 as pressed; the browser needs more than 0.40.

## Rollback

Delete `gameplay/GAME-002/` and the GAME-002 section of `gameplay/COVERAGE.md`. No other file in the repo refers to them.

Next item in Codex's queue: GAME-003, exploration and finite rewards, per `AFTER_ART.md`. One GAME item is active at a time.
