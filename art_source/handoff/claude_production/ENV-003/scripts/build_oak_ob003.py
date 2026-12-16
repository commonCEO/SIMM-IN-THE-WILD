"""ENV-003 oak builder, OB003 (Fable): OB002's background oak with a new lower trunk and roots.
Answers Codex's native review at 9ffd03b: in the native clearing the back row of oaks reads as straight poles ending
in smooth, nearly identical bell shapes, and the bottom metre is the most visible part of those oaks from camp.
OB002 and every other packet stay as they are; this is a new file.
Deterministic: no random numbers; the same parameters give the same mesh.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_oak_ob003.py -- <out_dir> <oak_ob002.blend>
  blender -t 1 -b <out_dir>/oak_ob003.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/oak_ob003.glb

Kept from OB002, unchanged:
  foliage    the foliage object is appended from oak_ob002.blend as it is: the same vertices, faces, UVs, palette
             image and material settings. Only the names change to OB003.
  upper wood every face of OB002's wood whose lowest corner is at 1.20 m or higher (the upper trunk, both forks,
             limbs, boughs and twigs, and so every bough contact with the crown) is kept as it is, with its UVs.
  materials  the same two materials and two images, renamed: oak_ob003_bark and oak_ob003_foliage.
New, the wood below 1.20 m:
  trunk      one smooth surface from the ground to 0.92 m: the axis leans a few centimetres one way over the lower
             half metre and comes back under the fork; the cross-section is a little heavier to one side and a
             little oval, and the side that is heavier turns with height; the taper is uneven, with a slight waist
             at about 0.9 m and a concave flare into the ground.
  roots      five unequal rounded roots, each a tapered tube that runs down the trunk from its own height as a
             ridge, turns out over a knee at the trunk's foot, curves a little in plan and runs low along the ground
             to a toe that sinks into it. Beyond the knee a root's top stays under 1.9 times its half height, so its
             underside lies in the ground all along and no root stands off it. Their spacing round the trunk,
             their size, their length, their start height and their turn all differ, so copies turned to any yaw
             do not repeat. The trunk and the roots are joined by a smooth union, so a root
             grows out of the wood with a soft crease and the ground shows between neighbouring roots.
  surface    the field of that solid is sampled on a 12 mm grid, its zero surface taken with surface nets and
             pulled onto the field, then reduced with Blender's collapse decimation to about 4,300 triangles and cut
             at -0.02 m (as OB001's wood) and at 0.92 m. Two rings of 16 corners carry it up to the 16 corners of
             the kept wood at 1.23 to 1.39 m. A small hole left by a face the decimation doubled would be closed
             again; slivers under 0.5 mm that the cuts leave are dissolved; every new face is checked against the
             field's gradient (the count facing inwards is recorded).
  bark       the bark image and its convention: v is the length of wood from OB001's buried first point along
             OB001's trunk chain (5.6 m to the image), u is three tiles round the trunk's axis with the wrap line at
             the back (+Y). On a root this puts the grain along the root, out from the trunk; the lowest 9 cm of
             wood take the image's earthy foot as before.

Builds, in Blender Z-up metres, pivot on the ground under the trunk's foot:
  ENV003_Oak_OB003            identity root empty
    ENV003_Oak_OB003_Trunk     material oak_ob003_bark
    ENV003_Oak_OB003_Foliage   material oak_ob003_foliage     (OB002's foliage)
Writes oak_ob003.blend and oak_ob003_build_info.json into <out_dir>.
"""
import bpy, bmesh, math, sys, os, json, hashlib
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
OB002_BLEND = os.path.abspath(argv[1]) if len(argv) > 1 else ""
if not os.path.isfile(OB002_BLEND):
    raise SystemExit("give the path of oak_ob002.blend as the second argument")
os.makedirs(OUT, exist_ok=True)
VER = "OB003"
NAME = f"ENV003_Oak_{VER}"
STEM = "oak_ob003"


def env(name, default):
    """a trial value from the environment; the delivered files are built with the defaults"""
    v = os.environ.get("OB003_" + name)
    return type(default)(v) if v is not None else default


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------------------------------------------------------------- OB002's two objects, appended as they are
with bpy.data.libraries.load(OB002_BLEND, link=False) as (src_, dst):
    want = ["ENV003_Oak_OB002_Trunk", "ENV003_Oak_OB002_Foliage"]
    for w in want:
        if w not in src_.objects:
            raise SystemExit("oak_ob002.blend has no %s" % w)
    dst.objects = want
trunk, foliage = dst.objects
for o in list(bpy.data.objects):          # the old parent comes along; it is not wanted
    if o not in (trunk, foliage):
        bpy.data.objects.remove(o)
for o in (trunk, foliage):
    o.parent = None
    if any(abs(o.matrix_world[i][j] - (1.0 if i == j else 0.0)) > 1e-9 for i in range(4) for j in range(4)):
        raise SystemExit("%s does not have an identity transform" % o.name)
    scene.collection.objects.link(o)
trunk.name = trunk.data.name = f"{NAME}_Trunk"
foliage.name = foliage.data.name = f"{NAME}_Foliage"
RENAME = {"oak_ob002_bark": "oak_ob003_bark", "oak_ob002_foliage": "oak_ob003_foliage"}
for o in (trunk, foliage):
    if len(o.data.materials) != 1 or o.data.materials[0].name not in RENAME:
        raise SystemExit("%s does not carry one of OB002's materials" % o.name)
    m = o.data.materials[0]
    imgs = [n.image for n in m.node_tree.nodes if n.type == "TEX_IMAGE"]
    if len(imgs) != 1:
        raise SystemExit("%s does not carry a single image" % m.name)
    imgs[0].name = imgs[0].name.replace("ob002", "ob003")
    m.name = RENAME[m.name]
old_tris = sum(len(q.vertices) - 2 for q in trunk.data.polygons)

# ---------------------------------------------------------------- OB001's trunk chain (bark v and the old axis)
CHAIN = [(0.000, 0.000, -0.26), (0.000, 0.000, 0.00), (0.012, 0.000, 0.24), (0.026, -0.012, 0.52),
         (0.028, -0.016, 0.82), (0.010, 0.004, 1.10), (-0.018, 0.014, 1.32), (-0.020, 0.018, 1.50)]
CH = np.array(CHAIN)
CH_LEN = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(CH, axis=0), axis=1))])
V_TILE, U_REPS = 5.6, 3
GROUND_M = float(CH_LEN[1])


def old_axis(z):
    """OB001's trunk axis at height z, and the length of wood from the buried first point up to there"""
    z = np.asarray(z, dtype=float)
    return (np.interp(z, CH[:, 2], CH[:, 0]), np.interp(z, CH[:, 2], CH[:, 1]), np.interp(z, CH[:, 2], CH_LEN))


def bark_uv(p):
    ax, ay, along = old_axis(max(p[2], -0.02))
    ang = math.atan2(-(p[0] - ax), p[1] - ay)        # angle from +Y round +Z: OB001's wrap line at the back
    return [(ang / (2 * math.pi)) % 1.0 * U_REPS, max(0.002, float(along)) / V_TILE]


# ---------------------------------------------------------------- the kept wood
ZF = 1.20          # a face of OB002's wood is kept if its lowest corner is at this height or higher
bm = bmesh.new()
bm.from_mesh(trunk.data)
uvl = bm.loops.layers.uv.active
keep = {f for f in bm.faces if min(v.co.z for v in f.verts) >= ZF}
cut_edges = [e for e in bm.edges if len(e.link_faces) == 2 and sum(f in keep for f in e.link_faces) == 1]
ring_v = list({v for e in cut_edges for v in e.verts})
ring_uv = {v: [tuple(lp[uvl].uv) for lp in v.link_loops if lp.face in keep] for v in ring_v}
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f not in keep], context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
kept_faces = len(bm.faces)
kept_tris = sum(len(f.verts) - 2 for f in bm.faces)
if len(ring_v) != 16:
    raise SystemExit("the cut through OB002's wood at %.2f m has %d corners, not 16" % (ZF, len(ring_v)))
ring_v.sort(key=lambda v: math.atan2(v.co.y, v.co.x))
RING_Z = [v.co.z for v in ring_v]

# ---------------------------------------------------------------- the new lower wood: a field
Z_TOP = 0.92       # the new surface is cut here and carried up to the kept ring by two rings of 16 corners


def spline(keys, z):
    """smooth interpolation through (z, value) keys (monotone cubic, flat beyond the ends)"""
    kz = np.array([k[0] for k in keys])
    kv = np.array([k[1] for k in keys])
    z = np.clip(np.asarray(z, dtype=float), kz[0], kz[-1])
    i = np.clip(np.searchsorted(kz, z) - 1, 0, len(kz) - 2)
    h = kz[i + 1] - kz[i]
    t = (z - kz[i]) / h
    d = np.diff(kv) / np.diff(kz)
    m = np.zeros(len(kz))
    m[1:-1] = np.where(d[:-1] * d[1:] > 0, 2 / (1 / np.where(d[:-1] == 0, 1e-9, d[:-1]) + 1 / np.where(d[1:] == 0, 1e-9, d[1:])), 0)
    m[0], m[-1] = d[0], d[-1]
    h00, h10, h01, h11 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t, -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
    return h00 * kv[i] + h10 * h * m[i] + h01 * kv[i + 1] + h11 * h * m[i + 1]


# The axis: from the foot it leans towards +X and -Y, rises over the knees towards +Y, and comes back under the
# fork to OB001's axis (the kept wood above 1.20 m is centred there). Metres.
AXIS_X = [(-0.10, 0.046), (0.00, 0.046), (0.40, 0.044), (0.78, 0.016), (0.92, 0.004), (1.40, -0.016)]
AXIS_Y = [(-0.10, -0.046), (0.00, -0.046), (0.40, 0.004), (0.78, 0.036), (0.92, 0.022), (1.40, 0.014)]
# The mean radius of the trunk between the roots: a concave flare into the ground, a long uneven taper and a slight
# waist at 0.85 to 0.95 m, where OB002's trunk was 0.24 to 0.30 m from the pivot's axis.
RADIUS = [(-0.10, 0.370), (0.00, 0.358), (0.08, 0.338), (0.18, 0.318), (0.30, 0.302), (0.45, 0.288), (0.62, 0.275),
          (0.78, 0.263), (0.92, 0.252), (1.40, 0.262)]
# The cross-section's weight: a heavier side (first harmonic) that turns with height, a little ovality and a
# three-lobed unevenness. (height, amount) and (height, direction in degrees).
W1 = [(0.0, 0.060), (0.45, 0.045), (0.92, 0.016)]
W1_DIR = [(0.0, 151.0), (0.45, 118.0), (0.92, 85.0)]
W2, W2_DIR = 0.030, 115.0
W3, W3_DIR = 0.016, 10.0


def trunk_field(x, y, z):
    ax, ay = spline(AXIS_X, z), spline(AXIS_Y, z)
    dx, dy = x - ax, y - ay
    r = np.hypot(dx, dy)
    th = np.arctan2(dy, dx)
    shape = (1 + spline(W1, z) * np.cos(th - np.radians(spline(W1_DIR, z))) + W2 * np.cos(2 * (th - math.radians(W2_DIR)))
             + W3 * np.cos(3 * (th - math.radians(W3_DIR))))
    return (r - spline(RADIUS, z) * shape) * 0.96


# Roots: (direction in plan where it leaves the trunk in degrees, turn in plan by the toe in degrees, height of the
# ridge's top where it leaves the trunk, reach of the toe from the pivot's axis, radius at the trunk, radius at the
# toe, height over width, smooth union width). Spacing round the trunk: 78, 55, 81, 68 and 78 degrees.
ROOTS = [
    ("root_a", 18.0, 22.0, 0.64, 0.745, 0.200, 0.036, 0.72, 0.066),
    ("root_b", 96.0, -14.0, 0.42, 0.640, 0.165, 0.032, 0.78, 0.058),
    ("root_c", 151.0, 16.0, 0.58, 0.730, 0.188, 0.035, 0.70, 0.064),
    ("root_d", 232.0, -24.0, 0.50, 0.700, 0.176, 0.034, 0.76, 0.062),
    ("root_e", 300.0, 11.0, 0.32, 0.580, 0.150, 0.030, 0.82, 0.056),
]
ROOT_N = 28          # segments along each root
KNEE = env("KNEE", 1.7)      # how fast a root falls down the trunk from its ridge to the knee: higher turns sooner
KNEE_RHO = env("KNEE_RHO", 0.37)   # the knee lies this far from the pivot's axis, just outside the trunk's foot
BED = 1.9                    # beyond the knee a root's top is at most this many half heights over the ground
TOE_SINK = 0.022             # the toe's top ends this far under the ground, so a root runs into the soil


def root_path(az0, turn, h0, reach, r0, r1):
    """the centre line and radius of one root, from inside the trunk to the toe; the top of the tube falls from h0
    down the trunk to a knee at KNEE_RHO, then runs along the ground no higher than BED half heights and sinks
    under it at the toe"""
    pts, rad = [], []
    rho0 = 0.19
    for k in range(ROOT_N + 1):
        s = k / ROOT_N
        r = r1 + (r0 - r1) * (1 - s) ** 1.0
        rho = rho0 + (reach - r1 - rho0) * s
        az = math.radians(az0 + turn * s ** 1.6)
        sk = (KNEE_RHO - rho0) / (reach - r1 - rho0)
        sq_ = SQ_OF[(az0, h0)]
        t_k = BED * (r1 + (r0 - r1) * (1 - sk)) * sq_
        if s < sk:      # down the trunk: from the ridge's top at h0 to the knee
            top = t_k + (h0 - t_k) * (1 - s / sk) ** KNEE
        else:           # along the ground, never higher than its bed allows, and into the soil at the toe
            u = (s - sk) / (1 - sk)
            top = min(t_k * (1 - u ** 1.6), BED * r * sq_) - TOE_SINK * u ** 6
        pts.append((rho * math.cos(az), rho * math.sin(az), top - r * sq_))
        rad.append(r)
    return np.array(pts), np.array(rad)


SQ_OF = {(r[1], r[3]): r[7] for r in ROOTS}


PATHS = [(nm, *root_path(az, tu, h0, rc, r0, r1), sq, kk) for nm, az, tu, h0, rc, r0, r1, sq, kk in ROOTS]


def root_field(P, pts, rad, sq):
    """distance-like field of a tapered tube along pts, its height squeezed to sq of its width"""
    best = np.full(len(P), 1e3)
    for a, b, ra, rb in zip(pts[:-1], pts[1:], rad[:-1], rad[1:]):
        ab = b - a
        t = np.clip(((P - a) @ ab) / (ab @ ab), 0.0, 1.0)
        c = a + t[:, None] * ab
        d = P - c
        d[:, 2] /= sq
        best = np.minimum(best, np.linalg.norm(d, axis=1) - (ra + t * (rb - ra)))
    return best * sq ** 0.5


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1 - h) + a * h - k * h * (1 - h)


def field(P):
    d = trunk_field(P[:, 0], P[:, 1], P[:, 2])
    for nm, pts, rad, sq, kk in PATHS:
        lo, hi = pts.min(0) - rad.max() - 0.12, pts.max(0) + rad.max() + 0.12
        m = np.all((P >= lo) & (P <= hi), axis=1)
        if m.any():
            d[m] = smin(d[m], root_field(P[m], pts, rad, sq), kk)
    return d


# ---------------------------------------------------------------- surface nets
CELL = env("CELL", 0.012)
HALF = 0.80
xs = np.arange(-HALF, HALF + 1e-9, CELL)
zs = np.arange(-0.08, Z_TOP + 0.06, CELL)
GX, GY, GZ = np.meshgrid(xs, xs, zs, indexing="ij")
F = field(np.stack([GX.ravel(), GY.ravel(), GZ.ravel()], 1)).reshape(GX.shape)
if (F[0, :, :] < 0).any() or (F[-1, :, :] < 0).any() or (F[:, 0, :] < 0).any() or (F[:, -1, :] < 0).any():
    raise SystemExit("the wood reaches the edge of the field's grid")
inside = F < 0
nx, ny, nz = F.shape
corner = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 1), (1, 0, 1), (0, 1, 1), (1, 1, 1)]
c_in = np.stack([inside[i:nx - 1 + i, j:ny - 1 + j, k:nz - 1 + k] for i, j, k in corner], -1)
active = c_in.any(-1) & ~c_in.all(-1)
cells = np.argwhere(active)
vid = -np.ones(active.shape, dtype=np.int64)
vid[tuple(cells.T)] = np.arange(len(cells))
EDGES = [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]
acc = np.zeros((len(cells), 3))
cnt = np.zeros(len(cells))
ci, cj, ck = cells.T
for a, b in EDGES:
    oa, ob = np.array(corner[a]), np.array(corner[b])
    fa = F[ci + oa[0], cj + oa[1], ck + oa[2]]
    fb = F[ci + ob[0], cj + ob[1], ck + ob[2]]
    m = (fa < 0) != (fb < 0)
    t = fa[m] / (fa[m] - fb[m])
    pa = np.stack([xs[ci[m] + oa[0]], xs[cj[m] + oa[1]], zs[ck[m] + oa[2]]], 1)
    pb = np.stack([xs[ci[m] + ob[0]], xs[cj[m] + ob[1]], zs[ck[m] + ob[2]]], 1)
    acc[m] += pa + t[:, None] * (pb - pa)
    cnt[m] += 1
V = acc / cnt[:, None]
for _ in range(3):        # pull every corner onto the field's zero surface
    e = 1e-3
    g = np.stack([(field(V + np.array(o) * e) - field(V - np.array(o) * e)) / (2 * e)
                  for o in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], 1)
    V = V - (field(V) / np.maximum((g * g).sum(1), 1e-9))[:, None] * g
quads = []
for axis in range(3):
    a_in = inside[tuple(slice(0, -1) if q == axis else slice(None) for q in range(3))]
    b_in = inside[tuple(slice(1, None) if q == axis else slice(None) for q in range(3))]
    flip = a_in & ~b_in        # inside to outside along +axis: the face looks along +axis
    sign = flip | (~a_in & b_in)
    idx = np.argwhere(sign)
    u, w = [(1, 2), (2, 0), (0, 1)][axis]
    ok = (idx[:, u] >= 1) & (idx[:, w] >= 1) & (idx[:, u] < active.shape[u]) & (idx[:, w] < active.shape[w])
    idx = idx[ok]
    out_ = flip[tuple(idx.T)]
    ring = []
    for du, dw in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
        c = idx.copy()
        c[:, u] += du
        c[:, w] += dw
        ring.append(c)
    valid = np.ones(len(idx), dtype=bool)
    ids = []
    for c in ring:
        inb = np.all((c >= 0) & (c < np.array(active.shape)), axis=1)
        valid &= inb
        cc = np.clip(c, 0, np.array(active.shape) - 1)
        ids.append(vid[tuple(cc.T)])
    ids = np.stack(ids, 1)
    valid &= (ids >= 0).all(1)
    ids, out_ = ids[valid], out_[valid]
    ids[~out_] = ids[~out_][:, ::-1]
    quads.append(ids)
quads = np.vstack(quads)

low = bpy.data.meshes.new("lower_tmp")
low.from_pydata(V.tolist(), [], quads.tolist())
low.validate()
lower = bpy.data.objects.new("lower_tmp", low)
scene.collection.objects.link(lower)
nets = {"cells": int(len(cells)), "quads": int(len(quads))}

# ---------------------------------------------------------------- reduce, cut, join
LOWER_TRIS = env("LOWER_TRIS", 4300)
bm2 = bmesh.new()
bm2.from_mesh(low)
bmesh.ops.triangulate(bm2, faces=bm2.faces[:])
bm2.to_mesh(low)
bm2.free()
dm = lower.modifiers.new("collapse", "DECIMATE")
dm.decimate_type = "COLLAPSE"
dm.ratio = min(1.0, LOWER_TRIS / max(1, len(low.polygons)) * 1.03)
dm.use_collapse_triangulate = True
bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.objects.active = lower
lower.select_set(True)
bpy.ops.object.modifier_apply(modifier=dm.name)
bm2 = bmesh.new()
bm2.from_mesh(low)
bmesh.ops.bisect_plane(bm2, geom=bm2.verts[:] + bm2.edges[:] + bm2.faces[:], plane_co=(0, 0, -0.02), plane_no=(0, 0, 1),
                       clear_inner=True)
bmesh.ops.bisect_plane(bm2, geom=bm2.verts[:] + bm2.edges[:] + bm2.faces[:], plane_co=(0, 0, Z_TOP), plane_no=(0, 0, 1),
                       clear_outer=True)
bmesh.ops.triangulate(bm2, faces=[f for f in bm2.faces if len(f.verts) > 3])
bmesh.ops.dissolve_degenerate(bm2, dist=5e-4, edges=bm2.edges[:])   # slivers the cuts leave, under 0.5 mm
bmesh.ops.triangulate(bm2, faces=[f for f in bm2.faces if len(f.verts) > 3])
bm2.to_mesh(low)
bm2.free()

# into the kept wood's mesh
off = len(bm.verts)
vmap = [bm.verts.new(v.co) for v in low.vertices]
new_faces = set()
for p in low.polygons:
    try:
        f = bm.faces.new([vmap[i] for i in p.vertices])
    except ValueError:
        continue
    new_faces.add(f)
bpy.data.objects.remove(lower)
bpy.data.meshes.remove(low)
# a face the decimation left doubled cannot be added twice; the small hole it leaves is closed again here
holes = [e for e in bm.edges if e.is_boundary and min(v.co.z for v in e.verts) > -0.019
         and max(v.co.z for v in e.verts) < Z_TOP - 1e-4]
filled = bmesh.ops.holes_fill(bm, edges=holes, sides=8)["faces"]
for f in filled:
    for e in f.edges:
        g = [q for q in e.link_faces if q is not f]
        if g:
            vs, ws = list(f.verts), list(g[0].verts)
            same = ((vs.index(e.verts[1]) - vs.index(e.verts[0])) % len(vs) == 1) == \
                   ((ws.index(e.verts[1]) - ws.index(e.verts[0])) % len(ws) == 1)
            if same:
                f.normal_flip()
            break
filled = bmesh.ops.triangulate(bm, faces=filled)["faces"] if filled else []
new_faces |= set(filled)
holes_closed = len(holes)
bm.verts.ensure_lookup_table()
top_loop = [v for v in vmap if abs(v.co.z - Z_TOP) < 1e-5 and any(len(e.link_faces) == 1 for e in v.link_edges)]
ax0, ay0 = float(spline(AXIS_X, Z_TOP)), float(spline(AXIS_Y, Z_TOP))
top_loop.sort(key=lambda v: math.atan2(v.co.y - ay0, v.co.x - ax0))


def surface_point(theta, z):
    """the new surface's point at height z in direction theta from the new axis (bisection on the field)"""
    ax, ay = float(spline(AXIS_X, z)), float(spline(AXIS_Y, z))
    lo_, hi_ = 0.05, 0.7
    for _ in range(40):
        mid = 0.5 * (lo_ + hi_)
        p = np.array([[ax + mid * math.cos(theta), ay + mid * math.sin(theta), z]])
        if field(p)[0] < 0:
            lo_ = mid
        else:
            hi_ = mid
    return Vector((ax + lo_ * math.cos(theta), ay + lo_ * math.sin(theta), z))


# two rings of 16 corners between the cut at Z_TOP and the kept ring; each corner moves from the new surface
# towards its kept corner along a smoothstep, so the wood runs on without a step
rings = []
for frac in (1 / 3, 2 / 3):
    row = []
    for v in ring_v:
        zz = Z_TOP + (v.co.z - Z_TOP) * frac
        th = math.atan2(v.co.y - ay0, v.co.x - ax0)
        p_new = surface_point(th, zz)
        w = frac * frac * (3 - 2 * frac)
        p = p_new.lerp(Vector((v.co.x, v.co.y, zz)), w)
        row.append(bm.verts.new(p))
    rings.append(row)
stitch = set()
cols = [rings[0], rings[1], ring_v]
for lo_r, hi_r in zip(cols[:-1], cols[1:]):
    for j in range(16):
        k = (j + 1) % 16
        stitch.add(bm.faces.new((lo_r[j], lo_r[k], hi_r[k], hi_r[j])))


# zipper: the cut's loop at Z_TOP to the first ring, by angle round the new axis
def ang(v):
    return math.atan2(v.co.y - ay0, v.co.x - ax0)


A, Bv = top_loop, rings[0]
a0 = min(range(len(A)), key=lambda i: ang(A[i]))
b0 = min(range(len(Bv)), key=lambda i: ang(Bv[i]))
A = A[a0:] + A[:a0]
Bv = Bv[b0:] + Bv[:b0]


def unwrap(vs):
    out, last = [], None
    for v in vs:
        a = ang(v)
        if last is not None:
            while a < last - 1e-9:
                a += 2 * math.pi
        out.append(a)
        last = a
    return out


ua, ub = unwrap(A), unwrap(Bv)
base = min(ua[0], ub[0])
ua = [a - base for a in ua] + [ua[0] - base + 2 * math.pi]
ub = [b - base for b in ub] + [ub[0] - base + 2 * math.pi]
A2, B2 = A + [A[0]], Bv + [Bv[0]]
i = j = 0
while i < len(A) or j < len(Bv):
    if j >= len(Bv) or (i < len(A) and ua[i + 1] <= ub[j + 1]):
        stitch.add(bm.faces.new((A2[i], A2[i + 1], B2[j])))
        i += 1
    else:
        stitch.add(bm.faces.new((A2[i], B2[j + 1], B2[j])))
        j += 1

# every new face takes its bark coordinates; a corner on the kept ring takes the kept wood's own
ring_set = set(ring_v)
for f in new_faces | stitch:
    us = []
    for lp in f.loops:
        us.append(bark_uv(lp.vert.co))
    for x, lp in zip(us, f.loops):
        if lp.vert in ring_set:
            own = min(ring_uv[lp.vert], key=lambda q: min(abs(q[0] - x[0]), U_REPS - abs(q[0] - x[0])))
            x[0], x[1] = own[0], own[1]
    mx = max(x[0] for x in us)
    for x in us:
        if mx - x[0] > 0.5 * U_REPS:
            x[0] += U_REPS
    for x, lp in zip(us, f.loops):
        lp[uvl].uv = (x[0], x[1])
    f.smooth = True
    f.material_index = 0

# outward faces: a new face's normal must point away from the axis or up
bm.normal_update()
fl = [f for f in new_faces if f.is_valid]
cen = np.array([f.calc_center_median()[:] for f in fl])
nrm = np.array([f.normal[:] for f in fl])
grad = np.stack([(field(cen + np.array(o) * 1e-3) - field(cen - np.array(o) * 1e-3)) / 2e-3
                 for o in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], 1)
bad = int(((nrm * grad).sum(1) <= 0).sum())
bm.to_mesh(trunk.data)
bm.free()
trunk.data.update()
new_tris = sum(len(q.vertices) - 2 for q in trunk.data.polygons) - kept_tris

root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
for o in (trunk, foliage):
    o.parent = root

# ---------------------------------------------------------------- measurements of the new wood
co = np.array([v.co[:] for v in trunk.data.vertices])
rho = np.hypot(co[:, 0], co[:, 1])
by_h = []
for z0 in np.arange(-0.02, 1.40, 0.10):
    m = (co[:, 2] >= z0) & (co[:, 2] < z0 + 0.10)
    if m.any():
        by_h.append({"z_m": [round(float(z0), 2), round(float(z0) + 0.10, 2)], "rho_max_m": round(float(rho[m].max()), 4),
                     "rho_min_m": round(float(rho[m].min()), 4)})

# ---------------------------------------------------------------- save
bpy.context.preferences.filepaths.save_version = 0      # no .blend1 beside the file
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, STEM + ".blend"), compress=True)

with open(OB002_BLEND, "rb") as fh:
    blend_sha = hashlib.sha256(fh.read()).hexdigest()
tri = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons)
info = {"version": VER, "from": {"file": os.path.basename(OB002_BLEND), "sha256": blend_sha,
                                 "objects": ["ENV003_Oak_OB002_Trunk", "ENV003_Oak_OB002_Foliage"]},
        "kept_wood": {"lowest_corner_at_least_m": ZF, "faces": kept_faces, "triangles": kept_tris,
                      "ob002_wood_triangles": old_tris, "ring_corners": 16,
                      "ring_heights_m": [round(z, 3) for z in sorted(RING_Z)]},
        "new_wood": {"triangles": new_tris, "surface_nets": nets, "cell_m": CELL, "cut_m": [-0.02, Z_TOP],
                     "rings_to_kept_wood": 2, "faces_against_the_field": bad,
                     "hole_edges_closed": holes_closed},
        "trunk_tris": tri(trunk), "foliage_tris": tri(foliage), "triangles": tri(trunk) + tri(foliage),
        "wood_radius_by_height": by_h,
        "wood_max_radius_below_1_m": round(float(rho[co[:, 2] < 1.0].max()), 4),
        "params": {"axis_x": AXIS_X, "axis_y": AXIS_Y, "radius": RADIUS, "weight_1": W1, "weight_1_dir_deg": W1_DIR,
                   "weight_2": [W2, W2_DIR], "weight_3": [W3, W3_DIR], "knee": KNEE, "knee_radius_m": KNEE_RHO, "bed": BED, "toe_sink": TOE_SINK, "root_segments": ROOT_N,
                   "lower_tris_aim": LOWER_TRIS,
                   "roots": [{"name": r[0], "dir_deg": r[1], "turn_deg": r[2], "ridge_top_m": r[3], "reach_m": r[4],
                              "radius_m": [r[5], r[6]], "height_over_width": r[7], "union_m": r[8]} for r in ROOTS]},
        "bark": {"v_tile_m": V_TILE, "u_tiles_round": U_REPS, "ground_m_along_wood": round(GROUND_M, 4)}}
print("BUILD_INFO", json.dumps({k: v for k, v in info.items() if k not in ("params", "wood_radius_by_height")}))
with open(os.path.join(OUT, STEM + "_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
