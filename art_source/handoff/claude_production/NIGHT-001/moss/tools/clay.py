"""clay: soft, rounded game models built from signed distances in numpy.

Shapes are written as functions of a point cloud that return a distance. They are joined with rounded seams,
turned into a mesh with surface nets, pulled onto the exact surface, thinned and unwrapped in Blender,
shaded with baked occlusion and painted per texel from 3D position. No outside service, no random seed
that is not written down. Axes: metres, Y up, +Z towards the front, as in glTF and Godot.
"""
import json
import os
import struct
import subprocess
import tempfile
import numpy as np

F32 = np.float32
BLENDER = os.environ.get('BLENDER', '/opt/blender/blender-3.6.23-linux-x64/blender')
HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- joins
def smin(a, b, k):
    if np.ndim(k) == 0 and k <= 0:
        return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


# ---------------------------------------------------------------- shapes
def rot(rx=0.0, ry=0.0, rz=0.0):
    """Rotation matrix, degrees, applied x then y then z."""
    rx, ry, rz = np.radians([rx, ry, rz])
    cx, sx, cy, sy, cz, sz = np.cos(rx), np.sin(rx), np.cos(ry), np.sin(ry), np.cos(rz), np.sin(rz)
    X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Z @ Y @ X


def local(P, c, R=None):
    q = P - np.asarray(c, F32)
    return q if R is None else q @ np.asarray(R, F32)  # transpose of R applied from the left


def sphere(P, c, r):
    return np.linalg.norm(P - np.asarray(c, F32), axis=1) - r


def ellipsoid(P, c, r, R=None):
    q = local(P, c, R)
    r = np.asarray(r, F32)
    k0 = np.linalg.norm(q / r, axis=1)
    k1 = np.linalg.norm(q / (r * r), axis=1)
    return np.where(k0 < 1e-6, -r.min(), k0 * (k0 - 1) / np.maximum(k1, 1e-9))


def cone(P, a, b, ra, rb):
    """Round cone from a to b."""
    a = np.asarray(a, F32)
    b = np.asarray(b, F32)
    ba = b - a
    l2 = float(ba @ ba)
    rr = ra - rb
    a2 = l2 - rr * rr
    if a2 <= 1e-12:
        return sphere(P, a, ra) if ra >= rb else sphere(P, b, rb)
    il2 = 1.0 / l2
    pa = P - a
    y = pa @ ba
    z = y - l2
    x2 = ((pa * l2 - np.outer(y, ba)) ** 2).sum(1)
    y2 = y * y * l2
    z2 = z * z * l2
    k = np.sign(rr) * rr * rr * x2
    d = (np.sqrt(np.maximum(x2 * a2 * il2, 0)) + y * rr) * il2 - ra
    d = np.where(np.sign(z) * a2 * z2 > k, np.sqrt(x2 + z2) * il2 - rb, d)
    d = np.where(np.sign(y) * a2 * y2 < k, np.sqrt(x2 + y2) * il2 - ra, d)
    return d.astype(F32)


def tube(P, pts, radii, k=0.0):
    d = None
    for i in range(len(pts) - 1):
        e = cone(P, pts[i], pts[i + 1], radii[i], radii[i + 1])
        d = e if d is None else smin(d, e, k)
    return d


def box(P, c, half, r=0.0, R=None):
    q = np.abs(local(P, c, R)) - (np.asarray(half, F32) - r)
    return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r


def cyl(P, a, b, rad, r=0.0):
    """Flat-ended cylinder from a to b with rounded rims."""
    a = np.asarray(a, F32)
    b = np.asarray(b, F32)
    ax = b - a
    L = float(np.linalg.norm(ax))
    ax = ax / L
    pa = P - (a + b) / 2
    y = pa @ ax
    x = np.linalg.norm(pa - np.outer(y, ax), axis=1)
    qx = x - (rad - r)
    qy = np.abs(y) - (L / 2 - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def ring(P, c, axis, R, r, squash=1.0):
    ax = np.asarray(axis, float)
    ax = (ax / np.linalg.norm(ax)).astype(F32)
    q = P - np.asarray(c, F32)
    y = q @ ax
    x = np.linalg.norm(q - np.outer(y, ax), axis=1) - R
    return np.hypot(x, y / squash) - r


def bezier(p0, p1, p2, n=10):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2 = map(np.asarray, (p0, p1, p2))
    return (1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t ** 2 * p2


def mirror(P):
    Q = P.copy()
    Q[:, 0] = np.abs(Q[:, 0])
    return Q


# ---------------------------------------------------------------- soft noise
def _hash(i, seed):
    n = (i[:, 0] * 374761393 + i[:, 1] * 668265263 + i[:, 2] * 2147483647 + seed * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    n = n ^ (n >> 16)
    return (n & 0xFFFFFF).astype(F32) / 0xFFFFFF


def noise(P, scale=1.0, seed=0):
    """Smooth value noise in -1..1."""
    q = np.asarray(P, np.float64) * scale
    i = np.floor(q).astype(np.int64)
    f = (q - i).astype(F32)
    u = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2])
                out = out + w * _hash(i + np.array([dx, dy, dz]), seed)
    return out * 2 - 1


def fbm(P, scale=1.0, octaves=3, seed=0):
    a, s, tot = 0, 1.0, 0
    for o in range(octaves):
        a = a + s * noise(P, scale * 2 ** o, seed + o * 17)
        tot += s
        s *= 0.5
    return a / tot


# ---------------------------------------------------------------- mesh from distance
_COR = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1], [1, 0, 1], [0, 1, 1], [1, 1, 1]])
_EDG = [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]


def grad(f, P, e):
    g = np.empty_like(P)
    for a in range(3):
        d = np.zeros(3, F32)
        d[a] = e
        g[:, a] = f(P + d) - f(P - d)
    return g / (2 * e)


def normals(f, P, e):
    g = grad(f, P, e)
    return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


def settle(f, P, h, it=3):
    for _ in range(it):
        d = f(P)
        g = grad(f, P, h * 0.2)
        g2 = np.maximum((g * g).sum(1), 0.05)
        s = np.clip(d / g2, -0.6 * h, 0.6 * h)
        P = (P - g * s[:, None]).astype(F32)
    return P


def surface(f, lo, hi, h, block=16, slack=1.8):
    """Surface nets over a sparse grid. Returns verts, quads (outward winding)."""
    lo = np.asarray(lo, float)
    nb = np.maximum(1, np.ceil((np.asarray(hi, float) - lo) / h / block).astype(int))
    n = nb * block + 1
    D = np.empty(n, F32)
    bc = np.stack(np.meshgrid(*[np.arange(m) for m in nb], indexing='ij'), -1).reshape(-1, 3)
    centre = (lo + (bc + 0.5) * block * h).astype(F32)
    dc = f(centre)
    near = np.abs(dc) < block * h * 0.866 * slack
    for b, d in zip(bc[~near], dc[~near]):
        x, y, z = b * block
        D[x:x + block + 1, y:y + block + 1, z:z + block + 1] = np.sign(d) * h
    g = np.stack(np.meshgrid(*[np.arange(block + 1)] * 3, indexing='ij'), -1).reshape(-1, 3)
    act = bc[near]
    for s in range(0, len(act), 48):
        chunk = act[s:s + 48]
        P = (lo + (chunk[:, None, :] * block + g[None]) * h).reshape(-1, 3).astype(F32)
        v = f(P).reshape(len(chunk), block + 1, block + 1, block + 1)
        for b, w in zip(chunk, v):
            x, y, z = b * block
            D[x:x + block + 1, y:y + block + 1, z:z + block + 1] = w
    s = D < 0
    cnt = sum(s[c[0]:n[0] - 1 + c[0], c[1]:n[1] - 1 + c[1], c[2]:n[2] - 1 + c[2]].astype(np.int8) for c in _COR)
    cells = np.argwhere((cnt > 0) & (cnt < 8))
    idx = np.full(n - 1, -1, np.int64)
    idx[tuple(cells.T)] = np.arange(len(cells))
    val = np.stack([D[tuple((cells + c).T)] for c in _COR], 1)
    acc = np.zeros((len(cells), 3))
    num = np.zeros(len(cells))
    for a, b in _EDG:
        da, db = val[:, a], val[:, b]
        m = (da < 0) != (db < 0)
        t = np.where(m, da / np.where(m, da - db, 1), 0)
        acc += np.where(m[:, None], _COR[a] + t[:, None] * (_COR[b] - _COR[a]), 0)
        num += m
    V = (lo + (cells + acc / num[:, None]) * h).astype(F32)
    Q = []
    for ax in range(3):
        u, w = (ax + 1) % 3, (ax + 2) % 3
        sl0 = [slice(None)] * 3
        sl1 = [slice(None)] * 3
        sl0[ax] = slice(0, -1)
        sl1[ax] = slice(1, None)
        A, B = s[tuple(sl0)], s[tuple(sl1)]
        e = np.argwhere(A != B)
        ok = (e[:, u] > 0) & (e[:, w] > 0) & (e[:, u] < n[u] - 1) & (e[:, w] < n[w] - 1)
        e = e[ok]
        ins = A[tuple(e.T)]
        du = np.zeros(3, int)
        dw = np.zeros(3, int)
        du[u] = 1
        dw[w] = 1
        q = np.stack([idx[tuple((e - du - dw).T)], idx[tuple((e - dw).T)], idx[tuple(e.T)], idx[tuple((e - du).T)]], 1)
        q[~ins] = q[~ins][:, ::-1]
        Q.append(q)
    return settle(f, V, h), np.concatenate(Q)


_JOB = None


def _run(i):
    return _JOB(i)


def pmap(fn, n, workers=2):
    """fn(i) for i in range(n) over forked workers; results in order, the same as a plain loop."""
    global _JOB
    import multiprocessing as mp
    if n < 2 or workers < 2:
        return [fn(i) for i in range(n)]
    _JOB = fn
    with mp.get_context('fork').Pool(min(workers, n)) as pool:
        r = pool.map(_run, range(n), chunksize=1)
    _JOB = None
    return r


def par(f, least=30000, workers=2):
    """The same function, evaluated in four slices when the cloud is large and we are not inside a worker."""
    import multiprocessing as mp

    def g(P):
        if len(P) < least or mp.current_process().daemon:
            return f(P)
        c = np.array_split(P, workers)
        return np.concatenate(pmap(lambda i: f(c[i]), workers, workers))
    return g


class Part:
    """One closed shell: distance function, box, grid step, target triangles, paint and weights."""

    def __init__(self, name, f, lo, hi, h, tris, paint, weights=None, mat='main', texel=1.0, two_sided=False, keep=None, loose=False, group=None, care=None):
        self.name, self.f, self.lo, self.hi, self.h, self.tris = name, f, lo, hi, h, tris
        self.paint, self.weights, self.mat, self.texel, self.keep = paint, weights, mat, texel, keep
        self.group = group            # points to region numbers: regions are unwrapped apart, for locks that lie over each other
        self.care = care              # points to truth: vertices that are never thinned out
        self.loose = loose            # moves against the other parts: hides nothing of them and loses nothing to them
        self.V = self.T = self.N = self.UV = None


def border(p):
    """Vertices on an open edge (where hidden faces were taken away): they may only join their like, or a notch opens."""
    e, c = np.unique(np.sort(np.concatenate([p.T[:, [0, 1]], p.T[:, [1, 2]], p.T[:, [2, 0]]]), 1), axis=0, return_counts=True)
    b = np.zeros(len(p.V), bool)
    b[e[c == 1]] = True
    return b


def tidy(p):
    """Collapses slivers and triangles that turned over when the thinned mesh was pulled back onto the surface."""
    n = 0
    for _ in range(6):
        A = p.V[p.T]
        f = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
        a = np.linalg.norm(f, axis=1)
        e = np.linalg.norm(A - np.roll(A, -1, 1), axis=2)                 # sides 0-1, 1-2, 2-0
        bad = np.flatnonzero(((f * p.N[p.T].mean(1)).sum(1) < 0.15 * a) | (a < 0.03 * e.max(1) ** 2))
        if not len(bad):
            break
        to, busy, rim = np.arange(len(p.V)), np.zeros(len(p.V), bool), border(p)
        for t in bad[np.argsort(a[bad])]:
            k = int(np.argmin(e[t]))
            i, j = p.T[t, k], p.T[t, (k + 1) % 3]
            if rim[j] and not rim[i]:
                i, j = j, i
            if not busy[p.T[t]].any():
                to[j] = i
                busy[p.T[t]] = True
        p.T = to[p.T]
        ok = (p.T[:, 0] != p.T[:, 1]) & (p.T[:, 1] != p.T[:, 2]) & (p.T[:, 2] != p.T[:, 0])
        if p.UV is not None:
            p.UV = p.UV.reshape(-1, 3, 2)[ok].reshape(-1, 2)
        n += int((~ok).sum())
        p.T = p.T[ok]
    return n


def turned(p):
    """Used vertices whose triangles look the other way than the surface: a thin wall was pushed through."""
    A = p.V[p.T]
    f = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    n = np.zeros((len(p.V), 3))
    for k in range(3):
        np.add.at(n, p.T[:, k], f)
    used = np.unique(p.T)
    return used[(n[used] * p.N[used]).sum(1) < 0.10 * np.linalg.norm(n[used], axis=1)]


def relax(p, V, N, moved=0.0002, own=None):
    """Takes over the shape V with the normals N. Where the shape moved, the normals come from the triangles themselves, or from own = (normals, where else they hold)."""
    A = V[p.T].astype(float)
    f = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    n = np.zeros((len(V), 3))
    for k in range(3):
        np.add.at(n, p.T[:, k], f)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    w = step(moved, moved * 5, np.linalg.norm(V - p.V, axis=1))[:, None]
    if own is not None:
        n, w = own[0], np.maximum(w, np.asarray(own[1])[:, None])
    n = N * (1 - w) + n * w
    p.V, p.N = V, (n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)).astype(F32)


def mend(p, far=0.0006):
    """Vertices that did not reach the surface (they hang in a crease between two shapes) or went through a thin wall start again from their neighbours."""
    used = np.unique(p.T)
    bad = np.union1d(used[~(np.abs(p.f(p.V[used])) < far)], turned(p))
    rim = border(p)
    for v in bad:
        ring1 = np.setdiff1d(p.T[(p.T == v).any(1)], bad)
        if not len(ring1):
            continue
        A = p.V[ring1]
        m = A.mean(0)
        c = settle(p.f, np.concatenate([m[None], (A + m) / 2, (A + p.V[v]) / 2, A * 0.8 + m * 0.2]).astype(F32), p.h, 8)
        e = np.abs(p.f(c))
        n = normals(p.f, c, p.h * 0.35)
        e = np.where((n * p.N[ring1].mean(0)).sum(1) > 0.2, e, 1)
        w = np.linalg.norm(c - m, axis=1) + np.where(e < far, 0, 1)
        k = int(np.nanargmin(w))
        if e[k] < far:
            p.V[v] = c[k]
            p.N[v] = n[k]
        else:                                                     # no place for it: it joins the nearest neighbour
            c = ring1[rim[ring1]] if rim[v] and rim[ring1].any() else ring1
            j = c[np.argmin(np.linalg.norm(p.V[c] - p.V[v], axis=1))]
            p.T[p.T == v] = j
            ok = (p.T[:, 0] != p.T[:, 1]) & (p.T[:, 1] != p.T[:, 2]) & (p.T[:, 2] != p.T[:, 0])
            if p.UV is not None:
                p.UV = p.UV.reshape(-1, 3, 2)[ok].reshape(-1, 2)
            p.T = p.T[ok]
    return len(bad)


def build(parts, atlas=2048, hide_depth=0.006, uv=True, log=print, margin=0.004, max_angle=66.0, clean=False):
    """Mesh every part, drop faces buried in other parts, thin and unwrap in Blender, settle again."""
    few = len(parts) < 3
    for p, (V, Q) in zip(parts, pmap(lambda i: surface(par(parts[i].f) if few else parts[i].f, parts[i].lo, parts[i].hi, parts[i].h), len(parts), 1 if few else 2)):
        p.V, p.T = V, np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    if hide_depth is not None:
        for p in parts:
            hid = np.zeros(len(p.V), bool)
            for o in parts:
                if o is p or not hasattr(o, 'f') or getattr(o, 'loose', False) or getattr(p, 'loose', False):
                    continue
                lo = np.asarray(o.lo) - 0.01
                hi = np.asarray(o.hi) + 0.01
                m = ((p.V > lo) & (p.V < hi)).all(1) & ~hid
                if m.any():
                    i = np.flatnonzero(m)
                    hid[i[o.f(p.V[i]) < -hide_depth]] = True
            if p.keep is not None:
                hid |= ~p.keep(p.V)
            T = p.T[~hid[p.T].all(1)] if p.keep is None else p.T[~hid[p.T].any(1)]
            used = np.unique(T)
            m = np.full(len(p.V), -1, np.int64)
            m[used] = np.arange(len(used))
            p.V, p.T = p.V[used], m[T]
    with tempfile.TemporaryDirectory() as tmp:
        d = {}
        for i, p in enumerate(parts):
            d[f'V{i}'], d[f'T{i}'] = p.V, p.T.astype(np.int32)
            if p.group is not None:
                d[f'G{i}'] = np.asarray(p.group(p.V)).astype(np.int32)
            if getattr(p, 'care', None) is not None:
                d[f'K{i}'] = np.asarray(p.care(p.V)).astype(bool)
        d['target'] = np.array([p.tris for p in parts])
        d['texel'] = np.array([p.texel for p in parts], float)
        d['opt'] = np.array([1 if uv else 0, margin, max_angle])
        np.savez(os.path.join(tmp, 'in.npz'), **d)
        for job, made, threads in (('thin', 'thin.npz', ['-t', '1']), ('unwrap', 'out.npz', [])):
            r = subprocess.run([BLENDER, '-b', '--factory-startup', '-noaudio', *threads, '-P', os.path.join(HERE, 'clay_blender.py'), '--', tmp, job],
                               capture_output=True, text=True)
            if not os.path.exists(os.path.join(tmp, made)):
                raise RuntimeError(r.stdout[-3000:] + r.stderr[-3000:])
        o = np.load(os.path.join(tmp, 'out.npz'))
        for i, p in enumerate(parts):
            p.V, p.T = o[f'V{i}'].astype(F32), o[f'T{i}'].astype(np.int64)
            p.UV = o[f'UV{i}'].astype(F32) if uv else None  # per corner

    def fin(i):
        p = parts[i]
        V = settle(p.f, p.V, p.h, 2)
        return V, normals(p.f, V, p.h * 0.35).astype(F32)
    for p, (V, N) in zip(parts, pmap(fin, len(parts))):
        p.V, p.N = V, N
    if clean:
        log(f'{sum(tidy(p) for p in parts)} slivers and turned triangles collapsed')
        for turn in range(4):
            n = {p.name: mend(p) for p in parts}
            if not any(n.values()):
                break
            log('  mended vertices: ' + ', '.join(f'{k} {v}' for k, v in n.items() if v))
            for p in parts:
                if n[p.name]:
                    tidy(p)
    for p in parts:                                               # vertices that did not reach the surface mark a broken place
        e = np.zeros(len(p.V), F32)
        used = np.unique(p.T)
        e[used] = np.abs(p.f(p.V[used]))
        b = np.flatnonzero(~(e < 0.0008))
        if len(b):
            k = b[np.argmax(np.nan_to_num(e[b], nan=9))]
            log(f'  {p.name}: {len(b)} of {len(p.V)} vertices more than 0.8 mm off, worst {e[k] * 1000:.1f} mm at {np.round(p.V[k], 3).tolist()}')
        b = turned(p)
        if len(b):
            log(f'  {p.name}: {len(b)} vertices with the surface turned over, first at {np.round(p.V[b[0]], 3).tolist()}')
    if uv:
        uv_check(parts, atlas, log)
    log(f'{len(parts)} parts, {sum(len(p.T) for p in parts)} triangles')
    return parts


def uv_check(parts, size, log=print):
    """Texture islands that lie on top of each other show up as triangles that get fewer texels than their area. Returns the lost share per part."""
    UV = np.concatenate([p.UV.reshape(-1, 3, 2) for p in parts])
    n = np.cumsum([0] + [len(p.UV) // 3 if p.UV.ndim == 2 else len(p.UV) for p in parts])
    T = np.arange(len(UV) * 3).reshape(-1, 3)
    tid, _ = raster(UV, T, size)
    won = np.bincount(tid[tid >= 0], minlength=len(UV))
    a, b = UV[:, 1] - UV[:, 0], UV[:, 2] - UV[:, 0]
    area = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) * 0.5 * size * size
    big = area > 6
    lost = np.where(big, np.maximum(area - won - 2 * np.sqrt(area), 0), 0)
    out = {}
    for p, i, k in zip(parts, n[:-1], n[1:]):
        s = lost[i:k].sum() / max(area[i:k].sum(), 1)
        out[p.name] = s
        if s > 0.004:
            log(f'  {p.name}: {s * 100:.1f} percent of the texture is covered twice')
    return out


def cached(tag, parts, fn):
    """fn() builds and shades the parts; the result is kept on disk under the hash of tag, so later runs load it."""
    import hashlib, pickle
    d = os.path.join(HERE, '..', 'cache')
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, hashlib.sha256(tag.encode()).hexdigest()[:20] + '.pkl')
    if os.path.exists(p):
        for q, a in zip(parts, pickle.load(open(p, 'rb'))):
            q.__dict__.update(a)
        return False
    fn()
    pickle.dump([{k: v for k, v in q.__dict__.items() if isinstance(v, np.ndarray)} for q in parts], open(p, 'wb'))
    return True


def section(path, a, b):
    """The builder's own source between two marker lines, used as a cache tag."""
    t = open(path).read()
    return t[t.index(a):t.index(b)]


def union(parts):
    fs = [(p.f, np.asarray(p.lo) - 0.02, np.asarray(p.hi) + 0.02) for p in parts]

    def f(P):
        d = np.full(len(P), 1.0, F32)
        for g, lo, hi in fs:
            m = ((P > lo) & (P < hi)).all(1)
            if m.any():
                i = np.flatnonzero(m)
                d[i] = np.minimum(d[i], g(P[i]))
        return d
    return f


class Fine:
    """A finer mesh over a part, for shade and paint only: every triangle is cut into k x k pieces with sides of at most `edge`."""

    def __init__(self, p, edge):
        A, B, C = (np.stack([p.V[p.T], p.N[p.T]], 2), p.UV.reshape(-1, 3, 2), p.V[p.T])
        k = np.clip(np.ceil(np.linalg.norm(C - np.roll(C, 1, 1), axis=2).max(1) / edge), 1, 24).astype(int)
        V, N, U, T, o = [], [], [], [], 0
        for n in np.unique(k):
            s = np.flatnonzero(k == n)
            g = [(i, j) for i in range(n + 1) for j in range(n + 1 - i)]
            at = {q: x for x, q in enumerate(g)}
            w = np.array([[n - i - j, i, j] for i, j in g], F32) / n
            t = [[at[i, j], at[i + 1, j], at[i, j + 1]] for i, j in g if i + j < n] + [[at[i + 1, j], at[i + 1, j + 1], at[i, j + 1]] for i, j in g if i + j < n - 1]
            q = np.einsum('gc,tcab->tgab', w, A[s])
            V.append(q[:, :, 0].reshape(-1, 3))
            N.append(q[:, :, 1].reshape(-1, 3))
            U.append(np.einsum('gc,tca->tga', w, B[s]).reshape(-1, 2))
            T.append((np.array(t)[None] + o + np.arange(len(s))[:, None, None] * len(g)).reshape(-1, 3))
            o += len(s) * len(g)
        self.V, self.N, self.UV, self.T = np.concatenate(V).astype(F32), np.concatenate(N), np.concatenate(U).astype(F32), np.concatenate(T)
        self.N = (self.N / np.maximum(np.linalg.norm(self.N, axis=1, keepdims=True), 1e-9)).astype(F32)
        # points that neighbours share are computed once
        self.first, self.back = np.unique(np.round(np.concatenate([self.V * 2e4, self.N * 50], 1)).astype(np.int64), axis=0, return_index=True, return_inverse=True)[1:]
        self.back = self.back.reshape(-1)


def shade(parts, F, workers=2, fine=None, **kw):
    """Occlusion for every part, split over the cores. fine: also between the vertices, on a grid of this size in metres."""
    P = []
    for p in parts:
        p.fine = Fine(p, fine) if fine else None
        P.append((p.fine.V[p.fine.first], p.fine.N[p.fine.first]) if fine else (p.V, p.N))
    jobs = [(i, s, min(s + 3000, len(q[0]))) for i, q in enumerate(P) for s in range(0, len(q[0]), 3000)]

    def one(i):
        k, a, b = jobs[i]
        V, N = P[k][0][a:b], P[k][1][a:b]
        if fine:                                                      # points inside a flat triangle move onto the true surface first
            V = settle(parts[k].f, V, parts[k].h, 1)
            M = normals(parts[k].f, V, parts[k].h * 0.35).astype(F32)
            N = np.where(np.linalg.norm(M, axis=1, keepdims=True) > 0.5, M, N)      # where the slope of the shape is nought the mesh's own normal stays
        return occlusion(F, V, N, **kw)
    r = pmap(one, len(jobs), workers)
    for i, p in enumerate(parts):
        p.ao = np.concatenate([a for a, j in zip(r, jobs) if j[0] == i])
        if fine:
            p.ao = p.ao[p.fine.back]


def _dirs(n):
    i = np.arange(n) + 0.5
    ph = np.arccos(1 - i / n)  # upper hemisphere
    th = np.pi * (1 + 5 ** 0.5) * i
    return np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)


def occlusion(F, V, N, reach=0.12, n=20, steps=5, ground=None):
    """Soft occlusion 0..1 at vertices by short marches over the hemisphere."""
    up = np.where(np.abs(N[:, 1:2]) < 0.9, np.array([[0, 1, 0]], F32), np.array([[1, 0, 0]], F32))
    X = np.cross(up, N)
    X /= np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-6)
    Y = np.cross(N, X)
    tot = np.zeros(len(V))
    ws = 0
    for d in _dirs(n):
        w = d[2]
        D = X * d[0] + Y * d[1] + N * d[2]
        vis = np.ones(len(V))
        for k in range(1, steps + 1):
            t = reach * (k / steps) ** 1.6
            q = (V + N * 0.002 + D * t).astype(F32)
            dist = F(q)
            if ground is not None:
                dist = np.minimum(dist, q[:, 1] - ground)
            vis = np.minimum(vis, np.clip(dist / (t * 0.35) + 0.5, 0, 1))
        tot += w * vis
        ws += w
    return (tot / ws).astype(F32)


# ---------------------------------------------------------------- texture baking
def raster(uv, tris, size):
    """uv: per corner (T,3,2). Returns triangle index and barycentrics per texel (-1 when empty)."""
    tid = np.full((size, size), -1, np.int32)
    bar = np.zeros((size, size, 3), F32)
    P = uv * size - 0.5
    for i in range(len(tris)):
        a, b, c = P[i]
        x0, y0 = np.floor(P[i].min(0) - 0.01).astype(int)
        x1, y1 = np.ceil(P[i].max(0) + 0.01).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, size - 1), min(y1, size - 1)
        if x1 < x0 or y1 < y0:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-12:
            continue
        w0 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / den
        w1 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / den
        w2 = 1 - w0 - w1
        m = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)
        if m.any():
            yy, xx = Y[m], X[m]
            tid[yy, xx] = i
            bar[yy, xx] = np.stack([w0[m], w1[m], w2[m]], 1)
    return tid, bar


def slim(uv, tid, bar, size, few=4):
    """Texels beside triangles that are too thin to cover texel centres: row, column, triangle, barycentrics. Without them such a triangle would show the colour of a neighbour in the atlas."""
    n = np.bincount(tid[tid >= 0], minlength=len(uv))
    out = [[], [], [], []]
    for i in np.flatnonzero(n < few):
        P = uv[i] * size - 0.5
        lo, hi = np.floor(P.min(0) - 0.8).astype(int), np.ceil(P.max(0) + 0.8).astype(int)
        lo, hi = np.maximum(lo, 0), np.minimum(hi, size - 1)
        if (hi < lo).any():
            continue
        X, Y = [v.ravel() for v in np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))]
        Q = np.stack([X, Y], 1).astype(float)
        best, w = np.full(len(Q), np.inf), np.zeros((len(Q), 3))
        for a, b in ((0, 1), (1, 2), (2, 0)):                                       # nearest place on the rim
            d = P[b] - P[a]
            t = np.clip((Q - P[a]) @ d / max(d @ d, 1e-12), 0, 1)
            r = np.linalg.norm(P[a] + t[:, None] * d - Q, axis=1)
            m = r < best
            best[m] = r[m]
            w[m] = 0
            w[m, a], w[m, b] = 1 - t[m], t[m]
        m = (best < 1.5) & (tid[Y, X] < 0)
        for k, v in zip(out, (Y[m], X[m], np.full(m.sum(), i), w[m])):
            k.append(v)
    if not out[0]:
        return np.zeros(0, int), np.zeros(0, int), np.zeros(0, int), np.zeros((0, 3), F32)
    return tuple(np.concatenate(k) for k in out)


def dilate(img, mask, px=10):
    img = img.copy()
    mask = mask.copy()
    for _ in range(px):
        acc = np.zeros_like(img)
        n = np.zeros(mask.shape, F32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            m = np.roll(mask, (dy, dx), (0, 1))
            acc += np.roll(img, (dy, dx), (0, 1)) * m[..., None]
            n += m
        new = (~mask) & (n > 0)
        img[new] = acc[new] / n[new][:, None]
        mask |= new
    return img


def bake(parts, size, tint=(0.62, 0.45, 0.40), strength=0.85, fill=(0.5, 0.4, 0.3), layer=False):
    """Paint every texel from its 3D point, darken by the baked occlusion towards a warm tint. sRGB 0..1.
    With layer=True also the light layer: the logarithm of Part.light for every texel, stored as KEY says.
    Part.scene = (paint, occlusion): what the part has in the key picture only. The colour does not get it, the light layer gets the factor between the two."""
    img = np.zeros((size, size, 3), F32)
    key = np.full((size, size, 3), KEY[0] / KEY[1], F32)
    mask = np.zeros((size, size), bool)

    def one(i):
        p, paint, ao, st = parts[i], parts[i].paint, getattr(parts[i], 'ao', None), getattr(parts[i], 'strength', strength)
        q = getattr(p, 'fine', None)
        uv = q.UV[q.T] if q else p.UV.reshape(-1, 3, 2)
        p = q or p
        tid, bar = raster(uv, p.T, size)
        yy, xx = np.nonzero(tid >= 0)
        full = len(yy)
        y2, x2, t2, w2 = slim(uv, tid, bar, size)
        t = np.concatenate([tid[yy, xx], t2])
        w = np.concatenate([bar[yy, xx], w2.astype(F32)])[:, :, None]
        yy, xx = np.concatenate([yy, y2]), np.concatenate([xx, x2])
        tri = p.T[t]
        P = (p.V[tri] * w).sum(1)
        N = (p.N[tri] * w).sum(1)
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        c = np.clip(paint(P.astype(F32), N.astype(F32)), 0, 1)
        lit = getattr(parts[i], 'light', None)
        l = (lit(P.astype(F32), c.astype(F32)) + KEY[0]) / KEY[1] if layer and lit else None
        if ao is not None:
            ao = (ao[tri] * w[:, :, 0]).sum(1)[:, None]
            c = c * lerp(np.asarray(tint, F32)[None], 1.0, 1 - st * (1 - ao))
        if l is not None and getattr(parts[i], 'scene', None):
            own, ao = parts[i].scene
            s = np.clip(own(P.astype(F32), N.astype(F32)), 0, 1) * lerp(np.asarray(tint, F32)[None], 1.0, 1 - st * (1 - (ao[tri] * w[:, :, 0]).sum(1)[:, None]))
            l = np.clip(l + np.log(np.maximum(srgb_to_linear(s), 1e-4) / np.maximum(srgb_to_linear(c), 1e-4)) / KEY[1], 0, 1)
        return yy, xx, c.astype(F32), full, l
    done = pmap(one, len(parts))
    for yy, xx, c, n, l in done:
        img[yy[:n], xx[:n]] = c[:n]
        mask[yy[:n], xx[:n]] = True
        if l is not None:
            key[yy[:n], xx[:n]] = l[:n]
    for yy, xx, c, n, l in done:                                                    # the borders of thin triangles only where nothing else is painted
        m = ~mask[yy[n:], xx[n:]]
        img[yy[n:][m], xx[n:][m]] = c[n:][m]
        mask[yy[n:][m], xx[n:][m]] = True
        if l is not None:
            key[yy[n:][m], xx[n:][m]] = l[n:][m]
    out = dilate(img, mask)
    empty = ~mask
    out[empty & (out.sum(2) == 0)] = fill
    return (out, dilate(key, mask)) if layer else out


def stroke(P, w, line):
    """Weight 0 to 1 of a brush stroke of half width w along a line: full in the middle, thin and faint towards both ends."""
    L = np.asarray(line, F32)
    size = np.linalg.norm(L[1:] - L[:-1], axis=1)
    run, best, u = np.concatenate([[0], np.cumsum(size)]), np.full(len(P), np.inf, F32), np.zeros(len(P), F32)
    for k, (a, b) in enumerate(zip(L[:-1], L[1:])):
        t = np.clip((P - a) @ (b - a) / max(float((b - a) @ (b - a)), 1e-12), 0, 1)
        d = ((P - a - t[:, None] * (b - a)) ** 2).sum(1)
        m = d < best
        best[m], u[m] = d[m], (run[k] + t[m] * size[k]) / max(run[-1], 1e-9)
    a = np.ones(len(P), F32) if run[-1] < 2.2 * w else step(-0.10, 0.35, u) * step(1.10, 0.65, u)
    return np.exp(-best / (w * (0.55 + 0.45 * a)) ** 2) * (0.15 + 0.85 * a)


KEY = (1.7, 3.1)                                                                    # how the logarithm of a light factor is stored in a picture: (k + 1.7) / 3.1


def touches(spots, r, lines=(), grain=1.0):
    """Broad touches of light as the logarithm of a factor (linear light): spots = rows of place and logarithm, lines = brush strokes (half width, places, logarithm), see touch.py.
    grain = how much a stroke follows the light and dark lines of the paint under it: 1 for hair, 0 for cloth and skin."""
    S = np.asarray(spots, F32)

    def f(P, c):
        k = np.zeros((len(P), 3), F32)
        for s in S:
            d = ((P - s[:3]) ** 2).sum(1)
            m = d < (3.4 * r) ** 2
            k[m] += np.exp(-d[m] / (2 * r * r))[:, None] * s[3:]
        m = np.maximum(np.abs(k).max(1, keepdims=True), 1e-6)
        k *= np.where(m > 0.7, 0.7 + 0.4 * np.tanh((m - 0.7) / 0.4), m) / m                                       # a soft limit of 1.1 for all three channels together: a hard one per channel leaves patches with coloured rims
        for w, line, tone in lines:
            L = np.asarray(line, F32)
            m = np.flatnonzero(((P > L.min(0) - 2.6 * w) & (P < L.max(0) + 2.6 * w)).all(1))
            if not len(m):
                continue
            g, lum = stroke(P[m], w, L), c[m].mean(1)
            own = lum / max(float((g * lum).sum() / max(float(g.sum()), 1e-6)), 1e-3) - 1                          # the hair under the brush: dark strokes sink into its dark lines, light ones lie on its light lines
            k[m] += (g * np.clip(1 + 2.4 * grain * np.sign(np.sum(tone)) * own, 0.4, 1.7))[:, None] * np.asarray(tone, F32)
        return np.clip(k, -1.7, 1.4)
    return f


def touched(paint, spots, r, lines=()):
    """A paint with the touches in it. For things that never turn, such as the boulder; people get them as a layer of their own (Part.light), so that their texture stays free of any light."""
    k = touches(spots, r, lines)

    def f(P, N):
        c = np.asarray(paint(P, N), F32)
        return linear_to_srgb(srgb_to_linear(np.clip(c, 0, 1)) * np.exp(k(P, c))).astype(F32)
    return f


def save_shape(path, parts, weights, bones):
    """The mesh as arrays for touch.py: rest pose, triangles, the part of every vertex, joints and weights."""
    off = np.cumsum([0] + [len(p.V) for p in parts])
    w = [weights(p) for p in parts]
    np.savez(path, V=np.concatenate([p.V for p in parts]), T=np.concatenate([p.T + o for p, o in zip(parts, off)]), part=np.concatenate([np.full(len(p.V), i) for i, p in enumerate(parts)]),
             names=np.array([p.name for p in parts]), J=np.concatenate([a for a, _ in w]), W=np.concatenate([b for _, b in w]), bones=np.array(bones))


# ---------------------------------------------------------------- glTF
def srgb_to_linear(c):
    c = np.asarray(c, float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def linear_to_srgb(c):
    c = np.clip(np.asarray(c, float), 0, None)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], F32)


class Glb:
    def __init__(self, generator='clay.py'):
        self.j = dict(asset=dict(version='2.0', generator=generator), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[],
                      materials=[], accessors=[], bufferViews=[], buffers=[{}])
        self.b = bytearray()

    def view(self, raw, target=None):
        while len(self.b) % 4:
            self.b.append(0)
        v = dict(buffer=0, byteOffset=len(self.b), byteLength=len(raw))
        if target:
            v['target'] = target
        self.b += raw
        self.j['bufferViews'].append(v)
        return len(self.j['bufferViews']) - 1

    def acc(self, a, typ, comp, target=None, norm=False, bounds=False):
        a = np.ascontiguousarray(a)
        d = dict(bufferView=self.view(a.tobytes(), target), componentType=comp, count=len(a), type=typ)
        if norm:
            d['normalized'] = True
        if bounds:
            d['min'] = [float(x) for x in a.reshape(len(a), -1).min(0)]
            d['max'] = [float(x) for x in a.reshape(len(a), -1).max(0)]
        self.j['accessors'].append(d)
        return len(self.j['accessors']) - 1

    def image(self, path_or_bytes, name, mime='image/png'):
        raw = path_or_bytes if isinstance(path_or_bytes, bytes) else open(path_or_bytes, 'rb').read()
        self.j.setdefault('images', []).append(dict(name=name, mimeType=mime, bufferView=self.view(raw)))
        self.j.setdefault('samplers', [dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)])
        self.j.setdefault('textures', []).append(dict(sampler=0, source=len(self.j['images']) - 1))
        return len(self.j['textures']) - 1

    def material(self, name, color=(1, 1, 1), tex=None, rough=0.9, metal=0.0, two_sided=False, extra=None, normal=None):
        m = dict(name=name, pbrMetallicRoughness=dict(baseColorFactor=[float(x) for x in srgb_to_linear(color)] + [1.0], metallicFactor=metal, roughnessFactor=rough))
        if tex is not None:
            m['pbrMetallicRoughness']['baseColorTexture'] = dict(index=tex)
        if normal is not None:
            m['normalTexture'] = dict(index=normal)
        if two_sided:
            m['doubleSided'] = True
        if extra:
            m.update(extra)
        self.j['materials'].append(m)
        return len(self.j['materials']) - 1

    def prim(self, V, N, T, mat, uv=None, col=None, joints=None, weights=None, morphs=None):
        """uv per corner is welded here; other attributes are per vertex."""
        T = np.asarray(T)
        if uv is not None and len(uv) == T.size:
            key = np.concatenate([T.reshape(-1, 1).astype(np.int64), np.round(uv * 65536).astype(np.int64)], 1)
            _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
            src = T.reshape(-1)[first]
            inv = inv.reshape(-1)
            V, N, uv = V[src], N[src], uv[first]
            col = None if col is None else col[src]
            joints = None if joints is None else joints[src]
            weights = None if weights is None else weights[src]
            morphs = None if morphs is None else [tuple(x[src] for x in m) if isinstance(m, tuple) else m[src] for m in morphs]
            T = inv.reshape(-1, 3)
        at = dict(POSITION=self.acc(V.astype(F32), 'VEC3', 5126, 34962, bounds=True), NORMAL=self.acc(N.astype(F32), 'VEC3', 5126, 34962))
        if uv is not None:
            at['TEXCOORD_0'] = self.acc(uv.astype(F32), 'VEC2', 5126, 34962)
        if col is not None:
            c = np.clip(srgb_to_linear(col) * 65535 + 0.5, 0, 65535).astype(np.uint16)
            c = np.concatenate([c, np.full((len(c), 1), 65535, np.uint16)], 1)
            at['COLOR_0'] = self.acc(c, 'VEC4', 5123, 34962, norm=True)
        if joints is not None:
            at['JOINTS_0'] = self.acc(joints.astype(np.uint8), 'VEC4', 5121, 34962)
            at['WEIGHTS_0'] = self.acc(weights.astype(F32), 'VEC4', 5126, 34962)
        idx = T.reshape(-1).astype(np.uint32 if len(V) > 65535 else np.uint16)
        p = dict(attributes=at, indices=self.acc(idx, 'SCALAR', 5125 if idx.dtype == np.uint32 else 5123, 34963), material=mat)
        if morphs:
            p['targets'] = []
            for m in morphs:                         # an array moves points; a pair (points, normals) turns the surface as well
                m = m if isinstance(m, tuple) else (m,)
                d = dict(POSITION=self.acc(m[0].astype(F32), 'VEC3', 5126, 34962, bounds=True))
                if len(m) > 1:
                    d['NORMAL'] = self.acc(m[1].astype(F32), 'VEC3', 5126, 34962)
                p['targets'].append(d)
        return p

    def mesh(self, name, prims, targets=None):
        m = dict(name=name, primitives=prims)
        if targets:
            m['weights'] = [0.0] * len(targets)
            m['extras'] = dict(targetNames=list(targets))
        self.j['meshes'].append(m)
        return len(self.j['meshes']) - 1

    def node(self, name, parent=None, **kw):
        self.j['nodes'].append(dict(name=name, **kw))
        i = len(self.j['nodes']) - 1
        if parent is None:
            self.j['scenes'][0]['nodes'].append(i)
        else:
            self.j['nodes'][parent].setdefault('children', []).append(i)
        return i

    def save(self, path):
        while len(self.b) % 4:
            self.b.append(0)
        self.j['buffers'][0]['byteLength'] = len(self.b)
        for k in [k for k, v in self.j.items() if v == [] and k != 'nodes']:
            del self.j[k]
        js = json.dumps(self.j, separators=(',', ':')).encode()
        js += b' ' * (-len(js) % 4)
        with open(path, 'wb') as f:
            f.write(struct.pack('<4sII', b'glTF', 2, 12 + 8 + len(js) + 8 + len(self.b)))
            f.write(struct.pack('<I4s', len(js), b'JSON') + js)
            f.write(struct.pack('<I4s', len(self.b), b'BIN\0') + bytes(self.b))


def read_glb(path):
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    j = json.loads(b[20:20 + n])
    o = 20 + n
    m = struct.unpack('<I', b[o:o + 4])[0]
    return j, b[o + 8:o + 8 + m]


def png_bytes(img, quality=None):
    """img: sRGB 0..1 array. PNG, or JPEG when quality is given."""
    import io
    from PIL import Image
    f = io.BytesIO()
    a = Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8))
    a.save(f, 'JPEG', quality=quality, subsampling=0) if quality else a.save(f, 'PNG', optimize=True)
    return f.getvalue()
