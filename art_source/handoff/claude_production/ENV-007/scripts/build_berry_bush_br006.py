"""ENV-007 berry bush BR006 builder (Fable). Answers Codex 9e8b1de (repair BR005's self-intersecting leaf shells
only; keep BR005's outline, leaf placement, fruit, stalks, palette, roughness, scale and parts; re-bake). Then stop
for native review.

No original PC berry source is in the shared channel; authored from the approved reference only (the lower-left berry
shrubs). REVIEW guide from Codex's local manifest: width 0.80 m, height 0.65 m, depth 0.70 m; grounded centre pivot,
identity root, Godot Y-up, front +Z. No collider, reach, placement, yield, regrowth or save ID in the file.

This is BR005's builder (build_berry_bush_br005.py, whose header lists the BR005 passes; BR004's header describes
the rest) with one change. A leaf is a closed shell: a top skin, a rounded rim each side and a bottom skin over a
cupped section. In BR005 the bottom skin had fewer section samples than the top (196-triangle leaves 3 under 7,
132-triangle leaves 2 under 5, 120-triangle leaves 2 under 4), so where the cup was deep the bottom ran straight from
rim to rim above the top's lowest point and the two skins crossed (Codex: 162 of 270 leaves). In BR006 both skins use
the same samples (full -1, -0.5, 0, 0.5, 1; mid -1, -1/3, 1/3, 1; lite -1, 0, 1), each bottom point straight below
its top point, and each cell between two rings is split along the same diagonal on both skins. The bottom point stays
where BR005's bottom skin was, except where the top comes down to within 0.3 of the leaf thickness of it; there it
sits that far under the top. A first full build put the bottom a full thickness under the top everywhere (the cup
followed underneath): no shell crossed, but the lower skins hung up to about a centimetre below BR005's and leaf
pieces touching each other rose from 208 to 260 pairs (Codex's welded count), so the bottom is kept as high as the top
allows. Triangles per leaf: full 196 and lite 120 as before, mid 144 (BR005 132).

Placement is unchanged: every leaf is placed, tested and repaired with BR005's meshes, by the same code and random
draws, and only at the end is each rebuilt in place from the exact aim, direction, tilt, scale and roll it was kept
with (a rebuild with BR005's sampling must give back its vertices, or the leaf is left as it was and logged). The
fruit and stalk clearance is tested again on each rebuilt leaf; where the new bottom reaches a berry or a stalk, the
leaf is rebuilt with its cup 0.75, 0.5, 0.25 or 0 as deep, the first that clears. Where a rebuilt leaf reaches below 4 mm,
it is turned up about its base until it clears (BR005 clamped each vertex to 4 mm, pressing both skins onto one plane).
Painted bake on the corrected geometry.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_berry_bush_br006.py -- <out_dir> [seed]
  blender -t 1 -b <out_dir>/berry_bush_br006.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/berry_bush_br006.glb
  BUSH_PREVIEW=1 ...: geometry only, writes bush_preview.glb (not a delivery).

Blender Z-up metres, pivot at the footprint centre on the ground, front towards -Y = Godot +Z:
  ENV007_BerryBush_BR006            identity root empty
    ENV007_BerryBush_BR006_Stems    twigs and fruit stalks                      bush_stem
    ENV007_BerryBush_BR006_Foliage  leaves and the hidden inner core            bush_leaf
    ENV007_BerryBush_BR006_Berries  berries                                     bush_berry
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
NAME = "ENV007_BerryBush_BR006"
BASE = "berry_bush_br006"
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
RINGS["mid"] = (0.0, 0.10, 0.30, 0.55, 0.78, 0.94)  # BR005: small leaves, 132 triangles (full 196, lite 120)
TOP_S["mid"] = (-1.0, -0.5, 0.0, 0.5, 1.0)
BOT_S["mid"] = (1.0, -1.0)
# BR006: one list of section samples for both skins (top -1 to +1, bottom +1 to -1), each bottom point straight under
# its top point, so the two skins cannot cross (BR005: bottom 3 or 2 samples under a top of 7, 5 or 4). Triangles per
# leaf: full 196 (as BR005), mid 144 (BR005 132), lite 120 (as BR005).
MATCHED_S = {"full": (-1.0, -0.5, 0.0, 0.5, 1.0), "mid": (-1.0, -1.0 / 3.0, 1.0 / 3.0, 1.0), "lite": (-1.0, 0.0, 1.0)}
MIN_SHELL = 0.3        # BR006: least shell thickness where the top dips towards BR005's bottom, x leaf thickness
RIM_A = (math.radians(42), math.radians(-42))


def leaf_outline(t):
    """Half-width fraction: broad oval, widest a little below the middle, blunt rounded tip, short narrow base."""
    base = 0.12 + 0.88 * float(sstep(0.0, 0.24, t))              # a short petiole easing into the blade
    return np.sin(math.pi * min(1.0, t ** 0.86)) ** 0.62 * (1.0 - 0.06 * t) * base


def leaf_mesh(L, W, cup, fold, bend, twist, th, curl=0.0, res="full", matched=False):
    """Leaf in its local frame: x along the blade (0..L), y across, z the blade's upper side.
    Section: a continuous broad cup (cup x half-width at the rim) with a shallow, rounded central groove (fold, soft
    over the middle 0.3 of the half-width), so there is no V and no flat halves. Half-thickness th/2 at the midrib,
    easing to a rounded rim of radius 0.34 th. bend: the tip curls up (+) or down (-) by bend x L; curl: the two
    halves roll a little up (+) towards the tip; twist: radians about the blade, growing towards the tip."""
    # ring order: top from -1 to +1, rim at +1 (upper, lower), bottom from +1 to -1, rim at -1 (lower, upper)
    top_s = MATCHED_S[res] if matched else TOP_S[res]
    bot_s = MATCHED_S[res][::-1] if matched else BOT_S[res]
    order = [("top", s) for s in top_s] + [("rimR", a) for a in RIM_A] + \
            [("bot", s) for s in bot_s] + [("rimL", a) for a in RIM_A[::-1]]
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

        def bot_br005(s):
            # BR005's lower skin at s: straight between its own samples (BOT_S, +1 to -1)
            bs = BOT_S[res]
            for s0, s1 in zip(bs[:-1], bs[1:]):
                if s1 <= s <= s0:
                    w = (s - s1) / (s0 - s1) if s0 > s1 else 0.0
                    return (1 - w) * (prof(s1) - half(s1)) + w * (prof(s0) - half(s0))
            return prof(s) - half(s)

        ring = []
        for kind, s in order:
            if kind == "top":
                y, z = s * span, prof(s) + half(s)
            elif kind == "bot" and matched:
                # BR006: the lower skin stays where BR005 had it, except where the upper skin comes down to within
                # MIN_SHELL x th of it; there it runs that far under the upper skin. Each lower point lies straight
                # under its upper point, so the two skins cannot cross.
                y, z = s * span, min(bot_br005(s), prof(s) + half(s) - MIN_SHELL * th_t)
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
            if not matched:
                F.append((a[k], a[k1], b[k1], b[k]))
            elif order[k][0] == "bot":            # BR006: the same diagonal in (t, s) as the top skin above it
                F += [(a[k], a[k1], b[k]), (a[k1], b[k1], b[k])]
            else:
                F += [(a[k], a[k1], b[k1]), (a[k], b[k1], b[k])]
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
LOG = {"berries": 0, "clusters": 0, "leaves_outer": 0, "leaves_inner": 0, "leaves_dropped_buried": 0, "twigs": 0,
       "spray_twigs_skipped_for_fruit": 0, "base_twigs_reaimed_for_fruit": 0}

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


def hits_fruit_except(P, radius, skip=()):
    """BR004: True if the polyline P, as a tube of this radius, comes within CLEAR_TWIG of a berry not in skip."""
    P = np.asarray(P, np.float64)
    m = np.ones(len(BC), bool)
    m[list(skip)] = False
    if not m.any():
        return False
    return bool(np.any(seg_dist(BC[m], P[:-1], P[1:]) < (BR[m] + radius + CLEAR_TWIG)[:, None]))


# ---------------------------------------------------------------- base twigs (BR004: built before the leaves)
# short brown woody stems from the base into each group, partly visible under the lowest leaves; the fruit stalks
# branch off them, so they are built first and their centre lines kept
TWIGS = []                                                             # (centre line, radius at start, at end)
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
        P = bez(b0, mid, tgt, 9)
        V, F = tube(P, r0, 0.006)
        STEM.add(V, F)
        TWIGS.append((P, r0, 0.006))
        LOG["twigs"] += 1
        if side:                                                           # a side twig
            P = bez(s, (s + e) / 2 + UP * 0.02, e, 5)
            V, F = tube(P, 0.007, 0.004)
            STEM.add(V, F)
            TWIGS.append((P, 0.007, 0.004))
            LOG["twigs"] += 1

# ---------------------------------------------------------------- fruit stalks (BR004)
# Each bunch hangs on a short woody rachis that branches off the nearest base twig and runs behind its berries; each
# berry has a short tapered pedicel from the rachis to the back of the berry, opposite the calyx, ending 4 mm inside
# the skin. The three deep berries each have their own rachis with one pedicel. Nothing passes through another berry.
RACHIS = (0.0050, 0.0032)                     # radius where it leaves the twig, and at its tip
PED = (0.0027, 0.0020)                        # pedicel radius at the rachis and at the berry
INSERT = 0.004                                # the pedicel ends this far inside the berry's back
BEHIND = 0.012                                # the rachis runs this far behind the berries' backs (first try)
STALKS = []                                   # per rachis: berries, start on the twig, lengths


def chaikin(P, rounds=2):
    P = np.asarray(P, np.float64)
    for _ in range(rounds):
        Q = [P[0]]
        for a, b in zip(P[:-1], P[1:]):
            Q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        Q.append(P[-1])
        P = np.array(Q)
    return P


def resample(P, step):
    P = np.asarray(P, np.float64)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    t = np.linspace(0, s[-1], max(2, int(math.ceil(s[-1] / step)) + 1))
    return np.stack([np.interp(t, s, P[:, k]) for k in range(3)], axis=1)


TQ, TRQ = [], []
for P, r0, r1 in TWIGS:
    Pd = resample(P, 0.006)
    TQ.append(Pd)
    TRQ.append(np.linspace(r0, r1, len(Pd)))
TQ, TRQ = np.concatenate(TQ), np.concatenate(TRQ)
TQ_OK = TRQ >= RACHIS[0] + 0.0008                                      # the rachis starts inside the twig
FRUIT_SETS = [[i for i in range(len(BERRIES)) if BINFO[i]["bunch"] == bi] for bi in range(len(BUNCHES))] + \
             [[i] for i in range(len(BERRIES)) if BINFO[i]["bunch"] == -1]
STALK_P, STALK_RR = [], []                                             # pedicel samples for the leaf clearance test
for idx in FRUIT_SETS:
    done = None
    for behind in (BEHIND, BEHIND + 0.008, BEHIND + 0.016, BEHIND + 0.026, BEHIND + 0.040):
        Rk = {i: BC[i] - BN[i] * (0.9 * BR[i] + behind) for i in idx}
        if any(np.any(np.linalg.norm(BC - Rk[i], axis=1) < BR + RACHIS[1] + CLEAR_TWIG) for i in idx):
            continue
        dq = {i: np.linalg.norm(TQ[TQ_OK] - Rk[i], axis=1) for i in idx}
        entry = min(idx, key=lambda i: dq[i].min())
        order, left = [entry], [i for i in idx if i != entry]
        while left:                                                        # greedy chain behind the bunch
            nxt = min(left, key=lambda i: np.linalg.norm(Rk[i] - Rk[order[-1]]))
            order.append(nxt)
            left.remove(nxt)
        chain = [Rk[i] for i in order]
        if len(chain) > 1 and hits_fruit_except(np.array(chain), RACHIS[1]):
            continue
        cands = np.argsort(dq[entry])[:16]
        nb = unit(np.mean([BN[i] for i in idx], axis=0))
        for ci in cands:
            q = TQ[TQ_OK][ci]
            for bow in (-nb * 0.035, -nb * 0.02 + UP * 0.01, UP * 0.015):      # inward first: the leg stays hidden
                leg = bez(q, 0.5 * (q + chain[0]) + bow, chain[0], 7)
                if hits_fruit_except(leg, RACHIS[0]):
                    continue
                tail = [chain[-1] + unit(chain[-1] - (chain[-2] if len(chain) > 1 else leg[-2])) * 0.008]
                path = resample(chaikin(np.concatenate([leg, np.array(chain[1:] + tail).reshape(-1, 3)]), 2), 0.016)
                if hits_fruit_except(path, RACHIS[0]):
                    continue
                done = (q, path, order, behind)
                break
            if done:
                break
        if done:
            break
    if done is None:
        LOG["stalks_failed"] = LOG.get("stalks_failed", []) + [idx]
        continue
    q, path, order, behind = done
    V, F = tube(path, RACHIS[0], RACHIS[1], sides=5)
    STEM.add(V, F)
    Pr = resample(path, 0.005)
    Pr = Pr[np.linalg.norm(Pr - q, axis=1) > 0.5 * np.linalg.norm(path[0] - path[-1])]     # not the deep first leg
    STALK_P.append(Pr)
    STALK_RR.append(np.linspace(RACHIS[0], RACHIS[1], len(Pr)))
    peds = []
    for i in order:
        R = BC[i] - BN[i] * (0.9 * BR[i] + behind)
        S = path[np.argmin(np.linalg.norm(path - R, axis=1))]
        A_in = BC[i] - BN[i] * (0.9 * BR[i] - INSERT)
        for out in (0.010, 0.006, 0.014):
            A_out = BC[i] - BN[i] * (0.9 * BR[i] + out)
            P = bez(S, A_out, A_in, 6)
            if not hits_fruit_except(P, PED[0], skip=(i,)):
                break
        else:
            LOG["pedicels_touching_other_fruit"] = LOG.get("pedicels_touching_other_fruit", 0) + 1
        V, F = tube(P, PED[0], PED[1], sides=5)
        STEM.add(V, F)
        Pd = resample(P, 0.004)
        keep = np.linalg.norm(Pd - BC[i], axis=1) > BR[i] * 0.9 + 0.002        # the part outside the berry
        STALK_P.append(Pd[keep])
        STALK_RR.append(np.full(int(keep.sum()), PED[0]))
        peds.append(round(float(np.sum(np.linalg.norm(np.diff(P, axis=0), axis=1))), 4))
    STALKS.append({"berries": [int(i) for i in order], "from_twig_at": [round(float(x), 4) for x in q],
                   "behind_m": behind, "rachis_length_m": round(float(np.sum(np.linalg.norm(np.diff(path, axis=0), axis=1))), 4),
                   "pedicel_length_m": peds})
STALK_P = np.concatenate(STALK_P) if STALK_P else np.zeros((0, 3))
STALK_RR = np.concatenate(STALK_RR) if STALK_RR else np.zeros(0)
LOG["stalk_rachises"] = len(STALKS)
LOG["stalk_pedicels"] = int(sum(len(s["berries"]) for s in STALKS))
_blocks_fruit_br003 = blocks_fruit


def blocks_fruit(Vw, F):
    """BR004: as BR003, and a leaf may not come within 1.5 mm of a pedicel's or (behind the bunch) a rachis's surface."""
    if _blocks_fruit_br003(Vw, F):
        return True
    if len(STALK_P):
        near = np.where(np.linalg.norm(STALK_P - Vw.mean(0), axis=1) < 0.16)[0]
        if near.size:
            T = Vw[tri_index(F)]
            dist = point_tri_dist(STALK_P[near], T[:, 0], T[:, 1], T[:, 2])
            if np.any(dist < (STALK_RR[near] + 0.0015)[:, None]):
                LOG["leaf_tries_refused_stalk"] = LOG.get("leaf_tries_refused_stalk", 0) + 1
                return True
    return False
# ---------------------------------------------------------------- leaf to leaf piercing (BR004)
def tris_of(part):
    return sum(len(f) - 2 for f in part.F)


def cam_dir(el, yaw):
    el, yaw = math.radians(el), math.radians(yaw)
    return np.array([math.cos(el) * math.sin(yaw), -math.cos(el) * math.cos(yaw), math.sin(el)])


CAMS = {"front": cam_dir(39.8, 0), "side": cam_dir(35, 31)}                 # the two play cameras (BR003)
VIEWS = {**CAMS, "alt": cam_dir(25, 220), "low": cam_dir(12, 0)}           # BR004: piercing seen from any of these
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


class LeafIndex:
    """BR004: the placed leaves (the hidden core excluded), each with a BVH, so a leaf can be tested for piercing:
    triangles of two different leaves that intersect (BVH overlap). The leaves of one spray share one exact base
    vertex at the spray's twig end; their contacts within 3 cm of that base are where they join, not counted."""

    def __init__(self):
        self.C, self.R, self.items = np.zeros((0, 3)), np.zeros(0), []

    @staticmethod
    def _bvh(Vw, F):
        TI = tri_index(F)
        return TI, BVHTree.FromPolygons(Vw.tolist(), TI.tolist(), all_triangles=True)

    def contacts(self, Vw, F, spray=None, base=None, skip=-1):
        """(point, leaf index) for every intersecting triangle pair between a candidate and the placed leaves."""
        if not self.items:
            return []
        c = Vw.mean(0)
        r = float(np.linalg.norm(Vw - c, axis=1).max())
        near = np.where(np.linalg.norm(self.C - c, axis=1) < self.R + r)[0]
        TI, bvh = None, None
        out = []
        for k in near:
            if k == skip:
                continue
            if bvh is None:
                TI, bvh = self._bvh(Vw, F)
            b2, T2, tag2, sp2, base2 = self.items[k]
            for i, j in bvh.overlap(b2):
                p = 0.5 * (Vw[TI[i]].mean(0) + T2[j].mean(0))
                if spray is not None and sp2 == spray and np.linalg.norm(p - base) < 0.03:
                    continue
                out.append((p, int(k)))
        return out

    def put(self, Vw, F, tag, spray, base, k=None):
        TI, bvh = self._bvh(Vw, F)
        item = (bvh, Vw[TI], tag, spray, base)
        c = Vw.mean(0)
        r = float(np.linalg.norm(Vw - c, axis=1).max())
        if k is None:
            self.items.append(item)
            self.C = np.vstack([self.C, c])
            self.R = np.append(self.R, r)
        else:
            self.items[k] = item
            self.C[k], self.R[k] = c, r


LIDX = LeafIndex()
LEAVES = []                               # BR004: per leaf: vertices, faces, pass, spray, base and its aim
DEEP_CONTACT = 0.88                       # a contact deeper than this (normalised dome radius) sits behind the shell


def depth_norm(p):
    return min(group_norm(p, g) for g in GROUPS)


def add_leaf(Vw, F, b, tag, sid, aim):
    LEAVES.append({"V": Vw, "F": F, "tag": tag, "spray": sid, "base": b, "aim": aim})
    LIDX.put(Vw, F, tag, sid, b)


def leaf_tris():
    return sum(len(tri_index(L_["F"])) for L_ in LEAVES)


R_BEND = [1.15 * 0.5 * (g["r"][0] + g["r"][1]) for g in GROUPS]


def leaf_shape(L, gi, crown):
    """BR004: softer blades. A rounded cup, a faint central groove (BR003 0.03 to 0.07), little twist (BR003 +-0.25)
    and edge roll (BR003 0.10 to 0.50), and a tip that bends down with the dome (from the group's radius) so the blade
    lies along the surface instead of standing off it."""
    bend = -0.55 * L / (2 * R_BEND[gi]) - 0.04 * crown + rng.uniform(-0.03, 0.03)
    shape = (rng.uniform(0.18, 0.28), rng.uniform(0.010, 0.030), bend, rng.uniform(-0.12, 0.12), rng.uniform(0.007, 0.009))
    return shape, rng.uniform(0.05, 0.25)


EXTRA = {None: None, "occludes_fruit": occludes_fruit}


def make_leaf(aim, a, e, sc, roll):
    base, tu, ts, n, a_c, e_c, L, W, shape, curl, res, back, extra = aim
    d = unit((math.cos(a) * tu + math.sin(a) * ts) * math.cos(e) + n * math.sin(e))
    V, F = leaf_mesh(L * sc, W * sc, *shape, curl=curl, res=res)
    b = base - d * L * sc * back
    Vw = place(V, b + d * 0.006, d, n, roll)
    Vw[-1] = b                                                  # the exact base vertex (one per spray)
    Vw[:, 2] = np.maximum(Vw[:, 2], 0.004)
    MADE[id(Vw)] = (aim, a, e, sc, roll)                        # BR006: to rebuild the same leaf with matched skins
    return Vw, F, b


MADE = {}


def remake_leaf(made, matched=True):
    """BR006: the same leaf (aim, direction, tilt, scale and roll as placed) with both skins on matched samples."""
    aim, a, e, sc, roll = made
    base, tu, ts, n, a_c, e_c, L, W, shape, curl, res, back, extra = aim
    d = unit((math.cos(a) * tu + math.sin(a) * ts) * math.cos(e) + n * math.sin(e))
    V, F = leaf_mesh(L * sc, W * sc, *shape, curl=curl, res=res, matched=matched)
    b = base - d * L * sc * back
    Vw = place(V, b + d * 0.006, d, n, roll)
    Vw[-1] = b
    if matched:
        TILT[0] = ground_tilt(Vw, b, d)
    Vw[:, 2] = np.maximum(Vw[:, 2], 0.004)
    return Vw, F, b


TILT = [0]


def ground_tilt(Vw, b, d):
    """BR006: a leaf that reaches below 4 mm is turned up about its base, 1 degree at a time up to 30, until it clears
    (BR005 clamped each vertex to 4 mm, which pressed both skins onto one plane where a blade ran into the ground).
    Returns the angle in degrees."""
    if Vw[:-1, 2].min() >= 0.004:
        return 0
    k = np.cross(d, UP)
    k = unit(k) if np.linalg.norm(k) > 1e-6 else unit(np.cross(d, [1.0, 0.0, 0.0]))
    R0 = Vw[:-1] - b
    for deg in range(1, 31):
        th = math.radians(deg)
        R = R0 * math.cos(th) + np.cross(k, R0) * math.sin(th) + np.outer(R0 @ k, k) * (1 - math.cos(th))
        if (b[2] + R[:, 2]).min() >= 0.004 or deg == 30:
            Vw[:-1] = b + R
            return deg



def refused(Vw, F, extra):
    if Vw[-1, 2] < 0.15 and Vw[-1, 2] - Vw[-2, 2] > 0.06:       # BR003: no low leaf hanging to the ground
        LOG["leaf_tries_refused_hanging"] += 1
        return True
    if out_of_box(Vw) or Vw[:, 2].max() > GUIDE[2] - 0.006:     # BR004: and under the guide height
        LOG["leaf_tries_refused_box"] += 1
        return True
    if blocks_fruit(Vw, F):
        LOG["leaf_tries_refused_fruit"] += 1
        return True
    if EXTRA[extra] is not None and EXTRA[extra](Vw):
        LOG["leaf_tries_refused_cover"] += 1
        return True
    return False


def try_leaf(aim, spray=None, tries=12):
    """BR004: up to 12 tries round one aim: small turns first, then wider turns, a little flatter or steeper, then
    angled a little into the dome so the blade passes under the fruit (BR003 sank the base instead, up to 10 cm, and
    those leaves came up through the shell), the last two shorter. The base stays put (for a spray it is the twig end). A try that crosses fruit or a pedicel, leaves the
    footprint, hangs, or (cover leaves) covers a berry is refused. Of the rest, the first with no contact with a placed
    leaf is kept, else the one with the fewest contacts near the surface (deep ones count a fifth)."""
    best = None
    a_c, e_c = aim[4], aim[5]
    for attempt in range(tries):
        a = a_c + (0.0 if attempt == 0 else math.radians(rng.uniform(-1, 1) * (15 if attempt < 4 else 30)))
        e = e_c * (1.0 if attempt < 4 else rng.uniform(0.6, 1.15))
        if attempt >= 8:                          # dive: from the same base, angled a little into the dome, under fruit
            e = -math.radians(rng.uniform(0, 10))
        sc = 1.0 if attempt < tries - 2 else 0.88
        Vw, F, b = make_leaf(aim, a, e, sc, math.radians(rng.uniform(-12, 12)))
        if refused(Vw, F, aim[12]):
            continue
        cts = LIDX.contacts(Vw, F, spray, b)
        if not cts:
            return Vw, F, b
        cost = sum(0.2 if depth_norm(p) < DEEP_CONTACT else 1.0 for p, _ in cts)
        if best is None or cost < best[0]:
            best = (cost, Vw, F, b)
    if best is not None:
        LOG["leaves_kept_with_contact"] += 1
        return best[1], best[2], best[3]
    return None


for k_ in ("leaf_tries_refused_hanging", "leaf_tries_refused_box", "leaf_tries_refused_fruit", "leaf_tries_refused_cover",
           "leaves_kept_with_contact", "leaves_dropped", "sprays", "sprays_turned_round_bunch"):
    LOG[k_] = 0
BUNCH_C = []                                          # centre and reach of each bunch, for the flow of the sprays
for bi in range(len(BUNCHES)):
    P = np.array([BERRIES[i][0] for i in range(len(BERRIES)) if BINFO[i]["bunch"] == bi])
    BUNCH_C.append((P.mean(0), float(np.max(np.linalg.norm(P - P.mean(0), axis=1)))))
SPRAY_PTS = []
SPRAY_GAP = 0.12                                      # BR004: outer spray points at least this far apart


def leaf_layer(shrink, frac, Lr, tag, res):
    """Leaves come in sprays: a short twig ends at the dome surface and 3 to 5 leaves fan out from it, the middle one
    longest. BR004: fewer, larger outer sprays kept apart; next to a bunch the spray turns to point away from it, so
    the leaves frame the fruit; the leaves of a spray fan like cards, each a little steeper than the one before, so
    they overlap without cutting through each other."""
    for gi, g in enumerate(GROUPS):
        gs = {"c": g["c"], "r": tuple(np.array(g["r"]) * shrink), "m": g["m"]}
        N = max(3, int(round(g["n"] * frac)))
        for k in range(N):
            best = None
            for t in range(8 if tag == "leaves_outer" else 1):
                ju = rng.uniform(-0.5, 0.5) / N if t else 0.0
                u = (k * 0.6180339887 + rng.uniform(-0.09, 0.09) + ju) % 1.0
                v = min(0.06 + 0.92 * (k + 0.5) / N + rng.uniform(-0.05, 0.05) + ju, 0.97)
                p, n = dome_point(gs, u, v)
                dmin = min([float(np.linalg.norm(p - q)) for q in SPRAY_PTS] or [1.0])
                bclear = float(np.min(np.linalg.norm(BC - p, axis=1) - BR))
                if tag == "leaves_outer" and bclear < 0.02:
                    dmin = bclear - 1.0                   # BR004: not right under a berry
                if best is None or dmin > best[0]:
                    best = (dmin, v, p, n)
                if dmin >= SPRAY_GAP:
                    break
            _, v, p, n = best
            others = [h for h in GROUPS if h is not g]
            if any(np.linalg.norm((p - np.array(h["c"])) / (np.array(h["r"]) * shrink)) < 0.90 for h in others):
                LOG["leaves_dropped_buried"] += 1
                continue
            if v < (0.17 if shrink == 1.0 else 0.24) and np.dot(n, FRONT) > 0.35:
                continue                                  # the front base stays open: the woody stems show
            valley = float(sstep(1.25, 0.95, min(group_norm(p, h, shrink) for h in others)))
            tu = UP - np.dot(UP, n) * n
            tu = tu / np.linalg.norm(tu) if np.linalg.norm(tu) > 1e-3 else unit(np.cross(n, [1.0, 0, 0]))
            ts = np.cross(n, tu)
            crown = float(sstep(0.55, 0.90, v))
            a0 = math.radians(rng.uniform(-65, 65) + crown * rng.uniform(-115, 115))     # BR004: crown sprays radiate
            if tag == "leaves_outer":
                for cb, reach in BUNCH_C:                 # BR004: point away from a bunch next to the spray
                    away = (p - cb) - np.dot(p - cb, n) * n
                    if np.linalg.norm(p - cb) < reach + 0.12 and np.linalg.norm(away) > 1e-3:
                        a0 = math.atan2(float(np.dot(away, ts)), float(np.dot(away, tu))) + math.radians(rng.uniform(-20, 20))
                        LOG["sprays_turned_round_bunch"] += 1
                        break
            m = rng.choice((3, 3, 4, 4, 4, 5)) if tag == "leaves_outer" else rng.choice((2, 3, 3, 4))
            spread = math.radians(rng.uniform(28, 40))
            ssz = rng.uniform(0.88, 1.12)
            base = p - n * (0.010 + 0.008 * valley)
            LOG["sprays"] += 1
            sid = LOG["sprays"]
            if tag == "leaves_outer":
                SPRAY_PTS.append(p)
            placed = 0
            e_lo = rng.uniform(6, 12) * (1.0 - 0.4 * crown) * (1.0 - 0.3 * valley)
            for j in range(m):
                Lj = rng.uniform(*Lr) * ssz * (1.0 - 0.12 * v) * (0.92 if gi else 1.0)
                Lj *= 1.0 - 0.16 * abs(j - (m - 1) / 2) / max(1, (m - 1) / 2)        # the middle leaf longest
                W = Lj * rng.uniform(0.66, 0.78)              # broad ovals
                shape, curl = leaf_shape(Lj, gi, crown)
                a_c = a0 + (j - (m - 1) / 2) * spread + math.radians(rng.uniform(-5, 5))
                e_c = math.radians(e_lo + 3.5 * j)               # cards: each leaf a little steeper than the last
                aim = (base, tu, ts, n, a_c, e_c, Lj, W, shape, curl, res, 0.0, None)
                got = try_leaf(aim, spray=sid)
                if got is None:
                    LOG["leaves_dropped"] += 1
                    continue
                add_leaf(got[0], got[1], got[2], tag, sid, aim)
                LOG[tag] += 1
                placed += 1
            if tag == "leaves_outer" and placed:
                LOG["outer_sprays_with_leaves"] = LOG.get("outer_sprays_with_leaves", 0) + 1
            if tag == "leaves_outer" and placed:              # BR004: the spray's twig only under placed leaves
                d0 = unit(math.cos(a0) * tu + math.sin(a0) * ts)
                tw0, tw1 = p - n * 0.07, base + d0 * 0.004
                tw = bez(tw0, (tw0 + tw1) / 2 + d0 * 0.01, tw1, 4)
                if twig_hits_fruit(tw, 0.0055):           # BR003: no spray twig through a berry
                    LOG["spray_twigs_skipped_for_fruit"] += 1
                else:
                    V, F = tube(tw, 0.0055, 0.0035, sides=5)
                    STEM.add(V, F)


leaf_layer(1.00, 1.00, (0.19, 0.25), "leaves_outer", "full")
leaf_layer(0.74, 0.55, (0.16, 0.21), "leaves_inner", "lite")   # BR004: deeper (BR003 0.80), under the stalks


def fill_gaps(gap=0.05):
    """BR002: sample each dome on a fixed grid; where no leaf vertex is within gap, add one single leaf lying along
    the surface there. BR004: the leaf's base stays near the surface (BR003 sank later tries up to 13 cm, and those
    leaves came up through the shell), and it is tested for piercing like the sprays."""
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
                LV = np.concatenate([L_["V"] for L_ in LEAVES])
                if np.min(np.linalg.norm(LV - p, axis=1)) < gap:
                    continue
                tu = UP - np.dot(UP, n) * n
                tu = tu / np.linalg.norm(tu) if np.linalg.norm(tu) > 1e-3 else unit(np.cross(n, [1.0, 0, 0]))
                ts = np.cross(n, tu)
                crown = float(sstep(0.55, 0.90, v))
                Lj = rng.uniform(0.16, 0.21)
                shape, curl = leaf_shape(Lj, gi, crown)
                aim = (p - n * 0.014, tu, ts, n, math.radians(rng.uniform(-75, 75)),
                       math.radians(rng.uniform(6, 16) * (1.0 - 0.4 * crown)), Lj, Lj * rng.uniform(0.66, 0.78),
                       shape, curl, "full", 0.35, None)
                got = try_leaf(aim)
                if got is None:
                    LOG["leaves_dropped"] += 1
                    continue
                add_leaf(got[0], got[1], got[2], "leaves_fill", None, aim)
                LOG["leaves_fill"] += 1


fill_gaps(0.05)


def world_bvh(with_core=True):
    """BVH of everything built (leaves, fruit, stems and the cores) and the owner of each triangle (leaf index; -1
    fruit, -2 stems, -3 core)."""
    V_all, T_all, own, n0 = [], [], [], 0
    for k, L_ in enumerate(LEAVES):
        TI = tri_index(L_["F"])
        V_all.append(L_["V"])
        T_all.append(TI + n0)
        own.append(np.full(len(TI), k))
        n0 += len(L_["V"])
    for part, o in ((FRUIT, -1), (STEM, -2)):
        Vp, Fp = part.arrays()
        TI = tri_index(Fp)
        V_all.append(Vp)
        T_all.append(TI + n0)
        own.append(np.full(len(TI), o))
        n0 += len(Vp)
    if with_core:
        for V, F in CORE:
            TI = tri_index(F)
            V_all.append(V)
            T_all.append(TI + n0)
            own.append(np.full(len(TI), -3))
            n0 += len(V)
    bvh = BVHTree.FromPolygons(np.concatenate(V_all).tolist(), np.concatenate(T_all).tolist(), all_triangles=True)
    return bvh, np.concatenate(own)


def clear_ray(world, own, p, D, ignore=()):
    """True if a ray from just off p towards D leaves the bush (hits on leaves in ignore are passed through)."""
    o = p + D * 0.0015
    for _ in range(8):
        hit = world.ray_cast(_V(o), _V(D), 3.0)
        if hit[0] is None:
            return True
        if int(own[hit[2]]) not in ignore:
            return False
        o = np.array(hit[0]) + D * 0.0005
    return False


def cover_core(passes=5, spacing=0.04):
    """BR003: points on each core are ray tested against everything built so far; where a ray gets out, one leaf is
    laid over that point (if it clears the fruit and the footprint and does not cover a berry). BR004: tested towards
    all four review views; the leaf lies on the core itself, 2 cm off it and behind the fruit and stalks (BR003 laid it
    on the outer dome, where its tip came up through the shell); full resolution (BR003's four-point sections read as
    facets); the piercing test."""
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
    core_tris = sum(len(tri_index(F)) for _, F in CORE)
    for _ in range(passes):
        bvh, own = world_bvh()
        exposed = []
        for p, o in zip(pts, outs):
            for D in VIEWS.values():
                if np.dot(o, D) <= 0.05:
                    continue
                if clear_ray(bvh, own, p + o * 0.0025, D):
                    exposed.append((p, o))
                    break
        LOG.setdefault("core_points_exposed_by_pass", []).append(len(exposed))
        if not exposed:
            break
        done = []
        for p, o in exposed:
            if any(np.linalg.norm(p - q) < spacing for q in done):
                continue
            if leaf_tris() + tris_of(FRUIT) + tris_of(STEM) + core_tris > TRI_CAP - 200:
                LOG["cover_core_stopped_at_cap"] = True
                return
            done.append(p)
            gi = min(range(len(GROUPS)), key=lambda i: group_norm(p, GROUPS[i]))
            n = o                                         # BR004: laid on the core where it shows, 2 cm off it
            tu = UP - np.dot(UP, n) * n
            tu = unit(tu) if np.linalg.norm(tu) > 1e-3 else unit(np.cross(n, [1.0, 0, 0]))
            ts = np.cross(n, tu)
            Lj = rng.uniform(0.15, 0.19)
            shape, curl = leaf_shape(Lj, gi, 0.0)
            aim = (p + n * 0.022, tu, ts, n, math.radians(rng.uniform(-80, 80)), math.radians(rng.uniform(4, 12)),
                   Lj, Lj * rng.uniform(0.66, 0.78), shape, curl, "mid", 0.40, "occludes_fruit")   # BR005: mid (BR004 full)
            got = try_leaf(aim)
            if got is None:                               # closer to the core and smaller, behind fruit near it
                Lj *= 0.78
                aim = (p + n * 0.011,) + aim[1:6] + (Lj, Lj * rng.uniform(0.66, 0.78)) + aim[8:]
                got = try_leaf(aim)
            if got is None:
                LOG["leaves_dropped"] += 1
                continue
            add_leaf(got[0], got[1], got[2], "leaves_cover_core", None, aim)
            LOG["leaves_cover_core"] += 1


cover_core()


# ---------------------------------------------------------------- BR005: local edits after BR004's placement
# Everything above runs as in BR004 with the same seed, so BR004's berries, stalks, sprays, fill and cover leaves are
# placed exactly as before. The passes below replace the crown sprays' leaves, add a few side sprays, a fan behind the
# lowest right berry, small leaves on the visible fruit stalks and on the core where it still shows, push in the core
# where it still shows, and then the repair runs (6 rounds, BR004 5).
TRI_CAP5 = 54850                                          # BR005: the whole asset, under the 55,000 ceiling
LOG5 = {}
LOG["br005"] = LOG5
STALK_SKIP = [None]                                       # a leaf grown from a stalk may touch it near its own base
_blocks_fruit_br004 = blocks_fruit


def blocks_fruit(Vw, F):
    """BR005: as BR004, except that a leaf grown from a fruit stalk is not tested against the stalk within 2.5 cm of
    its base."""
    if STALK_SKIP[0] is None:
        return _blocks_fruit_br004(Vw, F)
    if _blocks_fruit_br003(Vw, F):
        return True
    keep = np.linalg.norm(STALK_P - STALK_SKIP[0], axis=1) > 0.025
    P, RR = STALK_P[keep], STALK_RR[keep]
    near = np.where(np.linalg.norm(P - Vw.mean(0), axis=1) < 0.16)[0]
    if near.size:
        T = Vw[tri_index(F)]
        dist = point_tri_dist(P[near], T[:, 0], T[:, 1], T[:, 2])
        if np.any(dist < (RR[near] + 0.0015)[:, None]):
            LOG["leaf_tries_refused_stalk"] = LOG.get("leaf_tries_refused_stalk", 0) + 1
            return True
    return False


def core_tris():
    return sum(len(tri_index(F)) for _, F in CORE)


def total_tris():
    return leaf_tris() + tris_of(FRUIT) + tris_of(STEM) + core_tris()


def drop_leaves(idx):
    idx = set(idx)
    LEAVES[:] = [L_ for k, L_ in enumerate(LEAVES) if k not in idx]
    LIDX.__init__()
    for L_ in LEAVES:
        LIDX.put(L_["V"], L_["F"], L_["tag"], L_["spray"], L_["base"])


def tangent_frame(n):
    tu = UP - np.dot(UP, n) * n
    tu = unit(tu) if np.linalg.norm(tu) > 1e-3 else unit(np.cross(n, [1.0, 0, 0]))
    return tu, np.cross(n, tu)


def nearest_group(p):
    return min(range(len(GROUPS)), key=lambda i: abs(group_norm(p, GROUPS[i]) - 1.0))


def spray_twig(p, n, base, d0):
    tw0, tw1 = p - n * 0.07, base + d0 * 0.004
    tw = bez(tw0, (tw0 + tw1) / 2 + d0 * 0.01, tw1, 4)
    if twig_hits_fruit(tw, 0.0055):
        LOG["spray_twigs_skipped_for_fruit"] += 1
        return False
    V, F = tube(tw, 0.0055, 0.0035, sides=5)
    STEM.add(V, F)
    return True


def crown_regrow(zmin=0.45):
    """BR005: the crown's outer sprays (spray base above 45 cm) fanned like cards into flat stacks of nearly parallel
    blades, and one broad blade showed alone at the top left. Their leaves are replaced, from the same base and twig,
    by 5 to 7 smaller ovals (12 to 15.5 cm, BR004 19 to 25) spread wider round the spray (32 to 42 degrees apart) and
    tilted out and up at alternating angles (about 4 to 24 degrees off the dome), so neighbours are not parallel, and
    none rises within 1.5 cm of the old crown's top (no thin blades standing up from behind). They keep off the play
    cameras' lines of sight to the fruit."""
    sprays = {}
    for k, L_ in enumerate(LEAVES):
        if L_["tag"] == "leaves_outer" and L_["base"][2] > zmin:
            sprays.setdefault(L_["spray"], []).append(k)
    old = {sid: [LEAVES[k]["aim"] for k in ks] for sid, ks in sprays.items()}
    zcap = max(LEAVES[k]["V"][:, 2].max() for ks in sprays.values() for k in ks) - 0.015
    EXTRA["crown"] = lambda Vw: Vw[:, 2].max() > zcap or occludes_fruit(Vw)
    LOG5["crown_top_cap_m"] = round(float(zcap), 4)
    LOG5["crown_sprays"] = len(sprays)
    LOG5["crown_leaves_replaced"] = sum(len(v) for v in sprays.values())
    drop_leaves([k for ks in sprays.values() for k in ks])
    elev = (4, 18, 9, 24, 6, 15, 12)                       # p3: flatter (p2 8 to 36), no spikes from behind
    placed = 0
    for sid in sorted(old):
        aims = old[sid]
        base, tu, ts, n = aims[0][0], aims[0][1], aims[0][2], aims[0][3]
        a0 = math.atan2(sum(math.sin(a[4]) for a in aims), sum(math.cos(a[4]) for a in aims))
        gi = nearest_group(base)
        m = rng.choice((5, 6, 6, 7))
        gap = math.radians(rng.uniform(32, 42))
        off = rng.randrange(len(elev))
        for j in range(m):
            if total_tris() > TRI_CAP5 - 140:
                LOG5["crown_stopped_at_cap"] = True
                break
            Lj = rng.uniform(0.12, 0.155) * (1.0 - 0.12 * abs(j - (m - 1) / 2) / max(1, (m - 1) / 2))
            W = Lj * rng.uniform(0.62, 0.74)
            shape, curl = leaf_shape(Lj, gi, 1.0)
            a_c = a0 + (j - (m - 1) / 2) * gap + math.radians(rng.uniform(-6, 6))
            e_c = math.radians(elev[(j + off) % len(elev)] + rng.uniform(-3, 3))
            aim = (base, tu, ts, n, a_c, e_c, Lj, W, shape, curl, "mid", 0.0, "crown")
            got = try_leaf(aim, spray=sid)
            if got is None:
                LOG["leaves_dropped"] += 1
                continue
            add_leaf(got[0], got[1], got[2], "leaves_crown", sid, aim)
            placed += 1
    LOG5["crown_leaves"] = placed


def shoulder_sprays(per_side=3, gap=0.08, zband=(0.14, 0.40)):
    """BR005: BR004's front outline narrowed from about 40 to 70 % of its height, and its right edge ran nearly
    straight. New sprays on the sides of the domes (outward normal at least 0.55 along x) between 14 and 40 cm up, on
    the outermost points (favouring about 27 cm) that are at least 8 cm from every outer spray base and 3 cm from every
    berry's skin. Each has 4 leaves of 14 to 18 cm that reach outward and up (from 15 degrees below level to 72 above)
    with their blades turned half way from the dome towards the two play cameras, so the side of the outline is made of
    leaf faces, not edges; off the fruit's lines of sight; each on a short twig."""
    bases = [L_["base"] for L_ in LEAVES if L_["tag"] in ("leaves_outer", "leaves_crown")]
    look = unit(CAMS["front"] + CAMS["side"])
    cand = []
    for gi, g in enumerate(GROUPS):
        for iv in range(13):
            v = 0.10 + 0.065 * iv
            for iu in range(60):
                p, n = dome_point(g, iu / 60.0, v)
                if abs(n[0]) < 0.55 or not zband[0] <= p[2] <= zband[1]:
                    continue
                if any(group_norm(p, h) < 0.97 for h in GROUPS if h is not g):
                    continue
                if float(np.min(np.linalg.norm(BC - p, axis=1) - BR)) < 0.03:
                    continue
                cand.append((gi, p, n))
    LOG5["shoulder_candidates"] = len(cand)
    picked = []
    for side in (1.0, -1.0):
        for _ in range(per_side):
            best = None
            for gi, p, n in cand:
                if n[0] * side <= 0:
                    continue
                dmin = min([float(np.linalg.norm(p - q)) for q in bases + [x[1] for x in picked]] or [1.0])
                if dmin < gap:
                    continue
                score = side * p[0] + 0.3 * min(dmin, 0.2) + 0.1 * max(0.0, 1.0 - abs(p[2] - 0.27) / 0.15)
                if best is None or score > best[0]:
                    best = (score, gi, p, n)
            if best is None:
                break
            picked.append((best[1], best[2], best[3]))
    LOG5["shoulder_sprays"] = []
    for gi, p, n in picked:
        if total_tris() > TRI_CAP5 - 4 * 140:
            LOG5["shoulder_stopped_at_cap"] = True
            break
        out_h = unit(np.array([n[0], n[1], 0.0]))
        n_b = unit(n + look)
        tu, ts = tangent_frame(n_b)
        base = p - n * 0.012
        LOG["sprays"] += 1
        sid = LOG["sprays"]
        placed = 0
        for j, th0 in enumerate((-15, 15, 45, 72)):
            Lj = rng.uniform(0.14, 0.18)
            shape, curl = leaf_shape(Lj, gi, 0.0)
            th = math.radians(th0 + rng.uniform(-8, 8))
            d = unit(math.cos(th) * out_h + math.sin(th) * UP)
            dp = d - np.dot(d, n_b) * n_b
            a_c = math.atan2(float(np.dot(dp, ts)), float(np.dot(dp, tu)))
            e_c = math.radians(rng.uniform(4, 14))
            aim = (base, tu, ts, n_b, a_c, e_c, Lj, Lj * rng.uniform(0.62, 0.74), shape, curl, "mid", 0.0, "occludes_fruit")
            got = try_leaf(aim, spray=sid)
            if got is None:
                LOG["leaves_dropped"] += 1
                continue
            add_leaf(got[0], got[1], got[2], "leaves_shoulder", sid, aim)
            placed += 1
        twig = spray_twig(p, n, base, out_h) if placed else False
        LOG5["shoulder_sprays"].append({"group": gi, "at": [round(float(x), 3) for x in p], "leaves": placed, "twig": twig})


def berry_backing(i, world, own, D, px=600.0, near=3):
    """Share of berry i's visible pixels within 3 px of a leaf pixel, seen along D at 600 px per metre (orthographic,
    as the review frames); and its visible pixel count."""
    right = unit(np.cross(UP, D))
    up = np.cross(D, right)
    c, r = BC[i], BR[i]
    n = int(math.ceil((r + 0.014) * px))
    grid = np.arange(-n, n + 1) / px
    lab = np.zeros((len(grid), len(grid)), np.int8)
    for iy, y in enumerate(grid):
        for ix, x in enumerate(grid):
            o = c + right * x - up * y + D * 1.5
            hit = world.ray_cast(_V(o), _V(-D), 3.0)
            if hit[0] is None:
                continue
            k = int(own[hit[2]])
            if k >= 0:
                lab[iy, ix] = 1
            elif k == -1 and np.linalg.norm(np.array(hit[0]) - c) < 1.2 * r:
                lab[iy, ix] = 2
            else:
                lab[iy, ix] = 3
    b, leaf = lab == 2, lab == 1
    nl = np.zeros_like(leaf)
    for dy in range(-near, near + 1):
        for dx in range(-near, near + 1):
            if dx * dx + dy * dy <= near * near:
                nl |= np.roll(np.roll(leaf, dy, 0), dx, 1)
    nb = int(b.sum())
    return nb, round(float((b & nl).sum()) / max(1, nb), 4)


def berry_fan(target=(0.249, -0.206, 0.066)):
    """BR005: the lowest right berry (Godot local 0.249, 0.066, 0.206) read as detached against open ground from both
    play cameras. A fan of 5 small leaves (10 to 13 cm) grows from one base just behind it and to one side, facing the
    two cameras and opening from low right through up to left, off the fruit's lines of sight. Thirty bases are tried
    (1.8, 3.2 or 4.5 cm behind the skin; 3.5 or 1.5 cm right, behind, 1.5 or 3 cm left; at the berry's height or
    2.5 cm up); the one
    whose weaker camera has the most of the berry's visible pixels within 3 px of a leaf is kept, provided the berry
    keeps 90 % of its visible pixels in both."""
    i = int(np.argmin(np.linalg.norm(BC - np.array(target), axis=1)))
    world, own = world_bvh()
    before = {k: berry_backing(i, world, own, D) for k, D in CAMS.items()}
    look = unit(CAMS["front"] + CAMS["side"])
    lh = unit(look * np.array([1.0, 1.0, 0.0]))
    side_v = unit(np.cross(UP, lh))
    c, r = BC[i], BR[i]
    n_f = unit(look + UP * 0.2)
    tu, ts = tangent_frame(n_f)
    tried, best = [], None
    for back in (0.018, 0.032, 0.045):
        for s in (0.035, 0.015, 0.0, -0.015, -0.03):
            for dz in (0.0, 0.025):
                B = c - lh * (r + back) + side_v * s + UP * dz
                B[2] = max(B[2], 0.03)
                sid = 9000 + len(tried)                 # a spray id of its own, outside the BR004 numbering
                n0 = len(LEAVES)
                for j in range(5):
                    Lj = rng.uniform(0.10, 0.13)
                    shape, curl = leaf_shape(Lj, 2, 0.0)
                    a_c = math.radians(-105 + 52.5 * j + rng.uniform(-8, 8))
                    e_c = math.radians(rng.uniform(-12, -4))
                    aim = (B, tu, ts, n_f, a_c, e_c, Lj, Lj * rng.uniform(0.62, 0.74), shape, curl, "mid", 0.0,
                           "occludes_fruit")
                    got = try_leaf(aim, spray=sid)
                    if got is not None:
                        add_leaf(got[0], got[1], got[2], "leaves_fan", sid, aim)
                new = list(range(n0, len(LEAVES)))
                row = {"behind_m": back, "side_m": s, "up_m": dz, "leaves": len(new)}
                if len(new) >= 3:
                    w2, o2 = world_bvh()
                    res = {k: berry_backing(i, w2, o2, D) for k, D in CAMS.items()}
                    ok = all(res[k][0] >= 0.9 * before[k][0] for k in CAMS)
                    score = min(res[k][1] for k in CAMS) if ok else -1.0
                    row.update(score=score, **{k: list(v) for k, v in res.items()})
                    if best is None or score > best[0]:
                        best = (score, B.copy(), [dict(LEAVES[k]) for k in new], row)
                tried.append(row)
                drop_leaves(new)
    LOG5["fan"] = {"berry": i, "before": {k: list(v) for k, v in before.items()}, "tried": tried}
    if best is None or best[0] <= min(v[1] for v in before.values()):
        LOG5["fan"]["kept"] = None
        return
    for L_ in best[2]:
        add_leaf(L_["V"], L_["F"], L_["base"], L_["tag"], L_["spray"], L_["aim"])
    B = best[1]
    tw0 = B - lh * 0.07 - UP * 0.02
    tw0[2] = max(tw0[2], 0.012)
    tw = bez(tw0, 0.5 * (tw0 + B) - lh * 0.01, B, 4)
    if not twig_hits_fruit(tw, 0.005):
        V, F = tube(tw, 0.005, 0.0035, sides=5)
        STEM.add(V, F)
        best[3]["twig"] = True
    LOG5["fan"]["kept"] = best[3]


def stalk_leaflets(max_n=10, spacing=0.06):
    """BR005: bare rachis lines showed between the berries. Rachis points (behind a bunch) that can be seen from the
    front or side camera are ranked by how many seen points lie within 4 cm along the stalks; from the best, at least
    6 cm apart and at most 10, a small leaf of 8 to 11 cm grows from the rachis and lies along it, towards the longer
    seen run, with its blade facing the two play cameras and tipped 6 to 14 degrees towards them, so it covers the line
    behind it; off the fruit's lines of sight."""
    world, own = world_bvh()
    R = STALK_P[STALK_RR > 0.003]
    look = unit(CAMS["front"] + CAMS["side"])
    seen = np.array([any(clear_ray(world, own, p, D, ignore=(-2,)) for D in CAMS.values()) for p in R])
    LOG5["stalk_points_seen"] = int(seen.sum())
    step = np.linalg.norm(np.diff(R, axis=0), axis=1)
    tang = []
    for k in range(len(R)):
        prv = R[k - 1] if k > 0 and step[k - 1] < 0.012 else R[k]
        nxt = R[k + 1] if k < len(R) - 1 and step[k] < 0.012 else R[k]
        tang.append(unit(nxt - prv) if np.linalg.norm(nxt - prv) > 1e-6 else np.array([1.0, 0, 0]))
    vis = np.where(seen)[0]
    rank = sorted(vis, key=lambda k: -int(np.sum(np.linalg.norm(R[vis] - R[k], axis=1) < 0.04)))
    done, placed = [], 0
    for k in rank:
        if placed >= max_n or total_tris() > TRI_CAP5 - 140:
            break
        p = R[k]
        if any(np.linalg.norm(p - q) < spacing for q in done):
            continue
        done.append(p)
        t = tang[k]
        fwd = np.sum((R[vis] - p) @ t > 0.005)
        back = np.sum((R[vis] - p) @ t < -0.005)
        d = t if fwd >= back else -t
        n_l = unit(look - np.dot(look, d) * d)
        ts = np.cross(n_l, d)
        gi = min(range(len(GROUPS)), key=lambda q: group_norm(p, GROUPS[q]))
        Lj = rng.uniform(0.08, 0.11)
        shape, curl = leaf_shape(Lj, gi, 0.0)
        aim = (p.copy(), d, ts, n_l, math.radians(rng.uniform(-10, 10)), math.radians(rng.uniform(6, 14)), Lj,
               Lj * rng.uniform(0.62, 0.72), shape, curl, "mid", 0.0, "occludes_fruit")
        STALK_SKIP[0] = p
        got = try_leaf(aim)
        STALK_SKIP[0] = None
        if got is None:
            LOG["leaves_dropped"] += 1
            continue
        add_leaf(got[0], got[1], got[2], "leaves_stalk", None, aim)
        LOG5.setdefault("stalk_leaflet_bases", []).append([round(float(x), 4) for x in p])
        placed += 1
    LOG5["stalk_leaflets"] = placed


def core_points():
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
    keep = pts[:, 2] > 0.075
    return pts[keep], outs[keep]


def exposed_core(world, own):
    pts, outs = core_points()
    ex = []
    for p, o in zip(pts, outs):
        if any(np.dot(o, D) > 0.05 and clear_ray(world, own, p + o * 0.0025, D) for D in VIEWS.values()):
            ex.append((p, o))
    return ex


def core_patch(passes=3, spacing=0.03):
    """BR005: where the core still shows from a review view after the cover pass, a small leaf (9 to 12 cm) is laid
    1.6 cm off it (1.0 cm and 0.8 the size as a fallback), off the fruit's lines of sight."""
    LOG5["core_patch_exposed_by_pass"], placed = [], 0
    for _ in range(passes):
        world, own = world_bvh()
        ex = exposed_core(world, own)
        LOG5["core_patch_exposed_by_pass"].append(len(ex))
        done = []
        for p, o in ex:
            if any(np.linalg.norm(p - q) < spacing for q in done):
                continue
            if total_tris() > TRI_CAP5 - 140:
                LOG5["core_patch_stopped_at_cap"] = True
                LOG5["core_patch_leaves"] = placed
                return
            done.append(p)
            gi = min(range(len(GROUPS)), key=lambda k: group_norm(p, GROUPS[k]))
            tu, ts = tangent_frame(o)
            Lj = rng.uniform(0.09, 0.12)
            shape, curl = leaf_shape(Lj, gi, 0.0)
            aim = (p + o * 0.016, tu, ts, o, math.radians(rng.uniform(-80, 80)), math.radians(rng.uniform(4, 12)),
                   Lj, Lj * rng.uniform(0.62, 0.74), shape, curl, "mid", 0.40, "occludes_fruit")
            got = try_leaf(aim)
            if got is None:
                Lj *= 0.8
                aim = (p + o * 0.010,) + aim[1:6] + (Lj, Lj * rng.uniform(0.62, 0.74)) + aim[8:]
                got = try_leaf(aim)
            if got is None:
                LOG["leaves_dropped"] += 1
                continue
            add_leaf(got[0], got[1], got[2], "leaves_patch", None, aim)
            placed += 1
    LOG5["core_patch_leaves"] = placed


def core_recess(depth=0.025, radius=0.05):
    """BR005: where the core can still be seen, it is pushed in towards its centre, by up to 2.5 cm fading out over
    5 cm, so what shows through a gap sits deeper in shade instead of just under the leaves."""
    world, own = world_bvh()
    ex = exposed_core(world, own)
    LOG5["core_points_recessed"] = len(ex)
    if not ex:
        return
    E = np.array([p for p, _ in ex])
    for gi, (V, F) in enumerate(CORE):
        cc = np.array(GROUPS[gi]["c"]) + UP * 0.07
        d = np.min(np.linalg.norm(V[:, None, :] - E[None], axis=2), axis=1)
        w = np.clip(1.0 - d / radius, 0.0, 1.0)
        w = w * w * (3 - 2 * w)
        dirv = V - cc
        dirv = dirv / np.maximum(1e-9, np.linalg.norm(dirv, axis=1, keepdims=True))
        Vn = V - dirv * (depth * w)[:, None]
        Vn[:, 2] = np.maximum(Vn[:, 2], np.minimum(V[:, 2], 0.07))
        CORE[gi] = (Vn, F)


crown_regrow()
shoulder_sprays()
berry_fan()
stalk_leaflets()
core_patch()
core_recess()
LOG5["tris_before_repair"] = total_tris()


def contact_pairs(world, own):
    """Every pair of placed leaves that pierce each other (cores excluded; leaves of one spray within 3 cm of their
    shared base not counted), with its contact points and whether any of them has a clear ray to a review view."""
    out = []
    for a in range(len(LIDX.items)):
        b1, T1, tag1, sp1, base1 = LIDX.items[a]
        near = np.where(np.linalg.norm(LIDX.C - LIDX.C[a], axis=1) < LIDX.R + LIDX.R[a])[0]
        for b in near[near > a]:
            b2, T2, tag2, sp2, base2 = LIDX.items[b]
            pts = [0.5 * (T1[i].mean(0) + T2[j].mean(0)) for i, j in b1.overlap(b2)]
            sib = sp1 is not None and sp1 == sp2
            if sib:
                pts = [p for p in pts if np.linalg.norm(p - base1) >= 0.03]
            if not pts:
                continue
            vis = any(clear_ray(world, own, p, D) for D in VIEWS.values() for p in pts[:30])
            out.append({"a": a, "b": int(b), "sib": sib, "vis": vis, "deep": all(depth_norm(p) < DEEP_CONTACT for p in pts)})
    return out


def repair(rounds=5, tries=24):
    """BR004: the leaves in a piercing seen from a review view are turned or relaxed first: for one leaf of each such
    pair (the later-placed one, the earlier one in alternate rounds), up to 24 new aims round its old one (turned up to 50 degrees about its base, flatter or
    steeper, rolled, then shorter), keeping the first with no piercing seen from any view and no new hard refusal
    (fruit, pedicel, footprint, hanging, cover). Where none is found it keeps the aim with the fewest seen piercings,
    or the old one."""
    LOG["repair"] = []
    for rnd in range(rounds):
        world, own = world_bvh()
        pairs = [q for q in contact_pairs(world, own) if q["vis"]]
        pick = max if rnd % 2 == 0 else min              # the later leaf of the pair, then the earlier one
        offenders = sorted({pick(q["a"], q["b"]) for q in pairs})
        fixed = 0
        for k in offenders:
            L_ = LEAVES[k]
            aim = L_["aim"]

            def seen(Vw, F, b):
                cts = LIDX.contacts(Vw, F, L_["spray"], b, skip=k)
                by = {}
                for p, j in cts:
                    by.setdefault(j, []).append(p)
                return sum(1 for ps in by.values()
                           if any(clear_ray(world, own, p, D, ignore=(k,)) for D in VIEWS.values() for p in ps[:20])), len(cts)

            best = (seen(L_["V"], L_["F"], L_["base"]), None)
            for attempt in range(tries):
                a = aim[4] + math.radians(rng.uniform(-1, 1) * (20 if attempt < 8 else 50))
                e = aim[5] * rng.uniform(0.3, 1.6)
                sc = 1.0 if attempt < tries - 4 else 0.85
                Vw, F, b = make_leaf(aim, a, e, sc, math.radians(rng.uniform(-15, 15)))
                if refused(Vw, F, aim[12]):
                    continue
                s_ = seen(Vw, F, b)
                if s_ < best[0]:
                    best = (s_, (Vw, F, b))
                if s_[0] == 0:
                    break
            if best[1] is not None:
                Vw, F, b = best[1]
                L_["V"], L_["F"], L_["base"] = Vw, F, b
                LIDX.put(Vw, F, L_["tag"], L_["spray"], b, k)
                fixed += 1
        LOG["repair"].append({"round": rnd + 1, "seen_pairs": len(pairs), "offenders": len(offenders), "re_aimed": fixed})
        if not pairs:
            break


repair(rounds=8)                                        # BR005: 8 rounds (BR004 5)
if LOG5.get("fan", {}).get("kept"):
    _w, _o = world_bvh()
    LOG5["fan"]["after_repair"] = {k: list(berry_backing(LOG5["fan"]["berry"], _w, _o, D)) for k, D in CAMS.items()}


def rebuild_shells():
    """BR006: every leaf is rebuilt in place with both skins on the same section samples. Placement is BR005's: the
    leaves were placed, tested and repaired with BR005's meshes, and each is rebuilt from the exact aim, direction,
    tilt, scale and roll it was kept with (a rebuild with BR005's sampling must give back its vertices). Fruit and
    stalk clearance is tested again on the new mesh."""
    LOG6 = {"leaves": len(LEAVES), "rebuilt": 0, "mismatch_with_placed": 0, "by_res": {}, "now_crossing_fruit": [],
            "ground_tilted": [], "cup_reduced": [], "touching_in_br005": []}
    for k, L_ in enumerate(LEAVES):
        made = MADE.get(id(L_["V"]))
        if made is None:
            raise SystemExit("leaf %d has no recorded placement" % k)
        old, _, _ = remake_leaf(made, matched=False)
        if old.shape != L_["V"].shape or np.abs(old - L_["V"]).max() > 1e-12:
            LOG6["mismatch_with_placed"] += 1
            continue
        Vw, F, b = remake_leaf(made, matched=True)
        assert np.array_equal(tri_index(F), np.array(F)), "triangle cache collision"
        res = made[0][10]
        test = _blocks_fruit_br003 if L_["tag"] == "leaves_stalk" else _blocks_fruit_br004
        tilt = TILT[0]
        was = test(L_["V"], L_["F"])                      # BR005's own mesh already touched fruit or a stalk here
        if was:
            LOG6["touching_in_br005"].append(k)
        if test(Vw, F) and not was:
            # under a dip the bottom now runs below BR005's straight bottom; where that, or the top's new sampling,
            # reaches a berry or a stalk, the same leaf is rebuilt with a shallower cup
            why = "fruit" if _blocks_fruit_br003(Vw, F) else "stalk"
            for f in (0.75, 0.5, 0.25, 0.0):
                aim2 = made[0][:8] + ((made[0][8][0] * f,) + tuple(made[0][8][1:]),) + made[0][9:]
                Vw2, F2, b2 = remake_leaf((aim2,) + tuple(made[1:]), matched=True)
                if not test(Vw2, F2):
                    LOG6["cup_reduced"].append({"leaf": k, "tag": L_["tag"], "crossed": why, "cup_factor": f})
                    Vw, F, b = Vw2, F2, b2
                    break
        row = LOG6["by_res"].setdefault(res, {"leaves": 0, "tris_before": 0, "tris_after": 0})
        row["leaves"] += 1
        row["tris_before"] += len(tri_index(L_["F"]))
        row["tris_after"] += len(tri_index(F))
        if tilt:
            LOG6["ground_tilted"].append({"leaf": k, "tag": L_["tag"], "degrees": tilt})
        if test(Vw, F) and not was:
            LOG6["now_crossing_fruit"].append(k)
        L_["V"], L_["F"], L_["base"] = Vw, F, b
        LOG6["rebuilt"] += 1
    return LOG6


LOG["br006"] = rebuild_shells()
if LOG5.get("fan", {}).get("kept"):
    _w, _o = world_bvh()
    LOG["br006"]["fan_after_rebuild"] = {k: list(berry_backing(LOG5["fan"]["berry"], _w, _o, D)) for k, D in CAMS.items()}
for L_ in LEAVES:
    LEAF.add(L_["V"], L_["F"])

# the dark, lumpy inner core per group (0.62 of the group, raised 7 cm, built above), never meant to be seen; it
# closes the view through the bush
for V, F in CORE:
    LEAF.add(V, F)


def leaf_census():
    """BR004: the final piercing pairs by pass, how many lie deep, and how many can be seen from a review view."""
    world, own = world_bvh()
    out = {}
    for q in contact_pairs(world, own):
        tags = sorted(LEAVES[i]["tag"].replace("leaves_", "") for i in (q["a"], q["b"]))
        row = out.setdefault(("siblings " if q["sib"] else "") + "/".join(tags), {"pairs": 0, "visible": 0, "deep": 0})
        row["pairs"] += 1
        row["visible"] += int(q["vis"])
        row["deep"] += int(q["deep"])
    return dict(sorted(out.items()))


LOG["leaf_contacts_by_pass"] = leaf_census()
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
info = {"version": "BR006", "seed": SEED,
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
        "stalks": {"rachis_radius_m": list(RACHIS), "pedicel_radius_m": list(PED), "insert_m": INSERT,
                   "per_rachis": STALKS},
        "leaf_piercing": {"deep_contact_norm": DEEP_CONTACT, "spray_gap_m": SPRAY_GAP, "views": {k: [round(float(x), 4) for x in v] for k, v in VIEWS.items()}},
        "fruit_paint": {"value": [round(float(v), 3) for v in bval], "hue_shift": [round(float(h), 3) for h in bhue],
                        "roughness": PBR["fruit"][0]}}
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, f"{BASE}_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
