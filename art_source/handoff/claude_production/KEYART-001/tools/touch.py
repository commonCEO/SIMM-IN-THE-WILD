"""Broad colour touches for a character, measured against the painting.

touch.py who shape.npz bones.json render.png x0,y0,zoom painting.png touches.json [--fresh]

The build script writes shape.npz (rest-pose mesh with the name of each part), the scene writes bones.json (skinning of the pose) and
render.png (the crop of the scene that starts at painting pixel x0,y0 and is drawn zoom times as large). The model is projected here with
the camera of layout.json. Both pictures are softened, so that only broad colour is compared. For each part a few wide soft spots are
placed on the visible surface and their factors are found by least squares; places close to an edge of a part are left out and outliers
count little. The result is a short table of places and factors (natural logarithm, linear light), no picture: the build script multiplies
its own painted texture with it. A second run adds what is still missing to the same spots.

Brush strokes: strokes_<who>.json next to this file holds, for each part, lines traced by eye on the painting: [half width in its pixels,
[[x, y], ...]]. The entry _hidden holds outlines of things that stand in front of the figure in the painting. The entry _only holds, for a part, outlines of the
same part in the painting: outside of them it is not compared, and what lies there takes the light of the nearest spots. The entry _pairs holds, for a group of parts, pairs of places
[x and y in the scene, x and y in the painting] that show the same thing. The painting is bent over the figure through them, for a figure whose shape differs from the painted one. The strokes are laid on the model here, and how much lighter, darker or warmer a stroke has to be is measured in the same way."""
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from clay import srgb_to_linear, stroke                                         # noqa: E402

SPOT = dict(head=(0.036, 0.034), hair=(0.045, 0.042), front_hair=(0.036, 0.034), ponytail=(0.045, 0.042))                           # spacing of the spots and their radius, metres
WIDE = (0.056, 0.050)
FINE = dict(simm=dict(hair=(0.040, 0.037), jacket=(0.036, 0.034), hands=(0.030, 0.028), straps=(0.036, 0.034), pack=(0.036, 0.034), boots=(0.045, 0.042), trousers=(0.045, 0.042), shirt=(0.045, 0.042), cuffs=(0.036, 0.034)))   # the same for one person only
SKIP = ('eyes', 'lids', 'fringe', 'pouch_studs', 'hood')
HUE = dict(jacket=0.42, head=0.20, hair=0.24, front_hair=0.24, ponytail=0.24, fringe=0.24, dungarees=0.12, bag=0.13, belt=0.13, pouches=0.13, trousers=0.08, boots=0.10, soles=0.08, apron=0.13, pocket=0.18, lip=0.16, straps=0.10, shirt=0.18)      # how far the hue may move; 0.26 for all others
PINK = dict(bronkings=dict(head=(0.16, 0.16)), simm=dict(head=(0.10, 0.16), hands=(0.10, 0.16)))                                    # skin: how far green may fall below and blue rise above the light of a spot
ONE = ('brows', 'soles', 'buckles', 'studs', 'fringe')                                            # parts that take one colour
FAR = ('head', 'arm_l', 'arm_r')                                                # skin beside a bright ground: a wider border is left out


def project(npz, bones, who):
    """Vertices of the model in the pose of the scene, in painting pixels, with their depth."""
    B = json.load(open(bones))
    B = B[[k for k in B if who in k.lower()][0]]
    c = json.load(open(HERE + '/../layout.json'))['camera']
    a = np.radians(c['pitch'])
    C, X, Y, Z = np.array(c['pos']), np.array([1, 0, 0.0]), np.array([0, np.cos(a), -np.sin(a)]), np.array([0, np.sin(a), np.cos(a)])
    f = 635 / np.tan(np.radians(c['fov']) / 2)
    V, W = npz['V'].astype(float), np.zeros((len(npz['V']), 3))
    for i, n in enumerate(npz['bones']):
        w = (npz['W'] * (npz['J'] == i)).sum(1)
        if w.any():
            M = np.array(B[str(n)]).reshape(3, 4)
            W += w[:, None] * (V @ M[:, :3].T + M[:, 3])
    q = W - C
    z = -(q @ Z)
    return np.stack([1024 + f * (q @ X) / z, 635 - f * (q @ Y) / z], 1), z, W, C


def raster(xy, z, T, w, h):
    """Which triangle is in front at every pixel centre, and where inside it."""
    a, b, c = xy[T[:, 0]], xy[T[:, 1]], xy[T[:, 2]]
    area = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    lo, hi = np.floor(np.minimum(np.minimum(a, b), c) - 0.5).astype(int), np.ceil(np.maximum(np.maximum(a, b), c) + 0.5).astype(int)
    ok = (np.abs(area) > 1e-9) & (hi[:, 0] > 0) & (hi[:, 1] > 0) & (lo[:, 0] < w) & (lo[:, 1] < h)
    size = (hi - lo).max(1)
    depth, tid = np.full(w * h, np.inf), np.full(w * h, -1)
    bar = np.zeros((w * h, 3))
    k = 2
    while k < 4 * max(w, h):
        i = np.nonzero(ok & (size <= k) & (size > (k // 2 if k > 2 else 0)))[0]
        for part in np.array_split(i, max(1, len(i) * k * k // 4000000)):
            if len(part) == 0:
                continue
            gx, gy = np.meshgrid(np.arange(k), np.arange(k))
            px, py = lo[part, 0][:, None] + gx.ravel(), lo[part, 1][:, None] + gy.ravel()
            x, y = px + 0.5, py + 0.5
            A, B_, C_, s = a[part], b[part], c[part], area[part][:, None]
            v = ((x - A[:, :1]) * (C_[:, 1:] - A[:, 1:]) - (y - A[:, 1:]) * (C_[:, :1] - A[:, :1])) / s
            u = ((B_[:, :1] - A[:, :1]) * (y - A[:, 1:]) - (B_[:, 1:] - A[:, 1:]) * (x - A[:, :1])) / s
            m = (v >= -1e-6) & (u >= -1e-6) & (u + v <= 1 + 1e-6) & (px >= 0) & (py >= 0) & (px < w) & (py < h)
            t = np.repeat(part, k * k).reshape(m.shape)[m]
            q, v, u = (py * w + px)[m], v[m], u[m]
            d = z[T[t, 0]] * (1 - u - v) + z[T[t, 1]] * v + z[T[t, 2]] * u
            o = np.lexsort((d, q))
            q, d, t, v, u = q[o], d[o], t[o], v[o], u[o]
            first = np.r_[True, q[1:] != q[:-1]] if len(q) else np.zeros(0, bool)
            q, d, t, v, u = q[first], d[first], t[first], v[first], u[first]
            near = d < depth[q]
            q = q[near]
            depth[q], tid[q] = d[near], t[near]
            bar[q] = np.stack([1 - u - v, v, u], 1)[near]
        k *= 2
    return tid.reshape(h, w), bar.reshape(h, w, 3)


def grow(m, n):
    """A mask, n pixels wider."""
    for _ in range(n):
        q = m.copy()
        q[1:] |= m[:-1]
        q[:-1] |= m[1:]
        q[:, 1:] |= m[:, :-1]
        q[:, :-1] |= m[:, 1:]
        m = q
    return m


def bend(pairs, at, stiff=6.0):
    """Places in the painting for places in the scene: a thin plate through the pairs, slightly smoothed."""
    s, q = np.asarray(pairs, float)[:, :2], np.asarray(pairs, float)[:, 2:]
    n = len(s)

    def u(a, b):
        r = ((a[:, None] - b[None]) ** 2).sum(2)
        return r * np.log(np.maximum(r, 1e-9)) / 2
    A = np.zeros((n + 3, n + 3))
    A[:n, :n], A[:n, n:] = u(s, s) + stiff * np.eye(n), np.c_[np.ones(n), s]
    A[n:, :n] = A[:n, n:].T
    k = np.linalg.solve(A, np.r_[q - s, np.zeros((3, 2))])
    return np.concatenate([p + u(p, s) @ k[:n] + np.c_[np.ones(len(p)), p] @ k[n:] for p in np.array_split(at, len(at) // 40000 + 1)])


def sample(im, xy):
    """A picture read between its pixels (centres at .5)."""
    h, w = im.shape[:2]
    x, y = np.clip(xy[:, 0] - 0.5, 0, w - 1.001), np.clip(xy[:, 1] - 0.5, 0, h - 1.001)
    i, j = x.astype(int), y.astype(int)
    fx, fy = ((x - i), (y - j)) if im.ndim == 2 else ((x - i)[:, None], (y - j)[:, None])
    return (im[j, i] * (1 - fx) + im[j, i + 1] * fx) * (1 - fy) + (im[j + 1, i] * (1 - fx) + im[j + 1, i + 1] * fx) * fy


def spots(P, gap, most=60):
    """Places that lie at least gap apart, chosen from P one after the other, always the one farthest from the others."""
    i = [int(np.argmin(np.linalg.norm(P - P.mean(0), axis=1)))]
    d = np.linalg.norm(P - P[i[0]], axis=1)
    while d.max() > gap and len(i) < most:
        i.append(int(d.argmax()))
        d = np.minimum(d, np.linalg.norm(P - P[i[-1]], axis=1))
    return P[i]


def main():
    who, shape, bones, render, at, painting, out = sys.argv[1:8]
    x0, y0, zoom = (int(v) for v in at.split(','))
    npz = np.load(shape)
    names, owner, T = [str(n) for n in npz['names']], npz['part'], npz['T']
    im = Image.open(render).convert('RGB')
    w, h = im.width // zoom, im.height // zoom
    mine = np.asarray(im.filter(ImageFilter.GaussianBlur(1.5 * zoom)).resize((w, h), Image.BOX), float) / 255
    ref = np.asarray(Image.open(painting).convert('RGB').filter(ImageFilter.GaussianBlur(1.0)).crop((x0, y0, x0 + w, y0 + h)), float) / 255
    xy, z, W, C = project(npz, bones, who)
    layout = json.load(open(HERE + '/../layout.json'))
    focal = 635 / np.tan(np.radians(layout['camera']['fov']) / 2)
    scale = [i['scale'] for i in layout['items'] if i['asset'] == who][0]
    tid, bar = raster(xy - [x0, y0], z, T, w, h)
    pid = np.where(tid >= 0, owner[T[np.maximum(tid, 0), 0]], -1)
    P = (npz['V'][T[np.maximum(tid, 0)]] * bar[..., None]).sum(2)
    fn = np.cross(W[T[:, 1]] - W[T[:, 0]], W[T[:, 2]] - W[T[:, 0]])
    to = C - W[T].mean(1)
    face = (fn * to).sum(1) / np.maximum(np.linalg.norm(fn, axis=1) * np.linalg.norm(to, axis=1), 1e-12)
    face = np.where(tid >= 0, np.abs(face[np.maximum(tid, 0)]), 0)                      # 1: seen from the front, 0: from the side
    traced = os.path.join(HERE, f'strokes_{who}.json')
    traced = json.load(open(traced)) if os.path.exists(traced) else {}
    whole_painting = Image.open(painting).convert('RGB')
    plain = np.asarray(whole_painting.crop((x0, y0, x0 + w, y0 + h)), float) / 255
    group, over, bent4, pairs_of = {}, {}, {}, traced.pop('_pairs', {})
    for key, pairs in pairs_of.items():                             # the painting bent over the figure
        g = np.stack(np.meshgrid(np.arange(w) + x0 + 0.5, np.arange(h) + y0 + 0.5), 2).reshape(-1, 2)
        over[key] = bend(pairs, g)
        for n in key.split():
            group[n] = key
        here = np.isin(pid, [names.index(n) for n in key.split() if n in names])
        soft, hard = np.asarray(whole_painting.filter(ImageFilter.GaussianBlur(1.0)), float) / 255, np.asarray(whole_painting, float) / 255
        ref, plain = (np.where(here[..., None], sample(v, over[key]).reshape(h, w, 3), old_) for v, old_ in ((soft, ref), (hard, plain)))
    for a in sys.argv[8:]:
        if a.startswith('--bent='):                                                # to check the pairs by eye: the painting as it is compared, beside the scene
            Image.fromarray((np.concatenate([np.where(pid[..., None] >= 0, plain, plain * 0.5 + 0.5), mine], 1) * 255).round().astype(np.uint8)).resize((w * 8, h * 4), Image.LANCZOS).save(a[7:])
    a, b = srgb_to_linear(ref), srgb_to_linear(mine)
    want = np.clip(np.log(a + 0.006) - np.log(b + 0.006), -1.1, 1.1)
    a = srgb_to_linear(plain)
    b = srgb_to_linear(np.asarray(im.filter(ImageFilter.GaussianBlur(0.75 * zoom)).resize((w, h), Image.BOX), float) / 255)
    sharp = np.clip(np.log(a + 0.006) - np.log(b + 0.006), -1.6, 1.6)                       # the same with the small strokes still in it
    if traced:
        t4, b4 = raster((xy - [x0, y0]) * 4, z, T, w * 4, h * 4)
        own4 = np.where(t4 >= 0, owner[T[np.maximum(t4, 0), 0]], -1)
    for px in traced.pop('_hidden', []):                                           # what the painting hides behind something else is not compared
        im_ = Image.new('L', (w, h), 0)
        ImageDraw.Draw(im_).polygon([(x - x0, y - y0) for x, y in px], fill=1)
        covered = np.asarray(im_) > 0
        for n, key in group.items():
            if n in names:
                covered = covered | ((pid == names.index(n)) & (sample(np.asarray(im_, float), over[key] - [x0, y0]).reshape(h, w) > 0.5))
        pid = np.where(covered, -1, pid)
    only = {}
    for n, outlines in traced.pop('_only', {}).items():
        im_ = Image.new('L', (w * 4, h * 4), 0)
        for px in outlines:
            ImageDraw.Draw(im_).polygon([((x - x0) * 4, (y - y0) * 4) for x, y in px], fill=255)
        only[n] = np.asarray(im_.resize((w, h), Image.BOX)) > 128
        for _ in range(2):                                                       # the painted outline is soft: its border holds some of the ground
            less = ~grow(~only[n], 1)
            only[n] = less if less.sum() > 0.55 * only[n].sum() else only[n]
        if n in group:
            only[n] = sample(only[n].astype(float), over[group[n]] - [x0, y0]).reshape(h, w) > 0.5
    edge = np.zeros(pid.shape, bool)
    edge[1:] |= pid[1:] != pid[:-1]
    edge[:-1] |= pid[1:] != pid[:-1]
    edge[:, 1:] |= pid[:, 1:] != pid[:, :-1]
    edge[:, :-1] |= pid[:, 1:] != pid[:, :-1]
    table = {} if '--fresh' in sys.argv or not os.path.exists(out) else json.load(open(out))
    for i, n in enumerate(names):
        if n in SKIP or not (pid == i).any():
            continue
        for wide in ((3, 2, 1, 0) if n in FAR else (2, 1, 0)):                   # keep away from the edges, less in small parts
            m = (pid == i) & ~(grow(edge, wide - 1) if wide else np.zeros_like(edge))
            if m.sum() > 60:
                break
        if m.sum() < 6:
            continue
        whole = P[m]
        if n in only:
            if (m & only[n]).sum() < 12:
                print('   nothing of', n, 'lies where the painting has it')
                continue
            m = m & only[n]
        p, t = P[m], want[m]
        gap, r = FINE.get(who, {}).get(n) or SPOT.get(n, WIDE)
        old = table.get(n)
        if old:
            c, r, amp = np.array(old['at'])[:, :3], old['r'], np.array(old['at'])[:, 3:]
        else:
            c = spots(whole, gap, 200 if who in FINE else 60) if m.sum() > (24 if n in FINE.get(who, {}) else 60) and n not in ONE else p.mean(0)[None]
            if len(c) == 1:
                r = 0.5                                                          # a small part takes one colour
            amp = np.zeros((len(c), 3))
        G = np.exp(-((p[:, None] - c[None]) ** 2).sum(2) / (2 * r * r))
        near = np.exp(-((c[:, None] - c[None]) ** 2).sum(2) / (2 * (1.3 * gap) ** 2)) * (1 - np.eye(len(c)))
        near = np.diag(near.sum(1)) - near                                       # neighbouring spots should not differ much, least of all in hue
        k = len(p) / len(c)
        parts = []
        for goal, had, soft in ((t.mean(1), amp.mean(1), 0.020), (t[:, 0] - t.mean(1), amp[:, 0] - amp.mean(1), 0.090), (t[:, 2] - t.mean(1), amp[:, 2] - amp.mean(1), 0.090)):
            q = np.ones(len(p))
            for _ in range(6):                                                   # outliers (an eye, a seam that lies elsewhere) count little
                A = (G * q[:, None]).T @ G + k * (0.012 * np.eye(len(c)) + soft * near)
                v = np.linalg.solve(A, (G * q[:, None]).T @ goal - k * soft * near @ had)
                q = 1 / np.maximum(1, np.abs(G @ v - goal) / 0.12)
            parts.append(v)
        new = np.stack([parts[0] + parts[1], parts[0] - parts[1] - parts[2], parts[0] + parts[2]], 1)
        amp = amp + new
        light = amp.mean(1, keepdims=True)                                       # broad light and shade may differ a lot, hue only a little
        tint = np.clip(amp - light, -HUE.get(n, 0.26), HUE.get(n, 0.26))
        if n in PINK.get(who, {}):
            tint[:, 1] = np.maximum(tint[:, 1], -PINK[who][n][0])
            tint[:, 2] = np.minimum(tint[:, 2], PINK[who][n][1])
        seen = (G * face[m][:, None]).sum(0) / np.maximum(G.sum(0), 1e-6) if n not in only else np.ones(len(c))         # what the painting hardly shows keeps the plain colour of the part
        seen = np.clip((seen - 0.30) / 0.30, 0, 1)[:, None]
        seen = seen * seen * (3 - 2 * seen) if len(c) > 1 else np.ones_like(seen)
        amp = np.clip(light, -1.5, 1.1) * (0.4 + 0.6 * seen) + tint * seen
        total = np.abs(np.exp(-((c[:, None] - c[None]) ** 2).sum(2) / (2 * r * r)) @ amp).max(1, keepdims=True)
        amp = amp * np.minimum(1, 1.25 / np.maximum(total, 1e-6))                  # touches() stops at 1.1: spots that ask for more would only push the edge of that plateau outwards with every run
        table[n] = dict(r=r, at=np.round(np.concatenate([c, amp], 1), 3).tolist())
        if n in traced:
            lines, had = [], [q[2] for q in old.get('lines', [])] if old else []
            for half, px in traced[n]:                                                        # from pixels of the painting to places on the model
                u = np.asarray(px, float)
                g = np.concatenate([a_ + (b_ - a_) * np.linspace(0, 1, 9)[:-1, None] for a_, b_ in zip(u[:-1], u[1:])] + [u[-1:]])
                j = np.clip(((g - [x0, y0]) * 4).astype(int), 0, [w * 4 - 1, h * 4 - 1])
                ok = own4[j[:, 1], j[:, 0]] == i
                if n in group:                                                     # the place of the scene that shows this place of the painting
                    y_, x_ = np.nonzero(own4 == i)
                    if n not in bent4:
                        bent4[n] = bend(pairs_of[group[n]], np.stack([x_ / 4 + x0 + 0.125, y_ / 4 + y0 + 0.125], 1))
                    far = ((bent4[n][:, None] - g[None]) ** 2).sum(2)
                    k_, ok = far.argmin(0), far.min(0) < 1.0
                    j = np.stack([x_[k_], y_[k_]], 1)
                j = j[ok]
                if ok.sum() < 3:
                    print('   a stroke misses', n, px)
                    lines.append(None)
                    continue
                q = (npz['V'][T[t4[j[:, 1], j[:, 0]]]] * b4[j[:, 1], j[:, 0]][..., None]).sum(1)
                size = np.linalg.norm(W[T[t4[j[:, 1], j[:, 0]], 0]].mean(0) - C)
                lines.append((half * size / focal / scale, q[np.unique(np.linspace(0, len(q) - 1, 7).round().astype(int))]))
            inside = (pid == i) & ~grow(edge, 0) & only.get(n, True)
            q, goal = P[inside], sharp[inside] - np.exp(-((P[inside][:, None] - c[None]) ** 2).sum(2) / (2 * r * r)) @ (amp - (np.array(old['at'])[:, 3:] if old else 0))
            B = np.stack([stroke(q.astype(np.float32), o[0], o[1]) if o else np.zeros(len(q)) for o in lines], 1)
            v = np.linalg.solve(B.T @ B + 1.2 * np.eye(len(lines)), B.T @ goal)
            v = v + (np.array(had) if len(had) == len(lines) else 0)
            light = np.clip(v.mean(1, keepdims=True), -1.5, 1.2)
            v = light + np.clip(v - v.mean(1, keepdims=True), -0.24, 0.24)
            table[n]['lines'] = [[round(float(o[0]), 5), np.round(o[1], 4).tolist(), np.round(k_, 3).tolist()] if o else [0.001, [[9, 9, 9], [9, 9, 9.01]], [0, 0, 0]] for o, k_ in zip(lines, v)]
        d = np.abs(ref[m] - mine[m]).mean() * 255
        print(f'{n:14s} {int(m.sum()):5d} px, {len(c):2d} spots, mean difference now {d:5.1f} of 255, colour painted {(ref[m].mean(0) * 255).astype(int).tolist()} mine {(mine[m].mean(0) * 255).astype(int).tolist()}')
    if '--show' not in sys.argv:
        json.dump(table, open(out, 'w'), separators=(',', ':'))
    m = pid >= 0
    print(f'all: {int(m.sum())} px, mean difference {np.abs(ref[m] - mine[m]).mean() * 255:.1f} of 255')


main()
