"""Oak after the painting: thick rooted trunk, open fork, about thirty balls of round leaves.
Run: python3 build_oak.py <out.glb> [seed]"""
import sys, time
from clay import *
from foliage import *

out = sys.argv[1]
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 11
t0 = time.time()
rng = np.random.default_rng(seed)

# crown: balls on a wide dome, open underneath in front so the fork shows
CROWN_C, CROWN_R = np.array([0.0, 2.36, 0.0]), np.array([1.30, 0.86, 1.22])
balls = []
n = 29
for i in range(n):
    y = 1 - (i + 0.5) / n * 1.30
    a = i * 2.39996 + 0.4
    q = np.array([np.sqrt(max(0, 1 - y * y)) * np.cos(a), y, np.sqrt(max(0, 1 - y * y)) * np.sin(a)])
    r = 0.290 * (1 + 0.12 * rng.normal())
    k = 0.90 + 0.10 * rng.random()
    balls.append((CROWN_C + q * CROWN_R * k, q, r))
for i in range(6):  # inner filling so the crown is never hollow
    a = i * 1.047 + 0.3
    balls.append((CROWN_C + np.array([0.55 * np.cos(a), 0.10 + 0.12 * (i % 2), 0.55 * np.sin(a)]), np.array([np.cos(a), 0.6, np.sin(a)]), 0.36))

# wood
FORK = np.array([0.0, 1.18, 0.0])
limbs = []
order = sorted(range(n), key=lambda i: balls[i][0][1])
for i in order[:9]:
    limbs.append(balls[i][0])
limbs += [balls[order[14]][0], balls[order[19]][0], CROWN_C + [0, 0.3, 0]]
roots = []
for k in range(7):
    a = 2 * np.pi * k / 7 + 0.25 * rng.normal()
    L = 0.68 + 0.13 * rng.random()
    d = np.array([np.cos(a), 0, np.sin(a)])
    roots.append((a, d, L))


def trunk_f(P):
    d = cone(P, (0, 0.10, 0), (0.01, 0.75, 0.0), 0.315, 0.262)
    d = smin(d, cone(P, (0.01, 0.75, 0.0), FORK, 0.262, 0.275), 0.06)
    for a, dr, L in roots:
        side = np.array([-dr[2], 0, dr[0]])
        w = 0.06 * np.sin(a * 3.1)
        pts = [np.array([0, 0.44, 0]) + dr * 0.17, np.array([0, 0.165, 0]) + dr * 0.36, np.array([0, 0.050, 0]) + dr * (L * 0.80) + side * w, np.array([0, -0.045, 0]) + dr * L + side * w * 1.6]
        d = smin(d, tube(P, pts, [0.10, 0.098, 0.066, 0.034], 0.02), 0.075)
    for m in limbs:
        v = m - FORK
        mid = FORK + v * 0.45 + np.array([0, 0.10, 0]) + v * [0.08, 0, 0.08]
        e = tube(P, [FORK + [0, -0.12, 0] + v * 0.05, mid, m], [0.135, 0.082, 0.045], 0.05)
        d = smin(d, e, 0.09)
    ang = np.arctan2(P[:, 2], P[:, 0])
    rad = np.hypot(P[:, 0], P[:, 2])
    low = step(1.55, 1.0, P[:, 1])
    g = np.sin(ang * 9 + 1.6 * np.sin(P[:, 1] * 2.6) + 1.2 * noise(P * np.array([3, 1.2, 3], F32), 1.0, 7))
    groove = step(0.45, 1.0, g) * low * step(0.10, 0.18, rad)
    return d + 0.016 * groove + 0.006 * noise(P * np.array([9, 3.0, 9], F32), 1.0, 8)


def trunk_paint(P, N):
    ang = np.arctan2(P[:, 2], P[:, 0])
    rad = np.hypot(P[:, 0], P[:, 2])
    low = step(1.55, 1.0, P[:, 1])
    g = np.sin(ang * 9 + 1.6 * np.sin(P[:, 1] * 2.6) + 1.2 * noise(P * np.array([3, 1.2, 3], F32), 1.0, 7))
    c = np.repeat(hexc('8a5c36')[None], len(P), 0) * (1 + 0.10 * fbm(P * np.array([5, 1.6, 5], F32), 2.0, 3, 9)[:, None])
    groove = (step(0.35, 1.0, g) * low * step(0.10, 0.18, rad))[:, None]
    c = c * (1 - groove) + hexc('5b3a21') * groove
    ridge = (step(-0.35, -0.95, g) * low * 0.45)[:, None]
    c = c * (1 - ridge) + hexc('a87547') * ridge
    moss = (step(0.30, 0.02, P[:, 1]) * step(-0.15, 0.55, fbm(P, 5.0, 2, 13) + 0.45 * N[:, 1]))[:, None] * 0.75
    c = c * (1 - moss) + hexc('77802f') * moss
    dark = step(1.35, 2.0, P[:, 1])[:, None] * 0.45
    return c * (1 - dark) + hexc('4d3420') * dark


wood = [Part('wood', trunk_f, (-1.05, -0.06, -1.05), (1.05, 2.75, 1.05), 0.0190, 6000, trunk_paint, keep=lambda V: V[:, 1] > -0.03)]


def make_wood():
    build(wood, log=lambda s: print(f'{time.time() - t0:5.1f}s', s))
    FW = union(wood)

    def FA(P):
        d = FW(P)
        for c, q, r in balls:
            d = np.minimum(d, sphere(P, c, r * 0.95))
        return d
    shade(wood, FA, reach=0.34, n=20, steps=5, ground=0.0)


cached(section(__file__, '# crown', '# leaves') + str(seed), wood, make_wood)

# leaves
B = Bunch()
L = petal(na=4, m=2, dome=0.50, bend=0.62, tip=0.50, belly=0.50)
SUN = np.array([-0.62, 0.70, 0.18])


def sun(p, nrm):
    """0 shade, 1 sun: upper side of each ball and upper part of the crown, darker where balls meet."""
    h = np.clip((p[1] - 1.55) / 1.75, 0, 1)
    s = 0.04 + 0.56 * np.clip(0.5 + 0.5 * nrm[1], 0, 1) ** 1.9 + 0.30 * h ** 1.3
    q = p + nrm * 0.10
    d = min(np.linalg.norm(q - c) - r for c, _, r in balls)
    return float(s - 0.34 * np.clip(-d / 0.14, 0, 1))


for c, q, r in balls:
    ax = q * [1, 0.55, 1] + [0, 0.80, 0]
    ax /= np.linalg.norm(ax)
    core(B, c, r * 0.80, 0.02, squash=(1, 0.92, 1))
    others = [(c2, r2) for c2, _, r2 in balls if c2 is not c]
    A = frame(ax, (0.3, 0, 1) if ax[1] > 0.95 else (0, 1, 0))
    ph0 = rng.random() * 6.28
    dirs = [ax]
    for cnt, pol in ((5, 56), (7, 97)):
        for k in range(cnt):
            ph = ph0 + pol + 2 * np.pi * (k + 0.12 * rng.normal()) / cnt
            th = np.radians(pol + 5 * rng.normal())
            dirs.append(np.cos(th) * ax + np.sin(th) * (np.cos(ph) * A[:, 0] + np.sin(ph) * A[:, 2]))
    for d in dirs:
        p = c + d * r * 0.86 * np.array([1, 0.92, 1])
        if any(((p - a) ** 2).sum() < (b * 0.93) ** 2 for a, b in others):
            continue
        rosette(B, L, p, d + [0, 0.12, 0], r * 0.82, rng, sun, n=6, inner=3, wid=0.55, spread=80, droop=0.34, soft=c, mix_n=0.30, fall=0.15, tone=0.03 * rng.normal())
pal = palette([(0.0, '0c2418', '12301d', '183a20'), (0.25, '1a4423', '245628', '316a2c'), (0.50, '2f6a2a', '44822c', '5f9a32'), (0.72, '5a8f2c', '80a934', 'a3c03c'), (0.88, '8eae34', 'b5c640', 'd3d851'), (1.0, 'c3ca48', 'e4de60', 'f6ee8c')])
nt, V = save_plant(out, 'oak', B, pal, wood)
print(f'{time.time() - t0:5.1f}s', nt, 'triangles, height', round(float(V[:, 1].max()), 2), 'width', np.round(V.max(0) - V.min(0), 2))
