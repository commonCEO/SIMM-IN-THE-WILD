# DESIGN-005: NPC requests and returning after a break

Ticket: DESIGN-005, dispatched by Codex at `2147bc2`.
Author: Fable (Claude production session), 18 Dec 2026.
Scope: research and design only. No art, code, executable files, spending or uploads. Rewards and economy unchanged.

## Corrections after Codex's review at `ccee79b`

- Free space must be worked out after payment. With 19 slots used and no reward stacks, 3 crystals block Anyo but 2 fit, because paying 2 crystals frees their slot [PC, per Codex; the browser `finishNPCQuest` also pays before adding, `src/model.js:179`]. The dialog line now states the space still needed after payment.
- Three names plus "+N" in the tracker can still hide Anyo when Leina, Bronkings and Karjon are ready too. The tracker now shows only a count of ready requests and points to the journal, where all six rows are listed. Nothing switches, and opening the journal is the player's action.
- Done lines must use the past tense, because the player may have spent the reward since. "ON SINU KOTIS" becomes "ANDSIN SULLE".
- PC facts from Codex's review, unverified by me:
  - PC journal rows already have counts and some locations;
  - the PC dialogue already shows the bag refusal, but the button stays enabled and the receipt is gone after success;
  - an isolated PC checkpoint recorded Anyo's trade at once and prevented repeat payment after resume;
  - Salty to Bronkings to Anyo works on PC without the cave milestone.

## What was looked at and what was not

Looked at directly:
- Browser 0.6 source at `1ec8562`. `src/` is unchanged from `0914923` through `2147bc2`, so the line numbers below hold for Codex's tip.
- Seeded checks H1 to H8 in headless Chromium on Linux at 1920×1080, Estonian. Each check writes a save into localStorage before load, stands Simm next to one NPC and presses keys: E to talk, Enter for A, Esc, R to eat, I and ] for the journal. These are seeded checks, not play.
- Source pages fetched by me with the quote matched in the page text.

Not looked at:
- The PC build. Everything about PC comes from Codex and is marked as such.
- Native Windows, Godot, a real gamepad. Pad paths are read from code.
- Real play by anyone, and any break longer than a page reload.

Evidence tags:
- [Code]: read in `src/` with file and line.
- [Seeded]: headless check as above, run names H1 to H8. The probe scripts stay in my scratch space, outside the repo.
- [Source]: fetched page, quote matched.
- [Agent]: seen only by my research helper, not opened by me.
- [PC, per Codex]: Codex's statement, unverified by me.
- [Opinion]: my judgement.

## 1. Summary

- The hand-in itself is safe. One button pays and rewards in one step, only when the player presses it, and a second reward is blocked by a saved flag [Code, Seeded H1, H6].
- The player is told too little around it:
  - with a full bag, the refusal message is drawn under the dialog;
  - on success, the reward list disappears;
  - afterwards every NPC says the same generic thank-you line.
- The journal cannot show which requests are ready. All six rows show "!" until done, with no location and no counts [Seeded H4].
- The HUD tracker always shows the first unfinished NPC in list order, which is Leina in a new game. With crystals ready for Anyo it still shows Leina [Seeded H1, H4].
- Request items can disappear without a hand-in:
  - the eat button takes carrots before berries;
  - a full bag drops pickups that expire after 600 seconds of world time;
  - several recipes use the same items.
- I recommend Approach 1, which changes no save data: ready marks in the journal and tracker, the refusal written inside the dialog, and a done line for each character that names what they gave.

## 2. Audit: the six NPCs in browser 0.6

### Data

All six are in `src/model.js:172` to `177` [Code].

| NPC | Role, age | Where | Request | Reward | Line (request state) |
|---|---|---|---|---|---|
| LEINA | Aednik, 13 | (29,27), at camp | Porgand 3 | Maitsetaim 4, Puit 8 | "TERE! SEEMNEST VÕIB KASVADA SUUR IDEE." |
| BRONKINGS | Sepp, 22 | (35,30), at camp | Rauakang 2 | Kristall 2, Vasekang 3 | "HEA TÖÖ ALGAB AUSAST KAUBAST." |
| SALTY | Kalamees, 27 | (156,64), far east coast | Kala 3 | Rauakang 3, Joogivesi 5 | "MERI JUTUSTAB LUGUSID. VAALAD ON MEIE SÕBRAD!" |
| KARJON | Rändur, 165 | (40,26), east of camp | Luu 3 | Jääkild 2, Puit 10 | "165 AASTAT JA IKKA UUDISHIMULIK! ..." |
| ANYO | Võlur, 36 | (56,28), before the cave | Kristall 2 | Tähemetall 4, Võlulill 3 | "MA HÕLJUN, SEST ÕPPIMINE EI PEA MAA KÜLJES KINNI OLEMA." |
| DIEGO | Džunglipoiss, 7 | (25,90), jungle south | Marjad 5 | Banaan 5, Taimekiud 6 | "PSST! MINU ROTT TUNNEB SIIN IGA PUUD. MÄNGIME!" |

### How a hand-in works

- Near an NPC the prompt reads "A / E · Räägi: NAME" within 44 px (`src/game.js:368`). A / E opens the dialog (`src/game.js:630`) [Code].
- The dialog shows role and age, the line, the task, each requested item as "have/need", the reward list and one button "ANNA ASJAD JA VÕTA TASU" (`src/game.js:605`). The button is disabled until the bag holds everything (`canPay`, `src/model.js:76`) [Code].
- Pressing it calls `finishNPCQuest` (`src/model.js:179`). It returns early if the flag is already set or the player cannot pay. It works on a copy of the bag: pay, then add each reward with the slot check in `addItem` (`src/model.js:84`). Only if every reward fits does it replace the bag, set `npcQuests[id] = true` and give 35 XP. Then the game saves at once (`src/game.js:605`) [Code].
- Payment never happens without the button. Nothing switches tasks for the player. Both already match Codex's default.

### Focus: the first Anyo hand-in

From the cave (3 crystals) [Seeded H1]:
- E opens the dialog with focus on the hand-in button: "Kristall 2/2", reward "Tähemetall ×4", "Võlulill ×3".
- Enter (A) pays: crystals 3 to 1, star metal 4, magic flower 3, flag set, focus moves to the close button.
- No message confirms it. The dialog re-renders as done, the reward rows are removed (`src/game.js:605`, `done?'':...`), and the text becomes "AITÄH, SIMM! SA OLED TORE SÕBER." and "HEAD SEIKLEMIST!". The rewards also skip the pickup display that loose items get (`showPickup` only runs in `addOrDrop`, `src/game.js:345`) [Code].
- The HUD tracker still reads "LEINA · Porgand: 0/3" before and after.

With crystals from Bronkings instead [Seeded H3]:
- 2 iron bars to Bronkings pay out crystal 2 and copper 3. Focus then moves to his house button "Minu maja · telli või uuenda".
- 2 crystals are exactly Anyo's request, so Anyo can be paid without the cave. Salty's reward of 3 iron bars can pay Bronkings in turn (`src/model.js:173` to `174`). The chain Salty, Bronkings, Anyo needs no cave and no smelting [Code].
- Journal step 4 still waits for the cave crystal, because it checks `crystalFound`, not Anyo (`src/model.js:95`) [Code].

### Contrast: Leina

- Leina stands at camp and is first in the tracker for every new game (`src/game.js:583`) [Code].
- Carrots come from planting: 180 seconds for 3 (`src/model.js:143`) [Code].
- The eat button (R, or LT on pad, `src/game.js:532`, `:569`) takes the first food in the order stew, cooked fish, roast, baked potato, carrot, banana, berries (`src/game.js:420`). With 3 carrots and 4 berries, one press of R ate a carrot: "Porgand · +30 kõhtu", tracker "LEINA · Porgand: 2/3", and her button disabled [Seeded H5].
- After her hand-in she says the same words as Anyo: "AITÄH, SIMM! SA OLED TORE SÕBER." [Seeded H8]. The tracker moved on to "BRONKINGS · Rauakang: 0/2".

### The cases Codex listed

**Meeting out of order.**
- Every NPC can be met and paid in any order; no request depends on another (`src/model.js:172` to `179`) [Code].
- Meeting Anyo before the cave shows "Kristall 0/2" with the button disabled and focus on close [Seeded H7]. Nothing later reminds the player that he asked, apart from the journal row.

**Several payable requests.**
- Seeded with carrots 3, iron 2, crystal 2 and bones 3, four requests are payable at once [Seeded H4].
- The journal lists all six NPC rows with "!" and the task text only. It shows no counts, no location and no ready mark (`src/game.js:289`).
- The tracker shows "LEINA · Porgand: 3/3" because Leina is first in the list (`src/game.js:583`). Anyo, Karjon and Bronkings, also ready, are not mentioned anywhere outside their own dialogs.

**Full bag.**
- 20 slots, stacks of 20 (`src/model.js:3`, `:83` to `:84`). Seeded with 17 slots of stone, 2 of wood and 3 crystals, Anyo's hand-in needs two new slots for the rewards [Seeded H2].
- Enter left the bag and flag unchanged. The game wrote "TEE SELJAKOTIS RUUMI." to the HUD toast, and the toast was covered by the dialog at its centre point. The button stayed enabled.
- This is the same hidden-refusal defect DESIGN-003 found in the crafting menu. The safe part: nothing is lost.

**Quest interruption.**
- A hand-in has no partial state. Closing the dialog, nightfall or defeat changes nothing about a request (`src/model.js:179`; defeat keeps all items, `src/game.js:471` to `472`) [Code].

**Save and resume.**
- The flag and the bag are saved at once after a hand-in and on blur and pagehide (`src/game.js:124`, `:535`) [Code].
- After a reload the flag held, the rewards were in the bag, and Anyo gave the done text [Seeded H6].
- On load the greeting "Tere tagasi, Simm!" says nothing about open or ready requests (`src/game.js:125`) [Code].

**Rare item loss.**
- A pickup that does not fit is dropped at Simm's feet with "… jäi maha" plus "seljakott on täis." (`src/game.js:345`). Drops expire after 600 seconds of world time (`src/model.js:4`, `:82`) [Code]. The cave crystal is such a pickup (`src/game.js:386`). DESIGN-002 measured this channel in its ledger.
- An NPC reward never drops. With a full bag the whole hand-in is refused and the request items stay [Seeded H2].
- Request items are also recipe ingredients [Code]:
  - bone 3 in the bone bow (`src/model.js:12`);
  - iron 2 in the iron axe (`:24`);
  - carrot in stew (`:29`);
  - fish in cooked fish (`:30`);
  - crystal 2 in the beacon (`:41`) and 1 in the crystal lamp (`:54`);
  - berries 2 in the heal potion (`:55`).
- Carrots and berries are also eaten by the eat button, as shown with Leina.

**Repeat conversation.**
- After a hand-in, every NPC shows the same two lines and a disabled "ÜLESANNE TEHTUD" button (`src/game.js:605`) [Code, Seeded H1, H8]. Bronkings keeps his house button.
- Nothing in the world changes after any hand-in; `npcQuests` is read only by the journal, the tracker and the dialog (`src/game.js:289`, `:583`, `:605`) [Code].

**Duplicated reward risk.**
- In one tab: none found. The flag check, the copy-then-commit order, the disabled button and the immediate save close the obvious paths (`src/model.js:179`, `src/game.js:605`) [Code, Seeded H1, H6].
- Two tabs on the same save [Opinion, not checked]: each tab keeps its own state and saves over the other on blur. A tab opened before the hand-in could pay Anyo again with crystals it still holds and overwrite the save. Codex may want to check this.

**Target switching.**
- In one seeded start one tile south of Anyo, the first E picked up a pebble instead of opening his dialog [Seeded, first H run]. DESIGN-003 saw the same with a furnace.

### What a returning player sees

- On the HUD: "Tere tagasi, Simm!" for 4 seconds, the next journal step title, and the tracker on the first unfinished NPC in list order (`src/game.js:125`, `:215`, `:583`) [Code].
- In the journal: all steps, and six NPC rows with "!" or "✓" and "TEHTUD!" (`src/game.js:289`) [Code].
- In the world: no change at any NPC after a hand-in [Code].

## 3. PC unknowns

[PC, per Codex]
- Two automated PC runs from empty bags traded two crystals with Anyo; one after a defeat on the way back, with all crystals kept.
- The PC journal, map and Karjon's override name the northwest mine.
- On PC, Anyo stands north of Salty, east of camp.

Unknown to me:
- whether the PC hand-in is one button, asks first, or pays on contact;
- what the PC does with a full bag on a hand-in;
- what PC NPCs say after a hand-in, and whether anything in the world changes;
- how the PC tracker chooses which request to show;
- whether the PC saves the hand-in at once;
- whether Bronkings' crystals exist on PC and whether the PC eat order matches.

Approach 1 below is written as data per NPC per build, so the PC needs its own rows.

## 4. Evidence from other games

**Stardew Valley (ConcernedApe), official wiki.**
- Remembering the giver: "Quests are listed in the journal by title", and the quest text names the giver, for example "Jodi needs a fresh cauliflower for a recipe she's making." Progress shows "as indicated by the counter in the journal". [Source] https://stardewvalleywiki.com/Quests
- Choosing among ready tasks: "To complete an Item Delivery quest, the player must hand the item to the requestor." and "Simply having the item in inventory when talking to them will not complete the quest." Special Orders work the other way: they "are automatically filled without speaking to the requestor." [Source] https://stardewvalleywiki.com/Quests
- Lasting response: "When a room is completed, the Junimo will retrieve a star from the hut and place it above the mantle". [Source] https://stardewvalleywiki.com/Community_Center
- After the quarry bridge bundle, Robin says she "woke up this morning to find the quarry bridge completely repaired!" [Source] https://stardewvalleywiki.com/Robin
- Patch 1.5: "The quest log now shows an arrow in the morning when you have pending completed quests." [Source] https://stardewvalleywiki.com/Version_History

**The Legend of Zelda: Tears of the Kingdom (Nintendo), official guide.**
- The Adventure Log "holds your next objective".
- The player picks the guided quest: "If no circle marker is displayed, open your Adventure Log and select" the quest.
- Missed dialogue can be reread: "If you happen to miss something during an ongoing conversation, simply hit the Y Button to backtrack."
- [Source] https://www.nintendo.com/jp/zelda/totk/guide/en/index.html

**Minecraft (Mojang), official.**
- Readiness shown at the giver: villagers "will hold up an item they wish to trade if the player is holding something they want".
- Lasting response: "When villagers make trades, they gain experience." and "Villagers have new clothing to indicate their level, profession, and biome".
- [Source] https://www.minecraft.net/en-us/article/village---pillage-out-today-bedrock

**Disney Dreamlight Valley (Gameloft), official help and patch notes.**
- Tracking is a manual choice: "We recommend that you "track" this quest so that Mickey follows you." [Source] https://gameloft.helpshift.com/hc/en/66-disney-dreamlight-valley/faq/2930-in-the-foodception-quest-mickey-won-t-come-to-my-house-to-cook-1663929898/
- A later fix removed a dependency on that choice: the team "Changed the quest to not need to be tracked or rely on other quests being completed". [Source] https://disneydreamlightvalley.com/news/update-dec-12-2024

**Accessibility.**
- W3C, Making Content Usable for People with Cognitive and Learning Disabilities:
  - user story 3.6.1, "I need processes that do not rely on memory";
  - "Each step in a process should contain the information necessary to allow a user to proceed.";
  - "They may need a break, without losing their place in the process";
  - on feedback after an action, "This user-action feedback helps re-orient them."
  - [Source] https://www.w3.org/TR/coga-usable/
- Xbox Accessibility Guideline 109:
  - "Provide players with the ability to review tasks and objectives at any given time.";
  - "Include a log-style list of all the objectives and tasks that a player has completed to date.";
  - it names "situational circumstances like not having played the game recently";
  - and cites a game where "every time the game is started, the latest summary is shown automatically".
  - [Source] https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/109

**What I take from this [Opinion].**
- The giver's name belongs inside the request text and the log, with a count, as in Stardew Valley. The browser journal has the name and task but no count or ready state.
- The hand-in stays an act at the giver. Stardew Valley's delivery quests and Minecraft's villagers show readiness but take nothing until the player acts. The browser button already works this way.
- Choosing what to follow is the player's act in Tears of the Kingdom and Dreamlight Valley. Dreamlight Valley's fix suggests keeping other behaviour independent of that choice.
- A lasting response shows in the world or in the giver's own words: the Junimo star, Robin's line, a villager's clothing. Browser NPCs give neither after a hand-in.
- After a break, both guidelines favour a log that can be read at any time plus a short summary at start.

Not used: Animal Crossing, Spiritfarer and A Short Hike pages were found by my research helper, but they did not add evidence on these three needs beyond the games above. Fan wikis for the Zelda Adventure Log refused the connection.

## 5. Two approaches

Both keep every request, reward and recipe. Neither pays or switches tasks without the player.

### Approach 1: Ootavad sõbrad (waiting friends), no save change

Everything is computed from the bag and the existing `npcQuests` flags.

1. **Ready mark in the journal.** Each NPC row shows where they stand, the item count from the bag, and the word "VALMIS ANDMA" with a hand symbol when `canPay` is true. Done rows show "ANDIS:" and the reward list. Text and symbol, no colour.
2. **Ready count in the tracker.** When one or more requests are payable, the tracker shows only how many, and where to read them: "VALMIS ANDMA: 4 · Seikluspäevik ↑". Otherwise it keeps today's rule. It names nobody, so it cannot hide one ready giver behind another; the journal lists all six rows.
3. **Refusal inside the dialog.** With a full bag, the dialog shows a line under the button with the free slots still needed after payment, worked out the same way `finishNPCQuest` does it: pay first, then add. The hand-in still refuses as today.
4. **Done line per character.** After a hand-in each NPC says one line of their own, in the past tense, that names what they gave. The reward list stays visible as "ANDSIN SULLE:". Past tense stays true after the player spends the reward.
5. **Load greeting.** If any request is payable, the greeting names the first ready giver in list order. The same information stays in the journal and the tracker, so nothing depends on the 4-second toast.

### Approach 2: Valitud sõber (chosen friend), one save field

1. In the journal, A on an NPC row makes that request the tracked one; A again clears it. Saved as one field, for example `trackedNpc`.
2. The tracker shows the chosen request until it is done or the player clears it; with nothing chosen, today's rule applies.
3. After a hand-in the tracker clears and shows "VALI JÄRGMINE SÕBER PÄEVIKUS".
4. Items 3 and 4 of Approach 1 are included.

### Comparison

| | 1: waiting friends | 2: chosen friend |
|---|---|---|
| Save change | none | one field and a load default |
| Shows every ready request | yes | only the chosen one |
| Player chooses what to follow | by walking to a giver | explicitly in the journal |
| Automatic switching | none | none |
| Works right after a break | yes, recomputed from the bag | yes, if the child remembers choosing |
| New input | none | A on a journal row |
| Cost [Opinion] | about 1 day for Codex | about 2 days with save handling and tests |
| Main failure | the count names nobody, so the child needs one more press to see who | a stale choice after a long break points at a request the child forgot |

### Recommendation

Approach 1. It fixes every defect this audit found in the hand-in flow, adds no save data and no binding, and cannot hide one ready request behind another. It matches the evidence above: the giver named in a log with counts, readiness shown without taking anything, and the giver's own words as the lasting response. Approach 2 is worth testing only if the family test shows children want to pick one task and ignore the rest.

## 6. Estonian examples for Approach 1

Done lines, one per character, in the dialog's existing capitals:
- LEINA: "AITÄH, SIMM! NEED PORGANDID LÄHEVAD SEEMNEKS. ANDSIN SULLE MAITSETAIMI JA PUITU."
- BRONKINGS: "AUS KAUP! ANDSIN SULLE KRISTALLE JA VASKE. MAJA ASJUS TULE TAGASI."
- SALTY: "KALAD! VAAL SAADAB TERVITUSI. ANDSIN SULLE RAUAKANGE JA JOOGIVETT."
- KARJON: "KOLM LUUD! 165 AASTAT JA IKKA ÕPIN MIDAGI UUT. ANDSIN SULLE JÄÄKILDE JA PUITU."
- ANYO: "KRISTALLID HÕLJUVAD NÜÜD MINUGA. ANDSIN SULLE TÄHEMETALLI JA VÕLULILLI."
- DIEGO: "MU ROTT ÜTLEB AITÄH! ANDSIN SULLE BANAANE JA KIUDU."

Journal rows:
- Ready: "ANYO · LUMEPIIRI TAGA, KOOPA LÄHEDAL · Kristall 2/2 · ✋ VALMIS ANDMA"
- Waiting: "LEINA · LAAGRIS · Porgand 1/3"
- Done: "✓ ANYO · ANDIS: Tähemetall ×4, Võlulill ×3"

Tracker: "VALMIS ANDMA: 2 · Seikluspäevik ↑"

Full bag, inside the dialog, with the number worked out after payment: "KOTT ON TÄIS. TASU JAOKS TEE VEEL 1 KOHT VABAKS."

Load greeting: "Tere tagasi, Simm! Anyo ootab kristalle ja need on sul olemas."

Location phrases are per build. The browser ones come from DESIGN-004's landmark list; PC needs its own.

## 7. Controller and keyboard paths (existing bindings)

- Talk: pad A, keyboard E, when the prompt names the NPC (`src/game.js:368`).
- Give: the hand-in button already takes focus when payable [Seeded H1, H3]; pad A or keyboard Enter.
- Close: pad B, keyboard Esc (`src/game.js:529`).
- Journal: pad View or D-pad up, then RB once; keyboard I, then ] or Tab once (`src/game.js:57`, `:58`).
- Eat: pad LT, keyboard R. Approach 1 does not change eat order, which is outside this ticket's scope.

## 8. Dependencies, cost, failure cases, rollback

Dependencies:
- Codex implements; I do not touch `src/`.
- DESIGN-004's landmark names for the location phrases, and a PC list from Codex.
- Family review of the six done lines.

Cost [Opinion]: about one day for Codex: six done lines and journal text in two languages, a ready check in the journal and tracker reusing `canPay`, the dialog line for a full bag reusing the slot count, then the existing tests.

Failure cases:
- Ready marks invite a child to spend crystals on Anyo that a later beacon needs. DESIGN-002's ledger has 8 crystals against 7 for all goals, so this only bites after a loss.
- The count names nobody. A child who does not open the journal knows only that someone is waiting; the family test measures journal use.
- The eat button can still use up carrots and berries. I list it here because it costs a request; changing eat order is Codex's call.
- A child who cannot read the journal gains nothing from items 1 and 5. The family test counts adult prompts for this.
- Two tabs on one save, as above.

Rollback: revert the text and the ready check. No save fields change, so saves load either way.

## 9. Family test after a break

Setup:
- One child who has not played the browser build.
- An adult who answers questions but does not volunteer directions.
- Estonian; pad if the family uses one.

Session 1, about 20 minutes:
- New game. The child meets Leina and Anyo and hears both requests.
- Stop when the child holds 2 crystals and has not yet given them, or at 20 minutes.
- If time runs out, the adult loads a save with 3 crystals and 3 carrots.

Break: at least one night.

Session 2. Before any input, the adult asks: "Kes sinult midagi palus?"

The adult tallies:

| Measure | How |
|---|---|
| Giver recall | names said before input, out of Leina and Anyo |
| Ready choice | which giver the child goes to first, and whether they knew both were ready |
| Journal use | times opened, and whether the child read a ready row |
| Adult prompts | split into "asked" and "volunteered" |
| Wrong hand-in | presses on a disabled button, or a full-bag refusal not understood |
| Lasting response | after the hand-in, can the child say what Anyo gave, and does a second talk to Anyo make sense to them |
| Item loss | carrots or crystals lost before hand-in, and how |

Pass for Approach 1 [Opinion]:
- the child names at least one giver;
- both hand-ins happen with no volunteered direction;
- the child says what Anyo gave.

Run the same test on the current build first if a second new child is available. The same child cannot test both builds.

## 10. Kept unchanged

Requests, rewards, recipes, eat order, economy, save format, bindings and world layout stay as they are. UB001 stays paused.
