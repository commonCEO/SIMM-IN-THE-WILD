"""Pine after the painting: a slim pointed cap and five tiers of separate branches. A branch hangs from the trunk like a mitten: a thick wrist, one smooth soft body,
and at its rim plump round needles that lie side by side, with soft grooves between them and only their ends free. Dark inside, a free stout trunk on roots of its own.
Run: python3 build_pine.py <out.glb> [seed] [tall|front|right] [turn]. tall: one more tier near the ground, for the pine at the right edge of the painting. front and right: the pines before the birch and at its right, every branch ends where the painting has it. turn: by how many degrees the scene turns the tree."""
import sys, time
from clay import *
from foliage import *
from sculpt import *

out = sys.argv[1]
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 5
yaw = np.radians(float(sys.argv[4])) if len(sys.argv) > 4 else 0.0                       # how far the scene turns this tree: its yellow-green side has to stay on the left
right = 'right' in sys.argv[3:]                     # the pine right of the birch: broad soft branches, single bright needles in front
front = right or 'front' in sys.argv[3:]            # the pine before the birch: slender, loose, with long single needles
tall = 'tall' in sys.argv[3:]                       # one more tier near the ground: the pine at the right edge of the painting
t0 = time.time()
rng = np.random.default_rng(seed)

# hands
# Every branch is 1 long and one soft solid (sculpt.py): round needles and the skin between them, melted together and then thinned.
# main: where the middle needle leaves the body, middle of its round end, radius, how much of it stands free. pairs from the tip back to the trunk, one needle
# to each side: where it leaves the spine, middle of its round end along and sideways, height of that above the end of the middle needle, radius, free length.
# wrist: radius of the thick stem at the trunk. odd: how much the needles differ. fill: how far the skin reaches out between them. way: how a needle bends from
# the spine to its end. hang: how far the free ends give to their weight. BACK: bumps on the back of a branch.
# BIG: a pointed branch, its middle needle hangs lowest (in front). SIDE: needles that hang in a row (left and right). MID, TOP: the smaller branches of the upper tiers.
# GLOW: how fresh the needles are, from the middle one outwards
BIG = dict(main=(0.56, 0.950, 0.056, 0.170), pairs=((0.52, 0.852, 0.100, 0.036, 0.050, 0.145), (0.36, 0.735, 0.178, 0.066, 0.052, 0.145), (0.21, 0.602, 0.232, 0.108, 0.050, 0.132), (0.07, 0.455, 0.250, 0.160, 0.046, 0.110)), wrist=0.110, odd=1.15, fill=1.10, way=(0.45, 0.62), hang=0.055)
SIDE = dict(main=(0.60, 0.950, 0.055, 0.160), pairs=((0.57, 0.862, 0.096, 0.026, 0.047, 0.140), (0.45, 0.758, 0.168, 0.036, 0.050, 0.146), (0.32, 0.644, 0.220, 0.056, 0.050, 0.142), (0.20, 0.524, 0.246, 0.088, 0.048, 0.128), (0.09, 0.400, 0.248, 0.130, 0.045, 0.108)), wrist=0.110, odd=1.15, fill=1.08, way=(0.50, 0.54), hang=0.095)
MID = dict(main=(0.54, 0.935, 0.074, 0.165), pairs=((0.47, 0.795, 0.144, 0.046, 0.064, 0.140), (0.29, 0.655, 0.230, 0.070, 0.066, 0.136), (0.13, 0.492, 0.262, 0.112, 0.061, 0.112)), wrist=0.105, odd=1.1, fill=1.08, way=(0.46, 0.62), hang=0.050)
TOP = dict(main=(0.48, 0.905, 0.100, 0.205), pairs=((0.37, 0.735, 0.235, 0.040, 0.088, 0.160), (0.15, 0.490, 0.316, 0.085, 0.084, 0.120)), wrist=0.130, odd=1.0, fill=1.02, way=(0.48, 0.59), hang=0.030)
LOOSE = dict(main=(0.36, 0.935, 0.080, 0.34), pairs=((0.28, 0.775, 0.150, 0.055, 0.070, 0.30), (0.10, 0.550, 0.225, 0.110, 0.066, 0.24)), wrist=0.115, odd=1.25, fill=0.92, way=(0.46, 0.62), hang=0.045, taper=[0.72, 1.12, 0.96, 0.46])
TWIG = dict(main=(0.30, 0.930, 0.092, 0.42), pairs=((0.22, 0.700, 0.140, 0.075, 0.074, 0.30),), wrist=0.115, odd=1.25, fill=0.92, way=(0.46, 0.62), hang=0.045, taper=[0.72, 1.12, 0.96, 0.46])
# FAR: many fine needles for the longest branches at the side. FAN, CLAW, TWIG, STUB: the branches in front, from the lowest tier up; the shorter the branch, the thicker its needles
FAR = dict(main=(0.62, 0.955, 0.046, 0.150), pairs=((0.58, 0.880, 0.084, 0.024, 0.041, 0.130), (0.46, 0.790, 0.150, 0.040, 0.043, 0.135), (0.34, 0.685, 0.200, 0.062, 0.043, 0.130), (0.21, 0.565, 0.232, 0.094, 0.041, 0.120), (0.09, 0.430, 0.240, 0.135, 0.039, 0.100)), wrist=0.105, odd=1.25, fill=1.04, way=(0.50, 0.54), hang=0.075)
if right:
    round_ = [0.78, 1.06, 1.02, 0.84]
    FAN = dict(main=(0.52, 0.945, 0.062, 0.21), pairs=((0.42, 0.825, 0.125, 0.045, 0.056, 0.20), (0.26, 0.665, 0.200, 0.095, 0.056, 0.18), (0.08, 0.480, 0.235, 0.150, 0.050, 0.15)), wrist=0.115, odd=1.3, fill=1.00, way=(0.46, 0.62), hang=0.045, taper=round_)
    CLAW = dict(main=(0.46, 0.935, 0.090, 0.27), pairs=((0.34, 0.765, 0.160, 0.060, 0.076, 0.23), (0.12, 0.540, 0.225, 0.130, 0.070, 0.18)), wrist=0.120, odd=1.3, fill=0.98, way=(0.46, 0.62), hang=0.045, taper=round_)
    TWIG = dict(main=(0.38, 0.920, 0.128, 0.34), pairs=((0.24, 0.700, 0.205, 0.085, 0.104, 0.26),), wrist=0.140, odd=1.2, fill=0.98, way=(0.46, 0.62), hang=0.045, taper=round_)
    STUB = dict(main=(0.32, 0.860, 0.215, 0.34), pairs=((0.18, 0.560, 0.210, 0.130, 0.160, 0.20),), wrist=0.200, odd=1.0, fill=0.95, way=(0.46, 0.62), hang=0.030, taper=[0.72, 1.0, 1.0, 0.86])
BACK = ((0.24, 0.55, 0.095, 0.016),)
GLOW = (1.0, 0.84, 0.71, 0.61, 0.53, 0.46)

def spine(x):
    """Down by 41 degrees at the trunk, by 17 at the tip."""
    return -0.86 * x + 0.28 * x * x


class Weave:
    """Points with a name are shared by the fingers that touch there. Each point knows its place: along (0 root, 1 end), across a finger (0 back, 1 side)."""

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


def spray(name, k, kind, tris):
    """One branch as soft clay: 1 long, from the trunk (x 0) to its tip, the front fingers and the skin between them melted into one body. Only the ends stand free."""
    r = np.random.default_rng(100 + k)
    b0, xe, re, free0 = kind['main']
    ye, pairs, odd = spine(xe) - 0.020, kind['pairs'], kind['odd']

    def some(s):
        return float(np.clip(r.normal(), -1.4, 1.4)) * s * odd
    re = re * (1 + some(0.05))
    px = [0.0] + [p[1] for p in pairs][::-1] + [xe, xe + 0.2]
    pz = [pairs[-1][2] * 0.85] + [p[2] for p in pairs][::-1] + [0.08, 0.08]
    pd = [spine(p[1]) - (ye + p[3]) for p in pairs][::-1]
    pd = [pd[0] * 0.9] + pd + [0.0, 0.0]

    def sheet(x, z):
        """The curved sheet in which all fingers lie: a broad back along the spine that falls faster towards the rim."""
        return spine(x) + 0.030 * np.exp(-((x - 0.46) / 0.24) ** 2 - (z / 0.15) ** 2) - np.interp(x, px, pd) * np.clip(np.abs(z) / np.interp(x, px, pz), 0, 1.3) ** 2.0
    zoff = some(0.026)

    def midm(u):
        """Middle line of the main finger."""
        x = xe * u
        q = np.clip((x - b0) / (xe - b0), 0, 1)
        return np.array([x, float(sheet(x, 0.0)) - 0.020 * max(q - 0.4, 0) ** 2 / 0.36, zoff * q ** 2])
    us = np.array([0.02, 0.22, 0.42, 0.60, 0.76, 0.88, 1.0])
    lobes = [Lobe([midm(u) for u in us], re * np.interp(us, [0, 0.42, 0.76, 1], kind.get('taper', [0.95, 1.0, 0.94, 1.02])), GLOW[0])]
    web, sides = [], {}
    for side in (1, -1):
        F, uf = [], []
        for p in pairs:
            g = 1 + some(0.10)                                    # longer or shorter as a whole
            F.append((p[0], p[0] + (p[1] - p[0]) * g, side * p[2] * (1 + 0.5 * (g - 1) + some(0.03)), p[3] - 0.04 * (g - 1) + some(0.012), p[4] * (1 + some(0.13))))
            uf.append(1 - 1.35 * p[5] * (1 + some(0.20)) / np.hypot(F[-1][1] - F[-1][0], F[-1][2]))

        def mid(j, u, F=F, side=side):
            """Middle line of a side finger: it leaves the spine, turns back towards the direction of the branch and hangs at its end."""
            A, C = np.array([F[j][0], side * 0.30 * re]), np.array([F[j][1], F[j][2]])
            M = A + (C - A) * kind['way']
            q = (1 - u) ** 2 * A + 2 * u * (1 - u) * M + u * u * C
            return np.array([q[0], sheet(q[0], q[1]) + (F[j][3] - pairs[j][3]) * u ** 2 - kind['hang'] * max(u - 0.5, 0) ** 2 / 0.25, q[1]])
        us = np.array([0.0, 0.25, 0.48, 0.68, 0.84, 1.0])
        for j, f in enumerate(F):
            lobes.append(Lobe([mid(j, u) for u in us], f[4] * np.interp(us, [0, 0.4, 0.75, 1], kind.get('taper', [0.90, 0.98, 0.94, 1.02])), GLOW[j + 1] + some(0.09)))
        # the skin between two fingers: it fills the groove as far as the notch, so the back of a branch is one soft body
        for j in range(-1, len(F) - 1):
            ua, ub, ra, rb = ((xe - 1.25 * free0) / xe, uf[0], re, F[0][4]) if j < 0 else (uf[j], uf[j + 1], F[j][4], F[j + 1][4])
            line = []
            for t in (0.0, 0.35, 0.70, 1.0):
                a = midm(lerp(b0 / xe * 0.55, ua, t)) if j < 0 else mid(j, ua * t)
                line.append((a + mid(j + 1, ub * t)) / 2)
            rr = (ra + rb) / 2
            web.append((np.array(line) - [[0, 0.0, 0], [0, 0.06 * rr, 0], [0, 0.24 * rr, 0], [0, 0.66 * rr, 0]], np.array([0.95, 0.90, 0.72, 0.50]) * rr * kind['fill']))
        sides[side] = (F, uf, mid)
        for x0, x1, z0, up in kind.get('back', BACK):                    # short needles that lie on the back of the branch: only their round ends show
            x1, z0 = x1 + some(0.022), side * z0 * (1 + some(0.10))
            pts = [np.array([lerp(x0, x1, u), float(sheet(lerp(x0, x1, u), z0 * (0.45 + 0.55 * u))) + up * u ** 0.7, z0 * (0.45 + 0.55 * u)]) for u in (0.0, 0.35, 0.70, 1.0)]
            lobes.append(Lobe(pts, 0.78 * re * np.array([0.80, 0.95, 0.98, 0.92]), 0.80 + some(0.10)))
    wrist = [(-0.03, 1.05), (0.12, 1.0), (0.26, 0.90), (0.42, 0.66)]
    body = ([np.array([x, spine(x) + 0.046 - kind['wrist'] * w, 0]) for x, w in wrist], [kind['wrist'] * w for x, w in wrist])
    f = melt([lambda P: tube(P, *body)] + [lambda P, q=q: q.far(P) for q in lobes] + [lambda P, w=w: tube(P, *w) for w in web], SOFT)
    e = 0.012

    def keep(V):
        """Without the underside, which nobody sees: the round ends stay whole except right below."""
        n = normals(f, V.astype(F32), e)[:, 1]
        out_ = step(0.45, 0.62, np.hypot(V[:, 0], 1.6 * V[:, 2]))
        return (n > lerp(-0.15, -0.72, out_)) & (V[:, 0] > 0.02)
    hi = np.max([q.pts.max(0) + q.radii.max() for q in lobes], 0) + 0.05
    lo = np.min([q.pts.min(0) - q.radii.max() for q in lobes], 0) - 0.05
    p = Part(name, f, np.minimum(lo, [-0.16, -9, -0.16]) * [1, 0, 1] + [0, lo[1], 0], np.maximum(hi, [0, 0.16, 0.16]), 0.0125, tris, None, keep=keep)
    p.lobes = lobes
    # the second row: dark blunt fingers under every notch, so the hem of a branch is closed
    U = Weave()
    for side, (F, uf, mid) in sides.items():
        for j in range(-1, len(F) - 1):
            ra, rb = re if j < 0 else F[j][4], F[j + 1][4]
            ua = (xe - 1.25 * free0) / xe if j < 0 else uf[j]
            rad = (ra + rb) / 2 * 0.95

            def cut(t, over=1.0):
                a = midm(min(lerp(0.4, ua, t) * over, 1)) if j < 0 else mid(j, min(ua * t * over, 1))
                return (a + mid(j + 1, min(uf[j + 1] * t * over, 1))) / 2
            a, m = cut(0.60) - [0, 1.05 * rad, 0], cut(1.0) - [0, 1.22 * rad, 0]
            c = m + unit(cut(1.0) - cut(0.80)) * (0.075 + some(0.02)) + [0, 0.10 * rad, 0]
            rows = []
            for u, fat, end in ((0.0, 0.45, 0.0), (0.55, 1.0, 0.0), (1.0, 0.94, 0.0), (1.0, 0.62, 0.72), (1.0, 0.0, 1.0)):
                q = (1 - u) ** 2 * a + 2 * u * (1 - u) * (2 * m - (a + c) / 2) + u * u * c
                ax = unit((1 - u) * (2 * m - (a + c) / 2 - a) + u * (c - (2 * m - (a + c) / 2)))
                n = unit(np.array([0, 1.0, 0]) - ax * ax[1])
                w = unit(np.cross(ax, n))
                rows.append([U.pt(q + ax * rad * end + rad * fat * (np.cos(h) * n + np.sin(h) * w), u + 0.1 * end, abs(h) / 2.18) for h in (np.radians([-125, -58, 0, 58, 125]) if fat else [0.0])])
            U.strip(rows)
    p.low = U.done()
    return p


SOFT = 0.022                                                        # how softly the fingers melt together
HANDS = [spray(f'big{k}', k, BIG, 1700) for k in range(3)] + [spray(f'side{k}', 30 + k, SIDE, 1900) for k in range(3)] + [spray(f'mid{k}', 10 + k, MID, 1300) for k in range(3)] + [spray(f'top{k}', 20 + k, TOP, 850) for k in range(2)]
pieces(section(__file__, '# hands', '# tree'), HANDS)
BIGS, SIDES, MIDS, TOPS = [0, 1, 2], [3, 4, 5], [6, 7, 8], [9, 10]
if right:
    MORE = [('stub', STUB, 520, 2), ('twig', TWIG, 760, 3), ('claw', CLAW, 1050, 3), ('fan', FAN, 1250, 3), ('far', FAR, 1900, 3)]
elif front:
    GLOW = (1.0, 0.72, 0.55)
    MORE = [('loose', LOOSE, 1200, 4), ('twig', TWIG, 760, 5)]
OWN = {}
if front:
    LOOSES = [(name, spray(f"{'right_' if right else ''}{name}{k}", 50 + 10 * i + k, kind, tris)) for i, (name, kind, tris, n) in enumerate(MORE) for k in range(n)]
    pieces(section(__file__, '# hands', '# tree') + repr((right, MORE)), [q for _, q in LOOSES])
    for name, q in LOOSES:
        OWN.setdefault(name, []).append(len(HANDS))
        HANDS.append(q)

# tree
H = 3.20
B = Bunch()
# height of the ring at the trunk; its sprays: direction in degrees (0 = front, 90 = right), reach, lift, slope added in degrees.
# Seen from the front they stand as in the painting. Neighbours differ in height and length, so no tier has a straight hem.
tiers = [
    (2.985, [(-84, 0.392, 0, 4), (9, 0.350, 0, 6), (86, 0.392, 0, 4), (156, 0.38, 0, 4), (218, 0.385, 0, 5)]),
    (2.680, [(-88, 0.665, 0, 5), (-32, 0.63, -0.02, 7), (22, 0.60, 0.0, 6), (80, 0.655, 0, 5), (143, 0.65, 0.03, 5), (206, 0.67, 0, 5), (-5, 0.44, 0.075, 5)]),
    (2.290, [(-84, 0.925, 0, 0), (-7, 0.79, 0.12, 0), (30, 0.88, -0.02, 2), (87, 0.905, 0, 0), (148, 0.89, 0.07, 0), (209, 0.94, 0, 0)]),
    (1.935, [(-86, 1.150, 0, 0), (-19, 1.00, 0.14, 0), (36, 1.11, -0.02, 2), (88, 1.130, 0, 0), (151, 1.14, 0.08, 0), (204, 1.215, 0, 0)]),
    (1.350, [(-74, 1.040, 0, 2), (-8, 0.92, 0.13, 1), (41, 1.03, -0.02, 3), (90, 1.00, 0.02, 2), (146, 1.01, 0.08, 1), (211, 1.08, 0, 2)])]
if tall:                                            # seen from the left behind: its branches end where the painting has them
    for t, k, new in ((1, 0, (-102, 0.665, 0, 5)), (2, 0, (-98, 0.925, 0, 0)), (3, 4, (151, 0.93, -0.04, 0)), (4, 4, (146, 0.80, 0.02, 1)), (4, 5, (211, 1.20, -0.06, 2))):
        tiers[t][1][k] = new
    tiers.append((0.80, [(-80, 1.17, 0, 2), (-16, 1.02, 0.12, 1), (36, 1.12, -0.02, 3), (94, 1.08, 0.02, 2), (152, 1.10, 0.08, 1), (216, 1.16, 0, 2)]))

if front:
    from campose import Cam
    # Measured in the painting, 2048 x 1270 pixels: where the end of a branch lies, and its direction (sides) or its reach (in front, second number of the pair). The rest is filled up at the back
    FOOT, SIZE = ((1925, 1196), 0.6498) if right else ((1322, 1312), 0.6686)
    EYE, LEAN = Cam(pitch=38.0, fov=22.0, ppm=192.0), np.radians(21.0)
    TILT = np.array([[1, 0, 0], [0, np.cos(LEAN), np.sin(LEAN)], [0, -np.sin(LEAN), np.cos(LEAN)]])      # model to scene
    EYE_AT = (EYE.C - EYE.ground(*FOOT)) @ TILT / SIZE

    def aim(px, py, turn=None, reach=None, pitch=0.0):
        """The ring entry (height at the trunk, direction, reach, slope) of the branch whose end the painting shows at this pixel."""
        d = (EYE.F + (px - 1024) / EYE.s * EYE.R - (py - 635) / EYE.s * EYE.U) @ TILT
        if reach is None:
            n = np.array([np.cos(np.radians(turn)), 0, -np.sin(np.radians(turn))])
            P = EYE_AT - d * (n @ EYE_AT) / (n @ d)
        else:
            a, b, c = d[0] ** 2 + d[2] ** 2, d[0] * EYE_AT[0] + d[2] * EYE_AT[2], EYE_AT[0] ** 2 + EYE_AT[2] ** 2 - reach ** 2
            P = EYE_AT + d * (-b - np.sqrt(max(b * b - a * c, 0))) / a
        q = np.radians(pitch)
        x, y = np.cos(q) * 1.0 - np.sin(q) * 0.595, -np.sin(q) * 1.0 - np.cos(q) * 0.595
        s = np.hypot(P[0], P[2]) / x
        return float(P[1] - s * y), float(np.degrees(np.arctan2(P[0], P[2]))), float(s), pitch
    top = EYE.project(EYE.ground(*FOOT) + SIZE * (TILT @ np.array([0, 3.18, 0])))
    print('tip at', np.round(top))
    SEEN = [[aim(1282, 931, -82), aim(1310, 939, None, 0.24, 6), aim(1329, 949, None, 0.27, 6), aim(1352, 945, None, 0.27, 4), aim(1391, 936, 84)],
            [aim(1236, 981, -80), aim(1257, 996, -62), aim(1278, 1000, None, 0.46, 2), aim(1314, 990, None, 0.40, 2), aim(1334, 996, None, 0.42), aim(1366, 1011, None, 0.46, 2), aim(1431, 988, 82)],
            [aim(1196, 1048, -80), aim(1206, 1064, -64), aim(1251, 1066, None, 0.72), aim(1277, 1069, None, 0.66), aim(1303, 1057, None, 0.60), aim(1339, 1085, None, 0.66), aim(1372, 1078, None, 0.64), aim(1412, 1082, None, 0.76), aim(1470, 1064, 82)],
            [aim(1160, 1160, -80), aim(1196, 1178, None, 0.98), aim(1240, 1186, None, 0.90), aim(1290, 1194, None, 0.86), aim(1340, 1198, None, 0.84), aim(1392, 1194, None, 0.88), aim(1440, 1184, None, 0.94), aim(1503, 1168, 80)],
            [aim(1138, 1247, -78), aim(1178, 1264, None, 1.16), aim(1228, 1266, None, 1.08), aim(1278, 1262, None, 0.98), aim(1366, 1262, None, 0.98), aim(1412, 1268, None, 1.06), aim(1462, 1266, None, 1.14), aim(1515, 1250, 78)]]
    if right:
        SEEN = [[aim(1888, 839, -82), aim(1930, 860, None, 0.29, 12), aim(1972, 873, None, 0.31, 14), aim(2031, 847, 84)],
                [aim(1846, 914, -80), aim(1866, 934, -60), aim(1908, 938, None, 0.50, 20), aim(1962, 948, None, 0.46, 20), aim(2008, 938, None, 0.50, 20), aim(2050, 934, 58), aim(2084, 930, 82)],
                [aim(1802, 993, -80), aim(1825, 1017, -62), aim(1868, 1031, None, 0.74, 18), aim(1921, 1043, None, 0.66, 20), aim(1972, 1034, None, 0.68, 20), aim(2022, 1030, None, 0.76, 18), aim(2070, 1030, 60), aim(2120, 1014, 82)],
                [aim(1749, 1083, -80), aim(1784, 1112, -62), aim(1828, 1130, None, 1.00, 16), aim(1870, 1146, None, 0.90, 18), aim(1918, 1138, None, 0.86, 20), aim(1968, 1134, None, 0.86, 20), aim(2018, 1132, None, 0.92, 18), aim(2068, 1126, None, 1.02, 16), aim(2156, 1104, 82)]]
    tiers = []
    for row in SEEN:
        y, r = np.mean([q[0] for q in (row[0], row[-1])]), np.mean([q[2] for q in (row[0], row[-1])])
        if right:
            edge, mid_ = (TOPS, MIDS, SIDES, OWN['far'])[len(tiers)], OWN[('stub', 'twig', 'claw', 'fan')[len(tiers)]]
        else:
            edge, mid_ = OWN['loose'], OWN['twig']
        ring = [(q[1], q[2], q[0] - y, q[3], mid_ if 0 < i < len(row) - 1 and abs(q[1]) < (55 if right else 90) else edge) for i, q in enumerate(row)] + [(t, r * 0.96, dy, 0, edge) for t, dy in ((122, 0.03), (160, 0.0), (200, 0.03), (238, 0.0))]
        tiers.append((float(y), ring))
        print('tier', round(float(y), 2), ' '.join('%d:%.2f%+.2f' % (q[0], q[1], q[2]) for q in ring))


def put(p, base_, turn, pitch, roll, s, depth, top):
    R = rot(0, turn - 90, 0) @ rot(0, 0, -pitch) @ rot(roll, 0, 0)
    V = (p.V * s) @ R.T + base_
    N = p.N @ R.T
    a = np.radians(turn)
    out_ = np.array([np.sin(a), 0, np.cos(a)])                        # the whole branch looks away from the trunk: so the tree has a sunny and a shady side
    side = unit(0.6 * out_ + 0.4 * unit(V * [1, 0, 1]))
    r_ = np.hypot(p.V[:, 0], p.V[:, 2])
    t, deep, g = p.along, 1 - p.open, np.array([q.glow for q in p.lobes])[p.lobe]
    end = step(0.45, 0.95, t) * step(0.30, 0.62, r_)
    own = (0.52 + 0.38 * end)[:, None]
    N = unit(own * N + (1 - own) * unit(side + [0, 0.55, 0]))
    far = step(0.12, 0.80, r_)                                        # the root stays dark, the body is one smooth middle green
    base = 0.11 + 0.02 * depth + 0.02 * rng.normal() + top * (1 - 0.4 * far)
    warm = 0.5 + 0.5 * np.cos(a + yaw + 1.05)                               # only the hue: the fingers on the left end in yellow-green, on the right in blue-green, as painted
    v = base + 0.11 * step(0.10, 0.36, r_) + 0.27 * step(0.26, 0.70, r_) + g * (0.16 * step(0.35, 0.80, t) + 0.16 * step(0.70, 1.0, t)) * step(0.30, 0.62, r_) - 0.12 * step(0.10, -0.60, p.N[:, 1])
    v = v * (1 - lerp(0.46, 0.72, end) * np.clip(deep * 1.15, 0, 1) ** 1.1)            # soft contact shade in the creases, deepest between the free ends
    v = v + 0.10 * fbm((V * 5.0).astype(F32), 1.0, 2, 11) * far       # brush strokes: lighter and darker places on the back
    tint = 0.22 * fbm((V * 3.4 + 7).astype(F32), 1.0, 2, 23)
    u = 0.05 + (0.30 + 0.42 * warm) * end + tint * far
    if front:                                                         # painted light on every needle: from the upper left, almost black at the root
        lit = (p.N @ R.T) @ unit(np.array([-0.62, 0.60, 0.50]))
        v = 0.03 + (0.20 * step(0.06, 0.38, r_) if right else 0.12 * step(0.15, 0.55, r_)) + 0.24 * g * step(0.40, 0.95, t) * step(0.25, 0.62, r_) + 0.34 * np.clip(lit, 0, 1) ** 1.4 * step(0.22, 0.72, r_)
        v = v * (1 - 0.72 * np.clip(deep * 1.2, 0, 1)) * (1.04 - 0.14 * step(-0.35, 0.9, np.sin(a)))
        u = 0.20 + 0.52 * warm * end + 0.18 * lit + tint * far
        if right:                                                     # soft bundles: light on the back of the branch, blue-green ends, no black between the needles
            back = np.clip(lit, 0, 1)
            v = 0.07 + 0.25 * step(0.02, 0.26, r_) + 0.13 * g * step(0.35, 0.90, t) * step(0.25, 0.62, r_) + 0.40 * back ** 1.3 * step(0.08, 0.42, r_) * (1 - 0.35 * end)
            v = v * (1 - 0.60 * np.clip(deep * 1.1, 0, 1)) * (1.04 - 0.14 * step(-0.35, 0.9, np.sin(a)))
            u = 0.12 + 0.14 * warm * end + 0.62 * back * (1 - 0.55 * end) + tint * far
    B.add(V, N, p.T, np.stack([np.clip(u, 0, 1), np.clip(v, 0.02, 0.98)], 1))
    V, N, T, at, ac, _ = p.low                                        # the second row: dark fingers that close the notches
    V, N = (V * s) @ R.T + base_, N @ R.T
    side = unit(0.6 * out_ + 0.4 * unit(V * [1, 0, 1]))
    B.add(V, unit(0.35 * N + 0.65 * unit(side + [0, 0.35, 0])), T, np.stack([0.05 + 0.5 * np.clip(at, 0, 1), np.clip((0.07 + 0.11 * step(0.45, 1.0, at)) * (1 - 0.4 * ac ** 2), 0.02, 0.98)], 1))


for ti, (y, ring) in enumerate(tiers):
    for k, (turn, reach, lift, pitch, *own) in enumerate(ring):
        pick = own[0] if own else TOPS if ti == 0 or reach < 0.5 else MIDS if ti == 1 else SIDES if abs(abs((turn + np.degrees(yaw) + 180) % 360 - 180) - 90) < 35 else BIGS
        a = np.radians(turn)
        put(HANDS[pick[(k + 2 * ti) % len(pick)]], np.array([np.sin(a) * 0.02, y + lift, np.cos(a) * 0.02]), turn + 1.5 * rng.normal(), pitch + 1.0 * rng.normal(), 3 * rng.normal(), reach * (1 + 0.010 * rng.normal()), y / H, 0.06 if front else (0.17, 0.17, 0.05, 0.02, 0, 0)[ti])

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
# A second ring of small fingers hangs close under the hat, so it grows into the first tier without a step.


def cap(k=7):
    """The leader: a small round hat whose hem ends in blunt fingers of different length."""
    r, lobes = np.random.default_rng(41), []
    for i in range(k):
        a = 2 * np.pi * (i + 0.16 * r.uniform(-1, 1)) / k + 0.35
        d, ln, w = np.array([np.sin(a), 0, np.cos(a)]), (1.10, 0.70, 0.86, 0.72, 1.12, 0.66, 0.84)[i], 1 + 0.10 * r.uniform(-1, 1)
        lobes.append(Lobe([d * 0.004 + [0, 3.110, 0], d * 0.034 + [0, 3.045, 0], d * 0.064 + [0, 2.985, 0], d * (0.070 + 0.048 * ln) + [0, 2.985 - 0.062 * ln, 0]], np.array([0.024, 0.031, 0.034, 0.033]) * w, 1.0))
    if front:                                                           # a long slender hat
        lobes = [Lobe([np.array(q.pts[1]) * [0.6, 0, 0.6] + [0, 3.04, 0], unit(q.pts[1] * [1, 0, 1]) * 0.064 + [0, 2.93, 0], unit(q.pts[1] * [1, 0, 1]) * 0.100 + [0, 2.845, 0], unit(q.pts[1] * [1, 0, 1]) * (0.110 + 0.026 * (q.pts[2][1] - q.pts[3][1]) / 0.06) + [0, 2.845 - 1.1 * (q.pts[2][1] - q.pts[3][1]), 0]], q.radii * [0.9, 1.1, 1.22, 1.15], 1.0) for q in lobes]
    core = [(0, 3.158, 0), (0, 3.05, 0), (0, 2.94, 0), (0, 2.85, 0)] if front else [(0, 3.158, 0), (0, 3.06, 0), (0, 2.965, 0)]
    f = melt([lambda P: tube(P, core, [0.020, 0.040, 0.074, 0.104] if front else [0.022, 0.044, 0.076])] + [lambda P, q=q: q.far(P) for q in lobes], 0.034 if front else 0.020)
    p = Part('cap', f, (-0.27, 2.66, -0.27) if front else (-0.21, 2.83, -0.21), (0.27 if front else 0.21, 3.20, 0.27 if front else 0.21), 0.0075, 900, None, keep=lambda V: normals(f, V.astype(F32), 0.005)[:, 1] > -0.75)
    p.lobes = lobes
    return p


CAP, = pieces(section(__file__, 'def cap(', '# trunk\n') + ('right' if right else 'front' if front else ''), [cap()], (0.010, 0.024, 0.045))
t = CAP.along
v = (0.66 + 0.22 * step(0.30, 1.0, t) - 0.12 * step(0.1, -0.7, CAP.N[:, 1])) * (1 - 0.72 * np.clip((1 - CAP.open) * 1.15, 0, 1) ** 1.1)
if front:
    v = (0.22 + 0.62 * np.clip(CAP.N @ unit(np.array([-0.80, 0.30, 0.52])), 0, 1) ** 1.2) * (1 - 0.72 * np.clip((1 - CAP.open) * 1.15, 0, 1) ** 1.1)
B.add(CAP.V, unit(0.62 * CAP.N + 0.38 * unit(unit(CAP.V * [1, 0, 1]) + [0, 0.45, 0])), CAP.T, np.stack([0.25 + 0.50 * t, v], 1))
V, N, T, al, ac, _ = fringe(8, 2.90, 0.050, 0.150, 0.170, 0.036, 0.75) if front else fringe(8, 2.985, 0.030, 0.112, 0.130, 0.030, 0.75)
B.add(V, unit(0.40 * N + 0.60 * unit(unit(V * [1, 0, 1]) + [0, 0.45, 0])), T, np.stack([0.2 + 0.6 * np.clip(al, 0, 1), (0.24 + 0.34 * step(0.35, 1.0, al)) * (1 - 0.35 * ac ** 2)], 1))

# trunk
# A stout column with a few broad soft folds that run down into the roots.
FOLDS = ((1.32, 0.40, 0.94), (0.12, 0.36, 0.90), (-1.32, 0.40, 1.0), (-2.46, 0.38, 0.90), (2.69, 0.38, 0.84))      # direction, half width, strength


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
    r = np.interp(Y, [0, 0.45, 1.1], [0.170, 0.162, 0.140]) + foot * (0.012 + 0.045 * f ** 1.5) + root * 0.165 * f ** 4.0 + 0.010 * (f - 0.45) * np.exp(-Y / 0.7)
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
pal = palette([(0.00, '030b0a', '030b0a', '030b0a'), (0.12, '092223', '0a2321', '0b241f'), (0.24, '113233', '133431', '14352f'), (0.36, '1f4742', '22493f', '244a3c'), (0.48, '335e53', '37614f', '3b6349'), (0.62, '497862', '4e7c5f', '547f55'), (0.76, '63956f', '6a9a6a', '739d5d'), (0.90, '82b885', '8abe7f', '98c26c'), (1.00, '9ad396', 'a4da8f', 'b6de78')], seed=4)
if front:                                                             # a warmer green than the pines at the back
    pal = palette([(0.00, '030a05', '030a05', '030a05'), (0.12, '091f14', '0b2212', '102410'), (0.24, '11301f', '16331b', '1f3817'), (0.36, '1f4631', '294c29', '365221'), (0.48, '316041', '41693a', '557030'), (0.62, '477a50', '5b8548', '738c3c'), (0.76, '619562', '799f56', '94a84a'), (0.90, '7fae74', '99ba66', 'b6c45a'), (1.00, '94bf84', 'aecb76', 'cad468')])
if right:                                                             # blue-green in the shade, yellow-green in the light
    pal = palette([(0.00, '030b0a', '030b08', '030a05'), (0.12, '092223', '0a221a', '102410'), (0.24, '113233', '143326', '1f3817'), (0.36, '1f4742', '244b36', '365221'), (0.48, '335e53', '3a6447', '557030'), (0.62, '497862', '528250', '738c3c'), (0.76, '63956f', '6f9c5e', '94a84a'), (0.90, '82b885', '8fbc70', 'b6c45a'), (1.00, '9ad396', 'a6d27f', 'cad468')])
Vw, Nw, Tw = np.concatenate(B.V), np.concatenate(B.N), np.concatenate(B.T)
see = sky(Vw, Nw, Tw)
print('open sky, tenths', np.round(np.percentile(see, [5, 25, 50, 75, 95]), 2))
i = 0
for uv_ in B.UV:                                    # dark where the tier above covers a branch
    low_ = 0.40 + 0.22 * step(2.15, 2.70, Vw[i:i + len(uv_), 1])
    uv_[:, 1] = np.clip(uv_[:, 1] * (low_ + (1.06 - low_) * step(0.08, 0.66, see[i:i + len(uv_)])), 0.02, 0.98)
    i += len(uv_)
import shown
shown.lay('pine_right' if right else 'pine_front' if front else 'pine_tall' if tall else 'pine', B)              # the light that the painting shows on this tree
nt, V = save_plant(out, 'pine', B, pal, wood, wood_size=512)
print(f'{time.time() - t0:5.1f}s', nt, 'triangles, height', round(float(V[:, 1].max()), 2), 'width', np.round(V.max(0) - V.min(0), 2))
