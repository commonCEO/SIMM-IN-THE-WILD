"""Oak after the painting: thick rooted trunk, open fork, about thirty balls of round leaves.
Run: python3 build_oak.py <out.glb> [seed] [drop]. drop: metres the crown hangs lower, for the trees along the top of the picture."""
import sys, time
from clay import *
from foliage import *

out = sys.argv[1]
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 11
drop = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
t0 = time.time()
rng = np.random.default_rng(seed)

# crown: lobes of leaf rosettes with hollows between them, so branches show like in the painting
C0 = np.array([0.0, 2.08 - drop, 0.0])
lobes = [(C0 + [0.02, 0.41, -0.04], np.array([1.02, 0.55, 0.98]))]
for a_, e, y, r in ((8, 1.06, 0.04, 0.44), (172, 1.05, 0.02, 0.45), (232, 1.02, 0.05, 0.45), (302, 1.03, 0.03, 0.44)):            # shoulders, the front stays open and shows the limbs
    a = np.radians(a_ + 5 * rng.normal())
    lobes.append((C0 + [np.cos(a) * e, y, np.sin(a) * e * 0.95], np.array([r, r * 0.80, r]) * (1 + 0.05 * rng.normal())))
for a_, e, y, r in ((52, 0.98, -0.46, 0.42), (104, 0.96, -0.60, 0.46), (150, 1.12, -0.42, 0.38), (205, 0.98, -0.50, 0.42), (268, 0.92, -0.58, 0.44), (330, 1.04, -0.48, 0.42)):   # low lobes at the ends of the big limbs
    a = np.radians(a_ + 5 * rng.normal())
    lobes.append((C0 + [np.cos(a) * e, y, np.sin(a) * e * 0.95], np.array([r, r * 0.60, r]) * (1 + 0.06 * rng.normal())))

# wood
FORK = np.array([0.0, 1.02 - 0.60 * drop, 0.0])
limbs = []
for c, r in lobes:
    limbs.append(c)
roots = []
for k in range(6):
    a = 2 * np.pi * k / 6 + 0.25 * rng.normal()
    L = 0.72 + 0.16 * rng.random()
    d = np.array([np.cos(a), 0, np.sin(a)])
    roots.append((a, d, L))


def trunk_f(P):
    d = cone(P, (0, 0.08, 0), (0.01, 0.56, 0.0), 0.400, 0.285)
    d = smin(d, cone(P, (0.01, 0.56, 0.0), FORK, 0.285, 0.320), 0.06)
    for a, dr, L in roots:
        side = np.array([-dr[2], 0, dr[0]])
        w = 0.06 * np.sin(a * 3.1)
        pts = [np.array([0, 0.44, 0]) + dr * 0.26, np.array([0, 0.165, 0]) + dr * 0.47, np.array([0, 0.050, 0]) + dr * (L * 0.80) + side * w, np.array([0, -0.045, 0]) + dr * L + side * w * 1.6]
        d = smin(d, tube(P, pts, [0.140, 0.135, 0.100, 0.052], 0.02), 0.10)
    for m in limbs:
        v = m - FORK
        mid = FORK + v * 0.45 + np.array([0, 0.03, 0]) + v * [0.12, 0, 0.12]
        e = tube(P, [FORK + [0, -0.14, 0] + v * 0.05, mid, m], [0.170, 0.105, 0.060], 0.05)
        d = smin(d, e, 0.09)
    ang = np.arctan2(P[:, 2], P[:, 0])
    rad = np.hypot(P[:, 0], P[:, 2])
    low = step(1.55, 1.0, P[:, 1])
    g = np.sin(ang * 7 + 2.4 * np.sin(P[:, 1] * 2.6) + 2.0 * noise(P * np.array([3, 1.2, 3], F32), 1.0, 7))
    groove = step(0.45, 1.0, g) * low * step(0.10, 0.18, rad)
    return d + 0.0075 * groove + 0.0065 * noise(P * np.array([9, 3.0, 9], F32), 1.0, 8)


def trunk_paint(P, N):
    ang = np.arctan2(P[:, 2], P[:, 0])
    rad = np.hypot(P[:, 0], P[:, 2])
    low = step(1.55, 1.0, P[:, 1])
    g = np.sin(ang * 7 + 2.4 * np.sin(P[:, 1] * 2.6) + 2.0 * noise(P * np.array([3, 1.2, 3], F32), 1.0, 7))
    c = np.repeat(hexc('8a5c36')[None], len(P), 0) * (1 + 0.10 * fbm(P * np.array([5, 1.6, 5], F32), 2.0, 3, 9)[:, None])
    groove = (step(0.35, 1.0, g) * low * step(0.10, 0.18, rad))[:, None]
    c = c * (1 - 0.55 * groove) + hexc('5b3a21') * 0.55 * groove
    ridge = (step(-0.35, -0.95, g) * low * 0.45)[:, None]
    c = c * (1 - ridge) + hexc('a87547') * ridge
    moss = (step(0.30, 0.02, P[:, 1]) * step(-0.15, 0.55, fbm(P, 5.0, 2, 13) + 0.45 * N[:, 1]))[:, None] * 0.75
    c = c * (1 - moss) + hexc('77802f') * moss
    dark = step(1.35, 2.0, P[:, 1])[:, None] * 0.45
    return c * (1 - dark) + hexc('4d3420') * dark


wood = [Part('wood', trunk_f, (-1.20, -0.06, -1.20), (1.20, 2.55, 1.20), 0.0190, 6000, trunk_paint, keep=lambda V: V[:, 1] > -0.03)]


def make_wood():
    build(wood, log=lambda s: print(f'{time.time() - t0:5.1f}s', s))
    FW = union(wood)

    def FA(P):
        d = FW(P)
        for c, r in lobes:
            d = np.minimum(d, ellipsoid(P, c, r))
        return d
    shade(wood, FA, reach=0.34, n=20, steps=5, ground=0.0)


cached(section(__file__, '# crown', '# leaves') + f'{seed} {drop}', wood, make_wood)

# leaves
B = Bunch()
L = petal(na=5, m=2, dome=0.62, bend=0.62, tip=0.30, belly=0.50)
TOP = max(c[1] + r[1] for c, r in lobes)


def sun(p, nrm):
    """0 shade, 1 sun: upper side of each lobe and upper part of the crown, darker where lobes meet."""
    h = np.clip((p[1] - (TOP - 1.75)) / 1.75, 0, 1)
    d = min((np.linalg.norm((p + nrm * 0.12 - c) / r) - 1) * r.min() for c, r in lobes)
    return float(0.25 + 0.28 * (0.5 + 0.5 * nrm[1]) ** 1.4 + 0.27 * h ** 1.1 - 0.26 * np.clip(0.10 - d, 0, 0.14) / 0.14)


n = lobed(B, L, lobes, rng, 0.330, 0.188, sun, draw=posy, poke=0.55, sink=1.25, inside=0.10, close=0.84, size_var=0.16, crown=C0 - [0, 0.35, 0])
print(f'{time.time() - t0:5.1f}s', n, 'twig ends')
pal = palette([(0.0, '0b1d14', '12291b', '193522'), (0.25, '173823', '24502e', '356936'), (0.50, '2f5d2a', '4f8134', '78a13d'), (0.72, '74962f', 'b0bf3c', 'e0da4e'), (0.88, 'b4ba38', 'e4db4c', 'f8e964'), (1.0, 'd8cc46', 'f4e45e', 'fdf28e')])
nt, V = save_plant(out, 'oak', B, pal, wood)
print(f'{time.time() - t0:5.1f}s', nt, 'triangles, height', round(float(V[:, 1].max()), 2), 'width', np.round(V.max(0) - V.min(0), 2))
