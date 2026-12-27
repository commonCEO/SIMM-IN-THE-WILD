"""Eyes that sit on a finished face: a painted dome per eye and a lid shell with a `blink` shape. Nothing of the face is changed."""
import numpy as np
from clay import F32, hexc, step


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def picture(size=256, iris='2c170d', glow='7d481f', white='fdf3e2', skin=(0.9, 0.65, 0.5), lash='3a2114', gaze=0.0, wide=0.76, pupil=0.44, spark=1.0, dim=1.0):
    """Left half: the eye seen from the front (disc). Right half: lid colour above, lash colour below. spark: size of the two lights, dim: how strong they are."""
    y, x = np.mgrid[0:size, 0:size]
    x, y = (x + 0.5) / size * 2 - 1, 1 - (y + 0.5) / size * 2
    im = np.zeros((size, size * 2, 3))

    def mix(a, c, t):
        return a * (1 - t[..., None]) + np.asarray(c) * t[..., None]
    c = np.broadcast_to(np.asarray(hexc(white), float), (size, size, 3)).copy()
    c = mix(c, hexc('c9a486'), 0.55 * step(0.30, 0.95, y))
    X = x + gaze
    r = np.hypot(X, y)
    c = mix(c, hexc(iris), step(wide + 0.030, wide - 0.015, r))
    c = mix(c, hexc(glow), step(wide - 0.10, wide - 0.32, r) * step(0.25, -0.60, y))
    c = mix(c, hexc('0f0705'), step(pupil, pupil - 0.05, r))
    c = mix(c, hexc('ffffff'), dim * step(0.258, 0.214, np.hypot(X + 0.28, (y - 0.33) * 0.92) / spark))
    c = mix(c, hexc('f3cfa2'), 0.85 * dim * step(0.115, 0.075, np.hypot(X - 0.26, y + 0.33) / spark))
    im[:, :size] = c
    im[:size // 2, size:] = skin
    im[size // 2:, size:] = hexc(lash)
    return im


def seat(face, x, y, w, h, high=0.0200, sink=0.0125, front=0.45, **more):
    """A dome for the face given as a distance function: its visible edge runs w to both sides of x and h above and below y, seen from the front.
    front: 0 lies flat on the skin, 1 looks straight ahead."""
    Z = np.linspace(0.30, 0.0, 1501)

    def skin(X, Y):
        P = np.stack([np.repeat(X, len(Z)), np.repeat(Y, len(Z)), np.tile(Z, len(X))], 1).astype(F32)
        d = face(P).reshape(len(X), -1)
        i = (d < 0).argmax(1)
        z1, z0, d1, d0 = Z[i], Z[i - 1], d[np.arange(len(X)), i], d[np.arange(len(X)), i - 1]
        return z0 + (z1 - z0) * d0 / np.maximum(d0 - d1, 1e-9)
    t = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    rx, ry = x + w * np.cos(t), y + h * np.sin(t)
    A = np.stack([rx - x, ry - y, np.ones(24)], 1)
    k = np.linalg.lstsq(A, skin(rx, ry), rcond=None)[0]
    flat = unit([-k[0], -k[1], 1.0])
    n = unit(flat * (1 - front) + np.array([0, 0, 1.0]) * front)
    u = unit(np.array([0, 1.0, 0]) - n * n[1])
    r = np.cross(u, n)
    a, b, cx, cy = w * 1.28, h * 1.28, x, y
    az = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    for _ in range(14):
        c = np.array([cx, cy, k[0] * (cx - x) + k[1] * (cy - y) + k[2]])                          # on the plane through the edge
        lo, hi = np.zeros(72), np.full(72, np.radians(100))
        for _ in range(22):
            m = (lo + hi) / 2
            P = c - n * sink + np.outer(np.sin(m) * np.cos(az) * a, r) + np.outer(np.sin(m) * np.sin(az) * b, u) + np.outer(np.cos(m) * high, n)
            out = face(P.astype(F32)) > 0
            lo, hi = np.where(out, m, lo), np.where(out, hi, m)
        a *= 2 * w / np.ptp(P[:, 0])
        b *= 2 * h / np.ptp(P[:, 1])
        cx += x - (P[:, 0].max() + P[:, 0].min()) / 2
        cy += y - (P[:, 1].max() + P[:, 1].min()) / 2
    assert np.degrees(m.max()) < 92, 'the dome stands clear of the skin: sink it deeper'
    # where a closed lid, a shell a little larger than the dome, goes into the skin below the eye: its lash line runs just above
    AZ, EL = np.linspace(-84, 84, 43), np.radians(np.linspace(20, -88, 217))
    low = np.full(len(AZ), np.nan)
    for i, q in enumerate(np.radians(AZ)):
        P2 = c - n * sink + 1.07 * (np.outer(np.sin(q) * np.cos(EL) * a, r) + np.outer(np.sin(EL) * b, u) + np.outer(np.cos(q) * np.cos(EL) * high, n))
        d = face(P2.astype(F32)) > 0
        if d.any() and not d[-1]:
            low[i] = np.degrees(EL[np.flatnonzero(d)[-1]])
    ok = np.isfinite(low)
    low = np.interp(AZ, AZ[ok], low[ok])
    return dict(c=c, n=n, a=a, b=b, h=high, sink=sink, edge=P, low=(AZ, 87 - (84 - low) / 0.915), **more)


def dome(c, n, a, b, h, sink, na=18, nr=6):
    """Front half of an ellipsoid standing on the face at c. Returns V, N, T, UV (left half of the picture)."""
    n = unit(n)
    u = unit(np.array([0, 1.0, 0]) - n * n[1])
    r = np.cross(u, n)
    V, N, UV = [], [], []
    for i in range(nr + 1):
        t = np.pi / 2 * (i / nr) * 0.97
        m = 1 if i == 0 else na
        for k in range(m):
            p = 2 * np.pi * k / na
            x, y, z = np.sin(t) * np.cos(p), np.sin(t) * np.sin(p), np.cos(t)
            V.append(np.asarray(c) - n * sink + r * a * x + u * b * y + n * h * z)
            N.append(unit(r * x / a + u * y / b + n * z / h))
            UV.append([(0.5 + 0.5 * x) * 0.5, 0.5 - 0.5 * y])
    T = [[0, 1 + k, 1 + (k + 1) % na] for k in range(na)]
    for i in range(1, nr):
        o0, o1 = 1 + (i - 1) * na, 1 + i * na
        for k in range(na):
            k1 = (k + 1) % na
            T += [[o0 + k, o1 + k, o0 + k1], [o0 + k1, o1 + k, o1 + k1]]
    V, N, T = np.array(V), np.array(N), np.array(T)
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    w = (f * N[T].mean(1)).sum(1) < 0
    T[w] = T[w][:, ::-1]
    return V.astype(F32), N.astype(F32), T, np.array(UV, F32)


def lid(c, n, a, b, h, sink, open_at=52.0, shut_at=-60.0, fat=1.07, rest=None, na=12, low=None, steps=(0, 0.2, 0.4, 0.58, 0.70, 0.79, 0.90, 1.0)):
    """Upper lid as a shell round the dome; rest: size of the open lid, below 1 it hides inside the eye. Returns open V, shut V, open N, shut N, T, UV (right half of the picture)."""
    n = unit(n)
    u = unit(np.array([0, 1.0, 0]) - n * n[1])
    r = np.cross(u, n)
    # steps down the lid; the strip before the last carries the closed eye's lash line
    ns = len(steps) - 1
    V0, V1, N0, N1 = [], [], [], []
    for i in range(ns + 2):
        for k in range(na + 1):
            az = np.radians(-84 + 168 * k / na)
            q = abs(az) / np.radians(84)
            e0, e1 = open_at - (open_at - 14) * q ** 2.4, shut_at + 30 * q ** 2.0 if low is None else np.interp(np.degrees(az), *low)
            t = steps[min(i, ns)]
            s = fat if i <= ns else 0.99
            for e, dst, nn, s in ((e0, V0, N0, rest or s), (e1, V1, N1, s)):
                el = np.radians(87 + (e - 87) * t)
                p = np.array([np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el)])
                dst.append(np.asarray(c) - n * sink + (r * a * p[0] + u * b * p[1] + n * h * p[2]) * s)
                nn.append(unit(r * p[0] / a + u * p[1] / b + n * p[2] / h))
    T = []
    for i in range(ns + 1):
        for k in range(na):
            p, q = i * (na + 1) + k, (i + 1) * (na + 1) + k
            T += [[p, q, p + 1], [p + 1, q, q + 1]]
    V0, V1, N0, N1, T = np.array(V0), np.array(V1), np.array(N0), np.array(N1), np.array(T)
    f = np.cross(V0[T[:, 1]] - V0[T[:, 0]], V0[T[:, 2]] - V0[T[:, 0]])
    w = (f * N0[T].mean(1)).sum(1) < 0
    T[w] = T[w][:, ::-1]
    row = (T // (na + 1)).min(1)
    lash = (row >= ns) | (row == ns - 2)              # the edge itself and the line that shows when the eye is shut
    uv = np.where(np.repeat(lash, 3)[:, None], [0.75, 0.75], [0.75, 0.25]).astype(F32)
    return V0.astype(F32), V1.astype(F32), N0.astype(F32), N1.astype(F32), T, uv


def join(parts):
    o, out = 0, [[] for _ in parts[0]]
    ti = [i for i, x in enumerate(parts[0]) if np.asarray(x).dtype.kind == 'i'][0]
    for p in parts:
        for i, x in enumerate(p):
            out[i].append(x + o if i == ti else x)
        o += len(p[0])
    return [np.concatenate(x) for x in out]


def shell(s):
    """The dome of one eye from its spec."""
    return dome(s['c'], s['n'], s['a'], s['b'], s['h'], s['sink'], s.get('na', 18), s.get('nr', 6))


def domes(specs):
    """All domes as one mesh: V, N, T, UV."""
    return join([shell(s) for s in specs])


def put(g, specs, joint, skin, parent, name, tex, mirror_gaze=True, lids=None, around=None, bulge=0.22):
    """Adds <name>_eyes and <name>_lids to the open file g, both bound to one joint of its skin (or to a list of (joint, weight)).
    lids: None paints the lids in the skin colour of the picture; (material, place, lash) takes them from the figure's own picture:
    place(eye, direction) is the texel of the skin beside that eye (0 is up, positive to the viewer's right), lash the texel of the lash line.
    around(points): the normals of the skin next to these points. A shut lid takes most of its light from them, so that it reads as skin and not as a disc;
    bulge: the share of its own round form."""
    from clay import png_bytes
    L = [shell(s) for s in specs]
    for s, d in zip(specs, L):
        if mirror_gaze:                              # both eyes look a little inwards
            d[3][:, 0] += s.get('shift', 0.0) * np.sign(s['c'][0])
    E = join(L)
    na = 15 if lids else 12
    Q = [lid(s['c'], s['n'], s['a'], s['b'], s['h'], s['sink'], s.get('open', 52.0), rest=s.get('rest'), na=na, low=s.get('low')) for s in specs]
    if lids:
        for i, q in enumerate(Q):
            own = np.array([lids[1](i, np.radians(-84 + 168 * (k + 0.5) / na)) for k in range(na)])[np.arange(len(q[4])) // 2 % na]
            q[5][:] = np.where(q[5][:, 1:] > 0.5, lids[2], np.repeat(own, 3, axis=0))
    if around is not None:
        for q in Q:
            m = bulge * q[3] + (1 - bulge) * np.asarray(around(q[1]), F32)
            q[3][:] = m / np.linalg.norm(m, axis=1, keepdims=True)
    K = join(Q)
    ti = g.image(png_bytes(tex), name + '_eyes')
    me = g.material(name + '_eyes', tex=ti, rough=0.22)
    ml = lids[0] if lids else g.material(name + '_lids', tex=ti, rough=0.75, two_sided=True)

    def bind(n):
        jj, ww = np.zeros((n, 4), np.uint8), np.zeros((n, 4), F32)
        for k, (q, w) in enumerate(joint if isinstance(joint, list) else [(joint, 1.0)]):
            jj[:, k], ww[:, k] = q, w
        return dict(joints=jj, weights=ww)
    a = g.mesh(name + '_eyes', [g.prim(E[0], E[1], E[2], me, uv=E[3], **bind(len(E[0])))])
    b = g.mesh(name + '_lids', [g.prim(K[0], K[2], K[4], ml, uv=K[5], morphs=[(K[1] - K[0], K[3] - K[2])], **bind(len(K[0])))], targets=['blink'])
    for n, m in ((name + '_eyes', a), (name + '_lids', b)):
        g.j['nodes'].append(dict(name=n, mesh=m, skin=skin))
        g.j['nodes'][parent].setdefault('children', []).append(len(g.j['nodes']) - 1)
    return len(E[2]), len(K[4])


def add(*a, **k):
    """put(), and the number of triangles it added."""
    return sum(put(*a, **k))
