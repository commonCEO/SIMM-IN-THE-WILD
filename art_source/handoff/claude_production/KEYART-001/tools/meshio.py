"""Read skinned GLB meshes into arrays and write changed ones back without touching the rig, the skin or the actions."""
import json
import struct
import numpy as np
from clay import read_glb

TYPES = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def accessor(j, b, i):
    a = j['accessors'][i]
    v = j['bufferViews'][a['bufferView']]
    t, n = np.dtype(TYPES[a['componentType']]), WIDTH[a['type']]
    o, st = v.get('byteOffset', 0) + a.get('byteOffset', 0), v.get('byteStride', 0) or n * t.itemsize
    raw = np.frombuffer(b, np.uint8, count=st * (a['count'] - 1) + n * t.itemsize, offset=o)
    idx = np.arange(a['count'])[:, None] * st + np.arange(n * t.itemsize)[None]
    return np.frombuffer(raw[idx].tobytes(), t).reshape(a['count'], n).copy()


def weld(V, tol=1e-5):
    q = np.round(V / tol).astype(np.int64)
    _, inv = np.unique(q, axis=0, return_inverse=True)
    return inv.reshape(-1)


def components(T, n):
    """Label of the connected piece of every vertex (T already on welded ids)."""
    lab = np.arange(n)
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    while True:
        m = np.minimum(lab[e[:, 0]], lab[e[:, 1]])
        new = lab.copy()
        np.minimum.at(new, e[:, 0], m)
        np.minimum.at(new, e[:, 1], m)
        new = new[new]
        if (new == lab).all():
            return lab
        lab = new


def image(j, b, i):
    v = j['bufferViews'][j['images'][i]['bufferView']]
    return b[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]


def loops(T):
    """Border loops of a triangle list on welded ids, each in the order that keeps the surface's winding."""
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    have = set(map(tuple, e.tolist()))
    nxt = {}
    for a, b in have:
        if (b, a) not in have:
            nxt.setdefault(b, []).append(a)          # walk against the surface so a cap faces outwards
    out = []
    while nxt:
        a = next(iter(nxt))
        ring = [a]
        while True:
            q = nxt.get(ring[-1])
            if not q:
                break
            b = q.pop()
            if not q:
                del nxt[ring[-1]]
            if b == ring[0]:
                break
            ring.append(b)
        if len(ring) > 2:
            out.append(ring)
    return out


def repack(g):
    """Drop buffer views that nothing uses any more. Every kept view is copied byte for byte."""
    j = g.j
    used = {}

    def walk_acc(i):
        used.setdefault('a', set()).add(i)
    for me in j['meshes']:
        for p in me['primitives']:
            for i in p['attributes'].values():
                walk_acc(i)
            if 'indices' in p:
                walk_acc(p['indices'])
            for t in p.get('targets', []):
                for i in t.values():
                    walk_acc(i)
    for s in j.get('skins', []):
        if 'inverseBindMatrices' in s:
            walk_acc(s['inverseBindMatrices'])
    for a in j.get('animations', []):
        for s in a['samplers']:
            walk_acc(s['input'])
            walk_acc(s['output'])
    amap, acc = {}, []
    for i, a in enumerate(j['accessors']):
        if i in used['a']:
            amap[i] = len(acc)
            acc.append(a)
    for me in j['meshes']:
        for p in me['primitives']:
            p['attributes'] = {k: amap[i] for k, i in p['attributes'].items()}
            if 'indices' in p:
                p['indices'] = amap[p['indices']]
            for t in p.get('targets', []):
                for k in t:
                    t[k] = amap[t[k]]
    for s in j.get('skins', []):
        if 'inverseBindMatrices' in s:
            s['inverseBindMatrices'] = amap[s['inverseBindMatrices']]
    for a in j.get('animations', []):
        for s in a['samplers']:
            s['input'], s['output'] = amap[s['input']], amap[s['output']]
    j['accessors'] = acc
    views, vmap, buf = [], {}, bytearray()
    for holder in acc + j.get('images', []):
        i = holder['bufferView']
        if i not in vmap:
            v = dict(j['bufferViews'][i])
            raw = bytes(g.b[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])
            while len(buf) % 4:
                buf.append(0)
            v['byteOffset'] = len(buf)
            buf += raw
            vmap[i] = len(views)
            views.append(v)
        holder['bufferView'] = vmap[i]
    j['bufferViews'], g.b = views, buf


def exact_rig(g, j0, b0):
    """Put the rest pose, inverse binds, actions and sockets of the original rig (j0, b0) into g, byte for byte. Names and joint order must agree."""
    j = g.j
    at = {n.get('name'): i for i, n in enumerate(j['nodes'])}
    s0, s1 = j0['skins'][0], j['skins'][0]
    assert [j0['nodes'][i]['name'] for i in s0['joints']] == [j['nodes'][i]['name'] for i in s1['joints']], 'joint order differs'
    made = {}

    def take(i):
        if i not in made:
            a, x = dict(j0['accessors'][i]), accessor(j0, b0, i)
            a['bufferView'] = g.view(x.tobytes())
            a.pop('byteOffset', None)
            j['accessors'].append(a)
            made[i] = len(j['accessors']) - 1
        return made[i]
    frame = {'translation', 'rotation', 'scale', 'matrix'}
    for n in j0['nodes']:
        if 'mesh' in n:
            continue
        m = j['nodes'][at[n['name']]]
        for k in frame:
            m.pop(k, None)
        m.update({k: list(n[k]) for k in frame if k in n})
    s1['inverseBindMatrices'] = take(s0['inverseBindMatrices'])
    j['animations'] = [dict(name=a['name'],
                            samplers=[dict(s, input=take(s['input']), output=take(s['output'])) for s in a['samplers']],
                            channels=[dict(c, target=dict(c['target'], node=at[j0['nodes'][c['target']['node']]['name']])) for c in a['channels']])
                       for a in j0['animations']]
