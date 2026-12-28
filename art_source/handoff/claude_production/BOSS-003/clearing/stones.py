"""The two post stones and the overgrown stone ring of the clearing: written into out/grove/stones.glb"""
import os
import subprocess
import tempfile
import numpy as np
import clay
from clay import smin, smax, step, noise, Glb, png_bytes, ellipsoid, box, tube, hexc

HERE = os.path.dirname(os.path.abspath(__file__))
F32 = np.float32
# dark, middle, light of each tone ramp: stone, moss
RAMPS = [('49443a', '8c836e', 'c9bfa4'), ('303f1b', '5f7530', '9aa347')]
STONE, MOSS = range(2)
MID = (33.2, 40.72)                       # middle of the ring in metres
SPAN = 6.8                                # the picture of the ring covers this many metres
TOP = .012                                # the slabs end here, below the marks of the game (0.02)


def srgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], F32)


def unit(N):
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)


def facenormals(V, T):
    A = V[T]
    n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    N = np.zeros_like(V, dtype=np.float64)
    for i in range(3):
        np.add.at(N, T[:, i], n)
    return unit(N).astype(F32)


def compact(V, T):
    k, i = np.unique(T, return_inverse=True)
    return V[k], i.reshape(-1, 3)


def ramps():
    img = np.zeros((64, 512, 3), F32)
    s = np.clip((np.arange(256) - 16 + .5) / 224, 0, 1)[None, :, None]
    for i, r in enumerate(RAMPS):
        l, m, h = map(srgb, r)
        img[:, i * 256:(i + 1) * 256] = np.where(s < .5, l + (m - l) * (s * 2), m + (h - m) * (s * 2 - 1))
    return img


def ramp_uv(tone, row):
    return np.stack([(row * 256 + 16 + 224 * np.clip(tone, .004, .996)) / 512, np.full(len(tone), .5)], 1).astype(F32)


def lumps(P, size, seed, k=13):
    q = P / size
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


def gate_post(side):
    """The same sleeping face as at the gates of the two halls."""
    def f(P, groove=False):
        q = P.copy()
        q[:, 0] *= side
        d = smin(tube(q, [(0, -.1, 0), (0, .34, 0)], [.35, .30], .05), box(q, (0, .05, 0), (.38, .13, .34), .10), .10)
        l = clay.local(q, (0, .86, .02), clay.rot(-27, 0, 0))
        d = smin(d, ellipsoid(l, (0, 0, 0), (.50, .49, .27)), .09)
        d = d - .012 * lumps(q, .7, 3)
        d = smin(d, clay.ring(l, (0, 0, .19), (0, 0, 1), .425, .040), .04)
        m = l.copy()
        m[:, 0] = np.abs(m[:, 0])
        t = np.linspace(np.pi * 1.06, np.pi * 1.94, 8)
        eye = tube(m, [tuple(p) for p in np.c_[.180 + .088 * np.cos(t), .078 + .068 * np.sin(t), np.full(8, .245)]], [.030] * 8)
        a = np.linspace(np.pi * 1.5, np.pi * 1.86, 7)
        mouth = tube(m, [tuple(p) for p in np.c_[.200 * np.cos(a), -.055 + .165 * np.sin(a), np.full(7, .230)]], [.030] * 7)
        if groove:
            return np.minimum(eye, mouth)
        d = smax(d, -np.minimum(eye, mouth), .026)
        d = smin(d, ellipsoid(l, (0, -.035, .265), (.080, .064, .060)), .025)
        d = smin(d, tube(m, [(.105, .215, .222), (.178, .250, .208), (.252, .222, .182)], [.026, .032, .024]), .015)
        return d.astype(F32)
    return f


def thin(parts):
    tmp = tempfile.mkdtemp(dir=HERE, prefix='.thin')
    d = dict(target=np.array([p[2] for p in parts]), texel=np.ones(len(parts)), opt=np.zeros(3))
    for i, (V, T, n, keep) in enumerate(parts):
        d[f'V{i}'], d[f'T{i}'], d[f'K{i}'] = V, T, keep
    np.savez(os.path.join(tmp, 'in.npz'), **d)
    subprocess.run([clay.BLENDER, '-b', '--factory-startup', '-t', '1', '-P', os.path.join(HERE, 'clay_blender.py'), '--', tmp, 'thin'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with np.load(os.path.join(tmp, 'thin.npz')) as o:
        r = [(o[f'V{i}'], o[f'T{i}']) for i in range(len(parts))]
    subprocess.run(['rm', '-rf', tmp])
    return r


def moss_skin(f, V, T, seed):
    """Moss like a cap on the head and in cushions at the foot: a plump skin whose edge sinks into the stone. The face stays free."""
    N = clay.normals(f, V, .012)
    l = clay.local(V, (0, .86, .02), clay.rot(-27, 0, 0))
    top = step(.20, .46, l[:, 1] + .10 * noise(V * 4, 1.0, seed) - .75 * np.maximum(l[:, 2] - .02, 0) - .10 * np.abs(l[:, 0] + .10))
    foot = step(.30, .02, V[:, 1] + .22 * noise(V * 3, 1.0, seed + 5) + .10 * V[:, 0])
    g = np.maximum(top, foot) - .42
    P = V + N * (.055 * (1.4 * step(-.30, .45, g) - .45) + .016 * noise(V * 9, 1.0, seed + 2) * step(-.1, .3, g))[:, None]
    F = T[(g[T] > -.30).any(1)]
    M = facenormals(P.astype(F32), F)
    t = .40 + .26 * step(-.1, .5, g) + .14 * noise(V * 7, 1.0, seed + 3) - .16 * M[:, 0] + .14 * M[:, 1]
    P, F = compact(np.c_[P, M, t], F)
    return P[:, :3].astype(F32), P[:, 3:6].astype(F32), ramp_uv(P[:, 6], MOSS), F


# ------------------------------------------------------------------ the ring
def slabs():
    """[r0, r1, a0, a1, seed]: what is left of the old round floor. The other slabs lie under the grass."""
    rg = np.random.default_rng(12)
    out = [(0.0, .98, 0, 2 * np.pi, 1)]
    n = 9
    for i in range(n):
        if i not in (2, 6):
            a = (i + .15) / n * 2 * np.pi
            out.append((1.18, 2.02, a + .055, a + 2 * np.pi / n - .055, 10 + i))
    n = 17
    for i in range(n):
        if i not in (4, 9, 14):
            a = i / n * 2 * np.pi
            j = rg.uniform(-.05, .05, 2)
            out.append((2.24 + j[0], 3.08 + j[1], a + .034, a + 2 * np.pi / n - .034, 30 + i))
    return out


def inside(s, x, z):
    """Metres to the border of a slab, inside positive, corners round, edges worn."""
    r0, r1, a0, a1, seed = s
    r = np.hypot(x, z)
    wob = .035 * noise(np.stack([x * 2.6, np.full_like(x, seed * 3.1), z * 2.6], 1), 1.0, seed) + .012 * noise(np.stack([x * 9, np.full_like(x, seed * 1.7), z * 9], 1), 1.0, seed + 1)
    if r0 == 0:
        return r1 - r + wob
    am = (a0 + a1) / 2
    da = (np.arctan2(z, x) - am + np.pi) % (2 * np.pi) - np.pi
    u, v = da * r, r - (r0 + r1) / 2
    hu, hv, c = (a1 - a0) / 2 * r, (r1 - r0) / 2, .13
    qx, qy = np.abs(u) - hu + c, np.abs(v) - hv + c
    return -(np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - c) + wob


def ring_field(x, z):
    d, k = np.full(len(x), -9, F32), np.zeros(len(x), np.int64)
    for i, s in enumerate(slabs()):
        e = inside(s, x, z)
        k = np.where(e > d, i, k)
        d = np.maximum(d, e)
    return d.astype(F32), k


def ring_paint(size=1024):
    j, i = np.meshgrid(np.arange(size), np.arange(size), indexing='ij')
    x, z = ((i.ravel() + .5) / size - .5) * SPAN, ((j.ravel() + .5) / size - .5) * SPAN
    P = np.stack([x + .31 * z, .37 + .23 * z - .11 * x, z - .31 * x], 1).astype(F32)      # turned a little, so that the grid of the noise never shows
    d, k = ring_field(x, z)
    rg = np.random.default_rng(5)
    own = rg.uniform(-.055, .055, 64)[k]
    f = lambda s, seed: noise(P, s, seed)
    base = srgb('8b826d')[None] * (1 + own + .10 * f(1.4, 1) + .07 * f(5, 2) + .05 * f(16, 3))[:, None]
    base = base * (1 + .05 * f(1.1, 6)[:, None] * np.array([1, .3, -1.2], F32))
    base = base * (1 - .20 * step(.09, .0, d))[:, None]
    # moss: from the edges inwards and in a few soft cushions, more of it in the north west where the trees are
    m = .55 * f(1.5, 11) + .35 * f(4.2, 12) + .16 * f(12, 13) + .60 * step(.24, .0, d) - .33 + .10 * step(1.0, -3.0, x * .5 + z)
    m = step(-.12, .26, m) * .92
    g = srgb('606b2c')[None] * (1 + .22 * f(6, 14) + .20 * f(18, 15))[:, None] * (1 + .10 * f(1.3, 16)[:, None] * np.array([1.2, .4, -1], F32))
    c = base * (1 - m[:, None]) + g * m[:, None]
    c = np.where((d > -.06)[:, None], c, srgb('606b2c')[None])
    return np.clip(c, 0, 1).reshape(size, size, 3), m.reshape(size, size)


def ring_mesh():
    parts, n0 = [], 0
    for s in slabs():
        r0, r1, a0, a1, _ = s
        am, rm = (a0 + a1) / 2, (r0 + r1) / 2 if r0 else 0.0
        c = np.array([rm * np.cos(am), rm * np.sin(am)])
        nu = 48 if r0 == 0 else 32
        ang = np.linspace(0, 2 * np.pi, nu, endpoint=False)
        D = np.stack([np.cos(ang), np.sin(ang)], 1)
        lo, hi = np.zeros(nu), np.full(nu, 1.4)
        for _ in range(22):                                   # where the border lies in each direction
            t = (lo + hi) / 2
            p = c + D * t[:, None]
            ok = inside(s, p[:, 0], p[:, 1]) > 0
            lo, hi = np.where(ok, t, lo), np.where(ok, hi, t)
        rows = [(0.0, TOP)] + [(q, TOP) for q in (.35, .62)] + [('in', .09, TOP), ('in', .05, TOP - .001), ('in', .022, TOP - .004), ('in', .004, .001), ('in', -.012, -.02)]
        V = [np.r_[c[0], TOP, c[1]][None]]
        for w in rows[1:]:
            t = lo * w[0] if w[0] != 'in' else np.maximum(lo - w[1], lo * .7)
            p = c + D * t[:, None]
            V.append(np.stack([p[:, 0], np.full(nu, w[-1]), p[:, 1]], 1))
        V = np.concatenate(V).astype(F32)
        T = [[0, 1 + (i + 1) % nu, 1 + i] for i in range(nu)]
        for a in range(len(rows) - 2):
            for i in range(nu):
                p, q = 1 + a * nu + i, 1 + a * nu + (i + 1) % nu
                T += [[p, q, q + nu], [p, q + nu, p + nu]]
        T = np.array(T)
        e = .004                                              # normals of a slab that is rounder and higher than the real one
        h = lambda x, z: .050 * step(-.02, .085, inside(s, x, z)) + .007 * noise(np.stack([x * 2.2, np.zeros_like(x), z * 2.2], 1), 1.0, 21)
        x, z = V[:, 0], V[:, 2]
        N = unit(np.stack([-(h(x + e, z) - h(x - e, z)) / (2 * e), np.ones(len(x)), -(h(x, z + e) - h(x, z - e)) / (2 * e)], 1)).astype(F32)
        A = V[T]
        up = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])[:, 1]
        T = np.where((up < 0)[:, None], T[:, ::-1], T)
        uv = np.stack([x / SPAN + .5, z / SPAN + .5], 1).astype(F32)
        parts.append((V, N, uv, T + n0))
        n0 += len(V)
    return [np.concatenate([p[i] for p in parts]) for i in range(4)]


def build(path, log=print):
    g = Glb('stones.py')
    root = g.node('grove_stones')
    m_ramp = g.material('stone', tex=g.image(png_bytes(ramps()), 'tones'), rough=.95)
    m_moss = g.material('moss', tex=0, rough=.97, two_sided=True)
    img, _ = ring_paint()
    m_ring = g.material('slabs', tex=g.image(png_bytes(img, 92), 'slabs', 'image/jpeg'), rough=.95)
    count = {}
    work = []
    for name, side in (('post_north', 1), ('post_south', -1)):
        f = gate_post(side)
        V, Q = clay.surface(clay.par(f, workers=2), (-.62, -.08, -.55), (.62, 1.50, .62), .019)
        T = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
        work.append((f, V, T))
    small = thin([(V, T, 9000, np.abs(f(V, True)) < .040) for f, V, T in work])
    for i, (name, side) in enumerate((('post_north', 1), ('post_south', -1))):
        f, V0, T0 = work[i]
        v, t = small[i]
        nn = clay.normals(f, v, .008)
        o = step(-.022, .034, f(v, True))
        tone = .12 + .52 * o + noise(v, 3, 5 + i) * .07 + noise(v, 9, 8 + i) * .03 + .10 * np.clip(nn[:, 1], 0, 1) - .10 * nn[:, 0]
        tone = tone * (.62 + .38 * step(0, .35, v[:, 1]))
        a, b, c, d = moss_skin(f, v, t, 40 + i * 9)
        g.node(name, root, mesh=g.mesh(name, [g.prim(v, nn, t, m_ramp, ramp_uv(tone, STONE)), g.prim(a, b, d, m_moss, c)]))
        count[name] = len(t) + len(d)
    v, nn, uv, t = ring_mesh()
    g.node('ring', root, mesh=g.mesh('ring', [g.prim(v, nn, t, m_ring, uv)]))
    count['ring'] = len(t)
    g.save(path)
    log('stones', count, os.path.getsize(path))
    return count


if __name__ == '__main__':
    build(os.path.join(HERE, 'out/grove/stones.glb'))
