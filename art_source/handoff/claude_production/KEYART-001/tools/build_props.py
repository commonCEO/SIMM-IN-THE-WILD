"""Camp props after the painting. Run: python3 build_props.py <out folder> <tent|bench|boulder|logs|stones|can|daisies> ..."""
import sys, time, os, json
from PIL import Image, ImageDraw, ImageFilter
from clay import *
from foliage import *

OUT = sys.argv[1]
t0 = time.time()
A3 = lambda *a: np.array(a, F32)


def unit3(v):
    v = np.asarray(v, F32)
    return v / np.linalg.norm(v)


def mix(c, d, k):
    k = np.clip(k, 0, 1)[:, None]
    return c * (1 - k) + (hexc(d) if isinstance(d, str) else np.asarray(d)) * k


def flat(P, h):
    return np.repeat(hexc(h)[None].astype(F32), len(P), 0)


def grain(P, base, dark, light, axis, seed=1, scale=1.0, amount=0.5):
    """Soft painted wood: long streaks along axis."""
    s = np.full(3, 26.0 * scale)
    s[axis] = 2.6 * scale
    n = fbm(P * s.astype(F32), 1.0, 3, seed)
    c = flat(P, base)
    c = mix(c, dark, amount * step(0.05, 0.55, n))
    return mix(c, light, amount * step(0.05, 0.60, -n))


def finish(name, parts, size=1024, reach=0.10, B=None, pal=None, extra=(), tint=(0.50, 0.36, 0.28), rough=0.85, strength=0.9, F=None, n=20):
    G = F or union(parts)
    shade(parts, G, reach=reach, n=n, steps=5, ground=0.0)
    nt, V = save_plant(os.path.join(OUT, name + '.glb'), name, B, pal, parts, wood_size=size, wood_tint=tint, wood_rough=rough, strength=strength, extra=extra)
    print(f'{time.time() - t0:5.1f}s {name} {nt} triangles, size', np.round(V.max(0) - V.min(0), 2), 'low', round(float(V[:, 1].min()), 3))


LEAF = palette([(0.0, '14300f', '1c4014', '275018'), (0.25, '2b5a18', '3a711e', '4f8626'), (0.50, '4a7f22', '66992b', '84ae33'), (0.72, '7da32e', 'a0ba38', 'bfce45'), (0.88, 'aabb3b', 'c8d04b', 'dfde62'), (1.0, 'cdd24e', 'e5e36a', 'f5f0a0')], seed=2)
MOSSY = palette([(0.0, '262a0b', '33380f', '454916'), (0.25, '444712', '5a5c1a', '76752a'), (0.50, '66661c', '7f7d26', '9c9838'), (0.72, '8f8b2c', 'aaa43a', 'c4bc50'), (0.88, 'aea43e', 'c8bb52', 'dccd70'), (1.0, 'c4b654', 'dccb6e', 'efe0a0')], seed=2)      # dry yellow-green tufts


# ---------------------------------------------------------------- tent
def tent():
    # measured from the painting: upright front, ridge falling to a lower back whose feet stand further out
    W, Zf, Zb, H, HB = 0.65, 0.42, -0.42, 1.21, 1.08
    apF, apB = A3(0, H, Zf - 0.02), A3(0, HB, -0.13)
    poles = []                                        # (points, radii)

    def pole(foot, ap, over, r0, r1, seed):
        foot, ap = np.asarray(foot, float), np.asarray(ap, float)
        d = ap - foot
        e = ap + d / np.linalg.norm(d) * over
        r = np.random.default_rng(seed)
        pts = [foot + (e - foot) * t + np.append(r.normal(size=2) * 0.008, 0)[[0, 2, 1]] * (0 < t < 1) for t in (0, 0.25, 0.5, 0.75, 1.0)]
        poles.append((pts, [r0 * (1 + 0.07 * r.normal()) + (r1 - r0) * t for t in (0, 0.25, 0.5, 0.75, 1.0)]))
    pole((-W, 0.0, Zf), apF + A3(0.0, 0, 0.022), 0.16, 0.036, 0.034, 1)
    pole((W, 0.0, Zf + 0.02), apF + A3(0.0, 0, -0.026), 0.17, 0.043, 0.036, 2)
    pole((-W, 0.0, Zb), apB + A3(0, 0, -0.022), 0.15, 0.035, 0.032, 3)
    pole((W, 0.0, Zb), apB + A3(0, 0, 0.026), 0.17, 0.037, 0.034, 4)
    poles.append(([A3(0, H + 0.040, Zf + 0.10), A3(0, (H + HB) / 2 + 0.022, 0.13), A3(0, HB - 0.005, -0.24)], [0.036, 0.034, 0.036]))      # ridge
    poles.append(([A3(W - 0.055, 0.105, Zf - 0.10), A3(W - 0.03, 0.12, -0.05), A3(W - 0.055, 0.145, Zb - 0.14)], [0.030, 0.032, 0.032]))      # low rail on the right

    def one(k):
        pts, r = poles[k]

        def f(P):
            d = tube(P, pts, r, 0.01)
            return d + 0.0035 * noise(P * A3(22, 22, 22), 1.0, 5 + k)
        return f

    def paint(k):
        pts = poles[k][0]

        def g(P, N):
            c = grain(P, 'a86a3a', '71401f', 'cf9358', 1 if k < 4 else 2, seed=k + 3, scale=0.9, amount=0.55)
            knot = step(0.62, 0.72, noise(P, 13.0, 40 + k))
            c = mix(c, '5e3318', 0.7 * knot)
            ends = np.minimum(np.linalg.norm(P - pts[0], axis=1), np.linalg.norm(P - pts[-1], axis=1))
            ax = np.asarray(pts[-1]) - np.asarray(pts[0])
            ax = ax / np.linalg.norm(ax)
            cut = step(0.55, 0.80, np.abs(N @ ax)) * step(0.06, 0.04, ends)
            return mix(c, 'dcab72', cut)
        return g
    parts = []
    for k in range(len(poles)):
        q = np.array(poles[k][0])
        parts.append(Part(f'pole{k}', one(k), q.min(0) - 0.07, q.max(0) + 0.07, 0.010, 620 if k < 4 else 420, paint(k), texel=1.0))

    def rope(c, ax, R, turns, seed):
        def f(P):
            d = np.full(len(P), 9.0, F32)
            for i in range(turns):
                a = np.asarray(ax, float) + 0.25 * np.random.default_rng(seed + i).normal(size=3)
                d = smin(d, ring(P, c + np.asarray(ax) * (i - (turns - 1) / 2) * 0.026, a / np.linalg.norm(a), R, 0.0145), 0.004)
            return d
        return f
    for i, (c, s) in enumerate(((apF, 10), (apB, 20))):
        parts.append(Part(f'rope{i}', rope(c + A3(0, 0.005, 0), (0.0, 0.0, 1.0), 0.066, 3, s), c - 0.12, c + 0.12, 0.007, 700, lambda P, N: grain(P, 'c49a5c', '8c6432', 'e2c087', 0, 9, 2.0, 0.5), texel=1.0))

    # bedroll seen in the doorway
    def roll(P):
        return cyl(P, (0.10, 0.13, -0.05), (0.42, 0.13, -0.10), 0.115, 0.03) + 0.004 * noise(P, 20.0, 3)
    parts.append(Part('bedroll', roll, (-0.05, 0.0, -0.25), (0.58, 0.27, 0.10), 0.010, 380, lambda P, N: grain(P, '6e4a2c', '4b2f1b', '8d6540', 0, 5, 1.2, 0.5), texel=0.5))
    # trodden earth inside, so no grass shows through the doorway
    parts.append(Part('floor', lambda P: box(P, (0, -0.012, 0.0), (W - 0.13, 0.022, 0.38), 0.010) + 0.004 * noise(P, 9.0, 31), (-W, -0.05, Zb), (W, 0.05, Zf), 0.020, 160, lambda P, N: grain(P, '4a3320', '33210f', '5f452b', 0, 33, 1.0, 0.5), texel=0.4))
    build(parts, hide_depth=0.004)

    # canvas: cream cloth with soft folds; the inside is dark
    def cloth(folds, seed, base='dfc194', deep=0.66):
        def g(u, v, ins):
            P = np.stack([u * 7, v * 5, np.full_like(u, seed)], 1).astype(F32)
            c = np.repeat(hexc(base)[None], len(u), 0) * (1 + 0.05 * fbm(P, 1.0, 3, seed))[:, None]
            c = c * (1 + 0.018 * np.sin(u * 420) * np.sin(v * 520))[:, None]
            fl = folds(u, v)
            c = mix(c, '9a7449', deep * step(0.05, 1.0, -fl))
            c = mix(c, 'f8e2b8', 0.50 * step(0.1, 1.0, fl))
            c = mix(c, '9a7f58', 0.55 * step(0.86, 1.0, v) * (0.6 + 0.4 * noise(P, 3.0, seed + 5)))
            c = mix(c, '8a6d49', 0.45 * step(0.10, 0.0, v))
            stain = step(0.35, 0.7, fbm(P, 0.7, 2, seed + 9))
            c = mix(c, 'b99c70', 0.35 * stain)
            return np.where(ins[:, None], c * hexc('4a3524')[None] * 0.9, c)
        return g

    def ff(u, v):                                       # folds of the front flap, tighter towards the top
        return np.sin(u * 2 * np.pi * 2.4 + 0.5 + 0.8 * np.sin(v * 2.0)) * 0.90 + 0.12 * np.sin(u * 2 * np.pi * 6.1 + 1.0)

    def front(u, v):
        a = np.array([-0.012, H - 0.03, Zf + 0.015])
        l, r = np.array([-W + 0.065, 0.03, Zf - 0.01]), np.array([0.175, 0.005, Zf + 0.150])
        hem = 0.030 * np.sin(u * 19) + 0.020 * np.sin(u * 47 + 1)
        b = l + (r - l) * u[:, None]
        vv = v * (1 + (hem - 0.02) * (v > 0.8) * (v - 0.8) / 0.2)
        P = a + (b - a) * vv[:, None]
        P[:, 2] += 0.046 * ff(u, v) * vv ** 0.8 + 0.035 * np.sin(np.pi * u) * vv
        P[:, 0] += 0.018 * np.cos(u * 2 * np.pi * 2.4 + 0.5) * vv + (0.05 * vv * step(0.85, 1.0, u)) * -1
        P[:, 1] = np.maximum(P[:, 1], 0.012)
        return P

    def side(sx):
        def g(u, v):
            t0_, t1_ = np.array([sx * 0.030, H + 0.005, Zf - 0.02]), np.array([sx * 0.030, HB + 0.005, -0.14])
            b0, b1 = np.array([sx * (W - 0.055), 0.125 if sx > 0 else 0.05, Zf - 0.035]), np.array([sx * (W - 0.055), 0.125 if sx > 0 else 0.05, Zb + 0.02])
            P = (t0_ + (t1_ - t0_) * u[:, None]) * (1 - v[:, None]) + (b0 + (b1 - b0) * u[:, None]) * v[:, None]
            n = np.array([-sx * 0.84, -0.54, 0])
            sag = 0.050 * np.sin(np.pi * u) * np.sin(np.pi * np.clip(v, 0, 1)) + 0.006 * fs(u, v) * np.sin(np.pi * v) ** 0.5
            return P + n * sag[:, None]
        return g

    def fs(u, v):
        return np.sin((u * 2.2 + v * (0.9 - u)) * 2 * np.pi * 1.6 + 0.6) * 0.7 + 0.3 * np.sin(u * 2 * np.pi * 5 + v * 3)

    def back(u, v):
        a = np.array([0, HB - 0.03, -0.15])
        l, r = np.array([-W + 0.05, 0.03, Zb]), np.array([W - 0.05, 0.03, Zb])
        P = a + (l + (r - l) * u[:, None] - a) * v[:, None]
        P[:, 2] += 0.02 * np.sin(u * 2 * np.pi * 5) * v
        return P
    extra = []
    for fn, nu, nv, fo, s, bs in ((front, 34, 10, ff, 1, 'dfc194'), (side(1), 16, 10, fs, 2, 'efc18c'), (side(-1), 14, 8, fs, 3, 'dfc194'), (back, 14, 6, lambda u, v: np.sin(u * 2 * np.pi * 5), 4, 'dfc194')):
        V, N, T, UV, img = sheet(fn, nu, nv, 0.012, cloth(fo, s, bs, 0.62 if s == 1 else 0.26), 512)
        extra.append((V, N, T, UV, img, 0.95))
    # orient: outside pictures must face away from the tent
    fixed = []
    for V, N, T, UV, img, rough in extra:
        k = len(V) // 2
        o = V[:k] - np.array([0, 0.45, 0.0])
        if (N[:k] * o).sum() < 0:
            UV = np.concatenate([UV[k:], UV[:k]])
        fixed.append((V, N, T, UV, img, rough))

    # vines on both right poles
    B = Bunch()
    rl = petal(na=5, m=2, dome=0.40, bend=0.35, tip=0.10, belly=0.55)
    rng = np.random.default_rng(4)

    def vine(pts, lo, hi, n, size, side_bias):
        pts = np.array(pts)
        a, b = pts[0], pts[-1]
        d = (b - a) / np.linalg.norm(b - a)
        for i in range(n):
            t = lo + (hi - lo) * (i + 0.5) / n
            c = a + (b - a) * t
            w = i * 2.4
            q = frame(d, (0, 1, 0))[:, 0]
            o = np.cos(w) * q * side_bias + np.sin(w) * np.cross(d, q) + np.array([0, 0.25, 0.55])
            o /= np.linalg.norm(o)
            for s_ in (-1, 1):
                if rng.random() < 0.12:
                    continue
                e = o + s_ * 0.9 * np.cross(o, d) + np.array([0, -0.35, 0.15]) + 0.15 * rng.normal(size=3)
                s = size * (1 + 0.18 * rng.normal())
                B.leaf(rl, c + o * 0.030, frame(e, o + [0, 0.6, 0.5]), (s, s * 0.80, s * 0.80), 0.44 + 0.18 * rng.normal() - 0.12 * rl[3], mix_n=0)
    vine(poles[1][0], 0.10, 0.66, 9, 0.092, 1.0)
    vine(poles[3][0], 0.08, 0.86, 16, 0.092, 1.0)
    vine(poles[4][0], 0.50, 0.95, 4, 0.085, 1.0)
    # plant with pink and white flowers between the right feet, and a tuft at the front foot
    fl = []
    for c, n, s in ((A3(W + 0.02, 0.03, 0.02), 20, 0.135), (A3(W - 0.17, 0.02, Zf + 0.10), 15, 0.110), (A3(W + 0.07, 0.02, Zb + 0.10), 11, 0.10)):
        for i in range(n):
            a = i * 2.39996
            el = 0.25 + 0.55 * (i / n)
            o = np.array([np.cos(a) * np.cos(el), np.sin(el), np.sin(a) * np.cos(el)])
            l = s * (1 + 0.15 * rng.normal())
            B.leaf(rl, c + o * 0.015, frame(o, (0, 1, 0)), (l, l * 0.56, l * 0.56), 0.36 + 0.24 * (i / n) + 0.10 * rng.normal(), mix_n=0)
    for i in range(6):
        a = i * 1.05 + 0.3
        fl.append((A3(W + 0.02 + 0.055 * np.cos(a), 0.165 + 0.03 * (i % 3), 0.03 + 0.055 * np.sin(a)), A3(np.cos(a) * 0.5, 1.0, np.sin(a) * 0.5 + 0.4)))

    def petals(P):
        d = np.full(len(P), 9.0, F32)
        for c, q in fl:
            A = frame(q, (0.3, 0, 1))
            for k in range(5):
                a = k * 2 * np.pi / 5
                o = np.cos(a) * A[:, 0] + np.sin(a) * A[:, 2]
                d = np.minimum(d, ellipsoid(P, c + o * 0.019, A3(0.015, 0.008, 0.015), A))
            d = np.minimum(d, sphere(P, c + A[:, 1] * 0.005, 0.010))
        return d

    def pet_paint(P, N):
        k = np.argmin(np.stack([np.linalg.norm(P - c, axis=1) for c, q in fl]), 0)
        r = np.linalg.norm(P - np.array([f[0] for f in fl], F32)[k], axis=1)
        c = np.where((k % 3 == 0)[:, None], hexc('e2849a')[None], hexc('fdf3ea')[None])
        return mix(c, 'eab043', step(0.0135, 0.011, r))
    p = Part('flowers', petals, (W - 0.12, 0.10, -0.11), (W + 0.16, 0.30, 0.17), 0.0055, 1000, pet_paint, texel=1.0)
    build([p], hide_depth=None)
    p.UV = p.UV * 0.12 + np.array([0.875, 0.875])        # its own corner of the picture
    for q in parts:
        q.UV = np.stack([q.UV[..., 0] * 0.87, q.UV[..., 1]], -1) if False else q.UV
    pf = [p]
    FU = union(parts)

    def F(P):                                            # soft darkness inside and under the cloth
        y = P[:, 1]
        inside = np.maximum.reduce([np.abs(P[:, 0]) - (W - 0.10) * (1 - y / H), P[:, 2] - Zf + 0.14, Zb + 0.08 - P[:, 2]])
        return np.minimum(FU(P), np.maximum(inside, 0.02 - inside * 0))
    shade(parts, FU, reach=0.14, n=20, steps=5, ground=0.0)
    p.ao = np.full(len(p.V), 1.0)
    # one picture for poles, one small for flowers
    g = Glb()
    prims, nt, allV = [], 0, []
    for grp, size, nm in ((parts, 1024, 'tent_wood'), (pf, 128, 'tent_flowers')):
        if grp is pf:
            p.UV = (p.UV - np.array([0.875, 0.875])) / 0.12
        im = bake(grp, size, tint=(0.45, 0.32, 0.24), strength=0.9)
        m = g.material(nm, tex=g.image(png_bytes(im), nm), rough=0.9)
        off = np.cumsum([0] + [len(q.V) for q in grp])
        prims.append(g.prim(np.concatenate([q.V for q in grp]), np.concatenate([q.N for q in grp]), np.concatenate([q.T + o for q, o in zip(grp, off)]), m, uv=np.concatenate([q.UV.reshape(-1, 2) for q in grp])))
        nt += sum(len(q.T) for q in grp)
        allV += [q.V for q in grp]
    for k, (V, N, T, UV, img, rough) in enumerate(fixed):
        m = g.material(f'tent_cloth{k}', tex=g.image(png_bytes(img), f'tent_cloth{k}'), rough=rough)
        prims.append(g.prim(V.astype(F32), N.astype(F32), T, m, uv=UV.astype(F32)))
        nt += len(T)
        allV.append(V)
    V, N, T, UV = B.arrays()
    prims.append(g.prim(V, N, T, g.material('tent_leaves', tex=g.image(png_bytes(LEAF), 'tent_leaves'), rough=0.95, two_sided=True), uv=UV))
    nt += len(T)
    allV.append(V)
    g.node('tent', mesh=g.mesh('tent', prims))
    g.save(os.path.join(OUT, 'tent.glb'))
    V = np.concatenate(allV)
    print(f'{time.time() - t0:5.1f}s tent {nt} triangles, size', np.round(V.max(0) - V.min(0), 2), 'low', round(float(V[:, 1].min()), 3))


# ---------------------------------------------------------------- bench
def bench():
    LX, LZ, TOP, TH = 0.50, 0.41, 0.50, 0.125             # half length, half depth, height of the top, slab thickness
    parts = []

    def add(name, f, lo, hi, h, tris, paint, texel=1.0):
        parts.append(Part(name, f, lo, hi, h, tris, paint, texel=texel))
    wood = lambda ax, seed, b='c97142', d='8a4420', l='e89e66', a=0.45: (lambda P, N: grain(P, b, d, l, ax, seed, 0.8, a))

    def slab(P):
        d = box(P, (0, TOP - TH / 2, 0), (LX, TH / 2, LZ), 0.022)
        for z in (-0.145, 0.130):
            d = smax(d, -box(P, (0, TOP + 0.006, z), (LX + 0.1, 0.012, 0.0035), 0.002), 0.006)
        d = smax(d, -box(P, (0.20, TOP + 0.004, 0.0), (0.003, 0.009, 0.130), 0.001), 0.004)
        return d + 0.0035 * noise(P * A3(3, 8, 8), 1.0, 3)

    def slab_paint(P, N):
        k = np.where(P[:, 2] < -0.145, 1, np.where(P[:, 2] < 0.130, 2, 3))
        c = grain(P + (k * 3.7)[:, None], 'd07c49', '9c5629', 'eaa870', 0, 11, 0.8, 0.40)
        seam = np.minimum(np.abs(P[:, 2] + 0.145), np.abs(P[:, 2] - 0.130))
        c = mix(c, '6b3a1a', 0.75 * step(0.010, 0.003, seam) * step(0.2, 0.6, np.abs(N[:, 1]) + np.abs(N[:, 0])))
        edge = step(0.35, 0.10, np.abs(N).max(1) - 0.62)
        c = mix(c, 'f0b47e', 0.55 * edge)
        end = step(0.8, 0.95, np.abs(N[:, 0]))
        r = np.hypot((P[:, 1] - TOP + 0.05) * 1.0, (P[:, 2] - np.round(P[:, 2] / 0.27) * 0.27))
        return mix(c, 'a9662f', 0.35 * end * (0.5 + 0.5 * np.sin(r * 190)))
    add('slab', slab, (-LX - 0.02, TOP - TH - 0.02, -LZ - 0.02), (LX + 0.02, TOP + 0.02, LZ + 0.02), 0.0125, 1500, slab_paint, 1.0)
    lx, lz, lw = LX - 0.105, LZ - 0.100, 0.074
    for i, (sx, sz) in enumerate(((-1, 1), (1, 1), (1, -1), (-1, -1))):
        def leg(P, sx=sx, sz=sz):
            d = box(P, (sx * lx, (TOP - TH) / 2, sz * lz), (lw, (TOP - TH) / 2 + 0.01, lw), 0.014)
            for q in (0.13, 0.285):
                d = smax(d, -cyl(P, (sx * lx, q, sz * (lz + lw + 0.02)), (sx * lx, q, sz * (lz + lw - 0.012)), 0.0125), 0.004)
            return d + 0.003 * noise(P * A3(9, 3, 9), 1.0, 7)

        def leg_paint(P, N, sx=sx, sz=sz, i=i):
            c = grain(P + i * 2.3, 'c06c3a', '84401e', 'e29a60', 1, 21 + i, 0.8, 0.45)
            for q in (0.13, 0.285):
                r = np.hypot(P[:, 0] - sx * lx, P[:, 1] - q)
                c = mix(c, '4d2a13', step(0.017, 0.012, r) * step(0.5, 0.8, np.abs(N[:, 2]) + 0.5 * (np.abs(P[:, 2]) < lz + lw - 0.004)))
            return mix(c, 'ecae7c', 0.45 * step(0.35, 0.10, np.abs(N).max(1) - 0.62))
        add(f'leg{i}', leg, (sx * lx - 0.10, -0.01, sz * lz - 0.10), (sx * lx + 0.10, TOP - TH + 0.03, sz * lz + 0.10), 0.0115, 420, leg_paint, 0.9)
    for i, (a, b) in enumerate((((-lx, 0.17, lz), (lx, 0.17, lz)), ((-lx, 0.17, -lz), (lx, 0.17, -lz)), ((lx, 0.20, -lz), (lx, 0.20, lz)), ((-lx, 0.20, -lz), (-lx, 0.20, lz)))):
        a, b = np.array(a), np.array(b)
        hf = np.abs(b - a) / 2 + np.array([0.0, 0.036, 0.0]) + np.where(np.abs(b - a) < 1e-6, 0.024, 0) * np.array([1, 0, 1])
        add(f'rail{i}', lambda P, c=(a + b) / 2, hf=hf: box(P, c, hf, 0.010), (a + b) / 2 - hf - 0.02, (a + b) / 2 + hf + 0.02, 0.011, 160, wood(0 if i < 2 else 2, 31 + i, 'b06c34', '7a421c', 'd69a5c'), 0.6)

    def shelf(P):
        return box(P, (0, 0.105, 0), (lx, 0.016, lz - 0.02), 0.006)
    add('shelf', shelf, (-lx - 0.02, 0.07, -lz), (lx + 0.02, 0.14, lz), 0.012, 220, wood(0, 41, '9a5c2e', '6b3a1a', 'be8248'), 0.4)
    T = TOP

    # crate with a mug and a stone, rolls of wood beside it (back right corner)
    cx, cz = 0.300, -0.225

    def crate(P):
        d = box(P, (cx, T + 0.085, cz), (0.128, 0.088, 0.115), 0.010)
        d = smax(d, -box(P, (cx, T + 0.125, cz), (0.106, 0.092, 0.093), 0.006), 0.006)
        for x in (-0.0425, 0.0425):
            d = smax(d, -box(P, (cx + x, T + 0.085, cz + 0.12), (0.002, 0.1, 0.009)), 0.003)
        return d
    add('crate', crate, (cx - 0.15, T - 0.01, cz - 0.14), (cx + 0.15, T + 0.19, cz + 0.14), 0.0090, 620, wood(0, 51, 'c07a3e', '87491f', 'e8af70'), 0.9)

    def mug(P):
        c = (cx + 0.045, 0, cz - 0.040)
        d = cyl(P, (c[0], T + 0.02, c[2]), (c[0], T + 0.315, c[2]), 0.064, 0.008)
        d = smin(d, ring(P, (c[0], T + 0.312, c[2]), (0, 1, 0), 0.062, 0.0125), 0.006)
        d = smin(d, ring(P, (c[0], T + 0.235, c[2]), (0, 1, 0), 0.064, 0.0065), 0.004)
        return smax(d, -cyl(P, (c[0], T + 0.16, c[2]), (c[0], T + 0.36, c[2]), 0.051, 0.004), 0.004)

    def steel(P, N, a='8d918f', d='55595a', l='cfd2cd', seed=3):
        c = flat(P, a)
        c = mix(c, d, 0.7 * step(0.2, -0.7, N[:, 1]))
        c = mix(c, l, 0.65 * step(0.25, 0.95, N[:, 1]))
        return c * (1 + 0.08 * fbm(P, 22.0, 2, seed))[:, None]

    def mug_paint(P, N):
        c = steel(P, N, '9a9d99', '63676a', 'dcdedA', 4)
        r = np.hypot(P[:, 0] - cx - 0.045, P[:, 2] - cz + 0.040)
        return mix(c, '2b2f33', step(0.056, 0.049, r) * step(T + 0.315, T + 0.29, P[:, 1]))
    add('mug', mug, (cx - 0.05, T + 0.01, cz - 0.14), (cx + 0.13, T + 0.34, cz + 0.05), 0.0080, 760, mug_paint, 0.9)

    def stone(P):
        d = ellipsoid(P, (cx - 0.015, T + 0.165, cz + 0.055), (0.052, 0.062, 0.044))
        return d + 0.006 * noise(P, 14.0, 5)
    add('stone', stone, (cx - 0.09, T + 0.08, cz - 0.01), (cx + 0.06, T + 0.25, cz + 0.12), 0.0085, 260, lambda P, N: steel(P, N, '8f918c', '5f625f', 'bfc0b8', 6), 0.6)
    for i, (x, z, r, hh, tx) in enumerate(((0.128, -0.265, 0.036, 0.185, -0.03), (0.080, -0.215, 0.034, 0.165, -0.05), (0.140, -0.180, 0.031, 0.200, 0.03))):
        def log_(P, x=x, z=z, r=r, hh=hh, tx=tx):
            return cyl(P, (x, T - 0.005, z), (x + tx, T + hh, z), r, 0.010) + 0.002 * noise(P * A3(30, 6, 30), 1.0, 3)

        def log_paint(P, N, i=i):
            c = grain(P + i, 'a9642f', '6f3b18', 'd08e50', 1, 61 + i, 1.1, 0.55)
            return mix(c, 'e3b074', step(0.75, 0.92, N[:, 1]))
        add(f'roll{i}', log_, (x - 0.10, T - 0.02, z - 0.06), (x + 0.10, T + hh + 0.03, z + 0.06), 0.0085, 260, log_paint, 0.7)

    # hammer lying on the top
    ha, hb = np.array([-0.250, T + 0.034, 0.120]), np.array([-0.020, T + 0.044, -0.125])
    hd = (hb - ha) / np.linalg.norm(hb - ha)
    hs_ = np.cross(hd, [0, 1, 0])

    def ham_h(P):
        return tube(P, [ha, (ha + hb) / 2, hb], [0.0320, 0.0275, 0.0250], 0.0)

    def ham_s(P):
        R = np.stack([hs_, [0, 1, 0], hd], 1)
        d = box(P, hb + hd * 0.006 + [0, 0.010, 0], (0.108, 0.043, 0.042), 0.014, R)
        q = local(P, hb + hd * 0.006 + [0, 0.010, 0], R)
        return smin(d, box(q, (0.094, 0, 0), (0.030, 0.048, 0.047), 0.013), 0.008)
    add('hammer_handle', ham_h, np.minimum(ha, hb) - 0.04, np.maximum(ha, hb) + 0.04, 0.0080, 260, wood(0, 71, '96532a', '5f3016', 'c07c44'), 0.7)
    add('hammer_head', ham_s, hb - 0.17, hb + 0.17, 0.0085, 380, lambda P, N: steel(P, N, '666b70', '363a3e', 'c2c7c8', 8), 0.8)

    # ore lumps, parchment, cloth, spanner, vise
    def ore(c, r, seed):
        c = np.asarray(c)

        def f(P):
            q = P - c.astype(F32)
            d = np.linalg.norm(q / A3(1.1, 0.72, 0.95), axis=1) - r
            for k in range(9):
                n = np.random.default_rng(seed + k).normal(size=3)
                n /= np.linalg.norm(n)
                d = smax(d, (q @ n.astype(F32)) - r * 0.74, r * 0.16)
            return d * 0.8
        return f
    for i, (c, r) in enumerate((((-0.345, T + 0.026, 0.055), 0.046), ((0.185, T + 0.030, 0.205), 0.042), ((0.225, T + 0.024, 0.170), 0.026))):
        add(f'ore{i}', ore(c, r, 5 * i + 1), np.array(c) - r * 1.4, np.array(c) + r * 1.4, 0.0075, 240, lambda P, N, i=i: steel(P, N, '4c5157', '2a2d32', '8c9296', 9 + i), 0.6)

    def parch(P):
        R = rot(0, 24, 0)
        q = local(P, (0.165, T + 0.0055, 0.200), R)
        d = box(q, (0, 0, 0), (0.145, 0.0060, 0.105), 0.003)
        return d + 0.006 * noise(q * A3(9, 0, 9), 1.0, 4) * step(0.09, 0.14, np.abs(q[:, 0]))

    def parch_paint(P, N):
        q = local(P, (0.165, T, 0.200), rot(0, 24, 0))
        c = flat(P, 'efd9a4') * (1 + 0.05 * fbm(P, 16.0, 2, 8))[:, None]
        e = np.maximum(np.abs(q[:, 0]) - 0.125, np.abs(q[:, 2]) - 0.085)
        c = mix(c, 'c79f60', 0.6 * step(-0.005, 0.02, e))
        ln = step(0.0035, 0.0015, np.abs(((q[:, 2] + 0.2) % 0.034) - 0.017)) * (np.abs(q[:, 0]) < 0.10) * (noise(q, 30.0, 3) > -0.35)
        return mix(c, 'a07b48', 0.55 * ln)
    add('parchment', parch, (-0.02, T - 0.006, 0.05), (0.35, T + 0.020, 0.35), 0.0062, 260, parch_paint, 0.9)

    def cloth(P):
        # lies on the top near the front edge and hangs over it
        x = P[:, 0] + 0.215
        w = 0.0085 * np.sin(x * 62 + 0.4)
        pts = [(T + 0.006, LZ - 0.150), (T + 0.010, LZ - 0.02), (T - 0.012, LZ + 0.014), (T - 0.13, LZ + 0.024), (T - 0.265, LZ + 0.028)]
        d = np.full(len(P), 9.0, F32)
        for (y0, z0), (y1, z1) in zip(pts[:-1], pts[1:]):
            a, b = np.array([y0, z0]), np.array([y1, z1])
            q = P[:, 1:3] - a
            q = q - np.stack([w * 0, w], 1) * step(T, T - 0.08, P[:, 1])[:, None]
            t = np.clip(q @ (b - a) / ((b - a) @ (b - a)), 0, 1)
            d = np.minimum(d, np.linalg.norm(q - t[:, None] * (b - a), axis=1))
        hem = 0.012 * np.sin(x * 90) + 0.010 * np.sin(x * 41 + 1)
        e = np.maximum(np.abs(x) - 0.066 - 0.010 * noise(P, 9.0, 4), (T - 0.235 + hem) - P[:, 1])
        return smax(d - 0.0072, e, 0.004)

    def cloth_paint(P, N):
        c = flat(P, 'f3dfb4') * (1 + 0.04 * fbm(P, 14.0, 2, 3))[:, None]
        x = P[:, 0] + 0.215
        c = mix(c, 'c9a873', 0.55 * step(0.2, 1.0, -np.sin(x * 62 + 0.4)) * step(T, T - 0.05, P[:, 1]))
        return mix(c, 'd6b680', 0.6 * step(T - 0.17, T - 0.25, P[:, 1]))
    add('cloth', cloth, (-0.32, T - 0.27, LZ - 0.17), (-0.11, T + 0.03, LZ + 0.06), 0.0062, 900, cloth_paint, 1.0)

    def spanner(P):
        x0, z0 = 0.045, LZ + 0.024
        d = tube(P, [(x0, T - 0.075, z0), (x0, T - 0.235, z0 + 0.004)], [0.0115, 0.0135], 0)
        for y, r in ((T - 0.055, 0.034), (T - 0.258, 0.027)):
            e = cyl(P, (x0, y, z0 - 0.010), (x0, y, z0 + 0.012), r, 0.005)
            e = smax(e, -cyl(P, (x0, y, z0 - 0.05), (x0, y, z0 + 0.05), r * 0.50), 0.004)
            if y > T - 0.1:
                e = smax(e, -box(P, (x0 + 0.012, y + 0.032, z0), (0.013, 0.032, 0.05)), 0.004)
            d = smin(d, e, 0.008)
        return d
    add('spanner', spanner, (0.0, T - 0.30, LZ + 0.0), (0.09, T - 0.01, LZ + 0.05), 0.0060, 620, lambda P, N: steel(P, N, '7b8081', '474b4d', 'c9ccc6', 12), 0.9)

    def vise(P):
        x0 = LX + 0.018
        d = box(P, (x0, T - 0.060, 0.045), (0.022, 0.085, 0.105), 0.010)
        d = np.minimum(d, box(P, (LX - 0.035, T + 0.008, 0.045), (0.060, 0.011, 0.100), 0.006))
        d = smin(d, box(P, (x0 + 0.045, T - 0.085, 0.045), (0.020, 0.052, 0.070), 0.010), 0.006)
        d = np.minimum(d, cyl(P, (x0, T - 0.100, 0.045), (x0 + 0.115, T - 0.100, 0.045), 0.0145, 0.004))
        r = ring(P, (x0 + 0.095, T - 0.135, 0.045), (1, 0, 0), 0.047, 0.0125)
        return np.minimum(d, r)

    def vise_paint(P, N):
        c = steel(P, N, '55585a', '2e3132', 'a8aca9', 14)
        b = np.minimum(np.hypot(P[:, 1] - T + 0.010, P[:, 2] - 0.120), np.hypot(P[:, 1] - T + 0.010, P[:, 2] + 0.030))
        return mix(c, 'd0d3ce', step(0.014, 0.010, b))
    add('vise', vise, (LX - 0.11, T - 0.21, -0.08), (LX + 0.15, T + 0.03, 0.17), 0.0078, 1100, vise_paint, 1.0)
    build(parts, hide_depth=0.005, log=lambda s: print(f'{time.time() - t0:5.1f}s bench', s))
    finish('bench', parts, 1024, reach=0.12, rough=0.78, tint=(0.46, 0.30, 0.22))


# ---------------------------------------------------------------- boulder
class Drawing:
    """The key picture's camera for a prop that stands at pos: the painting pixel of a place, and drawings in those pixels laid on the prop."""
    CAM, PITCH, F = np.array([0.6822917, 11.1113517, 12.9106226]), np.radians(38), 635 / np.tan(np.radians(11))
    X, Y, Z = np.array([1.0, 0, 0]), np.array([0, np.cos(PITCH), -np.sin(PITCH)]), np.array([0, np.sin(PITCH), np.cos(PITCH)])

    def __init__(self, pos, scale):
        self.pos, self.scale = np.array(pos, float), scale
        self.k = self.F / float((self.CAM - self.pos) @ self.Z) * scale                    # painting pixels per metre of the model

    def at(self, P):
        w = self.pos + np.asarray(P, float) * self.scale - self.CAM
        z = -(w @ self.Z)
        return 1024 + self.F * (w @ self.X) / z, 635 - self.F * (w @ self.Y) / z

    def dist(self, polys, x, y):
        """Distance to the edge of the drawn shapes in metres of the model, positive inside."""
        out = np.full(len(x), -1e9)
        for q in polys:
            q = np.asarray(q, float)
            d, odd = np.full(len(x), 1e18), np.zeros(len(x), bool)
            for (ax, ay), (bx, by) in zip(q, np.roll(q, -1, 0)):
                ex, ey = bx - ax, by - ay
                t = np.clip(((x - ax) * ex + (y - ay) * ey) / max(ex * ex + ey * ey, 1e-9), 0, 1)
                d = np.minimum(d, (x - ax - t * ex) ** 2 + (y - ay - t * ey) ** 2)
                odd ^= ((ay > y) != (by > y)) & (x < ex * (y - ay) / np.where(by == ay, 1e-9, ey) + ax)
            out = np.maximum(out, np.where(odd, 1, -1) * np.sqrt(d))
        return (out / self.k).astype(F32)


def boulder():
    """A low mossy boulder. Outline, moss and the light faces of the stone are lines traced by eye on the painting, in its pixels."""
    D = Drawing((2.2596, 0, -0.8024), 1.13)
    edge = np.array([(1234, 705), (1230.5, 690), (1229.5, 664), (1233, 652), (1240, 645), (1247, 633), (1255, 622), (1262, 615.5), (1270, 610.5), (1280, 605), (1290, 600), (1300, 596.5), (1310, 594), (1318, 593), (1330, 594), (1340, 596),
                     (1350, 599.5), (1360, 604.5), (1367, 609), (1374, 616), (1380, 624), (1386, 634), (1391, 642), (1396, 651), (1400, 661), (1403, 673), (1404.5, 685), (1402, 697), (1396, 709), (1381, 720), (1355, 727), (1325, 728), (1295, 725),
                     (1272, 719), (1255, 711), (1240, 706)], float)
    moss_ = [[(1200, 560), (1200, 636), (1238, 640), (1246, 650), (1251, 657), (1254, 658.5), (1258, 653), (1262, 645), (1266, 637), (1271, 632.5), (1277, 634), (1282, 637), (1287, 642), (1294, 643), (1300, 641), (1305, 645), (1307, 650),
              (1298, 655), (1290, 661), (1280, 669), (1272, 675), (1262, 681), (1254, 688), (1248, 698), (1245, 707), (1246, 760), (1282, 760), (1282, 730), (1284, 712), (1288, 702), (1294, 692), (1300, 684), (1303, 676), (1304, 670), (1309, 663),
              (1314, 656), (1320, 654), (1326, 657), (1334, 661), (1342, 663.5), (1347, 660), (1350, 653), (1354, 648), (1359, 649), (1363, 651), (1368, 645), (1373, 640), (1378, 641), (1386, 646), (1394, 650), (1430, 650), (1430, 560)],
             [(1350, 688), (1353, 684), (1357, 684), (1361, 688.5), (1365, 694.5), (1370, 696.5), (1377, 693), (1382, 690), (1385, 686.5), (1388, 686.5), (1391, 692), (1392, 702), (1396, 712), (1396, 770), (1340, 770), (1345, 722), (1349, 706), (1350, 690)]]
    light_ = [[(1215, 640), (1243, 643), (1254, 660), (1271, 631), (1286, 642), (1303, 646), (1296, 652), (1280, 655), (1266, 661), (1254, 667), (1244, 675), (1237, 688), (1232, 700), (1215, 700)],
              [(1305, 668), (1311, 660), (1320, 654), (1330, 659), (1342, 664), (1348, 660), (1344, 668), (1336, 676), (1328, 682), (1321, 690), (1317, 690), (1312, 683), (1308, 677)]]
    C = np.array([0.0, 0.10, 0.0])
    cx, cy = (float(v[0]) for v in D.at(C[None]))
    ang = np.linspace(-np.pi, np.pi, 361)
    rad = np.zeros(361)
    for i, t in enumerate(ang):                                                      # how far the outline lies from the middle in every direction
        u = np.array([np.cos(t), -np.sin(t)])
        for a, b in zip(edge - [cx, cy], np.roll(edge, -1, 0) - [cx, cy]):
            m = np.linalg.det(np.stack([u, a - b]))
            if abs(m) > 1e-9:
                r, w = np.linalg.solve(np.stack([u, a - b], 1), a)
                if r > 0 and -1e-9 <= w <= 1 + 1e-9:
                    rad[i] = max(rad[i], r)
    rad = np.convolve(np.r_[rad[-6:-1], rad, rad[1:6]], np.ones(5) / 5, 'same')[5:-5] / D.k
    deg = np.degrees(ang)
    rad = rad - 0.0190 * step(10, 26, deg) * step(166, 150, deg)                       # the moss lies on the stone
    cuts = [(unit3(n), o) for n, o in (((-0.50, 0.10, 0.86), 0.93), ((0.16, 0.10, 1.0), 0.93), ((0.62, 0.25, 0.70), 0.94), ((-0.10, 0.80, 0.55), 0.95), ((-0.55, 0.55, -0.6), 0.92), ((0.5, 0.5, -0.7), 0.92), ((0.0, 0.0, -1.0), 0.91))]

    def place(P):
        """Painting pixels, and the place inside the outline: width, height, depth towards the viewer, 1 at the edge."""
        x, y = D.at(P)
        u, v = (x - cx) / D.k, (cy - y) / D.k
        r = np.interp(np.arctan2(v, u), ang, rad)
        t = (np.asarray(P, float) - C) @ D.Z - 0.105 - 0.19 * step(-0.02, 0.38, u)              # it bulges towards the viewer, most on the right, where the smith's boot stands behind it
        return x, y, u / r, v / r, np.where(t > 0, t / 0.285, t / 0.21)

    def rock(P):
        x, y, a, b, t = place(P)
        q = np.stack([a, b, t], 1)
        d = (np.abs(np.hypot(a, b)) ** 2.3 + np.abs(t) ** 2.3) ** (1 / 2.3) - 1
        w = q @ np.stack([D.X, D.Y, D.Z])
        for n, o in cuts:
            d = smax(d, w @ n - o, 0.060)
        foot = smax(ellipsoid(P, (-0.055, -0.02, -0.050), (0.335, 0.375, 0.270)), (np.hypot(a, b) - 0.985) * 0.33, 0.04)      # it stands broad on the ground, behind what the painting shows
        d = smin(d * 0.33, foot.astype(F32), 0.070) + 0.0030 * noise(P, 9.0, 3) + 0.0012 * noise(P, 24.0, 4)
        d = smax(d, ((P[:, 2] - 0.216) * 0.9277 - (P[:, 0] + 0.074) * 0.3733 - 0.32 * P[:, 1]) / 1.05, 0.045)       # two pebbles lie in front of it on the ground, at its left foot
        return (d - 0.0050 * step(-0.012, 0.014, D.dist(light_, x, y)) * step(-0.1, 0.1, t)).astype(F32)           # the lit faces stand a little proud of the darker ones

    ground = lambda x, y: np.linalg.solve(np.array([[D.Y @ [0, 0, 1], 0], [0, 1]]), [(cy - y) / D.k + C @ D.Y, 0])[0]                                  # how far in front a painted pixel of the ground lies

    def moss_field(P):
        x, y, a, b, t = place(P)
        w = 0.6 * noise(P, 26.0, 15)
        front = D.dist(moss_, x + w, y + 0.8 * w) + 0.0062 * noise(P, 34.0, 16) + 0.0030 * noise(P, 62.0, 18)
        back = 0.8 * (P[:, 1] - 0.215) + 0.035 * noise(P, 7.0, 21) + 0.010 * noise(P, 24.0, 22)
        return lerp(back, front, step(-0.30, -0.02, t))

    def moss(P):
        m = moss_field(P)
        d = rock(P) - 0.0040 * step(-0.004, 0.006, m) - 0.0180 * step(-0.004, 0.058, m) + 0.0040 * noise(P, 17.0, 6) * step(0.0, 0.05, m) + 0.0014 * noise(P, 52.0, 7)
        return smax(d, -m * 0.60, 0.006)

    def rock_paint(P, N):
        x, y, a, b, t = place(P)
        c = flat(P, '867c77') * (1 + 0.08 * fbm(P, 6.0, 3, 2) + 0.05 * fbm(P, 28.0, 2, 3))[:, None]
        c = mix(c, 'b9ab9e', 0.85 * step(-0.010, 0.014, D.dist(light_, x, y)) * step(-0.1, 0.1, t))
        c = mix(c, 'd3c0aa', 0.60 * step(1262, 1236, x) * step(700, 660, y))
        c = mix(c, '7a6b58', 0.62 * step(694, 730, y + 5 * noise(P, 7.0, 5)))
        c = mix(c, 'a8946f', 0.55 * step(1300, 1236, x) * step(668, 706, y + 4 * noise(P, 9.0, 25)))                     # dust of the sand on the left foot
        c = mix(c, '6c6569', 0.70 * step(1335, 1372, x))
        return mix(c, '5c5a24', 0.60 * step(-0.016, 0.001, moss_field(P)))

    def moss_paint(P, N):
        x, y, a, b, t = place(P)
        up = 0.5 + 0.5 * N[:, 1]
        c = flat(P, '86851f')
        c = mix(c, 'bdb03a', 0.75 * step(1345, 1250, x + 0.9 * (y - 620)) * step(690, 640, y))              # light at the top on the left
        c = mix(c, '5c6a1a', 0.70 * step(1335, 1385, x))                                                 # the far side lies in the shade
        c = mix(c, '8c8b22', 0.60 * step(655, 690, y))
        c = mix(c, '3f4d12', 0.60 * step(0.50, 0.15, up))
        c = mix(c, '5d6816', 0.38 * step(0.05, 0.50, fbm(P, 26.0, 2, 19)))                                      # soft dabs
        c = mix(c, 'c9bc48', 0.30 * step(0.10, 0.55, fbm(P, 30.0, 2, 23)) * step(700, 630, y))
        return c * (1 + 0.10 * fbm(P, 58.0, 2, 10))[:, None]
    touch = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'touch_boulder.json')
    touch = json.load(open(touch)) if os.path.exists(touch) and '--plain' not in sys.argv else {}
    painted = lambda n, f: touched(f, touch[n]['at'], touch[n]['r'], touch[n].get('lines', ())) if n in touch else f
    lo, hi = A3(-0.47, -0.05, -0.36), A3(0.47, 0.58, 0.58)
    # the light chip that lies on the moss: under the painted pixel (1351, 625)
    s = C + ((1347.5 - cx) * D.X - (628 - cy) * D.Y) / D.k + np.linspace(0.8, -0.2, 1001)[:, None] * D.Z
    s = s[np.argmax(moss(s.astype(F32)) < 0)] - 0.004 * D.Z
    parts = [Part('rock', rock, lo, hi, 0.0120, 3400, painted('rock', rock_paint), texel=1.0, keep=lambda V: V[:, 1] > -0.03),
             Part('moss', moss, lo, hi, 0.0095, 7600, painted('moss', moss_paint), texel=1.0, keep=lambda V: V[:, 1] > -0.03),
             Part('chip', lambda P: ellipsoid(P, s, (0.030, 0.012, 0.022), rot(34, 0, -20)) + 0.004 * noise(P, 34.0, 41), s - 0.05, s + 0.05, 0.0055, 160, painted('chip', lambda P, N: mix(flat(P, 'bdb693'), '8f8a63', 0.6 * step(0.1, -0.5, N[:, 1]))))]
    build(parts, hide_depth=0.020, log=lambda s: print(f'{time.time() - t0:5.1f}s boulder', s))
    if '--shape' in sys.argv:
        n = [len(p.V) for p in parts]
        save_shape(os.path.join(OUT, 'boulder_shape.npz'), parts, lambda p: (np.zeros((len(p.V), 4), int), np.tile([1.0, 0, 0, 0], (len(p.V), 1))), ['root'])
    # soft plants at the foot. Their upper sides face the viewer, so that no leaf shows a dark back
    B = Bunch()
    rng = np.random.default_rng(3)
    frond = petal(na=6, m=2, dome=0.22, bend=0.22, tip=0.75, belly=0.42)
    spot = lambda x, y: np.array([(x - cx) / D.k, 0.0, ground(x, y)]) if x > 9 else np.array([x, 0.0, y])          # by painting pixel, or by place where the painting does not show it
    # fans of upright fronds: place, leaves, length, width, tone, how far they fan out (degrees), turned towards (degrees, 0 is the viewer)
    for x, y, n, s, wide, tone, fan, turn in ((1220, 705, 13, 0.215, 0.17, 0.72, 26, -8), (1213, 709, 11, 0.150, 0.20, 0.80, 38, -16), (1226, 713, 9, 0.095, 0.26, 0.66, 46, 0),
                                              (1272, 727, 11, 0.090, 0.30, 0.42, 40, 0), (1280, 729, 6, 0.055, 0.34, 0.36, 50, 10),
                                              (1321, 738, 11, 0.100, 0.30, 0.58, 40, 6), (1331, 741, 9, 0.066, 0.32, 0.44, 56, 24),
                                              (1378, 735, 8, 0.066, 0.26, 0.42, 56, 20), (1391, 729, 8, 0.060, 0.26, 0.38, 60, 30),
                                              (-0.26, -0.205, 12, 0.110, 0.24, 0.48, 70, 200), (0.06, -0.268, 11, 0.095, 0.24, 0.42, 70, 180), (0.33, -0.150, 9, 0.085, 0.24, 0.40, 70, 130)):
        c = spot(x, y)
        T_ = np.radians(turn)
        out, side = np.array([np.sin(T_), 0, np.cos(T_)]), np.array([np.cos(T_), 0, -np.sin(T_)])
        for i in range(n):
            w = np.radians(fan) * (2 * (i + 0.5) / n - 1 + 0.10 * rng.normal())
            lean = 0.06 + 0.42 * rng.random()
            d = np.sin(w) * side + np.cos(w) * np.array([0, 1.0, 0]) + lean * out
            l = s * (1 - 0.30 * abs(w) / np.radians(fan)) * (1 + 0.14 * rng.normal())
            q = c + 0.24 * s * (2 * (i + 0.5) / n - 1) * side + (0.10 * s * rng.normal() + 0.05 * s) * out - [0, 0.006, 0]
            B.leaf(frond, q, frame(d, out * 0.9 + np.array([0, 0.45, 0]) + 0.15 * rng.normal(size=3)), (l, l * wide, l * wide), np.clip(tone - 0.42 + 0.46 * frond[3] + 0.06 * rng.normal(), 0.02, 0.98),
                   soft=c - np.array([-0.12, 0.60, -0.10]), mix_n=0.70)          # the sun stands behind on the left: their light comes from above, or they would lie in their own shade
    finish('boulder', parts, 1024, reach=0.16, B=B, pal=MOSSY, rough=0.95, tint=(0.42, 0.38, 0.36), strength=0.75, n=24)


# ---------------------------------------------------------------- flower mound
def mound():
    """Mossy stones grown together, with flowers and round-leaved plants, as in the lower left of the painting."""
    rocks = [((-0.30, 0.13, 0.02), (0.30, 0.24, 0.27)), ((0.10, 0.17, -0.06), (0.34, 0.30, 0.30)), ((0.40, 0.09, 0.10), (0.24, 0.18, 0.22)), ((0.05, 0.06, 0.30), (0.20, 0.13, 0.16)), ((-0.52, 0.05, 0.16), (0.17, 0.12, 0.15))]
    rg = np.random.default_rng(5)
    cuts = []
    for _ in rocks:
        c = []
        for k in range(9):
            n = rg.normal(size=3)
            n[1] = abs(n[1]) * 0.75
            c.append(((n / np.linalg.norm(n)).astype(F32), float(rg.uniform(0.84, 0.95))))
        cuts.append(c)

    def rock(P):
        d = np.full(len(P), 9.0, F32)
        for (c, r), cs in zip(rocks, cuts):
            q = (P - A3(*c)) / A3(*r)
            e = np.linalg.norm(q, axis=1) - 1
            for n, o in cs:
                e = smax(e, q @ n - o, 0.07)
            d = np.minimum(d, e * min(r))
        return d + 0.006 * noise(P, 8.0, 3)

    def moss_field(P):
        y = np.zeros(len(P), F32) - 9
        for c, r in rocks:
            q = (P - A3(*c)) / A3(*r)
            y = np.maximum(y, np.where(np.linalg.norm(q, axis=1) < 1.35, q[:, 1], -9))
        return (y - 0.30) * 1.1 + 0.50 * noise(P, 6.0, 14) + 0.26 * noise(P, 13.0, 15)

    def moss(P):
        m = moss_field(P)
        d = rock(P) - 0.034 * step(-0.05, 0.25, m) + 0.005 * noise(P, 26.0, 6) + 0.0025 * noise(P, 55.0, 7)
        return smax(d, -m * 0.10, 0.012)

    def rock_paint(P, N):
        c = flat(P, '8b8580') * (1 + 0.13 * fbm(P, 5.0, 3, 2) + 0.07 * fbm(P, 24.0, 2, 3))[:, None]
        c = mix(c, '5f5956', 0.65 * step(0.1, -0.5, N[:, 1]))
        return mix(c, 'bdb4a8', 0.50 * step(0.30, 0.90, N[:, 1] + 0.3 * noise(P, 9.0, 5)))

    def moss_paint(P, N):
        t = 0.5 + 0.5 * N[:, 1]
        c = flat(P, '6c7a22')
        c = mix(c, '36481a', 0.90 * step(0.70, 0.30, t))
        c = mix(c, 'a9a634', 0.75 * step(0.60, 1.0, t + 0.34 * noise(P, 9.0, 8)))
        c = mix(c, 'd6cb58', 0.45 * step(0.10, 0.6, fbm(P, 34.0, 2, 9)) * step(0.6, 0.9, t))
        return c * (1 + 0.20 * fbm(P, 40.0, 2, 10))[:, None]
    lo, hi = A3(-0.76, -0.05, -0.42), A3(0.72, 0.54, 0.52)
    parts = [Part('rock', rock, lo, hi, 0.0175, 2000, rock_paint, texel=0.8, keep=lambda V: V[:, 1] > -0.03),
             Part('moss', moss, lo, hi, 0.0140, 5200, moss_paint, texel=1.0, keep=lambda V: V[:, 1] > -0.03)]
    rng = np.random.default_rng(8)
    fl = []
    for i, (c, r) in enumerate(rocks):                  # small flowers in loose groups on the moss
        for k in range((9, 12, 6, 7, 3)[i]):
            a, e = rng.uniform(0, 6.283), rng.uniform(0.35, 1.0)
            q = A3(np.cos(a) * np.sqrt(1 - e * e), e, np.sin(a) * np.sqrt(1 - e * e))
            fl.append((A3(*c) + q * A3(*r) + A3(0, 0.050, 0), q, 0.8 + 0.5 * rng.random()))

    def petals(P):
        d = np.full(len(P), 9.0, F32)
        for c, q, s in fl:
            A = frame(q + A3(0, 0.6, 0.3), (0.3, 0, 1))
            for k in range(5):
                a = k * 2 * np.pi / 5
                o = np.cos(a) * A[:, 0] + np.sin(a) * A[:, 2]
                d = np.minimum(d, ellipsoid(P, c + o * 0.020 * s, A3(0.0165, 0.0085, 0.0165) * s, A))
            d = np.minimum(d, sphere(P, c + A[:, 1] * 0.005 * s, 0.0115 * s))
        return d

    def pet_paint(P, N):
        k = np.argmin(np.stack([np.linalg.norm(P - c, axis=1) / s for c, q, s in fl]), 0)
        r = np.linalg.norm(P - np.array([f[0] for f in fl], F32)[k], axis=1) / np.array([f[2] for f in fl], F32)[k]
        kind = np.array([(i * 7 + i // 5) % 5 for i in range(len(fl))])[k]
        c = np.array([hexc(h) for h in ('f0b7b4', 'fdf3ea', 'e78fa0', 'f6cf4a', 'f7d3c8')], F32)[kind]
        return mix(c, 'eab043', step(0.0140, 0.0115, r))
    parts.append(Part('flowers', petals, lo, hi + 0.06, 0.0062, 2300, pet_paint, texel=1.0))
    build(parts, hide_depth=None, log=lambda s: print(f'{time.time() - t0:5.1f}s mound', s))
    B = Bunch()
    rl = petal(na=5, m=2, dome=0.45, bend=0.40, tip=0.10, belly=0.55)
    for c, n, s, sh in ((A3(0.02, 0.02, 0.46), 16, 0.120, 0.30), (A3(0.44, 0.02, 0.34), 13, 0.115, 0.34), (A3(-0.36, 0.02, 0.36), 14, 0.125, 0.40), (A3(0.68, 0.02, 0.08), 10, 0.105, 0.42), (A3(-0.70, 0.02, 0.06), 10, 0.105, 0.46), (A3(-0.06, 0.30, 0.16), 9, 0.080, 0.52), (A3(-0.24, 0.32, 0.12), 8, 0.075, 0.56)):
        for i in range(n):
            a, el = i * 2.39996, 0.25 + 0.60 * (i / n)
            o = np.array([np.cos(a) * np.cos(el), np.sin(el), np.sin(a) * np.cos(el)])
            l = s * (1 + 0.15 * rng.normal())
            B.leaf(rl, c + o * 0.02, frame(o, (0, 1, 0)), (l, l * 0.72, l * 0.72), sh + 0.22 * (i / n) + 0.08 * rng.normal(), mix_n=0)
    finish('flower_mound', parts, 1024, reach=0.16, B=B, pal=LEAF, rough=0.95, tint=(0.42, 0.38, 0.36), n=20)


# ---------------------------------------------------------------- fallen branches
class Spot:
    """A loose thing at its place in the painting: turns marks made on the picture into places of the model.
    A mark is (pixel x, pixel y, height above the ground in metres of the model)."""

    def __init__(self, pos, yaw, scale):
        self.pos, self.scale = np.array(pos, float), scale
        a = np.radians(yaw)
        self.R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
        self.k = Drawing.F / float((Drawing.CAM - self.pos) @ Drawing.Z) * scale              # painting pixels per metre of the model

    def at(self, x, y, h):
        d = Drawing.X * (x - 1024) / Drawing.F - Drawing.Y * (y - 635) / Drawing.F - Drawing.Z
        w = Drawing.CAM + d * (h * self.scale - Drawing.CAM[1]) / d[1]
        return (w - self.pos) @ self.R / self.scale


def bent(rows, n=3):
    """A soft curve through rows of numbers (place and radius), n steps between two of them."""
    q = np.asarray(rows, float)
    q = np.concatenate([[2 * q[0] - q[1]], q, [2 * q[-1] - q[-2]]])
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    out = [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - 3 * c + d - a) * t ** 3) for a, b, c, d in zip(q[:-3], q[1:-2], q[2:-1], q[3:])]
    return np.concatenate(out + [q[-2:-1]])


class Limb:
    """One arm of a branch: a round, slightly crooked stick along a curve. cuts: (which end, direction the sawn face looks, how much of the round end stays as a share of its radius)."""

    def __init__(self, rows, cuts=()):
        q = bent(rows)
        self.C, self.r = q[:, :3].astype(F32), q[:, 3].astype(F32)
        self.cuts = [(self.C[-1 if e else 0], unit3(n), float(self.r[-1 if e else 0]), k) for e, n, k in cuts]
        self.along = unit3(self.C[-1] - self.C[0])

    def near(self, P):
        """Distance to the plain stick."""
        best = np.full(len(P), 9.0, F32)
        for k, (a, b) in enumerate(zip(self.C[:-1], self.C[1:])):
            e = b - a
            t = np.clip((P - a) @ e / float(e @ e), 0, 1)
            best = np.minimum(best, np.linalg.norm(P - a - t[:, None] * e, axis=1) - self.r[k] - (self.r[k + 1] - self.r[k]) * t)
        return best

    def grain(self, P, fine, far, seed):
        """Streaks of bark that run along the arm: fine = how many around it, far = how short they are."""
        s, line = (P - self.C[0]) @ self.along, (self.C - self.C[0]) @ self.along
        o = P - np.stack([np.interp(s, line, self.C[:, k]) for k in range(3)], 1)
        o -= (o @ self.along)[:, None] * self.along
        o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-6)
        return fbm((o * fine + self.along * s[:, None] * far + 7.0 * self.C[-1, 0]).astype(F32), 1.0, 2, seed)

    def __call__(self, P):
        d = self.near(P)
        for c, n, r, k in self.cuts:                                                                          # a cut belongs to its end only
            d = smax(d, np.minimum((P - c) @ n - k * r, 2.6 * r - np.linalg.norm(P - c, axis=1)), 0.005)
        return d


MOSS = palette([(0.0, '4c4a14', '5f5c1a', '77721f'), (0.45, '8a842a', 'ab9f36', 'c4b342'), (0.75, 'b7a83c', 'd6c44c', 'e6d767'), (1.0, 'cfbd48', 'e8d65c', 'f6ea94')], w=64, h=64, seed=4)


def save_loose(name, parts, size, tint, reach=0.08, B=None):
    """Builds and writes a small thing that lies on the ground. It reaches a little into the ground, so the contact shade is counted from its lowest place: no dark line at the foot."""
    build(parts, size, hide_depth=0.012, log=lambda s: print(f'{time.time() - t0:5.1f}s {name}', s))
    shade(parts, union(parts), reach=reach, n=16, steps=4, ground=min(-0.012, min(float(p.V[:, 1].min()) for p in parts)))
    nt, V = save_plant(os.path.join(OUT, name + '.glb'), name, B, MOSS, parts, wood_size=size, wood_tint=tint)
    print(f'{time.time() - t0:5.1f}s {name} {nt} triangles, size', np.round(V.max(0) - V.min(0), 3), 'from', np.round(V.min(0), 3), 'to', np.round(V.max(0), 3))


def logs():
    """Three fallen branches. Middle line, height above the ground and half width of every arm are traced by eye on the painting, in its pixels."""
    wood = {}

    def arm(at, marks, *cuts):
        return Limb([(*at.at(x, y, h), r / at.k) for x, y, h, r in marks], cuts)

    def knot(at, x, y, h, r):
        return at.at(x, y, h), r / at.k
    # name: arms, knots, (how light the bark is, its sides against the top, sawn wood). log_a lies in the shade of a tree and needs lighter colours
    a = Spot((-1.7081, 0, -0.8281), 0, 1.0)
    wood['log_a'] = [arm(a, [(550, 704.4, 0.039, 7.2), (557, 703, 0.038, 7.1), (566, 700.6, 0.036, 6.1), (575, 698.4, 0.036, 5.2), (583, 696, 0.038, 4.9), (592, 692, 0.042, 4.8), (602, 687.5, 0.045, 5.2), (611, 683.4, 0.047, 5.9)], (0, (-0.48, 0.84, 0.25), 0.50), (1, (0.90, 0.10, -0.42), 0.60)),
                     arm(a, [(583, 697, 0.038, 4.5), (581.5, 701.5, 0.036, 4.8), (579, 707, 0.034, 5.5), (576, 713.6, 0.034, 6.4)], (1, (-0.74, -0.22, 0.64), 0.60)),
                     arm(a, [(577, 697.6, 0.040, 3.2), (570, 694.2, 0.050, 2.7), (565, 691.8, 0.061, 2.6), (560, 689.4, 0.074, 2.8)], (1, (-0.80, 0.30, -0.52), 0.50))], [knot(a, 567, 698.6, 0.058, 2.6)], (1.34, -0.40, 'f0b77e')
    b = Spot((1.4838, 0, 0.6947), 0, 0.95)
    wood['log_b'] = [arm(b, [(1126.6, 899.5, 0.035, 6.0), (1135, 896.9, 0.034, 5.7), (1145, 893.4, 0.038, 5.5), (1156, 889.4, 0.043, 5.2), (1168, 886.2, 0.047, 5.0), (1180, 884.5, 0.047, 4.6), (1192, 882.6, 0.046, 4.0), (1204, 879.8, 0.044, 3.8), (1216, 875.4, 0.045, 4.3), (1224, 871.8, 0.048, 5.4), (1232.6, 868.9, 0.049, 5.7)], (0, (-0.62, 0.72, 0.30), 0.40), (1, (0.93, 0.15, -0.33), 0.70)),
                     arm(b, [(1228.4, 868.8, 0.052, 4.6), (1228, 866.8, 0.064, 4.2), (1227.8, 865.8, 0.070, 4.0)], (1, (-0.05, 0.93, 0.36), 0.15)),
                     arm(b, [(1168, 884.4, 0.047, 3.8), (1175.8, 877.6, 0.058, 3.4), (1183.2, 871.8, 0.073, 3.5), (1188.1, 865.6, 0.088, 3.8), (1191.6, 859.8, 0.103, 4.4), (1194.3, 855.6, 0.112, 4.0)], (1, (0.35, 0.55, -0.75), 0.50)),
                     arm(b, [(1186, 884.4, 0.044, 3.8), (1193, 888.9, 0.038, 3.6), (1200, 891.9, 0.032, 3.8), (1207, 894.5, 0.030, 4.7), (1214, 896.4, 0.032, 5.7), (1220, 896.4, 0.030, 4.9)], (1, (0.92, 0.20, 0.10), 0.60)),
                     arm(b, [(1214, 895.6, 0.036, 4.4), (1213.8, 893.8, 0.047, 3.7), (1213.6, 892.8, 0.053, 3.5)], (1, (-0.10, 0.92, 0.35), 0.20))], [knot(b, 1206.5, 892.8, 0.040, 3.9), knot(b, 1190.8, 861.4, 0.104, 4.4)], (0.98, 0.10, 'be8a55')
    c = Spot((0.7117, 0, 1.2898), 0, 0.98)
    wood['log_c'] = [arm(c, [(999.5, 991.4, 0.032, 5.9), (1008.4, 984.8, 0.034, 5.7), (1018.6, 977.3, 0.039, 5.3), (1027.4, 969.3, 0.044, 5.1), (1035.4, 962.6, 0.047, 5.3), (1044.5, 958.2, 0.048, 5.5), (1053.4, 955.4, 0.048, 5.2), (1062, 953.2, 0.048, 5.2), (1072, 951.8, 0.047, 6.5), (1082.8, 950.4, 0.047, 7.6)], (0, (-0.80, 0.50, 0.33), 0.50), (1, (0.92, 0.05, -0.38), 0.50)),
                     arm(c, [(1034, 962.4, 0.046, 3.9), (1024, 960.0, 0.044, 3.9), (1014, 958.6, 0.042, 4.0), (1004, 957.8, 0.040, 4.4), (996, 958.1, 0.036, 4.5), (988, 960.8, 0.031, 4.1), (979, 963.4, 0.028, 4.2), (970.2, 966, 0.028, 4.5)], (1, (-0.76, 0.60, 0.25), 0.40)),
                     arm(c, [(998, 957.2, 0.038, 3.6), (991, 954.8, 0.042, 3.4), (984, 953.2, 0.046, 3.6)], (1, (-0.70, 0.67, 0.25), 0.40)),
                     arm(c, [(1053, 955, 0.050, 3.5), (1050.6, 947.8, 0.080, 3.0), (1049.1, 939, 0.125, 4.0), (1049.4, 933, 0.158, 4.0), (1050.7, 928, 0.184, 3.0)], (1, (0.10, 0.60, -0.80), 0.50))], [knot(c, 1057, 952.8, 0.054, 5.0), knot(c, 1021, 974.2, 0.050, 3.6), knot(c, 998, 956.4, 0.047, 3.7)], (1.16, 0.15, 'b98650')
    for i, (name, (limbs, knots, (light, side, sawn))) in enumerate(wood.items()):

        def f(P, limbs=limbs, knots=knots, i=i):
            d = None
            for l in limbs:
                e = l(P)
                d = e if d is None else smin(d, e, 0.010)
            for c, r in knots:
                d = smin(d, sphere(P, c, r), 0.012)
            return d + 0.0020 * noise(P, 17.0, 5 + i) + 0.0008 * noise(P, 50.0, 8 + i)

        def paint(P, N, limbs=limbs, light=light, side=side, sawn=sawn, i=i):
            k = np.stack([l.near(P) for l in limbs]).argmin(0)
            c = flat(P, '7b4629')
            for j, l in enumerate(limbs):
                m = np.flatnonzero(k == j)
                if len(m):
                    w, t = l.grain(P[m], 2.2, 6.0, 3 + i), l.grain(P[m], 6.0, 14.0, 13 + i)
                    q = mix(c[m], '4a2413', 0.70 * step(0.02, 0.45, w))
                    c[m] = mix(q, 'a05f36', 0.60 * step(0.02, 0.45, -w)) * (1 + 0.18 * t)[:, None]
            c = mix(c, 'b87d4b', 0.45 * step(0.72, 0.98, N[:, 1]))
            c = mix(c, 'a4663a' if side > 0 else '3c1e10', abs(side) * step(0.50, -0.15, N[:, 1]))
            c *= light
            for l in limbs:
                for p, n, r, h in l.cuts:
                    v = P - p
                    d = np.linalg.norm(v - (v @ n)[:, None] * n, axis=1) / (r * np.sqrt(1 - h * h))
                    on = step(0.35, 0.75, N @ n) * step(-0.0065, -0.0030, v @ n - h * r) * step(1.25, 1.05, d)
                    face = flat(P, sawn) * (1 - 0.13 * step(0.25, 0.75, np.cos(d * 13.0)) * step(0.95, 0.80, d))[:, None]        # sawn wood with soft rings
                    c = mix(c, '5a3320', 0.70 * on)                                                             # its rim of bark
                    c = mix(c, face, on * step(0.92, 0.74, d))
            return np.clip(c, 0, 1)
        q = np.concatenate([np.concatenate([l.C - l.r[:, None], l.C + l.r[:, None]]) for l in limbs])
        save_loose(name, [Part('wood', f, q.min(0) - 0.012, q.max(0) + 0.012, 0.0065, 1900, paint)], 512, (0.45, 0.30, 0.22), 0.06)


# ---------------------------------------------------------------- stones
def rim(a, b):
    """A face that is seen exactly from its side, so it draws the outline from pixel a to pixel b; the stone lies on the right of that way."""
    x, y = b[0] - a[0], a[1] - b[1]
    return -y * Drawing.X + x * Drawing.Y


class Chunk:
    """The large flat faces of a broken stone: direction, mark on the painting, colour. Directions count as seen in the painting (right, up, towards the viewer); without one the face goes through three marks.
    A mark (x, y, None, i) lies where that pixel shows face number i, so two faces meet exactly at a crease of the painting."""

    def __init__(self, spot, faces, k=0.0040):
        self.spot, self.A, self.o, self.k = spot, [], [], k
        for n, q, _ in faces:
            if n is None:
                p, u, v = [self.place(m) for m in q]
                n = np.cross(u - p, v - p)
                n = unit3(n if n[1] > 0 else -n)
            else:
                n, p = unit3(n) @ spot.R, self.place(q)
            self.A.append(n)
            self.o.append(float(n @ p))
        self.A, self.o, self.colour = np.array(self.A, F32), np.array(self.o, F32), np.array([hexc(f[2]) for f in faces], F32)

    def place(self, q):
        if q[2] is not None:
            return self.spot.at(*q)
        p, e, n = self.spot.at(q[0], q[1], 0.0), self.spot.at(q[0], q[1], 0.1), self.A[q[3]]
        return p + (e - p) * (self.o[q[3]] - n @ p) / (n @ (e - p))

    def crack(self, P, a, b, i, seed, wide=0.0016):
        """A fine crack on face i from pixel a to pixel b, thin at both ends."""
        a, b = self.place((*a, None, i)), self.place((*b, None, i))
        l = np.linalg.norm(b - a)
        u, q = (b - a) / l, P - (a + b) / 2
        d = np.abs(q @ np.cross(u, self.A[i]) + 0.0040 * noise(P, 38.0, seed) + 0.0014 * noise(P, 120.0, seed + 1))
        w = wide * step(l * 0.55, l * 0.25, np.abs(q @ u))
        return step(1.0, 0.3, d / np.maximum(w, 1e-5)) * step(0.4, 0.7, (P @ self.A.T - self.o)[:, i] / 0.01 + 1)

    def __call__(self, P, use=None, k=None):
        """Distance to the body between these faces, its edges softly worn; k: how round they are."""
        i, k = slice(None) if use is None else list(use), k or self.k
        v = (np.asarray(P, F32) @ self.A[i].T - self.o[i]) / k
        m = v.max(1)
        return (m + np.log(np.exp(np.maximum(v - m[:, None], -30)).sum(1))) * k

    def paint(self, P, N):
        """The colour of the face that a point lies on, soft over the edges."""
        w = np.exp(-np.abs(P @ self.A.T - self.o) / 0.004 + 6 * (N @ self.A.T - 1))
        return (w @ self.colour) / w.sum(1, keepdims=True)


def worn(f, P, N, e=0.006):
    """How much the surface bends: about 1 on a sharp edge, 0 on a face, below 0 in a groove."""
    a = np.cross(N, np.where(np.abs(N[:, 1:2]) < 0.8, A3(0, 1, 0)[None], A3(1, 0, 0)[None]))
    a /= np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-6)
    b = np.cross(N, a)
    return sum(f((P + s * e * t).astype(F32)) for t in (a, b) for s in (-1, 1)) / e - 4 * f(P) / e


def cushion(lobes, colours, seed):
    """Moss: a few soft lobes that melt into one pad, each with its colour."""
    def f(P):
        d = None
        for c, r in lobes:
            e = ellipsoid(P, c, r)
            d = e if d is None else smin(d, e, 0.022)
        return d + 0.0022 * noise(P, 40.0, seed) + 0.0008 * noise(P, 90.0, seed + 1)

    def paint(P, N):
        q = P[:, None] - np.array([c for c, _ in lobes], F32)[None]
        w = np.exp(-(q ** 2).sum(2) / 0.0005)
        c = (w @ np.array([hexc(h) for h in colours], F32)) / w.sum(1, keepdims=True)
        c = c * (1 + 0.10 * step(0.40, 0.95, N[:, 1]) + 0.10 * fbm(P, 60.0, 2, seed + 3))[:, None]
        c = mix(c, '8c8038', 0.65 * step(0.15, -0.50, N[:, 1]))
        return mix(c, '93862f', 0.40 * step(0.15, 0.60, fbm(P, 60.0, 2, seed + 2)))
    lo, hi = np.min([np.subtract(c, r) for c, r in lobes], 0) - 0.012, np.max([np.add(c, r) for c, r in lobes], 0) + 0.012
    return f, lo, hi, paint


def stones():
    def grey(rock, faces, high, moss, cracks, seed):
        def paint(P, N):
            c = faces.paint(P, N) * (1 + 0.10 * fbm(P, 9.0, 3, seed) + 0.06 * fbm(P, 42.0, 2, seed + 4))[:, None]
            w = worn(rock, P, N)
            c = c * (0.93 + 0.07 * step(0.35 * high, 0.75 * high, P[:, 1]))[:, None]
            c = mix(c, 'f8f6ef', 0.75 * step(0.72 * high, high, P[:, 1]) * step(0.0, 0.6, N[:, 1]))
            c = mix(c, 'efece4', 0.70 * step(0.22, 0.80, w) * step(0.30, 0.85, N[:, 1]))
            c = mix(c, '6e6058', 0.50 * step(-0.15, -0.70, w))
            for i, q in enumerate(cracks):
                c = mix(c, '63564f', 0.62 * faces.crack(P, *q, seed + 20 + 2 * i))
            if moss:
                c = mix(c, '4f4335', 0.60 * step(0.012, 0.0, moss(P)))                                    # dark where the moss lies on it
            return mix(c, '7d6a50', 0.50 * step(0.040, 0.0, P[:, 1]))
        return paint
    done = {}
    # stone_a: a small mountain with a low ledge on its left; the front is broken off along both
    a = Spot((1.6667, 0, 0.0), 20, 1.08)
    p = (1212, 755.5, 0.162)
    s = Chunk(a, [((-0.31, 0.78, 0.55), p, 'ccc3b9'), ((-0.10, 0.76, 0.64), p, 'b3abad'), ((0.20, 0.78, 0.60), (1216, 757, 0.158), 'a9a4a8'), (rim((1196.6, 766), (1212, 756.5)), (1204, 761.3, 0.135), 'ddd8cc'), (rim((1192.5, 774), (1196.6, 766)), (1194.5, 770, 0.10), 'd6cfc0'),
                  (rim((1210, 756), (1217, 757)), (1213, 756, 0.158), 'd6d2c8'), (rim((1216, 757), (1243.5, 778)), (1230, 767.5, 0.09), 'b4aaa2'), ((0.72, 0.68, 0.14), (1232, 780, None, 2), 'a3928a'), ((-0.1, 0.40, -0.92), (1212, 757, 0.135), 'b4aaa0'),
                  ((-0.30, 0.22, 0.93), (1208, 783.5, None, 1), 'c2a899'), ((0.55, 0.30, 0.78), (1226, 788, None, 2), 'b49c8e'), (rim((1244, 778), (1244, 790)), (1244, 784, 0.030), 'ae9c90'), (rim((1181, 790), (1181.8, 778)), (1181.3, 785, 0.030), 'cdbfae'), ((0, -1, 0), (1213, 790, -0.022), '7d6a50'),
                  ((-0.12, 0.98, 0.16), (1187, 780.8, None, 9), 'dfd9cd'), ((0.80, 0.55, 0.24), (1192.5, 780, None, 9), 'c0b6ae'), (rim((1182, 775.5), (1192, 773)), (1187, 774, 0.050), 'dcd6ca')])
    back = unit3((0, 0.16, -1.0))                                                                               # nobody sees the back in the picture: it ends the stone in time
    rock = lambda P: smax(smax(smin(s(P, range(0, 9), 0.0045), s(P, (14, 15, 16), 0.0060), 0.005), s(P, range(9, 14), 0.0055), 0.012), P @ back - 0.1340, 0.012) + 0.0010 * noise(P, 17.0, 3)
    f, lo, hi, paint = cushion([(a.at(x, y, h), (r, r, r)) for x, y, h, r in ((1225.3, 795.3, 0.023, 0.0265), (1230.3, 791.6, 0.029, 0.0260), (1235, 788.6, 0.034, 0.0255), (1239.3, 786, 0.036, 0.0245), (1234.5, 793.4, 0.015, 0.0250))],
                               ('d8be50', 'cdb75c', 'd6c587', 'e0d3ae', 'b5a34f'), 6)
    done['stone_a'] = [Part('rock', rock, (-0.20, -0.03, -0.15), (0.20, 0.18, 0.15), 0.0060, 640, grey(rock, s, 0.155, f, [((1199, 785.5), (1216, 788.5), 9), ((1201, 766), (1199.5, 777), 0), ((1204, 768), (1222, 776), 8)], 3)), Part('moss', f, lo, hi, 0.0050, 460, paint)]
    # stone_b: a broad block with a light face to the left, a large one towards the viewer and a dark one to the right
    b = Spot((-0.4, 0, 1.2898), 0, 1.05)
    u, v = (762, 958.5, 0.072), (786, 966, 0.081)
    t = Chunk(b, [(None, (u, v, (795, 935, 0.176)), 'e6d8bf'), (None, (v, (797, 934, 0.177), (811, 976.5, 0.056)), 'aea5a5'), ((0.45, 0.33, 0.83), (811, 976, None, 1), 'aa9a96'), ((-0.12, 0.16, 0.98), (811, 976.5, None, 1), 'a89284'), ((-0.58, 0.22, 0.785), (772, 962.0, None, 0), 'cfb3a6'),
                  (rim((756, 976), (756.5, 960)), (756.5, 967, 0.045), 'cdbfae'), (rim((760.5, 955), (787, 936)), (774, 944.6, 0.110), 'd2c8b6'), (rim((792, 933.6), (810, 933.6)), (801, 933.6, 0.176), 'cfc8bb'), (rim((812, 935), (843, 957)), (828, 946.2, 0.110), 'b0a69e'), (rim((846.3, 962), (845.5, 980)), (846, 970, 0.045), 'a4948c'),
                  ((-0.2, 0.40, -0.90), (798, 934, 0.120), 'b8aea4'), ((0, -1, 0), (800, 975, -0.024), '7d6a50')])
    rear = unit3((0, 0.05, -1.0))
    block = lambda P: smax(t(P), P @ rear - 0.0770, 0.012) + 0.0012 * noise(P, 14.0, 8)
    cracks = [((820.5, 946.5), (829, 952.5), 1), ((829, 952.5), (833, 951.5), 1), ((776, 955), (783, 949), 0), ((790, 945), (806, 958), 10)]
    B, rng, bl = Bunch(), np.random.default_rng(5), petal(na=4, m=2, width=1.0, dome=0.40, bend=0.45, tip=0.45, belly=0.55)
    for x, y, h, lean, count, size in ((804, 987.7, 0.0, (-0.10, 1.0, 0.45), 15, 0.050), (821, 986.2, 0.0, (0.30, 1.0, 0.40), 15, 0.050)):         # two bright tufts at the foot
        c, ax = b.at(x, y, h), unit3(lean)
        F = frame(ax, (0, 0, 1))
        for i in range(count):
            w, o = i * 2.4 + 0.3 * rng.normal(), 0.92 * np.sqrt((i + 0.4) / count)                                # from the middle outwards
            d = ax + o * (np.cos(w) * F[:, 0] + np.sin(w) * F[:, 2])
            l = size * (1.08 - 0.30 * o + 0.08 * rng.normal())
            B.leaf(bl, c - 0.012 * ax + 0.012 * o * (np.cos(w) * F[:, 0] + np.sin(w) * F[:, 2]), frame(d, ax - 0.4 * d), (l, l * 0.44, l * 0.44), np.clip(0.80 - 0.42 * o + 0.30 * bl[3] - 0.10 + 0.05 * rng.normal(), 0.02, 0.98), soft=c - 0.06 * ax, mix_n=0.75)
    done['stone_b'] = [Part('rock', block, (-0.25, -0.03, -0.18), (0.25, 0.21, 0.20), 0.0070, 700, grey(block, t, 0.175, None, cracks, 8))], B
    # stone_c: a smooth pebble, longer than wide: turned one way it looks flat, the other way it stands up
    turn = rot(0, 30, 0)

    def pebble(P):
        d = ellipsoid(P, (0, 0.028, 0), (0.080, 0.0445, 0.0555), turn)
        for m, o in (((0.55, 0.80, 0.25), 0.0445), ((-0.75, 0.45, 0.48), 0.0545), ((0.10, 0.55, -0.83), 0.0450)):               # water has worn it flat here and there
            d = smax(d, (P - A3(0, 0.028, 0)) @ unit3(m) - o, 0.024)
        return d + 0.0030 * noise(P, 13.0, 12)

    def pink(P, N):
        c = flat(P, 'd9bdb2') * (1 + 0.10 * fbm(P, 20.0, 3, 12))[:, None]
        c = mix(c, 'cfc4c4', 0.80 * step(0.40, 0.95, N[:, 1]))
        c = mix(c, 'a07e72', 0.30 * step(0.25, 0.65, fbm(P, 60.0, 3, 31)))
        return mix(c, '9a7a68', 0.45 * step(0.0, -0.7, N[:, 1]))
    done['stone_c'] = [Part('rock', pebble, (-0.095, -0.03, -0.08), (0.095, 0.085, 0.08), 0.005, 400, pink)]
    for name, parts in done.items():
        parts, B = parts if isinstance(parts, tuple) else (parts, None)
        save_loose(name, parts, 256 if name == 'stone_c' else 512, (0.42, 0.38, 0.36), B=B)


# ---------------------------------------------------------------- watering can, origin at the grip, spout towards +X
def can():
    """A plain grey can as painted: a thick round rim, a smooth body that widens to a light foot, a round hoop, a slim steep spout close to the body with a thick round rose."""
    top, bot = -0.1190, -0.3650
    rose, neck = np.array([0.146, top + 0.044, 0]), np.array([0.1110, top - 0.001, 0])
    n = (rose - neck) / np.linalg.norm(rose - neck)
    seen = np.radians(163)                                                      # the side that faces the camera of the key picture; the spout is to its left

    def body(P):
        d = cone(P, (0, bot + 0.030, 0), (0, top - 0.02, 0), 0.0895, 0.0745)
        d = smin(d, smax(np.hypot(P[:, 0], P[:, 2]) - 0.0955, np.abs(P[:, 1] - bot - 0.012) - 0.012, 0.010), 0.028)      # the foot
        d = smax(d, bot - P[:, 1], 0.008)
        d = smax(d, P[:, 1] - top, 0.008)
        d = smin(d, ring(P, (0, top - 0.002, 0), (0, 1, 0), 0.0667, 0.0106), 0.008)
        d = smax(d, -cyl(P, (0, bot + 0.09, 0), (0, top + 0.06, 0), 0.0565, 0.012), 0.006)
        d = smin(d, tube(P, [(0.064, top - 0.165, 0), (0.092, top - 0.078, 0), neck], [0.0240, 0.0140, 0.0130], 0.01), 0.016)
        d = smin(d, cone(P, neck, rose - n * 0.028, 0.0130, 0.0260), 0.012)
        d = smin(d, cyl(P, rose - n * 0.032, rose + n * 0.014, 0.0590, 0.0205), 0.006)                            # a thick round head
        return smax(d, 0.080 - np.linalg.norm(P - (rose + n * 0.0885).astype(F32), axis=1), 0.007)                # its face is a little hollow

    def handles(P):
        t = np.linspace(0, np.pi, 17)
        hoop = np.stack([0.0670 * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** 0.80, top - 0.006 + (0.006 - top) * np.sin(t) ** 0.72, 0 * t], 1)          # its highest point is the origin
        d = tube(P, hoop, [0.0098] * 17, 0.0)
        return np.minimum(d, tube(P, bezier(A3(-0.070, top - 0.010, 0), A3(-0.138, top - 0.012, 0), A3(-0.082, top - 0.150, 0), 11), [0.0095] * 12, 0.0))

    def paint(P, N):
        c = flat(P, '4e4d50')
        r = np.hypot(P[:, 0], P[:, 2])
        da = np.mod(np.arctan2(P[:, 0], P[:, 2]) - seen + np.pi, 2 * np.pi) - np.pi                             # 0 towards the camera of the key picture, negative on the side of the spout
        h = (P[:, 1] - bot) / (top - bot)
        wall = step(0.103, 0.097, r) * step(top + 0.004, top - 0.004, P[:, 1])
        c = mix(c, 'a8a199', 0.92 * np.exp(-((da + 1.08) / 0.42) ** 2) * wall * step(-0.10, 0.45, h))          # the light side
        c = mix(c, '7a746f', 0.85 * step(0.20, 0.62, da) * step(2.4, 1.4, da) * wall * step(0.02, 0.35, h))   # light that comes back from the side of the trousers
        c = mix(c, '3c3738', 0.6 * step(0.0, -0.7, N[:, 1]))
        c = mix(c, '2a2622', 0.55 * wall * step(top - 0.030, top - 0.012, P[:, 1]))                             # shade under the rim
        foot = step(bot + 0.040, bot + 0.018, P[:, 1]) * step(-0.5, 0.1, N[:, 1]) * step(0.075, 0.085, r)
        c = mix(c, 'd4b087', foot * (0.06 + 0.90 * np.exp(-((da + 1.05) / 0.58) ** 2)))
        rim = step(top - 0.010, top - 0.001, P[:, 1]) * step(0.052, 0.058, r) * step(0.082, 0.078, r)
        c = mix(c, 'd6d0c8', rim * (0.55 + 0.45 * np.exp(-((np.abs(da) - 1.1) / 0.6) ** 2)))
        spout = step(0.088, 0.100, P[:, 0])
        c = mix(c, '857d74', 0.75 * spout)
        c = c * (1 + 0.06 * fbm(P * A3(8, 30, 8), 1.0, 2, 5))[:, None]
        ins = step(0.0610, 0.0580, r) * step(top + 0.006, top - 0.006, P[:, 1])
        c = mix(c, '0e0c07', ins * lerp(0.70, 1.0, step(top - 0.002, top - 0.030, P[:, 1])))
        q = P - rose.astype(F32)
        v = q @ n.astype(F32)
        rr = np.linalg.norm(q - v[:, None] * n.astype(F32), axis=1)
        on = step(-0.044, -0.030, v) * spout
        c = mix(c, '8e8580', 0.90 * on)
        up = q[:, 1] / np.maximum(rr, 0.01)
        c = mix(c, 'd2c8c0', 0.85 * on * np.exp(-((rr - 0.050) / 0.010) ** 2) * step(-0.010, 0.004, v) * step(-0.9, 0.5, up))
        c = mix(c, '5a534e', 0.70 * on * np.exp(-((rr - 0.034) / 0.006) ** 2) * step(-0.004, 0.004, v))
        c = mix(c, '857d77', 0.85 * on * step(0.0300, 0.0230, rr) * step(-0.004, 0.004, v))                     # the hollow face
        face = step(0.0330, 0.0300, rr) * step(-0.010, -0.004, v) * on
        u, w = q @ np.cross(n, [0, 0, 1.0]).astype(F32), q[:, 2]
        dots = step(0.0036, 0.0022, np.hypot((u + 0.1) % 0.0135 - 0.00675, (w + 0.1) % 0.0135 - 0.00675))
        return mix(c, '4a4644', 0.60 * face * dots)
    parts = [Part('can', body, (-0.12, bot - 0.02, -0.12), (0.24, top + 0.12, 0.12), 0.0050, 3000, paint, texel=1.0),
             Part('handles', handles, (-0.17, bot, -0.03), (0.10, 0.03, 0.03), 0.0050, 1000, paint, texel=0.8)]
    build(parts, hide_depth=0.003)
    F = union(parts)
    shade(parts, F, reach=0.08, n=20, steps=5)
    nt, V = save_plant(os.path.join(OUT, 'watering_can.glb'), 'watering_can', None, None, parts, wood_size=512, wood_tint=(0.45, 0.45, 0.48), wood_rough=0.55)
    print(f'{time.time() - t0:5.1f}s watering_can', nt, 'triangles', np.round(V.max(0) - V.min(0), 2))


def spline(P, n):
    """n places on a soft line through the given ones."""
    P = np.asarray(P, float).reshape(len(P), -1)
    Q = np.concatenate([2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]])
    t = np.linspace(0, len(P) - 1, n)
    i = np.minimum(t.astype(int), len(P) - 2)
    f = (t - i)[:, None]
    a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


def blade(B, mid, wide, tone, near, na=12, m=3, dome=0.42, edge=0.10):
    """A leaf along a traced line: half widths, tone at its foot and at its tip; its face looks towards near, its left edge is lighter."""
    t = np.linspace(0, 1, na + 1)
    C, w = spline(mid, na + 1), np.maximum(spline(np.asarray(wide)[:, None], na + 1)[:, 0], 0.0002)
    T = np.gradient(C, axis=0)
    S = np.cross(T, near)
    S /= np.linalg.norm(S, axis=1, keepdims=True)
    N = np.cross(S, T)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    s = np.linspace(-1, 1, 2 * m + 1)
    V = C[:, None] + S[:, None] * (w[:, None] * s)[..., None] + N[:, None] * (w[:, None] * (dome * (1 - s ** 2) - 0.12 * np.exp(-(s / 0.22) ** 2)))[..., None]
    n = np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0))
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-12)
    n[-1] = n[-2]
    k = np.arange((na + 1) * (2 * m + 1)).reshape(na + 1, 2 * m + 1)
    a, b, c, d = k[:-1, :-1].ravel(), k[:-1, 1:].ravel(), k[1:, 1:].ravel(), k[1:, :-1].ravel()
    F = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    v = tone[0] + (tone[1] - tone[0]) * t[:, None] ** 1.3 - edge * s * (0.3 + 0.7 * t[:, None]) - 0.04 * np.exp(-(s / 0.15) ** 2)
    uv = np.stack([np.repeat(0.04 + 0.92 * t[:, None], 2 * m + 1, 1), np.clip(v, 0.02, 0.98)], 2)
    B.add(V.reshape(-1, 3), n.reshape(-1, 3), F, uv.reshape(-1, 2))


# ---------------------------------------------------------------- daisies, origin at the grip, growing along +Y
def daisies():
    """The bunch in Leina's hand, measured on the painting: two white flowers with orange hearts, one broad upright leaf, olive leaves to the sides, a red root."""
    heads = [((0.0365, 0.2075, 0.040), (0.26, 0.20, 0.94), 0.0460, 5), ((-0.060, 0.194, 0.034), (-0.40, 0.10, 0.91), 0.0375, 5)]
    turn = [(101, 172, 225, 287, 11), (69, 152, 249, 353, 305)]                 # where the petals of each flower point, in degrees

    def petals(P):
        d = np.full(len(P), 9.0, F32)
        for (c, q, r, n), ways in zip(heads, turn):
            A = frame(q, (0, 1, 0.1))
            c = np.array(c)
            for k in range(n):
                a = np.radians(ways[k])
                o = np.cos(a) * A[:, 0] + np.sin(a) * A[:, 2]
                up = A[:, 1] + 0.34 * o                                             # petals open like a cup
                up /= np.linalg.norm(up)
                o2 = np.cross(np.cross(up, o), up)
                R = np.stack([o2, up, np.cross(o2, up)], 1)
                d = smin(d, ellipsoid(P, c + o * r * 0.55 + A[:, 1] * 0.004, A3(r * 0.52, r * 0.15, r * 0.40), R), 0.003)
        return d

    def eyes(P):
        d = np.full(len(P), 9.0, F32)
        for c, q, r, n in heads:
            A = frame(q, (0, 1, 0.1))
            d = np.minimum(d, ellipsoid(P, np.array(c) + A[:, 1] * 0.0085, A3(r * 0.31, r * 0.25, r * 0.28), A))
        return d

    def stems(P):
        d = tube(P, [(-0.0100, -0.080, 0), (0.0030, -0.066, -0.007), (0.0130, -0.040, -0.013), (0.0125, -0.010, -0.010), (0.0070, 0.014, -0.002), (0.0100, 0.040, 0), (0.0085, 0.062, -0.002), (0.0030, 0.150, -0.004)], [0.0060, 0.0070, 0.0078, 0.0080, 0.0086, 0.0088, 0.0088, 0.0075])
        for c, q, r, n in heads:
            c, q = np.array(c), np.array(q) / np.linalg.norm(q)
            d = smin(d, tube(P, [(0.0080, 0.054, 0), c * [0.45, 0.62, 0.2], c - q * 0.022, c - q * 0.004], [0.0070, 0.0062, 0.0062, 0.0090], 0.01), 0.005)
        return d

    def root(P):
        d = tube(P, [(-0.0100, -0.078, 0), (-0.0132, -0.092, 0.002), (-0.0155, -0.109, 0.003), (-0.0172, -0.127, 0.002)], [0.0085, 0.0148, 0.0148, 0.0062], 0.009)
        return smin(d, tube(P, [(-0.0172, -0.125, 0.002), (-0.0186, -0.140, 0.002), (-0.0180, -0.153, 0.003)], [0.0050, 0.0034, 0.0018]), 0.004)

    def white(P, N):
        c = mix(flat(P, 'fbf7ee'), 'd9cfc0', 0.55 * step(0.2, -0.8, N[:, 1]))
        for o, q, r, n in heads:
            c = mix(c, 'e9b07a' if r > 0.04 else 'cfc3a2', 0.62 * np.exp(-(np.linalg.norm(P - np.array(o, F32), axis=1) / (r * 0.46)) ** 2))
        o = np.array(heads[0][0]) + A3(0.024, -0.007, 0)
        return mix(c, 'eeb27c', 0.72 * np.exp(-(np.linalg.norm(P - o.astype(F32), axis=1) / 0.021) ** 2))              # the warm shade on the right flower
    lo, hi = (-0.12, -0.19, -0.07), (0.14, 0.29, 0.11)
    parts = [Part('petals', petals, lo, hi, 0.0032, 2400, white, texel=1.3),
             Part('eyes', eyes, lo, hi, 0.0044, 320, lambda P, N: mix(np.where((P[:, 0] > 0)[:, None], flat(P, 'c8621f'), flat(P, '8a7c55')), 'a34c16', 0.6 * step(0.3, -0.6, N[:, 1]) * (P[:, 0] > 0)), texel=0.8),
             Part('stems', stems, lo, hi, 0.0048, 700, lambda P, N: mix(mix(flat(P, '4a4814'), '2c2c0c', 0.6 * step(0.3, -0.6, N[:, 1])), '2a0f06', 0.94 * step(0.095, 0.060, P[:, 1])), texel=0.6),
             Part('root', root, lo, hi, 0.0044, 380, lambda P, N: mix(flat(P, '82381f'), '4a1c10', np.clip(0.5 * step(0.3, -0.7, N[:, 1]) + 0.9 * step(-0.132, -0.148, P[:, 1]) + 0.5 * step(-0.090, -0.078, P[:, 1]), 0, 1)), texel=0.6)]
    build(parts, hide_depth=None)
    shade(parts, union(parts), reach=0.05, n=16, steps=4)
    olive = palette([(0.0, '1d2807', '28350a', '36440f'), (0.30, '33420a', '46540e', '5c6714'), (0.58, '56640f', '6f7a16', '8a8c1e'), (0.80, '7d8717', '9a9b20', 'b5ae2c'), (1.0, 'aca526', 'c4bc38', 'd8cf58')], seed=5)
    B = Bunch()
    near = np.array([-0.150, 0.391, 0.908])                                  # towards the viewer of the key picture
    #   middle line, half widths, tones at the foot and the tip, traced from the painting
    for mid, wide, tone in (
            ([[-0.0017, 0.192, -0.004], [0.0012, 0.2211, -0.004], [0.0067, 0.2517, -0.004], [0.0129, 0.2778, -0.004], [0.0188, 0.2972, -0.006]], [0.0095, 0.0174, 0.016, 0.0115, 0.0], (0.16, 0.62)),  # narrow top leaf
            ([[-0.0005, 0.1825, -0.012], [-0.008, 0.2061, -0.012], [-0.0181, 0.2279, -0.012], [-0.027, 0.2476, -0.012], [-0.0305, 0.2637, -0.012]], [0.0095, 0.0258, 0.0286, 0.0213, 0.0], (0.1, 0.24)),  # broad leaf behind the left flower
            ([[-0.0011, 0.1129, 0.012], [-0.0041, 0.1316, 0.02], [-0.0082, 0.1485, 0.024], [-0.0122, 0.1625, 0.02]], [0.0045, 0.0174, 0.0168, 0.0], (0.4, 0.56)),  # bright one in the middle
            ([[-0.028, 0.1089, 0.004], [-0.0476, 0.1032, 0.01], [-0.0658, 0.0893, 0.012], [-0.0789, 0.0683, 0.01]], [0.005, 0.0179, 0.0196, 0.0], (0.3, 0.52)),  # round one low on the left
            ([[0.0038, 0.096, -0.004], [-0.015, 0.1052, 0.004], [-0.0342, 0.1009, 0.002], [-0.0482, 0.0866, -0.002]], [0.0095, 0.0174, 0.014, 0.0], (0.06, 0.1)),  # its dark neighbour
            ([[0.0166, 0.1093, -0.002], [0.0368, 0.116, 0.002], [0.0631, 0.1098, 0.004], [0.085, 0.0865, 0.002], [0.0982, 0.0545, -0.002], [0.1069, 0.0071, -0.006]], [0.0067, 0.0168, 0.0252, 0.0263, 0.0202, 0.0], (0.1, 0.3)),  # large one that hangs on the right
            ([[0.0206, 0.0956, 0.012], [0.0371, 0.0848, 0.018], [0.0523, 0.0714, 0.018], [0.0675, 0.0578, 0.014]], [0.0062, 0.0157, 0.0129, 0.0], (0.3, 0.4)),  # small one low in the middle
            ([[0.0158, 0.0967, -0.01], [0.0396, 0.0819, -0.01], [0.0666, 0.0626, -0.01], [0.0885, 0.0356, -0.01]], [0.0073, 0.0179, 0.0174, 0.0], (0.02, 0.06)),  # dark one behind it
            ([[0.0039, 0.07, 0.01], [-0.001, 0.09, 0.014], [-0.0057, 0.1151, 0.016], [-0.0079, 0.1347, 0.012]], [0.0073, 0.0174, 0.0162, 0.0], (0.05, 0.16)),  # dark one at the stem
    ):
        blade(B, mid, wide, tone, near)
    nt, V = save_plant(os.path.join(OUT, 'daisies.glb'), 'daisies', B, olive, parts, wood_size=512, wood_tint=(0.6, 0.55, 0.5))
    print(f'{time.time() - t0:5.1f}s daisies', nt, 'triangles', np.round(V.max(0) - V.min(0), 2))


for k in sys.argv[2:]:
    if not k.startswith('--'):
        globals()[k]()
