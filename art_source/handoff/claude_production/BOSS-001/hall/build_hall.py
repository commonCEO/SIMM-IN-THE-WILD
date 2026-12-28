"""Builds the volcano hall and its entrance: python3 build_hall.py [--fast]
Rock is written as distance functions, turned into a mesh, thinned in Blender and laid on one painted sheet. Fixed seeds, no outside service."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clay
from clay import smin, smax, step, noise, Glb, png_bytes, ellipsoid, cone, box, tube, cyl
import paint
import plan
from plan import F32, RECT, NAMES

FINAL = os.path.join(HERE, 'out')                  # read by the game: files arrive here whole
OUT = os.path.join(HERE, 'work')
os.makedirs(OUT, exist_ok=True)
os.makedirs(FINAL, exist_ok=True)
FAST = '--fast' in sys.argv
HOLD = '--hold' in sys.argv                        # keeps the result in work/ until it has been looked at
T0 = time.time()


def log(*a):
    print('%5.0f s' % (time.time() - T0), *a, flush=True)


def unit(N):
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)


def quads(Q):
    return np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])


def compact(V, T):
    k, i = np.unique(T, return_inverse=True)
    return V[k], i.reshape(-1, 3)


# ------------------------------------------------------------------ rock
def lumps(P, size, seed, flat=1.0, k=13):
    """0..1: plump clay cushions side by side with soft creases. The weight of a cushion ends at 0 before it leaves the window, so there is no step anywhere."""
    q = P / np.array([size, size * flat, size], F32)
    b = np.floor(q - .5).astype(np.int64)
    fr = (q - .5 - b).astype(F32)
    acc = np.zeros(len(P), F32)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                c = np.array([dx, dy, dz])
                i = b + c
                o = np.stack([clay._hash(i, seed), clay._hash(i, seed + 3), clay._hash(i, seed + 6)], 1) - .5
                w = np.prod(1 - np.abs(fr - c) ** 3, axis=1)
                acc = acc + w * np.exp(-k * np.linalg.norm(i + .5 + o * .62 - q, axis=1))
    f1 = np.maximum(-np.log(np.maximum(acc, 1e-9)) / k, 0)
    return 1 - np.minimum(f1 / .95, 1) ** 2


def stones_in(P, size, seed, flat=1.0):
    """0..1: plump round stones side by side, with soft creases between them (the slope at the entrance)."""
    q = P / np.array([size, size * flat, size], F32)
    b = np.floor(q - .5).astype(np.int64)
    acc = np.zeros(len(P), F32)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                i = b + np.array([dx, dy, dz])
                o = np.stack([clay._hash(i, seed), clay._hash(i, seed + 3), clay._hash(i, seed + 6)], 1) - .5
                d = np.linalg.norm(i + .5 + o * .62 - q, axis=1)
                acc = acc + np.exp(-20 * d)
    f1 = np.maximum(-np.log(np.maximum(acc, 1e-12)) / 20, 0)
    return 1 - np.minimum(f1 / .80, 1) ** 2


HIGH = dict(start=1.95, west=1.9, southwest=1.75, south=1.8, east=2.05, last=2.95, c_west=1.6, c_down=1.6, c_far=1.6, c_south=1.6, c_east=1.65, c_last=1.75)
HIGHS = np.array([HIGH[n] for n in NAMES], F32)
LOW = .20
FALLS = [(40.8, 6.30), (49.7, 6.05)]
FACE = (45.2, .90, 6.14)               # the sleeping face in the back wall: middle of the round stone


LEAN, FOOT = .30, .20
GRID = (3.2, 2.0, .05, 1060, 896)      # x0, z0, step, how many
UNDER = -.66                           # the dark sheet below the hall lies here
DEEP = 1.1                             # so far below the floor the outer side of the rock runs down


def blur(A, s):
    """Soft average on the grid, s in metres."""
    n = int(np.ceil(3 * s / GRID[2]))
    w = np.exp(-.5 * (np.arange(-n, n + 1) * GRID[2] / s) ** 2)
    w = (w / w.sum()).astype(F32)
    for ax in (0, 1):
        B = np.pad(A, [(n, n) if a == ax else (0, 0) for a in (0, 1)], mode='edge')
        A = sum(w[i] * (B[i:i + A.shape[0]] if ax == 0 else B[:, i:i + A.shape[1]]) for i in range(2 * n + 1))
    return A


def make_grid():
    """Everything about the walls that depends on the place in the plan only: height, how much it is a low south edge, width, distance to the floor,
    the same with round corners, the outer shape of the top and how steep that is. A soft average keeps every change of height slow."""
    x0, z0, h, nx, nz = GRID
    X, Z = np.meshgrid(x0 + h * np.arange(nx), z0 + h * np.arange(nz), indexing='ij')
    x, z = X.ravel(), Z.ravel()
    d, nz_ = plan.rects(x, z)
    dm = d.min(1)
    w = np.exp(-(d - dm[:, None]) / .30)
    w /= w.sum(1, keepdims=True)
    so = step(.12, .90, nz_)
    wob = .24 * noise(np.stack([x, 0 * x, z], 1), .55, 71)
    hi = HIGHS + wob[:, None]
    k = NAMES.index('c_last')                                       # the rock beside the gate stays low, so that the carved faces are seen
    hi[:, k] = .22 + (hi[:, k] - .22) * step(17.2, 18.9, z)
    H = (w * (hi * (1 - so) + LOW * so)).sum(1).reshape(X.shape)
    So = (w * so).sum(1).reshape(X.shape)
    # the camera looks from the south: beside and behind a floor the rock rises slowly from its south edge, on every side
    away = np.maximum(np.maximum(RECT[:, 0] - x[:, None], x[:, None] - RECT[:, 2]) - .05, 0)
    lim = (LOW + .60 * np.maximum(z[:, None] - RECT[:, 3], 0) + 1.15 * away + 1.05 * np.maximum(RECT[:, 3] - z[:, None], 0)).min(1).reshape(X.shape)
    H = blur(-smax(-blur(H, .22), -lim, .20), .16)
    So = blur(So, .12)
    dm = dm.reshape(X.shape)
    last = np.exp(-np.maximum(d[:, NAMES.index('last')].reshape(X.shape) - dm, 0) / .3) * step(8, 6.4, Z)
    W = blur(2.25 - 1.10 * So + .55 * last, .2)
    # round the last hall, where the camera stands still, the rock goes on beyond the edge of the window instead of sinking into the dark
    dl = d[:, NAMES.index('last')].reshape(X.shape)
    W = blur(np.maximum(W, 5.0 * step(4.6, 3.2, dl)), .2)
    soft = -.17 * np.log(np.exp(-np.minimum(d, 9) / .17).sum(1)).reshape(X.shape)          # rounds the corners where two rooms meet
    top = blur(H - (H + DEEP) * step(.48 * W, W, dm), .10)
    gx, gz = np.gradient(top, h)
    slope = blur(np.sqrt(1 + gx ** 2 + gz ** 2), .08)
    return np.stack([H, So, W, dm, soft, top, slope, dl], -1).astype(F32)


PLANE = None


def shape(x, z):
    """Height, south share, width, distance to the floor, the same with round corners, height of the top here, its steepness, distance to the last hall."""
    global PLANE
    if PLANE is None:
        PLANE = make_grid()
    x0, z0, h, nx, nz = GRID
    a, b = np.clip((x - x0) / h, 0, nx - 1.001), np.clip((z - z0) / h, 0, nz - 1.001)
    i, j = a.astype(int), b.astype(int)
    a, b = (a - i)[:, None].astype(F32), (b - j)[:, None].astype(F32)
    v = (PLANE[i, j] * (1 - a) + PLANE[i + 1, j] * a) * (1 - b) + (PLANE[i, j + 1] * (1 - a) + PLANE[i + 1, j + 1] * a) * b
    return v.T


def rock(P):
    """Distance to the walls: they stand round the plan, high in the north, west and east, a low sill in the south."""
    x, y, z = P.T
    H, So, W, dm, soft, top, slope, _ = shape(x, z)
    a = (y - top) / slope
    b = (FOOT + LEAN * (1 - So) * np.clip(y, 0, 4) - soft) * .95
    f = smax(a, b, .20 + .26 * (1 - So))
    f = f - (.34 - .18 * So) * lumps(P, 1.15, 5, .80) - .035 * lumps(P, .55, 9)
    # last hall: a round nook with a bed, two channels for the falling lava
    m = (z < 7.2) & (x > 38) & (x < 53)
    if m.any():
        Q, g = P[m], f[m]
        for fx, fz in FALLS:
            g = smax(g, -tube(Q, [(fx, -.3, fz + .10), (fx, 1.85, fz - .42)], [.50, .40]), .14)
            g = smax(g, -cone(Q, (fx, -.2, fz + .45), (fx, .35, fz + .35), .60, .46), .12)
            g = smin(g, tube(Q, [(fx - .52, 2.02, fz - .10), (fx, 2.30, fz + .10), (fx + .52, 2.02, fz - .10)], [.17, .24, .17], .1), .12)
        f = f.copy()
        f[m] = g
    # free room for the two gate posts
    m = (np.abs(x - 45.2) < 3) & (z > 14) & (z < 17)
    if m.any():
        f = f.copy()
        for px in (43.50, 46.90):
            f[m] = smax(f[m], -ellipsoid(P[m], (px, .80, 15.42), (.66, .72, .68)), .14)
    # the way out: a gap in the low edge of the start room
    m = (np.abs(x - plan.DOOR[0]) < 2) & (z > 24.5) & (z < 27.8)
    if m.any():
        f = f.copy()
        f[m] = smax(f[m], -box(P[m], (plan.DOOR[0], .5, 26.2), (.82, .9, 2.0), .3), .15)
    return f.astype(F32)


def mesh(f, lo, hi, h, par=2):
    g = clay.par(f, workers=par) if par > 1 else f
    V, Q = clay.surface(g, lo, hi, h)
    return V, quads(Q)


def thin(parts):
    """parts: list of (V, T, wanted triangles[, points to keep]). Blender joins the flat places; one thread, so that every run gives the same mesh."""
    tmp = tempfile.mkdtemp(dir=HERE, prefix='.thin')
    d = dict(target=np.array([p[2] for p in parts]), texel=np.ones(len(parts)), opt=np.zeros(3))
    for i, (V, T, n, *keep) in enumerate(parts):
        d[f'V{i}'], d[f'T{i}'] = V, T
        if keep:
            d[f'K{i}'] = keep[0]                                    # these points stay: the clean edges of carved lines
    np.savez(os.path.join(tmp, 'in.npz'), **d)
    subprocess.run([clay.BLENDER, '-b', '--factory-startup', '-t', '1', '-P', os.path.join(HERE, 'clay_blender.py'), '--', tmp, 'thin'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with np.load(os.path.join(tmp, 'thin.npz')) as o:
        r = [(o[f'V{i}'], o[f'T{i}']) for i in range(len(parts))]
    subprocess.run(['rm', '-rf', tmp])
    return r


def normal_of(f, V, e=.03):
    return clay.normals(clay.par(f, workers=2), V.astype(F32), e)


def facing(V, T, N):
    """How well each triangle agrees with the clay below it: 1 the same way, below 0 folded over."""
    return (unit(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])) * unit(N[T].mean(1))).sum(1)


def unfold(f, V, T):
    """Thinning folds a few tiny triangles over. Their shortest edge is closed, until every triangle lies on the clay the right way round."""
    first = None
    for k in range(40):
        N = normal_of(f, V)
        bad = np.flatnonzero(facing(V, T, N) < .30)
        first = len(bad) if first is None else first
        if not len(bad):
            break
        T = T.copy()
        for t in bad:
            i = T[t]
            e = [(np.linalg.norm(V[i[p]] - V[i[q]]), i[p], i[q]) for p, q in ((0, 1), (1, 2), (2, 0)) if i[p] != i[q]]
            if e:
                _, p, q = min(e)
                T[T == p] = q
        T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 2] != T[:, 0])]
        V, T = compact(V, T)
    log('folded triangles: %d after thinning, %d now' % (first, len(bad)))
    return V, T, normal_of(f, V)


def corners(V, T, N, uv):
    """Triangle corners with their own texture place back to welded points."""
    src = T.reshape(-1)
    key = np.concatenate([src[:, None], np.round(uv * 8192).astype(np.int64)], 1)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return V[src[first]], N[src[first]], uv[first], inv.reshape(-1, 3)


def wall_uv(V, T, N):
    """Faces take the wall part of the sheet by height, tops the part that sinks into the dark by the way outwards."""
    H, So, W, dm, *_, dl = shape(V[:, 0], V[:, 2])
    rim = FOOT - .10 + LEAN * (1 - So) * H + .22
    out = np.clip((dm - rim) / np.maximum(W * .92 - rim, .2), 0, 1)
    out = np.minimum(out, step(2.8, 4.6, dl))         # round the last hall it stays light as far as the window reaches
    t = 3.4 - np.clip(H - V[:, 1], 0, 3.35) * step(rim + .25, rim - .05, dm) + out * 2.55
    t = t + (5.95 - t) * step(.02, -.42, V[:, 1]) * step(rim - .15, rim + .15, dm)              # the outer side is quite dark before it ends
    # places cut out of the back wall (nook and channels) count as face, not as top
    back = (V[:, 2] < 6.9) & (V[:, 2] > 4.6) & (V[:, 1] < 1.9) & (np.abs(V[:, 0] - 45.2) < 5.3) & (N[:, 2] > -.3)
    t = np.where(back, np.minimum(t, 3.4 - np.clip(H - V[:, 1], 0, 3.0)), t)
    return np.stack([(V[:, 0] + V[:, 2]) / 8.0, np.clip(t, .05, 5.95) / 6.0 * .85], 1).astype(F32)


class Set:
    """Pieces that share one material: points, normals, texture places, triangles."""

    def __init__(self):
        self.p, self.n = [], 0

    def add(self, V, N, uv, T):
        self.p.append((V, N, uv, T + self.n))
        self.n += len(V)

    def get(self):
        return [np.concatenate([p[i] for p in self.p]) for i in range(4)]


# ------------------------------------------------------------------ small things
def ball(nu, nv):
    """Sphere from rings; the seam lies at the back (north), poles are closed."""
    v, u = np.meshgrid(np.linspace(0, np.pi, nv + 1), np.linspace(0, 2 * np.pi, nu + 1), indexing='ij')
    V = np.stack([-np.sin(v) * np.sin(u), np.cos(v), -np.sin(v) * np.cos(u)], -1).reshape(-1, 3)
    i = np.arange(nv)[:, None] * (nu + 1) + np.arange(nu)[None]
    Q = np.stack([i, i + 1, i + nu + 2, i + nu + 1], -1).reshape(-1, 4)
    T = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    A = V[T]
    ok = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1) > 1e-7
    T = T[ok]
    if ((np.cross(V[T[0, 1]] - V[T[0, 0]], V[T[0, 2]] - V[T[0, 0]])) @ V[T[0]].mean(0)) < 0:
        T = T[:, ::-1]
    return V.astype(F32), T


def facenormals(V, T):
    n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    key = np.round(V * 2000).astype(np.int64)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    N = np.zeros((inv.max() + 1, 3))
    for k in range(3):
        np.add.at(N, inv[T[:, k]], n)
    return unit(N)[inv].astype(F32)


def boulder(r, seed, nu=20, nv=13, flat=.78, rough=.16):
    V, T = ball(nu, nv)
    s = noise(V + seed * 9.1, 1.15, seed) * rough + noise(V + seed * 5.3, 2.4, seed + 1) * rough * .35
    V = V * (1 + s)[:, None] * [1, flat, .92]
    V[:, 1] = np.where(V[:, 1] < -.30, -.30 + (V[:, 1] + .30) * .3, V[:, 1])
    V = V * r
    N = facenormals(V, T)
    return V.astype(F32), N, T


def boulder_uv(V, r, seed, tone=0.0):
    a = np.arctan2(V[:, 0], V[:, 2] + 1e-6)
    a = np.where(np.arange(len(V)) >= 0, a, a)
    return np.stack([seed * .37 + a * r / 8.0, (np.clip(V[:, 1] + .22 + tone, .05, 3.2)) / 6.0 * .85], 1).astype(F32)


def put(V, N, at, yaw=0.0, lean=0.0):
    R = clay.rot(0, yaw, lean)
    return (V @ R.T + np.asarray(at)).astype(F32), (N @ R.T).astype(F32)


def moss_clump(r, seed, n=6):
    rg = np.random.default_rng(seed)
    out = Set()
    for i in range(n):
        q = r * rg.uniform(.38, .62) * (1.15 if i == 0 else 1)
        a, d = rg.uniform(0, 6.28), 0 if i == 0 else r * rg.uniform(.35, .75)
        V, T = ball(10, 6)
        V = V * (1 + noise(V + i, 2.6, seed + i) * .13)[:, None] * [q, q * .62, q]
        N = facenormals(V, T)
        t = .30 + .42 * np.clip(N[:, 1], -.5, 1) + noise(V * 9 + i, 1, seed) * .10 - .07 - .12 * (N[:, 0] * .7 + N[:, 2] * .1) + rg.uniform(-.05, .07)
        out.add((V + [np.cos(a) * d, q * .12, np.sin(a) * d]).astype(F32), N, paint.ramp_uv(t, 2), T)
    return out.get()


def crystal(r, h, seed):
    """A plump blunt crystal: six soft sides."""
    pr = [(0, 1.0), (.10, 1.06), (.66, .94), (.80, .80), (.93, .42), (1.0, .10)]
    V, T = [], []
    n = 24
    a = np.arange(n + 1) / n * 2 * np.pi
    hexa = 1 / np.cos((np.mod(a, np.pi / 3)) - np.pi / 6) * .92
    hexa = np.minimum(hexa, 1.02)
    for y, s in pr:
        V.append(np.stack([np.sin(a) * hexa * r * s, np.full(n + 1, y * h), np.cos(a) * hexa * r * s], 1))
    V = np.concatenate(V)
    i = np.arange(len(pr) - 1)[:, None] * (n + 1) + np.arange(n)[None]
    Q = np.stack([i, i + 1, i + n + 2, i + n + 1], -1).reshape(-1, 4)
    T = quads(Q)
    k = len(V)
    V = np.concatenate([V, [[0, h * 1.01, 0]]])
    e = (len(pr) - 1) * (n + 1)
    T = np.concatenate([T, np.stack([e + np.arange(n), e + 1 + np.arange(n), np.full(n, k)], 1)])
    N = facenormals(V.astype(F32), T)
    t = .22 + .60 * (V[:, 1] / h) - .16 * N[:, 0] + .10 * N[:, 1]
    return V.astype(F32), N, paint.ramp_uv(t, 3), T


def crystals(at, s, seed, out, n=5, toward=0.0, wall=(0, -1)):
    rg = np.random.default_rng(seed)
    for i in range(n):
        h = s * (1.0 if i == 0 else rg.uniform(.42, .72))
        V, N, uv, T = crystal(h * .20, h, seed + i)
        a = rg.uniform(0, 6.28) if i else 0
        d = 0 if i == 0 else s * rg.uniform(.20, .34)
        R = clay.rot(np.sin(a) * 0 + (rg.uniform(8, 26) * np.cos(a) if i else 4), 0, (-rg.uniform(8, 26) * np.sin(a) if i else toward))
        o = np.array([np.sin(a), np.cos(a)]) * d
        w = np.array(wall, float)
        o -= w * min(0, o @ w + .07)                     # side crystals stay beside the big one, not before it
        out.add((V @ R.T + np.asarray(at) + [o[0], -.05, o[1]]).astype(F32), (N @ R.T).astype(F32), uv, T)


def flat_uv(V):
    return np.stack([V[:, 0] * .25, V[:, 2] * .25], 1).astype(F32)


def disc(c, r, n=36, dome=.0):
    a = np.arange(n) / n * 2 * np.pi
    V = np.concatenate([[[0, dome, 0]], np.stack([np.sin(a) * r * .6, np.full(n, dome * .7), np.cos(a) * r * .6], 1), np.stack([np.sin(a) * r, np.zeros(n), np.cos(a) * r], 1)]) + np.asarray(c)
    k = np.arange(n)
    j = (k + 1) % n
    T = np.concatenate([np.stack([0 * k, 1 + k, 1 + j], 1), quads(np.stack([1 + k, 1 + n + k, 1 + n + j, 1 + j], 1))])
    return V.astype(F32), np.tile([0, 1, 0], (len(V), 1)).astype(F32), flat_uv(V), T


def pool(c, r, rockset, lavaset, seed, gap=None):
    """A lava pool with a raised ring of round stones. gap: direction (degrees, 0 = north) where the lava flows in."""
    c = np.asarray(c, float)
    lavaset.add(*disc(c + [0, .10, 0], r + .10, dome=.025))
    rg = np.random.default_rng(seed)
    n = 11
    for i in range(n):
        a = i / n * 2 * np.pi + .15
        if gap is not None and np.cos(a - np.radians(gap + 180)) > .86:
            continue
        q = rg.uniform(.205, .25)
        V, N, T = boulder(q, seed + i % 4, 14, 9, .80, .10)
        yaw = np.degrees(a) + rg.uniform(-15, 15)
        uv = boulder_uv(V, q, seed + i, .55)
        V, N = put(V * [1.12, 1, .86], N, c + [np.sin(a) * (r + .10), .06, np.cos(a) * (r + .10)], yaw)
        rockset.add(V, N, uv, T)


def seam_glow(c, h=.026, y=.007):
    """Flat glowing pieces that lie in the seams between the floor slabs near a line: the outline where the glow is wider than the way to the seam."""
    (x0, z0), (x1, z1) = c[0], c[1]
    a, b = np.arange(min(x0, x1) - .7, max(x0, x1) + .7, h), np.arange(min(z0, z1) - .7, max(z0, z1) + .7, h)
    X, Z = np.meshgrid(a, b, indexing='ij')
    x, z = X.ravel(), Z.ravel()
    g = paint.crack_width(x, z, c) - paint.slab_seam(x, z)[0]
    n = len(b)
    # a crack ends where it gets thinner than a pixel, before it breaks into dots
    k = np.pad(g.reshape(X.shape), 2, constant_values=-1)
    k = np.max([k[2 + i:2 + i + X.shape[0], 2 + j:2 + j + X.shape[1]] for i in range(-2, 3) for j in range(-2, 3)], 0).ravel()
    g = np.where(k > .010, g, np.minimum(g, -1e-4))
    i = (np.arange(len(a) - 1)[:, None] * n + np.arange(n - 1)[None]).ravel()
    tri = np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i, i + n + 1, i + n], 1)])
    tri = tri[(g[tri] > 0).any(1)]
    P = np.stack([x, z], 1)
    V, T = [], []
    for t in tri:
        poly = []
        for k in range(3):
            p, q = t[k], t[(k + 1) % 3]
            if g[p] > 0:
                poly.append(P[p])
            if (g[p] > 0) != (g[q] > 0):
                poly.append(P[p] + (P[q] - P[p]) * g[p] / (g[p] - g[q]))
        for k in range(1, len(poly) - 1):
            T.append([len(V), len(V) + k, len(V) + k + 1])
        V += poly
    V, T = np.array(V), np.array(T)
    _, f, inv = np.unique(np.round(V * 1000).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    T = inv.reshape(-1)[T]
    T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 2] != T[:, 0])]
    V = V[f]
    V = np.stack([V[:, 0], np.full(len(V), y), V[:, 1]], 1).astype(F32)
    up = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])[:, 1]
    T[up < 0] = T[up < 0][:, ::-1]
    return V, T


def fall(fx, fz, y1, foot):
    """A quiet curtain of lava: comes out of the rock at the top, runs down and spreads at the foot."""
    pts = np.array([[fz - .62, y1 + .02], [fz - .38, y1 + .02], [fz - .20, y1 - .12], [fz - .10, y1 - .45], [fz - .02, y1 * .5], [fz + .06, .35], [fz + .18, .16], [foot, .115]])
    t = np.linspace(0, 1, 26)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    s /= s[-1]
    z, y = np.interp(t, s, pts[:, 0]), np.interp(t, s, pts[:, 1])
    for _ in range(3):
        z[1:-1], y[1:-1] = (z[:-2] + 2 * z[1:-1] + z[2:]) / 4, (y[:-2] + 2 * y[1:-1] + y[2:]) / 4
    w = .33 + .05 * np.sin(t * 9 + fx) + .13 * step(.75, 1, t)
    a = np.linspace(-1, 1, 11)
    X = fx + a[None] * w[:, None]
    bul = np.sqrt(np.maximum(1 - a ** 2, 0)) * .13
    g = np.gradient(np.stack([z, y], 1), axis=0)
    nz, ny = -g[:, 1], g[:, 0]
    l = np.hypot(nz, ny)
    V = np.stack([X, y[:, None] + bul * (ny / l)[:, None], z[:, None] + bul * (nz / l)[:, None]], -1).reshape(-1, 3)
    i = np.arange(25)[:, None] * 11 + np.arange(10)[None]
    T = quads(np.stack([i, i + 11, i + 12, i + 1], -1).reshape(-1, 4))
    N = facenormals(V.astype(F32), T)
    if N[:, 2].mean() < 0:
        T, N = T[:, ::-1], -N
    return V.astype(F32), N, np.stack([V[:, 0] * .25, -40 - np.clip((V[:, 1] - .14) / .35, 0, 1)], 1).astype(F32), T        # below -40: the shader draws a calmer, darker curtain


# ------------------------------------------------------------------ gate posts with a carved round face
def gate_post(side):
    lean = 27

    def f(P, groove=False):
        q = P.copy()
        q[:, 0] *= side
        d = smin(tube(q, [(0, -.1, 0), (0, .34, 0)], [.35, .30], .05), box(q, (0, .05, 0), (.38, .13, .34), .10), .10)
        R = clay.rot(-lean, 0, 0)
        l = clay.local(q, (0, .86, .02), R)
        head = ellipsoid(l, (0, 0, 0), (.50, .49, .27))
        d = smin(d, head, .09)
        d = d - .012 * lumps(q, .7, 3)
        rim = clay.ring(l, (0, 0, .19), (0, 0, 1), .425, .040)
        d = smin(d, rim, .04)
        m = l.copy()
        m[:, 0] = np.abs(m[:, 0])
        zf = .245
        t = np.linspace(np.pi * 1.06, np.pi * 1.94, 8)
        eye = tube(m, [tuple(p) for p in np.c_[.180 + .088 * np.cos(t), .078 + .068 * np.sin(t), np.full(8, zf)]], [.030] * 8)
        a = np.linspace(np.pi * 1.5, np.pi * 1.86, 7)
        mouth = tube(m, [tuple(p) for p in np.c_[.200 * np.cos(a), -.055 + .165 * np.sin(a), np.full(7, zf - .015)]], [.030] * 7)
        if groove:
            return np.minimum(eye, mouth)
        d = smax(d, -np.minimum(eye, mouth), .026)
        d = smin(d, ellipsoid(l, (0, -.035, .265), (.080, .064, .060)), .025)                # nose
        d = smin(d, tube(m, [(.105, .215, .222), (.178, .250, .208), (.252, .222, .182)], [.026, .032, .024]), .015)    # raised, friendly brows
        return d.astype(F32)

    def dark(V):
        """Paint: how deep a place lies in a groove."""
        return step(-.022, .034, f(V, True)), clay.normals(f, V, .008)
    return f, dark


def wall_face(P, groove=False):
    """A big round face, asleep, in low relief: soft lids, a round nose, a small smile. It leans back with the wall."""
    l = clay.local(P, (0, 0, 0), clay.rot(-17, 0, 0))
    m = l.copy()
    m[:, 0] = np.abs(m[:, 0])
    d = ellipsoid(l, (0, 0, 0), (1.22, .96, .30)) - .02 * lumps(P + 3.3, .8, 4)
    z = lambda x, y: .30 * np.sqrt(np.maximum(1 - (x / 1.22) ** 2 - (y / .96) ** 2, .05))
    t = np.linspace(np.pi * 1.07, np.pi * 1.93, 9)
    ex, ey = .46 + .20 * np.cos(t), .06 + .13 * np.sin(t)
    d = smin(d, ellipsoid(m, (.46, .06, z(.46, .06) - .06), (.25, .19, .10)), .08)                        # round lids
    eye = tube(m, [tuple(p) for p in np.c_[ex, ey, z(ex, ey) + .035]], [.045] * 9)
    a = np.linspace(np.pi * 1.5, np.pi * 1.80, 7)
    mx, my = .36 * np.cos(a), -.24 + .22 * np.sin(a)
    mouth = tube(m, [tuple(p) for p in np.c_[mx, my, z(mx, my) + .02]], [.042] * 7)
    if groove:
        return np.minimum(eye, mouth)
    d = smax(d, -np.minimum(eye, mouth), .035)
    d = smin(d, ellipsoid(l, (0, -.10, .33), (.17, .14, .13)), .07)
    d = smin(d, ellipsoid(m, (.70, -.24, z(.70, -.24) - .01), (.17, .12, .07)), .09)                      # cheeks
    bx, by = np.array([.26, .46, .68]), np.array([.36, .43, .36])
    d = smin(d, tube(m, [tuple(p) for p in np.c_[bx, by, z(bx, by) + .005]], [.055, .068, .050]), .05)       # raised, easy brows
    return d.astype(F32)


# ------------------------------------------------------------------ floors
SHEETS = dict(
    floor_last=(80, [((38.8, 6.0, 51.6, 14.8), (0, 0), False), ((43.6, 14.8, 46.8, 18.0), (4, 712), False)]),
    floor_start=(79, [((21.2, 14.0, 30.8, 26.4), (0, 0), False), ((30.8, 21.2, 38.8, 24.4), (767, 4), True)]),
    floor_east=(75, [((38.8, 18.0, 52.4, 27.6), (0, 0), False), ((17.2, 21.2, 21.2, 24.4), (4, 728), False), ((34.8, 24.4, 38.0, 31.6), (314, 728), True)]),
    floor_far=(42, [((6.8, 18.0, 17.2, 28.4), (0, 0), False), ((8.4, 33.2, 22.0, 43.6), (446, 0), False), ((30.8, 31.6, 42.8, 43.6), (0, 446), False), ((11.6, 28.4, 14.8, 33.2), (514, 446), False), ((22.0, 36.4, 30.8, 39.6), (514, 658), False)]))


def floors(glb, root, size=1024):
    cell = plan.T / 2
    gx, gz = np.meshgrid(np.arange(5 * 2, 68 * 2), np.arange(5 * 2, 57 * 2), indexing='ij')
    cx, cz = (gx.ravel() + .5) * cell, (gz.ravel() + .5) * cell
    d = plan.rects(cx, cz)[0].min(1)
    ok = d < cell * .8
    gx, gz, cx, cz = gx.ravel()[ok], gz.ravel()[ok], cx[ok], cz[ok]
    left = np.ones(len(cx), bool)
    total = 0
    for name, (res, regs) in SHEETS.items():
        img = np.zeros((size, size, 3), F32) + paint.srgb('6e5f57')
        s = Set()
        for (x0, z0, x1, z1), (px, py), turn in regs:
            w, h = int(round((x1 - x0) * res)), int(round((z1 - z0) * res))
            if turn:
                w, h = h, w
            jj, ii = np.meshgrid(np.arange(max(int(py) - 4, 0), min(int(py) + h + 4, size)), np.arange(max(int(px) - 4, 0), min(int(px) + w + 4, size)), indexing='ij')
            a, b = (ii.ravel() + .5 - px) / res, (jj.ravel() + .5 - py) / res
            wx, wz = (x0 + b, z0 + a) if turn else (x0 + a, z0 + b)
            half = np.array_split(np.arange(len(wx)), 2)
            col = np.concatenate(clay.pmap(lambda k: paint.floor_paint(wx[half[k]], wz[half[k]]), 2, 2))
            img[jj.ravel(), ii.ravel()] = col
            m = left & (cx > x0) & (cx < x1) & (cz > z0) & (cz < z1)
            left &= ~m
            kx, kz = gx[m] * cell, gz[m] * cell
            V = np.stack([np.stack([kx + o * cell, 0 * kx, kz + p * cell], 1) for o, p in ((0, 0), (0, 1), (1, 1), (1, 0))], 1).reshape(-1, 3)
            uv = np.stack([V[:, 2] - z0, V[:, 0] - x0] if turn else [V[:, 0] - x0, V[:, 2] - z0], 1) * res + [px, py]
            n = len(kx)
            T = quads(np.arange(n * 4).reshape(-1, 4))
            key = np.round(np.c_[V[:, 0], V[:, 2]] * 100).astype(np.int64)
            _, f, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
            s.add(V[f].astype(F32), np.tile([0, 1, 0], (len(f), 1)).astype(F32), (uv[f] / size).astype(F32), inv.reshape(-1)[T])
        if name == 'floor_start':                                    # the few steps out into the light: a round apron
            k = 28
            a = np.linspace(-1, 1, k + 1)
            zz = 25.2 + .80 * np.maximum(1 - np.abs(a) ** 2.6, 0) ** .5
            V = np.stack([np.r_[plan.DOOR[0] + a * .84, plan.DOOR[0] + a * .84], np.zeros(2 * k + 2), np.r_[np.full(k + 1, 25.2), zz]], 1)
            i = np.arange(k)
            s.add(V.astype(F32), np.tile([0, 1, 0], (len(V), 1)).astype(F32), (np.stack([V[:, 0] - 21.2, V[:, 2] - 14.0], 1) * res / size).astype(F32), quads(np.stack([i, i + k + 1, i + k + 2, i + 1], 1)))
        V, N, uv, T = s.get()
        t = glb.image(png_bytes(img), name)
        m = glb.material('floor', tex=t, rough=.92)
        glb.node(name, root, mesh=glb.mesh(name, [glb.prim(V, N, T, m, uv)]))
        total += len(T)
        log('painted', name)
    assert not left.any(), 'floor cells without a sheet: %d' % left.sum()
    return total


def lights():
    L = []

    def add(scene, at, color, energy, rng, kind):
        L.append(dict(scene=scene, at=[round(float(v), 2) for v in at], color=color, energy=energy, range=rng, kind=kind))
    add('hall', (40.9, 1.1, 7.7), 'ff8a3c', 1.6, 4.6, 'lava')
    add('hall', (49.7, 1.1, 7.3), 'ff8a3c', 1.5, 4.6, 'lava')
    add('hall', (45.2, 3.6, 10.8), 'ffd9a8', 1.7, 7.5, 'lava')
    add('hall', (39.9, .9, 12.7), '5fe0d0', .7, 2.4, 'crystal')
    add('hall', (45.2, 1.9, 16.4), 'ffc080', 1.5, 4.0, 'lava')
    add('hall', (25.6, 2.6, 23.6), 'fff0c8', 2.6, 5.5, 'exit')
    add('hall', (23.0, 2.2, 16.8), 'ffb978', 1.5, 5.0, 'lava')
    add('hall', (29.6, .9, 15.2), '5fe0d0', .8, 2.6, 'crystal')
    add('hall', (34.8, 2.0, 22.6), 'ffc080', 1.7, 5.0, 'lava')
    add('hall', (42.4, 2.3, 21.6), 'ffb978', 1.9, 5.5, 'lava')
    add('hall', (49.0, 2.3, 23.6), 'ffb978', 1.9, 5.5, 'lava')
    add('hall', (51.1, .9, 19.2), '5fe0d0', .8, 2.6, 'crystal')
    add('hall', (19.0, 1.9, 22.6), 'ffc080', 1.4, 4.2, 'lava')
    add('hall', (8.8, 1.2, 20.2), 'ff8a3c', 1.9, 4.6, 'lava')
    add('hall', (13.0, 2.4, 23.6), 'ffb978', 1.8, 6.0, 'lava')
    add('hall', (13.2, 1.9, 30.8), 'ffc080', 1.3, 4.0, 'lava')
    add('hall', (10.4, 1.2, 35.4), 'ff8a3c', 1.9, 4.6, 'lava')
    add('hall', (17.0, 2.4, 38.4), 'ffb978', 1.8, 6.0, 'lava')
    add('hall', (20.6, .9, 34.4), '5fe0d0', .8, 2.6, 'crystal')
    add('hall', (26.4, 1.9, 38.0), 'ffc080', 1.4, 4.5, 'lava')
    add('hall', (32.8, 1.2, 33.8), 'ff8a3c', 1.9, 4.6, 'lava')
    add('hall', (37.4, 2.4, 38.0), 'ffb978', 1.9, 6.5, 'lava')
    add('hall', (36.4, 1.9, 28.6), 'ffc080', 1.3, 4.2, 'lava')
    add('entrance', (0, .55, -2.75), 'ff8a40', 2.2, 2.3, 'lava')
    add('entrance', (0, 1.0, -.9), 'ff9a58', .6, 2.0, 'lava')
    add('entrance', (-3.2, .6, .9), '5fe0d0', .5, 1.5, 'crystal')
    return L


# ------------------------------------------------------------------ the hall
def hall():
    g = Glb('build_hall.py')
    root = g.node('hall')
    count = {}
    count['floor'] = floors(g, root)
    sheet = g.image(png_bytes(paint.rock_sheet()), 'rock')
    for s in g.j['samplers']:
        s['wrapS'] = 10497
    m_rock = g.material('rock', tex=sheet, rough=.94)
    m_lava = g.material('lava', color=(1.0, .48, .12), rough=.9, extra=dict(emissiveFactor=[1.0, .30, .05]))
    m_cry = g.material('crystal', tex=sheet, rough=.85, extra=dict(emissiveFactor=[.03, .20, .18]))
    m_moss = g.material('moss', tex=sheet, rough=.97)

    h = .15 if FAST else .105
    lo, hi = np.array([4.0, -.20 - 7 * h, 2.8]), np.array([55.2, 3.75, 46.0])
    shape(np.zeros(1), np.zeros(1))
    V, T = mesh(rock, lo, hi, h)
    log('walls', len(T))
    V, T = compact(V, T[(V[T][:, :, 1] > UNDER).any(1)])
    (V, T), = thin([(V, T, 60000 if FAST else 126000)])
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    T = T[np.linalg.norm(fn, axis=1) > 1e-7]
    V, T, N = unfold(rock, V, T)
    uv = wall_uv(V, T, N)
    c = V[T].mean(1)
    dd = plan.rects(c[:, 0], c[:, 2])[0]
    own = dd.argmin(1)
    for i, n in enumerate(NAMES):
        k = own == i
        if not k.any():
            continue
        v, nn, u, t = corners(V, T[k], N, uv[T[k]].reshape(-1, 2))
        g.node('walls_' + n, root, mesh=g.mesh('walls_' + n, [g.prim(v, nn, t, m_rock, u)]))
    # one dark sheet under everything: the rock ends below it, so the window never shows an edge of the rock or the empty background.
    # Its normals look the same way as the dark fronts, so that both take the same light
    v = np.array([[-30, UNDER, -30], [-30, UNDER, 80], [90, UNDER, 80], [90, UNDER, -30]], F32)
    g.node('under', root, mesh=g.mesh('under', [g.prim(v, np.tile([0, .34, .94], (4, 1)).astype(F32), np.array([[0, 1, 2], [0, 2, 3]]), m_rock, np.tile([.5, 5.95 / 6 * .85], (4, 1)).astype(F32))]))
    count['walls'] = len(T)
    log('walls thinned', len(T))

    # gate posts
    for name, x, side in (('gate_left', 43.50, 1), ('gate_right', 46.90, -1)):
        f, dark = gate_post(side)
        v, t = mesh(f, (-.62, -.08, -.55), (.62, 1.50, .62), .019 if not FAST else .03, 1)
        (v, t), = thin([(v, t, 10500, np.abs(f(v, True)) < .040)])
        o, nn = dark(v)
        tone = .10 + .56 * o + noise(v, 3, 5) * .05 + .10 * np.clip(nn[:, 1], 0, 1) - .10 * nn[:, 0] * side
        tone = tone * (.6 + .4 * step(0, .35, v[:, 1]))
        g.node(name, root, mesh=g.mesh(name, [g.prim(v, nn, t, m_rock, paint.ramp_uv(tone, 1))]), translation=[x, 0, 15.40], scale=[1.12, 1.12, 1.12])
        count[name] = len(t)

    v, t = mesh(wall_face, (-1.4, -1.15, -.55), (1.4, 1.15, .62), .028 if not FAST else .045, 1)
    keep = (v[t][:, :, 2] > -.12).all(1)
    v, t = compact(v, t[keep])
    (v, t), = thin([(v, t, 9000, np.abs(wall_face(v, True)) < .045)])
    nn = clay.normals(wall_face, v, .008)
    o = step(-.025, .035, wall_face(v, True))
    tone = .30 + .28 * o + noise(v, 2.2, 5) * .05 + noise(v, 6, 6) * .02 + .05 * nn[:, 1] - .05 * nn[:, 0]
    g.node('wall_face', root, mesh=g.mesh('wall_face', [g.prim(v, nn, t, m_rock, paint.ramp_uv(tone, 0))]), translation=list(FACE))
    count['wall_face'] = len(t)

    rocks, lava, moss, cry = Set(), Set(), Set(), Set()
    for i, (tx, tz) in enumerate(plan.POOLS):
        pool((tx * .8, 0, tz * .8), .60, rocks, lava, 20 + i * 10, gap=0 if i == 3 else None)
    # the lava that falls quietly from the back wall
    lava.add(*fall(FALLS[0][0], FALLS[0][1], 1.98, 6.86))
    lava.add(*fall(FALLS[1][0], FALLS[1][1], 1.98, 6.22))
    lava.add(*disc((49.7, .11, 6.22), .46, dome=.02))
    rg = np.random.default_rng(3)
    for a in (-78, -48, -16, 16, 48, 78):
        q = rg.uniform(.17, .20)
        v, nn, t = boulder(q, int(rg.integers(1, 5)), 14, 9, .8, .10)
        u = boulder_uv(v, q, a * .1, .55)
        v, nn = put(v, nn, (49.7 + np.sin(np.radians(a)) * .52, .04, 6.02 + np.cos(np.radians(a)) * .42), a)
        rocks.add(v, nn, u, t)
    for c in plan.CRACKS:
        v, t = seam_glow(c)
        lava.add(v, np.tile([0, 1, 0], (len(v), 1)).astype(F32), flat_uv(v) * [1, 0] + np.array([0, 40], F32), t)            # places above 20 tell the shader that this is a thin crack
    # round boulders in the corners of the rooms, with a smaller one beside them. Simm's middle stays 0.18 m from both edges there, so nobody bumps into them
    for i, n in enumerate(plan.ROOMS):
        x0, z0, x1, z1 = RECT[i]
        for k, (cx, cz, sx, sz) in enumerate(((x0, z0, -1, -1), (x1, z0, 1, -1), (x0, z1, -1, 1), (x1, z1, 1, 1))):
            low = sz > 0
            q = rg.uniform(.29, .33) if low else rg.uniform(.36, .43)
            v, nn, t = boulder(q, 1 + (i * 4 + k) % 5, 18, 12, .80 if low else .95)
            u = boulder_uv(v, q, i * 4 + k, 1.7)
            v, nn = put(v, nn, (cx + sx * .10, .16 * q, cz + sz * .10), rg.uniform(0, 360))
            rocks.add(v, nn, u, t)
            q2 = rg.uniform(.15, .20)
            v, nn, t = boulder(q2, 1 + (i + k) % 5, 14, 9)
            u = boulder_uv(v, q2, i + k, 1.7)
            v, nn = put(v, nn, (cx - sx * (q + .06), .02, cz + sz * .06), rg.uniform(0, 360))
            rocks.add(v, nn, u, t)
    # moss near the way in, thinner further inside
    MOSS = [(24.55, 25.05, .34), (26.75, 25.02, .32), (23.2, 24.98, .30), (28.0, 25.0, .30), (22.0, 24.95, .26), (29.5, 24.98, .26), (21.45, 20.95, .28), (30.62, 24.6, .24), (21.42, 19.6, .22),
            (21.45, 18.0, .22), (30.55, 20.0, .26), (30.55, 17.2, .22), (24.6, 14.2, .24), (28.6, 14.2, .20), (32.6, 24.2, .22), (35.6, 24.2, .18), (20.0, 24.2, .22), (18.2, 24.2, .18), (26.2, 14.2, .18)]
    for i, (x, z, r) in enumerate(MOSS):
        v, nn, u, t = moss_clump(r, 200 + i)
        d0 = float(plan.rects(np.array([x]), np.array([z]))[0].min())
        y = .10 if z > 24 else .0
        moss.add((v + [x, y, z]).astype(F32), nn, u, t)
    CRY = [((43.02, .05, 6.40), .62, 5, 6), ((47.55, .05, 6.40), .74, 5, -6), ((39.22, .05, 12.6), .72, 5, -16), ((51.18, .05, 12.9), .66, 5, 16), ((29.7, .05, 14.42), .74, 5, 6), ((21.64, .05, 16.9), .56, 4, -14),
           ((51.3, .05, 18.42), .78, 5, 8), ((42.9, .05, 18.40), .50, 4, 0), ((39.24, .05, 25.6), .50, 4, -14), ((20.7, .05, 33.64), .72, 5, 8), ((14.2, .05, 18.42), .60, 4, 0),
           ((41.6, .05, 32.04), .70, 5, 8), ((26.0, .05, 36.82), .55, 4, 0), ((34.0, .05, 21.62), .60, 4, 0)]
    for i, (at, s, n, lean) in enumerate(CRY):
        one = Set()
        way = [(dx, dz) for dx, dz in ((0, -1), (-1, 0), (1, 0)) if plan.rects(np.array([at[0] + dx * .4]), np.array([at[2] + dz * .4]))[0].min() > 0][0]
        crystals(at, s, 400 + i, one, n, lean, way)
        v = one.get()[0]
        far = -plan.rects(v[:, 0], v[:, 2])[0].min(1).min()
        go = np.array([way[0], 0, way[1]], F32) * max(0, far - .28)                 # crystals stand at the wall and never in the way
        k = 0
        for q, (v, nn, u, t) in enumerate(one.p):
            v = v + go
            free = (rock(v) > 0).mean()
            if q == 0 or free > .55:                                    # a side crystal that is mostly inside the rock would only show a splinter
                cry.add(v, nn, u, t - k)
            else:
                log('crystal %d.%d left out, %d%% free' % (i, q, free * 100))
            k += len(v)
            if q == 0 and free < .6:
                log('crystal %d is only %d%% free' % (i, free * 100))
    for name, s, m in (('stones', rocks, m_rock), ('lava', lava, m_lava), ('moss', moss, m_moss), ('crystals', cry, m_cry)):
        v, nn, u, t = s.get()
        g.node(name, root, mesh=g.mesh(name, [g.prim(v, nn, t, m, u)]))
        count[name] = len(t)
    p = os.path.join(OUT, 'hall.glb')
    g.save(p)
    log('hall', count, 'sum', sum(count.values()), os.path.getsize(p))
    return count


# ------------------------------------------------------------------ the entrance
def slope(P):
    x, y, z = P.T
    q = np.stack([x, 0 * x, z], 1)
    foot = -.42 - .16 * np.clip(np.abs(x) - 3.0, 0, 9) ** 1.15 * -.55 + .22 * noise(q, .45, 81)                      # the slope comes forward at both sides
    foot = np.where(np.abs(x) < 2, -.42 + (foot + .42) * step(1.0, 2.0, np.abs(x)), foot)
    b = (z - foot) + .42 * np.clip(y, -.5, 9)
    f = b * .88 - .34 * stones_in(P, 1.45, 85, .8) - .05 * stones_in(P, .6, 86)
    # a plump frame of stones round the mouth
    a = np.linspace(-8, 188, 12)
    for i, t in enumerate(np.radians(a)):
        r = .31 + .05 * np.sin(i * 2.4)
        c = (np.cos(t) * 1.10, .98 + np.sin(t) * 1.30, -.46 - .22 * np.sin(t).clip(0))
        f = smin(f, ellipsoid(P, c, (r * 1.05, r, r)), .07)
    for s in (-1, 1):
        f = smin(f, ellipsoid(P, (s * 1.16, .30, -.42), (.36, .48, .36)), .08)
    # the way in
    hole = smin(tube(P, [(0, 1.18, .4), (0, 1.18, -2.6)], [.80, .72]), box(P, (0, .55, -1.0), (.80, .70, 1.7), .12), .10)
    f = smax(f, -hole, .10)
    f = smax(f, -(-3.6 - z), .1) if False else f
    return f.astype(F32)


def entrance():
    g = Glb('build_hall.py')
    root = g.node('entrance')
    count = {}
    size = 1024
    x0, x1, z0, z1 = -9.6, 9.6, -3.4, 9.6
    res = size / (x1 - x0)
    img = np.zeros((size, size, 3), F32)
    jj, ii = np.meshgrid(np.arange(size), np.arange(size), indexing='ij')
    X, Z = x0 + (ii.ravel() + .5) / size * (x1 - x0), z0 + (jj.ravel() + .5) / size * (z1 - z0)
    half = np.array_split(np.arange(len(X)), 2)
    img[:] = np.concatenate(clay.pmap(lambda k: paint.outside_paint(X[half[k]], Z[half[k]]), 2, 2)).reshape(size, size, 3)
    t = g.image(png_bytes(img), 'ground')
    V = np.array([[x0, 0, z0], [x0, 0, z1], [x1, 0, z1], [x1, 0, z0]], F32)
    m = g.material('floor', tex=t, rough=.95)
    g.node('ground', root, mesh=g.mesh('ground', [g.prim(V, np.tile([0, 1, 0], (4, 1)).astype(F32), np.array([[0, 1, 2], [0, 2, 3]]), m, np.array([[0, 0], [0, 1], [1, 1], [1, 0]], F32))]))
    count['ground'] = 2
    sheet = g.image(png_bytes(paint.rock_sheet()), 'rock')
    for s in g.j['samplers']:
        s['wrapS'] = 10497
    m_rock = g.material('rock', tex=sheet, rough=.94)
    m_cry = g.material('crystal', tex=sheet, rough=.85, extra=dict(emissiveFactor=[.03, .20, .18]))
    m_moss = g.material('moss', tex=sheet, rough=.97)
    V, T = mesh(slope, (-9.6, -.15, -4.6), (9.6, 5.4, 3.6), .13 if FAST else .10)
    keep = (V[T][:, :, 1] > -.05).any(1) & (V[T][:, :, 2] > -4.4).any(1) & (V[T][:, :, 1] < 5.25).any(1) & (np.abs(V[T][:, :, 0]) < 9.5).any(1)
    V, T = compact(V, T[keep])
    (V, T), = thin([(V, T, 21000)])
    N = normal_of(slope, V)
    u = (V[:, 0] + .35 * V[:, 2]) / 8
    v = (.85 + np.clip(V[:, 1], 0, 3.2) * .70) / 6 * .85
    g.node('slope', root, mesh=g.mesh('slope', [g.prim(V, N, T, m_rock, np.stack([u, v], 1).astype(F32))]))
    count['slope'] = len(T)
    log('slope', len(T))
    rocks, moss, cry = Set(), Set(), Set()
    rg = np.random.default_rng(9)
    B = [(-2.5, .35, .52), (2.6, .45, .48), (-3.7, .75, .66), (3.9, .7, .60), (-1.95, .75, .26), (2.0, .85, .24), (5.4, 1.5, .72), (-5.6, 1.7, .78), (-6.6, 4.2, .55), (6.7, 4.6, .62), (5.0, 6.4, .40), (-5.0, 6.8, .46), (-4.5, 2.0, .30), (4.6, 2.2, .28), (-7.6, 7.0, .7), (7.9, 7.4, .66)]
    for i, (x, z, r) in enumerate(B):
        v, nn, t = boulder(r, 1 + i % 5, 19, 12)
        u = boulder_uv(v, r, i, .35)
        v, nn = put(v, nn, (x, .14 * r, z), rg.uniform(0, 360))
        rocks.add(v, nn, u, t)
        if i % 2 == 0 or r > .6:
            a, b, c, d = moss_clump(r * .62, 500 + i, 7)
            moss.add((a * [1, .6, 1] + [x - r * .15, r * .72, z - r * .05]).astype(F32), b, c, d)
    M = [(-3.0, 1.25, .34), (3.1, 1.35, .32), (-4.9, 1.0, .38), (4.7, .9, .36), (-6.2, 2.6, .42), (6.4, 2.9, .42), (-1.9, .45, .22), (1.85, .5, .22), (-7.4, 3.4, .5), (7.6, 3.6, .5), (-5.9, 5.6, .34), (6.0, 5.5, .32), (-3.6, 7.6, .34), (3.4, 7.8, .34)]
    for i, (x, z, r) in enumerate(M):
        a, b, c, d = moss_clump(r, 600 + i, 7)
        moss.add((a + [x, 0, z]).astype(F32), b, c, d)
    # grass: soft plump tufts, a handful of round blades each
    for i in range(46):
        s = -1 if i % 2 else 1
        x, z = s * rg.uniform(2.2, 8.6), rg.uniform(1.2, 8.4)
        if abs(x) < 3 and z < 5:
            x += s * 1.2
        for k in range(6):
            h, a = rg.uniform(.16, .30), k / 6 * 6.28 + rg.uniform(-.3, .3)
            V, T = ball(5, 4)
            V = V * [.035, h * .5, .035] + [0, h * .45, 0]
            R = clay.rot(24 * np.cos(a), 0, -24 * np.sin(a))
            V = (V @ R.T + [x + np.sin(a) * .05, 0, z + np.cos(a) * .05]).astype(F32)
            nn = unit(facenormals(V, T) + [0, .8, 0]).astype(F32)
            moss.add(V, nn, paint.ramp_uv(.35 + V[:, 1] * 1.5 + rg.uniform(-.06, .06), 2), T)
    # small cream flowers in little groups
    for i in range(15):
        s = -1 if i % 2 else 1
        x, z = s * rg.uniform(2.0, 6.6), rg.uniform(1.6, 6.2)
        for k in range(4):
            V, T = ball(10, 4)
            a = np.arctan2(V[:, 0], V[:, 2])
            q = rg.uniform(.050, .068)
            V = V * [1, .55, 1] * q * (1 + .20 * np.cos(5 * a) * np.hypot(V[:, 0], V[:, 2]))[:, None]
            N = facenormals(V.astype(F32), T)
            tone = .97 - .55 * step(.34, .10, np.hypot(V[:, 0], V[:, 2]) / q) * (V[:, 1] > 0)
            c = k * 1.57 + rg.uniform(-.4, .4)
            V = V @ clay.rot(18, 0, 0).T + [x + np.sin(c) * rg.uniform(.07, .20), rg.uniform(.07, .12), z + np.cos(c) * rg.uniform(.07, .20)]
            rocks.add(V.astype(F32), unit(N + [0, .5, 0]).astype(F32), paint.ramp_uv(tone, 1), T)
    crystals((-3.15, .05, .35), .62, 700, cry, 5, 6)
    crystals((3.35, .05, .30), .46, 701, cry, 4, -6)
    for name, s, m in (('stones', rocks, m_rock), ('moss', moss, m_moss), ('crystals', cry, m_cry)):
        v, nn, u, t = s.get()
        g.node(name, root, mesh=g.mesh(name, [g.prim(v, nn, t, m, u)]))
        count[name] = len(t)
    p = os.path.join(OUT, 'entrance.glb')
    g.save(p)
    log('entrance', count, 'sum', sum(count.values()), os.path.getsize(p))
    return count


if __name__ == '__main__':
    what = [a for a in sys.argv[1:] if not a.startswith('-')] or ['hall', 'entrance']
    c = {}
    if 'entrance' in what:
        c['entrance'] = entrance()
    if 'hall' in what:
        c['hall'] = hall()
    json.dump(lights(), open(os.path.join(OUT, 'lights.json'), 'w'), indent=1)
    for f in ('lava.gdshader', 'env.json'):
        if os.path.exists(os.path.join(HERE, f)):
            open(os.path.join(OUT, f), 'wb').write(open(os.path.join(HERE, f), 'rb').read())
    old = os.path.join(OUT, 'counts.json')
    a = json.load(open(old)) if os.path.exists(old) else {}
    a.update(c)
    json.dump(a, open(old, 'w'), indent=1)
    if not (FAST or HOLD):
        for f in sorted(os.listdir(OUT)):
            if f != 'counts.json':
                open(os.path.join(FINAL, '.new'), 'wb').write(open(os.path.join(OUT, f), 'rb').read())
                os.replace(os.path.join(FINAL, '.new'), os.path.join(FINAL, f))
    log('done')
