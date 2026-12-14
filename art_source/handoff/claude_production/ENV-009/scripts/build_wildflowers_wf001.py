"""ENV-009 meadow wildflowers WF001 builder (Fable). Answers Codex 40f4c12: one small modular wildflower set after the
approved painting's loose white and blush drifts (x 470 to 660, y 135 to 305 and x 460 to 600, y 820 to 990), the tiny
gold clusters below the rear oak and the cornflower blue at x 1690 to 1810, y 570 to 665. One Blender file, one GLB,
four independently placeable mesh children under the identity root WF001, each at the origin with a grounded centre
pivot. Then stop for native review.

  blender -b --factory-startup --python-exit-code 1 -P build_wildflowers_wf001.py -- <out_dir> [seed]
  blender -t 1 -b <out_dir>/wildflowers_wf001.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/wildflowers_wf001.glb
  WF_PREVIEW=1 ...: geometry only, writes wf_preview.glb and flat-colour preview frames (not a delivery).
The bakes run on 4 threads; the delivery GLB is the single-threaded re-export (export_glb.py).

Pieces (Blender x width, y depth with the front towards -Y = Godot +Z, z height):
  WF001_Cream  an open drift along a diagonal, three tufts, six cream heads (three on one branched stem), four buds
  WF001_Blush  two loose groups, five blush heads on separate leaning stems, three buds
  WF001_Gold   a low spreading mat of four small tufts, eight small gold cups in forked twos and threes, five buds
  WF001_Blue   a compact upright clump leaning one way, five cornflower-blue heads, four buds, narrow leaves on the stems

Method. Every part is a closed shell, and parts join only where one grows out of another:
  - Head: one shell. Upper skin = a cupped, scalloped corolla (N rounded petals, each sampled at its notch, shoulders
    and tip, petal lengths a little uneven, the rim a little higher or lower at the tips) with a raised centre dome;
    lower skin = the back of the petals and a rounded calyx under the centre where the stem enters. Every lower point
    is straight under an upper point (the matched-skin rule from ENV-007 BR006), so the shell cannot cross itself.
  - Stem: a square tube along a cubic curve, leaning from the ground and turning at the top into the head's axis, so
    the flower nods; its top end sits inside the head's calyx. Forked stems: a pedicel starts inside its parent stem.
  - Bud: a five-sided closed spindle on its own pedicel (from a stem or from the ground).
  - Leaf: a closed lens shell (as US001): basal leaves round each tuft, stem leaves on some stems.
Every part is kept only if it crosses nothing except its own parent (a head its stem, a pedicel its stem, a bud its
pedicel, a stem leaf its stem; leaves and stems of one tuft may meet within 2 cm of the ground, where they grow out
of the same crown), stays in the piece's box, and (heads) keeps clear of the other heads. Nothing but stem feet
touches the ground; leaves stay 2 mm or more above it. No ground pad.

Paint: one shared opaque material, one embedded albedo, smooth normals, no normal map. Baked from soft local depth
only (ambient occlusion at 3 cm and 25 cm, object-space normal and per-vertex records of the part, the place on the
part and the skin), no light direction, so no cast shadow is painted. Heads: a warm centre, the petal colour deeper
at the base and lighter at the rounded ends; backs paler, green at the calyx. Stems and leaves soft greens close to
US001's. For the bake the pieces are moved apart; they are put back at the origin before export.
"""
import bpy, math, sys, os, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/wf001"
SEED = int(argv[1]) if len(argv) > 1 else 7
PREVIEW = bool(os.environ.get("WF_PREVIEW"))
os.makedirs(OUT, exist_ok=True)
NAME, BASE = "WF001", "wildflowers_wf001"
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"

# ---------------------------------------------------------------- noise (numpy, seeded lattice; as ENV-007 and US001)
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


def frame_from(d, n):
    x = unit(d)
    z = np.asarray(n, np.float64) - np.dot(n, x) * x
    if np.linalg.norm(z) < 1e-6:
        z = np.cross(x, [0.0, 1.0, 0.0]) if abs(x[1]) < 0.9 else np.cross(x, [1.0, 0.0, 0.0])
    z = unit(z)
    return x, np.cross(z, x), z


def perp_frame(n):
    n = unit(n)
    a = np.array([1.0, 0.0, 0.0]) if abs(n[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    x = unit(np.cross(a, n))
    return x, np.cross(n, x), n


def rot_about(v, axis, ang):
    axis = unit(axis)
    return v * math.cos(ang) + np.cross(axis, v) * math.sin(ang) + axis * np.dot(axis, v) * (1 - math.cos(ang))


def signed_volume(V, F):
    V = np.asarray(V)
    return sum(np.dot(V[a], np.cross(V[b], V[c])) for a, b, c in F) / 6.0


def orient(V, F):
    return F if signed_volume(V, F) > 0 else [(a, c, b) for a, b, c in F]


UP = np.array([0.0, 0.0, 1.0])
KIND = {"stem": 0, "leaf": 1, "head": 2, "bud": 3}


# ---------------------------------------------------------------- part meshes (local frames)
def corolla(R0, N, k, notch, cupd, curl, dome, bulge, th2, simple, rng, squash=1.0):
    """Head in its local frame, z = the head's axis (the way it faces). Upper skin: centre dome, a circular ring at
    0.2 R0, (full heads) a scalloped ring at half the rim radius, the scalloped rim. Lower skin: (full heads) a ring
    straight under the half-radius ring, th2 x R0 lower; the calyx point bulge x R0 under the centre. The rim is shared
    by both skins. Returns V, F, t (radial fraction, 0 centre to 1 rim), s (0 upper skin, 1 lower skin) and w (1 on a petal's
    middle line, 0 at the notch between two petals; for the paint)."""
    A = N * k
    Lp = rng.uniform(0.86, 1.08, N)
    phase = rng.uniform(0, 2 * math.pi)
    us = np.linspace(-1, 1, k + 1)[:-1]
    th, R, tipw = [], [], []
    for j in range(N):
        for u in us:
            th.append(phase + (j + (u + 1) / 2) * 2 * math.pi / N)
            if u == -1:
                R.append(R0 * notch * 0.5 * (Lp[j] + Lp[j - 1]))
                tipw.append(-1.0)
            else:
                R.append(R0 * Lp[j] * (notch + (1 - notch) * math.sqrt(max(0.0, 1 - u * u))))
                tipw.append((1 - u * u) ** 2)
    th, R, tipw = np.array(th), np.array(R), np.array(tipw)
    cs = np.stack([np.cos(th), np.sin(th) * squash], 1)

    def zc(r):
        return cupd * R0 * (r / R0) ** 1.8

    V, T, S, Wt = [], [], [], []

    def add(p, t, s, w=1.0):
        V.append(p)
        T.append(t)
        S.append(s)
        Wt.append(w)
        return len(V) - 1
    pw = np.maximum(tipw, 0.0)
    c_up = add((0.0, 0.0, dome * R0), 0.0, 0.0)
    r1 = 0.2 * R0
    ring1 = [add((r1 * cs[i, 0], r1 * cs[i, 1], zc(r1) + 0.02 * R0), 0.2, 0.0) for i in range(A)]
    rim_z = zc(R) + np.where(tipw >= 0, curl * R0 * pw, -0.03 * R0)
    rim = [add((R[i] * cs[i, 0], R[i] * cs[i, 1], rim_z[i]), 1.0, 0.0, pw[i]) for i in range(A)]
    F = []
    for i in range(A):
        i1 = (i + 1) % A
        F.append((c_up, ring1[i], ring1[i1]))
    if simple:
        for i in range(A):
            i1 = (i + 1) % A
            F += [(ring1[i], rim[i], rim[i1]), (ring1[i], rim[i1], ring1[i1])]
        c_lo = add((0.0, 0.0, -bulge * R0), 0.0, 1.0)
        for i in range(A):
            F.append((c_lo, rim[(i + 1) % A], rim[i]))
    else:
        r2 = 0.5 * R
        ring2 = [add((r2[i] * cs[i, 0], r2[i] * cs[i, 1], zc(r2[i])), 0.5, 0.0, 0.4 + 0.6 * pw[i]) for i in range(A)]
        low2 = [add((r2[i] * cs[i, 0], r2[i] * cs[i, 1], zc(r2[i]) - th2 * R0), 0.5, 1.0) for i in range(A)]
        c_lo = add((0.0, 0.0, -bulge * R0), 0.0, 1.0)
        for i in range(A):
            i1 = (i + 1) % A
            F += [(ring1[i], ring2[i], ring2[i1]), (ring1[i], ring2[i1], ring1[i1])]
            F += [(ring2[i], rim[i], rim[i1]), (ring2[i], rim[i1], ring2[i1])]
            F += [(low2[i], low2[i1], rim[i1]), (low2[i], rim[i1], rim[i])]
            F.append((c_lo, low2[i1], low2[i]))
    V = np.array(V, np.float64)
    return V, orient(V, F), np.array(T), np.array(S), np.array(Wt)


def bud_mesh(L, W, sides=5):
    """A closed five-sided spindle along local z from 0 (inside its pedicel) to L."""
    V, T = [(0.0, 0.0, 0.0)], [0.0]
    rings = []
    for f, rw in ((0.22, 0.78), (0.55, 1.0), (0.85, 0.62)):
        ring = []
        for i in range(sides):
            a = 2 * math.pi * (i + 0.5 * (len(rings) % 2)) / sides
            ring.append(len(V))
            V.append((0.5 * W * rw * math.cos(a), 0.5 * W * rw * math.sin(a), f * L))
            T.append(f)
        rings.append(ring)
    V.append((0.0, 0.0, L))
    T.append(1.0)
    tip = len(V) - 1
    F = []
    for i in range(sides):
        F.append((0, rings[0][(i + 1) % sides], rings[0][i]))
    for a, b in zip(rings[:-1], rings[1:]):
        for i in range(sides):
            i1 = (i + 1) % sides
            F += [(a[i], a[i1], b[i1]), (a[i], b[i1], b[i])]
    for i in range(sides):
        F.append((rings[-1][i], rings[-1][(i + 1) % sides], tip))
    V = np.array(V)
    return V, orient(V, F), np.array(T)


def outline(t, shape):
    if shape == "round":
        return math.sin(math.pi * t ** 0.9) ** 0.5
    if shape == "lance":
        return math.sin(math.pi * t ** 0.8) ** 0.9
    return math.sin(math.pi * t ** 0.85) ** 0.8


def leaf_mesh(L, W, cup, th, bend, twist, rings, shape="ovate"):
    """US001's lens leaf: x along the blade, y across, z the upper side; matched skins, shared rims."""
    ts = np.linspace(0.07, 0.92, rings)
    V, T, rr = [], [], []
    for t in ts:
        hw = max(0.5 * W * outline(t, shape), 0.0012)
        h = 0.5 * th * (0.55 + 0.45 * math.sin(math.pi * min(1.0, 0.1 + t)))
        c = cup * hw
        zc = bend * L * t * t
        tw = twist * t
        ring = []
        for y, z in ((-hw, c), (0.0, h), (hw, c), (0.0, -h)):
            y2, z2 = y * math.cos(tw) - z * math.sin(tw), y * math.sin(tw) + z * math.cos(tw)
            ring.append(len(V))
            V.append((L * t, y2, z2 + zc))
            T.append(t)
        rr.append(ring)
    F = []
    for a, b in zip(rr[:-1], rr[1:]):
        for k in range(4):
            k1 = (k + 1) % 4
            F += [(a[k], a[k1], b[k1]), (a[k], b[k1], b[k])]
    tip = len(V)
    V.append((L, 0.0, bend * L))
    T.append(1.0)
    for k in range(4):
        F.append((rr[-1][k], rr[-1][(k + 1) % 4], tip))
    base = len(V)
    V.append((-0.004, 0.0, 0.0))
    T.append(0.0)
    for k in range(4):
        F.append((rr[0][(k + 1) % 4], rr[0][k], base))
    V = np.array(V)
    return V, orient(V, F), np.array(T)


def place(V, base, d, n, roll):
    x, y, z = frame_from(d, n)
    y, z = rot_about(y, x, roll), rot_about(z, x, roll)
    return base + V[:, :1] * x + V[:, 1:2] * y + V[:, 2:3] * z


def bezier(P0, P1, P2, P3, n):
    s = np.linspace(0, 1, n)[:, None]
    return (1 - s) ** 3 * P0 + 3 * (1 - s) ** 2 * s * P1 + 3 * (1 - s) * s * s * P2 + s ** 3 * P3


def tube(C, r0, r1, ground=False):
    """A square tube along the points C (n, 3), radius r0 at the start to r1 at the end, frames carried along the
    curve without twist. ground=True: the first ring lies flat on z = 0 (the stem's foot). Closed by two caps."""
    n = len(C)
    tg = np.gradient(C, axis=0)
    tg = tg / np.linalg.norm(tg, axis=1)[:, None]
    x, y, _ = perp_frame(tg[0])
    V, T = [], []
    seglen = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    tt = seglen / seglen[-1]
    prev = tg[0]
    for i in range(n):
        if i > 0:
            ax = np.cross(prev, tg[i])
            sa = np.linalg.norm(ax)
            if sa > 1e-9:
                ang = math.atan2(sa, np.dot(prev, tg[i]))
                x, y = rot_about(x, ax, ang), rot_about(y, ax, ang)
            prev = tg[i]
        r = r0 + (r1 - r0) * tt[i]
        for a in (0.25, 0.75, 1.25, 1.75):
            V.append(C[i] + r * (math.cos(a * math.pi) * x + math.sin(a * math.pi) * y))
            T.append(tt[i])
    if ground:
        for k in range(4):
            V[k] = np.array([V[k][0], V[k][1], 0.0])
    F = []
    for i in range(n - 1):
        a, b = 4 * i, 4 * (i + 1)
        for k in range(4):
            k1 = (k + 1) % 4
            F += [(a + k, a + k1, b + k1), (a + k, b + k1, b + k)]
    F += [(0, 2, 1), (0, 3, 2)]
    e = 4 * (n - 1)
    F += [(e, e + 1, e + 2), (e, e + 2, e + 3)]
    V = np.array(V)
    return V, orient(V, F), np.array(T)


# ---------------------------------------------------------------- a piece: parts with placement tests
class Piece:
    def __init__(self, name, species, box, seed):
        self.name, self.species, self.box = name, species, np.array(box)   # box: xmin, xmax, ymin, ymax, zmax
        self.rng = np.random.RandomState(SEED * 101 + seed)
        self.els = []
        self.heads = []
        self.log = {"units_tried": 0, "units_kept": 0, "refused_box": 0, "refused_ground": 0, "refused_cross": 0,
                    "refused_clear": 0, "crown_crossings_kept": 0}

    def el(self, V, F, kind, t, s=None, parents=(), tuft=-1, rnd=None):
        bvh = BVHTree.FromPolygons(V.tolist(), [list(f) for f in F])
        return {"V": V, "F": F, "kind": kind, "t": t, "s": np.zeros(len(V)) if s is None else s,
                "parents": set(parents), "tuft": tuft, "rnd": self.rng.uniform() if rnd is None else rnd,
                "bvh": bvh, "lo": V.min(0) - 0.002, "hi": V.max(0) + 0.002}

    def _cross(self, a, b):
        if (a["lo"] > b["hi"]).any() or (b["lo"] > a["hi"]).any():
            return []
        return a["bvh"].overlap(b["bvh"])

    def crown_ok(self, a, b, pairs):
        """A leaf and a stem, or two stems, of one tuft may meet in its crown, within 2 cm of the ground."""
        if a["tuft"] < 0 or a["tuft"] != b["tuft"] or {a["kind"], b["kind"]} not in ({"leaf", "stem"}, {"stem"}):
            return False
        for i, j in pairs:
            if a["V"][list(a["F"][i]), 2].max() > 0.02 or b["V"][list(b["F"][j]), 2].max() > 0.02:
                return False
        return True

    def add_unit(self, cands, head=None):
        """cands: new parts in order; a part's parents are ids of placed parts or ('u', index) of earlier new parts."""
        self.log["units_tried"] += 1
        bx = self.box
        for e in cands:
            V = e["V"]
            if V[:, 0].min() < bx[0] or V[:, 0].max() > bx[1] or V[:, 1].min() < bx[2] or V[:, 1].max() > bx[3] \
                    or V[:, 2].max() > bx[4]:
                self.log["refused_box"] += 1
                return False
            if e["kind"] != "stem" and V[:, 2].min() < 0.002:
                self.log["refused_ground"] += 1
                return False
            if V[:, 2].min() < -1e-9:
                self.log["refused_ground"] += 1
                return False
        if head is not None:
            c, r = head
            for c2, r2 in self.heads:
                if np.linalg.norm(c - c2) < 0.92 * (r + r2) + 0.004:
                    self.log["refused_clear"] += 1
                    return False
        crown = 0
        base = len(self.els)
        for i, e in enumerate(cands):
            for o in self.els:
                pairs = self._cross(e, o)
                if not pairs or o["id"] in e["parents"]:
                    continue
                if self.crown_ok(e, o, pairs):
                    crown += len(pairs)
                    continue
                self.log["refused_cross"] += 1
                return False
            for j in range(i):
                o = cands[j]
                pairs = self._cross(e, o)
                if not pairs or ("u", j) in e["parents"] or ("u", i) in o["parents"]:
                    continue
                if self.crown_ok(e, o, pairs):
                    crown += len(pairs)
                    continue
                self.log["refused_cross"] += 1
                return False
        for i, e in enumerate(cands):
            e["id"] = base + i
            e["parents"] = {base + p[1] if isinstance(p, tuple) else p for p in e["parents"]}
            self.els.append(e)
        if head is not None:
            self.heads.append(head)
        self.log["units_kept"] += 1
        self.log["crown_crossings_kept"] += crown
        return True

    def tris(self):
        return sum(len(e["F"]) for e in self.els)

    def count(self, kind):
        return sum(1 for e in self.els if e["kind"] == kind)

    def arrays(self):
        V, F, T, K, R, S, W = [], [], [], [], [], [], []
        n = 0
        for e in self.els:
            V.append(e["V"])
            W.append(e.get("w", np.ones(len(e["V"]))))
            F += [tuple(i + n for i in f) for f in e["F"]]
            T.append(e["t"])
            S.append(e["s"])
            K.append(np.full(len(e["V"]), KIND[e["kind"]]))
            R.append(np.full(len(e["V"]), e["rnd"]))
            n += len(e["V"])
        return (np.concatenate(V), F, np.concatenate(T), np.concatenate(K), np.concatenate(R), np.concatenate(S),
                np.concatenate(W))


# ---------------------------------------------------------------- species
SPEC = {
    "Cream": dict(N=6, k=4, notch=0.72, cupd=0.38, curl=-0.04, dome=0.14, bulge=0.30, th2=0.09, simple=False,
                  R=(0.028, 0.032), stem_r=(0.0021, 0.0015), bud=(0.016, 0.020), leaf=(0.065, 0.095),
                  leaf_wl=(0.38, 0.5), leaf_shape="ovate"),
    "Blush": dict(N=5, k=4, notch=0.70, cupd=0.32, curl=-0.06, dome=0.12, bulge=0.30, th2=0.09, simple=False,
                  R=(0.023, 0.028), stem_r=(0.0019, 0.0014), bud=(0.014, 0.018), leaf=(0.06, 0.085),
                  leaf_wl=(0.42, 0.55), leaf_shape="ovate"),
    "Gold": dict(N=5, k=4, notch=0.80, cupd=0.48, curl=0.03, dome=0.13, bulge=0.34, th2=0.0, simple=True,
                 R=(0.020, 0.024), stem_r=(0.0017, 0.0013), bud=(0.011, 0.014), leaf=(0.045, 0.065),
                 leaf_wl=(0.58, 0.72), leaf_shape="round"),
    "Blue": dict(N=7, k=4, notch=0.64, cupd=0.30, curl=-0.02, dome=0.10, bulge=0.30, th2=0.09, simple=False,
                 R=(0.027, 0.032), stem_r=(0.0020, 0.0015), bud=(0.015, 0.019), leaf=(0.08, 0.11),
                 leaf_wl=(0.17, 0.24), leaf_shape="lance"),
}
FRONT = np.array([0.0, -1.0, 0.0])


def head_axis(rng, outward, tilt, back=False):
    if back:
        a = rng.uniform(0, 2 * math.pi)
        h = np.array([math.cos(a), math.sin(a), 0.0])
    else:
        h = unit(0.6 * FRONT + 0.4 * outward + rng.uniform(-0.25, 0.25, 3) * [1, 1, 0])
        h[2] = 0.0
        h = unit(h)
    t = math.radians(tilt)
    return unit(math.cos(t) * UP + math.sin(t) * h)


def stem_curve(B, Tp, n_top, lean, segs, rng):
    h = np.linalg.norm(Tp - B)
    P1 = B + UP * 0.42 * h + lean * 0.08 * h
    P2 = Tp - n_top * 0.32 * h
    return bezier(B, P1, P2, Tp, segs + 1)


def head_unit(P, sp, tuft_c, tuft_i, target, outward, tilt, lean, parent=None, fork_u=None, back=False):
    """One head and its stem (from the ground at the tuft, or a pedicel from fork_u along the parent stem)."""
    rng = P.rng
    R0 = rng.uniform(*sp["R"])
    n = head_axis(rng, outward, tilt, back)
    V, F, T, S, Wt = corolla(R0, sp["N"], sp["k"], sp["notch"], sp["cupd"], sp["curl"], sp["dome"], sp["bulge"],
                             sp["th2"], sp["simple"], rng, squash=rng.uniform(0.9, 1.0))
    x, y, _ = perp_frame(n)
    a = rng.uniform(0, 2 * math.pi)
    x, y = math.cos(a) * x + math.sin(a) * y, -math.sin(a) * x + math.cos(a) * y
    Vw = target + V[:, :1] * x + V[:, 1:2] * y + V[:, 2:3] * n
    head = P.el(Vw, F, "head", T, S, parents=[("u", 0)], tuft=tuft_i)
    head["w"] = Wt
    Tp = target - n * sp["bulge"] * R0 * 0.45
    if parent is None:
        B = np.array([tuft_c[0] + rng.uniform(-0.008, 0.008), tuft_c[1] + rng.uniform(-0.008, 0.008), 0.0])
        C = stem_curve(B, Tp, n, lean, 6, rng)
        Vs, Fs, Ts = tube(C, sp["stem_r"][0], sp["stem_r"][1], ground=True)
        stem = P.el(Vs, Fs, "stem", Ts, parents=[], tuft=tuft_i)
    else:
        pc = parent["curve"]
        k = int(fork_u * (len(pc) - 1))
        B = pc[k]
        d0 = unit(pc[min(k + 1, len(pc) - 1)] - pc[max(k - 1, 0)])
        h = np.linalg.norm(Tp - B)
        C = bezier(B, B + unit(0.5 * d0 + 0.5 * unit(Tp - B)) * 0.4 * h, Tp - n * 0.3 * h, Tp, 5)
        Vs, Fs, Ts = tube(C, sp["stem_r"][1] * 0.95, sp["stem_r"][1] * 0.85)
        stem = P.el(Vs, Fs, "stem", Ts, parents=[parent["id"]], tuft=tuft_i)
    stem["curve"] = C
    head["axis"], head["centre"], head["R0"] = n, target, R0
    ok = P.add_unit([stem, head], head=(target, R0 * 1.02))
    return (stem, head) if ok else None


def bud_unit(P, sp, tuft_c, tuft_i, parent=None, fork_u=None, outward=None):
    rng = P.rng
    L = rng.uniform(*sp["bud"])
    W = L * rng.uniform(0.5, 0.6)
    if parent is None:
        B = np.array([tuft_c[0] + rng.uniform(-0.01, 0.01), tuft_c[1] + rng.uniform(-0.01, 0.01), 0.0])
        top = B + np.array([outward[0] * rng.uniform(0.012, 0.035), outward[1] * rng.uniform(0.012, 0.035),
                            rng.uniform(0.4, 0.7) * P.box[4]])
        d1 = unit(unit(top - B) + UP * 0.6 + rng.uniform(-0.3, 0.3, 3))
        h = np.linalg.norm(top - B)
        C = bezier(B, B + UP * 0.4 * h, top - d1 * 0.3 * h, top, 5)
        Vs, Fs, Ts = tube(C, sp["stem_r"][0] * 0.85, sp["stem_r"][1] * 0.85, ground=True)
        ped = P.el(Vs, Fs, "stem", Ts, parents=[], tuft=tuft_i)
    else:
        pc = parent["curve"]
        k = int(fork_u * (len(pc) - 1))
        B = pc[k]
        d0 = unit(pc[min(k + 1, len(pc) - 1)] - pc[max(k - 1, 0)])
        side = unit(np.cross(d0, UP) if abs(d0[2]) < 0.98 else np.array([1.0, 0.0, 0.0]))
        side = rot_about(side, d0, rng.uniform(0, 2 * math.pi))
        top = B + d0 * rng.uniform(0.015, 0.03) + side * rng.uniform(0.01, 0.022) + UP * 0.012
        d1 = unit(0.5 * unit(top - B) + 0.5 * UP)
        h = np.linalg.norm(top - B)
        C = bezier(B, B + unit(0.6 * d0 + 0.4 * side) * 0.4 * h, top - d1 * 0.3 * h, top, 4)
        Vs, Fs, Ts = tube(C, sp["stem_r"][1] * 0.85, sp["stem_r"][1] * 0.75)
        ped = P.el(Vs, Fs, "stem", Ts, parents=[parent["id"]], tuft=tuft_i)
    d1 = unit(C[-1] - C[-2])
    Vb, Fb, Tb = bud_mesh(L, W)
    x, y, _ = perp_frame(d1)
    base = C[-1] - d1 * 0.002
    Vbw = base + Vb[:, :1] * x + Vb[:, 1:2] * y + Vb[:, 2:3] * d1
    bud = P.el(Vbw, Fb, "bud", Tb, parents=[("u", 0)], tuft=tuft_i)
    return P.add_unit([ped, bud])


def basal_leaf(P, sp, tuft_c, tuft_i, az, e_deg, L):
    rng = P.rng
    d = np.array([math.cos(az), math.sin(az), 0.0])
    e = math.radians(e_deg)
    dd = math.cos(e) * d + math.sin(e) * UP
    nn = unit(UP - np.dot(UP, dd) * dd)
    V, F, T = leaf_mesh(L, L * rng.uniform(*sp["leaf_wl"]), rng.uniform(0.2, 0.4), 0.0032,
                        rng.uniform(-0.28, -0.1), rng.uniform(-0.25, 0.25), 4, sp["leaf_shape"])
    b = np.array([tuft_c[0], tuft_c[1], 0.0]) + d * rng.uniform(0.006, 0.012) + UP * rng.uniform(0.005, 0.009)
    Vw = place(V, b, dd, nn, rng.uniform(-0.3, 0.3))
    return P.add_unit([P.el(Vw, F, "leaf", T, tuft=tuft_i)])


def stem_leaf(P, sp, stem, u, L, e_deg):
    rng = P.rng
    pc = stem["curve"]
    k = int(u * (len(pc) - 1))
    B = pc[k]
    d0 = unit(pc[min(k + 1, len(pc) - 1)] - pc[max(k - 1, 0)])
    a = rng.uniform(0, 2 * math.pi)
    hd = np.array([math.cos(a), math.sin(a), 0.0])
    e = math.radians(e_deg)
    dd = math.cos(e) * hd + math.sin(e) * UP
    nn = unit(UP - np.dot(UP, dd) * dd)
    V, F, T = leaf_mesh(L, L * rng.uniform(*sp["leaf_wl"]) * 0.9, rng.uniform(0.2, 0.35), 0.003,
                        rng.uniform(-0.25, -0.1), rng.uniform(-0.2, 0.2), 4, sp["leaf_shape"])
    Vw = place(V, B + dd * 0.001, dd, nn, rng.uniform(-0.3, 0.3))
    return P.add_unit([P.el(Vw, F, "leaf", T, parents=[stem["id"]], tuft=stem["tuft"])])


def grow(P, tufts, lean_az, stem_leaves=0):
    """tufts: list of dicts c (x, y), heads [(z range, branch group id)], buds n, leaves n."""
    rng = P.rng
    sp = SPEC[P.species]
    lean = np.array([math.cos(math.radians(lean_az)), math.sin(math.radians(lean_az)), 0.0])
    back_done = False
    mains = []
    for ti, tf in enumerate(tufts):
        c = np.array(tf["c"])
        groups = {}
        for (zr, g, rr) in tf["heads"]:
            groups.setdefault(g, []).append((zr, rr))
        for g, hs in groups.items():
            main = None
            for hi, (zr, rr) in enumerate(sorted(hs, key=lambda h: -h[0][1])):
                for attempt in range(60):
                    a = rng.uniform(0, 2 * math.pi)
                    off = rng.uniform(*rr)
                    outward = unit(np.array([math.cos(a), math.sin(a), 0.0]) * 0.6 + lean * 0.4)
                    xy = c + outward[:2] * off
                    z = rng.uniform(*zr)
                    back = (not back_done) and attempt < 30 and rng.uniform() < 0.35
                    tilt = rng.uniform(18, 50)
                    if main is None:
                        r = head_unit(P, sp, c, ti, np.array([xy[0], xy[1], z]), outward, tilt, lean, back=back)
                    else:
                        r = head_unit(P, sp, c, ti, np.array([xy[0], xy[1], z]), outward, tilt, lean, parent=main,
                                      fork_u=rng.uniform(0.5, 0.72), back=back)
                    if r:
                        back_done = back_done or back
                        if main is None:
                            main = r[0]
                            mains.append(main)
                        break
        for b in range(tf["buds"]):
            for attempt in range(40):
                a = rng.uniform(0, 2 * math.pi)
                outward = unit(np.array([math.cos(a), math.sin(a), 0.0]) * 0.6 + lean * 0.4)
                own = [m for m in mains if m["tuft"] == ti]
                if own and rng.uniform() < 0.65:
                    ok = bud_unit(P, sp, c, ti, parent=own[rng.randint(len(own))], fork_u=rng.uniform(0.3, 0.62))
                else:
                    ok = bud_unit(P, sp, c, ti, outward=outward)
                if ok:
                    break
        n_l = tf["leaves"]
        az0 = rng.uniform(0, 2 * math.pi)
        for li in range(n_l):
            for attempt in range(30):
                az = az0 + 2 * math.pi * li / n_l + rng.uniform(-0.35, 0.35)
                if basal_leaf(P, sp, c, ti, az, rng.uniform(22, 42) + 4 * (attempt // 6),
                              rng.uniform(*sp["leaf"]) * (1 - 0.02 * (attempt // 6))):
                    break
    for k in range(stem_leaves):
        for attempt in range(30):
            m = mains[rng.randint(len(mains))]
            if stem_leaf(P, sp, m, rng.uniform(0.22, 0.5), rng.uniform(0.55, 0.8) * sp["leaf"][1],
                         rng.uniform(30, 55)):
                break


PIECES = []
cream = Piece("WF001_Cream", "Cream", (-0.28, 0.28, -0.20, 0.20, 0.235), 1)
grow(cream, [dict(c=(-0.13, 0.06), heads=[((0.15, 0.20), 0, (0.03, 0.07)), ((0.13, 0.17), 1, (0.04, 0.08))],
                  buds=1, leaves=6),
             dict(c=(0.02, -0.02), heads=[((0.17, 0.21), 0, (0.01, 0.04)), ((0.14, 0.18), 0, (0.04, 0.07)),
                                          ((0.13, 0.17), 0, (0.04, 0.07))], buds=2, leaves=6),
             dict(c=(0.15, -0.09), heads=[((0.11, 0.14), 0, (0.02, 0.05))], buds=1, leaves=5)],
     lean_az=25, stem_leaves=2)
PIECES.append(cream)
blush = Piece("WF001_Blush", "Blush", (-0.21, 0.21, -0.17, 0.17, 0.18), 2)
grow(blush, [dict(c=(-0.09, 0.05), heads=[((0.11, 0.155), 0, (0.02, 0.06)), ((0.10, 0.14), 1, (0.04, 0.08)),
                                          ((0.09, 0.12), 2, (0.04, 0.08))], buds=2, leaves=6),
             dict(c=(0.10, -0.06), heads=[((0.10, 0.13), 0, (0.02, 0.05)), ((0.085, 0.11), 1, (0.04, 0.07))],
                  buds=1, leaves=5)],
     lean_az=-150, stem_leaves=2)
PIECES.append(blush)
gold = Piece("WF001_Gold", "Gold", (-0.24, 0.24, -0.18, 0.18, 0.135), 3)
grow(gold, [dict(c=(-0.14, 0.05), heads=[((0.085, 0.11), 0, (0.01, 0.04)), ((0.07, 0.09), 0, (0.03, 0.06))],
                 buds=1, leaves=5),
            dict(c=(-0.03, -0.05), heads=[((0.09, 0.12), 0, (0.01, 0.03)), ((0.075, 0.10), 0, (0.03, 0.06)),
                                          ((0.07, 0.09), 0, (0.03, 0.06))], buds=2, leaves=5),
            dict(c=(0.07, 0.06), heads=[((0.06, 0.085), 0, (0.01, 0.04))], buds=1, leaves=4),
            dict(c=(0.15, -0.04), heads=[((0.075, 0.10), 0, (0.01, 0.04)), ((0.065, 0.085), 0, (0.03, 0.05))],
                 buds=1, leaves=4)],
     lean_az=-20, stem_leaves=2)
PIECES.append(gold)
blue = Piece("WF001_Blue", "Blue", (-0.18, 0.18, -0.16, 0.16, 0.25), 4)
grow(blue, [dict(c=(-0.05, 0.03), heads=[((0.17, 0.215), 0, (0.03, 0.07)), ((0.15, 0.19), 1, (0.04, 0.08)),
                                         ((0.13, 0.17), 2, (0.04, 0.08))], buds=2, leaves=6),
            dict(c=(0.06, -0.04), heads=[((0.15, 0.19), 0, (0.03, 0.07)), ((0.13, 0.16), 1, (0.04, 0.08))],
                 buds=2, leaves=5)],
     lean_az=10, stem_leaves=4)
PIECES.append(blue)

# ---------------------------------------------------------------- grounded centre pivots
LOG, DATA = {}, {}
for P in PIECES:
    V, F, T, K, R, S, W = P.arrays()
    lo, hi = V.min(0), V.max(0)
    shift = np.array([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]])
    V = V + shift
    DATA[P.name] = (V, F, T, K, R, S, W)
    LOG[P.name] = {"placement": P.log, "heads": P.count("head"), "buds": P.count("bud"),
                   "stems": P.count("stem"), "leaves": P.count("leaf"), "tris": len(F),
                   "head_diameters_cm": sorted(round(200 * e["R0"], 2) for e in P.els if e["kind"] == "head"),
                   "size_m": [round(float(s), 4) for s in (V.max(0) - V.min(0))],
                   "pivot_shift_m": [round(float(s), 4) for s in shift]}
    print("PIECE", P.name, LOG[P.name])
print("TOTAL_TRIS", sum(len(d[1]) for d in DATA.values()))

# ---------------------------------------------------------------- objects
root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
mat = bpy.data.materials.new("wf001_wildflowers")
mat.use_nodes = True
SPECIES_CODE = {"Cream": 0, "Blush": 1, "Gold": 2, "Blue": 3}
objs = []
for P in PIECES:
    V, F, T, K, R, S, W = DATA[P.name]
    me = bpy.data.meshes.new(P.name + "_mesh")
    me.from_pydata([tuple(map(float, v)) for v in V], [], F)
    me.materials.append(mat)
    ca = me.color_attributes.new("info", "FLOAT_COLOR", "POINT")
    cb = me.color_attributes.new("info2", "FLOAT_COLOR", "POINT")
    sc_ = SPECIES_CODE[P.species] / 4.0 + 0.1
    for i in range(len(V)):
        ca.data[i].color = (float(T[i]), float(R[i]), float(K[i]) / 4.0 + 0.1, 1.0)
        cb.data[i].color = (sc_, float(S[i]), float(W[i]), 1.0)
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(P.name, me)
    scene.collection.objects.link(ob)
    ob.parent = root
    objs.append(ob)
    print("PART", P.name, len(me.vertices), len(me.polygons))

for o in objs:
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, area_weight=0.0, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")

APART = {"WF001_Cream": (0.0, 0.0, 0.0), "WF001_Blush": (1.5, 0.0, 0.0), "WF001_Gold": (3.0, 0.0, 0.0),
         "WF001_Blue": (4.5, 0.0, 0.0)}

if PREVIEW:
    bpy.ops.object.select_all(action="DESELECT")
    for o in [root] + objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "wf_preview.glb"), export_format="GLB", use_selection=True,
                              export_yup=True, export_cameras=False, export_lights=False, export_animations=False,
                              export_colors=False)
    json.dump({"pieces": LOG}, open(os.path.join(OUT, "wf_preview_info.json"), "w"), indent=1)
    sys.exit(0)

# ---------------------------------------------------------------- bake (pieces moved apart, back to the origin after)
PAINT = 2048
for o in objs:
    o.location = APART[o.name]
bpy.context.view_layer.update()
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.seed = 0
scene.render.threads_mode = "FIXED"
scene.render.threads = 4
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
bpy.ops.uv.pack_islands(rotate=True, margin=0.004)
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
                X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
                l1 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / dd
                l2 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / dd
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
pos = emit_bake("bake_pos", obj_position)


def soften(a, n=2):
    for _ in range(n):
        p = np.pad(a, 1, mode="edge")
        a = sum(p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9.0
    return a


COV = info[..., 2] > 0.05
DIL = 10
ao, ao_big, nobj, info, info2, pos = (dilate(x, COV, DIL) for x in (ao, ao_big, nobj, info, info2, pos))
COVERAGE = round(float(COV.mean()), 4)
print("BAKE_COVERAGE", COVERAGE)


def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def lin(h):
    c = hexrgb(h)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


# per species, sRGB: petal base, middle, rounded end, back, centre, ring round the centre
PET = {"Cream": ("D8C9A4", "EADFC6", "F2EBDB", "D6D0B6", "D9A230", "B9782A"),
       "Blush": ("D98C86", "EBB3AC", "F4D2CF", "EAD5CB", "D8A43A", "B87A2C"),
       "Gold": ("D5A724", "E4CA36", "EDDC56", "DCCF60", "B9761A", "9E6418"),
       "Blue": ("356FD3", "4B90F0", "68A9F8", "7EAEE8", "E0C060", "C79A3C")}
# Blue, Gold and the Blush base were changed once after the first full render set: measured at play scale against the
# painting, Blue heads read grey-blue (median 728696, painting 5E8CB2) and Gold heads orange (CE9B2B, painting CAB73B);
# Blue was moved the full way in linear light, Gold half way, the Blush base and middle made a little warmer.
GREEN = {"stem_low": "4E6A2A", "stem_top": "6A8A34", "calyx": "6E8C38", "leaf": "748C38", "leaf_alt": "7E8E30",
         "leaf_lit": "9DB04C", "leaf_shade": "556E2E", "deep": "3E5A30"}
G = {k: lin(v) for k, v in GREEN.items()}
t = info[..., 0]
rnd = info[..., 1]
kind = np.round((info[..., 2] - 0.1) * 4.0)
spc = np.clip(np.round((info2[..., 0] - 0.1) * 4.0), 0, 3).astype(int)
skin = info2[..., 1]
cav = np.clip(soften(ao, 1), 0, 1)
big = np.clip(soften(ao_big, 3), 0, 1)
up = np.clip(nobj[..., 2], 0, 1)
down = np.clip(-nobj[..., 2], 0, 1)
P_ = pos.reshape(-1, 3).astype(np.float32)
fine = vnoise(P_, 60.0, 71).reshape(PAINT, PAINT)
broad = vnoise(P_, 6.0, 61).reshape(PAINT, PAINT)
names = ["Cream", "Blush", "Gold", "Blue"]
tab = {j: np.stack([lin(h) for h in PET[n]]) for j, n in enumerate(names)}
pal = np.stack([tab[j] for j in range(4)])[spc]          # (H, W, 6, 3)
pbase, pmid, ptip, pback, pcen, pring = (pal[..., i, :] for i in range(6))
E = lambda a: a[..., None]

# heads, front: petal colour deeper at the base, lighter at the rounded ends; a warm centre with a darker ring
v = E(0.95 + 0.10 * rnd)
pet = pbase * (1 - E(sstep(0.22, 0.6, t))) + pmid * E(sstep(0.22, 0.6, t))
pet = pet * (1 - E(sstep(0.68, 1.0, t))) + ptip * E(sstep(0.68, 1.0, t))
pet = pet * v * (1 + 0.04 * E(fine))
cen = pcen * (1 - E(sstep(0.10, 0.2, t))) + pring * E(sstep(0.10, 0.2, t))
front = cen * (1 - E(sstep(0.19, 0.28, t))) + pet * E(sstep(0.19, 0.28, t))
front = front * E(0.86 + 0.14 * cav)
# heads, back: paler petal colour, the calyx green towards the stem
backc = pback * v * E(0.88 + 0.12 * cav)
backc = backc * (1 - E(1 - sstep(0.22, 0.42, t))) + G["calyx"] * E(1 - sstep(0.22, 0.42, t))
headc = front * (1 - E(sstep(0.0, 0.12, skin))) + backc * E(sstep(0.0, 0.12, skin))
# buds: green calyx, the petal colour showing at the tip
budc = G["calyx"] * (1 - E(sstep(0.5, 0.8, t))) + (pmid * 0.92) * E(sstep(0.5, 0.8, t))
# stems: green, darker at the foot
stemc = G["stem_low"] * (1 - E(sstep(0.0, 0.6, t))) + G["stem_top"] * E(sstep(0.0, 0.6, t))
# leaves: soft greens close to US001's, darker towards the base, lighter on open faces that look up
lv = E(0.88 + 0.24 * rnd)
hue = E(sstep(0.2, 0.8, rnd))
leafc = (G["leaf"] * (1 - 0.4 * hue) + G["leaf_alt"] * 0.4 * hue) * lv
bd = E(1 - sstep(0.0, 0.45, t))
leafc = leafc * (1 - 0.3 * bd) + G["leaf_shade"] * 0.3 * bd
open_ = E(np.clip(0.25 + 0.85 * up, 0, 1) * big ** 1.2 * cav)
leafc = leafc * (1 - 0.45 * open_) + G["leaf_lit"] * 0.45 * open_
leafc = leafc * (1 - 0.25 * E(down)) + G["leaf_shade"] * 0.25 * E(down)
green = np.where(E(kind < 0.5), stemc, leafc)
deep = E(1 - cav ** 1.1 * big ** 0.8)
green = green * (1 - 0.45 * deep) + G["deep"] * 0.45 * deep
col = np.where(E(kind < 1.5), green, np.where(E(kind < 2.5), headc, budc))
col = col * (1 - 0.06 * E(sstep(-0.5, 0.5, broad)))
col = np.maximum(col, G["deep"] * 0.92)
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
ROUGH, SPEC_ = 0.85, 0.2
b.inputs["Roughness"].default_value, b.inputs["Specular"].default_value, b.inputs["Metallic"].default_value = ROUGH, SPEC_, 0.0
for im in list(bpy.data.images):
    if im is not img_p:
        bpy.data.images.remove(im)
scene.world = None
for o in objs:
    o.location = (0.0, 0.0, 0.0)
    for nm in ("info", "info2"):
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

info_out = {"version": "WF001", "seed": SEED, "pieces": LOG,
            "total_tris": sum(len(o.data.polygons) for o in objs),
            "paint_atlas_px": PAINT, "paint_coverage": COVERAGE, "uv_overlap_px_1024": UV_OVERLAP,
            "palette_srgb": {"petals": {n: dict(zip(("base", "mid", "end", "back", "centre", "ring"), PET[n]))
                                        for n in names}, "greens": GREEN},
            "roughness": ROUGH, "specular": SPEC_,
            "bake": {"ao_small_m": 0.03, "ao_large_m": 0.25, "samples": 96, "dilate_px": DIL,
                     "pieces_apart_for_bake_m": APART}}
json.dump(info_out, open(os.path.join(OUT, f"{BASE}_build_info.json"), "w"), indent=1)
print("DONE", info_out["total_tris"])
