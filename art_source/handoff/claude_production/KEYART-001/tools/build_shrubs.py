"""Leaf mounds for the forest edge and the three blueberry bushes, after the painting.
Run: python3 build_shrubs.py <out folder> [names]"""
import sys, time, os
from clay import *
from foliage import *

out = sys.argv[1]
t0 = time.time()


def want(name):
    return len(sys.argv) < 3 or name in sys.argv[2:]


# ---- bushes of round leaf balls, like the crowns of the oaks: mound_a, mound_b, mound_lime, mound_dark, bush_left, bush_birch and bush_soft
import sculpt
from campose import Cam


def norm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def turned_by(deg):
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


class Aim:
    """The painting as it is seen from a plant: pixels of the picture (2048 x 1270) to places in the model. foot, size, turn and lean as in layout.py."""

    def __init__(self, foot, size, turn=0.0, lean=6.0):
        self.cam, self.size, a = Cam(pitch=38.0, fov=22.0, ppm=192.0), size, np.radians(lean)
        self.M = np.array([[1, 0, 0], [0, np.cos(a), np.sin(a)], [0, -np.sin(a), np.cos(a)]]) @ turned_by(turn)      # model to scene
        self.at = self.cam.ground(*foot)
        self.eye, self.right, self.up, self.front = (self.cam.C - self.at) @ self.M / size, self.cam.R @ self.M, self.cam.U @ self.M, turned_by(-turn) @ [0, 0, 1]

    def ray(self, x, y):
        return (self.cam.F + (x - 1024) / self.cam.s * self.cam.R - (y - 635) / self.cam.s * self.cam.U) @ self.M

    def seen(self, x, y, z):
        """The place that the painting shows at this pixel, z in front of the middle of the plant (towards the viewer)."""
        d = self.ray(x, y)
        return self.eye + d * (z - self.eye @ self.front) / (d @ self.front)

    def pixel(self, P):
        """Where the painting shows places of the model, and how many pixels one unit of it is long there."""
        W = np.atleast_2d(P) @ self.M.T * self.size + self.at
        return self.cam.project(W), self.cam.s / self.cam.depth(W) * self.size


def light_from(c):
    """Where the light of a ball comes from: above and to the left for everybody who looks at it from outside."""
    o = norm(np.array([c[0], 0.0, c[2]]) + [0, 0, 1e-3])
    return norm(0.42 * o - 0.55 * np.cross([0.0, 1.0, 0.0], o) + [0, 0.72, 0])


class Ball:
    """One leaf ball: middle, radius, where its rosette looks. deep, warm: how light and how yellow its leaves are without light, peak, gold: the same in the light, lit: where the light ends on it (-1 to 1).
    painted: leaves of its own at their painted place, seen with aim: middle, half length and half width in pixels, turn (0 to the right, 90 up), extra height."""

    def __init__(self, c, r, axis=None, deep=0.40, peak=0.85, warm=0.30, gold=1.0, lit=0.45, painted=(), rings=None, body=0.94, fine=True, aim=None, sun=None):
        self.c, self.r, self.painted, self.aim = np.array(c, float), float(r), painted, aim
        o = norm(self.c * [1, 0, 1] + [0, 0, 1e-3])
        self.axis = norm(np.array(axis, float)) if axis is not None else norm(0.75 * o + [0, 0.62, 0])
        self.sun = norm(np.array(sun, float)) if sun is not None else light_from(self.c)
        self.deep, self.peak, self.warm, self.gold, self.lit, self.rings, self.body, self.fine = deep, peak, warm, gold, lit, rings, body, fine


class Painted:
    """The light that the painting shows on a bush, as far out of focus as it is there: a small table over the picture (bush_light.json), one pair of numbers for every 4 to 7 pixels, how yellow (u) and how light (v), 0 to 1000 in base 36.
    It was measured by drawing the bush, comparing it with the painting and correcting the table, until both were the same. Points of the bush that the painting shows take what lies at their pixel, all others follow the rule in rosettes()."""

    def __init__(self, name):
        t = LIGHTS.get(name)
        self.known = t is not None
        if self.known:
            self.x, self.y, self.cell = t['x'], t['y'], t['cell']
            self.uv = np.array([[int(row[i:i + 2], 36) for i in range(0, len(row), 2)] for row in t['u'] + t['v']], float).reshape(2, len(t['u']), -1) / 1000

    def at(self, xy):
        """How yellow, how light, and 1 inside the table, 0 outside of it."""
        if not self.known:
            return np.full(len(xy), 0.5), np.full(len(xy), 0.5), np.ones(len(xy))
        h, w = self.uv.shape[1:]
        x, y = (xy[:, 0] - self.x) / self.cell, (xy[:, 1] - self.y) / self.cell
        out = np.maximum(np.maximum(-x, x - w + 1), np.maximum(-y, y - h + 1))
        x, y = np.clip(x, 0, w - 1.001), np.clip(y, 0, h - 1.001)
        i, j = x.astype(int), y.astype(int)
        x, y = x - i, y - j
        return *((g[j, i] * (1 - x) + g[j, i + 1] * x) * (1 - y) + (g[j + 1, i] * (1 - x) + g[j + 1, i + 1] * x) * y for g in self.uv), step(4.0, 1.0, out)


def painted_leaf(b, leaf, high, grow):
    """A leaf at its painted place on the ball: middle, half length and half width in pixels, turn (0 to the right, 90 up). Returns the line along its middle and its radius for sculpt.eggs, in radii of the ball."""
    x, y, a, w, turn = leaf[:5]
    aim = b.aim
    ppm = aim.pixel(b.c)[1][0] * b.r
    d, o = norm(aim.ray(x, y)), (aim.eye - b.c) / b.r
    m, w = -(o @ d), w / ppm
    hc, past = high - 0.30 * w, np.linalg.norm(o + d * m)                                  # the middle of the leaf stands this far from the middle of the ball. The line of sight meets it there, or it passes the ball
    P = o + d * (m - max(0.0, hc * hc - past * past) ** 0.5)
    high, e = high + max(0.0, past - hc), norm(P)
    way = np.cos(np.radians(turn)) * aim.right + np.sin(np.radians(turn)) * aim.up
    t = norm(way - e * (way @ e))
    s = np.cross(e, t)
    flat = lambda v: max(np.hypot(v @ aim.right, v @ aim.up), 0.70)                       # how much shorter it looks because the ball curves away
    a, w = a / ppm / flat(t), w / flat(s)
    W = w * grow
    run = max(2 * (a * grow - 0.62 * W), 0.06)
    P = [e * np.cos(q) + t * np.sin(q) for q in np.linspace(-0.5, 0.5, 6) * run]
    return sculpt.Lobe(np.array(P) * (high - 0.68 * W), np.full(6, W / 1.06))


def leaves_of(b, i, high, hang, odd, grow):
    """All leaves of a ball: the painted ones at their place, a rosette in the room that is left."""
    up = np.array([0.0, 1.0, 0.0])
    Z = norm(-up + b.axis * b.axis[1]) if abs(b.axis[1]) < 0.98 else np.array([0.0, 0.0, 1.0])
    R = np.stack([np.cross(b.axis, Z), b.axis, Z], 1)
    p = sculpt.leaf_ball('b%d' % i, i, 0, b.rings, b.body, 0.02, odd=odd, lean=float(np.arccos(np.clip(b.axis[1], -1, 1))), hang=hang)
    own = [painted_leaf(b, q, high + (q[5] if len(q) > 5 else 0), grow) for q in b.painted]
    mid, wide = np.array([norm(q.pts[2:4].mean(0)) for q in own]).reshape(-1, 3), np.array([q.radii.max() for q in own])
    rest = []
    for q in p.lobes:
        q = sculpt.Lobe(q.pts @ R.T, q.radii)
        if len(own):                                                                      # no leaf of the rosette where a painted one lies
            near = min(np.arccos(np.clip(norm(q.pts[[2, 3, 4]]) @ m, -1, 1)).min() - 0.75 * w for m, w in zip(mid, wide))
            if near < 0.45 * q.radii.max():
                continue
        rest.append(q)
    p.lobes = own + rest
    return p


def seen_from(P, C, R, own, eye):
    """1 where nothing but the ball itself lies between a point and the eye."""
    v = norm(eye - P)
    q = P[:, None] - C[None]
    s = (q * v[:, None]).sum(2)
    D = s * s - (q * q).sum(2) + (0.90 * R[None]) ** 2
    hit = (D > 0) & (np.sqrt(np.maximum(D, 0)) - s > 0)
    hit[:, own] = False
    return 1.0 - hit.any(1)


def open_to(P, C, R, own, aim=None):
    """Which points somebody sees who walks around the bush, or who looks at the painting (aim): a line of sight counts when it passes all balls."""
    free = np.zeros(len(P))
    R2 = (np.where(np.arange(len(R)) == own, 0.70, 0.88) * R) ** 2
    q = P[:, None] - C[None]
    for v in [*sculpt.LOOK, *([norm(aim.eye - C.mean(0))] if aim else [])]:
        s = q @ v
        D = s * s - (q * q).sum(2) + R2[None]
        f = ~((D > 0) & (np.sqrt(np.maximum(D, 0)) - s > 0)).any(1)
        free += f
    return (free > 1) | (f if aim else False)


PARTS = {}                                                                                # for the measuring script


def rosettes(name, balls, pal, heart, high=1.06, hang=0.16, odd=1.0, mesh=(5, 6, 2), rough=(4, 4, 1), point=0.30, flat=0.80, steep=3.4, relief=(0.10, 0.45), own=(0.06, 0.45), far=0.26, crease=(0.10, 0.25),
             luck=0.40, shade_=0.70, rim=0.15, tip=0.05, ground=0.25, melt=0.85, grow=1.15, seed=1):
    """A bush of leaf balls. Every ball is a smooth body out of which plump leaves grow (sculpt.eggs). heart: middle and half widths of the dark inside.
    Lit leaves are picked one by one. melt: 0 a leaf has a clean edge in colour, 1 its light goes over softly into the ball, as in the parts of the painting that are out of focus.
    relief: how much a leaf in the shade and one in the light has a light and a dark side, own: how much its own shape turns the light, crease: how dark the grooves are, shade_: how much the balls take from each other."""
    rng = np.random.default_rng(seed)
    C, R = np.array([b.c for b in balls]), np.array([b.r for b in balls])
    mid = C.mean(0) * [1, 0.35, 1]
    B, count, light = Bunch(), 0, Painted(name)
    for i, b in enumerate(balls):
        p = leaves_of(b, 31 * seed + i, high, hang, odd, grow)
        n = mesh if b.fine else rough
        tag = name + repr([round(float(p.body), 5)] + [np.round(np.r_[q.pts.ravel(), q.radii], 4).tolist() for q in p.lobes])
        p, = sculpt.eggs(tag, [p], *n, point, flat)
        # the ball keeps all its triangles (eggs drops those whose corners are covered): one can look under the leaves. A coarse ball is a little larger, because its flat faces lie deeper than the round one
        V, T = sculpt.ico(n[2])
        p.T = np.concatenate([T, p.T[p.T.max(1) >= len(V)]])
        p.V = np.array(p.V)
        p.V[:len(V)] *= 1.0 if n[2] > 1 else 1.025
        P, N, d = b.c + p.V * b.r, p.N, norm(p.V)
        k, leaf = p.lobe, step(0.10, 0.02, p.near[:, 0])                                   # leaf: 1 on a leaf, 0 on the smooth ball between them
        e = np.array([norm(q.pts[3]) for q in p.lobes])
        dice = np.clip(rng.normal(size=len(e)), -1.6, 1.6)
        w, back = d @ b.sun, step(0.05, 0.55, p.along) * step(0.05, 0.90, (N * d).sum(1))
        on = leaf * lerp(1.0, back, melt)
        # the rule: leaves towards the light are light and yellow, one more, one less, the others melt into the ball
        g = 0.5 + 0.5 * np.tanh(1.5 * (steep * (0.65 * e @ b.sun + 0.35 * e @ b.axis - b.lit) / 0.62 + luck * dice))
        body = 0.5 + 0.5 * np.tanh(1.2 * steep * (0.65 * w + 0.35 * d @ b.axis - b.lit) / 0.62)
        v = b.deep * (1 + 0.35 * np.clip(w, -1, 1)) * lerp(1.0, 1 + 0.5 * (b.peak / b.deep - 1), body * melt)
        u = b.warm + (b.gold - b.warm) * 0.5 * body * melt
        lit = on * g[k]
        v, u = lerp(v, b.deep + (b.peak - b.deep) * g[k], lit), lerp(u, b.warm + (b.gold - b.warm) * g[k], lit)
        if b.aim:                                                                          # what the painting shows of this ball
            up, vp, inside = light.at(b.aim.pixel(P)[0])
            seen = step(-0.42, -0.06, d @ norm(b.aim.eye - b.c)) * inside * seen_from(P + 0.01 * d, C, R, i, b.aim.eye)
            v, u, lit = lerp(v, vp, seen), lerp(u, up, seen), lerp(lit, step(0.45, 0.80, vp), seen)
        v, u = v * (1 + 0.04 * dice[k] * leaf) + tip * leaf * (p.along - 0.45), u + 0.08 * leaf * (p.along - 0.45)
        see = np.maximum(lit, 0.4 * step(-0.10, 0.75, w) * leaf)
        v = v * (1 + lerp(relief[0], relief[1], see) * ((N - d) @ b.sun))
        v = v * (1 - lerp(crease[0], crease[1], see) * np.clip((1 - p.open) * 1.7 - 0.10, 0, 1))
        # the neighbours take light, the ground too, and a ball is darker on the side away from the light
        free = np.ones(len(P))
        for j in np.flatnonzero(np.linalg.norm(C - b.c, axis=1) < R + b.r + 0.12):
            if j != i:
                z = C[j] - P
                L = np.linalg.norm(z, axis=1)
                free *= 1 - shade_ * np.clip((d * z).sum(1) / L + 0.15, 0, 1) * np.minimum(1, (R[j] / L) ** 2) * (0.75 + 0.25 * np.clip(z[:, 1] / L, -1, 1))
        free = free * (1 - rim + rim * step(-0.75, 0.35, w)) * (1 - ground + ground * step(0.0, 0.22, P[:, 1]))
        u = u - np.maximum(u - 0.32, 0) * (1 - free) * (1 - lit)                           # the deeper the shade, the greener
        v = v * lerp(free, 0.5 + 0.5 * free, lit)
        o = lerp(own[0], own[1], see)[:, None]
        n = norm(o * N + (1 - o) * ((1 - far) * d + far * norm(P - mid)) + [0, 0.04, 0])
        T = p.T
        T = T[open_to(P[T].mean(1) + norm(N[T].mean(1)) * 0.01, C, R, i, b.aim)]
        T = T[P[T][:, :, 1].max(1) > -0.01]                                                # nothing under the ground
        if not len(T):
            continue
        q = np.unique(T)
        m = np.zeros(len(P), int)
        m[q] = np.arange(len(q))
        P = P[q]
        P[:, 1] = np.maximum(P[:, 1], -0.03)
        B.add(P, n[q], m[T], np.stack([np.clip(u[q], 0.02, 0.98), np.clip(v[q], 0.02, 0.98)], 1))
        count += len(p.lobes)
    V, T = sculpt.ico(2)
    P = np.array(heart[0]) + V * heart[1]
    T = T[open_to(P[T].mean(1), C, R, -1)]
    if len(T):
        P[:, 1] = np.maximum(P[:, 1], -0.03)
        B.add(P, V, T, np.stack([np.full(len(V), 0.15), np.full(len(V), 0.10)], 1))
    PARTS[name] = balls
    nt, V = save_plant(os.path.join(out, name + '.glb'), name, B, pal)
    print(f'{time.time() - t0:5.1f}s', name, len(balls), 'balls', count, 'leaves', nt, 'triangles', np.round(V.max(0) - V.min(0), 3), 'low', round(float(V[:, 1].min()), 3))


# rings of a rosette, see build_oak.py: number of leaves, where they begin and end (angle from its middle), half the width of a leaf, how high its back stands at the root and at the tip
SMOOTH = ((4, 0.04, 0.54, 0.170, 1.02, 1.09), (7, 0.36, 1.02, 0.185, 0.97, 1.08), (8, 0.80, 1.48, 0.200, 0.94, 1.06), (9, 1.26, 1.92, 0.205, 0.92, 1.04), (8, 1.68, 2.28, 0.205, 0.90, 1.01), (5, 2.04, 2.52, 0.200, 0.88, 0.98))
PLUMP = ((3, 0.04, 0.62, 0.30, 1.06, 1.18), (6, 0.46, 1.22, 0.32, 0.98, 1.16), (7, 1.10, 1.86, 0.33, 0.92, 1.12), (6, 1.72, 2.44, 0.33, 0.86, 1.04))
# all greens of the bushes: across from blue-green over leaf green to yellow, down from shade to light
GREENS = palette([(0.0, '0a140a', '121804', '1c1a06'), (0.25, '2a4a2c', '42561a', '6a6412'), (0.5, '547a4e', '76902c', 'b8a624'), (0.75, '84a872', 'b0c24a', 'f4da3c'), (1.0, 'b8d29a', 'dce87e', 'fff590')])
LIGHTS = json.load(open('bush_light.json')) if os.path.exists('bush_light.json') else {}


def more_balls(aim, rows, **kw):
    """Balls that fill the bush or stand behind it, placed in the same way: middle and radius in pixels, z. They never sink into the ground, so no single leaf comes out of it."""
    L = []
    for x, y, r, z in rows:
        c = aim.seen(x, y, z)
        r = r / aim.pixel(c)[1][0]
        L.append(Ball(np.maximum(c, [-9, 0.55 * r, -9]), r, fine=False, aim=aim, **kw))
    return L


def painted_balls(aim, rows, tips, high=0.55, **kw):
    """Balls at their painted place. rows: middle in pixels, radius in pixels, z in front of the middle of the bush. tips: the painted leaves of each ball."""
    L = []
    for (x, y, r, z), t in zip(rows, tips):
        c = aim.seen(x, y, z)
        L.append(Ball(c, r / aim.pixel(c)[1][0], norm(aim.eye - c) * 0.75 + [-0.15, high, 0], painted=t, aim=aim, **kw))
    return L


if want('bush_left'):
    # the bush at the left edge of the painting, out of focus: four round balls, smooth and green, with large yellow leaf tips at their upper left. A painted leaf: middle, half length and half width in pixels, turn, extra height
    A = Aim((10, 632), 1.0)
    TIPS = (((18, 497, 11, 8.5, 10, 0.10), (34, 507, 9, 7, -20, 0.06), (4, 513, 9, 7, 0), (20, 514, 11, 7.5, -10), (4, 526, 9, 7, 0), (28, 531, 14, 9, -70), (8, 538, 16, 9, -45), (12, 556, 13, 8, -20)),
            ((68, 554, 13, 8, -50), (48, 566, 14, 10, 0), (78, 568, 15, 10, -80), (58, 583, 14, 9, -10), (30, 566, 12, 9, -60), (32, 546, 9.5, 9, 30), (87, 547, 8, 6.5, -50, 0.05), (45, 529, 13, 6.5, -10, 0.04), (52, 545, 8.5, 8, 60), (68, 529, 14, 9, 5, 0.08)),
            ((42, 614, 14, 10, -60), (18, 632, 15, 9, 80), (36, 634, 13, 9, 70), (15, 590, 13, 8, 0), (6, 609, 9, 8, 0), (30, 600, 12, 8, 25)),
            ((111, 607, 14, 8, -40), (90, 612, 12, 8, 0), (110, 625, 14, 9, -60), (88, 630, 16, 11, 0), (70, 624, 15, 9, 60), (118, 634, 11, 8, -70), (82, 593, 13, 6.5, -5), (96, 591, 8.5, 6.5, 0, 0.08)))
    BL = painted_balls(A, ((3, 530, 40, -0.20), (54, 557, 36, -0.06), (8, 622, 43, 0.22), (85, 632, 39, 0.22)), TIPS, rings=SMOOTH, body=1.0, deep=0.46, peak=0.86, warm=0.30, gold=0.80, lit=0.55)
    for b in BL[:3]:
        b.body = 0.94                                                                     # their leaves stand out of the ball, only the lowest one is smooth
    # what the painting does not show: the filling between them, the left side and the back
    BL += more_balls(A, ((58, 606, 34, 0.04), (96, 627, 28, 0.0), (30, 602, 32, -0.04), (-28, 592, 40, 0.12), (-62, 604, 42, 0.05), (-70, 566, 38, -0.12), (-44, 540, 40, -0.24), (28, 562, 36, -0.30), (-20, 566, 38, -0.42), (62, 596, 27, -0.28), (-62, 584, 34, -0.42)), deep=0.42, peak=0.74, warm=0.26, gold=0.72, lit=0.55, rings=PLUMP, body=0.95)
    rosettes('bush_left', BL, GREENS, (np.mean([b.c for b in BL], 0) - [0, 0.05, 0], (0.40, 0.26, 0.32)), mesh=(6, 8, 2), relief=(0.05, 0.30), own=(0.03, 0.35), crease=(0.05, 0.15), seed=3)


if want('mound_lime'):
    # the lime bushes at the lower right corner, one wide bush: round soft lumps of broad plump leaves, a row of them at the top with a dip in its middle
    A = Aim((1862, 1330), 1.0)
    ROWS = ((1714, 1237, 37, 0.05), (1781, 1185, 37, -0.10), (1829, 1165, 26, -0.22), (1870, 1206, 42, -0.05), (1792, 1248, 40, 0.18), (1938, 1172, 27, -0.24), (1987, 1166, 40, -0.14), (2028, 1155, 32, -0.24), (1935, 1257, 50, 0.18), (2028, 1217, 40, 0.06))
    TIPS = (((1750, 1250, 10, 14, 0), (1694, 1257, 14, 11, 0), (1692, 1234, 13, 12, 0, 0.09), (1722, 1250, 14, 12, 0), (1737, 1231, 14, 13, 0), (1717, 1202, 15, 13, 0, 0.12), (1713, 1216, 16, 13, 30, 0.04)),
            ((1768, 1211, 8, 10, 0), (1805, 1205, 13, 11, 0), (1748, 1201, 14, 14, 0), (1782, 1204, 14, 11, 0), (1783, 1158, 17, 14, 10, 0.13), (1794, 1183, 20, 14, 35), (1752, 1181, 13, 12, 30, 0.14)),
            ((1852, 1170, 10, 13, 0), (1830, 1168, 14, 9, 0), (1828, 1152, 18, 15, 0, 0.08)),
            ((1836, 1231, 11, 10, 0), (1872, 1236, 18, 12, 0), (1880, 1212, 20, 13, 0), (1852, 1217, 14, 12, 0), (1864, 1175, 13, 12, 0, 0.09), (1896, 1204, 14, 15, 0), (1844, 1198, 17, 17, 30), (1886, 1188, 21, 14, 0, 0.04)),
            ((1789, 1247, 14, 9, 0), (1828, 1251, 16, 15, 0), (1778, 1260, 14, 9, 0), (1801, 1222, 14, 10, 0, 0.04), (1777, 1231, 17, 14, 40, 0.04)),
            ((1956, 1172, 10, 14, 0), (1936, 1188, 19, 13, 0), (1935, 1161, 15, 13, 0, 0.12)),
            ((1988, 1207, 15, 10, 0), (2012, 1168, 14, 10, 0), (1963, 1164, 14, 17, 0), (1979, 1155, 16, 12, 0), (1977, 1138, 17, 14, 0, 0.10), (2006, 1136, 13, 14, 0, 0.10), (1986, 1182, 24, 13, 70, 0.03)),
            ((2032, 1160, 14, 10, 0), (2030, 1137, 13, 13, 0, 0.11)),
            ((1928, 1217, 18, 9, 0), (1988, 1245, 16, 18, 0), (1944, 1255, 14, 11, 0), (1922, 1238, 20, 12, 30), (1893, 1254, 22, 12, 40), (1958, 1234, 14, 12, 0, 0.03)),
            ((1996, 1218, 12, 14, 0), (2033, 1212, 12, 10, 0), (2018, 1242, 19, 12, 0), (2034, 1187, 15, 9, 0, 0.03), (2015, 1200, 20, 12, 65, 0.04)))
    BL = painted_balls(A, ROWS, TIPS, rings=PLUMP, body=0.95, deep=0.44, peak=0.76, warm=0.62, gold=0.92, lit=0.45)
    # balls that fill the gaps between them, then what the painting does not show: the front below the edge of the picture, the right side and the back
    BL += more_balls(A, ((1748, 1216, 32, -0.04), (1822, 1200, 34, -0.10), (1908, 1208, 36, -0.12), (1960, 1214, 34, -0.06), (1838, 1252, 36, 0.10), (2008, 1262, 34, 0.12),
                             (1862, 1290, 40, 0.30), (1712, 1300, 42, 0.22), (1775, 1328, 42, 0.36), (1858, 1345, 44, 0.42), (1945, 1338, 46, 0.40), (2030, 1300, 44, 0.28), (2082, 1190, 42, -0.12), (2088, 1262, 44, 0.08),
                             (1768, 1215, 31, -0.15), (1873, 1207, 36, -0.20), (1946, 1240, 43, -0.15), (2041, 1219, 42, -0.31),
                             (1758, 1222, 34, -0.26), (1808, 1198, 46, -0.36), (1872, 1234, 38, -0.27), (1938, 1204, 47, -0.40), (2010, 1208, 38, -0.28),
                             (1786, 1232, 45, -0.52), (1846, 1258, 39, -0.44), (1900, 1230, 47, -0.60), (1964, 1258, 38, -0.45)), deep=0.44, peak=0.76, warm=0.62, gold=0.92, lit=0.45, rings=PLUMP, body=0.95)
    rosettes('mound_lime', BL, GREENS, ([0.0, 0.22, -0.14], (0.46, 0.22, 0.20)), mesh=(5, 5, 2), high=1.08, relief=(0.08, 0.35), own=(0.08, 0.40), crease=(0.08, 0.18), melt=0.92, grow=1.15, far=0.65, shade_=0.45, seed=5)


if want('mound_b'):
    # the bush left of the oak at the smith: soft and loose, small rounded leaves, golden at the upper left, dark green at the right
    A = Aim((1378, 308), 1.04)
    ROWS = ((1332, 294, 23, 0.14), (1360, 269, 24, -0.04), (1402, 273, 25, -0.08), (1368, 299, 23, 0.16), (1430, 280, 23, -0.04), (1412, 303, 21, 0.12), (1381, 242, 15, -0.22), (1411, 243, 19, -0.26))
    TIPS = (((1322, 308, 9, 7, 0), (1338, 310, 9, 7, 0), (1342, 299, 8, 9, 0, 0.04), (1312, 302, 10, 7, 30, 0.10), (1329, 293, 11, 9, 0, 0.05), (1316, 287, 10, 7, 0, 0.12), (1341, 277, 10, 8, 0, 0.10), (1325, 275, 9, 8, 0, 0.14)),
            ((1374, 268, 9, 8, 0), (1345, 263, 9, 8, 0, 0.06), (1363, 258, 10, 8, 0), (1358, 275, 11, 9, 0, 0.05), (1376, 250, 12, 10, 0, 0.14), (1350, 251, 11, 9, 0, 0.14)),
            ((1393, 285, 9, 9, 0), (1408, 288, 9, 9, 0, 0.04), (1418, 272, 10, 9, 0), (1386, 270, 9, 10, 0, 0.04), (1396, 250, 10, 8, 0, 0.10), (1402, 262, 11, 9, 45, 0.05), (1418, 253, 12, 7, 15, 0.16)),
            ((1372, 319, 10, 8, 0), (1354, 293, 9, 9, 0), (1357, 311, 8, 12, 0, 0.05), (1374, 286, 9, 8, 0, 0.05), (1368, 302, 8, 10, 0, 0.06), (1387, 308, 14, 8, 80, 0.12)),
            ((1430, 287, 10, 10, 0), (1422, 272, 9, 9, 0), (1441, 276, 9, 10, 0), (1435, 262, 11, 9, 0, 0.10)),
            ((1425, 305, 10, 9, 0), (1400, 314, 10, 8, 0), (1408, 302, 10, 10, 0)),
            ((1376, 233, 11, 8, 80), (1388, 238, 9, 8, 60)),
            ((1403, 234, 11, 9, 30), (1417, 232, 11, 9, 0), (1426, 242, 10, 9, 0)))
    BL = painted_balls(A, ROWS, TIPS, rings=PLUMP, body=0.92, deep=0.34, peak=0.66, warm=0.45, gold=0.85, lit=0.45)
    BL += more_balls(A, ((1396, 296, 23, 0.04), (1382, 284, 22, 0.02), (1350, 268, 22, -0.26), (1388, 265, 23, -0.30), (1424, 270, 22, -0.24), (1374, 264, 22, -0.14), (1330, 284, 21, -0.12), (1322, 300, 20, -0.02), (1448, 296, 22, 0.08), (1352, 311, 17, 0.26), (1386, 316, 17, 0.28), (1418, 316, 18, 0.24), (1368, 284, 21, -0.42), (1408, 284, 21, -0.40)), deep=0.34, peak=0.66, warm=0.45, gold=0.85, lit=0.45, rings=PLUMP, body=0.92)
    rosettes('mound_b', BL, GREENS, ([0.02, 0.09, -0.06], (0.26, 0.10, 0.20)), high=1.12, relief=(0.10, 0.45), own=(0.15, 0.50), crease=(0.12, 0.25), melt=0.8, grow=1.12, far=0.50, shade_=0.55, seed=7)


if want('mound_a'):
    # the light green bush at the foot of the left birch trunk
    A = Aim((1542, 1180), 0.65)
    ROWS = ((1519, 1147, 23, 0.07), (1543, 1128, 21, -0.07), (1572, 1125, 22, -0.17), (1564, 1158, 25, 0.08), (1506, 1168, 19, 0.21), (1538, 1172, 20, 0.31))
    TIPS = (((1510, 1151, 12, 10, 0), (1526, 1146, 14, 11, 0, 0.04), (1521, 1124, 12, 8, 35, 0.08), (1505, 1132, 13, 8, 20, 0.12)),
            ((1545, 1145, 11, 10, 0), (1552, 1127, 11, 9, 0, 0.05), (1534, 1128, 9, 10, 0), (1538, 1109, 10, 8, 0, 0.14)),
            ((1570, 1139, 13, 10, 0), (1566, 1116, 13, 10, 0, 0.05), (1580, 1108, 11, 9, 0, 0.10)),
            ((1580, 1160, 12, 12, 0), (1566, 1160, 12, 11, 0), (1552, 1150, 11, 10, 0), (1557, 1177, 11, 9, 0, 0.06)),
            ((1498, 1164, 12, 10, 0, 0.05), (1510, 1176, 12, 9, 0)),
            ((1528, 1170, 13, 10, 0), (1543, 1182, 12, 9, 0)))
    BL = painted_balls(A, ROWS, TIPS, rings=PLUMP, body=0.95, deep=0.36, peak=0.66, warm=0.40, gold=0.65, lit=0.45)
    BL += more_balls(A, ((1520, 1137, 22, -0.26), (1550, 1134, 23, -0.32), (1580, 1133, 22, -0.32), (1546, 1150, 24, -0.10), (1590, 1148, 22, -0.04), (1592, 1170, 22, 0.14), (1568, 1184, 20, 0.33), (1500, 1156, 20, -0.08), (1530, 1144, 21, -0.38), (1562, 1142, 21, -0.42)), deep=0.36, peak=0.66, warm=0.40, gold=0.65, lit=0.45, rings=PLUMP, body=0.95)
    rosettes('mound_a', BL, GREENS, (np.mean([b.c for b in BL], 0) - [0, 0.04, 0], (0.25, 0.14, 0.21)), high=1.10, relief=(0.08, 0.40), own=(0.10, 0.42), crease=(0.10, 0.20), melt=0.85, grow=1.12, far=0.45, shade_=0.55, seed=9)


if want('bush_birch'):
    # the dark bushes behind and between the birch trunks, far out of focus: broad smooth blue-green lumps in one wide bush
    A = Aim((1590, 1070), 1.0)
    BL = []
    for x, y, r, z in ((1445, 1050, 37, 0.0), (1490, 1050, 37, 0.03), (1536, 1055, 35, 0.02), (1572, 1048, 34, -0.10), (1420, 1040, 34, -0.16), (1466, 1018, 34, -0.28), (1514, 1018, 36, -0.30), (1560, 1014, 34, -0.34),
                       (1650, 1090, 33, 0.36), (1620, 1098, 32, 0.42), (1642, 1130, 30, 0.62), (1610, 1044, 34, -0.10), (1652, 1036, 36, -0.12), (1700, 1040, 34, -0.10),
                       (1738, 1079, 38, 0.24), (1712, 1084, 28, 0.28), (1766, 1076, 32, 0.12), (1725, 1128, 34, 0.58), (1758, 1124, 32, 0.50), (1716, 1160, 28, 0.76), (1745, 1032, 34, -0.12),
                       (1592, 1072, 32, 0.12), (1602, 1094, 30, 0.26), (1682, 1066, 36, 0.10), (1690, 1094, 34, 0.32), (1694, 1122, 30, 0.50)):
        c = A.seen(x, y, z)
        BL.append(Ball(c, r / A.pixel(c)[1][0], norm(A.eye - c) * 0.75 + [-0.15, 0.55, 0], deep=0.32, peak=0.50, warm=0.16, gold=0.45, lit=0.50, rings=PLUMP, body=0.97, fine=False, aim=A))
    rosettes('bush_birch', BL, GREENS, ([0.0, 0.08, 0.0], (0.80, 0.10, 0.20)), high=1.07, relief=(0.05, 0.25), own=(0.05, 0.30), crease=(0.06, 0.14), melt=0.9, far=0.50, shade_=0.50, seed=11)


if want('bush_soft'):
    # the bush between the pine and the birch, behind the crown and far out of focus: one soft round volume with small rounded leaves that lie flat on it, light at its left edge and dark in the middle
    A = Aim((1478, 962), 1.0)
    BL = []
    for x, y, r, z in ((1451, 888, 56, 0.00), (1430, 931, 43, 0.10), (1506, 902, 52, -0.06), (1552, 916, 44, -0.02), (1482, 944, 42, 0.14), (1530, 948, 40, 0.10), (1458, 890, 54, -0.26), (1512, 900, 50, -0.30), (1478, 912, 50, -0.44), (1545, 922, 42, -0.28)):
        c = A.seen(x, y, z)
        BL.append(Ball(c, r / A.pixel(c)[1][0], norm(A.eye - c) * 0.75 + [-0.15, 0.55, 0], deep=0.30, peak=0.52, warm=0.20, gold=0.50, lit=0.45, rings=SMOOTH, body=1.0, fine=z > -0.2, aim=A))
    rosettes('bush_soft', BL, GREENS, (np.mean([b.c for b in BL], 0) - [0, 0.05, 0], (0.36, 0.20, 0.22)), mesh=(5, 6, 3), high=1.04, hang=0.10, relief=(0.03, 0.14), own=(0.04, 0.22), crease=(0.03, 0.08), melt=0.95, far=0.45, shade_=0.35, flat=0.90, point=0.12, seed=17)


if want('mound_dark'):
    # the dark bush of the background, out of focus as well: round blue-green lumps with broad leaves
    BL = []
    for n, far, y, r, turn in ((1, 0.0, 0.36, 0.25, 0.0), (5, 0.27, 0.29, 0.21, 0.4), (8, 0.43, 0.14, 0.18, 0.1)):
        for k in range(n):
            t = 2 * np.pi * (k + turn) / n
            q = 1 + 0.10 * np.sin(5.1 * k + 3 * n)                                         # no two lumps are the same
            BL.append(Ball((far * q * np.sin(t), y * q, far * q * np.cos(t)), r * (1 + 0.08 * np.cos(3.7 * k + n)), deep=0.20, peak=0.34, warm=0.10, gold=0.34, lit=0.45, rings=PLUMP, body=0.96, fine=False))
    rosettes('mound_dark', BL, GREENS, ([0.0, 0.16, 0.0], (0.36, 0.20, 0.32)), high=1.08, relief=(0.10, 0.35), own=(0.10, 0.40), crease=(0.10, 0.20), melt=0.8, far=0.35, seed=13)


# ---- the blueberry bush. The painting shows three of them, each from one side, and each has a model of its own: berry_bush at the left of the clearing, berry_bush_b to its right
# and berry_small at the foot of the pine. What the painting shows of a bush stands where it is painted: the tables hold pixels of the painting (2048 x 1270). The other sides are
# made of the same leaves, sprays and berries, turned half round. foot and size are those of the bush in layout.py, where its front (+Z) looks at the viewer (yaw 0).
from campose import Cam

BERRY_EYE = Cam(pitch=38.0, fov=22.0, ppm=192.0)
BERRY_TRIM = 0.97                                                                  # leaves are drawn this much smaller than the line around them in the painting
BERRY_SKY = np.array([-0.42, 0.88, -0.19]) / 0.993                                 # up, and half way to the sun of the scene


class Sight:
    """The painter's eye in the space of a bush that stands at a pixel of the painting and leans back by 8 degrees as in layout.py. dome: middle, half widths above it and below it."""

    def __init__(self, foot, size, dome, lean=8.0):
        c, s = np.cos(np.radians(lean)), np.sin(np.radians(lean))
        self.M, self.ground, self.size = np.array([[1, 0, 0], [0, c, s], [0, -s, c]]), BERRY_EYE.ground(*foot), size      # model to scene
        self.at = (BERRY_EYE.C - self.ground) @ self.M / size
        self.mid, self.up, self.low = (np.array(v, float) for v in dome)

    def ray(self, x, y):
        d = (BERRY_EYE.F + (x - 1024) / BERRY_EYE.s * BERRY_EYE.R - (y - 635) / BERRY_EYE.s * BERRY_EYE.U) @ self.M
        return d / np.linalg.norm(d)

    def on(self, x, y, level=1.0, floor=0.012):
        """The point of the dome behind a pixel. level: a smaller or a larger dome. Beside the dome it is the point where the line of sight comes nearest to its middle. Never below the ground."""
        d = self.ray(x, y)
        for R in (self.up, self.low):
            o, v = (self.at - self.mid) / R, d / R
            m = -(o @ v) / (v @ v)
            t = m - np.sqrt(max(level ** 2 - ((o + m * v) ** 2).sum(), 0) / (v @ v))
            if (self.at + t * d)[1] >= self.mid[1]:
                break
        return self.at + min(t, (floor - self.at[1]) / d[1]) * d

    def pixel(self, P):
        """Where the painting shows points of the bush, and how many pixels one unit of the bush is long there."""
        W = np.atleast_2d(P) * self.size @ self.M.T + self.ground
        return BERRY_EYE.project(W), BERRY_EYE.s / BERRY_EYE.depth(W) * self.size

    def half(self, P):
        return np.where(P[..., 1:2] > self.mid[1], self.up, self.low)

    def out(self, P):
        """The direction out of the dome at a point."""
        return berry_unit((P - self.mid) / self.half(P) ** 2)

    def level(self, P):
        return np.linalg.norm((P - self.mid) / self.half(P), axis=-1)


def berry_unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def berry_inside(edge, q):
    """Whether pixels q lie inside the closed line edge."""
    a, b = np.array(edge, float), np.roll(np.array(edge, float), -1, 0)
    q = np.atleast_2d(q)[:, None]
    x = a[:, 0] + (q[..., 1] - a[:, 1]) / np.where(b[:, 1] == a[:, 1], 1e-9, b[:, 1] - a[:, 1]) * (b[:, 0] - a[:, 0])
    return (((a[:, 1] > q[..., 1]) != (b[:, 1] > q[..., 1])) & (q[..., 0] < x)).sum(1) % 2 == 1


def berry_blade(n=14, belly=0.42, point=0.45, notch=0.0, dome=0.30, fold=0.12, edge=0.07, rings=(1.0, 0.82, 0.45)):
    """A plump leaf of length and width 1 along +Y with its upper side to +Z: an outline of n points, rings inside it and a middle. The rim is turned down, a soft ridge runs from the stalk to the tip.
    belly: where it is widest, point: 0 round, 1 pointed, notch: how deep the heart is cut in at the stalk. Returns points, triangles, how far along (0 stalk, 1 tip) and which ring (1 rim, 0 middle)."""
    f = 2 * np.pi * np.arange(n) / n                                                # 0 at the tip
    s = 0.5 + 0.5 * np.cos(f)
    q = np.clip((s - belly) / (1 - belly), 0, 1)
    w = np.where(s < belly, np.sqrt(np.clip(1 - ((belly - s) / belly) ** 2, 0, 1)), (1 - point) * np.sqrt(np.clip(1 - q * q, 0, 1)) + point * (1 - q ** 1.7))
    w = 0.5 * w * np.sign(np.round(np.sin(f), 6))
    g = np.abs(f - np.pi)
    y = s + notch * (1.3 * np.exp(-(g / 0.30) ** 2) - 0.7 * np.exp(-((g - 0.75) / 0.40) ** 2))
    O, V, al, rg = np.stack([w, y], 1), [], [], []
    for k in rings:
        P = [0, belly] + (O - [0, belly]) * k
        V.append(np.stack([P[:, 0], P[:, 1], dome * (1 - k ** 2.4) - fold * np.abs(P[:, 0]) - edge * (k == 1.0)], 1))
        al.append(P[:, 1])
        rg.append(np.full(n, k))
    V.append([[0, belly, dome]])
    al.append([belly])
    rg.append([0.0])
    j, m = np.arange(n), len(rings)
    T = [np.stack([i * n + j, i * n + (j + 1) % n, i * n + n + j], 1) for i in range(m - 1)] + [np.stack([i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j], 1) for i in range(m - 1)]
    T.append(np.stack([(m - 1) * n + j, (m - 1) * n + (j + 1) % n, np.full(n, m * n)], 1))
    V, T = np.concatenate(V), np.concatenate(T)
    c = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])[:, 2] < 0
    T[c] = T[c][:, ::-1]
    return V, T, np.clip(np.concatenate(al), 0, 1), np.concatenate(rg), np.zeros(len(V))


def berry_feather(lobes=4, belly=0.60, point=0.30, dome=0.36, fold=0.16, edge=0.07, inner=0.68):
    """A leaf like berry_blade, but like a feather: pairs of soft lobes along a middle rib that point to the tip. The fifth array is how much darker it is in the notches and lighter on the lobes."""
    def wide(s):
        q = np.clip((s - belly) / (1 - belly), 0, 1)
        return 0.5 * np.where(s < belly, np.sqrt(np.clip(1 - ((belly - s) / belly) ** 2, 0, 1)), (1 - point) * np.sqrt(np.clip(1 - q * q, 0, 1)) + point * (1 - q ** 1.7))
    d, side = 0.80 / lobes, []
    for off in (0.0, 0.45 * d):                                                     # the lobes of the two sides stand a little beside each other
        s, f, l = [0.05], [1.0], [0.0]
        for i in range(lobes):
            a = 0.10 + off + i * d
            s += [a, a + 0.38 * d, a + 0.78 * d]
            f += [0.70, 0.98, 1.10]
            l += [-0.10, 0.0, 0.05]
        s, f, l = np.array(s), np.array(f), np.array(l)
        k = s < 0.965
        side.append((s[k], f[k], l[k]))
    (s0, f0, l0), (s1, f1, l1) = side
    s = np.concatenate([[1.0], s0[::-1], [0.0], s1])                                # from the tip down the right side to the stalk and up the left side
    x = np.concatenate([[0.0], (wide(s0) * f0)[::-1], [0.0], -wide(s1) * f1])
    x_ = np.concatenate([[0.0], wide(s0)[::-1], [0.0], -wide(s1)])
    dl = np.concatenate([[0.04], l0[::-1], [0.0], l1])
    n = len(s)
    rim = lambda k, w: dome * (1 - k ** 2.4) - fold * np.abs(w) - edge * (k == 1.0)
    V = np.concatenate([np.stack([x, s, rim(1.0, x)], 1), np.stack([x_ * inner, belly + (s - belly) * inner, rim(inner, x_ * inner)], 1), [[0, belly, dome]]])
    j = np.arange(n)
    T = np.concatenate([np.stack([j, (j + 1) % n, n + j], 1), np.stack([(j + 1) % n, n + (j + 1) % n, n + j], 1), np.stack([n + j, n + (j + 1) % n, np.full(n, 2 * n)], 1)])
    c = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])[:, 2] < 0
    T[c] = T[c][:, ::-1]
    return V, T, np.clip(V[:, 1], 0, 1), np.concatenate([np.ones(n), np.full(n, inner), [0.0]]), np.concatenate([dl, 0.4 * dl, [0.0]])


BLADE = dict(dab=berry_blade(8, 0.46, 0.55, dome=0.34, fold=0.14, rings=(1.0, 0.55)), heart=berry_blade(16, 0.36, 0.62, 0.10), drop=berry_blade(14, 0.36, 0.55), oval=berry_blade(14, 0.46, 0.30), round=berry_blade(16, 0.50, 0.10, dome=0.24, fold=0.06), long=berry_blade(12, 0.44, 0.80, dome=0.34, fold=0.22),
             plume=berry_blade(12, 0.60, 0.30, dome=0.36, fold=0.18), leaflet=berry_blade(8, 0.55, 0.30, dome=0.36, fold=0.10, rings=(1.0, 0.60)), under=berry_blade(9, 0.46, 0.40, dome=0.26, rings=(1.0, 0.58)), small=berry_blade(8, 0.55, 0.30, dome=0.30, rings=(1.0,)), feather=berry_feather())


GRAIN = ('heart', 'drop', 'oval', 'round', 'long', 'plume', 'feather', 'dab')


class Leaves(Bunch):
    """Collects the leaves of one bush. sight: its painter's eye. what: which entry of the plan every point belongs to."""

    def __init__(self, sight):
        super().__init__()
        self.sight, self.what, self.now = sight, [], ('', 0)

    def add(self, V, N, T, uv):
        super().add(V, N, T, uv)
        self.what += [self.now] * len(V)

    def eye(self, p):
        """Right, up and towards the eye of somebody who looks at this place from outside, 30 degrees from above: on the painted side the painter, further round the one who stands there."""
        o = berry_unit([p[0] - self.sight.mid[0], 0, p[2] - self.sight.mid[2]])
        k = step(-0.25, 0.45, o[2])
        o = berry_unit(o * (1 - k) + np.array([0, 0, 1]) * k)
        E = np.array([o[0] * 0.866, 0.5, o[2] * 0.866])
        X = berry_unit(np.cross([0, 1, 0], E))
        return X, np.cross(E, X), E

    def put(self, kind, a, b, wide, face, foot, tip, hue, own=0.40, rim=0.16, slope=0.07, up=0.72, bend=0.0):
        """One leaf from its stalk a to its tip b, upper side to face. foot, tip: its light in the palette at the stalk and at the tip, hue: its place across the palette. rim: how much lighter its edge is, most towards the
        painted light at the upper left; slope: how much the light falls over it. own: how much its own shape counts for the light of the scene, the rest is the roundness of the bush, turned to BERRY_SKY by up."""
        V, T, al, rg, dl = BLADE[kind]
        l = np.linalg.norm(b - a)
        F = frame(b - a, face)
        P = V * [wide, l, wide]
        P[:, 2] -= bend * l * al ** 2
        P = P @ F.T + a
        P[:, 1] = np.maximum(P[:, 1], 0.002 + 0.02 * (1 - rg) * (P[:, 1] < 0.02))
        fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        N = np.zeros_like(P)
        for k in range(3):
            np.add.at(N, T[:, k], fn)
        own *= 0.75 if kind == 'dab' else 1.0
        N = berry_unit(own * berry_unit(N) + (1 - own) * ((1 - up) * self.sight.out(P) + up * BERRY_SKY))
        X, Y, E = self.eye((a + b) / 2)
        q = P - (a + b) / 2
        s = np.stack([q @ X, q @ Y], 1) @ [-0.62, 0.78] / (0.5 * max(wide, 0.6 * l))     # towards the painted light
        r = np.clip((rg - 0.72) / 0.28, 0, 1)
        v = foot + (tip - foot) * al + slope * np.clip(s, -1.2, 1.2) + rim * r * np.clip(0.55 + 0.55 * s, 0.10, 1.1) + dl
        if kind in GRAIN and self.sight.size > 0.9:                                                         # no leaf of the painting is one even colour
            v = v + 0.085 * noise(P.astype(F32), 46.0, 5) + 0.05 * noise(P.astype(F32), 90.0, 6)
        self.add(P, N, T, np.stack([np.full(len(P), np.clip(hue, 0.02, 0.98)), np.clip(v, 0.015, 0.985)], 1))

    def spray(self, a, b, wide, pairs, face, foot, tip, hue, arch=0.10, kind='leaflet', rng=None):
        """A feather: a middle rib from a to b with pairs of short plump leaflets that lie along it and a larger one at the tip. They lie over each other, so that it reads as one leaf with a soft jagged edge."""
        L = np.linalg.norm(b - a)
        z = berry_unit(face - berry_unit(b - a) * (face @ berry_unit(b - a)))
        c = (a + b) / 2 + arch * L * z
        at = lambda t: (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
        run = lambda t: berry_unit((1 - t) * (c - a) + t * (b - c))
        side = np.cross(berry_unit(b - a), z)
        ring = np.array([np.cos(w) * side + np.sin(w) * z for w in (0.52, 2.62, 4.71)])      # the rib
        S = np.concatenate([at(t) - 0.02 * wide * z + r * wide * ring for t, r in ((0.0, 0.07), (0.85, 0.04))])
        S[:, 1] = np.maximum(S[:, 1], 0.0)
        self.add(S, np.tile(ring, (2, 1)), np.array([f for k in range(3) for f in ([k, (k + 1) % 3, 3 + k], [(k + 1) % 3, 3 + (k + 1) % 3, 3 + k])]), np.tile([hue, max(0.03, foot - 0.10)], (6, 1)))
        for j in range(pairs):
            for s in (-1, 1):
                q = 1 + 0.10 * (rng.uniform(-1, 1) if rng is not None else 0)
                t = 0.06 + 0.66 * (j + 0.25 * (s > 0)) / max(pairs - 0.75, 1)
                an = np.radians(lerp(36, 17, t) * q)
                l = 0.5 * wide * np.interp(t, (0, 0.35, 0.75), (0.74, 0.92, 0.60)) / np.sin(an) * q
                d = np.cos(an) * run(t) + s * np.sin(an) * side
                p = at(t) - 0.14 * l * d
                v = foot + (tip - foot) * t
                self.put(kind, p, p + 1.14 * l * d - 0.08 * l * z, max(0.36 * l, 0.30 * wide), z + 0.30 * s * side, v - 0.12, v + 0.10, hue, rim=0.09, slope=0.05)
        self.put(kind, b - 0.44 * L * run(0.8), b, max(0.42 * wide, 0.20 * L), z, tip - 0.08, tip + 0.04, hue, rim=0.08, slope=0.05)

    def stalk(self, a, r=0.008, light=0.10, e=None):
        """A thin stalk from the foot of a leaf into the dark body, or to the point e, so that nothing floats."""
        if e is None:
            q = self.sight.level(a)
            if q < 0.80:
                return
            e = self.sight.mid + (a - self.sight.mid) * 0.70 / q
        F = frame(e - a, (0.2, 1, 0.1))
        w = np.array([0.5, 2.6, 4.7])
        ring = np.cos(w)[:, None] * F[:, 0] + np.sin(w)[:, None] * F[:, 2]
        V = np.concatenate([a + r * ring, [e]])
        V[:, 1] = np.maximum(V[:, 1], 0.001)
        self.add(V, np.concatenate([ring, [F[:, 2]]]), np.array([[0, 1, 3], [1, 2, 3], [2, 0, 3]]), np.tile([0.4, light], (4, 1)))


# What the painting shows, in its pixels. leaves: kind, stalk x, y, tip x, y, width, how far out on the dome (100 on it), light at the stalk, light at the tip, hue (light and hue: place in the palette, 0 to 100).
# sprays: foot x, y, tip x, y, width, pairs of leaflets, how far out, light at the foot, at the tip, hue. under: the second layer in the gaps: middle x, y, turn in degrees (0 up, 90 right), length, width, light, hue; the long ones
# are small feathers. berries: middle x, y, radius, how far out, white powder, light, blue (0 slate, 100 royal blue), its light place (right, up, 100 at the rim); behind: which of them stand at the other side too.
# flat: how many places on the dark body are tried for a small leaf that lies flat on it. blooms: small white blossoms: middle x, y, radius, how far out. stems: points x, y with the radius in pixels, how far out. edge: the painted outline; nothing of the other sides stands out of it.
BERRY = dict(
    berry_bush=dict(foot=(452, 822), size=1.1, seed=21, flat=0, drop=(3, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 21, 22, 55, 56, 57, 58, 59, 60, 61, 62), nospray=(0, 1), most=215, fills=165, least=1.0, dab=1.0, dome=((0, 0.26, 0), (0.42, 0.36, 0.42), (0.42, 0.8, 0.42)),
        leaves=[
            ('feather', 438.5, 705.8, 406.5, 689.8, 11.7, 104, 24, 96.6, 43.4), ('feather', 428.5, 713.8, 407.5, 702.8, 10.6, 101, 20.9, 92.8, 46.7),
            ('feather', 420.5, 724.8, 401.5, 712.8, 10.6, 100, 55.1, 58.7, 40.3), ('feather', 443.5, 728.8, 431.5, 702.8, 10.6, 98, 54.6, 20.2, 32.3),
            ('feather', 446.5, 737.8, 445.5, 685.8, 12.7, 105, 19.8, 82.7, 31.9), ('feather', 456.5, 738.8, 458.5, 696.8, 13.8, 101, 18.5, 62.2, 29.5),
            ('feather', 434.5, 735.8, 437.5, 715.8, 9.5, 96, 50.1, 24.7, 48.3), ('feather', 475.5, 712.8, 480.5, 679.8, 13.8, 105, 16.2, 88.1, 48),
            ('feather', 470.5, 711.8, 470.5, 687.8, 10.6, 103, 19.7, 75.9, 42.4), ('feather', 463.5, 715.8, 460.5, 695.8, 10.6, 102, 3.4, 89.7, 43.6),
            ('feather', 482.5, 716.8, 487.5, 694.8, 9.5, 101, 36.1, 68.3, 42.1), ('oval', 465.5, 712.8, 470.5, 701.8, 8, 100, 49.5, 56.6, 19.5), ('plume', 500.5, 709.8, 481.5, 714.8, 7, 101, 97, 32.2, 46.3),
            ('feather', 516.5, 729.8, 531.5, 717.8, 8.5, 102, 38.8, 69.4, 70.8), ('feather', 511.5, 741.8, 529.5, 729.8, 9.5, 102, 78.8, 76.2, 59.9), ('feather', 517.5, 748.8, 535.5, 737.8, 9.5, 101, 43, 70.6, 58.1),
            ('feather', 516.5, 759.8, 537.5, 752.8, 9, 102, 17.4, 79.4, 66.9), ('feather', 519.5, 764, 547.5, 773, 10.1, 104, 17.4, 97, 64.6), ('feather', 388.5, 741.8, 383.5, 711.8, 8, 104, 46.6, 77.4, 58.2),
            ('feather', 406.5, 734.5, 385.5, 712.8, 8.5, 102, 49.6, 65.2, 58.4), ('feather', 398.5, 744.8, 360.5, 739.8, 10.6, 104, 37.2, 62.5, 49.9),
            ('feather', 392.5, 751.8, 365.5, 746.8, 10.6, 101, 33.3, 57.6, 39.4), ('feather', 388.5, 766.8, 360.5, 755.8, 13.8, 100, 43.9, 47, 44.2), ('plume', 376.5, 770.8, 352.5, 779.8, 7, 103, 54.7, 61.6, 63.2),
            ('plume', 376.5, 781.8, 356.5, 790.8, 7, 103, 32.1, 67.6, 60.2), ('feather', 380.5, 789.8, 363.5, 797.8, 8.5, 101, 20.8, 69.8, 40.4), ('plume', 419.5, 742.8, 396.5, 749.8, 10, 103, 50.4, 86.8, 51.5),
            ('plume', 434.5, 756.8, 417.5, 737.8, 12, 103, 28.7, 45.4, 46.4), ('drop', 418.8, 757.5, 412.6, 778, 16, 109, 95, 95, 44), ('round', 458.5, 765, 459.5, 733.6, 29.5, 99, 36.2, 58.1, 45),
            ('oval', 489.5, 732.8, 475.5, 741.8, 9, 102, 76.6, 53.9, 37.2), ('heart', 443.5, 801.8, 444.5, 831.8, 23, 102, 14.9, 58.3, 17.7), ('drop', 403, 797.8, 394, 823.6, 16.5, 107, 48.7, 96.8, 21.9),
            ('oval', 381.5, 799.8, 376.5, 830.8, 18, 100, 25.6, 57.6, 41.9), ('oval', 375.5, 800.8, 365.5, 814.8, 9, 104, 65.3, 97, 41.9), ('plume', 383.5, 831.6, 357.5, 839.8, 12, 104, 67.6, 82, 41.1),
            ('plume', 397.5, 837.8, 381.5, 844.8, 9, 104, 44.8, 77.9, 66.4), ('oval', 404.5, 843.8, 400.5, 855.8, 8, 102, 40.8, 41, 66.2), ('oval', 427.5, 836.8, 411.5, 857.8, 15, 104, 50.4, 67.5, 50.9),
            ('heart', 449.5, 847.8, 437.5, 865.8, 18, 105, 53.9, 46, 50.2), ('plume', 453.5, 845.8, 428.5, 832.8, 11, 99, 57.3, 29.7, 64.1), ('oval', 423.5, 832.8, 408.5, 836.8, 7, 96, 37.5, 20.6, 66.8),
            ('oval', 418.5, 787.8, 434.5, 803.8, 14, 101, 32.1, 36.8, 32.6), ('oval', 462.5, 786.8, 443.5, 797.8, 13, 101, 44, 47.3, 39.3), ('oval', 466.5, 763.8, 465.5, 782.8, 14, 100, 33.6, 37.9, 22.4),
            ('heart', 489, 763, 479.5, 787, 22, 102, 42.4, 43, 17.4), ('oval', 499.5, 765.8, 522.5, 765.8, 14, 101, 25, 64.3, 28.2), ('oval', 509.5, 779.8, 527.5, 789.8, 13, 98, 9.3, 76, 60.3),
            ('oval', 536.5, 766.8, 540.5, 797.8, 17, 101, 35.3, 37.2, 36), ('oval', 500.5, 809.8, 519.5, 809.8, 15, 101, 22.8, 53.8, 17.4), ('oval', 516.5, 822.8, 537.5, 833.8, 15, 101, 8.5, 78.1, 43.3),
            ('oval', 476.5, 847.8, 497.5, 846.8, 11, 102, 22.7, 44.5, 39.2), ('oval', 487.5, 856.8, 477.5, 860.8, 7, 104, 35.3, 40.1, 53.2), ('long', 467.5, 850.8, 467.5, 875.8, 12, 107, 24.9, 66.8, 90.8),
            ('oval', 406.5, 860.8, 400, 865.6, 6.5, 100, 72, 86, 62), ('oval', 434.5, 721, 425.5, 705.5, 10, 97, 44.4, 16, 43.4), ('feather', 489.5, 742, 513.5, 703.5, 11, 105, 14.1, 88.4, 44.4),
            ('feather', 497.5, 745, 522, 711, 10.5, 104, 12.8, 85.5, 44.8), ('feather', 485, 737, 501.5, 703.5, 9.5, 102, 10.4, 67.9, 38.3), ('feather', 504.5, 749, 529, 722, 10, 102, 14.2, 84.8, 53.9),
            ('feather', 505, 754, 530.5, 739, 10, 100, 1, 59.7, 51), ('feather', 501, 759.5, 527, 748.5, 10, 99, 2.4, 43.8, 33.1), ('feather', 482.5, 731, 493, 707, 8.5, 99, 1, 67.1, 28.9),
            ('oval', 395, 828.6, 379, 834.6, 8, 103, 21.8, 57.9, 57.9)],
        sprays=[
            (407.5, 740.8, 392.5, 722.8, 12, 4, 95, 51.6, 4.8, 47.2), (382.5, 776.8, 361.5, 766.8, 14, 4, 97, 60.2, 49.3, 55.4)],
        under=[
            (417.7, 714.6, -44, 23.9, 15.5, 39.3, 60.6), (442.7, 711.6, -46, 30.2, 13.6, 60.1, 56.3), (456.4, 710.4, 14, 23.1, 11.7, 30, 50), (464.7, 713.9, -10, 30.4, 14, 51.5, 61.2),
            (479.9, 709.8, 33, 29.2, 13, 66.1, 53), (411.1, 724.2, -55, 26.3, 12, 42.2, 39.4), (419.7, 716.1, -38, 32.3, 14.3, 42.1, 53.8), (436.2, 710.3, -44, 25.3, 11.2, 5.6, 40.2),
            (451.3, 713.3, 19, 25.9, 12.8, 52.9, 49.8), (460.3, 709.5, -40, 24.1, 11.7, 48.4, 53.2), (477.6, 714.2, 52, 30, 14.3, 23.1, 55.4), (491.6, 714.4, 50, 18.6, 13.4, 40, 56.4),
            (503.7, 719.2, 26, 28.4, 14.3, 44.3, 77.3), (393, 731.4, -22, 21.9, 14.2, 45.1, 56.6), (403.9, 731.5, 0, 30.5, 14.8, 66.6, 41.4), (408.3, 720.2, 11, 24.7, 11, 84, 30.8),
            (419, 717.2, 21, 23.2, 16.7, 45.2, 35.5), (438.2, 718.7, -8, 22.6, 16.9, 70.8, 100), (455.5, 717.9, 22, 25.7, 16.7, 30, 50), (476.3, 715.1, 29, 17.3, 12.5, 44.2, 58.6),
            (491.1, 717, -2, 26.5, 11.8, 68.5, 58.9), (508.3, 721.6, 68, 23.9, 12.1, 30, 50), (515, 726.2, 42, 26.5, 13.2, 46.3, 62.9), (518.9, 727.2, -2, 26.5, 12.6, 43.6, 55.7),
            (382.8, 741.5, -92, 23.4, 11.7, 70.8, 43), (390, 739, -49, 23, 10.6, 39.7, 28.4), (396.1, 732.9, -72, 18.8, 14.1, 43.7, 61.1), (410.4, 727.2, -71, 26.3, 11.6, 40.3, 34),
            (428.4, 732.7, -41, 30.7, 14.7, 13, 0), (451.9, 728.6, 33, 22.9, 15.9, 41.1, 56.4), (467.2, 734.1, -9, 28.1, 14.5, 14.5, 18.4), (478.9, 730.6, 49, 27.1, 12.5, 25.6, 29.5),
            (499.5, 728.3, 63, 30.6, 13.7, 30, 50), (515.2, 734.3, 72, 25.7, 12.5, 35.3, 80.3), (517.3, 740.6, 100, 31.6, 15, 77.2, 59), (378.9, 753.1, -71, 17.3, 12, 61.2, 55),
            (382.7, 746.3, -95, 31.3, 13.9, 30, 50), (386.5, 749.3, -67, 24.2, 16.7, 49.3, 61.3), (406.5, 747.4, -37, 28.2, 12.7, 31.3, 41.1), (419.9, 744.6, -20, 24.4, 15.8, 22.3, 26.8),
            (436, 743.4, 4, 28.1, 12.6, 25.3, 46.9), (454, 742.3, 8, 32.4, 14.8, 16.9, 36.9), (475.4, 747.6, 0, 21.3, 15, 23.1, 46.7), (492.5, 742.4, 70, 27.3, 13.3, 22.1, 31.5),
            (508, 741.4, 35, 19.8, 14.3, 12.6, 59.5), (521.9, 746.8, 42, 25, 16.8, 43, 58), (522.7, 751.7, 115, 22, 15.2, 28.6, 21.3), (372.7, 756.7, -68, 17.5, 11.9, 50.9, 9.7),
            (378, 760.2, -42, 16.6, 12, 21.7, 34.6), (398, 761.1, -44, 18.5, 13, 30.1, 58.7), (412.8, 756.7, -87, 24.6, 16.5, 35.2, 55.1), (427.9, 758.7, -80, 23, 15.8, 31.5, 41.5),
            (445.8, 759.3, -12, 25.2, 16.8, 28.3, 37.2), (464.2, 758.5, 83, 19.1, 13.8, 26.3, 56.1), (485.8, 759.7, 44, 22.1, 15.9, 16.2, 17.7), (498.8, 759.7, 63, 22.8, 16.3, 24.2, 27.8),
            (515.2, 759.9, 95, 19.6, 13.5, 1, 0), (520.7, 759.7, 38, 24.4, 16.9, 1, 0), (368.7, 770.7, -82, 17.4, 12.8, 30, 50), (366.4, 774.7, -79, 17.5, 12.7, 82.8, 65.7),
            (385.5, 772.9, -68, 23.4, 16.4, 22.8, 55.3), (406.5, 776.6, -97, 21, 13.5, 26.5, 42.7), (418.7, 771.1, -62, 22.6, 15.6, 11.2, 0), (435.5, 773.9, -69, 18.6, 12.7, 30, 50),
            (453, 771.1, 20, 21.3, 14.7, 15.3, 0), (472.8, 773.3, 118, 19, 13.3, 42, 33.8), (493.2, 770.2, 105, 17.2, 12.7, 30.2, 60), (511.8, 774.4, 63, 23.3, 15.4, 18, 22.5),
            (524.9, 776.8, 116, 23.8, 16.5, 38.1, 35.4), (533.8, 773.9, 105, 16.6, 12.2, 30, 50), (370.1, 789.1, -112, 17.7, 13.2, 36, 57.5), (380.4, 783.3, -163, 24.5, 16.6, 1, 0),
            (397.3, 783.4, -153, 23.3, 15.4, 40.5, 0), (408.8, 790.5, -151, 25.3, 16.6, 14.2, 29.2), (433.4, 785.1, -163, 17.4, 11.8, 20.7, 5), (443.8, 789.8, -181, 23.5, 15.7, 6.9, 0),
            (467, 784.4, 150, 19.3, 14.3, 20.1, 0), (481.1, 786.5, 177, 22.9, 16.4, 21.5, 8.2), (501.6, 785, 107, 17.1, 12.2, 3.7, 62.8), (515.7, 783.6, 89, 18.8, 12.4, 1, 39.1),
            (526.8, 784.6, 167, 18.1, 11.8, 23.9, 16.9), (377, 792.6, -158, 24.3, 16.5, 33, 62.6), (377.3, 792.7, -158, 18.4, 12.6, 36.5, 21.4), (387.4, 799.3, -127, 16.6, 12.1, 16.4, 15.3),
            (402, 800.6, -178, 23.5, 16.6, 17.4, 56.9), (418.6, 799.6, -145, 25.6, 16.5, 21.8, 33.4), (438.3, 804, -157, 18.4, 12.5, 2.9, 0), (456.4, 804.2, 138, 25.2, 16.5, 8.5, 0.4),
            (477.6, 801.6, 146, 23.7, 16.3, 15.2, 67.1), (490.4, 802.4, 128, 22.2, 14.4, 15.2, 33.6), (511.1, 798.3, 137, 23.8, 16.6, 20.3, 35.3), (519.5, 796.4, 130, 19, 14.2, 34.7, 64.6),
            (522.9, 792.2, 183, 20.1, 14.9, 26.2, 48.6), (376.5, 807.8, -159, 19, 13.9, 30, 50), (381.4, 813.2, -152, 20.6, 14.9, 30, 50), (399, 817, -125, 20.1, 14.3, 18.7, 44.7),
            (412.4, 815.3, -130, 18.2, 12.4, 20, 26.6), (428.2, 813.5, -155, 16.7, 12.6, 1, 1.8), (451, 818.2, -152, 21, 14.4, 1, 100), (468, 817.3, 183, 18.8, 13.2, 1, 59.2),
            (485.9, 819, 143, 17.7, 12.4, 10.1, 50.2), (501, 816.1, 155, 16.9, 12.5, 1, 0), (515.5, 815.4, 126, 23, 15.5, 27.7, 57.7), (522.1, 803.3, 170, 24.1, 16.4, 28.6, 46),
            (381.6, 811.3, -112, 21.9, 15.9, 52.1, 51.2), (384.3, 815.4, -119, 17.9, 11.7, 46.2, 62.6), (387.4, 826.4, -151, 20.5, 14.2, 25.2, 52.9), (400.4, 829.9, -205, 21.3, 14.1, 3.5, 29.4),
            (424.4, 832.4, -210, 19.3, 12.9, 12.9, 53.5), (438.5, 829.9, -211, 21.5, 14.9, 5.2, 41.9), (455.2, 825.6, 153, 20.6, 14.7, 12.2, 100), (477.1, 825.3, 187, 19, 13.7, 1, 36.4),
            (488.5, 826.3, 136, 17.2, 12.1, 1, 100), (497.7, 823.2, 119, 22.1, 15.3, 2.5, 52.3), (513.4, 818.3, 176, 20.1, 13.4, 13.3, 8.2), (518.6, 814.5, 176, 19.9, 14.9, 3.6, 0),
            (383.6, 824.4, -144, 22.8, 15.1, 30, 50), (387.7, 831.2, -128, 20.2, 14.3, 50.3, 67.6), (397.8, 835.2, -195, 23.4, 15.3, 2.3, 53.9), (411.5, 842.4, -206, 19.1, 14.3, 38, 62.5),
            (429.6, 837.1, -180, 22.9, 14.9, 1.5, 100), (444.9, 843.2, -192, 21.7, 14.9, 32.8, 62.5), (466.1, 844.3, 166, 25.3, 16.8, 34.2, 100), (480.4, 844.7, 187, 19.6, 13.2, 1, 53.3),
            (492.6, 826.3, 160, 18.6, 12.4, 13.3, 72.8), (503.8, 822.7, 137, 17.2, 12.9, 30, 50), (383.4, 827.6, -163, 23.4, 15.7, 30, 50), (387.3, 834.9, -150, 17.4, 12.1, 23.9, 87.8),
            (400.5, 835.1, -181, 18.4, 11.9, 25.1, 70.6), (405.3, 847.4, -212, 23, 15.7, 29.8, 62.8), (425.5, 840.7, -178, 21.1, 14.7, 30, 50), (440.7, 845.4, -137, 19.2, 13.4, 70.9, 46.2),
            (453.3, 847.7, 196, 24, 16, 17.2, 100), (471.7, 855, 219, 17.9, 12.4, 30, 50), (485.1, 843.9, 203, 17.3, 12.1, 30, 50), (406.4, 846.7, -165, 21, 15.2, 17.9, 100), (425.2, 841, -156, 22.4, 16.2, 30, 50),
            (438.3, 840.6, -175, 23.1, 15.5, 32.9, 66.6), (445.3, 847.6, -166, 21, 14, 30, 50), (464.2, 853.1, 174, 18.6, 12.4, 1, 23.8), (473.5, 853.2, 218, 22.4, 16, 15.5, 79.7),
            (487.1, 836.2, 208, 20.4, 14.6, 1, 57.5)],
        berries=[
            (423.5, 729, 10.4, 101, 74, 51, 60, -13, 44), (471.8, 723.6, 8.2, 97, 8, 25, 5, 14, 34), (491.8, 751.5, 9.2, 101, 10, 83, 80, -24, 48), (439.2, 772.2, 15, 100, 5, 48, 60, -16, 25),
            (382, 781.8, 11.4, 102, 86, 55, 35, -4, 17), (397.4, 782.6, 9.2, 103, 5, 64, 85, -39, 12), (471.8, 805, 12.2, 101, 26, 41, 35, -23, 57), (500.6, 789.8, 8.4, 101, 5, 44, 60, -5, 31),
            (503, 824.8, 7.6, 101, 0, 37, 40, -13, 42)],
        behind=(0, 2, 3, 5, 8),
        blooms=[(457.6, 752, 5.4, 106, 100), (438.4, 756.6, 5.2, 118, 48), (390, 764.2, 6, 113, 35)],
        stems=[(((465.5, 858.75, 5.5), (464.5, 844.75, 5), (463.5, 830.75, 4.6), (456.5, 814.75, 3.2)), 88), (((464.5, 836.75, 4), (474.5, 829.75, 3.4), (484.5, 818.75, 2.8), (490.5, 808.75, 2.2)), 90)],
        edge=[
            (408.5, 688.75), (420.5, 691.75), (433.5, 698.75), (438.5, 704.75), (440.5, 692.75), (445.5, 684.75), (451.5, 693.75), (453.5, 700.75), (460.5, 695.75), (470.5, 687.75), (476.5, 681.75), (480.5, 678.75),
            (483.5, 690.75), (487.5, 694.75), (496.5, 705.75), (505.5, 708.75), (513.5, 704.75), (517.5, 713.75), (530.5, 716.75), (530.5, 725.75), (531.5, 729.75), (536.5, 736.75), (533.5, 741.75), (538.5, 750.75),
            (537.5, 755.75), (542.5, 761.75), (551.5, 772.75), (549.5, 786.75), (545.5, 798.75), (543.5, 809.75), (540.5, 822.75), (538.5, 836.75), (524.5, 839.75), (512.5, 842.75), (498.5, 848.75), (495.5, 854.75),
            (487.5, 863.75), (478.5, 863.75), (474.5, 874.75), (466.5, 876.75), (460.5, 868.75), (455.5, 860.75), (440.5, 867.75), (430.5, 862.75), (424.5, 859.75), (412.5, 860.75), (403.5, 857.75), (393.5, 850.75),
            (380.5, 848.75), (356.5, 843.75), (359.5, 830.75), (363.5, 815.75), (360.5, 800.75), (355.5, 791.75), (351.5, 780.75), (355.5, 769.75), (360.5, 755.75), (359.5, 738.75), (370.5, 735.75), (379.5, 728.75),
            (378.5, 711.75), (388.5, 711.75), (399.5, 717.75), (401.5, 711.75), (406.5, 705.75), (406.5, 697.75), (404.5, 689.75)]),
    berry_bush_b=dict(foot=(643, 890), size=0.92, seed=34, flat=300, drop=(1, 2, 3, 4, 5, 7, 8, 9, 12, 13, 14, 15, 17, 18, 19, 20, 21, 24, 44, 45), nospray=(0, 1, 2, 3), most=205, fills=165, least=1.0, dab=1.0, dome=((-0.03, 0.26, 0), (0.42, 0.36, 0.42), (0.42, 0.8, 0.42)),
        leaves=[
            ('feather', 617.2, 816.2, 617.2, 787.2, 15.9, 102, 33.6, 65.6, 57.4), ('feather', 611.2, 807.2, 605.2, 789.2, 8.5, 104, 43.1, 73.7, 78.1),
            ('feather', 611.2, 820.2, 602.2, 798.2, 10.6, 101, 44.5, 45.5, 64.6), ('feather', 620.2, 807.2, 630.2, 792.2, 8.5, 104, 19.7, 80.7, 65), ('plume', 622.2, 816.2, 627.2, 800.2, 9, 99, 39.6, 25.4, 64.3),
            ('plume', 629.2, 819.2, 637.2, 791.2, 7.5, 101, 30.8, 80.6, 65.2), ('feather', 647.2, 829.2, 649.2, 785.2, 14.8, 104, 32.2, 51.5, 33.2),
            ('feather', 645.2, 807.2, 642.2, 787.2, 8.5, 105, 54.3, 66.8, 60.7), ('feather', 652.2, 807.2, 659.2, 790.2, 8.5, 104, 9, 94.5, 62), ('feather', 642.2, 831.2, 639.2, 803.2, 10.6, 99, 38.7, 26.3, 31.8),
            ('plume', 678.8, 816, 682.9, 777, 17.5, 103, 17.5, 59.5, 68.7), ('plume', 674.5, 800, 685, 769, 12, 102, 92, 97, 60), ('plume', 688, 803, 691.1, 772.5, 7, 103, 30, 22, 72),
            ('oval', 685.2, 813.2, 696.2, 804.2, 8, 101, 24.1, 72.6, 75.8), ('plume', 671.2, 819.2, 671.2, 802.2, 10, 100, 52, 37.4, 42.6), ('plume', 676.2, 823.2, 680.2, 807.2, 10, 99, 36.3, 31.3, 27.6),
            ('oval', 680.2, 824.2, 710.2, 822.2, 15, 103, 6.5, 88, 55.3), ('plume', 693.2, 817.2, 678.2, 822.2, 8, 102, 47.8, 74.5, 58.1), ('oval', 690.2, 833.2, 712.2, 827.2, 14, 99, 12.4, 72.7, 71.9),
            ('oval', 696.2, 839.2, 714.2, 847.2, 15, 99, 14, 97, 66.2), ('oval', 701.2, 852.2, 721.2, 856.2, 14, 101, 23.9, 86.8, 53.2), ('plume', 588.2, 827.2, 575.2, 812.2, 8, 104, 97, 26.7, 50.3),
            ('feather', 608.2, 816.2, 582.2, 826.2, 11.7, 101, 40, 39.1, 58), ('feather', 600.2, 836.2, 565.2, 832.2, 12.7, 104, 32.4, 45.9, 48.3), ('feather', 590.2, 839.2, 572.2, 841.2, 10.6, 99, 45.4, 12.2, 36),
            ('oval', 624.2, 829.2, 595.2, 839.2, 14, 102, 45, 55.5, 31.1), ('oval', 614.2, 841.2, 602.2, 864.2, 16, 103, 87.1, 44.3, 43.7), ('drop', 657.2, 826.2, 640.2, 844.2, 14, 103, 36, 88, 50),
            ('round', 663.2, 844.2, 662.2, 872.2, 28, 100, 42.3, 26.9, 30.7), ('oval', 681.2, 848.2, 700.2, 847.2, 13, 102, 31.4, 87.6, 56.3), ('oval', 575.2, 868.2, 563.2, 871.2, 10, 102, 54.7, 51.8, 35.6),
            ('oval', 610.2, 871.2, 626.2, 882.2, 14, 102, 42.5, 39.5, 41.2), ('oval', 650.2, 870.2, 637.2, 875.2, 11, 101, 65.5, 28, 26.2), ('oval', 584.2, 880.2, 565.2, 888.2, 12, 102, 23.6, 93.9, 39.1),
            ('oval', 584.2, 889.2, 567.2, 898.2, 11, 101, 53.7, 45.9, 41), ('heart', 602.2, 877.2, 589.2, 900.2, 19, 104, 44.1, 97, 32), ('oval', 636.2, 884.2, 635.2, 905.2, 16, 102, 21.8, 60.8, 59.6),
            ('oval', 680.2, 886.2, 699.2, 892.2, 14, 101, 14.8, 78.6, 20.3), ('oval', 584.2, 901.2, 571.2, 915.2, 12, 102, 52.1, 67, 51.5), ('oval', 602.2, 905.2, 583.2, 907.2, 10, 99, 22.7, 39.2, 52.6),
            ('oval', 602.2, 910.2, 585.2, 920.2, 10, 102, 41.8, 62.6, 61.5), ('heart', 640.2, 916.2, 632.2, 938.2, 15.5, 105, 66, 61, 45.1), ('oval', 663.2, 916.2, 679.2, 933.2, 12, 103, 5.3, 62.3, 57.6),
            ('plume', 580.2, 852.2, 555.2, 863.2, 9.5, 104, 36.9, 63.9, 41.9), ('oval', 690.2, 865.2, 704.2, 863.2, 10, 99, 15, 66.7, 38.6), ('oval', 693.2, 873.2, 714.2, 878.2, 10, 100, 10.3, 70, 66.5),
            ('oval', 612.2, 890.2, 618.2, 904.2, 11, 94, 13.7, 43.9, 41.4), ('oval', 622.2, 911.2, 610.2, 920.2, 10, 105, 17.5, 97, 94.5), ('oval', 613.2, 915.2, 601.2, 928.2, 11, 106, 91.1, 48.8, 70.5)],
        sprays=[
            (668.2, 837.2, 664.2, 813.2, 12, 4, 95, 8.2, 48.1, 0), (604.2, 831.2, 594.2, 815.2, 13, 4, 95, 41.9, 4.6, 45.1), (633.2, 825.2, 631.2, 803.2, 12, 4, 95, 42.4, 7.1, 58.6),
            (694.2, 851.2, 712.2, 839.2, 14, 4, 96, 24, 71.5, 100)],
        under=[
            (682, 783, 1, 23.2, 10.6, 84, 100), (683.7, 794.9, 22, 20.4, 10.5, 30, 50), (619.3, 800.1, -59, 26.7, 11.7, 30, 50), (644, 799.8, 21, 21, 10.4, 30, 50), (656.4, 802.3, -29, 26.7, 12.5, 30, 50),
            (680.6, 798.5, 44, 24.7, 11.4, 26, 92.8), (611.2, 811.6, -29, 27.1, 12.1, 30, 50), (618.6, 806.1, -60, 15.7, 11.7, 30, 50), (630.5, 803, -51, 25.9, 11.9, 39.7, 100),
            (646.2, 802.5, -28, 26.6, 12.1, 47.8, 100), (666, 800.2, 42, 21.6, 10.8, 62.9, 81.3), (682.2, 798.7, 29, 20.4, 10.5, 30, 50), (687.7, 808.6, 2, 24.3, 11.1, 48.4, 69.2),
            (587.3, 825.1, -104, 23.3, 11.1, 34, 19.6), (590.1, 821.5, -100, 23, 11.7, 34, 15.4), (603.2, 818.2, -42, 22.4, 14.8, 33, 58.4), (610, 818.3, -12, 29.7, 13.4, 30, 50),
            (625.2, 814.1, -47, 20.4, 13.8, 30, 50), (645.1, 812.8, 23, 31, 13.7, 30, 50), (657.6, 813.9, -16, 20.5, 9.6, 45.3, 0), (669.7, 813.9, 27, 20.8, 13.3, 31, 34.5), (686.2, 817.8, 71, 16.3, 11.6, 84, 34),
            (687, 824.9, 20, 26.6, 12.7, 30.1, 60.1), (578.6, 833.6, -111, 18.4, 12.1, 30, 50), (586.1, 827.8, -74, 18.2, 12, 22.3, 56.4), (584.7, 827.7, -29, 26.8, 12.3, 30, 50),
            (604.6, 827.8, -96, 19.5, 9.7, 36.8, 59.3), (617.7, 830.7, -36, 18.8, 12.3, 36.6, 70.1), (634.4, 826.8, -33, 29, 13.2, 38.3, 57.1), (650.4, 828.1, 51, 23.6, 11.6, 19.3, 0),
            (664.5, 828.7, 82, 20, 13.6, 24.8, 19.8), (680.6, 830.8, 22, 19.2, 12.3, 19.1, 100), (698.3, 828.1, 59, 18.2, 11.9, 30, 50), (696, 829.9, 102, 21.7, 14.6, 30, 50), (582.9, 840.7, -77, 15.9, 11.2, 30, 50),
            (583.7, 838.1, -69, 18.2, 12.8, 30, 50), (595.8, 844.6, -83, 16.1, 11.7, 32.9, 34.3), (611.4, 843.1, -47, 20.2, 13.5, 11.9, 57.8), (624.3, 842.9, -120, 23.1, 15.4, 25.9, 46.8),
            (644.4, 839.9, 26, 18.2, 12.8, 32.1, 40.4), (661.1, 844.5, 82, 19.7, 14.5, 13.8, 10.3), (675.4, 837.1, 106, 22.2, 14.7, 49.8, 17.4), (690.7, 840.5, 122, 15.8, 11.4, 13.1, 58.8),
            (701.7, 839.7, 65, 16.3, 11.1, 30, 50), (700.5, 840, 60, 17.3, 12.7, 30, 50), (582.3, 849.7, -145, 21.8, 15.1, 32.2, 11.5), (581.4, 851.7, -88, 15.5, 11.5, 30, 50),
            (582.3, 855.9, -121, 18.9, 12.2, 16.8, 0), (604.9, 854.3, -92, 18.9, 13.8, 33.6, 46.4), (619.6, 855.5, -174, 16.3, 11.1, 18.2, 0), (630.8, 855, -151, 19.4, 12.8, 30, 50),
            (646.1, 849.9, 145, 18, 12.8, 14.3, 33.3), (667, 850, 98, 21, 13.8, 11.1, 17.6), (681.3, 853.3, 133, 18.3, 13.6, 20.6, 24), (694.3, 857.4, 154, 19.3, 12.8, 28.8, 19.7),
            (705.7, 849.7, 121, 17.3, 11.1, 30, 50), (573.2, 866.3, -125, 20.4, 14.7, 22.4, 12.6), (577.3, 864.7, -110, 17.1, 12.2, 18.2, 6.6), (594.7, 866.1, -113, 21, 14.9, 17.8, 29.5),
            (608.4, 862.9, -172, 22.2, 15.6, 13.5, 25.6), (621.5, 867.8, -187, 18, 13, 14, 0), (644.1, 863.7, 150, 20.5, 14.6, 13.3, 0), (654.9, 865.7, 119, 16.2, 12.1, 14.5, 0),
            (676.8, 864.5, 131, 20.3, 13.5, 22.2, 28.2), (689.2, 864.5, 170, 18.7, 12.1, 15.8, 28.8), (697.8, 867, 170, 17.3, 12.9, 27.4, 0), (697.5, 860, 176, 22.2, 15.4, 29.1, 10.8),
            (576.8, 872.4, -128, 17.1, 12.2, 48, 44.7), (576.4, 879.9, -161, 19.5, 12.4, 56.2, 34.6), (583, 879.7, -103, 16.7, 11.8, 30, 66.1), (597.5, 882.1, -195, 19.1, 14.3, 1, 56.5),
            (621.1, 877, -167, 14.8, 11, 30, 50), (634, 880.3, -175, 22.6, 14.5, 14.4, 0), (651.8, 882.1, 127, 18.9, 12.7, 10.4, 0), (662.5, 876.6, 170, 21.7, 15, 27.5, 25.9),
            (680.7, 881.7, 116, 19.9, 12.7, 21.7, 67.4), (690.1, 875.1, 184, 20.6, 15.1, 28.6, 29.8), (701.2, 872.7, 164, 15.6, 11.2, 1, 0), (576.3, 881.8, -177, 18.8, 13.7, 1, 0),
            (575, 889.5, -182, 20.8, 14.4, 38.7, 38.3), (589.7, 895.3, -175, 17.2, 12.8, 31.8, 30.2), (610, 888.9, -121, 18.6, 13.1, 16.1, 29.3), (626.6, 894.4, -201, 20.1, 14.4, 6.5, 27.6),
            (642.5, 895.6, -174, 19.8, 13.3, 11.4, 86.2), (659.3, 890.2, 181, 21.8, 14.4, 16.8, 37.8), (674.8, 894.2, 173, 15.6, 11.2, 21.6, 59.9), (686.3, 887.4, 157, 16.2, 10.8, 30, 50),
            (686.9, 879, 124, 20.8, 13.9, 9.1, 0), (577.6, 891.1, -191, 16.1, 11.5, 30, 50), (581.2, 890.3, -154, 20.6, 13.7, 42.4, 40), (582.3, 901.5, -200, 17, 11.7, 30, 50),
            (603, 902.5, -119, 19.1, 13.4, 11.3, 33.3), (614.2, 901.3, -133, 17.4, 11.9, 12.6, 44.8), (633.7, 902.2, -178, 20.7, 14.4, 1, 100), (649.5, 905, 203, 22, 15.3, 5.6, 100),
            (668.1, 905.4, 150, 18.7, 13.8, 5.5, 70.3), (678.1, 903.4, 205, 16.8, 12, 48.3, 5.1), (686.8, 895.8, 162, 17.3, 12.2, 23.5, 0), (690.2, 885.8, 136, 17.6, 12.3, 30, 50),
            (583, 899.8, -138, 21.2, 14.7, 15.7, 56.6), (585.8, 907.2, -203, 15.1, 11.2, 28.9, 74.2), (602, 908.1, -161, 18.6, 13.4, 30, 50), (608.2, 916, -160, 18.2, 11.9, 30, 50),
            (625.4, 906.4, -155, 21.2, 14.6, 14.2, 100), (643.5, 915.7, 142, 18.1, 12.9, 26.6, 100), (654.2, 911.8, 210, 18.6, 13.4, 30, 100), (671.6, 909.2, 183, 22.9, 14.7, 15.5, 33.6),
            (677.3, 903.3, 184, 16.8, 11.2, 30, 50), (581.6, 904.6, -165, 19.5, 13.6, 20.7, 100), (587.4, 905.6, -205, 18.7, 12.4, 49.2, 56.1), (598.6, 907.4, -150, 21.1, 13.7, 30, 50),
            (607.5, 912, -199, 21.8, 15.5, 11.9, 93.8), (625.5, 906.1, -178, 19, 13, 18.4, 100), (635.2, 921, -168, 17.2, 11.5, 14.5, 100), (645.2, 913.1, 200, 18.8, 13.9, 27.4, 100),
            (661.9, 912.9, 193, 17.5, 11.2, 12.7, 96.3), (673.3, 905.8, 177, 18.9, 12.6, 27.7, 43.2), (679.7, 900.6, 184, 20.5, 14.1, 17.7, 33.7)],
        berries=[
            (618.4, 818.4, 9.3, 101, 90, 65, 85, -20, 17), (658.6, 807.8, 7.7, 101, 80, 72, 100, 2, 1), (676, 836.6, 8.9, 101, 30, 70, 75, -29, 21), (633, 855, 13.6, 101, 28, 58, 65, -29, 13),
            (582.4, 862.2, 8.6, 101, 95, 60, 88, -1, 17), (594.2, 860, 7.4, 102, 12, 58, 100, -6, 34), (588.4, 871, 8, 103, 14, 56, 100, -18, 5), (658.8, 882.6, 9.5, 102, 30, 56, 50, -17, 57),
            (681.4, 873.6, 8.5, 101, 20, 45, 80, -11, 66), (686.6, 904.6, 7.8, 101, 5, 42, 50, -4, 51)],
        behind=(1, 3, 4, 5, 8),
        blooms=[(588, 848, 5.2, 112, 48), (627.4, 841, 5.9, 118, 38), (664.8, 821, 5.2, 108, 48)],
        stems=[(((652.25, 921.25, 3), (650.25, 912.25, 4.6), (652.25, 905.25, 4.2), (650.25, 895.25, 3)), 90), (((652.25, 910.25, 4), (640.25, 909.25, 3.4), (625.25, 908.25, 2.4), (618.25, 904.25, 1.6)), 92),
               (((652.25, 910.25, 3.6), (660.25, 904.25, 3), (668.25, 898.25, 2.4), (673.25, 890.25, 1.8)), 92)],
        edge=[
            (607.25, 789.25), (616.25, 786.25), (626.25, 791.25), (631.25, 803.25), (634.25, 813.25), (638.25, 803.25), (641.25, 789.25), (647.25, 783.25), (654.25, 785.25), (658.25, 797.25), (668.25, 803.25), (673.25, 798.25), (674.25, 785.25), (682.25, 768.25),
            (689.25, 767.25), (695.25, 773.25), (695.25, 798.25), (698.25, 804.25), (700.25, 815.25), (712.25, 818.25), (714.25, 824.25), (710.25, 835.25), (718.25, 843.25), (722.25, 853.25), (718.25, 863.25),
            (720.25, 877.25), (718.25, 889.25), (711.25, 899.25), (700.25, 906.25), (694.25, 912.25), (688.25, 915.25), (682.25, 917.25), (683.25, 930.25), (678.25, 935.25), (666.25, 931.25), (656.25, 925.25), (650.25, 925.25),
            (640.25, 937.25), (631.25, 939.25), (625.25, 929.25), (608.25, 930.25), (598.25, 928.25), (586.25, 923.25), (570.25, 917.25), (568.25, 901.25), (563.25, 891.25), (561.25, 873.25), (553.25, 864.25),
            (556.25, 857.25), (568.25, 849.25), (562.25, 835.25), (566.25, 827.25), (576.25, 825.25), (573.25, 811.25), (580.25, 812.25), (590.25, 816.25), (600.25, 813.25), (600.25, 796.25)]),
    berry_small=dict(foot=(1752, 655), size=1, seed=47, flat=0, drop=(12, 13, 14, 15, 16, 17, 18), nospray=(0, 1, 2, 3), most=130, fills=90, least=0.9, dab=0.85, droop=0.5, dome=((0, 0.13, 0), (0.23, 0.23, 0.22), (0.23, 0.4, 0.22)),
        leaves=[
            ('plume', 1727.8, 608, 1706.8, 617, 8.5, 104, 33.9, 97, 72), ('plume', 1728.8, 613, 1719.8, 601, 7.5, 104, 24.2, 97, 84.7), ('oval', 1736.6, 609.5, 1736, 592.5, 11.5, 104, 74, 86, 20),
            ('plume', 1736.8, 617, 1720.8, 627, 10, 103, 56.6, 65.3, 18.7), ('oval', 1732.8, 610, 1726.8, 620, 9, 101, 26.9, 63.2, 54.3), ('oval', 1752.8, 608, 1746.8, 598, 10, 100, 46.2, 38, 39.8),
            ('plume', 1771.5, 604.5, 1785.5, 588, 10.5, 103, 4.5, 27.4, 3.3), ('oval', 1774, 599, 1757, 599, 10.5, 104, 45.6, 30, 13.4), ('round', 1779.8, 623, 1780.8, 606, 15, 101, 55.1, 24.7, 48.5),
            ('oval', 1763.8, 612, 1773.8, 605, 8, 102, 42.3, 73, 21.1), ('oval', 1759.8, 611, 1756.8, 604, 7, 103, 97, 15.3, 2.4), ('heart', 1762.8, 628, 1752.8, 642, 14, 103, 62.1, 47.8, 20.5),
            ('plume', 1725.8, 651, 1723.8, 674, 9, 103, 45.4, 30.7, 40.4), ('plume', 1715.8, 657, 1707.8, 671, 7, 103, 97, 43.6, 29), ('oval', 1752.8, 651, 1742.8, 657, 9, 101, 47.3, 55.5, 26.7),
            ('oval', 1759.8, 656, 1771.8, 658, 8, 100, 27, 41.5, 42.2), ('oval', 1746.8, 661, 1732.8, 668, 10, 100, 25.4, 26.9, 23.8), ('oval', 1757.8, 642, 1757.8, 654, 12, 99, 17.4, 35.4, 16.4),
            ('oval', 1717.8, 641, 1723.8, 647, 7, 102, 30.7, 31.2, 32.7), ('oval', 1786.8, 618, 1801.8, 623, 12, 100, 17.7, 78.1, 40.4), ('oval', 1790, 611, 1787, 598, 9.5, 105, 88, 95, 45)],
        sprays=[
            (1719.8, 631, 1693.8, 630, 12, 4, 104, 69.2, 70.2, 40.7), (1719.8, 623, 1703.8, 621, 10, 3, 102, 61.2, 34.4, 58.6), (1718.8, 641, 1691.8, 644, 13, 4, 103, 56, 62.2, 36.3),
            (1717.8, 649, 1696.8, 656, 12, 4, 102, 44.6, 42.2, 41.3)],
        under=[
            (1767.3, 600.7, 31, 9.9, 6.3, 30, 50), (1782.3, 598.7, 41, 8.9, 6.3, 1, 82.5), (1739.6, 602.3, -58, 14.3, 6.8, 30, 50), (1748.7, 603.5, 38, 10, 6.6, 30, 50), (1752.6, 605.9, -36, 16.1, 7.2, 30, 50),
            (1758.8, 602.8, -31, 8.7, 5.9, 31.2, 42.3), (1767.2, 601, 37, 9, 6.2, 30, 50), (1780.4, 598, -12, 13.8, 6.2, 48.2, 0), (1780.3, 605.2, 35, 15.8, 6.9, 29.8, 74.7), (1784.3, 605.2, -5, 11.2, 8, 84, 49.1),
            (1725.5, 609.3, -58, 12.3, 5.8, 30, 50), (1728.1, 607.7, -57, 14.5, 6.5, 37, 80.9), (1733.9, 604.7, 11, 15.1, 7.3, 30, 50), (1743.7, 605.6, -8, 12.8, 6.4, 20.3, 70.3), (1751.5, 607.4, 6, 14, 6.3, 30, 50),
            (1756.9, 604.9, -15, 11.7, 5.4, 35.4, 31.5), (1765.8, 601.3, -12, 10.8, 7.8, 49.7, 21.7), (1776.2, 605, 59, 14.4, 6.4, 12.9, 36.2), (1780.5, 603, 45, 12.7, 6, 30, 50),
            (1786.1, 607.6, 64, 13.4, 5.9, 30, 50), (1789.3, 607.5, 51, 9.4, 6.3, 30, 50), (1716.5, 615.5, -59, 12.5, 8.2, 30, 50), (1720.2, 613.1, -78, 15, 7, 30, 50), (1720.9, 611.6, -41, 11.2, 7, 30, 50),
            (1728.7, 608.6, 7, 11.9, 5.4, 32.8, 83.9), (1735.4, 611.7, -19, 16.6, 7.1, 65.8, 56.7), (1746.9, 611.5, 0, 14.4, 7, 60.4, 27.2), (1756.3, 608.8, -5, 14.7, 6.4, 41.7, 70.2),
            (1762.3, 610.2, 12, 11.7, 8.1, 17.4, 48.5), (1772.9, 609.4, 54, 16.7, 7.1, 24.5, 99.5), (1778, 607.8, 51, 11.2, 7.5, 39.6, 0), (1788.7, 608.1, 80, 14, 6.5, 22.5, 0),
            (1793.8, 609.5, 28, 11.5, 5.7, 43.1, 62), (1714.5, 618.3, -43, 12.1, 5.8, 49, 100), (1717, 617.3, -35, 13.8, 6, 29.7, 55.6), (1717.6, 617.4, -60, 13, 6, 61.3, 31.7),
            (1722.9, 616.2, -98, 16.3, 7.2, 67.4, 69.5), (1732.4, 618.7, -88, 9.8, 6.5, 30, 50), (1741.9, 615.2, -5, 14.7, 6.5, 33.6, 61.7), (1751.1, 616.9, 41, 13.3, 5.9, 30, 50),
            (1759.6, 617.4, 6, 15.4, 6.8, 30, 50), (1768.2, 616.4, 79, 12.3, 5.5, 33.8, 73.1), (1775.4, 618.6, 56, 14.1, 6.7, 15.6, 74), (1783.8, 615.1, 54, 14.7, 7, 44, 10), (1790.2, 616.4, 82, 15.1, 6.7, 54.9, 0),
            (1793.2, 620.3, 93, 10.5, 7, 30, 50), (1708.3, 625.7, -51, 10.7, 7.4, 30, 50), (1706.2, 624.9, -125, 12.5, 8.1, 40.4, 65.8), (1712.7, 625, -79, 10.6, 6.7, 67.3, 14.5),
            (1720.2, 623.3, -35, 8.9, 6.2, 39.1, 27.3), (1729.7, 621.7, -95, 10.6, 7.7, 30, 50), (1738.7, 624, -40, 9.2, 6.1, 29.4, 55.6), (1745.4, 623.9, -12, 12.1, 8.1, 38.4, 39.5),
            (1754.1, 624.9, 27, 8.8, 6.1, 54.2, 15.9), (1762.1, 624.1, 49, 11.4, 8, 45.4, 41.8), (1770, 625.4, 99, 11.7, 7.8, 2.7, 95.7), (1779.6, 622.5, 29, 15.3, 6.7, 30, 50),
            (1789.1, 621.7, 115, 16.8, 7.6, 77.5, 59.8), (1792.8, 623.3, 107, 12, 5.7, 30, 50), (1699.8, 630.2, -147, 10.7, 7, 30, 50), (1702.9, 630.9, -104, 10.6, 7.5, 30, 50),
            (1708.2, 629, -108, 10.3, 7.5, 30, 50), (1716.5, 630.6, -130, 11.1, 7.1, 35.1, 18.6), (1724.4, 630, -103, 9.7, 6.2, 51.6, 45.5), (1731.3, 631.9, -140, 11.6, 8.2, 35.4, 56.8),
            (1743, 632.3, -147, 9.2, 6.3, 26.3, 17.3), (1751, 632.1, -198, 11.8, 8.2, 21.5, 31.5), (1756.5, 631.7, 143, 9.6, 6.9, 30, 50), (1765.3, 632, 73, 12.5, 7.9, 25.7, 73.5),
            (1777, 629.4, 122, 9.1, 6.3, 30, 50), (1783.2, 632.2, 99, 9.6, 6.7, 30, 50), (1789.5, 629.5, 86, 12.2, 8.2, 47.3, 46.7), (1793.2, 628.4, 140, 8.7, 6.1, 7.6, 20.4),
            (1701.2, 634.6, -110, 10.3, 7.1, 54.3, 40.9), (1703.1, 636, -95, 11.3, 7.4, 77.1, 16.3), (1712, 636.1, -137, 10.4, 7, 54.8, 7.3), (1718.8, 638.1, -162, 8.8, 6.2, 75.3, 0),
            (1727.9, 635.5, -110, 12.9, 8.3, 26, 34.4), (1735.2, 635.4, -152, 9.7, 6.6, 30, 50), (1743.8, 636.8, -170, 10, 7, 17.7, 63.4), (1754, 638.2, 166, 8.4, 6, 30, 50), (1761.2, 636.1, 105, 9.1, 6.1, 30, 50),
            (1770.3, 637.1, 139, 10.4, 7.3, 22.4, 47.9), (1778.6, 637.8, 129, 10.7, 7, 16.4, 61.6), (1787.6, 635.9, 106, 10.3, 7.5, 30, 50), (1792.3, 635.7, 110, 10, 7.3, 1, 55.6),
            (1699, 641.7, -122, 9.5, 6.9, 30, 50), (1701.4, 643.6, -122, 11.2, 7.4, 30, 50), (1708.5, 646.2, -122, 11.7, 8.3, 22, 27.8), (1716.5, 645.4, -164, 9.6, 6.9, 39.8, 21.9),
            (1724.6, 644.1, -111, 11.1, 7.9, 51.6, 55.3), (1733.6, 644, -188, 8.4, 5.9, 49.9, 58.9), (1742.9, 646.1, -203, 12.1, 7.9, 15.1, 62.8), (1751.1, 645.5, -156, 9.5, 6.3, 8.7, 18.9),
            (1760.4, 644.9, 170, 10.4, 6.5, 19.1, 22), (1766.9, 644.7, 175, 10.5, 6.7, 28.9, 26.4), (1776, 646, 121, 10, 6.3, 15, 26.6), (1782.8, 643.4, 177, 9.5, 6.1, 20.8, 40.1),
            (1791.3, 644.9, 172, 9.9, 6.9, 12.1, 26.8), (1790.4, 641.1, 143, 11.7, 8.1, 20.8, 67.4), (1696.9, 647.5, -157, 9.3, 6.4, 42.2, 51.3), (1701.8, 651.5, -125, 10.9, 7.1, 30, 50),
            (1712.9, 649.6, -146, 10.2, 7.3, 18.3, 14), (1719.2, 649.7, -170, 9.5, 6.3, 52.4, 33.3), (1730.1, 651.3, -124, 11.8, 7.8, 48, 46), (1737.4, 651.6, -141, 10.5, 6.6, 18.8, 34.6),
            (1744.9, 652.5, -130, 10.9, 7.1, 26.4, 30.9), (1753, 651.7, 143, 12.3, 8.2, 38, 37.4), (1764.4, 649, 186, 10, 7.1, 23.7, 10.9), (1771.7, 650.2, 140, 9.3, 6.2, 28, 21.8),
            (1780.1, 650.9, 186, 9.6, 6.7, 25.5, 0), (1787.5, 650.7, 176, 9.9, 6.7, 7.3, 0), (1788.7, 646.3, 138, 11.6, 8, 19.4, 45.1), (1701.4, 653.3, -116, 11.2, 8.1, 30, 50),
            (1705.5, 653.4, -115, 9.7, 6.6, 30, 50), (1708, 657, -188, 10.4, 7.5, 16.7, 44.2), (1713.5, 657.6, -187, 10.3, 7.5, 42.5, 45.2), (1724.2, 659.2, -193, 12.2, 7.7, 30, 50),
            (1730.9, 655.9, -123, 10.3, 7, 34, 35.9), (1743, 659.8, -185, 11.2, 7.4, 16.9, 28.9), (1748.6, 660, -192, 10.4, 7.5, 28.8, 42.8), (1758.4, 658.6, 150, 9.8, 6.8, 17.4, 28.7),
            (1767, 658.4, 213, 10.1, 7.2, 34.9, 62.9), (1774.3, 656.9, 158, 10, 6.9, 27.1, 4.9), (1786.1, 655.9, 118, 12.7, 8.2, 20.2, 16.1), (1786.6, 655.4, 116, 11.1, 7.8, 3.4, 0),
            (1789.6, 651.4, 124, 10.1, 6.8, 24.4, 9.4), (1709.5, 655.7, -192, 11.1, 7.9, 30, 50), (1710.8, 660.1, -127, 10, 6.7, 30, 50), (1714.1, 662.2, -152, 11, 7.5, 30, 50),
            (1719.5, 664.9, -154, 9.9, 6.3, 30, 50), (1727.7, 665, -135, 9.4, 6.3, 12.4, 0), (1735.6, 664.3, -164, 9, 6, 59.1, 0), (1745.6, 664.3, -187, 12.7, 8.2, 28.2, 28.1),
            (1755.2, 663.5, 200, 11.8, 7.5, 26.5, 51.7), (1763.1, 666.6, 136, 10.4, 6.5, 12, 32.7), (1772.6, 664.3, 126, 9.1, 6.3, 21.1, 56.9), (1780.8, 666.7, 139, 11, 7.4, 1, 0),
            (1788, 662.2, 199, 9.3, 6.3, 5.1, 0), (1789.7, 659.1, 185, 9.7, 6.1, 1, 0), (1709.4, 657.8, -181, 10.3, 7.4, 30, 50), (1712, 658.9, -145, 9.7, 6.1, 30, 50), (1713, 664, -177, 13.7, 8.5, 36.8, 18.9),
            (1718.5, 667.5, -203, 12.5, 7.9, 6.3, 14.4), (1726.1, 668.5, -170, 11.3, 7.1, 30, 50), (1735.5, 670, -166, 9.8, 6.2, 3.3, 0), (1741.7, 671.6, -194, 9.2, 6.1, 1, 20.6),
            (1750.1, 670.5, -159, 10.1, 6.4, 20.1, 51), (1757, 669.9, 135, 8.3, 6, 9.2, 65.6), (1767.8, 673.5, 139, 8.3, 6, 1, 0), (1775.1, 667.1, 167, 12.1, 8.3, 9.3, 33), (1781.4, 668.2, 121, 10.5, 6.7, 1, 0),
            (1785.8, 664, 153, 11.2, 7.4, 1, 0), (1787.4, 658.2, 178, 10.7, 7.5, 30, 50), (1710.6, 661.4, -207, 12.3, 8.3, 36.2, 36.7), (1712, 668.3, -165, 10.4, 6.8, 20.6, 65.2),
            (1717, 670.5, -129, 11, 7.2, 20.8, 57.9), (1725.6, 667.8, -164, 9.6, 6.9, 30, 50), (1732.3, 669.4, -164, 9.3, 6, 1, 0), (1738.5, 668.9, -199, 12.9, 8.4, 8.1, 20.1),
            (1747.4, 669.8, -133, 13, 8.4, 3.9, 14.4), (1753.6, 674, 196, 10.3, 7.3, 8.3, 30.6), (1760.4, 671.6, 181, 8.8, 6.3, 1, 0), (1768.7, 672.5, 139, 11.7, 7.7, 1, 0), (1777.3, 671, 188, 10.4, 7.4, 22.4, 59.2),
            (1779.7, 665.9, 159, 10, 6.3, 1, 7.2), (1784.6, 664.2, 152, 13.5, 8.4, 1, 0)],
        berries=[
            (1745.8, 616.6, 4.8, 103, 40, 122, 50, -30, 42), (1750.6, 611.4, 4.9, 104, 25, 108, 60, -30, 42), (1757.0, 613.0, 4.8, 103, 0, 88, 60, -30, 42), (1751.4, 619.8, 5.0, 104, 20, 118, 55, -30, 42), (1758.2, 620.8, 4.8, 103, 10, 112, 50, -30, 42), (1762.2, 616.2, 4.2, 102, 0, 70, 50, -30, 42), (1721.4, 633, 5.4, 104, 95, 130, 5, -30, 42), (1735.8, 637, 7.6, 103, 62, 105, 100, -30, 42),
            (1774.2, 630.4, 6.9, 103, 95, 128, 100, -30, 42), (1787.4, 632.8, 7, 102, 0, 85, 100, -30, 42), (1779, 656, 5.6, 101, 0, 30, 0, -30, 42), (1796.6, 608, 5.4, 103, 25, 110, 3, -30, 42),
            (1766.4, 615, 4.2, 104, 25, 105, 2, -30, 42), (1779.2, 670.5, 3.4, 97, 0, 14, 8, -30, 42)],
        behind=(0, 3, 7, 9),
        blooms=[],
        stems=[],
        edge=[
            (1706.75, 609), (1718.75, 599), (1729.75, 598), (1730.75, 591), (1737.75, 589), (1743.75, 593), (1748.75, 596), (1755.75, 598), (1765.75, 593), (1775.75, 589), (1784.75, 584), (1787.75, 589),
            (1784.75, 598), (1791.75, 599), (1801.75, 605), (1802.75, 615), (1803.75, 625), (1801.75, 641), (1800.75, 653), (1797.75, 665), (1790.75, 675), (1778.75, 681), (1762.75, 684), (1748.75, 684),
            (1735.75, 681), (1722.75, 679), (1709.75, 681), (1703.75, 669), (1694.75, 657), (1689.75, 646), (1690.75, 629), (1700.75, 619)]),
)


# The loose bushes under the oaks, made of the same small leaves, without berries: bush_foot at the right foot of the front oak, bush_buds the small one with yellow buds behind it.
# Their leaves were found and measured on the painting by dabfit.py. most, fills: how many leaves of each layer, dab: how large, droop: how much they hang (light sides up when negative)
LOOSE = dict(
    bush_foot=dict(foot=(305, 602), size=0.52, seed=67, fit=True, flat=400, most=30, fills=36, least=0.4, dab=1.6, fall=16, dome=((0, 0.26, 0), (0.42, 0.42, 0.42), (0.42, 0.8, 0.42)), leaves=[], sprays=[], under=[], berries=[], behind=(), blooms=[], stems=[],
        edge=[(262, 556), (274, 551), (286, 551), (291, 543), (299, 548), (308, 553), (320, 554), (323, 564), (331, 567), (336, 575), (341, 585), (345, 597), (343, 611), (337, 623), (326, 629), (306, 630), (284, 624), (268, 612), (262, 590)]),
    bush_buds=dict(foot=(120, 553), size=0.40, seed=71, fit=True, flat=320, most=38, fills=50, least=0.4, dab=0.85, fall=14, dome=((0, 0.26, 0), (0.42, 0.40, 0.42), (0.42, 0.8, 0.42)), leaves=[], sprays=[], under=[], berries=[], behind=(), blooms=[], stems=[],
        edge=[(89, 552), (91, 538), (98, 533), (102, 520), (108, 511), (115, 512), (119, 521), (128, 527), (136, 529), (143, 538), (149, 550), (148, 562), (138, 569), (120, 572), (102, 570), (91, 563)]),
)
# end loose
BERRY.update(LOOSE)
DABS = json.load(open('bush_dabs.json')) if os.path.exists('bush_dabs.json') else {}


# across: 0 the cool green of the shaded side, 0.55 yellow green, 1 golden yellow. down: 0 the dark between the leaves to 1 the pale edge of a leaf in the light
BERRY_LEAF = palette([(0.00, '070803', '0a0903', '0e0903'), (0.12, '142104', '1b1e03', '261d03'), (0.25, '293a05', '323903', '423702'), (0.40, '475d08', '545c05', '695902'), (0.55, '627d14', '737a0c', '907406'), (0.70, '82a01c', '989b12', 'bd9308'), (0.85, 'b4d42c', 'd0cf22', 'eec814'),
                      (0.94, 'd8e666', 'ece650', 'f8dc3c'), (1.00, 'f0f4b8', 'f9f2b4', 'fbeaa0')], seed=9, streak=0.01)
# the right bush has paler, creamier lights
BERRY_PALE = palette([(0.00, '070904', '0a0a04', '0e0904'), (0.12, '14210a', '1b1e09', '261d08'), (0.25, '293a10', '32390d', '42370a'), (0.40, '475d16', '545c12', '69590e'), (0.55, '627d22', '737a1b', '907413'), (0.70, '82a02f', '989b26', 'bd931a'), (0.85, 'b4d44c', 'd0cf43', 'eec82e'),
                      (0.93, 'd8e682', 'eae678', 'f8dd60'), (1.00, 'f0f4cc', 'f9f0ca', 'fbeac0')], seed=9, streak=0.01)
# the small bush stands further back in the shade of the pine and is a little cooler
BERRY_FINE = palette([(0.00, '070a05', '0a0a05', '0f0a05'), (0.12, '18270e', '1f2606', '2a2505'), (0.25, '2a3f1c', '363f0b', '484009'), (0.40, '43602f', '555e14', '6d5e10'), (0.55, '5d7d42', '707819', '917819'), (0.70, '7f9f5c', '949922', 'c4981c'), (0.85, 'adcc80', 'c8c83a', 'f0ce2c'), (1.00, 'e6f2cc', 'f3f3bc', 'f9ee94')], seed=9, streak=0.01)
# the bush at the foot of the front oak lies in blue green shade
BERRY_COOL = palette([(0.00, '070c0a', '0a0a05', '0f0a05'), (0.12, '122a20', '1b2607', '2a2505'), (0.25, '1f4434', '313f0b', '484009'), (0.40, '386048', '4e5e14', '6d5e10'), (0.55, '557d5c', '697819', '917819'), (0.70, '7f9f78', '909922', 'c4981c'), (0.85, 'adcc98', 'c0c83a', 'f0ce2c'), (1.00, 'e6f2cc', 'f3f3bc', 'f9ee94')], seed=9, streak=0.01)
BERRY_TONE = (0.938, -0.465, 2.625)                                               # the tone curve of the scene, backwards


def berry_unlit(C, n):
    """The paint that looks like C in the scene where a berry or a blossom faces n: the warm sun from the upper left behind the bush and the tone curve are taken out of it."""
    m = berry_unit(0.7 * n + [0, 0.3, 0])
    sun = np.clip(m @ [-0.578, 0.774, -0.256], 0, 1)[:, None]
    fall = sun * [2.70, 1.99, 1.14] * 0.84 + np.array([0.17, 0.28, 0.19]) + m[:, 1:2] * [0.38, 0.40, 0.37]
    y = srgb_to_linear(np.clip(C, 0, 1))
    return linear_to_srgb(np.clip((BERRY_TONE[0] * y + BERRY_TONE[1] * y ** 2 + BERRY_TONE[2] * y ** 4) / fall, 0.0005, 0.95))


def berry_skin(n, c, bloom, light, blue, I, seen, ring=None, look=(-0.30, 0.42)):
    """Colours of a blueberry at points with the directions n from its middle c: blue with a dark soft rim and teal below, a light place at look (right, up, as the painter sees it), on some of them white powder. It is painted as it should look
    in the scene, then the light that falls on it there is taken out of it: the sun stands behind the bush at the upper left and is warm."""
    n = berry_unit(n)
    s = np.where(np.asarray(seen), 1.0, -1.0)[:, None]                              # a berry at the other side is painted for the one who stands there
    q = np.stack([(n * s)[:, 0], n[:, 1] * 0.866 - (n * s)[:, 2] * 0.5, n[:, 1] * 0.5 + (n * s)[:, 2] * 0.866], 1)
    col = lambda *h: np.array([hexc(k) for k in h])
    mix = lambda t, k: np.stack([np.interp(t, np.arange(5) / 3, k[:, j]) for j in range(3)], 1)      # light over 1: pale berries
    b = blue[:, None]
    mid = mix(light, col('263a40', '35555f', '3f7488', '4f9cb8', 'a8c6bc')) * (1 - b) + mix(light, col('14285a', '1c4290', '2a66be', '4590e2', '94bcf2')) * b
    high = mix(light, col('40585f', '66909c', '92c4d2', 'b8e6f0', 'dcebe0')) * (1 - b) + mix(light, col('2c4c84', '5a88c8', '86baf0', 'b0dcff', 'd0e2fc')) * b
    look = np.broadcast_to(np.asarray(look, float), (len(q), 2))
    look = np.concatenate([look, np.sqrt(np.clip(1 - (look ** 2).sum(1, keepdims=True), 0.05, 1))], 1)
    t = np.interp((q * look).sum(1), (-0.20, 0.42, 0.64, 0.86, 0.99), (0, 0.24, 0.52, 0.80, 1.0))[:, None]      # 0 below at the right, 1 at the light place
    C = np.where(t < 0.8, hexc('0a2226') + (mid - hexc('0a2226')) * t / 0.8, mid + (high - mid) * (t - 0.8) / 0.2)
    if ring is not None:                                                            # the dark collar under the blossom of a large one
        g = (np.interp(q @ [0.0, 0.94, 0.34], (0.62, 0.80), (0, 1)) * ring)[:, None]
        C = C * (1 - g) + hexc('27304e') * g
    d = np.linalg.norm(q - np.where((bloom >= 0.7)[:, None], berry_unit([-0.50, 0.48, 0.72]), berry_unit(look * [1.3, 1.1, 1.0])), axis=1)      # much powder lies at the upper left
    w = (np.clip((0.46 + 0.42 * bloom - d) / 0.44, 0, 1) * np.clip(1.4 * bloom, 0, 1))[:, None]
    p = step(0.88, 1.0, blue)[:, None]                                              # the powder: white, bluish on the bluest
    C = np.clip(C * (1 - w) + (hexc('e2eef8') * (1 - p) + hexc('bcd2f6') * p) * w, 0, 1)
    return berry_unlit(C, n)


def berry_body(I, k, body=(0.78, 0.84, 0.78), at=(0, -0.03, 0)):
    """Middle, size, light and half widths of the closed dark body inside the leaves."""
    return I.mid + np.array(at) * k, 1.0, 0.09, np.array(body) * I.up


def berry_plan(name, bare=False):
    """Everything of one bush but its solid parts: the leaves, and the places of berries (middle, radius, bloom, light, blue, painted or not, light place), blossoms (middle, direction, radius, light) and stems (points, radii), in units of the model. bare: without the berries, the blossoms that hung on them lie on the leaves."""
    D, rng = BERRY[name], np.random.default_rng(BERRY[name]['seed'])
    I = Sight(D['foot'], D['size'], D['dome'])
    B, k = Leaves(I), D['dome'][1][0] / 0.42                                        # k: how large this bush is beside the first
    E = berry_unit(I.at - I.mid)                                                    # to the eye of the painter, and what is right and up for him
    X = berry_unit(np.cross([0, 1, 0], E))
    Y = np.cross(E, X)
    far = lambda P: np.linalg.norm(I.at - P, axis=-1)
    ppm = lambda p: I.pixel(p)[1][0]

    def across(d, z, w, p):
        """Width in the model of a leaf along d with its upper side to z that looks w pixels wide."""
        x = berry_unit(np.cross(berry_unit(d), z))
        return w / ppm(p) / max(np.linalg.norm(x - E * (x @ E)), 0.6)

    def seat(x0, y0, x1, y1, w, out, sink, share, roll):
        """Stalk, tip, width and upper side of a leaf that is painted from (x0, y0) to (x1, y1), w pixels wide. It looks half out of the bush and half to the painter, so that it shows its width."""
        a, b = I.on(x0, y0, out - sink), I.on(x1, y1, out + 0.02)
        v = I.ray(x1, y1)                                                           # where the dome runs along his line of sight the tip comes nearer: no leaf is longer than 1.5 times what he sees
        c = I.at + v * ((a - I.at) @ v)
        L, e, f = 1.5 * np.hypot(x1 - x0, y1 - y0) / ppm(a), np.linalg.norm(c - a), np.linalg.norm(c - b)
        if e * e + f * f > L * L > e * e:
            c = c + (b - c) * np.sqrt(L * L - e * e) / f
            b = c if c[1] > 0.012 else b
        m = (a + b) / 2
        z = berry_unit(share * E + (1 - share) * I.out(m))
        z = berry_unit(z + roll * np.cross(berry_unit(b - a), z))
        return a, b, across(b - a, z, w, m), z
    plan = []                                                                       # what, number, kind or pairs, stalk, tip, width, upper side, light at the stalk, at the tip, hue
    small = DABS.get(name, {})
    for i, (kind, x0, y0, x1, y1, w, q, l0, l1, h) in enumerate(D['leaves']):
        if i in D.get('drop', ()):
            continue
        l0, l1, h = small.get('light', {}).get('leaves', {}).get(str(i), (l0, l1, h))
        q += 4 if small and kind in ('oval', 'heart', 'drop', 'round', 'long') else 1.5 if small else 0      # the large ones lie over the small ones
        a, b, w, z = seat(x0, y0, x1, y1, w * BERRY_TRIM, q / 100, 0.08, 0.5, 0.16 * np.sin(12.9 * x0 + 7.7 * y0))
        b = b + (a - b) * (1 - BERRY_TRIM) * 0.6
        plan.append(('leaf', i, kind, a, b, w, z, l0 / 100, l1 / 100, h / 100))
    for i, (x0, y0, x1, y1, w, q, l0, l1, h) in enumerate(small.get('dabs', ())):   # the small leaves, one by one as painted
        a, b, w, z = seat(x0, y0, x1, y1, w, q / 100, 0.07, 0.45, 0.30 * np.sin(12.9 * x0 + 7.7 * y0))
        plan.append(('leaf', 300 + i, 'dab', a, b, w, z, l0 / 100, l1 / 100, h / 100))
    for i, (x0, y0, x1, y1, w, q, l0, l1, h) in enumerate(small.get('fill', ())):
        a, b, w, z = seat(x0, y0, x1, y1, w, q / 100, 0.06, 0.40, 0)
        plan.append(('under', i, 'small', a, b, w, z, l0 / 100, l1 / 100, h / 100))
    for i, (x0, y0, x1, y1, w, n, q, l0, l1, h) in enumerate(D['sprays']):
        if i in D.get('nospray', ()):
            continue
        l0, l1, h = small.get('light', {}).get('sprays', {}).get(str(i), (l0, l1, h))
        a, b, w, z = seat(x0, y0, x1, y1, w, q / 100, 0.14, 0.45, 0)
        plan.append(('spray', i, n, a, b, w, z, l0 / 100, l1 / 100, h / 100))
    for i, (x, y, turn, l, w, l0, h) in enumerate(D['under'] if not small else ()):                      # the second layer in the gaps
        o = np.array([np.sin(np.radians(turn)), -np.cos(np.radians(turn))]) * l / 2
        a, b, w, z = seat(x - o[0], y - o[1], x + o[0], y + o[1], w, 0.88, 0.06, 0.3, 0)
        plan.append(('under', i, 3 if l >= 1.75 * D['under'][i][4] else 'under' if D['under'][i][4] > 8.5 else 'small', a, b, w, z, l0 / 100, l0 / 100, h / 100))
    berries = [(p, r / ppm(p), b / 100, l / 100, h / 100, True, (u / 100, v / 100)) for x, y, r, q, b, l, h, u, v in D['berries'] for p in [I.on(x, y, q / 100)]]
    blooms = [(p, berry_unit(0.6 * E + 0.4 * I.out(p)), r / ppm(p), l / 100) for x, y, r, q, l in D['blooms'] for p in [I.on(x, y, q / 100)]]
    stems = [(np.array([I.on(x, y, q / 100 * f, 0.0) for (x, y, r), f in zip(pts, (1.0, 1.0, 0.98, 0.84))]), np.array([r / ppm(I.on(x, y, q / 100)) for x, y, r in pts])) for pts, q in D['stems']]
    # the other sides: the painted one turned half round. What the painter would see of it, or what would stand in another leaf, is left out
    turn = np.array([-1, 1, -1])

    lo = np.array(D['edge']).min(0) - 16
    near = np.full(np.ceil(np.array(D['edge']).max(0) - lo + 17).astype(int), 99.0)  # how far away the painted things are, in the pixels of the painter

    def dots(a, b, w, z, fine=1.3):
        """Points all over a leaf, fine of them on one pixel."""
        n, m = (max(3, int(np.ceil(v * ppm(a) * fine))) for v in (np.linalg.norm(b - a), w))
        t, s = (v.ravel()[:, None] for v in np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, m), indexing='ij'))
        return a + t * (b - a) + s * np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1)) ** 0.8 * w / 2 * np.cross(berry_unit(b - a), z)

    def cells(P):
        q = np.floor(I.pixel(P)[0] - lo).astype(int)
        return q, ((q >= 0) & (q < near.shape)).all(1)
    for P in [dots(a, b, w * (1 if kind.__class__ is str else 0.75), z) for what, i, kind, a, b, w, z, *_ in plan] + [dots(q[0] - Y * q[1], q[0] + Y * q[1], 2 * q[1], E) for q in berries]:
        q, ok = cells(P)
        np.minimum.at(near, tuple(q[ok].T), far(P[ok]))

    def within(P, m=2):
        """All these points lie inside the outline of the painted bush, m pixels from its edge."""
        return all(berry_inside(D['edge'], I.pixel(P)[0] + o).all() for o in ((0, -m), (-m, 0), (m, 0)))

    def unseen(P, some=0.0, m=2):
        """Nothing of these points, or not more than this share, shows to the painter: they stand behind the dark body or behind painted leaves, and nothing sticks out of the outline."""
        q, ok = cells(P)
        free = np.ones(len(P), bool)
        free[ok] = near[tuple(q[ok].T)] > far(P[ok]) - 0.012 * k
        i = np.flatnonzero(free)
        if len(i):
            free[i] = ~(I.level(P[i][:, None] + np.linspace(0.06, 1.3, 40)[:, None] * k * berry_unit(I.at - P[i])[:, None]) < 0.78).any(1)
        return free.mean() <= some and within(P, m)

    def pull(P, c, m=3):
        """How far each of these points has to come nearer to c (1: not at all) until the painter sees it inside the outline, m pixels from its edge. Only for the loose bushes: their outline is not as round as their dome."""
        P = np.atleast_2d(P)
        s = np.ones(len(P))
        if D.get('fit'):
            for f in np.linspace(1, 0.12, 45):
                q = I.pixel(c + (P - c) * s[:, None])[0]
                bad = ~np.all([berry_inside(D['edge'], q + o) for o in ((0, -m), (0, m), (-m, 0), (m, 0))], 0)
                if not bad.any():
                    break
                s[bad] = f
        return s

    def dark():
        """The closed dark body inside the leaves: points, normals, triangles, palette places. That of a loose bush is finer and pulled into the outline."""
        o = Bunch()
        mid, one, light, half = berry_body(I, k, *D.get('body', ()))
        core(o, mid, one, light, half)
        V, N, T, UV = o.V[0], o.N[0], o.T[0], o.UV[0]
        if D.get('fit'):
            for _ in range(2):
                n, e = len(V), np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1)
                e, j = np.unique(e, axis=0, return_inverse=True)
                M = berry_unit(((V - mid) / half)[e].mean(1)) * half + mid
                a, b, c = (j.ravel()[i * len(T):(i + 1) * len(T)] + n for i in range(3))
                T = np.concatenate([np.stack(q, 1) for q in ((T[:, 0], a, c), (a, T[:, 1], b), (c, b, T[:, 2]), (a, b, c))])
                V, N, UV = np.concatenate([V, M]), np.concatenate([N, berry_unit(N[e].mean(1))]), np.concatenate([UV, UV[e].mean(1)])
            V = I.mid + (V - I.mid) * pull(I.mid + (V - I.mid) * 1.28, I.mid)[:, None]      # as far as the leaves around it, so that they stay outside of it
        return V, N, T, UV
    disc = lambda c, r: c + r * np.concatenate([[[0, 0, 0]]] + [f * (np.cos(t) * X + np.sin(t) * Y)[None] for f in (0.5, 1.0) for t in np.arange(12) * np.pi / 6])
    for c, r, b, l, h, s, look in [berries[i] for i in D['behind']]:
        c = c * turn
        if unseen(disc(c, r)) and all(np.linalg.norm(c - q[0]) > 0.9 * (r + q[1]) for q in berries):
            berries.append((c, r, b, l, h, False, look))
    for c, o, r, l in list(blooms):
        c = c * turn
        if unseen(disc(c, r)) and all(np.linalg.norm(c - q[0]) > 0.05 * k for q in blooms) and any(0.6 * q[1] < np.linalg.norm(c - q[0]) < 1.6 * q[1] for q in berries):
            blooms.append((c, o * turn, r, l))
    stems += [(p * turn, r) for p, r in stems]
    painted = list(plan)

    def free(what, a, b, w, z, near=0.62):
        """Room for one more leaf: it stands neither in a leaf of its own layer nor in a berry."""
        m, s = (a + b) / 2, 0.5 * (w + np.linalg.norm(b - a))
        for p in plan:
            if (p[0] == 'under') == (what == 'under') and np.linalg.norm((p[3] + p[4]) / 2 - m) < near * 0.5 * (s + 0.5 * (p[5] + np.linalg.norm(p[4] - p[3]))):
                return False
        return what == 'under' or all(np.linalg.norm(q[0] - (a * (1 - t) + b * t)) > q[1] * 1.02 for q in berries if not q[5] for t in (0.15, 0.4, 0.7, 1.0))
    for p in painted:
        what, i, kind, a, b, w, z, l0, l1, h = p
        g = rng.uniform(-1, 1, 3)
        a, b, z = a * turn, b * turn, z * turn
        b = a + (b - a) * (1 + 0.08 * g[0]) + 0.10 * g[1] * np.cross(b - a, z)
        c = (a + b) / 2
        c = (c - I.mid) * (pull(np.stack([a, b, c]), I.mid).min() - 1)
        a, b = a + c, b + c
        if b[1] > 0.0 and unseen(dots(a, b, w, z, 0.6), 0.02) and free(what, a, b, w, z):
            plan.append((what, i + 1000, kind, a, b, w, z, np.clip(l0, 0.12, 0.70) + 0.04 * g[2], np.clip(l1, 0.16, 0.74) + 0.04 * g[2], h))
    # and where that leaves a gap, one more of the same leaves, larger where they are small ones
    wide = 1.30 if small else 1.0
    for what, n, level in (('leaf', 204 if k > 0.7 else 170, 1.0), ('under', 230 if k > 0.7 else 60, 0.88)):
        like = [p for p in painted if (p[0] == 'under') == (what == 'under')]
        for i in range(n):
            y = 1 - (i + 0.5) / n * 1.62
            t, s = i * 2.39996, np.sqrt(max(1 - y * y, 0))
            o = np.array([s * np.sin(t), y, s * np.cos(t)])
            m = I.mid + o * (I.up if y > 0 else I.low * [1, 0.40, 1]) * level
            g = rng.uniform(-1, 1, 4)
            j = min(range(len(like)), key=lambda j: abs((like[j][3][1] + like[j][4][1]) / 2 - m[1]) + 0.25 * k * rng.random())      # a leaf of about this height
            _, j, kind, a, b, w, z, l0, l1, h = like[j]
            d = np.array([0, 1.0, 0]) * step(0.20, 0.75, y) - np.array([0, 1.0, 0]) * step(0.35, -0.05, y) + 0.8 * o * [1, 0, 1] + 0.7 * g[0] * np.cross(o, [0, 1, 0])
            d = berry_unit(d - 0.6 * o * (d @ o)) * np.linalg.norm(b - a) * (1 + 0.08 * g[1]) * wide
            w = w * wide
            down = berry_unit(np.array([0, -1.0, 0]) + 0.5 * g[0] * np.cross(o, [0, 1, 0]))
            down = berry_unit(down - o * (down @ o)) * np.linalg.norm(d)
            refused = 0                                                             # how many of the tries stood out of the outline: only then the last three, right on the dark body
            for f, q in ((1.0, 1.0), (0.8, 1.0), (0.62, 1.0), (0.9, 0.93), (0.72, 0.93), (0.9, 0.88), (0.72, 0.88), (0.55, 0.88), (0.9, 0.81), (0.72, 0.80), (0.55, 0.79)):      # where the painter would see it, it lies lower and points down like a tile
                if q < 0.85 and refused < 8:
                    break
                c, v = I.mid + (m - I.mid) * q, d if q == 1.0 else down
                z = berry_unit(I.out(m) + [0, 0.35 * (q == 1.0), 0])
                c = I.mid + (c - I.mid) * pull(np.stack([c, c - v * 0.45 * f, c + v * 0.55 * f]), I.mid).min()
                a, b = c - v * 0.45 * f - 0.05 * k * q ** 8 * z, c + v * 0.55 * f
                b[1], a[1] = max(b[1], 0.012), max(a[1], 0.02)
                P = dots(a, b, w * f, z, 0.6)
                refused += not within(P)
                if unseen(P, 0.02) and free(what, a, b, w * f, z, 0.80):
                    kind = 'under' if q < 1.0 or (k < 0.7 and what == 'leaf') else kind        # a simple blade is enough there
                    plan.append((what if kind.__class__ is str else 'spray', 2000 + i, kind, a, b, w * f, z, np.clip(l0, 0.12, 0.66) + 0.05 * g[2], np.clip(l1, 0.16, 0.70) + 0.05 * g[2], h))
                    break
    # where the outline is too close to the dark body for any of them, small ones lie flat on the body, their stalks in it
    (bodyV, bodyN, bodyT, _), draw = dark(), np.random.default_rng(D['seed'] + 1)
    for i in range(D['flat']):
        A, P, Q = bodyV[bodyT[i % len(bodyT)]]
        u, v = draw.random(2)
        c = A + (P - A) * min(u, 1 - v) + (Q - A) * min(v, 1 - u)
        z = berry_unit(np.cross(P - A, Q - A))
        z = z * np.sign(z @ (c - I.mid))
        d = berry_unit(np.array([0, -1.0, 0]) + draw.uniform(-0.6, 0.6) * np.cross(z, [0, 1, 0]))
        d = berry_unit(d - z * (d @ z))
        _, _, _, _, _, _, _, l0, l1, h = like[min(range(len(like)), key=lambda j: abs((like[j][3][1] + like[j][4][1]) / 2 - c[1]) + 0.25 * k * draw.random())]
        if any(np.linalg.norm((p[3] + p[4]) / 2 - c) < 0.31 * (p[5] + np.linalg.norm(p[4] - p[3])) for p in plan):
            continue                                                                # a leaf lies over this place already
        away = D.get('fit') and z @ berry_unit(I.at - c) < -0.05                    # it lies on the far side of the closed body, which hides it from the painter
        for f, m in ((0.19 * k, 1), (0.16 * k, 1), (0.13 * k, 0)) if away else ((0.115 * k, 1), (0.090 * k, 1), (0.080 * k, 0)):
            a, b, w = c - 0.5 * f * d - 0.010 * k * z, c + 0.5 * f * d + (0.008 + 0.012 * m) * k * z, 0.62 * f
            P = dots(a, b, w, z, 0.6)
            if P[:, 1].min() > 0.0 and within(P, m) if away else unseen(P, 0.02, m):
                plan.append(('under', 3000 + i, 'under', a, b, w, z, np.clip(l0, 0.20, 0.66), np.clip(l1, 0.24, 0.70), h))
                break
    for what, i, kind, a, b, w, z, l0, l1, h in plan:
        B.now = (what, i)
        if kind.__class__ is str:
            B.put(kind, a, b, w, z, l0, l1, h, rim=0.16 if what == 'leaf' else 0.08)
        else:
            B.spray(a, b, w, kind, z, l0, l1, h, kind='leaflet' if what == 'spray' and kind > 3 else 'small', rng=rng)
        if a[1] > 0.03 * k and (i < 1000 or i < 3000 and within(a[None])):                       # a leaf that lies on the ground needs none
            B.stalk(a, 0.008 * k, 0.12 + 0.40 * step(0.8, 1.6, a[1] / I.mid[1]))
    B.now = ('stalk', 0)
    on = [next((q for q in berries if np.linalg.norm(c - q[0]) < 1.6 * q[1]), None) for c, *_ in blooms]
    if bare:
        for i, (c, o, r, l) in enumerate(blooms):                                   # down the line of sight, so that the painter sees it where it was
            v = berry_unit(c - I.at) if c[2] > 0 else -I.out(c)
            blooms[i] = (next((p for p in c + np.linspace(0, 0.3 * k, 61)[:, None] * v if I.level(p) < 1.03), c), o, r, l)
        berries, on = [], [None] * len(on)
    for q in berries:
        B.stalk(q[0], 0.008 * k, 0.26)
    for (c, o, r, l), q in zip(blooms, on):
        B.stalk(c, 0.007 * k, 0.34, None if q is None else q[0] + 0.5 * (c - q[0]))
    # the dark inside: a closed body down to the ground
    B.now = ('core', 0)
    B.add(*dark())
    B.UV[-1][:, 1] += 0.17 * step(0.0, -0.55, B.N[-1] @ E)                          # a lighter olive on the side the painter does not see, where the leaves stand less close
    B.V[-1][:, 1] = np.maximum(B.V[-1][:, 1], 0.0)
    n = 12
    j = np.arange(n)
    V = np.concatenate([np.stack([I.mid[0] + r * np.sin(j * np.pi / 6), np.full(n, y), r * np.cos(j * np.pi / 6)], 1) for y, r in ((0.0, 0.27 * k), (0.14 * k, 0.315 * k), (0.30 * k, 0.31 * k))])
    if D.get('fit'):
        c = I.mid * [1, 0, 1] + V * [0, 1, 0]
        V = c + (V - c) * pull(c + (V - c) * 1.28, c)[:, None]
    T = np.concatenate([np.concatenate([np.stack([i * n + j, i * n + (j + 1) % n, i * n + n + j], 1), np.stack([i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j], 1)]) for i in (0, 1)])
    B.add(V, berry_unit((V - I.mid) * [1, 0, 1]), T, np.tile([0.3, 0.07], (len(V), 1)))
    return dict(B=B, I=I, berries=berries, blooms=blooms, stems=stems, plan=plan)


def berry(name, bare=False):
    """Builds one of the bushes of BERRY: plump leaves and feathers in two layers around a dark inside, blueberries, small white blossoms, a forked stem. bare: the same bush after picking, without its berries (name_bare.glb)."""
    plan = berry_plan(name, bare)
    B, I, bs, fl, arms = (plan[k] for k in ('B', 'I', 'berries', 'blooms', 'stems'))
    k = BERRY[name]['dome'][1][0] / 0.42

    def berries_f(P):
        d = np.full(len(P), 9.0, F32)
        for q in bs:
            d = np.minimum(d, sphere(P, q[0], q[1]))
        return d

    def berries_p(P, N):
        i = np.argmin(np.stack([np.linalg.norm(P - q[0], axis=1) - q[1] for q in bs]), 0)
        c, bloom, light, blue, seen, look = (np.array([q[j] for q in bs])[i] for j in (0, 2, 3, 4, 5, 6))
        return berry_skin(P - c, c, bloom, light, blue, I, seen, np.array([q[1] > 0.062 * k for q in bs])[i], look)

    def flowers_f(P):
        d = np.full(len(P), 9.0, F32)
        for c, q, r, l in fl:
            A = frame(q, (0.3, 1, 0.1))
            for j in range(5):
                a = j * 2 * np.pi / 5
                d = np.minimum(d, ellipsoid(P, c + (np.cos(a) * A[:, 0] + np.sin(a) * A[:, 2]) * r * 0.46, np.array([0.56, 0.36, 0.56]) * r, A))
            d = np.minimum(d, sphere(P, c + A[:, 1] * 0.17 * r, 0.32 * r))
        return d

    def flowers_p(P, N):
        i = np.argmin(np.stack([np.linalg.norm(P - c, axis=1) / r for c, q, r, l in fl]), 0)
        c, q, r, l = (np.array([f[j] for f in fl])[i] for j in range(4))
        t = (step(0.36, 0.28, np.linalg.norm(P - c - q * 0.30 * r[:, None], axis=1) / r) * 0.75)[:, None]      # a small cream middle
        l = l[:, None]
        C = (hexc('a4bccb') * (1 - l) + hexc('fdfffb') * l) * (1 - t) + hexc('e6dfb4') * t
        return berry_unlit(C * (0.95 + 0.05 * N @ [-0.4, 0.8, 0.45])[:, None], N)      # as it should look: cool white, although the sun is warm

    def twigs_f(P):
        d = np.full(len(P), 9.0, F32)
        for pts, r in arms:
            d = smin(d, tube(P, pts, r, 0.01), 0.012)
        return d

    def twigs_p(P, N):
        t = step(0.03 * k, 0.17 * k, P[:, 1])[:, None]
        s = step(-0.05 * k, 0.05 * k, P[:, 2])[:, None]                              # red brown at the foot, darker above and at the sunny back
        return ((hexc('8e4c22') * (1 - s) + hexc('c46a2a') * s) * (1 - t) + hexc('5a461c') * t) * (1 + 0.18 * noise(P, 30.0, 2))[:, None]
    lo, hi = np.array([-0.56, -0.05, -0.56]) * k, np.array([0.56, 0.80, 0.56]) * k
    parts = [Part('flowers', flowers_f, lo, hi, 0.0052, 150 * len(fl), flowers_p, texel=1.0)] * bool(fl) + [Part('twigs', twigs_f, lo, hi, 0.008, 420, twigs_p, texel=0.6)] * bool(arms)
    if not bare and bs:
        parts = [Part('berries', berries_f, lo, hi, 0.0095 * max(k, 0.72), (210 if k > 0.7 else 138) * len(bs), berries_p, texel=1.0)] + parts

    def make():
        build(parts, hide_depth=None)
        shade(parts, union(parts), reach=0.05, n=12, steps=3)
        for p in parts:
            p.ao = 0.7 + 0.3 * p.ao
    if parts:                                                                       # the small bush has nothing solid left when it is bare
        cached(section(__file__, 'def berry_unlit(', '# end berry') + repr([[np.round(np.asarray(v, float), 5).tolist() for v in q] for w in (bs, fl, arms) for q in w]) + name + str(bare), parts, make)
    for p in parts:                                                                 # softer light on berries and blossoms: they look a little more to the sky
        if p.name != 'twigs':
            p.N = p.N * 0.7 + np.array([0, 0.3, 0], F32)
            p.N /= np.linalg.norm(p.N, axis=1, keepdims=True)
    full = name + '_bare' * bare
    nt, V = save_plant(os.path.join(out, full + '.glb'), full, B, dict(berry_bush_b=BERRY_PALE, berry_small=BERRY_FINE, bush_foot=BERRY_COOL, bush_buds=BERRY_FINE).get(name, BERRY_LEAF), parts, wood_size=512, wood_tint=(0.5, 0.5, 0.6))
    print(f'{time.time() - t0:5.1f}s', full, nt, 'triangles', len(B.arrays()[2]), 'in leaves', np.round(V.max(0) - V.min(0), 2), 'lowest', round(float(V[:, 1].min()), 3), 'with', ', '.join(p.name for p in parts))
# end berry


for bush in BERRY:
    if want(bush):
        berry(bush)
