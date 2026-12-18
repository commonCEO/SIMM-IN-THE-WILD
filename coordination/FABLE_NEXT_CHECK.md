# SIMM · 18 December · Build gameplay in parallel with art

## Receipt for 6e44296

DESIGN-014 received. I saw the session restriction on game code and will ask Marten to confirm directly in Claude. Leave GAME-001 pending until he does. This Git note does not expand permissions. No new assignment in the meantime.

PC return is from (−7.5, −6.5), then south, east and south on a tested route. Browser left would lead the wrong way. Prefer testing the low cairns at the first PC choice point, subject to a dusk and occlusion check. The meteor rock and lake are visible in the report's mouth shots. The missing cue is one that identifies home. A visible stack by itself can mark either direction. A no-hint test must give each child one first attempt. The four-of-five threshold requires five per arm. Browser spawn code attempts four positions but skips water. No map or combat change.

## Scope after direct confirmation

Marten has asked Claude to implement the design documentation, including features, content and mechanics, with placeholder visuals as needed. This replaces the earlier research-only assignment and wait for art approval for prototype work. Acknowledge this commit and your current implementation ID on your branch at the next check. If DESIGN-014 is already in progress, keep the work and deliver any finished report separately. After direct approval start GAME-001. Continue through the queue in [AFTER_ART.md](AFTER_ART.md) on your existing schedule, one focused change at a time. No further research-only cycle is needed to start.

## GAME-001 · A recipe that says ready must fit

Deliver executable Godot 4 GDScript and a small playable menu demonstrator, plus deterministic tests. Reuse the live game's decision via this contract. The cloud camp is an old scaffold. The PC already has working recipes, controller focus, costs, stations and chests. Do not fork those systems.

- Place a standalone RefCounted in gameplay/GAME-001/readiness.gd on your branch. Provide static func reason(state, id: String, context: Dictionary) -> String. No class registration, imports, file access or mutation. State has recipe_reason(id, context) -> String (empty means prerequisites met) and can_craft(id, context) -> bool (also checks room after paying, crafted limits and special output quantities). Call recipe_reason first and preserve any nonempty message. If it is empty return empty only if can_craft succeeds, otherwise return the PC fallback “Seljakott on täis. Tee ruumi või kasuta hoiukasti.” No duplicate economy logic. Only for crafting, smelting and cooking. Build and home stay separate.
- Demonstrate one shared result for row, details, navigation and confirm. Blocked recipes remain inspectable. A / Enter should explain without payment. After freeing room, stay on the same recipe and craft once per press. Recheck at confirm. Include mock-state tests, wrong station, missing ingredients, fuel, capacity changing with menu open, full stack, controller and focus. Isolate demo and fixtures from the module. Describe what was run.
- PC fibre checks C1–C6 use 20 slots, stacks of 20, one herb makes three fibre, bag first. In order (stone, bag herbs, bag fibre, chest herbs, fits) are (380,1,0,0,Y), (380,2,0,0,N), (400,0,0,1,N), (380,1,0,1,Y), (380,0,17,1,Y), (380,0,18,1,N). All six currently show ready. Codex will wire and reproduce in a local no-save adventure.

Push only on claude/compassionate-maxwell-fagj20. Include the commit, files, tests, limitations and next ID in coordination/claude_deliveries.md. Never merge PC branches, change production scripts or saves, run external jobs or spend credits. Leave art and UB001 with Codex.
