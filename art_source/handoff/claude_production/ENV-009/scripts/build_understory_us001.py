"""ENV-009 woodland understory US001 builder (Fable). Answers Codex b79f6d8: one modular woodland plant set that joins
the big tree roots to the short meadow, after the approved painting's greenery near the rear oak, round the left root
and under the right pine. One Blender scene, one GLB, three independently placeable mesh children under an identity
root, each at its own grounded origin. Then stop for native review.

  blender -b --factory-startup --python-exit-code 1 -P build_understory_us001.py -- <out_dir> [seed]
  blender -t 1 -b <out_dir>/understory_us001.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/understory_us001.glb
  US_PREVIEW=1 ...: geometry only, writes us_preview.glb (not a delivery).
The bakes run on 4 threads; the delivery GLB is the single-threaded re-export (export_glb.py), byte-identical between
two separate builds.

Pieces (Blender x width, y depth with the front towards -Y = Godot +Z, z height; Codex's sizes width x height x depth):
  US001_Bank   about 1.15 x 0.32 x 0.65 m: a low asymmetric wedge, two interlocking leafy hummocks and a short tail
  US001_Fan    about 0.62 x 0.33 x 0.48 m: 18 arched tapered blades in two staggered rings, six broad folded leaves
               low between them, small leaves round the foot
  US001_Skirt  about 0.80 x 0.15 x 0.38 m: a low broken crescent of six small leaf rosettes with soft grass tips and
               satellite leaves, open to the back so it can wrap a root or a trunk

Method. Each piece has a body: one heightfield over an irregular footprint (the hummocks joined by a smooth p-norm
union, so there is no crease of two shells crossing), closed underneath by a flat bottom at z = 0. Leaves are closed
lens shells: per ring a left rim, an upper midrib, a right rim and a lower midrib, the lower point straight under the
upper one (the matched-skin rule from ENV-007 BR006), so a leaf cannot cross itself; a cupped leaf folds along the
midrib. Most leaves have a blunt rounded outline (no spike on the silhouette); the Fan's and the Skirt's blades run
along an arched centre line (they stand, turn over and come down). Every leaf is placed on the body and kept only if:
  - its root is inside the body and from 20 to 35 % of its length on it stays at least 2 mm above the body surface;
  - nothing of it is below 3 mm above the ground;
  - it crosses no leaf already placed, except where both crossing triangles are inside the body;
  - it stays inside the piece's box.
The body surface in these tests is the triangulated body (a ray straight down onto the mesh), so they hold for the
exported mesh. The Bank is covered in order: two rings of leaves rooted in the outer part of the body and heading out
over its edge (so the outline is leaf ends, not body), five leaves capping each hummock's top, then leaves over the
whole body, larger first. Pieces are filled to a triangle budget (Bank 6,400, Fan 2,700, Skirt 2,900; 11,776
together, under 12,000).

Paint: one shared opaque material, one embedded 2048 px albedo, smooth normals, no normal map. Baked from soft local
depth only (ambient occlusion at 3 cm and 25 cm, object-space normal, and a per-vertex record of where on its leaf a
texel lies), no light direction, so no cast shadow is painted. Bodies and pockets cool deep green, lifted towards a
shaded leaf green where a body looks up into the open; leaves warm olive, lighter on open faces that look up, sparse
yellow-green tips. No colour below 0.92 x the deep green (no near-black).
For the bake the pieces are moved apart; they are put back at the origin before export.
"""
import bpy, bmesh, math, sys, os, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/us001"
SEED = int(argv[1]) if len(argv) > 1 else 11
PREVIEW = bool(os.environ.get("US_PREVIEW"))
os.makedirs(OUT, exist_ok=True)
NAME, BASE = "US001", "understory_us001"
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"

# ---------------------------------------------------------------- noise (numpy, seeded lattice; as ENV-007)
LAT = 64
_lat = {}


def lattice(seed):
    if seed not in _lat:
        _lat[seed] = np.random.RandomState(1000 + SEED * 37 + seed).uniform(-1, 1, (LAT, LAT, LAT)).astype(np.float32)
    return _lat[seed]


def vnoise(p, freq, seed):
    """Smooth value noise in [-1, 1] at points p (N, 3), feature size about 1/freq metres."""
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


def fbm(p, freq, seed, octaves=3):
    s, a, tot = 0, 1.0, 0
    for o in range(octaves):
        s = s + a * vnoise(p, freq * (2.03 ** o), seed + 11 * o)
        tot += a
        a *= 0.5
    return s / tot


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def unit(v):
    v = np.asarray(v, np.float64)
    return v / np.linalg.norm(v)


def frame_from(d, n):
    """Orthonormal frame: x along d, z as close to n as possible, y = z cross x."""
    x = unit(d)
    z = np.asarray(n, np.float64) - np.dot(n, x) * x
    if np.linalg.norm(z) < 1e-6:
        z = np.cross(x, [0.0, 1.0, 0.0]) if abs(x[1]) < 0.9 else np.cross(x, [1.0, 0.0, 0.0])
    z = unit(z)
    return x, np.cross(z, x), z


def rot_about(v, axis, ang):
    axis = unit(axis)
    return v * math.cos(ang) + np.cross(axis, v) * math.sin(ang) + axis * np.dot(axis, v) * (1 - math.cos(ang))


def signed_volume(V, F):
    V = np.asarray(V)
    return sum(np.dot(V[a], np.cross(V[b], V[c])) for a, b, c in F) / 6.0


UP = np.array([0.0, 0.0, 1.0])


# ---------------------------------------------------------------- body: one heightfield over an irregular footprint
class Mound:
    """humps: (cx, cy, rx, ry, h, power). Height = p-norm union (p = 4) of the humps, lumped by noise in proportion to
    the height (so the edge still meets the ground), footprint edge broken by a small noise warp of x and y."""

    def __init__(self, humps, seed, lump=0.16, warp=0.025, centre=None):
        self.humps, self.seed, self.lump, self.warp = humps, seed, lump, warp
        hs = np.array([h[4] for h in humps])
        self.c = np.array(centre if centre is not None else humps[int(hs.argmax())][:2], np.float64)

    def height(self, xy):
        xy = np.atleast_2d(np.asarray(xy, np.float64))
        p3 = np.concatenate([xy, np.zeros((len(xy), 1))], 1)
        x = xy[:, 0] + self.warp * fbm(p3, 6.0, self.seed + 1, 2)
        y = xy[:, 1] + self.warp * fbm(p3, 6.0, self.seed + 2, 2)
        acc = 0
        for cx, cy, rx, ry, h, pw in self.humps:
            q2 = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            acc = acc + (h * np.clip(1 - q2, 0, None) ** pw) ** 4
        H = acc ** 0.25
        return H * (1 + self.lump * fbm(p3 * 1.0, 9.0, self.seed + 3, 2))

    def normal(self, xy, e=0.004):
        xy = np.atleast_2d(np.asarray(xy, np.float64))
        hx = (self.height(xy + [e, 0]) - self.height(xy - [e, 0])) / (2 * e)
        hy = (self.height(xy + [0, e]) - self.height(xy - [0, e])) / (2 * e)
        n = np.stack([-hx, -hy, np.ones_like(hx)], 1)
        return n / np.linalg.norm(n, axis=1, keepdims=True)

    def mesh(self, az=40, rings=(0.18, 0.36, 0.52, 0.66, 0.78, 0.88, 0.95, 1.0), floor=0.0015):
        th = np.linspace(0, 2 * math.pi, az, endpoint=False)
        dirs = np.stack([np.cos(th), np.sin(th)], 1)
        R = np.zeros(az)
        for i, dv in enumerate(dirs):
            r = np.arange(0.004, 1.2, 0.002)
            H = self.height(self.c + r[:, None] * dv)
            out = np.nonzero(H < floor)[0]
            R[i] = r[out[0]] if len(out) else r[-1]
        V = [(self.c[0], self.c[1], float(self.height(self.c)[0]))]
        ring_idx = []
        for u in rings:
            pts = self.c + (u * R)[:, None] * dirs
            z = np.zeros(az) if u >= 1.0 else self.height(pts)
            ring_idx.append(list(range(len(V), len(V) + az)))
            V += [(p[0], p[1], zz) for p, zz in zip(pts, z)]
        F = []
        r0 = ring_idx[0]
        for k in range(az):
            F.append((0, r0[k], r0[(k + 1) % az]))
        for a, b in zip(ring_idx[:-1], ring_idx[1:]):
            for k in range(az):
                k1 = (k + 1) % az
                F += [(a[k], b[k], b[k1]), (a[k], b[k1], a[k1])]
        bottom = len(V)
        V.append((self.c[0], self.c[1], 0.0))
        last = ring_idx[-1]
        for k in range(az):
            F.append((bottom, last[(k + 1) % az], last[k]))
        V = np.array(V)
        if signed_volume(V, F) < 0:
            F = [(a, c, b) for a, b, c in F]
        self.R = R
        return V, F


# ---------------------------------------------------------------- leaf: a closed lens shell (matched skins)
def outline(t, shape):
    if shape == "blade":
        return (1 - t) ** 0.85 * (0.45 + 0.55 * sstep(0.0, 0.25, t))   # narrow root, so blades can stand close
    if shape == "broad":
        return math.sin(math.pi * t ** 0.75) ** 0.55
    if shape == "round":                                             # blunt, rounded tip: no spike on the outline
        return math.sin(math.pi * t ** 0.9) ** 0.5
    return math.sin(math.pi * t ** 0.85) ** 0.8                      # ovate


def leaf_mesh(L, W, cup, th, bend, twist, rings, shape="ovate"):
    """Local frame: x along the blade (0..L), y across, z the upper side. Ring = left rim, upper midrib, right rim,
    lower midrib; both midrib points on the same section, the upper th/2 above and the lower th/2 below the folded mid
    surface (rims cup x half-width higher than the midrib), so the skins share the rims and cannot cross. bend: the mid
    line drops (-) or rises (+) by bend x L x t^2; twist (radians) grows towards the tip. Returns V, F, t per vertex."""
    ts = np.linspace(0.07, 0.92, rings)
    V, T, rr = [], [], []
    for t in ts:
        hw = max(0.5 * W * outline(t, shape), 0.0015)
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
    if signed_volume(V, F) < 0:
        F = [(a, c, b) for a, b, c in F]
    return V, F, np.array(T)


def arch_blade(base, az, L, W, cup, th, e0, e1, p=1.6, twist=0.0, rings=8, shape="blade"):
    """A blade along an arched centre line in the vertical plane of heading az: its angle above the horizontal goes
    from e0 at the root to e1 at the tip (degrees) as t^p, so it stands, turns over and comes down. Each ring is
    square to the line, the same section as leaf_mesh (lens, matched skins). The bend is about the blade's width, where
    the section is a few millimetres thick against a radius of curvature of 15 cm or more, so the rings cannot cross."""
    dv = np.array([math.cos(az), math.sin(az), 0.0])
    side = np.array([-math.sin(az), math.cos(az), 0.0])
    n_s = 240
    s = np.linspace(0, 1, n_s + 1)
    phi = np.radians(e0 + (e1 - e0) * s ** p)
    dirs = np.cos(phi)[:, None] * dv + np.sin(phi)[:, None] * UP
    C = np.concatenate([np.zeros((1, 3)), np.cumsum((dirs[:-1] + dirs[1:]) / 2 * L / n_s, axis=0)])
    V, T, rr = [], [], []
    for t in np.linspace(0.05, 0.93, rings):
        k = min(int(t * n_s), n_s - 1)
        w = t * n_s - k
        pc = C[k] * (1 - w) + C[k + 1] * w
        tg = unit(dirs[k] * (1 - w) + dirs[k + 1] * w)
        nn = np.cross(tg, side)
        hw = max(0.5 * W * outline(t, shape), 0.0012)
        h = 0.5 * th * (0.55 + 0.45 * math.sin(math.pi * min(1.0, 0.1 + t)))
        c = cup * hw
        tw = twist * t
        ring = []
        for y, z in ((-hw, c), (0.0, h), (hw, c), (0.0, -h)):
            y2, z2 = y * math.cos(tw) - z * math.sin(tw), y * math.sin(tw) + z * math.cos(tw)
            ring.append(len(V))
            V.append(pc + y2 * side + z2 * nn)
            T.append(t)
        rr.append(ring)
    F = []
    for a, b in zip(rr[:-1], rr[1:]):
        for k in range(4):
            k1 = (k + 1) % 4
            F += [(a[k], a[k1], b[k1]), (a[k], b[k1], b[k])]
    tip = len(V)
    V.append(C[-1])
    T.append(1.0)
    for k in range(4):
        F.append((rr[-1][k], rr[-1][(k + 1) % 4], tip))
    bs = len(V)
    V.append(C[0] - dirs[0] * 0.004)
    T.append(0.0)
    for k in range(4):
        F.append((rr[0][(k + 1) % 4], rr[0][k], bs))
    V = np.array(V) + np.asarray(base)
    if signed_volume(V, F) < 0:
        F = [(a, c, b) for a, b, c in F]
    return V, F, np.array(T)


def place(V, base, d, n, roll):
    x, y, z = frame_from(d, n)
    y, z = rot_about(y, x, roll), rot_about(z, x, roll)
    return base + V[:, :1] * x + V[:, 1:2] * y + V[:, 2:3] * z


# ---------------------------------------------------------------- a piece: body + leaves with placement tests
class Piece:
    def __init__(self, name, box, budget, seed):
        self.name, self.box, self.budget = name, np.array(box), budget        # box: (xmin, xmax, ymin, ymax, zmax)
        self.rng = np.random.RandomState(SEED * 101 + seed)
        self.mounds, self.bodyV, self.bodyF = [], [], []
        self.leaves = []                    # dict V, F, T, kind, rnd, bvh, c, r
        self.log = {"tried": 0, "kept": 0, "refused_ground": 0, "refused_body": 0, "refused_base": 0,
                    "refused_box": 0, "refused_leaf": 0, "hidden_crossings_kept": 0}

    def add_mound(self, m, **kw):
        V, F = m.mesh(**kw)
        self.mounds.append(m)
        self.bodyV.append(V)
        self.bodyF.append(F)
        self.body_bvh = getattr(self, "body_bvh", []) + [BVHTree.FromPolygons(V.tolist(), [list(f) for f in F])]

    def H(self, xy):
        """Height of the body as triangulated (the mesh, not the smooth function it samples): a ray straight down
        onto each body, the highest hit, 0 off the bodies. All placement tests use this, so they hold for the
        exported mesh."""
        xy = np.atleast_2d(np.asarray(xy, np.float64))
        out = np.zeros(len(xy))
        down = Vector((0.0, 0.0, -1.0))
        for i, (x, y) in enumerate(xy):
            for bv in self.body_bvh:
                hit = bv.ray_cast(Vector((float(x), float(y), 5.0)), down)
                if hit[0] is not None and hit[0].z > out[i]:
                    out[i] = hit[0].z
        return out

    def tris(self):
        return sum(len(F) for F in self.bodyF) + sum(len(l["F"]) for l in self.leaves)

    def try_leaf(self, V, F, T, kind, rnd, above_from=0.35):
        self.log["tried"] += 1
        if V[:, 2].min() < 0.003:
            self.log["refused_ground"] += 1
            return False
        bx = self.box
        if V[:, 0].min() < bx[0] or V[:, 0].max() > bx[1] or V[:, 1].min() < bx[2] or V[:, 1].max() > bx[3] \
                or V[:, 2].max() > bx[4]:
            self.log["refused_box"] += 1
            return False
        base = V[-1]
        if base[2] > self.H(base[:2])[0] - 0.003:
            self.log["refused_base"] += 1
            return False
        sel = T >= above_from
        if (V[sel, 2] < self.H(V[sel, :2]) + 0.002).any():
            self.log["refused_body"] += 1
            return False
        bvh = BVHTree.FromPolygons([tuple(v) for v in V], F)
        c = V.mean(0)
        r = np.linalg.norm(V - c, axis=1).max()
        hidden = 0
        for o in self.leaves:
            if np.linalg.norm(o["c"] - c) > r + o["r"]:
                continue
            pairs = bvh.overlap(o["bvh"])
            for i, j in pairs:
                ci = V[list(F[i])].mean(0)
                cj = o["V"][list(o["F"][j])].mean(0)
                if ci[2] < self.H(ci[:2])[0] and cj[2] < self.H(cj[:2])[0]:
                    hidden += 1
                    continue
                self.log["refused_leaf"] += 1
                return False
        self.log["hidden_crossings_kept"] += hidden
        self.leaves.append({"V": V, "F": F, "T": T, "kind": kind, "rnd": rnd, "bvh": bvh, "c": c, "r": r})
        self.log["kept"] += 1
        return True

    def surface_leaf(self, xy, L, W, cup, th, bend, twist, rings, e_deg, head_jit, kind="leaf", shape="ovate",
                     sink=0.006, outward=None, world=False):
        """A leaf rooted at the body surface over xy, pointing downhill (or along outward), raised e_deg off the
        surface, its upper side to the surface normal. world=True: e_deg is the angle above the horizontal and the
        upper side faces the sky (for leaves that hang over the edge of the body)."""
        rng = self.rng
        p = np.array([xy[0], xy[1], self.H(xy)[0]])
        n = self.mounds[0].normal(xy)[0] if len(self.mounds) == 1 else self._normal(xy)
        g = np.array([n[0], n[1], 0.0])
        if outward is not None:
            g = np.array([outward[0], outward[1], 0.0])
        if np.linalg.norm(g) < 0.05:
            a = rng.uniform(0, 2 * math.pi)
            g = np.array([math.cos(a), math.sin(a), 0.0])
        g = rot_about(unit(g), UP, head_jit)
        e = math.radians(e_deg)
        if world:
            d = math.cos(e) * unit(g) + math.sin(e) * UP
            n = unit(UP - np.dot(UP, d) * d)
        else:
            dt = unit(g - np.dot(g, n) * n)
            d = math.cos(e) * dt + math.sin(e) * n
        V, F, T = leaf_mesh(L, W, cup, th, bend, twist, rings, shape)
        b = p - n * sink
        Vw = place(V, b, d, n, rng.uniform(-0.25, 0.25))
        return Vw, F, T

    def _normal(self, xy, e=0.004):
        xy = np.asarray(xy, np.float64)
        hx = (self.H(xy + [e, 0])[0] - self.H(xy - [e, 0])[0]) / (2 * e)
        hy = (self.H(xy + [0, e])[0] - self.H(xy - [0, e])[0]) / (2 * e)
        return unit([-hx, -hy, 1.0])

    def arrays(self):
        V, F, T, K, R = [], [], [], [], []
        n = 0
        for bv, bf in zip(self.bodyV, self.bodyF):
            V.append(bv)
            F += [tuple(i + n for i in f) for f in bf]
            T.append(np.zeros(len(bv)))
            K.append(np.zeros(len(bv)))
            R.append(np.full(len(bv), 0.5))
            n += len(bv)
        code = {"leaf": 1, "blade": 2, "broad": 3}
        for l in self.leaves:
            V.append(l["V"])
            F += [tuple(i + n for i in f) for f in l["F"]]
            T.append(l["T"])
            K.append(np.full(len(l["V"]), code[l["kind"]]))
            R.append(np.full(len(l["V"]), l["rnd"]))
            n += len(l["V"])
        return np.concatenate(V), F, np.concatenate(T), np.concatenate(K), np.concatenate(R)


def fill_surface(P, n_try, size, rings, e_range, edge_bias=0.0, cup=(0.15, 0.35), th=(0.005, 0.007),
                 bend=(-0.12, 0.15), wl=(0.48, 0.62), budget=None, kind="leaf", shape="ovate", ok_xy=None):
    """Random points over the piece's bodies; the bigger leaves on the higher ground."""
    rng = P.rng
    budget = budget or P.budget
    for _ in range(n_try):
        if P.tris() + 8 * rings + 8 > budget:
            break
        m = P.mounds[rng.randint(len(P.mounds))]
        a = rng.uniform(0, 2 * math.pi)
        u = rng.uniform(0, 1) ** (0.5 - 0.25 * edge_bias)
        k = int(round(a / (2 * math.pi) * len(m.R))) % len(m.R)
        xy = m.c + u * 0.93 * m.R[k] * np.array([math.cos(a), math.sin(a)])
        if ok_xy is not None and not ok_xy(xy):
            continue
        hfrac = P.H(xy)[0] / max(h[4] for h in m.humps)
        L = size[0] + (size[1] - size[0]) * (0.35 + 0.65 * hfrac) * rng.uniform(0.75, 1.0)
        for attempt in range(3):
            e = rng.uniform(*e_range) + 8 * attempt
            V, F, T = P.surface_leaf(xy, L, L * rng.uniform(*wl), rng.uniform(*cup), rng.uniform(*th),
                                     rng.uniform(*bend), rng.uniform(-0.18, 0.18), rings, e,
                                     rng.uniform(-0.7, 0.7), kind=kind, shape=shape)
            if P.try_leaf(V, F, T, kind, rng.uniform()):
                break


# ---------------------------------------------------------------- the three pieces
PIECES = []

def edge_ring(P, n_try, u_range, size, e_range, budget, rings=3, shape="round", wl=(0.55, 0.7), cup=(0.18, 0.32),
              bend=(-0.18, 0.0), th=(0.0035, 0.0045)):
    """Leaves rooted in the outer part of a body, heading outwards over its edge, at a small angle to the horizontal,
    so the rim of the body is covered by leaves and the outline is a row of rounded leaf ends, not the body."""
    rng = P.rng
    for _ in range(n_try):
        if P.tris() + 8 * rings + 8 > budget:
            break
        m = P.mounds[rng.randint(len(P.mounds))]
        a = rng.uniform(0, 2 * math.pi)
        k = int(round(a / (2 * math.pi) * len(m.R))) % len(m.R)
        xy = m.c + rng.uniform(*u_range) * m.R[k] * np.array([math.cos(a), math.sin(a)])
        L = rng.uniform(*size)
        for attempt in range(3):
            V, F, T = P.surface_leaf(xy, L, L * rng.uniform(*wl), rng.uniform(*cup), rng.uniform(*th),
                                     rng.uniform(*bend), rng.uniform(-0.15, 0.15), rings,
                                     rng.uniform(*e_range) + 6 * attempt, rng.uniform(-0.45, 0.45), shape=shape,
                                     outward=(math.cos(a), math.sin(a)), world=True, sink=0.008)
            if P.try_leaf(V, F, T, "leaf", rng.uniform(), above_from=0.3):
                break


def rosette(P, c, n, r0, size, e_range, bend, rings=3, shape="round", wl=(0.55, 0.7), cup=(0.25, 0.4), tries=6,
            th=0.004):
    """n leaves radiating from round a body centre c, each heading outwards at e_range above the horizontal, upper side
    to the sky: a small leaf cluster that hides its body."""
    rng = P.rng
    a0 = rng.uniform(0, 2 * math.pi)
    for i in range(n):
        base_a = a0 + 2 * math.pi * i / n
        for attempt in range(tries):
            a = base_a + rng.uniform(-0.25, 0.25)
            xy = np.asarray(c) + r0 * rng.uniform(0.6, 1.2) * np.array([math.cos(a), math.sin(a)])
            L = rng.uniform(*size) * (1 - 0.05 * attempt)
            V, F, T = P.surface_leaf(xy, L, L * rng.uniform(*wl), rng.uniform(*cup), th, rng.uniform(*bend),
                                     rng.uniform(-0.15, 0.15), rings, rng.uniform(*e_range) + 4 * attempt, 0.0,
                                     shape=shape, outward=(math.cos(a), math.sin(a)), world=True, sink=0.01)
            if P.try_leaf(V, F, T, "leaf", rng.uniform(), above_from=0.3):
                break


# Bank: two interlocking hummocks (the larger at the back left) and a low tail to the right; a wedge that falls away
# to the right and the front. The body is smaller than the piece: the edge leaves carry the outline out to the size.
bank = Piece("US001_Bank", (-0.575, 0.575, -0.325, 0.325, 0.32), 6400, 1)
bank.add_mound(Mound([(-0.16, 0.04, 0.325, 0.22, 0.255, 0.75), (0.19, -0.06, 0.262, 0.185, 0.185, 0.75),
                      (0.38, 0.03, 0.137, 0.10, 0.085, 0.8)], seed=21, lump=0.2, centre=(-0.02, 0.0)), az=40,
               rings=(0.2, 0.4, 0.58, 0.74, 0.87, 0.95, 1.0))
edge_ring(bank, 500, (0.93, 0.985), (0.06, 0.085), (-18, -4), 1200)    # low: out over the body's foot
edge_ring(bank, 500, (0.86, 0.95), (0.07, 0.095), (-8, 4), 2000)
edge_ring(bank, 500, (0.76, 0.88), (0.075, 0.11), (-2, 12), 2800)
for cx, cy, rx, ry, h, pw in bank.mounds[0].humps[:2]:   # cap each hummock's top, where the leaves part
    rosette(bank, (cx, cy), 5, 0.012, (0.07, 0.09), (26, 42), (-0.28, -0.12))
fill_surface(bank, 1100, (0.07, 0.105), 3, (6, 20), budget=5400, shape="round", wl=(0.55, 0.7), bend=(-0.2, 0.0),
             th=(0.0035, 0.0045))
fill_surface(bank, 1100, (0.05, 0.075), 3, (16, 34), budget=6400, shape="round", wl=(0.55, 0.7), bend=(-0.15, 0.05),
             th=(0.0035, 0.0045))
PIECES.append(bank)

# Fan: a small low body; arched tapered blades from round its centre, fanning wider left and right than front and
# back; broad folded leaves low round the base
fan = Piece("US001_Fan", (-0.31, 0.31, -0.24, 0.24, 0.33), 2700, 2)
fan.add_mound(Mound([(0.0, 0.0, 0.10, 0.085, 0.07, 0.55)], seed=31, lump=0.10, warp=0.01), az=20,
              rings=(0.3, 0.6, 0.85, 1.0))
frng = fan.rng


# blades: two staggered rings round the centre (inner ones stand taller), fanning wider left and right than front
# and back, each arching over and coming down; the roots go well into the body, where blades may meet unseen
n_blades = 18
for i in range(n_blades):
    base_az = 2 * math.pi * i / n_blades + frng.uniform(-0.10, 0.10)
    front_back = abs(math.sin(base_az))
    inner = i % 2 == 0
    for attempt in range(10):
        az = base_az + frng.uniform(-0.08, 0.08) * (1 + attempt)
        r0 = (0.03 if inner else 0.06) + frng.uniform(-0.004, 0.004)
        xy = fan.mounds[0].c + r0 * np.array([math.cos(az), math.sin(az)])
        b = np.array([xy[0], xy[1], fan.H(xy)[0] - 0.035])
        L = frng.uniform(0.40, 0.50) * (1 - 0.32 * front_back) * (1 - 0.03 * attempt)
        e0 = frng.uniform(80, 87) if inner else frng.uniform(64, 74)
        V, F, T = arch_blade(b, az, L, frng.uniform(0.026, 0.034), 0.22, 0.0045, e0, frng.uniform(-40, -12),
                             p=frng.uniform(1.4, 2.0), twist=frng.uniform(-0.3, 0.3), rings=8)
        if fan.try_leaf(V, F, T, "blade", frng.uniform(), above_from=0.2):
            break
# broad folded leaves low round the base, between the blades
for i in range(6):
    base_az = 2 * math.pi * (i + 0.5) / 6 + frng.uniform(-0.2, 0.2)
    for attempt in range(12):
        az = base_az + frng.uniform(-0.25, 0.25) * (1 + attempt * 0.5)
        xy = fan.mounds[0].c + frng.uniform(0.07, 0.085) * np.array([math.cos(az), math.sin(az)])
        L = frng.uniform(0.16, 0.21) * (1 - 0.03 * attempt)
        V, F, T = fan.surface_leaf(xy, L, L * frng.uniform(0.55, 0.65), frng.uniform(0.45, 0.6), 0.006,
                                   frng.uniform(-0.30, -0.15), frng.uniform(-0.2, 0.2), 5, frng.uniform(8, 20), 0.0,
                                   kind="broad", shape="broad", outward=(math.cos(az), math.sin(az)), world=True,
                                   sink=0.012)
        if fan.try_leaf(V, F, T, "broad", frng.uniform(), above_from=0.25):
            break
edge_ring(fan, 300, (0.7, 0.9), (0.06, 0.085), (4, 18), 2700)
PIECES.append(fan)

# Skirt: small leaf rosettes along a crescent open to the back (centre of the arc behind the piece), irregular sizes
# and gaps, grass tips standing out of them, satellite leaves low in the gaps
skirt = Piece("US001_Skirt", (-0.40, 0.40, -0.19, 0.19, 0.15), 2900, 3)
srng = skirt.rng
ARC_C, ARC_R = np.array([0.0, 0.25]), 0.36
CL = []
for az_deg, rx, ry, h in ((-157, 0.050, 0.042, 0.030), (-133, 0.040, 0.036, 0.024), (-109, 0.062, 0.050, 0.040),
                          (-84, 0.050, 0.042, 0.034), (-58, 0.058, 0.048, 0.038), (-31, 0.044, 0.038, 0.026)):
    a = math.radians(az_deg + srng.uniform(-4, 4))
    c = ARC_C + ARC_R * np.array([math.cos(a), math.sin(a)])
    CL.append((c, rx, ry, h))
    skirt.add_mound(Mound([(c[0], c[1], rx, ry, h, 0.6)], seed=41 + len(CL), lump=0.12, warp=0.008), az=16,
                    rings=(0.35, 0.7, 0.9, 1.0))
for c, rx, ry, h in CL:
    rosette(skirt, c, 6 if rx > 0.048 else 5, 0.35 * rx, (0.065, 0.095) if rx > 0.048 else (0.055, 0.08), (14, 30),
            (-0.35, -0.15))
for c, rx, ry, h in CL:                                  # soft grass tips, 2 to 4 per cluster
    for k in range(srng.randint(2, 5)):
        for attempt in range(6):
            a = srng.uniform(0, 2 * math.pi)
            xy = c + 0.3 * np.array([rx * math.cos(a), ry * math.sin(a)])
            b = np.array([xy[0], xy[1], skirt.H(xy)[0] - 0.012])
            V, F, T = arch_blade(b, a, srng.uniform(0.10, 0.15), srng.uniform(0.010, 0.015), 0.2, 0.003,
                                 srng.uniform(70, 82), srng.uniform(-5, 25), p=1.5, twist=srng.uniform(-0.3, 0.3),
                                 rings=5)
            if skirt.try_leaf(V, F, T, "blade", srng.uniform(), above_from=0.25):
                break
# satellite leaves: from the cluster edges, outwards and low, into the gaps along the arc
for _ in range(600):
    if skirt.tris() + 24 > skirt.budget:
        break
    c, rx, ry, h = CL[srng.randint(len(CL))]
    a = srng.uniform(0, 2 * math.pi)
    xy = c + 0.75 * np.array([rx * math.cos(a), ry * math.sin(a)])
    L = srng.uniform(0.05, 0.075)
    V, F, T = skirt.surface_leaf(xy, L, L * srng.uniform(0.55, 0.7), srng.uniform(0.15, 0.3), 0.0035,
                                 srng.uniform(-0.12, 0.05), srng.uniform(-0.2, 0.2), 3, srng.uniform(4, 16),
                                 srng.uniform(-0.6, 0.6), shape="round", outward=(math.cos(a), math.sin(a)),
                                 world=True, sink=0.006)
    skirt.try_leaf(V, F, T, "leaf", srng.uniform(), above_from=0.3)
PIECES.append(skirt)

# ---------------------------------------------------------------- grounded pivots: footprint centre on the ground
LOG = {}
DATA = {}
for P in PIECES:
    V, F, T, K, R = P.arrays()
    lo, hi = V.min(0), V.max(0)
    shift = np.array([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]])
    V = V + shift
    DATA[P.name] = (V, F, T, K, R)
    kinds = {}
    for l in P.leaves:
        kinds[l["kind"]] = kinds.get(l["kind"], 0) + 1
    LOG[P.name] = {"placement": P.log, "leaves_by_kind": kinds, "bodies": len(P.mounds),
                   "body_tris": sum(len(f) for f in P.bodyF), "tris": len(F),
                   "size_m": [round(float(s), 4) for s in (V.max(0) - V.min(0))],
                   "pivot_shift_m": [round(float(s), 4) for s in shift]}
    print("PIECE", P.name, LOG[P.name])
print("TOTAL_TRIS", sum(len(d[1]) for d in DATA.values()))

# ---------------------------------------------------------------- objects
root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
mat = bpy.data.materials.new("us001_understory")
mat.use_nodes = True
objs = []
for P in PIECES:
    V, F, T, K, R = DATA[P.name]
    me = bpy.data.meshes.new(P.name + "_mesh")
    me.from_pydata([tuple(map(float, v)) for v in V], [], F)
    me.materials.append(mat)
    ca = me.color_attributes.new("info", "FLOAT_COLOR", "POINT")
    for i in range(len(V)):
        ca.data[i].color = (float(T[i]), float(R[i]), float(K[i]) / 4.0 + 0.1, 1.0)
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

if PREVIEW:
    for i, o in enumerate(objs):
        o.location = (0.0, 0.0, 0.0)
    bpy.ops.object.select_all(action="DESELECT")
    for o in [root] + objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "us_preview.glb"), export_format="GLB", use_selection=True,
                              export_yup=True, export_cameras=False, export_lights=False, export_animations=False,
                              export_colors=False)
    json.dump({"pieces": LOG}, open(os.path.join(OUT, "us_preview_info.json"), "w"), indent=1)
    sys.exit(0)

# ---------------------------------------------------------------- bake (pieces moved apart, back to the origin after)
PAINT = 2048
APART = {"US001_Bank": (0.0, 0.0, 0.0), "US001_Fan": (3.0, 0.0, 0.0), "US001_Skirt": (6.0, 0.0, 0.0)}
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
    """Atlas texels whose centres fall inside two faces; numpy raster of the UVs (as ENV-007)."""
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


def new_img(name, size, float_buf=True, non_color=True):
    im = bpy.data.images.new(name, size, size, alpha=False, float_buffer=float_buf)
    if non_color:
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


def attr_info(nt):
    a = nt.nodes.new("ShaderNodeAttribute")
    a.name = "tmp_attr"
    a.attribute_name = "info"
    return a.outputs["Color"]


def obj_position(nt):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.name = "tmp_tc"
    return tc.outputs["Object"]


wbake.light_settings.distance = 0.03
ao = bake("AO", new_img("bake_ao", PAINT), samples=96)[..., 0]
wbake.light_settings.distance = 0.25
ao_big = bake("AO", new_img("bake_ao_big", PAINT), samples=96)[..., 0]
nobj = bake("NORMAL", new_img("bake_nobj", PAINT), normal_space="OBJECT", samples=1) * 2.0 - 1.0
info = emit_bake("bake_info", attr_info)
pos = emit_bake("bake_pos", obj_position)


def soften(a, n=2):
    for _ in range(n):
        p = np.pad(a, 1, mode="edge")
        a = sum(p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9.0
    return a


COV = info[..., 2] > 0.05
DIL = 10
ao, ao_big, nobj, info, pos = (dilate(x, COV, DIL) for x in (ao, ao_big, nobj, info, pos))
COVERAGE = round(float(COV.mean()), 4)
print("BAKE_COVERAGE", COVERAGE)


def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def lin(h):
    c = hexrgb(h)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


PAL = {"deep": "3A5530", "cool": "4A683E", "shade": "56632A", "mid": "85892E", "lit": "ADAC3E", "tip": "C4C855"}
DEEP, COOL, SHADE, MID, LIT, TIP = (lin(PAL[k]) for k in ("deep", "cool", "shade", "mid", "lit", "tip"))
t = info[..., 0]
rnd = info[..., 1]
kind = np.round((info[..., 2] - 0.1) * 4.0)
is_body = (kind < 0.5)[..., None]
is_blade = (np.abs(kind - 2) < 0.5)[..., None]
cav = np.clip(soften(ao, 1), 0, 1)
big = np.clip(soften(ao_big, 3), 0, 1)
up = np.clip(nobj[..., 2], 0, 1)
down = np.clip(-nobj[..., 2], 0, 1)
P = pos.reshape(-1, 3).astype(np.float32)
broad = vnoise(P, 3.0, 61).reshape(PAINT, PAINT)
# leaves: warm olive, each leaf a little lighter or darker, greener or more olive; darker towards its base
v = (0.86 + 0.28 * rnd)[..., None]
hue = sstep(0.2, 0.8, rnd)[..., None]
lf = (MID * (1 - 0.35 * hue) + lin("7A8C34") * 0.35 * hue) * v
lf = lf * (1 - 0.08 * sstep(-0.5, 0.5, broad)[..., None])
base_dark = (1 - sstep(0.0, 0.45, t))[..., None]
lf = lf * (1 - 0.30 * base_dark) + SHADE * 0.30 * base_dark
# open faces that look up and sit outside: lighter
open_ = (np.clip(0.25 + 0.85 * up, 0, 1) * big ** 1.2 * cav)[..., None]
lf = lf * (1 - 0.55 * open_) + LIT * 0.55 * open_
# sparse yellow-green tips: about a quarter of the leaves and half of the blades, only where they are open
tipsel = np.where(is_blade[..., 0], rnd < 0.55, rnd < 0.26)
tipw = (tipsel * sstep(0.62, 0.97, t) * np.clip(0.4 + 0.6 * up, 0, 1) * big)[..., None]
lf = lf * (1 - 0.75 * tipw) + TIP * 0.75 * tipw
lf = lf * (1 - 0.30 * down[..., None]) + SHADE * 0.30 * down[..., None] * 0.8
# body: cool deep green, a little lighter where it looks up into the open
ob = (up * big * cav)[..., None]
bd = DEEP * (1 - ob) + (COOL * 0.4 + lin("5E6E2C") * 0.6) * ob
col = np.where(is_body, bd, lf)
# soft local depth: between leaves and into the body, towards cool and deep green (never darker than DEEP)
deep = (1 - cav ** 1.15 * big ** 0.9)[..., None]
col = col * (1 - 0.50 * deep) + (COOL * 0.5 + DEEP * 0.5) * 0.50 * deep
col = np.maximum(col, DEEP * 0.92)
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
ROUGH, SPEC = 0.88, 0.18
b.inputs["Roughness"].default_value, b.inputs["Specular"].default_value, b.inputs["Metallic"].default_value = ROUGH, SPEC, 0.0
for im in list(bpy.data.images):
    if im is not img_p:
        bpy.data.images.remove(im)
scene.world = None
for o in objs:                                     # back to the origin: identity transforms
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

info_out = {"version": "US001", "seed": SEED, "pieces": LOG,
            "total_tris": sum(len(o.data.polygons) for o in objs),
            "paint_atlas_px": PAINT, "paint_coverage": COVERAGE, "uv_overlap_px_1024": UV_OVERLAP,
            "palette_srgb": PAL, "roughness": ROUGH, "specular": SPEC,
            "bake": {"ao_small_m": 0.03, "ao_large_m": 0.25, "samples": 96, "dilate_px": DIL,
                     "pieces_apart_for_bake_m": APART}}
json.dump(info_out, open(os.path.join(OUT, f"{BASE}_build_info.json"), "w"), indent=1)
print("DONE", info_out["total_tris"])
