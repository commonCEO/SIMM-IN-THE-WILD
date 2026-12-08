"""ENV-003 birch builder, B004 line (Fable): whole-birch REVIEW with closed groups of small-leaf sprays.
Answers Codex's dispatch at 80047fd. Deterministic: same seed and parameters give the same mesh.

Run headless:
  blender -b --factory-startup --python-exit-code 1 -P build_birch_b004.py -- <out_dir> B004 11

Held from B003 (build_birch_b003.py, seed 11): the skeleton (trunk, fork, stems, branches, twigs, roots), the bark,
the materials, the 40 group anchors and their 130 lobes (same random stream up to the foliage), and B003's plan and
height fit factors, so the trunk mesh and pivot are B003's. Changed: the foliage only.
  - No support cores. Each lobe is covered by short hanging sprays of 4 to 7 small closed leaves that start on the
    lobe and run down its meridian, alternating and overlapping, tips lifted; a sparser darker inner shell of sprays
    closes the view through the lobe. Leaf count per lobe follows its exposed area.
  - New 10-triangle leaf master (ovate-rhombic, pointed, cupped; B003: 6 triangles).
  - Authored colour per leaf: its height and facing on its own lobe plus crown height give one ramp (warm
    yellow-green tops and shoulders, middle greens, cooler underside); inner shell deep green, not near black.

Builds, in Blender Z-up metres with the trunk base at the origin:
  ENV003_Birch_B004            identity root empty
    ENV003_Birch_B004_Trunk     material birch_bark (B003's)
    ENV003_Birch_B004_Foliage   material birch_foliage
Writes birch_b004_review.blend, .glb and build info into <out_dir>. Rendering is render_tree.py.
"""
import bpy, bmesh, math, random, sys, os, json
from mathutils import Vector, Matrix, noise

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
VER = argv[1] if len(argv) > 1 else "B004"
SEED = int(argv[2]) if len(argv) > 2 else 11
VARIANT = "review"   # B004 is a REVIEW mesh (Codex: about 50k to 65k allowed, no game version now)
os.makedirs(OUT, exist_ok=True)
rng = random.Random(SEED)
UP = Vector((0, 0, 1))
G_R = 0.27        # base group radius (pre-fit metres); unequal per group
G_SEP = 0.80      # groups closer than this times the larger radius are skipped
G_MAX = 58        # hard cap on the number of groups
VERT = 0.80       # lobes are a little flatter than round
FORK_TOP = 2.75   # no group centres in the fork's open V below this height
TARGET = {"x": 3.0, "y": 3.0, "z": 5.0}   # review-only envelope agreed by Codex at 34ff808
NAME = f"ENV003_Birch_{VER}"
REACH = 0.74   # B002 used 0.70; longer arching branches carry the wider crown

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


def from_az_el(az, el):
    az, el = math.radians(az), math.radians(el)
    return Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))


# ---------------------------------------------------------------- skeleton
nodes, edges = [], []


def add_node(p, r):
    nodes.append((Vector(p), r))
    return len(nodes) - 1


def bezier_chain(start, ctrl, end, r0, r1, segs, jitter=0.02):
    p0 = nodes[start][0]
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


# Trunk: slim, gently S-curved, leaning to -X above the fork so the two stems part across the reference view.
TRUNK = [(0.00, 0.00, 0.00, 0.21), (0.00, 0.00, 0.16, 0.16), (0.01, 0.00, 0.45, 0.135), (0.02, 0.01, 0.85, 0.125),
         (0.02, 0.01, 1.25, 0.118), (0.00, 0.00, 1.65, 0.108), (-0.04, -0.01, 2.05, 0.098), (-0.08, -0.02, 2.45, 0.088),
         (-0.12, -0.02, 2.85, 0.078), (-0.15, -0.01, 3.25, 0.068), (-0.17, 0.00, 3.65, 0.057),
         (-0.18, 0.01, 4.05, 0.046), (-0.18, 0.02, 4.45, 0.035), (-0.17, 0.03, 4.80, 0.026)]
trunk_ids = []
for x, y, z, r in TRUNK:
    i = add_node((x, y, z), r)
    if trunk_ids:
        edges.append((trunk_ids[-1], i))
    trunk_ids.append(i)
n_base = trunk_ids[0]

for az, ln in ((20, 0.34), (115, 0.26), (200, 0.31), (290, 0.24)):
    a = from_az_el(az + rng.uniform(-10, 10), 0)
    m = add_node(a * ln * 0.5 + Vector((0, 0, 0.06)), 0.075)
    e = add_node(a * ln + Vector((0, 0, -0.04)), 0.04)
    edges += [(trunk_ids[1] if az > 100 else n_base, m), (m, e)]

# Second stem forks at about 1.25 m towards +X, so the fork is side-on to the reference camera (which looks along +Y).
stem2 = bezier_chain(trunk_ids[4], Vector((0.30, 0.00, 1.80)), Vector((0.50, 0.03, 4.25)), 0.088, 0.024, 7, 0.015)
stem_nodes = set(range(len(TRUNK) + 8)) | set(stem2)

# Branches: unequal, not in rings. Longer towards +Y and -Y so the plan stays square with the fork along X.
Z0, Z1 = 1.45, 4.60
branches = []
az = rng.uniform(0, 360)
z = Z0
while z < Z1:
    az = (az + 137.5 + rng.uniform(-45, 45)) % 360
    t = (z - Z0) / (Z1 - Z0)
    env = math.sin(math.pi * (0.16 + 0.74 * t)) ** 0.7
    side = 0.84 + 0.40 * abs(math.sin(math.radians(az)))
    L = REACH * env * side * rng.uniform(0.78, 1.08)
    cx = math.cos(math.radians(az))
    # each branch picks a stem; outer sides favour their own stem, but both stems also grow inwards so the two
    # crowns join over the fork instead of standing as two columns
    own = stem2 if cx > 0 else trunk_ids
    inward = z > 2.7 and rng.random() < 0.38       # inward growth only above the fork's open V
    pool = trunk_ids if z < 1.9 else ((trunk_ids if own is stem2 else stem2) if inward else own)
    if inward:
        L *= 0.62
    start = min(pool, key=lambda q: abs(nodes[q][0].z - z))
    p0 = nodes[start][0]
    d = from_az_el(az, 0)
    el = math.radians(rng.uniform(30, 50))
    ctrl = p0 + d * L * 0.45 + UP * L * math.tan(el) * 0.55
    end = p0 + d * L + UP * L * rng.uniform(0.05, 0.22)
    r0 = min(nodes[start][1] * 0.50, 0.011 + 0.017 * L)
    ch = bezier_chain(start, ctrl, end, r0, 0.010, 4)
    branches.append((ch, L, d))
    z += rng.uniform(0.10, 0.20)

# Fine twigs: two or three per branch, hanging down and sideways; the drooping sprays hang from them.
twigs = []
for ch, L, d in branches:
    n_tw = 2 if L < 0.55 else 3
    for j in range(n_tw):
        s = ch[1 + j]
        p0 = nodes[s][0]
        sd = unit(rotate(d, UP, (-1 if j % 2 else 1) * rng.uniform(0.5, 1.1)))
        tl = L * rng.uniform(0.28, 0.42)
        end = p0 + sd * tl + UP * (-tl * rng.uniform(0.25, 0.55))
        ctrl = p0 + sd * tl * 0.5 + UP * tl * 0.10
        twigs.append((bezier_chain(s, ctrl, end, 0.010, 0.008, 2, 0.01), tl, sd))

# ---------------------------------------------------------------- foliage
rng = random.Random(SEED * 1000 + 17)   # foliage stream: the skeleton above is identical for both variants
PAL_W, PAL_H = 16, 8
fbm = bmesh.new()
fuv = fbm.loops.layers.uv.new("UVMap")


def pal_uv(col, row):
    col = max(0, min(PAL_W - 1, int(col)))
    row = max(0, min(PAL_H - 1, int(row)))
    return ((col + 0.5) / PAL_W, (row + 0.5) / PAL_H)


# Birch leaf master (B004): closed, cupped ovate-rhombic leaf with a pointed tip, 6-point outline. Top: a 6-triangle
# fan round a raised midrib point; underside: 4 triangles, wound to face away. 10 triangles (B003: 6).
OUTLINE = [(0.0, 0.0), (0.26, 0.40), (0.62, 0.36), (1.0, 0.0), (0.62, -0.36), (0.26, -0.40)]
LEAF_TRIS = 10


def add_leaf(base, axis, nrm, L, W, col, under_col=None):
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
    uc = (col - 4) if under_col is None else under_col
    for tri in ((3, 2, 1), (3, 1, 0), (0, 5, 4), (0, 4, 3)):   # underside, wound away from the top
        f = fbm.faces.new([vs[t][0] for t in tri])
        f.smooth = True
        for lp, t in zip(f.loops, tri):
            lp[fuv].uv = pal_uv(uc, vs[t][1] * (PAL_H - 1) + 0.2)


# Groups: fewer, unequal, rounded masses hanging from branch tips, twig tips and both stem tops. Each group is a short
# chain of overlapping lobes running outward and down (the droop), so it reads as one soft drooping mass rather than a
# ball or a curtain of strands. Small leaves cover the union surface of the lobes (points inside another lobe of the same
# group are skipped); a thinner, darker layer of leaves sits nested inside for depth.
cands = []   # (point, outward dir, weight)
for tip, d in ((nodes[trunk_ids[-1]][0], Vector((-1, 0, 0))), (nodes[stem2[-1]][0], Vector((1, 0, 0)))):
    cands.append((tip + UP * 0.02, d, 1.7))
for ch, L, d in branches:
    cands.append((nodes[ch[-1]][0], d, 0.8 + 0.5 * L))
for ch, tl, sd in twigs:
    cands.append((nodes[ch[-1]][0], sd, 0.6 + 0.6 * tl))
for ch, L, d in branches:
    cands.append((nodes[ch[2]][0], d, 0.45))
cands.sort(key=lambda c: -c[2])

groups = []   # (anchor, out, R)
for p, d, w in cands:
    R = G_R * (0.70 + 0.45 * w) * rng.uniform(0.80, 1.15)
    if rng.random() < 0.25:
        R *= 1.30
    out = unit(Vector((d.x, d.y, 0)))
    c = p + out * 0.20 * R - UP * 0.25 * R
    if c.z < FORK_TOP and abs(c.x - 0.18) < 0.38 and abs(c.y) < 0.45:
        continue   # keep the open V between the two stems clear
    if c.y < 0 and -0.15 - R < c.x < 0.55 + R and 0.50 < c.z + 0.90 * c.y < 2.55:
        continue   # keep the reference camera's line of sight (from -Y, 42 deg down) to the fork clear
    if any((c - g[0]).length < G_SEP * max(R, g[2]) for g in groups):
        continue
    groups.append((c, out, R))
    if len(groups) >= G_MAX:
        break

lobes_all = []
for c, out, R in groups:
    n_l = 2 if R < 0.9 * G_R else (3 if R < 1.25 * G_R else 4)
    side = unit(out.cross(UP))
    lobes = []
    for k in range(n_l):
        f = k / max(1, n_l - 1)
        lc = c + out * (0.42 * R * k) - UP * (0.34 * R * k ** 1.25) + side * rng.uniform(-0.25, 0.25) * R * (k > 0)
        lr = R * (1.0 - 0.22 * f) * rng.uniform(0.86, 1.04)
        lobes.append((lc, lr))
    lobes_all.append(lobes)

allc = [l[0] for lobes in lobes_all for l in lobes]
zmin_c = min(q.z for q in allc) - 0.3
zmax_c = max(q.z for q in allc) + 0.3
crown_c = sum(allc, Vector()) / len(allc)


def inside_other(q, lobes, k):
    for j, (lc, lr) in enumerate(lobes):
        if j == k:
            continue
        rel = q - lc
        if (rel.x ** 2 + rel.y ** 2) / lr ** 2 + rel.z ** 2 / (VERT * lr) ** 2 < 0.92:
            return True
    return False


def sphere_dirs(n):
    ga = math.pi * (3 - math.sqrt(5))
    off = rng.random() * 2 * math.pi
    for i in range(n):
        zz = 1 - 2 * (i + 0.5) / n
        rr = math.sqrt(max(0.0, 1 - zz * zz))
        th = ga * i + off
        yield Vector((rr * math.cos(th), rr * math.sin(th), zz))


# ---------------------------------------------------------------- B004 foliage: closed groups of short leaf sprays
# Same groups and lobes as B003 (same anchors, same random stream up to here), so the crown keeps B003's branch
# direction, droop and deliberate gaps between groups. What changes is how a lobe is covered: no support core. Each
# lobe's exposed surface (outside the group's other lobes, down to the drooping lower rim) is tiled with short
# hanging sprays of 4 to 7 small leaves; each spray starts on the lobe and runs down its meridian, leaves alternate
# left and right and overlap their neighbours, tips lifted off the surface. A sparser inner shell of darker sprays
# closes the view through the lobe. Leaf count follows each lobe's exposed area, so cover is even.
LEAF_L = (0.150, 0.190)   # pre-fit leaf length (about 0.13 to 0.16 m after the held B003 fit; B003 0.09 to 0.12)
SPRAY_N = (3, 5)          # leaves per spray
COVER = 1.38              # leaf area laid per unit of exposed lobe area (overlap); sets the cost
INNER_SHARE = 0.15        # inner shell leaves against outer, at INNER_DEPTH of the lobe radius
INNER_DEPTH = 0.66
RIM = 2.12                # lowest polar angle a spray may reach (rad from the top): the drooping rim
CAP_MIN = 1.85            # spray starts only above this polar angle
LOOK_GAIN, LOOK_MID, LOOK_UP, LOOK_DN, LOOK_H = 1.5, 0.56, 0.40, 0.30, 0.18
srng = random.Random(SEED * 1000 + 41)


def lobe_pt(lc, lr, out, u, depth=1.0):
    outw = Vector((u.x, u.y, 0)).dot(out)
    droop = 0.30 * lr * max(0.0, outw) * (0.6 - 0.4 * u.z)
    return lc + Vector((u.x * lr, u.y * lr, u.z * VERT * lr)) * depth - UP * droop


def polar_dir(th, ph):
    return Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))


leaf_mean_area = (0.5 * (LEAF_L[0] + LEAF_L[1])) ** 2 * 0.76 * 0.62   # L x W x outline fill
leaf_count = inner_leaf_count = spray_count = 0
look_s = []
lobe_rows = []
for gi, ((c, out, R), lobes) in enumerate(zip(groups, lobes_all)):
    for k, (lc, lr) in enumerate(lobes):
        # exposed area of this lobe: share of its surface (down to the rim) outside the group's other lobes
        dirs = list(sphere_dirs(240))
        exp = [u for u in dirs if math.acos(max(-1, min(1, u.z))) < RIM and
               not inside_other(lobe_pt(lc, lr, out, u), lobes, k)]
        area = 4 * math.pi * lr * lr * 0.87 * len(exp) / len(dirs)
        n_out = max(6, round(COVER * area / leaf_mean_area))
        lobe_rows.append({"group": gi, "lobe": k, "r": round(lr, 3), "exposed": round(len(exp) / len(dirs), 3), "leaves": n_out})
        for layer, depth, nleaf, dark in ((0, 1.0, n_out, 0.0), (1, INNER_DEPTH, round(n_out * INNER_SHARE), 0.14)):
            placed = 0
            starts = [u for u in sphere_dirs(max(6, round(nleaf / 5.2)))
                      if math.acos(max(-1, min(1, u.z))) < CAP_MIN]
            srng.shuffle(starts)
            si = 0
            while placed < nleaf and starts:
                u0 = starts[si % len(starts)]
                si += 1
                if si > 6 * len(starts):
                    break
                th = math.acos(max(-1, min(1, u0.z))) + srng.uniform(-0.08, 0.08)
                ph = math.atan2(u0.y, u0.x) + srng.uniform(-0.25, 0.25)
                if layer == 0 and inside_other(lobe_pt(lc, lr, out, polar_dir(th, ph)), lobes, k):
                    continue
                m = srng.randint(*SPRAY_N)
                twist = srng.uniform(-0.9, 0.9)       # sprays wander round the lobe, not straight down
                side0 = 1 if srng.random() < 0.5 else -1
                spray_count += 1
                for j in range(m):
                    if placed >= nleaf or th > RIM:
                        break
                    L = srng.uniform(*LEAF_L) * (0.86 + 0.20 * math.sin(math.pi * (j + 0.5) / m))
                    u = polar_dir(th, ph)
                    swell = 1.0 + 0.05 * j / max(1, m - 1) + srng.uniform(-0.03, 0.05)
                    q = lobe_pt(lc, lr, out, u, depth * swell)
                    if layer == 0 and inside_other(q, lobes, k):
                        break
                    # surface normal (ellipsoid) and the downward meridian tangent
                    nn = unit(Vector((u.x / lr, u.y / lr, u.z / (VERT * lr))))
                    tdn = unit(polar_dir(th + 0.05, ph) - polar_dir(th - 0.05, ph))
                    tdn = unit(tdn - nn * tdn.dot(nn)) if tdn.length > 1e-6 else perp(nn)
                    sd = side0 * (1 if j % 2 == 0 else -1)
                    ax = rotate(tdn, nn, sd * math.radians(srng.uniform(35, 85)))
                    ax = unit(ax + nn * srng.uniform(0.10, 0.38))           # tip lifts off the mass
                    fn = unit(nn * 0.62 + UP * 0.38 + Vector((srng.gauss(0, 0.18), srng.gauss(0, 0.18), srng.gauss(0, 0.10))))
                    base = q - ax * (0.30 * L) + unit(ax.cross(nn)) * (sd * 0.12 * L)
                    # authored colour: place on the lobe (height and facing) plus crown height; inner shell deep
                    hc = (q.z - zmin_c) / (zmax_c - zmin_c)
                    if layer == 0:
                        hl = max(-1.0, min(1.0, (q - lc).z / (VERT * lr)))
                        s_ = max(-1.0, min(1.0, LOOK_GAIN * (0.55 * hl + 0.45 * fn.z)))
                        light = LOOK_MID + (LOOK_UP if s_ > 0 else LOOK_DN) * s_ + LOOK_H * (hc - 0.5) + srng.uniform(-0.025, 0.025)
                        look_s.append(s_)
                    else:
                        light = 0.30 + 0.16 * hc + srng.uniform(-0.02, 0.02)
                    light = max(0.0, min(1.0, light))
                    col = 3 + light * 12
                    add_leaf(base, ax, fn, L, L * srng.uniform(0.70, 0.82), col, under_col=max(0.0, col - 5))
                    placed += 1
                    if layer == 0:
                        leaf_count += 1
                    else:
                        inner_leaf_count += 1
                    th += (0.42 * L) / lr * srng.uniform(0.85, 1.1)
                    ph += twist * (0.42 * L) / (lr * max(0.35, math.sin(th)))


fme = bpy.data.meshes.new("foliage")
fbm.to_mesh(fme)
fbm.free()
foliage = bpy.data.objects.new(f"{NAME}_Foliage", fme)
scene.collection.objects.link(foliage)

# ---------------------------------------------------------------- trunk mesh via skin modifier
# Trunk and roots: skin + one subdivision (round, flared). Branches and twigs: skin only, so the fine wood stays
# within budget; each branch component starts inside the trunk. Both are joined into one trunk object.
trunk_edges = [e for e in edges if e[0] in stem_nodes and e[1] in stem_nodes]
branch_edges = [e for e in edges if e not in trunk_edges]
branch_start_r = {}
for e in branch_edges:
    if e[0] in stem_nodes:
        branch_start_r[e[0]] = max(branch_start_r.get(e[0], 0.0), nodes[e[1]][1] * 1.05)


def skin_object(name, edge_list, subsurf, radius_of):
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
        r = radius_of(i)
        sv.radius = (r, r)
        sv.use_root = (i == n_base) if subsurf else (i in stem_nodes)
    if subsurf:
        sb = o.modifiers.new("sub", "SUBSURF")
        sb.levels = 1
        sb.render_levels = 1
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    for md in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=md.name)
    return o


trunk = skin_object(f"{NAME}_Trunk", trunk_edges, True, lambda i: nodes[i][1])


def tube_mesh(name, chains, sides=5):
    """Thin branches and twigs as simple closed tubes (pentagonal rings, pointed tip), about 10 triangles per
    segment. Each tube starts slightly inside its parent. Cheaper than the skin modifier's junction hulls."""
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


par_of = {j: i for i, j in edges}
wood = tube_mesh("branches_tmp", [[par_of[ch[0]]] + ch for ch, L, d in branches] +
                 [[par_of[ch[0]]] + ch for ch, tl, sd in twigs])
bpy.ops.object.select_all(action="DESELECT")
wood.select_set(True)
trunk.select_set(True)
bpy.context.view_layer.objects.active = trunk
bpy.ops.object.join()

bm = bmesh.new()
bm.from_mesh(trunk.data)
seg_a = [nodes[i][0] for i, j in edges]
seg_b = [nodes[j][0] for i, j in edges]
seg_r = [0.5 * (nodes[i][1] + nodes[j][1]) for i, j in edges]


def nearest_seg(p):
    best = (1e9, 0, 0.0)
    for k in range(len(edges)):
        a, b = seg_a[k], seg_b[k]
        ab = b - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
        dd = (a + ab * t - p).length
        if dd < best[0]:
            best = (dd, k, t)
    return best


parent = {}
for i, j in edges:
    parent[j] = i
cum = {n_base: 0.0}


def cumlen(i):
    if i in cum:
        return cum[i]
    v = cumlen(parent[i]) + (nodes[i][0] - nodes[parent[i]][0]).length
    cum[i] = v
    return v


for i in range(len(nodes)):
    cumlen(i)

V_TILE = 0.7
vinfo = {}
for v in bm.verts:
    dd, k, t = nearest_seg(v.co)
    a, b = seg_a[k], seg_b[k]
    axis = unit(b - a)
    ref = perp(axis)
    rel = v.co - (a + (b - a) * t)
    rel_p = rel - axis * rel.dot(axis)
    ang = math.atan2(rel_p.dot(axis.cross(ref)), rel_p.dot(ref))
    r = seg_r[k]
    reps = max(1, round(2 * math.pi * r / 0.45))
    u = (ang / (2 * math.pi)) % 1.0 * reps
    vv = (cumlen(edges[k][0]) * (1 - t) + cumlen(edges[k][1]) * t) / V_TILE
    vinfo[v.index] = (u, vv, reps)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, -0.02),
                       plane_no=(0, 0, 1), clear_inner=True)
uvl = bm.loops.layers.uv.new("UVMap")
for f in bm.faces:
    us = []
    for lp in f.loops:
        if lp.vert.index in vinfo:
            u, vv, reps = vinfo[lp.vert.index]
        else:
            u, vv, reps = 0.0, lp.vert.co.z / V_TILE, 1
        us.append([u, vv, reps])
    mx = max(x[0] for x in us)
    for x in us:
        if mx - x[0] > 0.5 * x[2]:
            x[0] += x[2]
    for lp, x in zip(f.loops, us):
        lp[uvl].uv = (x[0], x[1])
    f.smooth = True
bm.to_mesh(trunk.data)
bm.free()

# ---------------------------------------------------------------- fit the agreed envelope
# No turn about the trunk. B003's uniform plan scale and height scale are held; the reported bounds show any gap.
allv = [o.matrix_world @ v.co for o in (trunk, foliage) for v in o.data.vertices]
mn = Vector((min(v.x for v in allv), min(v.y for v in allv), min(v.z for v in allv)))
mx = Vector((max(v.x for v in allv), max(v.y for v in allv), max(v.z for v in allv)))
size = mx - mn
sxy, sz = 0.8567986217041825, 0.9948599308382897   # B003's fit factors, held: same trunk, fork and pivot
S = Matrix.Diagonal((sxy, sxy, sz, 1.0))
for o in (trunk, foliage):
    o.data.transform(S)
    o.data.update()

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
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


# lighter and yellower than the oak: interior -> middle -> sunlit (art guide ranges)
stops = [(0.0, hexc("55762F")), (0.25, hexc("7A9A36")), (0.5, hexc("9FB83C")), (0.72, hexc("BCCB46")),
         (0.88, hexc("D0D656")), (1.0, hexc("E2E07E"))]


def pal_fn(x, y):
    t = x / (PAL_W - 1)
    for k in range(len(stops) - 1):
        if stops[k][0] <= t <= stops[k + 1][0]:
            a, b = stops[k], stops[k + 1]
            f = (t - a[0]) / (b[0] - a[0])
            c = [a[1][i] * (1 - f) + b[1][i] * f for i in range(3)]
            break
    tip = y / (PAL_H - 1)
    m = 0.88 + 0.18 * tip
    c = [min(1.0, c[0] * m + 0.02 * tip), min(1.0, c[1] * m), c[2] * (m - 0.04 * tip)]
    return tuple(srgb_to_lin(v) for v in c)


# White bark with restrained, short horizontal dark marks (lenticels). Periodic in u and v.
BW = 256
mrng = random.Random(SEED * 31 + 5)
marks = [(mrng.random(), mrng.random(), mrng.uniform(0.10, 0.24), mrng.uniform(0.020, 0.040), mrng.uniform(0.90, 1.0))
         for _ in range(18)]


def bark_fn(x, y):
    u, v = x / BW, y / BW
    white, warm, dark = hexc("EAE6DC"), hexc("CFC8BA"), hexc("2C2723")
    g = 0.5 + 0.12 * math.sin(2 * math.pi * (2 * u + 0.3 * math.sin(2 * math.pi * 3 * v))) \
        + 0.06 * math.sin(2 * math.pi * (3 * u))
    g = max(0.0, min(1.0, g))
    c = [white[i] * (1 - 0.35 * g) + warm[i] * 0.35 * g for i in range(3)]
    m = 0.0
    for mu, mv, w, h, s in marks:
        du = min(abs(u - mu), 1 - abs(u - mu)) / w
        dv = min(abs(v - mv), 1 - abs(v - mv)) / h
        d = du * du + dv * dv
        if d < 1.0:
            m = max(m, s * (1.0 - d) ** 0.5)
    c = [c[i] * (1 - m) + dark[i] * m for i in range(3)]
    return tuple(srgb_to_lin(q) for q in c)


img_pal = make_image("birch_foliage_palette", PAL_W, PAL_H, pal_fn)
img_bark = make_image("birch_bark_marks", BW, BW, bark_fn)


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

# ---------------------------------------------------------------- save and export
blend = os.path.join(OUT, f"birch_{VER.lower()}_{VARIANT}.blend")
glb = os.path.join(OUT, f"birch_{VER.lower()}_{VARIANT}.glb")
bpy.ops.object.select_all(action="DESELECT")
for o in (root, trunk, foliage):
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True,
                          export_yup=True, export_cameras=False, export_lights=False, export_animations=False,
                          export_extras=False, export_materials="EXPORT", export_texcoords=True,
                          export_normals=True, export_colors=False, export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)

tri = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons)
info = {"version": VER, "variant": VARIANT, "seed": SEED, "leaves": leaf_count + inner_leaf_count,
        "outer_leaves": leaf_count, "inner_shell_leaves": inner_leaf_count, "sprays": spray_count, "leaf_tris": LEAF_TRIS,
        "support_cores": 0, "leaf_len_prefit": LEAF_L, "cover": COVER, "inner_share": INNER_SHARE,
        "look": {"gain": LOOK_GAIN, "mid": LOOK_MID, "up": LOOK_UP, "down": LOOK_DN, "height": LOOK_H,
                 "s_quartiles": [round(sorted(look_s)[int(q * (len(look_s) - 1))], 3) for q in (0, 0.25, 0.5, 0.75, 1)]},
        "groups": len(groups), "lobes": sum(len(l) for l in lobes_all), "branches": len(branches), "twigs": len(twigs),
        "trunk_tris": tri(trunk), "foliage_tris": tri(foliage), "scale_xy": sxy, "scale_z": sz,
        "pre_fit_size": [round(size.x, 3), round(size.y, 3), round(mx.z, 3)]}
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, f"birch_{VER.lower()}_{VARIANT}_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
