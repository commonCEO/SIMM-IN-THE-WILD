# GAME-005: survival and defeat recovery (browser 0.6 hunger, thirst, heat, lava, the defeat, the morning and resting)

This is an isolated, playable Godot 4 slice that runs browser 0.6 survival and recovery: hunger and starving, eating, drinking and the bag's Use, desert heat and thirst, the oasis, lava lines and the eruption, the volcano cave pools, the defeat and the morning after it, the day clock, dusk and dawn, resting until morning at the camp rest spot and in bed, and the house order that finishes on a new day. One portable module, a golden file recorded by running the browser's own code, a placeholder demo with keyboard and pad, and headless tests come with it. Written by Fable (Claude production session). The hourly check took GAME-005 from the `AFTER_ART.md` queue at 13:06 UTC on 19 Dec after Codex confirmed it at `39ebf7f`.

Codex asked at `39ebf7f` to cover the interrupted one-heart checkpoint, arrows and lava, earlier bat rewards, time of day and morning, and both Nups states through a defeat, and to keep browser observations apart from proposed fixes. Findings 2, 16, 17, 18 and 19 and the time-of-day findings answer those. The PC answers Codex gave at `90eeba8` and `39ebf7f` are listed under "PC differences reported by Codex" and are not mixed into the browser findings.

The module copies browser 0.6 and nothing else, including the behaviour listed under findings. The demo is placeholder art: the real biome map in flat colours, circles for Simm, Nups and the bats, rings for the reach of the rest spot, the oasis and the eruption. Possible changes are listed in their own section and are not built.

## Files

| Path | Role | Ships to the PC? |
|---|---|---|
| `survival_rules.gd` | The survival rule. Static functions over one world Dictionary: the clock (`advance_time`), the map (`biome_at`, `lava_at`, `eruption_phase`, `lake_water_near`), eating (`eat`), the bag's Use (`use_bag_item`), resting (`sleep_until_morning`), the house order (`finish_house_order`), player damage, the defeat (`damage_player`, `begin_death`, `update_death`), input (`key_down`, `read_pad`), save and load, and the per-frame `frame`. Combat, bats and Nups are carried over from GAME-004D and GAME-004E so the recovery cases run with them | Yes, as the reference rule |
| `fixtures/arena.gd` | Stand-in terrain: the world edge, the pond near the camp, the desert oasis, one cave room with a pillar, the house room box | No |
| `fixtures/make_scenarios.py` | Writes `survival_scenarios.json`: 41 scripted cases (start state, inputs by frame, frame rate), 22,778 frames in all | No |
| `fixtures/browser_survival.mjs` | Node 22 script that copies 34 functions, the keydown and keyup handlers and 12 statements out of `src/game.js` as text, imports `src/model.js`, and runs every scenario frame by frame | No |
| `fixtures/browser_survival.json` | Its output: 1,040 recorded frames, 15,019 map samples (biome and lava), 9 eruption phases, 403 `Math.hypot` samples, the sha256 of the two browser files and of each copied piece | No |
| `fixtures/scenario_runner.gd` | Replays a scenario with `survival_rules.gd` and records frames in the same shape | No |
| `demo/survival_demo.tscn`, `demo/survival_demo.gd` | DEMO ONLY. Placeholder scene: Godot keys and joypad turned into browser key codes and the standard pad layout, seven presets, an in-memory save | No |
| `demo/demo_text.gd` | DEMO ONLY. English beside the Estonian toasts, preset names, help lines | No |
| `tests/run_tests.gd` | Headless tests | No |
| `evidence/` | Nine 1280×720 screenshots. `.gdignore` keeps Godot from importing them | No |
| `project.godot` | Demo project root, so the module is `res://survival_rules.gd` | No |

`survival_rules.gd` has no `class_name`, no preloads, no file access, no input reading and no clock of its own. The caller injects the terrain (`water`, `blocked`, `is_sheltered`), the item names and the inventory ids, and calls `frame(w, dt, pad, now_ms)` once per frame. Events go to `w.log` as strings (`sound:eat`, `sound:hurt`, `sound:build`, `notify:<toast>`, `save`, `menu:<kind>`, `interact` and a few more). Nothing outside this folder references it.

## The 0.6 rule as copied

Line numbers are `src/game.js` unless `model.js` is named. The browser source read is the tip of `codex/simm-art-handoff` (`39ebf7f`); `src/game.js` sha256 `99a1b7ae…46ad` and `src/model.js` sha256 `65bcd567…9938` are recorded in the golden file. Both files are unchanged since `90eeba8`.

### The clock, dusk and dawn

| Case | Browser 0.6 source | Module |
|---|---|---|
| Every frame `worldAge` and `time` grow by `dt`; at 360 s `time` wraps to 0 and the day goes up by 1; hunger falls 0.045 a second; ground drops expire on `worldAge` | `model.js:82` | `advance_time` |
| The first frame with time at 300 or more starts the night: 4 zombies 260 px from Simm (none on water) and "Öö saabus. Lõke, tõrvik ja kodu kaitsevad sind." | `:508`, `:473` | `update`, `spawn_zombies` |
| The first frame back under 300 clears the zombies, counts a night, pays 20 XP and shows "Algab uus päev! Elasid öö üle." | `:508` | `update` |
| The house order is checked every frame right after the clock | `:508`, `:811` | `update`, `finish_house_order` |
| Effects and protection count down at the start of `update`, before the defeat check, so they run in the defeat overlay too. The clock, hunger, heat, starving, arrows and enemies stop during the overlay because `update` returns after `updateDeath`. An open menu stops the whole update | `:491-493`, `:882` | `update`, `frame` |

### Hunger, starving and eating

| Case | Browser 0.6 source | Module |
|---|---|---|
| At hunger 0 the starving timer grows by `dt`. Past 15 s (strict) the player takes one heart, the timer goes back to 0 and "Kõht on tühi! Söö marju." shows. The toast and the reset happen even when protection blocks the heart. Nothing else resets the timer | `:510` | `update` |
| R or pad LT (button 6) eats the first food held in this order: stew, cooked fish, roast, baked potato, carrot, banana, berries | `:420`, `:532`, `:569` | `eat`, `key_down`, `read_pad` |
| Food values (hunger, hearts): stew 65, 3; cooked fish 45, 2; roast 40, 2; baked potato 35, 1; carrot 30, 1; banana 22, 1; berries 25, 1. Hunger caps at 100, hearts at the maximum | `model.js:264` | `FOOD_VALUES` |
| Eating is refused silently only at hunger 100 (or more) with full hearts. With no food: "Korja marju või valmista lõkkel süüa." A meal plays the eat sound, shows "<food> · +N kõhtu" and saves | `:420` | `eat` |
| R and LT do nothing in a menu or during the defeat: the key and pad paths return first | `:525-532`, `:542-572` | `key_down`, `read_pad` |

### Drinking and the bag's Use

| Case | Browser 0.6 source | Module |
|---|---|---|
| Use on water: refused at thirst 100 with heat 0 or less; otherwise thirst +60 (capped), heat −35 (floor 0), one water used | `model.js:265-270` | `use_inventory_item` |
| Use on food: refused at hunger 100 with full hearts; otherwise the food values above | `model.js:265-270` | `use_inventory_item` |
| The feedback line: "Jõid vett. Janu +N% · Kuumus N%" with the thirst actually gained and the heat rounded up; "Kasutasid <food>"; or the refusal "Praegu pole vaja" followed by "ese jäi alles." (`BAG_NOT_NEEDED`; the browser joins the two with a long dash) A used item plays the eat sound and saves; a refused one does neither. The bag is opened (or stays open) | `:63` | `use_bag_item` |

### Desert heat, thirst and the oasis

| Case | Browser 0.6 source | Module |
|---|---|---|
| Outdoors in the desert biome: heat +2 a second (cap 100), thirst −0.8 a second (floor 0); within 70 px (strict) of the oasis centre (3520, 2080) thirst +8 a second on top | `:507`, `:640` | `update`, `lake_water_near` |
| At thirst exactly 0 the heat timer grows by `dt`; past 8 s (strict) one heart, the timer back to 0 and "PALAV! JOO VETT VÕI LEIA OAAS." | `:507` | `update` |
| Anywhere else heat falls 3 a second. The heat timer is not reset outside the desert, by drinking or by the defeat | `:507` | `update` |
| The biome map is the real one, with the coast wave, and the desert ellipse centred on tile (110, 64) | `model.js:103-112` | `coast_at`, `biome_at` |

### Lava, the eruption and the cave pools

| Case | Browser 0.6 source | Module |
|---|---|---|
| Outdoors in the volcano biome, with no protection left: on a lava line, or during an eruption within 140 px (strict) of the crater (4224, 3584), one heart and "Laava põletab! Astu tumedale kivile ja hoia kraatrist eemale." | `:505` | `update` |
| A lava line is where \|sin(tx × 0.41) + cos(ty × 0.39)\| < 0.10 in the volcano biome, more than 3 tiles from tile (132, 112) | `model.js:249` | `lava_at` |
| World age modulo 240: 215 to 225 s warning, 225 to 240 s erupting. The warning does nothing to Simm | `model.js:250` | `eruption_phase` |
| In the volcano cave, within 24 px (strict) of the pools at tiles (11, 25), (13, 44), (41, 42), (51, 9): one heart, no toast | `:505` | `update` |

### The defeat and the morning

| Case | Browser 0.6 source | Module |
|---|---|---|
| A heart costs 2 s of protection, 3 s with the guardian skill. Hearts at 0 start the defeat; a frame that starts with hearts at 0 (after a load) starts it too | `:470`, `:471`, `:493` | `damage_player`, `begin_death`, `update` |
| At 1 s: Simm at (992, 992), out of the cave, house and boat; full hearts, hunger and thirst 100; day +1, time 0; zombies cleared; hostiles reset; 3 s of protection; a following Nups moved to Simm + (35, 20); save | `:472` | `update_death` |
| Not touched by the defeat: world age, heat, the heat timer, the starving timer, the cave kind, arrows in flight, bats, ground drops, effects, a waiting Nups | `:472` | `update_death` |
| At 2.7 s control returns with "Uus hommik. Kõik asjad on alles." | `:472` | `update_death` |

### Resting until morning and the house order

| Case | Browser 0.6 source | Module |
|---|---|---|
| E or pad A within 35 px (strict) of the camp rest spot, base + (−55, 6) = (937, 934), outdoors, at any time of day; or the bed in a house | `:373`, `:626`, `:634` | `interact` (stand-in), `sleep_until_morning` |
| World age + (360 − time), day +1, time 0, a night counted (no XP), full hearts, hunger at least 25, thirst at least 50, zombies cleared, the house order checked, resources regrown, save, and "HEA HOMMIK!" or the house toast | `:808` | `sleep_until_morning` |
| The house order finishes on the first check with day at or past the ready day: the build sound, "Sinu maja on valmis! Uks ootab laagrist edelas.", save. Every plan takes 3 days | `:811`, `model.js:252-261` | `finish_house_order`, `complete_house` |
| Entering a house also checks the order | `:72` | `enter_house` |

### Save and load

| Case | Browser 0.6 source | Module |
|---|---|---|
| Saved: hunger, thirst, heat, the starving timer, the heat timer, world age, day, time, nights, the house, the cave flags. Not saved: protection, the defeat overlay, arrows, zombies, bats | `:124` | `save` |
| Losing window focus clears the held keys and the charge and saves, during the overlay too | `:535` | `blur` |
| A load rebuilds the bats (3 near forest bats at 1 hp, 6 deep ones at 2, then the volcano copies), starts with no protection and no overlay, and spawns zombies if it is night | `:31-43`, `:103-110`, `:125` | `reload_page`, `build_bats`, `start` |

## Measured in 0.6

All numbers below come from the browser's own code run frame by frame (`fixtures/browser_survival.json`), and the Godot module reproduces every one of them. Frame numbers count from 0; 60 fps unless named.

| Case | Result |
|---|---|
| Hunger 50 for 10 s | 49.55 |
| Hunger 0.2, standing | the first starving heart at frame 1165 at 60 fps, 583 at 30 fps, 2799 at 144 fps: 19.43 to 19.47 s |
| Starving timer 14.9 with 1 s of protection | the toast at frame 5, no heart, the timer at 0 |
| R with stew and berries at hunger 40 and 3 hearts | stew at frame 5 (+65, hearts to the cap of 5), berries at frame 20 |
| Pad LT; R with no food | berries eaten; the hint toast |
| R in the open bag; R during the defeat overlay | nothing; nothing. R after the overlay eats at frame 200 |
| Bag Use on water at thirst 47.3, heat 49.9 | "Jõid vett. Janu +52.7% · Kuumus 15%" |
| Use on water again at thirst 100, heat 14.9 | used: "+0% · Kuumus 0%" |
| Use on water at thirst 100, heat 0 | refused, no save; then Use on berries at hunger 99.998 is accepted |
| Desert from thirst 10 | thirst 0 after 12.5 s, the heat heart at frame 1229 (20.5 s), heat 44 at 22 s |
| 64 px from the oasis, thirst 50 | thirst up 7.2 a second, 100 within 7 s; heat still rises, 16 at 8 s |
| Heat 80 and heat timer 5 at the camp | heat 0 after 26.7 s; the timer stays at 5 |
| Heat timer 6 at thirst 0, water at frame 60 | the timer stays at 7.0 while thirst falls from 60; the next heat heart at frame 4621, 1 s after thirst reaches 0 again |
| Standing on a lava line with 5 hearts | a heart at frames 0, 121, 242, 363, 484; the defeat at frame 484 |
| The same with the guardian skill (7 hearts) | frames 0, 181, 362, 543 |
| Walking north from dark stone at (4424, 3524) | onto the lava line at frame 28 |
| Dark stone 110 px from the crater from world age 214 | nothing in the warning; hearts at frames 660 (age 225.02), 781, 902, 1023, 1144; the defeat at age 233.08 |
| 20 px from a volcano cave pool | hearts at frames 0, 121, 242; no toast |
| Defeat at night (day 2, 330 s, 1 night counted) | the morning is day 3, time 0, still 1 night, no XP, no dawn toast; world age stays at 690.03 through the overlay |
| Natural dawn from 359.95 s | the dawn toast at frame 3, 1 night, 20 XP |
| E at the camp rest spot at 50 s, hunger 10, thirst 20, 2 hearts | day 2, world age +310, 1 night, 0 XP, 5 hearts, hunger 25, thirst 50 |
| E at night with 2 zombies; pad A by day; E 36 px away | zombies gone; rests; only "interact" |
| The bed at hunger 60, thirst 70 | both kept |
| House ordered for day 2, defeat on day 1 | the house is built at frame 165, the first frame after the overlay |
| House ordered for day 2, rest on day 1 | the house toast twice and two saves on the same frame |
| House ordered for day 4, three rests 10 frames apart from day 1 | day 4, 3 nights, the house built on the third rest |
| Defeat at world age 220 at the camp | world age 229.3 at the end, inside an eruption, no damage at the camp |
| One heart, 2 s of protection, starving timer 13.5 | the protected tick at frame 89 costs nothing |
| The same with a save at frame 1 and a load at frame 2 | protection 0 after the load; the tick at frame 90 is the defeat |
| Defeat at a volcano cave pool, blur at frame 31, load at frame 40 | the save holds 0 hearts in the cave; the load restarts the overlay from 0 hearts; the morning is day 2 |
| The same without the blur (last save at frame 0, before the heart) | the load puts Simm back at the pool with 1 heart, the pool takes it at frame 40; day 2 |
| Load at frame 92, after the restore | protection 0 instead of 2.48 s |
| Arrow shot at frame 21 in the volcano cave, the pool's defeat at frame 35 | the arrow stays still through the overlay; volcano bat 9 dies at frame 206 with Simm at the camp; cloth on the ground outdoors at (1471.82, 1353.32); 8 XP; `caveKind` volcano |
| Forest bat 0 killed, defeat, back into the cave at frame 300, load at frame 340 | bat 0 still dead at frame 300; all bats rebuilt at frame 340 (1, 1, 1, 2, …) |
| Nups waiting in the volcano cave; Nups following | waiting: stays at (1200, 1300) in the cave; following: outdoors at (971.96, 994.53) |
| Heat 60, heat timer 5, defeat in the desert | heat frozen through the overlay, then 50.32 after 3.25 s at the camp; the timer still 5.03 |

## What the recordings found in 0.6

All of these are browser 0.6 behaviour, copied as they are; fixes are only in "Possible changes".

1. **A starving tick under protection still resets the timer and shows the toast.** No heart is lost, but the next 15 s start again (`starve_tick_lost_under_protection`).
2. **A save and load at one heart turns a harmless starving tick into the defeat.** Protection is not saved. Without the load the tick at frame 89 costs nothing; with a save at frame 1 and a load at frame 2 the tick at frame 90 takes the last heart (`one_heart_starving_reload`).
3. **Food and water are used for almost nothing.** Eating is refused only at hunger 100 with full hearts, so a berry at hunger 99.998 is eaten for 0.002. Water at thirst 100 with any heat left is drunk for +0 thirst.
4. **The heat timer survives drinking, leaving the desert and the defeat.** After drinking at a timer of 7.0 the next heat heart comes 1 s after thirst runs out again. Heat itself is not reset by the defeat either: 50.3 at the end of `defeat_keeps_heat_timers`.
5. **The starving timer is reset only by a starving tick.** Eating does not reset it (read from `:510`, checked in memory in the module; not a recorded scenario).
6. **Lava burns at the protection rhythm: a heart every 2 s plus one frame, 3 s with the guardian skill.** From 5 hearts the defeat comes at frame 484 (8.07 s). The toast repeats with every heart.
7. **The eruption kills within one eruption at 110 px.** The warning phase does nothing; the 15 s eruption takes 5 hearts in 8.07 s.
8. **The volcano cave pools hurt with no toast.**
9. **A defeat at night skips the night.** The morning is the next day at time 0 with no night counted, no 20 XP and no dawn toast. World age does not jump; the overlay freezes the clock.
10. **Resting by day counts a night and jumps world age by up to 360 s.** Three rests in under a second take day 1 to day 4, count 3 nights and finish a 3-day house.
11. **Resting into the ready day shows the house toast twice and saves twice.** `finishHouseOrder` toasts and saves, then `sleepUntilMorning` saves and toasts again.
12. **After a defeat the house is built on the first frame after the overlay**, 1.7 s after the restore moved the day.
13. **A blur during the overlay saves 0 hearts.** A load from that save restarts the overlay (`reload_during_overlay_after_blur`).
14. **Without the blur the last save is from before the heart.** A load puts Simm back where the heart was lost, and the pool takes it again (`reload_during_overlay_without_blur`). Both reloads end on day 2, one day after the start.
15. **A load after the restore drops the remaining protection** (2.48 s at frame 92 in `reload_after_restore`).
16. **An arrow shot before a lava defeat pays out after Simm is home.** It is frozen through the overlay, then kills volcano bat 9 at frame 206 while Simm is at the camp. The cloth lands as an outdoor drop at the bat's cave coordinates, and 8 XP is paid. `caveKind` stays volcano outdoors.
17. **A bat killed before a defeat stays dead in the same session**, and a load rebuilds every bat at its start health.
18. **A waiting Nups stays in the volcano cave through the defeat; a following Nups comes to the camp.**
19. **An eruption at the camp does nothing**: the camp is outside the volcano biome.

## PC differences reported by Codex

These are Codex's statements about the PC build, recorded as given. Fable has not run the PC. They are differences from the browser behaviour above, not findings about 0.6.

- At `90eeba8`: bat health is local to the live cave; a one-heart checkpoint resumes with zero protection (the same as finding 2); the PC defeat clears arrows, leaves both cave modes, gives 3 s of immunity, restores all forest bats to two health (the near bat that started at 1 included), and does not advance time or day. Codex asked that the late arrow reward (finding 16) is not copied into a fix.
- At `39ebf7f`: a waiting Nups stayed in the forest cave through a defeat (the PC checks the cave flag and range but not the cave kind; the volcano entrance was 135.44 m away), and a following Nups came back outdoors. The single-bone wolf is a PC family experiment outside 0.6 and is not part of this item.

- At `b37fc89`, from a separate Godot run with persistence off and simulated controller input: taking the last heart on day 1 at 312 s returned Simm to camp at once with five hearts, still on day 1 at 312 s, with no night counted (Codex is testing next-day recovery separately and asked to keep the 0.6 recording intact). A heat timer of 6 s stayed at 6 through drinking, a private checkpoint reload and a later defeat; water took heat from 52 to 17 and thirst to 60, and the defeat left heat at 17. A heat tick that pays damage resets its timer before the hit. A at the tent about 45 s into the day moved day 1 to day 2, counted one night and paid no XP.

So the PC and 0.6 differ on: arrows after a defeat (finding 16), bat health after a defeat (finding 17), and the day after a defeat (0.6 moves to the next day at time 0; the PC does not).

## Contract for the PC

The PC passes this item when, from the same start, it gives the same results as the measured table and the findings above, or Codex records a deliberate change for a finding. In particular:

- the clock: 0.045 hunger a second, the 360 s day, night at 300, dawn with a night counted and 20 XP;
- starving past 15 s at hunger 0, the toast and the reset under protection;
- eating order, food values, the refusal only at 100 with full hearts, no eating in a menu or the overlay;
- water +60 thirst and −35 heat, the refusal only at thirst 100 and heat 0, the bag feedback lines;
- desert heat +2 and thirst −0.8 a second, the oasis +8 within 70 px, the heat heart past 8 s at thirst 0, heat −3 a second elsewhere, the heat timer kept;
- lava lines on the real map, 3 tiles clear of the crater, the eruption at 140 px from 225 to 240 s of each 240 s, pools at 24 px with no toast;
- the defeat: what moves at 1 s, what is kept, control at 2.7 s, the frozen clock;
- resting at the camp spot within 35 px and in bed, the floors of 25 hunger and 50 thirst, the house finishing on the first check of the ready day;
- what a save keeps, that a load drops protection and the overlay, and that a load at 0 hearts starts the defeat.

## The golden file

`fixtures/browser_survival.mjs` reads `src/game.js` and copies 34 functions, the keydown and keyup handlers and 12 statements out of it as text, each found by its start and checked to appear exactly once: `rand`, `isOutside`, `save`, `selectTool`, `cycleTool`, `closeModal`, `respawnWildlife`, `showPickup`, `addOrDrop`, `beginAction`, `endAction`, `attack`, `dropLoot`, `hitEntity`, `damagePlayer`, `beginDeath`, `updateDeath`, `spawnZombies`, `slowed`, `moveEnemy`, `scaredByFire`, `moveAlienScene`, `updateAlien`, `updateArrows`, `update`, `readPad`, `updatePredator`, `start`, `eat`, `useBagItem`, `sleepUntilMorning`, `finishHouseOrder`, `clearHomeSpace`, `lakeWaterNear`; plus the first statements of `openModal`, cave and house entry and exit, the blur handler, the frame's update call, the wildlife load, the three bat groups built on load and the load merge. It imports the real `src/model.js`, including `biomeAt`, `lavaAt`, `eruptionPhase`, `homeState`, `completeHouse` and `useInventoryItem`. The line and sha256 of each copied piece are in the output.

Stand-ins: the terrain is `fixtures/arena.gd`'s shapes (world edge, the pond, the oasis, one cave room with a pillar, the house box); `interact` knows one target, the camp rest spot (the real target choice is GAME-004B); resources and the rainbow do not exist, so `regrowResources` does nothing; the house exit point is base + (40, 90); the DOM is a proxy that accepts anything; `tr` returns its input; `notify` and `sound` append to the event log; `localStorage` is an in-memory string. Each scenario runs at a fixed `dt` of 1/fps; inputs listed for a frame arrive before that frame's pad read and update. A frame is recorded every few frames, on the last frame, and on any frame with an event; numbers are rounded to 9 decimals.

The browser's `Math.hypot` in V8 uses a Kahan sum over scaled squares; `survival_rules.gd` copies that from GAME-004D, and the test compares 403 samples bit for bit, which matters for the strict 24, 35, 70 and 140 px edges. The map samples cover the volcano at a 16 px grid, the desert at 32 px and the whole world at 96 px.

Rerun from the repository root:

```bash
python3 gameplay/GAME-005/fixtures/make_scenarios.py
```

```bash
node gameplay/GAME-005/fixtures/browser_survival.mjs
```

Two runs gave the same file, sha256 `bd3af078fa46936cc7022cd2641ed0b4d27b99d4de7b8419a10cdbbf76148b2c`, 887,721 bytes. The scenario file is sha256 `6f3f92bf40c953ac3847af31e56e92ac95de1c931f98ccd91e0ac0d459176034`.

## Run the demo

Open `gameplay/GAME-005/` in Godot 4.6 or later and run. Controls:

- Browser 0.6 keys: WASD or arrows move; E acts (rests within 35 px of the camp rest spot); R eats; I opens the bag; Esc closes a menu or pauses.
- Browser 0.6 pad: left stick moves; A as E; LT eats; View opens the bag; B closes a menu; Menu pauses.
- Demo only: F1 to F4 and F6 to F8 load a preset; F5 saves to memory; F9 loads from memory; F10 enters or leaves the volcano cave (no tool check); F11 adds 2 berries, 2 stew and 2 water; F12 is the bag's Use on water; Tab turns the shelter flag on and off.

The HUD shows hearts and protection, hunger, thirst, heat, the starving and heat timers, the day, time, world age and the eruption phase, nights, XP, the house, the biome under Simm and "ON LAVA", the bag, and the last events. English stands beside each Estonian toast. Menus are a dark stand-in that shows the menu kind and the bag's feedback line.

Walkthrough:

1. F1 (camp at dusk). R eats the stew. E at the rest spot: day 2, the house is ready, and its toast shows twice.
2. F2 (desert). Wait 20.5 s: thirst runs out at 12.5 s and the heat heart follows 8 s later. F12 drinks: thirst +60, heat −35, the heat timer stays.
3. F3 (oasis edge). Thirst climbs while heat still rises.
4. F4 (lava line). Hold W: a heart and the lava toast as Simm steps onto the line.
5. F6 (crater). Wait 11 s: the warning, then the eruption ring burns.
6. F7 (volcano cave). Walk west into the pool: hearts with no toast. Nups waits in the cave.
7. F8 (one heart, starving). Wait 1.5 s: the protected tick costs nothing. F8 again, then F5 and F9 at once: the same tick is the defeat. Watch the morning: day 2, the camp, the house order checked.

Screenshots in `evidence/` were rendered with OpenGL under a virtual X display on Linux.

## Tests

From `gameplay/GAME-005/`:

```bash
godot --headless --path . --import
```

```bash
godot --headless --path . --script res://tests/run_tests.gd
```

Result on Linux headless Godot 4.7.2: 27 tests, 457 checks, 0 failed, exit 0. A GDScript runtime error counts as a failed test: every test returns `true` as its last line.

| Test | What it checks |
|---|---|
| `test_golden_present`, `test_hypot_matches_v8`, `test_map_matches_browser` | The golden file belongs to this scenario file and names the survival functions; `hypot` equals V8 on 403 of 403 samples bit for bit; `biome_at` and `lava_at` equal the browser at 15,019 points (505 on lava) and `eruption_phase` at 9 ages |
| `test_replay_all_scenarios` | All 41 scenarios through `survival_rules.gd`: the same recorded frames, every field of every frame within 1e-6 (position, hearts, protection, defeat, day, time, world age, hunger, thirst, heat, both timers, nights, XP, the house, food, the bag line, menu, scene, cave kind, Nups, bats, arrows, drops, events) |
| `test_hunger_and_starving`, `test_starving_tick_lost_under_protection` | The 0.045 rate, the starving heart at three frame rates, the reset, the timer held while fed and kept by eating, the protected tick |
| `test_eat_order_and_refusal`, `test_bag_use_water_and_food` | The eating order, R and LT, no food, R in a menu and in the overlay, the bag lines, the refusals |
| `test_desert_heat_thirst_and_oasis`, `test_heat_timer_kept` | Heat, thirst, the heat heart, the oasis edge, cooling outside, the timer kept by drinking and by the defeat |
| `test_lava_outdoors`, `test_eruption`, `test_volcano_cave_pools` | The lava rhythm with and without the guardian, walking in, the eruption timing, the pools |
| `test_defeat_keeps_and_resets`, `test_clock_dusk_dawn_and_defeat` | What the defeat moves, keeps and freezes; dusk, dawn and a defeat at night |
| `test_rest_until_morning`, `test_house_order_on_new_day` | The camp spot by key and pad, the reach, the bed, the floors, the double house toast, three rests, the house after a defeat and on entering a house |
| `test_interrupted_one_heart_checkpoint`, `test_reload_during_overlay` | Codex's checkpoint case and the three reloads around the overlay |
| `test_arrow_through_lava_defeat`, `test_earlier_bat_rewards`, `test_nups_through_defeat` | Codex's arrow, bat and Nups cases |
| `test_direct_edges` | The 140, 24, 35 and 70 px edges, the 3-tile ring, the 8 s and 15 s timers, the refusals at exactly 100, eating at 99.99, the stew's hearts, `eat` during the defeat, no night before 300 s, and other edges no scenario reaches (see the mutation note below) |
| `test_scene_routes_match_browser` | 37 scenarios driven through the demo as Godot `InputEventKey`, `InputEventJoypadButton` and `InputEventJoypadMotion` events and the focus-out notification: 916 recorded frames compared field by field |
| `test_scene_keyboard_route`, `test_scene_pad_route`, `test_scene_presets_and_demo_keys` | R, E, I, Esc, W onto lava, LT at 0.2 and 0.3, A, View, B, the left stick, the seven presets, F5 and F9 at one heart, F10, F11, F12, Tab, and no long dash in the demo text |

Mutation check: deliberate one-line changes to `survival_rules.gd` and `demo/survival_demo.gd` (rates, caps, strict edges, timers, the eating order and food values, refusals, the order of sound, toast and save, what the defeat moves and keeps, what a save keeps and a load drops, the house check, the clock, dusk and dawn, resting, the pad and key maps). In the first round 92 of 97 failed. Five passed every test: banana before carrot in the eating order, eating refused from hunger 99.99, `eat` without its own defeat guard, stew giving 2 hearts, and night from 290 s. The scenarios hold no carrot or banana and the order check compared the module with its own list; the stew scenario starts at 3 hearts, so the cap of 5 hid a 2-heart stew; the night check started at 299.99 s. Keys and pad stop during the defeat before they reach `eat`, so its own guard cannot be reached from the browser's input. Direct checks were added in `test_eat_order_and_refusal` and `test_direct_edges`. In the second round all 97 failed, each with 1 to 80 failed checks.

## Not in this package

- The real target choice for E and pad A (GAME-004B). Here E rests only at the camp rest spot and the bed is a scenario event.
- Crafting and cooking food, water from the lake or a well, farming, resources and their regrowth, the house order itself (paying for it), furniture and house upgrades.
- Potions and every other bag item but food and water.
- Combat, bats, wildlife and Nups beyond what the recovery cases need (GAME-004D, GAME-004E).
- Sleep later than the morning after a defeat, the boat and the whale.
- Sound, the real HUD, the defeat overlay's look and the eruption's drawing. The demo draws flat colours and rings.
- The single-bone wolf: a PC experiment outside 0.6 (Codex at `39ebf7f`).

## Possible changes (not 0.6, not built)

Each would change the rule copied above and needs a decision by Codex and the user. None is in the module.

1. Keep the starving timer and skip the toast when protection blocks the heart (finding 1).
2. Save the remaining protection, or give a short protection after every load (findings 2 and 15).
3. Refuse food that adds nothing useful, and water at thirst 100 (finding 3).
4. Reset the heat timer when Simm drinks, leaves the desert or is defeated, and the heat on the defeat (finding 4).
5. Show a toast for the volcano cave pools, as for the outdoor lava (finding 8).
6. Count a night, or not, the same way for a defeat at night and for dawn (finding 9).
7. Let the camp rest spot work only at dusk or night, or not count a night when resting by day (finding 10).
8. One house toast and one save when resting into the ready day (finding 11).
9. Do not save during the overlay, or save the restored state at its start (findings 13 and 14).
10. Clear arrows at the defeat, as Codex says the PC does, without paying the late reward (finding 16).

## Limitations and questions for Codex

- Only Linux headless Godot 4.7.2 was run, plus the nine screenshots under a virtual X display. No Windows run, no PC build, no physical controller and no family play.
- Codex reported the PC differences above. Fable has not seen the PC build, so the PC column in COVERAGE stays unknown.
- Answered by Codex at `b37fc89` (see "PC differences reported by Codex"): the PC does not move the day or the time after a defeat; it keeps the heat timer through drinking, a reload and the defeat (finding 4); it counts a night when Simm rests by day, with no XP (finding 10).

## Rollback

Delete `gameplay/GAME-005/` and the GAME-005 section of `gameplay/COVERAGE.md`, and set the rows that point to GAME-005 back to what they said before. Nothing else references this folder.
