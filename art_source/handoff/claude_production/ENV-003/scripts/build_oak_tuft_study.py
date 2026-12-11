"""ENV-003 oak study builder after O008 (Fable): fewer, larger clumps, each a fan of narrow leaflets over a body of
broad leaves. A render study for a possible O009 dispatch, not a delivery: it writes to a scratch folder and nothing
it builds is stored in the repository. Notes and sheet: ../oak_o008_studies/.

Why: read at 3x, the approved oak shows about 20 clumps from the front, each a ball about 0.8 to 0.95 m across.
A clump has two parts: on its upper side a fan of narrow leaflets (about 0.23 m long and 0.10 m wide) runs out from
one point, and under it is a deeper green body with a scalloped lower rim. O008 has 42 clumps about 0.65 m across,
and every leaf is a broad paddle (width 0.78 to 0.84 of length).

What this study changes from build_oak_o008.py (everything else is that builder's code):
  Clumps:  radius x K["rc"], with spacing K["sp"] and K["fill_sp"], so fewer and larger clumps.
  Fan:     narrow leaflets on a spiral from the pole down to K["split"] degrees, sized in metres (K["len"], width
           K["w"] of length), as many as cover that cap K["cover"] times, plus K["caps"] short leaflets over the hub.
  Body:    broad leaves on a second spiral from there to under the rim (K["lenb"], K["wb"], K["coverb"]), painted
           with K["body_light"] of the profile's light.
  Inner tier: K["inner"] broad leaves per clump in three belts, so the gaps between leaves show leaf, not core.
Held: trunk, bark, envelope fit, lobe plan, pole direction, leaf mesh code, profile table, ramp and every other
paint factor, atlas and bake.

Study 2 (same file, all switched by OAK_K; the defaults in K are the first study's values):
  Paint:   K["p_ball"] = 1 takes three light terms from the leaf's place on its clump's ball in place of the leaf
           itself: ring light by the angle from the clump's pole, sky light by the ball's outward direction, and the
           shade of the other balls in place of the large AO. Neighbouring leaves then share one gradient.
           K["p_rim"], K["p_tip"], K["p_base"], K["p_cav"], K["p_tint"], K["p_jit"], K["p_under"] and
           K["inner_light"] set how much the paint still changes from leaf to leaf.
  Study 2 as recorded: OAK_K="w=0.66,cover=1.75,len=0.22,caps=4,body_light=1.0,p_ring=0.3,p_gain=1.14,p_ball=1.0,
           ball_shift=4,p_jit=0.2,p_base=0.10,p_tip=0.04,p_rim=0.04,p_cav=0.06,p_tint=0.02,p_under=0.25,
           inner_light=0.85"

  blender -b --factory-startup --python-exit-code 1 -P build_oak_tuft_study.py -- <scratch_out_dir> [seed]
  OAK_PREVIEW=1 ...: geometry only, with flat colours by band standing in for the paint.
  OAK_K="rc=1.1,sp=0.9,...": override study constants (see K below).
  OAK_BAKES=<file.npz>: working aid, as in the O008 builder.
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
NAME = "ENV003_Oak_Study"
BASE = "oak_study"
K = {"rc": 1.08, "sp": 0.90, "fill_sp": 0.80, "fill_k": 0.90,   # clumps: radius factor, spacing, fill pass
     "split": 52.0,                                                # degrees from the pole where the fan ends
     "len": 0.26, "w": 0.50, "cover": 1.20,                        # fan leaflets: length (m), width / length, coverage
     "lenb": 0.26, "wb": 0.78, "coverb": 1.15, "body_light": 0.88,  # body leaves below the fan
     "bend": 0.62, "lift": -4.0, "yaw": 9.0, "inner": 6.0, "caps": 3.0,
     # paint (second study): the defaults are O008's paint, which the first study used
     "p_rim": 0.20, "p_tip": 0.20, "p_cav": 0.28, "p_tint": 0.07,  # leaf-level contrast: rim, tip, small AO, leaf to leaf
     "p_ring": 0.0,                                                # 0..1: lift the light of the middle rings
     "p_gain": 1.0,                                                # overall light before the ramp
     # paint (third study): light from the place on the clump's ball, so neighbouring leaves share one gradient
     "p_ball": 0.0,                                                # 0 = light per leaf (above), 1 = light per ball
     "ball_shift": 14.0,                                           # degrees: a leaf reaches down the ball from its ring
     "p_occ": 0.85,                                                # strength of the shade one ball puts on the next
     "p_jit": 1.0,                                                 # leaf to leaf light step (1 = as before)
     "p_base": 0.28, "p_under": 0.42,                              # darker leaf base; darker underside
     "inner_light": 0.60}                                          # inner-tier leaf: share of an outer leaf's light
for _kv in filter(None, os.environ.get("OAK_K", "").split(",")):
    K[_kv.split("=")[0]] = float(_kv.split("=")[1])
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
for _lb in LOBES:
    _lb["rc"] *= K["rc"]                                 # study: larger clumps
CROWN_C = np.array([0.10, 0.12, 2.85])
SPACING = K["sp"]       # study: clumps stand apart (O008: 0.88)
FILL_SPACING = K["fill_sp"]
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
RING_LIGHT = tuple(a + K["p_ring"] * (b - a) for a, b in zip(RING_LIGHT, (1.06, 0.98, 0.84, 0.58, 0.30)))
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
for spacing, shrink in ((SPACING, 1.0), (FILL_SPACING, K["fill_k"])):
    for ci in order:
        li, p, n = cands[ci]
        R = LOBES[li]["rc"] * shrink * rng.uniform(0.88, 1.13)
        if all(np.linalg.norm(p - q["p"]) > spacing * (R + q["R"]) for q in CLUMPS):
            CLUMPS.append({"lobe": li, "p": p, "n": n, "R": R, "fill": shrink < 1.0})
print("CLUMPS", len(CLUMPS), [sum(1 for q in CLUMPS if q["lobe"] == li) for li in range(len(LOBES))],
      sum(1 for q in CLUMPS if q["fill"]))

# ---------------------------------------------------------------- compose
LEAF, TWIG = Part(), Part()
INNER_N = int(K["inner"])
INNER_R = 0.74          # their radius against the clump radius
CORE_K = 0.48           # O008: the hidden clump core is smaller (O007: 0.60), so it sits deeper under the leaves
INNER_L = 0.95          # their length against the clump radius
INNER_LIGHT = K["inner_light"]   # paint: an inner-tier leaf takes this share of an outer leaf's light at the same place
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
    q["pa"] = pa
    q["rings"] = []
    TH = [r_[0] for r_ in RINGS]
    buckets = [[] for _ in RINGS]
    # the clump has two parts on spirals from the pole. Fan: narrow leaflets from the hub down to K["split"] degrees.
    # Body: broad leaves from there to under the rim. Both are sized in metres, with a mild scale by clump size, and
    # spread evenly over their part of the clump.
    rs = 0.72 + 0.28 * R / 0.42
    hand = cr.choice((1.0, -1.0))
    q["layout"] = {"hand": int(hand)}
    for part, t0, t1, ln, wk, cov in (("leaflet", 8.0, K["split"], K["len"], K["w"], K["cover"]),
                                      ("body", K["split"] + 3.0, 111.0, K["lenb"], K["wb"], K["coverb"])):
        c0, c1 = math.cos(math.radians(t0)), math.cos(math.radians(t1))
        tot = int(round(cov * 2 * math.pi * R * R * (c0 - c1) / ((ln * rs) ** 2 * wk * 0.72)))
        ph0 = cr.uniform(0, 2 * math.pi)
        div = math.radians(137.508 + cr.uniform(-1.6, 1.6))
        reach_a, reach_d = cr.uniform(0.06, 0.18), cr.uniform(0, 2 * math.pi)
        lift_a, lift_d = cr.uniform(3.0, 8.0), cr.uniform(0, 2 * math.pi)
        q["layout"][part + "s_planned"] = tot
        for k in range(tot):
            ph = ph0 + hand * div * k + cr.uniform(-0.14, 0.14)
            thd = math.degrees(math.acos(c0 - (k + 0.5) / tot * (c0 - c1))) + cr.uniform(-3.0, 3.0)
            ri_ = int(np.argmin([abs(thd - t_) for t_ in TH]))
            reach = (1.0 + reach_a * math.cos(ph - reach_d)) * cr.uniform(0.84, 1.16)
            fan = part == "leaflet"
            buckets[ri_].append({"th": math.radians(thd), "ph": ph,
                                 "L": ln * rs * reach * (0.80 + 0.20 * min(1.0, thd / 30.0) if fan else 1.0), "wk": wk,
                                 "pitch": float(np.interp(thd, TH, [r_[4] for r_ in RINGS])) + (K["lift"] if fan else 0.0)
                                 + lift_a * math.cos(ph - lift_d) + cr.uniform(-5, 5),
                                 "res": "full" if fan else ("lite" if thd < 80 else "back"),
                                 "light": float(np.interp(thd, TH, RING_LIGHT)) * (1.0 if fan else K["body_light"]),
                                 "yaw": math.radians(cr.uniform(-K["yaw"], K["yaw"]) * (1.0 if fan else 1.6)),
                                 "rk": 1.0, "kind": part})
    for j in range(int(K["caps"])):                      # short leaflets across the pole close the hub
        buckets[0].insert(0, {"th": math.radians(cr.uniform(9, 15)),
                              "ph": 0.7 + j * 2 * math.pi / K["caps"] + cr.uniform(-0.3, 0.3),
                              "L": K["len"] * rs * cr.uniform(0.66, 0.82), "wk": 0.62, "pitch": 12.0 + 5.0 * j,
                              "res": "full", "light": RING_LIGHT[0], "yaw": math.radians(cr.uniform(-12, 12)),
                              "rk": 1.0, "kind": "cap"})
    nu = INNER_N + (1 if R > 0.47 else 0) - (1 if R < 0.37 else 0)
    for k in range(nu):                                  # inner tier: a belt of broad leaves over the hidden core
        thd = (26.0, 48.0, 70.0)[k % 3] + cr.uniform(-5, 5)
        buckets[int(np.argmin([abs(thd - t_) for t_ in TH]))].append(
            {"th": math.radians(thd), "ph": 1.2 + 2 * math.pi * (k + cr.uniform(-0.2, 0.2)) / nu,
             "L": INNER_L * R * cr.uniform(0.92, 1.10), "wk": 0.84, "pitch": 2.0 + cr.uniform(-3, 3), "res": "back",
             "light": float(np.interp(thd, TH, RING_LIGHT)) * INNER_LIGHT,
             "yaw": math.radians(hand * cr.uniform(72.0, 108.0)), "rk": INNER_R, "kind": "inner"})
    for ri in range(len(RINGS)):
        built = 0
        for it in buckets[ri]:
            th, ph, rk = it["th"], it["ph"], it["rk"]
            L = it["L"] * cr.uniform(0.92, 1.08)
            W = it["wk"] * L * cr.uniform(0.90, 1.10)
            rad = math.cos(ph) * p1 + math.sin(ph) * p2
            sp = c + rk * R * (kax * math.cos(th) * pa + math.sin(th) * rad)
            nrm = unit(math.cos(th) / kax * pa + math.sin(th) * rad)
            tm = unit(-kax * math.sin(th) * pa + math.cos(th) * rad)
            if it["kind"] == "cap":
                tm = -tm
            tm = math.cos(it["yaw"]) * tm + math.sin(it["yaw"]) * np.cross(nrm, tm)
            pt = math.radians(it["pitch"])
            d = unit(math.cos(pt) * tm + math.sin(pt) * nrm)
            mid = sp + d * 0.55 * L
            ck = CULL_K if ri < 3 else CULL_BACK
            hidden = any(np.linalg.norm(mid - o["c"]) < ck * o["R"] for oi, o in enumerate(CLUMPS) if oi != i) or \
                any(lobe_norm(mid, lb, INTERIOR_K) < 1.0 for lb in LOBES)
            vals = (cr.uniform(0.85, 1.15), cr.uniform(-0.14, 0.14), cr.uniform(-0.34, -0.20), cr.uniform(0.0, 0.05),
                    cr.uniform(-0.20, 0.20), cr.uniform(-0.06, 0.06), cr.random())
            if hidden:
                LOG["culled_inside"] += 1
                continue
            narrow = it["kind"] in ("leaflet", "cap")
            bend = -(L / (rk * R)) * (K["bend"] if narrow else 0.42) * vals[0]
            V, T, UV = leaf_mesh(L, W, cup=vals[2], bend=bend, twist=vals[1], th=(0.30 if narrow else 0.22) * W,
                                 tipup=vals[3], res=it["res"])
            V = place(V, sp + nrm * 0.02 * R, d, nrm, vals[4])
            cs = {"full": 1.0, "lite": 0.85, "back": 0.65}[it["res"]]
            cell = new_cell("leaf", 1.6 * W * cs, L * cs, res=it["res"], ring=ri, clump=i,
                            light=(it["light"] + K["p_jit"] * vals[5]) * tone, rand=vals[6],
                            lfac=it["light"] / float(np.interp(math.degrees(it["th"]), TH, RING_LIGHT)),
                            jit=K["p_jit"] * vals[5])
            LEAF.add(V, T, UV, cell)
            built += 1
            LOG["leaves"] += 1
            LOG["leaves_by_ring"][ri] += 1
            LOG[it["kind"]] = LOG.get(it["kind"], 0) + 1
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
    fol = objs[0].data                                   # flat colours by band stand in for the paint
    for nm_, col_ in (("study_b1", "B2C636"), ("study_b2", "7CA42A"), ("study_b3", "4C7A22"), ("study_b4", "2E5418"),
                      ("study_hidden", "1E3414")):
        fol.materials.append(make_mat(nm_, col_, 30.0, 0.0005))
    MAT["leaf"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = tuple(lin("DADE48")) + (1,)
    def _band(c):
        if c["kind"] in ("core", "interior"):
            return 5
        lg = c.get("light", 0.3)
        return int(np.argmin([abs(lg - v) for v in (0.98, 0.80, 0.60, 0.40, 0.22)]))
    idx = np.array([_band(c) for c in CELLS])
    fol.polygons.foreach_set("material_index", idx[np.concatenate(LEAF.CELL)].astype(np.int32))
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
CL = np.full((PAINT, PAINT), -1, np.int16)               # leaf texels: which clump (third study, light per ball)
LF, JT = np.ones((PAINT, PAINT), np.float32), np.zeros((PAINT, PAINT), np.float32)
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
        if "lfac" in c:
            CL[sl], LF[sl], JT[sl] = c["clump"], c["lfac"], c["jit"]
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
along = (1.08 - K["p_base"] * (1.0 - sstep(0.0, 0.10, tb))) - K["p_tip"] * sstep(0.18, 1.0, tb)
s_in = np.clip(np.abs(AS), 0, 1)
across = 1.0 - K["p_rim"] * s_in ** 2
under = sstep(1.0, 1.35, np.abs(AS))                     # 0 on the upper face, 1 on the underside
light = AL * along * across * (1.0 - K["p_under"] * under)
sky = sstep(-0.35, 0.75, nobj[..., 2])                   # 0 facing down, 1 facing the sky (no sun direction)
shade = 0.44 + 0.56 * big ** 1.3
if K["p_ball"] > 0:
    # Third study. The three terms above that change from leaf to leaf (the leaf's own ring light, its own normal,
    # the large AO in every overlap) are replaced by the same terms taken from the leaf's place on its clump's ball:
    # the angle from the clump's pole, the ball's outward direction, and the shade the other balls put on that place.
    # Neighbouring leaves then share one gradient, top of the ball to its underside, as the reference's clumps do.
    okb = CL >= 0
    ci_ = np.where(okb, CL, 0)
    cc = np.array([q["c"] for q in CLUMPS], np.float32)
    pp = np.array([q["pa"] for q in CLUMPS], np.float32)
    RR = np.array([q["R"] for q in CLUMPS], np.float32)
    tn = np.array([q["tone"] for q in CLUMPS], np.float32)
    Pw = (pos - 10.0).astype(np.float32)
    rel = Pw - cc[ci_]
    dist = np.sqrt((rel * rel).sum(-1)) + 1e-6
    bdir = rel / dist[..., None]
    thp = np.degrees(np.arccos(np.clip((bdir * pp[ci_]).sum(-1), -1, 1)))
    ring = np.interp(np.clip(thp - K["ball_shift"], 0, 180), [r_[0] for r_ in RINGS], RING_LIGHT)
    al_ball = (ring * LF + JT) * tn[ci_]
    sky_ball = sstep(-0.35, 0.75, bdir[..., 2])
    occ = np.zeros((PAINT, PAINT), np.float32)
    for j in range(len(CLUMPS)):
        v = cc[j] - Pw
        d2 = np.maximum((v * v).sum(-1), 1e-6)
        o = np.clip((v * bdir).sum(-1) / np.sqrt(d2), 0, 1) * np.minimum(1.0, RR[j] ** 2 / d2)
        occ += np.where(CL == j, 0, o)
    shade_ball = 1.0 - K["p_occ"] * np.clip(occ, 0, 1)
    wb = np.where(okb, K["p_ball"], 0.0).astype(np.float32)
    leafm = (KIND == 1) & COV & okb
    print("BALL_PAINT leaf texels %d: ring light per leaf %.3f per ball %.3f; sky %.3f / %.3f; shade %.3f / %.3f"
          % (leafm.sum(), AL[leafm].mean(), al_ball[leafm].mean(), sky[leafm].mean(), sky_ball[leafm].mean(),
             shade[leafm].mean(), shade_ball[leafm].mean()))
    light = light / np.maximum(AL, 1e-4) * (AL * (1 - wb) + al_ball * wb)
    sky = sky * (1 - wb) + sky_ball * wb
    shade = shade * (1 - wb) + shade_ball * wb
light = light * (0.58 + 0.42 * sky) * shade * (1.0 - K["p_cav"] + K["p_cav"] * cav)
light = K["p_gain"] * light * (1.0 + K["p_tint"] * tint) + 0.03 * (AR - 0.5)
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
info = {"version": "study after O008", "K": K, "seed": SEED, "source_trunk": "oak_o006/oak_o006.blend : ENV003_Oak_O006_Trunk (unchanged)",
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
meta = {"version": "study after O008", "K": K, "fit": info["fit"],
        "clumps": [{"id": i, "lobe": LOBES[q["lobe"]]["name"], "fill_pass": q["fill"], "centre": rnd(q["c"]),
                    "axis": rnd(q["a"]), "radius": round(q["R"], 4), "tone": round(q["tone"], 3),
                    "layout": q["layout"], "twig_m": q["twig_m"]}
                   for i, q in enumerate(CLUMPS)]}
with open(os.path.join(OUT, f"{BASE}_clumps.json"), "w") as fh:
    json.dump(meta, fh, indent=1)
