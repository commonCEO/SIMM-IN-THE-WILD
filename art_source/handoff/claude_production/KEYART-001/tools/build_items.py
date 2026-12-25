"""Tools, resources and food as small clay models. Run: python3 build_items.py <out folder> [names...]
Tools stand upright with the grip at the origin and the working side towards +X. Loose items rest on the ground."""
from itemkit import *

WOOD = ('bd7d42', '834b26', 'e2a868')


def handle(y0=-0.17, y1=0.34, r0=0.024, r1=0.019, bow=0.012, seed=1):
    pts = [(0, y0, 0), (bow, y0 + (y1 - y0) * 0.35, 0), (bow * 0.6, y0 + (y1 - y0) * 0.7, 0), (0, y1, 0)]
    f = lambda P: smin(tube(P, pts, [r0, r0 * 0.93, r1, r1], 0.004), sphere(P, (0, y0 + 0.004, 0), r0 * 1.16), 0.012) + 0.0012 * noise(P * A3(30, 8, 30), 1.0, seed)
    return S('handle', f, wood(1, *WOOD, seed=seed), 0.0055, 700, 0.5)


def wrap(c, axis, R, turns=3, r=0.0085, gap=0.014, col=('d6b377', '8f6a38', 'f0d6a2'), seed=3, tris=700, name='wrap'):
    ax = np.asarray(axis, float) / np.linalg.norm(axis)

    def f(P):
        d = np.full(len(P), 9.0, F32)
        for i in range(turns):
            t = np.random.default_rng(seed + i).normal(size=3) * 0.12
            d = np.minimum(d, ring(P, np.asarray(c) + ax * (i - (turns - 1) / 2) * gap, ax + t, R, r))
        return d
    return S(name, f, soft(*col, speck=0.2, scale=60), 0.0045, tris, R + turns * gap + 0.03, at=c)


# ---------------------------------------------------------------- the six painted hotbar pictures and the other tools
@item
def hand(out):
    def f(P):
        x, y, z = P.T
        d = box2(x, y, 0.004, -0.030, 0.088, 0.088, 0.046)
        for a, b, r in (((-0.060, 0.02), (-0.066, 0.100), 0.0265), ((-0.019, 0.03), (-0.021, 0.158), 0.0270), ((0.026, 0.03), (0.027, 0.172), 0.0270), ((0.068, 0.02), (0.071, 0.132), 0.0262), ((0.050, -0.055), (0.138, 0.040), 0.0285)):
            d = smin(d, seg2(x, y, a, b, r), 0.007)
        return prism(d, z, 0.034, 0.026) - 0.003
    paint = lambda P, N: mix(mix(flat(P, 'fdeabb'), 'e9c27c', 0.80 * step(0.15, -0.85, N[:, 1]) + 0.35 * step(-0.05, -0.12, P[:, 1])), 'fff7da', 0.5 * step(0.2, 0.9, N[:, 1]))
    save('hand', [S('hand', f, paint, 0.0055, 1800, 0.30)], out, ground=None, tint=(0.80, 0.55, 0.36), strength=0.9)


def axe_head(col, thin=0.006):
    pts = [(-0.074, 0.252), (-0.072, 0.366), (0.045, 0.374), (0.172, 0.402), (0.190, 0.330), (0.188, 0.248), (0.164, 0.178), (0.045, 0.234)]

    def f(P):
        x, y, z = P.T
        half = lerp(0.042, thin, step(0.045, 0.188, x))
        d2 = poly2(x, y, pts)
        a, b = d2 + 0.010, (np.abs(z) - half) * 0.92 + 0.004
        return smax(a, b, 0.012) - 0.006
    b, d, l, edge = col

    def paint(P, N):
        c = soft(b, d, l, speck=0.05)(P, N)
        c = mix(c, edge, 0.85 * step(0.138, 0.162, P[:, 0] + 0.10 * (P[:, 1] - 0.3) ** 2))
        return mix(c, d, 0.35 * step(0.02, -0.06, P[:, 0]))
    return S('head', f, paint, 0.0055, 900, 0.30, at=(0, 0.3, 0))


@item
def axe(out):
    save('axe', [handle(y1=0.385), axe_head(('b4cec6', '7f9c98', 'dcece4', 'f0f8f2'))], out, ground=None)


@item
def ironAxe(out):
    save('ironAxe', [handle(y1=0.385, seed=5), axe_head(('8fa0b4', '56657a', 'c3d0de', 'eef4fa'), 0.004), wrap((0, 0.225, 0), (0, 1, 0), 0.021, 3), wrap((0.004, -0.11, 0), (0, 1, 0), 0.027, 4, name='wrap2')], out, ground=None)


def pick_head(col, collar):
    pts = [(-0.205, 0.236, 0), (-0.150, 0.292, 0), (-0.075, 0.326, 0), (0, 0.336, 0), (0.075, 0.326, 0), (0.150, 0.292, 0), (0.205, 0.236, 0)]
    r = [0.005, 0.017, 0.026, 0.031, 0.026, 0.017, 0.005]
    f = lambda P: smax(tube(P * A3(1, 1, 0.92), pts, r, 0.006), -(P[:, 1] - 0.300 + 1.6 * P[:, 0] ** 2), 0.012)
    return [S('head', f, soft(*col, speck=0.06), 0.005, 1000, 0.30, at=(0, 0.3, 0)),
            S('collar', lambda P: box(P, (0, 0.318, 0), (0.034, 0.036, 0.034), 0.012), soft(*collar), 0.006, 260, 0.1, at=(0, 0.318, 0))]


@item
def pickaxe(out):
    save('pickaxe', [handle(y1=0.36)] + pick_head(('aab2bd', '6d7684', 'e8edf2'), ('8d95a2', '5a6270', 'c5ccd6')), out, ground=None)


@item
def copperPickaxe(out):
    save('copperPickaxe', [handle(y1=0.36, seed=5)] + pick_head(('d9824b', '9c4c27', 'f6bd8c'), ('b8663a', '7e3b1d', 'e09a69')) + [wrap((0.004, -0.11, 0), (0, 1, 0), 0.027, 4)], out, ground=None)


def bow_parts(limb, seed=1, bone=False):
    pts = np.concatenate([bezier((-0.095, 0.300, 0), (-0.045, 0.300, 0), (0.020, 0.205, 0), 7)[:-1], bezier((0.020, 0.205, 0), (0.086, 0.085, 0), (0.078, 0.0, 0), 7)])
    pts = np.concatenate([pts, (pts * [1, -1, 1])[::-1][1:]])
    t = np.linspace(-1, 1, len(pts))
    r = 0.0205 - 0.0115 * np.abs(t) ** 1.5
    f = lambda P: tube(P, pts, r, 0.004)
    st = lambda P: tube(P, [(-0.083, 0.292, 0), (-0.083, -0.292, 0)], [0.0042, 0.0042])
    grip = lambda P: tube(P, [(0.079, 0.052, 0), (0.079, 0, 0), (0.079, -0.052, 0)], [0.0245, 0.0265, 0.0245], 0.01) + 0.0015 * np.sin(P[:, 1] * 420)
    p = [S('limb', f, limb, 0.0055, 1500, 0.36), S('string', st, soft('f3e6c4', 'c7b184'), 0.0032, 160, 0.33, texel=0.5, at=(-0.083, 0, 0)), S('grip', grip, soft('8a4f2a', '5c3118', 'b97a49'), 0.0045, 420, 0.1, at=(0.079, 0, 0))]
    if bone:
        p += [wrap((0.052, 0.140, 0), (-0.35, 1, 0), 0.0195, 3, name='w1'), wrap((0.052, -0.140, 0), (0.35, 1, 0), 0.0195, 3, name='w2')]
    return p


def arrow_parts(a, b):
    a, b = A3(*a), A3(*b)
    u = (b - a) / np.linalg.norm(b - a)
    s = np.array([-u[1], u[0], 0], F32)

    def tip(P):
        q = P - b
        return prism(poly2(q @ s, q @ u, [(-0.030, -0.018), (0, -0.004), (0.030, -0.018), (0, 0.062)]), P[:, 2], 0.011, 0.006)

    def fea(P):
        q = P - a
        return prism(poly2(np.abs(q @ s), q @ u, [(-0.004, -0.010), (0.031, -0.030), (0.031, 0.044), (0.004, 0.080), (-0.004, 0.080)]), P[:, 2], 0.0075, 0.004)
    m = (a + b) / 2
    return [S('shaft', lambda P: tube(P, [a, b], [0.0080, 0.0080]), wood(0, 'd99a56', 'a4622f', 'f3c587', seed=4), 0.0045, 240, 0.40, texel=0.6, at=m),
            S('tip', tip, soft('aeb8c2', '707b88', 'e9eef3'), 0.004, 260, 0.12, at=b), S('feather', fea, soft('f5efe0', 'cdbf9f', 'fffdf4'), 0.004, 320, 0.14, at=a)]


@item
def bow(out):
    save('bow', bow_parts(wood(1, 'c98646', '8b5227', 'eab679', seed=2)), out, ground=None)


@item
def bow_arrow(out):
    save('bow_arrow', bow_parts(wood(1, 'c98646', '8b5227', 'eab679', seed=2)) + arrow_parts((-0.205, 0.0, 0.026), (0.190, 0.0, 0.026)), out, ground=None)


@item
def boneBow(out):
    save('boneBow', bow_parts(soft('efe4cb', 'b9a57f', 'fffaf0', speck=0.08), bone=True) + arrow_parts((-0.205, 0.0, 0.026), (0.190, 0.0, 0.026)), out, ground=None)


@item
def leaf(out):
    t = np.linspace(0, 1, 15)
    w = 0.137 * np.sin(np.pi * t ** 0.80) ** 0.80 * (1 - 0.25 * t ** 3)
    pts = list(zip(w, -0.108 + 0.325 * t)) + list(zip(-w[1:-1][::-1], (-0.108 + 0.325 * t)[1:-1][::-1]))

    def f(P):
        x, y, z = P.T
        body = prism(poly2(x, y, pts) - 0.004, z - 0.10 * x * x / 0.106 - 0.02 * np.abs(x), 0.016, 0.012)
        rib = 0.0032 * step(0.0075, 0.002, np.abs(x)) * step(0.19, 0.15, y)
        return np.minimum(smin(body + rib, tube(P, [(0, -0.095, 0), (0.004, -0.185, 0)], [0.0115, 0.0145]), 0.008), 9)

    def paint(P, N):
        x, y = np.abs(P[:, 0]), P[:, 1]
        c = mix(flat(P, 'b5d43c'), 'dcec6c', 0.55 * step(-0.05, 0.17, y))
        c = mix(c, '7ea127', 0.55 * step(-0.02, -0.11, y))
        v = np.abs(((y - x * 0.72 + 0.10) / 0.066) % 1.0 - 0.5) * 0.066
        c = mix(c, '4d6f1a', 0.85 * step(0.0046, 0.0020, v) * step(0.090, 0.070, x) * step(0.13, 0.11, y) * step(-0.075, -0.060, y))
        c = mix(c, '4d6f1a', 0.90 * step(0.0062, 0.0030, x) * step(0.175, 0.150, y) * step(-0.115, -0.095, y))
        return mix(c, 'c9dc62', step(-0.105, -0.125, y))
    save('leaf', [S('leaf', f, paint, 0.005, 1700, 0.30)], out, ground=None, tint=(0.45, 0.60, 0.25), strength=0.5, size=512)


@item
def rod(out):
    a = np.concatenate([[(-0.060, -0.200, 0), (-0.010, -0.060, 0)], bezier((0.045, 0.095, 0), (0.105, 0.265, 0), (0.150, 0.262, 0), 6), bezier((0.170, 0.255, 0), (0.262, 0.205, 0), (0.262, 0.105, 0), 6)])
    r = [0.0215, 0.0195] + list(np.linspace(0.0165, 0.0115, 6)) + list(np.linspace(0.0105, 0.0070, 6))
    hook = np.array([(0.262, 0.030, 0), (0.262, -0.080, 0), (0.256, -0.106, 0), (0.236, -0.118, 0), (0.216, -0.106, 0), (0.210, -0.082, 0)])
    parts = [S('rod', lambda P: tube(P, a, r, 0.004), wood(1, 'c98342', '8b4f24', 'edb878', seed=6), 0.0055, 1100, 0.36, at=(0.1, 0, 0)),
             S('collar', lambda P: tube(P, [(0.262, 0.104, 0), (0.262, 0.066, 0)], [0.0115, 0.0115]), soft('f3dfb0', 'b99b62'), 0.004, 160, 0.06, at=(0.262, 0.085, 0)),
             S('hook', lambda P: tube(P, np.concatenate([[(0.262, 0.07, 0)], hook]), [0.0040, 0.0062, 0.0074, 0.0074, 0.0074, 0.0070, 0.0030], 0.003), soft('b8c2cc', '78838f', 'eef2f6'), 0.0038, 420, 0.16, at=(0.24, -0.02, 0)),
             wrap((-0.038, -0.140, 0), (0.34, 1, 0), 0.0215, 4)]
    save('rod', parts, out, ground=None)


def flame(c, s, seed=1, name='flame'):
    c = np.asarray(c, float)
    tongues = [((0, 0.02, 0), (0.05, 0.86, 0), 0.33, 0.012), ((-0.16, 0.02, 0.05), (-0.31, 0.50, 0.05), 0.21, 0.010), ((0.18, 0.0, -0.02), (0.33, 0.44, 0.0), 0.20, 0.010), ((0.03, 0.0, 0.17), (0.12, 0.46, 0.20), 0.17, 0.010)]

    def f(P):
        q = ((P - c.astype(F32)) / s)
        d = None
        for a, b, r0, r1 in tongues:
            a, b = np.asarray(a), np.asarray(b)
            m1, m2 = a + (b - a) * 0.36 + A3(-0.05, 0, 0), a + (b - a) * 0.70 + A3(-0.02, 0, 0)
            e = tube(q, [a, m1, m2, b], [r0, r0 * 0.80, r0 * 0.40, r1], 0.03)
            d = e if d is None else smin(d, e, 0.05)
        return d * s

    def paint(P, N):
        y = (P[:, 1] - c[1]) / s
        k = np.hypot(P[:, 0] - c[0], P[:, 2] - c[2]) / s
        col = mix(flat(P, 'ffd84a'), 'ff9a26', step(0.05, 0.42, y + 0.4 * k - 0.05))
        col = mix(col, 'f0561f', 0.85 * step(0.45, 0.85, y + 0.25 * k))
        return mix(col, 'fff2a0', 0.8 * step(0.14, -0.20, y + 0.5 * k))
    return S(name, f, paint, 0.035 * s + 0.002, 900, 1.15 * s, at=c + A3(0, 0.30 * s, 0))


@item
def torch(out):
    head = lambda P: smin(ellipsoid(P, (0, 0.250, 0), (0.050, 0.064, 0.050)), cyl(P, (0, 0.19, 0), (0, 0.27, 0), 0.043, 0.015), 0.02) + 0.003 * np.sin((P[:, 1] + 0.25 * P[:, 0]) * 190)
    save('torch', [handle(y0=-0.20, y1=0.24, r0=0.023, r1=0.023, seed=8), S('head', head, soft('c79a58', '7f5528', 'ecc888', speck=0.15), 0.006, 700, 0.13, at=(0, 0.24, 0)), flame((0, 0.330, 0), 0.215), wrap((0.002, 0.180, 0), (0, 1, 0), 0.027, 2)], out, ground=None, glow=('flame',), tint=(0.62, 0.40, 0.26))


# ---------------------------------------------------------------- resources
def log_part(a, b, r, seed, name, tris=700, bark=('9a6237', '64381c', 'c48a54'), cut='ecc78a'):
    a, b = A3(*a), A3(*b)
    u = (b - a) / np.linalg.norm(b - a)
    ax = int(np.argmax(np.abs(u)))
    f = lambda P: cyl(P, a, b, r, r * 0.16) + 0.0035 * noise(P * (A3(34, 34, 34) - 28 * np.abs(u).round()), 1.0, seed)
    return S(name, f, wood(ax, *bark, seed=seed, scale=1.1, amount=0.7, ends=[(a, -u, r, cut), (b, u, r, cut)]), 0.0065, tris, 0.25, at=(a + b) / 2)


@item
def wood_(out):
    save('wood', [log_part((-0.070, 0.058, -0.135), (-0.058, 0.058, 0.145), 0.056, 1, 'a'), log_part((0.058, 0.056, -0.140), (0.052, 0.056, 0.130), 0.054, 2, 'b'), log_part((-0.012, 0.150, -0.125), (0.000, 0.150, 0.140), 0.054, 3, 'c')], out, size=512)


@item
def stone(out):
    f = [rocky((-0.040, 0.085, 0.0), (0.125, 0.092, 0.105), 3), rocky((0.095, 0.052, 0.060), (0.078, 0.056, 0.070), 7), rocky((0.030, 0.036, 0.130), (0.052, 0.038, 0.046), 9)]
    save('stone', [S(f'r{i}', g, rockpaint(b, seed=i + 2), 0.0065, t, 0.24, at=(0.02, 0.08, 0.04)) for i, (g, b, t) in enumerate(zip(f, ('9a9a9e', '8d8f96', 'a7a49e'), (700, 420, 240)))], out)


@item
def fiber(out):
    col = ('cbbf62', '86812f', 'efe5a2')
    parts = []
    for i, (y, R, dx) in enumerate(((0.026, 0.112, 0.0), (0.066, 0.104, 0.006), (0.104, 0.108, -0.004))):
        t = np.random.default_rng(i + 2).normal(size=2) * 0.07
        c, ax = A3(dx, y, 0), np.array([t[0], 1, t[1]])
        f = lambda P, c=c, ax=ax, R=R: ring(P, c, ax, R, 0.0255) + 0.0030 * np.sin(np.arctan2(P[:, 2], P[:, 0]) * 22 + np.arctan2(P[:, 1] - c[1], np.hypot(P[:, 0], P[:, 2]) - R) * 2)
        parts.append(S(f'coil{i}', f, soft(*col, speck=0.18, scale=45), 0.0060, 900, 0.18, at=(0, 0.06, 0)))
    pts = bezier((0.095, 0.085, 0.060), (0.215, 0.090, 0.100), (0.200, 0.022, 0.170), 8)
    parts.append(S('end', lambda P: tube(P, pts, [0.0225] * 6 + [0.020, 0.013], 0.004) + 0.0022 * np.sin(P[:, 2] * 180 + P[:, 0] * 90), soft(*col, speck=0.18, scale=45), 0.0060, 420, 0.18, at=(0.15, 0.06, 0.1)))
    parts.append(wrap((-0.100, 0.066, 0.040), (0.35, 0, 1), 0.066, 3, r=0.0120, gap=0.020, col=('9fb04a', '5d6b22', 'ccd883'), tris=900))
    save('fiber', parts, out)


def sprig(B, L, base, d, n, s, sh, rng, wid=0.55, span=None):
    """Leaves in a spiral along a stem; span is the length of stem that carries them (metres)."""
    span = span or s * 3.0
    d = np.asarray(d, float) / np.linalg.norm(d)
    F = frame(d, (0, 0, 1))
    for i in range(n):
        t, a = (i + 0.6) / n, i * 2.39996
        o = F[:, 0] * np.cos(a) + F[:, 2] * np.sin(a) + d * 0.55
        l = s * (1.05 - 0.45 * t) * (1 + 0.1 * rng.normal())
        B.leaf(L, np.asarray(base) + d * span * t, frame(o, d), (l, l * wid, l * wid), float(np.clip(sh + 0.28 * t + 0.06 * rng.normal(), 0.08, 0.92)))


@item
def herbs(out):
    B, rng, L = Bunch(), np.random.default_rng(4), petal(na=5, m=2, dome=0.40, bend=0.45, tip=0.35, belly=0.50)
    stems, tops = [], []
    for i, (dx, dz, h) in enumerate(((-0.50, 0.10, 0.25), (-0.16, -0.10, 0.32), (0.18, 0.05, 0.30), (0.52, 0.0, 0.24), (0.02, 0.40, 0.21))):
        d = A3(dx, 1, dz)
        d /= np.linalg.norm(d)
        stems.append((A3(0.018 * (i - 2), 0.0, 0.0), A3(0.018 * (i - 2), 0.0, 0.0) + d * h))
        tops.append(stems[-1][1])
        sprig(B, L, A3(0.018 * (i - 2), 0, 0) + d * 0.075, d, 7, 0.112, 0.42, rng, 0.62, h * 0.96 - 0.075)
    st = lambda P: np.min([tube(P, [a - (b - a) * 0.12, b], [0.0105, 0.0070]) for a, b in stems], 0)

    def fl(P):
        d = np.full(len(P), 9.0, F32)
        for j, t in enumerate(tops):
            for k in range(6):
                a = k * 2.39996 + j
                d = np.minimum(d, sphere(P, t + A3(0.027 * np.cos(a), 0.015 * (k % 3) - 0.004, 0.027 * np.sin(a)), 0.0205))
        return d
    save('herbs', [S('stems', st, soft('6d9a34', '3f611e', '9dc154'), 0.005, 500, 0.36, at=(0, 0.14, 0), texel=0.6), S('flowers', fl, soft('c79be0', '8a5cae', 'eed8f8'), 0.005, 1100, 0.36, at=(0, 0.25, 0)),
                   wrap((0, 0.045, 0), (0, 1, 0), 0.040, 3, r=0.0085)], out, ground=None, leaves=B)


@item
def berries(out):
    B, rng, L = Bunch(), np.random.default_rng(2), petal(na=6, m=2, dome=0.35, bend=0.45, tip=0.45, belly=0.48)
    c = [(-0.066, 0.052, 0.040), (0.052, 0.050, 0.062), (-0.004, 0.056, -0.052), (-0.010, 0.122, 0.026), (0.112, 0.048, -0.020), (-0.112, 0.046, -0.046), (0.062, 0.112, -0.016)]
    r = [0.056, 0.053, 0.056, 0.056, 0.047, 0.046, 0.049]
    crown = [np.array(v) / np.linalg.norm(v) for v in ((-0.35, 0.60, 0.72), (0.35, 0.45, 0.82), (0, 0.9, -0.4), (0.05, 0.75, 0.66), (0.8, 0.55, 0.2), (-0.7, 0.5, 0.5), (0.5, 0.8, 0.3))]

    def f(P):
        d = np.full(len(P), 9.0, F32)
        for a, b, u in zip(c, r, crown):
            e = sphere(P, a, b)
            t = A3(*a) + u.astype(F32) * b
            e = smax(e, -(sphere(P, t, b * 0.26)), 0.006)
            e = smin(e, ring(P, t - u.astype(F32) * b * 0.02, u, b * 0.27, b * 0.075), 0.004)
            d = np.minimum(d, e)
        return d

    def paint(P, N):
        k = np.argmin([np.linalg.norm(P - A3(*a), axis=1) / b for a, b in zip(c, r)], 0)
        t = np.linalg.norm(P - (np.array(c, F32) + np.array(crown, F32) * np.array(r, F32)[:, None])[k], axis=1) / np.array(r)[k]
        col = mix(flat(P, '3f62c0'), '24357c', 0.75 * step(0.3, -0.8, N[:, 1]))
        col = mix(col, '7fa3ea', 0.60 * step(0.35, 0.95, N[:, 1] * 0.8 + N[:, 2] * 0.4))
        return mix(col, '1b2550', 0.9 * step(0.24, 0.16, t))
    for i, (a, el, s) in enumerate(((0.4, 0.35, 0.150), (2.0, 0.20, 0.160), (3.2, 0.35, 0.150), (4.6, 0.25, 0.140), (5.5, 0.50, 0.140), (1.3, 0.75, 0.120))):
        o = np.array([np.cos(a), el, np.sin(a)])
        B.leaf(L, A3(0, 0.055, 0) + o * 0.055, frame(o, (0, 1, 0)), (s, s * 0.62, s * 0.62), 0.42 + 0.06 * (i % 3))
    save('berries', [S('berries', f, paint, 0.0055, 2600, 0.19, at=(0, 0.08, 0))], out, leaves=B, tint=(0.35, 0.35, 0.60), size=512)


def flask(name, out, col, badge, extra=None, body=(0.098, 0.090, 0.090)):
    b, d, l = col
    f = lambda P: smin(ellipsoid(P, (0, 0.094, 0), body), cyl(P, (0, 0.14, 0), (0, 0.232, 0), 0.036, 0.010), 0.030)
    lip = lambda P: ring(P, (0, 0.226, 0), (0, 1, 0), 0.035, 0.0125)
    cork = lambda P: cyl(P, (0, 0.220, 0), (0, 0.288, 0), 0.030, 0.010)

    def paint(P, N):
        c = mix(flat(P, b), d, 0.70 * step(0.35, -0.75, N[:, 1]))
        c = mix(c, l, 0.45 * step(0.25, 0.9, N[:, 1]))
        c = mix(c, 'e9f4f2', 0.80 * step(0.142, 0.160, P[:, 1]))
        gl = np.hypot((P[:, 0] + 0.044) / 0.016, (P[:, 1] - 0.116) / 0.032)
        return mix(c, 'ffffff', 0.75 * step(1.15, 0.75, gl) * (P[:, 2] > 0))
    tag = lambda P: prism(badge(P[:, 0], P[:, 1] - 0.080), P[:, 2] - 0.090, 0.010, 0.006)
    parts = [S('flask', f, paint, 0.006, 1300, 0.18, at=(0, 0.12, 0)), S('lip', lip, soft('dfeeee', '9ab4b8', 'ffffff'), 0.0045, 380, 0.07, at=(0, 0.226, 0)), S('cork', cork, soft('c8935a', '8b5c30', 'e7bd88', speck=0.2, scale=60), 0.006, 300, 0.07, at=(0, 0.254, 0)),
             S('badge', tag, extra or soft('fff1d2', 'd9b98a', 'fffaf0'), 0.0045, 420, 0.09, at=(0, 0.08, 0.09)), wrap((0, 0.168, 0), (0, 1, 0), 0.040, 2, r=0.0075)]
    save(name, parts, out, rough=0.55)


@item
def healPotion(out):
    flask('healPotion', out, ('e4473f', '9c2127', 'ff8a78'), lambda x, y: heart2(x, y - 0.002, 0.034))


@item
def speedPotion(out):
    bolt = [(0.012, 0.050), (-0.032, -0.006), (-0.004, -0.006), (-0.014, -0.050), (0.032, 0.012), (0.004, 0.012)]
    flask('speedPotion', out, ('36b3d8', '1a6f97', '8fe2f4'), lambda x, y: poly2(x, y, bolt), soft('ffe27a', 'd99f2c', 'fff6c8'))


@item
def peacePotion(out):
    def paw(x, y):
        d = np.hypot(x / 1.15, y + 0.014) - 0.022
        for a, b in ((-0.030, 0.012), (-0.011, 0.028), (0.011, 0.028), (0.030, 0.012)):
            d = np.minimum(d, np.hypot(x - a, y - b) - 0.0105)
        return d
    flask('peacePotion', out, ('7cc242', '3f7f22', 'bfe683'), paw)


@item
def water(out):
    b = lambda P: smin(cyl(P, (0, 0.012, 0), (0, 0.205, 0), 0.074, 0.030), cyl(P, (0, 0.20, 0), (0, 0.240, 0), 0.040, 0.008), 0.018)

    def paint(P, N):
        c = mix(flat(P, '4aa8e6'), '2468ae', 0.60 * step(0.3, -0.7, N[:, 1]) + 0.35 * step(0.08, 0.0, P[:, 1]))
        c = mix(c, 'bfe6fb', 0.80 * step(0.150, 0.165, P[:, 1]))
        c = mix(c, 'ffffff', 0.75 * step(1.1, 0.7, np.hypot((P[:, 0] + 0.036) / 0.011, (P[:, 1] - 0.110) / 0.055)) * (P[:, 2] > 0))
        return c
    drop = lambda P: prism(np.where(P[:, 1] > 0.094, np.hypot(P[:, 0], P[:, 1] - 0.094) * 0 + poly2(P[:, 0], P[:, 1], [(-0.0255, 0.080), (0.0255, 0.080), (0, 0.140)]), np.hypot(P[:, 0], P[:, 1] - 0.080) - 0.0265), P[:, 2] - 0.072, 0.010, 0.006)
    cap = lambda P: cyl(P, (0, 0.232, 0), (0, 0.275, 0), 0.046, 0.012)
    loop = lambda P: ring(P, (0, 0.285, 0), (0, 0, 1), 0.024, 0.0075)
    save('water', [S('bottle', b, paint, 0.006, 1100, 0.17, at=(0, 0.12, 0)), S('drop', drop, soft('e9f8ff', '9fd2f0', 'ffffff'), 0.0045, 300, 0.08, at=(0, 0.10, 0.075)), S('cap', cap, soft('a9683a', '6d3c1c', 'd39761'), 0.006, 320, 0.08, at=(0, 0.25, 0)), S('loop', loop, soft('c9b07a', '8a6d3a'), 0.004, 260, 0.05, at=(0, 0.285, 0))], out, rough=0.5)


def leg(name, out, meat, dark, light, glaze=None):
    body = lambda P: smin(ellipsoid(P, (-0.028, 0.092, 0), (0.112, 0.088, 0.078), rot(0, 0, 24)), cone(P, (0.020, 0.112, 0), (0.095, 0.150, 0), 0.052, 0.024), 0.03) + 0.0025 * noise(P, 26.0, 3)
    bone = lambda P: smin(tube(P, [(0.06, 0.132, 0), (0.160, 0.184, 0)], [0.0165, 0.0165]), np.minimum(sphere(P, (0.170, 0.204, 0.0), 0.0225), sphere(P, (0.184, 0.176, 0.0), 0.0225)), 0.010)

    def paint(P, N):
        c = soft(meat, dark, light, speck=0.10, scale=18)(P, N)
        if glaze:
            c = mix(c, glaze, 0.6 * step(0.25, 0.7, noise(P, 17.0, 5)))
            c = mix(c, 'ffe6b0', 0.65 * step(1.1, 0.6, np.hypot((P[:, 0] + 0.060) / 0.030, (P[:, 1] - 0.140) / 0.013)) * (P[:, 2] > 0))
        else:
            c = mix(c, 'f8d5cb', 0.85 * step(0.012, 0.004, np.abs(P[:, 1] - 0.095 + 0.35 * P[:, 0] + 0.012 * np.sin(P[:, 0] * 60))) * (P[:, 2] > 0.02))
        return c
    save(name, [S('meat', body, paint, 0.006, 1200, 0.20, at=(0, 0.1, 0)), S('bone', bone, soft('fbf1dc', 'cdb78e', 'fffdf6'), 0.005, 420, 0.12, at=(0.13, 0.17, 0))], out, tint=(0.62, 0.36, 0.28), rough=0.6)


@item
def meat(out):
    leg('meat', out, 'e07a72', 'a8433f', 'f6aea2')


@item
def roast(out):
    leg('roast', out, 'b9652c', '74351a', 'e39a50', glaze='d8873c')


def fishy(name, out, top, belly, fin, marks=None, stick=False):
    def body(P):
        q = P - A3(0, 0.115, 0)
        d = ellipsoid(q, (-0.018, 0, 0), (0.130, 0.066, 0.040))
        return smin(d, cone(q, (0.055, 0.003, 0), (0.122, 0.012, 0), 0.034, 0.014), 0.02)
    tail = lambda P: prism(poly2(P[:, 0], P[:, 1], [(0.100, 0.124), (0.196, 0.205), (0.180, 0.130), (0.200, 0.052)]), P[:, 2], 0.012, 0.007) - 0.002
    fins = lambda P: np.minimum(prism(poly2(P[:, 0], P[:, 1], [(-0.055, 0.170), (0.055, 0.150), (0.050, 0.196), (0.0, 0.214)]), P[:, 2], 0.010, 0.006), prism(poly2(P[:, 0], P[:, 1], [(-0.030, 0.062), (0.030, 0.070), (0.028, 0.030)]), P[:, 2], 0.010, 0.006))
    eye = lambda P: np.minimum(sphere(P, (-0.098, 0.128, 0.026), 0.0145), sphere(P, (-0.098, 0.128, -0.026), 0.0145))

    def paint(P, N):
        y = P[:, 1] - 0.115
        c = mix(flat(P, top), belly, step(0.018, -0.030, y + 0.008 * np.sin(P[:, 0] * 50)))
        c = mix(c, np.clip(hexc(top) * 1.25 + 0.08, 0, 1), 0.6 * step(0.3, 0.9, N[:, 1]))
        sc = np.sin(P[:, 0] * 150) * np.sin(P[:, 1] * 190 + (np.floor(P[:, 0] * 48) % 2) * 3.1)
        c = c * (1 + 0.05 * sc * step(-0.075, -0.055, P[:, 0]))[:, None]
        if marks:
            c = mix(c, marks, 0.75 * step(0.007, 0.003, np.abs(((P[:, 0] + 0.6 * y) / 0.044) % 1.0 - 0.5) * 0.044) * step(-0.055, -0.040, P[:, 0]) * step(0.085, 0.070, P[:, 0]))
        g = np.abs(np.hypot((P[:, 0] + 0.150) / 1.0, y - 0.002) - 0.082)
        return mix(c, hexc(top) * 0.6, 0.65 * step(0.0045, 0.0015, g) * step(-0.05, -0.03, y) * step(0.055, 0.035, y) * (P[:, 0] < -0.05))
    ey = lambda P, N: mix(flat(P, 'fffdf4'), '1d1a1c', step(0.0095, 0.0075, np.hypot(P[:, 0] + 0.099, P[:, 1] - 0.128)))
    parts = [S('body', body, paint, 0.006, 1100, 0.22, at=(0, 0.115, 0)), S('tail', tail, soft(fin, speck=0.1), 0.005, 420, 0.14, at=(0.15, 0.125, 0)), S('fins', fins, soft(fin, speck=0.1), 0.005, 420, 0.14, at=(0, 0.12, 0)), S('eye', eye, ey, 0.004, 260, 0.06, at=(-0.098, 0.128, 0))]
    if stick:
        parts.append(S('stick', lambda P: tube(P, [(-0.235, 0.075, 0), (0.255, 0.170, 0)], [0.0095, 0.0095]), wood(0, *WOOD, seed=3), 0.005, 260, 0.30, at=(0, 0.12, 0), texel=0.5))
    save(name, parts, out, ground=None, rough=0.55, size=512)


@item
def fish(out):
    fishy('fish', out, '6fa0bd', 'e8eef0', '4f7f9e')


@item
def cookedFish(out):
    fishy('cookedFish', out, 'd08a42', 'efc383', 'a85f28', marks='6d3416', stick=True)


@item
def carrot(out):
    B, rng, L = Bunch(), np.random.default_rng(3), petal(na=5, m=2, dome=0.35, bend=0.50, tip=0.35, belly=0.50)
    f = lambda P: cone(P, (0, 0.205, 0), (0.006, 0.022, 0), 0.052, 0.011) + 0.0028 * np.sin(P[:, 1] * 145 + 0.8 * np.sin(P[:, 0] * 30))
    for i in range(5):
        a = i * 2 * np.pi / 5
        d = A3(0.42 * np.cos(a), 1, 0.42 * np.sin(a)) if i else A3(0.05, 1, 0)
        sprig(B, L, A3(0, 0.235, 0), d, 7, 0.088, 0.46, rng, 0.66, 0.145)
    st = lambda P: np.min([tube(P, [(0, 0.24, 0), (0.42 * np.cos(i * 1.2566) * 0.13, 0.365, 0.42 * np.sin(i * 1.2566) * 0.13)], [0.010, 0.006]) for i in range(5)], 0)
    save('carrot', [S('root', f, soft('f28a2e', 'b9531a', 'ffb866', speck=0.06), 0.006, 900, 0.17, at=(0, 0.13, 0)), S('stems', st, soft('76a838', '46701f'), 0.005, 360, 0.12, at=(0, 0.30, 0))], out, ground=None, leaves=B)


def tater(P, c, r, seed):
    return ellipsoid(P, c, r) + 0.007 * noise(P, 14.0, seed) + 0.002 * noise(P, 50.0, seed + 1)


@item
def potato(out):
    eyes = lambda P, N: mix(soft('cda063', '8f6636', 'eccb92', speck=0.12, scale=40)(P, N), '8a5f33', 0.7 * step(0.55, 0.72, noise(P, 34.0, 8)))
    save('potato', [S('a', lambda P: tater(P, (-0.045, 0.074, -0.02), (0.110, 0.072, 0.080), 3), eyes, 0.0065, 700, 0.2, at=(0, 0.07, 0)), S('b', lambda P: tater(P, (0.070, 0.056, 0.062), (0.086, 0.055, 0.062), 6), eyes, 0.0065, 520, 0.2, at=(0, 0.07, 0))], out)


@item
def bakedPotato(out):
    skin = lambda P: smax(tater(P, (0, 0.075, 0), (0.135, 0.076, 0.092), 3), -ellipsoid(P, (0, 0.150, 0.006), (0.098, 0.052, 0.040)), 0.010)
    fluff = lambda P: ellipsoid(P, (0, 0.108, 0.005), (0.096, 0.034, 0.041)) + 0.008 * noise(P, 34.0, 4)
    butter = lambda P: box(P, (0.004, 0.148, 0.008), (0.030, 0.013, 0.024), 0.007, rot(0, 24, 4))
    save('bakedPotato', [S('skin', skin, soft('a8703a', '6a4220', 'cf9a5c', speck=0.18, scale=40), 0.0065, 1000, 0.19, at=(0, 0.08, 0)), S('fluff', fluff, soft('fbe9a6', 'dcb658', 'fff8d8'), 0.006, 520, 0.13, at=(0, 0.11, 0)), S('butter', butter, soft('ffd84c', 'dda32a', 'fff0a0'), 0.005, 200, 0.06, at=(0, 0.148, 0))], out)


@item
def stew(out):
    bowl = lambda P: smax(smax(ellipsoid(P, (0, 0.125, 0), (0.150, 0.122, 0.150)), P[:, 1] - 0.128, 0.012), -ellipsoid(P, (0, 0.135, 0), (0.128, 0.098, 0.128)), 0.010)
    foot = lambda P: cyl(P, (0, 0.002, 0), (0, 0.030, 0), 0.072, 0.008)
    soup = lambda P: cyl(P, (0, 0.080, 0), (0, 0.113, 0), 0.127, 0.006) + 0.002 * noise(P, 20.0, 4)
    chunk = [((-0.055, 0.120, 0.020), 'f28a2e', 0.027), ((0.040, 0.121, 0.052), 'f28a2e', 0.025), ((0.055, 0.121, -0.030), 'f1d793', 0.030), ((-0.020, 0.121, -0.058), 'a8603a', 0.029), ((-0.005, 0.122, 0.070), 'f1d793', 0.024), ((0.012, 0.123, 0.006), '6fae3a', 0.022)]
    g = lambda P: np.min([box(P, c, (r, r * 0.8, r), r * 0.45, rot(20 * i, 37 * i, 12 * i)) for i, (c, h, r) in enumerate(chunk)], 0)

    def gp(P, N):
        k = np.argmin([np.linalg.norm(P - A3(*c), axis=1) for c, h, r in chunk], 0)
        c = np.array([hexc(h) for _, h, _ in chunk], F32)[k]
        return c * (0.86 + 0.20 * N[:, 1])[:, None]
    save('stew', [S('bowl', bowl, wood(0, 'a9683a', '6e3f1e', 'd4975c', seed=5), 0.0065, 1200, 0.18, at=(0, 0.08, 0)), S('foot', foot, wood(0, 'a9683a', '6e3f1e', 'd4975c', seed=6), 0.007, 220, 0.09, at=(0, 0.015, 0)), S('soup', soup, soft('c65f2a', '8c3a18', 'e8894a'), 0.007, 380, 0.15, at=(0, 0.1, 0)), S('chunks', g, gp, 0.005, 900, 0.13, at=(0, 0.12, 0))], out)


@item
def banana(out):
    pts = bezier((-0.135, 0.165, 0), (-0.030, -0.045, 0), (0.150, 0.075, 0), 12)
    r = [0.013, 0.026, 0.034, 0.038, 0.040, 0.041, 0.041, 0.040, 0.037, 0.031, 0.022, 0.011]
    def paint(P, N):
        c = soft('ffd93e', 'd09a1c', 'fff08c')(P, N)
        c = mix(c, '6b4a20', step(0.026, 0.014, np.linalg.norm(P - A3(-0.137, 0.170, 0), axis=1)) + step(0.018, 0.010, np.linalg.norm(P - A3(0.156, 0.078, 0), axis=1)))
        return mix(c, 'b7c14a', 0.5 * step(0.075, 0.030, np.linalg.norm(P - A3(-0.13, 0.155, 0), axis=1)))
    save('banana', [S('banana', lambda P: tube(P, pts, r, 0.01), paint, 0.006, 900, 0.22, at=(0, 0.08, 0))], out, ground=None)


def ore(name, out, nug, base='85868c'):
    g = rocky((0, 0.095, 0), (0.140, 0.100, 0.118), 12, n=13)
    rng = np.random.default_rng(6)
    pts = []
    while len(pts) < 11:
        v = rng.normal(size=3)
        v /= np.linalg.norm(v)
        if v[1] > -0.35 and v[2] > -0.55 and all(np.linalg.norm(v - w) > 0.62 for w in pts):
            pts.append(v)
    surf = []
    for v in pts:
        t = np.linspace(0, 0.2, 200)
        L = A3(0, 0.095, 0) + t[:, None] * v
        surf.append(L[np.argmax(g(L.astype(F32)) > 0)])
    lumps = [rocky(p, (0.031, 0.028, 0.031), 20 + i, n=7, k=0.008) for i, p in enumerate(surf)]
    f = lambda P: np.min([l(P) for l in lumps], 0)
    save(name, [S('rock', g, rockpaint(base, '55565e', 'b4b3b2', seed=3), 0.0065, 900, 0.2, at=(0, 0.09, 0)), S('nuggets', f, soft(*nug), 0.005, 1500, 0.2, at=(0, 0.1, 0))], out, rough=0.7)


@item
def ironOre(out):
    ore('ironOre', out, ('e0b08c', 'a06b48', 'fbdcc2'))


@item
def copperOre(out):
    ore('copperOre', out, ('e2783a', '9a4319', 'ffb27c'))


def ingots(name, out, col):
    def bar(c, ang):
        R = rot(0, ang, 0)

        def f(P):
            q = local(P, c, R)
            k = 1 - 0.30 * (q[:, 1] + 0.032) / 0.064
            q = q / np.stack([k * 0.5 + 0.5, np.ones_like(k), k], 1)
            return box(q, (0, 0, 0), (0.105, 0.032, 0.048), 0.010) * 0.8
        return f
    save(name, [S('a', bar((-0.004, 0.032, -0.056), 6), soft(*col, hi=0.8), 0.006, 260, 0.16, at=(0, 0.03, -0.05)), S('b', bar((0.004, 0.032, 0.060), -5), soft(*col, hi=0.8), 0.006, 260, 0.16, at=(0, 0.03, 0.06)), S('c', bar((0.0, 0.097, 0.0), 2), soft(*col, hi=0.8), 0.006, 260, 0.16, at=(0, 0.095, 0))], out, rough=0.45)


@item
def iron(out):
    ingots('iron', out, ('9aa7b6', '5a6676', 'd6dfe8'))


@item
def copper(out):
    ingots('copper', out, ('de8148', '96471f', 'ffc192'))


@item
def gold(out):
    f = [rocky((-0.045, 0.060, -0.010), (0.075, 0.064, 0.068), 31, k=0.010), rocky((0.062, 0.048, 0.040), (0.058, 0.050, 0.054), 32, k=0.010), rocky((0.012, 0.132, 0.004), (0.056, 0.046, 0.050), 33, k=0.010), rocky((-0.012, 0.028, 0.100), (0.034, 0.029, 0.032), 34, k=0.008)]
    save('gold', [S(f'g{i}', g, soft('f8c533', 'b67a14', 'fff0a2', hi=0.85), 0.0058, 420, 0.17, at=(0, 0.08, 0.03)) for i, g in enumerate(f)], out, rough=0.45, tint=(0.72, 0.48, 0.20))


@item
def slab(out):
    a = rocky((0, 0.030, 0), (0.200, 0.200, 0.160), 41, n=8, lo=0.75, hi=0.9)
    f = lambda y, s, R: (lambda P: smax(a(local(P, (0, y, 0), R) * s), np.abs(P[:, 1] - y) - 0.026, 0.010))
    save('slab', [S('a', f(0.028, 1.0, rot(0, 0, 0)), rockpaint('a19c94', '67635f', 'cfc7b8', seed=4), 0.0065, 600, 0.24, at=(0, 0.03, 0)), S('b', f(0.084, 1.12, rot(0, 50, 0)), rockpaint('949298', '5d5c62', 'c2bfbc', seed=6), 0.0065, 600, 0.24, at=(0, 0.08, 0))], out)


@item
def sand(out):
    f = lambda P: smax(P[:, 1] * 0.86 + np.hypot(P[:, 0], P[:, 2]) * 0.62 - 0.115 + 0.006 * noise(P, 16.0, 2), -P[:, 1] + 0.002, 0.012)
    paint = lambda P, N: soft('e6bf6c', 'ac7f3a', 'f7dc9a')(P, N) * (1 + 0.10 * noise(P, 130.0, 4))[:, None]
    save('sand', [S('pile', f, paint, 0.007, 900, 0.24, at=(0, 0.08, 0))], out, size=512)


@item
def glass(out):
    f = lambda P: box(P, (0, 0.140, 0), (0.112, 0.118, 0.012), 0.012)
    fr = lambda P: smax(box(P, (0, 0.140, 0), (0.134, 0.140, 0.020), 0.012), -box(P, (0, 0.140, 0), (0.104, 0.110, 0.05), 0.010), 0.008)

    def paint(P, N):
        c = mix(flat(P, 'a9dcea'), 'd9f3f8', step(0.05, 0.24, P[:, 1]))
        k = np.abs(P[:, 0] + P[:, 1] - 0.175)
        c = mix(c, 'ffffff', 0.85 * step(0.018, 0.013, k))
        return mix(c, 'ffffff', 0.70 * step(0.007, 0.003, np.abs(P[:, 0] + P[:, 1] - 0.128)))
    save('glass', [S('pane', f, paint, 0.006, 300, 0.17, at=(0, 0.14, 0)), S('frame', fr, soft('8fbccc', '55808f', 'd4eef5'), 0.006, 600, 0.17, at=(0, 0.14, 0))], out, rough=0.35, tint=(0.6, 0.75, 0.8))


def gem(P, base, tip, r, turn=0.0, k=0.006, taper=0.86):
    a, b = np.asarray(base, float), np.asarray(tip, float)
    u = (b - a) / np.linalg.norm(b - a)
    L = np.linalg.norm(b - a)
    F = frame(u, (0.2, 0.1, 1)).astype(F32)
    q = (P - a.astype(F32)) @ F
    y = q[:, 1]
    d = None
    w = r * (1 - (1 - taper) * np.clip(y / L, 0, 1))
    for i in range(6):
        t = turn + i * np.pi / 3
        e = q[:, 0] * np.cos(t) + q[:, 2] * np.sin(t)
        f1 = e - w
        f2 = (e * 0.78 + (y - L) * 0.62) - 0.02 * r
        m = smax(f1, f2, k)
        d = m if d is None else smax(d, m, k)
    return smax(d, -y - 0.01, k)


def gems(name, out, col, spec, glow=True, rock=True):
    def paint(P, N):
        c = soft(*col, lo=0.8, hi=0.7)(P, N)
        c = mix(c, col[2], 0.55 * step(0.2, 0.9, N[:, 0] * -0.7 + N[:, 2] * 0.5))
        return mix(c, col[1], 0.45 * step(0.07, 0.0, P[:, 1]))
    parts = [S(f'gem{i}', lambda P, s=s: gem(P, *s), paint, 0.0055, 220, 0.26, at=(0, 0.13, 0)) for i, s in enumerate(spec)]
    if rock:
        parts.append(S('rock', rocky((0, 0.018, 0.0), (0.130, 0.040, 0.105), 51, n=9), rockpaint('7f7f8a', '50505c', 'a9a8b0', seed=5), 0.0065, 420, 0.17, at=(0, 0.02, 0)))
    save(name, parts, out, rough=0.35, tint=(0.55, 0.55, 0.75), glow=tuple(p.name for p in parts if p.name.startswith('gem')) if glow else ())


@item
def crystal(out):
    gems('crystal', out, ('9b6be0', '5a35a4', 'dcc2ff'), [((0, 0.0, 0), (0.012, 0.300, 0), 0.043, 0.2), ((-0.055, 0.0, 0.02), (-0.115, 0.205, 0.035), 0.032, 0.5), ((0.060, 0.0, 0.0), (0.128, 0.180, 0.010), 0.030, 0.1), ((0.018, 0.0, 0.055), (0.050, 0.150, 0.105), 0.026, 0.4)])


@item
def frostShard(out):
    gems('frostShard', out, ('8fd8f0', '3d8fc0', 'f0fdff'), [((0, 0.0, 0), (-0.010, 0.290, 0), 0.036, 0.3, 0.006, 0.55), ((0.050, 0.0, 0.015), (0.100, 0.190, 0.030), 0.027, 0.1, 0.006, 0.55), ((-0.050, 0.0, 0.010), (-0.106, 0.170, 0.020), 0.026, 0.5, 0.006, 0.55)], rock=False)


@item
def star(out):
    f = lambda P: smax(star2(P[:, 0], P[:, 1] - 0.150, 0.158, 0.078) + 0.55 * np.abs(P[:, 2]) - 0.012, np.abs(P[:, 2]) - 0.052, 0.018) * 0.88
    save('star', [S('star', f, soft('ffd343', 'd98f1a', 'fff6b8', hi=0.8), 0.006, 900, 0.2, at=(0, 0.15, 0))], out, ground=None, rough=0.45, glow=('star',), tint=(0.8, 0.5, 0.2))


@item
def pearl(out):
    def shell(P, up):
        q = P - A3(0, 0.030, 0)
        if up:
            q = local(P, (0, 0.046, -0.075), rot(-58, 0, 0)) + A3(0, 0, -0.075)
        a = np.arctan2(q[:, 0], q[:, 2] + 0.13)
        r = np.hypot(q[:, 0], q[:, 2] + 0.02)
        R = 0.118 + 0.0055 * np.cos(a * 26)
        s = 1 if not up else -1
        e = ellipsoid(q, (0, 0.012 * s * -1, -0.01), A3(0.128, 0.042, 0.112)) + 0.0028 * np.cos(a * 26)
        return smax(e, -(ellipsoid(q, (0, 0.022 * (1 if not up else -1), -0.005), A3(0.110, 0.036, 0.095))), 0.006)
    paint = lambda P, N: mix(soft('f2b8b0', 'b9726f', 'ffe6dc')(P, N), 'd98d8a', 0.55 * step(0.2, 0.9, np.cos(np.arctan2(P[:, 0], P[:, 2] + 0.13) * 26)))
    ball_ = lambda P: sphere(P, (0, 0.066, 0.022), 0.042)
    save('pearl', [S('low', lambda P: shell(P, False), paint, 0.0055, 900, 0.17, at=(0, 0.03, 0)), S('high', lambda P: shell(P, True), paint, 0.0055, 900, 0.2, at=(0, 0.1, -0.06)), S('pearl', ball_, soft('f6f1fa', 'b9aacb', 'ffffff', hi=0.9), 0.005, 420, 0.07, at=(0, 0.066, 0.022))], out, rough=0.35, tint=(0.75, 0.55, 0.6))


@item
def bone(out):
    a, b = A3(-0.110, 0.060, 0), A3(0.110, 0.190, 0)
    u = (b - a) / np.linalg.norm(b - a)
    s = A3(-u[1], u[0], 0)
    f = lambda P: smin(tube(P, [a, (a + b) / 2, b], [0.027, 0.022, 0.027]), np.min([sphere(P, e + s * k * 0.028 + o * 0.010, 0.034) for e, o in ((a, -u), (b, u)) for k in (-1, 1)], 0), 0.016)
    save('bone', [S('bone', f, soft('f7ecd2', 'c4ae83', 'fffdf4', speck=0.05), 0.006, 800, 0.2, at=(0, 0.125, 0))], out, ground=None)


@item
def cloth(out):
    def fold(c, h, w, d):
        return lambda P: box(P, c, (w, h, d), h * 0.96) + 0.0035 * noise(P, 13.0, 5)
    p = [S('a', fold((0, 0.028, 0), 0.028, 0.140, 0.100), soft('efe2c4', 'b8a37a', 'fffaf0', speck=0.10, scale=70), 0.0065, 420, 0.18, at=(0, 0.03, 0)), S('b', fold((0.004, 0.078, -0.002), 0.026, 0.134, 0.096), soft('e6d6b4', 'b09a6e', 'fbf2de', speck=0.10, scale=70), 0.0065, 420, 0.18, at=(0, 0.08, 0)),
         S('c', fold((-0.003, 0.124, 0.002), 0.023, 0.136, 0.098), soft('f1e6cc', 'bba67d', 'fffcf4', speck=0.10, scale=70), 0.0065, 420, 0.18, at=(0, 0.12, 0)), S('band', lambda P: smax(box(P, (0.030, 0.076, 0), (0.017, 0.082, 0.112), 0.020), -box(P, (0.030, 0.076, 0), (0.05, 0.072, 0.100), 0.020), 0.004), soft('d98a4a', '9b5426', 'f2b683'), 0.0055, 520, 0.14, at=(0.03, 0.076, 0))]
    save('cloth', p, out)


@item
def fur(out):
    pts = [(-0.150, 0.040), (-0.170, 0.105), (-0.110, 0.115), (-0.080, 0.170), (0.0, 0.205), (0.080, 0.170), (0.110, 0.115), (0.170, 0.105), (0.150, 0.040), (0.120, -0.030), (0.160, -0.095), (0.150, -0.140), (0.090, -0.110), (0.0, -0.150), (-0.090, -0.110), (-0.150, -0.140), (-0.160, -0.095), (-0.120, -0.030)]
    f = lambda P: prism(poly2(P[:, 0], P[:, 1] - 0.150, pts) - 0.004 + 0.007 * noise(P * A3(1, 1, 0.3), 42.0, 3), P[:, 2] - 0.012 * np.sin(P[:, 0] * 16), 0.017, 0.013)

    def paint(P, N):
        r = np.hypot(P[:, 0] * 1.2, P[:, 1] - 0.165)
        c = mix(flat(P, 'a56a3c'), '6d3f20', 0.65 * step(0.070, 0.020, np.abs(P[:, 0])) * step(0.20, 0.05, r))
        c = mix(c, 'dcb27e', 0.75 * step(0.110, 0.185, r))
        return c * (1 + 0.16 * fbm(P * A3(70, 26, 40), 1.0, 2, 4))[:, None]
    save('fur', [S('fur', f, paint, 0.0062, 1700, 0.24, at=(0, 0.17, 0))], out, ground=None, size=512)


@item
def fang(out):
    pts = bezier((-0.030, 0.235, 0), (-0.060, 0.090, 0), (0.070, 0.015, 0), 9)
    f = lambda P: tube(P, pts, [0.044, 0.045, 0.043, 0.039, 0.034, 0.028, 0.021, 0.014, 0.005], 0.01)
    paint = lambda P, N: mix(soft('f8eed6', 'c9b283', 'ffffff')(P, N), 'c9a368', 0.7 * step(0.185, 0.235, P[:, 1] + 0.008 * np.sin(P[:, 0] * 90)))
    save('fang', [S('fang', f, paint, 0.006, 800, 0.22, at=(0, 0.13, 0)), S('cap', lambda P: ring(P, (-0.031, 0.232, 0), (0.10, 1, 0), 0.040, 0.011), soft('b07a43', '70451f', 'dba86f'), 0.005, 320, 0.08, at=(-0.03, 0.23, 0))], out, ground=None)


@item
def trollMoss(out):
    c = [(-0.075, 0.058, 0.01, 0.072), (0.060, 0.052, 0.040, 0.066), (0.010, 0.095, -0.030, 0.080), (0.098, 0.040, -0.050, 0.048), (-0.030, 0.040, 0.085, 0.050), (-0.120, 0.034, -0.050, 0.042)]

    def f(P):
        d = None
        for x, y, z, r in c:
            e = ellipsoid(P, (x, y, z), (r, r * 0.86, r))
            d = e if d is None else smin(d, e, 0.014)
        return smax(d + 0.007 * noise(P, 40.0, 3) + 0.003 * noise(P, 90.0, 4), -P[:, 1], 0.01)
    dots = [((-0.060, 0.128, 0.030)), ((0.030, 0.172, -0.010)), ((0.085, 0.106, 0.060)), ((-0.010, 0.100, 0.100))]
    st = lambda P: np.min([np.minimum(tube(P, [A3(*q) - A3(0, 0.03, 0), A3(*q) + A3(0, 0.018, 0)], [0.0045, 0.0035]), sphere(P, A3(*q) + A3(0, 0.026, 0), 0.0125)) for q in dots], 0)
    save('trollMoss', [S('moss', f, soft('6f9c3a', '2f5520', 'bcd860', speck=0.25, scale=46, hi=0.8), 0.0062, 1700, 0.2, at=(0, 0.08, 0)), S('dots', st, soft('7fe0c8', '2f9484', 'd8fff2'), 0.0042, 520, 0.2, at=(0, 0.13, 0.03))], out, glow=('dots',))


@item
def salve(out):
    jar = lambda P: smax(cyl(P, (0, 0.002, 0), (0, 0.120, 0), 0.105, 0.022), -cyl(P, (0, 0.085, 0), (0, 0.2, 0), 0.086, 0.006), 0.006)
    cream = lambda P: smin(cyl(P, (0, 0.06, 0), (0, 0.106, 0), 0.088, 0.01), cone(P, (0, 0.10, 0), (0.012, 0.150, 0), 0.050, 0.010), 0.03) + 0.004 * np.sin(np.arctan2(P[:, 2], P[:, 0]) * 3 + P[:, 1] * 90)
    cross = lambda P: prism(np.minimum(box2(P[:, 0], P[:, 1], 0, 0.058, 0.034, 0.012, 0.004), box2(P[:, 0], P[:, 1], 0, 0.058, 0.012, 0.034, 0.004)), P[:, 2] - 0.104, 0.010, 0.005)
    save('salve', [S('jar', jar, soft('b9753f', '74421f', 'dfa56c', speck=0.10), 0.0065, 1000, 0.15, at=(0, 0.06, 0)), S('cream', cream, soft('a8d66a', '6a9c36', 'e0f5b0'), 0.0062, 520, 0.13, at=(0, 0.10, 0)), S('cross', cross, soft('fff3da', 'd8bb8a', 'ffffff'), 0.0045, 260, 0.07, at=(0, 0.058, 0.104)), S('band', lambda P: ring(P, (0, 0.108, 0), (0, 1, 0), 0.101, 0.011), soft('e6c98e', 'a98348', 'fff0cc'), 0.0055, 520, 0.13, at=(0, 0.108, 0))], out)


@item
def magicFlower(out):
    B, rng, L = Bunch(), np.random.default_rng(3), petal(na=6, m=2, dome=0.35, bend=0.55, tip=0.45, belly=0.48)
    c = A3(0, 0.250, 0.018)
    A = rot(52, 0, 0).astype(F32)

    def f(P):
        q = local(P, c, A)
        d = np.full(len(P), 9.0, F32)
        for k in range(6):
            a = k * np.pi / 3 + 0.2
            o = A3(np.cos(a), 0.22, np.sin(a))
            R = np.stack([o / np.linalg.norm(o), A3(-0.215 * np.cos(a), 0.976, -0.215 * np.sin(a)), A3(-np.sin(a), 0, np.cos(a))], 1)
            d = np.minimum(d, ellipsoid(q, o * 0.062, A3(0.066, 0.011, 0.036), R))
        return d

    def paint(P, N):
        q = local(P, c, A)
        r = np.hypot(q[:, 0], q[:, 2])
        k = mix(flat(P, 'b06be6'), 'f6d3ff', 0.8 * step(0.052, 0.018, r))
        return mix(k, '7436b8', 0.55 * step(0.085, 0.125, r))
    core_ = lambda P: ellipsoid(local(P, c, A), (0, 0.016, 0), (0.026, 0.020, 0.026))
    st = lambda P: tube(P, bezier((0, 0.0, 0), (0.012, 0.13, -0.02), (0, 0.240, 0.008), 7), [0.0105] * 7, 0.003)
    for i, (a, s) in enumerate(((0.3, 0.150), (2.5, 0.155), (4.4, 0.130), (1.4, 0.125))):
        o = np.array([np.cos(a), 0.55, np.sin(a)])
        B.leaf(L, A3(0, 0.022, 0), frame(o, (0, 1, 0)), (s, s * 0.5, s * 0.5), 0.44 + 0.05 * i)
    save('magicFlower', [S('petals', f, paint, 0.0052, 1500, 0.17, at=c), S('core', core_, soft('ffe066', 'e09a20', 'fff8c0'), 0.0045, 260, 0.05, at=c), S('stem', st, soft('6fa23a', '3d661f'), 0.005, 260, 0.15, at=(0, 0.12, 0))], out, leaves=B, glow=('petals', 'core'), tint=(0.6, 0.45, 0.7))


@item
def heart(out):
    f = lambda P: smax(heart2(P[:, 0], P[:, 1], 0.125) + 0.45 * np.abs(P[:, 2]) - 0.014, np.abs(P[:, 2]) - 0.050, 0.03) * 0.9
    save('heart', [S('heart', f, soft('f77f6e', 'e0594a', 'ffae9c', hi=0.8, lo=0.4), 0.006, 900, 0.17)], out, ground=None, tint=(0.8, 0.35, 0.3), strength=0.5)


ITEMS['wood'] = ITEMS.pop('wood_')
if __name__ == '__main__':
    run(sys.argv)
