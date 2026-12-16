"""ENV-003 oak builder, OP006 (Fable): OP005 with the middle trunk tucked in and the roots shortened for clearance.
Answers Codex's native review of OP005 at ed69bed: Codex's G001 rest mesh at 0.5789 m from the pivot found four new
crossings above 0.15 m (Godot XZ 0 degrees near 0.52 m, 75 at 0.62 m, 180 at 0.44 to 0.58 m, 195 at 0.43 to 0.56 m
and at 1.19 to 1.21 m), and OP005's roots reach past OP004's ground extent. OP005 and every other packet stay as they
are; this is a new file. Deterministic: no random numbers; the same parameters give the same mesh.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_oak_op006.py -- <out_dir> <oak_op004.blend>
  blender -t 1 -b <out_dir>/oak_op006.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/oak_op006.glb

This is build_oak_op005.py with a second set of parameters. OP005 is built from OP004's two objects; so is OP006, by
the same code. With OP006_PRESET=op005 in the environment this script writes oak_op005.blend, and its export is
oak_op005.glb byte for byte (sha256 e8e68304..., checked before the OP006 build), so every difference between OP005
and OP006 comes from the parameters below.

Kept from OP005 (and so from OP004): the foliage object, every face of OP004's wood whose lowest corner is at 1.30 m
or higher, the two materials, the palette and the bark image (OP005's bark function and values, byte for byte).
The method is OP005's: one surface from a field of the trunk and six roots joined by a smooth union, held inside a
clearance radius, meshed with surface nets, reduced and cut at -0.02 m and at Z_TOP, joined to the kept ring by two
rings; bark UVs below 1.40 m on OP002's trunk mapping, blending into the kept UVs by 1.80 m.

Changed for OP006 (everything else is OP005's, value for value):
  trunk      below 0.26 m OP005's flare; above it a smaller trunk round its axis (0.230 m at 0.42 m, 0.218 m at 0.60
             to 0.75 m, 0.224 m at 1.05 m) that widens from 1.14 m into the kept ring (0.234 m at 1.24 m, 0.250 m at
             1.32 m). The field's axis at 1.14 m is moved 0.014 m nearer the pivot (FIELD_AXIS_X, FIELD_AXIS_Y) so
             that widening stays within 0.257 m of the pivot up to 1.24 m; the bark UVs keep OP002's axis.
  roots      the same six roots in the same directions, turns, ridge heights and proportions. Down the trunk a
             root's centre line now follows one flare profile (FLARE) scaled in height per root (GROW), so each
             ridge stays a low lobe 0.236 m from the pivot until about 0.35 to 0.44 m up and then opens out to the
             knee; OP005's ridges went out from the trunk at an even rate and stood 0.29 m from the pivot at 0.42 to
             0.66 m. Five roots are shorter (reach 0.520 to 0.686 m instead of 0.520 to 0.800 m), so at the ground the
             wood stays inside OP004's extent, and beyond the knee their tops are held under TOE_TOP, so they are
             under 0.065 m beyond 0.50 m from the pivot.
  clearance  the clearance radius (LIM) is a safety net only: the surface above is drawn at least 4 mm inside
             Codex's limits (0.264 m at 0.42 to 0.66 m, 0.257 m at 1.14 to 1.24 m), and the limit holds no part
             of it. The legs' limit (0.424 m up to 0.40 m) is kept.
  cut        the field's surface is cut at 1.25 m instead of 1.12 m, so the field, not the two joining rings,
             shapes the widening under the fork.

Builds, in Blender Z-up metres, pivot on the ground under the trunk's foot:
  ENV003_Oak_OP006            identity root empty
    ENV003_Oak_OP006_Trunk     material oak_op006_bark
    ENV003_Oak_OP006_Foliage   material oak_op006_foliage     (OP004's foliage, as OP005's)
Writes oak_op006.blend and oak_op006_build_info.json into <out_dir>.
"""
import bpy, bmesh, math, sys, os, json, hashlib
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
OP004_BLEND = os.path.abspath(argv[1]) if len(argv) > 1 else ""
if not os.path.isfile(OP004_BLEND):
    raise SystemExit("give the path of oak_op004.blend as the second argument")
os.makedirs(OUT, exist_ok=True)
PRESET = os.environ.get("OP006_PRESET", "op006")
if PRESET not in ("op005", "op006"):
    raise SystemExit("OP006_PRESET is op005 or op006")
VER = "OP006" if PRESET == "op006" else "OP005"
NAME = f"ENV003_Oak_{VER}"
STEM = VER.lower().replace("op", "oak_op")


def env(name, default):
    """a trial value from the environment; the delivered files are built with the defaults"""
    v = os.environ.get("OP006_" + name)
    return type(default)(v) if v is not None else default


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------------------------------------------------------------- OP004's two objects, appended as they are
with bpy.data.libraries.load(OP004_BLEND, link=False) as (src_, dst):
    want = ["ENV003_Oak_OP004_Trunk", "ENV003_Oak_OP004_Foliage"]
    for w in want:
        if w not in src_.objects:
            raise SystemExit("oak_op004.blend has no %s" % w)
    dst.objects = want
trunk, foliage = dst.objects
for o in list(bpy.data.objects):          # the old parent comes along; it is not wanted
    if o not in (trunk, foliage):
        bpy.data.objects.remove(o)
for o in (trunk, foliage):
    o.parent = None
    if any(abs(o.matrix_world[i][j] - (1.0 if i == j else 0.0)) > 1e-9 for i in range(4) for j in range(4)):
        raise SystemExit("%s does not have an identity transform" % o.name)
    scene.collection.objects.link(o)
trunk.name = trunk.data.name = f"{NAME}_Trunk"
foliage.name = foliage.data.name = f"{NAME}_Foliage"
LOW_ = VER.lower()
RENAME = {"oak_op004_bark": "oak_%s_bark" % LOW_, "oak_op004_foliage": "oak_%s_foliage" % LOW_}
images = {}
for o in (trunk, foliage):
    if len(o.data.materials) != 1 or o.data.materials[0].name not in RENAME:
        raise SystemExit("%s does not carry one of OP004's materials" % o.name)
    m = o.data.materials[0]
    nodes = [n for n in m.node_tree.nodes if n.type == "TEX_IMAGE"]
    if len(nodes) != 1:
        raise SystemExit("%s does not carry a single image" % m.name)
    images[RENAME[m.name]] = nodes[0]
    nodes[0].image.name = nodes[0].image.name.replace("op004", LOW_)
    m.name = RENAME[m.name]
old_tris = sum(len(q.vertices) - 2 for q in trunk.data.polygons)

# ---------------------------------------------------------------- OP002's trunk axis (bark u, v and the new axis)
TRUNK = [(0.000, 0.000, 0.00), (0.006, 0.000, 0.20), (0.020, -0.004, 0.42), (0.034, -0.012, 0.66),
         (0.016, -0.006, 0.90), (-0.022, 0.008, 1.14), (-0.020, 0.010, 1.32), (0.000, 0.008, 1.44)]
TR = np.array(TRUNK)
TR_LEN = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(TR, axis=0), axis=1))])
V_TILE, U_REPS = 4.2, 3
FORKS_M = (1.44, 2.32)       # OP002's fork and the leader's end, where the bark image calms its grain


def spline(keys, z):
    """smooth interpolation through (z, value) keys (monotone cubic, flat beyond the ends)"""
    kz = np.array([k[0] for k in keys])
    kv = np.array([k[1] for k in keys])
    z = np.clip(np.asarray(z, dtype=float), kz[0], kz[-1])
    i = np.clip(np.searchsorted(kz, z) - 1, 0, len(kz) - 2)
    h = kz[i + 1] - kz[i]
    t = (z - kz[i]) / h
    d = np.diff(kv) / np.diff(kz)
    m = np.zeros(len(kz))
    m[1:-1] = np.where(d[:-1] * d[1:] > 0, 2 / (1 / np.where(d[:-1] == 0, 1e-9, d[:-1]) + 1 / np.where(d[1:] == 0, 1e-9, d[1:])), 0)
    m[0], m[-1] = d[0], d[-1]
    h00, h10, h01, h11 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t, -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
    return h00 * kv[i] + h10 * h * m[i] + h01 * kv[i + 1] + h11 * h * m[i + 1]


AXIS_X = [(-0.10, 0.0)] + [(z, x) for x, y, z in TRUNK] + [(2.2, 0.0)]
AXIS_Y = [(-0.10, 0.0)] + [(z, y) for x, y, z in TRUNK] + [(2.2, 0.008)]


def along(z):
    """metres of OP002's trunk axis from the ground up to height z (straight on above the fork)"""
    z = np.asarray(z, dtype=float)
    return np.where(z <= TR[-1, 2], np.interp(z, TR[:, 2], TR_LEN), TR_LEN[-1] + (z - TR[-1, 2]))


def trunk_uv(p):
    """u round the trunk's axis, wrap line at the back (+Y), three tiles round; v along the trunk's axis"""
    z = max(p[2], -0.02)
    dx, dy = p[0] - float(spline(AXIS_X, z)), p[1] - float(spline(AXIS_Y, z))
    ang = math.atan2(-dx, dy)
    return [(ang / (2 * math.pi)) % 1.0 * U_REPS, max(0.002, float(along(z))) / V_TILE, math.hypot(dx, dy)]


# ---------------------------------------------------------------- the kept wood
ZF = env("ZF", 1.30)       # a face of OP004's wood keeps its corners if its lowest corner is at this height or higher
bm = bmesh.new()
bm.from_mesh(trunk.data)
uvl = bm.loops.layers.uv.active
keep = {f for f in bm.faces if min(v.co.z for v in f.verts) >= ZF}
cut_edges = [e for e in bm.edges if len(e.link_faces) == 2 and sum(f in keep for f in e.link_faces) == 1]
ring_v = list({v for e in cut_edges for v in e.verts})
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f not in keep], context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
kept_faces = len(bm.faces)
kept_tris = sum(len(f.verts) - 2 for f in bm.faces)
ring_open = [v for v in ring_v if sum(1 for e in v.link_edges if e.is_boundary) != 2]
if ring_open or len(ring_v) < 12:
    raise SystemExit("the cut through OP004's wood at %.2f m is not one clean ring (%d corners)" % (ZF, len(ring_v)))
NR = len(ring_v)
ring_v.sort(key=lambda v: math.atan2(v.co.y, v.co.x))
RING_Z = [v.co.z for v in ring_v]

# ---------------------------------------------------------------- the new lower wood: a field
Z_TOP = env("Z_TOP", 1.12 if PRESET == "op005" else 1.25)   # the new surface is cut here and carried up to the kept ring by two rings
# The mean radius of the trunk between the roots, from its axis: a concave flare into the ground, broad up the
# trunk (OP004 was 0.22 to 0.25 m from 0.5 to 1.1 m) and meeting the kept wood (0.25 m round its axis at 1.33 m).
RADIUS_OP005 = [(-0.10, 0.330), (0.00, 0.320), (0.08, 0.296), (0.16, 0.278), (0.26, 0.264), (0.40, 0.252), (0.55, 0.246),
                (0.70, 0.242), (0.85, 0.242), (1.00, 0.246), (1.12, 0.250), (1.40, 0.250)]
# OP006: OP005's flare to 0.26 m, then a smaller trunk that runs on evenly to 1.14 m and widens from there into
# the kept wood (0.25 m round its axis at 1.32 m)
RADIUS_OP006 = [(-0.10, 0.330), (0.00, 0.320), (0.08, 0.296), (0.16, 0.278), (0.26, 0.264), (0.34, 0.245), (0.42, 0.230),
                (0.50, 0.222), (0.60, 0.218), (0.75, 0.218), (0.90, 0.221), (1.05, 0.224), (1.14, 0.228), (1.24, 0.234),
                (1.32, 0.250), (1.40, 0.250)]
RADIUS = RADIUS_OP005 if PRESET == "op005" else RADIUS_OP006
# The section's weight: a heavier side (first harmonic) that turns with height, a little ovality and a
# three-lobed unevenness, all fading out by 1.05 m so the trunk meets the kept ring round.
W1 = [(0.0, 0.050), (0.45, 0.036), (0.80, 0.014), (1.05, 0.0)]
W1_DIR = [(0.0, 205.0), (0.45, 170.0), (1.05, 140.0)]
W2 = [(0.0, 0.030), (0.60, 0.020), (1.05, 0.0)]
W2_DIR = 105.0
W3 = [(0.0, 0.014), (0.60, 0.010), (1.05, 0.0)]
W3_DIR = 40.0


# The axis the field's trunk is drawn round. OP005: OP002's axis. OP006: the same but at 1.14 m, where it is moved
# from (-0.022, 0.008) to (-0.008, 0.003), 0.014 m nearer the pivot, so the trunk can widen towards the kept ring
# without passing 0.257 m from the pivot at 1.14 to 1.24 m. The bark keeps OP002's axis (trunk_uv).
FIELD_AXIS_X = AXIS_X if PRESET == "op005" else [(z, -0.008 if z == 1.14 else x) for z, x in AXIS_X]
FIELD_AXIS_Y = AXIS_Y if PRESET == "op005" else [(z, 0.003 if z == 1.14 else y) for z, y in AXIS_Y]


def trunk_field(x, y, z):
    dx, dy = x - spline(FIELD_AXIS_X, z), y - spline(FIELD_AXIS_Y, z)
    r = np.hypot(dx, dy)
    th = np.arctan2(dy, dx)
    shape = (1 + spline(W1, z) * np.cos(th - np.radians(spline(W1_DIR, z))) + spline(W2, z) * np.cos(2 * (th - math.radians(W2_DIR)))
             + spline(W3, z) * np.cos(3 * (th - math.radians(W3_DIR))))
    return (r - spline(RADIUS, z) * shape) * 0.96


# Roots: (name, direction in plan where it leaves the trunk in degrees (0 = +X, 90 = +Y the back, 270 = -Y the
# front), turn in plan by the toe, height of the ridge's top where it starts, reach of the toe from the pivot's
# axis, radius at the trunk, radius at the toe, height over width, smooth union width).
# Spacing round the trunk: 57, 55, 54, 56, 70 and 68 degrees; reach 0.52 to 0.80 m.
ROOTS_OP005 = [
    ("root_left", 186.0, 16.0, 0.98, 0.800, 0.200, 0.050, 0.70, 0.066),
    ("root_front_left", 243.0, -15.0, 0.64, 0.650, 0.170, 0.044, 0.76, 0.058),
    ("root_front_right", 298.0, 11.0, 0.80, 0.700, 0.185, 0.047, 0.72, 0.062),
    ("root_right", 352.0, -19.0, 0.58, 0.740, 0.172, 0.045, 0.74, 0.060),
    ("root_back_right", 48.0, 9.0, 0.38, 0.520, 0.130, 0.040, 0.82, 0.052),
    ("root_back", 118.0, 17.0, 0.72, 0.740, 0.180, 0.046, 0.72, 0.062),
]
# OP006: the same roots, shorter, so that at the ground they stay inside OP004's extent; still unequal
# (reach 0.520 to 0.686 m; the back right root keeps OP005's 0.520 m)
ROOTS_OP006 = [
    ("root_left", 186.0, 16.0, 0.98, 0.552, 0.190, 0.048, 0.70, 0.066),
    ("root_front_left", 243.0, -15.0, 0.64, 0.665, 0.165, 0.044, 0.76, 0.058),
    ("root_front_right", 298.0, 11.0, 0.80, 0.640, 0.180, 0.046, 0.72, 0.062),
    ("root_right", 352.0, -19.0, 0.58, 0.617, 0.168, 0.045, 0.74, 0.060),
    ("root_back_right", 48.0, 9.0, 0.38, 0.520, 0.130, 0.040, 0.82, 0.052),
    ("root_back", 118.0, 17.0, 0.72, 0.686, 0.175, 0.045, 0.72, 0.062),
]
# OP006: from the trunk to the knee a root's centre line follows one flare: its outer side lies FLARE(z / GROW) from
# the pivot's axis at the height z of its centre, 0.236 m up the trunk (so a ridge stays a low lobe where the figure
# stands, 0.42 to 0.66 m) and opening out below about 0.44 m times GROW. GROW differs by root, so the six flares
# start at different heights. OP005's roots went out from the trunk at an even rate instead, which put their
# ridges 0.29 m from the pivot at 0.42 to 0.66 m.
FLARE = [(-0.10, 0.62), (0.02, 0.52), (0.06, 0.46), (0.10, 0.415), (0.15, 0.37), (0.21, 0.325), (0.27, 0.29), (0.33, 0.263),
         (0.39, 0.245), (0.44, 0.236), (2.2, 0.236)]
GROW = {"root_left": 1.00, "root_front_left": 0.92, "root_front_right": 0.97, "root_right": 0.88, "root_back_right": 0.80,
        "root_back": 0.95}
# OP006: beyond the knee a root's top is held under this height at its distance from the pivot's axis (smoothly),
# so the toes stay low where a boot can reach them: under 0.065 m beyond 0.50 m
TOE_TOP = [(0.0, 3.0), (0.34, 0.30), (0.42, 0.085), (0.47, 0.054), (0.56, 0.036), (0.70, 0.012), (0.80, 0.0)]
ROOTS = ROOTS_OP005 if PRESET == "op005" else ROOTS_OP006
ROOT_N = 30          # segments along each root
KNEE = env("KNEE", 1.7)            # how fast a root falls down the trunk from its ridge to the knee
KNEE_RHO = env("KNEE_RHO", 0.40)   # the knee lies this far from the pivot's axis
BED = env("BED", 1.6)              # beyond the knee a root's top is at most this many half heights over the ground
TOE_SINK = env("TOE_SINK", 0.050)  # the toe's top ends this far under the ground, so a root runs into the soil
RIDGE = env("RIDGE", 0.030)        # where it starts, a root stands this far out of the trunk's mean radius


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1 - h) + a * h - k * h * (1 - h)


def root_path(name, az0, turn, h0, reach, r0, r1, sq):
    """the centre line and radius of one root, from inside the trunk to the toe; the top of the tube falls from h0
    down the trunk to a knee at KNEE_RHO, then runs along the ground no higher than BED half heights and sinks
    under it at the toe"""
    pts, rad, tops = [], [], []
    rho0 = max(0.02, float(spline(RADIUS, h0)) + RIDGE - r0)
    sk = (KNEE_RHO - rho0) / (reach - r1 - rho0)
    t_k = BED * (r1 + (r0 - r1) * (1 - sk)) * sq
    for k in range(ROOT_N + 1):
        s = k / ROOT_N
        r = r1 + (r0 - r1) * (1 - s)
        rho = rho0 + (reach - r1 - rho0) * s
        az = math.radians(az0 + turn * s ** 1.6)
        if s < sk:      # down the trunk: from the ridge's top at h0 to the knee
            top = t_k + (h0 - t_k) * (1 - s / sk) ** KNEE
            if PRESET == "op006":           # out from the trunk along the flare
                rho = float(spline(FLARE, (top - r * sq) / GROW[name])) - r
                rho_k = rho
        else:           # along the ground, never higher than its bed allows, and into the soil at the toe
            u = (s - sk) / (1 - sk)
            top = min(t_k * (1 - u ** 1.6), BED * r * sq) - TOE_SINK * u ** 3
            if PRESET == "op006":           # on from where the flare left it to the toe
                rho = rho_k + (reach - r1 - rho_k) * u
        if PRESET == "op006":
            top = float(smin(top, float(spline(TOE_TOP, rho)), 0.01))
        pts.append((rho * math.cos(az), rho * math.sin(az), top - r * sq))
        rad.append(r)
        tops.append(top)
    return np.array(pts), np.array(rad), np.array(tops), rho0, sk


PATHS = []
for nm, az, tu, h0, rc, r0, r1, sq, kk in ROOTS:
    pts, rad, tops, rho0, sk = root_path(nm, az, tu, h0, rc, r0, r1, sq)
    PATHS.append((nm, pts, rad, sq, kk, rho0, sk, tops))


def root_field(P, pts, rad, sq):
    """distance-like field of a tapered tube along pts, its height squeezed to sq of its width"""
    best = np.full(len(P), 1e3)
    for a, b, ra, rb in zip(pts[:-1], pts[1:], rad[:-1], rad[1:]):
        ab = b - a
        t = np.clip(((P - a) @ ab) / (ab @ ab), 0.0, 1.0)
        c = a + t[:, None] * ab
        d = P - c
        d[:, 2] /= sq
        best = np.minimum(best, np.linalg.norm(d, axis=1) - (ra + t * (rb - ra)))
    return best * sq ** 0.5


# The clearance envelope: the largest radius from the pivot's axis the wood may reach at each height.
LIM_OP005 = [(-0.10, 2.0), (0.06, 1.0), (0.12, 0.420), (0.18, 0.360), (0.24, 0.320), (0.30, 0.300), (0.38, 0.290),
             (0.78, 0.290), (0.90, 0.284), (2.20, 0.284)]
# OP006: a safety net, not a shape. The trunk and roots above are drawn inside Codex's limits at ed69bed (0.264 m
# at 0.42 to 0.66 m, 0.257 m at 1.14 to 1.24 m) by 4 mm or more, so this limit (0.424 m for the legs up to 0.40 m,
# then 0.263 m, then 0.257 m) holds no part of the delivered surface; check_op006.py reports where it would.
LIM_OP006 = [(-0.10, 2.0), (0.06, 1.0), (0.12, 0.424), (0.18, 0.424), (0.40, 0.424), (0.42, 0.263), (0.68, 0.263),
             (0.80, 0.282), (1.04, 0.282), (1.12, 0.257), (1.24, 0.257), (1.34, 0.286), (2.20, 0.286)]
LIM = LIM_OP005 if PRESET == "op005" else LIM_OP006
LIM_K = 0.012


def field(P):
    d = trunk_field(P[:, 0], P[:, 1], P[:, 2])
    for nm, pts, rad, sq, kk, *_ in PATHS:
        lo, hi = pts.min(0) - rad.max() - 0.12, pts.max(0) + rad.max() + 0.12
        m = np.all((P >= lo) & (P <= hi), axis=1)
        if m.any():
            d[m] = smin(d[m], root_field(P[m], pts, rad, sq), kk)
    lim = np.hypot(P[:, 0], P[:, 1]) - spline(LIM, P[:, 2])
    return -smin(-d, -lim, LIM_K)


# ---------------------------------------------------------------- surface nets
CELL = env("CELL", 0.012)
HALF = 0.86
xs = np.arange(-HALF, HALF + 1e-9, CELL)
zs = np.arange(-0.08, Z_TOP + 0.06, CELL)
GX, GY, GZ = np.meshgrid(xs, xs, zs, indexing="ij")
F = field(np.stack([GX.ravel(), GY.ravel(), GZ.ravel()], 1)).reshape(GX.shape)
if (F[0, :, :] < 0).any() or (F[-1, :, :] < 0).any() or (F[:, 0, :] < 0).any() or (F[:, -1, :] < 0).any():
    raise SystemExit("the wood reaches the edge of the field's grid")
inside = F < 0
nx, ny, nz = F.shape
corner = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 1), (1, 0, 1), (0, 1, 1), (1, 1, 1)]
c_in = np.stack([inside[i:nx - 1 + i, j:ny - 1 + j, k:nz - 1 + k] for i, j, k in corner], -1)
active = c_in.any(-1) & ~c_in.all(-1)
cells = np.argwhere(active)
vid = -np.ones(active.shape, dtype=np.int64)
vid[tuple(cells.T)] = np.arange(len(cells))
EDGES = [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]
acc = np.zeros((len(cells), 3))
cnt = np.zeros(len(cells))
ci, cj, ck = cells.T
for a, b in EDGES:
    oa, ob = np.array(corner[a]), np.array(corner[b])
    fa = F[ci + oa[0], cj + oa[1], ck + oa[2]]
    fb = F[ci + ob[0], cj + ob[1], ck + ob[2]]
    m = (fa < 0) != (fb < 0)
    t = fa[m] / (fa[m] - fb[m])
    pa = np.stack([xs[ci[m] + oa[0]], xs[cj[m] + oa[1]], zs[ck[m] + oa[2]]], 1)
    pb = np.stack([xs[ci[m] + ob[0]], xs[cj[m] + ob[1]], zs[ck[m] + ob[2]]], 1)
    acc[m] += pa + t[:, None] * (pb - pa)
    cnt[m] += 1
V = acc / cnt[:, None]
for _ in range(3):        # pull every corner onto the field's zero surface
    e = 1e-3
    g = np.stack([(field(V + np.array(o) * e) - field(V - np.array(o) * e)) / (2 * e)
                  for o in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], 1)
    V = V - (field(V) / np.maximum((g * g).sum(1), 1e-9))[:, None] * g
quads = []
for axis in range(3):
    a_in = inside[tuple(slice(0, -1) if q == axis else slice(None) for q in range(3))]
    b_in = inside[tuple(slice(1, None) if q == axis else slice(None) for q in range(3))]
    flip = a_in & ~b_in        # inside to outside along +axis: the face looks along +axis
    sign = flip | (~a_in & b_in)
    idx = np.argwhere(sign)
    u, w = [(1, 2), (2, 0), (0, 1)][axis]
    ok = (idx[:, u] >= 1) & (idx[:, w] >= 1) & (idx[:, u] < active.shape[u]) & (idx[:, w] < active.shape[w])
    idx = idx[ok]
    out_ = flip[tuple(idx.T)]
    ring = []
    for du, dw in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
        c = idx.copy()
        c[:, u] += du
        c[:, w] += dw
        ring.append(c)
    valid = np.ones(len(idx), dtype=bool)
    ids = []
    for c in ring:
        inb = np.all((c >= 0) & (c < np.array(active.shape)), axis=1)
        valid &= inb
        cc = np.clip(c, 0, np.array(active.shape) - 1)
        ids.append(vid[tuple(cc.T)])
    ids = np.stack(ids, 1)
    valid &= (ids >= 0).all(1)
    ids, out_ = ids[valid], out_[valid]
    ids[~out_] = ids[~out_][:, ::-1]
    quads.append(ids)
quads = np.vstack(quads)

low = bpy.data.meshes.new("lower_tmp")
low.from_pydata(V.tolist(), [], quads.tolist())
low.validate()
lower = bpy.data.objects.new("lower_tmp", low)
scene.collection.objects.link(lower)
nets = {"cells": int(len(cells)), "quads": int(len(quads))}

# ---------------------------------------------------------------- reduce, cut, join
LOWER_TRIS = env("LOWER_TRIS", 6400)
bm2 = bmesh.new()
bm2.from_mesh(low)
bmesh.ops.triangulate(bm2, faces=bm2.faces[:])
bm2.to_mesh(low)
bm2.free()
dm = lower.modifiers.new("collapse", "DECIMATE")
dm.decimate_type = "COLLAPSE"
dm.ratio = min(1.0, LOWER_TRIS / max(1, len(low.polygons)) * 1.03)
dm.use_collapse_triangulate = True
bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.objects.active = lower
lower.select_set(True)
bpy.ops.object.modifier_apply(modifier=dm.name)
bm2 = bmesh.new()
bm2.from_mesh(low)
bmesh.ops.bisect_plane(bm2, geom=bm2.verts[:] + bm2.edges[:] + bm2.faces[:], plane_co=(0, 0, -0.02), plane_no=(0, 0, 1),
                       clear_inner=True)
bmesh.ops.bisect_plane(bm2, geom=bm2.verts[:] + bm2.edges[:] + bm2.faces[:], plane_co=(0, 0, Z_TOP), plane_no=(0, 0, 1),
                       clear_outer=True)
bmesh.ops.triangulate(bm2, faces=[f for f in bm2.faces if len(f.verts) > 3])
bmesh.ops.dissolve_degenerate(bm2, dist=5e-4, edges=bm2.edges[:])   # slivers the cuts leave, under 0.5 mm
bmesh.ops.triangulate(bm2, faces=[f for f in bm2.faces if len(f.verts) > 3])
bm2.to_mesh(low)
bm2.free()

# into the kept wood's mesh
vmap = [bm.verts.new(v.co) for v in low.vertices]
new_faces = set()
for p in low.polygons:
    try:
        f = bm.faces.new([vmap[i] for i in p.vertices])
    except ValueError:
        continue
    new_faces.add(f)
bpy.data.objects.remove(lower)
bpy.data.meshes.remove(low)
# a face the decimation left doubled cannot be added twice; the small hole it leaves is closed again here
holes = [e for e in bm.edges if e.is_boundary and min(v.co.z for v in e.verts) > -0.019
         and max(v.co.z for v in e.verts) < Z_TOP - 1e-4]
filled = bmesh.ops.holes_fill(bm, edges=holes, sides=8)["faces"]
for f in filled:
    for e in f.edges:
        g = [q for q in e.link_faces if q is not f]
        if g:
            vs, ws = list(f.verts), list(g[0].verts)
            same = ((vs.index(e.verts[1]) - vs.index(e.verts[0])) % len(vs) == 1) == \
                   ((ws.index(e.verts[1]) - ws.index(e.verts[0])) % len(ws) == 1)
            if same:
                f.normal_flip()
            break
filled = bmesh.ops.triangulate(bm, faces=filled)["faces"] if filled else []
new_faces |= set(filled)
holes_closed = len(holes)
bm.verts.ensure_lookup_table()
# the open loop the cut at Z_TOP leaves (a corner of it may sit a hair off the plane, so it is found by its edges)
new_set = set(vmap)
top_set = {v for e in bm.edges if e.is_boundary and all(w in new_set for w in e.verts)
           and min(w.co.z for w in e.verts) > Z_TOP - 0.01 for v in e.verts}
top_off = max(abs(v.co.z - Z_TOP) for v in top_set)
ax0, ay0 = float(spline(AXIS_X, Z_TOP)), float(spline(AXIS_Y, Z_TOP))


def walk(loop_set):
    """the cut's boundary loop in its own order (the loop may turn back a little in angle, so it is followed
    along its edges, not sorted), running anticlockwise from its corner of least angle"""
    a_ = lambda v: math.atan2(v.co.y - ay0, v.co.x - ax0)
    start = min(loop_set, key=a_)
    nb = [e.other_vert(start) for e in start.link_edges if e.is_boundary and e.other_vert(start) in loop_set]
    if len(nb) != 2:
        deg = [sum(1 for e in v.link_edges if e.is_boundary and e.other_vert(v) in loop_set) for v in loop_set]
        raise SystemExit("the cut at %.2f m is not a simple loop (start has %d; degrees %s)"
                         % (Z_TOP, len(nb), {d: deg.count(d) for d in set(deg)}))
    step = lambda v: math.atan2(math.sin(a_(v) - a_(start)), math.cos(a_(v) - a_(start)))
    cur, prev, order = max(nb, key=step), start, [start]       # the neighbour a short step anticlockwise
    while cur is not start:
        order.append(cur)
        nxt = [e.other_vert(cur) for e in cur.link_edges if e.is_boundary and e.other_vert(cur) in loop_set
               and e.other_vert(cur) is not prev]
        if len(nxt) != 1:
            raise SystemExit("the cut at %.2f m is not a simple loop (%d ways on at %s after %d corners)"
                             % (Z_TOP, len(nxt), tuple(round(c, 4) for c in cur.co), len(order)))
        prev, cur = cur, nxt[0]
    if len(order) != len(loop_set):
        raise SystemExit("the cut at %.2f m has %d corners outside its main loop" % (Z_TOP, len(loop_set) - len(order)))
    return order


top_loop = walk(top_set)


def surface_point(theta, z):
    """the new surface's point at height z in direction theta from the trunk's axis (bisection on the field)"""
    ax, ay = float(spline(AXIS_X, z)), float(spline(AXIS_Y, z))
    lo_, hi_ = 0.05, 0.7
    for _ in range(40):
        mid = 0.5 * (lo_ + hi_)
        p = np.array([[ax + mid * math.cos(theta), ay + mid * math.sin(theta), z]])
        if field(p)[0] < 0:
            lo_ = mid
        else:
            hi_ = mid
    return Vector((ax + lo_ * math.cos(theta), ay + lo_ * math.sin(theta), z))


# two rings between the cut at Z_TOP and the kept ring; each corner moves from the new surface towards its kept
# corner along a smoothstep, so the wood runs on without a step
rings = []
for frac in (1 / 3, 2 / 3):
    row = []
    for v in ring_v:
        zz = Z_TOP + (v.co.z - Z_TOP) * frac
        th = math.atan2(v.co.y - ay0, v.co.x - ax0)
        p_new = surface_point(th, zz)
        w = frac * frac * (3 - 2 * frac)
        p = p_new.lerp(Vector((v.co.x, v.co.y, zz)), w)
        row.append(bm.verts.new(p))
    rings.append(row)
stitch = set()
cols = [rings[0], rings[1], ring_v]
for lo_r, hi_r in zip(cols[:-1], cols[1:]):
    for j in range(NR):
        k = (j + 1) % NR
        stitch.add(bm.faces.new((lo_r[j], lo_r[k], hi_r[k], hi_r[j])))


# zipper: the cut's loop at Z_TOP to the first ring, by angle round the axis
def ang(v):
    return math.atan2(v.co.y - ay0, v.co.x - ax0)


A, Bv = top_loop, rings[0]
b0 = min(range(len(Bv)), key=lambda i: ang(Bv[i]))
Bv = Bv[b0:] + Bv[:b0]


def unwrap(vs):
    """angles along a loop, each step taken the short way round, so a loop that turns back a little keeps its order"""
    out = [ang(vs[0])]
    for p_, q_ in zip(vs[:-1], vs[1:]):
        d_ = ang(q_) - ang(p_)
        out.append(out[-1] + math.atan2(math.sin(d_), math.cos(d_)))
    return out


ua, ub = unwrap(A), unwrap(Bv)
base = min(ua[0], ub[0])
ua = [a - base for a in ua] + [ua[0] - base + 2 * math.pi]
ub = [b - base for b in ub] + [ub[0] - base + 2 * math.pi]
A2, B2 = A + [A[0]], Bv + [Bv[0]]
i = j = 0
while i < len(A) or j < len(Bv):
    if j >= len(Bv) or (i < len(A) and ua[i + 1] <= ub[j + 1]):
        stitch.add(bm.faces.new((A2[i], A2[i + 1], B2[j])))
        i += 1
    else:
        stitch.add(bm.faces.new((A2[i], B2[j + 1], B2[j])))
        j += 1

# ---------------------------------------------------------------- bark coordinates
# Below BLEND_LO every corner takes the trunk's convention; from BLEND_LO to BLEND_HI a kept corner moves from it
# to its own OP004 coordinates; above BLEND_HI the kept UVs stay as they are. A corner moves by
# w * (trunk u - own u - k), k the whole number of tiles that brings the two nearest (the image repeats every tile),
# so at w = 0 it keeps its own coordinates exactly. Where the two conventions disagree by more than a quarter tile
# (on the sides of a limb, where the trunk's azimuth no longer follows the wood) the weight falls to 0 before the
# whole-tile choice can flip, so no new seam opens there; where the wood passes close to the axis (the top of the
# fork's saddle) the azimuth means little, so the own coordinates are kept there too.
BLEND_LO, BLEND_HI = env("BLEND_LO", 1.40), env("BLEND_HI", 1.80)


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def weight(p, r, d):
    return ((1.0 - smoothstep((p[2] - BLEND_LO) / (BLEND_HI - BLEND_LO))) * smoothstep((r - 0.05) / 0.07)
            * smoothstep((0.40 - abs(d)) / 0.15))


blended = 0
held_back = 0
for f in bm.faces:
    new = f in new_faces or f in stitch
    if not new and min(v.co.z for v in f.verts) >= BLEND_HI:
        continue
    tu = [trunk_uv(lp.vert.co) for lp in f.loops]
    mx = max(x[0] for x in tu)
    for x in tu:
        if mx - x[0] > 0.5 * U_REPS:
            x[0] += U_REPS
    if new:
        out = [(x[0], x[1]) for x in tu]
    else:
        own = [tuple(lp[uvl].uv) for lp in f.loops]
        ds = [x[0] - o[0] - round(x[0] - o[0]) for x, o in zip(tu, own)]
        ws = [weight(lp.vert.co, x[2], d_) for lp, x, d_ in zip(f.loops, tu, ds)]
        if max(ws) <= 0.0:
            if min(v.co.z for v in f.verts) < BLEND_HI and any(abs(d_) > 0.25 for d_ in ds):
                held_back += 1
            continue
        out = [(o[0] + w * d_, o[1] + w * (x[1] - o[1])) for w, x, o, d_ in zip(ws, tu, own, ds)]
        blended += 1
    for lp, x in zip(f.loops, out):
        lp[uvl].uv = x
    if new:
        f.smooth = True
        f.material_index = 0

# outward faces: a new face's normal must point along the field's gradient
bm.normal_update()
fl = [f for f in new_faces if f.is_valid]
cen = np.array([f.calc_center_median()[:] for f in fl])
nrm = np.array([f.normal[:] for f in fl])
grad = np.stack([(field(cen + np.array(o) * 1e-3) - field(cen - np.array(o) * 1e-3)) / 2e-3
                 for o in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], 1)
bad = int(((nrm * grad).sum(1) <= 0).sum())
open_edges = [e for e in bm.edges if e.is_boundary]
open_z = [max(v.co.z for v in e.verts) for e in open_edges]
bm.to_mesh(trunk.data)
bm.free()
trunk.data.update()
new_tris = sum(len(q.vertices) - 2 for q in trunk.data.polygons) - kept_tris

# ---------------------------------------------------------------- the bark image
BW, BH = 256, 1024
BARK = {"ridge": "B58552", "base": "9A6B3C", "groove": "6E4A2A", "earth": "6A5830"}
FOOT_E, FOOT_M = env("FOOT_E", 0.40), env("FOOT_M", 0.06)     # OP004: 0.45 over the lowest 0.16 m
LOW_W, LOW_P, LOW_TOP = env("LOW_W", 0.035), 0.11, 0.50       # extra wander of the grain over the lowest 0.5 m


def hexc(h):
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


bark_rgb = {k: hexc(v) for k, v in BARK.items()}


def bark_fn(x, y, foot_e, foot_m, low_w):
    """OP002's bark function; foot_e, foot_m and low_w change the lowest half metre of wood only"""
    u, vm = x / BW, (y + 0.5) / BH * V_TILE          # vm: metres of wood from the foot
    w = 0.05 * math.sin(2 * math.pi * vm / 0.9) + 0.03 * math.sin(2 * math.pi * vm / 0.37 + 1.3)
    if low_w:
        w += low_w * math.sin(2 * math.pi * vm / LOW_P + 0.4) * max(0.0, 1 - vm / LOW_TOP) ** 2
    g = 0.50 * math.sin(2 * math.pi * 4 * (u + w)) + 0.30 * math.sin(2 * math.pi * 9 * (u + 0.6 * w) + 0.8) \
        + 0.20 * math.sin(2 * math.pi * (15 * u + 0.3 * math.sin(2 * math.pi * vm / 0.23)))
    g *= 1.0 - 0.60 * max(math.exp(-((vm - f) / 0.14) ** 2) for f in FORKS_M)     # the grain calms where the wood forks
    a, b = (bark_rgb["ridge"], 0.45 * g ** 1.2) if g >= 0 else (bark_rgb["groove"], 0.55 * (-g) ** 1.2)
    c = [bark_rgb["base"][i] * (1 - b) + a[i] * b for i in range(3)]
    k = 1.0 + 0.05 * min(1.0, max(0.0, (vm - 2.3) / 1.2))        # boughs a little lighter towards their ends
    for f in FORKS_M:
        k -= 0.10 * math.exp(-((vm - f) / 0.11) ** 2)
    e = foot_e * max(0.0, 1 - vm / foot_m)
    c = [c[i] * k * (1 - e) + bark_rgb["earth"][i] * e for i in range(3)]
    return tuple(min(1.0, q) for q in c)


def to_bytes(fn):
    px = np.zeros((BH, BW, 3))
    for y in range(BH):
        for x in range(BW):
            px[y, x] = fn(x, y)
    return px


def byte(px):
    """the byte Blender stores for a float written to a byte image (rounded half up, in single precision)"""
    f = px.astype(np.float32)
    return np.clip(np.floor(f * np.float32(255.0) + np.float32(0.5)), 0, 255).astype(int)


old_img = images["oak_%s_bark" % LOW_].image
if tuple(old_img.size) != (BW, BH):
    raise SystemExit("OP004's bark image is %s, not %dx%d" % (tuple(old_img.size), BW, BH))
old_px = np.empty(BW * BH * 4, dtype=np.float32)
old_img.pixels.foreach_get(old_px)
old_b = np.round(old_px.reshape(BH, BW, 4)[:, :, :3] * 255).astype(int)
zero = byte(to_bytes(lambda x, y: bark_fn(x, y, 0.45, 0.16, 0.0)))
zero_diff = int(np.abs(zero - old_b).max())
zero_count = int((np.abs(zero - old_b).max(2) > 0).sum())
new_px = to_bytes(lambda x, y: bark_fn(x, y, FOOT_E, FOOT_M, LOW_W))
new_b = byte(new_px)
changed_rows = np.nonzero(np.abs(new_b - old_b).max(axis=(1, 2)) > 0)[0]
img = bpy.data.images.new("oak_%s_bark_new" % LOW_, BW, BH, alpha=False)
flat = np.concatenate([new_px, np.ones((BH, BW, 1))], axis=2).astype(np.float32).ravel()
img.pixels.foreach_set(flat)
img.update()
img.pack()
images["oak_%s_bark" % LOW_].image = img
img.colorspace_settings.name = old_img.colorspace_settings.name
img.alpha_mode = old_img.alpha_mode
img.use_half_precision = old_img.use_half_precision
bpy.data.images.remove(old_img)
img.name = "oak_%s_bark" % LOW_
bark_mean = new_px[::8, ::8].reshape(-1, 3).mean(0)
hex8 = lambda c: "%02X%02X%02X" % tuple(int(round(max(0.0, min(1.0, v)) * 255)) for v in c)

root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
for o in (trunk, foliage):
    o.parent = root

# ---------------------------------------------------------------- measurements of the new wood
co = np.array([v.co[:] for v in trunk.data.vertices])
rho = np.hypot(co[:, 0], co[:, 1])
by_h = []
for z0 in np.arange(-0.02, 1.40, 0.10):
    m = (co[:, 2] >= z0) & (co[:, 2] < z0 + 0.10)
    if m.any():
        by_h.append({"z_m": [round(float(z0), 2), round(float(z0) + 0.10, 2)], "rho_max_m": round(float(rho[m].max()), 4),
                     "rho_min_m": round(float(rho[m].min()), 4)})

# ---------------------------------------------------------------- save
bpy.context.preferences.filepaths.save_version = 0      # no .blend1 beside the file
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, STEM + ".blend"), compress=True)

with open(OP004_BLEND, "rb") as fh:
    blend_sha = hashlib.sha256(fh.read()).hexdigest()
tri = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons)
info = {"version": VER, "preset": PRESET, "from": {"file": os.path.basename(OP004_BLEND), "sha256": blend_sha,
                                 "objects": ["ENV003_Oak_OP004_Trunk", "ENV003_Oak_OP004_Foliage"]},
        "kept_wood": {"lowest_corner_at_least_m": ZF, "faces": kept_faces, "triangles": kept_tris,
                      "op004_wood_triangles": old_tris, "ring_corners": NR,
                      "ring_heights_m": [round(z, 3) for z in sorted(RING_Z)]},
        "new_wood": {"triangles": new_tris, "surface_nets": nets, "cell_m": CELL, "cut_m": [-0.02, Z_TOP],
                     "rings_to_kept_wood": 2, "faces_against_the_field": bad,
                     "hole_edges_closed": holes_closed},
        "open_edges": {"count": len(open_edges), "highest_m": round(max(open_z), 4) if open_z else None},
        "top_cut": {"corners": len(top_loop), "largest_offset_from_plane_m": round(top_off, 6)},
        "bark_uv": {"trunk_convention_below_m": BLEND_LO, "own_above_m": BLEND_HI, "kept_faces_blended": blended,
                    "kept_faces_below_own_above_held_by_disagreement": held_back,
                    "v_tile_m": V_TILE, "u_tiles_round": U_REPS},
        "bark_image": {"size": [BW, BH], "foot_earth": [FOOT_E, FOOT_M], "op004_foot_earth": [0.45, 0.16],
                       "low_wander": [LOW_W, LOW_P, LOW_TOP],
                       "zero_test_max_byte_difference_to_op004": zero_diff, "zero_test_pixels_different": zero_count,
                       "rows_changed": [int(changed_rows.min()), int(changed_rows.max())] if len(changed_rows) else None,
                       "rows_changed_m_of_wood": [round(float(changed_rows.min()) / BH * V_TILE, 3),
                                                  round(float(changed_rows.max() + 1) / BH * V_TILE, 3)] if len(changed_rows) else None,
                       "mean_hex_8px_grid": hex8(bark_mean)},
        "trunk_tris": tri(trunk), "foliage_tris": tri(foliage), "triangles": tri(trunk) + tri(foliage),
        "wood_radius_by_height": by_h,
        "params": {"radius": RADIUS, "weight_1": W1, "weight_1_dir_deg": W1_DIR, "weight_2": W2, "weight_2_dir_deg": W2_DIR,
                   "weight_3": W3, "weight_3_dir_deg": W3_DIR, "limit": LIM, "limit_blend_m": LIM_K,
                   "field_axis": {"x": FIELD_AXIS_X, "y": FIELD_AXIS_Y},
                   "flare": FLARE if PRESET == "op006" else None, "grow": GROW if PRESET == "op006" else None,
                   "toe_top": TOE_TOP if PRESET == "op006" else None,
                   "knee": KNEE, "knee_radius_m": KNEE_RHO, "bed": BED, "toe_sink": TOE_SINK, "ridge_m": RIDGE,
                   "root_segments": ROOT_N, "lower_tris_aim": LOWER_TRIS,
                   "roots": [{"name": r[0], "dir_deg": r[1], "turn_deg": r[2], "ridge_top_m": r[3], "reach_m": r[4],
                              "radius_m": [r[5], r[6]], "height_over_width": r[7], "union_m": r[8],
                              "start_from_axis_m": round(p[5], 3), "knee_at_s": round(p[6], 3),
                              "top_at_knee_m": round(float(np.interp(p[6], np.linspace(0, 1, ROOT_N + 1), p[7])), 3)}
                             for r, p in zip(ROOTS, PATHS)]}}
if zero_diff != 0:
    raise SystemExit("the bark function with OP004's values does not give OP004's image (max byte difference %d, %d pixels)"
                     % (zero_diff, zero_count))
print("BUILD_INFO", json.dumps({k: v for k, v in info.items() if k not in ("params", "wood_radius_by_height")}))
with open(os.path.join(OUT, STEM + "_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
