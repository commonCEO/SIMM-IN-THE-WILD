"""ENV-004 workbench W005 builder (Fable). Texture pass only, answering Codex 0cd7b04 (W005 workbench paint).
Identical to build_workbench_w004.py (kept unchanged) in geometry, pivot, transforms, UVs, parts, material names, PBR
factors, the tangent normal bake and the W004 bleed fix (margin-0 bakes, coverage from the material-ID pass, an
8-texel dilation over uncovered texels only, nearest-ID styling). Only the painted albedo changes:
  - wood: a broad grain for the bake (soft bands about 7 cm apart that follow each board, one darker line per band,
    a slow tone drift, no pores) in a deeper amber. The normal map keeps W004's grain height, so it bakes the same.
    In the paint: top boards lightest, with a small tone step between planks and dark warm plank joints; legs a step
    darker; aprons, stretchers and the cleats under the top much darker and browner; the tray between; tool handles
    a darker red-brown with less grain. Deep warm occlusion in crevices, joins and under the tools (the same 0.12 m
    AO bake, a lower floor and a warm tint); lighter rolled edges, kept off the plank joints and out of crevices;
  - metal: a darker base, sides darker than tops, small worn highlights on the sharpest edges;
  - cloth: a warmer linen, a warm shadow at the bend over the front edge and in the concave folds;
  - one more emission bake carries position x, y and the part index (Object Index), so the paint knows which board
    a texel is on; its margin is dilated by nearest covered neighbour, so no part index is averaged;
  - texels outside the 8-texel margin, which W004 left black, take a push-pull fill from the painted texels, so
    coarse mip levels do not pull island rims towards black. Covered and margin texels are not changed by the fill.
No fixed directional light and no outlines: the paint's shading is local (the 0.12 m AO, pointiness, whether a
face points up or down). Writes workbench_w005_paint_ids.png (part, style and coverage per texel) for the checks.

  blender -b --factory-startup --python-exit-code 1 -P build_workbench_w005.py -- <out_dir> [seed]
  blender -t 1 -b <out_dir>/workbench_w005.blend --python-exit-code 1 -P export_glb.py -- <out_dir>/workbench_w005.glb

W004 header follows.

ENV-004 workbench W004 builder (Fable). Bake correction only, answering Codex 8fcdb3c ("W004, bake correction
only"). Identical to build_workbench_w003.py (kept unchanged) in geometry, UVs, materials, paint constants and PBR
values, except for the bake margin found on T002:
  - W003 baked with Cycles' 6 px EXTEND margin. With several objects baking into one image, each object's margin is
    drawn over texels it did not cover, including texels another object had already baked, so small islands near
    another part's island took that part's colour and, through the baked material ID, its paint style.
  - W004 bakes with margin 0, takes coverage from the material-ID pass (ID + 0.25, so uncovered texels stay 0), and
    adds an 8-texel margin afterwards by numpy dilation over texels no face covers. Everything else is unchanged.
  - Paint style is chosen by the nearest material ID rather than a +/-0.2 window, so margin texels whose dilated ID
    falls between two materials are painted instead of left black (covered texels carry exact IDs: same as W003).
  - The material-ID emission carries + 0.25 for coverage; it is subtracted again before the paint, so covered texels
    get the same ID as in W003.
W003 header follows.

ENV-004 workbench W003 builder (Fable). Painted-look method proof after the user's look-parity decisions of 8 Dec
(coordination/claude_look_parity.md): concept proportions (squatter, deeper, taller worktop, heavier legs, oversized
props) and a painted bake: one unique UV atlas for the whole bench, baked albedo with cavity darkening, worn-edge
highlights, lighter top and darker underside composed in, plus a baked tangent-space normal. Cast shadows stay
dynamic; nothing is projected from the reference. W001 and W002 are kept unchanged. W002 header follows.

ENV-004 workbench W002 builder (Fable). Bounded refinement of W001 (build_workbench_w001.py, kept unchanged), answering
Codex 4e02418: quieter honey wood, cup and hammer 25% larger, a rounded vise with a real screw and guide connection,
and cloth with two or three unequal hanging folds. Everything else is W001's. Original W001 header follows.

Hero camp workbench authored from the approved clearing reference and the
runtime footprint contract (width 1.4 m, depth 0.8 m, height 0.9 m; grounded pivot; front = Godot +Z = Blender -Y).
Answers Codex's dispatch at 13409e1. Deterministic: same seed gives the same mesh and textures.

  blender -b --factory-startup --python-exit-code 1 -P build_workbench_w004.py -- <out_dir> [seed]
  blender -t 1 -b <out_dir>/workbench_w004.blend --python-exit-code 1 -P export_glb.py -- <out_dir>/workbench_w004.glb

The second step re-exports the delivery GLB on one thread (see export_glb.py: multi-threaded tangents vary in the
last bit between runs). The builder's own GLB export is a working copy that step replaces.

Builds, in Blender Z-up metres, pivot at the centre of the footprint on the ground, front towards -Y:
  ENV004_Workbench_W003               identity root empty
    ENV004_Workbench_W003_Top          four worktop planks                         workbench_wood
    ENV004_Workbench_W003_Frame        shaped legs, aprons, stretchers, pegs       workbench_wood
    ENV004_Workbench_W003_Tray         divided tool tray                           workbench_wood
    ENV004_Workbench_W003_Tools        hammer, chisels, punch, wrench, nail, ore   workbench_wood + workbench_metal
    ENV004_Workbench_W003_Vise         face vise with screw and crank wheel        workbench_metal
    ENV004_Workbench_W003_Cup          hollow metal cup                            workbench_metal
    ENV004_Workbench_W003_Cloth        draped linen and a parchment pad            workbench_cloth
Every board is a subdivided box with rounded bevels, a little hand-made unevenness and UVs laid along its own grain
direction (end faces take end-grain tiles). Textures (albedo and tangent-space normal for wood and cloth, albedo for
metal) are generated here with numpy and embedded. No image or lighting is baked in.
"""
import bpy, bmesh, math, random, sys, os, json
import numpy as np
from mathutils import Vector, Matrix, noise
SC = Matrix.Scale(1.25, 4)   # W002: cup and hammer 25% larger about their anchors
PROP = 1.40                  # W003: concept-sized props

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
SEED = int(argv[1]) if len(argv) > 1 else 3
os.makedirs(OUT, exist_ok=True)
rng = random.Random(SEED)
NAME = "ENV004_Workbench_W005"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"

# ---------------------------------------------------------------- dimensions (metres)
# W003: concept proportions (user decision 8 Dec: props may leave the 1.4 x 0.8 runtime footprint)
W, D = 1.25, 0.90          # worktop width and depth
TOP_T = 0.130              # worktop thickness
TOP_Z = 0.740              # worktop surface height
LEG = 0.205                # leg section at the top (block legs)
TAPER = 0.95               # leg section at the foot, relative to the top
LEG_X, LEG_Y = 0.465, 0.300
APRON_H, APRON_T = 0.150, 0.070
BEV = 0.020                # board edge round (softer)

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
    light, mid, dark = hexrgb("D9A066"), hexrgb("C48A4E"), hexrgb("A8703C")   # W003: honey, now stored as written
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


def wood_paint():
    """W005 wood albedo for the bake (the normal keeps wood_maps' W004 height). wood_maps' layout: long grain for v in
    [0.25, 1], four end-grain tiles below. Broad grain: soft bands about 7 cm apart across each board (9 per v unit,
    and 1 v unit is 0.667 m across a board), warped and drifting along it, one darker line per band, a slow tone
    drift and long streaks; no pores. End grain: W004's tiles in this palette, with broader rings."""
    H = Wd = TEX
    v = (np.arange(H)[:, None] + 0.5) / H * np.ones((1, Wd))
    u = (np.arange(Wd)[None, :] + 0.5) / Wd * np.ones((H, 1))
    light, mid, dark = hexrgb("E8A158"), hexrgb("CC7E38"), hexrgb("9E5A24")
    warp = 0.040 * (vnoise((H, Wd), (5, 3), 111) - 0.5) + 0.010 * np.sin(u * 2 * math.pi + v * 7.0)
    band = (v * 9.0 + warp * 9.0 + 0.35 * vnoise((H, Wd), (12, 2), 112)) % 1.0
    soft = 0.5 - 0.5 * np.cos(2 * math.pi * band)
    line = np.clip(1.0 - np.abs(band - 0.82) / 0.07, 0, 1) ** 1.5
    streak = vnoise((H, Wd), (20, 2), 113) - 0.5
    tone = vnoise((H, Wd), (4, 2), 114)
    t = np.clip(0.08 + 0.30 * soft + 0.28 * line + 0.30 * tone + 0.10 * streak, 0, 1)
    lo = light + (mid - light) * np.clip(t / 0.5, 0, 1)[..., None]
    hi = mid + (dark - mid) * np.clip((t - 0.5) / 0.5, 0, 1)[..., None]
    lg = np.where((t < 0.5)[..., None], lo, hi)
    tile = np.clip((u * 4).astype(int), 0, 3)
    tu = (u * 4) % 1.0
    tv = (v * 4) % 1.0
    r = np.random.RandomState(21)
    px = r.uniform(0.25, 0.75, 4)[tile]
    py = r.uniform(-0.6, 0.2, 4)[tile]
    rad = np.sqrt((tu - px) ** 2 + (tv - py) ** 2)
    rr = (rad * 10.0 + 0.4 * vnoise((H, Wd), (16, 16), 22)) % 1.0
    te = np.clip(0.35 + 0.35 * (0.5 - 0.5 * np.cos(2 * math.pi * rr)), 0, 1)[..., None]
    eg = mid * (1 - te) + dark * te
    eg = np.where((tile == 3)[..., None], eg * np.array([0.62, 0.58, 0.60]), eg)
    return np.where((v >= 0.25)[..., None], lg, eg)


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
    base = hexrgb("9AA0A7")
    n = vnoise((H, Wd), (16, 16), 41) - 0.5
    sc = vnoise((H, Wd), (96, 4), 42) - 0.5
    alb = base * (1.0 + 0.04 * n + 0.025 * sc)[..., None]
    return alb


def to_image(name, arr, lin=True, non_color=False):
    h, w = arr.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=False)
    if non_color:
        img.colorspace_settings.name = "Non-Color"     # before the pixels, or Blender sRGB-encodes the values
    # W003 fix: byte images store the given floats as-is, so sRGB colours go in unconverted (W001/W002 linearised
    # them first, which stored darker, more saturated albedo than their stated palettes)
    data = arr
    rgba = np.concatenate([np.clip(data, 0, 1), np.ones((h, w, 1))], axis=2).astype(np.float32)
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.pack()
    return img


w_alb, w_h = wood_maps()
c_alb, c_h = cloth_maps()
img_wood = to_image("workbench_wood_albedo", wood_paint())   # W005: broad grain; the normal keeps w_h (W004)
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
SEAMS = []        # W005: y of the three plank joints, for the joint paint (draws no random numbers)
y = -D / 2
for i, w in enumerate(widths):
    dz = rng.uniform(-0.002, 0.002)
    L = W - rng.uniform(0.0, 0.012)
    board("Top", (L, w, TOP_T), T(rng.uniform(-0.004, 0.004), y + w / 2, TOP_Z - TOP_T / 2 + dz), 0,
          bev=0.026, seg=4, wear=0.0022, seed=10 + i)
    y += w + GAP
    if i < 3:
        SEAMS.append(y - GAP / 2)
# two cleats (battens) under the top, across the grain, joining the planks
for sx in (-0.25, 0.25):
    board("Top", (0.07, 2 * (LEG_Y + LEG / 2 - APRON_T - 0.012) - 0.01, 0.032), T(sx, 0.0, TOP_Z - TOP_T - 0.016), 1, bev=0.008, seg=2, seed=20)

# ---------------------------------------------------------------- frame
LEG_H = TOP_Z - TOP_T            # W002: legs reach the underside of the top (W001 stopped 32 mm short)
for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
    board("Frame", (LEG, LEG, LEG_H), T(sx * LEG_X, sy * LEG_Y, LEG_H / 2), 2, bev=0.022, seg=4,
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
SZ = 0.170
for sx in (-1, 1):
    board("Frame", (0.120, 2 * LEG_Y + 0.02, 0.120), T(sx * LEG_X, 0, SZ), 1, bev=0.018, seg=3, seed=60 + sx)
board("Frame", (2 * LEG_X + 0.02, 0.100, 0.105), T(0, 0, SZ + 0.010), 0, bev=0.016, seg=3, seed=63)
# pegs: dark end-grain dowels through the leg joints, proud by 4 mm, on the front and side faces
PEG_R = 0.019
for sx in (-1, 1):
    for sy in (-1, 1):
        x0, y0 = sx * LEG_X, sy * LEG_Y
        for z in (AZ + 0.032, AZ - 0.032, SZ):
            # front/back face (normal along Y) and outer side face (normal along X)
            lathe("Frame", "wood", [(0.0, 0.0), (PEG_R, 0.0), (PEG_R, 0.010), (PEG_R * 0.8, 0.0135), (0.0, 0.0140)], 8,
                  T(x0, y0 + sy * (LEG / 2 * (TAPER + (1 - TAPER) * z / LEG_H) - 0.006), z) @ R(-90 * sy, "X"),
                  uv_u=(0.76, 0.99), uv_v=(0.02, 0.23))
            lathe("Frame", "wood", [(0.0, 0.0), (PEG_R, 0.0), (PEG_R, 0.010), (PEG_R * 0.8, 0.0135), (0.0, 0.0140)], 8,
                  T(x0 + sx * (LEG / 2 * (TAPER + (1 - TAPER) * z / LEG_H) - 0.006), y0, z) @ R(90 * sx, "Y"),
                  uv_u=(0.76, 0.99), uv_v=(0.02, 0.23))

# ---------------------------------------------------------------- divided tool tray, back right (W003: taller box, the
# cup in its back right bay, big tool handles standing up in the left bay, as in the concept)
TX0, TX1, TY0, TY1 = 0.14, 0.58, 0.07, 0.42
TH, TT = 0.180, 0.026
tz0 = TOP_Z
board("Tray", (TX1 - TX0, TY1 - TY0, 0.018), T((TX0 + TX1) / 2, (TY0 + TY1) / 2, tz0 + 0.009), 0, bev=0.006, seg=2, seed=70)
for sy in (TY0 + TT / 2, TY1 - TT / 2):
    board("Tray", (TX1 - TX0, TT, TH), T((TX0 + TX1) / 2, sy, tz0 + TH / 2), 0, bev=0.009, seg=3, seed=71)
for sx in (TX0 + TT / 2, TX1 - TT / 2):
    board("Tray", (TT, TY1 - TY0 - 2 * TT, TH - 0.012), T(sx, (TY0 + TY1) / 2, tz0 + (TH - 0.012) / 2), 1, bev=0.009,
          seg=3, seed=72)
DIVX = TX0 + 0.175
board("Tray", (TT * 0.8, TY1 - TY0 - 2 * TT, TH * 0.75), T(DIVX, (TY0 + TY1) / 2, tz0 + TH * 0.375), 1, bev=0.006,
      seg=2, seed=73)

# ---------------------------------------------------------------- tools
def handle(pname, length, r0, r1, mtx, seg=12):
    prof = [(0.0, 0.0), (r0 * 0.85, 0.0), (r0, 0.008)]
    for k in range(1, 6):
        t = k / 6
        prof.append((r0 + (r1 - r0) * t + 0.002 * math.sin(math.pi * t), length * t))
    prof += [(r1, length - 0.006), (r1 * 0.75, length), (0.0, length)]
    lathe(pname, "wood", prof, seg, mtx, uv_u=(0.0, 0.06), uv_v=(0.30, 0.95))


# hammer, lying on the top, front left of centre, concept size (PROP x W001's hammer)
HZ = 0.050 * PROP - 0.010 * PROP + 0.0025     # head rests 2.5 mm above the nominal top
hm = T(-0.30, -0.07, TOP_Z + HZ) @ R(-30, "Z") @ Matrix.Scale(PROP, 4)
handle("Tools", 0.30, 0.0215, 0.0245, hm @ T(-0.14, 0, 0) @ R(90, "Y"), seg=16)
rbox("Tools", "metal", (0.072, 0.170, 0.072), hm @ T(0.185, 0.0, 0.010), bev=0.016, seg=4)
lathe("Tools", "metal", [(0.0, 0.0), (0.033, 0.0), (0.036, 0.010), (0.035, 0.018), (0.0, 0.020)], 20,
      hm @ T(0.185, -0.082, 0.010) @ R(90, "X"))
rbox("Tools", "metal", (0.078, 0.020, 0.050), hm @ T(0.185, 0.093, 0.004), bev=0.008, seg=3)
# big chisel and mallet handles standing in the tray's left bay, leaning a little
for k, (dx, dy, lean, rot, ln, r) in enumerate(((0.050, 0.090, 8, 10, 0.20, 0.030), (0.110, 0.150, 5, -15, 0.23, 0.033),
                                               (0.070, 0.230, 10, 4, 0.18, 0.028))):
    base = T(TX0 + TT + dx - 0.02, TY0 + dy, tz0 + 0.020) @ R(rot, "Z") @ R(-lean, "X")
    lathe("Tools", "metal", [(0.0, 0.0), (0.010, 0.0), (0.014, 0.030), (0.016, 0.034), (0.0, 0.036)], 12, base)
    handle("Tools", ln, r * 0.85, r, base @ T(0, 0, 0.034))
# wrench hanging from a nail on the front apron, concept size
apron_face = -(LEG_Y + LEG / 2 - 0.012)
nz = AZ + 0.02
lathe("Tools", "metal", [(0.0, 0.0), (0.005, 0.0), (0.005, 0.034), (0.010, 0.034), (0.010, 0.039), (0.0, 0.039)], 10,
      T(-0.06, apron_face + 0.004, nz) @ R(90, "X"))
WS = 1.5
wr = T(-0.06, apron_face - 0.020 * WS, nz - 0.0175 * WS) @ R(8, "Y") @ Matrix.Scale(WS, 4)
torus("Tools", "metal", 0.022, 0.0085, 20, 10, wr @ R(90, "X"))
rbox("Tools", "metal", (0.030, 0.013, 0.200), wr @ T(0, 0, -0.122), bev=0.005, seg=3)
rbox("Tools", "metal", (0.072, 0.015, 0.036), wr @ T(0, 0, -0.236), bev=0.007, seg=3)
for sx in (-1, 1):
    rbox("Tools", "metal", (0.020, 0.015, 0.046), wr @ T(sx * 0.026, 0, -0.272), bev=0.006, seg=3)


def ore(x, y, z, sc, seed):
    bm_o = bmesh.new()
    bmesh.ops.create_icosphere(bm_o, subdivisions=3, radius=0.038 * sc)
    off = Vector((seed * 1.3, seed * 0.7, seed * 2.1))
    for v in bm_o.verts:
        q = v.co / sc
        v.co = Vector((v.co.x * 1.2, v.co.y, v.co.z * 0.72)) * (1 + 0.20 * noise.noise(q * 34 + off))
    uvo = bm_o.loops.layers.uv.new("UVMap")
    for f in bm_o.faces:
        f.smooth = True
        for lp in f.loops:
            lp[uvo].uv = (0.5 + lp.vert.co.x * 4, 0.5 + lp.vert.co.y * 4)
    mnz = min(v.co.z for v in bm_o.verts)
    bm_o.transform(T(x, y, z - mnz + 0.002))
    merge("Tools", bm_o, "metal", uvo)
    bm_o.free()


ore(-0.52, -0.12, TOP_Z, 1.6, 1)                         # ore lump, far left of the top
# round ingot standing in front of the cup, on the top in front of the tray
lathe("Tools", "metal", [(0.0, 0.0), (0.024, 0.0), (0.030, 0.012), (0.026, 0.030), (0.0, 0.034)], 18,
      T(TX1 - 0.09, TY0 - 0.060, tz0 + 0.003) @ Matrix.Scale(1.5, 4))

# ---------------------------------------------------------------- vise, front right (W003: concept size, a rounded casting on
# the front right corner, crank wheel on its face; screw and guide bars bored into the front right leg)
VX = W / 2 - 0.155
vf = -D / 2
VS = VX
JH = 0.25
JZ = TOP_Z + 0.015 - JH / 2
SCZ = TOP_Z - 0.180                   # below the worktop: bars enter the front right leg
rbox("Vise", "metal", (0.270, 0.080, JH), T(VX, vf - 0.042, JZ), bev=0.034, seg=5)                    # jaw casting
rbox("Vise", "metal", (0.276, 0.034, 0.042), T(VX, vf - 0.022, TOP_Z + 0.006), bev=0.015, seg=4)      # rounded lip
lathe("Vise", "metal", [(0.0, 0.0), (0.050, 0.0), (0.055, 0.008), (0.052, 0.020), (0.038, 0.028), (0.0, 0.028)], 24,
      T(VS, vf - 0.080, SCZ) @ R(90, "X"))                                                          # boss
for sx in (-0.085, 0.085):
    lathe("Vise", "metal", [(0.0, 0.0), (0.011, 0.0), (0.011, 0.11), (0.0, 0.11)], 12,
          T(VS + sx, vf + 0.070, SCZ) @ R(90, "X"))                                                 # guide bars into the leg
    lathe("Vise", "metal", [(0.0, 0.0), (0.020, 0.0), (0.021, 0.010), (0.015, 0.015), (0.0, 0.015)], 14,
          T(VS + sx, vf - 0.080, SCZ) @ R(90, "X"))                                                 # bar end nuts
lathe("Vise", "metal", [(0.0, 0.0), (0.026, 0.0), (0.031, 0.008), (0.031, 0.026), (0.0, 0.031)], 18,
      T(VS, vf - 0.104, SCZ) @ R(90, "X"))                                                          # wheel hub
torus("Vise", "metal", 0.075, 0.013, 32, 12, T(VS, vf - 0.118, SCZ) @ R(90, "X"))                  # crank wheel
for k in range(3):
    a = math.radians(90 + 120 * k)
    lathe("Vise", "metal", [(0.0, 0.0), (0.0075, 0.0), (0.0075, 0.046), (0.0, 0.046)], 10,
          T(VS + 0.050 * math.cos(a), vf - 0.117, SCZ + 0.050 * math.sin(a)) @ R(90 - math.degrees(a), "Y")
          @ T(0, 0, -0.023))                                                                        # round spokes
lathe("Vise", "metal", [(0.0, 0.0), (0.014, 0.0), (0.016, 0.026), (0.013, 0.040), (0.0, 0.042)], 14,
      T(VS + 0.075, vf - 0.124, SCZ) @ R(90, "X"))                                                  # crank knob

# ---------------------------------------------------------------- hollow metal cup in the tray's right bay
cup_prof = [(0.0, 0.0), (0.056, 0.0), (0.059, 0.004), (0.062, 0.150), (0.068, 0.156), (0.068, 0.164), (0.063, 0.167),
            (0.058, 0.160), (0.055, 0.152), (0.052, 0.014), (0.0, 0.012)]
CUPS = 1.55                  # W003: concept cup, close to a small bucket
lathe("Cup", "metal", cup_prof, 40, T((DIVX + TX1 - TT) / 2 + 0.004, TY1 - TT - 0.112, tz0 + 0.0195) @ Matrix.Scale(CUPS, 4),
      close_ends=False)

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
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)   # W003 fix: solidify left the shell inside-out (W001/W002 too)
    merge("Cloth", bm, "cloth", uvl)
    bm.free()


cloth(-0.36, 0.28, -0.22, 0.40, 81)

# parchment pad with a corner lifting, and a small hinge plate on it
bm_p = bmesh.new()
uvp = bm_p.loops.layers.uv.new("UVMap")
nu, nv = 10, 9
PW, PD = 0.36, 0.29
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
bmesh.ops.recalc_face_normals(bm_p, faces=bm_p.faces)
bm_p.transform(T(0.27, -0.19, TOP_Z + 0.003) @ R(8, "Z"))   # W003: concept-size pad, front centre right
merge("Cloth", bm_p, "cloth", uvp)
bm_p.free()
ore(0.31, -0.20, TOP_Z + 0.0055, 1.15, 2)                # ore pieces lying on the pad, as in the concept
ore(0.20, -0.13, TOP_Z + 0.0055, 0.8, 3)

# ---------------------------------------------------------------- build objects, export
root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
objs = []
for pname in ("Top", "Frame", "Tray", "Tools", "Vise", "Cup", "Cloth"):
    bm, mats = PARTS[pname]
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    for v in bm.verts:              # grounded pivot: leg-foot surface noise must not dip below the floor plane
        if v.co.z < 0.0:
            v.co.z = 0.0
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
    ob.pass_index = len(objs) + 1       # W005: part index 1..7 for the position and part bake
    objs.append(ob)


# ---------------------------------------------------------------- W003 painted bake
# One unique UV atlas ("Paint") across all seven parts. The tiling board UVs ("UVMap") stay the render UV during the
# bakes so the grain textures sample as before; then they are removed and every material reads the painted atlas.
PAINT, NPAINT = 2048, 1024
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.seed = 0
scene.render.threads_mode = "FIXED"
scene.render.threads = 8
wbake = bpy.data.worlds.new("bake_world")
wbake.use_nodes = True
wbake.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
scene.world = wbake
wbake.light_settings.distance = 0.12                     # AO reach: crevices, joints and contact, not whole faces

for o in objs:
    uvp = o.data.uv_layers.new(name="Paint")
    o.data.uv_layers["UVMap"].active_render = True
    o.data.uv_layers.active = uvp
bpy.ops.object.select_all(action="DESELECT")
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.0, area_weight=0.0, correct_aspect=True,
                         scale_to_bounds=False)
bpy.ops.uv.pack_islands(rotate=True, margin=0.004)
bpy.ops.object.mode_set(mode="OBJECT")


def new_img(name, size, float_buf=True, non_color=True):
    im = bpy.data.images.new(name, size, size, alpha=False, float_buffer=float_buf)
    if non_color:
        im.colorspace_settings.name = "Non-Color"
    return im


def set_target(img):
    for m in MAT.values():
        nt = m.node_tree
        n = nt.nodes.get("bake_target") or nt.nodes.new("ShaderNodeTexImage")
        n.name = "bake_target"
        n.image = img
        nt.nodes.active = n


def bake(kind, img, **kw):
    set_target(img)
    scene.cycles.samples = kw.pop("samples", 1)
    bpy.ops.object.bake(type=kind, margin=0, use_clear=True, **kw)            # W004: margin 0 (was 6 px EXTEND)
    return np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)[..., :3]


def dilate(a, cov, steps):
    """Grow covered texels into uncovered ones, one ring per step (mean of covered 4-neighbours)."""
    a = a.copy()
    cov = cov.copy()
    flat = a.ndim == 2
    if flat:
        a = a[..., None]
    for _ in range(steps):
        acc = np.zeros_like(a)
        w = np.zeros(cov.shape, dtype=np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            acc += np.roll(a * cov[..., None], (dy, dx), (0, 1))
            w += np.roll(cov, (dy, dx), (0, 1))
        new = (~cov) & (w > 0)
        a[new] = acc[new] / w[new][:, None]
        cov = cov | new
    return a[..., 0] if flat else a


for m in MAT.values():                                   # bake true base colour (Cycles scales by 1 - metallic)
    [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0].inputs["Metallic"].default_value = 0.0
img_c = new_img("bake_color", PAINT, non_color=False)
alb_lin = bake("DIFFUSE", img_c, pass_filter={"COLOR"}, samples=4)
ao = bake("AO", new_img("bake_ao", PAINT), samples=160)[..., 0]
nobj = bake("NORMAL", new_img("bake_nobj", PAINT), normal_space="OBJECT", samples=1) * 2.0 - 1.0
img_n = new_img("workbench_w005_normal", NPAINT, float_buf=False)
nt_tan = bake("NORMAL", img_n, normal_space="TANGENT", samples=4)

# edge mask (Cycles pointiness), height and material id, baked through a temporary emission
MID = {"wood": 0.0, "metal": 0.5, "cloth": 1.0}
saved = {}
for key, m in MAT.items():
    nt = m.node_tree
    out = nt.nodes["Material Output"]
    saved[key] = [l.from_socket for l in out.inputs["Surface"].links]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(geo.outputs["Pointiness"], comb.inputs[0])
    nt.links.new(sep.outputs["Z"], comb.inputs[1])
    comb.inputs[2].default_value = MID[key] + 0.25      # W004: + 0.25, texels no face covers stay 0 (coverage)
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(comb.outputs[0], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
eh = bake("EMIT", new_img("bake_edge", PAINT), samples=4)
for key, m in MAT.items():
    nt = m.node_tree
    nt.links.new(saved[key][0], nt.nodes["Material Output"].inputs["Surface"])
# W005: position x + 2, y + 2 and 0.1 x the part index (Object Index), through a second temporary emission
for key, m in MAT.items():
    nt = m.node_tree
    out = nt.nodes["Material Output"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    for i, src in enumerate((sep.outputs["X"], sep.outputs["Y"], oi.outputs["Object Index"])):
        mth = nt.nodes.new("ShaderNodeMath")
        mth.operation = "MULTIPLY_ADD"
        nt.links.new(src, mth.inputs[0])
        mth.inputs[1].default_value = 0.1 if i == 2 else 1.0
        mth.inputs[2].default_value = 0.0 if i == 2 else 2.0
        nt.links.new(mth.outputs[0], comb.inputs[i])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(comb.outputs[0], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
pp = bake("EMIT", new_img("bake_pos", PAINT), samples=1)
for key, m in MAT.items():
    nt = m.node_tree
    nt.links.new(saved[key][0], nt.nodes["Material Output"].inputs["Surface"])

# compose the painted albedo (linear), per material
def soften(a, n=2):
    """Small box blur (repeated 3x3) so baked AO and the edge mask read as painted strokes, not grain."""
    for _ in range(n):
        p = np.pad(a, 1, mode="edge")
        a = sum(p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9.0
    return a


# W004: coverage from the material-ID pass, then an 8-texel margin over uncovered texels only
COV = eh[..., 2] > 0.1
DIL = 8
alb_lin, ao, nobj, eh = (dilate(x, COV, DIL) for x in (alb_lin, ao, nobj, eh))


def dilate_nearest(a, cov, steps):
    """W005: like dilate(), but a new texel copies its first covered 4-neighbour (fixed order), so ids never average."""
    a = a.copy()
    cov = cov.copy()
    for _ in range(steps):
        got = np.zeros(cov.shape, bool)
        new_a = a.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb_cov = np.roll(cov, (dy, dx), (0, 1))
            take = (~cov) & (~got) & nb_cov
            new_a[take] = np.roll(a, (dy, dx), (0, 1))[take]
            got |= take
        a = new_a
        cov = cov | got
    return a, cov


pp, COVD = dilate_nearest(pp, COV, DIL)
# the normal bake clears to a flat normal, not black, so its coverage comes from COV (both bakes use the same UVs)
cov_n = COV.reshape(NPAINT, PAINT // NPAINT, NPAINT, PAINT // NPAINT).any(axis=(1, 3))
nt_tan = dilate(nt_tan, cov_n, DIL)
img_n.pixels.foreach_set(np.concatenate([nt_tan, np.ones(nt_tan.shape[:2] + (1,))], axis=2).astype(np.float32).ravel())
img_n.update()
print("BAKE_COVERAGE", round(float(COV.mean()), 4), round(float(cov_n.mean()), 4))
point, zpos, mid = soften(eh[..., 0], 2), eh[..., 1], eh[..., 2] - 0.25
ao = soften(ao, 2)
edge = np.clip((point - 0.515) / 0.05, 0, 1)
edge = edge * edge * (3 - 2 * edge)
up = np.clip(nobj[..., 2], 0, 1)
down = np.clip(-nobj[..., 2], 0, 1)
zf = np.clip(zpos / TOP_Z, 0, 1)
cav = np.clip(ao, 0, 1)
KEYS = np.array([0.0, 0.5, 1.0])
near = KEYS[np.abs(mid[..., None] - KEYS).argmin(axis=-1)]   # W004: nearest style, so dilated margin texels between
wood, metal, cloth_ = near == 0.0, near == 0.5, near == 1.0  # two materials still get paint (covered texels: exact)
px, py, pidx = pp[..., 0] - 2.0, pp[..., 1] - 2.0, np.rint(pp[..., 2] * 10).astype(int)   # 1 Top .. 7 Cloth

# ---------------------------------------------------------------- W005 paint
# wood groups: which board a texel is on, from the part index and position (legs: inside a leg's column)
on_leg = (np.abs(np.abs(px) - LEG_X) < LEG / 2 + 0.015) & (np.abs(np.abs(py) - LEG_Y) < LEG / 2 + 0.015)
UNDER = TOP_Z - TOP_T - 0.004
GROUPS = {"top": wood & (pidx == 1) & (zpos > UNDER), "cleat": wood & (pidx == 1) & (zpos <= UNDER),
          "leg": wood & (pidx == 2) & on_leg, "rail": wood & (pidx == 2) & ~on_leg,
          "tray": wood & (pidx == 3), "handle": wood & (pidx == 4)}
# per group: gain on the baked albedo (linear RGB), and the share of the grain kept (the rest is the group's median)
WOOD = {"top": ((1.00, 1.00, 1.00), 1.00), "leg": ((0.80, 0.74, 0.68), 0.90), "tray": ((0.90, 0.85, 0.80), 0.80),
        "rail": ((0.42, 0.34, 0.27), 0.70), "cleat": ((0.40, 0.32, 0.26), 0.70), "handle": ((0.62, 0.48, 0.38), 0.35)}
base = alb_lin * np.array([0.80, 0.74, 0.68])                # wood texels in no group (margin only): the legs' gain
info_groups = {}
for g, sel in GROUPS.items():
    gain, keep = WOOD[g]
    med = np.median(alb_lin[sel & COV], axis=0) if (sel & COV).any() else np.zeros(3)
    base[sel] = (np.array(gain) * (med + keep * (alb_lin - med)))[sel]
    info_groups[g] = int((sel & COV).sum())
# top boards: a small tone step between the four planks, and dark warm joints (kept to the upper bevels)
plank = np.searchsorted(np.array(sorted(SEAMS)), py)
PLANK = np.array([1.00, 0.91, 1.05, 0.95])
top = GROUPS["top"]
base[top] = (base * PLANK[np.clip(plank, 0, 3)][..., None])[top]
dj = np.min(np.abs(py[..., None] - np.array(SEAMS)[None, None, :]), axis=-1)
joint = np.clip((0.016 - dj) / 0.010, 0, 1)
joint = joint * joint * (3 - 2 * joint) * top * (zpos > TOP_Z - 0.040)
# metal: a darker base; cloth: a warmer linen and parchment
base[metal] = (alb_lin * 0.62)[metal]
base[cloth_] = (alb_lin * np.array([1.00, 0.95, 0.84]))[cloth_]

STY = {  # cavity tint (linear), cavity floor, AO exponent, edge strength, top lift, underside drop
    0.0: (np.array([0.80, 0.50, 0.32]), 0.16, 1.6, 0.55, 0.10, 0.30),
    0.5: (np.array([0.70, 0.76, 0.88]), 0.30, 1.4, 0.70, 0.00, 0.00),
    1.0: (np.array([0.88, 0.62, 0.44]), 0.42, 1.4, 0.15, 0.06, 0.12)}
paint = np.zeros_like(alb_lin)
for k, (ct, floor, aoe, es, lift, drop_) in STY.items():
    sel = near == k
    s = floor + (1 - floor) * cav ** aoe
    col = base * (ct + (1 - ct) * s[..., None]) * s[..., None]
    if k == 0.5:
        # metal: sides darker than tops, undersides darker still; small worn highlights on the sharpest edges only
        col = col * (0.62 + 0.70 * up ** 1.2 - 0.25 * down)[..., None]
        ew = edge ** 1.5 * cav ** 2
        hl = np.array([0.62, 0.64, 0.66])
    else:
        col = col * (1 + lift * up - drop_ * down)[..., None]
        ew = edge * cav ** 2 * (1 - joint)               # rolled edges: not on plank joints, not in crevices
        hl = np.clip(base * (1.55 if k == 0.0 else 1.10) + 0.02, 0, 1)
    col = col * (0.80 + 0.20 * zf[..., None])            # lower parts darken a little towards the ground
    col = col * (1 - es * ew[..., None]) + hl * es * ew[..., None]
    paint[sel] = col[sel]
# plank joints: deep warm
paint = paint * (1 - joint[..., None] * (1 - np.array([0.34, 0.20, 0.12])))
# cloth: a warm shadow at the bend over the front edge (lower arc and the top of the hang) and in concave folds
BEND_Z = TOP_Z - 0.024                                   # the drape's edge radius R_e is 0.024
linen = cloth_ & (px < 0.0)
bend = np.clip(1 - np.abs(zpos - (BEND_Z - 0.020)) / 0.045, 0, 1) * linen * (zpos < TOP_Z - 0.004)
crease = np.clip((0.505 - point) / 0.02, 0, 1) * cloth_
warm = np.array([0.80, 0.56, 0.38])
paint = paint * (1 - (0.30 * bend + 0.30 * crease)[..., None] * (1 - warm))
paint = np.clip(paint, 0, 1)
paint = np.where(paint <= 0.0031308, paint * 12.92, 1.055 * np.power(paint, 1 / 2.4) - 0.055)   # to sRGB for the byte image


def pushpull(a, valid):
    """Fill texels outside valid from a pyramid of valid-only means (pull), coarsest first (push)."""
    levels = [(a * valid[..., None], valid.astype(np.float64))]
    while levels[-1][1].shape[0] > 1:
        c, w = levels[-1]
        h = c.shape[0] // 2
        levels.append((c.reshape(h, 2, h, 2, 3).sum(axis=(1, 3)), w.reshape(h, 2, h, 2).sum(axis=(1, 3))))
    fill = levels[-1][0] / np.maximum(levels[-1][1], 1e-12)[..., None]
    for c, w in reversed(levels[:-1]):
        upf = np.repeat(np.repeat(fill, 2, 0), 2, 1)
        fill = np.where((w > 0)[..., None], c / np.maximum(w, 1e-12)[..., None], upf)
    return fill


# W005: texels outside the 8-texel margin take a push-pull fill (W004 left them black); COVD texels are kept
paint = np.where(COVD[..., None], paint, pushpull(paint, COVD))
grp_srgb = {g: [int(round(c * 255)) for c in np.median(paint[sel & COV], axis=0)] for g, sel in GROUPS.items() if (sel & COV).any()}
for nm, sel in (("metal", metal), ("cloth", cloth_), ("joint", joint > 0.5)):
    grp_srgb[nm] = [int(round(c * 255)) for c in np.median(paint[sel & COV], axis=0)]
print("PAINT_GROUPS", json.dumps({"texels": info_groups, "median_srgb": grp_srgb}))
# the paint's ids per texel, for the bleed check: R part index x 32, G style (0 wood, 1 metal, 2 cloth) x 100 + 20,
# B 255 where a face covers the texel. Texels outside the margin are 0.
ids = np.zeros(paint.shape, np.float32)
ids[..., 0] = np.clip(pidx, 0, 7) * 32 / 255.0
ids[..., 1] = (np.rint(near * 2) * 100 + 20) / 255.0
ids[..., 2] = COV
ids[~COVD] = 0
img_ids = bpy.data.images.new("workbench_w005_paint_ids", PAINT, PAINT, alpha=False)
img_ids.colorspace_settings.name = "Non-Color"
img_ids.pixels.foreach_set(np.concatenate([ids, np.ones(ids.shape[:2] + (1,), np.float32)], axis=2).ravel())
img_ids.filepath_raw = os.path.join(OUT, "workbench_w005_paint_ids.png")
img_ids.file_format = "PNG"
img_ids.save()
img_p = bpy.data.images.new("workbench_w005_albedo", PAINT, PAINT, alpha=False)
img_p.pixels.foreach_set(np.concatenate([paint, np.ones(paint.shape[:2] + (1,))], axis=2).astype(np.float32).ravel())
img_p.update()
img_p.pack()
img_n.pack()

# rebuild the three materials on the painted atlas; drop the tiling UVs and the bake images
PBR = {"wood": (0.80, 0.20, 0.0), "metal": (0.55, 0.35, 0.35), "cloth": (0.95, 0.12, 0.0)}
for key, m in MAT.items():
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type not in ("OUTPUT_MATERIAL",):
            nt.nodes.remove(n)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img_p
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    tn = nt.nodes.new("ShaderNodeTexImage")
    tn.image = img_n
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value, b.inputs["Specular"].default_value, b.inputs["Metallic"].default_value = PBR[key]
for o in objs:
    o.data.uv_layers.remove(o.data.uv_layers["UVMap"])
    o.data.uv_layers["Paint"].active_render = True
for im in list(bpy.data.images):
    if im not in (img_p, img_n):
        bpy.data.images.remove(im)
scene.world = None

bpy.ops.object.select_all(action="DESELECT")
for o in [root] + objs:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "workbench_w005.glb"), export_format="GLB", use_selection=True,
                          export_apply=True, export_yup=True, export_cameras=False, export_lights=False,
                          export_animations=False, export_extras=False, export_materials="EXPORT",
                          export_texcoords=True, export_normals=True, export_tangents=True, export_colors=False,
                          export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "workbench_w005.blend"), compress=True)

tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
info = {"version": "W005", "seed": SEED, "plank_joints_y": [round(s_, 4) for s_ in SEAMS],
        "paint_group_texels": info_groups, "paint_group_median_srgb": grp_srgb, "parts": {o.name: {"tris": tri(o), "materials": [m.name for m in o.data.materials]}
                                                  for o in objs},
        "total_tris": sum(tri(o) for o in objs),
        "bounds_blender": {"min": [round(c, 4) for c in mn], "max": [round(c, 4) for c in mx],
                           "size": [round(c, 4) for c in (mx - mn)]},
        "contract_m": {"width_x": W, "depth": D, "height": 0.9}, "worktop_height": TOP_Z}
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, "workbench_w005_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
