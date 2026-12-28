"""Builds the crystal hall and the mouth of the forest mine: python3 build_king_hall.py [--fast] [hall|entrance]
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


HIGH = dict(start=1.95, west=1.9, southwest=1.75, south=1.8, east=2.05, last=2.95, c_west=1.6, c_down=1.6, c_far=1.6, c_south=1.6, c_east=1.65, c_last=1.75)
HIGHS = np.array([HIGH[n] for n in NAMES], F32)
LOW = .17
CURTAINS = [(40.8, 6.18), (49.7, 6.12)]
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
    hi[:, k] = .20 + (hi[:, k] - .20) * step(17.2, 18.9, z)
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
    # last hall: two shallow niches for the crystal curtains, a round lip above each
    m = (z < 7.4) & (x > 38) & (x < 53)
    if m.any():
        Q, g = P[m], f[m]
        for fx, fz in CURTAINS:
            g = smax(g, -box(Q, (fx, 1.24, fz + .10), (.86, 1.16, .62), .34), .12)
            g = smin(g, tube(Q, [(fx - .80, 2.02, fz + .02), (fx - .30, 2.28, fz + .10), (fx + .30, 2.28, fz + .10), (fx + .80, 2.02, fz + .02)], [.20, .25, .25, .20], .1), .14)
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


def wall_uv(V, T, N, near=False, u=None):
    """Faces take the wall part of the sheet by height, tops the part that sinks into the dark by the way outwards."""
    H, So, W, dm, *_, dl = shape(V[:, 0], V[:, 2])
    rim = FOOT - .10 + LEAN * (1 - So) * H + .22
    out = np.clip((dm - rim) / np.maximum(W * .92 - rim, .2), 0, 1)
    out = np.minimum(out, step(2.8, 4.6, dl))         # round the last hall it stays light as far as the window reaches
    t = 3.4 - np.clip(H - V[:, 1], 0, 3.35) * step(rim + .25, rim - .05, dm) + out * 2.55
    t = t + (5.95 - t) * step(.02, -.42, V[:, 1]) * step(rim - .15, rim + .15, dm)              # the outer side is quite dark before it ends
    # places cut out of the back wall (the niches) count as face, not as top
    back = (V[:, 2] < 6.9) & (V[:, 2] > 4.6) & (V[:, 1] < 1.95) & (np.abs(V[:, 0] - 45.2) < 5.6) & (N[:, 2] > -.3)
    t = np.where(back, np.minimum(t, 3.4 - np.clip(H - V[:, 1], 0, 3.0)), t)
    if u is not None:                                               # corridors: from warm earth to cold rock
        return np.stack([np.clip(u, .015, .985), paint.band_v(t, True)], 1).astype(F32)
    return paint.rock_uv(V[:, 0] + V[:, 2], t, near)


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


def boulder_uv(V, r, seed, tone=0.0, near=False):
    a = np.arctan2(V[:, 0], V[:, 2] + 1e-6)
    return paint.rock_uv(seed * 2.96 % 8 + 2 + a * r, np.clip(V[:, 1] + .22 + tone, .05, 3.2), near)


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
        out.add((V + [np.cos(a) * d, q * .12, np.sin(a) * d]).astype(F32), N, paint.ramp_uv(t, paint.MOSS), T)
    return out.get()


def crystal(r, h, seed, row=paint.BLUE, hang=False, n=24):
    """A plump blunt crystal: six soft sides, light edges, a light tip. hang: it grows downwards from its foot."""
    pr = [(0, 1.0), (.10, 1.06), (.66, .96), (.80, .84), (.93, .46), (1.0, .12)]
    if h > r * 7:                                                   # long pipes keep a round tip of their own size
        e = 1.75 * r / h
        pr = [(0, .96), (.12, 1.0), (.5, 1.04), (1 - e, 1.0), (1 - e * .52, .86), (1 - e * .16, .48), (1.0, .12)]
    a = np.arange(n + 1) / n * 2 * np.pi + seed * 1.7
    hexa = np.minimum(1 / np.cos((np.mod(np.arange(n + 1) / n * 2 * np.pi, np.pi / 3)) - np.pi / 6) * .92, 1.03)
    V = np.concatenate([np.stack([np.sin(a) * hexa * r * q, np.full(n + 1, y * h), np.cos(a) * hexa * r * q], 1) for y, q in pr])
    edge = np.tile(np.arange(n + 1) % (n // 6) == 0, len(pr))
    i = np.arange(len(pr) - 1)[:, None] * (n + 1) + np.arange(n)[None]
    T = quads(np.stack([i, i + 1, i + n + 2, i + n + 1], -1).reshape(-1, 4))
    k = len(V)
    V = np.concatenate([V, [[0, h * 1.01, 0]]])
    e = (len(pr) - 1) * (n + 1)
    T = np.concatenate([T, np.stack([e + np.arange(n), e + 1 + np.arange(n), np.full(n, k)], 1)])
    y = V[:, 1] / h
    if hang:
        V = V * [-1, -1, 1]
    N = facenormals(V.astype(F32), T)
    t = .16 + .44 * y - .15 * N[:, 0] + .08 * N[:, 1] + .10 * N[:, 2] + .17 * np.r_[edge, True] * step(.02, .3, y)
    return V.astype(F32), N, paint.ramp_uv(t, row), T


def crystals(at, s, seed, out, n=5, toward=0.0, wall=(0, -1), rows=(paint.BLUE, paint.LILAC)):
    rg = np.random.default_rng(seed)
    for i in range(n):
        h = s * (1.0 if i == 0 else rg.uniform(.42, .72))
        V, N, uv, T = crystal(h * .22, h, seed + i, rows[0] if i in (0, 2, 4) else rows[1])
        a = rg.uniform(0, 6.28) if i else 0
        d = 0 if i == 0 else s * rg.uniform(.20, .34)
        R = clay.rot((rg.uniform(8, 26) * np.cos(a) if i else 4), 0, (-rg.uniform(8, 26) * np.sin(a) if i else toward))
        o = np.array([np.sin(a), np.cos(a)]) * d
        w = np.array(wall, float)
        o -= w * min(0, o @ w + .07)                     # side crystals stay beside the big one, not before it
        out.add((V @ R.T + np.asarray(at) + [o[0], -.05, o[1]]).astype(F32), (N @ R.T).astype(F32), uv, T)


def footing(at, s, seed, out, kind=False, away=(0, -1)):
    """Three round stones at the foot of a group of crystals, so that it grows out of the ground."""
    rg = np.random.default_rng(seed)
    side = np.array([-away[1], away[0]], float)
    for k, (u, w) in enumerate(((-.36, .10), (.05, -.16), (.38, .06))):
        r = s * rg.uniform(.135, .175) + .015
        V, N, T = boulder(r, 1 + (seed + k) % 5, 12, 8, .80, .10)
        uv = boulder_uv(V, r, seed + k, 1.3, kind)
        o = side * u * s + np.array(away, float) * w * s
        V, N = put(V, N, (at[0] + o[0], .02, at[2] + o[1]), rg.uniform(0, 360))
        out.add(V, N, uv, T)


def curtain(fx, fz, seed, out):
    """A still curtain of hanging blunt crystals in two rows. The tips hang in two soft swags, thick and thin ones side by side, light blue and lilac."""
    rg = np.random.default_rng(seed)
    for row, n in ((0, 7), (1, 6)):
        for i in range(n):
            u = (i - (n - 1) / 2) / ((n - 1) / 2)
            swag = np.abs(np.sin(np.pi * u)) ** .8
            low = (.42 + .62 * swag if row else .30 + .40 * (1 - swag)) + rg.uniform(-.09, .09)                      # how high its tip hangs
            r = rg.choice([.092, .118, .148]) * rg.uniform(.95, 1.05)
            head = 2.16 - .20 * abs(u) ** 1.5                                     # its top stays inside the round lip
            V, N, uv, T = crystal(r, head - low, seed + row * 20 + i, paint.LILAC if (i * 2 + row) % 3 == 0 or i % 5 == 1 else paint.BLUE, True)
            R = clay.rot(rg.uniform(-3, 2), 0, rg.uniform(-3, 3) + 2.5 * u)                                          # hangs a little askew
            x = u * (.62 if row else .70) + rg.uniform(-.045, .045)
            out.add((V @ R.T + [fx + x, head, fz + (.09 if row else -.10) + rg.uniform(-.03, .03)]).astype(F32), (N @ R.T).astype(F32), uv, T)
    for i, (u, w, h, r) in enumerate(((-.60, .02, .52, .115), (-.43, .10, .30, .090), (-.74, .13, .27, .085), (.58, .04, .40, .105), (.74, .10, .28, .085))):      # and two small groups that stand on the sill below
        V, N, uv, T = crystal(r, h, seed + 60 + i, paint.BLUE if i in (0, 4) else paint.LILAC, n=12)
        R = clay.rot(rg.uniform(-4, 6), 0, -9 * u)
        out.add((V @ R.T + [fx + u, .08, fz + w]).astype(F32), (N @ R.T).astype(F32), uv, T)


def flat_uv(V):
    return np.stack([V[:, 0] * .25, V[:, 2] * .25], 1).astype(F32)


def disc(c, r, n=36, dome=.0):
    a = np.arange(n) / n * 2 * np.pi
    V = np.concatenate([[[0, dome, 0]], np.stack([np.sin(a) * r * .6, np.full(n, dome * .7), np.cos(a) * r * .6], 1), np.stack([np.sin(a) * r, np.zeros(n), np.cos(a) * r], 1)]) + np.asarray(c)
    k = np.arange(n)
    j = (k + 1) % n
    T = np.concatenate([np.stack([0 * k, 1 + k, 1 + j], 1), quads(np.stack([1 + k, 1 + n + k, 1 + n + j, 1 + j], 1))])
    return V.astype(F32), np.tile([0, 1, 0], (len(V), 1)).astype(F32), flat_uv(V), T


def bed(c, r, rockset, cryset, seed, near=False):
    """A low bed of short blunt crystals with a raised ring of round stones, as large as the pools of the volcano."""
    c = np.asarray(c, float)
    V, N, _, T = disc(c + [0, .07, 0], r + .10, dome=.05)
    rockset.add(V, N, paint.ramp_uv(np.full(len(V), .16), paint.ROCK), T)
    rg = np.random.default_rng(seed)
    n = 11
    for i in range(n):
        a = i / n * 2 * np.pi + .15
        q = rg.uniform(.205, .25)
        V, N, T = boulder(q, seed + i % 4, 14, 9, .80, .10)
        yaw = np.degrees(a) + rg.uniform(-15, 15)
        uv = boulder_uv(V, q, seed + i, 1.35)
        V, N = put(V * [1.12, 1, .86], N, c + [np.sin(a) * (r + .10), .06, np.cos(a) * (r + .10)], yaw)
        rockset.add(V, N, uv, T)
    for ring_, (m, d, h0, h1) in enumerate(((1, 0, .46, .46), (5, .25, .29, .38), (8, .45, .17, .25))):
        for i in range(m):
            a = (i + .5 * ring_) / m * 2 * np.pi + rg.uniform(-.16, .16)
            h = rg.uniform(h0, h1)
            V, N, uv, T = crystal(rg.uniform(.095, .125) * (1.15 if ring_ == 0 else 1), h, seed + ring_ * 20 + i, paint.LILAC if (i + ring_) % 2 else paint.BLUE, n=12)
            R = clay.rot(np.cos(a) * 44 * d, 0, -np.sin(a) * 44 * d)
            cryset.add((V @ R.T + c + [np.sin(a) * d * r / .6, .06, np.cos(a) * d * r / .6]).astype(F32), (N @ R.T).astype(F32), uv, T)


def beam(a, b, r, seed, n=16, flat=1.0, tone=0.0, row=paint.WOOD):
    """A round beam of old wood with soft ends, from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    w = (b - a) / L
    u = np.cross(w, [0, 1, 0] if abs(w[1]) < .9 else [0, 0, 1])
    u /= np.linalg.norm(u)
    v = np.cross(w, u)                                               # in level beams v points up or down: flat presses them
    m = max(5, int(L / .22))
    s = np.r_[0, .10 * r, .32 * r, np.linspace(.75 * r, L - .75 * r, m), L - .32 * r, L - .10 * r, L]
    q = np.r_[.84, .94, 1.0, np.ones(m), 1.0, .94, .84]
    g = np.arange(n + 1) / n * 2 * np.pi
    S, G = np.meshgrid(s, g, indexing='ij')
    wob = 1 + .05 * noise(np.stack([S.ravel() * 1.4 + seed, np.cos(G.ravel()) * .8, np.sin(G.ravel()) * .8], 1), 1.0, seed) + .03 * noise(np.stack([S.ravel() * .3 + seed, np.cos(G.ravel()) * 3, np.sin(G.ravel()) * 3], 1), 1.0, seed + 1)
    rad = (r * q[:, None] * np.ones(n + 1)).ravel() * wob
    V = a + S.reshape(-1, 1) * w + (np.cos(G).reshape(-1, 1) * u + np.sin(G).reshape(-1, 1) * v * flat) * rad[:, None]
    k = np.arange(len(s) - 1)[:, None] * (n + 1) + np.arange(n)[None]
    T = quads(np.stack([k, k + 1, k + n + 2, k + n + 1], -1).reshape(-1, 4))
    A = V[T]
    mid = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    out = A.mean(1) - a - ((A.mean(1) - a) @ w)[:, None] * w
    if (mid * out).sum() < 0:
        T = T[:, ::-1]
    N = facenormals(V.astype(F32), T)
    grain = noise(np.stack([S.ravel() * .5 + seed * 3, np.cos(G.ravel()) * 2.4, np.sin(G.ravel()) * 2.4], 1), 1.0, seed + 2)
    t = .40 + tone + .20 * grain - .12 * N[:, 0] + .14 * N[:, 1]
    sets = [(V.astype(F32), N, paint.ramp_uv(t, row), T)]
    for e, way in ((0, -1), (len(s) - 1, 1)):                        # sawn ends: lighter, with a soft dome
        R = V[e * (n + 1):(e + 1) * (n + 1) - 1]
        c = R.mean(0)
        P = np.concatenate([[c + w * way * r * .10], c + (R - c) * .55 + w * way * r * .07, R])
        i = np.arange(n)
        j = (i + 1) % n
        F = np.concatenate([np.stack([0 * i, 1 + i, 1 + j], 1), quads(np.stack([1 + i, 1 + n + i, 1 + n + j, 1 + j], 1))])
        A = P[F]
        if (np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]) @ (w * way)).sum() < 0:
            F = F[:, ::-1]
        M = unit(np.tile(w * way, (len(P), 1)) + np.r_[[[0, 0, 0]], (P[1:] - c) / r * .25])
        sets.append((P.astype(F32), M.astype(F32), paint.ramp_uv(np.r_[.86, np.full(n, .66), np.full(n, .90)] + tone, row), F))
    o = Set()
    for q in sets:
        o.add(*q)
    return o.get()


def lantern(at, wood, glow, stone):
    """A plump mine lamp: round glass with warm light between a dark cap and a dark foot."""
    x, y, z = at
    for (sx, sy, sz), dy, st, row, tone in (((.105, .135, .105), 0, glow, paint.LAMP, None), ((.140, .062, .140), .135, stone, paint.WOOD, .12), ((.050, .050, .050), .20, stone, paint.WOOD, .20), ((.125, .048, .125), -.128, stone, paint.WOOD, .10)):
        V, T = ball(16, 10)
        N = unit(V / [sx, sy, sz])
        t = .72 + .20 * V[:, 1] if tone is None else tone + .14 * N[:, 1] - .10 * N[:, 0]
        st.add((V * [sx, sy, sz] + [x, y + dy, z]).astype(F32), N.astype(F32), paint.ramp_uv(t, row), T)


def fern(r, seed):
    """Seven soft fronds that arch outwards, each with round lobes at both edges."""
    rg = np.random.default_rng(seed)
    o = Set()
    n = 7
    for i in range(n):
        a = i / n * 2 * np.pi + rg.uniform(-.2, .2)
        L = r * rg.uniform(.85, 1.1)
        s = np.linspace(0, 1, 15)
        way = L * (1 - (1 - s) ** 1.35)
        hgt = L * (1.12 * s - 1.02 * s ** 2.2) * rg.uniform(.80, 1.0) + .02
        w = L * .235 * np.sin(np.pi * np.clip(s * .93 + .07, 0, 1)) ** .75 * (1 + .30 * np.cos(2 * np.pi * 4.67 * s))
        k = np.array([-1, -.55, 0, .55, 1])
        X = np.outer(w, k)
        Y = hgt[:, None] - np.abs(X) * .42 + .006
        P = np.stack([X, Y, np.outer(way, np.ones(5)) + np.abs(X) * .30], -1).reshape(-1, 3)
        q = np.arange(14)[:, None] * 5 + np.arange(4)[None]
        T = quads(np.stack([q, q + 5, q + 6, q + 1], -1).reshape(-1, 4))
        A = P[T]
        if np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])[:, 1].sum() < 0:
            T = T[:, ::-1]
        N = unit(facenormals(P.astype(F32), T) + [0, .35, 0])
        t = np.tile(.26 + .24 * np.abs(k), 15) + .20 * np.repeat(s, 5) + rg.uniform(-.06, .06)
        P, N = put(P, N, (0, 0, 0), np.degrees(a))
        o.add(P, N, paint.ramp_uv(t - .10 * N[:, 0], paint.MOSS), T)
    return o.get()


def moss_cap(V, N, T, seed, thr=.55, thick=.035, size=2.2):
    """Moss that lies on a stone: a thin plump skin over the places that look up; its edge sinks into the stone."""
    g = N[:, 1] + .42 * noise(V * size + seed, 1.0, seed) + .16 * noise(V * size * 2.6, 1.0, seed + 1) - thr
    P = V + N * (thick * (1.5 * step(-.10, .34, g) - .5) + .012 * noise(V * size * 4, 1.0, seed + 2))[:, None]
    F = T[(g[T] > -.10).any(1)]
    if len(F) == 0:
        return None
    M = facenormals(P.astype(F32), F)
    t = .46 + .24 * step(0, .4, g) + .16 * noise(V * size * 3, 1.0, seed + 3) - .10 * M[:, 0] + .08 * M[:, 1]
    P, F = compact(np.c_[P, M, t], F)
    return P[:, :3].astype(F32), P[:, 3:6].astype(F32), paint.ramp_uv(P[:, 6], paint.MOSS), F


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
        img = np.zeros((size, size, 3), F32) + paint.srgb('625f6f')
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
        L.append(dict(scene=scene + '_king', at=[round(float(v), 2) for v in at], color=color, energy=energy, range=rng, kind=kind))
    BLUE, LILAC, WHITE, WARM = 'b2dcff', 'd2c0ff', 'f6f0fa', 'ffc27a'
    add('hall', (40.8, 1.3, 7.7), BLUE, 1.5, 4.2, 'crystal')
    add('hall', (49.7, 1.2, 7.2), LILAC, 1.5, 4.2, 'crystal')
    add('hall', (45.2, 3.6, 10.8), WHITE, 1.6, 7.5, 'crystal')
    add('hall', (39.9, .9, 12.7), LILAC, .7, 2.4, 'crystal')
    add('hall', (45.2, 1.9, 16.4), 'e8dcff', 1.3, 4.0, 'crystal')
    add('hall', (25.6, 2.6, 23.6), 'fff0c8', 2.6, 5.5, 'exit')
    add('hall', (23.0, 2.2, 16.8), 'ffdcae', 1.4, 5.0, 'lamp')
    add('hall', (30.2, 1.35, 21.75), WARM, 2.0, 3.8, 'lamp')
    add('hall', (36.4, 2.0, 22.6), WHITE, 1.4, 5.0, 'crystal')
    add('hall', (42.4, 2.3, 21.6), WHITE, 1.6, 5.5, 'crystal')
    add('hall', (49.0, 2.3, 23.6), WHITE, 1.6, 5.5, 'crystal')
    add('hall', (51.0, .9, 19.2), BLUE, 1.0, 2.8, 'crystal')
    add('hall', (19.0, 1.9, 22.6), 'f6e2d0', 1.2, 4.2, 'crystal')
    add('hall', (8.8, 1.2, 20.4), BLUE, 1.5, 4.4, 'crystal')
    add('hall', (13.0, 2.4, 23.6), WHITE, 1.6, 6.0, 'crystal')
    add('hall', (13.2, 1.9, 30.8), WHITE, 1.2, 4.0, 'crystal')
    add('hall', (10.4, 1.2, 35.6), LILAC, 1.5, 4.4, 'crystal')
    add('hall', (17.0, 2.4, 38.4), WHITE, 1.6, 6.0, 'crystal')
    add('hall', (20.6, .9, 34.4), BLUE, .9, 2.6, 'crystal')
    add('hall', (26.4, 1.9, 38.0), WHITE, 1.3, 4.5, 'crystal')
    add('hall', (32.8, 1.2, 34.0), BLUE, 1.5, 4.4, 'crystal')
    add('hall', (37.4, 2.4, 38.0), WHITE, 1.6, 6.5, 'crystal')
    add('hall', (36.4, 1.9, 28.6), WHITE, 1.2, 4.2, 'crystal')
    add('entrance', (0, .60, -2.4), '8fc4ff', 1.5, 2.3, 'crystal')
    add('entrance', (0, 1.0, -1.0), 'a8c8ff', .5, 1.9, 'crystal')
    return L


def materials(g, sheet):
    for s in g.j['samplers']:
        s['wrapS'] = 10497
    own = lambda e: dict(emissiveTexture=dict(index=sheet), emissiveFactor=[e, e, e])
    return dict(rock=g.material('rock', tex=sheet, rough=.94), crystal=g.material('crystal', tex=sheet, rough=.85, extra=own(.34)), moss=g.material('moss', tex=sheet, rough=.97, two_sided=True),
                wood=g.material('wood', tex=sheet, rough=.93), lamp=g.material('lamp', tex=sheet, rough=.9, extra=own(1.0)))


# ------------------------------------------------------------------ the hall
def hall():
    g = Glb('build_king_hall.py')
    root = g.node('hall')
    count = {}
    count['floor'] = floors(g, root)
    M = materials(g, g.image(png_bytes(paint.rock_sheet()), 'rock'))
    m_rock = M['rock']

    h = .15 if FAST else .105
    lo, hi = np.array([4.0, -.20 - 7 * h, 2.8]), np.array([55.2, 3.75, 46.0])
    shape(np.zeros(1), np.zeros(1))
    V, T = mesh(rock, lo, hi, h)
    log('walls', len(T))
    V, T = compact(V, T[(V[T][:, :, 1] > UNDER).any(1)])
    (V, T), = thin([(V, T, 60000 if FAST else 108000)])
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    T = T[np.linalg.norm(fn, axis=1) > 1e-7]
    V, T, N = unfold(rock, V, T)
    uv = wall_uv(V, T, N)
    c = V[T].mean(1)
    own = plan.rects(c[:, 0], c[:, 2])[0].argmin(1)
    for i, n in enumerate(NAMES):
        k = own == i
        if not k.any():
            continue
        u = uv
        if n == 'start':
            u = wall_uv(V, T, N, True)
        elif n in ('c_west', 'c_east'):                                # warm where they leave the first room, cold before the next one
            far = (21.6 - V[:, 0]) / 4.8 if n == 'c_west' else (V[:, 0] - 30.4) / 8.8
            u = wall_uv(V, T, N, True, paint.WARM + (1 - paint.WARM) * np.clip(far, 0, 1))
        v, nn, u, t = corners(V, T[k], N, u[T[k]].reshape(-1, 2))
        g.node('walls_' + n, root, mesh=g.mesh('walls_' + n, [g.prim(v, nn, t, m_rock, u)]))
    # one dark sheet under everything: the rock ends below it, so the window never shows an edge of the rock or the empty background.
    # Its normals look the same way as the dark fronts, so that both take the same light
    v = np.array([[-30, UNDER, -30], [-30, UNDER, 80], [90, UNDER, 80], [90, UNDER, -30]], F32)
    g.node('under', root, mesh=g.mesh('under', [g.prim(v, np.tile([0, .34, .94], (4, 1)).astype(F32), np.array([[0, 1, 2], [0, 2, 3]]), m_rock, np.tile([.5, paint.band_v(5.95)], (4, 1)).astype(F32))]))
    count['walls'] = len(T)
    log('walls thinned', len(T))

    rocks, moss, cry, wood, lamp, iron = (Set() for _ in range(6))
    # gate posts, each with a small crystal on the forehead
    for name, x, side in (('gate_left', 43.50, 1), ('gate_right', 46.90, -1)):
        f, dark = gate_post(side)
        v, t = mesh(f, (-.62, -.08, -.55), (.62, 1.50, .62), .019 if not FAST else .03, 1)
        (v, t), = thin([(v, t, 10500, np.abs(f(v, True)) < .040)])
        o, nn = dark(v)
        tone = .10 + .56 * o + noise(v, 3, 5) * .05 + .10 * np.clip(nn[:, 1], 0, 1) - .10 * nn[:, 0] * side
        tone = tone * (.6 + .4 * step(0, .35, v[:, 1]))
        g.node(name, root, mesh=g.mesh(name, [g.prim(v, nn, t, m_rock, paint.ramp_uv(tone, paint.STONE))]), translation=[x, 0, 15.40], scale=[1.12, 1.12, 1.12])
        count[name] = len(t)
        R = clay.rot(-27, 0, 0)
        for dx, r_, h_, lean, row in ((0, .062, .185, 0, paint.LILAC), (-.062, .040, .105, 22, paint.BLUE), (.062, .040, .105, -22, paint.BLUE)):
            v, nn, u, t = crystal(r_, h_, int(20 + dx * 100), row, n=12)
            q = (clay.rot(38, 0, 0) @ clay.rot(0, 0, lean))
            v, nn = v @ q.T + [dx, .285 - abs(dx) * .3, .165], nn @ q.T
            cry.add(((v @ R.T + [0, .86, .02]) * 1.12 + [x, 0, 15.40]).astype(F32), (nn @ R.T).astype(F32), u, t)

    v, t = mesh(wall_face, (-1.4, -1.15, -.55), (1.4, 1.15, .62), .028 if not FAST else .045, 1)
    keep = (v[t][:, :, 2] > -.12).all(1)
    v, t = compact(v, t[keep])
    (v, t), = thin([(v, t, 9000, np.abs(wall_face(v, True)) < .045)])
    nn = clay.normals(wall_face, v, .008)
    o = step(-.025, .035, wall_face(v, True))
    tone = .30 + .32 * o + noise(v, 2.2, 5) * .05 + noise(v, 6, 6) * .02 + .05 * nn[:, 1] - .05 * nn[:, 0]
    g.node('wall_face', root, mesh=g.mesh('wall_face', [g.prim(v, nn, t, m_rock, paint.ramp_uv(tone, paint.ROCK))]), translation=list(FACE))
    count['wall_face'] = len(t)

    for i, (tx, tz) in enumerate(plan.POOLS):
        bed((tx * .8, 0, tz * .8), .60, rocks, cry, 20 + i * 100)
    for i, (fx, fz) in enumerate(CURTAINS):
        curtain(fx, fz, 900 + i * 100, cry)
    rg = np.random.default_rng(3)
    # round boulders in the corners of the rooms, with a smaller one beside them. Simm's middle stays 0.18 m from both edges there, so nobody bumps into them
    for i, n in enumerate(plan.ROOMS):
        x0, z0, x1, z1 = RECT[i]
        near = n == 'start'
        for k, (cx, cz, sx, sz) in enumerate(((x0, z0, -1, -1), (x1, z0, 1, -1), (x0, z1, -1, 1), (x1, z1, 1, 1))):
            low = sz > 0
            q = rg.uniform(.29, .33) if low else rg.uniform(.36, .43)
            v, nn, t = boulder(q, 1 + (i * 4 + k) % 5, 22, 15, .80 if low else .95)
            u = boulder_uv(v, q, i * 4 + k, 1.7, near)
            v, nn = put(v, nn, (cx + sx * .10, .16 * q, cz + sz * .10), rg.uniform(0, 360))
            rocks.add(v, nn, u, t)
            if near:
                cap = moss_cap((v - [cx + sx * .10, .16 * q, cz + sz * .10]) / q, nn, t, 40 + k, .5, .09, 1.6)
                if cap:
                    moss.add((cap[0] * q + [cx + sx * .10, .16 * q, cz + sz * .10]).astype(F32), *cap[1:])
            q2 = rg.uniform(.15, .20)
            v, nn, t = boulder(q2, 1 + (i + k) % 5, 14, 9)
            u = boulder_uv(v, q2, i + k, 1.7, near)
            v, nn = put(v, nn, (cx - sx * (q + .06), .02, cz + sz * .06), rg.uniform(0, 360))
            rocks.add(v, nn, u, t)
    # moss and ferns near the way in, thinner further inside
    MOSS = [(24.55, 25.05, .32), (26.75, 25.02, .30), (28.0, 25.0, .28), (22.0, 24.95, .26), (21.45, 20.95, .28), (30.62, 24.6, .24), (21.42, 17.4, .22),
            (30.55, 19.2, .26), (30.55, 16.6, .22), (23.4, 14.2, .24), (28.8, 14.2, .20), (32.6, 24.2, .22), (35.6, 24.2, .18), (20.0, 24.2, .22), (18.2, 24.2, .18)]
    for i, (x, z, r) in enumerate(MOSS):
        v, nn, u, t = moss_clump(r, 200 + i)
        moss.add((v + [x, .08 if z > 24 else .0, z]).astype(F32), nn, u, t)
    FERN = [(23.35, 25.02, .40), (29.2, 24.90, .34), (21.50, 19.7, .42), (30.52, 17.9, .44), (30.50, 20.5, .36), (22.6, 14.36, .40), (29.4, 14.34, .42), (31.6, 21.46, .32), (20.6, 21.46, .32), (21.46, 16.0, .34), (33.8, 24.20, .28)]
    for i, (x, z, r) in enumerate(FERN):
        v, nn, u, t = fern(r, 300 + i)
        moss.add((v + [x, .16 if z > 24 else .02, z]).astype(F32), nn, u, t)
    # old mine timber in the first rooms: it leans on the walls, nothing stands in the way
    k = 0
    for x0, x1, z, y in ((24.7, 27.5, 14.30, 1.72), (33.3, 35.7, 21.46, 1.42), (17.7, 19.7, 21.46, 1.42)):
        for x, s in ((x0, 1), (x1, -1)):
            wood.add(*beam((x - s * .05, -.08, z + .13), (x, y, z - .03), .125, 700 + k))
            wood.add(*beam((x + s * .06, y - .46, z + .03), (x + s * .46, y - .04, z - .02), .062, 720 + k, 12))
            k += 1
        wood.add(*beam((x0 - .34, y + .10, z - .02), (x1 + .34, y + .13, z - .02), .145, 740 + k))
    # one piece of the old cart track along the west wall of the first room
    for i in range(9):
        z = 15.74 + i * .49
        wood.add(*beam((21.93 + .03 * (i % 3), -.020, z), (23.05 - .03 * (i % 2), -.020, z + .04 * (i % 2) - .02), .150, 760 + i, 12, .36, -.20))
    for x in (22.25, 22.75):
        iron.add(*beam((x, .056, 15.50), (x, .056, 19.90), .036, 790, 10, 1.0, -.34))
    # the lamp shows the way on: it hangs from a post at the corner where the corridor to the east begins
    wood.add(*beam((30.72, -.05, 21.30), (30.66, 1.86, 21.28), .105, 800))
    wood.add(*beam((30.80, 1.70, 21.26), (30.16, 1.76, 21.44), .062, 801, 12))
    iron.add(*beam((30.24, 1.74, 21.42), (30.24, 1.52, 21.42), .016, 802, 8, 1.0, -.25))
    lantern((30.24, 1.34, 21.42), wood, lamp, iron)

    CRY = [((43.02, .05, 6.40), .60, 4, 6), ((47.55, .05, 6.40), .66, 5, -6), ((39.22, .05, 12.6), .78, 5, -16), ((51.18, .05, 12.9), .72, 5, 16), ((26.1, .05, 14.42), .74, 5, 4),
           ((51.3, .05, 18.42), .84, 5, 8), ((42.9, .05, 18.40), .60, 4, 0), ((39.24, .05, 25.6), .56, 4, -14), ((20.7, .05, 33.64), .78, 5, 8), ((14.2, .05, 18.42), .70, 5, 0),
           ((41.6, .05, 32.04), .76, 5, 8), ((26.0, .05, 36.82), .60, 4, 0), ((37.4, .05, 21.62), .60, 4, 0), ((7.24, .05, 26.0), .62, 4, -14), ((34.2, .05, 32.04), .56, 4, 0), ((9.8, .05, 33.64), .60, 4, 0), ((52.0, .05, 24.4), .62, 4, 14)]
    for i, (at, s, n, lean) in enumerate(CRY):
        one = Set()
        way = [(dx, dz) for dx, dz in ((0, -1), (-1, 0), (1, 0)) if plan.rects(np.array([at[0] + dx * .4]), np.array([at[2] + dz * .4]))[0].min() > 0][0]
        crystals(at, s, 400 + i, one, n, lean, way, (paint.LILAC, paint.BLUE) if i % 2 else (paint.BLUE, paint.LILAC))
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
        go = max(0, far - .28)
        footing((at[0] + way[0] * go, 0, at[2] + way[1] * go), s, 450 + i, rocks, i == 4, way)
    for name, s, m in (('stones', rocks, 'rock'), ('moss', moss, 'moss'), ('crystals', cry, 'crystal'), ('timber', wood, 'wood'), ('iron', iron, 'rock'), ('lamp', lamp, 'lamp')):
        v, nn, u, t = s.get()
        g.node(name, root, mesh=g.mesh(name, [g.prim(v, nn, t, M[m], u)]))
        count[name] = len(t)
    p = os.path.join(OUT, 'hall_king.glb')
    g.save(p)
    log('hall', count, 'sum', sum(count.values()), os.path.getsize(p))
    return count


# ------------------------------------------------------------------ the mouth of the mine
def slope(P):
    x, y, z = P.T
    q = np.stack([x, 0 * x, z], 1)
    foot = -.42 - .16 * np.clip(np.abs(x) - 3.0, 0, 9) ** 1.15 * -.55 + .22 * noise(q, .45, 81)                      # the hill comes forward at both sides
    foot = np.where(np.abs(x) < 2, -.42 + (foot + .42) * step(1.0, 2.0, np.abs(x)), foot)
    b = (z - foot) + .50 * np.clip(y, -.5, 9)
    f = b * .88 - .46 * lumps(P, 1.60, 85, .72) - .05 * lumps(P, .65, 86)
    f = smin(f, tube(P, [(-1.7, 2.45, -1.25), (0, 2.86, -.98), (1.7, 2.45, -1.25)], [.50, .58, .50], .1), .30)            # a brow over the beams
    for s in (-1, 1):
        f = smin(f, ellipsoid(P, (s * 1.52, .24, -.30), (.40, .42, .36)), .10)
    # the way in
    hole = smin(tube(P, [(0, 1.18, .6), (0, 1.18, -2.8)], [.86, .74]), box(P, (0, .55, -1.0), (.84, .70, 1.8), .12), .10)
    return smax(f, -hole, .10).astype(F32)


def pine(h, seed, n=5):
    """A short plump pine after the painting: tiers of soft boughs like mittens that hang a little, dark inside, light at their ends."""
    rg = np.random.default_rng(seed)
    legs = []
    for i in range(n):
        s = i / (n - 1)
        y = h * (.30 + .50 * s ** .95)
        R = h * (.39 * (1 - s) ** .80 + .100)
        m = [10, 9, 8, 6, 5][i]
        q = h * (.062 - .024 * s)
        for k in range(m):
            a = (k + .5 * (i % 2)) / m * 2 * np.pi + rg.uniform(-.10, .10)
            L = R * rg.uniform(.93, 1.05)
            drop = h * (.120 - .050 * s) * rg.uniform(.9, 1.15)
            for da, l, w in ((0, 1.0, 1.0), (-.23, .84, .80), (.23, .84, .80)):
                d = np.array([np.sin(a + da), 0, np.cos(a + da)])
                legs.append(([np.array([0, y + h * .050, 0]) + d * L * .08, np.array([0, y - drop * .35, 0]) + d * L * l * .58, np.array([0, y - drop, 0]) + d * L * l], [q * .8, q * 1.15 * w, q * .98 * w]))

    def f(P):
        r = np.full(len(P), 9, F32)
        for pts, rad in legs:
            c = np.mean(pts, 0)
            near = np.linalg.norm(P - c, axis=1) < h * .42
            if near.any():
                r[near] = smin(r[near], tube(P[near], [tuple(p) for p in pts], rad), h * .020)
        r = smin(r, cone(P, (0, h * .84, 0), (0, h * .985, 0), h * .062, h * .018), .02)
        r = smin(r, cone(P, (0, h * .20, 0), (0, h * .86, 0), h * .16, h * .03), .02)
        return r.astype(F32)

    def trunk(P):
        r = tube(P, [(0, -.1, 0), (0, h * .10, 0), (0, h * .30, 0)], [h * .068, h * .050, h * .046], .03)
        for k in range(5):
            a = k / 5 * 6.283 + .3
            r = smin(r, tube(P, [(0, h * .055, 0), (np.sin(a) * h * .10, -.01, np.cos(a) * h * .10)], [h * .030, h * .020]), .03)
        return r.astype(F32)
    e = h * (.022 if FAST else .0145)
    v, t = mesh(f, (-h * .60, h * .06, -h * .60), (h * .60, h * 1.04, h * .60), e, 2)
    w, s = mesh(trunk, (-h * .16, -.08, -h * .16), (h * .16, h * .30, h * .16), e, 1)
    (v, t), (w, s) = thin([(v, t, 4600), (w, s, 360)])
    N, M = normal_of(f, v, .012), normal_of(trunk, w, .012)
    lay = np.hypot(v[:, 0], v[:, 2]) / (h * (.40 * (1 - np.clip((v[:, 1] / h - .20) / .58, 0, 1)) ** .80 + .095))
    tone = .02 + .50 * step(.40, 1.05, lay) + .20 * np.clip(N[:, 1], -.4, 1) - .13 * N[:, 0] + .06 * noise(v, 5, seed) + .10 * step(.7, 1, v[:, 1] / h)
    bark = .30 + .14 * noise(w * [1, .3, 1], 9, seed) - .14 * M[:, 0]
    return (v, N, paint.ramp_uv(tone, paint.PINE), t), (w, M, paint.ramp_uv(bark, paint.WOOD), s)


def entrance():
    g = Glb('build_king_hall.py')
    root = g.node('entrance')
    count = {}
    # one sheet: above the ground, below it the hill seen from the front
    size, rows = 1024, 694
    x0, x1, z0, z1, top = -9.6, 9.6, -3.4, 9.6, 5.6
    img = np.zeros((size, size, 3), F32)
    jj, ii = np.meshgrid(np.arange(rows + 6), np.arange(size), indexing='ij')
    X, Z = x0 + (ii.ravel() + .5) / size * (x1 - x0), z0 + (jj.ravel() + .5) / rows * (z1 - z0)
    half = np.array_split(np.arange(len(X)), 2)
    img[:rows + 6] = np.concatenate(clay.pmap(lambda k: paint.outside_paint(X[half[k]], Z[half[k]]), 2, 2)).reshape(rows + 6, size, 3)
    V, T = mesh(slope, (-9.6, -.15, -4.6), (9.6, 5.4, 3.6), .13 if FAST else .10)
    keep = (V[T][:, :, 1] > -.05).any(1) & (V[T][:, :, 2] > -4.4).any(1) & (V[T][:, :, 1] < 5.25).any(1) & (np.abs(V[T][:, :, 0]) < 9.5).any(1)
    V, T = compact(V, T[keep])
    (V, T), = thin([(V, T, 12200)])
    V, T, N = unfold(slope, V, T)
    # paint of the hill: march from the front to the clay at every fourth place, then paint with its slope
    b0 = 712
    hh = size - b0
    gx, gy = np.meshgrid(np.linspace(x0, x1, 257), np.linspace(0, top, 79))
    Q = np.stack([gx.ravel(), gy.ravel(), np.full(gx.size, 3.4)], 1).astype(F32)
    for _ in range(26):
        Q[:, 2] -= np.clip(slope(Q), -.2, .6) * .9
        Q[:, 2] = np.maximum(Q[:, 2], -4)
    up = clay.normals(slope, Q, .05)[:, 1].reshape(gx.shape)
    full = lumps(Q, 1.60, 85, .72).reshape(gx.shape)
    deep = step(-1.0, -1.7, Q[:, 2]).reshape(gx.shape) * step(1.25, .95, np.abs(gx)) * step(2.3, 2.0, gy)
    jj, ii = np.meshgrid(np.arange(hh), np.arange(size), indexing='ij')
    hx, hy = x0 + (ii.ravel() + .5) / size * (x1 - x0), (jj.ravel() + .5) / hh * top

    def pick(A):
        a, b = np.clip((hx - x0) / (x1 - x0) * 256, 0, 255.999), np.clip(hy / top * 78, 0, 77.999)
        i, j = a.astype(int), b.astype(int)
        a, b = a - i, b - j
        return ((A[j, i] * (1 - a) + A[j, i + 1] * a) * (1 - b) + (A[j + 1, i] * (1 - a) + A[j + 1, i + 1] * a) * b).astype(F32)
    img[b0:] = paint.hill_paint(hx, hy, pick(up), pick(deep), pick(full)).reshape(hh, size, 3)
    img[rows + 6:b0] = img[b0]
    t = g.image(png_bytes(img), 'ground')
    m = g.material('floor', tex=t, rough=.95)
    G = np.array([[x0, 0, z0], [x0, 0, z1], [x1, 0, z1], [x1, 0, z0]], F32)
    r = rows / size
    g.node('ground', root, mesh=g.mesh('ground', [g.prim(G, np.tile([0, 1, 0], (4, 1)).astype(F32), np.array([[0, 1, 2], [0, 2, 3]]), m, np.array([[0, 0], [0, r], [1, r], [1, 0]], F32))]))
    count['ground'] = 2
    M = materials(g, g.image(png_bytes(paint.rock_sheet()), 'rock'))
    m_hill = g.material('rock', tex=t, rough=.95)
    u = (V[:, 0] - x0) / (x1 - x0)
    v = (b0 + 1.5 + np.clip(V[:, 1] / top, 0, 1) * (hh - 3)) / size
    g.node('slope', root, mesh=g.mesh('slope', [g.prim(V, N, T, m_hill, np.stack([u, v], 1).astype(F32))]))
    count['slope'] = len(T)
    log('slope', len(T))
    rocks, moss, cry, wood, trees = (Set() for _ in range(5))
    # the frame of round beams round the mouth
    for s in (-1, 1):
        wood.add(*beam((s * 1.06, -.10, -.02), (s * .99, 2.26, -.34), .175, 810 + s, 18))
        wood.add(*beam((s * .98, 1.62, -.16), (s * .52, 2.20, -.26), .085, 820 + s, 12))
        wood.add(*beam((s * .92, -.10, -1.35), (s * .90, 2.02, -1.40), .13, 830 + s, 14))
    wood.add(*beam((-1.46, 2.38, -.30), (1.46, 2.42, -.30), .195, 840, 20))
    wood.add(*beam((-1.05, 2.02, -1.40), (1.05, 2.02, -1.40), .13, 841, 14))
    rg = np.random.default_rng(9)
    B = [(-2.5, .35, .52), (2.6, .45, .48), (-3.7, .75, .66), (3.9, .7, .60), (-1.95, .75, .26), (2.0, .85, .24), (-6.6, 4.2, .55), (6.7, 4.6, .62), (5.0, 6.4, .40), (-5.0, 6.8, .46), (-4.5, 2.0, .30), (4.6, 2.2, .28), (-7.6, 7.0, .7), (7.9, 7.4, .66)]
    for i, (x, z, r) in enumerate(B):
        v, nn, t = boulder(r, 1 + i % 5, 20, 13, .82)
        u = boulder_uv(v, r, i, 1.5, 'forest')
        v, nn = put(v, nn, (x, .14 * r, z), rg.uniform(0, 360))
        rocks.add(v, nn, u, t)
        cap = moss_cap((v - [x, .14 * r, z]) / r, nn, t, 60 + i, .46, .075, 1.5)
        if cap:
            moss.add((cap[0] * r + [x, .14 * r, z]).astype(F32), *cap[1:])
    MO = [(-3.0, 1.25, .34), (3.1, 1.35, .32), (-6.2, 2.6, .42), (6.4, 2.9, .42), (-7.4, 3.4, .5), (7.6, 3.6, .5), (-5.9, 5.6, .34), (6.0, 5.5, .32), (-3.6, 7.6, .34), (3.4, 7.8, .34)]
    for i, (x, z, r) in enumerate(MO):
        a, b, c, d = moss_clump(r, 600 + i, 4)
        moss.add((a + [x, 0, z]).astype(F32), b, c, d)
    for i, (x, z, r) in enumerate([(-1.72, 1.0, .34), (1.80, 1.15, .32), (-3.2, .2, .46), (3.35, .15, .44), (-6.9, 1.6, .48), (6.9, 1.7, .48)]):
        a, b, c, d = fern(r, 640 + i)
        moss.add((a + [x, .02, z]).astype(F32), b, c, d)
    for x, z, h, seed in ((-5.55, .85, 2.70, 21), (5.50, .90, 2.40, 22)):
        (v, nn, u, t), (w, mm, uu, tt) = pine(h, seed)
        trees.add((v + [x, 0, z]).astype(F32), nn, u, t)
        wood.add((w + [x, 0, z]).astype(F32), mm, uu, tt)
    log('pines')
    # grass: soft plump tufts, a handful of round blades each
    for i in range(38):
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
            moss.add(V, nn, paint.ramp_uv(.35 + V[:, 1] * 1.5 + rg.uniform(-.06, .06), paint.MOSS), T)
    # small white and lilac flowers in little groups
    for i in range(15):
        s = -1 if i % 2 else 1
        x, z = s * rg.uniform(2.0, 6.6), rg.uniform(1.8, 6.2)
        for k in range(4):
            V, T = ball(10, 3)
            a = np.arctan2(V[:, 0], V[:, 2])
            q = rg.uniform(.050, .068)
            V = V * [1, .55, 1] * q * (1 + .20 * np.cos(5 * a) * np.hypot(V[:, 0], V[:, 2]))[:, None]
            N = facenormals(V.astype(F32), T)
            c = k * 1.57 + rg.uniform(-.4, .4)
            tone = (.62 if i % 3 == 0 else .97) - .45 * step(.34, .10, np.hypot(V[:, 0], V[:, 2]) / q) * (V[:, 1] > 0)
            V = V @ clay.rot(18, 0, 0).T + [x + np.sin(c) * rg.uniform(.07, .20), rg.uniform(.07, .12), z + np.cos(c) * rg.uniform(.07, .20)]
            rocks.add(V.astype(F32), unit(N + [0, .5, 0]).astype(F32), paint.ramp_uv(tone, paint.LILAC if i % 3 == 0 else paint.STONE), T)
    crystals((-3.15, .05, .35), .62, 700, cry, 5, 6)
    crystals((3.35, .05, .30), .46, 701, cry, 4, -6, rows=(paint.LILAC, paint.BLUE))
    crystals((-1.46, .03, .24), .40, 702, cry, 3, 5)                                    # at the feet of the frame, beside the way
    crystals((1.48, .03, .22), .36, 703, cry, 3, -5, rows=(paint.LILAC, paint.BLUE))
    for i, (x, z, r) in enumerate(((-3.15, .35, .62), (3.35, .30, .46), (-1.46, .24, .40), (1.48, .22, .36))):
        footing((x, 0, z), r, 710 + i, rocks, 'forest')
    for name, s, m in (('stones', rocks, 'rock'), ('moss', moss, 'moss'), ('crystals', cry, 'crystal'), ('timber', wood, 'wood'), ('pines', trees, 'moss')):
        v, nn, u, t = s.get()
        g.node(name, root, mesh=g.mesh(name, [g.prim(v, nn, t, M[m], u)]))
        count[name] = len(t)
    p = os.path.join(OUT, 'entrance_king.glb')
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
    json.dump(lights(), open(os.path.join(OUT, 'lights_king.json'), 'w'), indent=1)
    open(os.path.join(OUT, 'env_king.json'), 'wb').write(open(os.path.join(HERE, 'env_king.json'), 'rb').read())
    if not (FAST or HOLD):
        for f in ('hall_king.glb', 'entrance_king.glb', 'lights_king.json', 'env_king.json'):
            if os.path.exists(os.path.join(OUT, f)):
                open(os.path.join(FINAL, '.new'), 'wb').write(open(os.path.join(OUT, f), 'rb').read())
                os.replace(os.path.join(FINAL, '.new'), os.path.join(FINAL, f))
    log('done')
