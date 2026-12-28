# GAME-009: the encounters with Lavatron, Kristallkuningas and the old tree, and the rules for bosses

Three playable routes, from the entrance to the present, built for an eight-year-old: Lavatron in the volcano, Kristallkuningas in the forest mine and the old tree in a forest clearing. All three come from Mattias's drawing. The rules know none of them: a boss is a block of data, a model and its attacks.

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
| Walk | left stick or D-pad (in GAME-008 D-pad up opens the bag; this scene has no bag page) | WASD or arrows |
| Swing | X or RT | space, or a left click towards the place |
| Bow | RT: hold, aim with the right stick, let go. X shoots at once, but not far | aim first (walk that way or point with the mouse), then hold space and let go |
| Go in, go out, take the present, greet | A | E |
| Tool | LB, RB | 1 to 6, or a click on the tool |
| Pause, calm fight, language, sound | Start | Esc |

Test keys, not for a player: F5 new start, F6 to the door of the hall, F7 one knock before the end, F8 the next boss that has a scene, F9 save and load, F10 encounter off or on. `godot --path . -- --boss=king` starts with Kristallkuningas, `--boss=tree` with the old tree, without it Lavatron comes first.

## The shortest way to Lavatron

1. Walk up to the volcano. The sign shows A and "Sisene". Press A. (0.6 asks for a pickaxe and a torch; the demo starts with both.)
2. The light of the way out is behind Simm. The yellow arrow always shows the next corner of the shortest way, also after a detour: to the right through the corridor, east room, up to the stone faces. 10 seconds without a detour.
3. Lavatron sleeps in the middle of the round floor. It wakes when Simm comes near.
4. A place on the floor turns red and fills with yellow. Step out of it before it is full. Lavatron strikes only there.
5. Lavatron is out of breath now and sits down for 4.5 seconds. The sign shows X and "Lavatron puhkab! Löö". A swing counts double.
6. At the half mark of the green bar Lavatron shakes itself and has two new attacks. What has been knocked off stays off, also after a new start, after leaving the hall and after a reload.
7. At the end Lavatron cools down to blue stone, smiles and puts a chest on the floor. A takes the present: two star metal and one crystal. Afterwards Lavatron stays there as a friend, and the arrow leads out.

Test players walked this in 54 seconds from the entrance to the end of the fight. They are rules that press buttons, not children.

## The shortest way to Kristallkuningas

1. Start with `-- --boss=king`, or press F8. Simm stands before the forest mine, tile 65, 29 on the map of 0.6. The sign shows A and "Sisene".
2. The rooms are the same as in the volcano, with crystals instead of lava. The arrow leads to the last hall.
3. Kristallkuningas is there only after Simm has taken the crystal of 0.6, which grows in the same hall (`crystalFound`, tile 56, 12). Before that the hall stays as it is, so the first way for the crystal is not harder than now. The demo starts with the crystal taken. When Simm takes it in the hall, Kristallkuningas waits until the hall is out of sight.
4. The same rules as with Lavatron: step out of the marked place, then hit while it rests. The bar has two marks, at two thirds and at one third, and each brings a new attack.
5. At the end it sits down, gets its light friend colours and gives a chest: three crystals and one star metal.

## The shortest way to the old tree

1. Start with `-- --boss=tree`, or press F8 twice. Simm stands on the forest path south of the camp, tile 31, 41 on the map of 0.6. Nothing has to be opened.
2. The path leads south for seven tiles and then to the left past two stones with sleeping faces, into a round clearing (tiles 34 to 49, 46 to 56). The arrow shows the way.
3. The tree sleeps on the slabs in the middle and wakes when Simm comes near. The same rules follow: step out of the marked place, then hit while it rests. The bar has one mark, at the half.
4. At the end the bark turns light, the crown comes into blossom, flowers open in the whole clearing and the tree gives a chest: three magic flowers and one star metal.

"Vana puu" (the old tree) describes it and is no name. The name in the drawing is hard to read, so the family has to say it. It stands in one place, `data/text.json`.

## The fight with Lavatron

| Attack | Mark on the floor | Warning | How to get away | Seconds left in the worst place |
|---|---|---|---|---|
| Slam | one ring where Simm stands | 1.6 s | walk out of the ring | 0.98 |
| Spin, when Simm is near | one big ring around Lavatron | 1.8 s | walk away from Lavatron | 1.23 |
| Line, from the half | a strip from Lavatron through Simm to the wall | 1.5 s | one step to the side | 0.93 |
| Drops, from the half | four rings | 2.0 s | stand between the rings | 1.50 |

## The fight with Kristallkuningas

| Attack | Mark on the floor | Warning | How to get away | Seconds left in the worst place |
|---|---|---|---|---|
| Spring: the crystal on the staff shoots out | a strip through Simm to the wall | 1.6 s | one step to the side | 1.14 |
| Stomp, when Simm is near | one big ring around Kristallkuningas | 1.8 s | walk away | 1.20 |
| Fan, from two thirds | three strips | 1.9 s | stand between two strips | 1.28 |
| Crystal rain, from one third | five rings | 2.0 s | stand between the rings | 1.50 |

## The fight with the old tree

| Attack | Mark on the floor | Warning | How to get away | Seconds left in the worst place |
|---|---|---|---|---|
| Roots: one place after the other | a row of rings from the tree towards Simm | 1.7 s | one step to the side | 1.24 |
| Sweep, when Simm is near | one big ring around the tree | 1.9 s | walk away | 1.30 |
| Vine from the staff, from the half | a strip through Simm to the edge | 1.7 s | one step to the side | 1.31 |
| Acorns, from the half | four rings | 2.0 s | stand between the rings | 1.54 |

"Seconds left" is the warning minus the time that the walk out of the mark takes at 0.6's walking speed, measured from every place of the hall that Simm can reach (`test_every_mark_can_be_left_in_time`).

What protects a child, each with a test, for all three:

- No attack without its mark, and a mark never moves after it appeared.
- Leaning on Lavatron does not hurt. The pool in the hall has a stone rim, walking against it does not burn.
- An arrow that is shot from outside the hall does nothing, because the boss could not answer. Knocks count at most every 0.34 seconds, also with the bow, which has no pause of its own in 0.6.
- Every attack takes one heart. After that Simm stands in a bubble for two seconds and nothing hurts.
- When the last heart is gone, the picture fades, Simm stands at the door of the hall with all hearts, and Lavatron sleeps. No item is lost, no day passes, no way back to walk. The green bar stays where it was. Every new start makes the warnings 20 percent longer, at most 60 percent. From the fourth lost try on the sign names the calm fight in the menu.
- Walking out of the hall ends the fight without a loss. After 3 seconds outside (longer after lost tries) Lavatron goes back to sleep.
- Hunger waits while Simm is in the hall. If the last heart is lost there to anything, the same friendly new start follows.
- "Rahulik võitlus" in the pause sheet: the fire takes no hearts at all.
- No bat comes into the rooms of the way to the hall (start room, corridor, east room, corridor, hall). The other rooms keep theirs. In the open the creatures of the night and the wolves of 0.6 stay at least two tiles away from the clearing.
- When Simm stands behind the boss, a light shape of Simm shows through. While the boss rests with its head low, Simm stays before the face.
- In the hall the camera stands still, so the whole floor, every mark and the boss are in the window. In a window narrower than 16 to 10 it follows a little. On the way into the clearing it follows Simm.
- The green bar and the words of a warning have a fixed place at the top, as in Minecraft. They never lie over the floor of the hall, and they turn pale if the head of Simm comes under them.
- A mark stays warm orange as long as it can hurt and turns pale after that.
- A knock makes the boss a little lighter for 0.2 seconds, never white. With three knocks a second a white flash would flicker.
- No boss dies. Lavatron cools down, Kristallkuningas gets light colours, the tree comes into blossom.

## Files

| File | What it is |
|---|---|
| `boss_rules.gd` | The rules: sleep, wake, warn, strike, rest, stages, new start, one present. Pure functions on dictionaries. No nodes, no files, no clock, no save. |
| `data/bosses.json` | What makes Lavatron Lavatron: hall, attacks, warning times, health, present. |
| `boss_world.gd` | Connects the rules to the world of browser 0.6 as ported in GAME-006. Off unless `enable(w, defs, true)` is called. |
| `combat_rules.gd`, `region_rules.gd`, `step_policy.gd`, `target_policy.gd`, `fixtures/real_terrain.gd` | Unchanged copies from `gameplay/GAME-006` (sha256 in `fixtures/borrowed.json`, checked by a test). |
| `demo/main.gd`, `demo/stage.gd`, `demo/figure.gd` | The playable scene: buttons and signs, hall and marks, clips and face of a boss. |
| `data/scenes.json` | Which model, hall and entrance the scene shows for which boss. |
| `mark.gdshader`, `figure.gdshader`, `seen.gdshader`, `shield.gdshader`, `lava.gdshader`, `people.gdshader` | The mark on the floor, a boss's skin from hot to cool, Simm's shape behind large things, the bubble, the lava, and the skin of the people from GAME-008. |
| `ui/boss_bar.gd`, `ui/pause.gd` | The green bar with its marks and the words of a warning, the pause sheet. |
| `ui/kit.gd`, `ui/fonts/`, `icons/`, `items/`, `demo/actor.gd`, `demo/sounds.gd`, `look.gd`, `assets/simm.glb` | Copies from GAME-008. `demo/sounds.gd` has four more sounds, the others are unchanged. |
| `ui/hud.gd` | From GAME-008 with one more optional value: how far from the top a banner stands. |
| `assets/lavatron.glb`, `assets/hall.glb`, `assets/entrance.glb` | New models, built with our own scripts. Sources, notes and views: `art_source/handoff/claude_production/BOSS-001/`. |
| `assets/king.glb`, `assets/hall_king.glb`, `assets/entrance_king.glb` | The same for Kristallkuningas: `art_source/handoff/claude_production/BOSS-002/`. |
| `assets/tree.glb`, `grove/` | The old tree and its clearing: `art_source/handoff/claude_production/BOSS-003/`. |
| `assets/oak.glb` and the other plants, stones and ground pictures | Unchanged copies from GAME-008, used by `grove/grove.gd`. |
| `data/lights.json`, `data/env.json` | Lamps and air of the places. |
| `data/text.json` | All words in Estonian and English. |
| `fixtures/players.gd` | Test players that press buttons by rule. |
| `fixtures/second_boss.json` | A made-up boss for the forest mine with a ring, drops, a fan and a row that strikes one place after the other. Test data only. |

## Use it in another game

The scripts have no `class_name` and find each other by relative path, so the folder can lie anywhere and beside GAME-008:

```gdscript
const Rules := preload("res://bosses/boss_rules.gd")
const Boss := preload("res://bosses/boss_world.gd")
```

`boss_rules.gd` alone is enough when the game has its own world:

```gdscript
var bad := Rules.check(def)                            # mistakes in a record of bosses.json, in words; [] when it is good
var rec := Rules.record(saved_dictionary_or_null)      # always complete, whatever the save holds
var f := Rules.open(def, rec, seed)                    # one visit
for e in Rules.tick(f, def, delta, {"x": x, "y": y}):  # every frame, positions in pixels of 0.6 (32 = one tile = 0.8 m)
	...                                                # wake, warn, strike, hurt, tired, rested, calm, won, friend
for e in Rules.knock(f, def, power): ...               # when a swing or an arrow lands: knock, stage, won
var m := Rules.marks(f)                                # what to draw: {shapes, p from 0 to 1, strike, t}; a shape strikes from its `after` on
Rules.push_out(f, def, x, y)                           # the boss is solid
Rules.take(rec, def, add)                              # the present, once; add(item, n) returns false when the bag is full
```

`boss_world.gd` does this for a world with the dictionaries of GAME-006:

| Call | Result |
|---|---|
| `enable(w, defs, on, options)` | switches the encounters on or off; `options` = `{"calm": true}` for a fight without loss of hearts. A record with mistakes is reported and left out. |
| `frame(w, dt, pad, now_ms, world)` | one frame. Inside it runs `Region.frame`, or the game's own frame when `world` is given: a Callable with (w, dt, pad, now_ms). Returns the events, also `gift`, `full`, `greet`, `fall`, `again`. |
| `key_down(w, code, repeat)` | for the keyboard, instead of `Region.key_down`: E asks the boss first |
| `target(w)` | what A does beside a boss: `{kind: gift or friend, x, y}` or `{}` |
| `use(w)` | does it without a button: `"gift"`, `"full"`, `"greet"` or `""` |
| `record(w, id)` | the saved record |

A on the controller needs no call: `frame` asks the boss first and hides that press from the world. A thing on the ground, a crystal or the way out go before a word with a friend. A new save, a changed cave and a new day need no call either, `frame` notices them.

Save: `state.bosses.<id>` = `{won, gift: none | waiting | taken, tries, stage, left, day, at}`, `left` is the share of health left. A save without it is a new start. A damaged one is repaired field by field. The present is noted in the same step in which it goes into the bag, and both are saved together, so a reload can neither lose nor double it.

The stand-in: `boss_world.gd` puts one creature into `w.bats` (outside: `w.zombies`, which 0.6 never saves) that takes swings and arrows for the boss, so that the borrowed combat rules stay unchanged. It leaves the list when Simm leaves, when the fight is won and when the encounter is switched off.

Another boss: add a block to `data/bosses.json` with `where` (`volcano`, `forest` for the mine, or `outside`), `hall`, `home`, `door`, `attacks`, `stages` and `gift`. `appears` names a note in the save that must be true first (Kristallkuningas: `crystalFound`). Several may share one place, the nearest hall counts. Attacks have one of these shapes: `ringSimm`, `ringSelf`, `strip`, `drops`, `fan`, `row`. For the scene: a line in `data/scenes.json`, a model with the clips named in `demo/figure.gd`, and texts that begin with its name in `data/text.json`.

## Tuning: what I assumed

| Number | Value | Reason |
|---|---|---|
| Health | Lavatron and the tree 60, Kristallkuningas 72 | a swing of a new Simm takes 1, while Lavatron rests 2; the combat skill, a better axe and a full bow draw raise it, at most to 3 and 6 |
| Fight | Lavatron 33 to 50 seconds, Kristallkuningas 41 to 64, the tree 32 to 52 | long enough for each attack twice, short enough for a second try |
| Warning | 1.5 to 2.0 seconds | 0.93 seconds or more to notice and decide, after the walk is taken off |
| Rest | 4.5 seconds, the tree 4.8 | four to eight swings, depending on the hands |
| Reach | swing 72 px from the middle of Lavatron, arrow 44 px | 0.6 counts 52 px from the middle of a creature, which is right for a bat. Lavatron is 34 px wide on each side |
| Size of the marks | drawn 8 px larger than they count | a foot on the edge is safe |
| Present | Lavatron 2 star metal and 1 crystal, Kristallkuningas 3 crystals and 1 star metal, the tree 3 magic flowers and 1 star metal, 40 XP each | things that 0.6 already knows and that are rare there |

## What was run

All of it on Linux, headless Godot 4.7.2, on 28 December 2026 after the last change to the rules:

- `godot --headless --path . --script res://tests/run_tests.gd`: 54 tests, 53,171 checks, 0 failed. Rules, save, the three bosses and the made-up one, the borrowed modules.
- `godot --headless --path . --script res://tests/run_demo_tests.gd`: 29 tests, 92,432 checks, 0 failed. The real scene with synthetic controller, keyboard and mouse events, four window sizes, two languages.
- A test that stops on a script error counts as failed.
- Test players in the hall, eight seeds each: quick 33 s and no heart lost, child 38 to 44 s and 0 to 2 hearts, beginner 48 to 50 s and 2 to 4 hearts, no new start. A player who runs out through the door at every mark wins too, in 49 to 142 s, because the knocks are kept.
- The same players against Kristallkuningas: quick 41 s and no heart lost, child 43 to 48 s and 0 to 2 hearts, beginner 57 to 64 s and 2 to 7 hearts with one new start in eight fights.
- And against the old tree: quick 32 s and no heart lost, child 36 to 40 s and 0 to 2 hearts, beginner 47 to 52 s and 2 to 6 hearts with one new start in eight fights.
- Four independent checkers played and read an earlier state (`053e512`). Their findings are fixed and have a test each: fishing stopped inside the encounter, hunger took hearts in the hall, the bar filled up again when Simm left, bats on the way, a fifth mark that was not drawn, an arrow that led into a wall, goals after the present, loading another save in the dark moment. A fifth checker looked at the pictures: the bar covered Simm, a sign covered the gap between marks, marks turned pale while they still hurt. These are fixed with a test each in the state described here.
- A sixth checker tried to break the fight in the clearing and found nine faults. They are repaired, eight with a test each, the ninth is a line of the table of controls: a chest or a wall on the tile of the door caught Simm after the last heart, the head of the resting tree pushed Simm into a chest beside it, the bow won from outside the hall without a fight, tapping X with the bow won in 19 seconds, stepping out of an own house in the clearing sent Simm to the door, a key held through the dark moment was dead afterwards, the D-pad did not walk, a test key left the pause sheet open, and the way to use the bow was described wrongly.
- `demo/film.sh <folder>` draws the pictures of the scene (needs a Vulkan driver).

## Limits

- Not played by a child, not run on Windows or a PC, no physical controller, no sound heard, frame rate on a PC not measured. The pictures come from Godot 4.7.2 Forward+ with a software driver on Linux.
- Mattias's drawing itself was not seen: `docs/MATTIAS-BOSS-CONCEPTS.md` describes it, the picture is on no branch. The model follows the words.
- How the weapon of Kristallkuningas works is not known: the words speak of a lilac weapon or mechanism with a joint like a chain link or a spring, and ask for Mattias's explanation. Here it is a staff with a big blunt crystal on a spring. One entry in `data/bosses.json` and two clips change when Mattias says otherwise.
- The clearing of the old tree is a proposal. 18 trees and stones of 0.6 stand on it and have to go in a real build, as `clearNPCSpace` does round the villagers. Trees and bushes do not block Simm in 0.6, so there Simm can walk in from every side; the rules work either way. In the scene the bushes hold (`free` in `data/scenes.json`).
- 0.6 and GAME-004 can turn the view outside. The present and the low head of the resting tree always lie on the south side, so with the view turned twice the present is behind the tree. The scene has no turned view.
- The words of 25 November say that the attacks, the health and the reward were left open. All of them here are proposals.
- The scene shows only the piece of ground before the volcano and holds the time of day. The chests of the volcano, the other rooms' creatures' drops, the bag page and the build menu belong to other packages. Start opens the pause sheet. The bats of the scene are a simple stand-in shape.
- Save and load in the scene stay in memory.

## Rollback

Delete `gameplay/GAME-009/`. Nothing outside it uses it. In a game that has it: do not call `enable`, or call it with `false`; `state.bosses` in a save is then ignored.
