"""ENV-005 pine P004 builder (Fable). Answers Codex 703ee18 (P004, one whole-tree pass on P003's fused method, then
native review). P001 to P003 unchanged.

P003's problems from the native review: each bough was one broad smooth palm with a row of short, nearly equal round
fingers along its rim ("green dripping tablecloths"), tiers were level circular skirts, the top was knobbly, and the
paint was one sage/mint value.

P004 method: the same signed distance field and surface nets mesher (one fused volume, no separate shells), with a
three-level hierarchy per bough instead of palm plus fingers:
  Limb:    a short tapered round cone out of the trunk core, rising slightly; carries the sprays.
  Sprays:  2 or 3 per bough, unequal (one leading spray at full length, the others 0.58 to 0.90 of it), fanned over
           the bough's share of the circle and overlapping at their roots. Each is an arched sweep with a leaf outline
           (narrow at the limb, widest past the middle, tapering to the end) and a rounded thick section, so a ridge
           runs from the limb along its top into the tips.
  Tips:    2 to 4 per spray, each a tapered chain of round cones starting as a low ridge on top of the spray and running
           out past its edge. Unequal lengths, radii, start points and angles; about a quarter curl gently up and out,
           the rest droop by different amounts. Smooth-unioned into the spray (blend 4.5 cm), so they grow out of the
           mass. Ends taper to about half the radius: softly rounded, not blunt.
  Boughs:  4 to 8 per tier with unequal gaps round the trunk and heights staggered by up to 17 cm (less near the top),
           so a tier is not one horizontal ring. Blended to the core (8 cm) and each other (4 cm).
  Top:     two small rings of short two-spray boughs and a narrow leader that leans slightly, instead of P003's stacked
           tufts.
Canopy about 3.0 to 3.3 m wide at 5.5 m (REVIEW bounds from 703ee18, no collider, layout or scale change).
Trunk, bark and the painted bake as P003. Paint: P003's family with a deeper teal body and recess and a stronger
yellow-green on open, sky-facing ridge crests; no light direction, blur, projection or painted needles.

  blender -b --factory-startup --python-exit-code 1 -P build_pine_p004.py -- <out_dir> [seed]
  blender -t 1 -b <out_dir>/pine_p004.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/pine_p004.glb
  PINE_PREVIEW=1 ...: geometry only, writes pine_preview.glb (not a delivery). PINE_LOWER=1: lower two tiers only.

Blender Z-up metres, pivot at the trunk centre on the ground, front towards -Y = Godot +Z:
  ENV005_Pine_P004            identity root empty
    ENV005_Pine_P004_Trunk    trunk with root flare                                  pine_bark
    ENV005_Pine_P004_Crown    fused crown (limbs, sprays, tips, top, leader)          pine_foliage
Deterministic: same seed gives the same GLB.
"""
import bpy, bmesh, math, random, sys, os, json
import numpy as np
from mathutils import Vector, noise

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
SEED = int(argv[1]) if len(argv) > 1 else 17
os.makedirs(OUT, exist_ok=True)
rng = random.Random(SEED)
NAME = "ENV005_Pine_P004"
PREVIEW = bool(os.environ.get("PINE_PREVIEW"))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"

HEIGHT = 5.50
TRUNK_R0 = 0.17
TRUNK_TOP = 4.75
H = float(os.environ.get("PINE_GRID", "0.016"))     # field grid step (m)
TRI_CROWN = 84000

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


# ---------------------------------------------------------------- crown: bough hierarchy (limb -> sprays -> tips)
UP = np.array([0, 0, 1], np.float32)
PR = 0.84            # a spray's body ends at this fraction of its axis; tips carry on past it
ARCH = 0.30          # spray edges sit lower than its middle: a convex, ridged top
K_PART = 0.040       # blend between limbs, sprays and neighbouring boughs (rounded joins, soft valleys)
K_CORE = 0.08        # bough to core blend
K_TIP = 0.045        # tip and ridge to their own spray


class Spray:
    """One spray: a convex, leaf-shaped body along a drooping axis (widest a little past half way, narrowing
    towards its end), carrying 2 to 4 unequal tapered tips. Each tip starts as a ridge on the spray's top and runs
    out past the body; tips leave at different points along the spray, with different lengths, radii and
    pitches (some curl up or out, most down), so the edge is not one hem."""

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
        T0 = min(0.12, 0.11 * L + 0.025)
        self.b = np.maximum(0.50 * self.a, T0 * (1 - 0.40 * x)).astype(np.float32)
        rf = float(np.clip(W * 0.30, 0.042 if small else 0.055, 0.11))
        us = sorted(sr.uniform(-0.75, 0.75) for _ in range(n_tip)) if n_tip > 1 else [sr.uniform(-0.15, 0.15)]
        for k in range(1, len(us)):                                           # keep tips apart
            us[k] = max(us[k], us[k - 1] + 0.42)
        sh = (us[0] + us[-1]) / 2
        us = [float(np.clip(u - sh, -0.85, 0.85)) for u in us]
        self.cones = []
        self.tips = []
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
            Lf = float(np.clip(L * sr.uniform(0.16, 0.40) * (1 - 0.25 * c), 0.08, 0.40))
            if sr.random() < 0.25:                                            # curls up and out
                p1 = pitch + math.radians(sr.uniform(-20, -6))
                p2 = p1 + math.radians(sr.uniform(-14, -4))
            else:                                                             # droops, by unequal amounts
                p1 = pitch + math.radians(sr.uniform(-4, 14))
                p2 = p1 + math.radians(sr.uniform(4, 26))
            P2 = P1 + (dirh * math.cos(p1) - UP * math.sin(p1)) * (0.55 * Lf)
            P3 = P2 + (dirh * math.cos(p2) - UP * math.sin(p2)) * (0.45 * Lf)
            rs = (0.60 * r, r, r * sr.uniform(0.78, 0.90), r * sr.uniform(0.46, 0.60))   # tapered, softly rounded end
            for A, B, ra, rb in ((P0, P1, rs[0], rs[1]), (P1, P2, rs[1], rs[2]), (P2, P3, rs[2], rs[3])):
                self.cones.append((A.astype(np.float32), B.astype(np.float32), ra, rb, j))
            self.tips.append(round(Lf, 3))
        allp = np.concatenate([self.pts, np.array([c[0] for c in self.cones] + [c[1] for c in self.cones])])
        pad = float(max(self.a.max(), self.b.max(), rf * 1.2)) + 0.08
        self.lo, self.hi = allp.min(0) - pad, allp.max(0) + pad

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
        n = self.nrm[seg] * w0 + self.nrm[seg + 1] * w1
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        a = self.a[seg] * w0[:, 0] + self.a[seg + 1] * w1[:, 0]
        b = self.b[seg] * w0[:, 0] + self.b[seg + 1] * w1[:, 0]
        v = p - foot
        vt = (v * t).sum(1)
        vs = v @ self.side
        vn = (v * n).sum(1) + ARCH * a * np.clip(vs / a, -1.3, 1.3) ** 2
        rt = b
        q0 = np.stack([vt / rt, vs / a, vn / b], 1)
        q1 = np.stack([vt / rt ** 2, vs / a ** 2, vn / b ** 2], 1)
        k0 = np.linalg.norm(q0, axis=1)
        k1 = np.linalg.norm(q1, axis=1)
        d = k0 * (k0 - 1) / np.maximum(k1, 1e-6)
        tip = {}
        for A_, B_, ra, rb, j in self.cones:
            dc = round_cone(p, A_, B_, ra, rb)
            tip[j] = dc if j not in tip else np.minimum(tip[j], dc)
        for j in sorted(tip):
            d = smin(d, tip[j], K_TIP)
        return d


class Limb:
    """Short rounded limb from the trunk core to the point where a bough splits into its sprays."""

    def __init__(self, a, b, ra, rb):
        self.a, self.b, self.ra, self.rb = np.asarray(a, np.float32), np.asarray(b, np.float32), ra, rb
        pad = max(ra, rb) + 0.08
        self.lo, self.hi = np.minimum(self.a, self.b) - pad, np.maximum(self.a, self.b) + pad

    def sdf(self, p):
        return round_cone(p, self.a, self.b, self.ra, self.rb)


def bough(base, az, L, n_spray, arc, droop, seed, small=False):
    """A limb that splits into n_spray unequal, overlapping sprays fanned over the angle 'arc' (radians)."""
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
        wk = 2 * math.pi * 0.66 * L * (arc / (2 * math.pi) + 0.06) / max(1, n_spray) * sr.uniform(1.05, 1.40)
        wk = float(np.clip(wk, 0.12, 0.62 * lk + 0.08))
        dk = droop * sr.uniform(0.80, 1.22)
        rk = sr.uniform(0.06, 0.18)
        sb = split + UP * sr.uniform(-0.03, 0.05)
        nt = int(np.clip(round(wk / 0.15 + sr.uniform(-0.6, 0.6)), 2, 4)) if not small else 2
        sp = Spray(sb, az + da, lk, wk, dk, rk, seed * 7 + k, nt, small=small)
        parts.append(sp)
        info.append(len(sp.tips))
    return parts, info


TIER_H = (1.94, 2.54, 3.08, 3.56, 4.00, 4.40)
R_BASE, R_TOP = 1.66, 0.44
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
        hh = h + rng.uniform(-0.17, 0.17) * (1.0 if i < 4 else 0.6)        # staggered: a tier is not one skirt
        L = R / 1.00 * rng.uniform(0.86, 1.02)
        arc = 2 * math.pi * gaps[j] / gaps.sum() * rng.uniform(0.85, 1.10)
        ns = 3 if (L > 0.9 and rng.random() < 0.6) else 2
        droop = rng.uniform(0.36, 0.56) * (0.85 + 0.15 * (1 - f))
        tr = trunk_r(hh)
        base = trunk_axis(hh) + np.array([math.cos(az), math.sin(az), 0], np.float32) * (tr * 0.5)
        ps, info = bough(base, az, L, ns, arc, droop, sid)
        PARTS += ps
        NB += 1
        NS += len(info)
        NT += sum(info)
        sid += 1
if not LOWER_ONLY:
    # top: a short asymmetric tuft of small boughs round a narrow, leaning leader
    for zr, Lr, nr in ((4.76, 0.40, 4), (5.00, 0.24, 3)):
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
CORE = [(trunk_axis(1.62), trunk_axis(4.70), trunk_r(1.62) + 0.035, trunk_r(4.70) + 0.035),
        (trunk_axis(4.70), LEAD_MID, trunk_r(4.70) + 0.040, 0.050),
        (LEAD_MID, LEAD_TIP, 0.050, 0.020)]
if LOWER_ONLY:
    CORE[0] = (trunk_axis(1.62), trunk_axis(3.10), trunk_r(1.62) + 0.035, trunk_r(3.10) + 0.035)

WARP = 0.012


def field(p):
    """Crown signed distance at points p (N, 3), Blender metres."""
    if WARP:
        p = p + WARP * np.stack([fbm(p, 3.2, 70 + 3 * k, 2) for k in range(3)], 1)
    F = round_cone(p, *CORE[0])
    if not LOWER_ONLY:
        F = np.minimum(np.minimum(F, round_cone(p, *CORE[1])), round_cone(p, *CORE[2]))
    for bo in BOUGHS:
        m = np.all((p >= bo.lo) & (p <= bo.hi), axis=1)
        if not m.any():
            continue
        db = bo.sdf(p[m])
        F[m] = smin(F[m], db, K_PART)
    return F


def grad(fn, p, e=0.004):
    g = np.zeros_like(p)
    for k in range(3):
        dp = np.zeros(3, np.float32)
        dp[k] = e
        g[:, k] = (fn(p + dp) - fn(p - dp)) / (2 * e)
    return g


# ---------------------------------------------------------------- surface nets (numpy; as R001)
allb = np.array([[bo.lo, bo.hi] for bo in BOUGHS])
X0 = np.floor(np.minimum(allb[:, 0].min(0), [-0.3, -0.3, 1.0]) / H) * H
X1 = np.ceil(np.maximum(allb[:, 1].max(0), [0.3, 0.3, HEIGHT + 0.06]) / H) * H
X0, X1 = X0.astype(np.float32), X1.astype(np.float32)
NG = np.round((X1 - X0) / H).astype(int) + 1
print("GRID", NG.tolist(), int(np.prod(NG)))
axes = [X0[a] + H * np.arange(NG[a], dtype=np.float32) for a in range(3)]


def field_on_grid():
    F = np.empty(tuple(NG), np.float32)
    gy, gz = np.meshgrid(axes[1], axes[2], indexing="ij")
    for ix in range(NG[0]):
        pts = np.stack([np.full(gy.size, axes[0][ix], np.float32), gy.ravel(), gz.ravel()], 1)
        F[ix] = field(pts).reshape(gy.shape)
    return F


def surface_nets(F, fn):
    nx, ny, nz = F.shape
    ins = F < 0
    S = np.zeros((nx - 1, ny - 1, nz - 1, 3), np.float64)
    C = np.zeros((nx - 1, ny - 1, nz - 1), np.int32)
    quads = []
    for a in range(3):
        sl0 = [slice(None)] * 3
        sl1 = [slice(None)] * 3
        sl0[a], sl1[a] = slice(0, -1), slice(1, None)
        f0, f1 = F[tuple(sl0)], F[tuple(sl1)]
        ch = ins[tuple(sl0)] != ins[tuple(sl1)]
        idx = np.argwhere(ch)
        t = f0[ch] / (f0[ch] - f1[ch])
        pt = idx.astype(np.float64)
        pt[:, a] += t
        others = [b for b in range(3) if b != a]
        for d1 in (-1, 0):
            for d2 in (-1, 0):
                ci = idx.copy()
                ci[:, others[0]] += d1
                ci[:, others[1]] += d2
                ok = np.all((ci >= 0) & (ci < np.array(C.shape)), axis=1)
                np.add.at(S, tuple(ci[ok].T), pt[ok])
                np.add.at(C, tuple(ci[ok].T), 1)
        b0, b1 = others
        ok = (idx[:, b0] >= 1) & (idx[:, b0] < (nx, ny, nz)[b0] - 1) & (idx[:, b1] >= 1) & (idx[:, b1] < (nx, ny, nz)[b1] - 1)
        e = idx[ok]
        corners = []
        for d1, d2 in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
            ci = e.copy()
            ci[:, b0] += d1
            ci[:, b1] += d2
            corners.append(ci)
        quads.append(np.stack(corners, 1))
    quads = np.concatenate(quads)
    vid = -np.ones(C.shape, np.int64)
    has = C > 0
    vid[has] = np.arange(has.sum())
    verts = ((S[has] / C[has][:, None]) * H + X0).astype(np.float32)
    faces = vid[quads[..., 0], quads[..., 1], quads[..., 2]]
    del S, C, vid
    for _ in range(2):                          # project onto the zero set (bounded step)
        f = fn(verts)
        g = grad(fn, verts)
        step = (f / np.maximum((g * g).sum(1), 1e-4))[:, None] * g
        nrm = np.linalg.norm(step, axis=1, keepdims=True)
        verts = verts - step * np.minimum(1, 0.7 * H / np.maximum(nrm, 1e-9))
    v = verts[faces]
    fnrm = np.cross(v[:, 2] - v[:, 0], v[:, 3] - v[:, 1])
    out = (fnrm * grad(fn, v.mean(1))).sum(1) < 0
    faces[out] = faces[out][:, ::-1]
    return verts, faces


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
    min_faces = max(min_faces, int(0.02 * cnt.max()))           # loose bits: a tip the warp pinched off
    big = set(u[cnt >= min_faces].tolist())
    keep = np.array([r in big for r in roots])
    print("PIECES", len(u), "kept", len(big), "sizes", sorted(cnt.tolist())[-4:])
    DROPPED.extend(sorted(cnt[cnt < min_faces].tolist()))
    return F[keep]


Fg = field_on_grid()
cv, cf = surface_nets(Fg, field)
del Fg
print("NETS", len(cv), len(cf))
cf = keep_large(cf, len(cv), 200)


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
me.from_pydata([tuple(map(float, v)) for v in cv[used]], [], [tuple(map(int, f)) for f in remap[cf]])
me.materials.append(MAT["foliage"])
ob_c = bpy.data.objects.new(f"{NAME}_Crown", me)
scene.collection.objects.link(ob_c)
ob_c.parent = root
bpy.context.view_layer.objects.active = ob_c
bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
bmesh.ops.triangulate(bm, faces=bm.faces)
bm.to_mesh(me)
bm.free()
n0 = len(me.polygons)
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
img_n = new_img("pine_p004_normal", NPAINT, float_buf=False)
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
img_p = bpy.data.images.new("pine_p004_albedo", PAINT, PAINT, alpha=False)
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
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "pine_p004.glb"), export_format="GLB", use_selection=True,
                          export_apply=True, export_yup=True, export_cameras=False, export_lights=False,
                          export_animations=False, export_extras=False, export_materials="EXPORT",
                          export_texcoords=True, export_normals=True, export_tangents=True, export_colors=False,
                          export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "pine_p004.blend"), compress=True)

tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
info = {"version": "P004", "seed": SEED,
        "parts": {o.name: {"tris": tri(o), "materials": [m.name for m in o.data.materials]} for o in objs},
        "total_tris": sum(tri(o) for o in objs),
        "bounds_blender": {"min": [round(c, 4) for c in mn], "max": [round(c, 4) for c in mx],
                           "size": [round(c, 4) for c in (mx - mn)]},
        "review_bounds_m": {"height": 5.5, "canopy_width": [3.0, 3.3]},
        "tiers": TIERS, "boughs": NB, "sprays": NS, "tips": NT,
        "blend_m": {"between_parts": K_PART, "tip_to_spray": K_TIP},
        "field_grid_step_m": H, "dropped_loose_pieces_faces": DROPPED, "paint_atlas_px": PAINT, "paint_coverage": COVERAGE,
        "paint_atlas_cross_part_overlap_px_1024": UV_OVERLAP}
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, "pine_p004_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
