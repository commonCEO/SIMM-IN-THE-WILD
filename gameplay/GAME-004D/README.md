# GAME-004D: combat encounter (browser 0.6 melee, bow, enemies, damage and defeat)

This is an isolated, playable Godot 4 encounter that runs browser 0.6 combat: melee, the bow press, hold and release, aiming and input priority, enemy movement, contact, damage, protection, drops, XP, defeat and the morning after. It covers the early wolf and the forest cave bats in full, and the bear, troll, skeleton and night zombies where they share the same code. One portable module, a golden file recorded by running the browser's own code, a placeholder demo with keyboard and pad, and headless tests come with it. Written by Fable (Claude production session) from Codex's brief at `58aa194` (`FABLE_NEXT_CHECK.md`, G4-23). The hourly check took it at 10:06 UTC on 19 Dec and delivered it the same day.

The module copies browser 0.6 and nothing else, including the behaviour listed under findings. The demo is not a second combat system: circles and lines stand in for every creature so the PC can be checked against the same numbers. Possible changes are listed in their own section and are not built. DESIGN-009 proposals stay in DESIGN-009 and are not repeated here.

## Files

| Path | Role | Ships to the PC? |
|---|---|---|
| `combat_rules.gd` | The combat rule. Static functions over one world Dictionary: input (`key_down`, `key_up`, `read_pad`, `frame`), actions (`begin_action`, `end_action`, `attack`), arrows, creatures, contact and damage, loot, defeat, scene changes, save and load | Yes, as the reference rule |
| `fixtures/arena.gd` | Stand-in terrain: the world edge, one pond, one cave room with a pillar, the house room box, a shelter flag | No |
| `fixtures/make_scenarios.py` | Writes `combat_scenarios.json`: 39 scripted encounters (start state, inputs by frame, frame rate) | No |
| `fixtures/browser_combat.mjs` | Node 22 script that copies 30 functions and 12 statements out of `src/game.js` as text, imports `src/model.js`, and runs every scenario frame by frame | No |
| `fixtures/browser_combat.json` | Its output: 2,062 recorded frames, 403 `Math.hypot` samples as IEEE bits, the sha256 of the two browser files and of each copied function | No |
| `fixtures/scenario_runner.gd` | Replays a scenario with `combat_rules.gd` and records frames in the same shape | No |
| `demo/encounter.tscn`, `demo/encounter.gd` | DEMO ONLY. Placeholder encounter: Godot keys and joypad turned into browser key codes and the standard pad layout, four presets, an in-memory save | No |
| `demo/demo_text.gd` | DEMO ONLY. English beside the Estonian toasts, preset names, help lines | No |
| `tests/run_tests.gd` | Headless tests | No |
| `evidence/` | Six 1280×720 screenshots. `.gdignore` keeps Godot from importing them | No |
| `project.godot` | Demo project root, so the module is `res://combat_rules.gd` | No |

`combat_rules.gd` has no `class_name`, no preloads, no file access, no input reading and no clock. The caller passes `dt`, the pad state and the time in milliseconds, and injects the terrain (`blocked`, `water`, `biome_at`, `is_sheltered`), the item names and the inventory ids. Events go to `w.log` as strings (`sound:arrow`, `notify:<toast>`, `save`, `menu:<kind>` and a few more). Nothing outside this folder references it.

## The 0.6 rule as copied

Line numbers are `src/game.js` unless `model.js` is named. The browser source read is the tip of `codex/simm-art-handoff`; `src/game.js` sha256 `99a1b7ae…46ad` and `src/model.js` sha256 `65bcd567…9938` are recorded in the golden file.

### Input

| Case | Browser 0.6 source | Module |
|---|---|---|
| Space down starts the action, Space up ends it. Key repeat events are ignored. Keys do nothing during the defeat overlay; while a menu is open the keys go to the menu and Escape closes it | `:525-534` | `key_down`, `key_up` |
| 1 to 6 pick hand, axe, pickaxe, bow, torch, rod if owned, else the toast "Meisterda kõigepealt see tööriist." | `:531`, `:341` | `select_tool` |
| Pad, standard layout: RT down starts and RT up ends the action. X starts the action and, with the bow in hand, ends it at once: a zero-charge arrow. LB and RB cycle owned tools. View and D-pad up open the main menu, Menu pauses, B and Menu close a menu. A button is down when pressed or its value is above 0.25. D-pad left and right rotate the camera (not ported) | `:547`, `:552`, `:565-570` | `read_pad` |
| The left stick moves past 0.18; the right stick aims past 0.2 and keeps aiming during a charge. Walking sets the aim only with no pointer, no stick aim and no charge | `:573-575`, `update` at `:491` (aim at `:502`) | `read_pad`, `update` |
| With no pad, the previous buttons are forgotten | `:545` | `read_pad` |
| The window losing focus clears held keys and the charge and saves | `:535` | `blur` |
| A frame reads the pad first, then runs `update` unless paused | `:882` | `frame` |

### Melee

| Case | Browser 0.6 source | Module |
|---|---|---|
| A swing needs the cooldown at 0 and sets it to 0.35 s | `:402-403` | `attack` |
| The axe next to a wall within 53 px hits the wall first | `:405-407` | `attack` |
| It hits the nearest creature under 52 px in the current scene, whichever way Simm faces. Rabbits and deer count | `:409-410` | `attack` |
| Damage is 1 + Vapper seikleja rank + 1 for the reinforced axe while the axe is in hand | `:411` | `attack` |
| A target that survives is pushed 12 px along the current aim | `:415-417` | `hit_entity` |

### Bow and arrows

| Case | Browser 0.6 source | Module |
|---|---|---|
| A bow press starts a charge if none is running. It has no cooldown | `:400` | `begin_action` |
| The charge grows by `dt` up to 1.5 s | `update` at `:491` | `update` |
| Release: power `min(1, t / 1.2)` (`/ 0.78` with Täpsuslask), range 120 + 300 × power, speed 220 + 220 × power, damage 1 + 3 × power + 2 reinforced bow + Vapper seikleja + 1 Täpsuslask | `model.js:87`, `:401` | `bow_stats`, `end_action` |
| The arrow starts 16 px along the aim and 10 px up. A shot sets the cooldown to 0.25 s | `:401` | `end_action` |
| Arrows move in substeps of at most 7 px. Water, walls and the world edge stop them. A hit is the first creature in list order with `hypot(e.x − a.x, e.y − 10 − a.y) < 20`. An arrow keeps the scene it was shot in | `:477` | `update_arrows` |

### Enemies

| Case | Browser 0.6 source | Module |
|---|---|---|
| Wolf: starts chasing inside 150 px, stops past 350 px, runs at 73 px/s (other predators 55), walks home at 22 px/s, bites under 26 px unless Simm is sheltered or a peace potion runs | `model.js:157-159`, `:641-646` | `predator_intent`, `update_predator` |
| Bear and polar bear chase while Simm is within 125 px of their home | `model.js:157-158` | `predator_intent` |
| Skeleton and troll within 210 px walk in at 29 px/s and bite under 25 px; peace does not stop them; sheltered, they stand still | `:644`, `:475` | `update_predator`, `move_enemy` |
| Zombies appear at dusk, four at 260 px around Simm (not on water), walk at 23 px/s and bite under 25 px; they vanish at dawn with 20 XP | `:473`, `:508` | `spawn_zombies`, `update` |
| Cave bats: three near bats with 1 health and six deep bats with 2, for the forest cave and again for the volcano cave. They move at 17 px/s with no range limit and bite under 25 px | `:106-110`, `:475` | `build_bats`, `move_enemy` |
| A torch in hand within 110 px or a burning campfire within 150 px pushes zombies, bats, skeletons and trolls away at 55 px/s and stops their bites. Wolves ignore fire | `:469`, `:475` | `scared_by_fire`, `move_enemy` |
| Inside 100 px of a following Nups (160 with Täheudu) enemies move at max(0.25, 0.6 − 0.08 × Täheleiutaja) and animals at 0.45 of their speed | `:474`, `:475`, `:645` | `slowed` |

### Contact, damage and protection

| Case | Browser 0.6 source | Module |
|---|---|---|
| A bite takes 1 heart and gives 2 s of protection (3 s with Kindel süda). No bite lands during protection or the defeat overlay | `:470` | `damage_player` |
| Protection counts down in every frame that runs `update`, the defeat overlay included; a menu stops it | `:491`, `:882` | `update`, `frame` |

### Drops, XP and returns

| Case | Browser 0.6 source | Module |
|---|---|---|
| Every kill gives 8 XP and saves | `:417` | `hit_entity` |
| A hostile animal, zombie or bat puts its loot on the ground 9 px apart with the toast "Saak jäi maha" and expires after 600 s. Wolf: fang, fur, meat. Zombie: 2 cloth, 1 bone. Bat: 1 cloth | `:414`, `model.js:222` | `drop_loot` |
| A peaceful animal's loot goes into the bag; with a full bag it lands on the ground with the full-bag toast | `:344-345`, `:416` | `add_or_drop` |
| A killed animal comes back home after 720 s with full health | `:74-81`, `:416` | `respawn_wildlife` |

### Defeat and the morning

| Case | Browser 0.6 source | Module |
|---|---|---|
| At 0 health the defeat starts: charge, fishing and held keys are cleared | `:471` | `begin_death` |
| 1 s in: Simm goes to (992, 992), full health, hunger and thirst 100, the next day at time 0; zombies are cleared; hostile animals go home and stay calm 12 s; 3 s of protection; the game saves | `:472`, `model.js:213` | `update_death` |
| 2.7 s in: control returns with the toast "Uus hommik. Kõik asjad on alles." | `:472` | `update_death` |
| Kept: bag, skills, XP, level, points, tools, gear, the tool in hand, ground drops. `caveKind` is not reset | `:472` | `update_death` |

### What a scene change, menu or load does

| Case | Browser 0.6 source | Module |
|---|---|---|
| Any menu clears the charge and held keys and pauses play | `:283-284` | `open_modal` |
| A tool change clears the charge | `:341-342` | `select_tool`, `cycle_tool` |
| Entering or leaving the cave clears the charge and every arrow; entering the house too; leaving the house clears neither | `:389-390`, `:72-73` | `enter_cave`, `exit_cave`, `enter_house`, `leave_house` |
| A save holds the state and wildlife. Protection, the charge, arrows, daytime zombies and bat health are not saved. A load rebuilds every bat with full health, puts the tool back to the hand and, at night, spawns four zombies | `:124`, `:31-43`, `:103`, `:106-110`, `:125` | `save`, `reload_page`, `start` |

## Measured in 0.6

All numbers below come from the browser's own code run frame by frame (`fixtures/browser_combat.json`), and the Godot module reproduces every one of them.

| Case | Result |
|---|---|
| Wolf bites at 60 fps, Simm standing still | frames 61, 182, 303, 424, 545: 2 s plus one frame apart, because the protection timer is a sum of 1/60 steps that lands a hair above 0 |
| The same at 30 and 144 fps | 2 s plus at most one frame apart; five bites end in defeat at every rate |
| Defeat to control | 163 frames at 60 fps (2.7 s rounded up a frame); 1.283 s of protection is left when control returns |
| Hand against a chasing wolf, Space every 0.4 s | the first swing at frame 30 misses (the wolf is still more than 52 px away); four hits of 1 kill it on the fifth swing, frame 126; the wolf bites once at frame 71 |
| Space held 1.2 s with the bow, wolf 280 px away | one arrow of 4 damage, range 420; the wolf dies 33 frames after release |
| Four Space taps 4 frames apart | four arrows of 1.04 damage each, up to three in the air at once; the fourth kills the wolf at frame 37, 27 frames after the first tap |
| Pad RT held 60 frames | power 0.833, range 370, damage 3.5 |
| Pad X with the bow | an arrow at once: range 120, damage 1 |
| Pad RT held 1 s with the axe | one swing; RT does not repeat |
| Two arrows at a 1-health wolf with a rabbit 60 px behind | the first kills the wolf; the second flies on and kills the rabbit: 16 XP, wolf loot on the ground, rabbit meat in the bag |
| Outrunning the wolf | Simm at 105 px/s against 73: the chase ends when the gap passes 350 px, after about 7.8 s, and the wolf walks home at 22 px/s |
| Campfire with the wolf and a zombie | the zombie stays at the fire's edge; the wolf bites four times |
| Peace potion | the wolf turns home; the troll still walks in and bites at frame 205 |
| Shelter flag | the skeleton stands still; the wolf walks up to 9.4 px but does not bite |
| Dusk | four zombies 260 px out; the first bite 10.2 s after they appear |
| Hand, Space held 1 s at a wolf in reach with 30 key repeat events | one swing, at the key down; the wolf loses 1 health |
| Walking north and back south while the bow charges | the aim stays east; the arrow leaves at y 1014 and hits the wolf 180 px east |
| A full-charge arrow at 20 fps passing 19.5 px from a rabbit | each 22 px frame is tested in 4 steps of 5.5 px; the arrow kills the rabbit at frame 38 |
| Simm 153.25 px from the wolf at home, then 7 px closer | the wolf stays home, then chases |
| Simm 125.25 px from a bear's home, then 120 px | the bear stays, then chases and bites at frame 164 |

## What the recordings found in 0.6

Codex asked for differences that could break play or pay twice. These are browser 0.6 behaviour, copied as they are.

1. **A save and load pays bats twice.** Bat health is not saved; every load rebuilds all bats alive. In `bat_melee_and_reload` two bats die (16 XP, 2 cloth on the ground), the game is saved and loaded, and the same two bats die again: XP 16 → 32, 4 cloth on the ground.
2. **A save and load removes protection.** Protection is not saved. At 1 heart, just bitten, with the wolf 30 px away: without a load the defeat comes at frame 120; after a save and load it comes at frame 5.
3. **An arrow outlives the defeat and pays outdoors.** Arrows are not cleared by the defeat. In `defeat_in_cave_with_arrow_in_flight` the arrow waits through the overlay (`update` returns early), then flies on after Simm is home and kills a forest cave bat. The bat's cloth lands as an outdoor drop at the cave coordinates (868.78, 880) and 8 XP is paid.
4. **`caveKind` survives the defeat.** It stays "forest" after Simm is home. Finding 3 depends on it: the arrow still matches the forest cave bats.
5. **Arrow knockback follows the current aim, not the arrow.** An arrow shot east lands after Simm turned south; the wolf is pushed 12 px south.
6. **Tapping the bow is faster than charging it.** A bow press has no cooldown. Four taps kill the 4-health wolf 0.45 s after the first tap; a full charge needs 1.2 s before the arrow leaves.
7. **A menu cancels the charge, and RT held through the menu stays dead.** With the keyboard, Space released after Escape shoots nothing. With the pad, RT held through the bag and released after B closes it shoots nothing, and RT still held does not start a new charge; only a fresh RT press does.
8. **A pad going away leaves the charge running.** The browser returns early with no pad and forgets the previous buttons, so no release is seen. Traced from the code: the charge stays until Space up or a new RT press and release, which then shoots at the charge reached. The test covers the charge surviving the pad loss and no shot when the pad returns.
9. **Melee picks the nearest creature, not the one in front.** A rabbit 25 px away takes the swing meant for the wolf 60 px away, and the wolf bites.
10. **Leaving the house keeps arrows in flight;** entering the house, entering or leaving the cave clears them.
11. **Zombies stack.** At the end of `dusk_zombies` all four stand within 0.1 px of Simm.

## Contract for the PC

The PC passes this item when, from the same start, it gives the same results as the measured table and the findings above, or Codex records a deliberate change for a finding. In particular:

- the bite interval of 2 s (3 s with Kindel süda) and no bite during protection or the overlay;
- defeat timing 1 s and 2.7 s, what is kept and what is reset, and 1.283 s of protection left at 60 fps;
- melee reach under 52 px in any direction, cooldown 0.35 s, damage formula, 12 px knockback along the aim;
- bow numbers at 0, 0.6, 1.2 and 1.5 s held, the 1.5 s cap, X as an instant zero-charge shot, RT not repeating;
- the charge cleared by menus, tool changes, focus loss, defeat, cave and house entry;
- wolf 150, 350, 73, 22 and 26; bear 125 from its home; bats 17 and 25; torch 110; campfire 150 at 55 px/s;
- the payout on every kill (8 XP; ground loot for hostile animals, zombies and bats; bag first for peaceful animals) and what a save and load does to bats and protection.

## The golden file

`fixtures/browser_combat.mjs` reads `src/game.js` and copies 30 functions and 12 statements out of it as text, each found by its start and checked to appear exactly once: `rand`, `isOutside`, `save`, `selectTool`, `cycleTool`, `closeModal`, `respawnWildlife`, `showPickup`, `addOrDrop`, `beginAction`, `endAction`, `attack`, `dropLoot`, `hitEntity`, `damagePlayer`, `beginDeath`, `updateDeath`, `spawnZombies`, `slowed`, `moveEnemy`, `scaredByFire`, `moveAlienScene`, `updateAlien`, `updateArrows`, `update`, `readPad`, `updatePredator`, `start`, and the keydown and keyup handlers; plus the first statements of `openModal`, cave and house entry and exit, `blur`, the frame's update call, the wildlife and bat building on load, and the save merge. It imports the real `src/model.js`. The line and sha256 of each copied piece are in the output.

Stand-ins: the terrain is `fixtures/arena.gd`'s shapes (world edge, one pond, one cave room, the house box); the DOM is a proxy that accepts anything; `tr` returns its input; `notify` and `sound` append to the event log; `localStorage` is a Map; `getTarget` and `collect` find nothing, so a swing that hits no creature does nothing; `padReadAt` starts at 0. Each scenario runs at a fixed `dt` of 1/fps; inputs listed for a frame arrive before that frame's pad read and update. A frame is recorded every few frames, on the last frame, and on any frame with an event; numbers are rounded to 9 decimals.

The browser's `Math.hypot` in V8 uses a Kahan sum over scaled squares; `combat_rules.gd` copies that, and the test compares 403 samples bit for bit. A plain `sqrt(x*x + y*y)` differed from V8 on 834,713 of 2,000,000 random pairs in a Node check, so the port matters for strict edges like 52 px and 26 px.

Rerun from the repository root:

```bash
python3 gameplay/GAME-004D/fixtures/make_scenarios.py
```

```bash
node gameplay/GAME-004D/fixtures/browser_combat.mjs
```

Two runs gave the same file, sha256 `f678ea019d2e095a7a28d55ea7c3c60b434be08bf5c82c6aae9a08d737a895ef`, 1,012,331 bytes.

## Run the demo

Open `gameplay/GAME-004D/` in Godot 4.6 or later and run. Controls:

- Browser 0.6 keys: WASD or arrows move; Space hold and release swings or shoots; 1 to 6 pick a tool; Esc pauses and closes; I, C, K or J opens the bag; B opens build.
- Browser 0.6 pad: left stick moves; right stick aims; RT hold and release; X swings or shoots at once; LB and RB change tools; View opens the menu; Menu pauses; B closes.
- Demo only: F1 to F4 load a preset; F5 saves to memory; F9 loads from memory; Tab turns the shelter flag on and off.

The menus are a dark stand-in that only shows the menu kind; the browser's menu content is out of scope.

Walkthrough:

1. F1 (meadow wolf). Walk east until the wolf turns red (chasing). Hold Space about a second and release: one arrow of about 4. Then tap Space four times fast: four short arrows.
2. Press 2 for the axe and Space next to the wolf: the swing counts from the wolf in any direction. Loot lands on the ground and XP rises by 8.
3. F2 (cave bats). Stand still: bats close in and bite. Press 5 for the torch: they back off.
4. F4 (one heart). Wait: the wolf bites after 2 s, the defeat overlay runs, Simm is home with 5 hearts and the wolf is calm (blue ring). Press F4 again, then F5 and F9 at once: the wolf bites within a few frames.
5. F3 (night zombies). Four zombies appear; the one near the campfire is pushed away.

Screenshots in `evidence/` were rendered with OpenGL under a virtual X display on Linux.

## Tests

From `gameplay/GAME-004D/`:

```bash
godot --headless --path . --import
```

```bash
godot --headless --path . --script res://tests/run_tests.gd
```

Result on Linux headless Godot 4.7.2: 28 tests, 79,080 checks, 0 failed, exit 0. A GDScript runtime error counts as a failed test: every test returns `true` as its last line.

| Test | What it checks |
|---|---|
| `test_golden_present`, `test_hypot_matches_v8` | The golden file belongs to this scenario file; `hypot` equals V8 on 403 of 403 samples bit for bit |
| `test_replay_all_scenarios` | All 39 scenarios through `combat_rules.gd`: the same recorded frames, and every field of every frame within 1e-6 (position, health, protection, cooldown, charge, aim, defeat time, pause, tool, arrows, creatures, drops, XP, level, points, loot, day, time, world age, scene, returns, Nups, events) |
| `test_bite_interval_per_fps`, `test_defeat_restores_one_heart_protection` | Bite spacing at 60, 30 and 144 fps; 163 frames of overlay; 1.283 s of protection when control returns |
| `test_defeat_before_and_after_in_memory` | A charged bow, night, zombies, a wolf, a troll and a rabbit, 1 heart: what the defeat keeps and what it resets, field by field, and that the restore is saved |
| `test_melee_reach_cooldown_damage_knockback` | 51.9 px hits, 52 px misses, behind Simm hits; cooldown; six damage cases; knockback along the aim; loot, expiry, return time |
| `test_bow_numbers`, `test_bow_taps_and_key_repeat`, `test_arrow_flight_hit_and_water` | Six bow rows; the 1.5 s cap; taps; key repeat with the bow and with the hand; substeps at 30 fps; an arrow passing 19.5 px from a rabbit at 20 fps; the 20 px hit edge; the pond; the 120 px range |
| `test_two_arrows_target_dies_first`, `test_knockback_follows_current_aim` | Finding 5, the second-arrow case, and walking during a charge, which leaves the aim alone |
| `test_pad_route_bow`, `test_pad_route_melee` | RT, X, LB, RB and both sticks, frame by frame |
| `test_menu_tool_and_blur_cancel_charge`, `test_scene_changes` | Finding 7, tool change, focus loss, cave and house |
| `test_arrow_through_defeat_pays_outdoors`, `test_resume_at_one_heart`, `test_bats_back_after_load_pay_twice`, `test_checkpoint_round_trip` | Findings 1 to 4 and what a save and load keeps |
| `test_wolf_and_cave_enemy_rules`, `test_chase_and_leash_edges`, `test_input_ignored_during_defeat` | Outrun edge, speeds, bats, torch, Kindel süda, campfire, peace, shelter; the wolf calm at 153.25 px and chasing 7 px closer; the bear calm while Simm is 125.25 px from its home and chasing at 120 px; keys and pad during the overlay |
| `test_scene_routes_match_browser` | 25 scenarios driven through the demo as Godot `InputEventKey`, `InputEventJoypadButton` and `InputEventJoypadMotion` events, focus loss and pad loss: 1,075 recorded browser frames compared field by field |
| `test_scene_keyboard_route`, `test_scene_pad_route`, `test_scene_focus_and_pad_loss`, `test_scene_presets_and_checkpoint` | Echo keys, RT at 0.2 and 0.3, X, LB, both sticks, View and B, focus loss, pad loss and return, presets, F5 and F9 |

Mutation check: 77 deliberate one-line changes to `combat_rules.gd` and `demo/encounter.gd` (edges, speeds, timers, formulas, what clears what, the pad and key maps). The first round caught 71 of 77. Six passed every test: arrow steps of 14 px instead of 7, a chase start at 160 px, a bear range of 130 px, key repeat events treated as presses (once in the module and once in the demo's key mapping), and walking turning the aim during a charge. Five scenarios were added for them and recorded from the browser (the last five rows of the measured table), with checks in four tests. In the second round all 77 failed, each with 1 to 10,858 failed checks.

## Not in this package

- Real terrain: cliffs (`canStep`), the dungeon map, volcano lava outdoors, desert heat beyond the port, boats, building collision. The arena is flat.
- Resources: a swing that hits no creature does nothing here; the browser collects a resource in front of Simm.
- Menus, the build mode beyond "no action while building", fishing, whale, pointer and mouse aim, zoom.
- Nups beyond following and slowing (G4-24).
- The tab hiding (`visibilitychange` at `:535`) also clears the charge in the browser; the demo maps only focus loss.
- Sound, the HUD, the real defeat overlay, the morning screen and the save file format beyond what the load needs.
- Godot sends joypad axes as 32-bit floats: a stick at 0.6 arrives as 0.6000000238. Scenario `pad_route_bow` uses 0.625, which both sides hold exactly. Walking with a 0.6 stick for one second differs by about 3e-6 px.

## Possible changes (not 0.6, not built)

Each would change the rule copied above and needs a decision by Codex and the user. None is in the module.

1. Save bat health with the wildlife, so a load cannot pay cloth and XP twice (finding 1).
2. Keep protection through a save and load, or start a load with the 2 s a bite gives (finding 2).
3. Clear arrows at the defeat, or drop arrows whose scene no longer matches Simm's (findings 3 and 4).
4. Reset `caveKind` at the defeat (finding 4).
5. Push an arrow's target along the arrow's flight (finding 5).
6. A short gap between bow presses so taps are not faster than a full charge (finding 6).
7. End or cancel the charge when the pad goes away (finding 8).

## Limitations and questions for Codex

- Only Linux headless Godot 4.7.2 was run, plus the six screenshots under a virtual X display. No Windows run, no PC build, no physical controller and no family play.
- Fable has not seen the PC's bow, wildlife or defeat recovery. The PC column in COVERAGE stays unknown.
- Question: is the PC's defeat recovery meant to keep finding 3 and 4 (arrow after defeat, `caveKind`) or to clear them?
- Question: does the PC save bat health? If not, finding 1 applies there too.

## Rollback

Delete `gameplay/GAME-004D/` and the GAME-004D section of `gameplay/COVERAGE.md`, and set G4-23, G4B-17 and G4C-20 back to "not covered". Nothing else references this folder.
