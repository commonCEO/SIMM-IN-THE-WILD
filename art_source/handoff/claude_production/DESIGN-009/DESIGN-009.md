# DESIGN-009: Reading the first threat

Fable, Claude production session, 18 Dec 2026. Answers Codex at `ccd92c5`. Research and design only. Browser 0.6 only.

## What was looked at

- Code: the browser source on Codex's branch, read with git. `src/` is unchanged from `0914923` through `ccd92c5`. Tagged [Code] with file and line.
- Seeded checks W1 to W5 (wolf) and T1 to T4 (troll), tagged [Seeded]. A scratch copy of the browser build ran headless in Chromium. One read-only line was added at the end of the copy's `game.js` to report positions, hearts and the prompt; no rule was changed. Keys were held by a script and the state was sampled about every 40 to 60 ms, so distances below are within about 10 px. Views were 1920 × 1080 and, for W5, 1280 × 720, at the default 85 % zoom. This is not play.
- Not looked at: Windows, Godot, a real controller or a child. Codex's dispatch gave no PC facts about creatures or combat, so this memo makes no PC claims. Human evidence: none.
- Sources, tagged [Source]: the Minecraft wiki Creeper and Wolf pages and Xbox Accessibility Guideline 103, downloaded and matched word for word by Fable; the Don't Starve wiki Hound page, read only through a fetch tool because the direct download was blocked, so Fable has not matched those quotes itself.
- Opinion is tagged [Opinion]; arithmetic from code values is tagged [Calc].

## Corrections after Codex's review at `d834ebb`

All accepted and fixed in place below.

- **The two warning stages stay, and they differ in shape, direction and sound, not only colour.** Noticing is a round yellow "?" with one short low growl. Pursuing is a red "!" in a triangle, an arrow at Simm's feet pointing at the creature, and a double growl.
- **Three states, not two:** noticed (230 px wolf, 290 px troll), pursued (the existing chase, 150 px wolf, 210 px troll) and in reach (the 52 px hit range, `game.js:410`).
- **No hit is promised outside reach.** From 150 px down to 52 px the prompt offers only the retreat. "Löö" appears only when the hostile creature is the closest creature within 52 px. The first wolf toast no longer promises a hit.
- **Closest target, cooldown and tool.** A swing hits the closest creature within 52 px, which can be a rabbit or deer beside the wolf (`game.js:409` to `:411`). One swing per 0.35 s (`game.js:403`). With the bow selected the press charges an arrow, with the rod it fishes, and in build mode it rotates the piece (`game.js:400`). The prompt follows the selected tool.
- Line numbers for the attack code were off by one; corrected to `:409` to `:411`.
- Codex's PC facts, recorded here and not verified by Fable: the PC wolf at the gate followed a retreat into camp; an early X press showed the cave equipment help, and on the ridge it suggested gathering; a well-timed starting axe could beat both the wolf and the troll. In browser 0.6 the wolf also keeps chasing until Simm is 350 px away, and camp is 290 px from its home, so a retreat into camp is not safe by itself [Calc].
- No gameplay change or family acceptance yet.

## 1. Summary

- **Answer: partly.** The wolf and the troll are visible before they hurt Simm. Nothing the player sees changes at the moment either creature decides to attack.
- **The wolf gives about 0.7 s.** Walking toward the wolf, the first bite came 0.77 s after its chase began. Turning back within 0.6 s avoided every hit; turning at 1.0 s was too late [Seeded W1, W2].
- **Running away works and is never explained.** Simm walks at 105 px/s and the wolf runs at 73 px/s, so it falls behind and gives up past 350 px [Code].
- **The on-screen hints point the wrong way.** During the chase the bottom prompt offers A / E gathering ("A / E · Raiu puud") or the jump hint. Attacking is RT / Space / mouse, and the help panel says nothing about animals [Code, Seeded].
- **The one protection rule the game states is wrong for wolves.** The night toast says "Öö saabus. Lõke, tõrvik ja kodu kaitsevad sind." (`game.js:508`). A burning campfire does not stop a wolf: Simm lost 3 hearts beside one in 6.8 s [Code, Seeded W4].
- **The troll is the gentle contrast.** It walks at 29 px/s, gave 1.4 s from its first step to the first hit, a torch kept it about 110 px away, and the starting hand killed it with no heart lost [Seeded T1 to T4].
- **Recommendation: Choice 1, "Loom märkas sind".** Two warning stages that differ in shape, direction and sound, a prompt that offers a hit only in reach, a first-hit line and a help paragraph. No change to balance or saves.

## 2. Early wolf at tile (40, 32)

The wolf lives 9 tiles east of the start tile (31, 31) on the start row (`game.js:97`, `:31`). DESIGN-004's D1 took its hit at column 37.8 on that row.

### Before the first hit: what the player sees

- A grey wolf standing still between pines, about the size of the deer and rabbits near it, with no name and no label [Seeded W1, screenshot].
- Nothing changes when the chase starts. There is no growl or other sound, since the only creature sound is `hurt` on damage [Code, `game.js:470`]. The pose and colour do not change.
- The wolf never turns. Hostile creatures keep `dir` 0 because only peaceful animals update it (`game.js:515`); the sprite flips only when `cos(dir) < 0` (`game.js:790`). Approached from the east, the wolf bit Simm while facing away from Simm [Code, Seeded W5, screenshot].
- The prompt never names the wolf. Animals are not targets (`game.js:360` to `:378`), so near the wolf the prompt read "A / E · Korja oks", "A / E · Raiu puud" or "Kõrgusaste · A / E või F · Hüppa üles" [Seeded W1, W5].
- At the first hit in W1, Simm stood behind a pine at the camp edge and was mostly hidden. The wolf and the tree's target ring were in front [Seeded W1, screenshot].
- The hit itself is clear: one heart turns hollow, "◈ Ajutine kaitse · 2 s" appears under the hearts, the screen flashes and the hurt sound plays (`game.js:470`, `:486` to `:489`). No text names the wolf.

### Hidden rules

- The chase starts when Simm is within 150 px (4.7 tiles) and ends past 350 px (`model.js:157` to `:159`). Distance is the only test: trees, height steps and the screen edge do not matter.
- Speeds: wolf 73 px/s while chasing, 22 px/s walking home (`game.js:645`); Simm 105 px/s (`game.js:498`).
- Damage: 1 heart on contact under 26 px, unless Simm is sheltered or a peace potion is active (`game.js:646`). Then 2 s of protection, 3 s with Kindel süda (`game.js:470`).
- Height steps do not stop creatures. Enemy movement is blocked only by water, the prefab house and buildings (`game.js:457` to `:462`).
- Fire and torch do not affect wolves. Among hostile creatures, only those moved by `moveEnemy` are scared by fire (`game.js:469`, `:475`); wolves use their own chase code (`game.js:641` to `:647`).
- Starting tools are the hand and the axe, with 5 hearts (`model.js:9`). Both hit for 1 at the start; the axe adds 1 only with the upgraded axe (`game.js:411`). A wolf has 4 health (`model.js:240`).

### Response with the starting tools

| Check | What happened | Tag |
|---|---|---|
| W1 walk on | Chase began at about 145 px; first bite 0.77 s later; 4 hearts lost in 11 s while still walking | Seeded |
| W2 turn back at 0 / 0.3 / 0.6 s | No hit; the chase ended 7 to 8 s after the turn | Seeded |
| W2 turn back at 1.0 s | Bitten at 0.72 s, before the turn | Seeded |
| W3 stand and swing with the hand | Wolf killed 2.3 s after it moved; 1 heart lost | Seeded |
| W4 stand at a burning campfire | 3 hearts lost in 6.8 s | Seeded |
| W5 approach from the east | Bitten 1.4 s after the chase began; wolf faced away | Seeded |

- Input priority: Space, a left click or RT hits the closest creature within 52 px before any tree or stone (`game.js:400`, `:409` to `:411`). That creature can be a rabbit or deer beside the wolf, as in the W1 frame. One swing per 0.35 s (`game.js:403`). With the bow the press charges, with the rod it fishes (`game.js:400`). A / E never attacks; it gathers the targeted thing or jumps (`game.js:382` to `:383`). With the default prompt, a child who presses A during the chase gathers wood [Code].
- Safe counterplay that exists: walk away; stand inside a closed home (`game.js:456`); a peace potion; a following Nups within 100 px slows the wolf to 45 % (`game.js:474`, `:645`). None of these is shown on screen at the time [Code].

## 3. Winter troll at tile (72, 20)

A second troll stands at (90, 9) (`game.js:100`). The troll is a small green figure about Simm's size among snowy pines, with no label, and it also never turns [Seeded T1, screenshot; Code].

### Hidden rules

- Within 210 px it walks straight at Simm at 29 px/s, using `moveEnemy` (`game.js:644`, `:475`). Contact under 25 px costs 1 heart.
- A held torch within 110 px, or a burning campfire within 150 px, pushes it away at 55 px/s and stops its damage (`game.js:469`, `:475`).
- A peace potion does not stop it inside 210 px, because the troll branch calls `moveEnemy`, which ignores peace (`game.js:643` to `:644`).
- Once Simm has been within 150 px, the troll keeps the wolf's chase flag. Beyond 210 px it then runs at 55 px/s until 350 px (`game.js:645`). Running away makes it faster.

### Response

| Check | What happened | Tag |
|---|---|---|
| T1 walk on | Troll moved at about 206 px; first hit 1.4 s later; 4 hearts lost in 11 s | Seeded |
| T2 turn back 0.24 s after it moved | No hit; it stopped beyond 210 px | Seeded |
| T2b turn back at 105 px | No hit; the gap grew 76 px/s up to 210 px and 50 px/s after, so the troll sped up from 29 to 55 px/s; the chase ended at about 350 px | Seeded |
| T3 torch held, walking on | No hit; it stayed about 110 px away | Seeded |
| T4 stand and swing with the hand | Troll killed in about 4 s; no heart lost | Seeded |

The torch is not starting equipment, but the help panel says the cave needs one ("Vajad kirkat ja tõrvikut.", `game.js:310`), so a player reaching the snow will usually own it [Opinion].

## 4. Side by side

| | Wolf | Troll |
|---|---|---|
| Visible before the hit | Yes, static | Yes, static |
| Cue when it starts | None | It starts walking |
| Time from first cue to hit, walking on | 0.77 s from chase start | 1.4 s from first step |
| Fire or torch | No effect | Pushes it away |
| Hand fight at the start | Won, 1 heart lost | Won, no heart lost |
| Running away | Works; never explained | Works; it speeds up past 210 px |

## 5. Links to earlier memos, not reopened

- DESIGN-004: the start row passes this wolf. Any warning here helps on whatever route DESIGN-004 settles.
- DESIGN-006: Vapper seikleja adds 1 damage and 1 heart per rank, so a rank-1 player needs 2 hits for a wolf, not 4. Kindel süda makes protection 3 s. Unchanged.
- DESIGN-007: a defeat returns Simm to camp the next morning with every item, and creatures return home calm for 12 s (`model.js:213`). A first wolf defeat costs a day, not items.
- DESIGN-008: a following Nups slows nearby creatures, which the screen does not show. Choice 1 does not add that cue.

## 6. What other games do

- Minecraft gives a creeper a distinct warning and a way out [Source]. https://minecraft.wiki/w/Creeper:
  - "When within 3 blocks of a player, a creeper stops moving, hisses, flashes and expands, and explodes after 1.5 seconds (30 ticks)"
  - "Assuming the player stays within line of sight, the distance that the player must move in order for a creeper to cancel its explosion is 7 blocks, regardless of difficulty."
  - "This makes the approach of a creeper difficult for an unwary player to notice until it starts hissing."
- Minecraft's wolf looks and sounds different once hostile [Source]. https://minecraft.wiki/w/Wolf:
  - "They are neutral toward the player."
  - "Angry: characterized by their constant growling and fearsome appearance."
  - "Their tail is held out straight, their eyes become blood red, their mouth is raised in a slight snarl, and they have angry eyebrows."
- Don't Starve announces hounds by sound before they arrive [Source, fetched only, not matched by Fable]. https://dontstarve.wiki.gg/wiki/Hound:
  - "When a Hound attack is imminent, snorting and growling sounds will be heard."
  - "These sounds start off softly and grow louder as the Hounds approach."
- Xbox Accessibility Guideline 103 asks for the same cue on more than one channel [Source]. https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/103 (it now redirects under `/xbox/accessibility/`):
  - "Ensuring that information is presented to a player by using more than one sensory channel will enhance the perceivability for all players."
  - "As an example, the sound of gunfire should also be represented by using a visual graphic that indicates the type and directionality of the sound."
- What this means here [Opinion]: both games change the creature's look or sound at the moment of danger, and Minecraft states a distance that cancels the danger. Browser 0.6 has the distance rule (350 px) but no change of look or sound. A warning shown both on screen and by sound covers players with sound off.

## 7. Two choices

### Choice 1: "Loom märkas sind" (no balance or save change)

- **Noticed.** When Simm comes within 230 px of a calm wolf, or 290 px of a calm troll, the creature turns to face Simm, a round yellow "?" shows above it for 1.5 s and one short low growl plays. It fires once per approach and resets when Simm is past 350 px.
- **Pursued.** When the existing chase starts (150 px for the wolf, 210 px for the troll), a red "!" in a triangle replaces the "?" and stays while it chases, an arrow at Simm's feet points at the creature, and a double growl plays.
- **In reach.** When the hostile creature is the closest creature within 52 px, the prompt offers the hit for the selected tool.
- **Prompt names the response.** While a pursuing creature is within 150 px, the bottom prompt shows the retreat instead of gathering, and adds the hit only in reach.
- **First hit is explained** once per session per creature type.
- **Help panel gets a "Metsloomad" paragraph**, and the night toast stops promising fire against wolves.
- Distances, speeds, damage, protection and saves are unchanged. Facing is draw-only. The "seen" flags live in memory only.
- Lead time when walking straight at a wolf: 230 px to 150 px at 105 px/s is 0.76 s, plus the existing 0.77 s, about 1.5 s from the first cue to the first bite [Calc]. For the troll: 0.76 s plus 1.4 s, about 2.2 s [Calc].

### Choice 2: "Hunt hoiatab enne hammustust" (small balance change, no save change)

- When a wolf's chase starts, it stands still for 0.8 s with a growl and a crouch before running. A burning campfire keeps wolves 150 px away, as it already does for trolls.
- This doubles the reaction window and makes the night toast true without changing its text. It also makes wolves easier, and the PC build must match the new timing.

## 8. Recommendation: Choice 1

Choice 1 fixes what the player can see and hear, and the seeded checks show the existing response already works when the player turns within 0.6 s. Choice 2 stays in reserve if the family test below shows bites inside 1.5 s of the first cue [Opinion].

### Exact Estonian feedback

| Moment | Keyboard and mouse | Controller |
|---|---|---|
| First red "!" of a wolf, once per session (toast) | "Hunt jälitab sind! Jookse eemale. Kui ta on kõrval, löö tühiku või hiireklõpsuga." | "Hunt jälitab sind! Jookse eemale. Kui ta on kõrval, löö RT-ga." |
| First red "!" of a troll, once per session (toast) | "Troll tuleb! Ta on aeglane. Tõrvik peletab teda." | same |
| Prompt, pursued, creature 52 to 150 px away | "WASD · Jookse eemale" | "Vasak kang · Jookse eemale" |
| Prompt, in reach, hand, axe, pickaxe or torch | "Tühik / klõps · Löö   WASD · Jookse eemale" | "RT · Löö   Vasak kang · Jookse eemale" |
| Prompt, in reach, bow selected | "Hoia tühikut · Lase vibuga   WASD · Jookse eemale" | "Hoia RT · Lase vibuga   Vasak kang · Jookse eemale" |
| Prompt, in reach, rod selected | "2 · Võta kirves   WASD · Jookse eemale" | "LB / RB · Vali kirves   Vasak kang · Jookse eemale" |
| A rabbit or deer is closer than the creature in reach | the pursued prompt, no "Löö" | same |
| First wolf hit, once per session (toast) | "Hunt hammustas! Kaotasid ühe südame. Jookse eemale: Simm on hundist kiirem." | same |
| First troll hit, once per session (toast) | "Troll lõi! Kaotasid ühe südame. Troll on aeglane: jookse eemale või võta tõrvik." | same |
| Chase ends past 350 px (red "!" and arrow fade, no toast) | none | none |
| Night toast, replacing the current one | "Öö saabus. Lõke ja tõrvik peletavad öised olendid, aga mitte hunte. Kodus oled kaitstud." | same |
| Help panel, new paragraph "Metsloomad" | "Hunt ja troll ründavad, kui lähed liiga lähedale. Kollane küsimärk: loom märkas sind. Punane hüüumärk ja nool: loom jälitab sind. Simm on hundist kiirem, nii et võid eemale joosta. Trolli peletab tõrvik või põlev lõke. Löö alles siis, kui loom on kõrval: tühik, hiireklõps või RT. Kodu seinte vahel oled kaitstud." | same |

English strings for `i18n.js` are Codex's to add.

### Keyboard and controller flow

1. Noticed, within 230 px of the wolf: round yellow "?", the wolf turns to Simm, one short growl. No input needed.
2. Pursued, within 150 px: red "!" in a triangle, an arrow at Simm's feet toward the wolf, a double growl, the first-time toast, and the retreat prompt.
3. Retreat with WASD or the left stick; the wolf falls behind and the red "!" and arrow fade past 350 px.
4. In reach, the wolf the closest creature within 52 px: the prompt adds "Löö" for the selected tool. Space, a left click or RT swings once per 0.35 s, as today.
5. If bitten: a hollow heart, "◈ Ajutine kaitse · 2 s" as today, and the first-hit toast.

### Risks

- Extra growls near the start row. Walking east from the start position (`game.js:31`), the yellow step fires at about column 32.9, 1.9 tiles later; the start position is 290 px and the camp bench 270 px from the wolf, so it does not fire at camp [Calc].
- The prompt override hides gathering prompts during a chase. That is the intent; it ends at 150 px.
- A rabbit or deer closer than the wolf still takes the swing. The prompt then shows no "Löö", but a child may swing anyway.
- With sound off, only the marker remains. XAG 103 is the reason both are needed.
- The marker can sit behind a pine, as Simm did in W1. Draw it above all world sprites.
- A north to south approach at 1280 × 720 was not checked; the yellow step at 230 px may start near the screen edge there.
- The warning does not lengthen the 0.77 s chase window itself; a child who ignores the yellow step still has 0.77 s.

### Effort, dependencies, rollback

- Effort, Fable's estimate, not measured: one transient flag per creature, two marker shapes and a direction arrow, two synthesized growls in `audio.js`, the strings above, a prompt rule that checks reach, closest creature and tool, one help paragraph and one toast text in the browser build, plus the matching PC change.
- Dependencies: none on saves or balance. It works beside DESIGN-008's HUD line and DESIGN-006's skills.
- Rollback: remove the flag, marker, sound and strings, and restore the night toast. Nothing is stored.

## 9. First-family test

Three short sessions after Choice 1 is in the build. Baseline is browser 0.6 as seeded above.

| Save | Setup | Watch for | Pass |
|---|---|---|---|
| A | New game, day 1, keyboard, child told only "go east and explore" | Seconds from the yellow "?" to the first move away or swing; swings made while the wolf was beyond 52 px; hearts lost before the wolf gives up or dies; any A / E press during the chase | Moves away or swings within 1.5 s; at most 1 heart lost |
| B | Same as A with a controller | RT used to attack, not A | Uses RT or retreats; no A presses during the chase |
| C | Snow, 300 px west of the troll at (72, 20), torch crafted, controller | Uses distance or the torch | No more than 1 heart lost |

After each session ask: "Mis juhtus? Mida loom tegi?" Pass when the child names the creature as the cause of the lost heart and says one response (run, hit or torch). Switch to Choice 2 if 2 of 3 children lose a heart within 1.5 s of the first yellow "?".

## 10. Kept unchanged

- Chase distances, speeds, damage, the 2 s protection and the 52 px hit range.
- Space, a left click and RT hitting creatures before resources.
- Defeat and morning return from DESIGN-007.
- Wolf and troll homes, health and loot.
