# GAME-009: the volcano encounter with Lavatron, and the rules for bosses

A playable route from the volcano entrance to Lavatron's present, built for an eight-year-old. Lavatron comes from Mattias's drawing. The rules know nothing about Lavatron: the next two bosses need a new block of data, a model and their attacks.

Everything is off until it is switched on. Every number is a proposal that stands in `data/bosses.json`; nobody in the family has confirmed the attacks, the present or the place yet.

## Start it

```
cd gameplay/GAME-009
godot --headless --import --path .      (once)
godot --path .
```

## Controls

| What | Controller | Keyboard and mouse |
|---|---|---|
| Walk | left stick or D-pad | WASD or arrows |
| Swing | X or RT | space, or a left click towards the place |
| Bow: hold, aim, let go | X | space |
| Go in, go out, take the present, greet | A | E |
| Tool | LB, RB | 1 to 6, or a click on the tool |
| Pause, calm fight, language, sound | Start | Esc |

Test keys, not for a player: F5 new start, F6 to the door of the hall, F7 one knock before the end, F9 save and load, F10 encounter off or on.

## The shortest way through

1. Walk up to the volcano. The sign shows A and "Sisene". Press A. (0.6 asks for a pickaxe and a torch; the demo starts with both.)
2. The light of the way out is behind Simm. The yellow arrow points to the right: corridor, east room, up to the stone faces. 10 seconds without a detour.
3. Lavatron sleeps in the middle of the round floor. It wakes when Simm comes near.
4. A place on the floor turns red and fills with yellow. Step out of it before it is full. Lavatron strikes only there.
5. Lavatron is out of breath now and sits down for 4.5 seconds. The sign shows X and "Lavatron puhkab! Löö". A swing counts double.
6. At the half mark of the green bar Lavatron shakes itself and has two new attacks. This half is kept, also after a new start and after a reload.
7. At the end Lavatron cools down to blue stone, smiles and puts a chest on the floor. A takes the present: two star metal and one crystal. Afterwards Lavatron stays there as a friend.

Test players walked this in 54 seconds from the entrance to the end of the fight. They are rules that press buttons, not children.

## The fight

| Attack | Mark on the floor | Warning | How to get away | Seconds left in the worst place |
|---|---|---|---|---|
| Slam | one ring where Simm stands | 1.6 s | walk out of the ring | 1.03 |
| Spin, when Simm is near | one big ring around Lavatron | 1.8 s | walk away from Lavatron | 1.11 |
| Line, from the half | a strip from Lavatron through Simm to the wall | 1.5 s | one step to the side | 0.93 |
| Drops, from the half | four rings | 2.0 s | stand between the rings | 1.54 |

"Seconds left" is the warning minus the time that the walk out of the mark takes at 0.6's walking speed, measured from every place of the hall that Simm can reach (`test_every_mark_can_be_left_in_time`).

What protects a child, each with a test:

- No attack without its mark, and a mark never moves after it appeared.
- Leaning on Lavatron does not hurt. The pool in the hall has a stone rim, walking against it does not burn.
- Every attack takes one heart. After that Simm stands in a bubble for two seconds and nothing hurts.
- When the last heart is gone, the picture fades, Simm stands at the door of the hall with all hearts, and Lavatron sleeps. No item is lost, no day passes, no way back to walk. The half that was reached stays. Every new start makes the warnings 20 percent longer, at most 60 percent.
- Walking out of the hall ends the fight without a loss.
- "Rahulik võitlus" in the pause sheet: the fire takes no hearts at all.
- There is no creature in the hall and in the corridor before it, so nothing else distracts.
- Lavatron does not die. It cools down.

## Files

| File | What it is |
|---|---|
| `boss_rules.gd` | The rules: sleep, wake, warn, strike, rest, stages, new start, one present. Pure functions on dictionaries. No nodes, no files, no clock, no save. |
| `data/bosses.json` | What makes Lavatron Lavatron: hall, attacks, warning times, health, present. |
| `boss_world.gd` | Connects the rules to the world of browser 0.6 as ported in GAME-006. Off unless `enable(w, defs, true)` is called. |
| `combat_rules.gd`, `region_rules.gd`, `step_policy.gd`, `target_policy.gd`, `fixtures/real_terrain.gd` | Unchanged copies from `gameplay/GAME-006` (sha256 in `fixtures/borrowed.json`, checked by a test). |
| `demo/main.gd`, `demo/stage.gd`, `demo/lavatron.gd` | The playable scene: buttons and signs, hall and marks, Lavatron's clips and face. |
| `mark.gdshader`, `lavatron.gdshader`, `shield.gdshader`, `lava.gdshader`, `people.gdshader` | The mark on the floor, Lavatron's skin from hot to cool, the bubble, the lava, and the skin of the people from GAME-008. |
| `ui/boss_bar.gd`, `ui/pause.gd` | The green bar with its half mark, the pause sheet. |
| `ui/hud.gd`, `ui/kit.gd`, `ui/fonts/`, `icons/`, `items/`, `demo/actor.gd`, `demo/sounds.gd`, `look.gd`, `assets/simm.glb` | Copies from GAME-008. `demo/sounds.gd` has four more sounds, the others are unchanged. |
| `assets/lavatron.glb`, `assets/hall.glb`, `assets/entrance.glb` | New models, built with our own scripts. Sources, notes and views: `art_source/handoff/claude_production/BOSS-001/`. |
| `data/lights.json`, `data/env.json` | Lamps and air of the two places. |
| `data/text.json` | All words in Estonian and English. |
| `fixtures/players.gd` | Test players that press buttons by rule. |
| `fixtures/second_boss.json` | A made-up boss in the other cave. Test data only. |

## Use it in another game

`boss_rules.gd` alone is enough when the game has its own world:

```gdscript
var rec := BossRules.record(saved_dictionary_or_null)      # always complete, whatever the save holds
var f := BossRules.open(def, rec, seed)                    # one visit
for e in BossRules.tick(f, def, delta, {"x": x, "y": y}):  # every frame, positions in pixels of 0.6 (32 = one tile = 0.8 m)
	...                                                    # wake, warn, strike, hurt, tired, rested, calm, won, friend
for e in BossRules.knock(f, def, power): ...               # when a swing or an arrow lands: knock, stage, won
var m := BossRules.marks(f)                                # what to draw on the floor: {shapes, p from 0 to 1, strike}
BossRules.push_out(f, def, x, y)                           # Lavatron is solid
BossRules.take(rec, def, add)                              # the present, once; add(items) returns false when the bag is full
```

`boss_world.gd` does this for a world with the dictionaries of GAME-006:

| Call | Result |
|---|---|
| `enable(w, defs, on, options)` | switches the encounter on or off; `options` = `{"calm": true}` for a fight without loss of hearts |
| `frame(w, dt, pad, now_ms)` | one frame of the whole world, returns the events; replaces `Combat.frame` |
| `target(w)` | what A does beside Lavatron: `{kind: gift or friend, x, y}` or `{}` |
| `interact(w)` | A or E: `"gift"`, `"full"`, `"friend"` or `""`; hands over to `Region.interact` when Lavatron is not meant |
| `record(w, id)` | the saved record |

Save: `state.bosses.lavatron` = `{won, gift: none | waiting | taken, tries, stage, day, at}`. A save without it is a new start. A damaged one is repaired field by field. The present is noted in the same step in which it goes into the bag, and both are saved together, so a reload can neither lose nor double it.

The stand-in: `boss_world.gd` puts one creature into `w.bats` that takes swings and arrows for Lavatron, so that the borrowed combat rules stay unchanged. It leaves the list when Simm leaves the volcano, when the fight is won and when the encounter is switched off.

A second boss: add a block to `data/bosses.json` with its own `caveKind`, `hall`, `home`, `door`, `attacks`, `stages` and `gift`. `test_a_second_boss` plays one that only exists as data.

## Tuning: what I assumed

| Number | Value | Reason |
|---|---|---|
| Health | 60 | a swing of a new Simm takes 1, while Lavatron rests 2; the combat skill, a better axe and a full bow draw raise it, at most to 3 and 6 |
| Fight | 33 to 50 seconds | long enough for each attack twice, short enough for a second try |
| Warning | 1.5 to 2.0 seconds | 0.9 seconds or more to notice and decide, after the walk is taken off |
| Rest | 4.5 seconds | four to eight swings, depending on the hands |
| Reach | swing 72 px from the middle of Lavatron, arrow 44 px | 0.6 counts 52 px from the middle of a creature, which is right for a bat. Lavatron is 34 px wide on each side |
| Size of the marks | drawn 8 px larger than they count | a foot on the edge is safe |
| Present | 2 star metal, 1 crystal, 40 XP | things that 0.6 already knows; both are rare there |

## What was run

RUNS

## Limits

- Not played by a child, not run on Windows or a PC, no physical controller, no sound heard, frame rate on a PC not measured. The pictures come from Godot 4.7.2 Forward+ with a software driver on Linux.
- Mattias's drawing itself was not seen: `docs/MATTIAS-BOSS-CONCEPTS.md` describes it, the picture is on no branch. The model follows the words.
- The words of 25 November say that the attacks, the health and the reward were left open. All of them here are proposals.
- The scene shows only the piece of ground before the volcano and holds the time of day. The chests of the volcano, the other rooms' creatures' drops, the bag page and the build menu belong to other packages. Any menu button opens the pause sheet.
- Save and load in the scene stay in memory.

## Rollback

Delete `gameplay/GAME-009/`. Nothing outside it uses it. In a game that has it: do not call `enable`, or call it with `false`; `state.bosses` in a save is then ignored.
