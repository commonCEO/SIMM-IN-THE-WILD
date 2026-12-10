"""ENV-005 pine P005 builder (Fable). Answers Codex 1bda273 and a802a6d (P005 current after R003): one whole tree
with the TIP-G001 tapered-lobe method (native E035 PASS for the terminal profile) and its listed fixes. P001 to P004
and the TIP-G001 sources unchanged.

From P004 (native E033: lost the dense tapering lower envelope, naked trunk interval at the low view, rubber hands
with blunt fat fingertips) and TIP-G001 (E035: terminal method passes; close upper body still a broad crumpled mass,
one buried tip, terminal nubs, low-angle downward claws):
  Envelope: P003's fuller descending lower envelope (base reach 1.80 m, sprays drooping 0.56 to 0.74 of their
            length; P004 0.36 to 0.56; crown down to about 1.0 m as P003), lowest tier at 1.60 m, with P004's unequal branching (2 or 3 unequal sprays
            per bough, unequal gaps round the trunk) and less height stagger (12 cm, P004 17 cm), so each tier reads
            as a descending shelf. Height about 5.5 m, canopy 3.0 to 3.3 m.
  Sprays:   TIP-G001: P004's spray body ends where its tips leave it and closes under them; each tip is a lobe swept
            along a smooth curve, one tip's share of the spray width and the spray's own thickness where it leaves,
            tapering to a 1.6 to 2.2 cm rounded end; sprays and tips thicker than P004's (no frilled edges); blends 0.6 x the smaller local section radius (0.6 to 4.5 cm at
            tips, up to 6 cm at limbs and core), the carried radius blended with the same weight (no creases).
  Fixes:    the taper narrows with zero slope at both ends ((1 - v)^e (1 + e v), v = u^1.8), so the end radius is reached
            gradually, with no neck and no cap nub. Tips run on along their spray; about 75 % turn gently up at the
            end, the rest end level or a little lower (P004 added up to 26 degrees of droop: downward claws). Every
            tip's last 30 % is checked against all other parts; a buried tip is turned up (6 to 30 degrees), sideways
            or shortened until it clears, else removed (kept if its whole spray would go), and the result is reported. The warp drops from 1.2 cm at 3.2 per m to
            0.4 cm at 2 per m, so broad sprays stay convex instead of crumpled.
  Meshing:  bounded, sparse two-pass surface nets: a coarse pass (3 fine cells) marks the cells near the surface and
            the fine field (8 mm) is evaluated only inside them, then one bounded projection; no dense fine grid is
            held. Decimated to TRI_CROWN. Build cost is reported in the build info.
Trunk, bark, materials and the painted bake as P004 (matte teal body, deep teal recesses, yellow-green on open
sky-facing ridge crests; margin 0, dilation, paint style by nearest material ID; no light direction).

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_pine_p005.py -- <out_dir> [seed]
  blender -t 1 -b <out_dir>/pine_p005.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/pine_p005.glb
  PINE_PREVIEW=1 ...: geometry only, writes pine_preview.glb (not a delivery). PINE_LOWER=1: lower two tiers only.
  PINE_GRID=0.012 ...: coarser fine grid for previews.

Blender Z-up metres, pivot at the trunk centre on the ground, front towards -Y = Godot +Z:
  ENV005_Pine_P005            identity root empty
    ENV005_Pine_P005_Trunk    trunk with root flare                                  pine_bark
    ENV005_Pine_P005_Crown    fused crown (limbs, sprays, lobes, top, leader)         pine_foliage
Deterministic with blender -t 1: same seed gives the same GLB.
"""
import bpy, bmesh, math, random, sys, os, json, time
import numpy as np
from mathutils import Vector, noise

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
SEED = int(argv[1]) if len(argv) > 1 else 17
os.makedirs(OUT, exist_ok=True)
rng = random.Random(SEED)
NAME = "ENV005_Pine_P005"
PREVIEW = bool(os.environ.get("PINE_PREVIEW"))

T_START = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"

HEIGHT = 5.50
TRUNK_R0 = 0.17
TRUNK_TOP = 4.75
TRI_CROWN = 96000                 # P004 84,000: the thinner lobes need a few more

# ---------------------------------------------------------------- 3D noise (numpy, seeded lattice; as R001)
LAT = 64
_lat = {}


def lattice(seed):
    if seed not in _lat:
        _lat[seed] = np.random.RandomState(1000 + SEED * 37 + seed).uniform(-1, 1, (LAT, LAT, LAT)).astype(np.float32)
    return _lat[seed]


def vnoise3(p, freq, seed):
    L = lattice(seed)
    q = p * freq + 17.3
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


def fbm(p, freq, seed, octaves=3):
    s, a, tot = 0, 1.0, 0
    for o in range(octaves):
        s = s + a * vnoise3(p, freq * (2.03 ** o), seed + 11 * o)
        tot += a
        a *= 0.5
    return s / tot


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def round_cone(p, a, b, r1, r2):
    """Exact distance to a round cone (sphere r1 at a, sphere r2 at b, tangent cone between)."""
    ba = b - a
    l2 = float(ba @ ba)
    rr = r1 - r2
    a2 = l2 - rr * rr
    il2 = 1.0 / l2
    pa = p - a
    y = pa @ ba
    z = y - l2
    w = pa * l2 - y[:, None] * ba
    x2 = (w * w).sum(1)
    y2 = y * y * l2
    z2 = z * z * l2
    k = np.sign(rr) * rr * rr * x2
    d_mid = (np.sqrt(np.maximum(x2 * a2 * il2, 0)) + y * rr) * il2 - r1
    d_b = np.sqrt(x2 + z2) * il2 - r2
    d_a = np.sqrt(x2 + y2) * il2 - r1
    return np.where(np.sign(z) * a2 * z2 > k, d_b, np.where(np.sign(y) * a2 * y2 < k, d_a, d_mid))


def unit(v):
    return v / np.linalg.norm(v)


# ---------------------------------------------------------------- trunk (P002's, unchanged in method)
def trunk_r(z):
    return TRUNK_R0 * (1 - 0.80 * min(1.0, z / TRUNK_TOP)) + 0.012


def trunk_axis(z):
    return np.array([0.015 * math.sin(z * 0.9) * z, -0.010 * math.sin(z * 0.7) * z, z], np.float32)


BUTT = [(rng.uniform(0, 2 * math.pi), rng.uniform(0.7, 1.2)) for _ in range(5)]


def build_trunk():
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    nside = 18
    zs = [-0.02, 0.0, 0.04, 0.09, 0.15, 0.23, 0.33, 0.46, 0.62, 0.82, 1.05, 1.4, 1.9, 2.5, 3.1, 3.7, 4.3, 4.8, TRUNK_TOP]
    zs = sorted(set(zs))
    rings = []
    for z in zs:
        ring = []
        zc = max(0.0, z)
        lean = Vector(trunk_axis(zc).tolist()) - Vector((0, 0, zc))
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
    for v in bm.verts:
        if v.co.z < 0.0:
            v.co.z = 0.0
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("pine_trunk")
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------- crown: bough hierarchy (limb -> sprays -> lobes)
UP = np.array([0, 0, 1], np.float32)
PR = 0.84            # a spray's axis runs to this fraction of its length; P004's tip layout uses it
ARCH = 0.30          # spray edges sit lower than its middle: a convex, ridged top
RE_RANGE = (0.016, 0.022)                 # lobe end radius (m): soft rounded ends
BODY_A0, BODY_B0 = 0.55, 0.55             # where the spray body starts closing under its lobes (fraction of its length)
K_TIP_MAX, K_PART_MAX, K_MIN = 0.045, 0.060, 0.006
UPTURN = 0.75                             # share of tips whose end turns gently up (the reference's shelf tips)


class Spray:
    """P004's spray layout (axis, leaf outline, thickness, 2 to 4 unequal tip paths), used for its geometry only.
    Changed from P004: tip directions. Every tip runs on along the spray; about 75 % turn gently up at the end,
    the rest end level or a little lower. P004's added droop (up to 26 degrees more at the end) made downward
    claws at the low camera."""

    def __init__(self, base, az, L, W, droop, rise, seed, n_tip, small=False):
        sr = random.Random(seed)
        self.d = np.array([math.cos(az), math.sin(az), 0], np.float32)
        self.side = np.array([-math.sin(az), math.cos(az), 0], np.float32)
        self.base, self.L, self.W = np.asarray(base, np.float32), L, W
        self.rise, self.droop = rise, droop
        M = 10
        self.ss = np.linspace(0, PR, M + 1).astype(np.float32)
        self.pts = np.array([self.axis(s) for s in self.ss], np.float32)
        self.tan = np.array([self.tangent(s) for s in self.ss], np.float32)
        self.nrm = np.array([unit(np.cross(t, self.side)) for t in self.tan], np.float32)
        x = self.ss / PR
        prof = np.sin(math.pi * np.clip(0.20 + 0.75 * x, 0, 1)) ** 0.7        # leaf outline: widest near 0.4 to 0.6
        self.a = (W * 0.5 * np.maximum(0.38, prof)).astype(np.float32)
        T0 = min(0.15, 0.13 * L + 0.035)                                     # P004 0.12, 0.11 L + 0.025: thin, frilled
        self.b = np.maximum(0.58 * self.a, T0 * (1 - 0.40 * x)).astype(np.float32)
        rf = float(np.clip(W * 0.32, 0.050 if small else 0.066, 0.12))
        us = sorted(sr.uniform(-0.75, 0.75) for _ in range(n_tip)) if n_tip > 1 else [sr.uniform(-0.15, 0.15)]
        for k in range(1, len(us)):                                           # keep tips apart
            us[k] = max(us[k], us[k - 1] + 0.42)
        sh = (us[0] + us[-1]) / 2
        us = [float(np.clip(u - sh, -0.85, 0.85)) for u in us]
        self.paths = []
        for j, uu in enumerate(us):
            c = abs(uu)
            r = rf * sr.uniform(0.80, 1.20) * (1 - 0.15 * c)
            s0 = sr.uniform(0.05, 0.30)
            s1 = PR * sr.uniform(0.62, 0.96) * (1 - 0.18 * c)                # tips leave at different points
            P0 = self.on_top(s0, uu * 0.35, 0.25 * r)
            P1 = self.on_top(s1, uu * 0.80, 0.30 * r)
            alpha = uu * math.radians(34) + math.radians(sr.uniform(-10, 10))
            dirh = unit(self.d * math.cos(alpha) + self.side * math.sin(alpha))
            tg = self.tangent(s1)
            pitch = math.atan2(-tg[2], math.hypot(tg[0], tg[1]))
            Lf = float(np.clip(L * sr.uniform(0.12, 0.28) * (1 - 0.25 * c), 0.07, 0.28))   # P004 0.16 to 0.40
            if sr.random() < UPTURN:                                          # runs on, its end turning gently up
                p1 = pitch + math.radians(sr.uniform(-2, 8))
                p2 = p1 - math.radians(sr.uniform(8, 20))
            else:                                                             # runs on, ending level or a little lower
                p1 = pitch + math.radians(sr.uniform(0, 8))
                p2 = p1 + math.radians(sr.uniform(-4, 6))
            P2 = P1 + (dirh * math.cos(p1) - UP * math.sin(p1)) * (0.55 * Lf)
            P3 = P2 + (dirh * math.cos(p2) - UP * math.sin(p2)) * (0.45 * Lf)
            self.paths.append({"j": j, "P": [P0, P1, P2, P3], "r": float(r), "Lf": Lf})

    def axis(self, s):
        return self.base + self.d * (s * self.L) + UP * (self.L * (self.rise * s - self.droop * s * s))

    def tangent(self, s):
        return unit(self.d * self.L + UP * (self.L * (self.rise - 2 * self.droop * s)))

    def interp(self, arr, s):
        x = np.clip(s / PR * (len(self.ss) - 1), 0, len(self.ss) - 1 - 1e-6)
        i = int(x)
        t = x - i
        return arr[i] * (1 - t) + arr[i + 1] * t

    def on_top(self, s, u, sink):
        a, b = self.interp(self.a, s), self.interp(self.b, s)
        n = unit(self.interp(self.nrm, s))
        h = b * math.sqrt(max(0.0, 1 - u * u)) - ARCH * a * u * u
        return self.axis(s) + self.side * (u * a) + n * (h - sink)


def smin_r(d, r, d2, r2, kmax):
    """TIP-G001: smooth union with a blend radius from the local section radii (0.6 x the smaller); the carried
    radius is blended with the same weight, so k never jumps where the nearest part changes (a jump leaves a crease)."""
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
    """TIP-G001: a swept elliptical section along a polyline: half width a (sideways), half thickness b, ellipsoidal
    ends with radius b along the path. sdf returns distance and the local section radius (b)."""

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
    """TIP-G001: the spray body (P004's axis, leaf outline, arch and thickness) ends where its tips leave it and
    closes under them (outline narrowing past BODY_A0, thickness past BODY_B0), so the spray divides into its tips."""

    def __init__(self, sp, s_end):
        ss = np.linspace(0, s_end, 11).astype(np.float32)
        x = ss / s_end
        wa, wb = sstep(BODY_A0, 1.0, x), sstep(BODY_B0, 1.0, x)
        a = np.array([sp.interp(sp.a, v) for v in ss]) * (1 - 0.55 * wa)
        b = np.array([sp.interp(sp.b, v) for v in ss]) * (1 - 0.45 * wb)
        Sweep.__init__(self, np.array([sp.axis(v) for v in ss]), a, b, side=sp.side, arch=ARCH)


def taper(u, e):
    """Full like a leaf for most of the lobe, then narrowing with zero slope at the end, so the end radius is
    reached gradually: no neck and no little cap nub (TIP-G001's (1 - u^3)^0.75 narrowed steeply in the last few cm)."""
    v = u ** 1.8
    return (1 - v) ** e * (1 + e * v)


class Lobe(Sweep):
    """One tip as a narrow lobe of the spray: a ridge on the spray's top from P0, leaving it at P1, tapering along its
    own length to the end radius re at P3, with a rounded end."""

    def __init__(self, path, re, a1, b1):
        P = path["P"]
        pts = catmull(P, 7)
        seglen = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        t = seglen / seglen[-1]
        t1 = float(t[7])                                          # sample index of P1 (7 per segment)
        u = np.clip((t - t1) / (1 - t1), 0, 1)
        g = np.clip(t / t1, 0, 1)
        a = np.where(t < t1, a1 * (0.65 + 0.35 * g), re + (a1 - re) * taper(u, 1.25))
        b = np.where(t < t1, b1 * (0.55 + 0.45 * g), re + (b1 - re) * taper(u, 1.10))
        Sweep.__init__(self, pts, a, b)
        self.re = re


class CSpray:
    """A spray as TIP-G001's candidate: the closing body plus one lobe per tip, joined with size-dependent blends."""

    def __init__(self, sp, seed, small=False):
        sr = random.Random(seed)
        self.sp = sp
        self.paths = sp.paths
        self.res = [sr.uniform(*RE_RANGE) for _ in self.paths]
        self.a1, self.b1, s1s = [], [], []
        amin = 0.035 if small else 0.060
        for pth in self.paths:       # one tip's share of the spray width there, and the spray's thickness there
            s1 = min(float(np.dot(np.asarray(pth["P"][1]) - sp.base, sp.d)) / sp.L, PR)
            s1s.append(s1)
            a1 = float(np.clip(1.15 * sp.interp(sp.a, s1) / len(self.paths), amin, 0.12))
            self.a1.append(a1)
            self.b1.append(float(np.clip(0.80 * sp.interp(sp.b, s1), 0.03, 0.85 * a1)))
        self.s_end = float(np.mean(s1s))
        self.body = Body(sp, self.s_end)
        self.make_lobes()

    def make_lobes(self):
        self.sp.paths = self.paths
        self.lobes = [Lobe(pth, re, a1, b1) for pth, re, a1, b1 in zip(self.paths, self.res, self.a1, self.b1)]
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


class Limb:
    """Short rounded limb from the trunk core to the point where a bough splits into its sprays."""

    def __init__(self, a, b, ra, rb):
        self.a, self.b, self.ra, self.rb = np.asarray(a, np.float32), np.asarray(b, np.float32), ra, rb
        pad = max(ra, rb) + 0.08
        self.lo, self.hi = np.minimum(self.a, self.b) - pad, np.maximum(self.a, self.b) + pad

    def sdf(self, p):
        return round_cone(p, self.a, self.b, self.ra, self.rb), np.full(len(p), self.rb, np.float32)


def bough(base, az, L, n_spray, arc, droop, seed, small=False):
    """A limb that splits into n_spray unequal, overlapping sprays fanned over the angle 'arc' (radians); P004's."""
    sr = random.Random(seed)
    d = np.array([math.cos(az), math.sin(az), 0], np.float32)
    ls = L * sr.uniform(0.16, 0.28)
    split = np.asarray(base, np.float32) + d * ls + UP * (ls * sr.uniform(0.02, 0.12))
    r0 = float(np.clip(0.07 * L + 0.03, 0.04, 0.12))
    parts = [Limb(base, split, r0, r0 * 0.80)]
    Lr = L - ls
    order = list(range(n_spray))
    sr.shuffle(order)
    info = []
    for k in range(n_spray):
        off = (k - (n_spray - 1) / 2) / max(1, n_spray - 1) if n_spray > 1 else 0.0
        da = off * arc + math.radians(sr.uniform(-6, 6))
        lk = Lr * (1.0 if order[k] == 0 else sr.uniform(0.58, 0.90))              # one leading spray, others shorter
        wk = 2 * math.pi * 0.66 * L * (arc / (2 * math.pi) + 0.06) / max(1, n_spray) * sr.uniform(1.15, 1.50)
        wk = float(np.clip(wk, 0.12, 0.62 * lk + 0.08))
        dk = droop * sr.uniform(0.80, 1.22)
        rk = sr.uniform(0.06, 0.18)
        sb = split + UP * sr.uniform(-0.03, 0.05)
        nt = int(np.clip(round(wk / 0.15 + sr.uniform(-0.6, 0.6)), 2, 4)) if not small else 2
        sp = Spray(sb, az + da, lk, wk, dk, rk, seed * 7 + k, nt, small=small)
        parts.append(CSpray(sp, seed * 11 + k, small=small))
        info.append(len(sp.paths))
    for pt in parts:
        pt.bid = seed
    return parts, info


# P003's fuller, descending lower envelope (reach 1.80 m at the base, sprays drooping 0.56 to 0.74 of their length; P003
# 0.62 to 0.80) with P004's unequal branching and staggered heights; the lowest tier at 1.60 m so the crown reaches 1.0 m
TIER_H = (1.60, 2.24, 2.84, 3.38, 3.88, 4.34)
R_BASE, R_TOP = 1.80, 0.52
GOLD = math.radians(137.5)
LOWER_ONLY = bool(os.environ.get("PINE_LOWER"))
PARTS = []
NB = NS = NT = 0
whorls = [h + (rng.uniform(-0.05, 0.05) if 0 < i < len(TIER_H) - 1 else 0.0) for i, h in enumerate(TIER_H)]
az0 = rng.uniform(0, 2 * math.pi)
sid = 4000
TIERS = []
for i, h in enumerate(whorls):
    if LOWER_ONLY and i > 1:
        break
    f = (h - whorls[0]) / (whorls[-1] - whorls[0])
    R = R_TOP + (R_BASE - R_TOP) * (1 - f) ** 0.95
    n = int(np.clip(round(2.6 + 3.2 * R), 4, 8))
    az0 += GOLD
    TIERS.append({"height": round(h, 3), "reach": round(R, 3), "boughs": n})
    gaps = np.array([rng.uniform(0.75, 1.25) for _ in range(n)])          # unequal spacing round the trunk
    angs = az0 + np.concatenate([[0], np.cumsum(gaps[:-1])]) / gaps.sum() * 2 * math.pi
    for j in range(n):
        az = float(angs[j])
        hh = h + rng.uniform(-0.12, 0.12) * (1.0 if i < 4 else 0.6)        # staggered, less than P004 (0.17)
        L = R / 1.00 * rng.uniform(0.86, 1.02)
        arc = 2 * math.pi * gaps[j] / gaps.sum() * rng.uniform(0.85, 1.10)
        ns = 3 if (L > 0.9 and rng.random() < 0.6) else 2
        droop = rng.uniform(0.56, 0.74) * (0.85 + 0.15 * (1 - f))
        tr = trunk_r(hh)
        base = trunk_axis(hh) + np.array([math.cos(az), math.sin(az), 0], np.float32) * (tr * 0.5)
        ps, info = bough(base, az, L, ns, arc, droop, sid)
        PARTS += ps
        NB += 1
        NS += len(info)
        NT += sum(info)
        sid += 1
if not LOWER_ONLY:
    # top: a short asymmetric tuft of small boughs round a narrow, leaning leader (P004's)
    for zr, Lr, nr in ((4.76, 0.50, 4), (5.00, 0.32, 3)):
        az0 += GOLD
        for j in range(nr):
            az = az0 + 2 * math.pi * j / nr + math.radians(rng.uniform(-25, 25))
            base = trunk_axis(zr) + np.array([math.cos(az), math.sin(az), 0], np.float32) * 0.03
            ps, info = bough(base, az, Lr * rng.uniform(0.75, 1.15), 2, math.radians(50), rng.uniform(0.70, 1.00), sid,
                             small=True)
            PARTS += ps
            NB += 1
            NS += len(info)
            NT += sum(info)
            sid += 1
BOUGHS = PARTS
print("BOUGHS", NB, "SPRAYS", NS, "TIPS", NT, "PARTS", len(PARTS))

LEAD_TIP = np.array([0.07, -0.035, HEIGHT - 0.03], np.float32)
LEAD_MID = np.array([0.025, -0.012, 5.12], np.float32)
CORE = [(trunk_axis(1.30), trunk_axis(4.70), trunk_r(1.30) + 0.035, trunk_r(4.70) + 0.035),
        (trunk_axis(4.70), LEAD_MID, trunk_r(4.70) + 0.040, 0.050),
        (LEAD_MID, LEAD_TIP, 0.050, 0.020)]
if LOWER_ONLY:
    CORE[0] = (trunk_axis(1.30), trunk_axis(3.10), trunk_r(1.30) + 0.035, trunk_r(3.10) + 0.035)
WARP, WARP_F = 0.004, 2.0          # P004: 1.2 cm at 3.2 per m, which crumpled the broad sprays


def field_raw(p, skip=None):
    """Crown signed distance (no warp) at points p (N, 3); skip: one part left out (the buried-tip check)."""
    d = round_cone(p, *CORE[0]).astype(np.float32)
    r = np.full(len(p), CORE[0][2], np.float32)
    if not LOWER_ONLY:
        d = np.minimum(np.minimum(d, round_cone(p, *CORE[1])), round_cone(p, *CORE[2])).astype(np.float32)
    for bo in BOUGHS:
        if bo is skip:
            continue
        m = np.all((p >= bo.lo) & (p <= bo.hi), axis=1)
        if not m.any():
            continue
        db, rb = bo.sdf(p[m])
        d[m], r[m] = smin_r(d[m], r[m], db, rb, K_PART_MAX)
    return d


def field(p):
    if WARP:
        p = p + WARP * np.stack([fbm(p, WARP_F, 70 + 3 * k, 2) for k in range(3)], 1)
    return field_raw(p)


# ---------------------------------------------------------------- buried-tip check (Codex 1bda273)
def rot(v, k, ang):
    k = unit(k)
    return v * math.cos(ang) + np.cross(k, v) * math.sin(ang) + k * float(k @ v) * (1 - math.cos(ang))


def buried(cs, lb):
    """The lobe's last 30 % (its end) against every other part of the crown. Buried: its centre line comes within
    half its own section of another part's surface or inside it, so at least half the end is hidden. Touching
    (reported, not changed): within its section plus 1 cm."""
    i0 = int(0.7 * len(lb.pts))
    d = field_raw(lb.pts[i0:], skip=cs)
    return bool(np.any(d < 0.5 * lb.b[i0:])), float(d.min()), bool(np.any(d < lb.b[i0:] + 0.010))


TIP_CHECK = {"checked": 0, "clear": 0, "turned": 0, "shortened": 0, "removed": 0, "still_buried": 0, "touching_after": 0,
             "moves": []}
for cs in [b for b in BOUGHS if isinstance(b, CSpray)]:
    drop = []
    for li in range(len(cs.paths)):
        TIP_CHECK["checked"] += 1
        bad, dmin, _ = buried(cs, cs.lobes[li])
        if not bad:
            TIP_CHECK["clear"] += 1
            continue
        P = [np.asarray(x, np.float32) for x in cs.paths[li]["P"]]
        dirn = unit(P[3] - P[1])
        axis_up = unit(np.cross(dirn, UP))                     # rotating about this turns the tip upward
        done = None
        for ang, side_ang, scale in [(6, 0, 1.0), (12, 0, 1.0), (18, 0, 1.0), (10, 15, 1.0), (10, -15, 1.0), (24, 0, 1.0),
                                     (18, 22, 0.8), (18, -22, 0.8), (30, 0, 0.7), (30, 25, 0.6), (30, -25, 0.6),
                                     (15, 40, 0.8), (15, -40, 0.8)]:
            Q = list(P)
            for k in (2, 3):
                v = (P[k] - P[1]) * scale
                v = rot(v, axis_up, -math.radians(ang)) if ang else v
                v = rot(v, UP, math.radians(side_ang)) if side_ang else v
                Q[k] = P[1] + v
            cs.paths[li]["P"] = Q
            cs.make_lobes()
            if not buried(cs, cs.lobes[li])[0]:
                done = (ang, side_ang, scale)
                break
        if done is None:                                       # hidden in its neighbour whatever its direction:
            cs.paths[li]["P"] = P                              # it adds nothing visible, so it is removed
            drop.append(li)
        elif done[2] < 1.0:
            TIP_CHECK["shortened"] += 1
        else:
            TIP_CHECK["turned"] += 1
        TIP_CHECK["moves"].append({"end_before": [round(float(c), 3) for c in P[3]], "clearance_before_m": round(dmin, 3),
                                   "fix": "removed" if done is None else {"up_deg": done[0], "side_deg": done[1],
                                                                          "length": done[2]}})
    if drop and len(drop) < len(cs.paths):
        keep = [i for i in range(len(cs.paths)) if i not in drop]
        cs.paths = [cs.paths[i] for i in keep]
        cs.res, cs.a1, cs.b1 = [cs.res[i] for i in keep], [cs.a1[i] for i in keep], [cs.b1[i] for i in keep]
        TIP_CHECK["removed"] += len(drop)
        NT -= len(drop)
    elif drop:
        TIP_CHECK["still_buried"] += len(drop)
    cs.make_lobes()
for cs in [b for b in BOUGHS if isinstance(b, CSpray)]:
    TIP_CHECK["touching_after"] += sum(buried(cs, lb)[2] for lb in cs.lobes)
print("TIP_CHECK", {k: v for k, v in TIP_CHECK.items() if k != "moves"})


def grad(fn, p, e=0.004):
    g = np.zeros_like(p)
    for k in range(3):
        dp = np.zeros(3, np.float32)
        dp[k] = e
        g[:, k] = (fn(p + dp) - fn(p - dp)) / (2 * e)
    return g


# ---------------------------------------------------------------- bounded meshing: sparse two-pass surface nets
# A coarse pass (3 fine cells) over the crown's box marks the coarse cells near the surface (|F| < NEAR_M at a
# corner, or a sign change); the fine field is evaluated only at the corners of the fine cells inside them, and
# surface nets run on that sparse set. No dense fine grid is held, so memory and time follow the surface area.
H = float(os.environ.get("PINE_GRID", "0.008"))
RC = 3
HC = H * RC
NEAR_M = 0.045
allb = np.array([[bo.lo, bo.hi] for bo in BOUGHS])
X0 = np.floor(np.minimum(allb[:, 0].min(0), [-0.3, -0.3, 1.0]) / HC) * HC
X1 = np.ceil(np.maximum(allb[:, 1].max(0), [0.3, 0.3, HEIGHT + 0.06]) / HC) * HC
X0, X1 = X0.astype(np.float32), X1.astype(np.float32)
NC = np.round((X1 - X0) / HC).astype(int) + 1                 # coarse points per axis
NG = (NC - 1) * RC + 1                                         # fine points per axis
STR = np.array([NG[1] * NG[2], NG[2], 1], np.int64)            # linear index strides of the fine lattice
COST = {"coarse_points": int(np.prod(NC)), "fine_lattice_points": int(np.prod(NG))}
print("GRID", H, "coarse", NC.tolist(), "fine", NG.tolist())


def eval_chunks(fn, pts, chunk=200000):
    out = np.empty(len(pts), np.float32)
    for s in range(0, len(pts), chunk):
        out[s:s + chunk] = fn(pts[s:s + chunk])
    return out


def sparse_nets(fn):
    t0 = time.time()
    cax = [X0[a] + HC * np.arange(NC[a], dtype=np.float32) for a in range(3)]
    gy, gz = np.meshgrid(cax[1], cax[2], indexing="ij")
    FC = np.empty(tuple(NC), np.float32)
    for ix in range(NC[0]):
        FC[ix] = eval_chunks(fn, np.stack([np.full(gy.size, cax[0][ix], np.float32), gy.ravel(), gz.ravel()], 1)).reshape(gy.shape)
    near_c, pos_c = np.abs(FC) < NEAR_M, FC > 0
    shp = tuple(s - 1 for s in FC.shape)
    act, anyp, alln = np.zeros(shp, bool), np.zeros(shp, bool), np.ones(shp, bool)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                sl = (slice(dx, dx + shp[0]), slice(dy, dy + shp[1]), slice(dz, dz + shp[2]))
                act |= near_c[sl]
                anyp |= pos_c[sl]
                alln &= pos_c[sl]
    act |= anyp & ~alln
    del FC, near_c, pos_c, anyp, alln
    cc = np.argwhere(act).astype(np.int64)
    COST["active_coarse_cells"] = int(len(cc))
    COST["coarse_s"] = round(time.time() - t0, 1)
    # fine lattice points at the corners of the fine cells inside active coarse cells
    o = np.arange(RC + 1)
    off = np.stack(np.meshgrid(o, o, o, indexing="ij"), -1).reshape(-1, 3)
    PL = []
    for s in range(0, len(cc), 50000):
        pts = (cc[s:s + 50000, None, :] * RC + off[None]).reshape(-1, 3)
        PL.append(np.unique(pts @ STR))
    PL = np.unique(np.concatenate(PL))
    COST["fine_points_evaluated"] = int(len(PL))
    ijk = np.stack([PL // STR[0], (PL // STR[1]) % NG[1], PL % NG[2]], 1)
    PF = eval_chunks(fn, (X0 + H * ijk).astype(np.float32))
    COST["fine_s"] = round(time.time() - t0 - COST["coarse_s"], 1)

    def lookup(L):
        i = np.searchsorted(PL, L)
        i = np.minimum(i, len(PL) - 1)
        return i, PL[i] == L

    # crossing edges and the cells round them (a cell is named by its lowest corner's linear index)
    ex, ec, eq = [], [], []
    for a in range(3):
        j, ok = lookup(PL + STR[a])
        ok &= ijk[:, a] < NG[a] - 1
        i0 = np.nonzero(ok)[0]
        i1 = j[ok]
        f0, f1 = PF[i0], PF[i1]
        b0, b1 = [b for b in range(3) if b != a]
        cr = ((f0 < 0) != (f1 < 0)) & (ijk[i0, b0] >= 1) & (ijk[i0, b1] >= 1) \
            & (ijk[i0, b0] < NG[b0] - 1) & (ijk[i0, b1] < NG[b1] - 1)     # interior edges only
        i0, i1, f0, f1 = i0[cr], i1[cr], f0[cr], f1[cr]
        t = f0 / (f0 - f1)
        pt = ijk[i0].astype(np.float64)
        pt[:, a] += t
        base = PL[i0]
        cells = np.stack([base - STR[b0] - STR[b1], base - STR[b1], base, base - STR[b0]], 1)   # cyclic round the edge
        ex.append(np.repeat(pt, 4, 0))
        ec.append(cells.ravel())
        q = cells.copy()
        flip = (f0 >= 0) ^ ((b0 - a) % 3 != 1)       # same winding on all three axes; outwards from inside
        q[flip] = q[flip][:, ::-1]
        eq.append(q)
    allc = np.concatenate(ec)
    ucell, inv = np.unique(allc, return_inverse=True)
    P = np.concatenate(ex)
    cnt = np.bincount(inv)
    verts = np.stack([np.bincount(inv, weights=P[:, k]) for k in range(3)], 1) / cnt[:, None]
    verts = (X0 + H * verts).astype(np.float32)
    quads = np.concatenate(eq)
    faces = np.searchsorted(ucell, quads)
    COST["verts_before_projection"] = int(len(verts))
    # one bounded projection step onto the zero set (forward differences, 4 evaluations per vertex)
    e = 0.3 * H
    f = eval_chunks(fn, verts)
    g = np.stack([(eval_chunks(fn, verts + np.array([e if k == a else 0 for k in range(3)], np.float32)) - f) / e
                  for a in range(3)], 1)
    step = (f / np.maximum((g * g).sum(1), 1e-4))[:, None] * g
    nrm = np.linalg.norm(step, axis=1, keepdims=True)
    verts = verts - step * np.minimum(1, 0.5 * H / np.maximum(nrm, 1e-9))
    COST["nets_s"] = round(time.time() - t0, 1)
    return verts.astype(np.float32), faces


def orient_check(verts, faces, fn, n=2000):
    """Sample quads: share whose normal points along the field gradient (outwards); expected 1.0."""
    sel = faces[np.linspace(0, len(faces) - 1, min(n, len(faces))).astype(int)]
    v = verts[sel]
    fn_ = np.cross(v[:, 2] - v[:, 0], v[:, 3] - v[:, 1])
    return float(((fn_ * grad(fn, v.mean(1))).sum(1) > 0).mean())


DROPPED = []


def keep_large(F, nv, min_faces):
    par = np.arange(nv)

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    for f in F:
        r0 = find(f[0])
        for v in f[1:]:
            r = find(v)
            if r != r0:
                par[r] = r0
    roots = np.array([find(f[0]) for f in F])
    u, cnt = np.unique(roots, return_counts=True)
    min_faces = max(min_faces, int(0.02 * cnt.max()))
    big = set(u[cnt >= min_faces].tolist())
    keep = np.array([r in big for r in roots])
    print("PIECES", len(u), "kept", len(big), "sizes", sorted(cnt.tolist())[-4:])
    DROPPED.extend(sorted(cnt[cnt < min_faces].tolist()))
    return F[keep]


T_MESH = time.time()
cv, cf = sparse_nets(field)
ORIENT = orient_check(cv, cf, field)
if ORIENT < 0.98:
    cf = cf[:, ::-1]
    ORIENT = orient_check(cv, cf, field)
COST["outward_share"] = round(ORIENT, 4)
print("NETS", len(cv), len(cf), "orient", ORIENT)
cf = keep_large(cf, len(cv), 200)
COST["mesh_total_s"] = round(time.time() - T_MESH, 1)
print("COST", COST)


# ---------------------------------------------------------------- materials (bark from P002's source maps; foliage flat, painted later)
def vnoise2(shape, cells, seed):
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


def lin(h):
    c = hexrgb(h)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def bark_maps():
    Hh = Ww = 1024
    groove = vnoise2((Hh, Ww), (5, 36), 91)
    fis = np.clip((0.34 - groove) / 0.14, 0, 1)
    plate = vnoise2((Hh, Ww), (10, 14), 92)
    t = np.clip(0.18 + 0.30 * plate + 0.55 * fis, 0, 1)[..., None]
    alb = hexrgb("7A4A2C") * (1 - t) + hexrgb("44281A") * t
    alb = alb * (0.97 + 0.06 * vnoise2((Hh, Ww), (40, 60), 93)[..., None])
    hgt = -0.9 * fis + 0.15 * plate
    return alb, hgt


def normal_from_height(hgt, strength):
    gy, gx = np.gradient(hgt)
    n = np.stack([-gx * strength, -gy * strength, np.ones_like(hgt)], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


def to_image(name, arr, non_color=False):
    h, w = arr.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=False)
    if non_color:
        img.colorspace_settings.name = "Non-Color"
    rgba = np.concatenate([np.clip(arr, 0, 1), np.ones((h, w, 1))], axis=2).astype(np.float32)
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.pack()
    return img


b_alb, b_h = bark_maps()
bark_img, bark_nimg = to_image("pine_bark_albedo", b_alb), to_image("pine_bark_normal", normal_from_height(b_h, 2.0), True)

FOL_BODY = "2A6150"


def make_bark():
    m = bpy.data.materials.new("pine_bark")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bark_img
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    tn = nt.nodes.new("ShaderNodeTexImage")
    tn.image = bark_nimg
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = 0.8
    nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.85
    b.inputs["Specular"].default_value = 0.15
    return m


def make_foliage():
    m = bpy.data.materials.new("pine_foliage")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = tuple(lin(FOL_BODY)) + (1,)
    b.inputs["Roughness"].default_value = 0.80
    b.inputs["Specular"].default_value = 0.18
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 14.0       # soft clay dents of several cm, no needles, no grain
    nz.inputs["Detail"].default_value = 1.5
    nz.inputs["Roughness"].default_value = 0.4
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Distance"].default_value = 0.004
    bp.inputs["Strength"].default_value = 1.0
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


MAT = {"foliage": make_foliage(), "bark": make_bark()}

# ---------------------------------------------------------------- build objects
root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
trunk_me = build_trunk()
trunk_me.materials.append(MAT["bark"])
trunk_me.use_auto_smooth = True
trunk_me.auto_smooth_angle = math.radians(60)
ob_t = bpy.data.objects.new(f"{NAME}_Trunk", trunk_me)
scene.collection.objects.link(ob_t)
ob_t.parent = root

used = np.unique(cf)
remap = -np.ones(len(cv), np.int64)
remap[used] = np.arange(len(used))
me = bpy.data.meshes.new("pine_crown")
VV, FF = cv[used].astype(np.float32), remap[cf].astype(np.int32)
me.vertices.add(len(VV))
me.vertices.foreach_set("co", VV.ravel())
me.loops.add(FF.size)
me.loops.foreach_set("vertex_index", FF.ravel())
me.polygons.add(len(FF))
me.polygons.foreach_set("loop_start", np.arange(0, FF.size, 4, dtype=np.int32))
me.polygons.foreach_set("loop_total", np.full(len(FF), 4, np.int32))
me.update(calc_edges=True)
me.validate(clean_customdata=False)
me.materials.append(MAT["foliage"])
ob_c = bpy.data.objects.new(f"{NAME}_Crown", me)
scene.collection.objects.link(ob_c)
ob_c.parent = root
bpy.context.view_layer.objects.active = ob_c
n0 = sum(len(p.vertices) - 2 for p in me.polygons)
T_DEC = time.time()
dec = ob_c.modifiers.new("dec", "DECIMATE")
dec.ratio = min(1.0, TRI_CROWN / n0)
dec.use_collapse_triangulate = True
bpy.ops.object.select_all(action="DESELECT")
ob_c.select_set(True)
bpy.ops.object.modifier_apply(modifier="dec")
for p in me.polygons:
    p.use_smooth = True
me.use_auto_smooth = True
me.auto_smooth_angle = math.radians(80)
COST["decimate_s"] = round(time.time() - T_DEC, 1)
print("DECIMATE Crown", n0, "->", len(me.polygons))
objs = [ob_t, ob_c]

if PREVIEW:
    bpy.ops.object.select_all(action="DESELECT")
    for o in [root] + objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "pine_preview.glb"), export_format="GLB", use_selection=True,
                              export_yup=True, export_cameras=False, export_lights=False, export_animations=False)
    vv = np.array([v.co[:] for o in objs for v in o.data.vertices])
    print("PREVIEW_SIZE", (vv.max(0) - vv.min(0)).round(3).tolist(), vv.min(0).round(3).tolist())
    print("PREVIEW_TRIS", {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs})
    sys.exit(0)

# ---------------------------------------------------------------- UVs: trunk keeps its tube UVs (bark source), crown smart project; one packed Paint atlas
bpy.ops.object.select_all(action="DESELECT")
ob_c.select_set(True)
bpy.context.view_layer.objects.active = ob_c
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(80), island_margin=0.0, area_weight=0.0, scale_to_bounds=False)
bpy.ops.object.mode_set(mode="OBJECT")
ob_c.data.uv_layers[0].name = "UVMap"

PAINT, NPAINT = 2048, 2048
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
bpy.context.view_layer.objects.active = objs[1]
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.pack_islands(rotate=True, margin=0.002)
bpy.ops.object.mode_set(mode="OBJECT")


def uv_overlap_px(objects, n=1024):
    """Atlas texels whose centres fall inside faces of two different parts (numpy raster of the Paint UVs)."""
    owner = np.zeros((n, n), dtype=np.int8)
    clash = np.zeros((n, n), dtype=bool)
    for oi, o in enumerate(objects, start=1):
        uvd = np.array([l.uv for l in o.data.uv_layers["Paint"].data], np.float64) * n
        mine = np.zeros((n, n), dtype=bool)
        for p in o.data.polygons:
            uv = uvd[list(p.loop_indices)]
            for t in range(1, len(uv) - 1):
                a, b, c = uv[0], uv[t], uv[t + 1]
                x0, x1 = max(0, int(min(a[0], b[0], c[0]))), min(n - 1, int(max(a[0], b[0], c[0])) + 1)
                y0, y1 = max(0, int(min(a[1], b[1], c[1]))), min(n - 1, int(max(a[1], b[1], c[1])) + 1)
                dd = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                if abs(dd) < 1e-12:
                    continue
                X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
                l1 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / dd
                l2 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / dd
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
    """Margin 0 (multi-object margin can paint over other parts' islands, found on T002); dilate afterwards."""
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
    saved = {}
    for key, m in MAT.items():
        nt = m.node_tree
        out = nt.nodes["Material Output"]
        saved[key] = [l.from_socket for l in out.inputs["Surface"].links]
        em = nt.nodes.new("ShaderNodeEmission")
        em.name = "tmp_emit"
        nt.links.new(build(nt, key), em.inputs["Color"])
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    r = bake("EMIT", new_img(name, PAINT), samples=4)
    for key, m in MAT.items():
        nt = m.node_tree
        nt.links.new(saved[key][0], nt.nodes["Material Output"].inputs["Surface"])
        for n in [n for n in nt.nodes if n.name.startswith("tmp_")]:
            nt.nodes.remove(n)
    return r


MID = {"foliage": 0.0, "bark": 0.5}


def edge_id(nt, key):
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    geo.name = "tmp_geo"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    comb.name = "tmp_comb"
    nt.links.new(geo.outputs["Pointiness"], comb.inputs[0])
    comb.inputs[1].default_value = 0.0
    comb.inputs[2].default_value = MID[key] + 0.25          # + 0.25: texels no face covers stay 0 (coverage)
    return comb.outputs[0]


def position(nt, key):
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    geo.name = "tmp_geo"
    return geo.outputs["Position"]


alb_lin = bake("DIFFUSE", new_img("bake_color", PAINT, non_color=False), pass_filter={"COLOR"}, samples=4)
wbake.light_settings.distance = 0.10                     # small AO: between fingers, finger roots, bark grooves
ao = bake("AO", new_img("bake_ao", PAINT), samples=128)[..., 0]
wbake.light_settings.distance = 0.90                     # large AO: crown interior, under each tier
ao_big = bake("AO", new_img("bake_ao_big", PAINT), samples=96)[..., 0]
nobj = bake("NORMAL", new_img("bake_nobj", PAINT), normal_space="OBJECT", samples=1) * 2.0 - 1.0
img_n = new_img("pine_p005_normal", NPAINT, float_buf=False)
nt_tan = bake("NORMAL", img_n, normal_space="TANGENT", samples=4)
eh = emit_bake("bake_edge", edge_id)
pos = emit_bake("bake_pos", position)


def soften(a, n=2):
    for _ in range(n):
        p = np.pad(a, 1, mode="edge")
        a = sum(p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9.0
    return a


COV = eh[..., 2] > 0.1
DIL = 8
alb_lin, ao, ao_big, nobj, eh, pos = (dilate(x, COV, DIL) for x in (alb_lin, ao, ao_big, nobj, eh, pos))
nt_tan = dilate(nt_tan, COV, DIL)
img_n.pixels.foreach_set(np.concatenate([nt_tan, np.ones(nt_tan.shape[:2] + (1,))], axis=2).astype(np.float32).ravel())
img_n.update()
COVERAGE = round(float(COV.mean()), 4)
print("BAKE_COVERAGE", COVERAGE)
point, mid = soften(eh[..., 0], 2), eh[..., 2] - 0.25
KEYS = np.array(list(MID.values()))
near = KEYS[np.abs(mid[..., None] - KEYS).argmin(-1)]
is_bark = (near == MID["bark"])[..., None]
ao = soften(ao, 2)
ao_big = soften(ao_big, 4)
convex = sstep(0.506, 0.56, point)
up = np.clip(nobj[..., 2], 0, 1)
down = np.clip(-nobj[..., 2], 0, 1)
P = pos.reshape(-1, 3).astype(np.float32)
patch = fbm(P, 2.5, 51, 2).reshape(PAINT, PAINT)          # broad tint drift between boughs, about 40 cm
rxy = np.hypot(pos[..., 0], pos[..., 1])
renv = np.maximum(0.25, R_BASE * np.clip((HEIGHT - pos[..., 2]) / (HEIGHT - 1.25), 0, 1))
tip = sstep(0.62, 0.95, rxy / renv)                          # outer finger tips
cav = np.clip(ao, 0, 1) ** 1.3
big = np.clip(ao_big, 0, 1)

# foliage: P002's colour family. Teal body, dark teal in gaps and under tiers, a green lift where it faces the sky and
# is open, slightly lighter and greener tips, a soft light rim on convex ridges. No light direction painted in.
BODY, TIPC = lin(FOL_BODY), lin("4C8C5C")
RECESS, SUN, RIM = lin("0B2A27"), lin("6A9E57"), lin("A6C66C")
fol = BODY * (1 - 0.45 * tip[..., None]) + TIPC * 0.45 * tip[..., None]
fol = fol * (0.94 + 0.10 * sstep(-0.6, 0.6, patch)[..., None])
fol = fol * (0.72 + 0.28 * cav[..., None])
fol = fol * (1 - 0.65 * (1 - cav[..., None])) + RECESS * 0.65 * (1 - cav[..., None])
fol = fol * (1 - 0.60 * (1 - big[..., None])) + RECESS * 0.60 * (1 - big[..., None]) * 0.9
fol = fol * (1 - 0.30 * down[..., None]) + RECESS * 0.30 * down[..., None]
lit = (np.clip(up * 1.25, 0, 1) ** 1.2 * big ** 0.8 * cav)[..., None]
fol = fol * (1 - 0.50 * lit) + SUN * 0.50 * lit
e = (convex * np.clip(0.15 + up, 0, 1) * big * cav)[..., None]       # lit yellow-green ridge crests
fol = fol * (1 - 0.40 * e) + RIM * 0.40 * e
# bark: P002's (warm cavity, light edges, darker under the crown)
bshade = 0.50 + 0.50 * cav
bark = alb_lin * (np.array([0.78, 0.58, 0.44]) + (1 - np.array([0.78, 0.58, 0.44])) * bshade[..., None]) * bshade[..., None] ** 0.35
bark = bark * (0.55 + 0.45 * big[..., None])
bark = bark * (1 - 0.30 * convex[..., None]) + np.clip(alb_lin * 1.5 + 0.05, 0, 1) * np.array([1.0, 0.84, 0.62]) * 0.30 * convex[..., None]
paint = np.where(is_bark, bark, fol)
paint = np.clip(paint, 0, 1)
paint = np.where(paint <= 0.0031308, paint * 12.92, 1.055 * np.power(paint, 1 / 2.4) - 0.055)
img_p = bpy.data.images.new("pine_p005_albedo", PAINT, PAINT, alpha=False)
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
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = img_p
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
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
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "pine_p005.glb"), export_format="GLB", use_selection=True,
                          export_apply=True, export_yup=True, export_cameras=False, export_lights=False,
                          export_animations=False, export_extras=False, export_materials="EXPORT",
                          export_texcoords=True, export_normals=True, export_tangents=True, export_colors=False,
                          export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "pine_p005.blend"), compress=True)

tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
info = {"version": "P005", "seed": SEED,
        "parts": {o.name: {"tris": tri(o), "materials": [m.name for m in o.data.materials]} for o in objs},
        "total_tris": sum(tri(o) for o in objs),
        "bounds_blender": {"min": [round(c, 4) for c in mn], "max": [round(c, 4) for c in mx],
                           "size": [round(c, 4) for c in (mx - mn)]},
        "review_bounds_m": {"height": 5.5, "canopy_width": [3.0, 3.3]},
        "tiers": TIERS, "boughs": NB, "sprays": NS, "tips": NT,
        "blend_m": {"rule": "0.6 x smaller local section radius", "min": K_MIN, "tip_max": K_TIP_MAX,
                    "part_max": K_PART_MAX},
        "lobe_end_radius_m": list(RE_RANGE), "warp_m": WARP, "warp_per_m": WARP_F,
        "tip_check": TIP_CHECK, "field_grid_step_m": H, "coarse_step_m": HC, "near_band_m": NEAR_M,
        "build_cost": dict(COST, total_s=round(time.time() - T_START, 1)), "dropped_loose_pieces_faces": DROPPED, "paint_atlas_px": PAINT, "paint_coverage": COVERAGE,
        "paint_atlas_cross_part_overlap_px_1024": UV_OVERLAP}
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, "pine_p005_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
