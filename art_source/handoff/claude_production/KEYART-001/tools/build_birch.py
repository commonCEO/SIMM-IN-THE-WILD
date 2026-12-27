"""Twin birch after the painting: two slender white trunks that stand close together, each on its own narrow dark foot, forked branches, and a loose crown of separate round bunches, like small clouds.
Every bunch is a dome of round lumps: a soft body and small plump leaves all over it, bright on top, olive to dark green in the valleys and at the rim. From the rim hang twigs, soft tails of small leaves that run out to a thin point.
Bunches, twigs, branches and bark marks sit where the painting shows them (tables FRONT, TWIGS and MARKS, in painted pixels); the bunches of BEHIND close the crown and make it round from the side and from the back.
Run: python3 build_birch.py <out.glb> [seed]"""
import sys, time
from clay import *
from foliage import *

out = sys.argv[1]
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 8
t0 = time.time()
rng = np.random.default_rng(seed)


# wood
# the painting as the scene shows it: camera, place, size and lean of the tree, in the numbers of layout.json
EYE, FOOT, SIZE, LEAN, DOWN, FAR = np.array([0.68229, 11.11135, 12.91062]), np.array([3.3732, 0.0, 3.0304]), 0.8548, np.radians(19.0), np.radians(38.0), 635.0 / np.tan(np.radians(11.0))
BACK = np.array([[1, 0, 0], [0, np.cos(LEAN), np.sin(LEAN)], [0, -np.sin(LEAN), np.cos(LEAN)]])
INTO, OVER = np.array([0, -np.sin(DOWN), -np.cos(DOWN)]), np.array([0, np.cos(DOWN), -np.sin(DOWN)])


def spot(x, y, z=0.0):
    """Metres on the tree for a pixel of the painting (2048 x 1270), z in front of the middle of the trunks."""
    e, r = BACK.T @ (EYE - FOOT) / SIZE, BACK.T @ (INTO + (x - 1024) / FAR * np.array([1.0, 0, 0]) - (y - 635) / FAR * OVER)
    return e + r * (z - e[2]) / r[2]


def seen(P):
    """Pixel of the painting for points on the tree."""
    v = np.asarray(P, float) @ BACK.T * SIZE + FOOT - EYE
    return 1024 + FAR * v[:, 0] / (v @ INTO), 635 - FAR * (v @ OVER) / (v @ INTO)


def pic(X, Y, z=0.0):
    """The same for the enlarged painting in which the wood was traced: 3 pixels to one painted pixel, corner at 1390, 680."""
    return spot(1390 + X / 3, 680 + Y / 3, z)


# (points, radii), first the two trunks
A = [pic(660, 1710, 0.03), pic(667, 1560, 0.04), pic(658, 1440, 0.04), pic(624, 1270, 0.03), pic(608, 1150, 0.03), pic(594, 900, 0.02), pic(604, 740, 0.01), pic(618, 640, 0.0), pic(590, 530, 0.0), pic(556, 440, 0.0)]
C = [pic(818, 1710, 0.00), pic(823, 1570, 0.00), pic(828, 1470, 0.00), pic(849, 1310, -0.01), pic(886, 1150, -0.02), pic(908, 940, 0.0), pic(914, 760, 0.0), pic(905, 680, 0.0)]
left = [(A, [0.100, 0.100, 0.102, 0.094, 0.086, 0.066, 0.054, 0.040, 0.030, 0.018])]
right = [(C, [0.112, 0.126, 0.152, 0.127, 0.118, 0.094, 0.073, 0.056])]


def limb(tree, *pts, r=0.045, end=0.40):
    n = len(pts) - 1
    tree.append(([np.asarray(p, float) for p in pts], [0.66 * r * (1 - (1 - end) * i / n) for i in range(n + 1)]))    # 0.66: measured again in the sharp picture


limb(left, pic(570, 1060, 0.03), pic(500, 955, 0.10), pic(400, 880, 0.16), pic(306, 806, 0.20), pic(262, 768, 0.20), r=0.046, end=0.32)                 # left trunk, low left with a fork
limb(left, pic(425, 900, 0.15), pic(368, 895, 0.18), pic(312, 884, 0.20), pic(262, 868, 0.20), r=0.026)
limb(left, pic(500, 955, 0.10), pic(488, 905, 0.12), pic(484, 865, 0.12), r=0.022)
limb(left, pic(585, 830, 0.02), pic(540, 745, 0.08), pic(470, 695, 0.14), pic(420, 640, 0.16), r=0.040)
limb(left, pic(625, 1040, 0.03), pic(668, 960, 0.08), pic(716, 872, 0.12), r=0.036)
limb(left, pic(612, 700, 0.01), pic(655, 640, 0.05), pic(668, 560, 0.06), pic(650, 480, 0.05), r=0.030)
limb(left, pic(600, 560, 0.0), pic(520, 470, 0.04), pic(420, 400, 0.08), r=0.028)
limb(left, pic(605, 740, 0.0), pic(612, 625, -0.14), pic(568, 540, -0.26), pic(480, 520, -0.36), r=0.036)
limb(right, pic(870, 1080, 0.02), pic(824, 950, 0.08), pic(782, 872, 0.12), r=0.036)                                        # right trunk
limb(right, pic(945, 960, 0.02), pic(1020, 860, 0.08), pic(1085, 815, 0.12), pic(1214, 764, 0.18), pic(1268, 742, 0.18), r=0.056, end=0.32)
limb(right, pic(1060, 832, 0.11), pic(1108, 750, 0.14), pic(1150, 670, 0.16), pic(1172, 622, 0.16), r=0.032)
limb(right, pic(905, 740, 0.0), pic(862, 620, 0.04), pic(818, 510, 0.06), pic(800, 400, 0.04), r=0.054, end=0.34)
limb(right, pic(885, 660, 0.02), pic(888, 540, 0.04), pic(888, 360, 0.04), pic(870, 250, 0.03), r=0.042)
limb(right, pic(890, 500, 0.04), pic(930, 400, 0.06), pic(990, 320, 0.08), r=0.034)
limb(right, pic(925, 740, 0.0), pic(970, 620, 0.02), pic(1020, 510, 0.04), pic(1070, 400, 0.04), pic(1090, 260, 0.02), r=0.056, end=0.30)
limb(right, pic(985, 605, 0.03), pic(1050, 580, 0.04), pic(1100, 566, 0.02), pic(1150, 540, -0.05), r=0.028)
limb(right, pic(925, 740, 0.0), pic(975, 610, -0.16), pic(1040, 500, -0.32), pic(1110, 470, -0.42), r=0.044)
limb(right, pic(905, 720, 0.0), pic(880, 560, -0.20), pic(900, 380, -0.36), r=0.040)


# small roots: the foot of the trunk, its radius and the directions of the roots (90 is to the front, none into the gap between the trunks)
ROOTS = [(A[0], 0.096, (66, 134, 190, 250)), (C[0], 0.110, (-70, -10, 42, 116))]


def wood_f(P):
    """Two trees that stand close together, each on its own narrow foot. They only meet in a low dark root behind them."""
    d = None
    for tree, (at, rad_, way) in zip((left, right), ROOTS):
        e = np.full(len(P), 9.0, F32)
        for pts, rad in tree:
            e = smin(e, tube(P, pts, rad, 0.02), 0.026)
        for w in np.radians(way):
            o = np.array([np.cos(w), 0, np.sin(w)])
            f = np.array([at[0], 0, at[2]])
            e = smin(e, tube(P, [f + o * 0.60 * rad_ + [0, 0.20, 0], f + o * (rad_ - 0.020) + [0, 0.05, 0], f + o * (rad_ + 0.010) + [0, -0.10, 0]], [0.036, 0.038, 0.034], 0.01), 0.03)
        d = e if d is None else np.minimum(d, e)
    d = smin(d, tube(P, [(-0.08, -0.06, -0.03), (0.00, 0.045, -0.08), (0.06, 0.075, -0.095), (0.13, 0.045, -0.09), (0.21, -0.06, -0.06)], [0.070, 0.066, 0.060, 0.066, 0.070], 0.01), 0.05)
    return d + 0.003 * noise(P * np.array([10, 4, 10], F32), 1.0, 3)


# bark marks of the front: place in the picture, half width, half height, strength if not full; the back gets its own from noise
MARKS = [(652, 1196, 26, 11), (586, 1270, 20, 10), (612, 1342, 28, 13), (690, 1400, 18, 6, 0.5), (645, 1508, 26, 7, 0.6), (566, 1146, 14, 8), (612, 1010, 16, 5), (590, 930, 12, 5),
         (905, 1250, 40, 16), (850, 1406, 26, 11), (880, 1482, 24, 13), (800, 1530, 20, 10, 0.75), (965, 1002, 22, 12), (936, 1106, 18, 10), (926, 838, 20, 10), (872, 1056, 16, 7), (850, 1100, 12, 9), (790, 1320, 14, 9, 0.75), (748, 1480, 10, 14, 0.7), (847, 1278, 12, 10, 0.35), (900, 1340, 14, 5), (870, 900, 14, 5), (905, 720, 15, 5)]


def wood_paint(P, N):
    c = np.repeat(hexc('fad5c3')[None], len(P), 0) * (1 + 0.035 * fbm(P * np.array([6, 9, 6], F32), 2.0, 2, 5)[:, None])
    c = c * (1 - 0.10 * step(0.2, 0.7, fbm(P * np.array([5.0, 20.0, 5.0], F32), 1.0, 2, 8)))[:, None]
    X, Y = seen(P)
    X, Y = (X - 1390) * 3 + 5 * noise(P, 20.0, 41), (Y - 680) * 3 + 5 * noise(P, 20.0, 42)
    k = np.zeros(len(P))
    for mx, my, hw, hh, *dim in MARKS:
        k = np.maximum(k, (dim or [1.0])[0] * step(1.0, 0.62, np.abs((X - mx) / (1.4 * hw)) ** 2.0 + np.abs((Y - my) / (1.55 * hh)) ** 1.6))
    k = k * (N[:, 2] > -0.15) * step(0.034, 0.05, P[:, 1])
    q = P * np.array([8.0, 24.0, 8.0], F32)
    back = step(0.44, 0.54, noise(q, 1.0, 21)) * step(0.0, 0.10, P[:, 1]) * step(-0.10, -0.35, N[:, 2])
    fine = 0.36 * step(0.42, 0.55, noise(P * np.array([14.0, 46.0, 14.0], F32), 1.0, 33))
    k = np.clip(np.maximum(np.maximum(k * 0.92, back * 0.85), fine), 0, 1)[:, None]
    c = c * (1 - k) + hexc('2e1e15') * k
    X, Y = seen(P)
    gap = np.abs(X - np.interp(Y, [1150, 1170, 1190, 1210, 1240], [1632, 1634, 1637, 1637, 1636]))
    half = np.interp(Y, [1140, 1160, 1180, 1220], [4, 7, 11, 16])
    groove = step(1.0, 0.3, np.abs(X - np.interp(Y, [1205, 1240], [1603, 1607])) / np.interp(Y, [1205, 1235], [2, 6])) + step(1.0, 0.3, np.abs(X - np.interp(Y, [1200, 1230], [1667, 1683])) / np.interp(Y, [1200, 1230], [2, 7]))
    h = P[:, 1] + 0.34 * P[:, 2] + 0.03 * noise(P, 9.0, 2)                                  # height over the ground
    near = np.maximum(0.85 * step(1.0, 0.3, gap / half), 0.34 * step(3.2, 0.6, gap / half)) * step(1136, 1166, Y)      # contact shade where the trunks stand close together
    near = np.maximum(near, 0.60 * np.clip(groove, 0, 1) * step(0.28, 0.16, h))[:, None]
    c = c * (1 - near) + hexc('665b54') * near
    c = c * (1 - 0.24 * step(0.56, 0.32, h))[:, None]
    foot = 0.86 * step(0.34, 0.10, h)[:, None]                                              # grey at the ground
    c = c * (1 - foot) + hexc('5d6070') * foot
    c = c * np.interp(Y, [800, 870, 930, 970, 1120, 1190], [0.74, 0.83, 0.86, 0.93, 0.92, 1.0])[:, None]      # the branches lie in the shade of the crown
    g = (0.30 * step(0.1, -0.7, N[:, 1]))[:, None]
    return c * (1 - g) + hexc('b9a78c') * g


wood = [Part('wood', wood_f, (-0.90, -0.10, -0.62), (1.05, 2.95, 0.50), 0.0125, 5400, wood_paint, keep=lambda V: V[:, 1] > -0.07)]


def make_wood():
    build(wood, log=lambda s: print(f'{time.time() - t0:5.1f}s', s))
    shade(wood, union(wood), reach=0.20, n=16, steps=4, ground=0.0)


cached(section(__file__, '# wood', '# leaves'), wood, make_wood)

# leaves
UP = np.array([0, 1.0, 0])
MID = np.array([0.20, 2.20, -0.10])                                                        # middle of the crown
B = Bunch()


def unit(v):
    return v / max(np.linalg.norm(v), 1e-9)


def unit_rows(V):
    return V / np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-9)


def fan(n, high=0.20, belly=0.0):
    """One small plump leaf as a fan round its raised middle: along 0 (base) to 1 (tip), side -1 to 1, height, triangles. belly: how much wider it is towards its base."""
    a = 2 * np.pi * np.arange(n) / n
    al, sd = 0.5 + 0.5 * np.cos(a), np.sin(a)
    return np.append(al, 0.46), np.append(sd * (1 + belly * (0.5 - al)), 0.0), np.append(np.zeros(n), high), np.array([[n, k, (k + 1) % n] for k in range(n)])


ROUND, SMALL = fan(7), fan(6, 0.22, 0.35)


def leaf(L, p, d, m, l, w, v, soft, near=None, own=0.10, far=0.04, up=0.10, bulge=0.9):
    """One leaf from p along d, l long and w wide, its upper side towards m. v: 0 shade to 1 sun, a number or a function of the points. soft: middle of its bunch, near: middle of the small lump it sits on.
    Its light is mixed from its own side, round like a cushion (own), the ball of its lump and of its bunch, the whole crown (far) and the sky (up)."""
    al, sd, hi, T = L
    F = frame(d, m)
    P = p + np.outer(sd * w * 0.5, F[:, 0]) + np.outer(al * l, F[:, 1]) + np.outer(hi * w, F[:, 2])
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    q = T if (fn @ F[:, 2]).sum() > 0 else T[:, ::-1]
    N = F[:, 2] + bulge * np.outer(sd, F[:, 0]) + 1.7 * bulge * np.outer(al - 0.46, F[:, 1])
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    o = P - soft
    o[:, 1] = np.where(o[:, 1] < 0, 0.25 * o[:, 1], o[:, 1])                                # what hangs below its bunch is not turned to the ground
    o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)
    c = P - MID
    c /= np.maximum(np.linalg.norm(c, axis=1, keepdims=True), 1e-9)
    if near is not None:
        e = P - near
        o = 0.30 * o + 0.70 * e / np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9)
    N = own * N + (1 - own - far) * o + far * c + up * UP
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    v = v(P) if callable(v) else v
    B.add(P, N, q, np.stack([np.clip(0.06 + 0.90 * al, 0, 1), np.clip(v - 0.03 * np.abs(sd) - 0.06 * np.clip(0.4 - al, 0, 1) / 0.4, 0.02, 0.98)], 1))


def body(surface, light, normal, n=14, m=6, deep=106.0):
    """Soft body of a bunch: a dome that follows its lumps, just below the leaves, in the same light, so that no gap between the leaves shows the night. Open below."""
    D = [[0, 1.0, 0]]
    for i in range(1, m + 1):
        f = np.radians(deep * i / m)
        a = 2 * np.pi * (np.arange(n) + 0.5 * i) / n
        D += [[np.sin(f) * np.cos(q), np.cos(f), np.sin(f) * np.sin(q)] for q in a]
    T = [[0, 1 + (k + 1) % n, 1 + k] for k in range(n)]
    for i in range(m - 1):
        for k in range(n):
            p, q = 1 + i * n + k, 1 + i * n + (k + 1) % n
            T += [[p, q, p + n], [q, q + n, p + n]]
    D, T = np.array(D), np.array(T)
    fn = np.cross(D[T[:, 1]] - D[T[:, 0]], D[T[:, 2]] - D[T[:, 0]])
    T = np.where(((fn * D[T].mean(1)).sum(1) < 0)[:, None], T[:, ::-1], T)
    P = surface(D)
    B.add(P, normal(P), T, np.stack([np.full(len(P), 0.45), np.clip(light(P) - 0.03, 0.02, 0.98)], 1))


def tail(P, out, tone, low, soft, wide=0.112, s=0.070, gap=0.027, n=6):
    """One hanging twig along the points P: a soft ribbon and on it three rows of small leaves, close together, that run out to a thin point. The leaves are s long at its start and half as long at its end.
    tone: light at its start, low: at its end."""
    S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    m0 = unit(out + 0.12 * UP)

    def at(a):
        q, e, f = (np.array([np.interp(o, S, P[:, i]) for i in range(3)]) for o in (a, a + 0.02, a - 0.02))
        t = unit(e - f)
        m = unit(m0 - t * (m0 @ t))
        g = min(a / S[-1], 1.0)
        return q, t, m, np.cross(t, m), g, 1 - 0.84 * g ** 1.7

    V, N, v = [], [], []
    for k in range(n):                                                                      # the ribbon, rounded forward
        q, t, m, x, g, thin = at(S[-1] * (0.04 + 0.90 * k / (n - 1)))
        for j in (-1, 0, 1):
            V.append(q + x * j * 0.40 * wide * thin - m * (0.004 + 0.022 * abs(j) * thin))
            o = V[-1] - soft
            o[1] = max(o[1], 0.25 * o[1])
            N.append(unit(0.62 * unit(m + 0.9 * j * x) + 0.30 * unit(o) + 0.10 * UP))
            v.append(tone + (low - tone) * g - 0.07 - 0.05 * abs(j))
    T = [[3 * k + i + a_, 3 * k + i + b_, 3 * k + i + c_] for k in range(n - 1) for i in (0, 1) for a_, b_, c_ in ((0, 1, 3), (1, 4, 3))]
    V, N, T = np.array(V), np.array(N), np.array(T)
    if (np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) * N[T[:, 0]]).sum() < 0:
        T = T[:, ::-1]
    B.add(V, N, T, np.stack([np.full(len(V), 0.45), np.clip(v, 0.02, 0.98)], 1))
    row, a, k, go = [], 0.0, 0, True
    while go:
        g = min(a / max(S[-1] - 0.5 * s, 1e-6), 1.0)
        l = s * (1.0 - 0.45 * g) * (1 + 0.12 * rng.normal())
        go = a + l < S[-1]
        if not go:
            a = max(S[-1] - l, 0.0)
        q, t, m, x, _, thin = at(a)
        row = row or list(rng.permutation(3) - 1)
        j = row.pop() if go else 0
        w = l * (0.82 - 0.18 * g)
        roll, sw, z = np.radians(j * 34 + 10 * rng.normal()), np.radians(j * 13 * thin + 9 * rng.normal()), np.radians(11 + 7 * rng.normal())
        n_ = m * np.cos(roll) + x * np.sin(roll)
        d = (t * np.cos(sw) + x * np.sin(sw)) * np.cos(z) + n_ * np.sin(z)
        leaf(SMALL, q + (x * j * 0.5 * max(wide - w, 0.0) - m * 0.014 * abs(j)) * thin, d, n_, l, w, tone + (low - tone) * g - 0.05 * abs(j) + 0.03 * rng.normal(), soft, q + d * l * 0.5 - m * 0.055 * thin)
        a += gap * (1.0 - 0.36 * g) * rng.uniform(0.8, 1.2)
        k += 1


def smooth(P, n=14):
    """A soft line through the given points."""
    P = np.asarray(P, float)
    k = np.linspace(0, len(P) - 1, n)
    i = np.clip(k.astype(int), 0, len(P) - 2)
    t = (k - i)[:, None]
    Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]])
    a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)


def bunch(x, y, w, h, z, ends, tone, low=None, deep=0.85, s=0.066, L=ROUND, gap=0.050, more=4, long=0.14, turn=np.pi, full=1.10, wide=0.112, lump=0.105, grid=(13, 5)):
    """A loose round bunch like a small cloud. x, y: its top in the painting, w and h: half width and height of its dome, in painted pixels, with the leaves. z: metres in front of the trunks.
    ends: where the painted twigs end. tone: light on top of the dome, low: light at the ends of the twigs. more: twigs added behind (turn pi) or all round (turn 2 pi). lump: distance of the round lumps the dome is made of."""
    low = tone - 0.22 if low is None else low
    dark = 0.06 + 0.26 * tone                                                               # between the lumps and at the rim of the dome
    big = 0.66 * lump                                                                       # radius of a lump
    r = np.maximum([w / 198.0 - 0.42 * big - 0.014, h / 186.0 - 0.30 * big - 0.010, deep * w / 198.0 - 0.42 * big - 0.010], 0.035)
    top = spot(x, y, z) - UP * (0.42 * big + 0.014)
    mid = top - UP * r[1]
    soft = mid + UP * r[1] * 0.15
    u, a = rng.random(3000), rng.random(3000) * 2 * np.pi
    f = np.arccos(1 - u * full)                                                             # from the top to a little below the rim
    D = np.stack([np.sin(f) * np.cos(a), np.cos(f), np.sin(f) * np.sin(a)], 1)
    hub = []
    for i in np.concatenate([[D[:60, 1].argmax()], np.nonzero(D[:, 1] > 0.02)[0]]):         # the lumps, the first one on top
        if all(np.linalg.norm((D[i] - D[j]) * r) > lump * 0.92 for j in hub):
            hub.append(i)
    C = mid + D[hub] * r * (1 - 0.40 * big / np.linalg.norm(D[hub] * r, axis=1))[:, None]
    R = big * rng.uniform(0.88, 1.14, len(hub))

    def surface(D, sink=0.0):                                                               # the outermost lump in direction D
        ray, floor = unit_rows(D * r), np.linalg.norm(D * r, axis=1) - 0.020
        b = ray @ (mid - C).T
        c = b * b - ((mid - C) ** 2).sum(1) + R ** 2
        hit = np.where(c > 0, -b + np.sqrt(np.maximum(c, 0)), 0.0)
        return mid + ray * (np.maximum(hit.max(1), floor) - sink)[:, None], np.where(hit.max(1) > floor, hit.argmax(1), -1)

    def normal(P):
        e = P[:, None] - C[None]
        g = np.linalg.norm(e, axis=2)
        k = np.exp(-(g / R - (g / R).min(1, keepdims=True)) * 7.0)
        o = P - soft
        o[:, 1] = np.where(o[:, 1] < 0, 0.25 * o[:, 1], o[:, 1])
        return unit_rows(0.66 * unit_rows((e / g[:, :, None] * k[:, :, None]).sum(1)) + 0.26 * unit_rows(o) + 0.08 * UP)

    Q, j_ = surface(D)
    out_ = unit_rows(C - mid + 1e-6 * UP)

    def light(P):                                                                           # bright on top of the lumps, dark in the valleys between them and at the rim of the dome
        q = P[:, None] - C[None]
        proud = ((q * out_).sum(2) / R - 0.30 * np.maximum(np.linalg.norm(q, axis=2) / R - 1.05, 0)).max(1)
        v = tone * (0.58 + 0.42 * step(0.0, 0.75, (P[:, 1] - mid[1]) / (r[1] + 0.3 * big)))
        return dark + (v - dark) * step(0.42, 0.98, proud)
    body(lambda D: surface(D, 0.010)[0], light, normal, *grid)
    put = np.zeros((0, 3))
    for i in range(len(Q)):                                                                 # leaves all over the lumps, none closer than gap
        g = gap * (1.0 if D[i, 2] > -0.3 or turn > 4 else 1.25)
        if len(put) and ((put - Q[i]) ** 2).sum(1).min() < g * g:
            continue
        put = np.concatenate([put, Q[i:i + 1]])
        ball = C[j_[i]] if j_[i] >= 0 else mid
        n = unit(unit(Q[i] - ball) + 0.35 * unit(D[i] / r))
        t = UP * -1.0 if n[1] < 0.96 else np.array([rng.normal(), 0, rng.normal()])
        t = unit(t - n * (t @ n))
        e = np.cross(t, n)
        w_, z_, ro = np.radians(26 * rng.normal()), np.radians(rng.uniform(2, 20)), np.radians(8 * rng.normal())
        n_ = unit(n * np.cos(ro) + e * np.sin(ro))
        d = (t * np.cos(w_) + e * np.sin(w_)) * np.cos(z_) + n_ * np.sin(z_)
        l = s * (1 + 0.12 * rng.normal())
        jit = 0.012 * rng.normal()
        leaf(L, Q[i] - d * l * 0.45, d, n_, l, l * 0.90, lambda P: light(P) + jit, soft, ball)
    todo = []
    for xe, ye in ends:
        c = np.clip((xe - x) / w, -0.98, 0.98)
        sn = np.sqrt(1 - c * c)
        todo.append((np.arctan2(sn, c), spot(xe, ye, z + deep * w / 198.0 * sn * 0.85)))
    for k in range(more):                                                                   # more of them behind
        az = np.pi + turn * (k + 0.5 + 0.25 * rng.normal()) / more
        todo.append((az, mid + [(r[0] + 0.03) * np.cos(az), -0.04 - long * rng.random() ** 1.5, (r[2] + 0.03) * np.sin(az)]))
    for az, e in todo:
        o = np.array([np.cos(az), 0, np.sin(az)])
        fs = np.radians(np.linspace(rng.uniform(44, 62), 90, 6))[:, None]
        start = mid + (o * np.sin(fs) + UP * np.cos(fs)) * (r + 0.50 * big)
        start = start[start[:, 1] > e[1] + 0.05]
        if len(start) == 0:
            continue
        v = np.linspace(0, 1, 7)[1:, None]
        P = np.concatenate([start, start[-1] + (e - start[-1]) * v + 0.014 * rng.normal(size=3) * [1, 0, 1] * np.sin(np.pi * v)])
        tail(P, o, 0.86 * tone + 0.03 * rng.normal(), low + 0.03 * rng.normal(), soft, wide * (1 + 0.12 * rng.normal()))


# the bunches of the painting: top, half width, height of the dome, depth, ends of the twigs, light on top and at the ends
FRONT = [
    # right tree, from the top
    (1722, 680, 32, 46, 0.06, ((1695, 730), (1710, 746), (1730, 742), (1748, 738)), 1.00, 0.86),
    (1772, 684, 31, 54, -0.02, ((1752, 742), (1775, 752), (1792, 742), (1800, 726)), 0.48, 0.86),
    (1664, 712, 27, 44, 0.10, ((1627, 790), (1642, 772), (1652, 804), (1665, 790)), 0.85, 0.86),
    (1685, 735, 16, 32, 0.20, ((1674, 770), (1681, 788), (1692, 776)), 1.00, 0.65),
    (1706, 742, 20, 36, 0.14, ((1697, 808), (1711, 794), (1721, 786)), 0.86, 0.86),
    (1748, 733, 27, 40, 0.24, ((1727, 772), (1740, 788), (1753, 811), (1765, 786)), 1.00, 0.28),
    (1811, 733, 33, 48, 0.06, ((1784, 790), (1803, 824), (1822, 807), (1839, 800)), 0.45, 0.69),
    (1783, 775, 29, 48, -0.10, ((1762, 850), (1778, 872), (1796, 872), (1810, 850)), 0.60, 0.80),
    (1856, 818, 38, 52, 0.00, ((1828, 900), (1845, 910), (1862, 900), (1880, 894), (1890, 880)), 0.46, 0.61),
    (1808, 862, 33, 48, 0.18, ((1790, 925), (1800, 955), (1812, 972), (1822, 988), (1836, 975), (1848, 980), (1855, 960)), 0.58, 0.46),
    (1773, 953, 21, 36, 0.12, ((1757, 1030), (1765, 1070), (1776, 1062), (1788, 1034), (1793, 1008)), 0.38, 0.48),
    (1744, 958, 17, 28, -0.03, ((1734, 998), (1751, 1002)), 0.34, 0.58),
    (1724, 788, 26, 30, -0.30, ((1706, 832), (1722, 836), (1738, 832)), 0.96, 0.86),
    (1703, 840, 13, 20, -0.32, ((1698, 870), (1708, 868)), 1.00, 0.55),
    (1672, 786, 16, 30, -0.15, ((1664, 828), (1676, 832)), 0.38, 0.86),
    # left tree
    (1545, 723, 26, 42, 0.06, ((1523, 770), (1537, 774), (1553, 786)), 0.92, 0.86),
    (1582, 716, 36, 56, 0.00, ((1566, 786), (1578, 804), (1591, 818), (1606, 812), (1617, 790)), 0.50, 0.86),
    (1602, 768, 34, 44, -0.10, ((1580, 840), (1600, 846), (1624, 840)), 1.00, 0.86),
    (1496, 776, 36, 50, 0.10, ((1464, 846), (1479, 858), (1495, 870), (1507, 868), (1522, 852)), 0.94, 0.86),
    (1537, 776, 19, 38, 0.20, ((1526, 822), (1531, 846), (1543, 830)), 1.00, 0.86),
    (1559, 783, 17, 30, 0.14, ((1549, 822), (1562, 826), (1572, 818)), 1.00, 0.86),
    (1588, 803, 28, 34, 0.20, ((1566, 840), (1577, 838), (1594, 858), (1606, 854), (1617, 866)), 0.87, 0.79),
    (1640, 788, 30, 58, 0.09, ((1619, 890), (1626, 905), (1634, 930), (1648, 918), (1657, 892)), 0.42, 0.54),
    (1452, 856, 45, 52, 0.15, ((1410, 928), (1426, 972), (1433, 944), (1437, 1002), (1447, 1028), (1465, 962), (1478, 1014), (1489, 988)), 0.97, 0.77),
    (1487, 856, 20, 34, 0.22, ((1480, 900), (1494, 910)), 0.96, 0.86),
    (1519, 861, 26, 46, 0.18, ((1503, 916), (1518, 934), (1535, 950), (1544, 956)), 1.00, 0.60),
    (1553, 805, 27, 48, -0.08, ((1540, 868), (1556, 876), (1568, 880)), 0.74, 0.86),
    (1562, 848, 24, 42, -0.05, ((1545, 930), (1560, 915), (1574, 905)), 0.62, 0.86),
    (1548, 956, 20, 26, 0.08, ((1530, 988), (1550, 990), (1567, 992)), 0.50, 0.80),
    (1524, 984, 23, 34, 0.14, ((1501, 1020), (1509, 1070), (1520, 1090), (1537, 1040), (1546, 1064)), 0.62, 0.54),
    # the small one between the trunks
    (1637, 938, 35, 25, 0.09, ((1601, 988), (1609, 980), (1672, 986), (1664, 978)), 0.81, 0.53, 0.85, 0.064, ROUND, 0.050, 4, 0.10, np.pi, 0.80, 0.105, 0.100, (14, 4, 70.0)),
]
for q in FRONT:
    bunch(*q)
# bunches behind them: top in the painting, half width, height, depth, light. The first ones close the crown between the front bunches, the others make it round and full from the side and from behind
BEHIND = [
    (1745, 712, 40, 56, -0.16, 0.72, 0.60), (1700, 728, 34, 46, -0.12, 0.70, 0.60), (1800, 752, 40, 60, -0.18, 0.72, 0.60), (1828, 836, 38, 54, -0.14, 0.68, 0.59),
    (1562, 745, 36, 50, -0.14, 0.72, 0.60), (1520, 806, 38, 52, -0.10, 0.72, 0.60), (1492, 878, 40, 50, -0.06, 0.67, 0.60),
    (1735, 700, 48, 60, -0.44, 0.60, 0.44), (1790, 764, 46, 60, -0.44, 0.72, 0.60), (1665, 745, 40, 54, -0.42, 0.72, 0.60), (1850, 850, 42, 56, -0.36, 0.60, 0.60),
    (1770, 826, 42, 52, -0.42, 0.41, 0.60), (1692, 772, 34, 42, -0.38, 0.48, 0.40), (1560, 745, 46, 56, -0.42, 0.58, 0.44), (1500, 797, 40, 52, -0.36, 0.72, 0.60),
    (1536, 838, 44, 52, -0.38, 0.50, 0.40), (1640, 800, 34, 50, -0.32, 0.48, 0.38), (1800, 890, 40, 50, -0.30, 0.36, 0.60),
]
for x, y, w, h, z, tone, low in BEHIND:
    bunch(x, y, w, h, z, (), tone, low, deep=1.0, s=0.078, L=SMALL, gap=0.064, more=6, long=0.12, turn=2 * np.pi, lump=0.120, grid=(10, 5))
# single twigs of the painting: points with their depth, light at the start and at the end
TWIGS = [
    (((1796, 862, 0.22), (1774, 876, 0.22), (1754, 892, 0.20), (1738, 916, 0.17), (1722, 956, 0.14)), 0.44, 0.83),
    (((1788, 874, 0.16), (1764, 884, 0.14), (1745, 902, 0.12), (1729, 930, 0.12), (1714, 960, 0.10)), 0.82, 0.67),
    (((1612, 858, 0.10), (1604, 872, 0.12), (1602, 894, 0.12)), 0.34, 0.86),
    # the tassel between the trunks, behind the two branches
    (((1630, 962, 0.04), (1628, 990, 0.04), (1630, 1022, 0.05)), 0.38, 0.59),
    (((1637, 962, 0.04), (1637, 1000, 0.06), (1635, 1050, 0.06)), 0.40, 0.55),
    (((1645, 962, 0.04), (1646, 990, 0.04), (1642, 1022, 0.05)), 0.36, 0.42),
]
for P, tone, low in TWIGS:
    Q = smooth([spot(*q) for q in P])
    tail(Q, np.array([0, 0.2, 1.0]), tone, low, Q.mean(0) - [0, 0.06, 0.10], 0.115)


def shown(B, cell=0.014, slack=0.014):
    """For every piece the largest share of it that is seen from any side, from low and from high."""
    V, T = np.concatenate(B.V), np.concatenate(B.T)
    own = np.repeat(np.arange(len(B.T)), [len(t) for t in B.T])
    C = V[T]
    Q = np.concatenate([C.mean(1), 0.5 * (C[:, 0] + C[:, 1]), 0.5 * (C[:, 1] + C[:, 2]), 0.5 * (C[:, 2] + C[:, 0])])
    own = np.tile(own, 4)
    n = np.bincount(own)
    best = np.zeros(len(n))
    for pitch in np.radians([10, 24, 42]):
        for yaw in np.arange(16) * np.pi / 8 + pitch:
            d = np.array([np.sin(yaw) * np.cos(pitch), np.sin(pitch), np.cos(yaw) * np.cos(pitch)])
            x = unit(np.cross(UP, d))
            y = np.cross(d, x)
            i, j = ((Q @ x + 3) / cell).astype(int), ((Q @ y + 1) / cell).astype(int)
            k, z = i * 1000 + j, -(Q @ d)
            near = np.full(k.max() + 1, 9.0)
            np.minimum.at(near, k, z)
            best = np.maximum(best, np.bincount(own, z < near[k] + slack) / n)
    return best


def only(B, keep):
    C, j = Bunch(), 0
    for V, N, T, uv, k in zip(B.V, B.N, B.T, B.UV, keep):
        if k:
            C.add(V, N, T - j, uv)
        j += len(V)
    return C


part = shown(B)
ball = np.array([len(uv) > 20 for uv in B.UV])
print(len(part) - ball.sum(), 'leaves,', (part[~ball] < 0.10).sum(), 'of them hidden from every side')
B = only(B, ball | (part >= 0.10))
Vw, Nw, Tw = np.concatenate(B.V), np.concatenate(B.N), np.concatenate(B.T)
see = sky(Vw, Nw, Tw, cell=0.045, reach=0.7)
i = 0
for uv_ in B.UV:                                            # dark inside, between and under the bunches
    s_ = see[i:i + len(uv_)]
    uv_[:, 1] = np.clip(uv_[:, 1] * (0.62 + 0.42 * step(0.08, 0.60, s_)), 0.02, 0.98)
    i += len(uv_)
pal = palette([(0.0, '1e290b', '28350e', '323f10'), (0.25, '4c5610', '626a14', '787c18'), (0.50, '8c8a18', 'b0a81e', 'cabc26'), (0.72, 'baae22', 'dccb2c', 'eeda3c'), (0.88, 'dcc832', 'f2de48', 'faea64'), (1.0, 'eedc52', 'f9ec72', 'fdf49a')])
wood[0].N = unit_rows(wood[0].N + 0.45 * UP).astype(F32)                                    # the bark takes some light from the sky, so the trunks are not flat
nt, V = save_plant(out, 'birch', B, pal, wood, wood_size=1024, apart=True)                   # the scene lights the trunks from the front left
print(f'{time.time() - t0:5.1f}s', nt, 'triangles, height', round(float(V[:, 1].max()), 2), 'width', np.round(V.max(0) - V.min(0), 2))
