"""Pine after the painting: a small cap and five wide tiers of feathered branches with short round fingers, dark gaps between them, a free stout trunk.
Run: python3 build_pine.py <out.glb> [seed]"""
import sys, time
from clay import *
from foliage import *

out = sys.argv[1]
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 5
t0 = time.time()
rng = np.random.default_rng(seed)

# hands
# fingers of a branch: start on the spine, angle, length, radius. The tip first, then four pairs back towards the trunk.
FINGERS = ((0.60, 0, 0.40, 0.054), (0.53, 15, 0.42, 0.052), (0.42, 27, 0.44, 0.051), (0.31, 38, 0.43, 0.050), (0.20, 50, 0.38, 0.048), (0.09, 62, 0.30, 0.044))


def spine(x):
    """A branch sinks near the trunk, then levels out and lifts its tip."""
    return -0.44 * x + 0.20 * x * x + 0.10 * np.maximum(x - 0.72, 0) ** 1.5


def hand(k):
    """A branch along +X, 1 long: a feather of round fingers that run from the spine to the edge and hang a little at their ends."""
    r = np.random.default_rng(100 + k)
    fing = []
    for j, (x0, ang, L, rr) in enumerate(FINGERS):
        for side in ((1,) if j == 0 else (1, -1)):
            fing.append((x0 + 0.02 * r.normal(), np.radians(side * ang + 2.5 * r.normal()), L * (1 + 0.08 * r.normal()), rr * (1 + 0.06 * r.normal())))

    def way(x0, a, L, t):
        x, z = x0 + np.cos(a) * L * t, np.sin(a) * L * t
        return np.array([x, spine(x) - 0.42 * abs(z) ** 1.25 - 0.075 * max(t - 0.45, 0) ** 1.3 * 2.2 * (0.35 if abs(a) < 0.12 else 1.0), z])

    def f(P):
        d = tube(P, [np.array([x, spine(x) + 0.004, 0]) for x in (0.0, 0.2, 0.45, 0.70)], [0.050, 0.066, 0.070, 0.060], 0.02)
        for x0, a, L, rr in fing:
            d = smin(d, tube(P, [way(x0, a, L, t) for t in (0.0, 0.30, 0.60, 0.85, 1.0)], [rr * 0.62, rr * 0.86, rr * 1.0, rr * 1.02, rr * 0.80], 0.01), 0.018)
        q = P.copy()
        q[:, 1] = P[:, 1] - spine(P[:, 0]) + 0.42 * np.abs(P[:, 2]) ** 1.25
        return smin(d, ellipsoid(q, (0.42, -0.020, 0), (0.42, 0.040, 0.215)), 0.026)
    p = Part(f'hand{k}', f, (-0.08, -0.66, -0.46), (1.12, 0.10, 0.46), 0.0140, 940, None)
    p.fing = fing
    return p


def hand_of(name, k, F):
    global FINGERS
    old, FINGERS = FINGERS, F
    p = hand(k)
    p.name, FINGERS = name, old
    return p


HANDS = [hand(k) for k in range(4)] + [hand_of(f'small{k}', 20 + k, ((0.46, 0, 0.50, 0.100), (0.30, 27, 0.52, 0.095), (0.12, 52, 0.44, 0.088))) for k in range(2)]        # the last two: few thick fingers for the small top tier


def make_hands():
    build(HANDS, hide_depth=None, uv=False, log=lambda s: print(f'{time.time() - t0:5.1f}s hands', s))
    for p in HANDS:
        p.ao = occlusion(p.f, p.V, p.N, reach=0.10, n=16, steps=4)
        best = np.zeros(len(p.V))
        for x0, a, L, rr in p.fing:
            q = p.V[:, [0, 2]] - np.array([x0, 0])
            t = np.clip((q @ np.array([np.cos(a), np.sin(a)])) / L, 0, 1.12)
            off = np.abs(q @ np.array([-np.sin(a), np.cos(a)]))
            best = np.maximum(best, t * step(0.075, 0.015, off))
        p.tip = best


cached(section(__file__, '# hands', '# tree'), HANDS, make_hands)

# tree
H = 3.20
B = Bunch()
# height of the ring at the trunk, reach, hands, slope down in degrees
tiers = [(2.94, 0.41, 5, 20), (2.63, 0.72, 7, 15), (2.25, 1.00, 8, 13), (1.82, 1.20, 9, 12), (1.33, 1.12, 9, 10)]


def put(p, base, yaw, pitch, roll, s, depth):
    R = rot(0, -np.degrees(yaw), 0) @ rot(0, 0, -pitch) @ rot(roll, 0, 0)
    V = (p.V * s) @ R.T + base
    N = p.N @ R.T
    up = np.clip(0.5 + 0.5 * N[:, 1], 0, 1)
    side = V * [1, 0, 1]
    side = side / np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-6)
    N = 0.56 * N + 0.44 * (side * 0.95 + [0, 0.24, 0])           # the tree as a whole has a sunny and a shady side
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    under = np.clip((np.hypot(p.V[:, 0], p.V[:, 2]) - 0.26) / 0.60, 0, 1) ** 1.2      # near the trunk the tier above shades it
    v = 0.04 + 0.21 * up ** 1.3 * (0.10 + 0.90 * under) + 0.80 * p.tip ** 2.4 * up ** 1.0 * (0.30 + 0.70 * under) + 0.07 * depth + 0.035 * rng.normal()
    v = v * (0.40 + 0.60 * p.ao)
    u = np.clip(0.05 + 0.9 * np.maximum(p.tip, 0.6 * under), 0, 1)
    B.add(V, N, p.T, np.stack([u, np.clip(v, 0.02, 0.98)], 1))


for ti, (y, reach, n, pitch) in enumerate(tiers):
    off = rng.random() * 6.28
    for k in range(n):
        a = off + 2 * np.pi * (k + 0.09 * rng.normal()) / n
        r0, low = 0.03 + 0.012 * ti, k % 2
        short = abs(np.sin(a)) ** 4 if ti == 4 else 0                 # the lowest branches in front and behind are short: the trunk stays free
        put(HANDS[4 + k % 2] if ti == 0 else HANDS[rng.integers(4)], np.array([np.cos(a) * r0, y + (-0.085 if low else 0.03) * min(reach, 1.0) + 0.012 * rng.normal(), np.sin(a) * r0]), a, pitch + 2.5 * rng.normal() + (5 if low else -1) * (1 - short) - 4 * short, 4 * rng.normal(), reach * (0.93 if low else 1.02) * (1 - 0.34 * short) * (1 + 0.04 * rng.normal()), y / H)

# tip


def top_f(P):
    d = cone(P, (0, 2.94, 0), (0.008, 3.170, 0.004), 0.074, 0.030)
    for k in range(7):
        a = k * 0.8976 + 0.2
        c, s, j = np.cos(a), np.sin(a), 0.014 * np.sin(k * 5.1)
        d = smin(d, tube(P, [(0.015 * c, 3.13, 0.015 * s), (0.056 * c, 3.02, 0.056 * s), (0.106 * c, 2.935 + j, 0.106 * s), (0.130 * c, 2.900 + j, 0.130 * s)], [0.024, 0.034, 0.035, 0.027], 0.01), 0.014)
    return d


top = [Part('top', top_f, (-0.26, 2.78, -0.26), (0.26, 3.24, 0.26), 0.012, 520, None)]
cached(section(__file__, '# tip', '# trunk'), top, lambda: build(top, hide_depth=None, uv=False))
top = top[0]
up = 0.5 + 0.5 * top.N[:, 1]
rad = np.hypot(top.V[:, 0], top.V[:, 2])
B.add(top.V, top.N, top.T, np.stack([np.clip(0.3 + rad / 0.15, 0, 1), np.clip(0.24 + 0.40 * up + 0.16 * step(0.05, 0.14, rad), 0, 0.98)], 1))
# dark inside: a stem with a small skirt under every tier, so that no light shows through between the branches
prof = [(0.03, 2.98)]
for y, reach, n, pitch in tiers:
    R1 = 0.36 * reach
    prof += [(0.05, y - 0.05), (R1, y - 0.09 - R1 * (np.tan(np.radians(pitch)) + 0.40)), (0.6 * R1, y - 0.16 - R1 * (np.tan(np.radians(pitch)) + 0.40))]
prof += [(0.10, prof[-1][1] - 0.04)]
m = 12
a = np.arange(m) * 2 * np.pi / m
V = np.concatenate([np.stack([np.cos(a) * r, np.full(m, h), np.sin(a) * r], 1) for r, h in prof])
N = np.concatenate([np.stack([np.cos(a), np.full(m, 0.2), np.sin(a)], 1) for _ in prof])
T = [q for i in range(len(prof) - 1) for k in range(m) for q in ([i * m + k, i * m + (k + 1) % m, i * m + m + k], [i * m + (k + 1) % m, i * m + m + (k + 1) % m, i * m + m + k])]
B.add(V, N / np.linalg.norm(N, axis=1, keepdims=True), np.array(T), np.tile([[0.05, 0.03]], (len(V), 1)))

# trunk


def trunk_f(P):
    d = cone(P, (0, 0.05, 0), (0, 1.10, 0), 0.190, 0.150)
    d = smin(d, cone(P, (0, 1.10, 0), (0, 2.6, 0), 0.150, 0.035), 0.05)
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
    c = np.repeat(hexc('6b4027')[None], len(P), 0) * (1 + 0.10 * fbm(P * np.array([6, 2, 6], F32), 2.0, 3, 9)[:, None])
    k = step(0.3, 1.0, g)[:, None]
    c = c * (1 - k) + hexc('42271a') * k
    k = (0.45 * step(-0.4, -1.0, g))[:, None]
    c = c * (1 - k) + hexc('855336') * k
    k = (0.60 * step(0.62, 1.05, P[:, 1]))[:, None]
    return c * (1 - k) + hexc('2f1c12') * k


wood = [Part('wood', trunk_f, (-0.50, -0.06, -0.50), (0.50, 1.45, 0.50), 0.012, 1900, trunk_paint, keep=lambda V: (V[:, 1] > -0.02) & (V[:, 1] < 1.24))]


def make_wood():
    build(wood)
    shade(wood, lambda P: np.minimum(trunk_f(P), np.maximum(0.86 - P[:, 1], np.hypot(P[:, 0], P[:, 2]) - 1.0)), reach=0.40, n=20, steps=5, ground=0.0)


cached(section(__file__, '# trunk', '# colours'), wood, make_wood)

# colours
pal = palette([(0.0, '081a17', '0b2320', '102c27'), (0.25, '122d28', '1b3f36', '275044'), (0.50, '24503f', '386b4a', '588a56'), (0.72, '3f744c', '628f56', '88ac66'), (0.88, '64925a', '8db36a', 'aecb7c'), (1.0, '8fb270', 'b2cd82', 'cfe098')], seed=4)
Vw, Nw, Tw = np.concatenate(B.V), np.concatenate(B.N), np.concatenate(B.T)
see = sky(Vw, Nw, Tw)
print('open sky, tenths', np.round(np.percentile(see, [5, 25, 50, 75, 95]), 2))
i = 0
for uv_ in B.UV:                                    # dark where the tier above covers a branch
    uv_[:, 1] = np.clip(uv_[:, 1] * (0.22 + 0.95 * step(0.10, 0.72, see[i:i + len(uv_)])), 0.02, 0.98)
    i += len(uv_)
nt, V = save_plant(out, 'pine', B, pal, wood, wood_size=512)
print(f'{time.time() - t0:5.1f}s', nt, 'triangles, height', round(float(V[:, 1].max()), 2), 'width', np.round(V.max(0) - V.min(0), 2))
