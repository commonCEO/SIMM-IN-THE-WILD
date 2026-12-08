"""ENV-003 oak builder, O005 line (Fable). Deterministic: same seed and parameters give the same meshes.
O001 to O004 stay rebuildable from their own scripts; this file answers Codex's native O004 review (2043d06).

Run headless:
  blender -b --factory-startup --python-exit-code 1 -P build_oak_o005.py -- <out_dir> <version> [seed]

Writes two GLBs from ONE authored crown:
  oak_<ver>_review.glb  high-fidelity REVIEW mesh: every leaf is the full 64-triangle G004/G005b master leaf
  oak_<ver>_game.glb    game variant: the same leaves, simplified ONLY where the build's own visibility pass shows
                        them covered or interior; silhouette and upper visible leaves stay full masters
Both: ENV003_Oak_<ver> identity root, ENV003_Oak_<ver>_Trunk (oak_bark, oak_bark_moss),
ENV003_Oak_<ver>_Foliage (oak_foliage). Blender Z-up metres, trunk base at the origin.

Kept from O004: O003 skeleton code and seed (trunk, fork, limbs, lobe centres), the fit factors of O004 (held, not
refitted, so trunk placement and crown envelope match O004 for a matched comparison), the G005b leaf and
templates, O004's authored colour roles and height shift, the rounded root ends.
Changes from O004:
  - authored CLUMPS: each crown clump is an explicit recipe of two or three DIFFERENT G005b templates at different
    scales, offsets, turns and outward tilts, so one clump has 20 to 30 smaller leaf ends instead of 10 big ones;
    the recipes rotate across the crown, so no single template repeats as a flower;
  - clump scale is about 0.6 of O004's cluster scale (smaller leaves, more of them);
  - wider gaps where branch masses meet;
  - a visibility pass (flat ID render, no lighting) from five cameras decides the game simplification and measures
    how many pixels of the dark interior volumes show (core holes).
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
# O005 parameters
N_CLUMPS = 40          # spread over the lobes by area
S_MIN, S_MAX = 0.98, 1.22   # clump scale against the G005b template (O004 clusters were 1.55 to 1.95)
SPACING = 0.60         # minimum clump centre distance as a fraction of the two clump radii
JUNCTION_GAP = 1.08    # clumps stay this far outside the other lobes (O004: 1.06), opening gaps between masses
DZ_MIN = -0.45         # no clumps on the underside of a lobe
CORE_K = 0.66          # interior volume size against its lobe (O004: 0.74)
FIT = (1.0361124308834972, 1.0482016816626272, 1.046061268710021)   # O004's fit factors, held
# Visibility pass and game simplification
VIS_RES = 900
VIS_VIEWS = {"front": (-90, 8), "ref": (-90, 42), "alt": (40, 22), "ref_l": (-60, 42), "ref_r": (-120, 42)}
VIS_BOX = (-2.2, -1.8, -0.05, 2.2, 2.2, 4.6)   # the review render camera box (render_tree.py)
VIS_MIN_PX = 2         # a leaf with fewer pixels than this in every view counts as covered
INNER_SPACING = 0.23   # inner leaf layer: spacing on the interior volume (m)
INNER_LEAF = 0.32      # inner leaf length (m)
GAME_MAX_TRIS = 35000
CONTROL = False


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


def outline_k(k):
    pts = []
    for i in range(k):
        t = 2 * math.pi * i / k
        c, s = math.cos(t), math.sin(t)
        x = 1.0 - (0.5 - 0.5 * math.copysign(abs(c) ** (2 / SE_N), c))
        taper = 0.62 + 0.38 * x ** 0.7
        y = 0.5 * math.copysign(abs(s) ** (2 / SE_N), s) * taper
        pts.append((x, y))
    return pts


# Leaf LODs: (outline, rings). "full" is the master leaf exactly (64 triangles). "mid": 10-point outline of the same
# superellipse, raised centre straight to the rim, lens underside (20 triangles). "low": 6 points (12 triangles),
# used only for leaves no camera sees.
LEAF_LOD = {"full": (None, RINGS), "mid": (outline_k(10), [1.0]), "low": (outline_k(6), [1.0])}
LOD_TRIS = {"full": 64, "mid": 20, "low": 12}


def add_leaf4(bm, uvl, base, axis, nrm, L, W, light, droop, bulge, colsh=0.0, lod="full"):
    axis = unit(axis)
    nrm = unit(nrm - axis * nrm.dot(axis))
    side = nrm.cross(axis).normalized()
    col = 2 + light * 13
    made = []

    def place(x, y, h):
        return base + axis * (x * L) + side * (y * W) + nrm * h - nrm * (droop * L * x * x)

    outl, rngs = LEAF_LOD[lod]
    outl = outl or OUT4
    cx = CEN_U
    ctop = bm.verts.new(place(cx, 0.0, bulge * W))
    rings = []
    for s in rngs:
        ring = []
        for x, y in outl:
            px, py = cx + s * (x - cx), s * y
            h = bulge * W * (1.0 - s ** 2.2)                            # convex: high centre, falls to the rim
            ring.append((bm.verts.new(place(px, py, h)), px))
        rings.append(ring)
    cbot = bm.verts.new(place(cx, 0.0, -0.22 * bulge * W))             # shallow lens underside

    def face(vl, dc):
        f = bm.faces.new([v for v, _ in vl])
        made.append(f)
        f.smooth = True
        for lp, (_, u) in zip(f.loops, vl):
            lp[uvl].uv = pal_uv(col + dc + colsh * (1 - u), u * (PAL_H - 1) + 0.2)
    n = len(outl)
    r0, r1 = rings[0], rings[-1]
    for k in range(n):
        a, b = k, (k + 1) % n
        face(((ctop, cx), r0[b], r0[a]), 0)
        if len(rings) > 1:
            face((r0[a], r0[b], r1[b], r1[a]), 0)
    for k in range(n):
        a, b = k, (k + 1) % n
        face(((cbot, cx), r1[a], r1[b]), -BACK_DARK)
    return made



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

# Clump placement: a separate random stream, so the O003 skeleton above is unchanged. Clumps sit on the outer surface
# of each lobe and stay off the other lobes' surfaces (JUNCTION_GAP), which leaves gaps where the masses meet.
#
# CLUMP RECIPES (authored): each clump is two or three DIFFERENT corrected G005b templates. Entry:
#   (template, scale against the clump, (dx, dy, dz) in clump units of LS, turn deg about the clump's up axis,
#    outward tilt deg of that template's up axis towards its own offset)
# dx runs along the clump's lean (outward along its branch), dy across it, dz along the clump's up (out of the crown).
# The first entry is the clump's crown; the others sit lower on its flanks, turned and tilted outward, so the
# clump is a soft rounded group of 20 to 30 leaf ends rather than one 10-leaf flower.
CLUMP_RECIPES = {
    "k1": [("t1", 1.00, (0.00, 0.00, 0.00), 0, 0), ("t3", 0.80, (0.62, -0.20, -0.16), 150, 28),
           ("t2", 0.72, (-0.48, 0.36, -0.20), -105, 30)],
    "k2": [("t2", 1.00, (0.00, 0.00, 0.00), 0, 0), ("t1", 0.82, (0.58, 0.30, -0.14), 165, 26)],
    "k3": [("t3", 1.00, (0.00, 0.00, 0.00), 0, 0), ("t2", 0.78, (0.55, -0.32, -0.18), -140, 30),
           ("t1", 0.66, (-0.30, -0.52, -0.24), 70, 34)],
    "k4": [("t1", 0.92, (0.10, 0.10, 0.02), 30, 0), ("t3", 0.86, (-0.50, -0.18, -0.10), 190, 22)],
    "k5": [("t2", 0.94, (0.00, 0.00, 0.00), 0, 0), ("t3", 0.76, (0.40, 0.48, -0.16), 120, 28),
           ("t1", 0.70, (0.52, -0.40, -0.22), -60, 32)],
}
OFFSET_K = 1.5   # spread of the flank templates: recipe dx and dy are multiplied by this (broad, soft groups)
CLUMP_R = 1.55   # clump footprint radius in LS x clump scale (a single O004 template was 0.82)

crng = random.Random(SEED * 1000 + 5)
# Clumps per lobe by its EXPOSED area (the part of its surface outside the other lobes), so the heavily overlapped
# lobes do not get clumps that would all be rejected, and the open surfaces are not left thin.
def exposed(li, n=600):
    c, R, sq = LOBES[li]
    k = 0
    for j in range(n):
        z = 1 - 2 * (j + 0.5) / n
        t = j * 2.399963
        d = Vector((math.sqrt(1 - z * z) * math.cos(t), math.sqrt(1 - z * z) * math.sin(t), z))
        if d.z >= DZ_MIN and not inside_other(lobe_point(li, d), li, JUNCTION_GAP):
            k += 1
    return R * R * k / n


expo = [exposed(li) for li in range(len(LOBES))]
clumps = []   # (p, n, s, li, hz, recipe)
for li, (c, R, sq) in enumerate(LOBES):
    want = max(2, round(N_CLUMPS * expo[li] / sum(expo)))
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
        s = crng.uniform(S_MIN, S_MAX) * (0.86 + 0.26 * hz)
        if any((p - q).length < SPACING * CLUMP_R * LS * (s + sj) for q, _, sj, _, _, _ in clumps):
            continue
        nrm = unit(Vector((d.x / R, d.y / R, d.z / (R * 0.80 * sq))))
        clumps.append((p, nrm, s, li, hz, None))
        got += 1

# Recipe per clump: a shuffled, balanced deck of the five recipes, so neighbours rarely repeat.
deck = []
while len(deck) < len(clumps):
    blk = sorted(CLUMP_RECIPES)
    crng.shuffle(blk)
    deck += blk
clumps = [(p, n, s, li, hz, deck[k]) for k, (p, n, s, li, hz, _) in enumerate(clumps)]

LEAVES = []        # every leaf of the crown: {"args": add_leaf4 arguments after bm and uvl, "hz", "clump"}
clump_log = []
for ci, (p, n, s, li, hz, rk) in enumerate(clumps):
    # Clump frame as O004: up between the crown normal and world up; lean outward along the branch, with a turn.
    u = unit(n * 0.95 + UP * 0.30 + Vector((crng.gauss(0, 0.08), crng.gauss(0, 0.08), 0)))
    out = Vector((p.x, p.y, 0.0)) + n * 0.6
    out = unit(out - u * out.dot(u))
    lean = rotate(out, u, math.radians(crng.uniform(-40, 40)))
    side = u.cross(lean).normalized()
    R3 = Matrix((lean, side, u)).transposed()
    origin = p + n * (0.10 * LS * s)
    # O004 colour roles, held: height shift per clump, reduced spread inside each template.
    off = 0.32 * (hz - 0.5) + 0.06 * n.z + crng.uniform(-0.04, 0.04)
    spread = 0.55 + 0.30 * hz
    for si, (tid, ss, dxyz, turn, tilt) in enumerate(CLUMP_RECIPES[rk]):
        sc = s * ss
        Rt = Matrix.Rotation(math.radians(turn), 3, "Z")
        hor = Vector((dxyz[0], dxyz[1], 0.0))
        Rtl = Matrix.Rotation(math.radians(tilt), 3, unit(Vector((0, 0, 1)).cross(hor))) if (tilt and hor.length > 1e-6) \
            else Matrix.Identity(3)
        Rs = R3 @ Rtl @ Rt
        sub = origin + R3 @ (Vector((dxyz[0] * OFFSET_K, dxyz[1] * OFFSET_K, dxyz[2])) * LS * s)
        tp = TEMPLATES[tid]
        roles = [VARIANTS["t1v"]["colors"][k] if tid == "t1" else role_colour(lf[7]) for k, lf in enumerate(tp["leaves"])]
        rmean = sum(r[0] for r in roles) / len(roles)
        for k, (rid, o, yaw, pitch, roll, lk, wk, lt, dr) in enumerate(tp["leaves"]):
            ax, nr = leaf_axes(yaw, pitch, roll)
            r0 = (Vector(tp["roots"][rid]) + Vector(o)) * LS + ax * (0.06 * LS)
            light, cs = roles[k]
            light = rmean + spread * (light - rmean) + off - 0.05 * si    # flank templates a touch cooler
            if hz < 0.35:
                light = min(light, 0.78)
            light = max(0.0, min(1.0, light))
            LEAVES.append({"args": (sub + Rs @ (r0 * sc), Rs @ ax, Rs @ nr, LS * sc * lk, LS * sc * lk * wk,
                                    light, dr, 0.20, cs), "hz": hz, "clump": ci})
    clump_log.append({"recipe": rk, "lobe": "ABCDEF"[li], "scale": round(s, 3), "height01": round(hz, 3)})
leaf_count = len(LEAVES)

# Inner leaf layer: dark, deep leaves shingled over each interior volume, so a gap between clumps shows overlapping
# leaf shapes in shadow colours instead of a smooth dark surface. They are the 20-triangle "mid" leaf in BOTH the
# review and the game mesh (deep, dark and only seen through gaps); this is stated in the notes.
INNER_K = CORE_K + 0.05
irng = random.Random(SEED * 1000 + 6)
inner_count = 0
for li, (c, R, sq) in enumerate(LOBES):
    rz = R * 0.80 * sq
    area = 4 * math.pi * ((R * INNER_K) ** 2 * 0.6 + (R * INNER_K) * (rz * INNER_K) * 0.4)
    n = max(8, round(area / INNER_SPACING ** 2))
    for j in range(n):
        z = 1 - 2 * (j + 0.5) / n
        t = j * 2.399963 + li
        d = Vector((math.sqrt(1 - z * z) * math.cos(t), math.sqrt(1 - z * z) * math.sin(t), z))
        if d.z < -0.6:
            continue
        p = c + Vector((d.x * R, d.y * R, d.z * rz)) * INNER_K
        if any(lj != li and ((p - cj).x / (Rj * INNER_K)) ** 2 + ((p - cj).y / (Rj * INNER_K)) ** 2 +
               ((p - cj).z / (Rj * 0.80 * sqj * INNER_K)) ** 2 < 1.0 for lj, (cj, Rj, sqj) in enumerate(LOBES)):
            continue
        nn = unit(Vector((d.x / R, d.y / R, d.z / rz)))
        tang = unit(Vector((0, 0, -1)) - nn * (-nn.z))
        if tang.length < 1e-6 or abs(nn.z) > 0.97:
            tang = perp(nn)
        tang = rotate(tang, nn, math.radians(irng.uniform(-60, 60)))
        ax = unit(tang + nn * 0.35)
        L = INNER_LEAF * irng.uniform(0.88, 1.12)
        hz = max(0.0, min(1.0, (p.z - zmin_c) / (zmax_c - zmin_c)))
        light = 0.22 + 0.20 * hz + irng.uniform(-0.03, 0.03)   # shadow greens, not near-black
        LEAVES.append({"args": (p, ax, nn, L, L * 0.86, light, 0.12, 0.20, 0.0), "hz": hz, "clump": -1 - li,
                       "inner": True})
        inner_count += 1


def add_core(fbm, fuv, li, k):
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



# A few short secondary branches out to the lowest clusters of each mass, so wood shows in the junction gaps.
for li in range(len(LOBES)):
    mine = sorted([k for k in range(len(clumps)) if clumps[k][3] == li], key=lambda k: clumps[k][0].z)[:2]
    for k in mine:
        p, n, s = clumps[k][:3]
        chain_to(limb_ends[li][-1], p - n * 0.25, nodes[limb_ends[li][-1]][1] * 0.75, 0.03, 2, 0.05)




def build_foliage(name, lods):
    """One foliage mesh from the recorded leaves; lods[i] is the LOD of leaf i, or None to leave it out."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    for rec, lod in zip(LEAVES, lods):
        if lod is not None:
            add_leaf4(bm, uvl, *rec["args"], lod=lod)
    if CORE_K > 0:
        for li in range(len(LOBES)):
            add_core(bm, uvl, li, CORE_K)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


foliage = bpy.data.objects.new(f"{NAME}_Foliage", build_foliage("foliage_review",
                                                                 ["mid" if r.get("inner") else "full" for r in LEAVES]))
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
sx, sy, sz = FIT           # O004's factors, held so trunk placement and crown envelope match O004
S = Matrix.Diagonal((sx, sy, sz, 1.0))
for o in (trunk, foliage):
    o.data.transform(S)
    o.data.update()


# ---------------------------------------------------------------- visibility pass (decides the game simplification)
# Flat ID render of the fitted review crown: each leaf one unique flat colour (emission, no lighting, no
# anti-aliasing), the interior volumes one shared colour, the trunk another. Rendered with Cycles from the review
# render cameras (same box framing as render_tree.py) plus two reference-angle cameras turned 30 degrees either way.
# Per leaf and view: visible pixels, and whether it touches the background (silhouette).
import numpy as np


def cam_for(view, sc_):
    az, el = VIS_VIEWS[view]
    mn_, mx_ = Vector(VIS_BOX[:3]), Vector(VIS_BOX[3:])
    ctr, rad = (mn_ + mx_) / 2, (mx_ - mn_).length / 2
    fov = 2 * math.atan(18 / 50)
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
    cam = bpy.data.objects.new("viscam_" + view, bpy.data.cameras.new("viscam_" + view))
    cam.data.lens = 50
    cam.location = ctr + d * (rad / math.sin(fov / 2) * 1.02)
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc_.collection.objects.link(cam)
    return cam


def flat(mesh, rgb):
    a = mesh.color_attributes.new("lid", "FLOAT_COLOR", "CORNER")
    a.data.foreach_set("color", list(rgb) * len(mesh.loops))


ibm = bmesh.new()
iuv = ibm.loops.layers.uv.new("UVMap")
icol = ibm.loops.layers.float_color.new("lid")
for i, rec in enumerate(LEAVES):
    c = ((i % 256) / 255.0, (i // 256) / 255.0, 1.0, 1.0)
    for f in add_leaf4(ibm, iuv, *rec["args"], lod="full"):
        for lp in f.loops:
            lp[icol] = c
if CORE_K > 0:
    nf = len(ibm.faces)
    for li in range(len(LOBES)):
        add_core(ibm, iuv, li, CORE_K)
    ibm.faces.ensure_lookup_table()
    for fi in range(nf, len(ibm.faces)):
        for lp in ibm.faces[fi].loops:
            lp[icol] = (0.0, 0.0, 0.5, 1.0)
id_me = bpy.data.meshes.new("vis_ids")
ibm.to_mesh(id_me)
ibm.free()
id_me.transform(S)
tr_me = trunk.data.copy()
flat(tr_me, (0.0, 0.0, 0.25, 1.0))

vs = bpy.data.scenes.new("vis")
vs.render.engine = "CYCLES"
vs.cycles.device = "CPU"
vs.cycles.samples = 1
vs.cycles.use_adaptive_sampling = False
vs.cycles.use_denoising = False
vs.cycles.filter_width = 0.01
vs.cycles.max_bounces = 0
vs.cycles.seed = 0
vs.render.resolution_x = vs.render.resolution_y = VIS_RES
vs.render.resolution_percentage = 100
vs.render.image_settings.file_format = "OPEN_EXR"
vs.render.image_settings.color_depth = "32"
idmat = bpy.data.materials.new("vis_id")
idmat.use_nodes = True
nt = idmat.node_tree
for nd in list(nt.nodes):
    nt.nodes.remove(nd)
at = nt.nodes.new("ShaderNodeAttribute")
at.attribute_name = "lid"
em = nt.nodes.new("ShaderNodeEmission")
mo = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(at.outputs["Color"], em.inputs["Color"])
nt.links.new(em.outputs["Emission"], mo.inputs["Surface"])
for me_ in (id_me, tr_me):
    me_.materials.clear()
    me_.materials.append(idmat)
    vs.collection.objects.link(bpy.data.objects.new(me_.name, me_))

NL = len(LEAVES)
vis_px = {}
vis_sil = {}
vis_stats = {}
vis_maps = {}
for view in VIS_VIEWS:
    vs.camera = cam_for(view, vs)
    path = os.path.join(OUT, f"_vis_{view}.exr")
    vs.render.filepath = path
    bpy.ops.render.render(write_still=True, scene=vs.name)
    img = bpy.data.images.load(path)
    arr = np.empty(VIS_RES * VIS_RES * 4, dtype=np.float32)
    img.pixels.foreach_get(arr)
    bpy.data.images.remove(img)
    os.remove(path)
    arr = arr.reshape(VIS_RES, VIS_RES, 4)
    b = arr[..., 2]
    leaf = b > 0.75
    core = (b > 0.4) & (b < 0.6)
    trk = (b > 0.15) & (b < 0.35)
    bg = b < 0.1
    ids = (np.rint(arr[..., 0] * 255).astype(np.int64) + 256 * np.rint(arr[..., 1] * 255).astype(np.int64))
    ids = np.where(leaf, ids, 0)
    vis_px[view] = np.bincount(ids[leaf], minlength=NL)[:NL]
    nb = np.zeros_like(bg)
    nb[1:, :] |= bg[:-1, :]
    nb[:-1, :] |= bg[1:, :]
    nb[:, 1:] |= bg[:, :-1]
    nb[:, :-1] |= bg[:, 1:]
    vis_sil[view] = np.bincount(ids[leaf & nb], minlength=NL)[:NL] > 0
    vis_stats[view] = {"leaf_px": int(leaf.sum()), "core_px": int(core.sum()), "trunk_px": int(trk.sum()),
                       "leaves_seen": int((vis_px[view] >= VIS_MIN_PX).sum())}
    vis_maps[view] = (ids, leaf, core, trk)

px_all = np.stack([vis_px[v] for v in VIS_VIEWS])          # views x leaves
px_max = px_all.max(axis=0)
covered = px_max < VIS_MIN_PX
MAIN = ("ref", "alt", "front")
sil_any = np.any(np.stack([vis_sil[v] for v in MAIN]), axis=0)   # outline in the three review views
px_main = np.stack([vis_px[v] for v in MAIN]).max(axis=0)
core_tris = 80 * len(LOBES) if CORE_K > 0 else 0
is_inner = np.array([bool(r.get("inner")) for r in LEAVES])

# Game rule, budget-driven and stated: covered leaves are removed; every other inner leaf stays "mid"; every other
# outer leaf starts as "mid" and the most important ones are upgraded back to the full master until the budget is
# used: first silhouette leaves (by pixel size), then the largest front-facing leaves.
trunk_tris_now = sum(len(q.vertices) - 2 for q in trunk.data.polygons)
GAME_LODS = [None if covered[i] else "mid" for i in range(NL)]
base = trunk_tris_now + core_tris + sum(LOD_TRIS[x] for x in GAME_LODS if x)
budget = GAME_MAX_TRIS - base
order = sorted([i for i in range(NL) if not covered[i] and not is_inner[i]],
               key=lambda i: (-int(sil_any[i]), -int(px_main[i]), i))
upgraded = 0
for i in order:
    if budget < LOD_TRIS["full"] - LOD_TRIS["mid"]:
        break
    GAME_LODS[i] = "full"
    budget -= LOD_TRIS["full"] - LOD_TRIS["mid"]
    upgraded += 1
sil_total = int(sum(1 for i in order if sil_any[i]))
sil_full = int(sum(1 for i in order if sil_any[i] and GAME_LODS[i] == "full"))
game_rule = {"covered_leaves": "removed", "inner_leaves": "mid", "outer_leaves_full": upgraded,
             "outer_leaves_mid": int(sum(1 for i in order if GAME_LODS[i] == "mid")),
             "silhouette_leaves_full": sil_full, "silhouette_leaves_total": sil_total,
             "priority": "silhouette in ref/alt/front first, then largest pixel size in those views",
             "smallest_full_leaf_px": int(min([px_main[i] for i in order if GAME_LODS[i] == "full"] or [0]))}

# Tier maps for the notes: each visible pixel coloured by what the game variant does with that leaf.
TIER_RGB = {"full": (0.30, 0.62, 0.30), "mid": (0.95, 0.78, 0.20), "low": (0.85, 0.15, 0.15), None: (0.85, 0.15, 0.15)}
lod_idx = np.array([["full", "mid", "low", None].index(x) for x in GAME_LODS])
pal_rgb = np.array([TIER_RGB["full"], TIER_RGB["mid"], TIER_RGB["low"], TIER_RGB[None]], dtype=np.float32)
for view in ("ref", "alt"):
    ids, leaf, core, trk = vis_maps[view]
    rgb = np.full((VIS_RES, VIS_RES, 3), 0.12, dtype=np.float32)
    rgb[leaf] = pal_rgb[lod_idx[ids[leaf]]]
    rgb[core] = (1.0, 0.0, 1.0)
    rgb[trk] = (0.42, 0.30, 0.22)
    rgba = np.concatenate([rgb, np.ones((VIS_RES, VIS_RES, 1), dtype=np.float32)], axis=2)
    tim = bpy.data.images.new(f"tiermap_{view}", VIS_RES, VIS_RES)
    tim.pixels.foreach_set(rgba.ravel())
    tim.filepath_raw = os.path.join(OUT, f"oak_{VER.lower()}_tiermap_{view}.png")
    tim.file_format = "PNG"
    tim.save()
    bpy.data.images.remove(tim)

# Clean up the pass so nothing of it reaches the blend or the GLBs.
for ob in list(vs.collection.objects):
    bpy.data.objects.remove(ob)
bpy.data.scenes.remove(vs)
for me_ in (id_me, tr_me):
    bpy.data.meshes.remove(me_)
bpy.data.materials.remove(idmat)
for cam_ in [c for c in bpy.data.cameras if c.name.startswith("viscam_")]:
    bpy.data.cameras.remove(cam_)

game_me = build_foliage("foliage_game", GAME_LODS)
game_me.transform(S)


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
mat_fol = make_mat("oak_foliage", img_pal, 0.78, 0.28)
foliage.data.materials.append(mat_fol)
game_me.materials.append(mat_fol)

root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
for o in (trunk, foliage):
    o.parent = root

# ---------------------------------------------------------------- save and export
game_obj = bpy.data.objects.new(f"{NAME}_Foliage_game", game_me)
scene.collection.objects.link(game_obj)
game_obj.parent = root


def export(path, objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True,
                              export_yup=True, export_cameras=False, export_lights=False, export_animations=False,
                              export_extras=False, export_materials="EXPORT", export_texcoords=True,
                              export_normals=True, export_colors=False, export_skins=False, export_morph=False)


tag = f"oak_{VER.lower()}"
export(os.path.join(OUT, f"{tag}_review.glb"), (root, trunk, foliage))
foliage.name = f"{NAME}_Foliage_review"
game_obj.name = f"{NAME}_Foliage"
export(os.path.join(OUT, f"{tag}_game.glb"), (root, trunk, game_obj))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{tag}.blend"), compress=True)

tri = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons)
import hashlib


def ghash(objs):
    return hashlib.sha256(json.dumps([[round(c, 6) for c in v.co] for o in objs
                                      for v in o.data.vertices]).encode()).hexdigest()


tier_counts = {k or "removed": sum(1 for x in GAME_LODS if x == k) for k in ("full", "mid", "low", None)}
by_tpl = {}
for c in clump_log:
    for e in CLUMP_RECIPES[c["recipe"]]:
        by_tpl[e[0]] = by_tpl.get(e[0], 0) + 1
info = {"version": VER, "seed": SEED, "clumps": len(clumps),
        "clumps_by_recipe": {k: sum(1 for c in clump_log if c["recipe"] == k) for k in sorted(CLUMP_RECIPES)},
        "template_instances": by_tpl, "leaves": len(LEAVES), "outer_leaves": leaf_count, "inner_leaves": inner_count, "moss_faces": moss_faces,
        "review": {"geometry_sha256": ghash((trunk, foliage)), "trunk_tris": tri(trunk), "foliage_tris": tri(foliage),
                   "total_tris": tri(trunk) + tri(foliage)},
        "game": {"geometry_sha256": ghash((trunk, game_obj)), "trunk_tris": tri(trunk), "foliage_tris": tri(game_obj),
                 "total_tris": tri(trunk) + tri(game_obj), "leaf_lods": tier_counts, "rule": game_rule},
        "lod_tris": LOD_TRIS, "core_tris": core_tris, "fit_xyz_held_from_O004": [sx, sy, sz],
        "pre_fit_size": [round(size.x, 3), round(size.y, 3), round(mx.z, 3)],
        "visibility": {"views": VIS_VIEWS, "resolution": VIS_RES, "box": VIS_BOX, "min_px": VIS_MIN_PX,
                       "per_view": vis_stats, "covered_leaves": int(covered.sum()),
                       "silhouette_leaves_ref_alt_front": int(sil_any.sum())},
        "params": {"N_CLUMPS": N_CLUMPS, "S_MIN": S_MIN, "S_MAX": S_MAX, "SPACING": SPACING, "CLUMP_R": CLUMP_R,
                   "JUNCTION_GAP": JUNCTION_GAP, "DZ_MIN": DZ_MIN, "CORE_K": CORE_K, "OFFSET_K": OFFSET_K,
                   "INNER_SPACING": INNER_SPACING, "INNER_LEAF": INNER_LEAF},
        "clump_list": clump_log}
print("BUILD_INFO", json.dumps({k: v for k, v in info.items() if k not in ("clump_list",)}))
with open(os.path.join(OUT, f"{tag}_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
leaf_rows = [{"clump": LEAVES[i]["clump"], "px": {v: int(vis_px[v][i]) for v in VIS_VIEWS},
              "inner": bool(is_inner[i]), "silhouette": bool(sil_any[i]), "game_lod": GAME_LODS[i] or "removed"} for i in range(NL)]
with open(os.path.join(OUT, f"{tag}_visibility.json"), "w") as fh:
    json.dump({"rule": game_rule, "per_view": vis_stats, "leaves": leaf_rows}, fh, separators=(",", ":"))
