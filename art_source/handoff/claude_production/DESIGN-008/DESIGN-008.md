# DESIGN-008: Finding and understanding Nups

Ticket: DESIGN-008, dispatched by Codex at `1e5f6e8`.
Author: Fable (Claude production session), 18 Dec 2026.
Scope: research and design only. No art, code, executable files, spending or uploads. UB001 stays paused. No game changes.

The question: can a child discover Nups, deliberately choose following or nest work, and find Nups again after a trip?

## Corrections after Codex's review at `ccd92c5`

- Codex keeps the contextual feedback and the nest placement explanation.
- Discovery by a child is untested. The summary now says the cues exist, not that discovery works.
- The far-press warning used 300 px, which misses N4 at 266 px, already beyond the 95 px call distance. It now applies to any following Nups farther than 95 px.
- Nups's berry drop takes Simm's scene, not Nups's: `addOrDrop` records `inCave` and `caveKind` from Simm, with Nups's outdoor coordinates (`game.js:345`, `:476`). With Simm in a cave and a full bag, the berries land in the cave at the nest's coordinates [Code]. N5d had Simm outside, so they fell by the nest. The delivery line no longer promises "by the nest"; it says the berries were left behind, and DESIGN-007's per-stack marker shows where.
- No marker on a cave entrance while the cave is unknown. A Nups waiting in a cave gets no map marker; the HUD line says "Nups: ootab koopas". The cave map dot is left out until Nups's cave kind is saved.
- Teleporting a follower does not help retrieve a waiting Nups. Choice 2 is no longer named as the next step if Save C fails.
- PC facts from Codex's review, unverified by me:
  - on the empty-bag walk, two A prompts appeared together beside the meteor, and the rock won at 1.053 m from Nups; a closer greeting gave six star metal and level two;
  - PC already captions wait and follow;
  - in a full-bag fixture the greeting survived but the star metal dropped;
  - loose berries and bag deliveries printed the same message.
  So the lost B / T explanation in N2 is a browser finding; on PC the risk at the meteor is the competing rock prompt.

## What was looked at and what was not

Looked at directly:
- Browser 0.6 source at `1e5f6e8`. `src/` is unchanged from `0914923` through `1e5f6e8`, so the line numbers below hold for Codex's tip.
- Seeded checks N1 to N6 in headless Chromium on Linux at 1920×1080, Estonian. Each check writes a save into localStorage before load, then waits, presses keys or holds a direction. These are seeded checks, not play.
- DESIGN-002, DESIGN-005, DESIGN-006 and DESIGN-007, linked where they apply.
- Source pages fetched by me, with each quote matched in the page text.

Not looked at:
- Human play. No child or adult has played these situations for this memo.
- PC. Codex's review at `1e5f6e8` gives no PC facts about Nups, so this memo makes no PC claims.
- A real gamepad, native Windows, touch screens and sound.
- A boat trip and a house visit with Nups. Both are read from code only.

Tags: [Code] source line read; [Seeded] seeded browser check; [Calc] my calculation from game code; [Source] external page; [Opinion] my judgment.

## 1. Summary

Answer, browser 0.6: a child can find Nups and say hello, but the choice between following and nest work is not deliberate, and finding a waiting Nups again depends on the child's memory.

- **Discovery is cued; no child has tried it.** At 55 s on day 1 the toast says "Tähelangus ida pool! Sealt saabub väike külaline." and a streak falls for 1.5 s. In N1, Nups was on screen from camp, at the right edge beside the HUD buttons, with no name label [Code, Seeded N1].
- **The journal does not point to Nups yet.** "Sõber tähtedelt" is step 5, after "Metsa saladus", so the HUD line keeps showing the crystal until the crystal is found [Code, Seeded N1].
- **Meeting is one press.** It gives 35 XP and 6 Tähemetall, and the toast explains B / T. That toast is the only explanation: the help panel has no Nups section. With a full bag, the toast is replaced by the drop message, the 6 Tähemetall lie on the ground, and the B / T explanation is never shown [Code, Seeded N2].
- **The state is hidden.** Following, waiting and working look the same. The only signal is the toast at the moment of the press [Code].
- **Nest work is never explained.** Nups works only while waiting within 120 px of a "Tulnuka pesa". Its berries go straight into Simm's bag wherever Simm is, with the toast "Nups tõi baasi marju!" [Code, Seeded N5c].
- **Finding Nups again relies on memory.** No map shows Nups. A far-away Nups that was following is told "Nups ootab siin." [Seeded N4]. A Nups waiting in the forest cave can be called from the volcano cave [Seeded N6].
- **High-impact failure:** Nups's state and place are hidden, so the follow or work choice cannot be made on purpose, and a waiting Nups is found again only by memory.
- **Recommendation:** Choice 1, "Kus Nups on?" (where is Nups?): a Nups line on the HUD, a NUPS marker on the map, and four corrected messages. No save or balance change.

## 2. Audit of browser 0.6

### From the meteor to hello

| Step | What the player sees | Hidden or missing | Code |
|---|---|---|---|
| Arrival | at 55 s on day 1, or on any later day: toast "Tähelangus ida pool! Sealt saabub väike külaline." and a 1.5 s streak | the toast shows once | `game.js:509`, `:512`, `:863` |
| Where | the meteor rock at tile (45, 27) and Nups beside it, about 14 tiles east of camp | Nups has no name label; the NPCs have one | `game.js:27`, `:844` |
| Journal | "Metsa saladus" stays on the HUD line | "Sõber tähtedelt: Leia ida poolt meteoriit ja ütle Nupsile tere." is step 5, shown only after the crystal | `src/model.js:96` |
| Prompt | "A / E · Ütle Nupsile tere" within 55 px | | `game.js:375` |
| Hello | toast "Nups on sinu sõber! B / T käsib tal oodata või kaasa tulla." | shown only if the 6 Tähemetall fit in the bag | `game.js:391` |
| Reward | 6 Tähemetall and 35 XP, which is level 2 | | `game.js:391` |

- N1: from camp at 1920×1080 and 85 % zoom, the toast appeared at time 55. In the screenshot Nups stood at the right edge, under the zoom and sound buttons, beside the meteor rock [Seeded].
- DESIGN-004's run R9 passed the meteor on row 28.5 on the way to the cave with the prompt "Ütle Nupsile tere" [Seeded, DESIGN-004]. A child on that route meets Nups whether or not they read the toast.
- N2, full bag: E on "Ütle Nupsile tere" made Nups a friend and following. The toast said "Tähemetall jäi maha" and "seljakott on täis.", and the prompt became "A / E · Korja tähemetall (6)". The friendship toast with the B / T explanation did not appear then or 3.5 s later [Seeded].
- N2b, room in the bag: the friendship toast appeared and Tähemetall went to 6 [Seeded].
- Tähemetall is finite: 12 in the world against 4 for the beacon. Losing Nups's 6 is DESIGN-002's loss channel 1 (DESIGN-002, sections 4 and 5).

### Commands

B on the pad and T on the keyboard toggle Nups (`game.js:394` to `:398`, `:532`, `:568`).

| Nups now | Where | B / T does | Toast |
|---|---|---|---|
| following | anywhere, any distance | Nups waits where it is | "Nups ootab siin. Mine tema juurde ja vajuta B / T, et ta kaasa kutsuda." |
| waiting | same scene, within 95 px | Nups follows | "Nups tuleb sinuga kaasa ja aeglustab vastaseid." |
| waiting | farther, or another scene | nothing | "Nups ootab seal, kuhu ta jätsid. Kutsu teda lähedalt." |
| not met | | nothing | "Kõigepealt leia meteoriidiga saabunud Nups." |

- On the pad, B ends building first when build mode is on (`game.js:568`).
- The help panel has sections on movement, zoom, menus, tools, home, furnishing, the bag, the world and caves, and none on Nups (`game.js:309` to `:310`). A help line "Mujal juhib B / T Nupsi." exists only as a dictionary entry that no screen uses (`src/i18n.js:99`). The HUD control line "XBOX · VIEW KOTT · Y EHITA · RT TÖÖRIIST" does not mention B (`game.js:546`).
- So the meeting toast is the only place the game explains B / T, and N2 shows it is lost with a full bag [Code, Seeded].
- N4: Nups following 267 px away. The first T made Nups wait, with "Nups ootab siin." although Nups was 266 px away. The second T gave "Nups ootab seal, kuhu ta jätsid. Kutsu teda lähedalt." [Seeded].

### Following

- A following Nups moves at 105 px/s to a point 28 px behind Simm (`game.js:476`) [Code].
- N3: holding east on flat row 28.5 for 8 s, Simm moved at about 106 px/s and Nups stayed 37 px behind [Seeded].
- Nups is blocked only by water, buildings and the house plot, not by height steps (`game.js:457` to `:462`) [Code].
- While Simm is in a boat, Nups can move only on sea water, so a following Nups on land stops (`game.js:461`) [Code, not run].
- Entering or leaving a cave, and a defeat, place a following Nups beside Simm (`game.js:389`, `:390`, `:472`) [Code].
- While Simm is inside a house, Nups is neither moved nor drawn (`game.js:476`, `:856`) [Code, not run].
- The slowing aura works only while Nups follows and is in the same scene (`game.js:474`); DESIGN-006 has the skill numbers.

### Nest work

- "Tulnuka pesa" costs 8 wood, 2 Tähemetall and 3 Taimekiud (`src/model.js:59`). One maitsetaim makes 3 Taimekiud by hand (recipe `fiber` in `src/model.js`) [Code].
- It can be placed only outside. Blocking messages include "Koopas ei saa ehitada.", "See osa sobib ainult õue.", "Jäta käigutee vabaks.", "Siin on vesi." and "Puudu:" with the missing items (`game.js:433` to `:448`) [Code].
- The rule: Nups must be waiting, outside, within 120 px of a nest's centre. Every 35 s, or 35 / (1 + 0.5 × Täheleiutaja rank) s, Nups adds 2 berries, or 4 with Usin abiline (`game.js:476`) [Code].
- The berries go into Simm's bag, not into the nest or a chest. N5c: Simm stood 31 tiles away at (60, 28.5). After about 40 s, Simm's bag held 2 berries and the toast said "Nups tõi baasi marju!" [Seeded].
- N5d, full bag, Simm outside: the 2 berries fell at tile (29, 32) beside the nest, with the toast "Marjad jäi maha" and "seljakott on täis." [Seeded]. They expire after 600 s like any drop (DESIGN-007).
- The drop takes Simm's scene with Nups's coordinates (`game.js:345`). With Simm in a cave, the berries are recorded in the cave at the nest's coordinates [Code, not run].
- Work pauses while Simm is inside a house, because the update stops there (`game.js:476`) [Code].
- No in-game text says that Nups works at the nest. The nest has a name and a cost, with no description. The two skill lines that mention work are "Nups aeglustab lähedasi vastaseid tugevamalt ja töötab kiiremini." and "Baasi jäetud Nups toob kaks korda rohkem marju." (`src/model.js:71`, `:74`). The second says "left at the base", while the rule is "waiting near a nest". DESIGN-006 already notes that the work skills need the nest.
- The first delivery is the first time the child hears of nest work. It arrives 35 s after Nups is left near the nest, often after Simm has walked away [Calc].

### Finding Nups again

- No map shows Nups. The world map draws LAAGER, VULKAAN, KOOBAS, the NPCs, VAAL and SIMM; the cave map draws the cave start, the crystal spot and Simm (`game.js:590`, `:594`) [Code].
- A waiting Nups stays where it was left, with no time limit. Reloading restores its saved position (`game.js:122` only fills a missing one) [Code].
- Nups's place is saved as a position and one flag, in a cave or not (`game.js:393`). Which cave is not saved [Code].
- N6: Nups waiting in the forest cave next to the cave start; Simm in the volcano cave on the same floor spot, since both caves share one floor layout (`game.js:590`). T gave "Nups tuleb sinuga kaasa ja aeglustab vastaseid." and Nups followed from 13 px away [Seeded]. A forest-cave Nups is drawn in the volcano cave too (`game.js:856`) [Code].
- After a defeat, a following Nups wakes beside Simm, and a waiting Nups stays where it was (DESIGN-007).

### Visible and hidden state

| State | Visible to the player | Hidden |
|---|---|---|
| Nups has arrived | one toast and a streak; Nups beside the rock | the journal step, until the crystal is found |
| Friend | the friendship toast, if the bag has room | the B / T explanation, when the bag is full |
| Following or waiting | the toast at the moment of the press | any lasting sign; the sprite is the same |
| Working | a toast at each delivery | that work needs waiting within 120 px of a nest; the timer; that berries go to the bag |
| Place | the sprite, while it is on screen | a map marker; which cave |

### Why this failure

- The hidden state blocks all three parts of the question. The child cannot choose following or work on purpose if nothing says which one is on, and cannot find a waiting Nups if nothing says where it waits [Opinion].
- The full-bag meeting is the other strong candidate. Its finite loss is already DESIGN-002's channel 1. Its lost B / T explanation is folded into Choice 1 below.

## 3. Evidence from other games and accessibility

Each quote below was matched word for word in a copy of the page I fetched on 18 Dec 2026. The Minecraft wiki is a community page. The Palworld lines come from its official Steam store page and the official Steam announcements, read through the Steam news API.

### Minecraft

Community wiki, [Wolf](https://minecraft.wiki/w/Wolf):
- Command: "Pressing use on the wolf makes it sit and remain in place, and not follow the player."
- Catching up: "Standing tamed wolves wander randomly when near their owner, but follow if more than 10 blocks away and teleport to a nearby free block (if any) if more than 12 blocks away"
- Across worlds: "it remains in its current dimension and automatically sits until the player allows it to stand."
- State shown on the animal: "If the wolf is tamed, it receives a red collar"
- No notice of the catch-up: "Wolf teleportation is completely silent."

Community wiki, [Allay](https://minecraft.wiki/w/Allay):
- Work for the player: "The allay starts following the player and seeks out dropped versions of the same item to deliver them to the player."
- Finding it: "The allay's luminous texture allows it to be seen clearly in the dark"

### Palworld

- Official [store page](https://store.steampowered.com/app/1623730/Palworld/): "Pals can be used to fight, or they can be made to work on farms or factories." and "Build a factory, place a Pal in it, and they'll keep working as long as they're fed"
- Announcement "Major update! Sakurajima v0.3.1", 27 Jun 2024: "It is now possible to permanently assign a Pal to a specific facility from the Monitoring Stand"
- Announcement "Major update! Feybreak v0.4.11", 23 Dec 2024: "The Pal working state set in the monitoring stand is now saved."
- Announcement "v0.6.4", 30 Jul 2025: "Summoned Pals are returned to the player's party upon player death."
- Announcement "Palworld: Side by Side Is Out Now", 15 Dec 2026: "Head over to your Palbox to register your base Pals!"

The announcements were read from the [Steam news feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=1623730&count=300&maxlength=0&format=json).

### Accessibility

W3C COGA, editor's draft pages, whose wording may differ from the published note:
- "I need rapid feedback or visual cues to indicate an event was successfully triggered." ([feedback](https://w3c.github.io/coga/design-guide/o4p10-status-feedback.html))
- "I need navigation and processes that do not rely on memory." ([memory](https://w3c.github.io/coga/design-guide/o6p05-low-cognition.html))
- "The relationship between controls and affected content should be completely clear and unambiguous." ([controls](https://w3c.github.io/coga/design-guide/o1p06-control-actions.html))

Xbox Accessibility Guidelines, pages marked as an archive:
- XAG 109: "Provide options to enable waypoint or path markers, hints, or other reminders and directional cues for players" ([109](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/109))
- XAG 114: "If a change in context isn't player-initiated, a notification should be provided." ([114](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/114))

### Comparison

| | Minecraft wolf | Palworld | Nups, browser 0.6 |
|---|---|---|---|
| Follow or stay | use on the wolf; sitting is a pose [Source] | party or base [Source] | B / T; no pose or sign [Code] |
| State shown | collar when tamed; sitting pose [Source] | the working state is set at a stand and saved [Source] | a toast at the press only [Code] |
| Work | none; the allay delivers items [Source] | assigned to a facility [Source] | waiting near a nest; never explained [Code] |
| Falling behind | teleports past 12 blocks [Source] | not checked | follows at 105 px/s; stops when Simm is in a boat [Code] |
| After defeat | not checked | summoned Pals return to the party [Source] | a following Nups wakes beside Simm; a waiting one stays [Code] |

What I take from this [Opinion]:
- Both games make the state visible on the companion or in a menu: the wolf's pose, and Palworld's stand and box. Nups has neither.
- Palworld treats base work as a separate assignment with a place in the menus. Nups's work is a side effect of waiting near a nest.
- Minecraft solves falling behind with a silent catch-up. Nups rarely falls behind on land in N3, so a catch-up matters less than a visible state.

Not looked at: the Palworld community wiki refused my fetch, and minecraft.net articles did not load, so only the sources above are used.

## 4. Two choices

### Choice 1: Kus Nups on? (where is Nups?). No save or balance change.

1. A Nups line on the HUD, under the hearts, from the moment Nups is a friend. It shows one of five states, worked out from data the save already holds: following, waiting, waiting in a cave, working at a nest, or waiting outside while Simm is in a house.
2. A NUPS marker on the world map at Nups's position while Nups is outside. A Nups waiting in a cave gets no map marker, because the save does not hold which cave; the HUD line says "Nups: ootab koopas". The cave map dot waits until Nups's cave kind is saved.
3. Five messages change:
   - with a full bag at the meeting, the friendship toast follows the drop toast instead of being lost;
   - B / T on a following Nups farther than the 95 px call distance says that Nups is far and where to look;
   - a delivery says the berries went into the bag, or that they were left behind because the bag is full;
   - the build menu describes the nest;
   - the help panel gets a Nups section.
4. The journal order stays as it is. DESIGN-005 owns the tracker and the journal.

What it does not do: it does not change where Nups can be called from, the work rule, any cost, or the cave flag. N6 stays a known limit.

### Choice 2: Nups jõuab järele (Nups catches up). Save and rule change.

1. A following Nups that is more than 384 px from Simm in the same scene appears beside Simm, with the toast "Nups jõudis sulle järele.". That is 12 tiles, Minecraft's wolf distance.
2. Nups's cave kind is saved with its position, so a forest-cave Nups can no longer be called from the volcano cave.
3. B / T on a following Nups only makes it wait when Simm is within 95 px. From farther away the toast says "Nups on kaugel. Mine tema juurde."

What it does not do: it does not show Nups's state or place. A waiting Nups is still found only by memory.

### Comparison

| Question | Today | Choice 1 | Choice 2 |
|---|---|---|---|
| Child sees whether Nups follows, waits or works | no | yes, on the HUD | no |
| Child can find a waiting Nups | memory only | map marker outside; HUD line in a cave | memory only |
| Child learns what the nest is for | after the first delivery | from the build menu and the HUD line | after the first delivery |
| B / T explanation survives a full bag | no (N2) | yes, and the help panel has it | no |
| A far press says "Nups ootab siin." | yes (N4) | no | no |
| A forest-cave Nups answers in the volcano cave | yes (N6) | yes | no |
| Save change | none | none | Nups's cave kind |
| Rule change | none | none | catch-up and the far press |

### Recommendation

Choice 1 [Opinion]:
- The main failure is that state and place are hidden, and Choice 1 shows both from data the save already has.
- It changes no save field, rule or cost, so DESIGN-002's counts and DESIGN-006's skill numbers stay true.
- N3 showed Nups keeping up on land, so the catch-up in Choice 2 would solve a rarer problem, and it does not help retrieve a waiting Nups.

The cave-kind bug in N6 is worth fixing separately. That fix needs the save field from Choice 2 point 2, without the catch-up rule.

## 5. Exact Estonian text for Choice 1

HUD line, one at a time:
- following: "Nups: tuleb kaasa"
- waiting outside, no nest within 120 px: "Nups: ootab"
- waiting in a cave: "Nups: ootab koopas"
- working: "Nups: töötab pesa juures · marjad 20 s pärast"
- inside a house, while work is paused: "Nups: ootab õues"

The seconds come from `alienWork` and the Täheleiutaja rank, rounded to 5 s.

Help panel, a new section after "Koopad":
- "Nups · B / T: Nups ootab või tuleb kaasa. Kutsumiseks mine tema juurde. Pesa juures ootav Nups korjab marju."

Map:
- world map label: "NUPS"
- no marker while Nups waits in a cave; the HUD line carries that state

Meeting with a full bag, after the drop toast:
- "Nups on sinu sõber! B / T käsib tal oodata või kaasa tulla." This is the existing text, shown second instead of not at all.

B / T on a following Nups farther than 95 px:
- "Nups on kaugel ja jääb sinna ootama. Vaata kaardilt, kus ta on."

Delivery:
- into the bag: "Nups tõi marjad sinu seljakotti!"
- with a full bag: "Nups korjas marju, aga seljakott on täis. Marjad jäid maha; kaardil on täpp." The dot is DESIGN-007's per-stack marker, drawn in the scene the drop actually has. Without that marker the line ends at "Marjad jäid maha."

Nest in the build menu:
- "Jäta Nups pesa juurde ootama. Siis ta korjab sulle marju."

New strings: the HUD lines, the help section, the far-press line, the two delivery lines and the nest line. "NUPS" follows the map's capital labels LAAGER and KOOBAS (`game.js:594`).

## 6. Controller and keyboard flow

| Step | Today | Choice 1 |
|---|---|---|
| See Nups's state | not possible after the toast fades | the HUD line, always |
| Make Nups wait or follow | B on the pad, T on the keyboard | the same |
| Find Nups | look around | I, K or C opens the bag tab and [ moves to the map; on the pad, View then LB (DESIGN-007, section 6) |
| Learn about the nest | first delivery | Y or B opens building; the nest line shows on "Tulnuka pesa" |
| Leave Nups to work | stand by the nest, press B / T | the same; the HUD line changes to "töötab" |

## 7. Effort, dependencies, risks, rollback

Effort estimate [Opinion]:
- HUD line with the five states: half a day.
- Map marker on both maps: two hours.
- Five message changes, including holding the friendship toast behind the drop toast and the help section: half a day.
- Nest description and about 12 Estonian and English strings: two hours.

Dependencies:
- DESIGN-002: the Tähemetall counts and the full-bag loss stay as they are.
- DESIGN-005: the journal order and the tracker are unchanged; any Nups step in the tracker is DESIGN-005's decision.
- DESIGN-006: "Baasi jäetud Nups toob kaks korda rohkem marju." should say "pesa juurde jäetud" to match the rule; that line belongs to the skill text.
- DESIGN-007: the morning card can reuse the HUD line to say where a waiting Nups is, and the full-bag delivery line points to DESIGN-007's per-stack map marker.

Risks:
- The HUD gains one line. It must not cover the tracker or the skill-point panel.
- "Nups: ootab koopas" does not say which cave. That is the N6 limit, and it stays until Nups's cave kind is saved.
- Holding the friendship toast behind the drop toast makes two toasts in a row. Each must stay long enough to read.

Rollback:
- One switch hides the HUD line and the marker and restores the old messages.
- No save field changes, so old and new saves load either way.

## 8. First-family test

Three seeded saves, one child per session with a parent present. 5 families on 0.6 and 5 different families on Choice 1. The observer records from the screen; a test-only log, not shipped, may record the times.

Save A, discovery: day 1, time 40, at camp, empty bag. No prompt.
- Recorded: whether the child looks or moves east within 30 s of the toast; time to "Ütle Nupsile tere"; whether the child says what B / T does when asked once, "Mida B teeb?"

Save B, nest work: Nups a friend and following, a nest built 3 tiles west of camp, bag with room. Prompt, read once: "Jäta Nups tööle."
- Recorded: whether Nups ends up waiting within 120 px of the nest; time to the first delivery; the answer to "Mida Nups praegu teeb?", scored 1 if it names waiting or working at the nest.

Save C, finding Nups: Nups waiting in the forest cave near the cave start; Simm at camp in the morning. Prompt, read once: "Too Nups koju."
- Recorded: time until Nups follows Simm; B / T presses that do nothing; whether the child opens the map.

Pass for Choice 1:
- Save A: at least 4 of 5 children explain B / T after meeting Nups.
- Save B: at least 4 of 5 get the first delivery within 2 minutes and score 1 on the question.
- Save C: at least 4 of 5 bring Nups out of the cave within 5 minutes.

The 0.6 group gives the baseline for the same counts. Save C puts Nups in a cave, where Choice 1 gives only the HUD line. If Save C fails on Choice 1, the next thing to test is saving Nups's cave kind and adding the cave map dot. The catch-up in Choice 2 would not help, because it moves only a following Nups.

## 9. Kept unchanged

- Where Nups lands, the meeting reward and the 35 XP.
- The B / T rule, the 95 px call distance and the 120 px nest distance.
- The nest cost, the work timer, the berry count and every skill number.
- The save format, under Choice 1.
- Progression, economy, skills and quests. DESIGN-002, DESIGN-005, DESIGN-006 and DESIGN-007 stay the references for those.
