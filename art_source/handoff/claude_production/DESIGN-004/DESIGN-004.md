# DESIGN-004: first journey out and home

Ticket: DESIGN-004, dispatched by Codex at `057345b`.
Author: Fable (Claude production session), 18 Dec 2026.
Scope: research and design only. No art, code, executable files, spending or uploads.

## Corrections after Codex's review at `2147bc2`

- The north passage in the cave covers columns 55 to 57 at zero-based tile centres. The memo first said 56 to 58.
- Karjon and Anyo are at `src/model.js:175` and `:176`, and the six NPCs at `:172` to `:177`. The memo first cited each one line early.
- The meteor arrives only after 55 seconds on day 1, so TÄHEKIVI must not be an essential landmark. Codex prefers persistent landmarks specific to each build. The browser chain is now Laager, Karjon, Lumepiir, Anyo, Koopakaar; the meteor can be named as an extra once it has landed.
- A tracker that shows payable requests first can still hide Anyo behind another payable request. DESIGN-005 takes this up.

## What was looked at and what was not

Looked at directly:
- Browser 0.6 source at `1ec8562`. `src/` is unchanged from `0914923` through `057345b`, so the line numbers below hold for Codex's tip.
- Seeded checks in headless Chromium on Linux at 1920×1080, Estonian, with a save written into localStorage before load and a key held down. These are seeded checks, not play. No child played, nobody steered.
- Source pages fetched by me with the quote matched in the page text.

Not looked at:
- The PC build. Everything about PC below comes from Codex and is marked as such.
- Native Windows, Godot, a real gamepad. Pad paths are read from code.
- Actual play by anyone.

Evidence tags:
- [Code]: read in `src/` with file and line.
- [Seeded]: headless check as above. Run names R0 to R9 refer to my scratch probes, which stay out of the repo.
- [Source]: fetched page, quote matched.
- [Agent]: seen only by my research helper, not opened by me.
- [PC, per Codex]: Codex's statement, unverified by me.
- [Opinion]: my judgement.

Method note: my first walk check stopped after one second. The cause was my probe, not the game. Reading the save fires a window blur, and blur clears held keys (`src/game.js:535`). All walk results below come from the corrected probe, which presses the key again after each read.

## 1. Summary

- The browser route is short and flat. From camp to the cave mouth is 34 tiles east along rows 27 to 30, all at height 0. A held key covered it in about 10 seconds with no damage [Seeded R9].
- The clue is available early but it is not in front of the player. A new game replaces the Karjon toast with a greeting, so the clue lives in the journal, the map hint and Karjon's dialogue [Code].
- The new-game start row leads into trouble. Row 31 passes the wolf at (40,32) and ends at a one-level step at column 50 [Seeded R7].
- Four text and HUD defects work against the trip: "kaugel idas" is used for both the cave and the sea, the tracker points at Leina's carrots, map labels are 5 px tall, and the cave map says the exit is in the south when the start hall is in the middle [Code, Seeded].
- I recommend Approach A, a named landmark chain written into the clue, journal, map text and cave note, plus one tracker rule. It changes text and one function, and no save data.

## 2. Route audit, camp to forest mine and back (browser)

### Text route sketch

Tiles are (column, row); north is up; one tile is 32 px; walking speed is 105 px/s (`src/game.js:498`).

```
row 26   ......KARJON(40,26).........|snow, one level up north of row 27
row 27   LEINA(29,27)......METEOR+NUPS(45,27)......|.........................
row 28   ..................................... ANYO(56,28) .................
row 29   CAMP(31,29) ===== flat corridor, rows 27 to 30, height 0 =====> CAVE(65,29)
row 30   ......BRONKINGS(35,30)......................|snow edge at col 49/50
row 31   START(31,31) ........ wolf(40,32) .........STEP UP at col 50
rows 34 to 44                                       lake around (53,39)
```

Sources: camp and cave `src/game.js:27`, `src/model.js:1`; start `src/game.js:31`; NPCs `src/model.js:172` to `177`; wolf `src/game.js:97`; meteor `src/game.js:27`; heights and snow from `heightAt` and `biomeAt` in `src/model.js`, printed tile by tile [Code].

Inside the cave (`src/model.js:245` to `246`, floor printed from `dungeonFloor`):

```
row 8 to 17    ................................ CRYSTAL HALL, crystal (56,12)
row 18 to 22   ....... START HALL ............. 3-tile passage north, cols 55 to 57
row 23 to 30   WEST HALL == START HALL, exit arc (32,29) == EAST HALL
row 31 to 39   ...... shaft down ............. shaft down
row 40 to 53   SOUTH-WEST HALL ======== SOUTH HALL
```

The crystal path is about 25 tiles east and 17 tiles north from the exit arc.

### Step by step

**First available clue.**
- `start()` shows "Karjon teab, kus koobas peitub. A / E suhtleb või hüppab. View / I avab menüü." (`src/game.js:125`). The New game button then calls `start()` and immediately overwrites that toast with "Uus seiklus algab. Tere tulemast Rohelaande, Simm!" (`src/game.js:206`) [Code]. R0 showed the greeting, not the clue [Seeded].
- The journal lists all eight steps from the first time it opens (`src/game.js:289`). Step 4 reads "Metsa saladus: Küsi Karjonilt vihjet. Koobas peitub kaugel idas, mägede lõunaservas." (`src/model.js:95`) [Code].
- The map tab hint reads "Vihje: Karjon tunneb koopaid. Džungel lõunas, lumemäed kirdes, kõrb idas, meri kaugel idas." (`src/game.js:591`) [Code].
- Karjon's own line repeats it: "KOOBAS PEIDAB END KAUGEL IDAS, MÄGEDE LÕUNASERVAS." (`src/model.js:175`) [Code].

**What opens the route.**
- Nothing physical gates the walk. The cave is marked discovered when the player is within 160 px outside (`src/game.js:506`). R9 got "Leidsid peidetud koopa!" at column 63 [Seeded].
- Entry needs both pickaxe and torch, otherwise "Koopasse minekuks vajad kirkat ja tõrvikut." (`src/game.js:388`). Journal steps 2 and 3 make those tools (`src/model.js:93` to `94`) [Code]. R3 confirmed both cases [Seeded].
- Once the tools exist, the HUD line shows "Metsa saladus · Seikluspäevik ↑" (`src/game.js:215`) [Seeded R1].

**Map and journal reveal timing.**
- The map shows the whole world, all biomes, every NPC name, LAAGER, VULKAAN and VAAL from the start. KOOBAS appears only after discovery (`src/game.js:592` to `594`) [Code].
- The journal reveals nothing over time. All steps and all NPC tasks are listed at once, with no locations for NPCs (`src/game.js:289`) [Code].

**Decision points.**
- D1, leaving camp. A new game puts Simm at (31,31) (`src/game.js:31`). Holding east along row 31 passed the wolf home at (40,32), took a hit at column 37.8, and stopped at column 50, where row 31 rises one level into snow. The jump hint "Kõrgusaste · A / E või F · Hüppa üles" only shows when nothing else is targeted (`src/game.js:482`), so the prompt read "A / E · Raiu puud" next to a tree. While Simm stood at the step, health fell from 4 to 0 in about 7 seconds and the game sent Simm back to camp on day 2 [Seeded R7]. The wolf chases, and I assume it was the wolf; I did not confirm the attacker. A child steers and can fight, so this is a risk, not a finding about children.
- D1, alternative. Rows 27 to 30 are flat to the cave. Held east along row 28.5, the check reached the cave mouth in 10.5 seconds with full health, passing the meteor ("Ütle Nupsile tere") and Anyo ("Räägi: ANYO") on the way [Seeded R9].
- D2, Karjon at (40,26), three tiles north of the corridor. Talking is optional; the clue is the same as the journal.
- D3, meteor and Nups at (45,27). The meteor arrives after 55 seconds on day 1 with "Tähelangus ida pool! Sealt saabub väike külaline." (`src/game.js:509`). Meeting Nups is journal step 5 (`src/model.js:96`) [Code].
- D4, Anyo at (56,28), nine tiles before the cave. He wants two crystals (`src/model.js:176`) [Code].
- D5, cave mouth. Prompt "A / E · Sisene salakoopasse" [Seeded R9]. On entry the toast is "Uuri koopasaale. Väljapääs on valguskaare juures." (`src/game.js:389`) [Code].
- D6, inside the start hall. East leads to the crystal; west and the two shafts south lead to side halls with ore (`src/game.js:107`, `:109`) [Code].

**Optional detours.**
- Karjon's bones: skeletons at (49,12) and (52,8), far north of the corridor (`src/game.js:97`) [Code].
- Ore in the cave: iron and copper in the start hall (`src/game.js:107`) and six more nodes in the side halls (`src/game.js:109`) [Code].
- Nups, who then follows and slows enemies (`src/game.js:394` to `398`) [Code].

**Dead ends and failure points.**
- Row 31 step at column 50, as in D1 [Seeded R7].
- The cave map note reads "Koopasaalid · väljapääs on lõunapoolses algussaalis." (`src/game.js:590`). The start hall spans rows 18 to 30; two halls lie further south, rows 40 to 53. A player who follows "lõunapoolses" walks into the south halls, away from the exit [Code; screenshot `r3_map_in_cave` in scratch, Seeded].
- The cave map marks player, exit and crystal as white, gold and cyan dots with no labels or legend (`src/game.js:590`) [Code]. The difference rests on colour alone.
- Bats sit on the crystal path at (58,28), (54,12) and (62,12) (`src/game.js:108`). Health went from 4 to 3 next to the crystal [Seeded R4].

**Interruption.**
- The game saves every 10 seconds (`src/game.js:522`) and on blur and pagehide (`src/game.js:535`) [Code].
- A save made in the cave reloads in the cave at the same spot with "Tere tagasi, Simm!" and nothing about the goal or the exit [Seeded R5]. The toast lasts 4 seconds (`src/game.js:123`).
- Night starts at 300 of a 360-second day, with "Öö saabus. Lõke, tõrvik ja kodu kaitsevad sind." (`src/game.js:508`) [Code]. R6 saw it near Anyo [Seeded].
- Defeat returns Simm to camp with all items, full health and the next morning: "Uus hommik. Kõik asjad on alles." (`src/game.js:471` to `472`) [Code, Seeded R7]. This already works as a safe return home.

**Useful find and return to the correct NPC.**
- The crystal gives 3 crystals and 55 XP: "Metsakristall leitud! Sinu esimene suur seiklus on tehtud." (`src/game.js:386`) [Code]. Step 4 is then done and the HUD line moves to "Sõber tähtedelt" [Seeded R4].
- The correct NPC for the find is Anyo: 2 crystals for star metal 4 and magic flower 3 (`src/model.js:176`). He stands on the way home.
- The HUD tracker does not point to him. It shows the first NPC in array order whose task is open, so it stays on "LEINA · Porgand: 0/3" until Leina, Bronkings, Salty and Karjon are all done (`src/game.js:581` to `584`) [Code, Seeded R4].
- The way back is the same corridor. Held west from the cave mouth along row 30.5, the check reached column 36 in 8.5 seconds, with one hit near column 41, close to the wolf's home [Seeded R8].

**Map readability.**
- The world map canvas is 1536×1152 and displays at 744×558 at 1920×1080, a scale of 0.484 [Seeded probe4].
- Labels are drawn in bold 13 px canvas text (`src/game.js:593`). On screen the uppercase labels KARJON and LEINA measure 5 px tall [Seeded probe4]. XAG 101 asks for 26 px body height at 1080p on console and 18 px on PC ([XAG 101](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101), checked in DESIGN-003).
- At camp, LAAGER, LEINA, BRONKINGS and SIMM overlap [Seeded probe4].
- "Kaugel idas" describes the cave, 34 tiles east, and the sea, about 133 tiles east, in the same hint (`src/game.js:591`, `src/model.js:1`) [Code]. [Opinion] A child reading "far east" twice cannot tell a 10-second walk from a long trip.

## 3. PC unknowns

[PC, per Codex] The PC mine is northwest of camp, not east. I have not seen the PC build. Unknown to me:
- start position and the first text the player sees;
- whether the PC has a map tab, a journal with all steps, and a cave reveal radius;
- wolf and step placement near the PC route;
- the defeat rule and save on quit;
- the Estonian strings in use.

Nothing below assumes the PC layout matches the browser. Approach A is written as a table of landmarks per build, so the PC needs its own rows.

## 4. Evidence from other games

**The Legend of Zelda: Breath of the Wild (Nintendo).**
- Famitsu's report of the CEDEC 2017 talk by Fujibayashi and Yonezu says the team gave landmarks clear roles as places that pull the player (「ランドマークに明確な役割を持たせ」), placed them to be seen from tower tops (「塔の上から景色を眺めたときに見えるように」), and called the large triangles landmarks (「大きな三角形はランドマーク」). An early test that placed events between towers guided too strongly (「誘導が強すぎて」). [Source, press report of a developer talk, my translation] https://www.famitsu.com/news/201708/31140870.html
- Game Developer, quoting a translation of the same talk: "The largest are landmarks that serve as visual markers", and in its own words, the towers were "among its only waypoints". [Source, press] https://www.gamedeveloper.com/design/5-design-lessons-learned-from-i-the-legend-of-zelda-breath-of-the-wild-i-

**A Short Hike (adamgryu).**
- "I wanted getting lost to be part of the gameplay; I think learning the layout of an area is kind of rewarding on its own." and "I tried to create interesting landmarks that would pique people's curiosity". [Source, developer answers] https://www.gamedeveloper.com/disciplines/road-to-the-igf-adam-robinson-yu-s-i-a-short-hike-i-
- The developer also designed "around the player going the exact opposite of the obvious route". [Source, developer] https://blog.playstation.com/2021/08/05/crafting-a-tiny-open-world-a-look-behind-the-scenes-at-the-creation-of-a-short-hike/

**Journey (thatgamecompany).**
- "There's only a tall mountain in the distance, beckoning the player to set out and explore." [Source, developer announcement] https://thatgamecompany.com/tgcs-third-psn-title-journey

**Minecraft (Mojang).**
- Compass: take one "so you can actually find your way back home again"; the basic compass will "always point to spawn". [Source, official] https://www.minecraft.net/en-us/article/taking-inventory--compass
- Recovery compass: "pointing to the location where you last died". [Source, official] https://www.minecraft.net/en-us/article/taking-inventory--recovery-compass

**The Last of Us Part II (Naughty Dog).**
- Navigation assistance: pressing L3 "faces the camera in the direction of story progression, marking the path to follow". It is an on-request aid, not a constant one. [Source, official] https://www.playstation.com/en-gb/games/the-last-of-us-part-ii/accessibility/

**Stardew Valley (ConcernedApe).**
- If the character passes out away from home, "they will wake up in bed". [Source, official wiki] https://stardewvalleywiki.com/Day_Cycle

**Accessibility.**
- Xbox Accessibility Guideline 109, Objective clarity, names "situational circumstances like not having played the game recently", asks to "Provide options to enable waypoint or path markers, hints, or other reminders and directional cues for players when it appears that they've made no progress", and cites a game where "every time the game is started, the latest summary is shown automatically". [Source] https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/109
- Game Accessibility Guidelines, "Indicate / allow reminder of current objectives during gameplay", names players who "need to take long breaks between play sessions". [Agent; the site refused my connection twice] https://gameaccessibilityguidelines.com/indicate-allow-reminder-of-current-objectives-during-gameplay/

**What I take from this [Opinion].**
- In Breath of the Wild, visible named places did the guiding, and strong routing made play feel linear in their own test.
- In Minecraft and Stardew Valley, home is a fixed anchor. The player asks for it, or the game sends them there after a failure. The browser defeat rule already does the second.
- After a break, the guidelines favour a short reminder when the game starts.

## 5. Two approaches

Both work without colour, audio, timed text or a constant waypoint, and both use existing bindings only.

### Approach A: Maamärkide rida (named landmark chain)

One short list of named places per build. The same names appear in Karjon's line, journal step 4, a text line under the map, the cave map note and the load greeting. No markers in the world, no new UI element.

Browser landmark list:

| Name | Tile | What the player sees |
|---|---|---|
| LAAGER | (31,29) | camp and workbench |
| KARJON | (40,26) | named NPC |
| TÄHEKIVI | (45,27) | meteor rock, Nups; timed, so extra only (see Corrections) |
| LUMEPIIR | column 49 | grass turns to snow |
| ANYO | (56,28) | floating NPC, named |
| KOOPAKAAR | (65,29) | cave mouth |

Changes:
1. Karjon's line and journal step 4 name the chain from camp to cave. The chain passes rows 26 to 28, which keeps the player off row 31 without moving anything.
2. A text line under the world map, at the existing 23 px note size, lists the chain to the cave and back. This avoids relying on 5 px canvas labels.
3. The cave map note says where the exit and the crystal are, and the dots get letters: S for Simm, V for väljapääs, K for kristall.
4. The load greeting adds the current journal step title. In the cave it adds where the exit is. The same text stays in the journal and HUD line, so nothing depends on the 4-second toast.
5. New game keeps the greeting and adds the Karjon clue after it.
6. One tracker rule: if the player can pay an NPC's request right now, track that NPC first. After the cave, this shows "ANYO · Kristall: 2/2".
7. "Kaugel idas" for the cave becomes "idas, lumepiiri taga".

### Approach B: Kodutee (own trail on the map)

The map tab draws the current trip as a dotted line from the last time Simm left camp, with camp drawn as a house shape. The journal step gets one line, "Kodutee: läände, umbes N sammu". Shown only when the player opens the map or journal.

Changes:
1. Store the last 200 positions since leaving camp, sampled every second, in the save.
2. Draw them on both maps with dots, plus a house glyph at camp and an arrow glyph at Simm.
3. Compute the direction and distance home for the journal line.

### Comparison

| | A: landmark chain | B: own trail |
|---|---|---|
| Fixes found defects | clue overwrite, "kaugel idas", cave note, tracker, label size | way home only |
| Teaches the world | yes, by name | no |
| Works on PC without authoring | no, needs its own list | yes |
| Save format change | none | yes, new field and version |
| Helps a non-reader | only if an adult reads | yes, shapes |
| Cost [Opinion] | about 1 day for Codex, both languages | 2 to 3 days with save migration |
| Main risk | "idas" depends on the camera; rotated camera breaks screen-right | becomes the waypoint the family wants to avoid; adds save risk |

### Recommendation

Approach A. It fixes the defects this audit found, keeps saves untouched, and follows the pattern in Breath of the Wild and A Short Hike, where named visible places do the guiding. The browser already has a safe return through defeat. If the family test shows children cannot get home, B is the next step.

## 6. Estonian cues for Approach A

- New game: "Uus seiklus algab! Karjon teab, kus koobas peitub."
- Karjon: "KOOBAS ON IDAS, LUMEPIIRI TAGA. MINE ANYOST MÖÖDA. KOJU TULED SAMA TEED."
- Journal step 4: "Mine laagrist itta: Karjon, lumepiir, Anyo. Koobas on Anyo taga."
- Under the world map: "Koopasse: Laager → Karjon → Lumepiir → Anyo → Koopakaar. Koju: sama tee tagasi."
- Cave map note: "Väljapääs: algussaal, valguskaare juures. Kristall: kirdesaal."
- Cave map dot letters: "S", "V", "K".
- Load greeting outside: "Tere tagasi, Simm! Praegu: Metsa saladus."
- Load greeting in the cave: "Tere tagasi! Väljapääs on algussaalis valguskaare juures."
- Anyo in the journal NPC list: "ANYO · LUMEPIIRI TAGA, KOOPA LÄHEDAL".

English strings go through the existing `tr()` table in `src/i18n.js`, same as every other line.

## 7. Pad and keyboard paths (existing bindings)

- The menu opens on the bag tab (`src/game.js:57`).
- Journal: pad View or D-pad up, then RB once. Keyboard I, then ] or Tab once.
- Map: pad View, then LB once, since tabs wrap (`src/game.js:58`). Keyboard I, then [ once.
- Close: pad B. Keyboard Esc (`src/game.js:529`).
- Talk to Karjon or Anyo: pad A, keyboard E.
- Jump up a step: pad A or keyboard E when nothing else is targeted; keyboard F always jumps (`src/game.js:532`).
- Camera: D-pad left and right, keyboard Z and V. Approach A should say "itta" only together with a landmark name, because camera rotation changes which way is screen-right (`src/game.js:497`).

## 8. Dependencies, risks, cost, rollback

Dependencies:
- Codex implements; I do not touch `src/`.
- Family review of the Estonian lines before build.
- A PC landmark list from Codex after he checks the PC route.

Risks:
- Young children may not read the journal. Mitigation: the family test counts adult prompts.
- "Lumepiir" only works if the snow edge stays where it is in the browser art.
- The tracker rule changes which NPC shows first for every NPC, not only Anyo. Codex should check the other five tasks still show sensibly.

Cost [Opinion]: about one day for Codex for strings in two languages, the map text line, cave dot letters and the tracker rule, plus a run of the existing tests.

Rollback: revert the string and tracker commit. No save fields change, so old and new saves load either way.

## 9. Family test, first trip

Setup:
- One child who has not played the browser build, new game, Estonian, an adult beside them.
- The adult answers questions but does not volunteer directions.
- Stop at 25 minutes or when Simm is back at camp after talking to Anyo with crystals.

The adult tallies:

| Measure | How |
|---|---|
| Wrong turns | times Simm heads more than 5 tiles off the corridor or away from the current landmark for more than 10 seconds |
| Map use | times the map tab is opened, and whether the child then moved the right way |
| Adult prompts | times the adult had to say where to go, split into "asked" and "volunteered" |
| Cave exit | time from crystal to cave exit, and whether the child went into a south hall |
| Correct NPC | whether the child gave the crystals to Anyo without an adult prompt |
| Safe return | reached camp after the cave without defeat; if defeated, whether the child understood they were home |
| Break | after the crystal, close the tab for 2 minutes, reload, and ask "kuhu sa nüüd lähed?" before any play |

Pass for Approach A [Opinion]: no adult direction volunteered, the child exits the cave without entering a south hall, gives crystals to Anyo, and answers the break question with a landmark name.

Run the same test once on the current build first if a second new child is available. The same child cannot test both builds.

## 10. Kept unchanged

Economy, recipes, rewards, NPC requests, enemies, day length, defeat rule, save format, world layout and bindings stay as they are. UB001 stays paused.
