"""Writes NOTES.md and out/sha256.txt from the finished files: python3 notes.py (after build_king_hall.py)"""
import hashlib
import json
import os
import subprocess
import sys
H = os.path.dirname(os.path.abspath(__file__))
O = os.path.join(H, 'out')
rep = subprocess.run([sys.executable, 'check.py', 'out'], cwd=H, capture_output=True, text=True, check=True).stdout.rstrip()
sha = '\n'.join('%s  %s' % (hashlib.sha256(open(os.path.join(O, f), 'rb').read()).hexdigest(), f) for f in sorted(os.listdir(O)) if f not in ('NOTES.md', 'sha256.txt'))
open(os.path.join(O, 'sha256.txt'), 'w').write(sha + '\n')
E = json.load(open(os.path.join(O, 'env_king.json')))
txt = f'''# Crystal hall of Kristallkuningas and the mouth of the forest mine

Build: `python3 build_king_hall.py` (about 80 s; `--fast` = coarse draft that stays in `work/`; `--hold` = full quality, also stays in `work/`; `hall` or `entrance` builds one of them), then `python3 notes.py`.
Pictures: `./shot.sh <folder> --src=../out --jobs=still,still_n,still_s,still_w,still_e,still_sw,still_se,last,start,east,entrance,plan,door,cor,west,southwest,south [--mark=1] [--at=x,z] [--clip=idle --t=0.5] [--cool=1] [--face=eyes_open:brows_grumpy:mouth_jagged]`.
The test scene reads the king with his three pictures from `../kristallkuningas/out/` and uses copies of `mark.gdshader` (the marks of the game) and `king.gdshader`.
Sources: `plan.py` (plan, distances, veins), `paint.py` (textures), `build_king_hall.py` (meshes, lights), `check.py` (measures the files), `clay.py`, `clay_blender.py` (copies of the project tools), `godot/` (test scene).

## Parts
- hall_king.glb, root `hall`, same plan, origin and axes as hall.glb: `floor_last`, `floor_start`, `floor_east`, `floor_far` (material `floor`); `walls_<room or corridor>`, `gate_left`, `gate_right`, `wall_face`, `stones`, `iron`, `under` (material `rock`; `under` = one dark sheet 0.66 m below the floor, 2 triangles, so that no edge of the rock and no empty background shows); `moss` (also the ferns); `crystals` (curtains, beds, wall groups, the small ones on the gate faces; material `crystal`); `timber` (material `wood`); `lamp` (material `lamp`).
- entrance_king.glb, root `entrance`, same origin as entrance.glb: `ground` (`floor`), `slope`, `stones` (`rock`), `moss`, `pines` (`moss`), `crystals`, `timber` (`wood`).
- There is no material `lava` and no shader. `crystal` and `lamp` shine a little through the emission picture in the file. `moss` is two sided.
- The four old lava pools (tiles 11,25 / 13,44 / 41,42 / 51,9) are crystal beds of the same size with a stone rim: light blue, lilac and grey, nothing warm.
- Painted in the floor: light blue veins (8 places), 26 lilac inlays in the rim of the round place, warm earth in the first room that fades out in both corridors.
- lights_king.json (`scene`) and env_king.json (keys) use the file names `hall_king` and `entrance_king`. `kind`: crystal, exit, lamp.
- Hall light: {json.dumps(E['hall_king'])}
- Entrance light: {json.dumps(E['entrance_king'])}

## The still camera in the last hall
The jobs `still...` draw what the game shows there: aimed at tile 56.5, 13.0, 0.45 m higher as in `stage.gd`, size 8.0, Simm in the middle or at an edge. Round this hall the rock stays light for 2.8 m and sinks into the dark only outside the window.

## On the floor
- The cart track (x 21.9 to 23.1, z 15.5 to 19.9, first room, along the west wall) lies flat, up to 0.09 m high, on ground where Simm may walk: the feet sink into it.
- Timber, crystals, moss and ferns at the walls lean over the edge of the floor by the lengths below; nobody bumps into them.

## Measured
```
{rep}
```

## sha256 of out/
```
{sha}
```
'''
open(os.path.join(H, 'NOTES.md'), 'w').write(txt)
open(os.path.join(O, 'NOTES.md'), 'w').write(txt)
