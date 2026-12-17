"""ENV-003 oak builder, OB004 (Fable): OB003's background oak with new leaves on OB002's crown.
Answers Codex's native review of OP007 at 4f84fca: in the 31 degree tent view OP007 stands directly against the
background oak, whose foliage reads as rows of round coins. One reusable background oak with only the leaves
changed, at the background budget. OB003 and every other packet stay as they are; this is a new file.
Deterministic: the same seed and parameters give the same mesh.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_oak_ob004.py -- <out_dir> <oak_ob003.blend> [seed]
  blender -t 1 -b <out_dir>/oak_ob004.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/oak_ob004.glb

Kept, unchanged:
  wood       OB003's trunk object, appended from oak_ob003.blend as it is (9,555 triangles, its bark material and
             bark image); only the names change to OB004.
  layout     OB001's skeleton and sixteen leaf masses, as OB002 has them (code copied from build_oak_ob002.py without
             a change, same seed): the same lobes, so the same groups, openings and outline.
  volumes    OB002's supporting volumes (OB002's code and parameters, built first, so their 4,184 triangles come out
             as OB003's).
  light      OB002's authored light function (no term knows a compass direction), shading-normal convention, palette
             image and encoding (column = authored light, row = place along the leaf), and foliage material, taken
             over from oak_ob003.blend.
  tests      OB002's tests for leaving a leaf out: inside another lobe, unseen from all sixteen side cameras and the
             top; its overlap rule at the creases; its leaf sizes by the crown's facing (smaller on the outline).
New, the leaves (OP007's method at the background budget):
  shape      OP007's tapering oval, widest at 42 % of its length, narrowing to a rounded tip (W/L 0.55 to 0.66 on a
             turned leaf and 0.62 to 0.74 on a calm one; OB002 0.64 to 0.80, widest at 52 % and nearly round), with
             three corners a side instead of OP007's four.
             The midrib rises from the base and turns its tip down (the curl); the sides cup down from the midrib; a
             small roll about the midrib.
  two kinds  a calm leaf on a cushion's top (the bright crest, within 0.85 rad of it), with one midrib point:
             8 triangles, a shallow curl and little lift, broader and 25 % longer than a turned leaf at the same
             place, so the middle of each group stays broad, calm and covered. A turned leaf below the crest and on
             the rim, with two midrib points: 10 triangles, its tip turned down more the nearer the rim. A leaf a
             camera can see from below gets an underside of 4 triangles (OB002's rule, plus every turned leaf
             1.6 rad or further from its cushion's top).
  normals    each corner's shading normal mixes a share of the leaf's own surface (cup and curl) into OB002's leaf
             normal, so a leaf reads as a cupped, turned form and not as a flat coin; more on turned leaves. An
             underside has its own corners with that normal reversed (OB002's undersides share the top's corners
             and its normal, so an underside seen over the crown's top shades black).
  crown top  a leaf within 0.30 m of the crown's top whose back a 39.8 degree camera could see from any of 16
             yaws past every lobe is laid down on its cushion (lift x 0.3, curl x 0.3), else also turned 60 % of
             the way towards level, else left out: no leaf back stands against the sky.
  groups     units placed by dart throwing (random points, each kept only if it lies clear of the units placed
             before), not on a golden-angle spiral, so no rows: uneven overlapping pairs, singles and occasional
             short sprays of 3 or 4. Each unit takes one light value at its centre (a leaf mixes in a little of its
             own), so a pair or spray carries one highlight.
  fill       random points over each cushion's band; where no leaf covers one, a single leaf is laid over it, so the
             volume does not show bare between the units.
  limits     no leaf corner lies lower than OB003's lowest foliage, or higher than its highest, in the 3 by 3 plan
             cells of 0.25 m round it, or further from the axis than OB003's foliage in its own 5 degree sector,
             plus 2 cm, or outside OB003's plan box plus 2 cm. A leaf that would lies down on its cushion (lift x 0.3, curl x 0.5) or is
             left out. So the outline from any yaw, the lowest clearance and the openings stay OB003's. No leaf is
             longer than 0.28 m.
Colours: the palette image is OB003's, taken over as it is.

Builds, in Blender Z-up metres, pivot on the ground under the trunk's foot:
  ENV003_Oak_OB004            identity root empty
    ENV003_Oak_OB004_Trunk     material oak_ob004_bark       (OB003's wood)
    ENV003_Oak_OB004_Foliage   material oak_ob004_foliage    (OB003's material and palette)
Writes oak_ob004.blend and oak_ob004_build_info.json into <out_dir>.
"""
import bpy, bmesh, math, random, sys, os, json, hashlib
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
OB003_BLEND = os.path.abspath(argv[1]) if len(argv) > 1 else ""
SEED = int(argv[2]) if len(argv) > 2 else 1      # OB001's seed: the layout below depends on it
SIL = False      # OB001's silhouette mode is not used here
VER = "OB004"
NAME = f"ENV003_Oak_{VER}"
STEM = "oak_ob004"
if not os.path.isfile(OB003_BLEND):
    raise SystemExit("give the path of oak_ob003.blend as the second argument")
os.makedirs(OUT, exist_ok=True)
rng = random.Random(SEED)
UP = Vector((0, 0, 1))


def env(name, default):
    """a trial value from the environment; the delivered files are built with the defaults"""
    return type(default)(os.environ.get("OB004_" + name, default))


# ================================================================ copied from build_oak_ob002.py without a change
# (the skeleton, the leaf masses, the foliage functions and, below, the supporting volumes)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"


def unit(v):
    v = Vector(v)
    return v.normalized() if v.length > 1e-9 else Vector((0, 0, 1))


def perp(v):
    a = Vector((1, 0, 0)) if abs(v.x) < 0.9 else Vector((0, 1, 0))
    return v.cross(a).normalized()


def rotate(v, axis, ang):
    return Matrix.Rotation(ang, 3, axis) @ v


# ---------------------------------------------------------------- skeleton
nodes, edges = [], []


def add_node(p, r):
    nodes.append((Vector(p), r))
    return len(nodes) - 1


def chain(pts):
    ids = []
    for x, y, z, r in pts:
        i = add_node((x, y, z), r)
        if ids:
            edges.append((ids[-1], i))
        ids.append(i)
    return ids


def bezier_chain(start, ctrl, end, r0, r1, segs, jitter=0.012):
    p0 = nodes[start][0]
    ctrl, end = Vector(ctrl), Vector(end)
    ch, prev = [], start
    for k in range(1, segs + 1):
        t = k / segs
        q = p0 * (1 - t) ** 2 + ctrl * (2 * t * (1 - t)) + end * t * t
        q += Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * jitter * math.sin(math.pi * t)
        i = add_node(q, r0 + (r1 - r0) * t)
        edges.append((prev, i))
        ch.append(i)
        prev = i
    return ch

def polar(az_deg, d, z):
    a = math.radians(az_deg)
    return Vector((d * math.cos(a), d * math.sin(a), z))


# One trunk on the pivot. The first point lies under the ground, so the cut at the ground passes through a full
# ring of wood. The axis sways a few centimetres. The radii are the skin's; the finished wood is about 1.7 radii
# across. (x, y, z, radius)
TRUNK = [(0.000, 0.000, -0.26, 0.540), (0.000, 0.000, 0.00, 0.490), (0.012, 0.000, 0.24, 0.384),
         (0.026, -0.012, 0.52, 0.322), (0.028, -0.016, 0.82, 0.300), (0.010, 0.004, 1.10, 0.300),
         (-0.018, 0.014, 1.32, 0.314), (-0.020, 0.018, 1.50, 0.340)]
lead = chain(TRUNK)
FEET = (lead[0],)
HUB_A = lead[-1]
# The stem goes on from the first fork to a second one and then as the leader.
STEM2 = chain([(-0.004, 0.010, 1.75, 0.300), (0.010, 0.000, 1.96, 0.230)])
edges.append((HUB_A, STEM2[0]))
HUB_B = STEM2[0]
# Buttress roots: seven short roots that leave the foot low and taper into the ground, by turns from the two
# lowest points of the trunk. Each lies on the ground along its whole length (its underside is buried), so the
# foot is one outline at the ground and the roots are the ridges of one skirt.
ROOT_IDS = set()
ROOT_AZ = []
for az in (10, 62, 112, 166, 218, 268, 318):
    a_ = math.radians(az + rng.uniform(-7, 7))
    ROOT_AZ.append(a_)
    a = Vector((math.cos(a_), math.sin(a_), 0))
    ln = rng.uniform(0.68, 0.76)
    n1 = add_node(a * 0.36 + Vector((0, 0, 0.100)), rng.uniform(0.150, 0.168))
    n2 = add_node(a * 0.54 + Vector((0, 0, 0.015)), rng.uniform(0.086, 0.098))
    n3 = add_node(a * ln + Vector((0, 0, -0.045)), 0.040)
    edges += [(lead[1 + len(ROOT_AZ) % 2], n1), (n1, n2), (n2, n3)]
    ROOT_IDS |= {n1, n2, n3}

# Limbs: two leave the first fork (1.50 m), two the second (1.75 m), each at about 45 degrees from the vertical,
# bending over outwards; the leader goes on up the middle.
# (start node, azimuth, control distance and height, end distance and height, start radius, end radius)
LIMB = {
    "limb_a": (HUB_A, 28, (0.40, 1.86), (0.80, 2.14), 0.170, 0.100),
    "limb_b": (HUB_A, 204, (0.40, 1.84), (0.78, 2.10), 0.170, 0.100),
    "limb_c": (HUB_B, 118, (0.36, 2.07), (0.74, 2.29), 0.150, 0.095),
    "limb_d": (HUB_B, 292, (0.36, 2.09), (0.76, 2.33), 0.150, 0.095),
}
limb = {k: bezier_chain(s_, polar(az, *c), polar(az + rng.uniform(-8, 8), *e), r0, r1, 3, 0.006)
        for k, (s_, az, c, e, r0, r1) in LIMB.items()}
LEADER = bezier_chain(STEM2[-1], (0.02, 0.03, 2.32), (0.00, 0.06, 2.70), 0.200, 0.110, 3, 0.006)

# ---------------------------------------------------------------- crown masses
# A dome about 3.0 m wide and 1.8 m tall over a trunk that is bare up to about 1.9 m: a lower ring of six clusters
# at unequal heights, two clusters that step up from it, an upper tier of four and a top, overlapping, with three
# dark inner masses that are what the eye meets through the gaps. Nothing is arranged for one side: the slots
# turn the tree.
# (azimuth, distance from the pivot's axis, centre height, radius, height over width, puffs, light offset)
MASS_POLAR = {
    "low_a":   (22, 1.00, 2.50, 0.52, 0.72, 5, 0.00),
    "low_b":   (80, 0.96, 2.42, 0.50, 0.72, 5, -0.04),
    "low_c":   (141, 1.04, 2.58, 0.54, 0.72, 5, 0.02),
    "low_d":   (203, 0.96, 2.44, 0.50, 0.72, 5, -0.03),
    "low_e":   (262, 1.02, 2.52, 0.52, 0.72, 5, 0.01),
    "low_f":   (321, 0.98, 2.62, 0.48, 0.72, 5, -0.02),
    "step_a":  (108, 0.84, 2.74, 0.42, 0.72, 4, 0.01),
    "step_b":  (290, 0.82, 2.78, 0.42, 0.72, 4, 0.01),
    "mid_a":   (52, 0.58, 2.90, 0.56, 0.70, 5, 0.03),
    "mid_b":   (150, 0.52, 3.04, 0.54, 0.70, 5, 0.02),
    "mid_c":   (228, 0.60, 2.94, 0.56, 0.70, 5, 0.03),
    "mid_d":   (332, 0.50, 3.08, 0.52, 0.70, 5, 0.02),
    "top":     (170, 0.12, 3.36, 0.58, 0.76, 6, 0.05),
    "heart_a": (100, 0.40, 2.46, 0.46, 0.80, 3, -0.22),
    "heart_b": (222, 0.40, 2.42, 0.46, 0.80, 3, -0.22),
    "heart_c": (342, 0.42, 2.50, 0.46, 0.80, 3, -0.22),
}
CROWN_SCALE = env("CROWN_SCALE", 1.0)      # trial: the crown's plan size about the axis
# The dome's curve: a cluster's ring of puffs is tilted about its centre, lower on the side away from the axis,
# by this many metres per metre. The rim tilts most and the top not at all, so the clusters lie on one rounded
# surface and do not read as stacked plates.
TILT = {"low": env("TILT_LOW", 0.55), "step": env("TILT_STEP", 0.45), "mid": env("TILT_MID", 0.32), "top": 0.0,
        "heart": 0.0}
MASS = {}
for key, (az, d, z, R, flat, n_puff, off) in MASS_POLAR.items():
    c = polar(az, d * CROWN_SCALE, z)
    o = (c.x, c.y) if d > 0.2 else (math.cos(math.radians(az)), math.sin(math.radians(az)))
    MASS[key] = (tuple(c), R * (CROWN_SCALE if not key.startswith("heart") else 1.0), flat, n_puff, 0, o, 1.0, off)
# Boughs: every cluster hangs on one, from the nearest limb's end, or from the leader for the upper tier and the
# top. Each arches out and up into its cluster and belongs to the skinned mesh.
BRANCH = {}
for key, (c, R, flat, n_puff, n_tail, o, wide, off) in MASS.items():
    c = Vector(c)
    if key.startswith("heart"):
        continue
    if key == "top":
        start = LEADER[-1]
    elif key.startswith("mid"):
        start = LEADER[0] if key in ("mid_a", "mid_c") else LEADER[1]
    else:
        start = min((ch[-1] for ch in limb.values()), key=lambda i: (nodes[i][0] - c).length)
    p0 = nodes[start][0]
    end = c - UP * (0.10 * R) - Vector((c.x, c.y, 0)).normalized() * (0.12 if c.length > 0.3 else 0.0)
    ctrl = p0.lerp(end, 0.55) + UP * 0.02 + Vector((end.x - p0.x, end.y - p0.y, 0)) * 0.12
    BRANCH[key] = (start, tuple(ctrl), tuple(end), 0.074, 0.030)
branch = {k: bezier_chain(s_, c, e, r0, r1, 4) for k, (s_, c, e, r0, r1) in BRANCH.items()}
skin_nodes = set(range(len(nodes)))
mrng = random.Random(SEED * 1000 + 17)
masses = []   # (key, centre, R, out, lobes[(centre, rx, rz)], light offset)


def hang(lobes, c, r, links):
    """a pendant chain: each link lower, smaller and a little aside; taller than wide"""
    for k in range(links):
        lobes.append((c, r, r * mrng.uniform(1.20, 1.45)))
        c = c - UP * (r * mrng.uniform(1.00, 1.25)) + Vector((mrng.uniform(-0.5, 0.5), mrng.uniform(-0.4, 0.4), 0)) * r
        r *= mrng.uniform(0.66, 0.80)


for key, (c, R, flat, n_puff, n_tail, o, wide, shade_off) in MASS.items():
    c = Vector(c)
    out = unit(Vector((o[0], o[1], 0)))
    across = Vector((-out.y, out.x, 0))
    lobes = [(c - UP * (0.12 * R * flat), 0.60 * R, 0.60 * R * flat)]      # the body that closes the middle
    a0 = mrng.uniform(0, 2 * math.pi)
    for k in range(n_puff):      # puffs all round the body, lower towards the rim
        ang = a0 + k * 2 * math.pi / n_puff + mrng.uniform(-0.30, 0.30)
        dist = mrng.uniform(0.50, 0.72)
        r = R * mrng.uniform(0.40, 0.54)
        dz = R * flat * (0.30 - 0.55 * (dist / 0.72) ** 2 + mrng.uniform(-0.14, 0.14))
        dz -= TILT[key.split("_")[0]] * math.cos(ang) * dist * R
        lobes.append((c + (out * math.cos(ang) + across * (math.sin(ang) * wide)) * (dist * R) + UP * dz, r,
                      r * mrng.uniform(0.80, 0.98)))
    r = R * mrng.uniform(0.42, 0.50)      # the crest puff
    lobes.append((c + Vector((mrng.uniform(-1, 1), mrng.uniform(-1, 1), 0)) * (0.14 * R)
                  + UP * (R * flat * mrng.uniform(0.40, 0.55)), r, r * mrng.uniform(0.80, 0.95)))
    for k in range(n_tail):      # tails: pendant chains from under the outer rim
        d = unit(rotate(out, UP, mrng.uniform(-1.3, 1.3)))
        r = R * mrng.uniform(0.30, 0.40)
        hang(lobes, c + d * (R * mrng.uniform(0.75, 0.95)) - UP * (R * flat * mrng.uniform(0.45, 0.70)), r,
             2)
    masses.append((key, c, R, out, lobes, shade_off))
all_lobes = [(mi, k, l) for mi, m in enumerate(masses) for k, l in enumerate(m[4])]
# Finer twigs (tubes): two off each bough, running on into the crown.
# A twig whose tip would stand outside every mass is left out.
def in_crown(q, lim=0.80):
    return any(((q - lc).x ** 2 + (q - lc).y ** 2) / rx ** 2 + (q - lc).z ** 2 / rz ** 2 < lim for _, _, (lc, rx, rz) in all_lobes)


twigs = []
for k, ch in branch.items():
    d = unit(nodes[ch[-1]][0] - nodes[ch[-2]][0])
    for j, s in enumerate((ch[1], ch[2])):
        sd = unit(rotate(d, UP, (1 if j else -1) * rng.uniform(0.55, 0.95)) + UP * rng.uniform(0.25, 0.60))
        ln = rng.uniform(0.26, 0.40)
        p0 = nodes[s][0]
        if in_crown(p0 + sd * ln):
            twigs.append(bezier_chain(s, p0 + sd * ln * 0.5 + UP * 0.03, p0 + sd * ln, 0.018, 0.009, 2, 0.006))
for key, ids in list(branch.items()) + [("twig", t) for t in twigs]:
    if not in_crown(nodes[ids[-1]][0], 0.90):
        raise SystemExit(f"wood '{key}' ends outside every crown mass at {tuple(round(v, 2) for v in nodes[ids[-1]][0])}")


# ---------------------------------------------------------------- foliage: supporting volumes and leaves
PAL_W, PAL_H = 16, 8
fbm = bmesh.new()
fuv = fbm.loops.layers.uv.new("UVMap")
fsn = fbm.verts.layers.float_vector.new("shade_n")     # shading normal of every vertex, applied after meshing


def pal_uv(col, row):
    """the palette's encoding, as OB001's: column = authored light (1 to 15), row = place along the leaf"""
    col = max(0, min(PAL_W - 1, int(col)))
    row = max(0, min(PAL_H - 1, int(row)))
    return ((col + 0.5) / PAL_W, (row + 0.5) / PAL_H)


def pal_uv_smooth(colf, row):
    """the same encoding, with the column left fractional, so the light runs across a face as a gradient"""
    colf = max(1.0, min(15.0, colf))
    row = max(0, min(PAL_H - 1, int(row)))
    return ((colf + 0.5) / PAL_W, (row + 0.5) / PAL_H)


# Authored light: OB001's function and weights. No term knows a compass direction.
LOOK_MID, LOOK_UP, LOOK_DN = env("MID", 0.56), env("UP", 0.48), env("DN", 0.36)
LOOK_CLUSTER = env("LOOK_CLUSTER", 0.40)   # height on its cluster
LOOK_PUFF = env("LOOK_PUFF", 0.36)         # height on its own lobe
LOOK_FACE = 0.06
CREST_POW = 1.10
TUCK = env("TUCK", 0.34)                   # a point fully shut in by other lobes is this much darker
CROWN_RISE = env("RISE", 0.16)
JITTER = env("JITTER", 0.04)               # OB001: 0.05, OP004: 0.03
NRM_MASS = env("NRM_MASS", 0.55)          # a form's normal: this share of its whole cluster's normal (OB001: 0.40)
NRM_FORM = env("NRM_FORM", 0.88)           # a leaf's shading normal: this share of its form's normal (OB001: 0.70)

# The supporting volume of each cluster (OP003's, coarser)
VOL_DEPTH = env("VOL_DEPTH", 0.92)  # the volume lies at this share of each lobe's radius, just under the leaves
VOL_K = env("VOL_K", 0.03)          # blend distance of the smooth union in metres: how far a crease is filled
VOL_SUB = int(env("VOL_SUB", 3))    # sphere subdivisions per cluster: 162 points, 320 triangles (OP004: 4)
VOL_DARK = env("VOL_DARK", 0.06)    # the volume's light sits this far under a leaf's at the same place
CREASE_DARK = env("CREASE_DARK", 0.16)  # and this much further where two lobes meet: the dark soft join
VOL_ROW = 2               # palette row of the volume (OB001's cores used row 2)

# Leaves
LEAF_L = (env("LEAF_L0", 0.135), env("LEAF_L1", 0.180))   # metres, before the size factors (OB001: 0.120 to 0.155)
LEAF_W = (0.64, 0.80)     # width over length
SIZE_SIL, SIZE_FACE = env("SIZE_SIL", 0.95), env("SIZE_FACE", 1.15)   # leaf size where the crown faces sideways
# (its outline from any yaw) and where it faces up
SIL_EL = (env("SIL_EL0", 40.0), env("SIL_EL1", 62.0))   # degrees of the crown surface's elevation: below the first
# it counts as outline, above the second as face
SIZE_CREST, SIZE_RIM = 0.92, 1.10   # and smaller at a cushion's top, larger at its rim (OP004: 0.90, 1.14)
STEP = 0.52               # OP003's ring step and leaf spacing: the footprint the spiral's areas are counted in
SPACE = 0.78
TH_MAX = env("TH_MAX", 2.25)  # leaves go this far from a cushion's top (radians); below, the volume alone
LIFT = (4.0, 13.0)            # degrees a leaf stands off its cushion towards its tip
DROOP_CREST, DROOP_RIM = 0.28, 0.40   # curve along the leaf, as a share of its length at the tip
GRAV = env("GRAV", 0.34)      # at the rim a leaf's direction bends this far towards straight down
TUCK_SKIP = env("TUCK_SKIP", 1.01)   # above 1: no leaf is left out for being tucked in, as in OB001; the dark
                                    # leaves in the creases are the soft joins
INNER_SPACE = env("INNER_SPACE", 1.60)   # the three inner masses: leaves this much further apart
POLE_OUT = 0.35               # a cushion's top leans this far from straight up towards the outside of its cluster
SEEN_SHRINK = 1.05            # lobes block the view test at this share of their radius
UNDER_EL = env("UNDER_EL", 45.0)   # a leaf towards a cushion's rim (UNDER_TH radians from its top) whose facing
UNDER_TH = env("UNDER_TH", 1.0)    # rises less than UNDER_EL degrees gets an underside: it can stand in the outline
# Directions from the tree towards the cameras that may look at it. The slots turn the tree, so each elevation is
# taken from eight sides: the playing camera's 39.8 degrees, the low frames' 10 degrees, and straight down. A leaf
# that none of them can see past the other lobes is left out: the volume's shade stands in for it.
SEEN_DIRS = [Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
             for e in (math.radians(39.8), math.radians(10.0)) for a in (k * math.pi / 4 + math.pi / 8 for k in range(8))]
SEEN_DIRS.append(Vector((0, 0, 1)))
srng = random.Random(SEED * 1000 + 41)


def inside_other(q, mi, k, lim=0.92):
    """is q inside any other lobe of the crown (this mass's or another's)"""
    for mj, j, (lc, rx, rz) in all_lobes:
        if mj == mi and j == k:
            continue
        rel = q - lc
        if (rel.x ** 2 + rel.y ** 2) / rx ** 2 + rel.z ** 2 / rz ** 2 < lim:
            return True
    return False


def lobe_pt(lc, rx, rz, out, u, depth=1.0):
    outw = Vector((u.x, u.y, 0)).dot(out)
    droop = 0.30 * rx * max(0.0, outw) * (0.6 - 0.4 * u.z)
    return lc + Vector((u.x * rx, u.y * rx, u.z * rz)) * depth - UP * droop


def shut_in(q, nn, mi, k):
    """OB001's occlusion test, in its two parts: four points near the surface (tucked between two lobes or under
    one) and three further up and out (a lobe that stands under the rest of the crown). No point knows a side."""
    near = (q + nn * 0.10, q + nn * 0.22, q + UP * 0.16, q + UP * 0.32 + nn * 0.10)
    far = (q + UP * 0.55 + nn * 0.10, q + UP * 0.90 + nn * 0.20, q + nn * 0.50 + UP * 0.25)
    return (sum(1 for p_ in near if inside_other(p_, mi, k, 1.0)) / 4.0,
            sum(1 for p_ in far if inside_other(p_, mi, k, 1.0)) / 3.0)


def occ_of(parts):
    return 0.6 * parts[0] + 0.4 * parts[1]      # OB001's weights


def leaf_light(q, lc, rz, zb, zt, facing, off=0.0, occ=0.0):
    """authored light, 0 to 1: OB001's function"""
    z = q.z
    hm = 2 * (z - zb) / (zt - zb) - 1
    hl = max(-1.0, min(1.0, (z - lc.z) / rz))
    hc = (z - zmin_c) / (zmax_c - zmin_c)
    s_ = 1.45 * (LOOK_CLUSTER * hm + LOOK_PUFF * (hl - 0.15) + LOOK_FACE * facing)
    s_ += 2 * CROWN_RISE * (hc - 0.5) + off - TUCK * occ
    s_ = max(-1.0, min(1.0, s_))
    return LOOK_MID + (LOOK_UP * s_ ** CREST_POW if s_ > 0 else LOOK_DN * s_)


allz = [lc.z + s * rz for m in masses for lc, rx, rz in m[4] for s in (-1, 1)]
zmin_c, zmax_c = min(allz), max(allz)
CROWN_C = Vector((0.0, 0.0, 0.5 * (zmin_c + zmax_c)))     # the crown's middle, on the trunk's axis
CROWN_A = max(math.hypot(lc.x, lc.y) + rx for m in masses for lc, rx, rz in m[4])   # its half width
CROWN_B = 0.5 * (zmax_c - zmin_c)                                                    # and half height


def ray_hits_lobe(o, d, lobe, shrink):
    """does the ray o + t d (t > 0) meet the lobe's ellipsoid at the given share of its radius"""
    lc, rx, rz = lobe
    ox, oy, oz = (o.x - lc.x) / (rx * shrink), (o.y - lc.y) / (rx * shrink), (o.z - lc.z) / (rz * shrink)
    dx, dy, dz = d.x / (rx * shrink), d.y / (rx * shrink), d.z / (rz * shrink)
    a = dx * dx + dy * dy + dz * dz
    b = 2 * (ox * dx + oy * dy + oz * dz)
    c_ = ox * ox + oy * oy + oz * oz - 1
    disc = b * b - 4 * a * c_
    if disc < 0:
        return False
    s = math.sqrt(disc)
    return (-b + s) / (2 * a) > 0 and (c_ < 0 or -b - s > 0)


def seen(q, mi, k):
    """can any of the camera directions see q past every other lobe of the crown"""
    for d in SEEN_DIRS:
        if not any(ray_hits_lobe(q, d, l, SEEN_SHRINK) for mj, j, l in all_lobes if not (mj == mi and j == k)):
            return True
    return False


def outline_w(q):
    """1 where the crown's surface faces sideways (it makes the outline from some yaw), 0 where it faces up. The
    facing is the normal of an ellipsoid as wide and tall as the crown, through q"""
    d = q - CROWN_C
    w = unit(Vector((d.x / CROWN_A ** 2, d.y / CROWN_A ** 2, d.z / CROWN_B ** 2)))
    el = math.degrees(math.asin(max(-1.0, min(1.0, w.z))))
    return 1.0 - smoothstep((el - SIL_EL[0]) / (SIL_EL[1] - SIL_EL[0]))


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lobe_d(p, lobe, out, depth):
    """about the distance from p to a lobe's surface at the given depth (negative inside), droop included"""
    lc, rx, rz = lobe
    rx_, ry_, rz_ = p.x - lc.x, p.y - lc.y, p.z - lc.z
    ex, ey, ez = rx_ / rx, ry_ / rx, rz_ / rz
    l0 = math.sqrt(ex * ex + ey * ey + ez * ez)
    if l0 < 1e-9:
        return -depth * min(rx, rz)
    ux, uy, uz = ex / l0, ey / l0, ez / l0
    droop = 0.30 * rx * max(0.0, ux * out.x + uy * out.y) * (0.6 - 0.4 * uz)
    rz2 = rz_ + droop
    return (math.sqrt(ex * ex + ey * ey + (rz2 / rz) ** 2) - depth) * min(rx, rz)


def field(p, mi, depth=VOL_DEPTH):
    """the cluster's supporting volume: a smooth union of its lobes (negative inside). Also returns the plain
    union's value and the lobe that is nearest"""
    out, lobes = masses[mi][3], masses[mi][4]
    ds = [lobe_d(p, l, out, depth) for l in lobes]
    m = min(ds)
    s = sum(math.exp(-(d - m) / VOL_K) for d in ds)
    return m - VOL_K * math.log(s), m, ds.index(m)


def form_n_of(mi, nn, q):
    """the normal a leaf is shaded with before its own facing is mixed in: its lobe's normal leaning towards its
    whole cluster's (OB001's form normal)"""
    key, c, R, out, lobes, shade_off = masses[mi]
    d = q - c
    flat_m = MASS[key][2]
    return unit(nn * (1 - NRM_MASS) + unit(Vector((d.x / R, d.y / R, d.z / (R * flat_m)))) * NRM_MASS)


# ================================================================ end of the code copied from build_oak_ob002.py


# Leaf (OB004): OP007's tapering oval with three corners a side. Outline corners at these shares of the length, with
# these half widths as shares of the full width; a corner at the base and one at the tip; one or two midrib points.
OUTLINE6 = [(0.13, 0.30), (0.42, 0.50), (0.80, 0.33)]   # the last corner close to the tip keeps it round
RIB_TURNED, RIB_CALM = (0.30, 0.66), (0.46,)
# corner indices: 0 base, 1-3 one side, 4 tip, 5-7 the other side, 8 (and 9) the midrib
TOP_TURNED = [(0, 1, 8), (1, 2, 8), (2, 9, 8), (2, 3, 9), (3, 4, 9),
              (0, 8, 5), (5, 8, 6), (6, 8, 9), (6, 9, 7), (7, 9, 4)]
TOP_CALM = [(0, 1, 8), (1, 2, 8), (2, 3, 8), (3, 4, 8), (4, 7, 8), (7, 6, 8), (6, 5, 8), (5, 0, 8)]
UNDER = [(0, 6, 2), (2, 6, 7), (2, 7, 3), (3, 7, 4)]     # the base and the first corner pair are left out: the
# underside lies inside the top's cupped outline and is only seen from below
LEAF_TRIS = {"calm": len(TOP_CALM), "turned": len(TOP_TURNED), "underside": len(UNDER)}
CURL_POW = 1.6                # the turn gathers towards the tip (OP007)
RIB_RAISE = 0.04              # the midrib points stand this share of the width over the centre line (OP007)
leaf_tri_count = under_count = 0


BACK_DIRS = [Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
             for e in (math.radians(39.8),) for a in (k * math.pi / 8 for k in range(16))]
BACK_LEVEL = env("BACK_LEVEL", 0.6)   # share of the way a leaf whose back shows is turned towards level
OWN_SHRINK = 0.97                     # a leaf's own lobe blocks the back test at this share of its radius
TOP_BAND_M = env("TOP_BAND", 0.30)    # leaves this close under the crown's top are tested


def back_seen(corners, tops, mi, k):
    """can the playing camera's 39.8 degrees, from any of 16 yaws, see the back of one of the leaf's top faces past
    every lobe, its own included (such a leaf stands against the sky on the crown's top and reads as a dark tuft)"""
    nrms = []
    for a, b, c in tops:
        pa = corners[a][0]
        n = (corners[b][0] - pa).cross(corners[c][0] - pa)
        if n.length < 1e-12:
            continue
        n.normalize()
        if n.dot(corners[a][1] + corners[b][1] + corners[c][1]) < 0:
            n = -n
        nrms.append(n)
    p = corners[8][0]
    for d in BACK_DIRS:
        if min(n.dot(d) for n in nrms) < -0.02:
            if not any(ray_hits_lobe(p, d, l, OWN_SHRINK if (mj == mi and j == k) else SEEN_SHRINK)
                       for mj, j, l in all_lobes):
                return True
    return False


def leaf_geom(base, axis, nrm, L, W, lift, curl, cup, roll, ribs):
    """the leaf's corners: list of (position, own surface normal, share of length) in the order base, one side,
    tip, the other side, midrib points (OP007's construction)"""
    axis = unit(axis)
    nrm = unit(nrm - axis * nrm.dot(axis))
    side = axis.cross(nrm).normalized()
    if roll:
        side = rotate(side, axis, roll)
        nrm = rotate(nrm, axis, roll)
    xs = sorted({0.0, 1.0, *ribs, *(x for x, _ in OUTLINE6)})
    cen, upn, fwd = {}, {}, {}
    pos = Vector(base)
    prev = 0.0
    for x in xs:       # the midrib's centre line: its angle runs from lift at the base to lift - curl at the tip
        n_sub = max(1, int(round((x - prev) * 40)))
        for i in range(n_sub):
            xm = prev + (x - prev) * (i + 0.5) / n_sub
            th = lift - curl * xm ** CURL_POW
            pos = pos + (axis * math.cos(th) + nrm * math.sin(th)) * (L * (x - prev) / n_sub)
        th = lift - curl * x ** CURL_POW
        cen[x] = Vector(pos) if x > 0 else Vector(base)
        upn[x] = unit(nrm * math.cos(th) - axis * math.sin(th))
        fwd[x] = unit(axis * math.cos(th) + nrm * math.sin(th))
        prev = x
    out = [(cen[0.0], upn[0.0], 0.0)]
    for s in (1, -1):
        for x, w in OUTLINE6:
            drop = cup * W * (w / 0.5) ** 1.3
            p = cen[x] + side * (s * w * W) - upn[x] * drop
            k = min(1.0, 2.6 * cup * (w / 0.5) ** 0.3)
            out.append((p, unit(upn[x] + side * (s * k)), x))
        if s == 1:
            out.append((cen[1.0], unit(upn[1.0] + fwd[1.0] * 0.3), 1.0))
    for x in ribs:
        out.append((cen[x] + upn[x] * (RIB_RAISE * W), upn[x], x))
    return out


def add_leaf(corners, tops, col, under_col, shade, nrm_leaf, under):
    """the leaf's faces; shade is OB002's shading normal for the leaf, nrm_leaf the share of each corner's own
    surface normal mixed into it; the palette columns are OB002's integer columns, the rows the share of length"""
    global leaf_tri_count
    vs = []
    for p, gn, x in corners:
        v = fbm.verts.new(p)
        v[fsn] = unit(shade * (1 - nrm_leaf) + gn * nrm_leaf)
        vs.append(v)
    mid_n = sum((corners[i][1] for i in range(8, len(corners))), Vector())
    ws = {}
    if under:      # the underside has its own corners with the top's normal reversed: seen from any side, a face's
        for t in sorted({t for tri in UNDER for t in tri}):     # shading normal points the way the face does
            w = fbm.verts.new(corners[t][0])
            w[fsn] = -vs[t][fsn]
            ws[t] = w
    for tris, c_, face_up in ((tops, col, True), (UNDER if under else [], under_col, False)):
        own = vs if face_up else ws
        for tri in tris:
            a, b, c3 = (corners[t][0] for t in tri)
            fn = (b - a).cross(c3 - a)
            if (fn.dot(mid_n) > 0) != face_up:
                tri = (tri[0], tri[2], tri[1])
            f = fbm.faces.new([own[t] for t in tri])
            f.smooth = True
            leaf_tri_count += 1
            for lp, t in zip(f.loops, tri):
                lp[fuv].uv = pal_uv(c_, corners[t][2] * (PAL_H - 1) + 0.2)


# ================================================================ copied from build_oak_ob002.py without a change

# ---- 1. the supporting volumes
ico = bmesh.new()
bmesh.ops.create_icosphere(ico, subdivisions=VOL_SUB, radius=1.0)
ico.verts.ensure_lookup_table()
DIRS_V = [unit(v.co) for v in ico.verts]
TRIS_V = [[v.index for v in f.verts] for f in ico.faces]
ico.free()
vol_rows, vol_tris, vol_dropped = [], 0, 0
mass_reach = []
for mi, (key, c, R, out, lobes, shade_off) in enumerate(masses):
    c0 = lobes[0][0]
    mass_reach.append((c0, max((lc - c0).length + max(rx, rz) * 1.35 for lc, rx, rz in lobes) + 0.05))
for mi, (key, c, R, out, lobes, shade_off) in enumerate(masses):
    c0, T = mass_reach[mi]
    zt = max(lc.z + rz for lc, rx, rz in lobes)
    zb = min(lc.z - rz for lc, rx, rz in lobes)
    pts = []
    for w in DIRS_V:
        t, step = T, 0.015
        while t > 0 and field(c0 + w * t, mi)[0] > 0:
            t -= step
        lo, hi = max(t, 0.0), t + step
        for _ in range(14):
            mid = 0.5 * (lo + hi)
            if field(c0 + w * mid, mi)[0] > 0:
                hi = mid
            else:
                lo = mid
        pts.append(c0 + w * (0.5 * (lo + hi)))
    # which other clusters' volumes hold each point
    near_m = [mj for mj in range(len(masses)) if mj != mi and
              (mass_reach[mj][0] - c0).length < mass_reach[mj][1] + T]
    holders = [{mj for mj in near_m if field(p, mj)[0] < -0.005} for p in pts]
    vmap = {}
    for tri in TRIS_V:
        if set.intersection(*(holders[i] for i in tri)):
            vol_dropped += 1
            continue
        for i in tri:
            if i not in vmap:
                p = pts[i]
                h = 0.004
                g = Vector(((field(p + Vector((h, 0, 0)), mi)[0] - field(p - Vector((h, 0, 0)), mi)[0]),
                            (field(p + Vector((0, h, 0)), mi)[0] - field(p - Vector((0, h, 0)), mi)[0]),
                            (field(p + Vector((0, 0, h)), mi)[0] - field(p - Vector((0, 0, h)), mi)[0])))
                gn = unit(g)
                f_, m_, kk = field(p, mi)
                crease = max(0.0, min(1.0, (m_ - f_) / (VOL_K * math.log(2.0))))
                lc, rx, rz = lobes[kk]
                light = leaf_light(p, lc, rz, zb, zt, gn.z, shade_off, occ_of(shut_in(p, gn, mi, kk))) - VOL_DARK \
                    - CREASE_DARK * crease
                v = fbm.verts.new(p)
                v[fsn] = form_n_of(mi, gn, p)
                vmap[i] = (v, 1 + max(0.0, min(1.0, light)) * 14)
        f = fbm.faces.new([vmap[i][0] for i in tri])
        f.smooth = True
        for lp, i in zip(f.loops, tri):
            lp[fuv].uv = pal_uv_smooth(vmap[i][1], VOL_ROW)
        vol_tris += 1
    vol_rows.append({"mass": key, "points": len(vmap), "reach_m": round(T, 3)})

# ================================================================ end of the code copied from build_oak_ob002.py

# ---------------------------------------------------------------- OB003's two objects, appended as they are
# The trunk is kept as it is. The foliage object gives OB003's foliage limits (below) and its material and palette
# image, which OB004's foliage takes over; its mesh is then removed.
with bpy.data.libraries.load(OB003_BLEND, link=False) as (src_, dst):
    want = ["ENV003_Oak_OB003_Trunk", "ENV003_Oak_OB003_Foliage"]
    for w in want:
        if w not in src_.objects:
            raise SystemExit("oak_ob003.blend has no %s" % w)
    dst.objects = want
trunk, old_fol = dst.objects
for o in list(bpy.data.objects):          # the old parent comes along with them; it is not wanted
    if o not in (trunk, old_fol) and o.name.startswith("ENV003_Oak_OB003"):
        bpy.data.objects.remove(o)
for o in (trunk, old_fol):
    o.parent = None
    if any(abs(o.matrix_world[i][j] - (1.0 if i == j else 0.0)) > 1e-9 for i in range(4) for j in range(4)):
        raise SystemExit("%s does not have an identity transform" % o.name)
if len(trunk.data.materials) != 1 or trunk.data.materials[0].name != "oak_ob003_bark":
    raise SystemExit("OB003's trunk does not carry the single material oak_ob003_bark")
if len(old_fol.data.materials) != 1 or old_fol.data.materials[0].name != "oak_ob003_foliage":
    raise SystemExit("OB003's foliage does not carry the single material oak_ob003_foliage")
bark_mat, fol_mat = trunk.data.materials[0], old_fol.data.materials[0]
for m_, old, new in ((bark_mat, "oak_ob003_bark", "oak_ob004_bark"), (fol_mat, "oak_ob003_palette", "oak_ob004_palette")):
    imgs = [n.image for n in m_.node_tree.nodes if n.type == "TEX_IMAGE"]
    if len(imgs) != 1 or imgs[0].name != old:
        raise SystemExit("%s does not carry the single image %s" % (m_.name, old))
    imgs[0].name = new
bark_mat.name = "oak_ob004_bark"
fol_mat.name = "oak_ob004_foliage"
scene.collection.objects.link(trunk)
trunk.name = f"{NAME}_Trunk"
trunk.data.name = f"{NAME}_Trunk"
trunk_tris = sum(len(q.vertices) - 2 for q in trunk.data.polygons)
old_co = [v.co.copy() for v in old_fol.data.vertices]
OB003_FOLIAGE_TRIS = sum(len(q.vertices) - 2 for q in old_fol.data.polygons)
OB003_TOTAL_TRIS = OB003_FOLIAGE_TRIS + trunk_tris
LIM_MIN = [min(v[i] for v in old_co) for i in range(3)]
LIM_MAX = [max(v[i] for v in old_co) for i in range(3)]
GROW = 0.02                         # metres a leaf corner may stand past OB003's foliage, out or up
CELL = 0.25                         # metres: OB003's lowest and highest foliage in each plan cell of this size
SECTOR = 5.0                        # degrees: OB003's furthest foliage from the axis in each sector of this size
                                    # (the sector's own, so the outline keeps its bays)
LOW, HIGH, REACH = {}, {}, {}
for v in old_co:
    key = (math.floor(v.x / CELL), math.floor(v.y / CELL))
    LOW[key] = min(LOW.get(key, 99.0), v.z)
    HIGH[key] = max(HIGH.get(key, -99.0), v.z)
    s_ = int((math.degrees(math.atan2(v.y, v.x)) % 360) // SECTOR)
    REACH[s_] = max(REACH.get(s_, 0.0), math.hypot(v.x, v.y))
N_SECT = int(round(360 / SECTOR))
REACH_AT = [REACH.get(s_, 0.0) for s_ in range(N_SECT)]
TOP_BAND = LIM_MAX[2] - TOP_BAND_M
bpy.data.objects.remove(old_fol)


def cell_band(p):
    """OB003's lowest and highest foliage in the 3 by 3 plan cells round p (none: nothing may go there)"""
    i, j = math.floor(p.x / CELL), math.floor(p.y / CELL)
    lo = min(LOW.get((i + a, j + b), 99.0) for a in (-1, 0, 1) for b in (-1, 0, 1))
    hi = max(HIGH.get((i + a, j + b), -99.0) for a in (-1, 0, 1) for b in (-1, 0, 1))
    return lo, hi


def in_limits(corners):
    for p, *_ in corners:
        if not (LIM_MIN[0] - GROW <= p.x <= LIM_MAX[0] + GROW and LIM_MIN[1] - GROW <= p.y <= LIM_MAX[1] + GROW):
            return False
        lo, hi = cell_band(p)
        if p.z < lo or p.z > hi + GROW:
            return False
        s_ = int((math.degrees(math.atan2(p.y, p.x)) % 360) // SECTOR)
        if math.hypot(p.x, p.y) > REACH_AT[s_] + GROW:
            return False
    return True


# ---- 2. the leaves (OB004): units by dart throwing over each cushion's exposed surface, calm on the crest, turned
# below it and on the rim
LEAF_L = (env("L_LO", 0.145), env("L_HI", 0.195))   # metres, before the size factors (OB002: 0.135 to 0.180)
LEAF_W = (env("W_LO", 0.55), env("W_HI", 0.66))     # width over length of a turned leaf (OB002: 0.64 to 0.80; OP007: 0.50 to 0.62)
FOOT_W = 0.72                     # the footprint uses OB002's mean width, so the unit density starts from OB002's
TH_CALM = env("TH_CALM", 0.85)    # radians from a cushion's top: above this a leaf is calm, below it turned
LEAF_W_CALM = (env("WC_LO", 0.62), env("WC_HI", 0.74))   # width over length of a calm leaf: broader, so the crest stays covered
CALM_GAIN = env("CALM_GAIN", 1.25)  # a calm leaf's length against a turned leaf's at the same place
LEAF_L_MAX = 0.28                 # metres: no leaf longer, after every factor
LIFT_CALM = (2.0, 8.0)            # degrees a calm leaf's base rises off its cushion
CURL_CALM = (8.0, 20.0)           # and degrees its midrib turns down from base to tip
LIFT_TURN = (env("LIFT_T0", 5.0), env("LIFT_T1", 14.0))     # a turned leaf just under the crest
LIFT_RIM = (env("LIFT_R0", 10.0), env("LIFT_R1", 22.0))     # and on the rim
CURL_TURN = (env("CURL_T0", 26.0), env("CURL_T1", 46.0))
CURL_RIM = (env("CURL_R0", 44.0), env("CURL_R1", 72.0))
CUP_CALM = (0.10, 0.18)           # the sides lie this share of the width under the midrib
CUP_TURN = (0.16, 0.26)
ROLL = 10.0                       # degrees a leaf may roll about its midrib
NRM_LEAF_CALM = env("NRM_CALM", 0.22)   # share of a corner's shading normal taken from the leaf's own surface
NRM_LEAF_TURN = env("NRM_TURN", 0.38)
RIM_UNDER_TH = env("RIM_UNDER", 1.6)   # a turned leaf this far from its cushion's top or further always has an underside
DENS = env("DENS", 1.45)          # area a unit takes, as a share of its leaves' footprint (OB002's measure)
DART_K = env("DART_K", 0.60)      # two units stay this share of their two footprint radii apart (sum)
DART_TRIES = 50                   # a cushion is full after this many misses in a row
P_PAIR, P_SPRAY = env("P_PAIR", 0.46), env("P_SPRAY", 0.20)   # the rest are single leaves
P_PAIR_CALM, P_SPRAY_CALM = 0.40, 0.0    # on the crest: singles and pairs only
SPRAY_N = (3, 3, 4)               # leaves in a short spray
SPRAY_STEP = 0.42                 # a spray's leaves follow each other this share of a leaf length apart (OB002)
SPRAY_TURN = (18.0, 32.0)         # and turn this far (degrees) to alternate sides
PAIR_TURN = (14.0, 28.0)
FLOW_YAW = 22.0                   # degrees a cushion's flow turns from its bough's direction (OB002)
UNIT_YAW = 14.0                   # and a unit's from its cushion's
LEAF_YAW = 6.0                    # and a leaf's from its unit's
RIM_TURN = (0.55, 1.75)           # from this angle off a cushion's top leaves turn from the flow to run down it
UNIT_LIGHT = env("UNIT_LIGHT", 0.65)     # a leaf's light: this share is its unit's, the rest its own
FILL_PER = env("FILL_PER", 1.3)   # fill points per leaf footprint (OB002 1.6)
FILL_COVER = 0.9                  # a fill point counts as covered inside this share of a leaf's outline
OVERLAP_P, OVERLAP_LIM = 0.35, 0.72      # OB002's: leaves kept at a crease although just inside a neighbour


def bough_dir(key, c):
    """the level direction of the bough that carries a cluster; the inner masses: outward from the trunk's axis"""
    b = BRANCH.get(key)
    d = Vector((c.x, c.y, 0.0)) if b is None else (Vector(b[2]) - nodes[b[0]][0])
    d = Vector((d.x, d.y, 0.0))
    return unit(d) if d.length > 1e-6 else Vector((1, 0, 0))


def tangent(v, nn):
    t = v - nn * v.dot(nn)
    return unit(t) if t.length > 1e-6 else perp(nn)


def signed_angle(a, b, n):
    return math.atan2(n.dot(a.cross(b)), a.dot(b))


def u_of(lc, rx, rz, p):
    d = p - lc
    return unit(Vector((d.x / rx, d.y / rx, d.z / rz)))


def lerp_range(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


leaf_count = skip_inside = skip_tucked = skip_unseen = skip_beyond = skip_limits = 0
overlap_count = fill_count = softened = laid_level = laid_down_back = skip_back = 0
kind_count = {"calm": 0, "turned": 0}
unit_count = {"single": 0, "pair": 0, "spray": 0}
sil_leaves = face_leaves = 0
mass_rows = []
for mi, (key, c, R, out, lobes, shade_off) in enumerate(masses):
    inner = key.startswith("heart")
    zt = max(lc.z + rz for lc, rx, rz in lobes)
    zb = min(lc.z - rz for lc, rx, rz in lobes)
    bdir = bough_dir(key, c)
    m_leaves = 0
    m_light = []
    for k, (lc, rx, rz) in enumerate(lobes):
        rm = 0.5 * (rx + rz)
        hz = Vector((lc.x - c.x, lc.y - c.y, 0))
        pole = unit(UP + unit(hz) * POLE_OUT) if hz.length > 0.02 else UP.copy()
        e1 = perp(pole)
        e2 = pole.cross(e1).normalized()
        lscale = srng.uniform(0.88, 1.12)      # cushions differ in leaf size
        space = INNER_SPACE if inner else 1.0
        flow = unit(bdir + unit(hz) * 0.6) if hz.length > 0.02 else bdir
        flow = unit(rotate(flow, UP, math.radians(srng.uniform(-FLOW_YAW, FLOW_YAW))))

        def u_at(th, ph):
            return unit(pole * math.cos(th) + (e1 * math.cos(ph) + e2 * math.sin(ph)) * math.sin(th))

        def size_at(th, q):
            sw = outline_w(q)
            return lscale * (SIZE_CREST + (SIZE_RIM - SIZE_CREST) * min(1.0, th / TH_MAX)) \
                * (SIZE_FACE + (SIZE_SIL - SIZE_FACE) * sw)

        def foot(th, q):
            Lr = 0.5 * (LEAF_L[0] + LEAF_L[1]) * size_at(th, q)
            return STEP * Lr * SPACE * Lr * FOOT_W * space * DENS

        placed = []      # this cushion's leaves: (centre, axis, side, length, width), for the fill

        def main_dir(u, th, nn, yaw):
            """the bough's flow (turned by up to yaw degrees), turning towards straight down the cushion near its rim"""
            fl = tangent(rotate(flow, UP, math.radians(srng.uniform(-yaw, yaw))), nn)
            axr = pole.cross(u)
            if axr.length < 1e-6:
                return fl
            axr.normalize()
            ua, ub = rotate(u, axr, -0.04), rotate(u, axr, 0.04)
            if ub.dot(pole) > ua.dot(pole):
                ua, ub = ub, ua
            dh = tangent(lobe_pt(lc, rx, rz, out, ub) - lobe_pt(lc, rx, rz, out, ua), nn)
            w = smoothstep((th - RIM_TURN[0]) / (RIM_TURN[1] - RIM_TURN[0]))
            return unit(rotate(fl, nn, signed_angle(fl, dh, nn) * w))

        def unit_light(q, nn, kk):
            """one light value for a whole unit, taken at its centre, with one draw of jitter (OB002's light)"""
            gz = unit(nn * 0.8 + UP * 0.2).z
            return leaf_light(q, lc, rz, zb, zt, gz, shade_off, occ_of(shut_in(q, nn, mi, kk))) \
                + srng.uniform(-JITTER, JITTER)

        def emit(p, d_, L, turn, j, ulight, fill=False):
            """one leaf with its base over p, pointing along d_ turned by turn degrees; OB002's tests"""
            global leaf_count, m_leaves, overlap_count, fill_count, softened, under_count, sil_leaves, face_leaves
            global skip_inside, skip_tucked, skip_unseen, skip_beyond, skip_limits, laid_level, laid_down_back, skip_back
            ul = u_of(lc, rx, rz, p)
            tj = math.acos(max(-1.0, min(1.0, ul.dot(pole))))
            if tj > TH_MAX + 0.15:
                skip_beyond += 1
                return False
            q0 = lobe_pt(lc, rx, rz, out, ul)
            nl = unit(Vector((ul.x / rx, ul.y / rx, ul.z / rz)))
            calm = tj < TH_CALM
            L = min(L, LEAF_L_MAX)
            W = L * srng.uniform(*(LEAF_W_CALM if calm else LEAF_W))
            rim = smoothstep((tj - TH_CALM) / (1.75 - TH_CALM))
            if calm:
                lift = math.radians(srng.uniform(*LIFT_CALM))
                curl = math.radians(srng.uniform(*CURL_CALM))
                cup = srng.uniform(*CUP_CALM)
            else:
                lift = math.radians(srng.uniform(*lerp_range(LIFT_TURN, LIFT_RIM, rim)))
                curl = math.radians(srng.uniform(*lerp_range(CURL_TURN, CURL_RIM, rim)))
                cup = srng.uniform(*CUP_TURN)
            roll = math.radians(srng.uniform(-ROLL, ROLL))
            ov_draw = srng.random()
            lean = math.radians(turn + srng.uniform(-LEAF_YAW, LEAF_YAW))
            overlap = False
            if inside_other(q0, mi, k):
                if not inner and not fill and ov_draw < OVERLAP_P and not inside_other(q0, mi, k, OVERLAP_LIM):
                    overlap = True
                else:
                    skip_inside += 1
                    return False
            parts = shut_in(q0, nl, mi, k)
            if not overlap and parts[0] >= TUCK_SKIP:
                skip_tucked += 1
                return False
            grav = smoothstep((tj - 1.2) / 1.0)      # OB002's rim weight for the pull towards straight down
            ax0 = rotate(tangent(d_, nl), nl, lean)
            ax = unit(ax0 - UP * (GRAV * grav))
            if not seen((q0 + ax * L + nl * 0.03) if overlap else (q0 + nl * 0.03), mi, k):
                skip_unseen += 1
                return False
            geo_n = unit(nl * 0.8 + UP * 0.2)
            swell = 1.0 + 0.035 * (1 - min(1.0, tj / TH_MAX)) + 0.006 * j + (0.02 if overlap else 0.0)
            base = lobe_pt(lc, rx, rz, out, ul, swell)
            ribs = RIB_CALM if calm else RIB_TURNED
            corners = leaf_geom(base, ax, geo_n, L, W, lift, curl, cup, roll, ribs)
            if not in_limits(corners):     # near the limits a leaf lies down on its cushion, or is left out
                corners = leaf_geom(base, ax, geo_n, L, W, 0.3 * lift, 0.5 * curl, cup, roll, ribs)
                if not in_limits(corners):
                    skip_limits += 1
                    return False
                softened += 1
            tops = TOP_CALM if calm else TOP_TURNED
            if corners[8][0].z > TOP_BAND and back_seen(corners, tops, mi, k):
                # a leaf near the crown's top whose back shows against the sky: lay it down on its cushion, else turn
                # it towards level as well, else leave it out
                c2 = leaf_geom(base, ax, geo_n, L, W, 0.3 * lift, 0.3 * curl, cup, roll, ribs)
                if in_limits(c2) and not back_seen(c2, tops, mi, k):
                    corners = c2
                    laid_down_back += 1
                else:
                    g2 = unit(geo_n * (1 - BACK_LEVEL) + UP * BACK_LEVEL)
                    rot = geo_n.rotation_difference(g2)
                    c2 = leaf_geom(base, rot @ ax, g2, L, W, 0.3 * lift, 0.3 * curl, cup, roll, ribs)
                    if in_limits(c2) and not back_seen(c2, tops, mi, k):
                        corners, geo_n, ax = c2, g2, rot @ ax
                        laid_level += 1
                    else:
                        skip_back += 1
                        return False
            mid = corners[8][0]
            own = leaf_light(mid, lc, rz, zb, zt, geo_n.z, shade_off, occ_of(parts) * (0.5 if overlap else 1.0))
            light = UNIT_LIGHT * ulight + (1 - UNIT_LIGHT) * own
            light = max(0.0, min(1.0, light))
            col = 1 + light * 14
            m_light.append(light)
            fn_ = unit(geo_n - ax * geo_n.dot(ax))
            under = (tj > UNDER_TH and math.degrees(math.asin(max(-1.0, min(1.0, fn_.z)))) < UNDER_EL) \
                or (not calm and tj > RIM_UNDER_TH)
            shade = unit(form_n_of(mi, nl, q0) * NRM_FORM + geo_n * (1 - NRM_FORM))     # OB002's leaf normal
            add_leaf(corners, tops, col, max(0.0, col - 0.5), shade,
                     NRM_LEAF_CALM if calm else NRM_LEAF_TURN, under)
            placed.append((q0 + ax0 * (0.5 * L), ax0, unit(nl.cross(ax0)), L, W))
            leaf_count += 1
            m_leaves += 1
            kind_count["calm" if calm else "turned"] += 1
            overlap_count += overlap
            fill_count += fill
            under_count += under
            if outline_w(q0) > 0.5:
                sil_leaves += 1
            else:
                face_leaves += 1
            return True

        # the units: random points over the band, each kept only if it lies clear of the units kept before it
        S = 2 * math.pi * rm * rm
        A_max = S * (1 - math.cos(TH_MAX))
        units, misses = [], 0
        while misses < DART_TRIES:
            th = math.acos(max(-1.0, min(1.0, 1 - srng.random() * A_max / S)))
            ph = srng.uniform(0, 2 * math.pi)
            r_ = srng.random()
            pp, ps = (P_PAIR_CALM, P_SPRAY_CALM) if th < TH_CALM else (P_PAIR, P_SPRAY)
            kind = "spray" if r_ < ps else ("pair" if r_ < ps + pp else "single")
            n_ = {"single": 1, "pair": 2}.get(kind) or srng.choice(SPRAY_N)
            u = u_at(th, ph)
            q = lobe_pt(lc, rx, rz, out, u)
            rad = DART_K * math.sqrt(foot(th, q) * n_ / math.pi)
            if any((q - q2).length < rad + r2 for q2, r2, *_ in units):
                misses += 1
                continue
            misses = 0
            units.append((q, rad, th, u, kind, n_))
        units.sort(key=lambda t: t[2])
        for q, rad, th, u, kind, n_ in units:
            L0 = srng.uniform(*LEAF_L) * size_at(th, q) * (CALM_GAIN if th < TH_CALM else 1.0)
            W0 = L0 * 0.5 * (LEAF_W[0] + LEAF_W[1])
            if kind == "single":
                parts_ = [(0.0, 0.0, 0.0, 1.0)]
            elif kind == "pair":       # uneven and overlapping: the second leaf smaller, ahead and to the other side
                s = srng.choice((-1, 1))
                a = srng.uniform(*PAIR_TURN)
                parts_ = [(-0.12 * L0, 0.22 * W0 * s, a * s, 1.0),
                          (0.10 * L0, -0.20 * W0 * s, -a * s * srng.uniform(0.6, 1.2), srng.uniform(0.74, 0.92))]
            else:
                s = srng.choice((-1, 1))
                parts_ = []
                for j in range(n_ - 1):
                    parts_.append((-0.50 * L0 + j * SPRAY_STEP * L0, 0.16 * W0 * s, s * srng.uniform(*SPRAY_TURN),
                                   0.80 + 0.20 * j / (n_ - 1) + srng.uniform(-0.04, 0.04)))
                    s = -s
                parts_.append((-0.50 * L0 + (n_ - 1) * SPRAY_STEP * L0, 0.0, srng.uniform(-8.0, 8.0),
                               srng.uniform(1.00, 1.08)))
            unit_count[kind] += 1
            nn = unit(Vector((u.x / rx, u.y / rx, u.z / rz)))
            d_ = main_dir(u, th, nn, UNIT_YAW)
            across = unit(nn.cross(d_))
            ul_ = unit_light(q, nn, k)
            for j, (along, acr, turn, smul) in enumerate(parts_):
                emit(q + d_ * along + across * acr, d_, L0 * smul * srng.uniform(0.94, 1.06), turn, j, ul_)
        # the fill: random points over the band; where no leaf of this cushion covers one, a single leaf is laid
        # with its middle over it, so the volume does not show bare between the units
        n_fill = int(FILL_PER * A_max / (foot(0.5 * TH_MAX, lobe_pt(lc, rx, rz, out, u_at(0.5 * TH_MAX, 0.0))) / DENS))
        for i in range(n_fill):
            th = math.acos(max(-1.0, min(1.0, 1 - srng.random() * A_max / S)))
            u = u_at(th, srng.uniform(0, 2 * math.pi))
            q = lobe_pt(lc, rx, rz, out, u)
            if inside_other(q, mi, k):
                continue
            hit = False
            for cen, ax0, sd, L_, W_ in placed:
                v = q - cen
                if v.length < 0.6 * L_ and (v.dot(ax0) / (0.5 * L_ * FILL_COVER)) ** 2 + (v.dot(sd) / (0.5 * W_ * FILL_COVER)) ** 2 < 1:
                    hit = True
                    break
            if hit:
                continue
            nn = unit(Vector((u.x / rx, u.y / rx, u.z / rz)))
            d_ = main_dir(u, th, nn, UNIT_YAW)
            L = srng.uniform(*LEAF_L) * size_at(th, q) * (CALM_GAIN if th < TH_CALM else 1.0)
            emit(q - d_ * (0.5 * L), d_, L, 0.0, 0, unit_light(q, nn, k), True)
    mass_rows.append({"mass": key, "radius_m": R, "lobes": len(lobes), "leaves": m_leaves,
                      "mean_light": round(sum(m_light) / max(1, len(m_light)), 4),
                      "azimuth_deg": round(math.degrees(math.atan2(c.y, c.x)) % 360, 1),
                      "bough_direction_xy": [round(bdir.x, 3), round(bdir.y, 3)],
                      "top_m": round(zt, 3), "bottom_m": round(zb, 3)})


fme = bpy.data.meshes.new(f"{NAME}_Foliage")
fbm.to_mesh(fme)
fbm.free()
# Shading normals: every leaf is shaded mostly as a piece of its cluster's form
sn_attr = fme.attributes["shade_n"]
shade_n = [tuple(d.vector) for d in sn_attr.data]
fme.attributes.remove(sn_attr)
fme.use_auto_smooth = True
fme.normals_split_custom_set_from_vertices(shade_n)
foliage = bpy.data.objects.new(f"{NAME}_Foliage", fme)
scene.collection.objects.link(foliage)


# ---------------------------------------------------------------- foliage material and palette: OB003's, taken over
foliage.data.materials.append(fol_mat)
pal_img = [n.image for n in fol_mat.node_tree.nodes if n.type == "TEX_IMAGE"][0]
if tuple(pal_img.size) != (PAL_W, PAL_H):
    raise SystemExit("OB003's palette is not %d by %d" % (PAL_W, PAL_H))
px = list(pal_img.pixels)
hex8 = lambda c: "%02X%02X%02X" % tuple(int(round(max(0.0, min(1.0, v)) * 255)) for v in c)
PAL_ROWS = [[hex8(px[(y * PAL_W + x) * 4:(y * PAL_W + x) * 4 + 3]) for x in range(PAL_W)] for y in range(PAL_H)]

root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
for o in (trunk, foliage):
    o.parent = root

tri = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons)
if tri(foliage) > OB003_FOLIAGE_TRIS:
    raise SystemExit("OVER BUDGET: %d foliage triangles against OB003's %d (leaves %d, kinds %s, undersides %d, "
                     "volume %d, units %s, fill %d)" % (tri(foliage), OB003_FOLIAGE_TRIS, leaf_count, kind_count,
                                                        under_count, vol_tris, unit_count, fill_count))
# ---------------------------------------------------------------- save
bpy.context.preferences.filepaths.save_version = 0      # no .blend1 beside the file
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, STEM + ".blend"), compress=True)

allv = [v.co for o in (trunk, foliage) for v in o.data.vertices]
mn = [min(v[i] for v in allv) for i in range(3)]
mx = [max(v[i] for v in allv) for i in range(3)]
fv = [v.co for v in foliage.data.vertices]
A_NAT = math.radians(39.8)
nat = [(v.z * math.cos(A_NAT) + v.y * math.sin(A_NAT)) * 112.5 for v in fv]
with open(OB003_BLEND, "rb") as fh:
    blend_sha = hashlib.sha256(fh.read()).hexdigest()
info = {"version": VER, "seed": SEED,
        "from": {"file": os.path.basename(OB003_BLEND), "sha256": blend_sha, "trunk_object": "ENV003_Oak_OB003_Trunk",
                 "trunk_triangles": trunk_tris, "foliage_triangles": OB003_FOLIAGE_TRIS,
                 "total_triangles": OB003_TOTAL_TRIS, "foliage_bounds_min_m": [round(v, 4) for v in LIM_MIN],
                 "foliage_bounds_max_m": [round(v, 4) for v in LIM_MAX]},
        "native_px_above_pivot": [round(min(nat), 1), round(max(nat), 1)],
        "foliage_bounds_min_m": [round(min(v[i] for v in fv), 4) for i in range(3)],
        "foliage_bounds_max_m": [round(max(v[i] for v in fv), 4) for i in range(3)],
        "foliage_lowest_m": round(min(v.z for v in fv), 4),
        "leaves": leaf_count, "leaf_kinds": kind_count, "leaves_with_underside": under_count,
        "leaf_tris": leaf_tri_count, "leaf_tris_each": LEAF_TRIS,
        "leaves_on_outline": sil_leaves, "leaves_on_face": face_leaves,
        "units": unit_count, "fill_leaves": fill_count, "overlap_leaves": overlap_count,
        "leaves_laid_down_near_the_limits": softened,
        "leaves_laid_down_to_hide_their_back": laid_down_back,
        "leaves_laid_level_to_hide_their_back": laid_level,
        "leaves_left_out": {"inside_another_lobe": skip_inside, "tucked_in": skip_tucked, "unseen": skip_unseen,
                            "beyond_the_band": skip_beyond, "past_the_limits": skip_limits,
                            "back_against_the_sky": skip_back},
        "volume_tris": vol_tris, "volume_tris_dropped_inside_other_clusters": vol_dropped, "volumes": vol_rows,
        "masses": mass_rows, "lobes": len(all_lobes), "twigs": len(twigs),
        "trunk_tris": tri(trunk), "foliage_tris": tri(foliage), "triangles": tri(trunk) + tri(foliage),
        "bounds_min_m": [round(v, 4) for v in mn], "bounds_max_m": [round(v, 4) for v in mx],
        "size_m": [round(b - a, 4) for a, b in zip(mn, mx)],
        "params": {"leaf_len_m": LEAF_L, "leaf_width_over_length": LEAF_W, "outline": OUTLINE6,
                   "midrib_turned": RIB_TURNED, "midrib_calm": RIB_CALM, "calm_below_rad": TH_CALM, "calm_width_over_length": LEAF_W_CALM, "calm_length_gain": CALM_GAIN,
                   "lift_calm_deg": LIFT_CALM, "curl_calm_deg": CURL_CALM, "lift_turned_deg": LIFT_TURN,
                   "lift_rim_deg": LIFT_RIM, "curl_turned_deg": CURL_TURN, "curl_rim_deg": CURL_RIM,
                   "curl_power": CURL_POW, "cup_calm": CUP_CALM, "cup_turned": CUP_TURN, "rib_raise": RIB_RAISE,
                   "roll_deg": ROLL, "normal_leaf_calm": NRM_LEAF_CALM, "normal_leaf_turned": NRM_LEAF_TURN,
                   "underside_below_deg": UNDER_EL, "underside_from_rad": UNDER_TH,
                   "underside_turned_from_rad": RIM_UNDER_TH, "size_outline": SIZE_SIL, "size_face": SIZE_FACE,
                   "outline_elevation_deg": SIL_EL, "size_crest": SIZE_CREST, "size_rim": SIZE_RIM, "step": STEP,
                   "space": SPACE, "theta_max": TH_MAX, "density": DENS, "footprint_width": FOOT_W,
                   "dart_k": DART_K, "dart_tries": DART_TRIES, "p_pair": P_PAIR, "p_spray": P_SPRAY,
                   "p_pair_calm": P_PAIR_CALM, "p_spray_calm": P_SPRAY_CALM, "spray_leaves": SPRAY_N,
                   "spray_step": SPRAY_STEP, "spray_turn_deg": SPRAY_TURN, "pair_turn_deg": PAIR_TURN,
                   "flow_yaw_deg": FLOW_YAW, "unit_yaw_deg": UNIT_YAW, "leaf_yaw_deg": LEAF_YAW,
                   "rim_turn": RIM_TURN, "unit_light": UNIT_LIGHT, "fill_per_footprint": FILL_PER,
                   "fill_cover": FILL_COVER, "overlap_p": OVERLAP_P, "overlap_lim": OVERLAP_LIM, "gravity": GRAV,
                   "tuck_skip": TUCK_SKIP, "inner_space": INNER_SPACE, "pole_out": POLE_OUT,
                   "seen_shrink": SEEN_SHRINK, "back_level": BACK_LEVEL, "back_top_band_m": TOP_BAND_M, "back_own_shrink": OWN_SHRINK,
                   "back_dirs_deg": {"down": 39.8, "yaws": 16}, "seen_dirs": [[round(c, 3) for c in d] for d in SEEN_DIRS],
                   "limit_grow_m": GROW, "limit_cell_m": CELL, "limit_sector_deg": SECTOR,
                   "volume_depth": VOL_DEPTH, "volume_blend_m": VOL_K, "volume_subdivisions": VOL_SUB,
                   "volume_dark": VOL_DARK, "crease_dark": CREASE_DARK, "volume_row": VOL_ROW},
        "palette_rows_hex": PAL_ROWS,
        "look": {"mid": LOOK_MID, "up": LOOK_UP, "down": LOOK_DN, "cluster": LOOK_CLUSTER, "puff": LOOK_PUFF,
                 "face": LOOK_FACE, "crest_pow": CREST_POW, "side_gain": 0.0, "tuck": TUCK,
                 "crown_rise": CROWN_RISE, "jitter": JITTER, "normal_form": NRM_FORM, "normal_mass": NRM_MASS}}
print("BUILD_INFO", json.dumps({k: v for k, v in info.items() if k not in ("palette_rows_hex", "masses", "volumes", "params", "look")}))
with open(os.path.join(OUT, STEM + "_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
