# Gameplay coverage

One row per rule. "Linux headless" is the result of the item's own tests in a Linux container with Godot 4.7.2. It is not a PC, Windows, controller-hardware or family-play result. "PC" stays unknown until Codex confirms it on the PC, and then quotes Codex's report. Fable has not run the PC.

## Player paths

Asked by Codex at `8db54e0`: for each slice, a short path with normal starting conditions, controller steps, what the player sees, demo-only shortcuts and gaps, with a reproducible fresh start through the first night and the first upgrade first. The fresh start is below; each slice's own path closes its section. Buttons are the browser 0.6 standard pad: A, B, X, Y, LB, RB, LT, RT, View, Menu, the D-pad and the left stick.

### Fresh start through the first night and the first upgrade (browser 0.6, recorded)

What was run: `gameplay/GAME-005C/fixtures/fresh_start_path.cjs` played this route in browser 0.6 in headless Chromium on Linux with a synthetic standard pad and no save, and wrote `fresh_start_path.json` (19 recorded steps, no page errors). Three screenshots from that run are in `gameplay/GAME-005C/evidence/` (`browser06_fresh_*.png`). Nothing was run on Windows, the PC, a physical controller or with family. A new 0.6 game builds the same map every time (`src/game.js:28` seeds its generator with 1742), so the positions below hold for any fresh game. Times are seconds of real play in that run; the game clock stops while a menu is open.

"First upgrade" can mean two things in 0.6, and the route covers both: the first skill learned (the browser's `upgrade`, `src/model.js:80`) and the bag upgrade, the only recipe marked as an upgrade. The first house upgrade is in the bridge below, recorded from a fresh game.

- Normal start: no save. A on the title screen starts a new game. Simm stands south of the tent at (992, 992) on day 1 at 0 s with 5 hearts, hunger and thirst at 100, a 20-slot bag, the hand and the axe. The toast says "Karjon teab, kus koobas peitub. A / E suhtleb või hüppab. View / I avab menüü." The tracker says "Sinu esimene kivikirka" with wood 0/3, stone 0/3, herbs 0/1 and fibre 0/1.
- Controller steps and what the player sees:
  1. RB once selects the axe. Walk west to the tree at (897, 988). A three times: "+5 puit" and 10 XP, at 4 s.
  2. Walk to the small stones round the camp and press A at each: "+1 kivi" and 2 XP each, three by 9.5 s. Stand south of the herbs at (1057, 1078) and press A: "+3 maitsetaim" and 10 XP. From the north side A picked up a branch 22 px away instead; this was seen in a trial run of the script, and the recorded route stands south.
  3. Walk to the workbench at (1027, 928) and press A: the craft menu opens with Taimekiud focused. A makes 3 fibre (8 XP). The D-pad moves to Kivikirka; A: "Kivikirka valmis!", and Simm reaches level 2 with one skill point (42 XP; level 2 needs 35). The D-pad moves to Tõrvik; A: "Tõrvik valmis!". The tracker changes to "LEINA · Porgand: 0/3".
  4. B closes the menu. View opens the bag, and RB four times reaches OSKUSED. Vapper seikleja has the focus; A: "Õppisid uue oskuse!" and a sixth heart, at 19 s. B closes.
  5. Walk to the camp rest spot west of the tent at (937, 934); the prompt says "A / E · Puhka järgmise hommikuni". RB to the torch and wait. The clock reached 300 s after 306 s of play: "Öö saabus. Lõke, tõrvik ja kodu kaitsevad sind." Four zombies appeared on four sides about 245 px away. Hunger was 86.
  6. With the torch in hand, the four zombies stopped at 110 px and no heart was lost in 10 s.
  7. A at the rest spot: "HEA HOMMIK!", day 2 at 0 s, one night counted, no XP.
  8. The camp herbs have not grown back yet (they return 360 s of world age after picking). Pick the two herb plants north-west of the camp at (884, 818) and (888, 772) for 8 herbs. At the workbench, make Taimekiud four times (13 fibre), then Suurem seljakott (+5 pesa): "Suurem seljakott (+5 pesa) valmis!", and the bag shows 2/25, at 329 s. Simm is level 3 with a new point.
- Where each step is covered: the target for A is GAME-004B; XP, levels and the skill menu are GAME-004C; the torch and the zombies are GAME-004D; night, the rest spot and hunger are GAME-005; the craft menu, the bag upgrade and the 8 XP per craft are GAME-005C; the readiness texts in the craft rows are GAME-001.
- Other endings for the night: staying awake to 360 s gives "Algab uus päev! Elasid öö üle." and 20 XP instead of the rest (recorded in GAME-005, not on this run).
- Demo-only shortcuts: none. This is the browser game itself. The script reads the state through one line appended to the served copy of `src/game.js` (read-only getters); the pad is the only input.
- Gaps: one fixed route that met no animals; a script steered the stick, so a person will take longer; the meteor toast (GAME-004E), zombies without a torch, sound and the pointer were not checked on this run.

### First house bridge: an empty bag to the first house upgrade (browser 0.6, recorded)

Asked by Codex at `11c545c` ("Prioritize a playable bridge from an empty bag through gathering, the first night and the first house upgrade. Include actual yields, costs, controller steps and failure cases for exhausted resources, a full bag and required stations. Name any prepared state or remaining joins.") and at `e1565b5` ("Please prioritize a repeatable, short mining and materials path to the house upgrade, plus the first night and full-bag failure cases that still lack coverage. For the night compare enemy count, timing, position, torch range, health, rest and dawn without breaking the existing combat rules. Distinguish recorded browser results, isolated tests and remaining gaps.").

What was run: `gameplay/GAME-005C/fixtures/first_house_bridge.cjs` played one new browser 0.6 game from an empty bag to the large forest house in headless Chromium 158 on Linux, with a synthetic standard pad, empty localStorage and Estonian text. It wrote `first_house_bridge.json`: 44 recorded steps, 9 failure cases, 31 yield records, 51 samples of the night and no page errors. `fixtures/full_bag_case.cjs` ran the full-bag case from a prepared save and wrote `full_bag_case.json` (9 cases, no page errors). Both use `fixtures/pad_driver.cjs`, which reads the state through one line appended to the served copy of `src/game.js` (read-only getters) and plans each walk on a 16 px grid with the game's own `blocked` and height tests, keeping 190 px from the homes of wolves, bears, jaguars, trolls and polar bears. Five screenshots are in `gameplay/GAME-005C/evidence/` (`browser06_bridge_*.png` and `browser06_full_bag.png`). Nothing was run on Windows, the PC, a physical controller or with family.

Times are game seconds on the day's clock, which stops while a menu is open. The whole run took 554 s of real play. 235 s of that was waiting at the rest spot for nightfall and 60 s was the night; resting instead would skip both.

Prepared state: none in the bridge. The full-bag case starts from a prepared save, described below.

#### The route

| Day and clock | Controller steps and what the player sees | Bag after |
|---|---|---|
| Day 1, 0 to 15 s | A on the title screen. RB to the axe, A three times on the camp tree at (897, 988): "+5 puit"; one more A on the stump: 2 wood. A at three small stones ("+1 kivi" each) and the camp herbs ("+3 maitsetaim"). A at the workbench: fibre, the stone pickaxe, the torch, then fibre twice more. View, RB to OSKUSED, A on Vapper seikleja: 6 hearts | wood 2, fibre 7 |
| Day 1, 17 to 55 s | Five trees north of the camp (25 wood), then RB to the pickaxe and four rocks north and north-east of the camp (16 stone) | wood 27, stone 16, fibre 7 |
| Day 1, 62 s | Walk to within 65 px of Bronkings. Y opens the build menu, the house row is first, A: "Bronkings alustas tööd. Valmis kolme päeva pärast." The plot shows "VALMIB PÄEVAL 4" | wood 2, stone 1, fibre 1 |
| Day 1, 65 to 360 s | RB to the torch at the camp rest spot (937, 934); wait through the whole night (table below); dawn | |
| Days 2 to 4 | A at the rest spot: "HEA HOMMIK!" and day 3; A again: day 4 and "Sinu maja on valmis! Uks ootab laagrist edelas." | |
| Day 4, 5 s | A at the door (784, 1088): inside, a bed at (3, 3) and a chest at (8, 3), "Sinu kodu. Puhka voodis või sisusta tuba."; A at the way out | |
| Day 4, 6 to 78 s | Nine rocks west and south of the camp (36 stone) and ten trees south-east of it (54 wood) | wood 56, stone 37 |
| Day 4, 84 to 86 s | Y, D-pad to Sulatusahi, A: "Parem kang / ristnupud valivad ruudu. A paigaldab. B lõpetab."; A places the furnace at tile (30, 31) on the first try; B ends build mode. A at the furnace: Kiviplaat is refused (no fuel); A on the fuel button (1 wood); A twelve times on Kiviplaat: "Kiviplaat valmis!" | wood 51, stone 1, slabs 12 |
| Day 4, 100 to 129 s | Walk east to the forest cave at (2080, 928) by the north side of the wolf den: "Leidsid peidetud koopa!". A enters: "Uuri koopasaale. Väljapääs on valguskaare juures." Torch in hand while walking, pickaxe at each rock: three iron ore rocks, 3 ore each. A at the light arch to leave | iron ore 9 |
| Day 4, 142 s | Back at the furnace: one more wood of fuel (the first burnt down while away); A four times on Rauakang: "Rauakang valmis!" | wood 50, iron 4, iron ore 1 |
| Day 4, 144 s | Bronkings, Y, the house row now offers Suur metsamaja, A: ordered, ready on day 7 | wood 5, stone 1, iron ore 1, fibre 1 |
| Days 5 to 7 | A at the rest spot three times; on day 7 "Sinu maja on valmis!" again and the home is level 2 | |
| Day 7, 5 to 9 s | A at the door: the same bed and chest, and stairs at (9, 6). A at the stairs: "KORRUS 2"; A at the way out: floor 1; A again: outside | |

#### Yields and costs

- Trees: three hits give 5 wood; the stump then shows "A / E · Eemalda känd" and gives 2 wood. The route felled 16 trees and cleared 3 stumps: 86 wood. Spent: pickaxe 3, torch 2, first house 25, furnace 4, fuel 2, Suur metsamaja 45; 5 left.
- Stone: small stones give 1 each (3); a rock takes three hits with the pickaxe and gives 4 (13 rocks, 52). Spent: pickaxe 3, first house 15, furnace 12, twelve slabs 24; 1 left.
- Herbs and fibre: the camp herbs gave 3 herbs, made into 9 fibre. Spent: pickaxe 1, torch 1, first house 6; 1 left.
- Iron ore: three hits per cave rock, 3 ore each; 9 ore, four bars use 8.
- Fuel: 1 wood adds 120 s; each smelt uses 5 s; the furnace also burns 1 s of fuel per second of play (`src/game.js`, main loop). Twelve slabs used 60 s and the 57 s away at the cave left 3.3 s.
- Walking: 1,039 px to 15 wood sources, 2,044 px to 13 rocks and 843 px between the iron ore rocks in the cave.
- Simm went from level 1 to level 6. Dawn gave 20 XP; the rests gave none.

#### Failure cases on the route

| Case | Where | What the player sees | Bag change |
|---|---|---|---|
| Required station | the craft tab opened with View away from the workbench, Kivikirka, A | "Vajad meisterdamislauda." | none |
| Exhausted resource | the camp tree after three hits | a stump with "A / E · Eemalda känd"; A gives 2 wood; the tree returns 1,080 s of world age after felling (at 1083.8) | +2 wood |
| Missing materials | the house row at Bronkings with 2 wood and 7 fibre | "Puudu: 23 Puit, 15 Kivi" | none |
| Wrong tool | the axe at a rock | "Vali kirka." | none |
| A villager in the way | A at the tree at (1122, 893), 67 px north of Bronkings | Bronkings' menu opens instead of the axe (GAME-004B target choice); B closes it and the route takes another tree | none |
| Too far from Bronkings | the house row at the workbench, 89 px from him | "Vii materjalid Bronkingsile laagris." | none |
| A second order | the house row again after ordering | "Ehitus valmib päeval 4" | none |
| Station without fuel | Kiviplaat at the new furnace | "Lisa jaama kütust." | none |
| Fuel burnt while away | the furnace after the cave trip | 3.3 s of fuel left and no message; one more wood is needed for the bars | 1 wood for fuel |

#### The full-bag case (prepared state)

Prepared state, named as Codex asked: a new game saved by the game itself (its own save on `visibilitychange`), with only `state.inventory` replaced by 20 wood, 19 fibre, 2 herbs and one each of 17 other items, so 20 of 20 slots are used. The page was then reloaded with that save ("Tere tagasi, Simm!").

1. The axe on the camp tree: the 5 wood are dropped at the tree with the bag-full drop message (`addOrDrop`), and the drop is kept for 600 s of world age (until 605.2).
2. A at the drop: the stump on the same spot is chosen first, and its 2 wood are dropped too.
3. A again: "Seljakott on täis." Nothing is picked up.
4. Taimekiud at the workbench: "Seljakott on täis. Tee ruumi või kasuta hoiukasti." No herb is spent.
5. LT eats the roast ("Küpseliha · +40 kõhtu"): 19 of 20 slots. A at the drop: "Korjasid oma asjad üles." and 5 wood back in the bag.
6. The next tree: 5 more wood fit the part-full stack (25 to 30 wood is still 2 slots).
7. Two rests, to world age 361.2 and 721.2: the 2-wood drop is gone after 607.1.

PC, as Codex reported at `a575394`: with 20 stacks, two attempts at a ripe garden bed left the crop untouched; placing a furnace freed a slot and one harvest gave four potatoes and 10 XP; an earlier full-bag fishing run kept the fish on the ground until a slot was free. The exact wood and stump order is still to be tested on the PC.

#### The first night: browser 0.6 against the PC

| | Browser 0.6, recorded in this run | PC, as Codex reported at `e1565b5` and `a575394` |
|---|---|---|
| Nightfall | the clock passed 300 s; "Öö saabus. Lõke, tõrvik ja kodu kaitsevad sind." at 300.6 s | 300.25 s; the evening toast asked for a torch already in hand |
| Enemy count | 4 zombies | 2 zombies (`e1565b5`); 2 again on the first natural night near a berry bush (`a575394`); four against two is open |
| Position | one east, south, west and north of Simm, 245 px away at 300.7 s; `spawnZombies` places them 260 px out, which is 8.1 m at 32 px per metre (the scale at which 110 px is Codex's 3.4375 m) | 20.56 m and 21.06 m |
| Approach | 23 px/s; at 110 px by 306.6 s | the closest was 13.38 m after ten seconds |
| Torch range | all four stayed 109 to 112 px from Simm from 306.6 s to dawn (51 samples) | radius 3.4375 m; at `e1565b5` neither zombie reached it; at `a575394` the closest kept turning back at 3.43 m, and equipping the torch again after putting it away restored the distance |
| Health | 6 of 6 hearts all night; hunger 86 at nightfall, 84 at dawn | all six hearts kept (`e1565b5`); putting the torch away cost one heart (`a575394`) |
| Rest | not used at night in this run; on the fresh-start run A at the rest spot at night gave "HEA HOMMIK!", day 2 and no XP | A rested until day 2 with no bonus XP |
| Dawn | staying awake to 360 s: "Algab uus päev! Elasid öö üle.", 20 XP (55 to 75), the zombies removed, one night counted | dawn removed the enemies and gave 20 XP (`a575394`) |

On the PC, Codex's `a575394` run shows the torch turning a zombie back at 3.43 m; the zombie count and the spawn distance stay open. Arithmetic from Codex's `e1565b5` numbers, not a PC run: if the zombie that started at 20.56 m is the one at 13.38 m ten seconds later, it moved 0.72 m/s, which is 23 px/s at 32 px per metre and the same speed as in 0.6. At that speed it reaches 3.4375 m about 24 s after nightfall, so a ten-second window cannot show the torch. Opinion: a PC check of the torch needs about 25 s after nightfall, or zombies placed 260 px (8.1 m) out as in 0.6. The 0.6 combat rules are unchanged by this run; it only reads them.

#### Recorded, isolated and still open

- Recorded in browser 0.6: everything in the tables above, from a fresh game (the bridge) and from one prepared save (the full-bag case), with the synthetic pad as the only input.
- Isolated tests, Linux headless Godot against golden files recorded from the browser's own code: the house order, completion, entry, floors and placement (GAME-005C, G5C-01 to G5C-43); the furnace, fuel and smelting (GAME-005B); the night, rest, dawn and hunger (GAME-005); zombies, the torch and damage (GAME-004D); which thing A acts on (GAME-004B); XP and skills (GAME-004C). They replay the rules from prepared states. They do not show that a player can reach those states; the bridge does.
- Still open:
  - The route is a script that knows the map and avoids predator homes. A person will take longer and may meet the wolves. In a development run, before the route kept away from homes, the wolf at (1280, 1024) chased Simm at the tree at (1255, 1005), 31 px from its home, and Simm was defeated; that run is not in the JSON.
  - Bats in the forest cave hurt Simm while the pickaxe is in hand. Development runs lost one to four hearts there; in the recorded run Simm held the torch while walking and kept 6 hearts, with bats 30 px away at the second rock. A troll stood 394 px from the cave entrance and did not come near.
  - Not on this route: skeleton ore and trading with Karjon or Salty (the PC route used both), chests, the bed, the night without a torch, a defeat, a reload part way, the third house plan (glass and crystal), sound, the pointer and the menus' layout.
- Short path: in 0.6 each house can be ordered as soon as its materials are in the bag, and rests pass the three days. This run ordered the first house at 62 s on day 1 and the large one at 144 s on day 4, and entered the large one on day 7. Codex's PC route bought the first house on day 7 and reached the large house on day 37, which Codex called "a test outcome, not a requirement".
- Demo-only shortcuts: none in the bridge. The full-bag case uses the prepared save above.

## GAME-001: crafting readiness

Module: `gameplay/GAME-001/readiness.gd`. Tests: `gameplay/GAME-001/tests/run_tests.gd`. Spec: Codex coordination notes `e081307` and `0fb8bad`. GDD means `docs/GAME-DESIGN-DOCUMENT.md` on Codex's branch.

PC column source: Codex's review at `52a56ac`. Codex ran Windows Godot 4.7.2 in a local no-save preview with synthetic input and a separate scratch checkpoint, using the PC's own implementation against its live progression and menu. Codex's limits: the evidence applies only to the matching PC cases, with no claim for hardware, timing, full parity or this demo running on Windows. B and checkpoint reload also passed there.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G1-01 | The row, the details panel, focus moves and confirm show the same reason for a recipe | Codex `0fb8bad`; GDD "Ühine menüüraam" | `test_one_shared_result` (7 scenarios × 4 places × 2 fuel states × 8 recipes) | pass | unknown: not reported as a separate PC check |
| G1-02 | `recipe_reason` is asked first and a non-empty message is returned unchanged | Codex `0fb8bad` | `test_contract_order` | pass | pass per Codex: missing bench and fuel kept their own messages |
| G1-03 | Empty `recipe_reason` and false `can_craft` return "Seljakott on täis. Tee ruumi või kasuta hoiukasti." | Codex `0fb8bad`; `src/game.js:267` | `test_contract_order` | pass | pass per Codex: C2, C3 and C6 blocked (message text not quoted in the report) |
| G1-04 | The module registers no class, loads nothing, touches no files and changes neither state nor context | Codex `0fb8bad` | `test_module_is_read_only` | pass | not applicable: the PC uses its own implementation. Codex reviewed the exported query as text and said it meets the requested order and scope |
| G1-05 | Fibre fit with 20 slots, stacks of 20, one herb to three fibre, bag paid first: C1 fits, C2 no, C3 no, C4 fits, C5 fits, C6 no | Codex `0fb8bad`; GDD section 5; `src/model.js:3`, `:83`, `:131`, `:137` | `test_c1_to_c6` | pass | pass per Codex: before the rule all six offered fibre; with it C1, C4 and C5 fit and C2, C3 and C6 blocked |
| G1-06 | At the wrong station the recipe explains the station and confirm pays nothing | `src/game.js:250`, `:313` | `test_wrong_station` | pass | pass per Codex: missing bench kept its own message |
| G1-07 | Missing items count the bag and the nearby chest. A blocked recipe stays focusable and inspectable, and confirm explains it without paying | GDD "Puuduvate materjalidega retsept jääb valitavaks ja uuritavaks"; `src/game.js:254`, `:427` | `test_missing_ingredients` | pass | unknown: not reported |
| G1-08 | A fire or furnace without fuel blocks before ingredients. Each cook or smelt burns 5 s of fuel | `src/game.js:253`, `:267` | `test_fuel` | pass | pass per Codex for the fuel message and for spending the remaining fuel on a second craft; burn per craft not reported |
| G1-09 | When room changes with the menu open, confirm checks again, stays on the same recipe and crafts at most once | Codex `0fb8bad` | `test_capacity_changes_with_menu_open` | pass | pass per Codex: freeing space and refilling before A |
| G1-10 | Output that overflows a stack needs a new slot. Ingredient slots freed by paying count | `src/model.js:83`, `:84` | `test_full_stack` | pass | pass per Codex: fire roast, furnace iron and double mason slabs blocked without payment at overflow and filled the last space |
| G1-11 | Crafted limits: the fixture reports "Juba olemas". A limit known only to `can_craft` shows the full-bag text | `src/game.js:249`; Codex `0fb8bad` | `test_crafted_limit` | pass | answered by Codex: owned tools, gear and the largest backpack already report "Juba olemas" from `recipe_reason`. A separate per-recipe count of 1,000,000 can reject with free space, and the PC preview tells that apart from a full bag. Query kept as delivered |
| G1-12 | Only crafting, cooking and smelting recipes use the module | Codex `0fb8bad` | `test_scope_craft_cook_smelt_only` | pass | Codex reviewed the scope as text and accepted it; no separate PC check reported |
| G1-13 | One press of A, Enter or Space makes one decision. Release and key repeat do nothing | GDD "Kinnitamine käivitab ühe tehingu" | `test_scene_confirm_once_per_press` | pass (synthetic events) | pass per Codex: Enter and holding A |
| G1-14 | Focus: D-pad, stick past 0.40, first step at once, repeat after 260 ms then every 85 ms. LT/RT switch category and keep each category's focus. Focus never crafts | GDD controller table and timing paragraph; `src/game.js:556`, `:558`, `:559` | `test_scene_controller_focus` | pass (synthetic events) | focus passed per Codex; timing not claimed |
| G1-15 | Mouse hover does nothing. A click selects for inspection and does not craft | GDD "Fookus ega hiirega üleliikumine ei valmista eset" | `test_scene_mouse_inspects_only` | pass (synthetic events) | differs: a PC recipe row click selects and attempts crafting. Codex: the demo's click is not a parity rule for other systems |

### Player path: crafting readiness (GAME-001)

- Normal start: any 0.6 game at the camp workbench with a full bag (20 of 20 slots, or 25 after the bag upgrade), at least one herb, and a chest built next to the bench (Y, Hoiukast: 6 wood and 2 fibre).
- Controller steps and what the player sees:
  1. A at the workbench opens the craft menu with Taimekiud focused. The row, the detail panel and A give the same reason: the bag is full. A pays nothing (G1-01, G1-03).
  2. B closes. A at the chest, X moves the focused stack into it, B closes.
  3. A at the workbench: Taimekiud is ready. One A makes 3 fibre once; holding A makes no more (G1-13).
  4. At the fire or furnace with no fuel, every cook or smelt row names the fuel first (G1-08).
- Demo-only shortcuts: scenarios C1 to C6 (Tab, 0 to 6, View); F or X moves the largest stack to the chest; G or Y adds 20 stone; T or LB changes where Simm stands; R or RB turns fuel on and off.
- Gaps: the demo is one column; the 0.6 craft list is two columns (GAME-005C), and Codex reported that two-column navigation needs its own coverage. Build and house recipes are outside this module.

## GAME-002: quest journal and friends

Module: `gameplay/GAME-002/journal.gd`. Tests: `gameplay/GAME-002/tests/run_tests.gd`. Spec: Codex's brief at `52a56ac` (`FABLE_NEXT_CHECK.md`, `AFTER_ART.md`). GDD means `docs/GAME-DESIGN-DOCUMENT.md` on Codex's branch; "Tegelased ja identiteet" holds the trade rule (35 XP, no partial payment, stable IDs).

PC column sources: Codex's PC journal checks at `5e784db` (Windows, simulated input, PC results only) and Codex's review of DESIGN-005 at `ccee79b`, as recorded in DESIGN-005. Codex's limits apply: no claim for hardware, timing, full parity or this demo running on Windows.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G2-01 | All six friends are listed and reachable in the order ranger, miner, trader, karjon, anyo, diego. Focus stops at Leina and Diego | Codex `52a56ac`; GDD "Tegelased ja identiteet" (stable IDs) | `test_all_six_ready_in_order`, `test_alternate_record_order`, `test_scene_navigation_never_pays` | pass | Codex `5e784db`: D-pad down reached all six in canonical order |
| G2-02 | Three each of carrot, iron, bone and crystal: the count says 4 and Anyo is reachable as the fourth ready friend | `AFTER_ART.md` GAME-002; Codex `52a56ac` | `test_four_ready_anyo_reachable` | pass | Codex `5e784db`: Anyo visible as the fourth ready friend |
| G2-03 | Adding three fish and five berries makes all six ready | Codex `52a56ac` | `test_all_six_ready_in_order` | pass | Codex `5e784db`: all six ready with the same seed |
| G2-04 | The state comes only from the game's done flag, offer check and fit after payment. The journal does no slot arithmetic | Codex `52a56ac`: injected records, no duplicated economy | `test_state_comes_from_injected_flags`, `test_module_is_read_only` | pass | unknown |
| G2-05 | Missing, space blocked, ready and completed are told apart in text: PUUDU; KOTT ON TÄIS · VAJA N KOHT(A); VALMIS ANDMA; TEHTUD · ANDIS | Codex `52a56ac`; DESIGN-005 Approach 1 | `test_expected_states_per_scenario`, `test_anyo_three_space_cases` | pass | unknown |
| G2-06 | Anyo with 20 slots and 40 wood: 340 stone and 3 crystal is 2 slots short, 320 and 3 is 1 short, 320 and 2 is ready and the trade fills the bag exactly. The three rows differ | Codex `52a56ac`; DESIGN-005 correction (space after payment) | `test_anyo_three_space_cases` | pass | Codex `5e784db`: 340/3 and 320/3 blocked, 320/2 succeeded; all three showed the same 2/2 |
| G2-07 | The selected friend shows the target, the remaining quantity, the reward and the follow-up | Codex `52a56ac`; `AFTER_ART.md` | `test_empty_and_full_bags`, `test_strings_et_en` | pass | unknown |
| G2-08 | Focus is kept by id across refresh, scenario change, language switch, closing and reopening, and after a trade. It never jumps to a ready friend | Codex `52a56ac`: focus by ID, no automatic pins | `test_focus_kept_by_id`, `test_scene_cancel_restores_focus` | pass | Codex `5e784db`: up from Diego, A, B and reopening with J kept Anyo selected |
| G2-09 | Moving, inspecting, opening, closing and clicking never call complete and never pay | Codex `52a56ac`: no complete for a preview, no payment on navigation | `test_scene_navigation_never_pays`, `test_preview_never_pays`, `test_scene_mouse_selects_only` | pass (synthetic events) | Codex `5e784db`: that path paid nothing |
| G2-10 | The preview predicts complete for every friend in every scenario and changes nothing | Codex `52a56ac`: complete tries both rewards on a copy | `test_preview_never_pays` | pass | unknown |
| G2-11 | B, Esc or Backspace closes the dialog, pays nothing and returns to the same friend | Codex `52a56ac` | `test_scene_cancel_restores_focus` | pass (synthetic events) | Codex `5e784db`: B paid nothing |
| G2-12 | One press of A, Enter or Space is one hand-in attempt. Held buttons and key repeat do not repeat it | GDD "Kinnitamine käivitab ühe tehingu"; `AFTER_ART.md` held input | `test_scene_hand_in_once_per_press`, `test_scene_held_buttons_act_once` | pass (synthetic events) | unknown |
| G2-13 | A trade pays once and gives 35 XP once. A repeat is refused, also with new crystals in the bag | GDD "Tegelased ja identiteet"; browser `finishNPCQuest` (`src/model.js:179`) | `test_scene_hand_in_once_per_press`, `test_completed_history_after_spending`, `test_reload_from_snapshots` | pass | Codex `5e784db`: a second attempt after reload paid nothing |
| G2-14 | Full bag: the refused trade pays nothing, the dialog says how many slots to free, and freeing room makes it ready | GDD "ei tohi osaliselt tasuda"; DESIGN-005 | `test_scene_space_blocked_then_room`, `test_empty_and_full_bags` | pass | Codex `5e784db`: the two blocked trades left the bag unchanged. Codex `ccee79b`: the PC dialogue shows the bag refusal |
| G2-15 | Interrupted completion: a stop before the result is kept changes nothing; a bag change while the dialog is open is rechecked on A | Codex `52a56ac`; `AFTER_ART.md` | `test_interrupted_completion`, `test_bag_changes_while_dialog_open` | pass | unknown |
| G2-16 | Reload from in-memory snapshots taken before and after a trade: one payment in total | `AFTER_ART.md` | `test_reload_from_snapshots` | pass | Codex `5e784db`: the result persisted in a private test checkpoint. Codex `ccee79b`: an isolated checkpoint prevented repeat payment after resume |
| G2-17 | A finished trade shows the reward as history (ANDIS, GAVE) after it is spent | Codex `52a56ac`; DESIGN-005 past tense | `test_completed_history_after_spending` | pass | unknown. Codex `ccee79b`: the PC dialogue's receipt is gone after success |
| G2-18 | Shared space: with room for one reward pair, the second trade waits whichever goes first, without a partial payment | `AFTER_ART.md` alternate order and exhaustion | `test_trade_order_and_shared_space` | pass | unknown |
| G2-19 | Salty, then Bronkings, then Anyo from three fish. The crystals are used up and the last iron cannot repeat Bronkings | browser `npcData` (`src/model.js:171`); `AFTER_ART.md` | `test_salty_chain` | pass | Codex `ccee79b`: Salty to Bronkings to Anyo works on the PC without the cave milestone |
| G2-20 | An unseeded path from an empty bag, with DEMO shortcuts labelled as such | `AFTER_ART.md` | `test_scene_unseeded_path` | pass (synthetic events) | not applicable: demo only |
| G2-21 | No new save fields and no pins or tracked friend | Codex `52a56ac` | `test_no_new_save_fields_or_pins` | pass | unknown |
| G2-22 | Estonian and English with the same keys and placeholders; no long dashes | `AFTER_ART.md`; GDD (language switch keeps IDs and saves) | `test_strings_et_en` | pass | unknown |
| G2-23 | Focus input: D-pad, stick past 0.40, first step at once, repeat after 260 ms then every 85 ms; nothing moves behind the dialog | GDD controller table; browser menu timing | `test_scene_held_navigation` | pass (synthetic events) | Codex `5e784db`: D-pad down and up worked |
| G2-24 | A mouse click selects a row only; it never pays and is ignored behind the dialog | Fable's demo rule | `test_scene_mouse_selects_only` | pass (synthetic events) | unknown |

### Player path: the journal and the first trade (GAME-002)

- Normal start: the fresh start above. After the torch the tracker shows "LEINA · Porgand: 0/3".
- Controller steps and what the player sees:
  1. View opens the bag; RB once reaches ÜLESANDED. Each of the six friends shows what is missing, and Leina's row asks for three carrots.
  2. Build a garden bed at the camp (Y, Kastpeenar: 4 wood and 1 stone), plant a carrot with A (free), and harvest 3 carrots with A after 180 s of world age (GAME-005B).
  3. Walk to Leina at tile (29, 27), north of the tent, and press A to talk, then A on the hand-in. The row says TEHTUD; the carrots are gone, Leina gives 4 herbs and 8 wood, and XP rises by 35.
- Demo-only shortcuts: T or X talks to the focused friend; G or Y gathers one missing item; F or RB and R or LB fill and empty the bag; LT and RT or 0 to 8 change the scenario; L or Start switches language.
- Gaps: the demo has no walking or real friend positions; the garden step belongs to GAME-005B and was not played as one path with the trade.

## GAME-003: the cave crystal waits

Module: `gameplay/GAME-003/crystal_claim.gd`. Tests: `gameplay/GAME-003/tests/run_tests.gd`. Spec: Codex's brief at `1e93369` (`FABLE_NEXT_CHECK.md`, `AFTER_ART.md`) and Alternative 1 of DESIGN-013. GDD means `docs/GAME-DESIGN-DOCUMENT.md` on Codex's branch: it says finding the crystal gives 3 crystal and progress, a harvest that does not fit is put down in the world, and a dropped item can be picked up for 600 active seconds. The trial replaces that drop for this one grant only; the GDD rule stays the baseline for every other harvest.

PC column sources: Codex's review at `cea9dfa` of a Windows PC implementation of the trial (synthetic input, prepared stock, private checkpoints), the PC facts in Codex's brief at `1e93369`, and Codex's DESIGN-013 review at `a992aa7`. Codex's limits apply: no family play, release or migration, and no claim for this demo running on Windows. Fable has not seen the PC.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G3-01 | The grant waits in the world until all of it fits. A refused take keeps the bag, chest, drops, flag, XP and both gems | Codex `1e93369`; DESIGN-013 Alternative 1 | `test_blocked_keeps_both_sources_xp_bag_and_flag`, `test_last_stack_17_versus_18` | pass | Codex `cea9dfa` (Windows PC implementation, synthetic input, prepared stock): blocked attempts left both gems, inventory, XP, chests and drops unchanged. Before the trial: a full bag sent the whole grant to a 600 s drop (Codex `1e93369`) |
| G3-02 | Crystal, flag and XP go in one all-or-nothing change set. No XP or flag before success, and one grant across any number of retries | Codex `1e93369`; `AFTER_ART.md` GAME-003; DESIGN-013 section 5 | `test_change_set_carries_items_flag_and_xp`, `test_exactly_once_random_sequences` | pass | Codex `cea9dfa` (Windows PC implementation, synthetic input, prepared stock): success hid both gems and raised level 1 with 0 XP to level 2 with 20 XP and one point; Codex asks for the combined XP result to be validated on PC |
| G3-03 | All 20 slots used: last crystal stack at 17 is taken, at 18 waits one slot short | Codex `1e93369` | `test_last_stack_17_versus_18` | pass | Codex `cea9dfa` (Windows PC implementation, synthetic input, prepared stock): with 20 slots and 19 stacks of stone, 18 crystal blocked and 17 accepted three more; 30 full-bag cases over 20, 25 and 40 slots |
| G3-04 | The prompt shows how much space to free: "Vabasta veel 1 koht." or "Vabasta veel N kohta.", "Free 1 more slot." or "Free N more slots.", from the game's own count, never "Kott on täis" | Codex `1e93369` and its copy note on GAME-002 | `test_view_contents`, `test_transaction_answers_are_trusted`, `test_strings_et_en` | pass | unknown |
| G3-05 | One shared flag: the gem shows in both caves or in neither, and either cave order gives one grant | Codex `1e93369`; `src/game.js:366` | `test_both_cave_orders` | pass | Codex `cea9dfa` (Windows PC implementation, synthetic input, prepared stock): both orders of the forest and volcano tried. The PC shares one `crystal_found` flag (Codex `1e93369`) |
| G3-06 | Retry after making room takes it once; later presses never reach the transaction | Codex `1e93369` | `test_retry_after_making_room` | pass | unknown |
| G3-07 | One claim per fresh press. Key repeat, a held A and Enter with A held count once; holding A does not take when room appears | Codex `1e93369`; DESIGN-013 check 11 | `test_scene_press_and_hold` | pass (synthetic events) | Codex `cea9dfa` (Windows PC implementation, synthetic input, prepared stock): holding A while room appeared gave nothing until a fresh press |
| G3-08 | A stale preview, yes or no, is checked again by the transaction at A | Codex `1e93369` | `test_stale_preview` | pass | unknown |
| G3-09 | Reload before and after the claim gives one grant in total; a reload while waiting loses nothing | Codex `1e93369`; DESIGN-013 check 4 | `test_reload_before_and_after_claim`, `test_scene_checkpoints` | pass | Codex `cea9dfa` (Windows PC implementation, synthetic input, prepared stock): private checkpoints before and after the reward reloaded, and the second claim paid nothing |
| G3-10 | A stop after the items, after the flag or after the XP keeps nothing, and the next press pays once | Codex `1e93369` | `test_interrupted_payment` | pass (mock dry run only) | Codex `cea9dfa` (Windows PC implementation, synthetic input, prepared stock): the PC stores progression and flag together in one adventure checkpoint; its interruption test stops before the in-memory change is published. A process crash and a failed disk write are untested |
| G3-11 | A waiting gem survives any amount of active play | Codex `1e93369`; DESIGN-013 check 7 | `test_waiting_gem_survives_time` | pass | Codex `1e93369`: rest does not spend the 600 s on PC |
| G3-12 | Browser 0.6 baseline kept for comparison: flag and 55 XP first, the grant dropped for 600 s with a full bag, pickup without XP, the 3 crystal lost at expiry | Codex `1e93369`; `src/game.js:345`, `:384`, `:386`; `src/model.js:82` | `test_browser_baseline_add_or_drop`, `test_trial_and_baseline_same_presses` | pass | Codex `a992aa7`: three crystal or a loose drop both award 55 XP |
| G3-13 | Old drops, crystal dropped by hand and old losses stay as they are: no recovery, top-up or migration. A at the gem leaves floor drops alone | Codex `1e93369`; `AFTER_ART.md` GAME-003; DESIGN-013 section 4 | `test_old_and_hand_drops_untouched`, `test_take_leaves_floor_drops` | pass | Codex `cea9dfa` (Windows PC implementation, synthetic input, prepared stock): an existing crystal drop was preserved. A drop with 601 s left fails PC checkpoint validation (Codex `a992aa7`) |
| G3-14 | No automatic spending and no chest transfer | Codex `1e93369` | `test_no_spending_or_chest_transfer` | pass | unknown |
| G3-15 | The preview never pays | Codex `1e93369` | `test_preview_never_pays` | pass | unknown |
| G3-16 | The journal step "Metsa saladus" stays open until the take | DESIGN-013 section 8; `src/model.js:95` | `test_view_contents`, `test_blocked_keeps_both_sources_xp_bag_and_flag`, `test_retry_after_making_room` | pass | unknown |
| G3-17 | No new save field; only the existing flag | Codex `1e93369` | `test_no_new_save_fields` | pass | unknown |
| G3-18 | Estonian and English with the same keys; scenario names in both languages; no long dashes | Codex `1e93369`; Codex's GAME-002 receipt at `1e93369` (scenario names) | `test_strings_et_en`, `test_scene_keyboard_path` | pass | unknown |
| G3-19 | Keyboard and pad paths: Enter, Space, E or A takes; DEMO controls labelled; triggers past 0.40 step once | Codex `1e93369` | `test_scene_keyboard_path`, `test_scene_pad_path` | pass (synthetic events) | not applicable: demo only |
| G3-20 | Return landmark dependency recorded for DESIGN-014: a child who leaves to free space crosses the route twice more | Codex `1e93369`; DESIGN-014 | README section, no test | recorded, not tested | Codex `cea9dfa` (Windows PC implementation, synthetic input, prepared stock): a short PC mine walk passed: at the gem, D-pad Up opened the bag, A twice ate a banana, B closed it, a new A took the reward; Simm walked out at dusk with 21 crystal and reached camp. The sun markings cover the cave only; surface guidance and player testing are open |
| G3-21 | Mine return landmarks from DESIGN-014, built | `AFTER_ART.md` GAME-003 | none | not covered in this package | unknown |
| G3-22 | Biome routes | `AFTER_ART.md` GAME-003 | none | not covered in this package | unknown |
| G3-23 | Dungeon gaps | `AFTER_ART.md` GAME-003 | none | not covered in this package | unknown |

### Player path: the cave crystal (GAME-003, a trial, not 0.6)

- Normal start: a game with the stone pickaxe and the torch (the cave refuses Simm without both, `src/game.js:388`), at the forest cave in the east (tile 65, 29), with the bag full.
- Controller steps and what the player sees:
  1. A at the cave mouth enters. Walk to the gem; the prompt offers the forest crystal.
  2. In 0.6, A gives 55 XP, sets the crystal as found and puts the 3 crystal on the floor for 600 s when they do not fit. In the trial, A says the crystal waits and how many slots to free; nothing is paid or marked.
  3. Free a slot (LT eats the last of a stack, or store items in a chest at the camp) and press A again: "Metsakristall leitud!" and all 3 crystal in the bag.
- Demo-only shortcuts: LT and RT or 0 to 8 change the scenario; X eats; Y picks up a stone; LB walks to the other cave; RB plays 300 s; D-pad up and down save and load a checkpoint; L or Start switches language.
- Gaps: the trial changes 0.6 and is waiting for a decision by Codex and the user; walking to the cave is not in the demo.

## GAME-004: browser 0.6 step, jump and Leap rule

Module: `gameplay/GAME-004/step_policy.gd`. Tests: `gameplay/GAME-004/tests/run_tests.gd`. Spec: Codex's brief at `cea9dfa` (`FABLE_NEXT_CHECK.md`, `AFTER_ART.md`) and browser 0.6 `src/game.js` and `src/model.js`. GDD means `docs/GAME-DESIGN-DOCUMENT.md` on Codex's branch: line 119 says A/E uses the nearest suitable target, jumps when there is none, F jumps on its own, and an object behind a ledge must not take a press meant for a jump.

PC column source: Codex's brief at `cea9dfa`, which says no movement consumer of Leap showed up in the PC study and that one point on Gathering and two on Leap could be spent on PC. Fable has not seen the PC.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G4-01 | Walking steps onto the same level or any lower level, never up | `src/model.js:124` | `test_allowance_table`, `test_walking_and_descent`, `test_random_invariants` | pass | unknown |
| G4-02 | A jump lands on any level up to takeoff + 1 + Leap rank. Ranks 0, 1 and 2; the exact bound is allowed, one over is refused | `src/model.js:124`; Codex `cea9dfa` | `test_allowance_table`, `test_ranks_on_ledges` | pass | Codex `cea9dfa`: no movement consumer of Leap showed up in the PC study |
| G4-03 | The takeoff level is stored once. A second rise in the same jump is allowed while it stays within the bound | `src/game.js:61`, `src/model.js:124` | `test_second_rise_in_one_jump`, `test_origin_fixed_at_takeoff` | pass | unknown |
| G4-04 | A jump lasts 0.65 s. No new jump while one runs, none in a boat | `src/game.js:61` | `test_expiry`, `test_no_new_jump_mid_jump`, `test_boat` | pass | unknown |
| G4-05 | The jump timer ticks before the pause check, so it also runs while paused | `src/model.js:151`, `src/game.js:492-493` | `test_pause_keeps_timer_running`, `test_expiry` | pass | unknown |
| G4-06 | E or pad A: nothing during the action cooldown; a target in range wins; with no target it jumps. F always jumps | `src/game.js:382`, `:532`; GDD 119 | `test_target_precedence`, `test_action_cooldown`, `test_no_new_jump_mid_jump` | pass | unknown |
| G4-07 | Outside, a target counts only in range and on the body's own level, so a thing on a ledge above or below does not take the jump press | `src/game.js:363`; GDD 119 | `test_target_precedence`, `test_target_range_and_levels` | pass | unknown |
| G4-08 | A held key does not repeat; pad A counts only on a fresh press; keyboard and pad buttons are separate | `src/game.js:528`, `:547`, `:566` | `test_scene_fresh_press_versus_hold` | pass (synthetic events) | unknown |
| G4-09 | Obstructions are checked before the ledge: water, prefabs, solid buildings and the map edge block; trees and rocks do not; in a cave only its walls block | `src/game.js:457-462`, `:499` | `test_obstacles_water_edges`, `test_cave_ignores_levels` | pass | unknown |
| G4-10 | A boat moves on sea water only at 85 px/s, always has a target (go ashore) and never jumps | `src/game.js:61`, `:362`, `:461`, `:498` | `test_boat` | pass | unknown |
| G4-11 | Diagonal input is shortened to length 1. The x axis moves first and y is checked from the new x | `src/game.js:497-499` | `test_diagonal_axis_order`, `test_input_vector_and_speed` | pass | unknown |
| G4-12 | Keys and the left stick add up; each stick axis at 0.18 or less counts as 0 | `src/game.js:495`, `:574-575` | `test_input_vector_and_speed`, `test_scene_pad_path` | pass; exactly 0.18 differs in float32, see the README | unknown |
| G4-13 | Outside, the view turn rotates the input in four steps; no turn in a cave | `src/game.js:60`, `:497`; GDD 257 | `test_camera_rotation` | pass | unknown |
| G4-14 | The ledge check runs outside only. A refused ledge starts a 1.2 s hint. ET and EN prompts: jump, ledge, target | `src/game.js:481-482`, `:499`; `src/i18n.js:217-218` | `test_ledge_hint_timing`, `test_prompts_et_en` | pass | unknown |
| G4-15 | Walking, jumping and targets spend no points and keep ranks, points, level and XP. Leap has max 2 and needs Gathering | Codex `cea9dfa`; `src/model.js:73`, `:80-81` | `test_no_point_spending` | pass | Codex `cea9dfa`: on PC one point could go to Gathering and two to Leap |
| G4-16 | Keyboard and pad paths through the demo, ET and EN | Codex `cea9dfa` | `test_scene_keyboard_path`, `test_scene_pad_path` | pass (synthetic events) | unknown |
| G4-17 | Godot world scale, collision shapes and the height of one level on PC | Codex `cea9dfa` | none | left to the PC by the brief | unknown |
| G4-18 | Movement and targets inside rooms | `src/game.js:458`, `:361` | none | not covered in this package | unknown |
| G4-19 | Interaction priorities among several targets: aim, tool match, target lock, stations, doors, NPCs, drops, chests | `src/game.js:354-366`; GDD 119; `AFTER_ART.md` GAME-004 | GAME-004B, rows G4B-01 to G4B-12 | pass in GAME-004B (outside, caves and the boat; rooms stay G4-18) | unknown |
| G4-20 | Build mode, fishing and bow charge prompts and their use of A / E | `src/game.js:481`, `:566` | GAME-004B, rows G4B-11 and G4B-13 | prompts and what A / E and X do: pass in GAME-004B; fishing itself: see GAME-006 third slice (G6-74 to G6-78); the bow and building themselves stay open here | unknown |
| G4-21 | The speed effect in play (only the ×1.5 factor is tested) | `src/game.js:498` | `test_input_vector_and_speed` | factor only | unknown |
| G4-22 | Skill progression: XP, level-ups, all four branches and 13 skills, the skill menu | `AFTER_ART.md` GAME-004; DESIGN-006 | GAME-004C, rows G4C-01 to G4C-19 | pass in GAME-004C (the skill tab and the skill numbers; other tabs, the HUD and the save file stay open) | unknown |
| G4-23 | Combat: enemies, weapons, the bow, damage, defeat | `AFTER_ART.md` GAME-004; DESIGN-009 | GAME-004D, rows G4D-01 to G4D-22 | pass in GAME-004D (wolf, cave bats, bear, troll, skeleton and zombies on a stand-in arena; terrain, resources and menus stay open) | unknown |
| G4-24 | Nups: following, commands, work at the nest | `AFTER_ART.md` GAME-004; DESIGN-008 | see GAME-004E (G4E-01 to G4E-37) | covered in GAME-004E | unknown |
| G4-25 | Possible change, not 0.6: a pad jump that a target cannot take | GAME-004 README | none | proposal, not built | unknown |
| G4-26 | Possible change, not 0.6: hold the jump timer while paused | GAME-004 README | none | proposal, not built | unknown |

### Player path: steps, jumps and Leap (GAME-004)

- Normal start: any game, walking into a slope one terrain level higher than Simm.
- Controller steps and what the player sees:
  1. Walk into the ledge: Simm stops, and the prompt says "Kõrgusaste · A / E või F · Hüppa üles". A jumps, and Simm stands one level up.
  2. A ledge two levels up refuses the jump. View, RB to OSKUSED, learn Metsa sõber and then Kõrge hüpe: the jump now reaches two levels; Kõrge hüpe 2 reaches three.
  3. Next to a tree at the foot of a ledge, A chops ("Raiu puud") instead of jumping. In a boat, A says "Astu kaldale".
- Demo-only shortcuts: map keys load the six test maps; Y adds skill ranks in the demo's own order.
- Gaps: the demo uses logical levels on a grid, not the 0.6 height map; the camera turn is not covered.

## GAME-004B: which action wins (browser 0.6 target choice and lock)

Module: `gameplay/GAME-004B/target_policy.gd`. Tests: `gameplay/GAME-004B/tests/run_tests.gd`. Spec: Codex's brief at `18b2260` (`FABLE_NEXT_CHECK.md`) and browser 0.6 `src/game.js`, `src/model.js` and `src/i18n.js`. "Golden" means `gameplay/GAME-004B/fixtures/browser_golden.json`: 231 answers recorded by running the browser functions themselves in Node on 28 cases, replayed by `test_golden_replay`.

PC column: Codex's brief at `18b2260` asks to cover the PC conflict between greeting Nups and mining the rock. Fable has not seen the PC, so every PC cell stays unknown.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G4B-01 | Candidates in the 0.6 group order, each closer than its own range (strict); equal scores keep that order | `src/game.js:357`, `:363-377` | golden `range_outside`, `range_cave`, `ties`, `npc_resource_tie`; `test_ranges_every_kind`, `test_stable_ties_many` | pass | unknown |
| G4B-02 | Outside, only targets on the player's level count; caves skip the level check | `src/game.js:363` | golden `same_level`, `cave_ignores_levels`; `test_scene_maps_match_module` | pass | unknown |
| G4B-03 | Scene filter: outside or cave, the cave's own kind (except crystal and exit), no room drops outside | `src/game.js:364-366` | golden `scene_filter_outside`, `scene_filter_cave` | pass | unknown |
| G4B-04 | Score: distance, aim × 4, +8 for a resource when an interaction is in range, −18 for a matching tool when none is. Drops are not interactions and never get +8 | `src/game.js:356` | `test_score_terms`; golden `aim_and_distance`, `tool_versus_interaction`, `drop_not_interaction` | pass | unknown |
| G4B-05 | Nups or the rock: with Nups in range, Nups wins even when the player faces the rock with the pickaxe; X swings without mining; A greets | `src/game.js:356`, `:400-413`, `:566` | golden `nups_or_rock_from_left`, `nups_or_rock_from_right`; `test_scene_x_while_prompt_shows_nups` | pass (synthetic events) | unknown |
| G4B-06 | Lock: the held target stays while at most 2 worse, exact at 2. Identity is kind, object and position. An empty list clears it | `src/game.js:355-358` | `test_lock_boundary_exact`, `test_lock_identity`, `test_empty_resets_lock`, `test_scene_lock_band`; golden `lock_exact_boundary`, `empty_resets_lock`, `same_backing_new_list`, `different_object_same_spot`, `moved_object`, `npc_holds_lock` | pass | unknown |
| G4B-07 | The home door is never held, because 0.6 builds it anew on every call | `src/model.js:262`, `src/game.js:373` | `test_home_door_never_held`; golden `home_door_lock` | pass | unknown |
| G4B-08 | Depleted and picked targets drop out; a felled tree stays as a stump until removed | `src/game.js:364-365` | golden `depleted_and_picked`; `test_scene_cooldown_and_stump` | pass | unknown |
| G4B-09 | One answer for the prompt and the press. The press resolves again on the world at the press | `src/game.js:379-392`, `:481` | `test_shared_answer_random`, `test_fresh_check_at_press`, `test_scene_fresh_check_at_press`; golden `fresh_check_at_press` | pass | unknown |
| G4B-10 | E and pad A: the same function. Nothing when not started, paused, dead or in the cooldown; build places; a jump with no target; cave and volcano need pickaxe and torch; collecting sets 0.28 s | `src/game.js:346-353`, `:379-392`, `:532`, `:566`, `:625-638` | `test_ignored_presses_leave_lock`, `test_scene_e_equals_pad_a`; golden `cooldown`, `cave_actions` | pass (synthetic events) | unknown |
| G4B-11 | Pad X order: build rotates; the bow shoots at once (0.25 s, ignores the cooldown); the rod casts; then the cooldown; a wall within 53 px (axe, outside); a creature within 52 px; only then a resource target is collected | `src/game.js:400-413`, `:566` | `test_x_order`, `test_scene_x_order`, `test_scene_bow_space_and_pad_x`; golden `x_paths` | pass | unknown |
| G4B-12 | In a boat: the whale within 240 px, else go ashore; the lock is kept for the return to land | `src/game.js:362` | `test_boat_and_room_leave_lock`; golden `boat_keeps_lock`, `whale_range` | pass | unknown |
| G4B-13 | Prompt order: build (mouse or pad text), fishing, bow charge, target, rod at a shore, jump; the ledge hint with no target. A / E still act on the target under the fishing and charge text | `src/game.js:481-482` | `test_prompt_order`, `test_scene_prompt_modes`; golden `prompt_modes` | pass | unknown |
| G4B-14 | Target labels and prompts in Estonian and English, as 0.6 writes them | `src/game.js:364-375`, `:481-482`; `src/i18n.js` | `test_strings_et_en`, `test_demo_text_complete`; golden labels and prompts in both languages | pass | unknown |
| G4B-15 | A held key or button gives one press; E and pad A count apart; keyboard and pad reach every demo control | `src/game.js:528`, `:566`, `:569`, `:573` | `test_scene_press_edges`, `test_scene_controls` | pass (synthetic events) | unknown |
| G4B-16 | Targets inside rooms (`interiorTarget`) | `src/game.js:361` | none | not covered; see G4-18 | unknown |
| G4B-17 | Space holds the bow charge and shoots on release | `src/game.js:532-534` | none here; GAME-004D `test_bow_numbers`, `test_bow_taps_and_key_repeat`, `test_scene_keyboard_route` | covered in GAME-004D, rows G4D-01 and G4D-05 | unknown |
| G4B-18 | Possible change, not 0.6: X follows the prompt when it shows a resource and no creature is close | GAME-004B README | none | proposal, not built | unknown |
| G4B-19 | Possible change, not 0.6: the pickaxe keeps its bonus over Nups when the player faces the rock | GAME-004B README | none | proposal, not built | unknown |
| G4B-20 | Possible change, not 0.6: the prompt and the press read the same frame | GAME-004B README | none | proposal, not built | unknown |
| G4B-21 | Possible change, not 0.6: a stable identity for the home door | GAME-004B README | none | proposal, not built | unknown |

### Player path: which thing A acts on (GAME-004B)

- Normal start: the fresh start above, at the camp.
- Controller steps and what the player sees:
  1. Walk between Leina and the berry bush: the prompt names one target, and A acts on that one. Leina wins near the bush (the score is in the GAME-004B README).
  2. With the axe at the camp tree, the prompt says "Raiu puud" and A chops. Near the herbs with a branch closer, A picks up the branch (seen on the fresh-start route).
  3. At the meteor with the pickaxe out, the prompt says "A / E · Ütle Nupsile tere". X swings at nothing; A greets Nups, and only then does X mine the rock.
- Demo-only shortcuts: map keys load the six test maps; J steps the aim; the score panel and range circles are demo-only.
- Gaps: the demo has no real map, and its movement stops at level changes (GAME-004 has the step rule).

## GAME-004C: skills in play (browser 0.6 XP, levels, points and the 13 skills)

Modules: `gameplay/GAME-004C/skill_rules.gd` and `gameplay/GAME-004C/skill_effects.gd`. Tests: `gameplay/GAME-004C/tests/run_tests.gd`. Spec: Codex's brief at `2eec797` (`FABLE_NEXT_CHECK.md`, "GAME-004C · Skills in play"), browser 0.6 `src/model.js`, `src/game.js` and `src/i18n.js`, and DESIGN-006. "Rules golden" means `gameplay/GAME-004C/fixtures/browser_rules.json`: 1,562 answers recorded by running the browser code itself in Node. "Menu golden" means `gameplay/GAME-004C/fixtures/browser_menu.json`: the real 0.6 skill menu driven in headless Chromium at 1920 × 1080 with keys and a synthetic pad.

PC column: Codex's brief at `2eec797` says the PC already has an Estonian controller skill tree, Gathering, Quickdraw, Nups and a separate Leap course, and that PC skills and landing tests passed on a fresh no-save course. Codex's local PC observations at `357b3c0` are quoted in the rows they cover; Codex says full integration and family testing are still open. `test_codex_pc_results` replays those steps with the 0.6 rule, and every reported number matches. Fable has not seen the PC; the other PC cells stay unknown.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G4C-01 | Level L needs L × 35 XP; the rest carries over through as many levels as it covers; each level gives 1 point | `src/model.js:78` | `test_xp_levels`, `test_xp_sequences`, `test_codex_pc_results`; rules golden `xp_levels`, `xp_sequences`, `total_to_reach` | pass | Codex `357b3c0`, local: the first level at 35 XP after greeting Nups; level 2 with 24 XP after 59 XP; level 3 with 2 XP after 72 XP |
| G4C-02 | 18 XP sources with 10 amounts from 2 to 55; only felling names the new point in its toast | `src/game.js:269` to `:611`, `src/model.js:146`, `:179`, `:198`, `:232` (listed in the README) | `test_xp_sources`, `test_scene_trials` | pass | unknown |
| G4C-03 | 13 skills in four branches, their prerequisites and caps, in browser order | `src/model.js:61-75` | `test_skill_table`, `test_all_ranks_and_order` | pass | unknown |
| G4C-04 | Learning needs a point, a rank below the cap and the root for a child; it spends 1 point, adds 1 rank and raises health by the change in max health | `src/model.js:80-81` | `test_upgrade_matrix` (328 rows), `test_upgrade_hurt`, `test_purchase_sequences` (40) | pass | unknown |
| G4C-05 | A refused purchase changes nothing, toast included; the reason order is base skill missing, fully learned, no points | `src/model.js:80`, `src/game.js:194-195` | `test_refused_purchase_changes_nothing`, `test_menu_purchases`, `test_scene_learn_keyboard_and_pad` | pass | Codex `357b3c0`, local: 15 refusals in the menu test |
| G4C-06 | Max health 5 + Vapper seikleja rank + 1 with the hunter's charm + 3 with Kindel süda | `src/model.js:79` | `test_effect_health_melee_bow` | pass | unknown |
| G4C-07 | All 22 ranks need 22 points: level 23 at 8,855 XP | `src/model.js:61-78` | `test_all_ranks_and_order`, `test_codex_pc_results` | pass | Codex `357b3c0`, local: 22 points spent in 13 skills, extra ranks with injected XP |
| G4C-08 | Reset and resume: a new game starts fresh; death keeps the progression and refills health; no refund or respec; loading merges the fresh roots with the saved skills; an in-memory checkpoint survives JSON, and resuming from it equals play without it | `src/model.js:9`; `src/game.js:36-38`, `:199`, `:472`; Codex `2eec797` | `test_checkpoint_round_trip`, `test_checkpoint_resume_equals_uninterrupted`, `test_checkpoint_old_and_odd`, `test_reset_and_death`, `test_scene_checkpoint` | pass (in memory, no save file) | Codex `357b3c0`, local: private checkpoint reloads in the menu test; fields not compared with 0.6 yet |
| G4C-09 | Menu order per branch, node labels (rank / max with 🔒, ✓ or +) and node classes | `src/game.js:297-307`, `:302`, `:304` | `test_menu_panels`, `test_menu_purchases`; menu golden `dom_order`, `panels`, `purchases` | pass | unknown |
| G4C-10 | Detail panel text in Estonian and English: eyebrow, title, points line, branch, name, description, rank, status, button and its disabled state | `src/game.js:192-197`, `:287-288`, `:295`; `src/i18n.js` | `test_menu_panels` (104 panels: 13 nodes, four states, two languages) | pass | unknown |
| G4C-11 | Focus moves: left and right by forward + 2.8 × side; down from a root to its first child; up and down among siblings more than 8 px away; up with none goes to the root | `src/game.js:173-188` | `test_menu_moves` (52 recorded moves, plus injected layouts at the 8 px and 2.8 boundaries), `test_scene_focus_moves` | pass | unknown |
| G4C-12 | Pad: D-pad, or the left stick past 0.40; first move at once, then 260 ms, then every 85 ms; key repeat ignored; the tab reopens on the node it was left on | `src/game.js:132`, `:284`, `:338`, `:528`, `:553-561` | `test_menu_hold_and_stick`, `test_menu_reopen`, `test_scene_pad_repeat`, `test_scene_learn_keyboard_and_pad` | pass (synthetic pad in Chromium, synthetic events in Godot) | unknown |
| G4C-13 | Combat numbers: hearts, melee damage, bow charge and damage, safe time after a hit, hits and arrows per creature, the one-arrow hold | `src/model.js:79`, `:87`; `src/game.js:411`, `:470` | `test_effect_health_melee_bow`, `test_effect_fights` (208 rows), `test_trace_each_skill` | pass | unknown |
| G4C-14 | Craft numbers: cost discount on all 48 recipes, rounded up, at least 1, services at full price; Kivimeister slabs; Ahjumeister fuel | `src/game.js:217`, `:277`, `:316`; `src/model.js:85`, `:140` | `test_effect_costs` (196 rows), `test_trace_each_skill` | pass | unknown |
| G4C-15 | Gathering numbers: hits and yields per resource, reinforced axe and pickaxe, stump, Puuraidur, Kalameister | `src/game.js:350-352`, `:511` | `test_effect_gathering` (168 rows), `test_scene_trials`, `test_codex_pc_results` | pass | Codex `357b3c0`, local: with Kalameister one catch gave 2 fish; a full bag dropped the catch |
| G4C-16 | Kõrge hüpe: a jump may land up to takeoff + 1 + rank | `src/model.js:124` | `test_effect_jump`; GAME-004 row G4-02 | pass | unknown |
| G4C-17 | Nups numbers: slow radius 100 or 160 px; enemies at 0.60 − 0.08 × Täheleiutaja rank; animals at a fixed 0.45; nest every 35 / (1 + 0.5 × rank) s, 2 or 4 berries, only outside within 120 px | `src/game.js:474-476`, `:645` | `test_effect_nups`, `test_star_rank_and_animals`, `test_codex_pc_results` | pass | Codex `357b3c0`, local: enemy factor 0.52 at Täheleiutaja 1 and 0.36 at 3; a 4 m probe outside before Täheudu and inside after. Animals not reported |
| G4C-18 | Each purchase traced to the numbers it changes; 7 skills wait for a bow, rod, furnace, fire, Nups or a nest before anything changes | DESIGN-006; sources above | `test_trace_each_skill`, `test_needs_before_effect`, `test_scene_trials` | pass | unknown |
| G4C-19 | Keyboard and pad reach every bench control; all bench text in Estonian and English | Codex `2eec797` | `test_scene_controls`, `test_demo_text_complete` | pass (synthetic events) | unknown |
| G4C-20 | Combat systems beyond these numbers: enemy AI, arrows in flight, the Space hold | `AFTER_ART.md` GAME-004 | none here; GAME-004D | covered in GAME-004D, rows G4D-01 to G4D-22 | unknown |
| G4C-21 | Nups beyond slowing and the nest: befriending, following, commands, speech | `AFTER_ART.md` GAME-004 | see GAME-004E | befriending, following and commands covered in GAME-004E; speech not covered | unknown |
| G4C-22 | The other menu tabs, the HUD, sounds and the save file | `src/game.js` | none | not covered in this package | unknown |
| G4C-23 | Possible change, not 0.6: Täheleiutaja slows animals too, or its description names the enemies it slows | GAME-004C README | none | proposal, not built | unknown |
| G4C-24 | Possible change, not 0.6: name the new point on every level-up | GAME-004C README | none | proposal, not built | unknown |
| G4C-25 | Possible change, not 0.6: singular at 1 point ("1 oskuspunkt", "1 skill point") | GAME-004C README | none | proposal, not built | unknown |
| G4C-26 | Possible change, not 0.6: HUD hearts update while the menu is open | GAME-004C README | none | proposal, not built | unknown |
| G4C-27 | Possible change, not 0.6: the panel says what a skill waits for | GAME-004C README | none | proposal, not built | unknown |

### Player path: the first skill (GAME-004C)

- Normal start: the fresh start above. Level 2 came with the stone pickaxe at 15 s (42 XP; 35 needed).
- Controller steps and what the player sees:
  1. View opens the bag; RB four times reaches OSKUSED (LB twice goes the other way round). The HUD badge shows one point.
  2. Vapper seikleja has the focus; A learns it: "Õppisid uue oskuse!", and the hearts go from 5 to 6.
  3. The next levels need 70 and then 105 XP; dawn gives 20 and each craft 8.
- Demo-only shortcuts: number keys set a level with points; X plays the focused skill's effect trace; C changes what Nups is doing; F5 and F9 save and load.
- Gaps: the demo traces effects; it does not play them in a full world.

## GAME-004D: combat encounter (browser 0.6 melee, bow, enemies, damage and defeat)

Module: `gameplay/GAME-004D/combat_rules.gd`. Tests: `gameplay/GAME-004D/tests/run_tests.gd`. Spec: Codex's brief at `58aa194` (`FABLE_NEXT_CHECK.md`, G4-23) and browser 0.6 `src/game.js` and `src/model.js`. "Golden" means `gameplay/GAME-004D/fixtures/browser_combat.json`: 39 scripted encounters, 2,062 frames recorded by running 30 browser functions and 12 statements copied out of `src/game.js` with the real `src/model.js` in Node. "Replay" means `test_replay_all_scenarios`, which compares every recorded field of every frame within 1e-6. "Through the demo" means `test_scene_routes_match_browser`, which drives 25 of the scenarios with synthetic Godot key and joypad events and compares 1,075 frames.

PC column: Codex's brief at `58aa194` says the PC already has bow shots, wildlife, Nups and a provisional defeat recovery. Fable has not seen the PC; every PC cell stays unknown.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G4D-01 | Keyboard: Space down starts and Space up ends the action; key repeat ignored; 1 to 6 tools; Escape pauses; keys ignored during the defeat overlay | `src/game.js:525-534`, `:341` | replay; `test_bow_taps_and_key_repeat`, `test_input_ignored_during_defeat`, `test_scene_keyboard_route` | pass | unknown |
| G4D-02 | Pad: RT down and up past 0.25; X swings or shoots a zero-charge arrow at once; LB and RB tools; View, Menu, B; left stick past 0.18, right stick aim past 0.2 that holds during a charge; walking does not turn the aim during a charge | `src/game.js:542-576`, `:502` | replay; `test_pad_route_bow`, `test_pad_route_melee`, `test_knockback_follows_current_aim`, `test_scene_pad_route` | pass | unknown |
| G4D-03 | Godot keys and joypad events reach the rule as browser key codes and the standard pad layout | `demo/encounter.gd` (demo only) | through the demo; `test_scene_focus_and_pad_loss` | pass | unknown |
| G4D-04 | Melee: cooldown 0.35 s; nearest creature under 52 px in any direction; damage 1 + Vapper seikleja + 1 reinforced axe in hand; 12 px knockback along the aim | `src/game.js:402-411`, `:415-417` | replay; `test_melee_reach_cooldown_damage_knockback` | pass | unknown |
| G4D-05 | Bow: power, range, speed and damage by charge time; charge capped at 1.5 s; no cooldown on a press; 0.25 s after a shot | `src/model.js:87`, `src/game.js:400-401` | replay; `test_bow_numbers`, `test_bow_taps_and_key_repeat` | pass | unknown |
| G4D-06 | Arrows: substeps of at most 7 px; hit under 20 px from 10 px above the creature, first in list order; water and walls stop them; range runs out; an arrow keeps its scene | `src/game.js:477` | replay (`arrow_grazes_rabbit_20fps`: a pass 19.5 px from a rabbit at 20 fps hits); `test_arrow_flight_hit_and_water`, `test_two_arrows_target_dies_first` | pass | unknown |
| G4D-07 | Wolf: chase inside 150 px, stop past 350 px, 73 px/s, home at 22 px/s, bite under 26 px unless sheltered or at peace; calm after a defeat | `src/model.js:157-159`, `src/game.js:641-646` | replay; `test_wolf_and_cave_enemy_rules`, `test_chase_and_leash_edges` | pass | unknown |
| G4D-08 | Bear range 125 px from home; skeleton and troll within 210 px at 29 px/s, not stopped by peace, still when sheltered; zombies at dusk 260 px out at 23 px/s, gone at dawn with 20 XP | `src/model.js:157-158`, `src/game.js:473`, `:475`, `:508`, `:644` | replay; `test_wolf_and_cave_enemy_rules`, `test_chase_and_leash_edges`, `test_resume_at_one_heart` | pass | unknown |
| G4D-09 | Cave bats: 3 near with 1 health, 6 deep with 2, per cave; 17 px/s; bite under 25 px; torch within 110 px and campfire within 150 px push enemies at 55 px/s | `src/game.js:106-110`, `:469`, `:475` | replay; `test_wolf_and_cave_enemy_rules` | pass | unknown |
| G4D-10 | Nups slows enemies and animals near it (full numbers in GAME-004C) | `src/game.js:474-475`, `:645` | replay (`nups_slows_wolf`) | pass | unknown |
| G4D-11 | A bite takes 1 heart; 2 s of protection (3 s with Kindel süda); bites 2 s plus at most one frame apart at 30, 60 and 144 fps | `src/game.js:470`, `:491` | replay; `test_bite_interval_per_fps` | pass | unknown |
| G4D-12 | Kills pay 8 XP; hostile, zombie and bat loot on the ground 9 px apart for 600 s; peaceful loot to the bag or the ground when full; animals back after 720 s | `src/game.js:344-345`, `:414-417`, `:74-81` | replay; `test_melee_reach_cooldown_damage_knockback` | pass | unknown |
| G4D-13 | Defeat: restore at 1 s (home, full health, hunger and thirst, next day, zombies gone, hostiles calm 12 s, 3 s protection, save); control at 2.7 s with 1.283 s of protection left; bag, skills, XP, tools and drops kept | `src/game.js:471-472`, `src/model.js:213` | replay; `test_defeat_before_and_after_in_memory`, `test_defeat_restores_one_heart_protection` | pass | unknown |
| G4D-14 | A menu, a tool change, focus loss and defeat clear the charge; RT held through a menu does not shoot or charge until pressed again | `src/game.js:283-284`, `:341-342`, `:471`, `:535` | replay; `test_menu_tool_and_blur_cancel_charge` | pass | unknown |
| G4D-15 | Cave entry and exit and house entry clear the charge and arrows; leaving the house keeps arrows | `src/game.js:72-73`, `:389-390` | replay; `test_scene_changes` | pass | unknown |
| G4D-16 | Save and load: what is kept; protection, charge, arrows, daytime zombies and bat health are not; a night load spawns four zombies | `src/game.js:124`, `:31-43`, `:103-110`, `:125` | replay; `test_checkpoint_round_trip`, `test_resume_at_one_heart` | pass | unknown |
| G4D-17 | 0.6 finding: a load rebuilds every bat, so killing them again pays cloth and XP twice | `src/game.js:106-110` | `test_bats_back_after_load_pay_twice` | pass (0.6 behaviour reproduced) | unknown |
| G4D-18 | 0.6 finding: a load drops protection to 0; at 1 heart the defeat comes at frame 5 instead of 120 | `src/game.js:31-43` | `test_resume_at_one_heart` | pass (0.6 behaviour reproduced) | unknown |
| G4D-19 | 0.6 finding: an arrow outlives the defeat and kills a cave bat after Simm is home; outdoor drop and 8 XP; `caveKind` kept | `src/game.js:472`, `:477` | `test_arrow_through_defeat_pays_outdoors` | pass (0.6 behaviour reproduced) | unknown |
| G4D-20 | 0.6 finding: arrow knockback follows the current aim | `src/game.js:417` | `test_knockback_follows_current_aim` | pass (0.6 behaviour reproduced) | unknown |
| G4D-21 | 0.6 finding: a pad going away leaves the charge running | `src/game.js:545` | `test_scene_focus_and_pad_loss` | pass; the later shot is traced from code only | unknown |
| G4D-22 | Distances use V8's `Math.hypot`, bit for bit | V8 | `test_hypot_matches_v8` (403 samples) | pass | unknown |
| G4D-23 | Real terrain (cliffs, dungeon map, volcano lava outdoors), resources, menus, build mode, fishing, the tab hiding, sound and the HUD | `src/game.js` | volcano lava outdoors: see GAME-005 | volcano lava outdoors covered in GAME-005 (G5-08, G5-09); fishing covered in GAME-006 third slice (G6-74 to G6-78); the rest not covered in this package | unknown |
| G4D-24 | Nups beyond following and slowing | `AFTER_ART.md` GAME-004 | see GAME-004E | covered in GAME-004E | unknown |
| G4D-25 | Possible change, not 0.6: save bat health | GAME-004D README | none | proposal, not built | unknown |
| G4D-26 | Possible change, not 0.6: keep protection through a save and load | GAME-004D README | none | proposal, not built | unknown |
| G4D-27 | Possible change, not 0.6: clear arrows at the defeat | GAME-004D README | none | proposal, not built | unknown |
| G4D-28 | Possible change, not 0.6: reset `caveKind` at the defeat | GAME-004D README | none | proposal, not built | unknown |
| G4D-29 | Possible change, not 0.6: arrow knockback along the arrow's flight | GAME-004D README | none | proposal, not built | unknown |
| G4D-30 | Possible change, not 0.6: a short gap between bow presses | GAME-004D README | none | proposal, not built | unknown |
| G4D-31 | Possible change, not 0.6: end or cancel the charge when the pad goes away | GAME-004D README | none | proposal, not built | unknown |

### Player path: the first fight and the first night (GAME-004D)

- Normal start: the fresh start above, after the torch.
- Controller steps and what the player sees:
  1. At night four zombies come from four sides. With the torch in hand (RB) they stop 110 px away; this held for 10 s on the fresh-start route.
  2. For the bow, make Vibu at the workbench (6 wood and 3 fibre). LB and RB select it; hold RT and release to shoot, a longer hold shoots further; X shoots at once.
  3. X with the axe next to an animal swings; a beaten animal drops loot on the ground and gives 8 XP.
  4. At 0 hearts the defeat overlay runs, and Simm wakes at the camp with full hearts the next morning.
- Demo-only shortcuts: F1 to F4 load the meadow wolf, the cave bats, the night zombies and one heart; F5 and F9 save and load; Tab turns the shelter on and off.
- Gaps: where animals roam on the real map, and fights in the real terrain, are not covered.

## GAME-004E: Nups (browser 0.6 meteor, greeting, commands, following and nest work)

Module: `gameplay/GAME-004E/nups_rules.gd`. Tests: `gameplay/GAME-004E/tests/run_tests.gd`. Spec: the `AFTER_ART.md` queue (GAME-004, G4-24), confirmed by Codex at `90eeba8` with four added cases, and browser 0.6 `src/game.js` and `src/model.js`. "Golden" means `gameplay/GAME-004E/fixtures/browser_nups.json`: 61 scripted cases, 1,209 recorded frames and 3,251 track rows, recorded by running 34 browser functions, the keydown and keyup handlers and 10 statements copied out of `src/game.js` with the real `src/model.js` in Node. "Replay" means `test_every_scenario_matches_browser`, which compares every recorded field of every recorded frame within 1e-6 and Nups's position to the bit on every frame. "Through the demo" means `test_scene_routes_match_browser`, which drives 57 of the scenarios with synthetic Godot key and joypad events while the demo walks Simm itself.

PC column: Codex wrote at `90eeba8` that the PC already has a working companion and nest. Fable has not seen the PC; every PC cell stays unknown.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G4E-01 | Meteor: lands on the first frame with time over 55 s on day 1, or at once on a later day; toast and save; falls 1.5 s; not during the defeat overlay | `src/game.js:509`, `:512` | replay; `test_meteor_lands_after_55_seconds_or_on_day_two` | pass | unknown |
| G4E-02 | Greeting: the point at the meteor + (30, 30), under 55 px, outdoors, after the meteor and before friendship; friend and following, 6 star metal, 35 XP, the alien sound, the friend toast only when the star metal fit, save | `src/game.js:375`, `:391`, `:345` | replay; `test_greeting_range_reward_and_order` | pass | unknown |
| G4E-03 | Target for E and pad A: candidates in list order with strict ranges (drops 40, resources 45, crystal and exit 48, NPCs 44, chest, garden, boat, door 42, volcano 60, camp rest 35, workbench 46, cave 58, fire and furnace 48, greeting 55), Simm's height level outdoors, score with the aim, tool and talk terms, ties in list order, a 2-point lock, no candidates clear it; in a boat the whale within 240 px or stepping ashore | `src/game.js:354-377` | replay; `test_targets_score_and_lock`, `test_target_ranges_and_actions` | pass | unknown |
| G4E-04 | The HUD refreshes the target after every update, on the frame the defeat starts and during the overlay; a paused frame does not | `src/game.js:481`, `:493`, `:523`, `:882` | replay; `test_targets_score_and_lock` | pass | unknown |
| G4E-05 | E and pad A act on the target: drop to the bag or "Seljakott on täis."; collect and a 0.28 s cooldown; NPC, chest and garden menus; workbench, campfire and furnace menus; crystal 3 and 55 XP; cave and volcano need pickaxe and torch; exit; camp rest; jump when nothing is in reach; nothing in a menu, the defeat or the cooldown | `src/game.js:379-391`, `:625` | replay; `test_target_ranges_and_actions` | pass | unknown |
| G4E-06 | B / T command: find Nups first; following waits; waiting with the same `inCave` and under 95 px follows with the sound; else too far; every command saves | `src/game.js:394-398` | replay; `test_commands_range_scene_and_guards` | pass | unknown |
| G4E-07 | T ignored as a key repeat, with a modifier, in a menu, before the start and during the defeat; no target and no cooldown. Pad B closes a menu, else leaves build mode, else commands; held B counts once | `src/game.js:525-532`, `:542-572` | replay; `test_commands_range_scene_and_guards`, `test_pad_b_order_and_build_mode`, `test_scene_keyboard_route`, `test_scene_pad_route` | pass | unknown |
| G4E-08 | Godot keys and joypad events reach the rule as browser key codes and the standard pad layout, with View for the bag and Menu for pause | `demo/nups_demo.gd` (demo only) | through the demo; `test_scene_view_and_menu_buttons` | pass | unknown |
| G4E-09 | Following: towards Simm − aim × 28 at 105 px/s while more than 10 px away, a step of at most the distance, x then y against the terrain; no movement in a house, while waiting or in the other scene; in a boat Nups stops at the shore | `src/game.js:476`, `:457-462` | replay; `test_following_step_stop_and_frame_rates`, `test_following_blocked_by_water_and_pillar`, `test_boat_and_house_freeze_nups` | pass | unknown |
| G4E-10 | Slowing: a following Nups in Simm's scene slows enemies within 100 px, 160 px with Täheudu | `src/game.js:474` | `test_slowed_matches_browser` (160 probes), `test_slowed_ranges` | pass | unknown |
| G4E-11 | Scene changes: a following Nups goes to Simm + (35, 20) on cave and volcano entry and exit; a waiting Nups stays; the house moves no Nups and entering it clears `boatId` | `src/game.js:389-390`, `:393`, `:72-73` | replay; `test_scene_changes_take_a_following_nups`, `test_boat_and_house_freeze_nups` | pass | unknown |
| G4E-12 | Defeat: at 1 s a following Nups goes to the camp beside Simm; a waiting Nups stays; control at 2.7 s | `src/game.js:471-472` | replay; `test_defeat_and_morning` | pass | unknown |
| G4E-13 | Nest: a waiting Nups outdoors under 120 px from a nest centre works; every 35 / (1 + 0.5 × Täheleiutaja) s, 2 berries or 4 with Usin abiline, "Nups tõi baasi marju!"; the counter resets to 0 | `src/game.js:476` | replay; `test_nest_work_periods_and_batches`, `test_nest_work_edges_and_full_bag` | pass | unknown |
| G4E-14 | Nest work stops in a menu, in the house and during the defeat; the counter is saved and restored | `src/game.js:476`, `:491-493`, `:882`, `:124` | replay; `test_nest_work_through_pauses_and_reload` | pass | unknown |
| G4E-15 | Save and load: friend, following, Nups position and scene, nest counter, meteor saved; a missing `alienFollowing` loads as following; a friend without a Nups record gets one at Simm + (35, 25) in Simm's scene | `src/game.js:124`, `:36`, `:122` | replay; `test_load_defaults`, `test_module_save_round_trip`, `test_scene_presets_and_checkpoint` | pass | unknown |
| G4E-16 | 0.6 finding: T and pad B command Nups with an NPC or a resource in reach and during the collect cooldown | `src/game.js:394`, `:525-532` | `test_codex_cases_90eeba8` (`command_beside_npc_and_tree`, `command_during_collect_cooldown`) | pass (0.6 behaviour reproduced) | unknown |
| G4E-17 | 0.6 finding: E goes to the scored target; a drop 10 px away beats the greeting 40 px away; Bronkings beats a tree | `src/game.js:354-358` | `test_codex_cases_90eeba8` (`greet_loses_to_drop`, `command_beside_npc_and_tree`) | pass (0.6 behaviour reproduced) | unknown |
| G4E-18 | 0.6 finding: a menu drops the held keys; after it closes Simm stands until the key is pressed again, and Nups stays 8.75 px from its follow point | `src/game.js:283-284`, `:476` | `test_codex_cases_90eeba8` (`follow_npc_menu_mid_walk`, `follow_pause_menu_mid_walk`) | pass (0.6 behaviour reproduced) | unknown |
| G4E-19 | 0.6 finding: a full bag drops a nest batch at Nups with the bag-full toast and no Nups toast; E on it says the bag is full until a slot is free | `src/game.js:476`, `:345`, `:384` | `test_codex_cases_90eeba8` (`nest_full_bag_outdoors_pickup`), `test_nest_work_edges_and_full_bag` | pass (0.6 behaviour reproduced) | unknown |
| G4E-20 | 0.6 finding: with Simm in the cave, a dropped nest batch is filed under the cave | `src/game.js:345` | `test_nest_work_edges_and_full_bag` (`nest_full_bag_simm_in_cave`) | pass (0.6 behaviour reproduced) | unknown |
| G4E-21 | 0.6 finding: a waiting Nups stays where it was through the defeat, in the cave or outdoors; T at the camp is too far | `src/game.js:472`, `:397` | `test_codex_cases_90eeba8` (`defeat_then_back_into_cave`, `defeat_then_walk_back`), `test_defeat_and_morning` | pass (0.6 behaviour reproduced) | unknown |
| G4E-22 | 0.6 finding: a Nups waiting in the forest cave answers T in the volcano cave and comes out at the volcano | `src/game.js:397` | replay (`cave_volcano_confusion`); `test_scene_changes_take_a_following_nups` | pass (0.6 behaviour reproduced) | unknown |
| G4E-23 | 0.6 finding: Nups does not path round water; it stops at the pond edge, and at the shore when Simm takes the boat | `src/game.js:476`, `:457-462` | replay (`follow_stuck_at_pond`, `boat_strands_nups`); `test_following_blocked_by_water_and_pillar`, `test_boat_and_house_freeze_nups` | pass (0.6 behaviour reproduced) | unknown |
| G4E-24 | 0.6 finding: greeting with a full bag gives no friend toast | `src/game.js:391` | `test_greeting_range_reward_and_order` (`greet_full_bag`) | pass (0.6 behaviour reproduced) | unknown |
| G4E-25 | 0.6 finding: where Nups stops (7.49 to 9.99 px) and the frame of a nest batch depend on the frame rate | `src/game.js:476` | `test_following_step_stop_and_frame_rates`, `test_nest_work_periods_and_batches` | pass (0.6 behaviour reproduced) | unknown |
| G4E-26 | Distances use V8's `Math.hypot`, bit for bit | V8 | `test_hypot_matches_v8` (403 samples) | pass | unknown |
| G4E-27 | Simm's movement (the demo copies `src/game.js:495-502`), real terrain and heights, room targets (G4-18), dungeon chests, the rainbow, the prefab home, resting at camp (GAME-005), real resources, menu content, Nups's speech, sound, the HUD and Nups's art | `src/game.js` | resting at camp: see GAME-005 | resting at camp covered in GAME-005 (G5-13); the rest not covered in this package | unknown |
| G4E-28 | Possible change, not 0.6: show the command on the HUD beside the E / A target | GAME-004E README | none | proposal, not built | unknown |
| G4E-29 | Possible change, not 0.6: give the greeting point priority over drops and resources before the greeting | GAME-004E README | none | proposal, not built | unknown |
| G4E-30 | Possible change, not 0.6: resume walking after a menu if the key is still down | GAME-004E README | none | proposal, not built | unknown |
| G4E-31 | Possible change, not 0.6: keep a nest batch at Nups until there is room, or name Nups when it lands on the ground | GAME-004E README | none | proposal, not built | unknown |
| G4E-32 | Possible change, not 0.6: file dropped nest berries under Nups's scene | GAME-004E README | none | proposal, not built | unknown |
| G4E-33 | Possible change, not 0.6: bring a waiting Nups to the camp after the defeat, or name where it waits | GAME-004E README | none | proposal, not built | unknown |
| G4E-34 | Possible change, not 0.6: save and compare the cave kind as well as `inCave` | GAME-004E README | none | proposal, not built | unknown |
| G4E-35 | Possible change, not 0.6: let Nups route round water or join Simm when far behind | GAME-004E README | none | proposal, not built | unknown |
| G4E-36 | Possible change, not 0.6: show the friend toast after a greeting with a full bag | GAME-004E README | none | proposal, not built | unknown |
| G4E-37 | Possible change, not 0.6: keep the remainder when the nest counter resets | GAME-004E README | none | proposal, not built | unknown |

### Player path: meeting Nups (GAME-004E)

- Normal start: a fresh game after 55 s of day 1, or any later day. The toast says "Tähelangus ida pool! Sealt saabub väike külaline."
- Controller steps and what the player sees:
  1. Walk east from the camp to the meteor at tile (45, 27), about 470 px from the start. Within 55 px the prompt says "A / E · Ütle Nupsile tere".
  2. A: 6 star metal and 35 XP; Nups follows behind Simm.
  3. B makes Nups wait, or calls it back from up to 95 px away. With a nest built, Nups brings berries on its own.
- Demo-only shortcuts: F1 to F4, F11 and F12 load presets; F5 and F9 save and load; F6 and F7 enter and leave the caves without the tool check; F8 enters or leaves the house; F10 takes all hearts; Tab toggles build mode; Delete removes a stack.
- Gaps: the meteor toast was not checked on the fresh-start route; the real terrain between the camp and the meteor is not in the demo.

## GAME-005: survival and defeat recovery (browser 0.6 hunger, thirst, heat, lava, the defeat, the morning and resting)

Module: `gameplay/GAME-005/survival_rules.gd`. Tests: `gameplay/GAME-005/tests/run_tests.gd`. Spec: the `AFTER_ART.md` queue (line 5, GAME-005), confirmed by Codex at `39ebf7f` with five named cases (the interrupted one-heart checkpoint, arrows and lava, earlier bat rewards, the time of day and the morning, both Nups states through a defeat), and browser 0.6 `src/game.js` and `src/model.js`. "Golden" means `gameplay/GAME-005/fixtures/browser_survival.json`: 41 scripted cases and 1,040 recorded frames, recorded by running 34 browser functions, the keydown and keyup handlers and 12 statements copied out of `src/game.js` with the real `src/model.js` in Node, plus 15,019 map samples, 9 eruption ages and 403 `Math.hypot` samples. "Replay" means `test_replay_all_scenarios`, which compares every recorded field of every recorded frame within 1e-6. "Through the demo" means `test_scene_routes_match_browser`, which drives 37 of the scenarios with synthetic Godot key and joypad events and the focus-out notification and compares 916 recorded frames.

PC column: Codex reported PC differences at `90eeba8` and `39ebf7f` (row G5-37) and answered three questions at `b37fc89` from a separate Godot run with persistence off and simulated controller input; those cells quote Codex. Fable has not seen the PC; the other PC cells stay unknown.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G5-01 | Clock: world age and time grow by `dt`; at 360 s time wraps to 0 and the day goes up by 1; hunger falls 0.045 a second; ground drops expire on world age | `src/model.js:82` | replay; `test_hunger_and_starving`, `test_clock_dusk_dawn_and_defeat` | pass | unknown |
| G5-02 | Night at time 300: 4 zombies 260 px from Simm and the night toast; back under 300: zombies cleared, a night counted, 20 XP, the dawn toast; the house order checked after the clock every frame | `src/game.js:508`, `:473`, `:811` | replay; `test_clock_dusk_dawn_and_defeat`, `test_direct_edges` | pass | unknown |
| G5-03 | Effects and protection count down during the defeat overlay; the clock, hunger, heat, starving, arrows and enemies stop; an open menu stops the whole update | `src/game.js:491-493`, `:882` | replay; `test_clock_dusk_dawn_and_defeat`, `test_defeat_keeps_and_resets` | pass | unknown |
| G5-04 | Starving: at hunger 0 the timer grows; past 15 s (strict) one heart, the timer to 0 and "Kõht on tühi! Söö marju.", also when protection blocks the heart; nothing else resets the timer | `src/game.js:510` | replay; `test_hunger_and_starving`, `test_starving_tick_lost_under_protection` | pass | unknown |
| G5-05 | Eating: R or pad LT (button 6) eats the first of stew, cooked fish, roast, baked potato, carrot, banana, berries with the 0.6 values, caps at 100 and the maximum hearts; refused silently only at hunger 100 with full hearts; the no-food hint; sound, toast and save; nothing in a menu or the overlay | `src/game.js:420`, `:525-532`, `:542-572`, `src/model.js:264` | replay; `test_eat_order_and_refusal`, `test_direct_edges`, `test_scene_keyboard_route`, `test_scene_pad_route` | pass | unknown |
| G5-06 | The bag's Use: water +60 thirst and −35 heat, refused only at thirst 100 with heat 0 or less; food as eating, refused at hunger 100 with full hearts; the feedback lines; sound and save only when used | `src/game.js:63`, `src/model.js:265-270` | replay; `test_bag_use_water_and_food` | pass | partly per Codex at `b37fc89`: water took heat from 52 to 17 and thirst to 60 |
| G5-07 | Desert outdoors: heat +2 and thirst −0.8 a second; the oasis +8 thirst a second within 70 px (strict) of (3520, 2080); the heat heart past 8 s (strict) at thirst 0 with "PALAV! JOO VETT VÕI LEIA OAAS."; heat −3 a second elsewhere | `src/game.js:507`, `:640` | replay; `test_desert_heat_thirst_and_oasis`, `test_heat_timer_kept`, `test_direct_edges` | pass | unknown |
| G5-08 | The real biome map with the coast wave and the desert ellipse; lava lines more than 3 tiles from tile (132, 112); the eruption phase (warning 215 to 225 s, erupting 225 to 240 s of each 240 s) | `src/model.js:103-112`, `:249`, `:250` | `test_map_matches_browser` (15,019 points, 505 on lava; 9 ages) | pass | unknown |
| G5-09 | Outdoors in the volcano biome with no protection left: a lava line, or an eruption within 140 px (strict) of the crater, costs a heart with the lava toast, at the protection rhythm | `src/game.js:505` | replay; `test_lava_outdoors`, `test_eruption`, `test_direct_edges` | pass | unknown |
| G5-10 | Volcano cave pools: within 24 px (strict) of the four pools, a heart with no toast | `src/game.js:505` | replay; `test_volcano_cave_pools`, `test_direct_edges` | pass | unknown |
| G5-11 | A heart costs 2 s of protection, 3 s with the guardian skill; hearts at 0 start the defeat, also on a frame that starts at 0 hearts after a load | `src/game.js:470`, `:471`, `:493` | replay; `test_defeat_keeps_and_resets`, `test_reload_during_overlay` | pass | unknown |
| G5-12 | The defeat at 1 s: Simm at (992, 992) out of the cave, house and boat; full hearts, hunger and thirst; day +1 and time 0; zombies cleared; hostiles reset; 3 s protection; a following Nups to Simm + (35, 20); save. Kept: world age, heat, both timers, the cave kind, arrows, bats, drops, effects, a waiting Nups. Control at 2.7 s with the morning toast | `src/game.js:472` | replay; `test_defeat_keeps_and_resets`, `test_nups_through_defeat` | pass | differs per Codex at `b37fc89`: the last heart on day 1 at 312 s returns Simm to camp at once with five hearts, still day 1 at 312 s, no night counted; next-day recovery under test by Codex |
| G5-13 | Resting: E or pad A within 35 px (strict) of the camp rest spot (937, 934) outdoors at any time of day, or the bed; world age + (360 − time), day +1, time 0, a night counted with no XP, full hearts, hunger at least 25, thirst at least 50, zombies cleared, the house order checked, save, the morning or house toast | `src/game.js:373`, `:626`, `:634`, `:808` | replay; `test_rest_until_morning`, `test_direct_edges` | pass | unknown |
| G5-14 | The house order finishes on the first check with day at or past the ready day (every plan takes 3 days): the build sound, the house toast, save; entering a house checks it too | `src/game.js:811`, `:72`, `src/model.js:252-261` | replay; `test_house_order_on_new_day` | pass | unknown |
| G5-15 | Save and load: hunger, thirst, heat, both timers, world age, day, time, nights, the house and the cave flags are saved; protection, the overlay, arrows, zombies and bats are not; a blur clears the held keys and saves, during the overlay too; a load rebuilds the bats, starts with no protection and no overlay, and spawns zombies at night | `src/game.js:124`, `:535`, `:31-43`, `:103-110`, `:125` | replay; `test_interrupted_one_heart_checkpoint`, `test_reload_during_overlay`, `test_earlier_bat_rewards` | pass | unknown |
| G5-16 | Godot keys, joypad buttons, the left stick, LT and the focus-out notification reach the rule as browser key codes, the standard pad layout and the blur; seven presets; demo keys F5, F9 to F12 and Tab | `demo/survival_demo.gd` (demo only) | through the demo; `test_scene_keyboard_route`, `test_scene_pad_route`, `test_scene_presets_and_demo_keys` | pass | unknown |
| G5-17 | Distances use V8's `Math.hypot`, bit for bit | V8 | `test_hypot_matches_v8` (403 samples) | pass | unknown |
| G5-18 | 0.6 finding: a starving tick under protection resets the timer and shows the toast with no heart lost | `src/game.js:510` | `test_starving_tick_lost_under_protection` | pass (0.6 behaviour reproduced) | unknown |
| G5-19 | 0.6 finding: a save and load at one heart turns the harmless tick at frame 89 into the defeat at frame 90 (protection is not saved) | `src/game.js:124`, `:510` | `test_interrupted_one_heart_checkpoint` | pass (0.6 behaviour reproduced) | unknown |
| G5-20 | 0.6 finding: food and water are used for almost nothing (a berry at hunger 99.998; water at thirst 100 with heat left) | `src/game.js:420`, `src/model.js:265-270` | `test_eat_order_and_refusal`, `test_bag_use_water_and_food`, `test_direct_edges` | pass (0.6 behaviour reproduced) | unknown |
| G5-21 | 0.6 finding: the heat timer survives drinking, leaving the desert and the defeat; heat is not reset by the defeat (50.32 and 5.03 after 3.25 s at the camp) | `src/game.js:507`, `:472` | `test_heat_timer_kept`, `test_defeat_keeps_and_resets` | pass (0.6 behaviour reproduced) | matches per Codex at `b37fc89`: a 6 s heat timer stayed at 6 through drinking, a checkpoint reload and a later defeat; heat 17 kept at the return; a paying heat tick resets the timer before the hit |
| G5-22 | 0.6 finding: the starving timer is reset only by a starving tick, not by eating | `src/game.js:510` | `test_hunger_and_starving` (in memory, not a recorded scenario) | pass (0.6 behaviour reproduced) | unknown |
| G5-23 | 0.6 finding: lava burns a heart every 121 frames, 181 with the guardian skill; from 5 hearts the defeat at frame 484 | `src/game.js:505`, `:470` | `test_lava_outdoors` | pass (0.6 behaviour reproduced) | unknown |
| G5-24 | 0.6 finding: the eruption kills at 110 px within one eruption (hearts at frames 660 to 1144); the warning does nothing | `src/game.js:505`, `src/model.js:250` | `test_eruption` | pass (0.6 behaviour reproduced) | unknown |
| G5-25 | 0.6 finding: the volcano cave pools hurt with no toast | `src/game.js:505` | `test_volcano_cave_pools` | pass (0.6 behaviour reproduced) | unknown |
| G5-26 | 0.6 finding: a defeat at night skips the night (no night counted, no XP, no dawn toast); the overlay freezes world age | `src/game.js:472`, `:508` | `test_clock_dusk_dawn_and_defeat` | pass (0.6 behaviour reproduced) | differs per Codex at `b37fc89`: a defeat on day 1 at 312 s stays on day 1 at 312 s and counts no night |
| G5-27 | 0.6 finding: resting by day counts a night and jumps world age; three rests in under a second give day 4 and 3 nights | `src/game.js:808` | `test_rest_until_morning`, `test_house_order_on_new_day` | pass (0.6 behaviour reproduced) | matches per Codex at `b37fc89`: A at the tent about 45 s into day 1 moved to day 2, counted one night, paid no XP |
| G5-28 | 0.6 finding: resting into the ready day shows the house toast twice and saves twice on one frame | `src/game.js:808`, `:811` | `test_house_order_on_new_day` | pass (0.6 behaviour reproduced) | unknown |
| G5-29 | 0.6 finding: after a defeat the house is built on the first frame after the overlay (frame 165) | `src/game.js:472`, `:493`, `:811` | `test_house_order_on_new_day` | pass (0.6 behaviour reproduced) | unknown |
| G5-30 | 0.6 finding: a blur during the overlay saves 0 hearts, and a load from it restarts the overlay | `src/game.js:535`, `:493` | `test_reload_during_overlay` | pass (0.6 behaviour reproduced) | unknown |
| G5-31 | 0.6 finding: without the blur a load puts Simm back at the pool before the heart, and the pool takes it again | `src/game.js:124`, `:505` | `test_reload_during_overlay` | pass (0.6 behaviour reproduced) | unknown |
| G5-32 | 0.6 finding: a load after the restore drops the remaining protection (2.48 s at frame 92) | `src/game.js:124`, `:125` | `test_reload_during_overlay` | pass (0.6 behaviour reproduced) | unknown |
| G5-33 | 0.6 finding: an arrow shot before a lava defeat kills volcano bat 9 at frame 206 with Simm at the camp; the cloth lands as an outdoor drop at (1471.82, 1353.32), 8 XP is paid, `caveKind` stays volcano | `src/game.js:472`, `:491-493` | `test_arrow_through_lava_defeat` | pass (0.6 behaviour reproduced) | unknown |
| G5-34 | 0.6 finding: a bat killed before a defeat stays dead in the same session; a load rebuilds every bat | `src/game.js:472`, `:103-110` | `test_earlier_bat_rewards` | pass (0.6 behaviour reproduced) | unknown |
| G5-35 | 0.6 finding: a waiting Nups stays at (1200, 1300) in the volcano cave through the defeat; a following Nups comes to (971.96, 994.53) at the camp | `src/game.js:472` | `test_nups_through_defeat` | pass (0.6 behaviour reproduced) | unknown |
| G5-36 | 0.6 finding: an eruption at the camp does nothing; the camp is outside the volcano biome | `src/game.js:505`, `src/model.js:105-112` | `test_eruption` | pass (0.6 behaviour reproduced) | unknown |
| G5-37 | PC differences reported by Codex at `90eeba8`, `39ebf7f` and `b37fc89`: the PC defeat clears arrows, restores forest bats to 2 health, returns Simm at once and does not move time or day; bat health is local to the live cave; a waiting Nups stays in the forest cave | Codex at `90eeba8`, `39ebf7f`, `b37fc89` | none | not tested here (Fable has not run the PC) | unknown |
| G5-38 | The real target choice for E and pad A (GAME-004B), crafting and cooking, water from the lake or a well, farming, resources and regrowth, paying for the house order, furniture, upgrades, potions, sleep beyond the morning after a defeat, the boat, sound, the HUD and the overlay's look | `src/game.js` | none | not covered in this package | unknown |
| G5-39 | Possible change, not 0.6: keep the starving timer and skip the toast when protection blocks the heart | GAME-005 README | none | proposal, not built | unknown |
| G5-40 | Possible change, not 0.6: save the remaining protection, or give a short protection after every load | GAME-005 README | none | proposal, not built | unknown |
| G5-41 | Possible change, not 0.6: refuse food that adds nothing useful, and water at thirst 100 | GAME-005 README | none | proposal, not built | unknown |
| G5-42 | Possible change, not 0.6: reset the heat timer on drinking, leaving the desert and the defeat, and the heat on the defeat | GAME-005 README | none | proposal, not built | unknown |
| G5-43 | Possible change, not 0.6: a toast for the volcano cave pools | GAME-005 README | none | proposal, not built | unknown |
| G5-44 | Possible change, not 0.6: count a night the same way for a defeat at night and for dawn | GAME-005 README | none | proposal, not built | unknown |
| G5-45 | Possible change, not 0.6: the camp rest spot only at dusk or night, or no night counted when resting by day | GAME-005 README | none | proposal, not built | unknown |
| G5-46 | Possible change, not 0.6: one house toast and one save when resting into the ready day | GAME-005 README | none | proposal, not built | unknown |
| G5-47 | Possible change, not 0.6: no save during the overlay, or save the restored state at its start | GAME-005 README | none | proposal, not built | unknown |
| G5-48 | Possible change, not 0.6: clear arrows at the defeat without paying the late reward | GAME-005 README | none | proposal, not built | unknown |

### Player path: the first day and night (GAME-005)

- Normal start: the fresh start above.
- Controller steps and what the player sees:
  1. Hunger falls 0.045 a second: 86 at nightfall on the fresh-start route. LT eats from the bag.
  2. At 300 s: "Öö saabus. Lõke, tõrvik ja kodu kaitsevad sind." and four zombies.
  3. A within 35 px of the camp rest spot (937, 934), at any time of day: "HEA HOMMIK!", the next day at 0 s, one night counted, no XP. Staying awake to 360 s instead gives "Algab uus päev! Elasid öö üle." and 20 XP.
  4. At 0 hearts: the overlay, then the next morning at the camp (992, 992) with full hearts and everything still in the bag.
- Demo-only shortcuts: F1 to F4 and F6 to F8 load presets (camp at dusk, desert, oasis edge, lava line, crater, volcano cave, one heart); F5 and F9 save and load; F10 enters the volcano cave; F11 adds food and water; F12 drinks; Tab turns the shelter on and off.
- Gaps: walking to the desert and the volcano on the real map is not covered; the demo map is a stand-in.

## GAME-005B: production and farming (browser 0.6 fire, furnace, fuel, garden beds and the clocks)

Module: `gameplay/GAME-005B/production_rules.gd`. Tests: `gameplay/GAME-005B/tests/run_tests.gd`. Spec: the `AFTER_ART.md` queue (line 5, the rest of GAME-005), confirmed by Codex at `b37fc89` ("Start with production and farming. Cover elapsed versus active time at rest, dawn, defeat and reload, interrupted harvest and full inventory, including an actual controller route."), and browser 0.6 `src/game.js` and `src/model.js`. "Golden" means `gameplay/GAME-005B/fixtures/browser_production.json`: 25 scripted cases and 1,046 recorded frames, recorded by running 67 browser functions, the keydown and keyup handlers and 15 statements copied out of `src/game.js` with the real `src/model.js` in Node. "Replay" means `test_replay_all_scenarios`, which compares every recorded field of every recorded frame within 1e-6. "Through the demo" means `test_scene_routes_match_browser`, which drives all 25 scenarios with synthetic Godot key and joypad events and the focus-out notification and compares 1,046 recorded frames.

PC column: quotes Codex's GAME-005B review at `8db54e0`, made on the PC with synthetic controller input. Fable has not seen the PC. Rows Codex did not report stay unknown.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G5B-01 | Reach: a garden bed under 42 px from its centre, a fire or furnace under 48 px, the camp rest spot under 35 px, a room's fire, furnace or bed under 45 px; with no target E is a jump | `src/game.js:360`, `:369`, `:374`, `:621` | replay (`garden_reach_edge`, `fire_reach_edge`); `test_menu_focus_and_repeat` | pass | unknown |
| G5B-02 | A station counts only in its own scene: outdoors, or the room and floor it stands in; none in a cave | `src/game.js:219`, `:452` | replay (`interior_fire`); `test_direct_edges` | pass | not comparable: PC room furniture excludes the fire and the furnace, so a room station was not checked (Codex, `8db54e0`) |
| G5B-03 | Five crops in menu order: carrot 180 s yield 3, potato 240 s yield 4, berries 210 s yield 3, herbs 180 s yield 3, magic flowers 300 s yield 2; free seeds, no watering | `src/model.js:143`, `src/game.js:602` | `test_tables_match_browser`; replay | pass | unknown |
| G5B-04 | Planting stores the crop and `planted` = world age, saves and reopens the menu | `src/model.js:144`, `src/game.js:602` | replay (`pad_garden_route`, `keys_garden_route`) | pass | unknown |
| G5B-05 | Growth is (world age − planted) / duration, capped at 1; stage words at 0.33, 0.66 and 1; minutes left rounded up | `src/model.js:145`, `src/game.js:580` | replay; `test_direct_edges` | pass | unknown |
| G5B-06 | Harvest adds the whole yield or nothing; 10 XP, one harvest counted, save, the menu reopens on the crop list with carrot focused; a refused harvest shows the full-bag toast and leaves the menu as it was | `src/model.js:146`, `src/game.js:601` | `test_finding_harvest_all_or_nothing`, `test_finding_double_a_replants_carrot` | pass | unknown |
| G5B-07 | A growing bed's menu: its line, a progress bar, the disabled harvest button and the grow note; nothing focusable, so A or Enter closes it | `src/game.js:601`, `:161`, `:189` | `test_finding_unripe_bed_a_closes` | pass | unknown |
| G5B-08 | Fire and furnace menus: four recipes each in source order, categories all, tools and supplies; tools shows the empty-list text in place of the list and the fuel button | `src/game.js:227`, `:272-281`, `src/model.js:27-34` | `test_tables_match_browser`, `test_finding_tools_filter_drops_fuel_button` | pass | unknown |
| G5B-09 | Fuel button: 1 wood from the bag or a chest, +120 s, 240 s with the smelter skill, disabled and not focusable without wood, save, reopen | `src/game.js:277` | replay (`cook_pad_route`, `furnace_skills`, `furnace_missing_ore`) | pass | same for 1 wood and 120 s with synthetic controller input (Up, then A); the smelter and the disabled button not reported (Codex, `8db54e0`) |
| G5B-10 | Block order: no fuel above 0 ("Lisa jaama kütust."), then missing materials ("Puudu: N name" in cost order with the amount still needed) | `src/game.js:247-255`, `:427` | replay (`stew_missing`, `furnace_missing_ore`, `furnace_skills`) | pass | unknown |
| G5B-11 | Cook or smelt: pay from the bag, then chests within 120 px (inclusive); the output to the bag; −5 s of fuel, never below 0; 8 XP; craft sound, save, reopen, the "valmis" toast | `src/game.js:265-270`, `src/model.js:129-142` | `test_cooking_and_smelting_routes`, `test_finding_low_fuel_cooks_to_zero`; replay (`chest_radius_edge`, `cook_bag_before_chest`) | pass | same for roast and iron: 5 s of fuel and 8 XP (Codex, `8db54e0`); chests and the clamp at 0 not reported |
| G5B-12 | A cook or smelt whose output does not fit puts the bag and the chests back; no fuel or XP spent | `src/model.js:137-142`, `src/game.js:267` | replay (`cook_full_bag`, `cook_full_bag_chest_refund`) | pass | unknown |
| G5B-13 | Costs: max(1, ceil(amount × (1 − 0.1 × craft rank))); the mason skill doubles slabs | `src/game.js:217`, `src/model.js:137-142` | replay (`furnace_skills`); `test_direct_edges` | pass | unknown |
| G5B-14 | Outdoor stations burn 1 s of fuel per second of active play; stations inside a room never burn | `src/game.js:518` | `test_finding_room_stations_never_burn` | pass | outdoor fuel burned in active play; room stations cannot be built on the PC, not confirmed (Codex, `8db54e0`) |
| G5B-15 | An open menu or the defeat overlay stops the whole update: time, world age, fuel and the autosave timer | `src/game.js:493`, `:882` | `test_finding_menu_freezes_both_clocks` | pass | same for world age and fuel with the station menu open (Codex, `8db54e0`) |
| G5B-16 | Dawn: at 360 s the day goes up by 1, time 0, a night counted, 20 XP and the dawn toast; crops and fuel carry on | `src/game.js:508` | replay (`dawn_in_play`) | pass | unknown |
| G5B-17 | Resting until morning: world age + (360 − time), day + 1, time 0, a night counted, save; fuel unchanged | `src/game.js:808` | `test_finding_rest_grows_crops_not_fuel` | pass | same: a rest moved world age from 2.367 to 360 and fuel stayed at 114.583 (Codex, `8db54e0`) |
| G5B-18 | The defeat: both clocks frozen; at 1 s camp, full hearts, day + 1, time 0, save, world age kept; at 2.7 s the morning toast; menus, E and A do nothing during it | `src/game.js:472` | `test_finding_defeat_keeps_world_age`; `test_direct_edges` | pass | same for the clocks: in a next-morning defeat world age stayed at 360.1 and fuel at 114.483 through recovery, then both moved in play (Codex, `8db54e0`) |
| G5B-19 | Save writes beds, crops, fuel, world age, bag and chests; the autosave runs when its timer passes 10 s; a blur saves; a reload loads the last save; no wall clock | `src/game.js:31-43`, `:124-125`, `:522`, `:535` | `test_finding_reload_returns_to_last_save`; replay (`autosave_edge`) | pass | a private checkpoint kept both fuel values (Codex, `8db54e0`); autosave timing and the blur not reported |
| G5B-20 | Opening a menu pauses and clears held keys; focus goes to the menu's last row if it has one, else the first ready recipe, else the first row | `src/game.js:164`, `:283-339` | `test_menu_focus_and_repeat`; replay | pass | differs without fuel: the PC focused each station's first recipe; 0.6 focuses the first focusable row, the fuel button when wood is at hand (Codex, `8db54e0`) |
| G5B-21 | Focusable rows: recipe rows always, other buttons when enabled; with none, the close button has the focus and A or Enter closes | `src/game.js:160-161`, `:189` | `test_finding_unripe_bed_a_closes`, `test_finding_tools_filter_drops_fuel_button` | pass | unknown |
| G5B-22 | Keys in a menu: Escape closes, arrows and WASD move, Enter and Space choose, PageUp and PageDown change the category; E does nothing; key repeats are ignored | `src/game.js:525-533` | `test_scene_keyboard_route`, `test_menu_focus_and_repeat`, `test_direct_edges` | pass | unknown |
| G5B-23 | Pad in a menu: B or Menu closes; D-pad or the stick past 0.40 moves at once, after 260 ms, then every 85 ms; A chooses; LT and RT change the category at the fire and furnace; LB and RB change the main tab | `src/game.js:550-562` | `test_menu_focus_and_repeat`, `test_scene_pad_route`; replay (`menu_repeat_timing`) | pass | same thresholds in the PC code: over 0.40, 260 ms, then 85 ms (Codex, `8db54e0`); two-column navigation needs its own coverage |
| G5B-24 | Pad outside a menu: the left stick walks 105 px a second past 0.18; A acts as E | `src/game.js:498`, `:542-576` | `test_scene_pad_route`; replay (`pad_garden_route`, `cook_pad_route`) | pass | unknown |
| G5B-25 | The controller and keyboard routes through the demo: Godot key, joypad button and joypad axis events give the recorded frames | `demo/production_demo.gd` | `test_scene_routes_match_browser` (25 scenarios, 1,046 frames) | pass | Codex drove the station menus with synthetic controller input on the PC (`8db54e0`); no physical controller reported |
| G5B-26 | 0.6 finding: an interrupted harvest loses nothing; a ripe crop stays ripe through closing the menu with B or Menu and walking away | `src/model.js:145` | replay (`interrupted_harvest`) | pass (0.6 behaviour reproduced) | unknown |
| G5B-27 | 0.6 finding: the recipe detail at the fire and the furnace says "Valmista see laagri meisterdamislaual." and the furnace's location line says "Kütus ja toiduvalmistamine" | `src/game.js:262-264`, `:275` | replay (the menu rows of `furnace_skills`, `cook_pad_route`) | pass (0.6 behaviour reproduced) | unknown |
| G5B-28 | Workbench crafting (proposed for the house slice), the house, furniture, upgrades, building placement, the chest menu, resources and regrowth, water sources, eating, the charm gear's heart, the pointer, the HUD, sound and the menus' real layout | `src/game.js` | none | not covered in this package | unknown |
| G5B-29 | Possible change, not 0.6: burn room stations like outdoor ones, or say that a fire indoors does not burn down | GAME-005B README | none | proposal, not built | unknown |
| G5B-30 | Possible change, not 0.6: one rule for skipped time across resting and a defeat | GAME-005B README | none | proposal, not built | unknown |
| G5B-31 | Possible change, not 0.6: take what fits from a harvest, or say how many slots it needs | GAME-005B README | none | proposal, not built | unknown |
| G5B-32 | Possible change, not 0.6: after a harvest, focus the harvested crop or the close button | GAME-005B README | none | proposal, not built | unknown |
| G5B-33 | Possible change, not 0.6: keep the fuel button in every category, or hide tools at the fire and furnace | GAME-005B README | none | proposal, not built | unknown |
| G5B-34 | Possible change, not 0.6: on an unripe bed, focus a close button and show the time left | GAME-005B README | none | proposal, not built | unknown |
| G5B-35 | Possible change, not 0.6: let E choose inside a menu | GAME-005B README | none | proposal, not built | unknown |
| G5B-36 | Possible change, not 0.6: name the station in the recipe description and give the furnace its own location line | GAME-005B README | none | proposal, not built | unknown |
| G5B-37 | Possible change, not 0.6: save when a menu closes | GAME-005B README | none | proposal, not built | unknown |

### Player path: the first garden and the first roast (GAME-005B)

- Normal start: after the fresh start, with 9 wood and 5 stone (the pickaxe opens the camp rocks): Y builds a Kastpeenar (4 wood, 1 stone) and a Lõke (5 wood, 4 stone) at the camp. Raw meat comes from an animal (GAME-004D).
- Controller steps and what the player sees:
  1. A at the bed opens the crop list; the D-pad picks Porgand; A plants it (free). After 180 s of world age it is ripe; A harvests 3 carrots at once.
  2. A at the fire: the fuel button has the focus. A adds 1 wood for 120 s. The D-pad moves to Küpsetatud liha; A cooks it for 5 s of fuel and 8 XP.
  3. An open menu stops the crops and the fuel. A rest at the camp rest spot grows the crops to the morning and burns no fuel.
- Demo-only shortcuts: F1 to F4 and F6 to F8 load presets; F5 and F9 save and load; F10 sets the hearts to 0; F11 adds wood and meat; F12 plays 60 s at once.
- Gaps: building the bed and the fire belongs to GAME-005C; hunting the meat belongs to GAME-004D; the route was not played as one recording.

## GAME-005C: house, building and workbench crafting (browser 0.6 house service, prefab home, build mode, placement and the craft menu)

Module: `gameplay/GAME-005C/house_rules.gd`. Tests: `gameplay/GAME-005C/tests/run_tests.gd`. Spec: the `AFTER_ART.md` queue (line 5, the rest of GAME-005), named by Codex at `b37fc89` ("Then house, furniture and upgrades. Split if useful.") and widened at `8db54e0` ("including the remaining workbench recipes. Check room identity, stairs and order arrival across sleep and reload, interrupted placement, full inventory and a real input sequence."), and browser 0.6 `src/game.js` and `src/model.js`. "Golden" means `gameplay/GAME-005C/fixtures/browser_house.json`: 38 scripted cases with 1,538 recorded frames and 11 placement probes with 6,325 answers, recorded by running 77 browser functions, the keydown and keyup handlers and 17 statements copied out of `src/game.js` with the real `src/model.js` in Node. "Replay" means `test_replay_all_scenarios` and `test_probes_match_browser`, which compare every recorded field within 1e-6 and every probe answer exactly. "Through the demo" means `test_scene_routes_match_browser`, which drives all 38 scenarios with synthetic Godot key and joypad events, the focus-out notification and the demo keys F9, F10 and F11, and compares 1,538 recorded frames.

PC column: quotes Codex's GAME-005C review at `11c545c`, made on Windows with synthetic pad events, prepared materials and positions and private scratch state, plus one fact from the GAME-005B review at `8db54e0` (G5C-43). Fable has not seen the PC. Rows Codex did not report stay unknown.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G5C-01 | Targets: the workbench under 46 px from (1027, 928), the prefab door under 55 px, room items under 45 px, the way out at (192, 256) under 50 px | `src/game.js:354-378`, `:619-622` | replay (`craft_bench_menu`, `prefab_enter_leave`); `test_scene_presets_and_demo_keys` | pass | unknown |
| G5C-02 | The house service is a row of the outdoor build menu; it needs Simm outdoors and at most 65 px from Bronkings at (1120, 960) | `src/game.js:248`, `:272-281` | replay (`house_order_at_bronkings`); preset F2 | pass | pass per Codex: Y near Bronkings selected the first house row (`11c545c`) |
| G5C-03 | Build lists: outdoors every building but the eight house parts, plus the service; indoors only the 13 indoor ids; sorted by `basicRecipeOrder`, unknown ids last, ties in recipe order | `src/game.js:223`, `:271-281` | `test_finding_build_menus_list_no_house_parts`; replay | pass | differs: the PC indoor menu has nine entries, with no ceiling, manual stairs, fire or furnace; outdoors omits several browser furnishings; neither list has floor, wall, window, door or roof (Codex, `11c545c`) |
| G5C-04 | Categories: craft all, tools, supplies; build outdoors all, house, furniture, lighting; indoors all, furniture, lighting, structure; a recipe's group by service, gear or tool, Lamp suffix and house part | `src/game.js:226-227` | replay (`craft_bench_menu`, `build_menu_outdoors`, `stairs_need_ceilings`) | pass | unknown |
| G5C-05 | Location lines: at the bench, by hand away from it, and the build menu's own line | `src/game.js:275` | replay (the menu rows) | pass | unknown |
| G5C-06 | Craft block order, first reason wins: owned, needs the bench, needs the base tool, needs a shore, station fuel, missing materials | `src/game.js:247-255` | replay (`craft_*`); `test_workbench_crafting` | pass | unknown |
| G5C-07 | Owned: the service at home level 3, gear once made, the bag at 40 slots, a tool once in the tools | `src/game.js:246` | replay (`craft_tools_keyboard`, `craft_bag_upgrades`, `house_fully_upgraded`) | pass | unknown |
| G5C-08 | Costs: max(1, ceil(amount × (1 − 0.1 × craft rank))); the house service keeps its full price | `src/game.js:217` | replay (`craft_skill_discount`); `materials_skill` probe; `test_direct_edges` | pass | unknown |
| G5C-09 | An item pays and adds its output all or nothing; a full bag refuses it with the full-bag toast | `src/model.js:137-142`, `src/game.js:267` | replay (`craft_full_bag`) | pass | unknown |
| G5C-10 | Gear sets its flag and the hearts follow max hearts (the charm: 5 to 6); the bag upgrade adds 5 slots; a tool joins the tools; each craft 8 XP, craft sound, save, the menu reopens, "<name> valmis!" | `src/game.js:265-270`, `src/model.js:79` | replay (`craft_gear_pad`, `craft_bag_upgrades`, `craft_tools_keyboard`) | pass | unknown |
| G5C-11 | Materials come from the bag, then chests within 120 px | `src/model.js:129-131` | replay (`craft_chest_materials`); `materials` probe | pass | unknown |
| G5C-12 | Water needs a water point on rings of 20 to 70 px round Simm, outdoors; it costs nothing | `src/game.js:252`, `:421` | replay (`craft_away_from_bench`, `craft_water_shore`) | pass | unknown |
| G5C-13 | House plans: 25 wood, 15 stone, 6 fibre; 45 wood, 12 slabs, 4 iron; 60 wood, 20 slabs, 8 glass, 3 crystal; three days each; the row offers the next plan | `src/model.js:252`, `src/game.js:809` | `test_tables_match_browser`; replay (`house_upgrade_order`, `house_fully_upgraded`) | pass | pass per Codex for the first plan: A paid 25 wood, 15 stone and 6 fibre (`11c545c`); the other plans not reported |
| G5C-14 | The plot: five tiles wide round tile (24, 33), from three rows above the door to one below; any outdoor building there blocks an order | `src/model.js:257-259` | replay (`house_order_plot_occupied`); plot probes; `test_direct_edges` | pass | unknown |
| G5C-15 | Ordering pays from the bag and chests, sets the ready day to day + 3, clears the camp resources round the plot for good, build sound, save, reopen, "Bronkings alustas tööd. Valmis kolme päeva pärast." | `src/model.js:260`, `src/game.js:265`, `:810` | replay (`house_order_at_bronkings`) | pass | pass per Codex for payment; a day 1 order survived a checkpoint (`11c545c`) |
| G5C-16 | Order refusals in order: the ready day, fully upgraded, the plot, the distance to Bronkings, missing materials | `src/game.js:248` | replay (`house_order_*`, `house_fully_upgraded`) | pass | unknown |
| G5C-17 | Completion once the day reaches the ready day: on every frame of play, on entering the house and on resting; level up, order cleared, build sound, house toast, save | `src/model.js:261`, `src/game.js:72`, `:508`, `:808`, `:811` | replay (`house_completes_at_midnight`, `house_completes_on_rest`, `order_arrives_after_reload`) | pass | pass per Codex: two rests and crossing into day 4 completed the house; resting indoors with an upgrade due also completed it (`11c545c`) |
| G5C-18 | The house box blocks walking: x strictly between 704 and 864, y strictly between 960 and 1068.8 | `src/model.js:263` | `test_direct_edges` | pass (direct module test) | unknown |
| G5C-19 | Entering: a bed at (3, 3) and a chest at (8, 3) only when the room is empty, stairs at (9, 6) on each floor below the top, Simm at (192, 240), the way out to (784, 1114), the home toast, save | `src/game.js:72`, `src/model.js:182` | replay (`prefab_enter_leave`, `prefab_upper_floors`) | pass | pass per Codex: the empty prefab gave a bed and a chest; the upgrade added stairs (`11c545c`) |
| G5C-20 | Floors: up when ceilings cover tiles 2 to 9 by 2 to 7 and stairs stand, or in the prefab home below its top floor; Simm at (192, 224), "KORRUS N"; otherwise the ceiling text; the way out goes down one floor, and on floor 1 leaves | `src/game.js:73`, `:632-633`, `src/model.js:170` | replay (`prefab_upper_floors`, `stairs_need_ceilings`, `stairs_with_ceilings`) | pass | pass per Codex: A went up and down and left after a short pause (`11c545c`) |
| G5C-21 | Room identity: room items carry the room and the floor; only Simm's room and floor count; a save and reload keep the room, the floor and the items | `src/model.js:127-128`, `src/game.js:124` | `test_across_rest_and_reload` (`room_floors_reload`) | pass | differs: a PC checkpoint kept the home level and four furniture records but has no current room or floor identity (Codex, `11c545c`) |
| G5C-22 | Choosing a building starts build mode: the menu closes, rotation "auto", no cursor, the help toast; in pad mode the cursor appears at once | `src/game.js:265` | replay (`build_fire_keyboard`, `build_chest_pad`) | pass | unknown |
| G5C-23 | The build point: the cursor tile's centre in pad mode, otherwise 48 px along the aim; the cursor starts at the tile 48 px along the aim | `src/game.js:424`, `:426` | replay (`build_fire_keyboard`, `pad_mode_keyboard_place`) | pass | unknown |
| G5C-24 | The cursor: D-pad up, down, left, right in that order, then the right stick past 0.5; a new direction at once, the same after 280 ms, then every 140 ms; tiles 2 to 9 by 2 to 7 in a room, 2 to 189 by 2 to 141 outdoors | `src/game.js:425`, `:566` | replay (`build_chest_pad`, `build_interior_pad_clamp`, `build_too_far_pad`) | pass | pass per Codex for one step: Right, then A placed a table (`11c545c`) |
| G5C-25 | Inputs in build mode: E, A or RT place; Q, Space or X rotate a wall or a door only; Escape or B end; B or Y reopen the build menu without ending | `src/game.js:423`, `:525-533`, `:542-576` | replay; `test_scene_keyboard_route`, `test_scene_pad_route` | pass | unknown |
| G5C-26 | Placement, first reason wins: no type, a cave, 145 px or more, outside the room area, outdoor-only type indoors, the world edge, the plot, a built house, water or no sea for the boat, a path (cave 75 px, bench 32 px inclusive, people under 30 px), a tree, stone or stump under 25 px, the layer taken, no floor, Simm in the way, missing materials | `src/game.js:428-449` | `test_probes_match_browser` (6,325 answers); `test_placement_rules` | pass | PC refused a table in the exit lane (Codex, `11c545c`); the other reasons not reported |
| G5C-27 | Layers: floors, roofs, ceilings, the desk and wall lamps, everything else; a roof, wall, door or window needs a floor | `src/game.js:445-446` | `open_ground` probe | pass | unknown |
| G5C-28 | Bodies on Simm's tile: a wall, window, door, chest, table or bed is refused; lamps, fire, furnace, garden, beacon and nest are allowed | `src/game.js:447`, `src/model.js:200-209` | `open_ground` probe; replay (`build_on_simm_pad`) | pass | unknown |
| G5C-29 | Placing pays, adds the building (with room and floor indoors), stores a set rotation, gives a fire or furnace 0 fuel and a chest an empty store, removes forage under 25 px for 360 s, the beacon flag and toast, 5 XP, build sound, save, the placed toast; build mode stays on | `src/game.js:451-454` | replay (`build_*`) | pass | unknown |
| G5C-30 | Interrupted placement: build mode survives a menu, a defeat and running out of materials; a reload ends it | `src/game.js:472`, `:28-43` | replay (`menu_during_build_mode`, `defeat_in_build_mode`, `build_runs_out`, `reload_in_build_mode`) | pass | differs on the defeat: a pending fire survived the start of the defeat and was cleared by the end of the recovery (Codex, `11c545c`) |
| G5C-31 | A reload loads the last save with the order, the room and the floor, rebuilds the camp resources, calls `spawnZombies` at night, shows "Tere tagasi, Simm!"; build mode, cursor, input mode, categories and remembered rows start over | `src/game.js:28-43`, `:91`, `:121`, `:125` | `test_across_rest_and_reload`; replay (`reload_in_build_mode`) | pass | unknown |
| G5C-32 | The controller and keyboard routes through the demo: Godot key, joypad button and joypad axis events give the recorded frames | `demo/house_demo.gd` | `test_scene_routes_match_browser` (38 scenarios, 1,538 frames) | pass | unknown |
| G5C-33 | 0.6 finding: the build menus never offer floor, stone floor, wall, window, door or roof, so a new game cannot build its own house | `src/game.js:271`, `:274` | `test_finding_build_menus_list_no_house_parts` | pass (0.6 behaviour reproduced) | same: no floor, wall, window, door or roof in either PC list (Codex, `11c545c`) |
| G5C-34 | 0.6 finding: rotation does nothing for any part the menus offer | `src/game.js:423` | `test_finding_rotation_does_nothing` | pass (0.6 behaviour reproduced) | unknown |
| G5C-35 | 0.6 finding: a defeat does not end build mode | `src/game.js:472` | `test_finding_defeat_keeps_build_mode` | pass (0.6 behaviour reproduced) | differs: build mode ends by the end of the recovery on the PC (Codex, `11c545c`) |
| G5C-36 | 0.6 finding: after the pad has been used, keyboard E places at the pad cursor | `src/game.js:426` | `test_finding_keyboard_e_uses_pad_cursor` | pass (0.6 behaviour reproduced) | unknown |
| G5C-37 | 0.6 finding: with D-pad right and down held, only down moves | `src/game.js:566` | `test_finding_dpad_reads_down_before_right` | pass (0.6 behaviour reproduced) | unknown |
| G5C-38 | 0.6 finding: a rest that completes the order shows the house toast twice, saves twice and shows no morning toast | `src/game.js:808` | `test_finding_rest_shows_house_toast_twice` | pass (0.6 behaviour reproduced) | differs: the PC morning routine writes one combined day and house message (Codex, `11c545c`) |
| G5C-39 | 0.6 finding: an order completes on the first frame of the ready day wherever Simm is, before the dawn toast | `src/game.js:508` | `test_finding_order_completes_on_first_frame_of_day` | pass (0.6 behaviour reproduced) | same location rule: the PC checks orders at dawn without a location gate (Codex, `11c545c`); the order against the dawn toast not reported |
| G5C-40 | 0.6 finding: anything in the room at the first entry stops the free bed and chest | `src/game.js:72` | `test_finding_room_items_stop_bed_and_chest` | pass (0.6 behaviour reproduced) | same: an existing table stopped both gifts in a PC rules check (Codex, `11c545c`) |
| G5C-41 | 0.6 finding: the fire, furnace, craft and build branches of `openModal` at `:311-335` are never reached | `src/game.js:289`, `:311-335` | GAME-007 `test_gap_menu_branches_unreachable` (a source check of `:221`, `:272-281`, `:289`, `:311`, `:322` and `:326` in the recorded `game.js`) | pass (source check in GAME-007) | unknown |
| G5C-42 | 0.6 finding: the house service ignores the craft skill | `src/game.js:217` | `test_direct_edges` | pass (direct module test) | unknown |
| G5C-43 | 0.6 finding: a fire and a furnace can be built indoors | `src/game.js:271` | `room` probe; replay (`build_interior_table` menu rows) | pass (0.6 behaviour reproduced) | differs: no fire or furnace in the PC room menu (Codex, `8db54e0` and `11c545c`) |
| G5C-44 | Player-built houses (GAME-005D, proposed), the chest and garden menus, talking to Bronkings, gathering and regrowth timing, zombies, eating, the pointer, the camera turn, height, the HUD, sound and the menus' real layout | `src/game.js` | none | not covered in this item | unknown |
| G5C-45 | Possible change, not 0.6: offer the house parts in the outdoor build menu again, or drop player-built houses | GAME-005C README | none | proposal, not built | unknown |
| G5C-46 | Possible change, not 0.6: hide the rotate input when the chosen part cannot turn | GAME-005C README | none | proposal, not built | unknown |
| G5C-47 | Possible change, not 0.6: end build mode on a defeat | GAME-005C README | none | proposal, not built | unknown |
| G5C-48 | Possible change, not 0.6: let keyboard E place at the aim point again after a key press | GAME-005C README | none | proposal, not built | unknown |
| G5C-49 | Possible change, not 0.6: move the cursor diagonally, or by the last direction, when two D-pad directions are held | GAME-005C README | none | proposal, not built | unknown |
| G5C-50 | Possible change, not 0.6: one house toast and one save when a rest completes the order | GAME-005C README | none | proposal, not built | unknown |
| G5C-51 | Possible change, not 0.6: furnish the first visit even when the room has items, or say why no bed appears | GAME-005C README | none | proposal, not built | unknown |
| G5C-52 | Possible change, not 0.6: remove the unreachable menu branches | GAME-005C README | none | proposal, not built | unknown |
| G5C-53 | Possible change, not 0.6: let the craft skill lower the house price, or say that it does not | GAME-005C README | none | proposal, not built | unknown |
| G5C-54 | Possible change, not 0.6: decide whether a fire and a furnace may stand indoors on the PC, and whether they burn fuel there | GAME-005C README | none | proposal, not built | unknown |

### Player path: the first house (GAME-005C)

Asked by Codex at `8db54e0`. Each step names the recording that shows it; no single recording runs the whole path.

- Normal start: an existing 0.6 adventure on any day, at the camp, with 25 wood, 15 stone and 6 fibre gathered (gathering is not in this slice) and nothing built on the plot south-west of the camp.
- Controller steps and what the player sees:
  1. Walk to Bronkings, east of the workbench, to within 65 px. Y opens the build menu; the house row is first; A orders. The materials leave the bag, "Bronkings alustas tööd. Valmis kolme päeva pärast." shows and the trees round the plot are gone (`house_order_at_bronkings`).
  2. Play on, or rest with A at the camp rest spot. On the first frame of the ready day the build sound plays and "Sinu maja on valmis! Uks ootab laagrist edelas." shows; the house stands at tile (24, 33) (`house_completes_at_midnight`, `house_completes_on_rest`). A reload before or after keeps the order or the house (`order_arrives_after_reload`, `house_rest_then_reload`).
  3. Walk to the door, A enters. A bed and a chest stand in the room; "Sinu kodu. Puhka voodis või sisusta tuba." shows (`prefab_enter_leave`).
  4. Y opens the indoor list; choose a table; the D-pad moves the tile, A places it, B ends build mode (`build_interior_table`, `build_interior_pad_clamp`).
  5. Back at Bronkings, the row now offers the large forest house for 45 wood, 12 slabs and 4 iron (`house_upgrade_order`).
- Demo-only shortcuts: F2 starts at Bronkings with the materials, F3 on day 3 at 355 s with the order due, F4 at the door of a level 3 home, F7 inside a level 1 home with furniture materials. F9 reloads the in-memory save, F10 empties the hearts, F11 opens the craft tab, F12 plays 60 s.
- Gaps: gathering the materials, the days between the order and the house, zombies on those nights, talking to Bronkings and the pointer are not in this slice. The demo starts from presets, not from a fresh game. The browser 0.6 bridge under "Player paths" records the whole route from a fresh game to the large forest house.

## GAME-006, first slice: region encounters and objectives (browser 0.6 region creatures, people's requests, loot pickup, the whale, the rainbow and the eight objectives)

Module: `gameplay/GAME-006/region_rules.gd`, run with GAME-004D's `combat_rules.gd` copied unchanged beside it. Tests: `gameplay/GAME-006/tests/run_tests.gd`. Spec: the `AFTER_ART.md` queue (line 6, GAME-006) and Codex's `a575394` ("starting with the remaining region encounters and objectives [...] Provide a small, playable, controller-driven encounter with placeholder visuals, data, tests and a clear way to reach it. Keep proposed balance and unconfirmed encounters opt-in. Cover failed attempts, defeat, return and one-time rewards."), browser 0.6 `src/game.js` and `src/model.js`, and the family notes `docs/MATTIAS-NEW-IDEAS.md` and `docs/MATTIAS-BOSS-CONCEPTS.md` on Codex's branch. "Golden" means `gameplay/GAME-006/fixtures/browser_region.json`, recorded by running `src/model.js` and three pieces copied out of `src/game.js` (`:97`, `:100`, `:581-585`) in Node: 17 region creatures, 24 objective states, 16 hand-ins, 6 whale runs, 31 rainbow days and 12 rainbow claims.

PC column: quotes Codex's Windows trials reported at `fdbc512` (build 09c, simulated pad input) and `878a7bf` (preview 10, simulated controller, from an empty bag unless a prepared state is named). Codex calls them local trials. Fable has not seen the PC. Rows without a quote stay unknown. At `878a7bf` Codex also recalculated the rainbow placement from the terrain answers recorded in `fixtures/browser_rainbow.json` and agreed on 456 candidates across 27 cases and all 17 placements; that checks the recording, not a PC run.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G6-01 | Five hostiles at tile corners with health 7 for the bear and 4 for the rest; twelve wild animals at tile centres with health from the creature table | `src/game.js:97`, `:100`, `src/model.js` `creatureHealth` | `test_region_table_matches_browser` | pass | unknown |
| G6-02 | Loot per creature, among them skeleton bone 2 and iron ore 1, troll troll moss 2 and stone 2, polar bear fur 3 and frost shard 1 | `src/model.js:222` | `test_region_table_matches_browser` | pass | Codex `fdbc512`, 09c: a jaguar took five axe hits and gave two fangs and one fur, as the table has it (health 5, fang 2, fur 1) |
| G6-03 | The eight objectives are computed from the state every time; step 7's text counts the nights; three nights close it | `src/model.js:91-100` | `test_objectives_match_browser` (24 states); `test_direct_edges` | pass | unknown |
| G6-04 | HUD line: the first open step's title and " · Seikluspäevik ↑", else "Sinu seiklus jätkub" | `src/game.js:215` | `test_objectives_match_browser` (against the recorded steps; the HUD line itself was read as text, not recorded) | pass | unknown |
| G6-05 | Tracker: the first pickaxe step until the pickaxe, counting chests within 120 px; then the first person in list order with an open request, counting the bag; then the first open step; then "Sinu seiklus jätkub" | `src/game.js:581-585`, `src/model.js:129-130`, `:203-207` | `test_objectives_match_browser` | pass | unknown |
| G6-06 | The six people, where they stand, what they ask for and what they pay | `src/model.js:171-178` | `test_npc_table_matches_browser` | pass | unknown |
| G6-07 | A person is a target under 44 px; A opens the dialog; the hand-in button is enabled only when the bag alone can pay an open request; a disabled button cannot take focus and Close has focus; Bronkings also has the house button | `src/game.js:368`, `:605` | `test_karjon_loop_by_pad`; `test_dialog_close_focus_and_bronkings`; `test_direct_edges` | pass | unknown |
| G6-08 | The hand-in pays and adds the rewards all or nothing, sets the one-time flag and gives 35 XP; a reward that does not fit changes nothing and shows "TEE SELJAKOTIS RUUMI." | `src/model.js:179`, `src/game.js:605` | `test_hand_ins_match_browser` (16 cases); `test_full_bag_hand_in_and_pickup` | pass | unknown |
| G6-09 | After a hand-in: craft sound, save, the dialog reopens on the thanks text with Close focused | `src/game.js:605` | `test_karjon_loop_by_pad`; `test_scene_presets_and_checkpoint` | pass | unknown |
| G6-10 | A drop is a target under 40 px; A takes the whole stack or nothing, with "Korjasid oma asjad üles." or "Seljakott on täis."; A does nothing during the 0.35 s swing cooldown | `src/game.js:365`, `:380`, `:384` | `test_full_bag_hand_in_and_pickup`; `test_karjon_loop_by_pad`; `test_direct_edges` | pass | unknown |
| G6-11 | Failed attempt: a skeleton hit and left walks home with its damage kept | GAME-004D rules, `src/game.js` creature update | `test_failed_attempt_keeps_damage` | pass | Codex `878a7bf`, preview 10: enemy wounds were kept |
| G6-12 | Defeat and return: one bite at one heart; at 1 s Simm is at camp with five hearts on day 2 at time 0; the skeleton is home, calm for 12 s, with its damage kept; the bag and the ground keep their bones; the overlay ends at 2.7 s; the walk back and the win | GAME-004D rules | `test_defeat_and_return`; `test_scene_pad_route` | pass | Codex `878a7bf`, preview 10: a defeat on the skeleton hill and the recovery on day two |
| G6-13 | One-time reward: Karjon pays once; the flag and the reward come back from a save; three new bones buy nothing | `src/model.js:179` | `test_karjon_loop_by_pad`; `test_one_time_reward_survives_reload` | pass | Codex `fdbc512`, 09c: two skeletons gave four bones and Karjon accepted three; `878a7bf`, preview 10: four bones, one Karjon payment |
| G6-14 | A hostile's drop expires after 600 s; a killed skeleton comes back after 720 s with full health near its home | GAME-004D rules | `test_bones_expire_and_skeletons_return` | pass | unknown |
| G6-15 | In a boat the target is the whale under 240 px of (5856, 2048) or the way out; drops are never targets | `src/game.js:362` | `test_whale_by_pad`; `test_whale_full_bag_pearl_at_sea` | pass | unknown |
| G6-16 | The whale game step: band centre 0.5 + sin(2t)·0.28, marker +0.72 or −0.48 a second, progress +0.32 inside 0.2 or −0.08, caught at 1, gone at 35 s | `src/model.js:180` | `test_whale_matches_browser` (6 runs, every recorded frame within 1e-9); `test_whale_by_pad` (caught on frame 188, as the browser) | pass | Codex `878a7bf`: holding RT lost the whale at about 35 s |
| G6-17 | The whale menu: A at the whale opens a fresh game; Start clears the held flag; pad A and Enter do nothing during play; B closes and keeps the game; escaping closes the menu with "VAAL UJUS EDASI. PROOVI JÄLLE!" | `src/game.js:607-617` | `test_whale_escape_close_and_repeat`; `test_whale_keyboard_without_pad`; `test_direct_edges` | pass | unknown |
| G6-18 | Holding: RT or Space with a pad; with no pad a fresh Space keydown during play, released by Space up; key repeats are ignored; RT counts as down over 0.25 | `src/game.js:529`, keydown and keyup handlers, `down()` | `test_whale_keyboard_without_pad`; `test_direct_edges`; `test_scene_pad_route` | pass | unknown |
| G6-19 | Release: one more whale released, a pearl to the bag or the ground, 20 XP, the menu closes, save; the thanks toast only when the pearl went into the bag | `src/game.js:611` | `test_whale_by_pad`; `test_whale_full_bag_pearl_at_sea` | pass | Codex `fdbc512`, 09c: a pearl earned and taken ashore on one trip; `878a7bf`: three releases paid three pearls and 60 XP |
| G6-20 | Rainbow days: from day 2 when the 32-bit hash of the day falls under 8 of 100 (31 of the days 1 to 400) | `src/model.js:221` | `test_rainbow_matches_browser` | pass | Codex's separate rainbow test agreed on 31 eligible days of 400 (`878a7bf`) |
| G6-21 | Rainbow claim: within 45 px, outdoors, outside caves, not claimed, not expired, room for 3 gold; 25 XP | `src/model.js:232`, `src/game.js:372`, `:382` | `test_rainbow_matches_browser` (12 claims) | pass | Codex `878a7bf`: 12 claim cases agreed; a prepared day 10 paid 3 gold and 25 XP with A |
| G6-22 | The controller and keyboard routes through the demo: Godot key, joypad button and joypad axis events reach the dialog, the hand-in, the whale game, the defeat and the presets | `demo/region_demo.gd` | `test_scene_pad_route`, `test_scene_keyboard_route`, `test_scene_presets_and_checkpoint` | pass (synthetic events) | unknown |
| G6-23 | 0.6 finding: the tracker shows people in list order, so Karjon's request shows only after Leina, Bronkings and Salty are done | `src/game.js:581-585` | `test_karjon_loop_by_pad`; `test_objectives_match_browser` | pass (0.6 behaviour reproduced) | unknown |
| G6-24 | 0.6 finding: hand-ins count only the bag, while the first pickaxe step and crafting count nearby chests | `src/model.js:179`, `:129-130` | `test_hand_ins_match_browser` ("three bones in a nearby chest only") | pass (0.6 behaviour reproduced) | unknown |
| G6-25 | 0.6 finding: with the hand-in button disabled, A closes the dialog | `src/game.js:605`, `:189` | `test_karjon_loop_by_pad` | pass (0.6 behaviour reproduced) | unknown |
| G6-26 | 0.6 finding: a pearl that does not fit falls on the sea and cannot be picked up; the 20 XP are paid anyway | `src/game.js:611`, `:362` | `test_whale_full_bag_pearl_at_sea` | pass (0.6 behaviour reproduced) | Differs. Codex `878a7bf`, prepared full bag: the current PC lets the pearl be recovered from the boat after a slot is freed, one pearl and 20 XP in total; Codex keeps it apart from 0.6 and from G6-52 |
| G6-27 | 0.6 finding: the whale game has no limit | `src/game.js:607-611` | `test_whale_escape_close_and_repeat` (three pearls) | pass (0.6 behaviour reproduced) | Codex `878a7bf`: three releases paid three pearls and 60 XP |
| G6-28 | 0.6 finding: holding RT the whole time never catches the whale | `src/model.js:180` | `test_whale_matches_browser` ("always" escapes at frame 2101) | pass (0.6 behaviour reproduced) | Codex `878a7bf`: holding RT lost the whale at about 35 s |
| G6-29 | 0.6 finding: on a keyboard the Space press that starts the whale game does not hold the marker | `src/game.js` keydown handler | `test_whale_keyboard_without_pad` | pass (0.6 behaviour reproduced) | unknown |
| G6-30 | 0.6 finding: hostiles never heal while alive, through a retreat and through Simm's defeat | GAME-004D rules | `test_failed_attempt_keeps_damage`; `test_defeat_and_return` | pass (0.6 behaviour reproduced) | Codex `878a7bf`: enemy wounds were kept |
| G6-31 | 0.6 finding: bones renew (600 s drops, 720 s returns) while Karjon's reward stays one-time | GAME-004D rules, `src/model.js:179` | `test_bones_expire_and_skeletons_return`; `test_one_time_reward_survives_reload` | pass (0.6 behaviour reproduced) | unknown |
| G6-32 | 0.6 finding: a done objective opens again when its condition stops holding | `src/model.js:91-100` | `test_objectives_match_browser` ("gathered wood back to 0", "pickaxe lost") | pass (0.6 behaviour reproduced) | unknown |
| G6-33 | 0.6 finding: the hand-in saves, so an earlier save loaded afterwards still finds the request done | `src/game.js:605` | `test_scene_presets_and_checkpoint` | pass (0.6 behaviour reproduced) | unknown |
| G6-34 | Not 0.6, PROPOSED: the family placeholders are off unless the caller opts in; only the demo's F6 preset and its F10 switch do | GAME-006 README | `test_family_placeholders_off_by_default` | pass (opt-in default) | unknown |
| G6-35 | Not 0.6, PROPOSED: a boss stand-in that is a 0.6 troll with 12 health on the volcano's north side; full health again after Simm's defeat; a one-time reward of 2 crystals; no return | GAME-006 README, `docs/MATTIAS-BOSS-CONCEPTS.md` (undefined there) | `test_family_boss_opt_in` | pass (proposal, opt-in) | unknown |
| G6-36 | Not 0.6, PROPOSED: a penguin marker on the snow that cannot be hit and does nothing | GAME-006 README, `docs/MATTIAS-NEW-IDEAS.md` (undefined there) | `test_family_boss_opt_in`; `test_family_placeholders_off_by_default` | pass (proposal, opt-in) | unknown |
| G6-37 | Water travel beyond stepping out (G6-48), the remaining areas (caves, volcano terrain, jungle), NPC stories beyond the requests, other events, the endgame, heights and cliffs, the real target choice, the journal screen, the bucket, Kristallkuningas and the tree boss | `src/game.js`, the family notes | none | not covered in this slice; later: the boat and the caves G6-56 to G6-73, fishing and the cave discovery G6-74 to G6-83, NPC stories and the endgame G6-84 to G6-93, heights, jumps and the area name G6-94 to G6-102, the cave chests, the home door, the crop label, room furniture and finished-house tiles G6-103 to G6-112; the journal screen, the bucket and the two bosses are still open | unknown |
| G6-38 | Possible change, not 0.6: show the tracked person by distance or by what Simm carries | GAME-006 README | none | proposal, not built | unknown |
| G6-39 | Possible change, not 0.6: let hand-ins count nearby chests | GAME-006 README | none | proposal, not built | unknown |
| G6-40 | Possible change, not 0.6: keep a pearl that does not fit in the boat, or keep the release button until the bag has room | GAME-006 README | the first is built opt-in as G6-52 | proposal; first half built opt-in | unknown |
| G6-41 | Possible change, not 0.6: cap the whale game per day, or pay the pearl once | GAME-006 README | none | proposal, not built | unknown |
| G6-42 | Possible change, not 0.6: count the held Space that started the whale game as holding | GAME-006 README | none | proposal, not built | unknown |
| G6-43 | Open question for the family: boss health, attacks, warnings, rewards, and whether a defeat resets the fight | `docs/MATTIAS-BOSS-CONCEPTS.md` | none | open | unknown |
| G6-44 | Revision for `fdbc512`. The rainbow check runs once a second of play, from 90 s into the day, once a day; the day is marked as checked before the eligibility and indoor tests | `src/model.js:224-226`, `src/game.js:506` | `test_rainbow_placement_matches_browser` (gate cases); `test_rainbow_expires_and_day_gates` | pass | unknown |
| G6-45 | The rainbow's place: 24 points 320 px from Simm at (day × 0.731 + i) × 2.4, rounded to tile centres; the first inside the bounds, dry, at Simm's height and clear of solid buildings | `src/model.js:227-228` | `test_rainbow_placement_matches_browser` (27 recorded cases, every candidate compared, browser terrain answers) | pass | unknown |
| G6-46 | The rainbow lasts 120 s, is announced and saved when it appears, and is cleared at the first world second after it ends | `src/model.js:225`, `:229`, `src/game.js:506` | `test_rainbow_route_by_pad`; `test_rainbow_expires_and_day_gates` | pass | unknown |
| G6-47 | The rainbow's pickup: within 45 px the A prompt "Otsi vikerkaare lõpust kulda"; A gives 3 gold, 25 XP, the toast and a save, once | `src/game.js:372`, `:382` | `test_rainbow_route_by_pad` (F7 preset, by pad) | pass | Codex `878a7bf`: a prepared day 10 paid 3 gold and 25 XP with A; in the clearing a second A picked up a nearby herb |
| G6-48 | Stepping out of the boat: rings of 24 to 84 px, 16 directions, the first dry point open on foot at height 0; the boat stays on its tile; save; otherwise the shore message | `src/game.js:636`, `:461` | `test_leave_boat` (expected points worked out by hand) | pass | unknown |
| G6-49 | 0.6 finding: a rainbow day can pass without a rainbow (indoors at the check, or no point fits) | `src/model.js:226-229` | `test_rainbow_placement_matches_browser` ("in a cave at the check", "inside a house at the check", "volcano slope, day 36", "at sea in a boat, day 86"); `test_rainbow_expires_and_day_gates` | pass (0.6 behaviour reproduced) | unknown |
| G6-50 | 0.6 finding: the rainbow is about 320 px away for 120 s; only the arc on screen and the toast point to it | `src/game.js:793`, `:372`, `:506` | `test_rainbow_route_by_pad` (distance, lifetime); the drawing read from source only | pass for distance and lifetime; drawing not tested | Codex `878a7bf`: the forest point was hard to see |
| G6-51 | 0.6 finding: a rainbow's gold cannot be claimed from the boat | `src/game.js:362` | `test_rainbow_expires_and_day_gates` | pass (0.6 behaviour reproduced) | unknown |
| G6-52 | Not 0.6, PROPOSED, opt-in: a full-bag whale pearl waits in the boat (saved) and comes ashore to the bag or to Simm's feet; XP paid once at the release; off by default, F8 preset | GAME-006 README, Codex `fdbc512` | `test_pearl_kept_in_boat_opt_in`; `test_whale_full_bag_pearl_at_sea` (switch off: finding 4 kept) | pass (proposal, opt-in) | Codex `878a7bf`: the PC recovers the pearl from the boat once a slot is free, which differs from this opt-in; labelled separately |
| G6-53 | Not 0.6: the family switch can be called any number of times; off removes the penguin and every stand-in; `reload_world` makes the loaded world match the switch; a recorded win stays and pays nothing again | GAME-006 README, Codex `fdbc512` | `test_family_switch_twice_off_reload_and_win`; `test_scene_presets_and_checkpoint` (F10) | pass (opt-in) | unknown |
| G6-54 | Known difference from 0.6: inside one world second the rainbow check runs after the cave discovery and creature returns, not before; only the save written for a new rainbow can differ | `src/game.js:506` | none | documented, not tested | unknown |
| G6-55 | Possible changes, not 0.6: check the rainbow's day only outdoors or retry later in the day; show the rainbow on the tracker or compass while it lasts | GAME-006 README | none | proposal, not built | unknown |

### Player path: Karjon's bones (GAME-006)

Each step names the test or preset that shows it; no browser 0.6 game was played for this slice.

- Normal start: an existing 0.6 adventure after the pickaxe, with the axe in hand, at the camp. Karjon's request is open; the tracker shows Leina's request until Leina, Bronkings and Salty are done (finding G6-23).
- Controller steps and what the player sees:
  1. Walk east and north to Karjon at (1280, 832). A opens the dialog: "TOO KOLM LUUD LUUKEREDELT. KOOPA JAOKS VAJAD KIRKAT JA TÕRVIKUT.", bones 0/3, the button disabled, Close focused. A closes it (`test_karjon_loop_by_pad`).
  2. Walk north-east onto the snow to the skeletons at (1568, 384) and (1664, 256). Within 210 px a skeleton walks in. X swings; four hits kill it for 8 XP and leave bone 2 and iron ore 1 on the ground. Wait for the swing cooldown, then A picks each stack up (`test_karjon_loop_by_pad`).
  3. A failed attempt: run off and the skeleton walks home with its damage (`test_failed_attempt_keeps_damage`). A defeat: at one heart one bite ends at camp on the next morning with the bones still in the bag (`test_defeat_and_return`, preset F2).
  4. Back at Karjon with four bones: A, A. Three bones go, frost shard 2 and wood 10 come in, 35 XP, "AITÄH, SIMM! SA OLED TORE SÕBER." with Close focused. Talking again shows "ÜLESANNE TEHTUD" and pays nothing (`test_karjon_loop_by_pad`, preset F3).
- Demo-only shortcuts: F1 at camp with the tools, F2 at one heart beside the first skeleton, F3 at Karjon with four bones, F4 in the boat beside the whale, F6 the opt-in family placeholders, F7 a rainbow day at camp, F8 the opt-in pearl kept in the boat, F10 the family placeholders on or off. F5 saves to memory and F9 loads it.
- Gaps: the arena is flat. In 0.6 the skeletons stand at height 1 and Karjon at height 0, so the real walk may need a jump that this slice does not test. The tracker order means a real player may not see Karjon's request on the HUD at all. Gathering the earlier tools, Leina's, Bronkings' and Salty's requests and the journal screen are not in this slice.

### Player path: a rainbow day (GAME-006 revision for `fdbc512`)

Each step names the test or preset that shows it; no browser 0.6 game was played.

- Normal start: any outdoor day that `rainbowEligible` accepts (day 10 is the first). Simm is outdoors at 90 s into the day.
- Controller steps and what the player sees:
  1. At the first world second from 90 s the rainbow appears about 320 px away with the toast "Haruldane vikerkaar! Selle lõpus peitub kuld." and the game saves. From camp on day 10 it is at (1104, 688), north-north-east (`test_rainbow_route_by_pad`, preset F7).
  2. Walk with the left stick to the gold at the arc's right foot. Within 45 px the A prompt reads "Otsi vikerkaare lõpust kulda" (`test_rainbow_route_by_pad`).
  3. A: 3 gold, 25 XP, "Leidsid vikerkaare lõpust kulda!", a save. A again does nothing, and no second rainbow comes that day (`test_rainbow_route_by_pad`).
  4. Unclaimed, it is gone at the first world second after 120 s (`test_rainbow_expires_and_day_gates`).
- Gaps: the arena is flat with no water near camp, so placement on the real map is checked only against the recorded browser answers (`test_rainbow_placement_matches_browser`). A day spent in a cave or a house at 90 s has no rainbow (G6-49).

## GAME-006, second slice: the boat, the coast and the caves (browser 0.6 boat placement, boarding, paddling, landings, the forest cave and the volcano, and the A target where several compete)

Module: `gameplay/GAME-006/region_rules.gd` with GAME-004D's `combat_rules.gd` and GAME-004B's `target_policy.gd` copied unchanged beside it, on the 0.6 terrain in `fixtures/real_terrain.gd`. Tests: `gameplay/GAME-006/tests/run_tests.gd`. Spec: Codex's `878a7bf` ("Continue GAME-006 with actual boarding, boat placement, navigation, region access and remaining events [...] Include a short route from normal play, blocked landings and return after interruption. Record where A has competing targets and the result. Keep proposals isolated."). Browser evidence: `fixtures/boat_route.json` (browser 0.6 played in headless Chromium 158 with a synthetic pad, 32 steps) and `fixtures/browser_travel.json` (the browser's own terrain and landing code run in Node 22).

PC column: Codex's `878a7bf` trials did not cover the boat or the caves, so every row is unknown.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G6-56 | Boat placement reasons in 0.6 order: in a cave, 145 px or more away, a room, the map edge, the home plot, sea water only, the walkway, a tree or stone within 25 px (not berries, herbs, a branch, a pebble or sand), a taken tile, then the missing materials | `src/game.js:428-449` | `test_boat_placement_reasons`; `test_boat_route_by_pad` (the land tile refused as in the recording) | pass | unknown |
| G6-57 | The boat costs 25 wood, 2 iron and 4 fibre, less 10 percent per craft rank rounded up; the bag pays first and chests within 120 px the rest; the id is "b", the world age, the tile; 5 XP, a save and the toast | `src/model.js:50`, `:129`, `src/game.js:217`, `:450-455` | `test_boat_placement_reasons`; `test_boat_route_by_pad` (the id `b82.34660000000129:158:65` and 5 XP as recorded) | pass | unknown |
| G6-58 | Boarding: the boat id goes into the state, Simm moves to the boat's tile centre, the toast shows and the game saves | `src/game.js:635` | `test_boat_route_by_pad`; `test_boat_placement_reasons` (the save) | pass | unknown |
| G6-59 | The 0.6 terrain: the coast, water judged at tile centres, both lakes and the pond, biomes, heights, building boxes grown by 5 px, the house prefab and the cave hall with its 7 px corner test | `src/model.js:83-122`, `:200-209`, `:243-248`, `:263` | `test_real_terrain_matches_model` (5,016 points, 144 rows); `test_rims_match_browser` (1,999 tile centres, 3,000 cave-wall points, 3,400 building points) | pass | unknown |
| G6-60 | `blocked`: room walls, the cave hall, the map edge, only sea water in the boat, and water, the prefab and buildings on foot (furniture in rooms: G6-108) | `src/game.js:457-462` | `test_rims_match_browser` (4,208 answers in the boat); the landing tests | pass | unknown |
| G6-61 | Paddling: GAME-004D's movement on the 0.6 terrain; about 170 px in 2 s; the boat stops at the water edge | `src/game.js:498`, `:461` | `test_boat_route_by_pad` | pass (the stop within 1.5 px of the recorded x 5152) | unknown |
| G6-62 | Stepping ashore and blocked landings along the whole coast, beside buildings and at the map edges | `src/game.js:636` | `test_coast_landings_match_browser` (355 cases within 0.001 px); `test_blocked_landings_match_browser` (8 cases, 96 answers each) | pass | unknown |
| G6-63 | The caves: without both the pickaxe and the torch only the hint; inside, Simm at 48 px above the hall's exit with the bow charge and arrows cleared and a save; the exit leads to 48 px below the mouth used; the volcano leads to the same hall | `src/game.js:388-390` | `test_boat_route_by_pad` (the forest cave as recorded); `test_volcano_entry_and_exit` | pass; the volcano is read from source, not recorded in the browser | unknown |
| G6-64 | The A target through GAME-004B's policy: aim, held target, ranges, the level test and the order of kinds | `src/game.js:354-376`, `:481-482` | `test_recorded_targets_match_browser` (32 prompts and held targets); `test_aim_and_level_reach_the_policy` | pass | unknown |
| G6-65 | Interruptions: the pause menu stops the trip; a reload keeps Simm in the boat with no held target; a defeat at sea wakes Simm at camp on the next day | `src/game.js:125`, `:472`, `:510` | `test_boat_route_by_pad`; `test_boat_defeat_at_sea` | pass | unknown |
| G6-66 | On load, Simm standing in water without a boat moves to the nearest open tile centre within 5 tiles | `src/game.js:464` | `test_shore_recovery_on_reload` | pass; which tile wins a tie is not tested | unknown |
| G6-67 | 0.6 finding: in the boat A reaches only the whale or the way out; `:369-371` never run | `src/game.js:362` | `test_recorded_targets_match_browser`; `test_boat_route_by_pad` | pass (0.6 behaviour reproduced) | unknown |
| G6-68 | 0.6 finding: A right after entering the cave hall jumps (the exit is exactly 48 px away, range under 48); A right after leaving goes back in (48 px, range 58) | `src/game.js:388-390`, `:354-376` | `test_boat_route_by_pad` | pass (0.6 behaviour reproduced) | unknown |
| G6-69 | 0.6 finding: the boat record moves only when Simm steps ashore; after a defeat at sea it stays where Simm last boarded it | `src/game.js:636`, `:472` | `test_boat_route_by_pad`; `test_boat_defeat_at_sea` | pass (0.6 behaviour reproduced) | unknown |
| G6-70 | 0.6 finding: the landing search reaches 84 px; chests in a column leave gaps a landing uses, beds on three columns refuse it | `src/game.js:636`, `src/model.js:209` | `test_blocked_landings_match_browser` | pass (0.6 behaviour reproduced) | unknown |
| G6-71 | 0.6 measurement, not a rule: path lengths from camp to the cave, Salty, the volcano and the sea, with and without one-level jumps | `fixtures/browser_travel.mjs` section 5 | none in Godot; recorder output only | recorded, not tested | unknown |
| G6-72 | Possible changes, not 0.6: move or mark the boat after a defeat at sea; avoid the cave's A bounce on entering and leaving | GAME-006 README | none | proposal, not built | unknown |
| G6-73 | Demo only: F11 Salty's beach, F12 the cave mouth, P places the boat as a stand-in for Y, the boat row and A | `demo/region_demo.gd` | `test_scene_travel_presets` | pass (demo) | not for the PC |

### Player path: Salty's beach by boat and the hidden cave (GAME-006 second slice)

The browser steps were played in browser 0.6 in headless Chromium with a synthetic pad (`fixtures/boat_route.json`). The module steps name the test that replays them. No physical controller and no family play.

- Normal start: a new game from the title screen. Prepared from the game's own save at the cave mouth: the pickaxe, the torch and the boat's materials (25 wood, 2 iron, 4 fibre).
- Controller steps and what the player sees:
  1. Walk from camp to the hidden cave mouth at (2068, 962), about 14 s in the browser. The prompt reads "A / E · Sisene salakoopasse". Without the pickaxe and torch A gives only the hint (browser step 3; `test_boat_route_by_pad`).
  2. With both tools A enters the cave hall at (1024, 880) with the toast "Uuri koopasaale. Väljapääs on valguskaare juures." The exit is exactly 48 px away, so the prompt says jump. One stick tap down and the prompt reads "A / E · Mine metsa"; A leaves to (2080, 976), where the cave is the target again (G6-68).
  3. Walk to Salty's beach and push east into the water: Simm stops on the last land tile at (5055, 2097) and the tree 34 px away is the target. Y, the boat row, A: build mode. The beach tile gives "Paat vajab merevett."; the first sea tile places the boat for 5 XP (G6-56, G6-57). The boat at 17.5 px now beats the tree.
  4. B, then A at the boat: Simm sits in it at (5072, 2096) with "Aeruta vasaku kangi või WASD-ga. A kaldal väljub." The stick paddles about 170 px in 2 s. Within 240 px of the whale A offers the whale game; about 270 px from land A gives "Väljumiseks aeruta ranna lähedale." (G6-61, G6-67).
  5. Menu opens the pause menu and the stick moves nothing; B closes it. The tab is hidden and the page opened again from the save: Simm is still in the boat at the same spot (G6-65).
  6. Paddle north-west and push west into the shore: the boat stops at x 5152. A steps ashore at (5143, 1788) and the boat record moves to tile (161, 55). Beside it the boat at 27.7 px beats a tree at 40.6 px and A boards again (G6-62, G6-69).
  7. Prepared from that save: one heart and an empty stomach in the boat 150 px from land. About 15 s later the last heart goes, Simm wakes at camp on day 2, and the boat stays at (161, 55) (G6-65, G6-69).
- Demo-only shortcuts: F11 Salty's beach with the materials, P places the boat, F12 the cave mouth with the tools.
- Gaps: the module does not replay this route's walks on land; the route test puts Simm at the recorded positions. (Since the fifth slice the 0.6 terrain has heights, and that slice's route replays walks on land, G6-99.) The volcano entry is read from source and not recorded in the browser. The build menu is GAME-005C's; the module test places the boat directly.

## GAME-006, third slice: fishing and the cave discovery (browser 0.6 shore points, casting, the wait and the catch, what ends a cast, the HUD line with the rod, and finding the hidden cave)

Module: `gameplay/GAME-006/region_rules.gd` (fishing) and GAME-004D's `combat_rules.gd` (the cave discovery, unchanged). Tests: `gameplay/GAME-006/tests/run_tests.gd`. Spec: Codex's `878a7bf` ("Continue GAME-006 with actual boarding, boat placement, navigation, region access and remaining events, then stories and endgame as planned."). Browser evidence: `fixtures/browser_events.json` (nine pieces of `src/game.js` copied as exact text and run with the real `src/model.js` in Node 22) and `fixtures/events_route.json` (browser 0.6 played in headless Chromium 158 with a synthetic pad, 22 steps).

PC column: Codex's `878a7bf` trials did not cover fishing or the cave discovery, so every row is unknown.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G6-74 | Shore point: none in a cave or a room; rings of 20 to 70 px in steps of 10, 16 directions on each; the first point that is water | `src/game.js:421` | `test_shore_points_match_browser` (4,702 positions) | pass (within 1e-9 px; 3,002 of 3,473 equal to the last bit) | unknown |
| G6-75 | Casting with the rod: X, RT or Space; a second press puts the rod away; no shore point gives the shore hint; a cast gives its toast | `src/game.js:400`, `:422`, `:532`, `:566`, `:570` | `test_fishing_timelines_match_browser`; `test_fishing_by_pad`; `test_events_route_by_pad` | pass | unknown |
| G6-76 | The wait: more than 12 px from the start ends it (strict, in floats); after 3 s 1 fish (2 with Kalameister), 8 XP, the fish sound, the catch toast if the fish fitted, and a save; a full bag drops the fish for 600 s | `src/game.js:511`, `:345` | `test_fishing_timelines_match_browser` (23 timelines); `test_fishing_by_pad`; `test_events_route_by_pad` | pass | unknown |
| G6-77 | What ends a cast: the number keys, any menu, a defeat, a new game, a page load; LB, RB and damage do not; X with a menu button in one pad read casts and then ends; a menu opened by an earlier A in the same read stops the cast | `src/game.js:341`, `:342`, `:285`, `:471`, `:48` | `test_fishing_same_read_and_interruptions`; `test_events_route_by_pad` | pass; A on a chest with X in one read not exercised (chests are another module here) | unknown |
| G6-78 | The HUD line with the rod: build mode, the waiting line, the bow's charge, an A target, the rod with a shore point, the jump line; hidden while paused or defeated | `src/game.js:478-483` | `test_fishing_by_pad`; `test_fishing_same_read_and_interruptions`; `test_events_route_by_pad` | pass | unknown |
| G6-79 | Cave discovery: outdoors, not yet found, under 160 px at the world second; the toast and a save; entering the cave sets the flag without the toast | `src/game.js:506`, `:389` | `test_cave_discovery_matches_browser` (655 positions, 272 found); `test_cave_discovery_by_play`; `test_events_route_by_pad` | pass | unknown |
| G6-80 | Known difference from 0.6: the fishing check runs after GAME-004D's update, not before the meteor, Nups and the creatures; only a frame where the catch falls together with a defeating hit or Nups filling the last slot can differ | `src/game.js:511` | none | documented, not tested | unknown |
| G6-81 | 0.6 findings: LB and RB keep a cast while the number keys end it; a tree's A line hides the rod line; the tool in hand is not saved; with Kalameister and 19 fish in a full bag both fish drop; damage does not end a cast | `src/game.js:341-342`, `:345`, `:481`, `:511` | `test_fishing_timelines_match_browser`; `test_fishing_by_pad`; `test_events_route_by_pad` | pass (0.6 behaviour reproduced) | unknown |
| G6-82 | Possible changes, not 0.6: the rod line beside an A target, LB and RB treated like the number keys, the tool in hand in the save, the cave toast on entering first | GAME-006 README | none | proposal, not built | unknown |
| G6-83 | Demo only: G the camp lake's east shore with the rod, H south of the hidden cave with the cave not yet found | `demo/region_demo.gd` | `test_scene_event_presets` | pass (demo) | not for the PC |

### Player path: the first fish and the hidden cave (GAME-006 third slice)

The browser steps were played in browser 0.6 in headless Chromium with a synthetic pad (`fixtures/events_route.json`). The module steps name the test that replays them. No physical controller and no family play.

- Normal start: a new game from the title screen. Prepared from the game's own save at the cave mouth: 4 wood and 2 fibre added (the rod's cost). Then the save from the end of that part, unchanged.
- Controller steps and what the player sees:
  1. Walk from camp towards the hidden cave. About 13 s in, 95.7 px from the cave, the toast "Leidsid peidetud koopa!" shows and the game saves (G6-79).
  2. Walk to the workbench, A, the rod row, A: "Õng valmis!" and 8 XP. B, then RB until the rod is in hand.
  3. Walk to a quiet spot on the camp lake's south shore at (465, 880). The HUD reads "RT / tühik · Püüa kala". X casts with the toast "Õng vees… oota natuke ja hoia paigal." and the line "Õng vees… kala näkkab varsti" (G6-75, G6-78).
  4. Keep still 3 s: "Kala käes! Lõkkel saad selle küpsetada.", one fish and 8 XP (G6-76).
  5. X casts and X again puts the rod away: "Õng on kokku pandud." X and then the stick south: the cast ends once Simm is past 12 px, with a toast. X and then RB to the hand: the cast stays and the second fish comes. X and then Menu: the pause menu ends the cast and no fish comes (G6-76, G6-77).
  6. At camp, away from water, X: "Kalapüügiks mine veekogu kaldale." (G6-75).
  7. Loading that save: the hand is in use, and RB or key 6 picks the rod. At the east shore at (720, 608) a tree 6 px away gives "A / E · Raiu puud"; X still casts. A wolf from the den at (768, 704) bites Simm down to one heart and the third fish still comes (G6-81).
- Demo-only shortcuts: G the east shore with the rod, H south of the cave with the cave not yet found.
- Gaps: the module does not replay the walks; the route test puts Simm at the recorded positions. Making the rod is GAME-005C's workbench crafting and cooking the fish is GAME-005B's fire; neither is replayed here. The map screen's cave marker is not modelled.

## GAME-006, fourth slice: NPC stories and the endgame (browser 0.6 people after their requests, the tracker, the HUD line and the journal at the end, and the star beacon)

Module: `gameplay/GAME-006/region_rules.gd` (the objectives, the dialog and the hand-in from the first slice; `build_placement` and `place_build` for the boat and the beacon; `reload_world`). Tests: `gameplay/GAME-006/tests/run_tests.gd`. Spec: Codex's `878a7bf` ("Continue GAME-006 with actual boarding, boat placement, navigation, region access and remaining events, then stories and endgame as planned.") and `AFTER_ART.md` item 6. Browser evidence: `fixtures/endgame_route.json` (browser 0.6 played in headless Chromium 158 with a synthetic pad, 15 steps). GDD means `docs/GAME-DESIGN-DOCUMENT.md` at `878a7bf`.

What 0.6 has: each person's one request and the done dialog after it; no story after the hand-in. The endgame is journal step 8, the star beacon; after it the HUD and the tracker read "Sinu seiklus jätkub", and there is no ending screen. GDD lines 46 and 189 say the same.

PC column: Codex's `878a7bf` trials did not cover the people after their requests or the beacon, so every row is unknown.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G6-84 | A person after the hand-in: the thanks, "HEAD SEIKLEMIST!", the disabled "ÜLESANNE TEHTUD" button, Close in focus; no second line, request or story | `src/game.js:605`, `:189`; `src/model.js:179`; GDD line 189 | `test_endgame_route_by_pad` | pass | unknown |
| G6-85 | The last hand-in by pad: the carrots paid, 4 herbs and 8 wood added, 35 XP (level 1 to 2 in the route), no toast | `src/model.js:179`, `:78`; `src/game.js:605` | `test_endgame_route_by_pad` | pass | unknown |
| G6-86 | The tracker after the last request moves from the person to the first open journal step | `src/game.js:581-587` | `test_endgame_route_by_pad` | pass | unknown |
| G6-87 | Placing the beacon: no tile within 30 px of a person, no water; paid from the bag and chests; forage under it taken for 360 s; `beaconBuilt`, the crystal sound and its toast, 5 XP, the build sound, the save, the placed toast; the building id as 0.6 writes it | `src/game.js:428-455`; `src/model.js:41` | `test_endgame_route_by_pad` (three tiles from the browser's cursor, a lake tile, forage); `test_boat_placement_reasons` | pass | unknown |
| G6-88 | After the beacon: "Sinu seiklus jätkub · Seikluspäevik ↑" on the HUD, "Sinu seiklus jätkub · Avasta ja ehita oma maailma." on the tracker; kept after a reload | `src/game.js:215`, `:584` | `test_endgame_route_by_pad` | pass | unknown |
| G6-89 | The journal's 14 rows: eight steps with their number or ✓ and the active step, six people with ✓ or !; a person's row never gets the `complete` class | `src/game.js:289` | `test_endgame_route_by_pad` (at the start and the end); GAME-002's journal tests | pass | unknown |
| G6-90 | A save with Nups as a friend and no position puts Nups 35 px right and 25 px below Simm on load | `src/game.js:122` | `test_endgame_route_by_pad` | pass | unknown |
| G6-91 | 0.6 findings: the beacon's toast is replaced by the placed toast in the same call and never shows; the hand-in gives no toast; nothing follows the beacon; at 1280×720 the dialog scrolls 133 of the portrait's 180 px out of view | `src/game.js:454`, `:123`, `:605` | `test_endgame_route_by_pad`; browser screenshots | pass for the first three (0.6 behaviour reproduced); the layout is UI and not modelled | unknown |
| G6-92 | Possible changes, not 0.6: show the beacon's toast, style finished people's rows, a toast for a hand-in and a level-up, a closing moment after the beacon (needs the family's and Codex's decision) | GAME-006 README | none | proposal, not built | unknown |
| G6-93 | Not modelled: the portraits, the people's world sprites, the map markers, the beacon's look, the build menu and its cursor | `src/game.js:594`, `:605`, `:772` | none | gap: UI and art (GAME-007), the build menu (GAME-005C) | unknown |

### Player path: the last request and the star beacon (GAME-006 fourth slice)

The browser steps were played in browser 0.6 in headless Chromium with a synthetic pad (`fixtures/endgame_route.json`). The module steps name the test that replays them. No physical controller and no family play.

- Normal start: a new game from the title screen. Prepared from the game's own save at camp: the pickaxe and the torch, 5 wood gathered, the crystal found, Nups met, the home found, 3 nights survived, the five requests other than Leina's done, and 3 carrots plus 10 wood, 4 star metal, 2 crystals, 2 iron and 2 copper in the bag. Then the save from the end of that part, unchanged.
- Controller steps and what the player sees:
  1. A continues. The HUD reads "Tähemajakas · Seikluspäevik ↑" and the tracker "LEINA · Porgand: 3/3".
  2. Walk north-west to Leina. Within 44 px the HUD line reads "A / E · Räägi: LEINA".
  3. A: Leina's dialog with "AEDNIK · 13", her line, her task, "Porgand 3/3" and the reward of 4 herbs and 8 wood. The give button has focus.
  4. A: the carrots go and the reward comes, Simm reaches level 2, and the dialog shows the thanks and "HEAD SEIKLEMIST!" with Close in focus. No toast (G6-84, G6-85).
  5. B: the tracker now names step 8, Tähemajakas (G6-86).
  6. Y, the beacon row, A: build mode. A on the tile in front: "Jäta käigutee vabaks.", because the tile is 22.6 px from Leina. D-pad down and A: the same. D-pad down and A: the beacon stands, and the toast left on screen is "Tähemajakas paigaldatud. Vali järgmine ruut." (G6-87, G6-91).
  7. B: the HUD reads "Sinu seiklus jätkub · Seikluspäevik ↑" and the tracker "Sinu seiklus jätkub · Avasta ja ehita oma maailma." (G6-88).
  8. D-pad up, then RB to the journal: eight ticked steps, none active, and six ticked people (G6-89).
  9. A at Leina: the thanks again and nothing to give. After a reload the beacon, the two lines and the six done requests are unchanged.
- Demo-only shortcuts: none.
- Gaps: the module places the beacon by tile, not through the build menu and the cursor (GAME-005C). The walk to Leina is not replayed; the test puts Simm at the recorded position. The portraits, the map markers and the beacon's look are not modelled. There is no ending to model.

## GAME-006, fifth slice: heights and the remaining areas (browser 0.6 heights, the step rule, jumps, the ledge hint and the area name)

Module: `gameplay/GAME-006/combat_rules.gd` (`_step_ok`, `can_step`, `jump`) with `gameplay/GAME-006/step_policy.gd` (GAME-004's, copied byte for byte), and `gameplay/GAME-006/region_rules.gd` (`area_name`, the `jump` event, `hud_prompt`). Tests: `gameplay/GAME-006/tests/run_tests.gd`. Spec: `AFTER_ART.md` item 6 and the two height gaps the GAME-006 README listed after the fourth slice. Browser evidence: `fixtures/browser_areas.json` (0.6's own `heightAt`, `canStep`, `step`, `jump`, `isSheltered` and area-name line run in Node 22) and `fixtures/areas_route.json` (browser 0.6 played in headless Chromium 158 with a synthetic pad, 18 walks sampled every 50 ms).

What 0.6 has: heights of 0 to 10 read at each tile's centre; walking keeps the level or goes down; a 0.65 s jump reaches one level above the take-off level, plus Leap; F jumps, and A or E jump only with nothing in reach; a refused step shows the ledge hint for 1.2 s unless there is an A target; no heights in the cave or in rooms; the area name under the minimap.

PC column: the GAME-006 PC trials at `fdbc512` and `878a7bf` do not report heights, jumps or the area name. Codex wrote at `cea9dfa` that no movement consumer of Leap showed up in the PC study (G4-02). Fable has not seen the PC, so every row is unknown.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G6-94 | The step rule: walking keeps the level or goes down any number of levels; while a jump runs, the take-off level plus one plus Leap; with no stored take-off level, the current level | `src/model.js:124`; `src/game.js:499` | `test_steps_match_browser` (8,600 answers in six variants); `test_areas_route_by_pad` | pass | unknown |
| G6-95 | The jump: 0.65 s; nothing while one runs or in the boat; stores the take-off level, adds one to `jumps`, plays the swing sound; F, and A or E with nothing in reach | `src/game.js:61`, `:382` | `test_jumps_match_browser` (5 presses); `test_areas_route_by_pad` | pass | unknown |
| G6-96 | The ledge hint: each refused step sets it for 1.2 s; the HUD shows "Kõrgusaste · A / E või F · Hüppa üles" only with no A target and no build type | `src/game.js:482`, `:499` | `test_steps_match_browser`; `test_areas_route_by_pad` | pass | unknown |
| G6-97 | No heights in the cave or in rooms: a cave step onto a higher tile is allowed | `src/game.js:499` | `test_steps_match_browser` | pass | unknown |
| G6-98 | The area name: the home's floor, then the volcano, the snow, the jungle or the desert under Simm, then the boat, the cave, a closed ring of walls and the forest; in Estonian and English | `src/game.js:480`, `:456`; `src/i18n.js` | `test_areas_match_browser` (3,072 grid points, 28 states); `test_areas_route_by_pad` | pass | unknown |
| G6-99 | The regions walked by pad: the forest hill climbed to level 2 and left on the far side, the snow's and the desert's first ledges from the west, the volcano to level 2 from the north, the jungle flat for 528 px | `src/model.js:114-123` | `test_areas_route_by_pad` (16 walks) | pass | unknown |
| G6-100 | 0.6 findings: at a ledge A goes to anything in reach and the hint is hidden; the area name changes away from the height border; going down has no limit; `jumps` is saved and never read | `src/game.js:382`, `:480`, `:482`, `:61`; `src/model.js:114-124` | `test_areas_route_by_pad`; `test_steps_match_browser` | pass (0.6 behaviour reproduced) | unknown |
| G6-101 | Possible changes, not 0.6: let A jump into a ledge with something in reach or give the pad a jump button, show the hint beside the target's prompt, read the area name at the tile's centre | GAME-006 README | none | proposal, not built | unknown |
| G6-102 | Not modelled: lava and heat near the crater, the cliff faces as drawn, heights in the demo's drawing, the ledge hint in the demo's HUD, creatures in the route's replay | GAME-005 rows for lava; `src/game.js` drawing code | none | gap: lava is GAME-005's; the drawing is art | unknown |

### Player path: from the hill south-east of camp into the four regions (GAME-006 fifth slice)

The browser steps were played in browser 0.6 in headless Chromium with a synthetic pad (`fixtures/areas_route.json`). The module steps name the test that replays them. No physical controller and no family play.

- Normal start: a new game from the title screen. Prepared: four starts from that game's own save with only Simm's position changed: (1450, 720), (2560, 1936), (4112, 2900) and (1744, 2000).
- Controller steps and what the player sees:
  1. Walk to the forest hill south-east of camp and push the stick north. Simm stops at y 1344.2 at height 0. A tree is in reach, so the HUD reads "A / E · Raiu puud" and not the ledge hint.
  2. A with the stick held: the toast "Vali kirves." and no jump (G6-100).
  3. Move 77 px west to x 1213.5, where nothing is in reach, and push north. Simm stops at y 1344.8 and the HUD reads "Kõrgusaste · A / E või F · Hüppa üles" (G6-96).
  4. A with the stick held: Simm jumps to level 1 and walks on to the next ledge at y 1280.1. A again: level 2, then over the top and down to level 0 without a stop (G6-94, G6-95).
  5. From the snow start, push east: Simm stops at x 1535.7 with the ledge hint, and the name under the minimap still reads "Rohelaane mets". A: up to level 1, and the name reads "Lumemäed" from about x 1550 (G6-98, G6-100).
  6. From the desert start, push east: the name reads "Päikeseliiva kõrb" from x 2645.7, and Simm stops at the first dune at x 2654.5. A twice: up, down and up again to level 1 at x 2847.
  7. From north of the volcano, push south: the name reads "Tuhamäe vulkaan" from y 2985.8, and Simm stops at y 3134.5. A twice: level 1, then level 2 at y 3295.5, where the lava toast appears and a heart goes (GAME-005's rule).
  8. From north of the jungle, push south: the name reads "Džungel" from y 2077 and Simm walks on at height 0.
- Demo-only shortcuts: none. The demo's F11, F12, G and H presets walk with heights; the demo does not draw them.
- Gaps: lava, creatures and hearts are not part of the replay. The two route-planner walks only bring Simm to a start and are not replayed.

## GAME-006, sixth slice: the remaining A targets and solid objects (browser 0.6 cave chests, the home door, a garden bed's crop label, furniture in rooms and finished-house tiles in placement)

Module: `gameplay/GAME-006/region_rules.gd` (`ensure_dungeon_chests`, `prefab_house`, `crop_progress`, `garden_description`, `find_houses`, `_finished_house_tile`, the new sources in `target_snapshot`, `enter_cave`, `build_placement`) and `gameplay/GAME-006/fixtures/real_terrain.gd` (`blocked` and `scene_items` in a room). Tests: `gameplay/GAME-006/tests/run_tests.gd`. Spec: `AFTER_ART.md` item 6 and the gaps the GAME-006 README listed under the second slice. Browser evidence: `fixtures/browser_targets.json` (0.6's own `getTarget`, `chooseTarget`, `interact`, `extraInteract`, placement check, `blocked`, `gardenDescription` and `ensureDungeonChests` run in Node 22) and `fixtures/targets_route.json` (browser 0.6 played in headless Chromium 158 with a synthetic pad, 16 points).

What 0.6 has: two chests per cave kind, made on first need and kept in the save; each an A target under 42 px; the home door as an A target under 55 px from level 1, never held by the lock; a planted bed's crop label as its prompt; the furniture of the room and floor Simm is in as solid; and a finished house's floor tiles refusing any building with "Valmis maja on ees.".

PC column: the GAME-006 PC trials at `fdbc512` and `878a7bf` do not report the cave chests, the home door prompt, the crop label, furniture collision in rooms or the finished-house reason. Fable has not seen the PC, so every row is unknown.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G6-103 | The cave chests: two per cave kind on scene tiles (23, 50) and (61, 12); the forest pair water 3 and cloth 2, then iron ore 4 and crystal 1; the volcano pair gold 2 and iron ore 4, then star metal 2 and crystal 2; any kind other than the volcano, or none, gets the forest pair | `src/game.js:812` | `test_cave_chests_match_browser` (11 runs) | pass | unknown |
| G6-104 | The chests are made on entering or on the first A-target call, kept per cave kind in the save and never refilled | `src/game.js:389`, `:366`, `:812` | `test_cave_chests_match_browser`; `test_targets_route_by_pad` | pass | unknown |
| G6-105 | The cave chests as A targets: under 42 px of the tile's centre, "Ava hoiukast"; A goes to the chest menu | `src/game.js:366`, `:379`, `:625` | `test_targets_match_browser` (runs 0 to 6); `test_targets_route_by_pad` | pass; the menu is GAME-005C's | unknown |
| G6-106 | The home door: no target at level 0; from level 1 at the middle of the door tile's bottom edge, under 55 px, "Sisene koju"; never held by the lock | `src/game.js:373`, `:357`; `src/model.js:262` | `test_targets_match_browser` (runs 7 to 10); `test_targets_route_by_pad` | pass; entering the home is GAME-005C's | unknown |
| G6-107 | A planted bed's prompt: the crop's name, the stage at 0.33, 0.66 and 1, the percent rounded down, the minutes left rounded up and left out at 0, in Estonian and English; an empty bed "Istuta peenrasse" | `src/game.js:369`, `:580`; `src/model.js:145`; `src/i18n.js` | `test_garden_labels_match_browser` (75 labels); `test_targets_match_browser` (run 11) | pass; the garden menu is GAME-005B's | unknown |
| G6-108 | Furniture in rooms: in a room `blocked` also asks the bodies of the furniture of that room and floor, within 5 px; beds, chests, tables, walls, windows and closed doors block; open doors, stairs, lamps and fire do not | `src/game.js:457-458`; `src/model.js:127-128`, `:200-209` | `test_room_furniture_matches_browser` (4 rooms, 16,872 points); `test_targets_route_by_pad` (2 held sticks) | pass | unknown |
| G6-109 | A finished house's floor tiles refuse any building with "Valmis maja on ees.", after the home plot and before water, a taken tile and the cost | `src/game.js:440`; `src/model.js:160` | `test_finished_house_placement_matches_browser` (6 sets, 48 tiles) | pass | unknown |
| G6-110 | 0.6 findings: the cave chests never refill; the lock never holds the home door; with a chest in reach a cave ore loses the tool bonus and has 8 px added; a boat on a house gets the house reason, not the water reason; the 0.66 stage border falls on a rounding edge | `src/game.js:356`, `:440`, `:580`, `:812`; `src/model.js:262` | `test_targets_match_browser`; `test_finished_house_placement_matches_browser`; `test_garden_labels_match_browser` | pass (0.6 behaviour reproduced) | unknown |
| G6-111 | Possible changes, not 0.6: draw an emptied cave chest as open; let the lock hold the home door | GAME-006 README | none | proposal, not built | unknown |
| G6-112 | Not modelled: the cave bats in the route's replay (GAME-004D, G4D-09), what A opens at a chest, the door or a bed, targets inside a room, the chests and furniture as drawn, the cave chests in the demo's drawing | GAME-004D, GAME-005C and GAME-005B rows; `src/game.js` drawing code | none | gap: the bats are GAME-004D's, menus and room targets GAME-005C's and GAME-005B's; the drawing is art | unknown |

### Player path: from the hidden cave to its first chest and into the home (GAME-006 sixth slice)

The browser steps were played in browser 0.6 in headless Chromium with a synthetic pad (`fixtures/targets_route.json`). The module steps name the test that replays them. No physical controller and no family play.

- Normal start: a new game from the title screen. Prepared: that game's own save with the pickaxe and the torch added, Simm at (2080, 1000), the cave found and the home bought at level 1 on tile (24, 33).
- Controller steps and what the player sees:
  1. Walk north to the cave mouth: the HUD reads "A / E · Sisene salakoopasse". A: Simm stands in the forest cave at (1024, 880), 48 px above the exit, and the HUD reads "A / E · Hüppa" (G6-68).
  2. Walk to the first chest: Simm stops at (746.7, 1590.1) and the HUD reads "A / E · Ava hoiukast" (G6-105).
  3. A: the chest menu opens with water 3 and cloth 2 in the chest (G6-103). B closes it.
  4. Walk to the exit: the HUD reads "A / E · Mine metsa". On this walk Simm went from 5 to 2 hearts (G6-112). A: Simm stands outside at (2080, 976) and the HUD reads "A / E · Sisene salakoopasse" (G6-68).
  5. Walk to the home door: Simm stops at (789.7, 1109.4) and the HUD reads "A / E · Sisene koju" (G6-106). A: Simm is inside the home, which now has its bed and chest.
  6. Walk below the bed and push north: Simm stops at (116.4, 132.6) under the bed, and 0.6 shows "A / E · Puhka voodis". Below the chest: Simm stops at (268.5, 126.0) (G6-108). The prompts inside the home are GAME-005C's and are not replayed here.
- Demo-only shortcuts: none.
- Gaps: creatures and hearts are not part of the replay. The garden was not played by pad; its labels come from the golden file.

## GAME-007, first slice: the title screen and loading a save (browser 0.6 load guard, migrateWorld for save versions 1 to 6, the animals after a load, the art gate, the two title actions and the new-game question)

Modules: `gameplay/GAME-007/save_rules.gd` (`load_save`, `migrate_world`, `animals_after_load`, `save_text`) and `gameplay/GAME-007/title_rules.gd` (`TitleScreen`). Tests: `gameplay/GAME-007/tests/run_tests.gd`. Spec: `AFTER_ART.md` item 7 and the board's GAME-007 DOING entry. Browser evidence: `fixtures/browser_saves.json` (0.6's own load guard, animal steps, title code and `migrateWorld` run in Node 22, with `freshState()` of the five builds that wrote save versions 1 to 5 from git history) and `fixtures/title_route.json` (browser 0.6 played in headless Chromium 158 with a synthetic pad, 14 runs, 37 steps).

What 0.6 has: a load guard that takes a save only with an inventory and a finite x, merges it over the fresh state and runs `migrateWorld`; for saves below version 6 a home moved off a built-over plot and boats and Simm moved to the 0.6 sea; animal steps that add the start hostiles below version 4 and the 0.5 animals below version 5 again; both title buttons off until the art loads; A to start or continue, Y to start a new game or to ask first when a save exists; all in Estonian and English.

PC column: Fable has not seen the PC, so every row is unknown.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G7-01 | The load guard: a save is used only when it parses, `state.inventory` is truthy and `state.player.x` is finite; a missing version or version 0 reads as 1; version 7 runs no version step | `src/game.js:33-36` | `test_load_cases_match_browser` (16 guard cases); `test_guard_findings` | pass | unknown |
| G7-02 | The merges: inventory and skills spread over the fresh ones; drops and removed stumps default to empty lists; `alienFollowing` null or missing becomes true; the camera wrapped into 0 to 3, fractions kept; the jump reset; other fields kept | `src/game.js:37-41` | `test_load_cases_match_browser` (17 merge cases) | pass | unknown |
| G7-03 | The home plot: below version 6, a level 0 home whose plot has a building moves to the first of 75 candidates that is dry, flat (nine points) and free, in 0.6's order; a built house and any version 6 home stay | `src/model.js:233-234`, `:257-259` | `test_load_cases_match_browser` (24 home cases and `home_all_candidates_v5`); `test_tables_match_browser`; `test_dry_test_matches_browser` (100 cases); `test_title_route_by_pad` (`v5_boat_and_plot`) | pass | unknown |
| G7-04 | Boats: below version 6, Simm on board goes to (5296, 1616) and his boat to (165, 50); boats at x 58 to 163 go to (165, 50) | `src/model.js:235-236` | `test_load_cases_match_browser` (18 boat cases); `test_title_route_by_pad` (`v5_boat_and_plot`, `v5_moored_boats`) | pass | unknown |
| G7-05 | The cave and rainbow fields for every version: the cave kind is forest when inside the cave and unset; the discovery flag also follows a found crystal; the rainbow fields default to none and day 0 | `src/model.js:234` | `test_load_cases_match_browser` (18 cave cases) | pass | unknown |
| G7-06 | The animals after a load: a saved list replaces the start list (finite x and y, a known kind, not in water); below version 4 the 9 start hostiles are added again; with a found save below version 5 the 12 animals of the 0.5 regions are added again | `src/game.js:97-105` | `test_load_cases_match_browser` (all 110); `test_animal_doubles_by_version`; `test_title_route_by_pad` (`v1_animals`, `v3_animals`, `v6_animals`) | pass | unknown |
| G7-07 | A save whose buildings are not a list: the guard throws after merging and reports no save; then `game.js:119` stops the script, and the title stays on the waking text with both buttons off | `src/game.js:33-43`, `:119`; `src/model.js:259` | `test_corrupt_save_stops_the_title` (versions 1, 3, 5, 6); `test_title_route_by_pad` (`corrupt_buildings_null`) | pass (0.6 behaviour reproduced) | unknown |
| G7-08 | The art gate: both buttons off until the art loads, then the ready line; if the art fails, the failure line and the buttons stay off | `src/game.js:880-881` | `test_title_cases_match_browser` (`before_art`, `art_failed`); `test_title_route_by_pad` (`no_save_art_held`, `art_fails`) | pass | unknown |
| G7-09 | The title by pad: A starts or continues; Y without a save starts a new game at once, with a save opens the question; nothing works before the art; a button held through loading needs a new press | `src/game.js:549`, `:564`, `:572` | `test_title_cases_match_browser`; `test_held_a_needs_a_new_press`; `test_title_route_by_pad` (9 pad runs) | pass | unknown |
| G7-10 | The new-game question: opens on keep; left and right (D-pad, stick, arrows, A and D) move, up and down do nothing; A, Enter or Space presses the focused button; B, Menu or Escape closes; replace writes a version 6 save at day 1 and starts | `src/game.js:126`, `:132`, `:189`, `:291`, `:529`, `:552-561` | `test_title_cases_match_browser` (`save_pad_y_*`, `keys_save_buttons`); `test_menu_moves_left_and_right_only`; `test_title_route_by_pad` (`v6_save_y_keep_then_replace`, `v6_save_b_menu_continue`, `en_save_continue`) | pass | unknown |
| G7-11 | The title by keyboard and click: Enter starts when no button has focus; Enter on a focused button clicks it; Escape and the Y key do nothing; the two buttons act as A and Y | `src/game.js:126`, `:530` | `test_title_cases_match_browser` (`keys_*`, `clicks_*`); `test_title_route_by_pad` (`keyboard_enter`) | pass | unknown |
| G7-12 | The texts: the title before and after the art, the found-save button and intro, the welcome toast for a found save and for a new game, the new-game toast, the question and its two buttons, in Estonian and English | `src/game.js:125`, `:127`, `:206`, `:291`, `:881`; `src/i18n.js`; `src/index.html` | `test_tables_match_browser`; `test_title_cases_match_browser` (both languages); `test_title_route_by_pad` (`en_save_continue`, `en_no_save_y`) | pass | unknown |
| G7-13 | A new game: `startNewGame` resets the state and the animals, writes the save at once, then starts; the save reloads as version 6 | `src/game.js:124-125`, `:199-207` | `test_new_game_save_matches_browser`; `test_save_reloads` | pass (the same JSON value as 0.6, not the same text) | unknown |
| G7-14 | 0.6 findings: animals doubled for saves of versions 1 to 3; two moored boats on one tile; Simm moved to the sea when his boat is missing; a broken save leaves a dead title; the middle column of the dry test never decides on the 0.6 map | `src/game.js:104-105`, `:119`; `src/model.js:234-236` | `test_animal_doubles_by_version`; `test_migration_findings`; `test_corrupt_save_stops_the_title`; `test_dry_test_matches_browser` | pass (0.6 behaviour reproduced) | unknown |
| G7-15 | Possible changes, not 0.6: check the lists in the guard; no doubled animals for old saves; spread moored boats; clear a missing `boatId` | GAME-007 README | none | proposal, not built | unknown |
| G7-16 | Not modelled: the question's body text, the title drawing, the 14 random rabbits and deer (counted in the tests), `recoverShorePosition` and `spawnZombies` (recorded as events), a demo scene. The language picker, the options and the hold-repeat of a direction in a menu are in the second slice (G7-17 to G7-26) | GAME-006 and GAME-004D rows; `src/game.js:92-96` | none | gap: not planned in GAME-007 | unknown |

### Player path: continuing a 0.5 save, then replacing a 0.6 save (GAME-007 first slice)

The steps were played in browser 0.6 in headless Chromium with a synthetic pad (`fixtures/title_route.json`, runs `v5_boat_and_plot` and `v6_save_y_keep_then_replace`). The module replays the same inputs in `test_title_route_by_pad`. No physical controller and no family play.

- Normal start: the page opened with one save in its storage, written there before the page loaded. Save (a) is the 0.5 new-game save with a fire at (24, 32) and Simm on board a boat at (104, 40). Save (b) is the 0.6 new-game save at day 4 with 9 wood and Simm at x 1200.
- Controller steps and what the player sees:
  1. Open the page with save (a). Once the art has loaded the button reads "Jätka seiklust →" (G7-08, G7-12).
  2. A: "Tere tagasi, Simm!". Simm sits in the boat at the 0.6 sea at (5296, 1616), the boat at (165, 50), and the home plot has moved to (26, 40) (G7-03, G7-04). Screenshot `evidence/g7_06_v5_boat_at_sea.png`.
  3. Open the page with save (b): "Jätka seiklust →" (screenshot `g7_03`). Y: "Alustame uut seiklust?" with "Jäta praegune seiklus alles" focused (G7-10, screenshot `g7_04`).
  4. A on that button: the question closes and the save stays at day 4.
  5. Y again, then right, left, down and right: the focus goes to replace, back to keep, stays on keep, and goes to replace (G7-10).
  6. A: "Uus seiklus algab. Tere tulemast Rohelaande, Simm!". Day 1, Simm at (992, 992), 0 wood; the stored save is now version 6 at day 1 (G7-13).
- Demo-only shortcuts: none. This is the browser game itself; the script reads the state through one line appended to the served copy of `src/game.js` (read-only getters).
- Gaps: the older builds were not played, their saves are built from each build's `freshState()`. The options and the language picker are in the second slice below.

## GAME-007, second slice: the pause menu, the language picker and the options (the stored language and zoom, the zoom by keys, wheel, HUD buttons and R3, the pause menu and its buttons, the language list, the help page, moving in a menu, sound, volume and fullscreen)

Module: `gameplay/GAME-007/options_rules.gd`. Tests: `gameplay/GAME-007/tests/run_tests.gd` (17 tests of this slice). Spec: `AFTER_ART.md` item 7 and the board's GAME-007 second slice DOING entry. Browser evidence: `fixtures/options_route.json` (browser 0.6 played in headless Chromium 158 by a synthetic pad, the keyboard, clicks and the wheel, 4 runs, 125 recorded steps and 7 page loads) and `fixtures/browser_options.json` (26 pieces of 0.6's `src/game.js` and its `src/i18n.js` run in Node 22, with the button positions and pad reads recorded in the route).

What 0.6 has: a stored language that counts only when it is exactly "et" or "en"; a stored zoom read with `Number()` and used from 0.55 to 1.5; the zoom by the HUD buttons, four keys, the wheel and R3 with the right stick; a pause menu of nine buttons that saves when it opens; a language list; a help page; a focus that moves to the nearest button ahead, with a held direction repeating; a sound button, a volume slider and a fullscreen button; all in Estonian and English.

PC column: Fable has not seen the PC, so every row is unknown.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G7-17 | The language: a stored "et" gives Estonian, anything else English; `setLanguage` stores it; `changeLanguage` translates the page and the sound button, rewrites the continue text when a save was found and the load line when the art has loaded, and reopens the open menu | `src/i18n.js:524`, `:529`; `src/game.js:23` | `test_language_load_and_set` (21 cases); `test_change_language_matches_browser`; `test_options_route_replay` | pass | unknown |
| G7-18 | The zoom at load and `setZoom`: `Number()` of the stored text, used from 0.55 to 1.5, else 0.85; `setZoom` holds the value to that range, stores it as JavaScript prints it, and sizes the view to the window divided by the zoom | `src/game.js:11-12`, `:872-873` | `test_zoom_load_matches_browser` (29 cases and 7 browser loads); `test_zoom_text_matches_js`; `test_zoom_sequences_match_browser` | pass | unknown |
| G7-19 | The zoom inputs: 0.1 from the HUD buttons, the Equal, NumpadAdd, Minus and NumpadSubtract keys and the pause menu buttons; 0.075 a wheel notch by its sign; R3 with the right stick pushed up or down past 0.25 at 0.6 a second, the frame time held to 50 ms. The keys and the wheel need a started game, no menu and Simm up; R3 works on the title and while Simm is down, not in a menu or while building | `src/game.js:532`, `:537-538`, `:543`, `:573` | `test_key_cases_match_browser`; `test_pad_cases_match_browser`; `test_pad_zoom_logs_match_browser` (6 logs to the bit); `test_zoom_sequences_match_browser`; `test_options_route_replay` | pass | unknown |
| G7-20 | The pause menu: Menu, Escape or the HUD button opens it on Continue adventure and saves; Continue closes it; My skills, How to play, Adventure journal and English / Eesti replace it with their own menu; New game asks first; the three zoom buttons | `src/game.js:287-290`, `:132` | `test_options_texts_match_browser`; `test_menu_actions_match_browser` (22 presses); `test_options_route_replay` (all three runs) | pass | unknown |
| G7-21 | The language list: English and Eesti, the current one marked; it opens on English; A on a language switches and reopens the list on English | `src/game.js:23`, `:289` | `test_menu_actions_match_browser`; `test_change_language_matches_browser`; `test_options_route_replay` (`pad_pause_menu`) | pass | unknown |
| G7-22 | The help page: nine paragraphs; A, B, Menu and Escape close it; the d-pad scrolls 110 px a step and the right stick 12 px a frame at full tilt | `src/game.js:310`, `:553-559` | `test_options_texts_match_browser`; `test_pad_cases_match_browser`; `test_options_route_replay` (help steps) | pass | unknown |
| G7-23 | Moving in a menu: the d-pad, the left stick past 0.4, the arrow keys and WASD move the focus to the button ahead with the least distance ahead plus 2.8 times the distance to the side; a held direction moves again after 260 ms, then every 85 ms; A, Enter and Space press the focused button; B, Menu and Escape close | `src/game.js:173-188`, `:526-532`, `:551-560` | `test_menu_moves_match_browser` (52 browser moves, 236 probe moves); `test_dpad_repeat_matches_browser`; `test_options_route_replay` (the 20-press walk) | pass | unknown |
| G7-24 | The pad and the keyboard in 9 states (the title, before the art, playing, the pause menu, the help page, the bag, a bench, building, Simm down): which inputs act and which are ignored | `src/game.js:526-532`, `:542-576` | `test_key_cases_match_browser` (351 cases); `test_pad_cases_match_browser` (189 cases) | pass | unknown |
| G7-25 | Sound, volume and fullscreen: the sound button turns the audio on and off with `aria-pressed`, a toast when the audio cannot start; the slider sets the volume; the fullscreen button enters and leaves fullscreen, the F11 toast when it is refused; a clicked HUD button keeps the focus | `src/game.js:128-130` | `test_sound_and_fullscreen_match_browser`; `test_options_route_replay` (`keys_wheel_clicks`) | pass (headless Chromium; no sound heard) | unknown |
| G7-26 | The texts in Estonian and English: the HUD buttons and their labels, the sound button, the volume text, the sound and fullscreen toasts, the controller line, the heading, hint and notes of each menu | `src/i18n.js`; `src/index.html`; `src/game.js:287-290`, `:310`, `:338` | `test_options_texts_match_browser`; `test_options_route_replay` | pass | unknown |
| G7-27 | 0.6 findings: the list opens on English, so a second A switches back; a menu opened from the pause menu closes to the game; the stored zoom drifts from the HUD value; the English help page keeps two Estonian headings; the title's language buttons work by click only | `src/game.js:23`, `:289-290`, `:310`, `:12` | `test_options_route_replay`; `test_options_texts_match_browser`; `test_pad_cases_match_browser` | pass (0.6 behaviour reproduced) | unknown |
| G7-28 | Possible changes, not 0.6: open the list on the current language; B back to the pause menu; store the zoom rounded; translate the two headings; reach the title's language buttons by pad | GAME-007 README | none | proposal, not built | unknown |
| G7-29 | Not modelled: the pause menu's own scroll when a button below the fold gets the focus; toasts other than the sound and fullscreen failures; the contents of the bag, skills, journal and benches; the skill tree's up and down rule; a demo scene. The toast's timing and the HUD are in the third slice (G7-30 to G7-42); the whale's Space and the chest's X (G7-51) and the `pagehide` save on its own (G7-45) are in the fourth slice | `src/game.js:176-180`, `:529`, `:535`, `:562` | none | gap: GAME-002, GAME-004C, GAME-005C and GAME-006 rows; the scroll and the demo scene are not planned | unknown |

### Player path: the title, the zoom, the language list and the help page by pad (GAME-007 second slice)

The steps were played in browser 0.6 in headless Chromium with a synthetic pad (`fixtures/options_route.json`, run `pad_pause_menu`; the two language clicks on the title are mouse clicks). The module replays the same inputs in `test_options_route_replay`. No physical controller and no family play.

- Normal start: the page opened with nothing stored, so the title is in English at 85% (G7-17, G7-18, screenshot `evidence/g7_10_title_default_english.png`).
- Controller steps and what the player sees:
  1. On the title, R3 held with the right stick up: the HUD goes from 85% to 109%; with the stick down, back to 85% (G7-19).
  2. A click on Eesti and one on English: the title switches to Estonian and back, and the language is stored each time (G7-17, screenshot `g7_11`).
  3. A starts the game. Menu: "Your adventure awaits" with Continue adventure focused (G7-20, screenshot `g7_12`).
  4. 20 presses of the d-pad walk the nine buttons; Menu closes the menu, and Menu again opens it on Continue adventure (G7-23).
  5. Down three times and right: + Zoom. A 8 times: 95% to 150%, where it stays. Left, then A 12 times: down to 55%, where it stays (G7-19).
  6. Right, then left and down: Default zoom, scrolled into view (screenshot `g7_13`). A: 85% (G7-20).
  7. Up twice and right: English / Eesti. A: "Choose game language" with English focused (G7-21, screenshot `g7_14`).
  8. Down and A: the list reopens as "Vali mängu keel" with English focused (screenshot `g7_15`). A again: back to English. Down and A: Estonian again (G7-21).
  9. B: the list closes to the game, with the HUD in Estonian (G7-20, screenshot `g7_16`).
  10. Menu: "Seiklus ootab sind" (screenshot `g7_17`). Down and A: the help page "Seiklus algab siit". Down, down and up scroll it to 110, 207 of 207 and 97 px; LB does nothing; A closes it to the game (G7-22, screenshot `g7_18`).
  11. Menu and B: the pause menu opens and closes (G7-20).
- Demo-only shortcuts: none. This is the browser game itself; the script reads the state through one line appended to the served copy of `src/game.js` (read-only getters).
- Gaps: the pause menu's own scroll is not modelled (G7-29); the PC port was not seen.

## GAME-007, third slice: the HUD and its toasts (the hearts, the food bar, the clock, the effect lines, the protection line and the damage overlay, the toast and its 4 s, the hotbar, the bag count, the points, level and journal lines, the tools by number and shoulder, the controller line and the tracker's cache)

Module: `gameplay/GAME-007/hud_rules.gd`. Tests: `gameplay/GAME-007/tests/run_tests.gd` (16 tests of this slice). Spec: `AFTER_ART.md` item 7 and the board's GAME-007 third slice DOING entry. Browser evidence: `fixtures/hud_route.json` (browser 0.6 played in headless Chromium 158 by a synthetic pad that is plugged in and out, with two clicks, 3 runs, 58 recorded steps) and `fixtures/browser_hud.json` (10 pieces of 0.6's `src/game.js` with its `src/model.js` and `src/i18n.js` run in Node 22).

What 0.6 has: hearts up to 5 plus combat, the charm and the guardian skill; a food bar written with the hunger's full digits; a clock that turns to night at 300 s and counts down rounded up; potion, volcano and desert lines; a protection line and a damage overlay; a toast of 4 s of game time; a hotbar of six tools; the bag, points, level and journal lines; a controller line and a tracker written only on change; all in Estonian and English. The HUD is drawn by each game frame, by a language change, by death and at load, and not while a menu is open.

PC column: Fable has not seen the PC, so every row is unknown.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G7-30 | The hearts: 5 plus the combat skill, plus 1 for the charm, plus 3 for the guardian skill; a heart full while its index is below the health; the label gives the health as JavaScript prints it, then "Elupunktid", or "Ajutine kaitse" while the protection runs; the `hurt` mark while the flash runs and the `protected` mark while the protection runs | `src/game.js:479`, `:487`; `src/model.js:79` | `test_max_health_matches_browser` (116 cases); `test_hud_cases_match_browser`; `test_hud_route_replay` (58 steps) | pass | unknown |
| G7-31 | The food bar and the clock: the bar's width is the hunger as JavaScript prints it and the text is rounded up; day until 300 s, then night until 360 s, with the time to the next change rounded up; "N. päev" and "Day N" | `src/game.js:479-480` | `test_hud_cases_match_browser`; `test_hud_findings`; `test_hud_route_replay` | pass (Chromium keeps 6 significant digits of the width) | unknown |
| G7-32 | The effect lines: the speed and animal friend potions with their seconds rounded up; outdoors on volcano ground the volcano warning from 215 s and the eruption line from 225 s of the 240 s cycle; outdoors on desert ground the heat and the water rounded up; indoors and in caves neither place line | `src/game.js:480`; `src/model.js:250` | `test_hud_cases_match_browser`; `test_hud_findings`; `test_hud_route_replay` (the desert and volcano runs) | pass | unknown |
| G7-33 | The protection line with its seconds rounded up, and the damage overlay at the flash divided by 0.55; 0.6 sets the flash only to 0.55 | `src/game.js:470`, `:488`, `:490` | `test_hud_cases_match_browser`; `test_toast_countdowns_match_browser`; `test_hud_route_replay` (the desert run and one zombie hit) | pass | unknown |
| G7-34 | The toast: a notify shows the text and sets 4 s, also over a toast still showing; each game frame takes its time off, with the flash and the protection; it hides at 0 or below; no menu frame counts down | `src/game.js:123`, `:492`, `:882` | `test_toast_countdowns_match_browser` (2,666 steps to the bit); `test_toast_findings`; `test_hud_route_replay`; `test_hud_route_findings` | pass | unknown |
| G7-35 | When the HUD is drawn: at the end of each game frame, by a language change, by death and at load; not when a menu opens. So the prompt line stays shown behind a menu and hides there only after a language change; it also hides while Simm is down | `src/game.js:23`, `:283`, `:483`, `:493`, `:523`, `:881-882` | `test_hud_cases_match_browser`; `test_hud_route_replay`; `test_hud_route_findings` | pass (browser for the menu; Node for Simm down) | unknown |
| G7-36 | refresh: six tool slots, the selected one active and the ones not owned locked; the bag count at one slot per 20 of each item rounded up; the points line and its mark above 0; the level line; the first open journal step's title, or the continuing text | `src/game.js:208-216`; `src/model.js:83` | `test_refresh_cases_match_browser` (20 cases); `test_hud_route_replay` | pass | unknown |
| G7-37 | The tools: a number for a tool not owned is refused with "Meisterda kõigepealt see tööriist."; LB and RB step through the owned tools and skip the rest | `src/game.js:341-342`, `:569` | `test_tool_select_matches_browser` (10 cases); `test_tool_cycle_matches_browser` (72 cases); `test_hud_route_replay` (6 shoulder presses) | pass | unknown |
| G7-38 | The controller line and the tracker are written only when their text changes; `changeLanguage` clears the tracker's cache | `src/game.js:23`, `:545-546`, `:587` | `test_controller_line_matches_browser`; `test_tracker_writes_match_browser`; `test_hud_route_replay`; `test_hud_route_findings` | pass | unknown |
| G7-39 | The texts in Estonian and English: the HUD pieces, the six tool names, the points, level and protection lines, the volcano warning, the controller line and the toast for a tool not owned | `src/i18n.js`; `src/index.html`; `src/game.js:208-216`, `:478-490` | `test_hud_texts_match_browser` | pass | unknown |
| G7-40 | 0.6 findings: at 60 frames a second the toast hides on the 241st frame; the points line takes the plural after 1; a menu holds the toast, the flash, the protection and the potions; the prompt line stays shown behind a menu; Chromium keeps 6 significant digits of the width and the opacity; a selected tool not owned shows active and locked; health that is not whole rounds the hearts up | `src/game.js:23`, `:208-216`, `:479`, `:492`, `:882` | `test_toast_findings`; `test_refresh_cases_match_browser`; `test_hud_findings`; `test_hud_route_findings` | pass (0.6 behaviour reproduced) | unknown |
| G7-41 | Possible changes, not 0.6: the singular for one point; hide the prompt line when a menu opens | GAME-007 README | none | proposal, not built | unknown |
| G7-42 | Not modelled: the prompt's text and target; the build panel; the area name; the tracker's text and which request it follows; the text of each toast; the tool and item art; the HUD with Simm down in the browser; window sizes other than 1280 × 720; a demo scene | G4B-13; GAME-005C rows; GAME-006 fifth slice rows; G6-23, G6-86 | none | gap: the other packages' rows; the browser HUD with Simm down, other window sizes and the demo scene are not planned | unknown |

### Player path: the camp at nightfall by pad (GAME-007 third slice)

The steps were played in browser 0.6 in headless Chromium with a synthetic pad (`fixtures/hud_route.json`, run `camp_nightfall_et`; the two language steps are mouse clicks). The module replays the same run in `test_hud_route_replay`. No physical controller and no family play.

- Normal start: a prepared version 6 save (the 0.6 save in `browser_saves.json`, title case `save_pad_a`) changed to day 12 at 296.5 s, 5 of 7 hearts (combat 2), food 33.4, 2 points at level 4, the hand, axe, pickaxe and torch, and 20 s of speed and 8 s of animal friend potion; the language stored as Estonian; no pad plugged in. On the title the HUD already says "Päev · 0:04" and "Tase 4 · I / View" (G7-31, G7-36), and the controller line keeps the page's "KLAVIATUUR + HIIR" with no write (G7-38).
- Controller steps and what the player sees:
  1. The pad is plugged in: the controller line becomes "XBOX · VIEW KOTT · Y EHITA · RT TÖÖRIIST", one write (G7-38).
  2. A: the save continues with the toast "Tere tagasi, Simm!", 5 of 7 hearts, the food at 34% and the two potion lines (G7-30 to G7-34, screenshot `evidence/g7_22_hud_estonian_before_night.png`).
  3. RB four times and LB twice: slots 2, 3, 5 and 1, then 5 and 3; the bow and the rod are skipped (G7-37).
  4. Menu: the pause menu. 1.5 s later the clock, the toast's time, the potions and the food are as they were (G7-34, screenshot `g7_23`).
  5. B: back to the game. Within a second night falls: ☾, "Öö · 1:00" and the night toast with a full 4 s (G7-31, G7-34, screenshot `g7_24`).
  6. The night toast is still shown in the record 4 s after B and hidden in the one 5 s after B; the animal friend line goes in the same record, when its time runs out (G7-32, G7-34).
  7. A zombie hits: 4 of 7 hearts, both marks, "◈ Ajutine kaitse · 2 s" and the overlay fading (G7-30, G7-33).
  8. The pad is pulled out and plugged in again: the controller line goes to "KLAVIATUUR + HIIR" and back, one write each (G7-38).
  9. A click on the language button and one on English in the list: the HUD behind the list is drawn in English with the prompt line hidden, the controller line is written in English, and the tracker writes "LEINA · Carrot: 0/3" (G7-35, G7-38, screenshot `g7_25`).
  10. B: the list closes, and the next game frame shows the prompt line again (G7-35).
- Demo-only shortcuts: the prepared save; the language list opened by click. This is the browser game itself; the script reads the state through one line appended to the served copy of `src/game.js` (read-only getters) and lists the writes to three elements with MutationObservers.
- Gaps: the HUD with Simm down was not recorded in the browser (G7-42); one window size; the PC port was not seen.

## GAME-007, fourth slice: the pointer, key up, blur, the camera turn, the chest menu and the whale game (Alt and Meta, key up and Space up, blur, a hidden page and pagehide, the pointer point with the camera and the height, pointer move, down, up and cancel, the menu buttons by pointer, the camera turn and its toast, the pad and the keys in the chest menu and the whale game)

Module: `gameplay/GAME-007/input_rules.gd`, with two branches added to `options_rules.gd`. Tests: `gameplay/GAME-007/tests/run_tests.gd` (19 tests of this slice). Spec: `AFTER_ART.md` item 7 and the board's GAME-007 fourth slice entry. Browser evidence: `fixtures/input_route.json` (browser 0.6 played in headless Chromium 158 by Playwright's mouse and keyboard and a synthetic pad, 3 runs, 54 recorded steps, 4 dispatched events) and `fixtures/browser_input.json` (34 pieces of 0.6's `src/game.js` with its `src/model.js` and `src/i18n.js` run in Node 22).

What 0.6 has: Ctrl, Alt and Meta stop a key before anything else; key up writes `false` and Space up ends the action; blur and a hidden page empty the keys and save; the pointer point is scaled to the view, turned back by the camera and lifted by the height outdoors; the mouse aims and turns Simm, presses and lets go; menu buttons take the focus by pointer; the camera turns by four views with a toast, and not in a cave or a room; in the menus RT and Space hold the whale, and in the chest menu X moves the focused stack.

PC column: Fable has not seen the PC, so every row is unknown.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G7-43 | With Ctrl, Alt or Meta held, keydown returns before anything else: no action, the key is not held and the page default is not prevented | `src/game.js:526` | `test_modifier_cases_match_browser` (792 cases); `test_input_route_camera` (Alt+Z, Meta+V); `test_input_route_keys_and_buttons` (Alt+4) | pass | unknown |
| G7-44 | Key up writes `false` for the key, held before or not; Space up also lets go of the whale and calls `endAction`, in every state | `src/game.js:534` | `test_keyup_and_focus_match_browser`; `test_input_findings`; `test_input_route_keys_and_buttons` (Space with the bow) | pass | unknown |
| G7-45 | Blur empties the keys, drops the bow's charge and saves; a visibility change does the same, sets the frame clock to 0 and saves only when hidden; pagehide only saves | `src/game.js:535` | `test_keyup_and_focus_match_browser` (12 cases); `test_input_route_keys_and_buttons` (blur, hidden, shown, pagehide) | pass (the four events were dispatched by the script) | unknown |
| G7-46 | The pointer point: the client point scaled from the canvas box to the view and offset by `cam`; outdoors turned back by the camera and lifted three times by the height under it times 12; in a cave or a room neither | `src/game.js:536`; `src/model.js:114`, `:125` | `test_rotate_vector_matches_browser` (48 turns); `test_pointer_world_matches_browser` (480 points, with recorded and with real terrain heights); `test_input_route_pointer` (9 moves) | pass (the browser points were at height 0) | unknown |
| G7-47 | Pointer move: none with no movement; otherwise the mouse becomes the input, the aim is the unit vector from Simm to the point, Simm faces the side past 0.15 and the point is kept | `src/game.js:539` | `test_pointer_move_matches_browser` (98 cases); `test_input_route_pointer` | pass | unknown |
| G7-48 | Pointer down does nothing before the start, in a menu or with Simm down; otherwise the canvas takes the focus and the pointer, and the press places while building or calls `beginAction`. pointerup calls `endAction`; pointercancel drops the charge | `src/game.js:540`, `:401-403` | `test_pointer_buttons_match_browser` (6 states); `test_input_route_keys_and_buttons` (the hand, the bow, one cancel) | pass (the place while building in Node only) | unknown |
| G7-49 | A pointer move over a menu button that is not the focused one focuses it without scrolling; a move with no movement does nothing | `src/game.js:160-162` | `test_menu_pointer_matches_browser` (5 cases) | pass (Node only) | unknown |
| G7-50 | The camera turn: refused with no toast in a cave or a room; otherwise one of four views, the pointer point forgotten and the toast "Vaade: " with the view's name and the keys; Z and d-pad left turn by −1, V and d-pad right by 1 | `src/game.js:60`; `src/i18n.js` | `test_camera_cases_match_browser` (60 cases); `test_input_texts_match_browser`; `test_input_route_camera` (5 turns, 2 refused) | pass | unknown |
| G7-51 | The chest menu and the whale game: each pad read in a menu sets the whale hold from RT or a held Space; during the whale game Space sets it and does nothing else, and A presses no button; in the chest menu X moves the focused stack | `src/game.js:529`, `:550`, `:561-562` | `test_menu_key_cases_match_browser` (198 cases); `test_menu_pad_cases_match_browser` (78 cases, 5 RT reads); `test_input_route_chest_and_whale` | pass | unknown |
| G7-52 | 0.6 findings: the key table keeps every key seen; Space up ends the action on the title and in menus; a hidden page stops Simm while the key is still down; pointerup's event is not read; a pointer on Simm aims 0, 0; Chromium's first move reports the distance from 0, 0; a camera between views names the view "undefined"; Enter in the whale game finds no shown button; the whale hold is set in every menu; Escape leaves the whale game at `playing` | `src/game.js:60`, `:160-162`, `:401`, `:534-540`, `:550`, `:610`, `:637` | `test_input_findings`; `test_input_route_keys_and_buttons`; `test_input_route_chest_and_whale` | pass (0.6 behaviour reproduced) | unknown |
| G7-53 | Possible changes, not 0.6: pause on blur or a hidden page; round the camera when a save is read | GAME-007 README | none | proposal, not built | unknown |
| G7-54 | Not modelled: a real loss of focus, a real hidden page and a real pointer cancel; a press while building in the browser; heights above 0 under the pointer in the browser; touch and pen; window sizes other than 1280 × 720; what each call does (the action, placing, the whale game's rules, the chest's stack moves); the draw after a camera turn and how `cam` follows Simm; a demo scene | GAME-004D rows; GAME-005C rows; GAME-006 rows; G7-24 | none | gap: the other packages' rows; the real events, other inputs and sizes and the demo scene are not planned | unknown |

### Player path: the camp by mouse, the cave chest and the whale game (GAME-007 fourth slice)

The steps were played in browser 0.6 in headless Chromium with Playwright's mouse and keyboard and a synthetic pad (`fixtures/input_route.json`, runs `camp_mouse_et`, `cave_chest_en` and `whale_et`). The module replays the same runs in the five `test_input_route_*` tests. No physical mouse, no physical controller and no family play.

- Normal start: a prepared version 6 save (the 0.6 save in `browser_saves.json`, title case `save_pad_a`) changed for each run: at the camp at camera 0 with the hand, axe, pickaxe and bow, in Estonian; in the forest cave in front of its first chest at camera 1 with 12 wood and 5 stone, in English; in a boat on the sea 196 px from the whale, in Estonian. The pad is plugged in from the start and A continues the save.
- Mouse, keyboard and pad steps and what the player sees:
  1. Four mouse moves at the camp: the mouse becomes the input, the aim follows the pointer, Simm turns to the left at 400, 500 and back at 1000, 620 (G7-46, G7-47, screenshot `evidence/g7_29_pointer_aim_camp.png`).
  2. Z: the camera turns to 3 and the toast says "Vaade: LÄÄS" with the keys; the next move is turned back by the camera (G7-46, G7-50, screenshot `g7_30`).
  3. V, V, d-pad right and d-pad left: PÕHI, IDA, LÕUNA and IDA, one toast each (G7-50).
  4. Alt+Z, Meta+V and Alt+4: nothing changes, no toast (G7-43).
  5. Mouse down with the hand: a swing; the read 0.15 s later finds the swing at 0.05 s and the cooldown at 0.2 s (G7-48).
  6. 4, Space held 0.5 s and let go: one arrow (G7-44).
  7. Space held again, then the window loses the focus: the charge is gone, the save is written once, and letting go of Space shoots nothing (G7-45).
  8. Mouse down with the bow, a pointer cancel and mouse up: no arrow; mouse down again and up: the second arrow (G7-48).
  9. W held, then the page is hidden: Simm stops at x 1140.4965 while W is still down and the save is written once; the page is shown, W is let go, and pagehide writes once more (G7-45, G7-52).
  10. In the cave: Z and d-pad right are refused with no toast; two mouse moves are not turned by the camera (G7-46, G7-50).
  11. A: the chest menu (screenshot `g7_31`). RT held sets the whale hold, with no effect; X moves the 12 wood into the chest and writes the save once; Escape closes it (G7-51, G7-52).
  12. At the whale: A opens the whale menu and A starts the game (screenshot `g7_32`). A and Enter during the game press nothing (G7-51, G7-52).
  13. RT held 0.5 s raises the marker from 0 to 0.36, and let go 0.5 s it falls to 0.12; Space held raises it and let go it falls again (G7-51).
  14. Escape: the menu closes and the game stays at `playing` (G7-52).
- Demo-only shortcuts: the prepared saves; blur, the visibility change, pagehide and pointercancel dispatched by the script, since headless Chromium does not lose the focus or hide the page. This is the browser game itself; the script reads the state through one line appended to the served copy of `src/game.js` (read-only getters), logs the canvas pointer moves, lists the toast texts with a MutationObserver and counts the save's writes.
- Gaps: real focus and page events, touch and pen were not recorded (G7-54); one window size; the PC port was not seen.

## GAME-007, fifth slice: localization and accessibility (the phrase table, tr and localizedData, every text of `game.js` that goes through `tr`, the static copy and the page language, the accessibility attributes of the title, the bench, the bag, the skills, the pause menu and the fire menu, the focus outline and reduced motion)

Modules: `gameplay/GAME-007/i18n_rules.gd` and `a11y_rules.gd`. Tests: `gameplay/GAME-007/tests/run_tests.gd` (14 tests of this slice). Spec: `AFTER_ART.md` item 7 and the board's GAME-007 fifth slice entry. Browser evidence: `fixtures/a11y_route.json` (browser 0.6 played in headless Chromium 158 by a synthetic pad and Playwright's keyboard and clicks, 5 runs, 30 recorded steps) and `fixtures/browser_i18n.json` (0.6's `src/i18n.js` and `src/model.js` run in Node 22, with every literal and template text `src/game.js` passes to `tr`).

What 0.6 has: 584 Estonian phrases with their English text; `tr` replaces them longest first between characters that are not letters, outside tags; `localizedData` runs `tr` on every string field at each read; the page's texts, labels, titles and its title are kept in Estonian and translated at each language change; tabs, tool slots, bag slots, recipes, filters, skills and language buttons carry roles and `aria-*` attributes; four elements are status regions; the focus outline is one colour; reduced motion stops the title art only.

PC column: Fable has not seen the PC, so every row is unknown.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G7-55 | The phrase table: 584 phrases; the keys sorted longest first, the table's order kept between keys of the same length; three keys written twice | `src/i18n.js:1-522`, `:526` | `test_table_and_order_match_browser`; `test_i18n_sources_unchanged` | pass | unknown |
| G7-56 | `tr` in English: the text cut at tags, pieces that start with `<` kept, each phrase replaced only between characters that are not letters (`\p{L}`), case-sensitive, left to right; in Estonian the text unchanged | `src/i18n.js:530-537` | `test_tr_cases_match_browser` (76 cases, with the look at each English result); `test_table_and_order_match_browser` (584 phrases) | pass | unknown |
| G7-57 | The template form: pieces and arguments joined as JavaScript joins them (null gives "null"), then translated as a whole; other values as `String(value ?? '')` | `src/i18n.js:531` | `test_tr_cases_match_browser`; `test_game_texts_match_browser` (27 templates) | pass | unknown |
| G7-58 | Every literal and template text `game.js` passes to `tr`, in both languages | `src/game.js` (384 calls) | `test_game_texts_match_browser` | pass (Node only) | unknown |
| G7-59 | `localizedData`: a getter per string field that runs `tr` at each read, other fields the same objects; the 337 strings of `model.js` it translates | `src/i18n.js:538-545`; `src/game.js:5-6` | `test_localized_data_matches_browser` (3 cases); `test_data_texts_match_browser` | pass (Node only) | unknown |
| G7-60 | The static copy and the page language: the body's text nodes, every `aria-label` and `title`, and the page title through `tr` at each language change; `lang` follows the game's language, and `index.html` says "et" | `src/game.js:17-22`; `src/index.html` | `test_a11y_static_copy` (177 text nodes in 3 pairs of title steps) | pass | unknown |
| G7-61 | The menu tabs: role `tab`, `aria-selected`, tabIndex 0 on the open tab and -1 on the others, only in the six main menus | `src/game.js:59` | `test_a11y_menus` (48 tabs in 8 steps, none in 22) | pass | unknown |
| G7-62 | The tool slots: `title` and `aria-label` the tool's name, `aria-pressed` the tool in hand, the class `locked` for a tool not owned, with no `disabled` and no `aria-disabled` | `src/game.js:210` | `test_a11y_menus` (180 slots in 30 steps, 120 of them locked) | pass | unknown |
| G7-63 | The bag slots' labels (the item's name and the stack's count, at most 20) and the status regions: the toast, the protection line, the recipe's state line, and the bag's feedback line, the only one with `aria-live` (polite) | `src/game.js:65`, `:69`, `:259`; `src/model.js:3`; `src/index.html` | `test_a11y_menus` | pass | unknown |
| G7-64 | Recipes, filters, skills and language buttons: `aria-disabled` and `data-available` from the recipe's blocking reason; `aria-pressed` on the filter and the language in use; `aria-label` the skill's name | `src/game.js:22`, `:275`, `:278`, `:289`, `:304` | `test_a11y_menus` (17 recipes, 3 filters and 13 skills in each language) | pass (the language list by source only) | unknown |
| G7-65 | The focus outline: 3 px solid `#f7d678`, offset 3 px and 0 px on a recipe; a hidden element that keeps the pad focus gets `#f2d787` at 2 px; no outline on the focused canvas or on a button clicked with the mouse | `src/style.css:2`, `:7`, `:61` | `test_a11y_focus_and_motion` (12 focused, 8 hidden) | pass | unknown |
| G7-66 | Reduced motion: the title art's animation stops; `game.js` does not read the setting | `src/style.css:16` | `test_a11y_focus_and_motion` (30 steps) | pass | unknown |
| G7-67 | The fire's fuel button: "Lisa 1 puit · " and the fuel, with "Kütust:" translated and "Lisa 1 puit" not | `src/game.js:277` | `test_a11y_fuel_text` (4 fire steps); `test_i18n_findings` | pass (0.6 behaviour reproduced) | unknown |
| G7-68 | 0.6 findings: the fuel button half in Estonian; the help page's two headings (G7-27); "Eesti" and "min" kept on purpose; 170 identifiers through `tr`, none changed; a text that starts with `<` and has no `>` kept whole; an argument that is a phrase translated; the play area's label names keyboard keys only; no outline on the focused play area; the pause menu's and the recipe's own colours never shown; a hidden element keeps the pad focus; a locked tool reads like an owned one; no `tabpanel` | `src/game.js:59`, `:210`, `:277`, `:289-290`, `:310`, `:580`; `src/i18n.js:535`; `src/style.css:2`, `:7`, `:61`; `src/index.html` | `test_i18n_findings`; `test_a11y_static_copy`; `test_a11y_menus`; `test_a11y_focus_and_motion` | pass (0.6 behaviour reproduced) | unknown |
| G7-69 | Possible changes, not 0.6: "Lisa 1 puit" in the table; a locked tool slot marked for a screen reader; an outline on the focused play area; only shown fields translated | GAME-007 README | none | proposal, not built | unknown |
| G7-70 | Not modelled: a screen reader; contrast and text size; the attributes of the journal, build, map, NPC, chest, whale and help menus and of the language list in the browser; the 12 `tr` calls with other arguments run in Node; window sizes other than 1280 × 720 and browser zoom; Godot's own translation system; a demo scene | GAME-007 README; the menus' packages | none | gap: not planned | unknown |
| G7-71 | The gap ledger: every row in this file whose status is not a plain pass, a pass with a method note or a proposal not built is listed with each part it leaves open, and each part is covered by named rows that pass, closed by a named test in GAME-007, or named as PC, art, family, design, a measurement, a limit of the evidence or open; the ledger fails the tests when a row, a status, a pointer or a count stops matching this file | `GAME-007/fixtures/gap_ledger.json`, `GAME-007/gap_rules.gd`, `gameplay/COVERAGE.md` | `test_gap_rules_made_up`, `test_gap_ledger_present`, `test_gap_ledger_matches_coverage` | pass | unknown |

### Player path: the title, the bench, the skills, the pause menu and the fire in both languages (GAME-007 fifth slice)

The steps were played in browser 0.6 in headless Chromium with a synthetic pad and Playwright's keyboard and clicks (`fixtures/a11y_route.json`, runs `title_reduced_en`, `bench_et`, `bench_en`, `fire_en` and `fire_et`). The module replays the same runs in the five `test_a11y_*` tests. No physical controller, no screen reader and no family play.

- Normal start: nothing stored for the title run; for the others, a prepared version 6 save (the 0.6 save in `browser_saves.json`, title case `save_pad_a`) at the camp bench with 9 wood and 2 herbs, or next to a fire with 30 s of fuel. The pad is plugged in from the start and A continues the save.
- Pad, keyboard and click steps and what the player sees:
  1. Nothing stored, reduced motion on: the title in English, the page's `lang` "en", the title art still (G7-60, G7-66, screenshot `evidence/g7_33_title_english_reduced_motion.png`).
  2. Tab: the keyboard focus is on the play area, with no outline (G7-65, G7-68).
  3. A click on Eesti: all 59 texts, the labels and the page title in Estonian, `lang` "et", the Eesti button pressed. A click on English: the same 59 texts as at the start (G7-60, G7-64).
  4. In Estonian at the bench: A continues and A opens the bench. MEISTERDAMINE is the selected tab and plant fibre, the only open recipe of 17, has the yellow outline (G7-61, G7-64, G7-65, screenshot `g7_34`).
  5. D-pad down: the torch is focused. B closes the bench; the torch keeps the pad focus while hidden (G7-65, G7-68).
  6. View: the bag, with "Puit 9" and "Maitsetaim 2". RB four times: the skills, 13 labels (G7-61, G7-63, G7-64).
  7. The same in English (screenshot `g7_35` of the skills). Menu: the pause menu with "Continue adventure" focused and no tabs; Escape closes it (G7-61, G7-65, screenshot `g7_36`).
  8. At the fire in English: A opens the fire menu with the fuel button focused, "Lisa 1 puit · Fuel: 29 s"; in Estonian "Lisa 1 puit · Kütust: 29 s" (G7-67, G7-68, screenshot `g7_37`).
- Demo-only shortcuts: the prepared saves; Chromium's reduced-motion setting, set by Playwright for the first run. This is the browser game itself; the script reads the page and, through one line appended to the served copy of `src/game.js`, the state (read-only getters).
- Gaps: no screen reader; one window size; the other menus were not visited (G7-70); the PC port was not seen.
