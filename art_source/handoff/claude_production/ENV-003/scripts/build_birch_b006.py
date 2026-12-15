"""ENV-003 birch builder, B006 (Fable): B005's twin-trunk birch with a new crown of foliage.
Answers Codex's native review at dbbb3d6: in Godot B005 shows small isolated yellow balls at the ends of bare
poles, and at the comparison angle its big central opening and the even spacing between its lobes distract. Only
the foliage changes; B005 and every other packet stay as they are. Deterministic: the same seed and parameters give
the same mesh.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_birch_b006.py -- <out_dir> <birch_b005.blend> [seed]
  blender -t 1 -b <out_dir>/birch_b006.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/birch_b006.glb

Kept from B005, unchanged:
  wood       the trunk object is appended from birch_b005.blend as it is: the same vertices, faces, UVs, bark
             image and the material birch_bark. Only the object's name changes to B006.
  skeleton   B005's skeleton code is run with B005's seed (copied without a change, B005's masses included,
             because the twigs depend on them), so the builder knows where every trunk, branch and twig ends.
             It stops if one of them ends outside the new crown or away from the appended wood.
  material   birch_foliage with B005's settings (roughness 0.72, specular 0.32, back faces culled), opaque, no
             emission and no light painted in, so day and night lighting work as on B005.
New, the foliage:
  cascades   two uneven soft cascades, one on each trunk: the left lower and broader, falling further at its
             outer edge; the right taller. Each is a run of overlapping groups (16 named in LOBES, each with up to
             three smaller puffs on its upper and outer side), from a crown over its trunk's top down its outer
             side, with groups behind for the far side. The two inner shoulders reach over the upper fork and hang
             long loose tassels into it; small windows stay open under them and the lower fork and both pale
             stems stay clear.
  groups     each group is a lit, lumpy top (soft puffs raise its surface by up to about a fifth of its radius)
             over weeping tassels; its leaves cover it only down to a little below its middle.
  tassels    from the lower half of every group hang tassels of leaves, in bunches of one to four with gaps
             between the bunches; each leaf hangs below the one before, alternating sides, smaller and darker
             down the tassel, so the outline breaks into tapered drooping groups. A higher group's tassels fall
             over the next group down.
  bunches    the three front branch ends that carried B005's pendant balls (l_low, mid, r_low) carry small flat
             tops with long tassels instead: weeping bunches, not balls.
  leaves     birch leaves: a pointed diamond about 0.63 of its length wide, 0.078 to 0.104 m long, cupped,
             6 triangles (B005's: about as wide as long, 10 triangles), laid in sprays down each group from its
             top, with a fill pass where a group would show bare.
  cores      every group has a closed core at 0.84 of its radius, painted like the leaves over it and a little
             darker, so a view between leaves ends on foliage colour.
  paint      a new palette, written as sRGB values (B005 wrote linear values into an sRGB image, see the notes):
             cool olive green on the undersides, inside and down the tassels, yellow-olive on the body, pale
             lemon only on the tops of the highest groups. The authored light knows no compass direction.
  shading    every leaf is shaded mostly as a piece of its group and its cascade (custom normals), so a group
             reads as one soft form. A leaf's top and underside each lean at least a little towards their own
             side, so a leaf seen from behind does not render black.

Builds, in Blender Z-up metres, front towards -Y (Godot +Z), pivot on the ground midway between the two feet:
  ENV003_Birch_B006            identity root empty
    ENV003_Birch_B006_Trunk     material birch_bark      (B005's wood)
    ENV003_Birch_B006_Foliage   material birch_foliage
Writes birch_b006.blend and birch_b006_build_info.json into <out_dir>.
"""
import bpy, bmesh, math, random, sys, os, json, hashlib
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
B005_BLEND = os.path.abspath(argv[1]) if len(argv) > 1 else ""
SEED = int(argv[2]) if len(argv) > 2 else 5      # B005's seed: the skeleton below depends on it
VER = "B006"
NAME = f"ENV003_Birch_{VER}"
if not os.path.isfile(B005_BLEND):
    raise SystemExit("give the path of birch_b005.blend as the second argument")
os.makedirs(OUT, exist_ok=True)
rng = random.Random(SEED)
UP = Vector((0, 0, 1))


def env(name, default):
    """a trial value from the environment; the delivered files are built with the defaults"""
    return float(os.environ.get("B006_" + name, default))


# ================================================================ B005's skeleton, copied without a change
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


# Two trunks read from the approved reference: the left one leans left and straightens, the right one is thicker
# and leans slightly right. (x, y, z, radius); x is screen right in the review views, -y is towards the camera.
TRUNK_L = [(-0.136, 0.00, 0.00, 0.162), (-0.141, 0.00, 0.12, 0.127), (-0.170, 0.00, 0.40, 0.112),
           (-0.230, 0.01, 0.80, 0.102), (-0.270, 0.02, 1.15, 0.091), (-0.275, 0.03, 1.50, 0.078),
           (-0.250, 0.04, 1.80, 0.062), (-0.225, 0.07, 2.10, 0.045), (-0.300, 0.20, 2.37, 0.030)]
TRUNK_R = [(0.136, 0.00, 0.00, 0.196), (0.136, 0.00, 0.12, 0.155), (0.150, 0.00, 0.40, 0.141),
           (0.190, -0.01, 0.80, 0.128), (0.225, -0.01, 1.15, 0.114), (0.250, 0.00, 1.50, 0.101),
           (0.245, 0.01, 1.85, 0.081), (0.300, 0.10, 2.20, 0.056), (0.370, 0.27, 2.54, 0.034)]
tl = chain(TRUNK_L)
tr = chain(TRUNK_R)
FEET = (tl[0], tr[0])
for foot, azs in ((tl[0], (150, 215, 275)), (tr[0], (35, -30, 85))):
    p = nodes[foot][0]
    for az in azs:
        a = Vector((math.cos(math.radians(az + rng.uniform(-8, 8))), math.sin(math.radians(az)), 0))
        ln = rng.uniform(0.17, 0.22)
        m = add_node(p + a * ln * 0.5 + Vector((0, 0, 0.015)), 0.062)
        e = add_node(p + a * ln + Vector((0, 0, -0.07)), 0.030)
        edges += [(foot, m), (m, e)]
root_nodes = set(range(len(nodes)))

# Main branches: (start node, control point, end point, start radius, end radius). Each ends inside the mass it
# carries. They belong to the skinned mesh, so each splits out of its trunk.
BRANCH = {
    "left_low":   (tl[4], (-0.50, -0.04, 1.47), (-0.74, -0.08, 1.68), 0.042, 0.020),
    "mid_hang":   (tl[4], (-0.14, -0.10, 1.44), (-0.02, -0.22, 1.62), 0.030, 0.015),
    "up_left":    (tl[6], (-0.40, 0.10, 2.07), (-0.50, 0.24, 2.31), 0.034, 0.018),
    "back_left":  (tl[5], (-0.40, 0.36, 1.74), (-0.60, 0.72, 1.90), 0.032, 0.017),
    "right":      (tr[5], (0.52, -0.04, 1.64), (0.84, 0.00, 1.90), 0.046, 0.021),
    "top_left":   (tr[6], (0.18, 0.08, 2.18), (0.26, 0.33, 2.57), 0.040, 0.019),
    "top_right":  (tr[6], (0.48, 0.16, 2.10), (0.62, 0.41, 2.53), 0.036, 0.018),
    "back_mid":   (tr[5], (0.12, 0.46, 1.94), (-0.08, 0.90, 2.20), 0.034, 0.017),
    "back_right": (tr[4], (0.44, 0.40, 1.54), (0.58, 0.78, 1.80), 0.032, 0.016),
}
branch = {k: bezier_chain(s, c, e, r0, r1, 4) for k, (s, c, e, r0, r1) in BRANCH.items()}
skin_nodes = set(range(len(nodes)))

# ---------------------------------------------------------------- crown masses
# Ten masses: (centre, radius, height over width of the main lobe, bumps, tails, outer direction in plan).
# Centres stand further apart than the masses reach, so there is air between neighbours. The two big upper masses
# sit behind the plane of the forks, so the pale branches rise in front of them.
MASS = {
    "left_low":   ((-0.72, -0.14, 1.78), 0.36, 0.70, 4, 3, (-1.0, -0.3)),
    "upper_left": ((-0.48, 0.26, 2.44), 0.34, 0.68, 4, 2, (-0.6, -0.4)),
    "top":        ((0.47, 0.46, 2.66), 0.42, 0.66, 5, 2, (0.5, -0.5)),
    "right":      ((0.90, 0.00, 1.96), 0.32, 0.70, 3, 3, (1.0, -0.2)),
    "back_left":  ((-0.66, 0.78, 1.88), 0.26, 0.70, 3, 2, (-0.6, 1.0)),
    "back_mid":   ((-0.12, 1.00, 2.22), 0.28, 0.68, 3, 2, (0.0, 1.0)),
    "back_right": ((0.62, 0.90, 1.84), 0.25, 0.70, 2, 2, (0.6, 1.0)),
    # three small pendant pieces in front, each on its own twig
    "right_hang": ((0.56, -0.28, 1.56), 0.16, 0.90, 0, 2, (0.4, -1.0)),
    "mid_hang":   ((0.00, -0.27, 1.66), 0.17, 0.90, 0, 2, (0.0, -1.0)),
    "left_tail":  ((-0.46, -0.26, 1.34), 0.13, 0.90, -1, 1, (-0.3, -1.0)),
}
LONG_TAILS = ("left_low", "right")   # the two front side masses hang lowest, as in the reference
mrng = random.Random(SEED * 1000 + 17)
masses = []   # (key, centre, R, out, lobes[(centre, rx, rz)])


def hang(lobes, c, r, links):
    """a pendant chain: each link lower, smaller and a little aside; taller than wide"""
    for k in range(links):
        lobes.append((c, r, r * mrng.uniform(1.20, 1.45)))
        c = c - UP * (r * mrng.uniform(1.00, 1.25)) + Vector((mrng.uniform(-0.5, 0.5), mrng.uniform(-0.4, 0.4), 0)) * r
        r *= mrng.uniform(0.66, 0.80)


for key, (c, R, flat, n_bump, n_tail, o) in MASS.items():
    c = Vector(c)
    out = unit(Vector((o[0], o[1], 0)))
    lobes = [(c, 0.80 * R, 0.80 * R * flat)]
    a0 = mrng.uniform(0, 2 * math.pi)
    n_bump += 2
    for k in range(n_bump):      # bumps all round the main lobe, some above its top, some on its shoulders
        d = unit(rotate(out, UP, a0 + k * 2 * math.pi / n_bump + mrng.uniform(-0.35, 0.35)))
        r = R * mrng.uniform(0.40, 0.56)
        lc = c + d * (R * mrng.uniform(0.45, 0.68)) + UP * (R * flat * mrng.uniform(-0.38, 0.40))
        lobes.append((lc, r, r * mrng.uniform(0.78, 0.98)))
    for k in range(n_tail):      # tails: pendant chains from under the outer rim
        d = unit(rotate(out, UP, mrng.uniform(-1.3, 1.3)))
        r = R * mrng.uniform(0.30, 0.42)
        hang(lobes, c + d * (R * mrng.uniform(0.70, 0.92)) - UP * (R * flat * mrng.uniform(0.45, 0.70)), r,
             2 + (k == 0) + (key in LONG_TAILS))
    masses.append((key, c, R, out, lobes))
all_lobes = [(mi, k, l) for mi, m in enumerate(masses) for k, l in enumerate(m[4])]
# Finer twigs (tubes): two off each main branch, running on into the crown, and two that carry pendant pieces.
# A twig whose tip would stand outside every mass is left out.
def in_crown(q, lim=0.80):
    return any(((q - lc).x ** 2 + (q - lc).y ** 2) / rx ** 2 + (q - lc).z ** 2 / rz ** 2 < lim for _, _, (lc, rx, rz) in all_lobes)


twigs = []
for k, ch in branch.items():
    d = unit(nodes[ch[-1]][0] - nodes[ch[-2]][0])
    for j, s in enumerate((ch[2], ch[3])):
        sd = unit(rotate(d, UP, (1 if j else -1) * rng.uniform(0.55, 0.95)) + UP * rng.uniform(0.25, 0.60))
        ln = rng.uniform(0.20, 0.30)
        p0 = nodes[s][0]
        if in_crown(p0 + sd * ln):
            twigs.append(bezier_chain(s, p0 + sd * ln * 0.5 + UP * 0.03, p0 + sd * ln, 0.013, 0.007, 2, 0.006))
for s, end in ((branch["right"][1], (0.57, -0.27, 1.60)), (branch["left_low"][1], (-0.47, -0.25, 1.38))):
    p0 = nodes[s][0]
    twigs.append(bezier_chain(s, (p0 + Vector(end)) / 2 + UP * 0.06, end, 0.013, 0.007, 3, 0.006))
# ================================================================ end of B005's code
B005_LOBES = all_lobes      # B005's crown, used above only to choose the twigs; it is not built
WOOD_ENDS = {key: nodes[ids[-1]][0].copy() for key, ids in list(branch.items()) + [("trunk_left", tl), ("trunk_right", tr)]}
for i_, t_ in enumerate(twigs):
    WOOD_ENDS["twig%d" % i_] = nodes[t_[-1]][0].copy()

# ---------------------------------------------------------------- B006 crown: two uneven soft cascades
# Groups: (name, cascade, centre, rx, rz, bumps, typical tassel length (m), tassels per metre of rim, outward
# direction in plan). x is screen right in the native view, -y towards the camera, z up. Each group is a lit top
# with weeping tassels hanging from its lower half; the tassels of a higher group fall over the top of the next one
# down, so each side reads as one cascade. The left cascade is lower and broader and falls further at its outer
# edge; the right one is taller. The two inner shoulders reach over the upper fork and hang loose tassels into it.
LOBES = [
    # left cascade
    ("l_crown",   "left",  (-0.44, 0.22, 2.40), 0.34, 0.23, 3, 0.26, 11.0, (-0.5, -0.6)),
    ("l_inner",   "left",  (-0.18, 0.14, 2.28), 0.17, 0.14, 1, env("INNER_HANG", 0.56), env("INNER_DENS", 18.0), (1.0, -0.5)),
    ("l_outer",   "left",  (-0.76, 0.04, 2.08), 0.27, 0.25, 2, 0.38, 12.0, (-1.0, -0.3)),
    ("l_side",    "left",  (-0.84, -0.10, 1.74), 0.24, 0.24, 2, 0.42, 13.0, (-1.0, -0.6)),
    ("l_low",     "left",  (-0.50, -0.24, 1.42), 0.13, 0.09, 0, 0.42, 20.0, (-0.3, -1.0)),
    ("l_back",    "left",  (-0.58, 0.64, 1.96), 0.26, 0.23, 2, 0.30, 9.0, (-0.6, 1.0)),
    ("l_back_up", "left",  (-0.34, 0.52, 2.20), 0.24, 0.21, 2, 0.22, 7.0, (-0.3, 1.0)),
    ("mid",       "left",  (-0.04, -0.22, 1.66), 0.11, 0.08, 0, 0.34, 20.0, (0.1, -1.0)),
    # right cascade
    ("r_crown",   "right", (0.42, 0.40, 2.64), 0.40, 0.27, 3, 0.26, 11.0, (0.4, -0.6)),
    ("r_inner",   "right", (0.12, 0.22, 2.40), 0.17, 0.15, 1, env("INNER_HANG", 0.56), env("INNER_DENS", 18.0), (-1.0, -0.5)),
    ("r_outer",   "right", (0.80, 0.18, 2.30), 0.28, 0.26, 2, 0.38, 12.0, (1.0, -0.3)),
    ("r_side",    "right", (0.92, -0.04, 1.94), 0.25, 0.25, 2, 0.44, 13.0, (1.0, -0.5)),
    ("r_low",     "right", (0.62, -0.25, 1.66), 0.12, 0.09, 0, 0.40, 20.0, (0.3, -1.0)),
    ("r_back",    "right", (0.60, 0.80, 1.94), 0.26, 0.24, 2, 0.30, 9.0, (0.6, 1.0)),
    ("r_back_up", "right", (0.30, 0.72, 2.30), 0.27, 0.22, 2, 0.22, 7.0, (0.2, 1.0)),
    ("back_mid",  "right", (-0.08, 0.86, 2.08), 0.25, 0.22, 2, 0.25, 7.0, (-0.2, 1.0)),
]
crng = random.Random(SEED * 1000 + 61)
lobes = []    # dict: name, cascade, c, rx, rz, out, hang, dens, main
for name, casc, c, rx, rz, n_bump, hang, dens, o in LOBES:
    c = Vector(c)
    out = Vector((o[0], o[1], 0)).normalized()
    lobes.append({"name": name, "cascade": casc, "c": c, "rx": rx, "rz": rz, "out": out, "hang": hang, "dens": dens,
                  "main": True})
    a0 = crng.uniform(-0.5, 0.5)
    for k in range(n_bump):      # a few smaller puffs on the outer and upper side: an uneven, lumpy top
        d = (Matrix.Rotation(a0 + (k - (n_bump - 1) / 2) * 1.15 + crng.uniform(-0.3, 0.3), 3, UP) @ out).normalized()
        r = rx * crng.uniform(0.42, 0.58)
        bc = c + d * (rx * crng.uniform(0.52, 0.72)) + UP * (rz * crng.uniform(-0.20, 0.45))
        lobes.append({"name": "%s_bump%d" % (name, k), "cascade": casc, "c": bc, "rx": r, "rz": r * crng.uniform(0.80, 0.96),
                      "out": d, "hang": hang * 0.7, "dens": dens * 0.6, "main": False})


def ell(q, lb):
    rel = q - lb["c"]
    return (rel.x ** 2 + rel.y ** 2) / lb["rx"] ** 2 + rel.z ** 2 / lb["rz"] ** 2


def inside_other(q, k, lim=0.92):
    return any(j != k and ell(q, lb) < lim for j, lb in enumerate(lobes))


# Every trunk, branch and twig ends inside the new crown, and the copied skeleton is the appended wood's
END_LIM = 0.85
wood_cover = {}
for key, p in WOOD_ENDS.items():
    e = min(ell(p, lb) for lb in lobes)
    wood_cover[key] = round(e, 3)
    if e >= END_LIM:
        raise SystemExit(f"wood '{key}' ends outside the crown at {tuple(round(v, 2) for v in p)} ({e:.2f})")

# ---------------------------------------------------------------- foliage
PAL_W, PAL_H = 16, 8
fbm = bmesh.new()
fuv = fbm.loops.layers.uv.new("UVMap")
fsn = fbm.verts.layers.float_vector.new("shade_n")     # shading normal of every vertex, applied after meshing


def pal_uv(col, row):
    col = max(0, min(PAL_W - 1, int(col)))
    row = max(0, min(PAL_H - 1, int(row)))
    return ((col + 0.5) / PAL_W, (row + 0.5) / PAL_H)


# Birch leaf: a pointed diamond, widest at 0.4 of its length, cupped, round a raised midrib point. Top: a 4-triangle
# fan; underside: 2 triangles wound to face away, on their own corners so they carry their own shading normal. 6
# triangles (B005's leaf: 10).
OUTLINE = [(0.0, 0.0), (0.40, 0.50), (1.0, 0.0), (0.40, -0.50)]
LEAF_TRIS = 6
LEAF_L = (env("LEAF_L0", 0.078), env("LEAF_L1", 0.104))   # metres (B005: 0.092 to 0.120)
LEAF_W = (0.58, 0.68)          # width over length (B005: 0.92 to 1.05)
SPRAY_N = (3, 6)               # leaves per spray
COVER = env("COVER", 0.90)     # spray leaf area laid per unit of exposed lobe area
STEP = 0.62                    # a spray's next leaf starts this share of a leaf length further down
TOP_BIAS = 1.30
RIM = env("RIM", 1.70)         # lowest polar angle a spray may reach on its group (rad from the top)
CAP_MIN = 1.80
FILL_R = env("FILL_R", 0.40)   # a leaf covers its group within this share of its length round its middle
FILL_CELL = 0.0018             # square metres of group surface per point tested by the fill
TAS_TH = (env("TAS_TH0", 1.20), env("TAS_TH1", 1.75))          # tassels leave a group between these polar angles
TAS_SPREAD = 2.20              # and within this many radians of its outward direction
TAS_STEP = env("TAS_STEP", 0.32)   # a tassel's next leaf hangs this share of a leaf length lower
TAS_TAPER = 0.40               # the last leaf of a tassel is this much smaller than the first
TAS_SIDE = 0.30                # leaves alternate this share of a leaf length to either side of the tassel's line
TAS_GAP = 0.25                 # chance that a bunch's place on the rim is left empty
TAS_BUNCH = 2.5                # tassels per bunch, on average
TAS_DENS = env("TAS_DENS", 1.5)    # all groups' tassel counts are scaled by this
TAS_DARK = env("TAS_DARK", 0.20)   # a tassel's last leaf is this much darker than its first (light, 0 to 1)
Z_FLOOR = 1.05                 # no leaf hangs lower than this
CORE_DEPTH = env("CORE_DEPTH", 0.84)
CORE_DARK = 0.07
UNDER_DARK = 2.2               # an underside sits this many palette columns under its top
LOOK_MID, LOOK_UP, LOOK_DN = env("LOOK_MID", 0.46), env("LOOK_UP", 0.42), env("LOOK_DN", 0.36)
NRM_FORM = env("NRM_FORM", 0.80)   # a leaf's shading normal: this share of its form's normal
NRM_CASC = env("NRM_CASC", 0.35)   # a form's normal: this share of its cascade's
NRM_SIDE = env("NRM_SIDE", 0.15)   # a side's shading normal leans at least this far (cosine) to the side it shades
srng = random.Random(SEED * 1000 + 43)

casc_box = {}
for casc in ("left", "right"):
    ls = [lb for lb in lobes if lb["cascade"] == casc]
    lo = Vector([min(lb["c"][i] - (lb["rx"] if i < 2 else lb["rz"]) for lb in ls) for i in range(3)])
    hi = Vector([max(lb["c"][i] + (lb["rx"] if i < 2 else lb["rz"]) for lb in ls) for i in range(3)])
    casc_box[casc] = (lo, hi, (lo + hi) / 2, (hi - lo) / 2)
allz = [lb["c"].z + s * lb["rz"] for lb in lobes for s in (-1, 1)]
zmin_c, zmax_c = min(allz), max(allz)


def form_normal(q, lb):
    rel = q - lb["c"]
    nl = Vector((rel.x / lb["rx"] ** 2, rel.y / lb["rx"] ** 2, rel.z / lb["rz"] ** 2)).normalized()
    lo, hi, cc, hs = casc_box[lb["cascade"]]
    rc = q - cc
    nc = Vector((rc.x / hs.x ** 2, rc.y / hs.y ** 2, rc.z / hs.z ** 2)).normalized()
    return (nl * (1 - NRM_CASC) + nc * NRM_CASC).normalized()


def leaf_light(z, lb, facing):
    """authored light, 0 to 1: height on its group (each group's top lit), height on its cascade, a small rise with
    height in the crown. No term knows a compass direction."""
    lo, hi, cc, hs = casc_box[lb["cascade"]]
    hm = 2 * (z - lo.z) / (hi.z - lo.z) - 1
    hl = max(-1.0, min(1.0, (z - lb["c"].z) / lb["rz"]))
    hc = (z - zmin_c) / (zmax_c - zmin_c)
    s_ = max(-1.0, min(1.0, 1.25 * (0.40 * hm + 0.50 * hl + 0.10 * facing) + 0.02))
    return LOOK_MID + (LOOK_UP if s_ > 0 else LOOK_DN) * s_ + 0.10 * (hc - 0.5)


def col_of(light):
    return 1.0 + max(0.0, min(1.0, light)) * 14.0


def side_normal(shade, face):
    """shade, leant just far enough towards the face's side that it never points away from that side. With the
    top's normal on both sides, a leaf seen from behind rendered black in Blender wherever the form's normal
    pointed away from the camera (B006's first full render: tassels on the far rim)."""
    d = shade.dot(face)
    return shade if d >= NRM_SIDE else (shade + face * (NRM_SIDE - d)).normalized()


def add_leaf(base, axis, nrm, L, W, col, form):
    axis = axis.normalized()
    nrm = (nrm - axis * nrm.dot(axis)).normalized()
    shade = (form * NRM_FORM + nrm * (1 - NRM_FORM)).normalized()
    shade_top, shade_under = side_normal(shade, nrm), side_normal(shade, -nrm)
    side = axis.cross(nrm).normalized()
    cup = 0.16 * W
    vs, us = [], []
    for x, y in OUTLINE:
        p = base + axis * (x * L) + side * (y * W) - nrm * (cup * (abs(y) / 0.50) ** 1.4) - nrm * (0.10 * L * x * x)
        v = fbm.verts.new(p)
        v[fsn] = shade_top
        vs.append((v, x))
        u = fbm.verts.new(p)
        u[fsn] = shade_under
        us.append((u, x))
    top = fbm.verts.new(base + axis * (0.42 * L) + nrm * (0.07 * W))
    top[fsn] = shade_top
    n = len(vs)
    for k in range(n):
        a, xa = vs[k]
        b, xb = vs[(k + 1) % n]
        f = fbm.faces.new((a, b, top))
        f.smooth = True
        for lp in f.loops:
            xx = 0.42 if lp.vert is top else (xa if lp.vert is a else xb)
            lp[fuv].uv = pal_uv(col, xx * (PAL_H - 1) + 0.2)
    under = max(0.0, col - UNDER_DARK)
    for tri in ((2, 1, 0), (0, 3, 2)):
        f = fbm.faces.new([us[t][0] for t in tri])
        f.smooth = True
        for lp, t in zip(f.loops, tri):
            lp[fuv].uv = pal_uv(under, us[t][1] * (PAL_H - 1) + 0.2)


def sphere_dirs(n, off, bias=1.0):
    ga = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        zz = 1 - 2 * ((i + 0.5) / n) ** bias
        rr = math.sqrt(max(0.0, 1 - zz * zz))
        th = ga * i + off
        yield Vector((rr * math.cos(th), rr * math.sin(th), zz))


def polar_dir(th, ph):
    return Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))


LUMP_N = (4, 6)                 # soft puffs on every group's upper and outer side
LUMP_A = env("LUMP_A", 0.20)   # how far a puff stands out, as a share of the group's radius
LUMP_S = 0.55                  # a puff's width, in radians on the group
lrng = random.Random(SEED * 1000 + 71)
BUNCHES = ("l_low", "mid", "r_low")     # the three low groups: a small flat top over long tassels, no puffs
for lb in lobes:
    lb["lumps"] = [(polar_dir(lrng.uniform(0.5, 1.7), lrng.uniform(0, 2 * math.pi)), LUMP_A * lrng.uniform(0.6, 1.2))
                   for _ in range(lrng.randint(*LUMP_N))] if lb["name"] not in BUNCHES else []


def lump(lb, u):
    return 1.0 + sum(a * math.exp(-((u - d).length / LUMP_S) ** 2) for d, a in lb["lumps"])


def lobe_pt(lb, u, depth=1.0):
    return lb["c"] + Vector((u.x * lb["rx"], u.y * lb["rx"], u.z * lb["rz"])) * (depth * lump(lb, u.normalized()))


def downslope(lb, u, th, ph):
    nn = Vector((u.x / lb["rx"], u.y / lb["rx"], u.z / lb["rz"])).normalized()
    t = polar_dir(th + 0.05, ph) - polar_dir(th - 0.05, ph)
    t = t - nn * t.dot(nn)
    return nn, (t.normalized() if t.length > 1e-6 else perp(nn))


leaf_mean_area = (0.5 * (LEAF_L[0] + LEAF_L[1])) ** 2 * (0.5 * (LEAF_W[0] + LEAF_W[1])) * 0.50
counts = {"spray_leaves": 0, "fill_leaves": 0, "tassel_leaves": 0, "sprays": 0, "tassels": 0, "core_tris": 0,
          "core_tris_dropped": 0}
lobe_rows = []
placed_leaves = []    # (middle, length) of every leaf, for the fill pass
for k, lb in enumerate(lobes):
    rx, rz = lb["rx"], lb["rz"]
    rm = 0.5 * (rx + rz)
    rim_k = 1.60 if lb["name"] in BUNCHES else RIM      # a bunch's leaves cover only its top; tassels hang below
    nl_before = counts["spray_leaves"] + counts["fill_leaves"] + counts["tassel_leaves"]
    # the closed core
    ico = bmesh.ops.create_icosphere(fbm, subdivisions=3 if rx >= 0.20 else 2, radius=1.0)["verts"]
    cfaces = {f for v in ico for f in v.link_faces}
    for v in ico:
        u = v.co.normalized()
        v.co = lobe_pt(lb, u, CORE_DEPTH * (1 + srng.uniform(-0.08, 0.08)))
        v[fsn] = form_normal(v.co, lb)
    drop = []
    for f in sorted(cfaces, key=lambda f: f.index):
        if all(inside_other(v.co, k, CORE_DEPTH ** 2 * 0.90) for v in f.verts):
            drop.append(f)
            counts["core_tris_dropped"] += 1
            continue
        fc = f.calc_center_median()
        light = leaf_light(fc.z, lb, 0.3) - CORE_DARK + srng.uniform(-0.03, 0.03)
        for lp in f.loops:
            lp[fuv].uv = pal_uv(col_of(light) - 1.0, 2)
        f.smooth = True
        counts["core_tris"] += 1
    bmesh.ops.delete(fbm, geom=drop, context="FACES")
    # sprays from the top down
    dirs = list(sphere_dirs(240, srng.random() * 2 * math.pi))
    exp = [u for u in dirs if math.acos(max(-1, min(1, u.z))) < rim_k and not inside_other(lobe_pt(lb, u), k)]
    p_ = 1.6
    area = 4 * math.pi * ((rx ** (2 * p_) + 2 * (rx * rz) ** p_) / 3) ** (1 / p_) * len(exp) / len(dirs)
    nleaf = max(5, round(COVER * area / leaf_mean_area))
    starts = [u for u in sphere_dirs(max(5, round(nleaf / 4.5)), srng.random() * 2 * math.pi, TOP_BIAS)
              if math.acos(max(-1, min(1, u.z))) < CAP_MIN]
    srng.shuffle(starts)
    starts = [polar_dir(0.15, srng.uniform(0, 6.283))] + starts
    placed, si = 0, 0
    while placed < nleaf and starts and si <= 6 * len(starts):
        u0 = starts[si % len(starts)]
        si += 1
        th = math.acos(max(-1, min(1, u0.z))) + srng.uniform(-0.08, 0.08)
        ph = math.atan2(u0.y, u0.x) + srng.uniform(-0.25, 0.25)
        if inside_other(lobe_pt(lb, polar_dir(th, ph)), k):
            continue
        m = srng.randint(*SPRAY_N)
        twist = srng.uniform(-0.8, 0.8)
        side0 = 1 if srng.random() < 0.5 else -1
        counts["sprays"] += 1
        for j in range(m):
            if placed >= nleaf or th > rim_k:
                break
            L = srng.uniform(*LEAF_L) * (0.88 + 0.18 * math.sin(math.pi * (j + 0.5) / m))
            u = polar_dir(th, ph)
            q = lobe_pt(lb, u, 1.0 + 0.04 * j / max(1, m - 1) + srng.uniform(-0.03, 0.04))
            if inside_other(q, k) or q.z < Z_FLOOR:
                break
            nn, tdn = downslope(lb, u, th, ph)
            sd = side0 * (1 if j % 2 == 0 else -1)
            ax = (Matrix.Rotation(sd * math.radians(srng.uniform(12, 42)), 3, nn) @ tdn)
            ax = (ax + nn * srng.uniform(0.03, 0.12)).normalized()
            fn = (nn * 0.62 + UP * 0.38 + Vector((srng.gauss(0, 0.07), srng.gauss(0, 0.07), srng.gauss(0, 0.04)))).normalized()
            base = q - ax * (0.30 * L) + ax.cross(nn).normalized() * (sd * 0.12 * L)
            light = leaf_light(q.z, lb, fn.z) + srng.uniform(-0.025, 0.025)
            add_leaf(base, ax, fn, L, L * srng.uniform(*LEAF_W), col_of(light), form_normal(q, lb))
            placed_leaves.append((base + ax * (0.42 * L), L))
            placed += 1
            counts["spray_leaves"] += 1
            th += (STEP * L) / rm * srng.uniform(0.85, 1.1)
            ph += twist * (STEP * L) / (rm * max(0.35, math.sin(th)))
    # weeping tassels from the group's lower half: each leaf hangs below the one before and is smaller, and darker
    rim_len = rx * 2 * TAS_SPREAD
    n_tas = max(1, round(lb["dens"] * TAS_DENS * rim_len))
    az0 = math.atan2(lb["out"].y, lb["out"].x)
    n_bunch = max(1, round(n_tas / TAS_BUNCH))
    places = []        # (azimuth, polar angle, length): bunches of 1 to 4 tassels with gaps between the bunches
    for b in range(n_bunch):
        if srng.random() < TAS_GAP:
            continue
        phb = az0 + TAS_SPREAD * ((b + srng.uniform(0.25, 0.75)) / n_bunch * 2 - 1)
        thb = srng.uniform(*TAS_TH)
        lenb = lb["hang"] * srng.uniform(0.45, 1.30)
        for _ in range(srng.randint(1, 4)):
            places.append((phb + srng.gauss(0, 0.07) * (1 + 0.5 / max(rx, 0.1)) * 0.3, thb + srng.uniform(-0.12, 0.12),
                           lenb * srng.uniform(0.70, 1.15)))
    for ph, th, length in places:
        u = polar_dir(th, ph)
        p = lobe_pt(lb, u, srng.uniform(0.97, 1.03))
        if inside_other(p, k, 0.85) or inside_other(p - UP * 0.08, k, 1.0) or p.z < Z_FLOOR + 0.1:
            continue                    # (a tassel would lie on another group's surface: none there)
        nn, _ = downslope(lb, u, th, ph)
        out_h = Vector((nn.x, nn.y, 0))
        out_h = out_h.normalized() if out_h.length > 1e-6 else lb["out"]
        L0 = srng.uniform(*LEAF_L) * 1.02
        n = max(3, round(length / (TAS_STEP * L0 * (1 - TAS_TAPER / 2))))
        side0 = 1 if srng.random() < 0.5 else -1
        light0 = leaf_light(p.z, lb, 0.6) + 0.06
        sway = Vector((srng.gauss(0, 0.10), srng.gauss(0, 0.10), 0))
        d = (out_h * 0.30 - UP + sway).normalized()
        sdir = out_h.cross(UP).normalized()
        counts["tassels"] += 1
        for j in range(n):
            f_ = j / max(1, n - 1)
            L = L0 * (1.0 - TAS_TAPER * f_)
            d = (d * 0.7 + (out_h * 0.05 - UP) * 0.3).normalized()      # it curls in to hang straight down
            p = p + d * (TAS_STEP * L * srng.uniform(0.80, 1.25))
            if p.z < Z_FLOOR or inside_other(p, k, 0.70):
                break
            sd = side0 * (1 if j % 2 == 0 else -1)
            fn = (out_h * 0.72 + UP * 0.28 + Vector((srng.gauss(0, 0.06), srng.gauss(0, 0.06), 0))).normalized()
            ax = (Matrix.Rotation(sd * math.radians(srng.uniform(14, 34)), 3, fn) @ d).normalized()
            base = p + sdir * (sd * TAS_SIDE * L * srng.uniform(0.6, 1.3)) - ax * (0.15 * L)
            light = light0 - TAS_DARK * f_ + srng.uniform(-0.025, 0.025)
            add_leaf(base, ax, fn, L, L * srng.uniform(*LEAF_W), col_of(light), form_normal(lobe_pt(lb, u), lb))
            counts["tassel_leaves"] += 1
    # fill: wherever no leaf lies over a point of the exposed surface, one more leaf
    reach = max(rx, rz) * 1.2 + 0.15
    near = [(cc, L) for cc, L in placed_leaves if (cc - lb["c"]).length < reach]
    ns = max(60, min(700, round(4 * math.pi * rm * rm / FILL_CELL)))
    for u in sphere_dirs(ns, srng.random() * 2 * math.pi):
        th = math.acos(max(-1, min(1, u.z)))
        if th > rim_k:
            continue
        p = lobe_pt(lb, u)
        if inside_other(p, k) or p.z < Z_FLOOR or any((p - cc).length < FILL_R * L for cc, L in near):
            continue
        L = srng.uniform(*LEAF_L)
        ph = math.atan2(u.y, u.x)
        nn, tdn = downslope(lb, u, th, ph)
        ax = (Matrix.Rotation(math.radians(srng.uniform(-45, 45)), 3, nn) @ tdn)
        ax = (ax + nn * srng.uniform(0.03, 0.12)).normalized()
        fn = (nn * 0.62 + UP * 0.38 + Vector((srng.gauss(0, 0.07), srng.gauss(0, 0.07), srng.gauss(0, 0.04)))).normalized()
        q = lobe_pt(lb, u, srng.uniform(0.94, 1.00))
        light = leaf_light(q.z, lb, fn.z) + srng.uniform(-0.025, 0.025)
        add_leaf(q - ax * (0.42 * L), ax, fn, L, L * srng.uniform(*LEAF_W), col_of(light), form_normal(q, lb))
        near.append((q, L))
        placed_leaves.append((q, L))
        counts["fill_leaves"] += 1
    lobe_rows.append({"group": lb["name"], "cascade": lb["cascade"], "centre_m": [round(v, 3) for v in lb["c"]],
                      "rx_m": round(rx, 3), "rz_m": round(rz, 3), "tassel_length_m": round(lb["hang"], 3),
                      "tassels_per_m_of_rim": round(lb["dens"] * TAS_DENS, 2), "puffs": len(lb["lumps"]),
                      "leaves": counts["spray_leaves"] + counts["fill_leaves"] + counts["tassel_leaves"] - nl_before})

fme = bpy.data.meshes.new(f"{NAME}_Foliage")
fbm.to_mesh(fme)
fbm.free()
sn_attr = fme.attributes["shade_n"]
shade_n = [tuple(d.vector) for d in sn_attr.data]
fme.attributes.remove(sn_attr)
fme.use_auto_smooth = True
fme.normals_split_custom_set_from_vertices(shade_n)
foliage = bpy.data.objects.new(f"{NAME}_Foliage", fme)
scene.collection.objects.link(foliage)

# ---------------------------------------------------------------- wood: B005's trunk object, appended as it is
with bpy.data.libraries.load(B005_BLEND, link=False) as (src_, dst):
    if "ENV003_Birch_B005_Trunk" not in src_.objects:
        raise SystemExit("birch_b005.blend has no ENV003_Birch_B005_Trunk")
    dst.objects = ["ENV003_Birch_B005_Trunk"]
trunk = dst.objects[0]
for o in list(bpy.data.objects):          # the trunk's old parent comes along with it; it is not wanted
    if o is not trunk and o.name.startswith("ENV003_Birch_B005"):
        bpy.data.objects.remove(o)
trunk.parent = None
if any(abs(trunk.matrix_world[i][j] - (1.0 if i == j else 0.0)) > 1e-9 for i in range(4) for j in range(4)):
    raise SystemExit("B005's trunk does not have an identity transform")
scene.collection.objects.link(trunk)
trunk.name = f"{NAME}_Trunk"
trunk.data.name = f"{NAME}_Trunk"
if len(trunk.data.materials) != 1 or trunk.data.materials[0].name != "birch_bark":
    raise SystemExit("B005's trunk does not carry the single material birch_bark")
bark_imgs = [n.image for n in trunk.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE"]
if len(bark_imgs) != 1 or bark_imgs[0].name != "birch_bark_b005":
    raise SystemExit("birch_bark does not carry the single image birch_bark_b005")
trunk_tris = sum(len(q.vertices) - 2 for q in trunk.data.polygons)
# the copied skeleton is the appended wood's: every wood end lies at the tip of the wood mesh
tv = [v.co.copy() for v in trunk.data.vertices]
wood_tip_gap = {}
for key, p in WOOD_ENDS.items():
    dmin = min((v - p).length for v in tv)
    wood_tip_gap[key] = round(dmin, 4)
    if dmin > 0.05:
        raise SystemExit(f"the skeleton's end '{key}' is {dmin:.3f} m from B005's wood: the skeleton is not B005's")


# ---------------------------------------------------------------- palette and foliage material
def make_image(name, w, h, fn):
    """fn gives sRGB colour, 0 to 1, written as it is into a byte image in the sRGB colour space"""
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


# cool olive green inside and below -> yellow-olive body -> pale lemon at the crests (authored sRGB)
STOPS = [(0.0, "2B3812"), (0.20, "465418"), (0.42, "6E791E"), (0.62, "9C9E26"), (0.80, "BDBC2C"),
         (0.92, "D8D23C"), (1.0, "F2EA62")]
stops = [(t, hexc(h)) for t, h in STOPS]


def pal_fn(x, y):
    t = x / (PAL_W - 1)
    for k in range(len(stops) - 1):
        if stops[k][0] <= t <= stops[k + 1][0]:
            a, b = stops[k], stops[k + 1]
            f = (t - a[0]) / (b[0] - a[0])
            c = [a[1][i] * (1 - f) + b[1][i] * f for i in range(3)]
            break
    tip = y / (PAL_H - 1)          # place along the leaf, base to tip: the tip a little lighter
    m = 0.93 + 0.10 * tip
    return (min(1.0, c[0] * m + 0.01 * tip), min(1.0, c[1] * m), c[2] * (m - 0.03 * tip))


pal_img = make_image("birch_foliage_palette", PAL_W, PAL_H, pal_fn)
fmat = bpy.data.materials.new("birch_foliage")
fmat.use_nodes = True
fmat.use_backface_culling = True
nt = fmat.node_tree
bsdf = nt.nodes["Principled BSDF"]
tex = nt.nodes.new("ShaderNodeTexImage")
tex.image = pal_img
tex.interpolation = "Linear"
nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.72
bsdf.inputs["Specular"].default_value = 0.32
bsdf.inputs["Metallic"].default_value = 0.0
foliage.data.materials.append(fmat)

root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
for o in (trunk, foliage):
    o.parent = root

# ---------------------------------------------------------------- save
bpy.context.preferences.filepaths.save_version = 0      # no .blend1 beside the file
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "birch_b006.blend"), compress=True)

allv = [v.co for o in (trunk, foliage) for v in o.data.vertices]
mn = [min(v[i] for v in allv) for i in range(3)]
mx = [max(v[i] for v in allv) for i in range(3)]
fv = [v.co for v in foliage.data.vertices]
tri = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons)
leaves = counts["spray_leaves"] + counts["fill_leaves"] + counts["tassel_leaves"]
info = {"version": VER, "seed": SEED,
        "wood_from": {"file": os.path.basename(B005_BLEND), "sha256": hashlib.sha256(open(B005_BLEND, "rb").read()).hexdigest(),
                      "object": "ENV003_Birch_B005_Trunk", "triangles": trunk_tris},
        "wood_ends_inside_crown": wood_cover, "wood_end_limit": END_LIM, "wood_tip_gap_m": wood_tip_gap,
        "leaves": leaves, **counts, "leaf_tris": LEAF_TRIS * leaves, "leaf_tris_each": LEAF_TRIS,
        "groups": len(lobes), "main_groups": len(LOBES), "group_list": lobe_rows,
        "cascades": {c: {"top_m": round(casc_box[c][1].z, 3), "bottom_m": round(casc_box[c][0].z, 3),
                         "x_m": [round(casc_box[c][0].x, 3), round(casc_box[c][1].x, 3)]} for c in casc_box},
        "foliage_lowest_m": round(min(v.z for v in fv), 3),
        "trunk_tris": tri(trunk), "foliage_tris": tri(foliage), "triangles": tri(trunk) + tri(foliage),
        "bounds_min_m": [round(v, 3) for v in mn], "bounds_max_m": [round(v, 3) for v in mx],
        "size_m": [round(b - a, 3) for a, b in zip(mn, mx)],
        "params": {"leaf_len_m": LEAF_L, "leaf_width_over_length": LEAF_W, "spray_n": SPRAY_N, "cover": COVER,
                   "step": STEP, "rim": RIM, "fill_r": FILL_R, "tassel_polar_rad": TAS_TH, "tassel_spread_rad": TAS_SPREAD,
                   "tassel_step": TAS_STEP, "tassel_taper": TAS_TAPER, "tassel_side": TAS_SIDE, "tassel_gap": TAS_GAP,
                   "tassel_dark": TAS_DARK, "tassel_bunch": TAS_BUNCH, "tassel_density_scale": TAS_DENS,
                   "puffs_per_group": LUMP_N, "puff_height": LUMP_A, "puff_width_rad": LUMP_S, "bunch_rim": 1.60,
                   "z_floor_m": Z_FLOOR, "core_depth": CORE_DEPTH, "core_dark": CORE_DARK, "under_dark_columns": UNDER_DARK,
                   "look": [LOOK_MID, LOOK_UP, LOOK_DN], "normal_form": NRM_FORM, "normal_cascade": NRM_CASC,
                   "normal_side_min_cos": NRM_SIDE},
        "palette_stops": STOPS, "palette_encoding": "sRGB values as authored",
        "palette_rows_hex": [["%02X%02X%02X" % tuple(round(v * 255) for v in pal_fn(x, y)) for x in range(PAL_W)]
                             for y in range(PAL_H)]}
print("BUILD_INFO", json.dumps({k: v for k, v in info.items() if k not in ("group_list", "palette_rows_hex", "wood_tip_gap_m")}))
with open(os.path.join(OUT, "birch_b006_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
