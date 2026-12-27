"""Camp props after the painting. Run: python3 build_props.py <out folder> <tent|bench|boulder|logs|stones|can|daisies> ..."""
import sys, time, os, json
from PIL import Image, ImageDraw, ImageFilter
from clay import *
from foliage import *

OUT = sys.argv[1]
t0 = time.time()
A3 = lambda *a: np.array(a, F32)


def unit3(v):
    v = np.asarray(v, F32)
    return v / np.linalg.norm(v)


def mix(c, d, k):
    k = np.clip(k, 0, 1)[:, None]
    return c * (1 - k) + (hexc(d) if isinstance(d, str) else np.asarray(d)) * k


def brush(c, P, axis, seed, k=0.12):
    """Lively strokes of a brush along the wood: thin light and dark streaks, broken now and then."""
    s, w = np.full(3, 62.0), np.full(3, 118.0)
    s[axis], w[axis] = 4.0, 9.0
    n = fbm(P * s.astype(F32), 1.0, 2, seed + 40)
    m = noise(P * w.astype(F32), 1.0, seed + 41)
    return np.clip(c * (1 + k * n + 0.45 * k * m - 1.3 * k * step(0.30, 0.62, n))[:, None] ** A3(0.85, 1.05, 1.35), 0, 1)


def flat(P, h):
    return np.repeat(hexc(h)[None].astype(F32), len(P), 0)


def grain(P, base, dark, light, axis, seed=1, scale=1.0, amount=0.5):
    """Soft painted wood: long streaks along axis."""
    s = np.full(3, 26.0 * scale)
    s[axis] = 2.6 * scale
    n = fbm(P * s.astype(F32), 1.0, 3, seed)
    c = flat(P, base)
    c = mix(c, dark, amount * step(0.05, 0.55, n))
    return mix(c, light, amount * step(0.05, 0.60, -n))


def finish(name, parts, size=1024, reach=0.10, B=None, pal=None, extra=(), tint=(0.50, 0.36, 0.28), rough=0.85, strength=0.9, F=None, n=20):
    G = F or union(parts)
    shade(parts, G, reach=reach, n=n, steps=5, ground=0.0)
    nt, V = save_plant(os.path.join(OUT, name + '.glb'), name, B, pal, parts, wood_size=size, wood_tint=tint, wood_rough=rough, strength=strength, extra=extra)
    print(f'{time.time() - t0:5.1f}s {name} {nt} triangles, size', np.round(V.max(0) - V.min(0), 2), 'low', round(float(V[:, 1].min()), 3))


LEAF = palette([(0.0, '14300f', '1c4014', '275018'), (0.25, '2b5a18', '3a711e', '4f8626'), (0.50, '4a7f22', '66992b', '84ae33'), (0.72, '7da32e', 'a0ba38', 'bfce45'), (0.88, 'aabb3b', 'c8d04b', 'dfde62'), (1.0, 'cdd24e', 'e5e36a', 'f5f0a0')], seed=2)
MOSSY = palette([(0.0, '262a0b', '33380f', '454916'), (0.25, '444712', '5a5c1a', '76752a'), (0.50, '66661c', '7f7d26', '9c9838'), (0.72, '8f8b2c', 'aaa43a', 'c4bc50'), (0.88, 'aea43e', 'c8bb52', 'dccd70'), (1.0, 'c4b654', 'dccb6e', 'efe0a0')], seed=2)      # dry yellow-green tufts


# ---------------------------------------------------------------- leaves and cloth for the tent
STEMS = (((0.0, '2c1c0e'), (0.5, '74502a'), (1.0, 'ae8450')), ((0.0, '2a2408'), (0.5, '5e5012'), (1.0, '96842a')), ((0.0, '6a4a18'), (0.5, 'b48c40'), (1.0, 'ecc878')), ((0.0, '4a5010'), (0.5, '949c2c'), (1.0, 'd2d468')))      # the vine: brown, dark olive, light khaki, young green
CELL = 102                                                                         # the picture of traced leaves: a cell for each leaf, ten in a row (five in a small picture), and the colours of the stems in the lowest strip


BLOOM = palette([(0.0, 'e9c9a0', 'f7ece0', 'fffaf2'), (0.42, 'e9c9a0', 'f7ece0', 'fffaf2'), (0.52, 'be4e50', 'ea8b86', 'f8bcbc'), (0.80, 'be4e50', 'ea8b86', 'f8bcbc'), (0.90, 'c98a24', 'e8b440', 'f2ca62'), (1.0, 'c98a24', 'e8b440', 'f2ca62')], seed=5, streak=0.0)


def crest(x, at, h):
    """Folds: heights h at the places at, with a soft round between them."""
    at, h = np.asarray(at, float), np.asarray(h, float)
    i = np.clip(np.searchsorted(at, x, 'right') - 1, 0, len(at) - 2)
    return h[i] + (h[i + 1] - h[i]) * step(0, 1, (x - at[i]) / (at[i + 1] - at[i]))


def strokes(q, lines):
    """Soft brush strokes on the points q: every line is a row of (x, y, half width, strength), and the strokes add up."""
    out = np.zeros(len(q))
    for k in lines:
        k = np.asarray(k, float)
        best, val = np.full(len(q), np.inf), np.zeros(len(q))
        for a, b in zip(k[:-1], k[1:]):
            d = b[:2] - a[:2]
            s = np.clip((q - a[:2]) @ d / (d @ d), 0, 1)
            w = a[2] + (b[2] - a[2]) * s
            r = np.linalg.norm(q - a[:2] - s[:, None] * d, axis=1) / w
            m = r < best
            best[m], val[m] = r[m], (a[3] + (b[3] - a[3]) * s)[m]
        out += val * np.exp(-best ** 2)
    return out


def chart(rows, u, v):
    """Tones read from the painted cloth in a grid over the model's cloth (0 to 9 and a to z stand for -1.6 to 1.0), smooth between the places."""
    g = np.pad(np.array([[int(c, 36) for c in r] for r in rows]) * 2.6 / 35 - 1.6, 2, mode='edge')
    x, y = np.clip(u, 0, 1) * (g.shape[1] - 4) + 1.5, np.clip(v, 0, 1) * (g.shape[0] - 4) + 1.5
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    f = lambda s: (0.5 * (-s + 2 * s ** 2 - s ** 3), 0.5 * (2 - 5 * s ** 2 + 3 * s ** 3), 0.5 * (s + 4 * s ** 2 - 3 * s ** 3), 0.5 * (s ** 3 - s ** 2))
    a, b = f(x - i), f(y - j)
    return sum(a[k] * b[l] * g[np.clip(j + l - 1, 0, g.shape[0] - 1), np.clip(i + k - 1, 0, g.shape[1] - 1)] for k in range(4) for l in range(4))


def path(v, q):
    """The point at the share v (0 to 1) of the way along the line q."""
    q = np.asarray(q, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(q[1:] - q[:-1], axis=1))])
    return np.stack([np.interp(v, s / s[-1], q[:, k]) for k in range(q.shape[1])], -1)


def patch(top, low, left, right):
    """The surface between four lines, u across from left to right, v down from top to low."""
    top, low, left, right = (np.asarray(k, float) for k in (top, low, left, right))

    def f(u, v):
        U, W = u[:, None], v[:, None]
        flat_ = (top[0] * (1 - U) + top[-1] * U) * (1 - W) + (low[0] * (1 - U) + low[-1] * U) * W
        return path(u, top) * (1 - W) + path(u, low) * W + path(v, left) * (1 - U) + path(v, right) * U - flat_
    return f


def drape(fn, nu, nv, thick, middle, box, lining, up=(0, 0, 0), low=(0, 0, 0), below=(-1, 0, 0), soft=0.0):
    """A cloth: fn(u, v) gives its points. The outside (away from middle) lies in the part box of the picture, the inside is dark (part lining).
    up is added to the stored normals of the outside, which turn towards the sky and the sun: the soft light that thin cloth lets through. low is added only further down (below: from which v to which it sets in, and how much later at u = 1).
    soft: how much of the folds is taken out of the stored normals."""
    def side(a, b, s):
        u, v = (k.ravel() for k in np.meshgrid(np.linspace(0, 1, a + 1), np.linspace(0, 1, b + 1), indexing='ij'))
        e = 2e-3
        P = fn(u, v)
        n = np.cross(fn(np.clip(u + e, 0, 1), v) - fn(np.clip(u - e, 0, 1), v), fn(u, np.clip(v + e, 0, 1)) - fn(u, np.clip(v - e, 0, 1)))
        l = np.linalg.norm(n, axis=1, keepdims=True)
        n = np.where(l > 1e-9, n / np.maximum(l, 1e-12), 0)
        n[l[:, 0] <= 1e-9] = n[l[:, 0] > 1e-9].mean(0)
        if ((P - middle) * n).sum() < 0:
            n = -n
        i = np.arange(len(P)).reshape(a + 1, b + 1)
        T = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:]], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)])
        if (np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]) * n[T[:, 0]]).sum() * s < 0:
            T = T[:, ::-1]
        return P + n * s * thick / 2, n * s, T, u, v, i, P, n
    V, N, T, u, v, i, P, n = side(nu, nv, 1)
    W, M, Q, a, b = side(nu, max(nv // 2, 1), -1)[:5]
    place = lambda k, u, v: np.stack([k[0] + (k[2] - k[0]) * u, k[1] + (k[3] - k[1]) * v], 1)
    rim = np.concatenate([i[:, 0], i[-1, 1:], i[::-1, -1][1:], i[0, ::-1][1:]])
    o = np.concatenate([P[rim] + n[rim] * thick / 2, P[rim] - n[rim] * thick / 2])
    k = len(rim)
    j = np.arange(k - 1)
    R = np.concatenate([np.stack([j, j + 1, j + 1 + k], 1), np.stack([j, j + 1 + k, j + k], 1)])
    out = np.cross(P[rim[1:]] - P[rim[:-1]], n[rim[:-1]])
    out = np.concatenate([out, out[-1:]])
    out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)
    if (out * (P[rim] - P.mean(0))).sum() < 0:
        out = -out
    if (np.cross(o[R[:, 1]] - o[R[:, 0]], o[R[:, 2]] - o[R[:, 0]]) * np.concatenate([out, out])[R[:, 0]]).sum() < 0:
        R = R[:, ::-1]
    uv = place(box, u, v)
    V, N, UV = np.concatenate([V, W, o]), np.concatenate([N, M, out, out]), np.concatenate([uv, place(lining, a, b), uv[rim], uv[rim]])
    N[:len(uv)] = N[:len(uv)] * (1 - soft) + N[:len(uv)].mean(0) * soft + np.asarray(up, float) + np.asarray(low, float) * step(below[0], below[1], v - below[2] * u)[:, None]
    return V, N / np.linalg.norm(N, axis=1, keepdims=True), np.concatenate([T, Q + len(uv), R + len(uv) + len(W)]), UV


def shades(ramp, t):
    """Colours between the rows (tone, colour) of a ramp, mixed in linear light."""
    at, col = np.array([k[0] for k in ramp]), srgb_to_linear(np.array([hexc(k[1]) for k in ramp]))
    return linear_to_srgb(np.stack([np.interp(t, at, col[:, k]) for k in range(3)], -1))


def closed(q, n):
    """A smooth closed line through the points q, as n points at even steps."""
    q = np.asarray(q, float)
    t = np.linspace(0, len(q), 24 * len(q), endpoint=False)
    i, f = t.astype(int), (t % 1)[:, None]
    a, b, c, d = (q[(i + k) % len(q)] for k in (-1, 0, 1, 2))
    p = 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
    p = np.concatenate([p, p[:1]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(p[1:] - p[:-1], axis=1))])
    return np.stack([np.interp(np.arange(n) * s[-1] / n, s, p[:, k]) for k in (0, 1)], 1)


class Leaf:
    """The plan of one leaf of the vine in pixels of the painting: outline, stalk end and tip. Along runs from the stalk (0) to the tip (1), across from -1 to 1 with the middle rib at 0."""

    def __init__(self, k):
        self.__dict__.update({n: k.get(n) for n in ('name', 'at', 'd', 'rise', 'lean', 'light')})
        self.base, self.tip = np.array(k['base'], float), np.array(k['tip'], float)
        e = self.tip - self.base
        self.e = e / np.linalg.norm(e)
        self.f = np.array([-self.e[1], self.e[0]])
        q = closed(k['line'], 72)
        self.c, self.lo, self.hi = q.mean(0), q.min(0), q.max(0)
        a, b = (q - self.c) @ self.e, (q - self.c) @ self.f
        self.a0, self.b0 = a.min(), b.min()
        self.long, self.wide = a.max() - a.min(), b.max() - b.min()
        self.t = np.linspace(0, 1, 41)
        A, B = np.append(a, a[0]), np.append(b, b[0])
        low, high = np.zeros(41), np.zeros(41)
        for i, x in enumerate(self.a0 + self.long * np.clip(self.t, 0.004, 0.996)):
            m = (A[:-1] - x) * (A[1:] - x) <= 0
            s = (A[1:] - A[:-1])[m]
            y = B[:-1][m] + (B[1:] - B[:-1])[m] * np.clip((x - A[:-1][m]) / np.where(np.abs(s) < 1e-9, 1e-9, s), 0, 1)
            low[i], high[i] = y.min(), y.max()
        rib = 0.8 * lerp((self.base - self.c) @ self.f, (self.tip - self.c) @ self.f, self.t) + 0.1 * (low + high)
        self.low, self.high, self.rib = low, high, np.clip(rib, low + 0.25 * (high - low), high - 0.25 * (high - low))
        self.net = max(2, int(self.long / 8) + 1), max(2, int(self.wide / 8) + 1)            # places along and across at which the light of the leaf is given: 8 pixels or more apart

    def at_(self, t, c):
        """The pixel at the share t of the way along and c across."""
        l, m, h = (np.interp(t, self.t, k) for k in (self.low, self.rib, self.high))
        return self.c + (self.a0 + self.long * t)[:, None] * self.e + (m + np.where(c < 0, c * (m - l), c * (h - m)))[:, None] * self.f

    def of(self, q):
        """Along, across and the distance to the rim (inside positive) for the pixels q."""
        a, b = (q - self.c) @ self.e, (q - self.c) @ self.f
        t = (a - self.a0) / self.long
        l, m, h = (np.interp(t, self.t, k) for k in (self.low, self.rib, self.high))
        return t, np.where(b < m, (b - m) / np.maximum(m - l, 1e-6), (b - m) / np.maximum(h - m, 1e-6)), np.minimum(np.minimum(b - l, h - b) * 0.9, np.minimum(t, 1 - t) * self.long * 0.9)

    def cell(self, q):
        """The place of the pixels q in the cell of this leaf, 0 to 1 with a border around it."""
        return np.stack([0.08 + 0.84 * ((q - self.c) @ self.f - self.b0) / self.wide, 0.08 + 0.84 * ((q - self.c) @ self.e - self.a0) / self.long], 1)

    def back(self, x, y):
        """The pixel of the painting that belongs to a place of the cell."""
        return self.c + (self.a0 + self.long * (y - 0.08) / 0.84)[:, None] * self.e + (self.b0 + self.wide * (x - 0.08) / 0.84)[:, None] * self.f

    def shine(self, y, x):
        """The light of the leaf between the places of its net, soft (y along, x across, 0 to 1)."""
        n, m = self.net
        g = np.array([hexc(self.light[i:i + 6]) for i in range(0, len(self.light), 6)]).reshape(n, m, 3) if self.light else np.tile(hexc('6a6a10'), (n, m, 1))

        def way(v, n):
            p = np.clip(v, 0, 1) * (n - 1)
            i = np.clip(np.floor(p).astype(int), 0, n - 2)
            return i, (0.5 * (p - i) + 0.5 * step(0, 1, p - i))[:, None]
        (i, a), (j, b) = way(y, n), way(x, m)
        g = srgb_to_linear(g)
        return (g[i, j] * (1 - b) + g[i, j + 1] * b) * (1 - a) + (g[i + 1, j] * (1 - b) + g[i + 1, j + 1] * b) * a


def field(j, key, x, y):
    """The same as glow for a table that brings its own grid: j[key] = dict(grid, v)."""
    k = j.get(key)
    return glow({'grid': k['grid'], 'v': k['v']}, 'v', x, y) if k else np.ones((np.size(x), 3))


def extra_leaf(name, at, base, tip, wide, d, rise, lean, one, two):
    """One more leaf for the vine: a plump egg from the stalk end to the tip (pixels of the painting), wide pixels across, its colour at the stalk and at the tip."""
    a, b = np.array(base, float), np.array(tip, float)
    e, f = b - a, np.array([a[1] - b[1], b[0] - a[0]]) / np.hypot(*(b - a))
    row = [(0.02, 0.10), (0.16, 0.36), (0.38, 0.50), (0.62, 0.47), (0.84, 0.30), (0.98, 0.08)]
    k = dict(name=name, at=at, d=d, rise=rise, lean=lean, base=list(base), tip=list(tip), line=[list(a + e * s + f * w * wide) for s, w in row] + [list(a + e * s - f * w * wide) for s, w in row[::-1]])
    n, m = Leaf(k).net
    k['light'] = ''.join('%02x%02x%02x' % tuple(int(round(v)) for v in 255 * (hexc(one) + (hexc(two) - hexc(one)) * i / (n - 1))) for i in range(n) for _ in range(m))
    return k


def traced(name):
    """What was read from the painting for a model: a file beside this script."""
    return json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), name)))


def ivy_picture(leaves, size=1024):
    """The ivy: a cell for each leaf with its own light, a darker rim, the fold of the middle rib and hints of the side ribs, and the colours of the stems in the lowest strip."""
    assert -(-len(leaves) // (size // CELL)) * CELL <= int(0.91 * size), 'too many leaves: their cells would reach into the strip of the stems'
    pic = np.zeros((size, size, 3))
    y, x = (k.ravel() for k in np.meshgrid((np.arange(CELL) + 0.5) / CELL, (np.arange(CELL) + 0.5) / CELL, indexing='ij'))
    for i, L in enumerate(leaves):
        t, c, rim = L.of(L.back(x, y))
        edge = 0.5 + 0.085 * min(L.long, L.wide)
        k = -0.20 * step(1.9 * edge, 0.2 * edge, rim) - 0.07 * np.exp(-((c - 0.02) / 0.10) ** 2) * step(1.02, 0.70, t) + 0.06 * np.exp(-((c + 0.22) / 0.16) ** 2) * step(1.0, 0.6, t)
        k -= 0.03 * np.exp(-((((t - 0.45 * np.abs(c)) * 4.5) % 1.0 - 0.5) / 0.17) ** 2) * step(0.06, 0.25, np.abs(c)) * step(0.98, 0.65, np.abs(c))
        k += 0.06 * noise(np.stack([x * 6, y * 6, np.full(len(x), 3.0 * i)], 1), 1.0, 41)
        col = L.shine((y - 0.08) / 0.84, (x - 0.08) / 0.84) * np.clip(1 + k[:, None] * [1.0, 0.95, 1.25], 0.2, 1.4)
        r, s = divmod(i, size // CELL)
        pic[r * CELL:r * CELL + CELL, s * CELL:s * CELL + CELL] = linear_to_srgb(np.clip(col, 0, 1)).reshape(CELL, CELL, 3)
    for j, ramp in enumerate(STEMS):
        pic[int(0.91 * size):, size // 4 * j:size // 4 * (j + 1)] = shades(ramp, np.linspace(0, 1, size // 4))
    return np.clip(pic, 0, 1)


def ivy_leaf(L, seed, dome=0.24, crease=0.05, bend=0.10, wave=0.05):
    """The leaf of the plan L as a soft cushion with a fold: two round halves with a valley along the middle rib, the rim turned down, the tip bent.
    Pixels of the painting, the height over them (in pixels), triangles, places in the cell."""
    n, m = (9, 9) if L.long > 13 else (6, 7)
    t = 0.5 - 0.5 * np.cos(np.pi * np.linspace(0.13, 0.87, n))
    c = np.array([-1, -0.84, -0.50, -0.17, 0, 0.17, 0.50, 0.84, 1]) if m == 9 else np.array([-1, -0.76, -0.24, 0, 0.24, 0.76, 1])
    t, c = (np.append(k.ravel(), e) for k, e in zip(np.meshgrid(t, c, indexing='ij'), ([0, 1], [0, 0])))
    q = L.at_(t, c)
    w, a = L.wide, np.abs(c)
    body = np.maximum(1 - np.abs(2 * t - 1) ** 3, 0) ** 0.6
    h = w * body * (dome * (1 - a ** 2.4) - crease * np.exp(-(c / 0.20) ** 2) - 0.07 * (a > 0.95)) - bend * L.long * t ** 2 + wave * w * a ** 2 * np.sin(5.0 * t + 2.6 * (c > 0) + seed)
    i = np.arange(n * m).reshape(n, m)
    T = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:]], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3),
                        np.stack([np.full(m - 1, n * m), i[0, :-1], i[0, 1:]], 1), np.stack([np.full(m - 1, n * m + 1), i[-1, 1:], i[-1, :-1]], 1)])
    return q, h, T, L.cell(q)


def lay_leaf(B, S, L, i, p3, q3, want, near=None, place=None, size=1.0, wide=1024):
    """Leaf i of the plan L: its stalk end at p3, its tip at q3, facing want. In the painting's view (S) it has exactly the traced outline; near gives the place on a line of sight behind which it may not lie.
    place: a leaf that the painting does not show, laid out from p3 to q3 with the outline of L."""
    t, v = q3 - p3, S.to(p3)
    if place is None:                                                                # never edge on
        a = t @ v
        t = t - a * v
        t += np.clip(a, -0.5 * np.linalg.norm(t), 0.5 * np.linalg.norm(t)) * v
        want = np.asarray(want, float) / np.linalg.norm(want) + 0.5 * v
    t = t / np.linalg.norm(t)
    n = np.asarray(want, float) - t * (want @ t)
    n /= np.linalg.norm(n)
    q, h, T, uv = ivy_leaf(L, i * 1.7, dome=0.24 + 0.04 * np.sin(i * 2.3), crease=0.05 + 0.03 * np.sin(i * 1.1), bend=0.10 + 0.05 * np.sin(i * 3.1))
    if place is None:
        P = S.on(q, p3, n)
        k = np.linalg.norm(S.on(L.base + [1.0, 0], p3, n) - S.on(L.base, p3, n))
    else:
        k = np.linalg.norm(q3 - p3) / L.long
        P = p3 + ((q - L.base) @ L.e * k)[:, None] * t + ((q - L.base) @ L.f * k * size)[:, None] * np.cross(t, n)
    P = P + n * (h * k)[:, None]
    if near is not None:
        K = near(q)
        deep = (np.linalg.norm(P - S.eye, axis=1) - np.linalg.norm(K - S.eye, axis=1)).max()
        if deep > 0.015 and place is None:                                           # partly behind the cloth or a pole: the whole leaf comes forward until it rests on it, so that it is not torn between two depths
            P = S.eye + (P - S.eye) * (1 - (deep - 0.004) / np.linalg.norm(P - S.eye, axis=1))[:, None]
        m = np.linalg.norm(K - S.eye, axis=1) < np.linalg.norm(P - S.eye, axis=1)
        P[m] = K[m] + n * (0.25 * h * k)[m, None]
    f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    s = np.sign((f @ n).sum())
    g = np.zeros_like(P)
    for j in range(3):
        np.add.at(g, T[:, j], f * s)
    g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12)
    o = P - (p3 + q3) / 2 + n * 0.05
    N = 0.62 * g + 0.26 * n + 0.12 * o / np.linalg.norm(o, axis=1, keepdims=True)
    r, c = divmod(i, wide // CELL)
    B.add(P, N / np.linalg.norm(N, axis=1, keepdims=True), T if s > 0 else T[:, ::-1], np.stack([(c + uv[:, 0]) * CELL / wide, (r + uv[:, 1]) * CELL / wide], 1))
    return P[np.argmin(np.linalg.norm(q - L.base, axis=1))]                          # where its stalk begins


def stalk(B, pts, r, tone, sides=5, kind=0):
    """A thin vine along the points pts, in one of the colours of STEMS."""
    p = np.asarray(pts, float)
    d = np.gradient(p, axis=0)
    F = [frame(k, (0.3, 0.2, 1.0)) for k in d]
    a = np.arange(sides) * 2 * np.pi / sides
    N = np.concatenate([np.cos(a)[:, None] * f[:, 0] + np.sin(a)[:, None] * f[:, 2] for f in F])
    r = np.repeat(np.broadcast_to(r, len(p)), sides)
    V = np.repeat(p, sides, 0) + N * r[:, None]
    i = np.arange(len(p) * sides).reshape(-1, sides)
    j = np.roll(i, -1, 1)
    T = np.concatenate([np.stack([i[:-1], j[:-1], j[1:]], -1).reshape(-1, 3), np.stack([i[:-1], j[1:], i[1:]], -1).reshape(-1, 3)])
    if (np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) * N[T[:, 0]]).sum() < 0:
        T = T[:, ::-1]
    B.add(V, N, T, np.stack([(kind + np.clip(tone + 0.15 * N[:, 1], 0.03, 0.97)) / 4, np.full(len(V), 0.955)], 1))


UP = np.array([-0.9, 1.3, 0.0])                                                    # see drape


# ---------------------------------------------------------------- tent
# The tent is traced: its lines are read from the painting (pixels of 2048 x 1270) and carried into the model along the lines of sight of
# the scene camera, for the place where it stands in the clearing. What the painting does not show is built to match.
class Sight:
    """The scene camera in the model's own metres: lines of sight through the pixels of the painting."""

    def __init__(self, cam=(0.68229, 11.11135, 12.91062), pitch=38.0, fov=22.0, at=(-1.7395, 0.0, -1.6482), yaw=-29.0, scale=0.98, lean=6.0, size=(2048, 1270)):
        self.M = rot(-lean) @ rot(0, yaw) * scale                                    # model to world
        back = np.linalg.inv(self.M)
        self.eye = back @ (np.array(cam) - np.array(at))
        self.turn = (back @ rot(-pitch)).T
        self.mid, self.f = np.array(size) / 2, size[1] / 2 / np.tan(np.radians(fov / 2))

    def on(self, q, p, n):
        """Where the lines of sight through the pixels q meet the plane through p with the normal n."""
        q = np.asarray(q, float)
        d = np.stack([(q[..., 0] - self.mid[0]) / self.f, (self.mid[1] - q[..., 1]) / self.f, np.full(q.shape[:-1], -1.0)], -1) @ self.turn
        n = np.asarray(n, float)
        return self.eye + d * (((np.asarray(p, float) - self.eye) @ n) / (d @ n))[..., None]

    def see(self, P):
        """The pixels of the painting at which the points P are seen."""
        w = (np.asarray(P, float) - self.eye) @ np.linalg.inv(self.turn)
        return np.stack([self.mid[0] - self.f * w[:, 0] / w[:, 2], self.mid[1] + self.f * w[:, 1] / w[:, 2]], 1)

    def ground(self, q, h=0.0):
        """The point h metres above the ground of the clearing."""
        n = self.M[1]
        return self.on(q, n * h / (n @ n), n)

    def line(self, q, a, b):
        """A line from a to b that is seen at the pixels q: it lies in the plane through a and b that faces the viewer."""
        t, m = b - a, (a + b) / 2 - self.eye
        return self.on(q, a, m - t * (m @ t) / (t @ t))

    def to(self, p):
        """From p towards the viewer."""
        d = self.eye - np.asarray(p, float)
        return d / np.linalg.norm(d)


def even(q, keep=0.25):
    """A calmer line through the pixels q: mostly a soft cubic curve, with a part of the traced bends. The ends stay."""
    q = np.asarray(q, float)
    t = np.concatenate([[0], np.cumsum(np.linalg.norm(q[1:] - q[:-1], axis=1))])
    t /= t[-1]
    f = np.stack([np.polyval(np.polyfit(t, q[:, k], 3), t) for k in (0, 1)], 1)
    f += (q[0] - f[0]) * (1 - t)[:, None] + (q[-1] - f[-1]) * t[:, None]
    return f * (1 - keep) + q * keep


class Stick:
    """A rough branch along the points pts: soft bark, cut ends, knots (share of the length, turn in degrees, size), stubs of twigs (share, direction, length, radius).
    cloth: the direction in which the canvas touches it (dark there, lighter on the open side). along: rows of (share of the length, how much light), the soft patches of shade on it."""

    def __init__(self, pts, radii, seed, tone, knots=(), stubs=(), cloth=None, along=((0, 1), (1, 1)), blunt=0.80, eye=None, light=None):
        self.p, self.r, self.seed, self.tone = np.asarray(pts, float), np.asarray(radii, float), seed, tone
        self.cloth, self.along, self.blunt, self.eye = cloth, np.array(along, float), blunt, eye
        self.light = None if not light else 2.0 ** ((np.frombuffer(bytes.fromhex(light), np.uint8).reshape(-1, 3).astype(float) - 128) / 48)      # measured: a factor for every 10 pixels along the pole, on the side that the painting shows
        d = self.p[1:] - self.p[:-1]
        self.len = np.linalg.norm(d, axis=1)
        self.dir = d / self.len[:, None]
        self.run = np.concatenate([[0], np.cumsum(self.len)])
        self.A = frame(self.p[-1] - self.p[0], (0.2, 0.1, 1.0))
        self.long = np.concatenate([[self.p[0] - self.dir[0] * self.r[0]], self.p, [self.p[-1] + self.dir[-1] * self.r[-1]]])
        self.lr = np.concatenate([[self.r[0]], self.r, [self.r[-1]]])
        self.knots = [(self.at(t, a), s) for t, a, s in knots]
        self.stubs = [(path(t, self.p), np.asarray(e, float) / np.linalg.norm(e), l, r) for t, e, l, r in stubs]

    def at(self, t, a, more=0.0):
        """A place on the bark: share of the length, turn around the axis in degrees."""
        a = np.radians(a)
        return path(t, self.p) + (np.cos(a) * self.A[:, 0] + np.sin(a) * self.A[:, 2]) * (np.interp(t, self.run / self.run[-1], self.r) + more)

    def local(self, P):
        """Along the branch in metres, turn around it, distance from the axis."""
        best, s, o = np.full(len(P), np.inf), np.zeros(len(P)), np.zeros((len(P), 3))
        for k, (a, l, d) in enumerate(zip(self.p[:-1], self.len, self.dir)):
            q = P - a
            t = np.clip(q @ d, 0 if k else -1, l if k < len(self.len) - 1 else l + 1)
            w = q - t[:, None] * d
            m = (w * w).sum(1) < best
            best[m], s[m], o[m] = (w[m] * w[m]).sum(1), self.run[k] + t[m], w[m]
        return s, np.arctan2(o @ self.A[:, 2], o @ self.A[:, 0]), np.sqrt(best)

    @staticmethod
    def bark(s, a, f, g):
        return np.stack([np.cos(a) * f, s * g, np.sin(a) * f], 1).astype(F32)

    def f(self, P):
        d = tube(P, self.long, self.lr, 0.014)
        near = np.abs(d) < 0.03
        if near.any():
            s, a, r = self.local(P[near])
            d = d.copy()
            d[near] += 0.0010 * noise(self.bark(s, a, 1.3, 9.0), 1.0, self.seed) + 0.0008 * noise(self.bark(s, a, 2.6, 14.0), 1.0, self.seed + 1)
        for c, k in self.knots:
            d = smin(d, ellipsoid(P, c, (k, k * 1.25, k)), 0.5 * k)
        for c, e, l, r in self.stubs:
            d = smin(d, smax(cone(P, c, c + e * (l + r), r * 1.15, r), (P - (c + e * l).astype(F32)) @ e.astype(F32), 0.006), 0.016)
        for c, e, r in ((self.p[0], -self.dir[0], self.r[0]), (self.p[-1], self.dir[-1], self.r[-1])):
            d = smax(d, (P - c.astype(F32)) @ e.astype(F32), self.blunt * r)
        return d.astype(F32)

    def paint(self, P, N):
        s, a, r = self.local(P)
        base, dark, light = self.tone
        c = flat(P, base)
        c = mix(c, light, 0.34 * step(-0.05, 0.60, fbm(self.bark(s, a, 0.9, 5.0), 1.0, 2, self.seed + 3)))
        c = mix(c, dark, 0.38 * step(0.0, 0.60, fbm(self.bark(s, a, 1.4, 4.0), 1.0, 2, self.seed + 5)))
        c = mix(c, dark, 0.30 * step(0.10, 0.62, fbm(self.bark(s, a, 4.2, 5.5), 1.0, 2, self.seed + 7)))         # long streaks of the bark
        c = mix(c, light, 0.16 * step(0.18, 0.65, fbm(self.bark(s, a, 4.8, 6.5), 1.0, 2, self.seed + 9)))
        for k, sz in self.knots:
            q = np.linalg.norm((P - k) * [1, 0.72, 1], axis=1) / sz
            c = mix(c, dark, 0.75 * step(1.75, 1.15, q) * step(0.55, 0.95, q))
            c = mix(c, light, 0.45 * step(0.80, 0.35, q))
        if self.cloth is not None:
            e = self.cloth - self.A[:, 1] * (self.cloth @ self.A[:, 1])
            k = N @ (e / np.linalg.norm(e))
            c = mix(mix(c, light, 0.35 * step(0.0, 0.9, -k)), mix(mix(c, dark, np.full(len(P), 0.80)), '4a1c10', np.full(len(P), 0.18)), 0.90 * step(-0.10, 0.70, k))
        for o in (self.p[0], self.p[-1]):                                                                 # the upper ends are bright
            if o[1] > 0.9:
                c = mix(c, 'f8b478', 0.70 * step(0.075, 0.015, np.linalg.norm(P - o, axis=1)) * step(-0.5, 0.5, N[:, 1]))
        c = c * (np.interp(s / self.run[-1], self.along[:, 0], self.along[:, 1])[:, None] ** A3(0.42, 0.46, 0.50))
        ends = [(self.p[0], -self.dir[0], self.r[0]), (self.p[-1], self.dir[-1], self.r[-1])] + [(o + e * l, e, w) for o, e, l, w in self.stubs]
        for o, e, w in ends:                                                                              # cut ends: light wood with a ring
            q = P - o
            h = q @ e
            y = np.linalg.norm(q - h[:, None] * e, axis=1) / w
            m = step(0.45, 0.80, N @ e) * step(-0.9 * w, -0.45 * w, h) * (y < 1.4)
            wood = mix(mix(flat(P, 'b87850' if o[1] < 0.06 else 'ffcc98' if w > 0.02 else 'dea070'), 'e0a068', 0.40 * step(0.20, 0.06, np.abs(y - 0.45))), 'ffd8a4', 0.6 * step(0.75, 0.95, y))
            c = c * (1 - m[:, None]) + wood * m[:, None]
        if self.light is not None:
            v = self.eye - P
            k = step(-0.35, 0.15, (N * v).sum(1) / np.linalg.norm(v, axis=1))[:, None]
            at = np.linspace(0, 1, len(self.light))
            c = srgb_to_linear(np.clip(c, 0, 1)) * (1 - k + k * np.stack([np.interp(s / self.run[-1], at, self.light[:, i]) for i in range(3)], 1))
            c = linear_to_srgb(c * np.minimum(1, 0.9 / np.maximum(c.max(1, keepdims=True), 1e-6)))
        return c

    def part(self, name, tris, texel=1.0, h=0.010):
        q = np.concatenate([self.p] + [np.array([c + e * (l + r)]) for c, e, l, r in self.stubs])
        m = self.r.max() + 0.035
        return Part(name, self.f, q.min(0) - m, q.max(0) + m, h, tris, self.paint, texel=texel)


def lashing(c, A, half, rows, r, seed):
    """Rope wound around a crossing: loops around the second column of A (across, up, through), half = half width and half depth, rows = (height, two tilts in degrees)."""
    loops = [((np.asarray(c, float) + np.asarray(A)[:, 1] * y).astype(F32), (np.asarray(A) @ rot(a, 0, b)).astype(F32)) for y, a, b in rows]

    def each(P):
        out = []
        for o, U in loops:
            q = (P - o) @ U
            k = np.maximum(np.hypot(q[:, 0] / half[0], q[:, 2] / half[1]), 1e-4)
            w = np.hypot(q[:, 0], q[:, 2]) * (1 - 1 / k)
            out.append((np.hypot(w, q[:, 1]) - r, np.arctan2(q[:, 2] / half[1], q[:, 0] / half[0]), np.arctan2(q[:, 1], w)))
        return out

    def f(P):
        d = None
        for e, _, _ in each(P):
            d = e if d is None else smin(d, e, 0.35 * r)
        return d.astype(F32)

    def paint(P, N):
        q = each(P)
        k = np.argmin(np.stack([e[0] for e in q]), 0)
        a, t = (np.stack([e[i] for e in q])[k, np.arange(len(P))] for i in (1, 2))
        twist = np.sin(a * 15 + t + k * 1.7)
        c = mix(flat(P, 'a87444'), 'd0a066', step(-0.2, 0.9, twist))
        c = mix(c, '64401f', 0.75 * step(0.55, 1.0, -twist))
        return mix(c, '70481f', 0.35 * step(0.0, 0.6, noise(P, 24.0, seed)))
    return f, paint


def tent():
    S = Sight()
    READ = traced('ivy_tent.json')
    seen_ = lambda name: dict(eye=S.eye, light=READ.get('poles', {}).get(name))
    w = lambda *a: np.array(a) / 181.0                                                # pixels of the painting to metres, at the tent
    # the frame: feet on the ground of the clearing, crossings on their lines of sight
    fl, fr, br, bl = S.ground((428.5, 590.5), 0.028), S.ground((655, 649.5), 0.040), S.ground((739.5, 605), 0.030), np.array([-0.78, 0.0, -0.45])
    apF, apB = S.on((534.5, 422), (0, 0, 0.28), (0, 0, 1)), S.on((582.5, 400), (0, 0, -0.20), (0, 0, 1))
    vF, vB = S.to(apF), S.to(apB)
    q_fr = [(517, 390), (526, 409), (534.5, 422), (546, 441), (554.5, 461), (565, 481), (577, 503), (590.5, 533), (603.5, 560), (614, 580), (627, 601), (640, 622), (658, 653.5)]
    q_fl = [(547, 390), (543, 400), (539.5, 411), (534.5, 422), (527.5, 441), (518.5, 460), (507.5, 480), (496, 500), (484.6, 520), (473, 540), (458.5, 561), (446, 575.5), (428.5, 590.5)]
    q_br = [(566, 378), (572, 388), (582.5, 400), (593, 411), (601, 421), (614, 440), (627, 458), (640, 474), (652, 489), (661.5, 501), (670, 511), (679, 521), (688, 531), (697, 542), (704, 551), (710, 560), (717.5, 570), (725, 580), (731, 590), (739.5, 605)]
    look = lambda x, y, z: np.array([x, y, z]) @ S.turn                                # a direction as the picture has it: right, up, towards the viewer
    FR = Stick(S.line(even(q_fr, 0.12), fr, apF - vF * 0.038), w(*np.interp(np.linspace(0, 1, 13), (0, 0.13, 0.4, 0.7, 0.9, 1), (7.4, 5.9, 6.2, 7.3, 7.6, 8.8))), 11, ('dc7a46', '7c3420', 'f6a26a'), knots=((0.70, 95, 0.020), (0.33, 110, 0.013), (0.935, 75, 0.021), (0.975, 130, 0.022), (0.985, 40, 0.018)), stubs=((0.80, look(-0.9, 0.35, 0.45), 0.072, 0.0135), (0.915, look(-0.15, 0.95, 0.5), 0.068, 0.0130)), cloth=unit3(br - fr) + 0.30 * look(0.6, -0.6, 0.5),
               along=((0, 1.1), (0.08, 0.85), (0.14, 0.7), (0.20, 1.0), (0.28, 1.6), (0.44, 1.65), (0.60, 1.55), (0.70, 1.45), (0.80, 1.4), (0.92, 1.1), (1.0, 0.55)), blunt=1.5, **seen_('FR'))
    FL = Stick(S.line(even(q_fl), fl, apF + vF * 0.032), w(*np.interp(np.linspace(0, 1, 13), (0, 0.12, 0.5, 0.88, 1), (6.2, 5.0, 4.9, 4.9, 7.4))), 12, ('ee9048', '8e4420', 'ffbc70'), knots=((0.91, 60, 0.013), (0.45, 100, 0.009)), stubs=((0.955, look(-0.35, 0.9, 0.3), 0.036, 0.011),), cloth=fr - fl, along=((0, 1), (0.17, 0.7), (0.27, 1), (0.70, 1), (0.80, 0.70), (0.90, 0.55), (1.0, 0.70)), blunt=1.2, **seen_('FL'))
    BR = Stick(S.line(even(q_br, 0.12), br, apB + vB * 0.026), w(*np.interp(np.linspace(0, 1, 20), (0, 0.15, 0.6, 0.78, 0.86, 1), (6.0, 4.3, 5.2, 7.2, 6.6, 6.6))), 13, ('d4865a', '743a24', 'f6a878'),
               knots=((0.36, 70, 0.012), (0.80, 60, 0.016)), stubs=((0.545, look(0.95, 0.10, 0.25), 0.092, 0.0230), (0.655, look(0.35, 0.85, 0.35), 0.056, 0.011)), cloth=fr - br, along=((0, 1), (0.05, 0.95), (0.14, 0.75), (0.22, 1.0), (0.30, 0.66), (0.40, 0.75), (0.50, 0.62), (0.60, 0.58), (0.72, 0.70), (0.80, 1.25), (0.90, 0.8), (1.0, 0.40)), blunt=1.2, **seen_('BR'))
    cB = apB - vB * 0.030
    BL = Stick([S.on((590.5, 381), cB, vB), cB, (cB + bl) / 2 + [-0.02, 0.015, -0.01], bl], w(6.2, 5.4, 5.6, 6.2), 14, ('b0643a', '64341e', 'd2864e'), knots=((0.55, 200, 0.018),))
    q_ri = [(514.5, 429), (525, 424), (538, 418), (550, 415), (560, 411.5), (570, 407), (582, 401.5)]
    RI = Stick(S.line(even(q_ri), S.on(q_ri[0], (0, 0, 0.465), (0, 0, 1)), S.on(q_ri[-1], (0, 0, -0.275), (0, 0, 1))), w(6.0, 6.0, 5.8, 5.8, 5.9, 5.8, 5.6), 15, ('d88848', '8a4a24', 'f6b06a'), knots=((0.60, 90, 0.014),), cloth=np.array([0.2, -1.0, -0.2]), **seen_('RI'))
    nS = np.cross(apF - fr, br - fr)
    nS = nS / np.linalg.norm(nS) * np.sign(nS[0])                                    # out of the right side
    q_ra = [(736.5, 551.5), (722, 555.5), (708, 560.5), (695, 565), (680, 572.5), (660, 584.5), (640, 596.5), (629, 603)]
    RA = Stick(S.line(even(q_ra), S.on(q_ra[0], br - nS * 0.072, nS), S.on(q_ra[-1], fr - nS * 0.082, nS)), w(6.6, 6.4, 6.2, 5.9, 5.6, 5.4, 5.2, 5.0), 16, ('b86c40', '743a22', 'de9058'), knots=((0.18, 30, 0.018),), along=((0, 1), (0.24, 0.85), (0.36, 0.34), (1, 0.24)), blunt=1.7, **seen_('RA'))
    parts = [FR.part('front_right', 1700), FL.part('front_left', 1400), BR.part('back_right', 1600), BL.part('back_left', 800), RI.part('ridge', 700), RA.part('rail', 600)]
    x = np.cross((0, 1, 0), vF)
    AF = np.stack([x / np.linalg.norm(x), (0, 1, 0), np.cross(x / np.linalg.norm(x), (0, 1, 0))], 1)
    for nm, c, half, rows, r, tris in (('rope_front', apF + [0, -0.022, 0], (0.058, 0.076), ((-0.026, 6, -10), (-0.005, -5, 6), (0.016, 4, -4)), 0.0112, 700),
                                       ('rope_back', apB, (0.044, 0.060), ((-0.012, 6, -12), (0.008, -5, 8)), 0.0100, 380)):
        f, p = lashing(c, AF, half, rows, r, 21)
        parts.append(Part(nm, f, c - 0.13, c + 0.13, 0.007, tris, p, texel=1.0))
    # inside: a soft floor that rises towards the back and runs out at the doorway
    line = (fr - fl) / np.linalg.norm(fr - fl)
    ahead = np.array([-line[2], 0, line[0]])                                         # how far a point lies in front of the line between the front feet
    ahead = ahead * np.sign(ahead[2])

    def out_of(a, b, c, side, deep):
        """The plane through three points, moved in by deep metres: a place on it and its normal towards side."""
        n = np.cross(b - a, c - a)
        n = n / np.linalg.norm(n) * np.sign(n @ side)
        return (a - n * deep).astype(F32), n.astype(F32)
    nF = np.cross(S.ground((556, 631), 0.01) - fl, apF - fl)
    nF = nF / np.linalg.norm(nF) * np.sign(nF[2])                                    # out of the front flap
    walls = [out_of(fl, bl, apF, A3(-1, 0, 0), 0.050), out_of(bl, br, apB, A3(0, 0, -1), 0.035), out_of(fr, br, apF, nS, 0.21), out_of(S.ground((447, 585)), S.ground((508, 612.5)), apF, nF, 0.050)]

    def floor(P):
        z = (P - fr) @ ahead
        d = (P[:, 1] - 0.012 - 0.175 * step(-0.04, -0.60, z) + 0.045 * step(-0.22, -0.03, z + 0.05 * noise(P * A3(1, 0, 1), 7.0, 38)) - 0.008 * noise(P * A3(1, 0, 1), 6.0, 32)) * 0.9
        for o, n in walls:
            d = smax(d, (P - o) @ n + 0.02 * noise(P * A3(1, 0, 1), 9.0, 39), 0.03)
        return smax(d, z + 0.035 + 0.012 * np.sin(P[:, 0] * 31) + 0.010 * np.sin(P[:, 0] * 13 + 1), 0.012)

    def floor_paint(P, N):
        z = (P - fr) @ ahead
        c = mix(flat(P, '4c3a12'), '5a4418', step(-0.4, 0.7, noise(P, 6.0, 35)))
        c = mix(c, '6a4018', 0.6 * step(-0.35, -0.70, z))
        c = mix(c, '4c3a20', 0.8 * step(-0.26, -0.14, z + 0.05 * noise(P, 7.0, 36)))
        c = mix(c, '80643a', 0.55 * step(-0.18, -0.06, z + 0.05 * noise(P, 7.0, 36)))                  # it fades into the ground
        c = mix(c, '3a280e', 0.95 * step(-0.36, -0.28, (P - walls[0][0]) @ walls[0][1]))         # and further out at the left: close behind that cloth the scene lets the sun through
        q = S.see(P)
        c = srgb_to_linear(np.clip(c, 0, 1)) * field(READ, 'floor', q[:, 0], q[:, 1])                    # the dim light in the doorway, measured
        return linear_to_srgb(c * np.minimum(1, 0.9 / np.maximum(c.max(1, keepdims=True), 1e-6)))

    c = S.ground((549, 629.0), 0.0)

    def peg(P):
        return smax(cone(P, c - [0, 0.03, 0], c + [0.004, 0.060, 0.004], 0.030, 0.034), (P - (c + [0, 0.062, 0]).astype(F32)) @ A3(-0.15, 0.97, 0.18), 0.020) + 0.003 * noise(P, 30.0, 36)

    def peg_paint(P, N):
        return mix(mix(flat(P, 'a86a4c'), 'c08a6c', step(0.3, 0.9, N[:, 1])), '80492e', 0.4 * step(0.1, 0.6, noise(P, 40.0, 37)))
    parts += [Part('floor', floor, (-0.92, -0.05, -0.56), (0.80, 0.25, 0.44), 0.018, 420, floor_paint, texel=0.5),
              Part('peg', peg, c - 0.09, c + 0.13, 0.008, 130, peg_paint, texel=1.0)]
    FU = union(parts)

    def make():
        build(parts, hide_depth=0.004)
        shade(parts, FU, reach=0.14, n=20, steps=5)
    cached('tent ' + section(os.path.abspath(__file__), '# ---------------------------------------------------------------- tent', '# ---- canvas'), parts, make)

    # ---- canvas
    middle = np.array([-0.03, 0.40, 0.0])
    # front flap: from the left pole to the open edge, outline and folds as they are seen in the painting (x, y, half width, strength); the hem lies on the ground
    left = [(531, 436), (527.5, 441), (518.5, 460), (507.5, 480), (496, 500), (484.6, 520), (473, 540), (459, 560), (451.5, 573), (447, 585)]
    right = [(546, 436), (548.5, 450), (553, 466), (556.5, 482), (557.5, 505), (557.5, 530), (557, 550), (555.5, 575), (554, 598), (554.5, 612), (558, 632.5)]
    hem = [(447, 584), (455, 585.5), (462, 589), (480, 591.5), (497, 601.5), (508, 604), (522, 609.5), (538, 617.5), (548, 624), (558, 628)]
    FLAP = [[(525, 462, 2, 0.6), (518, 475, 2.3, 1), (511, 490, 2.7, 1), (503, 505, 3, 1), (493, 520, 3.3, 1), (482, 535, 3.7, 0.95), (470, 550, 4, 0.7), (461, 565, 4.3, 0.5), (456, 580, 4.7, 0.3), (455, 592, 5, 0.2)],
            [(529, 462, 2, -0.8), (523, 475, 2.3, -0.8), (515, 490, 2.6, -0.7), (508, 505, 2.9, -0.7), (500, 520, 3.2, -0.8), (492, 535, 3.4, -0.9), (481, 550, 3.7, -1), (472, 565, 4, -0.9), (466, 580, 4.3, -0.8), (470, 592, 4.6, -1)],
            [(533, 462, 2, 0.6), (528, 475, 2.3, 1), (522, 490, 2.7, 1.1), (513, 505, 3, 1), (505, 520, 3.3, 0.95), (498, 535, 3.7, 0.95), (490, 550, 4, 0.9), (482, 565, 4.3, 0.8), (473, 580, 4.7, 0.6), (478, 592, 5, 0.4), (482, 602, 5, 0.3)],
            [(534, 462, 2, 0), (528, 475, 2.3, 0), (523, 490, 2.7, 0), (518, 505, 3, -0.5), (511, 520, 3.3, -0.5), (505, 535, 3.7, -0.5), (498, 550, 4, -0.5), (489, 565, 4.3, -0.45), (480, 580, 4.7, -0.4), (486, 592, 5, -0.4), (492, 607, 5, -0.4)],
            [(534, 462, 2, 0), (531, 475, 2.4, 0), (526, 490, 2.8, 0.1), (523, 505, 3.2, 0.5), (518, 520, 3.6, 0.7), (513, 535, 4, 0.8), (506, 550, 4.4, 0.75), (502, 565, 4.8, 0.55), (496, 580, 5.2, 0.4), (497, 592, 5.6, 0.3), (498, 608, 5, 0.3)],
            [(537, 462, 2, -0.8), (534, 475, 2.3, -1), (533, 490, 2.6, -1.1), (531, 505, 2.9, -1.1), (528, 520, 3.2, -1.2), (525, 535, 3.4, -1.2), (522, 550, 3.7, -1.2), (517, 565, 4, -1.1), (511, 580, 4.3, -0.9), (509, 592, 4.6, -0.9), (504, 606, 3.4, -1.2)],
            [(541, 462, 2.2, 0.8), (539.5, 475, 2.6, 1), (539, 490, 3, 1.2), (538, 505, 3.5, 1.4), (536, 520, 3.9, 1.45), (535, 535, 4.3, 1.5), (533, 550, 4.7, 1.4), (533, 565, 5.2, 1.1), (531, 580, 5.6, 0.7), (529, 592, 6, 0.5), (526, 616, 5.4, 0.4)],
            [(547, 462, 2.4, -0.8), (547, 475, 2.6, -0.8), (547.5, 490, 2.8, -0.7), (547.5, 505, 2.9, -0.7), (547, 520, 3.1, -0.7), (546.5, 535, 3.3, -0.7), (545, 550, 3.5, -0.6), (544, 565, 3.6, -0.6), (542, 580, 3.8, -0.5), (540, 592, 4, -0.6), (538, 622, 4, -0.7)],
            [(552, 462, 2, 0.2), (552, 475, 2.2, 0.2), (552, 490, 2.4, 0.3), (552, 505, 2.7, 0.35), (553, 520, 2.9, 0.4), (552, 535, 3.1, 0.4), (551, 550, 3.3, 0.4), (550, 565, 3.6, 0.45), (549, 580, 3.8, 0.5), (547, 592, 4, 0.5), (547, 628, 4, 0.5)]]               # seven folds that fan out from the top: ridges and the valleys between them, bright and dark
    SHARE = (0.80, 0.75, 0.90, 0.80, 1.1, 1.15, 1.25, 1.05, 0.9)                                # calm near the left pole, one broad bright fold
    WIDE = (1.15, 1.25, 1.2, 1.2, 1.35, 1.45, 1.35, 1.25, 1.1)
    FLAP = [[(x, y, k * b, a * c) for x, y, k, a in l] for l, b, c in zip(FLAP, WIDE, SHARE)]
    TALL = [[(x, y, k * 1.05, a * k / 5.0) for x, y, k, a in l] for l in FLAP]                    # wide folds stand further out
    lay = lambda q: S.on(q, fl, nF)
    meet = lambda q, p: q + (p - q[-1]) * np.linspace(0, 1, len(q))[:, None] ** 2             # a line bent so that it ends at p

    def beside(q, K, deep):
        """Where the lines of sight through the pixels q pass the stick K, deep metres behind its middle."""
        d = path(np.linspace(0, 1, 240), K.p)
        near = d[np.argmin(np.linalg.norm(S.see(d)[None] - np.asarray(q, float)[:, None], axis=2), 1)]
        return np.stack([S.on(a, b - S.to(b) * deep, S.to(b)) for a, b in zip(np.asarray(q, float), near)])
    # the left edge is tied to the pole down to the corner; from there the hem comes down to the ground in one soft line
    tied = np.array([1, 0.80, 0.58, 0.16, 0, 0, 0, 0, 0, 0])[:, None]
    low = S.ground(hem)
    low = (low + 0.035 * (low - lay((538, 439))) / np.linalg.norm(low - lay((538, 439)), axis=1, keepdims=True)) * (1 - tied) + beside(hem, FL, 0.026) * tied              # it goes on below the ground, so that no light comes in under it
    flap = patch(lay([left[0], (538, 439), right[0]]), low, meet(beside(left, FL, 0.026), low[0]), meet(lay(right), low[-1]))

    NICKS = ((0.095, 0.010, 0.006), (0.205, 0.016, 0.010), (0.205, 0.070, 0.012), (0.365, 0.012, 0.006), (0.525, 0.018, 0.012), (0.525, 0.090, 0.016), (0.700, 0.011, 0.006), (0.840, 0.014, 0.010))      # the worn hem, three long waves with a few notches: place, width, depth

    def flat_front(u, v):
        return flap(u, v * (1 - sum(d * np.exp(-((u - a) / b) ** 2) for a, b, d in NICKS)))

    def front(u, v):
        P = flat_front(u, v)
        h = 0.030 * strokes(S.see(P), TALL) * step(0.0, 0.08, u) * (1 - 0.6 * step(0.96, 1.0, u)) * step(0.02, 0.25, v) + 0.026 * np.sin(np.pi * u) * step(0.0, 0.5, v) - 0.030 * step(0.20, 0.0, v)          # the top lies behind the poles
        return P + nF * h[:, None] + np.array([0, 1.0, 0]) * ((0.0022 * np.sin(u * 47) + 0.0022 * np.sin(u * 131 + 1)) * step(0.90, 1.0, v))[:, None]

    FLAP_LIGHT = ('e8222224469abb', 'hc659fhcbcd978', 'wpjinsqkjlkfaa', 'wvrswvupmqolfg', 'wwuwwuuqlqsnie', 'wwuwusvrjotsle', 'wwrvsrsrilsunf', 'wqkrolnqiimrnf', 'nkhokfioigfnlg', 'bgekhdgmhedjge', '3ikfkigjhfdhba')           # the calm part of the light, the folds come on top

    def paint_front(P, u, v):
        q = S.see(P)
        k, v = strokes(q, FLAP), np.minimum(v * 1.037, 1)
        return chart(FLAP_LIGHT, u, v) - 0.16 * step(0.55, 0.95, v) + 0.66 * np.clip(k, -1.2, 1.4) - 0.10 * step(-0.45, -1.0, k), 1 + 0.02 * step(0.5, 0.9, v), 1 + 0.18 * step(0.5, 0.9, v)
    # right side: under both right poles, from the ridge over the rail; three wide soft folds
    q_low = [(631, 607), (640, 602), (650, 593.5), (665, 584), (680, 576), (695, 568), (706, 561)]
    inner = nS * 0.024
    cut = lambda k, a, b, n=9: path(np.linspace(a, b, n), k.p)
    share = lambda k, q: float(np.argmin(np.linalg.norm(S.see(path(np.linspace(0, 1, 400), k.p)) - np.asarray(q, float), axis=1)) / 399)            # where along a pole a painted pixel lies
    r_l, r_r = cut(FR, 0.175, 0.838), cut(BR, share(BR, (642, 477)), 0.79)
    low = S.on(q_low, fr + nS * 0.006, nS)
    m = np.linspace(0, 1, len(low))[:, None]
    low = low + (r_l[-1] - low[0]) * (1 - m) + (r_r[-1] - low[-1]) * m
    top = [path(k, RI.p) - [0, 0.004, 0] for k in (0.27, 0.45, 0.65, 0.88)]
    # the upper edge hangs free in a soft curve from the front crossing to the middle of the back pole; above it one looks through the open back into the green
    q_top = [(552, 429), (561, 431), (574, 435.5), (587, 443), (599, 452), (611, 462.5), (623, 472.5), (633, 479.5)]
    roof = patch([r_l[0], *S.on(q_top, fr + nS * 0.006, nS), r_r[0]], low, r_l, r_r)

    LONG = [[(551, 436, 2, -0.5), (563, 462, 2.6, -0.9), (577, 490, 2.6, -0.7), (589, 512, 2.4, -0.3), (610, 552, 2.4, -0.3), (630, 594, 2.4, -0.4)],                # the long folds that fan out from the crossing, valleys and ridges, as the painting has them
            [(554, 436, 2, 0.4), (572, 466, 4.4, 0.8), (593, 500, 6.0, 0.9), (613, 535, 6.4, 0.9), (628, 562, 6.4, 0.7), (640, 588, 6, 0.6)],
            [(557, 437, 1.6, -0.3), (580, 465, 2.4, -0.9), (593, 479, 2.8, -0.8), (605, 499, 2.8, -0.7), (622, 526, 3.0, -0.7), (637, 551, 3.2, -0.9), (653, 580, 3.4, -0.7)],
            [(561, 437, 2, 0.2), (590, 468, 3.2, 0.5), (610, 496, 3.2, 0.8), (628, 521, 3.2, 0.9), (645, 547, 3.4, 0.9), (663, 577, 3.6, 0.8)],
            [(566, 438, 1.8, -0.2), (598, 473, 3.4, -0.6), (618, 498, 3.4, -0.8), (636, 520, 3.2, -0.9), (653, 543, 3.4, -0.9), (672, 569, 3.6, -0.6)],
            [(572, 440, 2, 0.1), (606, 474, 3.6, 0.4), (630, 500, 3.8, 0.7), (650, 525, 3.8, 0.7), (668, 548, 4.0, 0.6), (683, 568, 4, 0.5)],
            [(580, 443, 2, -0.1), (616, 474, 3.6, -0.5), (644, 503, 3.6, -0.7), (662, 526, 3.6, -0.7), (680, 552, 3.8, -0.6), (691, 566, 3.6, -0.5)]]

    def side(u, v):
        P = roof(u, v)
        return P - inner * step(0.0, 0.12, v)[:, None] + nS * (0.017 * strokes(S.see(P), LONG) * step(0, 0.15, v) * step(0.0, 0.10, u) * step(1.0, 0.92, u) - 0.026 * np.sin(np.pi * u) * np.sin(np.pi * v ** 0.8))[:, None] + np.array([0, 1.0, 0]) * ((0.010 * np.sin(u * 19 + 0.6) + 0.004 * np.sin(u * 41)) * step(0.80, 1.0, v) * step(0, 0.08, u) * step(1.0, 0.92, u))[:, None]

    MORE = [extra_leaf(*k) for k in (                                                          # what fills the vine up to a closed garland: the dark leaves below and between the traced ones
        ('N1', 'RI', (589, 422), (591, 441), 12, 0.000, 0.004, (0.1, -0.2), '5c5614', '5a5410'), ('N9', 'RI', (571, 416), (549, 428), 13, -0.004, 0.004, (-0.1, 0.1), '7a7a18', '7e7424'), ('N2', 'BR', (604, 446), (594, 456), 10, 0.000, 0.004, (-0.1, -0.2), '4c460c', '524c10'),
        ('N3', 'BR', (619, 448), (606, 459), 11, 0.001, 0.004, (-0.1, -0.2), '4a420c', '544c10'), ('N4', 'BR', (621, 457), (619, 476), 10, 0.000, 0.003, (0, -0.2), '50440e', '5c5018'),
        ('N5', 'BR', (639, 463), (654, 473), 12, 0.002, 0.004, (0.2, 0.3), '6e600e', '78700e'), ('N6', 'BR', (645, 487), (649, 468), 12, 0.004, 0.002, (0.1, -0.2), '3e3c08', '525208'),
        ('N7', 'BR', (649, 492), (658, 480), 9, 0.004, 0.004, (0.2, 0.0), '5a580e', '6c6a14'), ('N8', 'BR', (654, 494), (669, 489), 8, 0.012, 0.004, (0.1, 0.4), '5e5010', '7c6a18'),
        ('N10', 'BR', (684, 522), (701, 528), 11, 0.003, 0.002, (0.1, -0.2), '40380a', '3c380c'), ('N11', 'BR', (686, 524), (671, 534), 11, 0.002, 0.002, (-0.1, -0.2), '3e380a', '46400c'),
        ('N12', 'BR', (686, 534), (678, 555), 14, 0.001, 0.004, (-0.1, 0.0), '5e540e', '6c5e14'), ('N13', 'BR', (693, 538), (690, 558), 10, 0.003, 0.004, (0.0, 0.0), '5c4a10', '625010'),
        ('N14', 'BR', (715, 560), (729, 577), 9, 0.002, 0.003, (0.1, 0.0), '5a4a10', '6a5c14'), ('N15', 'RI', (578, 417), (560, 429), 12, 0.002, 0.008, (-0.1, 0.1), '6a7010', '808020'),
        ('N16', 'BR', (606, 440), (600, 455), 12, 0.002, 0.004, (-0.1, -0.1), '504c0a', '4a440a'),
        ('Q1', 'FT', (620, 623), (602, 616), 15, 0.020, 0.010, (0, 0.15), '6a6c10', '8c8c18'), ('Q2', 'FT', (619, 619), (612, 602), 13, 0.014, 0.010, (0, 0.15), '707010', '948e18'), ('Q3', 'FT', (618, 640), (601, 647), 13, 0.022, 0.010, (0, 0.15), '686c0e', '888812'),
        ('Q4', 'FT', (616, 637), (632, 629), 14, 0.018, 0.010, (0, 0.15), '585c0c', '6c7410'), ('Q5', 'FT', (621, 646), (611, 631), 12, 0.014, 0.010, (0, 0.15), '50540a', '606a0c'), ('Q6', 'FT', (616, 615), (628, 610), 11, 0.010, 0.010, (0, 0.15), '56540c', '66640e'))]
    LEAVES = [Leaf(k) for k in READ['leaves'] if k['name'] not in 'T02 T03 T05 T06 T07 T08 T12 T13 T14 T17 T18 T19 T20 T21'.split()] + [Leaf(k) for k in MORE]
    for L in LEAVES:                                                                 # measured: one colour factor for a leaf
        if L.name in READ.get('gain', {}):
            col = srgb_to_linear(np.array([hexc(L.light[i:i + 6]) for i in range(0, len(L.light), 6)])) * np.array(READ['gain'][L.name])
            L.light = ''.join('%02x%02x%02x' % tuple(int(round(v)) for v in 255 * np.clip(linear_to_srgb(np.minimum(k, 0.9)), 0, 1)) for k in col)
    ON_CANVAS = [(*(L.lo + L.hi) / 2, *(L.hi - L.lo) * 0.72) for L in LEAVES if L.name in 'A3 A4 A8 A11 B3 B4 B5 D4 D5 D6 D7 D8 N2 N3 N4 N12 N13'.split()]

    def paint_side(P, u, v):
        q = S.see(P)
        under = sum(np.exp(-(((q[:, 0] - x - 2) / (0.62 * a)) ** 2 + ((q[:, 1] - y - 4) / (0.62 * b)) ** 2)) for x, y, a, b in ON_CANVAS)              # soft shade close under the ivy
        return 0.0 + 0.29 * np.clip(strokes(q, LONG), -1.2, 1.2) - 0.30 * np.clip(under, 0, 1), 1, 1
    # left side and back, which the painting does not show
    l_l, l_r = cut(FL, 0.18, 0.995), cut(BL, 0.13, 1.0)
    nL = np.cross(apF - fl, bl - fl)
    nL = nL / np.linalg.norm(nL) * -np.sign(nL[0])
    wall = patch([l_l[0], *top, l_r[0]], [l_l[-1], (l_l[-1] + l_r[-1]) / 2 + nL * 0.05, l_r[-1]], l_l, l_r)

    def f_left(u, v):
        return crest(np.clip(u + 0.10 * (v - 0.4) * np.sin(np.pi * u), 0, 1), (0, 0.16, 0.36, 0.52, 0.70, 0.86, 1.0), (-0.3, 0.7, -0.7, 0.7, -0.7, 0.6, 0))

    def left_side(u, v):
        return wall(u, v) + nL * ((0.018 * f_left(u, v) * step(0, 0.3, v) - 0.024 * step(0.0, 0.12, v)) * step(0.0, 0.10, u) - 0.030 * np.sin(np.pi * u) * np.sin(np.pi * v ** 0.8))[:, None] + np.array([0, 1.0, 0]) * ((0.012 * np.sin(u * 23) + 0.008 * np.sin(u * 57 + 1)) * step(0.92, 1.0, v))[:, None]
    high = lambda k, y: float(np.argmin(np.abs(path(np.linspace(0, 1, 400), k.p)[:, 1] - y)) / 399)
    b_l, b_r = cut(BL, high(BL, 0.92), 1.0), cut(BR, high(BR, 0.60), 0.975)
    nB = np.cross(apB - bl, br - bl)
    nB = nB / np.linalg.norm(nB) * -np.sign(nB[2])
    rear = patch([b_l[0], b_l[0] * 0.70 + b_r[0] * 0.30 - [0, 0.035, 0], b_l[0] * 0.35 + b_r[0] * 0.65 - [0, 0.040, 0], b_r[0]], [b_l[-1], (b_l[-1] + b_r[-1]) / 2 + nB * 0.04, b_r[-1]], b_l, b_r)

    def f_back(u, v):
        return crest(u, (0, 0.10, 0.24, 0.38, 0.52, 0.66, 0.80, 0.92, 1.0), (-0.3, 0.6, -0.7, 0.7, -0.8, 0.8, -0.7, 0.5, 0))

    def back(u, v):
        return rear(u, v) - nB * 0.010 + nB * (0.022 * f_back(u, v) * step(0, 0.4, v) - 0.02 * np.sin(np.pi * u) * np.sin(np.pi * v))[:, None] + np.array([0, 1.0, 0]) * ((0.012 * np.sin(u * 29) + 0.008 * np.sin(u * 67 + 1)) * step(0.92, 1.0, v))[:, None]

    def plain(f):
        return lambda P, u, v: (0.05 + 0.30 * f(u, v) * step(0.0, 0.3, v) - 0.35 * step(0.6, 1.0, v) - 0.5 * step(0.2, 0.0, v), 1, 1)


    def canvas(fn, tone, ramp, seed, wide, high, contact=0.7, light=None):
        """The painted cloth: tone gives light (1) and shade (-1) of the folds and a tint (green, blue); ramp the colours from shade to light. Contact shade beside the poles, a worn hem. light: a coarse net of light read from the painting."""
        a, b = (k.ravel() for k in np.meshgrid(np.linspace(0, 1, 129), np.linspace(0, 1, 161)))
        grow = lambda k: np.asarray(Image.fromarray(np.broadcast_to(k, a.shape).reshape(161, 129).astype(np.float32)).resize((wide, high), Image.BICUBIC)).ravel()
        P = fn(a, b)
        near, (t, green, blue) = grow(np.clip(FU(P.astype(F32)) / 0.05, 0, 1)), (grow(np.asarray(k, float)) for k in tone(P, a, b))
        v, u = (k.ravel() for k in np.meshgrid((np.arange(high) + 0.5) / high, (np.arange(wide) + 0.5) / wide, indexing='ij'))
        q = S.see(P)
        P = np.stack([u * 6, v * 7, np.full_like(u, seed * 7.3)], 1)
        t = t + 0.10 * fbm(P, 0.7, 2, seed + 9) + 0.06 * fbm(P * A3(1.5, 1.5, 1), 2.0, 3, seed)
        c = shades(ramp, t)
        c = c * np.stack([np.ones_like(green), green, blue], 1)
        c = mix(c, '5c3c20', contact * step(0.60, 0.0, near))
        c = c * (1 + 0.010 * np.sin(u * wide * 1.9) * np.sin(v * high * 1.9))[:, None]
        c = np.clip(mix(c, 'f0d0a0', 0.25 * step(0.970, 0.990, v)), 0, 1)
        if light:
            c = srgb_to_linear(c) * np.stack([grow(k) for k in (glow(READ, light, q[:, 0], q[:, 1]) if light == 'flap' else field(READ, light, q[:, 0], q[:, 1])).T], 1)
            c = linear_to_srgb(c * np.minimum(1, 0.9 / np.maximum(c.max(1, keepdims=True), 1e-6)))
        return c.reshape(high, wide, 3)
    # one picture for all cloth: four outsides and a dark strip for every inside
    pic = np.zeros((1024, 1024, 3), F32)
    ramp = np.linspace(0, 1, 389)
    pic[635:, 973:] = shades(((0.0, '3c240c'), (0.5, '40270d'), (1.0, '301c08')), ramp)[:, None]
    lining, earth = (0.955, 0.63, 0.972, 0.995), (846 / 1024, 641 / 1024, 962 / 1024, 1018 / 1024)
    SUNNY = ((-1.6, '3f2c18'), (-1.0, '694c30'), (-0.75, '7a5a3a'), (-0.5, '886848'), (0.0, 'a58260'), (0.5, 'd4a476'), (1.0, 'fac88e'), (1.5, 'ffe2aa'))
    cloth = []
    for fn, tone, cols, nu, nv, box_, sd, light in ((front, paint_front, SUNNY, 112, 16, (0, 0, 512, 635), 1, dict(up=UP * 0.60, soft=0.55)), (side, paint_side, SUNNY, 60, 20, (512, 0, 1024, 635), 2, dict(up=UP * 0.9, soft=0.55)),
                                                    (left_side, plain(f_left), SUNNY, 16, 10, (0, 635, 512, 1024), 3, dict(up=(0, 0.25, 0))), (back, plain(f_back), SUNNY, 18, 8, (512, 635, 840, 1024), 4, dict(up=UP * 0.25, soft=0.3))):
        x0, y0, x1, y1 = box_
        pic[y0:y1, x0:x1] = canvas(fn, tone, cols, sd, x1 - x0, y1 - y0, (0.25, 0.10, 0.7, 0.7)[sd - 1], 'flap' if fn is front else 'roof' if fn is side else None)
        cloth.append(drape(fn, nu, nv, 0.012, middle, ((x0 + 3) / 1024, (y0 + 3) / 1024, (x1 - 3) / 1024, (y1 - 3) / 1024), lining, **light))
    # a dark skirt from the rail to the ground, so that no light comes in below the canvas
    k0 = path(np.linspace(0.93, 0.29, 15), RA.p) - nS * 0.020
    k1 = np.stack([k0[:, 0], np.full(len(k0), -0.02), k0[:, 2]], 1) - nS * [1, 0, 1] * (0.045 + 0.022 * np.sin(np.arange(len(k0)) * 1.9))[:, None]
    k1 += (k0[0] - k0[-1]) * [1, 0, 1] * (0.16 * np.linspace(0, 1, len(k0)) ** 3)[:, None]              # its end stays in front of the canvas at the back
    skirt = patch(k0, k1, [k0[0], k1[0]], [k0[-1], k1[-1]])
    cloth.append(drape(skirt, 14, 4, 0.010, middle, earth, lining))
    v, u = (k.ravel() for k in np.meshgrid(np.clip((np.arange(389) - 5.5) / 377, 0, 1), np.clip((np.arange(128) - 5.5) / 116, 0, 1), indexing='ij'))
    q = S.see(skirt(u, v))
    col = srgb_to_linear(shades(((0.0, '3a2f08'), (0.50, '4a420c'), (0.75, '5e4e1a'), (1.0, '8a6c3e')), v)) * field(READ, 'skirt', q[:, 0], q[:, 1])
    pic[635:, 840:968] = linear_to_srgb(np.clip(col, 0, 0.9)).reshape(389, 128, 3)
    off = np.cumsum([0] + [len(k[0]) for k in cloth])
    CV, CN, CU = (np.concatenate([k[i] for k in cloth]) for i in (0, 1, 3))
    CT = np.concatenate([k[2] + o for k, o in zip(cloth, off)])

    # ---- ivy: small folded leaves that hug the poles, bare wood and open canvas between them, traced leaf by leaf from the painting (ivy_tent.json)
    B, F = Bunch(), Bunch()
    rng = np.random.default_rng(4)

    HOLD = {}
    for key, K in (('RI', RI), ('FR', FR), ('BR', BR)):
        a, b = K.p[0], K.p[-1]
        t, m = b - a, (a + b) / 2 - S.eye
        n = t * (m @ t) / (t @ t) - m
        n /= np.linalg.norm(n)                                                        # out of the plane in which the pole is seen
        axis = path(np.linspace(0, 1, 240), K.p)
        seen, thick = S.see(axis), np.interp(np.linspace(0, 1, 240), np.linspace(0, 1, len(K.r)), K.r)

        def at(q, d, key=key, n=n, axis=axis, seen=seen, thick=thick):
            """Places d metres in front of the pole, or close over the canvas where that lies nearer to the viewer."""
            q = np.atleast_2d(np.asarray(q, float))
            d = np.broadcast_to(np.asarray(d, float), len(q))
            far = np.linalg.norm(seen[None] - q[:, None], axis=2)
            k = far.argmin(1)
            x = far.min(1) / (thick[k] * 181)
            out = np.array([S.on(p, axis[j] + n * (thick[j] * np.sqrt(max(1 - min(y, 1) ** 2, 0)) + e), n) for p, j, y, e in zip(q, k, x, d)])
            if key != 'FR':
                c = np.array([S.on(p, fr + nS * (0.010 + max(e, 0)), nS) for p, e in zip(q, d)])
                m = (np.linalg.norm(c - S.eye, axis=1) < np.linalg.norm(out - S.eye, axis=1)) & (x > 1.0)
                out[m] = c[m]
            return out
        HOLD[key] = at
    held = []
    for i, L in enumerate(LEAVES):
        if L.at == 'G':                                                              # the rosette between the right feet, not behind the right side
            p3, q3 = (min((S.ground(q, h), S.on(q, fr + nS * o, nS)), key=lambda m: np.linalg.norm(m - S.eye)) for q, h, o in ((L.base, L.d, 0.02), (L.tip, L.d + L.rise, 0.04)))
            lay_leaf(B, S, L, i, p3, q3, S.to(p3) + [0, 0.35, 0])
            continue
        at = HOLD['FR' if L.at == 'FT' else L.at]
        p3, q3 = at(L.base, L.d)[0], at(L.tip, L.d + L.rise)[0]
        view = S.to(p3)
        root = lay_leaf(B, S, L, i, p3, q3, (view if L.at in ('FR', 'FT') else 0.62 * view + 0.38 * nS) + look(L.lean[0], L.lean[1], 0) + 0.10 * rng.normal(size=3), None if L.at == 'FT' else lambda q, at=at, d=L.d: at(q, min(d, 0.004)))
        if np.linalg.norm(root - p3) > 0.03:
            held.append((p3, root))
    for a, b in held:                                                                # a leaf that came forward to the cloth keeps a stalk back to its pole; it runs along the line of sight, so the painting's view does not see it
        stalk(B, [a, (a + b) / 2 - [0, 0.12 * np.linalg.norm(b - a), 0], b], np.array([0.0060, 0.0050, 0.0040]), 0.35, 4, 1)
    # the vine itself: where the painting shows it on the wood, tendrils of two to three pixels, and the stalks of the leaves that hang free
    ends = np.sin(np.pi * np.linspace(0, 1, 11)) ** 0.5
    for key, q, r, tone, kind in (('BR', [(646, 481), (651, 486.5), (656, 490.5), (662, 494), (667, 499)], 0.0105, 0.42, 1),
                                  ('BR', [(652, 491), (657, 494.5), (662.5, 499.5), (668, 504.5), (673.5, 508.5), (679, 514)], 0.0150, 0.60, 2),
                                  ('BR', [(660, 503), (666, 507), (672, 514), (677, 520), (683, 524), (690, 531)], 0.0120, 0.30, 1),
                                  ('BR', [(675, 511), (680, 517), (684, 524), (689, 531), (693, 538), (699, 545)], 0.0140, 0.52, 2),
                                  ('BR', [(686, 538), (689.5, 545), (690.5, 553), (688.5, 563)], 0.0080, 0.55, 3),
                                  ('BR', [(624, 444), (629, 451), (634, 456.5), (638.5, 461.5), (642, 466)], 0.0080, 0.55, 3),
                                  ('BR', [(730, 584), (727, 577), (723.5, 569), (719, 561)], 0.0100, 0.50, 1),
                                  ('BR', [(619, 444), (616, 448), (613.5, 453), (612.5, 459)], 0.0075, 0.50, 1),
                                  ('BR', [(591, 428), (598, 439), (604, 445), (612, 448)], 0.0080, 0.40, 1),
                                  ('BR', [(645, 479), (648.5, 485), (648, 493)], 0.0075, 0.45, 1),
                                  ('RI', [(584, 404), (586, 412), (588, 421), (592, 430), (596, 437)], 0.0080, 0.40, 1),
                                  ('RI', [(585, 407), (580, 415), (574, 420)], 0.0070, 0.50, 1),
                                  ('FR', [(568, 497), (573, 505), (576.5, 513.5), (577.5, 521), (582, 528)], 0.0130, 0.45, 1),
                                  ('FR', [(580, 521), (586, 530), (591, 537), (595.5, 543.5), (602, 551.5)], 0.0135, 0.36, 2),
                                  ('FR', [(599, 547), (604, 553), (609, 559), (614, 565.5), (619, 572), (624, 579)], 0.0085, 0.40, 1)):
        stalk(B, path(np.linspace(0, 1, 11), HOLD[key](path(np.linspace(0, 1, 11), q), -0.012 + 0.014 * ends)), r * (0.25 + 0.75 * ends), tone, 6, kind)
    p0 = path(0.84, FR.p)
    for q in ((616, 619), (622, 633), (612, 643)):
        p3 = HOLD['FR'](q, 0.002)[0]
        stalk(B, [p0, (p0 + p3) / 2, p3], np.array([0.010, 0.009, 0.006]), 0.25, 5, 1)
    for i, L in enumerate(LEAVES):
        if L.at == 'FT':
            p3 = HOLD['FR'](L.base, L.d)[0]
            c = HOLD['FR'](min(((616, 619), (622, 633), (612, 643)), key=lambda k: np.hypot(*(np.array(k) - L.base))), 0.0)[0]
            stalk(B, [c, p3], np.array([0.0045, 0.0035]), 0.35, 3, 1)
    # what the painting does not show: uneven groups on the far side of the back pole, flat on the wood and the cloth
    along = (BR.p[-1] - BR.p[0]) / np.linalg.norm(BR.p[-1] - BR.p[0])
    index = {L.name: i for i, L in enumerate(LEAVES)}
    v = -S.to(BR.p.mean(0))
    away = np.degrees(np.arctan2(v @ BR.A[:, 2], v @ BR.A[:, 0]))                       # the side of the pole that the painting does not see
    for s_, turn, down, size, like in ((0.17, 12, 0.6, 0.075, 'A3'), (0.18, -28, -0.5, 0.070, 'B2'), (0.19, 34, 0.1, 0.060, 'D7'),
                                       (0.40, -6, 0.2, 0.080, 'B4'), (0.41, 26, 1.1, 0.070, 'A10'),
                                       (0.60, 22, -0.7, 0.070, 'B2'), (0.61, -10, 0.3, 0.085, 'A3'), (0.62, -34, 1.0, 0.075, 'B4'),
                                       (0.79, 4, 0.5, 0.070, 'A10')):
        p3 = BR.at(s_, away + turn, 0.001)
        out = p3 - path(s_, BR.p)
        out /= np.linalg.norm(out)
        d = out * 0.35 + along * down + [0, 0.15, 0]
        lay_leaf(B, S, LEAVES[index[like]], index[like], p3, p3 + d / np.linalg.norm(d) * size, np.cross(along, out) * np.sign(np.cross(along, out)[1]) + 0.4 * out + 0.12 * rng.normal(size=3), place=True)
    # a thin brown vine around the poles
    for K, t0_, t1_, turns, a0_ in ((FR, 0.79, 0.42, 2.3, 150), (BR, 0.90, 0.12, 4.6, 200)):
        t = np.linspace(t0_, t1_, 60)
        stalk(B, [K.at(k, a0_ + 360 * turns * i / 59, 0.001) for i, k in enumerate(t)], np.linspace(0.0075, 0.0060, 60), 0.50, 6)
    # small soft blossoms in the rosette: broad petals that overlap, a pale middle
    pet = petal(na=5, m=3, dome=0.34, bend=-0.16, tip=0.0, belly=0.60)
    for p, h, size, tone in (((698.3, 585.5), 0.165, 0.031, 0.2), ((680.5, 591), 0.16, 0.021, 0.2), ((678.5, 599.3), 0.155, 0.030, 0.2), ((688.5, 603.5), 0.17, 0.027, 0.65), ((697, 597), 0.155, 0.017, 0.2)):
        c = min((S.ground(p, h), S.on(p, fr + nS * 0.055, nS)), key=lambda m: np.linalg.norm(m - S.eye))
        A = frame(S.to(c) + [-0.4, 1.1, 0] + 0.15 * rng.normal(size=3), (0.3, 0, 1))
        for k in range(5):
            a = k * 2 * np.pi / 5 + p[0]
            o = np.cos(a) * A[:, 0] + np.sin(a) * A[:, 2] + 0.30 * A[:, 1]
            F.leaf(pet, c - o / np.linalg.norm(o) * size * 0.10, frame(o, A[:, 1]), (size, size * 1.30, size * 1.0), tone, mix_n=0)
        F.leaf(pet, c - A[:, 0] * size * 0.22 + A[:, 1] * size * 0.22, frame(A[:, 0], A[:, 1]), (size * 0.44, size * 0.44, size * 0.60), 0.92, mix_n=0)
        stalk(B, [c - A[:, 1] * 0.004, c - A[:, 1] * 0.03 - [0, 0.04, 0]], 0.004, 0.40, 3, 3)

    g = Glb()
    prims, nt, allV = [], 0, []
    im = bake(parts, 1024, tint=(0.45, 0.32, 0.24), strength=0.9)
    for q in parts:
        if q.name == 'floor':                                                         # inside the tent no light of the sky lies on the floor
            k = step(-0.06, -0.24, (q.V - fr) @ ahead)[:, None]
            q.N = q.N * (1 - k) + np.array([0, -0.45, 0.9]) * k
            q.N /= np.linalg.norm(q.N, axis=1, keepdims=True)
    m = g.material('tent_wood', tex=g.image(png_bytes(im), 'tent_wood'), rough=0.9)
    off = off_ = np.cumsum([0] + [len(q.V) for q in parts])
    prims.append(g.prim(np.concatenate([q.V for q in parts]), np.concatenate([q.N for q in parts]), np.concatenate([q.T + o for q, o in zip(parts, off)]), m, uv=np.concatenate([q.UV.reshape(-1, 2) for q in parts])))
    nt += sum(len(q.T) for q in parts)
    allV += [q.V for q in parts]
    prims.append(g.prim(CV.astype(F32), CN.astype(F32), CT, g.material('tent_cloth', tex=g.image(png_bytes(pic), 'tent_cloth'), rough=0.95), uv=CU.astype(F32)))
    nt += len(CT)
    allV.append(CV)
    for K, nm, pal in ((B, 'tent_leaves', ivy_picture(LEAVES)), (F, 'tent_flowers', BLOOM)):
        V, N, T, UV = K.arrays()
        prims.append(g.prim(V, N, T, g.material(nm, tex=g.image(png_bytes(pal), nm), rough=0.95, two_sided=True), uv=UV))
        nt += len(T)
        allV.append(V)
        print(nm, len(T))
    print('wood', sum(len(q.T) for q in parts), 'cloth', len(CT))
    np.savez(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cache', 'tent_seen.npz'), V=np.concatenate(allV), T=np.concatenate([q.T + o for q, o in zip(parts, off_)] + [CT + off_[-1], B.arrays()[2] + off_[-1] + len(CV)]),       # which part lies at which pixel, for propfit.py
             what=np.concatenate([np.full(len(q.T), i) for i, q in enumerate(parts)] + [np.repeat(100 + np.arange(len(cloth)), [len(k[2]) for k in cloth]), np.where(B.arrays()[3][B.arrays()[2]].mean(1)[:, 1] > 0.91, 999, 200 + np.floor(B.arrays()[3][B.arrays()[2]].mean(1)[:, 1] * 1024 / CELL).astype(int) * 10 + np.floor(B.arrays()[3][B.arrays()[2]].mean(1)[:, 0] * 1024 / CELL).astype(int))]),
             names=np.array([q.name for q in parts]), leaves=np.array([L.name for L in LEAVES]), see=np.concatenate([S.see(np.concatenate(allV)), np.linalg.norm(np.concatenate(allV) - S.eye, axis=1)[:, None]], 1), poles=np.array([S.see(path(np.linspace(0, 1, 50), k.p)) for k in (FR, FL, BR, RI, RA)]))
    g.node('tent', mesh=g.mesh('tent', prims))
    g.save(os.path.join(OUT, 'tent.glb'))
    V = np.concatenate(allV)
    print(f'{time.time() - t0:5.1f}s tent {nt} triangles, size', np.round(V.max(0) - V.min(0), 2), 'low', round(float(V[:, 1].min()), 3), 'high', round(float(V[:, 1].max()), 3))


# ---------------------------------------------------------------- bench
def bench():
    # corners, tools and their places are read off the painting; layout.py sets the same place, turn and flattening that were fitted with them.
    # On the picture 0.1 m along x is 15 pixels to the right and 5 down, along z 12 to the left and 6 down, along y 17 up.
    LX, LZ, TOP, TH = 0.491, 0.402, 0.527, 0.135          # half length, half depth, height of the top, slab thickness
    SEAMS = (-0.138, 0.246)
    T = TOP
    EDGE = A3(-0.302, 0.888, -0.346)                                                       # the normal of a cut that the key picture sees exactly from the side
    parts = []

    def add(name, f, lo, hi, h, tris, paint, texel=1.0, care=None):
        parts.append(Part(name, f, lo, hi, h, tris, paint, texel=texel, care=care))            # care: a ring of points inside the rounded rim keeps the flat face flat in the light

    def plan(P, pts, k):
        """Distance to an upright wall round the corners pts (x, z) of a convex floor plan; corners rounded by about k."""
        d, turn = None, np.sign(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])))
        for (x0, z0), (x1, z1) in zip(pts, pts[1:] + pts[:1]):
            e = turn * np.array([x1 - x0, z1 - z0]) / np.hypot(x1 - x0, z1 - z0)
            s = ((P[:, 0] - x0) * e[1] - (P[:, 2] - z0) * e[0]).astype(F32)
            d = s if d is None else smax(d, s, k)
        return d

    def edges(N, a=0.62):
        return step(0.35, 0.10, np.abs(N).max(1) - a)

    # iron: grey brown, dark below, worn bright on top
    def iron(P, N, a, d, l, seed=3, top=0.80, under=0.75):
        c = flat(P, a)
        c = mix(c, d, under * step(0.15, -0.6, N[:, 1]))
        c = mix(c, l, top * step(0.35, 0.95, N[:, 1]))
        return c * (1 + 0.08 * fbm(P, 22.0, 2, seed))[:, None]

    # ---------------- things on the table. They come first, because the table top is painted darker where they touch it
    # crate: hand made, its walls stand a little askew and the front dips
    CR = [(0.040, -0.262), (0.280, -0.209), (0.286, -0.372), (0.062, -0.396)]

    def crate_rim(P):
        u = np.clip((P[:, 0] - 0.040) / 0.240, 0, 1)
        w = np.clip((-0.300 + 0.082 * u - P[:, 2]) / 0.150, 0, 1)
        front, back = 0.092 + 0.036 * u ** 2.5 + 0.034 * step(0.86, 1.0, u), 0.184
        return T + front + (back - front) * w

    def crate(P):
        d = smax(plan(P, CR, 0.012), np.maximum(P[:, 1] - crate_rim(P), T - 0.02 - P[:, 1]), 0.010)
        return smax(d, -smax(plan(P, CR, 0.012) + 0.021, T + 0.030 - P[:, 1], 0.008), 0.009)

    def crate_paint(P, N):
        w = plan(P, CR, 0.012)
        c = grain(P, 'b87446', '8a4c28', 'cc8a5a', 0, 51, 0.8, 0.40)
        ins = step(-0.012, -0.018, w)
        c = mix(c, 'a2623a', 0.55 * step(0.15, 0.25, P[:, 0]) * step(0.4, 0.8, N[:, 2]))
        c = mix(c, 'dd8b52', 0.8 * ins)
        c = mix(c, '4a2510', 0.85 * ins * step(0.03, 0.10, crate_rim(P) - P[:, 1]))
        c = mix(c, mix(flat(P, 'b98c76'), 'b8845e', step(0.22, 0.27, P[:, 0])), 0.92 * step(0.014, 0.004, crate_rim(P) - P[:, 1]))
        c = mix(c, 'f0a070', 0.90 * step(0.085, 0.010, np.hypot(P[:, 0] - CR[0][0], P[:, 2] - CR[0][1])))
        c = mix(c, mix(mix(flat(P, 'cc8455'), 'b06e42', step(T + 0.030, T + 0.120, P[:, 1])), '6a3c1e', 0.90 * step(-0.310, -0.352, P[:, 2])), 0.80 * step(0.4, 0.8, N[:, 0]) * step(-0.010, -0.004, w))
        c = mix(c, '6a3418', 0.90 * step(-0.270, -0.290, P[:, 2]) * step(0.085, 0.066, P[:, 0]))       # the logs stand against this side
        return mix(c, '7a4424', 0.45 * step(T + 0.026, T, P[:, 1]))
    add('crate', crate, (0.02, T - 0.02, -0.42), (0.33, T + 0.21, -0.18), 0.0070, 1700, crate_paint, 1.1,
        lambda V: (plan(V, CR, 0.012) > -0.003) & (np.abs(np.min([np.hypot(V[:, 0] - x, V[:, 2] - z) for x, z in CR], axis=0) - 0.018) < 0.005))

    # a wide pot of iron behind it, narrower at the foot
    mu, ma = A3(0.006, 0.812, -0.343), unit3((0.040, 1.0, -0.035))

    def pot_at(P):
        q = P - mu
        y = q @ ma
        q = q - A3(0.009, 0, -0.007) * step(-0.012, -0.060, y)[:, None]
        r = np.linalg.norm(q - np.outer(y, ma), axis=1)
        return r, y, 0.060 + 0.036 * step(-0.235, -0.100, y), 0.0720 - 0.022 * step(-0.10, -0.24, y)      # from the axis, along it, outer and inner radius

    def pot_full(P):
        r, y, wide, _ = pot_at(P)
        d = smax(smax((r - wide) * 0.95, y, 0.006), T - 0.006 - P[:, 1], 0.008)
        d = smin(d, np.hypot(r - 0.0840, y) - 0.0142, 0.007)
        return smin(d, np.hypot(r - 0.0935, y + 0.052) - 0.0045, 0.010)

    def pot(P):
        r, y, _, inner = pot_at(P)
        return smax(pot_full(P), -smax(r - inner, -0.215 - y, 0.03), 0.006)

    def pot_paint(P, N):
        q = P - mu
        r, y, wide, inner = pot_at(P)
        half = 0.5 * (wide + inner) - 0.002
        c = iron(P, N, '867976', '6a5a54', 'b8aca2', 4)
        c = mix(c, mix(flat(P, 'b0a8a6'), 'f4ecee', np.maximum(step(0.45, 0.85, N[:, 0]), step(0.030, 0.075, q[:, 0]))), 0.95 * step(-0.016, -0.004, y))
        c = mix(c, '3c2414', 0.92 * step(-0.150, -0.200, y) * step(-0.25, 0.25, N[:, 2]))
        return mix(c, mix(flat(P, '383e44'), '3e3a38', step(0.0, 0.05, q[:, 0])), step(0.003, -0.003, r - half) * step(0.004, -0.010, y))
    add('pot', pot, (-0.13, T - 0.01, -0.47), (0.14, T + 0.33, -0.21), 0.0070, 1800, pot_paint, 1.1)

    # a smooth stone in the crate, one side of it broken flat, and a peg beside it
    def stone(P):
        q = P - A3(0.128, 0.658, -0.308)
        d = ellipsoid(q, (0.007, 0, 0), (0.073, 0.080, 0.060))
        d = smax(d, q @ unit3((0.62, 0.30, 0.72)).astype(F32) - 0.042, 0.010)
        d = d + 0.002 * noise(P, 14.0, 5)
        return smax(d, plan(P, CR, 0.012) + 0.017, 0.020)      # it lies behind the front wall

    def stone_paint(P, N):
        c = iron(P, N, '766c6b', '4a4038', 'a89c92', 6, 0.5)
        c = mix(c, '5a5254', 0.6 * step(0.685, 0.640, P[:, 1]))
        c = mix(c, '444246', 0.92 * np.maximum(step(0.58, 0.88, N[:, 0]), step(0.162, 0.182, P[:, 0])))
        return mix(c, 'ffffff', np.maximum(step(0.30, 0.58, N @ unit3((-0.62, 0.62, 0.10)).astype(F32)), step(0.125, 0.111, P[:, 0])) * step(0.176, 0.158, P[:, 0]))
    add('stone', stone, (0.04, T + 0.03, -0.39), (0.22, T + 0.24, -0.22), 0.0070, 700, stone_paint, 1.0)

    # firewood leans there, cut askew
    LOGS = [((-0.162, 0.515, -0.318), (-0.158, 0.720, -0.306), 0.037, (0.24, 1.0, 0.30), 0.680),
            ((-0.083, 0.510, -0.301), (0.066, 0.800, -0.211), 0.038, None, 0.800),
            ((-0.060, 0.510, -0.302), (0.086, 0.800, -0.236), 0.037, None, 0.778),
            ((0.240, 0.540, -0.335), (0.216, 0.760, -0.343), 0.016, (0.1, 1.0, 0.1), 0.728),
            ((-0.124, 0.515, -0.336), (-0.086, 0.760, -0.324), 0.030, (0.1, 1.0, 0.1), 0.704)]
    for i, (a, b, r, cut, high) in enumerate(LOGS):
        n = EDGE if cut is None else unit3(cut).astype(F32)
        at = (np.asarray(a) + (np.asarray(b) - np.asarray(a)) * ((high - a[1]) / (b[1] - a[1]))).astype(F32)

        def log_(P, a=a, b=b, r=r, n=n, at=at):
            d = cyl(P, a, b, r, 0.010) + 0.0020 * noise(P * A3(30, 6, 30), 1.0, 3)
            d = smax(d, (P - at) @ n, 0.012)
            return smax(d, 0.004 - pot_full(P), 0.004)

        def log_paint(P, N, i=i, n=n, at=at):
            c = grain(P + i, ('be7846', 'e08048', '8c4e2c', 'e08a52', '5c2c14')[i], ('8a4c24', 'a45a28', '5c2c12', 'b06a34', '3e1c0c')[i], ('dc9258', 'f69054', 'a65e36', 'f09a60', '6e3a1c')[i], 1, 61 + i, 1.1, 0.45)
            c = mix(c, ('de8c54', 'e4a274', 'a86a42', 'f0a468', '5a3018')[i], step(0.75, 0.92, N @ n) * step(-0.012, -0.002, (P - at) @ n))
            c = mix(mix(c, 'c06a34', 0.75 * step(0.55, 0.85, N[:, 0])), '4a2410', 0.25 * step(T + 0.170, T + 0.090, P[:, 1])) if i == 2 else c
            return mix(c, 'b08560' if i < 2 else '7a4420', 0.80 * step(T + 0.040, T + 0.004, P[:, 1]))
        lo, hi = np.minimum(a, b) - r - 0.02, np.maximum(a, b) + r + 0.02
        add(f'roll{i}', log_, lo, hi, 0.0060 if i == 3 else 0.0075, (520, 520, 480, 220, 360)[i], log_paint, 0.8)

    # hammer lying across the top: a short sledge
    hc, hx = A3(-0.147, T + 0.043, -0.062), unit3((0.9917, 0.0, 0.128)).astype(F32)
    hz = np.cross(hx, [0, 1, 0]).astype(F32)
    ha, he = hc + A3(0.018, -0.005, 0.020), A3(-0.122, T + 0.037, 0.304)

    def ham_h(P):
        r = 0.0330 + 0.0115 * step(-0.02, 0.26, P[:, 2])
        d = cyl(P * A3(1, 1.35, 1) - A3(0, 0.35 * (T + 0.030), 0), ha * A3(1, 0, 1) + A3(0, T + 0.030, 0), he * A3(1, 0, 1) + A3(0, T + 0.030, 0), 0.030, 0.016) - (r - 0.030)
        d = d * 0.80
        return smax(d, 0.0015 + T - P[:, 1], 0.006)

    def ham_s(P):
        q = local(P, hc, np.stack([hx, [0, 1, 0], hz], 1))
        d = box(q, (0, 0, 0), (0.080, 0.033, 0.033), 0.012)
        for s, e in ((-1, 0.113), (1, 0.122)):
            d = smin(d, cyl(q, (s * 0.044, 0, 0), (s * e, 0, 0), 0.0420, 0.022), 0.010)
        return d

    def ham_h_paint(P, N):
        c = mix(grain(P, 'a45c3e', '84462a', 'ba704a', 2, 71, 0.8, 0.40), '8a5238', 0.7 * step(0.35, 0.75, N[:, 2]))
        c = mix(c, '7d4d36', 0.80 * step(0.24, 0.30, P[:, 2]))
        return mix(c, '3a190a', 0.95 * step(0.12, -0.22, N[:, 1] - 0.55 * N[:, 0] + 0.42 * np.maximum(N[:, 2], 0)))

    def ham_s_paint(P, N):
        c = iron(P, N, '9ca0ac', '5a4a44', '98a2b4', 8, 0.95, 0.9)
        u = (P - hc) @ hx                                                                  # worn bright: the top, the left cheek and the upper rim of the right end
        up = N[:, 1] + 0.50 * step(0.2, 0.6, N @ hx) * step(T + 0.043, T + 0.065, P[:, 1]) + 0.30 * step(0.0, -0.020, u) - 0.30 * step(-0.050, -0.074, u)
        return mix(c, '5a443c', 0.95 * step(0.82, 0.42, up))
    add('hammer_handle', ham_h, np.minimum(hc, he) - 0.07, np.maximum(hc, he) + 0.07, 0.0070, 700, ham_h_paint, 1.0)
    add('hammer_head', ham_s, hc - 0.16, hc + 0.16, 0.0070, 1100, ham_s_paint, 1.1)

    # ore: broken lumps with flat faces, each face with a tone of its own
    def ore(c, r, seed, squash, tones, flatness=0.80, k=0.10):
        c = np.asarray(c, F32)
        g = np.random.default_rng(seed)
        ns = [(v / np.linalg.norm(v)).astype(F32) for v in g.normal(size=(11, 3))]
        hs, lum = g.uniform(flatness - 0.10, flatness + 0.06, 11), g.uniform(-1, 1, 11)
        a, d, l = tones

        def f(P):
            q = (P - c) / A3(*squash)
            e = np.linalg.norm(q, axis=1) - r
            for n, h in zip(ns, hs):
                e = smax(e, q @ n - r * h, r * k)
            return e * 0.85

        def paint(P, N):
            q = (P - c) / A3(*squash)
            e = np.stack([q @ n - r * h for n, h in zip(ns, hs)], 1)
            j = e.argmax(1)
            s = np.where(e[np.arange(len(P)), j] > np.linalg.norm(q, axis=1) - r - 0.10 * r, lum[j], 0.0)
            o = mix(mix(flat(P, a), d, 0.55 * np.maximum(-s, 0)), l, 0.75 * np.maximum(s, 0))
            o = mix(o, l, 0.40 * step(0.60, 0.95, N[:, 1]))
            o = mix(o, d, np.maximum(0.70 * step(0.00, 0.60, N[:, 0]), 0.85 * step(0.10, 0.60, q[:, 0] / r) * (seed == 46)))
            return mix(o, d, 0.95 * step(0.40, -0.25, N[:, 1]))
        return f, paint
    ORES = [((-0.290, T + 0.031, 0.266), 0.064, 4, (1.05, 0.74, 0.95), ('62646f', '4a4246', '737784')), ((0.270, T + 0.030, 0.163), 0.041, 21, (1.0, 0.92, 1.0), ('6a7286', '4c4a54', '7a8294')),
            ((0.296, T + 0.040, 0.116), 0.043, 33, (0.92, 1.10, 0.95), ('5a5c68', '3e3c44', '7e828e')), ((0.328, T + 0.026, 0.138), 0.043, 46, (1.20, 0.72, 1.05), ('4a4a54', '302c30', '70747e')),
            ((0.303, T + 0.016, 0.180), 0.027, 58, (1.10, 0.90, 1.0), ('4a4648', '342c2a', '5e5c62'))]
    for i, (c, r, seed, sq, tones) in enumerate(ORES):
        add(f'ore{i}', *(lambda f, o: (f, np.array(c) - r * 1.6, np.array(c) + r * 1.6, 0.0055, 620 if i < 4 else 320, o))(*ore(c, r, seed, sq, tones)), 0.8)

    # the sheet under the ore: its edge is dark, so it stands off the table
    SH = [(0.022, 0.233), (0.386, 0.265), (0.357, -0.097), (0.045, -0.096)]

    def parch(P):
        return smax(plan(P, SH, 0.012), np.abs(P[:, 1] - T - 0.0015) - 0.0070, 0.004)

    def parch_paint(P, N):
        c = mix(flat(P, 'de9c78'), 'dcae90', step(0.10, -0.08, P[:, 2]) * step(0.22, 0.08, P[:, 0])) * (1 + 0.04 * fbm(P, 16.0, 2, 8))[:, None]
        c = mix(c, 'f6b48e', 0.80 * step(0.100, 0.030, np.hypot(P[:, 0] - 0.292, P[:, 2] - 0.148)))         # light again around the ore
        c = mix(c, '6a4a34', 0.80 * contact(P, [p for p in parts if p.name in ('ore1', 'ore2', 'ore3', 'ore4')], 0.009, 0.028))
        return mix(c, '5e3820', step(0.70, 0.30, N[:, 1]) * (0.55 + 0.45 * step(0.0, 0.5, N[:, 0])))
    add('parchment', parch, (0.00, T - 0.014, -0.12), (0.42, T + 0.026, 0.29), 0.0060, 1500, parch_paint, 1.0,
        lambda V: (V[:, 1] > T + 0.006) & ((np.abs(plan(V, SH, 0.012) + 0.014) < 0.005) | ((np.floor(V[:, 0] / 0.006) % 5 == 2) & (np.floor(V[:, 2] / 0.006) % 5 == 2))))      # and points all over it, or the shade of the ore makes a star

    # ---------------- a cloth and a wrench hang over the front edge
    def cloth(P):
        x, y = P[:, 0], P[:, 1]
        w = 0.0050 * np.sin(x * 78 + 0.6) + 0.0022 * np.sin(x * 151 + 2.0)
        pts = [(T + 0.004, LZ - 0.009), (T + 0.004, LZ + 0.004), (T - 0.014, LZ + 0.017), (T - 0.13, LZ + 0.022), (T - 0.40, LZ + 0.024)]
        d = np.full(len(P), 9.0, F32)
        for (y0, z0), (y1, z1) in zip(pts[:-1], pts[1:]):
            a, b = np.array([y0, z0]), np.array([y1, z1])
            q = P[:, 1:3] - a
            q = q - np.stack([w * 0, w], 1) * step(T, T - 0.08, y)[:, None]
            t = np.clip(q @ (b - a) / ((b - a) @ (b - a)), 0, 1)
            d = np.minimum(d, np.linalg.norm(q - t[:, None] * (b - a), axis=1))
        left = -0.116 - 0.016 * step(0.415, 0.385, y) - 0.046 * np.exp(-((y - 0.370) / 0.021) ** 2) - 0.048 * np.exp(-((y - 0.252) / 0.021) ** 2) + 0.010 * step(0.225, 0.205, y)
        right = 0.046 + 0.022 * step(T - 0.055, T - 0.005, y)
        hem = 0.180 + 0.044 * np.exp(-((x + 0.014) / 0.025) ** 2) + 0.030 * step(-0.02, 0.04, x) + 0.004 * np.sin(x * 90)
        return smax(d - 0.0085, np.maximum(np.maximum(left - x, x - right), hem - y), 0.005)

    def cloth_paint(P, N):
        c = flat(P, 'ffc48c') * (1 + 0.03 * fbm(P, 14.0, 2, 3))[:, None]
        c = mix(c, 'eaa270', step(T - 0.13, T - 0.26, P[:, 1]))
        c = mix(c, 'fffaf6', step(T - 0.070, T - 0.010, P[:, 1]))
        c = mix(c, 'd9905c', 0.40 * step(0.1, 1.0, -np.sin(P[:, 0] * 78 + 0.6)) * step(T - 0.03, T - 0.10, P[:, 1]))
        return mix(c, 'a0745a', 0.90 * np.maximum(step(-0.100, -0.130, P[:, 0]), 0.7 * step(-0.05, -0.09, P[:, 0]) * step(0.27, 0.22, P[:, 1])) * step(T - 0.05, T - 0.13, P[:, 1]))
    add('cloth', cloth, (-0.21, T - 0.38, LZ - 0.08), (0.09, T + 0.040, LZ + 0.060), 0.0060, 1800, cloth_paint, 1.0)
    wz = LZ + 0.030

    JAW = [((0.206, 0.402, wz), (0.0235, 0.0150, 0.019), 8), ((0.214, 0.434, wz + 0.002), (0.0290, 0.0135, 0.021), -14), ((0.205, 0.464, wz), (0.0215, 0.0145, 0.019), 6), ((0.212, 0.496, wz + 0.003), (0.0300, 0.0140, 0.022), 12),
           ((0.206, T + 0.002, LZ + 0.020), (0.0260, 0.0170, 0.022), -10), ((0.226, T + 0.017, LZ - 0.012), (0.0200, 0.0120, 0.030), 10), ((0.243, T + 0.013, LZ - 0.048), (0.0165, 0.0080, 0.020), -8)]        # the links of the clamp: middle, half sizes, tilt

    def wrench(P):
        P = P - A3(0.011, 0, 0)
        q = P.copy()
        q[:, 2] = wz + (P[:, 2] - wz) * 1.5                                                # flat
        d = tube(q, [(0.210, 0.400, wz), (0.201, 0.300, wz), (0.186, 0.200, wz)], [0.0165, 0.0195, 0.0270], 0.0)
        d = smin(d, cyl(P, (0.182, 0.168, wz - 0.016), (0.184, 0.168, wz + 0.016), 0.0420, 0.010), 0.016)
        d = smax(d, -(np.hypot(P[:, 0] - 0.189, (P[:, 1] - 0.165) / 1.35) - 0.0165), 0.004)
        for (x, y, z), h, a in JAW:
            d = smin(d, box(P, (x, y, z), h, 0.007, rot(0, 0, a)), 0.0035)
        return d

    def wrench_paint(P, N):
        c = iron(P, N, '70635a', '4c3e34', 'a08a78', 12)
        c = mix(c, mix(flat(P, '9c8c70'), 'd4b898', step(0.152, 0.132, P[:, 1])), 0.85 * step(0.300, 0.205, P[:, 1]))
        c = mix(c, '5a4a3c', 0.75 * step(0.10, 0.65, N[:, 0]) * step(0.150, 0.215, P[:, 1]))
        c = mix(c, 'b09a86', 0.50 * step(-0.35, -0.75, N[:, 0]))
        c = mix(c, '3a2a1e', step(0.0205, 0.0165, np.hypot(P[:, 0] - 0.200, (P[:, 1] - 0.165) / 1.35)))
        k = iron(P, N, '3c3334', '1e1614', '5a5254', 13)
        k = mix(k, '9a9090', 0.75 * step(-0.15, -0.70, N[:, 0]) * step(-0.3, 0.3, N[:, 1] + N[:, 2]))                 # worn bright along its left side
        k = mix(k, '2a1c18', 0.85 * step(0.25, 0.75, N[:, 0]))
        for (x0, y0, z0), h, a in JAW[:5]:                                              # dark gaps between the links
            k = mix(k, '1e1411', 0.75 * step(0.0045, 0.0, np.abs((P[:, 1] - y0) + (P[:, 0] - x0) * np.tan(np.radians(-a)) - h[1] - 0.002)) * step(T + 0.004, T - 0.010, P[:, 1]))
        k = mix(k, 'b8a8a4', 0.90 * step(0.020, 0.006, np.linalg.norm(P - A3(0.215, T + 0.006, 0.428), axis=1)))
        return mix(c, k, step(0.375, 0.405, P[:, 1]))
    add('wrench', wrench, (0.10, 0.08, LZ - 0.13), (0.27, T + 0.06, LZ + 0.08), 0.0060, 1500, wrench_paint, 1.0)

    # ---------------- the vise at the right end: a thick dark plate, a strap over the edge of the table, a bent handle
    VX = LX + 0.004

    def plate(P):
        zc, yc = -0.012, 0.424                                                             # outline of the plate, corners rounded in its own plane
        e = np.abs(P[:, [2, 1]] - np.array([zc, yc], F32)) - (np.array([0.152, 0.120], F32) - np.where((P[:, 1] < yc)[:, None], 0.060, 0.022))
        d2 = np.linalg.norm(np.maximum(e, 0), axis=1) + np.minimum(e.max(1), 0) - np.where(P[:, 1] < yc, 0.060, 0.022)
        return smax(d2, ((P[:, 2] - zc) * -0.42 - (P[:, 1] - yc)) * 0.92 - 0.108, 0.03)

    def vise(P):
        d = smax(plate(P), np.abs(P[:, 0] - VX - 0.018) - 0.022, 0.010)
        d = smin(d, box(P, (VX + 0.020, 0.466, -0.208), (0.020, 0.078, 0.027), 0.012), 0.006)          # the strap goes over the edge of the table
        d = smin(d, box(P, (LX - 0.012, T + 0.002, -0.222), (0.042, 0.009, 0.020), 0.008), 0.006)
        d = smin(d, box(P, (VX + 0.022, 0.338, -0.194), (0.022, 0.066, 0.026), 0.018), 0.006)
        return smin(d, box(P, (VX + 0.006, 0.356, -0.238), (0.026, 0.088, 0.032), 0.018), 0.004)

    def vise_paint(P, N):
        c = iron(P, N, 'a8867f', '6a4636', 'a8867a', 14, 0.3)
        c = mix(c, '4e3024', 0.90 * step(0.445, 0.345, P[:, 1] + 0.15 * P[:, 2]) * step(-0.146, -0.136, P[:, 2]))
        c = mix(c, '33241a', 0.94 * step(0.25, 0.65, N[:, 2]))                              # its side towards the front lies in the gap beside the table
        c = mix(c, '84605a', 0.85 * step(-0.040, -0.095, P[:, 2]) * step(-0.150, -0.110, P[:, 2]) * step(0.420, 0.480, P[:, 1]))
        c = mix(c, '4e3428', 0.92 * step(-0.176, -0.190, P[:, 2]) * step(0.392, 0.412, P[:, 1]))        # the strap
        c = mix(c, '988080', 0.90 * step(-0.176, -0.186, P[:, 2]) * step(0.404, 0.386, P[:, 1]))
        c = mix(c, '5a3626', 0.94 * step(-0.212, -0.222, P[:, 2]) * step(0.500, 0.470, P[:, 1]))
        c = mix(c, '1e1715', 0.92 * step(0.55, 0.88, N[:, 1]))
        worn = step(0.026, 0.012, -plate(P)) * step(0.490, 0.505, P[:, 1]) * step(-0.050, -0.030, P[:, 2]) * step(0.158, 0.138, P[:, 2]) * step(0.10, 0.35, N[:, 0])
        return mix(c, 'fff0ea', 0.95 * worn)

    def hook(P):
        x = VX + 0.054
        return tube(P, [(x - 0.030, 0.392, -0.146), (x - 0.004, 0.398, -0.116), (x, 0.413, -0.066), (x, 0.392, -0.028), (x, 0.330, -0.018), (x, 0.282, -0.026), (x - 0.004, 0.252, -0.044)], [0.0135, 0.0135, 0.0140, 0.0140, 0.0135, 0.0130, 0.0120], 0)
    add('vise', vise, (LX - 0.08, 0.24, -0.27), (LX + 0.075, T + 0.03, 0.17), 0.0070, 2600, vise_paint, 1.0,
        lambda V: (V[:, 0] > VX + 0.037) & (np.abs(plate(V) + 0.018) < 0.006))
    add('hook', hook, (LX, 0.21, -0.19), (LX + 0.09, 0.45, 0.00), 0.0060, 700, lambda P, N: mix(iron(P, N, '7c7878', '4e423c', 'a09a9a', 15), '5a5254', 0.3 * step(0.37, 0.31, P[:, 1])), 0.9)
    box_ = [p for p in parts if p.name == 'crate']
    on_top = [p for p in parts if p.name in ('hammer_head', 'ore0')]
    wood = [p for p in parts if p.name in ('pot', 'roll0', 'roll1', 'roll2', 'roll4')]
    handle = [p for p in parts if p.name == 'hammer_handle']
    sheet = [p for p in parts if p.name == 'parchment']
    at_front = [p for p in parts if p.name in ('cloth', 'wrench')]

    def contact(P, who, reach, drift):
        """1 where the wood touches one of the things, 0 at the distance reach. drift: how much further it goes along the table, to the side where the shade falls."""
        k = np.zeros(len(P), F32)
        for p in who:
            m = np.flatnonzero(((P > np.asarray(p.lo) - reach) & (P < np.asarray(p.hi) + A3(drift, 0, 0) + reach)).all(1))
            if len(m):
                d = np.minimum(p.f(P[m]), np.minimum(p.f(P[m] - A3(drift / 2, 0, 0)) + 0.15 * reach, p.f(P[m] - A3(drift, 0, 0)) + 0.35 * reach))
                k[m] = np.maximum(k[m], step(reach, 0.0, d))
        return k

    # ---------------- the table
    def crack(P):
        """The board in the middle is split at its right end."""
        return np.hypot(P[:, 2] - 0.102 - 0.028 * step(0.385, 0.450, P[:, 0]), np.maximum(0.385 - P[:, 0], 0))

    def slab(P):
        d = box(P, (0.004, TOP - TH / 2, 0), (LX + 0.004, TH / 2, LZ), 0.024)
        d = smax(d, -0.0650 * (P[:, 0] + LX) - 0.9979 * (P[:, 2] + 0.338), 0.030)               # the painted far edge is not quite parallel to the front
        for z in SEAMS:
            d = smax(d, -box(P, (0, TOP + 0.006, z), (LX + 0.1, 0.012, 0.0050), 0.002), 0.007)
        edge = step(0.050, 0.010, np.minimum(np.minimum(LX + 0.004 - np.abs(P[:, 0] - 0.004), LZ - np.abs(P[:, 2])), 9.0)) * step(0.040, 0.010, TOP - P[:, 1])
        return d + 0.0030 * noise(P * A3(3, 8, 8), 1.0, 3) + edge * (0.0030 * noise(P, 26.0, 15) + 0.0110 * step(0.42, 0.75, noise(P, 13.0, 16)))                # small nicks along the rim

    def slab_paint(P, N):
        k = np.where(P[:, 2] < SEAMS[0], 1, np.where(P[:, 2] < SEAMS[1], 2, 3))
        up = step(0.35, 0.80, N[:, 1])
        end = step(0.35, 0.80, N[:, 0])
        G = P + (k * 3.7)[:, None]
        side = mix(grain(G, 'a65c33', '7c3c1c', 'bc7444', 0, 11, 0.8, 0.40), 'c87850', 0.60 * end)
        c = mix(side, grain(G, 'b86540', '9c4c2c', 'c87b53', 0, 11, 0.8, 0.32), up)
        c = mix(c, '8a4c2a', 0.80 * (1 - up) * step(-0.24, -0.40, P[:, 0]))
        c = mix(c, '4a2412', 0.80 * step(TOP - TH + 0.030, TOP - TH + 0.010, P[:, 1]) * step(-0.12, -0.28, P[:, 0]) * step(0.4, 0.8, N[:, 2]))
        c = mix(c, 'd07a4c', 0.65 * step(0.4, 0.8, N[:, 2]) * step(-0.05, 0.05, P[:, 0]) * step(0.34, 0.20, P[:, 0]))
        c = brush(c, G, 0, 11, 0.18)
        rim = np.minimum(LX + 0.004 - np.abs(P[:, 0] - 0.004), LZ - P[:, 2])
        c = mix(c, 'd67c50', 0.45 * up * step(0.060, 0.012, rim))
        c = mix(c, 'f09c6c', 0.60 * up * step(0.040, 0.012, LZ - P[:, 2]) * step(0.05, -0.15, P[:, 0]))                               # worn lighter along the edges
        seam = np.minimum(np.abs(P[:, 2] - SEAMS[0]), np.abs(P[:, 2] - SEAMS[1]))
        c = mix(c, 'f0b07c', 0.55 * edges(N) * step(0.72, 0.60, N[:, 0]) * step(0.030, 0.020, rim))
        c = mix(c, '6d3416', 0.75 * step(0.015, 0.004, seam) * step(0.2, 0.6, np.abs(N[:, 1]) + np.abs(N[:, 0])) * np.where(P[:, 2] > 0, 0.45 + 0.55 * step(-0.10, 0.10, P[:, 0]), 1.0))
        c = mix(c, '7a3c1c', 0.60 * step(0.010, 0.002, np.abs(P[:, 2] - SEAMS[0] - 0.020 - 0.030 * np.sin(np.clip((P[:, 0] + 0.05) / 0.50, 0, 1) * np.pi))) * step(-0.05, 0.05, P[:, 0]) * step(0.49, 0.40, P[:, 0]) * step(0.3, 0.8, N[:, 1]))
        r = np.hypot((P[:, 1] - TOP + 0.05) * 1.0, (P[:, 2] - np.round(P[:, 2] / 0.27) * 0.27))
        c = mix(c, '7d431c', 0.25 * step(0.8, 0.95, np.abs(N[:, 0])) * (0.5 + 0.5 * np.sin(r * 190)))
        c = mix(c, '3c2418', 0.85 * step(0.016 + 0.010 * step(0.42, 0.47, P[:, 0]), 0.003, crack(P)) * step(0.3, 0.6, N[:, 1]))
        c = mix(c, '42271a', 0.90 * np.max([contact(P, box_, 0.050, 0.024), contact(P, on_top, 0.032, 0.024), contact(P, wood, 0.007, 0.010), contact(P, handle, 0.022, 0.016), contact(P, sheet, 0.020, 0.034)], axis=0) * step(0.3, 0.8, N[:, 1]))
        c = mix(c, '2a1a13', 0.92 * step(1.0, 0.45, np.hypot((P[:, 0] - 0.388) / 0.031, (P[:, 2] - 0.096) / 0.060)) * step(0.3, 0.8, N[:, 1]))     # shade of the ore beside the sheet
        pool = step(0.285, 0.300, P[:, 0]) * step(0.455, 0.400, P[:, 0]) * step(-0.225, -0.262, P[:, 2]) * step(0.3, 0.8, N[:, 1])
        c = mix(c, '5a4636', 0.92 * pool)
        c = mix(c, '9a4e30', 0.75 * step(0.42, 0.46, P[:, 0]) * step(-0.20, -0.30, P[:, 2]) * step(0.3, 0.8, N[:, 1]))                                                      # the corner behind the crate
        c = mix(c, '3e281c', 0.80 * step(0.270, 0.300, P[:, 0]) * step(0.012, 0.003, np.abs(P[:, 2] + 0.246)) * step(0.3, 0.8, N[:, 1]))
        c = mix(c, '2e1a10', 0.5 * contact(P, sheet, 0.012, 0.034) * step(0.3, 0.8, N[:, 1]))
        return mix(c, '3a1c0e', 0.95 * contact(P, at_front, 0.036, 0.038) * step(T - 0.004, T - 0.028, P[:, 1]))
    add('slab', slab, (-LX - 0.02, TOP - TH - 0.02, -LZ - 0.02), (LX + 0.02, TOP + 0.02, LZ + 0.02), 0.0100, 2600, slab_paint, 1.1)

    # legs: middle and half sizes of each, in the order left, front, right, far
    LEGS = [((-0.387, 0.279), (0.071, 0.071)), ((0.390, 0.281), (0.071, 0.068)), ((0.402, -0.290), (0.046, 0.066)), ((-0.375, -0.262), (0.066, 0.064))]
    PEG = (0.198, 0.176, 0.0, 0.19)                                                       # height of the peg hole
    DEEP = '22170e'                                                                       # what lies under the table: no light gets there
    for i, ((x0, z0), (hx_, hz_)) in enumerate(LEGS):
        sx, sz = np.sign(x0), np.sign(z0)

        def leg(P, x0=x0, z0=z0, hx_=hx_, hz_=hz_, sz=sz, i=i):
            d = box(P, (x0, (TOP - TH) / 2, z0), (hx_, (TOP - TH) / 2 + 0.01, hz_), 0.016)
            if i != 2:
                d = smax(d, -cyl(P, (x0, PEG[i], z0 + sz * (hz_ + 0.02)), (x0, PEG[i], z0 + sz * (hz_ - 0.012)), 0.0165), 0.005)
            return d + 0.003 * noise(P * A3(9, 3, 9), 1.0, 7) + 0.0070 * step(0.45, 0.80, noise(P + 1.7 * i, 15.0, 17)) * step(0.016, 0.004, np.abs(np.abs(P[:, 0] - x0) - hx_)) * step(0.016, 0.004, np.abs(np.abs(P[:, 2] - z0) - hz_))

        def leg_paint(P, N, x0=x0, z0=z0, hx_=hx_, hz_=hz_, sx=sx, sz=sz, i=i):
            c = grain(P + i * 2.3, ('b0683c', '9e5c34', '9e5c36', 'a45e36')[i], '7c401e', 'c88458', 1, 21 + i, 0.8, 0.42)
            c = mix(c, 'bc6c46', 0.7 * step(0.35, 0.80, N[:, 0]) * (0.4 if i == 2 else 1.0))
            c = brush(c, P + i * 2.3, 1, 21 + i, 0.20) * (0.86 if i == 1 else 1.0)
            r = np.hypot(P[:, 0] - x0, P[:, 1] - PEG[i])
            if i != 2:
                c = mix(c, '3a1c0b', step(0.024, 0.016, r) * step(0.5, 0.8, np.abs(N[:, 2]) + 0.5 * (np.abs(P[:, 2]) < abs(z0) + hz_ - 0.004)))
            c = mix(c, 'd99465', 0.45 * edges(N))
            c = mix(c, 'd67c4a', 0.75 * step(0.12, 0.24, P[:, 1]) * step(0.35, 0.80, N[:, 2])) if i == 0 else c
            c = mix(c, '4a2412', 0.45 * step(TOP - TH - 0.040, TOP - TH, P[:, 1]))
            c = mix(c, '3e1c0c', 0.90 * step(TOP - TH - 0.120, TOP - TH - 0.015, P[:, 1]) * step(0.35, 0.80, sz * N[:, 2]))
            inner = np.maximum(step(0.30, 0.75, -sx * N[:, 0]), step(0.30, 0.75, -sz * N[:, 2]))
            c = mix(c, '8a4e28', 0.9 * inner) if i == 0 else mix(c, DEEP, 0.92 * inner)
            c = mix(c, '8a4e2a', 0.45 * step(0.24, 0.08, P[:, 1]) * step(0.4, 0.8, N[:, 2])) if i == 1 else c
            c = mix(c, '5a3018', 0.75 * step(0.14, 0.23, P[:, 1]) * step(0.4, 0.8, N[:, 0])) if i == 2 else c
            return mix(c, '4a2814', 0.45 * step(0.030, 0.0, P[:, 1]))
        add(f'leg{i}', leg, (x0 - hx_ - 0.03, -0.01, z0 - hz_ - 0.03), (x0 + hx_ + 0.03, TOP - TH + 0.03, z0 + hz_ + 0.03), 0.0100, 700, leg_paint, 0.9)
    lx, lz = 0.387, 0.279
    for i, (a, b) in enumerate((((-lx, 0.212, lz), (lx, 0.212, lz)), ((-lx, 0.212, -lz + 0.02), (lx, 0.212, -lz)), ((lx, 0.137, -lz), (lx, 0.137, lz)), ((-lx, 0.067, -lz), (-lx, 0.067, lz)))):
        a, b = np.array(a), np.array(b)
        hf = np.abs(b - a) / 2 + np.array([0.0, 0.040, 0.0]) + np.where(np.abs(b - a) < 0.03, 0.026, 0) * np.array([1, 0, 1])
        out = (A3(0, 0, 1), A3(0, 0, -1), A3(1, 0, 0), A3(-1, 0, 0))[i]

        def rail_paint(P, N, i=i, out=out, m=(a + b) / 2):
            c = grain(P, ('7a4a2a', '7a4a2a', 'a26444', '8a5230')[i], '5a3218', 'b07850', 0 if i < 2 else 2, 31 + i, 0.8, 0.45)
            c = brush(c, P, 0 if i < 2 else 2, 31 + i, 0.14)
            c = mix(c, '3e2412', 0.75 * (step(-0.010, 0.040, P[:, 1] - m[1]) if i != 2 else step(0.4, 0.8, N[:, 1])))      # shade of the table top
            c = mix(c, '2a150a', 0.85 * step(0.028, -0.004, P[:, 0])) if i == 0 else c
            return mix(c, DEEP if i != 3 else '38200f', 0.92 * np.maximum(step(0.5, -0.2, N @ out), step(0.5, 0.8, N[:, 1])))
        add(f'rail{i}', lambda P, c=(a + b) / 2, hf=hf: box(P, c, hf, 0.012), (a + b) / 2 - hf - 0.02, (a + b) / 2 + hf + 0.02, 0.0095, 300, rail_paint, 0.7)

    # a shelf between the rails, brown in the shade
    def shelf_paint(P, N):
        c = brush(mix(flat(P, '1c1008'), '38261a', step(0.0, 0.25, P[:, 0])), P, 0, 37, 0.16)
        c = mix(c, '6a4e36', 0.70 * np.exp(-(((P[:, 0] - 0.24) / 0.07) ** 2 + ((P[:, 2] + 0.22) / 0.05) ** 2)))                        # a little light comes in from behind
        return mix(c, '1c110a', 0.8 * np.maximum(step(0.010, 0.003, np.abs(np.mod(P[:, 2], 0.19) - 0.095)), step(0.4, -0.2, N[:, 1])))
    add('shelf', lambda P: box(P, (0.003, 0.142, -0.005), (0.366, 0.013, 0.282), 0.006), (-0.39, 0.11, -0.31), (0.40, 0.18, 0.30), 0.0110, 300, shelf_paint, 0.5)

    build(parts, hide_depth=0.005, log=lambda s: print(f'{time.time() - t0:5.1f}s bench', s))
    finish('bench', parts, 1024, reach=0.12, rough=0.78, tint=(0.46, 0.30, 0.22))


# ---------------------------------------------------------------- boulder
class Drawing:
    """The key picture's camera for a prop that stands at pos: the painting pixel of a place, and drawings in those pixels laid on the prop."""
    CAM, PITCH, F = np.array([0.6822917, 11.1113517, 12.9106226]), np.radians(38), 635 / np.tan(np.radians(11))
    X, Y, Z = np.array([1.0, 0, 0]), np.array([0, np.cos(PITCH), -np.sin(PITCH)]), np.array([0, np.sin(PITCH), np.cos(PITCH)])

    def __init__(self, pos, scale):
        self.pos, self.scale = np.array(pos, float), scale
        self.k = self.F / float((self.CAM - self.pos) @ self.Z) * scale                    # painting pixels per metre of the model

    def at(self, P):
        w = self.pos + np.asarray(P, float) * self.scale - self.CAM
        z = -(w @ self.Z)
        return 1024 + self.F * (w @ self.X) / z, 635 - self.F * (w @ self.Y) / z

    def dist(self, polys, x, y):
        """Distance to the edge of the drawn shapes in metres of the model, positive inside."""
        out = np.full(len(x), -1e9)
        for q in polys:
            q = np.asarray(q, float)
            d, odd = np.full(len(x), 1e18), np.zeros(len(x), bool)
            for (ax, ay), (bx, by) in zip(q, np.roll(q, -1, 0)):
                ex, ey = bx - ax, by - ay
                t = np.clip(((x - ax) * ex + (y - ay) * ey) / max(ex * ex + ey * ey, 1e-9), 0, 1)
                d = np.minimum(d, (x - ax - t * ex) ** 2 + (y - ay - t * ey) ** 2)
                odd ^= ((ay > y) != (by > y)) & (x < ex * (y - ay) / np.where(by == ay, 1e-9, ey) + ax)
            out = np.maximum(out, np.where(odd, 1, -1) * np.sqrt(d))
        return (out / self.k).astype(F32)


def glow(j, key, x, y):
    """The light that was read on the coarse grid of the file j, soft between its places: a factor for red, green and blue at the pixels x, y of the painting."""
    x0, y0, s, nx, ny = j['grid']
    g = (np.frombuffer(bytes.fromhex(j[key]), np.uint8).reshape(ny, nx, 3).astype(float) - 128) / 48
    out = 0
    fx, fy = np.clip((np.asarray(x, float) - x0) / s, 0, nx - 1), np.clip((np.asarray(y, float) - y0) / s, 0, ny - 1)
    i, k = np.rint(fx).astype(int), np.rint(fy).astype(int)
    w = lambda t: (0.5 * (0.5 - t) ** 2, 0.75 - t ** 2, 0.5 * (0.5 + t) ** 2)
    for a, u in zip((-1, 0, 1), w(fx - i)):
        for b, v in zip((-1, 0, 1), w(fy - k)):
            out = out + g[np.clip(k + b, 0, ny - 1), np.clip(i + a, 0, nx - 1)] * (u * v)[:, None]
    return 2.0 ** out


def boulder():
    """A low mossy boulder that grows out of moss and grass. Outline, moss, the light faces of the stone and the plants at its foot are traced from the painting, in its pixels (moss_boulder.json)."""
    D = Drawing((2.2596, 0, -0.8024), 1.13)
    S = Sight(at=(2.2596, 0.0, -0.8024), yaw=0.0, scale=1.13, lean=0.0)
    READ = traced('moss_boulder.json')
    edge = np.array([(1234, 705), (1230.5, 690), (1229.5, 664), (1233, 652), (1240, 645), (1247, 633), (1255, 622), (1262, 615.5), (1270, 610.5), (1280, 605), (1290, 600), (1300, 596.5), (1310, 594), (1318, 593), (1330, 594), (1340, 596),
                     (1350, 599.5), (1360, 604.5), (1367, 609), (1374, 616), (1380, 624), (1386, 634), (1391, 642), (1396, 651), (1400, 661), (1403, 673), (1404.5, 685), (1402, 697), (1396, 709), (1381, 720), (1355, 727), (1325, 728), (1295, 725),
                     (1272, 719), (1255, 711), (1240, 706)], float)
    cap = [(1200, 560), (1200, 636), (1238, 640), (1243, 643), (1246, 649), (1249.5, 654.5), (1254, 656), (1258.5, 651), (1261.5, 645), (1265.5, 638), (1270.5, 633), (1277, 632.5), (1282, 635), (1286, 639.5), (1293, 641.5), (1300, 642), (1303.5, 643.5),
           (1305, 649), (1301, 654), (1308, 661), (1313, 656.5), (1318, 653.5), (1324, 655.5), (1331, 660.5), (1338, 663.5), (1344, 663), (1348, 659), (1350, 652.5), (1354, 648.5), (1360, 650), (1365, 649), (1369, 644.5), (1374, 641.5), (1381, 642), (1388, 645),
           (1394, 650), (1430, 650), (1430, 560)]
    stripe = [(1316, 646), (1305, 649), (1298, 655), (1290, 661.5), (1283, 667), (1276, 673), (1270, 678.5), (1263, 684), (1256, 689.5), (1251, 695), (1247, 701), (1244.5, 708), (1246, 760), (1283, 760), (1283, 726), (1285, 713), (1289, 702.5), (1294.5, 693),
              (1300.5, 684.5), (1303, 677), (1304, 669), (1308, 661.5), (1314, 655.5), (1322, 650)]
    patch_ = [(1344, 770), (1344.5, 714), (1347.5, 706), (1353, 701), (1361, 699), (1369, 696.5), (1377, 691), (1383, 687.5), (1385.5, 683.5), (1389, 683.5), (1391, 688), (1390.5, 695), (1389, 703), (1389, 713), (1390, 770)]
    tongue = [(1351, 712), (1351.5, 690), (1352.5, 679), (1355.5, 674), (1359.5, 675), (1363, 683), (1365, 696), (1366, 712)]
    light_ = [[(1215, 640), (1243, 643), (1254, 660), (1271, 631), (1286, 642), (1303, 646), (1296, 652), (1280, 657), (1266, 662), (1254, 669), (1246, 679), (1241, 690), (1238, 702), (1215, 702)],
              [(1305, 668), (1311, 660), (1320, 654), (1330, 659), (1342, 664), (1348, 660), (1344, 668), (1336, 676), (1328, 682), (1321, 690), (1317, 690), (1312, 683), (1308, 677)]]
    C = np.array([0.0, 0.10, 0.0])
    cx, cy = (float(v[0]) for v in D.at(C[None]))
    ang = np.linspace(-np.pi, np.pi, 361)
    rad = np.zeros(361)
    for i, t in enumerate(ang):                                                      # how far the outline lies from the middle in every direction
        u = np.array([np.cos(t), -np.sin(t)])
        for a, b in zip(edge - [cx, cy], np.roll(edge, -1, 0) - [cx, cy]):
            m = np.linalg.det(np.stack([u, a - b]))
            if abs(m) > 1e-9:
                r, w = np.linalg.solve(np.stack([u, a - b], 1), a)
                if r > 0 and -1e-9 <= w <= 1 + 1e-9:
                    rad[i] = max(rad[i], r)
    rad = np.convolve(np.r_[rad[-6:-1], rad, rad[1:6]], np.ones(5) / 5, 'same')[5:-5] / D.k
    deg = np.degrees(ang)
    rad = rad - 0.0190 * step(10, 26, deg) * step(166, 150, deg)                       # the moss lies on the stone
    cuts = [(unit3(n), o) for n, o in (((-0.50, 0.10, 0.86), 0.93), ((0.16, 0.10, 1.0), 0.93), ((0.62, 0.25, 0.70), 0.94), ((-0.10, 0.80, 0.55), 0.95), ((-0.55, 0.55, -0.6), 0.92), ((0.5, 0.5, -0.7), 0.92), ((0.0, 0.0, -1.0), 0.91))]

    def place(P):
        """Painting pixels, and the place inside the outline: width, height, depth towards the viewer, 1 at the edge."""
        x, y = D.at(P)
        u, v = (x - cx) / D.k, (cy - y) / D.k
        r = np.interp(np.arctan2(v, u), ang, rad)
        t = (np.asarray(P, float) - C) @ D.Z - 0.105 - 0.19 * step(-0.02, 0.38, u)              # it bulges towards the viewer, most on the right, where the smith's boot stands behind it
        return x, y, u / r, v / r, np.where(t > 0, t / 0.285, t / 0.21)

    # on the left the stone falls away in two flat faces that still look into the sun, as painted: a place on the face, where it looks, how round its edge is
    LEFT = [(C + ((px - cx) * D.X - (py - cy) * D.Y) / D.k + t * D.Z, unit3(n), k) for px, py, t, n, k in ((1226, 680, 0.105, (-0.78, 0.44, 0.45), 0.030), (1227.5, 697, 0.105, (-0.84, 0.30, 0.45), 0.025))]

    # the broken edges of the stone: a light line where two faces meet, a dark one beside it (pixels of the painting: x, y, half width, strength)
    RIDGES = [[(1233, 694, 1.8, 0.3), (1233.5, 677, 2.2, 0.7), (1239, 668, 2.2, 1.0), (1249, 662, 2.2, 1.0), (1258, 656.5, 2.2, 0.9), (1264.5, 648, 2.2, 0.8), (1269, 639, 2, 0.4)],
              [(1239, 696, 2.4, -0.5), (1243, 681, 2.6, -0.8), (1252, 670, 2.8, -0.8), (1267, 663.5, 3, -0.8), (1281, 656, 3, -0.7), (1292, 650, 2.5, -0.5)],
              [(1308, 676, 2.2, 0.5), (1307.5, 667, 2.4, 1.0), (1313, 659, 2.2, 1.0), (1319, 655.5, 2, 0.6)], [(1312.5, 681, 1.8, 0.6), (1318, 689, 1.9, 1.0), (1326, 683, 1.9, 1.0), (1336, 673.5, 1.9, 0.9), (1346, 663, 1.9, 0.7), (1351, 656, 1.8, 0.4)],
              [(1310, 686, 2, -0.5), (1319, 695, 2.4, -0.9), (1330, 687, 2.4, -0.9), (1341, 676.5, 2.4, -0.8), (1351, 666, 2.4, -0.5)], [(1354, 648, 2.0, -0.4), (1363, 655.5, 2.2, -1.0), (1374, 662, 2.2, -1.0), (1383, 669, 2.4, -0.6)],
              [(1348, 655, 2.2, 0.6), (1356, 654, 2.4, 0.6), (1367, 662, 2.6, 0.6), (1378, 669, 2.6, 0.4)], [(1369, 650, 2.2, 0.6), (1379, 656.5, 2.2, 0.8), (1388, 664, 2.2, 0.6)], [(1392, 648, 2.0, 0.6), (1397, 660, 2.2, 0.9), (1400, 675, 2.2, 0.8), (1400, 690, 2.2, 0.4)]]

    def rock(P):
        x, y, a, b, t = place(P)
        q = np.stack([a, b, t], 1)
        d = (np.abs(np.hypot(a, b)) ** 2.3 + np.abs(t) ** 2.3) ** (1 / 2.3) - 1
        w = q @ np.stack([D.X, D.Y, D.Z])
        for n, o in cuts:
            d = smax(d, w @ n - o, 0.060)
        foot = smax(ellipsoid(P, (-0.055, -0.02, -0.050), (0.375, 0.375, 0.320)), (np.hypot(a, b) - 0.985) * 0.33, 0.04)      # it stands broad on the ground, behind what the painting shows
        d = smin(d * 0.33, foot.astype(F32), 0.070) + 0.0030 * noise(P, 9.0, 3) + 0.0012 * noise(P, 24.0, 4)
        d = smax(d, ((P[:, 2] - 0.216) * 0.9277 - (P[:, 0] + 0.074) * 0.3733 - 0.32 * P[:, 1]) / 1.05, 0.045)       # two pebbles lie in front of it on the ground, at its left foot
        for o, n, k in LEFT:
            d = smax(d, ((np.asarray(P, float) - o) @ n).astype(F32), k)
        return (d - (0.0050 * step(-0.012, 0.012, D.dist(light_[:1], x, y)) + 0.0060 * step(-0.007, 0.007, D.dist(light_[1:], x, y)) + 0.0022 * np.clip(strokes(np.stack([x, y], 1), RIDGES), -1, 1)) * step(-0.1, 0.1, t)).astype(F32)           # the lit faces stand a little proud of the darker ones

    ground = lambda x, y: np.linalg.solve(np.array([[D.Y @ [0, 0, 1], 0], [0, 1]]), [(cy - y) / D.k + C @ D.Y, 0])[0]                                  # how far in front a painted pixel of the ground lies
    spot = lambda x, y: np.array([(x - cx) / D.k, 0.0, ground(x, y)]) if x > 9 else np.array([x, 0.0, y])          # by painting pixel, or by place where the painting does not show it
    # the hills and the dark dots of the moss, on a fine grid of painting pixels
    gx, gy = np.arange(1190, 1420, 0.5), np.arange(580, 750, 0.5)
    hills = np.zeros((len(gy), len(gx)))
    for x, y, r, a in READ['dots']:
        hills += np.clip(a / 15, -1.3, 1.0) * np.exp(-((gx[None] - x) ** 2 + (gy[:, None] - y) ** 2) / r ** 2)

    def relief(P, x, y, t):
        """Small hills (above 0) and hollows of the moss: where the painting shows them, and free ones on the far side."""
        fx, fy = np.clip((x - 1190) * 2, 0, len(gx) - 1.01), np.clip((y - 580) * 2, 0, len(gy) - 1.01)
        i, j = fx.astype(int), fy.astype(int)
        a, b = fx - i, fy - j
        f = (hills[j, i] * (1 - a) + hills[j, i + 1] * a) * (1 - b) + (hills[j + 1, i] * (1 - a) + hills[j + 1, i + 1] * a) * b
        return lerp(0.9 * noise(P, 24.0, 61) + 0.5 * noise(P, 47.0, 62), f, step(-0.25, 0.0, t)) + 0.50 * noise(P, 58.0, 63)

    def fields(P):
        """How far a place lies inside the moss (metres of the model): cap with the stripe, and the soft patch at the lower right. Their edges are frayed."""
        x, y, a, b, t = place(P)
        fray = 0.0150 * noise(P, 29.0, 16) + 0.0130 * noise(P, 60.0, 18)
        w = 0.6 * noise(P, 26.0, 15)
        front = np.maximum(D.dist([cap], x + w, y + 0.8 * w), D.dist([stripe], x + w, y + 0.8 * w)) + 0.80 * fray
        back = 0.8 * (P[:, 1] - 0.215 - 0.24 * step(0.20, 0.36, P[:, 0])) + 0.035 * noise(P, 7.0, 21) + 0.010 * noise(P, 24.0, 22)
        k = step(-0.30, -0.02, t)
        return lerp(back, front, k), D.dist([patch_], x, y) + 1.2 * fray - 0.3 * (1 - k), D.dist([tongue], x, y) + 1.2 * fray - 0.3 * (1 - k), x, y, t
    # low cushions of moss that touch the stone: place on the ground, half width, height and depth. As painted
    CUSHIONS = [(spot(x, y), (w, h, z)) for x, y, w, h, z in ((1271.5, 716, 0.066, 0.058, 0.046), (1272, 722, 0.030, 0.050, 0.026), (1266, 723.5, 0.030, 0.030, 0.022), (1282, 723.5, 0.042, 0.040, 0.026), (1352, 721.5, 0.085, 0.036, 0.074),
                                                              (1374, 717, 0.085, 0.034, 0.078), (1319, 738, 0.044, 0.016, 0.026), (1226, 702, 0.040, 0.052, 0.028))]

    def moss(P):
        m, p, _, x, y, t = fields(P)
        r = rock(P)
        d = smax(r - 0.0022 * step(-0.003, 0.004, m) - 0.0192 * step(-0.006, 0.085, m), -m * 0.60, 0.005)
        d = smin(d, smax(r - 0.0012 * step(-0.003, 0.004, p) - 0.0100 * step(0.0, 0.090, p), -p * 0.60, 0.005), 0.008)
        for c, s in CUSHIONS:
            d = smin(d, ellipsoid(P, c, s).astype(F32) + 0.004 * noise(P, 30.0, 29) + 0.0025 * noise(P, 68.0, 30), 0.030)
        near = np.abs(d) < 0.03
        d = d.copy()
        k = P[near]
        d[near] += -0.0058 * np.clip(relief(k, x[near], y[near], t[near]), -1.4, 1.3) * step(0.002, 0.030, np.maximum(m, p)[near]) + 0.0011 * noise(k, 74.0, 7)
        return d.astype(F32)

    sun = np.array([-0.5783, 0.7314, -0.3614])

    def lit(c, key, x, y, k, N, bumps, rest):
        """The paint under the light that was read from the painting. The edge of the sunlight is sharper than that coarse net, so what sun and sky give at this place is taken out first:
        its colour always, its brightness only as far as bumps allows (0: all of it, 1: none, the small hills keep their light and shade).
        rest: the same for the far side, which the painting does not show, so that no seam runs over the top."""
        f = A3(1.0, 0.9, 0.7) / (A3(0.335, 0.39, 0.30) + A3(0.235, 0.30, 0.28) * np.maximum(N[:, 1:2], -0.4) + A3(3.14, 2.32, 1.46) * np.maximum(N @ sun, 0)[:, None])
        f = f * np.exp(-bumps * np.log(f).mean(1, keepdims=True))
        c = srgb_to_linear(np.clip(c, 0, 1)) * lerp(np.asarray(rest)[None], f * glow(READ, key, x, y), k[:, None])
        return linear_to_srgb(c * np.minimum(1, 0.9 / np.maximum(c.max(1, keepdims=True), 1e-6)))

    def rock_paint(P, N):
        m, p, q, x, y, t = fields(P)
        k = np.maximum(step(-0.1, 0.1, t), step(-0.05, 0.25, N @ D.Z) * step(-0.70, -0.40, t))                                 # what looks at the viewer and is not hidden behind the front
        c = flat(P, '867c77') * (1 + 0.07 * fbm(P, 6.0, 3, 2) + 0.05 * fbm(P, 28.0, 2, 3) + 0.04 * noise(P, 90.0, 24))[:, None]
        c = mix(c, 'b9ab9e', 0.70 * step(-0.010, 0.010, D.dist(light_[:1], x, y)) * k)
        c = mix(c, 'b9ab9e', 0.70 * step(-0.006, 0.006, D.dist(light_[1:], x, y)) * k)
        c = c * np.exp(0.17 * np.clip(strokes(np.stack([x, y], 1), RIDGES), -1.2, 1.2) * k)[:, None]
        c = mix(c, '3c3a1c', 0.45 * step(-0.026, 0.002, m))                                               # soft shade and green dust below the edge of the moss
        c = mix(c, '6a6a1e', 0.85 * np.maximum(step(-0.040, 0.012, p + 0.012 * noise(P, 60.0, 26)), 0.80 * step(-0.022, 0.030, q + 0.014 * noise(P, 55.0, 27))))      # the patch at the lower right begins as a green breath on the stone
        c = lit(c, 'rock', x, y, k, N, 0.0, (1.0, 1.0, 1.0))
        return mix(c, '2c2814', 0.85 * np.exp(-((x - 1307.3) ** 2 + (y - 645.3) ** 2) / 3.4 ** 2) * k)                 # the small dark hole where the stripe begins

    def moss_paint(P, N):
        m, p, _, x, y, t = fields(P)
        k = np.maximum(step(-0.1, 0.1, t), step(-0.05, 0.25, N @ D.Z) * step(-0.70, -0.40, t))                                 # what looks at the viewer and is not hidden behind the front
        up = 0.5 + 0.5 * N[:, 1]
        c = flat(P, '86851f')
        c = mix(c, 'bdb03a', 0.60 * step(1345, 1250, x + 0.9 * (y - 620)) * step(690, 640, y))              # light at the top on the left
        c = mix(c, '5c6a1a', 0.55 * step(1335, 1385, x))                                                 # the far side lies in the shade
        c = mix(c, '3f4d12', 0.45 * step(0.45, 0.12, up))
        r = np.clip(relief(P, x, y, t), -1.4, 1.3)
        c = c * np.exp(0.30 * r - 0.10 * step(0.012, 0.0, np.maximum(m, p)))[:, None] ** A3(1.0, 0.95, 1.25)                  # light hills, dark dots, a slightly darker fringe
        c = c * (1 + 0.17 * fbm(P, 64.0, 2, 10) + 0.08 * noise(P, 130.0, 11))[:, None]
        return lit(c, 'moss', x, y, k, N, 0.7, (1.2, 0.95, 3.2))
    lo, hi = A3(-0.47, -0.05, -0.38), A3(0.47, 0.58, 0.58)
    # the light chip that lies on the moss: under the painted pixel (1351, 625)
    s = C + ((1347.5 - cx) * D.X - (628 - cy) * D.Y) / D.k + np.linspace(0.8, -0.2, 1001)[:, None] * D.Z
    s = s[np.argmax(moss(s.astype(F32)) < 0)] - 0.004 * D.Z
    parts = [Part('rock', rock, lo, hi, 0.0110, 5200, rock_paint, texel=1.0, keep=lambda V: V[:, 1] > -0.03),
             Part('moss', moss, lo, hi, 0.0065, 21000, moss_paint, texel=1.0, keep=lambda V: V[:, 1] > -0.03),
             Part('chip', lambda P: ellipsoid(P, s, (0.040, 0.013, 0.027), rot(34, 0, -26)) + 0.004 * noise(P, 34.0, 41), s - 0.05, s + 0.05, 0.0055, 160, lambda P, N: mix(flat(P, 'bdb693'), '8f8a63', 0.6 * step(0.1, -0.5, N[:, 1])))]
    build(parts, hide_depth=0.020, log=lambda s: print(f'{time.time() - t0:5.1f}s boulder', s))
    print('solid parts', *(len(q.T) for q in parts))
    parts[0].strength, parts[1].strength = 0.25, 0.35                                    # little contact shade of its own: the light read from the painting has it already
    # the sun grazes the front of the stone: where its light ends, the stored normals turn away from it softly, so that no hard line of shadow lies across stone and moss
    G = union(parts)
    for q in parts[:2]:
        near = np.min([G((q.V + 0.012 * q.N + sun * h).astype(F32)) for h in np.linspace(0.012, 0.42, 18)], 0)
        seen = step(-0.004, 0.012, near) * step(0.0, 0.12, q.N @ sun)
        soft = np.empty(len(q.V))
        for i in range(0, len(q.V), 500):
            w = np.exp(-((q.V[i:i + 500, None] - q.V[None]) ** 2).sum(2) / 0.045 ** 2)
            soft[i:i + 500] = (w @ seen) / w.sum(1)
        N = q.N - sun * (np.maximum(q.N @ sun, 0) * (1 - step(0.45, 1.0, soft)))[:, None]
        N /= np.linalg.norm(N, axis=1, keepdims=True)
        x, y = D.at(q.V)
        k = (0.85 * step(1290, 1246, x) * step(722, 702, y) * (1 - step(0.55, 1.0, soft)))[:, None]
        N = N * (1 - k) + np.array([0.619, 0.681, 0.387]) * k                                            # the left foot is pale in the painting: it takes its light from the sky, across the sun
        q.N = (N / np.linalg.norm(N, axis=1, keepdims=True)).astype(F32)
    # small soft plants, leaf by leaf as painted: a tuft half behind the stone on the left, a bud beside the right pebble
    B = Bunch()
    rng = np.random.default_rng(3)
    # more blades: the spray at the left, and loose grass that runs out over the sand at the left foot (on the ground: S)
    MORE = [extra_leaf(n, at, a, b, w, d, e, (0, 0), c, f) for n, at, a, b, w, d, e, c, f in (
        ('E1', 'T', (1229, 690), (1223, 660), 7, 0.004, 0.010, '8c8c20', 'b0a840'), ('E2', 'T', (1228, 689), (1215, 672), 6, 0.010, 0.012, '888420', 'b0a440'), ('E3', 'T', (1228, 697), (1211, 681), 6, 0.014, 0.012, '9c9430', 'c4b860'),
        ('E4', 'T', (1229, 702), (1202, 692), 6, 0.010, 0.016, '8c8020', 'b89c40'), ('E5', 'T', (1229, 705), (1207, 702), 7, 0.018, 0.018, 'a8a020', 'c0b030'), ('E7', 'T', (1227, 702), (1214, 687), 8, 0.022, 0.014, 'b0a828', 'd0c438'),
        ('E6', 'S', (1231, 707), (1205, 708), 6, 0.026, -0.014, '8a7a28', 'c0a04c'), ('E8', 'S', (1235, 711), (1216, 716), 5, 0.016, -0.008, '80702c', 'c4a254'),
        ('F1', 'S', (1262, 721), (1234, 725), 6, 0.018, -0.010, '5a5018', 'b0904a'), ('F2', 'S', (1256, 718), (1229, 719), 4, 0.012, -0.006, '86763a', 'c4a258'), ('F4', 'S', (1267, 725), (1238, 731), 6, 0.020, -0.012, '4a4212', 'a8883e'),
        ('F5', 'S', (1262, 722), (1249, 733), 8, 0.034, -0.018, '505414', '8c882a'), ('F6', 'S', (1272, 727), (1252, 736), 6, 0.020, -0.012, '463e10', 'a4843a'),
        ('F8', 'S', (1284, 727), (1264, 738), 6, 0.018, -0.010, '4e4414', 'b89650'),
        ('H1', 'M', (1386.5, 695), (1386, 681.5), 10, 0.004, 0.008, '5c6414', '8c9024'), ('H2', 'M', (1381, 700), (1378, 691), 9, 0.003, 0.005, '4c560c', '646a12'))]
    LEAVES = [Leaf(k) for k in READ['leaves'] + MORE]
    for L in LEAVES:                                                                 # measured: one colour factor for a leaf
        if L.name in READ.get('gain', {}):
            col = srgb_to_linear(np.array([hexc(L.light[i:i + 6]) for i in range(0, len(L.light), 6)])) * np.array(READ['gain'][L.name])
            L.light = ''.join('%02x%02x%02x' % tuple(int(round(v)) for v in 255 * np.clip(linear_to_srgb(np.minimum(k, 0.9)), 0, 1)) for k in col)

    def skin(px, out):
        """The place out metres in front of stone and moss at a painted pixel."""
        q = C + ((px[0] - cx) * D.X - (px[1] - cy) * D.Y) / D.k + np.linspace(0.8, -0.2, 1001)[:, None] * D.Z
        return q[np.argmax(np.minimum(moss(q.astype(F32)), rock(q.astype(F32))) < 0)] + out * D.Z
    stems = []
    roots = {'T': (S.ground((1232.5, 704)), unit3((-0.25, 0.30, 1.0))), 'B': (S.ground((1322, 741)), unit3((0.0, 0.30, 1.0)))}
    for i, L in enumerate(LEAVES):
        if L.at in 'SM':
            p3, q3 = (S.ground(q, h) if L.at == 'S' else skin(q, h) for q, h in ((L.base, L.d), (L.tip, L.d + L.rise)))
            lay_leaf(B, S, L, i, p3, q3, np.array([-0.30, 1.0, 0.35]) if L.at == 'S' else D.Z + [-0.2, 0.2, 0])
            continue
        o, n = roots[L.at]
        p3, q3 = S.on(L.base, o + n * L.d, n), S.on(L.tip, o + n * (L.d + L.rise), n)
        for k in (p3, q3):
            k[1] = max(k[1], 0.004)
        lay_leaf(B, S, L, i, p3, q3, n + [-0.50, 1.20, 0] + 0.12 * rng.normal(size=3))
        stems.append([o - [0, 0.01, 0], (o + p3) / 2 + n * 0.004, p3 + (q3 - p3) * 0.15])
    for k in stems:
        stalk(B, path(np.linspace(0, 1, 5), k), np.linspace(0.0045, 0.0030, 5), 0.35, 4, 3)
    BV, BT, BU = (B.arrays()[k] for k in (0, 2, 3))
    off = np.cumsum([0] + [len(q.V) for q in parts])
    u = BU[BT].mean(1) * 1024 / CELL
    see = np.concatenate([q.V for q in parts] + [BV]).astype(float)
    np.savez(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cache', 'boulder_seen.npz'), T=np.concatenate([q.T + o for q, o in zip(parts, off)] + [BT + off[-1]]), names=np.array([q.name for q in parts]), leaves=np.array([L.name for L in LEAVES]),
             what=np.concatenate([np.full(len(q.T), i) for i, q in enumerate(parts)] + [np.where(BU[BT].mean(1)[:, 1] > 0.91, 999, 200 + np.floor(u[:, 1]).astype(int) * 10 + np.floor(u[:, 0]).astype(int))]), see=np.concatenate([S.see(see), np.linalg.norm(see - S.eye, axis=1)[:, None]], 1))      # which part lies at which pixel, for propfit.py
    finish('boulder', parts, 1024, reach=0.16, B=B, pal=ivy_picture(LEAVES), rough=0.95, tint=(0.42, 0.38, 0.36), strength=0.75, n=24)


# ---------------------------------------------------------------- flower bed
class Bed:
    """The flower bed at its place in the painting (the first put('flower_mound', ...) of layout.py: place, size, lean). Marks made on the picture become places of the model:
    a mark is pixel x, pixel y and how far in front of the middle it lies (z, in metres of the model)."""

    def __init__(self, pos=(-1.8007, 0.0, 1.7582), scale=1.02, lean=6.0):
        a = np.radians(-lean)
        self.R, self.pos, self.scale = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]), np.array(pos, float), scale
        self.eye = (Drawing.CAM - self.pos) @ self.R / scale
        self.per = np.stack([(self.pix(v) - self.pix(0 * v)) / 1e-3 for v in np.eye(3) * 1e-3], 1)                  # painting pixels per metre along the three axes

    def pix(self, P):
        w = self.pos + self.scale * np.asarray(P, float) @ self.R.T - Drawing.CAM
        z = -(w @ Drawing.Z)
        return np.stack([1024 + Drawing.F * (w @ Drawing.X) / z, 635 - Drawing.F * (w @ Drawing.Y) / z], -1)

    def at(self, x, y, z):
        d = (Drawing.X * (x - 1024) / Drawing.F - Drawing.Y * (y - 635) / Drawing.F - Drawing.Z) @ self.R
        return self.eye + (z - self.eye[2]) / d[2] * d

    def low(self, x, y, h):
        """The place under the pixel that lies h metres above the lawn (the bed leans back, so the lawn falls away in front)."""
        a, b = self.at(x, y, 0.0), self.at(x, y, 1.0)
        s, k = np.tan(np.radians(6.0)), b - a
        return a + (h - a[1] - s * a[2]) / (k[1] + s * k[2]) * k

    def pad(self, x, y, a, b, z, c):
        """An upright egg whose outline in the picture is a wide and b high (half sizes in pixels): middle and radii. c: half depth in metres."""
        return self.at(x, y, z), np.array([a / self.per[0, 0], np.sqrt(max(b * b - (self.per[1, 2] * c) ** 2, (0.40 * b) ** 2)) / -self.per[1, 1], c])

    def facing(self, x, y, z, turn=0.0):
        """Frame that looks at the viewer: columns right, up and towards the eye, turned clockwise in the picture by so many degrees."""
        v = unit3(self.eye - self.at(x, y, z))
        r = unit3(np.cross([0, 1, 0], v))
        t = np.radians(turn)
        u = np.cross(v, r)
        return np.stack([np.cos(t) * r - np.sin(t) * u, np.sin(t) * r + np.cos(t) * u, v], 1)


BED = Bed()
# cushions of moss, measured on the painting: family, middle (x, y), half sizes (a, b) in its pixels, how far in front the middle lies and half depth in metres
CUSHIONS = [
    # the lemon-yellow bank on the left, lump by lump down to the lawn
    ('bank', 407, 956, 15, 12, -0.195, 0.075), ('bank', 394, 967, 13, 12.5, -0.155, 0.070), ('bank', 388, 985, 13, 13, -0.130, 0.068), ('bank', 380, 1002, 11, 11, -0.120, 0.058), ('bank', 394, 1004, 13, 11, -0.095, 0.060),
    ('bank', 404, 980, 17, 17, -0.148, 0.066), ('bank', 418, 965, 16, 19, -0.165, 0.085), ('bank', 413, 994, 14, 15, -0.115, 0.068),
    # the left dome with its olive skirt
    ('left', 450, 956, 23, 22, -0.130, 0.115), ('left', 432, 958, 17, 22, -0.150, 0.100), ('skirt', 432, 981, 15, 20, -0.090, 0.065), ('skirt', 452, 970, 18, 11, -0.060, 0.060),
    # the round one in the middle and its lower lip over the white blossom
    ('middle', 487, 946, 20, 26, -0.170, 0.120), ('middle', 489, 966, 21, 12, -0.085, 0.065),
    # the high dome behind
    ('high', 514, 944, 32, 27, -0.215, 0.130), ('high', 546, 949, 27, 26, -0.200, 0.125), ('flank', 561, 960, 15, 22, -0.160, 0.095),
    # the broad soft one that hangs down in front of it, and the green one beside it
    ('lobe', 526, 970, 19, 22, -0.075, 0.080), ('lobe', 517, 973, 12, 18, -0.045, 0.070), ('lobe', 541, 976, 12, 18, -0.045, 0.070), ('lobe3', 562, 972, 13, 17, -0.075, 0.070),
    # the cap of the right stone: small round ones along its edge, a flat one on top, a strip that hangs down at the right
    ('cap', 538, 1004, 10, 9, 0.095, 0.045), ('cap', 552, 1009, 15, 12, 0.115, 0.055), ('cap', 570, 1012, 16, 12, 0.125, 0.055), ('cap', 585, 1013, 12, 11, 0.110, 0.055), ('crown', 565, 1003, 28, 11, 0.060, 0.070),
    ('strip', 592, 1009, 10, 11, 0.075, 0.050), ('strip', 598, 1019, 9, 12, 0.078, 0.046), ('strip', 602, 1030, 8, 12, 0.085, 0.044), ('strip', 604, 1040, 7, 9, 0.092, 0.040),
    # the soft heart of the plant under the blossoms; low and dark: round the left pale stone, at the foot of the plant and under the leaves in front
    ('herb', 470, 1012, 13, 11, 0.045, 0.032), ('herb', 482, 1020, 13, 14, 0.050, 0.032), ('herb', 470, 1030, 11, 12, 0.080, 0.030), ('low', 444, 1043, 17, 9, 0.095, 0.050), ('low', 470, 1052, 11, 12, 0.130, 0.055)]
# dark leafy ground under the leaves in front: family, middle (pixel x, y) on the lawn, half width in pixels, half depth and height in metres
GROUND = [('shade', 482, 1064, 13, 0.050, 0.034), ('shade', 497, 1068, 13, 0.052, 0.042), ('shade', 512, 1068, 14, 0.050, 0.038), ('shade', 526, 1073, 13, 0.055, 0.046), ('shade', 541, 1071, 14, 0.060, 0.038), ('shade', 556, 1077, 14, 0.066, 0.046),
          ('shade', 571, 1073, 14, 0.075, 0.050), ('shade', 586, 1078, 14, 0.066, 0.044), ('shade', 600, 1070, 13, 0.070, 0.044), ('shade', 614, 1064, 13, 0.070, 0.040), ('shade', 624, 1056, 13, 0.060, 0.040), ('shade', 627, 1045, 15, 0.080, 0.045),
          ('shade', 503, 1056, 14, 0.055, 0.030), ('shade', 530, 1059, 15, 0.055, 0.034), ('shade', 556, 1063, 15, 0.060, 0.034), ('shade', 582, 1064, 15, 0.060, 0.034), ('shade', 604, 1057, 13, 0.055, 0.036), ('edge', 634, 1069, 11, 0.055, 0.034), ('edge', 641, 1081, 9, 0.045, 0.028)]
# the back, which the painting does not show: middle and radii in metres
BACK = [('back', (0.060, 0.260, -0.330), (0.190, 0.140, 0.120)), ('back2', (-0.130, 0.195, -0.310), (0.150, 0.130, 0.120)), ('back3', (0.220, 0.180, -0.330), (0.120, 0.130, 0.100)), ('back3', (-0.360, 0.150, -0.300), (0.140, 0.130, 0.110)),
        ('back3', (-0.040, 0.085, -0.420), (0.150, 0.120, 0.080)), ('back2', (0.170, 0.070, -0.430), (0.110, 0.105, 0.070)), ('back', (-0.260, 0.055, -0.400), (0.130, 0.100, 0.070)), ('back3', (0.280, 0.045, -0.350), (0.080, 0.085, 0.070))]
# colour of each family: in its shade, in the middle, in the light
MOSS_TONES = dict(bank=('d6cf40', 'f6dc4a', 'fdf260'), left=('a1a337', 'b4bc48', 'd0cc36'), skirt=('868632', '989c3a', 'b2b05a'), middle=('a4a844', 'd0d048', 'f2cc4a'), high=('a8b044', 'c8c243', 'f0ca44'), flank=('8c8e4a', 'a6ae44', 'a4a844'),
                  lobe=('858c34', 'a4a63a', 'c0aa42'), lobe3=('7c8444', '8c964a', '96a04c'), cap=('9a9e34', 'b2b52c', 'c8bc38'), crown=('86706a', '947c74', '948264'), strip=('727a30', '76842e', '869238'), low=('707c30', '90963a', '9a9a46'), shade=('2a3018', '363e20', '454e28'), edge=('48522a', '586432', '66723a'), herb=('46561e', '5a6e2a', '6c8034'),
                  back=('767c34', 'a2a23c', 'c0b048'), back2=('6c7632', '92983a', 'aea844'), back3=('667238', '868e3e', '9ea04a'))
# stones: middle (x, y), half sizes in pixels, place and half depth in metres, how square, turn in the picture, colour, in the light, in the shade
STONES = [((508, 1003), (21, 27), -0.105, 0.095, 2.6, 14, '7d8f68', '90a169', '717d63'), ((446, 1000), (27, 22), -0.150, 0.080, 2.4, 0, '6d6a3e', '76704a', '595539'), ((573, 975), (14, 25), -0.200, 0.095, 2.6, 4, '747e55', '7e8a5a', '6a744f'),
          ((573, 1035), (31, 35), 0.075, 0.120, 3.0, 0, '7c8878', '949c76', '868e80'), ((546, 1037), (14, 21), 0.090, 0.072, 2.6, -22, '7c6c62', '74665c', '6a6054'),
          ((441, 1024), (17, 11), 0.050, 0.055, 2.3, 10, 'c4b66c', 'ccbc88', 'c8c060'), ((518, 1033), (15.5, 17.5), 0.100, 0.070, 2.1, 0, 'c8b27e', 'e2b896', 'c0ae50')]
BACK_STONES = [((0.05, 0.16, -0.24), (0.27, 0.22, 0.16), 2.6, '747e60', '7e8a68', '6a7456'), ((0.18, 0.05, -0.47), (0.12, 0.10, 0.07), 2.5, '7c8674', '8c947e', '687060'), ((-0.33, 0.04, -0.43), (0.10, 0.08, 0.06), 2.4, '9a8c74', 'aa9c80', '7c745c')]
# hollows between the cushions: middle, half sizes in pixels, how deep (metres), how dark
HOLLOWS = [(463, 958, 8.5, 5.5, 0.046, 0.90), (501, 959, 6.0, 7.5, 0.024, 0.60), (593, 1018, 4.0, 5.5, 0.022, 0.85)]
# the bunch: blossoms with their place in front of the stones: x, y, z, size in pixels, the way it looks, colour
BUNCH = [(468.5, 986, 0.060, 8.6, (0.12, 0.85, 0.52), 'pink'), (458, 995.5, 0.080, 8.4, (-0.35, 0.88, 0.40), 'blush'), (470, 1001, 0.098, 4.6, (0.10, 0.70, 0.75), 'shell'),
         (481.5, 979.5, 0.045, 7.4, (-0.32, 0.95, 0.22), 'white'), (495, 993, 0.070, 8.6, (0.12, 1.05, 0.06), 'rose')]
# single flowers on the moss: x, y, size in pixels, colour
SINGLE = [(422.5, 946.5, 6.2, 'cream'), (430, 939.5, 5.0, 'cream'), (427, 971, 5.6, 'snow'), (423, 977, 5.2, 'snow'), (419, 985, 4.6, 'peach'), (446, 961.5, 5.8, 'cream'), (404, 951, 5.0, 'lemon'), (392, 962, 5.0, 'lemon'), (387, 982, 5.0, 'lemon'), (392, 1006, 4.0, 'gold'),
          (511, 926, 5.8, 'apricot'), (516, 931, 5.0, 'apricot'), (503, 916, 4.4, 'peach'), (517, 938, 4.8, 'mauve'), (511, 939, 4.2, 'mauve'), (533, 955, 5.0, 'honey'), (566, 936, 5.0, 'lemon'), (582, 996, 6.0, 'orange'), (590, 1003, 4.0, 'honey')]
# the violet flowers on the cap: x, y, size in pixels
VIOLET = [(549, 994, 4.0), (556, 992, 3.6), (557, 997, 4.2), (564, 995, 4.2), (565, 1000, 4.2), (572, 997, 4.0), (573, 1003, 4.4), (580, 1002, 4.0), (582, 1007, 4.0), (571, 991, 3.4), (589, 1007, 3.4), (577, 995, 3.4), (587, 1002, 3.4), (563, 990, 3.2), (545, 995, 3.0), (551, 998, 3.2)]
# flowers on the far side: place in metres from which they sink onto the moss, size in metres, colour
FAR = [((0.00, 0.24, -0.58), 0.036, 'pink'), ((0.08, 0.20, -0.60), 0.030, 'white'), ((-0.20, 0.20, -0.56), 0.030, 'lemon'), ((0.28, 0.34, -0.42), 0.032, 'rose'), ((-0.42, 0.32, -0.38), 0.032, 'cream'), ((0.12, 0.28, -0.52), 0.028, 'peach'), ((-0.12, 0.30, -0.52), 0.028, 'white'), ((-0.32, 0.20, -0.50), 0.026, 'pink')]
HUES = dict(apricot=('f4b898', 'dc907a'), blush=('dfb2a6', 'c48e88'), honey=('c8a068', '946c40'), snow=('fdf0dc', 'e8ccb0'), clay=('766450', '564432'), pink=('f2c8be', 'd8a29c'), rose=('ecd6d2', 'd4b2ac'), white=('fbf2e8', 'dccdbe'), shell=('b2a67c', '887650'), cream=('fff2b4', 'e4cc7a'), lemon=('fdf08c', 'e4cc58'), gold=('e2cc3c', 'b49a24'), peach=('f2bc90', 'cc8c60'), mauve=('b88c74', '8c6858'), orange=('b4821a', '905c0e'), violet=('806868', '645252'))


def bed_solids():
    """Moss, stones, flowers and stalks of the bed as distance functions with their paints."""
    rg = np.random.default_rng(5)
    rocks = []
    for (x, y), (a, b), z, c, m, turn, *tones in STONES:
        rocks.append((*BED.pad(x, y, a, b, z, c), m, rot(0, 0, -turn), tones))
    rocks += [(np.array(c), np.array(r), m, np.eye(3), tones) for c, r, m, *tones in BACK_STONES]
    cuts = {0: [((0.72, 0.42, 0.55), 0.74), ((-0.45, 0.60, 0.66), 0.86)], 3: [((-0.05, 0.16, 0.98), 0.90), ((-0.74, 0.10, 0.66), 0.92), ((0.78, 0.16, 0.60), 0.92)], 4: [((0.55, 0.10, 0.83), 0.82), ((-0.60, 0.30, 0.74), 0.86)]}
    cuts.update({5: [], 6: []})                                                                                 # the two pale ones are round
    cuts = {i: [(unit3(n), o) for n, o in cuts[i]] if i in cuts else [(unit3([v[0], abs(v[1]) * 0.7, v[2]]), float(rg.uniform(0.88, 0.97))) for v in rg.normal(size=(5, 3))] for i in range(len(rocks))}

    def stone(P, i):
        c, r, m, R, _ = rocks[i]
        q = ((P - c.astype(F32)) @ R.astype(F32)) / r.astype(F32)
        e = (np.abs(q) ** m).sum(1) ** (1 / m) - 1
        for n, o in cuts[i]:
            e = smax(e, q @ n - o, 0.10)
        return e * min(r)

    def rock(P):
        d = np.min([stone(P, i) for i in range(len(rocks))], 0)
        soil = ellipsoid(P, A3(-0.01, -0.030, -0.09), A3(0.45, 0.055, 0.28))                                    # dark earth under all of it: what shows between the stones
        return np.minimum(d + 0.0025 * noise(P, 11.0, 3), soil)

    fam = [k[0] for k in CUSHIONS] + [k[0] for k in BACK] + [k[0] for k in GROUND]
    C, R = (np.array(v, F32) for v in zip(*([BED.pad(*k[1:]) for k in CUSHIONS] + [k[1:] for k in BACK] + [(BED.low(x, y, -0.006), (a / BED.per[0, 0], high, deep)) for _, x, y, a, deep, high in GROUND])))
    names = list(MOSS_TONES)
    own = np.array([names.index(k) for k in fam])
    tones = np.array([[hexc(h) for h in MOSS_TONES[k]] for k in names], F32)

    def eggs_(P):
        """Distance to every cushion."""
        q = (P[:, None] - C) / (R + 0.008)
        k = np.linalg.norm(q, axis=2)
        return k * (k - 1) / np.maximum(np.linalg.norm(q / (R + 0.008), axis=2), 1e-6)

    def melt(d, k):
        m = d.min(1, keepdims=True)
        return m[:, 0] - k * np.log(np.exp(-(d - m) / k).sum(1))

    def cushions(P):
        out = np.empty(len(P), F32)
        for s in range(0, len(P), 30000):
            d = eggs_(P[s:s + 30000])
            f = np.stack([melt(d[:, own == i], 0.0095 if names[i] in ('bank', 'cap') else 0.0160) for i in range(len(names)) if (own == i).any()], 1)          # the lumps of one cushion flow together, cushions stay apart by a soft furrow
            out[s:s + 30000] = melt(f, 0.0080) + 0.0120
        return out

    # a hollow sits where the ray of its pixel meets the moss
    dents = []
    for x, y, a, b, deep, dark in HOLLOWS:
        p = touch_down(cushions, x, y)
        dents.append((p.astype(F32), A3(a / BED.per[0, 0], b / 190.0, deep), BED.facing(x, y, 0.0).astype(F32), dark))

    def moss(P):
        d = cushions(P)
        for c, r, A, _ in dents:
            d = smax(d, -ellipsoid(P, c, r, A), 0.036)
        return d + 0.0022 * noise(P, 16.0, 6) + 0.0010 * noise(P, 41.0, 7)

    body = lambda P: np.minimum(moss(P), rock(P))
    pink = [(touch_down(cushions, x, y), r / BED.per[0, 0], c) for x, y, r, c in ((512, 930, 17, 'e8a884'), (531, 955, 9, 'dca070'), (424, 976, 10, 'e8bc84'))]
    lilac = touch_down(cushions, 567, 1002)

    def moss_paint(P, N):
        c, t_ = np.empty((len(P), 3), F32), np.empty(len(P), F32)
        sun = unit3((-0.42, 0.86, -0.28))
        for s in range(0, len(P), 30000):
            q = P[s:s + 30000]
            d = eggs_(q)
            near = np.sort(d, 1)[:, :2]
            w = np.exp(-(d - near[:, :1]) / 0.0080)
            w /= w.sum(1, keepdims=True)
            h = (((q[:, None] - C) / np.maximum(R, 0.030)) @ sun).clip(-1, 1)                                      # every cushion goes from a light upper left to a shaded foot
            t = 0.50 + 0.44 * h - 0.20 * np.exp(-(near[:, 1] - near[:, 0]) / 0.0100)[:, None]
            t = np.clip(t + 0.05 * noise(q, 13.0, 6)[:, None], 0, 1)
            lo, mid, hi = tones[own, 0], tones[own, 1], tones[own, 2]
            k = t[:, :, None]
            col = np.where(k < 0.5, lo + (mid - lo) * (2 * k), mid + (hi - mid) * (2 * k - 1))
            c[s:s + 30000], t_[s:s + 30000] = (col * w[:, :, None]).sum(1), (t * w).sum(1)
        for p, r, h in pink:
            c = mix(c, h, 0.62 * step(1.0, 0.25, np.linalg.norm(P - p.astype(F32), axis=1) / r + 0.20 * noise(P, 26.0, 41)))
        q = (P - lilac.astype(F32)) / A3(24 / 213.0, 0.05, 0.085)
        c = mix(c, 'a8808a', 0.80 * step(1.1, 0.55, np.linalg.norm(q, axis=1) + 0.18 * noise(P, 24.0, 42)) * step(0.35, 0.8, N[:, 1]))
        for p, r, A, dark in dents:
            c = mix(c, '4a4a2a', dark * step(1.45, 0.30, np.linalg.norm(((P - p) @ A) / r, axis=1)))
        fuzz = 0.6 * noise(P, 120.0, 10) + 0.4 * noise(P, 58.0, 11)                                               # the short soft pile: light tips, a little shade between
        return c * (1 + 0.07 * fuzz)[:, None]

    grey = np.array([[hexc(h) for h in r[4]] for r in rocks], F32)

    def rock_paint(P, N):
        d = np.stack([stone(P, i) for i in range(len(rocks))], 1)
        w = np.exp(-(d - d.min(1, keepdims=True)) / 0.003)
        w /= w.sum(1, keepdims=True)
        up = N @ unit3((-0.30, 0.75, 0.25))
        t = step(-0.35, 0.95, up + 0.18 * noise(P, 12.0, 5))[:, None, None]
        c = np.where(t < 0.5, grey[None, :, 2] + (grey[None, :, 0] - grey[None, :, 2]) * 2 * t, grey[None, :, 0] + (grey[None, :, 1] - grey[None, :, 0]) * (2 * t - 1))
        c = (c * w[:, :, None]).sum(1) * (1 + 0.07 * fbm(P, 9.0, 3, 2) + 0.03 * noise(P, 46.0, 3))[:, None]
        i = d.argmin(1)
        c = mix(c, '86802c', 0.75 * (i == 6) * step(0.075, 0.045, P[:, 1] + 0.012 * noise(P, 14.0, 12)))           # moss creeps up the round pale stone
        c = mix(c, '8e8a34', 0.70 * (i == 5) * step(0.070, 0.045, P[:, 1] + 0.012 * noise(P, 14.0, 13)))
        soil = ellipsoid(P, A3(-0.01, -0.030, -0.09), A3(0.45, 0.055, 0.28))
        return mix(c, '3c3620', step(0.006, 0.0, soil))

    # flowers: middle, the way it looks, size, colour, rings of petals
    fl = [(BED.at(x, y, z), np.array(q, float), s / BED.per[0, 0], h, 2) for x, y, z, s, q, h in BUNCH]
    for x, y, s, h in SINGLE:
        p = touch_down(body, x, y)
        n = normals(body, p[None].astype(F32), 0.012)[0]
        q = unit3(0.62 * n + 0.38 * unit3(BED.eye - p) + [0, 0.25, 0])
        fl.append((p + 0.06 * s / BED.per[0, 0] * q, q, s / BED.per[0, 0], h, 1))
    for c, s, h in FAR:
        p = settle(body, np.array(c, F32)[None], 0.02, 40)[0]
        q = unit3(normals(body, p[None], 0.012)[0] + [0, 0.35, 0])
        fl.append((p + 0.20 * s * q, q, s, h, 1))
    fl.append((BED.low(535, 1090, 0.030), np.array((-0.25, 0.90, 0.40)), 10.5 / BED.per[0, 0], 'clay', 1))
    vi = []
    for x, y, s in VIOLET:
        p = touch_down(body, x, y)
        q = unit3(normals(body, p[None].astype(F32), 0.012)[0] + [0, 0.4, 0.1])
        vi.append((p + 0.12 * s / BED.per[0, 0] * q, q, 1.18 * s / BED.per[0, 0], 'violet', 0))

    def heads(P, some):
        d = np.full(len(P), 9.0, F32)
        for j, (c, q, s, h, rings) in enumerate(some):
            far = np.linalg.norm(P - np.asarray(c, F32), axis=1)
            near = far < 1.7 * s
            e, m = far - 0.9 * s, P[near]
            if len(m):
                A = frame(q, (0.3, 0, 1) if abs(unit3(q)[1]) > 0.9 else (0, 1, 0))
                g = np.full(len(m), 9.0, F32)
                for k, (n, w, up, r, flat_, cup) in enumerate(((6, 0.57, 0.06, 0.46, 0.18, 0.36), (5, 0.27, 0.22, 0.32, 0.17, 0.90)) if rings == 2 else ((5, 0.50, 0.06, 0.52, 0.18, 0.26),) if rings else ((4, 0.46, 0.10, 0.50, 0.30, 0.30),)):
                    for i in range(n):
                        a = j * 1.7 + 0.6 * k + i * 2 * np.pi / n
                        o = np.cos(a) * A[:, 0] + np.sin(a) * A[:, 2]
                        g = smin(g, ellipsoid(m, c + (o * w + A[:, 1] * up) * s, A3(r, flat_, r) * s, frame(A[:, 1] - cup * o, A[:, 0] + 0.2 * A[:, 2])), 0.09 * s)
                g = smin(g, ellipsoid(m, c + A[:, 1] * (0.26 if rings == 2 else 0.12) * s, A3(0.17, 0.15, 0.17) * s if rings == 2 else A3(0.24, 0.17, 0.24) * s, A), 0.10 * s)
                e = e.copy()
                e[near] = g
            d = np.minimum(d, e)
        return d

    def head_paint(some):
        M, S_, Q = np.array([f[0] for f in some], F32), np.array([f[2] for f in some], F32), np.array([unit3(f[1]) for f in some], F32)
        hue = np.array([[hexc(v) for v in HUES[f[3]]] for f in some], F32)
        eye = np.array([hexc('f6dc8c') if f[4] == 1 else hexc('f4dcc0') if f[4] == 2 else hexc('e8d078') for f in some], F32)

        soft = np.array([0.72 if f[4] == 1 else 0.42 if f[4] == 2 else 0.30 for f in some], F32)
        melts = np.array([hexc('c4b83e') if f[4] == 1 else hexc('8c7c62') if f[4] == 2 else hexc('8a7a62') for f in some], F32)

        def paint(P, N):
            r = np.linalg.norm(P[:, None] - M, axis=2) / S_
            i = r.argmin(1)
            o = (P - M[i]) / S_[i][:, None]
            h = (o * Q[i]).sum(1)
            rho = np.linalg.norm(o - h[:, None] * Q[i], axis=1)
            t = np.clip(0.56 + 0.40 * step(0.15, 0.80, rho) + 0.30 * (N * Q[i]).sum(1), 0, 1)                      # petals: light rim, a warm breath towards the heart
            c = hue[i, 1] + (hue[i, 0] - hue[i, 1]) * t[:, None]
            c = c + (melts[i] - c) * (soft[i] * step(0.45, 1.05, rho))[:, None]                                   # towards their rim the petals go over into the moss
            return mix(c, eye[i], 0.80 * step(0.25, 0.12, rho) * step(0.05, 0.20, h))
        return paint

    foot = BED.at(487, 1046, 0.115)
    stalks = []
    for j, (c, q, s, h, rings) in enumerate(fl[:len(BUNCH)]):
        e = np.asarray(c, float) - unit3(q) * 0.15 * s
        g = foot + [0.030 * np.cos(j * 2.4), -0.02, 0.018 * np.sin(j * 2.4)]
        stalks.append([g, g + (e - g) * [0.30, 0.36, 0.55] + [0, 0.02, 0.006], g + (e - g) * [0.80, 0.74, 0.90], e])
    touch = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'touch_mound.json')                         # broad touches of colour measured on the painting, as on the boulder
    touch = json.load(open(touch)) if os.path.exists(touch) and '--plain' not in sys.argv else {}
    painted = lambda n, f: touched(f, touch[n]['at'], touch[n]['r']) if n in touch else f
    which = lambda P: np.argmin([stone(P, i) for i in range(len(rocks))], 0)                                    # the stone a place belongs to

    def stones(P, N):
        c, pale = rock_paint(P, N), which(P) == 6                                                               # the round pale stone has touches of its own, so that its light does not run onto its dark neighbour
        for n, m in (('rock', ~pale), ('pale', pale)):
            if n in touch and m.any():
                c[m] = touched(lambda p, _: c[m], touch[n]['at'], touch[n]['r'])(P[m], N[m])
        return c
    return dict(moss=(moss, painted('moss', moss_paint)), rock=(rock, stones, which), flowers=(lambda P: heads(P, fl), head_paint(fl)), violets=(lambda P: heads(P, vi), head_paint(vi)),
                stalks=(lambda P: np.min([tube(P, q, (0.0095, 0.0090, 0.0080, 0.0080), 0.006) for q in stalks], 0), lambda P, N: mix(flat(P, '6a8430'), '34481c', step(0.20, 0.05, P[:, 1]))))


def bed_glow(name, N):
    """Moss and petals let light through: their stored normals turn a part of the way towards the sky, so that the sides that face the viewer do not go black against the sun."""
    k = dict(moss=0.40, flowers=0.35, violets=0.35).get(name, 0.0)
    N = N * (1 - k) + k * unit3((-0.15, 0.95, 0.10))
    return (N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)).astype(F32)


def touch_down(f, x, y):
    """The first place of the surface f = 0 that the viewer sees at the pixel x, y."""
    a, b = BED.at(x, y, 0.60), BED.at(x, y, -0.60)
    P = (a + (b - a) * np.linspace(0, 1, 1201)[:, None]).astype(F32)
    d = f(P)
    i = int(np.argmax(d < 0)) if (d < 0).any() else int(np.argmin(d))
    return P[i].astype(float)


# the large leaves in front: root and tip (pixel x, y, height above the lawn in metres), width in pixels, colour
FRONT = [((528, 1049, 0.060), (497, 1057, 0.045), 14.5, '6d8f4c'), ((523, 1050, 0.060), (544, 1076, 0.040), 16.5, '31542b'), ((556, 1063, 0.030), (560, 1036, 0.150), 14.5, '6d8933'),
         ((553, 1086, 0.032), (551, 1067, 0.062), 14.0, '5c8952'), ((561, 1099, 0.016), (556, 1081, 0.046), 13.0, '33482d'), ((569, 1078, 0.042), (566, 1062, 0.070), 12.5, '476d51'),
         ((602, 1075, 0.040), (583, 1069, 0.058), 13.5, '315e4e'), ((628, 1062, 0.040), (600, 1058, 0.055), 14.0, '2f4e44'), ((607, 1087, 0.018), (594, 1084, 0.034), 11.0, '75874d'),
         ((641, 1088, 0.000), (632, 1046, 0.200), 8.5, '5d774a'), ((642, 1088, 0.000), (649, 1052, 0.180), 7.5, '516039')]
# small dark ones that cover the ground between them and grow to the right of the stones
DARK = [((506, 1064, 0.050), (486, 1069, 0.036), 12.5, '2f390e'), ((522, 1068, 0.052), (505, 1078, 0.032), 13.0, '19240f'), ((540, 1074, 0.050), (522, 1082, 0.032), 12.5, '152715'),
        ((572, 1070, 0.056), (563, 1093, 0.026), 13.0, '233428'), ((580, 1070, 0.058), (577, 1094, 0.028), 13.5, '243532'), ((589, 1072, 0.056), (596, 1093, 0.026), 13.0, '263e2f'),
        ((598, 1070, 0.052), (613, 1084, 0.028), 13.0, '1d3124'), ((566, 1068, 0.054), (583, 1060, 0.066), 12.0, '202e25'), ((610, 1062, 0.048), (626, 1074, 0.028), 13.0, '243e31'),
        ((640, 1084, 0.030), (651, 1080, 0.028), 10.5, '677241')]
# right of the stones the painting has no single leaves, but soft dark grass that fades into the lawn: blades from the lawn (pixel x, y) up to their tips, width, colour
BLADES = []
_g = np.random.default_rng(77)
for _x, _y, _n, _h, _c in ((608, 1056, 5, 30, '34472a'), (616, 1062, 6, 34, '30452a'), (624, 1064, 6, 38, '34492a'), (632, 1062, 6, 36, '3a4d2c'), (640, 1066, 6, 36, '43552f'), (648, 1070, 6, 34, '4c5a30'), (656, 1072, 6, 30, '4a5529'), (665, 1072, 6, 30, '525c2c'), (674, 1068, 5, 28, '5e6832'),
                           (620, 1046, 5, 26, '32462a'), (632, 1046, 5, 24, '465a38'), (644, 1050, 5, 24, '50603a'), (614, 1040, 4, 22, '34482a'), (654, 1052, 4, 22, '55633a'), (664, 1054, 4, 22, '626e38')):
    for _k in range(_n):
        _t, _l = _g.uniform(-1, 1), _h * _g.uniform(0.75, 1.1)
        _a = _x + _g.uniform(-5, 5)
        BLADES.append(((_a, _y + _g.uniform(-4, 4), -0.004), (_a + 11 * _t, _y + _g.uniform(-3, 3) - 0.30 * _l, 0.0044 * _l * (1 - 0.25 * abs(_t))), 7.0 + 2.2 * _g.uniform(-1, 1), _c))
# the leafy plant under the blossoms: root and tip (pixel x, y, metres in front of the middle), width in pixels, colour
UNDER = [((482, 1016, 0.085), (452, 1009, 0.100), 14.0, '556937'), ((485, 1034, 0.110), (457, 1027, 0.130), 11.5, '6f8342'), ((485, 1018, 0.085), (506, 1003, 0.080), 12.5, '4e5a3a'), ((482, 1026, 0.100), (476, 1001, 0.090), 17.0, '697932'),
         ((486, 1030, 0.095), (492, 1006, 0.080), 13.5, '65752e'), ((474, 1022, 0.095), (461, 1002, 0.085), 12.0, '344f37'), ((480, 1028, 0.112), (494, 1068, 0.232), 9.0, '505d27'), ((464, 1036, 0.112), (477, 1065, 0.218), 9.5, '686819'),
         ((484, 1036, 0.085), (500, 1022, 0.070), 11.0, '323823'), ((478, 1040, 0.095), (462, 1040, 0.120), 11.0, '3a4a1c'), ((480, 1044, 0.110), (482, 1022, 0.100), 14.0, '6d8431'),
         ((478, 1034, 0.090), (464, 1016, 0.085), 15.0, '485f21'), ((488, 1028, 0.080), (482, 1006, 0.075), 15.0, '627630'), ((474, 1044, 0.112), (464, 1030, 0.118), 12.0, '6f7b31'), ((481, 1032, 0.112), (473, 1015, 0.118), 13.0, '80963b')]


def bed_leaves():
    """The leafy plant under the bunch and the large round leaves in front, one by one as painted (FRONT and UNDER), and their palette: a band for every leaf colour."""
    B = Bunch()
    plump, small = leaf(na=9, nb=4, round_tip=0.95, width=1.0, thick=0.52, cup=0.08, bend=0.25, point=-0.42), leaf(na=7, nb=3, round_tip=0.95, width=1.0, thick=0.50, cup=0.08, bend=0.25, point=-0.42)
    blade = leaf(na=5, nb=2, round_tip=0.80, width=1.0, thick=0.40, cup=0.10, bend=0.55, point=0.10)
    hues = []

    def band(h, t):
        if h not in hues:
            hues.append(h)                                                  # leaves of one colour share a band, so that the picture stays below 1024
        B.UV[-1][:, 0] = hues.index(h) + 0.10 + 0.80 * t                    # divided by the number of bands at the end

    def lay(a, b, wide, h, plump=plump):
        w, l = wide / BED.per[0, 0], np.linalg.norm(b - a)
        m = (a + b) / 2
        n = 0.75 * unit3(BED.eye - m) + [0, 0.55, 0]
        t = plump[3]
        B.leaf(plump, a, frame(b - a, n), (l, w, w), 0.45 + 0.10 * t, soft=m - 0.05 * unit3(n), mix_n=0.45)
        band(h, t)
    for a, b, wide, h in FRONT:
        lay(BED.low(*a), BED.low(*b), wide, h)
    for a, b, wide, h in DARK:
        lay(BED.low(*a), BED.low(*b), wide, h, small)
    for a, b, wide, h in BLADES:
        lay(BED.low(*a), BED.low(*b), wide, h, blade)
    for a, b, wide, h in UNDER:
        lay(BED.at(*a), BED.at(*b), wide, h)
    # low plants on the far side
    for q, turn, n in (((-0.12, -0.050, -0.485), 190, 7), ((0.07, -0.050, -0.520), 178, 6), ((-0.42, -0.050, -0.390), 222, 6), ((0.22, -0.050, -0.500), 160, 5)):
        for k in range(n):
            w = np.radians(turn + (k - (n - 1) / 2) * 32)
            o = np.array([np.sin(w), 0.75 + 0.45 * (k % 2), np.cos(w)])
            a = np.array(q)
            B.leaf(small, a, frame(o, [0, 1, 0] + 0.6 * o), (0.150 - 0.020 * (k % 2), 0.074, 0.070), 0.45 + 0.10 * small[3], soft=a - [0, 0.06, 0], mix_n=0.45)
            band(('5c7a38', '4e6c40', '748040')[k % 3], small[3])
    n = len(hues)
    for uv in B.UV:
        uv[:, 0] /= n
    lin = srgb_to_linear(np.array([hexc(h) for h in hues]))
    down, along = np.interp(np.linspace(0, 1, 64), [0, 0.5, 1], [0.45, 1.0, 1.60]), np.interp(np.linspace(0, 1, 16), [0, 0.5, 1], [0.82, 1.0, 1.10])        # shade to light, root to tip
    return B, np.clip(linear_to_srgb((lin[None, :, None] * down[:, None, None, None] * along[None, None, :, None]).reshape(64, -1, 3)), 0, 1)


def mound():
    """The flower bed in the lower left of the painting: a heap of dark and pale stones with soft cushions of yellow-green moss lying on them, dark hollows between, a bunch of large pale blossoms in front of the stones,
    violet and orange flowers on the cap of the right stone and a few large round leaves at the foot. Everything stands where the painting has it (CUSHIONS, STONES, BUNCH and the other tables above)."""
    solid = bed_solids()
    lo, hi = A3(-0.68, -0.06, -0.5452), A3(0.72, 0.62, 0.36)
    size = dict(rock=(0.0125, 3400, 1.0), moss=(0.0085, 12400, 1.0), flowers=(0.0052, 6400, 1.0), violets=(0.0040, 2900, 0.8), stalks=(0.0060, 700, 0.6))      # step of the grid, triangles, share of the picture
    parts = [Part(n, solid[n][0], lo, hi + A3(0.04, 0.04, 0.14), h, tris, solid[n][1], texel=k, keep=(lambda V: V[:, 1] > -0.052) if n in ('rock', 'moss') else None) for n, (h, tris, k) in size.items()]
    build(parts, hide_depth=0.012, log=lambda s: print(f'{time.time() - t0:5.1f}s mound', s))
    for p in parts:
        p.N = bed_glow(p.name, p.N)
    B, pal = bed_leaves()
    finish('flower_mound', parts, 1024, reach=0.14, B=B, pal=pal, rough=0.95, tint=(0.38, 0.36, 0.26), n=24)


# ---------------------------------------------------------------- fallen branches
class Spot:
    """A loose thing at its place in the painting: turns marks made on the picture into places of the model.
    A mark is (pixel x, pixel y, height above the ground in metres of the model)."""

    def __init__(self, pos, yaw, scale):
        self.pos, self.scale = np.array(pos, float), scale
        a = np.radians(yaw)
        self.R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
        self.k = Drawing.F / float((Drawing.CAM - self.pos) @ Drawing.Z) * scale              # painting pixels per metre of the model

    def at(self, x, y, h):
        d = Drawing.X * (x - 1024) / Drawing.F - Drawing.Y * (y - 635) / Drawing.F - Drawing.Z
        w = Drawing.CAM + d * (h * self.scale - Drawing.CAM[1]) / d[1]
        return (w - self.pos) @ self.R / self.scale


def bent(rows, n=3):
    """A soft curve through rows of numbers (place and radius), n steps between two of them."""
    q = np.asarray(rows, float)
    q = np.concatenate([[2 * q[0] - q[1]], q, [2 * q[-1] - q[-2]]])
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    out = [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - 3 * c + d - a) * t ** 3) for a, b, c, d in zip(q[:-3], q[1:-2], q[2:-1], q[3:])]
    return np.concatenate(out + [q[-2:-1]])


class Limb:
    """One arm of a branch: a round, slightly crooked stick along a curve. cuts: (which end, direction the sawn face looks, how much of the round end stays as a share of its radius)."""

    def __init__(self, rows, cuts=()):
        q = bent(rows)
        self.C, self.r = q[:, :3].astype(F32), q[:, 3].astype(F32)
        self.cuts = [(self.C[-1 if e else 0], unit3(n), float(self.r[-1 if e else 0]), k) for e, n, k in cuts]
        self.along = unit3(self.C[-1] - self.C[0])

    def near(self, P):
        """Distance to the plain stick."""
        best = np.full(len(P), 9.0, F32)
        for k, (a, b) in enumerate(zip(self.C[:-1], self.C[1:])):
            e = b - a
            t = np.clip((P - a) @ e / float(e @ e), 0, 1)
            best = np.minimum(best, np.linalg.norm(P - a - t[:, None] * e, axis=1) - self.r[k] - (self.r[k + 1] - self.r[k]) * t)
        return best

    def tone(self, P, rows):
        """Measured tones of the wood: one row per mark of the middle line, each with a colour factor for the upper, the middle and the lower side as the painting shows them."""
        best, s, o = np.full(len(P), 9.0, F32), np.zeros(len(P), F32), np.zeros(len(P), F32)
        up = Drawing.Y @ self.R
        for k, (a, b) in enumerate(zip(self.C[:-1], self.C[1:])):
            e = b - a
            t = np.clip((P - a) @ e / float(e @ e), 0, 1)
            q, r = P - a - t[:, None] * e, self.r[k] + (self.r[k + 1] - self.r[k]) * t
            d = np.linalg.norm(q, axis=1) - r
            m = d < best
            best[m], s[m], o[m] = d[m], (k + t[m]) / 3, (q[m] @ up) / r[m]
        rows, i = np.asarray(rows, float), np.clip(s, 0, len(rows) - 1)
        j = np.minimum(i.astype(int), len(rows) - 2)
        f = (i - j)[:, None, None]
        q = rows[j] * (1 - f) + rows[j + 1] * f                                                           # points x three sides x three colours
        w = np.clip(o / 0.55, -1, 1)[:, None]
        return np.where(w > 0, q[:, 1] * (1 - w) + q[:, 0] * w, q[:, 1] * (1 + w) - q[:, 2] * w)

    def grain(self, P, fine, far, seed):
        """Streaks of bark that run along the arm: fine = how many around it, far = how short they are."""
        s, line = (P - self.C[0]) @ self.along, (self.C - self.C[0]) @ self.along
        o = P - np.stack([np.interp(s, line, self.C[:, k]) for k in range(3)], 1)
        o -= (o @ self.along)[:, None] * self.along
        o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-6)
        return fbm((o * fine + self.along * s[:, None] * far + 7.0 * self.C[-1, 0]).astype(F32), 1.0, 2, seed)

    def __call__(self, P):
        d = self.near(P)
        for c, n, r, k in self.cuts:                                                                          # a cut belongs to its end only
            d = smax(d, np.minimum((P - c) @ n - k * r, 2.6 * r - np.linalg.norm(P - c, axis=1)), 0.005)
        return d


MOSS = palette([(0.0, '4c4a14', '5f5c1a', '77721f'), (0.45, '8a842a', 'ab9f36', 'c4b342'), (0.75, 'b7a83c', 'd6c44c', 'e6d767'), (1.0, 'cfbd48', 'e8d65c', 'f6ea94')], w=64, h=64, seed=4)


def save_loose(name, parts, size, tint, reach=0.08, B=None):
    """Builds and writes a small thing that lies on the ground. It reaches a little into the ground, so the contact shade is counted from its lowest place: no dark line at the foot."""
    build(parts, size, hide_depth=0.012, log=lambda s: print(f'{time.time() - t0:5.1f}s {name}', s))
    shade(parts, union(parts), reach=reach, n=16, steps=4, ground=min(-0.012, min(float(p.V[:, 1].min()) for p in parts)))
    nt, V = save_plant(os.path.join(OUT, name + '.glb'), name, B, MOSS, parts, wood_size=size, wood_tint=tint)
    print(f'{time.time() - t0:5.1f}s {name} {nt} triangles, size', np.round(V.max(0) - V.min(0), 3), 'from', np.round(V.min(0), 3), 'to', np.round(V.max(0), 3))


def logs():
    """Three fallen branches. Middle line, height above the ground and half width of every arm are traced by eye on the painting, in its pixels."""
    wood = {}

    def arm(at, marks, *cuts):
        l = Limb([(*at.at(x, y, h), r / at.k) for x, y, h, r in marks], cuts)
        l.R, l.line = at.R, bent([(x, y, r) for x, y, h, r in marks])
        return l

    def shade_picture(name, at, limbs, dx, dy, soft=7.0):
        """The shade under a branch: its own shape, moved by dx, dy pixels of the painting, with a soft edge. 96 by 72 centimetres of ground, 5 millimetres a pixel."""
        gx, gz = np.meshgrid((np.arange(192) + 0.5) * 0.005 - 0.48, (np.arange(144) + 0.5) * 0.005 - 0.36)
        x, y = Drawing(at.pos, at.scale).at(np.stack([gx, 0 * gx, gz], -1).reshape(-1, 3) @ at.R.T)
        d = np.full(len(x), 99.0)
        for l in limbs:
            for (ax, ay, ar), (bx, by, br) in zip(l.line[:-1], l.line[1:]):
                ex, ey = bx - ax, by - ay
                t = np.clip(((x - dx - ax) * ex + (y - dy - ay) * ey) / max(ex * ex + ey * ey, 1e-9), 0, 1)
                d = np.minimum(d, np.hypot(x - dx - ax - t * ex, y - dy - ay - t * ey) - 0.8 * (ar + (br - ar) * t))
        v = step(soft, -1.0, d).reshape(gx.shape)
        v[[0, -1]] = 0
        v[:, [0, -1]] = 0
        Image.fromarray(np.uint8(np.round(255 * v))).save(os.path.join(OUT, name + '_shade.png'), optimize=True)

    def knot(at, x, y, h, r):
        return at.at(x, y, h), r / at.k
    # name: arms, knots, (how light the bark is, its sides against the top, sawn wood). log_a lies in the shade of a tree and needs lighter colours
    a = Spot((-1.7081, 0, -0.8281), 0, 1.0)
    wood['log_a'] = [arm(a, [(550, 704.4, 0.039, 7.2), (557, 703, 0.038, 7.1), (566, 700.6, 0.036, 6.1), (575, 698.4, 0.036, 5.2), (583, 696, 0.038, 4.9), (592, 692, 0.042, 4.8), (602, 687.5, 0.045, 5.2), (611, 683.4, 0.047, 5.9)], (0, (-0.48, 0.84, 0.25), 0.50), (1, (0.90, 0.10, -0.42), 0.60)),
                     arm(a, [(583, 697, 0.038, 4.5), (581.5, 701.5, 0.036, 4.8), (579, 707, 0.034, 5.5), (576, 713.6, 0.034, 6.4)], (1, (-0.74, -0.22, 0.64), 0.60)),
                     arm(a, [(577, 697.6, 0.040, 3.2), (570, 694.2, 0.050, 2.7), (565, 691.8, 0.061, 2.6), (560, 689.4, 0.074, 2.8)], (1, (-0.80, 0.30, -0.52), 0.50))], [knot(a, 567, 698.6, 0.058, 2.6)], (1.34, -0.40, 'f0b77e')
    b = Spot((1.4838, 0, 0.6947), 0, 0.95)
    wood['log_b'] = [arm(b, [(1126.6, 899.5, 0.035, 6.0), (1135, 896.9, 0.034, 5.7), (1145, 893.4, 0.038, 5.5), (1156, 889.4, 0.043, 5.2), (1168, 886.2, 0.047, 5.0), (1180, 884.5, 0.047, 4.6), (1192, 882.6, 0.046, 4.0), (1204, 879.8, 0.044, 3.8), (1216, 875.4, 0.045, 4.3), (1224, 871.8, 0.048, 5.4), (1232.6, 868.9, 0.049, 5.7)], (0, (-0.62, 0.72, 0.30), 0.40), (1, (0.93, 0.15, -0.33), 0.70)),
                     arm(b, [(1228.4, 868.8, 0.052, 4.6), (1228, 866.8, 0.064, 4.2), (1227.8, 865.8, 0.070, 4.0)], (1, (-0.05, 0.93, 0.36), 0.15)),
                     arm(b, [(1168, 884.4, 0.047, 3.8), (1175.8, 877.6, 0.058, 3.4), (1183.2, 871.8, 0.073, 3.5), (1188.1, 865.6, 0.088, 3.8), (1191.6, 859.8, 0.103, 4.4), (1194.3, 855.6, 0.112, 4.0)], (1, (0.35, 0.55, -0.75), 0.50)),
                     arm(b, [(1186, 884.4, 0.044, 3.8), (1193, 888.9, 0.038, 3.6), (1200, 891.9, 0.032, 3.8), (1207, 894.5, 0.030, 4.7), (1214, 896.4, 0.032, 5.7), (1220, 896.4, 0.030, 4.9)], (1, (0.92, 0.20, 0.10), 0.60)),
                     arm(b, [(1214, 895.6, 0.036, 4.4), (1213.8, 893.8, 0.047, 3.7), (1213.6, 892.8, 0.053, 3.5)], (1, (-0.10, 0.92, 0.35), 0.20))], [knot(b, 1206.5, 892.8, 0.040, 3.9), knot(b, 1190.8, 861.4, 0.104, 4.4)], (0.98, 0.10, 'be8a55')
    c = Spot((0.7117, 0, 1.2898), 0, 0.98)
    wood['log_c'] = [arm(c, [(999.5, 991.4, 0.032, 5.9), (1008.4, 984.8, 0.034, 5.7), (1018.6, 977.3, 0.039, 5.3), (1027.4, 969.3, 0.044, 5.1), (1035.4, 962.6, 0.047, 5.3), (1044.5, 958.2, 0.048, 5.5), (1053.4, 955.4, 0.048, 5.2), (1062, 953.2, 0.048, 5.2), (1072, 951.8, 0.047, 6.5), (1082.8, 950.4, 0.047, 7.6)], (0, (-0.80, 0.50, 0.33), 0.50), (1, (0.92, 0.05, -0.38), 0.50)),
                     arm(c, [(1034, 962.4, 0.046, 3.9), (1024, 960.0, 0.044, 3.9), (1014, 958.6, 0.042, 4.0), (1004, 957.8, 0.040, 4.4), (996, 958.1, 0.036, 4.5), (988, 960.8, 0.031, 4.1), (979, 963.4, 0.028, 4.2), (970.2, 966, 0.028, 4.5)], (1, (-0.76, 0.60, 0.25), 0.40)),
                     arm(c, [(998, 957.2, 0.038, 3.6), (991, 954.8, 0.042, 3.4), (984, 953.2, 0.046, 3.6)], (1, (-0.70, 0.67, 0.25), 0.40)),
                     arm(c, [(1053, 955, 0.050, 3.5), (1050.6, 947.8, 0.080, 3.0), (1049.1, 939, 0.125, 4.0), (1049.4, 933, 0.158, 4.0), (1050.7, 928, 0.184, 3.0)], (1, (0.10, 0.60, -0.80), 0.50))], [knot(c, 1057, 952.8, 0.054, 5.0), knot(c, 1021, 974.2, 0.050, 3.6), knot(c, 998, 956.4, 0.047, 3.7)], (1.16, 0.15, 'b98650')
    tones = json.load(open('wood_tones.json')) if os.path.exists('wood_tones.json') else {}                 # fitted by woodfit.py
    for name, at, dx, dy in (('log_a', a, 4, 5), ('log_b', b, 4, 5), ('log_c', c, 5, 8)):
        shade_picture(name, at, wood[name][0], dx, dy)
    for i, (name, (limbs, knots, (light, side, sawn))) in enumerate(wood.items()):

        def f(P, limbs=limbs, knots=knots, i=i):
            d = None
            for l in limbs:
                e = l(P)
                d = e if d is None else smin(d, e, 0.010)
            for c, r in knots:
                d = smin(d, sphere(P, c, r), 0.012)
            return d + 0.0020 * noise(P, 17.0, 5 + i) + 0.0008 * noise(P, 50.0, 8 + i)

        def paint(P, N, limbs=limbs, light=light, side=side, sawn=sawn, i=i, own=tones.get(name)):
            k = np.stack([l.near(P) for l in limbs]).argmin(0)
            c = flat(P, '7b4629')
            for j, l in enumerate(limbs):
                m = np.flatnonzero(k == j)
                if len(m):
                    w, t = l.grain(P[m], 2.2, 6.0, 3 + i), l.grain(P[m], 6.0, 14.0, 13 + i)
                    q = mix(c[m], '4a2413', 0.70 * step(0.02, 0.45, w))
                    c[m] = mix(q, 'a05f36', 0.60 * step(0.02, 0.45, -w)) * (1 + 0.18 * t)[:, None]
            c = mix(c, 'b87d4b', 0.45 * step(0.72, 0.98, N[:, 1]))
            c = mix(c, 'a4663a' if side > 0 else '3c1e10', abs(side) * step(0.50, -0.15, N[:, 1]))
            c *= light
            for l in limbs:
                for p, n, r, h in l.cuts:
                    v = P - p
                    d = np.linalg.norm(v - (v @ n)[:, None] * n, axis=1) / (r * np.sqrt(1 - h * h))
                    on = step(0.35, 0.75, N @ n) * step(-0.0065, -0.0030, v @ n - h * r) * step(1.25, 1.05, d)
                    face = flat(P, sawn) * (1 - 0.13 * step(0.25, 0.75, np.cos(d * 13.0)) * step(0.95, 0.80, d))[:, None]        # sawn wood with soft rings
                    c = mix(c, '5a3320', 0.70 * on)                                                             # its rim of bark
                    c = mix(c, face, on * step(0.92, 0.74, d))
            for j, l in enumerate(limbs if own else ()):
                m = np.flatnonzero(k == j)
                if len(m):
                    c[m] *= l.tone(P[m], own[j])
            return np.clip(c, 0, 1)
        q = np.concatenate([np.concatenate([l.C - l.r[:, None], l.C + l.r[:, None]]) for l in limbs])
        save_loose(name, [Part('wood', f, q.min(0) - 0.012, q.max(0) + 0.012, 0.0065, 1900, paint)], 512, (0.45, 0.30, 0.22), 0.06)


# ---------------------------------------------------------------- stones
def rim(a, b):
    """A face that is seen exactly from its side, so it draws the outline from pixel a to pixel b; the stone lies on the right of that way."""
    x, y = b[0] - a[0], a[1] - b[1]
    return -y * Drawing.X + x * Drawing.Y


class Chunk:
    """The large flat faces of a broken stone: direction, mark on the painting, colour. Directions count as seen in the painting (right, up, towards the viewer); without one the face goes through three marks.
    A mark (x, y, None, i) lies where that pixel shows face number i, so two faces meet exactly at a crease of the painting."""

    def __init__(self, spot, faces, k=0.0040):
        self.spot, self.A, self.o, self.k = spot, [], [], k
        for n, q, _ in faces:
            if n is None:
                p, u, v = [self.place(m) for m in q]
                n = np.cross(u - p, v - p)
                n = unit3(n if n[1] > 0 else -n)
            else:
                n, p = unit3(n) @ spot.R, self.place(q)
            self.A.append(n)
            self.o.append(float(n @ p))
        self.A, self.o, self.colour = np.array(self.A, F32), np.array(self.o, F32), np.array([hexc(f[2]) for f in faces], F32)

    def place(self, q):
        if q[2] is not None:
            return self.spot.at(*q)
        p, e, n = self.spot.at(q[0], q[1], 0.0), self.spot.at(q[0], q[1], 0.1), self.A[q[3]]
        return p + (e - p) * (self.o[q[3]] - n @ p) / (n @ (e - p))

    def crack(self, P, a, b, i, seed, wide=0.0016):
        """A fine crack on face i from pixel a to pixel b, thin at both ends."""
        a, b = self.place((*a, None, i)), self.place((*b, None, i))
        l = np.linalg.norm(b - a)
        u, q = (b - a) / l, P - (a + b) / 2
        d = np.abs(q @ np.cross(u, self.A[i]) + 0.0040 * noise(P, 38.0, seed) + 0.0014 * noise(P, 120.0, seed + 1))
        w = wide * step(l * 0.55, l * 0.25, np.abs(q @ u))
        return step(1.0, 0.3, d / np.maximum(w, 1e-5)) * step(0.4, 0.7, (P @ self.A.T - self.o)[:, i] / 0.01 + 1)

    def __call__(self, P, use=None, k=None):
        """Distance to the body between these faces, its edges softly worn; k: how round they are."""
        i, k = slice(None) if use is None else list(use), k or self.k
        v = (np.asarray(P, F32) @ self.A[i].T - self.o[i]) / k
        m = v.max(1)
        return (m + np.log(np.exp(np.maximum(v - m[:, None], -30)).sum(1))) * k

    def paint(self, P, N):
        """The colour of the face that a point lies on, soft over the edges."""
        w = np.exp(-np.abs(P @ self.A.T - self.o) / 0.004 + 6 * (N @ self.A.T - 1))
        return (w @ self.colour) / w.sum(1, keepdims=True)


def worn(f, P, N, e=0.006):
    """How much the surface bends: about 1 on a sharp edge, 0 on a face, below 0 in a groove."""
    a = np.cross(N, np.where(np.abs(N[:, 1:2]) < 0.8, A3(0, 1, 0)[None], A3(1, 0, 0)[None]))
    a /= np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-6)
    b = np.cross(N, a)
    return sum(f((P + s * e * t).astype(F32)) for t in (a, b) for s in (-1, 1)) / e - 4 * f(P) / e


def cushion(lobes, colours, seed):
    """Moss: a few soft lobes that melt into one pad, each with its colour."""
    def f(P):
        d = None
        for c, r in lobes:
            e = ellipsoid(P, c, r)
            d = e if d is None else smin(d, e, 0.022)
        return d + 0.0022 * noise(P, 40.0, seed) + 0.0008 * noise(P, 90.0, seed + 1)

    def paint(P, N):
        q = P[:, None] - np.array([c for c, _ in lobes], F32)[None]
        w = np.exp(-(q ** 2).sum(2) / 0.0005)
        c = (w @ np.array([hexc(h) for h in colours], F32)) / w.sum(1, keepdims=True)
        c = c * (1 + 0.10 * step(0.40, 0.95, N[:, 1]) + 0.10 * fbm(P, 60.0, 2, seed + 3))[:, None]
        c = mix(c, '8c8038', 0.65 * step(0.15, -0.50, N[:, 1]))
        return mix(c, '93862f', 0.40 * step(0.15, 0.60, fbm(P, 60.0, 2, seed + 2)))
    lo, hi = np.min([np.subtract(c, r) for c, r in lobes], 0) - 0.012, np.max([np.add(c, r) for c, r in lobes], 0) + 0.012
    return f, lo, hi, paint


def stones():
    def grey(rock, faces, high, moss, cracks, seed):
        def paint(P, N):
            c = faces.paint(P, N) * (1 + 0.10 * fbm(P, 9.0, 3, seed) + 0.06 * fbm(P, 42.0, 2, seed + 4))[:, None]
            w = worn(rock, P, N)
            c = c * (0.93 + 0.07 * step(0.35 * high, 0.75 * high, P[:, 1]))[:, None]
            c = mix(c, 'f8f6ef', 0.75 * step(0.72 * high, high, P[:, 1]) * step(0.0, 0.6, N[:, 1]))
            c = mix(c, 'efece4', 0.70 * step(0.22, 0.80, w) * step(0.30, 0.85, N[:, 1]))
            c = mix(c, '6e6058', 0.50 * step(-0.15, -0.70, w))
            for i, q in enumerate(cracks):
                c = mix(c, '63564f', 0.62 * faces.crack(P, *q, seed + 20 + 2 * i))
            if moss:
                c = mix(c, '4f4335', 0.60 * step(0.012, 0.0, moss(P)))                                    # dark where the moss lies on it
            return mix(c, '7d6a50', 0.50 * step(0.040, 0.0, P[:, 1]))
        return paint
    done = {}
    # stone_a: a small mountain with a low ledge on its left; the front is broken off along both
    a = Spot((1.6667, 0, 0.0), 20, 1.08)
    p = (1212, 755.5, 0.162)
    s = Chunk(a, [((-0.31, 0.78, 0.55), p, 'ccc3b9'), ((-0.10, 0.76, 0.64), p, 'b3abad'), ((0.20, 0.78, 0.60), (1216, 757, 0.158), 'a9a4a8'), (rim((1194.6, 767.5), (1212, 756.0)), (1204, 761.0, 0.135), 'ddd8cc'), (rim((1192.5, 774), (1196.6, 766)), (1194.5, 770, 0.10), 'd6cfc0'),
                  (rim((1210, 756), (1217, 757)), (1213, 756, 0.158), 'd6d2c8'), (rim((1216, 757), (1243.5, 778)), (1230, 767.5, 0.09), 'b4aaa2'), ((0.72, 0.68, 0.14), (1232, 780, None, 2), 'a3928a'), ((-0.1, 0.40, -0.92), (1212, 757, 0.135), 'b4aaa0'),
                  ((-0.30, 0.22, 0.93), (1208, 783.5, None, 1), 'c2a899'), ((0.55, 0.30, 0.78), (1226, 788, None, 2), 'b49c8e'), (rim((1244, 778), (1244, 790)), (1244, 784, 0.030), 'ae9c90'), (rim((1181, 790), (1181.8, 778)), (1181.3, 785, 0.030), 'cdbfae'), ((0, -1, 0), (1213, 790, -0.022), '7d6a50'),
                  ((-0.12, 0.98, 0.16), (1187, 780.8, None, 9), 'dfd9cd'), ((0.80, 0.55, 0.24), (1192.5, 780, None, 9), 'c0b6ae'), (rim((1182, 775.5), (1192, 773)), (1187, 774, 0.050), 'dcd6ca')])
    back = unit3((0, 0.16, -1.0))                                                                               # nobody sees the back in the picture: it ends the stone in time
    rock = lambda P: smax(smax(smin(s(P, range(0, 9), 0.0045), s(P, (14, 15, 16), 0.0060), 0.005), s(P, range(9, 14), 0.0055), 0.012), P @ back - 0.1340, 0.012) + 0.0010 * noise(P, 17.0, 3)
    f, lo, hi, paint = cushion([(a.at(x, y, h), (r, r, r)) for x, y, h, r in ((1225.3, 795.3, 0.023, 0.0265), (1230.3, 791.6, 0.029, 0.0260), (1235, 788.6, 0.034, 0.0255), (1239.3, 786, 0.036, 0.0245), (1234.5, 793.4, 0.015, 0.0250))],
                               ('d8be50', 'cdb75c', 'd6c587', 'e0d3ae', 'b5a34f'), 6)
    done['stone_a'] = [Part('rock', rock, (-0.20, -0.03, -0.15), (0.20, 0.18, 0.15), 0.0060, 640, grey(rock, s, 0.155, f, [((1199, 785.5), (1216, 788.5), 9), ((1201, 766), (1199.5, 777), 0), ((1204, 768), (1222, 776), 8)], 3)), Part('moss', f, lo, hi, 0.0050, 460, paint)]
    # stone_b: an uneven block with a light warm face to the left, a large one towards the viewer, a dark hollow below it, and a lower dark block at the right that leaves a notch in the outline
    b = Spot((-0.4, 0, 1.2898), 0, 1.05)
    u, v = (762, 958.0, 0.072), (786.5, 966.5, 0.082)
    e = Chunk(b, [(None, (u, v, (793, 938, 0.172)), 'f2dcbc'), (None, (v, (795.5, 937, 0.174), (812, 977, 0.057)), 'aea5a0')])
    e = unit3(e.place((812, 977, None, 1)) - e.place((787, 967, None, 1)))
    d = A3(-0.10, 0.10, 1.0) @ b.R
    t = Chunk(b, [(None, (u, v, (793, 938, 0.172)), 'f2dcbc'), (None, (v, (795.5, 937, 0.174), (812, 977, 0.057)), 'aea5a0'), ((0.45, 0.33, 0.83), (815.5, 975, None, 1), 'a89a90'), ((d - (d @ e) * e) @ b.R.T, (787, 967, None, 1), '4e4229'), ((-0.58, 0.22, 0.785), (772, 961.5, None, 0), 'b08e7c'),
                  (rim((756, 976), (756.5, 963)), (756.5, 967, 0.045), 'c0ae98'), (rim((757.5, 960), (787, 936.5)), (774, 946.8, 0.110), 'e6d6b8'), (rim((789, 935.0), (812, 934.0)), (801, 934.5, 0.176), 'dcd2c0'), (rim((813, 934.5), (826, 953)), (820, 944.5, 0.130), 'a89e96'), (rim((846.3, 966), (845.5, 980)), (846, 970, 0.045), '6c625c'),
                  ((-0.2, 0.40, -0.90), (798, 936, 0.120), 'b8aea4'), ((0, -1, 0), (800, 975, -0.024), '7d6a50'),
                  (rim((824, 949.5), (840, 953.5)), (832, 951.5, 0.100), '9c928c'), (rim((840, 953.5), (846.3, 965)), (843, 959, 0.075), '847a74'), ((0.35, 0.62, 0.70), (832, 955.5, None, 2), 'aea096')])
    rear = unit3((0, 0.05, -1.0))
    block = lambda P: smax(smin(t(P, (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11), 0.0032), t(P, (0, 1, 2, 3, 4, 5, 6, 9, 10, 11, 12, 13, 14), 0.0040), 0.011), P @ rear - 0.0770, 0.012) + 0.0014 * noise(P, 14.0, 8) + 0.0008 * noise(P, 40.0, 9)
    cracks = [((820.5, 949), (828, 953), 1), ((828, 953), (831, 958), 1), ((776, 955), (783, 949), 0), ((800, 946), (806, 960), 1)]
    B, rng, bl = Bunch(), np.random.default_rng(5), petal(na=4, m=2, width=1.0, dome=0.40, bend=0.45, tip=0.45, belly=0.55)
    for x, y, h, lean, count, size in ((804, 987.0, 0.0, (-0.10, 1.0, 0.45), 15, 0.041), (824, 985.5, 0.0, (0.30, 1.0, 0.40), 15, 0.039)):         # two bright tufts at the foot
        c, ax = b.at(x, y, h), unit3(lean)
        F = frame(ax, (0, 0, 1))
        for i in range(count):
            w, o = i * 2.4 + 0.3 * rng.normal(), 0.92 * np.sqrt((i + 0.4) / count)                                # from the middle outwards
            d = ax + o * (np.cos(w) * F[:, 0] + np.sin(w) * F[:, 2])
            l = size * (1.08 - 0.30 * o + 0.08 * rng.normal())
            B.leaf(bl, c - 0.012 * ax + 0.012 * o * (np.cos(w) * F[:, 0] + np.sin(w) * F[:, 2]), frame(d, ax - 0.4 * d), (l, l * 0.44, l * 0.44), np.clip(0.80 - 0.42 * o + 0.30 * bl[3] - 0.10 + 0.05 * rng.normal(), 0.02, 0.98), soft=c - 0.06 * ax, mix_n=0.75)
    done['stone_b'] = [Part('rock', block, (-0.25, -0.03, -0.18), (0.25, 0.21, 0.20), 0.0055, 1300, grey(block, t, 0.175, None, cracks, 8))], B
    # stone_c: a smooth pebble, longer than wide: turned one way it looks flat, the other way it stands up
    turn = rot(0, 30, 0)

    def pebble(P):
        d = ellipsoid(P, (0, 0.028, 0), (0.080, 0.0445, 0.0555), turn)
        for m, o in (((0.55, 0.80, 0.25), 0.0445), ((-0.75, 0.45, 0.48), 0.0545), ((0.10, 0.55, -0.83), 0.0450)):               # water has worn it flat here and there
            d = smax(d, (P - A3(0, 0.028, 0)) @ unit3(m) - o, 0.024)
        return d + 0.0030 * noise(P, 13.0, 12)

    def pink(P, N):
        c = flat(P, 'd9bdb2') * (1 + 0.10 * fbm(P, 20.0, 3, 12))[:, None]
        c = mix(c, 'cfc4c4', 0.80 * step(0.40, 0.95, N[:, 1]))
        c = mix(c, 'a07e72', 0.30 * step(0.25, 0.65, fbm(P, 60.0, 3, 31)))
        return mix(c, '9a7a68', 0.45 * step(0.0, -0.7, N[:, 1]))
    done['stone_c'] = [Part('rock', pebble, (-0.095, -0.03, -0.08), (0.095, 0.085, 0.08), 0.005, 400, pink)]
    for name, parts in done.items():
        parts, B = parts if isinstance(parts, tuple) else (parts, None)
        save_loose(name, parts, 256 if name == 'stone_c' else 512, (0.42, 0.38, 0.36), B=B)


# ---------------------------------------------------------------- watering can, origin at the grip, spout towards +X
def can():
    """A plain grey can as painted: a thick round rim, a smooth body that widens to a light foot, a round hoop, a slim steep spout close to the body with a thick round rose."""
    top, bot = -0.1190, -0.3650
    rose, neck = np.array([0.146, top + 0.044, 0]), np.array([0.1110, top - 0.001, 0])
    n = (rose - neck) / np.linalg.norm(rose - neck)
    seen = np.radians(163)                                                      # the side that faces the camera of the key picture; the spout is to its left

    def body(P):
        d = cone(P, (0, bot + 0.030, 0), (0, top - 0.02, 0), 0.0895, 0.0745)
        d = smin(d, smax(np.hypot(P[:, 0], P[:, 2]) - 0.0955, np.abs(P[:, 1] - bot - 0.012) - 0.012, 0.010), 0.028)      # the foot
        d = smax(d, bot - P[:, 1], 0.008)
        d = smax(d, P[:, 1] - top, 0.008)
        d = smin(d, ring(P, (0, top - 0.002, 0), (0, 1, 0), 0.0667, 0.0106), 0.008)
        d = smax(d, -cyl(P, (0, bot + 0.09, 0), (0, top + 0.06, 0), 0.0565, 0.012), 0.006)
        d = smin(d, tube(P, [(0.064, top - 0.165, 0), (0.092, top - 0.078, 0), neck], [0.0240, 0.0140, 0.0130], 0.01), 0.016)
        d = smin(d, cone(P, neck, rose - n * 0.028, 0.0130, 0.0260), 0.012)
        d = smin(d, cyl(P, rose - n * 0.032, rose + n * 0.014, 0.0590, 0.0205), 0.006)                            # a thick round head
        return smax(d, 0.080 - np.linalg.norm(P - (rose + n * 0.0885).astype(F32), axis=1), 0.007)                # its face is a little hollow

    def handles(P):
        t = np.linspace(0, np.pi, 17)
        hoop = np.stack([0.0670 * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** 0.80, top - 0.006 + (0.006 - top) * np.sin(t) ** 0.72, 0 * t], 1)          # its highest point is the origin
        d = tube(P, hoop, [0.0098] * 17, 0.0)
        return np.minimum(d, tube(P, bezier(A3(-0.070, top - 0.010, 0), A3(-0.138, top - 0.012, 0), A3(-0.082, top - 0.150, 0), 11), [0.0095] * 12, 0.0))

    def paint(P, N):
        c = flat(P, '4e4d50')
        r = np.hypot(P[:, 0], P[:, 2])
        da = np.mod(np.arctan2(P[:, 0], P[:, 2]) - seen + np.pi, 2 * np.pi) - np.pi                             # 0 towards the camera of the key picture, negative on the side of the spout
        h = (P[:, 1] - bot) / (top - bot)
        wall = step(0.103, 0.097, r) * step(top + 0.004, top - 0.004, P[:, 1])
        c = mix(c, 'a8a199', 0.92 * np.exp(-((da + 1.08) / 0.42) ** 2) * wall * step(-0.10, 0.45, h))          # the light side
        c = mix(c, '7a746f', 0.85 * step(0.20, 0.62, da) * step(2.4, 1.4, da) * wall * step(0.02, 0.35, h))   # light that comes back from the side of the trousers
        c = mix(c, '3c3738', 0.6 * step(0.0, -0.7, N[:, 1]))
        c = mix(c, '2a2622', 0.55 * wall * step(top - 0.030, top - 0.012, P[:, 1]))                             # shade under the rim
        foot = step(bot + 0.040, bot + 0.018, P[:, 1]) * step(-0.5, 0.1, N[:, 1]) * step(0.075, 0.085, r)
        c = mix(c, 'd4b087', foot * (0.06 + 0.90 * np.exp(-((da + 1.05) / 0.58) ** 2)))
        rim = step(top - 0.010, top - 0.001, P[:, 1]) * step(0.052, 0.058, r) * step(0.082, 0.078, r)
        c = mix(c, 'd6d0c8', rim * (0.55 + 0.45 * np.exp(-((np.abs(da) - 1.1) / 0.6) ** 2)))
        spout = step(0.088, 0.100, P[:, 0])
        c = mix(c, '857d74', 0.75 * spout)
        c = c * (1 + 0.06 * fbm(P * A3(8, 30, 8), 1.0, 2, 5))[:, None]
        ins = step(0.0610, 0.0580, r) * step(top + 0.006, top - 0.006, P[:, 1])
        c = mix(c, '0e0c07', ins * lerp(0.70, 1.0, step(top - 0.002, top - 0.030, P[:, 1])))
        q = P - rose.astype(F32)
        v = q @ n.astype(F32)
        rr = np.linalg.norm(q - v[:, None] * n.astype(F32), axis=1)
        on = step(-0.044, -0.030, v) * spout
        c = mix(c, '8e8580', 0.90 * on)
        up = q[:, 1] / np.maximum(rr, 0.01)
        c = mix(c, 'd2c8c0', 0.85 * on * np.exp(-((rr - 0.050) / 0.010) ** 2) * step(-0.010, 0.004, v) * step(-0.9, 0.5, up))
        c = mix(c, '5a534e', 0.70 * on * np.exp(-((rr - 0.034) / 0.006) ** 2) * step(-0.004, 0.004, v))
        c = mix(c, '857d77', 0.85 * on * step(0.0300, 0.0230, rr) * step(-0.004, 0.004, v))                     # the hollow face
        face = step(0.0330, 0.0300, rr) * step(-0.010, -0.004, v) * on
        u, w = q @ np.cross(n, [0, 0, 1.0]).astype(F32), q[:, 2]
        dots = step(0.0036, 0.0022, np.hypot((u + 0.1) % 0.0135 - 0.00675, (w + 0.1) % 0.0135 - 0.00675))
        return mix(c, '4a4644', 0.60 * face * dots)
    parts = [Part('can', body, (-0.12, bot - 0.02, -0.12), (0.24, top + 0.12, 0.12), 0.0050, 3000, paint, texel=1.0),
             Part('handles', handles, (-0.17, bot, -0.03), (0.10, 0.03, 0.03), 0.0050, 1000, paint, texel=0.8)]
    build(parts, hide_depth=0.003)
    F = union(parts)
    shade(parts, F, reach=0.08, n=20, steps=5)
    nt, V = save_plant(os.path.join(OUT, 'watering_can.glb'), 'watering_can', None, None, parts, wood_size=512, wood_tint=(0.45, 0.45, 0.48), wood_rough=0.55)
    print(f'{time.time() - t0:5.1f}s watering_can', nt, 'triangles', np.round(V.max(0) - V.min(0), 2))


def spline(P, n):
    """n places on a soft line through the given ones."""
    P = np.asarray(P, float).reshape(len(P), -1)
    Q = np.concatenate([2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]])
    t = np.linspace(0, len(P) - 1, n)
    i = np.minimum(t.astype(int), len(P) - 2)
    f = (t - i)[:, None]
    a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


def blade(B, mid, wide, tone, near, na=12, m=3, dome=0.42, edge=0.10):
    """A leaf along a traced line: half widths, tone at its foot and at its tip; its face looks towards near, its left edge is lighter."""
    t = np.linspace(0, 1, na + 1)
    C, w = spline(mid, na + 1), np.maximum(spline(np.asarray(wide)[:, None], na + 1)[:, 0], 0.0002)
    T = np.gradient(C, axis=0)
    S = np.cross(T, near)
    S /= np.linalg.norm(S, axis=1, keepdims=True)
    N = np.cross(S, T)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    s = np.linspace(-1, 1, 2 * m + 1)
    V = C[:, None] + S[:, None] * (w[:, None] * s)[..., None] + N[:, None] * (w[:, None] * (dome * (1 - s ** 2) - 0.12 * np.exp(-(s / 0.22) ** 2)))[..., None]
    n = np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0))
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-12)
    n[-1] = n[-2]
    k = np.arange((na + 1) * (2 * m + 1)).reshape(na + 1, 2 * m + 1)
    a, b, c, d = k[:-1, :-1].ravel(), k[:-1, 1:].ravel(), k[1:, 1:].ravel(), k[1:, :-1].ravel()
    F = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    v = tone[0] + (tone[1] - tone[0]) * t[:, None] ** 1.3 - edge * s * (0.3 + 0.7 * t[:, None]) - 0.04 * np.exp(-(s / 0.15) ** 2)
    uv = np.stack([np.repeat(0.04 + 0.92 * t[:, None], 2 * m + 1, 1), np.clip(v, 0.02, 0.98)], 2)
    B.add(V.reshape(-1, 3), n.reshape(-1, 3), F, uv.reshape(-1, 2))


# ---------------------------------------------------------------- daisies, origin at the grip, growing along +Y
def daisies():
    """The bunch in Leina's hand, measured on the painting: two white flowers with orange hearts, one broad upright leaf, olive leaves to the sides, a red root."""
    heads = [((0.0365, 0.2075, 0.040), (0.26, 0.20, 0.94), 0.0460, 5), ((-0.060, 0.194, 0.034), (-0.40, 0.10, 0.91), 0.0375, 5)]
    turn = [(101, 172, 225, 287, 11), (69, 152, 249, 353, 305)]                 # where the petals of each flower point, in degrees

    def petals(P):
        d = np.full(len(P), 9.0, F32)
        for (c, q, r, n), ways in zip(heads, turn):
            A = frame(q, (0, 1, 0.1))
            c = np.array(c)
            for k in range(n):
                a = np.radians(ways[k])
                o = np.cos(a) * A[:, 0] + np.sin(a) * A[:, 2]
                up = A[:, 1] + 0.34 * o                                             # petals open like a cup
                up /= np.linalg.norm(up)
                o2 = np.cross(np.cross(up, o), up)
                R = np.stack([o2, up, np.cross(o2, up)], 1)
                d = smin(d, ellipsoid(P, c + o * r * 0.55 + A[:, 1] * 0.004, A3(r * 0.52, r * 0.15, r * 0.40), R), 0.003)
        return d

    def eyes(P):
        d = np.full(len(P), 9.0, F32)
        for c, q, r, n in heads:
            A = frame(q, (0, 1, 0.1))
            d = np.minimum(d, ellipsoid(P, np.array(c) + A[:, 1] * 0.0085, A3(r * 0.31, r * 0.25, r * 0.28), A))
        return d

    def stems(P):
        d = tube(P, [(-0.0100, -0.080, 0), (0.0030, -0.066, -0.007), (0.0130, -0.040, -0.013), (0.0125, -0.010, -0.010), (0.0070, 0.014, -0.002), (0.0100, 0.040, 0), (0.0085, 0.062, -0.002), (0.0030, 0.150, -0.004)], [0.0060, 0.0070, 0.0078, 0.0080, 0.0086, 0.0088, 0.0088, 0.0075])
        for c, q, r, n in heads:
            c, q = np.array(c), np.array(q) / np.linalg.norm(q)
            d = smin(d, tube(P, [(0.0080, 0.054, 0), c * [0.45, 0.62, 0.2], c - q * 0.022, c - q * 0.004], [0.0070, 0.0062, 0.0062, 0.0090], 0.01), 0.005)
        return d

    def root(P):
        d = tube(P, [(-0.0100, -0.078, 0), (-0.0132, -0.092, 0.002), (-0.0155, -0.109, 0.003), (-0.0172, -0.127, 0.002)], [0.0085, 0.0148, 0.0148, 0.0062], 0.009)
        return smin(d, tube(P, [(-0.0172, -0.125, 0.002), (-0.0186, -0.140, 0.002), (-0.0180, -0.153, 0.003)], [0.0050, 0.0034, 0.0018]), 0.004)

    def white(P, N):
        c = mix(flat(P, 'fbf7ee'), 'd9cfc0', 0.55 * step(0.2, -0.8, N[:, 1]))
        for o, q, r, n in heads:
            c = mix(c, 'e9b07a' if r > 0.04 else 'cfc3a2', 0.62 * np.exp(-(np.linalg.norm(P - np.array(o, F32), axis=1) / (r * 0.46)) ** 2))
        o = np.array(heads[0][0]) + A3(0.024, -0.007, 0)
        return mix(c, 'eeb27c', 0.72 * np.exp(-(np.linalg.norm(P - o.astype(F32), axis=1) / 0.021) ** 2))              # the warm shade on the right flower
    lo, hi = (-0.12, -0.19, -0.07), (0.14, 0.29, 0.11)
    parts = [Part('petals', petals, lo, hi, 0.0032, 2400, white, texel=1.3),
             Part('eyes', eyes, lo, hi, 0.0044, 320, lambda P, N: mix(np.where((P[:, 0] > 0)[:, None], flat(P, 'c8621f'), flat(P, '8a7c55')), 'a34c16', 0.6 * step(0.3, -0.6, N[:, 1]) * (P[:, 0] > 0)), texel=0.8),
             Part('stems', stems, lo, hi, 0.0048, 700, lambda P, N: mix(mix(flat(P, '4a4814'), '2c2c0c', 0.6 * step(0.3, -0.6, N[:, 1])), '2a0f06', 0.94 * step(0.095, 0.060, P[:, 1])), texel=0.6),
             Part('root', root, lo, hi, 0.0044, 380, lambda P, N: mix(flat(P, '82381f'), '4a1c10', np.clip(0.5 * step(0.3, -0.7, N[:, 1]) + 0.9 * step(-0.132, -0.148, P[:, 1]) + 0.5 * step(-0.090, -0.078, P[:, 1]), 0, 1)), texel=0.6)]
    build(parts, hide_depth=None)
    shade(parts, union(parts), reach=0.05, n=16, steps=4)
    olive = palette([(0.0, '1d2807', '28350a', '36440f'), (0.30, '33420a', '46540e', '5c6714'), (0.58, '56640f', '6f7a16', '8a8c1e'), (0.80, '7d8717', '9a9b20', 'b5ae2c'), (1.0, 'aca526', 'c4bc38', 'd8cf58')], seed=5)
    B = Bunch()
    near = np.array([-0.150, 0.391, 0.908])                                  # towards the viewer of the key picture
    #   middle line, half widths, tones at the foot and the tip, traced from the painting
    for mid, wide, tone in (
            ([[-0.0017, 0.192, -0.004], [0.0012, 0.2211, -0.004], [0.0067, 0.2517, -0.004], [0.0129, 0.2778, -0.004], [0.0188, 0.2972, -0.006]], [0.0095, 0.0174, 0.016, 0.0115, 0.0], (0.16, 0.62)),  # narrow top leaf
            ([[-0.0005, 0.1825, -0.012], [-0.008, 0.2061, -0.012], [-0.0181, 0.2279, -0.012], [-0.027, 0.2476, -0.012], [-0.0305, 0.2637, -0.012]], [0.0095, 0.0258, 0.0286, 0.0213, 0.0], (0.1, 0.24)),  # broad leaf behind the left flower
            ([[-0.0011, 0.1129, 0.012], [-0.0041, 0.1316, 0.02], [-0.0082, 0.1485, 0.024], [-0.0122, 0.1625, 0.02]], [0.0045, 0.0174, 0.0168, 0.0], (0.4, 0.56)),  # bright one in the middle
            ([[-0.028, 0.1089, 0.004], [-0.0476, 0.1032, 0.01], [-0.0658, 0.0893, 0.012], [-0.0789, 0.0683, 0.01]], [0.005, 0.0179, 0.0196, 0.0], (0.3, 0.52)),  # round one low on the left
            ([[0.0038, 0.096, -0.004], [-0.015, 0.1052, 0.004], [-0.0342, 0.1009, 0.002], [-0.0482, 0.0866, -0.002]], [0.0095, 0.0174, 0.014, 0.0], (0.06, 0.1)),  # its dark neighbour
            ([[0.0166, 0.1093, -0.002], [0.0368, 0.116, 0.002], [0.0631, 0.1098, 0.004], [0.085, 0.0865, 0.002], [0.0982, 0.0545, -0.002], [0.1069, 0.0071, -0.006]], [0.0067, 0.0168, 0.0252, 0.0263, 0.0202, 0.0], (0.1, 0.3)),  # large one that hangs on the right
            ([[0.0206, 0.0956, 0.012], [0.0371, 0.0848, 0.018], [0.0523, 0.0714, 0.018], [0.0675, 0.0578, 0.014]], [0.0062, 0.0157, 0.0129, 0.0], (0.3, 0.4)),  # small one low in the middle
            ([[0.0158, 0.0967, -0.01], [0.0396, 0.0819, -0.01], [0.0666, 0.0626, -0.01], [0.0885, 0.0356, -0.01]], [0.0073, 0.0179, 0.0174, 0.0], (0.02, 0.06)),  # dark one behind it
            ([[0.0039, 0.07, 0.01], [-0.001, 0.09, 0.014], [-0.0057, 0.1151, 0.016], [-0.0079, 0.1347, 0.012]], [0.0073, 0.0174, 0.0162, 0.0], (0.05, 0.16)),  # dark one at the stem
    ):
        blade(B, mid, wide, tone, near)
    nt, V = save_plant(os.path.join(OUT, 'daisies.glb'), 'daisies', B, olive, parts, wood_size=512, wood_tint=(0.6, 0.55, 0.5))
    print(f'{time.time() - t0:5.1f}s daisies', nt, 'triangles', np.round(V.max(0) - V.min(0), 2))


for k in sys.argv[2:]:
    if not k.startswith('--'):
        globals()[k]()
