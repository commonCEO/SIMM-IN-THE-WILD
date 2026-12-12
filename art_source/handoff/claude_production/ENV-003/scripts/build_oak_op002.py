"""ENV-003 oak builder, OP002 (Fable): the interactive hero oak left of the tent, second version.
Answers Codex's native review of OP001 at e72c8a4. OP001 stays as it is; this is a new file with new geometry.
Deterministic: the same seed and parameters give the same mesh.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_oak_op002.py -- <out_dir> [seed] [silhouette]
  blender -t 1 -b <out_dir>/oak_op002.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/oak_op002.glb

What the review asked and how this builder answers it:
  clearance  The player's centre is 0.579 m from the pivot at contact and the check figure is 1.40 m tall with a
             head 0.27 m in radius, so wood below 1.40 m must stay inside 0.309 m of the axis. OP001 forked at
             about 1 m, inside the head's height. Here one trunk rises to a fork at 1.44 m and the three
             limbs leave it above the head. The skin radii aim at 0.29 m or less from 0.9 to 1.40 m.
  size       Built for the native projection (39.8 degrees down along Godot -Z, 112.5 px per metre): crest 320 to
             345 px and underside 95 to 115 px above the pivot, 2.9 to 3.1 m wide. OP001 measured 57 to 247 px.
  trunk      OP001's pivot, root footprint and knee width. The axis sways a few centimetres (all the room the
             clearance leaves), the trunk widens into the fork, and the fork's creases are relaxed. Six buttress
             roots run up the trunk as soft ridges; their toes stay thick and dive under the ground.
  crown      Ten clusters in two tiers on one broad dome with the high point right of the middle, and two dark
             inner masses behind the gaps. The front of the lower tier is open in the middle, so the fork shows;
             the right clusters sit higher than the left ones, so the right limb shows as an arch under them.
             Each cluster is a pile of rounded puffs round a smaller body.
  leaves     0.120 to 0.155 m long, 0.66 to 0.80 as wide, seven-point outline with a blunt tip; about a third
             are tilted outwards, which feathers the outline. Each leaf is shaded with a normal that leans towards
             its puff's normal and its cluster's, so a cluster shades as one soft form.
  paint      One 16 by 8 px palette. A leaf's column is its authored light (leaf_light): its height on its
             cluster and on its puff, a small share for facing, the crown's own rise towards the top and the left,
             its cluster's offset, and a darkening where it is tucked between puffs. The darkest stops are cool
             greens, the crest stops yellow-green.
  bark       OP001's warm grain along the wood. The image does not repeat along the wood: v runs once from the
             foot to the twig tips (4.2 m). The grain calms at the two forks and the bark changes segment along
             smoothed face edges there.
Colours are written into the images as sRGB values (see make_image).
With the third argument "silhouette" only the lobes are built, at full radius, for the clay silhouette study.

Builds, in Blender Z-up metres, front towards -Y (Godot +Z), pivot on the ground under the trunk's foot:
  ENV003_Oak_OP002            identity root empty
    ENV003_Oak_OP002_Trunk     material oak_op002_bark
    ENV003_Oak_OP002_Foliage   material oak_op002_foliage
Writes oak_op002.blend and oak_op002_build_info.json into <out_dir> (oak_op002_silhouette.* in silhouette mode).
"""
import bpy, bmesh, math, random, sys, os, json
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
SEED = int(argv[1]) if len(argv) > 1 else 1
SIL = len(argv) > 2 and argv[2] == "silhouette"
VER = "OP002"
NAME = f"ENV003_Oak_{VER}"
STEM = "oak_op002" + ("_silhouette" if SIL else "")
os.makedirs(OUT, exist_ok=True)
rng = random.Random(SEED)
UP = Vector((0, 0, 1))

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


# One trunk on the pivot. Foot, roots and knee width are OP001's; above the knee the trunk now rises to a fork at
# 1.44 m, so that all wood below 1.40 m stays near the axis and a 1.40 m player walks round it under the limbs
# (Codex's native review at e72c8a4: the player's centre is 0.579 m from the pivot at contact and the head is
# 0.27 m in radius, so wood must stay inside 0.309 m; the aim is 0.29 m from 0.9 to 1.40 m). The axis sways a
# few centimetres, which is all the room that limit leaves, and the trunk widens a little into the fork.
# (x, y, z, radius); x is screen right in the review views, -y is towards the camera.
# The radii are the skin's. The finished wood is thinner: about 1.7 radii across where the skin is left alone and
# about 1.45 where the foot is relaxed (below 0.5 m). check_op002.py measures the finished wood.
TRUNK = [(0.000, 0.000, 0.00, 0.392), (0.006, 0.000, 0.20, 0.362), (0.020, -0.004, 0.42, 0.335),
         (0.034, -0.012, 0.66, 0.262), (0.016, -0.006, 0.90, 0.252), (-0.022, 0.008, 1.14, 0.258),
         (-0.020, 0.010, 1.32, 0.330), (0.000, 0.008, 1.44, 0.340)]
lead = chain(TRUNK)
FEET = (lead[0],)
HUB = lead[-1]
ROOT_IDS = set()
ROOT_AZ = []
for az in (22, 80, 141, 201, 258, 318):      # six buttress roots, by turns from the foot and from the shin; each dives
    a_ = math.radians(az + rng.uniform(-9, 9))
    ROOT_AZ.append(a_)
    a = Vector((math.cos(a_), math.sin(a_), 0))
    ln = rng.uniform(0.58, 0.66)
    n1 = add_node(a * 0.29 + Vector((0, 0, 0.085)), rng.uniform(0.160, 0.176))
    n2 = add_node(a * 0.46 + Vector((0, 0, 0.005)), rng.uniform(0.100, 0.110))
    n3 = add_node(a * ln + Vector((0, 0, -0.130)), 0.066)     # the toe stays thick and dives: a rounded end in the soil
    edges += [(lead[len(ROOT_AZ) % 2], n1), (n1, n2), (n2, n3)]
    ROOT_IDS |= {n1, n2, n3}

# Limbs: the trunk divides at the fork into a left limb, a right limb and a leader that rises a little towards
# the back. Each leaves the fork at about 40 degrees from the vertical and bends over outwards, so the right limb
# shows as an arch under the crown. (start node, control point, end point, start radius, end radius, segments)
LIMB = {
    "limb_left":   (HUB, (-0.34, -0.04, 1.82), (-0.70, -0.10, 2.04), 0.150, 0.100, 3),
    "limb_right":  (HUB, (0.34, -0.04, 1.86), (0.74, -0.14, 2.06), 0.150, 0.100, 3),
    "limb_leader": (HUB, (0.02, 0.14, 1.90), (0.10, 0.22, 2.32), 0.160, 0.108, 3),
}
limb = {k: bezier_chain(s_, c, e, r0, r1, n, 0.006) for k, (s_, c, e, r0, r1, n) in LIMB.items()}
LL, LR, LC = limb["limb_left"][-1], limb["limb_right"][-1], limb["limb_leader"][-1]
# Boughs: (start node, control point, end point, start radius, end radius). Each arches out and up into the
# cluster it carries. They belong to the skinned mesh, so each splits out of its limb.
BRANCH = {
    "front_left": (LL, (-0.72, -0.38, 2.12), (-0.68, -0.62, 2.34), 0.070, 0.030),
    "left":       (LL, (-1.02, -0.12, 2.04), (-1.24, -0.14, 2.16), 0.072, 0.030),
    "left_back":  (limb["limb_left"][1], (-0.66, 0.26, 2.08), (-0.92, 0.54, 2.28), 0.068, 0.028),
    "upper_left": (limb["limb_left"][1], (-0.54, 0.06, 2.36), (-0.70, 0.14, 2.74), 0.072, 0.030),
    "right":      (LR, (0.80, -0.10, 2.28), (0.78, -0.06, 2.48), 0.072, 0.030),
    "right_back": (limb["limb_right"][1], (0.58, 0.22, 2.12), (0.66, 0.52, 2.40), 0.068, 0.028),
    "right_mid":  (LR, (0.66, -0.24, 2.50), (0.54, -0.28, 2.88), 0.066, 0.028),
    "back":       (LC, (0.04, 0.62, 2.32), (-0.04, 0.90, 2.34), 0.068, 0.028),
    "top":        (LC, (0.14, 0.26, 2.66), (0.18, 0.28, 3.00), 0.078, 0.030),
    "front_mid":  (LC, (0.04, -0.20, 2.60), (-0.06, -0.46, 2.84), 0.066, 0.028),
}
branch = {k: bezier_chain(s_, c, e, r0, r1, 4) for k, (s_, c, e, r0, r1) in BRANCH.items()}
skin_nodes = set(range(len(nodes)))

# ---------------------------------------------------------------- crown masses
# Ten clusters in two tiers on one broad dome, about 3.0 m wide, 2.5 m deep and 1.9 m tall, centred about 2.5 m
# over the pivot: the envelope Codex measured as closest in the native frame (39.8 degrees down along Godot -Z,
# 112.5 px per metre: crest 320 to 345 px and underside 95 to 115 px above the pivot, 2.9 to 3.1 m wide). A lower
# ring of six and an upper tier of four, unequal and overlapping, with the high point right of the middle.
# (centre, radius, height over width, puffs, tails, outer direction in plan, stretch across that direction,
# light offset). The front left cluster is the lowest thing the camera sees of the crown. The middle of the front
# is open up to the upper tier, so the fork shows, and the right clusters sit higher than the left ones, so the
# right limb shows as an arch under them. Two inner masses, heart and heart_right, hang inside the dome: they are
# what the eye meets through the gaps between the clusters, so a gap shows dark leaves and not the ground behind
# the tree. The light offsets: the inner masses are darker, the clusters on the side away from the native sun
# (front right) a little darker, the upper tier a little lighter.
MASS = {
    "front_left":  ((-0.68, -0.66, 2.36), 0.46, 0.66, 5, 0, (-0.4, -1.0), 1.10, 0.0),
    "left_low":    ((-1.26, -0.14, 2.16), 0.46, 0.68, 5, 0, (-1.0, -0.3), 1.0, 0.02),
    "left_back":   ((-0.94, 0.58, 2.28), 0.46, 0.68, 5, 0, (-0.8, 0.7), 1.0, 0.03),
    "back":        ((-0.04, 0.94, 2.32), 0.48, 0.68, 5, 0, (0.0, 1.0), 1.10, 0.0),
    "right_back":  ((0.66, 0.56, 2.40), 0.44, 0.68, 5, 0, (0.8, 0.6), 1.0, -0.06),
    "right_low":   ((0.78, -0.04, 2.50), 0.38, 0.68, 4, 0, (1.0, -0.4), 1.0, -0.10),
    "right_mid":   ((0.54, -0.28, 2.90), 0.46, 0.70, 5, 0, (0.6, -1.0), 1.0, -0.05),
    "front_mid":   ((-0.06, -0.50, 2.84), 0.44, 0.70, 5, 0, (-0.1, -1.0), 1.0, -0.03),
    "upper_left":  ((-0.70, 0.14, 2.70), 0.54, 0.72, 6, 0, (-1.0, 0.1), 1.0, 0.04),
    "top":         ((0.18, 0.28, 3.02), 0.56, 0.74, 6, 0, (0.2, -1.0), 1.10, 0.04),
    "heart":       ((-0.28, 0.12, 2.30), 0.40, 0.74, 3, 0, (-0.5, -1.0), 1.0, -0.20),
    "heart_right": ((0.32, 0.24, 2.38), 0.36, 0.74, 3, 0, (0.4, -1.0), 1.0, -0.20),
}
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

# ---------------------------------------------------------------- foliage: hanging sprays of small leaves
PAL_W, PAL_H = 16, 8
fbm = bmesh.new()
fuv = fbm.loops.layers.uv.new("UVMap")
fsn = fbm.verts.layers.float_vector.new("shade_n")     # shading normal of every vertex, applied after meshing


def pal_uv(col, row):
    col = max(0, min(PAL_W - 1, int(col)))
    row = max(0, min(PAL_H - 1, int(row)))
    return ((col + 0.5) / PAL_W, (row + 0.5) / PAL_H)


# Leaf: closed, cupped, rounded leaf with a blunt tip. Top: 7-triangle fan round a raised midrib point;
# underside: 5 triangles wound to face away. 12 triangles.
OUTLINE = [(0.0, 0.0), (0.18, 0.40), (0.58, 0.50), (0.92, 0.25), (0.92, -0.25), (0.58, -0.50), (0.18, -0.40)]
LEAF_TRIS = 12


def add_leaf(base, axis, nrm, L, W, col, under_col, lobe_n):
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
    top = fbm.verts.new(base + axis * (0.44 * L) + nrm * (0.08 * W))
    top[fsn] = shade
    n = len(vs)
    for k in range(n):
        a, xa = vs[k]
        b, xb = vs[(k + 1) % n]
        f = fbm.faces.new((a, b, top))
        f.smooth = True
        for lp in f.loops:
            xx = 0.44 if lp.vert is top else (xa if lp.vert is a else xb)
            lp[fuv].uv = pal_uv(col, xx * (PAL_H - 1) + 0.2)
    for tri in ((2, 1, 0), (3, 2, 0), (4, 3, 0), (5, 4, 0), (6, 5, 0)):
        f = fbm.faces.new([vs[t][0] for t in tri])
        f.smooth = True
        for lp, t in zip(f.loops, tri):
            lp[fuv].uv = pal_uv(under_col, vs[t][1] * (PAL_H - 1) + 0.2)


LEAF_L = (0.120, 0.155)   # leaf length in metres
LEAF_W = (0.66, 0.80)     # width over length
FEATHER = 0.34            # share of leaves that point outwards, feathering the outline
SPRAY_N = (3, 5)          # leaves per spray
COVER = float(os.environ.get("OP002_COVER", "1.0"))    # spray leaf area laid per unit of exposed lobe area
CORE_DARK = 0.10          # the core's light sits this far under a leaf's at the same place
CORE_DEPTH = 1.0 if SIL else 0.72   # each lobe has a closed core at this share of its radius, so no view passes through a mass
TOP_BIAS = 1.35           # spray starts crowd towards each lobe's top, which the camera sees most
STEP = 0.60               # a spray's next leaf starts this share of a leaf length further down
RIM = 2.85                # lowest polar angle a spray may reach (rad from the top)
CAP_MIN = 2.40            # sprays start only above this polar angle
LOOK_MID, LOOK_UP, LOOK_DN = 0.45, 0.55, 0.42
LOOK_CLUSTER, LOOK_PUFF, LOOK_FACE = 0.40, 0.38, 0.08   # what a leaf's light follows: height on its cluster, on its puff, its facing
CREST_POW = 1.05          # above the middle the light rises slowly at first, so only the crests reach the light stops
SIDE_GAIN = 0.14          # the crown is lighter towards its left and darker towards its right, as the reference's oak
TUCK = 0.30               # a leaf tucked between puffs or under an overhang is this much darker
NRM_LOBE = 0.66           # a leaf's shading normal: this share of its form's normal, the rest the leaf's facing
NRM_MASS = 0.30           # the form's normal: this share of the whole cluster's normal, the rest the puff's own
CROWN_RISE = 0.12         # the crown's own light: this much darker at its lowest leaf and lighter at its highest
FILL_R = float(os.environ.get("OP002_FILL_R", "0.44"))   # a leaf counts as covering the lobe within this share of its length round its centre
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


def tucked(q, nn, mi, k):
    """0 to 1: how far a point of a puff's surface is tucked in between other puffs or under them. Four points a
    little outside the surface are tested; each that lies inside another puff counts a quarter."""
    pts = (q + nn * 0.10, q + nn * 0.22, q + UP * 0.16, q + UP * 0.32 + nn * 0.10)
    return sum(1 for p_ in pts if inside_other(p_, mi, k, 1.0)) / 4.0


def leaf_light(q, lc, rz, zb, zt, facing, off=0.0, tuck=0.0):
    """authored light, 0 to 1. A leaf is light where it sits high on its cluster and on its own puff, and darker
    where it is tucked in; over that lies the crown's own light: lighter towards the top and the left, darker
    towards the right, so the crown reads as one lit form with its clusters as parts of it."""
    z = q.z
    hm = 2 * (z - zb) / (zt - zb) - 1
    hl = max(-1.0, min(1.0, (z - lc.z) / rz))
    hc = (z - zmin_c) / (zmax_c - zmin_c)
    side = max(-1.0, min(1.0, -(q.x - xmid_c) / xhalf_c))
    s_ = 1.45 * (LOOK_CLUSTER * hm + LOOK_PUFF * (hl - 0.15) + LOOK_FACE * facing)
    s_ += 2 * CROWN_RISE * (hc - 0.5) + SIDE_GAIN * side + off - TUCK * tuck
    s_ = max(-1.0, min(1.0, s_))
    return LOOK_MID + (LOOK_UP * s_ ** CREST_POW if s_ > 0 else LOOK_DN * s_)


allz = [lc.z + s * rz for m in masses for lc, rx, rz in m[4] for s in (-1, 1)]
zmin_c, zmax_c = min(allz), max(allz)
allx = [lc.x + s * rx for m in masses for lc, rx, rz in m[4] for s in (-1, 1)]
xmid_c, xhalf_c = 0.5 * (min(allx) + max(allx)), 0.5 * (max(allx) - min(allx))
leaf_mean_area = (0.5 * (LEAF_L[0] + LEAF_L[1])) ** 2 * 0.5 * (LEAF_W[0] + LEAF_W[1]) * 0.62   # L x W x outline fill
leaf_count = core_tris = spray_count = fill_count = 0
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
        ico = bmesh.ops.create_icosphere(fbm, subdivisions=3 if rx >= 0.30 else 2, radius=1.0)["verts"]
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
                ax = unit(ax + nn * (srng.uniform(0.30, 0.65) if srng.random() < FEATHER else srng.uniform(0.03, 0.14)))
                fn = unit(nn * 0.62 + UP * 0.38 + Vector((srng.gauss(0, 0.07), srng.gauss(0, 0.07), srng.gauss(0, 0.04))))
                base = q - ax * (0.30 * L) + unit(ax.cross(nn)) * (sd * 0.12 * L)
                # authored light: height on the whole mass (crest over underside), with each lump's own top
                # a little lighter, and a small rise with height in the crown
                light = leaf_light(q, lc, rz, zb, zt, fn.z, shade_off, tucked(q, nn, mi, k)) + srng.uniform(-0.05, 0.05)
                light = max(0.0, min(1.0, light))
                col = 1 + light * 14
                add_leaf(base, ax, fn, L, L * srng.uniform(*LEAF_W), col, max(0.0, col - 0.5), form_n(nn, q))
                mleaf.append((base + ax * (0.44 * L), L))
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
            ax = unit(ax + nn * (srng.uniform(0.30, 0.65) if srng.random() < FEATHER else srng.uniform(0.05, 0.22)))
            fn = unit(nn * 0.62 + UP * 0.38 + Vector((srng.gauss(0, 0.07), srng.gauss(0, 0.07), srng.gauss(0, 0.04))))
            q = lobe_pt(lc, rx, rz, out, u, srng.uniform(0.96, 1.04))
            light = max(0.0, min(1.0, leaf_light(q, lc, rz, zb, zt, fn.z, shade_off, tucked(q, nn, mi, k)) + srng.uniform(-0.05, 0.05)))
            col = 1 + light * 14
            add_leaf(q - ax * (0.44 * L), ax, fn, L, L * srng.uniform(*LEAF_W), col, max(0.0, col - 0.5), form_n(nn, q))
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
# The foot, where six roots leave two hubs of the skin, is relaxed a little: this takes out the small folds the
# skin leaves between neighbouring roots. The relaxing also draws the wood in, so it fades out with height
# (full below 0.30 m, none from 0.62 m): an abrupt end would leave a step round the trunk.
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
FOOT_FULL, FOOT_END = 0.30, 0.62
relax([v for v in bm.verts if v.co.z < FOOT_END], int(os.environ.get("OP002_FOOT_RELAX", "12")),
      lambda p: smoothstep((FOOT_END - p.z) / (FOOT_END - FOOT_FULL)))
# The fork, where three limbs leave the trunk, is relaxed as well: this rounds the creases between the limbs and
# lets the trunk run into them as one soft flare. It fades in from 0.34 m under the fork and out again along the
# limbs, for the same reason.
HUB_Z = TRUNK[-1][2]
HUB_RELAX = int(os.environ.get("OP002_HUB_RELAX", "8"))
# The smoothing alone thins the limbs where they leave the fork (the leader came out pinched), so the relaxed
# wood is moved outwards again by 3 cm at full weight.
HUB_INFLATE = float(os.environ.get("OP002_HUB_INFLATE", "0.03"))
relax([v for v in bm.verts if HUB_Z - 0.34 < v.co.z < HUB_Z + 0.46 and math.hypot(v.co.x, v.co.y) < 0.62], HUB_RELAX,
      lambda p: smoothstep((p.z - (HUB_Z - 0.34)) / 0.28) * smoothstep((HUB_Z + 0.46 - p.z) / 0.16)
      * smoothstep((0.62 - math.hypot(p.x, p.y)) / 0.12), HUB_INFLATE)
# Profile: the skin and the relaxing leave the trunk thinnest at the knee and just under the fork and thickest
# half way up, the opposite of the reference's oak. The wood is therefore scaled about the trunk's axis, height by
# height: wider at the knee (OP001's width), a waist near 1 m, and a flare of about a sixth into the fork, kept
# inside 0.29 m of the pivot's axis up to 1.40 m. (height in m, gain); measured on the build before the gain.
PROFILE = [(0.20, 1.0), (0.25, 1.01), (0.30, 1.04), (0.35, 1.08), (0.40, 1.09), (0.45, 1.08), (0.50, 1.045),
           (0.55, 1.01), (0.65, 0.977), (0.80, 0.958), (0.95, 0.949), (1.05, 0.954), (1.15, 0.981), (1.20, 1.009),
           (1.25, 1.028), (1.30, 1.041), (1.35, 1.040), (1.40, 1.018), (1.45, 0.965), (1.50, 0.96), (1.55, 0.98),
           (1.60, 1.0)]


def lerp_table(tab, z, cols):
    for (z0, *a_), (z1, *b_) in zip(tab, tab[1:]):
        if z0 <= z <= z1:
            f = (z - z0) / (z1 - z0)
            return [a_[i] + (b_[i] - a_[i]) * f for i in cols]
    return None


AXIS = [(z_, x_, y_) for x_, y_, z_, r_ in TRUNK] + [(PROFILE[-1][0], TRUNK[-1][0], TRUNK[-1][1])]
for v in bm.verts:
    g_ = lerp_table(PROFILE, v.co.z, (0,))
    if g_ is None:
        continue
    ax_, ay_ = lerp_table(AXIS, v.co.z, (0, 1))
    dx_, dy_ = v.co.x - ax_, v.co.y - ay_
    g_ = 1 + (g_[0] - 1) * smoothstep((0.52 - math.hypot(dx_, dy_)) / 0.10)
    v.co.x, v.co.y = ax_ + dx_ * g_, ay_ + dy_ * g_
bm.to_mesh(trunk.data)
bm.free()
# Flutes: below 0.6 m the trunk swells towards each root and draws in between them, so every root runs up the
# trunk as a soft ridge and the foot widens into the roots instead of standing on them.
FLUTE, FLUTE_TOP, FLUTE_W = 0.15, 0.62, math.radians(27)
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
# The two subdivision levels round the trunk; the collapse then takes the triangles back out of the thin boughs
# and flat stretches, where they are not seen.
WOOD_RATIO = float(os.environ.get("OP002_WOOD_RATIO", "0.45"))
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
V_TILE = 4.2     # metres of wood the bark image spans along the wood; it does not repeat
U_REPS = 3       # bark tiles round a ring
if max(cum.values()) > V_TILE * 0.99:
    raise SystemExit("the longest path of wood is %.2f m, over the bark image's %.1f m" % (max(cum.values()), V_TILE))
BACK = Vector((0, 1, 0))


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
    if edges[k][1] in ROOT_IDS:      # a root keeps to the foot's earthy end of the image, earthier towards its toe
        along = max(0.01, 0.13 - 0.16 * max(0.0, cumlen(edges[k][0]) + t * ab.length - 0.2))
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


# deep green interior -> leaf green -> light yellow-green crest, read from the reference's oak (shade 2E4F23,
# middle 5C7E21, lit crest ECD853 to F2EA5D) with green kept above red throughout, because the native sun
# (ffe2b7) is warm and adds the yellow itself.
STOPS = [(0.0, "1A3A1F"), (0.27, "254F27"), (0.54, "386924"), (0.76, "588622"), (0.88, "8FB02A"), (0.95, "BCD03A"),
         (1.0, "D6E450")]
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


# Warm bark: a soft grain of ridges and grooves that runs along the wood and wanders a little, the earthier foot,
# and a gentle darkening at the two forks of the trunk. Periodic in u; v runs once along the wood.
BW, BH = 256, 1024
BARK = {"ridge": "B58552", "base": "9A6B3C", "groove": "6E4A2A", "earth": "6A5830"}
FORKS_M = (TRUNK[-1][2], LIMB["limb_leader"][2][2])
bark_rgb = {k: hexc(v) for k, v in BARK.items()}


def bark_fn(x, y):
    u, vm = x / BW, (y + 0.5) / BH * V_TILE          # vm: metres of wood from the foot
    w = 0.05 * math.sin(2 * math.pi * vm / 0.9) + 0.03 * math.sin(2 * math.pi * vm / 0.37 + 1.3)
    g = 0.50 * math.sin(2 * math.pi * 4 * (u + w)) + 0.30 * math.sin(2 * math.pi * 9 * (u + 0.6 * w) + 0.8) \
        + 0.20 * math.sin(2 * math.pi * (15 * u + 0.3 * math.sin(2 * math.pi * vm / 0.23)))
    g *= 1.0 - 0.60 * max(math.exp(-((vm - f) / 0.14) ** 2) for f in FORKS_M)     # the grain calms where the wood forks
    a, b = (bark_rgb["ridge"], 0.45 * g ** 1.2) if g >= 0 else (bark_rgb["groove"], 0.55 * (-g) ** 1.2)
    c = [bark_rgb["base"][i] * (1 - b) + a[i] * b for i in range(3)]
    k = 1.0 + 0.05 * min(1.0, max(0.0, (vm - 2.3) / 1.2))        # boughs a little lighter towards their ends
    for f in FORKS_M:
        k -= 0.10 * math.exp(-((vm - f) / 0.11) ** 2)
    e = 0.45 * max(0.0, 1 - vm / 0.16)
    c = [c[i] * k * (1 - e) + bark_rgb["earth"][i] * e for i in range(3)]
    return tuple(min(1.0, q) for q in c)


img_pal = make_image("oak_op002_palette", PAL_W, PAL_H, pal_fn)
img_bark = make_image("oak_op002_bark", BW, BH, bark_fn)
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


trunk.data.materials.append(make_mat("oak_op002_bark", img_bark, 0.86, 0.22))
foliage.data.materials.append(make_mat("oak_op002_foliage", img_pal, 0.72, 0.32))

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
A_NAT = math.radians(39.8)
nat = [(v.co.z * math.cos(A_NAT) + v.co.y * math.sin(A_NAT)) * 112.5 for v in foliage.data.vertices]
fx = [v.co.x for v in foliage.data.vertices]
band = [math.hypot(v.co.x, v.co.y) for v in trunk.data.vertices if 0.90 <= v.co.z <= 1.40]
head = [math.hypot(v.co.x, v.co.y) for v in trunk.data.vertices if 0.30 <= v.co.z <= 1.40]
low_out = [v.co.z for v in trunk.data.vertices if math.hypot(v.co.x, v.co.y) > 0.309 and v.co.z > 0.30]
info = {"version": VER, "seed": SEED,
        "native_px_above_pivot": [round(min(nat), 1), round(max(nat), 1)] if nat else None,
        "foliage_width_m": round(max(fx) - min(fx), 3) if fx else None,
        "foliage_lowest_m": round(min(v.co.z for v in foliage.data.vertices), 3) if fx else None,
        "wood_max_radius_0p90_to_1p40_m": round(max(band), 4), "wood_max_radius_0p30_to_1p40_m": round(max(head), 4),
        "wood_lowest_outside_0p309_above_0p30_m": round(min(low_out), 3) if low_out else None, "leaves": leaf_count, "sprays": spray_count, "fill_leaves": fill_count,
        "fill_r": FILL_R, "leaf_tris": LEAF_TRIS,
        "core_tris": core_tris, "core_depth": CORE_DEPTH,
        "core_pieces_30_tris_or_more": core_pieces[True], "core_pieces_under_30_tris": core_pieces[False], "leaf_len_m": LEAF_L, "cover": COVER,
        "masses": mass_rows, "lobes": sum(len(m[4]) for m in masses), "main_branches": len(branch),
        "twigs": len(twigs), "trunk_tris": tri(trunk), "foliage_tris": tri(foliage),
        "triangles": tri(trunk) + tri(foliage),
        "bounds_min_m": [round(v, 3) for v in mn], "bounds_max_m": [round(v, 3) for v in mx],
        "size_m": [round(b - a, 3) for a, b in zip(mn, mx)],
        "trunk_skin_radius_knee_m": TRUNK[2][3], "wood_collapse_ratio": WOOD_RATIO, "silhouette_only": SIL, "feather": FEATHER, "leaf_width_over_length": LEAF_W,
        "bark": {"v_span_m": V_TILE, "u_repeats": U_REPS, "image": [BW, BH], "forks_m": FORKS_M, "colours": BARK,
                 "longest_path_m": round(max(cum.values()), 3)},
        "palette_stops": STOPS, "palette_rows_hex": PAL_ROWS, "bark_mean_hex_8px_grid": hex8(bark_mean),
        "look": {"mid": LOOK_MID, "up": LOOK_UP, "down": LOOK_DN, "cluster": LOOK_CLUSTER, "puff": LOOK_PUFF,
                 "face": LOOK_FACE, "crest_pow": CREST_POW, "side_gain": SIDE_GAIN, "tuck": TUCK,
                 "crown_rise": CROWN_RISE, "normal_lobe": NRM_LOBE, "normal_mass": NRM_MASS, "core_dark": CORE_DARK},
        "fork_height_m": TRUNK[-1][2], "limbs": len(limb), "fork_relax_rounds": HUB_RELAX, "fork_inflate_m": HUB_INFLATE}
if SIL:     # the envelope in numbers: every lobe and the wood's skeleton, for measuring against the reference
    info["lobe_list"] = [{"mass": masses[mi][0], "centre_m": [round(v, 3) for v in lc], "rx_m": round(rx, 3), "rz_m": round(rz, 3)}
                         for mi, k, (lc, rx, rz) in all_lobes]
    info["skeleton"] = {"nodes": [[round(v, 3) for v in p_] + [round(r_, 3)] for p_, r_ in nodes], "edges": [list(e) for e in edges]}
print("BUILD_INFO", json.dumps({k: v for k, v in info.items() if k not in ("lobe_list", "skeleton")}))
with open(os.path.join(OUT, STEM + "_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
