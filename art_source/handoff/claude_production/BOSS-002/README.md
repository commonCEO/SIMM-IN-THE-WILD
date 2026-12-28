# BOSS-002: Kristallkuningas, the crystal hall and the entrance of the forest mine

Own models for `gameplay/GAME-009`. Version v001 of each, 27 December 2026.

| Model | File | Triangles | Parts | Bones, clips |
|---|---|---|---|---|
| Kristallkuningas | `gameplay/GAME-009/assets/king.glb`, with `king_cool.png` and `king_glow.png` | 42,342 with all face variants | 11 | 23, 17 |
| Crystal hall with all rooms and corridors of 0.6 | `gameplay/GAME-009/assets/hall_king.glb` | 247,402 | 26 | none |
| Entrance of the forest mine | `gameplay/GAME-009/assets/entrance_king.glb` | 59,809 | 7 | none |

The finished files lie only in the game package, not twice. `manifest.json` holds sha256, size, parts, triangles, bounds and clip lengths; `python3 manifest.py ../../../../gameplay/GAME-009/assets` prints it again and stops on a missing or doubled part.

## Sources

- `kristallkuningas/`: `python3 build_king.py` (Blender 3.6.23 in `BLENDER`, Python with numpy and PIL). Shapes in `king_shape.py`, skeleton and clips in `king_clips.py`, notes in `NOTES.md`.
- `hall/`: `python3 build_king_hall.py` builds hall, entrance, `lights_king.json` and `env_king.json`. The plan in `plan.py` holds the rooms of `src/model.js`, notes in `NOTES.md`. For the views, `hall/godot/assets/simm.glb` has to be a copy of `gameplay/GAME-009/assets/simm.glb`.
- A build from a fresh copy of these folders gave the same bytes for all three GLBs and the three pictures (27 December, 23:56 UTC).
- Everything was modelled and painted by script for this project. No generator, no downloaded mesh, no pixel of the key art or of a drawing.

## Pivot and axes

Metres, y up, the front looks to +z. Kristallkuningas stands on the origin, 2.68 m high in `idle` without the crystal of the staff. The hall lies at the places of 0.6 (one tile is 0.80 m), so it stands at the origin of the world. The entrance has its origin on the ground before the opening.

## Reference

Mattias's drawing is on no branch. `docs/MATTIAS-BOSS-CONCEPTS.md` describes it in words: lilac round head with eyes and a jagged mouth, long dark neck, wide dark body with blue and lilac crystals, long dark legs with claw-like toes, a lilac weapon or mechanism with a joint like a chain link or a spring, green life bar. The model follows these words. A comparison with the drawing itself is still to be made, so there is no comparison sheet here.

Open question from the same document: what the weapon is and how it works needs Mattias's explanation. The model shows a staff with a big blunt crystal on a spring.

## Views

- `kristallkuningas/sheet_views.png` eight directions, `sheet_clips.png` all clips from the camera of the game, `sheet_face.png` faces.
- `hall/view_last_king.png`, `view_start_king.png`, `view_entrance_king.png`.
- Godot 4.7.2 Forward+ with a software driver on Linux.

## Known faults

- Kristallkuningas: the warning for the spring reads least well from straight in front; the raised staff covers the face when it is turned to the left; one foot dips 4 cm into the floor in the walk; asleep and out of breath have a similar outline.
- Hall: the gate posts hide up to 1.0 m of floor in two narrow strips; the walls south of a room hide up to 0.44 m; small crystals under the curtains seem to hover; Simm's feet sink into the cart track of the first room.
- Entrance: the glow in the mouth looks a little like a bright back wall.
- Not seen on a real graphics card, frame rate not measured.

## Next

Codex or the family looks at the three models in the playable scene. The tree boss follows as BOSS-003.
