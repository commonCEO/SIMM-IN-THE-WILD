"""ENV-003 birch builder (Fable). Deterministic: same seed and parameters give the same mesh.

Run headless:
  blender -b --factory-startup --python-exit-code 1 -P build_birch.py -- <out_dir> <version> [seed]

Builds, in Blender Z-up metres with the trunk base at the origin:
  ENV003_Birch_<ver>            identity root empty
    ENV003_Birch_<ver>_Trunk     slim trunk and fine branches (skin modifier), material birch_bark
    ENV003_Birch_<ver>_Foliage   small closed leaves in light, airy groups along the branches, material birch_foliage
Writes birch_<ver>.blend and birch_<ver>_game.glb into <out_dir>. Rendering is a separate script (render_tree.py).
No external files are read; both textures are generated here and embedded.
"""
import bpy, bmesh, math, random, sys, os, json
from mathutils import Vector, Matrix, noise

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
VER = argv[1] if len(argv) > 1 else "B001"
SEED = int(argv[2]) if len(argv) > 2 else 11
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


# Trunk: slim, gently S-curved, a small flare at the base. Nodes every ~0.3 m so branches can leave anywhere.
TRUNK = [(0.00, 0.00, 0.00, 0.21), (0.00, 0.00, 0.16, 0.16), (0.01, 0.00, 0.45, 0.135), (0.03, 0.01, 0.85, 0.125),
         (0.05, 0.01, 1.25, 0.118), (0.06, 0.00, 1.65, 0.110), (0.05, -0.01, 2.05, 0.100), (0.03, -0.02, 2.45, 0.090),
         (0.00, -0.02, 2.85, 0.080), (-0.03, -0.01, 3.25, 0.070), (-0.05, 0.00, 3.65, 0.058),
         (-0.06, 0.01, 4.05, 0.047), (-0.06, 0.02, 4.45, 0.036), (-0.05, 0.03, 4.80, 0.026)]
trunk_ids = []
for x, y, z, r in TRUNK:
    i = add_node((x, y, z), r)
    if trunk_ids:
        edges.append((trunk_ids[-1], i))
    trunk_ids.append(i)
n_base = trunk_ids[0]

# Small root flares: four short, unequal.
for az, ln in ((20, 0.34), (115, 0.26), (200, 0.31), (290, 0.24)):
    a = from_az_el(az + rng.uniform(-10, 10), 0)
    m = add_node(a * ln * 0.5 + Vector((0, 0, 0.06)), 0.075)
    e = add_node(a * ln + Vector((0, 0, -0.04)), 0.04)
    edges += [(trunk_ids[1] if az > 100 else n_base, m), (m, e)]

# Second stem: the reference birch forks low into two white stems. It leaves the trunk at about 1.25 m.
stem2 = bezier_chain(trunk_ids[4], Vector((0.32, -0.22, 1.85)), Vector((0.40, -0.26, 4.20)), 0.085, 0.024, 7, 0.015)
stem_nodes = set(range(len(TRUNK) + 8)) | set(stem2)
n_root_last = len(nodes)

# Branches: unequal, asymmetric, not in rings. Longer on +X/-Y (light side), shorter near the base and the top.
Z0, Z1 = 1.85, 4.60
branches = []   # list of node chains
az = rng.uniform(0, 360)
z = Z0
while z < Z1:
    az = (az + 137.5 + rng.uniform(-45, 45)) % 360
    t = (z - Z0) / (Z1 - Z0)
    env = math.sin(math.pi * (0.22 + 0.70 * t)) ** 0.9          # ovoid crown, widest just below the middle
    side = 1.0 + 0.28 * math.cos(math.radians(az + 25))         # asymmetric bias
    L = 0.82 * env * side * rng.uniform(0.72, 1.08)
    pool = trunk_ids if (math.cos(math.radians(az + 25)) < 0.2 or z < 2.4) else trunk_ids + stem2
    start = min(pool, key=lambda q: abs(nodes[q][0].z - z) + (0.0 if q in trunk_ids else -0.05))
    p0 = nodes[start][0]
    d = from_az_el(az, 0)
    el = math.radians(rng.uniform(32, 52))
    ctrl = p0 + d * L * 0.45 + UP * L * math.tan(el) * 0.55
    end = p0 + d * L + UP * L * rng.uniform(0.10, 0.28)          # tip settles: slight droop after the rise
    r0 = min(nodes[start][1] * 0.50, 0.011 + 0.017 * L)
    ch = bezier_chain(start, ctrl, end, r0, 0.011, 4)
    branches.append((ch, L, d))
    z += rng.uniform(0.10, 0.22)

# Fine twigs: one or two per branch, angled down and sideways (birch twigs hang).
twigs = []
for ch, L, d in branches:
    n_tw = 1 if L < 0.62 else 2
    for j in range(n_tw):
        s = ch[1 + j]
        p0 = nodes[s][0]
        sd = unit(rotate(d, UP, rng.choice((-1, 1)) * rng.uniform(0.6, 1.1)))
        tl = L * rng.uniform(0.30, 0.45)
        end = p0 + sd * tl + UP * (-tl * rng.uniform(0.15, 0.45))
        ctrl = p0 + sd * tl * 0.5 + UP * tl * 0.15
        twigs.append((bezier_chain(s, ctrl, end, 0.011, 0.009, 2, 0.01), tl, sd))

# ---------------------------------------------------------------- foliage
PAL_W, PAL_H = 16, 8
fbm = bmesh.new()
fuv = fbm.loops.layers.uv.new("UVMap")


def pal_uv(col, row):
    col = max(0, min(PAL_W - 1, int(col)))
    row = max(0, min(PAL_H - 1, int(row)))
    return ((col + 0.5) / PAL_W, (row + 0.5) / PAL_H)


def add_leaf(base, axis, nrm, L, W, col):
    """Closed, slightly cupped birch leaf: ovate with a pointed tip. 6 outline points, top and bottom fans."""
    axis = unit(axis)
    nrm = unit(nrm - axis * nrm.dot(axis))
    side = axis.cross(nrm).normalized()
    outline = [(0.0, 0.0), (0.28, 0.46), (0.70, 0.30), (1.0, 0.0), (0.70, -0.30), (0.28, -0.46)]
    cup = 0.14 * W
    vs = []
    for x, y in outline:
        p = base + axis * (x * L) + side * (y * W) - nrm * (cup * (abs(y) / 0.46) ** 1.6) - nrm * (0.05 * L * x * x)
        vs.append((fbm.verts.new(p), x))
    top = fbm.verts.new(base + axis * (0.45 * L) + nrm * (0.06 * W))
    bot = fbm.verts.new(base + axis * (0.45 * L) - nrm * (0.04 * W))
    n = len(vs)
    for k in range(n):
        a, xa = vs[k]
        b, xb = vs[(k + 1) % n]
        for c, flip, dc in ((top, False, 0), (bot, True, -4)):
            f = fbm.faces.new((a, b, c) if not flip else (b, a, c))
            f.smooth = True
            for lp in f.loops:
                xx = 0.45 if lp.vert is c else (xa if lp.vert is a else xb)
                lp[fuv].uv = pal_uv(col + dc, xx * (PAL_H - 1) + 0.2)


def sample_dirs(n, min_sep, accept):
    out, tries = [], 0
    while len(out) < n and tries < 2000:
        tries += 1
        d = unit(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))))
        if not accept(d) or any((d - o).length < min_sep for o in out):
            continue
        out.append(d)
    return out


# Small groups at branch tips, twig tips and part-way along longer branches. No hidden cores: airy, see-through.
groups = []   # (centre, r, outward dir)
for ch, L, d in branches:
    groups.append((nodes[ch[-1]][0] + UP * 0.02, rng.uniform(0.24, 0.31), d))
    groups.append((nodes[ch[2]][0] + UP * 0.04, rng.uniform(0.18, 0.24), d))
    if L > 0.75:
        groups.append((nodes[ch[1]][0] + UP * 0.06, rng.uniform(0.15, 0.19), d))
for ch, tl, sd in twigs:
    groups.append((nodes[ch[-1]][0], rng.uniform(0.15, 0.21), sd))
top = nodes[trunk_ids[-1]][0]
groups.append((top + UP * 0.12, 0.26, Vector((0, 0, 1))))
groups.append((nodes[stem2[-1]][0] + UP * 0.10, 0.26, Vector((0.6, -0.4, 0.5))))
groups.append((nodes[trunk_ids[-3]][0] + Vector((0.10, -0.08, 0.05)), 0.20, Vector((1, 0, 0))))

zs = [g[0].z for g in groups]
zmin_c, zmax_c = min(zs) - 0.2, max(zs) + 0.25
crown_c = sum((g[0] for g in groups), Vector()) / len(groups)

leaf_count = 0
for gi, (c, r, gd) in enumerate(groups):
    rz = r * 0.75
    gd = unit(Vector((gd.x, gd.y, 0)) + UP * 0.2)
    dirs = sample_dirs(int(2 + r * 24), 0.60, lambda q: q.z > -0.60)
    for a in dirs:
        surf = c + Vector((a.x * r, a.y * r, a.z * rz)) * (1.0 + 0.12 * noise.noise(a * 2.0 + Vector((gi, 0, 0))))
        snrm = unit(Vector((a.x / r, a.y / r, a.z / rz)))
        nrm = unit(snrm + UP * 0.55)
        outward = unit(snrm - UP * snrm.z * 0.5)
        sdir = rotate(outward - nrm * outward.dot(nrm), nrm, rng.uniform(-0.7, 0.7))
        sdir = unit(sdir - nrm * sdir.dot(nrm) + Vector((0, 0, -0.15)))
        k = rng.choice([2, 3, 3, 4])
        base = surf - sdir * r * 0.18
        for j in range(k):
            t = j / max(1, k - 1)
            pos = base + sdir * (r * 0.55 * t) + nrm * rng.uniform(-0.03, 0.03) * r
            yaw = (-1 if j % 2 else 1) * rng.uniform(0.4, 1.0) if j < k - 1 else rng.uniform(-0.2, 0.2)
            ax = rotate(sdir, nrm, yaw)
            ln = unit(nrm + perp(nrm) * rng.uniform(-0.2, 0.2) + ax * rng.uniform(-0.2, 0.0))
            L = rng.uniform(0.15, 0.20) * (1.05 - 0.2 * t)
            h = (pos.z - zmin_c) / (zmax_c - zmin_c)
            outw = unit(pos - crown_c).dot(ln)
            light = 0.30 + 0.30 * h + 0.24 * max(0.0, ln.z) + 0.14 * (outw * 0.5 + 0.5) + 0.14 * a.z + rng.uniform(-0.08, 0.08)
            add_leaf(pos, ax, ln, L, L * rng.uniform(0.66, 0.80), 4 + light * 12)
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
wood = skin_object("branches_tmp", branch_edges, False,
                   lambda i: branch_start_r[i] if i in stem_nodes else nodes[i][1])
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
# Turn the tree about its trunk so its long side lies on the diagonal (square footprint), then scale.
pts = [v.co.copy() for o in (trunk, foliage) for v in o.data.vertices]


def plan_size(deg):
    R = Matrix.Rotation(math.radians(deg), 3, "Z")
    xs = [(R @ p).x for p in pts[::7]]
    ys = [(R @ p).y for p in pts[::7]]
    return max(max(xs) - min(xs), max(ys) - min(ys))


YAW = min(range(0, 180, 5), key=plan_size)
for o in (trunk, foliage):
    o.data.transform(Matrix.Rotation(math.radians(YAW), 4, "Z"))
    o.data.update()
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
marks = [(mrng.random(), mrng.random(), mrng.uniform(0.04, 0.12), mrng.uniform(0.007, 0.018), mrng.uniform(0.7, 1.0))
         for _ in range(40)]


def bark_fn(x, y):
    u, v = x / BW, y / BW
    white, warm, dark = hexc("EAE6DC"), hexc("CFC8BA"), hexc("3A342E")
    g = 0.5 + 0.25 * math.sin(2 * math.pi * (2 * u + 0.3 * math.sin(2 * math.pi * 3 * v))) \
        + 0.15 * math.sin(2 * math.pi * (5 * v + 7 * u))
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
blend = os.path.join(OUT, f"birch_{VER.lower()}.blend")
glb = os.path.join(OUT, f"birch_{VER.lower()}_game.glb")
bpy.ops.object.select_all(action="DESELECT")
for o in (root, trunk, foliage):
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True,
                          export_yup=True, export_cameras=False, export_lights=False, export_animations=False,
                          export_extras=False, export_materials="EXPORT", export_texcoords=True,
                          export_normals=True, export_colors=False, export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)

tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
info = {"version": VER, "seed": SEED, "leaves": leaf_count, "groups": len(groups), "branches": len(branches),
        "twigs": len(twigs), "stems": 2, "trunk_tris": tri(trunk), "foliage_tris": tri(foliage), "yaw_deg": YAW, "scale_xy": sxy, "scale_z": sz,
        "pre_fit_size": [round(size.x, 3), round(size.y, 3), round(mx.z, 3)]}
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, f"birch_{VER.lower()}_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
