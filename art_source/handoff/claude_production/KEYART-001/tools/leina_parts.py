"""Split Leina L001's fused surface into arms, plant, can and body by walking over the surface from seed points; colour borders and creases are walls."""
import heapq
import io
import sys
import numpy as np
from PIL import Image
from meshio import *


def load(path):
    j, b = read_glb(path)
    m = [n for n in j['nodes'] if 'mesh' in n][0]
    p = j['meshes'][m['mesh']]['primitives'][0]
    a = p['attributes']
    g = dict(V=accessor(j, b, a['POSITION']), N=accessor(j, b, a['NORMAL']), UV=accessor(j, b, a['TEXCOORD_0']), J=accessor(j, b, a['JOINTS_0']), W=accessor(j, b, a['WEIGHTS_0']), T=accessor(j, b, p['indices']).reshape(-1, 3).astype(int))
    g['names'] = [j['nodes'][k]['name'] for k in j['skins'][m['skin']]['joints']]
    tex = j['textures'][j['materials'][p['material']]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
    g['im'] = im = np.asarray(Image.open(io.BytesIO(image(j, b, tex))).convert('RGB')).astype(float) / 255
    h, w = im.shape[:2]
    uv = g['UV'] % 1.0
    g['C'] = im[np.minimum((uv[:, 1] * h).astype(int), h - 1), np.minimum((uv[:, 0] * w).astype(int), w - 1)]
    return j, b, m, p, g


def welded(g):
    """One vertex per place: positions, averaged normals and colours, triangles and the map from the file's vertices."""
    w = weld(g['V'])
    n = w.max() + 1
    first = np.zeros(n, int)
    first[w[::-1]] = np.arange(len(w))[::-1]
    N, C = np.zeros((n, 3)), np.zeros((n, 3))
    np.add.at(N, w, g['N'])
    np.add.at(C, w, g['C'])
    return w, g['V'][first].astype(float), N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9), C / np.bincount(w)[:, None], w[g['T']]


def walk(V, N, C, T, seeds, wall=60.0, crease=40.0):
    """Label of the nearest seed over the surface. Crossing a colour border or a concave crease costs extra. seeds: name -> vertex indices."""
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    e = np.unique(np.sort(e, 1), axis=0)
    d = V[e[:, 1]] - V[e[:, 0]]
    L = np.linalg.norm(d, axis=1)
    dc = np.linalg.norm(C[e[:, 1]] - C[e[:, 0]], axis=1)
    conc = np.maximum(0, ((N[e[:, 0]] - N[e[:, 1]]) * d).sum(1) / np.maximum(L, 1e-9))
    cost = L * (1 + wall * dc) + 0.004 * crease * np.maximum(conc - 0.25, 0)
    nb = [[] for _ in range(len(V))]
    for (a, b), c in zip(e.tolist(), cost.tolist()):
        nb[a].append((b, c))
        nb[b].append((a, c))
    names = list(seeds)
    lab, best, q = np.full(len(V), -1), np.full(len(V), np.inf), []
    for k, n in enumerate(names):
        for i in np.atleast_1d(seeds[n]).tolist():
            if best[i] > 0:
                best[i], lab[i] = 0, k
                q.append((0.0, i))
    heapq.heapify(q)
    while q:
        c, i = heapq.heappop(q)
        if c > best[i]:
            continue
        for k, w in nb[i]:
            if c + w < best[k]:
                best[k], lab[k] = c + w, lab[i]
                heapq.heappush(q, (c + w, k))
    return lab, names


def seeds_of(V, N, C):
    """Seeds by place and paint."""
    x, y, z = V.T
    r, g, b = C.T
    sat, lum = C.max(1) - C.min(1), C @ [0.2126, 0.7152, 0.0722]
    coral = (r > 0.45) & (r > 1.9 * g) & (r > 2.2 * b)
    green = (g > 1.02 * r) & (g > 1.35 * b)
    grey = (sat < 0.10) & (lum > 0.18) & (lum < 0.92)
    skin = (r > 0.55) & (g > 0.36) & (b > 0.24) & (r < 2.1 * g) & (sat > 0.12)
    near = lambda *p: np.array([int(np.argmin(np.linalg.norm(V - np.asarray(q), axis=1))) for q in p])
    w = lambda m: np.flatnonzero(m)
    core = (np.abs(x) < 0.17) & (y > 0.10) & (y < 0.80)
    s = dict(
        arm_r=np.concatenate([near((0.30, 0.68, 0.05), (0.31, 0.70, 0.10), (0.27, 0.62, 0.08), (0.29, 0.76, 0.05), (0.26, 0.58, 0.10), (0.28, 0.60, 0.05)), w((x > 0.245) & (y > 0.60) & (y < 1.02) & (z < 0.105))]),
        plant=w((x > 0.235) & (y > 0.50) & (y < 0.80) & (z > 0.150)),
        roots=w((x > 0.20) & (y < 0.520) & (y > 0.44) & (z > 0.05) & (z < 0.17) & (lum < 0.30) & (sat < 0.25) & (r > g)),
        body=np.concatenate([w(core & coral), w((np.abs(x) < 0.13) & (y > 0.10)), w((y < 0.18)), near((0.20, 0.50, 0.10), (0.20, 0.52, 0.13))]),
        arm_l=np.concatenate([w((x < -0.238) & (y > 0.655) & (y < 1.02) & (z < 0.105)), near((-0.30, 0.68, 0.03), (-0.28, 0.64, 0.06), (-0.28, 0.76, 0.02))]),
        can=w((x < -0.205) & (y > 0.19) & (y < 0.585) & grey))
    return s


CUTS = [('arm_r', 'plant', 0, 9), ('arm_r', 'roots', 0, 9), ('body', 'roots', 0, 9), ('body', 'plant', 0, 9), ('plant', 'roots', 0, 9), ('arm_r', 'body', 0, 0.80),
        ('arm_l', 'can', 0, 9), ('body', 'can', 0, 9), ('arm_l', 'body', 0, 0.80)]


if __name__ == '__main__':
    from clay import Glb, png_bytes
    j, b, m, p, g = load(sys.argv[1])
    w, V, N, C, T = welded(g)
    s = seeds_of(V, N, C)
    print({k: len(v) for k, v in s.items()})
    lab, names = walk(V, N, C, T, s)
    f = lab[T]
    mix = (f[:, 0] != f[:, 1]) | (f[:, 1] != f[:, 2])
    pairs = {}
    for a in f[mix]:
        k = '/'.join(names[i] for i in sorted(set(a.tolist())))
        pairs[k] = pairs.get(k, 0) + 1
    print(pairs)
    for i, k in enumerate(names):
        if (lab == i).any():
            print(f'{k:6s} tris {(f == i).all(1).sum():6d}', V[lab == i].min(0).round(3), V[lab == i].max(0).round(3))
    pal = np.array([[60, 160, 255], [255, 60, 200], [255, 255, 255], [230, 90, 60], [60, 220, 120], [250, 230, 60]]) / 255.0
    G = Glb('labels')
    mt = G.material('labels', tex=G.image(png_bytes(np.repeat(np.repeat(pal[None], 8, 0), 8, 1)), 'labels'), rough=0.9)
    fl = np.array([np.bincount(a, minlength=6).argmax() for a in f])
    pr = G.prim(V[T].reshape(-1, 3).astype(np.float32), N[T].reshape(-1, 3).astype(np.float32), np.arange(T.size).reshape(-1, 3), mt, uv=np.repeat(np.stack([(fl + 0.5) / 6, np.full(len(fl), 0.5)], 1), 3, 0).astype(np.float32))
    G.node('labels', mesh=G.mesh('labels', [pr]))
    G.save(sys.argv[2])
