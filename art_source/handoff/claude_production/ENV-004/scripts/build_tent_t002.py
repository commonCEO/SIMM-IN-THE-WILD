"""ENV-004 tent T002 builder (Fable). Answers Codex 9fc61b5 ("ENV-004 / tent T002, bounded native-feedback refinement").

T002 is T001 (build_tent_t001.py, unchanged and kept) with three bounded changes from Codex's native review:
  1. canvas texture: the checker weave term is gone from the canvas height and albedo; what is left is a quiet,
     non-repeating cloth grain and slub with 80 % less normal tilt and albedo detail (see CANVAS_* below), so broad
     cloth value and the folds read first. Twine and ground-sheet textures are unchanged.
  2. canvas painted shading: cavity floor raised and its tint moved from grey-brown to muted tan, the height gradient
     halved, so fold valleys on the exposed side panel read as warm shaded cloth. The large interior AO (entrance
     darkness) is unchanged. No new bake passes; the same painted method as T001 and W003.
  Also fixed (found while checking T002): a few small canvas islands baked wood or leaf paint, visible as brown and
  green flecks on the side panel. The UVs do not overlap; the 6 px bake margin of one object painted over another
  object's nearby islands. Bakes now use margin 0 and a numpy dilation afterwards (bake(), dilate()); the build also
  stops on any cross-part UV overlap (uv_overlap_px). T001 and W003 were built the same way and keep the issue.
  3. silhouette: A-frame crossing 1.42 -> 1.28 m (ridge 1.585 -> 1.428 m, about 10 % lower), pole feet 0.95 -> 1.02 m
     and canvas hem 0.88 -> 0.95 m either side (wider entrance base). Poles, ridge, rail, stakes, rolled flap, door
     flap and ground sheet follow the new frame; vine density unchanged.
Same REVIEW status as T001: no runtime collider is derived or implied; exact bounds are in the build info.

  blender -b --factory-startup --python-exit-code 1 -P build_tent_t002.py -- <out_dir> [seed]
  blender -t 1 -b <out_dir>/tent_t002.blend --python-exit-code 1 -P export_glb.py -- <out_dir>/tent_t002.glb

The second step re-exports the delivery GLB on one thread (see export_glb.py: multi-threaded tangents vary in the
last bit between runs). The builder's own GLB export is a working copy that step replaces.

Blender Z-up metres, pivot at the centre of the footprint on the ground, front (entrance) towards -Y = Godot +Z:
  ENV004_Tent_T002            identity root empty
    ENV004_Tent_T002_Canvas   side canvas over the ridge, back wall, closed left door flap, rolled right flap with
                              ties, ground sheet                                              tent_canvas
    ENV004_Tent_T002_Poles    two crossed branch A-frames, ridge pole, ground rail, stakes,
                              rope lashings                                                   tent_wood + tent_canvas
    ENV004_Tent_T002_Vine     one vine up the front right pole, sparse rounded leaves, a small
                              flower at its foot                                              tent_leaf
Deterministic: same seed gives the same GLB.
"""
import bpy, bmesh, math, random, sys, os, json
import numpy as np
from mathutils import Vector, Matrix, noise

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
SEED = int(argv[1]) if len(argv) > 1 else 5
os.makedirs(OUT, exist_ok=True)
rng = random.Random(SEED)
NAME = "ENV004_Tent_T002"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"

# ---------------------------------------------------------------- dimensions (metres)
FOOT_X = 1.02        # (T001 0.95) A-frame pole feet, either side of the centre line
CROSS_Z = 1.28       # (T001 1.42) where the two poles of an A-frame cross
TIP_EXT = 0.32       # pole length past the crossing (the stubs that make the peak)
FRAME_Y = 0.94       # front and back A-frames at -FRAME_Y and +FRAME_Y
POLE_R = 0.047       # pole radius at the foot
RIDGE_R = 0.050
POLE_RX = 0.042      # pole radius at the crossing
HALF = math.atan(FOOT_X / CROSS_Z)    # A-frame half angle from vertical
RIDGE_Z = CROSS_Z + (RIDGE_R + POLE_RX) / math.sin(HALF)   # ridge rests in the V above the crossing
RIDGE_Y = 1.10       # ridge pole ends (overall depth 2.2 m)
YC = 0.80            # canvas runs from -YC to +YC
HEM_X = 0.95         # (T001 0.88) canvas hem, either side
CANVAS_OFF = 0.014   # canvas clearance over the ridge pole
DX = FOOT_X - 0.95   # how far T002's feet, rail and stakes move out from T001's
# canvas texture: T001 height 0.22 * checker weave + 0.25 * slub, albedo +-0.025 weave, +-0.03 slub, +-0.04 broad
CANVAS_GRAIN_H, CANVAS_SLUB_H = 0.14, 0.10      # source normal tilt: rms 4.2 deg in T001, 0.85 deg here (80 % lower)
CANVAS_GRAIN_A, CANVAS_SLUB_A, CANVAS_BROAD_A = 0.006, 0.008, 0.04

# ---------------------------------------------------------------- textures (numpy)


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


def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def uvgrid(H, W):
    v = (np.arange(H)[:, None] + 0.5) / H * np.ones((1, W))
    u = (np.arange(W)[None, :] + 0.5) / W * np.ones((H, 1))
    return u, v


# Canvas atlas: u < 0.75 cream canvas; 0.75..0.875 twine; >= 0.875 ground sheet. T002: no checker weave. T001's weave
# repeated every 1.5 cm along the depth, about two pixels of the delivered 7.2 mm/px normal map, which aliased into
# stipple; T002 has a non-repeating grain of about 2.5 cm cells and long slub streaks, both at low contrast.
def canvas_maps():
    H = W = 1024
    u, v = uvgrid(H, W)
    grain = vnoise((H, W), (62, 190), 54)          # cells about 2.5 cm on the canvas, 3+ px of the 7.2 mm/px normal
    slub = vnoise((H, W), (90, 8), 51)
    broad = vnoise((H, W), (6, 6), 52)
    can = hexrgb("F0E1C3") * (0.95 + CANVAS_GRAIN_A * (grain - 0.5) + CANVAS_SLUB_A * (slub - 0.5)
                              + CANVAS_BROAD_A * (broad - 0.5))[..., None]
    tw = hexrgb("B08A5A") * (0.86 + 0.14 * (0.5 + 0.5 * np.sin(2 * math.pi * (u * 48 + v * 48))))[..., None]
    gs = hexrgb("C4AE86") * (0.93 + 0.10 * (vnoise((H, W), (20, 20), 53) - 0.5))[..., None]
    alb = np.where((u < 0.75)[..., None], can, np.where((u < 0.875)[..., None], tw, gs))
    hgt = np.where(u < 0.75, CANVAS_GRAIN_H * grain + CANVAS_SLUB_H * slub,
                   np.where(u < 0.875, 0.5 * np.sin(2 * math.pi * (u * 48 + v * 48)), 0.1 * broad))
    return alb, hgt


# Wood atlas: rows v < 0.25 four end-grain tiles (pale cut ends); v >= 0.25 bark, tileable round the pole, with
# fissures along the length (u) and broad warm and grey patches.
def wood_maps():
    W = 1024
    HE, HB = 256, 768
    u, v = uvgrid(HE, W)
    tile = np.clip((u * 4).astype(int), 0, 3)
    tu = (u * 4) % 1.0
    tv = v
    r = np.random.RandomState(61)
    px = r.uniform(0.40, 0.60, 4)[tile]
    py = r.uniform(0.40, 0.60, 4)[tile]
    rad = np.sqrt((tu - px) ** 2 + (tv - py) ** 2)
    rr = (rad * 16.0 + 0.5 * vnoise((HE, W), (8, 32), 62)) % 1.0
    ringd = np.clip((rr - 0.70) / 0.2, 0, 1)
    rim = np.clip((rad - 0.40) / 0.06, 0, 1)                     # thin bark ring round the cut face
    te = np.clip(0.25 + 0.35 * ringd, 0, 1)[..., None]
    eg = hexrgb("E3BC86") * (1 - te) + hexrgb("C08A55") * te
    eg = eg * (1 - rim[..., None]) + hexrgb("7E5130") * rim[..., None]
    h_eg = -0.4 * ringd - 0.6 * rim
    ub, vb = uvgrid(HB, W)
    fis = vnoise((HB, W), (40, 5), 63)
    fissure = np.clip((0.30 - fis) / 0.12, 0, 1)
    patch = vnoise((HB, W), (6, 3), 64)
    grey = np.clip((vnoise((HB, W), (8, 4), 65) - 0.62) / 0.2, 0, 1)
    t = np.clip(0.20 + 0.40 * patch + 0.45 * fissure, 0, 1)[..., None]
    bark = hexrgb("C48C55") * (1 - t) + hexrgb("8A5630") * t
    bark = bark * (1 - 0.35 * grey[..., None]) + hexrgb("9A8C78") * 0.35 * grey[..., None]
    bark = bark * (0.97 + 0.06 * vnoise((HB, W), (120, 12), 66)[..., None])
    h_b = -0.9 * fissure - 0.2 * patch
    return np.concatenate([eg, bark], axis=0), np.concatenate([h_eg, h_b], axis=0)


# Leaf atlas: u < 0.75 one leaf (base at v 0, tip at v 1, midrib at u 0.375); 0.75..0.875 stem; >= 0.875 flower
# (v < 0.5 petals, v >= 0.5 centre).
def leaf_maps():
    H = W = 512
    u, v = uvgrid(H, W)
    lu = np.abs(u - 0.375) / 0.375
    base = hexrgb("5E9A2E") * (1 - v[..., None]) + hexrgb("94C445") * v[..., None]
    rib = np.clip(1 - lu / 0.035, 0, 1)
    vein = np.clip(1 - np.abs(((v * 9.0 - lu * 3.0) % 1.0) - 0.5) / 0.05, 0, 1) * np.clip(1 - lu, 0, 1) * 0.5
    edge = np.clip((lu - 0.80) / 0.2, 0, 1)
    leaf = base * (1 + 0.18 * vein[..., None]) * (1 - 0.18 * edge[..., None])
    leaf = leaf * (1 - rib[..., None]) + hexrgb("BEDB7C") * rib[..., None]
    leaf = leaf * (0.96 + 0.08 * vnoise((H, W), (10, 10), 71)[..., None])
    stem = hexrgb("6C7C30") * np.ones((H, W, 1))
    flower = np.where((v < 0.5)[..., None], hexrgb("F5EFE4"), hexrgb("E9C24A"))
    alb = np.where((u < 0.75)[..., None], leaf, np.where((u < 0.875)[..., None], stem, flower))
    hgt = np.where(u < 0.75, 0.6 * rib + 0.3 * vein, 0.0)
    return alb, hgt


def normal_from_height(hgt, strength):
    gy, gx = np.gradient(hgt)
    n = np.stack([-gx * strength, -gy * strength, np.ones_like(hgt)], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


def to_image(name, arr, non_color=False):
    """Byte image; sRGB colours are stored exactly as given (see W003 notes on the W001/W002 encoding bug)."""
    h, w = arr.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=False)
    if non_color:
        img.colorspace_settings.name = "Non-Color"     # before the pixels
    rgba = np.concatenate([np.clip(arr, 0, 1), np.ones((h, w, 1))], axis=2).astype(np.float32)
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.pack()
    return img


c_alb, c_h = canvas_maps()
w_alb, w_h = wood_maps()
l_alb, l_h = leaf_maps()
IMGS = {"canvas": (to_image("tent_canvas_albedo", c_alb), to_image("tent_canvas_normal", normal_from_height(c_h, 1.4), True)),
        "wood": (to_image("tent_wood_albedo", w_alb), to_image("tent_wood_normal", normal_from_height(w_h, 2.0), True)),
        "leaf": (to_image("tent_leaf_albedo", l_alb), to_image("tent_leaf_normal", normal_from_height(l_h, 1.5), True))}


def make_mat(name, img, nimg, rough, spec):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    tn = nt.nodes.new("ShaderNodeTexImage")
    tn.image = nimg
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = 0.8
    nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular"].default_value = spec
    b.inputs["Metallic"].default_value = 0.0
    return m


MAT = {"canvas": make_mat("tent_canvas", *IMGS["canvas"], 0.92, 0.15),
       "wood": make_mat("tent_wood", *IMGS["wood"], 0.82, 0.18),
       "leaf": make_mat("tent_leaf", *IMGS["leaf"], 0.65, 0.30)}

# ---------------------------------------------------------------- geometry helpers
PARTS = {}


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


def merge(pname, src, mat, uvl):
    """Append bmesh src into part pname with material mat (faces in a fixed order for a repeatable GLB)."""
    dst, _ = part(pname)
    si = slot(pname, mat)
    duvl = dst.loops.layers.uv["UVMap"]
    vmap = {}
    src.verts.index_update()
    for v in src.verts:
        vmap[v] = dst.verts.new(v.co)
    for f in sorted(src.faces, key=lambda f: (min(v.index for v in f.verts), tuple(sorted(v.index for v in f.verts)))):
        try:
            nf = dst.faces.new([vmap[v] for v in f.verts])
        except ValueError:
            continue
        nf.smooth = f.smooth
        nf.material_index = si
        for l1, l2 in zip(f.loops, nf.loops):
            l2[duvl].uv = l1[uvl].uv


def T(x, y, z):
    return Matrix.Translation((x, y, z))


def smooth01(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def frames(pts):
    """Parallel-transport frames along a polyline: tangents, normals, binormals."""
    n = len(pts)
    tans = [(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(n)]
    ref = Vector((0, 0, 1)) if abs(tans[0].z) < 0.9 else Vector((1, 0, 0))
    nrm = tans[0].cross(ref).normalized()
    Ns, Bs = [], []
    for t in tans:
        nrm = (nrm - t * nrm.dot(t)).normalized()
        Ns.append(nrm)
        Bs.append(t.cross(nrm))
    return tans, Ns, Bs


def tube(pname, mat, pts, radii, nside, uvfn, caps=(True, True), bump=0.0, seed=0, cap_uv=None):
    """Tube along pts with per-point radius. uvfn(s, k) -> (u, v) for arc length s and k in [0, 1] round the tube.
    Caps are softened (three shrinking rings, then a point) and take cap_uv(tile) -> (cu, cv, half) if given."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    tans, Ns, Bs = frames(pts)
    s = [0.0]
    for i in range(1, len(pts)):
        s.append(s[-1] + (pts[i] - pts[i - 1]).length)
    off = Vector((seed * 1.37, seed * 0.71, seed * 2.03))
    rings = []
    for i, p in enumerate(pts):
        ring = []
        for k in range(nside + 1):
            th = 2 * math.pi * k / nside
            r = radii[i] * (1 + bump * noise.noise(Vector((s[i] * 7.0, math.cos(th) * 0.9, math.sin(th) * 0.9)) + off))
            ring.append(bm.verts.new(p + (Ns[i] * math.cos(th) + Bs[i] * math.sin(th)) * r))
        rings.append(ring)
    for i in range(len(pts) - 1):
        for k in range(nside):
            q = (rings[i][k], rings[i][k + 1], rings[i + 1][k + 1], rings[i + 1][k])
            f = bm.faces.new(q)
            f.smooth = True
            for lp, (si, kk) in zip(f.loops, ((i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k))):
                lp[uvl].uv = uvfn(s[si], kk / nside)
    for end, do in ((0, caps[0]), (len(pts) - 1, caps[1])):
        if not do:
            continue
        sgn = -1 if end == 0 else 1
        t, N, B, p, r0 = tans[end], Ns[end], Bs[end], pts[end], radii[end]
        prev = rings[end]
        cu, cv, half = cap_uv() if cap_uv else (0.5, 0.5, 0.0)
        for (dz, rf) in ((0.25, 0.92), (0.42, 0.72), (0.50, 0.42)):
            ring = [bm.verts.new(p + t * sgn * dz * r0 * 0.5 + (N * math.cos(2 * math.pi * k / nside) +
                                                               B * math.sin(2 * math.pi * k / nside)) * r0 * rf)
                    for k in range(nside + 1)]
            for k in range(nside):
                q = (prev[k], prev[k + 1], ring[k + 1], ring[k]) if end else (prev[k + 1], prev[k], ring[k], ring[k + 1])
                f = bm.faces.new(q)
                f.smooth = True
                for lp in f.loops:
                    d = lp.vert.co - p
                    lp[uvl].uv = (cu + half * d.dot(N) / r0, cv + half * d.dot(B) / r0)
            prev = ring
        c = bm.verts.new(p + t * sgn * 0.54 * r0 * 0.5)
        for k in range(nside):
            q = (prev[k], prev[k + 1], c) if end else (prev[k + 1], prev[k], c)
            f = bm.faces.new(q)
            f.smooth = True
            for lp in f.loops:
                d = lp.vert.co - p
                lp[uvl].uv = (cu + half * d.dot(N) / r0, cv + half * d.dot(B) / r0)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    merge(pname, bm, mat, uvl)
    bm.free()


def sheet(pname, mat, nu, nv, posfn, uvrect, thick, outward):
    """Grid sheet: posfn(i/nu, j/nv) -> Vector. Faces turned so their normals agree with outward(p) -> Vector,
    then solidified to a real thickness. UVs fill uvrect ((u0, v0), (u1, v1))."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    g = [[bm.verts.new(posfn(i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]
    (u0, v0), (u1, v1) = uvrect
    for j in range(nv):
        for i in range(nu):
            f = bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
            f.smooth = True
            for lp, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                lp[uvl].uv = (u0 + (u1 - u0) * ii / nu, v0 + (v1 - v0) * jj / nv)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    agree = sum(f.normal.dot(outward(f.calc_center_median())) for f in bm.faces)
    if agree < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bmesh.ops.solidify(bm, geom=bm.faces, thickness=thick)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)   # solidify leaves the shell inside-out; outward again
    merge(pname, bm, mat, uvl)
    bm.free()


def torus(pname, mat, R_, r_, seg, rseg, mtx, uvrect):
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    vs = [[bm.verts.new(((R_ + r_ * math.cos(2 * math.pi * j / rseg)) * math.cos(2 * math.pi * i / seg),
                         (R_ + r_ * math.cos(2 * math.pi * j / rseg)) * math.sin(2 * math.pi * i / seg),
                         r_ * math.sin(2 * math.pi * j / rseg))) for j in range(rseg)] for i in range(seg)]
    (u0, v0), (u1, v1) = uvrect
    for i in range(seg):
        for j in range(rseg):
            f = bm.faces.new((vs[i][j], vs[(i + 1) % seg][j], vs[(i + 1) % seg][(j + 1) % rseg], vs[i][(j + 1) % rseg]))
            f.smooth = True
            for lp in f.loops:
                lp[uvl].uv = (u0 + (u1 - u0) * (0.1 + 0.8 * j / rseg), v0 + (v1 - v0) * (0.1 + 0.8 * i / seg))
    bm.transform(mtx)
    merge(pname, bm, mat, uvl)
    bm.free()


def basis(z_axis, x_hint=Vector((1, 0, 0))):
    """Matrix whose local Z is z_axis (local X as close to x_hint as possible)."""
    z = z_axis.normalized()
    x = (x_hint - z * x_hint.dot(z))
    if x.length < 1e-4:
        x = Vector((0, 1, 0)) - z * z.y
    x.normalize()
    y = z.cross(x)
    return Matrix(((x.x, y.x, z.x, 0), (x.y, y.y, z.y, 0), (x.z, y.z, z.z, 0), (0, 0, 0, 1)))


# ---------------------------------------------------------------- branch poles
def bark_uv(seed):
    uoff = random.Random(seed).uniform(0, 0.6)
    return lambda s, k: (uoff + s / 1.9, 0.25 + 0.75 * k)


def end_uv():
    tile = rng.randint(0, 3)
    return ((tile + 0.5) / 4, 0.125, 0.10)


def branch(p0, p1, r0, r1, bend, seed, nside=12, step=0.045, caps=(True, True), knots=2, wob_k=0.012, bump=0.05):
    """A bent, tapered branch from p0 to p1. bend: sideways bow at mid-length (a Vector). A couple of knots."""
    L = (p1 - p0).length
    n = max(4, int(L / step))
    br = random.Random(seed)
    ks = [(br.uniform(0.15, 0.85), br.uniform(0.10, 0.22)) for _ in range(knots)]
    off = Vector((seed * 0.37, seed * 1.9, seed * 0.11))
    pts, rad = [], []
    for i in range(n + 1):
        t = i / n
        wob = Vector((noise.noise(Vector((t * 3.0, 0.2, 0.0)) + off), noise.noise(Vector((t * 3.0, 5.2, 0.0)) + off),
                      noise.noise(Vector((t * 3.0, 9.2, 0.0)) + off))) * wob_k * L
        pts.append(p0.lerp(p1, t) + bend * math.sin(math.pi * t) + wob * math.sin(math.pi * t))
        r = r0 + (r1 - r0) * t
        for kc, ka in ks:
            r *= 1 + ka * math.exp(-((t - kc) * L / 0.05) ** 2)
        rad.append(r)
    tube("Poles", "wood", pts, rad, nside, bark_uv(seed), caps=caps, bump=bump, seed=seed, cap_uv=end_uv)
    return pts, rad


ROPE_UV = ((0.755, 0.05), (0.87, 0.95))


def lash(center, axes, r_pole, seed):
    """Rope lashing round a joint: tight wraps round each pole near the joint plus two crossing wraps."""
    lr = random.Random(seed)
    for a in axes:
        for k in (-1, 0, 1):
            torus("Poles", "canvas", r_pole + 0.008, 0.0075, 20, 6,
                  T(*(center + a * (0.022 * k + lr.uniform(-0.004, 0.004)))) @ basis(a, Vector((0, 0, 1))), ROPE_UV)
    if len(axes) == 2:
        d1 = (axes[0] + axes[1]).normalized()
        d2 = (axes[0] - axes[1]).normalized()
        for d in (d1, d2):
            torus("Poles", "canvas", r_pole * 1.55, 0.0075, 24, 6, T(*center) @ basis(d, Vector((0, 0, 1))), ROPE_UV)


frame_poles = {}
for fy, label in ((-FRAME_Y, "front"), (FRAME_Y, "back")):
    for side in (-1, 1):
        dy = (-0.042 if side < 0 else 0.042) * (1 if fy < 0 else -1)
        foot = Vector((side * FOOT_X, fy + dy, 0.0))
        cross = Vector((0.0, fy + dy, CROSS_Z))
        d = (cross - foot).normalized()
        tip = cross + d * TIP_EXT
        seed = 100 + (0 if fy < 0 else 10) + (0 if side < 0 else 1)
        pts, rad = branch(foot, tip, POLE_R, 0.039, Vector((side * 0.018, 0, 0.0)), seed, caps=(True, True))
        frame_poles[(label, side)] = (foot, tip, d, pts, rad)
    a1 = frame_poles[(label, -1)][2]
    a2 = frame_poles[(label, 1)][2]
    lash(Vector((0.0, fy, CROSS_Z)), (a1, a2), POLE_RX, 200 + int(fy > 0))

# ridge pole resting in both V's, ends past the frames, a slight sag between them
ridge_pts, _ = branch(Vector((0.0, -RIDGE_Y, RIDGE_Z + 0.006)), Vector((0.0, RIDGE_Y, RIDGE_Z + 0.004)), RIDGE_R,
                      RIDGE_R * 0.9, Vector((0.0, 0.0, -0.012)), 120, nside=14, step=0.05, knots=0,
                      wob_k=0.0015, bump=0.02)   # smooth under the canvas
for fy in (-FRAME_Y, FRAME_Y):
    lash(Vector((0.0, fy, RIDGE_Z)), (Vector((0, 1, 0)),), RIDGE_R, 210 + int(fy > 0))

# ground rail along the right hem (holds the canvas down), and three stakes along the left hem
branch(Vector((0.945 + DX, -1.02, 0.036)), Vector((0.938 + DX, 0.90, 0.032)), 0.036, 0.030, Vector((0.012, 0.0, 0.0)), 130,
       step=0.06)
for k, yy in enumerate((-0.70, 0.02, 0.72)):
    lean = Vector((-0.035, rng.uniform(-0.02, 0.02), 0.16))
    branch(Vector((-0.95 - DX, yy, 0.0)), Vector((-0.95 - DX, yy, 0.0)) + lean, 0.022, 0.019, Vector((0, 0, 0)), 140 + k,
           nside=10, step=0.03, knots=0)

# ---------------------------------------------------------------- canvas
# Cross-section over the ridge pole: an arc round the pole, then a straight slope to the hem (tangent to the arc).
RC = RIDGE_R + CANVAS_OFF
CZ = RIDGE_Z
lo, hi = 0.0, math.pi / 2
for _ in range(60):
    mid = (lo + hi) / 2
    if HEM_X * math.sin(mid) - CZ * math.cos(mid) - RC > 0:
        hi = mid
    else:
        lo = mid
PHI_T = (lo + hi) / 2
TP = Vector((RC * math.sin(PHI_T), CZ + RC * math.cos(PHI_T)))      # tangent point (x, z)
HP = Vector((HEM_X, 0.0))
LA = RC * PHI_T
LS = (HP - TP).length
N_T = Vector((math.sin(PHI_T), math.cos(PHI_T)))


def section(s):
    """s in [0, 1] from the ridge top to the hem: (x, z) on the right side, outward normal, slope fraction q."""
    d = s * (LA + LS)
    if d <= LA:
        ph = d / RC
        n = Vector((math.sin(ph), math.cos(ph)))
        return Vector((0.0, CZ)) + n * RC, n, 0.0
    q = (d - LA) / LS
    return TP + (HP - TP) * q, N_T, q


def x_at(z):
    """Canvas half-width at height z on the slope."""
    q = (TP.y - z) / (TP.y - HP.y)
    return TP.x + (HP.x - TP.x) * min(1.0, max(0.0, q))


def seg_fold(P, a, b, amp, w):
    """Fold ridge along segment a -> b (metres in slope/depth space), fading at both ends."""
    ab = b - a
    h = max(0.0, min(1.0, (P - a).dot(ab) / ab.length_squared))
    d = (P - (a + ab * h)).length
    return amp * math.exp(-(d / w) ** 2) * math.sin(math.pi * min(1.0, h * 1.05)) ** 0.6


DEP = 2 * YC
SIDE_FOLDS = {   # per side: (start, end) in (slope metres from the ridge, depth metres from the front), amplitude, width
    1: [((0.05, 0.10), (LS, 0.38), 0.070, 0.075), ((0.05, DEP - 0.10), (LS, DEP - 0.42), 0.064, 0.075),
        ((LS, 0.80), (LS * 0.42, 0.62), -0.046, 0.085), ((LS, 0.80), (LS * 0.50, 1.02), 0.042, 0.075),
        ((0.30, 0.55), (0.95, 0.70), 0.030, 0.10)],
    -1: [((0.05, 0.12), (LS, 0.30), 0.064, 0.075), ((0.05, DEP - 0.12), (LS, DEP - 0.36), 0.070, 0.075),
         ((LS, DEP * 0.5), (LS * 0.40, DEP * 0.5 - 0.20), -0.044, 0.085),
         ((LS, DEP * 0.5), (LS * 0.48, DEP * 0.5 + 0.22), 0.042, 0.075), ((0.40, 1.00), (1.10, 1.15), 0.030, 0.10)]}
STAKES = {-1: [0.10, DEP * 0.5 + 0.02, DEP - 0.08], 1: [0.0, DEP]}   # depth metres from the front
hem_ph = rng.uniform(0, 6.28)


def side_pos(uu, t):
    u = -1 + 2 * uu
    side = 1 if u >= 0 else -1
    xz, n2, q = section(abs(u))
    y = -YC + DEP * t
    p = Vector((side * xz.x, y, xz.y))
    n = Vector((side * n2.x, 0.0, n2.y))
    if q <= 0.0:
        return p
    P = Vector((q * LS, t * DEP))
    disp = -0.090 * math.sin(math.pi * q) * (0.55 + 0.45 * math.sin(math.pi * t))        # soft inward sag
    for a, b, amp, w in SIDE_FOLDS[side]:
        disp += seg_fold(P, Vector(a), Vector(b), amp, w)
    disp += 0.024 * smooth01((q - 0.80) / 0.20)                                           # weighted hem flares out
    p = p + n * disp
    # hem line: pinned at the stakes (left) or along the rail (right), lifting between stakes, a little uneven
    if side < 0:
        dmin = min(abs(t * DEP - sy) for sy in STAKES[-1])
        lift = 0.040 * smooth01(dmin / 0.45)
    else:
        lift = 0.006
    lift += 0.006 * (math.sin(t * 17.0 + hem_ph + side) * 0.6 + math.sin(t * 41.0 + 2 * hem_ph) * 0.4)
    p.z += max(0.0, lift + 0.006) * smooth01((q - 0.55) / 0.45)
    return p


sheet("Canvas", "canvas", 76, 56, side_pos, ((0.02, 0.02), (0.73, 0.98)), -0.004,
      lambda c: Vector((c.x, 0.0, max(0.2, c.z - 0.5))).normalized())


# back wall: a triangle hung inside the canvas end, sagging inward a little, two soft folds
def back_pos(a, b):
    b = 0.015 + 0.985 * b
    z = (CZ - RIDGE_R - 0.012) * (1 - b)
    hw = x_at(z) - 0.014
    x = (-1 + 2 * a) * hw
    y = YC - 0.006 - 0.028 * math.sin(math.pi * a) * math.sin(math.pi * b) ** 0.8
    y -= 0.012 * math.exp(-((a - 0.32) / 0.07) ** 2) * b - 0.009 * math.exp(-((a - 0.70) / 0.08) ** 2) * b
    z += 0.010 * b ** 3 * (0.5 + 0.5 * math.sin(a * 13.0 + hem_ph))
    return Vector((x, y, max(0.004, z)))


sheet("Canvas", "canvas", 30, 26, back_pos, ((0.02, 0.02), (0.73, 0.98)), -0.004, lambda c: Vector((0, 1, 0)))

# closed left door flap: hangs from the left front edge to just past the centre, three unequal folds that open
# towards the hem, the free bottom corner pulled back and lifted
FLAP_FOLDS = [(0.26, 0.055, 0.09), (0.52, -0.020, 0.07), (0.79, 0.045, 0.08)]


def flap_pos(a, b):
    b = 0.02 + 0.98 * b
    z = (CZ - RIDGE_R - 0.010) * (1 - b)
    xa = -(x_at(z) + 0.004)
    xf = 0.010 + 0.10 * b ** 1.1 + 0.015 * math.sin(math.pi * b)
    x = xa + (xf - xa) * a
    y = -YC - 0.012 - 0.026 * math.sin(math.pi * a) * b
    for c, A, w in FLAP_FOLDS:
        y -= A * math.exp(-((a - c) / (w * (0.6 + 0.6 * b))) ** 2) * b ** 0.8
    y -= 0.030 * a ** 3 * b ** 3                                  # free corner pulled outward
    z += 0.055 * a ** 4 * b ** 4                                  # and lifted
    z += 0.008 * b ** 3 * math.sin(a * 11.0 + hem_ph)
    return Vector((x, y, max(0.005, z)))


sheet("Canvas", "canvas", 26, 34, flap_pos, ((0.02, 0.02), (0.73, 0.98)), -0.004, lambda c: Vector((0, -1, 0)))

# right flap rolled up along the right front edge, with two twine ties
roll_pts, roll_r = [], []
for i in range(41):
    t = i / 40
    z = (CZ - 0.145) * (1 - t) + 0.07 * t            # T001: 1.44 = its CZ - 0.145
    x = x_at(z) - 0.115 - 0.01 * math.sin(math.pi * t)
    roll_pts.append(Vector((x, -YC + 0.004 - 0.004 * math.sin(math.pi * t), z)))
    roll_r.append(0.016 + 0.030 * math.sin(math.pi * min(1.0, t * 1.15)) ** 0.7 + 0.004 * math.sin(t * 31.0))
tube("Canvas", "canvas", roll_pts, roll_r, 14, lambda s, k: (0.05 + 0.6 * k, 0.05 + 0.5 * s / 1.6), bump=0.10, seed=7)
for tt in (0.34, 0.72):
    i = int(tt * 40)
    d = (roll_pts[i + 1] - roll_pts[i - 1]).normalized()
    torus("Canvas", "canvas", roll_r[i] + 0.004, 0.006, 22, 6, T(*roll_pts[i]) @ basis(d, Vector((0, -1, 0))), ROPE_UV)

# ground sheet inside
gs_rng = random.Random(SEED + 9)
gph = [gs_rng.uniform(0, 6.28) for _ in range(3)]


def ground_pos(a, b):
    x = (-1 + 2 * a) * (0.70 + DX)
    y = (-1 + 2 * b) * 0.76
    z = 0.006 + 0.004 * (math.sin(x * 9 + gph[0]) * math.sin(y * 7 + gph[1]) + 0.5 * math.sin((x + y) * 13 + gph[2]))
    return Vector((x, y, max(0.003, z)))


sheet("Canvas", "canvas", 20, 22, ground_pos, ((0.88, 0.02), (0.99, 0.98)), -0.003, lambda c: Vector((0, 0, 1)))

# ---------------------------------------------------------------- vine on the front right pole
foot, tip, pd, ppts, prad = frame_poles[("front", 1)]
STEM_UV = lambda s, k: (0.76 + 0.10 * k, 0.05 + 0.9 * ((s / 0.6) % 1.0))
pole_len = (tip - foot).length
side_ax = pd.cross(Vector((0, 0, 1))).normalized()       # horizontal, across the pole
up_ax = side_ax.cross(pd).normalized()
stem, srad = [], []
NS = 150
for i in range(NS + 1):
    t = 0.02 + 0.88 * i / NS
    ang = 2 * math.pi * 2.3 * t + 0.6
    rr = POLE_R * (1 - 0.2 * t) + 0.019
    c = foot + pd * (t * pole_len)
    stem.append(c + (side_ax * math.cos(ang) + up_ax * math.sin(ang)) * rr)
    srad.append(0.009 * (1 - 0.55 * t))
tube("Vine", "leaf", stem, srad, 6, STEM_UV, caps=(True, True), seed=3)


def leaf(base, along, normal, L, Wd, seed, uvr=((0.02, 0.02), (0.73, 0.98)), roundness=0.75):
    """A rounded leaf: base at base, pointing along, face towards normal. Midrib fold and a slight droop."""
    lr = random.Random(seed)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    na, nb = 7, 4
    fold, curl = lr.uniform(0.10, 0.22), lr.uniform(0.06, 0.16)
    y_ax = along.normalized()
    x_ax = normal.cross(y_ax).normalized()
    z_ax = y_ax.cross(x_ax)
    g = []
    (u0, v0), (u1, v1) = uvr
    for i in range(na + 1):
        a = i / na
        w = Wd * max(0.0, math.sin(math.pi * (0.04 + 0.92 * a) ** 0.85)) ** roundness * (1 - 0.15 * a)
        row = []
        for j in range(nb + 1):
            bb = -1 + 2 * j / nb
            x = bb * w
            z = fold * abs(x) - curl * L * a * a
            row.append((bm.verts.new(base + x_ax * x + y_ax * (a * L) + z_ax * z),
                        (u0 + (u1 - u0) * (0.5 + 0.5 * bb * w / Wd), v0 + (v1 - v0) * a)))
        g.append(row)
    for i in range(na):
        for j in range(nb):
            q = (g[i][j], g[i][j + 1], g[i + 1][j + 1], g[i + 1][j])
            try:
                f = bm.faces.new([e[0] for e in q])
            except ValueError:
                continue
            f.smooth = True
            for lp, e in zip(f.loops, q):
                lp[uvl].uv = e[1]
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    if sum(f.normal.dot(z_ax) for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bmesh.ops.solidify(bm, geom=bm.faces, thickness=-0.0012)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)   # solidify leaves the shell inside-out; outward again
    merge("Vine", bm, "leaf", uvl)
    bm.free()


# sparse leaves: irregular spacing, a gap or two, sizes from small to large, pointing out and down from the pole
outward_bias = Vector((0.35, -1.1, 0.0))
lt = 0.06
k = 0
while lt < 0.84:
    i = min(NS, int((lt - 0.02) / 0.88 * NS))
    p = stem[i]
    c = foot + pd * ((lt) * pole_len)
    out = (p - c)
    out = (out - pd * out.dot(pd)).normalized()
    out = (out + outward_bias - pd * outward_bias.dot(pd)).normalized()
    droop = math.radians(rng.uniform(15, 55))
    along = (out * math.cos(droop) - Vector((0, 0, 1)) * math.sin(droop) + pd * rng.uniform(-0.3, 0.3)).normalized()
    if along.y > -0.25:                      # keep leaves off the canvas and the rolled flap behind the pole
        along.y = -0.25
        along.normalize()
    nrm = (Vector((0, 0, 1)) + out * 0.4).normalized()
    nrm = Matrix.Rotation(math.radians(rng.uniform(-35, 35)), 3, along) @ nrm
    s = rng.uniform(0.75, 1.25) * (1.15 - 0.35 * lt)
    leaf(p, along, nrm, 0.165 * s, 0.072 * s, 500 + k)
    k += 1
    lt += rng.uniform(0.04, 0.085) + (0.09 if rng.random() < 0.12 else 0.0)

# a leafy clump at the foot of the pole and a small white flower
for m_ in range(7):
    ang = math.radians(-150 + m_ * 20 + rng.uniform(-8, 8))     # fan towards the front, not out sideways
    d = Vector((math.cos(ang), math.sin(ang), 0.0))
    base = foot + Vector((0.02, -0.08, 0.012)) + d * 0.04
    along = (d + Vector((0, 0, rng.uniform(0.5, 1.4)))).normalized()
    nrm = (Vector((0, 0, 1)) - along * along.z).normalized() if abs(along.z) < 0.98 else d
    s = rng.uniform(0.9, 1.3)
    leaf(base, along, nrm, 0.13 * s, 0.058 * s, 600 + m_)
fc = foot + Vector((0.05, -0.11, 0.12))
for m_ in range(5):
    ang = 2 * math.pi * m_ / 5 + 0.3
    d = Vector((math.cos(ang), 0.0, math.sin(ang)))
    leaf(fc + d * 0.004, d, Vector((0, -1, 0)), 0.036, 0.022, 700 + m_, uvr=((0.88, 0.02), (0.99, 0.48)), roundness=0.4)
tube("Vine", "leaf", [fc + Vector((0, 0.002, 0)), fc + Vector((0, -0.010, 0))], [0.007, 0.006], 8,
     lambda s, k: (0.93, 0.75), caps=(True, True), seed=4, cap_uv=lambda: (0.93, 0.75, 0.04))
tube("Vine", "leaf", [fc + Vector((0, 0.004, 0)), fc + Vector((0.005, 0.04, -0.05)), foot + Vector((0.03, 0.0, 0.0))],
     [0.003, 0.003, 0.0035], 5, STEM_UV, seed=6)

# ---------------------------------------------------------------- build objects
root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
objs = []
for pname in ("Canvas", "Poles", "Vine"):
    bm, mats = PARTS[pname]
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    for v in bm.verts:              # grounded pivot: feet and stakes are cut at the floor plane
        if v.co.z < 0.0:
            v.co.z = 0.0
    me = bpy.data.meshes.new(f"tent_{pname.lower()}")
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(MAT[m])
    me.use_auto_smooth = True
    me.auto_smooth_angle = math.radians(50)
    ob = bpy.data.objects.new(f"{NAME}_{pname}", me)
    scene.collection.objects.link(ob)
    ob.parent = root
    objs.append(ob)

if os.environ.get("TENT_PREVIEW"):          # geometry check only: tiling textures, no bake (not a delivery)
    bpy.ops.object.select_all(action="DESELECT")
    for o in [root] + objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "tent_preview.glb"), export_format="GLB", use_selection=True,
                              export_yup=True, export_cameras=False, export_lights=False, export_animations=False)
    print("PREVIEW_TRIS", {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs})
    sys.exit(0)

# ---------------------------------------------------------------- painted bake (method of workbench W003)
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
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.0, area_weight=0.0, correct_aspect=True,
                         scale_to_bounds=False)
bpy.ops.uv.select_all(action="SELECT")                   # pack every island (pack_islands moves selected UVs only)
bpy.ops.uv.pack_islands(rotate=True, margin=0.004)
bpy.ops.object.mode_set(mode="OBJECT")


def uv_overlap_px(objects, n=1024):
    """Atlas texels whose centres fall inside faces of two different parts (numpy raster of the Paint UVs)."""
    owner = np.zeros((n, n), dtype=np.int8)
    clash = np.zeros((n, n), dtype=bool)
    for oi, o in enumerate(objects, start=1):
        uvd = o.data.uv_layers["Paint"].data
        mine = np.zeros((n, n), dtype=bool)
        for p in o.data.polygons:
            uv = [uvd[li].uv * n for li in p.loop_indices]
            for t in range(1, len(uv) - 1):
                a, b, c = uv[0], uv[t], uv[t + 1]
                x0, x1 = max(0, int(min(a.x, b.x, c.x))), min(n - 1, int(max(a.x, b.x, c.x)) + 1)
                y0, y1 = max(0, int(min(a.y, b.y, c.y))), min(n - 1, int(max(a.y, b.y, c.y)) + 1)
                d = (b.y - c.y) * (a.x - c.x) + (c.x - b.x) * (a.y - c.y)
                if abs(d) < 1e-12:
                    continue
                X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
                l1 = ((b.y - c.y) * (X - c.x) + (c.x - b.x) * (Y - c.y)) / d
                l2 = ((c.y - a.y) * (X - c.x) + (a.x - c.x) * (Y - c.y)) / d
                mine[y0:y1 + 1, x0:x1 + 1] |= (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1)
        clash |= mine & (owner > 0)
        owner[mine] = oi
    return int(clash.sum())


UV_OVERLAP = uv_overlap_px(objs)
print("UV_OVERLAP_PX", UV_OVERLAP)
if UV_OVERLAP:
    raise SystemExit("Paint atlas islands of different parts overlap")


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
    """T002: margin 0. With several objects baking into one image, Cycles extends each object's margin over texels
    that object did not cover, including texels another object had already baked, so in T001 (and W003) small canvas
    islands lying within the 6 px margin of a pole or vine island were painted over with wood or leaf colour and
    style. The margin is now added afterwards over texels no object covers (dilate below)."""
    set_target(img)
    scene.cycles.samples = kw.pop("samples", 1)
    bpy.ops.object.bake(type=kind, margin=0, use_clear=True, **kw)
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


alb_lin = bake("DIFFUSE", new_img("bake_color", PAINT, non_color=False), pass_filter={"COLOR"}, samples=4)
wbake.light_settings.distance = 0.10                      # small AO: creases, fold valleys, joints, contact
ao = bake("AO", new_img("bake_ao", PAINT), samples=160)[..., 0]
wbake.light_settings.distance = 0.90                      # large AO: inside the tent, under the canvas
ao_big = bake("AO", new_img("bake_ao_big", PAINT), samples=96)[..., 0]
nobj = bake("NORMAL", new_img("bake_nobj", PAINT), normal_space="OBJECT", samples=1) * 2.0 - 1.0
img_n = new_img("tent_t002_normal", NPAINT, float_buf=False)
nt_tan = bake("NORMAL", img_n, normal_space="TANGENT", samples=4)

MID = {"canvas": 0.0, "wood": 0.5, "leaf": 1.0}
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
    comb.inputs[2].default_value = MID[key] + 0.25      # + 0.25: texels no face covers stay 0 (coverage)
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(comb.outputs[0], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
eh = bake("EMIT", new_img("bake_edge", PAINT), samples=4)
for key, m in MAT.items():
    nt = m.node_tree
    nt.links.new(saved[key][0], nt.nodes["Material Output"].inputs["Surface"])


def soften(a, n=2):
    """Small box blur (repeated 3x3) so baked AO and the edge mask read as painted strokes, not grain."""
    for _ in range(n):
        p = np.pad(a, 1, mode="edge")
        a = sum(p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9.0
    return a


COV = eh[..., 2] > 0.1                                    # texels some face covers (same raster in every bake)
DIL = 8
alb_lin, ao, ao_big, nobj, eh = (dilate(x, COV, DIL) for x in (alb_lin, ao, ao_big, nobj, eh))
# the normal bake clears to a flat normal, not black, so its coverage comes from COV (a 1024 texel is covered when
# any of its four 2048 texels is; both bakes use the same UVs)
cov_n = COV.reshape(NPAINT, PAINT // NPAINT, NPAINT, PAINT // NPAINT).any(axis=(1, 3))
nt_tan = dilate(nt_tan, cov_n, DIL)
img_n.pixels.foreach_set(np.concatenate([nt_tan, np.ones(nt_tan.shape[:2] + (1,))], axis=2).astype(np.float32).ravel())
img_n.update()
print("BAKE_COVERAGE", round(float(COV.mean()), 4), round(float(cov_n.mean()), 4))
point, zpos, mid = soften(eh[..., 0], 2), eh[..., 1], eh[..., 2] - 0.25
ao = soften(ao, 2)
ao_big = soften(ao_big, 4)
edge = np.clip((point - 0.512) / 0.05, 0, 1)
edge = edge * edge * (3 - 2 * edge)
up = np.clip(nobj[..., 2], 0, 1)
down = np.clip(-nobj[..., 2], 0, 1)
zf = np.clip(zpos / 1.8, 0, 1)
STY = {  # cavity tint, cavity floor, edge strength, edge colour, top lift, underside drop, interior floor,
         # neutral share of the cavity shade, height-gradient strength
    # canvas, T001: tint (0.84, 0.70, 0.56), floor 0.55, neutral 0.35, gradient 0.12
    0.0: (np.array([0.94, 0.82, 0.62]), 0.74, 0.22, np.array([1.00, 0.97, 0.90]), 0.06, 0.12, 0.34, 0.15, 0.06),
    0.5: (np.array([0.78, 0.58, 0.44]), 0.50, 0.40, np.array([1.00, 0.82, 0.56]), 0.10, 0.16, 0.45, 0.35, 0.12),
    1.0: (np.array([0.58, 0.72, 0.46]), 0.55, 0.28, np.array([0.95, 1.00, 0.70]), 0.16, 0.20, 0.60, 0.35, 0.12)}
paint = np.zeros_like(alb_lin)
for k_, (ct, floor, es, ec, lift, drop_, inner, neu, zg) in STY.items():
    sel = np.abs(mid - k_) < 0.2
    cav = np.clip(ao, 0, 1) ** 1.4
    shade = floor + (1 - floor) * cav
    big = inner + (1 - inner) * np.clip(ao_big, 0, 1) ** 1.3
    col = alb_lin * (ct + (1 - ct) * shade[..., None]) * shade[..., None] ** neu
    col = col * (ct + (1 - ct) * big[..., None]) * big[..., None] ** 0.6
    col = col * (1 + lift * up[..., None] - drop_ * down[..., None])
    col = col * (1 - zg + zg * zf[..., None])
    hl = np.clip(alb_lin * 1.5 + 0.06, 0, 1) * ec
    col = col * (1 - es * edge[..., None]) + hl * es * edge[..., None]
    paint[sel] = col[sel]
paint = np.clip(paint, 0, 1)
paint = np.where(paint <= 0.0031308, paint * 12.92, 1.055 * np.power(paint, 1 / 2.4) - 0.055)   # to sRGB
img_p = bpy.data.images.new("tent_t002_albedo", PAINT, PAINT, alpha=False)
img_p.pixels.foreach_set(np.concatenate([paint, np.ones(paint.shape[:2] + (1,))], axis=2).astype(np.float32).ravel())
img_p.update()
img_p.pack()
img_n.pack()

PBR = {"canvas": (0.92, 0.15, 0.0), "wood": (0.82, 0.18, 0.0), "leaf": (0.62, 0.30, 0.0)}
for key, m in MAT.items():
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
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
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "tent_t002.glb"), export_format="GLB", use_selection=True,
                          export_apply=True, export_yup=True, export_cameras=False, export_lights=False,
                          export_animations=False, export_extras=False, export_materials="EXPORT",
                          export_texcoords=True, export_normals=True, export_tangents=True, export_colors=False,
                          export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "tent_t002.blend"), compress=True)

tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
info = {"version": "T002", "seed": SEED,
        "parts": {o.name: {"tris": tri(o), "materials": [m.name for m in o.data.materials]} for o in objs},
        "total_tris": sum(tri(o) for o in objs),
        "bounds_blender": {"min": [round(c, 4) for c in mn], "max": [round(c, 4) for c in mx],
                           "size": [round(c, 4) for c in (mx - mn)]},
        "review_size_m": "REVIEW mesh; exact bounds above, no collider implied",
        "ridge_z": round(RIDGE_Z, 4), "cross_z": CROSS_Z, "foot_x": FOOT_X, "hem_x": HEM_X,
        "paint_atlas_cross_part_overlap_px_1024": UV_OVERLAP}
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, "tent_t002_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
