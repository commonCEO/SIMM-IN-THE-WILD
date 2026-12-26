"""Twin birch after the painting: two white trunks from one foot, forked branches, and separate weeping umbrellas of plump leaves with strands below.
Trunks, branches, bark marks and umbrellas sit where the painting shows them; each umbrella has a second one straight behind it, so the gaps stay open and the tree is full from the side.
Run: python3 build_birch.py <out.glb> [seed]"""
import sys, time
from clay import *
from foliage import *

out = sys.argv[1]
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 8
t0 = time.time()
rng = np.random.default_rng(seed)


def pic(X, Y, z=0.0):
    """Point of the enlarged painting (3 pixels to one painted pixel, 580 to the metre, foot at 705, 1656, seen 19 degrees from above) to metres on the tree."""
    return np.array([(X - 705) / 580, (1656 - Y) / 548 + 0.344 * z, z])


# wood: (points, radii), first the two trunks
A = [pic(668, 1672, 0.02), pic(645, 1420, 0.03), pic(608, 1150, 0.03), pic(594, 900, 0.02), pic(604, 740, 0.01), pic(618, 640, 0.0), pic(590, 530, 0.0), pic(556, 440, 0.0)]
C = [pic(818, 1672, -0.02), pic(842, 1400, -0.02), pic(886, 1150, -0.02), pic(908, 940, 0.0), pic(914, 760, 0.0), pic(905, 680, 0.0)]
limbs = [(A, [0.110, 0.102, 0.086, 0.066, 0.054, 0.040, 0.030, 0.018]), (C, [0.138, 0.130, 0.118, 0.104, 0.092, 0.070])]


def limb(*pts, r=0.045, end=0.40):
    n = len(pts) - 1
    limbs.append(([np.asarray(p, float) for p in pts], [r * (1 - (1 - end) * i / n) for i in range(n + 1)]))


limb(pic(570, 1060, 0.03), pic(500, 955, 0.10), pic(400, 880, 0.16), pic(306, 806, 0.20), r=0.046)                 # left trunk, low left with a fork
limb(pic(425, 900, 0.15), pic(368, 895, 0.18), pic(312, 884, 0.20), r=0.026)
limb(pic(500, 955, 0.10), pic(488, 905, 0.12), pic(484, 865, 0.12), r=0.022)
limb(pic(585, 830, 0.02), pic(540, 745, 0.08), pic(470, 695, 0.14), pic(420, 640, 0.16), r=0.040)
limb(pic(625, 1040, 0.03), pic(668, 960, 0.08), pic(716, 872, 0.12), r=0.036)
limb(pic(612, 700, 0.01), pic(655, 640, 0.05), pic(668, 560, 0.06), pic(650, 480, 0.05), r=0.030)
limb(pic(600, 560, 0.0), pic(520, 470, 0.04), pic(420, 400, 0.08), r=0.028)
limb(pic(595, 780, 0.0), pic(540, 660, -0.20), pic(440, 560, -0.36), r=0.036)
limb(pic(870, 1080, 0.02), pic(824, 950, 0.08), pic(782, 872, 0.12), r=0.036)                                        # right trunk
limb(pic(945, 960, 0.02), pic(1020, 860, 0.08), pic(1085, 815, 0.12), pic(1214, 764, 0.18), r=0.056, end=0.36)
limb(pic(1060, 832, 0.11), pic(1108, 750, 0.14), pic(1150, 670, 0.16), r=0.032)
limb(pic(905, 740, 0.0), pic(862, 620, 0.04), pic(818, 510, 0.06), pic(800, 400, 0.04), r=0.054, end=0.34)
limb(pic(885, 660, 0.02), pic(888, 540, 0.04), pic(888, 360, 0.04), pic(870, 250, 0.03), r=0.042)
limb(pic(890, 500, 0.04), pic(930, 400, 0.06), pic(990, 320, 0.08), r=0.034)
limb(pic(925, 740, 0.0), pic(970, 620, 0.02), pic(1020, 510, 0.04), pic(1070, 400, 0.04), pic(1090, 260, 0.02), r=0.056, end=0.30)
limb(pic(985, 605, 0.03), pic(1050, 580, 0.05), pic(1115, 562, 0.07), pic(1200, 520, 0.08), r=0.030)
limb(pic(920, 760, 0.0), pic(1000, 640, -0.20), pic(1140, 520, -0.40), r=0.044)
limb(pic(905, 720, 0.0), pic(880, 560, -0.20), pic(900, 380, -0.36), r=0.040)


def wood_f(P):
    d = np.full(len(P), 9.0, F32)
    for pts, rad in limbs:
        d = smin(d, tube(P, pts, rad, 0.02), 0.026)
    for k in range(7):
        a = k * 0.9 + 0.2
        c, s = np.cos(a), np.sin(a)
        d = smin(d, tube(P, [(0.13 * c + 0.06, 0.09, 0.07 * s), (0.20 * c + 0.06, 0.02, 0.14 * s), (0.26 * c + 0.06, -0.04, 0.21 * s)], [0.050, 0.038, 0.020], 0.01), 0.05)
    return d + 0.003 * noise(P * np.array([10, 4, 10], F32), 1.0, 3)


# bark marks of the front: place in the picture, half width, half height; the back gets its own from noise
MARKS = [(652, 1196, 26, 11), (586, 1270, 20, 10), (612, 1342, 28, 13), (690, 1400, 18, 6), (645, 1508, 26, 7), (566, 1146, 14, 8), (612, 1010, 16, 5), (590, 930, 12, 5), (700, 1560, 20, 7), (640, 1600, 16, 8),
         (905, 1250, 40, 16), (850, 1406, 26, 11), (880, 1482, 24, 13), (800, 1530, 20, 10), (965, 1002, 22, 12), (936, 1106, 18, 10), (926, 838, 20, 10), (872, 1056, 16, 7), (850, 1100, 12, 9), (790, 1320, 14, 9), (770, 1600, 20, 9), (900, 1340, 14, 5), (870, 900, 14, 5), (905, 720, 15, 5), (860, 1620, 18, 12)]


def wood_paint(P, N):
    c = np.repeat(hexc('f0dfca')[None], len(P), 0) * (1 + 0.035 * fbm(P * np.array([6, 9, 6], F32), 2.0, 2, 5)[:, None])
    c = c * (1 - 0.10 * step(0.2, 0.7, fbm(P * np.array([5.0, 20.0, 5.0], F32), 1.0, 2, 8)))[:, None]
    X, Y = P[:, 0] * 580 + 705, 1656 - (P[:, 1] - 0.344 * P[:, 2]) * 548
    X, Y = X + 5 * noise(P, 20.0, 41), Y + 5 * noise(P, 20.0, 42)
    k = np.zeros(len(P))
    for mx, my, hw, hh in MARKS:
        k = np.maximum(k, step(1.0, 0.62, np.abs((X - mx) / hw) ** 2.0 + np.abs((Y - my) / hh) ** 1.6))
    k = k * (N[:, 2] > -0.15) * step(0.034, 0.05, P[:, 1])
    q = P * np.array([8.0, 24.0, 8.0], F32)
    back = step(0.44, 0.54, noise(q, 1.0, 21)) * step(0.0, 0.10, P[:, 1]) * step(-0.10, -0.35, N[:, 2])
    fine = 0.30 * step(0.42, 0.55, noise(P * np.array([14.0, 46.0, 14.0], F32), 1.0, 33))
    k = np.clip(np.maximum(np.maximum(k * 0.92, back * 0.85), fine), 0, 1)[:, None]
    c = c * (1 - k) + hexc('3a261c') * k
    foot = step(0.16, 0.0, P[:, 1] + 0.05 * noise(P, 9.0, 2))[:, None]
    c = c * (1 - 0.62 * foot) + hexc('75644c') * 0.62 * foot
    g = (0.30 * step(0.1, -0.7, N[:, 1]))[:, None]
    return c * (1 - g) + hexc('b9a78c') * g


wood = [Part('wood', wood_f, (-0.90, -0.06, -0.62), (1.05, 2.95, 0.50), 0.0125, 5400, wood_paint, keep=lambda V: V[:, 1] > -0.03)]


def make_wood():
    build(wood, log=lambda s: print(f'{time.time() - t0:5.1f}s', s))
    shade(wood, union(wood), reach=0.20, n=16, steps=4, ground=0.0)


cached(section(__file__, '# wood', '# leaves'), wood, make_wood)

# leaves: X and Y of the top of an umbrella, half width, height of its dome, strands (X from the middle, Y of the end), depth, brightness
CLUMPS = [(545, 118, 150, 120, ((-115, 340), (-30, 400), (70, 390), (140, 330)), 0.00, 0.66), (350, 296, 148, 116, ((-130, 500), (-60, 545), (20, 560), (110, 520)), 0.10, 0.70),
          (696, 362, 112, 108, ((-70, 520), (-15, 610), (38, 745), (90, 660)), -0.05, 0.48), (190, 536, 145, 122, ((-125, 800), (-80, 870), (-10, 1050), (65, 1000), (112, 860)), 0.20, 0.66),
          (420, 548, 108, 104, ((-60, 700), (0, 760), (42, 840), (90, 760)), 0.16, 0.62), (405, 918, 78, 62, ((-62, 1020), (-10, 1215), (45, 1060), (66, 1150)), 0.20, 0.44),
          (742, 774, 104, 84, ((-90, 920), (-8, 1100), (34, 1020), (90, 900)), 0.14, 0.48), (1060, -6, 160, 126, ((-140, 210), (-60, 235), (40, 210), (125, 210)), 0.00, 0.72),
          (828, 108, 86, 104, ((-70, 300), (-20, 372), (42, 380)), 0.08, 0.68), (1085, 165, 92, 104, ((-70, 330), (0, 440), (62, 420)), 0.14, 0.70), (1270, 158, 92, 112, ((-60, 400), (10, 425), (62, 380)), 0.04, 0.58),
          (930, 188, 76, 92, ((-40, 330), (22, 360)), 0.16, 0.66), (1400, 428, 112, 122, ((-80, 740), (-10, 820), (60, 700), (92, 640)), 0.06, 0.50), (1190, 548, 130, 112, ((-112, 700), (-40, 780), (40, 800), (112, 900)), 0.18, 0.54),
          (1165, 822, 54, 60, ((-38, 960), (0, 1165), (34, 1010)), 0.20, 0.38), (1012, 732, 46, 46, ((-20, 830), (20, 850)), 0.10, 0.28), (488, 852, 58, 46, ((-30, 930), (30, 950)), 0.06, 0.36),
          (1312, 690, 60, 70, ((-20, 880), (30, 930)), -0.05, 0.38), (722, 292, 58, 60, ((0, 420),), 0.00, 0.56), (962, 420, 70, 62, ((-30, 560), (30, 520)), -0.08, 0.34), (850, 352, 50, 50, ((0, 440),), -0.06, 0.38)]
BEHIND = [(k, z) for k, z in ((0, -0.34), (1, -0.36), (2, -0.42), (3, -0.26), (4, -0.34), (7, -0.36), (8, -0.34), (9, -0.32), (10, -0.38), (12, -0.34), (13, -0.40), (6, -0.30))]
B = Bunch()
LEAVES = [oval(4, 0.26, 0.06), oval(3, 0.24, 0.05)]
SOFT = pic(700, 700, 0.0)


def leaf(L, p, d, m, l, v, soft):
    al, sd, up, T = L
    F = frame(d, m)
    P = p + np.outer(sd * l * 0.40, F[:, 0]) + np.outer(al * l, F[:, 1]) + np.outer(up * l, F[:, 2])
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    q = T if (fn * F[:, 2]).sum() > 0 else T[:, ::-1]
    fn = fn if q is T else -fn
    N = np.zeros_like(P)
    for j in range(3):
        np.add.at(N, q[:, j], fn)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    o = P - soft
    o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)
    w = P - SOFT
    w /= np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-9)
    N = 0.50 * N + 0.34 * o + 0.16 * w
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    v = v - 0.08 * np.abs(sd) - 0.14 * np.clip(0.3 - al, 0, 1) / 0.3
    B.add(P, N, q, np.stack([np.clip(0.06 + 0.90 * al, 0, 1), np.clip(v, 0.02, 0.98)], 1))


def tassel(p, ln, w, face, tone, s, L, arc=2.3):
    """A hanging bunch: round on top, ending in a point, its leaves overlapping downwards. face: the direction that is seen."""
    soft = p - [0, ln * 0.40, 0] - 0.05 * face
    core(B, p - [0, w * 0.16 + ln * 0.30, 0], 1.0, 0.05, squash=(w * 0.34, ln * 0.33, w * 0.34))
    rows = max(3, int(round(ln / (0.60 * s))))
    af, bow = np.arctan2(face[2], face[0]), 0.05 * ln * rng.normal()
    for i in range(rows):
        u = (i + 0.25) / rows
        r = 0.5 * w * min(1.0, (u / 0.16) ** 0.5) * (1.0 if u < 0.30 else max(0.10, 1 - 1.12 * (u - 0.30) ** 0.85))
        sz = s * (1.06 - 0.40 * u)
        n = max(2, int(round(2 * arc * r / (0.66 * sz)))) if u < 0.80 else 2
        for k in range(n):
            a = af + arc * (2 * (k + 0.5) / n - 1) + (0.5 * (i % 2) + 0.16 * rng.normal()) * 2 * arc / n
            o = np.array([np.cos(a), 0, np.sin(a)])
            d = np.array([0, -1.0, 0]) + o * (1.00 - 0.95 * min(u * 2.2, 1.0)) + 0.13 * rng.normal(size=3)
            m = o * (0.40 + 0.60 * min(u * 3, 1)) + np.array([0, 1.0 - 0.72 * min(u * 3, 1), 0])
            q = p + o * r * (0.78 + 0.16 * rng.random()) + np.array([bow * u * u, -ln * u * 0.92, 0])
            leaf(L, q, d / np.linalg.norm(d), m, sz * (1 + 0.10 * rng.normal()), tone + 0.20 * (1 - u) ** 2 - 0.20 * u + 0.05 * rng.normal(), soft)


def weep(X, Y, w, hd, strands, z, tone, s, L):
    """One umbrella: tassels on a flat dome; those on the rim reach down to the painted ends of the strands."""
    W, D = w / 580, w / 580 * 0.74
    side = 1.0 if z >= 0 else -1.0
    fat = min(1.0, 0.62 + 0.34 * w / 110)                                                           # small umbrellas get thin tassels
    tassel(pic(X, Y, z) + [0.02 * rng.normal(), -0.02, 0], 0.14 + 0.45 * hd / 548, 0.23 * fat, np.array([0, 0, side]), tone + 0.04, s, L)
    for rr, dy, kw, ln in ((0.52, 0.16, 0.22, 0.17 + 0.40 * hd / 548), (0.94, 0.58, 0.20, 0.17 + 0.62 * hd / 548)):
        n = max(4, int(round(2 * np.pi * rr * (W + D) / 2 / (0.170 * fat))))
        a0 = rng.random() * 6.28
        for k in range(n):
            a = a0 + 2 * np.pi * (k + 0.13 * rng.normal()) / n
            o = np.array([np.cos(a), 0, np.sin(a)])
            p = pic(X + rr * w * o[0], Y + dy * hd * (1 + 0.15 * rng.normal()), z + rr * D * o[2])
            tassel(p, ln * fat ** 2 * (1 + 0.16 * rng.normal()), kw * fat * (1 + 0.10 * rng.normal()), o, tone + 0.04 * (rr < 0.6) - 0.02 * (rr > 0.6) + 0.03 * rng.normal(), s * (0.55 + 0.45 * fat), L)
    for i, (dx, Ye) in enumerate(strands):                                                              # the long ones end where the painting ends them
        f = np.sqrt(max(0.05, 1 - (dx / w) ** 2)) * D * (0.85 if i % 2 == 0 else 0.45) * side
        p, e = pic(X + dx * 0.94, Y + 0.62 * hd, z + f), pic(X + dx, Ye, z + f)
        ln = p[1] - e[1]
        if ln > 0.16:
            tassel(p, ln, min(0.185, 0.115 + 0.16 * ln) * fat, np.array([dx / w * 0.8, 0, side]), tone - 0.02, s * 0.92, L, arc=2.0)


for q in CLUMPS:
    weep(*q, 0.120, LEAVES[0])
for k, z in BEHIND:
    X, Y, w, hd, strands, _, tone = CLUMPS[k]
    weep(X, Y + 14, w * 0.90, hd * 0.9, tuple((dx * 0.9, Ye - 40) for dx, Ye in strands[::2]), z, tone - 0.06, 0.140, LEAVES[1])
Vw, Nw, Tw = np.concatenate(B.V), np.concatenate(B.N), np.concatenate(B.T)
see = sky(Vw, Nw, Tw, cell=0.045, reach=0.7)
i, keep = 0, []
for uv_ in B.UV:                                            # dark inside, between and under the umbrellas; a leaf that no light reaches is left out
    s_ = see[i:i + len(uv_)]
    keep.append(len(uv_) == 12 or s_.max() > 0.085)
    uv_[:, 1] = np.clip(uv_[:, 1] * (0.42 + 0.70 * step(0.08, 0.66, s_)), 0.02, 0.98)
    i += len(uv_)
print(keep.count(False), 'hidden leaves of', len(keep), 'left out')
C_ = Bunch()
j = 0
for V_, N_, T_, uv_, k_ in zip(B.V, B.N, B.T, B.UV, keep):
    if k_:
        C_.add(V_, N_, T_ - j, uv_)
    j += len(V_)
B = C_
pal = palette([(0.0, '26300c', '323d0f', '414c12'), (0.25, '4a5514', '626e18', '7c841e'), (0.50, '7f861e', 'a3a326', 'c0b830'), (0.72, 'b2ac2b', 'd6c838', 'ebd94a'), (0.88, 'd6c73c', 'eede55', 'f8ea72'), (1.0, 'ebdb5e', 'f8ec7e', 'fdf4a6')])
nt, V = save_plant(out, 'birch', B, pal, wood, wood_size=1024)
print(f'{time.time() - t0:5.1f}s', nt, 'triangles, height', round(float(V[:, 1].max()), 2), 'width', np.round(V.max(0) - V.min(0), 2))
