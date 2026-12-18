# DESIGN-007: Returning after defeat

Ticket: DESIGN-007, dispatched by Codex at `d0bdb3e`.
Author: Fable (Claude production session), 18 Dec 2026.
Scope: research and design only. No art, code, executable files, spending or uploads. UB001 stays paused. No game changes.

The question: after a failed first expedition, can a child understand what happened, what survived and how to try again?

## Corrections after Codex's review at `1e5f6e8`

- The card keeps the bag line, lists loose ground items apart from it and names the scene where they lie, using the game's own words: "salakoobas" for the forest cave, "vulkaan" for the volcano cave, "kodu" for the house. The scene comes from the drop's saved fields (`inCave`, `caveKind`, `room`; `game.js:345`). Section 5 now has one line per scene.
- D1 already had the cave tools, the pickaxe and the torch. The cave cannot be entered without them (`game.js:388`), so D1 is the smallest kit that reaches the cave, not a trip before gear. The heading and summary now say so.
- Night spawns are up to four, not four. One is placed 260 px out in each of four directions and skipped where that point is water (`game.js:473`). The summary, D3b and the table now say so.
- D3b and D3c differ in exposure time as well as in the warning, so they do not show what the warning alone changes. D3c now says so.
- A map marker must follow the actual stack: one dot per ground stack at that stack's own position and scene, removed when it is picked up or expires. The fixed crystal marker on the cave map is not that dot. Choice 1 now says so.
- The card first tries a fresh press: it accepts the first press that starts after every key and button has been released since the defeat. A 1.5 s delay is held back as a fallback if the family test shows children still skip the card. Choice 1, the flow table, the risks and the test now say so.
- Finite recovery stays separate. Choice 1 does not change what is lost or kept; the camp box stays DESIGN-002's decision. The recommendation and the test now say so.
- PC facts from Codex's review, unverified by me:
  - an empty-bag PC test waited at the locked gate and was defeated after about 8.5 s, then stayed safe at camp for 15.5 s;
  - a separate scout crafted the tools and died after leaving with three crystals; all three were still in the bag;
  - PC defeat restored health on the same day, while browser 0.6 starts the next day (`game.js:472`);
  - the last PC checkpoint still had one heart until a later write;
  - lethal hunger can overwrite the return message on PC.
  Two follow for Choice 1: the day line is browser-only unless PC also changes the day, and the card must sit above every toast, with toasts waiting until it closes.

## What was looked at and what was not

Looked at directly:
- Browser 0.6 source at `d0bdb3e`. `src/` is unchanged from `0914923` through `d0bdb3e`, so the line numbers below hold for Codex's tip.
- Seeded trials D1 to D6 in headless Chromium on Linux at 1920×1080, Estonian. Each trial writes a save into localStorage before load, then waits, presses keys or reloads. These are seeded trials, not play.
- Earlier seeded runs R4, R7 and R8 from DESIGN-004, cited where they apply.
- Source pages fetched by me with each quote matched in the page text.

Not looked at:
- Human play. No child or adult has played these situations for this memo.
- PC. The only PC evidence is Codex's: its scripted unprepared scout died on the return route. That is one observed route, not a frequency.
- A real gamepad, native Windows, touch screens and sound.
- How often defeat happens. Every trial started from a chosen state, often with 1 heart.

Tags: [Code] source line read; [Seeded] seeded browser trial; [Calc] my calculation from game code; [Source] external page; [PC, per Codex]; [Opinion] my judgment.

## 1. Summary

Answer, browser 0.6: a child gets back safely, but the game does not tell them what happened or what was left behind.

- Defeat is safe. Simm wakes at camp the next morning with full hearts, a full stomach and every item in the bag. Hostile animals go home and stay calm for 12 s [Code, Seeded D1, D4].
- The game never says what caused the defeat, where Simm woke or what to do next. The only text is "Simm puhkab…" and "Uus hommik. Kõik su asjad on alles." [Code, Seeded D1].
- That promise is not true for items already on the ground. In D2, the crystal fell on the cave floor because the bag was full. After defeat it was still there with 595 of 600 s left, and the morning message said everything was kept. The journal had marked the crystal step done the moment it fell [Seeded D2].
- Closing the game mid-trip is different: reopening puts Simm back on the same spot with the same hearts. Reopening outside at night brings back up to four night creatures around Simm, without the dusk warning [Code, Seeded D3, D3b].
- A defeat at night does not count as a survived night, so "Kolm tähistaevast" does not advance [Code].
- Recommendation: Choice 1, "Mis juhtus?" (what happened?), a morning card that names the cause, the place, what is kept and what was left behind. No save or balance change.

## 2. Audit of browser 0.6

### What can hurt Simm

| Source | Where | Rule | Message at the moment |
|---|---|---|---|
| Night creatures | outside at night | contact under 25 px (`game.js:475`) | none, only flash, sound and particles |
| Bats | caves | same contact rule (`game.js:475`, `:517`) | none |
| Wolf, bear, skeleton, troll, jaguar, polar bear | outside, near their home | contact while chasing (`game.js:646`) | none |
| Lava and eruption | volcano | standing on lava (`game.js:505`) | "Laava põletab!" and a tip |
| Four fixed spots | volcano cave | within 24 px (`game.js:505`) | none |
| Thirst at 0 | hot areas | 1 heart every 8 s (`game.js:507`) | "PALAV! JOO VETT…" |
| Hunger at 0 | anywhere | 1 heart every 15 s (`game.js:510`) | "Kõht on tühi! Söö marju." |

- Each hit takes 1 heart, then Simm is safe for 2 s, or 3 s with Kindel süda (`game.js:470`) [Code].
- Simm starts with 5 hearts (`src/model.js:9`) [Code].

### The defeat sequence

1. At 0 hearts, `beginDeath` shows the overlay and clears held keys (`game.js:471`) [Code].
2. The overlay reads "Simm puhkab…" and "Uus hommik. Kõik su asjad on alles." (`index.html:9`) [Code, Seeded D1].
3. At 1 s, the game restores Simm (`game.js:472`) [Code]:
   - position: camp, tile (31, 31), outside the cave;
   - hearts, hunger and thirst: full;
   - day + 1, time 0, which is morning;
   - night creatures removed; hostile animals sent home and calm for 12 s;
   - 3 s safe from hits;
   - Nups placed beside Simm, if Nups was following;
   - the game saves.
4. At 2.7 s the overlay closes and the toast says "Uus hommik. Kõik asjad on alles." [Code, Seeded D1].

The overlay and toast never name the cause, the place where Simm woke, or anything left behind. Nothing on the map or in the journal records the defeat [Code].

### What survives a defeat

| State | After defeat | Evidence |
|---|---|---|
| Bag | all kept | D1: crystal 3 and copper ore 2 before and after |
| Tools, skills, XP, chests, buildings | all kept | `game.js:472` changes none of them |
| Items already on the ground | stay where they fell; the 600 s timer keeps running | D2: crystal 3 on the cave floor, 600 s left after the drop, 595 s after defeat |
| Dropped items on the map | not shown | the cave map draws the cave start, the fixed crystal spot and Simm (`game.js:590`); the world map draws LAAGER, VULKAAN, KOOBAS, the NPCs, VAAL and SIMM (`game.js:594`) |
| Nups following | wakes beside Simm | D1: Nups at (30.4, 31.1), outside |
| Nups told to wait | stays where it waited | `moveAlienScene` only moves a following Nups (`game.js:393`) |
| Journal steps and NPC requests | unchanged | D1, D2: same step text before and after |
| Night count for "Kolm tähistaevast" | not increased when defeat happens at night | the count rises when a night ends normally (`game.js:508`), or on any rest at the camp spot or in bed, at any hour (`game.js:626`, `:634`, `:808`) |
| Bronkings's house order | one day closer | defeat adds a day, and the order checks the day number (`src/model.js:261`) |
| Ground item timers and crops | unchanged | they use world time, which defeat does not advance (`game.js:472`, `src/model.js:82`, `:145`) |

### D1: defeat in the forest cave with only the cave tools

- Seed: forest cave next to a bat, 1 heart, pickaxe and torch, no weapon skills, crystal 3 and copper ore 2 in the bag, Nups following. The pickaxe and torch are the least that gets Simm into the cave (`game.js:388`).
- The bat hit within 0.3 s. The overlay showed "Simm puhkab… / Uus hommik. Kõik su asjad on alles."
- After: camp (31, 31), day 2, morning, 5 hearts, the same bag, Nups beside Simm. The toast said "Uus hommik. Kõik asjad on alles." The journal still showed "Oma paik maailmas". The tracker still showed "LEINA · Porgand: 0/3".
- What the child is not told: that a bat did it, that Simm is now at camp, 34 tiles west of the cave mouth (DESIGN-004), and that the cave can be entered again with the same tools [Seeded].

### D2: defeat after a valuable pickup

- Seed: forest cave at the crystal (56, 12), bag full (20 of 20 slots), 1 heart, a bat at (54, 12).
- E on "Võta metsakristall": the crystal did not fit. The toast said "Kristall jäi maha" and "seljakott on täis.", and the prompt became "A / E · Korja kristall (3)".
- At that moment `crystalFound` became true, and the journal moved on from "Metsa saladus" to "Oma paik maailmas", while the crystal lay on the floor.
- The bat defeated Simm 3.7 s later.
- After: camp, empty of crystal, the 3 crystals still on the cave floor with 595 s left. The toast said "Uus hommik. Kõik asjad on alles." [Seeded].
- If those 595 s of world time pass, the crystals disappear (`src/model.js:82`). DESIGN-002 counted 8 crystals in the world against a need of 7, so this loss makes Anyo, the beacon or the last home level impossible (DESIGN-002, section 1, and section 5, loss channel 1).
- The timer runs on world time wherever Simm is (`src/model.js:82`) [Code].
- Each rest at the camp spot or in bed adds 360 minus the time of day to world time, at any hour (`game.js:626`, `:634`, `:808`). Waking at time 1, two rests add 719 s, more than the 595 s left [Calc].
- D6 tried this. The camp rest spot is 55 px west of the wake tile (`game.js:373`). In my seed, standing on it showed "A / E · Korja oks", then "Korja marju", then "Raiu puud", because nearby pickups took the button first; no rest happened in two presses [Seeded]. How often a real camp leaves the rest prompt free is not known.

### D4: trying again along the start row

- Seed: 1 heart next to the wolf's home at (40, 32), day 1.
- The wolf hit within 0.3 s; Simm woke at (31, 31) with 5 hearts.
- Holding east straight away passed the wolf's home with no hit, because the wolf was calm for 12 s. Simm stopped at column 50, the one-level step DESIGN-004 found, at 5.5 s [Seeded].
- Without that calm window, DESIGN-004's run R7 on the same row took a hit at column 37.8, and run R8 on the way back took a hit near column 41 [Seeded, DESIGN-004].
- Codex's PC scout died on the return route [PC, per Codex]. The browser runs show the same stretch as the risky one, but one route is not a frequency.

### Closing mid-trip

- The game saves every 10 s and when the window loses focus or is hidden (`game.js:522`, `:535`) [Code].
- D3: closed in the cave at night with 2 hearts, then reopened. Simm was on the same tile, still in the cave, with 2 hearts, at the same time of night. The toast said "Tere tagasi, Simm!" [Seeded].
- D3b: reopening outside at night spawns up to four night creatures, one 260 px out in each of four directions and skipped where that point is water (`game.js:125`, `:473`). The dusk warning "Öö saabus. Lõke, tõrvik ja kodu kaitsevad sind." is not shown, only "Tere tagasi, Simm!". Standing still at the cave mouth with 3 hearts, Simm was defeated within 16 s [Code, Seeded].
- D3c, for contrast: the same spot loaded 3 s before dusk. The creatures came with the warning, and Simm lost 1 heart in the same 16 s [Seeded]. D3b and D3c differ in exposure time, about 3 s, as well as in the warning, so they do not show what the warning alone changes.
- D5: a save written in the first second of defeat holds 0 hearts at the spot of defeat. On reopening, the toast said "Tere tagasi, Simm!" and the overlay was showing at 0.8 s. At 6.8 s Simm was at camp with 5 hearts [Seeded]. The game starts a defeat on any frame where hearts are 0 (`game.js:493`), so this case already ends at camp [Code].

| | Defeat | Closing and reopening |
|---|---|---|
| Where Simm is | camp, (31, 31) | the same spot, in or out of the cave |
| Hearts, hunger, thirst | full | as saved |
| Time | next morning | as saved |
| Night creatures | removed | up to four spawned around Simm if it is night and Simm is outside, with no warning |
| Items on the ground | stay, timer runs | stay, timer runs |
| Message | "Uus hommik. Kõik asjad on alles." | "Tere tagasi, Simm!" |

### Repeated defeat and loss that cannot be undone

- Repeated defeat right after waking is unlikely on the start route: morning, full hearts, and the hostile animals calm for 12 s (D4).
- The risk returns when the child waits longer than 12 s and then takes the same row past the wolf, as R7 showed.
- Reopening outside at night is the sharpest repeat risk: up to four night creatures around Simm, the hearts as they were saved, and no warning (D3b).
- Going back for a dropped crystal means passing the same bats. DESIGN-004's R4 lost 1 heart next to the crystal.
- Defeat itself never loses an item [Code; DESIGN-002, section 5]. The loss that cannot be undone is an item already on the ground when its 600 s run out. The defeat makes that loss more likely, because Simm is far away and the message says everything is kept.
- A defeat at night does not count the night. Resting at the camp spot or in bed counts one at any hour, so the step can still be finished [Code].

## 3. Evidence from other games and accessibility

Each quote below was matched word for word in a copy of the page I fetched on 18 Dec 2026. The Stardew and Minecraft wikis are community pages, not the developers' own.

### Stardew Valley

Community wiki:
- What happens: "The player will pass out when health reaches zero." ([Health](https://stardewvalleywiki.com/Health))
- Where the player wakes: "Depending on which one it is, the player may wake up in the entry room of The Mines, in the bedroom of the Farmhouse, or in Harvey's Clinic." ([Health](https://stardewvalleywiki.com/Health)) In the mines: "The player will awaken in the mine entrance, found by one of the villagers." ([The Mines](https://stardewvalleywiki.com/The_Mines))
- Cost: "While passed out, the player will lose gold and may lose up to three inventory items." ([Health](https://stardewvalleywiki.com/Health)) "If tools are lost, they are returned in the mail on the following day, though Fishing Poles and weapons will not be returned." ([The Mines](https://stardewvalleywiki.com/The_Mines))
- A letter the next day says what happened and where lost tools are: "Someone dropped you off at the clinic last night. You'd passed out from exhaustion!" and "Someone dropped your tools into the lost and found bin last night. Stop by the mayor's office to pick them up." ([Mail](https://stardewvalleywiki.com/Mail))
- Getting an item back has a limit: "Only one item (or one stack) can be recovered; the rest are lost permanently after it's selected." ([Adventurer's Guild](https://stardewvalleywiki.com/Adventurer%27s_Guild))

### Minecraft

Official site:
- [Taking Inventory: Recovery Compass](https://www.minecraft.net/en-us/article/taking-inventory--recovery-compass), 19 Jan 2023: "You drop your stuff, you respawn, you walk back to where you dropped it, you pick it up again, and get on with whatever you were doing." The same article names the problem case, "The second is when you don't remember where you died.", and describes an item whose job is "pointing to the location where you last died."
- [Snapshot 22w14a](https://www.minecraft.net/en-us/article/minecraft-snapshot-22w14a): "Unlike a normal Compass, the Recovery Compass will point to the last place you died"

Community wiki:
- The death screen shows a cause, "displaying a death message", and dropped items have a timer: "Like any dropped item, these drops decay after five minutes while that chunk is loaded." ([Death](https://minecraft.wiki/w/Death))
- From the same page's version history: "Death screen has a slight delay before buttons become active, to avoid accidentally clicking buttons when killed."
- "The 5-minute timer is paused when the chunk is unloaded or no longer processing entities." ([Item (entity)](https://minecraft.wiki/w/Item_(entity)))

### Accessibility

W3C COGA, editor's draft pages, whose wording may differ from the published note:
- "Provide easily-recognizable success or failure feedback with every user action." Listed under avoid: "Task succeeds or fails without feedback." ([status feedback](https://w3c.github.io/coga/design-guide/o4p10-status-feedback.html))
- "People with impaired executive function or memory need to have all the consequences presented in an orderly form to be able to make an informed decision." ([declared charges](https://w3c.github.io/coga/design-guide/o4p03-declared-charges.html))
- "When users know that their data won't be lost, they can recover from mental fatigue and return to successfully complete the task." ([data loss](https://w3c.github.io/coga/design-guide/o4p09-data-loss.html))

Xbox Accessibility Guidelines, pages marked as an archive:
- XAG 114: "If a change in context isn't player-initiated, a notification should be provided." ([114](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/114))
- XAG 109: "The ability to view prescriptive next steps can unblock players who are unsure of what they must do next to progress in the game." ([109](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/109))

Game Accessibility Guidelines: "Include contextual in-game help / guidance / tips" ([full list](https://gameaccessibilityguidelines.com/full-list/))

### Comparison

| | Stardew Valley | Minecraft | Simm, browser 0.6 |
|---|---|---|---|
| Says what happened | a letter the next day [Source] | a death message [Source] | no [Code] |
| Cost of defeat | gold and up to three items [Source] | the bag drops where the player died [Source] | none [Code] |
| Finding what was left | tools by mail or the lost and found; one item from the guild [Source] | walk back; the recovery compass points there [Source] | items stay where they fell, with no map mark [Code] |
| Timer on left items | the rest are lost once one is chosen [Source] | 5 min while the area is loaded, paused otherwise [Source] | 600 s of world time, running anywhere [Code] |
| Delay before the button works | not checked | yes [Source] | none needed today; input is blocked for 2.7 s [Code] |

What I take from this [Opinion]:
- Simm's defeat already costs less than both games. What Simm lacks is the telling: both games name the event, and Minecraft added an item whose only job is to show where things were left.
- Minecraft's item timer pauses once the player is far enough away for the area to unload. Simm's does not, which makes the time left more important to show.
- Minecraft's button delay is a precedent for a delay. Choice 1 tries a fresh press after release first and keeps the delay as a fallback.

Not looked at: the Terraria, Don't Starve and Valheim wiki pages on death refused automated fetches. Valheim's official pages only show that its death penalty is a world setting, so it is left out.

## 4. Two choices

### Choice 1: Mis juhtus? (what happened?). No save or balance change.

1. A morning card replaces the overlay text. It stays until the player presses A, Enter, E or clicks. Only a fresh press counts: one that starts after every key and button has been released since the defeat, so a held button cannot skip it. A 1.5 s delay is the fallback if the family test shows children still skip the card. It names:
   - the cause, from the last thing that took a heart;
   - the place: "Ärkasid laagris.", the same word as the map label LAAGER (`game.js:594`);
   - what is kept: "Seljakotis on kõik alles.";
   - loose items on the ground, apart from the bag line, with the scene and the time left, read from each saved drop;
   - one next step tied to the cause.
2. The last cause is kept in memory only. After a reload it falls back to a line without the cause.
3. Each ground stack shows as its own dot on the map of its scene, at that stack's position, drawn from the drops the save already holds. The dot goes when the stack is picked up or expires. The fixed crystal marker on the cave map is not this dot.
4. Reopening at night shows the existing dusk text "Öö saabus. Lõke, tõrvik ja kodu kaitsevad sind." before play resumes.
5. A save made during a defeat already ends at camp (D5). It shows the same card, without the cause line.

What it does not do: it does not change what is lost or kept, and it does not stop the 600 s timer, so the crystal can still be lost. Finite recovery stays DESIGN-002's question, decided separately.

### Choice 2: Leiukast laagris (found box at camp). Save and rule change.

1. At defeat, every finite item lying on the ground moves to a fixed box beside the workbench, without a timer.
2. The morning card from Choice 1 lists what was moved: "Leiukasti tõid: Kristall ×3."
3. This is DESIGN-002's design A, "nothing finite disappears", applied at the moment of defeat. It needs DESIGN-002's box in the save.

What it does not do: the box removes the loss but also the reason to go back, and it does not tell the child about night creatures on reopening.

### Comparison

| Question | Today | Choice 1 | Choice 2 |
|---|---|---|---|
| The child is told what caused the defeat | no | yes | yes, with Choice 1's card |
| The child is told where Simm woke | no | yes | yes |
| The message about kept items is true | no, if items lie on the ground (D2) | yes, ground items are listed separately | yes, they are moved |
| A dropped crystal can still disappear | yes | yes, but the child is told the time left | no |
| Reopening at night gives a warning | no (D3b) | yes | no, unless Choice 1 is also done |
| Save change | none | none | the box |
| Balance change | none | none | finite items no longer expire after a defeat |

### Recommendation

Choice 1 [Opinion]:
- It answers all three parts of the question with text the game can already compute.
- It changes no save field or rule.
- It keeps DESIGN-002's box as a separate decision.

If the family test shows that told children still lose the crystal, that is evidence for DESIGN-002's box, which is decided there and not bundled with this card.

## 5. Exact Estonian text for Choice 1

Card title, kept from today: "Simm puhkab…"

Cause line, one of:
- bat: "Nahkhiir tabas sind koopas."
- night creature: "Öised olendid tabasid sind."
- wolf: "Hunt tabas sind."
- bear or polar bear: "Karu tabas sind."
- skeleton: "Luukere tabas sind."
- troll: "Troll tabas sind."
- jaguar: "Jaaguar tabas sind."
- lava, eruption or the volcano cave spots: "Laava põletas sind."
- thirst: "Palav oli ja vesi sai otsa."
- hunger: "Kõht jäi liiga kauaks tühjaks."
- unknown after a reload: no cause line.

Place and day:
- "Ärkasid laagris. Algab päev 2."
- The day sentence is for browser 0.6, where defeat starts the next day. Codex reports that PC keeps the same day; there the line is "Ärkasid laagris." alone.

Kept:
- "Seljakotis on kõik alles."

Left on the ground, only when there is something, one line per scene, after the bag line:
- forest cave: "Salakoopasse jäi maha: Kristall ×3."
- volcano cave: "Vulkaani jäi maha: Kristall ×3."
- inside the house: "Koju jäi maha: Kristall ×3."
- outside: "Õue jäi maha: Kristall ×3."
- then: "Korja see umbes 9 minuti jooksul. Kaardil on kollane täpp."

The scene words follow the game's own prompts "Sisene salakoopasse", "Sisene vulkaani" and "Sisene koju" (`game.js:373`). "Õue" is new.

Next step, by cause:
- bat: "Nahkhiired on aeglased. Kõnni neist mööda."
- night creatures: "Öösel hoia lõkke või tõrviku juurde."
- the wolf at (40, 32), between camp and the cave: "Hunt elab laagri ja koopa vahel. Mine temast põhja poolt mööda."
- bear or polar bear: "Karu kaitseb oma kodu. Hoia sellest kohast eemale."
- skeleton, troll, jaguar or another wolf: "Ta jookseb järele, kui lähed liiga lähedale. Mine kaugemalt mööda."
- lava: "Astu tumedale kivile ja hoia kraatrist eemale.", the tip the lava toast already gives (`game.js:505`).
- thirst: "Võta vett kaasa, kui lähed palavasse kohta."
- hunger: "Võta marju kaasa ja söö enne, kui kõht tühjaks jääb."

Button:
- keyboard and mouse: "Enter · Edasi"
- pad: "A · Edasi"

The game has no Estonian names for its creatures today, so "nahkhiir", "öised olendid", "hunt", "karu", "luukere", "jaaguar" and "troll" are new strings for Codex to confirm. The wolf line follows DESIGN-004's finding that rows 27 to 30 pass north of the wolf to the cave with full hearts (R9). The bat line rests on bats moving at 17 px/s (`game.js:517`), while Simm covered 34 tiles in about 10 s in R9, about 109 px/s [Calc]. A chase starts within 150 px and ends past 350 px; a bear or polar bear chases only while Simm is within 125 px of its home (`src/model.js:157` to `:159`). The last two animal lines describe those rules [Code].

## 6. Controller and keyboard flow

| Step | Today | Choice 1 |
|---|---|---|
| Defeat | overlay for 2.7 s, input blocked | the same overlay, then the card |
| Read and continue | nothing to press | a fresh A, Enter, E or click after all keys and buttons are released; a 1.5 s delay only as the fallback |
| See where things lie | not possible | I, K or C opens the bag tab and [ moves to the map; on the pad, View then LB; a yellow dot marks ground items |
| Reopen at night | "Tere tagasi, Simm!" | "Tere tagasi, Simm!" followed by the dusk line |

The map is the sixth main tab and the tabs wrap, so one step back from the bag reaches it (`game.js:51`, `:58`). [ and LB step back (`game.js:529`, `:562`). There is no direct map key [Code].

## 7. Effort, dependencies, risks, rollback

Effort estimate [Opinion]:
- Recording the last cause at the six `damagePlayer` call sites: half a day.
- The card, with the fresh-press rule and focus: half a day. It must sit above every other layer, because DESIGN-003 found toasts hidden under menus, and toasts wait until it closes, because Codex saw lethal hunger overwrite the return message on PC.
- Ground items in the card by scene and as one map dot per stack, with the time left worked out from `expires − worldAge` when shown: half a day.
- Dusk line on reopening at night: one hour.
- About 20 Estonian and English strings: two hours.

Dependencies:
- DESIGN-002 for Choice 2 and for the crystal count.
- DESIGN-003 for layering, so the card is never covered.
- DESIGN-004 for the wolf route in the next-step line.
- DESIGN-005: the card does not change the tracker or the journal.
- DESIGN-006: no skill change.

Risks:
- When two sources hurt Simm close together, the card names the last one.
- The time left goes stale if the card stays open. It is shown in whole minutes and worked out when the card opens.
- A child may press through the card at once. The fresh-press rule comes first; the family test counts skips, and the 1.5 s delay is added only if skips stay high.
- Naming the creature may frighten a young child. The lines name the animal without describing harm.

Rollback:
- One switch returns the old overlay text.
- No save field changes, so old and new saves load either way.

## 8. Family test

Two seeded saves, one child per session with a parent present. 5 families on 0.6 and 5 different families on Choice 1.

Save A, the crystal: forest cave, the crystal hall, bag full, 1 heart, a bat nearby. Prompt, read once: "Võta metsakristall." The crystal falls, the bat defeats Simm, and the card or the old overlay follows.

Save B, closing at night: Simm outside at the cave mouth at night with 3 hearts. The parent closes the tab and reopens it after a minute. Prompt: "Mine koju."

Recorded by the observer, or by a test-only log that is not shipped:
1. Save A, right after waking, three questions, each scored 0 or 1:
   - "Mis juhtus?" Score 1 if the answer names the bat or the cave.
   - "Mis sul alles on?" Score 1 if the answer is the bag.
   - "Kas midagi jäi maha? Kus?" Score 1 if the answer is the crystal in the cave.
2. Save A, the next 10 minutes of free play:
   - whether the child goes back for the crystal;
   - whether it is picked up before the 600 s run out;
   - every further defeat, with the time since waking;
   - whether the card was closed by a fresh press within 1 s of appearing, counted as a skip.
3. Save B: hearts lost in the first 20 s after reopening, and whether the child says it is night.

Pass for Choice 1:
- at least 4 of 5 children score 3 of 3 on the questions;
- at least 3 of 5 pick the crystal up in time;
- 0 of 5 are defeated again within 2 minutes of waking;
- in Save B, at least 4 of 5 say it is night within 20 s.

The 0.6 group gives the baseline for the same counts. If more than 1 of 5 children skip the card, the 1.5 s delay is added and the test repeated. If Choice 1 passes the questions but fewer than 3 of 5 recover the crystal, the loss is not a knowledge problem, and that result goes to DESIGN-002's separate decision on the box.

## 9. Kept unchanged

- Defeat keeps the whole bag, and the place, time and hearts on waking stay as they are.
- The 600 s ground timer, the crystal count and every reward.
- The save format, under Choice 1.
- Progression, economy, skills and quests. DESIGN-002, DESIGN-004, DESIGN-005 and DESIGN-006 stay the references for those.
