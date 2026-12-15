"""ENV-010 collectible herbs HB001 builder (Fable). Answers Codex dd240ec: one compact set of three collectible herb
variations. The herb is a gameplay cue: violet-pink five-petal flowers with small warm gold centres over a green leaf
rosette, recognisable in sun and in tree shade and distinct at a glance from the white, yellow and blue WF001 flowers.
The approved painting has no purple herb, so it guides softness, shape, light and hue relationships only; the flower
hue follows the game's own magic flower icon (assets/art/diorama-items.png, violet petals, warm gold centre, measured
median AE50C1), moved a little towards pink. One Blender file, one GLB, one identity root HB001 with three
independently placeable mesh children, each an entire herb whose stems meet the rosette at the origin on the ground.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_herbs_hb001.py -- <abs out_dir> [seed]
  blender -t 1 -b <out_dir>/herbs_hb001.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <abs out_dir>/herbs_hb001.glb
  HB_PREVIEW=1 ...: geometry only, writes hb_preview.glb (not a delivery).

Pieces (Blender x width, y depth with the front towards -Y = Godot +Z, z height; origin = the rosette centre on the
ground, not a bounding-box centre):
  HB001_A  a tall arch: one long stem rises and bows over to the right, ending in a nodding bud; three blooms on short
           stalks along the arch, three lower blooms on two shorter stems
  HB001_B  a lower spreading group: four stems leaning outwards at low angles, seven blooms between 0.13 and 0.30 m
  HB001_C  a slightly leaning spray: three stems leaning to the right, five blooms with the highest at the right, buds

Method (as WF001; every part a closed shell, parts join only where one grows out of another):
  - Bloom: one shell, a cupped corolla of five broad rounded petals with a deep notch between them, a small raised
    centre and a rounded calyx where the stalk enters; lower points straight under upper points (matched skins).
  - Stem: a square tube along a cubic curve from the crown (within 1.2 cm of the origin, flat foot on z = 0), turning
    at the top into the bloom's axis; side stalks start inside their parent stem.
  - Bud: a five-sided closed spindle on its stalk.
  - Rosette: eight to ten broad lens leaves of unequal length and lift round the crown, eight points round each
    section so the blade stays soft and cupped; two or three small leaves on the stems.
A part is kept only if it crosses nothing but its parent (leaves and stems may meet within 2 cm of the ground in the
crown), stays in the piece's box, and (blooms) keeps clear of the other blooms. Only stem feet touch the ground.

Paint: one opaque material, one embedded, padded albedo, smooth normals, no normal map. Baked from soft local depth
only (ambient occlusion at 3 cm and 25 cm, object-space normal, per-vertex records), no light direction, so no light,
ground or cast shadow is painted. The pieces are moved apart for the bake and put back at the origin before export.
"""
import bpy, math, sys, os, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/hb001"
SEED = int(argv[1]) if len(argv) > 1 else 5
PREVIEW = bool(os.environ.get("HB_PREVIEW"))
os.makedirs(OUT, exist_ok=True)
NAME, BASE = "HB001", "herbs_hb001"
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.render.threads_mode = "FIXED"
scene.render.threads = 1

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
    Lp = rng.uniform(0.92, 1.05, N)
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
                R.append(R0 * Lp[j] * (notch + (1 - notch) * max(0.0, 1 - u * u) ** 0.35))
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
    """A lens leaf (US001's, widened): x along the blade, y across, z the upper side. Eight points round each section
    (two edge points, three upper, three lower), every lower point straight under an upper one, shared edges."""
    ts = np.linspace(0.06, 0.93, rings)
    V, T, rr = [], [], []
    for t in ts:
        hw = max(0.5 * W * outline(t, shape), 0.0012)
        h = 0.5 * th * (0.55 + 0.45 * math.sin(math.pi * min(1.0, 0.1 + t)))
        zc = bend * L * t * t
        tw = twist * t
        ring = []
        for yy, s in ((-1.0, 0), (-0.5, 1), (0.0, 1), (0.5, 1), (1.0, 0), (0.5, -1), (0.0, -1), (-0.5, -1)):
            z = cup * hw * yy * yy + s * h * (1 - 0.35 * yy * yy)
            y = yy * hw
            y2, z2 = y * math.cos(tw) - z * math.sin(tw), y * math.sin(tw) + z * math.cos(tw)
            ring.append(len(V))
            V.append((L * t, y2, z2 + zc))
            T.append(t)
        rr.append(ring)
    F = []
    m = 8
    for a, b in zip(rr[:-1], rr[1:]):
        for k in range(m):
            k1 = (k + 1) % m
            F += [(a[k], a[k1], b[k1]), (a[k], b[k1], b[k])]
    tip = len(V)
    V.append((L, 0.0, bend * L + cup * 0.0012))
    T.append(1.0)
    for k in range(m):
        F.append((rr[-1][k], rr[-1][(k + 1) % m], tip))
    base = len(V)
    V.append((-0.004, 0.0, 0.0))
    T.append(0.0)
    for k in range(m):
        F.append((rr[0][(k + 1) % m], rr[0][k], base))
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
        """Leaves and stems of the one crown may meet within 3.5 cm of the ground."""
        if a["tuft"] < 0 or a["tuft"] != b["tuft"] or {a["kind"], b["kind"]} not in ({"leaf", "stem"}, {"stem"}, {"leaf"}):
            return False
        for i, j in pairs:
            if a["V"][list(a["F"][i]), 2].max() > 0.035 or b["V"][list(b["F"][j]), 2].max() > 0.035:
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


# ---------------------------------------------------------------- the herb
SP = dict(N=5, k=6, notch=0.55, cupd=0.24, curl=0.03, dome=0.11, bulge=0.30, th2=0.08,
          R=(0.049, 0.058), stem_r=(0.0040, 0.0027), ped_r=0.0025, bud=(0.028, 0.034))
FRONT = np.array([0.0, -1.0, 0.0])


def az_vec(az):
    a = math.radians(az)
    return np.array([math.cos(a), math.sin(a), 0.0])


def facing(az, tilt):
    t = math.radians(tilt)
    return unit(math.cos(t) * UP + math.sin(t) * az_vec(az))


def make_head(P, R0, target, n):
    rng = P.rng
    V, F, T, S, Wt = corolla(R0, SP["N"], SP["k"], SP["notch"], SP["cupd"], SP["curl"], SP["dome"], SP["bulge"],
                             SP["th2"], False, rng, squash=rng.uniform(0.93, 1.0))
    x, y, _ = perp_frame(n)
    a = rng.uniform(0, 2 * math.pi)
    x, y = math.cos(a) * x + math.sin(a) * y, -math.sin(a) * x + math.cos(a) * y
    Vw = target + V[:, :1] * x + V[:, 1:2] * y + V[:, 2:3] * n
    head = P.el(Vw, F, "head", T, S, parents=[("u", 0)], tuft=0)
    head["w"] = Wt
    head["axis"], head["centre"], head["R0"] = n, target, R0
    return head


def at(curve, u):
    k = int(round(u * (len(curve) - 1)))
    k = min(max(k, 1), len(curve) - 2)
    return curve[k], unit(curve[k + 1] - curve[k - 1]), k


def bloom(P, tag, target, az, tilt, parent=None, u=None, bow=(0.0, 0.0, 0.0)):
    """One open bloom and its stem: from the crown (parent None) or a side stalk from u along the parent stem."""
    rng = P.rng
    bow = np.array(bow, np.float64)
    for attempt in range(48):
        jit = rng.uniform(-1, 1, 3) * np.array([0.012, 0.012, 0.010]) * min(1.0, attempt / 6.0)
        tg = np.array(target, np.float64) + jit
        n = facing(az + rng.uniform(-10, 10), max(8.0, tilt + rng.uniform(-7, 7)))
        R0 = rng.uniform(*SP["R"])
        head = make_head(P, R0, tg, n)
        Tp = tg - n * SP["bulge"] * R0 * 0.45
        if parent is None:
            d = tg[:2] / (np.linalg.norm(tg[:2]) + 1e-9)
            B = np.array([0.008 * d[0] + rng.uniform(-0.003, 0.003), 0.008 * d[1] + rng.uniform(-0.003, 0.003), 0.0])
            h = np.linalg.norm(Tp - B)
            C = bezier(B, B + UP * 0.45 * h + bow * h, Tp - n * 0.30 * h, Tp, 10)
            Vs, Fs, Ts = tube(C, SP["stem_r"][0], SP["stem_r"][1], ground=True)
            stem = P.el(Vs, Fs, "stem", Ts, parents=[], tuft=0)
        else:
            Bp, d0, k = at(parent["curve"], u)
            h = np.linalg.norm(Tp - Bp)
            C = bezier(Bp, Bp + unit(0.55 * d0 + 0.45 * unit(Tp - Bp)) * 0.4 * h, Tp - n * 0.3 * h, Tp, 6)
            Vs, Fs, Ts = tube(C, SP["ped_r"] * 1.15, SP["ped_r"])
            stem = P.el(Vs, Fs, "stem", Ts, parents=[parent["id"]], tuft=0)
        stem["curve"] = C
        if P.add_unit([stem, head], head=(tg, R0)):
            P.design.append({"bloom": tag, "attempts": attempt + 1, "centre_m": [round(float(c), 4) for c in tg],
                             "diameter_cm": round(200 * R0, 2), "facing_az_tilt": [az, tilt]})
            return stem
    P.design.append({"bloom": tag, "failed": True})
    return None


def bud_on(P, tag, parent, u, side_az, lift=0.03, reach=0.03):
    rng = P.rng
    for attempt in range(40):
        Bp, d0, k = at(parent["curve"], u + rng.uniform(-0.04, 0.04))
        top = Bp + az_vec(side_az + rng.uniform(-25, 25)) * reach * rng.uniform(0.8, 1.2) + UP * lift * rng.uniform(0.8, 1.2)
        d1 = unit(0.4 * unit(top - Bp) + 0.6 * unit(UP + 0.4 * az_vec(side_az)))
        h = np.linalg.norm(top - Bp)
        C = bezier(Bp, Bp + unit(0.6 * d0 + 0.4 * unit(top - Bp)) * 0.4 * h, top - d1 * 0.3 * h, top, 5)
        Vs, Fs, Ts = tube(C, SP["ped_r"] * 1.05, SP["ped_r"] * 0.9)
        ped = P.el(Vs, Fs, "stem", Ts, parents=[parent["id"]], tuft=0)
        if add_bud(P, ped, C, rng.uniform(*SP["bud"])):
            P.design.append({"bud": tag, "attempts": attempt + 1})
            return True
    P.design.append({"bud": tag, "failed": True})
    return False


def add_bud(P, ped, C, L, nod=None):
    d1 = unit(C[-1] - C[-2]) if nod is None else nod
    Vb, Fb, Tb = bud_mesh(L, L * P.rng.uniform(0.42, 0.5))
    x, y, _ = perp_frame(d1)
    base = C[-1] - d1 * 0.003
    Vbw = base + Vb[:, :1] * x + Vb[:, 1:2] * y + Vb[:, 2:3] * d1
    bud = P.el(Vbw, Fb, "bud", Tb, parents=[("u", 0)], tuft=0)
    return P.add_unit([ped, bud])


def arch(P, tag, ctrl, segs=14):
    """A long stem from the crown that rises and bows over, ending in a nodding bud."""
    rng = P.rng
    for attempt in range(30):
        c = [np.array(p, np.float64) + (rng.uniform(-1, 1, 3) * [0.008, 0.008, 0.008] * min(1.0, attempt / 4.0)
                                         if i else 0) for i, p in enumerate(ctrl)]
        c[0][2] = 0.0
        C = bezier(c[0], c[1], c[2], c[3], segs + 1)
        Vs, Fs, Ts = tube(C, SP["stem_r"][0] * 1.1, SP["ped_r"] * 1.05, ground=True)
        stem = P.el(Vs, Fs, "stem", Ts, parents=[], tuft=0)
        stem["curve"] = C
        if add_bud(P, stem, C, SP["bud"][1] * 1.1):
            P.design.append({"arch": tag, "attempts": attempt + 1, "top_m": round(float(C[:, 2].max()), 4)})
            return stem
    P.design.append({"arch": tag, "failed": True})
    return None


def rosette(P, n, az0, big=(0.115, 0.15), small=(0.075, 0.10)):
    """n broad leaves round the crown on a golden-angle turn with jitter: larger, flatter outer leaves and smaller,
    steeper inner ones, so the rosette has no even crown of identical leaves."""
    rng = P.rng
    kept = 0
    for i in range(n):
        outer = (i % 3) != 2
        for attempt in range(36):
            az = math.radians(az0 + i * 137.5 + rng.uniform(-16, 16) + attempt * 7)
            shrink = 1 - 0.035 * (attempt // 6)
            L = rng.uniform(*(big if outer else small)) * shrink
            e = math.radians((rng.uniform(12, 24) if outer else rng.uniform(32, 46)) + 3 * (attempt // 6))
            d = np.array([math.cos(az), math.sin(az), 0.0])
            dd = math.cos(e) * d + math.sin(e) * UP
            nn = unit(UP - np.dot(UP, dd) * dd)
            W = L * rng.uniform(0.46, 0.6)
            V, F, T = leaf_mesh(L, W, rng.uniform(0.18, 0.32), 0.0036, rng.uniform(-0.30, -0.14) if outer else
                                rng.uniform(-0.2, -0.06), rng.uniform(-0.2, 0.2), 5, "ovate" if rng.uniform() < 0.6
                                else "round")
            b = d * rng.uniform(0.006, 0.012) + UP * rng.uniform(0.006, 0.010)
            Vw = place(V, b, dd, nn, rng.uniform(-0.25, 0.25))
            if P.add_unit([P.el(Vw, F, "leaf", T, tuft=0, rnd=rng.uniform())]):
                kept += 1
                break
    P.design.append({"rosette_leaves": kept, "of": n})


def stem_leaf(P, stem, u, L, e_deg):
    rng = P.rng
    for attempt in range(24):
        B, d0, k = at(stem["curve"], u + rng.uniform(-0.05, 0.05))
        hd = az_vec(rng.uniform(0, 360))
        e = math.radians(e_deg + rng.uniform(-8, 8))
        dd = math.cos(e) * hd + math.sin(e) * UP
        nn = unit(UP - np.dot(UP, dd) * dd)
        V, F, T = leaf_mesh(L, L * rng.uniform(0.42, 0.52), rng.uniform(0.2, 0.3), 0.003, rng.uniform(-0.25, -0.1),
                            rng.uniform(-0.2, 0.2), 5, "ovate")
        Vw = place(V, B + dd * 0.001, dd, nn, rng.uniform(-0.3, 0.3))
        if P.add_unit([P.el(Vw, F, "leaf", T, parents=[stem["id"]], tuft=0)]):
            P.design.append({"stem_leaf": round(float(L), 3)})
            return True
    return False


def herb_A(P):
    """A tall arch with a bud."""
    a = arch(P, "arch", [(0.003, 0.006, 0.0), (-0.04, 0.015, 0.33), (0.10, -0.02, 0.48), (0.175, -0.05, 0.30)])
    if a is not None:
        for tag, u, off, az, tilt in (("arch_low", 0.34, (-0.065, -0.04, 0.03), -130, 34),
                                      ("arch_top", 0.55, (-0.005, -0.05, 0.012), -95, 24),
                                      ("arch_out", 0.80, (0.035, -0.05, 0.005), -40, 48)):
            p, _, _ = at(a["curve"], u)
            bloom(P, tag, p + np.array(off), az, tilt, parent=a, u=u)
    s2 = bloom(P, "left", (-0.12, -0.05, 0.22), -125, 40, bow=(-0.10, 0.0, 0.0))
    if s2 is not None:
        p, _, _ = at(s2["curve"], 0.55)
        bloom(P, "left_back", (-0.15, 0.06, 0.15), 155, 55, parent=s2, u=0.55)
        stem_leaf(P, s2, 0.35, 0.055, 35)
    s3 = bloom(P, "front_low", (0.07, -0.10, 0.16), -70, 46, bow=(0.03, -0.10, 0.0))
    if s3 is not None:
        bud_on(P, "front_bud", s3, 0.6, 20)
    if a is not None:
        stem_leaf(P, a, 0.24, 0.06, 40)
    rosette(P, 10, 20)


def herb_B(P):
    """A lower spreading group."""
    s1 = bloom(P, "left", (-0.155, -0.035, 0.165), -135, 46, bow=(-0.16, 0.0, 0.0))
    if s1 is not None:
        bloom(P, "left_back", (-0.115, 0.075, 0.24), -160, 40, parent=s1, u=0.55)
    s2 = bloom(P, "right", (0.155, -0.05, 0.15), -45, 46, bow=(0.16, -0.02, 0.0))
    if s2 is not None:
        bloom(P, "right_back", (0.105, 0.07, 0.245), -25, 40, parent=s2, u=0.55)
    s3 = bloom(P, "centre_top", (-0.01, -0.07, 0.31), -90, 30, bow=(0.0, -0.06, 0.0))
    if s3 is not None:
        bloom(P, "front_low", (0.05, -0.13, 0.125), -80, 52, parent=s3, u=0.42)
        stem_leaf(P, s3, 0.3, 0.05, 38)
    s4 = bloom(P, "back_top", (-0.035, 0.085, 0.32), 95, 24, bow=(0.0, 0.08, 0.0))
    if s4 is not None:
        bud_on(P, "back_bud", s4, 0.62, 30)
    rosette(P, 10, 70)


def herb_C(P):
    """A slightly leaning spray."""
    s1 = bloom(P, "top", (0.095, -0.02, 0.365), -60, 34, bow=(0.10, 0.0, 0.0))
    if s1 is not None:
        bloom(P, "top_left", (0.015, -0.075, 0.30), -112, 34, parent=s1, u=0.58)
        bloom(P, "top_right", (0.175, 0.035, 0.30), -10, 46, parent=s1, u=0.70)
        bud_on(P, "top_bud", s1, 0.86, 10, lift=0.035, reach=0.035)
        stem_leaf(P, s1, 0.3, 0.06, 38)
    s2 = bloom(P, "left", (-0.07, 0.03, 0.255), 165, 40, bow=(0.02, 0.0, 0.0))
    if s2 is not None:
        bud_on(P, "left_bud", s2, 0.62, -150)
    bloom(P, "right_low", (0.155, -0.085, 0.185), -55, 46, bow=(0.12, -0.04, 0.0))
    rosette(P, 10, 150)


PIECES = []
for nm, box, sd, fn in (("HB001_A", (-0.20, 0.23, -0.22, 0.22, 0.435), 1, herb_A),
                        ("HB001_B", (-0.225, 0.225, -0.22, 0.22, 0.37), 2, herb_B),
                        ("HB001_C", (-0.225, 0.225, -0.22, 0.22, 0.42), 3, herb_C)):
    P = Piece(nm, "Herb", box, sd)
    P.design = []
    fn(P)
    PIECES.append(P)

# ---------------------------------------------------------------- pivots: the rosette centre on the ground (no shift)
LOG, DATA = {}, {}
for P in PIECES:
    V, F, T, K, R, S, W = P.arrays()
    lo, hi = V.min(0), V.max(0)
    DATA[P.name] = (V, F, T, K, R, S, W)
    LOG[P.name] = {"placement": P.log, "design": P.design, "blooms": P.count("head"), "buds": P.count("bud"),
                   "stems": P.count("stem"), "leaves": P.count("leaf"), "tris": len(F),
                   "bloom_diameters_cm": sorted(round(200 * e["R0"], 2) for e in P.els if e["kind"] == "head"),
                   "bloom_heights_m": sorted(round(float(e["centre"][2]), 3) for e in P.els if e["kind"] == "head"),
                   "bounds_min_m": [round(float(s), 4) for s in lo], "bounds_max_m": [round(float(s), 4) for s in hi],
                   "size_m": [round(float(s), 4) for s in (hi - lo)]}
    print("PIECE", P.name, json.dumps({k: v for k, v in LOG[P.name].items() if k != "design"}))
    for d in P.design:
        print("  ", d)
print("TOTAL_TRIS", sum(len(d[1]) for d in DATA.values()))

# ---------------------------------------------------------------- objects
root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
mat = bpy.data.materials.new("hb001_herb")
mat.use_nodes = True
objs = []
for P in PIECES:
    V, F, T, K, R, S, W = DATA[P.name]
    me = bpy.data.meshes.new(P.name + "_mesh")
    me.from_pydata([tuple(map(float, v)) for v in V], [], F)
    me.materials.append(mat)
    ca = me.color_attributes.new("info", "FLOAT_COLOR", "POINT")
    cb = me.color_attributes.new("info2", "FLOAT_COLOR", "POINT")
    for i in range(len(V)):
        ca.data[i].color = (float(T[i]), float(R[i]), float(K[i]) / 4.0 + 0.1, 1.0)
        cb.data[i].color = (0.1, float(S[i]), float(W[i]), 1.0)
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

APART = {"HB001_A": (0.0, 0.0, 0.0), "HB001_B": (1.2, 0.0, 0.0), "HB001_C": (2.4, 0.0, 0.0)}

if PREVIEW:
    bpy.ops.object.select_all(action="DESELECT")
    for o in [root] + objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "hb_preview.glb"), export_format="GLB", use_selection=True,
                              export_yup=True, export_cameras=False, export_lights=False, export_animations=False,
                              export_colors=False)
    json.dump({"pieces": LOG}, open(os.path.join(OUT, "hb_preview_info.json"), "w"), indent=1)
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


# sRGB. Petals after the game's magic flower icon (measured median AE50C1, hue 290), moved a little towards pink (hue
# about 297) for Codex's violet-pink: the warm sun turns the lit blooms pinker, the shade keeps them violet. Deeper
# towards the centre and along the notches, lighter at the rounded ends, paler on the backs. A small warm gold centre
# with a deeper gold ring. Changed once after the first test frames: hue 305 lit read close to the WF001 blush in sun.
PET = {"base": "9F48A6", "mid": "BF6AC4", "end": "D592D8", "notch": "8A3E98", "back": "C9A3D0",
       "centre": "ECBB4E", "ring": "C98A30"}
GREEN = {"stem_low": "4A6A2C", "stem_top": "668C38", "calyx": "6A9240", "leaf": "5E8A3C", "leaf_alt": "6C9036",
         "leaf_lit": "8CB04F", "leaf_shade": "456A30", "deep": "35532C"}
Pc = {k: lin(v) for k, v in PET.items()}
G = {k: lin(v) for k, v in GREEN.items()}
t = info[..., 0]
rnd = info[..., 1]
kind = np.round((info[..., 2] - 0.1) * 4.0)
skin = info2[..., 1]
wv = info2[..., 2]
cav = np.clip(soften(ao, 1), 0, 1)
big = np.clip(soften(ao_big, 3), 0, 1)
up = np.clip(nobj[..., 2], 0, 1)
down = np.clip(-nobj[..., 2], 0, 1)
P_ = pos.reshape(-1, 3).astype(np.float32)
fine = vnoise(P_, 60.0, 71).reshape(PAINT, PAINT)
broad = vnoise(P_, 6.0, 61).reshape(PAINT, PAINT)
E = lambda a: a[..., None]

# blooms, front: deeper at the base and along the notches, lighter at the rounded ends; small gold centre
v = E(0.95 + 0.10 * rnd)
pet = Pc["base"] * (1 - E(sstep(0.18, 0.55, t))) + Pc["mid"] * E(sstep(0.18, 0.55, t))
pet = pet * (1 - E(sstep(0.66, 1.0, t))) + Pc["end"] * E(sstep(0.66, 1.0, t))
notch = E((1 - sstep(0.05, 0.6, wv)) * sstep(0.35, 0.75, t))
pet = pet * (1 - 0.55 * notch) + Pc["notch"] * 0.55 * notch
pet = pet * v * (1 + 0.04 * E(fine))
cen = Pc["centre"] * (1 - E(sstep(0.07, 0.13, t))) + Pc["ring"] * E(sstep(0.07, 0.13, t))
front = cen * (1 - E(sstep(0.13, 0.2, t))) + pet * E(sstep(0.13, 0.2, t))
front = front * E(0.86 + 0.14 * cav)
# blooms, back: paler petal colour, the calyx green towards the stalk
backc = Pc["back"] * v * E(0.88 + 0.12 * cav)
backc = backc * (1 - E(1 - sstep(0.2, 0.42, t))) + G["calyx"] * E(1 - sstep(0.2, 0.42, t))
headc = front * (1 - E(sstep(0.0, 0.12, skin))) + backc * E(sstep(0.0, 0.12, skin))
# buds: green calyx, the petal colour showing at the tip
budc = G["calyx"] * (1 - E(sstep(0.45, 0.75, t))) + (Pc["mid"] * 0.9) * E(sstep(0.45, 0.75, t))
# stems: green, darker at the foot
stemc = G["stem_low"] * (1 - E(sstep(0.0, 0.5, t))) + G["stem_top"] * E(sstep(0.0, 0.5, t))
# leaves: a slightly deeper, cooler green than the meadow so the rosette reads as one plant; darker at the base,
# lighter on open faces that look up
lv = E(0.88 + 0.24 * rnd)
hue = E(sstep(0.2, 0.8, rnd))
leafc = (G["leaf"] * (1 - 0.4 * hue) + G["leaf_alt"] * 0.4 * hue) * lv
bd = E(1 - sstep(0.0, 0.4, t))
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

info_out = {"version": "HB001", "seed": SEED, "pieces": LOG,
            "total_tris": sum(len(o.data.polygons) for o in objs),
            "paint_atlas_px": PAINT, "paint_coverage": COVERAGE, "uv_overlap_px_1024": UV_OVERLAP,
            "palette_srgb": {"petals": PET, "greens": GREEN},
            "petal_hue_source": "game icon assets/art/diorama-items.png icon_magicFlower, median AE50C1 (hue 290), "
                                "moved to about hue 297 for violet-pink",
            "roughness": ROUGH, "specular": SPEC_,
            "bake": {"ao_small_m": 0.03, "ao_large_m": 0.25, "samples": 96, "dilate_px": DIL, "uv_margin": 0.006,
                     "pieces_apart_for_bake_m": APART}}
json.dump(info_out, open(os.path.join(OUT, f"{BASE}_build_info.json"), "w"), indent=1)
print("DONE", info_out["total_tris"])
