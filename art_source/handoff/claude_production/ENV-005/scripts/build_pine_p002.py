"""ENV-005 pine P002 builder (Fable). Answers Codex c33c2ec ("ENV-005 pine P002, whole-tree silhouette refinement"):
one coherent pass on P001 (build_pine_p001.py, kept unchanged), then native review.

Same guide (5.5 m high, 2.4 x 2.4 m), grounded pivot, trunk and root flare, leader, atlas method and bake as P001.
Changed, from Codex's native E025 review:
1. Seven PRIMARY branch masses of unequal widths, heights and azimuths replace P001's nine tight shelves. Each bough
   rises a little off the trunk and arcs down to its outer edge (droop 0.42 to 0.62 of its reach per tier, less on the
   lowest masses so the trunk base stays visible, varied per bough), is thick near the trunk to hide the trunk neck, and is wide enough that neighbours overlap irregularly.
   Short filler boughs between masses cover the trunk at the low view.
2. Lobes: three or four groups round each rim, one to three lobes per group, unequal length (0.16 to 0.32 of the
   reach, times a group scale of 0.75 to 1.25, at most 0.26 m long) and girth; sometimes one separated longer tip hangs below; one or two
   lumps on top. No rows of same-size ovals.
3. Colour: richer green lit tops (#5E9F55) and deeper teal recesses (#0F2F2A), tips slightly darker and more saturated,
   foliage specular 0.30 to 0.18 and roughness 0.70 to 0.80. No global darkening, no noise.

  blender -b --factory-startup --python-exit-code 1 -P build_pine_p002.py -- <out_dir> [seed]
  blender -t 1 -b <out_dir>/pine_p002.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/pine_p002.glb

Blender Z-up metres, pivot at the trunk centre on the ground, front towards -Y = Godot +Z:
  ENV005_Pine_P002            identity root empty
    ENV005_Pine_P002_Trunk    trunk with root flare                                  pine_bark
    ENV005_Pine_P002_Crown    all boughs (palms, lobes) and the leader tip           pine_foliage
Deterministic: same seed gives the same GLB.
"""
import bpy, bmesh, math, random, sys, os, json
import numpy as np
from mathutils import Vector, Matrix, noise

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
SEED = int(argv[1]) if len(argv) > 1 else 11
os.makedirs(OUT, exist_ok=True)
rng = random.Random(SEED)
NAME = "ENV005_Pine_P002"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"

# ---------------------------------------------------------------- dimensions (metres)
HEIGHT = 5.50        # leader tip
R_BASE = 1.06        # crown radius at the lowest primary mass (tip reach; P002 keeps the 2.4 m envelope)
R_TOP = 0.36
TRUNK_R0 = 0.17      # trunk radius just above the flare
TRUNK_TOP = 4.75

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
    return (g[y0][:, x0] * (1 - fx) * (1 - fy) + g[y0][:, x1] * fx * (1 - fy) + g[y1][:, x0] * (1 - fx) * fy
            + g[y1][:, x1] * fx * fy)


def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def uvgrid(H, W):
    v = (np.arange(H)[:, None] + 0.5) / H * np.ones((1, W))
    u = (np.arange(W)[None, :] + 0.5) / W * np.ones((H, 1))
    return u, v


# Foliage atlas: u < 0.30 palms (body teal); 0.32..0.98 four finger bands of slightly different tint, v = 0 at the
# finger root to 1 at the tip (root body teal to a lighter green tip). Lumpy, low-contrast relief, no stripes.
FOL_BODY = "2E6650"
FOL_TIPS = ["3F8159", "3B7C57", "45875A", "387654"]   # teal-green, sampled towards the reference tree
BANDS = [(0.32 + 0.165 * b, 0.32 + 0.165 * b + 0.155) for b in range(4)]


def foliage_maps():
    H = W = 1024
    u, v = uvgrid(H, W)
    lump = vnoise((H, W), (48, 48), 81)
    broad = vnoise((H, W), (6, 6), 82)
    body = hexrgb(FOL_BODY) * (0.96 + 0.06 * (lump - 0.5) + 0.06 * (broad - 0.5))[..., None]
    alb = body.copy()
    for b, (u0, u1) in enumerate(BANDS):
        sel = (u >= u0) & (u < u1)
        t = np.clip(v, 0, 1) ** 1.6
        col = hexrgb(FOL_BODY) * (1 - t[..., None]) + hexrgb(FOL_TIPS[b]) * t[..., None]
        col = col * (0.96 + 0.06 * (lump - 0.5))[..., None]
        alb = np.where(sel[..., None], col, alb)
    hgt = 0.18 * lump + 0.10 * broad
    return alb, hgt


# Bark atlas: u round the trunk, v along it (1.2 m per tile). Vertical grooves, warm reddish-brown plates.
def bark_maps():
    H = W = 1024
    u, v = uvgrid(H, W)
    groove = vnoise((H, W), (5, 36), 91)
    fis = np.clip((0.34 - groove) / 0.14, 0, 1)
    plate = vnoise((H, W), (10, 14), 92)
    t = np.clip(0.18 + 0.30 * plate + 0.55 * fis, 0, 1)[..., None]
    alb = hexrgb("7A4A2C") * (1 - t) + hexrgb("44281A") * t
    alb = alb * (0.97 + 0.06 * vnoise((H, W), (40, 60), 93)[..., None])
    hgt = -0.9 * fis + 0.15 * plate
    return alb, hgt


def normal_from_height(hgt, strength):
    gy, gx = np.gradient(hgt)
    n = np.stack([-gx * strength, -gy * strength, np.ones_like(hgt)], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


def to_image(name, arr, non_color=False):
    """Byte image; sRGB colours stored exactly as given."""
    h, w = arr.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=False)
    if non_color:
        img.colorspace_settings.name = "Non-Color"
    rgba = np.concatenate([np.clip(arr, 0, 1), np.ones((h, w, 1))], axis=2).astype(np.float32)
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.pack()
    return img


f_alb, f_h = foliage_maps()
b_alb, b_h = bark_maps()
IMGS = {"foliage": (to_image("pine_foliage_albedo", f_alb), to_image("pine_foliage_normal", normal_from_height(f_h, 1.2), True)),
        "bark": (to_image("pine_bark_albedo", b_alb), to_image("pine_bark_normal", normal_from_height(b_h, 2.0), True))}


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


MAT = {"foliage": make_mat("pine_foliage", *IMGS["foliage"], 0.70, 0.30),
       "bark": make_mat("pine_bark", *IMGS["bark"], 0.85, 0.15)}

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


def sweep(pname, mat, pts, ra, rb, nside, uvfn, up=Vector((0, 0, 1)), caps=(True, True), bump=0.0, seed=0):
    """Closed sweep along pts with an elliptical section: half-width ra[i] across, half-thickness rb[i] along the
    'up' side of the path. uvfn(s, k) -> (u, v), s in [0, 1] along, k in [0, 1] round. Caps are rounded (two
    shrinking rings, then a point)."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    n = len(pts)
    tans = [(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(n)]
    Ns, Bs = [], []
    for t in tans:
        nn = up - t * up.dot(t)
        if nn.length < 1e-5:
            nn = Vector((1, 0, 0)) - t * t.x
        nn.normalize()
        Ns.append(nn)
        Bs.append(t.cross(nn))
    L = [0.0]
    for i in range(1, n):
        L.append(L[-1] + (pts[i] - pts[i - 1]).length)
    tot = max(L[-1], 1e-6)
    c0 = 0.08 if caps[0] else 0.0          # share of the along-parameter given to each rounded cap, so every cap
    c1 = 0.08 if caps[1] else 0.0          # has a real strip of UV (unique texels for the painted bake)
    sp = lambda x: c0 + (1 - c0 - c1) * x
    off = Vector((seed * 1.37, seed * 0.71, seed * 2.03))
    rings = []
    for i, p in enumerate(pts):
        ring = []
        for k in range(nside + 1):
            th = 2 * math.pi * k / nside
            f = 1 + bump * noise.noise(Vector((L[i] * 6.0, math.cos(th), math.sin(th))) + off)
            ring.append(bm.verts.new(p + (Bs[i] * math.cos(th) * ra[i] + Ns[i] * math.sin(th) * rb[i]) * f))
        rings.append(ring)
    for i in range(n - 1):
        for k in range(nside):
            q = (rings[i][k], rings[i][k + 1], rings[i + 1][k + 1], rings[i + 1][k])
            fc = bm.faces.new(q)
            fc.smooth = True
            for lp, (si, kk) in zip(fc.loops, ((i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k))):
                lp[uvl].uv = uvfn(sp(L[si] / tot), kk / nside)
    for end, do in ((0, caps[0]), (n - 1, caps[1])):
        if not do:
            continue
        sgn = -1 if end == 0 else 1
        t, N, B, p = tans[end], Ns[end], Bs[end], pts[end]
        a0, b0 = ra[end], rb[end]
        r0 = max(a0, b0)
        prev = rings[end]
        s_end = sp(L[end] / tot)
        cw = c0 if end == 0 else c1
        for ci, (dz, rf) in enumerate(((0.45, 0.80), (0.80, 0.45))):
            ring = [bm.verts.new(p + t * sgn * dz * r0 * 0.9 + (B * math.cos(2 * math.pi * k / nside) * a0 +
                                                               N * math.sin(2 * math.pi * k / nside) * b0) * rf)
                    for k in range(nside + 1)]
            sa = s_end + sgn * cw * ci / 3
            sb = s_end + sgn * cw * (ci + 1) / 3
            for k in range(nside):
                if end:
                    q, uvq = (prev[k], prev[k + 1], ring[k + 1], ring[k]), ((sa, k), (sa, k + 1), (sb, k + 1), (sb, k))
                else:
                    q, uvq = (prev[k + 1], prev[k], ring[k], ring[k + 1]), ((sa, k + 1), (sa, k), (sb, k), (sb, k + 1))
                fc = bm.faces.new(q)
                fc.smooth = True
                for lp, (ss_, kk) in zip(fc.loops, uvq):
                    lp[uvl].uv = uvfn(ss_, kk / nside)
            prev = ring
        c = bm.verts.new(p + t * sgn * 0.95 * r0 * 0.9)
        sa, sb = s_end + sgn * cw * 2 / 3, s_end + sgn * cw
        for k in range(nside):
            if end:
                q, uvq = (prev[k], prev[k + 1], c), ((sa, k), (sa, k + 1), (sb, k + 0.5))
            else:
                q, uvq = (prev[k + 1], prev[k], c), ((sa, k + 1), (sa, k), (sb, k + 0.5))
            fc = bm.faces.new(q)
            fc.smooth = True
            for lp, (ss_, kk) in zip(fc.loops, uvq):
                lp[uvl].uv = uvfn(ss_, kk / nside)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    merge(pname, bm, mat, uvl)
    bm.free()


def smooth01(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- trunk (with root flare and leader stem)
def trunk_r(z):
    """Trunk radius at height z (no flare)."""
    return TRUNK_R0 * (1 - 0.80 * min(1.0, z / TRUNK_TOP)) + 0.012


BUTT = [(rng.uniform(0, 2 * math.pi), rng.uniform(0.7, 1.2)) for _ in range(5)]


def build_trunk():
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    nside = 18
    zs = [-0.02, 0.0, 0.04, 0.09, 0.15, 0.23, 0.33, 0.46, 0.62, 0.82, 1.05, 1.4, 1.9, 2.5, 3.1, 3.7, 4.3, 4.8, TRUNK_TOP]
    rings = []
    for z in zs:
        ring = []
        zc = max(0.0, z)
        lean = Vector((0.015 * math.sin(zc * 0.9), -0.010 * math.sin(zc * 0.7), 0.0)) * zc
        for k in range(nside + 1):
            th = 2 * math.pi * k / nside
            r = trunk_r(zc) * (1 + 0.55 * math.exp(-zc / 0.16))
            for ang, s in BUTT:
                d = math.cos(th - ang)
                r += 0.10 * s * max(0.0, d) ** 6 * math.exp(-zc / 0.22)
            r *= 1 + 0.03 * noise.noise(Vector((math.cos(th) * 2, math.sin(th) * 2, zc * 3)))
            ring.append(bm.verts.new(Vector((math.cos(th) * r, math.sin(th) * r, z)) + lean))
        rings.append((ring, zc))
    for i in range(len(rings) - 1):
        for k in range(nside):
            q = (rings[i][0][k], rings[i][0][k + 1], rings[i + 1][0][k + 1], rings[i + 1][0][k])
            f = bm.faces.new(q)
            f.smooth = True
            for lp, (ii, kk) in zip(f.loops, ((i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k))):
                lp[uvl].uv = (kk / nside, rings[ii][1] / 1.2)
    top = rings[-1][0]
    c = bm.verts.new(sum((v.co for v in top[:-1]), Vector()) / nside + Vector((0, 0, 0.02)))
    for k in range(nside):
        f = bm.faces.new((top[k], top[k + 1], c))
        f.smooth = True
        for lp in f.loops:
            lp[uvl].uv = (0.5, TRUNK_TOP / 1.2)
    bot = rings[0][0]
    cb = bm.verts.new(Vector((0, 0, -0.02)))
    for k in range(nside):
        f = bm.faces.new((bot[k + 1], bot[k], cb))
        for lp in f.loops:
            lp[uvl].uv = (0.5, 0.0)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    merge("Trunk", bm, "bark", uvl)
    bm.free()


build_trunk()


def trunk_axis(z):
    return Vector((0.015 * math.sin(z * 0.9) * z, -0.010 * math.sin(z * 0.7) * z, z))


# ---------------------------------------------------------------- sprays
PALM_UV = lambda s, k: (0.02 + 0.26 * k, 0.02 + 0.96 * s)


def finger_uv(band):
    u0, u1 = BANDS[band]
    return lambda s, k: (u0 + 0.005 + (u1 - u0 - 0.01) * k, 0.02 + 0.96 * s)


def bough(base, az, L, seed, droop, n_groups, top_lumps, filler=False):
    """P002: one drooping bough towards azimuth az, reach about L. A broad connected palm rises a little off the trunk
    and arcs down to its outer edge (thick near the trunk, so it hides the trunk neck); grouped lobes of unequal length
    and girth hang round the rim; sometimes one separated longer tip hangs below; one or two lumps lie on top."""
    sr = random.Random(seed)
    d = Vector((math.cos(az), math.sin(az), 0.0))
    side = Vector((-math.sin(az), math.cos(az), 0.0))
    up = Vector((0, 0, 1))
    rise = sr.uniform(0.06, 0.14)
    W = L * sr.uniform(0.78, 0.95)
    T = L * sr.uniform(0.15, 0.19)

    def axis(s):
        return base + d * (s * L) + up * (L * (rise * s - droop * s * s))

    def tangent(s):
        return (d * L + up * (L * (rise - 2 * droop * s))).normalized()

    PR = 0.84
    npts = 10
    ss = [PR * i / (npts - 1) for i in range(npts)]
    pts = [axis(s) for s in ss]
    ra = [W * 0.5 * max(0.22, math.sin(math.pi * min(1.0, 0.12 + s / PR * 0.88)) ** 0.5) for s in ss]
    rb = [T * 0.5 * max(0.40, 1.0 - 0.45 * s / PR) for s in ss]
    sweep("Crown", "foliage", pts, ra, rb, 10, PALM_UV, up=up, bump=0.06, seed=seed)

    fuv = finger_uv(sr.randrange(4))

    def lobe(alpha, s_root, Lf, R0, hang, lift, fseed, rf=0.30):
        tg = tangent(s_root)
        hl = math.hypot(tg.x, tg.y)
        dirf = ((d * math.cos(alpha) + side * math.sin(alpha)) * hl + up * tg.z).normalized()
        root = axis(s_root) + side * (math.sin(alpha) * W * rf) + up * lift
        wob = random.Random(fseed).uniform(-1, 1)
        fp, fa, fb = [], [], []
        for i in range(6):
            t = i / 5
            p = root + dirf * (t * Lf) - up * (hang * Lf * t * t) + side * (0.05 * Lf * math.sin(math.pi * t) * wob)
            r = R0 * (1 - 0.30 * t) * (0.92 + 0.16 * math.sin(math.pi * min(1.0, t * 1.3)))
            fp.append(p)
            fa.append(r)
            fb.append(r * 0.80)
        sweep("Crown", "foliage", fp, fa, fb, 6, fuv, up=up, caps=(False, True), bump=0.05, seed=fseed)

    span = math.radians(sr.uniform(70, 85))
    fs = seed * 41
    for gi in range(n_groups):                      # grouped, unequal lobes round the rim
        ac = -span + 2 * span * (gi + 0.5) / n_groups + math.radians(sr.uniform(-8, 8))
        n_l = sr.choice((1, 2, 2, 3, 3))
        gs = sr.uniform(0.75, 1.25)
        for li in range(n_l):
            a = ac + math.radians((li - (n_l - 1) / 2) * sr.uniform(9, 15))
            c = min(1.0, abs(a) / span)
            lobe(a, PR * sr.uniform(0.80, 0.92) - 0.10 * c, min(0.26, L * sr.uniform(0.16, 0.30) * gs * (1 - 0.25 * c)),
                 min(0.11, max(0.036, L * sr.uniform(0.085, 0.135))) * gs ** 0.5, sr.uniform(0.25, 0.45), 0.0, fs)
            fs += 1
    if not filler and sr.random() < 0.40:          # an occasional separated hanging tip
        lobe(sr.uniform(-0.6, 0.6) * span, PR * 0.88, min(0.30, L * sr.uniform(0.28, 0.36)), max(0.036, min(0.10, L * 0.11)),
             sr.uniform(0.40, 0.58), 0.0, fs)
        fs += 1
    for _ in range(top_lumps):                      # lumps lying on the palm's upper surface
        lobe(math.radians(sr.uniform(-35, 35)), sr.uniform(0.30, 0.60), L * sr.uniform(0.16, 0.26),
             max(0.034, L * sr.uniform(0.09, 0.12)), sr.uniform(0.15, 0.30), T * 0.55, fs, rf=0.15)
        fs += 1


GOLD = math.radians(137.5)
TIER_H = (1.48, 2.04, 2.58, 3.08, 3.56, 4.00, 4.42)    # seven primary masses (jittered below)
whorls = [h + (rng.uniform(-0.07, 0.07) if 0 < i < len(TIER_H) - 1 else 0.0) for i, h in enumerate(TIER_H)]
az0 = rng.uniform(0, 2 * math.pi)
sid = 1000
for i, h in enumerate(whorls):
    f = (h - whorls[0]) / (whorls[-1] - whorls[0])
    R = (R_TOP + (R_BASE - R_TOP) * (1 - f) ** 0.9) * rng.uniform(0.90, 1.10)   # unequal tier widths
    n = max(6, round(8 - 2 * f + rng.uniform(-0.5, 0.5)))
    tdroop = rng.uniform(0.42, 0.62) * (0.68 + 0.32 * min(1.0, f * 2.5))   # lowest masses droop less: trunk base stays visible
    az0 += GOLD
    for j in range(n):
        az = az0 + 2 * math.pi * j / n + math.radians(rng.uniform(-18, 18))
        hh = h + rng.uniform(-0.10, 0.10)
        tr = trunk_r(hh)
        Lr = (R - tr) / 0.95 * rng.uniform(0.80, 1.04)
        base = trunk_axis(hh) + Vector((math.cos(az), math.sin(az), 0)) * (tr * 0.6)
        bough(base, az, Lr, sid, tdroop * rng.uniform(0.85, 1.15), 4 if Lr > 0.55 else 3, 2 if Lr > 0.5 else 1)
        sid += 1
    if i < len(whorls) - 1:                  # short filler boughs between masses: cover the trunk neck, dark depth
        hm = h + 0.55 * (whorls[i + 1] - h)
        fm = (hm - whorls[0]) / (whorls[-1] - whorls[0])
        Rm = R_TOP + (R_BASE - R_TOP) * (1 - fm) ** 0.9
        for j in range(4):
            az = az0 + GOLD * 0.5 + 2 * math.pi * j / 4 + math.radians(rng.uniform(-20, 20))
            tr = trunk_r(hm)
            Lr = (Rm - tr) * rng.uniform(0.50, 0.66)
            bough(trunk_axis(hm) + Vector((math.cos(az), math.sin(az), 0)) * (tr * 0.6), az, Lr, sid,
                  rng.uniform(0.30, 0.42), 2, 1, filler=True)
            sid += 1

# two small rings of short boughs round the leader, so the top ends in a tuft rather than a bare spike
for zr, Lr, nr in ((4.80, 0.36, 5), (5.06, 0.25, 4)):
    az0 += GOLD
    for j in range(nr):
        az = az0 + 2 * math.pi * j / nr + math.radians(rng.uniform(-14, 14))
        bough(trunk_axis(zr) + Vector((math.cos(az), math.sin(az), 0)) * 0.03, az, Lr, sid, rng.uniform(0.30, 0.45), 2, 1)
        sid += 1

# leader: a short upright stem of foliage to the tip, with three small fingers round it
lt = [trunk_axis(TRUNK_TOP - 0.30), trunk_axis(5.15), Vector((0.01, -0.005, HEIGHT - 0.04))]
pts = [lt[0].lerp(lt[1], t) for t in (0.0, 0.5)] + [lt[1].lerp(lt[2], t) for t in (0.0, 0.35, 0.7, 1.0)][1:]
rad = [0.075, 0.07, 0.06, 0.045, 0.030]
sweep("Crown", "foliage", pts, rad, rad, 8, finger_uv(0), up=Vector((1, 0, 0)), caps=(True, True), bump=0.05, seed=7)
for j in range(3):
    az = az0 + 2 * math.pi * j / 3
    d = Vector((math.cos(az), math.sin(az), 0))
    b0 = trunk_axis(5.12) + d * 0.04
    fp = [b0 + d * (0.16 * t) + Vector((0, 0, 0.10 * t - 0.10 * t * t)) for t in (0, 0.25, 0.5, 0.75, 1.0)]
    ra = [0.050 * (1 - 0.3 * t) for t in (0, 0.25, 0.5, 0.75, 1.0)]
    sweep("Crown", "foliage", fp, ra, [r * 0.8 for r in ra], 6, finger_uv(1), caps=(False, True), seed=60 + j)

# ---------------------------------------------------------------- build objects
root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
objs = []
for pname in ("Trunk", "Crown"):
    bm, mats = PARTS[pname]
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    for v in bm.verts:              # grounded pivot: the flare is cut at the floor plane
        if v.co.z < 0.0:
            v.co.z = 0.0
    me = bpy.data.meshes.new(f"pine_{pname.lower()}")
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(MAT[m])
    me.use_auto_smooth = True
    me.auto_smooth_angle = math.radians(60)
    ob = bpy.data.objects.new(f"{NAME}_{pname}", me)
    scene.collection.objects.link(ob)
    ob.parent = root
    objs.append(ob)

if os.environ.get("PINE_PREVIEW"):          # geometry check only: source textures, no bake (not a delivery)
    bpy.ops.object.select_all(action="DESELECT")
    for o in [root] + objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "pine_preview.glb"), export_format="GLB", use_selection=True,
                              export_yup=True, export_cameras=False, export_lights=False, export_animations=False)
    print("PREVIEW_TRIS", {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs})
    sys.exit(0)

# ---------------------------------------------------------------- painted bake (method of tent T002)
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
# Paint starts as a copy of UVMap, where every palm, finger and the trunk is already one rectangular island (along x
# round). smart_project cut ~700 tubes into thousands of small islands and the pack margins left 7 % of the atlas
# covered; here the islands are scaled to their 3D area and packed as they are.
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.select_all(action="SELECT")                   # pack every island (pack_islands moves selected UVs only)
bpy.ops.uv.pack_islands(rotate=True, margin=0.002)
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
                dd = (b.y - c.y) * (a.x - c.x) + (c.x - b.x) * (a.y - c.y)
                if abs(dd) < 1e-12:
                    continue
                X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
                l1 = ((b.y - c.y) * (X - c.x) + (c.x - b.x) * (Y - c.y)) / dd
                l2 = ((c.y - a.y) * (X - c.x) + (a.x - c.x) * (Y - c.y)) / dd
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
    """Margin 0: with several objects in one image, Cycles' bake margin can paint over other objects' islands
    (found on tent T002). The margin is added afterwards over texels no face covers (dilate)."""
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
wbake.light_settings.distance = 0.12                      # small AO: finger gaps, palm roots, bark grooves
ao = bake("AO", new_img("bake_ao", PAINT), samples=128)[..., 0]
wbake.light_settings.distance = 1.0                       # large AO: crown interior, under each tier
ao_big = bake("AO", new_img("bake_ao_big", PAINT), samples=96)[..., 0]
nobj = bake("NORMAL", new_img("bake_nobj", PAINT), normal_space="OBJECT", samples=1) * 2.0 - 1.0
img_n = new_img("pine_p002_normal", NPAINT, float_buf=False)
nt_tan = bake("NORMAL", img_n, normal_space="TANGENT", samples=4)

MID = {"foliage": 0.0, "bark": 0.5}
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


COV = eh[..., 2] > 0.1
DIL = 8
alb_lin, ao, ao_big, nobj, eh = (dilate(x, COV, DIL) for x in (alb_lin, ao, ao_big, nobj, eh))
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


def lin(h):
    c = hexrgb(h)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


# foliage: body from the source (root teal to lighter tip), dark teal in gaps and under tiers, restrained warm-green
# lift on up-facing surfaces that see the sky, a soft light rim on finger tips. No light direction is painted in.
RECESS, SUN, RIM = lin("0F2F2A"), lin("5E9F55"), lin("8FBF68")
cav = np.clip(ao, 0, 1) ** 1.3
big = np.clip(ao_big, 0, 1)
fol = alb_lin * (0.72 + 0.28 * cav[..., None])
fol = fol * (1 - 0.55 * (1 - cav[..., None])) + RECESS * 0.55 * (1 - cav[..., None])
fol = fol * (1 - 0.60 * (1 - big[..., None])) + RECESS * 0.60 * (1 - big[..., None]) * 0.9
fol = fol * (1 - 0.30 * down[..., None]) + RECESS * 0.30 * down[..., None]
lit = (np.clip(up * 1.25, 0, 1) ** 1.2 * big ** 0.8 * cav)[..., None]
fol = fol * (1 - 0.50 * lit) + SUN * 0.50 * lit
fol = fol * (1 - 0.16 * edge[..., None] * big[..., None]) + RIM * 0.16 * edge[..., None] * big[..., None]
# bark: tent wood style (warm cavity, light edges, darker under the crown)
bshade = 0.50 + 0.50 * cav
bark = alb_lin * (np.array([0.78, 0.58, 0.44]) + (1 - np.array([0.78, 0.58, 0.44])) * bshade[..., None]) * bshade[..., None] ** 0.35
bark = bark * (0.55 + 0.45 * big[..., None])
bark = bark * (1 - 0.30 * edge[..., None]) + np.clip(alb_lin * 1.5 + 0.05, 0, 1) * np.array([1.0, 0.84, 0.62]) * 0.30 * edge[..., None]
paint = np.where((np.abs(mid - 0.5) < 0.2)[..., None], bark, fol)
paint = np.clip(paint, 0, 1)
paint = np.where(paint <= 0.0031308, paint * 12.92, 1.055 * np.power(paint, 1 / 2.4) - 0.055)   # to sRGB
img_p = bpy.data.images.new("pine_p002_albedo", PAINT, PAINT, alpha=False)
img_p.pixels.foreach_set(np.concatenate([paint, np.ones(paint.shape[:2] + (1,))], axis=2).astype(np.float32).ravel())
img_p.update()
img_p.pack()
img_n.pack()

PBR = {"foliage": (0.80, 0.18, 0.0), "bark": (0.85, 0.15, 0.0)}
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
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "pine_p002.glb"), export_format="GLB", use_selection=True,
                          export_apply=True, export_yup=True, export_cameras=False, export_lights=False,
                          export_animations=False, export_extras=False, export_materials="EXPORT",
                          export_texcoords=True, export_normals=True, export_tangents=True, export_colors=False,
                          export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "pine_p002.blend"), compress=True)

tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
info = {"version": "P002", "seed": SEED,
        "parts": {o.name: {"tris": tri(o), "materials": [m.name for m in o.data.materials]} for o in objs},
        "total_tris": sum(tri(o) for o in objs),
        "bounds_blender": {"min": [round(c, 4) for c in mn], "max": [round(c, 4) for c in mx],
                           "size": [round(c, 4) for c in (mx - mn)]},
        "guide_m": {"height": 5.5, "width": 2.4, "depth": 2.4},
        "primary_mass_heights": [round(h, 3) for h in whorls],
        "paint_atlas_cross_part_overlap_px_1024": UV_OVERLAP}
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, "pine_p002_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
