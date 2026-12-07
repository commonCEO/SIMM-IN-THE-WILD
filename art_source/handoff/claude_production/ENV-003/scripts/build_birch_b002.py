"""ENV-003 birch builder, B002 line (Fable). Deterministic: same seed and parameters give the same mesh.

Run headless:
  blender -b --factory-startup --python-exit-code 1 -P build_birch_b002.py -- <out_dir> <version> [seed] [game|review]

Builds, in Blender Z-up metres with the trunk base at the origin:
  ENV003_Birch_<ver>            identity root empty
    ENV003_Birch_<ver>_Trunk     slim trunk and fine branches (skin modifier), material birch_bark
    ENV003_Birch_<ver>_Foliage   small closed leaves in light, airy groups along the branches, material birch_foliage
Writes birch_<ver>_<variant>.blend and .glb into <out_dir>. Rendering is a separate script (render_tree.py).
No external files are read; both textures are generated here and embedded.
"""
import bpy, bmesh, math, random, sys, os, json
from mathutils import Vector, Matrix, noise

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
VER = argv[1] if len(argv) > 1 else "B002"
SEED = int(argv[2]) if len(argv) > 2 else 11
VARIANT = argv[3] if len(argv) > 3 else "game"
assert VARIANT in ("game", "review")
# Same skeleton for both variants; the review mesh only adds leaves (DENSITY) to show what extra geometry buys.
DENSITY = {"game": 1.05, "review": 1.8}[VARIANT]
os.makedirs(OUT, exist_ok=True)
rng = random.Random(SEED)
UP = Vector((0, 0, 1))
TARGET = {"x": 2.2, "y": 2.2, "z": 5.0}
NAME = f"ENV003_Birch_{VER}"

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
    env = math.sin(math.pi * (0.20 + 0.72 * t)) ** 0.9
    side = 0.85 + 0.35 * abs(math.sin(math.radians(az)))
    L = 0.70 * env * side * rng.uniform(0.72, 1.08)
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


# Small-footprint leaf: closed, cupped, rhombic-ovate (the birch leaf shape). 4 outline points = 8 triangles.
OUTLINE = [(0.0, 0.0), (0.40, 0.44), (1.0, 0.0), (0.40, -0.44)]


def add_leaf(base, axis, nrm, L, W, col):
    axis = unit(axis)
    nrm = unit(nrm - axis * nrm.dot(axis))
    side = axis.cross(nrm).normalized()
    cup = 0.16 * W
    vs = []
    for x, y in OUTLINE:
        p = base + axis * (x * L) + side * (y * W) - nrm * (cup * (abs(y) / 0.44) ** 1.4) - nrm * (0.06 * L * x * x)
        vs.append((fbm.verts.new(p), x))
    top = fbm.verts.new(base + axis * (0.42 * L) + nrm * (0.07 * W))
    bot = fbm.verts.new(base + axis * (0.42 * L) - nrm * (0.04 * W))
    n = len(vs)
    for k in range(n):
        a, xa = vs[k]
        b, xb = vs[(k + 1) % n]
        for c, flip, dc in ((top, False, 0), (bot, True, -4)):
            f = fbm.faces.new((a, b, c) if not flip else (b, a, c))
            f.smooth = True
            for lp in f.loops:
                xx = 0.42 if lp.vert is c else (xa if lp.vert is a else xb)
                lp[fuv].uv = pal_uv(col + dc, xx * (PAL_H - 1) + 0.2)


# Anchors: twig tips, branch tips and branch mid-points, and both stem tops. From each anchor hang a nested group of
# drooping strands (unequal length and count); leaves alternate along each strand. Groups overlap each other.
anchors = []   # (point, outward dir, weight)
for ch, L, d in branches:
    anchors.append((nodes[ch[-1]][0], d, 1.0))
    anchors.append((nodes[ch[2]][0], d, 0.6))
for ch, tl, sd in twigs:
    anchors.append((nodes[ch[-1]][0], sd, 0.8))
for tip, d in ((nodes[trunk_ids[-1]][0], Vector((-1, 0, 0))), (nodes[stem2[-1]][0], Vector((1, 0, 0)))):
    anchors.append((tip + UP * 0.05, d, 2.0))
    anchors.append((tip - UP * 0.30 + d * 0.12, d, 1.6))
    anchors.append((tip - UP * 0.30 - d * 0.12, -d, 1.4))

zs = [a[0].z for a in anchors]
zmin_c, zmax_c = min(zs) - 0.45, max(zs) + 0.15
crown_c = sum((a[0] for a in anchors), Vector()) / len(anchors)

leaf_count = 0
strand_count = 0
for ai, (p, d, w) in enumerate(anchors):
    out = unit(Vector((d.x, d.y, 0)))
    n_str = max(1, round(w * rng.uniform(2.5, 4.5) * DENSITY))
    for s in range(n_str):
        strand_count += 1
        sp = p + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.5, 0.8))) * 0.08
        sdir = unit(out * rng.uniform(0.35, 0.8) + Vector((rng.gauss(0, 0.45), rng.gauss(0, 0.45), 0))
                    - UP * rng.uniform(0.7, 1.3))
        slen = rng.uniform(0.26, 0.52) * (0.8 + 0.4 * w)
        step = rng.uniform(0.050, 0.068)
        nl = max(2, int(slen / step))
        bend = unit(Vector((out.x, out.y, 0)) + Vector((0, 0, 0.001)))
        for j in range(nl):
            t = j / max(1, nl - 1)
            q = sp + sdir * (slen * t) + bend * (0.05 * math.sin(math.pi * t))
            sgn = -1 if j % 2 else 1
            facing = unit(out * 0.7 + UP * 0.6 + Vector((rng.gauss(0, 0.3), rng.gauss(0, 0.3), 0)))
            ax = unit(rotate(sdir, facing, sgn * rng.uniform(0.45, 1.0)))
            L = rng.uniform(0.095, 0.130) * (1.05 - 0.25 * t)
            h = (q.z - zmin_c) / (zmax_c - zmin_c)
            outw = unit(q - crown_c).dot(facing)
            light = 0.30 + 0.32 * h + 0.18 * max(0.0, facing.z) + 0.12 * (outw * 0.5 + 0.5) - 0.10 * t \
                + rng.uniform(-0.08, 0.08)
            add_leaf(q, ax, facing, L, L * rng.uniform(0.70, 0.84), 4 + light * 11)
            leaf_count += 1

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
# No turn about the trunk (B001 turned it, which hid the fork). Uniform plan scale; the reported bounds show any gap.
allv = [o.matrix_world @ v.co for o in (trunk, foliage) for v in o.data.vertices]
mn = Vector((min(v.x for v in allv), min(v.y for v in allv), min(v.z for v in allv)))
mx = Vector((max(v.x for v in allv), max(v.y for v in allv), max(v.z for v in allv)))
size = mx - mn
sxy = min(TARGET["x"] / size.x, TARGET["y"] / size.y)
sz = TARGET["z"] / mx.z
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
marks = [(mrng.random(), mrng.random(), mrng.uniform(0.08, 0.20), mrng.uniform(0.016, 0.034), mrng.uniform(0.85, 1.0))
         for _ in range(16)]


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
info = {"version": VER, "variant": VARIANT, "seed": SEED, "density": DENSITY, "leaves": leaf_count,
        "anchors": len(anchors), "strands": strand_count, "branches": len(branches), "twigs": len(twigs),
        "trunk_tris": tri(trunk), "foliage_tris": tri(foliage), "scale_xy": sxy, "scale_z": sz,
        "pre_fit_size": [round(size.x, 3), round(size.y, 3), round(mx.z, 3)]}
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, f"birch_{VER.lower()}_{VARIANT}_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
