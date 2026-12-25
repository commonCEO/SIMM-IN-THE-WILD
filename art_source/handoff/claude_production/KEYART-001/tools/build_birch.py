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
    q = P * np.array([9.0, 30.0, 9.0], F32)
    lent = step(0.30, 0.42, noise(q, 1.0, 21)) * step(0.0, 0.10, P[:, 1])
    big = step(0.50, 0.60, noise(P * np.array([5.5, 15.0, 5.5], F32), 1.0, 33))
    foot = step(0.20, 0.02, P[:, 1] + 0.05 * noise(P, 9.0, 2))
    k = np.clip(np.maximum(lent * 0.85, big * 0.95), 0, 1)[:, None]
    c = c * (1 - k) + hexc('33241e') * k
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
bunches = [(e + [0, 0.05, 0], 0.235 + 0.035 * rng.random()) for _, e in limbs]
bunches += [(A[-1] + [0, 0.02, 0], 0.27), (C[-1] + [0, 0.02, 0], 0.29)]
for s, e in limbs:      # smaller bunches along the longer limbs
    if np.linalg.norm((e - s)[[0, 2]]) > 0.52:
        t = np.array([-(e - s)[2], 0, (e - s)[0]])
        t /= np.linalg.norm(t)
        for sg in (-1, 1):
            bunches.append((s * 0.36 + e * 0.64 + t * sg * 0.20 + [0, 0.10 + 0.05 * rng.normal(), 0], 0.165))


LV = np.array([[0, 0, 0], [-0.36, 0.46, -0.10], [0.36, 0.46, -0.10], [0, 0.50, 0.10], [0, 1.0, -0.16]])      # small folded leaf: base, sides, ridge, tip
LT = np.array([[0, 3, 1], [0, 2, 3], [1, 3, 4], [3, 2, 4]])


def leaves(P, D, U, S, v, soft):
    """Many small leaves at once: foot points, directions, upper sides, lengths, shade 0 to 1, point the light is softened from."""
    D = D / np.linalg.norm(D, axis=1, keepdims=True)
    U = U - D * (U * D).sum(1, keepdims=True)
    U /= np.maximum(np.linalg.norm(U, axis=1, keepdims=True), 1e-6)
    X = np.cross(D, U)
    V = P[:, None] + S[:, None, None] * (LV[None, :, 0, None] * X[:, None] + LV[None, :, 1, None] * D[:, None] + LV[None, :, 2, None] * U[:, None])
    o = V - soft
    o /= np.maximum(np.linalg.norm(o, axis=2, keepdims=True), 1e-6)
    N = 0.55 * U[:, None] + 0.30 * o + np.array([0, 0.15, 0]) + X[:, None] * (LV[None, :, 0, None] * 0.5)
    N /= np.linalg.norm(N, axis=2, keepdims=True)
    n = len(P)
    T = (LT[None] + 5 * np.arange(n)[:, None, None]).reshape(-1, 3)
    fn = np.cross(V.reshape(-1, 3)[T[:, 1]] - V.reshape(-1, 3)[T[:, 0]], V.reshape(-1, 3)[T[:, 2]] - V.reshape(-1, 3)[T[:, 0]])
    f = (fn * np.repeat(U, 4, 0)).sum(1) < 0
    T[f] = T[f][:, ::-1]
    uv = np.stack([np.broadcast_to(np.array([0.10, 0.50, 0.50, 0.62, 0.95]), (n, 5)), np.clip(v[:, None] + np.array([-0.08, -0.02, -0.02, 0.05, 0.03]), 0.02, 0.98)], 2)
    B.add(V.reshape(-1, 3), N.reshape(-1, 3), T, uv.reshape(-1, 2))


for c, r in bunches:
    c = np.asarray(c, float)
    core(B, c - [0, 0.03, 0], r * 0.60, 0.20, squash=(1, 0.62, 1))
    high = np.clip((c[1] - 1.1) / 1.9, 0, 1)
    n = int(235 * (r / 0.24) ** 2)
    y = 1 - (np.arange(n) + rng.random(n)) / n * 1.32
    a = np.arange(n) * 2.39996 + rng.random(n) * 1.5
    h = np.sqrt(np.maximum(0, 1 - y * y))
    q = np.stack([h * np.cos(a), y, h * np.sin(a)], 1)
    ph = rng.random(3) * 6.28
    lump = 1 + 0.13 * np.sin(3 * a + ph[0]) * h + 0.10 * np.sin(5 * a + 4 * y + ph[1])        # uneven outline
    dep = rng.random(n) ** 0.6
    p = c + q * r * np.array([1.08, 0.80, 1.08]) * (lump * (0.70 + 0.32 * dep))[:, None]
    down = np.array([0, -1.0, 0]) - q * (-q[:, 1:2])
    out_ = q * [1, 0, 1]
    d = 0.75 * down + 0.55 * out_ + 0.42 * rng.normal(size=(n, 3))
    s = 0.086 * (1 + 0.16 * rng.normal(size=n))
    v = 0.13 + 0.46 * (0.5 + 0.5 * y) ** 1.35 + 0.17 * high + 0.20 * (dep - 0.55) + 0.12 * rng.normal(size=n) - 0.10 * q[:, 0]
    dn = d / np.linalg.norm(d, axis=1, keepdims=True)
    leaves(p - dn * s[:, None] * 0.4, d, q + 0.35 * rng.normal(size=(n, 3)) + [0, 0.25, 0], s, v, c)
    m = int(15 * (r / 0.24))
    P_, D_, U_, S_, V_ = [], [], [], [], []
    for k in range(m):                                   # strands of small leaves trailing from the rim
        a = 2 * np.pi * (k + 0.3 * rng.normal()) / m
        o = np.array([np.cos(a), 0, np.sin(a)])
        p = c + o * r * (0.70 + 0.30 * rng.random()) + [0, -r * (0.10 + 0.15 * rng.random()), 0]
        cnt = 3 + int(rng.integers(0, 6))
        for i in range(cnt):
            f = i / max(cnt - 1, 1)
            s = 0.080 * (1 - 0.22 * f) * (1 + 0.12 * rng.normal())
            sd = np.cross(o, [0, 1, 0]) * (-1) ** i
            P_.append(p + sd * 0.010)
            D_.append(np.array([0, -1, 0]) + o * (0.30 - 0.18 * f) + sd * 0.55 + 0.15 * rng.normal(size=3))
            U_.append(o + [0, 0.35, 0])
            S_.append(s)
            V_.append(0.30 + 0.15 * high - 0.16 * f + 0.11 * rng.normal() - 0.08 * o[0])
            p = p + np.array([0, -s * 0.52, 0]) + o * 0.006
    leaves(np.array(P_), np.array(D_), np.array(U_), np.array(S_), np.array(V_), c + [0, -0.15, 0])
pal = palette([(0.0, '27380f', '334911', '425b15'), (0.25, '455f17', '5b7819', '768e1d'), (0.50, '758a1c', '9aa023', 'bdb52b'), (0.72, 'a5a226', 'cfbd32', 'e6cf44'), (0.88, 'ccb936', 'ecd550', 'f6e26c'), (1.0, 'e8d558', 'f8e878', 'fdf4a8')], seed=6)
nt, V = save_plant(out, 'birch', B, pal, wood, wood_size=1024)
print(f'{time.time() - t0:5.1f}s', nt, 'triangles, height', round(float(V[:, 1].max()), 2), 'width', np.round(V.max(0) - V.min(0), 2))
