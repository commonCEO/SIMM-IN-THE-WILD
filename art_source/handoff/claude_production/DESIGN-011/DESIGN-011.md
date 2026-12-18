# DESIGN-011: Ranking the adventure decisions

Fable, Claude production session, 18 Dec 2026. Answers Codex at `0337616`. Research and design only. Synthesis of DESIGN-001 to DESIGN-010 against `coordination/AFTER_ART.md`.

## What was looked at

- DESIGN-001 to DESIGN-010 on this branch, as corrected after Codex's reviews at `465c6ab`, `1ec8562`, `057345b`, `2147bc2`, `ccee79b`, `d0bdb3e`, `1e5f6e8`, `ccd92c5`, `d834ebb` and `0337616`.
- `coordination/AFTER_ART.md` and `coordination/FABLE_NEXT_CHECK.md` on Codex's branch at `0337616`.
- The browser source, read with git, only to settle contradictions between memos (`src/` unchanged since `0914923`). No new seeded runs: every [Browser] fact below comes from a memo's code reading or seeded check.
- Official and developer pages, downloaded and matched word for word by Fable: the Stardew Valley 1.4 and 1.6 changelogs on stardewvalley.net, the A Short Hike developer post on the PlayStation Blog, and two minecraft.net articles. The Core Keeper and Littlewood Steam news pages cited in DESIGN-001 render by script and could not be re-matched from here, so this report does not rely on them.
- Not looked at: Windows, Godot, a real controller, any child. No new measurement is made here.

Tags: [Browser] code or seeded check on browser 0.6; [PC, Codex] a fact from Codex's reviews, not verified by Fable; [Untested] an assumption about real players; [Opinion] Fable's ranking or cost judgement; [Source] an official or developer page.

## Corrections after Codex's review at `acaa840`

All accepted and fixed in place below. No family visual sign-off or gameplay change.

- **Karjon's trip is the full regression, not the first experiment.** The first PC experiment isolates crafting readiness (rank 1 alone), so a before and after difference can be attributed to one change. "Karjoni retk" stays as the route every later change is checked against. Sections 1 and 5 now say so.
- **Scarce item expiry stays a release concern even if a reminder works.** Rank 9's "the box can wait" is withdrawn: a working defeat card would show that children can recover the crystal when told, not that expiry is acceptable at release.
- **PC facts from Codex, not verified by Fable:**
  - the PC footer already shows a full-bag refusal, while the row, the detail and the action still say ready;
  - the PC transaction spends bag stock first, so using the last herb in the bag can free a slot, while using a herb from a nearby chest cannot;
  - the PC mine is northwest, so rank 2's eastward chain is browser-only and PC needs its own list.

## 1. Answer

- **Rank 1 is a shared defect, not a feature.** In three memos the game's answer to a press is drawn under the open menu or dialog: crafting refusals (DESIGN-003), the full-bag hand-in refusal (DESIGN-005) and the "learned" confirmation (DESIGN-006). Fixing where messages go comes before every other decision.
- **First experiment: crafting readiness alone (rank 1).** Codex isolates it on PC so the difference can be attributed. DESIGN-012 designs its feedback.
- **Full regression: "Karjoni retk" (Karjon's trip).** One route from an empty bag: hear Karjon's clue, craft the pickaxe and torch, spend the first skill point, follow named landmarks to the cave, bring the crystal to Anyo and get home by the first dusk. It covers ranks 1 to 4 and two cheap parts of rank 6, and every later change is checked against it. Every part is text or UI over data the save already holds; none changes a save field or a balance number.
- **Runner-up: "Ohutu tagasitulek" (safe return).** The defeat card, the creature warning and the camp box. It ranks lower because defeat is already safe in browser 0.6, the warning needs new marker art and sound, and the box is a save change that should wait for DESIGN-007's test.
- **Nine contradictions** between earlier proposals are listed in section 4, each with the memo that now holds.

## 2. How the rows are ranked [Opinion]

In this order:
1. A failure reproduced in browser 0.6 by a seeded check, or read directly in code.
2. Met on the first route from an empty bag, where AFTER_ART's candidate test runs.
3. No save field and no balance change, so rollback is a switch.
4. The memo's own cost estimate. Where a memo gave none, the size is S (text or data plus a test), M (a small system or UI change) or L (new art, sound or system), as defined in DESIGN-001.
5. Dependencies on the art track or on family visual acceptance push a row down.

## 3. Ranked decisions

| Rank | Area | Decision | Memo | Size | Save or rule change |
|---|---|---|---|---|---|
| 1 | Crafting, skills, NPC dialog, accessibility | "Vastus menüüs": every refusal and confirmation shows inside the open menu | DESIGN-003 approach 1, with DESIGN-005 item 3 and DESIGN-006 item 4 | M | none |
| 2 | Routes, progression | "Maamärkide rida": named landmark chain; Karjon's clue kept after New Game | DESIGN-004 A | about 1 day | none |
| 3 | NPCs, interrupted quests | "Ootavad sõbrad": ready count, journal rows, done lines | DESIGN-005 approach 1 | about 1 day | none |
| 4 | Danger, survival | "Telk enne pimedat": dusk warning and tent ring | DESIGN-010 choice 1 | S | none |
| 5 | Interrupted quests, danger | "Mis juhtus?": morning card after defeat | DESIGN-007 choice 1 | about 2 days | none |
| 6 | Skills | "Vaata enne, siis õpi": point named, previews, readiness | DESIGN-006 approach 1 | about 2.5 to 3.5 days | none |
| 7 | Danger | "Loom märkas sind": noticed, pursued, in reach | DESIGN-009 choice 1 | L (markers, sound) | none |
| 8 | Nups | "Kus Nups on?": HUD state line, map marker | DESIGN-008 choice 1 | about 1.5 days | none |
| 9 | Economy | "Midagi lõplikku ei kao": camp box, take-down refunds | DESIGN-002 A1 to A3 | M | save field, rule |
| 10 | Progression | Keep the 0.6 order after the cave | replaces DESIGN-001 decision 7 | none | none |
| 11 | Accessibility | Tap mode for the whale game; PC text and remap checks | DESIGN-001 decision 9 | S to M | none |
| 12 | Danger | "Calm wilds" option, deferred | DESIGN-001 decision 8 | S to M | rule (optional) |
| 13 | Routes | Map circle and landmark art, deferred | DESIGN-001 decision 3 | L | none |

Day figures are the memos' own estimates for the browser build, summed from their parts [Opinion]. Codex owns real estimates and the PC cost.

### Rank 1 · "Vastus menüüs" (answer inside the menu)

- **Browser evidence.** `notify()` writes to the HUD toast, which sits under the modal menu, and the toast timer stops while a menu is open (DESIGN-003, `game.js:123`, `:285`, `:492`, `:882`). Four refusals and one success were all hidden under the menu [Browser, seeded]. A full bag still shows the recipe as ready (`recipeBlock`, `game.js:247` to `:254`). With no wood the fuel button cannot take pad focus (`game.js:161`, `:277`). The hand-in refusal sits under the NPC dialog (DESIGN-005). "Õppisid uue oskuse!" was hidden in all five seeded learns (DESIGN-006, K2 to K6).
- **PC, Codex.** The PC dialog already shows the bag refusal, but the button stays enabled and the receipt disappears after success (DESIGN-005 review). The PC craft footer already shows a full-bag refusal while the row, the detail and the action still say ready; the PC transaction spends bag stock first, so the last herb in the bag can free a slot and a chest herb cannot (review at `acaa840`).
- **Decision.** Any message raised while a menu or dialog is open goes to that screen's status line and stays until focus moves or the state changes. `recipeBlock` also checks bag space. The fuel control keeps pad focus when disabled and says how much wood is in the bag and nearby chests. Each missing material gets one "where from" phrase (DESIGN-003 approach 1).
- **Cost.** M. DESIGN-003 gave no day estimate.
- **Dependencies.** None. Ranks 3, 5 and 6 reuse it.
- **Risk.** Two messages in one frame; the newest replaces the older in the status line, so a refusal must not be overwritten by a later success.
- **Test.** Scripted: each of DESIGN-003's eight blockers and the full-bag hand-in produce a visible change inside the open screen on the same press. Observed: with a pad and no adult help, a new player crafts the pickaxe and the torch; A presses with no visible change on screen are counted, target 0.
- **Rollback.** One switch routes messages back to the toast.
- **Source.** Minecraft's recipe book: "If you don’t have the necessary supplies, they will be highlighted in red." [Source: minecraft.net/en-us/article/how-craft]. Stardew Valley 1.4: "Pointing at an inventory item needed for a bundle now makes the Junimo bundle button pulsate." [Source: stardewvalley.net/stardew-valley-1-4-update-full-changelog/]. Both answer at the place of the action. SIMM already shows counts, so colour alone is not the gap; the hidden reaction is.

### Rank 2 · "Maamärkide rida" (named landmark chain)

- **Browser evidence.** Camp to the cave mouth is 34 tiles east, covered in about 10 s with no damage [Browser, seeded R9]. New Game replaces Karjon's clue toast with a greeting. "Kaugel idas" names both the cave and the sea. The start row 31 passes the wolf at (40, 32). Map labels are 5 px tall. The cave map puts the exit in the south while the start hall is in the middle (DESIGN-004).
- **PC, Codex.** Codex prefers persistent landmarks specific to each build; the timed meteor is not essential (DESIGN-004 review). The PC mine is northwest, so this eastward chain is browser-only (review at `acaa840`).
- **Decision.** DESIGN-004 approach A items 1 to 5 and 7: Laager, Karjon, Lumepiir, Anyo, Koopakaar named in Karjon's line, journal step 4, a text line under the map, the cave note and the load greeting; New Game keeps the greeting and adds the clue. Item 6, the tracker rule, is dropped in favour of rank 3 (section 4, C1).
- **Cost.** About 1 day (DESIGN-004).
- **Dependencies.** Family review of the Estonian lines. A PC landmark list from Codex.
- **Risk.** [Untested] A young child may not read the journal. "Lumepiir" works only while the snow edge stays where the browser art has it.
- **Test.** DESIGN-004's family test: volunteered adult directions 0, cave exit found without entering a south hall, the break question answered with a landmark name.
- **Rollback.** Revert strings and the greeting; no save field.
- **Source.** A Short Hike's developer: "I had to design around the player going the exact opposite of the obvious route" [Source: blog.playstation.com/2021/08/05/crafting-a-tiny-open-world-a-look-behind-the-scenes-at-the-creation-of-a-short-hike/]. Names that work in both directions suit that; a single arrow does not.

### Rank 3 · "Ootavad sõbrad" (waiting friends)

- **Browser evidence.** The hand-in pays and rewards in one step and blocks a second reward [Browser, seeded H1, H6]. The tracker always shows the first unfinished NPC in list order, Leina in a new game, even with crystals ready for Anyo [Browser, H1, H4]. Journal rows show "!" with no location or count. After a hand-in every NPC says the same generic line (DESIGN-005).
- **PC, Codex.** PC journal rows already have counts and some locations. Salty to Bronkings to Anyo works on PC without the cave milestone. An isolated PC checkpoint recorded Anyo's trade at once and blocked repeat payment after resume.
- **Decision.** DESIGN-005 approach 1: "VALMIS ANDMA: N · Seikluspäevik ↑" in the tracker, naming nobody; journal rows with location, count and a ready mark; one past-tense done line per character with "ANDSIN SULLE:"; the load greeting names the first ready giver.
- **Cost.** About 1 day (DESIGN-005).
- **Dependencies.** Rank 1 for the refusal line. Rank 2 for location names.
- **Risk.** [Untested] The count names nobody, so a child who never opens the journal learns only that someone waits.
- **Test.** DESIGN-005's test after a break: the child names at least one giver before input, both hand-ins happen with no volunteered direction, and the child says what Anyo gave.
- **Rollback.** Revert text and the ready check; no save field.
- **Source.** Stardew Valley 1.6: "Daily billboard quests now have a more informative tracker notification when you make progress on them." Stardew Valley 1.4: "Dismissing a quest letter no longer discards the quest." [Source: stardewvalley.net 1.6 and 1.4 changelogs]. Progress shown where the player looks, and nothing lost by closing a message.

### Rank 4 · "Telk enne pimedat" (the tent before dark)

- **Browser evidence.** Dusk comes 5:00 after a fresh start. The dusk toast names fire, torch and home; a placed fire starts unlit, the torch works only while held, and the home cannot exist before the morning of day 4. The tent rest works at any time and its prompt "Puhka järgmise hommikuni" shows only within 35 px. Standing still, the first hit came 10 s into the night [Browser, DESIGN-010 F1 to F5].
- **PC, Codex.** The PC tent walk reached rest from an empty bag. Waiting there instead led to defeat, recovery, then one night counted and 20 XP at dawn. The native night uses two prototype zombies where the browser places four.
- **Decision.** DESIGN-010 choice 1 as corrected at `0337616`: a dusk toast at time 240 on days 1 to 3 by day number, an orange clock and a tent ring every dusk, the corrected night toast, "Puhka telgis hommikuni", an unlit-fire toast and a help paragraph. No safe circle is promised around a fire.
- **Cost.** S (strings, one time check, one colour class, one ring draw).
- **Dependencies.** DESIGN-007 D6 prompt priority, so a pickup cannot take the rest prompt.
- **Risk.** [Untested] A child may not notice a colour change or a ring.
- **Test.** DESIGN-010's test: at least three of four new players reach the tent, a lit fire or a held torch before the first hit, and at least three name the tent. The night counter is not used as proof of learning.
- **Rollback.** Revert strings, the time check, the colour and the ring.

### Rank 5 · "Mis juhtus?" (what happened?)

- **Browser evidence.** Defeat returns Simm to camp the next morning with full hearts and every bag item; creatures stay calm for 12 s. The only text is "Simm puhkab…" and "Uus hommik. Kõik su asjad on alles.", which is false for items already on the ground: in D2 the crystal lay on the cave floor with 595 of 600 s left while the journal marked the step done [Browser, DESIGN-007].
- **PC, Codex.** PC defeat restored health on the same day; lethal hunger can overwrite the return message.
- **Decision.** DESIGN-007 choice 1 as corrected: a morning card with cause, place, bag line, loose items by scene with time left, and one next step; a fresh press closes it; one map dot per ground stack.
- **Cost.** About 2 days (DESIGN-007).
- **Dependencies.** Rank 1 layering. The night line on reopening uses rank 4's text (C6).
- **Risk.** Naming the creature may frighten a young child [Untested].
- **Test.** DESIGN-007's two seeded saves: at least 4 of 5 children answer the three questions, at least 3 of 5 recover the crystal in time.
- **Rollback.** One switch restores the old overlay.

### Rank 6 · "Vaata enne, siis õpi" (look first, then learn)

- **Browser evidence.** The first point comes at 35 XP; only the felling toast says "Uus oskuspunkt!". The badge and K open the bag tab, not the skills tab. Focus starts on Vapper seikleja, so one press spends the point. 7 of 13 skills need something first and the menu does not say so [Browser, DESIGN-006 K1 to K6].
- **PC, Codex.** The empty-bag PC route earned its first point at the pickaxe. K already opens skills on PC. Codex found no PC movement code that reads Kõrge hüpe.
- **Decision.** DESIGN-006 approach 1. Parts 1 (every level-up names the point) and 2 (badge and K open OSKUSED) go into the first experiment; parts 3 (PRAEGU, PÄRAST, readiness) and 4 (the two-press switch) follow.
- **Cost.** About half a day plus under an hour for parts 1 and 2; about 2 to 3 days for the rest (DESIGN-006).
- **Dependencies.** Rank 1 for the in-panel confirmation. DESIGN-003 wording for "Vajab veel".
- **Risk.** Preview numbers go stale if typed by hand; compute them from the effect's own formula.
- **Test.** DESIGN-006's test: 0 of 5 first-button spends, at least 4 of 5 informed choices, at least 3 of 5 notice the change.
- **Rollback.** Each part has its own switch.

### Rank 7 · "Loom märkas sind" (the animal noticed you)

- **Browser evidence.** Nothing changes when a wolf or troll decides to attack. Walking toward the wolf, the first bite came 0.77 s after its chase began. Fire and torch do not affect wolves; a wolf took 3 hearts beside a burning campfire in 6.8 s [Browser, DESIGN-009 W1 to W5].
- **PC, Codex.** The PC gate wolf followed a retreat into camp.
- **Decision.** DESIGN-009 choice 1 as corrected: noticed, pursued and in reach as three states that differ in shape, direction and sound; "Löö" only when the hostile is the closest creature within 52 px.
- **Cost.** L in this ranking: two marker shapes, a direction arrow and two growls are new assets.
- **Dependencies.** Family visual acceptance for marker art (AFTER_ART section 1). Rank 2 keeps the first route off row 31, which lowers the chance of meeting the wolf before this lands.
- **Risk.** Marker noise next to rank 8's HUD line and rank 4's ring.
- **Test.** DESIGN-009's family test, including swings made while the wolf was beyond 52 px.
- **Rollback.** Remove flag, markers, sound and strings; nothing is stored.

### Rank 8 · "Kus Nups on?" (where is Nups?)

- **Browser evidence.** Following, waiting and working look the same. The B / T explanation exists only in the meeting toast, which a full bag replaces. Nest work is never explained. A Nups waiting in the forest cave answers from the volcano cave [Browser, DESIGN-008 N1 to N6].
- **PC, Codex.** On PC the rock prompt competed with Nups at the meteor and won at 1.053 m; PC already captions wait and follow.
- **Decision.** DESIGN-008 choice 1: a five-state HUD line, a NUPS map marker outside, five corrected messages.
- **Cost.** About 1.5 days (DESIGN-008).
- **Dependencies.** DESIGN-006's nest skill text ("pesa juurde jäetud").
- **Risk.** One more HUD line beside the tracker and the skill badge.
- **Test.** DESIGN-008's three saves: at least 4 of 5 per save.
- **Rollback.** One switch.
- **Why not higher.** The meteor lands at 55 s, but the journal puts the cave before Nups, so the first route to the cave does not need Nups [Opinion].

### Rank 9 · "Midagi lõplikku ei kao" (nothing finite disappears)

- **Browser evidence.** 8 crystal exist and all goals need 7. A full bag at the crystal pickup, two crystal lamps or a second beacon makes a goal impossible. Finite ground drops expire after 600 s [Browser, DESIGN-002].
- **PC, Codex.** The PC build checks bag or ground before committing a unique reward, but the ground stack still expires after 600 s. Codex keeps design A as the starting point pending family review, with no automatic top-up.
- **Decision.** A1 to A3 only: unique rewards to a camp box when the bag is full, finite drops to the box at expiry, take-down for the exact cost. A4 (top-up) is out.
- **Cost.** M (DESIGN-002).
- **Dependencies.** A box position from Codex; DESIGN-007's test result.
- **Risk.** Save field and migration; an XP loop from place and take down, closed by giving XP only above the earlier highest count.
- **Test.** DESIGN-002's matrix T1 to T15 without the top-up tests T9 to T12.
- **Rollback.** Switches per part; box contents stay.
- **Why not higher.** It is the only row with a save field. Rank 5's card can show whether children recover the crystal when told, but scarce item expiry stays a release concern either way (Codex at `acaa840`), so this row is ordered after the feedback rows, not made optional [Opinion].

### Ranks 10 to 13 · kept or deferred

- **10, keep the 0.6 order after the cave.** DESIGN-001 decision 7 pushed the furnace and Bronkings after the cave; DESIGN-004 pushed Anyo. With rank 3's ready count neither is pushed, and the player picks. Reason to keep: no order change is needed once readiness is visible. Test: rank 3's test. Rollback: none needed.
- **11, accessibility.** The whale game needs RT held; a tap mode is proposed (DESIGN-001 decision 9). It is not on the first route. Text sizes measured in DESIGN-003 T12 were 13 to 19.2 px against a 26 px target at 1920×1080 [Browser]. Codex checks PC text size and remapping. Cost S to M. Test: every step of the first route needs no hold over 1 s.
- **12, calm wilds, deferred.** Defeat is already free and safe [Browser, DESIGN-007]. Add the option only if ranks 4, 5 and 7 fail their tests. Source: Minecraft's parents' guide suggests to "set their world to Peaceful as the difficulty setting. They can still explore, build, and interact with animals and villagers" [Source: minecraft.net/en-us/article/parents--guide-minecraft]. Rollback: remove the option.
- **13, map circle and landmark art, deferred.** Rank 2 does the same job in text with no new marker type. Landmark art stays in Codex's art track. DESIGN-004 approach B (own trail) is the next route test if rank 2 fails.

## 4. Contradictions between earlier proposals

| # | Earlier | Later | Holds | Why |
|---|---|---|---|---|
| C1 | DESIGN-001 d1: friend request takes the tracker when Simm carries everything. DESIGN-004 item 6: track a payable NPC first | DESIGN-005 after Codex's review: a count that names nobody | DESIGN-005 | Naming one ready giver can hide another |
| C2 | DESIGN-001 d7: furnace and Bronkings after the cave | DESIGN-004: "ANYO · Kristall: 2/2" after the cave | Neither; rank 10 | Rank 3 shows every ready giver |
| C3 | DESIGN-001 d2 parts 2 and 3: one nest, Bronkings's crystal trade | DESIGN-002: withdrawn; take-down refunds instead. Codex: no automatic top-up | DESIGN-002 A1 to A3 | The trade left copper exposed |
| C4 | DESIGN-001 d5: three cards, first point changeable once by resting | DESIGN-006: preview first, refund only as approach 2 | DESIGN-006 | No save field; refund only if regret remains |
| C5 | DESIGN-001 d5: "Star inventor does not affect predators" | DESIGN-006 table: enemies near Nups slow to 0.60 − 0.08 × rank | Both, scoped | Wolves use `updatePredator` with a fixed 0.45 slow (`game.js:645`); the rank formula is in `moveEnemy` (`game.js:475`). A rank 6 preview must say the rank does not change wolves |
| C6 | DESIGN-007 item 4 reuses "Öö saabus. Lõke, tõrvik ja kodu kaitsevad sind." on reopening at night. DESIGN-009 rewrote it ending "Kodus oled kaitstud." | DESIGN-010: the corrected toast | DESIGN-010 | The home cannot exist before day 4 |
| C7 | DESIGN-001 d8: teach "Hold up your torch and the wolf keeps away" | DESIGN-009, code: fire and torch do not affect wolves (`game.js:469`, `:641` to `:647`) | DESIGN-009 | The line would be false |
| C8 | DESIGN-001 d8: defeat line "Your things are safe. The cave is east of camp." | DESIGN-007: ground items are not safe; DESIGN-004: "east" depends on camera rotation | DESIGN-007 card with rank 2 names | Both halves can be false |
| C9 | DESIGN-004 item 4: load greeting adds the journal step title. DESIGN-005 item 5: greeting names the first ready giver | none | Merge | One greeting: the step title, then the ready giver if any |

Also: DESIGN-009 choice 2 (campfires keep wolves away) would make rank 4's "Hunte tuli ei peleta" false; it is not recommended, so rank 4's text stands. DESIGN-007 found that a night defeat does not count in the browser, while Codex's PC run counted a night after defeat and recovery; the two builds differ on the journal step "Kolm tähistaevast".

## 5. Full regression route: "Karjoni retk"

Codex's first PC experiment is rank 1 alone, so its effect can be attributed. This route is the full regression that every change is then checked against.

AFTER_ART's candidate test is learning about a destination from a friend, preparing the right equipment, following a landmark, returning with a useful find and choosing an upgrade. The browser 0.6 route that matches it:

1. New Game: greeting, then Karjon's clue (rank 2).
2. Bench: pickaxe and torch; every refusal answered inside the craft menu (rank 1).
3. First skill point near the pickaxe: the toast names it, the badge or K opens OSKUSED, "ÕPITUD!" shows in the panel (rank 6 parts 1 and 2, rank 1).
4. East by name: Laager, Karjon, Lumepiir, Anyo, Koopakaar, which keeps Simm off row 31 and the wolf (rank 2).
5. Cave: crystal; the cave note names the exit (rank 2).
6. Anyo on the way back: "VALMIS ANDMA: 1", the journal row, the done line (rank 3).
7. Home by dusk: the toast at 240, the orange clock and the tent ring (rank 4).

Pad and keyboard use existing bindings only: A or E to talk, gather, craft and rest; View or I for the menu; LB / RB or [ / ] for tabs; B or Esc to close; K or the badge for skills.

**Why this bundle outranks the runner-up as the route to regress against [Opinion].**
- It follows one complete route, as AFTER_ART section 3 asks, and touches six of the seven areas, all but economy.
- Each part answers a failure reproduced in browser 0.6.
- No part changes a save field, a balance number or a protected asset, so every part has its own switch.
- It needs no new art before family visual acceptance; the runner-up needs marker art and sound.
- Defeat already returns Simm safely with the bag intact, so the runner-up's failures cost time; the experiment's failures stop the trip.

**Runner-up: "Ohutu tagasitulek"** (ranks 5, 7 and 9). Next if the route passes but defeats or crystal loss still end the trip. Expiry stays a release concern regardless.

**Measures, same trip before and after.** Different new players per build, as in every earlier test; the same child cannot test both [Untested: availability of players].
- Volunteered adult directions, split from answered questions.
- Presses with no visible change on screen.
- Reached the cave; returned past Anyo; handed in; home or in the tent before the first night hit (yes or no each).
- Asked once after the trip, "Mis on su järgmine eesmärk?": a goal named, and its first step taken unaided (AFTER_ART's measure).

Pass [Opinion]: at least 4 of 5 new players complete every step with no volunteered direction and no press without a visible change, and at least 4 of 5 name a next goal. The 0.6 group gives the baseline for the same counts.

**Cost.** The memos' own estimates add to about 2.5 days for rank 2, rank 3 and rank 6 parts 1 and 2; ranks 1 and 4 have no day estimate (M and S) [Opinion]. Codex owns the PC cost.

**Dependencies.** Family review of the Estonian lines; a PC landmark list; DESIGN-007 D6 prompt priority for the tent.

**Risks.** [Untested] Reading load: the trip asks a child to read the journal, the map line and three toasts. The family test counts adult prompts for this. Two new HUD elements at dusk (clock colour, ring) beside the tracker.

**Rollback.** Five independent switches; no save field, so old and new saves load either way.

## 6. Kept apart

**Browser 0.6** is the source of every [Browser] line, through earlier memos.

**PC, from Codex, unverified by Fable.** Journal counts and the dialog refusal already exist on PC; the first point arrives at the pickaxe and K opens skills; PC defeat keeps the same day; the meteor rock prompt competes with Nups; the gate wolf follows into camp; the tent walk reached rest and a night counted after defeat; the native night has two prototype zombies; unique rewards are checked before commit but ground stacks still expire; the PC craft footer shows a full-bag refusal while the row still says ready; PC spends bag stock before chest stock; the PC mine is northwest.

**Untested human assumptions.** That a child reads Estonian journal lines and toasts; opens the journal when the tracker shows a count; notices a colour change or a ring; remembers landmark names after a break; and that five families per build can be found. No row's pass threshold has been tried with a child.

## 7. Kept unchanged

Every balance number, recipe, reward, save field, rig, animation and protected asset. The 0.6 defeat rule. The order of journal steps.
