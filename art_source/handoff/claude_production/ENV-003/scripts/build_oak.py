"""ENV-003 oak builder (Fable). Deterministic: same seed and parameters give the same mesh.

Run headless:
  blender -b --factory-startup --python-exit-code 1 -P build_oak.py -- <out_dir> <version> [seed]

Builds, in Blender Z-up metres with the trunk base at the origin:
  ENV003_Oak_<ver>            identity root empty
    ENV003_Oak_<ver>_Trunk     skin-modifier branch skeleton (trunk, flared roots, limbs), material oak_bark
    ENV003_Oak_<ver>_Foliage   closed cupped leaves in sprays over irregular lobed clusters, material oak_foliage
Writes <ver>.blend and <ver>_game.glb into <out_dir>. Rendering is a separate script (render_tree.py).
No external files are read; both textures are generated here and embedded.
"""
import bpy, bmesh, math, random, sys, os, json
from mathutils import Vector, Matrix, noise

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
VER = argv[1] if len(argv) > 1 else "O001"
SEED = int(argv[2]) if len(argv) > 2 else 7
os.makedirs(OUT, exist_ok=True)
rng = random.Random(SEED)
UP = Vector((0, 0, 1))

TARGET = {"x": 3.0, "y": 3.0, "z": 4.5}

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


# ---------------------------------------------------------------- crown plan and skeleton
nodes = []   # (pos Vector, radius)
edges = []   # (i, j)


def add_node(p, r):
    nodes.append((Vector(p), r))
    return len(nodes) - 1


def chain_to(start, target, r0, r1, segs, bow, jitter=0.05):
    """Branch from node start towards target, bowed upward (bow>0) then settling. Returns node indices."""
    a = nodes[start][0].copy()
    idx = []
    side = perp(unit(target - a))
    for s in range(1, segs + 1):
        t = s / segs
        p = a.lerp(target, t) + UP * (bow * math.sin(math.pi * t)) + \
            Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * jitter * math.sin(math.pi * t)
        i = add_node(p, r0 + (r1 - r0) * t)
        edges.append((start if s == 1 else idx[-1], i))
        idx.append(i)
    return idx


# Crown plan: unequal primary masses (centre, radius). Asymmetric on purpose; fork sits under the middle.
LOBES = [
    (Vector((0.42, -0.16, 2.66)), 0.86),   # A  big right mass, high shoulder
    (Vector((-0.48, 0.22, 2.38)), 0.74),   # B  left mass, lower
    (Vector((0.30, 0.48, 3.40)), 0.66),    # C  back-right mass
    (Vector((-0.26, 0.02, 3.70)), 0.78),   # D  crown top leaning left over B
    (Vector((-0.30, -0.54, 2.18)), 0.56),  # E  small low front mass
]

# Trunk: thick, slightly twisting, flared into roots.
n_base = add_node((0, 0, 0.0), 0.52)
n_r1 = add_node((0.0, 0.0, 0.26), 0.40)
n_t1 = add_node((0.03, -0.01, 0.62), 0.32)
n_t2 = add_node((0.05, 0.0, 0.78), 0.30)
n_fork = add_node((0.06, 0.02, 1.08), 0.30)
edges += [(n_base, n_r1), (n_r1, n_t1), (n_t1, n_t2), (n_t2, n_fork)]

# Flared roots: five unequal arched roots split over two hubs so the skin hull stays clean.
root_specs = [(10, 0.70, 0.27), (58, 0.50, 0.22), (112, 0.62, 0.25), (165, 0.48, 0.21), (214, 0.66, 0.26),
              (268, 0.46, 0.20), (318, 0.58, 0.24)]
for k, (az, ln, r) in enumerate(root_specs):
    hub = n_base if k % 2 == 0 else n_r1
    a = from_az_el(az + rng.uniform(-8, 8), 0)
    mid = add_node(a * ln * 0.42 + Vector((0, 0, 0.12)), r * 0.70)
    end = add_node(a * ln + Vector((0, 0, -0.05)), 0.085)
    edges += [(hub, mid), (mid, end)]

# Limbs: from the fork into each mass, stopping inside it; secondaries reach towards a few clusters.
# Each limb leaves the fork outward through an elbow below the crown, so the split reads in the gap.
ELBOWS = [Vector((0.62, -0.18, 0.34)), Vector((-0.64, 0.22, 0.30)), Vector((0.24, 0.50, 0.46)),
          Vector((-0.14, 0.02, 0.76)), Vector((-0.38, -0.54, 0.26))]
limb_ends = [None] * len(LOBES)
PARENT = {0: None, 1: None, 3: None, 2: (0, 2), 4: (1, 1)}   # lobe -> (parent limb, node index) or fork
for li in (0, 1, 3, 2, 4):
    c, R = LOBES[li]
    par = PARENT[li]
    start = n_fork if par is None else limb_ends[par[0]][par[1]]
    p0 = nodes[start][0]
    r0 = (0.13 + 0.08 * R) if par is None else nodes[start][1] * 0.70
    e = p0 + ELBOWS[li] * (1.25 if par is None else 0.55)   # control point: leave outward, sweep up
    tgt = c - unit(c - e) * R * 0.30
    segs = 5 if par is None else 3
    ch, prev = [], start
    for k in range(1, segs + 1):
        t = k / segs
        q = p0 * (1 - t) ** 2 + e * (2 * t * (1 - t)) + tgt * t * t
        q += Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * 0.025 * math.sin(math.pi * t)
        i = add_node(q, r0 * (1 - 0.62 * t))
        edges.append((prev, i))
        ch.append(i)
        prev = i
    limb_ends[li] = ch
# ---------------------------------------------------------------- foliage
crown_c = sum((c for c, R in LOBES), Vector()) / len(LOBES)
zmin_c = min(c.z - R for c, R in LOBES)
zmax_c = max(c.z + R for c, R in LOBES) + 0.35

PAL_W, PAL_H = 16, 8
fbm = bmesh.new()
fuv = fbm.loops.layers.uv.new("UVMap")


def pal_uv(col, row):
    col = max(0, min(PAL_W - 1, int(col)))
    row = max(0, min(PAL_H - 1, int(row)))
    return ((col + 0.5) / PAL_W, (row + 0.5) / PAL_H)


def add_leaf(base, axis, nrm, L, W, col):
    """Closed, cupped, rounded leaf with a short taper. 7 outline points, raised top centre, shallow bottom."""
    axis = unit(axis)
    nrm = unit(nrm - axis * nrm.dot(axis))
    side = axis.cross(nrm).normalized()
    outline = [(0.0, 0.0), (0.30, 0.50), (0.86, 0.34), (0.86, -0.34), (0.30, -0.50)]
    cup = 0.18 * W   # rim curls down -> convex, rounded dome
    vs = []
    for x, y in outline:
        p = base + axis * (x * L) + side * (y * W) - nrm * (cup * (abs(y) / 0.5) ** 1.6) - nrm * (0.04 * L * x * x)
        vs.append((fbm.verts.new(p), x))
    top = fbm.verts.new(base + axis * (0.48 * L) + nrm * (0.08 * W))
    bot = fbm.verts.new(base + axis * (0.48 * L) - nrm * (0.05 * W))
    n = len(vs)
    for k in range(n):
        a, xa = vs[k]
        b, xb = vs[(k + 1) % n]
        for c, flip, dc in ((top, False, 0), (bot, True, -5)):
            f = fbm.faces.new((a, b, c) if not flip else (b, a, c))
            f.smooth = True
            for lp in f.loops:
                xx = 0.5 if lp.vert is c else (xa if lp.vert is a else xb)
                lp[fuv].uv = pal_uv(col + dc, xx * (PAL_H - 1) + 0.2)


def add_core(c, rx, rz, col, seed, subdiv=2):
    """Closed lobed volume seen only through gaps: deeper layer, never naked (leaves cover its outer side)."""
    res = bmesh.ops.create_icosphere(fbm, subdivisions=subdiv, radius=1.0)
    for v in res["verts"]:
        d = v.co.normalized()
        k = 1.0 + 0.16 * noise.noise(d * 2.1 + Vector((seed, seed * 0.37, 0)))
        v.co = c + Vector((d.x * rx, d.y * rx, d.z * rz)) * k
    fs = set()
    for v in res["verts"]:
        fs.update(v.link_faces)
    for f in fs:
        f.smooth = True
        for lp in f.loops:
            zf = (lp.vert.co.z - (c.z - rz)) / (2 * rz)
            lp[fuv].uv = pal_uv(col + 2.5 * zf, 3)


def sample_dirs(n, min_sep, accept):
    out, tries = [], 0
    while len(out) < n and tries < 2000:
        tries += 1
        d = unit(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))))
        if not accept(d) or any((d - o).length < min_sep for o in out):
            continue
        out.append(d)
    return out


clusters = []   # (centre, r, lobe index, outward dir)
for li, (c, R) in enumerate(LOBES):
    add_core(c, R * 0.56, R * 0.48, 4, li * 7.3, 2)
    outdir = unit(Vector((c.x - crown_c.x, c.y - crown_c.y, 0.0)) + Vector((0, 0, 0.001)))
    n_cl = int(R * 18)
    dirs = sample_dirs(n_cl, 0.50, lambda d: d.z > -0.30 and not (d.dot(outdir) < 0.1 and d.z < -0.05))
    for d in dirs:
        r = R * rng.uniform(0.44, 0.58)
        pc = c + Vector((d.x * R * 0.80, d.y * R * 0.80, d.z * R * 0.68))
        clusters.append((pc, r, li, d))
    # a few secondary branches run out to the lower clusters so wood shows through junction gaps
    lows = sorted([k for k in range(len(clusters)) if clusters[k][2] == li], key=lambda k: clusters[k][0].z)[:2]
    for k in lows:
        pc, r, _, d = clusters[k]
        chain_to(limb_ends[li][-1], pc - d * r * 0.4, nodes[limb_ends[li][-1]][1] * 0.8, 0.025, 2, 0.05)

leaf_count = 0
for ci, (c, r, li, cd) in enumerate(clusters):
    rz = r * 0.82
    nrm_c = unit(cd + UP * 0.6)
    dirs = sample_dirs(int(6 + r * 12), 0.55, lambda d: d.z > -0.30 and d.dot(cd) > -0.40)
    for a in dirs:
        lump = 1.0 + 0.15 * noise.noise(a * 2.3 + Vector((ci, 0.0, ci * 0.5)))
        surf = c + Vector((a.x * r, a.y * r, a.z * rz)) * lump
        snrm = unit(Vector((a.x / r, a.y / r, a.z / rz)))
        nrm = unit(snrm + UP * 0.35)
        # spray: a short twig outward over the surface, leaves fan from it at varied yaw and size
        outward = unit(snrm - UP * snrm.z * 0.6)
        sdir = rotate(outward - nrm * outward.dot(nrm), nrm, rng.uniform(-0.55, 0.55))
        sdir = unit(sdir - nrm * sdir.dot(nrm))
        k = rng.choice([3, 3, 4, 5])
        base = surf - sdir * r * 0.22
        for j in range(k):
            t = j / max(1, k - 1)
            pos = base + sdir * (r * 0.40 * t) + nrm * rng.uniform(-0.03, 0.04) * r
            sgn = -1 if j % 2 else 1
            yaw = rng.uniform(-0.2, 0.2) if j == k - 1 else sgn * rng.uniform(0.5, 1.1)
            ax = rotate(sdir, nrm, yaw)
            ln = unit(nrm + ax * rng.uniform(-0.15, 0.05) + perp(nrm) * rng.uniform(-0.12, 0.12))
            L = r * rng.uniform(0.62, 0.80) * (1.06 - 0.22 * t)
            h = (pos.z - zmin_c) / (zmax_c - zmin_c)
            outw = unit(pos - crown_c).dot(ln)
            light = 0.36 * h + 0.20 * max(0.0, ln.z) + 0.14 * (outw * 0.5 + 0.5) + 0.24 * a.z + rng.uniform(-0.08, 0.08)
            add_leaf(pos, ax, ln, L, L * rng.uniform(0.78, 0.92), 4 + light * 12)
            leaf_count += 1

fme = bpy.data.meshes.new("foliage")
fbm.to_mesh(fme)
fbm.free()
foliage = bpy.data.objects.new(f"ENV003_Oak_{VER}_Foliage", fme)
scene.collection.objects.link(foliage)

# ---------------------------------------------------------------- trunk mesh via skin modifier
me = bpy.data.meshes.new("trunk_skel")
me.from_pydata([n[0] for n in nodes], edges, [])
trunk = bpy.data.objects.new(f"ENV003_Oak_{VER}_Trunk", me)
scene.collection.objects.link(trunk)
skin = trunk.modifiers.new("skin", "SKIN")
skin.use_smooth_shade = True
for i, (p, r) in enumerate(nodes):
    sv = me.skin_vertices[0].data[i]
    sv.radius = (r, r)
    sv.use_root = (i == n_base)
sub = trunk.modifiers.new("sub", "SUBSURF")
sub.levels = 1
sub.render_levels = 1
bpy.context.view_layer.objects.active = trunk
trunk.select_set(True)
for m in list(trunk.modifiers):
    bpy.ops.object.modifier_apply(modifier=m.name)

# Bark: gentle vertical-grain displacement (geometry, not painted shading) and cut flat at the ground.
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


# cumulative length from the base along the skeleton for bark v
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
    reps = max(1, round(2 * math.pi * r / 0.42))
    u = (ang / (2 * math.pi)) % 1.0 * reps
    vv = (cumlen(edges[k][0]) * (1 - t) + cumlen(edges[k][1]) * t) / 0.9
    # vertical ridges: displacement along the local radial direction, stronger on the trunk
    ridge = math.sin(ang * reps * 3 + noise.noise(v.co * 3.0) * 2.0) * 0.5 + 0.5
    amp = min(0.018, r * 0.09)
    if rel_p.length > 1e-6:
        v.co += rel_p.normalized() * (ridge - 0.5) * amp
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
            dd, k, t = nearest_seg(lp.vert.co)
            u, vv, reps = 0.0, lp.vert.co.z / 0.9, 1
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
deps = bpy.context.evaluated_depsgraph_get()
allv = [o.matrix_world @ v.co for o in (trunk, foliage) for v in o.data.vertices]
mn = Vector((min(v.x for v in allv), min(v.y for v in allv), min(v.z for v in allv)))
mx = Vector((max(v.x for v in allv), max(v.y for v in allv), max(v.z for v in allv)))
size = mx - mn
sxy = min(TARGET["x"] / size.x, TARGET["y"] / size.y)
sz = TARGET["z"] / mx.z
cx, cy = 0.0, 0.0   # keep the trunk on the origin; crown asymmetry is deliberate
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


# deep interior (cool, readable) -> middle values -> sunlit (art guide palette)
stops = [(0.0, hexc("34522F")), (0.25, hexc("4C6E3B")), (0.5, hexc("688C3F")), (0.72, hexc("8DA846")),
         (0.88, hexc("ADBB52")), (1.0, hexc("C6CF6C"))]


def pal_fn(x, y):
    t = x / (PAL_W - 1)
    for k in range(len(stops) - 1):
        if stops[k][0] <= t <= stops[k + 1][0]:
            a, b = stops[k], stops[k + 1]
            f = (t - a[0]) / (b[0] - a[0])
            c = [a[1][i] * (1 - f) + b[1][i] * f for i in range(3)]
            break
    tip = y / (PAL_H - 1)        # base of the leaf slightly deeper, tip slightly warmer and lighter
    m = 0.86 + 0.20 * tip
    c = [min(1.0, c[0] * m + 0.025 * tip), min(1.0, c[1] * m), c[2] * (m - 0.04 * tip)]
    return tuple(srgb_to_lin(v) for v in c)


def bark_fn(x, y):
    u, v = x / 256.0, y / 256.0
    # periodic in u and v: integer frequencies only
    g = 0.0
    for fq, a, ph in ((3, 0.35, 0.3), (7, 0.25, 1.7), (13, 0.18, 2.9), (29, 0.12, 0.8)):
        g += a * math.sin(2 * math.pi * (fq * u + 0.6 * math.sin(2 * math.pi * (2 * v + ph * 0.1)) / fq) + ph)
    w = 0.08 * math.sin(2 * math.pi * (5 * v + 3 * u)) + 0.05 * math.sin(2 * math.pi * (11 * v - 7 * u))
    t = max(0.0, min(1.0, 0.5 + 0.55 * g + w))
    dark, mid, light = hexc("5C4A3A"), hexc("83705A"), hexc("A69276")
    c = [dark[i] + (mid[i] - dark[i]) * min(1, t * 1.6) for i in range(3)] if t < 0.62 else \
        [mid[i] + (light[i] - mid[i]) * (t - 0.62) / 0.38 for i in range(3)]
    return tuple(srgb_to_lin(v) for v in c)


img_pal = make_image("oak_foliage_palette", PAL_W, PAL_H, pal_fn)
img_bark = make_image("oak_bark_grain", 256, 256, bark_fn)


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


trunk.data.materials.append(make_mat("oak_bark", img_bark, 0.88, 0.25))
foliage.data.materials.append(make_mat("oak_foliage", img_pal, 0.74, 0.32))

root = bpy.data.objects.new(f"ENV003_Oak_{VER}", None)
scene.collection.objects.link(root)
for o in (trunk, foliage):
    o.parent = root

# ---------------------------------------------------------------- save and export
blend = os.path.join(OUT, f"oak_{VER.lower()}.blend")
glb = os.path.join(OUT, f"oak_{VER.lower()}_game.glb")
bpy.ops.object.select_all(action="DESELECT")
for o in (root, trunk, foliage):
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True,
                          export_yup=True, export_cameras=False, export_lights=False, export_animations=False,
                          export_extras=False, export_materials="EXPORT", export_texcoords=True,
                          export_normals=True, export_colors=False, export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)

tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
info = {"version": VER, "seed": SEED, "leaves": leaf_count, "clusters": len(clusters),
        "trunk_tris": tri(trunk), "foliage_tris": tri(foliage), "scale_xy": sxy, "scale_z": sz,
        "pre_fit_size": [round(size.x, 3), round(size.y, 3), round(mx.z, 3)]}
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, f"oak_{VER.lower()}_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
