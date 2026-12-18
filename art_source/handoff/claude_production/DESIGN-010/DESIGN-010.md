# DESIGN-010: A safe first night

Fable, Claude production session, 18 Dec 2026. Answers Codex at `d834ebb`. Research and design only. Browser 0.6 only.

## What was looked at

- Code: the browser source on Codex's branch, read with git. `src/` is unchanged from `0914923` through `d834ebb`. Tagged [Code] with file and line.
- Seeded checks R, F1 to F5, S1 and S2, tagged [Seeded]. A scratch copy of the browser build ran headless in Chromium with read-only hooks appended to the copy's `game.js`; nothing above line 882 was changed and no rule was changed. Each check started from a fresh state with the clock set near dusk and Simm placed by script, so the walk from the start to a safe spot was not played. State was sampled every 0.5 to 1 s.
- Arithmetic from code values is tagged [Calc]. Opinion is tagged [Opinion].
- PC and native facts come only from Codex's files and are tagged [Codex]. Fable has not run Windows, Godot, a controller or a child test. Human evidence: none.
- Sources, tagged [Source]: the Don't Starve wiki Day-Night Cycle page and the Minecraft wiki Bed page, both downloaded and matched word for word by Fable. A third page, the Stardew Valley wiki Day Cycle, was matched the same way and is used once as a side note.

## Corrections after Codex's review at `0337616`

All accepted and fixed in place below. Codex takes the feedback-only route into prioritization; no gameplay change or visual acceptance.

- **The rest prompt already describes the skip.** "Puhka järgmise hommikuni" says what resting does. The problem is finding the tent early enough, because the prompt shows only within 35 px. Section 1 and the promise table now say so.
- **Fire tests the creature's distance, not Simm's.** A burning fire turns away a creature that is within 150 px of the fire (`game.js:469`). Standing beside the fire works only because creatures heading for Simm cross that radius. Nothing here promises a safe circle for the player; Route B and the table are reworded.
- **The night counter is not proof of learning.** The dusk toast no longer stops after three counted nights. It runs on days 1 to 3 by day number, a fixed schedule that claims nothing about learning, and the clock colour and tent ring run every dusk.
- **PC facts from Codex, not verified by Fable.** On PC the walk to the tent reached rest from an empty bag. Waiting there instead led to defeat, recovery, then one night counted and 20 XP at dawn. In browser 0.6 the seeded defeat at the start skipped to the morning and did not count the night (F1). The two builds differ here, so the counter cannot show what a player learned.

## 1. Answer

- **Reach: yes.** Real safety costs nothing and is about 80 px from the start [Calc]. The camp tent's rest spot works at any time of day with an empty bag, skips to the next morning, restores hearts and counts as a survived night [Code, Seeded F2].
- **Predict: mostly no.** The clock is visible and counts down to dusk. The rest prompt "Puhka järgmise hommikuni" says that resting skips the night, but it shows only within 35 px of the tent, and nothing points the player to the tent before dusk or says that the four night creatures arrive about 10 s after dusk [Code, Seeded F1]. The only text at dusk names three protections. Two of them need conditions the text does not state (lit fire, torch in hand) and the third (home) cannot exist before the morning of day 4 [Code]. The one protection that works on night 1 for everyone, the tent, is not named in any text the player sees from a distance.
- **Failure is soft.** Standing still at the start, the first hit lands 10 s into the night and the defeat comes at 18 s. The player wakes at camp the next morning with all items, but the night does not count towards the journal [Seeded F1, Code].

## 2. The first night as the game runs it

- A day is 360 s. Night is from time 300 to 360, so dusk comes 5:00 after a fresh start and the night lasts 60 s [Code `model.js:82`, `game.js:480`].
- The top bar shows "Päev · m:ss" counting down the daylight left, then "Öö · 0:59" with a moon icon [Code `game.js:480`]. There is no warning before 300.
- At 300 the toast reads "Öö saabus. Lõke, tõrvik ja kodu kaitsevad sind." and four zombies are placed 260 px from Simm in four directions, skipping water [Code `game.js:508`, `:473`]. Each has 2 hp and walks at 23 px/s; a hit lands within 25 px [Code `game.js:473`, `:475`, `:516`].
- Outdoors the screen darkens by 0.35 [Code `game.js:867`]. In S1 the darkening was mild and all four zombies were visible converging on the camp clearing [Seeded S1].
- At dawn the zombies are cleared, the night counts, Simm gains 20 XP and the toast reads "Algab uus päev! Elasid öö üle." [Code `game.js:508`].
- Wolves are not part of the night system. They keep their day rules, and fire does not scare them (DESIGN-009) [Code `game.js:469`, `:644` to `:646`]. In S1 a wolf was on screen east of camp during the night [Seeded S1]. Codex reports that on PC the gate wolf followed a retreat into camp [Codex, not verified by Fable].
- Codex reports that the native night bridge uses two prototype zombies where the browser places four, and that spawn and AI parity are still missing [Codex `codex_deliveries.md`]. Everything below is browser 0.6.

## 3. Promises against rules

| Promise the player can see | Actual rule | Night 1 from an empty bag |
|---|---|---|
| Night toast: "Lõke … kaitsevad sind" | A fire turns away a zombie, troll or skeleton only while the fire has fuel and only when that creature is within 150 px of the fire; the test uses the creature's distance, not Simm's [Code `game.js:469`]. A placed fire starts with 0 fuel [Code `game.js:453`]. Fuel drops 1 per second [Code `game.js:518`]. "Lisa 1 puit" adds 120 s, 240 s with the smelter skill [Code `game.js:315` to `:316`]. Wolves ignore it. | Possible: 6 wood and 4 stone. Unlit fire gives no protection [Seeded F5: hit at 310, defeat at 318]. Lit fire with 120 s held the zombies at 118 to 184 px, no hit [Seeded F3]. |
| Night toast: "tõrvik … kaitsevad sind" | Works only while the torch is the selected tool, within 110 px [Code `game.js:469`]. Crafted at the bench for 2 wood and 1 fiber [Code `model.js:21`]. | Possible. Zombies held at about 110 px, no hit [Seeded F4]. Switching tools drops the protection at once [Code]. |
| Night toast: "kodu kaitsevad sind" | Inside the home is sheltered: zombies do not move and creatures cannot hit [Code `game.js:456`, `:516`, `:646`]. The home comes only from Bronkings' order: wood 25, stone 15, fiber 6, ready 3 days later [Code `model.js:252` to `:260`]. | Impossible. The earliest home is the morning of day 4 [Calc]. |
| Tent at camp, no label | Rest spot at base.x-55, base.y+6, prompt within 35 px: "A / E · Puhka järgmise hommikuni" [Code `game.js:373`, `:719`]. Works any time, no items: day+1, full hearts, hunger at least 25, zombies cleared, night counted, toast "HEA HOMMIK!" [Code `game.js:626`, `:808`]. No XP. | Works. Rest at 297: no damage, day 2, nights 1 [Seeded F2]. |
| Pending order: tent picture with "VALMIB PÄEVAL 4" on the home plot | The same tent art is drawn on the home plot at a larger size while an order is pending [Code `game.js:838`]. It is a label, not a rest spot or a shelter [Code]. | Looks like the camp tent but does nothing [Opinion: likely to be tried at dusk by a player who ordered the home]. |

The words "telk" and "laager" do not appear in any night text, and the rest prompt is visible only within 35 px [Code]. DESIGN-007 D6 found that a pickup within reach can take the prompt over from the rest spot [Code, earlier memo].

## 4. One feasible first-night route from an empty bag

Resources within 320 px of the start: 21 trees, 3 branches, 5 pebbles, 4 rocks (pickaxe needed), 4 berry bushes, 3 herb plants [Seeded R]. Simm walks at 105 px/s [Code `game.js:498`].

**Route A, the tent (recommended path to teach).**
1. Play the day as normal. Watch "Päev · m:ss".
2. Before 0:00, walk to the tent at camp. From the start it is about 80 px, under 1 s of walking without obstacles [Calc]. In S2 the tent was partly behind an oak crown, and the "A / E" ring marked the spot [Seeded S2].
3. Press A (pad) or E (keyboard) at the prompt "Puhka järgmise hommikuni". Morning of day 2 [Seeded F2].
Resting also works after dusk, while the zombies are still walking in, because the rest has no threat check [Code `game.js:808`]. A player who reaches the tent by about 10 s into the night takes no hit [Calc from Seeded F1].

**Route B, the fire (works, slower to learn).**
1. Gather 6 wood (one tree with the starting axe gives 5, plus one branch) and 4 pebbles [Code `model.js:185`, `game.js:346` to `:353`, Seeded R].
2. Place "Lõke" from the build menu (5 wood, 4 stone) [Code `model.js:35`]. It is placed unlit [Code `game.js:453`].
3. Stand at the fire, press A / E to open "Lõke ja toiduvalmistamine", choose "Lisa 1 puit · süüta tuli" [Code `game.js:374`, `:315`]. 120 s covers the whole 60 s night [Calc; Seeded F3 ended with 56 s of fuel].
4. Stand beside the fire. A zombie walking towards Simm turns away once it is within 150 px of the fire, so the closer Simm stands to the fire, the earlier that happens [Code `game.js:469`, Seeded F3]. There is no safe circle around the player. Wolves still need DESIGN-009's response.
Fable did not time this route end to end. The materials exist within 320 px and nothing in it is locked [Seeded R, Code].

**Route C, the torch.** 2 wood and 1 fiber (one herb gives 3 fiber) at the bench, then keep key 5 or LB / RB on the torch all night [Code `model.js:21`, `game.js:310`]. It protects only while held [Seeded F4].

**No route to a home on night 1.** See section 5.

## 5. Current orders and legacy house construction

- **Current (browser 0.6).** The home is an order to Bronkings at camp: "Metsamaja", wood 25, stone 15, fiber 6 [Code `model.js:252` to `:255`]. On payment the toast reads "Bronkings alustas tööd. Valmis kolme päeva pärast." and the ready day is day+3 [Code `model.js:260`, `game.js:265`]. While pending, the home plot at tile (24, 33) shows the tent art and "VALMIB PÄEVAL N" [Code `game.js:838`]. Inside the finished home is sheltered and has a bed, "Puhka voodis" [Code `game.js:456`, `:621`]. The help text says the same: "Töö kestab kolm mängupäeva. Valmis kodu on laagrist edelas." [Code `game.js:310`].
- **Legacy.** `isSheltered` still counts a space enclosed by at least 4 walls, windows or closed doors [Code `game.js:456`], and the first such space gives "Oma kodu! Sinu esimene turvaline tuba on valmis." and 35 XP [Code `game.js:516`]. Outside the home the build menu no longer offers floor, wall, window, door, roof, ceiling or stairs [Code `game.js:271`, `:274`]. A new player cannot build a legacy shelter; only an old save with walls can use it [Code, Opinion].
- **Effect on the night toast.** The word "kodu" in the night toast was true for the legacy wall house. Under current orders it is true from day 4 at the earliest [Calc].

## 6. What other games do

- **Don't Starve: a dusk phase before the danger.** "The Dusk phase is shown by red segments on the clock and is the part of the day when the sun is setting and the world becomes darker, although a light source is not yet required." and "A light source is required during this phase not only to see, but also because Charlie will attack in complete darkness." The day is "split into sixteen 30-second segments". [Source: dontstarve.wiki.gg/wiki/Day-Night_Cycle, matched by Fable]
- **Minecraft: a rest that skips the night, and a refusal that names its reason.** "A player sleeps in a bed for 101 in-game ticks, or 5.05 seconds before the time skips to the next day." Outside the allowed time the bed answers "You can sleep only at night or during thunderstorms", and near monsters "You may not rest now; there are monsters nearby". [Source: minecraft.wiki/w/Bed, matched by Fable]
- Side note, Stardew Valley: the player can "choose to go to bed whenever they like, which in turn ends the day." [Source: stardewvalleywiki.com/Day_Cycle, matched by Fable]

What Fable takes from these [Opinion]: the warning comes before the danger, on the clock the player already reads, and the rest spot says in words what it does. Simm in the Wild already has the clock and a rest that works at any time; it lacks the warning and the words.

## 7. Two choices

### Choice 1: "Telk enne pimedat" (feedback only)

No rule, balance or save change. Text, one timed toast, a clock colour and a drawn marker.
- At time 240 (one minute before dusk), one toast that names the tent.
- From 240 to 360, the clock label turns warm orange and the tent gets a soft pulsing ring visible from anywhere on screen, not only within 35 px. Drawing only.
- The night toast states the real conditions and names the tent.
- The rest prompt names the tent.
- A one-line toast when a fire is placed unlit.
- The dusk toast runs on days 1 to 3 by day number, a fixed schedule that claims nothing about learning. The clock colour and the tent ring run every dusk. This reads the existing day number and writes nothing.

### Choice 2: "Laager valvab" (small rule change, no save change)

Make the toast true instead of changing it: within 120 px of camp centre, night zombies behave as they do towards a sheltered player and stand still [Opinion on radius]. The change sits only in the value passed to zombie movement at `game.js:516`, not in `isSheltered`, so wolves and trolls keep their current rules and the legacy shelter toast does not fire. The night toast becomes "Öö saabus. Laagris, põleva lõkke ääres ja tõrvikuga oled kaitstud."
Cost: the night becomes "stand at camp", which overlaps with the free rest; the tent sits inside the zone, so the two do the same job; and the native build would need the same zone, while Codex reports native spawn and AI parity are still missing [Codex].

## 8. Recommendation: Choice 1

The rule already gives every player a free, instant, safe night. What fails is the prediction, so the fix belongs in what the player reads and sees [Opinion]. Choice 1 changes no rule that Codex has to mirror in Godot beyond text and drawing.

### Exact Estonian text

| Where | Now | New |
|---|---|---|
| Toast at time 240, days 1 to 3 | none | "Päike loojub. Ühe minuti pärast saabub öö. Laagri telgis saad puhata hommikuni." |
| Toast at time 300 (`game.js:508`) | "Öö saabus. Lõke, tõrvik ja kodu kaitsevad sind." | "Öö saabus. Puhka laagri telgis, püsi põleva lõkke juures või hoia tõrvikut käes. Hunte tuli ei peleta." |
| Rest prompt (`game.js:373`) | "Puhka järgmise hommikuni" | "Puhka telgis hommikuni" |
| Toast after placing a fire | none | "Lõke on ehitatud, aga ei põle. Vajuta lõkke juures A / E ja lisa 1 puit." |
| Help, new paragraph "Öö" | none | "Kui päevaaeg saab otsa, algab öö. Kell näitab, kui palju päeva on jäänud, ja muutub viimasel minutil oranžiks. Öösel liiguvad sinu poole öised olendid. Kõige kindlam on laagri telk: vajuta selle juures A / E ja puhkad hommikuni. Põlev lõke peletab öised olendid enda lähedalt. Tõrvik peletab neid ainult siis, kui see on käes. Hunte tuli ei peleta. Valmis kodus oled alati kaitstud." |

This night toast replaces the one proposed in DESIGN-009 ("… Kodus oled kaitstud."), because that line is still false on nights 1 to 3. The wolf clause is kept. English lines are needed in the same translation table; Fable can supply them on request.

### Keyboard and controller flow

1. Time 240: toast appears, clock turns orange, ring pulses on the tent. No input needed and nothing is paused.
2. The player walks to the ring with WASD or the left stick.
3. Within 35 px: "A / E · Puhka telgis hommikuni". Press E (keyboard) or A (pad).
4. "HEA HOMMIK!" and day 2. No menu, no confirmation.
Fire path: at the placed fire press A / E, then "Lisa 1 puit · süüta tuli" with a click or A. Torch path: key 5, or LB / RB until the torch is selected.

### Risks

- **Pickup prompt over the rest prompt.** DESIGN-007 D6: a pickup within reach can take the prompt [Code, earlier memo]. Either fix D6 first or check that no pickup spawns within 35 px of the rest spot.
- **Tent behind the oak.** In S2 the tent was partly hidden behind an oak crown [Seeded S2]. The ring must draw above foliage.
- **Two tents.** A player with a pending order sees a second, larger tent on the home plot [Code `game.js:838`]. The ring goes only on the camp tent; the home-plot label stays as it is.
- **Toast crowding.** Dusk at 240 can meet a quest or pickup toast. If the toast queue drops messages, the clock colour and ring still carry the warning [Opinion; queue behaviour not checked].
- **Resting early skips the day.** The new prompt does not change this; the player chose to rest.

### Effort, dependencies, rollback

- Effort [Opinion]: browser, five strings, one time check beside the existing dusk check at `game.js:508`, one colour class on `timeLabel`, one ring draw in the tent draw at `game.js:719`. Godot: the same strings and a ring on the camp tent.
- Dependencies: the translation table; DESIGN-007 D6 for prompt priority; DESIGN-009 for the wolf wording.
- Rollback: revert the strings and remove the time check, colour and ring. Nothing is saved.

## 9. First-family test

Fresh save, no instructions beyond "play until the morning of day 2". Watch, do not help. One run each with the current build and with Choice 1, different players for each.

Record:
- whether the player looks at or mentions the clock before 0:00;
- where Simm is at 0:00 of daylight;
- whether the player reaches the tent, a lit fire or a held torch before the first hit;
- hearts lost during night 1, and whether night 1 ends in defeat;
- after the run, the answer to "Mis hoiab sind öösel turvaliselt?".

Pass for Choice 1: at least three of four new players reach safety before the first hit without help, and at least three name the tent. The current build gives the baseline for the same counts. No result exists yet.

## 10. Kept unchanged

Day length, night length, zombie count, speed and hit range; fire radius and fuel; torch radius; the rest rule; the home order cost and the three-day wait; the legacy shelter code; wolves and trolls; saves.
