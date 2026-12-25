"""Twin birch after the painting: two white trunks with dark marks and yellow, hanging bunches of small round leaves.
Run: python3 build_birch.py <out.glb> [seed]"""
import sys, time
from clay import *
from foliage import *

out = sys.argv[1]
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 8
t0 = time.time()
rng = np.random.default_rng(seed)

# two leaning trunks from one foot, each with forks (points in metres)
A = [np.array(p, float) for p in [(-0.10, 0.0, 0.02), (-0.17, 0.75, 0.04), (-0.24, 1.55, 0.02), (-0.30, 2.25, 0.0), (-0.34, 2.75, -0.02)]]
C = [np.array(p, float) for p in [(0.10, 0.0, -0.02), (0.22, 0.80, -0.03), (0.30, 1.65, -0.02), (0.36, 2.45, 0.0), (0.40, 3.05, 0.02)]]
RA, RC = [0.105, 0.088, 0.074, 0.052, 0.030], [0.118, 0.100, 0.084, 0.060, 0.032]


def at(pts, y):
    ys = [p[1] for p in pts]
    return np.array([np.interp(y, ys, [p[k] for p in pts]) for k in range(3)])


limbs = []  # (start, end)
for pts, y, a, L, rise in [(A, 1.10, 200, 0.62, 0.42), (A, 1.35, 20, 0.36, 0.45), (A, 1.55, 110, 0.60, 0.50), (A, 1.75, 255, 0.55, 0.55), (A, 2.0, 165, 0.60, 0.50), (A, 2.25, 330, 0.40, 0.45),
                           (C, 1.20, 175, 0.34, 0.45), (C, 1.42, 345, 0.70, 0.45), (C, 1.65, 70, 0.66, 0.50), (C, 1.85, 285, 0.62, 0.55), (C, 2.1, 10, 0.66, 0.55), (C, 2.35, 130, 0.50, 0.50), (C, 2.6, 300, 0.45, 0.42)]:
    s = at(pts, y)
    t = np.radians(a)
    limbs.append((s, s + np.array([np.cos(t) * L, rise, np.sin(t) * L])))


def wood_f(P):
    d = tube(P, A, RA, 0.03)
    d = smin(d, tube(P, C, RC, 0.03), 0.05)
    for s, e in limbs:
        m = (s + e) / 2 + np.array([0, -0.05, 0])
        d = smin(d, tube(P, [s + [0, -0.05, 0], m, e], [0.044, 0.032, 0.018], 0.01), 0.035)
    for k in range(7):
        a = k * 0.9 + 0.2
        c, s = np.cos(a), np.sin(a)
        d = smin(d, tube(P, [(0.12 * c, 0.13, 0.08 * s), (0.22 * c, 0.04, 0.17 * s), (0.31 * c, -0.03, 0.25 * s)], [0.055, 0.045, 0.022], 0.01), 0.05)
    return d + 0.004 * noise(P * np.array([10, 4, 10], F32), 1.0, 3)


def wood_paint(P, N):
    c = np.repeat(hexc('e6d8c6')[None], len(P), 0) * (1 + 0.035 * fbm(P * np.array([6, 9, 6], F32), 2.0, 2, 5)[:, None])
    q = P * np.array([5.5, 17.0, 5.5], F32)
    lent = step(0.40, 0.55, noise(q, 1.0, 21)) * step(0.0, 0.10, P[:, 1])
    big = step(0.52, 0.64, noise(P * np.array([4.6, 9.0, 4.6], F32), 1.0, 33))
    foot = step(0.20, 0.02, P[:, 1] + 0.05 * noise(P, 9.0, 2))
    k = np.clip(np.maximum(lent * 0.85, big * 0.95), 0, 1)[:, None]
    c = c * (1 - k) + hexc('46322a') * k
    c = c * (1 - 0.75 * foot[:, None]) + hexc('6a5a45') * 0.75 * foot[:, None]
    g = (0.30 * step(0.1, -0.7, N[:, 1]))[:, None]
    return c * (1 - g) + hexc('b9a78c') * g


wood = [Part('wood', wood_f, (-1.05, -0.06, -0.85), (1.15, 3.15, 0.85), 0.0145, 4800, wood_paint, keep=lambda V: V[:, 1] > -0.03)]


def make_wood():
    build(wood, log=lambda s: print(f'{time.time() - t0:5.1f}s', s))
    shade(wood, union(wood), reach=0.20, n=16, steps=4, ground=0.0)


cached(section(__file__, '# two leaning', '# leaves'), wood, make_wood)

# leaves
B = Bunch()
L = petal(na=4, m=2, dome=0.60, bend=0.40, tip=0.35, belly=0.52)
bunches = [(e + [0, 0.05, 0], 0.235 + 0.035 * rng.random()) for _, e in limbs]
bunches += [(A[-1] + [0, 0.02, 0], 0.27), (C[-1] + [0, 0.02, 0], 0.29)]
for s, e in limbs:      # smaller bunches along the longer limbs
    if np.linalg.norm((e - s)[[0, 2]]) > 0.52:
        t = np.array([-(e - s)[2], 0, (e - s)[0]])
        t /= np.linalg.norm(t)
        for sg in (-1, 1):
            bunches.append((s * 0.36 + e * 0.64 + t * sg * 0.20 + [0, 0.10 + 0.05 * rng.normal(), 0], 0.165))


def lit(p, nrm, c, r):
    return float(0.12 + 0.44 * (0.5 + 0.5 * nrm[1]) ** 1.2 + 0.24 * np.clip((p[1] - 1.1) / 1.9, 0, 1) + 0.20 * np.clip((p[1] - c[1]) / r, -1, 1))


for c, r in bunches:
    c = np.asarray(c)
    core(B, c - [0, 0.02, 0], r * 0.62, 0.26, squash=(1, 0.70, 1))
    n = int(34 * (r / 0.24) ** 1.5)
    for i in range(n):                                   # cap: leaves lying over each other from the crown outwards
        y = 1 - (i + 0.5) / n * 1.10
        a = i * 2.39996 + rng.random() * 0.6
        q = np.array([np.sqrt(max(0, 1 - y * y)) * np.cos(a), y, np.sqrt(max(0, 1 - y * y)) * np.sin(a)])
        p = c + q * r * np.array([1, 0.78, 1]) * 0.88
        o = np.array([q[0], 0, q[2]])
        o = o / max(np.linalg.norm(o), 1e-3)
        d = o * (0.45 + 0.4 * (1 - y)) + np.array([0, -0.50 - 0.5 * (1 - y), 0]) + 0.10 * rng.normal(size=3)
        s = 0.135 * (1 + 0.14 * rng.normal())
        B.leaf(L, p - d / np.linalg.norm(d) * s * 0.4, frame(d, q), (s, s * 0.66, s * 0.66), lit(p, q, c, r) - 0.10 * L[3], soft=c, mix_n=0.35, tone=0.04 * rng.normal())
    m = int(12 * (r / 0.24))
    for k in range(m):                                   # strands trailing from the rim
        a = 2 * np.pi * (k + 0.25 * rng.normal()) / m
        o = np.array([np.cos(a), 0, np.sin(a)])
        p = c + o * r * (0.72 + 0.16 * rng.random()) + [0, -r * 0.05, 0]
        cnt = 3 + int(rng.integers(0, 5))
        for i in range(cnt):
            f = i / max(cnt - 1, 1)
            s = 0.120 * (1 - 0.30 * f) * (1 + 0.1 * rng.normal())
            sd = np.cross(o, [0, 1, 0]) * (0.026 * (-1) ** i)
            d = np.array([0, -1, 0]) + o * (0.28 - 0.20 * f) + sd * 6
            B.leaf(L, p + sd, frame(d, o + [0, 0.25, 0]), (s, s * 0.62, s * 0.62), lit(p, o * 0.9, c, r) + 0.03 - 0.16 * f, soft=c + [0, -0.2, 0], mix_n=0.30, tone=0.05 * rng.normal())
            p = p + np.array([0, -s * 0.60, 0]) + o * 0.004
pal = palette([(0.0, '2c3a10', '384a12', '465a16'), (0.25, '52661a', '66791c', '7d8c20'), (0.50, '7f8a1e', '9c9c24', 'b5ae2c'), (0.72, 'a9a428', 'c8b934', 'dcc944'), (0.88, 'd0bd3a', 'e6d252', 'f1df70'), (1.0, 'e8d558', 'f6e77e', 'fdf4b0')], seed=6)
nt, V = save_plant(out, 'birch', B, pal, wood, wood_size=1024)
print(f'{time.time() - t0:5.1f}s', nt, 'triangles, height', round(float(V[:, 1].max()), 2), 'width', np.round(V.max(0) - V.min(0), 2))
