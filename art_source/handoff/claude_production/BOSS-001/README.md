# BOSS-001: Lavatron, the volcano hall and the volcano entrance

Own models for `gameplay/GAME-009`. Version v001 of each, 27 December 2026.

| Model | File | Triangles | Parts | Bones, clips |
|---|---|---|---|---|
| Lavatron | `gameplay/GAME-009/assets/lavatron.glb`, with `lavatron_cool.png` and `lavatron_glow.png` | 44,362 with all face variants | 10 | 24, 17 |
| Volcano hall with all rooms and corridors of 0.6 | `gameplay/GAME-009/assets/hall.glb` | 235,016 | 24 | none |
| Volcano entrance | `gameplay/GAME-009/assets/entrance.glb` | 59,445 | 5 | none |

The finished files lie only in the game package, not twice. `manifest.json` holds sha256, size, parts, triangles, bounds and clip lengths; `python3 manifest.py ../../../../gameplay/GAME-009/assets` writes it again and stops on a missing or doubled part.

## Sources

- `lavatron/`: `python3 build_lavatron.py` (Blender 3.6.23 in `BLENDER`, Python with numpy and PIL). Shapes in `lava_shape.py`, skeleton and clips in `lava_clips.py`, notes in `NOTES.md`.
- `hall/`: `python3 build_hall.py` builds hall, entrance, `lights.json` and `env.json`. The plan in `plan.py` holds the rooms of `src/model.js`, notes in `NOTES.md`. For the views, `hall/godot/assets/simm.glb` has to be a copy of `gameplay/GAME-009/assets/simm.glb`.
- A build from a fresh copy of this folder gave the same bytes for all three GLBs, both pictures and both JSON files (27 December: the hall in its second state 23:56 UTC, Lavatron 23:20 UTC).
- Everything was modelled and painted by script for this project. No generator, no downloaded mesh, no pixel of the key art or of a drawing.

## Changes

- 27 December, 23:53 UTC: the hall is built again. The torn seam on the west wall of the last hall, the jagged lower edge of the first room, dark corners beside the gate posts and one lava crack that broke into dots are repaired. A dark sheet `under` lies below everything. Lavatron and the entrance are unchanged.

## Pivot and axes

Metres, y up, the front looks to +z. Lavatron stands on the origin, 2.40 m high in `idle`. The hall lies at the places of 0.6 (one tile is 0.80 m), so it stands at the origin of the world. The entrance has its origin on the ground before the opening.

## Reference

Mattias's drawing is on no branch. `docs/MATTIAS-BOSS-CONCEPTS.md` describes it in words: round yellow head with a jagged mouth, dark neck, round red body with a crack pattern and spikes, claw or blade limbs, green life bar. The model follows these words. A comparison with the drawing itself is still to be made, so there is no comparison sheet here.

## Views

- `lavatron/sheet_views.png` eight directions, `sheet_clips.png` all clips from the camera of the game, `sheet_face.png` faces.
- `hall/view_last.png`, `view_east.png`, `view_start.png`, `view_entrance.png`, `plan.png`.
- Godot 4.7.2 Forward+ with a software driver on Linux.

## Known faults

- Lavatron: the warnings for the strip and the spin read less well when it is turned to the left; the brows look steep on the far side of a half turned head; the walk hides the legs.
- Hall: the walls south of a room hide up to 0.6 m of floor; the gate posts hide up to 1.0 m in two narrow strips.
- Entrance: reads as a rocky hill with a cave more than as a volcano.
- Not seen on a real graphics card, frame rate not measured.

## Next

Codex or the family looks at the three models in the playable scene. Next models of this series: Kristallkuningas with its hall, then the tree boss.
