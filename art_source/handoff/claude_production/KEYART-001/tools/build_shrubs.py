"""Leaf mounds for the forest edge and the blueberry bush, after the painting.
Run: python3 build_shrubs.py <out folder> [names]"""
import sys, time, os
from clay import *
from foliage import *

out = sys.argv[1]
t0 = time.time()


def want(name):
    return len(sys.argv) < 3 or name in sys.argv[2:]


GREEN = palette([(0.0, '0c2418', '12301d', '183a20'), (0.25, '1a4423', '245628', '316a2c'), (0.50, '2f6a2a', '44822c', '5f9a32'), (0.72, '5a8f2c', '80a934', 'a3c03c'), (0.88, '86a832', 'abc03c', 'c9d04a'), (1.0, 'b4c040', 'd2d252', 'e8e070')])
LIME = palette([(0.0, '1c3312', '274216', '33521a'), (0.25, '3c5f1c', '547822', '6d8f28'), (0.50, '6c8a24', '8da42d', 'aab835'), (0.72, 'a0ac30', 'c2c43e', 'd9d250'), (0.88, 'bfbf3a', 'd8d04e', 'e8df6a'), (1.0, 'd8d250', 'eae270', 'f8f09c')], seed=5)
LF = petal(na=5, m=2, dome=0.60, bend=0.58, tip=0.30, belly=0.50)


HEDGE = ((8, 0.98, 1.95, 0.35, 0.94, -0.10, BIG), (7, 0.48, 1.32, 0.29, 1.00, 0.06, BIG), (5, 0.06, 0.74, 0.21, 1.04, 0.20, SMALL))


def mound(name, spec, pal, seed, s=0.122, gap=0.190):
    """Rounded leafy mound for the forest edge, built from the same leaf umbrellas as the oak."""
    rng = np.random.default_rng(seed)
    lobes = [(np.array(c, float), np.array([r, r * 0.92, r]) * 1.10) for c, r in spec]
    top = max(c[1] + r[1] for c, r in lobes)
    B = Bunch()

    def sun(p, nrm):
        d = min((np.linalg.norm((p + nrm * 0.08 - c) / r) - 1) * r.min() for c, r in lobes)
        return float(0.10 + 0.42 * (0.5 + 0.5 * nrm[1]) ** 1.5 + 0.30 * np.clip(p[1] / top, 0, 1) ** 1.2 - 0.26 * np.clip(0.07 - d, 0, 0.10) / 0.10)
    n = lobed(B, LF, lobes, rng, gap, s, sun, draw=twig, poke=0.25, sink=1.0, inside=0.20, close=0.80, size_var=0.12, rings=HEDGE)
    nt, V = save_plant(os.path.join(out, name + '.glb'), name, B, pal)
    print(f'{time.time() - t0:5.1f}s', name, n, 'umbrellas', nt, 'triangles', np.round(V.max(0) - V.min(0), 2))


DARK = palette([(0.0, '07150f', '0c2017', '11291d'), (0.25, '10301f', '173f29', '215234'), (0.50, '1e4a30', '2b623c', '3f7d49'), (0.72, '35713f', '4d8d4b', '6ba657'), (0.88, '568e4a', '74a655', '95bd66'), (1.0, '7fa656', 'a0c069', 'c0d684')], seed=7)
if want('mound_dark'):
    mound('mound_dark', [((0, 0.27, 0), 0.31), ((0.30, 0.19, 0.05), 0.24), ((-0.29, 0.18, 0.03), 0.23), ((0.04, 0.15, 0.27), 0.21)], DARK, 8)
if want('mound_a'):
    mound('mound_a', [((0, 0.24, 0), 0.30), ((0.36, 0.17, 0.06), 0.24), ((-0.34, 0.18, 0.05), 0.25), ((0.10, 0.14, 0.32), 0.22), ((-0.16, 0.16, -0.27), 0.23)], GREEN, 3)
if want('mound_b'):
    mound('mound_b', [((0, 0.18, 0), 0.25), ((0.28, 0.13, 0.03), 0.19), ((-0.05, 0.11, 0.23), 0.17)], GREEN, 4)
if want('mound_lime'):
    mound('mound_lime', [((0, 0.22, 0), 0.27), ((0.33, 0.16, 0.05), 0.22), ((-0.31, 0.17, 0.02), 0.23), ((0.02, 0.13, 0.29), 0.20)], LIME, 6)


def berry(name, seed, size=1.0):
    """Dome of small oval leaves with long pointed ones at the rim, big blueberries on every side, twigs at the foot."""
    rng = np.random.default_rng(seed)
    B = Bunch()
    tip = petal(na=5, m=2, dome=0.40, bend=0.30, tip=0.80, belly=0.42)
    rnd = petal(na=4, m=2, dome=0.45, bend=0.40, tip=0.30, belly=0.48)
    C, R = np.array([0, 0.33, 0]) * size, np.array([0.35, 0.33, 0.35]) * size
    core(B, C, 0.262 * size, 0.0, squash=(1.10, 1.0, 1.10))
    # berries first, leaves keep clear of them
    bs = []
    for i in range(4000):
        if len(bs) >= 19:
            break
        y = rng.uniform(-0.40, 0.92)
        a = rng.uniform(0, 6.283)
        q = np.array([np.sqrt(1 - y * y) * np.cos(a), y, np.sqrt(1 - y * y) * np.sin(a)])
        r = rng.uniform(0.044, 0.060) * size
        c = C + q * R * 1.04
        if c[1] > r * 1.2 and all(np.linalg.norm(c - b) > (r + s) * (1.05 if i % 5 == 0 else 1.9) for b, s in bs):
            bs.append((c, r))
    fl = []
    for i in range(4000):
        if len(fl) >= 5:
            break
        y = rng.uniform(0.1, 0.90)
        a = rng.uniform(0, 6.283)
        q = np.array([np.sqrt(1 - y * y) * np.cos(a), y, np.sqrt(1 - y * y) * np.sin(a)])
        c = C + q * R * 1.12
        if all(np.linalg.norm(c - b) > s + 0.022 * size for b, s in bs) and all(np.linalg.norm(c - b) > 0.09 * size for b, _ in fl):
            fl.append((c, q))

    def shade_of(y, extra=0.0):
        return 0.08 + 0.52 * (0.5 + 0.5 * y) ** 1.5 + extra
    n = 330                                             # small oval leaves, facing out, hanging a little
    for i in range(n):
        y = 1 - (i + 0.5) / n * 1.62
        a = i * 2.39996 + 0.3 * rng.normal()
        q = np.array([np.sqrt(max(0, 1 - y * y)) * np.cos(a), y, np.sqrt(max(0, 1 - y * y)) * np.sin(a)])
        o = np.array([q[0], 0, q[2]])
        o = o / max(np.linalg.norm(o), 1e-3)
        t = np.cross(q, rng.normal(size=3))
        d = np.array([0, -0.75, 0]) * (1 - max(y, 0) * 0.6) + o * (0.35 + 0.5 * max(y, 0)) + 0.55 * t / np.linalg.norm(t)
        s = 0.098 * size * (1 + 0.18 * rng.normal())
        p = C + q * R * (0.84 + 0.13 * rng.random())
        d = d / np.linalg.norm(d)
        if p[1] < 0.03:
            continue
        B.leaf(rnd, p - d * s * 0.45, frame(d, q), (s, s * 0.74, s * 0.80), shade_of(y, 0.09 * rng.normal()) - 0.20 + 0.30 * rnd[3], soft=C, mix_n=0.42)
    m = 84                                              # long pointed leaves standing out of the dome
    for i in range(m):
        y = 0.96 - (i + 0.5) / m * 1.25
        a = i * 2.39996 + 1.0 + 0.3 * rng.normal()
        q = np.array([np.sqrt(max(0, 1 - y * y)) * np.cos(a), y, np.sqrt(max(0, 1 - y * y)) * np.sin(a)])
        d = q + np.array([0, 0.35 + 0.35 * max(y, 0), 0]) + 0.16 * rng.normal(size=3)
        s = (0.130 + 0.050 * max(y, 0)) * size * (1 + 0.14 * rng.normal())
        p = C + q * R * 0.80
        B.leaf(tip, p, frame(d, q + [0, 0.5, 0]), (s, s * 0.50, s * 0.52), shade_of(y, 0.06 + 0.07 * rng.normal()) - 0.26 + 0.36 * tip[3], soft=C, mix_n=0.35)
    LPAL = palette([(0.0, '0a1507', '101e09', '182a0c'), (0.25, '1a3010', '274213', '385617'), (0.50, '385618', '526f1d', '708a25'), (0.72, '6a8322', '91a02c', 'b2b839'), (0.88, '9ea632', 'c2c343', 'dcd65a'), (1.0, 'cdc848', 'e6de64', 'f7ef98')], seed=9)

    def berries_f(P):
        d = np.full(len(P), 9.0, F32)
        for c, r in bs:
            o = c - C
            o = o / np.linalg.norm(o) + [0, 0.25, 0]
            o /= np.linalg.norm(o)
            e = sphere(P, c, r)
            e = smax(e, -sphere(P, c + o * r * 1.02, r * 0.30), r * 0.25)
            d = np.minimum(d, e)
        return d

    def berries_p(P, N):
        k = np.argmin(np.stack([np.linalg.norm(P - c, axis=1) - r for c, r in bs]), 0)
        c = np.array([b[0] for b in bs], F32)[k]
        o = c - C
        o = o / np.linalg.norm(o, axis=1, keepdims=True) + np.array([0, 0.25, 0], F32)
        o /= np.linalg.norm(o, axis=1, keepdims=True)
        e = ((P - c) * o).sum(1) / np.array([b[1] for b in bs], F32)[k]
        t = step(-0.7, 0.9, N[:, 1])[:, None]
        col_ = hexc('0e1f4c') * (1 - t) + hexc('2c5caa') * t
        t = step(0.93, 0.97, e)[:, None]
        return col_ * (1 - t) + hexc('12224a') * t

    def flowers_f(P):
        d = np.full(len(P), 9.0, F32)
        for c, q in fl:
            A = frame(q, (0.3, 1, 0.1))
            for k in range(5):
                a = k * 2 * np.pi / 5
                o = np.cos(a) * A[:, 0] + np.sin(a) * A[:, 2]
                d = np.minimum(d, ellipsoid(P, c + o * 0.019 * size, np.array([0.0155, 0.0075, 0.0155]) * size, A))
            d = np.minimum(d, sphere(P, c + A[:, 1] * 0.004 * size, 0.0110 * size))
        return d

    def flowers_p(P, N):
        k = np.argmin(np.stack([np.linalg.norm(P - c, axis=1) for c, q in fl]), 0)
        r = np.linalg.norm(P - np.array([f[0] for f in fl], F32)[k], axis=1)
        t = step(0.0135 * size, 0.0115 * size, r)[:, None]
        return hexc('fbf6ea') * (1 - t) + hexc('f0b93a') * t

    def twigs_f(P):
        d = cone(P, (0, -0.01, 0), (0, 0.10 * size, 0), 0.030 * size, 0.022 * size)
        for k in range(8):
            a = k * 0.7854 + 0.2
            c, s = np.cos(a) * size, np.sin(a) * size
            d = smin(d, tube(P, [(0.01 * c, 0.03, 0.01 * s), (0.10 * c, 0.085 * size, 0.10 * s), (0.235 * c, 0.19 * size, 0.235 * s)], [0.020 * size, 0.016 * size, 0.010 * size]), 0.02)
        return d
    lo, hi = C - R * 1.35, C + R * 1.35
    parts = [Part('berries', berries_f, lo, hi, 0.0095 * size, 4300, berries_p, texel=1.0),
             Part('flowers', flowers_f, lo, hi, 0.0052 * size, 1500, flowers_p, texel=1.0),
             Part('twigs', twigs_f, (-0.3 * size, -0.01, -0.3 * size), (0.3 * size, 0.27 * size, 0.3 * size), 0.009 * size, 700, lambda P, N: np.repeat(hexc('7a4a26')[None], len(P), 0) * (1 + 0.15 * noise(P, 30.0, 2))[:, None], texel=0.6)]

    def make():
        build(parts, hide_depth=None)
        shade(parts, union(parts), reach=0.05, n=12, steps=3)
        for p in parts[1:]:
            p.ao = 0.7 + 0.3 * p.ao
    cached(section(__file__, 'def berry(', '# end berry') + name + str(seed) + str(size), parts, make)
    nt, V = save_plant(os.path.join(out, name + '.glb'), name, B, LPAL, parts, wood_size=512, wood_tint=(0.5, 0.5, 0.6))
    print(f'{time.time() - t0:5.1f}s', name, nt, 'triangles', np.round(V.max(0) - V.min(0), 2), len(bs), 'berries')
# end berry


if want('berry_bush'):
    berry('berry_bush', 21)
