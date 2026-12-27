"""dabfit.py: the small leaves of the berry bushes and of the loose bushes, measured on the painting. build_shrubs.py reads the table bush_dabs.json that it writes.

make <name> ...            looks for the leaves: long light strokes in the picture, one table entry for each (where its stalk and its tip lie, how wide it is). Where none is found, darker ones of the second layer fill the gap.
fit <scene.png> <name> ... compares every leaf of the bush at its place in a finished picture of the scene (look.sh) with the painting and corrects its light at the stalk and at the tip and its hue.
Kept are one place, one width, two numbers for the light and one for the hue of every leaf, no pixel of the painting."""
import json, os, re, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PAINT = os.path.join(os.environ.get('S', ''), 'ref/painting.png')
TABLE = os.path.join(HERE, 'bush_dabs.json')
src = open(os.path.join(HERE, 'build_shrubs.py')).read()
ns = {}
exec(src[src.index('BERRY = dict('):src.index('# end loose')], ns)
BERRY = {**ns['BERRY'], **ns['LOOSE']}
# how bright a leaf looks in the scene (0 to 255) and how red it is beside its green, for its light and its hue in the table: Y = a + b * light, R/G = c + d * hue. Measured on a first picture of the bushes
SEEN = dict(berry_bush=(7.3, 2.93, 0.68, 0.0053), berry_bush_b=(10.0, 2.90, 0.69, 0.0051), berry_small=(18.2, 2.73, 0.64, 0.0065), bush_buds=(12.0, 2.88, 0.56, 0.0077), bush_foot=(5.4, 3.26, 0.50, 0.0084))
CLEARER = 1.25                                                                     # a leaf seldom lies right over its painted one, which makes the bush dull: so each stands out from what lies around it a little more


def coarse(t, cell=16):
    """The leaves of the lower layer get no light and hue of their own from the painting: only the mean of all of them in cells of 16 by 16 pixels. So no table holds colours finer than about 8 pixels of the painting."""
    q = np.array(t['fill'], float)
    key = [tuple(k) for k in np.floor((q[:, :2] + q[:, 2:4]) / 2 / cell).astype(int)]
    for k in set(key):
        i = [j for j, c in enumerate(key) if c == k]
        q[i, 6:9] = q[i][:, 6:9].mean(0)
    t['fill'] = [[round(float(v), 1) for v in r] for r in q]


LUM = np.array([0.2126, 0.7152, 0.0722])
Z = 2                                                                              # the picture is read twice as fine


def load(path, box):
    x0, y0, x1, y1 = box
    im = Image.open(path).convert('RGB').crop(box)
    return np.asarray(im.resize(((x1 - x0) * Z, (y1 - y0) * Z), Image.BICUBIC)).astype(float)


def conv(a, k):
    h, w = a.shape[0] + k.shape[0], a.shape[1] + k.shape[1]
    r = np.fft.irfft2(np.fft.rfft2(a, (h, w)) * np.fft.rfft2(k, (h, w)), (h, w))
    p, q = k.shape[0] // 2, k.shape[1] // 2
    return r[p:p + a.shape[0], q:q + a.shape[1]]


def inside(edge, X, Y):
    m = np.zeros(X.shape, bool)
    e = np.array(edge, float)
    for (ax, ay), (bx, by) in zip(e, np.roll(e, -1, 0)):
        m ^= ((ay > Y) != (by > Y)) & (X < ax + (Y - ay) / (by - ay if by != ay else 1e-9) * (bx - ax))
    return m


def oval(X, Y, x0, y0, x1, y1, w, grow=1.0):
    """Below 1 inside the oval between two points."""
    d = np.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / d, (y1 - y0) / d
    a, b = (X - (x0 + x1) / 2) * ux + (Y - (y0 + y1) / 2) * uy, (Y - (y0 + y1) / 2) * ux - (X - (x0 + x1) / 2) * uy
    return np.hypot(a / (d / 2 * grow), b / (w / 2 * grow))


def make(name, T):
    D = BERRY[name]
    e = np.array(D['edge'])
    box = (*(e.min(0) - 14).astype(int), *(e.max(0) + 14).astype(int))
    C = load(PAINT, box)
    L = C @ LUM
    Y, X = np.mgrid[0:L.shape[0], 0:L.shape[1]] / Z + 0.25
    X, Y = X + box[0], Y + box[1]
    room = inside(D['edge'], X, Y)
    drop = set(D.get('drop', ()))
    for x, y, r, *_ in D['berries']:
        room &= np.hypot(X - x, Y - y) > r * 0.98
    for x, y, r, *_ in D['blooms']:
        room &= np.hypot(X - x, Y - y) > r * 0.9
    for i, (kind, x0, y0, x1, y1, w, *_) in enumerate(D['leaves']):
        if i not in drop:
            room &= oval(X, Y, x0, y0, x1, y1, w) > 0.92
    for pts, q in D['stems']:
        for (ax, ay, ar), (bx, by, br) in zip(pts, pts[1:]):
            room &= oval(X, Y, ax, ay, bx, by, ar + br, 1.05) > 1
    c = e.mean(0) + [0, D.get('fall', 14)]
    size = D.get('dab', 1.0)
    best = np.full(L.shape, -1e9)
    who = np.zeros(L.shape, int)
    F = []
    # berries, blossoms, stems, the large leaves and all around the bush are filled with the tone that lies beside them, so that no stroke is found along their rims
    M, K, ball = np.where(room, L, 0.0), room.astype(float), np.exp(-np.hypot(*np.mgrid[-20:21, -20:21]) ** 2 / 72.0)
    even = conv(M, ball) / np.maximum(conv(K, ball), 1e-2)
    calm, see = even, SEEN[name]
    L_ = np.where(room, L, even)
    low = L_ - conv(L_, np.ones((41, 41)) / 1681.0)
    for sw, sl in ((1.55, 3.0), (2.0, 4.0), (2.7, 5.2)):
        for k in range(16):
            t = np.pi * k / 16
            n = int(3 * sl * Z)
            v, u = np.mgrid[-n:n + 1, -n:n + 1] / Z
            a, b = u * np.cos(t) + v * np.sin(t), -u * np.sin(t) + v * np.cos(t)
            g = np.exp(-0.5 * (a / sl) ** 2) * (1 - (b / sw) ** 2) * np.exp(-0.5 * (b / sw) ** 2)
            g -= np.exp(-0.5 * (a / sl) ** 2 - 0.5 * (b / sw) ** 2) * g.sum() / np.exp(-0.5 * (a / sl) ** 2 - 0.5 * (b / sw) ** 2).sum()
            g /= np.abs(g).sum()
            r = conv(low, g[::-1, ::-1])
            m = r > best
            best[m], who[m] = r[m], len(F)
            F.append((t, sw, sl))
    # the direction that the strokes around a place have in common
    gy, gx = np.gradient(conv(L_, np.exp(-np.hypot(*np.mgrid[-6:7, -6:7]) ** 2 / 8.0) / 25.1))
    blur = np.exp(-np.hypot(*np.mgrid[-14:15, -14:15]) ** 2 / 50.0)
    A, B, Q = (conv(v, blur) for v in (gx * gx, gy * gy, gx * gy))
    along = 0.5 * np.arctan2(2 * Q, A - B) + np.pi / 2
    rng = np.random.default_rng(D['seed'])

    def dab(x, y, t, l, w, q, tone=1.0):
        d = np.array([np.cos(t), np.sin(t)])
        o = np.array([x, y]) - c
        s = d @ (o / 60.0 + [0, D.get('droop', 0.25)])
        d = d if s >= 0 else -d
        v = []
        for p in (-0.26, 0.30):
            z = np.exp(-0.5 * ((X - x - d[0] * l * p) ** 2 + (Y - y - d[1] * l * p) ** 2) / 1.7 ** 2)
            v.append((C * z[..., None]).sum((0, 1)) / z.sum())
        a, b = (n @ LUM for n in v)
        r = (v[0] + v[1])[0] / max((v[0] + v[1])[1], 1)
        near = calm[min(max(int((y - box[1]) * Z), 0), L.shape[0] - 1), min(max(int((x - box[0]) * Z), 0), L.shape[1] - 1)]
        light = lambda n: float(np.clip((near + CLEARER * (n - near) - see[0]) / see[1], 1.5, 98))
        return [round(float(n), 1) for n in (x - d[0] * l * 0.5, y - d[1] * l * 0.5, x + d[0] * l * 0.5, y + d[1] * l * 0.5, w, q, light(a), light(b), np.clip((r - see[2]) / see[3], 2, 98))], r
    dabs, open_ = [], room.copy()
    R = np.where(room, best, -1e9)
    most = D.get('most', 230)
    while len(dabs) < most:
        i = int(R.argmax())
        j, i = divmod(i, R.shape[1])
        if R[j, i] < D.get('least', 1.1):
            break
        t, sw, sl = F[who[j, i]]
        x, y = X[j, i], Y[j, i]
        l, w = min(3.3 * sl * rng.uniform(0.92, 1.1), 17) * size, 3.1 * sw * size
        q = 101 + 3 * min(R[j, i] / 8, 1) + rng.uniform(-1, 1)
        n, red = dab(x, y, t, l, w, q)
        n[5] = round(94.5 + 0.075 * min(max(n[6:8]), 90) + float(rng.uniform(-1, 1)), 1)       # light ones lie higher than dark ones
        o = oval(X, Y, *n[:4], w)
        if room[o < 0.9].mean() < 0.72 or red > 1.13:                                            # it would lie half on a berry, stand out of the bush or show bark or sand
            R[j, i] = -1e9
            R[np.hypot(X - x, Y - y) < 0.8] = -1e9
            continue
        dabs.append(n)
        R[o < D.get('apart', 1.12)] = -1e9
        open_[o < 0.85] = False
    # the second layer: darker leaves wherever there is still room
    fill = []
    free = np.where(open_, 1.0, 0.0)
    disc = (np.hypot(*np.mgrid[-7:8, -7:8]) <= 7).astype(float)
    score = conv(free, disc / disc.sum()) * inside(D['edge'], X, Y) + 1e-3 * rng.random(free.shape)
    while len(fill) < D.get('fills', 150):
        j, i = divmod(int(score.argmax()), score.shape[1])
        if score[j, i] < 0.25:
            break
        x, y = X[j, i], Y[j, i]
        l, w = 12.5 * size * rng.uniform(0.9, 1.15), 7.4 * size
        x, y = x + (c[0] - x) * 0.03, y + (c[1] - y) * 0.03
        n, red = dab(x, y, along[j, i] + rng.uniform(-0.25, 0.25), l, w, 90 + rng.uniform(-2, 2))
        if red < 1.13:
            fill.append(n)
        score[np.hypot(X - x, Y - y) < 7.2 * size] = -1
    T[name] = dict(dabs=dabs, fill=fill, light=T.get(name, {}).get('light', {}))
    print(name, len(dabs), 'leaves', len(fill), 'below')


def fit(path, name, T, k=0.85):
    D, t = BERRY[name], T[name]
    e = np.array(D['edge'])
    box = (*np.maximum(e.min(0) - 14, 0).astype(int), *(e.max(0) + 14).astype(int))
    A, B = load(PAINT, box), load(path, box)
    Y, X = np.mgrid[0:A.shape[0], 0:A.shape[1]] / Z + 0.25
    X, Y = X + box[0], Y + box[1]
    err, ball = [], np.exp(-np.hypot(*np.mgrid[-20:21, -20:21]) ** 2 / 72.0)
    calm = np.stack([conv(A[..., i], ball / ball.sum()) for i in range(3)], 2)
    A = np.clip(calm + CLEARER * (A - calm), 3, 252)

    def see(x0, y0, x1, y1, w):
        out = []
        s = float(np.clip(w * 0.20, 1.1, 2.6))
        for p in (0.24, 0.80):
            x, y = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
            j0, j1, i0, i1 = (int(np.clip(v, 0, n)) for v, n in (((y - box[1] - 3 * s) * Z, A.shape[0]), ((y - box[1] + 3 * s) * Z + 1, A.shape[0]), ((x - box[0] - 3 * s) * Z, A.shape[1]), ((x - box[0] + 3 * s) * Z + 1, A.shape[1])))
            z = np.exp(-0.5 * ((X[j0:j1, i0:i1] - x) ** 2 + (Y[j0:j1, i0:i1] - y) ** 2) / s ** 2)
            if z.sum() < 1:
                return None
            out.append([(v[j0:j1, i0:i1] * z[..., None]).sum((0, 1)) / z.sum() for v in (A, B)])
        return out

    deep = conv(inside(D['edge'], X, Y).astype(float), np.ones((17, 17)) / 289.0) > 0.97

    def better(l0, l1, h, m, tip=None):
        if tip is not None:                                                        # a tip at the rim of the bush lies over the ground behind it: it follows its stalk
            j, i = int((tip[1] - box[1]) * Z), int((tip[0] - box[0]) * Z)
            if not (0 <= j < deep.shape[0] and 0 <= i < deep.shape[1] and deep[j, i]):
                m = [m[0], m[0]]
                l1, h = min(l1, l0 + 12), min(h, 72)
        l = []
        for v, (a, b) in zip((l0, l1), m):
            d = np.clip(100 * k * (a @ LUM - b @ LUM) / 255, -22, 22)
            l.append(round(float(np.clip(v + d, 1, 99)), 1))
            err.append(abs(a @ LUM - b @ LUM))
        a, b = m[0][0] + m[1][0], m[0][1] + m[1][1]
        return [*l, round(float(np.clip(h + np.clip(90 * k * (a[0] / a[1] - b[0] / b[1]), -20, 20), 1, 99)), 1)]
    for key in ('dabs', 'fill'):
        for n in t[key]:
            m = see(*n[:5])
            if m:
                n[6:9] = better(*n[6:9], m, n[2:4])
    li = t.setdefault('light', {})
    for key, rows, at in (('leaves', D['leaves'], 1), ('sprays', D['sprays'], 0)):
        for i, r in enumerate(rows):
            m = see(*r[at:at + 5])
            if m:
                li.setdefault(key, {})[str(i)] = better(*li.get(key, {}).get(str(i), r[-3:]), m)
    print(name, 'brightness off by %.1f of 255' % np.mean(err))


T = json.load(open(TABLE)) if os.path.exists(TABLE) else {}
what, *names = sys.argv[1:]
if what == 'fit':
    path, *names = names
for n in names:
    make(n, T) if what == 'make' else fit(path, n, T)
for t in T.values():
    coarse(t)
json.dump(T, open(TABLE, 'w'), separators=(',', ':'), sort_keys=True)
