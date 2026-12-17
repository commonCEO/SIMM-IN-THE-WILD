"""ENV-004 tent T005 builder (Fable). Answers Codex 60a8ae0 (FABLE_NEXT_CHECK: "T005 tent canvas", one canvas-only
revision of T004 in art_source/handoff/claude_production/ENV-004/tent_t005/).

T005 is T004 (build_tent_t004.py, unchanged and kept) with the canvas changed and nothing else:
  1. front cloth (the closed left door flap): three unequal soft folds that spread down from the crossing (centres at
     fixed fractions of the flap's width, so they fan out as the flap widens, amplitude growing towards the hem), a
     softly curved inner edge that rolls outwards into a small closing spiral (radius 0.9 to 2.0 cm, 150 to 225
     degrees from top to hem), and a relaxed hem: a weighted swing outwards, a slow uneven wave and a softer corner
     lift than T004's.
  2. roof (the side canvas): T004's narrow diagonal folds are removed. Each slope sags under gravity between its
     lash points: on the left (three stakes) two uneven broad troughs between the stakes and broad low tension
     lines from each stake up towards the ridge; on the right (held along the ground rail) a lighter sag with one
     broad trough. Within 6 to 21 cm of any vine vertex the slope blends back to T004's shape, so the leaves that
     lie over the cloth keep T004's clearance.
  3. back wall: its side edges follow T005's sagging side canvas at 1.6 cm horizontal clearance (T004 used the
     straight slope, and its back wall edge passed through the sagging side canvas).
Kept from T004, by construction:
  - poles, lashings, rail, stakes, vine and flowers: built by T004's code in the same order (every random stream
    runs as in T004, and the vine is placed on T004's canvas), so their geometry, normals and UVs are T004's;
  - the rolled right flap with its ties and the ground sheet: the same code, vertex for vertex;
  - the canvas UVs: the side canvas, back wall, roll, ties and ground sheet keep T004's Paint UVs vertex for vertex
    (same grids, matched by build tags); the door flap's are interpolated from T004's flap by width fraction and
    row, so it stays inside T004's flap islands;
  - the paint: T004's bakes and t003_paint.py run unchanged on T005's geometry, then T005's paint and normal map are
    kept only on texels the canvas owns (its own texels and their 8-ring margin); every other texel is copied
    from the delivered tent_t004.glb (sha256 checked);
  - pivot, axes, the three mesh roles, materials, texture sizes, and bounds (asserted inside T004's below).
check_t005.py compares poles, vine and non-canvas texels with T004.
Same REVIEW status as T001 to T004: no runtime collider is derived or implied; exact bounds are in the build info.

  blender -b --factory-startup --python-exit-code 1 -P build_tent_t005.py -- <out_dir> [seed]
  blender -t 1 -b <out_dir>/tent_t005.blend --python-exit-code 1 -P export_glb.py -- <out_dir>/tent_t005.glb

The second step re-exports the delivery GLB on one thread (see export_glb.py: multi-threaded tangents vary in the
last bit between runs). The builder's own GLB export is a working copy that step replaces.

Blender Z-up metres, pivot at the centre of the footprint on the ground, front (entrance) towards -Y = Godot +Z:
  ENV004_Tent_T005            identity root empty
    ENV004_Tent_T005_Canvas   side canvas over the ridge, back wall, closed left door flap, rolled right flap with
                              ties, ground sheet                                              tent_canvas
    ENV004_Tent_T005_Poles    two crossed branch A-frames, ridge pole, ground rail, stakes,
                              rope lashings                                                   tent_wood + tent_canvas
    ENV004_Tent_T005_Vine     one winding vine on the front right pole with leaf groups at the
                              front foot, the outer canvas and the ridge, and a clump at the
                              rear right foot; four small pale flowers                        tent_leaf
Deterministic: same seed gives the same GLB.
"""
import bpy, bmesh, math, random, sys, os, json, struct, hashlib
import numpy as np
from mathutils import Vector, Matrix, noise

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
SEED = int(argv[1]) if len(argv) > 1 else 5
os.makedirs(OUT, exist_ok=True)
rng = random.Random(SEED)
NAME = "ENV004_Tent_T005"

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
    base = hexrgb("668F2C") * (1 - v[..., None]) + hexrgb("A0B84A") * v[..., None]   # T003 (T002 5E9A2E, 94C445)
    tipw = np.clip((v - 0.60) / 0.40, 0, 1) ** 1.3                                    # T004: lighter turned tips
    base = base * (1 - tipw[..., None]) + hexrgb("B4C45C") * tipw[..., None]
    rib = np.clip(1 - lu / 0.035, 0, 1)
    vein = np.clip(1 - np.abs(((v * 9.0 - lu * 3.0) % 1.0) - 0.5) / 0.05, 0, 1) * np.clip(1 - lu, 0, 1) * 0.5
    edge = np.clip((lu - 0.80) / 0.2, 0, 1)
    leaf = base * (1 + 0.18 * vein[..., None]) * (1 - 0.18 * edge[..., None])
    leaf = leaf * (1 - rib[..., None]) + hexrgb("C8D88A") * rib[..., None]          # T003 (T002 BEDB7C)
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
MERGES = {}            # T005: merge calls per part, for the build tags
TAG = 1000000          # T005 build tag of a vertex: merge call number * TAG + source vertex index


def part(name):
    if name not in PARTS:
        bm = bmesh.new()
        bm.loops.layers.uv.new("UVMap")
        bm.verts.layers.int.new("tag")
        PARTS[name] = (bm, [])
        MERGES[name] = 0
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
    dtag = dst.verts.layers.int["tag"]
    call = MERGES[pname]
    MERGES[pname] += 1
    vmap = {}
    src.verts.index_update()
    for v in src.verts:
        vmap[v] = dst.verts.new(v.co)
        vmap[v][dtag] = call * TAG + v.index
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

# ---------------------------------------------------------------- vine on the front right pole (T003)
# T003 replaces T002's vine (an even spiral with a strip of same-size leaves, several of them in front of the doorway).
# Its own random stream, so nothing before it changes: canvas, poles, lashings and ground sheet are T002's vertex for
# vertex. A winding stem with an uneven turn rate keeps clear of the pole's real surface (its sampled axis and radius,
# knots included). Leaves stay on the outer and front side of the pole, never towards the doorway. Three groups of
# different sizes: a large one on a side shoot that crosses onto the outer right canvas (leaves lying over the cloth
# with clearance, one flower), a small one below the crossing lashing, and leaves gathered at the foot with two small
# flowers; three single leaves between them.
vrng = random.Random(SEED * 1000 + 31)
foot, tip, pd, ppts, prad = frame_poles[("front", 1)]
STEM_UV = lambda s, k: (0.76 + 0.10 * k, 0.05 + 0.9 * ((s / 0.6) % 1.0))
side_ax = pd.cross(Vector((0, 0, 1))).normalized()       # +Y: from the pole towards the canvas behind it
up_ax = side_ax.cross(pd).normalized()                   # out and up from the pole, away from the doorway
front_ax = Vector((0, -1, 0))
VINE_STATS = {"leaves": 0, "flowers": 0, "groups": {}}


def pole_at(t):
    """Axis point and radius of the front right pole at fraction t of its sampled length (bend, wobble, knots)."""
    f = min(max(t, 0.0), 1.0) * (len(ppts) - 1)
    i = min(len(ppts) - 2, int(f))
    w = f - i
    return ppts[i].lerp(ppts[i + 1], w), prad[i] * (1 - w) + prad[i + 1] * w


def canvas_pt(z, tc):
    """Point on the right canvas surface at height z and depth fraction tc (0 front, 1 back), with its outward
    normal from finite differences of side_pos (the function that built the canvas)."""
    lo_, hi_ = 0.5005, 0.999
    for _ in range(40):
        m_ = (lo_ + hi_) / 2
        if side_pos(m_, tc).z > z:
            lo_ = m_
        else:
            hi_ = m_
    uu = (lo_ + hi_) / 2
    p = side_pos(uu, tc)
    e = 0.002
    du = side_pos(min(0.999, uu + e), tc) - side_pos(max(0.5005, uu - e), tc)
    dt = side_pos(uu, min(1.0, tc + e)) - side_pos(uu, max(0.0, tc - e))
    n = du.cross(dt).normalized()
    if n.x < 0:
        n = -n
    return p, n


def leaf(base, along, normal, L, Wd, seed, uvr=((0.02, 0.02), (0.73, 0.98)), roundness=0.75, turn=None):
    """A rounded leaf: base at base, pointing along, face towards normal. Midrib fold and a slight droop; with turn
    (T004) the tip turns up towards the face side by turn * L instead of drooping."""
    lr = random.Random(seed)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    na, nb = 7, 4
    fold, curl = lr.uniform(0.10, 0.22), lr.uniform(0.06, 0.16)
    if turn is not None:
        curl = -turn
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


def canvas_clearance(P):
    """Signed distance of P above the right canvas surface (along its normal), at P's height and depth."""
    cp, cn = canvas_pt(P.z, min(1.0, max(0.0, (P.y + YC) / DEP)))
    return (P - cp).dot(cn)


def flower(center, facing, size, seed, uvr=((0.88, 0.02), (0.99, 0.48))):
    """Five pale petals round a small yellow centre, facing along facing."""
    fr = random.Random(seed)
    f = facing.normalized()
    a_ = f.cross(Vector((0, 0, 1)) if abs(f.z) < 0.9 else Vector((1, 0, 0))).normalized()
    b_ = f.cross(a_)
    ph = fr.uniform(0, 6.28)
    for m_ in range(5):
        ang = ph + 2 * math.pi * m_ / 5 + fr.uniform(-0.15, 0.15)
        d = (a_ * math.cos(ang) + b_ * math.sin(ang) + f * 0.25).normalized()
        leaf(center + d * 0.003, d, f, size * fr.uniform(0.85, 1.1), size * 0.62, seed * 10 + m_, uvr=uvr,
             roundness=0.4)
    tube("Vine", "leaf", [center - f * 0.002, center + f * 0.008], [size * 0.2, size * 0.17], 8,
         lambda s, k: (0.93, 0.75), caps=(True, True), seed=seed, cap_uv=lambda: (0.93, 0.75, 0.04))
    VINE_STATS["flowers"] += 1


def add_leaf(group, base, along, nrm, L, Wd, seed, roundness=0.75, turn=None):
    leaf(base, along, nrm, L, Wd, seed, roundness=roundness, turn=turn)
    VINE_STATS["leaves"] += 1
    VINE_STATS["groups"][group] = VINE_STATS["groups"].get(group, 0) + 1


# main stem: from the ground at the foot to just below the crossing lashing, winding at an uneven rate
T0, T1 = 0.012, 0.70
NS = 170
stem, srad, stem_t, stem_out = [], [], [], []
for i in range(NS + 1):
    t = T0 + (T1 - T0) * i / NS
    ang = 0.9 + 2 * math.pi * 1.55 * t + 0.55 * math.sin(2 * math.pi * 1.3 * t + 0.7) + 0.25 * math.sin(
        2 * math.pi * 3.1 * t + 2.0)
    c, r = pole_at(t)
    out = side_ax * math.cos(ang) + up_ax * math.sin(ang)
    sr = 0.0095 * (1 - 0.5 * (t - T0) / (T1 - T0))
    rr = r * 1.10 + 0.010 + sr + 0.004 * math.sin(2 * math.pi * 4.7 * t + 1.1)
    stem.append(c + out * rr)
    srad.append(sr)
    stem_t.append(t)
    stem_out.append(out)
tube("Vine", "leaf", stem, srad, 6, STEM_UV, caps=(True, True), seed=3)


def stem_index(t):
    return min(NS, max(0, int(round((t - T0) / (T1 - T0) * NS))))


def outward_dir(out, droop_deg, twist):
    """A leaf direction from the stem: never towards the doorway (inward of the pole) or into the canvas."""
    d = out.copy()
    if d.dot(up_ax) < 0.15:                                   # inward half: turn it to the front and outside
        d = (d - up_ax * d.dot(up_ax) + up_ax * 0.35 + front_ax * 0.8).normalized()
    if d.dot(side_ax) > 0.35:                                 # towards the canvas behind the pole: turn it out
        d = (d - side_ax * (d.dot(side_ax) - 0.35)).normalized()
    dr = math.radians(droop_deg)
    d = (d * math.cos(dr) - Vector((0, 0, 1)) * math.sin(dr) + pd * twist).normalized()
    return d


# single leaves between the groups
for k, t in enumerate((0.15, 0.225, 0.47)):
    i = stem_index(t)
    o = (up_ax * 0.8 + front_ax * vrng.uniform(0.2, 0.5) + stem_out[i] * 0.2).normalized()
    d = outward_dir(o, vrng.uniform(20, 45), vrng.uniform(-0.25, 0.25))
    nrm = (Vector((0, 0, 1)) + o * 0.4).normalized()
    nrm = Matrix.Rotation(math.radians(vrng.uniform(-30, 30)), 3, d) @ nrm
    s = vrng.uniform(0.85, 1.1)
    add_leaf("single", stem[i], d, nrm, 0.130 * s, 0.075 * s, 900 + k)

# group C: small, below the lashing, on the outer and front side
for k in range(5):
    t = 0.575 + 0.026 * k + vrng.uniform(-0.008, 0.008)
    i = stem_index(t)
    o = (stem_out[i] * 0.3 + up_ax * 0.5 + front_ax * vrng.uniform(0.7, 1.0)).normalized()   # clear of the front rim
    d = outward_dir(o, vrng.uniform(25, 60), vrng.uniform(-0.3, 0.3))
    nrm = (Vector((0, 0, 1)) + o * 0.5).normalized()
    nrm = Matrix.Rotation(math.radians(vrng.uniform(-35, 35)), 3, d) @ nrm
    s = vrng.uniform(0.80, 1.05) * (1.0 - 0.08 * k)
    add_leaf("C_upper", stem[i], d, nrm, 0.105 * s, 0.060 * s, 950 + k)

# group B: a side shoot leaves the stem where it faces the canvas and lies over the outer right canvas
cand = [i for i in range(stem_index(0.27), stem_index(0.36) + 1)]
ib = max(cand, key=lambda i: stem_out[i].dot(side_ax) + 0.4 * stem_out[i].dot(up_ax))
p0 = stem[ib]
z0 = p0.z
CLR = 0.020                                                # shoot centre above the cloth (its radius 0.005)
path_c = [(z0 + 0.05 - 0.22 * f_ + 0.03 * math.sin(f_ * 5.0), 0.004 + 0.24 * f_) for f_ in
          [j / 16 for j in range(17)]]
shoot = [p0, p0 + (side_ax * 0.05 + up_ax * 0.02)]
nrms = []
for zc, tc in path_c:
    cp, cn = canvas_pt(zc, tc)
    shoot.append(cp + cn * CLR)
    nrms.append((cp, cn))
tube("Vine", "leaf", shoot, [0.0065 - 0.0035 * j / (len(shoot) - 1) for j in range(len(shoot))], 6, STEM_UV,
     caps=(False, True), seed=8)
VINE_STATS["shoot_on_canvas_m"] = round(sum((shoot[j + 1] - shoot[j]).length for j in range(2, len(shoot) - 1)), 3)
for k, (fpos, side, size) in enumerate(((0.06, 1, 1.30), (0.11, -1, 1.20), (0.20, 1, 1.45), (0.27, -1, 1.25),
                                        (0.36, 1, 1.15), (0.43, -1, 1.35), (0.53, 1, 1.00), (0.61, -1, 1.10),
                                        (0.71, 1, 0.85), (0.81, -1, 0.80), (0.93, 1, 0.65))):
    j = 2 + int(fpos * (len(path_c) - 1))
    cp, cn = nrms[j - 2]
    tang = (shoot[min(j + 1, len(shoot) - 1)] - shoot[j - 1]).normalized()
    tang = (tang - cn * tang.dot(cn)).normalized()
    across = cn.cross(tang) * side
    ang = math.radians(vrng.uniform(45, 80))
    d = (tang * math.cos(ang) + across * math.sin(ang)).normalized()
    lift0 = math.radians(vrng.uniform(14, 22))               # rise off the cloth so the curled tip stays clear
    s = size * vrng.uniform(0.92, 1.08)
    L, base = 0.126 * s, cp + cn * (CLR + 0.006)
    for step in range(12):                                   # raise the leaf until the cloth under it is 1 cm clear
        lift = lift0 + math.radians(4) * step
        dd_ = (d * math.cos(lift) + cn * math.sin(lift)).normalized()
        if min(canvas_clearance(base + dd_ * (a_ * L)) - 0.16 * L * a_ * a_ for a_ in (0.25, 0.5, 0.75, 1.0)) >= 0.010:
            break
    VINE_STATS.setdefault("canvas_leaf_lift_deg", []).append(round(math.degrees(lift), 1))
    d = dd_
    nrm = (cn - d * cn.dot(d)).normalized()
    nrm = Matrix.Rotation(math.radians(vrng.uniform(-15, 15)), 3, d) @ nrm
    add_leaf("B_canvas", base, d, nrm, L, 0.072 * s, 800 + k)
cp, cn = nrms[int(0.48 * (len(path_c) - 1))]
flower(cp + cn * (CLR + 0.030) + Vector((0, 0, 0.01)), (cn + Vector((0, -0.4, 0.3))).normalized(), 0.030, 71)

# ---- T004 groups. Each has its own random stream, so the stem and the groups above are T003's leaf for leaf.
# The play cameras (unit vectors from the tent towards the camera): straight on at 39.8 degrees, and 31 degrees round
# to the right at 35 degrees. Leaves "facing the camera" turn their face towards the mix of the two.
CAM_FRONT = Vector((0.0, -math.cos(math.radians(39.8)), math.sin(math.radians(39.8))))
CAM_SIDE = Vector((math.sin(math.radians(31)) * math.cos(math.radians(35)),
                   -math.cos(math.radians(31)) * math.cos(math.radians(35)), math.sin(math.radians(35))))
CAM_MIX = (CAM_FRONT + CAM_SIDE).normalized()
LIM_X, LIM_Y0, LIM_Y1 = 1.145, -1.108, 1.107      # inside T003's bounds (x 1.1501, y -1.1135 .. 1.1121)


def face_to(d, target):
    """the leaf normal nearest to target that is perpendicular to the leaf direction d"""
    n = target - d * target.dot(d)
    return n.normalized() if n.length > 1e-4 else Vector((0, 0, 1))


def leaf_outline(base, d, nrm, L, Wd, turn):
    """conservative outline points of a leaf (width, fold, droop or upturned tip, both faces)"""
    y_ax = d.normalized()
    x_ax = nrm.cross(y_ax).normalized()
    z_ax = y_ax.cross(x_ax)
    pts = []
    for a in (0.15, 0.35, 0.55, 0.75, 0.9, 1.0):
        w = Wd * max(0.0, math.sin(math.pi * (0.04 + 0.92 * a) ** 0.85)) ** 0.6 * (1 - 0.15 * a)
        dz = 0.22 * w + (turn if turn is not None else 0.16) * L * a * a + 0.003
        for sx in (-1, 0, 1):
            for sz in (-1, 1):
                pts.append(base + y_ax * (a * L) + x_ax * (sx * w) + z_ax * (sz * dz))
    return pts


def fit_leaf(base, d, nrm, L, Wd, turn, clear=None):
    """shrink a leaf until its outline stays inside T003's bounds, above the ground and (optionally) clear()"""
    for _ in range(30):
        pts = leaf_outline(base, d, nrm, L, Wd, turn)
        if all(p.x <= LIM_X and LIM_Y0 <= p.y <= LIM_Y1 and p.z >= 0.004 for p in pts) and (clear is None or clear(pts)):
            return L, Wd
        L, Wd = L * 0.93, Wd * 0.93
    return L, Wd


def runner(start, direction, length, h0, h1, wig, seed, r0=0.0045):
    """a short stem along the ground: from start (h0 above the ground) outwards, wavering sideways, down to h1"""
    rr = random.Random(seed)
    dr = Vector((direction.x, direction.y, 0)).normalized()
    side = Vector((-dr.y, dr.x, 0))
    ph = rr.uniform(0, 6.28)
    pts = []
    for j in range(9):
        f = j / 8
        p = start + dr * (length * f) + side * (wig * math.sin(ph + 5.0 * f) * f)
        p.z = h0 + (h1 - h0) * f
        p.x = min(p.x, LIM_X - 0.01)
        p.y = min(max(p.y, LIM_Y0 + 0.01), LIM_Y1 - 0.01)
        pts.append(p)
    tube("Vine", "leaf", pts, [r0 * (1 - 0.45 * j / 8) for j in range(9)], 6, STEM_UV, caps=(True, True), seed=seed)
    return pts


def away_from_canvas(pts):
    """outline points must keep 1.5 cm off the canvas where they are over it (front hem and right wall)"""
    for p in pts:
        if abs(p.y) <= YC + 0.10 and p.z < CZ:
            cp, cn = canvas_pt(min(max(p.z, 0.005), TP.y - 0.01), min(1.0, max(0.0, (p.y + YC) / DEP)))
            if abs(p.x - cp.x) < 0.25 and (p - cp).dot(cn) < 0.015:
                return False
    return True


def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (p - (a + ab * t)).length


RAIL = (Vector((0.945 + DX, -1.02, 0.036)), Vector((0.938 + DX, 0.90, 0.032)), 0.036)
WOOD = [RAIL] + [(fp[3][i], fp[3][i + 1], fp[4][i]) for fp in (frame_poles[("front", 1)], frame_poles[("back", 1)])
                 for i in range(len(fp[3]) - 1) if fp[3][i].z < 0.45]


def away_from_wood(pts):
    """outline points keep 0.8 cm off the rail and the lower right poles, so leaves sit in front of the wood"""
    return all(seg_dist(p, a, b) > r + 0.008 for p in pts for a, b, r in WOOD
               if abs(p.y - a.y) < 0.25 or abs(p.y - b.y) < 0.25 or (min(a.y, b.y) <= p.y <= max(a.y, b.y)))


def clear_all(pts):
    return away_from_canvas(pts) and away_from_wood(pts)


def clump(group, rng, root, runners, n_leaves, size, cam, cam_share, seed0, pole_leaves=(), tries=16, swing_deg=110,
          rise_deg=(25, 70)):
    """an uneven clump: leaves along short runners from root (a runner may give its own start as a third item), plus
    leaves on the pole's own surface. Each leaf tries
    up to `tries` directions for one that keeps clear of canvas and wood at 85 % of its size or more, then shrinks."""
    paths = [runner(rn[2] if len(rn) > 2 else root + Vector((rn[0].x, rn[0].y, 0)).normalized() * 0.055, rn[0], rn[1],
                    0.050, 0.016, 0.022, seed0 + k) for k, rn in enumerate(runners)]
    slots = []
    for k in range(n_leaves):
        pth = paths[k % len(paths)]
        f = rng.uniform(0.15, 1.0) ** 0.8
        j = min(len(pth) - 2, int(f * (len(pth) - 1)))
        slots.append((pth[j], (pth[j + 1] - pth[j]).normalized(), f))
    for k, (p, tang, f) in enumerate(slots):
        out = Vector((tang.x, tang.y, 0)).normalized()
        s = rng.uniform(0.75, 1.25) * (1.1 - 0.25 * f)
        L0, W0 = size * s, size * s * rng.uniform(0.60, 0.70)
        turn = rng.uniform(0.08, 0.16) if rng.random() < 0.55 else None
        facing = rng.random() < cam_share
        best = None
        for attempt in range(tries):
            swing = math.radians(rng.uniform(-swing_deg, swing_deg))
            horiz = Matrix.Rotation(swing, 3, "Z") @ out
            rise = math.radians(rng.uniform(*rise_deg) * (1.15 - 0.5 * f))   # taller near the foot, lower outside
            d = (horiz * math.cos(rise) + Vector((0, 0, math.sin(rise)))).normalized()
            if facing:
                tgt = (cam + Vector((rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), 0))).normalized()
            else:
                tgt = Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 1.0)).normalized()
            nrm = face_to(d, tgt)
            L, Wd = fit_leaf(p, d, nrm, L0, W0, turn, clear_all)
            if best is None or L > best[2]:
                best = (d, nrm, L, Wd)
            if L >= 0.85 * L0:
                break
        d, nrm, L, Wd = best
        VINE_STATS.setdefault("clump_leaf_scale", []).append(round(L / L0, 2))
        if os.environ.get("TENT_PREVIEW"):
            print("LEAF", group, k % len(paths), [round(c_, 3) for c_ in p], round(L / L0, 2), [round(c_, 2) for c_ in d])
        add_leaf(group, p, d, nrm, L, Wd, seed0 * 10 + k, roundness=0.6, turn=turn)
    for k, (t, ang_deg, sz) in enumerate(pole_leaves):
        c, r = pole_at(t)
        o = (front_ax * math.cos(math.radians(ang_deg)) + up_ax * math.sin(math.radians(ang_deg))).normalized()
        base = c + o * (r + 0.006)
        d = (o * 0.7 + Vector((0, 0, 0.5)) + front_ax * 0.2).normalized()
        nrm = face_to(d, cam)
        turn = 0.12 if k % 2 == 0 else None
        L, Wd = fit_leaf(base, d, nrm, sz, sz * 0.64, turn, away_from_canvas)       # on the pole: wood contact at the base
        add_leaf(group, base, d, nrm, L, Wd, seed0 * 10 + 50 + k, roundness=0.6, turn=turn)
    return paths


# group A (T004): an uneven clump round the front right pole foot. T003's bounds leave 0.21 m in front of the foot
# and 0.13 m outside it, and the ground rail runs back from 0.12 m in front of it, so the clump roots just inside the
# rail's front end and spreads in front of the foot and along the ground in front of the doorway's right corner,
# with three leaves on the pole's front and outer face
arng = random.Random(SEED * 1000 + 41)
clump("A_front_foot", arng, Vector((foot.x - 0.075, foot.y - 0.105, 0.0)),
      [(Vector((-1.0, 0.25, 0)), 0.22), (Vector((0.55, -0.85, 0)), 0.11), (Vector((-0.80, -0.45, 0)), 0.12)],
      14, 0.165, CAM_MIX, 0.65, 400, pole_leaves=((0.06, -10, 0.15), (0.10, 35, 0.14), (0.145, -25, 0.13)))

# group D (T004): a smaller flowering mound at the rear right pole foot. T003's bounds leave 0.13 m outside the foot
# and 0.21 m behind it, so the mound spreads behind the foot and forward along the outside of the ground rail, and its
# flowers sit low among the leaves
bfoot = frame_poles[("back", 1)][0]
drng = random.Random(SEED * 1000 + 43)
dpaths = clump("D_rear_foot", drng, Vector((bfoot.x + 0.020, bfoot.y + 0.085, 0.0)),
               [(Vector((0.60, 0.80, 0)), 0.09), (Vector((-0.90, 0.40, 0)), 0.13),
                (Vector((0.10, -1.0, 0)), 0.17, Vector((bfoot.x + 0.075, bfoot.y + 0.035, 0.0))),
                (Vector((0.90, -0.45, 0)), 0.10)],
               12, 0.150, CAM_SIDE, 0.75, 430, tries=48, swing_deg=180, rise_deg=(45, 80))
for k, (pth, j, h) in enumerate(((dpaths[0], 6, 0.085), (dpaths[1], 4, 0.105), (dpaths[2], 6, 0.075))):
    p0 = pth[j]
    fc = p0 + Vector((0, 0, h))
    fc.x = min(fc.x, LIM_X - 0.05)
    fc.y = min(max(fc.y, LIM_Y0 + 0.03), LIM_Y1 - 0.03)
    tube("Vine", "leaf", [p0, p0.lerp(fc, 0.5) + Vector((0.01, 0, 0)), fc - Vector((0, 0, 0.004))], [0.003, 0.0027, 0.0024],
         5, STEM_UV, seed=440 + k)
    flower(fc, (CAM_SIDE * 0.8 + Vector((0, 0, 0.6))).normalized(), 0.038 + 0.004 * (k == 1), 74 + k)

# group E (T004): a short irregular runner from the front crossing lashing onto the right slope under the ridge
ern = random.Random(SEED * 1000 + 47)
ECLR = 0.016
epath = []
for j in range(15):
    f = j / 14
    epath.append((1.395 - 0.06 * f + 0.020 * math.sin(7.0 * f + 0.6), 0.03 + 0.33 * f))
cp0, cn0 = canvas_pt(epath[0][0], 0.0)
etube = [Vector((0.050, -FRAME_Y + 0.02, CROSS_Z + 0.07)), cp0 + cn0 * (ECLR + 0.012) + Vector((0.0, -0.040, 0.0))]
enrm = []
for zc, tc in epath:
    cp, cn = canvas_pt(zc, tc)
    etube.append(cp + cn * ECLR)
    enrm.append((cp, cn))
tube("Vine", "leaf", etube, [0.0055 - 0.003 * j / (len(etube) - 1) for j in range(len(etube))], 6, STEM_UV,
     caps=(True, True), seed=48)
for k, (fpos, side, size) in enumerate(((0.10, 1, 0.95), (0.21, -1, 1.15), (0.36, 1, 0.80), (0.58, -1, 1.25),
                                        (0.70, 1, 0.90), (0.90, -1, 0.70))):
    j = int(fpos * (len(epath) - 1))
    cp, cn = enrm[j]
    pt = etube[2 + j]
    tang = (etube[min(2 + j + 1, len(etube) - 1)] - etube[1 + j]).normalized()
    tang = (tang - cn * tang.dot(cn)).normalized()
    across = cn.cross(tang)
    if across.z > 0:
        across = -across                                   # leaves hang down the slope, away from the ridge arc
    ang = math.radians(ern.uniform(35, 80)) * (1 if side > 0 else 0.55)
    d = (tang * math.cos(ang) + across * math.sin(ang)).normalized()
    lift0 = math.radians(ern.uniform(12, 20))
    L, base = 0.110 * size, cp + cn * (ECLR + 0.005)
    for step in range(12):
        lift = lift0 + math.radians(4) * step
        dd_ = (d * math.cos(lift) + cn * math.sin(lift)).normalized()
        if min(canvas_clearance(base + dd_ * (a_ * L)) - 0.16 * L * a_ * a_ for a_ in (0.25, 0.5, 0.75, 1.0)) >= 0.010:
            break
    nrm = (cn - dd_ * cn.dot(dd_)).normalized()
    nrm = Matrix.Rotation(math.radians(ern.uniform(-15, 15)), 3, dd_) @ nrm
    add_leaf("E_ridge", base, dd_, nrm, L, 0.066 * size, 470 + k, roundness=0.65)

VINE_STATS["groups"]["flowers"] = VINE_STATS["flowers"]


# ---------------------------------------------------------------- T005 canvas
# Built after the vine, so every random stream above runs exactly as in T004 and the vine is placed on T004's canvas
# (canvas_pt and canvas_clearance use side_pos). The T005 canvas is the part "Canvas5"; it replaces T004's canvas
# after the UV steps below ("T005 canvas swap"). Its merge calls run in T004's order: side canvas, back wall, door
# flap, roll, two ties, ground sheet, so the build tags of every sheet but the flap match T004's.
from mathutils import kdtree
_vine_bm = PARTS["Vine"][0]
VINE_KD = kdtree.KDTree(len(_vine_bm.verts))
for _i, _v in enumerate(_vine_bm.verts):
    VINE_KD.insert(_v.co, _i)
VINE_KD.balance()
VINE_NEAR, VINE_FAR = 0.06, 0.21          # T004's slope within 6 cm of a vine vertex, T005's from 21 cm


def side_t004(uu, t):
    """side_pos split up: base point, outward normal, slope fraction q, T004's displacement and hem lift"""
    u = -1 + 2 * uu
    side = 1 if u >= 0 else -1
    xz, n2, q = section(abs(u))
    y = -YC + DEP * t
    p = Vector((side * xz.x, y, xz.y))
    n = Vector((side * n2.x, 0.0, n2.y))
    if q <= 0.0:
        return side, p, n, q, 0.0, 0.0
    P = Vector((q * LS, t * DEP))
    disp = -0.090 * math.sin(math.pi * q) * (0.55 + 0.45 * math.sin(math.pi * t))
    for a, b, amp, w in SIDE_FOLDS[side]:
        disp += seg_fold(P, Vector(a), Vector(b), amp, w)
    disp += 0.024 * smooth01((q - 0.80) / 0.20)
    if side < 0:
        dmin = min(abs(t * DEP - sy) for sy in STAKES[-1])
        lift = 0.040 * smooth01(dmin / 0.45)
    else:
        lift = 0.006
    lift += 0.006 * (math.sin(t * 17.0 + hem_ph + side) * 0.6 + math.sin(t * 41.0 + 2 * hem_ph) * 0.4)
    return side, p, n, q, disp, max(0.0, lift + 0.006) * smooth01((q - 0.55) / 0.45)


for _uu, _t in ((0.13, 0.27), (0.5, 0.5), (0.61, 0.08), (0.97, 0.93), (0.02, 0.51)):    # the split is exact
    _s, _p, _n, _q, _d, _l = side_t004(_uu, _t)
    assert (_p + _n * _d + Vector((0, 0, _l)) - side_pos(_uu, _t)).length < 1e-12

# Roof under gravity (T005). Per side: the base sag (metres at mid-slope, 55 % at the open ends as in T004), broad
# troughs (depth centre and width in metres from the front, slope-fraction centre and width, depth in metres, and a
# drift of the depth centre per unit slope fraction, which tilts the trough a little), and broad low tension lines
# (from a stake at the hem up towards the ridge, in slope and depth metres, height, width). Left: stakes at 0.10,
# 0.82 and 1.52 m, the front bay sags deeper than the back bay. Right: held along the rail, one broad trough.
ROOF5 = {-1: {"base": 0.055,
              "troughs": [(0.46, 0.25, 0.60, 0.22, 0.100, 0.12), (1.17, 0.21, 0.52, 0.20, 0.070, -0.08)],
              "tension": [((LS, 0.10), (0.10, 0.30), 0.036, 0.12), ((LS, 0.82), (0.12, 0.62), 0.032, 0.11),
                          ((LS, 0.82), (0.14, 1.04), 0.024, 0.10), ((LS, 1.52), (0.10, 1.32), 0.030, 0.11)]},
         1: {"base": 0.052,
             "troughs": [(0.95, 0.34, 0.50, 0.30, 0.040, 0.08)],
             "tension": []}}


def roof5(side, q, t):
    R = ROOF5[side]
    s = math.sin(math.pi * q)
    d = t * DEP
    disp = -R["base"] * s ** 1.15 * (0.55 + 0.45 * math.sin(math.pi * t))
    for dc, wd, qc, wq, A, drift in R["troughs"]:
        disp -= A * math.exp(-((d - dc - drift * (q - qc)) / wd) ** 2) * math.exp(-((q - qc) / wq) ** 2) * s ** 0.5
    P = Vector((q * LS, d))
    for a, b, amp, w in R["tension"]:
        disp += seg_fold(P, Vector(a), Vector(b), amp, w)
    return disp + 0.024 * smooth01((q - 0.80) / 0.20)                 # T004's weighted hem flare, unchanged


def vine_weight(p4):
    return smooth01((VINE_KD.find(p4)[2] - VINE_NEAR) / (VINE_FAR - VINE_NEAR))


def side_pos5(uu, t):
    side, p, n, q, d4, lift = side_t004(uu, t)
    if q <= 0.0:
        return p
    p4 = p + n * d4
    p4.z += lift
    d = d4 + vine_weight(p4) * (roof5(side, q, t) - d4)
    out = p + n * d
    out.z += lift                                                     # T004's hem line: stakes, rail, lift between
    return out


sheet("Canvas5", "canvas", 76, 56, side_pos5, ((0.02, 0.02), (0.73, 0.98)), -0.004,
      lambda c: Vector((c.x, 0.0, max(0.2, c.z - 0.5))).normalized())


def canvas5_halfwidth(z, t, side):
    """|x| of T005's side canvas (mid surface) where it passes height z, at depth fraction t, on one side"""
    N = 48
    prev = side_pos5(0.5, t)
    for k in range(1, N + 1):
        c = side_pos5(0.5 + side * 0.5 * k / N, t)
        if (prev.z - z) * (c.z - z) <= 0.0 and prev.z != c.z:
            return abs(prev.x + (c.x - prev.x) * (prev.z - z) / (prev.z - c.z))
        prev = c
    return abs(prev.x)


BACK_CLR = 0.016


def back_pos5(a, b):
    """T004's back wall (sag, two soft folds, uneven bottom edge) with its side edges BACK_CLR inside T005's side
    canvas at the wall's own depth and height"""
    b = 0.015 + 0.985 * b
    z = (CZ - RIDGE_R - 0.012) * (1 - b)
    y = YC - 0.006 - 0.028 * math.sin(math.pi * a) * math.sin(math.pi * b) ** 0.8
    y -= 0.012 * math.exp(-((a - 0.32) / 0.07) ** 2) * b - 0.009 * math.exp(-((a - 0.70) / 0.08) ** 2) * b
    z = max(0.004, z + 0.010 * b ** 3 * (0.5 + 0.5 * math.sin(a * 13.0 + hem_ph)))
    t = (y + YC) / DEP
    xl = -(canvas5_halfwidth(z, t, -1) - BACK_CLR)
    xr = canvas5_halfwidth(z, t, 1) - BACK_CLR
    return Vector((xl + (xr - xl) * a, y, z))


sheet("Canvas5", "canvas", 30, 26, back_pos5, ((0.02, 0.02), (0.73, 0.98)), -0.004, lambda c: Vector((0, 1, 0)))

# Front cloth (T005): the closed left door flap. Grid columns: FLAP5_FLAT across the hanging cloth from the left
# slope edge to where the inner edge starts to roll, then FLAP5_NU - FLAP5_FLAT round the roll. Rows as T004's.
FLAP5_NU, FLAP5_FLAT, FLAP5_NV = 36, 26, 34
FLAP5_A0 = FLAP5_FLAT / FLAP5_NU
FLAP5_FOLDS = [(0.30, 0.085, 0.085), (0.55, -0.030, 0.065), (0.76, 0.062, 0.070)]   # centre, depth (+ out), width


def flap5_row(b):
    """per row: b, top-to-hem height, left edge x, inner edge x (outer extent of the roll), roll radius and turn"""
    b2 = 0.02 + 0.98 * b
    z0 = (CZ - RIDGE_R - 0.010) * (1 - b2)
    xa = -(x_at(z0) + 0.004)
    xe = 0.010 + 0.10 * b2 ** 1.1 + 0.015 * math.sin(math.pi * b2)          # T004's inner edge
    # T005: a soft S sweep; its upper lobe (0.015, rising to the lower lobe's 0.030 between 30 and 70 % of the
    # height) is smaller so the opening it adds above matches what the lower lobe takes below (doorway gate)
    sweep = 0.015 + 0.015 * smooth01((b2 - 0.3) / 0.4)
    xe += -0.024 * math.sin(math.pi * b2) ** 1.2 + 0.018 * smooth01(b2) - sweep * math.sin(2 * math.pi * b2)
    R = 0.008 + 0.012 * b2 ** 0.8
    th = math.radians(150.0 + 75.0 * b2)
    return b2, z0, xa, xe, R, th


def flap5_flat_y(f, b2):
    """y of the hanging cloth at width fraction f (0 left edge, 1 start of the roll)"""
    y = -YC - 0.012 - 0.020 * math.sin(math.pi * f) * b2
    fold = sum(A * math.exp(-((f - c) / (w * (0.55 + 0.75 * b2))) ** 2) for c, A, w in FLAP5_FOLDS)
    y -= fold * b2 ** 0.7 * (1 - smooth01((f - 0.86) / 0.14))
    y -= 0.022 * math.sin(2 * math.pi * 1.3 * b2 + 0.9) * smooth01((f - 0.55) / 0.35) * b2 ** 0.6   # the free edge waves
    y -= 0.016 * smooth01((b2 - 0.80) / 0.20)                                # the weighted hem swings out a little
    return y


def flap_pos5(ag, b):
    b2, z0, xa, xe, R, th = flap5_row(b)
    xc = xe - R
    if ag <= FLAP5_A0 + 1e-9:
        f = ag / FLAP5_A0
        x, y = xa + (xc - xa) * f, flap5_flat_y(f, b2)
    else:                     # the roll: the tangent turns from +x towards -y (outwards), the radius closes to 70 %
        f = 1.0
        x, y = xc, flap5_flat_y(1.0, b2)
        steps = 24
        dps = (ag - FLAP5_A0) / (1 - FLAP5_A0) * th / steps
        for k in range(steps):
            ps = (k + 0.5) * dps
            r = R * (1 - 0.30 * ps / th)
            x += r * math.cos(ps) * dps
            y -= r * math.sin(ps) * dps
    z = z0 + b2 ** 3 * 0.011 * math.sin(2 * math.pi * 1.3 * f + hem_ph) * (0.5 + 0.5 * f)   # slow uneven hem
    z += 0.028 * f ** 4 * b2 ** 4                                            # softer corner lift (T004 0.055)
    y -= 0.018 * f ** 3 * b2 ** 3                                            # corner pulled out (T004 0.030)
    return Vector((x, y, max(0.005, z)))


def flap5_s(ag, b):
    """T004-equivalent width fraction of grid column ag: length along the cloth, flat part plus roll, over the row's
    total (the Paint UVs come from T004's flap at this fraction)"""
    b2, z0, xa, xe, R, th = flap5_row(b)
    lf, lc = (xe - R) - xa, 0.85 * R * th
    if ag <= FLAP5_A0:
        return ag / FLAP5_A0 * lf / (lf + lc)
    return (lf + (ag - FLAP5_A0) / (1 - FLAP5_A0) * lc) / (lf + lc)


sheet("Canvas5", "canvas", FLAP5_NU, FLAP5_NV, flap_pos5, ((0.02, 0.02), (0.73, 0.98)), -0.004,
      lambda c: Vector((0, -1, 0)))
# rolled right flap, ties and ground sheet: T004's, the same calls
tube("Canvas5", "canvas", roll_pts, roll_r, 14, lambda s, k: (0.05 + 0.6 * k, 0.05 + 0.5 * s / 1.6), bump=0.10, seed=7)
for tt in (0.34, 0.72):
    i = int(tt * 40)
    d = (roll_pts[i + 1] - roll_pts[i - 1]).normalized()
    torus("Canvas5", "canvas", roll_r[i] + 0.004, 0.006, 22, 6, T(*roll_pts[i]) @ basis(d, Vector((0, -1, 0))), ROPE_UV)
sheet("Canvas5", "canvas", 20, 22, ground_pos, ((0.88, 0.02), (0.99, 0.98)), -0.003, lambda c: Vector((0, 0, 1)))
assert MERGES["Canvas5"] == MERGES["Canvas"] == 7

# ---------------------------------------------------------------- build objects
root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
objs = []
for pname in ("Canvas", "Poles", "Vine", "Canvas5"):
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
canvas5_ob = objs.pop()


def tags(o):
    a = np.zeros(len(o.data.vertices), dtype=np.int64)
    o.data.attributes["tag"].data.foreach_get("value", a)
    return a


def canvas_swap():
    """T005 canvas swap: T004's canvas object leaves, T005's takes its name and place"""
    old = objs[0]
    me_old = old.data
    bpy.data.objects.remove(old)
    bpy.data.meshes.remove(me_old)
    canvas5_ob.name = f"{NAME}_Canvas"
    canvas5_ob.data.name = "tent_canvas"
    objs[0] = canvas5_ob


if os.environ.get("TENT_PREVIEW"):          # geometry check only: tiling textures, no bake (not a delivery)
    canvas_swap()
    for o in objs:
        o.data.attributes.remove(o.data.attributes["tag"])
    bpy.ops.object.select_all(action="DESELECT")
    for o in [root] + objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "tent_preview.glb"), export_format="GLB", use_selection=True,
                              export_yup=True, export_cameras=False, export_lights=False, export_animations=False)
    print("PREVIEW_TRIS", {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs})
    print("VINE_STATS", json.dumps(VINE_STATS))
    for o in objs:
        vs = [v.co for v in o.data.vertices]
        print("BOUNDS", o.name, [round(min(v[i] for v in vs), 4) for i in range(3)], [round(max(v[i] for v in vs), 4) for i in range(3)])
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

for o in objs + [canvas5_ob]:
    uvp = o.data.uv_layers.new(name="Paint")
    o.data.uv_layers["UVMap"].active_render = True
    o.data.uv_layers.active = uvp

# ---- Paint atlas (T004). The canvas and pole UVs are T003's, read from the delivered T003 GLB, so their texels, their
# paint margins and their paint stay T003's wherever the new leaves add no contact shading. Only the vine is
# unwrapped (T003's smart-project settings), at T003's vine texel density, and its islands are packed into atlas space
# that lies at least FREE_CLEAR texels (2048) from every canvas and pole texel: twice the 8-ring margins of the 2048
# paint and of the 1024 normal bake, so no margin of theirs meets a leaf island's. T003 packed all three parts
# together, so its canvas and pole texel density fell when the vine grew; this keeps it.
T003_GLB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tent_t003", "tent_t003.glb")
T003_SHA = "a518f7888c7000604b8fd2fae8148d51984ed001f070f561ff94cab1eac89e18"
ATLAS, CELL, FREE_CLEAR, VINE_GAP, PIECE = 2048, 2, 36, 4, 96
VINE_DENSITY = 263.3        # T003's vine texels per metre at 2048 (its canvas 266.6, poles 264.5)


def t003_corners():
    """per T003 GLB part: triangle corner positions (float32, glTF Y up), UVs (glTF) and Blender-space face normals"""
    raw = open(T003_GLB, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == T003_SHA, "tent_t003.glb is not the delivered T003"
    clen = struct.unpack_from("<I", raw, 12)[0]
    gj = json.loads(raw[20:20 + clen])
    binc = raw[20 + clen + 8:]
    ct = {5123: np.uint16, 5125: np.uint32, 5126: np.float32}
    nc = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}

    def acc(i):
        a = gj["accessors"][i]
        bv = gj["bufferViews"][a["bufferView"]]
        dt = np.dtype(ct[a["componentType"]])
        k = nc[a["type"]]
        assert bv.get("byteStride", 0) in (0, k * dt.itemsize)
        return np.frombuffer(binc, dtype=dt, count=a["count"] * k,
                             offset=bv.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(a["count"], k)
    out = {}
    for node in gj["nodes"]:
        if "mesh" not in node:
            continue
        part = node["name"].rsplit("_", 1)[1]
        pos, uv = [], []
        for p in gj["meshes"][node["mesh"]]["primitives"]:
            idx = acc(p["indices"]).ravel()
            pos.append(acc(p["attributes"]["POSITION"])[idx].reshape(-1, 3, 3))
            uv.append(acc(p["attributes"]["TEXCOORD_0"])[idx].reshape(-1, 3, 2))
        pos, uv = np.concatenate(pos), np.concatenate(uv)
        g = pos.astype(np.float64)
        n = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0])
        out[part] = (pos, uv, np.stack([n[:, 0], -n[:, 2], n[:, 1]], 1))
    return out


def transfer_t003_uvs(o, pos, uv, nrm):
    """each polygon's Paint UVs from the T003 triangles that use only its vertices and face its way"""
    me = o.data
    co = np.array([v.co for v in me.vertices], dtype=np.float32)
    key = [np.array([c[0], c[2], -c[1]], dtype=np.float32).tobytes() for c in co]
    tri_of = {}
    tkeys = [[pos[t, j].tobytes() for j in range(3)] for t in range(len(pos))]
    for t, ks in enumerate(tkeys):
        for k in ks:
            tri_of.setdefault(k, []).append(t)
    uvd = me.uv_layers["Paint"].data
    for p in me.polygons:
        kp = {key[v] for v in p.vertices}
        tris = [t for t in tri_of.get(key[p.vertices[0]], []) if all(k in kp for k in tkeys[t]) and
                float(np.dot(nrm[t], p.normal)) > 0]
        assert tris, "no T003 triangle for %s polygon %d" % (o.name, p.index)
        for li, v in zip(p.loop_indices, p.vertices):
            found = {tuple(uv[t, j].tolist()) for t in tris for j in range(3) if tkeys[t][j] == key[v]}
            assert len(found) == 1, "ambiguous T003 UV on %s polygon %d" % (o.name, p.index)
            u, w = found.pop()
            uvd[li].uv = (u, 1.0 - w)


T3C = t003_corners()
for o in objs[:2]:                                                   # Canvas, Poles
    transfer_t003_uvs(o, *T3C[o.name.rsplit("_", 1)[1]])

vine_ob = objs[2]
bpy.ops.object.select_all(action="DESELECT")
vine_ob.select_set(True)
bpy.context.view_layer.objects.active = vine_ob
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.0, area_weight=0.0, correct_aspect=True,
                         scale_to_bounds=False)
bpy.ops.object.mode_set(mode="OBJECT")


def coverage(objects, n):
    """texels whose centres fall inside faces of the objects (Paint UVs)"""
    cov = np.zeros((n, n), dtype=bool)
    for o in objects:
        uvd = o.data.uv_layers["Paint"].data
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
                cov[y0:y1 + 1, x0:x1 + 1] |= (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1)
    return cov


def pack_vine(o):
    """vine islands, largest first, each at the first free place (row by row from v = 0) on a CELL-texel grid,
    upright or turned 90 degrees, VINE_GAP texels apart and FREE_CLEAR texels from canvas and pole texels. An island
    longer than PIECE texels (the long stem strips) is cut into PIECE-texel squares by its faces' UV centres first,
    so it fits the free bands; the cuts are seams on the plain green stem."""
    m = ATLAS // CELL
    occ = coverage(objs[:2], ATLAS).reshape(m, CELL, m, CELL).any(axis=(1, 3))
    r = -(-FREE_CLEAR // CELL) + 1                                    # cells: at least FREE_CLEAR texels
    for ax in (0, 1):                                                 # square dilation, one axis at a time
        occ2 = occ.copy()
        for k in range(1, r + 1):
            if ax == 0:
                occ2[k:, :] |= occ[:-k, :]
                occ2[:-k, :] |= occ[k:, :]
            else:
                occ2[:, k:] |= occ[:, :-k]
                occ2[:, :-k] |= occ[:, k:]
        occ = occ2
    occ[0, :] = occ[-1, :] = occ[:, 0] = occ[:, -1] = True             # keep off the atlas edge
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    uvl = bm.loops.layers.uv["Paint"]
    parent = list(range(len(bm.faces)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for e in bm.edges:
        ls = list(e.link_loops)
        if len(ls) != 2:
            continue
        l1, l2 = ls
        a1, b1 = l1[uvl].uv, l1.link_loop_next[uvl].uv
        a2, b2 = (l2[uvl].uv, l2.link_loop_next[uvl].uv) if l2.vert == l1.vert else (l2.link_loop_next[uvl].uv, l2[uvl].uv)
        if (a1 - a2).length < 1e-6 and (b1 - b2).length < 1e-6:
            parent[find(l1.face.index)] = find(l2.face.index)
    isl = {}
    for f in bm.faces:
        isl.setdefault(find(f.index), []).append(f)
    a3 = sum(f.calc_area() for f in bm.faces)
    auv = 0.0
    for f in bm.faces:
        uv = [l[uvl].uv for l in f.loops]
        auv += sum(abs((uv[t].x - uv[0].x) * (uv[t + 1].y - uv[0].y) - (uv[t + 1].x - uv[0].x) * (uv[t].y - uv[0].y))
                   for t in range(1, len(uv) - 1)) / 2
    s = VINE_DENSITY / (ATLAS * math.sqrt(auv / a3)) * ATLAS          # UV units to texels at the target density
    def aligned(ls):
        """texel coordinates of the loops' UVs, turned (not mirrored) so the piece's long axis runs along u, from 0"""
        P = np.array([tuple(l[uvl].uv) for l in ls]) * s
        c = P.mean(0)
        ax = np.linalg.eigh(np.cov((P - c).T) + 1e-12 * np.eye(2))[1][:, 1]
        Q = (P - c) @ np.array([[ax[0], -ax[1]], [ax[1], ax[0]]])
        return Q - Q.min(0)
    pieces = []
    for faces in isl.values():
        ls = [l for f in faces for l in f.loops]
        Q = aligned(ls)
        if Q.max() <= PIECE:
            pieces.append(faces)
            continue
        cut, k = {}, 0
        for f in faces:
            n_ = len(f.loops)
            cut.setdefault(int(Q[k:k + n_, 0].mean() // PIECE), []).append(f)
            k += n_
        pieces += [cut[j] for j in sorted(cut)]
    items = []
    for faces in pieces:
        ls = [l for f in faces for l in f.loops]
        Q = aligned(ls)
        w, h = Q.max(0)
        items.append((max(w, h), w * h, w, h, ls, Q))
    items.sort(key=lambda it: (-it[0], -it[1]))
    if os.environ.get("T004_ATLAS_DEBUG"):
        print("ATLAS_DEBUG free_cells", int((~occ).sum()), "of", m * m, "s", round(s, 2), "uv_area_texels", round(auv * s * s),
              "bbox_area_cells", sum(-(-int(math.ceil(it[2] + VINE_GAP)) // CELL) * -(-int(math.ceil(it[3] + VINE_GAP)) // CELL) for it in items),
              "top", [(round(it[2]), round(it[3])) for it in items[:12]])
    for n_placed, (big, _, w, h, ls, Q) in enumerate(items):
        best = None
        sat = np.zeros((m + 1, m + 1), dtype=np.int32)
        sat[1:, 1:] = occ.astype(np.int32).cumsum(0).cumsum(1)
        for rot in (False, True):
            ww, hh = (h, w) if rot else (w, h)
            cw, ch = -(-int(math.ceil(ww + VINE_GAP)) // CELL), -(-int(math.ceil(hh + VINE_GAP)) // CELL)
            box = sat[ch:, cw:] - sat[:-ch, cw:] - sat[ch:, :-cw] + sat[:-ch, :-cw]
            free = np.argwhere(box == 0)
            if len(free) and (best is None or tuple(free[0]) < best[0]):
                best = (tuple(free[0]), rot, cw, ch)
        if best is None:
            raise SystemExit("vine piece %.0f x %.0f texels does not fit the free atlas space (%d of %d placed)"
                             % (w, h, n_placed, len(items)))
        (cy, cx), rot, cw, ch = best
        occ[cy:cy + ch, cx:cx + cw] = True
        ox, oy = cx * CELL + VINE_GAP / 2, cy * CELL + VINE_GAP / 2
        for l, (x, y) in zip(ls, Q):
            if rot:
                x, y = h - y, x                                        # turn 90 degrees, keep in the box
            l[uvl].uv = ((ox + x) / ATLAS, (oy + y) / ATLAS)
    bm.to_mesh(o.data)
    bm.free()
    return {"islands": len(isl), "pieces": len(items), "texels_per_m_2048": VINE_DENSITY, "free_clear_texels": FREE_CLEAR,
            "gap_texels": VINE_GAP, "free_cells_left_share": round(float(1 - occ.mean()), 4)}


ATLAS_INFO = {"canvas_and_pole_uvs": "T003's, from tent_t003.glb sha256 " + T003_SHA, "vine": pack_vine(vine_ob)}
print("ATLAS", ATLAS_INFO)

# ---- T005 canvas swap. The T005 canvas takes T004's Paint UVs. Every sheet but the door flap has T004's grid and
# T004's build tags, so each T005 polygon gets the UVs of the T004 polygon with the same tags, loop by loop. The
# door flap has more columns (the roll), so its UVs come from T004's flap: a vertex in row j at T004-equivalent
# width fraction s (flap5_s) takes T004's flap UV at (s, j) on the same face of the cloth, interpolated between
# T004's columns; the four rim strips (top, hem, left edge, inner edge) take T004's rim UVs the same way along
# their edge. So the flap stays inside T004's flap islands, compressed across its width where the roll adds cloth.
FLAP_CALL, FLAP4_NU = 2, 26


def flap_vertices(o, tg, nu, nv):
    """flap polygons of o split into shell polygons (with their shell) and rim polygons, and each flap vertex's
    shell and grid (i, j) from the UVMap; shell 1 is the solidify copy (source indices past the sheet's grid)"""
    n0 = (nu + 1) * (nv + 1)
    uvm = o.data.uv_layers["UVMap"].data
    grid, shells, rims = {}, [], []
    for p in o.data.polygons:
        if tg[p.vertices[0]] // TAG != FLAP_CALL:
            continue
        sh = [int(tg[v] % TAG >= n0) for v in p.vertices]
        if len(set(sh)) == 1:
            shells.append((p, sh[0]))
            for li, v in zip(p.loop_indices, p.vertices):
                u, w = uvm[li].uv
                g = (sh[0], round((u - 0.02) / 0.71 * nu), round((w - 0.02) / 0.96 * nv))
                assert grid.setdefault(v, g) == g, "flap grid"
        else:
            rims.append(p)
    assert len(shells) == 2 * nu * nv, (len(shells), nu, nv)
    assert len(rims) == 2 * (nu + nv), (len(rims), nu, nv)
    return grid, shells, rims


def rim_side(p, grid, nu, nv):
    g = {grid[v][1:] for v in p.vertices}
    for name, ok in (("top", all(j == 0 for i, j in g)), ("hem", all(j == nv for i, j in g)),
                     ("left", all(i == 0 for i, j in g)), ("inner", all(i == nu for i, j in g))):
        if ok:
            return name
    raise AssertionError("rim polygon off the flap's border")


def transfer_canvas5_uvs(src, dst):
    ts, td = tags(src), tags(dst)
    assert len(np.unique(ts)) == len(ts) and len(np.unique(td)) == len(td), "build tags not unique"
    same = lambda a: {int(x) for x in a if x // TAG != FLAP_CALL}
    assert same(ts) == same(td), "T004 and T005 canvas sheets differ in their grids"
    us, ud = src.data.uv_layers["Paint"].data, dst.data.uv_layers["Paint"].data
    by_tags = {}
    for p in src.data.polygons:
        if ts[p.vertices[0]] // TAG != FLAP_CALL:
            by_tags[frozenset(int(ts[v]) for v in p.vertices)] = p
    n_same = 0
    for p in dst.data.polygons:
        if td[p.vertices[0]] // TAG == FLAP_CALL:
            continue
        sp = by_tags[frozenset(int(td[v]) for v in p.vertices)]
        uv_of = {int(ts[v]): tuple(us[li].uv) for li, v in zip(sp.loop_indices, sp.vertices)}
        for li, v in zip(p.loop_indices, p.vertices):
            ud[li].uv = uv_of[int(td[v])]
        n_same += 1
    # door flap
    g4, sh4, rim4 = flap_vertices(src, ts, FLAP4_NU, FLAP5_NV)
    g5, sh5, rim5 = flap_vertices(dst, td, FLAP5_NU, FLAP5_NV)
    table = {}                                              # (shell, i, j) -> T004 Paint UV (one island per shell)
    for p, s in sh4:
        for li, v in zip(p.loop_indices, p.vertices):
            uv = tuple(us[li].uv)
            assert table.setdefault(g4[v], uv) == uv, "T004 flap shell is not one island"

    def shell_uv(s, i5, j):
        x = flap5_s(i5 / FLAP5_NU, j / FLAP5_NV) * FLAP4_NU
        i0 = min(FLAP4_NU - 1, int(math.floor(x)))
        f = x - i0
        a, b = table[(s, i0, j)], table[(s, i0 + 1, j)]
        return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
    for p, s in sh5:
        for li, v in zip(p.loop_indices, p.vertices):
            ud[li].uv = shell_uv(*g5[v])
    rims = {}                                               # per side: T004 rim faces as (p0, p1, {(shell, param): uv})

    def param(g, side, nu):
        return (g[1] / nu) if side in ("top", "hem") else g[2]
    for p in rim4:
        side = rim_side(p, g4, FLAP4_NU, FLAP5_NV)
        d = {}
        for li, v in zip(p.loop_indices, p.vertices):
            d[(g4[v][0], param(g4[v], side, FLAP4_NU))] = tuple(us[li].uv)
        ps = sorted({k[1] for k in d})
        assert len(ps) == 2 and len(d) == 4
        rims.setdefault(side, []).append((ps[0], ps[1], d))
    for p in rim5:
        side = rim_side(p, g5, FLAP5_NU, FLAP5_NV)
        pr = []
        for v in p.vertices:
            s, i, j = g5[v]
            pr.append((s, flap5_s(i / FLAP5_NU, j / FLAP5_NV) if side in ("top", "hem") else j))
        mid = 0.5 * (min(x for _, x in pr) + max(x for _, x in pr))
        p0, p1, d = min(rims[side], key=lambda r: 0.0 if r[0] <= mid <= r[1] else min(abs(mid - r[0]), abs(mid - r[1])))
        for li, (s, x) in zip(p.loop_indices, pr):
            f = (x - p0) / (p1 - p0)
            a, b = d[(s, p0)], d[(s, p1)]
            ud[li].uv = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
    return {"polygons_by_tag": n_same, "flap_shell_polygons": len(sh5), "flap_rim_polygons": len(rim5),
            "t004_flap_columns": FLAP4_NU, "t005_flap_columns": FLAP5_NU, "rows": FLAP5_NV}


CANVAS_UV_INFO = transfer_canvas5_uvs(objs[0], canvas5_ob)
print("CANVAS5_UVS", CANVAS_UV_INFO)
canvas_swap()
ATLAS_INFO["canvas_uvs_t005"] = ("T004's (T003's) per polygon by build tag; door flap interpolated from T004's flap", CANVAS_UV_INFO)

bpy.ops.object.select_all(action="DESELECT")             # the bakes below take every part, as T003 left them selected
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]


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
if os.environ.get("T005_UV_ONLY"):         # UV check only: the .blend before any bake (not a delivery)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "tent_t005_uv.blend"), compress=True)
    sys.exit(0)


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
img_n = new_img("tent_t005_normal", NPAINT, float_buf=False)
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
# T003: object-space position (+2 so texels no face covers stay distinguishable), for the interior mask and leaf noise
for key, m in MAT.items():
    nt = m.node_tree
    geo = [n for n in nt.nodes if n.type == "NEW_GEOMETRY"][-1]
    add = nt.nodes.new("ShaderNodeVectorMath")
    add.operation = "ADD"
    add.inputs[1].default_value = (2.0, 2.0, 2.0)
    nt.links.new(geo.outputs["Position"], add.inputs[0])
    em = [n for n in nt.nodes if n.type == "EMISSION"][-1]
    nt.links.new(add.outputs[0], em.inputs["Color"])
pos = bake("EMIT", new_img("bake_pos", PAINT), samples=1) - 2.0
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
alb_lin, ao, ao_big, nobj, eh, pos = (dilate(x, COV, DIL) for x in (alb_lin, ao, ao_big, nobj, eh, pos))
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
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import t003_paint
PASSES = {"alb_lin": alb_lin, "ao": ao, "ao_big": ao_big, "nobj": nobj, "point": point, "zpos": zpos, "mid": mid,
          "pos": pos, "COV": COV}
DIMS = {"YC": YC, "DEP": DEP, "TP": (TP.x, TP.y), "HP": (HP.x, HP.y), "NT": (N_T.x, N_T.y), "CZ": CZ,
        "RIDGE_Z": RIDGE_Z, "GS_X": 0.70 + DX, "GS_Y": 0.76}
if os.environ.get("T003_DUMP"):
    np.savez(os.path.join(OUT, "passes.npz"), **PASSES)
    json.dump(DIMS, open(os.path.join(OUT, "dims.json"), "w"))
paint, paint_info = t003_paint.paint(PASSES, DIMS)
print("PAINT_INFO", json.dumps(paint_info))
# ---- T005 composite. The bakes and paint above ran on T005's geometry. The canvas's own texels (texels its faces
# cover and the 8-ring margin grown from them where no other part's texels or margin are nearer) take T005's paint
# and normal map; every other texel is T004's, copied from the delivered tent_t004.glb, so the poles, lashings,
# vine and flowers keep T004's paint and normal map exactly. Coverage comes from Cycles: an emit bake of the canvas
# alone and of all three parts, at 2048 and at 1024.
T004_GLB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tent_t004", "tent_t004.glb")
T004_SHA = "de891578fe90a50dc231199bae8d1a21597044eea2270f0e9699adb304798ff1"


def t004_images():
    raw = open(T004_GLB, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == T004_SHA, "tent_t004.glb is not the delivered T004"
    clen = struct.unpack_from("<I", raw, 12)[0]
    gj = json.loads(raw[20:20 + clen])
    binc = raw[20 + clen + 8:]
    out = {}
    for im in gj["images"]:
        bv = gj["bufferViews"][im["bufferView"]]
        path = os.path.join(OUT, "_t004_%s.png" % im["name"])
        with open(path, "wb") as fh:
            fh.write(binc[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]])
        img = bpy.data.images.load(path)
        img.colorspace_settings.name = "Non-Color" if "normal" in im["name"] else "sRGB"
        a = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)[..., :3]
        out[im["name"]] = a
        bpy.data.images.remove(img)
        os.remove(path)
    return out


def emit_coverage(objects, size):
    """texels Cycles covers with these objects' faces (emit bake of position + 2, z channel)"""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    for key, m in MAT.items():
        nt = m.node_tree
        nt.links.new([n for n in nt.nodes if n.type == "EMISSION"][-1].outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    img = new_img("bake_cov_%d" % size, size)
    cov = bake("EMIT", img, samples=1)[..., 2] > 1.0
    bpy.data.images.remove(img)
    for key, m in MAT.items():
        nt = m.node_tree
        nt.links.new(saved[key][0], nt.nodes["Material Output"].inputs["Surface"])
    return cov


def own_texels(cov_c, cov_all, rings):
    """canvas texels plus margin rings reached from canvas texels only (a ring texel next to any other part's texel
    or margin stays the other part's)"""
    lab = np.zeros(cov_c.shape, dtype=np.int8)
    lab[cov_all] = 2
    lab[cov_c] = 1
    for _ in range(rings):
        nc = np.zeros(cov_c.shape, dtype=bool)
        no = np.zeros(cov_c.shape, dtype=bool)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nc |= np.roll(lab == 1, (dy, dx), (0, 1))
            no |= np.roll(lab == 2, (dy, dx), (0, 1))
        free = lab == 0
        lab[free & no] = 2
        lab[free & nc & ~no] = 1
    return lab == 1


IM4 = t004_images()
COV_C2 = emit_coverage([objs[0]], PAINT)
COV_C1 = emit_coverage([objs[0]], NPAINT)
COV_A1 = emit_coverage(objs, NPAINT)
assert not (COV_C2 & ~COV).any() and not (COV_C1 & ~COV_A1).any()
OWN2 = own_texels(COV_C2, COV, DIL)
OWN1 = own_texels(COV_C1, COV_A1, DIL)
alb4 = IM4["tent_t004_albedo"].astype(np.float64)
nrm4 = IM4["tent_t004_normal"].astype(np.float64)
COMPOSITE_INFO = {"t004_glb_sha256": T004_SHA, "canvas_texels_2048": int(COV_C2.sum()),
                  "t005_texels_2048": int(OWN2.sum()), "t005_texels_1024": int(OWN1.sum()),
                  "t004_texels_2048": int((~OWN2).sum()), "t004_texels_1024": int((~OWN1).sum())}
paint = np.where(OWN2[..., None], paint, alb4)
nt_tan = np.where(OWN1[..., None], nt_tan, nrm4)
img_n.pixels.foreach_set(np.concatenate([nt_tan, np.ones(nt_tan.shape[:2] + (1,))], axis=2).astype(np.float32).ravel())
img_n.update()
print("COMPOSITE", COMPOSITE_INFO)

img_p = bpy.data.images.new("tent_t005_albedo", PAINT, PAINT, alpha=False)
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
    o.data.attributes.remove(o.data.attributes["tag"])
    o.data.uv_layers["Paint"].active_render = True
for im in list(bpy.data.images):
    if im not in (img_p, img_n):
        bpy.data.images.remove(im)
scene.world = None

bpy.ops.object.select_all(action="DESELECT")
for o in [root] + objs:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "tent_t005.glb"), export_format="GLB", use_selection=True,
                          export_apply=True, export_yup=True, export_cameras=False, export_lights=False,
                          export_animations=False, export_extras=False, export_materials="EXPORT",
                          export_texcoords=True, export_normals=True, export_tangents=True, export_colors=False,
                          export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "tent_t005.blend"), compress=True)

tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
info = {"version": "T005", "seed": SEED,
        "parts": {o.name: {"tris": tri(o), "materials": [m.name for m in o.data.materials]} for o in objs},
        "total_tris": sum(tri(o) for o in objs),
        "bounds_blender": {"min": [round(c, 4) for c in mn], "max": [round(c, 4) for c in mx],
                           "size": [round(c, 4) for c in (mx - mn)]},
        "review_size_m": "REVIEW mesh; exact bounds above, no collider implied",
        "ridge_z": round(RIDGE_Z, 4), "cross_z": CROSS_Z, "foot_x": FOOT_X, "hem_x": HEM_X,
        "paint_atlas_cross_part_overlap_px_1024": UV_OVERLAP,
        "vine": VINE_STATS, "atlas": ATLAS_INFO, "paint": paint_info, "composite": COMPOSITE_INFO,
        "canvas_t005": {"roof": {str(k): v for k, v in ROOF5.items()}, "vine_blend_m": [VINE_NEAR, VINE_FAR],
                        "back_wall_clearance_m": BACK_CLR, "flap_folds": FLAP5_FOLDS,
                        "flap_grid": [FLAP5_NU, FLAP5_FLAT, FLAP5_NV]}, "paint_dims": {k: (list(v) if isinstance(v, tuple) else v) for k, v in DIMS.items()}}
# T005 keeps T004's bounds (x -1.0731..1.1452, y -1.1135..1.1121, z 0..1.5571): only the canvas changes, inside them
T004_MIN, T004_MAX = (-1.0731, -1.1135, 0.0), (1.1452, 1.1121, 1.5571)
assert all(mn[i] >= T004_MIN[i] - 1e-4 and mx[i] <= T004_MAX[i] + 1e-4 for i in range(3)), ("outside T004 bounds", mn, mx)
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, "tent_t005_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
