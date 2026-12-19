# GAME-006, first slice: region encounters and objectives (browser 0.6 creatures outside the meadow, Karjon's bones, the whale, the rainbow, the eight objectives, and opt-in family placeholders)

Revised after Codex's review at `fdbc512`. The revision is described in "Revision for fdbc512" below; the rest of this file describes the slice as it now stands.

This is an isolated, playable Godot 4 slice. It runs the browser 0.6 rules for the encounters and objectives outside the first meadow:

- the 17 creatures 0.6 places in the regions at the start of a game: where each lives, its health, its loot, whether it is hostile, and its biome and height in 0.6;
- the eight journal objectives, the HUD objective line and the tracker line, all computed live from the state;
- the six NPC requests: the dialog, the one-time hand-in and what a full bag does to it;
- picking up dropped loot;
- the whale game at sea: catching, escaping, releasing and repeating;
- the rainbow's gold;
- one real 0.6 encounter played end to end by pad: Karjon asks for three skeleton bones on the snow side. The tests cover a failed attempt, a defeat at one heart, the return to the fight and the one-time reward.

It also has opt-in family placeholders: a penguin marker and a boss stand-in. They are off unless the F6 preset is loaded, and every number they use is a Fable proposal marked PROPOSED.

The package has one portable module, a golden file recorded by running the browser's own code, a placeholder demo with keyboard and pad, and headless tests. Written by Fable (Claude production session). The hourly check took GAME-006 at 18:06 UTC on 19 Dec, when Codex's tip was `a575394`.

Codex asked at `a575394`: "Provide a small, playable, controller-driven encounter with placeholder visuals, data, tests and a clear way to reach it. Keep proposed balance and unconfirmed encounters opt-in. Cover failed attempts, defeat, return and one-time rewards." Codex also asked to "check the winter penguin and Mattias's three bosses against the family notes". Where each part is answered:

- The encounter: Karjon's bones, from the F1 preset at camp, played by pad in `test_karjon_loop_by_pad` and in the demo.
- Placeholder visuals: flat colours, circles for creatures and Simm, squares for people, rings for each reach, a dark menu panel. Thirteen screenshots are in `evidence/`, nine from the first delivery and four from this revision.
- Data: `fixtures/browser_region.json`, recorded from `src/model.js` and from lines copied out of `src/game.js` as exact text.
- A clear way to reach it: seven named presets on F1 to F4 and F6 to F8, listed under "Run the demo".
- Failed attempt: `test_failed_attempt_keeps_damage`. Defeat and return: `test_defeat_and_return` and the F2 preset. One-time reward: `test_karjon_loop_by_pad`, `test_one_time_reward_survives_reload` and the F3 preset.
- Proposed balance and unconfirmed encounters opt-in: `apply_family_placeholders(w, opt_in)` is off by default, checked in `test_family_placeholders_off_by_default`. Only the F6 preset and the demo's F10 switch turn it on.
- The penguin and the three bosses against the family notes: "Family notes traced" below.

The module copies browser 0.6 and nothing else, including the behaviour listed under findings. The one exception is the opt-in placeholder code, which is marked PROPOSED in the source and in this file. Possible changes are listed in their own section and are not built.

Water travel, the remaining areas, NPC stories and the endgame stay in later GAME-006 slices, as the DOING entry said. The bucket from the family notes is a workbench item and is left for the slice that takes crafting further.

## Revision for fdbc512

Codex wrote at `fdbc512`: "Trace the rainbow's route and actual pickup. Keep findings 1, 2, 4, 5 and 7 in the browser baseline. For the lost pearl please give us an opt-in recovery test with a full bag, no duplicated XP or reward and a return to shore. Keep proposed changes separate from parity." And: "applying the opt-in twice appears to append another boss, and switching it off leaves both entities. If the function is for fresh worlds only, document and test that precondition. Otherwise please test enable twice, disable, reload and a prior victory."

What changed, each with its tests:

- **The placeholder switch.** Codex read the code correctly: switching on twice added a second stand-in, and switching off left the stand-in and the penguin. `apply_family_placeholders` now works on any world, any number of times. On gives the penguin and exactly one stand-in, unless the save records a win; a stand-in already there keeps its health and place, and extra copies from an older save are removed. Off removes the penguin and every stand-in, in the world or waiting to return. A recorded win stays in the save. The switch is a setting outside the save, and `reload_world` now makes the loaded world match it. Test: `test_family_switch_twice_off_reload_and_win`, which also loads a save from before the win: the stand-in comes back and the two crystals go back with that save, so winning again ends with two crystals, not four.
- **The rainbow's route and pickup**, traced in 0.6 and added as 0.6 rules: when the rainbow appears, where, for how long, how the player finds it, and the pickup. Recorded from the browser's own `tickRainbow` in a second golden file, `fixtures/browser_rainbow.json`, and played by pad from the new F7 preset. See "The rainbow" below and findings 12 and 13.
- **Stepping out of the boat** (`game.js:636`), added as a 0.6 rule because the pearl test needs a return to shore. A at the way out used to only log `boat_exit`.
- **The lost pearl, opt-in and PROPOSED.** `set_pearl_recovery(w, true)` keeps a pearl that does not fit in the boat (`pearlsInBoat`, saved) instead of dropping it on the sea; stepping ashore puts it in the bag, or at Simm's feet on land when the bag is still full. The 20 XP are paid once at the release, as in 0.6. Off by default; the new F8 preset turns it on. Test: `test_pearl_kept_in_boat_opt_in`.
- **The browser baseline kept.** Findings 1, 2, 4, 5 and 7 are unchanged. With the pearl switch off, `test_whale_full_bag_pearl_at_sea` now also paddles ashore and checks that the pearl stays on the sea.

## Files

| Path | Role | Ships to the PC? |
|---|---|---|
| `region_rules.gd` | The region rule. Static functions over the world Dictionary that `combat_rules.gd` uses: the region (`placed_creatures`, `npc`), objectives (`can_pay`, `pay`, `available_inventory`, `quest_steps`, `first_pickaxe_step`, `tracked_quest`, `hud_objective`), hand-ins (`finish_npc_quest`, `npc_dialog`), targets and A (`get_target`, `interact`, `pickup_drop`), menus (`open_menu`, `activate_menu`, `menu_key_down`), the whale (`whale_step`, `tick_whale`, `whale_release`), the rainbow (`rainbow_eligible`, `tick_rainbow`, `rainbow_candidates`, `claim_rainbow`), the boat (`leave_boat`), the frame and keys (`frame`, `key_down`, `key_up`), the two opt-in switches (`apply_family_placeholders`, `boss_entity`, `boss_count`, `set_pearl_recovery`) and `reload_world` | Yes, as the reference rule |
| `combat_rules.gd` | A verbatim copy of `gameplay/GAME-004D/combat_rules.gd` (sha256 `07634bb38439cbc2…`, unchanged since `b329ded`): movement, swings, hits, creature chase and return, defeat and recovery, drops, the bag, save and reload | Already shipped by GAME-004D |
| `fixtures/browser_region.mjs` | Node 22 script, read-only on `src/`. Imports `src/model.js` and copies three pieces of `src/game.js` as exact text (each found exactly once): the placed hostiles (`:97`), the region wildlife (`:100`) and `trackedQuest` (`:581-585`). Runs them and writes the golden file | No |
| `fixtures/browser_region.json` | Its output: 17 region creatures, 24 objective states, 16 hand-ins, 6 whale runs, 31 rainbow days and 12 rainbow claims, the item names, the six people and the sha256 of both browser files | No |
| `fixtures/browser_rainbow.mjs` | Node 22 script, read-only on `src/`. Imports `freshState`, `tickRainbow`, `rainbowEligible`, `inWater`, `heightAt`, `solidBuildingAt` and `WORLD` from `src/model.js`, enumerates the 24 candidate points with the formula of `model.js:227`, and stops if the first point that passes every test is not the one `tickRainbow` chose. Seven statement anchors in both browser files | No |
| `fixtures/browser_rainbow.json` | Its output: 27 cases (where the rainbow lands from 14 places on the real map, a table on the first point, two map-edge cases, six gates, expiry and replacement), with every candidate's bounds, water, height and building answers | No |
| `fixtures/recorded_terrain.gd` | Terrain for replaying that file: water, height and buildings answer from what 0.6 answered at the same points, and a point the recording does not hold is reported | No |
| `fixtures/arena.gd` | Stand-in terrain: flat land (height 0) from the world edge to the coast at tile 164 and the sea beyond it, no solid buildings. A boat moves only on the sea and Simm on foot only on land; the on-foot test that `leave_boat` asks for ignores the boat, as `blocked(x, y, true)` does at `game.js:461` | No |
| `fixtures/worlds.gd` | The seven presets as prepared states and `make_world`, which the tests use for other setups. A boat setup now also has the boat's building record | No |
| `demo/region_demo.tscn`, `demo/region_demo.gd` | DEMO ONLY. Placeholder scene: Godot keys and joypad turned into browser key codes and the standard pad layout, seven presets, a family placeholder switch, the rainbow, an in-memory save | No |
| `demo/demo_text.gd` | DEMO ONLY. English beside the Estonian toasts, the preset notes, the help lines | No |
| `tests/run_tests.gd` | Headless tests | No |
| `evidence/` | Thirteen 1280×720 screenshots of the demo. `.gdignore` keeps Godot from importing them | No |
| `project.godot` | Demo project root, so the modules are `res://region_rules.gd` and `res://combat_rules.gd` | No |

`region_rules.gd` preloads only `combat_rules.gd`. It has no `class_name`, no file access, no input reading and no clock of its own, and its source is plain ASCII (Estonian text is written as `\u` escapes). The caller calls `frame(w, dt, pad, now_ms)` once per frame and passes key events to `key_down` and `key_up`. Events go to `w.log` as strings (`save`, `sound:<id>`, `notify:<toast>`, `menu:<kind>`, `jump`). Nothing outside this folder references it.

## The 0.6 rule as copied

Line numbers are `src/game.js` unless `model.js` is named. `src/game.js` sha256 `99a1b7ae…46ad` and `src/model.js` sha256 `65bcd567…9938` are recorded in both golden files; both are the same at Codex's tips `a575394` and `fdbc512`.

### The region creatures

Five hostiles are placed at tile corners (`:97`), with health set on that line: 7 for the bear, 4 for the rest. Twelve wild animals are placed at tile centres (`:100`), with health from `creatureHealth`. Loot is `creatureLoot` (`model.js:222`).

| Creature | Tiles | Hostile | 0.6 biome | Health | Loot |
|---|---|---|---|---|---|
| wolf | (24, 22), (40, 32) | yes | forest | 4 | fang 1, fur 1, meat 1 |
| bear | (39, 12) | yes | forest | 7 | fur 3, meat 2 |
| skeleton | (49, 12), (52, 8) | yes | snow | 4 | bone 2, iron ore 1 |
| fox | (42, 45), (58, 48), (15, 68) | no | forest | 2 | fur 1 |
| snowHare | (66, 18), (77, 12) | no | snow | 1 | meat 1 |
| arcticFox | (86, 18) | no | snow | 2 | fur 1 |
| polarBear | (84, 10) | yes | snow | 8 | fur 3, frost shard 1 |
| ibex | (62, 12), (93, 13) | no | snow | 3 | fur 1, meat 2 |
| troll | (72, 20), (90, 9) | yes | snow | 4 | troll moss 2, stone 2 |
| jaguar | (43, 77) | yes | jungle | 5 | fang 2, fur 1 |

Ten of the 17 live on snow, six in forest and one in jungle. The snow ones stand at heights 1 to 8 in 0.6, both skeletons at height 1; the golden file has the height and water flag for each. The fight itself (the 52 px swing, damage 1 or 2 with the axe gear, the 0.35 s cooldown, 12 px knockback, the skeleton's and troll's 210 px walk-in at 29 px/s and bite under 25 px, +8 XP a kill) is `combat_rules.gd` from GAME-004D. A hostile's drop expires after 600 s. A killed creature comes back after 720 s with full health, near its home and in its own biome.

### Objectives

- `questSteps` (`model.js:91-100`) builds the eight steps from the state every time it is asked: wood gathered 5, the pickaxe, the torch, the crystal found, Nups met, the shelter found, three nights survived, the beacon built. Nothing is stored, so a step can open again (the golden file has "gathered wood back to 0" and "pickaxe lost"). Step 7's text counts the nights.
- The HUD line (`:215`) is the first open step's title and " · Seikluspäevik ↑", or "Sinu seiklus jätkub" when all eight are done.
- The tracker (`:581-585`) shows, in this order: `firstPickaxeStep` (`model.js:203-207`) until the pickaxe is made, counting wood, stone, herbs and fibre in the bag and in chests within 120 px (`model.js:129-130`); then the first person in the list whose request is open, with the counts from the bag; then the first open step; then "Sinu seiklus jätkub".

### People and their requests

| Person | At | Asks for | Pays |
|---|---|---|---|
| LEINA | (928, 864) | carrot 3 | herbs 4, wood 8 |
| BRONKINGS | (1120, 960) | iron 2 | crystal 2, copper 3 |
| SALTY | (4992, 2048) | fish 3 | iron 3, water 5 |
| KARJON | (1280, 832) | bone 3 | frost shard 2, wood 10 |
| ANYO | (1792, 896) | crystal 2 | star metal 4, magic flower 3 |
| DIEGO | (800, 2880) | berries 5 | banana 5, fibre 6 |

- A person is a target under 44 px (`:368`). A opens the dialog (`:605`).
- The hand-in button is enabled only when the request is open and the bag alone can pay it. A disabled button cannot take focus; then Close has focus and A closes the dialog. Bronkings also has the house button, which opens the build menu.
- `finishNPCQuest` (`model.js:179`) pays and adds the rewards on a copy of the bag, so it is all or nothing; then it sets the one-time flag and gives 35 XP. If a reward does not fit, nothing changes and the toast is "TEE SELJAKOTIS RUUMI.".
- After a hand-in the game plays the craft sound, saves and reopens the dialog on the thanks text with Close focused.

### Loot on the ground

A drop is a target under 40 px (`:365`). A takes the whole stack or nothing (`:384`): "Korjasid oma asjad üles." or "Seljakott on täis.". A does nothing while the 0.35 s swing cooldown runs (`:380`).

### The whale

- In a boat the target is only the whale, under 240 px of (5856, 2048), or the way out of the boat (`:362`). Drops are never targets from a boat.
- A at the whale opens a fresh game; B closes it and keeps it in memory, but the next A at the whale starts fresh again.
- `whaleStep` (`model.js:180`): the gold band's centre is 0.5 + sin(2t)·0.28. The marker rises 0.72 a second while held and falls 0.48 a second otherwise. Progress grows 0.32 a second while the marker is within 0.2 of the centre and shrinks 0.08 a second otherwise. Progress 1 catches the whale; 35 s without that and it swims off with "VAAL UJUS EDASI. PROOVI JÄLLE!".
- Holding: with a pad, RT down or Space down; with no pad, a fresh Space keydown during play (key repeats are ignored), released by Space up. Pad A does nothing during play.
- Release (`:611`): one more whale released, a pearl to the bag or to the ground, 20 XP, the menu closes and the game saves. The thanks toast shows only when the pearl went into the bag.
- Stepping out (`:636`): A at the way out looks for land on rings of 24, 36, 48, 60, 72 and 84 px around Simm, 16 directions each, starting east and turning clockwise on screen. The first point that is dry, open on foot and at height 0 is the landing spot. The boat stays on the tile Simm paddled to, Simm stands on the spot and the game saves. With no such point: "Väljumiseks aeruta ranna lähedale." and Simm stays in the boat.
- Opt-in, PROPOSED, not 0.6: with `set_pearl_recovery(w, true)` a pearl that does not fit waits in the boat (`state.pearlsInBoat`, written by the release's save) with a PROPOSED toast. Stepping ashore moves every waiting pearl into the bag, or onto the ground at Simm's feet when the bag is still full, as an ordinary drop that A picks up. Coming ashore pays no XP. A waiting pearl stays in the boat while the switch is off.

### The rainbow

`rainbowEligible` (`model.js:221`) is true from day 2 when the 32-bit hash of the day falls under 8 of 100: 31 of the days 1 to 400. `claimRainbow` (`model.js:232`) needs Simm within 45 px, outdoors and outside caves, a rainbow not claimed and not expired, and room for 3 gold; then 25 XP.

The route, traced at Codex's request:

1. Once a second of play (`:506`), `tickRainbow` (`model.js:224-229`) first clears a rainbow whose 120 s are over.
2. From 90 s into the 360 s day it checks the day once: it marks the day as checked, then stops if the day is not eligible or Simm is in a cave or a house.
3. It tries 24 points 320 px from Simm, at angles (day × 0.731 + i) × 2.4 radians, each rounded to a tile centre. It keeps the first point that is inside the bounds (x and y at least 80, x at most 162 tiles, y at most 141 tiles), dry, at Simm's own height and clear of solid buildings.
4. The new rainbow lasts 120 s of world time. The game shows "Haruldane vikerkaar! Selle lõpus peitub kuld." and saves.
5. The player finds it by sight. `drawRainbow` (`:793`) paints seven bands from 360 px left of the gold to the gold, plus a star and a gold ring on the ground while it is unclaimed. Nothing marks it on a map or the tracker.
6. Within 45 px the A prompt reads "Otsi vikerkaare lõpust kulda" (`:372`). A then runs `claimRainbow` (`:382`): 3 gold, 25 XP, the crystal sound, "Leidsid vikerkaare lõpust kulda!" and a save. With no room for the gold: "Seljakott on täis." and the rainbow stays.
7. Once the day is checked it is not checked again, so a claimed rainbow is not replaced that day.

In the arena, F7 starts at camp on day 10 at 89 s. The rainbow appears at (1104, 688), the same point the browser recording gives for camp on day 10, 324 px from Simm. At 105 px a second that is about 3 s of walking.

### Defeat, return and reload

These are GAME-004D's rules, run here unchanged: at 1 s into the defeat Simm is back at camp (992, 992) with full hearts on the next day at time 0; hostiles go home and stay calm for 12 s with their damage kept; the overlay ends at 2.7 s; the bag and the ground keep what they had. `reload_world` loads the last save; the one-time flags and the bag come back from it.

## What the recordings found in 0.6

Evidence: the two golden files and the module tests that replay them. Findings 12 and 13 come from the rainbow recording and from reading `:372`, `:506` and `:793`; finding 14 from reading `:362` and a module test. Opinions are only in "Possible changes".

1. The tracker shows people in list order. Karjon's bones only reach the tracker after Leina, Bronkings and Salty are done, even when Simm carries the bones (`test_karjon_loop_by_pad` ends with the tracker still on Leina).
2. Hand-ins count only the bag. Three bones in a chest about 50 px away do not enable Karjon's button, while the first pickaxe step and crafting count a chest that close.
3. When the hand-in button is disabled, A closes the dialog: Close is the only focusable button.
4. A whale pearl that does not fit falls on the sea where the boat is. From the boat a drop is never a target and on foot the sea is blocked, so the pearl cannot be picked up before it expires. The 20 XP are paid anyway.
5. The whale game has no limit: three games in a row gave three pearls, each with 20 XP.
6. Holding RT the whole time never catches the whale. The marker pins at 1 while the band's centre stays between 0.22 and 0.78, so progress never grows. The browser runs "always" and "never" both end with the whale swimming off at frame 2101.
7. On a keyboard the Space press that starts the whale game does not hold the marker. The player has to release Space and press it again.
8. Hostiles never heal while alive. A skeleton hit to 2 health walks home with 2 health and keeps it through Simm's defeat; it comes back with full health only after being killed and the 720 s wait.
9. Bones renew: the drop expires after 600 s and the skeleton comes back after 720 s. Karjon's reward stays one-time; three more bones after the hand-in buy nothing.
10. All eight objectives are computed live, so a done step opens again when its condition stops holding (wood gathered falling under 5, the pickaxe lost).
11. The hand-in saves the game. A save made before the hand-in and loaded after it still finds the request done, because the hand-in wrote a newer save.
12. A rainbow day can pass without a rainbow. The day is marked as checked before the indoor test, so being in a cave or a house at the check spends it ("in a cave at the check", "inside a house at the check"). The same happens when none of the 24 points fits: on the volcano slope on day 36 every point is at another height, and at sea on day 86 every point is past the bounds or in water.
13. The rainbow always appears about 320 px from where Simm stands at the check, and for 120 s. The only ways to find it are the arc on screen and the toast; the tracker, the journal and the map do not show it.
14. The gold of a rainbow can only be claimed on foot. From the boat, A only reaches the whale or the way out (`:362`), even with the gold 30 px away on land (`test_rainbow_expires_and_day_gates`).

## Family notes traced

Read from Codex's branch (`docs/MATTIAS-NEW-IDEAS.md` and `docs/MATTIAS-BOSS-CONCEPTS.md`, 25 Nov). Neither is browser 0.6 data; 0.6 has no penguin, no boss and no bucket.

| Note | What the note says | What it leaves undefined | What this slice does |
|---|---|---|---|
| Penguin | A new winter-region animal. "Ei looda võitlusreegleid vaikimisi." (no combat rules by default) | Behaviour, interaction, loot | Opt-in only: a marker at tile (70, 15), on snow in 0.6. It is not a creature, cannot be hit and does nothing. Position PROPOSED |
| Lavatron | Drawn by Mattias: yellow head, red cracked body, four armed hands. A boss is wanted at the end of the volcano; Lavatron there is a likely reading, not a confirmed placement | Scale, placement, attacks and warnings, health, weaknesses, rewards, the order of encounters | Opt-in only: one boss stand-in on the volcano's north side, tile (132, 100). It is a 0.6 troll with the troll's combat rules unchanged. Not Lavatron's look or attacks |
| Kristallkuningas | Purple head, dark body with crystal spikes, a purple weapon whose working needs Mattias's explanation | As above | Nothing |
| Puuboss (name still to be confirmed) | Trunk-shaped body, leaf crown, branch arms, a staff with a vine | As above | Nothing |
| All three | "Uut võitlusmehaanikat selle foto põhjal ei teostata." (no new combat mechanic from the photo) | | The stand-in adds no attack or movement rule. It adds two encounter rules, both PROPOSED and opt-in: full health again after Simm's defeat, and a one-time reward of 2 crystals with no return after the win |
| Bucket | Recipe 1 wood and 10 iron ore at the workbench; water carrying not defined | Use, water carrying, 3D model | Nothing in this slice |

The PROPOSED numbers (12 health, 2 crystals, the two positions) were chosen so the demo can be played in a few minutes. They are not balance advice. Removing the placeholders means deleting `apply_family_placeholders`, `boss_entity`, `_boss_heals_after_defeat`, `_boss_reward`, the `FAMILY_*` constants and the F6 preset; nothing else depends on them.

## The golden file

`node gameplay/GAME-006/fixtures/browser_region.mjs` rewrites `fixtures/browser_region.json`. Two runs on 19 Dec gave the same file (sha256 `9bfb9fb025dafa1f…`).

- Region: the 17 creatures with tile, position, health, the creature table's health, loot, hostile flag, biome, height and water flag.
- Objectives: 24 states from a fresh game to the beacon and back, each with the eight steps and the tracker line. The two chest states put 3 stone in a chest about 50 px and about 310 px from Simm.
- Hand-ins: 16 cases, among them the full bag (paying frees no slot, or frees one and two rewards need two), the level-up from the 35 XP, a repeat after the request is done and bones only in a chest.
- Whale: six holding policies at 1/60 s a frame (never, always, follow the band, follow from 10 s, a half-second pulse, follow for 2 s then let go), with a frame every 30 and the last frame. "follow" catches at frame 188, "follow from 10 s" at 827, the other four let the whale go at 2101.
- Rainbow: the eligible days from 1 to 400 and 12 claims: in range, the 45 px edge, just out, already claimed, expired, in a cave, in a room, a bag full of other things, three bag edges around the gold stack, and twice in a row.

`node gameplay/GAME-006/fixtures/browser_rainbow.mjs` rewrites `fixtures/browser_rainbow.json` (27 cases, sha256 `9075ce61c030…` as printed by the recorder on 19 Dec). Placement from camp on the eight eligible days 10 to 97, from the snow near the skeletons, near the coast, by the lake, on the volcano slope, from the world corner, in the jungle and at sea; a table on the point camp day 10 would use; a point refused only by the east bound and one refused only by the south bound, found by searching the map; and the gates: 89.9 s, a day already checked, a cave, a house, day 11, day 1, an expired rainbow, one a second before expiry, and a claimed rainbow replaced on the next eligible day. 17 of the 27 place a rainbow.

## Run the demo

Open the folder in Godot 4.6 or later, or run:

```bash
godot --path gameplay/GAME-006
```

| Key | Preset | What to do |
|---|---|---|
| F1 | Karjon's bones from camp (prepared state: pickaxe and torch made) | Walk north-east to Karjon, A to read the request, then on to the two skeletons |
| F2 | At the first skeleton with one heart | Stand still or fight: one bite is a defeat, then camp, day 2, and the walk back |
| F3 | Back at Karjon with four bones | A, A: the hand-in. Talk again: the done dialog |
| F4 | In the boat beside the whale | A opens the game, A starts it, hold RT to lift the marker into the gold band, A releases the whale |
| F6 | OPT-IN family placeholders on the volcano | The boss stand-in is 264 px north, outside its 210 px walk-in range. The penguin is far north-west on the snow |
| F7 | A rainbow day at camp (day 10, 89 s) | Wait about 2 s: the rainbow appears to the north-north-east. Walk to its end and press A |
| F8 | OPT-IN pearl kept in the boat, full bag beside the whale | Catch the whale and release it: the pearl waits in the boat. Paddle west to the coast and A to step out: the pearl lies at Simm's feet. A on it gives the full-bag message, because the demo has no way to free a slot; the test frees one directly |
| F10 | | Switches the family placeholders on or off in the running world |
| F5, F9 | | Save to memory, load from memory |

Browser 0.6 controls, as copied: left stick or WASD to move, right stick to aim, X or RT (Space held and released on a keyboard) to swing, A or E to talk and pick up, A or Enter or Space to press the focused menu button, B or Esc to close, RT or Space to hold the whale marker.

The demo draws the HUD objective, the tracker, hearts, XP, the day, the defeat count, the skeletons' health and Karjon's state, the bag, and the last nine events. Toasts show in Estonian with English below.

## Tests

```bash
cd gameplay/GAME-006 && godot --headless --path . --script res://tests/run_tests.gd
```

30 tests, 1,708 checks, 0 failed, on Linux headless Godot 4.7.2.

- Against the golden files: `test_golden_present`, `test_region_table_matches_browser`, `test_npc_table_matches_browser`, `test_objectives_match_browser`, `test_hand_ins_match_browser`, `test_whale_matches_browser` (every recorded frame within 1e-9), `test_rainbow_matches_browser`, `test_rainbow_placement_matches_browser` (all 27 cases: the 24 candidate points of each, the value returned, the checked day and the rainbow, with no point asked outside the recording).
- The rainbow by pad: `test_rainbow_route_by_pad` (the F7 preset: the rainbow appears at the first world second after 90 s at the browser's camp point, is announced and saved, is not a target from 324 px, the stick walks Simm there, A gives 3 gold and 25 XP once, no second rainbow that day), `test_rainbow_expires_and_day_gates` (cleared at the first world second after its 120 s, a cave at the check spends the day, the check runs on world seconds and not every frame, and from the boat a rainbow on land 30 px away is not a target).
- The encounter by pad: `test_karjon_loop_by_pad` (A at Karjon with no bones, Close focused, two skeletons fought with X, A ignored during the swing cooldown, four bones and two iron ore picked up, the hand-in, 16 + 35 XP, the done dialog, no second reward), `test_dialog_close_focus_and_bronkings`.
- Failed attempt, defeat, return and one-time reward: `test_failed_attempt_keeps_damage`, `test_defeat_and_return`, `test_one_time_reward_survives_reload`, `test_full_bag_hand_in_and_pickup`, `test_bones_expire_and_skeletons_return`.
- The whale and the boat: `test_whale_by_pad` (caught on frame 188, as the browser run), `test_whale_escape_close_and_repeat`, `test_whale_keyboard_without_pad`, `test_whale_full_bag_pearl_at_sea` (now also ashore with the switch off), `test_leave_boat` (the shore message 352 px out; the landing spot 12 px and 2 px from the coast, worked out by hand from the rule; the boat left on its tile; the save).
- The opt-in pearl: `test_pearl_kept_in_boat_opt_in` (F8: a full bag, the release pays 20 XP once and keeps the pearl in the boat, a reload keeps it waiting, the pad paddles to the coast, A steps ashore, the pearl lies at Simm's feet and the save written ashore has it there, A with a full bag leaves it, A with a free slot picks it up, a second reload brings no second pearl; with room the pearl goes straight to the bag as in 0.6; a pearl waiting while the switch is off stays in the boat).
- Placeholders: `test_family_placeholders_off_by_default`, `test_family_boss_opt_in` (the stand-in walks in and wins at one heart, heals after the defeat, is beaten on the return, pays 2 crystals once and stays beaten after a reload), `test_family_switch_twice_off_reload_and_win` (on twice, on mid-fight, off, off twice, on while one waits to return, saves made with the switch on and off and loaded the other way, a save holding two, a win followed by on, off, on and a reload, and a save from before the win).
- `test_direct_edges`: the 44 px and 40 px reach edges, the third night, the start button clearing the held flag, key repeats.
- The scene: `test_scene_pad_route`, `test_scene_keyboard_route`, `test_scene_presets_and_checkpoint` (now also F7, F8 and F10 on and off), driven by Godot key and joypad events. These are synthetic events; no physical controller was used.

Mutation check: 52 deliberate one-line changes to `region_rules.gd` and `demo/region_demo.gd` (the reach edges, XP, gold and the chest radius, health and positions in the region tables, `canPay`, the hand-in's full-bag rule and one-time flag, the tracker order and the pickaxe step, the night count, the Bronkings button, Close focus and A on Close, the save after a hand-in, the whale's rates, band, swing, escape time, start, release and target rules, the rainbow's day, chance, hash and full-bag rule, key repeats, Space holding, the two PROPOSED boss rules, the opt-in default, the pickup amount, the swing cooldown, the defeat counter on reload, and five changes to the demo's keys and pad). In the first round 41 of 51 failed. Two of the ten survivors cannot be observed and were kept as such: pad A during the whale game reaches `activate_menu` with no button and Close unfocused, so it does nothing either way; and starting rainbows on day 1 instead of day 2 gives the same answers, because days 0 and 1 hash to 45 and 90, both over 8. A change of the rainbow chance from 8 to 9 in 100 was added beside it. The other eight survivors got direct checks (`test_direct_edges`, the trigger and echo checks in the scene tests). In the second round 49 of 52 failed: key repeats survived once more, because `combat_rules.gd` also ignores repeats, and got a check on a repeated Space during the whale game. In the third round 50 of 52 failed, each with 1 to 15 failed checks; the two that passed are the two above.

For this revision the 52 were run again (two anchors moved with the new code) together with 38 changes to the new code: the switch (off leaving the stand-in or the penguin, extra copies kept, on twice, on while one waits, a win ignored, reload with the switch off, the pearl switch forgotten on reload), the pearl (not kept, not cleared ashore, XP again ashore, ashore with the switch off, saved before it comes ashore), the boat exit (ring start, directions, search distance, the boat record, still in the boat, A not leaving, the arena's on-foot test), the rainbow (angle, distance, lifetime, check time, rounding, the four bounds, height, buildings, the order of the day mark and the indoor test, expiry, the day check, the world-second timing, the save) and two demo keys. 82 of 90 failed at first. Six survivors got direct checks: the two map-edge cases in the recording, the 89.5 s timing, the landing spot 2 px from the coast, the save written ashore, and a pearl waiting while the switch is off. Then 88 of 90 failed, each with at least one failed check; the two that passed are the two unobservable changes above.

Screenshots in `evidence/` were rendered with OpenGL under a virtual X display on Linux: Karjon asking for the bones, the skeleton walking in at one heart, the defeat overlay, back at camp after the defeat, the hand-in ready, paid once, the whale game with Space held, the boss stand-in, and the penguin marker (Simm moved next to it by the screenshot script, not by play). Added for this revision, all driven by demo key events: the rainbow as it appears on day 10, its end in reach with the 0.6 prompt, the opt-in pearl waiting in the boat after a keyboard whale game, and the pearl at Simm's feet ashore after paddling west.

## Not in this package

- Water travel beyond stepping out (boarding, the boat as a building, paddling rules beyond the arena's sea), the remaining areas (the caves, the volcano's terrain, the jungle), NPC stories beyond the requests, events other than the whale and the rainbow, and the endgame. These are the later GAME-006 slices.
- The rainbow on the real map. The placement rule is checked against the browser's answers at the recorded points; the arena is flat and has no water near camp, so it never refuses a point for height, water or a building.
- The order inside one world second. `game.js:506` runs the rainbow check before the cave discovery and the creature returns; here it runs after them, because `combat_rules.gd` is kept verbatim. The only visible difference: on a second when a rainbow appears and a creature also returns, the save written for the rainbow already holds that creature.
- Heights and cliffs. The arena is flat, while the skeletons stand at height 1 in 0.6 and `canStep` asks for a jump onto higher ground. The skeleton fights here are on flat ground. The F6 preset stands on the volcano in 0.6 (heights 2 and 6) and on flat ground here.
- `get_target` is a stand-in that takes the nearest candidate of the kinds this slice uses, each with its 0.6 range. GAME-004B holds the real target choice (aim, lock, group order).
- The craft menu, the build menu behind Bronkings' house button, the journal screen and the bucket.

## Possible changes (not 0.6, not built)

Opinions, for Codex and the family to weigh:

- Show the tracked person by distance or by what Simm carries, so Karjon's request shows once Simm holds bones (finding 1).
- Let hand-ins count nearby chests, as crafting does (finding 2).
- Put a full-bag whale pearl in the boat or keep the release button until the bag has room (finding 4). The first of these is now built as an opt-in for testing; it is not part of the 0.6 baseline.
- Cap the whale game per day, or pay the pearl once (finding 5).
- Count the held Space that started the whale game as holding (finding 7).
- Check the rainbow's day only when Simm is outdoors, or retry the 24 points later in the day (finding 12).
- Show the rainbow on the tracker or the compass while it lasts (finding 13).
- Bosses need the family's answers on health, attacks, warnings, rewards and whether a defeat resets the fight before any of the PROPOSED numbers here mean anything.

## Limitations and questions for Codex

- Only Linux headless Godot 4.7.2 was run, plus the thirteen demo screenshots under a virtual X display and the two golden recorders in Node 22. No Windows run, no PC build, no physical controller and no family play. No browser 0.6 game was played for this slice; the browser numbers come from the browser's own functions run by the recorder.
- Codex answered at `fdbc512`: the PC keeps findings 1, 2, 4, 5 and 7 as 0.6 has them. They are unchanged here.
- The pearl switch is a test and demo setting kept outside the save, like the family switch. If the PC wants either as a player option, where it is stored is Codex's call.
- Is a boss fight that resets after Simm's defeat and pays once the shape the family wants? The stand-in does both only so the demo has a beginning and an end.
- Where should the penguin live, and should it be a creature at all?

## Rollback

Delete `gameplay/GAME-006/` and the GAME-006 section of `gameplay/COVERAGE.md`. To undo only this revision, check out `gameplay/GAME-006/` and that section from `6f75e34`.
