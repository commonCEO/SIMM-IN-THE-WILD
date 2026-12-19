# GAME-004C: skills in play (browser 0.6 XP, levels, points and the 13 skills)

This is an isolated, playable Godot 4 trial of browser 0.6 skill progression: XP, levels, skill points, the 13 skills with their prerequisites and caps, refused purchases, reset and resume, and what each purchase changes in play. Two static modules, two golden files recorded by running the browser's own code, a placeholder trial bench and headless tests come with it. Written by Fable (Claude production session) from Codex's brief at `2eec797` (`FABLE_NEXT_CHECK.md`, "GAME-004C · Skills in play"). The hourly check took it at 22:06 UTC on 18 Dec and delivered it on 19 Dec.

The modules copy browser 0.6 and nothing else. The trial bench is not a second skill menu. It shows the rule and the measured effect next to the node, so the PC's own Estonian controller skill tree can be checked against the same numbers. Possible changes are listed in their own section at the end and are not built.

## Files

| Path | Role | Ships to the PC? |
|---|---|---|
| `skill_rules.gd` | Progression and menu rules. Static functions: `fresh`, `xp_to_next`, `total_xp_to_reach`, `gain_xp`, `can_learn`, `refusal`, `max_health`, `learn`, `after_death`, `to_checkpoint`, `from_checkpoint`, `problems`, `node_mark`, `node_rank_text`, `node_class`, `panel`, `menu_order`, `first_focus`, `move_focus`, `repeat_count`, `stick_direction` | Yes, as the reference rule |
| `skill_effects.gd` | What each skill changes. Static functions for hearts, melee, bow, fights, costs, slabs, fuel, resource hits and yields, stump, fish, jump ceiling, Nups slowing, enemy and animal speed, nest timing; `needs`, `probe` and `trace` for the trial | Yes, as the reference rule |
| `fixtures/browser_rules.mjs` | Node script that imports `src/model.js` and copies 21 expressions out of `src/game.js` and `src/model.js` as text, then runs them on every case | No |
| `fixtures/browser_rules.json` | Its output: 1,562 rows, with the sha256 of the two browser files it read | No |
| `fixtures/browser_menu.cjs` | Node script that opens the real browser 0.6 game in headless Chromium and drives the skill menu with keys and a synthetic pad | No |
| `fixtures/browser_menu.json` | Its output: layout, 52 focus moves, 104 detail panels, 10 purchase steps, 4 pad holds, 3 reopen cases, with the sha256 of the five browser files it served | No |
| `demo/trial_controller.gd` | DEMO ONLY. Trial bench state: progression, focus, context, one trial per skill, log, in-memory checkpoint | No |
| `demo/skill_trial.tscn`, `demo/skill_trial.gd` | DEMO ONLY. Placeholder tree, detail panel, trial panel and log; keys and pad | No |
| `demo/demo_text.gd` | DEMO ONLY. Estonian and English text for the bench's own panels | No |
| `tests/run_tests.gd` | Headless tests | No |
| `evidence/` | Four 1280×720 screenshots. `.gdignore` keeps Godot from importing them | No |
| `project.godot` | Demo project root, so the modules are `res://skill_rules.gd` and `res://skill_effects.gd` | No |

The two modules have no `class_name`, no preloads, no file access, no input reading and no state of their own. Every function returns a new Dictionary and leaves its input as it was. Nothing outside this folder references them.

## The 0.6 rule as copied

### Progression

| Case | Browser 0.6 source | Module |
|---|---|---|
| A new game starts at level 1, 0 XP, 0 points, 5 health, the four roots at rank 0 | `src/model.js:9`, `src/game.js:199` | `fresh` |
| Level L needs L × 35 XP. The rest carries over, through as many levels as the gain covers. Each level gives 1 point. Total XP to reach level 2 is 35, level 3 105, level 4 210, level 5 350, level 6 525 | `src/model.js:78` (`gainXP`) | `gain_xp`, `total_xp_to_reach` |
| 18 `gainXP` calls with 10 different amounts: loose item 2, stump 4, build 5, smelt / station / item / defeat / fish 8, fell / harvest 10, tool 12, night / whale 20, rainbow 25, Nups / shelter / NPC request 35, crystal 55. Only felling a resource names the new point in its toast | `src/game.js:269`, `:319`, `:333`, `:350`, `:352`, `:386`, `:391`, `:417`, `:454`, `:508`, `:511`, `:516`, `:611`; `src/model.js:146`, `:179`, `:198`, `:232` | `XP_SOURCES` |
| 13 skills in four branches. Roots: Vapper seikleja, Nutikas meister, Metsa sõber, Täheleiutaja (max 3 each). Children: Täpsuslask, Kindel süda (combat); Kivimeister, Ahjumeister (craft); Puuraidur, Kalameister (gather), Kõrge hüpe (gather, max 2); Täheudu, Usin abiline (star). Children have max 1 except Kõrge hüpe | `src/model.js:61-75` | `SKILLS` |
| Learning needs a point, a rank below the max and, for a child, its root at rank 1 or more | `src/model.js:80` (`canUpgrade`) | `can_learn` |
| Learning spends 1 point and adds 1 rank. Health rises by the change in max health; a hurt player is not healed to the max | `src/model.js:81` (`upgrade`) | `learn` |
| Max health = 5 + Vapper seikleja rank + 1 with the hunter's charm + 3 with Kindel süda | `src/model.js:79` | `max_health` |
| A refused purchase changes nothing: no point, no rank, no health, no toast. The panel names the reason in this order: base skill missing, fully learned, no points | `src/game.js:194-195` | `refusal`, `learn` |
| Death keeps level, XP, points and skills and sets health to the max. There is no refund or respec | `src/game.js:472` | `after_death` |
| Loading a save gives the saved fields, and skills are the fresh roots merged with the saved skills | `src/game.js:36-38` | `from_checkpoint` |

All 22 ranks need 22 points, which is level 23 at 8,855 XP.

### Menu

| Case | Browser 0.6 source | Module |
|---|---|---|
| Nodes listed per branch: the root, then its children in `skills` order | `src/game.js:297-307` | `menu_order` |
| Node label: rank / max, then `🔒` while the root has no rank, `✓` at the max, `+` when it can be learned, nothing otherwise | `src/game.js:304` | `node_mark`, `node_rank_text` |
| Node classes: `skill-node`, plus `owned` with any rank, `available` when it can be learned, `locked` while the root has no rank | `src/game.js:302` | `node_class` |
| Detail panel: eyebrow with the level, title, points line, branch, name, description, rank line, status line, button text and whether it is disabled, in Estonian and English | `src/game.js:192-197`, `:287-288`, `:295`; `src/i18n.js` | `panel` |
| Left and right: the node whose centre scores lowest on forward + 2.8 × side, ignoring nodes 2 px or less ahead | `src/game.js:173-188` (`moveMenu`) | `move_focus` |
| Down from a root: its first child. Up or down from a child: the nearest sibling more than 8 px away in that direction, scored by 3 × horizontal + vertical distance; up with none goes to the root; down with none stays | `src/game.js:173-188` | `move_focus` |
| Pad: D-pad, or the left stick past 0.40 on its larger axis (a tie goes vertical). The first move is at once, the next after 260 ms, then every 85 ms while held | `src/game.js:553-561` | `stick_direction`, `repeat_count` |
| Keys: arrows or WASD move; Enter or Space learns; pad A learns. Key repeat is ignored, so a held key acts once | `src/game.js:528-529`, `:553-561` | (demo) |
| The tab opens on the node that had focus when the tab was last left, else the first node | `src/game.js:132`, `:284`, `:338` | `first_focus` |

Not copied: the other menu tabs, Tab / `[` / `]` / LB / RB between tabs, Escape, the HUD, sounds and the save write.

## What each purchase changes

`skill_effects.gd` holds the effect rules. `probe(skills, context)` measures 32 numbers; `trace(before, after, context)` lists the ones a purchase changes. The table is the trace of each rank with every tool, Nups following and a nest present, and with the root at rank 1 for a child. "Waits for" is what has to exist before the effect can show at all (`needs`).

| Skill, rank | Waits for | Measured change | Source |
|---|---|---|---|
| Vapper seikleja 0→1 | nothing | hearts 5→6; melee damage 1→2; zombie hits 2→1; wolf hits 4→2; bow full damage 4→5, tap 1→2; wolf in one arrow from a 1.2 s hold → 0.8 s | `model.js:79`, `game.js:411`, `model.js:87` |
| Vapper seikleja 1→2 | nothing | hearts 6→7; melee 2→3; bow full 5→6, tap 2→3; wolf in one arrow 0.8 s → 0.4 s | same |
| Vapper seikleja 2→3 | nothing | hearts 7→8; melee 3→4; wolf hits 2→1; bow full 6→7, tap 3→4; bear arrows 2→1; wolf in one arrow 0.4 s → a tap | same |
| Täpsuslask 0→1 | a bow | full charge 1.2 s → 0.78 s; bow full damage 5→6, tap 2→3; wolf in one arrow 0.8 s → 0.26 s. Arrows per wolf stay 1 | `model.js:87` |
| Kindel süda 0→1 | nothing | hearts 6→9; safe time after a hit 2 s → 3 s | `model.js:79`, `game.js:470` |
| Nutikas meister 0→1 | nothing | bag 14→13, furnace 16→15, boat 31→29 units; axe stays 8 | `game.js:217` (`costFor`) |
| Nutikas meister 1→2 | nothing | bag 13→12, furnace 15→14, boat 29→26 | same |
| Nutikas meister 2→3 | nothing | axe 8→7, bag 12→11, furnace 14→12, boat 26→23 | same |
| Kivimeister 0→1 | a furnace | slabs per smelt 1→2 | `model.js:85`, `:140` |
| Ahjumeister 0→1 | a fire or a furnace | fuel from 1 wood 120 s → 240 s | `game.js:277`, `:316` |
| Metsa sõber 0→1 | nothing | tree hits 3→2, wood 5→6; stone hits 3→2, yield 4→5; berries 3→4; ore 3→4 | `game.js:351-352` |
| Metsa sõber 1→2 | nothing | tree hits 2→1, wood 6→7; stone hits 2→1, yield 5→6; berries 4→5; ore 4→5 | same |
| Metsa sõber 2→3 | nothing | wood 7→8; stone 6→7; berries 5→6; ore 5→6. Hits stay 1 | same |
| Puuraidur 0→1 | nothing | wood per tree 6→8; stump 2→3 | `game.js:350`, `:352` |
| Kalameister 0→1 | a rod | fish per catch 1→2 | `game.js:511` |
| Kõrge hüpe 0→1 | nothing | highest landing from level 0: 1→2 | `model.js:124` |
| Kõrge hüpe 1→2 | nothing | 2→3 | same |
| Täheleiutaja 0→1 | Nups, following or at a nest | zombie near Nups 13.8→11.96 px/s; nest every 35 s → 23.33 s; nest berries in 10 minutes 34→50 | `game.js:475-476` |
| Täheleiutaja 1→2 | same | zombie 11.96→10.12; nest 23.33 s → 17.5 s; berries 50→68 | same |
| Täheleiutaja 2→3 | same | zombie 10.12→8.28; nest 17.5 s → 14 s; berries 68→84 | same |
| Täheudu 0→1 | Nups following | slow radius 100→160 px | `game.js:474` |
| Usin abiline 0→1 | Nups waiting at a nest | berries per delivery 2→4; berries in 10 minutes 50→100 at Täheleiutaja 1 | `game.js:476` |

The craft discount over all 48 recipes: rank 1 makes 4 recipes cheaper by 5 units in total, rank 2 makes 10 cheaper by 18, rank 3 makes 14 cheaper by 33. The house service keeps its price.

## Contract for the PC

A progression is a plain Dictionary `{level, xp, points, health, skills: {id: rank}}`. Every function returns a new one. The PC owns saving, the clock and input.

- XP: `gain_xp(p, amount)` for every source in `XP_SOURCES`.
- Learning: `learn(p, id, charm)` returns `{ok, reason, progression}`. `reason` is `""`, `locked`, `full`, `no_points` or `unknown`. On a refusal `progression` equals `p`.
- Effects: each function in `skill_effects.gd` takes the ranks `{id: rank}` and the facts of the moment. `probe(skills, context)` gives the 32 numbers under stable keys. The PC can compute the same keys from its own systems and compare them with this module, one context at a time.
- Checkpoint: `to_checkpoint(p)` gives a Dictionary that survives `JSON.stringify` and `JSON.parse_string`; `from_checkpoint(d)` reads it back with ints, as the browser loads a save. `problems(p)` lists values no play could reach. It is for logging, and it repairs nothing.
- Menu: `move_focus(focus, dx, dy, layout)` takes the PC's own node rectangles `{id: {cx, cy, w, h}}`. `LAYOUT_1920` is the browser's at 1920 × 1080. The PC calls it once for each move that `repeat_count` gives for the time held.

## What the trial found in 0.6

These are browser 0.6 behaviours that the goldens and the bench make visible. The modules keep all of them.

- **Täheleiutaja does not slow animals more.** The description says "Nups slows nearby enemies more". Zombies, bats, skeletons and trolls near Nups move at 0.60 − 0.08 × rank of their speed (zombie 13.8 / 11.96 / 10.12 / 8.28 px/s). Animals near Nups move at a fixed 0.45, so a chasing wolf runs 32.85 px/s at every rank.
- **7 of 13 skills show nothing on a fresh start.** Täpsuslask needs a bow, Kivimeister a furnace, Ahjumeister a fire or furnace, Kalameister a rod, Täheleiutaja Nups, Täheudu Nups following, Usin abiline Nups waiting at a nest.
- **Täpsuslask at Vapper seikleja 1 does not change arrows per wolf.** It is 1 arrow either way. The change is the hold: full charge 1.2 s → 0.78 s and the one-arrow hold 0.8 s → 0.26 s.
- **The craft discount reaches few recipes.** Rank 1 changes 4 of 48 recipes and saves 5 units in total.
- **Only felling names the new point.** A level reached by felling adds " · Uus oskuspunkt!" to the toast. The other 17 XP sources level up silently.
- **"1 oskuspunkti" and "1 skill points".** The points line and the status line use the plural form at 1 point in both languages.
- **HUD hearts wait for the menu to close.** After learning Kindel süda in the menu the save says 9 health, and the HUD shows 5 hearts until Escape, then 9.
- **Learning heals by the hearts it adds.** Health rises by the change in max health. At 2 of 6 health, Vapper seikleja rank 2 gives 3 of 7; at 1 of 6, Kindel süda gives 4 of 9; Metsa sõber leaves health as it was.
- **Everything needs level 23.** 22 ranks, one point per level, 8,855 XP in total.
- **Death keeps skills, and there is no respec.** No function in 0.6 gives a point back.
- **The nest counter goes back to 0, not to the remainder.** Each delivery loses up to one frame. At 30, 60 and 144 fps the 10-minute counts are the same: 17, 25, 34 and 42 deliveries for Täheleiutaja 0 to 3.

## Codex's PC results at `357b3c0` against 0.6

Codex reported local PC observations for GAME-004C on 19 Dec in `FABLE_NEXT_CHECK.md` and asked for any difference from the browser, especially in effects and save fields. `test_codex_pc_results` replays the same steps with the 0.6 rule. Every reported number matches 0.6:

- Greeting Nups gives 6 star metal and 35 XP, so the first level comes at 35 XP (`src/game.js:391`).
- Täheleiutaja's enemy factor is 0.52 at rank 1 and 0.36 at rank 3 (`src/game.js:475`).
- The 4 m probe is outside the radius before Täheudu and inside after. In 0.6 the radius is 100 px, then 160 px, and 4 tiles at 32 px are 128 px. This holds if 1 m on the PC is one 32 px tile.
- 22 points fill all 13 skills.
- Angler: 3 catches at 8 XP and Salty's trade (3 fish for 35 XP) give level 2 with 24 XP and 1 point; 6 more catches give level 3 with 2 XP and 2 points; Metsa sõber, Kalameister and one catch give 8 fish, level 3 and 10 XP (`src/game.js:511`, `src/model.js:174`, `:179`).

Where the PC could still differ from 0.6. The reports do not show these cases:

- Animals near Nups move at 0.45 of their speed at every Täheleiutaja rank. Only zombies, bats, skeletons and trolls use the rank factor. At rank 0 animals are slowed more than those enemies (0.45 against 0.60).
- With a full bag, 0.6 drops the catch on the ground beside the player (`addOrDrop`) and still gives the 8 XP.
- The slow radius is strict: a target at exactly 100 px, or 160 px with Täheudu, is not slowed.
- Save fields: 0.6 saves the whole state as JSON under `simm-save-v1`. For skills that is `level`, `xp`, `points`, `health` and `skills`; on load, skills are the fresh roots merged with the saved skills (`src/game.js:36-38`). The nest progress `alienWork` is part of the saved state too. Learning a skill writes the save at once (`learnSelectedSkill`); a refused purchase writes nothing.

## The golden files

`fixtures/browser_rules.mjs` imports `src/model.js` as a module and copies 21 expressions out of `src/game.js` and `src/model.js` as exact text at run time (each must be found the stated number of times or the script stops). It runs them on every case: XP levels and sequences, a purchase matrix (every skill at every own rank, root at 0 and 1, 0 to 2 points, with and without the charm, plus four unknown ids: 328 rows), purchases while hurt, 40 purchase sequences, max health, melee, the bow at 13 charge times for every rank and gear (208 rows), safe time, 196 recipe costs, 168 resource hits and yields, stump, fish, fuel, slabs, jump, slowing in 128 cases (friend, following, same place, Täheudu, eight distances at the 100 and 160 px edges), enemy and animal speed, nest timing and place, creature hit points and 208 fights. Output: 1,562 rows. Node 22.23.5. Two runs gave the same sha256 (`fa5156c9…`).

```bash
node gameplay/GAME-004C/fixtures/browser_rules.mjs
```

`fixtures/browser_menu.cjs` serves the repository on a local port, opens `src/index.html` in the Chromium that comes with the container (158.0.8127.36) at 1920 × 1080, seeds a save in `localStorage` before the game loads, and opens the OSKUSED tab. It replaces `navigator.getGamepads` with one standard-mapping pad, which the game reads with its own polling code. It records the node rectangles, every focus move from every node in four directions, the detail panel for 13 nodes in four states and two languages, 10 purchase steps with Enter, Space and pad A, four D-pad holds, and three ways of leaving and reopening the tab. 0 page errors. Two runs gave the same sha256 (`ce37fde2…`).

```bash
node gameplay/GAME-004C/fixtures/browser_menu.cjs
```

Both scripts are read-only on `src/`. If a browser file changes, its hash in the JSON changes with it.

## Run the demo

Open this folder in Godot 4 and press F5. It was run here only with Godot 4.7.2 on Linux. `project.godot` declares 4.6, as GAME-001 to GAME-004B do, and that version was not tried.

| Action | Keyboard | Controller |
|---|---|---|
| Move focus | Arrows or WASD | D-pad or left stick |
| Learn the focused skill | Enter or Space | A |
| DEMO: run the focused skill's trial | X | X |
| DEMO: next context (empty, tools, Nups following, Nups at the nest, reinforced) | C | Y |
| DEMO: save / load the in-memory checkpoint | F5 / F9 | LB / RB |
| DEMO: new game | Backspace | (none) |
| DEMO: start preset (fresh, 1 point, all roots, everything) | 1 to 4 | Start steps through them |
| DEMO: +35 XP | P | RT |
| DEMO: Estonian or English | L | Back |

The first two rows copy browser 0.6. The DEMO rows are test controls for this folder only. They are not a proposal for the game's layout. As in 0.6, a held key acts once, and the pad's D-pad and stick repeat at 260 ms and then every 85 ms.

The left side is the tree in the browser's 1920 layout at 0.6 scale, with the browser's node marks. Under it, the trial panel shows the focused skill's trace: the next rank against now, or for a full skill the last rank against the one before. The right side shows the browser's detail panel, the toast and the trial log.

Walkthrough:

1. Press 2: level 2 with 1 point. Enter learns Vapper seikleja. Press down to Täpsuslask and X: "Mõju ootab: vibu". The trace shows the hold 1.2 s → 0.78 s.
2. Press 3, then C until "Nups järgneb". Move to Täheleiutaja and press X: zombie 11.96 px/s, wolf 32.85 px/s, nest every 23.33 s. The trace for the next rank shows the zombie and the nest change and the wolf does not.
3. Press Backspace, then L for English. Move to Forest friend and press X eleven times: two trees and their stumps, then a third tree falls with "+5 wood · New skill point!". Learn Forest friend, press X three more times: the stump gives 2, and the next tree falls in two hits with "+6 wood". F5 saves, Backspace and F9 bring the same progression back.
4. Press 4: level 23 with every rank. C until "Nups waits at the nest", move to Eager helper, X: nest every 14.00 s, 4 berries per delivery, 16 berries in 60 s.

## Tests

Command, from this folder:

```bash
godot --headless --path . --script res://tests/run_tests.gd
```

What was run, on 19 Dec 2026:

- Linux container, Godot 4.7.2 headless: 36 tests, 12,858 checks, 0 failed, exit code 0, no script errors.
- Golden replay against `browser_rules.json`: the skill table, XP levels and 57 sequences, every XP source, the 328-row purchase matrix, purchases while hurt, 40 purchase sequences, all 22 ranks in browser order, and every effect row (health, melee, bow, safe time, costs, resources, stump, fish, fuel, slabs, jump, slowing, speeds, nest, fights).
- Golden replay against `browser_menu.json`: every recorded focus move, all 104 panels with their node classes, the 10 purchase steps with focus, save, node labels and points line, the four holds, and the three reopen cases.
- Module tests: Codex's PC sequences at `357b3c0` replayed with the 0.6 rule; refused purchases leave the progression unchanged in all three cases; health after learning while hurt; the trace of every skill; `needs` before and after each requirement; a checkpoint through JSON and back for many progressions; resume from a checkpoint equals play without one; old and odd checkpoints (missing skills, float numbers, a child without its root); death and a new game.
- Scene tests feed synthetic key, button and stick events into the bench:
  - Enter, Space and pad A learn the same; a refused press leaves the toast as it was;
  - focus moves for every node and direction match the module;
  - the pad repeat at 0, 260 and 345 ms, and a held key acts once;
  - every trial: the chop sequence with stumps and the level-up toast, the arrow trial with and without a bow, the nest, fishing;
  - save, new game and load in memory;
  - every control on keyboard and pad, and every trial text in every start, context and language.
- Fifty-four deliberately broken copies, each made in a scratch folder outside the repo, were run through the same tests. Each one failed. Failed checks per change:
  - XP step 34 instead of 35: 391;
  - level up only above the step: 73;
  - one level per gain: 49;
  - no point per level: 339;
  - learning needs 2 points: 740;
  - rank cap one higher: 207;
  - no prerequisite: 428;
  - Kindel süda gives 2 hearts: 25;
  - learning keeps health: 46;
  - learning heals to the max: 3;
  - a full skill refused as "no points": 25;
  - checkpoint drops the fresh roots: 1;
  - checkpoint keeps floats: 273;
  - `+` mark without points: 16;
  - root marked locked: 32;
  - down from a root goes to the last child: 38;
  - sibling threshold 0 px: 2;
  - side weight 1: 1;
  - up from a child stays: 15;
  - pad repeat every 100 ms: 1;
  - stick at exactly 0.40 counts: 1;
  - melee ignores Vapper seikleja: 152;
  - Täpsuslask full charge 0.8 s: 86;
  - no Täpsuslask damage: 172;
  - Kindel süda safe time 4 s: 1;
  - craft cost rounds down: 113;
  - craft cost can reach 0: 1;
  - house services discounted: 3;
  - berries take Metsa sõber: 30;
  - reinforced pickaxe skips copper: 12;
  - Puuraidur +1 wood: 13;
  - stump always 2: 3;
  - Kõrge hüpe does nothing: 10;
  - Täheudu 150 px: 1;
  - slow distance inclusive: 2;
  - Täheleiutaja step 0.07: 11;
  - animal slowing 0.5: 8;
  - nest rank step 0.4: 13;
  - Usin abiline 3 berries: 8;
  - Kivimeister 3 slabs: 1;
  - Ahjumeister triple fuel: 1;
  - Kalameister 3 fish: 2;
  - Täpsuslask needs no bow: 3;
  - Usin abiline works while Nups follows: 1;
  - felling gives 8 XP: 6;
  - no stump: 5;
  - felling toast never names the point: 1;
  - a refused press clears the toast: 1;
  - load ignores the checkpoint: 2;
  - held key repeats: 1;
  - pad repeat starts at 85 ms: 2;
  - D-pad press waits for the repeat: 44;
  - pad A runs the trial: 3;
  - RT repeats while held: 1.
- In the first round three broken copies passed: the 8 px sibling threshold set to 0, the side weight set to 1, and the cost floor set to 0. The recorded 1920 layout and ranks 0 to 3 never reach these lines. The tests now check a layout with a sibling 8 px and 9 px away, a layout where the side weight decides, and a cost at rank 10. All three are caught. The list above is the last round, run on the final 36 tests.
- The screenshots in `evidence/` were rendered on Linux under a virtual X display with the OpenGL 3 driver:
  - `game004c_learned_needs_bow_et.png`: Vapper seikleja learned, Täpsuslask focused, "Mõju ootab: vibu", the next-rank trace;
  - `game004c_star_near_nups_et.png`: all roots, Nups following, Täheleiutaja's trial and trace;
  - `game004c_chop_and_learn_en.png`: the chop walkthrough after learning Forest friend, wood 27, "+6 wood";
  - `game004c_everything_nest_en.png`: level 23 with every rank, Nups at the nest, Eager helper's trial.

What Fable did not run: Windows, the PC game, a physical controller, family play. The scene tests feed synthetic `InputEvent` objects into `handle_event()`, and the menu recorder uses a synthetic pad in Chromium. Neither passes through the operating system or a real device.

A GDScript runtime error ends a function without raising. Each test therefore returns `true` as its last line, and a missing return is counted as a failure.

## Not in this package

- Combat beyond the numbers above: enemy AI, knockback, the bow's flight and the Space hold (G4-23).
- Nups beyond slowing and the nest: befriending, following, commands, speech (G4-24).
- Crafting, smelting, fishing, felling and the jump as systems. The bench measures their skill numbers only; GAME-004 owns the step rule.
- The other menu tabs, the HUD, sounds and the save file.
- Which tool is in hand, and whether it may collect a resource (GAME-004B `tool_ok`).

## Possible changes (not 0.6, not built)

Kept apart from the rule above so the PC can decide on each one.

1. Make Täheleiutaja slow animals too, or change its description to say zombies, bats, skeletons and trolls.
2. Name the new point on every level-up, not only after felling.
3. Use the singular at 1 point: "1 oskuspunkt", "1 skill point".
4. Update the HUD hearts while the menu is open.
5. Show what a skill waits for in its panel, for the 7 skills that show nothing on a fresh start.

## Limitations and questions for Codex

1. **Layout units.** The 8 px sibling threshold and the 2 px forward threshold are in the browser's 1920 × 1080 pixels. A PC layout in other units needs the thresholds scaled, or rectangles passed at 1920 scale.
2. **Hold timing was recorded in real time.** The four holds in `browser_menu.json` ran on Chromium's clock. The test replays them with the module's 260 / 85 ms rule and matches the recorded paths; a slower machine could record one move fewer.
3. **The tool in hand.** Resource hits add the reinforced axe or pickaxe from the gear alone (`src/game.js:351`). Melee adds the reinforced axe only while the axe is in hand (`:411`); `melee_damage` takes the tool as an argument, and the probe uses bare hands.
4. **Max health is in both modules.** `skill_rules.gd` needs it for learning and `skill_effects.gd` for the hearts probe. The tests check that both give the same answer.
5. **The hunter's charm** is the only gear in max health. The bench passes it from the reinforced context.
6. **The points line after Escape.** At the recorded Escape step the menu is closed, and the recorder's read of the points line also picked up the hidden subtitle. The tests do not compare that field at that step.

## Rollback

Delete `gameplay/GAME-004C/` and the GAME-004C section of `gameplay/COVERAGE.md`, and put the G4-22 row back to "not covered in this package". No other file in the repo refers to this folder.
