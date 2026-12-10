"""ENV-005 TIP-G001 two-spray clay method gate (Fable). Answers Codex b02102c: one limb with two unequal sprays, built
P004's way (baseline) and with the proposed tip method (candidate), same tip layout and envelope. Geometry gate only:
no texture bake, no full tree, no P005.

Source: one real P004 bough. The script runs build_pine_p004.py's crown set-up (seed 17, everything before its
mesher) and takes bough 2 (tier 1, about 2.1 m up, azimuth 174 degrees: a limb splitting into two unequal sprays,
1.07 m and 0.64 m long, with 4 and 3 tips). A short trunk stub (the P004 core, 0.30 m either side of the limb) is
fused in so the root join reads as in the tree.

  baseline:  P004 unchanged. Spray body plus tips as chains of round cones (end radius 0.46 to 0.60 of a 5.5 to
             11 cm tip radius), tip blend 4.5 cm, part blend 4 cm, 1.2 cm warp, 1.6 cm grid, then the same decimation
             ratio as the P004 crown (84,000 / 525,436).
  candidate: the same limb, spray axes and the same tip paths (P0 ridge start, P1 leaving point, P2, P3 end), but
             - the spray body (P004's axis, leaf outline, arch and thickness) ends where its tips leave it (the
               mean of their leaving points) and narrows over its last 45 % (to 0.45 of its width and 0.55 of its
               thickness) so it closes under them: the spray divides into its tips instead of ending in a broad
               blunt rim, and there is no thin tail;
             - each tip is a lobe swept along a smooth curve through those points, one tip's share of the spray
               width where it leaves the spray (half width 1.15 x the body half width / number of tips, 6 to
               12 cm; half thickness half of that), tapering along its own length to an end radius of 1.0 to 1.5 cm
               with a rounded cap (width (1 - u^3)^0.75, thickness (1 - u^2.2)^0.85: full, then narrowing near
               the end like a pointed leaf, not a cone or a spike); each lobe starts with the spray's own thickness
               there (0.8 x the body half thickness), so the spray divides into its tips;
             - blends follow the local size: k = 0.6 x the smaller local section radius, between 0.6 cm and 4.5 cm
               for tips, up to 6 cm for limb, spray and core joins;
             - the warp is scaled by local size (full 1.2 cm on the thick parts, down to 0.36 cm at the ends) so it
               cannot pinch an end off;
             - one 5 mm field over the branch, evaluated only near the surface (a 2 cm coarse pass marks the cells
               within 6 cm of it or crossing it, plus one cell of slack), then decimated to TRI_CANDIDATE (6,000) triangles,
               about the baseline's count: the fine field is needed before decimation, not after.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_tip_gate_g001.py -- <out_dir> baseline|candidate
  GATE_GRID=0.008 ...: coarser candidate grid for previews (not a delivery).

Blender Z-up metres, kept at its tree position (pivot is the tree's: trunk centre on the ground), front -Y = Godot +Z:
  ENV005_TipGate_G001_<Variant>           identity root empty
    ENV005_TipGate_G001_<Variant>_Branch  fused trunk stub, limb, two sprays and their tips   pine_gate_clay
Deterministic with blender -t 1: same variant gives the same GLB.
"""
import bpy, bmesh, math, random, sys, os, json
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(argv[0])
VARIANT = argv[1]
assert VARIANT in ("baseline", "candidate")
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- P004 crown set-up, unchanged (seed 17)
src = open(os.path.join(HERE, "build_pine_p004.py")).read()
cut = src.index('print("BOUGHS"')
sys.argv = ["p004", "--", OUT, "17"]
P4 = {"__name__": "p004_setup"}
exec(compile(src[:cut], "build_pine_p004.py", "exec"), P4)
for first, last in (("def grad(", "# ----------------------------------------------------------------"),
                    ("def surface_nets(", "Fg = field_on_grid()")):   # P004's mesher functions, unchanged
    i0 = src.index(first)
    exec(compile(src[i0:src.index(last, i0)], "build_pine_p004.py", "exec"), P4)
sys.argv = ["gate", "--"] + argv
BOUGH = 2
parts, i, bi = P4["PARTS"], 0, 0
while True:
    j = i + 1
    while j < len(parts) and parts[j].__class__.__name__ == "Spray":
        j += 1
    if bi == BOUGH:
        LIMB, SPRAYS = parts[i], parts[i + 1:j]
        break
    i, bi = j, bi + 1
assert len(SPRAYS) == 2
smin, sstep, round_cone, unit, fbm = P4["smin"], P4["sstep"], P4["round_cone"], P4["unit"], P4["fbm"]
trunk_axis, trunk_r, UP = P4["trunk_axis"], P4["trunk_r"], P4["UP"]
zb = float(LIMB.a[2])
STUB = (trunk_axis(zb - 0.30), trunk_axis(zb + 0.30), trunk_r(zb - 0.30) + 0.035, trunk_r(zb + 0.30) + 0.035)
NAME = f"ENV005_TipGate_G001_{VARIANT.capitalize()}"
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"


def tip_paths(sp):
    """Per tip j of a P004 spray: its path points P0..P3 and radius r (from the spray's cone chain)."""
    byj = {}
    for A, B, ra, rb, j in sp.cones:
        byj.setdefault(j, []).append((A, B, ra, rb))
    out = []
    for j in sorted(byj):
        cs = byj[j]
        out.append({"j": j, "P": [cs[0][0], cs[0][1], cs[1][1], cs[2][1]], "r": float(cs[0][3]),
                    "r_end_p004": float(cs[2][3])})
    return out


PATHS = [tip_paths(sp) for sp in SPRAYS]

# ---------------------------------------------------------------- candidate construction
RE_RANGE = (0.010, 0.015)
BODY_A0, BODY_B0 = 0.55, 0.55          # fraction of the body's length where its outline and thickness start narrowing
K_TIP_MAX, K_PART_MAX, K_MIN = 0.045, 0.060, 0.006


def smin_r(d, r, d2, r2, kmax):
    """Smooth union with a blend radius from the local section radii; the carried radius is blended with the same
    weight as the union, so k never jumps where the nearest part changes (a jump leaves a crease)."""
    k = np.clip(0.6 * np.minimum(r, r2), K_MIN, kmax)
    h = np.clip(0.5 + 0.5 * (d2 - d) / k, 0, 1)
    return d2 * (1 - h) + d * h - k * h * (1 - h), r2 * (1 - h) + r * h


def catmull(P, n):
    P = [np.asarray(p, np.float64) for p in P]
    Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    pts = []
    for s in range(len(P) - 1):
        p0, p1, p2, p3 = Q[s], Q[s + 1], Q[s + 2], Q[s + 3]
        for t in np.linspace(0, 1, n, endpoint=(s == len(P) - 2)):
            t2, t3 = t * t, t * t * t
            pts.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    return np.array(pts, np.float32)


class Sweep:
    """A swept elliptical section along a polyline: half width a (sideways), half thickness b (along the section's
    up), ellipsoidal ends with radius b along the path. Returns distance and the local section radius (b)."""

    def __init__(self, pts, a, b, side=None, arch=0.0):
        self.arch = arch
        self.pts, self.a, self.b = np.asarray(pts, np.float32), np.asarray(a, np.float32), np.asarray(b, np.float32)
        d = np.diff(self.pts, axis=0)
        tan = np.concatenate([d[:1], (d[:-1] + d[1:]) / 2, d[-1:]])
        self.tan = tan / np.linalg.norm(tan, axis=1, keepdims=True)
        if side is None:
            sd = np.cross(UP, self.tan)
            self.side = sd / np.linalg.norm(sd, axis=1, keepdims=True)
        else:
            self.side = np.repeat(np.asarray(side, np.float32)[None], len(self.pts), 0)
        nr = np.cross(self.tan, self.side)
        self.nrm = nr / np.linalg.norm(nr, axis=1, keepdims=True)
        pad = float(max(self.a.max(), self.b.max())) + 0.07
        self.lo, self.hi = self.pts.min(0) - pad, self.pts.max(0) + pad

    def sdf(self, p):
        A, B = self.pts[:-1], self.pts[1:]
        best = np.full(len(p), np.inf, np.float32)
        seg = np.zeros(len(p), np.int64)
        hh = np.zeros(len(p), np.float32)
        for i in range(len(A)):
            ba = B[i] - A[i]
            h = np.clip(((p - A[i]) @ ba) / float(ba @ ba), 0, 1)
            q = p - A[i] - h[:, None] * ba
            d2 = (q * q).sum(1)
            m = d2 < best
            best[m], seg[m], hh[m] = d2[m], i, h[m]
        w0, w1 = (1 - hh)[:, None], hh[:, None]
        foot = A[seg] * w0 + B[seg] * w1
        t = self.tan[seg] * w0 + self.tan[seg + 1] * w1
        s = self.side[seg] * w0 + self.side[seg + 1] * w1
        n = self.nrm[seg] * w0 + self.nrm[seg + 1] * w1
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        s /= np.linalg.norm(s, axis=1, keepdims=True)
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        a = self.a[seg] * w0[:, 0] + self.a[seg + 1] * w1[:, 0]
        b = self.b[seg] * w0[:, 0] + self.b[seg + 1] * w1[:, 0]
        v = p - foot
        vs = (v * s).sum(1)
        vn = (v * n).sum(1) + self.arch * a * np.clip(vs / a, -1.3, 1.3) ** 2
        q0 = np.stack([(v * t).sum(1) / b, vs / a, vn / b], 1)
        q1 = np.stack([(v * t).sum(1) / b ** 2, vs / a ** 2, vn / b ** 2], 1)
        k0 = np.linalg.norm(q0, axis=1)
        k1 = np.linalg.norm(q1, axis=1)
        return k0 * (k0 - 1) / np.maximum(k1, 1e-6), b


class Body(Sweep):
    """P004's spray body (same axis, leaf outline, arch and thickness up to where its tips leave it), but it ends
    there: past BODY_A0 of that length its outline narrows (thickness from BODY_B0) and it closes under the lobes,
    so the spray divides into its tips instead of ending in a broad rim or running on as a thin tail."""

    def __init__(self, sp, s_end):
        ss = np.linspace(0, s_end, 11).astype(np.float32)
        x = ss / s_end
        wa, wb = sstep(BODY_A0, 1.0, x), sstep(BODY_B0, 1.0, x)
        a = np.array([sp.interp(sp.a, v) for v in ss]) * (1 - 0.55 * wa)
        b = np.array([sp.interp(sp.b, v) for v in ss]) * (1 - 0.45 * wb)
        Sweep.__init__(self, np.array([sp.axis(v) for v in ss]), a, b, side=sp.side, arch=P4["ARCH"])   # P004 arch


class Lobe(Sweep):
    """One tip as a narrow lobe of the spray: a ridge on the spray's top from P0, leaving it at P1, tapering along
    its own length to the end radius re at P3 with a rounded end."""

    def __init__(self, path, re, a1, b1):
        P = path["P"]
        pts = catmull(P, 7)
        seglen = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        t = seglen / seglen[-1]
        t1 = float(t[7])                                          # sample index of P1 (7 per segment)
        u = np.clip((t - t1) / (1 - t1), 0, 1)
        g = np.clip(t / t1, 0, 1)
        fa = (1 - u ** 3.0) ** 0.75                                    # leaf-like: full, narrowing near the end
        fb = (1 - u ** 2.2) ** 0.85
        a = np.where(t < t1, a1 * (0.65 + 0.35 * g), re + (a1 - re) * fa)
        b = np.where(t < t1, b1 * (0.55 + 0.45 * g), re + (b1 - re) * fb)
        Sweep.__init__(self, pts, a, b)
        self.re = re


class CSpray:
    def __init__(self, sp, paths, seed):
        sr = random.Random(seed)
        self.res = [sr.uniform(*RE_RANGE) for _ in paths]
        self.a1, self.b1, s1s = [], [], []
        for pth in paths:              # one tip's share of the spray width there, and the spray's thickness there
            s1 = min(float(np.dot(np.asarray(pth["P"][1]) - sp.base, sp.d)) / sp.L, P4["PR"])
            s1s.append(s1)
            a1 = float(np.clip(1.15 * sp.interp(sp.a, s1) / len(paths), 0.060, 0.12))
            self.a1.append(a1)
            self.b1.append(float(np.clip(0.80 * sp.interp(sp.b, s1), 0.04, 0.85 * a1)))
        self.lobes = [Lobe(pth, re, a1, b1) for pth, re, a1, b1 in zip(paths, self.res, self.a1, self.b1)]
        self.s_end = float(np.mean(s1s))                                 # body closes where its tips leave it
        self.body = Body(sp, self.s_end)
        self.lo = np.min([self.body.lo] + [l.lo for l in self.lobes], 0)
        self.hi = np.max([self.body.hi] + [l.hi for l in self.lobes], 0)

    def sdf(self, p):
        d, r = self.body.sdf(p)
        for lb in self.lobes:
            m = np.all((p >= lb.lo) & (p <= lb.hi), axis=1)
            if m.any():
                dl, rl = lb.sdf(p[m])
                d[m], r[m] = smin_r(d[m], r[m], dl, rl, K_TIP_MAX)
        return d, r


CSPRAYS = [CSpray(sp, pth, 900 + k) for k, (sp, pth) in enumerate(zip(SPRAYS, PATHS))]
WARP = 0.012


def field_c_raw(p):
    d = round_cone(p, *STUB).astype(np.float32)
    r = np.full(len(p), STUB[2], np.float32)
    dl = round_cone(p, LIMB.a, LIMB.b, LIMB.ra, LIMB.rb).astype(np.float32)
    d, r = smin_r(d, r, dl, np.full(len(p), LIMB.rb, np.float32), K_PART_MAX)
    for cs in CSPRAYS:
        m = np.all((p >= cs.lo) & (p <= cs.hi), axis=1)
        if m.any():
            ds, rs = cs.sdf(p[m])
            d[m], r[m] = smin_r(d[m], r[m], ds, rs, K_PART_MAX)
    return d, r


def field_candidate(p):
    _, r = field_c_raw(p)
    amp = WARP * np.clip(r / 0.04, 0.30, 1.0)[:, None]
    q = p + amp * np.stack([fbm(p, 3.2, 70 + 3 * k, 2) for k in range(3)], 1)
    return field_c_raw(q)[0]


def field_baseline(p):
    """P004's field() restricted to this bough and the trunk stub."""
    p = p + WARP * np.stack([fbm(p, 3.2, 70 + 3 * k, 2) for k in range(3)], 1)
    F = round_cone(p, *STUB)
    for bo in [LIMB] + list(SPRAYS):
        m = np.all((p >= bo.lo) & (p <= bo.hi), axis=1)
        if m.any():
            F[m] = smin(F[m], bo.sdf(p[m]), P4["K_PART"])
    return F


FIELD = field_candidate if VARIANT == "candidate" else field_baseline
H = float(os.environ.get("GATE_GRID", "0.005")) if VARIANT == "candidate" else 0.016

# ---------------------------------------------------------------- grid, near-surface evaluation, surface nets
allb = np.array([[LIMB.lo, LIMB.hi]] + [[s.lo, s.hi] for s in SPRAYS] + [[c.lo, c.hi] for c in CSPRAYS])
X0 = np.floor(np.minimum(allb[:, 0].min(0), np.minimum(STUB[0], STUB[1]) - 0.25) / 0.02) * 0.02
X1 = np.ceil(np.maximum(allb[:, 1].max(0), np.maximum(STUB[0], STUB[1]) + 0.25) / 0.02) * 0.02
X0, X1 = X0.astype(np.float32), X1.astype(np.float32)
NG = np.round((X1 - X0) / H).astype(int) + 1
axes = [X0[a] + H * np.arange(NG[a], dtype=np.float32) for a in range(3)]
print("GRID", VARIANT, H, NG.tolist(), int(np.prod(NG)))


def eval_pts(pts, chunk=150000):
    out = np.empty(len(pts), np.float32)
    for s in range(0, len(pts), chunk):
        out[s:s + chunk] = FIELD(pts[s:s + chunk])
    return out


if H >= 0.016:
    gy, gz = np.meshgrid(axes[1], axes[2], indexing="ij")
    F = np.empty(tuple(NG), np.float32)
    for ix in range(NG[0]):
        F[ix] = eval_pts(np.stack([np.full(gy.size, axes[0][ix], np.float32), gy.ravel(), gz.ravel()], 1)).reshape(gy.shape)
    NEAR = int(np.prod(NG))
else:
    R = int(round(0.02 / H))                                  # coarse pass every R fine cells (2 cm)
    cax = [axes[a][::R] for a in range(3)]
    cg = np.stack(np.meshgrid(*cax, indexing="ij"), -1).reshape(-1, 3)
    FC = eval_pts(cg).reshape([len(c) for c in cax])
    near_c = np.abs(FC) < 0.06
    pos_c = FC > 0
    act = np.zeros(tuple(s - 1 for s in FC.shape), bool)        # coarse cells near the surface or crossing it
    anyp = np.zeros_like(act)
    alln = np.ones_like(act)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                sl = (slice(dx, dx + act.shape[0]), slice(dy, dy + act.shape[1]), slice(dz, dz + act.shape[2]))
                act |= near_c[sl]
                anyp |= pos_c[sl]
                alln &= pos_c[sl]
    act |= anyp & ~alln
    grow = act.copy()                                            # one coarse cell of slack all round
    for a in range(3):
        for sh in (-1, 1):
            grow |= np.roll(act, sh, a)
    act = grow
    F = np.repeat(np.repeat(np.repeat(np.sign(FC) * 0.05, R, 0), R, 1), R, 2)[:NG[0], :NG[1], :NG[2]].astype(np.float32)
    if F.shape != tuple(NG):
        F = np.pad(F, [(0, NG[a] - F.shape[a]) for a in range(3)], mode="edge")
    need = np.zeros(tuple(NG), bool)
    for c in np.argwhere(act):
        s0 = c * R
        need[s0[0]:s0[0] + R + 1, s0[1]:s0[1] + R + 1, s0[2]:s0[2] + R + 1] = True
    idx = np.argwhere(need)
    NEAR = len(idx)
    print("NEAR_POINTS", NEAR, "of", int(np.prod(NG)))
    F[tuple(idx.T)] = eval_pts(np.stack([axes[a][idx[:, a]] for a in range(3)], 1))
    del need, idx

P4["H"], P4["X0"] = H, X0
cv, cf = P4["surface_nets"](F, FIELD)
del F
print("NETS", len(cv), len(cf))
P4["DROPPED"].clear()
cf = P4["keep_large"](cf, len(cv), 60)
DROPPED = list(P4["DROPPED"])

# ---------------------------------------------------------------- object, decimation, export
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
mat = bpy.data.materials.new("pine_gate_clay")
mat.use_nodes = True
bs = mat.node_tree.nodes["Principled BSDF"]
bs.inputs["Base Color"].default_value = (0.55, 0.55, 0.55, 1)
bs.inputs["Roughness"].default_value = 0.8
bs.inputs["Specular"].default_value = 0.2
root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
used = np.unique(cf)
remap = -np.ones(len(cv), np.int64)
remap[used] = np.arange(len(used))
me = bpy.data.meshes.new("gate_branch")
me.from_pydata([tuple(map(float, v)) for v in cv[used]], [], [tuple(map(int, f)) for f in remap[cf]])
me.materials.append(mat)
ob = bpy.data.objects.new(f"{NAME}_Branch", me)
scene.collection.objects.link(ob)
ob.parent = root
bpy.context.view_layer.objects.active = ob
bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
bmesh.ops.triangulate(bm, faces=bm.faces)
bm.to_mesh(me)
bm.free()
n0 = len(me.polygons)
P004_RATIO = 84000 / 525436
TRI_CANDIDATE = int(os.environ.get("GATE_TRIS", "6000"))     # about the baseline count (5,222)
ratio = P004_RATIO if VARIANT == "baseline" else min(1.0, TRI_CANDIDATE / n0)
dec = ob.modifiers.new("dec", "DECIMATE")
dec.ratio = ratio
dec.use_collapse_triangulate = True
bpy.ops.object.select_all(action="DESELECT")
ob.select_set(True)
bpy.ops.object.modifier_apply(modifier="dec")
for p in me.polygons:
    p.use_smooth = True
me.use_auto_smooth = True
me.auto_smooth_angle = math.radians(80)
print("DECIMATE", n0, "->", len(me.polygons))

bpy.ops.object.select_all(action="DESELECT")
for o in (root, ob):
    o.select_set(True)
glb = os.path.join(OUT, f"tip_gate_g001_{VARIANT}.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
                          export_cameras=False, export_lights=False, export_animations=False, export_extras=False,
                          export_materials="EXPORT", export_normals=True, export_colors=False, export_skins=False,
                          export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"tip_gate_g001_{VARIANT}.blend"), compress=True)


def lobe_info(k, pth, cs):
    P = [np.asarray(x, float) for x in pth["P"]]
    end_t = unit(P[3] - P[2])
    out = {"spray": k, "tip": pth["j"], "P1": [round(float(c), 4) for c in P[1]], "P2": [round(float(c), 4) for c in P[2]],
           "P3": [round(float(c), 4) for c in P[3]], "end_dir": [round(float(c), 4) for c in end_t],
           "p004_tip_radius": round(pth["r"], 4), "p004_end_radius": round(pth["r_end_p004"], 4)}
    if VARIANT == "candidate":
        out["candidate_end_radius"] = round(cs.res[pth["j"]], 4)
    return out


tri = sum(len(p.vertices) - 2 for p in me.polygons)
vv = np.array([v.co[:] for v in me.vertices])
info = {"gate": "TIP-G001", "variant": VARIANT, "source": "build_pine_p004.py crown set-up, seed 17, bough 2",
        "bough": {"base": [round(float(c), 4) for c in LIMB.a], "split": [round(float(c), 4) for c in LIMB.b],
                  "spray_lengths": [round(s.L, 3) for s in SPRAYS], "spray_widths": [round(s.W, 3) for s in SPRAYS],
                  "spray_normals_mid": [[round(float(c), 4) for c in unit(s.interp(s.nrm, 0.5 * P4["PR"]))] for s in SPRAYS],
                  "tips": [len(p) for p in PATHS]},
        "grid_step_m": H, "near_surface_points": NEAR, "grid_points": int(np.prod(NG)),
        "faces_before_decimation": n0, "decimate_ratio": round(ratio, 5), "tris": tri,
        "dropped_loose_pieces_faces": DROPPED,
        "bounds_blender": {"min": vv.min(0).round(4).tolist(), "max": vv.max(0).round(4).tolist(),
                           "size": (vv.max(0) - vv.min(0)).round(4).tolist()},
        "blend_m": ({"tip_to_spray": P4["K_TIP"], "between_parts": P4["K_PART"]} if VARIANT == "baseline" else
                    {"rule": "0.6 x smaller local section radius", "min": K_MIN, "tip_max": K_TIP_MAX, "part_max": K_PART_MAX}),
        "warp_m": WARP if VARIANT == "baseline" else [round(WARP * 0.3, 4), WARP],
        "lobes": [lobe_info(k, pth, cs) for k, (pk, cs) in enumerate(zip(PATHS, CSPRAYS)) for pth in pk]}
print("BUILD_INFO", json.dumps({k: v for k, v in info.items() if k != "lobes"}))
with open(os.path.join(OUT, f"tip_gate_g001_{VARIANT}_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
