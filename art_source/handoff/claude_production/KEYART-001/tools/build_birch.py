"""Twin birch after the painting: two slender white trunks that stand close together, each on its own narrow dark foot, forked branches, and a loose crown of separate round clumps from which short strands hang.
The crown consists of single plump leaves. Every leaf that the painting shows is there, at its place, in its size, turned and lit as painted (birch_leaves.json, measured by birchfit.py). They lie like shingles
on the clumps of the table CLUMPS, the lightest on top. All other leaves grow round the same clumps and round those of BEHIND, wherever the painted ones hide them: they close the crown from the sides and from behind.
Branches and bark marks sit where the painting shows them, in painted pixels.
Run: python3 build_birch.py <out.glb> [seed]"""
import json, sys, time
from pathlib import Path
from clay import *
from foliage import *
from sculpt import ico

out = sys.argv[1]
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 8
t0 = time.time()
rng = np.random.default_rng(seed)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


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
A = [pic(660, 1710, 0.03), pic(667, 1560, 0.04), pic(658, 1440, 0.04), pic(624, 1270, 0.03), pic(608, 1150, 0.03), pic(594, 900, 0.02), pic(607, 760, 0.01), pic(612, 717, 0.0)]
C = [pic(818, 1710, 0.00), pic(823, 1570, 0.00), pic(828, 1470, 0.00), pic(849, 1310, -0.01), pic(886, 1150, -0.02), pic(908, 940, 0.0), pic(914, 760, 0.0), pic(905, 680, 0.0)]
left = [(A, [0.100, 0.100, 0.102, 0.094, 0.086, 0.059, 0.042, 0.030], 0.02)]
right = [(C, [0.112, 0.126, 0.152, 0.127, 0.118, 0.094, 0.073, 0.056], 0.02)]
# all branches and the bark, measured in the painting: birch_wood.json. A branch is thick at its root and runs out into a fine tip inside the leaves
WOOD = json.loads((Path(__file__).resolve().parent / 'birch_wood.json').read_text())
PX, twigs, LINES = 1 / 198.0, [], []                                                          # metres on the tree for a pixel of the painting
for tree, z, rows in WOOD['limbs']:
    q = np.array(rows, float)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))])
    pts, rad = [spot(x, y, np.interp(t / s[-1], [0, 0.5, 1], z)) for (x, y), t in zip(q[:, :2], s)], q[:, 2] * PX
    n = int((q[:, 2] >= 3.4).sum())                                                           # so many points are thick enough for the coarse grid of the trunks
    if n > 1:
        end = min(n, len(q) - 1)
        (left, right)[tree].append((pts[:end + 1], [*rad[:end], 0.6 * rad[end]], 0.006))
    k = max(n - 2, 0)                                                                         # the fine rest begins inside the thick part
    twigs.append((pts[k:], [*(rad[k:n] * np.linspace(0.70, 1.0, max(n - k, 1))[:n - k]), *rad[max(n, k):]], 0.003))
    LINES.append((np.array(pts), rad, q[:, 3:]))


# small roots: the foot of the trunk, its radius and the directions of the roots (90 is to the front, none into the gap between the trunks)
ROOTS = [(A[0], 0.096, (66, 134, 190, 250)), (C[0], 0.110, (-70, -10, 42, 116))]


def near_tube(P, pts, rad, k, reach=0.14):
    """A branch, measured only where it is close: far away the answer is just far."""
    lo, hi = np.min(pts, 0) - reach, np.max(pts, 0) + reach
    m = np.flatnonzero(((P > lo) & (P < hi)).all(1))
    d = np.full(len(P), 1.0, F32)
    if len(m):
        d[m] = tube(P[m], pts, rad, k)
    return d


def wood_f(P):
    """Two trees that stand close together, each on its own narrow foot. They only meet in a low dark root behind them."""
    d = None
    for tree, (at, rad_, way) in zip((left, right), ROOTS):
        e = np.full(len(P), 9.0, F32)
        for pts, rad, k in tree:
            e = smin(e, tube(P, pts, rad, k) if k > 0.01 else near_tube(P, pts, rad, k), 0.026 if k > 0.01 else 0.018)
        for w in np.radians(way):
            o = np.array([np.cos(w), 0, np.sin(w)])
            f = np.array([at[0], 0, at[2]])
            e = smin(e, tube(P, [f + o * 0.60 * rad_ + [0, 0.20, 0], f + o * (rad_ - 0.020) + [0, 0.05, 0], f + o * (rad_ + 0.010) + [0, -0.10, 0]], [0.036, 0.038, 0.034], 0.01), 0.03)
        d = e if d is None else np.minimum(d, e)
    d = smin(d, tube(P, [(-0.08, -0.06, -0.03), (0.00, 0.045, -0.08), (0.06, 0.075, -0.095), (0.13, 0.045, -0.09), (0.21, -0.06, -0.06)], [0.070, 0.066, 0.060, 0.066, 0.070], 0.01), 0.05)
    return d + 0.003 * noise(P * np.array([10, 4, 10], F32), 1.0, 3)


def twig_f(P):
    """The fine ends of the branches."""
    d = np.full(len(P), 1.0, F32)
    for pts, rad, k in twigs:
        d = smin(d, near_tube(P, pts, rad, k), 0.004)
    return d


def bark(P, X, Y):
    """The bark of the trunk a point belongs to, as painted, and how surely the point belongs to a trunk and not to a branch."""
    side = []
    for a in WOOD['axis']:
        a = np.array(a)[::-1]
        side.append(np.abs(X - np.interp(Y, a[:, 1], a[:, 0])) / np.interp(Y, a[:, 1], a[:, 2]))
    t = (side[1] < side[0]).astype(int)
    G = np.array([[[int(r[i:i + 2], 16) for i in range(0, len(r), 2)] for r in b] for b in WOOD['bark']], float).reshape(2, len(WOOD['bark'][0]), -1, 3) / 255
    x, y = np.clip((X - WOOD['x']) / WOOD['cell'] - 0.5, 0, G.shape[2] - 1.001), np.clip((Y - WOOD['y']) / WOOD['cell'] - 0.5, 0, G.shape[1] - 1.001)
    i, j = x.astype(int), y.astype(int)
    x, y = (x - i)[:, None], (y - j)[:, None]
    return (G[t, j, i] * (1 - x) + G[t, j, i + 1] * x) * (1 - y) + (G[t, j + 1, i] * (1 - x) + G[t, j + 1, i + 1] * x) * y


def branch(P):
    """The colour of the nearest branch at the nearest place of it, and how far outside of it a point lies."""
    best, col = np.full(len(P), 9.0), np.zeros((len(P), 3))
    for pts, rad, c in LINES:
        for a, b, ra, rb, ca, cb in zip(pts[:-1], pts[1:], rad[:-1], rad[1:], c[:-1], c[1:]):
            h = np.clip((P - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
            d = np.linalg.norm(P - a - h[:, None] * (b - a), axis=1) - (ra + (rb - ra) * h)
            m = d < best
            best[m], col[m] = d[m], (ca + (cb - ca) * h[m, None]) / 255
    return col, best


def on_trunk(P):
    """How far outside of the two trunks a point lies."""
    return np.minimum(*[tube(P.astype(F32), pts, rad, 0.02) for pts, rad, _ in (left[0], right[0])])


def wood_paint(P, N):
    c = np.repeat(hexc('fad5c3')[None], len(P), 0) * (1 + 0.035 * fbm(P * np.array([6, 9, 6], F32), 2.0, 2, 5)[:, None])
    c = c * (1 - 0.10 * step(0.2, 0.7, fbm(P * np.array([5.0, 20.0, 5.0], F32), 1.0, 2, 8)))[:, None]
    # the sides and the back, which the painting does not show: marks from noise
    q = P * np.array([8.0, 24.0, 8.0], F32)
    fine = 0.36 * step(0.42, 0.55, noise(P * np.array([14.0, 46.0, 14.0], F32), 1.0, 33))
    k = np.maximum(0.90 * step(0.40, 0.50, noise(q, 1.0, 21)) * step(0.0, 0.10, P[:, 1]), fine)[:, None]
    c = c * (1 - k) + hexc('2e1e15') * k
    h = P[:, 1] + 0.34 * P[:, 2] + 0.03 * noise(P, 9.0, 2)                                  # height over the ground
    c = c * (1 - 0.24 * step(0.56, 0.32, h))[:, None]
    X, Y = seen(P)
    c = c * np.interp(Y, [930, 970, 1010, 1060], [0.78, 0.82, 0.88, 0.92])[:, None]
    # the front: the bark of the painting
    e = unit(EYE_ON_TREE - P)
    front = (step(-0.05, 0.30, (N * e).sum(1)) * step(1222, 1204, Y))[:, None]
    c = c * (1 - front) + bark(P, X, Y) * front
    # the branches
    col, d = branch(P)
    t = step(-0.008, 0.010, on_trunk(P) - d)[:, None]
    c = c * (1 - t) + col * t
    foot = 0.86 * step(0.30, 0.10, h)[:, None]                                              # grey at the ground
    c = c * (1 - foot) + hexc('5d6070') * foot
    g = (0.22 * step(0.1, -0.7, N[:, 1]))[:, None]
    return c * (1 - g) + hexc('b9a78c') * g * c.max(1, keepdims=True)


EYE_ON_TREE = BACK.T @ (EYE - FOOT) / SIZE
wood = [Part('wood', wood_f, (-0.90, -0.10, -0.62), (1.05, 2.95, 0.50), 0.0125, 3300, wood_paint, keep=lambda V: V[:, 1] > -0.07),
        Part('twigs', twig_f, (-0.95, 0.95, -0.55), (1.05, 2.95, 0.40), 0.0045, 2300, wood_paint)]


def make_wood():
    build(wood, log=lambda s: print(f'{time.time() - t0:5.1f}s', s))
    shade(wood, union(wood), reach=0.20, n=16, steps=4, ground=0.0)


cached(section(__file__, '# wood', '# leaves') + json.dumps(WOOD['limbs']), wood, make_wood)

# leaves
# the clumps of the painting: top, half width and height of the dome in painted pixels, metres in front of the trunks, lowest end of its strands
CLUMPS = [
    # right tree, from the top
    (1720, 675, 31, 46, 0.06, 756), (1774, 679, 31, 52, -0.02, 752), (1664, 713, 28, 44, 0.10, 806), (1702, 733, 27, 40, 0.17, 808), (1750, 732, 28, 42, 0.24, 812), (1810, 731, 34, 48, 0.06, 818),
    (1783, 776, 30, 48, -0.10, 872), (1856, 818, 38, 50, 0.00, 902), (1806, 862, 35, 46, 0.18, 980), (1755, 880, 19, 22, 0.19, 925), (1727, 906, 15, 22, 0.15, 962), (1773, 952, 21, 34, 0.12, 1068), (1741, 964, 17, 22, -0.03, 997),
    (1803, 940, 20, 34, -0.14, 1044),                                                         # the dark strand in the gap at its right
    (1724, 788, 26, 30, -0.30, 838), (1703, 838, 14, 20, -0.32, 876), (1672, 786, 17, 30, -0.15, 834),
    # left tree
    (1545, 723, 27, 42, 0.06, 786), (1582, 716, 37, 54, 0.00, 816), (1602, 768, 34, 44, -0.10, 846), (1496, 776, 37, 50, 0.10, 872), (1537, 776, 21, 38, 0.20, 850), (1559, 783, 17, 30, 0.14, 830), (1588, 803, 29, 34, 0.20, 866),
    (1640, 788, 30, 56, 0.09, 930), (1452, 856, 46, 50, 0.15, 1030), (1487, 856, 20, 34, 0.22, 912), (1519, 861, 27, 44, 0.18, 956), (1553, 805, 27, 48, -0.08, 880), (1562, 848, 24, 42, -0.05, 930),
    (1548, 956, 22, 26, 0.08, 992), (1524, 984, 26, 32, 0.14, 1090),
    # between the trunks
    (1637, 936, 36, 26, 0.09, 992), (1636, 966, 15, 22, 0.05, 1048),
]
# end of the clumps
UP = np.array([0, 1.0, 0])
RIGHT, HIGH, EYE_AT = np.array([1.0, 0, 0]), BACK.T @ OVER, BACK.T @ (EYE - FOOT) / SIZE     # the picture and the camera, seen from the tree
HERE = Path(__file__).resolve().parent
SEEN = np.array(json.loads((HERE / 'birch_leaves.json').read_text()))                        # the leaves of the painting, one by one (birchfit.py)


# the picture as a net of small squares, two to a painted pixel, to know what hides what
NX, NY, NZ = 1390, 670, (440 * 2, 520 * 2)


def far(P):
    """Metres from the camera into the picture."""
    return (np.asarray(P, float) @ BACK.T * SIZE + FOOT - EYE) @ INTO


def cells(P):
    x, y = seen(P)
    return np.clip(((y - NY) * 2).astype(int), 0, NZ[0] - 1), np.clip(((x - NX) * 2).astype(int), 0, NZ[1] - 1)


def cover(V, T, net=None, ids=None, tag=0):
    """The nearest distance of a mesh in every square of the net, 99 where there is nothing. ids: gets the number tag where the mesh is in front."""
    net = np.full(NZ, 99.0) if net is None else net
    x, y = seen(V)
    Q, d = np.stack([(x - NX) * 2 - 0.5, (y - NY) * 2 - 0.5], 1)[T], far(V)[T]
    for q, e in zip(Q, d):
        x0, y0 = np.maximum(np.ceil(q.min(0)).astype(int), 0)
        x1, y1 = np.minimum(np.floor(q.max(0)).astype(int), (NZ[1] - 1, NZ[0] - 1))
        if x1 < x0 or y1 < y0:
            continue
        a = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
        if abs(a) < 1e-9:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        s = ((gx - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (gy - q[0, 1])) / a
        t = ((q[1, 0] - q[0, 0]) * (gy - q[0, 1]) - (gx - q[0, 0]) * (q[1, 1] - q[0, 1])) / a
        m = (s >= -1e-6) & (t >= -1e-6) & (s + t <= 1 + 1e-6)
        part, z = net[y0:y1 + 1, x0:x1 + 1], e[0] + s * (e[1] - e[0]) + t * (e[2] - e[0])
        m &= z < part
        part[m] = z[m]
        if ids is not None:
            ids[y0:y1 + 1, x0:x1 + 1][m] = tag
    return net


def oval(n, high=0.34, point=0.30):
    """One plump leaf: a smooth solid oval, open below. n points round its edge, half as many higher up and one on top. Returns along (0 root, 1 tip), side (-1 to 1), height, slope along and across, height of the light, triangles."""
    a, b = 2 * np.pi * np.arange(n) / n, 2 * np.pi * (np.arange(n // 2) + 0.5) / (n // 2)
    al, sd = np.concatenate([-np.cos(a), -0.62 * np.cos(b), [0.0]]), np.concatenate([np.sin(a), 0.62 * np.sin(b), [0.0]])
    up = np.concatenate([np.zeros(n), np.full(n // 2, 0.76 * high), [high]])
    lie = np.concatenate([np.full(n, 1.25), np.full(n // 2, 0.62), [0.0]])                                  # how far the surface is turned away from the top, radians
    r = np.maximum(np.hypot(al, sd), 1e-9)
    shape = 1 + 0.10 * al - point * step(0.35, 1.05, al) * 0.75                               # fuller below the middle, with a soft point
    T = []
    for j in range(n // 2):
        a_, b_, c_, p, q = 2 * j, 2 * j + 1, (2 * j + 2) % n, n + j, n + (j + 1) % (n // 2)
        T += [(a_, b_, p), (b_, q, p), (b_, c_, q)]
    T += [(n + j, n + (j + 1) % (n // 2), n + n // 2) for j in range(n // 2)]
    lit = np.concatenate([0.32 * (0.5 + 0.5 * al[:n]), 0.78 + 0.22 * al[n:-1] / 0.62, [0.95]])
    return 0.5 + 0.5 * al, sd * shape, up, np.sin(lie) * al / r, np.sin(lie) * sd / r, np.cos(lie), lit, np.array(T)


FINE, PLAIN = oval(12), oval(10)
SUN = BACK.T @ np.array([-0.578, 0.731, -0.361])
B, OWN = Bunch(), []                                                                          # OWN: which kind a piece is: 0 dark heart, 1 leaf of the painting, 2 other leaf


def leaf(L, mid, d, m, l, w, hue, tone, depth, ball, kind, own=0.62, side=(0.0, 0.0)):
    """A leaf with its middle at mid, its tip along d, its back towards m, l long and w wide. tone: its light, depth: how much darker its edge is. ball: the way its clump is turned there.
    side: how much lighter it gets towards its tip and towards its left."""
    al, sd, up, ga, gs, gm, lit, T = L
    x = np.cross(d, m)
    P = mid + np.outer((al - 0.5) * l, d) + np.outer(sd * w * 0.5, x) + np.outer(up * w - 0.10 * w, m) - np.outer(0.10 * l * (2 * al - 1) ** 2, m)
    N = np.outer(ga, d) + np.outer(gs, x) + np.outer(gm, m)
    fn = np.cross(P[T[0, 1]] - P[T[0, 0]], P[T[0, 2]] - P[T[0, 0]])
    T = T if (fn @ m) > 0 else T[:, ::-1]
    N = unit(own * N + (1 - own) * ball + 0.06 * UP + 0.55 * np.clip(tone - 0.35, 0, 0.8) * SUN)     # what is painted light turns to the sun
    B.add(P, N, T, np.stack([np.clip(hue + 0.05 * (al - 0.5), 0.02, 0.98), tone - depth * (1 - lit) + side[0] * (2 * al - 1) + side[1] * sd], 1))
    OWN.append(kind)


class Clump:
    """A round clump: a dome from which strands hang."""

    def __init__(self, x, y, w, h, z, end):
        self.x, self.y, self.w, self.h, self.z, self.end = x, y, w, h, z, end
        self.r = np.array([w / 198.0, h / 186.0, 0.85 * w / 198.0])
        self.mid = spot(x, y, z) - UP * self.r[1]

    def at(self, x, y):
        """Depth of its surface at a pixel of the painting, or how far outside the pixel lies (negative)."""
        u, v = (x - self.x) / self.w, (y - self.y - self.h) / self.h
        s = 1 - u * u - min(v, 0) ** 2
        low = max(y - self.end - 2, 0) / 12
        return (np.sqrt(s) if s > 0 and low == 0 else -np.sqrt(max(-s, 0)) - low), self.z + self.r[2] * np.sqrt(max(s, 0))

    def normal(self, P):
        o = (P - self.mid) / self.r ** 2
        if o[1] < 0:
            o[1] = 0.12 * o[1]
        return unit(o)


FRONT = [Clump(*c) for c in CLUMPS]
wood_net = None
for p in wood:
    wood_net = cover(p.V, p.T, wood_net)
front_net = np.full(NZ, 99.0)                                                                 # the leaves of the painting
rng = np.random.default_rng(seed + 50)
HOME, TONES = [], []


def clump_at(x, y):
    """The clump that the painting shows at this pixel: the foremost one that covers it, else the nearest."""
    q = [c.at(x, y) for c in FRONT]
    inside = [i for i, (s, z) in enumerate(q) if s > 0]
    i = max(inside, key=lambda i: q[i][1]) if inside else max(range(len(q)), key=lambda i: q[i][0])
    return i, q[i][1]


def painted_leaf(row):
    """A leaf at the place, in the size and turned as the painting shows it, on the skin of its clump."""
    x, y, th, l, w, clear, behind, hue, tone, tip, left = row
    luck = np.random.default_rng([seed, int(x * 10), int(y * 10)])                            # its own small chance, so nothing changes when another leaf goes
    i, z = clump_at(x, y)
    c = FRONT[i]
    z += 0.016 * min(clear / 0.08, 1) - 0.010 + 0.004 * luck.normal()                          # what stands out clearly lies on top
    th = np.radians(th)
    t = np.cos(th) * RIGHT - np.sin(th) * HIGH
    X, Y = np.meshgrid(np.linspace(-0.45, 0.45, 5), np.linspace(-0.45, 0.45, 5))
    gx, gy = x + X.ravel() * l * np.cos(th) - Y.ravel() * w * np.sin(th), y + X.ravel() * l * np.sin(th) + Y.ravel() * w * np.cos(th)
    near = wood_net[np.clip(((gy - NY) * 2).astype(int), 0, NZ[0] - 1), np.clip(((gx - NX) * 2).astype(int), 0, NZ[1] - 1)]
    P = spot(x, y, z)
    if (near < 90).any():                                                                     # beside a branch: behind it where the painting shows the wood, else before it
        d = far(P)
        d = max(d, near.min() + 0.075) if behind else min(d, near.min() - 0.035)
        v = unit(P - EYE_AT)
        P = EYE_AT + v * d / (v @ BACK.T * SIZE @ INTO)
    e = unit(EYE_AT - P)
    n = c.normal(P)
    a = np.clip(np.radians(17) + 0.55 * np.arctan2(-(n @ t), max(n @ e, 0.2)), np.radians(8), np.radians(48))      # the tip comes towards the viewer, so the leaf covers the root of the next one
    d, m = np.cos(a) * t + np.sin(a) * e, np.cos(a) * e - np.sin(a) * t
    s = np.cross(d, m)
    b = np.clip(0.55 * np.arctan2(n @ s, max(n @ m, 0.2)), -0.65, 0.65)                         # and it rolls with the side of the clump
    b += np.radians(7) * np.clip(luck.normal(), -2, 2)
    m = unit(np.cos(b) * m + np.sin(b) * s)
    k = 1.0 / 198 * far(P) / far(spot(1640, 850, 0))
    big = (1.0 + 0.10 * min(clear / 0.08, 1)) * luck.uniform(0.95, 1.05)
    L, W = 1.12 * big * l * k / np.cos(a), 1.07 * big * w * k / np.cos(b)
    n0 = len(B.V)
    leaf(FINE, P - d * 0.04 * L, d, m, L, W, hue, tone, 0.17 if clear > 0.03 else 0.14, unit(n + 0.35 * e), 1, side=(tip, left))
    cover(B.V[n0], B.T[n0] - B.n + len(B.V[n0]), front_net)
    HOME.append(i)
    TONES.append((hue, tone))


for row in SEEN:
    painted_leaf(row)
HOME, TONES = np.array(HOME), np.array(TONES)
ends = np.concatenate(B.V)
print(len(SEEN), 'leaves of the painting')


def hidden(P, slack=0.0):
    """True when none of the points may be seen in the painting: each lies behind a leaf that the painting shows, and none before wood that it shows."""
    i, j = cells(P)
    d = far(P)
    return (d > front_net[i, j] + slack).all(-1) and not ((wood_net[i, j] < 90) & (d < wood_net[i, j]) & (front_net[i, j] > 90)).any()


def grown(c, tone, hue, size=1.12, gap=0.94):
    """The other leaves of a clump, all round it: like shingles over the dome and down its strands, the way of the painted ones. Returns how far the ones at the sides had to move inwards (1: not at all)."""
    l0, w0, r = 0.080 * size, 0.055 * size, c.r
    girth = 2 * np.pi * np.sqrt((r[0] ** 2 + r[2] ** 2) / 2)
    drop = max((c.end - c.y - c.h) / 186.0, 0.05)
    k = max(int(girth / 0.125), 3)
    strands = [(2 * np.pi * (i + 0.5 * rng.random()) / k, drop * rng.uniform(0.35, 1.0), rng.uniform(0.052, 0.075)) for i in range(k)]
    new, put = [], np.zeros((0, 3))
    for _ in range(2600):
        az = rng.random() * 2 * np.pi
        s = rng.random() * (np.pi / 2 * r[1] + drop)                                          # the way down from the top over the dome and along a strand
        o = np.array([np.cos(az), 0, np.sin(az)])
        if s < np.pi / 2 * r[1]:
            f = s / r[1]
            if rng.random() > np.sin(f) + 0.12:
                continue
            P, t, side = c.mid + (o * np.sin(f) + UP * np.cos(f)) * r, unit((o * np.cos(f) - UP * np.sin(f)) * r), 0.0
            g = 0.0
        else:
            q = s - np.pi / 2 * r[1]
            best = None
            for a, L, wide in strands:
                x = (np.mod(az - a + np.pi, 2 * np.pi) - np.pi) * girth / 2 / np.pi
                h = wide * (1 - 0.75 * (q / L) ** 1.5) if q < L else 0
                if abs(x) < h and (best is None or abs(x) < abs(best[0])):
                    best = (x, h, q / L)
            if best is None:
                continue
            side, g = best[0] / best[1], best[2]
            P, t = c.mid + o * r - UP * q, -UP
        l, w = l0 * (1 - 0.16 * g) * rng.uniform(0.92, 1.10), w0 * (1 - 0.12 * g)
        if len(put):
            e = put - P
            along = e @ t
            across = np.sqrt(np.maximum((e ** 2).sum(1) - along ** 2, 0))
            if ((along / (0.62 * l * gap)) ** 2 + (across / (0.80 * w * gap)) ** 2).min() < 1:
                continue
        put = np.concatenate([put, P[None]])
        new.append((P, t, o, side, g, l, w))
    near = 1.0
    for P, t, o, side, g, l, w in new:
        n = c.normal(P)
        x = np.cross(t, n)
        y = np.radians(24 * rng.normal() + 16 * side)
        d = np.cos(y) * t + np.sin(y) * x
        a = np.radians(14 + 5 * rng.normal())
        d, m = np.cos(a) * d + np.sin(a) * n, np.cos(a) * n - np.sin(a) * d
        z = np.radians(9 * rng.normal())
        m = unit(np.cos(z) * m + np.sin(z) * np.cross(d, m))
        e = np.array([P, P + d * 0.5 * l, P - d * 0.45 * l, P + x * 0.5 * w, P - x * 0.5 * w, P + d * 0.3 * l + x * 0.35 * w, P + d * 0.3 * l - x * 0.35 * w]) + n * 0.012
        for k in np.arange(1.0, 0.44, -0.06):                                                 # the painting must not show it: at the sides it moves inwards until the painted leaves cover it
            go = np.array([(k - 1) * (P[0] - c.mid[0]), 0, 0])
            if hidden(e + go):
                leaf(PLAIN, P + go, d, m, l, w, hue + 0.05 * rng.normal(), tone + 0.05 * rng.normal() + 0.10 * n[1] - 0.10 * g, 0.18, n, 2)
                near = min(near, k)
                break
    return near


def heart(c, near, size=0.66):
    """The dark middle of a clump, so that nobody looks through it between two leaves."""
    V, T = ico(1)
    for k in (1.0, 0.86, 0.72, 0.58):
        P = c.mid + [0, 0.04 * c.r[1], 0] + V * c.r * [0.3 + 0.7 * near, 0.86, 1] * size * k
        P[:, 1] = np.maximum(P[:, 1], c.mid[1] - 0.35 * c.r[1])
        if all(hidden(p[None]) for p in P):
            B.add(P, V, T, np.stack([np.full(len(V), 0.35), np.full(len(V), 0.24)], 1))
            OWN.append(0)
            return


# clumps that the painting hides: top in painted pixels, half width, height, depth, lowest end. They close the crown and make it round from the sides and from behind
BEHIND = [(1745, 712, 40, 56, -0.16, 800), (1700, 728, 34, 46, -0.12, 800), (1800, 752, 40, 60, -0.18, 850), (1828, 836, 38, 54, -0.14, 930), (1562, 745, 36, 50, -0.14, 830), (1520, 806, 38, 52, -0.10, 890), (1492, 878, 40, 50, -0.06, 960),
          (1735, 700, 48, 60, -0.44, 800), (1790, 764, 46, 60, -0.44, 870), (1665, 745, 40, 54, -0.42, 840), (1850, 850, 42, 56, -0.36, 950), (1770, 826, 42, 52, -0.42, 920), (1692, 772, 34, 42, -0.38, 860), (1560, 745, 46, 56, -0.42, 840),
          (1500, 797, 40, 52, -0.36, 890), (1536, 838, 44, 52, -0.38, 930), (1640, 800, 34, 50, -0.32, 890), (1800, 890, 40, 50, -0.30, 980)]
for i, c in enumerate(FRONT):
    m = HOME == i
    hue, tone = TONES[m].mean(0) if m.sum() > 3 else TONES.mean(0)
    heart(c, grown(c, 0.5 * tone + 0.25, 0.5 * hue + 0.31, 1.20))
for q in BEHIND:
    c = Clump(*q)
    heart(c, grown(c, 0.53, 0.62, 1.32))


def shown(B, cell=0.014, slack=0.014):
    """For every piece the largest share of it that is seen from any side, from low and from high."""
    V, T = np.concatenate(B.V), np.concatenate(B.T)
    own = np.repeat(np.arange(len(B.T)), [len(t) for t in B.T])
    C = V[T]
    Q = np.concatenate([C.mean(1), 0.5 * (C[:, 0] + C[:, 1]), 0.5 * (C[:, 1] + C[:, 2]), 0.5 * (C[:, 2] + C[:, 0])])
    own = np.tile(own, 4)
    n = np.bincount(own)
    best = np.zeros(len(n))
    for pitch in np.radians([12, 26, 42]):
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


def free(V, N, T, cell=0.016, reach=0.15, n=26):
    """How open every point lies, 0 to 1: lines through a fine grid of the leaves close to it."""
    A = V[T]
    P = np.concatenate([V, A.mean(1), (A[:, 0] + A[:, 1]) / 2, (A[:, 1] + A[:, 2]) / 2, (A[:, 2] + A[:, 0]) / 2])
    lo = P.min(0) - 14 * cell
    dims = np.ceil((P.max(0) - lo) / cell).astype(int) + 14
    occ = np.zeros(dims, bool)
    occ[tuple(((P - lo) / cell).astype(int).T)] = True
    q = np.arange(n) + 0.5
    f, a = np.arccos(1 - 2 * q / n), q * 2.399963
    D = np.stack([np.sin(f) * np.cos(a), np.cos(f), np.sin(f) * np.sin(a)], 1)
    see, total = np.zeros(len(V)), np.zeros(len(V))
    S0 = V + N * cell * 1.8
    for d in D:
        w = np.maximum(N @ d + 0.15, 0) * (1 + 0.4 * d[1])
        go = np.ones(len(V))
        for k in range(1, int(reach / cell) + 1):
            i = ((S0 + d * cell * k - lo) / cell).astype(int)
            go = np.where(occ[tuple(i.T)], np.minimum(go, (k * cell / reach) ** 0.8), go)
        see += w * go
        total += w
    return see / np.maximum(total, 1e-6)


def samples(V, T):
    """Points all over a mesh: its corners, the middles of its triangles and of their sides."""
    A = V[T]
    return np.concatenate([V, A.mean(1), (A[:, 0] + A[:, 1]) / 2, (A[:, 1] + A[:, 2]) / 2, (A[:, 2] + A[:, 0]) / 2])


def groups(Q, own, n, near):
    """Joins all pieces that come closer to each other than near. Q: points, own: the piece of every point. Returns the group of every piece."""
    c = np.floor((Q - Q.min(0)) / near).astype(np.int64) + 2
    size = c.max(0) + 3
    key = (c[:, 0] * size[1] + c[:, 1]) * size[2] + c[:, 2]
    order = np.argsort(key, kind='stable')
    cell, first, count = np.unique(key[order], return_index=True, return_counts=True)
    pairs = []
    for dx, dy, dz in [(x, y, z) for x in (0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) >= (0, 0, 0)]:
        to = cell + (dx * size[1] + dy) * size[2] + dz
        j = np.minimum(np.searchsorted(cell, to), len(cell) - 1)
        a = np.nonzero(cell[j] == to)[0]
        b = j[a]
        many = count[a] * count[b]
        i = np.repeat(np.arange(len(a)), many)
        k = np.arange(many.sum()) - np.repeat(np.cumsum(many) - many, many)
        u, v = order[first[a][i] + k // count[b][i]], order[first[b][i] + k % count[b][i]]
        m = own[u] != own[v]
        u, v = u[m], v[m]
        m = ((Q[u] - Q[v]) ** 2).sum(1) < near * near
        pairs.append(np.unique(own[u[m]] * n + own[v[m]]))
    to = np.arange(n)

    def root(i):
        while to[i] != i:
            to[i] = to[to[i]]
            i = to[i]
        return i

    for q in np.unique(np.concatenate(pairs)):
        a, b = root(q // n), root(q % n)
        if a != b:
            to[a] = b
    return np.array([root(i) for i in range(n)])


def hold(near=0.012):
    """No leaf floats. What does not hang together with the wood moves until it touches: leaves of the painting along the line of sight, so the painting stays as it is, the others straight to their neighbour."""
    global front_net
    trunk = np.concatenate([samples(p.V.astype(float), p.T) for p in wood])
    gone, moved, start = np.zeros(len(B.V), bool), 0, np.cumsum([0] + [len(v) for v in B.V])
    for turn in range(6):
        n = len(B.V)
        P = [samples(v, t - o) for v, t, o in zip(B.V, B.T, start)]
        own = np.concatenate([np.repeat(np.arange(n), [len(q) for q in P]), np.full(len(trunk), n)])
        Q = np.concatenate(P + [trunk])
        alive = np.append(~gone, True)[own]
        g = groups(Q[alive], own[alive], n + 1, near)
        fast = np.unique(g[:n][~gone & (g[:n] != g[n])])
        if not len(fast):
            break
        base = Q[alive & (g[own] == g[n])]
        bx, by = seen(base)
        for f in fast:
            who = np.nonzero((g[:n] == f) & ~gone)[0]
            q = np.concatenate([P[i] for i in who])
            if (OWN[who] == 1).any():
                x, y = seen(q)
                o = base[(bx > x.min() - 6) & (bx < x.max() + 6) & (by > y.min() - 6) & (by < y.max() + 6)]
                away = np.linalg.norm(q.mean(0) - EYE_AT)
                best = None
                for t in sorted(np.arange(-0.40, 0.405, 0.01), key=abs):
                    if len(o) and ((((EYE_AT + (q - EYE_AT) * (1 + t / away))[:, None] - o[None]) ** 2).sum(-1).min() < (0.6 * near) ** 2):
                        best = 1 + t / away
                        break
                if best is not None:
                    for i in who:
                        B.V[i] = EYE_AT + (B.V[i] - EYE_AT) * best
                    moved += len(who)
                    continue
            close = base[np.linalg.norm(base - q.mean(0), axis=1) < 0.30]
            if not len(close):
                gone[who] = True
                continue
            d = ((q[:, None] - close[None]) ** 2).sum(-1)
            a, b = np.unravel_index(d.argmin(), d.shape)
            o = close[b] - q[a]
            o = o * max(1 - 0.5 * near / np.linalg.norm(o), 0)
            if (OWN[who] == 1).any() or all(hidden(B.V[i][:OPEN] + o) for i in who):
                for i in who:
                    B.V[i] = B.V[i] + o
                moved += len(who)
            else:
                gone[who] = True
        front_net = np.full(NZ, 99.0)
        for i in np.nonzero(OWN == 1)[0]:
            cover(B.V[i], B.T[i] - start[i], front_net)
    print(moved, 'leaves moved until they touch the tree,', int(gone.sum()), 'went')
    return ~gone


OWN, OPEN = np.array(OWN), 10                                                                  # OPEN: the points round the edge of a leaf
part = shown(B)
keep = (OWN == 1) | (part >= np.where(OWN == 0, 0.02, 0.15))
print(len(part), 'pieces,', (~keep).sum(), 'of them hidden from every side')
B, OWN = only(B, keep), OWN[keep]
keep = hold()
B, OWN = only(B, keep), OWN[keep]
Vw, Nw, Tw = np.concatenate(B.V), np.concatenate(B.N), np.concatenate(B.T)
see, deep = free(Vw, Nw, Tw), sky(Vw, Nw, Tw, cell=0.045, reach=0.7)
i, share = 0, []
for uv_, own in zip(B.UV, OWN):                                                               # dark in the gaps between the leaves and deep inside
    s_, d_ = see[i:i + len(uv_)], deep[i:i + len(uv_)]
    f = (0.52 + 0.48 * step(0.08, 0.70, s_)) * (0.85 + 0.15 * step(0.05, 0.45, d_))
    if own == 1:
        q = np.where(FINE[6] > 0.5, 1.0, 0.4)
        a = (q * f).sum() / q.sum()
        share.append((a, a * SEEN[len(share), 8] - (q * f * uv_[:, 1]).sum() / q.sum()))       # its mean light is this part of the number in the table, less the second
    uv_[:, 1] = np.clip(uv_[:, 1] * f, 0.02, 0.99)
    i += len(uv_)
# across: olive green to gold, down: from the shade to the light
pal = palette([(0.0, '121c06', '1a2006', '202106'), (0.25, '36460c', '464e0c', '54500c'), (0.50, '708418', '8c9016', 'a28c12'), (0.72, 'a0ae22', 'c8be22', 'deb81c'), (0.88, 'd6de34', 'f0e238', 'fcd42e'), (1.0, 'f9f688', 'fff484', 'ffe86c')])
for p in wood:
    p.N = unit(p.N + 0.45 * UP).astype(F32)                                           # the bark takes some light from the sky, so the trunks are not flat
nt, V = save_plant(out, 'birch', B, pal, wood, wood_size=1024, apart=True)                    # the scene lights the trunks from the front left
print(f'{time.time() - t0:5.1f}s', (OWN == 1).sum(), 'painted and', (OWN == 2).sum(), 'other leaves,', (OWN == 0).sum(), 'hearts,', nt, 'triangles, height', round(float(V[:, 1].max()), 2), 'width', np.round(V.max(0) - V.min(0), 2))
# what the picture shows where, for birchfit.py
net, ids = np.full(NZ, 99.0), np.full(NZ, -1, np.int16)
for p in wood:
    cover(p.V, p.T, net, ids, -2)
i = j = 0
for V_, T_, own in zip(B.V, B.T, OWN):
    cover(V_, T_ - i, net, ids, j if own == 1 else -3)
    i, j = i + len(V_), j + (own == 1)
(HERE.parent / 'cache').mkdir(exist_ok=True)
np.savez_compressed(HERE.parent / 'cache' / 'birch_net.npz', ids=ids, wood=wood_net < 90, back=np.array(share), pal=np.round(pal * 255).astype(np.uint8))
print('seen in the picture: %d places of painted leaves, %d of others' % ((ids >= 0).sum(), (ids == -3).sum()))
