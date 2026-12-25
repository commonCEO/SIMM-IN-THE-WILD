"""Things a player can build or place, as clay models at game size (metres, on the ground, front towards +Z).
Run: python3 build_pieces.py <out folder> [names...]"""
from itemkit import *
from build_items import flame, wrap, WOOD, sprig, gem, handle, heart2

OAK = ('b57a45', '7a4a28', 'dba56a')
DARK = ('8d5a33', '57341d', 'b9834f')


def boards(name, rows, half, axis, col=OAK, r=0.012, h=0.010, tris=900, seed=1, size=0.6, at=(0, 0.4, 0), wob=0.004, texel=1.0, cut=None):
    """rows: list of (centre, rotation or None, half sizes or None); every board gets its own shade."""
    def one(P, i):
        c, R, hf = rows[i]
        return box(P, c, hf or half, r, R)

    def f(P):
        d = one(P, 0)
        for i in range(1, len(rows)):
            d = np.minimum(d, one(P, i))
        return d + wob * noise(P * (A3(14, 14, 14) - 10 * np.eye(3, dtype=F32)[axis]), 1.0, seed)
    g = wood(axis, *col, seed=seed, scale=0.55, amount=0.62)

    def paint(P, N):
        k = np.argmin(np.stack([one(P, i) for i in range(len(rows))]), 0)
        t = np.array([1 + 0.10 * np.sin(i * 2.4 + seed) for i in range(len(rows))], F32)[k]
        q = P + (k[:, None] * A3(0.37, 0.73, 0.19)).astype(F32)
        c = g(q, N) * t[:, None]
        return c if cut is None else cut(P, N, c)
    return S(name, f, paint, h, tris, size, at=at, texel=texel)


def nails(pts, r=0.012, name='nails', col=('5d6470', '363b44', 'a9b2bd'), size=0.7, at=(0, 0.4, 0)):
    f = lambda P: np.min([sphere(P, p, r) for p in pts], 0)
    return S(name, f, soft(*col), 0.006, 40 * len(pts), size, at=at, texel=0.4)


@item
def fire(out):
    st = []
    for i in range(9):
        a = i * 2 * np.pi / 9 + 0.1
        st.append(rocky((0.285 * np.cos(a), 0.052, 0.285 * np.sin(a)), (0.082 + 0.010 * np.sin(i * 5), 0.066 + 0.010 * np.cos(i * 3), 0.074), 60 + i, n=8, k=0.014))
    stones = S('stones', lambda P: np.min([g(P) for g in st], 0), rockpaint('94928f', '55525a', 'c4bfb4', seed=4), 0.0095, 2000, 0.45, at=(0, 0.06, 0))
    logs = []
    for i in range(5):
        a = i * 2 * np.pi / 5 + 0.5
        o = A3(np.cos(a), 0, np.sin(a))
        logs.append((o * 0.225 + A3(0, 0.045, 0), o * -0.045 + A3(0, 0.215, 0)))
    lg = lambda P: np.min([cyl(P, a, b, 0.036, 0.010) for a, b in logs], 0) + 0.003 * noise(P, 26.0, 2)

    def lp(P, N):
        c = wood(1, '8a5430', '4c2a18', 'b67c48', seed=3)(P, N)
        c = mix(c, '2c1b16', 0.80 * step(0.17, 0.05, np.hypot(P[:, 0], P[:, 2])))
        return mix(c, 'e8bd80', 0.9 * step(0.85, 0.95, np.max([N @ ((a - b) / np.linalg.norm(a - b)) for a, b in logs], 0)))
    coals = lambda P: np.min([rocky((0.085 * np.cos(i * 2.4) * (0.4 + 0.12 * i), 0.030, 0.085 * np.sin(i * 2.4) * (0.4 + 0.12 * i)), (0.040, 0.030, 0.038), 80 + i, n=6)(P) for i in range(7)], 0)
    save('fire', [stones, S('logs', lg, lp, 0.0085, 1100, 0.32, at=(0, 0.12, 0)), S('coals', coals, soft('ff7a2a', 'b22a12', 'ffd060'), 0.0085, 700, 0.2, at=(0, 0.03, 0)), flame((0, 0.135, 0), 0.40)], out, 512, reach=0.10, glow=('flame', 'coals'), tint=(0.55, 0.36, 0.28))


@item
def furnace(out):
    body = lambda P: smax(smin(ellipsoid(P, (0, 0.30, 0), (0.34, 0.40, 0.32)), box(P, (0, 0.10, 0), (0.32, 0.13, 0.30), 0.06), 0.06), -smin(cyl(P, (0, 0.20, 0.12), (0, 0.20, 0.50), 0.125, 0.02), box(P, (0, 0.12, 0.31), (0.125, 0.075, 0.19), 0.02), 0.01), 0.02)
    chim = lambda P: smax(cyl(P, (0, 0.55, -0.06), (0, 0.86, -0.06), 0.105, 0.025), -cyl(P, (0, 0.70, -0.06), (0, 0.95, -0.06), 0.062, 0.01), 0.01)

    def brick(P, N):
        a = np.arctan2(P[:, 0], P[:, 2] + 0.0001)
        rw = np.floor(P[:, 1] / 0.095)
        u = a * 3.6 + 0.5 * (rw % 2)
        e = np.minimum(np.abs((P[:, 1] / 0.095) % 1 - 0.5) * -1 + 0.5, (0.5 - np.abs(u % 1 - 0.5)) * 1.4)
        t = noise(np.stack([np.floor(u), rw, rw * 0], 1).astype(F32) * 1.7, 1.0, 5)
        c = rockpaint('9b9490', '5b5558', 'c9c1b4', seed=6)(P, N) * (1 + 0.16 * t)[:, None]
        c = mix(c, '5a5150', 0.75 * step(0.10, 0.03, e))
        return mix(c, '3a2420', 0.85 * step(0.20, 0.10, np.hypot(P[:, 0], P[:, 1] - 0.20)) * step(0.10, 0.18, P[:, 2]) * step(0.31, 0.24, P[:, 2]))
    glow_ = lambda P: ellipsoid(P, (0, 0.105, 0.17), (0.105, 0.060, 0.085)) + 0.012 * noise(P, 26.0, 2)
    lip = lambda P: smax(ring(P, (0, 0.20, 0.292), (0, 0.10, 1), 0.142, 0.030), 0.10 - P[:, 1], 0.02)
    save('furnace', [S('body', body, brick, 0.0125, 1900, 0.5, at=(0, 0.3, 0), texel=1.2), S('chimney', chim, brick, 0.0105, 700, 0.25, at=(0, 0.72, -0.06)), S('lip', lip, rockpaint('8a827d', '54494a', 'b9aea2', seed=9), 0.010, 600, 0.26, at=(0, 0.2, 0.29)),
                    S('fire', glow_, lambda P, N: mix(flat(P, 'ff8a2a'), 'ffe06a', step(0.05, 0.6, noise(P, 24.0, 7) + N[:, 1] * 0.5)), 0.010, 420, 0.18, at=(0, 0.11, 0.17)), flame((0, 0.15, 0.175), 0.16)], out, 512, reach=0.14, glow=('fire', 'flame'))


@item
def floor(out):
    rows = [((x, 0.035, 0), None, None) for x in (-0.315, -0.105, 0.105, 0.315)]
    save('floor', [boards('planks', rows, (0.100, 0.035, 0.42), 2, seed=3, at=(0, 0.04, 0), size=0.5), nails([(x + s * 0.055, 0.069, z) for x in (-0.315, -0.105, 0.105, 0.315) for s in (-1, 1) for z in (-0.35, 0.35)], 0.011, at=(0, 0.06, 0), size=0.5)], out, 512, reach=0.05)


@item
def stoneFloor(out):
    c = [((-0.21, -0.22), (0.195, 0.180)), ((0.21, -0.25), (0.190, 0.150)), ((-0.25, 0.18), (0.155, 0.205)), ((0.05, 0.12), (0.130, 0.175)), ((0.29, 0.13), (0.105, 0.210)), ((0.08, 0.355), (0.160, 0.050))]
    fs = [rocky((x, 0.0, z), (a * 1.22, 0.20, b * 1.22), 90 + i, n=10, lo=0.74, hi=0.86) for i, ((x, z), (a, b)) in enumerate(c)]
    f = lambda P: np.min([smax(smax(g(P), np.abs(P[:, 1] - 0.03) - 0.034, 0.014), np.maximum(np.abs(P[:, 0] - x) - a, np.abs(P[:, 2] - z) - b), 0.02) for g, ((x, z), (a, b)) in zip(fs, c)], 0)
    save('stoneFloor', [S('stones', f, rockpaint('a6a099', '6a6460', 'cfc8bb', seed=8, moss=0.07), 0.0105, 1500, 0.5, at=(0, 0.03, 0)), S('bed', lambda P: box(P, (0, 0.012, 0), (0.415, 0.016, 0.415), 0.012), soft('8a6a45', '5b4128', 'ab8a5e', speck=0.2), 0.012, 120, 0.5, at=(0, 0.01, 0), texel=0.6)], out, 512, reach=0.05)


def wallparts(gap=None):
    xs = (-0.33, -0.11, 0.11, 0.33)
    rows = [((x, 0.45 + 0.006 * np.sin(x * 30), 0), None, None) for x in xs]
    if gap:
        rows = [((-0.355, 0.45, 0), None, (0.080, 0.42, 0.035)), ((0.355, 0.45, 0), None, (0.080, 0.42, 0.035)), ((-0.14, 0.165, 0), None, (0.125, 0.135, 0.035)), ((0.14, 0.165, 0), None, (0.125, 0.135, 0.035)), ((-0.14, 0.80, 0), None, (0.125, 0.070, 0.035)), ((0.14, 0.80, 0), None, (0.125, 0.070, 0.035))]
    p = [boards('planks', rows, (0.106, 0.42, 0.035), 1, seed=5, at=(0, 0.45, 0), size=0.55, tris=900)]
    rails = [((0, 0.060, 0), None, None), ((0, 0.865, 0), None, None)]
    p.append(boards('rails', rails, (0.47, 0.048, 0.058), 0, col=DARK, seed=7, at=(0, 0.45, 0), size=0.58, tris=420))
    p.append(boards('posts', [((-0.455, 0.46, 0), None, None), ((0.455, 0.46, 0), None, None)], (0.050, 0.46, 0.062), 1, col=DARK, seed=9, at=(0, 0.46, 0), size=0.60, tris=420))
    return p


@item
def wall(out):
    save('wall', wallparts() + [nails([(x + s * 0.055, y, 0.062) for x in (-0.33, -0.11, 0.11, 0.33) for s in (-1, 1) for y in (0.060, 0.865)], 0.012, at=(0, 0.46, 0), size=0.6)], out, 512, reach=0.08)


@item
def window(out):
    fr = lambda P: np.minimum(smax(box(P, (0, 0.515, 0.0), (0.285, 0.235, 0.062), 0.016), -box(P, (0, 0.515, 0), (0.228, 0.178, 0.2), 0.010), 0.008), np.minimum(box(P, (0, 0.515, 0), (0.018, 0.20, 0.030), 0.008), box(P, (0, 0.515, 0), (0.25, 0.018, 0.030), 0.008)))

    def gp(P, N):
        c = mix(flat(P, '9fd6e6'), 'd8f3f7', step(0.35, 0.68, P[:, 1]))
        return mix(c, 'ffffff', 0.7 * step(0.030, 0.022, np.abs(P[:, 0] * 0.8 + P[:, 1] - 0.56)))
    sill = lambda P: box(P, (0, 0.262, 0.045), (0.315, 0.024, 0.062), 0.012)
    save('window', wallparts(gap=True) + [S('frame', fr, wood(0, 'e2b57c', 'a7733f', 'f6d8a6', seed=2, scale=0.6), 0.0095, 1000, 0.34, at=(0, 0.515, 0)), S('glass', lambda P: box(P, (0, 0.515, 0), (0.235, 0.185, 0.010), 0.006), gp, 0.0085, 160, 0.3, at=(0, 0.515, 0)), S('sill', sill, wood(0, 'e2b57c', 'a7733f', 'f6d8a6', seed=4, scale=0.6), 0.010, 200, 0.36, at=(0, 0.26, 0.04))], out, 512, reach=0.08)


@item
def door(out):
    arch = lambda x, y, w, t: np.minimum(box2(x, y, 0, t / 2 - 0.05, w, t / 2 + 0.05), np.hypot(x, y - t) - w)
    slab_ = lambda P: prism(arch(P[:, 0], P[:, 1], 0.262, 0.62), P[:, 2], 0.032, 0.012) + 0.010 * step(0.012, 0.004, np.abs(((P[:, 0] + 0.262) / 0.131) % 1.0 - 0.5) * -0.131 + 0.0655)
    fr = lambda P: smax(prism(arch(P[:, 0], P[:, 1], 0.345, 0.62), P[:, 2], 0.066, 0.016), -(arch(P[:, 0], P[:, 1] + 0.1, 0.272, 0.72)), 0.010)
    iron_ = lambda P: np.min([box(P, (-0.12, y, 0.040), (0.150, 0.022, 0.010), 0.008) for y in (0.20, 0.62)] + [ring(P, (0.170, 0.40, 0.062), (0, 0.2, 1), 0.034, 0.0105)] + [sphere(P, (-0.12 + k * 0.10, y, 0.048), 0.014) for k in (-1, 0, 1) for y in (0.20, 0.62)] + [sphere(P, (0.170, 0.436, 0.044), 0.020)], 0)
    keep = lambda V: V[:, 1] > -0.002
    dp = wood(1, 'c4813f', '85502a', 'e9b06c', seed=6, scale=0.55)
    save('door', [S('door', slab_, lambda P, N: dp(P + np.stack([np.floor((P[:, 0] + 0.262) / 0.131) * 0.4] * 3, 1).astype(F32), N), 0.0095, 900, 0.48, at=(0, 0.44, 0), keep=keep), S('frame', fr, wood(1, *DARK, seed=8, scale=0.55), 0.0105, 900, 0.52, at=(0, 0.48, 0), keep=keep), S('iron', iron_, soft('5b636f', '343a44', 'a4aebb'), 0.0070, 900, 0.36, at=(0, 0.42, 0.04))], out, 512, reach=0.08, hide=0.004)


@item
def roof(out):
    R = rot(-38, 0, 0)

    def f(P):
        q = local(P, (0, 0.33, 0), R)
        d = np.full(len(P), 9.0, F32)
        for r_ in range(4):
            z = -0.33 + r_ * 0.215
            for k in range(-2, 4):
                x = (k - 0.5) * 0.205 + (0.1025 if r_ % 2 else 0)
                w = 0.097
                if abs(x) > 0.52:
                    continue
                d = np.minimum(d, box(local(q, (x, 0.012, z), rot(7, 0, 1.5 * np.sin(k * 7 + r_))), (0, 0, 0), (w, 0.020, 0.150), 0.017))
        return d + 0.004 * noise(P, 12.0, 3)

    def paint(P, N):
        q = local(P, (0, 0.33, 0), R)
        rr = np.floor((q[:, 2] + 0.33 + 0.150) / 0.215)
        k = np.floor((q[:, 0] - np.where(rr % 2 > 0, 0.1025, 0)) / 0.205)
        t = np.sin(k * 5.1 + rr * 3.7)
        c = wood(1, 'b5683a', '713a1e', 'dc9560', seed=4, scale=0.5)(np.stack([q[:, 0], q[:, 2], q[:, 1]], 1).astype(F32), N) * (1 + 0.12 * t)[:, None]
        return c
    beams = [((s * 0.40, 0.285, 0.0), R, (0.035, 0.035, 0.48)) for s in (-1, 1)]
    save('roof', [S('shingles', f, paint, 0.0115, 2600, 0.68, at=(0, 0.33, 0)), boards('beams', beams, (0.035, 0.035, 0.48), 2, col=DARK, size=0.62, at=(0, 0.3, 0), tris=300)], out, 512, reach=0.08)


@item
def ceiling(out):
    rows = [((x, 0.110, 0), None, None) for x in (-0.315, -0.105, 0.105, 0.315)]
    beams = [((0, 0.040, z), None, None) for z in (-0.26, 0.26)]
    save('ceiling', [boards('planks', rows, (0.100, 0.028, 0.42), 2, seed=11, at=(0, 0.10, 0), size=0.5, col=('d3a166', '96663a', 'efc995')), boards('beams', beams, (0.45, 0.045, 0.050), 0, col=DARK, seed=12, at=(0, 0.04, 0), size=0.5, tris=300)], out, 512, reach=0.06)


@item
def chest(out):
    base = lambda P: smax(box(P, (0, 0.165, 0), (0.300, 0.165, 0.195), 0.026), P[:, 1] - 0.305, 0.008) + 0.006 * step(0.014, 0.004, np.abs((P[:, 1] / 0.102) % 1 - 0.5) * -0.102 + 0.051)
    lid = lambda P: smax(smax(cyl(P, (-0.300, 0.300, 0), (0.300, 0.300, 0), 0.198, 0.026) * 1.0, 0.318 - P[:, 1], 0.010), P[:, 1] - 0.478, 0.03)
    band = lambda P: np.min([smax(np.minimum(smax(box(P, (x, 0.165, 0), (0.034, 0.172, 0.206), 0.018), P[:, 1] - 0.306, 0.006), smax(smax(cyl(P, (x - 0.034, 0.300, 0), (x + 0.034, 0.300, 0), 0.210, 0.012), 0.316 - P[:, 1], 0.006), P[:, 1] - 0.490, 0.03)), np.abs(P[:, 0] - x) - 0.036, 0.005) for x in (-0.205, 0.205)], 0)
    clasp = lambda P: smin(box(P, (0, 0.318, 0.206), (0.045, 0.054, 0.018), 0.012), ring(P, (0, 0.292, 0.226), (0, 0, 1), 0.021, 0.008), 0.005)
    g = wood(0, 'b9743c', '774420', 'e0a566', seed=3, scale=0.55)
    save('chest', [S('base', base, g, 0.0100, 800, 0.36, at=(0, 0.17, 0)), S('lid', lid, g, 0.0100, 800, 0.36, at=(0, 0.38, 0)), S('bands', band, soft('6b7482', '3f4652', 'b3bdc9'), 0.0085, 1500, 0.36, at=(0, 0.25, 0)), S('clasp', clasp, soft('f0bb3f', 'a87018', 'ffe594'), 0.0060, 420, 0.1, at=(0, 0.31, 0.21))], out, 512, reach=0.08, rough=0.75)


@item
def bed(out):
    fr = [((0, 0.17, 0.03), None, (0.330, 0.060, 0.62)), ((0, 0.36, -0.62), None, (0.345, 0.27, 0.040)), ((0, 0.235, 0.66), None, (0.345, 0.150, 0.036))]
    legs = [((s * 0.325, 0.33 if z < 0 else 0.22, z), None, (0.045, 0.34 if z < 0 else 0.21, 0.045)) for s in (-1, 1) for z in (-0.625, 0.665)]
    knob = lambda P: np.min([sphere(P, (s * 0.325, 0.70 if z < 0 else 0.46, z), 0.050) for s in (-1, 1) for z in (-0.625, 0.665)], 0)
    mat_ = lambda P: box(P, (0, 0.265, 0.02), (0.300, 0.070, 0.585), 0.050)
    pil = lambda P: ellipsoid(P, (0, 0.360, -0.415), (0.250, 0.075, 0.150)) * 0.7 + 0.3 * box(P, (0, 0.360, -0.415), (0.235, 0.060, 0.135), 0.055)
    bl = lambda P: box(P, (0, 0.292, 0.185), (0.332, 0.092, 0.440), 0.070) + 0.007 * noise(P * A3(9, 2, 6), 1.0, 4)

    def bp(P, N):
        c = soft('e9a03c', 'a8641c', 'ffcf74')(P, N)
        gx, gz = np.floor((P[:, 0] + 0.5) / 0.166), np.floor((P[:, 2] + 0.3) / 0.166)
        c = mix(c, '3f8f86', 0.92 * (((gx + gz) % 2) > 0.5))
        c = mix(c, 'fff0cc', 0.8 * step(0.010, 0.004, np.minimum(0.083 - np.abs((P[:, 0] + 0.5) % 0.166 - 0.083), 0.083 - np.abs((P[:, 2] + 0.3) % 0.166 - 0.083))))
        c = mix(c, 'fff0cc', step(-0.150, -0.185, P[:, 2]))
        return c * (0.80 + 0.22 * np.clip(N[:, 1], 0, 1))[:, None]
    save('bed', [boards('frame', fr, None, 0, seed=4, size=0.8, at=(0, 0.3, 0), h=0.0135, tris=700), boards('legs', legs, None, 1, col=DARK, seed=5, size=0.8, at=(0, 0.3, 0), h=0.0135, tris=500), S('knobs', knob, soft(*DARK), 0.0120, 400, 0.8, at=(0, 0.5, 0), texel=0.5), S('mattress', mat_, soft('f6ecd4', 'cbb68c', 'fffdf5'), 0.0140, 400, 0.7, at=(0, 0.26, 0), texel=0.5), S('pillow', pil, soft('fdf8ec', 'cfc0a2', 'ffffff'), 0.0110, 500, 0.3, at=(0, 0.36, -0.41)), S('blanket', bl, bp, 0.0125, 900, 0.6, at=(0, 0.29, 0.18), texel=1.4)], out, 512, reach=0.10)


@item
def table(out):
    top = [((0, 0.430, z), None, None) for z in (-0.185, 0.0, 0.185)]
    legs = [((x, 0.205, z), None, None) for x in (-0.36, 0.36) for z in (-0.20, 0.20)]
    save('table', [boards('top', top, (0.47, 0.034, 0.090), 0, seed=6, size=0.6, at=(0, 0.42, 0)), boards('legs', legs, (0.044, 0.205, 0.044), 1, col=DARK, seed=7, size=0.5, at=(0, 0.2, 0), tris=500), boards('rail', [((0, 0.330, z), None, None) for z in (-0.20, 0.20)], (0.36, 0.036, 0.024), 0, col=DARK, seed=8, size=0.5, at=(0, 0.33, 0), tris=260)], out, 512, reach=0.10)


@item
def stairs(out):
    st = [((0, 0.045 + 0.150 * i, 0.30 - 0.20 * i), None, (0.33, 0.034, 0.125)) for i in range(4)]
    side = lambda P: np.minimum(*[smax(box(local(P, (s * 0.335, 0.235, 0.0), rot(36.8, 0, 0)), (0, 0, 0), (0.030, 0.085, 0.46), 0.016), -P[:, 1], 0.01) for s in (-1, 1)])
    save('stairs', [boards('steps', st, None, 0, seed=9, size=0.6, at=(0, 0.28, 0), h=0.0115), S('sides', side, wood(2, *DARK, seed=3, scale=0.55), 0.0120, 700, 0.62, at=(0, 0.28, 0))], out, 512, reach=0.10)


@item
def garden(out):
    B, rng, L = Bunch(), np.random.default_rng(3), petal(na=5, m=2, dome=0.35, bend=0.55, tip=0.30, belly=0.52)
    rows = [((0, 0.090, s * 0.30), None, (0.42, 0.090, 0.034)) for s in (-1, 1)] + [((s * 0.40, 0.092, 0), None, (0.034, 0.092, 0.31)) for s in (-1, 1)]
    posts = [((x, 0.110, z), None, (0.045, 0.110, 0.045)) for x in (-0.405, 0.405) for z in (-0.305, 0.305)]
    soil = lambda P: box(P, (0, 0.075, 0), (0.385, 0.075, 0.285), 0.03) - 0.022 * np.cos(P[:, 2] * 33) * step(0.10, 0.16, P[:, 1]) + 0.010 * noise(P, 22.0, 5)
    for i, x in enumerate((-0.27, -0.09, 0.09, 0.27)):
        for j, z in enumerate((-0.185, 0.005, 0.19)):
            for k in range(5):
                a = k * 2.39996 + i + j
                o = np.array([np.cos(a), 1.10 - 0.12 * k, np.sin(a)])
                s = 0.105 * (1 + 0.15 * rng.normal())
                B.leaf(L, A3(x, 0.145, z), frame(o, (0, 1, 0)), (s, s * 0.60, s * 0.60), 0.42 + 0.06 * rng.normal() + 0.05 * k)
    save('garden', [boards('box', rows, None, 0, seed=4, size=0.5, at=(0, 0.09, 0), tris=700), boards('posts', posts, None, 1, col=DARK, seed=5, size=0.5, at=(0, 0.1, 0), tris=400), S('soil', soil, soft('6b4327', '3c2415', '94623a', speck=0.25, scale=34), 0.0115, 900, 0.45, at=(0, 0.08, 0))], out, 512, reach=0.08, leaves=B)


@item
def boat(out):
    def hull(P, o=0.0):
        t = np.clip(P[:, 0] / 0.82, -1, 1)
        w = (0.285 - o) * np.sqrt(np.clip(1 - np.abs(t) ** 2.6, 0, 1)) + 0.004
        y0 = 0.050 + 0.12 * np.abs(t) ** 3 + o * 0.8
        yy = np.clip((P[:, 1] - y0) / 0.24, 0, 2)
        e = np.abs(P[:, 2]) - w * np.clip(yy, 0.0001, 1.25) ** 0.42
        return smax(smax(e * 0.70, y0 - P[:, 1], 0.02), np.abs(P[:, 0]) - 0.80 + o, 0.02)
    rim = lambda P: 0.300 + 0.075 * (P[:, 0] / 0.82) ** 2
    shell = lambda P: smax(smax(hull(P), -hull(P, 0.032), 0.006), P[:, 1] - rim(P), 0.010)

    def edge(P):
        t = np.clip(P[:, 0] / 0.82, -1, 1)
        w = 0.285 * np.sqrt(np.clip(1 - np.abs(t) ** 2.6, 0, 1)) + 0.004
        return smax(np.hypot(np.abs(P[:, 2]) - w * 1.03 + 0.012, (P[:, 1] - rim(P)) * 1.0) * 0.8 - 0.026, np.abs(P[:, 0]) - 0.815, 0.02)
    seats = [((x, 0.232, 0), None, (0.070, 0.018, 0.245)) for x in (-0.30, 0.22)]
    oar = lambda P: np.min([smin(tube(P, [(x - 0.08, 0.36, s * 0.10), (x + 0.20, 0.32, s * 0.62)], [0.017, 0.015]), ellipsoid(local(P, (x + 0.235, 0.313, s * 0.69), rot(0, -28 * s, 0)), (0, 0, 0), (0.055, 0.014, 0.120)), 0.02) for x, s in ((-0.02, 1), (-0.02, -1))], 0)

    def hp(P, N):
        c = wood(0, 'b9743c', '774420', 'dfa565', seed=5, scale=0.45)(P, N)
        c = mix(c, '6d3f20', 0.7 * step(0.012, 0.004, np.abs((P[:, 1] / 0.075) % 1 - 0.5) * -0.075 + 0.0375))
        return mix(c, '3f8f86', 0.9 * step(0.028, 0.020, np.abs(P[:, 1] - rim(P) + 0.068)) * step(0.1, 0.3, np.abs(N[:, 2]) + np.abs(N[:, 0])))
    save('boat', [S('hull', shell, hp, 0.0145, 1900, 0.9, at=(0, 0.2, 0), texel=1.2), S('rim', edge, wood(0, 'dcaa6e', '9a6a3c', 'f4d09b', seed=3, scale=0.5), 0.0125, 900, 0.9, at=(0, 0.33, 0), texel=0.7), boards('seats', seats, None, 2, seed=6, size=0.5, at=(0, 0.23, 0), tris=260), S('oars', oar, wood(2, 'e0b27a', 'a0713f', 'f7dcb0', seed=7), 0.0120, 700, 0.9, at=(0, 0.33, 0), texel=0.7)], out, 512, reach=0.12)


# ---------------------------------------------------------------- lamps
def lantern(c, s, metal, light, glass_r=0.80, name=''):
    """Small lantern around c, s = height."""
    c = np.asarray(c, F32)
    gl = lambda P: cyl(P, c + A3(0, -0.30 * s, 0), c + A3(0, 0.26 * s, 0), 0.27 * s * glass_r, 0.10 * s)

    def fr(P):
        q = P - c
        d = np.minimum(cyl(q, (0, -0.42 * s, 0), (0, -0.30 * s, 0), 0.31 * s, 0.035 * s), smin(cyl(q, (0, 0.24 * s, 0), (0, 0.33 * s, 0), 0.31 * s, 0.035 * s), cone(q, (0, 0.33 * s, 0), (0, 0.44 * s, 0), 0.17 * s, 0.06 * s), 0.05 * s))
        for k in range(4):
            a = k * np.pi / 2 + np.pi / 4
            d = np.minimum(d, tube(q, [(0.255 * s * np.cos(a), -0.33 * s, 0.255 * s * np.sin(a)), (0.255 * s * np.cos(a), 0.27 * s, 0.255 * s * np.sin(a))], [0.030 * s, 0.030 * s]))
        return np.minimum(d, ring(q, (0, 0.54 * s, 0), (0, 0, 1), 0.085 * s, 0.026 * s))

    def gp(P, N):
        r = np.hypot(P[:, 0] - c[0], (P[:, 1] - c[1] + 0.05 * s) * 0.8) / (0.27 * s)
        return mix(flat(P, light[0]), light[1], step(0.15, 1.0, r))
    return [S('light' + name, gl, gp, 0.045 * s, 320, 0.5 * s, at=c), S('frame' + name, fr, soft(*metal), 0.026 * s, 1100, 0.68 * s, at=c + A3(0, 0.05 * s, 0))]


IRON, WARM = ('5f6774', '363c47', 'a7b1be'), ('fff6c0', 'ffc04a')


@item
def deskLamp(out):
    save('deskLamp', lantern((0, 0.130, 0), 0.30, ('c98147', '86481f', 'f0b685'), WARM), out, reach=0.06, glow=('light',))


@item
def wallLamp(out):
    arm = lambda P: np.minimum(box(P, (0, 0.30, -0.120), (0.050, 0.085, 0.016), 0.012), tube(P, [(0, 0.34, -0.11), (0, 0.375, -0.04), (0, 0.338, 0.0)], [0.013, 0.013, 0.010], 0.004))
    save('wallLamp', lantern((0, 0.170, 0), 0.26, IRON, WARM) + [S('arm', arm, soft(*IRON), 0.0070, 420, 0.2, at=(0, 0.3, -0.06))], out, ground=None, reach=0.06, glow=('light',))


@item
def yardLamp(out):
    post = lambda P: np.min([tube(P, [(0, 0.0, 0), (0.008, 0.55, 0), (0, 1.05, 0)], [0.048, 0.040, 0.036]), tube(P, [(0, 0.96, 0), (0.12, 1.02, 0), (0.235, 1.00, 0)], [0.026, 0.024, 0.020], 0.01), tube(P, [(0, 0.80, 0), (0.12, 0.99, 0)], [0.020, 0.018])], 0) + 0.004 * noise(P * A3(22, 5, 22), 1.0, 3)
    st = [rocky((0.095 * np.cos(a), 0.030, 0.095 * np.sin(a)), (0.062, 0.044, 0.056), 70 + i, n=7) for i, a in enumerate(np.arange(5) * 1.2566)]
    save('yardLamp', lantern((0.235, 0.800, 0), 0.30, IRON, WARM) + [S('post', post, wood(1, *OAK, seed=3, scale=0.7), 0.0105, 700, 0.62, at=(0.05, 0.52, 0)), S('stones', lambda P: np.min([g(P) for g in st], 0), rockpaint(seed=3, moss=0.4), 0.009, 700, 0.2, at=(0, 0.03, 0))], out, 512, reach=0.08, glow=('light',))


def gemlamp(name, out, col, base, spec, light=None):
    p = [S(f'gem{i}', lambda P, s=s: gem(P, *s), lambda P, N: mix(soft(*col, lo=0.7, hi=0.7)(P, N), col[2], 0.55 * step(0.2, 0.9, N[:, 0] * -0.7 + N[:, 2] * 0.5)), 0.0058, 220, 0.3, at=(0, 0.2, 0)) for i, s in enumerate(spec)]
    save(name, p + base, out, reach=0.06, glow=tuple(q.name for q in p), rough=0.45, tint=(0.55, 0.5, 0.65))


def bowl_base(col, seed=5):
    f = lambda P: smax(smax(ellipsoid(P, (0, 0.105, 0), (0.115, 0.085, 0.115)), P[:, 1] - 0.112, 0.010), -ellipsoid(P, (0, 0.125, 0), (0.090, 0.055, 0.090)), 0.008)
    return [S('bowl', f, col, 0.0062, 800, 0.16, at=(0, 0.07, 0)), S('foot', lambda P: smin(cyl(P, (0, 0.0, 0), (0, 0.022, 0), 0.075, 0.009), cyl(P, (0, 0.01, 0), (0, 0.05, 0), 0.040, 0.01), 0.015), col, 0.0062, 360, 0.1, at=(0, 0.02, 0))]


@item
def crystalLamp(out):
    gemlamp('crystalLamp', out, ('a878ec', '6a3fb8', 'ecd8ff'), bowl_base(soft('d0854c', '8a4a22', 'f2b98a')), [((0, 0.08, 0), (0.005, 0.330, 0), 0.040, 0.2), ((-0.040, 0.08, 0.015), (-0.085, 0.245, 0.030), 0.028, 0.5), ((0.042, 0.08, 0.0), (0.090, 0.225, 0.010), 0.027, 0.1)])


@item
def frostLamp(out):
    gemlamp('frostLamp', out, ('9adcf2', '4a9cc8', 'f2fdff'), bowl_base(rockpaint(seed=4)), [((0, 0.08, 0), (0.0, 0.330, 0), 0.036, 0.3, 0.006, 0.55), ((-0.040, 0.08, 0.010), (-0.080, 0.235, 0.020), 0.026, 0.5, 0.006, 0.55), ((0.042, 0.08, 0.0), (0.085, 0.215, 0.010), 0.025, 0.1, 0.006, 0.55)])


@item
def goldLamp(out):
    save('goldLamp', lantern((0, 0.130, 0), 0.30, ('f0b93c', 'a56d16', 'ffe79a'), WARM), out, reach=0.06, glow=('light',), rough=0.45, tint=(0.7, 0.5, 0.25))


@item
def beacon(out):
    legs = lambda P: np.min([tube(P, [(0.30 * np.cos(a), 0.0, 0.30 * np.sin(a)), (0.055 * np.cos(a), 0.86, 0.055 * np.sin(a))], [0.036, 0.028]) for a in np.arange(4) * np.pi / 2 + np.pi / 4] + [box(P, (0, y, 0), (w, 0.022, w), 0.012) for y, w in ((0.34, 0.165), (0.86, 0.120))], 0)
    st = lambda P: smax(star2(P[:, 0], P[:, 1] - 1.090, 0.200, 0.100) + 0.55 * np.abs(P[:, 2]) - 0.014, np.abs(P[:, 2]) - 0.062, 0.02) * 0.88
    cup = lambda P: ring(P, (0, 0.905, 0), (0, 1, 0), 0.075, 0.026)
    gs = [S(f'gem{i}', lambda P, s=s: gem(P, *s), soft('a878ec', '6a3fb8', 'ecd8ff', hi=0.8), 0.0075, 200, 0.3, at=(0, 0.45, 0)) for i, s in enumerate([((0.02, 0.35, 0.02), (0.02, 0.62, 0.03), 0.040, 0.2), ((-0.050, 0.35, 0.03), (-0.080, 0.53, 0.05), 0.030, 0.5), ((0.075, 0.35, 0.0), (0.100, 0.50, 0.02), 0.028, 0.1)])]
    save('beacon', [S('legs', legs, wood(1, *OAK, seed=3, scale=0.7), 0.0115, 1300, 0.6, at=(0, 0.45, 0)), S('cup', cup, soft('d0854c', '8a4a22', 'f2b98a'), 0.008, 420, 0.12, at=(0, 0.905, 0)), S('star', st, soft('ffd343', 'd98f1a', 'fff6b8', hi=0.8), 0.0085, 900, 0.26, at=(0, 1.09, 0))] + gs, out, 512, reach=0.10, glow=('star', 'gem0', 'gem1', 'gem2'))


@item
def nest(out):
    def weave(P):
        d = np.full(len(P), 9.0, F32)
        for i, (y, R, r) in enumerate(((0.050, 0.290, 0.058), (0.125, 0.325, 0.056), (0.195, 0.335, 0.052))):
            a = np.arctan2(P[:, 2], P[:, 0])
            d = smin(d, ring(P, (0, y, 0), (0.02 * (i - 1), 1, 0.02), R, r) + 0.010 * np.sin(a * 26 + i * 2 + P[:, 1] * 60), 0.012)
        return d
    cush = lambda P: ellipsoid(P, (0, 0.110, 0), (0.285, 0.075, 0.285)) + 0.006 * noise(P, 12.0, 3)

    def cp(P, N):
        c = soft('5a7fd0', '2f4a8c', '93b4f2')(P, N)
        for x, z, s in ((-0.10, 0.08, 0.050), (0.11, 0.02, 0.060), (0.00, -0.13, 0.045), (-0.04, 0.19, 0.036)):
            c = mix(c, 'ffe57a', step(0.004, -0.002, star2(P[:, 0] - x, P[:, 2] - z, s, s * 0.45)))
        return c
    save('nest', [S('weave', weave, soft('c99a58', '7d5428', 'ecc88c', speck=0.25, scale=34), 0.0115, 2600, 0.45, at=(0, 0.12, 0)), S('cushion', cush, cp, 0.0110, 700, 0.35, at=(0, 0.11, 0), texel=1.4)], out, 512, reach=0.09)


@item
def bag(out):
    body = lambda P: box(P, (0, 0.175, 0), (0.135, 0.160, 0.082), 0.060) + 0.004 * noise(P, 14.0, 3)
    flap = lambda P: smax(box(P, (0, 0.265, 0.010), (0.143, 0.085, 0.092), 0.060), -(P[:, 1] - 0.205 + 1.8 * P[:, 0] ** 2 * -1), 0.012)
    pock = lambda P: box(P, (0, 0.100, 0.090), (0.080, 0.062, 0.030), 0.026)
    side = lambda P: np.minimum(*[box(P, (s * 0.142, 0.120, 0.0), (0.030, 0.070, 0.055), 0.026) for s in (-1, 1)])
    straps = lambda P: np.min([box(P, (s * 0.062, 0.215, 0.100), (0.014, 0.080, 0.010), 0.007) for s in (-1, 1)] + [ring(P, (0, 0.352, -0.030), (0, 0, 1), 0.040, 0.012)], 0)
    buck = lambda P: np.min([smax(box(P, (s * 0.062, 0.182, 0.112), (0.023, 0.021, 0.008), 0.006), -box(P, (s * 0.062, 0.182, 0.112), (0.012, 0.010, 0.03), 0.004), 0.003) for s in (-1, 1)], 0)
    roll = lambda P: cyl(P, (-0.150, 0.385, -0.010), (0.150, 0.385, -0.010), 0.046, 0.018)
    save('bag', [S('body', body, soft('a8743f', '6a4322', 'd09c62', speck=0.06), 0.0068, 900, 0.22, at=(0, 0.18, 0)), S('flap', flap, soft('8a5a30', '553318', 'b98350', speck=0.06), 0.0068, 700, 0.22, at=(0, 0.26, 0)), S('pocket', pock, soft('b9834a', '75491f', 'dcae72'), 0.0062, 420, 0.13, at=(0, 0.1, 0.09)), S('sides', side, soft('b9834a', '75491f', 'dcae72'), 0.0068, 420, 0.22, at=(0, 0.12, 0)), S('straps', straps, soft('5f3b1f', '3a2210', '8e5e36'), 0.0055, 620, 0.2, at=(0, 0.27, 0.05)), S('buckles', buck, soft('f0bb3f', 'a87018', 'ffe594'), 0.0040, 420, 0.1, at=(0, 0.18, 0.11)),
                S('roll', roll, lambda P, N: mix(soft('5f9f8e', '316156', '9dd0c0')(P, N), 'f0e2bb', step(0.018, 0.012, np.abs(np.abs(P[:, 0]) - 0.085))), 0.0068, 420, 0.2, at=(0, 0.385, 0))], out, 512, reach=0.07)


@item
def hunterCharm(out):
    cord = lambda P: tube(P, np.array([(0.125 * np.sin(a), 0.255 - 0.125 * np.cos(a) * (1.15 if np.cos(a) < 0 else 1.0), 0) for a in np.linspace(0, 2 * np.pi, 25)]), [0.0085] * 25)
    pts = bezier((0.0, 0.140, 0.012), (-0.012, 0.060, 0.012), (0.030, 0.000, 0.012), 7)
    tooth = lambda P: tube(P, pts, [0.029, 0.030, 0.028, 0.024, 0.018, 0.011, 0.004], 0.006)
    bead = lambda P: np.min([sphere(P, (s * 0.058, 0.150, 0.004), 0.0205) for s in (-1, 1)], 0)
    fur_ = lambda P: np.min([ellipsoid(local(P, (s * 0.092, 0.092, 0), rot(0, 0, s * 16)), (0, 0, 0), (0.022, 0.055, 0.013)) + 0.004 * noise(P * A3(3, 1, 3), 22.0, 3) for s in (-1, 1)], 0)
    save('hunterCharm', [S('cord', cord, soft('8a5a30', '553318', 'b98350'), 0.0050, 900, 0.2, at=(0, 0.25, 0)), S('tooth', tooth, soft('f8eed6', 'c9b283', 'ffffff'), 0.0050, 500, 0.12, at=(0, 0.07, 0)), S('beads', bead, soft('3f9f94', '1f5f58', '8fe0d2'), 0.0045, 400, 0.1, at=(0, 0.15, 0)), S('fur', fur_, soft('a56a3c', '6d3f20', 'dcb27e', speck=0.2, scale=60), 0.0050, 600, 0.16, at=(0, 0.09, 0)), wrap((0, 0.137, 0.012), (0, 1, 0), 0.029, 2, r=0.007)], out, ground=None)


for k in list(ITEMS):
    if ITEMS[k].__module__ != __name__:
        del ITEMS[k]
if __name__ == '__main__':
    run(sys.argv)
