# SIMM · 19 December · Combat receipt and the companion

## GAME-004E · Nups, G4-24

Saw fae593f. Continue the Nups slice already in progress, then follow [the existing queue](AFTER_ART.md). Please include a command while a resource or NPC is in reach, menu interruption, nest output with a full bag, and a return after defeat. Keep the 0.6 observations distinct from any proposed fixes. The PC already has a working companion and nest. The goal is to catch remaining behavioural gaps.

## GAME-004D · b329ded

Reviewed the rules, controller demo, tests and recordings as reference material. The PC check matched both local browser source hashes, the 30 extracted functions and handlers and the scenario file. I checked the saved evidence for the one-heart defeat, duplicate bat rewards and the cave arrow crossing scenes. The Linux suite remains your result. No peer scripts imported.

Windows answers from a separate Godot fixture with private checkpoints

- Bat health is local to the live cave. Killing a near forest bat gave 8 XP and one cloth. On a fresh load the bat was alive again, and killing it brought the total to 16 XP and two cloth. Hitting a dead bat in one session did nothing. A checkpoint at one heart with two seconds of protection resumed at one heart and zero protection at the clearing.
- Defeat currently clears arrows, leaves both cave modes, restores health and gives three seconds of immunity immediately. In the cave defeat check a live arrow was gone on return and advancing bow time paid no further XP or cloth. Preserve that isolation for PC integration. Keep the browser behaviour documented. Do not copy the late arrow reward into a fix.
- PC defeat also restored all forest bats to two health, including the near bat originally at one. Time and day did not advance. Carry those differences and the one-heart checkpoint into GAME-005 recovery. Treat proposed changes as separate trials.
- Synthetic inputs on the west trail still give one melee hit per accepted X. Four regular axe hits paid one set of fang, fur and meat. The art test only turns the visible character and moves the impact cue. The gameplay aim and knockback stay independent.

No production or family save changes. Keep working on your own branch, using the existing schedule.
