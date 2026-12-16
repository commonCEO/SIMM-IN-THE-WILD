"""ENV-009 short meadow grass MG001 builder (Fable). Answers Codex 5d70a08: one compact, reusable set of three short
grass meshes to anchor the painted boulder and soften bare edges round the clearing, after the approved painting's
small olive tufts touching the boulder, the short sunlit grass towards the tent and the broken grassy lip along the
bottom of the clearing. One Blender scene, one GLB, three independently placeable mesh children under an identity
root, each at its own grounded origin (the centre of its footprint on the ground). Then stop for native review.

  blender -b --factory-startup --python-exit-code 1 -P build_meadow_mg001.py -- <out_dir> [seed]
  blender -t 1 -b <out_dir>/meadow_mg001.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/meadow_mg001.glb

Pieces (Blender x width, y depth with the front towards -Y = Godot +Z, z height; Codex's sizes):
  MG001_Tuft      0.20 m wide, 0.19 m deep and 0.13 m tall: one soft clump of blade families leaning out from the
                  middle with drooping outer blades, tallest a little behind the centre, for the boulder's foot
  MG001_Crescent  0.45 x 0.20 m in plan and 0.14 m tall: families along an arc that bulges to the front, open to the
                  back (Godot -Z) so it nests against a prop; tallest at the middle of the arc, short at its two ends,
                  with a few low blades inside the arc. Families lean outward at the arc's ends and turn to lean along
                  the arc towards its middle, so the front blades do not point at the play camera
  MG001_Fringe    0.75 x 0.29 m and 0.095 m tall: a broken band of families along the back with two gaps, a
                  thinner middle row, then sparse short tips towards the front (Godot +Z) for the sand transition.
                  The band's families lean left or right (alternately), not towards the camera

Blades. Each blade is a tapered strip along a centre line that starts at a root on the ground and leans and bends
further as it rises (lean at the root 6 to 52 degrees, then bending further towards the tip, the bend larger on long
blades, the angle from vertical capped at 84 degrees, and any blade whose tip ends below 35 % of its length is relaxed
until it does not), with a slight twist. Rows across the blade hold a left edge, the midrib and a right edge; the edges
stand 15 % of the width off the midrib, so the blade is folded in a shallow V. The width tapers from the root to a
pointed tip as 1 - t^1.35. Blades longer than 11 cm have three rows and a tip, blades of 4.5 to 11 cm two rows and a
tip, shorter ones one row and a tip. A blade is two sheets, front and back, 0.4 mm apart and wound opposite ways, so
the material can stay single-sided and opaque and the blade shows from both sides. Shading normals lean towards the
sky (30 % the sheet's own normal, 70 % straight up, and at least 0.3 up), so neither side of a blade turns dark; the
usual soft-lit treatment of stylised grass. Blades grow in directional families: 2 to 13 blades from roots within 1.2
to 3 cm of a family centre share a lean direction, each varied in height, lean, bend, width, twist and spacing. Base
widths before the fit: Tuft 22 to 34 mm, Crescent 20 to 32 mm (inner blades 16 to 24), Fringe 11 to 17 mm at the back, 10 to 15 in the
middle, 8 to 12 at the front. Every root is on the ground (z = 0); nothing is below it, and there is no base, disk or
ground plane.

Fit. Each piece is generated, then scaled by one factor across the plan to its target width (so the blades' lean is
kept) and by another on height to its target height, and moved so its footprint centre is the origin. The build info
records both factors and the resulting depth.

Paint. One opaque material mg001_grass with one embedded 512 px sRGB albedo, no normal map. The atlas is 16 columns of
tone variants; a blade's UVs run across one column (left edge to right edge) and from its root (v = 0) to its tip
(v = 1). Each column is a gradient from a dark olive root through warm olive mids to a restrained yellow-green tip,
with a slightly lighter midrib. Families deep inside a piece and low blades take darker, cooler columns; tall outer
blades and the Fringe's front tips take lighter, warmer ones. No light direction, no cast shadow and no colour below
the root olive. Palette read from the painting's grass at the boulder foot, towards the tent and along the clearing
lip (painted lit values run from about 4c4926 at the roots to bebe4e at the tips). A first palette (mid 88893a, high
a0aa4c, tip b6b04a, columns 0.84 to 1.08 in value) measured darker than the painting's grass at the boulder foot and in
the meadow beside it (median luma 116 at play scale against 152 to 176) and was raised once before delivery.
"""
import bpy, math, sys, os, json
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
SEED = int(argv[1]) if len(argv) > 1 else 11
os.makedirs(OUT, exist_ok=True)
NAME, BASE, MAT = "MG001", "meadow_mg001", "mg001_grass"
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
UP = np.array([0.0, 0.0, 1.0])

# ---------------------------------------------------------------- palette (sRGB), read from the painting's grass
PAL = {"root": "474619", "root_cool": "3D441D", "mid_low": "767830", "mid": "9A9A40", "mid_warm": "A6A03A",
       "high": "B0B652", "tip": "C2BC50", "tip_warm": "CEC254"}


def srgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255.0


def lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def tosrgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)


# ---------------------------------------------------------------- the albedo atlas: 16 tone columns
TEX, NCOL = 512, 16
CW = TEX // NCOL
rs_t = np.random.RandomState(SEED + 100)
COLS = []
for k in range(NCOL):
    dark = k / (NCOL - 1)                       # 0 darkest, cooler column; 1 lightest, warmest
    COLS.append({"value": 0.88 + 0.20 * dark + rs_t.uniform(-0.03, 0.03), "warm": dark * 0.8 + rs_t.uniform(-0.1, 0.1),
                 "tip": 0.55 + 0.45 * dark + rs_t.uniform(-0.08, 0.08)})
img = np.zeros((TEX, TEX, 3))
v = (np.arange(TEX) + 0.5) / TEX                 # rows from the root (v = 0, the image's bottom row) to the tip
for k, c in enumerate(COLS):
    wr = float(np.clip(c["warm"], 0, 1))
    root = lin(srgb(PAL["root"])) * wr + lin(srgb(PAL["root_cool"])) * (1 - wr)
    mid = lin(srgb(PAL["mid"])) * (1 - c["warm"]) + lin(srgb(PAL["mid_warm"])) * c["warm"]
    low = lin(srgb(PAL["mid_low"]))
    high = lin(srgb(PAL["high"]))
    tip = lin(srgb(PAL["tip"])) * (1 - c["warm"]) + lin(srgb(PAL["tip_warm"])) * c["warm"]
    keys = [(0.0, root), (0.12, low), (0.36, mid), (0.66, high), (1.0, high * (1 - c["tip"]) + tip * c["tip"])]
    col = np.zeros((TEX, 3))
    for (a, ca), (b, cb) in zip(keys[:-1], keys[1:]):
        sel = (v >= a) & (v <= b)
        f = ((v[sel] - a) / (b - a))[:, None]
        f = f * f * (3 - 2 * f)
        col[sel] = ca * (1 - f) + cb * f
    col = col * c["value"]
    col = col * (1 + 0.03 * np.sin(v * 37.0 + k)[:, None])     # a faint streak along the blade
    u = (np.arange(CW) + 0.5) / CW
    rib = 1 + 0.06 * np.exp(-((u - 0.5) / 0.12) ** 2)           # a slightly lighter midrib
    img[:, k * CW:(k + 1) * CW] = col[:, None, :] * rib[None, :, None]
floor = lin(srgb(PAL["root"])) * 0.92
img = np.maximum(img, floor[None, None, :] * 0.999)
img8 = np.round(tosrgb(img) * 255) / 255.0


# ---------------------------------------------------------------- one blade
def blade(root, az, lean, bend, L, w0, twist, rs):
    """Centre line from root, leaning towards azimuth az; returns rows [(t, centre, side, normal, width)] and tip."""
    h = np.array([math.cos(az), math.sin(az), 0.0])
    s0 = np.array([-math.sin(az), math.cos(az), 0.0])
    n_steps = 24
    pts, tans = [np.array(root, float)], []
    p = np.array(root, float)
    for i in range(n_steps):
        t = (i + 0.5) / n_steps
        a = min(lean + bend * t ** 1.5, math.radians(84))
        T = math.cos(a) * UP + math.sin(a) * h
        p = p + T * (L / n_steps)
        pts.append(p.copy())
        tans.append(T)
    tans.append(tans[-1])
    pts, tans = np.array(pts), np.array(tans)
    rows = [0.0, 0.36, 0.7] if L > 0.11 else ([0.0, 0.5] if L > 0.045 else [0.0])
    out = []
    for t in rows:
        i = t * n_steps
        i0 = int(math.floor(i)); f = i - i0
        i1 = min(i0 + 1, n_steps)
        c = pts[i0] * (1 - f) + pts[i1] * f
        T = tans[min(i0, n_steps - 1)] * (1 - f) + tans[min(i1, n_steps)] * f
        T = T / np.linalg.norm(T)
        ang = twist * t
        S = s0 * math.cos(ang) + np.cross(T, s0) * math.sin(ang) + T * np.dot(T, s0) * (1 - math.cos(ang))
        S = S - T * np.dot(S, T)
        S = S / np.linalg.norm(S)
        N = np.cross(S, T)
        w = w0 * (1 - t ** 1.35)
        out.append((t, c, S, N, w))
    return out, pts[-1]


def shade(G):
    a = 0.70
    n = G * (1 - a) + UP * a
    n = n / np.linalg.norm(n)
    while n[2] < 0.3:
        a += 0.05
        n = G * (1 - a) + UP * a
        n = n / np.linalg.norm(n)
    return n


class Piece:
    def __init__(self, name):
        self.name = name
        self.blades = []        # (rows, tip, column)

    def add(self, rows, tip, col):
        self.blades.append((rows, tip, col))


def family(piece, centre, az, n, h_rng, spread, rs, lean_rng=(0.10, 0.50), bend_rng=(0.2, 1.1), w_rng=(0.007, 0.011),
           col_bias=0.5, az_spread=0.45):
    for _ in range(n):
        r = spread * math.sqrt(rs.uniform())
        th = rs.uniform(0, 2 * math.pi)
        root = (centre[0] + r * math.cos(th), centre[1] + r * math.sin(th), 0.0)
        L = rs.uniform(*h_rng)
        lean = rs.uniform(*lean_rng)
        bend = rs.uniform(*bend_rng) * (0.6 + 0.6 * L / max(h_rng[1], 1e-6))
        a = az + rs.uniform(-az_spread, az_spread)
        w0 = rs.uniform(*w_rng)
        twist = rs.uniform(-0.7, 0.7)
        rows, tip = blade(root, a, lean, bend, L, w0, twist, rs)
        # keep every tip off the ground
        tries = 0
        while tip[2] < 0.35 * L and tries < 8:
            bend *= 0.7
            lean *= 0.85
            rows, tip = blade(root, a, lean, bend, L, w0, twist, rs)
            tries += 1
        hr = L / max(h_rng[1], 1e-6)
        col = col_bias * 0.6 + 0.4 * hr + rs.uniform(-0.18, 0.18)
        col = int(np.clip(round(col * (NCOL - 1)), 0, NCOL - 1))
        piece.add(rows, tip, col)


rs = np.random.RandomState(SEED)
PIECES = []

# Tuft: one soft clump, families leaning out from the middle with drooping outer blades; tallest behind the centre
tuft = Piece(NAME + "_Tuft")
fam = [((0.000, 0.010), 11, (0.090, 0.135), 0.015, 0.40, (0.10, 0.40)),
       ((0.028, -0.008), 9, (0.070, 0.115), 0.014, 0.55, (0.30, 0.65)),
       ((-0.030, -0.004), 9, (0.070, 0.120), 0.014, 0.55, (0.30, 0.65)),
       ((0.010, -0.032), 8, (0.055, 0.095), 0.013, 0.70, (0.40, 0.80)),
       ((-0.012, 0.036), 8, (0.075, 0.125), 0.013, 0.35, (0.25, 0.60)),
       ((0.044, 0.022), 8, (0.050, 0.090), 0.012, 0.75, (0.45, 0.85)),
       ((-0.046, 0.020), 8, (0.050, 0.095), 0.012, 0.70, (0.45, 0.85)),
       ((-0.024, -0.038), 7, (0.045, 0.080), 0.011, 0.85, (0.50, 0.90)),
       ((0.036, -0.030), 7, (0.045, 0.085), 0.011, 0.80, (0.50, 0.90)),
       ((0.022, 0.044), 6, (0.060, 0.100), 0.011, 0.50, (0.35, 0.70))]
for (cx, cy), n, hr, sp, cb, lr in fam:
    hr = (1.2 * hr[0], 1.2 * hr[1])           # leaning blades stand lower than they are long
    az = math.atan2(cy, cx) if (cx or cy) else rs.uniform(0, 2 * math.pi)
    family(tuft, (cx, cy), az, n, hr, sp, rs, lean_rng=lr, bend_rng=(0.4, 1.3), w_rng=(0.022, 0.034), col_bias=cb,
           az_spread=0.6)
PIECES.append((tuft, (0.20, None, 0.13)))

# Crescent: families along an arc that bulges to the front (-Y), open to the back (+Y)
cres = Piece(NAME + "_Crescent")
R, YC = 0.175, 0.105
angs = np.linspace(-164, -16, 13)
for i, ag in enumerate(angs):
    th = math.radians(ag + rs.uniform(-3, 3))
    cx, cy = R * math.cos(th), YC + 0.8 * R * math.sin(th)             # an arc a little flatter than a circle
    mid = 1 - abs(i - (len(angs) - 1) / 2) / ((len(angs) - 1) / 2)          # 1 at the arc's middle, 0 at its ends
    hmax = 0.110 + 0.070 * mid
    out_az = math.atan2(cy - YC, cx)                                       # away from the arc's centre
    # towards the arc's middle, where outward is straight at the play camera, the lean turns along the arc (up to 1.5
    # radians off outward, alternately left and right, and the blades stand a little more upright): a blade leaning at the camera is seen end on and nearly
    # vanishes; at the ends outward is already sideways
    lean_az = out_az + (1.5 if i % 2 == 0 else -1.5) * mid
    n = 7 + int(round(3 * mid)) + rs.randint(0, 2)
    family(cres, (cx, cy), lean_az, n, (0.5 * hmax, hmax), 0.020, rs, lean_rng=(0.2, 0.7), bend_rng=(0.5, 1.3),
           w_rng=(0.020, 0.032), col_bias=0.35 + 0.4 * (1 - mid), az_spread=0.6)
    if i % 3 == 1:                                                        # a few lower blades inside the arc
        family(cres, (0.62 * cx, YC + 0.62 * (cy - YC)), out_az + math.pi, 3, (0.035, 0.065), 0.012, rs,
               lean_rng=(0.25, 0.6), bend_rng=(0.3, 0.8), w_rng=(0.016, 0.024), col_bias=0.2, az_spread=0.6)
PIECES.append((cres, (0.45, None, 0.14)))

# Fringe: a broken band along the back with gaps, thinning to sparse short tips towards the front (-Y)
frin = Piece(NAME + "_Fringe")
xs = np.linspace(-0.34, 0.34, 18)
gaps = {5, 12}
for i, x in enumerate(xs):
    if i in gaps:
        continue
    x = x + rs.uniform(-0.008, 0.008)
    y = 0.070 + 0.012 * math.sin(i * 1.3) + rs.uniform(-0.008, 0.008)
    side = 0.0 if i % 2 == 0 else math.pi                               # lean left or right, not at the camera
    family(frin, (x, y), side + rs.uniform(-0.5, 0.5), 9 + rs.randint(0, 3), (0.060, 0.110), 0.030, rs,
           lean_rng=(0.3, 0.85), bend_rng=(0.5, 1.3), w_rng=(0.011, 0.017), col_bias=0.7, az_spread=0.8)
mids = [(-0.29, -0.01), (-0.18, 0.005), (-0.07, -0.015), (0.04, 0.0), (0.14, -0.01), (0.24, 0.005), (0.32, -0.02)]
for (x, y) in mids:
    family(frin, (x + rs.uniform(-0.02, 0.02), y), rs.choice([0.0, math.pi]) + rs.uniform(-0.6, 0.6), 5 + rs.randint(0, 3),
           (0.050, 0.085), 0.016, rs, lean_rng=(0.25, 0.7), bend_rng=(0.3, 1.0), w_rng=(0.010, 0.015), col_bias=0.6,
           az_spread=0.8)
fronts = [(-0.31, -0.09), (-0.20, -0.12), (-0.10, -0.08), (0.01, -0.11), (0.12, -0.085), (0.21, -0.12), (0.30, -0.10)]
for (x, y) in fronts:
    family(frin, (x + rs.uniform(-0.02, 0.02), y), rs.uniform(0, 2 * math.pi), 2 + rs.randint(0, 2),
           (0.040, 0.060), 0.012, rs, lean_rng=(0.25, 0.6), bend_rng=(0.3, 0.8), w_rng=(0.008, 0.012), col_bias=0.85,
           az_spread=0.9)
PIECES.append((frin, (0.75, None, 0.095)))


# ---------------------------------------------------------------- meshes
def build_arrays(piece):
    V, F, UV, NR = [], [], [], []
    for rows, tip, col in piece.blades:
        u0, u1 = (col * CW + 2.5) / TEX, ((col + 1) * CW - 2.5) / TEX
        for side in (1, -1):
            base = len(V)
            idx = []
            for (t, c, S, N, w) in rows:
                G = N * side
                off = -N * 0.0004 if side < 0 else 0.0
                fold = N * (0.30 * w * 0.5)
                ring = [c - S * w / 2 + fold + off, c + off, c + S * w / 2 + fold + off]
                if t == 0.0:
                    for q in ring:
                        q[2] = 0.0
                nr = shade(G)
                idx.append(len(V))
                for j, q in enumerate(ring):
                    V.append(q)
                    UV.append((u0 + (u1 - u0) * j / 2, t))
                    NR.append(nr)
            tip_i = len(V)
            V.append(tip + (-rows[-1][3] * 0.0004 if side < 0 else 0.0))
            UV.append(((u0 + u1) / 2, 1.0))
            NR.append(shade(rows[-1][3] * side))
            faces = []
            for r in range(len(idx) - 1):
                a, b = idx[r], idx[r + 1]
                faces += [(a, a + 1, b + 1), (a, b + 1, b), (a + 1, a + 2, b + 2), (a + 1, b + 2, b + 1)]
            a = idx[-1]
            faces += [(a, a + 1, tip_i), (a + 1, a + 2, tip_i)]
            if side < 0:                       # the back sheet faces -N: wound the other way
                faces = [(f[0], f[2], f[1]) for f in faces]
            F += faces
    return np.array(V), F, np.array(UV), np.array(NR)


matimg = bpy.data.images.new(BASE + "_albedo", TEX, TEX, alpha=False)
matimg.colorspace_settings.name = "sRGB"
px = np.concatenate([img8, np.ones((TEX, TEX, 1))], 2).astype(np.float32)
matimg.pixels.foreach_set(px.ravel())
matimg.file_format = "PNG"
matimg.pack()
mat = bpy.data.materials.new(MAT)
mat.use_nodes = True
mat.use_backface_culling = True
nt = mat.node_tree
bsdf = nt.nodes["Principled BSDF"]
tx = nt.nodes.new("ShaderNodeTexImage")
tx.image = matimg
tx.interpolation = "Linear"
nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
ROUGH, SPEC = 0.92, 0.15
bsdf.inputs["Roughness"].default_value, bsdf.inputs["Specular"].default_value = ROUGH, SPEC
bsdf.inputs["Metallic"].default_value = 0.0

root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
LOG = {}
objs = []
for piece, (tw, td, th) in PIECES:
    V, F, UV, NR = build_arrays(piece)
    mn, mx = V.min(0), V.max(0)
    sxy = tw / (mx[0] - mn[0])                 # one scale across the plan, so the blades' lean is kept
    sc = np.array([sxy, sxy, th / mx[2]])
    V = V * sc
    ctr = (V.min(0) + V.max(0)) / 2
    V[:, 0] -= ctr[0]
    V[:, 1] -= ctr[1]
    # the scale changes the shading normals' proportions a little: rescale them as normals (inverse scale)
    NR = NR / sc
    NR = NR / np.linalg.norm(NR, axis=1, keepdims=True)
    me = bpy.data.meshes.new(piece.name)
    me.from_pydata([tuple(map(float, p)) for p in V], [], [tuple(f) for f in F])
    me.update()
    uvl = me.uv_layers.new(name="UVMap")
    li = np.zeros(len(me.loops), int)
    me.loops.foreach_get("vertex_index", li)
    uvl.data.foreach_set("uv", UV[li].astype(np.float32).ravel())
    me.use_auto_smooth = True
    me.auto_smooth_angle = math.pi
    for p in me.polygons:
        p.use_smooth = True
    me.normals_split_custom_set([tuple(map(float, NR[i])) for i in li])
    me.materials.append(mat)
    o = bpy.data.objects.new(piece.name, me)
    scene.collection.objects.link(o)
    o.parent = root
    objs.append(o)
    mnv, mxv = V.min(0), V.max(0)
    LOG[piece.name] = {"blades": len(piece.blades), "tris": len(me.polygons), "verts": len(me.vertices),
                       "fit_scale_xyz": [round(float(x), 4) for x in sc],
                       "bounds_blender": {"min": [round(float(x), 4) for x in mnv], "max": [round(float(x), 4) for x in mxv]},
                       "target_width_m": tw, "target_height_m": th, "depth_m": round(float(mxv[1] - mnv[1]), 4)}
    print("PIECE", piece.name, LOG[piece.name])

bpy.ops.object.select_all(action="DESELECT")
root.select_set(True)
for o in objs:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f"{BASE}.glb"), export_format="GLB", use_selection=True,
                          export_apply=True, export_yup=True, export_cameras=False, export_lights=False,
                          export_animations=False, export_extras=False, export_materials="EXPORT",
                          export_texcoords=True, export_normals=True, export_tangents=True, export_colors=False,
                          export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{BASE}.blend"), compress=True)
info = {"version": NAME, "seed": SEED, "pieces": LOG, "total_tris": sum(v["tris"] for v in LOG.values()),
        "albedo_px": TEX, "tone_columns": NCOL, "palette_srgb": PAL, "roughness": ROUGH, "specular_blender": SPEC,
        "blade_sheets": "front and back, 0.4 mm apart, opposite winding; material single-sided",
        "shading_normals": "30 % sheet normal, 70 % up, at least 0.3 up"}
info = json.loads(json.dumps(info, default=lambda x: x.item()))
json.dump(info, open(os.path.join(OUT, f"{BASE}_build_info.json"), "w"), indent=1)
print("BUILD_INFO", json.dumps(info))
