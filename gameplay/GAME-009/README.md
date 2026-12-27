# GAME-009: the volcano encounter with Lavatron, and the rules for bosses

Status: in work since 27 Dec 2026. This first step holds the rules, the data and the headless tests. The playable hall, the model and the pictures follow in the next pushes.

## What is here

| File | What it is |
|---|---|
| `boss_rules.gd` | The rules of a boss encounter for children: warn, strike, pause, rest, stages, retry, one gift. No nodes, no files, no clock, no save. Nothing in it is about Lavatron. |
| `data/bosses.json` | Everything that makes Lavatron Lavatron: hall, attacks, warning times, health, gift. Every number is a proposal. |
| `boss_world.gd` | Connects the rules to the world of GAME-006. Off unless `enable(w, defs, true)` is called. |
| `combat_rules.gd`, `region_rules.gd`, `step_policy.gd`, `target_policy.gd`, `fixtures/real_terrain.gd` | Unchanged copies from `gameplay/GAME-006` (sha256 in `fixtures/borrowed.json`, checked by a test). |
| `fixtures/players.gd` | Test players that press pad buttons by rule. They are not children. |
| `fixtures/second_boss.json` | A made-up boss in the other cave. Test data only. |

## Run the tests

```
cd gameplay/GAME-009
godot --headless --import --path .
godot --headless --path . --script res://tests/run_tests.gd
```

A single test: add `-- <part of its name>`.
