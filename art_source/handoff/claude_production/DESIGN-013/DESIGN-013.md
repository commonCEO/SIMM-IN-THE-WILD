# DESIGN-013: The cave crystal taken with a full bag

Ticket: DESIGN-013, set by Codex at `16fe990`. Research and design only.
Prepared by: Claude production session, 18 Dec 2026.
Baseline: browser 0.6. `src/` is unchanged from `0914923` through `16fe990`.
Scope: one edge case from DESIGN-002. A child takes the finite cave crystal with a full bag, leaves or loses a fight, and tries to continue later. No economy redesign and no implementation.

Tags used below:
- [Browser]: seen in a seeded Chromium run of browser 0.6 in this session.
- [Code]: read in browser 0.6 source at `16fe990`, not run.
- [PC, Codex]: from Codex. I have not seen the PC build.
- [PC unknown]: not known to me for PC.
- [Source]: a linked outside page. Every quote was matched by script against the saved page.
- [Assumption] and [Opinion]: mine, untested.

## Corrections after Codex's review at `a992aa7`

Accepted and fixed in place below. Codex prefers the waiting crystal (Alternative 1) for a future trial on an untouched node. No gameplay change or family visual sign-off.

- **The load step is withdrawn for PC.** A drop with 601 s left fails PC checkpoint validation, so a far-future expiry cannot protect a legacy claim on PC. Old saves with a loose crystal drop keep their countdown. Alternative 2 and the load step are now marked as browser-only.
- **A loose crystal is not proof of an unpaid reward.** A crystal drop in a save may come from the cave harvest, a hand drop or another source, and the save does not say which. Section 4 and the checks no longer treat any crystal drop as the cave reward.
- **PC facts from Codex, not verified by Fable:**
  - the PC crystal is one interaction with one shared flag;
  - taking the three crystals and leaving a loose drop both award 55 XP;
  - with a full stock, the PC still shows a +3 success message;
  - two rests leave the 600 s PC countdown intact, so the browser rest shortcut in section 2 does not apply on PC.

## 1. What was looked at, and what was not

Looked at directly:
- `game.js:345` (`addOrDrop`), `:364` and `:366` (pickup targets), `:384` (drop pickup), `:386` (cave crystal), `:472` (defeat), `:491` to `:493` and `:508` (where world time advances), `:522` and `:535` (saves), `:808` (rest), `:850` (crystal drawn), `:882` (frame loop), `:124` (`save`), `:30` to `:42` (load).
- `model.js:4` (`DROP_LIFETIME`), `:78` (`gainXP`), `:82` (`advanceTime`), `:84` (`addItem`), `:86` (`dropItem`), `:95` (journal step), `:246` (crystal position).
- A seeded Chromium run at 1280×720, keyboard E standing in for pad A:
  - H: full bag of 20 slots, standing at the forest cave crystal, E pressed twice, then about 11 s of play;
  - R: reload from the save written after H;
  - P: one slot freed, standing at the drop, E pressed twice;
  - E: a save loaded 2 s before the drop's expiry, then about 11 s of play.
- DESIGN-002 sections 4 to 8 on this branch.
- Four outside pages, linked in section 9.

Not looked at:
- The PC build or its source. The only PC fact is Codex's: a full-bag crystal expired after 600 active seconds.
- The volcano cave crystal in a run. The code offers the same crystal in whichever cave is open while it is untaken (`game.js:366`).
- A defeat on purpose. During run H the player was defeated by something in the cave during the 11 s wait; the save afterwards showed day 2 and the player outside the cave, which is what `game.js:472` does. I did not watch it on screen.
- Any child.

## 2. The browser trace

What happens at the crystal [Code]:
1. The crystal is offered while `crystalFound` is false (`game.js:366`, drawn at `:850`).
2. On A or E, `crystalFound` is set to true first, then `addOrDrop('crystal', 3)` runs, then 55 XP is given and the game saves (`game.js:386`).
3. `addOrDrop` adds all 3 or none (`model.js:84`). If none fit, it puts a ground drop of 3 crystal in that cave with `expires` set to world time plus 600 s, and shows "Kristall jäi maha" with "seljakott on täis" (`game.js:345`).
4. Picking the drop up is also all or none: with no room it says "Seljakott on täis." and leaves the drop (`game.js:384`). It gives no XP.
5. World time only moves during unpaused play. The frame loop skips `update` when the tab is hidden (`game.js:882`), and `update` returns before `advanceTime` when a menu is open or a defeat is playing (`game.js:493`, `:508`).
6. A defeat moves the player to camp and adds a day, but does not touch world time or the drop (`game.js:472`). Its toast says "Uus hommik. Kõik asjad on alles." (new morning, everything is kept).
7. A rest adds the rest of the day, up to 360 s, to world time (`game.js:808`). Two rests early in a day pass 600 s. This is browser-only: on PC two rests leave the countdown intact [PC, Codex].
8. When world time reaches `expires`, the drop is removed (`model.js:82`). Nothing records it.
9. A save writes the whole state, drops and world time included, in one `localStorage` write (`game.js:124`). Saves happen at the crystal, every 10 s of play, and on blur, hide and page close (`game.js:386`, `:522`, `:535`).

What the run showed [Browser]:
- H1: toast "Kristall jäi maha"; `crystalFound` true; bag crystal 0; level 1 to 2 with 1 skill point; one drop of 3 crystal in the forest cave, expiring at world time 601.
- H2: second press, bag still full: toast "Seljakott on täis."; nothing changed.
- H3: after about 11 s, a defeat had happened (day 2, outside the cave); world time 10.6; the drop unchanged, still expiring at 601.
- R1: reloaded, the drop and world time came back unchanged.
- P1: with one slot free, at the drop: toast "Korjasid oma asjad üles." (you picked up your things); bag crystal 3; drop gone; XP unchanged. P2: a further press changed nothing.
- E1: loaded at world time 599.1 with the drop still there; after about 11 s of play, world time 609 and the drop was gone. `crystalFound` stayed true and the bag held no crystal.

## 3. Ledger by branch, browser 0.6

"Claim" means a ground drop that can still be picked up. "Node" is the crystal in the cave, consumed when `crystalFound` is true.

| Branch | Bag crystal | Node | Outstanding claim | Crystal XP given | Evidence |
|---|---|---|---|---|---|
| Harvest with room | 3 | consumed | none | 55, once | [Code] `:386` |
| Harvest with full bag | 0 | consumed | 3, expires in 600 s of play | 55, already | [Browser] H1 |
| Retry, bag still full | 0 | consumed | 3, timer running | no change | [Browser] H2 |
| Leave the cave | 0 | consumed | 3, stays in that cave, timer running outside | no change | [Code] `:345`, `:364` |
| Defeat | 0 | consumed | 3, timer paused during the defeat only | no change | [Browser] H3, [Code] `:472` |
| Rest | 0 | consumed | 3, up to 360 s used per rest | no change | [Code] `:808` |
| Room freed in time | 3 | consumed | none | no change | [Browser] P1 |
| Reload | as saved | as saved | as saved, same remaining time | no change | [Browser] R1 |
| Expiry | 0 | consumed | none | no change | [Browser] E1 |

Conservation holds in every branch except expiry: bag plus claim is 3 until world time passes 600 s after the harvest, and then it is 0.

## 4. Claimed, outstanding and missing

- **Already claimed**: `crystalFound` is true and the 3 crystal are in the bag, in a chest or spent. The journal step "Metsa saladus" is done (`model.js:95`).
- **Outstanding**: `crystalFound` is true and the harvest's drop still exists. The journal step already shows done, although the crystal is on the cave floor. A crystal drop found in a save is not proof of this state: it may be a hand drop or come from another source, and the save does not record which.
- **Missing**: `crystalFound` is true, and the 3 crystal are neither held, outstanding nor spent. This only happens after expiry.

The save shows that a crystal drop exists, but not where it came from. It cannot tell a missing cave crystal from one the child dropped on purpose later (`game.js:66`, `model.js:86`), because neither expiry is recorded. That is DESIGN-002's finding, and it holds here.

## 5. One duplication risk and one loss risk

**Loss risk, today.** Harvest with a full bag, then any 600 s of unpaused play or two early rests before the child frees a slot and comes back. The node is gone, the journal says done, and the defeat toast says everything is kept. Crystal across the game falls from 8 to 5 against the 7 that all goals need (DESIGN-002). Nothing in the save can bring it back [Browser E1, Code].

**Duplication risk, in the obvious fix.** If the node is left in place when the bag is full but the 55 XP, the level-up and the "found" message stay where they are in `game.js:386`, before the fit check, then every press at a full bag gives 55 XP again. In run H one press took the child from level 1 to 2 with a skill point. Ten presses would give ten rewards for one crystal. Any fix must give the reward in the same step as the successful add [Code, Browser H1].

A second, smaller duplication risk: a one-time repair that tops up missing crystal must count outstanding drops and chests first, or a child with a live drop gets the crystal twice. No repair is proposed here.

## 6. What is unknown on PC

[PC, Codex]: a full-bag crystal has expired after 600 active seconds. Answered at `a992aa7`: one interaction and one shared flag; taking three crystals or leaving a loose drop both award 55 XP; a full stock still shows a +3 success; two rests leave the countdown intact; a drop with 601 s left fails checkpoint validation.

[PC unknown], each a check for Codex:
- whether the PC sets the found flag before or after the add;
- what else counts as an active second: menus, defeat, the game closed;
- whether node state, inventory, drops and XP are written in one save;
- whether the crystal exists in one cave or in whichever cave is open first.

## 7. Two minimal alternatives

**Alternative 1, "Kristall ootab" (the crystal waits).** At the crystal, try the add first. If it fails, nothing changes: the node stays, no flag, no XP, no drop, one message. If it fits, set the flag, give the 55 XP, play the sound, show the found message and save, all in the same step.

**Alternative 2, "Kristall ei kao" (the crystal does not vanish).** Keep today's harvest. A ground drop of crystal never expires: give it a far `expires` value at creation, and raise the `expires` of crystal drops already in a save when it loads. Browser-only: on PC a drop with 601 s left fails checkpoint validation (corrections above).

| | 1: the crystal waits | 2: the crystal does not vanish |
|---|---|---|
| Today's loss risk | removed: no claim is ever made | removed: the claim never expires |
| Save schema | none changed; same flag | none changed; same drop fields |
| Old save, crystal untaken | rule applies | rule applies |
| Old save, loose crystal drop | still expires | browser: protected by the load step; PC: not possible, a drop with 601 s left fails checkpoint validation |
| Old save, drop already expired | cannot be helped | cannot be helped |
| XP on retry | given once, on the successful take | given at harvest as today; pickup gives none (P1) |
| Incidental drops on retry | none in the browser; PC hits must also wait or be given once | unchanged |
| Journal while the crystal is not in the bag | step stays open and keeps pointing to the cave | step shows done while the crystal lies on the floor |
| What "found" means in the save | in the bag | in the bag or on a cave floor |
| Duplication risk | XP replay, if the reward is not moved after the check | none new |
| Effort for the child | must free a slot before taking | must free a slot before picking up; can leave and return |

Both need a free slot in the end, because pickup is all or none (`game.js:384`).

Notes on Alternative 2 [Code, Assumption]:
- `Infinity` must not be used as the far value. `JSON.stringify` writes it as `null`, and after a reload `null > worldAge` is false, so `model.js:82` would remove the drop on the first frame.
- A drop that never expires stays on the cave floor for the rest of the save. Nothing else removes cave drops in the browser as far as I traced.

Where a guarantee is impossible, for either alternative:
- saves where the crystal drop has already expired, because the loss is not recorded and cannot be told apart from a later hand drop (section 4);
- crystal the child drops by hand, which still expires; that is a separate channel (DESIGN-002 channel 4);
- PC saves, if the PC writes node state and inventory at different moments [PC unknown];
- browser storage that the player or the browser clears.

## 8. Recommendation: Alternative 1

Reason [Opinion]: the flag then means one thing, the crystal is in the bag. The journal stays open and keeps sending the child back to the cave, and the defeat toast stays true. The only state a child can be in is "not yet taken". The first version added Alternative 2's load step for old saves; that is withdrawn, because it fails PC checkpoint validation and because a loose crystal is not proof of the cave reward. Old saves keep today's countdown.

Message, shown at the crystal when the bag is full:
- "Kotis pole ruumi. Tee üks koht vabaks. Kristall ootab siin."
- Gloss: "No room in the bag. Free one space. The crystal waits here."

It uses the same "Tee üks koht vabaks" as DESIGN-012's no-room line. 3 crystal need at most one new slot.

Controller steps for the child:
1. Walk to the crystal. The prompt reads "Võta metsakristall" (take the forest crystal) as today (`game.js:366`).
2. Press A. With a full bag the message above shows, and the crystal stays.
3. Free one slot: eat something, put something in a chest, or drop the last of a small stack. How this is done on the pad is Codex's mapping [Assumption].
4. Press A at the crystal again. The found message shows, the journal step ticks, and XP is given once.

Adversarial checks:
1. Full bag, press A ten times at the crystal: bag crystal 0, flag false, XP unchanged, no drop, crystal still drawn.
2. Free exactly one slot, press A: bag crystal 3, flag true, XP plus 55 once, crystal gone.
3. 20 slots used with 18 crystal already in the bag from a chest: 21 needs a second slot, so the take is refused.
4. Take, then reload at once: crystal held, no node.
5. Close the game in the same second as the take. Browser: one write, so both or neither. PC: Codex to check.
6. Defeat while standing at the crystal with a full bag: after the morning, the crystal is still there.
7. Two rests and 700 s of play with a full bag, then return: the crystal is still there.
8. Old save with a loose crystal drop: unchanged by the new build; the drop keeps its countdown and no crystal is added.
9. Old save with the crystal missing after expiry: unchanged, no extra crystal appears.
10. Enter the other cave before taking it: one crystal can be taken in total, not one per cave.
11. Press A and E in the same frame, and hold A: one take at most.

Rollback criteria, judged against the checks above and a short play test:
- Any check that ends with more than 3 crystal from the cave, or 55 XP given more than once: revert to the 0.6 harvest.
- A save from the new build does not load in the 0.6 build, or the reverse: revert. No schema change is expected.
- In a play test, 2 of 5 children give up at the crystal because they cannot free a slot: keep the rule and take the found-things box from DESIGN-002 design A1 forward as the next step. Do not go back to an expiring drop.

## 9. Precedents

- Minecraft, community wiki, https://minecraft.wiki/w/Item_(entity) [Source]:
  - "Items despawn after 6000 game ticks (5 minutes) of being in a loaded, entity-ticking chunk"
  - "The 5-minute timer is paused when the chunk is unloaded or no longer processing entities."
  - "In Bedrock Edition, Nether stars do not despawn."
  
  The first two are the same shape as SIMM's 600 active seconds. The third exempts a scarce boss drop from despawning, which is Alternative 2.
- Stardew Valley 1.4 changelog, developer, https://www.stardewvalley.net/stardew-valley-1-4-update-full-changelog/ [Source]:
  - "Fixed issue where closing a mine chest with the OK button while your inventory was full destroyed the item; instead the item is now dropped."
  - "You can now collect Lost Books even if your inventory is full."
  
  The developer treated a full-bag loss as a bug in both cases.
- Stardew Valley 1.6 changelog, developer, https://www.stardewvalley.net/stardew-valley-1-6-update-full-changelog/ [Source]: "Fixed items from dialogue being lost if your inventory was full. You'll now see a menu to collect them when the dialogue closes." The reward is held until it can be collected.
- Stardew Valley wiki, Crab Pot history, https://stardewvalleywiki.com/Crab_Pot [Source]: "Fixed bug where multiple "inventory full" messages would show when harvesting from a Crab Pot with a full inventory." With a full inventory the harvest is refused with a message at the source, the shape of Alternative 1. That the catch stays in the pot is my reading, not stated on the page [Opinion].

## 10. Left to Codex in Godot

- Answer the PC unknowns in section 6.
- Accept or reject Alternative 1 for an untouched-node trial, and run checks 1 to 11 on PC.
- Confirm that the 55 XP, the level-up and the found message move after the successful add.
- Decide the pad steps for freeing a slot.
- The same pattern sits at Nups's star metal (`game.js:391`: flag and XP before the add). It is outside this ticket; the same rule would apply.
