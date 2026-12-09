"""ENV-006 mossy camp boulder R002 builder (Fable). Answers Codex 703ee18 (R002 queued after P004) and 1c5b59a
(proceed with R002): one revised boulder, R001 kept unchanged, then stop for native review.

No original PC rock source is in the shared channel; authored from the approved reference (the boulder beside the
smith, right of the camp). REVIEW envelope from 703ee18 (the 0.65 m height guide released): about 1.0 m wide,
0.51 m high, 0.85 m deep; grounded centre pivot, identity root, Godot Y-up, front +Z.

What changed from R001 (codex E028: tall upright pair of smooth blocks under a large moss cap with a central green
waterfall, tiny bare chips, no foot integration):
  Stone: the same three unequal masses (front-right, lower front-left, back), now leaned back and tapered more
         under one low dome (height about half the width), with nine broad, subtly angular planes across the front,
         shoulders, sides and back, sloping rather than vertical, edges softly rounded. Four larger small stones
         moved out to the foot.
  Moss:  a real shell, about 4 to 38 mm thick and thin at its edge (no slab lip). The crown is lower and smaller and
         its edge breaks into unequal creeping lobes that follow up-facing shoulders and the creases between the
         masses. The front strip is split: a wavy tongue down the crease from the crown, a separate patch at the foot,
         broken between. Five low lumpy moss clumps sit on the ground at the foot, round and partly over the small
         stones; their tops stay bare. No grass fuzz or speckle.
Method as R001: a signed distance field in numpy, meshed with surface nets (own implementation), decimated in
Blender, fitted to the envelope with a per-axis scale. Painted bake as R001 (margin 0, dilation over uncovered texels,
paint style by nearest material ID), same paint recipe and colours; no light direction, no reference projection.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_rock_r002.py -- <out_dir> [seed]
    (-t 1: with more threads Blender's decimation can move a few stone vertices between runs, which changes the
    unwrap; single-threaded runs are byte-identical)
  blender -t 1 -b <out_dir>/rock_r002.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/rock_r002.glb
  ROCK_PREVIEW=1 ...: geometry only, writes rock_preview.glb (not a delivery).

Blender Z-up metres, pivot at the footprint centre on the ground, front towards -Y = Godot +Z:
  ENV006_Rock_R002            identity root empty
    ENV006_Rock_R002_Stone    stone masses and the small grounded stones          rock_stone
    ENV006_Rock_R002_Moss     moss shell and foot clumps                          rock_moss
Deterministic: same seed gives the same GLB.
"""
import bpy, bmesh, math, sys, os, json
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
SEED = int(argv[1]) if len(argv) > 1 else 11
os.makedirs(OUT, exist_ok=True)
NAME = "ENV006_Rock_R002"
PREVIEW = bool(os.environ.get("ROCK_PREVIEW"))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"

GUIDE = (1.00, 0.85, 0.51)          # REVIEW envelope from 703ee18: Blender x (width), y (depth), z (height)
H = 0.005                           # field grid step (m)
TRI_STONE, TRI_MOSS = 12000, 11000  # decimation targets

# ---------------------------------------------------------------- noise (numpy, seeded lattice)
LAT = 64
_lat = {}


def lattice(seed):
    if seed not in _lat:
        _lat[seed] = np.random.RandomState(1000 + SEED * 37 + seed).uniform(-1, 1, (LAT, LAT, LAT)).astype(np.float32)
    return _lat[seed]


def vnoise(p, freq, seed):
    """Smooth value noise in [-1, 1] at points p (N, 3), feature size about 1/freq metres."""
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
        s = s + a * vnoise(p, freq * (2.03 ** o), seed + 11 * o)
        tot += a
        a *= 0.5
    return s / tot


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def ellipsoid(p, c, r):
    q = (p - np.asarray(c, np.float32)) / np.asarray(r, np.float32)
    k0 = np.linalg.norm(q, axis=1)
    k1 = np.linalg.norm(q / np.asarray(r, np.float32), axis=1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def superellipsoid(p, c, r, e=2.4):
    """Fuller shoulders than an ellipsoid (exponent e > 2); approximate distance, refined by the projection."""
    r = np.asarray(r, np.float32)
    q = np.abs((p - np.asarray(c, np.float32)) / r)
    k0 = (q ** e).sum(1) ** (1.0 / e)
    k1 = np.linalg.norm(q / r, axis=1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def unit(v):
    v = np.asarray(v, np.float32)
    return v / np.linalg.norm(v)


def capsule(p, a, b, r):
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
    pa, ba = p - a, b - a
    h = np.clip((pa @ ba) / (ba @ ba), 0, 1)
    return np.linalg.norm(pa - h[:, None] * ba, axis=1) - r


# ---------------------------------------------------------------- shape
rs = np.random.RandomState(SEED)
# Three masses read from the reference: a big front-right mass with a broad lit front plane, a lower front-left block,
# and a back dome rising behind both that carries the moss blanket. Each is a tapered box with large rounded edges
# (broad soft planes), turned and leaned a little; the union keeps a soft crease where they meet.
#   (centre, half size, edge radius, (lean about x, turn about z) in degrees, taper)
MASSES = [
    ((0.20, -0.08, 0.14), (0.31, 0.30, 0.26), 0.10, (-15.0, -16.0), 0.45),   # A front-right, broad lit front plane
    ((-0.27, -0.10, 0.10), (0.26, 0.26, 0.20), 0.09, (-13.0, 24.0), 0.45),   # B front-left, lower
    ((-0.02, 0.13, 0.18), (0.40, 0.29, 0.30), 0.12, (9.0, 6.0), 0.45),       # C back, carries the moss
]
JOIN_K = (0.030, 0.040)
DOME = ((0.0, -0.02, -0.08), (0.60, 0.50, 0.60), 0.05)    # one low dome over all three masses
# broad, subtly angular stone planes (normal, fraction of the dome's support kept, edge round): front, shoulders,
# sides and back, sloping rather than vertical, so the masses read as weathered stone, not upright pills
CHIPS = [((0.35, -1.0, 0.45), 0.90, 0.012), ((0.55, -1.0, -0.05), 0.91, 0.010), ((-0.50, -1.0, 0.30), 0.89, 0.012),
         ((-0.25, -1.0, 0.85), 0.92, 0.016), ((-1.0, -0.35, 0.55), 0.89, 0.014), ((1.0, -0.15, 0.40), 0.90, 0.014),
         ((0.9, 0.6, 0.5), 0.91, 0.016), ((-0.7, 0.8, 0.45), 0.91, 0.016), ((0.3, -0.4, 1.0), 0.95, 0.020)]
GROOVES = []                       # the creases come from where the masses meet (JOIN_K)
PEBBLES = [((-0.38, -0.46, 0.015), (0.075, 0.058, 0.045), (0.30, -0.20, 1.0), 0.024),
           ((-0.04, -0.52, 0.008), (0.050, 0.060, 0.036), (-0.20, -0.30, 1.0), 0.016),
           ((0.40, -0.44, 0.012), (0.060, 0.050, 0.042), (0.40, -0.10, 1.0), 0.020),
           ((0.60, -0.10, 0.010), (0.045, 0.040, 0.034), (0.50, 0.10, 1.0), 0.016)]
# low moss pads on the ground at the foot, round and partly over the small stones (centre, radii)
PADS = [((-0.30, -0.46, 0.0), (0.075, 0.055, 0.045)), ((-0.18, -0.48, 0.0), (0.060, 0.045, 0.036)),
        ((0.06, -0.50, 0.0), (0.055, 0.045, 0.034)), ((0.42, -0.38, 0.0), (0.060, 0.050, 0.040)),
        ((-0.56, -0.16, 0.0), (0.050, 0.065, 0.036))]
MASSES = [(c, tuple(h_ * rs.uniform(0.98, 1.02) for h_ in hs), r, a, t) for c, hs, r, a, t in MASSES]


def rot(lean, turn):
    a, b = math.radians(lean), math.radians(turn)
    rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    rz = np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]])
    return (rz @ rx).astype(np.float32)


def mass(p, c, hs, r, ang, taper):
    q = (p - np.asarray(c, np.float32)) @ rot(*ang)          # world to local (row vectors: p @ R = R^T p)
    hs = np.asarray(hs, np.float32)
    q[:, :2] *= (1 + taper * np.clip(q[:, 2:3] / hs[2], -1, 1))   # narrower towards the top
    d = np.abs(q) - (hs - r)
    return np.linalg.norm(np.maximum(d, 0), axis=1) + np.minimum(d.max(1), 0) - r


def pebbles(p):
    d = None
    for c, r, n, off in PEBBLES:
        e = ellipsoid(p, c, r)
        e = smax(e, (p - np.asarray(c, np.float32)) @ unit(n) - off, 0.012)
        d = e if d is None else np.minimum(d, e)
    return d


def stone_main(p):
    p = p + 0.022 * np.stack([fbm(p, 2.5, 51, 2), fbm(p, 2.5, 53, 2), fbm(p, 2.5, 55, 2)], 1)   # no perfect boxes
    d = mass(p, *MASSES[0])
    d = smin(d, mass(p, *MASSES[1]), JOIN_K[0])
    d = smin(d, mass(p, *MASSES[2]), JOIN_K[1])
    d = smax(d, ellipsoid(p, DOME[0], DOME[1]), DOME[2])
    c0, r0 = np.asarray(DOME[0], np.float32), np.asarray(DOME[1], np.float32)
    for n, keep, k in CHIPS:
        n = unit(n)
        reach = float(np.sqrt(((r0 * n) ** 2).sum()))
        d = smax(d, (p - c0) @ n - keep * reach, k)
    for a, b, r, depth in GROOVES:
        d = smax(d, -(capsule(p, a, b, r) + (r - depth)), 0.6 * depth)
    d = d + 0.010 * fbm(p, 3.0, 1, 2) + 0.0035 * fbm(p, 9.0, 2, 2) + 0.0012 * fbm(p, 24.0, 3, 2)
    return d


def stone(p):
    d = np.minimum(stone_main(p), pebbles(p))
    return np.maximum(d, -p[:, 2])           # floor


def grad(fn, p, e=0.003):
    g = np.empty_like(p)
    for a in range(3):
        o = np.zeros(3, np.float32)
        o[a] = e
        g[:, a] = (fn(p + o) - fn(p - o)) / (2 * e)
    return g


def moss_fields(p):
    """Moss coverage m (> 0 inside) and thickness at points near the stone surface."""
    n = grad(stone, p)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
    occ = np.clip((0.06 - stone(p + n * 0.06)) / 0.06, 0, 1)              # concave valleys between the masses
    back = np.clip((p[:, 1] + 0.05) / 0.30, -1, 1)                        # a little more towards the back
    # crown: only the top of the dome, its edge broken into unequal lobes by two scales of noise
    crown = np.clip((p[:, 2] - 0.36 + 0.10 * fbm(p, 3.0, 33, 2) + 0.05 * fbm(p, 8.0, 34, 2)) / 0.07, -2.0, 1.2)
    # creeping lobes: follow up-facing shoulders and the creases between masses, stretched along the slope
    creep = fbm(p * np.array([1.0, 1.0, 0.45], np.float32), 3.0, 31, 2)
    # strip between the two front masses: wavy and broken, wider at the foot, not a straight waterfall
    t = np.clip(p[:, 2] / 0.40, 0, 1)
    xl = -0.20 + 0.24 * t + 0.045 * np.sin(11.0 * p[:, 2] + 1.3) + 0.035 * fbm(p, 4.0, 36, 2)   # diagonal, wavy
    wv = 0.050 + 0.070 * (1 - t) ** 2 + 0.035 * fbm(p, 6.0, 35, 2)
    valley = np.clip((wv - np.abs(p[:, 0] - xl)) / 0.03, -2.0, 1.0) * sstep(0.0, -0.15, p[:, 1])
    gap = np.maximum(sstep(0.12, 0.30, p[:, 2]), 1 - sstep(0.05, 0.12, p[:, 2]))   # a tongue from the crown and a
    valley = valley * gap * sstep(-0.35, 0.10, fbm(p, 5.0, 38, 2))         # patch at the foot, broken between
    m_top = (1.4 * (n[:, 2] - 0.55) + 1.0 * crown + 1.5 * occ + 0.25 * back
             + 0.45 * fbm(p, 3.5, 21) + 0.15 * fbm(p, 11.0, 23, 2)
             + 1.10 * creep * sstep(0.10, 0.36, p[:, 2]) * np.clip(n[:, 2] + 0.3, 0, 1))
    m_base = (1.2 * np.clip((0.06 - p[:, 2]) / 0.06, 0, 1) + 1.6 * fbm(p, 3.2, 25) - 1.35
              + 0.40 * fbm(p, 12.0, 27, 2))
    m_valley = 2.0 * valley + 0.40 * fbm(p, 9.0, 37, 2) - 0.30 + 0.6 * occ
    m = np.maximum(np.maximum(m_top, m_base), m_valley)
    m = m - 6.0 * np.clip((0.05 - pebbles(p)) / 0.05, 0, 1)                # small stones' tops stay bare
    th = (0.004 + 0.020 * sstep(0.0, 1.2, m)                               # thin at the edge, no slab lip
          + 0.014 * np.clip(fbm(p, 13.0, 29, 2) + 0.10, 0, 1) * sstep(0.0, 0.9, m))     # soft clumps, a few cm
    return m, th


def pads(p):
    d = None
    for c, r in PADS:
        e = ellipsoid(p, c, r) + 0.008 * fbm(p, 12.0, 61, 2) + 0.004 * fbm(p, 26.0, 63, 2)   # lumpy clumps
        d = e if d is None else smin(d, e, 0.02)
    return d


def moss(p, s=None):
    s = stone(p) if s is None else s
    m, th = moss_fields(p)
    d = smax(s - th, -m * 0.04, 0.008)
    d = np.maximum(d, -(s + 0.005))
    d = smin(d, np.maximum(pads(p), -(s + 0.005)), 0.020)                # foot pads join the shell softly
    return np.maximum(d, -p[:, 2])


# ---------------------------------------------------------------- surface nets (numpy)
X0 = np.array([-0.66, -0.60, -0.02], np.float32)
X1 = np.array([0.66, 0.56, 0.62], np.float32)
NG = np.round((X1 - X0) / H).astype(int) + 1
axes = [X0[a] + H * np.arange(NG[a], dtype=np.float32) for a in range(3)]
GP = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)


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
    verts = (S[has] / C[has][:, None]) * H + X0
    faces = vid[quads[..., 0], quads[..., 1], quads[..., 2]]
    verts = verts.astype(np.float32)
    for _ in range(2):                          # project onto the zero set (bounded step)
        f = fn(verts)
        g = grad(fn, verts)
        step = (f / np.maximum((g * g).sum(1), 1e-4))[:, None] * g
        nrm = np.linalg.norm(step, axis=1, keepdims=True)
        verts = verts - step * np.minimum(1, 0.7 * H / np.maximum(nrm, 1e-9))
    # orient every quad outwards (field gradient at the centroid)
    v = verts[faces]
    fnrm = np.cross(v[:, 2] - v[:, 0], v[:, 3] - v[:, 1])
    out = (fnrm * grad(fn, v.mean(1))).sum(1) < 0
    faces[out] = faces[out][:, ::-1]
    return verts, faces


def field_on_grid(fn):
    vals = np.empty(len(GP), np.float32)
    B = 400000
    for s in range(0, len(GP), B):
        vals[s:s + B] = fn(GP[s:s + B])
    return vals.reshape(tuple(NG))


Fs = field_on_grid(stone)
sv, sf = surface_nets(Fs, stone)
band = (np.abs(Fs.ravel()) < 0.06) | ((GP[:, 2] < 0.06) & (Fs.ravel() < 0.22))   # foot pads reach out
Fm = np.full(len(GP), 0.05, np.float32)
Fm[band] = np.concatenate([moss(GP[band][s:s + 300000]) for s in range(0, int(band.sum()), 300000)])
Fm = Fm.reshape(tuple(NG))
mv, mf = surface_nets(Fm, moss)
print("NETS", len(sv), len(sf), len(mv), len(mf))

# drop hidden faces: the stone's floor, the moss shell's inner side (inside the stone) and its floor
sf = sf[sv[sf][:, :, 2].max(1) > 0.0015]
c = mv[mf].mean(1)
mf = mf[(stone(c) > -0.0025) & (mv[mf][:, :, 2].max(1) > 0.0015)]

def keep_large(F, nv, min_faces):
    """Drop connected pieces smaller than min_faces (specks the moss edge noise leaves)."""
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
    big = set(u[cnt >= min_faces].tolist())
    keep = np.array([r in big for r in roots])
    print("PIECES", len(u), "kept", len(big))
    return F[keep]


sf = keep_large(sf, len(sv), 200)
mf = keep_large(mf, len(mv), 150)

# fit the guide: per-axis scale of the joined bounds, x/y about the footprint centre
allv = np.concatenate([sv, mv[np.unique(mf)]])
mn, mx = allv.min(0), allv.max(0)
ctr = np.array([(mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, 0.0], np.float32)
SCALE = np.array(GUIDE, np.float32) / (mx - np.array([mn[0], mn[1], 0.0], np.float32))
SCALE[2] = GUIDE[2] / mx[2]
print("FIT_SCALE", SCALE.round(4).tolist(), "RAW_SIZE", (mx - mn).round(4).tolist())
sv = (sv - ctr) * SCALE
mv = (mv - ctr) * SCALE


# ---------------------------------------------------------------- materials (flat source colours; the look is painted)
def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def lin(h):
    c = hexrgb(h)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def make_mat(name, col, bump_scale, bump_dist):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = tuple(lin(col)) + (1,)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = bump_scale
    nz.inputs["Detail"].default_value = 2.0
    nz.inputs["Roughness"].default_value = 0.45
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Distance"].default_value = bump_dist
    bp.inputs["Strength"].default_value = 1.0
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


MAT = {"stone": make_mat("rock_stone", "8F8D88", 9.0, 0.0015),     # very restrained relief
       "moss": make_mat("rock_moss", "7E9037", 34.0, 0.0040)}      # soft lumps of a few cm, no fuzz

# ---------------------------------------------------------------- build objects
root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
objs = []
for pname, V, F, mk, target in (("Stone", sv, sf, "stone", TRI_STONE), ("Moss", mv, mf, "moss", TRI_MOSS)):
    used = np.unique(F)
    remap = -np.ones(len(V), np.int64)
    remap[used] = np.arange(len(used))
    me = bpy.data.meshes.new(f"rock_{pname.lower()}")
    me.from_pydata([tuple(map(float, v)) for v in V[used]], [], [tuple(map(int, f)) for f in remap[F]])
    me.materials.append(MAT[mk])
    ob = bpy.data.objects.new(f"{NAME}_{pname}", me)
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
    dec = ob.modifiers.new("dec", "DECIMATE")
    dec.ratio = min(1.0, target / n0)
    dec.use_collapse_triangulate = True
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.ops.object.modifier_apply(modifier="dec")
    for p in me.polygons:
        p.use_smooth = True
    me.use_auto_smooth = True
    me.auto_smooth_angle = math.radians(75)
    for v in me.vertices:                    # grounded: nothing under the floor
        if v.co.z < 0.0:
            v.co.z = 0.0
    print("DECIMATE", pname, n0, "->", len(me.polygons))
    objs.append(ob)

for o in objs:                               # UVs per part, then one shared atlas
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(80), island_margin=0.0, area_weight=0.0, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")

if PREVIEW:
    bpy.ops.object.select_all(action="DESELECT")
    for o in [root] + objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "rock_preview.glb"), export_format="GLB", use_selection=True,
                              export_yup=True, export_cameras=False, export_lights=False, export_animations=False)
    print("PREVIEW_TRIS", {o.name: len(o.data.polygons) for o in objs})
    sys.exit(0)

# ---------------------------------------------------------------- painted bake (method of tent T002 / workbench W004)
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

bpy.ops.object.select_all(action="DESELECT")
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.pack_islands(rotate=True, margin=0.003)
bpy.ops.object.mode_set(mode="OBJECT")


def uv_overlap_px(objects, n=1024):
    """Atlas texels whose centres fall inside two faces (same part or different parts); numpy raster of the UVs."""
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
    """Grow covered texels into uncovered ones, one ring per step (mean of covered 4-neighbours)."""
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
    """Bake an emission built per material by build(node_tree, key) -> colour socket."""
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


MID = {"stone": 0.0, "moss": 0.5}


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


wbake.light_settings.distance = 0.05                     # small AO: grooves, moss lip, where masses meet
ao = bake("AO", new_img("bake_ao", PAINT), samples=128)[..., 0]
wbake.light_settings.distance = 0.30                     # large AO: valleys between masses, the foot
ao_big = bake("AO", new_img("bake_ao_big", PAINT), samples=96)[..., 0]
nobj = bake("NORMAL", new_img("bake_nobj", PAINT), normal_space="OBJECT", samples=1) * 2.0 - 1.0
img_n = new_img("rock_r002_normal", NPAINT, float_buf=False)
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
ao, ao_big, nobj, eh, pos = (dilate(x, COV, DIL) for x in (ao, ao_big, nobj, eh, pos))
nt_tan = dilate(nt_tan, COV, DIL)
img_n.pixels.foreach_set(np.concatenate([nt_tan, np.ones(nt_tan.shape[:2] + (1,))], axis=2).astype(np.float32).ravel())
img_n.update()
COVERAGE = round(float(COV.mean()), 4)
print("BAKE_COVERAGE", COVERAGE)
point, mid = soften(eh[..., 0], 3), eh[..., 2] - 0.25
KEYS = np.array(list(MID.values()))
near = KEYS[np.abs(mid[..., None] - KEYS).argmin(-1)]
is_moss = (near == MID["moss"])[..., None]
ao = soften(ao, 2)
ao_big = soften(ao_big, 4)
convex = sstep(0.506, 0.56, point)
up = np.clip(nobj[..., 2], 0, 1)
down = np.clip(-nobj[..., 2], 0, 1)
P = pos.reshape(-1, 3).astype(np.float32)
broad = fbm(P, 2.2, 41, 2).reshape(PAINT, PAINT)          # broad mineral variation, tens of centimetres
patch = fbm(P, 6.0, 43, 2).reshape(PAINT, PAINT)          # moss clump tint, about 15 cm
cav = np.clip(ao, 0, 1) ** 1.2
big = np.clip(ao_big, 0, 1)

# stone: muted warm/cool grey with broad variation, darker in cavities and where masses meet, light worn shoulders
WARM, COOL, CAVS, EDGE = lin("948F87"), lin("868B8F"), lin("55534F"), lin("B8B4AA")
w = sstep(-0.6, 0.6, broad)[..., None]
st = WARM * (1 - w) + COOL * w
st = st * (0.93 + 0.07 * up[..., None])
st = st * (1 - 0.55 * (1 - cav[..., None])) + CAVS * 0.55 * (1 - cav[..., None])
st = st * (0.70 + 0.30 * big[..., None])
st = st * (1 - 0.25 * down[..., None])
e = (convex * cav * big)[..., None]
st = st * (1 - 0.30 * e) + EDGE * 0.30 * e
# moss: muted mid green, lighter where it faces up and is open, deep green in recesses and under the lip
MMID, MLIT, MDEEP = lin("6E8133"), lin("8FA247"), lin("2E4219")
t = sstep(-0.5, 0.5, patch)[..., None]
ms = MMID * (0.80 + 0.35 * t)                                         # clump to clump value change
lit = (np.clip(up * 1.2, 0, 1) ** 1.3 * big * cav)[..., None]
ms = ms * (1 - 0.35 * lit) + MLIT * 0.35 * lit
ms = ms * (0.75 + 0.25 * up[..., None])                               # the lip and steep sides a little deeper
ms = ms * (1 - 0.65 * (1 - cav[..., None])) + MDEEP * 0.65 * (1 - cav[..., None])
ms = ms * (0.70 + 0.30 * big[..., None])
paint = np.where(is_moss, ms, st)
paint = np.clip(paint, 0, 1)
paint = np.where(paint <= 0.0031308, paint * 12.92, 1.055 * np.power(paint, 1 / 2.4) - 0.055)
img_p = bpy.data.images.new("rock_r002_albedo", PAINT, PAINT, alpha=False)
img_p.pixels.foreach_set(np.concatenate([paint, np.ones(paint.shape[:2] + (1,))], axis=2).astype(np.float32).ravel())
img_p.update()
img_p.pack()
img_n.pack()

PBR = {"stone": (0.88, 0.22, 0.0), "moss": (0.97, 0.08, 0.0)}     # roughness, specular, metallic: both matte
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
for im in list(bpy.data.images):
    if im not in (img_p, img_n):
        bpy.data.images.remove(im)
scene.world = None

bpy.ops.object.select_all(action="DESELECT")
for o in [root] + objs:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "rock_r002.glb"), export_format="GLB", use_selection=True,
                          export_apply=True, export_yup=True, export_cameras=False, export_lights=False,
                          export_animations=False, export_extras=False, export_materials="EXPORT",
                          export_texcoords=True, export_normals=True, export_tangents=True, export_colors=False,
                          export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "rock_r002.blend"), compress=True)

tri = lambda o: len(o.data.polygons)
pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
info = {"version": "R002", "seed": SEED,
        "parts": {o.name: {"tris": tri(o), "materials": [m.name for m in o.data.materials]} for o in objs},
        "total_tris": sum(tri(o) for o in objs),
        "bounds_blender": {"min": [round(c, 4) for c in mn], "max": [round(c, 4) for c in mx],
                           "size": [round(c, 4) for c in (mx - mn)]},
        "guide_m": {"width": GUIDE[0], "depth": GUIDE[1], "height": GUIDE[2]},
        "fit_scale_xyz": [round(float(s), 4) for s in SCALE],
        "field_grid_step_m": H,
        "paint_atlas_px": PAINT, "paint_coverage": COVERAGE, "uv_overlap_px_1024": UV_OVERLAP}
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, "rock_r002_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
