"""Writes out/NOTES.md and out/sha256.txt from the files that are there. Numbers of the pictures come from work/final.json"""
import hashlib
import json
import os
import struct
HERE = os.path.dirname(os.path.abspath(__file__))
O = os.path.join(HERE, 'out')
SRC = os.environ.get('GAME8', os.path.normpath(os.path.join(HERE, '../../../../../gameplay/GAME-008'))) + '/assets/'
own = ['grove.gd', 'free.json', 'files.txt'] + ['grove/' + f for f in sorted(os.listdir(O + '/grove'))]
size = lambda p: os.path.getsize(p) / 1e6
copied = [l.split(' -> ')[0].split('/')[-1] for l in open(O + '/files.txt').read().split('\n') if l]
g = json.load(open(O + '/grove/grove.json'))
b = open(O + '/grove/stones.glb', 'rb').read()
j = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]])
tris = sum(j['accessors'][p['indices']]['count'] // 3 for m in j['meshes'] for p in m['primitives'])
m = json.load(open(HERE + '/measured.json'))
trees = sum(i[0] in ('oak', 'low', 'birch', 'pine', 'fir') for i in g['items'])
flowers = sum(i[0].startswith('f:') for i in g['items'])
T = f"""# The clearing of the old tree

Forest clearing south of the camp for the third boss. Trees, bushes, flowers, grass and ground are the finished ones of GAME-008, copied without a change;
new are only the two post stones and the overgrown stone ring (`grove/stones.glb`, {tris} triangles).

## How to use it
- Copy `grove.gd` and the folder `grove/` to `res://grove/` (as you did), and what `files.txt` names to `res://assets/`. `res://look.gd` must be there (GAME-009 has it).
- `load("res://grove/grove.gd").build(parent)` puts everything under `parent` in world metres (x = tile x * 0.8, z = tile y * 0.8), with its own lights, and returns
  `env` (Environment), `bloom` (Node3D, hidden: {len(g['bloom'])} groups of flowers in pink, white and yellow round the ring) and `grass` (its two materials).
- Do not add the lights of `look.gd` a second time. The place needs no lamps.
- `free.json`: rectangles in tiles where Simm can walk ([x, y, w, h]); the last one is the clearing. The first one begins at y 38, three tiles north of the start.
- `plant.gdshader` and `plant.gdshaderinc` are the files of GAME-008. `turf.gdshaderinc` too. `ground.gdshader` is the one of GAME-008 without the slabs of the camp;
  `grass.gdshader` has one thing more: blades that stand in the clearing are drawn at a height of 0.016 m, whatever their length. So they never cover a mark (0.02 m) or a foot.
  Keep marks at 0.02 m or higher; the slabs of the ring end at 0.012 m.

## Sizes
- Copied files {sum(size(SRC + f) for f in copied):.2f} MB, own files {sum(size(O + '/' + f) for f in own):.2f} MB, together {sum(size(SRC + f) for f in copied) + sum(size(O + '/' + f) for f in own):.2f} MB (limit 25).
- {trees} trees, {len(g['items']) - trees - flowers} bushes and stones, {flowers} groups of flowers. In the window of the fight {m['fight_tris']} triangles after Godot has chosen its levels of detail, on the path at most {m['most_tris']}.
- `build()` took {m['ms_low']} to {m['ms_high']} ms in {m['runs']} runs on this machine (software driver, machine shared, files already imported).

## Checked
- Hidden floor, counted in pictures of the game camera (`measure.py`, 1600 x 900): {m['hidden_fight']}
- On the way in: {m['hidden_way']}
- Looked at, with Simm (1.25 m) and `tree.glb` (idle): fight, gap, bend, start at 1600 x 900; fight, start, gap at 1024 x 768; fight, start, gap and the middle of the path at 2560 x 1080.
  No end of the world in any of them. Marks (the shader of GAME-009) on grass and on slabs, and the flowers of the friend.
- Two builds one after the other gave the same bytes (`sha256.txt`).
- Not checked: the running game itself, a real graphics card, the speed on the PC of the player, other clips of the tree than `idle`.

## What is still weak
{m['weak']}

## Build it again
`python3 build_grove.py --stones` (needs Blender 3.6.23 for the post stones), `shot.sh DIR --jobs=fight,gap,start --tree=.../tree.glb` draws (first copy `out/grove.gd`, `out/free.json`, `out/grove/` and the files of `files.txt` into `godot/`), `python3 notes.py` writes this file.
"""
open(O + '/NOTES.md', 'w').write(T)
assert all(ord(c) < 128 for c in T)
with open(O + '/sha256.txt', 'w') as f:
    for p in own:
        f.write('%s  %s\n' % (hashlib.sha256(open(O + '/' + p, 'rb').read()).hexdigest(), p))
print(open(O + '/sha256.txt').read())
