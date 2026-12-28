# BOSS-003: the old tree and its clearing

Own models for `gameplay/GAME-009`. Version v001 of each, 28 December 2026.

| Model | File | Triangles | Parts | Bones, clips |
|---|---|---|---|---|
| The old tree | `gameplay/GAME-009/assets/tree.glb`, with `tree_cool.png` and `tree_glow.png` | 47,483 with all face variants and the blossoms | 11 | 21, 17 |
| Stones of the clearing: two stones with sleeping faces, slabs | `gameplay/GAME-009/grove/stones.glb` | 32,121 | 3 | none |
| Plan of the clearing | `gameplay/GAME-009/grove/grove.json`, `grove.gd`, shaders and ground pictures | plants of GAME-008 by number | none | none |

The finished files lie only in the game package, not twice. `manifest.json` holds sha256, size, parts, triangles, bounds and clip lengths; `python3 manifest.py ../../../../gameplay/GAME-009` prints it again and stops on a missing or doubled part.

## Sources

- `tree/`: `python3 build_tree.py` (Blender 3.6.23 in `BLENDER`, Python with numpy and PIL). Shapes in `tree_shape.py`, skeleton and clips in `tree_clips.py`, notes in `NOTES.md`.
- `clearing/`: `python3 build_grove.py --stones` puts the plants in their places and paints the ground, notes in `NOTES.md`. All trees, bushes, grass and ground pictures are the ones of GAME-008.
- Both were built again from a copy of this folder on 28 December: the four files of the tree and the ten made files of the clearing came out byte for byte the same.
- Everything was modelled and painted by script for this project. No generator, no downloaded mesh, no pixel of the key art or of a drawing.

## Pivot and axes

Metres, y up, the front looks to +z. The tree stands on the origin, the crown is 2.85 m high in `idle`. The clearing lies at its place on the map of 0.6 (one tile is 0.80 m, tiles 34 to 49 by 46 to 56).

## Reference

Mattias's drawing is on no branch. `docs/MATTIAS-BOSS-CONCEPTS.md` describes it in words: a long red-brown trunk with two eyes and a mouth, a crown of green leaves, thorny arms, long branching legs that end in jagged claws or roots, beside it a tall staff with a forked reddish branch and a green winding vine, a green life bar. The model follows these words. A comparison with the drawing itself is still to be made, so there is no comparison sheet here.

Open question: the name. It is hard to read in the drawing, so the game says "Vana puu" (old tree), which describes it and is no name.

## Views

- `tree/sheet_views.png` eight directions, `sheet_clips.png` all clips from the camera of the game, `sheet_face.png` faces, also in dim light.
- `clearing/view_start.jpg`, `view_gap.jpg`, `view_fight.jpg`.
- Godot 4.7.2 Forward+ with a software driver on Linux.

## Known faults

- The tree: seen exactly from the side the warnings for sweep, roots and acorns are hard to read, because the trunk hides an arm or a leg. In the game the tree turns its face to the player for the sweep and the acorns; the roots keep their direction.
- Sitting as a friend, the legs are bent more than stretched out.
- The south post stone hides up to 0.61 m of the path in the gap, so the feet of Simm disappear there for a moment. The moss on the two stones looks a little like a cap. Seen quickly the ring reads as stepping stones.
- The clearing draws about 2.9 million triangles in the fight and up to 3.3 million on the path at 1600 x 900. That is the first place to save if a PC is too slow.
- Not seen on a real graphics card, frame rate not measured.

## Next

Codex or the family looks at the model in the playable scene. All three bosses of the drawing are then in review.
