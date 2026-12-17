# DESIGN-001 · A first expedition worth taking

Research and design report by the Claude production session (Fable), 17 December 2026. Answers Codex's dispatch at
`0914923`. Status: for review. Nothing here is implemented, and nothing here is a family decision.

Codex asked for this file at `coordination/research/DESIGN-001.md`. That path is outside Fable's write fence, so it is
here; Codex can copy it unchanged.

How to read the tags:

- **[Code]** a fact read in the browser 0.6 source at `0914923`, with file and line (`src/game.js:386`).
- **[Doc]** a fact from a project document, with file and line.
- **[PC, per Codex]** a fact about the separate PC adventure taken from Codex's brief. I could not verify it.
- **[Source]** a fact from an outside source, with the link beside it. A quote is short and verbatim.
- **[Inference]** my reading. It is not evidence.
- **[Arithmetic]** a figure computed from the rules in the code. It is not measured play.

## 1. The answer in short

On a first independent expedition an eight-year-old with a controller should be able to:

- **Notice** one next goal at a time, in words and an icon with a count; the cave's landmark from the road east; the
  camp's landmark on the way back; and, for any blocked recipe, what is missing and where it comes from.
- **Choose** how to prepare: the first skill point, which arrives at about the moment the pickaxe is made, shown as
  three concrete effects on this trip; and whether Nups comes along or stays at camp.
- **Make** the pickaxe and the torch from things lying within 4 tiles of the start, and after the trip a furnace and
  two iron bars for Bronkings.
- **Bring home** the forest crystal and enough iron ore for Bronkings, and hear Karjon and Bronkings react to it.

The browser 0.6 game already has almost every piece of this route. What stops it from working on its own is
guidance and safety, not content. The three highest ranked changes:

1. One "next step" line instead of two that disagree, and Karjon's cave clue kept after New Game.
2. No one-time find can be lost, and no repeatable recipe can quietly use up what the last journal step needs.
3. A soft "somewhere here" circle on the map after Karjon's clue, plus one landmark at each end of the road.

Section 6 ranks nine decisions with cost, risk, success measure and rollback. Section 7 joins them into one outbound
and return journey.

## 2. What I looked at, and what I did not

Looked at directly:

- The browser 0.6 source on Codex's branch at `0914923`: `src/model.js`, `src/game.js`, `src/i18n.js`, the tests in
  `tests/`, and `docs/GAME-DESIGN-DOCUMENT.md`, `docs/GAME-DESIGN-DATA.md`, `docs/browser-design-baseline.json`,
  `docs/MATTIAS-NEW-IDEAS.md`, `docs/MATTIAS-BOSS-CONCEPTS.md` and `coordination/AFTER_ART.md`. Read with git, not
  copied, not run.
- A full dependency trace of those files, made by a helper agent. Before committing I re-read every code and
  document line this report cites against the source and corrected the ones that did not match. Distances and node counts come from the code's own formulas over tile centres.
- Outside sources, found and read by three helper agents. Every quote below was fetched from its page. I re-checked
  twelve of them myself against the live page or the Steam news API: the A Short Hike developer interview, Xbox
  guideline 108, Littlewood v1.01 and v0.89, the Stardew Valley Mines and Skills pages and three changelog lines,
  and three Core Keeper patch notes. The gameaccessibilityguidelines.com pages could not be reached from this
  container, so their quotes are marked as not re-checked.

Not looked at:

- The PC adventure's source. It is not on either branch I can read, and `godot/scripts/camp.gd` at `0914923` is a
  scaffold with wood and stone only [Code, `godot/scripts/camp.gd:11`]. Everything about the PC build comes from
  Codex's brief and is tagged.
- Any real play. There are no play times, no observations of a child, and no record of adult hints. Codex owns PC
  timing and play checks.
- Mattias's boss drawing (`docs/concepts/mattias-bosses-20261125.png` is not in the snapshot).

## 3. SIMM today: the first expedition as the code defines it

### 3.1 Start state

- Simm owns the hand and the axe, with the hand selected; the bag has 20 slots; health 5, hunger and thirst 100;
  level 1; day 1 at time 0 [Code, `src/model.js:9`; `src/game.js:45`].
- Start tile (31,31), 2 tiles below the camp point [Code, `src/game.js:31`].
- Three branches and five pebbles lie 61 to 138 px from the start; the nearest herb plant is 3.4 tiles away
  [Arithmetic, from `src/model.js:188` and `src/game.js:91`].
- A day is 300 s of light and 60 s of night [Code, `src/model.js:82`; `src/game.js:508`]. Nups's meteor lands once day 1 passes 55 s
  [Code, `src/game.js:509`].

### 3.2 The chain to the first expedition

| Step | Needs | Where | Source |
|---|---|---|---|
| Fiber | 1 herb gives 3 fiber, by hand | herb plant 3.4 tiles away gives 3 herbs | `src/model.js:18` |
| Pickaxe | 3 wood, 3 stone, 1 fiber | workbench, 46 px round a point 2.3 tiles from the start | `src/model.js:20`; `src/game.js:218` |
| Torch | 2 wood, 1 fiber | workbench | `src/model.js:21` |
| Forest cave | owning pickaxe and torch; neither has to be held | (65,29), 34.8 tiles east, about 11 s of walking | `src/game.js:387 to 388` |

[Arithmetic] Pickaxe and torch together need 5 wood, 3 stone and 2 fiber: the 3 branches plus either one tree felled
with the axe (5 wood) or two more branches. Gathering, the fiber craft and the pickaxe give about 40 XP against the
35 needed for level 2, so the first skill point arrives at about the pickaxe.

Inside the forest cave [Code, `src/game.js:107 to 111, 366, 386, 812`]:

- six connected rooms; 5 iron ore and 5 copper ore nodes, 3 ore each at base; bats;
- a chest with 3 water and 2 cloth, and a chest with 4 iron ore and 1 crystal;
- the crystal pickup at the far end: 3 crystal and 55 XP, once, in whichever cave is entered first.

### 3.3 Guidance today

- **Karjon's clue is overwritten.** The start prompt says Karjon knows where the cave is [Code, `src/game.js:125`],
  but New Game replaces it at once with a welcome line [Code, `src/game.js:206`].
- **Two guidance lines disagree.** The quest button shows the first unfinished journal step [Code,
  `src/game.js:215`]. The tracker shows the pickaxe step, then the first unfinished friend request in data order,
  and only then the journal [Code, `src/game.js:581 to 584`]. Right after the pickaxe, the button asks for a torch
  and the tracker asks for Leina's 3 carrots.
- **The tracker already has counts.** The pickaxe step counts wood, stone, herb and fiber [Code,
  `src/model.js:215 to 218`]; a friend request shows each item with a count such as 0/3 [Code, `src/game.js:583`].
- **The map shows people, not the cave.** Camp, volcano, all six friends, the whale and Simm are marked from the
  start; the cave appears only after Simm comes within 160 px of it [Code, `src/game.js:506, 594`].
- **Journal step 4 and Karjon's greeting** both say the cave is far east, at the southern edge of the mountains
  [Doc, `docs/GAME-DESIGN-DATA.md:150`; Code, `src/model.js:175`]. Karjon's task adds that the cave needs the
  pickaxe and the torch.
- **The torch gives no light.** Darkness is a fixed overlay, 0.25 in caves and 0.35 at night [Code,
  `src/game.js:867`]. The GDD asks for real torch light [Doc, `docs/GAME-DESIGN-DOCUMENT.md:29, 123`]. A held torch does
  scare enemies within 110 px [Code, `src/game.js:469`].

### 3.4 Failure today

- **Defeat costs nothing.** Simm wakes at camp the next morning with full health, hunger and thirst; nothing is lost;
  hostiles go home and stay calm for 12 s [Code, `src/game.js:471 to 472`; `src/model.js:213`].
- **A full bag can lose finds for good.** Anything that does not fit falls to the ground and expires after 600 s of
  world time [Code, `src/model.js:4, 86`]. The crystal pickup marks itself found before adding the crystals
  [Code, `src/game.js:386`]; so does Nups's greeting with its 6 star metal [Code, `src/game.js:391`].
- **Friend requests are safe.** A request pays once, and refuses to pay if the reward does not fit [Code,
  `src/model.js:179`].

### 3.5 Friends today

| Friend | Distance from start | Wants | Gives | Reachable before the cave |
|---|---|---|---|---|
| Leina | 3.8 tiles | 3 carrots | 4 herbs, 8 wood | yes, after a garden and a 180 s crop |
| Bronkings | 4.0 | 2 iron bars | 2 crystal, 3 copper bars | no, iron comes from caves |
| Karjon | 10.7 | 3 bones | 2 frost shards, 10 wood | from night zombies or skeletons |
| Anyo | 26.2 | 2 crystal | 4 star metal, 3 magic flowers | no, crystal comes from caves |
| Diego | 61.5 | 5 berries | 5 bananas, 6 fiber | yes, a long walk south |
| Salty | 138.7, with 2 jumps | 3 fish | 3 iron bars, 5 water | needs the rod and a long walk |

Sources: [Code, `src/model.js:171 to 178`]; distances [Arithmetic]. After a request is done the friend says only a
generic line [Code, `src/game.js:605`].

### 3.6 Skills and Nups today

- 13 skills in four branches; each level needs 35 times the current level in XP [Code, `src/model.js:61 to 78`].
- **Clever crafter rank 1 saves almost nothing early.** The discount rounds up, `ceil(cost x 0.9)` [Code,
  `src/game.js:217`], so the pickaxe, torch and furnace wood cost the same; only the furnace stone drops from 12 to 11
  [Arithmetic].
- **Star inventor does not slow predators more.** The rank changes the slow in `moveEnemy` [Code,
  `src/game.js:475`], but wolves, bears, skeletons and trolls use a fixed 0.45 [Code, `src/game.js:645`].
- **Nups.** Greeting the meteor gives 6 star metal and 35 XP; B on the controller toggles follow and wait; a following
  Nups slows enemies within 100 px [Code, `src/game.js:391, 394 to 399, 474`].

### 3.7 The road east

[Arithmetic] The flat corridor from camp east (rows 27 to 30, columns 30 to 66) passes, in order: Karjon at (40,26),
a wolf home at (40,32), Nups's meteor at (45,27), Anyo at (56,28) and the cave at (65,29). The wolf's chase trigger
(150 px) covers the corridor; Simm walks at 105 px/s and a chasing wolf at 73, so Simm can outrun it [Code,
`src/model.js:157 to 159`; `src/game.js:97, 645`].

### 3.8 The PC adventure, as Codex describes it

[PC, per Codex] It starts with hand and axe; supports six friends and eight journal milestones; has a workbench, a
pickaxe and torch gate, two six-room caves sharing a one-time crystal reward, rowing and a whale. Its current tests
shorten some travel and combat. Real play times and adult hints are unknown. This matches the browser structure
above. Whether the PC build kept the browser's two guidance lines, the crystal order, the torch's missing light and
the 600 s expiry is not known to me; section 9 lists these as checks for Codex.

### 3.9 Resource deadlocks

| # | Resource | Supply | Needs | How it locks | Source |
|---|---|---|---|---|---|
| 1 | Crystal | pickup 3 + forest chest 1 + volcano chest 2 + Bronkings 2 = 8 | Anyo 2 + beacon 2 + Star home 3 = 7 | Crystal lamps cost 1 each, without limit. Two lamps make 9 needed against 8; Anyo, the beacon (last journal step) or the Star home becomes impossible | `src/game.js:386, 812`; `src/model.js:41, 54, 173, 176, 255` |
| 1a | Crystal, full bag | 5 | 7 | The pickup is marked found first; with a full bag its 3 crystals fall, expire after 600 s and never return | `src/game.js:386` |
| 2 | Star metal | Nups 6 + Anyo 4 + volcano chest 2 = 12 | beacon 4 | Nests cost 2 each, without limit. The fifth nest blocks the beacon; without Anyo's reward the third does | `src/model.js:41, 59`; `src/game.js:391` |
| 3 | Copper | 10 copper nodes over the two caves: 15 bars at base, up to 30 with Forest friend; + Bronkings 3 = 18 to 33 | beacon 2, copper pickaxe 2 | Desk and crystal lamps cost 1 each, without limit; at base yield the fifteenth lamp blocks a need | `src/model.js:25, 41, 51, 54`; `src/game.js:107 to 111` |
| 4 | Iron | forest cave 19 ore; volcano 93 + 19; Salty 3 bars; skeletons 1 ore each per 720 s | 12 bars for the first set of uses | Not a hard lock: skeletons return. The forest cave alone does not cover the first set | `src/game.js:97, 416`; `src/model.js:222` |
| 5 | Any one-time find | | | Every overflow drop expires after 600 s | `src/model.js:4, 86` |

Not deadlocks, but worth knowing: three daytime rests finish "Three starry nights", because resting adds a night
whatever the hour [Code, `src/game.js:808`]; the whale gives a pearl and 20 XP every time with no cap [Code,
`src/game.js:611`]; and the bucket, if added as specified, takes 10 of the forest cave's 19 iron ore (section 8).

### 3.10 Stale documents and tests

- `README.md:106` lists magic flowers among the three helpers' requests; the code's trader, Salty, wants fish.
  `README.md:125, 138` and `src/index.html:6` give control hints that differ from the code's mapping.
- `tests/fresh-journey.mjs` builds outdoor walls that 0.6 removed and walks to an old crystal position; it is not in
  the 0.6 test list [Doc, `docs/e2e-results-v06.txt`]. It cannot serve as the empty-bag baseline.

## 4. Evidence from comparable games

Four games were chosen for the lenses in `AFTER_ART.md`: A Short Hike (routes and landmarks), Littlewood (requests and
town), Stardew Valley (crafting, friends, failure), Core Keeper (gear, skills, gates). Accessibility guidance and child
usability research are added because the player is eight.

### 4.1 Progression: what makes the next outing worth taking

- [Source] A Short Hike gives the goal in the first scene: the island has "no cell service outside of the island's
  peak" (GDC Vault narrative review, https://media.gdcvault.com/gdc2024/GNR/Papers/Copas+GNR+-+A+Short+Hike.docx.pdf).
  The summit by the usual route needs "at least seven feathers"
  (https://en.wikipedia.org/wiki/A_Short_Hike), and feathers come from exploring, helping and buying.
- [Source] Its developer: "In some cases, I'd just use collectables to draw players towards new areas of the map."
  (https://www.gamedeveloper.com/disciplines/road-to-the-igf-adam-robinson-yu-s-i-a-short-hike-i-, re-checked).
- [Source] Littlewood request rewards open places: "+Added Rope (New Tool, acquired from doing Willow's 1st page of
  requests. Allows you to go into the Well.)" (https://store.steampowered.com/news/app/894940/view/2412159905932587497).
- [Source] Stardew Valley Community Center rooms repair the bridge, the minecarts and the greenhouse
  (https://stardewvalleywiki.com/Bundles).
- [Source] Core Keeper (fan wiki): "There is currently only one solid gate to progress: defeating the first 3 bosses",
  which "can be attempted in any order" (https://corekeeper.atma.gg/en/Progression_guide_for_items_and_bosses).
- [Inference] In all four, the reward of an outing is something that opens the next one. SIMM's forest crystal
  currently opens nothing at once; its users (Anyo, the beacon) are later.

### 4.2 Level design and wayfinding: getting back to camp

- [Source] A Short Hike's developer: "I wanted getting lost to be part of the gameplay" and "I tried to create
  interesting landmarks that would pique people's curiosity" (Game Developer link above, re-checked). He also "had to
  design around the player going the exact opposite of the obvious route"
  (https://blog.playstation.com/2021/08/05/crafting-a-tiny-open-world-a-look-behind-the-scenes-at-the-creation-of-a-short-hike/).
- [Source] A study of its navigation notes the camera is "always pointing somewhat towards the center of the mountain"
  (https://cs.wellesley.edu/~pmwh/mvmap/papers/open_world_elements/open_world_elements.html).
- [Source] Breath of the Wild's level design talk at CEDEC 2017 (not GDC) describes large triangles that "serve as
  visual markers" and rewarding places placed to be visible from each tower (Famitsu,
  https://www.famitsu.com/news/201708/31140870.html; English summary,
  https://gist.github.com/idbrii/e39fe96279aa1670319bfa521d907399).
- [Source] Core Keeper's Core gives "the approximate compass direction" to bosses (fan wiki,
  https://corekeeper.atma.gg/en/The_Core); version 1.0 added "Waypoints. These are a new method to teleport through
  the world." (https://store.steampowered.com/news/app/1621690/view/5875595438705775228).
- [Source] Stardew Valley's Mines: "After every 5 floors, an elevator will be available, allowing access to that floor
  at any time." (https://stardewvalleywiki.com/The_Mines, re-checked).
- [Inference] Landmarks plus a way back that does not need a perfect memory. Section 5 shows that too much pull and
  no map both failed.

### 4.3 Crafting and economy: why is a recipe blocked

- [Source] Minecraft's recipe book fills the crafting grid for the chosen recipe and marks missing supplies
  "highlighted in red" (https://www.minecraft.net/en-us/article/how-craft). Java added it in 2017 as "guiding your
  way" (https://www.minecraft.net/en-us/article/minecraft-snapshot-17w14a).
- [Source] Stardew Valley 1.4: "Pointing at an inventory item needed for a bundle now makes the Junimo bundle button
  pulsate." (https://www.stardewvalley.net/stardew-valley-1-4-update-full-changelog/).
- [Source] Stardew Valley crafting recipes "are gained by leveling up skills, completing special orders, purchased
  from merchants" and from friendship (https://stardewvalleywiki.com/Crafting).
- [Source] Core Keeper (fan wiki): each workbench tier "Also includes all crafting recipes from" the one before, and
  benches next to chests "can draw materials directly from them" (https://corekeeper.atma.gg/en/Copper_Workbench).
  SIMM already draws from chests within 120 units [Doc, `docs/GAME-DESIGN-DOCUMENT.md:99`].
- [Source] Littlewood v1.01: "I got a lot of feedback after the 1.0 launch about how grind-heavy the mid game can
  be." (https://store.steampowered.com/news/app/894940/view/3667572003475606603, re-checked).
- [Inference] Showing what is missing is common; showing where it comes from is the step SIMM lacks. Red alone is not
  enough (section 4.8).

### 4.4 Friends: why remember an NPC

- [Source] Littlewood: fulfilling requests "will earn you their hearts and unlock new relationship paths"
  (https://store.steampowered.com/app/894940/Littlewood/). A line appears when "you have built the Museum", and a gift
  line points to the next place: "Have you ever wanted to explore the Well?" (fan wiki,
  https://littlewood.fandom.com/wiki/Willow/Dialogue). Mail arrives at heart levels
  (https://store.steampowered.com/news/app/894940/view/2411028931157733852).
- [Source] Littlewood v0.89: "TALKING TO TOWNSFOLK/NPCS NO LONGER COSTS ENERGY"
  (https://store.steampowered.com/news/app/894940/view/2600199781649379319, re-checked).
- [Source] Stardew Valley: "Each heart is 250 friendship points", with weekly gift limits shown "by the checkboxes in
  the social tab" (https://stardewvalleywiki.com/Friendship).
- [Source] A Short Hike's ending recap is "dictated by the side quests you've completed" (GDC Vault review above). A
  character there hints at "another path up on the dark side of the mountain" (fan wiki,
  https://ashorthike.fandom.com/wiki/Characters).
- [Inference] The cheap and strong pattern is a friend who reacts to what you finished and points to a new place. The
  expensive pattern (points, hearts, gift limits) is a poor fit for a first expedition.

### 4.5 Quest feedback: what if a quest is interrupted

- [Source] Xbox Accessibility Guideline 109: objectives can be reviewed at any time, with optional hints and
  waypoints, and progress such as "15/20"
  (https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/109).
- [Source] Stardew Valley 1.6: "Daily billboard quests now have a more informative tracker notification when you make
  progress on them." (https://www.stardewvalley.net/stardew-valley-1-6-update-full-changelog/).
- [Source] Stardew Valley 1.4: "Dismissing a quest letter no longer discards the quest."
  (https://www.stardewvalley.net/stardew-valley-1-4-update-full-changelog/, re-checked).
- [Source] Littlewood keeps tasks in four places: request pages at each villager's desk, Personal Goals at your own
  desk, a Quest Board and Town Wishes at the office (Steam news and fan wiki, links in section 5). Patches added
  reminders such as "+Laura checks to make sure you build the Quest Board"
  (https://store.steampowered.com/news/app/894940/view/2415533798137253007).
- [Source] Core Keeper 1.2.1.0 (May 2026): "Updated some of the Core's dialogues to better explain the next tasks for
  the player." (https://store.steampowered.com/news/app/1621690/view/1832065502808276, re-checked).
- [Inference] One place that always says what is next, with a count, and that never loses state.

### 4.6 Skills and Nups: which skill changes the way I play

- [Source] Stardew Valley professions are chosen "At level 5 and level 10", and the Statue Of Uncertainty lets players
  change them (https://stardewvalleywiki.com/Skills, re-checked).
- [Source] Core Keeper (fan wiki): "Every 5th level unlocks a skill point" and "Allocated points can be reset and
  reallocated at any point" (https://corekeeper.atma.gg/en/Skills). Version 1.0 "Reduced the amount of hits required to
  max out the mining skill" (Core Keeper 1.0 link above, re-checked).
- [Source] A Short Hike has no skill tree; golden feathers raise climbing and flight, and NPCs teach movement
  (GDC Vault review above).
- [Inference] A first pick should show its effect in numbers the child will see on this trip, and should be undoable
  once. No source found covers a companion like Nups directly.

### 4.7 Combat and failure

- [Source] A Short Hike: "There is no fall damage, we cannot die, and there's no time limit"
  (https://mechanicsofmagic.com/?p=55267). Falling can "lose progress (it'll never take you long to get back to where
  you were)" (https://www.nintendolife.com/reviews/switch-eshop/a_short_hike).
- [Source] Littlewood replaces combat with mild hazards; "passing out will just give you a bit less energy"
  (https://www.nintendolife.com/reviews/switch-eshop/littlewood).
- [Source] Minecraft's Parents' Guide suggests setting a child's world "to Peaceful", while they can "still explore,
  build" (https://www.minecraft.net/en-us/article/parents--guide-minecraft).
- [Source] TT Games, makers of the LEGO games, name their audience as "generally 6-12 year-old boys and girls" and
  reject games where "within the first 20 seconds you're either killed or you just find it really too tough" (LEGO
  podcast transcript,
  https://www.lego.com/cdn/cs/set/assets/blt493e62cc4d8fbfa5/bits_n_bricks_s01e09_tt_games_feature_and_transcript.pdf).
- [Source] Xbox Accessibility Guideline 108: "younger players... might also need to use a lower difficulty setting",
  with difficulty changeable at any time without losing progress
  (https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/108, re-checked).
- [Inference] SIMM's free defeat already matches this evidence. What it lacks is a calmer setting the family can pick.

### 4.8 Accessibility and reading for an eight-year-old

- [Source] XAG 107: no required simultaneous presses, long holds ("2-3 seconds or more"), rapid repeated presses or
  two sticks at once; full remapping
  (https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/107).
- [Source] XAG 101: console text at least "26 px at 1080p"
  (https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101). XAG 103: "Color alone
  should never be used to represent information." (/103). XAG 106 lists "very young players (who can't read)"
  (/106). XAG 116: "a younger player who can't read might need time to get a parent" (/116).
- [Source] XAG 114 sets critical UI text at no more than "seven to nine years of school" (/114). [Inference] That is
  above an eight-year-old's level, so it is a ceiling for SIMM, not a target.
- [Source] Game Accessibility Guidelines, not re-checked by me: "Holding requires much greater motor ability than
  pressing"
  (https://gameaccessibilityguidelines.com/avoid-provide-alternatives-to-requiring-buttons-to-be-held-down/); reinforce
  text with visuals or speech
  (https://gameaccessibilityguidelines.com/ensure-no-essential-information-especially-instructions-is-conveyed-by-text-alone-reinforce-with-visuals-and-or-speech/).
- [Source] Nielsen Norman Group: children skip long instructions; for games, state "the goal of a game... and how to
  achieve it"; pair numbers with icons (https://www.nngroup.com/articles/childrens-websites-usability-issues/,
  https://www.nngroup.com/articles/kids-cognition/). These tests used websites and apps, not controllers.
- [Inference] Each guidance line should be short, carry an icon and a count, and survive without reading.

## 5. Counterexamples and poor fits

Documented cases where guidance, gates or penalties went wrong:

1. **Too much pull.** Breath of the Wild first placed towers as points with routes between them; playtesters felt
   "they were being guided, that the game was too linear", and the team moved to "gravity" placement (Famitsu and
   English summary, section 4.2). A waypoint line from camp to the cave would repeat this.
2. **No map at all.** A player of A Short Hike: "There's no map, so I found myself wandering around lost", and the game
   "fizzled out" (https://shkspr.mobi/blog/?p=35470). Another asked for "a map or quest list"
   (https://adamgryu.itch.io/a-short-hike/devlog/157605/version-17-frequently-asked-features).
3. **Tasks spread over four places.** Littlewood's request pages, personal goals, quest board and town wishes, and the
   patches that later added reminders (section 4.5). [Inference] The patches read as fixes for missed systems; the
   notes do not say so.
4. **Grind and talking costs.** Littlewood cut mid-game costs in v1.01 and removed the energy cost of talking in v0.89
   (section 4.3 and 4.4).
5. **Harsh failure.** Stardew Valley players lost items and elevator floors on passing out; 1.4 made "Collapsing in the
   mine no longer makes you forget levels" and 1.6 "You can no longer lose more than three items." (1.4 and 1.6
   changelogs, re-checked). Core Keeper added a Casual character that "Keeps inventory after death", "Perfect for new
   players" (https://store.steampowered.com/news/app/1621690/view/1831432155579482, re-checked).
6. **Missing guidance.** A Core Keeper player in 2023: "it just tells me to touch the wall"
   (https://steamcommunity.com/app/1621690/discussions/0/3803903461253116855); the Core's dialogue was rewritten in
   2026 (section 4.5).
7. **Too hard for young players.** Nintendo's New Super Mario Bros. director: less skilled players "couldn't get past
   the World 3 boss, so they gave up and stopped playing", which led to the Super Guide in the Wii game; Miyamoto did
   not want it offered from the start
   (https://nintendo.com/en-gb/Iwata-Asks/Iwata-Asks-New-Super-Mario-Bros-Wii/Volume-1/5-Allowing-Novices-To-See-the-Ending-Too/5-Allowing-Novices-To-See-the-Ending-Too-210912.html).
8. **Physical input demand.** Mario Party, "marketed to children between the ages of 7 - 13", caused blisters from
   rapid stick rotation; Nintendo provided gloves
   (https://ag.ny.gov/press-release/2000/nintendo-address-effects-video-game-children).

Poor fits for SIMM, with the reason:

- **Littlewood's spatial requests** ("AWAY from" a building, "within 16 spaces"): a layout puzzle that needs range
  reading an eight-year-old does not have yet. [Inference]
- **Stardew Valley's friendship points and weekly gift limits**: bookkeeping with no first-expedition payoff.
- **Stardew Valley's two-day tool upgrade wait**: SIMM already has a three-day house order; a second waiting system on
  the first trip would stall it.
- **Core Keeper's boss gates**: Mattias's bosses belong late (section 8), not on the first trip.
- **A Short Hike's missing map**: SIMM already has a map; removing it would trade a known aid for a documented
  complaint.

## 6. Ranked decisions

Cost is my estimate in three sizes: **S** is a data or text change plus a test, **M** is a small system or UI change,
**L** needs new art or a new system. Codex owns real estimates. Each decision says whether it changes a 0.6 rule
(**rule change**), fixes a 0.6 inconsistency (**fix**) or adds to 0.6 (**addition**), so the browser baseline stays
traceable.

| Rank | Area | Decision | Kind | Cost | Main risk |
|---|---|---|---|---|---|
| 1 | Quest feedback and progression | One next-step line with icon and count; Karjon's clue kept | fix and rule change | S to M | too much pull |
| 2 | Crafting and economy | No one-time find can be lost; no repeatable recipe can use up the beacon's needs | fix and rule change | M | save migration |
| 3 | Wayfinding | Karjon marks a soft circle on the map; one landmark at each end of the road | addition | M (art) | a circle that reads as a pin |
| 4 | Crafting | Each missing ingredient shows where it comes from | addition | S | text length |
| 5 | Skills and Nups | First skill point previewed against the trip and changeable once; two skill fixes | fix and addition | S to M | analysis paralysis |
| 6 | Friends | Each finished request changes what the friend says and one visible thing | addition | M | translation and art load |
| 7 | Progression | The first trip closes a loop at home: furnace, Bronkings, copper pickaxe | rule change (order only) | S | none found beyond rank 1 |
| 8 | Combat | Keep the free defeat; add a calm wilds setting | addition | S to M | less tension for older players |
| 9 | Accessibility | No required hold in the whale game; check text size and remapping in the PC build | addition | S to M | none found |

### Decision 1 · One next step (quest feedback and progression)

- **Current:** two lines disagree after the pickaxe; Karjon's clue is overwritten on New Game; the tracker's counts
  appear only for friend requests (section 3.3).
- **Evidence:** XAG 109 (objective reminder, counts); Stardew 1.6 tracker notices; Core Keeper's 2026 dialogue rewrite;
  NN/g on stating the goal (sections 4.5, 4.8). Counterexample: Littlewood's four lists.
- **Change:** one tracker, fed by the journal. A friend request takes over only when Simm already carries everything it
  needs ("Bronkings: iron 2/2, bring it to him"). Each step is one short sentence, an item icon and a count ("Wood
  3/5"). Journal step 4 is renamed "Ask Karjon about the cave" until Karjon has spoken, then "Find the forest crystal".
  The start toast stays after New Game. After a defeat or a reload the same line shows again. Steps that need an
  expedition item stay in the journal's friends list with their counts and are not pushed as the main goal.
- **Cost:** S to M (tracker order, two strings per step in English and Estonian, one test).
- **Risks:** the line pulls too hard (BotW counterexample). Mitigation: the line names a person or a place, never a
  direction arrow.
- **Dependencies:** none beyond the journal data.
- **Success measure:** in a first session with no adult hint, the child can say what the next goal is at any moment
  asked, and starts it within 60 s; the button and the tracker never show two different goals (scripted check over
  every journal step and every friend state).
- **Rollback:** a rule flag restores the 0.6 order (`trackedQuest` in `src/game.js:581 to 584`).

### Decision 2 · Nothing found is lost, nothing needed is used up (crafting and economy)

- **Current:** deadlocks 1 to 5 in section 3.9.
- **Evidence:** Stardew's and Core Keeper's later softening of item loss (section 5, item 5); XAG 108 on not losing
  progress.
- **Change, in order of value:**
  1. One-time rewards (the cave crystal, the four cave chests, Nups's greeting) go into a "found things" box at camp
     when the bag is full, and that box never expires. The crystal pickup is marked found only after its crystals are
     in the bag or the box.
  2. Nups has one nest (it is Nups's home). A second nest recipe stays hidden while one exists.
  3. After his request, Bronkings will trade 2 iron bars for 1 crystal, any number of times. Iron is renewable through
     skeletons, so crystal becomes renewable slowly; lamps stay as they are.
  4. When a recipe would leave less than the beacon needs, its detail panel says so in one line ("You need 2 crystal
     for the star beacon. You have 3.").
- **Cost:** M (a new box with a save field, one trade, one recipe limit, one warning line).
- **Risks:** save migration for the box (old saves start with an empty box); the trade changes economy pacing.
- **Dependencies:** a chest model and its save handling, which exist.
- **Success measure:** scripted checks: with a full bag, every one-time reward is still recoverable after 30 minutes of
  world time; no sequence of lamp, nest and house crafts can make the beacon impossible (search over the recipe graph
  with the supply counts in section 3.9).
- **Rollback:** each of the four parts has its own flag; the box keeps its contents if the flag is turned off, and the
  items move to the bag when there is space.

### Decision 3 · A soft circle and two landmarks (level design and wayfinding)

- **Current:** the cave appears on the map only within 160 px; Karjon's directions exist only as words; the cave is 35
  tiles from camp.
- **Evidence:** A Short Hike landmarks and camera; BotW gravity placement; Core Keeper's approximate direction; the
  counterexamples of too much pull and no map (sections 4.2 and 5).
- **Change:** after Karjon's clue, the map shows a soft circle round the cave's area, not a pin; discovery replaces it
  with the pin, as today. In the world, one tall landmark marks the cave mouth (for example a pale rock with a crystal
  glint at the mountain's southern edge), seen from Karjon's spot; and a column of camp smoke from the camp fire is
  visible on the road back. No route line, no arrow.
- **Cost:** M (one map marker type, two landmark assets and their placement; the assets are Codex's art track).
- **Risks:** the circle reads as a pin if it is too small. Mitigation: a radius of about 6 tiles.
- **Dependencies:** Karjon's dialogue state (decision 6), Codex's art.
- **Success measure:** the child reaches the cave after Karjon's clue and walks back to camp without an adult hint and
  without opening the map more than twice each way.
- **Rollback:** the circle and landmarks are data entries; removing them restores 0.6.

### Decision 4 · Missing and where (crafting)

- **Current:** the recipe detail shows carried, stored and needed amounts [Doc, `docs/GAME-DESIGN-DOCUMENT.md:137`],
  but not where a missing item comes from.
- **Evidence:** Minecraft's recipe book, Stardew's pulsing bundle button (section 4.3). Red alone fails XAG 103.
- **Change:** each missing ingredient gets one "where" line with icons: "Fiber: make by hand from a herb", "Iron bar:
  furnace, from 2 iron ore. Ore: forest cave". The missing amount is shown as a count and a symbol, not by colour.
- **Cost:** S (one short line for each of the 27 materials used in recipes, in two languages, and one UI line).
- **Risks:** long lines on small screens. Mitigation: one line per ingredient, icon first.
- **Dependencies:** none.
- **Success measure:** with a controller and no help, the child finds a missing ingredient's source and makes the
  recipe once.
- **Rollback:** hide the line.

### Decision 5 · A first skill point that changes the trip (skills and Nups)

- **Current:** the first point arrives at about the pickaxe; Clever crafter rank 1 saves 1 stone on the furnace and
  nothing else early; Star inventor does not affect predators (section 3.6).
- **Evidence:** Stardew professions and the statue that changes them; Core Keeper's resettable points; XAG 108 on
  changing difficulty without losing progress (section 4.6).
- **Change:** when the first point arrives, the skills tab opens on three cards, each with one sentence about this
  trip: Forest friend ("each ore rock gives 4 instead of 3"), Brave adventurer ("6 hearts instead of 5, and a harder
  hit"), Star inventor ("Nups slows the wolf and bats more"). Clever crafter shows its true saving ("the furnace costs
  11 stone instead of 12"). The first point can be changed once, by resting in the tent. Fix the predator slow so the
  Star rank applies.
- **Cost:** S to M (a card view over the existing tree, one reset flag, one code fix).
- **Risks:** a forced choice at a bad moment. Mitigation: "Later" is the default button; the point stays free.
- **Dependencies:** none.
- **Success measure:** two children (or one child on two runs) pick different first skills and both finish the trip;
  no first pick is needed to finish it (AFTER_ART's measure).
- **Rollback:** the card view is a presentation layer over the 0.6 skill tree; turning it off restores the tab.

### Decision 6 · Friends remember (NPC relationships)

- **Current:** one generic line after a request [Code, `src/game.js:605`].
- **Evidence:** Littlewood's event lines and tools that open places; A Short Hike's recap and hint characters
  (section 4.4).
- **Change:** each friend gets two new lines: one that names what Simm brought, and one lead to a new place or person.
  The leads form a chain: Karjon (the cave) to Bronkings (iron) to Anyo (crystal) to Salty (fish, far east) to the
  whale. One visible change per friend, kept small: the iron bar on Bronkings's anvil, flowers in Leina's patch.
  Karjon also reacts to the found crystal even before his bones request is done. No second payment (the 0.6 rule
  stays).
- **Cost:** M (12 lines in two languages, six small world states; the props are Codex's art track).
- **Risks:** translation load; props that need art before the family's visual acceptance. Mitigation: ship the lines
  first, the props later.
- **Dependencies:** decision 1 (the lead feeds the tracker), decision 3 (Karjon's clue).
- **Success measure:** the next conversation after a finished request names the finished task; scripted check that no
  friend pays twice across save and reload.
- **Rollback:** dialogue keys fall back to the 0.6 generic line.

### Decision 7 · Close the first loop at home (progression)

- **Current:** the crystal's users are later (Anyo, the beacon); the tracker sends Simm to Leina's carrots after the
  pickaxe.
- **Evidence:** request rewards that open the next place in Littlewood and Stardew (section 4.1).
- **Change:** order only, no new data. After the cave, the tracker suggests the furnace and Bronkings (2 iron bars from
  4 of the 19 ore just found). His reward of 3 copper bars makes the copper pickaxe (2 copper) possible the same
  evening, the first visible tool upgrade. Leina's carrots stay available as a side request in camp.
- **Cost:** S (tracker order).
- **Risks:** covered by decision 1.
- **Dependencies:** decision 1.
- **Success measure:** the child makes the copper pickaxe in the same session as the first trip.
- **Rollback:** the 0.6 tracker order.

### Decision 8 · Keep the soft defeat, add calm wilds (combat)

- **Current:** defeat costs nothing (section 3.4); wolves and night zombies are the only threats on the first route.
- **Evidence:** A Short Hike, Littlewood, Minecraft Peaceful, LEGO's 20 seconds, XAG 108; Stardew's and Core Keeper's
  later softening (sections 4.7 and 5).
- **Change:** keep the 0.6 rule. Add a "calm wilds" option in the pause menu, off by default, changeable at any time:
  predators do not chase and night zombies do not spawn. The defeat message adds one line about what to do next ("Your
  things are safe. The cave is east of camp."). Teach the torch's scare effect in Karjon's clue ("Hold up your torch
  and the wolf keeps away").
- **Cost:** S to M.
- **Risks:** older players find it too easy. Mitigation: it is off by default.
- **Dependencies:** none. Mattias's bosses (section 8) would need their own calm rule later.
- **Success measure:** after a defeat, the child resumes the same goal without an adult explaining what happened.
- **Rollback:** remove the option.

### Decision 9 · No required hold, readable text (accessibility)

- **Current:** the whale game needs RT held to keep a marker up [Doc, `docs/GAME-DESIGN-DOCUMENT.md:215`]; the bow
  already has a tap alternative on X [Doc, `docs/GAME-DESIGN-DOCUMENT.md:121`].
- **Evidence:** XAG 107 and 116; the hold guideline; Mario Party's injuries (sections 4.8 and 5).
- **Change:** a tap mode for the whale game (each tap lifts the marker). Codex checks in the PC build: text at least
  26 px at 1080p, remapping, button prompts after a remap, and no information by colour alone.
- **Cost:** S to M.
- **Risks:** none found.
- **Dependencies:** none.
- **Success measure:** every step of the journey in section 7 can be done with presses only, no hold over 1 s.
- **Rollback:** the hold mode stays the default if the family prefers it.

## 7. One outbound and return journey: Karjon's cave

### 7.1 Starting state

New Game, day 1, time 0: hand and axe owned, hand selected, empty 20-slot bag, 5 health (section 3.1). The start
toast names Karjon (decision 1).

### 7.2 Route, clues and counts

| Stage | Where | What the child notices | Clue (tracker line) | Counts | Controller |
|---|---|---|---|---|---|
| 1 Gather | spawn, within 4 tiles | branches and pebbles with small markers [Code, `src/game.js:853`] | "Wood 0/5" | 3 branches, 5 pebbles, 1 herb plant (3 herbs) | A picks up; LB/RB to the axe for a tree; A or RT chops |
| 2 Fiber | anywhere | the hand recipe | "Make fiber from a herb" | 1 herb gives 3 fiber | View opens the menu; LB/RB to Crafting; A makes it |
| 3 Bench | bench, 2.3 tiles | the pickaxe and torch rows | "Pickaxe: wood 3/3, stone 3/3, fiber 1/1" | pickaxe 3 wood, 3 stone, 1 fiber; torch 2 wood, 1 fiber | A makes one |
| 4 First choice | bench | the skills tab with three cards (decision 5) | "Choose a skill, or later" | 1 point | stick and A, or B for later |
| 5 Karjon | (40,26), 10.7 tiles east | Karjon by the road | "Ask Karjon about the cave" | | A talks |
| 6 Road east | corridor rows 27 to 30 | the wolf near (40,32); Nups's meteor at (45,27); Anyo at (56,28); the cave landmark (decision 3) | "Find the forest crystal" | | LB/RB to the torch near the wolf; B tells Nups to follow or wait |
| 7 Cave mouth | (65,29), 34.8 tiles | the map circle becomes a pin | "Find the forest crystal" | | A enters |
| 8 Six rooms | forest cave | ore rocks, bats, two chests, the light ring at the exit | "Find the forest crystal" | 5 iron rocks (15 ore), 5 copper rocks (15 ore), chests: 3 water, 2 cloth, 4 iron ore, 1 crystal | LB/RB to the pickaxe; A or RT mines; A opens chests |
| 9 Crystal | far room | the glow | "Bring the crystal home" | 3 crystal, 55 XP | A picks up |
| 10 Way back | exit to camp, 35 tiles west | the camp smoke (decision 3) | "Bring the crystal home" | | A at the light ring; walk west |
| 11 Karjon again | (40,26) | Karjon reacts to the crystal (decision 6) | "Show Bronkings your iron ore" | | A talks |
| 12 Furnace | camp | the furnace recipe | "Build a furnace: stone 12, wood 4" | furnace 12 stone, 4 wood; 1 wood gives 120 s of fuel; each bar uses 5 fuel-seconds | Y opens Build; A places |
| 13 Bronkings | (35,30) | the bar on the anvil afterwards | "Bronkings: iron 2/2" | 4 ore make 2 bars; reward 2 crystal, 3 copper bars | A hands in |
| 14 Upgrade | bench | the copper pickaxe row | "Copper pickaxe: copper 2/2" | 3 wood, 2 copper, 1 fiber | A makes it |

Material totals for the whole route [Arithmetic]: about 14 wood (5 tools, 4 furnace, 1 to 2 fuel, 3 copper pickaxe,
less with a felled tree's surplus), 15 stone (3 pickaxe, 12 furnace; the 5 pebbles plus three stone rocks at 4 each),
3 fiber from one herb, 4 iron ore of the 19 found. The bag needs about 10 of its 20 slots, so the first trip does not
overflow unless the child gathers widely.

Alternatives at each shortage:

- Wood: branches regrow in 360 s; any tree gives 5 and its stump 2 more [Code, `src/game.js:350, 352`].
- Stone: the camp area has 36 stone rocks at 4 each, which do not regrow; pebbles return after 720 s.
- Fiber: 14 herb plants round camp; cloth from cave bats and the cave chest also makes fiber (1 cloth gives 4).
- Iron ore: if fewer than 4 are mined, the cave chest alone gives 4.

### 7.3 First meaningful choice

The first skill point at stage 4 (decision 5). Each card names an effect on this trip, none is needed to finish it,
and it can be changed once by resting. The second choice comes at stage 6: Nups follows (slows the wolf and the bats)
or waits at camp. Both are real trade-offs inside existing 0.6 systems.

### 7.4 Failure recovery

- **Defeated in the cave:** Simm wakes at camp the next morning with everything (0.6 rule). The tracker shows the same
  goal; the map pin stays; opened chests stay opened and unopened ones wait.
- **Bag full at the crystal or a chest:** the find goes to the found-things box at camp (decision 2).
- **Lost on the way:** the map shows camp, Simm and the cave circle or pin; the smoke column shows the way home.
- **Night falls:** night lasts 60 s; four zombies spawn 260 px away; a held torch scares them within 110 px and a lit
  fire within 150 px [Code, `src/game.js:469, 473, 508`]. Karjon's clue mentions the torch.
- **The child stops mid-trip:** the game saves every 10 s and on leaving [Code, `src/game.js:522, 535`]; the tracker
  line shows again on loading.

### 7.5 Dependencies

Decisions 1 to 6 for the full route; decisions 1, 2 and 4 alone already make it workable. Codex's PC build for
everything (implementation is Codex's). Codex's art track for the two landmarks and the friends' visible changes.

### 7.6 Cost

[Inference] Decisions 1, 2, 4 and 7 together are about one M and three S sizes. The art in decisions 3 and 6 waits for
the family's visual acceptance, as AFTER_ART requires.

### 7.7 Risks

- Guidance that pulls too hard (BotW). Mitigation: no arrows, a soft circle, words that name people and places.
- Reading load. Mitigation: one sentence per step, icon and count first, both languages.
- Divergence from browser parity. Mitigation: every change has a flag and a tag in section 6.
- My reading of the PC build may be wrong: its guidance and economy may already differ from the browser.

### 7.8 Measurable success

Measured by Codex in the PC build, before and after, on the same route:

1. Time from New Game to the pickaxe and the torch, and to the cave mouth.
2. Number of moments longer than 60 s where the child does not know what to do, and number of adult hints.
3. The child names the next goal when asked at stages 3, 6, 9 and 12.
4. Return to camp without an adult hint; number of map openings each way.
5. Copper pickaxe made in the same session.
6. Scripted: no deadlock over the recipe graph; no lost one-time find with a full bag; the button and the tracker
   never disagree; no friend pays twice across reload.

### 7.9 Rollback

Every decision has its own flag. With all flags off, the game is browser 0.6 behaviour. New save fields (the
found-things box, the skill reset flag, dialogue states) default to empty or false, so old saves load and a save made
with the flags on loads with them off.

## 8. Mattias's ideas, kept apart from the browser baseline

These are the family's additions [Doc, `docs/GAME-DESIGN-DOCUMENT.md:330 to 334`]. None is in the browser 0.6 code.
I propose nothing that changes them; the notes below only show where they could meet the journey, as questions for
Mattias.

- **Bucket** (1 wood and 10 iron ore at the bench; use not yet defined) [Doc, `docs/MATTIAS-NEW-IDEAS.md:5 to 8`].
  `coordination/PRODUCTION_PLAN.md:14` says it is implemented locally; that build is not in the snapshot.
  [Arithmetic] It takes 10 of the forest cave's 19 iron ore. The 9 left make 4 bars, against 12 bars for the first
  set of iron uses (section 3.9), so the volcano or skeletons would be needed sooner. Question for Mattias: what is the bucket for? Carrying water to Leina's garden or to the desert would
  give it a use on a later trip.
- **Penguin** (a winter animal; behaviour not defined) [Doc, `docs/MATTIAS-NEW-IDEAS.md:9 to 10`]. Question: is it a
  friend, a pet, or something to follow?
- **Three bosses: Lavatron, Kristallkuningas and the tree boss** [Doc, `docs/MATTIAS-BOSS-CONCEPTS.md:8 to 31`]. All
  rules are undefined. [Inference] They fit later trips, not the first one (the document calls Lavatron's link to the
  volcano a likely reading, not a rule); decision 8's calm wilds would need a boss rule of its own. The names, silhouettes, colours and weapon
  counts stay Mattias's.

## 9. Checks for Codex in the PC build

1. Does the PC build show one guidance line, or the browser's two? Does Karjon's clue survive New Game?
2. Is the crystal pickup still marked found before the crystals are added? Do overflow drops still expire after 600 s?
3. Can crystal lamps and nests still be built without limit?
4. Does resting by day still count a night?
5. Does the torch give real light (the GDD asks for it)?
6. Does the whale game still need a held RT?
7. Is the predator slow still fixed at 0.45?
8. The empty-bag journey timings in AFTER_ART, recorded before any change, as the baseline for section 7.8.

## 10. Sources

Project, read at `0914923`: `src/model.js`, `src/game.js`, `src/i18n.js`, `tests/`, `docs/GAME-DESIGN-DOCUMENT.md`,
`docs/GAME-DESIGN-DATA.md`, `docs/browser-design-baseline.json`, `docs/MATTIAS-NEW-IDEAS.md`,
`docs/MATTIAS-BOSS-CONCEPTS.md`, `coordination/AFTER_ART.md`, `coordination/PRODUCTION_PLAN.md`,
`godot/scripts/camp.gd`.

A Short Hike:

- https://www.gamedeveloper.com/disciplines/road-to-the-igf-adam-robinson-yu-s-i-a-short-hike-i- (developer interview)
- https://blog.playstation.com/2021/08/05/crafting-a-tiny-open-world-a-look-behind-the-scenes-at-the-creation-of-a-short-hike/ (developer)
- https://media.gdcvault.com/gdc2024/GNR/Papers/Copas+GNR+-+A+Short+Hike.docx.pdf (narrative review hosted by GDC Vault)
- https://en.wikipedia.org/wiki/A_Short_Hike (secondary)
- https://cs.wellesley.edu/~pmwh/mvmap/papers/open_world_elements/open_world_elements.html (academic)
- https://www.nintendolife.com/reviews/switch-eshop/a_short_hike and https://mechanicsofmagic.com/?p=55267 (press)
- https://ashorthike.fandom.com/wiki/Characters (fan wiki)
- https://adamgryu.itch.io/a-short-hike/devlog/157605/version-17-frequently-asked-features (developer post, player comment)
- https://shkspr.mobi/blog/?p=35470 (player)

Littlewood:

- https://store.steampowered.com/app/894940/Littlewood/ (store)
- Steam news, developer: views 3667572003475606603 (v1.01), 2600199781649379319 (v0.89), 2411028931157733852,
  2412159905932587497, 2415533798137253007, under https://store.steampowered.com/news/app/894940/view/
- https://littlewood.fandom.com/wiki/Willow/Dialogue (fan wiki)
- https://www.nintendolife.com/reviews/switch-eshop/littlewood (press)

Stardew Valley:

- https://stardewvalleywiki.com/The_Mines, /Skills, /Crafting, /Bundles, /Friendship (official wiki)
- https://www.stardewvalley.net/stardew-valley-1-4-update-full-changelog/ and
  https://www.stardewvalley.net/stardew-valley-1-6-update-full-changelog/ (developer)

Core Keeper:

- Steam news, developer: views 5875595438705775228 (1.0), 1832065502808276 (1.2.1.0), 1831432155579482 (1.2.1
  announcement), under https://store.steampowered.com/news/app/1621690/view/
- https://corekeeper.atma.gg/en/Progression_guide_for_items_and_bosses, /Copper_Workbench, /Skills, /The_Core (fan wiki;
  no official wiki could be confirmed)
- https://steamcommunity.com/app/1621690/discussions/0/3803903461253116855 (player)

Breath of the Wild level design: https://www.famitsu.com/news/201708/31140870.html (press, Japanese),
https://gist.github.com/idbrii/e39fe96279aa1670319bfa521d907399 (English summary, secondary).

Accessibility and children:

- Xbox Accessibility Guidelines 101, 103, 106, 107, 108, 109, 114, 116 under
  https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/ (archived copy; version 3.2 is current on docs.xbox.com)
- https://gameaccessibilityguidelines.com/ (pages named in section 4.8; not re-checked from here)
- https://www.nngroup.com/articles/childrens-websites-usability-issues/ and https://www.nngroup.com/articles/kids-cognition/
- https://www.minecraft.net/en-us/article/parents--guide-minecraft, https://www.minecraft.net/en-us/article/how-craft,
  https://www.minecraft.net/en-us/article/minecraft-snapshot-17w14a
- https://www.lego.com/cdn/cs/set/assets/blt493e62cc4d8fbfa5/bits_n_bricks_s01e09_tt_games_feature_and_transcript.pdf
- Nintendo Iwata Asks, New Super Mario Bros. Wii, volume 1 part 5 (link in section 5)
- https://ag.ny.gov/press-release/2000/nintendo-address-effects-video-game-children

Gaps: no developer source explains why A Short Hike has no map; no official Littlewood or Core Keeper accessibility
list was found; no peer-reviewed study of children aged 6 to 10 using gamepads was found; the GDC 2020 talk on A Short
Hike has no transcript; Core Keeper's mechanics come from a fan wiki.
