"""ENV-007 berry bush BR003 builder (Fable). Answers Codex 41f4659 (one BR002 refinement: the fruit in unequal bunches
climbing towards the shoulders and upper front, deeper shade between the domes, a softer blue highlight). Then stop for
native review.

No original PC berry source is in the shared channel; authored from the approved reference only (the lower-left berry
shrubs). REVIEW guide from Codex's local manifest: width 0.80 m, height 0.65 m, depth 0.70 m; grounded centre pivot,
identity root, Godot Y-up, front +Z. No collider, reach, placement, yield, regrowth or save ID in the file.

BR002's leaf, twig, core, group domes, palette, materials and bake are kept. What changes:
  Berries:  still 22. In BR002 the candidates were weighted towards front-facing points, so most fruit sat in one low
            belt across the front. BR003 places five unequal bunches (5, 4, 4, 3, 3) at named spots on the upper
            front and the shoulders of the domes (BUNCHES below), each bunch climbing up the surface from its
            lowest berry, plus three smaller dark berries set deeper low in the front. Every berry is projected onto
            its dome and seated 0.10 to 0.30 of its radius out from it, so the fruit sits in the leaf layer.
  Clearance: leaves are tested against the berries by exact point-to-triangle distance (BR002 tested leaf vertices
            only, so a leaf could pass through a berry between two vertices); the spray twigs and the base twigs are
            tested by segment distance; berries are kept off the hidden core. A leaf may not come closer than 5 mm to
            a berry's skin, a twig 3 mm.
  Domes:    leaves near the junction of two domes sit up to 8 mm deeper and lie a little flatter, so a shallow
            crease forms between the main dome and the two front domes; the paint darkens that crease (a position term, no light
            direction) and the gaps between sprays (short AO only). The open-face lift follows the large AO linearly at
            80 % (BR002 big^1.5 at 70 %), so outward leaves on the denser bush stay as light as BR002's.
  Core:     a cover pass ray-tests the hidden core from the two review cameras (front 39.8 degrees down; 31 degrees
            right, 35 down) and adds a single leaf over each exposed patch, under a triangle cap of 53,500, without
            covering any berry from either camera.
  Fruit:    per-berry colour variation (value +-7 %, a gentle shift between a lighter and a deeper blue) and a broader
            bloom lift on up-facing skin; roughness 0.50 to 0.35 for a brighter but still broad highlight from the
            light itself; base colour x 0.86, because the higher berries catch more light and the blue mid tones
            should stay at BR002's. Dark lower fruit kept; no painted highlight, dot or glint.
  Base:     a low spray whose leaf tip would hang more than 6 cm below its base near the ground is re-aimed (BR002's
            stray spray at the front right).

Construction (closed meshes built in numpy, no field and no decimation): as BR002.
  Groups:  three unequal nested leafy groups: the main one behind and a little right, tallest; a front-left one; a
           lower front-right one.
  Leaves:  sprays: a short brown twig ends at the dome surface and the leaves fan out from it, middle one longest,
           lying along the surface and tilted out. A second, smaller inner layer fills the depth. A dark lumpy core
           (0.62 of each group, raised 7 cm, never meant to be seen) closes the view through the bush. The front base
           is left open, so the woody stems show. A fill pass adds single leaves where the dome shows through.
  Berries: slightly irregular oblate spheres of radius 3.6 to 4.8 cm (deeper ones 2.8 to 3.4 cm), small recessed
           calyx, five low sepals.
  Twigs:   tapered brown stems (1.6 to 2.2 cm at the base) from one root point into each group, and the sprays' twigs.
Painted bake as BR002 (margin 0, 8-texel dilation over uncovered texels, paint style by nearest material ID, UV
overlap and coverage checks).

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_berry_bush_br003.py -- <out_dir> [seed]
  blender -t 1 -b <out_dir>/berry_bush_br003.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/berry_bush_br003.glb
  BUSH_PREVIEW=1 ...: geometry only, writes bush_preview.glb (not a delivery).

Blender Z-up metres, pivot at the footprint centre on the ground, front towards -Y = Godot +Z:
  ENV007_BerryBush_BR003            identity root empty
    ENV007_BerryBush_BR003_Stems    twigs                                       bush_stem
    ENV007_BerryBush_BR003_Foliage  leaves and the hidden inner core            bush_leaf
    ENV007_BerryBush_BR003_Berries  berries                                     bush_berry
Deterministic with blender -t 1: same seed gives the same GLB.
"""
import bpy, bmesh, math, random, sys, os, json
from mathutils import Vector as _V
from mathutils.bvhtree import BVHTree
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
SEED = int(argv[1]) if len(argv) > 1 else 23
os.makedirs(OUT, exist_ok=True)
NAME = "ENV007_BerryBush_BR003"
BASE = "berry_bush_br003"
PREVIEW = bool(os.environ.get("BUSH_PREVIEW"))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
GUIDE = (0.80, 0.70, 0.65)          # Codex's local manifest guide: Blender x (width), y (depth), z (height)

# ---------------------------------------------------------------- noise (numpy, seeded lattice)
LAT = 64
_lat = {}


def lattice(seed):
    if seed not in _lat:
        _lat[seed] = np.random.RandomState(1000 + SEED * 37 + seed).uniform(-1, 1, (LAT, LAT, LAT)).astype(np.float32)
    return _lat[seed]


def vnoise(p, freq, seed):
    """Smooth value noise in [-1, 1] at points p (N, 3), feature size about 1/freq metres."""
    L = lattice(seed)
    q = p * freq + 17.3
    i = np.floor(q).astype(np.int64)
    f = (q - i).astype(np.float32)
    f = f * f * (3 - 2 * f)
    i %= LAT
    j = (i + 1) % LAT
    out = 0
    for dx in (0, 1):
        ix = j[:, 0] if dx else i[:, 0]
        wx = f[:, 0] if dx else 1 - f[:, 0]
        for dy in (0, 1):
            iy = j[:, 1] if dy else i[:, 1]
            wy = f[:, 1] if dy else 1 - f[:, 1]
            for dz in (0, 1):
                iz = j[:, 2] if dz else i[:, 2]
                wz = f[:, 2] if dz else 1 - f[:, 2]
                out = out + L[ix, iy, iz] * wx * wy * wz
    return out


def fbm(p, freq, seed, octaves=3):
    s, a, tot = 0, 1.0, 0
    for o in range(octaves):
        s = s + a * vnoise(p, freq * (2.03 ** o), seed + 11 * o)
        tot += a
        a *= 0.5
    return s / tot


# ---------------------------------------------------------------- small helpers
def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def unit(v):
    v = np.asarray(v, np.float64)
    return v / np.linalg.norm(v)


def frame_from(d, n):
    """Orthonormal frame: x along d, z as close to n as possible, y = z cross x."""
    x = unit(d)
    z = np.asarray(n, np.float64) - np.dot(n, x) * x
    if np.linalg.norm(z) < 1e-6:
        z = np.cross(x, [0.0, 1.0, 0.0]) if abs(x[1]) < 0.9 else np.cross(x, [1.0, 0.0, 0.0])
    z = unit(z)
    return x, np.cross(z, x), z


def rot_about(v, axis, ang):
    axis = unit(axis)
    return v * math.cos(ang) + np.cross(axis, v) * math.sin(ang) + axis * np.dot(axis, v) * (1 - math.cos(ang))


class Part:
    """Accumulates one part's triangles/quads (vertices (N, 3), faces as index tuples)."""

    def __init__(self):
        self.V, self.F, self.n = [], [], 0

    def add(self, V, F):
        self.V.append(np.asarray(V, np.float64))
        self.F += [tuple(int(i) + self.n for i in f) for f in F]
        self.n += len(V)

    def arrays(self):
        return np.concatenate(self.V), self.F


# ---------------------------------------------------------------- leaf: a closed, broad, gently cupped blade (BR002)
# BR001's 5 x 5 grid left two flat facets per half, a crease where they met, a knife rim (top met bottom at about
# 166 degrees) and a one-vertex dart tip: it read as folded paper. BR002 samples the blade as rings round a lens
# section: 7 points across the top, a rounded rim of real thickness (two points on each side, on a half circle), 3
# underneath; 7 rings along, denser near base and tip, closed by a short rounded base and a blunt tip.
RINGS = {"full": (0.0, 0.07, 0.22, 0.42, 0.62, 0.80, 0.94),
         "lite": (0.0, 0.12, 0.36, 0.62, 0.85, 0.95)}
TOP_S = {"full": (-1.0, -0.62, -0.28, 0.0, 0.28, 0.62, 1.0), "lite": (-1.0, -0.40, 0.40, 1.0)}
BOT_S = {"full": (1.0, 0.0, -1.0), "lite": (1.0, -1.0)}
RIM_A = (math.radians(42), math.radians(-42))


def leaf_outline(t):
    """Half-width fraction: broad oval, widest a little below the middle, blunt rounded tip, short narrow base."""
    base = 0.12 + 0.88 * float(sstep(0.0, 0.24, t))              # a short petiole easing into the blade
    return np.sin(math.pi * min(1.0, t ** 0.86)) ** 0.62 * (1.0 - 0.06 * t) * base


def leaf_mesh(L, W, cup, fold, bend, twist, th, curl=0.0, res="full"):
    """Leaf in its local frame: x along the blade (0..L), y across, z the blade's upper side.
    Section: a continuous broad cup (cup x half-width at the rim) with a shallow, rounded central groove (fold, soft
    over the middle 0.3 of the half-width), so there is no V and no flat halves. Half-thickness th/2 at the midrib,
    easing to a rounded rim of radius 0.34 th. bend: the tip curls up (+) or down (-) by bend x L; curl: the two
    halves roll a little up (+) towards the tip; twist: radians about the blade, growing towards the tip."""
    # ring order: top from -1 to +1, rim at +1 (upper, lower), bottom from +1 to -1, rim at -1 (lower, upper)
    order = [("top", s) for s in TOP_S[res]] + [("rimR", a) for a in RIM_A] + \
            [("bot", s) for s in BOT_S[res]] + [("rimL", a) for a in RIM_A[::-1]]
    V, rings = [], []
    for t in RINGS[res]:
        hw = max(0.5 * W * leaf_outline(t), 0.004)
        x = L * t
        zc = bend * L * t * t
        tw = twist * t
        cu = cup * (1.0 + curl * t)
        th_t = th * (0.55 + 0.45 * np.sin(math.pi * min(1.0, 0.15 + 0.85 * t)) ** 0.5)
        rr = min(0.34 * th_t, 0.30 * hw)
        span = hw - rr

        def prof(s):
            e = 0.30
            return cu * hw * s * s + fold * hw * (math.sqrt(s * s + e * e) - e) / (math.sqrt(1 + e * e) - e)

        def half(s):
            return rr + (0.5 * th_t - rr) * (1.0 - s * s)

        ring = []
        for kind, s in order:
            if kind == "top":
                y, z = s * span, prof(s) + half(s)
            elif kind == "bot":
                y, z = s * span, prof(s) - half(s)
            else:
                sg = 1.0 if kind == "rimR" else -1.0
                y, z = sg * (span + rr * math.cos(s)), prof(sg) + rr * math.sin(s)
            z += zc
            y, z = y * math.cos(tw) - z * math.sin(tw), y * math.sin(tw) + z * math.cos(tw)
            ring.append(len(V))
            V.append((x, y, z))
        rings.append(ring)
    K = len(order)
    F = []
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(K):
            k1 = (k + 1) % K
            F.append((a[k], a[k1], b[k1], b[k]))
    # blunt tip: one vertex a little beyond the last ring, on the blade's mid surface
    tip = len(V)
    V.append((L, -bend * L * math.sin(twist), bend * L * math.cos(twist)))
    last = rings[-1]
    for k in range(K):
        F.append((last[k], last[(k + 1) % K], tip))
    # short rounded base: one vertex a little behind the first ring
    base = len(V)
    V.append((-0.006, 0.0, 0.0))
    first = rings[0]
    for k in range(K):
        F.append((first[(k + 1) % K], first[k], base))
    return np.array(V), F


def place(V, base, d, n, roll):
    x, y, z = frame_from(d, n)
    y, z = rot_about(y, x, roll), rot_about(z, x, roll)
    return base + V[:, :1] * x + V[:, 1:2] * y + V[:, 2:3] * z


# ---------------------------------------------------------------- berry: slightly irregular oblate sphere, calyx
THETA = (0.0, 0.10, 0.20, 0.31, 0.46, 0.70, 1.00, 1.36, 1.76, 2.20, 2.66, math.pi)
NSEG = 12


def berry_mesh(r, seed):
    """Berry around +z (the calyx end at +z): oblate 0.90 along z, radius varied by +-3 % in two low lobes, a small
    recessed calyx (dimple of 0.22 r over about 20 degrees) with a five-pointed rim of sepals a few millimetres high."""
    sr = random.Random(seed)
    a1, a2 = sr.uniform(0, 2 * math.pi), sr.uniform(0, 2 * math.pi)
    k1, k2 = sr.uniform(-0.03, 0.03), sr.uniform(-0.03, 0.03)
    rot5 = sr.uniform(0, 2 * math.pi)
    V = []
    for th in THETA:
        for k in range(NSEG if 0 < th < math.pi else 1):
            ph = 2 * math.pi * k / NSEG
            rr = r * (1 + k1 * math.cos(ph - a1) * math.sin(th) + k2 * math.cos(2 * ph - a2) * math.sin(th))
            rr *= 1 - 0.22 * math.exp(-(th / 0.20) ** 2)                                   # calyx dimple
            rr *= 1 + 0.06 * math.exp(-((th - 0.31) / 0.07) ** 2) * (0.5 + 0.5 * math.cos(5 * (ph - rot5)))   # sepals
            V.append((rr * math.sin(th) * math.cos(ph), rr * math.sin(th) * math.sin(ph), 0.90 * rr * math.cos(th)))
    F = []
    rows = [[0]]
    c = 1
    for th in THETA[1:-1]:
        rows.append(list(range(c, c + NSEG)))
        c += NSEG
    rows.append([c])
    for k in range(NSEG):
        F.append((0, rows[1][k], rows[1][(k + 1) % NSEG]))
    for i in range(1, len(rows) - 2):
        for k in range(NSEG):
            F.append((rows[i][k], rows[i + 1][k], rows[i + 1][(k + 1) % NSEG], rows[i][(k + 1) % NSEG]))
    last = rows[-2]
    for k in range(NSEG):
        F.append((last[(k + 1) % NSEG], last[k], c))
    return np.array(V), F


# ---------------------------------------------------------------- twig: tapered tube along a curve
def tube(P, r0, r1, sides=6):
    P = np.asarray(P, np.float64)
    V, F = [], []
    n = len(P)
    prev = None
    for i in range(n):
        t = unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)])
        a = np.cross(t, [0, 0, 1.0]) if abs(t[2]) < 0.95 else np.cross(t, [1.0, 0, 0])
        a = unit(a) if prev is None else unit(prev - np.dot(prev, t) * t)
        prev = a
        b = np.cross(t, a)
        r = r0 + (r1 - r0) * i / (n - 1)
        for k in range(sides):
            ph = 2 * math.pi * k / sides
            V.append(P[i] + r * (math.cos(ph) * a + math.sin(ph) * b))
    for i in range(n - 1):
        for k in range(sides):
            F.append((i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k))
    V.append(P[-1] + unit(P[-1] - P[-2]) * r1 * 0.8)                   # rounded end
    e = len(V) - 1
    for k in range(sides):
        F.append(((n - 1) * sides + k, (n - 1) * sides + (k + 1) % sides, e))
    return np.array(V), F


def bez(p0, p1, p2, n):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t * t * p2


# ---------------------------------------------------------------- layout
UP = np.array([0, 0, 1.0])
FRONT = np.array([0, -1.0, 0])          # Blender -Y = Godot +Z
# three unequal nested leafy groups: main (back, a little right, tallest), front-left, front-right (lowest)
GROUPS = [
    {"c": (0.03, 0.06, 0.00), "r": (0.28, 0.23, 0.56), "m": 2.7, "n": 28},
    {"c": (-0.15, -0.09, 0.00), "r": (0.18, 0.17, 0.40), "m": 2.4, "n": 15},
    {"c": (0.15, -0.11, 0.00), "r": (0.16, 0.16, 0.30), "m": 2.4, "n": 12},
]


def dome_point(g, u, v):
    """Point and outward normal on the upper part of group g's dome: u around (0..1), v height fraction.
    BR002: a superellipsoid crown, (x/rx)^2 + (y/ry)^2 + (z/rz)^m = 1 with m above 2, so the top is a broad round
    mound and not the pointed tip of a tall ellipsoid."""
    c, r, m = np.array(g["c"]), np.array(g["r"]), g.get("m", 2.0)
    ph = 2 * math.pi * u
    el = math.asin(np.clip(v, 0, 0.999))
    se = math.sin(el)
    q = np.array([math.cos(el) * math.cos(ph), math.cos(el) * math.sin(ph), se ** (2.0 / m)])
    p = c + q * r
    gr = np.array([2 * q[0] / r[0], 2 * q[1] / r[1], m * se ** (2.0 * (m - 1) / m) / r[2]])
    return p, unit(gr)


def inside_groups(p, shrink=1.0):
    """Smallest normalised ellipsoid radius over the groups (< 1 means inside one)."""
    return min(np.linalg.norm((p - np.array(g["c"])) / (np.array(g["r"]) * shrink)) for g in GROUPS)

def group_norm(p, h, shrink=1.0):
    """Normalised ellipsoid radius of p for group h (the measure BR002 uses for buried leaves)."""
    return float(np.linalg.norm((np.asarray(p) - np.array(h["c"])) / (np.array(h["r"]) * shrink)))


def dome_project(g, p):
    """BR003: the point on group g's dome surface on the ray from the group's ground centre through p, and its outward
    normal (bisection on (x/rx)^2 + (y/ry)^2 + (z/rz)^m = 1, z >= 0)."""
    c, r, m = np.array(g["c"]), np.array(g["r"]), g.get("m", 2.0)
    d = np.asarray(p, np.float64) - c

    def F(t):
        q = d * t / r
        return q[0] ** 2 + q[1] ** 2 + max(q[2], 0.0) ** m

    lo, hi = 0.0, 4.0
    for _ in range(48):
        mid = 0.5 * (lo + hi)
        if F(mid) < 1.0:
            lo = mid
        else:
            hi = mid
    s = c + d * lo
    q = (s - c) / r
    gr = np.array([2 * q[0] / r[0], 2 * q[1] / r[1], m * max(q[2], 0.0) ** (m - 1) / r[2]])
    return s, unit(gr)


# ---------------------------------------------------------------- exact clearance tests (BR003)
def point_tri_dist(P, A, B, C):
    """Distances (M, T) from points P (M, 3) to triangles A, B, C (T, 3) each (Ericson, closest point on triangle)."""
    P = P[:, None, :]
    ab, ac = (B - A)[None], (C - A)[None]
    ap, bp, cp = P - A[None], P - B[None], P - C[None]
    d1, d2 = (ab * ap).sum(-1), (ac * ap).sum(-1)
    d3, d4 = (ab * bp).sum(-1), (ac * bp).sum(-1)
    d5, d6 = (ab * cp).sum(-1), (ac * cp).sum(-1)
    va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2
    eps = 1e-18
    den = va + vb + vc
    den = np.where(np.abs(den) < eps, eps, den)
    v, w = vb / den, vc / den
    Q = A[None] + ab * v[..., None] + ac * w[..., None]                                   # inside the face
    wbc = (d4 - d3) / np.where(np.abs((d4 - d3) + (d5 - d6)) < eps, eps, (d4 - d3) + (d5 - d6))
    m = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0)
    Q = np.where(m[..., None], B[None] + (C - B)[None] * wbc[..., None], Q)               # edge BC
    wac = d2 / np.where(np.abs(d2 - d6) < eps, eps, d2 - d6)
    m = (vb <= 0) & (d2 >= 0) & (d6 <= 0)
    Q = np.where(m[..., None], A[None] + ac * wac[..., None], Q)                          # edge AC
    m = (d6 >= 0) & (d5 <= d6)
    Q = np.where(m[..., None], np.broadcast_to(C[None], Q.shape), Q)                       # vertex C
    vab = d1 / np.where(np.abs(d1 - d3) < eps, eps, d1 - d3)
    m = (vc <= 0) & (d1 >= 0) & (d3 <= 0)
    Q = np.where(m[..., None], A[None] + ab * vab[..., None], Q)                          # edge AB
    m = (d3 >= 0) & (d4 <= d3)
    Q = np.where(m[..., None], np.broadcast_to(B[None], Q.shape), Q)                       # vertex B
    m = (d1 <= 0) & (d2 <= 0)
    Q = np.where(m[..., None], np.broadcast_to(A[None], Q.shape), Q)                       # vertex A
    return np.linalg.norm(P - Q, axis=-1)


def seg_dist(P, A, B):
    """Distances (M, S) from points P (M, 3) to segments A -> B (S, 3)."""
    ab = (B - A)[None]
    t = np.clip(((P[:, None, :] - A[None]) * ab).sum(-1) / np.maximum((ab * ab).sum(-1), 1e-18), 0, 1)
    return np.linalg.norm(P[:, None, :] - (A[None] + ab * t[..., None]), axis=-1)


_TRI = {}


def tri_index(F):
    """Triangle corner indices (T, 3) for a face list of tris and quads (cached per topology size)."""
    key = (len(F), len(F[0]), len(F[-1]))
    if key not in _TRI:
        T = []
        for f in F:
            T += [(f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1)]
        _TRI[key] = np.array(T, np.int64)
    return _TRI[key]


# ---------------------------------------------------------------- compose
rng = random.Random(SEED)
STEM, LEAF, FRUIT = Part(), Part(), Part()
LOG = {"berries": 0, "clusters": 0, "leaves_outer": 0, "leaves_inner": 0, "leaves_dropped_for_fruit": 0,
       "leaves_dropped_buried": 0, "twigs": 0, "leaves_reaimed_hanging": 0, "spray_twigs_skipped_for_fruit": 0,
       "base_twigs_reaimed_for_fruit": 0, "leaves_reaimed_box": 0}

# the hidden core is built first (BR003), so the berries can be kept off it; it joins the foliage after the fill pass
CORE = []
for gi, g in enumerate(GROUPS):
    c, r = np.array(g["c"]) + UP * 0.07, np.array(g["r"]) * 0.62     # raised: the base shows stems
    V, F = [], []
    nu, nv = 18, 9
    for j in range(nv + 1):
        el = (math.pi / 2) * j / nv
        for i in range(nu if j < nv else 1):
            ph = 2 * math.pi * i / nu
            q = np.array([math.cos(el) * math.cos(ph), math.cos(el) * math.sin(ph), math.sin(el) ** (2.0 / g["m"])])
            V.append(c + q * r)
    V = np.array(V)
    lump = 1 + 0.12 * vnoise(V.astype(np.float32), 11.0, 7 + gi)
    V = c + (V - c) * lump[:, None]
    V[:, 2] = np.maximum(V[:, 2], 0.07)
    for j in range(nv - 1):
        for i in range(nu):
            a_, b_ = j * nu + i, j * nu + (i + 1) % nu
            F.append((a_, b_, b_ + nu, a_ + nu))
    top = nv * nu
    for i in range(nu):
        F.append(((nv - 1) * nu + i, (nv - 1) * nu + (i + 1) % nu, top))
    F.append(tuple(range(nu - 1, -1, -1)))                                # flat bottom on the ground
    CORE.append((V, F))
CORE_T = np.concatenate([V[tri_index(F)] for V, F in CORE])            # (T, 3, 3) for the berry test

# berries (BR003): five unequal bunches climbing the upper front and the shoulders, three dark ones deeper and low.
# (group, azimuth in degrees from Blender +X towards +Y (front is 270), height fraction v on the dome, size, where)
BUNCHES = [
    (0, 262, 0.56, 5, "main dome, front between the two front domes, climbing up the front"),
    (1, 228, 0.60, 4, "front-left dome, upper front-left shoulder"),
    (0, 352, 0.50, 4, "main dome, right shoulder"),
    (2, 292, 0.60, 3, "front-right dome, upper front"),
    (0, 205, 0.62, 3, "main dome, upper left shoulder"),
]
DEEP = [(0, 272, 0.30, "between the front domes, low"), (2, 320, 0.22, "front-right dome, low front-right"),
        (1, 200, 0.28, "front-left dome, low left")]
BERRIES = []                                          # (centre, outward direction, radius)
BINFO = []                                            # per berry: bunch index (-1 deep), group


BUNCH_GAP = 0.07                                      # skin to skin between bunches: room for a leaf spray


def berry_ok(c, r, gi, extra=()):
    if any(np.linalg.norm(c - b[0]) <= (r + b[2]) * 1.03 for b in list(extra)):
        return False
    if any(np.linalg.norm(c - b[0]) <= r + b[2] + BUNCH_GAP for b in BERRIES):
        return False
    if c[2] + r > GUIDE[2] - 0.012 or c[2] - r < 0.02:
        return False
    if np.min(point_tri_dist(c[None], CORE_T[:, 0], CORE_T[:, 1], CORE_T[:, 2])) < r + 0.004:
        return False
    return True


for bi, (gi, az, v, size, where) in enumerate(BUNCHES):
    g = GROUPS[gi]
    p0, n0 = dome_point(g, az / 360.0, v)
    tu = UP - np.dot(UP, n0) * n0
    tu = unit(tu) if np.linalg.norm(tu) > 1e-3 else unit(np.cross(n0, [1.0, 0, 0]))
    ts = np.cross(n0, tu)
    placed = []
    for k in range(size):
        r = rng.uniform(0.038, 0.048) * (1.0 - 0.08 * k / max(1, size - 1))      # a little smaller up the bunch
        for attempt in range(240):
            if k == 0:                                            # the anchor, searched outwards if it is taken
                s, _ = dome_point(g, (az + rng.uniform(-1, 1) * min(24.0, 0.4 * attempt)) / 360.0,
                                  min(0.95, v + rng.uniform(-1, 1) * min(0.10, 0.0025 * attempt)))
            else:                                                 # touching a berry of the bunch, mostly up the dome
                q = placed[-1] if rng.random() < 0.6 else placed[rng.randrange(len(placed))]
                lim = 50 if attempt < 120 else 110                # sideways only if up is taken
                ang = math.radians(rng.uniform(-lim, lim))
                dirv = math.cos(ang) * tu + math.sin(ang) * ts
            seat = rng.uniform(0.10, 0.30)
            step = 1.06
            for _ in range(8):                                    # the dome curves away: step out until they touch
                if k:
                    s = q[0] + dirv * (q[2] + r) * step
                s, n = dome_project(g, s)
                c = s + n * r * seat                              # seated in the leaf layer, not proud
                if k == 0 or np.linalg.norm(c - q[0]) >= (q[2] + r) * 1.04:
                    break
                step *= 1.06
            others = [h for h in GROUPS if h is not g]
            if any(group_norm(c + n * r, h) < 1.0 for h in others):
                continue                                          # would sit inside another dome's leaves
            if np.dot(n, FRONT) < -0.25 or n[2] > 0.72:
                continue                                          # on the sides the player sees, not on the crown
            if k and attempt < 160 and abs(np.dot(c - p0, ts)) > 0.10:
                continue                                          # a bunch, not a row: at most 10 cm to either side
            if berry_ok(c, r, gi, placed):
                placed.append((c, unit(n + 0.25 * np.array([rng.uniform(-1, 1) for _ in range(3)])), r))
                BINFO.append({"bunch": bi, "group": gi, "where": where})
                break
        else:
            raise SystemExit("BERRY_PLACEMENT_FAILED bunch %d berry %d" % (bi, k))
    BERRIES += placed
    LOG["clusters"] += 1
for gi, az, v, where in DEEP:                                     # smaller, darker, partly hidden
    g = GROUPS[gi]
    for attempt in range(240):
        p, n = dome_point(g, (az + rng.uniform(-1, 1) * min(24.0, 0.4 * attempt)) / 360.0,
                          v + rng.uniform(-1, 1) * min(0.10, 0.0025 * attempt))
        r = rng.uniform(0.028, 0.034)
        c = p - n * 0.020
        if all(np.linalg.norm(c - b[0]) > 0.09 for b in BERRIES) and berry_ok(c, r, gi):
            BERRIES.append((c, n, r))
            BINFO.append({"bunch": -1, "group": gi, "where": where})
            break
    else:
        raise SystemExit("DEEP_BERRY_PLACEMENT_FAILED " + where)
assert len(BERRIES) == 22, len(BERRIES)
for i, (c, n, r) in enumerate(BERRIES):
    V, F = berry_mesh(r, SEED * 131 + i)
    x, y, z = frame_from(np.cross(n, UP) if abs(n[2]) < 0.95 else np.array([1.0, 0, 0]), n)
    # the berry's +z (calyx) points outward, tilted
    Vw = c + V[:, :1] * x + V[:, 1:2] * y + V[:, 2:3] * n
    FRUIT.add(Vw, F)
LOG["berries"] = len(BERRIES)
BC = np.array([b[0] for b in BERRIES])
BN = np.array([b[1] for b in BERRIES])
BR = np.array([b[2] for b in BERRIES])
RAYS = BC + BN * (BR[:, None] + 0.012)                 # just in front of each berry: keep the view to each berry open
CLEAR_LEAF, CLEAR_TWIG = 0.005, 0.003


def blocks_fruit(Vw, F):
    """BR003: exact clearance. A leaf may not come within CLEAR_LEAF of a berry's skin (point-to-triangle distance
    from each nearby berry's centre), and may not sit just in front of a berry."""
    d = np.linalg.norm(Vw[:, None, :] - BC[None], axis=2)
    near = np.where(d.min(0) < BR + CLEAR_LEAF + 0.06)[0]
    if near.size:
        T = Vw[tri_index(F)]
        dist = point_tri_dist(BC[near], T[:, 0], T[:, 1], T[:, 2])
        if np.any(dist < (BR[near] + CLEAR_LEAF)[:, None]):
            return True
    dr = np.linalg.norm(Vw[:, None, :] - RAYS[None], axis=2)
    return bool(np.any(dr < BR[None] * 0.45))


BOX = (0.395, 0.345)                                   # BR003: half width (x) and half depth (y) inside the guide


def out_of_box(Vw):
    """BR003: a leaf reaching outside the 0.80 x 0.70 m guide footprint (with 5 mm to spare) is re-aimed."""
    return bool(np.any(np.abs(Vw[:, 0]) > BOX[0]) or np.any(np.abs(Vw[:, 1]) > BOX[1]))


def twig_hits_fruit(P, radius):
    P = np.asarray(P, np.float64)
    return bool(np.any(seg_dist(BC, P[:-1], P[1:]) < (BR + radius + CLEAR_TWIG)[:, None]))


def leaf_layer(shrink, frac, Lr, tag):
    """Leaves come in sprays: a short twig ends at the dome surface and 3 to 5 leaves fan out from it, the middle one
    longest, so the bush reads as grouped sprays, not an even coat of single leaves."""
    for gi, g in enumerate(GROUPS):
        gs = {"c": g["c"], "r": tuple(np.array(g["r"]) * shrink), "m": g["m"]}
        N = max(3, int(round(g["n"] * frac)))
        for k in range(N):
            u = (k * 0.6180339887 + rng.uniform(-0.09, 0.09)) % 1.0
            v = min(0.06 + 0.92 * (k + 0.5) / N + rng.uniform(-0.05, 0.05), 0.97)     # uniform in v: even area
            p, n = dome_point(gs, u, v)
            others = [h for h in GROUPS if h is not g]
            if any(np.linalg.norm((p - np.array(h["c"])) / (np.array(h["r"]) * shrink)) < 0.90 for h in others):
                LOG["leaves_dropped_buried"] += 1
                continue
            if v < (0.17 if shrink == 1.0 else 0.24) and np.dot(n, FRONT) > 0.35:
                continue                                  # the front base stays open: the woody stems show
            # BR003: near the junction with another dome the spray sits deeper and lies flatter, so a crease forms
            valley = float(sstep(1.25, 0.95, min(group_norm(p, h, shrink) for h in others)))
            tu = UP - np.dot(UP, n) * n
            tu = tu / np.linalg.norm(tu) if np.linalg.norm(tu) > 1e-3 else unit(np.cross(n, [1.0, 0, 0]))
            ts = np.cross(n, tu)
            a0 = math.radians(rng.uniform(-65, 65))
            m = rng.choice((2, 3, 3, 4, 4, 5))                # BR002: unequal sprays, so the back is not even scales
            spread = math.radians(rng.uniform(22, 40))
            ssz = rng.uniform(0.84, 1.14)                 # spray size
            if tag == "leaves_outer":                     # the spray's twig, from inside the group to the spray
                d0 = unit(math.cos(a0) * tu + math.sin(a0) * ts)
                tw0, tw1 = p - n * 0.07, p - n * 0.005 + d0 * 0.015
                tw = bez(tw0, (tw0 + tw1) / 2 + d0 * 0.01, tw1, 4)
                if twig_hits_fruit(tw, 0.0055):           # BR003: no spray twig through a berry
                    LOG["spray_twigs_skipped_for_fruit"] += 1
                else:
                    V, F = tube(tw, 0.0055, 0.0035, sides=5)
                    STEM.add(V, F)
            for j in range(m):
                Lj = rng.uniform(*Lr) * ssz * (1.0 - 0.12 * v) * (0.92 if gi else 1.0)
                Lj *= 1.0 - 0.16 * abs(j - (m - 1) / 2) / max(1, (m - 1) / 2)        # the middle leaf longest
                W = Lj * rng.uniform(0.64, 0.76)              # BR002: broad ovals
                crown = float(sstep(0.55, 0.90, v))       # the upper sprays arch over instead of standing up
                shape = (rng.uniform(0.16, 0.28), rng.uniform(0.03, 0.07),
                         rng.uniform(-0.10, 0.06) - 0.10 * crown, rng.uniform(-0.25, 0.25), rng.uniform(0.007, 0.009))
                curl = rng.uniform(0.10, 0.50)
                ok = False
                for attempt in range(9):                  # BR002: re-aim harder, then shorten, before dropping
                    a = a0 + (j - (m - 1) / 2) * spread + math.radians(rng.uniform(-8, 8) + (attempt and rng.uniform(-60, 60)))
                    e = math.radians(rng.uniform(10, 30) * (1.0 - 0.55 * crown) * (1.0 - 0.3 * valley))
                    d = unit((math.cos(a) * tu + math.sin(a) * ts) * math.cos(e) + n * math.sin(e))
                    sc = 1.0 if attempt < 5 else 0.82
                    V, F = leaf_mesh(Lj * sc, W * sc, *shape, curl=curl, res="full" if tag == "leaves_outer" else "lite")
                    dep = 0.010 + 0.008 * valley + (0.016 * (attempt - 2) if attempt > 2 else 0.0)   # later tries sit deeper, behind the fruit
                    Vw = place(V, p - n * dep + d * 0.006, d, n, math.radians(rng.uniform(-24, 24)))
                    Vw[:, 2] = np.maximum(Vw[:, 2], 0.004)
                    if Vw[-1, 2] < 0.15 and Vw[-1, 2] - Vw[-2, 2] > 0.06:     # BR003: no low leaf hanging to the ground
                        LOG["leaves_reaimed_hanging"] += 1
                        continue
                    if out_of_box(Vw):
                        LOG["leaves_reaimed_box"] += 1
                        continue
                    if not blocks_fruit(Vw, F):
                        ok = True
                        break
                if not ok:
                    LOG["leaves_dropped_for_fruit"] += 1
                    continue
                LEAF.add(Vw, F)
                LOG[tag] += 1


leaf_layer(1.00, 1.00, (0.18, 0.24), "leaves_outer")
leaf_layer(0.80, 0.30, (0.15, 0.20), "leaves_inner")


def fill_gaps(gap=0.05):
    """BR002: the broad leaves leave holes where sprays were re-aimed or dropped round berries. Sample each dome on a
    fixed grid; where no leaf vertex is within gap, add one single leaf lying along the surface there."""
    LOG["leaves_fill"] = 0
    for gi, g in enumerate(GROUPS):
        for iv in range(14):
            for iu in range(36):
                u, v = (iu + 0.5 * (iv % 2)) / 36.0, 0.12 + 0.83 * iv / 13.0
                p, n = dome_point(g, u, v)
                if inside_groups(p, 0.97) < 0.97 and any(
                        np.linalg.norm((p - np.array(h["c"])) / (np.array(h["r"]) * 0.97)) < 0.97 for h in GROUPS if h is not g):
                    continue
                if v < 0.17 and np.dot(n, FRONT) > 0.35:
                    continue
                LV = np.concatenate(LEAF.V)
                if np.min(np.linalg.norm(LV - p, axis=1)) < gap:
                    continue
                tu = UP - np.dot(UP, n) * n
                tu = tu / np.linalg.norm(tu) if np.linalg.norm(tu) > 1e-3 else unit(np.cross(n, [1.0, 0, 0]))
                ts = np.cross(n, tu)
                crown = float(sstep(0.55, 0.90, v))
                Lj = rng.uniform(0.15, 0.20)
                shape = (rng.uniform(0.16, 0.28), rng.uniform(0.03, 0.07), rng.uniform(-0.10, 0.06) - 0.10 * crown,
                         rng.uniform(-0.25, 0.25), rng.uniform(0.007, 0.009))
                curl = rng.uniform(0.10, 0.50)
                for attempt in range(10):
                    a = math.radians(rng.uniform(-75, 75))          # up the surface, not hanging down
                    e = math.radians(rng.uniform(8, 24) * (1.0 - 0.55 * crown))
                    d = unit((math.cos(a) * tu + math.sin(a) * ts) * math.cos(e) + n * math.sin(e))
                    sc = 1.0 if attempt < 5 else 0.80
                    V, F = leaf_mesh(Lj * sc, Lj * sc * rng.uniform(0.64, 0.76), *shape, curl=curl)
                    Vw = place(V, p - n * (0.02 + 0.012 * attempt) - d * Lj * sc * 0.35, d, n, math.radians(rng.uniform(-20, 20)))
                    Vw[:, 2] = np.maximum(Vw[:, 2], 0.004)
                    if out_of_box(Vw):
                        LOG["leaves_reaimed_box"] += 1
                        continue
                    if not blocks_fruit(Vw, F):
                        LEAF.add(Vw, F)
                        LOG["leaves_fill"] += 1
                        break


# twigs: short brown woody stems from the base into each group, partly visible under the lowest leaves
for gi, g in enumerate(GROUPS):
    for k in range(3 if gi == 0 else 2):
        a = 2 * math.pi * rng.random()
        b0 = np.array([0.0 + 0.025 * math.cos(a), 0.0 + 0.025 * math.sin(a), 0.0])
        for attempt in range(12):                                          # BR003: no base twig through a berry
            tgt, n = dome_point({"c": g["c"], "r": tuple(np.array(g["r"]) * 0.7)}, rng.random(), rng.uniform(0.25, 0.55))
            mid = b0 + (tgt - b0) * 0.45 + UP * rng.uniform(0.02, 0.06)
            r0 = rng.uniform(0.016, 0.022)
            side = rng.random() < 0.6
            s = bez(b0, mid, tgt, 9)[4]
            e = s + unit(n + UP * 0.6 + np.array([rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 0])) * 0.10
            if not twig_hits_fruit(bez(b0, mid, tgt, 9), r0) and not (side and twig_hits_fruit(bez(s, (s + e) / 2 + UP * 0.02, e, 5), 0.007)):
                break
            LOG["base_twigs_reaimed_for_fruit"] += 1
        else:
            continue
        V, F = tube(bez(b0, mid, tgt, 9), r0, 0.006)
        STEM.add(V, F)
        LOG["twigs"] += 1
        if side:                                                           # a side twig
            V, F = tube(bez(s, (s + e) / 2 + UP * 0.02, e, 5), 0.007, 0.004)
            STEM.add(V, F)
            LOG["twigs"] += 1

fill_gaps(0.05)


def tris_of(part):
    return sum(len(f) - 2 for f in part.F)


CAMS = {"front": np.array([0.0, -math.cos(math.radians(39.8)), math.sin(math.radians(39.8))]),
        "side": np.array([math.cos(math.radians(35)) * math.sin(math.radians(31)),
                          -math.cos(math.radians(35)) * math.cos(math.radians(31)), math.sin(math.radians(35))])}
TRI_CAP = 53500


def occludes_fruit(Vw):
    """BR003: True if any vertex of Vw sits in front of a berry, within 0.8 of its radius of the line of sight, from
    either play camera."""
    rel = Vw[:, None, :] - BC[None]
    for D in CAMS.values():
        along = rel @ D
        perp = np.linalg.norm(rel - along[..., None] * D, axis=2)
        if np.any((along > 0) & (perp < 0.8 * BR[None])):
            return True
    return False


def cover_core(passes=3, spacing=0.05):
    """BR003: the hidden core still showed through gaps (round the fruit, at the dome junctions). Points on each core
    are ray tested towards the two play cameras against everything built so far; where a ray gets out, one light
    leaf is laid along the dome just in front of that point (if it clears the fruit and the footprint)."""
    LOG["leaves_cover_core"] = 0
    pts, outs = [], []
    for gi, (V, F) in enumerate(CORE):
        cc = np.array(GROUPS[gi]["c"]) + UP * 0.07
        T = V[tri_index(F)]
        for Q in (V, T.mean(1)):
            d = Q - cc
            d[:, 2] *= 0.6
            pts.append(Q)
            outs.append(d / np.linalg.norm(d, axis=1, keepdims=True))
    pts, outs = np.concatenate(pts), np.concatenate(outs)
    keep = pts[:, 2] > 0.075                                  # not the flat bottom on the ground
    pts, outs = pts[keep], outs[keep]
    for _ in range(passes):
        V_all, F_all = [], []
        n0 = 0
        for part in (LEAF, FRUIT, STEM):
            Vp, Fp = part.arrays()
            V_all.append(Vp)
            F_all += [tuple(i + n0 for i in f) for f in Fp]
            n0 += len(Vp)
        for V, F in CORE:
            V_all.append(V)
            F_all += [tuple(i + n0 for i in f) for f in F]
            n0 += len(V)
        V_all = np.concatenate(V_all)
        bvh = BVHTree.FromPolygons([_V(v) for v in V_all], F_all)
        exposed = []
        for p, o in zip(pts, outs):
            for D in CAMS.values():
                if np.dot(o, D) <= 0.05:
                    continue
                hit = bvh.ray_cast(_V(p + o * 0.004), _V(D), 3.0)
                if hit[0] is None:
                    exposed.append((p, D))
                    break
        LOG.setdefault("core_points_exposed_by_pass", []).append(len(exposed))
        if not exposed:
            break
        done = []
        for p, D in exposed:
            if any(np.linalg.norm(p - q) < spacing for q in done):
                continue
            if tris_of(LEAF) + tris_of(FRUIT) + tris_of(STEM) + sum(len(f) - 2 for _, F in CORE for f in F) > TRI_CAP - 120:
                LOG["cover_core_stopped_at_cap"] = True
                return
            done.append(p)
            q = p + D * 0.06
            g = min(GROUPS, key=lambda h: group_norm(q, h))
            s, n = dome_project(g, q)
            tu = UP - np.dot(UP, n) * n
            tu = unit(tu) if np.linalg.norm(tu) > 1e-3 else unit(np.cross(n, [1.0, 0, 0]))
            ts = np.cross(n, tu)
            Lj = rng.uniform(0.15, 0.19)
            shape = (rng.uniform(0.16, 0.28), rng.uniform(0.03, 0.07), rng.uniform(-0.10, 0.04),
                     rng.uniform(-0.25, 0.25), rng.uniform(0.007, 0.009))
            curl = rng.uniform(0.10, 0.50)
            for attempt in range(10):
                a = math.radians(rng.uniform(-80, 80))
                e = math.radians(rng.uniform(6, 20))
                d = unit((math.cos(a) * tu + math.sin(a) * ts) * math.cos(e) + n * math.sin(e))
                sc = 1.0 if attempt < 5 else 0.80
                V, F = leaf_mesh(Lj * sc, Lj * sc * rng.uniform(0.64, 0.76), *shape, curl=curl, res="lite")
                Vw = place(V, s - n * (0.015 + 0.010 * attempt) - d * Lj * sc * 0.40, d, n, math.radians(rng.uniform(-20, 20)))
                Vw[:, 2] = np.maximum(Vw[:, 2], 0.004)
                if out_of_box(Vw) or (Vw[-1, 2] < 0.15 and Vw[-1, 2] - Vw[-2, 2] > 0.06):
                    continue
                if not blocks_fruit(Vw, F) and not occludes_fruit(Vw):
                    LEAF.add(Vw, F)
                    LOG["leaves_cover_core"] += 1
                    break


cover_core()

# the dark, lumpy inner core per group (0.62 of the group, raised 7 cm, built above), never meant to be seen; it
# closes the view through the bush
for V, F in CORE:
    LEAF.add(V, F)

print("COMPOSE", LOG)

# ---------------------------------------------------------------- materials (flat source colours; the look is painted)
def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def lin(h):
    c = hexrgb(h)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def make_mat(name, col, bump_scale, bump_dist):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = tuple(lin(col)) + (1,)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = bump_scale
    nz.inputs["Detail"].default_value = 2.0
    nz.inputs["Roughness"].default_value = 0.45
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Distance"].default_value = bump_dist
    bp.inputs["Strength"].default_value = 1.0
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


MAT = {"stem": make_mat("bush_stem", "6B4527", 60.0, 0.0012),      # faint bark relief
       "leaf": make_mat("bush_leaf", "7DA83A", 40.0, 0.0004),      # almost smooth: soft leaf skin
       "fruit": make_mat("bush_berry", "3E64C8", 30.0, 0.0002)}    # smooth skin

# ---------------------------------------------------------------- build objects
root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
objs = []
for pname, part, mk in (("Stems", STEM, "stem"), ("Foliage", LEAF, "leaf"), ("Berries", FRUIT, "fruit")):
    V, F = part.arrays()
    me = bpy.data.meshes.new(f"bush_{pname.lower()}")
    me.from_pydata([tuple(map(float, v)) for v in V], [], F)
    me.materials.append(MAT[mk])
    ob = bpy.data.objects.new(f"{NAME}_{pname}", me)
    scene.collection.objects.link(ob)
    ob.parent = root
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    for v in me.vertices:                    # grounded: nothing under the floor
        if v.co.z < 0.0:
            v.co.z = 0.0
    print("PART", pname, len(me.vertices), len(me.polygons))
    objs.append(ob)

for o in objs:                               # UVs per part, then one shared atlas
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(70), island_margin=0.0, area_weight=0.0, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")

if PREVIEW:
    bpy.ops.object.select_all(action="DESELECT")
    for o in [root] + objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "bush_preview.glb"), export_format="GLB", use_selection=True,
                              export_yup=True, export_cameras=False, export_lights=False, export_animations=False)
    pts = np.array([o.matrix_world @ v.co for o in objs for v in o.data.vertices])
    print("PREVIEW_SIZE", (pts.max(0) - pts.min(0)).round(3).tolist(), pts.min(0).round(3).tolist())
    print("PREVIEW_TRIS", {o.name: len(o.data.polygons) for o in objs})
    sys.exit(0)

# ---------------------------------------------------------------- painted bake (method of rock R003 / tent T002)
PAINT, NPAINT = 2048, 2048
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.seed = 0
scene.render.threads_mode = "FIXED"
scene.render.threads = 8
wbake = bpy.data.worlds.new("bake_world")
wbake.use_nodes = True
wbake.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
scene.world = wbake

bpy.ops.object.select_all(action="DESELECT")
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.pack_islands(rotate=True, margin=0.002)
bpy.ops.object.mode_set(mode="OBJECT")


def uv_overlap_px(objects, n=1024):
    """Atlas texels whose centres fall inside two faces (same part or different parts); numpy raster of the UVs."""
    hits = np.zeros((n, n), dtype=np.int16)
    for o in objects:
        uvd = np.array([l.uv for l in o.data.uv_layers.active.data], np.float64) * n
        for p in o.data.polygons:
            uv = uvd[list(p.loop_indices)]
            for t in range(1, len(uv) - 1):
                a, b, c = uv[0], uv[t], uv[t + 1]
                x0, x1 = max(0, int(min(a[0], b[0], c[0]))), min(n - 1, int(max(a[0], b[0], c[0])) + 1)
                y0, y1 = max(0, int(min(a[1], b[1], c[1]))), min(n - 1, int(max(a[1], b[1], c[1])) + 1)
                dd = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                if abs(dd) < 1e-12:
                    continue
                X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
                l1 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / dd
                l2 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / dd
                hits[y0:y1 + 1, x0:x1 + 1] += ((l1 >= -1e-9) & (l2 >= -1e-9) & (l1 + l2 <= 1 + 1e-9)).astype(np.int16)
    return int((hits > 1).sum())


UV_OVERLAP = uv_overlap_px(objs)
print("UV_OVERLAP_PX", UV_OVERLAP)


def new_img(name, size, float_buf=True, non_color=True):
    im = bpy.data.images.new(name, size, size, alpha=False, float_buffer=float_buf)
    if non_color:
        im.colorspace_settings.name = "Non-Color"
    return im


def set_target(img):
    for m in MAT.values():
        nt = m.node_tree
        n = nt.nodes.get("bake_target") or nt.nodes.new("ShaderNodeTexImage")
        n.name = "bake_target"
        n.image = img
        nt.nodes.active = n


def bake(kind, img, **kw):
    """Margin 0 (multi-object margin can paint over other parts' islands, found on T002); dilate afterwards."""
    set_target(img)
    scene.cycles.samples = kw.pop("samples", 1)
    bpy.ops.object.bake(type=kind, margin=0, use_clear=True, **kw)
    return np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)[..., :3]


def dilate(a, cov, steps):
    """Grow covered texels into uncovered ones, one ring per step (mean of covered 4-neighbours)."""
    a = a.copy()
    cov = cov.copy()
    flat = a.ndim == 2
    if flat:
        a = a[..., None]
    for _ in range(steps):
        acc = np.zeros_like(a)
        w = np.zeros(cov.shape, dtype=np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            acc += np.roll(a * cov[..., None], (dy, dx), (0, 1))
            w += np.roll(cov, (dy, dx), (0, 1))
        new = (~cov) & (w > 0)
        a[new] = acc[new] / w[new][:, None]
        cov = cov | new
    return a[..., 0] if flat else a


def emit_bake(name, build):
    """Bake an emission built per material by build(node_tree, key) -> colour socket."""
    saved = {}
    for key, m in MAT.items():
        nt = m.node_tree
        out = nt.nodes["Material Output"]
        saved[key] = [l.from_socket for l in out.inputs["Surface"].links]
        em = nt.nodes.new("ShaderNodeEmission")
        em.name = "tmp_emit"
        nt.links.new(build(nt, key), em.inputs["Color"])
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    r = bake("EMIT", new_img(name, PAINT), samples=4)
    for key, m in MAT.items():
        nt = m.node_tree
        nt.links.new(saved[key][0], nt.nodes["Material Output"].inputs["Surface"])
        for n in [n for n in nt.nodes if n.name.startswith("tmp_")]:
            nt.nodes.remove(n)
    return r


MID = {"stem": 0.0, "leaf": 0.33, "fruit": 0.66}


def edge_id(nt, key):
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    geo.name = "tmp_geo"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    comb.name = "tmp_comb"
    nt.links.new(geo.outputs["Pointiness"], comb.inputs[0])
    comb.inputs[1].default_value = 0.0
    comb.inputs[2].default_value = MID[key] + 0.25          # + 0.25: texels no face covers stay 0 (coverage)
    return comb.outputs[0]


def position(nt, key):
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    geo.name = "tmp_geo"
    return geo.outputs["Position"]


wbake.light_settings.distance = 0.03                     # small AO: between leaves, under a leaf, the calyx dimple
ao = bake("AO", new_img("bake_ao", PAINT), samples=128)[..., 0]
wbake.light_settings.distance = 0.20                     # large AO: inside the bush, valleys between the groups
ao_big = bake("AO", new_img("bake_ao_big", PAINT), samples=96)[..., 0]
nobj = bake("NORMAL", new_img("bake_nobj", PAINT), normal_space="OBJECT", samples=1) * 2.0 - 1.0
img_n = new_img(f"{BASE}_normal", NPAINT, float_buf=False)
nt_tan = bake("NORMAL", img_n, normal_space="TANGENT", samples=4)
eh = emit_bake("bake_edge", edge_id)
pos = emit_bake("bake_pos", position)


def soften(a, n=2):
    for _ in range(n):
        p = np.pad(a, 1, mode="edge")
        a = sum(p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9.0
    return a


COV = eh[..., 2] > 0.1
DIL = 8
ao, ao_big, nobj, eh, pos = (dilate(x, COV, DIL) for x in (ao, ao_big, nobj, eh, pos))
nt_tan = dilate(nt_tan, COV, DIL)
img_n.pixels.foreach_set(np.concatenate([nt_tan, np.ones(nt_tan.shape[:2] + (1,))], axis=2).astype(np.float32).ravel())
img_n.update()
COVERAGE = round(float(COV.mean()), 4)
print("BAKE_COVERAGE", COVERAGE)
point, mid = soften(eh[..., 0], 2), eh[..., 2] - 0.25
KEYS = np.array(list(MID.values()))
near = KEYS[np.abs(mid[..., None] - KEYS).argmin(-1)]
is_leaf = (near == MID["leaf"])[..., None]
is_fruit = (near == MID["fruit"])[..., None]
ao = soften(ao, 1)
ao_big = soften(ao_big, 3)
convex = sstep(0.505, 0.56, point)
up = np.clip(nobj[..., 2], 0, 1)
down = np.clip(-nobj[..., 2], 0, 1)
P = pos.reshape(-1, 3).astype(np.float32)
tint = vnoise(P, 9.0, 51).reshape(PAINT, PAINT)            # leaf to leaf value change, about 11 cm
broad = vnoise(P, 3.0, 53).reshape(PAINT, PAINT)           # broad warm/cool drift over the bush
cav = np.clip(ao, 0, 1) ** 1.1
big = np.clip(ao_big, 0, 1)
side = np.clip((nobj[..., :2] * np.array([0.0, -1.0])).sum(-1), 0, 1)      # facing the front a little

# leaves: mid green, warm yellow-green on open faces that look up and out, deep green inside and between groups
LMID, LLIT, LRIM, LDEEP = lin("78A834"), lin("C2DB5A"), lin("D8E67E"), lin("26451A")
t = sstep(-0.6, 0.6, tint)[..., None]
lf = LMID * (0.84 + 0.30 * t)
wm = sstep(-0.5, 0.5, broad)[..., None]
lf = lf * (1 - 0.10 * wm) + lin("7FA431") * 0.10 * wm
# BR003: the crease between two domes, from position only (no light direction): where a texel is about as close to
# the surface of one group as to the next (normalised radii within 0.18 of each other, the nearer below 1.45)
RHO = np.stack([np.linalg.norm((P - np.array(g["c"], np.float32)) / np.array(g["r"], np.float32), axis=1) for g in GROUPS], 1)
RHO.sort(axis=1)
valley = (sstep(0.18, 0.0, RHO[:, 1] - RHO[:, 0]) * sstep(1.45, 1.0, RHO[:, 0])).reshape(PAINT, PAINT)[..., None]
# BR003: the open-face lift follows the large AO linearly (BR002 big^1.5) at 80 % (BR002 70 %), so outward leaves on
# the denser BR003 bush stay as light as BR002's while the gaps go deeper
open_ = (np.clip(0.35 + 0.9 * up + 0.25 * side, 0, 1) * big * cav)[..., None] * (1 - 0.5 * valley)
lf = lf * (1 - 0.80 * open_) + LLIT * 0.80 * open_
rim = (convex * big * cav)[..., None]
lf = lf * (1 - 0.25 * rim) + LRIM * 0.25 * rim
lf = lf * (1 - 0.30 * down[..., None])
deep = (1 - cav[..., None] ** 1.25 * big[..., None] ** 0.8)         # BR003: a little deeper between sprays (BR002 cav^1)
lf = lf * (1 - 0.58 * deep) + LDEEP * 0.58 * deep                   # BR003 58 % (BR002 68 %), with the gap term below
lf = lf * (1 - 0.40 * valley) + LDEEP * 0.40 * valley
gapd = sstep(0.25, 0.60, 1 - cav)[..., None]                         # BR003: the gaps between sprays (short AO only)
lf = lf * (1 - 0.35 * gapd) + LDEEP * 0.35 * gapd
# berries: blue with a restrained bloom (a little grey-blue over all, a broad soft lift on top), deep blue round the
# calyx and where they sit in the leaves; no specular highlight painted
FMID, FBLOOM, FTOP, FDEEP = lin("3A5FC4"), lin("7086BC"), lin("93ACE6"), lin("16245E")
FLIGHT, FINDIGO = lin("4C78D6"), lin("3A4FB8")
# BR003: gentle per-berry variation: value +-7 % and up to a quarter of the way to a lighter or a deeper blue
fr = np.broadcast_to(FMID * 0.88 + FBLOOM * 0.12, P.shape).copy()
fi = np.where(is_fruit.reshape(-1))[0]
own = np.argmin(np.linalg.norm(P[fi, None, :] - BC[None].astype(np.float32), axis=2), axis=1)
vrs = np.random.RandomState(SEED * 7 + 3)
bval, bhue = vrs.uniform(0.93, 1.07, len(BC)), vrs.uniform(-1, 1, len(BC))
toward = np.where(bhue[:, None] > 0, FLIGHT[None], FINDIGO[None])
fr[fi] = (fr[fi] * (1 - 0.25 * np.abs(bhue[own])[:, None]) + toward[own] * 0.25 * np.abs(bhue[own])[:, None]) * bval[own][:, None]
fr = fr.reshape(PAINT, PAINT, 3)
top = (sstep(0.10, 0.85, up) * big)[..., None]                    # BR003: broader bloom lift (BR002 0.15 to 0.9, 30 %)
fr = fr * (1 - 0.40 * top) + FTOP * 0.40 * top
fd = (1 - cav[..., None]) ** 0.8
fr = fr * (1 - 0.75 * fd) + FDEEP * 0.75 * fd
fr = fr * (0.72 + 0.28 * big[..., None]) * 0.86                    # BR003: berries sit higher and catch more light;
                                                                    # x 0.86 keeps the blue mid tones at BR002's
# stems: warm brown bark, darker where they enter the bush
SB, SD = lin("6E4628"), lin("33200F")
sd = (1 - cav[..., None] * big[..., None])
st = SB * (1 - 0.6 * sd) + SD * 0.6 * sd
paint = np.where(is_leaf, lf, np.where(is_fruit, fr, st))
paint = np.clip(paint, 0, 1)
paint = np.where(paint <= 0.0031308, paint * 12.92, 1.055 * np.power(paint, 1 / 2.4) - 0.055)
img_p = bpy.data.images.new(f"{BASE}_albedo", PAINT, PAINT, alpha=False)
img_p.pixels.foreach_set(np.concatenate([paint, np.ones(paint.shape[:2] + (1,))], axis=2).astype(np.float32).ravel())
img_p.update()
img_p.pack()
img_n.pack()

PBR = {"stem": (0.90, 0.15, 0.0), "leaf": (0.72, 0.25, 0.0), "fruit": (0.35, 0.30, 0.0)}   # roughness, specular, metallic (BR003 fruit 0.50 to 0.35)
for key, m in MAT.items():
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = img_p
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    tn = nt.nodes.new("ShaderNodeTexImage")
    tn.image = img_n
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value, b.inputs["Specular"].default_value, b.inputs["Metallic"].default_value = PBR[key]
for im in list(bpy.data.images):
    if im not in (img_p, img_n):
        bpy.data.images.remove(im)
scene.world = None

bpy.ops.object.select_all(action="DESELECT")
for o in [root] + objs:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f"{BASE}.glb"), export_format="GLB", use_selection=True,
                          export_apply=True, export_yup=True, export_cameras=False, export_lights=False,
                          export_animations=False, export_extras=False, export_materials="EXPORT",
                          export_texcoords=True, export_normals=True, export_tangents=True, export_colors=False,
                          export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{BASE}.blend"), compress=True)

tri = lambda o: len(o.data.polygons)
pts = np.array([o.matrix_world @ v.co for o in objs for v in o.data.vertices])
mn, mx = pts.min(0), pts.max(0)
info = {"version": "BR003", "seed": SEED,
        "parts": {o.name: {"tris": tri(o), "materials": [m.name for m in o.data.materials]} for o in objs},
        "total_tris": sum(tri(o) for o in objs),
        "bounds_blender": {"min": [round(float(c), 4) for c in mn], "max": [round(float(c), 4) for c in mx],
                           "size": [round(float(c), 4) for c in (mx - mn)]},
        "guide_m": {"width": GUIDE[0], "depth": GUIDE[1], "height": GUIDE[2]},
        "composition": LOG,
        "groups": GROUPS,
        "paint_atlas_px": PAINT, "paint_coverage": COVERAGE, "uv_overlap_px_1024": UV_OVERLAP,
        "bunches": [{"group": b[0], "azimuth_deg": b[1], "v": b[2], "size": b[3], "where": b[4]} for b in BUNCHES],
        "deep": [{"group": d[0], "azimuth_deg": d[1], "v": d[2], "where": d[3]} for d in DEEP],
        "berries": [{"centre_blender_m": [round(float(x), 4) for x in c], "radius_m": round(float(r), 4), **bi}
                    for (c, n, r), bi in zip(BERRIES, BINFO)],
        "clearance_m": {"leaf_to_berry_skin": CLEAR_LEAF, "twig_to_berry_skin": CLEAR_TWIG, "between_bunches": BUNCH_GAP},
        "footprint_half_box_m": list(BOX), "triangle_cap_for_cover_leaves": TRI_CAP,
        "fruit_paint": {"value": [round(float(v), 3) for v in bval], "hue_shift": [round(float(h), 3) for h in bhue],
                        "roughness": PBR["fruit"][0]}}
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, f"{BASE}_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
