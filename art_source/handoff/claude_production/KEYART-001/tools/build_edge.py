"""The forest edge at the back of the painted clearing and the plants at its lower left edge. The painting shows all of them out of focus, so they are soft plump volumes, not single leaves.
Run: python3 build_edge.py <out folder> [names]

edge_bush     sunlit round bush on a short warm trunk, upper left corner
edge_sapling  young tree with a pale leaning stem, its leaves lie along the upper edge of the picture
edge_shrub    low dark shrubs behind Leina
edge_glade    two light round bushes and their dark neighbour in the gap between the back pine and the right oak
edge_rock     pink brown rock with a small stone, in front of them
edge_mound    low pale bush in front of the rock
edge_tuft     dark tuft of broad leaves with soft points, lower left
edge_flowers  flower groups, one part for each

Everything stands at its painted pixel (2048 x 1270). How yellow and how light the painting shows a place is a small table (edge_light.json, measured by edgefit.py), as for the bushes in
build_shrubs.py. It holds two numbers for every 5 pixels. What the painting does not show follows a rule: light from the upper left, dark below and inside."""
import json, os, sys, time
from clay import *
from foliage import *
import sculpt
from campose import Cam

t0 = time.time()
SUN = np.array([-0.578, 0.731, -0.361])                                                   # towards the sun of the scene


def norm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def turned_by(deg):
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


class Aim:
    """The painting as it is seen from a plant: pixels of the picture to places in the model. foot, size, turn and lean as in layout.py."""

    def __init__(self, foot, size=1.0, turn=0.0, lean=6.0):
        self.cam, self.size, a = Cam(pitch=38.0, fov=22.0, ppm=192.0), size, np.radians(lean)
        self.M = np.array([[1, 0, 0], [0, np.cos(a), np.sin(a)], [0, -np.sin(a), np.cos(a)]]) @ turned_by(turn)      # model to scene
        self.at = self.cam.ground(*foot)
        self.eye, self.right, self.up, self.front = (self.cam.C - self.at) @ self.M / size, self.cam.R @ self.M, self.cam.U @ self.M, turned_by(-turn) @ [0, 0, 1]

    def ray(self, x, y):
        return (self.cam.F + (x - 1024) / self.cam.s * self.cam.R - (y - 635) / self.cam.s * self.cam.U) @ self.M

    def seen(self, x, y, z=0.0):
        """The place that the painting shows at this pixel, z in front of the middle of the plant (towards the viewer)."""
        d = self.ray(x, y)
        return self.eye + d * (z - self.eye @ self.front) / (d @ self.front)

    def floor(self, x, y):
        """The place on the ground at this pixel."""
        return (self.cam.ground(x, y) - self.at) @ self.M / self.size

    def pixel(self, P):
        """Where the painting shows places of the model, and how many pixels one unit of it is long there."""
        W = np.atleast_2d(P) @ self.M.T * self.size + self.at
        return self.cam.project(W), self.cam.s / self.cam.depth(W) * self.size

    def long(self, px, P):
        """A length in pixels at a place of the model."""
        return px / self.pixel(P)[1][0]


# ---- colours: small pictures. Across the hue, down from shade to light
def hues(rows, stops, w=128, h=128):
    """rows: (place from 0 dark to 1 light, colours at the stops)."""
    v, u, at = np.linspace(0, 1, h), np.linspace(0, 1, w), [r[0] for r in rows]
    lin = srgb_to_linear(np.array([[hexc(c) for c in r[1:]] for r in rows]))
    down = np.stack([np.stack([np.interp(v, at, lin[:, k, c]) for k in range(len(stops))], 1) for c in range(3)], 2)
    return np.clip(linear_to_srgb(np.stack([np.stack([np.interp(u, stops, down[i, :, c]) for c in range(3)], 1) for i in range(h)])), 0, 1)


LEAF = hues([(0.0, '050a06', '090d04', '0d0c04', '120e05', '100e08'), (0.25, '20402e', '33501c', '505012', '5e4c14', '56502c'), (0.5, '487450', '64882c', '94961f', 'b08c28', 'a69c5a'),
             (0.75, '7ca878', 'a0be48', 'd6d234', 'eebe44', 'e8d890'), (1.0, 'b8d8a8', 'd8ec86', 'fbf680', 'ffeaa4', 'fff8d8')], (0.0, 0.25, 0.5, 0.75, 1.0))                 # blue-green, leaf green, olive yellow, golden, pale cream
WOOD = hues([(0.0, '0a0c08', '0c0907', '0e0805', '120905'), (0.25, '39402f', '43362a', '4a3220', '56301a'), (0.5, '727a5e', '86705a', '966a44', 'a8643a'),
             (0.75, 'b2b498', 'c8ac90', 'd8a874', 'e49a66'), (1.0, 'e8e6d0', 'f6e2cc', 'ffe2b8', 'ffd0a4')], (0.0, 0.33, 0.66, 1.0))                                     # grey-green bark, pink grey stone, warm brown, orange brown
HERE_ = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE_, 'edge_light.json')
FLAT, OWN = {}, {}


def own_palette(p, w=96, h=128):
    """A palette along the main colour direction of one plant. p: how red and how blue its colours are against green (logarithms: value and slope over the lightness), the direction in which they spread,
    how far, and the lightness from which to which that was measured. A tenth number is the most blue against green: stone and bark stay brown from every side and never turn violet."""
    r0, r1, b0, b1, dr, db, far, lo, hi, *most = p
    L = np.linspace(0, 1, h) ** 2.2
    x, s = np.clip(np.log(np.maximum(L, 1e-5)), lo, hi)[:, None], np.linspace(-far, far, w)[None]
    R, B = np.exp(r0 + r1 * x + dr * s), np.exp(np.minimum(b0 + b1 * x + db * s, most[0] if most else 9))
    G = L[:, None] / (0.3 * R + 0.6 + 0.1 * B)
    return np.clip(linear_to_srgb(np.stack([G * R, G, G * B], 2)), 0, 1)


def pal_of(name):
    """The palette of a plant (or of its wood) and the light at its place, which is taken out of the painted colours."""
    if name not in OWN:
        t = json.load(open(TABLE)).get(name, {}) if os.path.exists(TABLE) else {}
        OWN[name] = own_palette(t['pal']) if 'pal' in t else WOOD if name.endswith('_paint') else LEAF, np.array(t.get('light', [0.85, 0.85, 0.85]))
    return OWN[name]




def place_of(c, pal, light=0.85):
    """Where a palette comes nearest to colours that the painting shows (0 to 255), seen under so much light. Returns u, v."""
    k = id(pal)
    if k not in FLAT:
        FLAT[k] = np.log(srgb_to_linear(pal[1:-1:2, 1:-1:2]).reshape(-1, 3) + 0.004)
    a = np.log(srgb_to_linear(np.atleast_2d(np.asarray(c, float)) / 255) / light + 0.004)
    w, n = np.array([1.0, 1.4, 0.55]), len(range(1, pal.shape[1] - 1, 2))
    i = np.concatenate([(((q[:, None] - FLAT[k][None]) * w) ** 2).sum(2).argmin(1) for q in np.array_split(a, max(1, len(a) // 400))])
    return np.stack([(2 * (i % n) + 1.5) / pal.shape[1], (2 * (i // n) + 1.5) / pal.shape[0]], 1)




class Painted:
    """The light that the painting shows on a plant: one pair of numbers for every few pixels, how yellow (u) and how light (v), 0 to 1000 in base 36."""

    def __init__(self, name):
        t = json.load(open(TABLE)).get(name) if os.path.exists(TABLE) else None
        self.known = t is not None
        if self.known:
            self.x, self.y, self.cell = t['x'], t['y'], t['cell']
            self.uv = np.array([[int(row[i:i + 2], 36) for i in range(0, len(row), 2)] for row in t['u'] + t['v']], float).reshape(2, len(t['u']), -1) / 1000

    def at(self, xy):
        """How yellow, how light, and 1 inside the table, 0 outside of it."""
        if not self.known:
            return np.full(len(xy), 0.5), np.full(len(xy), 0.5), np.zeros(len(xy))
        h, w = self.uv.shape[1:]
        x, y = (xy[:, 0] - self.x) / self.cell, (xy[:, 1] - self.y) / self.cell
        out = np.maximum(np.maximum(-x, x - w + 1), np.maximum(-y, y - h + 1))
        x, y = np.clip(x, 0, w - 1.001), np.clip(y, 0, h - 1.001)
        i, j = x.astype(int), y.astype(int)
        x, y = x - i, y - j
        return *((g[j, i] * (1 - x) + g[j, i + 1] * x) * (1 - y) + (g[j + 1, i] * (1 - x) + g[j + 1, i + 1] * x) * y for g in self.uv), step(4.0, 1.0, out)


# ---- leaf balls
RINGS = ((3, 0.04, 0.62, 0.30, 1.06, 1.18), (6, 0.46, 1.22, 0.32, 0.98, 1.16), (7, 1.10, 1.86, 0.33, 0.92, 1.12), (6, 1.72, 2.44, 0.33, 0.86, 1.04))          # as PLUMP in build_shrubs.py


class Ball:
    """One leaf ball: middle, radius, the colours (0 to 255) of its shade and of its light in the painting, lit: where the light ends on it (-1 to 1)."""

    def __init__(self, c, r, shade, light, lit=0.40, body=0.95, axis=None):
        self.c, self.r, self.lit, self.body = np.array(c, float), float(r), lit, body
        self.colours = [shade, light]
        o = norm(self.c * [1, 0, 1] + [0, 0, 1e-3])
        self.axis = norm(np.array(axis, float)) if axis is not None else norm(0.75 * o + [0, 0.62, 0])


def balls_at(aim, rows, shade, light, low=0.55, **kw):
    """rows: middle and radius in pixels of the painting, z in front of the middle of the plant, and colours of their own if they have some. No ball sinks into the ground."""
    L = []
    for x, y, r, z, *own in rows:
        c = aim.seen(x, y, z)
        r = aim.long(r, c)
        L.append(Ball(np.maximum(c, [-9, low * r, -9]), r, *(own or (shade, light)), axis=norm(aim.eye - c) * 0.70 + [-0.15, 0.55, 0] if z > -0.12 else None, **kw))
    return L


def light_from(c):
    """Where the light of a ball comes from: above and to the left for everybody who looks at it from outside."""
    o = norm(np.array([c[0], 0.0, c[2]]) + [0, 0, 1e-3])
    return norm(0.42 * o - 0.55 * np.cross([0.0, 1.0, 0.0], o) + [0, 0.72, 0])


def leaves_of(b, i, high, hang, odd):
    up = np.array([0.0, 1.0, 0.0])
    Z = norm(-up + b.axis * b.axis[1]) if abs(b.axis[1]) < 0.98 else np.array([0.0, 0.0, 1.0])
    R = np.stack([np.cross(b.axis, Z), b.axis, Z], 1)
    p = sculpt.leaf_ball('b%d' % i, i, 0, RINGS, b.body, 0.02, odd=odd, lean=float(np.arccos(np.clip(b.axis[1], -1, 1))), hang=hang)
    p.lobes = [sculpt.Lobe(q.pts @ R.T, q.radii) for q in p.lobes]
    return p


def hidden_by(P, C, R, own, eye, k=0.90):
    """1 where a ball lies between a point and the eye."""
    v = norm(eye - P)
    q = P[:, None] - C[None]
    s = (q * v[:, None]).sum(2)
    D = s * s - (q * q).sum(2) + (k * R[None]) ** 2
    hit = (D > 0) & (np.sqrt(np.maximum(D, 0)) - s > 0)
    if own >= 0:
        hit[:, own] = False
    return hit.any(1).astype(float)


def open_to(P, C, R, own, aim):
    """Which points somebody sees who walks around the plant or looks at the painting."""
    free = np.zeros(len(P))
    R2 = (np.where(np.arange(len(R)) == own, 0.70, 0.88) * R) ** 2
    q = P[:, None] - C[None]
    for v in [*sculpt.LOOK, norm(aim.eye - C.mean(0))]:
        s = q @ v
        D = s * s - (q * q).sum(2) + R2[None]
        f = ~((D > 0) & (np.sqrt(np.maximum(D, 0)) - s > 0)).any(1)
        free += f
    return (free > 1) | f


def bush(B, name, aim, balls, mesh=(4, 4, 1), high=1.09, hang=0.16, odd=1.0, point=0.25, flat=0.80, steep=3.0, luck=0.35, melt=0.80, relief=(0.06, 0.25), crease=(0.10, 0.22), own=(0.10, 0.40), far=0.45,
         shade_=0.50, rim=0.12, tip=0.05, ground=0.20, bend=0.55, seed=1):
    """Leaf balls after build_shrubs.py (rosettes), put into B. melt: how softly the light of a leaf goes over into its ball. bend: how much the surface turns towards the sun of the scene, so that the
    light of the painting, which is in the table, is not lit and shaded a second time."""
    rng = np.random.default_rng(seed)
    C, R = np.array([b.c for b in balls]), np.array([b.r for b in balls])
    mid = C.mean(0) * [1, 0.35, 1]
    table, count, tris = Painted(name), 0, 0
    for b in balls:
        b.dark, b.bright = place_of(b.colours, *pal_of(name))
    for i, b in enumerate(balls):
        p = leaves_of(b, 31 * seed + i, high, hang, odd)
        tag = name + repr([round(float(p.body), 5)] + [np.round(np.r_[q.pts.ravel(), q.radii], 4).tolist() for q in p.lobes])
        p, = sculpt.eggs(tag, [p], *mesh, point, flat)
        V, T = sculpt.ico(mesh[2])
        p.T = np.concatenate([T, p.T[p.T.max(1) >= len(V)]])
        p.V = np.array(p.V)
        p.V[:len(V)] *= 1.025
        P, N, d = b.c + p.V * b.r, p.N, norm(p.V)
        k, leaf, sun = p.lobe, step(0.10, 0.02, p.near[:, 0]), light_from(b.c)
        e = np.array([norm(q.pts[3]) for q in p.lobes])
        dice = np.clip(rng.normal(size=len(e)), -1.6, 1.6)
        w, back = d @ sun, step(0.05, 0.55, p.along) * step(0.05, 0.90, (N * d).sum(1))
        g = 0.5 + 0.5 * np.tanh(1.5 * (steep * (0.65 * e @ sun + 0.35 * e @ b.axis - b.lit) / 0.62 + luck * dice))
        body = 0.5 + 0.5 * np.tanh(1.2 * steep * (0.65 * w + 0.35 * d @ b.axis - b.lit) / 0.62)
        lit = lerp(body, g[k], leaf * lerp(1.0, back, melt) * (1 - 0.5 * melt))
        u, v = (b.dark[j] + (b.bright[j] - b.dark[j]) * lit for j in (0, 1))
        free = np.ones(len(P))                                                             # the neighbours and the ground take light
        for j in np.flatnonzero(np.linalg.norm(C - b.c, axis=1) < R + b.r + 0.12):
            if j != i:
                z = C[j] - P
                L = np.linalg.norm(z, axis=1)
                free *= 1 - shade_ * np.clip((d * z).sum(1) / L + 0.15, 0, 1) * np.minimum(1, (R[j] / L) ** 2) * (0.75 + 0.25 * np.clip(z[:, 1] / L, -1, 1))
        v = v * free * (1 - rim + rim * step(-0.75, 0.35, w)) * (1 - ground + ground * step(0.0, 0.20, P[:, 1]))
        up, vp, inside = table.at(aim.pixel(P)[0])                                          # what the painting shows of this ball
        shown = step(-0.42, -0.06, d @ norm(aim.eye - b.c)) * inside * (1 - hidden_by(P + 0.01 * d, C, R, i, aim.eye))
        u, v, lit = lerp(u, up, shown), lerp(v, vp, shown), lerp(lit, step(0.35, 0.80, vp), shown)
        v = v * (1 + 0.03 * dice[k] * leaf) + tip * leaf * (p.along - 0.45)
        v = v * (1 + lerp(relief[0], relief[1], lit) * ((N - d) @ sun)) * (1 - lerp(crease[0], crease[1], lit) * np.clip((1 - p.open) * 1.7 - 0.10, 0, 1))
        o = lerp(own[0], own[1], lit)[:, None]
        n = norm(norm(o * N + (1 - o) * ((1 - far) * d + far * norm(P - mid)) + [0, 0.04, 0]) + bend * SUN @ aim.M)
        T = p.T[open_to(P[p.T].mean(1) + norm(N[p.T].mean(1)) * 0.01, C, R, i, aim)]
        T = T[P[T][:, :, 1].max(1) > -0.01]                                                # nothing under the ground
        if not len(T):
            continue
        q = np.unique(T)
        m = np.zeros(len(P), int)
        m[q] = np.arange(len(q))
        P = P[q]
        P[:, 1] = np.maximum(P[:, 1], -0.03)
        B.add(P, n[q], m[T], np.stack([np.clip(u[q], 0.02, 0.98), np.clip(v[q], 0.02, 0.98)], 1))
        count += len(p.lobes)
        tris += len(T)
    print(f'{time.time() - t0:5.1f}s {name}: {len(balls)} balls, {count} leaves, {tris} triangles')


# ---- wood and stone
def solid(B, name, aim, f, lo, hi, h, tris, shade, light, over=(), bend=0.45, deep=0.55, reach=0.10, grain=None):
    """One soft body from a distance function, coloured point by point from WOOD. shade, light: its colours in the painting. over: leaf balls that lie in front of it (the table does not hold there)."""
    p = Part(name, f, lo, hi, h, tris, None)

    def work():
        build([p], uv=False, hide_depth=None, log=lambda *a: None)
        p.ao = occlusion(f, p.V, p.N, reach=reach, n=24)
    probe = np.random.default_rng(1).uniform(lo, hi, (400, 3)).astype(F32)
    cached(name + str((lo, hi, h, tris, reach)) + np.round(f(probe), 5).tobytes().hex(), [p], work)
    P, N, ao = p.V, p.N, p.ao
    a, b = place_of([shade, light], *pal_of(name + '_paint'))
    g = step(-0.35, 0.75, N @ norm(np.array([-0.60, 0.62, 0.35])))
    u, v = (a[j] + (b[j] - a[j]) * g for j in (0, 1))
    up, vp, inside = Painted(name + '_paint').at(aim.pixel(P)[0])
    shown = inside * step(-0.10, 0.25, (N * norm(aim.eye - P)).sum(1))
    if len(over):
        shown = shown * (1 - hidden_by(P + 0.01 * N, np.array([q.c for q in over]), np.array([q.r for q in over]), -1, aim.eye))
    u, v = lerp(u, up, shown), lerp(v, vp, shown)
    v = v * (1 - deep * lerp(1.0, 0.35, shown) * (1 - ao))
    if grain is not None:
        v = v * (1 + grain(P))
    T = p.T[P[p.T][:, :, 1].max(1) > -0.015]
    q = np.unique(T)
    m = np.zeros(len(P), int)
    m[q] = np.arange(len(q))
    B.add(P[q], norm(N[q] + bend * SUN @ aim.M).astype(F32), m[T], np.stack([np.clip(u[q], 0.02, 0.98), np.clip(v[q], 0.02, 0.98)], 1))
    print(f'{time.time() - t0:5.1f}s {name}: body of {len(T)} triangles')


def limb(aim, rows):
    """A branch along pixels of the painting: place, half width in pixels, z. Returns points and radii."""
    P = np.array([aim.seen(x, y, z) for x, y, r, z in rows])
    return P, np.array([aim.long(row[2], p) for row, p in zip(rows, P)])


def melted(parts, k):
    def f(P):
        d = None
        for q in parts:
            e = q(P)
            d = e if d is None else smin(d, e, k)
        return d.astype(F32)
    return f


def save(out, name, leaves=None, wood=None):
    g, prims, n, all_ = Glb(), [], 0, []
    for B, pal, kind, two in ((wood, pal_of(name + '_paint')[0], '_paint', False), (leaves, pal_of(name)[0], '_leaves', True)):
        if B is not None:
            V, N, T, U = B.arrays()
            m = g.material(name + kind, tex=g.image(png_bytes(pal), name + kind + '_palette'), rough=0.95, two_sided=two)
            prims.append(g.prim(V, N, T, m, uv=U))
            n += len(T)
            all_.append(V)
    g.node(name, mesh=g.mesh(name, prims))
    g.save(os.path.join(out, name + '.glb'))
    V = np.concatenate(all_)
    print(f'{time.time() - t0:5.1f}s {name}.glb: {n} triangles, size {np.ptp(V, 0).round(2).tolist()}, lowest point {V[:, 1].min():.3f}')


# ---- the plants
def edge_bush(out):
    """The sunlit bush between and above the instruments, golden at its upper left. It stands on two short warm stems, the left one in the sun."""
    A = Aim((128, 168))
    gold, green, dark = ((120, 112, 34), (226, 200, 74)), ((96, 104, 22), (166, 168, 40)), ((44, 60, 20), (84, 98, 28))
    BL = balls_at(A, [(203, 11, 25, 0.04, *gold), (166, 30, 23, 0.12, *gold), (259, 28, 22, 0.70, *green), (236, 24, 17, 0.52, *gold), (151, 83, 12, 0.20, *green), (175, 112, 19, 0.16, *green),
                      (196, 122, 14, 0.12, *green), (128, 125, 11, 0.24, *dark), (77, 158, 15, 0.12, (62, 74, 28), (118, 126, 48))], None, None)
    BL += balls_at(A, [(212, 54, 26, 0.18), (250, 60, 23, 0.44), (226, 40, 25, 0.34), (246, 44, 26, 0.48), (264, 50, 20, 0.58), (272, 33, 19, 0.62), (244, 16, 20, 0.50), (262, 13, 16, 0.66), (252, 34, 25, 0.30), (232, 60, 24, 0.20), (212, 28, 27, 0.16), (206, 66, 24, 0.02), (139, 110, 14, 0.20), (133, 96, 14, 0.12), (122, 44, 24, -0.05), (110, 70, 24, 0.05), (82, 58, 20, -0.08), (224, 90, 21, 0.10), (192, 82, 19, 0.12), (279, 46, 17, 0.56), (86, 86, 16, 0.0), (66, 166, 12, 0.08), (86, 170, 10, 0.18)], *green)
    BL += balls_at(A, [(176, 36, 28, -0.26), (226, 36, 30, -0.26), (126, 56, 26, -0.28), (258, 52, 22, -0.24), (198, 74, 24, -0.24), (92, 72, 20, -0.26)], *dark)
    B, W = Bunch(), Bunch()
    bush(B, 'edge_bush', A, BL, seed=2)
    left, right = limb(A, [(105, 172, 24, 0.07), (104, 152, 20, 0.07), (107, 130, 16, 0.05), (112, 100, 12, 0.0), (118, 60, 9, -0.05), (120, 44, 6, -0.08)]), limb(A, [(152, 172, 31, 0.0), (152, 148, 24, 0.0), (157, 120, 17, 0.0), (165, 88, 11, 0.0), (171, 60, 9, 0.0), (180, 34, 7, 0.0)])
    arms = [limb(A, [(166, 86, 8, 0.0), (205, 68, 6.5, 0.06), (246, 44, 5, 0.36)]), limb(A, [(110, 104, 8, 0.0), (92, 82, 6, -0.02), (84, 62, 5, -0.05)]), limb(A, [(129, 172, 25, 0.0), (128, 150, 21, 0.0), (130, 134, 17, 0.0), (138, 116, 11, 0.0)])]
    f = melted([lambda P, q=q: tube(P, *q, 0.02) for q in (left, right, *arms)] + [lambda P: ellipsoid(P, A.floor(131, 172) + [0, -0.02, 0], (0.40, 0.12, 0.24))], 0.05)
    solid(W, 'edge_bush', A, f, (-0.62, -0.06, -0.45), (0.95, 1.40, 0.80), 0.022, 2600, (84, 62, 36), (205, 152, 96), over=BL)
    save(out, 'edge_bush', B, W)


def edge_sapling(out):
    """A young tree that leans over to the light: its pale stem runs up behind the instruments, its leaves are the olive ones along the upper edge of the picture, in front of the dark oak."""
    A = Aim((556, 170))
    olive, green, dark = ((66, 72, 16), (126, 128, 24)), ((56, 74, 24), (92, 114, 42)), ((30, 38, 12), (52, 64, 20))
    BL = balls_at(A, [(427, 16, 25, 0.98, *olive), (385, 11, 16, 0.96, *green), (407, 32, 13, 1.00, *olive), (486, 10, 19, 0.94, *green), (490, 27, 13, 0.94, *olive), (508, 38, 14, 0.56, *dark),
                      (544, 26, 18, 0.36, *green), (530, 42, 14, 0.38, *green), (538, 4, 16, 0.30, *dark)], None, None)
    BL += balls_at(A, [(456, 40, 18, 0.84), (463, 14, 18, 0.86), (408, -6, 20, 0.86), (512, 8, 18, 0.60), (450, -22, 24, 0.74), (494, -22, 24, 0.60), (536, -20, 22, 0.26), (470, 6, 24, 0.66), (426, 2, 22, 0.74), (520, 12, 24, 0.24), (490, 30, 18, 0.62)], *dark)
    B, W = Bunch(), Bunch()
    bush(B, 'edge_sapling', A, BL, seed=4)
    stem = limb(A, [(557, 173, 8.0, 0.04), (549, 152, 7.8, 0.13), (541, 129, 7.2, 0.19), (533, 103, 6.7, 0.25), (525, 78, 6.0, 0.31), (516, 57, 5.0, 0.40), (504, 36, 3.8, 0.54), (488, 18, 3.4, 0.72)])
    arms = [limb(A, [(516, 57, 4.0, 0.40), (484, 38, 3.6, 0.66), (448, 26, 3.2, 0.84), (410, 14, 2.8, 0.88)]), limb(A, [(526, 80, 3.6, 0.30), (536, 56, 3.0, 0.33), (543, 28, 2.6, 0.32)])]
    f = melted([lambda P, q=q: tube(P, *q, 0.01) for q in (stem, *arms)], 0.02)
    solid(W, 'edge_sapling', A, f, (-0.90, -0.05, -0.20), (0.15, 1.65, 1.10), 0.014, 1500, (52, 50, 38), (112, 116, 96), over=BL, reach=0.05)
    save(out, 'edge_sapling', B, W)


def edge_shrub(out):
    """Low shrubs in the deep shade between the instruments and Leina, soft lumps of dark green with a little light on some of them."""
    A = Aim((556, 166))
    a, b, c, d = ((40, 56, 22), (68, 92, 34)), ((34, 54, 34), (48, 72, 46)), ((34, 42, 14), (58, 68, 20)), ((18, 28, 20), (32, 48, 34))
    BL = balls_at(A, [(485, 130, 17, 0.0, *a), (513, 96, 15, -0.22, *a), (518, 122, 15, -0.08, *a), (526, 152, 17, 0.0, *a), (552, 112, 14, -0.18, *c), (580, 107, 24, -0.18, *b), (609, 113, 20, -0.12, *b), (560, 138, 13, 0.02, *c),
                      (633, 126, 19, -0.05, *d), (600, 142, 19, 0.06, *d), (641, 151, 17, 0.10, *d), (575, 152, 14, 0.12, *d), (556, 165, 13, 0.24, *d), (538, 168, 9, 0.24, *c)], None, None)
    BL += balls_at(A, [(500, 112, 17, -0.28), (538, 128, 17, -0.14), (548, 98, 18, -0.36), (596, 122, 22, -0.30), (625, 118, 18, -0.28), (618, 146, 17, -0.06), (560, 122, 18, -0.30), (506, 140, 15, -0.08), (543, 146, 16, -0.05), (560, 153, 15, 0.02), (512, 156, 13, -0.05), (496, 152, 13, -0.02), (586, 136, 18, -0.10), (532, 112, 16, -0.24)], *d)
    B = Bunch()
    bush(B, 'edge_shrub', A, BL, seed=6, ground=0.35)
    save(out, 'edge_shrub', B)


def edge_glade(out):
    """Two light round bushes in the gap between the back pine and the right oak: the left one pale, nearly cream, the right one yellow green. To their right a dark olive one in the shade."""
    A = Aim((1205, 64))
    cream, lime, olive = ((118, 124, 44), (222, 208, 122)), ((128, 132, 22), (204, 200, 42)), ((52, 50, 18), (100, 98, 26))
    BL = balls_at(A, [(1174, 20, 23, 0.08, *cream), (1201, 13, 20, 0.02, *cream), (1167, 41, 17, 0.14, *cream), (1188, 43, 16, 0.16, *lime), (1206, 33, 13, 0.08, *cream),
                      (1236, 14, 21, 0.02, *lime), (1224, 29, 14, 0.08, *lime), (1262, 14, 19, -0.06, *olive), (1284, 30, 20, -0.06, *olive), (1268, 46, 18, 0.03, *olive), (1292, 52, 14, 0.02, *olive)], None, None)
    BL += balls_at(A, [(1186, -4, 24, -0.04), (1160, 10, 18, -0.10), (1240, -8, 22, -0.10), (1184, 20, 26, -0.26), (1212, 22, 24, -0.26), (1244, 24, 26, -0.28), (1290, 8, 22, -0.22), (1274, 26, 24, -0.32), (1246, 44, 18, 0.0), (1212, 50, 13, 0.02)], *olive)
    B = Bunch()
    bush(B, 'edge_glade', A, BL, seed=8)
    save(out, 'edge_glade', B)


def edge_rock(out):
    """The pink brown rock in front of the light bushes: a soft leaning boulder on a foot, the light on its upper left, and a small round stone behind it."""
    A = Aim((1238, 95), lean=0.0)
    q = [(1248, 30, 13, 0.0), (1243, 42, 15, 0.0), (1230, 49, 16, 0.03), (1251, 51, 14, -0.04), (1235, 66, 18, 0.05), (1251, 68, 15, 0.0), (1241, 82, 17, 0.06), (1245, 43, 16, -0.09), (1243, 58, 20, -0.10), (1243, 76, 21, -0.09)]
    q = [(A.seen(x, y, z), r) for x, y, r, z in q]
    q = [(c, A.long(r, c)) for c, r in q]
    s = A.floor(1198, 71)
    bodies = [lambda P, c=c, r=r: ellipsoid(P, c, (r, 1.06 * r, 0.95 * r)) for c, r in q] + [lambda P: ellipsoid(P, A.seen(1239, 93, 0.0), (0.15, 0.08, 0.13))]
    rock, stone = melted(bodies, 0.060), lambda P: ellipsoid(P, s + [0, 0.052, 0], (0.086, 0.076, 0.074))
    W = Bunch()
    lump = lambda P: 0.05 * fbm(P, 9.0, 2, 5)
    solid(W, 'edge_rock', A, lambda P: np.minimum(rock(P) + 0.016 * noise(P, 5.0, 3) + 0.007 * noise(P, 11.0, 5), stone(P) + 0.020 * noise(P, 7.0, 9)).astype(F32), (-0.45, -0.05, -0.55), (0.30, 0.62, 0.25), 0.014, 1500, (88, 66, 46), (214, 176, 124), grain=lump)
    save(out, 'edge_rock', None, W)


def edge_mound(out):
    """The low pale bush in front of the rock."""
    A = Aim((1206, 114))
    pale = ((96, 98, 36), (166, 168, 72))
    BL = balls_at(A, [(1191, 101, 13, 0.06), (1211, 98, 15, 0.0), (1225, 104, 10, 0.02), (1200, 92, 12, -0.05), (1181, 96, 10, -0.04), (1220, 92, 11, -0.10), (1206, 107, 10, 0.10), (1196, 88, 12, -0.16), (1212, 90, 12, -0.18)], *pale)
    B = Bunch()
    bush(B, 'edge_mound', A, BL, seed=10)
    save(out, 'edge_mound', B)


def blade(base, mid, tip, wide, face, thick=0.30, na=6, nb=6, end=0.16, low=0.55):
    """A plump leaf along a bent line: broad below the middle, soft point. face: the side that looks at the viewer. Returns points, normals, triangles, place along it."""
    s = np.linspace(0, 1, na + 1)
    t = s[:, None]
    c = (1 - t) ** 2 * np.asarray(base) + 2 * t * (1 - t) * np.asarray(mid) + t ** 2 * np.asarray(tip)
    d = norm(np.gradient(c, axis=0))
    side = norm(np.cross(d, norm(np.asarray(face, float))))
    top = np.cross(side, d)
    w = 0.5 * wide * np.where(s < 0.42, low + (1 - low) * np.sin(0.5 * np.pi * np.clip(s / 0.42, 0, 1)), (1 - end) * np.sqrt(np.clip(1 - ((s - 0.42) / 0.58) ** 2, 0, 1)) + end * (1 - np.clip((s - 0.42) / 0.58, 0, 1)))
    a = 2 * np.pi * np.arange(nb) / nb
    V, N, U = [], [], []
    for i in range(na):
        for q in a:
            V.append(c[i] + side[i] * w[i] * np.cos(q) + top[i] * w[i] * thick * np.sin(q))
            N.append(side[i] * np.cos(q) * thick + top[i] * np.sin(q) + 0.25 * d[i] * s[i])
            U.append(s[i])
    V.append(c[-1]); N.append(d[-1] + 0.6 * top[-1]); U.append(1.0)
    T = [(i * nb + k, i * nb + (k + 1) % nb, i * nb + nb + k) for i in range(na - 1) for k in range(nb)] + [(i * nb + (k + 1) % nb, i * nb + nb + (k + 1) % nb, i * nb + nb + k) for i in range(na - 1) for k in range(nb)]
    T += [((na - 1) * nb + k, (na - 1) * nb + (k + 1) % nb, na * nb) for k in range(nb)]
    V, N, T = np.array(V), norm(np.array(N)), np.array(T)
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    m = (f * N[T].mean(1)).sum(1) < 0
    T[m] = T[m][:, ::-1]
    return V, N, T, np.array(U)


def edge_tuft(out):
    """The dark tuft beside the root of the front oak: broad leaves with soft points that fan out from one foot, blue green where a little light falls on their right tips."""
    A = Aim((232, 1174))
    # tip, foot, width in pixels, z of the tip
    rows = [(205, 1090, 216, 1168, 19, 0.02), (235, 1090, 229, 1168, 19, -0.02), (186, 1101, 208, 1168, 20, -0.06), (220, 1106, 222, 1170, 20, 0.08), (173, 1118, 202, 1170, 18, 0.0), (252, 1111, 238, 1168, 20, 0.04),
            (267, 1121, 246, 1170, 19, 0.06), (281, 1127, 250, 1170, 18, -0.05), (293, 1147, 256, 1171, 18, 0.04), (241, 1128, 233, 1173, 20, 0.16), (203, 1125, 215, 1173, 20, 0.16),
            (284, 1158, 252, 1175, 17, 0.12), (262, 1142, 244, 1175, 19, 0.15), (222, 1136, 224, 1176, 19, 0.17), (246, 1150, 238, 1176, 17, 0.20),
            (196, 1100, 218, 1160, 18, -0.20), (226, 1098, 228, 1160, 18, -0.24), (252, 1108, 238, 1160, 18, -0.22), (272, 1124, 244, 1162, 17, -0.24), (180, 1118, 210, 1162, 17, -0.24)]
    B, table = Bunch(), Painted('edge_tuft')
    dark, bright = place_of([(16, 27, 16), (52, 80, 52)], *pal_of('edge_tuft'))
    rng = np.random.default_rng(12)
    for i, (x, y, x0, y0, w, z) in enumerate(rows):
        a, b = A.seen(232 + 0.62 * (x0 - 232), min(y0, 1171), 0.10 * z), A.seen(x, y, z)
        a[1] = max(a[1], 0.0) - 0.01
        m = (a + b) / 2 + (b - a) @ A.up * A.up * 0.16 - 0.10 * (b - a) * [1, 0, 1]
        V, N, T, s = blade(a, m, b, 1.08 * A.long(w, a), A.eye - a + [0, 0.4, 0], thick=0.46, na=7, nb=8, end=0.26, low=0.42)
        k = np.clip(0.25 + 0.75 * s + 0.12 * rng.normal(), 0, 1) * (0.55 + 0.45 * (V[:, 0] - (-0.30)) / 0.60)
        u, v = (dark[j] + (bright[j] - dark[j]) * k for j in (0, 1))
        up, vp, inside = table.at(A.pixel(V)[0])
        shown = inside * step(-0.30, 0.10, (N * norm(A.eye - V)).sum(1)) * (z > -0.1)
        u, v = lerp(u, up, shown), lerp(v, vp, shown) * (0.80 + 0.28 * s) * (1 + 0.06 * rng.normal())
        B.add(V, norm(N + 0.45 * SUN @ A.M), T, np.stack([np.clip(u, 0.02, 0.98), np.clip(v, 0.02, 0.98)], 1))
    save(out, 'edge_tuft', B)


# ---- flower groups: blossoms and leaves at their painted pixels
ROWS = [('dark', (30, 42, 18), (46, 62, 26), (62, 80, 34)), ('green', (62, 80, 20), (92, 112, 26), (118, 134, 40)), ('pale', (88, 104, 56), (112, 128, 74), (134, 148, 96)), ('lime', (92, 98, 12), (128, 130, 18), (160, 156, 34)),
        ('moss', (66, 86, 14), (90, 110, 22), (112, 132, 34)), ('coral', (176, 104, 70), (214, 142, 100), (232, 172, 128)), ('peach', (190, 120, 62), (218, 152, 86), (236, 184, 120)), ('pink', (176, 126, 100), (214, 166, 136), (234, 196, 168)),
        ('orange', (176, 118, 8), (216, 164, 18), (232, 188, 48)), ('gold', (120, 92, 12), (158, 122, 20), (186, 150, 40)), ('beige', (128, 106, 74), (162, 138, 104), (190, 168, 130)), ('white', (128, 128, 100), (160, 156, 128), (188, 182, 156)),
        ('mint', (62, 92, 58), (92, 122, 84), (124, 148, 108)), ('heart', (150, 104, 30), (190, 140, 50), (214, 172, 80)), ('stem', (56, 74, 22), (78, 98, 28), (98, 118, 40))]
KIND = {r[0]: r[1:] for r in ROWS}


GROUPS = {
    # foot; blossoms: place and radius in pixels, colour, z; leaves: tip, foot, width, colour, z
    'EDGE_Coral': ((1184, 97), [(1170, 75, 7.5, 'coral', 0.03), (1181, 70, 7.0, 'coral', -0.03), (1178, 84, 8.0, 'coral', 0.07), (1190, 80, 8.0, 'coral', 0.04), (1191, 70, 6.0, 'pink', -0.05), (1198, 78, 7.0, 'peach', 0.02), (1168, 85, 5.5, 'peach', 0.06)],
                   [(1160, 88, 1180, 99, 9, 'pale', 0.05), (1206, 88, 1188, 99, 9, 'pale', 0.05), (1172, 96, 1183, 100, 9, 'green', 0.10), (1198, 95, 1186, 100, 9, 'green', 0.10), (1184, 72, 1184, 98, 11, 'green', -0.02), (1172, 78, 1182, 98, 10, 'green', -0.06), (1196, 78, 1187, 98, 10, 'green', -0.06)]),
    'EDGE_Orange': ((1153, 115), [(1150, 90, 9.0, 'orange', 0.0), (1158, 88, 6.5, 'orange', -0.04), (1143, 91, 6.0, 'orange', -0.02), (1138, 108, 5.5, 'peach', 0.05), (1167, 106, 5.5, 'orange', 0.04), (1152, 107, 6.0, 'beige', 0.08), (1160, 99, 5.0, 'orange', 0.02)],
                    [(1131, 106, 1150, 116, 9, 'lime', 0.05), (1174, 104, 1156, 116, 9, 'lime', 0.05), (1143, 98, 1151, 116, 9, 'lime', 0.0), (1163, 95, 1155, 116, 9, 'lime', 0.0), (1152, 112, 1153, 118, 10, 'green', 0.10), (1150, 94, 1152, 115, 9, 'lime', -0.05)]),
    'EDGE_Pink': ((1109, 105), [(1101, 62, 7.0, 'pink', 0.03), (1115, 64, 5.5, 'coral', 0.05), (1128, 59, 7.5, 'peach', 0.0), (1121, 60, 5.0, 'coral', -0.03)],
                  [(1102, 66, 1107, 105, 8, 'dark', 0.03), (1114, 67, 1109, 105, 8, 'dark', 0.05), (1126, 63, 1112, 105, 7, 'dark', 0.0), (1100, 80, 1107, 106, 11, 'dark', 0.06), (1116, 78, 1109, 106, 11, 'dark', 0.06), (1108, 74, 1108, 105, 13, 'dark', -0.02), (1108, 84, 1108, 107, 13, 'dark', 0.09)]),
    'EDGE_Gold': ((83, 1238), [(82, 1221, 10.0, 'gold', 0.06), (89, 1229, 7.0, 'gold', 0.10), (75, 1213, 6.5, 'gold', 0.02)],
                  [(60, 1221, 78, 1239, 15, 'lime', 0.06), (70, 1202, 80, 1238, 16, 'lime', 0.0), (86, 1195, 84, 1238, 17, 'lime', -0.03), (99, 1200, 87, 1238, 16, 'lime', -0.02), (107, 1213, 88, 1239, 15, 'green', 0.04), (101, 1229, 87, 1241, 13, 'green', 0.12), (68, 1235, 79, 1242, 13, 'green', 0.12), (92, 1212, 85, 1239, 15, 'lime', 0.05)]),
    'EDGE_Beige': ((212, 1262), [(208, 1226, 9.0, 'beige', 0.03), (213, 1236, 7.5, 'beige', 0.07), (198, 1248, 9.0, 'beige', 0.10), (206, 1252, 7.0, 'white', 0.12)],
                   [(224, 1222, 216, 1262, 17, 'green', 0.0), (233, 1240, 218, 1264, 16, 'moss', 0.05), (229, 1254, 216, 1266, 14, 'moss', 0.12), (188, 1240, 207, 1264, 13, 'dark', 0.03), (202, 1222, 210, 1262, 13, 'dark', -0.03), (194, 1258, 208, 1267, 12, 'green', 0.14)]),
    'EDGE_Pale': ((268, 1254), [(262, 1221, 8.5, 'pale', 0.02), (278, 1225, 9.0, 'mint', 0.02), (271, 1230, 7.0, 'white', 0.05), (257, 1243, 9.5, 'mint', 0.09), (268, 1240, 7.0, 'mint', 0.08)],
                  [(248, 1230, 264, 1256, 13, 'dark', 0.02), (290, 1220, 272, 1255, 14, 'green', 0.0), (287, 1236, 273, 1257, 13, 'dark', 0.08), (268, 1214, 268, 1254, 14, 'dark', -0.04), (250, 1252, 263, 1259, 12, 'dark', 0.14), (281, 1250, 272, 1259, 12, 'dark', 0.14)]),
    'EDGE_Leaves': ((20, 1250), [], [(2, 1230, 15, 1251, 16, 'moss', 0.02), (15, 1217, 18, 1250, 18, 'moss', 0.0), (32, 1222, 23, 1250, 17, 'moss', 0.0), (42, 1236, 27, 1252, 15, 'moss', 0.06), (6, 1243, 17, 1254, 14, 'moss', 0.10), (24, 1234, 21, 1254, 16, 'moss', 0.10), (36, 1248, 24, 1255, 13, 'moss', 0.12)]),
    'EDGE_White': ((588, 1246), [(574, 1207, 8.0, 'beige', 0.0), (573, 1223, 9.0, 'white', 0.06), (587, 1217, 7.5, 'beige', 0.03), (597, 1224, 7.5, 'beige', 0.05), (603, 1231, 6.0, 'beige', 0.06), (598, 1241, 7.0, 'white', 0.11), (612, 1240, 6.5, 'mint', 0.08), (547, 1232, 7.5, 'pale', 0.05)],
                   [(566, 1212, 582, 1247, 11, 'green', 0.0), (590, 1206, 588, 1246, 12, 'green', -0.03), (606, 1218, 593, 1247, 12, 'green', 0.0), (560, 1232, 580, 1249, 12, 'pale', 0.06), (616, 1244, 597, 1251, 12, 'pale', 0.10), (584, 1236, 587, 1252, 12, 'green', 0.13), (541, 1230, 576, 1250, 11, 'green', 0.05)]),
}
ROW = {}                                                                                  # place of every colour of every group in the picture, from top to bottom
for g_, (_, h_, l_) in GROUPS.items():
    for c_ in [q[3] for q in h_] + [q[5] for q in l_] + ['heart', 'stem']:
        ROW.setdefault(g_ + ' ' + c_, 0)
ROW = {k: (i + 0.5) / len(ROW) for i, k in enumerate(ROW)}


def flower_colours():
    """One row for every colour of every group: the painted colour times the factor that edgefit.py found (it takes the light of the place out again)."""
    f = json.load(open(TABLE)).get('edge_flowers', {}) if os.path.exists(TABLE) else {}
    img = np.zeros((8 * len(ROW), 64, 3))
    for i, k in enumerate(ROW):
        c = srgb_to_linear(np.array(KIND[k.split()[1]], float) / 255) * f.get(k, [1, 1, 1])
        img[8 * i:8 * i + 8] = np.stack([np.interp(np.linspace(0, 1, 64), [0, 0.5, 1], c[:, n]) for n in range(3)], 1)
    return np.clip(linear_to_srgb(img), 0, 1)


def bloom(B, c, axis, r, row, heart, turn=0.0, n=5, dome=0.42):
    """One plump blossom: a dome with five round lobes and a small raised heart."""
    F = frame(axis, (0, 0, 1) if abs(axis[1]) > 0.8 * np.linalg.norm(axis) else (0, 1, 0))
    m = 4 * n
    a = turn + 2 * np.pi * np.arange(m) / m
    V, N, U = [], [], []
    for t, h, slope in ((0.24, 0.52, 0.3), (0.40, 0.38, 0.1), (0.76, 0.46, 0.5), (1.0, 0.16, 1.6), (0.80, -0.14, 3.0)):
        c5 = np.cos(n * (a - turn)) if t > 0.6 else 0 * a                                   # 1 in the middle of a petal, -1 between two of them
        q = t * (1 + 0.20 * c5)
        V.append(np.stack([np.cos(a) * q, dome / 0.42 * (h + 0.12 * c5 * (h > 0)), np.sin(a) * q], 1))
        N.append(np.stack([np.cos(a) * slope, np.ones(m), np.sin(a) * slope], 1) + 0.9 * (np.sin(n * (a - turn)) if t > 0.6 else 0 * a)[:, None] * np.stack([-np.sin(a), 0 * a, np.cos(a)], 1))
        U.append(np.stack([np.full(m, 0.5) if t < 0.3 else 0.12 + 0.70 * min(t, 0.95) + 0.12 * c5, np.full(m, ROW[heart if t < 0.3 else row])], 1))
    V = np.concatenate([[[0, 0.60 * dome / 0.42, 0]], *V])
    N = norm(np.concatenate([[[0, 1.0, 0]], *N]))
    U = np.concatenate([[[0.9, ROW[heart]]], *U])
    T = [(0, 1 + (k + 1) % m, 1 + k) for k in range(m)]
    for i in range(4):
        for k in range(m):
            p, q = 1 + i * m + k, 1 + i * m + (k + 1) % m
            T += [(p, q, p + m), (q, q + m, p + m)]
    R = np.stack([F[:, 0], F[:, 1], F[:, 2]], 1)
    P, M, T = np.asarray(c) + r * V @ R.T, N @ R.T, np.array(T)
    f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    w = (f * M[T].mean(1)).sum(1) < 0
    T[w] = T[w][:, ::-1]
    B.add(P, M, T, U)


def edge_flowers(out):
    g, total = Glb(), 0
    m = g.material('edge_flowers', tex=g.image(png_bytes(flower_colours()), 'edge_flowers_colours'), rough=0.95, two_sided=True)
    for i, (name, (foot, heads, leaves)) in enumerate(GROUPS.items()):
        A, B, rng = Aim(foot), Bunch(), np.random.default_rng(20 + i)
        for x, y, x0, y0, w, col, z in leaves:
            a, b = A.seen(x0, y0, 0.4 * z), A.seen(x, y, z)
            a[1], b[1] = max(a[1], 0.0), max(b[1], 0.012)
            V, N, T, s = blade(a, (a + b) / 2 + [0, 0.10 * np.linalg.norm(b - a), 0], b, A.long(w, a), A.eye - a + [0, 0.5, 0], na=5, nb=5, thick=0.34)
            B.add(V, norm(N + 0.4 * SUN @ A.M), T, np.stack([0.08 + 0.84 * s, np.full(len(s), ROW[name + ' ' + col])], 1))
        for x, y, r, col, z in heads:
            c = A.seen(x, y, z)
            r = A.long(r, c)
            c = np.maximum(c, [-9, 0.5 * r, -9])
            bloom(B, c, norm(norm(A.eye - c) * 0.6 + [-0.12, 0.62, 0] + 0.10 * rng.normal(size=3)), r, name + ' ' + col, name + ' heart', rng.random() * 6.28)
            q = np.array([c[0] * 0.55, 0.0, c[2] * 0.55 - 0.01])                              # a short plump stem: no blossom floats
            V, N, T, s = blade(q, (q + c) / 2, c - [0, 0.2 * r, 0], max(0.42 * r, 0.012), A.eye - q, na=3, nb=5, thick=0.9, end=0.9, low=0.9)
            B.add(V, N, T, np.stack([0.2 + 0.5 * s, np.full(len(s), ROW[name + ' stem'])], 1))
        V, N, T, U = B.arrays()
        g.node(name, mesh=g.mesh(name, [g.prim(V, N, T, m, uv=U)]))
        total += len(T)
        print(name, len(T), 'triangles, size', np.ptp(V, 0).round(2).tolist())
    g.save(os.path.join(out, 'edge_flowers.glb'))
    print('edge_flowers.glb', total, 'triangles')


PLANTS = dict(edge_bush=edge_bush, edge_sapling=edge_sapling, edge_shrub=edge_shrub, edge_glade=edge_glade, edge_rock=edge_rock, edge_mound=edge_mound, edge_tuft=edge_tuft, edge_flowers=edge_flowers)

if __name__ == '__main__':
    for name, make in PLANTS.items():
        if len(sys.argv) < 3 or name in sys.argv[2:]:
            make(sys.argv[1])
