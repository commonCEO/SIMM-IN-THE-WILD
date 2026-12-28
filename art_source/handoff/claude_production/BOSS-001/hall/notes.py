"""Writes NOTES.md from the finished files: python3 notes.py (after build_hall.py)"""
import hashlib
import json
import os
import subprocess
import sys
H = os.path.dirname(os.path.abspath(__file__))
rep = subprocess.run([sys.executable, 'check.py', 'out'], cwd=H, capture_output=True, text=True, check=True).stdout.rstrip()
sha = '\n'.join('%s  %s  %d bytes' % (hashlib.sha256(open(os.path.join(H, 'out', f), 'rb').read()).hexdigest(), f, os.path.getsize(os.path.join(H, 'out', f))) for f in sorted(os.listdir(os.path.join(H, 'out'))) if f not in ('NOTES.md', 'sha256.txt'))
open(os.path.join(H, 'out', 'sha256.txt'), 'w').write('\n'.join(' '.join(l.split()[:2]).replace(' ', '  ') for l in sha.splitlines()) + '\n')
E = json.load(open(os.path.join(H, 'out', 'env.json')))
txt = f'''# Volcano hall and entrance

Build everything: `python3 build_hall.py` (about 90 s on a quiet machine; `--fast` = coarse draft that stays in `work/`; `--hold` = full quality, also stays in `work/`; `hall` or `entrance` builds one of them).
The finished files land whole in `out/`. Pictures: `./shot.sh <folder> --jobs=still,still_n,still_s,still_w,still_e,still_sw,still_se,last,east,start,entrance,plan,door,cor,west,southwest,south [--mark=1] [--cool=1] [--src=../out]`.
Files: `plan.py` (the plan and distances), `paint.py` (textures), `build_hall.py` (meshes, lights), `check.py` (measures the files), `clay.py` and `clay_blender.py` (copies of the project tools), `godot/` (test scene).

## Parts
- hall.glb, root `hall`: `floor_last`, `floor_start`, `floor_east`, `floor_far` (material `floor`, one texture each); `walls_<room or corridor>`, `gate_left`, `gate_right`, `wall_face`, `stones`, `under` (material `rock`; `under` = one dark sheet 0.66 m below the floor, 2 triangles, so that no edge of the rock and no empty background shows); `lava` (pools, two falls, glowing seams in one mesh); `moss`; `crystals` (material `crystal`).
- entrance.glb, root `entrance`: `ground` (`floor`), `slope`, `stones` (`rock`), `moss`, `crystals`. There is NO `lava` part in it: the mouth glows by paint and one light.
- World metres = tile * 0.80, no offset, no rotation: put hall.glb at the origin. entrance.glb: origin on the ground before the mouth, opening at z -0.4.
- Tones of rock faces, moss, crystals and flowers come from small ramps in the rock sheet through the texture coordinates.
- lava.gdshader reads UV.y: above 20 = glowing seam in the floor (redder, darker), below -40 = fall (28 percent darker, slower), else pool. Uniforms: `cool` 0..1 (lava to grey blue stone), `speed`, `glow`, colours.
- env.json: parameters of `look.gd`; two of them are new: `ambient_color` (if set: ambient light is that colour instead of the sky) and `light_scale` / `light_attenuation` / `light_specular` for the point lights. See `godot/view.gd`, function `_next`.
- Hall light: {json.dumps(E['hall'])}
- Entrance light: {json.dumps(E['entrance'])}

## The still camera in the last hall
The jobs `still...` draw what the game shows there: aimed at tile 56.5, 13.0, 0.45 m higher as in `stage.gd`, size 8.0, Simm in the middle or at an edge. Round this hall the rock stays light for 2.8 m and sinks into the dark only outside the window.

## Notes on the plan
- Corridor 44,31 (up from the south room) ends one tile below corridor 36,27, exactly as in `src/model.js`: it is a dead end, a low rock wall closes it.
- The floor runs 0.4 m under the walls so that no gap shows; where Simm must stop is the plan. In front of the start room a round apron of light (0.84 m wide each side, 1.2 m deep) lies outside the plan: the way out at x 25.6, z 24.8.
- In room corners small boulders lean over the floor; the middle of Simm never gets there (0.175 m margin of the old game).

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
open(os.path.join(H, 'out', 'NOTES.md'), 'w').write(txt)
