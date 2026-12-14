"""ENV-010 fallen branches TW001 builder (Fable). Answers Codex 3dd1de4: one small modular wood pickup set after the
fallen wood in the approved painting near (580, 700), (1180, 882) and (1020, 964). One Blender file, one GLB, three
mesh children TW001_A, TW001_B, TW001_C under the identity root TW001, each resting at z = 0 (Godot y = 0) with its
horizontal bounds centred on the origin, long side along x. Then stop for native review.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_branches_tw001.py -- <out_dir> [seed]
  blender -t 1 -b <out_dir>/branches_tw001.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/branches_tw001.glb
  TW_PREVIEW=1 ...: geometry only, writes tw_preview.glb (not a delivery).
Run the whole build on one thread (-t 1; the bakes are also set to one thread). With 4 threads, two builds gave
albedos one 8-bit level apart in one texel, and the decimated mesh depends on the thread count, so -t 1 is what makes
the GLB the same on any machine. The delivery GLB is the single-threaded re-export (export_glb.py).

Pieces (Blender x long, y depth with the front towards -y = Godot +Z, z up):
  TW001_A  a stout crooked twig: one fork to the front right, a short broken stub at the back, a pale break at the
           thick end, two knots
  TW001_B  a longer, thinner twig: a long fork to the back and a short one to the front further on, a pale break at
           the thin end, three knots
  TW001_C  a twig with an elbow: a fork from the elbow pointing back towards the thick end, a short blunt sprig
           rising at the front, a pale break at the thin end, two knots

Method. Each piece is one closed surface, so a side twig grows out of its parent with no seam:
  - Every branch is a centre line (a Catmull-Rom curve through a few points, crooked in plan and resting in height)
    with a radius that tapers and swells a little along it. Its distance field is the union of round cones between
    consecutive samples. Side twigs, the stub, the sprig and the knots join their parent by a smooth minimum
    (a fillet of 12 mm for forks, 8 mm for the stub and the sprig, 7 mm for knots). A broken end is the branch cut by an irregular plane (three
    splinter teeth and noise) with a 3 mm soft edge; other ends are round.
  - The field is sampled on a 2.5 mm grid and turned into triangles by marching tetrahedra (numpy), oriented by the
    field gradient, smoothed lightly and reduced by Blender's collapse decimation to about 1,900 triangles per piece.
  - Resting: the centre line height is the radius plus a small lift that is zero at the support points (two or three
    along the shaft, and every fork tip), so each piece lies on several separate points and nothing goes under the
    ground. After meshing the piece is moved so its lowest point is at z = 0 and its horizontal bounds centre on 0.

Paint: one shared opaque material, one embedded albedo, smooth normals, no normal map. Baked from soft local depth
only (ambient occlusion at 3 cm and 25 cm), the object normal, position and per-vertex records of the branch (place
along it, direction, kind, how far round the outside of a bend). Warm brown bark with broad value variation, soft
lengthwise ridges, lighter on the outside of bends and on the tops, dark knots, a pale break with a darker rim, a
little lighter at round tips; no light direction, so no cast shadow is painted. For the bake the pieces are moved
apart; they are put back at the origin before export.
"""
import bpy, bmesh, math, sys, os, json
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "/tmp/tw001")
SEED = int(argv[1]) if len(argv) > 1 else 5
PREVIEW = bool(os.environ.get("TW_PREVIEW"))
os.makedirs(OUT, exist_ok=True)
NAME, BASE = "TW001", "branches_tw001"
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"

# ---------------------------------------------------------------- noise (numpy, seeded lattice; as WF001)
LAT = 64
_lat = {}


def lattice(seed):
    if seed not in _lat:
        _lat[seed] = np.random.RandomState(1000 + SEED * 37 + seed).uniform(-1, 1, (LAT, LAT, LAT)).astype(np.float32)
    return _lat[seed]


def vnoise(p, freq, seed):
    L = lattice(seed)
    q = np.asarray(p, np.float64) * freq + 17.3
    i = np.floor(q).astype(np.int64)
    f = (q - i).astype(np.float32)
    f = f * f * (3 - 2 * f)
    i %= LAT
    j = (i + 1) % LAT
    out = 0
    for dx in (0, 1):
        ix = j[:, 0] if dx else i[:, 0]
        wx = f[:, 0] if dx else 1 - f[:, 0]
        for dy in (0, 1):
            iy = j[:, 1] if dy else i[:, 1]
            wy = f[:, 1] if dy else 1 - f[:, 1]
            for dz in (0, 1):
                iz = j[:, 2] if dz else i[:, 2]
                wz = f[:, 2] if dz else 1 - f[:, 2]
                out = out + L[ix, iy, iz] * wx * wy * wz
    return out


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def unit(v):
    v = np.asarray(v, np.float64)
    return v / np.linalg.norm(v)


def rot2(v, deg):
    a = math.radians(deg)
    return np.array([v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)])


UP = np.array([0.0, 0.0, 1.0])
KIND = {"shaft": 0, "fork": 1, "sprig": 2, "stub": 3}


# ---------------------------------------------------------------- centre lines
def catmull(P, n=240):
    P = np.asarray(P, np.float64)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        for t in np.linspace(0, 1, n // (len(P) - 1), endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 +
                              (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-1])
    return np.array(out)


def resample(C, n):
    seg = np.linalg.norm(np.diff(C, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    u = np.linspace(0, s[-1], n)
    return np.stack([np.interp(u, s, C[:, k]) for k in range(C.shape[1])], 1), s[-1]


def smooth1(a, n=6):
    a = a.copy()
    for _ in range(n):
        a[1:-1] = 0.25 * a[:-2] + 0.5 * a[1:-1] + 0.25 * a[2:]
    return a


class Branch:
    def __init__(self, kind, C, R, start="inside", end="round", parent=None, ps=None):
        self.kind, self.C, self.R, self.start, self.end, self.parent, self.ps = kind, C, R, start, end, parent, ps
        n = len(C)
        self.s = np.linspace(0, 1, n)
        T = np.gradient(C, axis=0)
        self.T = T / np.linalg.norm(T, axis=1)[:, None]
        K = np.gradient(self.T, axis=0) / (np.linalg.norm(np.diff(C, axis=0), axis=1).mean())
        self.K = K
        self.knots = []
        self.breaks = []
        self.length = float(np.linalg.norm(np.diff(C, axis=0), axis=1).sum())

    def at(self, s):
        i = int(round(s * (len(self.C) - 1)))
        return self.C[i], self.R[i], self.T[i], i


def radius_profile(n, r0, r1, seed, swell=0.10):
    s = np.linspace(0, 1, n)
    r = r0 + (r1 - r0) * s ** 0.9
    wob = vnoise(np.stack([s * 5.0, np.full(n, seed * 1.7), np.zeros(n)], 1), 1.0, 5)
    return r * (1 + swell * wob)


def shaft(plan_pts, r0, r1, lift_knots, seed, start="round", end="round"):
    XY, _ = resample(catmull(plan_pts), 64)
    n = len(XY)
    R = radius_profile(n, r0, r1, seed)
    s = np.linspace(0, 1, n)
    ks, kl = zip(*lift_knots)
    lift = smooth1(np.interp(s, ks, kl), 8)
    Z = R + lift
    C = np.column_stack([XY, Z])
    C, _ = resample(C, n)
    return Branch("shaft", C, R, start, end)


def child(kind, parent, ps, plan_deg, length, r0, r1, seed, curve_deg=0.0, rise_deg=None, tip_lift=0.0,
          end="round", n=None):
    P, Rp, Tp, _ = parent.at(ps)
    tplan = unit(Tp[:2])
    d0 = rot2(tplan, plan_deg)
    d1 = rot2(d0, curve_deg)
    n = n or max(10, int(length / 0.008))
    if rise_deg is None:
        xy = catmull([P[:2], P[:2] + d0 * 0.5 * length, P[:2] + d0 * 0.5 * length + d1 * 0.5 * length], 120)
        XY, _ = resample(xy, n)
        s = np.linspace(0, 1, n)
        R = radius_profile(n, r0, r1, seed, 0.04)
        zend = R[-1] + tip_lift
        Z = P[2] + (zend - P[2]) * sstep(0.0, 1.0, s)
        C = np.column_stack([XY, Z])
    else:
        e = math.radians(rise_deg)
        dirs = np.array([[*(d0 * math.cos(e)), math.sin(e)], [*(d1 * math.cos(e * 0.8)), math.sin(e * 0.8)]])
        pts = [P, P + dirs[0] * 0.5 * length, P + dirs[0] * 0.5 * length + dirs[1] * 0.5 * length]
        C = catmull(pts, 120)
        C, _ = resample(C, n)
        R = radius_profile(n, r0, r1, seed, 0.03)
    C, _ = resample(C, n)
    return Branch(kind, C, R, "inside", end, parent, ps)


def knot(br, s, phi_deg):
    P, R, T, _ = br.at(s)
    up = UP - np.dot(UP, T) * T
    up = unit(up)
    side = np.cross(T, up)
    ph = math.radians(phi_deg)
    d = math.cos(ph) * up + math.sin(ph) * side
    br.knots.append({"s": s, "phi_deg": phi_deg, "c": P + d * R * 0.72, "r": 0.42 * R})


# ---------------------------------------------------------------- the three pieces
PIECES = {}
A = shaft([(-0.30, 0.00), (-0.17, 0.030), (-0.04, -0.004), (0.10, -0.030), (0.27, -0.002)], 0.038, 0.022,
          [(0, 0.006), (0.12, 0.0), (0.45, 0.012), (0.78, 0.0), (1.0, 0.008)], 1, start="break")
A_f = child("fork", A, 0.58, -40, 0.22, 0.025, 0.015, 2, curve_deg=14)
A_s = child("stub", A, 0.30, 100, 0.075, 0.016, 0.013, 3, rise_deg=22, end="break", n=12)
knot(A, 0.42, 30)
knot(A, 0.84, -60)
PIECES["TW001_A"] = [A, A_f, A_s]

B = shaft([(-0.29, -0.025), (-0.15, 0.006), (0.0, -0.022), (0.14, 0.008), (0.28, -0.006)], 0.034, 0.020,
          [(0, 0.0), (0.15, 0.007), (0.32, 0.011), (0.55, 0.0), (0.8, 0.010), (1.0, 0.003)], 4, end="break")
B_f1 = child("fork", B, 0.34, 50, 0.24, 0.021, 0.013, 5, curve_deg=-16)
B_f2 = child("fork", B, 0.68, -58, 0.14, 0.017, 0.011, 6, curve_deg=10)
knot(B, 0.15, -20)
knot(B, 0.55, 50)
knot(B, 0.90, 0)
PIECES["TW001_B"] = [B, B_f1, B_f2]

Cc = shaft([(-0.29, 0.03), (-0.16, 0.036), (-0.04, 0.0), (0.12, -0.030), (0.28, -0.058)], 0.036, 0.021,
           [(0, 0.0), (0.25, 0.010), (0.47, 0.0), (0.75, 0.012), (1.0, 0.0)], 7, end="break")
C_f = child("fork", Cc, 0.46, 128, 0.18, 0.024, 0.015, 8, curve_deg=12)
C_sp = child("sprig", Cc, 0.76, -70, 0.09, 0.013, 0.010, 9, rise_deg=36, n=14)
knot(Cc, 0.22, -35)
knot(Cc, 0.62, 40)
PIECES["TW001_C"] = [Cc, C_f, C_sp]


# ---------------------------------------------------------------- distance field
def sd_round_cone(p, a, b, r1, r2):
    ba = b - a
    l2 = float(ba @ ba)
    rr = r1 - r2
    a2 = l2 - rr * rr
    il2 = 1.0 / l2
    pa = p - a
    y = pa @ ba
    z = y - l2
    xv = pa * l2 - np.outer(y, ba)
    x2 = (xv * xv).sum(1)
    y2 = y * y * l2
    z2 = z * z * l2
    k = np.sign(rr) * rr * rr * x2
    d1 = np.sqrt(x2 + z2) * il2 - r2
    d2 = np.sqrt(x2 + y2) * il2 - r1
    d3 = (np.sqrt(np.maximum(x2 * a2 * il2, 0)) + y * rr) * il2 - r1
    return np.where(np.sign(z) * a2 * z2 > k, d1, np.where(np.sign(y) * a2 * y2 < k, d2, d3))


def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def smax(a, b, k):
    return -smin(-a, -b, k)


def break_plane(br, which, seed):
    """An irregular plane across a branch end: normal along the branch, outwards; three splinter teeth and noise."""
    i = 0 if which == "start" else -1
    c = br.C[i]
    n = -br.T[0] if which == "start" else br.T[-1]
    r = br.R[i]
    u = unit(np.cross(n, UP)) if abs(n[2]) < 0.9 else unit(np.cross(n, [1.0, 0, 0]))
    v = np.cross(n, u)
    phase = (seed * 2.399) % (2 * math.pi)
    return {"c": c - n * 0.15 * r, "n": n, "u": u, "v": v, "r": r, "phase": phase, "seed": seed}


def plane_value(bp, p):
    q = p - bp["c"]
    th = np.arctan2(q @ bp["v"], q @ bp["u"])
    teeth = 0.20 * bp["r"] * (0.5 + 0.5 * np.sin(3 * th + bp["phase"])) ** 2
    jag = 0.0035 * vnoise(p, 70.0, 50 + bp["seed"]) + 0.0015 * vnoise(p, 160.0, 60 + bp["seed"])
    return q @ bp["n"] - teeth + jag


H = 0.0025


def branch_field(br, X):
    d = np.full(len(X), 1.0)
    lo = br.C.min(0) - br.R.max() - 0.01
    hi = br.C.max(0) + br.R.max() + 0.01
    m = np.all((X >= lo) & (X <= hi), axis=1)
    Xm = X[m]
    dm = np.full(len(Xm), 1.0)
    for i in range(len(br.C) - 1):
        a, b = br.C[i], br.C[i + 1]
        if np.linalg.norm(b - a) < 1e-6:
            continue
        dm = np.minimum(dm, sd_round_cone(Xm, a, b, br.R[i], br.R[i + 1]))
    for bp in br.breaks:
        dm = smax(dm, plane_value(bp, Xm), 0.003)
    d[m] = dm
    return d


def piece_field(brs, X):
    d = branch_field(brs[0], X)
    for kn in brs[0].knots:
        d = smin(d, np.linalg.norm(X - kn["c"], axis=1) - kn["r"], 0.007)
    for br in brs[1:]:
        db = branch_field(br, X)
        for kn in br.knots:
            db = smin(db, np.linalg.norm(X - kn["c"], axis=1) - kn["r"], 0.007)
        d = smin(d, db, 0.012 if br.kind == "fork" else 0.008)
    return d


bseed = 0
for nm, brs in PIECES.items():
    for br in brs:
        bseed += 1
        if br.start == "break":
            br.breaks.append(break_plane(br, "start", bseed))
        if br.end == "break":
            br.breaks.append(break_plane(br, "end", bseed + 20))


# ---------------------------------------------------------------- marching tetrahedra
TETS = [(0, 1, 3, 7), (0, 3, 2, 7), (0, 2, 6, 7), (0, 6, 4, 7), (0, 4, 5, 7), (0, 5, 1, 7)]
OFF = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 1), (1, 0, 1), (0, 1, 1), (1, 1, 1)]


def march(D, org, h):
    nx, ny, nz = D.shape
    cs = [D[dx:nx - 1 + dx, dy:ny - 1 + dy, dz:nz - 1 + dz] for dx, dy, dz in OFF]
    mn, mx = np.minimum.reduce(cs), np.maximum.reduce(cs)
    i, j, k = np.nonzero((mn < 0) & (mx >= 0))
    G = np.stack([((i + dx) * ny + (j + dy)) * nz + (k + dz) for dx, dy, dz in OFF], 1)
    Vv = np.stack([D[i + dx, j + dy, k + dz] for dx, dy, dz in OFF], 1)
    tg = np.concatenate([G[:, list(t)] for t in TETS])
    tv = np.concatenate([Vv[:, list(t)] for t in TETS])
    ins = tv < 0
    n = ins.sum(1)
    order = np.argsort(~ins, axis=1, kind="stable")
    og = np.take_along_axis(tg, order, 1)
    ov = np.take_along_axis(tv, order, 1)
    GA, GB, VA, VB = [], [], [], []
    for mask, edges in ((n == 1, [[(0, 1), (0, 2), (0, 3)]]), (n == 3, [[(3, 0), (3, 1), (3, 2)]]),
                        (n == 2, [[(0, 2), (0, 3), (1, 3)], [(0, 2), (1, 3), (1, 2)]])):
        if not mask.any():
            continue
        g, v = og[mask], ov[mask]
        for tri in edges:
            GA.append(np.stack([g[:, a] for a, b in tri], 1))
            GB.append(np.stack([g[:, b] for a, b in tri], 1))
            VA.append(np.stack([v[:, a] for a, b in tri], 1))
            VB.append(np.stack([v[:, b] for a, b in tri], 1))
    ga, gb = np.concatenate(GA).ravel(), np.concatenate(GB).ravel()
    va, vb = np.concatenate(VA).ravel(), np.concatenate(VB).ravel()
    lo_, hi_ = np.minimum(ga, gb), np.maximum(ga, gb)
    key = lo_ * (nx * ny * nz) + hi_
    uk, first, inv = np.unique(key, return_index=True, return_inverse=True)

    def gpos(g):
        return org + h * np.stack([g // (ny * nz), (g // nz) % ny, g % nz], 1)
    t = (va / (va - vb))[first]
    V = gpos(ga[first]) + t[:, None] * (gpos(gb[first]) - gpos(ga[first]))
    F = inv.reshape(-1, 3)
    keep = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])
    F = F[keep]
    gx, gy, gz = np.gradient(D, h)
    cen = V[F].mean(1)
    ci = np.clip(np.round((cen - org) / h).astype(int), 0, np.array(D.shape) - 1)
    gr = np.stack([gx[ci[:, 0], ci[:, 1], ci[:, 2]], gy[ci[:, 0], ci[:, 1], ci[:, 2]], gz[ci[:, 0], ci[:, 1], ci[:, 2]]], 1)
    nrm = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    flip = (nrm * gr).sum(1) < 0
    F[flip] = F[flip][:, ::-1]
    F = F[np.linalg.norm(nrm, axis=1) > 1e-14]
    return V, F


TARGET_TRIS = 1900
DATA, LOG = {}, {}
for nm, brs in PIECES.items():
    allC = np.vstack([b.C for b in brs])
    rmax = max(b.R.max() for b in brs)
    lo = allC.min(0) - rmax - 0.012
    hi = allC.max(0) + rmax + 0.012
    lo[2] = min(lo[2], -0.01)
    shape = np.ceil((hi - lo) / H).astype(int) + 1
    gi = np.stack(np.meshgrid(*[np.arange(s) for s in shape], indexing="ij"), -1).reshape(-1, 3)
    X = lo + gi * H
    D = piece_field(brs, X).reshape(shape)
    V, F = march(D, lo, H)
    print("MARCH", nm, shape.tolist(), len(V), len(F))
    DATA[nm] = (V, F)

# ---------------------------------------------------------------- meshes: clean, smooth, decimate, ground
root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
mat = bpy.data.materials.new("tw001_branches")
mat.use_nodes = True
objs = []
for nm, (V, F) in DATA.items():
    me = bpy.data.meshes.new(nm + "_mesh")
    me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F])
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7)
    for _ in range(2):
        bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nm, me)
    scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    dec = ob.modifiers.new("dec", "DECIMATE")
    dec.decimate_type = "COLLAPSE"
    dec.ratio = TARGET_TRIS / max(len(me.polygons), 1)
    dec.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier="dec")
    ob.select_set(False)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    lo_, hi_ = co.min(0), co.max(0)
    shift = np.array([-(lo_[0] + hi_[0]) / 2, -(lo_[1] + hi_[1]) / 2, -lo_[2]])
    co += shift
    me.vertices.foreach_set("co", co.ravel())
    me.update()
    for br in PIECES[nm]:
        br.C = br.C + shift
        for kn in br.knots:
            kn["c"] = kn["c"] + shift
        for bp in br.breaks:
            bp["c"] = bp["c"] + shift
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    ob.parent = root
    objs.append(ob)
    LOG[nm] = {"tris": len(me.polygons), "verts": len(me.vertices),
               "size_m": [round(float(s), 4) for s in (co.max(0) - co.min(0))],
               "shift_m": [round(float(s), 4) for s in shift]}
    print("PIECE", nm, LOG[nm])


# ---------------------------------------------------------------- per-vertex branch records for the paint
def nearest_branch(P, brs):
    best = np.full(len(P), 1e9)
    rec = np.zeros((len(P), 9))
    for bi, br in enumerate(brs):
        for i in range(len(br.C) - 1):
            a, b = br.C[i], br.C[i + 1]
            ab = b - a
            l2 = max(float(ab @ ab), 1e-12)
            t = np.clip(((P - a) @ ab) / l2, 0, 1)
            q = a + t[:, None] * ab
            r = br.R[i] + t * (br.R[i + 1] - br.R[i])
            d = np.linalg.norm(P - q, axis=1) - r
            m = d < best
            if not m.any():
                continue
            best[m] = d[m]
            s = br.s[i] + t[m] * (br.s[i + 1] - br.s[i])
            tang = unit(ab)
            kv = br.K[i]
            kn = np.linalg.norm(kv)
            outw = -kv / kn if kn > 1e-9 else np.zeros(3)
            radial = P[m] - q[m]
            radial /= np.maximum(np.linalg.norm(radial, axis=1), 1e-9)[:, None]
            bend = np.clip(kn / 4.0, 0, 1) * np.clip(radial @ outw, 0, 1)
            rec[m] = np.column_stack([s, np.full(m.sum(), KIND[br.kind]), np.full(m.sum(), bi), bend,
                                      np.tile(tang, (m.sum(), 1)), np.zeros((m.sum(), 2))])
    return rec


rng = np.random.RandomState(SEED)
PIECE_ID = {nm: i for i, nm in enumerate(PIECES)}
for ob in objs:
    me = ob.data
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    rec = nearest_branch(co.reshape(-1, 3), PIECES[ob.name])
    rnd_b = rng.uniform(0, 1, 8)
    ca = me.color_attributes.new("info", "FLOAT_COLOR", "POINT")
    cb = me.color_attributes.new("info2", "FLOAT_COLOR", "POINT")
    cc = me.color_attributes.new("info3", "FLOAT_COLOR", "POINT")
    for i in range(len(me.vertices)):
        s, k, bi, bend = rec[i, 0], rec[i, 1], int(rec[i, 2]), rec[i, 3]
        ca.data[i].color = (float(s), float(k) / 4.0 + 0.1, float(rnd_b[bi]), 1.0)
        tx, ty, tz = rec[i, 4:7]
        cb.data[i].color = (0.5 + 0.5 * float(tx), 0.5 + 0.5 * float(ty), 0.5 + 0.5 * float(tz), 1.0)
        cc.data[i].color = (float(bend), float(bi) / 8.0 + 0.05, PIECE_ID[ob.name] / 4.0 + 0.1, 1.0)

for o in objs:
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, area_weight=0.0, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")

APART = {"TW001_A": (0.0, 0.0, 0.0), "TW001_B": (1.2, 0.0, 0.0), "TW001_C": (2.4, 0.0, 0.0)}


def branch_log(nm):
    out = []
    for br in PIECES[nm]:
        out.append({"kind": br.kind, "length_m": round(br.length, 4), "r_start_m": round(float(br.R[0]), 4),
                    "r_end_m": round(float(br.R[-1]), 4), "start": br.start, "end": br.end,
                    "parent_s": br.ps, "knots": [{"s": k["s"], "phi_deg": k["phi_deg"],
                                                  "r_m": round(float(k["r"]), 4)} for k in br.knots],
                    "centre_m": [[round(float(v), 4) for v in c] for c in br.C[::3]],
                    "radius_m": [round(float(v), 4) for v in br.R[::3]]})
    return out


for nm in PIECES:
    LOG[nm]["branches"] = branch_log(nm)
print("TOTAL_TRIS", sum(len(o.data.polygons) for o in objs))

if PREVIEW:
    bpy.ops.object.select_all(action="DESELECT")
    for o in [root] + objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "tw_preview.glb"), export_format="GLB", use_selection=True,
                              export_yup=True, export_cameras=False, export_lights=False, export_animations=False,
                              export_colors=False)
    json.dump({"pieces": LOG}, open(os.path.join(OUT, "tw_preview_info.json"), "w"), indent=1)
    sys.exit(0)

# ---------------------------------------------------------------- bake (pieces moved apart, back to the origin after)
PAINT = 1024
for o in objs:
    o.location = APART[o.name]
bpy.context.view_layer.update()
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.seed = 0
scene.render.threads_mode = "FIXED"
scene.render.threads = 1
wbake = bpy.data.worlds.new("bake_world")
wbake.use_nodes = True
wbake.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
scene.world = wbake

bpy.ops.object.select_all(action="DESELECT")
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.pack_islands(rotate=True, margin=0.006)
bpy.ops.object.mode_set(mode="OBJECT")


def uv_overlap_px(objects, n=1024):
    hits = np.zeros((n, n), dtype=np.int16)
    for o in objects:
        uvd = np.array([l.uv for l in o.data.uv_layers.active.data], np.float64) * n
        for p in o.data.polygons:
            uv = uvd[list(p.loop_indices)]
            for t in range(1, len(uv) - 1):
                a, b, c = uv[0], uv[t], uv[t + 1]
                x0, x1 = max(0, int(min(a[0], b[0], c[0]))), min(n - 1, int(max(a[0], b[0], c[0])) + 1)
                y0, y1 = max(0, int(min(a[1], b[1], c[1]))), min(n - 1, int(max(a[1], b[1], c[1])) + 1)
                dd = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                if abs(dd) < 1e-12:
                    continue
                X_, Y_ = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
                l1 = ((b[1] - c[1]) * (X_ - c[0]) + (c[0] - b[0]) * (Y_ - c[1])) / dd
                l2 = ((c[1] - a[1]) * (X_ - c[0]) + (a[0] - c[0]) * (Y_ - c[1])) / dd
                hits[y0:y1 + 1, x0:x1 + 1] += ((l1 >= -1e-9) & (l2 >= -1e-9) & (l1 + l2 <= 1 + 1e-9)).astype(np.int16)
    return int((hits > 1).sum())


UV_OVERLAP = uv_overlap_px(objs)
print("UV_OVERLAP_PX", UV_OVERLAP)


def new_img(name, size):
    im = bpy.data.images.new(name, size, size, alpha=False, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    return im


def set_target(img):
    nt = mat.node_tree
    n = nt.nodes.get("bake_target") or nt.nodes.new("ShaderNodeTexImage")
    n.name = "bake_target"
    n.image = img
    nt.nodes.active = n


def bake(kind, img, **kw):
    set_target(img)
    scene.cycles.samples = kw.pop("samples", 1)
    bpy.ops.object.bake(type=kind, margin=0, use_clear=True, **kw)
    return np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)[..., :3]


def dilate(a, cov, steps):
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


def emit_bake(name, build):
    nt = mat.node_tree
    out = nt.nodes["Material Output"]
    saved = [l.from_socket for l in out.inputs["Surface"].links]
    em = nt.nodes.new("ShaderNodeEmission")
    em.name = "tmp_emit"
    nt.links.new(build(nt), em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    r = bake("EMIT", new_img(name, PAINT), samples=4)
    if saved:
        nt.links.new(saved[0], out.inputs["Surface"])
    for n in [n for n in nt.nodes if n.name.startswith("tmp_")]:
        nt.nodes.remove(n)
    return r


def attr(name):
    def build(nt):
        a = nt.nodes.new("ShaderNodeAttribute")
        a.name = "tmp_attr"
        a.attribute_name = name
        return a.outputs["Color"]
    return build


def obj_position(nt):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.name = "tmp_tc"
    return tc.outputs["Object"]


wbake.light_settings.distance = 0.03
ao = bake("AO", new_img("bake_ao", PAINT), samples=96)[..., 0]
wbake.light_settings.distance = 0.25
ao_big = bake("AO", new_img("bake_ao_big", PAINT), samples=96)[..., 0]
nobj = bake("NORMAL", new_img("bake_nobj", PAINT), normal_space="OBJECT", samples=1) * 2.0 - 1.0
info = emit_bake("bake_info", attr("info"))
info2 = emit_bake("bake_info2", attr("info2"))
info3 = emit_bake("bake_info3", attr("info3"))
pos = emit_bake("bake_pos", obj_position)


def soften(a, n=2):
    for _ in range(n):
        p = np.pad(a, 1, mode="edge")
        a = sum(p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9.0
    return a


COV = info[..., 1] > 0.05
DIL = 8
ao, ao_big, nobj, info, info2, info3, pos = (dilate(x, COV, DIL) for x in (ao, ao_big, nobj, info, info2, info3, pos))
COVERAGE = round(float(COV.mean()), 4)
print("BAKE_COVERAGE", COVERAGE)


def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def lin(h):
    c = hexrgb(h)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


# sRGB palette
# Measured against the painting's wood (x 1100-1260 y 830-920 and x 950-1105 y 905-1015: medians 926B38 and A57332,
# luma p5 58, p95 167): a first paint read redder (A46C34) with a narrower value range (luma p5 77, p95 150), so the
# light is more yellow and stronger on the tops and the underside darker.
PAL = {"mid": "9A6E38", "light": "CFA262", "dark": "64401F", "groove": "5A3A1E", "deep": "4A3018",
       "knot": "3A2412", "knot_ring": "7A5430", "break": "D9BE86", "break_rim": "8A6034", "tip": "BE9658"}
Lc = {k: lin(v) for k, v in PAL.items()}
E = lambda a: a[..., None]
s_ = info[..., 0]
kind = np.round((info[..., 1] - 0.1) * 4.0)
rnd = info[..., 2]
tang = info2 * 2.0 - 1.0
tang /= np.maximum(np.linalg.norm(tang, axis=-1), 1e-6)[..., None]
bend = np.clip(info3[..., 0], 0, 1)
pid = np.round((info3[..., 2] - 0.1) * 4.0)
P_ = pos.reshape(-1, 3)
T_ = tang.reshape(-1, 3)
along = (P_ * T_).sum(1)
Pq = P_ - 0.9 * along[:, None] * T_                      # squeezed along the branch: lengthwise streaks
ridge = (vnoise(Pq, 120.0, 31) + 0.5 * vnoise(Pq, 260.0, 37)).reshape(PAINT, PAINT)
broad = vnoise(P_, 6.0, 41).reshape(PAINT, PAINT)
mott = vnoise(P_, 40.0, 43).reshape(PAINT, PAINT)
cav = np.clip(soften(ao, 1), 0, 1)
big = np.clip(soften(ao_big, 2), 0, 1)
up = np.clip(nobj[..., 2], 0, 1)

col = Lc["mid"] * E(0.92 + 0.16 * rnd) * E(1 + 0.20 * broad + 0.06 * mott)
lw = np.clip(0.42 * up ** 1.3 + 0.55 * bend, 0, 0.8)
col = col * (1 - E(lw)) + Lc["light"] * E(lw)
groove = sstep(0.15, 0.7, ridge)
lightr = sstep(0.35, 0.8, -ridge)
col = col * (1 - E(0.45 * groove)) + Lc["groove"] * E(0.45 * groove)
col = col * (1 - E(0.18 * lightr)) + Lc["light"] * E(0.18 * lightr)
under = np.clip(-nobj[..., 2], 0, 1)
col = col * (1 - E(0.35 * under)) + Lc["dark"] * E(0.35 * under)
tipw = sstep(0.93, 1.0, s_) * (1.0 - (kind == 3))
col = col * (1 - E(0.35 * tipw)) + Lc["tip"] * E(0.35 * tipw)

# knots and breaks, from the texel's position (object space of its own piece) and the piece index of the texel
KN, BR = [], []
for nm, brs in PIECES.items():
    for br in brs:
        for kn in br.knots:
            KN.append((kn["c"], kn["r"], PIECE_ID[nm]))
        for bp in br.breaks:
            BR.append((bp, PIECE_ID[nm]))
for c, r, ip in KN:
    d = (np.linalg.norm(P_ - c, axis=1) / r).reshape(PAINT, PAINT)
    d = np.where(pid == ip, d, 9.0)
    ring = sstep(1.45, 0.95, d) * (1 - sstep(0.75, 0.5, d))
    core = sstep(0.8, 0.45, d)
    col = col * (1 - E(0.6 * ring)) + Lc["knot_ring"] * E(0.6 * ring)
    col = col * (1 - E(0.85 * core)) + Lc["knot"] * E(0.85 * core)
for bp, ip in BR:
    near = (np.linalg.norm(P_ - bp["c"], axis=1) < bp["r"] * 2.2) & (pid.ravel() == ip)
    pv = np.full(len(P_), -1.0)
    pv[near] = plane_value(bp, P_[near])
    pv = pv.reshape(PAINT, PAINT)
    face = sstep(-0.0032, -0.0008, pv)
    rim = sstep(-0.008, -0.0035, pv) * (1 - face)
    rad = (np.linalg.norm(P_ - bp["c"], axis=1) / bp["r"]).reshape(PAINT, PAINT)
    rings = 0.5 + 0.5 * np.sin(rad * 18.0 + 3.0 * mott)
    fcol = Lc["break"] * E(0.9 + 0.1 * rings - 0.12 * sstep(0.6, 1.0, rad))
    col = col * (1 - E(0.7 * rim)) + Lc["break_rim"] * E(0.7 * rim)
    col = col * (1 - E(face)) + fcol * E(face)

deep = E(1 - cav ** 1.1 * big ** 0.8)
col = col * (1 - 0.45 * deep) + Lc["deep"] * 0.45 * deep
col = np.maximum(col, Lc["deep"] * 0.9)
col = np.clip(col, 0, 1)
srgb = np.where(col <= 0.0031308, col * 12.92, 1.055 * np.power(col, 1 / 2.4) - 0.055)
img_p = bpy.data.images.new(f"{BASE}_albedo", PAINT, PAINT, alpha=False)
img_p.pixels.foreach_set(np.concatenate([srgb, np.ones(srgb.shape[:2] + (1,))], axis=2).astype(np.float32).ravel())
img_p.update()
img_p.pack()

nt = mat.node_tree
for n in list(nt.nodes):
    if n.type != "OUTPUT_MATERIAL":
        nt.nodes.remove(n)
b = nt.nodes.new("ShaderNodeBsdfPrincipled")
nt.links.new(b.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
tx = nt.nodes.new("ShaderNodeTexImage")
tx.image = img_p
nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
ROUGH, SPEC_ = 0.9, 0.15
b.inputs["Roughness"].default_value, b.inputs["Specular"].default_value, b.inputs["Metallic"].default_value = ROUGH, SPEC_, 0.0
for im in list(bpy.data.images):
    if im is not img_p:
        bpy.data.images.remove(im)
scene.world = None
for o in objs:
    o.location = (0.0, 0.0, 0.0)
    for nm in ("info", "info2", "info3"):
        o.data.color_attributes.remove(o.data.color_attributes[nm])
bpy.context.view_layer.update()

bpy.ops.object.select_all(action="DESELECT")
for o in [root] + objs:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f"{BASE}.glb"), export_format="GLB", use_selection=True,
                          export_apply=True, export_yup=True, export_cameras=False, export_lights=False,
                          export_animations=False, export_extras=False, export_materials="EXPORT",
                          export_texcoords=True, export_normals=True, export_tangents=True, export_colors=False,
                          export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{BASE}.blend"), compress=True)

info_out = {"version": "TW001", "seed": SEED, "grid_m": H, "target_tris_per_piece": TARGET_TRIS, "pieces": LOG,
            "total_tris": sum(len(o.data.polygons) for o in objs),
            "paint_atlas_px": PAINT, "paint_coverage": COVERAGE, "uv_overlap_px_1024": UV_OVERLAP,
            "palette_srgb": PAL, "roughness": ROUGH, "specular": SPEC_,
            "bake": {"ao_small_m": 0.03, "ao_large_m": 0.25, "samples": 96, "dilate_px": DIL,
                     "pieces_apart_for_bake_m": APART}}
json.dump(info_out, open(os.path.join(OUT, f"{BASE}_build_info.json"), "w"), indent=1)
print("DONE", info_out["total_tris"])
