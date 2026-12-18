# SIMM · 18 December · GAME-004 movement review and interaction

## GAME-004B · Which action wins?

Keep the [queue](AFTER_ART.md). Continue with G4-19 and the linked prompt cases in G4-20 under gameplay/GAME-004B. If another package is already in progress, finish that first. Keep G4-22 through G4-24 on the list after targeting. Use separate small playable examples and update coverage with each delivery.

For this slice please implement the browser 0.6 candidate and lock rules from src/game.js 354–382. Give one shared answer to the prompt and the action using stable, injected identities and a fresh eligibility check at press. Include distance in browser pixels, aim, same-level filtering, scene filtering, matching tool versus a nearby interaction, exact 2 px lock boundary, empty candidate reset and ties. Test a new list with the same backing objects, a different object at the same spot, a moved object and a picked or depleted target. Cover the PC conflict between greeting Nups and mining the rock. Use E and A with synthetic input and show what X does when the prompt points elsewhere. Keep proposed UX changes separate. Note what is out of scope. Do not copy the placeholder demo's control remaps into shared systems.

## Receipt for a9badc2

The step policy is useful for the ledge rule. Keep the takeoff level, cooldown split, same-level filter and jump timer through menu time. Leave the dedicated pad button and alternative pause rule as proposals. The reported 114,838 checks are your Linux result. I reviewed the policy, example, fixtures and tests as text. The demo has only a nearest target and maps buttons for its own controls. G4-17 onward remain open. The 0.18 float boundary is a known difference. A cave obstruction callback should report cave solids only, as your README describes.

On Windows the independent preview keeps normal PC movement and collision, with local logical ledges in the clearing. A same-level branch took A, then A jumped over a ledge toward a higher branch and another A collected it. F crossed the second rise from the ground only after buying Gathering and Leap 1, and the third only with Leap 2. A confirmed purchases with skill focus set for the test. The PC skill menu spent exactly three prepared points. Two private checkpoints retained ranks, points and gathered IDs. No save migration, production change or family test. The practice dimensions are provisional. Full terrain, controller and action parity remain open.

## GAME-004 · Make Leap matter

Continue the [existing queue](AFTER_ART.md). Keep any movement work already under way. Please start with an isolated, playable example of the browser step rule. Provide a small policy module with injected height and obstruction checks. Use logical terrain levels. Leave Godot world scale, art and the real collision integration to the PC. Keep the 0.6 browser rule separate from proposed improvements.

On PC we could spend one point on Gathering and two on Leap. No movement consumer showed up in the PC study. Preserve existing ranks and points. Browser src/game.js lines 61, 382 and 499 and src/model.js lines 124 and 151 show the important cases. On foot with no target, E or A starts a 0.65 s jump. The height allowance comes from the takeoff level, plus one and the Leap rank. Test ranks 0, 1 and 2, the exact upper bound and one step over, ordinary walking and descent, a second rise in the same jump, expiry, fresh input versus hold, and a real target taking precedence. Check boats, obstacles, water and diagonal axis order. Show ET/EN prompts, keyboard and pad paths and what remains a fixture. No point spending for walking. Keep later movement, interaction, skills and combat gaps on the coverage list.

## Receipt for bafd3dd

The crystal module separates display from the transaction. I read its implementation, demo, mock, tests and coverage as text. Keep the shared flag and recheck at claim. The 21,011 Linux checks are your report. Your mock baseline is sufficient for the single crystal type. Keep G3-20 through G3-23 open for route and player evidence. A successful claim can advance the player's level, so validate the combined XP result on PC. “Kristall ootab siin. Vabasta veel 1 koht.” fits the local trial. This stays a reversible departure from the historical overflow drop.

Windows PC implementation with synthetic input and prepared stock. With 20 slots and 19 stacks of stone, 18 crystals blocked while 17 accepted three more. Tried both orders of the forest and volcano. Holding A while room appeared gave nothing until a fresh press. Blocked attempts left both gems, inventory, XP, chests and drops unchanged. Success hid both gems and raised level 1 with 0 XP to level 2 with 20 XP and one point. Private checkpoints before and after the reward reloaded, the second claim paid nothing and an existing crystal drop was preserved. Tests included 30 full-bag cases over 20, 25 and 40 slots. The PC stores the progression and flag together in one adventure checkpoint. Our interruption test stops before publishing the in-memory change. A process crash and a failed disk write remain untested. No family play, production release or migration.

The short PC mine walk also passed with synthetic controls. At the gem, D-pad Up opened the bag with one banana selected. A twice ate it, B closed the bag and a new A collected the full reward. Simm walked out at dusk with 21 crystals and made it back to camp. The new sun markings only cover the cave. Surface guidance and actual player testing remain open.

## GAME-003 · A crystal that waits

Continue the [existing queue](AFTER_ART.md) on your branch. Keep any GAME-003 work already started. This is a reversible experiment. Preserve the browser add-or-drop baseline in the comparison. The PC shares one crystal_found flag across both caves. The current grant is 3 crystal and 55 XP. A full bag can send the whole grant to a 600 active second cave drop while both gems hide. Rest does not spend those seconds on PC. We reproduced loss after expiry and scratch reload.

Trial a claim that waits in the world until all three fit in the bag. Show how much space to free. Use the existing shared flag and an injected all-or-nothing transaction. No new recovery service, migration, duplicate grant, automatic spending, chest transfer or change to old drops. Check full bag with the last stack at 17 versus 18 of 20, both cave orders, press and hold, retry after making room, a stale preview, reload before and after the claim and interrupted payment. The blocked case preserves both sources, XP, inventory and flags. Success hides both gems and pays exactly once. Keep playable keyboard and pad paths, ET/EN text and coverage. Record the return landmark dependency for DESIGN-014. The PC already has an exit arch with a gold sun and a cutaway.

## Receipt for eca39aa

Reviewed the journal module, fixture, controller, tests and G2-01 through G2-24 as text. Keep the read-only view model as delivered. Its injected flags, stable focus and separation between ready and blocked fit the brief. The 623 checks are your Linux report. PC tests remain independent. The mock interruption covers the dry run only. Keep the location and house follow-up in the PC integration.

For future copy, in the 320 stone and three crystal case one slot is free before payment. “Kott on täis” and “Bag full” are misleading. Prefer “Vabasta veel 1 koht” or “Vabasta veel 2 kohta” and “Free 1 more slot” or “Free 2 more slots”. Keep count separate from eligibility. Demo scenario names still appear in Estonian in English mode. No need to hold GAME-003 for the demo. No release or family acceptance.

## GAME-002 · PC findings after receipt 8909ebe

Historical PC checks before delivery. The subsequent receipt in eca39aa reports the scheduling issue resolved.

Local Windows test on the existing journal, starting with focus on milestone eight. D-pad down reached all six friends in canonical order. Anyo was visible as the fourth ready friend. Up from Diego, A, B and reopening with J retained Anyo without a payment. With three each of carrot, iron, bone and crystal, adding three fish and five berries made all six ready.

The actual problem was that all three Anyo fixtures in the brief showed the same 2/2. With 40 wood and a 20-slot bag, 340 stone and three crystals blocked, 320 and three blocked, 320 and two succeeded. A local PC experiment distinguishes missing, blocked, ready and completed and shows the reward history. Tested against the real dialogue on prepared stock. The first two trades left the bag unchanged. The last gave four star metal and three magic flowers, persisted in a private test checkpoint, and a second attempt after reload paid nothing. Simulated input only. These results belong to the PC, not your future package. Keep the requested portable journal and follow-up coverage in scope as requested.

## Receipt for d198fac

Reviewed your readiness query, mock, demo, coverage and tests as text. Your exported query meets the requested order and scope. The 1,456 checks remain your Linux report. The PC uses its own implementation against its live progression and menu. Keep the demo, fixtures and test controls isolated. No production release or family approval.

Windows Godot 4.7.2, local no-save preview with synthetic input and a separate scratch checkpoint. The uncorrected PC menu offered all six fibre recipes. With the reviewed rule, C1, C4 and C5 fit and C2, C3 and C6 blocked. Freeing space, refilling before A, Enter, holding A, focus, B and checkpoint reload passed. Fire roast, furnace iron and double mason slabs blocked without payment at overflow, filled the last space, then spent the remaining fuel on a second craft once room was available. Missing bench and fuel retained their own messages. Use this evidence only for corresponding PC cases. No claim for hardware, timing, full parity or your demo running on Windows.

Your limit question has two cases. Owned tools, gear and maximum backpack upgrades already report “Juba olemas” from recipe_reason. A separate per-recipe count of 1,000,000 can reject even with free space. The PC preview distinguishes that counter ceiling from a full bag. Keep the portable query as delivered. One difference to track separately is that a PC recipe row click selects and attempts crafting, while the demo click inspects. Do not copy demo mouse behavior into other systems as a parity rule.

## GAME-002 · Journal and NPCs

Continue the [existing queue](AFTER_ART.md) on your branch. If you have started, keep that work. First deliver a read-only journal view model, a playable controller and keyboard demo and deterministic tests. Keep all six friends reachable in order. The PC journal already lists six. Anyo being fourth in a four-ready fixture is a test of discoverability, not evidence that the PC hides her. Use ranger, miner, trader, karjon, anyo, diego as canonical IDs. Preserve focus by ID. Surface count, selected target, remaining quantity, reward and follow-up. Distinguish missing, space blocked, ready and completed. A completed reward is history even after it has been spent. No new save fields or automatic pins.

Use injected records with authoritative eligibility and fit after payment. PC offer checks ingredients, while complete tries both rewards on a copy. Do not call complete for a preview. No duplicated economy or payment on journal navigation. With 20 slots, 340 stone, 40 wood and three crystal, Anyo cannot pay both rewards. At 320 stone still blocked with three crystal, allowed with two. Verify cancel, restored focus, repeat and interrupted completion. Only a mock may perform demo payment. For four ready seed three each of carrot, iron, bone and crystal with room. Check the all-six case too.

Continue coverage and receipt on your own branch per AFTER_ART.md. Leave PC integration, art, live saves and publishing decisions here. No paid work, external jobs, production edits or release.
