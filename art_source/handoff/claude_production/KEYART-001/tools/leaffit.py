"""leaffit.py scene.png painting.png [step] [tree ...]: how far every single painted leaf of the oaks lies in the light, measured in the painting.

scene.png: the finished look without instruments (shot.sh out.png 2048x1270 --wait=6 --set=hud:0). build_oak.py leaves the place of every leaf in the picture in cache/leaves_<tree>.npz.
For each leaf that can be seen, its mean brightness in the scene is compared with the mean brightness of the painting on the same pixels. A leaf that is too dark moves towards the light,
one that is too bright towards the shade. One number for each leaf is kept, no pixel of the painting. Writes leaf_light.json, which build_oak.py reads. Run ballfit.py first: it sets how bright
the light and how dark the shade of a clump can be. When the shape of the clumps changes, delete leaf_light.json and measure anew."""
import json
import os
import sys
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
GREY = np.array([0.30, 0.59, 0.11])
CLEARER = 1.3
HUD = ((0, 0, 520, 140), (1888, 24, 2030, 148), (584, 1070, 1476, 1236))             # the instruments of the painting


def look(path, blur):
    return np.asarray(Image.open(path).convert('RGB').filter(ImageFilter.GaussianBlur(blur))).astype(float) @ GREY


def owners(P, T, H=1270, W=2048, fine=2):
    """For each pixel the triangle that lies in front, found by points laid closely over all triangles."""
    q = P[T]
    a = 0.5 * np.abs((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0]))
    n = np.clip(np.ceil(np.sqrt(a) * fine * 1.6).astype(int), 1, 60)
    out, dep = np.full(H * W, -1), np.full(H * W, 1e9)
    for k in np.unique(n):
        m = np.flatnonzero(n == k)
        i, j = np.meshgrid(np.arange(k), np.arange(k), indexing='ij')
        i, j = i[i + j < k], j[i + j < k]
        u, v = (i + 1 / 3) / k, (j + 1 / 3) / k
        S = q[m][:, None, 0] * (1 - u - v)[None, :, None] + q[m][:, None, 1] * u[None, :, None] + q[m][:, None, 2] * v[None, :, None]
        S, own = S.reshape(-1, 3), np.repeat(m, len(u))
        x, y = np.floor(S[:, 0]).astype(int), np.floor(S[:, 1]).astype(int)
        ok = (x >= 0) & (x < W) & (y >= 0) & (y < H)
        at, d, own = (y * W + x)[ok], S[ok, 2], own[ok]
        o = np.argsort(-d, kind='stable')
        at, d, own = at[o], d[o], own[o]
        best = np.full(H * W, 1e9)
        best[at] = d
        who = np.full(H * W, -1)
        who[at] = own
        near = best < dep
        dep[near], out[near] = best[near], who[near]
    return out.reshape(H, W)


def main(scene, painting, step=0.6, trees=('left', 'smith', 'front', 'low')):
    path = HERE + '/leaf_light.json'
    table = json.load(open(path)) if os.path.exists(path) else {}
    for tree in trees:
        z = np.load(HERE + '/../cache/leaves_%s.npz' % tree)
        soft = 1.6 if tree == 'front' else 0.8
        mine, want = look(scene, soft), look(painting, soft)
        free = np.ones(mine.shape, bool)
        for x0, y0, x1, y1 in HUD:
            free[y0:y1, x0:x1] = False
        free[:, :9] = False
        t = owners(z['at'].astype(float), z['T'])
        own = z['own'][np.maximum(t, 0)]
        code = np.where((t >= 0) & free & (own[..., 1] >= 0), own[..., 0] * 100 + own[..., 1], -1).ravel()
        b = np.array(json.load(open(HERE + '/../cache/balls_%s.json' % tree)))[np.maximum(own[..., 0], 0) % 1000 * (own[..., 0] < len(json.load(open(HERE + '/../cache/balls_%s.json' % tree))))]
        Y, X = np.mgrid[0:code.shape[0] // mine.shape[1], 0:mine.shape[1]]      # the soft outline of a clump mixes with what lies behind it: only its inner part is measured
        code = np.where((np.hypot(X - b[..., 0], Y - b[..., 1]) < 0.92 * b[..., 2]).ravel(), code, -1)
        n = np.bincount(code + 1, minlength=20000)[1:]
        a, b = (np.bincount(code + 1, v.ravel(), minlength=20000)[1:] / np.maximum(n, 1) for v in (mine, want))
        for i in np.unique(z['guess'][:, 0].astype(int)):                         # a painted leaf seldom lies right under one of the model, the mean of the two is dull: so each leaf stands out from its clump a little more
            k = i * 100 + z['guess'][z['guess'][:, 0] == i, 1].astype(int)
            if n[k].sum():
                mean = (b[k] * n[k]).sum() / n[k].sum()
                b[k] = np.clip(mean + CLEARER * (b[k] - mean), 8, 250)
        new, off, least = {}, [], 45 if tree == 'front' else 22
        for i, j, guess, used in z['guess']:
            i, j = int(i), int(j)
            k = i * 100 + j
            if n[k] < least:
                continue
            v = 0.9 * (used + step * np.clip(2.2 * np.log((b[k] + 14) / (a[k] + 14)), -1.2, 1.2)) + 0.1 * np.clip(guess, -1.2, 1.2)
            new.setdefault(str(i), {})[str(j)] = round(float(np.clip(v, -2.0, 2.0)), 2)
            off.append((n[k], b[k] - a[k]))
        table[tree] = new
        q = np.array(off)
        print('%-6s %d leaves, brightness off by %.1f (%+.1f) of 255' % (tree, len(q), (np.abs(q[:, 1]) * q[:, 0]).sum() / q[:, 0].sum(), (q[:, 1] * q[:, 0]).sum() / q[:, 0].sum()))
    json.dump(table, open(path, 'w'), separators=(',', ':'), sort_keys=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], *map(float, sys.argv[3:4]), *([tuple(sys.argv[4:])] if len(sys.argv) > 4 else []))
