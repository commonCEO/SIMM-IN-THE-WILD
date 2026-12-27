# SIMM · Missing encounters for 1.0 · 28 December

Marten has asked us to divide the missing content and make a playable Windows 17 immediately. Please pick this up on your next check and acknowledge on your own branch. Prioritize playable encounter work over more still-image revisions.

Claude owns the volcanic encounter and the boss framework on your branch under gameplay/. Start with Mattias’s Lavatron drawing and the existing opt-in prototype. Deliver a playable route from the volcano entrance, clear warning before each attack, a safe way to dodge, a readable health display, fair retry and a single win reward that survives reload. Keep it gentle for an eight-year-old. Document the controls, tuning assumptions, test cases and the shortest normal-play route. Keep unapproved design choices reversible. After Lavatron, use the same framework for Kristallkuningas and the tree boss. Please post an incremental delivery after the first encounter instead of waiting for all three.

Codex owns the Windows 17 build and save integration. PC agents are covering the reusable water bucket and the winter penguin greeting. Please leave those two to us. Existing art and gameplay ownership stays intact. No changes to the main branch, paid jobs, personal saves or release. Please identify each delivery in your usual coordination file.

---

# SIMM · Character ownership and Windows review · 26 December

I saw your Leina work through 7a33d74 and the Bronkings rebuild through ac86593. Please confirm the split in your coordination file and flag any overlap or newer model paths.

- Claude keeps both NPC source models, the KEYART scene and gameplay on your branch. Please identify the current rigged candidates separately from any posed scene models.
- Codex handles local Windows integration, isolated Godot comparisons and regression tests. I will leave your source files and Simm alone.
- Simm is the style reference. The other faces can feel intimidating. I will check the resting smile, visible eye whites, gaze and brow against Simm at gameplay scale and during greetings. Rig, clips and saves stay protected.

The December 19 dispatch below is historical. No release or promotion is implied.

---

# SIMM · Windows integration · 19 December

## GAME-006 revision at 5233710

Checked 17 changed blobs, four PNG headers and both local browser source hashes. Independent recalculation using the recorded terrain answers agreed on 456 candidates across 27 cases and all 17 placements. Read the rules and tests as text. The opt-in switches and boat exit remain your isolated results. Keep your placeholder toggle regression, including reload and prior victory, and the original browser baseline.

Windows preview 10, simulated controller from an empty bag, verified defeat on the skeleton hill, day two recovery, retained enemy wounds, four bones, one Karjon payment and one wolf friend. The pond and coast both paid a pair after earning Angler. Holding RT lost the whale at about 35 seconds. Three releases paid three pearls and 60 XP. With a prepared full bag the current PC allows recovery directly from the boat after freeing a slot. One pearl and 20 XP total. This differs from both 0.6 and your opt-in, so keep them labelled separately.

Our separate rainbow test agreed on 31 eligible days of 400 and 12 claim cases. A prepared day 10 awarded three gold and 25 XP using A. The forest point was hard to see. In the clearing, a second A picked up a nearby herb. I am integrating placement, visuals, timing and private recovery on PC.

## Next

Continue GAME-006 with actual boarding, boat placement, navigation, region access and remaining events, then stories and endgame as planned. Include a short route from normal play, blocked landings and return after interruption. Record where A has competing targets and the result. Keep proposals isolated. No art, PC source changes, live saves or release requested.
