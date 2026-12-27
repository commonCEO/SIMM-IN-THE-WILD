"""Pine after the painting: a small pointed cap and five tiers of separate sprays. A spray hangs from the trunk like a mitten: a thick wrist,
one smooth body, and only its outer third splits into plump round fingers of different length. Dark inside, a free stout trunk.
Run: python3 build_pine.py <out.glb> [seed]"""
import sys, time
from clay import *
from foliage import *

out = sys.argv[1]
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 5
tall = 'tall' in sys.argv[3:]                       # one more tier near the ground: the pine at the right edge of the painting
t0 = time.time()
rng = np.random.default_rng(seed)

# hands
# Every spray is 1 long and woven like a glove: the edges of the mesh follow the fingers and the grooves between them, so a few
# triangles give a smooth plump shape. It is an open shell: nobody sees it from below, only the round finger ends are closed.
# main: where the main finger leaves the body, middle of its round end, radius, how much of it stands free. pairs from the tip back to
# the trunk: where the finger starts on the spine, middle of its round end along and sideways, height of that above the end of the main
# finger, radius, free length. wrist: radius of the thick stem at the trunk. odd: how much the fingers differ. stubs: short ones that lie in the notches. nc: quads across a finger.
# Under every notch hangs a dark finger of the second row, so the hem of a spray is closed.
# BIG: a pointed spray, its middle finger hangs lowest (in front). SIDE: fingers that hang in a row (left and right). GLOW: how fresh the fingers are, from the middle one outwards
BIG = dict(main=(0.66, 0.940, 0.068, 0.160), pairs=((0.58, 0.820, 0.114, 0.060, 0.047, 0.105), (0.45, 0.695, 0.190, 0.098, 0.050, 0.100), (0.30, 0.555, 0.236, 0.140, 0.050, 0.090), (0.14, 0.415, 0.244, 0.188, 0.046, 0.075)), wrist=0.080, odd=1.3, stubs=0, nc=(8, 8, 6, 6, 6))
SIDE = dict(main=(0.66, 0.940, 0.068, 0.150), pairs=((0.58, 0.836, 0.118, 0.030, 0.047, 0.105), (0.45, 0.710, 0.198, 0.036, 0.050, 0.104), (0.30, 0.568, 0.242, 0.062, 0.050, 0.094), (0.14, 0.420, 0.246, 0.112, 0.046, 0.075)), wrist=0.080, odd=1.3, stubs=0, nc=(8, 8, 6, 6, 6))
MID = dict(main=(0.62, 0.930, 0.078, 0.160), pairs=((0.54, 0.800, 0.138, 0.046, 0.064, 0.105), (0.41, 0.670, 0.220, 0.068, 0.067, 0.105), (0.25, 0.515, 0.256, 0.108, 0.064, 0.095)), wrist=0.100, odd=1.1, stubs=0, nc=(8, 6, 6, 6))
TOP = dict(main=(0.52, 0.900, 0.110, 0.200), pairs=((0.42, 0.725, 0.235, 0.040, 0.095, 0.150), (0.20, 0.490, 0.315, 0.085, 0.092, 0.125)), wrist=0.130, odd=1.0, stubs=0, nc=(8, 6, 6))
GLOW = (1.0, 0.80, 0.62, 0.52, 0.46)

def spine(x):
    """Down by 41 degrees at the trunk, by 17 at the tip."""
    return -0.86 * x + 0.28 * x * x


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


class Weave:
    """Points with a name are shared by the fingers that touch there. Each point knows its place: along (0 spine, 1 finger end), across a finger (0 back, 1 groove)."""

    def __init__(self):
        self.P, self.at, self.ac, self.gl, self.T, self.key, self.g = [], [], [], [], [], {}, 1.0

    def pt(self, p, along, across, key=None):
        if key is not None and key in self.key:
            return self.key[key]
        self.P.append(np.asarray(p, float))
        self.at.append(along)
        self.ac.append(across)
        self.gl.append(self.g)
        if key is not None:
            self.key[key] = len(self.P) - 1
        return len(self.P) - 1

    def strip(self, rows, whole=False):
        """Triangles between rows of points, the outside up; a row of one point is the middle of a fan."""
        T = []
        for A, C in zip(rows, rows[1:]):
            for c in range(max(len(A), len(C)) - 1):
                a0, a1 = (A[c], A[c + 1]) if len(A) > 1 else (A[0], A[0])
                b0, b1 = (C[c], C[c + 1]) if len(C) > 1 else (C[0], C[0])
                T += [t for t in ((a0, b0, a1), (a1, b0, b1)) if len(set(t)) == 3]
        V, T = np.array(self.P), np.array(T)
        top = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])[:None if whole else len(rows[1]), 1].sum()
        self.T += (T if top > 0 else T[:, ::-1]).tolist()

    def done(self):
        V, T = np.array(self.P), np.array(self.T)
        f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
        N = np.zeros_like(V)
        for k in range(3):
            np.add.at(N, T[:, k], f)
        return V, unit(N), T, np.array(self.at), np.array(self.ac), np.array(self.gl)


ROWS = np.array([0.0, 0.40, 0.68, 0.86, 1.0])        # rows of the body, from the spine to the notch between two fingers
RING = {8: np.radians([-180, -118, -76, -38, 0, 38, 76, 118, 180]), 6: np.radians([-180, -106, -52, 0, 52, 106, 180]), 4: np.radians([-125, -58, 0, 58, 125])}
ENDS = ((0.45, 0.92, 0.0), (1.0, 0.74, 0.0), (1.0, 0.58, 0.50), (1.0, 0.31, 0.80))     # rings of the free finger: share of the free length, width, how far round the end
ROUND = ((0.45, 0.94, 0.0), (1.0, 0.82, 0.0), (1.0, 0.71, 0.42), (1.0, 0.50, 0.72), (1.0, 0.24, 0.90))     # the same for the main finger


class Mitten:
    def __init__(self, name, k, kind):
        ncs = kind['nc']
        r = np.random.default_rng(100 + k)
        self.name = name
        b0, xe, re, free0 = kind['main']
        ye = spine(xe) - 0.020
        pairs, last, odd = kind['pairs'], len(kind['pairs']) - 1, kind['odd']
        W = Weave()

        def some(s):
            return float(np.clip(r.normal(), -1.4, 1.4)) * s * odd
        re = re * (1 + some(0.05))
        px = [0.0] + [p[1] for p in pairs][::-1] + [xe, xe + 0.2]
        pz = [pairs[-1][2] * 0.85] + [p[2] for p in pairs][::-1] + [0.08, 0.08]
        pd = [spine(p[1]) - (ye + p[3]) for p in pairs][::-1]
        pd = [pd[0] * 0.9] + pd + [0.0, 0.0]
        bump = r.random((3, 2)) * 6.28

        def sheet(x, z):
            """The curved sheet in which all fingers lie: a broad, slightly bumpy back along the spine that falls faster towards the rim."""
            belly = 0.034 * np.exp(-((x - 0.46) / 0.24) ** 2 - (z / 0.15) ** 2)
            wave = 0.0045 * (np.sin(17 * x + bump[0, 0]) * np.sin(21 * z + bump[0, 1]) + np.sin(26 * x + 15 * z + bump[1, 0]) + np.sin(-22 * x + 24 * z + bump[1, 1])) * np.clip(x / 0.3, 0, 1)
            return spine(x) + belly + wave - np.interp(x, px, pd) * np.clip(np.abs(z) / np.interp(x, px, pz), 0, 1.3) ** 2.0

        def thick(x):
            return float(np.interp(x, [0, 0.3, b0, xe], [0.050, 0.058, 0.062, re]))
        x0 = [p[0] for p in pairs]
        stations = [b0] + [(p + q) / 2 for p, q in zip(x0, x0[1:])] + [0.0]
        zoff = some(0.026)

        def midm(x):
            """Middle line of the main finger."""
            q = np.clip((x - b0) / (xe - b0), 0, 1)
            return np.array([x, float(sheet(x, 0.0)) - 0.020 * max(q - 0.4, 0) ** 2 / 0.36, zoff * q ** 2])
        notch = xe - free0
        xs = b0 + (notch - b0) * ROWS
        first = {}

        def ridge(x):
            """Half width of the ridge that runs along the whole spine into the main finger; the side fingers grow out of its flanks."""
            return float(np.interp(x, [0, 0.25, b0, notch], [0.50, 0.70, 0.90, 0.94])) * re

        def row(top, e, along, t, keys, nc):
            """One row of the body across a finger: flat on the body, nearly half a tube at the notch."""
            pm, out_ = np.radians(lerp(20, 82, step(0.35, 1.0, t))), []
            for c in range(nc + 1):
                s = c / nc * 2 - 1
                g = e[0] if s < 0 else e[1]
                q, h = np.sin(abs(s) * pm) / np.sin(pm), (np.cos(abs(s) * pm) - np.cos(pm)) / (1 - np.cos(pm))
                p = lerp(top, g, q)
                p[1] = lerp(g[1], top[1], h)
                out_.append(W.pt(p, along, abs(s), (keys[0] if s < 0 else keys[1]) if abs(s) == 1 else None))
            return out_

        def ends(line, u0, rad, along, rings=ENDS, ring=RING[8], W=W):
            """The free end of a finger. line(u) gives its middle, u0 is where it leaves the body."""
            rows, n1 = [], len(ring) - 1
            for share, fat, end in rings + ((1.0, 0.0, 1.0),):
                u = lerp(u0, 1.0, share)
                m = line(u)
                a = unit(line(min(u + 0.03, 1.0)) - line(min(u + 0.03, 1.0) - 0.06))
                n = unit(np.array([0, 1.0, 0]) - a * a[1])
                w = unit(np.cross(a, n))
                m = m + a * rad * end
                if fat == 0:
                    rows.append([W.pt(m, along(1.0) + 0.1, 0.3)])
                else:
                    rows.append([W.pt(m + rad * fat * (np.cos(th) * n + np.sin(th) * w), along(share) + 0.1 * end, abs(c / n1 * 2 - 1)) for c, th in enumerate(ring)])
            return rows
        cuts, lows = [], []
        for side in (1, -1):
            F, uf = [], []
            for p in pairs:
                g = 1 + some(0.10)                                    # longer or shorter as a whole
                F.append((p[0], p[0] + (p[1] - p[0]) * g, side * p[2] * (1 + 0.5 * (g - 1) + some(0.03)), p[3] - 0.04 * (g - 1) + some(0.012), p[4] * (1 + some(0.11))))
                uf.append(1 - p[5] * (1 + some(0.22)) / np.hypot(F[-1][1] - F[-1][0], F[-1][2]))

            def mid(j, u):
                """Middle line of a side finger: it leaves the spine at a narrow angle, turns outwards and hangs at its end."""
                A, C = np.array([F[j][0], side * ridge(F[j][0])]), np.array([F[j][1], F[j][2]])
                M = A + (C - A) * [0.55, 0.42]
                q = (1 - u) ** 2 * A + 2 * u * (1 - u) * M + u * u * C
                return np.array([q[0], sheet(q[0], q[1]) + (F[j][3] - pairs[j][3]) * u ** 2 - 0.024 * max(u - 0.5, 0) ** 2 / 0.25, q[1]])

            def cut(j, t):
                """The groove between finger j and the next one towards the trunk; -1: between the main finger and the first. It opens only in the outer third."""
                if j < 0:
                    q = mid(0, lerp(0, uf[0] + 0.05, t))
                    x, z, rr = lerp(xs[0] + (xs[-1] - xs[0]) * t, q[0] + 0.03, t * 0.5), side * ridge(xs[0] + (xs[-1] - xs[0]) * t), (re + F[0][4]) / 2
                else:
                    q = (mid(j, uf[j] * t) + mid(j + 1, uf[j + 1] * t)) / 2
                    x, z, rr = q[0], q[2], (F[j][4] + F[j + 1][4]) / 2
                return np.array([x, sheet(x, z) + lerp(thick(x), rr, t) - 0.95 * rr * step(0.45, 1.05, t), z])

            def rear(t):
                """The free edge of the last finger towards the trunk, bent under."""
                p = mid(last, uf[last] * t)
                return p + [-0.08 * (1 - t) - F[last][4] * 0.55 * t, thick(p[0]) * (1 - t) - F[last][4] * 0.5 * t, side * F[last][4] * 0.75 * t]
            first[side] = [cut(-1, t) for t in ROWS]
            for j in range(last + 1):
                rows, nc = [], ncs[j + 1]
                W.g = GLOW[j + 1] + some(0.09)
                for k, t in enumerate(ROWS):
                    if k == 0:
                        xx = [lerp(F[j][0], stations[j] if c < nc / 2 else stations[j + 1], abs(c / nc * 2 - 1)) for c in range(nc + 1)]
                        rows.append([W.pt([x, sheet(x, ridge(x)) + 0.80 * thick(x), side * ridge(x)], 0.0, abs(c / nc * 2 - 1), ('s', side, round(float(x), 5))) for c, x in enumerate(xx)])
                        continue
                    u = uf[j] * t
                    a = unit(mid(j, u + 0.03) - mid(j, u - 0.03 if u > 0.03 else 0))
                    n = unit(lerp(np.array([0, 1.0, 0]), unit(np.array([0, 1.0, 0]) - a * a[1]), step(0.4, 1.0, t)))
                    m = mid(j, u)
                    rows.append(row(m + n * lerp(thick(m[0]), F[j][4], t), (cut(j - 1, t), cut(j, t) if j < last else rear(t)), u, t, (('g', side, j - 1, k), ('g', side, j, k)), nc))
                tip = ends(lambda u: mid(j, u), uf[j], F[j][4], lambda s: lerp(uf[j], 1.0, s), ring=RING[nc])
                m = np.array([W.P[i] for i in tip[0]])
                if np.linalg.norm(m[2] - W.P[rows[-1][0]]) > np.linalg.norm(m[-3] - W.P[rows[-1][0]]):      # the same side first as in the body
                    tip = [q[::-1] for q in tip]
                W.strip(rows + tip)
            for j in range(-1, last):
                a, c = cut(j, 0.30), cut(j, 0.97)
                d = unit((c - cut(j, 0.86)) * [1, 0.6, 1])
                big = re if j < 0 else F[j][4]
                cuts.append((r.random() + (0 if j < 2 else 1), a + [0, -0.030, 0], c - d * (0.010 + 0.03 * r.random()) + [0, big * 0.66, 0], (F[j + 1][4] + 0.050) / 2))
                free = (free0 if j < 0 else pairs[j][5]) * 0.5 + pairs[j + 1][5] * 0.5
                rad = (big + F[j + 1][4]) / 2 * 0.92
                e = unit(cut(j, 1.0) - cut(j, 0.80))
                lows.append((cut(j, 0.62) + [0, -1.05 * rad, 0], cut(j, 1.0) + [0, -1.22 * rad, 0], cut(j, 1.0) + e * free * (0.70 + some(0.12)) + [0, -1.10 * rad, 0], rad))
        rows = []
        W.g = GLOW[0]
        for x in sorted(k[2] for k in W.key if k[0] == 's' and k[1] == 1):                              # the ridge along the spine
            keys = ('s', 1, x), ('s', -1, x)
            rows.append(row(np.array([x, float(sheet(x, 0.0)) + 1.12 * thick(x), 0.0]), [W.P[W.key[k]] for k in keys], 0.45 * x / b0, 0.0, keys, ncs[0]))
        for k, t in enumerate(ROWS[1:], 1):
            rows.append(row(midm(xs[k]) + [0, thick(xs[k]), 0], (first[1][k], first[-1][k]), 0.45 + 0.25 * t, t, (('g', 1, -1, k), ('g', -1, -1, k)), ncs[0]))
        tip = ends(lambda u: midm(u * xe), notch / xe, re, lambda s: lerp(0.70, 1.0, s), ROUND, RING[ncs[0]])
        if W.P[tip[0][2]][2] < 0:
            tip = [q[::-1] for q in tip]
        W.strip(rows + tip)
        for _, a, c, rad in sorted(cuts, key=lambda q: q[0])[:kind['stubs']]:                          # short stubs that grow out of the body and end over a notch
            m = (a + c) / 2 + [0, 0.016, 0]
            W.g = 1.5                                                 # marks a bud
            line = lambda u: (1 - u) ** 2 * a + 2 * u * (1 - u) * m + u * u * c
            tip = ends(line, 0.0, rad * 0.62, lambda s: lerp(0.35, 0.96, s), ((0.42, 0.90, 0.0), (0.80, 1.0, 0.0), (1.0, 0.92, 0.30), (1.0, 0.56, 0.82)), np.radians([-130, -80, -40, 0, 40, 80, 130]))
            W.strip([[W.pt(a, 0.30, 0.6)]] + tip, True)
        rows = []                                                     # the thick wrist
        for x, rad in ((-0.03, 1.05), (0.12, 1.0), (0.26, 0.86), (0.40, 0.50)):
            rows.append([W.pt([x, spine(x) + 0.046 - kind['wrist'] * rad * (1 - np.cos(th)), kind['wrist'] * rad * np.sin(th)], 0.0, 0.25 + 0.5 * abs(c / 3 - 1)) for c, th in enumerate(np.radians([-125, -80, -40, 0, 40, 80, 125]))])
        W.strip(rows)
        self.V, self.N, self.T, self.t, self.a, self.g = W.done()
        U = Weave()                                                   # the second row
        for a, m, c, rad in lows:
            line = lambda u: (1 - u) ** 2 * a + 2 * u * (1 - u) * (2 * m - (a + c) / 2) + u * u * c
            U.strip(ends(line, 0.0, rad, lambda s: s, ((0.0, 0.45, 0.0), (0.55, 1.0, 0.0), (1.0, 0.94, 0.0), (1.0, 0.62, 0.72)), RING[4], U))
        self.low = U.done()


HANDS = [Mitten(f'big{k}', k, BIG) for k in range(3)] + [Mitten(f'side{k}', 30 + k, SIDE) for k in range(3)] + [Mitten(f'mid{k}', 10 + k, MID) for k in range(3)] + [Mitten(f'top{k}', 20 + k, TOP) for k in range(2)]
BIGS, SIDES, MIDS, TOPS = [0, 1, 2], [3, 4, 5], [6, 7, 8], [9, 10]

# tree
H = 3.20
B = Bunch()
# height of the ring at the trunk; its sprays: direction in degrees (0 = front, 90 = right), reach, lift, slope added in degrees.
# Seen from the front they stand as in the painting. Neighbours differ in height and length, so no tier has a straight hem.
tiers = [
    (2.935, [(-84, 0.392, 0, 4), (9, 0.350, 0, 6), (86, 0.392, 0, 4), (156, 0.38, 0, 4), (218, 0.385, 0, 5)]),
    (2.680, [(-88, 0.665, 0, 5), (-32, 0.63, -0.02, 7), (22, 0.60, 0.0, 6), (80, 0.655, 0, 5), (143, 0.65, 0.03, 5), (206, 0.67, 0, 5), (-5, 0.44, 0.075, 5)]),
    (2.290, [(-84, 0.925, 0, 0), (-7, 0.79, 0.12, 0), (30, 0.88, -0.02, 2), (87, 0.905, 0, 0), (148, 0.89, 0.07, 0), (209, 0.94, 0, 0)]),
    (1.935, [(-86, 1.150, 0, 0), (-19, 1.00, 0.14, 0), (36, 1.11, -0.02, 2), (88, 1.130, 0, 0), (151, 1.14, 0.08, 0), (204, 1.215, 0, 0)]),
    (1.350, [(-74, 1.040, 0, 2), (-8, 0.92, 0.13, 1), (41, 1.03, -0.02, 3), (90, 1.00, 0.02, 2), (146, 1.01, 0.08, 1), (211, 1.08, 0, 2)])]
if tall:
    tiers.append((0.80, [(-80, 1.17, 0, 2), (-16, 1.02, 0.12, 1), (36, 1.12, -0.02, 3), (94, 1.08, 0.02, 2), (152, 1.10, 0.08, 1), (216, 1.16, 0, 2)]))


def put(p, base_, turn, pitch, roll, s, depth, top):
    R = rot(0, turn - 90, 0) @ rot(0, 0, -pitch) @ rot(roll, 0, 0)
    V = (p.V * s) @ R.T + base_
    N = p.N @ R.T
    a = np.radians(turn)
    out_ = np.array([np.sin(a), 0, np.cos(a)])                        # the whole spray looks away from the trunk: so the tree has a sunny and a shady side
    side = unit(0.6 * out_ + 0.4 * unit(V * [1, 0, 1]))
    own = (0.42 + 0.38 * step(0.20, 0.70, p.t))[:, None]
    N = unit(own * N + (1 - own) * unit(side + [0, 0.55, 0]))
    far = step(0.12, 0.80, np.hypot(p.V[:, 0], p.V[:, 2]))            # wrists stay dark, the body is one smooth middle green
    r_ = np.hypot(p.V[:, 0], p.V[:, 2])
    glow = p.g * (0.22 * step(0.20, 0.70, p.t) + 0.16 * step(0.62, 0.97, p.t)) - 0.10 * step(1.01, 1.10, p.t)  # bright only towards the end of a finger; the round end turns away again
    base = 0.11 + 0.02 * depth + 0.02 * rng.normal() + top * (1 - 0.4 * far)
    bud = p.g > 1.4
    warm = 0.5 + 0.5 * np.cos(a + 1.05)                               # only the hue: the fingers on the left end in yellow-green, on the right in blue-green, as painted
    v = base + 0.09 * step(0.10, 0.40, r_) + 0.27 * step(0.30, 0.74, r_) + glow * (1 - 0.45 * p.a ** 1.5)
    v = v * (1 - 0.52 * p.a ** 1.5 * step(0.20, 0.75, p.t))          # grooves: dark at the rim, they fade out towards the body
    v = np.where(bud, base + 0.20 + 0.28 * step(0.45, 0.90, p.t) * (1 - 0.35 * p.a ** 2), v)
    B.add(V, N, p.T, np.stack([np.where(bud, 0.55 + 0.35 * step(0.45, 0.90, p.t), np.clip(0.05 + (0.42 + 0.40 * warm) * p.t, 0, 1)), np.clip(v, 0.02, 0.98)], 1))
    V, N, T, at, ac, _ = p.low                                        # the second row: dark fingers that close the notches
    V, N = (V * s) @ R.T + base_, N @ R.T
    side = unit(0.6 * out_ + 0.4 * unit(V * [1, 0, 1]))
    B.add(V, unit(0.35 * N + 0.65 * unit(side + [0, 0.35, 0])), T, np.stack([0.05 + 0.5 * np.clip(at, 0, 1), np.clip((0.07 + 0.11 * step(0.45, 1.0, at)) * (1 - 0.4 * ac ** 2), 0.02, 0.98)], 1))


for ti, (y, ring) in enumerate(tiers):
    for k, (turn, reach, lift, pitch) in enumerate(ring):
        pick = TOPS if ti == 0 or reach < 0.5 else MIDS if ti == 1 else SIDES if abs(abs(turn) - 90) < 35 else BIGS
        a = np.radians(turn)
        put(HANDS[pick[(k + 2 * ti) % len(pick)]], np.array([np.sin(a) * 0.02, y + lift, np.cos(a) * 0.02]), turn + 1.5 * rng.normal(), pitch + 1.0 * rng.normal(), 3 * rng.normal(), reach * (1 + 0.010 * rng.normal()), y / H, (0.17, 0.17, 0.05, 0.02, 0, 0)[ti])

# inside
# A plain dark cone under every tier closes the tree. In front of its hem hangs a third row of dark blunt fingers.


def fringe(n, y, r0, r1, ln, rad, ph):
    """A ring of blunt fingers that hang from the stem: y height of their roots, r0 and r1 distance from the stem at root and end, ln how far they hang."""
    W = Weave()
    for k in range(n):
        a = ph + 2 * np.pi * (k + 0.18 * rng.normal()) / n
        d = np.array([np.sin(a), 0, np.cos(a)])
        l, w0 = ln * (1 + 0.20 * rng.uniform(-1, 1)), rad * (1 + 0.12 * rng.uniform(-1, 1))
        p = [d * r0 + [0, y, 0], d * lerp(r0, r1, 0.52) + [0, y - 0.42 * l, 0], d * r1 + [0, y - l, 0]]
        rows = []
        for u, fat, end in ((0.0, 0.7, 0.0), (0.45, 0.95, 0.0), (0.90, 1.0, 0.0), (1.0, 0.80, 0.45), (1.0, 0.42, 0.86), (1.0, 0.0, 1.0)):
            m = (1 - u) ** 2 * p[0] + 2 * u * (1 - u) * p[1] + u * u * p[2]
            ax = unit((1 - u) * (p[1] - p[0]) + u * (p[2] - p[1]))
            nn = unit(d - ax * (d @ ax))
            w = np.cross(ax, nn)
            ring = np.radians([-130, -68, 0, 68, 130]) if fat else [0.0]
            rows.append([W.pt(m + ax * w0 * end + w0 * fat * (np.cos(q) * nn + np.sin(q) * w), u + 0.1 * end, abs(q) / 2.3) for q in ring])
        W.strip(rows, True)
    return W.done()


def cloak(y, reach, m=12):
    a = np.arange(m) * 2 * np.pi / m + 0.3
    V = np.concatenate([np.stack([np.sin(a) * reach * x, np.full(m, y + reach * spine(x) + dy), np.cos(a) * reach * x], 1) for x, dy in ((0.04, -0.03), (0.24, -0.06), (0.44, -0.08), (0.30, -0.15))])
    k = len(V) // m
    T = np.array([q for i in range(k - 1) for j in range(m) for q in ([i * m + j, i * m + m + j, i * m + (j + 1) % m], [i * m + (j + 1) % m, i * m + m + j, i * m + m + (j + 1) % m])])
    B.add(V, unit(unit(V * [1, 0, 1]) + [0, 0.35, 0]), T, np.stack([np.repeat([0.05, 0.1, 0.2, 0.05], m), np.repeat([0.03, 0.05, 0.08, 0.02], m)], 1))


for ti, (y, ring) in enumerate(tiers):
    mean = float(np.mean([q[1] for q in ring]))
    cloak(y - 0.01, mean * (1.0 if ti else 0.8))
    if ti:
        V, N, T, al, ac, _ = fringe((10, 13, 15, 16, 16)[ti - 1], y + mean * spine(0.28) - 0.04, 0.27 * mean, 0.56 * mean, (0.30, 0.30, 0.29, 0.22, 0.22)[ti - 1] * mean, (0.046, 0.057, 0.063, 0.059, 0.059)[ti - 1], 0.9 * ti)
        B.add(V, unit(0.35 * N + 0.65 * unit(unit(V * [1, 0, 1]) + [0, 0.35, 0])), T, np.stack([0.05 + 0.4 * np.clip(al, 0, 1), (0.05 + 0.10 * step(0.40, 1.0, al)) * (1 - 0.35 * ac ** 2)], 1))
m = 10                                                                # a dark stem around the trunk between the cloaks
a = np.arange(m) * 2 * np.pi / m
prof = [(0.03, 2.94), (0.10, 2.40), (0.17, 1.70), (0.19, 1.05), (0.13, 0.98)]
V = np.concatenate([np.stack([np.cos(a) * r, np.full(m, h), np.sin(a) * r], 1) for r, h in prof])
N = np.concatenate([np.stack([np.cos(a), np.full(m, 0.2), np.sin(a)], 1) for _ in prof])
T = [q for i in range(len(prof) - 1) for k in range(m) for q in ([i * m + k, i * m + (k + 1) % m, i * m + m + k], [i * m + (k + 1) % m, i * m + m + (k + 1) % m, i * m + m + k])]
B.add(V, unit(N), np.array(T), np.tile([[0.05, 0.03]], (len(V), 1)))

# tip
# The leader: a narrow cone with a round top. Its lower half splits into small fingers of different length, and a second ring of small
# fingers hangs close under them, so the cone grows into the first tier without a step.


def bell(m=42, ribs=7):
    a = np.arange(m) * 2 * np.pi / m + 0.35
    per = m // ribs
    k = np.arange(m) // per
    q = np.abs((np.arange(m) % per) / per * 2 - 1)                    # 0 on the back of a finger, 1 in the groove
    e = np.sqrt(np.clip(1 - q * q, 0, 1))
    size = np.array([0.92, 0.55, 1.0, 0.70, 1.05, 0.60, 0.85])[k]     # fingers of different length
    P = np.array([[0.017, 3.170], [0.031, 3.152], [0.042, 3.115], [0.054, 3.066], [0.070, 3.018], [0.090, 2.976], [0.112, 2.940], [0.128, 2.905]])
    s0 = np.linspace(0, 1, len(P))
    V, along, back = [], [], []
    for s in (0.0, 0.16, 0.34, 0.52, 0.68, 0.84, 1.0):
        u = s * (1 + (0.70 + 0.30 * e * size - 1) * step(0.40, 1.0, s))                # a groove ends earlier than the finger beside it
        w = step(0.42, 1.0, s)
        r, y = np.interp(u, s0, P[:, 0]) + 0.030 * w * (e - 0.62), np.interp(u, s0, P[:, 1]) + 0.012 * w * (e - 0.62)
        V.append(np.stack([np.sin(a) * r, y, np.cos(a) * r], 1))
        along.append(np.full(m, s))
        back.append(1 - w * (1 - e))
    for dr, dy in ((-0.006, -0.018), (-0.045, -0.014)):                                   # the round end turns under
        r2, y2 = r + dr * (0.4 + 0.6 * e), y + dy * (0.3 + 0.7 * e)
        V.append(np.stack([np.sin(a) * r2, y2, np.cos(a) * r2], 1))
        along.append(np.full(m, 1.06))
        back.append(e)
    n = len(V)
    V = np.concatenate([np.array([[0, 3.175, 0]])] + V)
    T = [[0, 1 + j, 1 + (j + 1) % m] for j in range(m)]
    for i in range(n - 1):
        for j in range(m):
            p, p1 = 1 + i * m + j, 1 + i * m + (j + 1) % m
            T += [[p, p + m, p1], [p1, p + m, p1 + m]]
    T = np.array(T)
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    if f[:m, 1].sum() < 0:
        T, f = T[:, ::-1], -f
    N = np.zeros_like(V)
    for c in range(3):
        np.add.at(N, T[:, c], f)
    return V, unit(N), T, np.concatenate([[0.0]] + along), np.concatenate([[1.0]] + back)


V, N, T, al, lob = bell()
B.add(V, unit(0.60 * N + 0.40 * unit(unit(V * [1, 0, 1]) + [0, 0.45, 0])), T, np.stack([0.3 + 0.55 * al, 0.50 + 0.26 * step(0.50, 1.0, al) * lob - 0.20 * (1 - lob) - 0.12 * (al > 1.01)], 1))
V, N, T, al, ac, _ = fringe(8, 2.985, 0.030, 0.138, 0.150, 0.030, 0.75)
B.add(V, unit(0.40 * N + 0.60 * unit(unit(V * [1, 0, 1]) + [0, 0.45, 0])), T, np.stack([0.2 + 0.6 * np.clip(al, 0, 1), (0.24 + 0.34 * step(0.35, 1.0, al)) * (1 - 0.35 * ac ** 2)], 1))

# trunk
# A stout column with a few broad soft folds that run down into the roots.
FOLDS = ((1.32, 0.40, 1.0), (0.22, 0.36, 0.60), (-1.22, 0.40, 0.70), (-2.36, 0.38, 0.90), (2.79, 0.38, 0.80))      # direction, half width, strength


def fold(a, y):
    a = a + 0.10 * np.sin(y * 3.1)
    f = np.zeros_like(a)
    for c, w, g in FOLDS:
        d = np.abs((a - c + np.pi) % (2 * np.pi) - np.pi)
        f = np.maximum(f, g * np.exp(-(d / w) ** 2))
    return f


def trunk(m=44):
    a = np.linspace(0, 2 * np.pi, m + 1)
    ys = np.array([-0.05, 0.0, 0.020, 0.045, 0.080, 0.130, 0.20, 0.31, 0.47, 0.72, 1.10])
    A, Y = np.meshgrid(a, ys)
    f = fold(A, Y)
    foot, root = np.exp(-np.maximum(Y, 0) / 0.170), np.exp(-np.maximum(Y, 0) / 0.045)
    r = np.interp(Y, [0, 0.45, 1.1], [0.170, 0.162, 0.140]) + foot * (0.012 + 0.045 * f ** 1.5) + root * 0.130 * f ** 2.0 + 0.010 * (f - 0.45) * np.exp(-Y / 0.7)
    V = np.stack([np.sin(A) * r, Y, np.cos(A) * r], 2)
    du, dv = np.gradient(V, axis=1), np.gradient(V, axis=0)
    seam = (V[:, 1] - V[:, -2]) / 2                                    # the two ends of a row are the same place
    du[:, 0] = du[:, -1] = seam
    N = unit(np.cross(dv, du))
    N = np.where((N * V * [1, 0, 1]).sum(2, keepdims=True) < 0, -N, N)
    n, w = V.shape[:2]
    I = np.arange(n * w).reshape(n, w)
    T = np.concatenate([np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, :-1]], 2).reshape(-1, 3), np.stack([I[:-1, 1:], I[1:, 1:], I[1:, :-1]], 2).reshape(-1, 3)])
    uv = np.stack([0.02 + 0.96 * np.arange(w)[None].repeat(n, 0) / m, 0.98 - 0.96 * (Y + 0.05) / 1.15], 2).reshape(-1, 2)
    V, N = V.reshape(-1, 3), N.reshape(-1, 3)
    if (np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) * N[T[:, 0]]).sum() < 0:
        T = T[:, ::-1]
    return V.astype(F32), N.astype(F32), T, uv.astype(F32)


def trunk_paint(P, N):
    f = fold(np.arctan2(P[:, 0], P[:, 2]), P[:, 1])[:, None]
    a = np.arctan2(P[:, 0], P[:, 2])
    Q = np.stack([np.sin(a) * 2.6, P[:, 1] * 0.55, np.cos(a) * 2.6], 1).astype(F32)       # soft fibres that run up the trunk
    c = hexc('643f28')[None] * (1 + 0.05 * fbm(P * np.array([6, 1.4, 6], F32), 2.0, 3, 9) + 0.16 * fbm(Q, 2.6, 2, 4))[:, None]
    c = c * (0.74 + 0.36 * f)                                         # soft: a fold is a little lighter than the hollow beside it
    return lerp(c, hexc('24160e')[None], (0.60 * step(0.46, 0.90, P[:, 1]))[:, None])


wood = [Part('wood', None, (0, 0, 0), (1, 1, 1), 0.01, 0, trunk_paint)]
V, N, T, uv = trunk()
wood[0].V, wood[0].N, wood[0].T, wood[0].UV = V, N, T, uv[T]
wood[0].ao = np.clip(0.55 + 0.45 * step(-0.02, 0.12, V[:, 1]), 0, 1).astype(F32)

# colours
# the paint that gives the painted colours in the light of the scene, on the sunny side as well as in the shade
pal = palette([(0.00, '030b0a', '030b0a', '030b0a'), (0.12, '092223', '0a2321', '0b241f'), (0.24, '113233', '133431', '14352f'), (0.36, '1f4742', '22493f', '244a3c'), (0.48, '335e53', '37614f', '3b6349'), (0.62, '4d7e68', '528264', '58855a'), (0.76, '689c76', '6fa170', '78a462'), (0.90, '82b885', '8abe7f', '98c26c'), (1.00, '9ad396', 'a4da8f', 'b6de78')], seed=4)
Vw, Nw, Tw = np.concatenate(B.V), np.concatenate(B.N), np.concatenate(B.T)
see = sky(Vw, Nw, Tw)
print('open sky, tenths', np.round(np.percentile(see, [5, 25, 50, 75, 95]), 2))
i = 0
for uv_ in B.UV:                                    # dark where the tier above covers a branch
    low_ = 0.40 + 0.22 * step(2.15, 2.70, Vw[i:i + len(uv_), 1])
    uv_[:, 1] = np.clip(uv_[:, 1] * (low_ + (1.06 - low_) * step(0.08, 0.66, see[i:i + len(uv_)])), 0.02, 0.98)
    i += len(uv_)
nt, V = save_plant(out, 'pine', B, pal, wood, wood_size=512)
print(f'{time.time() - t0:5.1f}s', nt, 'triangles, height', round(float(V[:, 1].max()), 2), 'width', np.round(V.max(0) - V.min(0), 2))
