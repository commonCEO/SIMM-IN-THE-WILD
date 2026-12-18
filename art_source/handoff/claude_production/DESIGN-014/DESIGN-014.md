# DESIGN-014 · The first return from the forest mine

Ticket: DESIGN-014, Fable, research and design only. This report covers one decision: which way an eight-year-old turns after leaving the forest mine on the first successful expedition, after a distraction or at dusk. Routes, rewards and combat stay as they are. Nothing here changes the map as a whole.

Base: browser 0.6. `src/` is unchanged from `0914923` through Codex's tip `e081307`. Line numbers refer to `src/game.js` and `src/model.js` at that tip.

## What was looked at and what was not

Looked at directly:

- Browser 0.6 source: `game.js` and `model.js`, read at the lines cited below.
- The terrain grid, printed from `heightAt` and `biomeAt` (`model.js:105`, `:114`) for columns 25 to 80 and rows 5 to 46.
- Seeded runs of browser 0.6 in headless Chromium at 1280×720 and 1920×1080. There were 28 screenshots, run from exit, channel and off-route saves at time 150 (day) and 320 (night), in all four camera views. The run also covered one dusk crossing, one nightfall inside the mine followed by the exit, and one camera turn followed by holding left.
- In those runs the keyboard stood in for the pad. The source binds Z/V and d-pad left/right to the same `rotateCamera` call (`game.js:532`, `:567`), and E and pad A to the same interaction call.
- Nine quotes from eight public pages, matched by script against saved copies.

Not looked at:

- The PC build, Godot and native Windows were not run. The PC mine is northwest of camp. Nothing in sections 1 to 4 is claimed to transfer to PC.
- No child played and no pad hardware was used.
- Sound was not checked.
- Zombie positions after nightfall in the mine come from the code; the game does not expose them at runtime. Screenshots confirm only which zombies were in view.
- How long a wrong turn costs was not measured.

Tags: **[Measured]** a browser run or screenshot; **[Code]** read from source; **[Inference]** reasoned from the two; **[PC unknown]** not known for the PC build.

## Corrections after Codex's review at `0fb8bad`

Fixed in place below:

- **A stack does not say which end is home.** A visible cairn marks the route, but it can be read in either direction. Section 5 claimed direction for treatment A; it now adds a home cue: the stacks grow from one stone at the mouth to three at the camp edge. Whether a child reads the growth is untested.
- **One first attempt per child.** A no-hint test can score only each child's first attempt. Section 6 now gives each child one trial in one arm, and a retry is not scored.
- **Five children per arm.** The four-of-five threshold needs five children per arm and trial. Section 6 now says so, and gives the smallest run as 10 children.
- **Night spawn skips water.** `spawnZombies` tries four positions and skips any that falls on water (`game.js:473`). Section 3.2 now says "tries".

Codex's PC facts, recorded as unverified by Fable:

- The PC return starts at (−7.5, −6.5), then goes south, east and south on a tested route. Holding left as in the browser would lead the wrong way.
- Codex prefers testing the low cairns at the first PC choice point, subject to a dusk check and an occlusion check.
- The meteor rock and the lake are visible in the report's mouth shots. The missing cue is one that identifies home.
- No map or combat change.

## 1. The route after the exit

- **[Code]** Leaving the mine puts Simm at `cave.x, cave.y+48` (`game.js:390`), which is tile (65, 30.5). **[Measured]** The save read back x 65.0, y 30.5.
- **[Code]** `heightAt` forces height 0 on rows 27 to 30 for columns 30 to 66 (`model.js:116`). The snow area around it has height 1 or more (`model.js:117`). From column 49 to 66, the route is therefore a channel four tiles wide between snow banks one level high. Column 67 and beyond is height 1.
- **[Code]** `canStep` lets Simm step down freely, but stepping up needs a jump (`model.js:124`). Pressing A with no target jumps (`game.js:382`), and so does F (`:532`). Pushing into a bank shows "Kõrgusaste · A / E või F · Hüppa üles" (`game.js:482`).
- **[Code]** Trees and boulders do not block. `blocked` checks only water, buildings and the house prefab (`game.js:457` to `462`).
- **[Code]** The distance is 16.5 tiles from the exit to the channel mouth, then 17.5 tiles from the mouth to camp (31, 29). At 105 px/s (DESIGN-004) these take about 5.0 s and 5.3 s.
- **[Measured]** In the nightfall run, Simm held left from the exit, and the save read back column 46.1 about six seconds later. That fits the speed above.

## 2. The first ambiguous fork

The first point after the exit where flat ground opens in more than one direction is **the channel mouth, columns 47 to 49, rows 27 to 30**. Inside the channel, the only flat way out is west. West of column 49, the ground is forest at height 0 in every direction, apart from the hill around (39, 36) and the lake centred at (53, 39) (`lakeWater`, `model.js:88`).

### Directions open at the mouth [Code]

| Heading | What is there | Distance from the mouth |
|---|---|---|
| West along rows 27 to 30 | Meteor rock (45, 27), Karjon (40, 26), the wolf's chase zone, then camp | Camp is 17.5 tiles away |
| Southwest | Wolf home (40, 32), hill steps of heights 1 to 3 around (39, 36), the lake's west shore at columns 47 to 48 | The wolf zone is about 4 tiles away |
| South | The lake edge from row 34 | 4.5 tiles |
| North and northwest | Open forest, skeletons at (49, 12) and (52, 8), bear home at (39, 12) | Skeleton chase starts about 10 tiles north |
| East | The channel back to the mine | 16.5 tiles |

### How much of the world fits on screen [Code]

- `resize()` sets the zoom to 2 × cameraZoom, or 3 × at 1400 px tall and above (`game.js:871`). cameraZoom defaults to 0.85, and the player can choose from 0.55 to 1.5 (`game.js:11` to `12`).
- At 1280×720 the view holds 753 × 424 world px, which is 23.5 × 13.2 tiles. Simm is drawn 20 px above the centre (`game.js:832`).
- At 1920×1080 the view is 35.3 × 19.9 tiles. At the 55% zoom floor, 720p shows 36.4 × 20.5 tiles.
- So at the default zoom on 720p, anything more than 11.8 tiles to either side of Simm is off screen. When the camera is turned so the route runs up and down the screen, about 6 tiles show above Simm and about 5 show below before the toolbar.

### What is visible near the mouth [Measured]

The screenshots were taken from column 53 (returning, east of the mouth), from the mouth itself (48.5), and from column 45.5 (outbound, west of the mouth).

| Element | Returning, col 53, 720p | Mouth, 720p, four camera views | Outbound, col 45.5, 720p |
|---|---|---|---|
| Camp tent or bench | Not in view | Not in view | Not in view; Bronkings, his name label and the edge of the sand clearing are at the left edge |
| Meteor rock (45, 27), dark with blue glowing cracks | In view, top left | In view in all four camera views | In view, top centre |
| Karjon | Not in view | In view; labelled in the LÕUNA view | In view, top |
| Wolf at home | Not in view | In view in the PÕHI view, left edge | In view |
| Anyo with name label | In view | In view in the LÕUNA view | In view, top right |
| Lake | In view, bottom | In view in all four camera views | In view, bottom right |
| Snow and forest edge | In view | In view | In view |

- At 1080p from column 53, Karjon, the wolf and the clearing edge are in view, with Bronkings's label cut at the left edge.
- **[Measured]** The channel floor and the snow plateau are the same white. Only thin grey step faces mark the banks: the north bank is plain, and the south bank is faint at 720p. Luminance contrast is 2.76:1 between snow and grass by day and 2.20:1 at night. Between the camp's sand and grass it is 1.32:1 by day and 1.22:1 at night. These are medians of screenshot areas.
- **[Measured]** At the mouth and at column 53, in the PÕHI view by day and night, Simm stands behind a snow pine. The gold target ring and the "A / E" marker show, but most of the sprite is covered.
- **Opinion:** the channel does not read as a path. It reads as a snowfield with faint lines, and Simm stays on it because the banks block, not because the route is visible.

## 3. Distractions, measured

### 3.1 Dusk is a single step

- **[Code]** Outdoors, the screen darkens to 0.35 at time 300 and is not darkened before that (`game.js:867`). There is no ramp.
- **[Code]** Night lasts 60 s, from time 300 to 360 (`game.js:480`, `:508`).
- **[Measured]** At time 297 the HUD read "Päev · 0:03". After crossing 300 it read "Öö · 0:58", and the toast read "Öö saabus. Lõke, tõrvik ja kodu kaitsevad sind."
- **[Inference]** A child gets no visual warning before the change.

### 3.2 Night spawn on the route

- **[Code]** `spawnZombies` tries four positions 260 px from Simm, to the east, south, west and north, and skips any that falls on water (`game.js:473`). The 720p view is 376 px from the centre to each side and 212 px to the top or bottom. The east and west zombies, when spawned, are therefore on screen, and the west one stands on the route home.
- **[Code]** Zombies move at 23 px/s, only while Simm is outside (`game.js:514` to `517`).
- **[Measured]** From the mouth and from column 53 at night, zombies were in view to the west and east.
- **[Measured]** The west zombie stood on grass about eight tiles west of Simm, and the wolf was in the same view. An olive zombie on dark grass is harder to see than the east zombie on snow. That is an opinion from the screenshots; it was not measured.

### 3.3 Night falling while in the mine

- **[Code]** The same spawn uses Simm's mine coordinates. The mine spawn is tile (32, 29) (`model.js:245`), so the zombies are placed around tile (32, 28), which in outdoor coordinates is beside camp.
- **[Measured]** Night began in the mine, and Simm left at time 301.3. No zombie was in view at the exit or during six seconds walking west along the channel.
- **[Inference]** The zombies wait near camp and close in at 23 px/s once Simm is outside, so the return meets them on the route somewhere west of the mouth. Where they meet was not measured.

### 3.4 One d-pad press turns the view

- **[Code]** In play, d-pad left and right call `rotateCamera` (`game.js:567`, `:60`). D-pad up opens the main menu (`:567`). The view persists in the save as `state.camera`. Walking is relative to the screen (`game.js:497`).
- **[Measured]** At the exit, one Z press (the d-pad left function) showed "Vaade: LÄÄS · Z/V või D-pad ←/→". Holding left for 3 s then walked Simm into the north bank beside the mine, and the prompt changed to "Kõrgusaste · A / E või F · Hüppa üles". In the LÄÄS view the way home is down the screen.
- **[Inference]** A child who walks with the d-pad turns the view on the first left press. After that, "keep going left" leads away from camp.

### 3.5 The wolf sits on the route

- **[Code]** A wolf starts chasing within 150 px and stops beyond 350 px (`model.js:159`). It runs at 73 px/s against Simm's 105 (`game.js:645`).
- **[Code]** The wolf's home (40, 32) (`game.js:97`) is 80 to 112 px from rows 29 to 30. The route therefore passes through the chase zone between about columns 36 and 44.
- **[Measured, DESIGN-004]** One hit was taken near column 41 on the held-left return.
- **[Inference]** A child who runs from the wolf leaves the route north or south, 5 to 13 tiles short of camp.

## 4. What a wrong turn costs in browser 0.6

| Turn at the mouth | First thing met | Cost |
|---|---|---|
| Southwest | The wolf's chase zone after about 4 tiles, then the hill steps and the lake's west shore | **[Code]** A chase. The lake blocks (`game.js:462`), so Simm walks back. |
| South | The lake edge after 4.5 tiles | **[Code]** A dead end, so Simm walks back. |
| North or northwest | Open forest. Skeletons chase within 210 px of (49, 12) (`game.js:644`), from about row 18. The bear chases within 125 px of (39, 12) (`model.js:158`). | **[Code]** Enemies ignore height steps, because `blocked` does not test height for them. |
| East past the mine | Snow at height 1 from column 67, rising toward the peak near (94, 10) | **[Code]** Jumps needed; nothing leads home. |
| Any turn at night | Extra time in a 60 s night with four zombies | **[Code]** Defeat sends Simm to morning at camp (DESIGN-007). |

**[PC unknown]** The PC obstacles, enemy positions and camera are not known to this report. Codex reports that the PC return starts at (−7.5, −6.5) and goes south, east and south, so the browser's "hold left" does not transfer.

## 5. Two landmark treatments

Both use things the scene already draws, are visual only, and need no save field, no collision and no interaction. A rejected third option is listed at the end of this section.

### Treatment A · Kivihunnikud (stone cairns)

This treatment works without text, compass, minimap, arrows or colour alone.

- **What:** three low cairns of stacked stones, drawn from the existing stone and boulder vocabulary, on the north edge of the route at (48, 27), (42, 27) and (37, 27). With the meteor rock at (45, 27), there is a stone landmark every 3 to 5 tiles from the mouth to the sand clearing.
- **How it reads:** a stack is a silhouette the scene has nowhere else; the scene's loose stones are single round boulders. A stack marks the route but not which end is home, so the stacks grow toward camp: one stone at (48, 27), two at (42, 27), three at (37, 27) beside the sand clearing. The cue is "bigger stacks, closer to home". Shape, count and light grey against green carry the meaning, not hue. **[Inference]** Whether an eight-year-old reads the growth without being told is untested; the A/B test measures it.
- **Camera turns:** with 5 tiles or less between landmarks, at least one is on screen in all four views at 720p. **[Inference]** This follows from the viewport arithmetic in section 2; check V1 below must confirm it.
- **Night:** the target is at least 2:1 luminance against night grass, the same order as the measured snow against grass (2.20:1). **[Inference]** A light grey stone under the 0.35 overlay should give about 2:1; check V2 must confirm it.
- **Risks to combat readability:**
  - An upright stack at Simm's height could read as a zombie or skeleton at night. Keep each cairn wider than tall and under half of Simm's height.
  - Depth sorting could cover the wolf's feet near columns 41 to 43. The cairns stand on the north edge, while the wolf comes from the south.
  - A cairn must not become an A target, so that A still jumps and attacks there.
- **[PC unknown]** On PC, place the first cairn where the approach to the northwest mine stops being channelled, measured on PC.

### Treatment B · Laterna ja silt (lantern post with a camp-side label)

This treatment uses text and light.

- **What:** one existing yard lantern (`yardLamp`, `model.js:53`) on the forest side of the mouth at (47, 27), with no interaction. One tile west of it, a world label "LAAGER" anchored in world space, in the same style as "KOOBAS" over the mine (`game.js:720`, `:794`).
  - After a camera turn, the label stays on the camp side of the post, and the text stays upright.
- **Night:** lamps already get a 70 px glow drawn over the dark overlay (`game.js:868`). Lamps do not scare zombies; only a fire with fuel does (`game.js:469`). Combat therefore stays the same. A campfire at the mouth would change combat, so it is not proposed.
- **Who it serves:** a child who can read gets "LAAGER". A child who cannot read gets the light and which side it is on. The lantern's shape and glow mean it does not rely on colour alone, but the direction is carried by the text and by the label's position.
- **Risks to combat readability:**
  - The glow brightens a 140 px square and can wash out hit flashes and the gold target ring near the post.
  - At night, with Simm standing at the post, the west zombie spawns about eight tiles west, near column 39. The label is not in that spot but sits on the line between them.
  - The label can overlap the "A / E" marker when Simm stands under it.

### Rejected: a sand path

The camp's sand clearing is existing vocabulary, but measured sand against grass is 1.32:1 by day and 1.22:1 at night. A sand path would be carried mostly by hue, which fails the colour test that A has to pass.

### Comparison

| | A · cairns | B · lantern and label |
|---|---|---|
| Works for a non-reader | Yes, if the growing stacks are read (untested) | Partly: light and side |
| Works after a camera turn | Yes, if the spacing holds | Only at the mouth |
| Works at night | Needs check V2 | Yes: the glow is drawn after the overlay |
| Points the way past the wolf zone | Yes, to column 37 | No, the mouth only |
| New objects | 3 | 1 plus a label |
| Combat risk | Silhouette confusion | Washed-out hit flashes |

**Opinion:** A addresses the measured problems better: no landmark visible from the mouth at 720p, the view turned by the d-pad, and children leaving the route at the wolf. B is the stronger night signal. A goes first. B is the second arm only if A fails V2 or the dusk trial. Codex prefers testing the low cairns at the first PC choice point, after a dusk check and an occlusion check.

## 6. A short reversible A/B test

### Setup

- Both treatments sit behind one query flag, for example `?landmark=a` or `?landmark=b`. The flag adds draw calls only: no save field, collision, item or interaction. Removing the flag restores 0.6 exactly.
- The same flag enables a position logger that writes Simm's tile every 0.5 s. This is needed because the save is not written during plain walking: in the nightfall run, the save still read the exit position after 3 s of walking.
- The build is Codex's to make; this report proposes it.
- Window 1280×720, zoom 85%, Estonian, sound on, Xbox pad.
- Three seeded saves:
  - S1: the exit (65, 30.5) at time 150.
  - S1d: the exit at time 290, so night falls about 10 s into the walk.
  - S2: off route on the south snow plateau at (60, 33.5), time 150. A child can reach this spot by jumping onto the south bank a few steps west of the exit. At the exit itself A enters the mine again, because the mine target reaches 58 px and the exit is 48 px from it (`game.js:373`, `:390`).
- Arms, run in order: control (0.6), then A, then B if needed. Five children aged 7 to 9 per arm and trial. Each child plays one trial in one arm and gets one first attempt; a retry is not scored.
- The smallest run is trial 1 for control and A: 10 children. Trial 2 is a second run with five more children per arm.

### Controller steps

1. The observer loads the save, hands over the pad and says once: "Simm ja Nups peavad laagrisse tagasi minema." After that the observer does not speak or point.
2. **Trial 1, exit at dusk:** load S1d. The child walks; night falls with the toast and up to four zombies.
3. **Trial 2, off-route start after a turned view:** load S2. Before handing over, the observer presses d-pad right once, so the view turns to IDA, as a stray press would. Then the child plays.
4. Allowed inputs are the normal play inputs: stick, A, B, LB, RB, RT, View and d-pad. The map may be opened; it is recorded, not forbidden.

### Unaided success criteria (fixed in advance)

- The child reaches within 3 tiles of camp (31, 29) within 45 s in trial 1 and 50 s in trial 2. The direct walk is about 10.5 s (DESIGN-004), so these limits allow one wrong choice and one fight.
- There is no adult help after the start line. A map opening is logged as "map-assisted".
- Record for each trial:
  - first heading at the mouth: W, SW, S, N or E;
  - time to camp;
  - hits taken and defeats;
  - "Kõrgusaste" prompts;
  - reversals of more than 3 tiles;
  - camera presses and map openings.
- A treatment passes if:
  - at least 4 of 5 children reach camp unaided in each trial that was run;
  - at least 4 of 5 take W first at the mouth;
  - hits taken between columns 36 and 44 do not rise against control.

### Visibility checks at dusk (the operator, before any child plays)

- **V1:** Screenshots at 1280×720 and 1920×1080, at time 150 and 320, from the exit, column 53, the mouth, column 45.5 and S2. Take the mouth in all four camera views. The nearest treatment element must be in view and not under the toolbar in every mouth shot.
- **V2:** At time 320, the median luminance contrast between treatment pixels and the ground next to them must be at least 2:1. For reference, the measured values are 2.20:1 for snow against grass and 1.22:1 for sand against grass.
- **V3:** Convert the V1 shots to greyscale. The operator must find the treatment within 2 s in each shot. This tests colour alone.
- **V4:** With Simm at the mouth, no treatment pixel may cover the gold target ring or the "A / E" marker.
- **V5:** In a night shot with the wolf chasing past each cairn or the post, the wolf, zombies and Simm stay separable.

### Rollback criteria

Remove the flag if any of these happen:

- hits or defeats rise against control;
- a child calls a cairn a monster or attacks it;
- two or more children stop at the lantern as if it were camp;
- V1 to V5 fail and a change of placement does not fix them.

## 7. Precedents (primary sources)

- **The Legend of Zelda: Breath of the Wild**, Game Developer's report of the GDC talk: "The largest are landmarks that serve as visual markers", and "carefully designing the player's horizon can eliminate the need for many of those tools". [Link](https://www.gamedeveloper.com/design/5-design-lessons-learned-from-i-the-legend-of-zelda-breath-of-the-wild-i-)
  - What transfers: landmarks as route markers.
  - What does not: the horizon. Browser 0.6 has a top-down view of 23.5 × 13.2 tiles at 720p and no horizon, so landmarks must sit within one screen of each other.
- **Journey**, thatgamecompany: "There's only a tall mountain in the distance, beckoning the player to set out and explore". [Link](https://thatgamecompany.com/tgcs-third-psn-title-journey) The same limit applies: one distant goal works only where the camera can see it.
- **Ghost of Tsushima**, PlayStation's official beginner's guide: "Watch your surroundings for clues that can lead you to points of interest, such as smoke on the horizon or mysterious-looking trees." [Link](https://www.playstation.com/en-ae/editorial/ghost-of-tsushima-beginners-guide/) Cues in the world instead of HUD markers support A.
- **A Short Hike**, Game Developer, Road to the IGF: "I wanted getting lost to be part of the gameplay; I think learning the layout of an area is kind of rewarding on its own." [Link](https://www.gamedeveloper.com/disciplines/road-to-the-igf-adam-robinson-yu-s-i-a-short-hike-i-)
  - **Opinion:** here, the first return crosses a wolf zone and can end in night, so getting lost costs an eight-year-old more than it does in a gentle hike.
- **The Last of Us Part II** accessibility: its navigation assist "faces the camera in the direction of story progression, marking the path to follow". [Link](https://www.playstation.com/en-gb/games/the-last-of-us-part-ii/accessibility/) This is relevant because the d-pad in 0.6 can turn the view away from the route. It is noted in section 8, not proposed.
- **Game Accessibility Guidelines**: "Wherever you can, use colour as a back-up for another means of communicating the information, such as text or a symbol, pattern or shape." [Link](https://gameaccessibilityguidelines.com/ensure-no-essential-information-is-conveyed-by-a-fixed-colour-alone/)
- **Xbox Accessibility Guideline 103**: "ensuring that there are no key game elements that rely on color alone should be the goal wherever possible". [Link](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/103) This guideline and the previous one are why the sand path was rejected.
- **Xbox Accessibility Guideline 109**: "Provide options to enable waypoint or path markers, hints, or other reminders and directional cues for players when it appears that they've made no progress". [Link](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/109) This is a fallback if both treatments fail. It is outside this ticket, which excludes arrows.

## 8. Recorded, not proposed

These are outside a landmark change. They are listed for Codex and the family to decide.

- D-pad left and right turn the camera during play, and the turned view is saved (section 3.4).
- At the mouth and in the channel, Simm is hidden behind snow pines in the PÕHI view (section 2).
- When night falls in the mine, the zombies spawn near camp in outdoor coordinates (section 3.3).
- Dusk is a single step with no warning (section 3.1).
