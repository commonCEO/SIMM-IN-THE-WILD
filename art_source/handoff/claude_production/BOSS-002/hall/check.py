"""Measures the finished files: sizes, materials, textures, what the walls hide from the game camera, lights in one screen."""
import hashlib
import io
import json
import os
import struct
import sys
import numpy as np
from PIL import Image
import plan
from clay import read_glb

D = sys.argv[1] if len(sys.argv) > 1 else 'out'
K = np.tan(np.radians(39.8))
for f in ('hall_king.glb', 'entrance_king.glb'):
    j, b = read_glb(os.path.join(D, f))
    A = lambda i: np.frombuffer(b, {5126: np.float32, 5123: np.uint16, 5125: np.uint32}[j['accessors'][i]['componentType']], count=j['accessors'][i]['count'] * {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[j['accessors'][i]['type']], offset=j['bufferViews'][j['accessors'][i]['bufferView']]['byteOffset'])
    total = 0
    pts = []
    for n in j['nodes']:
        if 'mesh' not in n:
            continue
        for p in j['meshes'][n['mesh']]['primitives']:
            V, T = A(p['attributes']['POSITION']).reshape(-1, 3), A(p['indices'])
            total += len(T) // 3
            m = j['materials'][p['material']]['name']
            assert np.isfinite(V).all() and T.max() < len(V)
            V = V * np.array(n.get('scale', [1, 1, 1])) + np.array(n.get('translation', [0, 0, 0]))
            pts.append((n['name'], m, V, T.reshape(-1, 3)))
            print('  %-16s %-8s %7d triangles  x %.2f..%.2f  y %.2f..%.2f  z %.2f..%.2f' % (n['name'], m, len(T) // 3, V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(), V[:, 2].min(), V[:, 2].max()))
    tex = [Image.open(io.BytesIO(b[j['bufferViews'][i['bufferView']]['byteOffset']:][:j['bufferViews'][i['bufferView']]['byteLength']])).size for i in j['images']]
    print(f, total, 'triangles, textures', tex, 'sha256', hashlib.sha256(open(os.path.join(D, f), 'rb').read()).hexdigest())
    if f == 'hall_king.glb':
        # floor: every tile of the plan covered once, flat at 0
        F = [(V, T) for n, m, V, T in pts if n.startswith('floor_')]
        assert all(abs(V[:, 1]).max() < 1e-6 for V, T in F)
        c = np.concatenate([V[T].mean(1) for V, T in F])
        a = sum(np.abs(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])[:, 1])[plan.rects(*V[T].mean(1)[:, [0, 2]].T)[0].min(1) < 0].sum() / 2 for V, T in F)
        g = [(x + .5, z + .5) for x in range(68) for z in range(58) if plan.inside_tile(x + .5, z + .5)]
        print('  floor inside the plan %.2f m2, plan %.2f m2' % (a, len(g) * .64))
        # what stands on the floor or hides it: sample the rock surfaces densely
        for n, m, V, T in pts:
            if m not in ('rock', 'crystal', 'moss', 'lava') or n.startswith('floor'):
                continue
            P = np.concatenate([V[T].mean(1), V])
            d = plan.rects(P[:, 0], P[:, 2])[0].min(1)
            up = P[:, 1] > .03
            inn = max(0, -d[up].min()) if up.any() else 0
            zg = P[:, 2] - P[:, 1] / K                                 # the place on the ground that this point hides from the camera
            e = plan.rects(P[:, 0], zg)[0].min(1)
            south = (e < 0) & up
            deep = np.where(south, plan.wall_distance(P[:, 0], zg), 0)
            i = deep.argmax()
            print('  %-16s reaches %.2f m over the floor; hides at most %.2f m of floor (at x %.1f z %.1f, height %.2f)' % (n, inn, deep.max(), P[i, 0], P[i, 2], P[i, 1]))
L = json.load(open(os.path.join(D, 'lights_king.json')))
H = np.array([l['at'] for l in L if l['scene'] == 'hall_king'])
best = (0, 0, 0)
r = plan.RECT
for x in np.arange(7, 53, .4):
    for z in np.arange(6, 44, .4):
        if plan.rects(np.array([x]), np.array([z]))[0].min() < 0:
            zz = H[:, 2] - H[:, 1] / K
            k = int(((np.abs(H[:, 0] - x) < 6.4) & (np.abs(H[:, 2] - z) < 6.25)).sum())
            best = max(best, (k, round(x, 1), round(z, 1)))
print('lights hall', len(H), 'entrance', len(L) - len(H), 'most in one screen of 12.8 x 12.5 m:', best)
