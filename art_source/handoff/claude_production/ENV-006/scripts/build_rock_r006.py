"""ENV-006 mossy camp boulder R006 builder (Fable). Moss only, after Codex's native review of R005 at 0ca6819: at
play size R005's moss covers 70.4 % of the visible boulder at 35.7 degrees with 12 degrees of yaw (93.3 % in the top 40 %
of its projected height) and 71.2 % at 39.8 degrees; the two stone areas read as holes in a heavy blanket, the band as a
thick twisted cord, and the reverse has two small eye-like holes. R001 to R005 are kept unchanged.

The stone is R005's: the same field, planes, seams, grounded stones, surface nets, decimation and stone paint recipe,
and R005's envelope fit (centre and per-axis scale) held as constants, so the stone mesh comes out as R005's whatever
the moss does. Only the moss and the shared atlas change.

What R006 does:
  Moss:  a carpet that follows the stone instead of R005's stacked clumps. Patches on the stone's surface (a
         tangential radius each, joined softly and warped so the outline is irregular) mark where moss grows; inside
         them the moss is a shell over the stone whose thickness rises over 6 cm from 2 mm at the edge to about 1.3 cm
         on the sides and 4 cm on the top of the dome (before the fit), with broad low cushions. So the edge tapers
         instead of standing as a lip or a rounded overhang, and the dome stays smooth. The carpet covers the top and comes down on the upper left; the
         right shoulder, the front-left shoulder and larger planes at the back stay bare. The diagonal is a narrower,
         irregular streak with a break and a short secondary patch. The grounded tufts at the left and back feet, the
         front-right foot cushion (lower) and the ground fragments stay as clumps, with gaps between them at the foot.
         Fewer seam patches (a quarter of the seam segments, R005 about 55 %).
  Paint: the stone recipe is R005's. The moss keeps R005's three colours; the short-range occlusion under the lip and
         the crease darkening are lighter, and the last few centimetres inside a patch's edge are lifted a little
         towards the mid tone, so a patch has no dark outline. No light direction, no cast shadow.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_rock_r006.py -- <out_dir> [seed]
    (-t 1: with more threads Blender's decimation can move a few vertices between runs, which changes the unwrap;
    single-threaded runs are byte-identical)
  blender -t 1 -b <out_dir>/rock_r006.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/rock_r006.glb
  ROCK_PREVIEW=1 ...: geometry only, writes rock_preview.glb (not a delivery). ROCK_DRAFT=1 ...: full path with a
  1024 px atlas and 12 AO samples for a quick paint look (not a delivery).

Blender Z-up metres, pivot at the footprint centre on the ground, front towards -Y = Godot +Z:
  ENV006_Rock_R006            identity root empty
    ENV006_Rock_R006_Stone    R005's stone boulder and its three small grounded stones     rock_stone
    ENV006_Rock_R006_Moss     moss: carpet, streak, seam patches, foot tufts, fragments    rock_moss
Deterministic: same seed gives the same GLB.
"""
import bpy, bmesh, math, sys, os, json
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
SEED = int(argv[1]) if len(argv) > 1 else 11
os.makedirs(OUT, exist_ok=True)
NAME = "ENV006_Rock_R006"
PREVIEW = bool(os.environ.get("ROCK_PREVIEW"))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"

GUIDE = (1.00, 0.85, 0.51)          # REVIEW envelope from 703ee18: Blender x (width), y (depth), z (height)
DRAFT = bool(os.environ.get("ROCK_DRAFT"))     # quick look only: small atlas, few AO samples (not a delivery)
H = 0.005                           # field grid step (m); R005's, so the stone mesh is R005's
TRI_STONE, TRI_MOSS = 11000, 13000  # decimation targets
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


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def ellipsoid(p, c, r):
    q = (p - np.asarray(c, np.float32)) / np.asarray(r, np.float32)
    k0 = np.linalg.norm(q, axis=1)
    k1 = np.linalg.norm(q / np.asarray(r, np.float32), axis=1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def superellipsoid(p, c, r, e=2.4):
    """Fuller shoulders than an ellipsoid (exponent e > 2); approximate distance, refined by the projection."""
    r = np.asarray(r, np.float32)
    q = np.abs((p - np.asarray(c, np.float32)) / r)
    k0 = (q ** e).sum(1) ** (1.0 / e)
    k1 = np.linalg.norm(q / r, axis=1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def unit(v):
    v = np.asarray(v, np.float32)
    return v / np.linalg.norm(v)


def capsule(p, a, b, r):
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
    pa, ba = p - a, b - a
    h = np.clip((pa @ ba) / (ba @ ba), 0, 1)
    return np.linalg.norm(pa - h[:, None] * ba, axis=1) - r


# ---------------------------------------------------------------- shape
rs = np.random.RandomState(SEED)
# One dominant dome (A) with a lower front-left lobe (B) and a fuller right shoulder (C). The lobes sit well inside
# the dome and join with wide blends, so the outline is one lopsided boulder, wider than tall, not three stones.
#   (centre, radii, exponent (> 2: fuller shoulders), lean towards +x about y in degrees)
MASSES = [
    ((0.03, 0.02, -0.26), (0.50, 0.42, 0.80), 2.8, -3.0),     # A the boulder
    ((-0.24, -0.11, -0.24), (0.31, 0.31, 0.60), 2.6, 6.0),    # B front-left lobe, lower
    ((0.25, 0.05, -0.26), (0.34, 0.37, 0.72), 2.6, -4.0),     # C right shoulder, fuller
]
JOIN_K = (0.075, 0.075)
AXIS = (0.03, 0.02)                 # plan position of the boulder's axis (side clumps are placed around it)
# soft weathered planes: (mass whose plan centre the ray starts from, outward normal, height of the face centre,
# inset depth, edge round). Each plane is placed by finding the masses' surface along the normal's horizontal
# direction at that height and moving it in by the depth. Two tiers: the upper planes lean back and look up (lit in
# the paint), the lower ones are near vertical and set in deeper, so where a lower plane meets the upper one above it
# the stone steps out in a rounded shoulder, as in the painting's left and right stones. A plane that looks up is
# kept above 0.2 m and below 0.62 upward, so it cuts a facet on the shoulder and never reaches the dome's top.
PLANES = [
    (1, (-0.50, -0.62, 0.60), 0.27, 0.030, 0.018),    # front-left lobe: upper face, looks up and left (lit)
    (1, (-0.76, -0.64, 0.08), 0.15, 0.040, 0.016),    # front-left lobe: middle face, near vertical, set in deeper
    (1, (-0.40, -0.92, -0.02), 0.06, 0.030, 0.016),   # front-left lobe: lower face
    (1, (-0.05, -1.00, 0.22), 0.16, 0.024, 0.018),    # front-left lobe: small front face beside the band
    (0, (0.22, -0.78, 0.58), 0.29, 0.036, 0.020),     # right of the band: upper facet, looks up (lit)
    (0, (0.36, -0.94, 0.00), 0.11, 0.044, 0.020),     # right of the band: broad lower face, set in deeper
    (2, (0.95, -0.28, 0.52), 0.25, 0.028, 0.018),     # right shoulder: upper facet under the cap edge (lit)
    (2, (0.92, -0.12, -0.04), 0.10, 0.036, 0.018),    # right side: lower face, set in deeper
    (0, (-0.55, 1.00, 0.22), 0.19, 0.028, 0.022),     # back-left face
    (2, (0.62, 1.00, 0.10), 0.13, 0.034, 0.020),      # back-right lower face
    (0, (0.15, 0.80, 0.55), 0.31, 0.026, 0.022),      # back: upper facet (lit)
    (1, (-0.88, 0.20, 0.45), 0.24, 0.028, 0.020),     # left: upper facet
    (1, (-0.95, 0.05, -0.02), 0.09, 0.036, 0.018),    # left: lower face, set in deeper
]
# narrow seams cut between the planes: polylines of (azimuth in degrees around AXIS (0 front, +90 right), height),
# put on the surface, and a groove of the given radius cut along them (dark in the paint, moss in parts of them)
SEAMS = [
    ([(-60, 0.215), (-48, 0.200), (-36, 0.205), (-27, 0.235)], 0.011),    # left lobe, between its two tiers
    ([(-71, 0.050), (-66, 0.110), (-61, 0.165), (-57, 0.205)], 0.010),   # left lobe, a crack down its middle face
    ([(4, 0.205), (13, 0.190), (22, 0.198), (31, 0.222)], 0.012),        # right of the band, between its two tiers
    ([(52, 0.040), (55, 0.100), (58, 0.160), (63, 0.215)], 0.010),       # right shoulder, a crack up from the foot
    ([(150, 0.050), (156, 0.120), (163, 0.180), (171, 0.225)], 0.011),   # back
    ([(-118, 0.060), (-124, 0.120), (-130, 0.170)], 0.010),              # back left
]
PEBBLES = [((-0.35, -0.45, 0.018), (0.066, 0.056, 0.052), (0.30, -0.20, 1.0), 0.045),
           ((-0.02, -0.49, 0.016), (0.058, 0.054, 0.048), (-0.20, -0.30, 1.0), 0.040),
           ((0.59, -0.15, 0.012), (0.048, 0.044, 0.040), (0.50, 0.10, 1.0), 0.034)]
MASSES = [(c, tuple(r_ * rs.uniform(0.98, 1.02) for r_ in r), e, lean) for c, r, e, lean in MASSES]


def lean_y(p, c, deg):
    """Shear the mass's upper part sideways (a lean without moving its footprint)."""
    q = p - np.asarray(c, np.float32)
    q[:, 0] -= math.tan(math.radians(deg)) * np.maximum(q[:, 2], 0)
    return q


def mass(p, c, r, e, lean):
    q = lean_y(p, c, lean)
    return superellipsoid(q, (0, 0, 0), r, e)


def masses(p):
    d = mass(p, *MASSES[0])
    d = smin(d, mass(p, *MASSES[1]), JOIN_K[0])
    return smin(d, mass(p, *MASSES[2]), JOIN_K[1])


def plane_point(i):
    """Where plane i sits: the masses' surface along the normal's horizontal direction at the face height, moved in."""
    mi, n, zc, depth, k = PLANES[i]
    n = unit(n)
    h = unit((n[0], n[1], 0.0))
    o = np.array([MASSES[mi][0][0], MASSES[mi][0][1], zc], np.float32)
    lo, hi = 0.0, 1.5
    for _ in range(40):
        t = 0.5 * (lo + hi)
        if masses((o + t * h)[None])[0] < 0:
            lo = t
        else:
            hi = t
    return o + lo * h - depth * n


PLANE_PTS = [plane_point(i) for i in range(len(PLANES))]


def pebbles(p):
    d = None
    for c, r, n, off in PEBBLES:
        e = ellipsoid(p, c, r)
        e = smax(e, (p - np.asarray(c, np.float32)) @ unit(n) - off, 0.012)
        d = e if d is None else np.minimum(d, e)
    return d


def plane_dist(p, i):
    """Signed distance to plane i (negative on the kept side) and its edge round."""
    n = unit(PLANES[i][1])
    return (p - PLANE_PTS[i]) @ n, PLANES[i][4]


def stone_body(p):
    p = p + 0.018 * np.stack([fbm(p, 2.5, 51, 2), fbm(p, 2.5, 53, 2), fbm(p, 2.5, 55, 2)], 1)   # no perfect dome
    d = masses(p)
    for i in range(len(PLANES)):
        pd, k = plane_dist(p, i)
        d = smax(d, pd, k)
    d = d + 0.007 * fbm(p, 3.0, 1, 2) + 0.0030 * fbm(p, 9.0, 2, 2) + 0.0010 * fbm(p, 24.0, 3, 2)
    return d


def hit(fn, o, d, far=0.95, n=476):
    """First point of fn's solid met when coming in from o + far * d towards o."""
    o, d = np.asarray(o, np.float32), np.asarray(d, np.float32)
    ts = np.linspace(far, 0.0, n).astype(np.float32)
    f = fn(o[None] + ts[:, None] * d[None])
    i = int(np.argmax(f < 0))
    if i == 0:
        return o + ts[0] * d
    t = ts[i - 1] + (ts[i] - ts[i - 1]) * f[i - 1] / (f[i - 1] - f[i])
    return o + t * d


def side_point(fn, az, z):
    r = math.radians(az)
    return hit(fn, (AXIS[0], AXIS[1], z), (math.sin(r), -math.cos(r), 0.0))


# each seam as a chain of surface points, densified to 1.5 cm steps so the groove follows the curved surface
SEAM_SEGS = []
for pts, w in SEAMS:
    chain = [side_point(stone_body, a, z) for a, z in pts]
    dense = []
    for a_, b_ in zip(chain[:-1], chain[1:]):
        n_ = max(1, int(np.linalg.norm(b_ - a_) / 0.015))
        for k_ in range(n_):
            u = k_ / n_
            q = a_ * (1 - u) + b_ * u
            # pull each inner point back onto the surface along the horizontal direction from the axis
            h = q[:2] - np.array(AXIS, np.float32)
            az_ = math.degrees(math.atan2(h[0], -h[1]))
            dense.append(side_point(stone_body, az_, float(q[2])))
    dense.append(chain[-1])
    SEAM_SEGS += [(dense[k_], dense[k_ + 1], w) for k_ in range(len(dense) - 1)]
SEAM_A = np.array([s[0] for s in SEAM_SEGS], np.float32)
SEAM_B = np.array([s[1] for s in SEAM_SEGS], np.float32)
SEAM_W = np.array([s[2] for s in SEAM_SEGS], np.float32)
print("SEAM_SEGMENTS", len(SEAM_SEGS))


def seam_dist(p):
    """Distance from p to the nearest seam centreline minus that seam's radius (negative inside a groove)."""
    d = np.full(len(p), 1.0, np.float32)
    for a, b, w in zip(SEAM_A, SEAM_B, SEAM_W):
        lo = np.minimum(a, b) - 0.03
        hi = np.maximum(a, b) + 0.03
        m = np.all((p > lo) & (p < hi), axis=1)
        if m.any():
            d[m] = np.minimum(d[m], capsule(p[m], a, b, w))
    return d


def stone_main(p):
    return smax(stone_body(p), -seam_dist(p), 0.005)


def stone(p):
    d = np.minimum(stone_main(p), pebbles(p))
    return np.maximum(d, -p[:, 2])           # floor


def grad(fn, p, e=0.003):
    g = np.empty_like(p)
    for a in range(3):
        o = np.zeros(3, np.float32)
        o[a] = e
        g[:, a] = (fn(p + o) - fn(p - o)) / (2 * e)
    return g


# ---------------------------------------------------------------- moss clumps
# Each clump is a flattened rounded mass seated in the stone: tangential radius rt, radius along the stone's normal rn,
# centre sunk below the surface by sink * rn (so it meets the stone at a soft angle, not as a ball).
#   ("top", x, y, rt, rn, sink)     placed on the upper surface above plan point (x, y)
#   ("side", az, z, rt, rn, sink)   placed on the side: azimuth in degrees around AXIS (0 front, +90 right, 180 back)
#                                   at height z
#   ("ground", x, y, rt, rn, 0)     a low mound on the ground at (x, y)
CLUMP_K = 0.030
CLUMPS = [
    # grounded tufts kept from R005 as clumps. The left and back feet are R005's and hold the envelope's left and back
    # edges; the front-right foot cushion is lower than R005's and has a gap on its right
    ("side", 24.0, 0.035, 0.074, 0.046, 0.30), ("side", 35.0, 0.050, 0.088, 0.050, 0.30),
    ("side", 46.0, 0.045, 0.076, 0.048, 0.30), ("side", 34.0, 0.112, 0.046, 0.032, 0.30),
    ("side", -80.0, 0.022, 0.080, 0.056, 0.30), ("side", -92.0, 0.040, 0.056, 0.044, 0.30),
    ("side", -70.0, 0.020, 0.048, 0.040, 0.30),
    ("side", -160.0, 0.020, 0.110, 0.054, 0.30), ("side", 124.0, 0.020, 0.105, 0.052, 0.30),
    # low cushions and fragments on the ground at the foot (R005's)
    ("ground", -0.24, -0.45, 0.062, 0.030, 0.0), ("ground", 0.49, -0.25, 0.060, 0.028, 0.0),
    ("ground", 0.10, -0.47, 0.040, 0.020, 0.0), ("ground", -0.45, -0.29, 0.042, 0.020, 0.0),
    ("ground", -0.52, 0.05, 0.038, 0.018, 0.0),
]
# the carpet: where moss grows, as patches on the stone's surface with a tangential radius rt
#   ("top", x, y, rt)   on the upper surface above plan point (x, y)
#   ("side", az, z, rt) on the side at azimuth az (0 front, +90 right, 180 back) and height z
PATCH_K = 0.045                     # soft join between patches
PATCH_RN = 0.14                     # reach along the stone's normal: through the whole shell
PATCHES = [
    # the top: one continuous carpet over the dome, a little more to the left as in the painting
    ("top", -0.05, 0.05, 0.235), ("top", 0.12, 0.08, 0.215), ("top", -0.20, 0.10, 0.195), ("top", 0.02, 0.24, 0.175),
    ("top", -0.15, -0.10, 0.165), ("top", 0.10, -0.10, 0.14), ("top", 0.25, 0.02, 0.125),
    # upper left: the carpet comes down to about two thirds of the height, over the left lobe's upper faces' tops
    ("side", -55.0, 0.385, 0.11), ("side", -75.0, 0.360, 0.14), ("side", -100.0, 0.330, 0.13),
    ("side", -125.0, 0.360, 0.12),
    # back: the edge stays high, with one tongue down, so the back faces show as larger stone planes
    ("side", -160.0, 0.420, 0.10), ("side", 150.0, 0.420, 0.10), ("side", 172.0, 0.350, 0.085),
    # right: the edge stays above the right shoulder, which is left bare
    ("side", 85.0, 0.450, 0.075),
    # the diagonal: a narrower streak from the cap's front edge down to the front-left foot, tapering, with a break
    ("side", 12.0, 0.370, 0.075), ("side", 6.0, 0.330, 0.060), ("side", 0.0, 0.295, 0.052),
    ("side", -6.0, 0.265, 0.045),
    ("side", -21.0, 0.160, 0.036), ("side", -25.0, 0.138, 0.046), ("side", -30.0, 0.108, 0.052),
    ("side", -35.0, 0.074, 0.058), ("side", -41.0, 0.040, 0.062),
    # a short secondary streak beside the lower streak
    ("side", 2.0, 0.175, 0.026), ("side", 5.0, 0.150, 0.028), ("side", 8.0, 0.125, 0.024),
]
# moss carried into the seams: short patches of different thickness along about a quarter of the seam segments, sunk
# into the groove
SEAM_MOSS = []
_rsm = np.random.RandomState(SEED + 7)
for a_, b_, w_ in SEAM_SEGS:
    if _rsm.uniform() < 0.25:
        u = _rsm.uniform(0.2, 0.8)
        SEAM_MOSS.append((a_ * (1 - u) + b_ * u, _rsm.uniform(0.018, 0.034), _rsm.uniform(0.008, 0.018)))


def first_hit(o, d, far=0.95, n=476):
    """First point of the stone met when coming in from o + far * d towards o."""
    return hit(stone_main, o, d, far, n)


CL = []
for mode, a, b, rt, rn, sink in CLUMPS:
    if mode == "ground":
        CL.append((np.array([a, b, 0.0], np.float32), np.array([0, 0, 1], np.float32), rt, rn))
        continue
    if mode == "top":
        pt = first_hit((a, b, 0.0), (0.0, 0.0, 1.0))
    else:
        r = math.radians(a)
        pt = first_hit((AXIS[0], AXIS[1], b), (math.sin(r), -math.cos(r), 0.0))
    n = grad(stone_main, pt[None].astype(np.float32))[0]
    n = n / max(float(np.linalg.norm(n)), 1e-6)
    CL.append(((pt - n * sink * rn).astype(np.float32), n.astype(np.float32), rt, rn))
for pt, rt, rn in SEAM_MOSS:
    n = grad(stone_body, pt[None].astype(np.float32))[0]
    n = n / max(float(np.linalg.norm(n)), 1e-6)
    CL.append(((pt - n * 0.45 * rn).astype(np.float32), n.astype(np.float32), rt, rn))
PL = []
for mode, a, b, rt in PATCHES:
    if mode == "top":
        pt = first_hit((a, b, 0.0), (0.0, 0.0, 1.0))
    else:
        r = math.radians(a)
        pt = first_hit((AXIS[0], AXIS[1], b), (math.sin(r), -math.cos(r), 0.0))
    n = grad(stone_main, pt[None].astype(np.float32))[0]
    n = n / max(float(np.linalg.norm(n)), 1e-6)
    PL.append((pt.astype(np.float32), n.astype(np.float32), rt))
print("CLUMPS", len(CL), "SEAM_MOSS", len(SEAM_MOSS), "PATCHES", len(PL))


def clumps(p):
    # warp the lookup so outlines and tops are irregular, not circles
    p = p + (0.014 * np.stack([fbm(p, 6.0, 81, 2), fbm(p, 6.0, 83, 2), fbm(p, 6.0, 85, 2)], 1)
             + 0.006 * np.stack([vnoise(p, 15.0, 87), vnoise(p, 15.0, 88), vnoise(p, 15.0, 89)], 1)
             + 0.003 * np.stack([vnoise(p, 34.0, 77), vnoise(p, 34.0, 78), vnoise(p, 34.0, 79)], 1)).astype(np.float32)
    d = None
    for c, n, rt, rn in CL:
        q = p - c
        qn = q @ n
        qt2 = np.maximum((q * q).sum(1) - qn * qn, 0)
        k0 = np.sqrt(qt2 / rt ** 2 + qn * qn / rn ** 2)
        k1 = np.sqrt(qt2 / rt ** 4 + qn * qn / rn ** 4)
        e = k0 * (k0 - 1) / np.maximum(k1, 1e-6)
        d = e if d is None else smin(d, e, CLUMP_K)
    return d


def cushion(p, freq, seed):
    """0 along creases, rising to rounded tops between them (cushion moss)."""
    v = vnoise(p, freq, seed)
    return np.sqrt(v * v + 0.004)


def coverage(p):
    """Where the carpet grows: negative inside a patch (about metres along the surface), positive outside."""
    p = p + (0.024 * np.stack([fbm(p, 5.0, 61, 2), fbm(p, 5.0, 63, 2), fbm(p, 5.0, 65, 2)], 1)
             + 0.010 * np.stack([vnoise(p, 14.0, 67), vnoise(p, 14.0, 68), vnoise(p, 14.0, 69)], 1)
             + 0.004 * np.stack([vnoise(p, 32.0, 71), vnoise(p, 32.0, 72), vnoise(p, 32.0, 73)], 1)).astype(np.float32)
    d = None
    for c, n, rt in PL:
        q = p - c
        qn = q @ n
        qt2 = np.maximum((q * q).sum(1) - qn * qn, 0)
        k0 = np.sqrt(qt2 / rt ** 2 + qn * qn / PATCH_RN ** 2)
        k1 = np.sqrt(qt2 / rt ** 4 + qn * qn / PATCH_RN ** 4)
        e = k0 * (k0 - 1) / np.maximum(k1, 1e-6)
        d = e if d is None else smin(d, e, PATCH_K)
    return d


EDGE_T, SIDE_T, TOP_T, RAMP_W = 0.002, 0.013, 0.040, 0.060     # carpet thickness (m, before the fit)


def carpet_t(p, cov):
    """Carpet thickness: 2 mm at a patch's edge, tapering up over 6 cm to about 1.3 cm on the sides and 4 cm on the
    dome's top; broad low cushions."""
    ramp = sstep(0.0, RAMP_W, -cov)
    tmax = SIDE_T + (TOP_T - SIDE_T) * sstep(0.30, 0.52, p[:, 2])
    relief = (0.008 * (cushion(p, 4.5, 91) - 0.35) + 0.004 * (cushion(p, 11.0, 92) - 0.35)
              + 0.0015 * cushion(p, 26.0, 93))
    return EDGE_T + (tmax - EDGE_T) * ramp + relief * ramp


def moss(p, s=None):
    s = stone(p) if s is None else s
    sm = stone_main(p)
    cov = coverage(p)
    carpet = smax(sm - carpet_t(p, cov), cov, 0.008)                  # a shell over the stone, cut at the patch edge
    tufts = (clumps(p) + 0.008 - 0.016 * cushion(p, 5.5, 91) - 0.006 * cushion(p, 12.0, 92)
             - 0.006 * cushion(p, 28.0, 93) + 0.0015 * fbm(p, 40.0, 30, 2))
    d = smin(carpet, tufts, 0.010)
    d = np.maximum(d, -(s + 0.005))                       # outside the stone (sealed a little inside it)
    d = smax(d, 0.010 - pebbles(p), 0.010)                # the grounded stones stay bare
    return np.maximum(d, -p[:, 2])


# ---------------------------------------------------------------- surface nets (numpy)
X0 = np.array([-0.66, -0.60, -0.02], np.float32)
X1 = np.array([0.66, 0.58, 0.72], np.float32)
NG = np.round((X1 - X0) / H).astype(int) + 1
axes = [X0[a] + H * np.arange(NG[a], dtype=np.float32) for a in range(3)]
GP = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)


def surface_nets(F, fn):
    nx, ny, nz = F.shape
    ins = F < 0
    S = np.zeros((nx - 1, ny - 1, nz - 1, 3), np.float64)
    C = np.zeros((nx - 1, ny - 1, nz - 1), np.int32)
    quads = []
    for a in range(3):
        sl0 = [slice(None)] * 3
        sl1 = [slice(None)] * 3
        sl0[a], sl1[a] = slice(0, -1), slice(1, None)
        f0, f1 = F[tuple(sl0)], F[tuple(sl1)]
        ch = ins[tuple(sl0)] != ins[tuple(sl1)]
        idx = np.argwhere(ch)
        t = f0[ch] / (f0[ch] - f1[ch])
        pt = idx.astype(np.float64)
        pt[:, a] += t
        others = [b for b in range(3) if b != a]
        for d1 in (-1, 0):
            for d2 in (-1, 0):
                ci = idx.copy()
                ci[:, others[0]] += d1
                ci[:, others[1]] += d2
                ok = np.all((ci >= 0) & (ci < np.array(C.shape)), axis=1)
                np.add.at(S, tuple(ci[ok].T), pt[ok])
                np.add.at(C, tuple(ci[ok].T), 1)
        b0, b1 = others
        ok = (idx[:, b0] >= 1) & (idx[:, b0] < (nx, ny, nz)[b0] - 1) & (idx[:, b1] >= 1) & (idx[:, b1] < (nx, ny, nz)[b1] - 1)
        e = idx[ok]
        corners = []
        for d1, d2 in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
            ci = e.copy()
            ci[:, b0] += d1
            ci[:, b1] += d2
            corners.append(ci)
        quads.append(np.stack(corners, 1))
    quads = np.concatenate(quads)
    vid = -np.ones(C.shape, np.int64)
    has = C > 0
    vid[has] = np.arange(has.sum())
    verts = (S[has] / C[has][:, None]) * H + X0
    faces = vid[quads[..., 0], quads[..., 1], quads[..., 2]]
    verts = verts.astype(np.float32)
    for _ in range(2):                          # project onto the zero set (bounded step)
        f = fn(verts)
        g = grad(fn, verts)
        step = (f / np.maximum((g * g).sum(1), 1e-4))[:, None] * g
        nrm = np.linalg.norm(step, axis=1, keepdims=True)
        verts = verts - step * np.minimum(1, 0.7 * H / np.maximum(nrm, 1e-9))
    # orient every quad outwards (field gradient at the centroid)
    v = verts[faces]
    fnrm = np.cross(v[:, 2] - v[:, 0], v[:, 3] - v[:, 1])
    out = (fnrm * grad(fn, v.mean(1))).sum(1) < 0
    faces[out] = faces[out][:, ::-1]
    return verts, faces


def field_on_grid(fn):
    vals = np.empty(len(GP), np.float32)
    B = 400000
    for s in range(0, len(GP), B):
        vals[s:s + B] = fn(GP[s:s + B])
    return vals.reshape(tuple(NG))


Fs = field_on_grid(stone)
sv, sf = surface_nets(Fs, stone)
band = (Fs.ravel() > -0.03) & (Fs.ravel() < 0.11)                    # every clump sits within this of the stone
Fm = np.full(len(GP), 0.05, np.float32)
Fm[band] = np.concatenate([moss(GP[band][s:s + 300000]) for s in range(0, int(band.sum()), 300000)])
Fm = Fm.reshape(tuple(NG))
mv, mf = surface_nets(Fm, moss)
print("NETS", len(sv), len(sf), len(mv), len(mf))

# drop hidden faces: the stone's floor, the moss shell's inner side (inside the stone) and its floor
sf = sf[sv[sf][:, :, 2].max(1) > 0.0015]
c = mv[mf].mean(1)
mf = mf[(stone(c) > -0.0025) & (mv[mf][:, :, 2].max(1) > 0.0015)]

def keep_large(F, nv, min_faces):
    """Drop connected pieces smaller than min_faces (specks the moss edge noise leaves)."""
    par = np.arange(nv)

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    for f in F:
        r0 = find(f[0])
        for v in f[1:]:
            r = find(v)
            if r != r0:
                par[r] = r0
    roots = np.array([find(f[0]) for f in F])
    u, cnt = np.unique(roots, return_counts=True)
    big = set(u[cnt >= min_faces].tolist())
    keep = np.array([r in big for r in roots])
    print("PIECES", len(u), "kept", len(big))
    return F[keep]


sf = keep_large(sf, len(sv), int(200 * (0.005 / H) ** 2))
mf = keep_large(mf, len(mv), int(150 * (0.005 / H) ** 2))

# fit: R005's centre and per-axis scale, held as constants (read from R005's build, float32 exact), so the stone is
# R005's. The fit the joined bounds of this build would give is printed for the record.
ctr = np.array([0.03650885820388794, -0.036965832114219666, 0.0], np.float32)
SCALE = np.array([0.8313812017440796, 0.8383350372314453, 0.847133994102478], np.float32)
allv = np.concatenate([sv, mv[np.unique(mf)]])
mn, mx = allv.min(0), allv.max(0)
OWN_SCALE = np.array(GUIDE, np.float32) / (mx - np.array([mn[0], mn[1], 0.0], np.float32))
OWN_SCALE[2] = GUIDE[2] / mx[2]
print("FIT_SCALE held", SCALE.round(4).tolist(), "own would be", OWN_SCALE.round(4).tolist(),
      "RAW_SIZE", (mx - mn).round(4).tolist())
sv = (sv - ctr) * SCALE
mv = (mv - ctr) * SCALE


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


MAT = {"stone": make_mat("rock_stone", "8F8D88", 9.0, 0.0015),     # very restrained relief
       "moss": make_mat("rock_moss", "8A9538", 60.0, 0.0050)}      # small lumps, a soft fuzz at play size

# ---------------------------------------------------------------- build objects
root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
objs = []
for pname, V, F, mk, target in (("Stone", sv, sf, "stone", TRI_STONE), ("Moss", mv, mf, "moss", TRI_MOSS)):
    used = np.unique(F)
    remap = -np.ones(len(V), np.int64)
    remap[used] = np.arange(len(used))
    me = bpy.data.meshes.new(f"rock_{pname.lower()}")
    me.from_pydata([tuple(map(float, v)) for v in V[used]], [], [tuple(map(int, f)) for f in remap[F]])
    me.materials.append(MAT[mk])
    ob = bpy.data.objects.new(f"{NAME}_{pname}", me)
    scene.collection.objects.link(ob)
    ob.parent = root
    bpy.context.view_layer.objects.active = ob
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    n0 = len(me.polygons)
    dec = ob.modifiers.new("dec", "DECIMATE")
    dec.ratio = min(1.0, target / n0)
    dec.use_collapse_triangulate = True
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.ops.object.modifier_apply(modifier="dec")
    bm = bmesh.new()                         # decimation can leave slivers of no area, whose tangents come out zero
    bm.from_mesh(me)
    bmesh.ops.dissolve_degenerate(bm, dist=2e-5, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.use_auto_smooth = True
    me.auto_smooth_angle = math.radians(75)
    for v in me.vertices:                    # grounded: nothing under the floor
        if v.co.z < 0.0:
            v.co.z = 0.0
    print("DECIMATE", pname, n0, "->", len(me.polygons))
    objs.append(ob)

for o in objs:                               # UVs per part, then one shared atlas
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(80), island_margin=0.0, area_weight=0.0, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")

if PREVIEW:
    bpy.ops.object.select_all(action="DESELECT")
    for o in [root] + objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "rock_preview.glb"), export_format="GLB", use_selection=True,
                              export_yup=True, export_cameras=False, export_lights=False, export_animations=False)
    print("PREVIEW_TRIS", {o.name: len(o.data.polygons) for o in objs})
    sys.exit(0)

# ---------------------------------------------------------------- painted bake (method of tent T002 / workbench W004)
PAINT, NPAINT = (1024, 1024) if DRAFT else (2048, 2048)
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.seed = 0
scene.render.threads_mode = "FIXED"
scene.render.threads = int(os.environ.get("ROCK_BAKE_THREADS", "2"))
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
bpy.ops.uv.pack_islands(rotate=True, margin=0.003)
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


def flat_uv_faces(o):
    """Faces whose UV triangle has (almost) no area: their tangents would come out zero in the GLB."""
    uvd = np.array([l.uv for l in o.data.uv_layers.active.data], np.float64)
    n = 0
    for p in o.data.polygons:
        a, b, c = uvd[list(p.loop_indices)][:3]
        n += abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])) < 1e-10
    return n


FLAT_UV = {o.name: flat_uv_faces(o) for o in objs}
print("FLAT_UV_FACES", FLAT_UV)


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


MID = {"stone": 0.0, "moss": 0.5}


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


wbake.light_settings.distance = 0.05                     # small AO: grooves, moss lip, where masses meet
ao = bake("AO", new_img("bake_ao", PAINT), samples=12 if DRAFT else 128)[..., 0]
wbake.light_settings.distance = 0.30                     # large AO: valleys between masses, the foot
ao_big = bake("AO", new_img("bake_ao_big", PAINT), samples=12 if DRAFT else 96)[..., 0]
nobj = bake("NORMAL", new_img("bake_nobj", PAINT), normal_space="OBJECT", samples=1) * 2.0 - 1.0
img_n = new_img("rock_r006_normal", NPAINT, float_buf=False)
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
point, mid = soften(eh[..., 0], 3), eh[..., 2] - 0.25
KEYS = np.array(list(MID.values()))
near = KEYS[np.abs(mid[..., None] - KEYS).argmin(-1)]
is_moss = (near == MID["moss"])[..., None]
ao = soften(ao, 2)
ao_big = soften(ao_big, 4)
convex = sstep(0.506, 0.56, point)
up = np.clip(nobj[..., 2], 0, 1)
down = np.clip(-nobj[..., 2], 0, 1)
P = pos.reshape(-1, 3).astype(np.float32)
broad = fbm(P, 2.2, 41, 2).reshape(PAINT, PAINT)          # broad mineral variation, tens of centimetres
patch = fbm(P, 6.0, 43, 2).reshape(PAINT, PAINT)          # moss clump tint, about 15 cm
cav = np.clip(ao, 0, 1) ** 1.2
big = np.clip(ao_big, 0, 1)

RAWP = (P / SCALE + ctr).astype(np.float32)                           # back to the field's coordinates
COVP = np.concatenate([coverage(RAWP[s:s + 500000]) for s in range(0, len(RAWP), 500000)]).reshape(PAINT, PAINT)
rim = (1 - sstep(0.0, 0.025, -COVP))[..., None]                       # 1 at a carpet patch's edge, 0 2.5 cm inside
Z = P[:, 2].reshape(PAINT, PAINT)
seam = np.concatenate([seam_dist(RAWP[s:s + 500000]) for s in range(0, len(RAWP), 500000)]).reshape(PAINT, PAINT)
in_seam = (1 - sstep(-0.002, 0.006, seam))[..., None]                 # 1 in a groove, 0 a few mm outside it
# stone: light warm grey with broad variation; faces that look up lighter and warmer, steep faces mid grey, faces that
# look down cooler; a warm reflected tint low on the steep faces (from the ground, no direction); dark seams and
# creases; light worn shoulders
WARM, COOL, SUN, BOUNCE = lin("A39C91"), lin("858A8F"), lin("D2CBBD"), lin("A7957C")
CAVS, EDGE, SEAM = lin("54514C"), lin("C8C2B5"), lin("45423D")
ups = sstep(0.25, 0.80, up)
w = np.clip(0.50 * sstep(-0.6, 0.6, broad) + 0.55 * (1 - ups) - 0.10, 0, 1)[..., None]
st = WARM * (1 - w) + COOL * w
st = st * (1 - 0.65 * ups[..., None]) + SUN * 0.65 * ups[..., None]
st = st * (0.80 + 0.26 * ups[..., None])
refl = (0.40 * (1 - sstep(0.02, 0.20, Z)) * (1 - ups) * np.clip(1 - 0.6 * down, 0, 1))[..., None]
st = st * (1 - refl) + BOUNCE * refl
st = st * (1 - 0.45 * (1 - cav[..., None])) + CAVS * 0.45 * (1 - cav[..., None])
st = st * (0.80 + 0.20 * big[..., None])
st = st * (1 - 0.22 * down[..., None])
e = (sstep(0.503, 0.545, point) * cav * big)[..., None]
st = st * (1 - 0.40 * e) + EDGE * 0.40 * e
st = st * (1 - 0.80 * in_seam) + SEAM * 0.80 * in_seam
# moss: three tones; warm yellow-green on the tops of upper tufts, olive half tones, deep green in creases, under the
# lip and in the seams
MMID, MLIT, MDEEP = lin("737E2A"), lin("C6CA4E"), lin("2F3C16")
top = np.clip((0.75 * cushion(RAWP, 5.5, 91) + 0.25 * cushion(RAWP, 12.0, 92) - 0.0632) / 0.42, 0, 1)
top = top.reshape(PAINT, PAINT)[..., None]                            # 0 in the creases, 1 on cushion tops
tuft = np.clip((cushion(RAWP, 28.0, 93) - 0.0632) / 0.60, 0, 1).reshape(PAINT, PAINT)[..., None]
t = sstep(-0.5, 0.5, patch)[..., None]
ms = MMID * (0.86 + 0.24 * t)                                         # clump to clump value change
ms = ms * (1 - 0.26 * (1 - top)) + MDEEP * 0.26 * (1 - top)           # creases between cushions deeper
ms = ms * (1 - 0.22 * (1 - tuft)) + MDEEP * 0.22 * (1 - tuft)         # each tuft's base a little deeper
lit = (np.clip(up * 1.3, 0, 1) * (0.55 + 0.45 * big) * (0.5 + 0.5 * cav))[..., None] * (0.35 + 0.40 * top + 0.25 * tuft)
ms = ms * (1 - 0.78 * lit) + MLIT * 0.78 * lit
ms = ms * (0.78 + 0.22 * up[..., None])                               # the lip and steep sides a little deeper
ms = ms * (1 - 0.40 * (1 - cav[..., None])) + MDEEP * 0.40 * (1 - cav[..., None])
ms = ms * (0.76 + 0.24 * big[..., None])
ms = ms * (1 - 0.50 * in_seam) + MDEEP * 0.50 * in_seam
ms = ms * (1 - 0.25 * rim) + MMID * 0.25 * rim                         # a patch's edge towards the mid tone: no dark outline
paint = np.where(is_moss, ms, st)
paint = np.clip(paint, 0, 1)
paint = np.where(paint <= 0.0031308, paint * 12.92, 1.055 * np.power(paint, 1 / 2.4) - 0.055)
img_p = bpy.data.images.new("rock_r006_albedo", PAINT, PAINT, alpha=False)
img_p.pixels.foreach_set(np.concatenate([paint, np.ones(paint.shape[:2] + (1,))], axis=2).astype(np.float32).ravel())
img_p.update()
img_p.pack()
img_n.pack()

PBR = {"stone": (0.88, 0.22, 0.0), "moss": (0.97, 0.08, 0.0)}     # roughness, specular, metallic: both matte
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
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "rock_r006.glb"), export_format="GLB", use_selection=True,
                          export_apply=True, export_yup=True, export_cameras=False, export_lights=False,
                          export_animations=False, export_extras=False, export_materials="EXPORT",
                          export_texcoords=True, export_normals=True, export_tangents=True, export_colors=False,
                          export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "rock_r006.blend"), compress=True)

tri = lambda o: len(o.data.polygons)
pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
info = {"version": "R006", "seed": SEED,
        "parts": {o.name: {"tris": tri(o), "materials": [m.name for m in o.data.materials]} for o in objs},
        "total_tris": sum(tri(o) for o in objs),
        "bounds_blender": {"min": [round(c, 4) for c in mn], "max": [round(c, 4) for c in mx],
                           "size": [round(c, 4) for c in (mx - mn)]},
        "guide_m": {"width": GUIDE[0], "depth": GUIDE[1], "height": GUIDE[2]},
        "fit_scale_xyz": [round(float(s), 4) for s in SCALE],
        "field_grid_step_m": H,
        "paint_atlas_px": PAINT, "paint_coverage": COVERAGE, "uv_overlap_px_1024": UV_OVERLAP, "flat_uv_faces": FLAT_UV,
        "stone_planes": len(PLANES), "planes_looking_up": int(sum(unit(p_[1])[2] > 0.4 for p_ in PLANES)),
        "seams": len(SEAMS), "seam_segments": len(SEAM_SEGS), "moss_tufts": len(CLUMPS), "carpet_patches": len(PATCHES),
        "carpet_thickness_m_before_fit": {"edge": EDGE_T, "sides": SIDE_T, "top": TOP_T},
        "fit_held_from_r005": True, "fit_own_would_be": [round(float(s), 4) for s in OWN_SCALE],
        "seam_moss_patches": len(SEAM_MOSS), "pebbles": len(PEBBLES)}
info = json.loads(json.dumps(info, default=lambda v: v.item()))   # numpy scalars to plain numbers
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, "rock_r006_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
