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
IVY = (('44480d', '636512', '82831e'), ('5e650e', '92930f', 'aeab26'), ('666a10', '96941a', 'b6b030'), ('8a8a1e', 'b2aa2c', 'd4c248'))            # deep green to yellow-green: rim, middle, light of the leaf
STEMS = ((0.0, '2c1c0e'), (0.5, '74502a'), (1.0, 'ae8450')), ((0.0, '363a0c'), (0.5, '6e7010'), (1.0, 'aaa62c'))                            # brown and green
IVY_TONES = np.array([0.15, 0.40, 0.65, 0.90])


BLOOM = palette([(0.0, 'e9c9a0', 'f7ece0', 'fffaf2'), (0.42, 'e9c9a0', 'f7ece0', 'fffaf2'), (0.52, 'c8647c', 'e79aa8', 'f4bcc2'), (0.80, 'c8647c', 'e79aa8', 'f4bcc2'), (0.90, 'c98a24', 'e8b440', 'f2ca62'), (1.0, 'c98a24', 'e8b440', 'f2ca62')], seed=5, streak=0.0)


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


def ivy_picture():
    """The ivy: one row of leaves for each tone, in each row two round leaves and two pointed ones, and two ramps for the stems in the lowest strip."""
    y, x = np.meshgrid((np.arange(120) + 0.5) / 120 * 1.12 - 0.06, ((np.arange(128) + 0.5) / 128 - 0.5) * 1.12, indexing='ij')
    X, Y = 2 * x, 2 * y - 1
    pic = np.zeros((512, 512, 3))
    for i, ramp in enumerate(IVY):
        for j in range(4):
            r = np.hypot(X * (1.0 if j < 2 else 1.25), Y)
            t = 0.56 - 0.16 * step(0.80, 1.05, r) + 0.08 * Y                                    # one flat tone, hardly deeper at the rim, a little lighter to the tip
            t += (0.34 if j < 2 else 0.24) * np.exp(-(X / 0.06) ** 2) * step(0.95, 0.3, Y)               # the pale middle vein
            for k in (-0.60, -0.20, 0.20) if j < 2 else (-0.65, -0.35, -0.05, 0.25):
                t += (0.05 if j < 2 else 0.09) * np.exp(-((Y - k - 0.80 * np.abs(X)) / 0.06) ** 2) * step(0.95, 0.5, r)
            t += 0.16 * noise(np.stack([X.ravel() * 1.6, Y.ravel() * 1.6, np.full(X.size, 4.0 * i + j)], 1), 1.0, 41).reshape(X.shape) - 0.25 * step(-0.70, -1.05, Y)
            pic[120 * i:120 * i + 120, 128 * j:128 * j + 128] = shades(tuple(zip((0.0, 0.5, 1.0), ramp)), t)
    for j, ramp in enumerate(STEMS):
        pic[480:, 256 * j:256 * j + 256] = shades(ramp, np.linspace(0, 1, 256))
    return np.clip(pic, 0, 1)


def ivy_leaf(pointed=False, n=26, dome=0.022, bend=0.09):
    """A flat, soft leaf along +Y from 0 to 1 and 1 wide, top side +Z: round with a small notch at the stalk, or an oval with a soft point. Three rings and a middle."""
    a = np.arange(n) * 2 * np.pi / n
    if pointed:
        y = 0.5 - 0.5 * np.cos(a)
        x = 0.5 * np.sin(a) * (1 - 0.32 * y ** 2) * 1.12
    else:
        x, y = 0.52 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.88 * (1 - 0.13 * np.cos(a)), 0.5 - 0.5 * np.cos(a)
        y = y + 0.07 * np.exp(-(np.minimum(a, 2 * np.pi - a) / 0.30) ** 2) + 0.030 * np.exp(-((a - np.pi) / 0.30) ** 2)
    rim = np.stack([x, y], 1)
    rings = [(rim - [0, 0.5]) * k + [0, 0.5] for k in (1.0, 0.84, 0.48)]
    V = np.concatenate([np.concatenate([q, np.full((n, 1), h * dome)], 1) for q, h in zip(rings, (-0.75, 0.0, 0.8))] + [[[0, 0.5, dome]]])
    V[:, 2] += -bend * V[:, 1] ** 2 - (0.35 if pointed else 1.3) * dome * np.exp(-(V[:, 0] / 0.10) ** 2)
    i = np.arange(n)
    j = (i + 1) % n
    T = [np.stack([i + n * k, j + n * k, j + n * k + n], 1) for k in (0, 1)] + [np.stack([i + n * k, j + n * k + n, i + n * k + n], 1) for k in (0, 1)] + [np.stack([i + 2 * n, j + 2 * n, np.full(n, 3 * n)], 1)]
    T = np.concatenate(T)
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    T[f[:, 2] < 0] = T[f[:, 2] < 0][:, ::-1]
    f = np.where(f[:, 2:] < 0, -f, f)
    N = np.zeros_like(V)
    for k in range(3):
        np.add.at(N, T[:, k], f)
    return V, T, N / np.linalg.norm(N, axis=1, keepdims=True)


def stalk(B, pts, r, tone, sides=5, green=False):
    """A thin vine along the points pts, brown or green."""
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
    B.add(V, N, T, np.stack([0.5 * green + 0.5 * np.clip(tone + 0.15 * N[:, 1], 0.03, 0.97), np.full(len(V), 0.97)], 1))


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

    def __init__(self, pts, radii, seed, tone, knots=(), stubs=(), cloth=None, along=((0, 1), (1, 1))):
        self.p, self.r, self.seed, self.tone = np.asarray(pts, float), np.asarray(radii, float), seed, tone
        self.cloth, self.along = cloth, np.array(along, float)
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
            d = smax(d, (P - c.astype(F32)) @ e.astype(F32), 0.80 * r)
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
    w = lambda *a: np.array(a) / 181.0                                                # pixels of the painting to metres, at the tent
    # the frame: feet on the ground of the clearing, crossings on their lines of sight
    fl, fr, br, bl = S.ground((428.5, 590.5), 0.028), S.ground((655, 649.5), 0.040), S.ground((739.5, 605), 0.030), np.array([-0.78, 0.0, -0.45])
    apF, apB = S.on((534.5, 422), (0, 0, 0.28), (0, 0, 1)), S.on((582.5, 400), (0, 0, -0.20), (0, 0, 1))
    vF, vB = S.to(apF), S.to(apB)
    q_fr = [(517, 390), (526, 409), (534.5, 422), (546, 441), (554.5, 461), (565, 481), (577, 503), (590.5, 533), (603.5, 560), (614, 580), (627, 601), (640, 622), (658, 653.5)]
    q_fl = [(547, 390), (543, 400), (539.5, 411), (534.5, 422), (527.5, 441), (518.5, 460), (507.5, 480), (496, 500), (484.6, 520), (473, 540), (458.5, 561), (446, 575.5), (428.5, 590.5)]
    q_br = [(566, 378), (572, 388), (582.5, 400), (593, 411), (601, 421), (614, 440), (627, 458), (640, 474), (652, 489), (661.5, 501), (670, 511), (679, 521), (688, 531), (697, 542), (704, 551), (710, 560), (717.5, 570), (725, 580), (731, 590), (739.5, 605)]
    look = lambda x, y, z: np.array([x, y, z]) @ S.turn                                # a direction as the picture has it: right, up, towards the viewer
    FR = Stick(S.line(even(q_fr, 0.12), fr, apF - vF * 0.038), w(*np.interp(np.linspace(0, 1, 13), (0, 0.4, 0.8, 1), (5.9, 5.8, 6.6, 6.4))), 11, ('dc7a46', '7c3420', 'f6a26a'), knots=((0.70, 95, 0.020), (0.33, 110, 0.013), (0.955, 80, 0.015)), stubs=((0.80, look(-0.9, 0.35, 0.45), 0.072, 0.0135), (0.915, look(-0.15, 0.95, 0.5), 0.068, 0.0130)), cloth=unit3(br - fr) + 0.30 * look(0.6, -0.6, 0.5),
               along=((0, 1.1), (0.08, 0.85), (0.14, 0.7), (0.20, 1.0), (0.28, 1.6), (0.44, 1.65), (0.60, 1.55), (0.70, 1.45), (0.80, 1.4), (0.92, 1.25), (1.0, 0.9)))
    FL = Stick(S.line(even(q_fl), fl, apF + vF * 0.032), w(*np.interp(np.linspace(0, 1, 13), (0, 0.5, 0.9, 1), (4.9, 4.3, 3.8, 5.0))), 12, ('ee9048', '8e4420', 'ffbc70'), knots=((0.91, 60, 0.013), (0.45, 100, 0.009)), stubs=((0.955, look(-0.35, 0.9, 0.3), 0.036, 0.011),), cloth=fr - fl, along=((0, 1), (0.17, 0.7), (0.27, 1), (0.70, 1), (0.80, 0.70), (0.90, 0.55), (1.0, 0.70)))
    BR = Stick(S.line(even(q_br, 0.12), br, apB + vB * 0.026), w(*np.interp(np.linspace(0, 1, 20), (0, 0.15, 0.8, 1), (5.0, 4.1, 4.9, 5.2))), 13, ('d4865a', '743a24', 'f6a878'),
               knots=((0.36, 70, 0.012), (0.80, 60, 0.016)), stubs=((0.545, look(0.95, 0.05, 0.25), 0.082, 0.0165), (0.655, look(0.35, 0.85, 0.35), 0.056, 0.011)), cloth=fr - br, along=((0, 1), (0.05, 0.95), (0.14, 0.75), (0.22, 1.0), (0.30, 0.66), (0.40, 0.75), (0.50, 0.62), (0.60, 0.58), (0.72, 0.70), (0.80, 1.25), (0.90, 0.8), (1.0, 0.40)))
    cB = apB - vB * 0.030
    BL = Stick([S.on((590.5, 381), cB, vB), cB, (cB + bl) / 2 + [-0.02, 0.015, -0.01], bl], w(6.2, 5.4, 5.6, 6.2), 14, ('b0643a', '64341e', 'd2864e'), knots=((0.55, 200, 0.018),))
    q_ri = [(514.5, 429), (525, 424), (538, 418), (550, 415), (560, 411.5), (570, 407), (582, 401.5)]
    RI = Stick(S.line(even(q_ri), S.on(q_ri[0], (0, 0, 0.465), (0, 0, 1)), S.on(q_ri[-1], (0, 0, -0.275), (0, 0, 1))), w(6.0, 6.0, 5.8, 5.8, 5.9, 5.8, 5.6), 15, ('d88848', '8a4a24', 'f6b06a'), knots=((0.60, 90, 0.014),), cloth=np.array([0.2, -1.0, -0.2]))
    nS = np.cross(apF - fr, br - fr)
    nS = nS / np.linalg.norm(nS) * np.sign(nS[0])                                    # out of the right side
    q_ra = [(735.5, 551.5), (722, 556), (708, 562), (695, 570.5), (680, 580), (660, 592), (640, 603.5), (629, 610)]
    RA = Stick(S.line(even(q_ra), S.on(q_ra[0], br - nS * 0.072, nS), S.on(q_ra[-1], fr - nS * 0.082, nS)), w(6.0, 5.8, 5.8, 5.9, 6.0, 6.0, 5.8, 5.6), 16, ('b86c40', '743a22', 'de9058'), knots=((0.18, 30, 0.018),), along=((0, 1), (0.24, 0.85), (0.36, 0.34), (1, 0.24)))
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
        return mix(c, '3a280e', 0.95 * step(-0.36, -0.28, (P - walls[0][0]) @ walls[0][1]))         # and further out at the left: close behind that cloth the scene lets the sun through

    c = S.ground((549, 629.0), 0.0)

    def peg(P):
        return smax(cone(P, c - [0, 0.03, 0], c + [0.004, 0.060, 0.004], 0.030, 0.034), (P - (c + [0, 0.062, 0]).astype(F32)) @ A3(-0.15, 0.97, 0.18), 0.020) + 0.003 * noise(P, 30.0, 36)

    def peg_paint(P, N):
        return mix(mix(flat(P, 'c07f58'), 'e8ab84', step(0.3, 0.9, N[:, 1])), '80492e', 0.4 * step(0.1, 0.6, noise(P, 40.0, 37)))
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
    hem = [(447, 585), (455, 589), (462, 592), (480, 599.5), (497, 609), (508, 612.5), (522, 619), (538, 626.5), (548, 631), (558, 632.5)]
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
    low = S.ground(hem, -0.012) * (1 - tied) + beside(hem, FL, 0.026) * tied
    flap = patch(lay([left[0], (538, 439), right[0]]), low, meet(beside(left, FL, 0.026), low[0]), meet(lay(right), low[-1]))

    NICKS = ((0.095, 0.010, 0.010), (0.205, 0.016, 0.030), (0.205, 0.070, 0.018), (0.365, 0.012, 0.010), (0.525, 0.018, 0.045), (0.525, 0.090, 0.030), (0.700, 0.011, 0.012), (0.840, 0.014, 0.024))      # the worn hem, three long waves with a few notches: place, width, depth

    def flat_front(u, v):
        return flap(u, v * (1 - sum(d * np.exp(-((u - a) / b) ** 2) for a, b, d in NICKS)))

    def front(u, v):
        P = flat_front(u, v)
        h = 0.030 * strokes(S.see(P), TALL) * step(0.0, 0.08, u) * (1 - 0.6 * step(0.96, 1.0, u)) * step(0.02, 0.25, v) + 0.026 * np.sin(np.pi * u) * step(0.0, 0.5, v) - 0.030 * step(0.20, 0.0, v)          # the top lies behind the poles
        return P + nF * h[:, None] + np.array([0, 1.0, 0]) * ((0.0022 * np.sin(u * 47) + 0.0022 * np.sin(u * 131 + 1)) * step(0.90, 1.0, v))[:, None]

    FLAP_LIGHT = ('e8222224469abb', 'hc659fhcbcd978', 'wpjinsqkjlkfaa', 'wvrswvupmqolfg', 'wwuwwuuqlqsnie', 'wwuwusvrjotsle', 'wwrvsrsrilsunf', 'wqkrolnqiimrnf', 'nkhokfioigfnlg', 'bgekhdgmhedjge', '3ikfkigjhfdhba')           # the calm part of the light, the folds come on top

    def paint_front(P, u, v):
        k = strokes(S.see(P), FLAP)
        return chart(FLAP_LIGHT, u, v) - 0.16 * step(0.55, 0.95, v) + 0.66 * np.clip(k, -1.2, 1.4) - 0.10 * step(-0.45, -1.0, k), 1 + 0.02 * step(0.5, 0.9, v), 1 + 0.18 * step(0.5, 0.9, v)
    # right side: under both right poles, from the ridge over the rail; three wide soft folds
    q_low = [(631, 607), (640, 602), (650, 593.5), (665, 584), (680, 576), (695, 568), (706, 561)]
    inner = nS * 0.024
    cut = lambda k, a, b, n=9: path(np.linspace(a, b, n), k.p)
    r_l, r_r = cut(FR, 0.175, 0.838), cut(BR, 0.115, 0.79)
    low = S.on(q_low, fr + nS * 0.006, nS)
    m = np.linspace(0, 1, len(low))[:, None]
    low = low + (r_l[-1] - low[0]) * (1 - m) + (r_r[-1] - low[-1]) * m
    top = [path(k, RI.p) - [0, 0.004, 0] for k in (0.27, 0.45, 0.65, 0.88)]
    roof = patch([r_l[0], *top, r_r[0]], low, r_l, r_r)

    LONG = [[(557, 440, 2, -0.3), (572, 466, 3.4, -0.9), (597, 511, 4.6, -1.0), (624, 560, 5.4, -0.9), (643, 596, 6, -0.7)],                # the long folds, valleys and ridges
            [(560, 438, 2.4, 0.5), (580, 466, 4.6, 0.9), (609, 511, 6, 1.0), (640, 562, 7, 0.9), (656, 590, 7, 0.7)],
            [(564, 436, 2, -0.4), (590, 466, 3.6, -0.9), (624, 511, 4.8, -1.0), (656, 560, 5.6, -0.9), (669, 584, 6, -0.7)],
            [(569, 435, 2.6, 0.4), (602, 468, 4.6, 0.8), (637, 511, 6, 0.9), (669, 555, 6.6, 0.8), (682, 576, 6.6, 0.6)],
            [(576, 434, 2.4, -0.4), (614, 470, 3.8, -0.8), (651, 513, 4.8, -0.9), (681, 552, 5.4, -0.8), (693, 569, 5.4, -0.6)],
            [(584, 434, 2.6, 0.2), (626, 472, 4.4, 0.6), (664, 515, 5, 0.7), (692, 550, 5, 0.6), (701, 564, 5, 0.5)]]

    def side(u, v):
        P = roof(u, v)
        return P - inner * step(0.0, 0.12, v)[:, None] + nS * (0.021 * strokes(S.see(P), LONG) * step(0, 0.25, v) * step(0.0, 0.10, u) * step(1.0, 0.92, u) - 0.026 * np.sin(np.pi * u) * np.sin(np.pi * v ** 0.8))[:, None] + np.array([0, 1.0, 0]) * ((0.010 * np.sin(u * 19 + 0.6) + 0.004 * np.sin(u * 41)) * step(0.80, 1.0, v) * step(0, 0.08, u) * step(1.0, 0.92, u))[:, None]

    ROOF_LIGHT = ('nmea8fieafgf', 'ojjh89a9acgf', 'pmmmjhg98def', 'pqrqqplh8ec8', 'pwwuuuph88a8', 'pyyyyywl99c8', 'kipyyyyqfdec', 'ihhnssqkbcge', 'ddijilkgffff', 'aafedijgeeee')

    ROOF_GREEN = ('vqmlmnm', 'xtnlnnn', 'uqkjmnn', 'rmgglnn', 'edcdknn', 'rjdejmn', 'qlijlmm', 'rollmmo')           # one even hue: it takes back the green that the grass and the sky give the middle
    ROOF_BLUE = ('uvrpqsr', 'uvtprtt', 'uumksut', 'tpfeptt', 'rh99lst', 'umbakst', 'uqihnrt', 'uumomnt')
    ON_CANVAS = ((597, 441, 14, 15), (607, 449, 16, 9), (610, 467, 14, 20), (643, 497, 17, 23), (665, 529, 17, 15), (681, 535, 13, 13), (687, 543, 13, 21), (590, 512, 17, 18), (609, 541, 20, 20), (626, 567, 14, 14), (632, 580, 17, 18))

    def paint_side(P, u, v):
        q = S.see(P)
        high = step(0.80, 0.50, v - 0.24 * u)                                                      # up there it gets less light
        k = strokes(q, LONG)
        under = sum(np.exp(-(((q[:, 0] - x - 2) / (0.62 * a)) ** 2 + ((q[:, 1] - y - 4) / (0.62 * b)) ** 2)) for x, y, a, b in ON_CANVAS)              # soft shade close under the ivy
        return 0.55 * chart(ROOF_LIGHT, u, v) + 0.30 * high - 0.26 * step(0.60, 0.95, v) + 0.10 * step(0.65, 0.35, v) + 0.27 * np.clip(k, -1.2, 1.2) - 0.26 * np.clip(under, 0, 1), 1 + 0.15 * chart(ROOF_GREEN, u, v), 1 + 0.15 * chart(ROOF_BLUE, u, v) + 0.02 * step(0.35, 0.85, v)
    # left side and back, which the painting does not show
    l_l, l_r = cut(FL, 0.18, 0.995), cut(BL, 0.13, 1.0)
    nL = np.cross(apF - fl, bl - fl)
    nL = nL / np.linalg.norm(nL) * -np.sign(nL[0])
    wall = patch([l_l[0], *top, l_r[0]], [l_l[-1], (l_l[-1] + l_r[-1]) / 2 + nL * 0.05, l_r[-1]], l_l, l_r)

    def f_left(u, v):
        return crest(np.clip(u + 0.10 * (v - 0.4) * np.sin(np.pi * u), 0, 1), (0, 0.16, 0.36, 0.52, 0.70, 0.86, 1.0), (-0.3, 0.7, -0.7, 0.7, -0.7, 0.6, 0))

    def left_side(u, v):
        return wall(u, v) + nL * ((0.018 * f_left(u, v) * step(0, 0.3, v) - 0.024 * step(0.0, 0.12, v)) * step(0.0, 0.10, u) - 0.030 * np.sin(np.pi * u) * np.sin(np.pi * v ** 0.8))[:, None] + np.array([0, 1.0, 0]) * ((0.012 * np.sin(u * 23) + 0.008 * np.sin(u * 57 + 1)) * step(0.92, 1.0, v))[:, None]
    b_l, b_r = cut(BL, 0.14, 1.0), cut(BR, 0.12, 0.975)
    nB = np.cross(apB - bl, br - bl)
    nB = nB / np.linalg.norm(nB) * -np.sign(nB[2])
    rear = patch([b_l[0], b_r[0]], [b_l[-1], (b_l[-1] + b_r[-1]) / 2 + nB * 0.04, b_r[-1]], b_l, b_r)

    def f_back(u, v):
        return crest(u, (0, 0.10, 0.24, 0.38, 0.52, 0.66, 0.80, 0.92, 1.0), (-0.3, 0.6, -0.7, 0.7, -0.8, 0.8, -0.7, 0.5, 0))

    def back(u, v):
        return rear(u, v) - nB * 0.010 + nB * (0.022 * f_back(u, v) * step(0, 0.4, v) - 0.02 * np.sin(np.pi * u) * np.sin(np.pi * v))[:, None] + np.array([0, 1.0, 0]) * ((0.012 * np.sin(u * 29) + 0.008 * np.sin(u * 67 + 1)) * step(0.92, 1.0, v))[:, None]

    def plain(f):
        return lambda P, u, v: (0.05 + 0.30 * f(u, v) * step(0.0, 0.3, v) - 0.35 * step(0.6, 1.0, v) - 0.5 * step(0.2, 0.0, v), 1, 1)

    def canvas(fn, tone, ramp, seed, wide, high, contact=0.7):
        """The painted cloth: tone gives light (1) and shade (-1) of the folds and a tint (green, blue); ramp the colours from shade to light. Contact shade beside the poles, a worn hem."""
        a, b = (k.ravel() for k in np.meshgrid(np.linspace(0, 1, 129), np.linspace(0, 1, 161)))
        grow = lambda k: np.asarray(Image.fromarray(np.broadcast_to(k, a.shape).reshape(161, 129).astype(np.float32)).resize((wide, high), Image.BICUBIC)).ravel()
        P = fn(a, b)
        near, (t, green, blue) = grow(np.clip(FU(P.astype(F32)) / 0.05, 0, 1)), (grow(k) for k in tone(P, a, b))
        v, u = (k.ravel() for k in np.meshgrid((np.arange(high) + 0.5) / high, (np.arange(wide) + 0.5) / wide, indexing='ij'))
        P = np.stack([u * 6, v * 7, np.full_like(u, seed * 7.3)], 1)
        t = t + 0.10 * fbm(P, 0.7, 2, seed + 9) + 0.06 * fbm(P * A3(1.5, 1.5, 1), 2.0, 3, seed)
        c = shades(ramp, t)
        c = c * np.stack([np.ones_like(green), green, blue], 1)
        c = mix(c, '5c3c20', contact * step(0.60, 0.0, near))
        c = c * (1 + 0.010 * np.sin(u * wide * 1.9) * np.sin(v * high * 1.9))[:, None]
        c = mix(c, 'f0d0a0', 0.25 * step(0.970, 0.990, v))
        return np.clip(c, 0, 1).reshape(high, wide, 3)
    # one picture for all cloth: four outsides and a dark strip for every inside
    pic = np.zeros((1024, 1024, 3), F32)
    ramp = np.linspace(0, 1, 389)
    pic[635:, 973:] = shades(((0.0, '3c240c'), (0.5, '40270d'), (1.0, '301c08')), ramp)[:, None]
    pic[635:, 1000:] = shades(((0.0, '3a2f08'), (0.50, '4a420c'), (0.75, '5e4e1a'), (1.0, '8a6c3e')), ramp)[:, None]          # for the skirt: from the shade to the light of the ground
    lining, earth = (0.955, 0.63, 0.972, 0.995), (0.982, 0.63, 0.997, 0.995)
    SUNNY = ((-1.6, '3f2c18'), (-1.0, '694c30'), (-0.75, '7a5a3a'), (-0.5, '886848'), (0.0, 'a58260'), (0.5, 'd4a476'), (1.0, 'fac88e'), (1.5, 'ffe2aa'))
    CALM = ((-1.6, '8a654e'), (-1.0, 'b48a6c'), (-0.5, 'd8a684'), (0.0, 'fdbb90'), (0.5, 'ffc69c'), (1.0, 'ffcea8'), (1.5, 'ffdab8'))
    cloth = []
    for fn, tone, cols, nu, nv, box_, sd, light in ((front, paint_front, SUNNY, 112, 16, (0, 0, 512, 635), 1, dict(up=UP * 0.35, soft=0.55)), (side, paint_side, CALM, 44, 14, (512, 0, 1024, 635), 2, dict(up=(0, 0.2, 0), low=UP, below=(0.50, 0.80, 0.24), soft=0.6)),
                                                    (left_side, plain(f_left), SUNNY, 16, 10, (0, 635, 512, 1024), 3, dict(up=(0, 0.25, 0))), (back, plain(f_back), SUNNY, 18, 8, (512, 635, 973, 1024), 4, dict(up=UP * 0.25, soft=0.3))):
        x0, y0, x1, y1 = box_
        pic[y0:y1, x0:x1] = canvas(fn, tone, cols, sd, x1 - x0, y1 - y0, 0.25 if sd < 3 else 0.7)
        cloth.append(drape(fn, nu, nv, 0.012, middle, ((x0 + 3) / 1024, (y0 + 3) / 1024, (x1 - 3) / 1024, (y1 - 3) / 1024), lining, **light))
    # a dark skirt from the rail to the ground, so that no light comes in below the canvas
    k0 = path(np.linspace(0.93, 0.29, 15), RA.p) - nS * 0.020
    k1 = np.stack([k0[:, 0], np.full(len(k0), -0.02), k0[:, 2]], 1) - nS * [1, 0, 1] * (0.045 + 0.022 * np.sin(np.arange(len(k0)) * 1.9))[:, None]
    k1 += (k0[0] - k0[-1]) * [1, 0, 1] * (0.16 * np.linspace(0, 1, len(k0)) ** 3)[:, None]              # its end stays in front of the canvas at the back
    cloth.append(drape(patch(k0, k1, [k0[0], k1[0]], [k0[-1], k1[-1]]), 14, 4, 0.010, middle, earth, lining))
    off = np.cumsum([0] + [len(k[0]) for k in cloth])
    CV, CN, CU = (np.concatenate([k[i] for k in cloth]) for i in (0, 1, 3))
    CT = np.concatenate([k[2] + o for k, o in zip(cloth, off)])

    # ---- ivy: a few groups of flat round leaves with bare wood between them, traced leaf by leaf from the painting
    B, F = Bunch(), Bunch()
    ROUND, POINTED = ivy_leaf(), ivy_leaf(True, dome=0.14, bend=0.24)
    rng = np.random.default_rng(4)

    def leaf(a, b, wide, tone, want, soft, pointed=False):
        """One leaf from the stalk a to the tip b."""
        LV, LT, LN = POINTED if pointed else ROUND
        l = np.linalg.norm(b - a)
        R = frame(b - a, want)
        P = (LV * [wide, l, (wide + l) / 2]) @ R.T + a
        n = (LN / [wide, l, (wide + l) / 2]) @ R.T
        o = P - soft
        n = 0.30 * n / np.linalg.norm(n, axis=1, keepdims=True) + 0.50 * R[:, 2] + 0.20 * o / np.linalg.norm(o, axis=1, keepdims=True)
        i, j = np.argmin(np.abs(IVY_TONES - tone)), 2 * pointed + rng.integers(2)
        B.add(P, n / np.linalg.norm(n, axis=1, keepdims=True), LT, np.stack([(j + 0.5 + LV[:, 0] / 1.12) / 4, (i + (LV[:, 1] + 0.06) / 1.12) * 120 / 512], 1))
    # for each pole the leaves of its groups: stalk end and tip in pixels of the painting, width in pixels, tone 0 deep to 1 light. The leaves of a group spread from one place on the wood or on a vine
    groups = {
        'RI': [((584, 408), (583, 437), 17, 0.15), ((586, 412), (593, 434), 12, 0.15), ((580, 411), (556, 420), 13, 0.65), ((581, 411), (568, 429), 14, 0.40)],
        'BR': [((604, 445), (592, 435), 13, 0.15), ((607, 447), (597, 453), 10, 0.15), ((610, 449), (610, 478), 15.5, 0.40), ((619, 441), (632, 453), 13, 0.40), ((619, 444), (599, 449), 9.5, 0.90), ((617, 442), (637, 430), 14, 0.90),
               ((645, 480), (657, 461), 14, 0.40), ((645, 480), (640, 463), 8, 0.90), ((652, 485), (641, 511), 18, 0.40),
               ((689, 525), (717, 540), 18, 0.15), ((684, 527), (657, 530), 16, 0.15), ((688, 529), (674, 543), 14, 0.15), ((689, 530), (685, 556), 13.5, 0.15), ((683, 520), (708, 506), 14, 0.65),
               ((722, 577), (728, 563), 9, 0.15), ((725, 581), (743, 578), 10, 0.40)],
        'FR': [((577, 511), (555, 508), 17, 0.15), ((576, 512), (566, 531), 8.5, 0.65), ((582, 514), (601, 509), 18, 0.40), ((577, 509), (590, 523), 8.5, 0.90),
               ((588, 521), (600, 538), 10, 0.15), ((598, 538), (621, 544), 20, 0.40),
               ((614, 573), (629, 560), 13, 0.15), ((615, 574), (641, 583), 17, 0.65), ((620, 580), (631, 594), 12, 0.40)]}
    # the looser tuft at the foot of the front pole, wider at the ground to the lower left: deep leaves behind, light ones in front
    tuft = [((618, 616), (631, 600), 12, 0.15), ((622, 626), (637, 620), 11, 0.15), ((612, 622), (597, 630), 15, 0.15), ((621, 630), (634, 645), 13, 0.15), ((613, 638), (624, 655), 13, 0.15), ((611, 618), (607, 602), 14, 0.15), ((612, 630), (600, 640), 14, 0.15),
            ((618, 616), (616, 598), 13, 0.40), ((614, 619), (594, 616), 14, 0.15), ((612, 640), (592, 639), 12, 0.40), ((613, 639), (609, 656), 12, 0.40), ((622, 628), (624, 645), 13, 0.40),
            ((617, 617), (602, 606), 12, 0.40), ((622, 626), (613, 614), 11, 0.40), ((621, 628), (606, 630), 12, 0.40), ((612, 638), (595, 651), 13, 0.65)]
    runners = {'RI': [[(584, 408), (587, 420), (593, 431)]], 'FR': [[(591, 532), (598, 537), (602, 541)]],
               'BR': [[(593, 431), (598, 439), (604, 445), (609, 449)]]}                          # where the vine leaves the wood
    for key, K in (('RI', RI), ('FR', FR), ('BR', BR)):
        a, b = K.p[0], K.p[-1]
        t, m = b - a, (a + b) / 2 - S.eye
        n = t * (m @ t) / (t @ t) - m
        n /= np.linalg.norm(n)                                                        # out of the plane in which the pole is seen
        axis = path(np.linspace(0, 1, 240), K.p)
        seen, thick = S.see(axis), np.interp(np.linspace(0, 1, 240), np.linspace(0, 1, len(K.r)), K.r)

        def at(q, d):
            """A place d metres in front of the pole, or close over the canvas where that lies nearer to the viewer."""
            q = np.asarray(q, float)
            k = np.argmin(np.linalg.norm(seen - q, axis=1))
            p = S.on(q, axis[k] + n * (thick[k] + d), n)
            if key == 'FR' or np.linalg.norm(seen[k] - q) < 1.05 * thick[k] * 181:
                return p
            return min((p, S.on(q, fr + nS * (0.010 + d), nS)), key=lambda c: np.linalg.norm(c - S.eye))
        for i, (p, q, wide, tone) in enumerate(groups[key] + (tuft if key == 'FR' else [])):
            low = key == 'FR' and i >= len(groups[key])
            e = np.subtract(q, p) / np.linalg.norm(np.subtract(q, p))
            d = -0.012 + 0.0022 * (i - len(groups[key])) if low else 0.004 + 0.003 * (i % 4)
            p3, q3 = at(p, d), at(q, d + 0.012)
            view = S.to(p3)
            leaf(p3, q3, wide * (1.04 if low else 1.10) / 181.0, tone, (view if key == 'FR' else 0.55 * view + 0.45 * nS) + look(0.16 * e[0], 0.16 - 0.10 * e[1], 0) * (1.2 if low else 1.0) + (look(0, -0.75, 0) if low and tone < 0.3 else 0) + 0.09 * rng.normal(size=3), p3 - view * 0.08)
        for r in runners[key]:
            stalk(B, np.array([at(k, -0.006) for k in path(np.linspace(0, 1, 16), r)]), 0.0065, 0.55, 6)
        if key == 'FR':
            for q in ((616, 619), (622, 628), (613, 637)):
                p3 = at(q, 0.002)
                stalk(B, [path(0.84, K.p), (path(0.84, K.p) + p3) / 2, p3], np.array([0.010, 0.009, 0.006]), 0.20, 5, True)
    # what the painting does not show: uneven groups on the far side of the back pole, flat on the wood and the cloth
    along = (BR.p[-1] - BR.p[0]) / np.linalg.norm(BR.p[-1] - BR.p[0])
    for s_, turn, down, tone, size in ((0.17, -70, 0.6, 0.40, 0.105), (0.18, -90, -0.5, 0.15, 0.090), (0.185, -55, 0.1, 0.65, 0.085),
                                       (0.40, -80, 0.2, 0.15, 0.110), (0.405, -60, 1.1, 0.40, 0.100),
                                       (0.60, -65, -0.7, 0.15, 0.095), (0.61, -80, 0.3, 0.40, 0.115), (0.615, -90, 1.0, 0.15, 0.100), (0.60, -50, 0.8, 0.65, 0.080),
                                       (0.79, -75, 0.5, 0.40, 0.095)):
        p3 = BR.at(s_, turn, 0.002)
        out = p3 - path(s_, BR.p)
        out /= np.linalg.norm(out)
        d = out + along * down + [0, 0.25, 0]
        leaf(p3, p3 + d / np.linalg.norm(d) * size * 0.9, size * 0.92, tone, np.cross(along, out) * np.sign(np.cross(along, out)[1]) + 0.4 * out + 0.12 * rng.normal(size=3), p3 - out * 0.10)
    # the rosette between the right feet: stalk and tip, width, tone, heights over the ground. Pointed leaves
    bush = [((682, 602), (684, 612), 11, 0.15, 0.07, 0.04), ((698, 602), (702, 612), 11, 0.15, 0.07, 0.04), ((700, 588), (717, 585), 11, 0.15, 0.10, 0.10),
            ((682, 594), (673, 581), 10, 0.15, 0.10, 0.15), ((694, 592), (700, 578), 10, 0.15, 0.10, 0.15),
            ((668, 605), (653, 626), 13, 0.15, 0.12, 0.03), ((676, 604), (677.5, 629), 14.5, 0.15, 0.13, 0.03), ((692, 606), (695, 627), 14.5, 0.15, 0.13, 0.03), ((704, 604), (719, 623), 14, 0.15, 0.13, 0.03),
            ((700, 591), (729, 600), 17, 0.15, 0.14, 0.09), ((688, 596), (687, 572), 10, 0.90, 0.13, 0.22)]
    for p, q, wide, tone, h0, h1 in bush:                                             # not behind the right side
        p3, q3 = (min(k, key=lambda m: np.linalg.norm(m - S.eye)) for k in ((S.ground(p, h0), S.on(p, fr + nS * 0.02, nS)), (S.ground(q, h1), S.on(q, fr + nS * 0.04, nS))))
        leaf(p3, q3, wide / 181.0, tone, S.to(p3) + [0, 0.35, 0], p3 - [0, 0.10, 0], True)
    # a thin brown vine around the poles
    for K, t0_, t1_, turns, a0_ in ((FR, 0.79, 0.42, 2.3, 150), (BR, 0.90, 0.12, 4.6, 200)):
        t = np.linspace(t0_, t1_, 60)
        stalk(B, [K.at(k, a0_ + 360 * turns * i / 59, 0.001) for i, k in enumerate(t)], np.linspace(0.0085, 0.0065, 60), 0.62, 6)
    # flowers in the bush
    pet = petal(na=3, m=2, dome=0.30, bend=-0.10, tip=0.0, belly=0.62)
    for p, h, size, tone in (((698.5, 585), 0.165, 0.034, 0.2), ((680.5, 590.5), 0.16, 0.028, 0.2), ((678.5, 599), 0.155, 0.035, 0.2), ((689, 603), 0.17, 0.040, 0.65), ((697, 596), 0.155, 0.025, 0.2)):
        c = min((S.ground(p, h), S.on(p, fr + nS * 0.055, nS)), key=lambda m: np.linalg.norm(m - S.eye)) 
        A = frame(S.to(c) + [0, 0.5, 0] + 0.25 * rng.normal(size=3), (0.3, 0, 1))
        for k in range(5):
            a = k * 2 * np.pi / 5 + p[0]
            o = np.cos(a) * A[:, 0] + np.sin(a) * A[:, 2] + 0.25 * A[:, 1]
            F.leaf(pet, c, frame(o, A[:, 1]), (size, size * 0.92, size * 0.92), tone, mix_n=0)
        F.leaf(pet, c - A[:, 0] * size * 0.30 + A[:, 1] * size * 0.30, frame(A[:, 0], A[:, 1]), (size * 0.60, size * 0.60, size * 0.90), 0.92, mix_n=0)
        stalk(B, [c - A[:, 1] * 0.004, c - A[:, 1] * 0.03 - [0, 0.04, 0]], 0.004, 0.40, 3, True)

    g = Glb()
    prims, nt, allV = [], 0, []
    im = bake(parts, 1024, tint=(0.45, 0.32, 0.24), strength=0.9)
    for q in parts:
        if q.name == 'floor':                                                         # inside the tent no light of the sky lies on the floor
            k = step(-0.06, -0.24, (q.V - fr) @ ahead)[:, None]
            q.N = q.N * (1 - k) + np.array([0, -0.45, 0.9]) * k
            q.N /= np.linalg.norm(q.N, axis=1, keepdims=True)
    m = g.material('tent_wood', tex=g.image(png_bytes(im), 'tent_wood'), rough=0.9)
    off = np.cumsum([0] + [len(q.V) for q in parts])
    prims.append(g.prim(np.concatenate([q.V for q in parts]), np.concatenate([q.N for q in parts]), np.concatenate([q.T + o for q, o in zip(parts, off)]), m, uv=np.concatenate([q.UV.reshape(-1, 2) for q in parts])))
    nt += sum(len(q.T) for q in parts)
    allV += [q.V for q in parts]
    prims.append(g.prim(CV.astype(F32), CN.astype(F32), CT, g.material('tent_cloth', tex=g.image(png_bytes(pic), 'tent_cloth'), rough=0.95), uv=CU.astype(F32)))
    nt += len(CT)
    allV.append(CV)
    for K, nm, pal in ((B, 'tent_leaves', ivy_picture()), (F, 'tent_flowers', BLOOM)):
        V, N, T, UV = K.arrays()
        prims.append(g.prim(V, N, T, g.material(nm, tex=g.image(png_bytes(pal), nm), rough=0.95, two_sided=True), uv=UV))
        nt += len(T)
        allV.append(V)
        print(nm, len(T))
    print('wood', sum(len(q.T) for q in parts), 'cloth', len(CT))
    g.node('tent', mesh=g.mesh('tent', prims))
    g.save(os.path.join(OUT, 'tent.glb'))
    V = np.concatenate(allV)
    print(f'{time.time() - t0:5.1f}s tent {nt} triangles, size', np.round(V.max(0) - V.min(0), 2), 'low', round(float(V[:, 1].min()), 3), 'high', round(float(V[:, 1].max()), 3))


# ---------------------------------------------------------------- bench
def bench():
    # corners, tools and their places are read off the painting; layout.py sets the same place, turn and flattening that were fitted with them
    LX, LZ, TOP, TH = 0.491, 0.402, 0.527, 0.135          # half length, half depth, height of the top, slab thickness
    SEAMS = (-0.100, 0.258)
    parts = []

    def add(name, f, lo, hi, h, tris, paint, texel=1.0):
        parts.append(Part(name, f, lo, hi, h, tris, paint, texel=texel))
    wood = lambda ax, seed, b='c97142', d='8a4420', l='e89e66', a=0.45: (lambda P, N: grain(P, b, d, l, ax, seed, 0.8, a))

    def slab(P):
        d = box(P, (0, TOP - TH / 2, 0), (LX, TH / 2, LZ), 0.024)
        for z in SEAMS:
            d = smax(d, -box(P, (0, TOP + 0.006, z), (LX + 0.1, 0.012, 0.0035), 0.002), 0.006)
        return d + 0.0035 * noise(P * A3(3, 8, 8), 1.0, 3)

    def slab_paint(P, N):
        k = np.where(P[:, 2] < SEAMS[0], 1, np.where(P[:, 2] < SEAMS[1], 2, 3))
        up = step(0.35, 0.80, N[:, 1])
        c = mix(grain(P + (k * 3.7)[:, None], 'a75025', '773414', 'bc6835', 0, 11, 0.8, 0.40), grain(P + (k * 3.7)[:, None], 'd6713f', 'b25526', 'e58b55', 0, 11, 0.8, 0.34), up)
        seam = np.minimum(np.abs(P[:, 2] - SEAMS[0]), np.abs(P[:, 2] - SEAMS[1]))
        c = mix(c, '6d3416', 0.70 * step(0.010, 0.003, seam) * step(0.2, 0.6, np.abs(N[:, 1]) + np.abs(N[:, 0])))
        edge = step(0.35, 0.10, np.abs(N).max(1) - 0.62)
        c = mix(c, 'f0aa72', 0.55 * edge)
        end = step(0.8, 0.95, np.abs(N[:, 0]))
        r = np.hypot((P[:, 1] - TOP + 0.05) * 1.0, (P[:, 2] - np.round(P[:, 2] / 0.27) * 0.27))
        return mix(c, '7d431c', 0.30 * end * (0.5 + 0.5 * np.sin(r * 190)))
    add('slab', slab, (-LX - 0.02, TOP - TH - 0.02, -LZ - 0.02), (LX + 0.02, TOP + 0.02, LZ + 0.02), 0.0125, 1500, slab_paint, 1.0)
    lx, lz, lw = 0.387, 0.279, 0.071
    for i, (sx, sz) in enumerate(((-1, 1), (1, 1), (1, -1), (-1, -1))):
        def leg(P, sx=sx, sz=sz):
            d = box(P, (sx * lx, (TOP - TH) / 2, sz * lz), (lw, (TOP - TH) / 2 + 0.01, lw), 0.016)
            d = smax(d, -cyl(P, (sx * lx, 0.19, sz * (lz + lw + 0.02)), (sx * lx, 0.19, sz * (lz + lw - 0.012)), 0.0150), 0.005)
            return d + 0.003 * noise(P * A3(9, 3, 9), 1.0, 7)

        def leg_paint(P, N, sx=sx, sz=sz, i=i):
            c = grain(P + i * 2.3, 'a5562f', '703118', 'c0764e', 1, 21 + i, 0.8, 0.42)
            r = np.hypot(P[:, 0] - sx * lx, P[:, 1] - 0.19)
            c = mix(c, '6b3514', step(0.021, 0.014, r) * step(0.5, 0.8, np.abs(N[:, 2]) + 0.5 * (np.abs(P[:, 2]) < lz + lw - 0.004)))
            return mix(c, 'd99465', 0.45 * step(0.35, 0.10, np.abs(N).max(1) - 0.62))
        add(f'leg{i}', leg, (sx * lx - 0.10, -0.01, sz * lz - 0.10), (sx * lx + 0.10, TOP - TH + 0.03, sz * lz + 0.10), 0.0115, 420, leg_paint, 0.9)
    for i, (a, b) in enumerate((((-lx, 0.212, lz), (lx, 0.212, lz)), ((-lx, 0.212, -lz), (lx, 0.212, -lz)), ((lx, 0.137, -lz), (lx, 0.137, lz)), ((-lx, 0.137, -lz), (-lx, 0.137, lz)))):
        a, b = np.array(a), np.array(b)
        hf = np.abs(b - a) / 2 + np.array([0.0, 0.040, 0.0]) + np.where(np.abs(b - a) < 1e-6, 0.026, 0) * np.array([1, 0, 1])
        add(f'rail{i}', lambda P, c=(a + b) / 2, hf=hf: box(P, c, hf, 0.012), (a + b) / 2 - hf - 0.02, (a + b) / 2 + hf + 0.02, 0.011, 180, wood(0, 31 + i, '66391f', '40210f', '86512f') if i < 2 else wood(2, 31 + i, 'a5602f', '703a18', 'c08450'), 0.6)
    T = TOP

    # crate with a mug and a stone, three rolls of wood beside it (back of the top)
    cx, cz, hx, hz = 0.140, -0.306, 0.152, 0.084

    def crate(P):
        d = box(P, (cx, T + 0.070, cz), (hx, 0.075, hz), 0.012)
        return smax(d, -box(P, (cx, T + 0.120, cz), (hx - 0.018, 0.100, hz - 0.018), 0.006), 0.007)

    def crate_paint(P, N):
        c = grain(P, 'a65e36', '76391a', 'cc8a54', 0, 51, 0.8, 0.42)
        inside = np.maximum(np.abs(P[:, 0] - cx) - hx + 0.022, np.abs(P[:, 2] - cz) - hz + 0.022)
        c = mix(c, '5a3015', 0.8 * step(0.004, -0.004, inside) * step(T + 0.135, T + 0.09, P[:, 1]))
        return mix(c, 'eab077', 0.70 * step(T + 0.128, T + 0.141, P[:, 1]))
    add('crate', crate, (cx - hx - 0.02, T - 0.02, cz - hz - 0.02), (cx + hx + 0.02, T + 0.17, cz + hz + 0.02), 0.0090, 620, crate_paint, 0.9)
    mx, mz, mr = 0.070, -0.306, 0.069

    def mug(P):
        d = cyl(P, (mx, T + 0.02, mz), (mx, T + 0.312, mz), mr, 0.008)
        d = smin(d, ring(P, (mx, T + 0.308, mz), (0, 1, 0), mr + 0.009, 0.0175), 0.014)
        d = smin(d, ring(P, (mx, T + 0.225, mz), (0, 1, 0), mr, 0.0075), 0.005)
        return smax(d, -cyl(P, (mx, T + 0.15, mz), (mx, T + 0.36, mz), mr - 0.013, 0.004), 0.005)

    def steel(P, N, a='8d8a88', d='55504c', l='cfccc8', seed=3):
        c = flat(P, a)
        c = mix(c, d, 0.75 * step(0.15, -0.6, N[:, 1]))
        c = mix(c, l, 0.80 * step(0.35, 0.95, N[:, 1]))
        return c * (1 + 0.08 * fbm(P, 22.0, 2, seed))[:, None]

    def mug_paint(P, N):
        c = steel(P, N, '857a72', '554b44', 'e6ded6', 4)
        r = np.hypot(P[:, 0] - mx, P[:, 2] - mz)
        c = mix(c, 'efe9dc', 0.6 * step(T + 0.298, T + 0.312, P[:, 1]))
        return mix(c, '35342f', step(mr - 0.004, mr - 0.013, r) * step(T + 0.318, T + 0.292, P[:, 1]))
    add('mug', mug, (mx - 0.11, T + 0.01, mz - 0.11), (mx + 0.11, T + 0.345, mz + 0.11), 0.0080, 860, mug_paint, 0.9)

    def stone(P):
        d = ellipsoid(P, (0.196, T + 0.165, -0.268), (0.060, 0.082, 0.048))
        return d + 0.006 * noise(P, 14.0, 5)
    add('stone', stone, (0.12, T + 0.06, -0.34), (0.27, T + 0.27, -0.20), 0.0085, 320, lambda P, N: steel(P, N, '70645b', '372e28', 'd2c5ba', 6), 0.7)
    for i, (x, z, r, hh, tx) in enumerate(((-0.186, -0.313, 0.040, 0.158, 0.006), (-0.115, -0.285, 0.038, 0.185, 0.047), (-0.053, -0.347, 0.037, 0.205, 0.010))):
        def log_(P, x=x, z=z, r=r, hh=hh, tx=tx):
            return cyl(P, (x, T - 0.005, z), (x + tx, T + hh, z), r, 0.012) + 0.002 * noise(P * A3(30, 6, 30), 1.0, 3)

        def log_paint(P, N, i=i):
            c = grain(P + i, 'b26528', '703812', 'd88d40', 1, 61 + i, 1.1, 0.50)
            return mix(c, 'f0b660', step(0.75, 0.92, N[:, 1]))
        add(f'roll{i}', log_, (min(x, x + tx) - 0.06, T - 0.02, z - 0.06), (max(x, x + tx) + 0.06, T + hh + 0.03, z + 0.06), 0.0085, 280, log_paint, 0.7)

    # hammer lying across the top
    ha, hb = np.array([-0.158, T + 0.034, 0.232]), np.array([-0.180, T + 0.040, -0.088])
    hd = (hb - ha) / np.linalg.norm(hb - ha)
    hs_ = np.cross(hd, [0, 1, 0])

    def ham_h(P):
        return tube(P, [ha, (ha + hb) / 2, hb], [0.0340, 0.0300, 0.0270], 0.0)

    def ham_s(P):
        R = np.stack([hs_, [0, 1, 0], hd], 1)
        q = local(P, hb + hd * 0.004 + [0, 0.006, 0], R)
        d = box(q, (0, 0, 0), (0.100, 0.034, 0.034), 0.016)
        d = smin(d, box(q, (0.078, 0, 0), (0.034, 0.041, 0.041), 0.017), 0.012)
        return smin(d, ellipsoid(q, (-0.084, 0, 0), (0.036, 0.037, 0.037)), 0.012)
    add('hammer_handle', ham_h, np.minimum(ha, hb) - 0.05, np.maximum(ha, hb) + 0.05, 0.0080, 300, wood(2, 71, 'a65c34', '5f2f16', 'cc8450'), 0.8)
    add('hammer_head', ham_s, hb - 0.17, hb + 0.17, 0.0085, 460, lambda P, N: steel(P, N, '80736b', '3d342f', 'f2e8e0', 8), 0.9)

    # ore lumps, parchment, cloth, spanner, vise
    def ore(c, r, seed):
        c = np.asarray(c)

        def f(P):
            q = P - c.astype(F32)
            d = np.linalg.norm(q / A3(1.1, 0.72, 0.95), axis=1) - r
            for k in range(9):
                n = np.random.default_rng(seed + k).normal(size=3)
                n /= np.linalg.norm(n)
                d = smax(d, (q @ n.astype(F32)) - r * 0.80, r * 0.20)
            return d * 0.8
        return f
    for i, (c, r) in enumerate((((-0.301, T + 0.036, 0.252), 0.059), ((0.303, T + 0.040, 0.108), 0.050), ((0.248, T + 0.032, 0.142), 0.042))):
        add(f'ore{i}', ore(c, r, 5 * i + 1), np.array(c) - r * 1.4, np.array(c) + r * 1.4, 0.0080, 260, lambda P, N, i=i: steel(P, N, '4e4a54', '231f22', 'bdb6bc', 9 + i), 0.7)

    def parch(P):
        q = P - A3(0.205, T + 0.0065, 0.078)
        w = 0.170 + 0.060 * q[:, 2]
        d = box(q * np.stack([0.170 / w, w * 0 + 1, w * 0 + 1], 1), (0, 0, 0), (0.170, 0.0065, 0.166), 0.003)
        return d + 0.003 * noise(q * A3(7, 0, 7), 1.0, 4) * step(0.12, 0.17, np.abs(q[:, 0]))

    def parch_paint(P, N):
        q = P - A3(0.205, T, 0.078)
        c = flat(P, 'f2c790') * (1 + 0.04 * fbm(P, 16.0, 2, 8))[:, None]
        e = np.maximum(np.abs(q[:, 0]) - 0.150, np.abs(q[:, 2]) - 0.146)
        return mix(c, 'c78e50', 0.6 * step(-0.004, 0.018, e))
    add('parchment', parch, (0.01, T - 0.008, -0.11), (0.40, T + 0.022, 0.27), 0.0066, 300, parch_paint, 0.9)

    def cloth(P):
        # a small piece lies on the top, the rest hangs over the edge down to the height of the rails
        x = P[:, 0] + 0.010 - 0.090 * (P[:, 1] - T) * step(T, T - 0.05, P[:, 1])
        w = 0.0100 * np.sin(x * 74 + 0.4) + 0.0040 * np.sin(x * 143 + 2.0)
        pts = [(T + 0.007, LZ - 0.034), (T + 0.011, LZ - 0.010), (T - 0.010, LZ + 0.018), (T - 0.13, LZ + 0.026), (T - 0.38, LZ + 0.030)]
        d = np.full(len(P), 9.0, F32)
        for (y0, z0), (y1, z1) in zip(pts[:-1], pts[1:]):
            a, b = np.array([y0, z0]), np.array([y1, z1])
            q = P[:, 1:3] - a
            q = q - np.stack([w * 0, w], 1) * step(T, T - 0.08, P[:, 1])[:, None]
            t = np.clip(q @ (b - a) / ((b - a) @ (b - a)), 0, 1)
            d = np.minimum(d, np.linalg.norm(q - t[:, None] * (b - a), axis=1))
        s = (T - P[:, 1]) / 0.35
        left = -0.090 - 0.030 * np.exp(-((s - 0.66) / 0.13) ** 2) - 0.016 * np.exp(-((s - 0.36) / 0.09) ** 2) - 0.004 * np.sin(s * 30)
        hem = 0.020 * np.sin(x * 55 + 1.2) + 0.010 * np.sin(x * 120)
        e = np.maximum(np.maximum(left - x, x - 0.094), (T - 0.335 + 0.10 * x + hem) - P[:, 1])
        return smax(d - 0.0078, e, 0.004)

    def cloth_paint(P, N):
        c = flat(P, 'fbd49c') * (1 + 0.03 * fbm(P, 14.0, 2, 3))[:, None]
        x = P[:, 0] + 0.010 - 0.090 * (P[:, 1] - T) * step(T, T - 0.05, P[:, 1])
        c = mix(c, 'da9a5e', 0.60 * step(0.1, 1.0, -np.sin(x * 74 + 0.4)) * step(T, T - 0.05, P[:, 1]))
        return mix(c, 'd29656', 0.55 * step(T - 0.20, T - 0.33, P[:, 1]))
    add('cloth', cloth, (-0.20, T - 0.40, LZ - 0.08), (0.12, T + 0.035, LZ + 0.065), 0.0066, 1100, cloth_paint, 1.0)

    def spanner(P):
        z0 = LZ + 0.026
        d = tube(P, [(0.219, 0.420, z0), (0.200, 0.300, z0 + 0.004), (0.183, 0.185, z0 + 0.004)], [0.0165, 0.0150, 0.0175], 0)
        e = cyl(P, (0.180, 0.152, z0 - 0.012), (0.180, 0.152, z0 + 0.018), 0.036, 0.007)
        d = smin(d, smax(e, -cyl(P, (0.180, 0.152, z0 - 0.05), (0.180, 0.152, z0 + 0.05), 0.0150), 0.004), 0.010)
        jaw = tube(P, [(0.219, 0.400, z0), (0.226, 0.505, z0 + 0.002), (0.226, T + 0.016, LZ - 0.004), (0.216, T + 0.014, LZ - 0.090)], [0.0220, 0.0260, 0.0200, 0.0165], 0)
        d = smin(d, jaw, 0.008)
        return smin(d, ellipsoid(P, (0.206, 0.368, z0 + 0.004), (0.026, 0.018, 0.016)), 0.006)

    def spanner_paint(P, N):
        c = steel(P, N, '7f6c55', '4c3e2c', 'cdbd9c', 12)
        return mix(c, steel(P, N, '443429', '211812', 'c6b8a8', 13), step(0.375, 0.405, P[:, 1]))
    add('spanner', spanner, (0.12, 0.09, LZ - 0.13), (0.28, T + 0.05, LZ + 0.07), 0.0068, 760, spanner_paint, 0.9)

    def vise(P):
        x0 = LX + 0.024
        d = box(P, (x0, T - 0.066, 0.004), (0.026, 0.062, 0.144), 0.016)
        d = smin(d, box(P, (x0 + 0.004, T - 0.140, 0.046), (0.026, 0.092, 0.082), 0.024), 0.016)
        d = smin(d, box(P, (x0 - 0.004, T - 0.120, -0.205), (0.022, 0.115, 0.066), 0.020), 0.020)
        d = smin(d, box(P, (LX - 0.022, T + 0.006, -0.146), (0.062, 0.011, 0.020), 0.006), 0.006)
        x1 = x0 + 0.050
        hook = tube(P, [(x1 - 0.026, 0.400, -0.166), (x1, 0.408, -0.122), (x1, 0.378, -0.086), (x1, 0.300, -0.083), (x1 - 0.004, 0.226, -0.090)], [0.0150, 0.0165, 0.0165, 0.0155, 0.0140], 0)
        d = smin(d, hook, 0.004)
        return smin(d, tube(P, [(x1 - 0.026, 0.398, -0.226), (x1 - 0.018, 0.345, -0.242), (x1 - 0.022, 0.280, -0.250)], [0.0125, 0.0135, 0.0120], 0), 0.004)

    def vise_paint(P, N):
        c = steel(P, N, '96735f', '4a3428', 'dccabb', 14)
        hook = (P[:, 0] > LX + 0.056) & (P[:, 2] < -0.062)
        c = mix(c, steel(P, N, 'b3a698', '7a6d60', 'e6dccf', 15), 1.0 * hook)
        return mix(c, 'e2d6c8', 0.85 * step(T - 0.026, T - 0.010, P[:, 1]) * (P[:, 2] > -0.11) * step(0.30, 0.70, N[:, 1]))
    add('vise', vise, (LX - 0.12, 0.19, -0.30), (LX + 0.11, T + 0.04, 0.17), 0.0080, 1400, vise_paint, 1.0)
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


def boulder():
    """A low mossy boulder. Outline, moss and the light faces of the stone are lines traced by eye on the painting, in its pixels."""
    D = Drawing((2.2596, 0, -0.8024), 1.13)
    edge = np.array([(1234, 705), (1230.5, 690), (1229.5, 664), (1233, 652), (1240, 645), (1247, 633), (1255, 622), (1262, 615.5), (1270, 610.5), (1280, 605), (1290, 600), (1300, 596.5), (1310, 594), (1318, 593), (1330, 594), (1340, 596),
                     (1350, 599.5), (1360, 604.5), (1367, 609), (1374, 616), (1380, 624), (1386, 634), (1391, 642), (1396, 651), (1400, 661), (1403, 673), (1404.5, 685), (1402, 697), (1396, 709), (1381, 720), (1355, 727), (1325, 728), (1295, 725),
                     (1272, 719), (1255, 711), (1240, 706)], float)
    moss_ = [[(1200, 560), (1200, 636), (1238, 640), (1246, 650), (1251, 657), (1254, 658.5), (1258, 653), (1262, 645), (1266, 637), (1271, 632.5), (1277, 634), (1282, 637), (1287, 642), (1294, 643), (1300, 641), (1305, 645), (1307, 650),
              (1298, 655), (1290, 661), (1280, 669), (1272, 675), (1262, 681), (1254, 688), (1248, 698), (1245, 707), (1246, 760), (1282, 760), (1282, 730), (1284, 712), (1288, 702), (1294, 692), (1300, 684), (1303, 676), (1304, 670), (1309, 663),
              (1314, 656), (1320, 654), (1326, 657), (1334, 661), (1342, 663.5), (1347, 660), (1350, 653), (1354, 648), (1359, 649), (1363, 651), (1368, 645), (1373, 640), (1378, 641), (1386, 646), (1394, 650), (1430, 650), (1430, 560)],
             [(1350, 688), (1353, 684), (1357, 684), (1361, 688.5), (1365, 694.5), (1370, 696.5), (1377, 693), (1382, 690), (1385, 686.5), (1388, 686.5), (1391, 692), (1392, 702), (1396, 712), (1396, 770), (1340, 770), (1345, 722), (1349, 706), (1350, 690)]]
    light_ = [[(1215, 640), (1243, 643), (1254, 660), (1271, 631), (1286, 642), (1303, 646), (1296, 652), (1280, 655), (1266, 661), (1254, 667), (1244, 675), (1237, 688), (1232, 700), (1215, 700)],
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

    def rock(P):
        x, y, a, b, t = place(P)
        q = np.stack([a, b, t], 1)
        d = (np.abs(np.hypot(a, b)) ** 2.3 + np.abs(t) ** 2.3) ** (1 / 2.3) - 1
        w = q @ np.stack([D.X, D.Y, D.Z])
        for n, o in cuts:
            d = smax(d, w @ n - o, 0.060)
        foot = smax(ellipsoid(P, (-0.055, -0.02, -0.050), (0.335, 0.375, 0.270)), (np.hypot(a, b) - 0.985) * 0.33, 0.04)      # it stands broad on the ground, behind what the painting shows
        d = smin(d * 0.33, foot.astype(F32), 0.070) + 0.0030 * noise(P, 9.0, 3) + 0.0012 * noise(P, 24.0, 4)
        d = smax(d, ((P[:, 2] - 0.216) * 0.9277 - (P[:, 0] + 0.074) * 0.3733 - 0.32 * P[:, 1]) / 1.05, 0.045)       # two pebbles lie in front of it on the ground, at its left foot
        return (d - 0.0050 * step(-0.012, 0.014, D.dist(light_, x, y)) * step(-0.1, 0.1, t)).astype(F32)           # the lit faces stand a little proud of the darker ones

    ground = lambda x, y: np.linalg.solve(np.array([[D.Y @ [0, 0, 1], 0], [0, 1]]), [(cy - y) / D.k + C @ D.Y, 0])[0]                                  # how far in front a painted pixel of the ground lies

    def moss_field(P):
        x, y, a, b, t = place(P)
        w = 0.6 * noise(P, 26.0, 15)
        front = D.dist(moss_, x + w, y + 0.8 * w) + 0.0062 * noise(P, 34.0, 16) + 0.0030 * noise(P, 62.0, 18)
        back = 0.8 * (P[:, 1] - 0.215) + 0.035 * noise(P, 7.0, 21) + 0.010 * noise(P, 24.0, 22)
        return lerp(back, front, step(-0.30, -0.02, t))

    def moss(P):
        m = moss_field(P)
        d = rock(P) - 0.0040 * step(-0.004, 0.006, m) - 0.0180 * step(-0.004, 0.058, m) + 0.0040 * noise(P, 17.0, 6) * step(0.0, 0.05, m) + 0.0014 * noise(P, 52.0, 7)
        return smax(d, -m * 0.60, 0.006)

    def rock_paint(P, N):
        x, y, a, b, t = place(P)
        c = flat(P, '867c77') * (1 + 0.08 * fbm(P, 6.0, 3, 2) + 0.05 * fbm(P, 28.0, 2, 3))[:, None]
        c = mix(c, 'b9ab9e', 0.85 * step(-0.010, 0.014, D.dist(light_, x, y)) * step(-0.1, 0.1, t))
        c = mix(c, 'd3c0aa', 0.60 * step(1262, 1236, x) * step(700, 660, y))
        c = mix(c, '7a6b58', 0.62 * step(694, 730, y + 5 * noise(P, 7.0, 5)))
        c = mix(c, 'a8946f', 0.55 * step(1300, 1236, x) * step(668, 706, y + 4 * noise(P, 9.0, 25)))                     # dust of the sand on the left foot
        c = mix(c, '6c6569', 0.70 * step(1335, 1372, x))
        return mix(c, '5c5a24', 0.60 * step(-0.016, 0.001, moss_field(P)))

    def moss_paint(P, N):
        x, y, a, b, t = place(P)
        up = 0.5 + 0.5 * N[:, 1]
        c = flat(P, '86851f')
        c = mix(c, 'bdb03a', 0.75 * step(1345, 1250, x + 0.9 * (y - 620)) * step(690, 640, y))              # light at the top on the left
        c = mix(c, '5c6a1a', 0.70 * step(1335, 1385, x))                                                 # the far side lies in the shade
        c = mix(c, '8c8b22', 0.60 * step(655, 690, y))
        c = mix(c, '3f4d12', 0.60 * step(0.50, 0.15, up))
        c = mix(c, '5d6816', 0.38 * step(0.05, 0.50, fbm(P, 26.0, 2, 19)))                                      # soft dabs
        c = mix(c, 'c9bc48', 0.30 * step(0.10, 0.55, fbm(P, 30.0, 2, 23)) * step(700, 630, y))
        return c * (1 + 0.10 * fbm(P, 58.0, 2, 10))[:, None]
    touch = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'touch_boulder.json')
    touch = json.load(open(touch)) if os.path.exists(touch) and '--plain' not in sys.argv else {}
    painted = lambda n, f: touched(f, touch[n]['at'], touch[n]['r'], touch[n].get('lines', ())) if n in touch else f
    lo, hi = A3(-0.47, -0.05, -0.36), A3(0.47, 0.58, 0.58)
    # the light chip that lies on the moss: under the painted pixel (1351, 625)
    s = C + ((1347.5 - cx) * D.X - (628 - cy) * D.Y) / D.k + np.linspace(0.8, -0.2, 1001)[:, None] * D.Z
    s = s[np.argmax(moss(s.astype(F32)) < 0)] - 0.004 * D.Z
    parts = [Part('rock', rock, lo, hi, 0.0120, 3400, painted('rock', rock_paint), texel=1.0, keep=lambda V: V[:, 1] > -0.03),
             Part('moss', moss, lo, hi, 0.0095, 7600, painted('moss', moss_paint), texel=1.0, keep=lambda V: V[:, 1] > -0.03),
             Part('chip', lambda P: ellipsoid(P, s, (0.030, 0.012, 0.022), rot(34, 0, -20)) + 0.004 * noise(P, 34.0, 41), s - 0.05, s + 0.05, 0.0055, 160, painted('chip', lambda P, N: mix(flat(P, 'bdb693'), '8f8a63', 0.6 * step(0.1, -0.5, N[:, 1]))))]
    build(parts, hide_depth=0.020, log=lambda s: print(f'{time.time() - t0:5.1f}s boulder', s))
    if '--shape' in sys.argv:
        n = [len(p.V) for p in parts]
        save_shape(os.path.join(OUT, 'boulder_shape.npz'), parts, lambda p: (np.zeros((len(p.V), 4), int), np.tile([1.0, 0, 0, 0], (len(p.V), 1))), ['root'])
    # soft plants at the foot. Their upper sides face the viewer, so that no leaf shows a dark back
    B = Bunch()
    rng = np.random.default_rng(3)
    frond = petal(na=6, m=2, dome=0.22, bend=0.22, tip=0.75, belly=0.42)
    spot = lambda x, y: np.array([(x - cx) / D.k, 0.0, ground(x, y)]) if x > 9 else np.array([x, 0.0, y])          # by painting pixel, or by place where the painting does not show it
    # fans of upright fronds: place, leaves, length, width, tone, how far they fan out (degrees), turned towards (degrees, 0 is the viewer)
    for x, y, n, s, wide, tone, fan, turn in ((1221, 703, 11, 0.200, 0.17, 0.30, 17, -4), (1216, 706, 11, 0.215, 0.17, 0.66, 17, -10), (1210, 709, 9, 0.140, 0.20, 0.36, 30, -18), (1209, 710, 9, 0.130, 0.22, 0.74, 32, -20), (1222, 713, 8, 0.085, 0.26, 0.40, 40, 0),
                                              (1272, 727, 11, 0.090, 0.30, 0.42, 40, 0), (1280, 729, 6, 0.055, 0.34, 0.36, 50, 10),
                                              (1321, 738, 11, 0.100, 0.30, 0.58, 40, 6), (1331, 741, 9, 0.066, 0.32, 0.44, 56, 24),
                                              (1378, 735, 8, 0.066, 0.26, 0.42, 56, 20), (1391, 729, 8, 0.060, 0.26, 0.38, 60, 30),
                                              (-0.26, -0.205, 12, 0.110, 0.24, 0.48, 70, 200), (0.06, -0.268, 11, 0.095, 0.24, 0.42, 70, 180), (0.33, -0.150, 9, 0.085, 0.24, 0.40, 70, 130)):
        c = spot(x, y)
        T_ = np.radians(turn)
        out, side = np.array([np.sin(T_), 0, np.cos(T_)]), np.array([np.cos(T_), 0, -np.sin(T_)])
        for i in range(n):
            w = np.radians(fan) * (2 * (i + 0.5) / n - 1 + 0.10 * rng.normal())
            lean = 0.06 + 0.42 * rng.random()
            d = np.sin(w) * side + np.cos(w) * np.array([0, 1.0, 0]) + lean * out
            l = s * (1 - 0.30 * abs(w) / np.radians(fan)) * (1 + 0.14 * rng.normal())
            q = c + 0.24 * s * (2 * (i + 0.5) / n - 1) * side + (0.10 * s * rng.normal() + 0.05 * s) * out - [0, 0.006, 0]
            B.leaf(frond, q, frame(d, out * 0.9 + np.array([0, 0.45, 0]) + 0.15 * rng.normal(size=3)), (l, l * wide, l * wide), np.clip(tone - 0.60 + 0.68 * frond[3] + 0.06 * rng.normal(), 0.02, 0.98),
                   soft=c - np.array([-0.12, 0.60, -0.10]), mix_n=0.70)          # the sun stands behind on the left: their light comes from above, or they would lie in their own shade
    finish('boulder', parts, 1024, reach=0.16, B=B, pal=MOSSY, rough=0.95, tint=(0.42, 0.38, 0.36), strength=0.75, n=24)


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
          ('shade', 571, 1073, 14, 0.075, 0.050), ('shade', 586, 1078, 14, 0.066, 0.044), ('shade', 600, 1070, 13, 0.070, 0.044), ('shade', 614, 1064, 13, 0.070, 0.040), ('shade', 624, 1056, 13, 0.060, 0.040), ('shade', 627, 1043, 17, 0.090, 0.080),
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
BUNCH = [(469, 988, 0.060, 9.8, (0.12, 0.85, 0.52), 'pink'), (458, 997, 0.080, 9.8, (-0.35, 0.88, 0.40), 'blush'), (472, 1002, 0.098, 6.0, (0.10, 0.70, 0.75), 'shell'),
         (482, 980, 0.045, 8.8, (-0.32, 0.95, 0.22), 'white'), (495, 994, 0.070, 9.8, (0.12, 1.05, 0.06), 'rose')]
# single flowers on the moss: x, y, size in pixels, colour
SINGLE = [(421, 947, 7.0, 'cream'), (430, 940, 6.5, 'cream'), (425, 973, 9.5, 'snow'), (420, 984, 7.0, 'peach'), (446, 962, 7.5, 'cream'), (404, 951, 5.0, 'lemon'), (392, 962, 5.0, 'lemon'), (387, 982, 5.0, 'lemon'), (392, 1006, 4.0, 'gold'),
          (513, 927, 8.5, 'apricot'), (503, 916, 5.5, 'peach'), (521, 934, 5.5, 'mauve'), (510, 938, 5.0, 'mauve'), (532, 956, 6.5, 'honey'), (566, 936, 5.0, 'lemon'), (582, 996, 6.0, 'orange'), (590, 1003, 4.0, 'honey')]
# the violet flowers on the cap: x, y, size in pixels
VIOLET = [(549, 994, 4.0), (556, 992, 3.6), (557, 997, 4.2), (564, 995, 4.2), (565, 1000, 4.2), (572, 997, 4.0), (573, 1003, 4.4), (580, 1002, 4.0), (582, 1007, 4.0), (571, 991, 3.4), (589, 1007, 3.4), (577, 995, 3.4), (587, 1002, 3.4), (563, 990, 3.2), (545, 995, 3.0), (551, 998, 3.2)]
# flowers on the far side: place in metres from which they sink onto the moss, size in metres, colour
FAR = [((0.00, 0.24, -0.58), 0.036, 'pink'), ((0.08, 0.20, -0.60), 0.030, 'white'), ((-0.20, 0.20, -0.56), 0.030, 'lemon'), ((0.28, 0.34, -0.42), 0.032, 'rose'), ((-0.42, 0.32, -0.38), 0.032, 'cream'), ((0.12, 0.28, -0.52), 0.028, 'peach'), ((-0.12, 0.30, -0.52), 0.028, 'white'), ((-0.32, 0.20, -0.50), 0.026, 'pink')]
HUES = dict(apricot=('f4b898', 'dc907a'), blush=('dca898', 'c08078'), honey=('c8a068', '946c40'), snow=('fdf0dc', 'e8ccb0'), clay=('766450', '564432'), pink=('f4c4b4', 'dc9a90'), rose=('eccfc0', 'd6a896'), white=('fdf3e0', 'dccab0'), shell=('b2a67c', '887650'), cream=('fff2b4', 'e4cc7a'), lemon=('fdf08c', 'e4cc58'), gold=('e2cc3c', 'b49a24'), peach=('f2bc90', 'cc8c60'), mauve=('b88c74', '8c6858'), orange=('b4821a', '905c0e'), violet=('806868', '645252'))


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
        fl.append((p + 0.20 * s / BED.per[0, 0] * q, q, s / BED.per[0, 0], h, 1))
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

        def paint(P, N):
            r = np.linalg.norm(P[:, None] - M, axis=2) / S_
            i = r.argmin(1)
            o = (P - M[i]) / S_[i][:, None]
            h = (o * Q[i]).sum(1)
            rho = np.linalg.norm(o - h[:, None] * Q[i], axis=1)
            t = np.clip(0.56 + 0.40 * step(0.15, 0.80, rho) + 0.30 * (N * Q[i]).sum(1), 0, 1)                      # petals: light rim, a warm breath towards the heart
            c = hue[i, 1] + (hue[i, 0] - hue[i, 1]) * t[:, None]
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
        ((627, 1036, 0.098), (621, 1053, 0.042), 14.0, '34482c'), ((630, 1036, 0.098), (638, 1052, 0.042), 14.0, '4b5d2f'), ((626, 1044, 0.074), (629, 1062, 0.020), 14.0, '314c2e'),
        ((622, 1034, 0.098), (607, 1040, 0.048), 13.0, '3a4c2d'), ((632, 1034, 0.098), (649, 1041, 0.048), 13.5, '384a35'), ((624, 1032, 0.100), (611, 1015, 0.090), 13.5, '253422'),
        ((627, 1032, 0.104), (628, 1016, 0.082), 13.0, '2d3d28'), ((630, 1033, 0.100), (643, 1023, 0.070), 13.0, '334732'), ((619, 1046, 0.060), (610, 1057, 0.024), 13.0, '2f3e25'),
        ((637, 1046, 0.060), (650, 1055, 0.024), 13.0, '4a5f3c'), ((638, 1074, 0.036), (627, 1071, 0.030), 11.0, '263928'), ((640, 1084, 0.030), (651, 1080, 0.028), 10.5, '677241')]
# the leafy plant under the blossoms: root and tip (pixel x, y, metres in front of the middle), width in pixels, colour
UNDER = [((482, 1016, 0.085), (452, 1009, 0.100), 14.0, '556937'), ((485, 1034, 0.110), (457, 1027, 0.130), 11.5, '6f8342'), ((485, 1018, 0.085), (506, 1003, 0.080), 12.5, '4e5a3a'), ((482, 1026, 0.100), (476, 1001, 0.090), 17.0, '697932'),
         ((486, 1030, 0.095), (492, 1006, 0.080), 13.5, '65752e'), ((474, 1022, 0.095), (461, 1002, 0.085), 12.0, '344f37'), ((480, 1028, 0.112), (494, 1068, 0.232), 9.0, '505d27'), ((464, 1036, 0.112), (477, 1065, 0.218), 9.5, '686819'),
         ((484, 1036, 0.085), (500, 1022, 0.070), 11.0, '323823'), ((478, 1040, 0.095), (462, 1040, 0.120), 11.0, '3a4a1c'), ((480, 1044, 0.110), (482, 1022, 0.100), 14.0, '6d8431'),
         ((478, 1034, 0.090), (464, 1016, 0.085), 15.0, '485f21'), ((488, 1028, 0.080), (482, 1006, 0.075), 15.0, '627630'), ((474, 1044, 0.112), (464, 1030, 0.118), 12.0, '6f7b31'), ((481, 1032, 0.112), (473, 1015, 0.118), 13.0, '80963b')]


def bed_leaves():
    """The leafy plant under the bunch and the large round leaves in front, one by one as painted (FRONT and UNDER), and their palette: a band for every leaf colour."""
    B = Bunch()
    plump, small = leaf(na=9, nb=4, round_tip=0.95, width=1.0, thick=0.52, cup=0.08, bend=0.25, point=-0.42), leaf(na=7, nb=3, round_tip=0.95, width=1.0, thick=0.50, cup=0.08, bend=0.25, point=-0.42)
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
    s = Chunk(a, [((-0.31, 0.78, 0.55), p, 'ccc3b9'), ((-0.10, 0.76, 0.64), p, 'b3abad'), ((0.20, 0.78, 0.60), (1216, 757, 0.158), 'a9a4a8'), (rim((1196.6, 766), (1212, 756.5)), (1204, 761.3, 0.135), 'ddd8cc'), (rim((1192.5, 774), (1196.6, 766)), (1194.5, 770, 0.10), 'd6cfc0'),
                  (rim((1210, 756), (1217, 757)), (1213, 756, 0.158), 'd6d2c8'), (rim((1216, 757), (1243.5, 778)), (1230, 767.5, 0.09), 'b4aaa2'), ((0.72, 0.68, 0.14), (1232, 780, None, 2), 'a3928a'), ((-0.1, 0.40, -0.92), (1212, 757, 0.135), 'b4aaa0'),
                  ((-0.30, 0.22, 0.93), (1208, 783.5, None, 1), 'c2a899'), ((0.55, 0.30, 0.78), (1226, 788, None, 2), 'b49c8e'), (rim((1244, 778), (1244, 790)), (1244, 784, 0.030), 'ae9c90'), (rim((1181, 790), (1181.8, 778)), (1181.3, 785, 0.030), 'cdbfae'), ((0, -1, 0), (1213, 790, -0.022), '7d6a50'),
                  ((-0.12, 0.98, 0.16), (1187, 780.8, None, 9), 'dfd9cd'), ((0.80, 0.55, 0.24), (1192.5, 780, None, 9), 'c0b6ae'), (rim((1182, 775.5), (1192, 773)), (1187, 774, 0.050), 'dcd6ca')])
    back = unit3((0, 0.16, -1.0))                                                                               # nobody sees the back in the picture: it ends the stone in time
    rock = lambda P: smax(smax(smin(s(P, range(0, 9), 0.0045), s(P, (14, 15, 16), 0.0060), 0.005), s(P, range(9, 14), 0.0055), 0.012), P @ back - 0.1340, 0.012) + 0.0010 * noise(P, 17.0, 3)
    f, lo, hi, paint = cushion([(a.at(x, y, h), (r, r, r)) for x, y, h, r in ((1225.3, 795.3, 0.023, 0.0265), (1230.3, 791.6, 0.029, 0.0260), (1235, 788.6, 0.034, 0.0255), (1239.3, 786, 0.036, 0.0245), (1234.5, 793.4, 0.015, 0.0250))],
                               ('d8be50', 'cdb75c', 'd6c587', 'e0d3ae', 'b5a34f'), 6)
    done['stone_a'] = [Part('rock', rock, (-0.20, -0.03, -0.15), (0.20, 0.18, 0.15), 0.0060, 640, grey(rock, s, 0.155, f, [((1199, 785.5), (1216, 788.5), 9), ((1201, 766), (1199.5, 777), 0), ((1204, 768), (1222, 776), 8)], 3)), Part('moss', f, lo, hi, 0.0050, 460, paint)]
    # stone_b: a broad block with a light face to the left, a large one towards the viewer and a dark one to the right
    b = Spot((-0.4, 0, 1.2898), 0, 1.05)
    u, v = (762, 958.5, 0.072), (786, 966, 0.081)
    t = Chunk(b, [(None, (u, v, (795, 935, 0.176)), 'e6d8bf'), (None, (v, (797, 934, 0.177), (811, 976.5, 0.056)), 'aea5a5'), ((0.45, 0.33, 0.83), (811, 976, None, 1), 'aa9a96'), ((-0.12, 0.16, 0.98), (811, 976.5, None, 1), 'a89284'), ((-0.58, 0.22, 0.785), (772, 962.0, None, 0), 'cfb3a6'),
                  (rim((756, 976), (756.5, 960)), (756.5, 967, 0.045), 'cdbfae'), (rim((760.5, 955), (787, 936)), (774, 944.6, 0.110), 'd2c8b6'), (rim((792, 933.6), (810, 933.6)), (801, 933.6, 0.176), 'cfc8bb'), (rim((812, 935), (843, 957)), (828, 946.2, 0.110), 'b0a69e'), (rim((846.3, 962), (845.5, 980)), (846, 970, 0.045), 'a4948c'),
                  ((-0.2, 0.40, -0.90), (798, 934, 0.120), 'b8aea4'), ((0, -1, 0), (800, 975, -0.024), '7d6a50')])
    rear = unit3((0, 0.05, -1.0))
    block = lambda P: smax(t(P), P @ rear - 0.0770, 0.012) + 0.0012 * noise(P, 14.0, 8)
    cracks = [((820.5, 946.5), (829, 952.5), 1), ((829, 952.5), (833, 951.5), 1), ((776, 955), (783, 949), 0), ((790, 945), (806, 958), 10)]
    B, rng, bl = Bunch(), np.random.default_rng(5), petal(na=4, m=2, width=1.0, dome=0.40, bend=0.45, tip=0.45, belly=0.55)
    for x, y, h, lean, count, size in ((804, 987.7, 0.0, (-0.10, 1.0, 0.45), 15, 0.050), (821, 986.2, 0.0, (0.30, 1.0, 0.40), 15, 0.050)):         # two bright tufts at the foot
        c, ax = b.at(x, y, h), unit3(lean)
        F = frame(ax, (0, 0, 1))
        for i in range(count):
            w, o = i * 2.4 + 0.3 * rng.normal(), 0.92 * np.sqrt((i + 0.4) / count)                                # from the middle outwards
            d = ax + o * (np.cos(w) * F[:, 0] + np.sin(w) * F[:, 2])
            l = size * (1.08 - 0.30 * o + 0.08 * rng.normal())
            B.leaf(bl, c - 0.012 * ax + 0.012 * o * (np.cos(w) * F[:, 0] + np.sin(w) * F[:, 2]), frame(d, ax - 0.4 * d), (l, l * 0.44, l * 0.44), np.clip(0.80 - 0.42 * o + 0.30 * bl[3] - 0.10 + 0.05 * rng.normal(), 0.02, 0.98), soft=c - 0.06 * ax, mix_n=0.75)
    done['stone_b'] = [Part('rock', block, (-0.25, -0.03, -0.18), (0.25, 0.21, 0.20), 0.0070, 700, grey(block, t, 0.175, None, cracks, 8))], B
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
