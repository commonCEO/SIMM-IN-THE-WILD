#!/usr/bin/env python3
"""Reads the GLB back and writes manifest.json: hash, parts, triangles, bounds, edges. Stops on missing, doubled or unknown parts, on bad
numbers and on triangles without area. usage: python3 manifest.py [glb]"""
import hashlib, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
import clay as C
WANT = ['body', 'eyes_open', 'eyes_closed', 'mouth_smile', 'mouth_round', 'top_curl', 'top_mushrooms', 'top_leaves', 'top_bell']
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'moss_m001.glb')
raw = open(path, 'rb').read()
g, b = C.read_glb(path)
KIND = {5126: np.float32, 5123: np.uint16, 5121: np.uint8, 5125: np.uint32}


def read(i):
    a = g['accessors'][i]
    v = g['bufferViews'][a['bufferView']]
    n = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a['type']]
    t = KIND[a['componentType']]
    assert v.get('byteStride', 0) in (0, n * t().nbytes), 'the parts of a vertex lie apart: this reader cannot read that'
    return np.frombuffer(b, t, a['count'] * n, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, n)


parts = {}
for n in g['nodes']:
    if 'mesh' not in n: continue
    assert n['name'] not in parts, 'doubled ' + n['name']
    prim = g['meshes'][n['mesh']]['primitives']
    assert len(prim) == 1, n['name']
    a = prim[0]['attributes']
    V, N, T = read(a['POSITION']).astype(float), read(a['NORMAL']).astype(float), read(prim[0]['indices']).reshape(-1, 3).astype(int)
    assert np.isfinite(V).all() and np.isfinite(N).all() and T.max() < len(V) and 'COLOR_0' in a, n['name']
    area = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1) / 2
    assert area.min() > 0, n['name'] + ': a triangle without area'
    _, same = np.unique(np.round(V, 6), axis=0, return_inverse=True)
    e = np.sort(np.concatenate([same.reshape(-1)[T][:, [0, 1]], same.reshape(-1)[T][:, [1, 2]], same.reshape(-1)[T][:, [2, 0]]]), axis=1)
    count = np.unique(e, axis=0, return_counts=True)[1]
    V = V + np.array(n.get('translation', [0, 0, 0]))
    parts[n['name']] = {'triangles': len(T), 'vertices': len(V), 'min': V.min(0).round(4).tolist(), 'max': V.max(0).round(4).tolist(), 'pivot': n.get('translation', [0, 0, 0]), 'open_edges': int((count == 1).sum()), 'edges_of_more_than_two': int((count > 2).sum())}
assert sorted(parts) == sorted(WANT), sorted(set(parts) ^ set(WANT))
out = {'file': os.path.basename(path), 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw), 'triangles': sum(p['triangles'] for p in parts.values()),
       'triangles_shown_at_once': {t: parts['body']['triangles'] + parts['eyes_open']['triangles'] + parts['mouth_smile']['triangles'] + parts[t]['triangles'] for t in WANT if t.startswith('top_')},
       'axes': 'metres, Y up, +Z front, origin on the ground', 'images': len(g.get('images', [])), 'skins': len(g.get('skins', [])), 'animations': len(g.get('animations', [])), 'parts': parts}
json.dump(out, open(os.path.join(HERE, 'manifest.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'parts'}))
print({k: (p['triangles'], p['open_edges'], p['edges_of_more_than_two']) for k, p in parts.items()})
print('body', parts['body']['min'], parts['body']['max'])
