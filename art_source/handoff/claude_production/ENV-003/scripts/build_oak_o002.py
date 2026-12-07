"""ENV-003 oak builder, O002 line (Fable). Deterministic: same seed and parameters give the same mesh.
O001 stays rebuildable from build_oak.py; this file carries the O002 changes asked for in Codex's native review.

Run headless:
  blender -b --factory-startup --python-exit-code 1 -P build_oak_o002.py -- <out_dir> <version> [seed]

Builds, in Blender Z-up metres with the trunk base at the origin:
  ENV003_Oak_<ver>            identity root empty
    ENV003_Oak_<ver>_Trunk     skin-modifier trunk, flared roots and limbs; materials oak_bark and oak_bark_moss
    ENV003_Oak_<ver>_Foliage   rosette clumps of closed, rounded, cupped leaves over one connected crown, oak_foliage

Changes from O001:
  - review envelope X4.2 / Y3.8 / Z4.5 (Codex, review only);
  - one connected crown: clumps sit on the outer surface of the UNION of the lobes, so lobe seams are covered;
    the lower lobes are smaller and subordinate;
  - clumps are rosettes (a top whorl radiating from a bright centre over a larger drooping whorl), of uneven size;
  - rounded leaf outline (7 points, blunt tip) instead of a pointed 5-point outline;
  - bark grain runs along the branch (no diagonal bands) at lower contrast; restrained moss on the root flare.
No external files are read; all textures are generated here and embedded.
"""
import bpy, bmesh, math, random, sys, os, json
from mathutils import Vector, Matrix, noise

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
VER = argv[1] if len(argv) > 1 else "O002"
SEED = int(argv[2]) if len(argv) > 2 else 7
os.makedirs(OUT, exist_ok=True)
rng = random.Random(SEED)
UP = Vector((0, 0, 1))
TARGET = {"x": 4.2, "y": 3.8, "z": 4.5}
NAME = f"ENV003_Oak_{VER}"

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
nodes, edges = [], []


def add_node(p, r):
    nodes.append((Vector(p), r))
    return len(nodes) - 1


def chain_to(start, target, r0, r1, segs, bow, jitter=0.05):
    a = nodes[start][0].copy()
    idx = []
    for s in range(1, segs + 1):
        t = s / segs
        p = a.lerp(target, t) + UP * (bow * math.sin(math.pi * t)) + \
            Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * jitter * math.sin(math.pi * t)
        i = add_node(p, r0 + (r1 - r0) * t)
        edges.append((start if s == 1 else idx[-1], i))
        idx.append(i)
    return idx


# One dominant dome with smaller, lower lobes around it (centre, radius, horizontal squash).
LOBES = [
    (Vector((0.10, 0.05, 3.20)), 1.18, 1.00),   # A  main dome
    (Vector((1.22, -0.30, 2.72)), 0.86, 0.96),  # B  right shoulder
    (Vector((-1.18, 0.28, 2.66)), 0.80, 0.96),  # C  left shoulder, a little lower
    (Vector((0.05, 1.05, 2.80)), 0.80, 0.96),   # D  back
    (Vector((-0.45, -0.98, 2.50)), 0.66, 0.94), # E  small low front lobe
    (Vector((0.80, 0.40, 3.62)), 0.62, 1.00),   # F  high right-back cap, breaks the dome symmetry
]

# Trunk: short and thick, flared into roots.
n_base = add_node((0, 0, 0.0), 0.60)
n_r1 = add_node((0.0, 0.0, 0.26), 0.46)
n_t1 = add_node((0.03, -0.01, 0.66), 0.37)
n_t2 = add_node((0.05, 0.0, 0.98), 0.35)
n_fork = add_node((0.06, 0.02, 1.34), 0.34)
edges += [(n_base, n_r1), (n_r1, n_t1), (n_t1, n_t2), (n_t2, n_fork)]
TRUNK_IDS = {n_base, n_r1, n_t1, n_t2, n_fork}

root_specs = [(10, 0.82, 0.30), (58, 0.58, 0.24), (112, 0.72, 0.28), (165, 0.54, 0.23), (214, 0.78, 0.29),
              (268, 0.52, 0.22), (318, 0.66, 0.26)]
for k, (az, ln, r) in enumerate(root_specs):
    hub = n_base if k % 2 == 0 else n_r1
    a = from_az_el(az + rng.uniform(-8, 8), 0)
    mid = add_node(a * ln * 0.42 + Vector((0, 0, 0.13)), r * 0.70)
    end = add_node(a * ln + Vector((0, 0, -0.05)), 0.09)
    edges += [(hub, mid), (mid, end)]
    TRUNK_IDS |= {mid, end}

# Limbs: three primaries (A, B, C) from the fork; D, E, F branch off them. Each is a quadratic curve that leaves
# outward, then rises into its lobe and stops inside it.
limb_ends = [None] * len(LOBES)
PARENT = {0: None, 1: None, 2: None, 3: (0, 1), 4: (2, 1), 5: (0, 3)}
for li in (0, 1, 2, 3, 4, 5):
    c, R, _ = LOBES[li]
    par = PARENT[li]
    start = n_fork if par is None else limb_ends[par[0]][par[1]]
    p0 = nodes[start][0]
    r0 = (0.12 + 0.09 * R) if par is None else nodes[start][1] * 0.72
    d = c - p0
    e = p0 + Vector((d.x * 0.62, d.y * 0.62, d.z * 0.22))
    tgt = c - unit(c - e) * R * 0.35
    segs = 5 if par is None else 3
    ch, prev = [], start
    for k in range(1, segs + 1):
        t = k / segs
        q = p0 * (1 - t) ** 2 + e * (2 * t * (1 - t)) + tgt * t * t
        q += Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * 0.025 * math.sin(math.pi * t)
        i = add_node(q, r0 * (1 - 0.60 * t))
        edges.append((prev, i))
        ch.append(i)
        prev = i
    limb_ends[li] = ch

# ---------------------------------------------------------------- foliage
PAL_W, PAL_H = 16, 8
fbm = bmesh.new()
fuv = fbm.loops.layers.uv.new("UVMap")


def pal_uv(col, row):
    col = max(0, min(PAL_W - 1, int(col)))
    row = max(0, min(PAL_H - 1, int(row)))
    return ((col + 0.5) / PAL_W, (row + 0.5) / PAL_H)


OUTLINE = [(0.0, 0.0), (0.20, 0.42), (0.58, 0.50), (0.92, 0.26), (0.92, -0.26), (0.58, -0.50), (0.20, -0.42)]


def add_leaf(base, axis, nrm, L, W, col):
    """Closed, cupped leaf with a rounded, blunt tip. 7 outline points, raised top centre, shallow bottom."""
    axis = unit(axis)
    nrm = unit(nrm - axis * nrm.dot(axis))
    side = axis.cross(nrm).normalized()
    cup = 0.17 * W
    vs = []
    for x, y in OUTLINE:
        p = base + axis * (x * L) + side * (y * W) - nrm * (cup * (abs(y) / 0.5) ** 1.6) - nrm * (0.05 * L * x * x)
        vs.append((fbm.verts.new(p), x))
    top = fbm.verts.new(base + axis * (0.50 * L) + nrm * (0.08 * W))
    bot = fbm.verts.new(base + axis * (0.50 * L) - nrm * (0.05 * W))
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


def lobe_point(li, d):
    c, R, sq = LOBES[li]
    return c + Vector((d.x * R, d.y * R, d.z * R * 0.80 * sq))


def inside_other(p, li, margin):
    for lj, (c, R, sq) in enumerate(LOBES):
        if lj == li:
            continue
        q = p - c
        if (q.x / R) ** 2 + (q.y / R) ** 2 + (q.z / (R * 0.80 * sq)) ** 2 < margin ** 2:
            return True
    return False


def add_core(li, k, col):
    """Dark closed interior volume, shrunk so it only fills the gaps between clumps."""
    c, R, sq = LOBES[li]
    res = bmesh.ops.create_icosphere(fbm, subdivisions=2, radius=1.0)
    for v in res["verts"]:
        d = v.co.normalized()
        g = 1.0 + 0.12 * noise.noise(d * 2.1 + Vector((li * 7.3, li * 2.7, 0)))
        v.co = c + Vector((d.x * R, d.y * R, d.z * R * 0.80 * sq)) * k * g
    fs = set()
    for v in res["verts"]:
        fs.update(v.link_faces)
    for f in fs:
        f.smooth = True
        for lp in f.loops:
            lp[fuv].uv = pal_uv(col, 3)


crown_c = sum((c for c, R, s in LOBES), Vector()) / len(LOBES)
zmin_c = min(c.z - R * 0.8 for c, R, s in LOBES)
zmax_c = max(c.z + R * 0.8 for c, R, s in LOBES) + 0.4

# Clump centres on the outer surface of the union of the lobes. Big clumps on top, smaller on the lower lobes.
clumps = []   # (centre, r, normal, lobe)
total_area = sum(R * R for c, R, s in LOBES)
N_CLUMPS = 132
for li, (c, R, sq) in enumerate(LOBES):
    want = round(N_CLUMPS * R * R / total_area)
    got, tries = 0, 0
    while got < want and tries < 8000:
        tries += 1
        d = unit(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))))
        if d.z < -0.55:
            continue
        p = lobe_point(li, d)
        if inside_other(p, li, 0.92):
            continue
        hz = (p.z - zmin_c) / (zmax_c - zmin_c)
        r = (rng.uniform(0.26, 0.40) if rng.random() < 0.5 else rng.uniform(0.40, 0.54)) * (0.80 + 0.35 * hz) * (1.0 if li in (0, 5) else 0.92)
        if any((p - q).length < 0.50 * (r + rq) for q, rq, _, _ in clumps):
            continue
        nrm = unit(Vector((d.x / R, d.y / R, d.z / (R * 0.80 * sq))))
        clumps.append((p, r, nrm, li))
        got += 1

for li in range(len(LOBES)):
    add_core(li, 0.74, 3)

# A few short secondary branches out to the lowest clumps, so wood shows in the junction gaps.
for li in range(len(LOBES)):
    mine = sorted([k for k in range(len(clumps)) if clumps[k][3] == li], key=lambda k: clumps[k][0].z)[:2]
    for k in mine:
        p, r, nrm, _ = clumps[k]
        chain_to(limb_ends[li][-1], p - nrm * r * 0.5, nodes[limb_ends[li][-1]][1] * 0.75, 0.028, 2, 0.05)


def leaf_light(pos, ln, bonus):
    h = (pos.z - zmin_c) / (zmax_c - zmin_c)
    outw = unit(pos - crown_c).dot(ln)
    return 0.34 * h + 0.22 * max(0.0, ln.z) + 0.14 * (outw * 0.5 + 0.5) + bonus + rng.uniform(-0.06, 0.06)


leaf_count = 0
for ci, (p, r, nrm, li) in enumerate(clumps):
    n = unit(nrm + UP * 0.45 + Vector((rng.gauss(0, 0.22), rng.gauss(0, 0.22), 0)))
    t0 = perp(n)
    t1 = n.cross(t0)
    centre = p + n * r * 0.18
    # top whorl: 5-7 leaves radiating from a bright centre, gently domed
    # lower whorl: 6-8 larger leaves, more drooping, offset in angle, closing the clump towards the core
    for whorl, (cnt, Lf, droop, lift, bonus) in enumerate(((rng.choice((4, 5, 6, 6, 7)), rng.uniform(0.52, 0.70), rng.uniform(0.15, 0.45), 0.0, 0.16),
                                                            (rng.choice((5, 6, 7, 8)), rng.uniform(0.70, 0.86), rng.uniform(0.55, 0.95), -0.22, 0.0))):
        ph = rng.uniform(0, 2 * math.pi)
        for j in range(cnt):
            ang = ph + 2 * math.pi * (j + rng.uniform(-0.18, 0.18)) / cnt
            radial = t0 * math.cos(ang) + t1 * math.sin(ang)
            ax = unit(radial - n * droop * rng.uniform(0.8, 1.2))
            L = r * Lf * rng.uniform(0.82, 1.12)
            base = centre + n * (lift * r) + radial * (0.06 * r if whorl == 0 else 0.22 * r)
            ln = unit(n + radial * (0.25 + 0.35 * whorl) + perp(radial) * rng.uniform(-0.1, 0.1))
            ln = unit(ln - ax * ln.dot(ax))
            add_leaf(base, ax, ln, L, L * rng.uniform(0.72, 0.86), 4 + leaf_light(base, ln, bonus) * 12)
            leaf_count += 1

fme = bpy.data.meshes.new("foliage")
fbm.to_mesh(fme)
fbm.free()
foliage = bpy.data.objects.new(f"{NAME}_Foliage", fme)
scene.collection.objects.link(foliage)

# ---------------------------------------------------------------- trunk mesh via skin modifier
me = bpy.data.meshes.new("trunk_skel")
me.from_pydata([q[0] for q in nodes], edges, [])
trunk = bpy.data.objects.new(f"{NAME}_Trunk", me)
scene.collection.objects.link(trunk)
skin = trunk.modifiers.new("skin", "SKIN")
skin.use_smooth_shade = True
for i, (pp, r) in enumerate(nodes):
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

bm = bmesh.new()
bm.from_mesh(trunk.data)
seg_a = [nodes[i][0] for i, j in edges]
seg_b = [nodes[j][0] for i, j in edges]
seg_r = [0.5 * (nodes[i][1] + nodes[j][1]) for i, j in edges]


def nearest_seg(pt):
    best = (1e9, 0, 0.0)
    for k in range(len(edges)):
        a, b = seg_a[k], seg_b[k]
        ab = b - a
        t = max(0.0, min(1.0, (pt - a).dot(ab) / max(ab.length_squared, 1e-12)))
        dd = (a + ab * t - pt).length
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
    # shallow ridges along the branch axis (no twist), so the grain follows the wood
    ridge = math.sin(ang * reps * 3 + noise.noise(Vector((v.co.x, v.co.y, v.co.z * 0.25)) * 3.0) * 1.2) * 0.5 + 0.5
    amp = min(0.014, r * 0.07)
    if rel_p.length > 1e-6:
        v.co += rel_p.normalized() * (ridge - 0.5) * amp
    vinfo[v.index] = (u, vv, reps)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, -0.02),
                       plane_no=(0, 0, 1), clear_inner=True)
uvl = bm.loops.layers.uv.new("UVMap")
moss_faces = 0
for f in bm.faces:
    us = []
    for lp in f.loops:
        if lp.vert.index in vinfo:
            u, vv, reps = vinfo[lp.vert.index]
        else:
            u, vv, reps = 0.0, lp.vert.co.z / 0.9, 1
        us.append([u, vv, reps])
    mx = max(x[0] for x in us)
    for x in us:
        if mx - x[0] > 0.5 * x[2]:
            x[0] += x[2]
    for lp, x in zip(f.loops, us):
        lp[uvl].uv = (x[0], x[1])
    f.smooth = True
    # restrained moss: upward-facing faces low on the root flare, broken up by noise
    cz = f.calc_center_median()
    lim = 0.16 + 0.10 * noise.noise(cz * 2.7 + Vector((3.1, 0.7, 0)))
    if cz.z < lim and f.normal.z > 0.15 and Vector((cz.x, cz.y)).length > 0.30:
        f.material_index = 1
        moss_faces += 1
bm.to_mesh(trunk.data)
bm.free()

# ---------------------------------------------------------------- fit the review envelope
allv = [o.matrix_world @ v.co for o in (trunk, foliage) for v in o.data.vertices]
mn = Vector((min(v.x for v in allv), min(v.y for v in allv), min(v.z for v in allv)))
mx = Vector((max(v.x for v in allv), max(v.y for v in allv), max(v.z for v in allv)))
size = mx - mn
sx, sy, sz = TARGET["x"] / size.x, TARGET["y"] / size.y, TARGET["z"] / mx.z
S = Matrix.Diagonal((sx, sy, sz, 1.0))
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
    tip = y / (PAL_H - 1)        # leaf base (the clump centre) a touch lighter and warmer, tip a touch deeper
    m = 1.06 - 0.16 * tip
    c = [min(1.0, c[0] * m + 0.02 * (1 - tip)), min(1.0, c[1] * m), c[2] * m]
    return tuple(srgb_to_lin(v) for v in c)


def grain(u, v, seed):
    # fibres along v (the branch direction): variation across u, slowly wandering along v. Periodic.
    g = 0.0
    for fq, a, ph in ((5, 0.30, 0.3), (11, 0.22, 1.7), (23, 0.14, 2.9)):
        g += a * math.sin(2 * math.pi * (fq * u + 0.15 * math.sin(2 * math.pi * (v + ph * 0.2 + seed))) + ph)
    return g


def bark_fn(x, y):
    u, v = x / 256.0, y / 256.0
    t = max(0.0, min(1.0, 0.5 + 0.42 * grain(u, v, 0.0)))
    dark, mid, light = hexc("625040"), hexc("806C56"), hexc("9C8A70")
    c = [dark[i] + (mid[i] - dark[i]) * min(1, t * 1.6) for i in range(3)] if t < 0.62 else \
        [mid[i] + (light[i] - mid[i]) * (t - 0.62) / 0.38 for i in range(3)]
    return tuple(srgb_to_lin(q) for q in c)


def moss_fn(x, y):
    u, v = x / 128.0, y / 128.0
    t = max(0.0, min(1.0, 0.5 + 0.42 * grain(u, v, 0.0)))
    m = 0.55 + 0.25 * math.sin(2 * math.pi * (3 * u + 2 * v)) * math.sin(2 * math.pi * (2 * u - 3 * v))
    bark = [hexc("625040")[i] * (1 - t) + hexc("8A7660")[i] * t for i in range(3)]
    moss = [hexc("5E7A36")[i] * (1 - t * 0.5) + hexc("7E9446")[i] * t * 0.5 for i in range(3)]
    c = [bark[i] * (1 - m) + moss[i] * m for i in range(3)]
    return tuple(srgb_to_lin(q) for q in c)


img_pal = make_image("oak_foliage_palette", PAL_W, PAL_H, pal_fn)
img_bark = make_image("oak_bark_grain", 256, 256, bark_fn)
img_moss = make_image("oak_bark_moss", 128, 128, moss_fn)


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


trunk.data.materials.append(make_mat("oak_bark", img_bark, 0.90, 0.22))
trunk.data.materials.append(make_mat("oak_bark_moss", img_moss, 0.95, 0.18))
foliage.data.materials.append(make_mat("oak_foliage", img_pal, 0.76, 0.30))

root = bpy.data.objects.new(NAME, None)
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

tri = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons)
info = {"version": VER, "seed": SEED, "leaves": leaf_count, "clumps": len(clumps), "moss_faces": moss_faces,
        "trunk_tris": tri(trunk), "foliage_tris": tri(foliage), "scale_xyz": [sx, sy, sz],
        "pre_fit_size": [round(size.x, 3), round(size.y, 3), round(mx.z, 3)]}
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, f"oak_{VER.lower()}_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
