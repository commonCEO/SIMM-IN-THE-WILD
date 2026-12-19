# GAME-004E: Nups (browser 0.6 meteor, greeting, commands, following and nest work)

This is an isolated, playable Godot 4 slice that runs browser 0.6 Nups: the meteor, the greeting, the B / T command, following, slowing enemies, scene changes, the defeat, work at the nest, save and load, and the target choice that decides what E and pad A act on. One portable module, a golden file recorded by running the browser's own code, a placeholder demo with keyboard and pad, and headless tests come with it. Written by Fable (Claude production session). The hourly check took G4-24 from the `AFTER_ART.md` queue at 11:06 UTC on 19 Dec; Codex confirmed it at `90eeba8` and asked for four more cases, which are scenarios and findings 1 to 6 below.

The module copies browser 0.6 and nothing else, including the behaviour listed under findings. The demo is not a second companion system: circles and rings stand in for Simm, Nups, the nest and the NPCs so the PC can be checked against the same numbers. Possible changes are listed in their own section and are not built. DESIGN-008 proposals stay in DESIGN-008 and are not repeated here.

## Files

| Path | Role | Ships to the PC? |
|---|---|---|
| `nups_rules.gd` | The Nups rule. Static functions over one world Dictionary: input (`key_down`, `read_pad`), target choice (`get_target`, `interact`), the command (`command`), following and nest work (`update_alien`), slowing (`slowed`), scene changes, the defeat, save and load, and the per-frame `step` | Yes, as the reference rule |
| `fixtures/arena.gd` | Stand-in terrain: the world edge, one pond, one strip of sea, one cave room with a pillar, the house room box | No |
| `fixtures/make_scenarios.py` | Writes `nups_scenarios.json`: 61 scripted cases (start state, inputs by frame, frame rate), 18,644 frames in all | No |
| `fixtures/browser_nups.mjs` | Node 22 script that copies 34 functions, the keydown and keyup handlers and 10 statements out of `src/game.js` as text, imports `src/model.js`, and runs every scenario frame by frame | No |
| `fixtures/browser_nups.json` | Its output: 1,209 recorded frames, 3,251 track rows with Simm, the aim and Nups as IEEE bits, 403 `Math.hypot` samples, 160 slowing probes, the sha256 of the two browser files and of each copied piece | No |
| `fixtures/scenario_runner.gd` | Replays a scenario with `nups_rules.gd` and records frames in the same shape | No |
| `demo/nups_demo.tscn`, `demo/nups_demo.gd` | DEMO ONLY. Placeholder scene: Godot keys and joypad turned into browser key codes and the standard pad layout, six presets, an in-memory save, Simm walked with a copy of `game.js:495-502` | No |
| `demo/demo_text.gd` | DEMO ONLY. English beside the Estonian toasts, NPC and preset names, help lines | No |
| `tests/run_tests.gd` | Headless tests | No |
| `evidence/` | Eight 1280×720 screenshots. `.gdignore` keeps Godot from importing them | No |
| `project.godot` | Demo project root, so the module is `res://nups_rules.gd` | No |

`nups_rules.gd` has no `class_name`, no preloads, no file access, no input reading and no clock. It does not move Simm: the caller moves Simm and sets the aim, then calls `step(w, dt)`. The caller injects the terrain (`blocked`, `height_at`), the item names, the inventory ids, the resources in the world and the selected tool. Events go to `w.log` as strings (`sound:alien`, `notify:<toast>`, `save`, `menu:<kind>`, `jump`, `collect:<type>`, `rest` and a few more). Nothing outside this folder references it.

## The 0.6 rule as copied

Line numbers are `src/game.js` unless `model.js` is named. The browser source read is the tip of `codex/simm-art-handoff` (`90eeba8`); `src/game.js` sha256 `99a1b7ae…46ad` and `src/model.js` sha256 `65bcd567…9938` are recorded in the golden file.

### The meteor and the greeting

| Case | Browser 0.6 source | Module |
|---|---|---|
| The meteor lands on the first frame with time over 55 s on day 1, or on the first frame of any later day, with the toast "Tähelangus ida pool! Sealt saabub väike külaline." and a save | `:509` | `step` |
| It falls for 1.5 s and ends with the crystal sound. Neither the fall nor its timer is saved | `:512` | `step` |
| Once landed, Nups stands at the meteor + (30, 30), which is (1470, 894), outdoors | `:375`, `:844` | `get_target`, `visible` |
| The greeting point is a target under 55 px (strict), outdoors, after the meteor landed and before Nups is a friend. E and pad A greet only when it wins the target choice below | `:375`, `:354-358` | `get_target`, `_choose` |
| A greeting makes Nups a friend and following, at the greeting point, adds 6 star metal (on the ground at Simm with a full bag), 35 XP, the alien sound, the toast "Nups on sinu sõber! B / T käsib tal oodata või kaasa tulla." only when the star metal fit, and saves | `:391`, `:345` | `interact` |

### What E and pad A act on

| Case | Browser 0.6 source | Module |
|---|---|---|
| Candidates, in this order: ground drops under 40 px, resources 45; in the cave the crystal 48 (until found) and the exit 48; outdoors the six NPCs 44, chests, gardens, boats and doors 42, the volcano 60, the camp rest spot 35, the workbench 46, the cave 58, campfires and furnaces 48, and the greeting point 55. Every range is strict; outdoors a candidate must also be on Simm's height level | `:360-377`, `:363` | `get_target`, `_candidate` |
| Score: distance − 4 × (aim · direction), −18 for a resource that matches the tool in hand when nothing else in reach can be talked to, +8 for a resource when something can. The lowest wins; ties keep the list order | `:356` | `_score`, `_choose` |
| The previous target stays while it scores at most 2 worse than the best. No candidates clear it | `:357-358` | `_choose` |
| In a boat: the whale within 240 px, else stepping ashore. The lock is not touched | `:361` | `get_target` |
| The HUD sets the target at the end of every update, during the defeat overlay too. A paused frame does not | `:481`, `:523`, `:882` | `step` |
| E or pad A: nothing while a menu is open, during the defeat or during the 0.28 s collect cooldown. A drop goes into the bag with "Korjasid oma asjad üles." or stays with "Seljakott on täis."; a resource is collected and starts the cooldown; an NPC, chest or garden opens its menu; the workbench, campfire and furnace open theirs; the crystal gives 3 crystals and 55 XP; the cave and volcano need the pickaxe and the torch ("Koopasse minekuks vajad kirkat ja tõrvikut."); the exit leaves the cave; the camp rest spot sleeps; no target jumps | `:379-391`, `:625` | `interact` |

### The B / T command

| Case | Browser 0.6 source | Module |
|---|---|---|
| Before the greeting: "Kõigepealt leia meteoriidiga saabunud Nups." | `:395` | `command` |
| A following Nups waits: "Nups ootab siin. Mine tema juurde ja vajuta B / T, et ta kaasa kutsuda." | `:396` | `command` |
| A waiting Nups with the same `inCave` flag as Simm and under 95 px (strict) follows, with the alien sound and "Nups tuleb sinuga kaasa ja aeglustab vastaseid." Otherwise "Nups ootab seal, kuhu ta jätsid. Kutsu teda lähedalt." Every command saves | `:397-398` | `command` |
| Only `inCave` is compared. The cave kind and the house are not | `:397` | `command` |
| T is ignored as a key repeat, with a modifier key, in a menu, before the game starts and during the defeat. It never looks at the target and has no cooldown | `:525-532` | `key_down` |
| Pad B closes an open menu; in build mode it leaves build mode; otherwise it commands Nups. A held button counts once | `:542-572` | `read_pad` |

### Following and slowing

| Case | Browser 0.6 source | Module |
|---|---|---|
| A following Nups in Simm's scene walks towards Simm − aim × 28 at 105 px/s, only while it is more than 10 px from that point, a step of at most the distance left. x and y are tried one after the other against the terrain, so it slides along walls and water | `:476`, `:457` | `update_alien`, `blocked` |
| Nothing moves or works while Simm is in a house. A waiting Nups, or one in the other scene, stays where it is | `:476` | `update_alien` |
| In a boat `blocked` lets only sea water through, for Nups too, so a following Nups stops at the shore | `:457-462` | `blocked` (arena) |
| A following Nups in Simm's scene slows enemies within 100 px, 160 px with Täheudu. The slowing factors are GAME-004C and GAME-004D | `:474` | `slowed` |

### Scenes and the defeat

| Case | Browser 0.6 source | Module |
|---|---|---|
| Entering or leaving the cave or the volcano moves a following Nups to Simm + (35, 20) with Simm's `inCave`. A waiting Nups stays | `:389`, `:390`, `:393` | `enter_cave`, `exit_cave`, `move_scene` |
| Entering or leaving the house moves no Nups. Entering clears `boatId` | `:72`, `:73` | `enter_house`, `leave_house` |
| At 1 s into the defeat Simm is at the camp (992, 992) outdoors, and a following Nups moves to Simm + (35, 20). A waiting Nups stays where it was, in the cave or outdoors. `caveKind` is not reset (GAME-004D finding 4) | `:472`, `:393` | `update_death` |
| Control returns at 2.7 s with "Uus hommik. Kõik asjad on alles." | `:472` | `update_death` |

### Work at the nest

| Case | Browser 0.6 source | Module |
|---|---|---|
| A waiting Nups outdoors, under 120 px (strict) from a nest's centre, adds `dt` to `alienWork` each frame | `:476` | `update_alien` |
| At 35 / (1 + 0.5 × Täheleiutaja rank) seconds `alienWork` goes back to 0 and 2 berries, 4 with Usin abiline, go into the bag with "Nups tõi baasi marju!" | `:476` | `update_alien` |
| With a full bag the berries land on the ground at Nups with the bag-full toast and no Nups toast. The drop is filed under Simm's scene (`inCave`, `caveKind`), not Nups's | `:345` | `add_or_drop` |
| Work stops while a menu is open (no update), in the house, and during the defeat (update returns early) | `:476`, `:491-493`, `:882` | `step`, `update_alien` |

### Save and load

| Case | Browser 0.6 source | Module |
|---|---|---|
| Saved: `alienFriend`, `alienFollowing`, `alien` (x, y, inCave), `alienWork`, `meteorArrived`. Not saved: the meteor fall, the target and its lock | `:124` | `save` |
| A save without `alienFollowing` loads as following, because the fresh state is merged under it | `:36`, `model.js:9` | `reload_page` |
| A friend without a Nups record gets one at Simm + (35, 25) with Simm's `inCave` | `:122` | `reload_page` |
| Commands, the greeting, cave and house moves and the defeat all save | `:391-398`, `:389-390`, `:72-73`, `:472` | as above |

## Measured in 0.6

All numbers below come from the browser's own code run frame by frame (`fixtures/browser_nups.json`), and the Godot module reproduces every one of them. Frame numbers count from 0.

| Case | Result |
|---|---|
| Day 1 from 54.5 s at 60 fps | the meteor toast at frame 30, the crystal sound at frame 120, 1.5 s later |
| Day 2 | the meteor lands on frame 0 whatever the time |
| Defeat at 10 s on day 1 | the day turns to 2 at the restore, but the meteor waits for the overlay: the morning toast at frame 168, the meteor toast at frame 169 |
| E at 50 px and at 54.99 px from the greeting point; pad A at 50 px | a friend, following, 6 star metal, 35 XP, the friend toast |
| E at exactly 55 px; before the meteor; in the cave at the same coordinates | a jump, no greeting |
| Greeting with a full bag | a friend, following and 35 XP; the star metal on the ground at Simm (1430, 894); the bag-full toast and no friend toast |
| Walk right 2 s, down 1 s, then stand, at 60, 30 and 144 fps | Nups comes to rest 9.993, 7.493 and 9.854 px from its follow point: the frame rate moves where it stops by up to 2.5 px |
| Nups 10 px and 10.1 px from its follow point | it stays; it takes one step to 8.35 px and stays |
| Speed potion, Simm at 157.5 px/s | the gap grows to 162.75 px at frame 189, then closes to 8.75 px |
| Following Nups south of the pond, Simm north | it stops at the water edge, 258.75 px from its follow point; the first T makes it wait, the second is too far |
| Commands at 94.99 px and at exactly 95 px; Nups outdoors at Simm's coordinates while Simm is in the cave | follows; too far; too far |
| Pad B held for 1 s | one command |
| Pad B in a menu | closes the menu; the next B commands |
| Pad B in build mode; T in build mode | B leaves build mode and the next B commands; T commands at once and build mode stays |
| Cave in and out with Nups following | Nups at Simm + (35, 20) both ways |
| Nups left waiting in the forest cave, T in the volcano cave | Nups follows, and comes out at the volcano: (4208.96, 3636.11) at the end |
| House with Nups following | Nups does not move inside; after Simm leaves it walks on from where it was. T inside: the first makes it wait, the second is too far |
| Nest batches: Täheleiutaja 0 at 60 fps, 1 at 144 fps, 2 at 20 fps, 3 with Usin abiline at 30 fps | 2 berries after 2,101 frames (35.017 s); 2 after 3,361 frames (23.340 s); 2 every 350 frames (17.5 s); 4 every 421 frames (14.033 s). In three of the four the sum of `dt` lands a hair under the period, so the batch comes one frame late; the reset to 0 drops the remainder |
| Nest at 120 px and at 119.99 px | no work; work |
| Following Nups beside the nest; waiting Nups in the cave at the nest's coordinates | no work in either |
| A menu, the house and a defeat during nest work (Täheleiutaja 3) | the batch comes at frame 1,243 instead of 839; the work counter keeps its value through each |
| Save and reload at frame 300 during nest work | the batch still comes at frame 839 |
| A save without `alienFollowing`, Nups far away | Nups loads as following and walks to Simm |
| A friend saved without a Nups record, outdoors and in the cave | Nups at Simm + (35, 25), in Simm's scene |

## What the recordings found in 0.6

Codex asked at `90eeba8` for a command while a resource or NPC is in reach, menu interruption, nest output with a full bag, and a return after defeat, with 0.6 observations kept apart from proposed fixes. Findings 1 to 6 answer those four. All of these are browser 0.6 behaviour, copied as they are; fixes are only in the next section.

1. **T and pad B command Nups whatever is in reach.** The command never looks at the target and has no cooldown. In `command_beside_npc_and_tree`, with Bronkings and a tree in reach, T at frame 10 made Nups wait and pad B at frame 20 called it back. In `command_during_collect_cooldown`, with the axe and a tree, T at frames 12 and 16 and pad B at frame 70 commanded Nups inside the 0.28 s collect cooldown.
2. **E and pad A go to the scored target, so a drop, an NPC or a resource can take the press meant for Nups.** In `greet_loses_to_drop` a wood drop 10 px away beat the greeting point 40 px away: the first E picked up the wood, the second E greeted. Beside Bronkings (score 30) and a tree (26 + 8 = 34), E opened Bronkings's menu. With only the tree and the axe, E chopped, and E at frame 14 and pad A at frame 50 did nothing inside the cooldown.
3. **A menu drops the held keys and the walk stays stopped after it closes.** In `follow_npc_menu_mid_walk`, E at x 1102.5 opened Bronkings's menu while D was held. D stayed down until frame 150, but after Esc at frame 60 Simm stood until D was pressed again at frame 170. Nups froze with the menu and then stayed 8.75 px from its follow point, inside the 10 px stop. The pause menu did the same in `follow_pause_menu_mid_walk`, and T in either menu did nothing.
4. **A full bag puts the nest's berries on the ground, with the bag-full toast and no Nups toast.** In `nest_full_bag_outdoors_pickup` at 20 fps the batch at frame 279 landed at Nups (1100, 900) and became the HUD target. E at frame 290 said "Seljakott on täis." After one slot was freed, E at frame 300 picked the berries up. The next batch, at frame 559, went into the bag with "Nups tõi baasi marju!"
5. **With Simm in the cave, the nest's berries are filed under the cave.** In `nest_full_bag_simm_in_cave` the batch landed at Nups's outdoor coordinates (1100, 900) with `inCave` true and `caveKind` forest, so it shows in the cave room at those coordinates and not at the nest.
6. **A waiting Nups stays where it was through the defeat, and T at the camp says it is too far.** In `defeat_then_back_into_cave` Nups stayed in the cave at (1059, 900) through the morning at frame 173. T at the camp at frame 190 was too far; Simm went back in, T at frame 210 called it, and leaving at frame 240 brought it out by the cave mouth. In `defeat_then_walk_back` Nups waited outdoors at (1330, 992) and never moved; T at the camp was too far, Bronkings was the HUD target while Simm walked past (frames 260 to 280), and T at frame 390 called Nups. A following Nups comes to the camp with Simm (`defeat_following_in_cave`).
7. **A Nups waiting in the forest cave answers T in the volcano cave.** Only `inCave` is saved and compared. In `cave_volcano_confusion` it follows and comes out at the volcano.
8. **Nups does not path round water.** A following Nups behind the pond walks into the water edge and stays there, 258.75 px from its follow point. It slides along the edge only when Simm's movement turns the follow point (`follow_slides_round_pond`).
9. **A following Nups stops at the shore when Simm takes the boat.** In `boat_strands_nups` T from the boat makes it wait, T from afar is too far, and Nups walks on after Simm lands.
10. **Greeting with a full bag gives no friend toast.** Nups becomes a friend and follows, and 35 XP is paid, but the toast that says B / T commands Nups is skipped because the star metal did not fit.
11. **Where Nups stops and when a batch comes depend on the frame rate.** Nups rests 7.49 to 9.99 px from its follow point, and a nest batch comes one frame late in three of the four recorded rate and rank pairs (measured table).
12. **The meteor does not land during the defeat overlay.** A defeat on day 1 turns the day to 2, and the meteor lands on the first frame after the overlay (`meteor_after_defeat_morning`).
13. **Nest work progress is saved.** A save and reload in the middle keeps the counter; the batch comes at the same frame as without the reload.

## Contract for the PC

The PC passes this item when, from the same start, it gives the same results as the measured table and the findings above, or Codex records a deliberate change for a finding. In particular:

- the meteor at time over 55 on day 1 or at once on a later day, the 1.5 s fall, and no landing during the defeat overlay;
- the greeting point at the meteor + (30, 30), under 55 px, the reward of 6 star metal and 35 XP, and the friend toast only when the star metal fit;
- E and pad A through the target choice: the ranges, the score, the 2-point lock, the 0.28 s collect cooldown;
- T and pad B: the four outcomes, 95 px strict, the same `inCave` flag only, no target and no cooldown, pad B closing a menu or leaving build mode first;
- following at 105 px/s to 28 px behind the aim, the 10 px stop, sliding along walls and water, no movement in a house or in the other scene;
- scene moves at Simm + (35, 20) for a following Nups only, the morning move after the defeat, a waiting Nups left where it was;
- nest work under 120 px, 35 / (1 + 0.5 × rank) s, 2 or 4 berries, the full-bag drop filed under Simm's scene, and the counter saved;
- the load defaults for a missing `alienFollowing` and a missing Nups record.

## The golden file

`fixtures/browser_nups.mjs` reads `src/game.js` and copies 34 functions, the keydown and keyup handlers and 10 statements out of it as text, each found by its start and checked to appear exactly once: `rand`, `isOutside`, `save`, `selectTool`, `cycleTool`, `closeModal`, `respawnWildlife`, `showPickup`, `addOrDrop`, `chooseTarget`, `getTarget`, `interact`, `extraInteract`, `beginAction`, `endAction`, `attack`, `dropLoot`, `hitEntity`, `damagePlayer`, `beginDeath`, `updateDeath`, `spawnZombies`, `slowed`, `moveEnemy`, `scaredByFire`, `moveAlienScene`, `alienCommand`, `updateAlien`, `updateArrows`, `update`, `readPad`, `updatePredator`, `start`, `blocked`; plus the first statements of `openModal`, the HUD's target refresh (`:481`), cave and house entry and exit, the frame's update call, the load merge, the wildlife load and the Nups record made on load. It imports the real `src/model.js`, including the six NPCs at their 0.6 places, the dungeon crystal and the prefab house data. The line and sha256 of each copied piece are in the output.

Stand-ins: the terrain is `fixtures/arena.gd`'s shapes (world edge, one pond, one sea strip, one cave room with a pillar, the house box) and is flat; resources exist only where a scenario lists them, and collecting one only logs it; there are no dungeon chests, no rainbow claim and no targets inside a house (rooms are G4-18); resting at camp only logs it; boarding and landing a boat place Simm on the water or the shore; the DOM is a proxy that accepts anything; `tr` returns its input; `notify` and `sound` append to the event log; `localStorage` is an in-memory string; there are no cave bats and no wildlife. Each scenario runs at a fixed `dt` of 1/fps; inputs listed for a frame arrive before that frame's pad read and update. A frame is recorded every few frames, on the last frame, and on any frame with an event; numbers are rounded to 9 decimals. Every frame's Simm position, aim and Nups position are also stored as IEEE bits.

The browser's `Math.hypot` in V8 uses a Kahan sum over scaled squares; `nups_rules.gd` copies that from GAME-004D, and the test compares 403 samples bit for bit, which matters for the strict 55, 95, 120, 40 and 45 px edges.

Rerun from the repository root:

```bash
python3 gameplay/GAME-004E/fixtures/make_scenarios.py
```

```bash
node gameplay/GAME-004E/fixtures/browser_nups.mjs
```

Two runs gave the same file, sha256 `c2d812a709129dbcfbab6a2f33dbd42edcb401eeb395f2911568f390703f613b`, 678,501 bytes. The scenario file is sha256 `c621d4b679215300ec49d07095a02d4054e4123c3886af2860f86541126bf3f6`.

## Run the demo

Open `gameplay/GAME-004E/` in Godot 4.6 or later and run. Controls:

- Browser 0.6 keys: WASD or arrows move; E acts on the ringed target (greets Nups when it is the target); T makes Nups wait or come; B opens build; Esc closes a menu or pauses.
- Browser 0.6 pad: left stick moves; right stick aims; A as E; B closes a menu, leaves build mode, else wait or come; Y opens build; View opens the bag; Menu pauses.
- Demo only: F1 to F4, F11 and F12 load a preset; F5 saves to memory; F9 loads from memory; F6 and F7 enter the forest cave or the volcano cave and leave again (no tool check); F8 enters or leaves the house; F10 takes all hearts; Tab turns build mode on and off; Delete takes one stack of the most-held item out of the bag.

The bottom line of the HUD names the current E / A target, the tool, the bag slots used and the ground drops. Menus are a dark stand-in that only shows the menu kind.

Walkthrough:

1. F1 (meteor). Wait for the toast, walk east to the ring at the greeting point and press E: Nups is a friend and follows.
2. F2 (following). Walk round the pond: Nups trails behind the aim and stops at the water edge when the pond is between you. Press T: it waits. Walk away and press T: too far. Walk back and press T: it comes.
3. F3 (nest). Stand still: 4 berries every 14 s with the Nups toast.
4. F12 (full bag). Wait for the batch: the berries land on the ground with the bag-full toast. E says the bag is full. Delete, then E: picked up.
5. F11 (Bronkings). Press T and B on the pad: Nups waits and comes although Bronkings and the tree are in reach. E opens Bronkings's menu; T in the menu does nothing.
6. F2, then F6: Nups comes into the cave. F10: after the overlay Simm and Nups are at the camp. Again F2, F6, then T so Nups waits in the cave, then F10: Nups stays in the cave and T at the camp is too far.

Screenshots in `evidence/` were rendered with OpenGL under a virtual X display on Linux.

## Tests

From `gameplay/GAME-004E/`:

```bash
godot --headless --path . --import
```

```bash
godot --headless --path . --script res://tests/run_tests.gd
```

Result on Linux headless Godot 4.7.2: 29 tests, 1,093 checks, 0 failed, exit 0. A GDScript runtime error counts as a failed test: every test returns `true` as its last line.

| Test | What it checks |
|---|---|
| `test_golden_present`, `test_hypot_matches_v8` | The golden file belongs to this scenario file and names the Nups and target functions and statements; `hypot` equals V8 on 403 of 403 samples bit for bit |
| `test_every_scenario_matches_browser` | All 61 scenarios through `nups_rules.gd`: the same recorded frames, every field of every frame within 1e-6 (Nups, friend, following, work, meteor, fall, star metal, berries, drops, XP, level, points, pause, menu, build mode, defeat, day, time, scene, cave kind, room, boat, health, target, cooldown, events), and Nups and Simm equal to the bit on every frame |
| `test_slowed_matches_browser`, `test_slowed_ranges` | 160 slowing probes and the 100 and 160 px edges |
| `test_meteor_lands_after_55_seconds_or_on_day_two`, `test_greeting_range_reward_and_order` | Meteor timing; the 55 px edge; the reward and the order of sound, toast and save |
| `test_commands_range_scene_and_guards`, `test_pad_b_order_and_build_mode` | The four command outcomes, 95 px, the scene check, key repeat, menu, defeat; pad B's order |
| `test_following_step_stop_and_frame_rates`, `test_following_blocked_by_water_and_pillar` | Speed, the 10 px stop, frame rates, sliding along the pond and the pillar |
| `test_boat_and_house_freeze_nups`, `test_scene_changes_take_a_following_nups`, `test_defeat_and_morning` | Boat, house, cave and volcano moves, the morning move, a waiting Nups left behind |
| `test_nest_work_periods_and_batches`, `test_nest_work_edges_and_full_bag`, `test_nest_work_through_pauses_and_reload` | Periods per rank and skill, the 120 px edge, full bag and its scene, pauses, save and reload |
| `test_load_defaults`, `test_module_save_round_trip` | The two load defaults and what a save keeps |
| `test_targets_score_and_lock`, `test_target_ranges_and_actions` | The score terms, the 2-point lock, the boat, every range at its edge (range − 0.01 in, the range out) and what E does there |
| `test_codex_cases_90eeba8` | Findings 1 to 6 checked on the module's replay at the frames named above |
| `test_direct_edges` | Edges no scenario reaches (see the mutation note below) |
| `test_scene_routes_match_browser` | 57 scenarios driven through the demo as Godot `InputEventKey`, `InputEventJoypadButton` and `InputEventJoypadMotion` events, with the demo walking Simm itself: Simm, the aim and Nups compared with the browser on every frame, and over 900 recorded frames field by field |
| `test_scene_keyboard_route`, `test_scene_pad_route`, `test_scene_view_and_menu_buttons`, `test_scene_presets_and_checkpoint` | Echo keys, T, E, Esc, the pad buttons, View and Menu, the six presets, Delete, F5 and F9 |
| `test_demo_text_covers_every_toast` | English for every toast, and no em or en dash in the demo text |

Mutation check: deliberate one-line changes to `nups_rules.gd` and `demo/nups_demo.gd` (edges, ranges, speeds, timers, the order of sound, toast and save, what saves, scene checks, target weights, the lock, the pad and key maps). In the first round 91 of 99 failed. Eight passed every test: the meteor at time ≥ 55, a greeting in a menu, a step that overshoots, a following Nups crossing scenes, a nest batch only after the period, a load default of waiting, a house that keeps the boat, and View and Menu swapped in the demo. Direct checks were added for each in `test_direct_edges` and `test_scene_view_and_menu_buttons`. Five of the eight cannot happen from the browser's own frames: no key or pad path calls `interact` in a menu; the browser caps `dt` at 0.05 s (`:882`), and the step overshoots only above 0.095 s; a following Nups reaches the other scene only through a crafted or loaded save; a fresh state always has `alienFollowing`, so only a saved null reaches the default; and a house cannot be entered from a boat. The second round had 130 changes, 31 of them new for target choice, the collect cooldown, pickups, the NPC and workbench menus, the cave tool check, the crystal, the HUD refresh points and the demo's new keys. 129 failed. One passed: a reload that keeps the target lock, which no scenario reaches because the old lock must still match a candidate after the load. A direct check was added, and that change now fails too. All 130 fail, each with 1 to 126 failed checks.

## Not in this package

- Simm's movement. The module takes Simm's position and aim from the caller; the demo copies `game.js:495-502` to walk Simm, and the replay feeds the browser's track.
- Real terrain: heights (flat here), cliffs (`canStep`), the dungeon map, buildings with bounds. The arena is flat with one pond, one sea strip and one cave room.
- Room targets inside a house (G4-18), dungeon chests, the rainbow, the prefab home, resting at camp (GAME-005), real resources and what collecting gives, and the content of every menu.
- The whale and the boat beyond being offered as targets.
- Combat, bats and wildlife (GAME-004D). Slowing is checked here as a probe only.
- Sound, the real HUD and Nups's drawing and animation. Nups is a circle.
- Godot sends joypad axes as 32-bit floats: a stick at 0.6 arrives as 0.6000000238. The route test compares within 1e-6 when a scenario's axes are not exact.

## Possible changes (not 0.6, not built)

Each would change the rule copied above and needs a decision by Codex and the user. None is in the module.

1. Let T and pad B keep working as they do, but show the command on the HUD beside the E / A target so the player sees both (findings 1 and 2).
2. Give the greeting point priority over drops and resources while Nups is not yet a friend (finding 2).
3. Resume walking after a menu closes if the movement key is still down (finding 3).
4. Keep a nest batch at Nups until there is room, or say Nups brought berries when they land on the ground (finding 4).
5. File dropped nest berries under Nups's scene, at the nest (finding 5).
6. Bring a waiting Nups to the camp after the defeat, or name where it waits when T is too far (finding 6).
7. Save and compare the cave kind as well as `inCave` (finding 7).
8. Let Nups route round water, or join Simm when it falls far behind (findings 8 and 9).
9. Show the friend toast after a greeting with a full bag (finding 10).
10. Keep the remainder when the nest counter resets (finding 11).

## Limitations and questions for Codex

- Only Linux headless Godot 4.7.2 was run, plus the eight screenshots under a virtual X display. No Windows run, no PC build, no physical controller and no family play.
- Codex says the PC has a working companion and nest. Fable has not seen them, so the PC column in COVERAGE stays unknown.
- Question: does the PC's B / T ignore the target and the collect cooldown as 0.6 does (finding 1)?
- Question: does the PC file a full-bag nest batch under Nups's scene or Simm's (finding 5)?
- Question: does a waiting Nups stay in the cave through the PC defeat (finding 6), and does the PC compare the cave kind (finding 7)?

## Rollback

Delete `gameplay/GAME-004E/` and the GAME-004E section of `gameplay/COVERAGE.md`, and set the G4-24, G4C-21 and G4D-24 rows back to "none" and "not covered" (G4C-21 and G4D-24: "not covered; see G4-24"). Nothing else references this folder.
