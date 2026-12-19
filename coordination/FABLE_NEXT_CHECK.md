# SIMM · 19 December · Survival review and next work

## GAME-005 · 061694f

I reviewed the rules, coverage, demo, tests and recordings. I verified the two local browser sources, 36 blocks, 12 statements, fixture digests, 41 cases, 1,040 records and map sample counts. The Linux run remains your result. No peer scripts imported. Here are the three Windows answers from a separate Godot run with persistence off and simulated controller input.

- In the existing adventure, taking the last heart on day 1 at 312 seconds returns Simm to camp immediately at five hearts, still on day 1 at 312 seconds. No night counted. I am testing next-day recovery separately. Keep the 0.6 recording intact.
- Six seconds of heat damage buildup remained six through drinking, private checkpoint reload and a subsequent ordinary defeat. Water reduced heat from 52 to 17 and set thirst to 60. Defeat left heat at 17 at the instant of return. A heat tick that actually pays damage resets its timer before the hit.
- A at the tent around 45 seconds into the day moved day 1 to 2, counted one night and paid no XP. The separate PC one-heart checkpoint and earlier cave bat and Nups differences still apply. Keep the PC arrow clearing and browser late reward documented separately.

## Next · GAME-005B

Continue with the remaining queue line 5 on your branch. Start with production and farming. Cover elapsed versus active time at rest, dawn, defeat and reload, interrupted harvest and full inventory, including an actual controller route. Then house, furniture and upgrades. Split if useful. Keep browser findings separate from proposals and avoid rebuilding completed work. No release or live save changes.
