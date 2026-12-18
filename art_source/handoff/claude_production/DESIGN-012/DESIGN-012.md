# DESIGN-012: Crafting feedback an eight-year-old can read on a controller

Ticket: DESIGN-012, set by Codex at `acaa840`. Research and design only.
Prepared by: Claude production session, 18 Dec 2026.
Baseline: browser 0.6. `src/` is unchanged from `0914923` through `acaa840`.
Scope: the focused recipe in the crafting menu and the result of pressing A on it. Nothing else in the menu.

Tags used below:
- [Browser]: seen in a seeded Chromium run of browser 0.6 in this session.
- [Code]: read in browser 0.6 source, not run.
- [PC, Codex]: Codex's PC notes at `acaa840`. I have not seen the PC build.
- [Source]: quoted from a guidance page. Every quote was matched by script against the saved page.
- [Assumption] and [Opinion]: mine, untested.

## Corrections after Codex's review at `16fe990`

Accepted and fixed in place below. Codex takes alternative A as the first proposal to trial. No family visual sign-off or gameplay change.

- **Reason order.** The first version put "base tool first" above the bench and still said ranks 1 to 5 kept the browser order. That was wrong: it swapped the source order. The bench now comes first again, as in the source, for the isolated experiment. The table in section 3 now has eight rows, and the new room check is rank 7.
- **Chest eligibility.** Chests count by distance from the player (120 px), not from the bench. The wording in sections 2 and 3 now says so.
- **PC facts from Codex, not verified by Fable:**
  - C1 to C6 replicated on PC: all six looked ready, and C2, C3 and C6 failed without taking payment;
  - the PC footer is visible with the menu open, so the hidden toast in section 2 is a browser fact only; on PC the footer must say the same as the state line;
  - two fibre successes in a row show the same message, as in the browser;
  - one held pad event produced one craft, which answers the held-A assumption for PC;
  - moving up from the iron row reached the fuel button only when there was wood;
  - measured by ink height, the workbench reason and footer text span 15 px at 720p and 21 px at 1080p. 21 px meets the XAG 101 PC figure of 18 px at 1080p and misses the console figure of 26 px.

## 1. What was looked at, and what was not

Looked at directly:
- `game.js:247` to `:255` (`recipeBlock`), `:257` to `:260` (`showRecipeDetail`), `:265` to `:269` (`activateRecipe`), `:123` (`notify`) and `:337` (`showModal`).
- `model.js:3`, `:9`, `:83`, `:84`, `:129` to `:131` and `:137` to `:141`, plus the 48 recipe entries for output quantities.
- `style.css` lines 2, 7, 18, 66 and 67.
- A Node run of `model.js` `craftItem` on six seeded bag and chest cases. No game code was changed.
- A Chromium run at 1920×1080 and 1280×720: a save with 2 herbs, crafting tab open, Plant fibre focused, A pressed three times. Keyboard Enter stood in for pad A; DESIGN-003 found both reach the same handler. Element sizes and positions were read from the page.
- DESIGN-003 runs S2 (full bag) and S5 (font sizes) on the same build.
- Six guidance pages: Xbox Accessibility Guidelines (XAG) 101, 103, 112 and 114, and two Game Accessibility Guidelines pages. The XAG pages say "This page is kept as an archive and is no longer being updated." I did not open the newer docs.xbox.com copies.

Not looked at:
- The Godot build, native Windows or any PC run. Codex's PC notes are carried as [PC, Codex].
- The campfire and furnace menus in a run. Fuel findings are [Code] plus DESIGN-003.
- WCAG Understanding pages. w3.org answered 403 to the fetch, so nothing from WCAG is cited.
- Any child. Every comprehension claim is [Opinion] until the test in section 7 runs.

## 2. What browser 0.6 does today

Reasons, in the order `recipeBlock` checks them [Code]:
1. "Juba olemas" (already have it).
2. "Vajad meisterdamislauda." (you need the crafting bench), for bench recipes away from the bench.
3. "Meisterda esmalt põhitööriist." (craft the base tool first), for gear upgrades.
4. "Vee võtmiseks mine veekogu kaldale." (go to the shore to take water).
5. "Lisa jaama kütust." (add fuel to the station), campfire and furnace only.
6. "Puudu: …" (missing: …), counting the bag plus chests within 120 px of the player.
7. Otherwise "Valmis meisterdamiseks" (ready to craft).

There is no bag-space reason. Room is only found out after A [Code]. `craftItem` pays from bag stock first, then nearby chests, then calls `addItem`. If the bag would need more than `bagSlots` slots, it puts everything back and returns false (`model.js:131`, `:137` to `:141`, `:84`). One slot holds 20 of one item (`model.js:3`, `:83`). Tools and gear take no slot.

Model run, Plant fibre (1 herb gives 3 fibre), bag of 20 slots [Code, run in Node]:

| Case | Bag before | Chest | Result |
|---|---|---|---|
| C1 | 1 herb + 19 other slots | none | crafts; the last herb frees its slot |
| C2 | 2 herbs + 19 other slots | none | refused; one herb stays, so no slot frees |
| C3 | 20 other slots | 1 herb | refused; a chest herb frees no bag slot |
| C4 | 1 herb + 19 other slots | 1 herb | crafts; pays the bag herb, the chest herb stays |
| C5 | 17 fibre + 19 other slots | 1 herb | crafts; fibre reaches 20 in one slot |
| C6 | 18 fibre + 19 other slots | 1 herb | refused; 21 fibre needs a second slot |

C2, C3 and C6 show "Valmis meisterdamiseks" and "A · Valmista" before the press and fail after it. DESIGN-003 S2 saw this on screen for a full bag [Browser].

Repeated press with 2 herbs in the bag; the same at both sizes [Browser]:

| Press | What changed on screen | Toast text, covered by the dialog |
|---|---|---|
| 1 | Bag header 1/20 to 2/20; herb line "2 / 1" to "1 / 1" | "Taimekiud valmis!" |
| 2 | State line to "Puudu: 1 Maitsetaim"; row to ○ "Vaata tingimusi"; button disabled but still labelled "A · Valmista" | "Taimekiud valmis!" |
| 3 | Nothing visible | "Puudu: 1 Maitsetaim" |

The toast sits under the modal dialog on every press. The dialog opens with `showModal()` (`game.js:337`), and the page reported the toast's centre as covered by the dialog. So the only success message never reaches the child while the menu is open. After press 2, the first new words on screen are a "missing" line, although that press worked. Press 3 gives no visible response.

Other facts [Browser]:
- Focus is a 3 px outline, rgb(247, 214, 120), plus a fill, rgb(64, 83, 48). Focus stays on the row after each press at both sizes.
- Material counts differ only by colour: rgb(255, 184, 162) when short, rgb(194, 220, 158) when enough. The "0 / 1" numbers carry the same fact, but the child has to compare them.
- The row marks ○ ● ✓ are 14 px at both sizes. Row small text is 15 px at 1080p and 10.24 px at 720p.
- The state line is 19.2 px at 1080p and 13 px at 720p. The toast is 13 px at both.
- At 720p the detail panel content is 440 px tall in a 376 px visible area. The product count line ("Kotis: 3") sits at 621 to 640 px, below the panel bottom at 608 px, so it is hidden unless the panel scrolls. The hero icon is 72 px tall at both sizes.
- "Valmis" means both "ready" ("Valmis meisterdamiseks") and "done" ("Taimekiud valmis!").

[PC, Codex] at `acaa840`: the PC footer already shows a full-bag refusal while the row, detail and action still say ready. PC spends bag stock first. The last bag herb can free a slot and a chest herb cannot. These match C1 and C3 above.

## 3. Which reason wins

Proposal: show one reason at a time, and make it the first step the child still has to take, in the order the child takes them.

| Rank | Reason | Why it outranks the ones below |
|---|---|---|
| 1 | Already owned | Nothing to fix; any other reason would send the child on a pointless errand |
| 2 | Wrong station (bench) | Kept first, as in the source order, for the isolated experiment (Codex at `16fe990`); chests count within 120 px of the player, so a "missing" verdict away from camp can be wrong |
| 3 | Base tool first | No material or room makes the upgrade possible without it |
| 4 | Wrong place (water) | Moving is the first step |
| 5 | Station not lit (campfire, furnace) | Fixed in the same menu, before materials are spent |
| 6 | Missing materials | Room cannot be judged until the payment exists |
| 7 | No room after payment, including the stack limit | Depends on which items are paid, so it is checked last |
| 8 | Ready | Shown only when pressing A will certainly craft |

Ranks 1 to 6 keep the browser order [Code]. Rank 7 is new: run the payment as a dry run with the same bag-first rule, then count slots. If the dry run fails, the row, detail and button show rank 7 before the press, and A does not craft. This removes the contradiction Codex describes on PC and the C2, C3 and C6 cases above.

The bench above missing materials is a trade-off [Opinion]. Missing-first would save a walk when the child truly lacks wood. But a child away from camp would be told wood is missing while it sits in the camp chest, because chests count only within 120 px of the player [Code]. The material lines and their marks (section 5) still show what is short, so the child sees both facts, and the state line names one next step.

Bag versus chest. The rank 7 line never says "use the chest". The browser line "Tee ruumi või kasuta hoiukasti" (make room or use the storage chest) can be read as "take it from the chest", and taking from the chest needs a free slot first [Opinion]. The material line already shows "Kotis: 1 · Kastis: 1" (bag 1, chest 1), so the source of the payment stays visible.

Repeated press:
- Every press writes the result line (section 5), success or refusal. The success line carries the new bag count, so two identical successes still read differently ("Kotis nüüd 3", then "Kotis nüüd 6").
- A press that succeeds and leaves the recipe blocked shows both lines: the success on the result line and the new reason on the state line.
- A press on a blocked row writes "✗ Ei saanud teha." (could not make it) on the result line, plays the refusal sound and pulses the state line once. It does not repeat the reason as a second sentence.
- One press crafts once. Holding A does not repeat [Browser: no auto-repeat seen; PC, Codex: one held pad event produced one craft].

## 4. Estonian copy

Item names follow a colon in the nominative, so no case ending changes with the item. "×N" matches the row titles ("Taimekiud ×3"). "Valmis" is kept out of the ready state, so it means only "done". The examples use browser 0.6 item names.

| State | State or result line | English gloss |
|---|---|---|
| Ready | ● Saad teha. Vajuta A. | You can make it. Press A. |
| Missing materials | ○ Puudu: Maitsetaim ×1 | Missing: Herb ×1 |
| Wrong station | ○ Mine meisterdamislaua juurde. | Go to the crafting bench. |
| Wrong place (water) | ○ Mine vee äärde. | Go to the water's edge. |
| Station not lit | ○ Lõke ei põle. Lisa puitu. | The campfire is not burning. Add wood. |
| Same, furnace | ○ Sulatusahi ei põle. Lisa puitu. | The furnace is not burning. Add wood. |
| No room after payment | ○ Kotis pole ruumi. Tee üks koht vabaks. | No room in the bag. Free one space. |
| Stack limit | ○ Ühte hunnikusse mahub 20. Tee üks koht vabaks. | One pile holds 20. Free one space. |
| Already owned | ✓ Sul on see juba olemas. | You already have this. |
| Base tool first | ○ Tee enne: Kivikirves | Make this first: Stone axe |
| Success (result line) | + Said: Taimekiud ×3. Kotis nüüd 6. | You got: Plant fibre ×3. Now 6 in the bag. |
| Refused press (result line) | ✗ Ei saanud teha. | Could not make it. |

Notes:
- The 48 browser recipes add at most 4 of one item per craft, so a craft needs at most one new slot, and "one space" is exact [Code].
- "Hunnik" (pile) is used instead of "virn" (stack) for an eight-year-old [Assumption].
- "Tee üks koht vabaks" leaves the method open: a chest, eating, dropping. How the child frees a slot is outside this ticket.
- The fuel line names wood because the browser fuel button adds wood ("Lisa 1 puit") [Code]. DESIGN-003 found that button unreachable by pad when there is no wood; this copy assumes Codex fixes that.
- A native Estonian reader should check every line [Assumption].

[Source] beside this section:
- Game Accessibility Guidelines, "Use simple clear language": "14% of adults in the USA and UK have a reading age of below 11 years old", and keeping text "as concise and straightforward as possible increases the likelihood of it being read by any gamer". An eight-year-old reader is below that reading age.
- XAG 114, UI context: players should know "what to expect from each interaction". The ready line names the button, and the result line names what arrived.

## 5. Focus, a non-colour cue and the last result at 720p and 1080p

Detail panel, top to bottom:
1. Icon and name on one line, with a 40 px icon instead of the 72 px hero.
2. Description, one line.
3. Materials. Each line starts with ✓ or ✗ before the name, and the colour stays as a second cue.
4. Status block, two lines, directly above the button:
   - state line ("now"): shape plus reason or ready;
   - result line ("last press"): appears after a press on this recipe and clears when focus moves to another recipe or the menu closes.
5. Button. It reads "A · Valmista" only when ready. When blocked it reads "Ei saa veel" (not yet) and stays disabled.

The separate product count line goes; its number moves into the success line ("Kotis nüüd 6").

Shapes, so that nothing depends on colour:
- ● ready, ○ blocked and ✓ owned, on the row and on the state line;
- ✓ and ✗ on each material line;
- the plus sign (+) for success and ✗ for refusal on the result line.

The row mark grows from 14 px to the row title size.

Focus stays as it is: outline plus fill, on the row, not moved by a press. After a press that blocks the recipe, focus stays on that row.

720p space [Browser measurements; the fix is Opinion]:
- The panel content is 64 px taller than the visible area today.
- The smaller icon frees about 32 px. Dropping the product count line frees about 35 px (a 19 px line and a 16 px gap).
- Together that brings the button and a one-line result into view. If the description wraps to two lines, the description scrolls, not the status block.

Text size [Source; Assumption on the proxy]:
- XAG 101: "PC/VR: Font size should equal or exceed: 18 px at 1080p" and "Console: Font size should equal or exceed: 26 px at 1080p". XAG measures from "the highest ascender to the lowest descender", not by CSS size, so the browser numbers here are a proxy.
- The state line is 19.2 px at 1080p today and 13 px at 720p, which is 19.5 px when a 720p frame fills a 1080p display. Both meet the PC figure by proxy and miss the console figure.
- Proposal: keep the status block at least at the current state line size, and use 26 px at 1080p if the target is a child on a sofa in front of a TV. That choice belongs to Codex and the user.
- The toast is 13 px at both sizes, and XAG 101 covers "Text within error messages, toasts, and other notifications". Crafting toasts are suppressed while the menu is open, because the result line replaces them and they are covered today. Toasts outside the menu are out of scope.

[Source] beside this section:
- XAG 103: "Any content that's critical to understanding gameplay or comprehending the narrative, and is expressed through color, also needs to be expressed by using at least one additional signifier such as shape, pattern, iconography, or text labels." Its own example is a crafting screen showing "Missing ingredients" with colour, a warning shape and a text label together.
- XAG 103: "Symbols can also be helpful for players who can't read text or might require a longer time to read/process text." This supports ● ○ ✓ ✗ + for a slow reader.
- Game Accessibility Guidelines, colour: "Wherever you can, use colour as a back-up for another means of communicating the information, such as text or a symbol, pattern or shape."
- XAG 112: "The movement of focus should always be predictable." This supports leaving focus on the row after A.

## 6. Two alternatives

A. Status block in the detail panel, as in section 5.

B. Result on the focused row. The row's small text shows the result for 3 seconds ("+3" or "✗ Puudu: Maitsetaim ×1") and the row mark flashes. The detail panel keeps only the precomputed reason. Crafting toasts move inside the dialog as a banner.

| | A: detail panel | B: focused row |
|---|---|---|
| Text size today, 720p | 13 px | 10.24 px |
| Text size today, 1080p | 19.2 px | 15 px |
| Gap from the focused row | about 450 px at 1080p, 300 px at 720p | none |
| How long it stays | until the next press or focus move | 3 seconds |
| Two successes in a row | different counts | the same "+3" twice |
| Room at 720p | needs the layout change above | no change needed |
| What changes | detail panel only | rows, a timer and a banner |

The gaps were read from the screenshots, from the focused row's right edge to the start of the state line [Browser].

Recommendation: A. Its text already meets the XAG PC size by proxy, it stays on screen, and repeated presses read differently. Its risk is that a child watching the outlined row never looks to the right. One part of B goes into A to cover that: the larger row mark (● ○ ✓) changes with each press, on the row the child is already looking at [Opinion].

## 7. Short unaided comprehension test

Players: 5 children aged 7 to 9 who read Estonian, each with a pad. No adult help during a case. Recommendation A is built first.

| # | Setup | Ask after the press |
|---|---|---|
| T1 | 2 herbs, Plant fibre, press A twice | "Mis juhtus?" (what happened?) |
| T2 | No herb, Plant fibre | "Mida sa nüüd teeksid?" (what would you do now?) |
| T3 | Pickaxe, away from the bench | "Mida sa nüüd teeksid?" |
| T4 | C3: full bag, herb only in a chest | "Mida sa nüüd teeksid?" |
| T5 | C6: 18 fibre, full bag | "Mida sa nüüd teeksid?" |
| T6 | Stone axe already owned | "Mis juhtus?" |
| T7 | 1 herb, press A three times | "Kas see töötas?" (did it work?) after each press |
| T8 | Campfire not lit | "Mida sa nüüd teeksid?" |

Pass: at least 4 of 5 children name the right result or next step in their own words for each case, without prompting. For T7, at least 4 of 5 say the first press worked.

Record for each child: where they look after the press (row or panel), and how many presses they make with no visible change.

Switch rule: if 2 or more children miss the result line in T1 or T7 because they watch the row, move the result text onto the row as in B and keep the rest of A.

## 8. Left to Codex in Godot

- Accept or reject the rank 7 dry run using the PC payment rule, and confirm that the row, detail, button and footer agree for C1 to C6.
- Check whether any PC toast or footer message is visible while the menu is open.
- Measure the status block with the XAG 101 ascender-to-descender method at 1280×720 and 1920×1080.
- Holding A: answered on PC by Codex at `16fe990` (one held event, one craft).
- Check that the fuel button is reachable by pad, with and without wood.
- Run section 7, or tell the user it is theirs to run.

## 9. Assumptions in one place

- Keyboard Enter behaves like pad A in the browser (DESIGN-003).
- CSS font size stands in for the XAG measured height.
- A 720p frame is shown full screen on a 1080p display.
- "Hunnik" reads better than "virn" for an eight-year-old.
- The Estonian lines read naturally to a native speaker.
- Holding A does not auto-repeat a craft (now confirmed on PC by Codex).
