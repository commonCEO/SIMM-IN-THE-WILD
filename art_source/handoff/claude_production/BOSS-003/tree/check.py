#!/usr/bin/env python3
"""Reads out/tree.glb back, moves every vertex through every clip and measures. usage: python3 check.py [table]"""
import os
import sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
import clay as C

j, b = C.read_glb(os.path.join(HERE, os.environ.get('TREE', 'out'), 'tree.glb'))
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


BODY = ('tree_body', 'tree_crown', 'tree_staff')
bone = [nodes[i]['name'] for i in jo]
ix = {n: i for i, n in enumerate(bone)}
FACE = (0, 0.40, 0.395)                                                         # middle of the face, seen from the bone head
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
        lo, wide, front, rad, high, hc, low = [], [], [], [], [], [], []
        W0 = None
        for k in range(n):
            W = frame(an, k)
            V = np.concatenate([skinned(m, W) for m in BODY])
            lo.append(V[:, 1].min()); wide.append(np.abs(V[:, 0]).max()); front.append(V[:, 2].max()); high.append(V[:, 1].max())
            B_, S_ = skinned('tree_body', W), skinned('tree_staff', W)
            rad.append([np.hypot(t[:, 0], t[:, 2]).max() if len(t) else 0 for t in (B_[B_[:, 1] < 0.03], S_[S_[:, 1] < 0.03])])
            low.append([B_[:, 1].min(), S_[:, 1].min()])
            hc.append((W[ix['head']] @ [*FACE, 1])[:3])
            if k == 0:
                W0 = W
        rad, low = np.array(rad).max(0), np.array(low).min(0)
        same = float(np.abs(W - W0).max())
        hc = np.array(hc)
        print(f"{an['name']:11s} {n:3d} frames  lowest body {low[0]:+.3f} staff {low[1]:+.3f}  half width {max(wide):.2f}  front {max(front):.2f}  high {max(high):.2f}  touches ground within: body {rad[0]:.2f} staff {rad[1]:.2f}  middle of the face y {hc[:, 1].min():.2f}..{hc[:, 1].max():.2f} z {hc[:, 2].min():.2f}..{hc[:, 2].max():.2f}  first = last {same < 1e-3}")
    A = {a['name']: a for a in j['animations']}
    last = lambda n: j['accessors'][A[n]['samplers'][0]['input']]['count'] - 1
    pairs = [('sleep', 'wake'), ('wake', 'idle')] + [(k + '_warn', k + '_hit') for k in ('roots', 'sweep', 'vine', 'acorns')] + [(k + '_hit', 'idle') for k in ('roots', 'sweep', 'vine', 'acorns')] + [('hurt', 'idle'), ('tired', 'cool'), ('cool', 'sit'), ('sit', 'give'), ('give', 'sit'), ('idle', 'walk'), ('idle', 'tired')]
    print('largest jump of a vertex from the last frame of one clip to the first of the next, in mm:')
    for a, b_ in pairs:
        X = [np.concatenate([skinned(m, frame(A[n], k)) for m in BODY]) for n, k in ((a, last(a)), (b_, 0))]
        print(f'   {a} > {b_}: {np.linalg.norm(X[0] - X[1], axis=1).max() * 1000:.1f}')
    for n in ('idle', 'vine_warn', 'vine_hit', 'tired'):
        d = []
        for k in range(last(n) + 1):
            W = frame(A[n], k)
            q = [W[ix[b_]][:3, 3] for b_ in ('vine1', 'vine2', 'vine3')]
            d.append(sum(np.linalg.norm(q[i + 1] - q[i]) for i in range(2)))
        print(f'   length of the loose vine in {n}: {min(d):.2f} to {max(d):.2f} m (0.50 at rest)')
    W = frame(A['idle'], 0)
    for m in BODY:
        v = skinned(m, W)
        print(f'idle, first frame: {m:11s}', v.min(0).round(2).tolist(), v.max(0).round(2).tolist())
    for n, ks in (('sleep', (0,)), ('roots_hit', (0, 2, 3, 4)), ('sweep_hit', (3, 6, 9, 12, 15)), ('vine_hit', (2, 3, 4, 6, 7, 8)), ('acorns_hit', (4,)), ('give', (24, 33)), ('tired', (0,))):
        for k in ks:
            W = frame(A[n], k)
            v = skinned('tree_staff', W)
            c = np.concatenate([skinned(m, W) for m in ('tree_body', 'tree_crown')])
            f = (W[ix['foot_l']] @ [0, -0.17, 0, 1])[:3]
            h = [(W[ix[q]] @ [s * 0.1, 0, 0, 1])[:3].round(2).tolist() for q, s in (('hand_l', -1), ('hand_r', 1))]
            print(f'   {n} {k / 30:.2f} s: vine end {W[ix["vine3"]][:3, 3].round(2).tolist()} staff front {v[:, 2].max():.2f}  left foot {f.round(2).tolist()}  reach body {np.hypot(c[:, 0], c[:, 2]).max():.2f} staff {np.hypot(v[:, 0], v[:, 2]).max():.2f}  top {c[:, 1].max():.2f}  hands {h}')
