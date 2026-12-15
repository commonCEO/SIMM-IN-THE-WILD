"""ENV-010 pebbles ST001 builder (Fable). Answers Codex 4a1dc14: one small modular stone pickup set after the small
grey stones in the approved painting near (1210, 780) and (790, 958). One Blender file, one GLB, three mesh children
ST001_A, ST001_B, ST001_C under the identity root ST001. Every shell of a piece rests at z = 0 (Godot y = 0), the
piece's horizontal bounds are centred on the origin, long side along x. Then stop for native review.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_pebbles_st001.py -- <out_dir> [seed]
  blender -t 1 -b <out_dir>/pebbles_st001.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/pebbles_st001.glb
  ST_PREVIEW=1 ...: geometry only, writes st_preview.glb (not a delivery).
Run the whole build on one thread (-t 1; the bakes are also set to one thread), as TW001: the decimation and the bakes
then give the same GLB on any machine. The delivery GLB is the single-threaded re-export (export_glb.py).

Pieces (Blender x long, y depth with the front towards -y = Godot +Z, z up):
  ST001_A  a stone with a pitched top (a broad front slope and a shorter, steeper back slope meeting at a soft ridge
           behind the middle, hipped at both ends) and a small satellite stone at its front right
  ST001_B  a flatter asymmetrical wedge, high at the back left and falling to the front right, with two close chips
           at the low end
  ST001_C  a compact broken stone: a fresh, flatter break face at the right end with a crisper edge, and a worn
           shoulder at the top left (two broad chamfers with extra rounding)

Method. Each shell (a stone or a chip) is its own closed surface:
  - The shape is a convex polytope of 8 to 12 planes joined by a soft maximum (log-sum-exp, k = 8 to 9 mm on the
    stones, 2.2 to 2.8 mm on the chips), so every edge is a soft bevel. The sides stand steep (8 to 20 degrees from
    vertical) and the tops are flatter planes, so the faces read as planes. On the stones 8 % of an ellipsoid field
    is blended in so the faces bulge a little. The flat bottom (z = 0) is joined by a polynomial soft maximum (6 mm).
    C's worn shoulder is two broad chamfer planes joined to the rest by a 25 mm polynomial soft maximum; C's break
    face is joined last with a 3.5 mm soft maximum, so its edge is crisper than the worn ones.
  - Two octaves of smooth noise (about 1.5 mm and 0.6 mm on the stones, 0.3 to 0.5 mm on the chips) make the faces a
    little uneven; the noise fades out over the lowest 25 mm so the bottom stays flat.
  - The field is sampled on a 2.5 mm grid (1.2 mm for chips), turned into triangles by marching tetrahedra (numpy),
    smoothed lightly and reduced by Blender's collapse decimation (stones 1,400 to 1,550 triangles, chips 95 to 160).
  - Chips and the satellite are moved straight towards or away from their stone until the nearest gap is 7 mm, then
    every shell is moved so its lowest point is at z = 0. Each piece's horizontal bounds are then centred on 0.

Paint: one shared opaque material, one embedded albedo, smooth normals, no normal map. For every painted texel the
builder knows the texel's shell (a per-vertex shell index), its position and normal (bakes), and from the shell's own
field: the convexity (the Laplacian of the field without noise, 3 mm steps) and, on C, the distance to the break
plane. Weathered grey: a neutral mid grey with a set tone per shell, cooler blue-grey on the steep sides (the warm
game light turns them neutral), paler on upward faces, warm pale chipped highlights on the convex edges, a fresher
pale break face on C, restrained mineral mottling and faint pale flecks, a darker foot over the lowest 3 cm (1 cm on
chips) and soft occlusion (3 cm and 15 cm ambient occlusion, white sky). No light direction, so no cast shadow is painted. For the bake the pieces are moved apart;
they are put back at the origin before export.
"""
import bpy, bmesh, math, sys, os, json
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "/tmp/st001")
SEED = int(argv[1]) if len(argv) > 1 else 3
PREVIEW = bool(os.environ.get("ST_PREVIEW"))
os.makedirs(OUT, exist_ok=True)
NAME, BASE = "ST001", "pebbles_st001"
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"

# ---------------------------------------------------------------- noise (numpy, seeded lattice; as WF001 and TW001)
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


def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def smax(a, b, k):
    return -smin(-a, -b, k)


# ---------------------------------------------------------------- the stones
def pl(az, el, d):
    """a face: outward normal at azimuth az (degrees from +x towards +y; front is -90) and elevation el (degrees up
    from horizontal); the solid is n . (p - centre) <= d"""
    a, e = math.radians(az), math.radians(el)
    return [math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e), d]


class Shell:
    def __init__(self, name, kind, centre, planes, k, ell, ell_w=0.08, brk=None, wear=None, grid=0.0025,
                 tris=1450, noise=0.0015, seed=0, tone=1.0):
        self.name, self.kind = name, kind
        self.c = np.array([centre[0], centre[1], 0.0])
        self.P = np.array(planes, np.float64)
        self.k, self.ell, self.ell_w, self.brk, self.wear = k, np.array(ell, np.float64), ell_w, brk, wear
        self.grid, self.tris, self.noise, self.seed, self.tone = grid, tris, noise, seed, tone
        self.T = np.zeros(3)          # translation from the shell's field coordinates to the piece's object space

    def base(self, X):
        """field without noise, X in field coordinates"""
        q = X - self.c
        xs = q @ self.P[:, :3].T - self.P[:, 3]
        m = xs.max(1)
        poly = m + self.k * np.log(np.exp((xs - m[:, None]) / self.k).sum(1))
        r = self.ell
        e = q - np.array([0.0, 0.0, r[2] * 0.55])
        k0 = np.linalg.norm(e / r, axis=1)
        k1 = np.linalg.norm(e / (r * r), axis=1)
        ell = k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)
        if self.wear is not None:
            W = np.array(self.wear[0], np.float64)
            ws = q @ W[:, :3].T - W[:, 3]
            wm = ws.max(1)
            wpoly = wm + self.k * np.log(np.exp((ws - wm[:, None]) / self.k).sum(1))
            poly = smax(poly, wpoly, self.wear[1])
        f = (1 - self.ell_w) * poly + self.ell_w * ell
        f = smax(f, -q[:, 2], 0.006)
        if self.brk is not None:
            n, d, kb = np.array(self.brk[:3]), self.brk[3], self.brk[4]
            f = smax(f, q @ n - d, kb)
        return f

    def field(self, X):
        f = self.base(X)
        fade = sstep(0.004, 0.025, X[:, 2])
        nz = vnoise(X, 11.0, 11 + self.seed) + 0.4 * vnoise(X, 29.0, 13 + self.seed)
        return f + self.noise * fade * nz

    def break_value(self, X):
        if self.brk is None:
            return np.full(len(X), -1.0)
        q = X - self.c
        return q @ np.array(self.brk[:3]) - self.brk[3]


# ST001_A: a pitched top (front slope el 70, back slope el 42, ridge about 35 mm behind the middle at about 150 mm),
# hipped ends, steep sides (el 12 to 14), and a small flat satellite at the front right
A_MAIN = Shell("A_stone", "stone", (-0.03, 0.0), [
    pl(2, 12, 0.150), pl(-48, 14, 0.128), pl(-95, 12, 0.112), pl(-150, 14, 0.130), pl(172, 12, 0.158),
    pl(118, 12, 0.118), pl(70, 12, 0.112), pl(28, 14, 0.135),
    pl(-90, 70, 0.129), pl(90, 42, 0.1264), pl(0, 50, 0.160), pl(180, 45, 0.168)],
    k=0.008, ell=(0.16, 0.12, 0.15), tris=1450, seed=0, tone=1.0)
A_SAT = Shell("A_satellite", "chip", (0.150, -0.080), [
    pl(5, 12, 0.034), pl(-70, 15, 0.026), pl(-150, 12, 0.031), pl(170, 15, 0.030), pl(100, 12, 0.025),
    pl(40, 12, 0.029), pl(-60, 78, 0.026), pl(120, 50, 0.030)],
    k=0.0028, ell=(0.034, 0.026, 0.028), ell_w=0.0, grid=0.0012, tris=160, noise=0.0005, seed=1, tone=1.04)

# ST001_B: a flatter wedge, its top falling from the back left (about 130 mm) to the front right (about 60 mm), a
# chamfer on the high back-left corner, and two flat chips at the low end
B_MAIN = Shell("B_stone", "stone", (-0.035, 0.012), [
    pl(0, 14, 0.1725), pl(-50, 12, 0.135), pl(-100, 14, 0.123), pl(-155, 12, 0.155), pl(170, 14, 0.1725),
    pl(115, 12, 0.125), pl(65, 12, 0.123), pl(25, 14, 0.161),
    pl(-50, 78, 0.100), pl(135, 40, 0.200), pl(-100, 45, 0.125)],
    k=0.0085, ell=(0.19, 0.135, 0.125), tris=1400, seed=2, tone=0.80)
B_CHIP1 = Shell("B_chip1", "chip", (0.170, -0.090), [
    pl(0, 15, 0.026), pl(-65, 18, 0.020), pl(-140, 15, 0.024), pl(165, 15, 0.024), pl(95, 15, 0.020),
    pl(35, 15, 0.022), pl(-30, 72, 0.022), pl(150, 50, 0.026)],
    k=0.0025, ell=(0.027, 0.022, 0.024), ell_w=0.0, grid=0.0012, tris=120, noise=0.0004, seed=3, tone=0.96)
B_CHIP2 = Shell("B_chip2", "chip", (0.105, -0.150), [
    pl(10, 15, 0.019), pl(-75, 18, 0.016), pl(-150, 15, 0.018), pl(160, 15, 0.019), pl(85, 15, 0.016),
    pl(35, 15, 0.017), pl(-120, 70, 0.017), pl(60, 55, 0.019)],
    k=0.0022, ell=(0.020, 0.017, 0.018), ell_w=0.0, grid=0.0012, tris=95, noise=0.0003, seed=4, tone=1.02)

# ST001_C: compact and broken: a fresh break face at the right end (crisper, 3.5 mm), a worn shoulder at the top left
# and back left (two broad chamfers joined to the rest by a 25 mm soft maximum)
C_MAIN = Shell("C_stone", "stone", (0.0, 0.0), [
    pl(-35, 18, 0.160), pl(-98, 10, 0.125), pl(-160, 20, 0.160), pl(165, 9, 0.188), pl(118, 16, 0.140),
    pl(70, 11, 0.132), pl(28, 20, 0.150),
    pl(-80, 84, 0.146), pl(-110, 48, 0.162)],
    k=0.009, ell=(0.19, 0.13, 0.15), brk=pl(-4, 8, 0.180) + [0.0035],
    wear=([pl(178, 38, 0.198), pl(145, 42, 0.194)], 0.025), tris=1550, seed=5, tone=0.97)

PIECES = {"ST001_A": [A_MAIN, A_SAT], "ST001_B": [B_MAIN, B_CHIP1, B_CHIP2], "ST001_C": [C_MAIN]}
GAP = 0.007

# ---------------------------------------------------------------- marching tetrahedra (as TW001)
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


def shell_bounds(sh):
    """a box that holds the shell, from a coarse 10 mm sample of its field, padded by 12 mm; the bottom is z = 0"""
    q = np.stack(np.meshgrid(*[np.linspace(-0.25, 0.25, 51)] * 2, np.linspace(0, 0.25, 26), indexing="ij"), -1).reshape(-1, 3)
    ins = sh.base(q + sh.c) < 0.004
    pts = q[ins]
    lo, hi = pts.min(0) - 0.012, pts.max(0) + 0.012
    lo[2] = -0.006
    return lo + sh.c, hi + sh.c


def mesh_shell(sh):
    lo, hi = shell_bounds(sh)
    H = sh.grid
    shape = np.ceil((hi - lo) / H).astype(int) + 1
    gi = np.stack(np.meshgrid(*[np.arange(s) for s in shape], indexing="ij"), -1).reshape(-1, 3)
    X = lo + gi * H
    D = sh.field(X).reshape(shape)
    V, F = march(D, lo, H)
    print("MARCH", sh.name, shape.tolist(), len(V), len(F))
    me = bpy.data.meshes.new(sh.name + "_tmp")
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
    ob = bpy.data.objects.new(sh.name + "_tmp", me)
    scene.collection.objects.link(ob)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    dec = ob.modifiers.new("dec", "DECIMATE")
    dec.decimate_type = "COLLAPSE"
    dec.ratio = sh.tris / max(len(me.polygons), 1)
    dec.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier="dec")
    ob.select_set(False)
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    tri = np.zeros(len(me.polygons) * 3, dtype=np.int64)
    me.polygons.foreach_get("vertices", tri)
    V = co.reshape(-1, 3)
    F = tri.reshape(-1, 3)
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return V, F


def min_gap(A, B):
    best = 1e9
    for i in range(0, len(A), 256):
        d = np.linalg.norm(A[i:i + 256, None, :] - B[None, :, :], axis=2)
        best = min(best, float(d.min()))
    return best


# ---------------------------------------------------------------- shells: mesh, place, ground; pieces: join, centre
root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
mat = bpy.data.materials.new("st001_stone")
mat.use_nodes = True
objs, LOG = [], {}
SHELLS = []
for nm, shells in PIECES.items():
    meshes = []
    for sh in shells:
        V, F = mesh_shell(sh)
        meshes.append([V, F])
    main = meshes[0][0]
    for sh, mf in zip(shells[1:], meshes[1:]):
        u = sh.c - shells[0].c
        u[2] = 0
        u = unit(u)
        for _ in range(4):
            g = min_gap(mf[0] + sh.T, main)
            sh.T = sh.T + u * (GAP - g)
        sh.gap_m = round(min_gap(mf[0] + sh.T, main), 4)
    for sh, mf in zip(shells, meshes):
        sh.T[2] = -float((mf[0][:, 2]).min())
    allv = np.vstack([mf[0] + sh.T for sh, mf in zip(shells, meshes)])
    lo, hi = allv.min(0), allv.max(0)
    S = np.array([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, 0.0])
    verts, faces, sid = [], [], []
    for sh, mf in zip(shells, meshes):
        sh.T = sh.T + S
        base = sum(len(v) for v in verts)
        verts.append(mf[0] + sh.T)
        faces.append(mf[1] + base)
        sid.append(np.full(len(mf[0]), len(SHELLS)))
        SHELLS.append(sh)
    V = np.vstack(verts)
    F = np.vstack(faces)
    me = bpy.data.meshes.new(nm + "_mesh")
    me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F])
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    ob = bpy.data.objects.new(nm, me)
    scene.collection.objects.link(ob)
    ob.parent = root
    objs.append(ob)
    ob_sid = np.concatenate(sid)
    ca = me.color_attributes.new("info", "FLOAT_COLOR", "POINT")
    for i in range(len(me.vertices)):
        ca.data[i].color = (int(ob_sid[i]) / 16.0 + 0.03, 0.5, 0.5, 1.0)
    sz = V.max(0) - V.min(0)
    LOG[nm] = {"tris": len(me.polygons), "verts": len(me.vertices), "size_m": [round(float(s), 4) for s in sz],
               "shells": [{"name": sh.name, "kind": sh.kind, "tris": int(len(mf[1])),
                           "size_m": [round(float(s), 4) for s in ((mf[0] + sh.T).max(0) - (mf[0] + sh.T).min(0))],
                           "translation_m": [round(float(t), 4) for t in sh.T],
                           "gap_to_stone_m": getattr(sh, "gap_m", None),
                           "planes": [[round(float(v), 4) for v in p] for p in sh.P], "soft_max_k_m": sh.k,
                           "ellipsoid_m": [float(v) for v in sh.ell], "ellipsoid_weight": sh.ell_w,
                           "break_plane": sh.brk, "wear_planes_and_k": sh.wear, "grid_m": sh.grid, "noise_m": sh.noise}
                          for sh, mf in zip(shells, meshes)]}
    print("PIECE", nm, LOG[nm]["tris"], LOG[nm]["size_m"], [s["gap_to_stone_m"] for s in LOG[nm]["shells"]])
print("TOTAL_TRIS", sum(len(o.data.polygons) for o in objs))

if PREVIEW:
    bpy.ops.object.select_all(action="DESELECT")
    for o in [root] + objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "st_preview.glb"), export_format="GLB", use_selection=True,
                              export_yup=True, export_cameras=False, export_lights=False, export_animations=False,
                              export_colors=False)
    json.dump({"pieces": LOG}, open(os.path.join(OUT, "st_preview_info.json"), "w"), indent=1)
    sys.exit(0)

# ---------------------------------------------------------------- uv and bake (pieces moved apart, back to the origin after)
for o in objs:
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, area_weight=0.0, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")

APART = {"ST001_A": (0.0, 0.0, 0.0), "ST001_B": (1.0, 0.0, 0.0), "ST001_C": (2.0, 0.0, 0.0)}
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
    for _ in range(steps):
        acc = np.zeros_like(a)
        w = np.zeros(cov.shape, dtype=np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            acc += np.roll(a * cov[..., None], (dy, dx), (0, 1))
            w += np.roll(cov, (dy, dx), (0, 1))
        new = (~cov) & (w > 0)
        a[new] = acc[new] / w[new][:, None]
        cov = cov | new
    return a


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


AO_SMALL, AO_LARGE = 0.03, 0.15
wbake.light_settings.distance = AO_SMALL
ao = bake("AO", new_img("bake_ao", PAINT), samples=96)[..., 0]
wbake.light_settings.distance = AO_LARGE
ao_big = bake("AO", new_img("bake_ao_big", PAINT), samples=96)[..., 0]
nobj = bake("NORMAL", new_img("bake_nobj", PAINT), normal_space="OBJECT", samples=1) * 2.0 - 1.0
info = emit_bake("bake_info", attr("info"))
pos = emit_bake("bake_pos", obj_position)
COV = info[..., 1] > 0.05
COVERAGE = round(float(COV.mean()), 4)
print("BAKE_COVERAGE", COVERAGE)


def soften(a, n=2):
    for _ in range(n):
        p = np.pad(a, 1, mode="edge")
        a = sum(p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9.0
    return a


def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def lin(h):
    c = hexrgb(h)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


# ---------------------------------------------------------------- paint, per painted texel
# Painting stones near (1210, 780) and (790, 958): medians a89e87 and b1a68d under the painting's warm light, lit
# tops e7dbbb to f4ecd5, mid planes c3b8a6 to d3c7ad, shadow sides 6a6a5e to 9b8d73, foot 63583c.
PAL = {"mid": "9CA0A4", "cool": "74808B", "light": "E0E2E0", "chip": "F0E9D8", "break": "D2D0C8",
       "fleck": "D4D4D0", "foot": "55534E", "deep": "43423F"}
Lc = {k: lin(v) for k, v in PAL.items()}
EDGE_LAP = (12.0, 40.0)        # field Laplacian (1/m) from a plain face to a full chipped edge
idx = np.nonzero(COV.ravel())[0]
P = pos.reshape(-1, 3)[idx].astype(np.float64)
Nn = nobj.reshape(-1, 3)[idx].astype(np.float64)
Nn /= np.maximum(np.linalg.norm(Nn, axis=1), 1e-6)[:, None]
SID = np.clip(np.round((info.reshape(-1, 3)[idx, 0] - 0.03) * 16.0).astype(int), 0, len(SHELLS) - 1)
lap = np.zeros(len(idx))
bval = np.full(len(idx), -1.0)
tone = np.array([sh.tone for sh in SHELLS])[SID]
chip = np.array([sh.kind == "chip" for sh in SHELLS])[SID].astype(np.float64)
hstep = 0.003
for si, sh in enumerate(SHELLS):
    m = SID == si
    if not m.any():
        continue
    X = P[m] - sh.T
    f0 = sh.base(X)
    acc = -6.0 * f0
    for e in np.eye(3):
        acc = acc + sh.base(X + hstep * e) + sh.base(X - hstep * e)
    lap[m] = acc / hstep ** 2
    bval[m] = sh.break_value(X)
z = P[:, 2]
nz = Nn[:, 2]
broad = vnoise(P, 7.0, 41)
mott = vnoise(P, 34.0, 43)
tint = vnoise(P, 4.0, 47)
flk = vnoise(P, 90.0, 53)
E = lambda a: a[:, None]

col = Lc["mid"] * E(tone) * E(1 + 0.12 * broad + 0.04 * mott)
col = col * (1 + 0.035 * E(tint) * np.array([1.0, 0.4, -0.8]))          # restrained mineral tint, warm to cool
sidew = 1 - sstep(0.30, 0.80, nz)
col = col * (1 - E(0.60 * sidew)) + Lc["cool"] * E(0.60 * sidew * tone)
upw = sstep(0.50, 0.92, nz)
col = col * (1 - E(0.45 * upw)) + Lc["light"] * E(0.45 * upw * tone)
fl = sstep(0.62, 0.90, flk)
col = col * (1 - E(0.12 * fl)) + Lc["fleck"] * E(0.12 * fl)
edge = sstep(EDGE_LAP[0], EDGE_LAP[1], lap) * sstep(0.012, 0.035, z)
edge = edge * (0.75 + 0.25 * sstep(-0.2, 0.4, mott)) * sstep(0.25, 0.60, nz)   # the top rims, not the upright edges
col = col * (1 - E(0.75 * edge)) + Lc["chip"] * E(0.75 * edge)
bf = sstep(-0.006, -0.0015, bval)
col = col * (1 - E(0.85 * bf)) + Lc["break"] * E(0.85 * bf * (0.92 + 0.08 * mott))
col = col * (1 - E(0.25 * chip)) + Lc["chip"] * E(0.25 * chip)       # the small chips read a little fresher
fh = np.where(chip > 0.5, 0.010, 0.030)
foot = 1 - sstep(0.0, fh, z)
col = col * (1 - E(0.55 * foot)) + Lc["foot"] * E(0.55 * foot)
cav = np.clip(soften(dilate(ao[..., None], COV, 4)[..., 0], 1), 0, 1).ravel()[idx]
big = np.clip(soften(dilate(ao_big[..., None], COV, 4)[..., 0], 2), 0, 1).ravel()[idx]
deep = E(1 - cav ** 1.1 * big ** 0.8)
col = col * (1 - 0.5 * deep) + Lc["deep"] * 0.5 * deep
col = np.clip(np.maximum(col, Lc["deep"] * 0.9), 0, 1)

DIL = 8
full = np.zeros((PAINT * PAINT, 3))
full[idx] = col
full = dilate(full.reshape(PAINT, PAINT, 3), COV, DIL)
srgb = np.where(full <= 0.0031308, full * 12.92, 1.055 * np.power(np.clip(full, 0, 1), 1 / 2.4) - 0.055)
img_p = bpy.data.images.new(f"{BASE}_albedo", PAINT, PAINT, alpha=False)
img_p.pixels.foreach_set(np.concatenate([srgb, np.ones(srgb.shape[:2] + (1,))], axis=2).astype(np.float32).ravel())
img_p.update()
img_p.pack()
PAINT_STATS = {"laplacian_p50_90_99_per_m": [round(float(np.percentile(lap[z > 0.012], q)), 1) for q in (50, 90, 99)],
               "edge_texels_over_half": int((edge > 0.5).sum()), "break_texels_over_half": int((bf > 0.5).sum()),
               "foot_texels_over_half": int((foot > 0.5).sum()), "painted_texels": int(len(idx))}
print("PAINT_STATS", PAINT_STATS)

nt = mat.node_tree
for n in list(nt.nodes):
    if n.type != "OUTPUT_MATERIAL":
        nt.nodes.remove(n)
b = nt.nodes.new("ShaderNodeBsdfPrincipled")
nt.links.new(b.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
tx = nt.nodes.new("ShaderNodeTexImage")
tx.image = img_p
nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
ROUGH, SPEC_ = 0.88, 0.2
b.inputs["Roughness"].default_value, b.inputs["Specular"].default_value, b.inputs["Metallic"].default_value = ROUGH, SPEC_, 0.0
for im in list(bpy.data.images):
    if im is not img_p:
        bpy.data.images.remove(im)
scene.world = None
for o in objs:
    o.location = (0.0, 0.0, 0.0)
    o.data.color_attributes.remove(o.data.color_attributes["info"])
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

info_out = {"version": "ST001", "seed": SEED, "gap_m": GAP, "pieces": LOG,
            "total_tris": sum(len(o.data.polygons) for o in objs),
            "paint_atlas_px": PAINT, "paint_coverage": COVERAGE, "uv_overlap_px_1024": UV_OVERLAP,
            "palette_srgb": PAL, "edge_laplacian_per_m": EDGE_LAP, "paint_stats": PAINT_STATS,
            "roughness": ROUGH, "specular": SPEC_,
            "bake": {"ao_small_m": AO_SMALL, "ao_large_m": AO_LARGE, "samples": 96, "dilate_px": DIL,
                     "pieces_apart_for_bake_m": APART}}
json.dump(info_out, open(os.path.join(OUT, f"{BASE}_build_info.json"), "w"), indent=1)
print("DONE", info_out["total_tris"])
