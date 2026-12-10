"""ENV-003 oak O008 builder (Fable). Answers Codex 16b7d5d: one bounded layout pass from O007. Only how the leaves sit
within each clump changes. O007 and older sources are kept as they are.

Held from O007 (and through it from O006): the trunk, roots and limbs are loaded unchanged from oak_o006/oak_o006.blend
(mesh, UVs, bark and moss materials and textures untouched), metre scale, grounded pivot, identity root, the six-lobe
plan, the clump placement (same seed, same draws: the 42 clump centres and radii are O007's in the builder's frame),
the leaf mesh, the atlas method, the palette and the paint rule, the hidden cores and interiors, the twig rule and the
crown envelope (the foliage is fitted per axis to O006's foliage bounds, as O007's was).

New in O008, the layout of leaves on a clump only:
  O007 set five concentric rings of leaves round a pole that pointed out of the lobe. Each clump then showed a
  five-petal flower face, 42 times over (my own review and Codex's native E042 review agree on this).
  O008 has no rings:
  Pole:    each clump's axis leans mostly towards the sky (weights 0.78 sky, 0.22 lobe normal, 0.08 outward), so the
           light top of a clump faces up and the leaves shingle down its sides.
  Spiral:  leaves sit on a spiral from the pole outwards, one leaf every 137.5 degrees or so. Each clump draws its own
           handedness, its own divergence (137.5 +/- 1.6 degrees), its own spacing along the spiral, a pole pushed off
           the axis, and two cap leaves laid across the pole so the top is closed.
  Variety: so the shingles do not repeat as scales, each clump also has a long side and a short side (reach varies
           round the clump by 8 to 20 %), a side that lifts and a side that lies flatter (pitch varies round the clump
           by 3 to 9 degrees), rows that sit lower on one side than the other (polar angle varies round the clump by
           up to 7 degrees), and a swirl (every blade turned up to 8 degrees one way on the clump's surface). Per
           leaf on top: jitter of angle, length, width, pitch and roll, a turn of up to 14 degrees either way on the
           surface, and about one leaf in seven standing 8 to 20 degrees proud of its neighbours.
  Inner:   a second, inner tier of 4 to 6 large leaves lies on each clump at 0.74 of its radius as a belt round the
           upper half (each leaf runs round the clump, not down it), and the hidden core is smaller (0.48 of the
           clump radius, O007: 0.60), so the gaps between the outer leaves look onto leaves and into shade and not
           onto a smooth ball close under them. Inner-tier leaves are painted by the same rule at 0.60 of an outer
           leaf's light. Measured by o008_core_check.py.
  The ring table is kept only as the profile of length, width, pitch and mesh detail against polar angle, and for the
  paint's light against polar angle, so a leaf at a given place on a clump is built and painted as O007 would.

  blender -b --factory-startup --python-exit-code 1 -P build_oak_o008.py -- <out_dir> [seed]
  blender -t 1 -b <out_dir>/oak_o008.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/oak_o008.glb
  OAK_PREVIEW=1 ...: geometry only, writes oak_preview.glb (not a delivery).
  OAK_PREVIEW=cores ...: the same, with the hidden clump cores and lobe interiors glowing magenta and the leaves
                         black, so o008_core_check.py can count how many of their pixels a camera sees.
  OAK_O006_BLEND=<path>: the O006 source (default ../oak_o006/oak_o006.blend beside this script's folder).

Blender Z-up metres, trunk base at the origin, front towards -Y = Godot +Z:
  ENV003_Oak_O008            identity root empty
    ENV003_Oak_O008_Trunk    O006 trunk, roots and limbs, unchanged      oak_bark, oak_bark_moss
    ENV003_Oak_O008_Foliage  leaves, clump cores, lobe interior volumes  oak_foliage
    ENV003_Oak_O008_Twigs    twigs from the limbs to the clumps          oak_twig
Same seed gives the same geometry, UVs and albedo. On O007 two builds differed in one normal-map texel by one 8-bit
level, so the GLB may not be byte-reproducible (the delivery GLB is the single-threaded re-export of the blend).
  OAK_BAKES=<file.npz>: working aid. Loads the bakes from that file if it exists, else bakes and saves them.
"""
import bpy, math, random, sys, os, json
import numpy as np
from mathutils import Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
SEED = int(argv[1]) if len(argv) > 1 else 7
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.environ.get("OAK_O006_BLEND") or os.path.join(HERE, "..", "oak_o006", "oak_o006.blend")
NAME = "ENV003_Oak_O008"
BASE = "oak_o008"
PREVIEW = bool(os.environ.get("OAK_PREVIEW"))
O006_FOLIAGE_BOUNDS = ((-1.9437, -1.6919, 2.2604), (2.1132, 2.0918, 4.4435))    # read from oak_o006.blend

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"

# ---------------------------------------------------------------- the held O006 trunk
with bpy.data.libraries.load(SRC, link=False) as (src, dst):
    dst.objects = ["ENV003_Oak_O006_Trunk"]
trunk = dst.objects[0]
scene.collection.objects.link(trunk)
old_parent = trunk.parent
trunk.parent = None
trunk.matrix_world = Matrix.Identity(4)
if old_parent is not None:
    bpy.data.objects.remove(old_parent)
trunk.name = f"{NAME}_Trunk"
TRUNK_V = np.array([v.co[:] for v in trunk.data.vertices], np.float64)
TRUNK_N = np.array([v.normal[:] for v in trunk.data.vertices], np.float64)
BARK_IMAGES = [n.image for m in trunk.data.materials for n in m.node_tree.nodes if n.type == "TEX_IMAGE"]
print("TRUNK", len(trunk.data.vertices), len(trunk.data.polygons), TRUNK_V.min(0).round(4).tolist(),
      TRUNK_V.max(0).round(4).tolist())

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


UP = np.array([0, 0, 1.0])
CELLS = []      # one atlas cell per piece: {"kind", "wm", "hm" (wanted size in metres), paint attributes}


def new_cell(kind, wm, hm, **attrs):
    CELLS.append(dict(kind=kind, wm=float(wm), hm=float(hm), **attrs))
    return len(CELLS) - 1


class Part:
    """One part's triangles, with per-corner cell-local UVs and the atlas cell of each triangle."""

    def __init__(self):
        self.V, self.T, self.UV, self.CELL, self.n = [], [], [], [], 0

    def add(self, V, T, UV, cell):
        self.V.append(np.asarray(V, np.float64))
        self.T.append(np.asarray(T, np.int64) + self.n)
        self.UV.append(np.asarray(UV, np.float64))
        self.CELL.append(np.full(len(T), cell, np.int64))
        self.n += len(V)

    def tris(self):
        return sum(len(t) for t in self.T)


def ring_mesh(rings, ucol, vrow, tip=None, base=None, v_tip=1.0, v_base=0.0):
    """Closed tube of rings (NR, K, 3), closed by a fan to `tip` after the last ring and to `base` before the first.
    ucol (K + 1) is u at each column (the seam column repeated at u = 1), vrow (NR) is v per ring. Returns vertices,
    triangles (M, 3) wound outwards (the signed volume decides) and per-corner UVs (M, 3, 2) local to the piece's cell.
    Every quad and fan triangle has its own place in the cell, so nothing overlaps."""
    rings = np.asarray(rings, np.float64)
    NR, K, _ = rings.shape
    V = [rings.reshape(-1, 3)]
    T, UV = [], []
    idx = np.arange(NR * K).reshape(NR, K)
    for i in range(NR - 1):
        for k in range(K):
            k1 = (k + 1) % K
            a, b, c, d = idx[i, k], idx[i, k1], idx[i + 1, k1], idx[i + 1, k]
            ua, ub = ucol[k], ucol[k + 1]
            T += [(a, b, c), (a, c, d)]
            UV += [((ua, vrow[i]), (ub, vrow[i]), (ub, vrow[i + 1])), ((ua, vrow[i]), (ub, vrow[i + 1]), (ua, vrow[i + 1]))]
    n = NR * K
    if tip is not None:
        V.append(np.asarray(tip, np.float64)[None])
        for k in range(K):
            T.append((idx[-1, k], idx[-1, (k + 1) % K], n))
            UV.append(((ucol[k], vrow[-1]), (ucol[k + 1], vrow[-1]), (0.5 * (ucol[k] + ucol[k + 1]), v_tip)))
        n += 1
    if base is not None:
        V.append(np.asarray(base, np.float64)[None])
        for k in range(K):
            T.append((idx[0, (k + 1) % K], idx[0, k], n))
            UV.append(((ucol[k + 1], vrow[0]), (ucol[k], vrow[0]), (0.5 * (ucol[k] + ucol[k + 1]), v_base)))
    V = np.concatenate(V)
    T = np.array(T, np.int64)
    UV = np.array(UV, np.float64)
    P = V - V.mean(0)
    vol = np.einsum("ij,ij->i", P[T[:, 0]], np.cross(P[T[:, 1]], P[T[:, 2]])).sum()
    if vol < 0:
        T = T[:, [0, 2, 1]]
        UV = UV[:, [0, 2, 1]]
    return V, T, UV


# ---------------------------------------------------------------- leaf: a closed, broad, softly convex paddle
# The section is a lens: an ellipse (half-width x half-thickness) whose centre line droops towards the rims, so the
# upper face is one convex arc from rim to rim and turns into the underside round the rim without a kink. It is sampled
# by angle round the ellipse (90 = the midrib on top, 0 and 180 = the rims, 270 = under the midrib, the UV seam).
SEC = {
    "full": {"phi": (270, 225, 195, 168, 144, 117, 90, 63, 36, 12, -15, -45),
             "w": (0.55, 0.30, 0.30, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 0.30, 0.30, 0.55),
             "t": (0.0, 0.10, 0.30, 0.54, 0.76, 0.92)},
    "lite": {"phi": (270, 215, 180, 150, 110, 70, 30, 0, -35),
             "w": (0.55, 0.35, 0.80, 1.0, 1.0, 1.0, 0.80, 0.35, 0.55),
             "t": (0.0, 0.14, 0.42, 0.70, 0.90)},
    "back": {"phi": (270, 180, 135, 90, 45, 0),
             "w": (0.50, 0.80, 1.0, 1.0, 0.80, 0.50),
             "t": (0.0, 0.20, 0.55, 0.88)},
}
for _s in SEC.values():
    _c = np.concatenate([[0.0], np.cumsum(_s["w"])])
    _s["u"] = _c / _c[-1]
    _top = [k for k, ph in enumerate(_s["phi"]) if 0 <= ph <= 180]
    _s["top_u"] = (float(_s["u"][_top[0]]), float(_s["u"][_top[-1]]))
V_OF_T = lambda t: 0.03 + 0.94 * t


def leaf_outline(t):
    """Half-width fraction: a rounded paddle, widest above the middle (about 0.57), blunt tip, short stalk."""
    stalk = 0.16 + 0.84 * float(sstep(0.0, 0.20, t))
    return math.sin(math.pi * min(1.0, t ** 1.25)) ** 0.60 * stalk


def leaf_mesh(L, W, cup, bend, twist, th, tipup=0.0, res="full"):
    """Leaf in its local frame: x along the blade (0..L), y across, z the upper side.
    Section: a lens of half-thickness th/2 at the midrib whose centre line follows cup x half-width x s^2 (negative =
    convex, the rims lower than the midrib); no groove, no flat halves, a round rim. bend: the blade arcs down (-) by
    bend x L at the tip; tipup lifts the last third a little; twist: radians about the blade, growing to the tip."""
    sec = SEC[res]
    rings = []

    def centre(t):
        return bend * L * t * t + tipup * L * float(sstep(0.55, 1.0, t)) ** 2

    for t in sec["t"]:
        hw = max(0.5 * W * leaf_outline(t), 0.004)
        tw = twist * t
        b = min(0.5 * th * (0.50 + 0.50 * math.sin(math.pi * min(1.0, 0.12 + 0.88 * t)) ** 0.5), 0.80 * hw)
        ring = []
        for ph in sec["phi"]:
            a = math.radians(ph)
            sn = math.cos(a)
            y, z = hw * sn, cup * hw * sn * sn + b * math.sin(a) + centre(t)
            ring.append((L * t, y * math.cos(tw) - z * math.sin(tw), y * math.sin(tw) + z * math.cos(tw)))
        rings.append(ring)
    zt = centre(1.0)
    tip = (L, -zt * math.sin(twist), zt * math.cos(twist))
    return ring_mesh(rings, sec["u"], [V_OF_T(t) for t in sec["t"]], tip=tip, base=(-0.008, 0.0, 0.0))


def place(V, base, d, n, roll):
    x, y, z = frame_from(d, n)
    y, z = rot_about(y, x, roll), rot_about(z, x, roll)
    return base + V[:, :1] * x + V[:, 1:2] * y + V[:, 2:3] * z


def blob_mesh(c, a, e1, e2, r, kax, nlat, nlon, lump, seed):
    """Lumpy closed ellipsoid about c: radius r across (e1, e2), kax x r along a. Lat-long grid, poles on a."""
    rings = []
    for i in range(1, nlat):
        th = math.pi * i / nlat
        ring = []
        for j in range(nlon):
            ph = 2 * math.pi * j / nlon
            ring.append(np.asarray(r) * np.array([math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph),
                                                   kax * math.cos(th)]))
        rings.append(ring)
    rings = np.array(rings)
    flat = rings.reshape(-1, 3)
    world = c + flat[:, :1] * e1 + flat[:, 1:2] * e2 + flat[:, 2:3] * a
    k = 1.0 + lump * vnoise(world.astype(np.float32), 2.6, seed)
    rings = (flat * k[:, None]).reshape(rings.shape)
    V, T, UV = ring_mesh(rings, np.linspace(0, 1, nlon + 1), [i / nlat for i in range(1, nlat)],
                         tip=np.asarray(r) * np.array([0, 0, -kax]), base=np.asarray(r) * np.array([0, 0, kax]))
    return c + V[:, :1] * e1 + V[:, 1:2] * e2 + V[:, 2:3] * a, T, UV


def tube_mesh(P, r0, r1, sides=6):
    P = np.asarray(P, np.float64)
    n = len(P)
    rings, prev = [], None
    for i in range(n):
        t = unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)])
        a = (np.cross(t, UP) if abs(t[2]) < 0.95 else np.cross(t, [1.0, 0, 0])) if prev is None else prev - np.dot(prev, t) * t
        a = unit(a)
        prev = a
        b = np.cross(t, a)
        r = r0 + (r1 - r0) * i / (n - 1)
        rings.append([P[i] + r * (math.cos(2 * math.pi * k / sides) * a + math.sin(2 * math.pi * k / sides) * b)
                      for k in range(sides)])
    return ring_mesh(rings, np.linspace(0, 1, sides + 1), [0.04 + 0.90 * i / (n - 1) for i in range(n)],
                     tip=P[-1] + unit(P[-1] - P[-2]) * r1 * 0.8, base=P[0] - unit(P[1] - P[0]) * r0 * 0.5)


# ---------------------------------------------------------------- crown plan
# Six unequal lobes, O006's plan (centres in the fitted frame). These are the surfaces the clump centres sit on, so
# each is O006's lobe pulled in by about one clump radius. A is the main dome; B and C the right and left shoulders;
# D the back; E a small front lobe; F a small high cap right of centre that breaks the dome's symmetry.
LOBES = [
    {"name": "A", "c": (0.10, 0.05, 3.28), "r": (0.98, 0.96, 0.74), "rc": 0.385},
    {"name": "B", "c": (1.14, -0.29, 2.87), "r": (0.58, 0.56, 0.46), "rc": 0.36},
    {"name": "C", "c": (-1.02, 0.27, 2.82), "r": (0.51, 0.54, 0.44), "rc": 0.35},
    {"name": "D", "c": (0.05, 1.16, 2.93), "r": (0.56, 0.54, 0.44), "rc": 0.35},
    {"name": "E", "c": (-0.42, -0.98, 2.93), "r": (0.36, 0.34, 0.28), "rc": 0.33},
    {"name": "F", "c": (0.84, 0.42, 3.84), "r": (0.34, 0.34, 0.24), "rc": 0.33},
]
CROWN_C = np.array([0.10, 0.12, 2.85])
SPACING = 0.88          # clump centres at least this x (Ri + Rj) apart; the fill pass uses FILL_SPACING
FILL_SPACING = 0.75
UNDER = -0.46           # no clump centre below this z of the lobe direction (the crown's underside stays open)
KAX = 0.94              # clumps are a little flattened along their axis
CORE_K = 0.60           # hidden clump core against the clump radius
INTERIOR_K = 0.72       # lobe interior volume against the lobe
CULL_K = 0.66           # a leaf whose middle is within this x radius of another clump's centre is not built
CULL_BACK = 1.0         # the same for the two back rings, which face the valleys between clumps
# rosette rings: base polar angle from the clump's pole (deg), leaf count, length / clump radius, width / length,
# pitch off the surface (deg), mesh
RINGS = [
    (7.0, 5, 0.52, 0.78, 24.0, "full"),
    (27.0, 8, 0.72, 0.78, 13.0, "full"),
    (52.0, 10, 0.76, 0.80, 10.0, "lite"),
    (79.0, 11, 0.70, 0.80, 7.0, "back"),
    (106.0, 8, 0.60, 0.84, 4.0, "back"),
]

RING_LIGHT = (1.06, 0.88, 0.66, 0.42, 0.24)   # paint: light of each ring before the clump's tone
rng = random.Random(SEED)


def lobe_norm(p, lb, k=1.0):
    return float(np.linalg.norm((p - np.array(lb["c"])) / (np.array(lb["r"]) * k)))


def fib(n):
    g = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(1 - z * z)
        yield np.array([r * math.cos(g * i), r * math.sin(g * i), z])


cands = []
for li, lb in enumerate(LOBES):
    c, r = np.array(lb["c"]), np.array(lb["r"])
    for d in fib(520):
        if d[2] < UNDER:
            continue
        p = c + r * d
        if any(lobe_norm(p, o) < 1.0 for oi, o in enumerate(LOBES) if oi != li):
            continue
        cands.append((li, p, unit(d / r)))
order = list(range(len(cands)))
rng.shuffle(order)
CLUMPS = []
for spacing, shrink in ((SPACING, 1.0), (FILL_SPACING, 0.84)):
    for ci in order:
        li, p, n = cands[ci]
        R = LOBES[li]["rc"] * shrink * rng.uniform(0.88, 1.13)
        if all(np.linalg.norm(p - q["p"]) > spacing * (R + q["R"]) for q in CLUMPS):
            CLUMPS.append({"lobe": li, "p": p, "n": n, "R": R, "fill": shrink < 1.0})
print("CLUMPS", len(CLUMPS), [sum(1 for q in CLUMPS if q["lobe"] == li) for li in range(len(LOBES))],
      sum(1 for q in CLUMPS if q["fill"]))

# ---------------------------------------------------------------- compose
LEAF, TWIG = Part(), Part()
INNER_N = 5             # O008: inner-tier leaves per clump (one more on the largest clumps, one fewer on the smallest)
INNER_R = 0.74          # their radius against the clump radius
CORE_K = 0.48           # O008: the hidden clump core is smaller (O007: 0.60), so it sits deeper under the leaves
INNER_L = 0.95          # their length against the clump radius
INNER_LIGHT = 0.60      # paint: an inner-tier leaf takes this share of an outer leaf's light at the same place
LOG = {"leaves": 0, "leaves_by_ring": [0] * len(RINGS), "culled_inside": 0, "skipped_random": 0, "tris": {}}
ZS = [q["p"][2] for q in CLUMPS]
Z0, Z1 = min(ZS), max(ZS)
for i, q in enumerate(CLUMPS):
    cr = random.Random(SEED * 1000 + i)
    g = unit(q["p"] - CROWN_C)
    jit = np.array([cr.uniform(-1, 1), cr.uniform(-1, 1), cr.uniform(-0.5, 1)]) * 0.16
    q["a"] = unit(0.22 * q["n"] + 0.08 * g + 0.78 * UP + jit)   # O008: the pole leans to the sky (O007: 0.55 n, 0.30 UP)
    q["c"] = q["p"] + q["n"] * 0.12 * q["R"]
    e1 = unit(np.cross(q["a"], UP) if abs(q["a"][2]) < 0.95 else np.cross(q["a"], [1.0, 0, 0]))
    e1 = rot_about(e1, q["a"], cr.uniform(0, 2 * math.pi))
    q["e1"], q["e2"] = e1, np.cross(q["a"], e1)
    q["kax"] = KAX * cr.uniform(0.90, 1.10)
    q["hz"] = (q["p"][2] - Z0) / (Z1 - Z0)

for i, q in enumerate(CLUMPS):
    cr = random.Random(SEED * 1000 + 500 + i)
    c, a, e1, e2, R, kax = q["c"], q["a"], q["e1"], q["e2"], q["R"], q["kax"]
    # the rosette's pole is pushed off the clump's axis, so the bright middle is not dead centre
    tilt, tdir = math.radians(cr.uniform(4, 16)), cr.uniform(0, 2 * math.pi)
    pa = unit(math.cos(tilt) * a + math.sin(tilt) * (math.cos(tdir) * e1 + math.sin(tdir) * e2))
    p1 = unit(e1 - np.dot(e1, pa) * pa)
    p2 = np.cross(pa, p1)
    tone = 0.58 + 0.38 * q["hz"] + 0.10 * max(0.0, q["a"][2]) + cr.uniform(-0.05, 0.05)
    q["tone"] = tone
    q["rings"] = []
    # O008 layout: leaves on a spiral from the pole. Per clump: handedness, divergence, spacing along the spiral, a
    # long side (reach), a lifted side (pitch) and a low side (rows sit lower there). TH etc. are the profile only.
    tot = int(round(sum(r_[1] for r_ in RINGS) * (0.86 + 0.4 * (R - 0.25) / 0.14)))
    ph0 = cr.uniform(0, 2 * math.pi)
    hand = cr.choice((1.0, -1.0))
    div = math.radians(137.508 + cr.uniform(-1.6, 1.6))
    expo = cr.uniform(0.62, 0.80)
    reach_a, reach_d = cr.uniform(0.08, 0.20), cr.uniform(0, 2 * math.pi)
    lift_a, lift_d = cr.uniform(3.0, 9.0), cr.uniform(0, 2 * math.pi)
    low_a, low_d = cr.uniform(2.0, 7.0), cr.uniform(0, 2 * math.pi)
    swirl = cr.uniform(-8.0, 8.0)
    q["layout"] = {"pole": pa, "hand": hand, "div_deg": math.degrees(div), "expo": expo, "planned": tot,
                   "reach": (reach_a, reach_d), "lift": (lift_a, lift_d), "low": (low_a, low_d), "swirl": swirl}
    TH = [r_[0] for r_ in RINGS]
    buckets = [[] for _ in RINGS]
    for k in range(tot):
        ph = ph0 + hand * div * k + cr.uniform(-0.16, 0.16)
        thd = 5.0 + 106.0 * ((k + 0.5) / tot) ** expo + cr.uniform(-4, 4)
        thd = max(4.0, thd + low_a * math.cos(ph - low_d) * min(1.0, thd / 30.0))
        ri_ = int(np.argmin([abs(thd - t_) for t_ in TH]))
        f_ = lambda col: float(np.interp(thd, TH, [r_[col] for r_ in RINGS]))
        lgt = float(np.interp(thd, TH, RING_LIGHT))
        reach = (1.0 + reach_a * math.cos(ph - reach_d)) * cr.uniform(0.80, 1.18)
        proud = cr.uniform(8.0, 20.0) if cr.random() < 0.15 else 0.0     # some leaves stand proud of the shingles
        yaw = swirl + cr.uniform(-14.0, 14.0)                             # the blade turned on the clump's surface
        buckets[ri_].append((math.radians(thd), ph, f_(2) * reach, f_(3),
                             f_(4) + lift_a * math.cos(ph - lift_d) + cr.uniform(-5, 5) + proud, RINGS[ri_][5], lgt,
                             False, math.radians(yaw), 1.0, 1.0))
    # two cap leaves lie across the pole (base on one side, tip over the other), so the top of a clump is closed
    for j in range(2):
        buckets[0].insert(0, (math.radians(cr.uniform(13, 18)), ph0 + 2.4 + j * 2.2 + cr.uniform(-0.3, 0.3),
                              RINGS[0][2] * cr.uniform(0.95, 1.15), RINGS[0][3], 10.0 + 6.0 * j, "full",
                              RING_LIGHT[0], True, 0.0, 1.0, 1.0))
    # inner tier: a few large leaves lying on the clump at INNER_R of its radius, over the hidden core, so the gaps
    # between the outer leaves look onto leaves and not onto the smooth core
    nu = INNER_N + (1 if R > 0.36 else 0) - (1 if R < 0.29 else 0)
    q["layout"]["inner_tier"] = nu
    for k in range(nu):                                  # a belt: each runs round the clump, not down it
        thd = (28.0, 46.0)[k % 2] + cr.uniform(-5, 5)
        ph = ph0 + 1.2 + 2 * math.pi * (k + cr.uniform(-0.2, 0.2)) / nu
        ri_ = int(np.argmin([abs(thd - t_) for t_ in TH]))
        buckets[ri_].append((math.radians(thd), ph, INNER_L * cr.uniform(0.92, 1.10), 0.84, 2.0 + cr.uniform(-3, 3),
                             "back", float(np.interp(thd, TH, RING_LIGHT)), False,
                             math.radians(hand * cr.uniform(72.0, 108.0)), INNER_R, INNER_LIGHT))
    for ri in range(len(RINGS)):                         # ri: the nearest profile band, used by the cull and the log
        built = 0
        for th, ph, lk, wk, pitch, res, ring_light, across_pole, yaw, rk, lgk in buckets[ri]:
            if rk == 1.0 and ri >= 1 and cr.random() < 0.06:
                LOG["skipped_random"] += 1
                continue
            L = lk * R * cr.uniform(0.84, 1.15)
            W = wk * L * cr.uniform(0.90, 1.10)
            rad = math.cos(ph) * p1 + math.sin(ph) * p2
            sp = c + rk * R * (kax * math.cos(th) * pa + math.sin(th) * rad)
            nrm = unit(math.cos(th) / kax * pa + math.sin(th) * rad)
            tm = unit(-kax * math.sin(th) * pa + math.cos(th) * rad)
            if across_pole:
                tm = -tm
            tm = math.cos(yaw) * tm + math.sin(yaw) * np.cross(nrm, tm)
            pt = math.radians(pitch + cr.uniform(-5, 5))
            d = unit(math.cos(pt) * tm + math.sin(pt) * nrm)
            mid = sp + d * 0.55 * L
            ck = CULL_K if ri < 3 else CULL_BACK
            hidden = any(np.linalg.norm(mid - o["c"]) < ck * o["R"] for oi, o in enumerate(CLUMPS) if oi != i) or \
                any(lobe_norm(mid, lb, INTERIOR_K) < 1.0 for lb in LOBES)
            vals = (cr.uniform(0.85, 1.15), cr.uniform(-0.14, 0.14), cr.uniform(-0.36, -0.22), cr.uniform(0.0, 0.05),
                    cr.uniform(0.10, 0.34), cr.uniform(-0.06, 0.06), cr.random())
            if hidden:
                LOG["culled_inside"] += 1
                continue
            bend = -(L / (rk * R)) * 0.42 * vals[0]
            V, T, UV = leaf_mesh(L, W, cup=vals[2], bend=bend, twist=vals[1], th=0.22 * W, tipup=vals[3], res=res)
            V = place(V, sp + nrm * 0.02 * R, d, nrm, vals[4])
            light = (ring_light + vals[5]) * lgk
            cs = {"full": 1.0, "lite": 0.85, "back": 0.65}[res]
            cell = new_cell("leaf", 1.6 * W * cs, L * cs,
                            res=res, ring=ri, clump=i, light=light * tone, rand=vals[6])
            LEAF.add(V, T, UV, cell)
            built += 1
            LOG["leaves"] += 1
            LOG["leaves_by_ring"][ri] += 1
            LOG["inner_tier"] = LOG.get("inner_tier", 0) + (1 if rk < 1.0 else 0)
        q["rings"].append(built)
LOG["tris"]["leaves"] = LEAF.tris()

# inner leaves: a sparse dark layer lying on each lobe's interior volume wherever no clump sits over it, so the gaps
# between clumps look into shaded foliage and never onto a bare smooth volume
INNER = []
for li, lb in enumerate(LOBES):
    c, r = np.array(lb["c"]), np.array(lb["r"]) * INTERIOR_K
    ir = random.Random(SEED * 1000 + 700 + li)
    for d in fib(max(60, int(420 * lb["r"][0] * lb["r"][1]))):
        if d[2] < -0.62:
            continue
        p = c + r * d
        n = unit(d / r)
        vals = (ir.uniform(0, 2 * math.pi), ir.uniform(0.25, 0.33), ir.uniform(0.78, 0.90), ir.uniform(8, 20),
                ir.uniform(-0.30, -0.18), ir.uniform(-0.3, 0.3), ir.uniform(-0.03, 0.03), ir.random())
        if any(lobe_norm(p, o, INTERIOR_K) < 1.0 for oi, o in enumerate(LOBES) if oi != li):
            continue
        if any(np.linalg.norm(p - o["c"]) < 0.86 * o["R"] for o in CLUMPS):
            continue
        if any(np.linalg.norm(p - o) < 0.21 for o in INNER):
            continue
        INNER.append(p)
        t1 = unit(np.cross(n, UP) if abs(n[2]) < 0.95 else np.cross(n, [1.0, 0, 0]))
        tm = rot_about(t1, n, vals[0])
        pt = math.radians(vals[3])
        L = vals[1]
        V, T, UV = leaf_mesh(L, vals[2] * L, cup=vals[4], bend=-0.16, twist=0.0, th=0.20 * vals[2] * L, res="back")
        V = place(V, p + n * 0.015 - tm * 0.45 * L, unit(math.cos(pt) * tm + math.sin(pt) * n), n, vals[5])
        LEAF.add(V, T, UV, new_cell("leaf", 1.6 * vals[2] * L * 0.6, L * 0.6, res="back", ring=5, clump=-1,
                                    light=0.13 + vals[6], rand=vals[7]))
LOG["inner_leaves"] = len(INNER)
LOG["tris"]["inner_leaves"] = LEAF.tris() - LOG["tris"]["leaves"]

# hidden clump cores and dark lobe interior volumes (same part and material as the leaves; never meant to be seen)
for i, q in enumerate(CLUMPS):
    r = CORE_K * q["R"]
    V, T, UV = blob_mesh(q["c"], q["a"], q["e1"], q["e2"], r, q["kax"], 6, 10, 0.07, 71)
    LEAF.add(V, T, UV, new_cell("core", 2 * math.pi * r * 0.30, math.pi * r * 0.30, clump=i))
for li, lb in enumerate(LOBES):
    r = np.array(lb["r"]) * INTERIOR_K
    V, T, UV = blob_mesh(np.array(lb["c"]), UP, np.array([1.0, 0, 0]), np.array([0, 1.0, 0]),
                         np.array([r[0], r[1], r[2]]), 1.0, 9, 16, 0.07, 73)
    LEAF.add(V, T, UV, new_cell("interior", 2 * math.pi * r[0] * 0.22, math.pi * r[2] * 0.30, lobe=li))
LOG["tris"]["cores_and_interiors"] = LEAF.tris() - LOG["tris"]["leaves"] - LOG["tris"]["inner_leaves"]

# fit the foliage to O006's foliage bounds (per-axis scale and shift; the factors are reported)
Vall = np.concatenate(LEAF.V)
mn, mx = Vall.min(0), Vall.max(0)
t0, t1 = np.array(O006_FOLIAGE_BOUNDS[0]), np.array(O006_FOLIAGE_BOUNDS[1])
FIT_S = (t1 - t0) / (mx - mn)
FIT_O = t0 - mn * FIT_S
LEAF.V = [v * FIT_S + FIT_O for v in LEAF.V]
print("FIT", FIT_S.round(4).tolist(), FIT_O.round(4).tolist(), "pre-fit bounds", mn.round(3).tolist(), mx.round(3).tolist())

# twigs: from the nearest point of the held limbs to each clump (after the fit, so they meet the fitted clumps)
LIMB = TRUNK_V[:, 2] > 1.55
LV, LN = TRUNK_V[LIMB], TRUNK_N[LIMB]
for i, q in enumerate(CLUMPS):
    cr = random.Random(SEED * 1000 + 900 + i)
    c = q["c"] * FIT_S + FIT_O
    end = c - q["a"] * 0.10 * q["R"]
    k = int(np.argmin(np.linalg.norm(LV - end, axis=1)))
    start = LV[k] - LN[k] * 0.03
    span = float(np.linalg.norm(end - start))
    q["twig_m"] = round(span, 3)
    if span < 0.12:
        continue
    midp = 0.5 * (start + end) + UP * span * cr.uniform(0.04, 0.14) + \
        np.array([cr.uniform(-1, 1), cr.uniform(-1, 1), 0.0]) * span * 0.06
    tt = np.linspace(0, 1, 5)[:, None]
    P = (1 - tt) ** 2 * start + 2 * (1 - tt) * tt * midp + tt * tt * end
    r0 = min(0.045, 0.022 + 0.018 * span)
    V, T, UV = tube_mesh(P, r0, 0.014)
    TWIG.add(V, T, UV, new_cell("twig", 2 * math.pi * r0 * 0.9, span * 0.45, clump=i))
LOG["tris"]["twigs"] = TWIG.tris()
LOG["clumps"] = len(CLUMPS)
print("COMPOSE", json.dumps(LOG))

# ---------------------------------------------------------------- atlas: shelf-pack the cells
PAINT = 2048
CELL_M = 1          # texels kept clear inside each cell edge


def pack(scale):
    """Shelf packing, tallest first. Returns rects (x, y, w, h) in texels or None if the atlas overflows."""
    size = [(max(6, int(round(c["wm"] * scale))), max(6, int(round(c["hm"] * scale)))) for c in CELLS]
    rects = [None] * len(CELLS)
    x = y = shelf = 0
    for ci in sorted(range(len(CELLS)), key=lambda i: (-size[i][1], -size[i][0], i)):
        w, h = size[ci]
        if x + w > PAINT:
            x, y, shelf = 0, y + shelf, 0
        if y + h > PAINT:
            return None
        rects[ci] = (x, y, w, h)
        x += w
        shelf = max(shelf, h)
    return rects


lo, hi = 20.0, 1200.0
for _ in range(40):
    midv = 0.5 * (lo + hi)
    if pack(midv) is None:
        hi = midv
    else:
        lo = midv
PX_PER_M = lo
RECTS = pack(PX_PER_M)
print("ATLAS", round(PX_PER_M, 2), "px/m along a leaf;", len(CELLS), "cells")


def atlas_uv(part):
    UV = np.concatenate(part.UV)
    R = np.array([RECTS[c] for c in np.concatenate(part.CELL)], np.float64)
    out = np.empty_like(UV)
    out[..., 0] = (R[:, None, 0] + CELL_M + UV[..., 0] * (R[:, None, 2] - 2 * CELL_M)) / PAINT
    out[..., 1] = (R[:, None, 1] + CELL_M + UV[..., 1] * (R[:, None, 3] - 2 * CELL_M)) / PAINT
    return out


# ---------------------------------------------------------------- materials (flat source colours; the look is painted)
def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def lin(h):
    c = hexrgb(h)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def make_mat(name, col, bump_scale, bump_dist):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = True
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


MAT = {"leaf": make_mat("oak_foliage", "7DA83A", 30.0, 0.0005),    # almost smooth: soft leaf skin
       "twig": make_mat("oak_twig", "5E3F22", 60.0, 0.0012)}       # faint bark relief

# ---------------------------------------------------------------- build objects
root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
trunk.parent = root
objs = []
for pname, part, mk in (("Foliage", LEAF, "leaf"), ("Twigs", TWIG, "twig")):
    V, T = np.concatenate(part.V), np.concatenate(part.T)
    me = bpy.data.meshes.new(f"oak_{pname.lower()}")
    me.from_pydata(V.tolist(), [], T.tolist())
    me.update()
    got = np.empty(len(T) * 3, np.int64)
    me.loops.foreach_get("vertex_index", got)
    assert (got == T.ravel()).all(), "loop order changed"
    uvl = me.uv_layers.new(name="UVMap")
    uvl.data.foreach_set("uv", atlas_uv(part).reshape(-1, 2).ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(T), bool))
    me.materials.append(MAT[mk])
    ob = bpy.data.objects.new(f"{NAME}_{pname}", me)
    scene.collection.objects.link(ob)
    ob.parent = root
    print("PART", pname, len(me.vertices), len(me.polygons))
    objs.append(ob)

if PREVIEW:
    if os.environ.get("OAK_PREVIEW") == "cores":         # check aid: hidden volumes glow magenta, leaves are black
        fol = objs[0].data
        MAT["leaf"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0, 0, 0, 1)
        mk = bpy.data.materials.new("hidden_volume_marker")
        mk.use_nodes = True
        pb = mk.node_tree.nodes["Principled BSDF"]
        pb.inputs["Base Color"].default_value = (0, 0, 0, 1)
        pb.inputs["Emission"].default_value = (1, 0, 1, 1)
        pb.inputs["Emission Strength"].default_value = 1.0
        fol.materials.append(mk)
        kinds = np.array([c["kind"] in ("core", "interior") for c in CELLS])
        fol.polygons.foreach_set("material_index", kinds[np.concatenate(LEAF.CELL)].astype(np.int32))
    bpy.ops.object.select_all(action="DESELECT")
    for o in [root, trunk] + objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "oak_preview.glb"), export_format="GLB", use_selection=True,
                              export_yup=True, export_cameras=False, export_lights=False, export_animations=False)
    pts = np.concatenate([np.concatenate(LEAF.V), np.concatenate(TWIG.V), TRUNK_V])
    print("PREVIEW_SIZE", (pts.max(0) - pts.min(0)).round(3).tolist(), pts.min(0).round(3).tolist())
    print("PREVIEW_TRIS", {o.name: len(o.data.polygons) for o in objs}, len(trunk.data.polygons))
    sys.exit(0)

# ---------------------------------------------------------------- painted bake (method of rock R003 / bush BR002)
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.seed = 0
scene.render.threads_mode = "FIXED"
scene.render.threads = 8
wbake = bpy.data.worlds.new("bake_world")
wbake.use_nodes = True
wbake.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
scene.world = wbake


def uv_overlap_px(objects, n=PAINT):
    """Atlas texels whose centres fall strictly inside two faces (same part or different parts); numpy raster of the
    UVs at the atlas size. Strictly inside: the cells are grids of faces sharing edges, and a centre on a shared edge
    belongs to neither face."""
    hits = np.zeros((n, n), dtype=np.int16)
    for o in objects:
        uvd = np.empty(len(o.data.loops) * 2, np.float64)
        o.data.uv_layers.active.data.foreach_get("uv", uvd)
        tri = uvd.reshape(-1, 3, 2) * n
        for a, b, c in tri:
            x0, x1 = max(0, int(min(a[0], b[0], c[0]))), min(n - 1, int(max(a[0], b[0], c[0])) + 1)
            y0, y1 = max(0, int(min(a[1], b[1], c[1]))), min(n - 1, int(max(a[1], b[1], c[1])) + 1)
            dd = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(dd) < 1e-12:
                continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            l1 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / dd
            l2 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / dd
            hits[y0:y1 + 1, x0:x1 + 1] += ((l1 > 1e-6) & (l2 > 1e-6) & (l1 + l2 < 1 - 1e-6)).astype(np.int16)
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


bpy.ops.object.select_all(action="DESELECT")
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]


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
    r = bake("EMIT", new_img(name, PAINT), samples=1)
    for key, m in MAT.items():
        nt = m.node_tree
        nt.links.new(saved[key][0], nt.nodes["Material Output"].inputs["Surface"])
        for n in [n for n in nt.nodes if n.name.startswith("tmp_")]:
            nt.nodes.remove(n)
    return r


def position(nt, key):
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    geo.name = "tmp_geo"
    add = nt.nodes.new("ShaderNodeVectorMath")
    add.name = "tmp_add"
    add.operation = "ADD"
    add.inputs[1].default_value = (10.0, 10.0, 10.0)        # all positive, so texels no face covers stay 0 (coverage)
    nt.links.new(geo.outputs["Position"], add.inputs[0])
    return add.outputs[0]


img_n = new_img(f"{BASE}_normal", PAINT, float_buf=False)
CACHE = os.environ.get("OAK_BAKES")                      # working aid only: reuse this build's own bakes while the
if CACHE and os.path.exists(CACHE):                      # paint is tuned (same seed and geometry). Not for delivery.
    z = np.load(CACHE)
    assert int(z["tris"]) == LEAF.tris() + TWIG.tris(), "bake cache is from another geometry"
    ao, ao_big, nobj, nt_tan, pos = z["ao"], z["ao_big"], z["nobj"], z["nt_tan"], z["pos"]
    print("BAKES loaded from", CACHE)
else:
    wbake.light_settings.distance = 0.05                 # small AO: under a neighbouring leaf, at a leaf's base
    ao = bake("AO", new_img("bake_ao", PAINT), samples=16)[..., 0]
    wbake.light_settings.distance = 0.45                 # large AO: the valleys between clumps, inside the crown
    ao_big = bake("AO", new_img("bake_ao_big", PAINT), samples=24)[..., 0]
    nobj = bake("NORMAL", new_img("bake_nobj", PAINT), normal_space="OBJECT", samples=1) * 2.0 - 1.0
    nt_tan = bake("NORMAL", img_n, normal_space="TANGENT", samples=4)
    pos = emit_bake("bake_pos", position)
    if CACHE:
        np.savez(CACHE, ao=ao, ao_big=ao_big, nobj=nobj, nt_tan=nt_tan, pos=pos, tris=LEAF.tris() + TWIG.tris())


def soften(a, n=2):
    for _ in range(n):
        p = np.pad(a, 1, mode="edge")
        a = sum(p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9.0
    return a


COV = pos[..., 2] > 1.0
DIL = 6
ao, ao_big, nobj, pos = (dilate(x, COV, DIL) for x in (ao, ao_big, nobj, pos))
nt_tan = dilate(nt_tan, COV, DIL)
img_n.pixels.foreach_set(np.concatenate([nt_tan, np.ones(nt_tan.shape[:2] + (1,))], axis=2).astype(np.float32).ravel())
img_n.update()
COVERAGE = round(float(COV.mean()), 4)
print("BAKE_COVERAGE", COVERAGE)

# what each texel is, from the cell grid: kind, place on the blade (u round the section, v along), ring and light
KIND = np.zeros((PAINT, PAINT), np.int8)                 # 0 nothing, 1 leaf, 2 clump core, 3 interior, 4 twig
AU, AV, AL, AR = (np.zeros((PAINT, PAINT), np.float32) for _ in range(4))
AS = np.zeros((PAINT, PAINT), np.float32)                # across the upper face, -1..1 (beyond: rim and underside)
CODE = {"leaf": 1, "core": 2, "interior": 3, "twig": 4}
for ci, c in enumerate(CELLS):
    x, y, w, h = RECTS[ci]
    uu = np.clip((np.arange(w) + 0.5 - CELL_M) / (w - 2 * CELL_M), 0, 1).astype(np.float32)
    vv = np.clip((np.arange(h) + 0.5 - CELL_M) / (h - 2 * CELL_M), 0, 1).astype(np.float32)
    sl = (slice(y, y + h), slice(x, x + w))
    KIND[sl] = CODE[c["kind"]]
    AU[sl] = uu[None, :]
    AV[sl] = vv[:, None]
    if c["kind"] == "leaf":
        u0, u1 = SEC[c["res"]]["top_u"]
        AS[sl] = ((uu - u0) / (u1 - u0) * 2 - 1)[None, :]
        AL[sl] = c["light"]
        AR[sl] = c["rand"]
    elif c["kind"] == "core":
        AL[sl] = CLUMPS[c["clump"]]["tone"]
kind = np.where(COV, KIND, 0)
for _ in range(DIL):                                     # the dilated ring takes its neighbour's kind
    grow = np.zeros_like(kind)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        grow = np.maximum(grow, np.roll(kind, (dy, dx), (0, 1)))
    kind = np.where(kind > 0, kind, grow)
kind = np.where(KIND > 0, KIND, kind)

ao = soften(ao, 2)                                       # the atlas is about 81 % covered, so the AO passes use few
ao_big = soften(ao_big, 3)                               # samples (16 and 24) and are smoothed here instead
cav = np.clip(ao, 0, 1) ** 1.1
big = np.clip(ao_big, 0, 1)
up = np.clip(nobj[..., 2], 0, 1)
P = (pos.reshape(-1, 3) - 10.0).astype(np.float32)
tint = vnoise(P, 5.0, 51).reshape(PAINT, PAINT)          # leaf to leaf value change, about 20 cm
broad = vnoise(P, 1.1, 53).reshape(PAINT, PAINT)         # broad warm/cool drift across the crown, about 0.9 m

# leaves: light = ring and clump (bright in the middle of a rosette and high in the crown), shaped along and across
# the blade, pulled down in the valleys (large AO) and where a neighbour covers it (small AO); then one colour ramp
tb = np.clip((AV - 0.03) / 0.94, 0, 1)
along = (0.80 + 0.28 * sstep(0.0, 0.10, tb)) - 0.20 * sstep(0.18, 1.0, tb)
s_in = np.clip(np.abs(AS), 0, 1)
across = 1.0 - 0.20 * s_in ** 2
under = sstep(1.0, 1.35, np.abs(AS))                     # 0 on the upper face, 1 on the underside
light = AL * along * across * (1.0 - 0.42 * under)
sky = sstep(-0.35, 0.75, nobj[..., 2])                   # 0 facing down, 1 facing the sky (no sun direction)
light = light * (0.58 + 0.42 * sky) * (0.44 + 0.56 * big ** 1.3) * (0.72 + 0.28 * cav)
light = light * (1.0 + 0.07 * tint) + 0.03 * (AR - 0.5)
STOPS = (0.0, 0.22, 0.40, 0.54, 0.67, 0.80, 0.94)
RAMP_HEX = ("203612", "365A1C", "568424", "92AC2C", "C6D03A", "E6E24E", "F6F07C")
RAMP = np.array([lin(h) for h in RAMP_HEX])
lt = np.clip(light, 0, 1)
lf = np.stack([np.interp(lt, STOPS, RAMP[:, k]) for k in range(3)], axis=-1)
wm = sstep(-0.5, 0.5, broad)[..., None]                  # calm drift: a little warmer or cooler by region
lf = lf * (1 - 0.10 * wm) + lf * np.array([1.06, 1.0, 0.86]) * 0.10 * wm
dark = (0.55 + 0.45 * big)[..., None] * (0.75 + 0.25 * cav)[..., None]
pole = sstep(0.50, 0.08, AV)                             # clump cores: 1 at the outward pole, 0 from the equator back
lc = np.clip(AL * (0.22 + 0.40 * pole * (0.55 + 0.45 * big)) * (0.80 + 0.20 * cav), 0, 1)
cr_ = np.stack([np.interp(lc, STOPS, RAMP[:, k]) for k in range(3)], axis=-1)
it_ = lin("264218") * dark                               # lobe interior volumes
tw_ = (lin("6A4526") * (0.55 + 0.45 * big[..., None]) * (0.80 + 0.20 * cav[..., None])) * (1.0 + 0.06 * tint[..., None])
k3 = kind[..., None]
paint = np.where(k3 == 1, lf, np.where(k3 == 2, cr_, np.where(k3 == 3, it_, np.where(k3 == 4, tw_, lin("3E7A2A")))))
paint = np.clip(paint, 0, 1)
paint = np.where(paint <= 0.0031308, paint * 12.92, 1.055 * np.power(paint, 1 / 2.4) - 0.055)
img_p = bpy.data.images.new(f"{BASE}_albedo", PAINT, PAINT, alpha=False)
img_p.pixels.foreach_set(np.concatenate([paint, np.ones(paint.shape[:2] + (1,))], axis=2).astype(np.float32).ravel())
img_p.update()
img_p.pack()
img_n.pack()

PBR = {"leaf": (0.78, 0.28, 0.0), "twig": (0.90, 0.20, 0.0)}   # roughness, specular, metallic (leaf as O006's)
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
    if im not in [img_p, img_n] + BARK_IMAGES:
        bpy.data.images.remove(im)
scene.world = None

bpy.ops.object.select_all(action="DESELECT")
for o in [root, trunk] + objs:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f"{BASE}.glb"), export_format="GLB", use_selection=True,
                          export_apply=True, export_yup=True, export_cameras=False, export_lights=False,
                          export_animations=False, export_extras=False, export_materials="EXPORT",
                          export_texcoords=True, export_normals=True, export_tangents=True, export_colors=False,
                          export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{BASE}.blend"), compress=True)

tri = lambda o: len(o.data.polygons) if all(len(p.vertices) == 3 for p in o.data.polygons) else \
    sum(len(p.vertices) - 2 for p in o.data.polygons)
allo = [trunk] + objs
pts = np.array([o.matrix_world @ v.co for o in allo for v in o.data.vertices])
mn, mx = pts.min(0), pts.max(0)
fol = np.concatenate(LEAF.V)
rnd = lambda a, k=4: [round(float(c), k) for c in a]
info = {"version": "O008", "seed": SEED, "source_trunk": "oak_o006/oak_o006.blend : ENV003_Oak_O006_Trunk (unchanged)",
        "parts": {o.name: {"tris": tri(o), "materials": [m.name for m in o.data.materials]} for o in allo},
        "total_tris": sum(tri(o) for o in allo),
        "bounds_blender": {"min": rnd(mn), "max": rnd(mx), "size": rnd(mx - mn)},
        "bounds_godot_m": {"x_width": round(float(mx[0] - mn[0]), 4), "y_height": round(float(mx[2] - mn[2]), 4),
                           "z_depth": round(float(mx[1] - mn[1]), 4)},
        "foliage_bounds_blender": {"min": rnd(fol.min(0)), "max": rnd(fol.max(0))},
        "o006_foliage_bounds_blender": {"min": list(O006_FOLIAGE_BOUNDS[0]), "max": list(O006_FOLIAGE_BOUNDS[1])},
        "fit": {"scale": rnd(FIT_S), "offset": rnd(FIT_O)},
        "composition": LOG,
        "paint_atlas_px": PAINT, "atlas_px_per_m_along_full_leaf": round(PX_PER_M, 1), "atlas_cells": len(CELLS),
        "paint_coverage": COVERAGE, "uv_overlap_px": UV_OVERLAP}
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, f"{BASE}_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
meta = {"version": "O008", "frame": "Blender Z-up metres, before the fit (apply fit.scale and fit.offset per axis)",
        "fit": info["fit"],
        "lobes": [{"name": lb["name"], "centre": list(lb["c"]), "radii": list(lb["r"]), "clump_radius": lb["rc"],
                   "clumps": sum(1 for q in CLUMPS if q["lobe"] == li)} for li, lb in enumerate(LOBES)],
        "clumps": [{"id": i, "lobe": LOBES[q["lobe"]]["name"], "fill_pass": q["fill"], "centre": rnd(q["c"]),
                    "axis": rnd(q["a"]), "radius": round(q["R"], 4), "flatten": round(q["kax"], 3),
                    "centre_fitted": rnd(q["c"] * FIT_S + FIT_O), "pole": rnd(q["layout"]["pole"]),
                    "spiral_hand": int(q["layout"]["hand"]), "divergence_deg": round(q["layout"]["div_deg"], 2),
                    "spacing_exponent": round(q["layout"]["expo"], 3), "leaves_planned": q["layout"]["planned"],
                    "reach_variation": [round(q["layout"]["reach"][0], 3), round(math.degrees(q["layout"]["reach"][1]), 1)],
                    "pitch_variation_deg": [round(q["layout"]["lift"][0], 2), round(math.degrees(q["layout"]["lift"][1]), 1)],
                    "row_drop_deg": [round(q["layout"]["low"][0], 2), round(math.degrees(q["layout"]["low"][1]), 1)],
                    "swirl_deg": round(q["layout"]["swirl"], 2), "inner_tier_leaves_planned": q["layout"]["inner_tier"],
                    "tone": round(q["tone"], 3), "leaves_per_band": q["rings"], "twig_m": q["twig_m"]}
                   for i, q in enumerate(CLUMPS)],
        "layout": "leaves on a spiral from each clump's pole (no rings); pole, hand, divergence, spacing and the "
                  "three round-the-clump variations are per clump; the angles after each amplitude are the azimuth "
                  "round the pole where the variation peaks (degrees from the clump's e1 towards e2 about the pole); "
                  "leaves_per_band counts built leaves by nearest profile band (7, 27, 52, 79, 106 degrees from the pole)",
        "inner_leaves": LOG["inner_leaves"]}
with open(os.path.join(OUT, f"{BASE}_clumps.json"), "w") as fh:
    json.dump(meta, fh, indent=1)
