"""Oak after the painting: a straight thick trunk on long roots that lie on the ground, low limbs, and cushions of plump round leaves in nine lobes.
Run: python3 build_oak.py <out.glb> [seed] [drop]. drop: metres the crown hangs lower, for the trees along the top of the picture.
The front (+Z) is laid out after the oak at the left of the painting."""
import sys, time
from clay import *
from foliage import *

out = sys.argv[1]
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 11
drop = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
t0 = time.time()
rng = np.random.default_rng(seed)


def low(p):
    """Hangs a point lower: nothing at the roots, the whole drop from 1.7 m on."""
    p = np.array(p, float)
    p[1] -= drop * np.clip((p[1] - 0.55) / 1.15, 0, 1)
    return p


# crown: lobes of leaf cushions with hollows between them, so branches show like in the painting
lobes = [(low(c), np.array(r) * (1 + 0.03 * rng.normal())) for c, r in (
    ((0.02, 2.56, -0.06), (0.98, 0.52, 0.90)),                                                      # the top
    ((0.98, 2.26, 0.08), (0.46, 0.38, 0.48)), ((1.10, 1.66, 0.16), (0.44, 0.36, 0.44)),              # right, upper and lower
    ((-1.00, 2.24, 0.06), (0.46, 0.38, 0.48)), ((-1.14, 1.72, 0.14), (0.42, 0.34, 0.44)),            # left, upper and lower
    ((-0.16, 1.66, 0.76), (0.56, 0.38, 0.38)),                                                      # the front one before the trunk
    ((0.0, 1.98, -0.36), (0.70, 0.46, 0.40)),                                                       # the dark one inside, seen through the gaps
    ((0.52, 2.04, -0.90), (0.54, 0.48, 0.44)), ((-0.54, 2.10, -0.90), (0.54, 0.50, 0.44)))]          # behind
C0 = low((0, 2.05, 0))

# wood: limbs as (points, radii), roots as (angle, length, side bend)
FORK = low((0.0, 1.00, 0.0))
limbs = [([low(p) for p in pts], rad) for pts, rad in (
    ([(0.08, 0.86, 0.02), (0.40, 1.10, 0.10), (0.78, 1.30, 0.15), (1.10, 1.62, 0.16)], [0.215, 0.140, 0.108, 0.060]),
    ([(0.56, 1.18, 0.12), (0.72, 1.60, 0.10), (0.96, 2.20, 0.08)], [0.090, 0.074, 0.045]),
    ([(0.0, 0.90, -0.02), (0.04, 1.40, 0.02), (0.04, 1.86, 0.10)], [0.240, 0.165, 0.130]),
    ([(0.02, 1.80, 0.10), (-0.13, 2.04, 0.20), (-0.33, 2.36, 0.36)], [0.098, 0.074, 0.056]), ([(0.04, 1.84, 0.10), (0.05, 2.40, 0.28)], [0.104, 0.066]), ([(0.06, 1.80, 0.10), (0.21, 2.05, 0.20), (0.42, 2.38, 0.36)], [0.095, 0.072, 0.054]),
    ([(-0.08, 0.86, 0.02), (-0.42, 1.12, 0.10), (-0.82, 1.32, 0.15), (-1.14, 1.66, 0.14)], [0.205, 0.130, 0.098, 0.056]),
    ([(-0.60, 1.21, 0.12), (-0.78, 1.62, 0.08), (-0.98, 2.18, 0.06)], [0.084, 0.068, 0.042]),
    ([(0.0, 0.92, 0.06), (-0.08, 1.26, 0.44), (-0.18, 1.60, 0.74)], [0.150, 0.100, 0.052]),
    ([(0.05, 0.94, -0.06), (0.28, 1.44, -0.46), (0.52, 1.98, -0.86)], [0.150, 0.100, 0.055]),
    ([(-0.05, 0.94, -0.06), (-0.28, 1.46, -0.46), (-0.54, 2.02, -0.86)], [0.150, 0.100, 0.055]))]
roots = [(np.radians(a + 4 * rng.normal()), L * (1 + 0.05 * rng.normal()), b, w) for a, L, b, w in
         ((2, 0.98, -0.08, 0.92), (64, 0.88, 0.10, 1.08), (128, 0.84, -0.07, 1.0), (184, 0.98, 0.06, 0.92), (236, 0.92, -0.08, 0.95), (302, 0.94, 0.08, 1.0))]


def trunk_f(P):
    d = cone(P, (0, 0.05, 0), (0.01, 0.60, 0.0), 0.355, 0.322)
    d = smin(d, cone(P, (0.01, 0.60, 0.0), FORK, 0.322, 0.335), 0.06)
    for a, L, b, w in roots:
        dr, side = np.array([np.cos(a), 0, np.sin(a)]), np.array([-np.sin(a), 0, np.cos(a)])
        pts = [dr * r + side * b * t * t + [0, y, 0] for r, y, t in ((0.190, 0.68, 0), (0.270, 0.38, 0), (0.385, 0.195, 0.1), (0.560, 0.080, 0.4), (0.745, 0.022, 0.75), (L, -0.040, 1.1))]
        d = smin(d, tube(P, pts, np.array([0.108, 0.136, 0.140, 0.112, 0.080, 0.044]) * w, 0.03), 0.065)
    for pts, rad in limbs:
        d = smin(d, tube(P, pts, rad, 0.05), 0.075)
    return d + 0.0070 * noise(P * np.array([8, 2.2, 8], F32), 1.0, 8) + 0.0035 * np.cos(np.arctan2(P[:, 2], P[:, 0]) * 11 + 2.0 * noise(P * np.array([2.5, 1.0, 2.5], F32), 1.0, 7)) * step(1.25, 0.8, P[:, 1])


def cracks(P):
    """Thin broken lines that run up the trunk and out along the roots. Returns the dark line and the light lip beside it."""
    ang = np.arctan2(P[:, 2], P[:, 0])
    w = ang * 5.2 + 0.85 * noise(P * np.array([2.6, 1.5, 2.6], F32), 1.0, 21) + 0.25 * noise(P * np.array([9, 5, 9], F32), 1.0, 22)
    c = np.round(w)
    f = w - c
    on = step(0.05, 0.30, noise(np.stack([c * 7.31, P[:, 1] * 5.2 + np.hypot(P[:, 0], P[:, 2]) * 3.0, c * 2.17], 1).astype(F32), 1.0, 24)) * step(1.18, 0.95, P[:, 1] + 0.375 * drop)
    return np.exp(-(f / 0.075) ** 2) * on, np.exp(-((f - 0.20) / 0.10) ** 2) * on


def trunk_paint(P, N):
    c = np.repeat(hexc('8c5c36')[None], len(P), 0) * (1 + 0.13 * fbm(P * np.array([5, 1.4, 5], F32), 2.0, 3, 9)[:, None])
    dark, lip = cracks(P)
    c = c * (1 - 0.62 * dark[:, None]) + hexc('44280f') * 0.62 * dark[:, None]
    c = c * (1 + 0.13 * lip[:, None])
    moss = (step(0.34, 0.05, P[:, 1]) * step(0.05, 0.55, fbm(P, 3.6, 2, 13) + 0.55 * N[:, 1]))[:, None] * 0.85
    c = c * (1 - moss) + hexc('6f7a28') * (1 + 0.25 * fbm(P, 26.0, 2, 14)[:, None]) * moss
    up = step(1.25, 2.0, P[:, 1] + drop)[:, None] * 0.40
    return c * (1 - up) + hexc('55371f') * up


wood = [Part('wood', trunk_f, (-1.32, -0.06, -1.10), (1.30, 2.62, 1.10), 0.0190, 7400, trunk_paint, keep=lambda V: V[:, 1] > -0.03)]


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
ROUND, FLAT = oval(5, 0.20, 0.08), oval(4, 0.17, 0.08)
CUSHION = ((6, 1.62, 2.50, 0.41, 0.90, -0.24, FLAT), (9, 1.06, 2.00, 0.30, 0.96, -0.13, FLAT), (8, 0.52, 1.42, 0.265, 1.02, 0.05, ROUND), (6, 0.04, 0.86, 0.225, 1.08, 0.24, ROUND))
TOP = max(c[1] + r[1] for c, r in lobes)


def sun(p, nrm):
    """0 shade, 1 sun: upper side of each lobe and upper part of the crown, darker where lobes meet."""
    h = np.clip((p[1] - (TOP - 1.75)) / 1.75, 0, 1)
    d = min((np.linalg.norm((p + nrm * 0.12 - c) / r) - 1) * r.min() for c, r in lobes)
    return float(0.20 + 0.27 * (0.5 + 0.5 * nrm[1]) ** 1.4 + 0.22 * h ** 1.1 - 0.24 * np.clip(0.10 - d, 0, 0.14) / 0.14)


WINDOW = low((0.04, 2.17, 0.62))                 # before the fan of branches
n = cushions(B, lobes, rng, 0.330, 0.192, sun, CUSHION, crown=C0 - [0, 0.85, 0], own=0.40, far=0.60, skip=lambda p: (((p - WINDOW) / [0.42, 0.24, 0.50]) ** 2).sum() < 1)
print(f'{time.time() - t0:5.1f}s', n, 'cushions')
pal = palette([(0.0, '131f10', '1a2b16', '22371b'), (0.25, '1f3a1c', '2f5226', '436a2e'), (0.50, '385d26', '5c8330', '8aa63a'), (0.72, '829c2e', 'c2c83c', 'ecde50'), (0.88, 'c8c63a', 'f0e14e', 'fdf078'), (1.0, 'e8d94c', 'fbea6e', 'fff5a4')])
nt, V = save_plant(out, 'oak', B, pal, wood)
print(f'{time.time() - t0:5.1f}s', nt, 'triangles, height', round(float(V[:, 1].max()), 2), 'width', np.round(V.max(0) - V.min(0), 2))
