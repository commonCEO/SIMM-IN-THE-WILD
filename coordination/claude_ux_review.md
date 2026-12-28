# UX and UI review for a PEGI 7 game

Asked by the user on 25 Dec 2026: "Also do a full review on UX/UI to make it as easy to use and intuitive as possible, for a PEGI 7 game. Think of games those kids are already familiar with, like Minecraft."

Written by Claude on 25 Dec 2026. Findings come with a picture, a number or a source line. What is my own opinion is marked as such.

## The result in short

1. **Browser 0.6 asks a child to read before they can play.** The first second of a new game shows 93 words and numbers. 92 of them are smaller than 18 px on a 1920 x 1080 screen, and they name three different things to do.
2. **The first pickaxe takes ten presses, and the first try is refused without a visible reason.** This is with everything in the bag. The message is drawn behind the menu, so pressing A seems to do nothing.
3. **I built a different answer to all twelve findings about 0.6.** The playable prototype `gameplay/GAME-008` shows 9 words and numbers in the same first second, one goal in pictures, and no letter under 26 px. The same pickaxe takes four presses.
4. **One thing in the content needs a decision for PEGI 7:** the four human-looking figures that appear around Simm at night. See "PEGI 7: the content".
5. **No child has played either version.** Everything here is measured on screens and in code. A plan for a test of 20 minutes with one child is at the end.

## What I looked at, and what not

Looked at:

- Browser 0.6, running in Chromium: 14 screens measured, 12 pictures, two routes to the first pickaxe with a controller. Numbers: `gameplay/GAME-008/fixtures/ux_route.json`, pictures: `gameplay/GAME-008/evidence/browser_*.jpg`. The route can be run again with `ux_route.cjs`.
- The source of 0.6 (`src/`), the game design document, and one frame of the PC version from 3 Dec 2026.
- The prototype GAME-008: its tests measure every page and every sign. Pictures: `gameplay/GAME-008/evidence/play_*.jpg`.
- Published guidance on interfaces for children, Xbox's accessibility guidelines, PEGI's own pages, and pages about the games children know. Links are at the end.

Not looked at: the PC version as it is today, a real controller, a television, a child at play. The prototype's sounds were not listened to.

## Who plays

PEGI's sentences speak about content. None of them says that a child of seven can use a game, so that needs its own measure. What the sources say about ages 6 to 8:

- They have mastered clicking and simple keyboard use. Dragging, scrolling and using mouse and keyboard together come later, at 9 to 12 (Nielsen Norman Group).
- Their reading is called "Tentative", and 14 point is the recommended letter size (Nielsen Norman Group).
- They skip "the long paragraphs of instructions" and hold less in memory than adults (Nielsen Norman Group).
- On a console no text should be under 26 px at 1080p, and the letters inside button pictures count too. On a PC the limit is 18 px (Xbox guideline 101).

My reading: a sign has to work through its picture. The words are for those who can read them.

## What they already know from Minecraft

| In Minecraft | In browser 0.6 | In the prototype |
|---|---|---|
| Hints come one at a time, with a picture. Each one goes away when it is done, and the next one follows. | Three aims at once, all in sentences | One goal in pictures with have and need. The next one comes when it is done. |
| "Find a tree", "Punch it to collect wood", "Hold down Mine" | One press for each hit. The wrong tool is refused with "Vali kirves." | Holding A goes on with the work. The right tool comes into the hand by itself. |
| A new recipe is announced when the player first holds its material. | All recipes stand in the lists from the first minute. | A recipe appears when its materials have been in the bag once. |
| The recipe book marks what is missing in red and can put the materials in place by itself. | Blocked recipes say "Vaata tingimusi" (see the requirements). | "Tee enne" (make first) makes the missing part. Next to a missing material stands where to find it. |
| A bar of slots at the bottom, changed with LB and RB, the wheel or number keys. The name of the item shows for a moment. | The same bar with number keys and LB and RB. Two devices are named on each button in letters of 8 px. | The same bar, with the buttons of the device in the child's hands. The name shows for a moment. |
| A block that was placed can be taken back. | Only walls can be broken, and half of the wood is lost (game.js:407). | Every built thing can be lifted, turned, moved and taken apart, with everything back. |
| "Peaceful" lets a child explore and build without monsters. Minecraft's guide for parents suggests it. | No such switch | Not built. The prototype has no monsters. I propose the switch below. |

Buttons a Minecraft player presses without thinking, and what they do in SIMM:

| Press | Minecraft (Xbox controller or PC) | SIMM | What follows |
|---|---|---|---|
| Y | bag | build | In the prototype Y opens the same window as the bag, on the shelf with things for home. The child finds the bag with it. |
| RT | hit, dig | tool | The same meaning |
| LB, RB | next slot | next tool | The same meaning |
| Menu, Esc | pause | pause | The same meaning |
| A | jump | do | In 0.6 A also jumps when nothing is near. In the prototype it only does things. |
| E | bag | do | A clash. The prototype keeps E and opens the bag with Tab and I. The test with a child should show whether that is enough. |

Roblox is the other game to compare. Its developer pages do not say which key is the default for "do something here", so I make no claim about it.

## What other games these children know add

- **LEGO games** are made for children of 6 to 12, and the testers at TT Games reject a game that is too tough "within the first 20 seconds". In the prototype the first thing to pick up lies one step away. After the first steps an arrow hangs above the nearest thing that is needed.
- **New Super Mario Bros. Wii** got its Super Guide because less skilled players had given up at the boss of World 3. In the prototype the help comes earlier: the arrow, the button "Tee enne", and a word on where to look.
- **Stardew Valley** shows an arrow in the morning when a task is done, and its tasks name the person who gave them. In the prototype each morning has a card, and the face of the friend stands beside their wish. What else SIMM can take from Stardew Valley, and what not, is in `coordination/claude_stardew_research.md`.

## Findings, the most important first

Each finding says what a child meets in browser 0.6, what I changed, and which row in `gameplay/COVERAGE.md` tests the change.

**1. Three aims at once, all in words.** The box at the top left asks for three wood, three stones and a herb. The message in the middle speaks of a cave. The button at the top says "Esimesed varud", and the page behind it asks for five wood (model.js:92). Picture: `browser_first_minute.jpg`.
Change: one goal with a picture of what is wanted, pictures of what it needs, and an arrow above the nearest of these things. Row G8-08.

**2. The refusal cannot be seen.** Without plant fibre the pickaxe is refused. The message about it is drawn behind the menu, so nothing on the screen changes when A is pressed. The page does name the missing part, in letters of 19 px. Route: view, RB, RB, right, A (refused), left, A, right, A, B. Picture: `browser_craft_missing.jpg`.
Change: the answer stands on the recipe itself. When the missing part can be made, the button says "Tee enne" and makes it. Four presses at the bench. Rows G8-05, G8-07.

**3. The letters are too small.** In the first second the middle size is 10 px and the smallest 8 px. On most menu pages the middle size is 19 to 22 px.
Change: nothing under 26.4 px at 1920 x 1080, letters on buttons included. Contrast is at least 5.2 to 1 on pages and 6.6 to 1 on signs. The signs have three sizes in the settings. Rows G8-19, G8-24.

**4. The play screen is full of switches.** 20 buttons stand on it. Eight of them are for settings, help and pause: zoom out, zoom in, sound, volume, full screen, help, language, pause. The volume slider is 16 px high. "0 OSKUSPUNKTI" stands there although there is nothing to spend.
Change: switches moved to the pause menu. Hunger shows when it matters, a star shows when there is something to learn. Rows G8-19, G8-22.

**5. The signs name buttons of two devices, and a row of dots hides which word belongs to which button.** "A / E · Hüppa", "I / View", "B / Y". The making page ends with "Vali A · Valmista või ehita LT/RT · Kategooria LB/RB · Vaheleht B · Tagasi".
Change: a picture of the button, only for the device used last, at the thing it belongs to. Row G8-22.

**6. The game knows the right tool and does not take it.** With the wrong tool it says "Vali kirves." or "Vali kirka." (game.js:349). Three hits need three presses.
Change: Simm takes the right tool. One press, or holding A, does the work. A switch in the settings brings the old rule back. Rows G8-04, G8-28.

**7. Every recipe is there from the start.** With the pickaxe chosen, the making page shows 127 words and numbers and 25 buttons. It does not say where a material can be found.
Change: recipes appear when they are known. The one for the goal stands first. Below it: "Korja oksi või raiu puud." The same page has 24 words and numbers. Rows G8-06, G8-07.

**8. People speak in capitals over the whole screen.** Bronkings says two sentences in capital letters, and the clearing disappears behind them. Picture: `browser_person.jpg`.
Change: a bubble beside the person, one short sentence in normal letters, the wish and the thanks in pictures. The bubble never covers the face of the one who speaks. Rows G8-14, G8-24.

**9. A mistake in building stays.** Walls can be broken with a loss. Everything else stays where it was put.
Change: lift, turn, move, put back, take apart, with all material back. Rows G8-12, G8-27.

**10. An empty page offers only the button that closes it.** In the empty bag and in the journal the frame stands on ×, because nothing else can be chosen there (game.js:165). A child who presses A closes what they have just opened. Pictures: `browser_bag.jpg`, `browser_journal.jpg`.
Change: the frame stands on the thing the goal needs. Everything can be reached with four directions, and the way back stands on the button that led away. Rows G8-08, G8-20.

**11. The night passes without a word.** After sleeping, 0.6 shows "HEA HOMMIK!" for four seconds.
Change: a morning card with what grew, what is ripe, what came back and a friend's gift. Its second button stops the game for today. Rows G8-11, G8-18.

**12. The mouse alone is not enough.** It aims and hits. Walking needs the keyboard at the same time, which the sources place at 9 to 12 years.
Change: a click on the ground walks there, a click on a thing goes there and does it. Row G8-21.

**13. The painted look brings a new problem.** The camera of the key art is closer, and its large trees stand in front of the clearing, so they can hide Simm. This is a finding from my prototype. In 0.6 the camera is further away and the trees are smaller on the screen.
Change: a tree in front of Simm turns see-through, and so does the corner with the hearts. Row G8-25.

Smaller things in 0.6, all with their rows in COVERAGE: the language list always opens on English, so a second A switches back (G7-27). A menu opened from the pause menu closes to the game (G7-27). The fire's button is half Estonian in English (G7-68). The pause menu does not return to the button it was left on (G7-82). The right stick scrolls faster on a faster computer (G7-82). Reduced motion stops only the title picture (G7-66).

## What is good in 0.6 and stays

- A clear yellow frame around the thing in focus.
- Large buttons in the pause menu.
- Ingredients with have and need.
- The clearing stands still while a window is open.
- After a defeat everything in the bag is still there.
- "Uus mäng" asks before it replaces an adventure.
- The measured routes need nothing but the controller.

## The same screens, measured

Controller, Estonian, 1920 x 1080. Counted by one rule for both: words, numbers and the letters on buttons. The prototype is a smaller game with one clearing, so its map and lists are shorter for that reason too.

| Screen | 0.6: words and numbers | 0.6: buttons | Prototype: words and numbers | Prototype: things to choose |
|---|---|---|---|---|
| Title, no saved game | 53 | 4 | 7 | 3 |
| First second of a new game | 93 | 20 | 9 | 0 |
| In front of Bronkings | 83 | 20 | 10 | 0 |
| Talk with Bronkings | 44 | 3 | 15 | 1 |
| Bag, empty | 32 | 7 | 28, with the first recipe | 7 |
| Journal, goals | 101 | 7 | 28 | 10 |
| Making, pickaxe chosen, fibre missing | 127 | 25 | 24 | 20 |
| Skills | 82 | 21 | 20 | 13 |
| Map | 30 | 7 | 13 | 1 |
| Pause | 44 | 10 | 10 | 4 |

| Measure | 0.6 | Prototype |
|---|---|---|
| Smallest letters | 8 px | 26.4 px |
| Fullest page I measured | 133 (building) | 48 (chest, in English, with a full bag) |
| Smallest thing to press | 16 px | 78 px, also where only the mouse can press |
| First pickaxe with everything in the bag | 10 presses, 5 for someone who knows the way | 4 presses |

A scripted player in the prototype gets from the title to Leina's carrots with 39 presses in 60 seconds, pauses for reading included. A child will need longer.

## PEGI 7: the content

Only PEGI gives a rating. The game design document names PEGI 7 as the aim and says that no official rating exists. The sentences in quotes are PEGI's own. The last column is my reading.

| In the game | PEGI's words | My reading |
|---|---|---|
| **The night.** At nightfall four figures appear, one on each side of Simm, and come closer (game.js:473). They have a human shape, sunken eyes, bared teeth and torn clothes. The source calls them "zombie", the game itself never names them. | PEGI 7: "In games rated PEGI 7 this can only be non-realistic or non-detailed violence." PEGI 12 names "non-realistic violence towards human-like characters". Minecraft Java Edition has a PEGI 7 for "non-realistic looking violence towards characters which, although human, are not very detailed". | PEGI's reason for Minecraft's 7 is that its figures are "not very detailed". The approved painted look adds detail. Human figures in that look move towards 12. **Needs a decision.** |
| **Hits.** Eight pale sparks. The creature disappears and leaves something behind. No blood. | "Very mild forms of violence (implied, non-detailed, or non-realistic violence) are acceptable for a game with a PEGI 7 rating." | Fits. Keep it. |
| **Defeat.** A dark screen with "Simm puhkab… Uus hommik. Kõik su asjad on alles." | the same sentence | Fits, and it is kinder than most games. Keep it. |
| **Fright.** It gets dark, and the warning comes in the same second as the figures. | "pictures or sounds that may be frightening or scary to young children" | Fits a 7. It can be gentler: a sign at dusk, before anything comes. The prototype has a sign for dusk. |
| **Daily wishes** (new, in the prototype) | "Pressure to play": daily quests and streaks "will be rated PEGI 7" since June 2026. "If players are punished by losing rewards or game status when they do not return in time, the game will be classified as PEGI 12". | The wishes follow the days inside the game, never the calendar. Nothing is lost by staying away. Keep that rule. |
| **Games of chance** | "If a game contains themes that prominently reference gambling, it gets a PEGI 12." Stardew Valley has a PEGI 12 for its casino. | There are none. Do not add any. |
| **Shop, paid extras, chat** | Paid random items: PEGI 16 or 18 since June 2026 | There are none. |

Proposals for the night:

- **Who comes at night.** I recommend creatures of moss and mist that melt away in the light of a fire or a torch. They fit the forest, the light becomes the way to deal with them, and nobody has to hit something that looks human. The rules of 0.6 can stay as they are: four of them, two hits, light and home protect.
- **A switch "Rahulik öö" (calm night)** in the settings: nothing comes at night. Parents know this idea from Minecraft's "Peaceful".

Both are proposals. Nothing of this is built.

## What building it taught me

- **A child who taps A all the time closes everything.** In my first version the morning card closed in the instant it opened, and Simm went back to sleep, day after day. Now a card takes no press for its first 0.6 seconds and a talk for 0.3 seconds. Any menu that opens by itself needs this.
- **Letters on buttons are easy to forget.** My own signs for LB and RB had 19.6 px until I measured them for this review. They have more than 26 px now, and a test watches it.
- **Larger signs need a test of their own.** With the largest signs in a small window, the good news lay on top of the goal. Fixed, with a test for three sizes in four windows.
- **The size setting reaches the signs in the clearing.** The pages of the bag keep their size.
- **A very wide window cut off Leina's head.** In 2560 x 1080 my first camera rule kept the width of the painting and lost the top. Now a wider window shows more at the sides. A test checks in six window shapes that Simm's whole head stays in the picture wherever he can walk.

## The order I suggest for the PC version

The prototype is Godot 4.7.2 like the PC version. The rules in `camp.gd` need no scene, read three data files and write nothing. Saves are not touched by any of this.

1. Letters, signs and button pictures: `ui/kit.gd`, `ui/hud.gd` (findings 3, 4, 5).
2. One goal with an arrow: `goal()` in `camp.gd`, the drawing in `ui/hud.gd` (finding 1).
3. Bag and making in one window with the answer on the page: `ui/window.gd`, `ui/pages.gd`, `status()` and `make()` in `camp.gd` (findings 2, 7, 10).
4. The right tool, and holding A: `take_tool()` in `camp.gd`, `demo/main.gd` (finding 6).
5. Talk in a bubble: `ui/hud.gd` (finding 8).
6. Lifting and taking apart: `camp.gd`, `yard.gd` (finding 9).
7. Morning card, and the pause before a card takes a press: `ui/window.gd`, `demo/main.gd` (finding 11).
8. Mouse alone and see-through trees: `demo/main.gd`, `demo/world.gd` (findings 12, 13).

## A test with one child

One child of 7 to 9 years, a parent in the room, the prototype on the PC, a controller, 20 minutes. No recording. One adult writes down numbers only.

Say: "This is a game about Simm. Show me how you play it." Do not help in the first five minutes.

| Write down | Good enough | If not |
|---|---|---|
| Minutes until the first pickaxe | 3 or less | The goal panel or the arrow is not understood. |
| How often the child asks "what now?" | 2 or less in 20 minutes | Look at which goal was open. |
| Wrong buttons, and which | the same one not more than twice | Change that button. |
| Was the morning card looked at? | yes, on the second morning | Longer pause, fewer pictures. |
| Does the child put something somewhere else after building it? | yes, without being told | The sign for lifting is not seen. |
| At the end: "What do you want to do next?" | the child names something | Add a goal there. |

With a second child, start with browser 0.6 and then the prototype, and with the first the other way round. Two children do not prove anything. They show the places where the signs fail.

## Decisions

For the user:

1. **Who comes at night:** creatures of moss and mist (my recommendation), the same figures in round and simple shapes, or no change. **Decided by the user on 28 December 2026: "Build moss creatures".** They are in GAME-008, the model is NIGHT-001. At about 08:20 UTC the user decided "Use in Windows 17". GAME-010 connects them to the big world for that build.
2. **"Rahulik öö" as a switch:** I recommend yes. It was part of the same question of 28 December and is in the settings of GAME-008, off at the start.

I have chosen these myself for the prototype. Each can be changed back:

- The right tool comes by itself, with a switch in the settings.
- Recipes appear when they are known, with a switch in the rules.
- Four tabs (bag with making and building, goals, skills, map). The design document has six.
- E does things, Tab and I open the bag.
- The torch stands in slot 5, as in the game. The painting shows a leaf there.
- A chest has 20 slots. In 0.6 it has no limit.

## Limits

- 0.6 was measured in headless Chromium at one size. Text drawn into the picture of the world was not counted.
- The prototype ran on Linux without a graphics card. How fast it runs on the PC is not known.
- The prototype leaves out thirst, monsters, fuel, water, fishing, caves, regions and saving. Adding them will add signs. The limits in the tests (26 px, at most 45 words in the texts of a page) are there to keep that in check.
- None of the changes was compared with a second solution for the same problem.

## Sources

Children: Nielsen Norman Group on [physical development](https://www.nngroup.com/articles/children-ux-physical-development/), [thinking and memory](https://www.nngroup.com/articles/kids-cognition/) and [usability problems](https://www.nngroup.com/articles/childrens-websites-usability-issues/).

Accessibility: Xbox guidelines [101 text size](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101), [102 contrast](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/102), [112 moving through menus](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/112), [114 context](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/114).

PEGI: [what the labels mean](https://pegi.info/what-do-the-labels-mean), entries for [Minecraft](https://pegi.info/search-pegi?q=minecraft) and [Stardew Valley](https://pegi.info/search-pegi?q=Stardew+Valley). Read on 25 Dec 2026.

Minecraft: wiki pages on [tutorial hints](https://minecraft.wiki/w/Tutorial_hints), [controls](https://minecraft.wiki/w/Controls), the [recipe book](https://minecraft.wiki/w/Recipe_book) and the [heads-up display](https://minecraft.wiki/w/Heads-up_display); Minecraft's own [guide for parents](https://www.minecraft.net/en-us/article/parents--guide-minecraft), read for DESIGN-001.

Other games: [TT Games on testing LEGO games](https://www.lego.com/cdn/cs/set/assets/blt493e62cc4d8fbfa5/bits_n_bricks_s01e09_tt_games_feature_and_transcript.pdf), [Iwata Asks: New Super Mario Bros. Wii](https://nintendo.com/en-gb/Iwata-Asks/Iwata-Asks-New-Super-Mario-Bros-Wii/Volume-1/5-Allowing-Novices-To-See-the-Ending-Too/5-Allowing-Novices-To-See-the-Ending-Too-210912.html), Stardew Valley's [version history](https://stardewvalleywiki.com/Version_History) and [quests](https://stardewvalleywiki.com/Quests). These four were read for DESIGN-001 to DESIGN-005.

Roblox: [proximity prompts](https://create.roblox.com/docs/ui/proximity-prompts) (no default key named there).
