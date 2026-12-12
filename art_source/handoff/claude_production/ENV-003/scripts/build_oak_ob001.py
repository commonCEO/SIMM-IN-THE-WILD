"""ENV-003 oak builder, OB001 (Fable): one reusable, lighter background oak.
Answers Codex's dispatch at e0a3a98 (after its native review of OP002). The 16 background slots hold BK001 at
154,860 triangles each; this is one shared mesh of about a quarter of that, built with OP002's method. OP002,
BK001 and every other asset stay as they are; this is a new file with new geometry.
Deterministic: the same seed and parameters give the same mesh.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_oak_ob001.py -- <out_dir> [seed] [silhouette]
  blender -t 1 -b <out_dir>/oak_ob001.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/oak_ob001.glb

What the dispatch asked and how this builder answers it:
  any yaw    The slots turn and scale the tree, so nothing here knows a sun side or a camera side. A leaf's
             authored light follows its height on its cluster and on its puff, its height in the crown and how
             far it is tucked under other puffs (leaf_light, occluded). OP002's lighter left side is gone, and
             the crown has no open front: its lower ring has six clusters all round.
  lighter    A leaf lying on its puff is 3 triangles, top side only; a leaf that stands out from the puff (about a
             third of them) gets an underside as well, 6 triangles. OP002's leaf is 12. No leaves are laid on
             the undersides of puffs past 143 degrees from the top, which the playing camera cannot see.
  crown      Narrower than BK001 (4.06 m): a lower ring of six clusters at unequal heights, two that step up
             from it, an upper tier of four and a top, with three dark inner masses behind the gaps. Every
             cluster's ring of puffs is tilted, lower on the outside, so the clusters lie on one dome. Small
             leaves of OP002's size in rounded puffs.
  light      Broad and soft: a leaf is shaded with a normal that leans towards its puff's and its cluster's, and
             the palette's upper stops are darker and less yellow than OP002's, so the hero oak stays the
             lightest tree.
  trunk      One trunk on the pivot with a continuous flare: the wood widens into the ground all round, with
             seven low roots that lie on the ground as the ridges of that flare. Two forks, one above the other,
             and a leader.
  bark       OP002's warm grain at about half its contrast, a little darker.
Colours are written into the images as sRGB values (see make_image).
With the third argument "silhouette" only the lobes are built, at full radius, for the clay silhouette study.

Builds, in Blender Z-up metres, pivot on the ground under the trunk's foot:
  ENV003_Oak_OB001            identity root empty
    ENV003_Oak_OB001_Trunk     material oak_ob001_bark
    ENV003_Oak_OB001_Foliage   material oak_ob001_foliage
Writes oak_ob001.blend and oak_ob001_build_info.json into <out_dir> (oak_ob001_silhouette.* in silhouette mode).
"""
import bpy, bmesh, math, random, sys, os, json
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
SEED = int(argv[1]) if len(argv) > 1 else 1
SIL = len(argv) > 2 and argv[2] == "silhouette"
VER = "OB001"
NAME = f"ENV003_Oak_{VER}"
STEM = "oak_ob001" + ("_silhouette" if SIL else "")
os.makedirs(OUT, exist_ok=True)
rng = random.Random(SEED)
UP = Vector((0, 0, 1))


def env(name, default):
    """a trial value from the environment; the delivered files are built with the defaults"""
    return type(default)(os.environ.get("OB001_" + name, default))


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

# ---------------------------------------------------------------- foliage: sprays of small leaves on rounded puffs
PAL_W, PAL_H = 16, 8
fbm = bmesh.new()
fuv = fbm.loops.layers.uv.new("UVMap")
fsn = fbm.verts.layers.float_vector.new("shade_n")     # shading normal of every vertex, applied after meshing


def pal_uv(col, row):
    col = max(0, min(PAL_W - 1, int(col)))
    row = max(0, min(PAL_H - 1, int(row)))
    return ((col + 0.5) / PAL_W, (row + 0.5) / PAL_H)


# Leaf: cupped, five-point outline with a blunt tip, a fan of 3 triangles from the base. A leaf that lies on its
# puff has a top side only: its underside faces the puff's closed core. A leaf that stands out from the puff gets
# an underside of 3 more triangles, wound to face away, because the camera can see it from below.
OUTLINE = [(0.0, 0.0), (0.30, 0.50), (0.92, 0.32), (0.92, -0.32), (0.30, -0.50)]
LEAF_TRIS = (3, 6)
leaf_tri_count = 0


def add_leaf(base, axis, nrm, L, W, col, under_col, lobe_n, under):
    global leaf_tri_count
    axis = unit(axis)
    shade = unit(lobe_n * NRM_LOBE + unit(nrm) * (1 - NRM_LOBE))
    nrm = unit(nrm - axis * nrm.dot(axis))
    side = axis.cross(nrm).normalized()
    cup = 0.18 * W
    vs = []
    for x, y in OUTLINE:
        p = base + axis * (x * L) + side * (y * W) - nrm * (cup * (abs(y) / 0.40) ** 1.4) - nrm * (0.08 * L * x * x)
        vs.append((fbm.verts.new(p), x))
        vs[-1][0][fsn] = shade
    # the underside is a fan from another corner, the other way round: it shares no triangle with the top
    for tris, c_ in (((0, 1, 2), (0, 2, 3), (0, 3, 4)), col), (((1, 0, 4), (1, 4, 3), (1, 3, 2)), under_col):
        if c_ is under_col and not under:
            break
        for tri in tris:
            f = fbm.faces.new([vs[t][0] for t in tri])
            f.smooth = True
            leaf_tri_count += 1
            for lp, t in zip(f.loops, tri):
                lp[fuv].uv = pal_uv(c_, vs[t][1] * (PAL_H - 1) + 0.2)


LEAF_L = (0.120, 0.155)   # leaf length in metres, OP002's
LEAF_W = (0.66, 0.80)     # width over length
FEATHER = 0.34            # share of leaves that stand out from the puff, feathering the outline; these get an underside
SPRAY_N = (3, 5)          # leaves per spray
COVER = env("COVER", 1.00)                  # spray leaf area laid per unit of exposed lobe area
CORE_DARK = 0.10          # the core's light sits this far under a leaf's at the same place
CORE_DEPTH = 1.0 if SIL else 0.72   # each lobe has a closed core at this share of its radius, so no view passes through a mass
TOP_BIAS = 1.35           # spray starts crowd towards each lobe's top, which the camera sees most
STEP = 0.60               # a spray's next leaf starts this share of a leaf length further down
RIM = env("RIM", 2.50)                     # lowest polar angle a leaf may lie at (rad from the top): 143 degrees
CAP_MIN = 2.20            # sprays start only above this polar angle
LOOK_MID, LOOK_UP, LOOK_DN = env("MID", 0.56), env("UP", 0.48), env("DN", 0.36)
LOOK_CLUSTER, LOOK_PUFF, LOOK_FACE = 0.40, 0.36, 0.06   # what a leaf's light follows: height on its cluster, on its puff, its facing
CREST_POW = 1.10          # above the middle the light rises slowly at first, so only the crests reach the light stops
TUCK = env("TUCK", 0.34)                   # a leaf that is fully occluded is this much darker
NRM_LOBE = 0.70           # a leaf's shading normal: this share of its form's normal, the rest the leaf's facing
NRM_MASS = 0.40           # the form's normal: this share of the whole cluster's normal, the rest the puff's own
CROWN_RISE = env("RISE", 0.16)             # the crown's own light: this much darker at its lowest leaf and lighter at its highest
FILL_R = env("FILL_R", 0.44)               # a leaf counts as covering the lobe within this share of its length round its centre
FILL_CELL = 0.0020        # square metres of lobe surface per point tested by the fill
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


def sphere_dirs(n, off, bias=1.0):
    """n directions spread evenly over the sphere; bias above 1 crowds them towards the top"""
    ga = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        zz = 1 - 2 * ((i + 0.5) / n) ** bias
        rr = math.sqrt(max(0.0, 1 - zz * zz))
        th = ga * i + off
        yield Vector((rr * math.cos(th), rr * math.sin(th), zz))


def lobe_pt(lc, rx, rz, out, u, depth=1.0):
    outw = Vector((u.x, u.y, 0)).dot(out)
    droop = 0.30 * rx * max(0.0, outw) * (0.6 - 0.4 * u.z)
    return lc + Vector((u.x * rx, u.y * rx, u.z * rz)) * depth - UP * droop


def polar_dir(th, ph):
    return Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))


def occluded(q, nn, mi, k):
    """0 to 1: how far a point of a puff's surface is shut in by other puffs. Seven points are tested: four near
    the surface (a leaf tucked between two puffs or under one, 0.6 of the weight) and three further up and out
    (a puff that stands under the rest of the crown, 0.4). No point depends on a side of the tree."""
    near = (q + nn * 0.10, q + nn * 0.22, q + UP * 0.16, q + UP * 0.32 + nn * 0.10)
    far = (q + UP * 0.55 + nn * 0.10, q + UP * 0.90 + nn * 0.20, q + nn * 0.50 + UP * 0.25)
    return (0.6 * sum(1 for p_ in near if inside_other(p_, mi, k, 1.0)) / 4.0
            + 0.4 * sum(1 for p_ in far if inside_other(p_, mi, k, 1.0)) / 3.0)


def leaf_light(q, lc, rz, zb, zt, facing, off=0.0, occ=0.0):
    """authored light, 0 to 1. A leaf is light where it sits high on its cluster and on its own puff and high in
    the crown, and darker where other puffs shut it in. No term knows a compass direction: the tree is turned
    freely in its slots."""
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
leaf_mean_area = (0.5 * (LEAF_L[0] + LEAF_L[1])) ** 2 * 0.5 * (LEAF_W[0] + LEAF_W[1]) * 0.62   # L x W x outline fill, as OP002 counts it
leaf_count = core_tris = spray_count = fill_count = feather_count = 0
core_pieces = {True: 0, False: 0}      # pieces of lobe cores with 30 triangles or more, and with fewer
mass_rows = []
for mi, (key, c, R, out, lobes, shade_off) in enumerate(masses):
    zt = max(lc.z + rz for lc, rx, rz in lobes)
    zb = min(lc.z - rz for lc, rx, rz in lobes)
    m_leaves = 0
    mleaf = []    # (centre, length) of every leaf laid on this mass
    flat_m = MASS[key][2]

    def form_n(nn, q, c=c, R=R, flat_m=flat_m):
        """the normal a leaf is shaded with before its own facing is mixed in: the puff's normal leaning towards
        the whole cluster's, so a cluster shades as one rounded form and its puffs as soft swellings on it"""
        d = q - c
        return unit(nn * (1 - NRM_MASS) + unit(Vector((d.x / R, d.y / R, d.z / (R * flat_m)))) * NRM_MASS)

    for k, (lc, rx, rz) in enumerate(lobes):
        rm = 0.5 * (rx + rz)
        dirs = list(sphere_dirs(240, srng.random() * 2 * math.pi))
        exp = [u for u in dirs if math.acos(max(-1, min(1, u.z))) < RIM and
               not inside_other(lobe_pt(lc, rx, rz, out, u), mi, k)]
        p_ = 1.6
        area = 4 * math.pi * ((rx ** (2 * p_) + 2 * (rx * rz) ** p_) / 3) ** (1 / p_) * len(exp) / len(dirs)
        n_out = max(6, round(COVER * area / leaf_mean_area))
        # closed core: a faceted ball inside the lobe, painted like the leaves over it and a little darker, so the
        # view between leaves ends on more foliage colour and never passes through a mass
        ico = bmesh.ops.create_icosphere(fbm, subdivisions=2, radius=1.0)["verts"]
        cfaces = {f for v in ico for f in v.link_faces}
        for v in ico:
            u_ = unit(v.co)
            v.co = lobe_pt(lc, rx, rz, out, u_, CORE_DEPTH * (1 + srng.uniform(-0.09, 0.09)))
            v[fsn] = form_n(unit(Vector((u_.x / rx, u_.y / rx, u_.z / rz))), v.co)
        drop = []
        for f in sorted(cfaces, key=lambda f: f.index):
            if all(inside_other(v.co, mi, k, CORE_DEPTH ** 2 * 0.90) for v in f.verts):
                drop.append(f)
                continue
            fc = f.calc_center_median()
            light = leaf_light(fc, lc, rz, zb, zt, 0.3, shade_off, 0.5) - CORE_DARK + srng.uniform(-0.04, 0.04)
            for lp in f.loops:
                lp[fuv].uv = pal_uv(1 + max(0.0, min(1.0, light)) * 14, 2)
            f.smooth = True
            core_tris += 1
        bmesh.ops.delete(fbm, geom=drop, context="FACES")
        # the neighbours can cut a core into pieces; the pieces are counted (joined through shared vertices), so
        # that a count of the foliage's islands in the GLB can be tied to this build
        left, done = [f for f in cfaces if f.is_valid], set()
        for f0 in left:
            if f0 in done:
                continue
            piece, todo = 0, [f0]
            done.add(f0)
            while todo:
                f_ = todo.pop()
                piece += 1
                for v_ in f_.verts:
                    for g_ in v_.link_faces:
                        if g_ not in done:
                            done.add(g_)
                            todo.append(g_)
            core_pieces[piece >= 30] += 1
        nleaf = 0 if SIL else n_out
        placed = 0
        starts = [u for u in sphere_dirs(max(6, round(nleaf / 4.4)), srng.random() * 2 * math.pi, TOP_BIAS)
                  if math.acos(max(-1, min(1, u.z))) < CAP_MIN]
        srng.shuffle(starts)
        starts = [polar_dir(0.15, srng.uniform(0, 6.283))] + starts   # one spray starts at the pole
        si = 0
        while placed < nleaf and starts:
            u0 = starts[si % len(starts)]
            si += 1
            if si > 6 * len(starts):
                break
            th = math.acos(max(-1, min(1, u0.z))) + srng.uniform(-0.08, 0.08)
            ph = math.atan2(u0.y, u0.x) + srng.uniform(-0.25, 0.25)
            if inside_other(lobe_pt(lc, rx, rz, out, polar_dir(th, ph)), mi, k):
                continue
            m = srng.randint(*SPRAY_N)
            twist = srng.uniform(-0.9, 0.9)
            side0 = 1 if srng.random() < 0.5 else -1
            spray_count += 1
            for j in range(m):
                if placed >= nleaf or th > RIM:
                    break
                L = srng.uniform(*LEAF_L) * (0.86 + 0.20 * math.sin(math.pi * (j + 0.5) / m))
                u = polar_dir(th, ph)
                swell = 1.0 + 0.05 * j / max(1, m - 1) + srng.uniform(-0.03, 0.05)
                q = lobe_pt(lc, rx, rz, out, u, swell)
                if inside_other(q, mi, k):
                    break
                nn = unit(Vector((u.x / rx, u.y / rx, u.z / rz)))
                tdn = unit(polar_dir(th + 0.05, ph) - polar_dir(th - 0.05, ph))
                tdn = unit(tdn - nn * tdn.dot(nn)) if tdn.length > 1e-6 else perp(nn)
                sd = side0 * (1 if j % 2 == 0 else -1)
                ax = rotate(tdn, nn, sd * math.radians(srng.uniform(10, 45)))
                out_ = srng.random() < FEATHER
                ax = unit(ax + nn * (srng.uniform(0.30, 0.65) if out_ else srng.uniform(0.03, 0.14)))
                fn = unit(nn * 0.62 + UP * 0.38 + Vector((srng.gauss(0, 0.07), srng.gauss(0, 0.07), srng.gauss(0, 0.04))))
                base = q - ax * (0.30 * L) + unit(ax.cross(nn)) * (sd * 0.12 * L)
                # authored light: height on the whole mass (crest over underside), with each lump's own top
                # a little lighter, and a small rise with height in the crown
                light = leaf_light(q, lc, rz, zb, zt, fn.z, shade_off, occluded(q, nn, mi, k)) + srng.uniform(-0.05, 0.05)
                light = max(0.0, min(1.0, light))
                col = 1 + light * 14
                add_leaf(base, ax, fn, L, L * srng.uniform(*LEAF_W), col, max(0.0, col - 0.5), form_n(nn, q), out_)
                feather_count += out_
                mleaf.append((base + ax * (0.50 * L), L))
                placed += 1
                m_leaves += 1
                leaf_count += 1
                th += (STEP * L) / rm * srng.uniform(0.85, 1.1)
                ph += twist * (STEP * L) / (rm * max(0.35, math.sin(th)))
    # Fill: the sprays leave bare patches, where the smooth core would show. Points are tested all over each
    # lobe's exposed surface, and wherever no leaf of this mass lies over a point, one more hanging leaf is laid
    # there, a little under the sprays.
    m_fill = 0
    for k, (lc, rx, rz) in enumerate(lobes):
        rm = 0.5 * (rx + rz)
        reach = max(rx, rz) * 1.2 + 0.15
        near = [(cc, L) for cc, L in mleaf if (cc - lc).length < reach]
        ns = max(80, min(700, round(4 * math.pi * rm * rm / FILL_CELL)))
        for u in sphere_dirs(ns, srng.random() * 2 * math.pi):
            th = math.acos(max(-1, min(1, u.z)))
            if th > RIM or SIL:
                continue
            p = lobe_pt(lc, rx, rz, out, u)
            if inside_other(p, mi, k) or any((p - cc).length < FILL_R * L for cc, L in near):
                continue
            L = srng.uniform(*LEAF_L)
            ph = math.atan2(u.y, u.x)
            nn = unit(Vector((u.x / rx, u.y / rx, u.z / rz)))
            tdn = unit(polar_dir(th + 0.05, ph) - polar_dir(th - 0.05, ph))
            tdn = unit(tdn - nn * tdn.dot(nn)) if tdn.length > 1e-6 else perp(nn)
            ax = rotate(tdn, nn, math.radians(srng.uniform(-55, 55)))
            out_ = srng.random() < FEATHER
            ax = unit(ax + nn * (srng.uniform(0.30, 0.65) if out_ else srng.uniform(0.05, 0.22)))
            fn = unit(nn * 0.62 + UP * 0.38 + Vector((srng.gauss(0, 0.07), srng.gauss(0, 0.07), srng.gauss(0, 0.04))))
            q = lobe_pt(lc, rx, rz, out, u, srng.uniform(0.96, 1.04))
            light = max(0.0, min(1.0, leaf_light(q, lc, rz, zb, zt, fn.z, shade_off, occluded(q, nn, mi, k)) + srng.uniform(-0.05, 0.05)))
            col = 1 + light * 14
            add_leaf(q - ax * (0.44 * L), ax, fn, L, L * srng.uniform(*LEAF_W), col, max(0.0, col - 0.5), form_n(nn, q), out_)
            feather_count += out_
            near.append((q, L))
            mleaf.append((q, L))
            m_fill += 1
            m_leaves += 1
            leaf_count += 1
            fill_count += 1
    mass_rows.append({"mass": key, "radius_m": R, "lobes": len(lobes), "leaves": m_leaves, "fill_leaves": m_fill,
                      "top_m": round(zt, 3), "bottom_m": round(zb, 3)})

fme = bpy.data.meshes.new("foliage")
fbm.to_mesh(fme)
fbm.free()
# Shading normals: every leaf is shaded mostly as a piece of its puff, so light and shade fall puff by puff and
# the leaves inside one light group differ little.
sn_attr = fme.attributes["shade_n"]
shade_n = [tuple(d.vector) for d in sn_attr.data]
fme.attributes.remove(sn_attr)
fme.use_auto_smooth = True
fme.normals_split_custom_set_from_vertices(shade_n)
foliage = bpy.data.objects.new(f"{NAME}_Foliage", fme)
scene.collection.objects.link(foliage)
# ---------------------------------------------------------------- wood mesh
skin_edges = [e for e in edges if e[0] in skin_nodes and e[1] in skin_nodes]


def skin_object(name, edge_list):
    ids = sorted({i for e in edge_list for i in e})
    remap = {i: k for k, i in enumerate(ids)}
    m = bpy.data.meshes.new(name)
    m.from_pydata([nodes[i][0] for i in ids], [(remap[a], remap[b]) for a, b in edge_list], [])
    o = bpy.data.objects.new(name, m)
    scene.collection.objects.link(o)
    sk = o.modifiers.new("skin", "SKIN")
    sk.use_smooth_shade = True
    sk.branch_smoothing = 0.75
    for i in ids:
        sv = m.skin_vertices[0].data[remap[i]]
        sv.radius = (nodes[i][1], nodes[i][1])
        sv.use_root = i in FEET
    sb = o.modifiers.new("sub", "SUBSURF")
    sb.levels = 2
    sb.render_levels = 2
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    for md in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=md.name)
    return o


def tube_mesh(name, chains, sides=5):
    tb = bmesh.new()
    for ids in chains:
        pts = [nodes[i][0] for i in ids]
        rad = [nodes[ids[1]][1] * 1.05] + [nodes[i][1] for i in ids[1:]]
        prev_ring, ref = None, None
        for k, (pp, r) in enumerate(zip(pts, rad)):
            tdir = unit((pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]))
            if ref is None:
                ref = perp(tdir)
            ref = unit(ref - tdir * ref.dot(tdir))
            side = tdir.cross(ref)
            if k == len(pts) - 1:
                tip = tb.verts.new(pp + tdir * r)
                for a in range(sides):
                    f = tb.faces.new((prev_ring[a], prev_ring[(a + 1) % sides], tip))
                    f.smooth = True
                break
            ring = [tb.verts.new(pp + (ref * math.cos(2 * math.pi * a / sides) + side * math.sin(2 * math.pi * a / sides)) * r)
                    for a in range(sides)]
            if prev_ring is None:
                f = tb.faces.new(list(reversed(ring)))
                f.smooth = True
            else:
                for a in range(sides):
                    f = tb.faces.new((prev_ring[a], prev_ring[(a + 1) % sides], ring[(a + 1) % sides], ring[a]))
                    f.smooth = True
            prev_ring = ring
    m = bpy.data.meshes.new(name)
    tb.to_mesh(m)
    tb.free()
    o = bpy.data.objects.new(name, m)
    scene.collection.objects.link(o)
    return o


trunk = skin_object(f"{NAME}_Trunk", skin_edges)


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def relax(sel, rounds, weight, inflate=0.0):
    """smooth the chosen vertices, each by its weight; then move each outwards along its normal by its weight times
    inflate, which gives back the thickness the smoothing takes from thin wood"""
    before = {v: v.co.copy() for v in sel}
    for _ in range(rounds):
        bmesh.ops.smooth_vert(bm, verts=sel, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    for v in sel:
        v.co = before[v].lerp(v.co, weight(before[v]))
    if inflate:
        bm.normal_update()
        push = {v: v.normal * (inflate * weight(before[v])) for v in sel}
        for v in sel:
            v.co += push[v]


bm = bmesh.new()
bm.from_mesh(trunk.data)
# The foot, where seven roots leave the two lowest points of the trunk, is relaxed: this takes out the folds the
# skin leaves between neighbouring roots and rounds the creases where a root meets the trunk. The relaxing fades
# out with height (full below 0.34 m, none from 0.72 m).
FOOT_FULL, FOOT_END = 0.46, 0.86
FOOT_RELAX = env("FOOT_RELAX", 16)
relax([v for v in bm.verts if v.co.z < FOOT_END], FOOT_RELAX,
      lambda p: smoothstep((FOOT_END - p.z) / (FOOT_END - FOOT_FULL)), env("FOOT_INFLATE", 0.02))
# The two forks are relaxed as well, so the trunk runs into the limbs as one soft flare. The relaxed wood is
# moved outwards again by 3 cm at full weight, which keeps the limbs' thickness where they leave the stem.
HUB_Z, HUB_TOP = TRUNK[-1][2], nodes[HUB_B][0].z
HUB_RELAX, HUB_INFLATE = env("HUB_RELAX", 8), env("HUB_INFLATE", 0.03)
relax([v for v in bm.verts if HUB_Z - 0.34 < v.co.z < HUB_TOP + 0.46 and math.hypot(v.co.x, v.co.y) < 0.62], HUB_RELAX,
      lambda p: smoothstep((p.z - (HUB_Z - 0.34)) / 0.28) * smoothstep((HUB_TOP + 0.46 - p.z) / 0.16)
      * smoothstep((0.62 - math.hypot(p.x, p.y)) / 0.12), HUB_INFLATE)
bm.to_mesh(trunk.data)
bm.free()
# Flutes: below 0.7 m the trunk swells towards each root and draws in between them, so every root runs up the
# trunk as a soft ridge.
FLUTE, FLUTE_TOP, FLUTE_W = env("FLUTE", 0.12), 0.74, math.radians(21)
for v in trunk.data.vertices:
    rho = math.hypot(v.co.x, v.co.y)
    if v.co.z >= FLUTE_TOP or rho < 1e-6 or rho > 0.52:
        continue
    th = math.atan2(v.co.y, v.co.x)
    ridge = max(math.exp(-((math.atan2(math.sin(th - a_), math.cos(th - a_))) / FLUTE_W) ** 2) for a_ in ROOT_AZ)
    t_ = max(0.0, min(1.0, (FLUTE_TOP - v.co.z) / (FLUTE_TOP - 0.08)))
    k_ = 1.0 + FLUTE * (t_ * t_ * (3 - 2 * t_)) * (ridge - 0.40) * max(0.0, min(1.0, (0.52 - rho) / 0.10))
    v.co.x *= k_
    v.co.y *= k_
# The flare: below 0.90 m the wood is moved outwards from the pivot's axis, by nothing at 0.90 m and by FLARE at
# the ground, along a curve that is steep at the ground. The move is the same for the trunk's surface and for the
# wood between two roots, so the foot widens as one skirt and the roots are swellings of it. It fades to nothing
# 0.82 m from the axis, slowly enough that no point overtakes its neighbour.
FLARE, FLARE_TOP, FLARE_POW = env("FLARE", 0.12), 0.90, 1.7
for v in trunk.data.vertices:
    if v.co.z >= FLARE_TOP:
        continue
    rho = math.hypot(v.co.x, v.co.y)
    if rho < 1e-6:
        continue
    t_ = min(1.0, (FLARE_TOP - v.co.z) / FLARE_TOP)
    d_ = FLARE * t_ ** FLARE_POW * smoothstep(rho / 0.20) * smoothstep((0.82 - rho) / 0.36)
    v.co.x *= (rho + d_) / rho
    v.co.y *= (rho + d_) / rho
# The two subdivision levels round the trunk; the collapse then takes the triangles back out of the thin boughs
# and flat stretches, where they are not seen.
WOOD_RATIO = env("WOOD_RATIO", 0.34)
dm = trunk.modifiers.new("collapse", "DECIMATE")
dm.decimate_type = "COLLAPSE"
dm.ratio = WOOD_RATIO
dm.use_collapse_triangulate = True
bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.objects.active = trunk
trunk.select_set(True)
bpy.ops.object.modifier_apply(modifier=dm.name)
par_of = {j: i for i, j in edges}
wood = tube_mesh("twigs_tmp", [[par_of[ch[0]]] + ch for ch in twigs])
bpy.ops.object.select_all(action="DESELECT")
wood.select_set(True)
trunk.select_set(True)
bpy.context.view_layer.objects.active = trunk
bpy.ops.object.join()

# Cut at the ground first, then lay the bark on the final mesh, face by face: each face takes the skeleton
# segment nearest to its centre, and its corners take u round that segment (three tiles round a ring) and v along
# the wood from the foot. One face never mixes two segments, so no face is smeared where a branch
# leaves a trunk; the bark changes segment along face edges instead.
bm = bmesh.new()
bm.from_mesh(trunk.data)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, -0.02),
                       plane_no=(0, 0, 1), clear_inner=True)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])   # tube caps and cut faces
seg_a = [nodes[i][0] for i, j in edges]
seg_b = [nodes[j][0] for i, j in edges]
seg_ra = [nodes[i][1] for i, j in edges]
seg_rb = [nodes[j][1] for i, j in edges]
cum = {f: 0.0 for f in FEET}


def cumlen(i):
    if i not in cum:
        cum[i] = cumlen(par_of[i]) + (nodes[i][0] - nodes[par_of[i]][0]).length
    return cum[i]


for i in range(len(nodes)):
    cumlen(i)
V_TILE = 5.6     # metres of wood the bark image spans along the wood; it does not repeat
U_REPS = 3       # bark tiles round a ring
if max(cum.values()) > V_TILE * 0.99:
    raise SystemExit("the longest path of wood is %.2f m, over the bark image's %.1f m" % (max(cum.values()), V_TILE))
BACK = Vector((0, 1, 0))
GROUND_M = cum[lead[1]]      # metres of wood from the buried first point up to the ground


def nearest_seg(p):
    """the segment a point of the surface belongs to: least distance to the axis in units of the wood's radius
    there, so the side of the trunk under a limb stays the trunk's"""
    best = (1e9, 0)
    for k in range(len(edges)):
        a, b = seg_a[k], seg_b[k]
        ab = b - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
        dd = (a + ab * t - p).length / (seg_ra[k] + (seg_rb[k] - seg_ra[k]) * t)
        if dd < best[0]:
            best = (dd, k)
    return best[1]


def bark_uv(p, k):
    a, b = seg_a[k], seg_b[k]
    ab = b - a
    t = max(-1.0, min(2.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
    axis = unit(ab)
    ref = BACK - axis * BACK.dot(axis)       # the wrap line runs up the back of each piece of wood
    ref = unit(ref) if ref.length > 0.3 else perp(axis)
    rel = p - (a + ab * t)
    rel_p = rel - axis * rel.dot(axis)
    ang = math.atan2(rel_p.dot(axis.cross(ref)), rel_p.dot(ref))
    u = (ang / (2 * math.pi)) % 1.0 * U_REPS
    along = cumlen(edges[k][0]) + t * ab.length
    if edges[k][1] in ROOT_IDS:      # a root takes its height above the ground as its place along the wood, so the
        along = GROUND_M + max(0.0, p.z)      # earthy tint at the ground runs unbroken from the trunk over every root
    v = max(0.002, along) / V_TILE
    return [u, v, rel_p.length]


uvl = bm.loops.layers.uv.new("UVMap")
bm.faces.ensure_lookup_table()
seg_of = {f.index: nearest_seg(f.calc_center_median()) for f in bm.faces}
for _ in range(3):      # a face takes the segment most of its edge neighbours have, where that differs from its own
    nxt = {}
    for f in bm.faces:
        near_ = [seg_of[g.index] for e in f.edges for g in e.link_faces if g is not f]
        best = max(sorted(set(near_)), key=near_.count) if near_ else seg_of[f.index]
        nxt[f.index] = best if near_.count(best) > near_.count(seg_of[f.index]) and near_.count(best) >= 2 else seg_of[f.index]
    seg_of = nxt
for f in bm.faces:
    k = seg_of[f.index]
    us = [bark_uv(lp.vert.co, k) for lp in f.loops]
    mx = max(x[0] for x in us)
    for x in us:
        if mx - x[0] > 0.5 * U_REPS:
            x[0] += U_REPS
    far = max(x[2] for x in us)
    off = [x[0] for x in us if x[2] >= 0.35 * far]
    for x in us:                 # a corner on the axis (a twig's tip, a cap's middle) has no angle of its own
        if x[2] < 0.35 * far:
            x[0] = sum(off) / len(off)
    for lp, x in zip(f.loops, us):
        lp[uvl].uv = (x[0], x[1])
    f.smooth = True
bm.to_mesh(trunk.data)
bm.free()


# ---------------------------------------------------------------- textures and materials
def make_image(name, w, h, fn):
    """fn gives sRGB encoded colour, 0 to 1. The image is a byte image in the sRGB colour space, and Blender
    stores what is written to such an image as it is, so the bytes in the GLB are the colours named here.
    (The palette builders before this one converted to linear first, which left darker and more saturated
    textures in their GLBs than the hex values in their notes: see OP001_NOTES.md.)"""
    img = bpy.data.images.new(name, w, h, alpha=False)
    px = [0.0] * (w * h * 4)
    for y in range(h):
        for x in range(w):
            r, g, b = fn(x, y)
            i = (y * w + x) * 4
            px[i:i + 4] = (r, g, b, 1.0)
    img.pixels.foreach_set(px)
    img.update()
    img.pack()
    return img


def hexc(h):
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


# deep green interior -> leaf green -> yellow-green crest. OP002's stops up to the middle; the three upper stops
# are darker and less yellow, so that under the same light a background oak stays under the hero oak
# (OP002: 8FB02A, BCD03A, D6E450).
STOPS = [(0.0, "1A3A1F"), (0.27, "254F27"), (0.54, "386924"), (0.76, "55811F"), (0.88, "83A127"), (0.95, "A6BC34"),
         (1.0, "BFD044")]
stops = [(t, hexc(h)) for t, h in STOPS]


def pal_fn(x, y):
    t = x / (PAL_W - 1)
    for k in range(len(stops) - 1):
        if stops[k][0] <= t <= stops[k + 1][0]:
            a, b = stops[k], stops[k + 1]
            f = (t - a[0]) / (b[0] - a[0])
            c = [a[1][i] * (1 - f) + b[1][i] * f for i in range(3)]
            break
    tip = y / (PAL_H - 1)
    m = 0.82 + 0.24 * tip      # a leaf is darker at its base and lighter at its tip, so single leaves read
    c = [min(1.0, c[0] * m + 0.02 * tip), min(1.0, c[1] * m), c[2] * (m - 0.04 * tip)]
    return tuple(c)


# Quiet warm bark: OP002's grain of ridges and grooves along the wood at about half its contrast and a little
# darker, the earthier foot, and a gentle darkening at the two forks. Periodic in u; v runs once along the wood,
# from the buried first point.
BW, BH = 256, 1024
BARK = {"ridge": "A47648", "base": "8E6238", "groove": "6F4C2B", "earth": "66552E"}
GRAIN = env("GRAIN", 0.52)      # the grain's contrast against OP002's
FORKS_M = (cum[HUB_A], cum[HUB_B])
bark_rgb = {k: hexc(v) for k, v in BARK.items()}


def bark_fn(x, y):
    u, vm = x / BW, (y + 0.5) / BH * V_TILE          # vm: metres of wood from the buried first point
    w = 0.05 * math.sin(2 * math.pi * vm / 0.9) + 0.03 * math.sin(2 * math.pi * vm / 0.37 + 1.3)
    g = 0.50 * math.sin(2 * math.pi * 4 * (u + w)) + 0.30 * math.sin(2 * math.pi * 9 * (u + 0.6 * w) + 0.8) \
        + 0.20 * math.sin(2 * math.pi * (15 * u + 0.3 * math.sin(2 * math.pi * vm / 0.23)))
    g *= 1.0 - 0.60 * max(math.exp(-((vm - f) / 0.14) ** 2) for f in FORKS_M)     # the grain calms where the wood forks
    a, b = (bark_rgb["ridge"], GRAIN * 0.45 * g ** 1.2) if g >= 0 else (bark_rgb["groove"], GRAIN * 0.55 * (-g) ** 1.2)
    c = [bark_rgb["base"][i] * (1 - b) + a[i] * b for i in range(3)]
    k = 1.0 + 0.05 * min(1.0, max(0.0, (vm - 2.6) / 1.4))        # boughs a little lighter towards their ends
    for f in FORKS_M:
        k -= 0.08 * math.exp(-((vm - f) / 0.11) ** 2)
    e = 0.45 * max(0.0, min(1.0, 1 - (vm - GROUND_M) / 0.20))    # earthier at the ground and under it
    c = [c[i] * k * (1 - e) + bark_rgb["earth"][i] * e for i in range(3)]
    return tuple(min(1.0, q) for q in c)


img_pal = make_image("oak_ob001_palette", PAL_W, PAL_H, pal_fn)
img_bark = make_image("oak_ob001_bark", BW, BH, bark_fn)
hex8 = lambda c: "%02X%02X%02X" % tuple(int(round(max(0.0, min(1.0, v)) * 255)) for v in c)
PAL_ROWS = [[hex8(pal_fn(x, y)) for x in range(PAL_W)] for y in range(PAL_H)]      # row 0 is the image's bottom row
bark_mean = [sum(bark_fn(x, y)[i] for y in range(0, BH, 8) for x in range(0, BW, 8)) / ((BH // 8) * (BW // 8)) for i in range(3)]


def make_mat(name, img, rough, spec):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Linear"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular"].default_value = spec
    bsdf.inputs["Metallic"].default_value = 0.0
    return m


trunk.data.materials.append(make_mat("oak_ob001_bark", img_bark, 0.88, 0.20))
foliage.data.materials.append(make_mat("oak_ob001_foliage", img_pal, 0.74, 0.30))

root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
for o in (trunk, foliage):
    o.parent = root

# ---------------------------------------------------------------- save
bpy.context.preferences.filepaths.save_version = 0      # no .blend1 beside the file
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, STEM + ".blend"), compress=True)

allv = [v.co for o in (trunk, foliage) for v in o.data.vertices]
mn = [min(v[i] for v in allv) for i in range(3)]
mx = [max(v[i] for v in allv) for i in range(3)]
tri = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons)
fv = [v.co for v in foliage.data.vertices]
info = {"version": VER, "seed": SEED,
        "foliage_size_m": [round(max(v[i] for v in fv) - min(v[i] for v in fv), 3) for i in range(3)] if fv else None,
        "foliage_lowest_m": round(min(v.z for v in fv), 3) if fv else None,
        "leaves": leaf_count, "leaves_with_underside": feather_count, "leaf_tris": leaf_tri_count,
        "leaf_tris_each": LEAF_TRIS, "sprays": spray_count, "fill_leaves": fill_count, "fill_r": FILL_R,
        "core_tris": core_tris, "core_depth": CORE_DEPTH,
        "core_pieces_30_tris_or_more": core_pieces[True], "core_pieces_under_30_tris": core_pieces[False],
        "leaf_len_m": LEAF_L, "leaf_width_over_length": LEAF_W, "cover": COVER, "feather": FEATHER,
        "leaf_rim_rad": RIM, "crown_scale": CROWN_SCALE,
        "masses": mass_rows, "lobes": sum(len(m[4]) for m in masses), "limbs": len(limb), "main_branches": len(branch),
        "twigs": len(twigs), "roots": len(ROOT_AZ), "trunk_tris": tri(trunk), "foliage_tris": tri(foliage),
        "triangles": tri(trunk) + tri(foliage),
        "bounds_min_m": [round(v, 3) for v in mn], "bounds_max_m": [round(v, 3) for v in mx],
        "size_m": [round(b - a, 3) for a, b in zip(mn, mx)],
        "wood_collapse_ratio": WOOD_RATIO, "silhouette_only": SIL,
        "fork_heights_m": [TRUNK[-1][2], round(nodes[HUB_B][0].z, 3)],
        "foot": {"relax_rounds": FOOT_RELAX, "flute": FLUTE, "flare_m": FLARE, "flare_top_m": FLARE_TOP,
                 "flare_power": FLARE_POW},
        "fork_relax_rounds": HUB_RELAX, "fork_inflate_m": HUB_INFLATE,
        "bark": {"v_span_m": V_TILE, "u_repeats": U_REPS, "image": [BW, BH], "forks_m": [round(f, 3) for f in FORKS_M],
                 "ground_m": round(GROUND_M, 3), "colours": BARK, "grain_against_op002": GRAIN,
                 "longest_path_m": round(max(cum.values()), 3)},
        "palette_stops": STOPS, "palette_rows_hex": PAL_ROWS, "bark_mean_hex_8px_grid": hex8(bark_mean),
        "look": {"mid": LOOK_MID, "up": LOOK_UP, "down": LOOK_DN, "cluster": LOOK_CLUSTER, "puff": LOOK_PUFF,
                 "face": LOOK_FACE, "crest_pow": CREST_POW, "side_gain": 0.0, "tuck": TUCK,
                 "crown_rise": CROWN_RISE, "normal_lobe": NRM_LOBE, "normal_mass": NRM_MASS, "core_dark": CORE_DARK}}
if SIL:     # the envelope in numbers: every lobe, for measuring against the reference and against BK001
    info["lobe_list"] = [{"mass": masses[mi][0], "centre_m": [round(v, 3) for v in lc], "rx_m": round(rx, 3), "rz_m": round(rz, 3)}
                         for mi, k, (lc, rx, rz) in all_lobes]
json.dump(info, open(os.path.join(OUT, STEM + "_build_info.json"), "w"), indent=1)
print("BUILD_OB001", json.dumps({k: info[k] for k in ("leaves", "leaves_with_underside", "leaf_tris", "core_tris", "trunk_tris", "foliage_tris", "triangles", "size_m", "foliage_size_m", "foliage_lowest_m", "lobes", "twigs")}))
