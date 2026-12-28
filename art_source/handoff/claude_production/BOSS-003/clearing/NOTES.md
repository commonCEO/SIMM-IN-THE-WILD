# The clearing of the old tree

Forest clearing south of the camp for the third boss. Trees, bushes, flowers, grass and ground are the finished ones of GAME-008, copied without a change;
new are only the two post stones and the overgrown stone ring (`grove/stones.glb`, 32121 triangles).

## How to use it
- Copy `grove.gd` and the folder `grove/` to `res://grove/` (as you did), and what `files.txt` names to `res://assets/`. `res://look.gd` must be there (GAME-009 has it).
- `load("res://grove/grove.gd").build(parent)` puts everything under `parent` in world metres (x = tile x * 0.8, z = tile y * 0.8), with its own lights, and returns
  `env` (Environment), `bloom` (Node3D, hidden: 88 groups of flowers in pink, white and yellow round the ring) and `grass` (its two materials).
- Do not add the lights of `look.gd` a second time. The place needs no lamps.
- `free.json`: rectangles in tiles where Simm can walk ([x, y, w, h]); the last one is the clearing. The first one begins at y 38, three tiles north of the start.
- `plant.gdshader` and `plant.gdshaderinc` are the files of GAME-008. `turf.gdshaderinc` too. `ground.gdshader` is the one of GAME-008 without the slabs of the camp;
  `grass.gdshader` has one thing more: blades that stand in the clearing are drawn at a height of 0.016 m, whatever their length. So they never cover a mark (0.02 m) or a foot.
  Keep marks at 0.02 m or higher; the slabs of the ring end at 0.012 m.

## Sizes
- Copied files 21.61 MB, own files 2.38 MB, together 23.99 MB (limit 25).
- 119 trees, 383 bushes and stones, 171 groups of flowers. In the window of the fight 2.94 million triangles after Godot has chosen its levels of detail, on the path at most 3.34 million (4.85 million at 2560 x 1080).
- `build()` took 718 to 1839 ms in 5 runs on this machine (software driver, machine shared, files already imported).

## Checked
- Hidden floor, counted in pictures of the game camera (`measure.py`, 1600 x 900): in the fight plants hide 0.03 % of the clearing, at most 0.06 m at the south edge, 0.06 m at the north edge and 0.05 m at the sides.
- On the way in: the south post stone hides up to 0.61 m of the path in the gap, bushes and trees up to 0.41 m at its sides and up to 0.75 m where the path bends round a corner.
- Looked at, with Simm (1.25 m) and `tree.glb` (idle): fight, gap, bend, start at 1600 x 900; fight, start, gap at 1024 x 768; fight, start, gap and the middle of the path at 2560 x 1080.
  No end of the world in any of them. Marks (the shader of GAME-009) on grass and on slabs, and the flowers of the friend.
- Two builds one after the other gave the same bytes (`sha256.txt`).
- Not checked: the running game itself, a real graphics card, the speed on the PC of the player, other clips of the tree than `idle`.

## What is still weak
- The south post stone hides the feet of Simm for a moment when Simm walks through the gap close to it.
- The moss on the post stones still looks a little like a cap.
- At 1600 x 900 only the left half of the birch is in the window of the fight; it is whole only in a wide window.
- Some leaves of the light oaks beside the path are nearly white in the sun.
- The ring is quiet: seen quickly it reads as stepping stones, as a ring only at the second look.
- The flowers of the friend are spread rather evenly over the grass.
- An early version once needed 3.4 s for build(), when the machine read all files for the first time.

## Build it again
`python3 build_grove.py --stones` (needs Blender 3.6.23 for the post stones), `shot.sh DIR --jobs=fight,gap,start --tree=.../tree.glb` draws (first copy `out/grove.gd`, `out/free.json`, `out/grove/` and the files of `files.txt` into `godot/`), `python3 notes.py` writes this file.
