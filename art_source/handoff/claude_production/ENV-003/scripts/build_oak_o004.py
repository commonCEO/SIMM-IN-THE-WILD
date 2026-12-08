"""ENV-003 oak builder, O004 line (Fable). Deterministic: same seed and parameters give the same mesh.
O001 to O003 stay rebuildable from their own scripts; this file answers Codex's G005b review (d36674b): one whole-oak
REVIEW proof built from the corrected G005b authored clusters.

Run headless:
  blender -b --factory-startup --python-exit-code 1 -P build_oak_o004.py -- <out_dir> <version> [seed] [control]

  control (optional, the word "control"): same geometry, but every leaf keeps its held template colour instead of
  the t1v authored colour roles. Written as oak_<ver>_control.glb so the dark control stays testable.

Builds, in Blender Z-up metres with the trunk base at the origin:
  ENV003_Oak_<ver>            identity root empty
    ENV003_Oak_<ver>_Trunk     O003 skin-modifier trunk, limbs and roots; materials oak_bark and oak_bark_moss
    ENV003_Oak_<ver>_Foliage   G005b clusters (t1, t2, t3) over the O003 branch masses, plus small dark interior
                               volumes that only show in the gaps; material oak_foliage

Kept from O003: trunk, fork, limbs, the six lobe centres (the branch masses), pivot, review envelope 4.2 x 3.8 x 4.5.
Changes from O003:
  - foliage is about 40 to 44 copies of the three corrected G005b templates, each with all 10 full 64-triangle
    leaves (no decimation), varied by template, scale, lean and turn; leaves are not regenerated per cluster;
  - each cluster's lean follows its branch direction (outward from the trunk), with a deliberate turn;
  - colour: t1v's authored roles on t1, the same roles mapped onto t2 and t3 by each leaf's role, plus a per-cluster
    height shift (warmer upper mass, cooler lower clusters, no warm tops low down);
  - gaps are left where branch masses meet; the dark interior volumes are smaller than O003's;
  - root ends are broad and rounded and dip under the ground instead of ending in pointed spurs.
No external files are read; all textures are generated here and embedded.
"""
import bpy, bmesh, math, random, sys, os, json
from mathutils import Vector, Matrix, noise

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
VER = argv[1] if len(argv) > 1 else "O004"
SEED = int(argv[2]) if len(argv) > 2 else 7
os.makedirs(OUT, exist_ok=True)
rng = random.Random(SEED)
UP = Vector((0, 0, 1))
TARGET = {"x": 4.2, "y": 3.8, "z": 4.5}
NAME = f"ENV003_Oak_{VER}"
# O004 parameters
N_CLUSTERS = 44       # spread over the lobes by area
S_MIN, S_MAX = 1.55, 1.95   # cluster scale against the G005b template (leaf unit LS = 0.30 m)
SPACING = 0.62        # minimum centre distance as a fraction of the two cluster radii (below 1: clusters interlock)
JUNCTION_GAP = 1.06   # clusters stay this far outside the other lobes, leaving gaps where masses meet
DZ_MIN = -0.45        # no clusters on the underside of a lobe
CORE_K = 0.74         # interior volume size against its lobe (0 = none)
CONTROL = len(argv) > 3 and argv[3] == "control"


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
    (Vector((1.08, -0.28, 2.74)), 0.84, 0.96),  # B  right shoulder
    (Vector((-1.04, 0.26, 2.70)), 0.78, 0.96),  # C  left shoulder, a little lower
    (Vector((0.05, 1.05, 2.80)), 0.80, 0.96),   # D  back
    (Vector((-0.40, -0.92, 2.80)), 0.56, 0.92), # E  small front lobe, raised in O003 to show the trunk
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

ROOT_STARTS = []
root_specs = [(10, 0.82, 0.30), (58, 0.58, 0.24), (112, 0.72, 0.28), (165, 0.54, 0.23), (214, 0.78, 0.29),
              (268, 0.52, 0.22), (318, 0.66, 0.26)]
for k, (az, ln, r) in enumerate(root_specs):
    # O003: each root is its own short skin chain starting inside the trunk. Joining all roots at one hub node made
    # the skin modifier build layered square shelves at the base (the "slab" in O002).
    hub = add_node(from_az_el(az, 0) * 0.16 + Vector((0, 0, 0.30 if k % 2 == 0 else 0.22)), r * 1.05)
    ROOT_STARTS.append(hub)
    a = from_az_el(az + rng.uniform(-8, 8), 0)
    mid = add_node(a * ln * 0.46 + Vector((0, 0, 0.10)), r * 0.82)
    # O004: a broad, rounded end that dips under the ground; the ground cut leaves a soft flare, not a spur
    end = add_node(a * ln * 0.94 + Vector((0, 0, -0.20)), r * 0.42)
    edges += [(hub, mid), (mid, end)]
    TRUNK_IDS |= {hub, mid, end}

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


# ---------------------------------------------------------------- foliage: G005b authored clusters on the crown
PAL_W, PAL_H = 16, 8
fbm = bmesh.new()
fuv = fbm.loops.layers.uv.new("UVMap")


def pal_uv(col, row):
    col = max(0.0, min(PAL_W - 1.0, col))
    row = max(0.0, min(PAL_H - 1.0, row))
    return ((int(col) + 0.5) / PAL_W, (int(row) + 0.5) / PAL_H)


# Copied verbatim from build_foliage_gate_g005b.py: the G004 master leaf, the corrected templates t1 to t3 and
# the t1v authored-colour roles.
BACK_DARK = 3   # palette columns the underside sits below the top (as G002 to G004)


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



# ---------------------------------------------------------------- templates: every leaf placed by hand
LS = 0.30   # leaf unit in metres (the G004 close-view leaf length); all lengths and roots below are in LS
# Leaf: (sub-root, (dx, dy, dz) from it, yaw deg, pitch deg, roll rad, length, width, light, droop)
#   yaw 0 = +X (lean side), -90 = towards the reference camera; pitch > 0 rises, < 0 rolls down.
#   light is the palette position (0 cool and dark .. 1 warm); width is a fraction of length.
TEMPLATES = {
    "t1": {
        "note": "G005 t1 with the G005b corrections: back leaf shortened and lowered under the top outline; side leaves rolled to show their faces",
        "roots": {"A": (0.0, 0.0, 0.0), "B": (0.22, -0.04, 0.04), "C": (-0.18, 0.08, 0.0)},
        "leaves": [
            ("C", (0.12, -0.08, 0.02), 92, 8, 0.00, 0.46, 0.90, 0.50, 0.10),       # back, short, tucked under the cross (was 0.60 at +20 deg)
            ("B", (0, 0.08, -0.06), 62, -40, -0.15, 0.86, 0.88, 0.40, 0.24),      # back right, rolling down (closes the back)
            ("C", (0, 0, 0), 172, -34, -0.30, 0.86, 0.88, 0.44, 0.22),    # left side, face turned to the front (roll was +0.20)
            ("B", (0, 0, 0), -8, -32, 0.25, 1.00, 0.88, 0.50, 0.24),      # lean side, long, face turned to the front (was -0.20)
            ("A", (0, 0, 0), -128, -40, 0.25, 0.90, 0.88, 0.42, 0.24),    # front left, rolling down
            ("B", (0, 0, 0), -62, -42, -0.20, 0.98, 0.90, 0.46, 0.26),    # front right, rolling down
            ("A", (0, -0.06, -0.14), -95, -58, 0.00, 0.74, 0.82, 0.34, 0.14),   # tucked under the front
            ("C", (0, 0, 0.12), -38, -18, 0.10, 0.76, 0.88, 0.56, 0.18),  # shoulder, crosses to the front right
            ("B", (0, 0, 0.12), -148, -20, -0.10, 0.72, 0.88, 0.58, 0.18),  # shoulder, crosses to the front left
            ("A", (0.04, 0.04, 0.22), -25, -14, 0.00, 0.62, 0.92, 0.78, 0.14),  # warm leaf on the cross
        ],
    },
    "t2": {
        "note": "G005 t2 with the G005b corrections: no height step between sub-roots (no waist), longer and shallower lower leaves, short back leaf, side leaves rolled",
        "roots": {"A": (0.0, 0.0, 0.0), "B": (-0.08, 0.12, 0.0), "C": (0.14, -0.06, -0.02)},
        "leaves": [
            ("B", (0.06, -0.10, 0.04), 86, 10, 0.00, 0.46, 0.90, 0.50, 0.10),  # back, short, under the top leaves (was 0.62 at +22 deg)
            ("B", (-0.04, 0.04, -0.06), 140, -36, 0.20, 0.90, 0.88, 0.40, 0.24),   # back left, rolling down, longer
            ("C", (0, 0.08, -0.04), 62, -38, -0.10, 0.88, 0.88, 0.40, 0.24),   # back right, rolling down: added to close the back
            ("C", (0, 0, 0), 15, -32, 0.30, 0.94, 0.86, 0.44, 0.22),     # right side, longer, face to the front (roll was -0.20)
            ("A", (0, 0, 0), -150, -34, -0.30, 0.96, 0.88, 0.44, 0.24),  # front left, longer, face to the front (was +0.20)
            ("C", (0, 0, 0), -72, -40, -0.10, 0.96, 0.88, 0.42, 0.26),   # front right, longer and shallower
            ("A", (-0.04, -0.06, -0.12), -112, -60, 0.00, 0.72, 0.82, 0.32, 0.14),
            ("B", (0, 0, 0.08), -82, -24, 0.15, 0.70, 0.88, 0.58, 0.20),  # leaf over the top to the front, shorter
            ("C", (0, 0, 0.10), 125, 4, -0.20, 0.56, 0.88, 0.56, 0.10),   # crosses it towards the back
            ("B", (0.04, -0.06, 0.20), -40, -12, 0.00, 0.60, 0.92, 0.76, 0.14),  # warm leaf
        ],
    },
    "t3": {
        "note": "G005 t3 with the G005b corrections: far-side top leaves shortened and lowered, far-side lower leaves lengthened and shallower, side leaves rolled",
        "roots": {"A": (0.0, 0.0, 0.0), "B": (-0.24, -0.02, -0.02), "C": (0.18, 0.10, 0.02)},
        "leaves": [
            ("C", (0, 0.06, -0.06), 80, -36, 0.00, 0.86, 0.88, 0.40, 0.24),       # back, rolling down (closes the back)
            ("C", (0, 0, 0), 18, -30, 0.30, 0.82, 0.86, 0.44, 0.22),     # right side, face to the front (roll was -0.20)
            ("B", (0, 0, 0), 162, -34, -0.30, 1.02, 0.88, 0.48, 0.26),   # left side, face to the front (was +0.20)
            ("B", (0, 0, 0), -148, -36, 0.20, 1.00, 0.88, 0.42, 0.26),   # far-side front left, longer and shallower (was 0.92 at -44)
            ("A", (0, 0, 0), -88, -34, 0.00, 0.96, 0.88, 0.44, 0.26),    # front, longer and shallower (was 0.92 at -40)
            ("B", (0.06, -0.06, -0.12), -128, -58, 0.00, 0.72, 0.82, 0.32, 0.14),
            ("C", (0, 0, 0.10), -168, -24, 0.10, 0.70, 0.88, 0.56, 0.20),  # long leaf across the top, shortened (was 0.86 at -16)
            ("A", (0, 0.04, 0.08), 128, -6, -0.10, 0.52, 0.88, 0.54, 0.10),  # crosses towards the back, lowered (was 0.58 at +12)
            ("B", (0.10, 0, 0.16), -62, -16, 0.00, 0.64, 0.92, 0.74, 0.14),   # warm leaf
            ("C", (0, -0.02, 0.14), -28, -20, 0.00, 0.56, 0.90, 0.68, 0.14),  # smaller warm leaf
        ],
    },
}

# Authored-colour variant (G005b): the EXACT t1 geometry with a different per-leaf colour design. Only the palette
# column each leaf samples changes, plus a base-to-tip shift inside each leaf (the base, which sits inside the clump,
# samples COLSH palette columns cooler than the tip). The palette texture and the material are unchanged.
# Per leaf in t1 order: (light, colsh). Several upper and shoulder leaves warm, middle greens through the clump,
# deep cool greens kept for the inner lower overlap.
VARIANTS = {
    "t1v": {"base": "t1", "colors": [
        (0.72, -2.0),   # back, short: upper middle green
        (0.40, -1.5),   # back right, rolling down: cool lower
        (0.64, -2.0),   # left side: middle green
        (0.80, -2.5),   # lean side, long: warm shoulder
        (0.58, -2.0),   # front left, rolling down: middle green
        (0.66, -2.5),   # front right, rolling down: middle green
        (0.24, 0.0),    # tucked under the front: deep cool
        (0.90, -2.5),   # shoulder: warm
        (0.86, -2.5),   # shoulder: warm
        (0.97, -2.0),   # top leaf on the cross: warmest
    ]},
}


def leaf_axes(yaw, pitch, roll):
    yv, pv = math.radians(yaw), math.radians(pitch)
    ax = Vector((math.cos(yv) * math.cos(pv), math.sin(yv) * math.cos(pv), math.sin(pv)))
    return ax, rotate(unit(UP - ax * UP.dot(ax)), ax, roll)


def role_colour(lt):
    """t1v's authored colour roles, applied to t2 and t3 by each leaf's role in the held template (its control
    light): tucked-under leaves deep cool, lower leaves cool, sides middle green, upper sides upper-middle,
    shoulders warm, the leaf on the cross warmest. Returns (light, colsh) as in G005b."""
    if lt < 0.36:
        return 0.24, 0.0
    if lt < 0.41:
        return 0.40, -1.5
    if lt < 0.47:
        return 0.62, -2.0
    if lt < 0.53:
        return 0.74, -2.0
    if lt < 0.65:
        return 0.88, -2.5
    return 0.96, -2.0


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


zmin_c = min(c.z - R * 0.8 for c, R, s in LOBES)
zmax_c = max(c.z + R * 0.8 for c, R, s in LOBES) + 0.4

# Cluster placement: a separate random stream, so the O003 skeleton above is unchanged. Clusters sit on the outer
# surface of each lobe; a lobe's clusters stay off the other lobes' surfaces (JUNCTION_GAP), which leaves
# irregular gaps where the branch masses meet. Scale grows with height (bigger, warmer upper mass).
crng = random.Random(SEED * 1000 + 4)
CLUSTER_SCALE = (S_MIN, S_MAX)
total_area = sum(R * R for c, R, s in LOBES)
clusters = []   # (p, n, s, li, hz, tid)
for li, (c, R, sq) in enumerate(LOBES):
    want = max(2, round(N_CLUSTERS * R * R / total_area))
    got, tries = 0, 0
    while got < want and tries < 20000:
        tries += 1
        d = unit(Vector((crng.gauss(0, 1), crng.gauss(0, 1), crng.gauss(0, 1))))
        if d.z < DZ_MIN:
            continue
        p = lobe_point(li, d)
        if inside_other(p, li, JUNCTION_GAP):
            continue
        hz = max(0.0, min(1.0, (p.z - zmin_c) / (zmax_c - zmin_c)))
        s = crng.uniform(*CLUSTER_SCALE) * (0.86 + 0.26 * hz)
        rad = 0.82 * LS * s
        if any((p - q).length < SPACING * (rad + 0.82 * LS * sj) for q, _, sj, _, _, _ in clusters):
            continue
        nrm = unit(Vector((d.x / R, d.y / R, d.z / (R * 0.80 * sq))))
        clusters.append((p, nrm, s, li, hz, None))
        got += 1

# Template per cluster: a shuffled, balanced deck (t1 / t2 / t3), so neighbours rarely repeat one figure.
deck = []
while len(deck) < len(clusters):
    blk = ["t1", "t2", "t3"]
    crng.shuffle(blk)
    deck += blk
clusters = [(p, n, s, li, hz, deck[k]) for k, (p, n, s, li, hz, _) in enumerate(clusters)]

leaf_count = 0
cluster_log = []
for ci, (p, n, s, li, hz, tid) in enumerate(clusters):
    # Up axis: between the crown normal and world up, so top clusters face up and side clusters face out.
    u = unit(n * 0.95 + UP * 0.30 + Vector((crng.gauss(0, 0.08), crng.gauss(0, 0.08), 0)))
    # Lean (+X of the template): outward from the trunk axis, along the branch, with a deliberate turn.
    out = Vector((p.x, p.y, 0.0)) + n * 0.6
    out = unit(out - u * out.dot(u))
    lean = rotate(out, u, math.radians(crng.uniform(-40, 40)))
    side = u.cross(lean).normalized()
    R3 = Matrix((lean, side, u)).transposed()            # columns: local X, Y, Z
    base = p + n * (0.10 * LS * s)
    tp = TEMPLATES[tid]
    off = 0.32 * (hz - 0.5) + 0.06 * n.z + crng.uniform(-0.04, 0.04)
    # Within one cluster the authored roles keep their order but their spread is reduced (more on the low clusters),
    # so the warmest leaf at each cluster's centre does not repeat as a bright dot across the crown.
    roles = [VARIANTS["t1v"]["colors"][k] if tid == "t1" else role_colour(lf[7]) for k, lf in enumerate(tp["leaves"])]
    rmean = sum(r[0] for r in roles) / len(roles)
    spread = 0.55 + 0.30 * hz
    for k, (rid, o, yaw, pitch, roll, lk, wk, lt, dr) in enumerate(tp["leaves"]):
        ax, nr = leaf_axes(yaw, pitch, roll)
        r0 = (Vector(tp["roots"][rid]) + Vector(o)) * LS + ax * (0.06 * LS)
        if CONTROL:
            light, cs = lt, 0.0
        else:
            light, cs = roles[k]
            light = rmean + spread * (light - rmean)
        light = light + off
        if hz < 0.35:
            light = min(light, 0.78)                       # no warm tops on the low, shaded clusters
        light = max(0.0, min(1.0, light))
        add_leaf4(fbm, fuv, base + R3 @ (r0 * s), R3 @ ax, R3 @ nr, LS * s * lk, LS * s * lk * wk, light, dr, 0.20, cs)
        leaf_count += 1
    cluster_log.append({"template": tid, "lobe": "ABCDEF"[li], "scale": round(s, 3), "height01": round(hz, 3)})


def add_core(li, k):
    """Dark closed interior volume per branch mass, small enough to sit inside the clusters; it is only meant to
    show through the gaps, deep cool green below and middle green above."""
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
            dz = (lp.vert.co.z - c.z) / (R * 0.8)
            lp[fuv].uv = pal_uv(2.5 + 2.0 * max(-1.0, min(1.0, dz)), 3)


if CORE_K > 0:
    for li in range(len(LOBES)):
        add_core(li, CORE_K)

# A few short secondary branches out to the lowest clusters of each mass, so wood shows in the junction gaps.
for li in range(len(LOBES)):
    mine = sorted([k for k in range(len(clusters)) if clusters[k][3] == li], key=lambda k: clusters[k][0].z)[:2]
    for k in mine:
        p, n, s = clusters[k][:3]
        chain_to(limb_ends[li][-1], p - n * 0.25, nodes[limb_ends[li][-1]][1] * 0.75, 0.03, 2, 0.05)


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
    sv.use_root = (i == n_base) or (i in ROOT_STARTS)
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
for i in ROOT_STARTS:
    cum[i] = nodes[i][0].z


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


# G005b palette: cool dark interior -> warm yellow-green top (unchanged from the G001 to G005b studies).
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
foliage.data.materials.append(make_mat("oak_foliage", img_pal, 0.78, 0.28))

root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
for o in (trunk, foliage):
    o.parent = root

# ---------------------------------------------------------------- save and export
blend = os.path.join(OUT, f"oak_{VER.lower()}{'_control' if CONTROL else ''}.blend")
glb = os.path.join(OUT, f"oak_{VER.lower()}_{'control' if CONTROL else 'game'}.glb")
bpy.ops.object.select_all(action="DESELECT")
for o in (root, trunk, foliage):
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True,
                          export_yup=True, export_cameras=False, export_lights=False, export_animations=False,
                          export_extras=False, export_materials="EXPORT", export_texcoords=True,
                          export_normals=True, export_colors=False, export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)

tri = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons)
import hashlib
geo = hashlib.sha256(json.dumps([[round(c, 6) for c in v.co] for o in (trunk, foliage)
                                 for v in o.data.vertices]).encode()).hexdigest()
info = {"version": VER, "seed": SEED, "control_colours": CONTROL, "geometry_sha256": geo, "clusters": len(clusters),
        "clusters_by_template": {t: sum(1 for c in cluster_log if c["template"] == t) for t in ("t1", "t2", "t3")},
        "leaves": leaf_count, "leaf_tris_each": LEAF4_TRIS, "moss_faces": moss_faces,
        "trunk_tris": tri(trunk), "foliage_tris": tri(foliage), "total_tris": tri(trunk) + tri(foliage),
        "scale_xyz": [sx, sy, sz], "pre_fit_size": [round(size.x, 3), round(size.y, 3), round(mx.z, 3)],
        "params": {"N_CLUSTERS": N_CLUSTERS, "S_MIN": S_MIN, "S_MAX": S_MAX, "SPACING": SPACING,
                   "JUNCTION_GAP": JUNCTION_GAP, "DZ_MIN": DZ_MIN, "CORE_K": CORE_K}, "cluster_list": cluster_log}
print("BUILD_INFO", json.dumps({k: v for k, v in info.items() if k != "cluster_list"}))
tag = f"oak_{VER.lower()}{'_control' if CONTROL else ''}"
with open(os.path.join(OUT, f"{tag}_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
