# Gameplay coverage

One row per rule. "Linux headless" is the result of the item's own tests in a Linux container with Godot 4.7.2. It is not a PC, Windows, controller-hardware or family-play result. "PC" stays unknown until Codex confirms it on the PC, and then quotes Codex's report. Fable has not run the PC.

## GAME-001: crafting readiness

Module: `gameplay/GAME-001/readiness.gd`. Tests: `gameplay/GAME-001/tests/run_tests.gd`. Spec: Codex coordination notes `e081307` and `0fb8bad`. GDD means `docs/GAME-DESIGN-DOCUMENT.md` on Codex's branch.

PC column source: Codex's review at `52a56ac`. Codex ran Windows Godot 4.7.2 in a local no-save preview with synthetic input and a separate scratch checkpoint, using the PC's own implementation against its live progression and menu. Codex's limits: the evidence applies only to the matching PC cases, with no claim for hardware, timing, full parity or this demo running on Windows. B and checkpoint reload also passed there.

| ID | Rule | Source | Test | Linux headless | PC |
|---|---|---|---|---|---|
| G1-01 | The row, the details panel, focus moves and confirm show the same reason for a recipe | Codex `0fb8bad`; GDD "Ühine menüüraam" | `test_one_shared_result` (7 scenarios × 4 places × 2 fuel states × 8 recipes) | pass | unknown: not reported as a separate PC check |
| G1-02 | `recipe_reason` is asked first and a non-empty message is returned unchanged | Codex `0fb8bad` | `test_contract_order` | pass | pass per Codex: missing bench and fuel kept their own messages |
| G1-03 | Empty `recipe_reason` and false `can_craft` return "Seljakott on täis. Tee ruumi või kasuta hoiukasti." | Codex `0fb8bad`; `src/game.js:267` | `test_contract_order` | pass | pass per Codex: C2, C3 and C6 blocked (message text not quoted in the report) |
| G1-04 | The module registers no class, loads nothing, touches no files and changes neither state nor context | Codex `0fb8bad` | `test_module_is_read_only` | pass | not applicable: the PC uses its own implementation. Codex reviewed the exported query as text and said it meets the requested order and scope |
| G1-05 | Fibre fit with 20 slots, stacks of 20, one herb to three fibre, bag paid first: C1 fits, C2 no, C3 no, C4 fits, C5 fits, C6 no | Codex `0fb8bad`; GDD section 5; `src/model.js:3`, `:83`, `:131`, `:137` | `test_c1_to_c6` | pass | pass per Codex: before the rule all six offered fibre; with it C1, C4 and C5 fit and C2, C3 and C6 blocked |
| G1-06 | At the wrong station the recipe explains the station and confirm pays nothing | `src/game.js:250`, `:313` | `test_wrong_station` | pass | pass per Codex: missing bench kept its own message |
| G1-07 | Missing items count the bag and the nearby chest. A blocked recipe stays focusable and inspectable, and confirm explains it without paying | GDD "Puuduvate materjalidega retsept jääb valitavaks ja uuritavaks"; `src/game.js:254`, `:427` | `test_missing_ingredients` | pass | unknown: not reported |
| G1-08 | A fire or furnace without fuel blocks before ingredients. Each cook or smelt burns 5 s of fuel | `src/game.js:253`, `:267` | `test_fuel` | pass | pass per Codex for the fuel message and for spending the remaining fuel on a second craft; burn per craft not reported |
| G1-09 | When room changes with the menu open, confirm checks again, stays on the same recipe and crafts at most once | Codex `0fb8bad` | `test_capacity_changes_with_menu_open` | pass | pass per Codex: freeing space and refilling before A |
| G1-10 | Output that overflows a stack needs a new slot. Ingredient slots freed by paying count | `src/model.js:83`, `:84` | `test_full_stack` | pass | pass per Codex: fire roast, furnace iron and double mason slabs blocked without payment at overflow and filled the last space |
| G1-11 | Crafted limits: the fixture reports "Juba olemas". A limit known only to `can_craft` shows the full-bag text | `src/game.js:249`; Codex `0fb8bad` | `test_crafted_limit` | pass | answered by Codex: owned tools, gear and the largest backpack already report "Juba olemas" from `recipe_reason`. A separate per-recipe count of 1,000,000 can reject with free space, and the PC preview tells that apart from a full bag. Query kept as delivered |
| G1-12 | Only crafting, cooking and smelting recipes use the module | Codex `0fb8bad` | `test_scope_craft_cook_smelt_only` | pass | Codex reviewed the scope as text and accepted it; no separate PC check reported |
| G1-13 | One press of A, Enter or Space makes one decision. Release and key repeat do nothing | GDD "Kinnitamine käivitab ühe tehingu" | `test_scene_confirm_once_per_press` | pass (synthetic events) | pass per Codex: Enter and holding A |
| G1-14 | Focus: D-pad, stick past 0.40, first step at once, repeat after 260 ms then every 85 ms. LT/RT switch category and keep each category's focus. Focus never crafts | GDD controller table and timing paragraph; `src/game.js:556`, `:558`, `:559` | `test_scene_controller_focus` | pass (synthetic events) | focus passed per Codex; timing not claimed |
| G1-15 | Mouse hover does nothing. A click selects for inspection and does not craft | GDD "Fookus ega hiirega üleliikumine ei valmista eset" | `test_scene_mouse_inspects_only` | pass (synthetic events) | differs: a PC recipe row click selects and attempts crafting. Codex: the demo's click is not a parity rule for other systems |
