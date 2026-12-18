# DESIGN-006: The first skill point

Ticket: DESIGN-006, dispatched by Codex at `ccee79b`.
Author: Fable (Claude production session), 18 Dec 2026.
Scope: research and design only. No art, code, executable files, spending or uploads. UB001 stays paused. No game changes.

## Corrections after Codex's review at `d0bdb3e`

- Height-only reachability says nothing about routes blocked by water, trees, rocks or buildings. Kõrge hüpe is now described as opening no new tile on terrain height alone, with obstacles not checked. The memo no longer says it opens nothing.
- Nups following and Nups working are separate states:
  - the slowing part of Täheleiutaja and all of Täheudu work only while Nups follows Simm (`game.js:474`);
  - the nest part of Täheleiutaja and all of Usin abiline work only while Nups waits within 120 px of a nest (`game.js:476`).
  The skill table and the companion variant now say so.
- A child who picks the first card on purpose can still make an informed choice. The family test now scores an informed choice on the two answers alone. The second press is a switch that the test turns on only if it is needed.
- Täpsuslask adds 1 to every arrow, a tap included (`src/model.js:87`). Build A now says so.
- PC facts from Codex's review, unverified by me:
  - the empty-bag controller route earned its first point at the pickaxe;
  - View then LB twice reaches the skills tab;
  - K already opens the skills tab on PC;
  - one A buys Vapper seikleja;
  - a seeded second point bought Täpsuslask without a bow;
  - Nutikas meister rank 1 changes the same four recipes and the PC bucket;
  - an isolated PC check spent two points on Kõrge hüpe, and Codex found no PC movement code that reads it.
- Visual acceptance is open.

## What was looked at and what was not

Looked at directly:
- Browser 0.6 source at `ccee79b`. `src/` is unchanged from `0914923` through `ccee79b`, so the line numbers below hold for Codex's tip.
- Seeded checks K1 to K8 in headless Chromium on Linux at 1920×1080, Estonian. Each check writes a save into localStorage before load and then presses keys (I, [, ], arrows, Enter, Esc, 4) or clicks. These are seeded checks, not play.
- Two calculations, run in Node against the game's own `src/model.js`:
  - the crafting discount over all 48 recipes that have a cost;
  - which tiles can be reached from camp with a normal jump and with Kõrge hüpe, using `heightAt`.
- Source pages fetched by me with each quote matched in the page text. The Core Keeper notes were matched through Steam's own news API, because the store page renders by script.

Not looked at:
- Real play from a fresh start. I did not time how long the first point takes.
- A real gamepad. Pad paths below come from code.
- PC. Codex gave no PC skill facts at `ccee79b`, so this memo makes no PC claims. I did not read `godot/` for this ticket.
- Native Windows, touch screens and sound (sound names come from code).

Tags: [Code] source line read; [Seeded] seeded browser check; [Calc] my calculation from game code; [Source] external page; [Opinion] my judgment.

## 1. Summary

- The first point comes at 35 XP. Felling four trees or befriending Nups (+35) is enough. Only the felling toast says "Uus oskuspunkt!". Level-ups from Nups, nights, crafting, NPC requests and the crystal show only as a changed number on the HUD badge [Code, Seeded K1].
- The HUD badge "✦ 1 OSKUSPUNKTI" and the K key open the bag tab, not the skills tab. The canvas label says "K oskused" [Seeded K2, Code].
- In the skills tab, focus starts on Vapper seikleja. One Enter or A spends the point there [Seeded K2].
- 4 of 13 skills work the moment they are learned. 7 need something first: a bow, a rod, Nups, a nest, a fire or a furnace. The menu lets the player learn them anyway and does not mention the missing thing [Code, Seeded K3, K4].
- Two skills change little. Nutikas meister rank 1 makes 4 of 48 recipes cheaper by 1 or 2 units. On terrain height alone, Kõrge hüpe reaches no tile that a normal jump cannot reach. Obstacles were not included, so this does not settle whether it opens a route [Calc].
- After learning, the "Õppisid uue oskuse!" toast sits under the open menu [Seeded K2 to K6].
- Recommendation: Approach 1, "Vaata enne, siis õpi". It changes no save field and no balance number.

## 2. Audit of browser 0.6

### XP and points

- A fresh save starts at level 1, 0 XP, 0 points and the four root skills at rank 0 (`src/model.js:9`) [Code].
- `gainXP` needs `level × 35` XP for the next level and gives 1 point per level (`src/model.js:78`) [Code]. Total XP for each level:
  - level 2: 35;
  - level 3: 105;
  - level 4: 210;
  - level 5: 350.
- The 13 skills have 22 ranks in total. Buying all of them needs level 23, which is 8,855 XP [Calc].

| XP source | XP | Line | Toast names the new point |
|---|---|---|---|
| Felling a tree, stone, bush or ore | 10 | `game.js:352` | yes, for example "+5 puit · Uus oskuspunkt!" |
| Removing a stump | 4 | `game.js:350` | no |
| Picking up a branch, pebble or sand | 2 | `model.js:198` | no |
| Harvesting a garden bed | 10 | `model.js:146` | no |
| Crafting or cooking, 8 or 12 depending on the menu path | 8 to 12 | `game.js:269`, `:333` | no |
| Smelting at a fuelled station | 8 | `game.js:319` | no |
| Placing a building piece | 5 | `game.js:454` | no |
| Defeating an enemy | 8 | `game.js:417` | no |
| Catching a fish | 8 | `game.js:511` | no |
| Surviving a night | 20 | `game.js:508` | no |
| First shelter | 35 | `game.js:516` | no |
| Befriending Nups | 35 | `game.js:391` | no |
| Finding the forest crystal | 55 | `game.js:386` | no |
| Finishing an NPC request | 35 | `model.js:179` | no |
| Rainbow gold | 25 | `model.js:232` | no |
| Freeing the whale | 20 | `game.js:611` | no |

Seeded K1: at 30 XP, the night ended and gave +20. Level went 1 to 2 and points 0 to 1. The toast said "Algab uus päev! Elasid öö üle." with no word about the point. The HUD badge changed to "✦ 1 OSKUSPUNKTI / Tase 2 · I / View" and got the `has-points` style: a 2 px border and a glow at about 19 % opacity (`style.css`) [Seeded, Code].

Nups arrives early. The meteor lands after 55 game seconds on day 1 (`game.js:509`), and befriending Nups gives exactly the 35 XP of level 2. A player who meets Nups first gets the first point without a word about it [Code].

### Earned points, spendable ranks, usable effects

- Earned points: level minus 1.
- Spendable ranks: a root skill takes a point at any time. A child skill also needs its root at rank 1 or more (`canUpgrade`, `src/model.js:80`). With 1 point, 4 ranks are spendable: the four roots.
- Usable effect: the purchase changes something for this player now.

| Skill | Max | Needs | Effect in code | Usable when | Shown in the menu |
|---|---|---|---|---|---|
| Vapper seikleja | 3 | none | +1 melee and arrow damage, +1 max heart per rank (`model.js:79`, `:87`, `game.js:411`) | at once, +1 heart is added immediately (K2: health 5 to 6) | "+1 löögijõudu ja üks lisasüda igal astmel." |
| Täpsuslask | 1 | Vapper seikleja | full bow charge 1.2 s to 0.78 s, +1 arrow damage (`model.js:87`) | after crafting the bow: 6 wood, 3 fibre, at the table | "Vibu laeb 35% kiiremini ning laetud nool teeb rohkem kahju." |
| Kindel süda | 1 | Vapper seikleja | +3 max hearts; after a hit, 3 s safe instead of 2 s (`model.js:79`, `game.js:470`) | at once | "Kolm lisasüdant. Pikem puutumatus pärast pihta saamist." |
| Nutikas meister | 3 | none | costs × (1 − 0.1 × rank), rounded up, at least 1; Bronkings services excluded (`game.js:217`) | rank 1 cheapens 4 of 48 recipes | "Meisterdamine ja ehitamine maksab iga astmega 10% vähem." |
| Kivimeister | 1 | Nutikas meister | twice the stone slabs (`model.js:85`, `:140`) | after the furnace: 12 stone, 4 wood | "Sulatusahjust saad kaks korda rohkem kiviplaate." |
| Ahjumeister | 1 | Nutikas meister | 1 wood burns 240 s instead of 120 s (`game.js:277`, `:315` to `:316`) | after a fire or furnace | "Puit põleb ahjus ja lõkkes kaks korda kauem." |
| Metsa sõber | 3 | none | +1 hit damage on resources and +1 item per felled resource, per rank (`game.js:351` to `:352`) | at once | "Korjad rohkem materjale ning tööriistad töötavad kiiremini." |
| Puuraidur | 1 | Metsa sõber | +2 wood per tree; stump 3 wood instead of 2 (`game.js:350`, `:352`) | at once, the axe is a starting tool | "Igast puust saad veel kaks puitu. Kännud annavad kolm puitu." |
| Kalameister | 1 | Metsa sõber | 2 fish per catch (`game.js:511`) | after the rod (4 wood, 2 fibre, at the table) and at a shore | "Iga õnnestunud püügiga saad kaks kala." |
| Kõrge hüpe | 2 | Metsa sõber | jump climbs 1 more height step per rank (`model.js:124`) | at once; no new tile on terrain height alone, obstacles not checked | "Iga aste lubab hüpata ühe maapinna astme võrra kõrgemale." |
| Täheleiutaja | 3 | none | enemies near Nups slow to 0.60 − 0.08 × rank of speed, at least 0.25; nest work every 35 / (1 + 0.5 × rank) s (`game.js:475` to `:476`) | slowing only while Nups follows; nest work only while Nups waits within 120 px of a nest; the two never act at the same time | "Nups aeglustab lähedasi vastaseid tugevamalt ja töötab kiiremini." |
| Täheudu | 1 | Täheleiutaja | slowing radius 100 to 160 px (`game.js:474`) | only while Nups follows | "Nupsi aeglustav aura ulatub kaugemale." |
| Usin abiline | 1 | Täheleiutaja | nest delivery 2 to 4 berries (`game.js:476`) | after the nest (8 wood, 2 star, 3 fibre), and only while Nups waits beside it | "Baasi jäetud Nups toob kaks korda rohkem marju." |

Counts [Code, Calc]:
- Work at once with a visible change: Vapper seikleja, Kindel süda, Metsa sõber, Puuraidur. That is 4 of 13.
- Need a craft, a building or a friend first: Täpsuslask, Kalameister, Kivimeister, Ahjumeister, Täheleiutaja, Täheudu, Usin abiline. That is 7 of 13.
- Change little, or nothing shown so far: Nutikas meister rank 1, and Kõrge hüpe on terrain height alone. That is 2 of 13.

### Paid effects that do nothing or cannot be seen

- Täpsuslask without a bow. K3 learned it with no bow. Pressing 4 then gave "Meisterda kõigepealt see tööriist." The skill panel had said nothing about the bow being missing [Seeded].
- Täheleiutaja without Nups. K4 learned it with `alienFriend` false. The panel showed the same text and the same enabled button as with Nups [Seeded]. `slowed()` returns false without Nups (`game.js:474`), and nest work needs a nest (`game.js:476`) [Code].
- Nutikas meister rank 1. Rounding up cancels 10 % on any cost below 10 [Calc]:
  - rank 1: 4 of 48 recipes are cheaper (bag, furnace, beacon, boat), 5 of 270 units saved;
  - rank 2: 10 recipes, 18 units;
  - rank 3: 14 recipes, 33 units.
  Axe, pickaxe, torch, bow and rod cost the same at rank 1. In K5 the craft tab text was identical before and after learning: 85 lines, no difference. Rows show no cost until a recipe is focused [Seeded].
- Kõrge hüpe. From camp (24, 33), every tile of the 192 × 144 map is reachable with a normal jump. 106 tile edges have a height difference of 2 and 8 have a difference of 3, so the skill gives shortcuts, not new places. This calculation uses terrain height only. Water, trees, rocks and buildings were not included, so it does not show whether Kõrge hüpe opens a route that obstacles block for a normal jump [Calc].
- Täpsuslask against zombies. Zombies have 2 hp (`game.js:473`). With Vapper seikleja 1, an uncharged arrow already does 2, so Täpsuslask adds nothing at night. It matters against 4 to 5 hp animals (`model.js:240`). Figures are for the plain bow, without the reinforced bow's +2 [Calc]:
  - wolf, skeleton or troll: a one-arrow kill needs 0.26 s of charge instead of 0.8 s;
  - jaguar: 0.52 s instead of 1.2 s;
  - bear: still two full arrows.
- The learn toast. In K2 to K6, "Õppisid uue oskuse!" was hidden under the open menu every time (`toastCovered` true) [Seeded].

### The menu and input paths

- I, K, the View button and a click on the HUD badge all open the bag tab (`game.js:57`, `:131`, `:532`, `:567`). K2: a click on "✦ 1 OSKUSPUNKTI" opened the bag [Seeded].
- OSKUSED is the 5th of 6 tabs, and the tabs wrap (`game.js:58`). From the bag it takes [ twice or ] four times, or LB twice or RB four times [Code].
- The pause menu reaches the tab more directly. K8: Esc opened the pause menu with focus on "Jätka seiklust"; → moved focus to "✦ Minu oskused"; Enter opened OSKUSED with focus on Vapper seikleja. ↓ goes to "? Kuidas mängida" instead (`game.js:290`) [Seeded]. The pad path is Menu, →, A by the same menu code; no real pad was used [Code].
- The canvas `aria-label` says "…I seljakott, B ehita, K oskused." (`index.html:4`), but K opens the bag [Code, Seeded].
- The skills tab (K2 screenshot) shows:
  - the title "Vali oma rada";
  - the line "✦ 1 oskuspunkti";
  - four columns with nodes marked "0/3 · +" (learnable), "0/1 · 🔒" (locked) or "✓" (full);
  - a detail panel with branch, name, description, rank bar, "Aste 0 / 3", a status line and the button "A / Enter · Õpi (1 punkt)" (`game.js:192` to `:197`, `:294` to `:308`) [Seeded].
- Focus starts on the first node, Vapper seikleja (`game.js:338`). Enter or A on a node calls `learnSelectedSkill` straight away (`game.js:189`, `:529`). K2: one Enter changed combat 0 to 1 and points 1 to 0 [Seeded].
- A mouse click only selects a node. A double-click or the panel button learns it (`game.js:305`). K6 confirmed both [Seeded].
- On a locked node, or with 0 points, Enter changes nothing and plays the swing sound (`game.js:198`). K3 and K7 confirmed that state did not change [Seeded].
- Nine descriptions state a number or a multiple. Four use words for at least part of the effect: Täpsuslask ("rohkem kahju"), Metsa sõber ("rohkem materjale", "kiiremini"), Täheleiutaja ("tugevamalt", "kiiremini") and Täheudu ("kaugemale"). None shows the player's current value, and none says whether the effect works yet [Code].
- Node buttons carry only the skill name as `aria-label` (`game.js:304`). A screen reader hears no rank or lock [Code].

### Interruption, reload and death

- Learning saves at once (`game.js:198`). Closing the menu before pressing spends nothing [Code].
- K4: after a reload, the rank and the spent point stayed as they were [Seeded].
- Death keeps skills and points. The toast says "Uus hommik. Kõik asjad on alles." (`game.js:472`) [Code].
- There is no refund or reset. A search for respec, refund and unlearn in `src/` found nothing [Code].
- A window blur clears held keys and bow charge only (`game.js:535`) [Code].

## 3. Two realistic early builds

The XP totals come from the table above. I did not time either build in play.

### Build A: Täpsuslask

1. Point 1 at 35 XP, for example four felled trees. Täpsuslask needs Vapper seikleja first, so the first point goes there.
   - Hearts go from 5 to 6 at once.
   - Melee damage goes from 1 to 2, so every hit kills a zombie.
   - The change is visible once the menu is closed.
2. Point 2 at 105 XP, for example Nups (35), the first night (20) and two more trees (20) on top of point 1. The player buys Täpsuslask.
   - Without a bow, nothing changes. The bow needs 6 wood and 3 fibre at the table. The panel does not say this.
   - With a bow, the charge bar "Vibu laeb · N%" fills in 0.78 s instead of 1.2 s. Every arrow, a tap included, does 1 more: a full arrow does 6 instead of 5.
3. Opportunity cost: the same point on Kindel süda gives +3 hearts that work at once.

### Build B: Metsa sõber, then Puuraidur

1. Point 1: Metsa sõber 1.
   - Trees and stones fall in 2 hits instead of 3, because they have 3 hp (`game.js:89`, `:117`).
   - A tree gives 6 wood instead of 5, a stone 5 instead of 4, a bush 4 berries instead of 3.
   - The next felled tree shows "+6 puit". The effect is visible within seconds.
2. Point 2: Puuraidur. A tree gives 8 wood instead of 6, and a stump 3 instead of 2.
3. Felling gives the same 10 XP whether a tree takes 3 hits or 2. More trees per minute means faster XP, and felling is the one source that names the new point.
4. Risk: more wood per tree fills the bag sooner. DESIGN-005 found the full bag to be a common block.
5. Opportunity cost: no extra hearts before the first night.

### Companion variant

- Täheleiutaja 1, then Usin abiline. Both need Nups, and they work in different places.
- The slowing part works only while Nups follows Simm. The nest part works only while Nups waits within 120 px of the nest, after B / T tells it to wait (`game.js:396`, `:476`).
- At the nest, berries come every 23.3 s instead of 35 s, and 4 instead of 2 per delivery.
- The nest costs 8 wood, 2 star and 3 fibre. Nups gives 6 star when befriended.
- Without a nest, the two points add only the stronger slowing, and only while Nups follows.

## 4. PC

Codex reported no PC skill facts at `ccee79b`. Its review at `d0bdb3e` added PC facts, listed under Corrections and unverified by me. Two follow for Approach 1:
- K already opens the skills tab on PC, so part 2 applies to the browser only.
- Codex found no PC movement code that reads Kõrge hüpe, so on PC the skill may do nothing at all.

Still open: whether every XP source announces the new point on PC.

## 5. Evidence from other games and accessibility

All quotes below were matched by me in the fetched page text.

Predicting an upgrade before paying:
- Stardew Valley wiki, Skills (https://stardewvalleywiki.com/Skills).
  - "At level 5 and level 10, players also select which one of two available Professions to specialize in."
  - The profession card text gives its number: "Crops worth 10% more."
  - Finding: the choice comes at fixed points, and the card states the number.
- Stardew Valley wiki, Player Menu (https://stardewvalleywiki.com/Player_Menu): "profession bonuses can be seen by hovering over the larger yellow boxes in each skill row."
- Hades, official patch notes, Patch 041 (https://supergiantgames.com/blog/hades-the-nighty-night-update-patch-notes): "Fixed tooltips not reliably showing up while mouse-highlighting Talents in the Mirror of Night".
  - Finding: the developer treats the tooltip before buying as a bug-level requirement.
- Hades, Patch 028 (https://www.supergiantgames.com/blog/hades-superstar-update-patch-notes/): "Some later Mirror of Night upgrades now require Chthonic Keys". Locked upgrades show what they need.
- Core Keeper, official 1.3.0.3 notes (https://store.steampowered.com/news/app/1621690/view/1844751498233548, matched through Steam's news API): "The Heartbound horde talent from the Summoning skill tree now correctly shows the bonus gained from the player's max health."
  - Finding: the talent panel shows the player's own number, not a generic sentence.

Noticing an upgrade after paying:
- Stardew Valley wiki, Skills: "Overnight, after the player goes to bed on the day a skill level increases, a popup announces the increase".
  - Also: "Like recipes, profession benefits are only available beginning the following day."
  - Finding: the level-up is announced once, at a calm moment, and the delay is written down.
- Hades, Patch 028: "Added new Death Defiance UI indicators based on the source of the effect".
- Core Keeper, 1.3.0.1 notes (https://store.steampowered.com/news/app/1621690/view/1844115010500796, matched through Steam's news API): "Adjusted the experience curves so skill points are earned faster at early levels." The first points are meant to come quickly.

Undoing a choice:
- Hades, Patch 040: "Removed ability to subtract ranks in a given talent; added a full Darkness refund option".
- Stardew Valley wiki, The Sewers (https://stardewvalleywiki.com/The_Sewers#Statue_Of_Uncertainty).
  - "The Statue Of Uncertainty allows the player to change" professions.
  - Also: "As soon as the player chooses a profession to change, the bonuses for existing professions disappear."
- Core Keeper fan wiki (https://corekeeper.atma.gg/en/Skills): "Allocated points can be reset and reallocated at any point by consuming 200" Ancient Coins. This is a fan source.
- Mario + Rabbids Kingdom Battle day-one notes, as reported by Nintendo Life (https://www.nintendolife.com/news/2017/08/herers_what_the_mario_plus_rabbids_kingdom_battle_day_one_update_does): "The Skill Tree reset is now free." This is press, not first-party.

Accessibility:
- Xbox Accessibility Guideline 114 (https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/114):
  - "A visual simulation that depicts how a particular setting or option will alter the player's UI should be provided."
  - "Provide context-sensitive help for each element on screen where necessary."
- W3C, Making Content Usable for People with Cognitive and Learning Disabilities (https://www.w3.org/TR/coga-usable/):
  - "I need support and explanations for any choices. The advantages or disadvantages are clear to me and I understand the effects of the choice I might make."
  - "I need rapid feedback or visual cues to indicate an event was successfully triggered."

Opinion, separate from the evidence: these games show the effect as a number at the moment of choice and say when it takes hold. Browser 0.6 states a number for 9 of 13 skills, but never the player's current value, never whether the effect works yet, and names the new point for 1 of 16 XP sources. Three of the four games also offer a way back.

## 6. Two approaches

### Approach 1: Vaata enne, siis õpi (look first, then learn). No save or balance change.

1. Every level-up names the point. The game compares the level before and after any `gainXP` call and adds "UUS OSKUSPUNKT!" to that toast. The felling toast already does this for one source.
2. The HUD badge and K open OSKUSED directly. This matches the canvas label. I and View still open the bag, and the pause path stays.
3. The detail panel shows the effect for this player:
   - a PRAEGU and PÄRAST line with numbers from the same formulas the effect uses;
   - a readiness line: "Töötab kohe" or "Vajab veel: …" with the missing item, friend or building.
   Learning stays allowed. The panel only tells the truth.
4. Spending takes two presses:
   - Enter or A on a node moves focus to the panel button;
   - a second Enter or A spends the point;
   - B or Esc returns to the node without spending.
   The mouse already works this way. Codex prefers to test this step, so section 10 starts without it. After learning, the panel shows "ÕPITUD!" with the new number, so the confirmation is not hidden under the menu.

What it does not do: it does not stop a player from buying Täpsuslask without a bow, and it does not change Nutikas meister or Kõrge hüpe. Those are balance questions for Codex.

### Approach 2: Mõtlen ümber (change my mind). One save field.

1. The rank learned most recently can be taken back until the next level-up. The panel button "Võta tagasi" returns the point.
2. The save gets one field, `lastLearned`: a skill id or null. It is cleared at each level-up.
3. A refund lowers the rank by 1 and adds the point back. Health drops by the hearts that rank gave, but never below 1.
4. Only the last rank can be taken back. A root with a learned child cannot be taken back.

What it does not do: it does not explain an effect before purchase, and it does not stop the accidental first Enter. It makes those mistakes recoverable.

### Comparison

| Question | Today | Approach 1 | Approach 2 |
|---|---|---|---|
| One Enter right after opening the tab spends a point | yes (K2) | not when the second press is on; section 10 tests whether it is needed | yes, but it can be taken back |
| The player sees whether the effect works now | no (K3, K4) | yes, readiness line | no |
| The player sees the current and the new value before paying | 0 of 13 | 13 of 13 | 0 of 13 |
| The player sees the confirmation | no, toast hidden (K2 to K6) | yes, in the panel | no |
| The player hears about each new point | 1 of 16 XP sources | 16 of 16 | 1 of 16 |
| Save change | none | none | 1 field |
| Balance change | none | none | none, unless refunds are used to swap skills often |

### Recommendation

Approach 1. It removes the accidental spend and the hidden confirmation that the seeded checks reproduced. It also shows every number before purchase, with no save or balance change. Approach 2 can follow if the family test still shows regret after an informed choice [Opinion].

## 7. Estonian examples for Approach 1

Level-up toast, any source:
- "UUS OSKUSPUNKT! K · OSKUSED"
- Pad: "UUS OSKUSPUNKT! Menu · Minu oskused"

Panel lines, with numbers from the code above:
- Täpsuslask:
  - "PRAEGU: vibu laeb 1,2 s. PÄRAST: 0,8 s ja nool +1."
  - Readiness: "VAJAB VEEL: vibu (6 puitu, 3 taimekiudu, laua juures)."
- Metsa sõber:
  - "PRAEGU: puu kukub 3 löögiga, 5 puitu. PÄRAST: 2 löögiga, 6 puitu."
  - Readiness: "TÖÖTAB KOHE."
- Vapper seikleja:
  - "PRAEGU: 5 südant, löök 1. PÄRAST: 6 südant, löök 2."
  - Readiness: "TÖÖTAB KOHE."
- Täheleiutaja:
  - "PRAEGU: Nups aeglustab vaenlased 60% kiiruseni. PÄRAST: 52%."
  - Readiness when Nups is not yet a friend: "VAJAB VEEL: Nups. Tähelangus on ida pool."
- Usin abiline, readiness: "VAJAB VEEL: tulnuka pesa (8 puitu, 2 tähte, 3 taimekiudu)."
- Nutikas meister, rank 1: "ODAVAM: seljakott, sulatusahi, tähemajakas, sõudepaat. Teised hinnad jäävad samaks."
- Kõrge hüpe: "Hüppad 2 astet kõrgele. Uusi kohti see ei ava, teeb tee lühemaks."

Panel button after the first press:
- "A / Enter · Õpi Täpsuslask (1 punkt) · B · Tagasi"

Confirmation in the panel:
- "ÕPITUD! Vibu laeb nüüd 0,8 s."

## 8. Controller and keyboard paths

| Step | Today | Approach 1 |
|---|---|---|
| Open the skills tab, keyboard | I or K, then [ [ ; or Esc, →, Enter | K; I then [ [ ; or Esc, →, Enter |
| Open the skills tab, pad | View, LB LB; or Menu, →, A | same |
| Open the skills tab, mouse | badge, then the OSKUSED tab | badge |
| Choose a node | arrows or left stick | same |
| Spend | Enter or A once | Enter or A, then Enter or A |
| Cancel before spending | Esc or B closes the menu | B or Esc returns to the node |

## 9. Cost, dependencies, risks, rollback

Cost estimate [Opinion]:
- Level-up toast for every source: about half a day, including a check that it does not stack with other toasts.
- K and badge routing: under an hour.
- PRAEGU, PÄRAST and readiness lines for 13 skills: one to two days. Each line must read from the same expression the effect uses, or the numbers will drift.
- Two-step spend with panel focus and the in-panel confirmation: about half a day.
- Estonian and English strings, about 30 lines: a few hours.

Dependencies:
- The bow, rod, nest, furnace and fire recipes, for the readiness lines. These are already in `src/model.js`.
- The `alienFriend` flag for Nups.
- DESIGN-003's blocker wording, so "Vajab veel" matches the craft menu's wording.

Risks:
- Numbers in the panel go stale if a formula changes. Mitigation: compute them, never type them.
- Two presses can feel slow to a confident player. The mouse button and double-click stay one action.
- XP is given at 18 call sites. One shared level check, for example in `refresh()`, avoids 18 separate edits.

Rollback:
- Each of the four parts can be switched off on its own.
- No save field changes, so old and new saves load either way.

## 10. Family test: informed choice or first button

Setup:
- One seeded save, day 1 evening, level 2, 1 point.
- Nups befriended, no bow, axe in hand, 20 wood in the bag.
- One child per session, with a parent present. 5 families on the 0.6 build and 5 different families on the Approach 1 build. Different families avoid a learning effect.

Prompt, read once: "Sul on oskuspunkt. Vali, mida õppida." No other help.

Recorded by the observer, or by a test-only log that is not shipped:
1. The nodes focused before the point is spent, and how many seconds the panel was on screen.
2. Which node got the point, and whether it was the first focused node with no other node viewed before.
3. Before closing the menu, two questions:
   - "Mis nüüd teisiti on?" Score 1 if the answer matches the effect.
   - "Kas saad seda kohe kasutada?" Score 1 if the answer matches the readiness line.
4. Five minutes of free play. Score 1 if the child shows or names the change without being asked.

Definitions:
- First button: the point went to the first focused node, and both question scores are 0.
- Informed choice: both question scores are 1. A child who picks the first card on purpose and answers both questions counts as informed. The number of nodes viewed is recorded but not required.

The second press is a switch:
- the first 5 Approach 1 families play with previews and the in-panel confirmation, and with the second press off;
- the second press is switched on for the next 5 families only if 1 or more of the first 5 spends is a first-button spend.

Pass for Approach 1:
- 0 of 5 first-button spends;
- at least 4 of 5 informed choices;
- at least 3 of 5 children notice the change within 5 minutes.

The 0.6 group gives the baseline for the same three counts. If Approach 1 passes the first two but fewer than 3 of 5 notice the change, the in-panel confirmation is not enough, and Approach 2 or a world cue is the next question.

## 11. Kept unchanged

- All 13 skills, their caps, prerequisites and numbers.
- The XP values and the 35 × level curve.
- The save format, under Approach 1.
- Death and reload behaviour.
