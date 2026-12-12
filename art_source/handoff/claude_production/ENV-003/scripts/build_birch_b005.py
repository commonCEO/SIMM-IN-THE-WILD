"""ENV-003 birch builder, B005 (Fable): compact twin-trunk birch for the primary foreground birch slot.
Answers Codex's dispatch at 7366533. Deterministic: the same seed and parameters give the same mesh.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_birch_b005.py -- <out_dir> [seed]
  blender -t 1 -b <out_dir>/birch_b005.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/birch_b005.glb

A rebuild at the size the approved reference shows beside the player, not a scaled B004. Kept from B004 and its
two studies (../birch_b004_studies/STUDY_NOTES.md): hanging leaf sprays laid on lobes, the 10-triangle leaf with
study 2's rounder outline, a small palette image for the foliage and a tiling bark image. New:
  size      built at final size, 2.9 m tall and 2.4 m wide; no fit factors
  trunks    two trunks, each with its own foot and low root flare, 0.27 m apart at the ground, the right one
            thicker (0.26 m against 0.21 m at 0.4 m, measured on the mesh); they lean apart in a V across the
            review views
  wood      nine main branches are part of the skinned trunk mesh, so they split out of the trunks; finer twigs
            are five-sided tubes; all wood ends inside a mass (the builder stops if one does not)
  crown     ten masses placed by hand from the reference, radius 0.13 to 0.42 m, with air between neighbours. Each is a main lobe with
            its own bumps round it and its own pendant tails under its rim, so no two outlines are alike. The
            two big upper masses sit behind the plane of the forks, so the pale branches rise in front of them.
  cores     every lobe has a closed core at 0.72 of its radius, painted like the leaves over it and a little
            darker. The view between leaves ends on foliage colour and never passes through a mass. B004 and
            the studies had no cores and closed the view with a second, inner shell of leaves, at more triangles.
  leaves    0.092 to 0.120 m, sprays denser towards each lobe's top; a leaf is skipped where it would lie inside
            any other lobe of the crown
  fill      after the sprays, points all over each lobe's exposed surface are tested, and where no leaf lies over
            a point one more hanging leaf is laid there. Without the fill about a fifth of the visible foliage
            was bare core (birch_cover_pass.py); with it about a thirtieth.
  paint     soft yellow-olive on each mass's crest and on each lobe's top, greener below and inside
  bark      a few small brown-grey flecks, wider than tall, on a pale grain that runs along the trunk
  bark UVs  laid on the final trunk mesh, after the cut at the ground, face by face from the nearest piece of
            skeleton, so no vertex numbering is carried across the cut and no face mixes two pieces of wood

Builds, in Blender Z-up metres, front towards -Y (Godot +Z), pivot on the ground midway between the two feet:
  ENV003_Birch_B005            identity root empty
    ENV003_Birch_B005_Trunk     material birch_bark
    ENV003_Birch_B005_Foliage   material birch_foliage
Writes birch_b005.blend and birch_b005_build_info.json into <out_dir>.
"""
import bpy, bmesh, math, random, sys, os, json
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
SEED = int(argv[1]) if len(argv) > 1 else 5
VER = "B005"
NAME = f"ENV003_Birch_{VER}"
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
for key, ids in list(branch.items()) + [("trunk_left", tl), ("trunk_right", tr)] + [("twig", t) for t in twigs]:
    if not in_crown(nodes[ids[-1]][0], 0.90):
        raise SystemExit(f"wood '{key}' ends outside every crown mass at {tuple(round(v, 2) for v in nodes[ids[-1]][0])}")

# ---------------------------------------------------------------- foliage: hanging sprays of small leaves
PAL_W, PAL_H = 16, 8
fbm = bmesh.new()
fuv = fbm.loops.layers.uv.new("UVMap")


def pal_uv(col, row):
    col = max(0, min(PAL_W - 1, int(col)))
    row = max(0, min(PAL_H - 1, int(row)))
    return ((col + 0.5) / PAL_W, (row + 0.5) / PAL_H)


# Leaf (study 2's outline on B004's master): closed, cupped, rounded leaf. Top: 6-triangle fan round a raised
# midrib point; underside: 4 triangles wound to face away. 10 triangles.
OUTLINE = [(0.0, 0.0), (0.20, 0.42), (0.66, 0.46), (1.0, 0.0), (0.66, -0.46), (0.20, -0.42)]
LEAF_TRIS = 10


def add_leaf(base, axis, nrm, L, W, col, under_col):
    axis = unit(axis)
    nrm = unit(nrm - axis * nrm.dot(axis))
    side = axis.cross(nrm).normalized()
    cup = 0.18 * W
    vs = []
    for x, y in OUTLINE:
        p = base + axis * (x * L) + side * (y * W) - nrm * (cup * (abs(y) / 0.40) ** 1.4) - nrm * (0.08 * L * x * x)
        vs.append((fbm.verts.new(p), x))
    top = fbm.verts.new(base + axis * (0.44 * L) + nrm * (0.08 * W))
    n = len(vs)
    for k in range(n):
        a, xa = vs[k]
        b, xb = vs[(k + 1) % n]
        f = fbm.faces.new((a, b, top))
        f.smooth = True
        for lp in f.loops:
            xx = 0.44 if lp.vert is top else (xa if lp.vert is a else xb)
            lp[fuv].uv = pal_uv(col, xx * (PAL_H - 1) + 0.2)
    for tri in ((3, 2, 1), (3, 1, 0), (0, 5, 4), (0, 4, 3)):
        f = fbm.faces.new([vs[t][0] for t in tri])
        f.smooth = True
        for lp, t in zip(f.loops, tri):
            lp[fuv].uv = pal_uv(under_col, vs[t][1] * (PAL_H - 1) + 0.2)


LEAF_L = (0.092, 0.120)   # leaf length in metres; as wide as long
SPRAY_N = (3, 5)          # leaves per spray
COVER = float(os.environ.get("B005_COVER", "1.0"))    # spray leaf area laid per unit of exposed lobe area
CORE_DARK = 0.10          # the core's light sits this far under a leaf's at the same place
CORE_DEPTH = 0.72         # each lobe has a closed core at this share of its radius, so no view passes through a mass
TOP_BIAS = 1.35           # spray starts crowd towards each lobe's top, which the camera sees most
STEP = 0.60               # a spray's next leaf starts this share of a leaf length further down
RIM = 2.85                # lowest polar angle a spray may reach (rad from the top)
CAP_MIN = 2.40            # sprays start only above this polar angle
LOOK_MID, LOOK_UP, LOOK_DN = 0.62, 0.36, 0.30
FILL_R = float(os.environ.get("B005_FILL_R", "0.52"))   # a leaf counts as covering the lobe within this share of its length round its centre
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


def leaf_light(z, lc, rz, zb, zt, facing):
    """authored light, 0 to 1: height on the whole mass, each lobe's own top a little lighter, a small rise with
    height in the crown"""
    hm = 2 * (z - zb) / (zt - zb) - 1
    hl = max(-1.0, min(1.0, (z - lc.z) / rz))
    hc = (z - zmin_c) / (zmax_c - zmin_c)
    s_ = max(-1.0, min(1.0, 1.25 * (0.58 * hm + 0.32 * hl + 0.10 * facing) + 0.05))
    return LOOK_MID + (LOOK_UP if s_ > 0 else LOOK_DN) * s_ + 0.10 * (hc - 0.5)


allz = [lc.z + s * rz for m in masses for lc, rx, rz in m[4] for s in (-1, 1)]
zmin_c, zmax_c = min(allz), max(allz)
leaf_mean_area = (0.5 * (LEAF_L[0] + LEAF_L[1])) ** 2 * 0.98 * 0.62   # L x W x outline fill
leaf_count = core_tris = spray_count = fill_count = 0
mass_rows = []
for mi, (key, c, R, out, lobes) in enumerate(masses):
    zt = max(lc.z + rz for lc, rx, rz in lobes)
    zb = min(lc.z - rz for lc, rx, rz in lobes)
    m_leaves = 0
    mleaf = []    # (centre, length) of every leaf laid on this mass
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
            v.co = lobe_pt(lc, rx, rz, out, unit(v.co), CORE_DEPTH * (1 + srng.uniform(-0.09, 0.09)))
        drop = []
        for f in sorted(cfaces, key=lambda f: f.index):
            if all(inside_other(v.co, mi, k, CORE_DEPTH ** 2 * 0.90) for v in f.verts):
                drop.append(f)
                continue
            fc = f.calc_center_median()
            light = leaf_light(fc.z, lc, rz, zb, zt, 0.3) - CORE_DARK + srng.uniform(-0.04, 0.04)
            for lp in f.loops:
                lp[fuv].uv = pal_uv(3 + max(0.0, min(1.0, light)) * 12, 2)
            f.smooth = True
            core_tris += 1
        bmesh.ops.delete(fbm, geom=drop, context="FACES")
        nleaf = n_out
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
                ax = unit(ax + nn * srng.uniform(0.03, 0.14))
                fn = unit(nn * 0.62 + UP * 0.38 + Vector((srng.gauss(0, 0.07), srng.gauss(0, 0.07), srng.gauss(0, 0.04))))
                base = q - ax * (0.30 * L) + unit(ax.cross(nn)) * (sd * 0.12 * L)
                # authored light: height on the whole mass (crest over underside), with each lump's own top
                # a little lighter, and a small rise with height in the crown
                light = leaf_light(q.z, lc, rz, zb, zt, fn.z) + srng.uniform(-0.025, 0.025)
                light = max(0.0, min(1.0, light))
                col = 3 + light * 12
                add_leaf(base, ax, fn, L, L * srng.uniform(0.92, 1.05), col, max(0.0, col - 0.5))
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
            if th > RIM:
                continue
            p = lobe_pt(lc, rx, rz, out, u)
            if inside_other(p, mi, k) or any((p - cc).length < FILL_R * L for cc, L in near):
                continue
            L = srng.uniform(*LEAF_L)
            ph = math.atan2(u.y, u.x)
            nn = unit(Vector((u.x / rx, u.y / rx, u.z / rz)))
            tdn = unit(polar_dir(th + 0.05, ph) - polar_dir(th - 0.05, ph))
            tdn = unit(tdn - nn * tdn.dot(nn)) if tdn.length > 1e-6 else perp(nn)
            ax = rotate(tdn, nn, math.radians(srng.uniform(-45, 45)))
            ax = unit(ax + nn * srng.uniform(0.03, 0.14))
            fn = unit(nn * 0.62 + UP * 0.38 + Vector((srng.gauss(0, 0.07), srng.gauss(0, 0.07), srng.gauss(0, 0.04))))
            q = lobe_pt(lc, rx, rz, out, u, srng.uniform(0.94, 1.00))
            light = max(0.0, min(1.0, leaf_light(q.z, lc, rz, zb, zt, fn.z) + srng.uniform(-0.025, 0.025)))
            col = 3 + light * 12
            add_leaf(q - ax * (0.44 * L), ax, fn, L, L * srng.uniform(0.92, 1.05), col, max(0.0, col - 0.5))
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
    for i in ids:
        sv = m.skin_vertices[0].data[remap[i]]
        sv.radius = (nodes[i][1], nodes[i][1])
        sv.use_root = i in FEET
    sb = o.modifiers.new("sub", "SUBSURF")
    sb.levels = 1
    sb.render_levels = 1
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
par_of = {j: i for i, j in edges}
wood = tube_mesh("twigs_tmp", [[par_of[ch[0]]] + ch for ch in twigs])
bpy.ops.object.select_all(action="DESELECT")
wood.select_set(True)
trunk.select_set(True)
bpy.context.view_layer.objects.active = trunk
bpy.ops.object.join()

# Cut at the ground first, then lay the bark on the final mesh, face by face: each face takes the skeleton
# segment nearest to its centre, and its corners take u round that segment (two tiles round a ring) and v along
# the wood from that trunk's foot. One face never mixes two segments, so no face is smeared where a branch
# leaves a trunk; the bark changes segment along face edges instead.
bm = bmesh.new()
bm.from_mesh(trunk.data)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, -0.02),
                       plane_no=(0, 0, 1), clear_inner=True)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])   # tube caps and cut faces
seg_a = [nodes[i][0] for i, j in edges]
seg_b = [nodes[j][0] for i, j in edges]
cum = {f: 0.0 for f in FEET}


def cumlen(i):
    if i not in cum:
        cum[i] = cumlen(par_of[i]) + (nodes[i][0] - nodes[par_of[i]][0]).length
    return cum[i]


for i in range(len(nodes)):
    cumlen(i)
V_TILE = 1.4     # metres of wood per bark tile along the trunk
U_REPS = 2       # bark tiles round a ring
BACK = Vector((0, 1, 0))


def nearest_seg(p):
    best = (1e9, 0)
    for k in range(len(edges)):
        a, b = seg_a[k], seg_b[k]
        ab = b - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
        dd = (a + ab * t - p).length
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
    v = (cumlen(edges[k][0]) + t * ab.length) / V_TILE
    return [u, v, rel_p.length]


uvl = bm.loops.layers.uv.new("UVMap")
for f in bm.faces:
    k = nearest_seg(f.calc_center_median())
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


def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexc(h):
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


# green interior -> olive -> soft yellow-olive crest
STOPS = [(0.0, "5E7A2A"), (0.25, "86A034"), (0.5, "AEBB3C"), (0.72, "CDD044"), (0.88, "E0DA50"), (1.0, "ECE570")]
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
    m = 0.90 + 0.14 * tip
    c = [min(1.0, c[0] * m + 0.02 * tip), min(1.0, c[1] * m), c[2] * (m - 0.04 * tip)]
    return tuple(srgb_to_lin(v) for v in c)


# Pale bark: a grain that runs along the trunk (it changes round the ring and hardly along it), faint paper bands
# across it, and a few small flecks, wider than tall. Periodic in u and v.
BW, BH = 256, 512
BARK = {"ivory": "ECE6D8", "warm": "D8CDB8", "band": "CFC6B6", "fleck": "4A3F37"}
krng = random.Random(SEED * 31 + 5)
MARKS = [(krng.random(), krng.random(), krng.uniform(0.055, 0.125), krng.uniform(0.0055, 0.0090), krng.uniform(0.80, 1.0))
         for _ in range(10)]


def bark_fn(x, y):
    u, v = x / BW, y / BH
    ivory, warm, band, fleck = (hexc(BARK[k]) for k in ("ivory", "warm", "band", "fleck"))
    g = 0.5 + 0.30 * math.sin(2 * math.pi * (3 * u + 0.10 * math.sin(2 * math.pi * v))) \
        + 0.20 * math.sin(2 * math.pi * (7 * u + 0.25 + 0.06 * math.sin(2 * math.pi * 2 * v)))
    g = max(0.0, min(1.0, g))
    c = [ivory[i] * (1 - 0.45 * g) + warm[i] * 0.45 * g for i in range(3)]
    b = max(0.0, math.sin(2 * math.pi * (7 * v + 0.11 * math.sin(2 * math.pi * 3 * v) + 0.04 * math.sin(2 * math.pi * 2 * u)))) ** 14
    c = [c[i] * (1 - 0.20 * b) + band[i] * 0.20 * b for i in range(3)]
    m = 0.0
    for mu, mv, w, h, s in MARKS:
        du = min(abs(u - mu), 1 - abs(u - mu)) / w
        dv = min(abs(v - mv), 1 - abs(v - mv)) / h
        d = du * du + dv * dv
        if d < 1.0:
            m = max(m, s * (1.0 - d) ** 0.7)
    c = [c[i] * (1 - m) + fleck[i] * m for i in range(3)]
    return tuple(srgb_to_lin(q) for q in c)


img_pal = make_image("birch_foliage_palette", PAL_W, PAL_H, pal_fn)
img_bark = make_image("birch_bark_b005", BW, BH, bark_fn)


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


trunk.data.materials.append(make_mat("birch_bark", img_bark, 0.82, 0.25))
foliage.data.materials.append(make_mat("birch_foliage", img_pal, 0.72, 0.32))

root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
for o in (trunk, foliage):
    o.parent = root

# ---------------------------------------------------------------- save
bpy.context.preferences.filepaths.save_version = 0      # no .blend1 beside the file
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "birch_b005.blend"), compress=True)

allv = [v.co for o in (trunk, foliage) for v in o.data.vertices]
mn = [min(v[i] for v in allv) for i in range(3)]
mx = [max(v[i] for v in allv) for i in range(3)]
tri = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons)
info = {"version": VER, "seed": SEED, "leaves": leaf_count, "sprays": spray_count, "fill_leaves": fill_count,
        "fill_r": FILL_R, "leaf_tris": LEAF_TRIS,
        "core_tris": core_tris, "core_depth": CORE_DEPTH, "leaf_len_m": LEAF_L, "cover": COVER,
        "masses": mass_rows, "lobes": sum(len(m[4]) for m in masses), "main_branches": len(branch),
        "twigs": len(twigs), "trunk_tris": tri(trunk), "foliage_tris": tri(foliage),
        "triangles": tri(trunk) + tri(foliage),
        "bounds_min_m": [round(v, 3) for v in mn], "bounds_max_m": [round(v, 3) for v in mx],
        "size_m": [round(b - a, 3) for a, b in zip(mn, mx)],
        "trunk_radius_knee_m": {"left": TRUNK_L[2][3], "right": TRUNK_R[2][3]},
        "bark": {"v_tile_m": V_TILE, "u_repeats": U_REPS, "image": [BW, BH], "flecks": len(MARKS), "colours": BARK},
        "palette_stops": STOPS}
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, "birch_b005_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
