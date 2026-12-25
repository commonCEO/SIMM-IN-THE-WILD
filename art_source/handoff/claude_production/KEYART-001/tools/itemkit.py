"""Shared helpers for the small item and camp piece models: automatic bounds, flat outlines with soft edges, paints, saving."""
import os
import sys
import time
from clay import *
from foliage import *

T0 = time.time()
A3 = lambda *a: np.array(a, F32)
ITEMS = {}


def item(fn):
    ITEMS[fn.__name__] = fn
    return fn


def mix(c, d, k):
    k = np.clip(k, 0, 1)[:, None]
    return c * (1 - k) + (hexc(d) if isinstance(d, str) else np.asarray(d, F32)) * k


def flat(P, h):
    return np.repeat(hexc(h)[None].astype(F32), len(P), 0)


# ---------------------------------------------------------------- paints
def soft(base, dark=None, light=None, speck=0.0, scale=30.0, seed=1, lo=0.55, hi=0.55):
    """One colour, darker from below, lighter from above, with a little uneven hand paint."""
    b = hexc(base)
    d = hexc(dark) if dark else b * A3(0.60, 0.55, 0.55)
    l = hexc(light) if light else np.clip(b * 1.14 + 0.05, 0, 1)

    def p(P, N):
        c = np.repeat(b[None], len(P), 0)
        c = mix(c, d, lo * step(0.35, -0.9, N[:, 1]))
        c = mix(c, l, hi * step(0.15, 0.95, N[:, 1]))
        if speck:
            c = c * (1 + speck * fbm(P * scale, 1.0, 2, seed))[:, None]
        return c
    return p


def wood(axis=1, base='b5713a', dark='7d4522', light='d99a5c', seed=1, scale=1.0, amount=0.55, ends=None):
    """Painted wood with long streaks along an axis. ends=(point, direction, radius, colour) marks sawn faces."""
    s = np.full(3, 26.0 * scale)
    s[axis] = 2.6 * scale

    def p(P, N):
        n = fbm(P * s.astype(F32), 1.0, 3, seed)
        c = flat(P, base)
        c = mix(c, dark, amount * step(0.05, 0.55, n))
        c = mix(c, light, amount * step(0.05, 0.60, -n))
        c = mix(c, dark, 0.35 * step(0.2, -0.9, N[:, 1]))
        for q, d, r, h in ends or ():
            d = np.asarray(d, float) / np.linalg.norm(d)
            e = P - np.asarray(q, F32)
            t = np.linalg.norm(e - np.outer(e @ d, d), axis=1) / r
            face = step(0.75, 0.92, N @ d.astype(F32)) * (np.abs(e @ d) < r * 0.8)
            ring_ = 0.5 + 0.5 * np.cos(t * 17 + 0.8 * noise(P, 30.0, seed + 4))
            f = mix(np.repeat(hexc(h)[None], len(P), 0), hexc(h) * A3(0.80, 0.70, 0.58), 0.62 * step(0.45, 0.95, ring_))
            f = mix(f, dark, 0.8 * step(0.86, 0.99, t))
            c = c * (1 - face)[:, None] + f * face[:, None]
        return c
    return p


def rockpaint(base='8f8c88', dark='5c5a5c', light='bdb8ae', seed=2, moss=0.0):
    def p(P, N):
        c = flat(P, base) * (1 + 0.12 * fbm(P, 9.0, 3, seed) + 0.06 * fbm(P, 40.0, 2, seed + 1))[:, None]
        c = mix(c, dark, 0.65 * step(0.1, -0.7, N[:, 1]))
        c = mix(c, light, 0.60 * step(0.25, 0.95, N[:, 1] + 0.25 * noise(P, 12.0, seed + 2)))
        if moss:
            c = mix(c, '7d8f2c', moss * step(0.45, 0.85, N[:, 1] + 0.45 * noise(P, 10.0, seed + 3)))
        return c
    return p


# ---------------------------------------------------------------- flat outlines pushed out to soft plates
def prism(d2, z, half, r):
    a, b = d2 + r, np.abs(z) - half + r
    return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r


def box2(x, y, cx, cy, hx, hy, r=0.0):
    qx, qy = np.abs(x - cx) - hx + r, np.abs(y - cy) - hy + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def seg2(x, y, a, b, r):
    ax, ay, bx, by = *a, *b
    dx, dy = bx - ax, by - ay
    t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(x - ax - t * dx, y - ay - t * dy) - r


def poly2(x, y, pts):
    """Signed distance to a closed outline."""
    d = np.full(len(x), 1e9, F32)
    s = np.ones(len(x))
    n = len(pts)
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[i - 1]
        ex, ey, wx, wy = bx - ax, by - ay, x - ax, y - ay
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1)
        d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2)
        c1, c2, c3 = y >= ay, y < by, ex * wy > ey * wx
        s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(d)


def smooth(pts, n=4):
    """Closed outline through the points with rounded turns (Catmull-Rom)."""
    p, r = [np.asarray(q, float) for q in pts], []
    for i in range(len(p)):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
        for k in range(n):
            t = k / n
            r.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return r


def star2(x, y, r1, r2, n=5, turn=0.0):
    pts = []
    for i in range(2 * n):
        a, r = turn + np.pi / 2 + i * np.pi / n, r1 if i % 2 == 0 else r2
        pts.append((r * np.cos(a), r * np.sin(a)))
    return poly2(x, y, pts)


def heart2(x, y, s=1.0):
    """Heart 2 s wide and about 1.85 s high around the origin, tip down."""
    k = 0.6036 / s
    x, y = np.abs(x) * k, y * k + 0.555
    a = np.hypot(x - 0.25, y - 0.75) - np.sqrt(2) / 4
    m = 0.5 * np.maximum(x + y, 0)
    b = np.sqrt(np.minimum(x ** 2 + (y - 1) ** 2, (x - m) ** 2 + (y - m) ** 2)) * np.sign(x - y)
    return np.where(x + y > 1, a, b) / k


def planes(P, c, cuts, k):
    d = None
    for n, o in cuts:
        n = np.asarray(n, float)
        n = (n / np.linalg.norm(n)).astype(F32)
        e = (P - np.asarray(c, F32)) @ n - o
        d = e if d is None else smax(d, e, k)
    return d


def rocky(c, r, seed, n=11, k=0.02, lo=0.72, hi=0.95):
    """A stone: an ellipsoid shaved by random planes with soft edges."""
    g = np.random.default_rng(seed)
    cuts = []
    for _ in range(n):
        v = g.normal(size=3)
        cuts.append(((v / np.linalg.norm(v)).astype(F32), float(g.uniform(lo, hi))))
    c, r = np.asarray(c, F32), np.asarray(r, F32)

    def f(P):
        q = (P - c) / r
        e = np.linalg.norm(q, axis=1) - 1
        for v, o in cuts:
            e = smax(e, q @ v - o, k / float(r.min()))
        return e * float(r.min())
    return f


# ---------------------------------------------------------------- parts with automatic bounds
def S(name, f, paint, h=0.006, tris=900, size=0.6, texel=1.0, keep=None, at=(0, 0, 0), wide=None):
    """Part whose box is found by sampling the function in a cube of half width size around at."""
    s = np.asarray(wide if wide is not None else (size,) * 3, float)
    n = np.maximum((s / size * 26).astype(int), 6)
    ax = [np.linspace(-s[i], s[i], 2 * n[i] + 1) + at[i] for i in range(3)]
    G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3).astype(F32)
    cell = max(a[1] - a[0] for a in ax)
    m = f(G) < cell * 0.9
    if not m.any():
        raise RuntimeError(name + ': nothing found')
    lo, hi = G[m].min(0) - cell * 1.05 - h, G[m].max(0) + cell * 1.05 + h
    return Part(name, f, lo, hi, h, tris, paint, texel=texel, keep=keep)


def save(name, parts, out, size=256, reach=0.05, ground=0.0, tint=(0.52, 0.40, 0.34), rough=0.85, strength=0.8, leaves=None, pal=None, glow=(), hide=None, n=16):
    """glow: names of parts that shine by themselves (flames, lamps, crystals); they become a second material."""
    build(parts, hide_depth=hide, log=lambda s: None)
    shade([p for p in parts], union(parts), workers=1, reach=reach, n=n, steps=4, ground=ground)
    g = Glb('build_items.py')
    prims, V_, nt = [], [], 0
    tex = bake(parts, size, tint=tint, strength=strength)
    img = g.image(png_bytes(tex), name + '_paint')
    for k, grp in enumerate(([p for p in parts if p.name not in glow], [p for p in parts if p.name in glow])):
        if not grp:
            continue
        ex = dict(emissiveFactor=[1.0, 1.0, 1.0], emissiveTexture=dict(index=img), extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=0.55))) if k else None
        if k:
            g.j['extensionsUsed'] = ['KHR_materials_emissive_strength']
        mt = g.material(name + ('_glow' if k else '_paint'), tex=img, rough=rough, extra=ex)
        off = np.cumsum([0] + [len(p.V) for p in grp])
        prims.append(g.prim(np.concatenate([p.V for p in grp]), np.concatenate([p.N for p in grp]), np.concatenate([p.T + o for p, o in zip(grp, off)]), mt,
                            uv=np.concatenate([p.UV.reshape(-1, 2) for p in grp])))
        nt += sum(len(p.T) for p in grp)
        V_ += [p.V for p in grp]
    if leaves is not None and leaves.V:
        V, N, T, UV = leaves.arrays()
        lm = g.material(name + '_leaves', tex=g.image(png_bytes(pal if pal is not None else LEAF), name + '_palette'), rough=0.95, two_sided=True)
        prims.append(g.prim(V, N, T, lm, uv=UV))
        nt += len(T)
        V_.append(V)
    g.node(name, mesh=g.mesh(name, prims))
    g.save(os.path.join(out, name + '.glb'))
    V = np.concatenate(V_)
    print(f'{time.time() - T0:6.1f}s {name:14s} {nt:6d} triangles, size', np.round(V.max(0) - V.min(0), 2), 'low', round(float(V[:, 1].min()), 3), flush=True)


LEAF = palette([(0.0, '14300f', '1c4014', '275018'), (0.25, '2b5a18', '3a711e', '4f8626'), (0.50, '4a7f22', '66992b', '84ae33'), (0.72, '7da32e', 'a0ba38', 'bfce45'), (0.88, 'aabb3b', 'c8d04b', 'dfde62'), (1.0, 'cdd24e', 'e4e270', 'f2ec92')], w=64, h=64)


def run(argv):
    """argv: out folder, then item names (none = all). Four at a time."""
    out, names = argv[1], argv[2:] or list(ITEMS)
    os.makedirs(out, exist_ok=True)

    def one(i):
        ITEMS[names[i]](out)
        return 0
    import multiprocessing as mp
    ctx = mp.get_context('fork')
    jobs, i = [], 0
    bad = []
    while i < len(names) or jobs:
        while i < len(names) and len(jobs) < 4:
            p = ctx.Process(target=one, args=(i,))
            p.start()
            jobs.append((p, names[i]))
            i += 1
        for j in list(jobs):
            j[0].join(0.05)
            if j[0].exitcode is not None:
                jobs.remove(j)
                if j[0].exitcode:
                    bad.append(j[1])
    print('built', len(names) - len(bad), 'failed', bad)
    sys.exit(1 if bad else 0)
