"""ENV-006 mossy camp boulder R003 builder (Fable). Answers Codex b02102c (R003 queued after the pine tip gate) and
1bda273 (R003 current): one coherent refinement of R002, R001 and R002 kept unchanged, then stop for native review.

No original PC rock source is in the shared channel; authored from the approved reference (the boulder beside the
smith, right of the camp). REVIEW envelope kept from R002: about 1.0 m wide, 0.51 m high, 0.85 m deep; grounded centre
pivot, identity root, Godot Y-up, front +Z.

What changed from R002 (Codex E034: reads as a cut-off cone with a flat upper profile, a bare window enclosed by a moss
handle, a straight long moss tongue and separate foot beads):
  Stone: the three unequal masses (front-right A, lowest front-left B, highest back C) are rounded domes (superellipsoids
         centred below the ground), overlapping and joined with a wide blend, so the upper third is one asymmetric
         dome, peak towards the back, with no manufactured slot. Six unequal weathered planes sit on the lower sides
         and shoulders only; each is placed by finding the masses' surface at its own height and moving in a few
         centimetres, so none clips the upper outline.
  Moss:  one blanket. Its lower edge is a height that wanders in large lobes: lower over the back and right shoulder,
         down the creases, and down a broad uneven run (about 10 to 20 cm wide) between the two front stones into the
         front foot patch. The whole top is covered (no enclosed bare hole). The weathered planes are the stone
         windows: bare to unequal degrees, their tops overgrown. Three connected low foot patches (two front, one
         back-left) replace the five round clumps; they wrap the grounded chips, whose tops stay bare, and climb a
         few centimetres up the stone. No grass fuzz or speckle.
Method as R002: a signed distance field in numpy, meshed with surface nets (own implementation), decimated in Blender,
fitted to the envelope with a per-axis scale. Painted bake, recipe, colours and PBR as R002 (margin 0, dilation over
uncovered texels, paint style by nearest material ID); no light direction, no reference projection.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_rock_r003.py -- <out_dir> [seed]
    (-t 1: with more threads Blender's decimation can move a few stone vertices between runs, which changes the
    unwrap; single-threaded runs are byte-identical)
  blender -t 1 -b <out_dir>/rock_r003.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/rock_r003.glb
  ROCK_PREVIEW=1 ...: geometry only, writes rock_preview.glb (not a delivery).

Blender Z-up metres, pivot at the footprint centre on the ground, front towards -Y = Godot +Z:
  ENV006_Rock_R003            identity root empty
    ENV006_Rock_R003_Stone    stone masses and the small grounded stones          rock_stone
    ENV006_Rock_R003_Moss     moss blanket and foot patches                       rock_moss
Deterministic: same seed gives the same GLB.
"""
import bpy, bmesh, math, sys, os, json
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
SEED = int(argv[1]) if len(argv) > 1 else 11
os.makedirs(OUT, exist_ok=True)
NAME = "ENV006_Rock_R003"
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
# Three unequal masses read from the reference, now each a full rounded dome rather than a tapered box, so the upper
# third is round: the broad back mass C rises highest and carries the moss blanket, the front-right mass A is middle
# height with the broad lit stone face, the front-left mass B is lowest. They overlap heavily and join with a wide
# blend, so there is no manufactured slot between them; the union is one asymmetric dome, peak back and a little right.
#   (centre, radii, exponent (> 2: fuller shoulders), lean towards +x about y in degrees)
MASSES = [
    ((0.19, -0.13, -0.32), (0.40, 0.36, 0.78), 2.2, -6.0),    # A front-right
    ((-0.27, -0.10, -0.30), (0.34, 0.33, 0.64), 2.3, 8.0),    # B front-left, lowest
    ((0.02, 0.10, -0.40), (0.58, 0.42, 0.98), 2.1, -4.0),     # C back, highest, carries the blanket
]
JOIN_K = (0.050, 0.065)
# weathered stone planes on the unequal lower sides and shoulders: (mass, outward normal, height of the face centre,
# inset depth, edge round, how bare the moss leaves it). Each plane is placed by finding the masses' surface along the normal's horizontal
# direction at that height and moving it in by the depth, so the face is a broad flat cut of that size on the dome's
# side; none sits high enough to clip the upper outline, and sizes, slopes and heights differ.
PLANES = [
    (0, (0.30, -1.0, 0.40), 0.16, 0.048, 0.016, 2.6),    # A: the broad lit front face, sloping up, bare
    (0, (1.0, -0.30, 0.20), 0.14, 0.040, 0.016, 1.5),    # A: right shoulder face, a broken window
    (1, (-0.45, -1.0, 0.35), 0.11, 0.042, 0.014, 2.6),   # B: front face, bare
    (1, (-1.0, -0.20, 0.15), 0.09, 0.030, 0.012, 2.0),   # B: left side, small, mostly bare
    (2, (-1.0, 0.55, 0.25), 0.16, 0.045, 0.018, 1.4),    # C: back-left lower face, broken window
    (2, (0.65, 1.0, 0.10), 0.10, 0.030, 0.018, 0.7),     # C: back-right, low and narrow, mostly overgrown
]
PEBBLES = [((-0.38, -0.44, 0.015), (0.075, 0.058, 0.045), (0.30, -0.20, 1.0), 0.024),
           ((-0.06, -0.48, 0.008), (0.050, 0.060, 0.036), (-0.20, -0.30, 1.0), 0.016),
           ((0.40, -0.42, 0.012), (0.060, 0.050, 0.042), (0.40, -0.10, 1.0), 0.020),
           ((0.60, -0.08, 0.010), (0.045, 0.040, 0.034), (0.50, 0.10, 1.0), 0.016)]
# two front foot patches and one small back-left one: each a chain of low flattened blobs joined with a wide blend,
# so it reads as one irregular connected patch wrapping the grounded chips (chip tops stay bare)
PATCHES = [
    [((-0.47, -0.28, 0.0), (0.085, 0.090, 0.032)), ((-0.38, -0.40, 0.0), (0.100, 0.070, 0.035)),
     ((-0.25, -0.44, 0.0), (0.085, 0.060, 0.029)), ((-0.12, -0.45, 0.0), (0.080, 0.055, 0.029)),
     ((-0.03, -0.42, 0.0), (0.070, 0.060, 0.026))],
    [((0.30, -0.42, 0.0), (0.080, 0.060, 0.029)), ((0.44, -0.35, 0.0), (0.090, 0.075, 0.035)),
     ((0.55, -0.20, 0.0), (0.075, 0.085, 0.032)), ((0.60, -0.05, 0.0), (0.060, 0.075, 0.023))],
    [((-0.50, 0.22, 0.0), (0.075, 0.095, 0.029)), ((-0.42, 0.36, 0.0), (0.070, 0.070, 0.023))],
]
MASSES = [(c, tuple(r_ * rs.uniform(0.98, 1.02) for r_ in r), e, lean) for c, r, e, lean in MASSES]


def unit(v):
    v = np.asarray(v, np.float32)
    return v / np.linalg.norm(v)


def lean_y(p, c, deg):
    """Shear the mass's upper part sideways (a lean without moving its footprint)."""
    q = p - np.asarray(c, np.float32)
    q[:, 0] -= math.tan(math.radians(deg)) * np.maximum(q[:, 2], 0)
    return q


def mass(p, c, r, e, lean):
    q = lean_y(p, c, lean)
    return superellipsoid(q, (0, 0, 0), r, e)


def masses(p):
    d = mass(p, *MASSES[0])
    d = smin(d, mass(p, *MASSES[1]), JOIN_K[0])
    return smin(d, mass(p, *MASSES[2]), JOIN_K[1])


def plane_point(i):
    """Where plane i sits: the masses' surface along the normal's horizontal direction at the face height, moved in."""
    mi, n, zc, depth, k, _ = PLANES[i]
    n = unit(n)
    h = unit((n[0], n[1], 0.0))
    o = np.array([MASSES[mi][0][0], MASSES[mi][0][1], zc], np.float32)
    lo, hi = 0.0, 1.5
    for _ in range(40):
        t = 0.5 * (lo + hi)
        if masses((o + t * h)[None])[0] < 0:
            lo = t
        else:
            hi = t
    return o + lo * h - depth * n


PLANE_PTS = [plane_point(i) for i in range(len(PLANES))]


def pebbles(p):
    d = None
    for c, r, n, off in PEBBLES:
        e = ellipsoid(p, c, r)
        e = smax(e, (p - np.asarray(c, np.float32)) @ unit(n) - off, 0.012)
        d = e if d is None else np.minimum(d, e)
    return d


def plane_dist(p, i):
    """Signed distance to plane i (negative on the kept side) and its edge round."""
    n = unit(PLANES[i][1])
    return (p - PLANE_PTS[i]) @ n, PLANES[i][4]


def stone_main(p):
    p = p + 0.020 * np.stack([fbm(p, 2.5, 51, 2), fbm(p, 2.5, 53, 2), fbm(p, 2.5, 55, 2)], 1)   # no perfect domes
    d = masses(p)
    for i in range(len(PLANES)):
        pd, k = plane_dist(p, i)
        d = smax(d, pd, k)
    d = d + 0.008 * fbm(p, 3.0, 1, 2) + 0.0030 * fbm(p, 9.0, 2, 2) + 0.0010 * fbm(p, 24.0, 3, 2)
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


def pads(p):
    d = None
    for chain in PATCHES:
        dc = None
        for c, r in chain:
            e = ellipsoid(p, c, r)
            dc = e if dc is None else smin(dc, e, 0.060)        # one connected patch, not beads
        d = dc if d is None else np.minimum(d, dc)
    return d + 0.014 * fbm(p, 7.0, 61, 2) + 0.005 * fbm(p, 16.0, 63, 2)    # low soft lumps


def moss_fields(p):
    """Moss coverage m (> 0 inside) and thickness at points near the stone surface."""
    n = grad(stone, p)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
    back = np.clip((p[:, 1] + 0.05) / 0.30, -1, 1)                        # more towards the back
    # the blanket's lower edge is a height that wanders: large lobes, lower over the back and right shoulder, and
    # down the creases between masses (a short integrated run, not a strip to the foot); the top is always covered
    occ_w = np.clip((0.10 - stone(p + n * 0.10)) / 0.10, 0, 1)
    # the crease between the two front masses: a broad uneven run (about 13 to 23 cm wide before the fit) from the blanket down to
    # the front foot patch, wider at the foot, so the front reads as two bare stones with moss between them
    t = np.clip(p[:, 2] / 0.36, 0, 1)
    xc = -0.07 + 0.05 * t + 0.05 * fbm(p, 2.4, 76, 2)
    wc = 0.065 + 0.050 * (1 - t) + 0.045 * fbm(p, 5.0, 77, 2)
    seam = np.clip((wc - np.abs(p[:, 0] - xc)) / 0.06, 0, 1) * sstep(0.0, -0.20, p[:, 1])
    side = np.maximum(np.clip(back, 0, 1), np.clip((p[:, 0] - 0.22) / 0.25, 0, 1))
    zthr = (0.27 - 0.30 * fbm(p, 1.7, 33, 2) - 0.10 * fbm(p, 4.5, 34, 2)
            - 0.20 * occ_w - 0.45 * seam - 0.22 * side - 0.06 * fbm(p * np.array([1.0, 1.0, 0.4], np.float32), 3.0, 31, 2))
    m = (p[:, 2] - np.maximum(zthr, 0.07 - 0.04 * side - 0.07 * seam)) / 0.05 + 0.8 * (n[:, 2] - 0.4) + 0.5 * fbm(p, 7.0, 23, 2)
    # stone windows: the weathered faces stay bare except where the blanket is thick enough to overgrow their top
    for i in range(len(PLANES)):
        pd, _ = plane_dist(p, i)
        over = sstep(PLANES[i][2] + 0.03, PLANES[i][2] + 0.16, p[:, 2])        # the blanket overgrows its top
        m = m - (PLANES[i][5] * (0.75 + 0.8 * fbm(p, 4.0, 71 + i, 2)) * sstep(-0.030, -0.006, pd) * (1 - over)
                 * (1 - seam))
    # the foot patches climb a few centimetres up the stone where they touch it
    m = np.maximum(m, 1.2 * np.clip((0.035 - pads(p)) / 0.035, 0, 1) * (1 - sstep(0.04, 0.10, p[:, 2])) - 0.2)
    m = m - 6.0 * np.clip((0.05 - pebbles(p)) / 0.05, 0, 1)                # small stones' tops stay bare
    th = (0.003 + 0.022 * sstep(0.0, 3.0, m)                               # thin over a wide edge band, no slab lip
          + 0.012 * np.clip(fbm(p, 9.0, 29, 2) + 0.10, 0, 1) * sstep(0.5, 2.5, m))      # soft clumps, a few cm
    return m, th


def moss(p, s=None):
    s = stone(p) if s is None else s
    m, th = moss_fields(p)
    d = smax(s - th, -m * 0.04, 0.008)
    d = np.maximum(d, -(s + 0.005))
    d = smin(d, np.maximum(pads(p), -(s + 0.005)), 0.025)                # foot patches join the shell softly
    return np.maximum(d, -p[:, 2])


# ---------------------------------------------------------------- surface nets (numpy)
X0 = np.array([-0.66, -0.60, -0.02], np.float32)
X1 = np.array([0.66, 0.58, 0.72], np.float32)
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
img_n = new_img("rock_r003_normal", NPAINT, float_buf=False)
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
img_p = bpy.data.images.new("rock_r003_albedo", PAINT, PAINT, alpha=False)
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
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "rock_r003.glb"), export_format="GLB", use_selection=True,
                          export_apply=True, export_yup=True, export_cameras=False, export_lights=False,
                          export_animations=False, export_extras=False, export_materials="EXPORT",
                          export_texcoords=True, export_normals=True, export_tangents=True, export_colors=False,
                          export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "rock_r003.blend"), compress=True)

tri = lambda o: len(o.data.polygons)
pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
info = {"version": "R003", "seed": SEED,
        "parts": {o.name: {"tris": tri(o), "materials": [m.name for m in o.data.materials]} for o in objs},
        "total_tris": sum(tri(o) for o in objs),
        "bounds_blender": {"min": [round(c, 4) for c in mn], "max": [round(c, 4) for c in mx],
                           "size": [round(c, 4) for c in (mx - mn)]},
        "guide_m": {"width": GUIDE[0], "depth": GUIDE[1], "height": GUIDE[2]},
        "fit_scale_xyz": [round(float(s), 4) for s in SCALE],
        "field_grid_step_m": H,
        "paint_atlas_px": PAINT, "paint_coverage": COVERAGE, "uv_overlap_px_1024": UV_OVERLAP}
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, "rock_r003_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
