#!/usr/bin/env python3
"""Reads out/lavatron.glb back, moves every vertex through every clip and measures. usage: python3 check.py [table]"""
import os
import sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
import clay as C

j, b = C.read_glb(os.path.join(HERE, os.environ.get('LAVA', 'out'), 'lavatron.glb'))
TYPE = {5126: np.float32, 5123: np.uint16, 5121: np.uint8, 5125: np.uint32}
N = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)


def acc(i):
    a = j['accessors'][i]
    v = j['bufferViews'][a['bufferView']]
    n = N[a['type']]
    return np.frombuffer(b, TYPE[a['componentType']], a['count'] * n, v.get('byteOffset', 0)).reshape(a['count'], n)


def mat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


nodes = j['nodes']
skin = j['skins'][0]
jo = skin['joints']
par = {c: i for i, n in enumerate(nodes) for c in n.get('children', [])}
ibm = acc(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
mesh = {}
for n in nodes:
    if 'mesh' in n:
        p = j['meshes'][n['mesh']]['primitives'][0]
        a = p['attributes']
        mesh[n['name']] = (acc(a['POSITION']), acc(a['JOINTS_0']).astype(int), acc(a['WEIGHTS_0']), acc(p['indices']).reshape(-1, 3), acc(a['TEXCOORD_0']), acc(a['NORMAL']))


def frame(an, k):
    loc = {i: [np.array(nodes[i].get('translation', [0, 0, 0]), float), np.eye(3), np.ones(3)] for i in jo}
    for c in an['channels']:
        s = an['samplers'][c['sampler']]
        v = acc(s['output'])[k]
        h = {'translation': 0, 'rotation': 1, 'scale': 2}[c['target']['path']]
        loc[c['target']['node']][h] = mat(v) if h == 1 else v
    W = {}
    for i in jo:
        t, R, s = loc[i]
        M = np.eye(4)
        M[:3, :3], M[:3, 3] = R * s, t
        W[i] = W[par[i]] @ M if par[i] in W else M
    return np.stack([W[i] for i in jo])


def skinned(name, W):
    V, J, w = mesh[name][:3]
    M = W @ ibm
    H = np.concatenate([V, np.ones((len(V), 1))], 1)
    return np.einsum('va,vaij,vj->vi', w, M[J], H)[:, :3]


BODY = ('lava_body', 'lava_head', 'lava_blades')
bone = [nodes[i]['name'] for i in jo]
if __name__ == '__main__':
    tot = 0
    for n, (V, J, w, T, UV, Nm) in mesh.items():
        A = V[T]
        f = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
        q = np.round(V / 1e-5).astype(np.int64)
        _, inv = np.unique(q, axis=0, return_inverse=True)
        t = inv.reshape(-1)[T]
        E, c = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1), axis=0, return_counts=True)
        print(f'{n:13s} triangles {len(T):6d}  against the normals {int(((f * Nm[T].sum(1)).sum(1) < 0).sum()):3d}  without area {int((np.linalg.norm(f, axis=1) < 1e-12).sum()):3d}  open edges {int((c == 1).sum()):4d}  edges with more than two {int((c > 2).sum())}')
        tot += len(T)
    print('all', tot, ' weights sum', min(m[2].sum(1).min() for m in mesh.values()), max(m[2].sum(1).max() for m in mesh.values()))
    al = {n: 1 for n in BODY}
    for an in j['animations']:
        n = j['accessors'][an['samplers'][0]['input']]['count']
        lo, wide, front, rad, high, hc = [], [], [], [], [], []
        W0 = None
        for k in range(n):
            W = frame(an, k)
            V = np.concatenate([skinned(m, W) for m in BODY])
            lo.append(V[:, 1].min()); wide.append(np.abs(V[:, 0]).max()); front.append(V[:, 2].max()); high.append(V[:, 1].max())
            t = V[V[:, 1] < 0.03]
            rad.append(np.hypot(t[:, 0], t[:, 2]).max() if len(t) else 0)
            H = skinned('lava_head', W)
            hc.append((H.min(0) + H.max(0)) / 2)
            if k == 0:
                W0 = W
        same = float(np.abs(W - W0).max())
        hc = np.array(hc)
        print(f"{an['name']:11s} {n:3d} frames  lowest {min(lo):+.3f}..{max(lo):+.3f}  half width {max(wide):.2f}  front {max(front):.2f}  high {max(high):.2f}  touches ground within {max(rad):.2f}  head centre y {hc[:, 1].min():.2f}..{hc[:, 1].max():.2f} z {hc[:, 2].min():.2f}..{hc[:, 2].max():.2f}  first = last {same < 1e-3}")
