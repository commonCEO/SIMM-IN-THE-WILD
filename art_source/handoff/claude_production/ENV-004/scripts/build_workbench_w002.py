"""ENV-004 workbench W002 builder (Fable). Bounded refinement of W001 (build_workbench_w001.py, kept unchanged), answering
Codex 4e02418: quieter honey wood, cup and hammer 25% larger, a rounded vise with a real screw and guide connection,
and cloth with two or three unequal hanging folds. Everything else is W001's. Original W001 header follows.

Hero camp workbench authored from the approved clearing reference and the
runtime footprint contract (width 1.4 m, depth 0.8 m, height 0.9 m; grounded pivot; front = Godot +Z = Blender -Y).
Answers Codex's dispatch at 13409e1. Deterministic: same seed gives the same mesh and textures.

  blender -b --factory-startup --python-exit-code 1 -P build_workbench_w002.py -- <out_dir> [seed]

Builds, in Blender Z-up metres, pivot at the centre of the footprint on the ground, front towards -Y:
  ENV004_Workbench_W002               identity root empty
    ENV004_Workbench_W002_Top          four worktop planks                         workbench_wood
    ENV004_Workbench_W002_Frame        shaped legs, aprons, stretchers, pegs       workbench_wood
    ENV004_Workbench_W002_Tray         divided tool tray                           workbench_wood
    ENV004_Workbench_W002_Tools        hammer, chisels, punch, wrench, nail, ore   workbench_wood + workbench_metal
    ENV004_Workbench_W002_Vise         face vise with screw and crank wheel        workbench_metal
    ENV004_Workbench_W002_Cup          hollow metal cup                            workbench_metal
    ENV004_Workbench_W002_Cloth        draped linen and a parchment pad            workbench_cloth
Every board is a subdivided box with rounded bevels, a little hand-made unevenness and UVs laid along its own grain
direction (end faces take end-grain tiles). Textures (albedo and tangent-space normal for wood and cloth, albedo for
metal) are generated here with numpy and embedded. No image or lighting is baked in.
"""
import bpy, bmesh, math, random, sys, os, json
import numpy as np
from mathutils import Vector, Matrix, noise
SC = Matrix.Scale(1.25, 4)   # W002: cup and hammer 25% larger about their anchors

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
SEED = int(argv[1]) if len(argv) > 1 else 3
os.makedirs(OUT, exist_ok=True)
rng = random.Random(SEED)
NAME = "ENV004_Workbench_W002"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"

# ---------------------------------------------------------------- dimensions (metres)
W, D = 1.40, 0.80          # worktop: full contract width and depth
TOP_T = 0.105              # worktop thickness (the reference reads a thick, chunky top)
TOP_Z = 0.640              # worktop surface height
LEG = 0.165                # leg section at the top (block legs)
TAPER = 0.93               # leg section at the foot, relative to the top
LEG_X, LEG_Y = 0.540, 0.250
APRON_H, APRON_T = 0.130, 0.060
BEV = 0.014                # board edge round

# ---------------------------------------------------------------- texture atlases (numpy)
TEX = 1024


def vnoise(shape, cells, seed):
    """Value noise: random grid of cells[0] x cells[1], smoothly interpolated to shape (tileable)."""
    r = np.random.RandomState(seed)
    g = r.rand(cells[0], cells[1])
    h, w = shape
    y = np.linspace(0, cells[0], h, endpoint=False)
    x = np.linspace(0, cells[1], w, endpoint=False)
    y0 = np.floor(y).astype(int)
    x0 = np.floor(x).astype(int)
    fy = (y - y0)[:, None]
    fx = (x - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy)
    fx = fx * fx * (3 - 2 * fx)
    y1 = (y0 + 1) % cells[0]
    x1 = (x0 + 1) % cells[1]
    a = g[y0][:, x0]
    b = g[y0][:, x1]
    c = g[y1][:, x0]
    d = g[y1][:, x1]
    return a * (1 - fx) * (1 - fy) + b * fx * (1 - fy) + c * (1 - fx) * fy + d * fx * fy


def srgb2lin(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


# Wood atlas. v in [0.25, 1]: long grain (stripes run along u, the board's length). v in [0, 0.25]: four end-grain
# tiles (u quarters): growth rings round an off-centre pith; tile 3 is darker and cooler (pegs and joint ends).
def wood_maps():
    H = Wd = TEX
    v = (np.arange(H)[:, None] + 0.5) / H * np.ones((1, Wd))
    u = (np.arange(Wd)[None, :] + 0.5) / Wd * np.ones((H, 1))
    light, mid, dark = hexrgb("E6C79C"), hexrgb("D9B78A"), hexrgb("C29E70")
    # long grain: warped stripes (growth rings cut along the board), fine pores, slow tone drift
    warp = 0.030 * (vnoise((H, Wd), (6, 3), 11) - 0.5) + 0.012 * np.sin(u * 2 * math.pi * 1.0 + v * 9.0)
    ring = (v * 30.0 + warp * 30.0 + 0.8 * vnoise((H, Wd), (24, 2), 12)) % 1.0
    late = np.clip((ring - 0.72) / 0.18, 0, 1) * np.clip((1.0 - ring) / 0.10, 0, 1)
    pores = (vnoise((H, Wd), (256, 8), 13) - 0.5)
    tone = vnoise((H, Wd), (5, 2), 14)
    t = 0.18 + 0.42 * tone + 0.14 * late + 0.03 * pores
    t = np.clip(t, 0, 1)[..., None]
    lg = light * (1 - t) + dark * t
    lg = lg * (0.985 + 0.03 * vnoise((H, Wd), (40, 4), 15)[..., None])
    hgt_lg = -0.30 * late - 0.10 * np.clip(pores, 0, None) - 0.8 * tone
    # end grain tiles
    eg = np.zeros((H, Wd, 3))
    hgt_eg = np.zeros((H, Wd))
    tile = np.clip((u * 4).astype(int), 0, 3)
    tu = (u * 4) % 1.0
    tv = (v * 4) % 1.0
    r = np.random.RandomState(21)
    px = r.uniform(0.25, 0.75, 4)[tile]
    py = r.uniform(-0.6, 0.2, 4)[tile]
    rad = np.sqrt((tu - px) ** 2 + (tv - py) ** 2)
    rr = (rad * 22.0 + 0.6 * vnoise((H, Wd), (16, 16), 22)) % 1.0
    ringd = np.clip((rr - 0.70) / 0.2, 0, 1)
    checks = np.clip(1 - np.abs(np.sin(np.arctan2(tv - py, tu - px) * 7 + 0.5)) * 12, 0, 1) * 0.25
    te = np.clip(0.42 + 0.40 * ringd + checks, 0, 1)[..., None]
    eg = mid * (1 - te) + dark * te
    darkt = (tile == 3)[..., None]
    eg = np.where(darkt, eg * np.array([0.62, 0.58, 0.60]), eg)
    hgt_eg = -0.4 * ringd - 0.5 * checks
    in_lg = (v >= 0.25)
    alb = np.where(in_lg[..., None], lg, eg)
    hgt = np.where(in_lg, hgt_lg, hgt_eg)
    return alb, hgt


def normal_from_height(hgt, strength):
    gy, gx = np.gradient(hgt)
    n = np.stack([-gx * strength, -gy * strength, np.ones_like(hgt)], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


# Cloth atlas: u in [0, 0.75] linen (plain weave, off-white, slight slub); u in [0.75, 1] parchment for the pad.
def cloth_maps():
    H = Wd = 512
    v = (np.arange(H)[:, None] + 0.5) / H * np.ones((1, Wd))
    u = (np.arange(Wd)[None, :] + 0.5) / Wd * np.ones((H, 1))
    f = 64.0
    warp_t = 0.5 + 0.5 * np.sin(2 * math.pi * f * u)
    weft_t = 0.5 + 0.5 * np.sin(2 * math.pi * f * v)
    check = (np.floor(f * u) + np.floor(f * v)) % 2
    weave = np.where(check > 0, warp_t, weft_t)
    slub = vnoise((H, Wd), (64, 6), 31)
    lin = hexrgb("EFE8D8") * (0.94 + 0.04 * weave + 0.04 * (slub - 0.5))[..., None]
    par = hexrgb("D9C29A") * (0.93 + 0.10 * (vnoise((H, Wd), (12, 12), 32) - 0.5))[..., None]
    alb = np.where((u < 0.75)[..., None], lin, par)
    hgt = np.where(u < 0.75, 0.25 * weave + 0.3 * slub, 0.15 * vnoise((H, Wd), (30, 30), 33))
    return alb, hgt


def metal_maps():
    H = Wd = 256
    base = hexrgb("B2B6BB")
    n = vnoise((H, Wd), (16, 16), 41) - 0.5
    sc = vnoise((H, Wd), (96, 4), 42) - 0.5
    alb = base * (1.0 + 0.04 * n + 0.025 * sc)[..., None]
    return alb


def to_image(name, arr, lin=True, non_color=False):
    h, w = arr.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=False)
    if non_color:
        img.colorspace_settings.name = "Non-Color"     # before the pixels, or Blender sRGB-encodes the values
    data = srgb2lin(arr) if lin else arr
    rgba = np.concatenate([np.clip(data, 0, 1), np.ones((h, w, 1))], axis=2).astype(np.float32)
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.pack()
    return img


w_alb, w_h = wood_maps()
c_alb, c_h = cloth_maps()
img_wood = to_image("workbench_wood_albedo", w_alb)
img_wood_n = to_image("workbench_wood_normal", normal_from_height(w_h, 1.3), lin=False, non_color=True)
img_cloth = to_image("workbench_cloth_albedo", c_alb)
img_cloth_n = to_image("workbench_cloth_normal", normal_from_height(c_h, 1.6), lin=False, non_color=True)
img_metal = to_image("workbench_metal_albedo", metal_maps())


def make_mat(name, img, nimg, rough, spec, metallic):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    if nimg is not None:
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = nimg
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = 0.8
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular"].default_value = spec
    b.inputs["Metallic"].default_value = metallic
    return m


MAT = {"wood": make_mat("workbench_wood", img_wood, img_wood_n, 0.74, 0.30, 0.0),
       "metal": make_mat("workbench_metal", img_metal, None, 0.50, 0.40, 0.40),
       "cloth": make_mat("workbench_cloth", img_cloth, img_cloth_n, 0.92, 0.18, 0.0)}
MAT_IDX = {}   # per part object: material name -> slot index

# ---------------------------------------------------------------- geometry helpers
PARTS = {}     # part name -> bmesh


def part(name):
    if name not in PARTS:
        bm = bmesh.new()
        bm.loops.layers.uv.new("UVMap")
        PARTS[name] = (bm, [])
    return PARTS[name]


def slot(pname, mat):
    bm, mats = part(pname)
    if mat not in mats:
        mats.append(mat)
    return mats.index(mat)


def board(pname, size, mtx, long_axis, bev=BEV, seg=3, grid=0.030, taper=None, wear=0.0015, eg_tile=None, seed=0):
    """A beveled, slightly uneven board. size in its local axes, centred at the origin; mtx places it.
    long_axis: index of the grain direction. taper: (axis_along, scale_at_min_end) scales the two other axes."""
    bm = bmesh.new()
    hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
    nx, ny, nz = [max(1, int(round(s / grid))) for s in size]
    # build a closed box with a grid on each face
    res = bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    for ax, n in ((0, nx), (1, ny), (2, nz)):
        if n > 1:
            edges = [e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co)[ax]) > 1e-6]
            bmesh.ops.subdivide_edges(bm, edges=edges, cuts=n - 1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.join_triangles(bm, faces=bm.faces, angle_face_threshold=0.01, angle_shape_threshold=3.0)
    if taper:
        a, k = taper
        for v in bm.verts:
            t = (v.co[a] + size[a] / 2) / size[a]          # 0 at the min end, 1 at the max end
            s_ = k + (1 - k) * t
            for o in range(3):
                if o != a:
                    v.co[o] *= s_
    sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.9]
    bmesh.ops.bevel(bm, geom=sharp, offset=bev, offset_type="OFFSET", segments=seg, profile=0.5, affect="EDGES",
                    clamp_overlap=True)
    # hand-made unevenness: low-frequency push along the normal, a little more near the corners
    bm.normal_update()
    off = Vector((seed * 1.37, seed * 2.11, seed * 0.73))
    for v in bm.verts:
        q = v.co
        corner = sum(1 for o in range(3) if abs(abs(q[o]) - (size[o] / 2)) < bev * 1.5 and o != long_axis)
        amp = wear * (1.0 + 0.8 * corner)
        v.co = q + v.normal * amp * noise.noise(q * 9.0 + off)
    # UVs along the grain
    uvl = bm.loops.layers.uv.new("UVMap")
    a = long_axis
    others = [o for o in range(3) if o != a]
    voff = rng.uniform(0.0, 0.26)
    uoff = rng.uniform(0.0, 0.10)
    tile = eg_tile if eg_tile is not None else rng.randint(0, 2)
    bm.normal_update()
    for f in bm.faces:
        n = f.normal
        f.smooth = True
        if abs(n[a]) > 0.65:
            # end grain tile: project on the two other axes
            for lp in f.loops:
                c = lp.vert.co
                tu = 0.5 + c[others[0]] / 0.22
                tv = 0.5 + c[others[1]] / 0.22
                lp[uvl].uv = ((tile + min(0.98, max(0.02, tu))) / 4, min(0.98, max(0.02, tv)) * 0.25)
        else:
            b = others[0] if abs(n[others[0]]) < abs(n[others[1]]) else others[1]
            for lp in f.loops:
                c = lp.vert.co
                uu = uoff + (c[a] + size[a] / 2) / 1.55
                vv = 0.25 + (voff + (c[b] + size[b] / 2) / 0.50) * 0.75
                lp[uvl].uv = (uu, min(0.999, vv))
    bm.transform(mtx)
    merge(pname, bm, "wood", uvl)
    bm.free()


def merge(pname, src, mat, uvl):
    """Append bmesh src into part pname with material mat."""
    dst, _ = part(pname)
    si = slot(pname, mat)
    duvl = dst.loops.layers.uv["UVMap"]
    vmap = {}
    src.verts.index_update()
    for v in src.verts:
        vmap[v] = dst.verts.new(v.co)
    # bmesh.ops.solidify creates its rim faces in a run-dependent order; sort by vertex ids for a repeatable GLB
    for f in sorted(src.faces, key=lambda f: (min(v.index for v in f.verts), tuple(sorted(v.index for v in f.verts)))):
        try:
            nf = dst.faces.new([vmap[v] for v in f.verts])
        except ValueError:
            continue
        nf.smooth = f.smooth
        nf.material_index = si
        for l1, l2 in zip(f.loops, nf.loops):
            l2[duvl].uv = l1[uvl].uv if uvl is not None else (0.5, 0.5)


def T(x, y, z):
    return Matrix.Translation((x, y, z))


def R(deg, axis):
    return Matrix.Rotation(math.radians(deg), 4, axis)


def lathe(pname, mat, profile, seg, mtx, uv_u=(0.0, 1.0), uv_v=(0.0, 1.0), close_ends=True):
    """Solid of revolution about local Z from a list of (r, z); UVs wrap u round, v along the profile."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    rings = []
    for (r, z) in profile:
        ring = [bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z))
                for k in range(seg)]
        rings.append(ring)
    L = len(profile)
    for i in range(L - 1):
        for k in range(seg):
            a, b = rings[i][k], rings[i][(k + 1) % seg]
            c, d = rings[i + 1][(k + 1) % seg], rings[i + 1][k]
            if a.co == b.co or c.co == d.co:
                pts = [a, c, d] if a.co == b.co else [a, b, d]
            else:
                pts = [a, b, c, d]
            try:
                f = bm.faces.new(pts)
            except ValueError:
                continue
            f.smooth = True
            for lp in f.loops:
                kk = [rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]].index(lp.vert) \
                    if lp.vert in (rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]) else 0
                uu = (k + (1 if kk in (1, 2) else 0)) / seg
                vv = (i + (1 if kk in (2, 3) else 0)) / (L - 1)
                lp[uvl].uv = (uv_u[0] + uu * (uv_u[1] - uv_u[0]), uv_v[0] + vv * (uv_v[1] - uv_v[0]))
    if close_ends:
        for ring in (rings[0], rings[-1]):
            if ring[0].co.xy.length > 1e-6:
                try:
                    f = bm.faces.new(ring if ring is rings[-1] else list(reversed(ring)))
                    f.smooth = False
                    for lp in f.loops:
                        lp[uvl].uv = (uv_u[0] + 0.5 * (uv_u[1] - uv_u[0]), uv_v[0] + 0.1 * (uv_v[1] - uv_v[0]))
                except ValueError:
                    pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.transform(mtx)
    merge(pname, bm, mat, uvl)
    bm.free()


def rbox(pname, mat, size, mtx, bev=0.004, seg=2, uv=((0.1, 0.1), (0.9, 0.9))):
    """Small beveled box for metal parts; simple box-projected UVs inside the uv rectangle."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, offset_type="OFFSET", segments=seg, profile=0.5,
                    affect="EDGES", clamp_overlap=True)
    uvl = bm.loops.layers.uv.new("UVMap")
    m = max(size)
    for f in bm.faces:
        f.smooth = True
        n = f.normal
        ax = max(range(3), key=lambda o: abs(n[o]))
        o1, o2 = [o for o in range(3) if o != ax]
        for lp in f.loops:
            c = lp.vert.co
            lp[uvl].uv = (uv[0][0] + (0.5 + c[o1] / m) * (uv[1][0] - uv[0][0]),
                          uv[0][1] + (0.5 + c[o2] / m) * (uv[1][1] - uv[0][1]))
    bm.transform(mtx)
    merge(pname, bm, mat, uvl)
    bm.free()


def torus(pname, mat, R_, r_, seg, rseg, mtx):
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    vs = [[bm.verts.new(((R_ + r_ * math.cos(2 * math.pi * j / rseg)) * math.cos(2 * math.pi * i / seg),
                         (R_ + r_ * math.cos(2 * math.pi * j / rseg)) * math.sin(2 * math.pi * i / seg),
                         r_ * math.sin(2 * math.pi * j / rseg))) for j in range(rseg)] for i in range(seg)]
    for i in range(seg):
        for j in range(rseg):
            f = bm.faces.new((vs[i][j], vs[(i + 1) % seg][j], vs[(i + 1) % seg][(j + 1) % rseg], vs[i][(j + 1) % rseg]))
            f.smooth = True
            for lp in f.loops:
                lp[uvl].uv = (0.2 + 0.6 * i / seg, 0.2 + 0.6 * j / rseg)
    bm.transform(mtx)
    merge(pname, bm, mat, uvl)
    bm.free()


# ---------------------------------------------------------------- worktop: four planks along X with small gaps
GAP = 0.006
widths = [0.205, 0.190, 0.200, 0.205 - 0.0]
scale_w = (D - GAP * 3) / sum(widths)
widths = [w * scale_w for w in widths]
y = -D / 2
for i, w in enumerate(widths):
    dz = rng.uniform(-0.002, 0.002)
    L = W - rng.uniform(0.0, 0.012)
    board("Top", (L, w, TOP_T), T(rng.uniform(-0.004, 0.004), y + w / 2, TOP_Z - TOP_T / 2 + dz), 0,
          bev=0.016, seg=3, wear=0.0018, seed=10 + i)
    y += w + GAP
# two cleats (battens) under the top, across the grain, joining the planks
for sx in (-0.40, 0.25):
    board("Top", (0.07, 2 * (LEG_Y + LEG / 2 - APRON_T - 0.012) - 0.01, 0.032), T(sx, 0.0, TOP_Z - TOP_T - 0.016), 1, bev=0.008, seg=2, seed=20)

# ---------------------------------------------------------------- frame
LEG_H = TOP_Z - TOP_T            # W002: legs reach the underside of the top (W001 stopped 32 mm short)
for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
    board("Frame", (LEG, LEG, LEG_H), T(sx * LEG_X, sy * LEG_Y, LEG_H / 2), 2, bev=0.014, seg=3,
          taper=(2, TAPER), wear=0.0016, seed=30 + i)
    # foot pad: a slightly wider rounded block, end grain down
    board("Frame", (LEG * 1.02, LEG * 1.02, 0.030), T(sx * LEG_X, sy * LEG_Y, 0.015), 2, bev=0.010, seg=2,
          wear=0.001, seed=40 + i, eg_tile=1)
# aprons: front and back along X, sides along Y, set back a little from the leg faces
AZ = LEG_H - APRON_H / 2          # W002: aprons meet the underside of the top
for sy in (-1, 1):
    board("Frame", (2 * LEG_X - LEG + 0.02, APRON_T, APRON_H), T(0, sy * (LEG_Y + LEG / 2 - APRON_T / 2 - 0.012), AZ),
          0, bev=0.010, seg=2, seed=50 + sy)
for sx in (-1, 1):
    board("Frame", (APRON_T, 2 * LEG_Y - LEG + 0.02, APRON_H), T(sx * (LEG_X + LEG / 2 - APRON_T / 2 - 0.012), 0, AZ),
          1, bev=0.010, seg=2, seed=55 + sx)
# low side stretchers (along Y) and a long centre stretcher (along X), the reference's lower rails
SZ = 0.150
for sx in (-1, 1):
    board("Frame", (0.090, 2 * LEG_Y + 0.02, 0.095), T(sx * LEG_X, 0, SZ), 1, bev=0.010, seg=2, seed=60 + sx)
board("Frame", (2 * LEG_X + 0.02, 0.080, 0.085), T(0, 0, SZ + 0.010), 0, bev=0.010, seg=2, seed=63)
# pegs: dark end-grain dowels through the leg joints, proud by 4 mm, on the front and side faces
PEG_R = 0.0135
for sx in (-1, 1):
    for sy in (-1, 1):
        x0, y0 = sx * LEG_X, sy * LEG_Y
        for z in (AZ + 0.022, AZ - 0.022, SZ):
            # front/back face (normal along Y) and outer side face (normal along X)
            lathe("Frame", "wood", [(0.0, 0.0), (PEG_R, 0.0), (PEG_R, 0.010), (PEG_R * 0.8, 0.0135), (0.0, 0.0140)], 8,
                  T(x0, y0 + sy * (LEG / 2 * (TAPER + (1 - TAPER) * z / LEG_H) - 0.006), z) @ R(-90 * sy, "X"),
                  uv_u=(0.76, 0.99), uv_v=(0.02, 0.23))
            lathe("Frame", "wood", [(0.0, 0.0), (PEG_R, 0.0), (PEG_R, 0.010), (PEG_R * 0.8, 0.0135), (0.0, 0.0140)], 8,
                  T(x0 + sx * (LEG / 2 * (TAPER + (1 - TAPER) * z / LEG_H) - 0.006), y0, z) @ R(90 * sx, "Y"),
                  uv_u=(0.76, 0.99), uv_v=(0.02, 0.23))

# ---------------------------------------------------------------- divided tool tray, back right
TX0, TX1, TY0, TY1 = 0.16, 0.62, 0.10, 0.355
TH, TT = 0.140, 0.020
tz0 = TOP_Z
board("Tray", (TX1 - TX0, TY1 - TY0, 0.014), T((TX0 + TX1) / 2, (TY0 + TY1) / 2, tz0 + 0.007), 0, bev=0.004, seg=2, seed=70)
for sy in (TY0 + TT / 2, TY1 - TT / 2):
    board("Tray", (TX1 - TX0, TT, TH), T((TX0 + TX1) / 2, sy, tz0 + TH / 2), 0, bev=0.005, seg=2, seed=71)
for sx in (TX0 + TT / 2, TX1 - TT / 2):
    board("Tray", (TT, TY1 - TY0 - 2 * TT, TH - 0.01), T(sx, (TY0 + TY1) / 2, tz0 + (TH - 0.01) / 2), 1, bev=0.005, seg=2,
          seed=72)
DIVX = TX0 + 0.25
board("Tray", (TT * 0.85, TY1 - TY0 - 2 * TT, TH * 0.72), T(DIVX, (TY0 + TY1) / 2, tz0 + TH * 0.36), 1, bev=0.004,
      seg=2, seed=73)
# W002: no carry bar or raised ends (the larger cup stands where the bar ran; the reference tray is an open box)

# ---------------------------------------------------------------- tools
def handle(pname, length, r0, r1, mtx, seg=10):
    prof = [(0.0, 0.0), (r0 * 0.85, 0.0), (r0, 0.006)]
    for k in range(1, 6):
        t = k / 6
        prof.append((r0 + (r1 - r0) * t + 0.0015 * math.sin(math.pi * t), length * t))
    prof += [(r1, length - 0.004), (r1 * 0.8, length), (0.0, length)]
    lathe(pname, "wood", prof, seg, mtx, uv_u=(0.0, 0.06), uv_v=(0.30, 0.95))


# hammer, lying on the top, front left of centre; W002: 25% larger about its anchor, anchor 0.07 m further left so
# the larger head stays off the parchment pad, raised so it rests on the top
hm = T(-0.24, -0.10, TOP_Z + 0.0350) @ R(-28, "Z") @ SC
handle("Tools", 0.30, 0.0215, 0.0245, hm @ T(-0.14, 0, 0) @ R(90, "Y"), seg=14)
rbox("Tools", "metal", (0.072, 0.170, 0.072), hm @ T(0.185, 0.0, 0.010), bev=0.012, seg=3)
lathe("Tools", "metal", [(0.0, 0.0), (0.033, 0.0), (0.036, 0.010), (0.035, 0.018), (0.0, 0.020)], 18,
      hm @ T(0.185, -0.082, 0.010) @ R(90, "X"))
rbox("Tools", "metal", (0.078, 0.020, 0.050), hm @ T(0.185, 0.093, 0.004), bev=0.007, seg=2)
# chisels and a punch standing in the tray's left bay, leaning back
for k, (dx, dy, lean, rot) in enumerate(((0.045, 0.06, 14, 10), (0.105, 0.035, 9, -15), (0.165, 0.065, 18, 4))):
    base = T(TX0 + dx, TY0 + dy + 0.03, tz0 + 0.019) @ R(rot, "Z") @ R(-lean, "X")
    rbox("Tools", "metal", (0.016 if k < 2 else 0.009, 0.004 if k < 2 else 0.009, 0.06), base @ T(0, 0, 0.03), bev=0.0015, seg=1)
    lathe("Tools", "metal", [(0.0, 0.0), (0.012, 0.0), (0.013, 0.012), (0.0, 0.012)], 10, base @ T(0, 0, 0.060))
    handle("Tools", 0.09 if k < 2 else 0.08, 0.016, 0.019, base @ T(0, 0, 0.072))   # W002: clear of the carry bar
# wrench hanging from a nail on the front apron, middle
apron_face = -(LEG_Y + LEG / 2 - 0.012)
nz = AZ + 0.01
lathe("Tools", "metal", [(0.0, 0.0), (0.004, 0.0), (0.004, 0.030), (0.008, 0.030), (0.008, 0.034), (0.0, 0.034)], 8,
      T(0.02, apron_face + 0.004, nz) @ R(90, "X"))
wr = T(0.02, apron_face - 0.020, nz - 0.0175) @ R(6, "Y")
torus("Tools", "metal", 0.022, 0.0085, 18, 8, wr @ R(90, "X"))
rbox("Tools", "metal", (0.030, 0.013, 0.200), wr @ T(0, 0, -0.122), bev=0.005, seg=2)
rbox("Tools", "metal", (0.072, 0.015, 0.036), wr @ T(0, 0, -0.236), bev=0.006, seg=2)
for sx in (-1, 1):
    rbox("Tools", "metal", (0.020, 0.015, 0.046), wr @ T(sx * 0.026, 0, -0.272), bev=0.005, seg=2)
# ore lump, front left of the top
bm_o = bmesh.new()
bmesh.ops.create_icosphere(bm_o, subdivisions=2, radius=0.038)
for v in bm_o.verts:
    v.co = Vector((v.co.x * 1.2, v.co.y, v.co.z * 0.75)) * (1 + 0.22 * noise.noise(v.co * 40 + Vector((3, 1, 2))))
uvo = bm_o.loops.layers.uv.new("UVMap")
for f in bm_o.faces:
    f.smooth = True
    for lp in f.loops:
        lp[uvo].uv = (0.5 + lp.vert.co.x * 4, 0.5 + lp.vert.co.y * 4)
bm_o.transform(T(-0.53, -0.12, TOP_Z + 0.030))   # W002: off the cloth's back edge
merge("Tools", bm_o, "metal", uvo)
bm_o.free()
# small round ingot; W002: on the top just in front of the tray, as the larger cup now fills the right bay
lathe("Tools", "metal", [(0.0, 0.0), (0.024, 0.0), (0.030, 0.012), (0.026, 0.030), (0.0, 0.034)], 14,
      T(TX1 - 0.07, TY0 - 0.045, tz0 + 0.003))

# ---------------------------------------------------------------- vise, front right
# W002: rounded jaw body and lip, a boss and collar where the screw leaves the jaw, screw and two guide bars running
# under the worktop over the apron into a rear nut block fixed under the top. Same jaw, wheel and knob positions as W001.
VX = 0.43
VS = 0.39                                       # screw line (left of the jaw centre, clear of the leg)
vf = -D / 2
SCZ = TOP_Z - TOP_T - 0.016                     # screw and guide height: just under the worktop, above the apron
rbox("Vise", "metal", (0.230, 0.060, 0.170), T(VX, vf - 0.032, TOP_Z - 0.065), bev=0.024, seg=4)        # front jaw
rbox("Vise", "metal", (0.236, 0.026, 0.034), T(VX, vf - 0.018, TOP_Z + 0.002), bev=0.011, seg=3)        # rounded lip
lathe("Vise", "metal", [(0.0, 0.0), (0.040, 0.0), (0.044, 0.006), (0.042, 0.016), (0.030, 0.022), (0.0, 0.022)], 20,
      T(VS, vf - 0.058, SCZ) @ R(90, "X"))                                                         # boss on jaw face
for sx in (-0.055, 0.055):
    lathe("Vise", "metal", [(0.0, 0.0), (0.009, 0.0), (0.009, 0.195), (0.0, 0.195)], 12,
          T(VS + sx, vf + 0.185, SCZ) @ R(90, "X"))                                               # guide bars
    lathe("Vise", "metal", [(0.0, 0.0), (0.016, 0.0), (0.017, 0.008), (0.012, 0.012), (0.0, 0.012)], 12,
          T(VS + sx, vf - 0.058, SCZ) @ R(90, "X"))                                               # bar end nuts
lathe("Vise", "metal", [(0.0, 0.0), (0.0125, 0.0), (0.0125, 0.200), (0.0, 0.200)], 14,
      T(VS, vf + 0.180, SCZ) @ R(90, "X"))                                                          # screw
lathe("Vise", "metal", [(0.0, 0.0), (0.020, 0.0), (0.024, 0.006), (0.024, 0.020), (0.0, 0.024)], 16,
      T(VS, vf - 0.076, SCZ) @ R(90, "X"))                                                          # wheel hub
rbox("Vise", "metal", (0.130, 0.050, 0.030), T(VS, vf + 0.165, TOP_Z - TOP_T - 0.019), bev=0.010, seg=3)  # rear nut block
torus("Vise", "metal", 0.058, 0.0095, 28, 10, T(VS, vf - 0.085, SCZ) @ R(90, "X"))                 # crank wheel
for k in range(3):
    a = math.radians(90 + 120 * k)
    lathe("Vise", "metal", [(0.0, 0.0), (0.0055, 0.0), (0.0055, 0.034), (0.0, 0.034)], 8,
          T(VS + 0.036 * math.cos(a), vf - 0.084, SCZ + 0.036 * math.sin(a)) @ R(90 - math.degrees(a), "Y")
          @ T(0, 0, -0.017))                                                                          # round spokes
lathe("Vise", "metal", [(0.0, 0.0), (0.011, 0.0), (0.012, 0.020), (0.010, 0.030), (0.0, 0.032)], 12,
      T(VS + 0.058, vf - 0.090, SCZ) @ R(90, "X"))                                                  # crank knob

# ---------------------------------------------------------------- hollow metal cup in the tray's right bay
cup_prof = [(0.0, 0.0), (0.056, 0.0), (0.059, 0.004), (0.062, 0.150), (0.068, 0.156), (0.068, 0.164), (0.063, 0.167),
            (0.058, 0.160), (0.055, 0.152), (0.052, 0.014), (0.0, 0.012)]
lathe("Cup", "metal", cup_prof, 32, T(TX1 - 0.110, (TY0 + TY1) / 2, tz0 + 0.0155) @ SC, close_ends=False)

# ---------------------------------------------------------------- draped linen over the front left edge
def cloth(x0, width, back_y, drop, seed):
    """W002 drape: lies on the top, settles over the rounded front edge, then hangs in three unequal main folds
    (a deep one left of centre, a shallow one, a medium one near the right edge) that open towards the hem. The
    width gathers into the folds, the hem rises a little where a fold pulls cloth up, and its length wanders by a
    few millimetres. Real geometry with 3 mm thickness, no painted folds."""
    nu, nv = 34, 52
    crng = random.Random(seed)
    # (centre across the width, depth sign and size, width of the fold)
    FOLDS = [(0.26, 1.00, 0.11), (0.52, -0.45, 0.09), (0.80, 0.70, 0.10)]
    hem_ph = crng.uniform(0, 2 * math.pi)
    L_top = abs((-D / 2) - back_y)
    R_e = 0.024
    L_arc = math.pi / 2 * R_e
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")

    def fold_shape(t, hang):
        f = 0.0
        for c, A, w in FOLDS:
            wd = w * (0.55 + 0.6 * hang)             # folds widen towards the hem
            f += A * math.exp(-((t - c) / wd) ** 2)
        return f

    grid = []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            t = i / nu
            # hem: a little shorter under the deep folds, plus a slow irregular wander
            drop_t = drop * (1.0 - 0.07 * max(0.0, fold_shape(t, 1.0)) + 0.025 * math.sin(t * 9.0 + hem_ph)
                             + 0.012 * math.sin(t * 23.0 + 2 * hem_ph))
            L_tot = L_top + L_arc + drop_t
            s_ = L_tot * j / nv
            hang = max(0.0, s_ - L_top - L_arc) / drop_t
            # width gathers into the folds as it hangs
            gx = 0.0
            for c, A, w in FOLDS:
                gx += -0.020 * hang ** 1.3 * abs(A) * math.tanh((t - c) / 0.08)
            xx = x0 + (t - 0.5) * width * (1.0 - 0.06 * hang) + gx
            depth = (0.003 + 0.034 * hang ** 0.9) * fold_shape(t, hang)
            if s_ <= L_top:
                # on the top: lies flat at the back, softly lifts into the folds near the edge
                k = (s_ / L_top) ** 3
                p = Vector((xx, back_y - s_, TOP_Z + 0.0055 + 0.006 * k * max(0.0, fold_shape(t, 0.0))))
                n = Vector((0, 0, 1))
                depth = 0.0
            elif s_ <= L_top + L_arc:
                a = (s_ - L_top) / R_e
                c0 = Vector((xx, -D / 2 + 0.004, TOP_Z - R_e))
                n = Vector((0, -math.sin(a), math.cos(a)))
                p = c0 + n * (R_e + 0.0055 + 0.004 * max(0.0, fold_shape(t, 0.0)))
                depth = 0.0
            else:
                h = s_ - L_top - L_arc
                kick = 0.010 * hang ** 2
                p = Vector((xx, -D / 2 - 0.0055 - kick, TOP_Z - R_e - h))
                n = Vector((0, -1, 0))
            p = p + n * depth
            row.append(bm.verts.new(p))
        grid.append(row)
    for j in range(nv):
        for i in range(nu):
            f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
            f.smooth = True
            for lp, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                lp[uvl].uv = (0.02 + 0.70 * ii / nu, 0.02 + 0.96 * jj / nv)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    up = sum((f.normal.z - f.normal.y for f in bm.faces), 0.0)
    if up < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bmesh.ops.solidify(bm, geom=bm.faces, thickness=-0.003)
    merge("Cloth", bm, "cloth", uvl)
    bm.free()


cloth(-0.40, 0.25, -0.20, 0.30, 81)

# parchment pad with a corner lifting, and a small hinge plate on it
bm_p = bmesh.new()
uvp = bm_p.loops.layers.uv.new("UVMap")
nu, nv = 10, 9
PW, PD = 0.25, 0.21
vs = []
for j in range(nv + 1):
    row = []
    for i in range(nu + 1):
        x, yv = (i / nu - 0.5) * PW, (j / nv - 0.5) * PD
        lift = 0.018 * max(0.0, (i / nu + j / nv - 1.35)) ** 2 * 4 + 0.002 * math.sin(i * 1.3 + j)
        row.append(bm_p.verts.new((x, yv, 0.0025 + lift)))
    vs.append(row)
for j in range(nv):
    for i in range(nu):
        f = bm_p.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
        f.smooth = True
        for lp, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
            lp[uvp].uv = (0.77 + 0.21 * ii / nu, 0.03 + 0.94 * jj / nv)
bmesh.ops.solidify(bm_p, geom=bm_p.faces, thickness=-0.0025)
bm_p.transform(T(0.21, -0.20, TOP_Z + 0.003) @ R(7, "Z"))   # W002: 9 cm right, clear of the larger hammer
merge("Cloth", bm_p, "cloth", uvp)
bm_p.free()
hp = T(0.24, -0.21, TOP_Z + 0.015) @ R(-22, "Z")
rbox("Tools", "metal", (0.075, 0.034, 0.006), hp, bev=0.002, seg=1)
lathe("Tools", "metal", [(0.0, 0.0), (0.006, 0.0), (0.006, 0.075), (0.0, 0.075)], 8, hp @ T(-0.0375, 0.020, 0.002) @ R(90, "Y"))

# ---------------------------------------------------------------- build objects, export
root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
objs = []
for pname in ("Top", "Frame", "Tray", "Tools", "Vise", "Cup", "Cloth"):
    bm, mats = PARTS[pname]
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    me = bpy.data.meshes.new(f"workbench_{pname.lower()}")
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(MAT[m])
    me.use_auto_smooth = True
    me.auto_smooth_angle = math.radians(40)
    ob = bpy.data.objects.new(f"{NAME}_{pname}", me)
    scene.collection.objects.link(ob)
    ob.parent = root
    objs.append(ob)

bpy.ops.object.select_all(action="DESELECT")
for o in [root] + objs:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "workbench_w002.glb"), export_format="GLB", use_selection=True,
                          export_apply=True, export_yup=True, export_cameras=False, export_lights=False,
                          export_animations=False, export_extras=False, export_materials="EXPORT",
                          export_texcoords=True, export_normals=True, export_tangents=True, export_colors=False,
                          export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "workbench_w002.blend"), compress=True)

tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
info = {"version": "W002", "seed": SEED, "parts": {o.name: {"tris": tri(o), "materials": [m.name for m in o.data.materials]}
                                                  for o in objs},
        "total_tris": sum(tri(o) for o in objs),
        "bounds_blender": {"min": [round(c, 4) for c in mn], "max": [round(c, 4) for c in mx],
                           "size": [round(c, 4) for c in (mx - mn)]},
        "contract_m": {"width_x": W, "depth": D, "height": 0.9}, "worktop_height": TOP_Z}
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, "workbench_w002_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
