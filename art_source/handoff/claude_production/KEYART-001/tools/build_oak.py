"""Oak after the painting: a thick soft trunk on plump roots, two low arms, and a wide closed dome of round leaf balls that overlap each other.
Run: python3 build_oak.py <out.glb> [seed] [drop]. drop: metres the crown hangs lower, for the trees along the top of the picture.
Every ball has its own place: the front (+Z) follows the oak at the left of the painting, the back the oak behind the smith, the left side the oak behind the red-haired girl."""
import sys, time
from clay import *
from foliage import *

out = sys.argv[1]
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 11
drop = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
t0 = time.time()
rng = np.random.default_rng(seed)


def low(p):
    """Hangs a point lower: nothing at the roots, the whole drop from 1.7 m on. The group of balls before the trunk then also sits closer to it."""
    p = np.array(p, float)
    p[1] -= drop * np.clip((p[1] - 0.55) / 1.15, 0, 1)
    p[2] -= 0.48 * drop * np.clip((p[2] - 0.98) / 0.30, 0, 1)
    return p


# crown: the leaf balls as x, y, z, radius. The first 26 are the painted balls of the front, measured in the picture, then three seen between them, the back, the left side and the balls that close the top
BALLS = ((0.08, 2.95, 0.12, 0.251), (-0.38, 2.87, 0.26, 0.263), (0.52, 2.88, -0.12, 0.294), (-0.50, 2.72, 0.58, 0.207), (-0.21, 2.73, 0.60, 0.194), (0.11, 2.74, 0.70, 0.232), (0.57, 2.71, 0.62, 0.311), (-0.97, 2.62, 0.36, 0.197),
         (1.18, 2.56, 0.18, 0.292), (-0.04, 2.55, 0.98, 0.220), (0.36, 2.51, 0.96, 0.209), (-0.71, 2.40, 0.84, 0.283), (0.75, 2.33, 0.96, 0.210), (0.95, 2.39, 0.62, 0.166), (1.07, 2.17, 0.86, 0.284), (1.38, 1.97, -0.02, 0.324),
         (-0.41, 2.14, 0.88, 0.280), (-0.84, 1.95, 0.91, 0.231), (0.18, 2.00, 1.31, 0.340), (0.62, 1.88, 1.31, 0.313), (-0.17, 1.84, 1.43, 0.312), (0.30, 1.74, 1.51, 0.264), (-0.21, 1.48, 1.31, 0.273), (1.21, 1.71, 0.58, 0.316),
         (1.21, 1.36, 0.34, 0.201), (1.46, 1.55, -0.24, 0.179), (0.79, 2.81, 0.02, 0.186), (0.85, 2.69, 0.34, 0.197), (0.28, 2.79, 0.46, 0.195), (1.18, 2.28, -0.48, 0.248), (1.09, 2.05, -0.73, 0.238), (0.73, 2.40, -0.77, 0.259),
         (0.84, 2.12, -0.97, 0.236), (0.47, 2.10, -1.11, 0.324), (0.12, 2.35, -1.03, 0.271), (-0.26, 2.11, -1.14, 0.346), (-0.71, 2.17, -1.04, 0.303), (-1.17, 1.71, -0.63, 0.238), (1.38, 1.62, 0.17, 0.278), (0.92, 1.77, -0.95, 0.268),
         (1.18, 1.63, -0.70, 0.262), (1.24, 1.41, -0.42, 0.242), (1.01, 1.24, -0.22, 0.255), (0.14, 1.92, -1.21, 0.210), (0.39, 1.63, -1.15, 0.243), (-0.14, 1.61, -1.15, 0.348), (-0.71, 1.69, -1.05, 0.350), (-0.82, 1.31, -0.78, 0.271),
         (-1.02, 1.97, -0.84, 0.273), (-1.32, 1.64, -0.31, 0.268), (-1.26, 2.13, -0.45, 0.216), (-1.35, 1.99, -0.14, 0.281), (-1.36, 1.85, 0.25, 0.308), (-1.38, 2.24, 0.13, 0.271), (-1.25, 2.27, 0.48, 0.271), (-1.08, 2.03, 0.77, 0.343),
         (-0.51, 2.73, -0.50, 0.315), (0.11, 2.72, -0.63, 0.315), (-1.03, 2.57, -0.31, 0.315), (0.85, 2.63, -0.40, 0.315), (-0.81, 2.43, -0.69, 0.296), (-0.23, 2.52, -0.84, 0.223), (-0.10, 2.86, -0.27, 0.277), (-0.76, 2.76, -0.10, 0.232),
         (-1.17, 2.59, 0.13, 0.333), (1.29, 1.91, -0.48, 0.236))
# darker balls further in, behind the gaps of the outer ones: the crown is closed from all sides, only the painted opening above the fork stays free
INNER = ((1.04, 1.94, 0.37, 0.240), (-0.48, 1.78, 0.84, 0.240), (-0.38, 2.43, 0.58, 0.240), (0.41, 2.40, -0.68, 0.240), (0.54, 1.62, -0.78, 0.240), (1.02, 2.22, -0.07, 0.240), (0.53, 1.87, 0.90, 0.240), (-0.56, 2.59, 0.20, 0.240),
         (-0.87, 2.45, 0.48, 0.240), (0.82, 2.22, 0.45, 0.240), (0.34, 2.66, 0.18, 0.240), (-0.99, 2.02, -0.39, 0.240), (0.36, 2.63, -0.27, 0.240), (0.86, 1.46, -0.45, 0.240), (-0.49, 2.40, -0.72, 0.240), (1.22, 1.50, -0.05, 0.240),
         (0.72, 2.53, -0.02, 0.240), (-0.09, 1.63, 1.09, 0.240), (0.83, 1.91, 0.68, 0.200), (-0.15, 2.68, 0.22, 0.240), (-0.19, 2.18, 0.93, 0.240), (-0.96, 1.48, -0.50, 0.200), (0.77, 2.18, -0.56, 0.240), (-1.12, 2.23, -0.12, 0.240),
         (0.09, 2.56, 0.74, 0.240), (-1.12, 1.94, 0.48, 0.240), (-0.52, 1.53, -0.91, 0.240), (0.66, 2.52, 0.52, 0.240), (-0.19, 2.62, -0.23, 0.240), (1.22, 1.92, -0.29, 0.240), (-0.63, 2.19, 0.66, 0.240), (-0.10, 2.38, -0.61, 0.240),
         (0.04, 1.83, 1.16, 0.250), (0.38, 1.87, 1.16, 0.250), (0.57, 1.88, -0.80, 0.240), (-0.40, 1.87, -0.80, 0.250), (-0.76, 1.98, -0.72, 0.230), (0.08, 1.98, -0.84, 0.220))
if drop > 0:                                                                    # in front of the end of the left arm, which the lower crown would leave bare
    BALLS += ((-1.28, 1.69, 0.37, 0.265),)
FLAT = 0.90                                                                     # a ball is a dome: so much of its width is its height
MID, RAD = np.array([low(b[:3]) for b in BALLS + INNER]), np.array([b[3] for b in BALLS + INNER])
ROUND = np.array([1, 1 / FLAT, 1])                                              # stretched like this every dome is a ball
HEART = low((0.0, 2.26, -0.34)), np.array([0.98, 0.52, 0.50])                   # the dark middle of the crown

# wood: limbs as (points, radii), roots as (angle, length, side bend, thickness, how high they leave the trunk). Trunk, arms and the branches in the opening were measured in the picture
limbs = [([low(p) for p in pts], rad) for pts, rad in (
    ([(0.05, 0.66, 0.02), (0.205, 1.00, 0.05), (0.366, 1.14, 0.08), (0.49, 1.215, 0.10), (0.61, 1.27, 0.12), (0.77, 1.33, 0.16), (0.96, 1.41, 0.22), (1.10, 1.50, 0.26)], [0.19, 0.148, 0.115, 0.094, 0.075, 0.058, 0.047, 0.040]),      # right arm
    ([(0.64, 1.31, 0.12), (0.726, 1.52, 0.16), (0.794, 1.66, 0.24), (0.95, 2.00, 0.70)], [0.056, 0.047, 0.041, 0.034]),
    ([(0.00, 1.50, 0.06), (0.39, 1.78, 0.12), (0.54, 1.96, 0.28), (0.70, 2.26, 0.80)], [0.065, 0.054, 0.048, 0.038]),
    ([(-0.07, 0.66, 0.02), (-0.085, 1.03, 0.09), (-0.07, 1.24, 0.10), (-0.01, 1.55, 0.11), (0.07, 1.88, 0.13)], [0.21, 0.150, 0.140, 0.122, 0.100]),       # stem, with the branches in the opening
    ([(0.07, 1.86, 0.13), (-0.005, 2.05, 0.17), (-0.09, 2.21, 0.24), (-0.10, 2.46, 0.70)], [0.055, 0.046, 0.041, 0.034]),
    ([(0.08, 1.86, 0.13), (0.10, 2.05, 0.16), (0.11, 2.20, 0.22), (0.16, 2.60, 0.50)], [0.075, 0.066, 0.054, 0.040]),
    ([(0.10, 1.86, 0.13), (0.19, 2.05, 0.17), (0.25, 2.20, 0.24), (0.34, 2.44, 0.70)], [0.055, 0.044, 0.039, 0.034]),
    ([(-0.12, 0.66, 0.02), (-0.33, 1.00, 0.05), (-0.47, 1.11, 0.07), (-0.60, 1.19, 0.09), (-0.76, 1.28, 0.10), (-0.95, 1.35, 0.12), (-1.15, 1.43, 0.16), (-1.34, 1.80, 0.24)], [0.18, 0.122, 0.096, 0.076, 0.058, 0.051, 0.045, 0.036]),   # left arm
    ([(-0.78, 1.30, 0.10), (-0.825, 1.50, 0.16), (-0.87, 1.66, 0.28), (-0.80, 1.92, 0.80)], [0.050, 0.045, 0.039, 0.032]),
    ([(-0.04, 1.28, 0.08), (0.0, 1.44, 0.45), (0.03, 1.58, 0.80), (0.08, 1.72, 1.10)], [0.090, 0.070, 0.056, 0.042]),                                      # to the lobe before the trunk
    ([(0.05, 0.72, -0.08), (0.08, 0.96, -0.12), (0.22, 1.30, -0.38), (0.40, 1.56, -0.72), (0.46, 1.75, -1.02)], [0.17, 0.150, 0.105, 0.075, 0.052]),        # back
    ([(-0.12, 0.72, -0.08), (-0.14, 0.96, -0.12), (-0.28, 1.26, -0.42), (-0.50, 1.50, -0.74), (-0.66, 1.66, -0.96)], [0.17, 0.150, 0.105, 0.075, 0.055]))]
roots = [(np.radians(a + 2 * rng.normal()), L * (1 + 0.02 * rng.normal()), b, w, up) for a, L, b, w, up in
         ((12, 0.80, -0.05, 0.90, 0.5), (62, 1.02, 0.07, 1.06, 0.4), (125, 0.82, -0.05, 1.02, 0.4), (184, 0.98, 0.06, 1.08, 1.0), (244, 0.94, -0.07, 1.00, 0.6), (305, 0.96, 0.08, 1.02, 0.7))]
FOOT = np.array([-0.065, 0, 0])                                                 # the trunk stands a little left of the middle
# long furrows as (angle around the trunk, upper end, lower end, width, strength). They stay at their angle, so they run straight down from the fork and out along the roots and never meet
FURROWS = ((5, 0.98, -0.30, 0.017, 0.9), (24, 0.86, 0.02, 0.015, 0.7), (45, 1.02, 0.05, 0.018, 0.9), (57, 0.62, -0.50, 0.017, 0.8), (70, 0.80, -0.45, 0.018, 0.9), (93, 1.05, 0.15, 0.018, 1.0), (113, 0.78, -0.30, 0.018, 0.9), (131, 1.00, -0.35, 0.016, 0.8), (155, 0.85, 0.05, 0.019, 1.0),
           (178, 1.02, -0.35, 0.017, 0.9), (194, 0.72, -0.45, 0.017, 0.8), (216, 1.00, 0.08, 0.019, 1.0), (237, 0.76, -0.40, 0.017, 0.8), (252, 1.00, -0.35, 0.017, 0.9), (274, 1.04, 0.05, 0.019, 1.0), (298, 0.78, -0.45, 0.017, 0.8), (312, 1.00, -0.40, 0.018, 0.9), (338, 0.90, 0.06, 0.018, 0.9))


def grain(P):
    """The wood along its growth: angle around the trunk, distance from its axis, and the way down the trunk and out along a root, which goes on below zero."""
    x, z = P[:, 0] - FOOT[0], P[:, 2]
    r = np.hypot(x, z)
    return np.arctan2(z, x), r, P[:, 1] - 0.75 * np.maximum(r - 0.36, 0) * step(0.62, 0.30, P[:, 1])


def furrows(P):
    """Soft long furrows, 0 to 1, the thin raised ridge beside some of them, and broad gentle folds, -1 to 1."""
    a, r, s = grain(P)
    f, g = np.zeros(len(P), F32), np.zeros(len(P), F32)
    for k, (deg, hi, lo, wid, much) in enumerate(FURROWS):
        d = a - np.radians(deg) + 0.055 * noise(np.stack([s * 2.4, np.full(len(P), 7.3 * k), 0 * s], 1), 1.0, 5)
        d = (np.mod(d + np.pi, 2 * np.pi) - np.pi) * np.clip(r, 0.12, 0.60) / wid
        run = much * step(lo - 0.16, lo + 0.10, s) * step(hi + 0.10, hi - 0.16, s)
        f = np.maximum(f, run * np.exp(-0.5 * d * d))
        if k % 2:
            g = np.maximum(g, run * np.exp(-0.5 * ((d - 2.6) / 0.9) ** 2))
    return f, g, noise(np.stack([1.7 * np.cos(a), 1.7 * np.sin(a), 0.9 * s], 1), 1.0, 31)


def trunk_f(P):
    d = cone(P * np.array([1, 1, 1.10], F32), FOOT + [0, 0.05, 0], FOOT + [0, 0.80, 0], 0.318, 0.298)
    for pts, rad in limbs:
        d = smin(d, tube(P, pts, rad, 0.04), 0.030)
    for a, L, b, w, up in roots:
        dr, side = np.array([np.cos(a), 0, np.sin(a)]), np.array([-np.sin(a), 0, np.cos(a)])
        pts = [dr * r + side * b * t * t + [0, y, 0] + FOOT * (1 - t) for r, y, t in ((0.200, 0.80, 0), (0.258, 0.50 + 0.06 * up, 0), (0.350, 0.265 + 0.10 * up, 0.1), (0.490, 0.120 + 0.09 * up, 0.4), (0.650, 0.050 + 0.04 * up, 0.75), (L, 0.004, 1.1))]
        d = smin(d, tube(P, pts, np.array([0.085, 0.122, 0.142, 0.132, 0.106, 0.068]) * w, 0.03), 0.055)
    f, g, m = furrows(P)
    big = 1 - 0.6 * step(1.05, 1.40, P[:, 1] + 0.6 * drop)
    return d + (0.011 * f - 0.004 * g - 0.014 * m) * big


def trunk_paint(P, N):
    """Warm brown in one soft gradient, lighter on the left and darker on the right for those who stand before or behind the tree, with soft long furrows only a little darker than the wood beside them, moss on the front root."""
    a, r, s = grain(P)
    f, g, m = furrows(P)
    c = np.repeat(hexc('8c5f3c')[None], len(P), 0) * (1 + 0.05 * fbm(np.stack([3 * np.cos(a), 3 * np.sin(a), 1.2 * s], 1).astype(F32), 1.6, 3, 9)[:, None])
    low_ = step(1.25, 0.75, P[:, 1] + 0.6 * drop)
    c = c * (1 + low_ * (0.13 * -np.sin(2 * a) + 0.05 * m))[:, None]
    warm = (step(0.45, 0.10, P[:, 1]) * step(0.0, 0.7, N[:, 1] + 0.3))[:, None] * 0.35
    c = c * (1 - warm) + hexc('a5795a') * warm
    c = c * (1 - 0.17 * f * (0.5 + 0.5 * low_) + 0.10 * g * low_)[:, None]
    dark = (step(0.75, 1.10, P[:, 1] + 0.6 * drop) * 0.20 + step(0.42, 0.10, P[:, 1]) * step(0.44, 0.34, r) * 0.22)[:, None]
    c = c * (1 - dark)
    turn = np.abs(np.mod(a - roots[1][0] + np.pi, 2 * np.pi) - np.pi)
    moss = (step(0.34, 0.20, turn) * step(0.30, 0.42, r) * step(1.02, 0.80, r) * step(0.10, 0.55, N[:, 1] + 0.35 * fbm(P, 5.0, 2, 13)) * step(0.60, 0.30, P[:, 1]))[:, None] * 0.75
    c = c * (1 - moss) + hexc('67662a') * moss
    up = step(1.20, 1.85, P[:, 1] + drop)[:, None] * 0.50
    return c * (1 - up) + hexc('4d3019') * up


def region(P):
    """The trunk, a limb or a root: each gets places of its own in the texture, so that a root never lies over the foot of the trunk behind it."""
    a, r, s = grain(P)
    turn = np.stack([np.abs(np.mod(a - q[0] + np.pi, 2 * np.pi) - np.pi) for q in roots])
    limb = np.argmin(np.stack([tube(P, pts, rad, 0.04) for pts, rad in limbs]), 0)
    return np.where((P[:, 1] < 0.50) & (r > 0.36), 1 + turn.argmin(0), np.where(P[:, 1] + 0.6 * drop > 1.12, 20 + limb, 0))


wood = [Part('wood', trunk_f, (-1.50, -0.08, -1.20), (1.36, 2.76, 1.28), 0.0170, 8000, trunk_paint, keep=lambda V: V[:, 1] > -0.03, group=region)]


def make_wood():
    build(wood, log=lambda s: print(f'{time.time() - t0:5.1f}s', s))
    FW = union(wood)

    def FA(P):
        d = np.minimum(FW(P), ellipsoid(P, *HEART))
        for c, r in zip(MID, RAD):
            d = np.minimum(d, ellipsoid(P, c, r * np.array([1, FLAT, 1])))
        return d
    shade(wood, FA, reach=0.34, n=20, steps=5, ground=0.0)


cached(section(__file__, '# crown', '# leaves') + f'{seed} {drop}', wood, make_wood)

# leaves
B = Bunch()
CROWN = low((0, 1.70, 0))
TOP = MID[:, 1].max()


def oval_leaf(na, wide=0.54):
    """A plump leaf, a smooth pointed oval, that lies on a ball: along 0 (base) to 1 (tip), side -1 to 1, lift over the ball in radii, ridge 0 to 1, triangles."""
    al, sd, up, top = [0.0], [0.0], [-0.05], [0.0]
    for i in range(1, na):
        t = (1 - np.cos(np.pi * i / na)) / 2
        w = max(0.0, 1 - ((wide - t) / wide) ** 2.4) ** (1 / 2.4) if t < wide else max(0.0, 1 - ((t - wide) / (1 - wide)) ** 2) ** 0.62
        for u in (-1, 0, 1):
            al.append(t)
            sd.append(u * w)
            up.append(-0.05 * (1 - t) ** 3 + 0.03 * np.sin(np.pi * min(t * 0.84, 1.0)))
            top.append(w if u == 0 else 0.0)
    al.append(1.0)
    sd.append(0.0)
    up.append(0.01)
    top.append(0.0)
    T = [[0, 1, 2], [0, 2, 3]]
    for i in range(na - 2):
        p = 1 + 3 * i
        for k in (0, 1):
            T += [[p + k, p + k + 3, p + k + 1], [p + k + 1, p + k + 3, p + k + 4]]
    e = 1 + 3 * (na - 2)
    T += [[e, e + 3, e + 1], [e + 1, e + 3, e + 2]]
    return np.array(al), np.array(sd), np.array(up), np.array(top), np.array(T)


def ico(n):
    """Points and triangles of a round ball of radius 1, every triangle of the twenty cut in four n times."""
    a = (1 + 5 ** 0.5) / 2
    V = [np.array(v, float) / np.hypot(1, a) for v in ((-1, a, 0), (1, a, 0), (-1, -a, 0), (1, -a, 0), (0, -1, a), (0, 1, a), (0, -1, -a), (0, 1, -a), (a, 0, -1), (a, 0, 1), (-a, 0, -1), (-a, 0, 1))]
    T = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(n):
        mid, W = {}, []

        def half(i, j):
            k = (min(i, j), max(i, j))
            if k not in mid:
                m = V[i] + V[j]
                V.append(m / np.linalg.norm(m))
                mid[k] = len(V) - 1
            return mid[k]
        for a_, b_, c_ in T:
            x, y, z = half(a_, b_), half(b_, c_), half(c_, a_)
            W += [(a_, x, z), (b_, y, x), (c_, z, y), (x, y, z)]
        T = W
    return np.array(V), np.array(T)


LOOK = np.array([[np.cos(e) * np.sin(a), np.sin(e), np.cos(e) * np.cos(a)] for e, n in ((-0.10, 16), (0.18, 20), (0.42, 20), (0.70, 14), (1.10, 8)) for a in 2 * np.pi * (np.arange(n) + 0.5 * (n % 4 == 0)) / n])


def open_to(P, own):
    """The share of the lines of sight, 0 to 1, on which somebody who walks around the tree sees each point: a line counts when it passes all balls."""
    free, R2 = np.zeros(len(P)), np.where(np.arange(len(RAD)) == own, 0.72, 0.94) ** 2 * RAD ** 2
    for v in LOOK:
        w = v * ROUND / np.linalg.norm(v * ROUND)
        q = (P[:, None] - MID[None]) * ROUND
        b = q @ w
        D = b * b - (q * q).sum(2) + R2[None]
        free += ~((D > 0) & (np.sqrt(np.maximum(D, 0)) - b > 0)).any(1)
    return free / len(LOOK)


def dim(P, N, own):
    """Soft contact shade, 0 none to 1 dark: how much of the view of each point the neighbouring balls take."""
    v = np.ones(len(P))
    for j in np.flatnonzero(np.linalg.norm((MID - MID[own]) * ROUND, axis=1) < 1.0):
        if j != own:
            d = (MID[j] - P) * ROUND
            L = np.linalg.norm(d, axis=1)
            v *= 1 - 0.80 * np.clip((N * d).sum(1) / L + 0.15, 0, 1) * np.minimum(1, (RAD[j] / L) ** 2) * (0.75 + 0.25 * np.clip(d[:, 1] / L, -1, 1))
    return 1 - v


UPW = np.array([0.0, 1.0, 0.0])
OWN, FAR, UP = 0.24, 0.26, 0.04                                                 # normals: share of the single leaf, share of the whole crown (balls on the far side of the sun stay dark at every turn), a little more light from above


def put_leaf(P, T, d, u, v, own):
    """Adds one piece on ball number own. d: directions from the middle of the ball, u: tone from 0 blue-green shade to 1 yellow light, v: 1 open to 0 deep between the leaves. The light runs over the ball as a whole, the single leaf only shows as a soft crease."""
    f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    if (f * d[T].mean(1)).sum() < 0:
        T, f = T[:, ::-1], -f
    n = np.zeros_like(P)
    for q in range(3):
        np.add.at(n, T[:, q], f)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    e = d * ROUND
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    w = P - CROWN
    w /= np.linalg.norm(w, axis=1, keepdims=True)
    n = OWN * n + (1 - OWN) * ((1 - FAR) * e + FAR * w) + [0, UP, 0]
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    if own < len(BALLS):
        v = v * (1 - 0.82 * dim(P, e, own))
    B.add(P, n, T, np.stack([np.clip(u, 0.02, 0.98), np.clip(v, 0.02, 0.98)], 1))


def light_of(i):
    """Where the painted light of ball i sits: on the face it shows to those who look from before or behind (the balls at the sides turn half towards them), a little to their left and up. Level direction and the whole direction."""
    o = (MID[i] - low((0, 1.85, 0))) / [1.42, 1, 1.22]
    a = np.arctan2(o[0], o[2]) if np.hypot(o[0], o[2]) > 0.15 else 0.0
    b = 0.0 if -2.0 < a < 1.9 else np.pi * np.sign(a)
    a = b + 0.45 * (a - b) - 0.38
    return a, unit(0.74 * np.array([np.sin(a), 0, np.cos(a)]) + 0.62 * UPW)


LEAF, CORE = {n: oval_leaf(n) for n in (4, 5, 6, 7)}, ico(1)


def pompon(i):
    """One painted leaf ball. The leaves lie in a spiral around an axis that leans towards the viewer, like the scales of a cone, the upper always over the lower: small plump ones around the axis, larger ones below. Only the lowest two rows hang free, 10 to 30 degrees off the ball, so that the lower outline is made of leaf tips. Whether a leaf is light or dark is decided leaf by leaf, by its direction to the light and a little chance."""
    c, s, far = MID[i], RAD[i], i >= len(BALLS)
    way, sun = light_of(i)
    lean, turn = np.radians(rng.uniform(22, 42)), way + 0.45 * rng.uniform(-1, 1)
    ax = np.cos(lean) * UPW + np.sin(lean) * np.array([np.sin(turn), 0, np.cos(turn)])
    sq = [1, FLAT, 1] * (1 + [0.05, 0.08, 0.05] * np.clip(rng.normal(size=3), -1.5, 1.5))
    lit, deep = TONE[i]
    side = -(c[0] - CROWN[0]) * (1 if np.cos(way) > 0 else -1)                  # to the left, for those who look at this side of the tree
    warm = 0.42 * np.clip(0.42 + 0.60 * (c[1] - CROWN[1] - 0.5) + 0.38 * side, 0, 1)      # the shade is warm olive at the top and on the left, deep green low on the right
    V, T = CORE
    P = c + V * np.where(V[:, 1:2] < 0, [0.80, 0.52, 0.80], 0.84) * s * sq
    put_leaf(P, T[open_to(c + V[T].mean(1) * s * sq * 0.84, i) > 0.01], V, np.full(len(V), 0.10 + 0.5 * warm), 0.30 * deep + (0.68 - 0.30 * deep) * step(-0.1, 0.8, V[:, 1]), i)          # dark below, like a shaded leaf on top
    F = frame(ax, (0.3, 0, 1) if abs(ax[1]) > 0.95 else (0, 1, 0))
    cz, az = np.cos(0.10), rng.random() * 6.28
    while True:
        pol = np.arccos(cz)
        g = np.clip((pol - 0.25) / 0.95, 0, 1)
        long = (0.84 + 0.20 * g if far else 0.46 + 0.36 * g ** 1.2) * (0.270 / s) ** 0.60
        cz -= PACK * long * long / SLIM / (2 * np.pi)
        if cz < np.cos(2.45):
            break
        big = 1 + 0.16 * rng.uniform(-1, 1)
        az += 2.399963                                                          # golden angle: every leaf lies over the gap between two others
        p, turned = pol + 0.05 * rng.normal(), 0.18 * rng.normal()
        e = np.cos(p) * ax + np.sin(p) * (np.cos(az + turned) * F[:, 0] + np.sin(az + turned) * F[:, 2])
        psi = np.arccos(np.clip(e[1], -1, 1))                                   # from straight up
        if psi > 1.84:
            continue
        hang = step(1.20, 1.55, psi)
        t1 = (1 - hang) * unit(e * np.cos(p) - ax) + hang * unit(e * np.cos(psi) - UPW)
        t1 = unit(t1 - e * (t1 @ e))
        t2 = np.cross(e, t1)
        a = (0.24 - 0.10 * hang) * rng.normal()
        t1, t2 = np.cos(a) * t1 + np.sin(a) * t2, np.cos(a) * t2 - np.sin(a) * t1
        o = open_to(c + e[None] * 0.96 * s * sq, i)[0]
        al, sd, up, top, T = LEAF[4 if far or o < 0.15 else 5 if o < 0.28 or long < 0.60 else 7 if c[2] > 0.3 else 6]    # finer where many can see it
        slim = SLIM + 0.16 * hang
        up = up * big + 0.42 * top * long * big / slim / 2
        x, y = (al - 0.46) * long * big, sd * long * big / slim / 2
        h = np.maximum(np.hypot(x, y), 1e-6)
        d = np.cos(h)[:, None] * e + (np.sin(h) / h)[:, None] * (x[:, None] * t1 + y[:, None] * t2)
        r = 0.900 - 0.040 * p + 0.050 * (al - 0.5) + up + 0.012 * rng.normal()
        P = d * r[:, None]
        if hang > 0:                                                            # straight from its base, tilted off the ball
            off = np.radians(10 + 20 * step(1.1, 1.9, psi) + 5 * rng.uniform(-1, 1))
            q = np.cos(0.46 * long * big) * e - np.sin(0.46 * long * big) * t1
            along, nor = np.cos(off) * t1 + np.sin(off) * e, np.cos(off) * e - np.sin(off) * t1
            P = (1 - hang) * P + hang * (q * 0.80 + (al * long * big)[:, None] * along + y[:, None] * t2 + (1.2 * up + 0.05 * np.sin(np.pi * al))[:, None] * nor)
        P = c + P * s * sq
        m = np.arange(2, len(P), 2)
        if open_to(P[m] + d[m] * 0.01, i).mean() < 0.055:                       # hardly anybody can see it
            continue
        crease = np.clip(1 - al / 0.72, 0, 1) ** 1.3
        w = 0.65 * (d @ sun) + 0.35 * (e @ sun)                                 # the light runs over the ball as a whole, the single leaf adds little
        key = w / 0.62 + 1.10 * (al - 0.68) + 0.10 * np.clip(rng.normal(), -1.8, 1.8)      # brightest at the tip, so that every leaf stands out from the next
        u, v = glow(key - lit / 0.62, 0.10 * (al - 0.55) + 0.05 * (1 - sd * sd), warm, deep)
        v = v * (0.95 + 0.04 * np.clip(rng.normal(), -2, 2) - (0.40 + 0.10 * hang) * crease - (0.22 - 0.28 * hang) * sd * sd * (1.15 - al)) * (0.42 + 0.58 * step(-0.80, 0.30, w))
        put_leaf(P, T, unit(d - 0.35 * hang * al[:, None] * UPW), u, v, i)


def glow(key, ridge, warm, deep):
    """Tone and openness of a leaf from how far it is turned to the light: either lit or not, with few in between, lighter towards its tip and along its middle. warm: tone of the leaves without light, deep: how open, that is how light, they are. Lit leaves are always bright."""
    g = 0.5 + 0.5 * np.tanh(2.0 * key)
    u = warm + (1 - warm) * g
    return u + ridge * (0.4 + u), deep + (1 - deep) * g


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


PACK, SLIM = 0.63, 1.30                                                         # how much of its own size a leaf leaves open to the next, how much longer than wide it is
# tone of every ball after the painting: how far down its light reaches (higher is less), how light its leaves without light are. First the outer balls, then the inner ones
TONE = [(0.30, 1.00), (0.30, 1.00), (0.79, 1.00), (0.30, 1.00), (0.30, 0.40), (0.52, 1.00), (0.71, 0.83), (0.30, 1.00), (0.81, 1.00), (0.30, 1.00), (0.76, 0.90), (0.30, 1.00), (1.04, 1.00),
        (0.93, 0.40), (0.98, 0.72), (0.75, 0.72), (0.30, 0.80), (0.32, 0.64), (0.50, 0.45), (0.80, 0.45), (0.48, 0.50), (0.50, 0.50), (0.62, 0.55), (0.91, 0.40), (0.90, 0.40), (0.42, 0.90),
        (1.05, 0.86), (1.05, 1.00), (0.48, 0.40), (0.82, 1.00), (1.05, 0.97), (0.68, 1.00), (1.05, 0.40), (0.81, 0.40), (0.93, 0.51), (0.75, 0.72), (0.87, 0.63), (0.82, 0.40), (0.69, 0.42),
        (1.05, 0.40), (1.05, 0.40), (1.05, 0.62), (0.30, 0.40), (0.63, 1.00), (0.76, 0.40), (0.93, 0.53), (0.85, 0.53), (0.61, 0.40), (1.05, 1.00), (0.76, 0.40), (1.00, 0.40), (0.68, 0.47),
        (1.05, 0.40), (0.86, 0.40), (0.43, 1.00), (0.30, 0.80), (0.48, 0.71), (0.30, 1.00), (0.70, 1.00), (1.05, 1.00), (0.98, 1.00), (0.62, 0.67), (0.96, 0.61), (0.52, 0.40), (0.48, 0.45),
        (0.30, 1.00)]
INSIDE = [(0.55, 0.61), (1.05, 0.40), (0.74, 0.40), (0.84, 0.40), (0.69, 0.40), (1.05, 0.40), (0.95, 0.55), (0.30, 1.00), (0.30, 0.40), (0.95, 0.55), (0.95, 0.55), (0.95, 0.55), (0.53, 0.40),
          (1.05, 0.40), (0.52, 0.80), (0.38, 0.40), (0.95, 0.55), (0.30, 1.00), (1.05, 0.40), (0.30, 1.00), (1.05, 0.40), (1.05, 0.40), (1.05, 1.00), (1.05, 0.83), (1.30, 0.78), (1.05, 0.40),
          (1.05, 0.40), (0.93, 0.49), (0.95, 0.55), (0.95, 0.55), (0.95, 0.55), (0.30, 1.00), (0.95, 0.55), (0.95, 0.55)]
TONE = TONE + [(0.55, 0.55)] * (len(BALLS) - len(TONE)) + INSIDE + [(0.95, 0.55)] * (len(INNER) - len(INSIDE))
V, T = ico(2)
P = HEART[0] + V * HEART[1]
T = T[open_to(P[T].mean(1), None) > 0]
B.add(P, V, T, np.stack([np.full(len(V), 0.10), np.full(len(V), 0.12)], 1))
for i in range(len(MID)):
    pompon(i)
pal = palette([(0.0, '0d160a', '1c210a', '22230c'), (0.25, '314c27', '687730', '76863e'), (0.5, '385d37', '738636', 'dbdd40'), (0.75, '4d7a4f', '9eb141', 'f7f767'), (1.0, '6e9a58', 'a4b345', 'f7f775')])
nt, V = save_plant(out, 'oak', B, pal, wood)
print(f'{time.time() - t0:5.1f}s', len(BALLS), '+', len(INNER), 'balls,', nt, 'triangles, height', round(float(V[:, 1].max()), 2), 'width', np.round(V.max(0) - V.min(0), 2))
