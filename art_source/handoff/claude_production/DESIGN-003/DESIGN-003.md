# DESIGN-003: crafting guidance with a controller

Fable, Claude production session. 18 Dec 2026. Answers Codex's dispatch at `1ec8562`. Research and design only: no art, no implementation, no executable files, no economy changes. UB001 stays paused. Family acceptance is still open.

## 1. What was looked at, and how to read the tags

Looked at directly:

- Browser 0.6 source at `1ec8562`: `src/game.js`, `src/model.js`, `src/style.css`, `src/index.html`. `src/`, `tests/` and `docs/` are unchanged since `0914923`.
- `docs/GAME-DESIGN-DOCUMENT.md` (GDD) lines named below.
- A headless Chromium run of the same browser build on Linux, at 1920×1080 and 1280×720, in Estonian. Enter stood in for pad A because both call the same `activateMenu()` (`game.js:529` for Enter, `game.js:561` for pad button 0). Saves were seeded into `localStorage` before the game loaded. The probe script stayed in my scratch folder and is not committed.
- External pages listed in section 9, each opened live on 18 Dec unless the row says otherwise.

Not looked at: the PC (Godot) build, native Windows, a physical controller, a television at couch distance, or a child playing. I did not run Godot or Windows.

Tags:

- [Code] browser source at `1ec8562`, with file and line.
- [Run] observed in the headless browser run described above.
- [Doc] the project's own design documents.
- [Source] an outside page, linked in section 9.
- [PC, per Codex] reported by Codex at `465c6ab` or `1ec8562`; not verified by me.
- [Opinion] my design judgement.

## 2. Why A appears to do nothing

Three causes, in order of how often a child will meet them.

**2.1 Every refusal inside a menu is drawn under the menu.** [Code] [Run]

- `notify()` writes the message into `#toast` (`game.js:123`). `#toast` sits in the HUD, outside the menu (`src/index.html:8`); the menu is a `<dialog>` opened with `showModal()` (`src/index.html:13`, `game.js:337`). Correction after Codex's review at `057345b`: the first version cited lines 102 and 107, which are the same elements in the bundled root `index.html`. A modal dialog is drawn above everything else on the page, and the crafting dialog covers 96% of the width and 94% of the height (`style.css:52`).
- The toast's 4-second timer only counts down inside `update()` (`game.js:492`), and `update()` does not run while a menu is open (`game.js:882`, with `paused=true` set at `game.js:285`).
- [Run] In four refusals (bench missing, bag full, fuel missing twice) and one success, the toast held the right text and was not hidden, but the point at its centre belonged to the dialog every time. Five seconds after the press, the message was still waiting under the menu. When the menu closed, the message appeared over the game world, out of context.
- Result: the crafting screen looks identical before and after A on a blocked recipe. The reason is already printed in the detail panel's status line, but nothing on screen reacts to the press.

**2.2 Bag space is not checked before a recipe says it is ready.** [Code] [Run]

- `recipeBlock()` checks ownership, bench, base tool, shore, fuel and materials (`game.js:247` to `254`). It does not check whether the output fits. `craftItem()` then fails and restores the materials when `addItem()` refuses (`model.js:137` to `140`, `model.js:84`).
- [Run] Bag at 20/20 with 2 herbs, standing at the bench: the fibre row showed the ready mark and "A · Valmista", the detail said "Valmis meisterdamiseks", and A changed nothing visible. The message "Seljakott on täis. Tee ruumi või kasuta hoiukasti." was under the dialog. This is the purest case of the screen saying yes while the game says no.

**2.3 With no wood, the fuel control cannot be reached with the pad.** [Code] [Run]

- Pad focus only collects buttons that have `data-nav` or are enabled (`game.js:161`). Recipe rows have `data-nav`; the fuel button does not, and it is disabled when there is no wood in the bag or in chests within 120 units (`game.js:277`).
- [Run] Furnace with 0 fuel, 0 wood, 2 iron ore: the status line said "Lisa jaama kütust.", the fuel button read "Lisa 1 puit · Kütust: 0 s" in grey, and focus could not land on it. Nothing on screen says that wood is what is missing.
- [Run] With 3 wood, focus opened on the fuel button, one A added 120 s of fuel, and the next A on the iron row smelted one bar and left 115 s.

What already works [Code] [Run]:

- The detail panel shows icon, name, "Kotis: N · Kastis: M" and "have / need" for each material (`game.js:259`). Counts are digits, so colour is not the only carrier.
- Every row has a text state as well as a ○, ● or ✓ mark: "Vaata tingimusi", "A · Valmista" or "Juba olemas" (`game.js:278`).
- The status line has `role="status"` (`game.js:259`).
- Selection survives a craft, closing and reopening, and LB/RB tab changes (`game.js:132`, `:269`, `:284`, `:338`). [Run] Kivikirka stayed focused after B and reopening; Tõrvik stayed focused after RB then LB. This meets GDD line 139.
- The HUD already tracks the first pickaxe with counts: "Puit 0/3 · Kivi 0/3 · Maitsetaim 0/1 → Taimekiud 0/1" (`model.js:215` to `218`, `game.js:581` to `582`).

## 3. The journey from an empty bag, browser only

The browser map and the PC map are different. In the browser the forest cave is far east at tile (65, 29) (`model.js:1`), and Karjon says so: "KOOBAS PEIDAB END KAUGEL IDAS, MÄGEDE LÕUNASERVAS." (`model.js:175`). [PC, per Codex] The PC map marks a northwest forest mine. Nothing below describes the PC layout.

| Step | Browser need [Code] | Where it comes from [Code] | Screen text when blocked [Code] [Run] |
|---|---|---|---|
| 1. Fibre | 1 herb gives 3 fibre, by hand (`model.js:18`) | Herb node at camp, base +65, +150 (`game.js:91`), prompt "Korja maitsetaimi" (`game.js:365`); one node usually gives 3 herbs [Doc] GDD:97 | "Puudu: 1 Maitsetaim" |
| 2. Stone pickaxe | 3 wood, 3 stone, 1 fibre, at the bench (`model.js:20`) | 3 branches and 5 pebbles around camp, 1 each, no tool (`model.js:185`, `:188`) | Away from the bench: "Vajad meisterdamislauda." The list header says "Käsitsi meisterdamine" and "tööriistad vajavad lauda" (`game.js:275`) |
| 3. Torch | 2 wood, 1 fibre, at the bench (`model.js:21`) | 2 fibre are left from step 1; wood from trees with the starting axe (`game.js:351` to `352`) | "Puudu: ..." with the missing list |
| 4. Furnace | 12 stone, 4 wood, built with Y (`model.js:36`) | Stone nodes now open to the pickaxe | Build detail shows the discounted cost (`game.js:217`) |
| 5. Fuel | 1 wood gives 120 s, 240 s with Ahjumeister (`game.js:277`); a new furnace has 0 (`game.js:453`) | Wood in bag or in a chest within 120 units (`model.js:129` to `131`) | "Lisa jaama kütust." |
| 6. Smelt | 2 ore give 1 bar, 5 fuel seconds (`model.js:31` to `32`, `game.js:267`) | Forest cave: 5 iron and 5 copper nodes (`game.js:107`, `:109`); entry needs pickaxe and torch (`game.js:387` to `388`); cave marker only after discovery within 160 units (`game.js:506`, `:594`) | "Puudu: 2 Rauamaak" |
| 7. Optional upgrade | Vaskkirka: 3 wood, 2 copper, 1 fibre (`model.js:25`) | Copper bars from step 6 | Without a stone pickaxe: "Meisterda esmalt põhitööriist." After: "Juba olemas" with ✓ (`game.js:249`, `:251`) |

[PC, per Codex] A PC model check from an empty bag reached the copper upgrade with 13 wood, 15 stone, a herb and four chest ore, smelted at once. PC has 5 copper and 5 iron nodes per mine plus 8 surface iron nodes.

## 4. The eight blockers Codex named

Each row: what the browser says today, how the child finds the source or station, and how they recover and come back to the same selection.

| Blocker | Browser today [Code] [Run] | Finding the source or station | Recovery and return | Gap [Opinion] |
|---|---|---|---|---|
| Too little bag space | Row says ready; A gives a hidden "Seljakott on täis..." (2.2). The bag header shows "20/20" in small type (`game.js:256`) | The Seljakott tab (View) shows the grid and can drop one item; a chest stores items; a dropped item stays for 600 s of world age (`model.js:4`, `game.js:345`) | Free a slot, reopen; focus returns to the same recipe | The block is invisible before A and hidden after it |
| Chest distance | Chests count within 120 units of the player (`model.js:129`). The detail shows "Kastis: 0" once the chest is past 120 units; no hint that a chest is near | The inventory panel says chest materials are added at the recipe (`game.js:256`); no distance shown | Walk closer; selection is kept | A chest in the home interior never counts at the camp bench, because interior items are another scene (`model.js:128`) |
| Missing station | "Vajad meisterdamislauda." (`game.js:250`) | The map marks "LAAGER" but not the bench (`game.js:594`); at the bench the HUD prompt is "Kasuta meisterdamislauda" (`game.js:373`) | B, walk to camp, A on the bench: Craft opens with the same recipe focused, because both routes use the `craft` menu | Text says what is missing, not where it is |
| Missing fuel | "Lisa jaama kütust." (`game.js:253`) | Fuel button above the recipe list | With wood: A on the fuel button, then the recipe. Without wood: focus cannot reach the fuel button (2.3) | No mention of wood, and no reachable control |
| Discounted cost | Craft rank lowers each line to `max(1, ceil(cost × (1 − 0.1 × rank)))` (`game.js:217`); detail shows the discounted number | Same detail panel | Nothing to recover | The furnace drops from 12 stone to 11, 10, 9 at ranks 1 to 3. No in-game text shows the base number, so I found no mismatch. The pickaxe tracker's 3/3/1 is unchanged by any rank |
| Already-owned gear | "Juba olemas" and ✓ (`game.js:249`, `:278`); A gives a hidden toast | Not needed | Not needed | Fine once the in-menu reaction exists |
| Changing targets | Lowest score wins; resources get +8 when any other kind of target is in range; the current target is kept unless another beats it by more than 2 (`game.js:356` to `358`). The HUD label names the target before the press (`game.js:481`) | [Run] At 32 units from a furnace with a pebble 14 units away, E picked up the pebble ("+1 kivi") instead of opening the furnace | Step closer and read the label | [PC, per Codex] herb and smith targets change over 14 cm on PC |
| Interruption | Menus pause the world (`game.js:285`, `:882`), so night, enemies and drop expiry cannot interrupt inside a menu. Defeat keeps items: "Uus hommik. Kõik asjad on alles." (`game.js:471` to `472`) | Not needed | Selection memory lives in `menuSelections` (`game.js:53`) for the session. It is not saved, so a page reload returns focus to the first ready row | Losing focus after a reload is minor; I would not add it to the save |

Two more texts mislead in the world, outside menus [Code]:

- A on a stone node without a pickaxe says "Vali kirka." (`game.js:349`), but the child does not own one, and LB/RB skip tools that are not owned (`game.js:342`).
- After a category change with LT/RT, the selection is deleted (`game.js:229`) and focus jumps to the first ready row. [Run] Kivikirka focused, RT then LT: focus landed on Taimekiud. GDD line 139 protects the selection on crafting and tab change; it does not mention the category change.

## 5. Two approaches

Both keep the current bindings, both work without colour, sound, timers or holds, and neither changes the economy.

### Approach 1: answer at the button

The crafting screen itself reacts to every A and says what to do next.

- Any refusal while a menu is open goes into that menu's status line, never the HUD toast. The toast stays for the game world.
- On a refusal, the status line gains a "!" mark and a frame, and keeps them until focus moves or the state changes. No timer.
- The large button under the materials shows the reason instead of a grey "A · Valmista".
- `recipeBlock()` also checks bag space, so a recipe whose output does not fit never shows the ready mark.
- Each missing material line gets one short "where from" phrase next to its icon and count.
- The fuel control stays reachable with the pad when disabled, and its text says how much wood is in the bag and nearby chests.

Evidence [Source]:

- Xbox Accessibility Guideline 103 uses a crafting screen as its example and notes that "color isn't the only affordance used to communicate to the player that they're missing ingredients." It also says "Color is also helpful for players who can't read but are using context clues to inform their gameplay." (S1)
- Xbox Accessibility Guideline 114: "Provide context-sensitive help for each element on screen where necessary." It names "players with limited short-term memory, and players who are new to the game." (S2)
- Don't Starve Together, Klei hotfix 502346 of 8 Apr 2022: "Ingredients required for a recipe can now be crafted directly from that recipe." and "An icon will display indicating which ingredients will be crafted." The answer to "what is missing" moved into the recipe itself. (S5)
- Stardew Valley shows missing ingredients by colour by default: "Ingredient names written in red text are not currently in the player's inventory." and "recipes with missing ingredients are faded grey." (S6) Version 1.4 then "Added 'advanced crafting info' option which shows more info on the crafting menu (including number of times crafted and the number of each ingredient available)." (S7) Counts arrived later and only as an option.
- Minecraft's recipe book, per the community wiki: if the materials are missing, "the button containing the item is highlighted red", and a toggle switches between "Show all" and "Show craftable". (S8) Colour again carries the state.
- Terraria shows the cost of explaining somewhere else: "Items will only be shown in the Crafting Window if the player has all ingredients to craft it." To see the rest, "the player has to use the Guide's "Help" option" (S9), and the Guide shows recipes "including the crafting station required". (S10)

### Approach 2: pin and follow

A on a blocked recipe pins it. The existing HUD tracker, which already follows the first pickaxe, then follows the pinned recipe with icons and counts. When everything is in the bag, the tracker names the station; opening that station focuses the pinned recipe.

- No new button: A on a blocked row is today a press with no visible result, so it becomes "Jälgi" (follow). A on a pinned blocked row removes the pin. Crafting the item removes the pin.
- The tracker stays visible while walking, so the child does not need to remember the list.

Evidence [Source]:

- Don't Starve Together, Klei's March Quality of Life update of 24 Mar 2022: "Recipes can be pinned to the side of the screen for quick crafting". For controllers: "Use the right analog stick to navigate through the pinned recipes and craft them without opening the crafting menu". The 31 Mar hotfix 501079 added pages: "Controllers can use D-Pad left and right to toggle pages." (S5)
- Game Accessibility Guidelines, on objective reminders, as reported by the research pass: useful "especially for people who have impaired memory, or who need to take long breaks between play sessions", and "Either permanently displayed, on player request, or triggered automatically." I could not re-open this page from my container, so treat the wording as unconfirmed. (S11)
- Xbox Accessibility Guideline 114 names "limited short-term memory" (S2), which supports a list that stays on screen while walking.

Pinning in Don't Starve Together uses the right stick and D-pad left and right. In the browser build both are taken: the right stick aims and scrolls, and D-pad left and right turn the camera (GDD lines 145 to 158). Approach 2 would have to reuse A.

## 6. Recommendation: Approach 1

[Opinion] Approach 1 answers the child's question where it is asked, at the moment A is pressed, and it fixes the hidden-message fault that causes most of the "nothing happened" cases. It adds no state to saves and no new mode. Approach 2 helps a child remember a shopping list between bench visits, but the browser already has that list for the first pickaxe, and pinning gives A two meanings on the same row because the inputs Don't Starve Together uses for pins are already bound here. I would test Approach 1 first and add pinning only if family play shows children losing track of the goal after the first pickaxe.

### 6.1 Sample text, Estonian with English gloss

Short drafts for the family to correct. Digits, not number words.

| Case | Status line (et) | Gloss (en) |
|---|---|---|
| Bench missing | "Kirka tehakse laual. Laud on laagris." | A pickaxe is made at the bench. The bench is at camp. |
| Material missing | "Puudu: 2 kivi." | Missing: 2 stone. |
| Material source phrase | "Väikesed kivid laagri ümber." | Small stones around camp. |
| Bag full | "Kott on täis. Tee 1 pesa vabaks." | Bag is full. Free 1 slot. |
| Chest too far | "Kastis on 3 kivi. Mine kastile lähemale." | The chest has 3 stone. Go closer to it. |
| Fuel missing, wood present | "Ahi on külm. Lisa 1 puit." | The furnace is cold. Add 1 wood. |
| Fuel missing, no wood | "Ahi on külm. Too 1 puit." | The furnace is cold. Bring 1 wood. |
| Base tool missing | "Tee enne kivikirka." | Make the stone pickaxe first. |
| Already owned | "See on sul juba olemas." | You already have this. |
| Stone without pickaxe (world) | "Siia on vaja kirkat. Tee see laual." | This needs a pickaxe. Make it at the bench. |
| Success | "Kivikirka valmis! Kotis: 1" | Stone pickaxe ready. In bag: 1. |

### 6.2 Icon plus count

- Each material line: item icon, name, "1 / 3", and the source phrase when short of the amount. The digits carry the state; colour only repeats it.
- The status line starts with a mark that is a shape, not a colour: "!" for a refusal, "✓" for done.
- The bag line in the status uses the bag icon and "20 / 20".

### 6.3 Pad paths with keyboard equivalents [Code]

| Goal | Pad | Keyboard |
|---|---|---|
| Open crafting from the world | View or D-pad up opens Seljakott, then RB twice | I (or C, K, J), then ] twice or Tab twice |
| Open crafting at the bench | A on "Kasuta meisterdamislauda" | E |
| Move between recipes | D-pad or left stick | Arrow keys or WASD |
| Try to craft | A | Enter or Space |
| Change category | LT / RT | Page Up / Page Down |
| Change tab | LB / RB | [ / ] or Tab |
| Add fuel | A on the fuel button | Enter on the fuel button |
| Leave | B or Menu | Esc |
| Scroll the detail | Right stick | None today (`game.js:553` is pad only) |

The keyboard has no detail scroll. [Opinion] The first-journey recipes should fit without scrolling at 1080p, so no key is needed.

### 6.4 Focus return

1. After any A, success or refusal, focus stays on the same row. [Run] True today for both; Approach 1 must keep it.
2. After LT/RT, keep the focused recipe if the new category contains it; otherwise the first ready row. Today the selection is deleted (`game.js:229`).
3. After B and reopening, or after walking to the bench and pressing A on it, the same recipe. True today.
4. After adding fuel, focus stays on the fuel button; the blocked recipe's status line updates in place.

### 6.5 Couch-distance readability

[Run] Computed font sizes on the crafting tab:

| Text | 1920×1080 | 1280×720 |
|---|---|---|
| Status line (`.recipe-state`) | 19.2 px | 13 px |
| Material line | 19.2 px | 13 px |
| Bag and chest counts (`Kotis · Kastis`) | 14.4 px | 9.75 px |
| Row state ("Vaata tingimusi") | 15 px | 10.24 px |
| Row mark (○ ● ✓) | 14 px | 14 px |
| Hint bar | 19 px | 15.36 px |
| HUD toast | 13 px | 13 px |
| HUD tracker | 13 px | 13 px |

- Xbox Accessibility Guideline 101 sets minimums of "26 px at 1080p" for console and "18 px at 1080p" for PC, and asks developers to consider "the typical distance from couch to television". (S3) A child on a sofa with a pad is the console case. At 1080p the status and material lines are set at 19.2 px, the row state 15 px and the HUD tracker 13 px. Correction after Codex's review at `057345b`: Guideline 101 measures body height, the rendered pixels from the lowest descender to the highest ascender, not the CSS font size. The table above lists CSS font sizes, so T12 must measure body height on a 1080p screenshot. I expect these lines to stay under 26 px, but I have not measured them.
- [Run] The hint bar's three-space separators collapse in HTML, so the line reads "Kang / ristnupud · Vali A · Valmista või ehita LT/RT · Kategooria LB/RB · Vaheleht B · Tagasi". "Vali A" reads as "choose A". Each pair needs its own element or a visible divider.
- [Opinion] Size by screen height rather than width, so a 16:9 TV and a narrow window both get readable text.

## 7. Test matrix

Scripted checks run in the browser build with a seeded save; family checks need a TV, a pad and a child. Rollback for every row: revert the UI change; nothing here writes new fields to the save, so no save migration is involved.

| ID | Setup | Action | Pass | Likely failure |
|---|---|---|---|---|
| T1 | Empty bag, away from bench, Kivikirka focused | A | Status line shows the bench text with "!" within one frame; no menu message is under the dialog; focus stays on Kivikirka | Message still sent to the toast |
| T2 | Bag 20/20, 2 herbs, at bench | Open Craft | Taimekiud row is not marked ready and shows the bag text before any press | Bag check added to A only, not to the row |
| T3 | Furnace fuel 0, wood 0 in bag and chests | Open furnace | Focus can reach the fuel control; status says wood is 0 | Control still skipped by focus |
| T4 | Furnace fuel 0, 3 wood, 2 iron ore | A on fuel, then A on Rauakang | Fuel 0 to 120 s, then 115 s; bars +1; focus on Rauakang after its A | Fuel spent twice or focus jumps to fuel |
| T5 | Chest with 3 stone at 150 units from the player at the bench | Open Kivikirka | Status names the chest and the distance problem | Chest ignored silently |
| T6 | Craft rank 1, 11 stone, 4 wood | Build Sulatusahi | Detail shows 11 stone; exactly 11 deducted | Base 12 shown anywhere |
| T7 | Pickaxe owned | A on Kivikirka | "Juba olemas" and ✓ stay; status shows the owned text; inventory unchanged | Double craft |
| T8 | Tõrvik focused | RT, then LT | Focus on Tõrvik when its category is shown; otherwise first ready row | Focus to first row |
| T9 | Kivikirka focused, away from bench | B, walk to the bench, A on it | Craft opens with Kivikirka focused | Focus resets |
| T10 | No pickaxe, stone node | A | World text names making a pickaxe, not "Vali kirka." | Old text kept |
| T11 | Both languages | Repeat T1 to T4 in English | Same placement and marks | Untranslated strings |
| T12 | 1920×1080 and 1280×720 | Measure computed sizes | Status, material and row state lines, the bag count and the HUD tracker are at least 26 px at 1920×1080 (today 19.2, 19.2, 15, 14 and 13 px; the bag count is fixed at 14 px in `style.css:55`) | Width-based sizes shrink in a narrow window |
| F1 | Family, TV at sofa distance, pad, fresh save | Play to the first torch | Child states the reason for each refusal in their own words; adult help count recorded | Child presses A repeatedly with no change |
| F2 | Family, same setup | Bag full before fibre | Child frees a slot without help within 60 s | Child leaves the menu without knowing why |

## 8. What Codex would verify on PC

- Whether PC menus draw messages above or below the menu.
- Whether PC checks bag space before showing a recipe as ready. [PC, per Codex] PC checks bag or ground delivery before committing a unique reward.
- Whether the PC fuel control is reachable by pad when there is no wood.
- PC text sizes at 1080p on a TV.
- Whether PC keeps the selection across category changes.
- The herb and smith target switching over 14 cm. [PC, per Codex]

## 9. Sources

A research helper in this session gathered candidates; I re-opened every page below on 18 Dec and found each quoted sentence in the page text, except S11.

| ID | Source | Type | Link |
|---|---|---|---|
| S1 | Xbox Accessibility Guideline 103, additional channels for visual and audio cues | Guideline, archived copy; the page says version 3.2 is current on docs.xbox.com | https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/103 |
| S2 | Xbox Accessibility Guideline 114, UI context | Guideline, archived copy | https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/114 |
| S3 | Xbox Accessibility Guideline 101, text display | Guideline, archived copy | https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101 |
| S4 | Xbox Accessibility Guidelines 107, 112 and 113: input, UI navigation, focus handling | Guideline, archived copies | https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/112 (107 and 113 at the same path) |
| S5 | Don't Starve Together announcements by Klei: 24 Mar 2022 update, hotfixes 501079 (31 Mar) and 502346 (8 Apr), read through Steam's public news feed because Klei's forum refused automated readers | Developer | https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=322330&count=15&enddate=1650500000&feeds=steam_community_announcements&maxlength=0 |
| S6 | Stardew Valley Wiki, Crafting | Official wiki | https://stardewvalleywiki.com/Crafting |
| S7 | Stardew Valley 1.4 full changelog | Developer | https://www.stardewvalley.net/?p=1647 |
| S8 | Minecraft Wiki, Recipe book | Community wiki, not run by Mojang | https://minecraft.wiki/w/Recipe_book |
| S9 | Terraria Wiki, Crafting | Official wiki | https://terraria.wiki.gg/wiki/Crafting |
| S10 | Terraria Wiki, Guide | Official wiki | https://terraria.wiki.gg/wiki/Guide |
| S11 | Game Accessibility Guidelines, reminder of current objectives | Guideline; not re-opened by me (connection failed twice) | https://gameaccessibilityguidelines.com/indicate-allow-reminder-of-current-objectives-during-gameplay/ |

Other lines used from S4:

- Guideline 112: "The movement of focus should always be predictable." Its list of affected players includes "younger players".
- Guideline 113: "The visual focus indicator should always be visible on screen."
- Guideline 107: "A UI should be navigable by using single, non-simultaneous key presses." and avoid buttons that must be "held down for an extended period".
- I found no guideline sentence about returning focus to the previous element when a screen closes. The focus-return rules in 6.4 are my design, supported by Guideline 112's call for predictable focus.

The same site as S11 served its colour page without trouble: "use colour as a back-up for another means of communicating the information" (https://gameaccessibilityguidelines.com/ensure-no-essential-information-is-conveyed-by-a-colour-alone/).
