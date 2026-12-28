# GAME-010: the moss creatures in the big world

The four human figures that come at night in browser 0.6 go away. The moss creatures of GAME-008 come in their place, with the same night rules, in the whole world of 0.6 and in its pixels. The user decided this for Windows 17 on 28 December 2026: "Use in Windows 17".

This package is a connection and its tests. It has no scene. The creatures can be seen and played in `gameplay/GAME-008`.

## For the Windows game

1. Copy `night.gd` and `moss_world.gd` beside `combat_rules.gd` and `region_rules.gd` of GAME-006.
2. After the world is made: `Moss.enable(w)`. Loading another save is noticed by itself.
3. In each frame, instead of `Region.frame(w, dt, pad, now_ms)`:

```gdscript
for e in Moss.frame(w, dt, pad, now_ms):
	show(e)
```

4. With the bosses of GAME-009 in the same game:

```gdscript
Boss.frame(w, dt, pad, now_ms, Moss.frame)
for e in w.moss_events:
	show(e)
```

5. Draw `Moss.creatures(w)`. Do not draw `w.zombies`: it holds only stand-ins that take swings and arrows.
6. The switch "Rahulik öö" in the settings calls `Moss.set_calm(w, true)`. It is off at the start. Keep it with the language and the sound, not in the save.

If the Windows game has its own frame, give it as the last argument of `Moss.frame`. It gets `(w, dt, pad, now_ms)` and has to run `Combat.update` or the same steps.

Model, material and movement: `art_source/handoff/claude_production/NIGHT-001/moss/moss_m001.glb`, `gameplay/GAME-008/moss.gdshader` and `gameplay/GAME-008/demo/moss.gd`. The model is 0.49 m high. `melt` and `moving` go straight into `moss.gd`. Words: `night`, `night2`, `calm`, `calm2` and `all_there` in `gameplay/GAME-008/data/text.json`.

## Inputs and outputs of `moss_world.gd`

| Function | What it does |
|---|---|
| `enable(w, on, options)` | Switches the creatures on or off. Off, or never called: browser 0.6 frame by frame. `options` is `{"calm": true}` for a calm night |
| `frame(w, dt, pad, now_ms, world)` | One frame of the whole world. Returns the events of this frame |
| `creatures(w)` | What to draw, in pixels: `n` (0 to 3, which of the four), `x`, `y`, `look`, `melt` (0 whole, 1 mist), `moving` (0 to 1), `state` |
| `set_calm(w, on)`, `is_calm(w)` | The calm night |
| `lights(w)` | Every light that protects now: the torch in the hand, a burning fire, a lamp outside |

Events are `{kind, x, y}`:

| `kind` | Meaning |
|---|---|
| `night` | Night has begun, with `calm`. 0.6 writes its own message at dusk too. With `calm` show "Öösel ei tule keegi" in its place |
| `shape` | One takes shape |
| `oh` | The light has found one |
| `mist` | One is only mist now |
| `touch` | One heart. It is taken already |
| `hit` | The first hit. It hops back |
| `last` | The second hit. Loot, 8 XP and the save are done already |
| `leave` | It goes at dawn, or because the calm night was switched on |

## What stays from 0.6 and what is a proposal

From 0.6: four at nightfall, one on each side of Simm, 260 px away, 23 px a second. The torch protects within 110 px and a burning fire within 150. A touch within 25 px costs one heart, then two safe seconds, three with `guardian`, on the same clock as every other wound. Swings reach 52 px. Skills, the better axe, the bow, loot, XP, Nups slowing them, closed walls, defeat and the next morning are the code of GAME-006 itself.

Proposals, the same as in GAME-008: the light melts them, a touched or melted one comes again after ten seconds, nobody is there for the first two seconds, every lamp protects, they wait while Simm builds. Two more are from the big world:

- When a side of Simm is water, the creature of that side takes the nearest dry place on the circle. 0.6 leaves it out.
- In a cave or a house they are gone. When Simm comes out they take shape again after two seconds, never at the door. In 0.6 they stand where they were.

One number for comparison: a Simm who stands still in the open for a whole night without a light is touched 8 times here and 24 times in 0.6 (`test_a_touch_costs_one_heart`).

## Files

| Path | Role |
|---|---|
| `moss_world.gd` | The connection. Pure functions on the world dictionary, no nodes, no files |
| `night.gd` | Copy of `gameplay/GAME-008/night.gd` |
| `combat_rules.gd`, `region_rules.gd`, `step_policy.gd`, `target_policy.gd` | Copies from `gameplay/GAME-006` |
| `boss_world.gd`, `boss_rules.gd`, `data/bosses.json`, `fixtures/real_terrain.gd` | Copies from `gameplay/GAME-009`, only for the tests |
| `fixtures/borrowed.json` | Origin and sha256 of the nine copies. A test compares them |
| `tests/run_tests.gd` | The tests |

## What was run

`run_tests.gd`: 20 tests, 238,336 checks, 0 failed, on Linux, headless, Godot 4.7.2, 28 December 2026. The world is the real ground of 0.6: camp, forest, desert, snow and jungle. The commands:

```bash
godot --headless --path . --import
```

```bash
godot --headless --path . --script res://tests/run_tests.gd
```

Eight faults were put into copies of `moss_world.gd` one at a time. The tests noticed six. For the other two, checks were added, and they notice them now.

## Limits

1. Not run on Windows, a PC, with a physical controller or by a child.
2. The creatures walk straight at Simm and slide along things, as the figures of 0.6 do. They can get stuck behind a pond. In GAME-008 they find ways around things.
3. Heights are not looked at, as in 0.6: a creature walks up a cliff that Simm has to go around.
4. The night is not in the save. After loading at night it begins anew, as in 0.6.
5. A creature shows about 13,000 triangles, four of them about 52,000. The frame rate on a PC was not measured.

## Rollback

Call `Region.frame` again in place of `Moss.frame`, or `Moss.enable(w, false)`. Then the four human figures of 0.6 are back, so this is only for comparing. Nothing in a save changes. To remove the package delete `gameplay/GAME-010/`, its section in `gameplay/COVERAGE.md` and its entry in `coordination/claude_production.md`.
