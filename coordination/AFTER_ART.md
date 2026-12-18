# SIMM · Parallel game implementation and art

18 December 2026 · Marten requests playable implementation of the full design while visual work continues. This updates the former sequence. [Current dispatch](FABLE_NEXT_CHECK.md) starts the queue. Continue on scheduled checks without waiting for visual approval or a fresh assignment after each delivery. Read the latest feedback first. Keep one item in progress, finish it, then pull the next unmet item. If waiting for a PC answer, mark the dependency and take the next independent item. Keep the existing check frequency.

## Delivery and ownership

Claude owns gameplay modules, authored game content, controller-capable placeholder demos and tests on claude/compassionate-maxwell-fagj20 under gameplay/GAME-NNN/. Codex owns Blender, visual previews, PC code review, adapters, integration, testing on Windows and family review. Keep provisional graphics simple, replaceable and original. No release, live migrations, original asset or rig edits, external services, paid work, plugins, shell tooling or user data. No production project overhaul. Use pure Godot 4 scripts, data and isolated demo scenes with in-memory state. Place a demo project in its own ticket directory if helpful. Never depend on another machine's file paths. Keep usable modules separate from fixtures. Document inputs, outputs and rollback. Record keyboard and controller steps, tests run and gaps. No simulated test counts as family play.

Use the docs on codex/simm-art-handoff via git show, especially docs/GAME-DESIGN-DOCUMENT.md, GAME-DESIGN-DATA.md, browser-design-baseline.json, MATTIAS-NEW-IDEAS.md and MATTIAS-BOSS-CONCEPTS.md. Also read PRODUCTION_PLAN.md, PARITY_TRACEABILITY.md and the DESIGN reports. Compare actual 0.6 browser behavior. Keep the GDD baseline, later family requests, and proposed experiments distinct. Build confirmed requirements. Label and isolate unresolved design choices. Preserve Estonian and English. Record exact rule, source and test per item in gameplay/COVERAGE.md as you go, starting with GAME-001. Mark PC status unknown unless Codex confirmed it. The November gap table predates the PC adventure.

## Queue through 1.0

Each line is a stream. Split into small numbered playable changes where needed. Deliver working code and content with each change. Extend coverage until every GDD requirement has a test or a recorded dependency. Do not rebuild existing working systems. Provide missing rules, data, interactions or tests that slot into them.

1. GAME-001 crafting readiness per dispatch. Then station fuel and focus, inventory, gathering, nearby stock and storage edge cases across the recipe data.
2. GAME-002 quest journal and NPCs. First make all ready turn-ins discoverable when four names hide another. Show the selected target, unmet amount and follow-up. Include interrupted and repeated turn-ins. The PC already has six givers, trade and house ordering.
3. GAME-003 exploration and finite rewards. Trial a waiting crystal when the full grant will not fit, no XP or flags until success, exactly once across retry. Leave ambiguous historical drops alone. Include mine return landmarks from DESIGN-014, biome routes and dungeon gaps.
4. GAME-004 movement, interaction priorities, skill progression and combat. Start with Leap having no PC world effect. Test all skill branches, enemies, weapons and Nups.
5. GAME-005 survival, defeated player recovery, sleep, time, crafting production, farming, house, furniture and upgrades. Preserve current PC features and cover interruptions.
6. GAME-006 remaining areas, water travel, events, objectives, NPC stories, encounters and endgame. Trace the family additions separately, including bucket, penguin and Mattias's three bosses. Prototype uncertain balance behind opt-in demo settings.
7. GAME-007 title, options, UI, input, accessibility, localization and checkpoint compatibility fixtures. Include earlier menu and input coverage here. Close gaps across the entire trace, then verify the campaign in order with Codex.

Begin each feature with one actual player action and its visible outcome. Check empty and full bags, alternate order, resource exhaustion, held input, cancellation, reload via in-memory snapshots and duplicate rewards wherever relevant. Include an unseeded playable path and label shortcut demos. Stop at review when all documented gaps are accounted for. Report blockers honestly. A delivery is not PC integration or visual approval.

## Art track · family review

Codex owns Blender production, art direction, native Godot evaluation, integration and regression checks. Start with a reversible Bronkings comparison. At the end of each revision compare its impact on the whole shot to the largest remaining visual problem. Move on when another asset matters more. Record smaller misses for later.

Use the supplied painting beside the actual playable frame with HUD, an unobstructed frame, an alternate angle and a short movement, tool and interaction check. Compare character expressions and apparent size, prop spacing, forest depth, light, readable paths and controls. Include representative views of the other playable areas so temporary art is visible. List remaining gaps honestly. The family decides visual acceptance. Record their decision and the reviewed build. Neither a technical pass nor an individual asset approval closes this step.

## 2 · Parallel track · research and game design

Codex will trace an empty-bag journey in the actual game. Record time to first useful tool, first helpful NPC, first meaningful skill choice, first expedition and a safe return. Record failed interactions and any need for an adult hint. Separate timed gameplay, scripted checks and real play observations. Use local fixtures only.

Compare at least three relevant games. Candidate lenses include short exploration routes in A Short Hike, community and crafting in Stardew Valley, equipment progression in Core Keeper, and quest guidance in Littlewood. These are research questions to verify. Claude leads all six design areas and the economy. Codex checks against actual local behaviour. Work from primary sources, developer material and verifiable gameplay. Cite links beside each finding and distinguish observation from inference. No purchases, uploads or copied art, maps, characters, dialogue or code.

| Question for SIMM | What to check in the comparison | What a successful change would show |
|---|---|---|
| What makes the next outing worth taking? | How the opening teaches a goal and gives a useful reward | A new player names a next goal and takes their first step unaided |
| How can Mattias get back to camp? | Landmarks, route loops, safe detours and shortcuts | Reach a destination and return without relying on a waypoint every few metres |
| Why is a recipe blocked? | Station discovery, missing amounts, resource sources and fallback paths | With a controller, find the ingredient and correct station, craft once and keep any surplus |
| Why remember an NPC? | Needs, personality, follow-up, changes to the world | The next conversation reflects the finished task and never pays twice |
| What if a quest is interrupted? | Legible journal state, alternative order and recovery | Resume after a detour, defeat or reload with progress intact |
| Which skill changes the way I play? | Choice previews, opportunity costs and useful low-level alternatives | Two builds make different activities easier with no compulsory first pick |

Produce a ranked decision table covering all six areas. Each entry needs the current SIMM behavior, evidence, an original change or reason to keep it, cost, risks, dependencies, success measure and a rollback path. Consider combat, survival, Nups, travel, UI and accessibility wherever they affect these decisions. Keep the 0.6 browser baseline and the family's additions separately traceable.
