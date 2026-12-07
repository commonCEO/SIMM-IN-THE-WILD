"""ENV-003 foliage construction gate G004 (Fable). Same branch, sprays, cameras and palette as G001 to G003, per
Codex's G003 review: a materially different arrangement. Each spray is built from 3 to 5 offset small fans; each fan
is 3 to 6 overlapping leaves rooted at its own height and lean, plus one separate, more upright, lit upper leaf.
Irregular dark gaps between fans and wider gaps between the three sprays (no bridges). No continuous dome shingle,
ring or flower construction. One reusable master leaf with a rounded, blunt outline and a softly convex surface built
from real geometry (perimeter points and two raised rings), not from smoothed normals alone. Deterministic.

  blender -b --factory-startup --python-exit-code 1 -P build_foliage_gate_g004.py -- <out_dir> [seed] [mode]

mode "study" (default) builds the branch study; mode "leaf" builds the close leaf comparison instead: the G003 leaf
and the G004 master leaf side by side at the same length, one G004 fan, and one hand-shaped cluster proof (no branch).

Blender Z-up metres. The study is moved so its lowest point sits at z = 0 (a study, not a placeable asset). Parts:
  ENV003_GateG004_A              identity root empty
    ENV003_GateG004_A_Wood        branch, sub-branches and fan twigs, material oak_bark
    ENV003_GateG004_A_Foliage     support volume and leaves, material oak_foliage
Leaf mode: ENV003_GateG004_Leaf root with ENV003_GateG004_Leaf_Foliage only.
Textures are generated here and embedded. No external files are read. G001 to G003 stay rebuildable from their own
scripts.
"""
import bpy, bmesh, math, random, sys, os, json, bisect
from mathutils import Vector, Matrix, noise

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
METHOD = "A"
SEED = int(argv[1]) if len(argv) > 1 else 7
os.makedirs(OUT, exist_ok=True)
NAME = "ENV003_GateG004_A"
UP = Vector((0, 0, 1))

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
    return Matrix.Rotation(ang, 3, unit(axis)) @ v


def bez(p0, c, p1, t):
    return p0 * (1 - t) ** 2 + c * (2 * t * (1 - t)) + p1 * t * t


# ---------------------------------------------------------------- shared branch and sprays (identical for A and B)
srng = random.Random(SEED)          # skeleton stream: same for both methods
B0 = Vector((0.0, 0.0, 0.0))
# spray: centre, radius, flow tilt (direction the spray leans out and down towards), vertical squash
SPRAYS = [
    {"c": Vector((1.18, 0.06, 0.62)), "R": 0.56, "lean": unit((1.0, 0.15, -0.25)), "sq": 0.66},
    {"c": Vector((0.58, -0.38, 0.86)), "R": 0.41, "lean": unit((0.35, -1.0, -0.20)), "sq": 0.70},
    {"c": Vector((0.74, 0.40, 0.30)), "R": 0.31, "lean": unit((0.30, 1.0, -0.45)), "sq": 0.72},
]
# main branch: from the stub out along +X, rising, then the three sub-branches into the back-top of each spray
chains = []   # (points, radii) polylines for the wood


def polyline(p0, c, p1, r0, r1, n, jit=0.012):
    pts, rad = [], []
    for k in range(n + 1):
        t = k / n
        q = bez(p0, c, p1, t)
        if 0 < k < n:
            q += Vector((srng.uniform(-1, 1), srng.uniform(-1, 1), srng.uniform(-1, 1))) * jit
        pts.append(q)
        rad.append(r0 + (r1 - r0) * t)
    return pts, rad


main_end = Vector((1.02, 0.02, 0.48))
main = polyline(B0, Vector((0.45, 0.0, 0.38)), main_end, 0.085, 0.030, 8)
chains.append(main)


def on_main(t):
    k = t * (len(main[0]) - 1)
    i = min(int(k), len(main[0]) - 2)
    f = k - i
    return main[0][i] * (1 - f) + main[0][i + 1] * f, main[1][i] * (1 - f) + main[1][i + 1] * f


for sp, t0 in zip(SPRAYS, (0.92, 0.45, 0.62)):
    # sub-branch enters the spray from behind/below, ending at the spray's flow origin (back-top of the spray)
    sp["origin"] = sp["c"] - sp["lean"] * sp["R"] * 0.45 + UP * sp["R"] * sp["sq"] * 0.35
    p0, r0 = on_main(t0)
    ctrl = (p0 + sp["origin"]) * 0.5 + UP * 0.10
    chains.append(polyline(p0, ctrl, sp["origin"], r0 * 0.75, 0.018, 4))
    sp["base_on_main"] = p0


def spray_shape(sp, u):
    """Point on the spray's outer surface in direction u (unit), with the drooping skirt on its lean side."""
    R, sq = sp["R"], sp["sq"]
    k = 1.0 + 0.14 * noise.noise(sp["c"] * 2.3 + u * 1.9)
    q = Vector((u.x * R, u.y * R, u.z * R * sq)) * k
    hz = Vector((u.x, u.y, 0))
    lean_h = unit(Vector((sp["lean"].x, sp["lean"].y, 0)))
    droop = 0.28 * R * max(0.0, hz.dot(lean_h)) * (0.7 - 0.5 * u.z)
    return sp["c"] + q - UP * droop


# ---------------------------------------------------------------- foliage helpers
rng = random.Random(SEED * 1000 + 53)
PAL_W, PAL_H = 16, 8
fbm = bmesh.new()
fuv = fbm.loops.layers.uv.new("UVMap")


def pal_uv(col, row):
    col = max(0.0, min(PAL_W - 1.0, col))
    row = max(0.0, min(PAL_H - 1.0, row))
    return ((int(col) + 0.5) / PAL_W, (int(row) + 0.5) / PAL_H)


ALL_C = [sp["c"] for sp in SPRAYS]
ZMIN = min(sp["c"].z - sp["R"] for sp in SPRAYS)
ZMAX = max(sp["c"].z + sp["R"] * sp["sq"] for sp in SPRAYS)


def light_of(q, u_out, sp, depth_dark=0.0):
    """Warm, lit top; cool, dark interior and underside. Not baked scene shadow: a smooth tonal ramp."""
    h = (q.z - ZMIN) / (ZMAX - ZMIN)
    return 0.30 + 0.26 * h + 0.30 * (u_out.z * 0.5 + 0.5) - depth_dark + rng.uniform(-0.05, 0.05)


leaf_count = 0
twig_chains = []
volume_tris = 0


# ---------------------------------------------------------------- G003 leaf (kept unchanged for the close leaf comparison)
# Rows along the leaf (u); five vertices across each row (edge, shoulder, midrib, shoulder, edge). The top bulges
# across the width (convex body) with a slight midrib fold, bends down along its length, and ends in a two-point arc.
# Top: 28 triangles. Closed by a fan underside over the outline: 7 triangles. 35 in all.
ROWS = [(0.0, 0.0), (0.22, 0.40), (0.52, 0.50), (0.80, 0.38), (1.0, 0.16)]   # (u, half width)
ACROSS = [-1.0, -0.5, 0.0, 0.5, 1.0]
BACK_DARK = 3   # palette columns the underside sits below the top (as G002)
LEAF_TRIS = 35


def add_leaf3(base, axis, nrm, L, W, light, droop, bulge):
    axis = unit(axis)
    nrm = unit(nrm - axis * nrm.dot(axis))
    side = nrm.cross(axis).normalized()
    col = 2 + light * 13
    rows = []
    for u, hw in ROWS:
        c = base + axis * (u * L) - nrm * (droop * L * u * u)
        if hw == 0.0:
            rows.append([(fbm.verts.new(c), u)])
            continue
        row = []
        for x in ACROSS:
            h = bulge * W * hw * (1.0 - x * x) - 0.03 * W * abs(x) * (1 - abs(x)) * 4   # convex body, soft midrib fold
            row.append((fbm.verts.new(c + side * (x * hw * W) + nrm * h), u))
        rows.append(row)

    def face(vl, dc):
        f = fbm.faces.new([v for v, _ in vl])
        f.smooth = True
        for lp, (_, u) in zip(f.loops, vl):
            lp[fuv].uv = pal_uv(col + dc, u * (PAL_H - 1) + 0.2)
    bv = rows[0][0]
    r1 = rows[1]
    for k in range(len(ACROSS) - 1):
        face((bv, r1[k + 1], r1[k]), 0)
    for k in range(1, len(rows) - 1):
        r0, r1 = rows[k], rows[k + 1]
        for j in range(len(ACROSS) - 1):
            face((r0[j], r0[j + 1], r1[j + 1], r1[j]), 0)
    outline = [bv] + [r[0] for r in rows[1:]] + [r[-1] for r in reversed(rows[1:])]
    for k in range(1, len(outline) - 1):
        face((bv, outline[k], outline[k + 1]), -BACK_DARK)


# ---------------------------------------------------------------- G004 master leaf: rounded blunt outline, convex surface
# Outline: 16 points on a superellipse (exponent 2.6: round, blunt ends, no corners), wider towards the tip (obovate)
# and narrower at the base. Top: a raised centre and two concentric rings (0.55 and 1.0 of the outline), so the
# surface is domed in real geometry; 16 + 32 = 48 triangles. Underside: a shallow lens under the same outline,
# 16 triangles. Closed; 64 triangles. Bends down along its length (droop).
K_OUT = 16
SE_N = 2.6
LEAF4_TRIS = 64
RINGS = [0.55, 1.0]
CEN_U = 0.56


def outline4():
    pts = []
    for k in range(K_OUT):
        t = 2 * math.pi * k / K_OUT
        c, s = math.cos(t), math.sin(t)
        x = 0.5 - 0.5 * math.copysign(abs(c) ** (2 / SE_N), c)        # 0 at the base (t = pi), 1 at the tip (t = 0)
        x = 1.0 - x
        taper = 0.62 + 0.38 * x ** 0.7                                  # narrower base, broad blunt tip
        y = 0.5 * math.copysign(abs(s) ** (2 / SE_N), s) * taper
        pts.append((x, y))
    return pts


OUT4 = outline4()


def add_leaf4(bm, uvl, base, axis, nrm, L, W, light, droop, bulge, colsh=0.0):
    axis = unit(axis)
    nrm = unit(nrm - axis * nrm.dot(axis))
    side = nrm.cross(axis).normalized()
    col = 2 + light * 13

    def place(x, y, h):
        return base + axis * (x * L) + side * (y * W) + nrm * h - nrm * (droop * L * x * x)

    cx = CEN_U
    ctop = bm.verts.new(place(cx, 0.0, bulge * W))
    rings = []
    for s in RINGS:
        ring = []
        for x, y in OUT4:
            px, py = cx + s * (x - cx), s * y
            h = bulge * W * (1.0 - s ** 2.2)                            # convex: high centre, falls to the rim
            ring.append((bm.verts.new(place(px, py, h)), px))
        rings.append(ring)
    cbot = bm.verts.new(place(cx, 0.0, -0.22 * bulge * W))             # shallow lens underside

    def face(vl, dc):
        f = bm.faces.new([v for v, _ in vl])
        f.smooth = True
        for lp, (_, u) in zip(f.loops, vl):
            lp[uvl].uv = pal_uv(col + dc + colsh * (1 - u), u * (PAL_H - 1) + 0.2)
    n = K_OUT
    r0, r1 = rings
    for k in range(n):
        a, b = k, (k + 1) % n
        face(((ctop, cx), r0[b], r0[a]), 0)
        face((r0[a], r0[b], r1[b], r1[a]), 0)
    for k in range(n):
        a, b = k, (k + 1) % n
        face(((cbot, cx), r1[a], r1[b]), -BACK_DARK)


# ---------------------------------------------------------------- fans: 3 to 5 per spray, each 3 to 6 leaves + a lit upper leaf
# Per spray: fan slots on its own raised dome (polar, azimuth offset from the lean side, root depth, root raise,
# leaf count, arc), set by hand per spray so the three sprays differ and the gaps between fans are irregular.
# polar 0 = the spray's top (tilted towards the lean); azimuth 0 = the lean side.
FANS = [
    [  # spray 0, the large outer spray: 5 fans
        {"pol": 0.30, "az": 0.6, "d": 1.10, "lift": 0.10, "m": 6, "arc": 2.30, "Lk": 0.56},
        {"pol": 0.95, "az": -0.2, "d": 1.00, "lift": 0.00, "m": 5, "arc": 2.10, "Lk": 0.54},
        {"pol": 1.05, "az": 1.55, "d": 0.92, "lift": -0.06, "m": 4, "arc": 1.80, "Lk": 0.50},
        {"pol": 0.85, "az": 3.00, "d": 0.95, "lift": 0.05, "m": 4, "arc": 1.70, "Lk": 0.46},
        {"pol": 1.15, "az": -1.75, "d": 0.88, "lift": -0.10, "m": 5, "arc": 2.00, "Lk": 0.50},
    ],
    [  # spray 1, the high back spray: 4 fans, taller
        {"pol": 0.25, "az": 2.4, "d": 1.15, "lift": 0.12, "m": 5, "arc": 2.20, "Lk": 0.62},
        {"pol": 0.95, "az": 0.3, "d": 1.00, "lift": 0.00, "m": 4, "arc": 1.90, "Lk": 0.58},
        {"pol": 1.00, "az": -1.6, "d": 0.90, "lift": -0.04, "m": 3, "arc": 1.60, "Lk": 0.54},
        {"pol": 1.05, "az": 1.9, "d": 0.95, "lift": 0.02, "m": 4, "arc": 1.70, "Lk": 0.54},
    ],
    [  # spray 2, the small low spray: 3 fans
        {"pol": 0.40, "az": 1.2, "d": 1.05, "lift": 0.08, "m": 4, "arc": 2.00, "Lk": 0.66},
        {"pol": 1.00, "az": -0.4, "d": 0.95, "lift": 0.00, "m": 4, "arc": 1.90, "Lk": 0.62},
        {"pol": 1.10, "az": 2.9, "d": 0.90, "lift": -0.06, "m": 3, "arc": 1.60, "Lk": 0.58},
    ],
]
VOL_K = 0.46      # support volume radius as a fraction of each spray's radius: a small dark core under the fans
VOL_RAISE = 1.35  # dome raise over the shared spray squash
VOL_TRIS = 300
FAN_RAISE = 0.08  # fan roots sit this far (x R) out from the core surface, on short twigs
FAN_SCALE = 1.55  # fan leaf length multiplier over the per-fan Lk


def spray_frame(sp):
    lean_h = unit(Vector((sp["lean"].x, sp["lean"].y, 0)))
    side_h = unit(lean_h.cross(UP))
    a_dir = unit(UP + lean_h * 0.22)
    e1 = unit(lean_h - a_dir * lean_h.dot(a_dir))
    e2 = unit(a_dir.cross(e1))
    return lean_h, side_h, a_dir, e1, e2


def add_fan(bm, uvl, root, fan_axis, fnrm, m, arc, Lf, lt_base, lt_top, R, frng):
    """One fan: m leaves radiating over an arc from one root, overlapping, edges drooping; plus a lit upper leaf."""
    n_made = 0
    order = sorted(range(m), key=lambda k: abs(k - (m - 1) / 2), reverse=True)   # outer leaves first, centre on top
    for rank, k in enumerate(order):
        f = (k / (m - 1) - 0.5) if m > 1 else 0.0
        ang = arc * f + frng.gauss(0, 0.07)
        ax = rotate(fan_axis, fnrm, ang)
        edge = abs(f) * 2
        ax = unit(ax - fnrm * (0.22 * edge + 0.04))            # edge leaves droop: a domed fan, not a plate
        lnrm = rotate(unit(fnrm - ax * fnrm.dot(ax)), ax, -0.45 * f)       # roll outward with the arc
        if lnrm.z < 0.05:
            lnrm = unit(UP - ax * UP.dot(ax))
        L = Lf * (1.0 - 0.18 * edge) * frng.uniform(0.90, 1.06)
        r0 = root + ax * (0.05 * Lf) + fnrm * (0.012 * rank * Lf)         # centre leaves sit a hair above the outer
        light = lt_base - 0.10 * edge + frng.uniform(-0.03, 0.03)
        add_leaf4(bm, uvl, r0, ax, lnrm, L, L * frng.uniform(0.82, 0.90), light, 0.16 + 0.08 * edge, 0.20)
        n_made += 1
    # the lit upper leaf: separate, shorter, more upright, rooted just above and behind the fan centre
    ax = unit(fan_axis * math.cos(0.48) + fnrm * math.sin(0.48))
    ax = rotate(ax, fnrm, frng.gauss(0, 0.20))
    up_n = unit(UP - ax * UP.dot(ax)) * 0.6 + unit(fnrm - ax * fnrm.dot(ax)) * 0.4
    r0 = root + fnrm * (0.10 * Lf) - fan_axis * (0.04 * Lf)
    Lu = Lf * frng.uniform(0.74, 0.84)
    add_leaf4(bm, uvl, r0, ax, unit(up_n), Lu, Lu * 0.84, lt_top + frng.uniform(-0.03, 0.03), 0.12, 0.22)
    return n_made + 1


MODE = argv[2] if len(argv) > 2 else "study"
fans_per_spray, leaves_per_fan = [], []
if MODE == "leaf":
    # ------------------------------------------------------------ close leaf comparison: G003 leaf | G004 master | G004 fan | hand cluster
    NAME = "ENV003_GateG004_Leaf"
    Ls = 0.30
    flat = Vector((0, 0, 1))
    add_leaf3(Vector((-0.55, 0, 0.05)), Vector((1, 0, 0)), flat, Ls, Ls * 0.90, 0.62, 0.10, 0.22)
    add_leaf4(fbm, fuv, Vector((-0.15, 0, 0.05)), Vector((1, 0, 0)), flat, Ls, Ls * 0.86, 0.62, 0.16, 0.20)
    frng = random.Random(SEED * 31 + 5)
    leaf_count = 2 + add_fan(fbm, fuv, Vector((0.40, 0.0, 0.05)), Vector((1, 0, 0)), flat, 5, 2.10, Ls * 0.85,
                             0.55, 0.90, 0.5, frng)
    # hand-shaped proof for the alternative construction (see G004_NOTES): one cupped cluster placed leaf by leaf,
    # not generated. Back leaves rise, front leaves drop over the rim, two shoulder leaves fill the overlaps and the
    # lit leaf lies on top of the overlap instead of standing off it. (yaw deg, pitch deg, roll, length, width,
    # light, droop, lift) in the cluster's own frame, +X = lean side, drawn back to front.
    HAND = [(165, 18, 0.00, 0.66, 0.84, 0.42, 0.08, 0.000), (-118, 6, 0.15, 0.80, 0.86, 0.45, 0.12, 0.000),
            (92, -4, -0.25, 0.88, 0.88, 0.47, 0.18, 0.010), (-62, -12, 0.30, 0.96, 0.88, 0.50, 0.22, 0.015),
            (38, -20, -0.30, 1.04, 0.90, 0.52, 0.24, 0.020), (-14, -24, 0.10, 1.00, 0.88, 0.53, 0.26, 0.025),
            (70, 6, -0.35, 0.74, 0.86, 0.58, 0.12, 0.050), (-30, 2, 0.25, 0.70, 0.86, 0.57, 0.14, 0.055),
            (24, 6, -0.10, 0.66, 0.90, 0.76, 0.12, 0.070)]
    hroot = Vector((1.05, 0.0, 0.10))
    for yaw, pitch, roll, lk, wk, lt, dr, lift in HAND:
        yv, pv = math.radians(yaw), math.radians(pitch)
        ax = Vector((math.cos(yv) * math.cos(pv), math.sin(yv) * math.cos(pv), math.sin(pv)))
        nr = rotate(unit(UP - ax * UP.dot(ax)), ax, roll)
        r0 = hroot + ax * (0.06 * Ls) + UP * (lift * Ls * 2.0) + (Vector((0.10 * Ls, 0, 0)) if lt > 0.7 else Vector())
        add_leaf4(fbm, fuv, r0, ax, nr, Ls * lk, Ls * lk * wk, lt, dr, 0.20)
        leaf_count += 1
    fans_per_spray, leaves_per_fan = [1, 1], [6, len(HAND)]
else:
    # ------------------------------------------------------------ support volume: one small dark core per spray, no bridges
    vb = bmesh.new()
    lumps = []
    for sp in SPRAYS:
        R = sp["R"]
        sqd = sp["sq"] * VOL_RAISE
        cc = sp["c"] - UP * 0.10 * R
        lumps.append((cc, R * VOL_K, sqd))
        for j in range(2):
            d = unit(sp["lean"] * 0.8 + Vector((rng.gauss(0, 0.7), rng.gauss(0, 0.7), rng.gauss(0, 0.3))))
            lumps.append((cc + Vector((d.x, d.y, d.z * sqd)) * R * rng.uniform(0.18, 0.28),
                          R * VOL_K * rng.uniform(0.55, 0.70), sqd))
    for c, r, sq in lumps:
        mm = bmesh.ops.create_icosphere(vb, subdivisions=2, radius=r)
        for v in mm["verts"]:
            u = unit(v.co)
            k = 1.0 + 0.20 * noise.noise(c * 3.0 + u * 2.2)
            v.co = c + Vector((v.co.x, v.co.y, v.co.z * sq)) * k
    vme = bpy.data.meshes.new("vol")
    vb.to_mesh(vme)
    vb.free()
    vol = bpy.data.objects.new("vol", vme)
    scene.collection.objects.link(vol)
    bpy.context.view_layer.objects.active = vol
    vol.select_set(True)
    rm = vol.modifiers.new("remesh", "REMESH")
    rm.mode = "VOXEL"
    rm.voxel_size = 0.03
    bpy.ops.object.modifier_apply(modifier="remesh")
    sm = vol.modifiers.new("smooth", "SMOOTH")
    sm.factor = 0.8
    sm.iterations = 6
    bpy.ops.object.modifier_apply(modifier="smooth")
    dcm = vol.modifiers.new("dec", "DECIMATE")
    dcm.ratio = min(1.0, VOL_TRIS / max(1, len(vol.data.polygons) * 2))
    bpy.ops.object.modifier_apply(modifier="dec")
    bpy.ops.object.select_all(action="DESELECT")
    vb = bmesh.new()
    vb.from_mesh(vol.data)
    bmesh.ops.triangulate(vb, faces=vb.faces[:])
    vb.normal_update()
    vmap = {v.index: fbm.verts.new(v.co) for v in vb.verts}
    for f in vb.faces:
        nf = fbm.faces.new([vmap[v.index] for v in f.verts])
        nf.smooth = True
        for lp, v in zip(nf.loops, f.verts):
            lt = 0.08 + 0.12 * (v.co.z - ZMIN) / (ZMAX - ZMIN) + 0.06 * (v.normal.z * 0.5 + 0.5)
            lp[fuv].uv = pal_uv(2 + lt * 13, 3)
        volume_tris += 1
    vb.free()
    bpy.data.objects.remove(vol)

    # ------------------------------------------------------------ fans on each spray
    for si, (sp, fl) in enumerate(zip(SPRAYS, FANS)):
        R = sp["R"]
        sqd = sp["sq"] * VOL_RAISE
        cc = sp["c"] - UP * 0.10 * R
        lean_h, side_h, a_dir, e1, e2 = spray_frame(sp)
        frng = random.Random(SEED * 97 + si * 13)
        for fd in fl:
            pol = fd["pol"] + frng.gauss(0, 0.05)
            az = fd["az"] + frng.gauss(0, 0.08)
            u = unit(a_dir * math.cos(pol) + (e1 * math.cos(az) + e2 * math.sin(az)) * math.sin(pol))
            nrm_s = unit(Vector((u.x / R, u.y / R, u.z / (R * sqd))))
            core = cc + Vector((u.x * R, u.y * R, u.z * R * sqd)) * VOL_K * fd["d"]
            root = core + nrm_s * (FAN_RAISE * R) + UP * (fd["lift"] * R)
            twig_chains.append(([cc + (core - cc) * 0.4, core, root], [0.014, 0.011, 0.008]))
            # fan axis: down-slope away from the spray top, pulled towards the lean side; top fans point to their azimuth
            t = a_dir - nrm_s * a_dir.dot(nrm_s)
            fan_axis = -t if t.length > 0.2 else (e1 * math.cos(az) + e2 * math.sin(az))
            fan_axis = unit(unit(fan_axis) + lean_h * 0.25)
            fan_axis = unit(fan_axis - nrm_s * fan_axis.dot(nrm_s) + nrm_s * 0.18 + UP * 0.30)   # fans reach out, not hang
            fnrm = unit(nrm_s * 0.40 + UP * 0.60)
            fnrm = unit(fnrm - fan_axis * fnrm.dot(fan_axis))
            h = (root.z - ZMIN) / (ZMAX - ZMIN)
            lt_base = 0.40 + 0.14 * h + 0.10 * max(0.0, fnrm.z)               # calm, cooler fan body
            lt_top = 0.68 + 0.12 * h                                         # warm lit upper leaf
            leaf_count += add_fan(fbm, fuv, root, fan_axis, fnrm, fd["m"], fd["arc"], R * fd["Lk"] * FAN_SCALE,
                                  lt_base, lt_top, R, frng)
            leaves_per_fan.append(fd["m"])
        fans_per_spray.append(len(fl))

fme = bpy.data.meshes.new("foliage")
fbm.to_mesh(fme)
fbm.free()
foliage = bpy.data.objects.new(f"{NAME}_Foliage", fme)
scene.collection.objects.link(foliage)

# ---------------------------------------------------------------- wood: tubes with bark UVs
wb = bmesh.new()
wuv = wb.loops.layers.uv.new("UVMap")


def tube(pts, rad, sides):
    prev, ref, vlen = None, None, 0.0
    for k, (pp, r) in enumerate(zip(pts, rad)):
        if k:
            vlen += (pts[k] - pts[k - 1]).length
        tdir = unit(pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)])
        ref = perp(tdir) if ref is None else unit(ref - tdir * ref.dot(tdir))
        sde = tdir.cross(ref)
        if k == len(pts) - 1:
            tipv = wb.verts.new(pp + tdir * r)
            for a in range(sides):
                f = wb.faces.new((prev[a], prev[(a + 1) % sides], tipv))
                f.smooth = True
                for lp, uu in zip(f.loops, (a / sides, (a + 1) / sides, (a + 0.5) / sides)):
                    lp[wuv].uv = (uu, vlen / 0.6)
            break
        ring = [wb.verts.new(pp + (ref * math.cos(2 * math.pi * a / sides) + sde * math.sin(2 * math.pi * a / sides)) * r)
                for a in range(sides)]
        if prev is None:
            f = wb.faces.new(list(reversed(ring)))
            f.smooth = True
            for lp in f.loops:
                lp[wuv].uv = (0.5, 0.0)
        else:
            for a in range(sides):
                f = wb.faces.new((prev[a], prev[(a + 1) % sides], ring[(a + 1) % sides], ring[a]))
                f.smooth = True
                for lp, (uu, vv) in zip(f.loops, ((a / sides, pv), ((a + 1) / sides, pv),
                                                  ((a + 1) / sides, vlen / 0.6), (a / sides, vlen / 0.6))):
                    lp[wuv].uv = (uu, vv)
        prev, pv = ring, vlen / 0.6


if MODE == "leaf":
    chains.clear()
for i, (pts, rad) in enumerate(chains):
    tube(pts, rad, 7 if i == 0 else 5)
for pts, rad in twig_chains:
    tube(pts, rad, 4)
wme = bpy.data.meshes.new("wood")
wb.to_mesh(wme)
wb.free()
wood = bpy.data.objects.new(f"{NAME}_Wood", wme)
scene.collection.objects.link(wood)

# ---------------------------------------------------------------- ground the study (lowest point to z = 0)
allz = [v.co.z for o in (wood, foliage) for v in o.data.vertices]
dz = -min(allz)
for o in (wood, foliage):
    o.data.transform(Matrix.Translation((0, 0, dz)))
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


# cool dark interior -> warm yellow-green top. Warmer and more saturated than O003; shared by both methods.
stops = [(0.0, hexc("2E4322")), (0.22, hexc("41602A")), (0.45, hexc("638A2F")), (0.68, hexc("93AD35")),
         (0.86, hexc("BFC43E")), (1.0, hexc("DCD558"))]


def pal_fn(x, y):
    t = x / (PAL_W - 1)
    for k in range(len(stops) - 1):
        if stops[k][0] <= t <= stops[k + 1][0]:
            a, b = stops[k], stops[k + 1]
            f = (t - a[0]) / (b[0] - a[0])
            c = [a[1][i] * (1 - f) + b[1][i] * f for i in range(3)]
            break
    tip = y / (PAL_H - 1)
    m = 1.02 - 0.05 * tip
    return tuple(srgb_to_lin(min(1.0, v * m)) for v in c)


def bark_fn(x, y):
    u, v = x / 128.0, y / 128.0
    g = 0.0
    for fq, a, ph in ((4, 0.30, 0.3), (9, 0.22, 1.7), (17, 0.14, 2.9)):
        g += a * math.sin(2 * math.pi * (fq * u + 0.15 * math.sin(2 * math.pi * (v + ph * 0.2))) + ph)
    t = max(0.0, min(1.0, 0.5 + 0.42 * g))
    dark, light = hexc("625040"), hexc("947F66")
    return tuple(srgb_to_lin(dark[i] + (light[i] - dark[i]) * t) for i in range(3))


img_pal = make_image("oak_foliage_palette", PAL_W, PAL_H, pal_fn)
img_bark = make_image("oak_bark_grain", 128, 128, bark_fn)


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


wood.data.materials.append(make_mat("oak_bark", img_bark, 0.90, 0.22))
foliage.data.materials.append(make_mat("oak_foliage", img_pal, 0.78, 0.28))

root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
parts = (foliage,) if MODE == "leaf" else (wood, foliage)
if MODE == "leaf":
    bpy.data.objects.remove(wood)
for o in parts:
    o.parent = root

tag = "gate_g004_leaf" if MODE == "leaf" else "gate_g004_a"
blend = os.path.join(OUT, f"{tag}.blend")
glb = os.path.join(OUT, f"{tag}.glb")
bpy.ops.object.select_all(action="DESELECT")
for o in (root,) + parts:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True,
                          export_yup=True, export_cameras=False, export_lights=False, export_animations=False,
                          export_extras=False, export_materials="EXPORT", export_texcoords=True,
                          export_normals=True, export_colors=False, export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)

tri = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons)
ftris = tri(foliage)
wtris = tri(wood) if MODE != "leaf" else 0
info = {"study": "G004", "mode": MODE, "seed": SEED, "sprays": len(SPRAYS), "fans_per_spray": fans_per_spray,
        "leaves_per_fan": leaves_per_fan, "leaves": leaf_count, "leaf_tris_each": LEAF4_TRIS,
        "leaf_tris": ftris - volume_tris, "volume_tris": volume_tris, "twigs": len(twig_chains),
        "wood_tris": wtris, "foliage_tris": ftris, "total_tris": wtris + ftris}
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, f"{tag}_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
