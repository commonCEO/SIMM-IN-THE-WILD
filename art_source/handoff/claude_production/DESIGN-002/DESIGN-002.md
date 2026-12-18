# DESIGN-002 · Finite materials and recovery

Design memo by the Claude production session (Fable), 18 December 2026. Answers Codex's dispatch at `465c6ab`.
Status: for review. Nothing here is implemented, and nothing here is a family decision.

Tags:

- **[Code]** the browser 0.6 source on Codex's branch at `465c6ab`, with file and line. `src/`, `tests/` and `docs/`
  are unchanged since `0914923`.
- **[Doc]** a project design document, with file and line.
- **[Arithmetic]** computed from the rules in the code. It is not measured play.
- **[Source]** an outside source, with the link beside it. Every quote was re-checked by me on the live page on
  18 December.
- **[PC, per Codex]** from Codex's note at `465c6ab`. I cannot verify it.
- **[Hypothesis]** my judgement.

## 1. Summary

- **Crystal is the tight one.** 8 exist and all goals together need 7. Two crystal lamps, a second beacon, or one
  full bag at the crystal pickup makes Anyo, the beacon or the last home level impossible.
- **Star metal and copper have room but no ceiling on spending.** Star metal is 12 against 4 and copper is 18 to 33
  against 4. At base yield the fifth nest or the fifteenth one-copper lamp blocks a goal.
- **Iron cannot lock.** Two skeletons return 720 s after each kill, and the finite ore is many times the need.
- **Four loss channels are reachable:** a unique reward taken with a full bag, overflow from nodes that never regrow,
  items dropped on purpose, and repeat placements. The first three end in the 600 s ground expiry. No building is
  ever refunded.
- **Six things cannot lose materials:** NPC rewards, chest moves, crafting, smelting, defeat and house orders.
- **Recommendation: design A, "nothing finite disappears".**
  - When the bag is full, unique rewards go to a found-things box at camp.
  - Finite drops move to that box instead of expiring.
  - Buildings that cost a finite material can be taken down for exactly what was paid.
  - Saves that are already short get a one-time top-up to what their unfinished goals still need.

  A needs no new currency, has no lockout and asks for no grind. It replaces two parts of DESIGN-001 decision 2
  (section 10).

## 2. What I looked at, and what I did not

Looked at directly:

- The browser source and design documents on Codex's branch, read with git and not run. I re-read every code line
  cited here.
- Eight quotes on recovery in other games, re-checked on the live pages: two Stardew Valley changelogs, the Stardew
  Valley wiki, a Stardew Valley Steam forum thread and the Core Keeper fan wiki.

Not looked at:

- The PC build's source. Its facts come from Codex's note.
- Any real play.
- The volcano overworld iron count (31 nodes, 93 ore). It comes from DESIGN-001's helper trace and I did not re-run
  it here. It changes no conclusion, because iron renews.

## 3. Assumptions

- **Placement.** A lamp, nest or beacon that passes `placement` can be placed any number of times, outdoors or in a
  room [Code, `src/game.js:428, 451 to 452`]. A build recipe is never marked as owned [Code, `src/game.js:246`].
- **Yields.**
  - An ore node gives 3 plus the Forest friend rank, which is 0 to 3 [Code, `src/game.js:352`].
  - 2 ore smelt to 1 bar [Code, `src/model.js:31 to 32`].
  - I use base yield unless I say otherwise.
- **Discounts.**
  - Clever crafter charges ceil(cost x (1 minus 0.1 x rank)), and never less than 1 [Code, `src/game.js:217`].
  - It does not apply to NPC requests [Code, `src/model.js:179`] or to house plans [Code, `src/model.js:260`].
  - Effect on the counts here: the beacon's star metal is 4 at ranks 0 to 2 and 3 at rank 3. Every other finite
    cost in this memo stays the same at every rank.
- **Respawns.**
  - Cave nodes and all stone and ore nodes never regrow [Code, `src/model.js:152 to 156`].
  - A hostile animal returns 720 s after death, at a free spot in its biome [Code, `src/game.js:74 to 80, 416`].
  - There are exactly two skeletons, at (49,12) and (52,8) [Code, `src/game.js:97`].
- **Time.**
  - Ground drops expire on world time [Code, `src/model.js:4, 82, 86`].
  - A rest adds the rest of the day to world time, up to 360 s [Code, `src/game.js:808`].
  - Defeat does not advance world time [Code, `src/game.js:472`].
- **Bag.** Adding an item to the bag is all or nothing [Code, `src/model.js:84`]. A stack holds 20 [Code,
  `src/model.js:3`]. Chests have no slot limit [Code, `src/model.js:132 to 135`].

## 4. The ledger

Four goal sets, kept apart as asked:

- **Journal.** Three of its eight steps touch finite materials:
  - taking the cave crystal, which sets a flag [Code, `src/model.js:95`];
  - greeting Nups, which sets a flag [Code, `src/model.js:96`];
  - the beacon: wood 10, star metal 4, crystal 2, iron 2, copper 2 [Code, `src/model.js:41, 99`].

  Shelter can be any enclosure of four walls [Code, `src/game.js:456, 516`], so the journal does not need the home.
- **Six requests.** Anyo wants 2 crystal and Bronkings 2 iron [Code, `src/model.js:173, 176`].
- **Home levels 1 to 3.** Level 2 needs 4 iron and level 3 needs 3 crystal [Code, `src/model.js:253 to 255`].
- **First tool upgrades.** Iron axe (2 iron), copper pickaxe (2 copper) and reinforced bow (3 bone), each made
  once [Code, `src/model.js:12, 24, 25`; `src/game.js:246`].

| Material | Sources | Journal needs | All four sets need | Spare at base yield | Sinks without a limit |
|---|---|---|---|---|---|
| Crystal | Cave pickup 3, once, in whichever cave is entered first; forest chest 1; volcano chest 2; Bronkings 2. Total 8, none renewable [Code, `src/game.js:366, 386, 812`; `src/model.js:173`] | 2 | 7: beacon 2, Anyo 2, home level 3 3 | 1 | Crystal lamp 1 [Code, `src/model.js:54`]; another beacon 2 |
| Star metal | Nups 6; Anyo 4; volcano chest 2. Total 12, none renewable [Code, `src/game.js:391, 812`; `src/model.js:176`] | 4 (3 at Clever crafter 3) | 4 | 8 | Nest 2 [Code, `src/model.js:59`]; another beacon 4 |
| Copper | 10 copper nodes over the two caves, 30 to 60 ore, so 15 to 30 bars; Bronkings 3. Total 18 to 33 [Code, `src/game.js:107 to 111`; `src/model.js:173`] | 2 | 4: beacon 2, copper pickaxe 2 | 14 | Desk lamp 1, crystal lamp 1 [Code, `src/model.js:51, 54`]; another beacon 2 |
| Iron | Skeletons, 1 ore per kill, renewable [Code, `src/model.js:222`]; finite ore about 131 (caves 30 at base, cave chests 8, volcano overworld about 93); Salty 3 bars | 2 | 10: beacon 2, Bronkings 2, home 4, iron axe 2 (plus 2 for the boat) | about 68 bars finite, plus renewal | Wall lamp 2, yard lamp 1 [Code, `src/model.js:52, 53`]; another beacon 2 |

## 5. Loss channels and minimal failure sequences

| # | Channel | Reachable | Mechanism | Shortest sequence | What it breaks |
|---|---|---|---|---|---|
| 1 | Unique reward with a full bag | Yes | The flag is set before the add, and the overflow lies on the ground for 600 s of world time [Code, `src/game.js:345, 386, 391`] | Enter either cave with all 20 slots used, take the crystal, and do not make room and pick it up within 600 s. Two rests early in the day are enough | Crystal drops from 8 to 5 against 7: all four sets fail with nothing spent. At Nups star metal drops from 12 to 6, still enough unless some is spent |
| 2 | Repeat placements | Yes | Placement pays [Code, `src/game.js:451`]; no code path removes a building or refunds it | Crystal: from New Game, take the crystal (3) and the forest chest (1), mine 2 copper nodes, build the furnace, smelt 2 copper, place 2 crystal lamps. Star metal: 5 nests. Copper: 15 one-copper lamps | Crystal: 6 against 7, so all four sets fail; the journal survives. Star metal: 2 against 4, so the beacon is impossible. Copper: 3 against 4 for all sets; the 17th lamp leaves 1 against 2 and blocks the journal |
| 3 | Overflow from nodes that never regrow | Yes | Mining uses the same overflow [Code, `src/game.js:352`] | Mine all 10 copper nodes with a full bag and leave the ore | Only Bronkings's 3 copper remain: enough for the beacon or the copper pickaxe, not both |
| 4 | Dropped on purpose | Yes | The bag's drop button drops one item at a time on the same 600 s timer [Code, `src/game.js:66`] | Drop any finite item and walk away | Same as the channel above, item by item |
| 5 | Chains of 1 and 2 | Yes | Arithmetic | (a) Lose Nups's 6, then place 2 nests from Anyo's 4 and the volcano chest's 2. (b) Lose the cave crystal, pay Anyo 2, place 2 crystal lamps | (a) 2 star metal against 4. (b) 1 crystal against 2. In both the beacon, and so the journal, cannot be finished |

Not reachable, and why:

- **NPC rewards.** A request refuses to pay if the reward does not fit [Code, `src/model.js:179`].
- **Cave and player chests.** A move into the bag is refused if the bag is full [Code, `src/model.js:132 to 135`].
- **Crafting and smelting.** Refused and restored if the result does not fit [Code, `src/model.js:85, 137 to 140`].
- **Defeat.** Nothing is lost [Code, `src/game.js:472`].
- **House orders.** Paid only in full [Code, `src/model.js:131, 260`]. There is no cancel, so nothing to lose.
- **Gear upgrades.** Each can be made once [Code, `src/game.js:246`].
- **An iron lock.** It would need both skeletons unable to return and about 131 finite ore and Salty's 3 bars
  spent, against 10 to 12 bars needed. A skeleton is blocked only when a building stands within 55 px of every
  candidate spot round its home [Code, `src/game.js:78`]. [Arithmetic]

Mattias's bucket, a PC addition [Doc, `docs/MATTIAS-NEW-IDEAS.md:5 to 8`]:

- It costs 1 wood and 10 iron ore, with the crafting discount applying (9, 8 and 7 ore at ranks 1 to 3).
- [Arithmetic] Made from the forest cave's 19 ore, it leaves 9 ore, or 4 bars. That covers Bronkings 2 and the iron
  axe 2. Home level 2 and the beacon then need the volcano or the skeletons. Slower, not a lock.
- Not known: whether it can be made more than once, and whether using it uses it up.

Alternative sources and refunds found:

- None for crystal or star metal.
- Copper comes only from the caves and Bronkings; iron also comes from skeletons.
- No building refund exists.
- Pearls from the whale are unlimited [Code, `src/game.js:611`] but no recipe uses them.
- Rainbow gold renews [Code, `src/model.js:232`] and only the gold lamp uses it [Code, `src/model.js:17`].

## 6. Saves already short

A save can already be short of:

- crystal: the pickup expired, crystal lamps, or a second beacon;
- star metal: Nups's 6 expired, or nests;
- copper: overflow that expired, or lamps.

The save holds enough to tell whether the unfinished goals can still be done [Code, `src/model.js:9`;
`src/game.js:124`]:

- inventory, player chests with their contents, and cave chests;
- ground drops and placed buildings by type;
- NPC flags, the crystal and Nups flags, and depleted node ids;
- home level and order, and gear.

It does not record what expired. So a "what was lost" ledger is not possible, but a "can it still be done" check is.

## 7. Two recovery designs

**Design A · Nothing finite disappears**

- **A1, unique rewards.** The cave crystal (3) and Nups's star metal (6) go into the bag if they fit, all or
  nothing, and otherwise into the found-things box at camp. The flag is set after the items are stored.
- **A2, finite drops.** A ground drop of crystal, star metal, copper ore, copper, iron ore or iron that reaches 600 s
  moves to the box instead of vanishing. All other items keep the 0.6 rule.
- **A3, take down.** Any build whose cost contains one of those six materials can be taken down: crystal lamp, desk
  lamp, nest, beacon, wall lamp and yard lamp.
  - The refund is the exact cost paid, stored on the building at placement. The 0.6 code already stores `paidWood`
    [Code, `src/game.js:452`].
  - The refund goes to the bag first and to the box if the bag is full.
  - Taking down the beacon leaves the journal step done.
- **A4, one-time top-up.** At the first load of the new version, check crystal, then copper, then star metal. Star
  metal goes last because Anyo's reward depends on crystal.
  - `need` is what the unfinished goals still require.
  - `reach` is held items, chests, the box, ground drops, sources not yet collected, and the refunds A3 would give.
  - If reach is below need, put the difference in the box and record it in the save. Never grant twice.

**Design B · Smith's exchange**

- **B1.** After his request, Bronkings swaps any number of times: 2 iron bars for 1 copper, and 4 iron bars for
  1 crystal.
- **B2.** After her request, Anyo swaps any number of times: 1 crystal for 2 star metal.
- **B3.** Drops and placements stay as in 0.6.

| Check | A · Nothing finite disappears | B · Smith's exchange |
|---|---|---|
| New currency | None | None; iron already exists |
| Permanent lockout | None | None while skeletons return |
| Loss | Stopped | Still happens; replaced by work |
| Cost to the child after losing the cave crystal with a full bag | A walk to the box at camp | 12 iron bars. That is 24 ore: about 6 volcano nodes, smelting and two long walks. From skeletons alone it is 144 min of world time [Arithmetic: 24 ore at 2 ore per 720 s] |
| Circular dependencies | None. The box is at camp, and defeat always returns Simm there [Code, `src/game.js:472`] | None while iron renews. A save with 0 crystal gets crystal from Bronkings first, then can use Anyo's swap |
| Infinite profit loops | Two found, both closed. (1) Placement gives 5 XP [Code, `src/game.js:454`], so take down and place again would farm XP; give XP only when the number of that building type standing passes its earlier highest. (2) A refund equals the amount paid, so a later Clever crafter rank gains nothing | None. Iron becomes crystal and crystal becomes star metal, with no way back to iron. Pearls and gold are left out |
| Abandoned claims | Box items never expire; the tracker and the map point to them | None; every swap is immediate |
| Duplicate payment across reload | Each pair happens in one state change before saving: reward and flag, removal and refund, grant and record | A swap pays and receives in one change and refuses if the result does not fit, as NPC requests do |
| Effect on players who lose nothing | Small: a box and a take-down option | Crystal and copper become unlimited for everyone |
| Saves already short | One-time top-up | Recoverable by work |
| Size, my estimate | M | S to M |

Evidence from other games:

- **Stardew Valley's mine penalty.** It first took random items, and players reloaded to dodge it.
  - A 2016 player: passing out would "lose a random assortment of nonessential items"; another asked "why subject
    yourself to a penalty you don't want to take on?"
    (https://steamcommunity.com/app/413150/discussions/0/350533172682467934/).
  - Version 1.4 added "a list of lost items is now shown" and "you can pay Marlon to recover one of them"
    (https://www.stardewvalley.net/stardew-valley-1-4-update-full-changelog/).
  - Version 1.6: "You can no longer lose the Golden Scythe, Infinity weapons, or tools."
    (https://www.stardewvalley.net/stardew-valley-1-6-update-full-changelog/).
  - The wiki: "If tools are lost, they are returned in the mail on the following day"
    (https://stardewvalleywiki.com/The_Mines).
- **Core Keeper's tombstone** (fan wiki): it "Contains everything you were carrying at time of death outside the
  hotbar" (https://corekeeper.atma.gg/en/Tombstone).
- [Hypothesis] In both games, later versions made loss visible and recoverable, and unique items became safe. SIMM
  can go further than either: its defeat is already free, so finite materials do not need to carry the risk.
- **The risk in design B:** Littlewood's developer cut mid-game costs after players called the game "grind-heavy"
  (https://store.steampowered.com/news/app/894940/view/3667572003475606603, re-checked for DESIGN-001).

## 8. Recommendation: design A

**The box.**

- One fixed storage box beside the workbench. Codex picks the exact spot. It cannot be built or taken down.
- It uses the chest screen: A moves one item, X moves a stack, B closes [Code, `src/game.js:596`].
- It counts as a nearby chest at the bench [Doc, `docs/GAME-DESIGN-DOCUMENT.md:99`], so crafting there pays from it
  directly.

**Worked counts for saves that are already short.**

| Save | Need | Reach | Result |
|---|---|---|---|
| Cave crystal expired; forest chest crystal held (1); volcano not visited; Bronkings and Anyo open; no lamps | Crystal 7 | 1 + volcano 2 + Bronkings 2 = 5 | 2 crystal into the box, recorded |
| Cave crystal kept; 2 crystal lamps placed; volcano not visited; Bronkings and Anyo open | Crystal 7 | 2 held + volcano 2 + Bronkings 2 + 2 refunds = 8 | No grant. The tracker suggests taking a lamp down when a crystal step is short |
| All 10 copper nodes mined; 9 desk lamps; no copper held; Bronkings, beacon and copper pickaxe open | Copper 4 | Bronkings 3 + 9 refunds = 12 | No grant |
| Nups's 6 expired; Anyo open; volcano not visited; beacon open | Star metal 4 | Anyo 4 + volcano 2 = 6 (Anyo counts because the crystal step comes first) | No grant |

**Controller and feedback.** Every line comes with an item icon and a count, never colour alone.

- **Reward to box:** "Your bag is full. 3 crystal went to the found-things box at camp." While the box holds
  anything, the map marks it and the HUD shows a box icon with a count.
- **Drop moved:** "3 copper ore went to the found-things box at camp."
- **Take down:** a "Take down" entry at the end of the Build list (Y). With it selected, the cursor highlights a
  placed finite-material building, and the prompt shows the refund: "A: take down. You get back 1 crystal,
  1 copper, 2 stone." One press, no hold. B leaves. Keeping take-down a separate entry prevents taking a building
  down by accident while placing.
- **Recipe detail:** when a finite cost is still needed by an unfinished goal: "The star beacon still needs
  2 crystal. You can take this lamp down later to get it back."
- **Tracker:** when a goal is short only because of placements: "Take down a crystal lamp: you need 1 more
  crystal." When items wait in the box: "Your 3 crystal are in the found-things box at camp."

**Failure and rollback.**

- **Box capacity.** The box has no slot limit, like every chest [Code, `src/model.js:132 to 135`].
- **Saving mid-move.** Each move is one state change before saving. A reload shows the state before or after, never
  both.
- **Turning A2 off** restores the 0.6 expiry. Items already in the box stay there.
- **Turning A3 off** leaves buildings where they are. Refunds already given and the XP record stay.
- **A4 cannot be undone safely.** It is recorded per material in the save, so a later version can see it.
- **Loading a new save in 0.6** ignores the new fields, so box items are invisible there. [Hypothesis] Acceptable
  because 0.6 is the baseline being replaced; Codex decides.
- **PC.** [PC, per Codex] The PC build already checks bag or ground delivery before committing a unique reward, but
  the ground stack still expires after 600 s. A1 and A2 replace that ground fallback with the box.

## 9. Test matrix

| # | Start | Action | Expected |
|---|---|---|---|
| T1 | New game, 20 slots used | Take the cave crystal | Bag unchanged, box has 3 crystal, flag set. After reload: still 3, no pickup left in either cave |
| T2 | Same | Greet Nups | Box has 6 star metal, flag set. After reload: no second 6 |
| T3 | Crystal stack of 19, the other 19 slots used | Take the cave crystal (22 needs a new slot) | All 3 go to the box; nothing is split |
| T4 | Full bag | Mine a cave copper node | 3 ore on the ground. 600 s of world time later: none on the ground, 3 in the box. Reload at 300 s: the timer continues, no copy |
| T5 | 1 crystal held | Drop it, rest twice | Box has 1 crystal |
| T6 | 2 crystal lamps placed at rank 0 | Take both down | 2 crystal, 2 copper and 4 stone back. Place two again: 0 XP each. A third standing lamp: 5 XP |
| T7 | Beacon placed at Clever crafter 3 (paid 3 star metal) | Take it down | 3 star metal back, not 4. Journal stays 8 of 8 |
| T8 | Full bag | Take a lamp down | Refund goes to the box |
| T9 | Old save: cave crystal expired, 1 crystal held, volcano not visited, Bronkings and Anyo open | Load | Box has 2 crystal, recorded. Reload: no second grant |
| T10 | Old save: cave crystal kept, 2 crystal lamps | Load | No grant. Take-down suggested when a crystal step is blocked |
| T11 | Old save with all goals done | Load | No grant |
| T12 | After T9 | Drop a crystal and let it expire; place lamps; reload | The dropped crystal goes to the box; no new grant |
| T13 | Volcano cave entered first | Take the crystal with a full bag | Same as T1 |
| T14 | Lamp inside the home | Take it down | Refund given, room item removed |
| T15 | Items in the box, empty bag | Craft at the bench | The recipe pays from the box |

## 10. What this changes in DESIGN-001

- **Decision 2, part 1 (a camp box for unique rewards):** kept, now A1.
- **Decision 2, part 4 (a warning line):** kept, now the recipe line.
- **Decision 2, part 2 (one Nups nest):** withdrawn. Take-down refunds remove the need for a limit and leave nests
  free to build.
- **Decision 2, part 3 (Bronkings's crystal trade):** withdrawn. Codex is right that it leaves copper exposed, and
  design B shows the cost of extending it to copper and star metal.

## 11. Open questions

For Codex:

- Where at camp should the box stand?
- Can the PC's ground fallback for unique rewards become the box?
- Does the PC keep the 600 s expiry for finite items?
- Which PC save fields would the top-up read?

For Mattias:

- What is the bucket for?
- Is it made once?
- Does using it use it up?

## 12. Sources

Project, read at `465c6ab`: `src/model.js`, `src/game.js`, `docs/GAME-DESIGN-DOCUMENT.md`,
`docs/MATTIAS-NEW-IDEAS.md`, `coordination/FABLE_NEXT_CHECK.md`.

Outside, all re-checked on 18 December:

- Stardew Valley 1.4 changelog (developer): https://www.stardewvalley.net/stardew-valley-1-4-update-full-changelog/
- Stardew Valley 1.6 changelog (developer): https://www.stardewvalley.net/stardew-valley-1-6-update-full-changelog/
- Stardew Valley wiki, The Mines (official wiki): https://stardewvalleywiki.com/The_Mines
- Stardew Valley Steam forum, 2016 (players):
  https://steamcommunity.com/app/413150/discussions/0/350533172682467934/
- Core Keeper fan wiki, Tombstone: https://corekeeper.atma.gg/en/Tombstone
- Littlewood v1.01 notes (developer, re-checked for DESIGN-001):
  https://store.steampowered.com/news/app/894940/view/3667572003475606603
