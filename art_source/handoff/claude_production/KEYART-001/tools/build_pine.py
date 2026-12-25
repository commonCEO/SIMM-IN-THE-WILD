"""Pine after the painting: seven clear tiers of drooping hands with rounded fingers, dark gaps between them, stout trunk.
Run: python3 build_pine.py <out.glb> [seed]"""
import sys, time
from clay import *
from foliage import *

out = sys.argv[1]
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 5
t0 = time.time()
rng = np.random.default_rng(seed)

# hands


def hand(k):
    """A frond along +X, 1 long: narrow at the trunk, spreading into seven rounded fingers with grooves running back."""
    r = np.random.default_rng(100 + k)
    fing = []
    for ang, L, rr in ((0, 0.60, 0.064), (15.5, 0.53, 0.062), (-15.5, 0.54, 0.062), (31, 0.47, 0.060), (-31, 0.46, 0.060), (49, 0.37, 0.056), (-49, 0.36, 0.056)):
        fing.append((np.radians(ang + 2.5 * r.normal()), L * (1 + 0.09 * r.normal()), rr * (1 + 0.06 * r.normal())))
    O = 0.38

    def droop(x):
        return -0.02 * np.maximum(x, 0) - 0.30 * np.maximum(x - 0.38, 0) ** 1.6

    def f(P):
        d = tube(P, [(0, 0, 0), (0.22, droop(0.22) + 0.012, 0), (0.55, droop(0.55) + 0.012, 0)], [0.050, 0.074, 0.070], 0.02)
        for a, L, rr in fing:
            c, s = np.cos(a), np.sin(a)
            pt = [np.array([O - 0.12 + c * (L + 0.12) * t, droop(O - 0.12 + c * (L + 0.12) * t) - 0.10 * max(t - 0.55, 0) ** 1.5 * 2.6 - 0.10 * abs(s) * t, s * (L + 0.05) * t * (1 - 0.10 * t)]) for t in (0.0, 0.35, 0.70, 1.0)]
            d = smin(d, tube(P, pt, [rr * 0.70, rr * 0.95, rr * 1.08, rr * 0.90], 0.01), 0.020)
        q = P.copy()
        q[:, 1] = q[:, 1] - droop(P[:, 0]) + 0.16 * np.abs(P[:, 2])
        web = ellipsoid(q, (0.45, -0.012, 0), (0.36, 0.052, 0.270))
        return smin(d, web, 0.030)
    p = Part(f'hand{k}', f, (-0.08, -0.45, -0.50), (1.14, 0.13, 0.50), 0.017, 560, None)
    p.fing, p.O = fing, O
    return p


HANDS = [hand(k) for k in range(4)]


def make_hands():
    build(HANDS, hide_depth=None, uv=False, log=lambda s: print(f'{time.time() - t0:5.1f}s hands', s))
    for p in HANDS:
        p.ao = occlusion(p.f, p.V, p.N, reach=0.10, n=16, steps=4)
        best = np.zeros(len(p.V))
        for a, L, rr in p.fing:
            q = p.V[:, [0, 2]] - np.array([p.O, 0])
            t = np.clip((q @ np.array([np.cos(a), np.sin(a)])) / L, 0, 1.1)
            off = np.abs(q @ np.array([-np.sin(a), np.cos(a)]))
            best = np.maximum(best, t * step(0.080, 0.012, off))
        p.tip = best


cached(section(__file__, '# hands', '# tree'), HANDS, make_hands)

# tree
H = 3.20
B = Bunch()
# height of the ring at the trunk, reach, hands, slope down in degrees
tiers = [(2.84, 0.33, 4, 27), (2.57, 0.49, 5, 20), (2.27, 0.65, 6, 16), (1.95, 0.80, 7, 13), (1.61, 0.94, 7, 11), (1.25, 1.06, 8, 9), (0.89, 1.15, 8, 8)]


def put(p, base, yaw, pitch, roll, s, depth):
    R = rot(0, -np.degrees(yaw), 0) @ rot(0, 0, -pitch) @ rot(roll, 0, 0)
    V = (p.V * s) @ R.T + base
    N = p.N @ R.T
    up = np.clip(0.5 + 0.5 * N[:, 1], 0, 1)
    side = V * [1, 0, 1]
    side = side / np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-6)
    N = 0.64 * N + 0.36 * (side * 0.92 + [0, 0.30, 0])           # the tree as a whole has a sunny and a shady side
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    under = np.clip((p.V[:, 0] - 0.30) / 0.55, 0, 1) ** 1.2      # near the trunk the tier above shades it
    v = 0.04 + 0.21 * up ** 1.3 * (0.10 + 0.90 * under) + 0.62 * p.tip ** 1.9 * up ** 0.8 + 0.07 * depth + 0.035 * rng.normal()
    v = v * (0.40 + 0.60 * p.ao)
    u = np.clip(0.05 + 0.9 * np.maximum(p.tip, 0.6 * under), 0, 1)
    B.add(V, N, p.T, np.stack([u, np.clip(v, 0.02, 0.98)], 1))


for ti, (y, reach, n, pitch) in enumerate(tiers):
    off = rng.random() * 6.28
    for k in range(n):
        a = off + 2 * np.pi * (k + 0.09 * rng.normal()) / n
        r0 = 0.03 + 0.012 * ti
        put(HANDS[rng.integers(4)], np.array([np.cos(a) * r0, y + 0.028 * (1 if k % 2 else -1) + 0.012 * rng.normal(), np.sin(a) * r0]), a, pitch + 3 * rng.normal() + (3 if k % 2 == 0 else -2), 5 * rng.normal(), reach * (1 + 0.05 * rng.normal()), y / H)

# tip


def top_f(P):
    d = cone(P, (0, 2.86, 0), (0.01, 3.17, 0.005), 0.105, 0.034)
    for k in range(6):
        a = k * 1.047 + 0.2
        c, s = np.cos(a), np.sin(a)
        d = smin(d, tube(P, [(0.03 * c, 3.04, 0.03 * s), (0.100 * c, 2.94, 0.100 * s), (0.185 * c, 2.80, 0.185 * s)], [0.034, 0.044, 0.036], 0.01), 0.020)
    return d


top = [Part('top', top_f, (-0.28, 2.68, -0.28), (0.28, 3.24, 0.28), 0.013, 480, None)]
cached(section(__file__, '# tip', '# trunk'), top, lambda: build(top, hide_depth=None, uv=False))
top = top[0]
up = 0.5 + 0.5 * top.N[:, 1]
rad = np.hypot(top.V[:, 0], top.V[:, 2])
B.add(top.V, top.N, top.T, np.stack([np.clip(0.3 + rad / 0.2, 0, 1), np.clip(0.22 + 0.42 * up + 0.22 * step(0.07, 0.19, rad), 0, 0.98)], 1))
for y, reach, n, pitch in tiers:                    # dark skirt under every tier closes the gaps between its hands
    m = 14
    a = np.arange(m) * 2 * np.pi / m
    R0, R1 = 0.05, reach * 0.60
    ring_ = lambda R, h: np.stack([np.cos(a) * R, np.full(m, h), np.sin(a) * R], 1)
    V = np.concatenate([ring_(R0, y - 0.015), ring_(R1, y - 0.05 - np.sin(np.radians(pitch)) * R1), ring_(R0, y - 0.05 - np.sin(np.radians(pitch)) * R1 - 0.06)])
    T = []
    for k in range(m):
        k1 = (k + 1) % m
        for b in (0, m):
            T += [[b + k, b + k1, b + m + k], [b + k1, b + m + k1, b + m + k]]
    N = np.concatenate([ring_(0.5, 0.85), ring_(0.9, 0.2), ring_(0.3, -0.95)])
    B.add(V, N / np.linalg.norm(N, axis=1, keepdims=True), np.array(T), np.tile([[0.05, 0.03]], (3 * m, 1)))

# trunk


def trunk_f(P):
    d = cone(P, (0, 0.05, 0), (0, 1.10, 0), 0.172, 0.130)
    d = smin(d, cone(P, (0, 1.10, 0), (0, 2.6, 0), 0.130, 0.035), 0.05)
    for k in range(6):
        a = k * 1.047 + 0.35 + 0.1 * np.sin(k * 5.0)
        c, s = np.cos(a), np.sin(a)
        L = 0.38 + 0.05 * np.sin(k * 3.7)
        d = smin(d, tube(P, [(0.10 * c, 0.28, 0.10 * s), (0.21 * c, 0.085, 0.21 * s), (L * c, -0.03, L * s)], [0.060, 0.056, 0.028], 0.01), 0.07)
    ang = np.arctan2(P[:, 2], P[:, 0])
    g = np.sin(ang * 8 + 1.3 * np.sin(P[:, 1] * 4) + noise(P * np.array([4, 1.6, 4], F32), 1.0, 5))
    return d + 0.010 * step(0.4, 1.0, g) + 0.004 * noise(P * np.array([14, 5, 14], F32), 1.0, 6)


def trunk_paint(P, N):
    ang = np.arctan2(P[:, 2], P[:, 0])
    g = np.sin(ang * 8 + 1.3 * np.sin(P[:, 1] * 4) + noise(P * np.array([4, 1.6, 4], F32), 1.0, 5))
    c = np.repeat(hexc('7d4a2c')[None], len(P), 0) * (1 + 0.10 * fbm(P * np.array([6, 2, 6], F32), 2.0, 3, 9)[:, None])
    k = step(0.3, 1.0, g)[:, None]
    c = c * (1 - k) + hexc('4e2c1a') * k
    k = (0.45 * step(-0.4, -1.0, g))[:, None]
    c = c * (1 - k) + hexc('9b603c') * k
    k = (0.60 * step(0.50, 0.95, P[:, 1]))[:, None]
    return c * (1 - k) + hexc('2f1c12') * k


wood = [Part('wood', trunk_f, (-0.50, -0.06, -0.50), (0.50, 1.35, 0.50), 0.012, 1900, trunk_paint, keep=lambda V: (V[:, 1] > -0.02) & (V[:, 1] < 1.10))]


def make_wood():
    build(wood)
    shade(wood, lambda P: np.minimum(trunk_f(P), np.maximum(0.72 - P[:, 1], np.hypot(P[:, 0], P[:, 2]) - 1.0)), reach=0.40, n=20, steps=5, ground=0.0)


cached(section(__file__, '# trunk', '# colours'), wood, make_wood)

# colours
pal = palette([(0.0, '081d19', '0b2620', '103027'), (0.25, '112c27', '193c34', '23493e'), (0.50, '1f463a', '2d5c49', '427658'), (0.72, '2f6d50', '4c8f62', '7fae72'), (0.88, '5a9569', '8fbb78', 'bfd486'), (1.0, '9fc27f', 'cbdb90', 'e9eaac')], seed=4)
nt, V = save_plant(out, 'pine', B, pal, wood, wood_size=512)
print(f'{time.time() - t0:5.1f}s', nt, 'triangles, height', round(float(V[:, 1].max()), 2), 'width', np.round(V.max(0) - V.min(0), 2))
