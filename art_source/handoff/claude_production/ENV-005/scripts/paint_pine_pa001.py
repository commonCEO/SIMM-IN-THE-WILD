"""ENV-005 pine PA001 (Fable): one paint-only pass on the held P005 pine. Only the foliage albedo texels change.

What it does. It takes P005's own paint inputs (small AO, large AO, object normal z, position, pointiness, coverage,
bark mask), as dumped by p006_p005_paint_dump.py from the unchanged P005 builder, composes a new foliage colour from
them, and writes it into a copy of P005's delivered GLB by replacing the albedo PNG inside the binary chunk. Mesh
buffers, UVs, the normal map, the material factors and every bark texel are copied as they are. No Blender, no bake,
no light direction, no cast shadow, no projection of the reference, no emission.

  python3 paint_pine_pa001.py <p005_dump.npz> <pine_p005.glb> <out_dir> [rule.json]

<p005_dump.npz>: dbg.npz from `blender -t 1 -b --factory-startup -P p006_p005_paint_dump.py -- <scratch dir>`.
[rule.json]: optional overrides of RULE below (used while iterating; the defaults are PA001 as delivered).
Writes <out_dir>/pine_p005_pa001.glb, pine_p005_pa001_albedo.png and preservation_pa001.json. The check holds:
  control: P005's own rule recomposed from the dump against the held albedo (shows the dump is P005's paint);
  held:    position, normal, tangent, UV and index buffers of Crown and Trunk, the normal map bytes, the glTF JSON
           outside the buffer layout, every bark-mask texel and every texel the trunk's UV triangles touch, grown by
           three texels, compared between the held GLB and the PA001 GLB (exact equality). Those texels are never
           written: the bark mask of the dump misses a few texels at one island corner that a trunk triangle
           touches, so the trunk's own footprint is added to it;
  changed: which images differ and how many texels, by class (foliage coverage, its dilation ring, empty fill, bark).
Working aid: PA001_VIEW=<mask name> also writes <out_dir>/view_<mask>.glb with that mask as a grey albedo (scratch
only, never part of the packet).

How the rule differs from the look study (p005_look_study.py, passes 5 and 6):
  - the frond-end term is a distance in metres from the crown's outer edge, measured per direction and height, in
    place of a share of one radius per height. A 0.5 m frond of the top tier and a 1.8 m frond of the lowest tier
    get a lit end of the same length, and a short bough between two long ones gets its own;
  - the body and the gap colour are turned towards blue-green;
  - the lit fringe is one soft ramp along each frond, green turning to yellow-green towards the end; the small AO
    term that outlines the fingers is turned down (0.25 against 0.45 in pass 6);
  - the lowest tier's underside is darkened by height as well as by its facing, because nothing shades it in the
    large AO bake (the bake has no ground).
"""
import hashlib, io, json, os, struct, sys
import numpy as np
from PIL import Image, ImageDraw

DUMP, HELD, OUT = sys.argv[1:4]
RULE = {
    # colours (sRGB hex)
    "BODY": "143A31",        # frond body: deep blue-green (P005 2A6150, look study 1B3E2A)
    "DEEP": "081C1B",        # tier gaps and undersides (P005 0B2A27, look study 0B1E14)
    "FACE": "235740",        # open upper faces of each tier: a small lift
    "LIGHT": "47885A",       # lit fringe where the light is partial: green
    "LIGHT_HI": "90BA62",    # lit fringe where it is full: yellow-green
    "hi": [0.36, 0.88],      # light amount over which LIGHT turns into LIGHT_HI
    # body
    "patch": [0.94, 0.10],   # broad tint drift, as P005
    "k_cav": 0.25,           # small AO (0.10 m) towards DEEP. Low on purpose: this term draws the finger outlines
    "k_big": 0.92,           # large AO (0.90 m) towards DEEP: the tier gaps
    "k_down": 0.78,          # down-facing towards DEEP
    "k_low": 0.55,           # extra towards DEEP under the lowest tier (down-facing or inner, below low_z)
    "low_z": [1.55, 1.15],   # height range of that term, full at the lower value
    # light
    "k_face": 0.32,          # FACE on open upper faces
    "open": [0.58, 0.94],    # large AO range read as open to the sky: the part of a tier the tier above leaves bare
    "up_pow": 1.2,
    "end_m": [0.48, 0.07],   # metres in from the frond end over which the fringe light rises (none to full)
    "tip_m": [0.22, 0.02],   # metres in from the frond end read as the end itself (outward faces included)
    "k_fringe": 0.84,        # light on the upper outer fringe
    "k_tip": 0.60,           # light on frond ends that do not face down
    # wide crest term (softened pointiness): sets how much of the light is LIGHT_HI. It adds no light or dark
    # outside the lit area. k_groove would also take light out of the grooves between fingers; it is 0 in PA001
    # because it raised the finger-size contrast, which is already above the reference's.
    "k_groove": 0.0,
    "k_crest": 0.30,         # LIGHT_HI removed in the grooves
    "crest": [0.502, 0.540],
    "crest_soft": 6,         # extra 3 x 3 passes on P005's pointiness (about 12 mm)
    # frond-end measure
    "env_az_bins": 72,       # 5 degree bins
    "env_z_bin": 0.05,
    "env_z_reach": 0.25,     # the longest frond within this height counts as the edge
    # atlas
    "dilate": 8,             # texels the paint is carried out from the foliage coverage, as P005's dilation
}
if len(sys.argv) > 4:
    RULE.update(json.load(open(sys.argv[4])))
R = RULE
SEED, LAT = 17, 64            # P005's seed and noise lattice, for the same tint drift
HEIGHT = 5.50                 # P005's height


# ---------------------------------------------------------------- helpers (as in build_pine_p005.py)
def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def lin(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def srgb8(a):
    a = np.clip(a, 0, 1)
    s = np.where(a <= 0.0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4) - 0.055)
    return np.round(s * 255).astype(np.uint8)


def soften(a, n=2):
    for _ in range(n):
        p = np.pad(a, 1, mode="edge")
        a = sum(p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9.0
    return a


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


def mix(a, b, t):
    t = t[..., None] if t.ndim == 2 else t
    return a * (1 - t) + b * t


# ---------------------------------------------------------------- P005's paint inputs
d = np.load(DUMP)
f32 = lambda k: d[k].astype(np.float32)
ao, ao_big, point, tip5, nz, pos = f32("ao"), f32("ao_big"), f32("point"), f32("tip"), f32("nz"), f32("pos")
cov, is_bark = d["cov"], d["is_bark"]
N = ao.shape[0]
cav, big = np.clip(ao, 0, 1) ** 1.3, np.clip(ao_big, 0, 1)
up, down = np.clip(nz, 0, 1), np.clip(-nz, 0, 1)
patch = fbm(pos.reshape(-1, 3), 2.5, 51, 2).reshape(N, N)
fol_cov = cov & ~is_bark


def compose_p005():
    """P005's foliage rule, copied from build_pine_p005.py, for the control."""
    BODY, TIPC = lin("2A6150"), lin("4C8C5C")
    RECESS, SUN, RIM = lin("0B2A27"), lin("6A9E57"), lin("A6C66C")
    convex = sstep(0.506, 0.56, point)
    fol = BODY * (1 - 0.45 * tip5[..., None]) + TIPC * 0.45 * tip5[..., None]
    fol = fol * (0.94 + 0.10 * sstep(-0.6, 0.6, patch)[..., None])
    fol = fol * (0.72 + 0.28 * cav[..., None])
    fol = fol * (1 - 0.65 * (1 - cav[..., None])) + RECESS * 0.65 * (1 - cav[..., None])
    fol = fol * (1 - 0.60 * (1 - big[..., None])) + RECESS * 0.60 * (1 - big[..., None]) * 0.9
    fol = fol * (1 - 0.30 * down[..., None]) + RECESS * 0.30 * down[..., None]
    lit = (np.clip(up * 1.25, 0, 1) ** 1.2 * big ** 0.8 * cav)[..., None]
    fol = fol * (1 - 0.50 * lit) + SUN * 0.50 * lit
    e = (convex * np.clip(0.15 + up, 0, 1) * big * cav)[..., None]
    fol = fol * (1 - 0.40 * e) + RIM * 0.40 * e
    return fol


def end_distance():
    """Metres from each texel out to the crown's outer edge in its own direction and height.
    The edge: 99th percentile of the foliage texels' radius in bins of azimuth and height, the largest value within
    one azimuth bin and env_z_reach of height, then smoothed. Bins with too few texels take the all-round value for
    their height. P005 used one straight cone and the look study one radius per height; neither gave a short bough
    or a short upper tier its own end."""
    na, dz, reach = R["env_az_bins"], R["env_z_bin"], R["env_z_reach"]
    x, y, z = (pos[..., k] for k in range(3))
    r, az = np.hypot(x, y), np.arctan2(y, x)
    zf, rf, af = z[fol_cov], r[fol_cov], az[fol_cov]
    nzb = int(np.ceil((HEIGHT + 0.10) / dz))
    ia = np.clip(((af + np.pi) / (2 * np.pi) * na).astype(int), 0, na - 1)
    ib = np.clip((zf / dz).astype(int), 0, nzb - 1)
    ring = np.zeros(nzb)
    for b in range(nzb):
        s = rf[ib == b]
        ring[b] = np.percentile(s, 99) if len(s) > 200 else 0.0
    tab = np.zeros((na, nzb))
    order = np.lexsort((rf, ib, ia))
    key = (ia * nzb + ib)[order]
    rs = rf[order]
    starts = np.r_[0, np.flatnonzero(np.diff(key)) + 1, len(key)]
    for s0, s1 in zip(starts[:-1], starts[1:]):
        if s1 - s0 >= 40:
            tab[key[s0] // nzb, key[s0] % nzb] = rs[s0 + int(0.99 * (s1 - s0 - 1))]
    w = int(round(reach / dz))
    pz = np.pad(tab, ((0, 0), (w, w)), mode="edge")
    tab = np.max([pz[:, k:k + nzb] for k in range(2 * w + 1)], axis=0)
    tab = np.max([np.roll(tab, k, axis=0) for k in (-1, 0, 1)], axis=0)
    pr = np.pad(ring, w, mode="edge")
    ring = np.array([pr[b:b + 2 * w + 1].max() for b in range(nzb)])
    tab = np.where(tab > 0, tab, ring[None, :])
    for _ in range(2):                                        # smooth: circular in azimuth, edge-padded in height
        t = (np.roll(tab, 1, 0) + tab + np.roll(tab, -1, 0)) / 3
        p = np.pad(t, ((0, 0), (1, 1)), mode="edge")
        tab = (p[:, :-2] + p[:, 1:-1] + p[:, 2:]) / 3
    tab = np.maximum(tab, 0.20)
    fa = (az + np.pi) / (2 * np.pi) * na - 0.5                # bilinear lookup, circular in azimuth
    fb = np.clip(z / dz - 0.5, 0, nzb - 1.001)
    a0, b0 = np.floor(fa).astype(int), np.floor(fb).astype(int)
    ta, tb = fa - a0, fb - b0
    a0, a1 = a0 % na, (a0 + 1) % na
    env = (tab[a0, b0] * (1 - ta) * (1 - tb) + tab[a1, b0] * ta * (1 - tb)
           + tab[a0, b0 + 1] * (1 - ta) * tb + tab[a1, b0 + 1] * ta * tb)
    return np.clip(env - r, 0, None), tab


def compose_pa001():
    BODY, DEEP, FACE, LIGHT, HI = (lin(R[k]) for k in ("BODY", "DEEP", "FACE", "LIGHT", "LIGHT_HI"))
    dist, _ = end_distance()
    z = pos[..., 2]
    fringe_in = sstep(R["end_m"][0], R["end_m"][1], dist)       # 0 far in on the frond, 1 at its end
    tip = sstep(R["tip_m"][0], R["tip_m"][1], dist)
    open_ = sstep(R["open"][0], R["open"][1], big)
    face = np.clip(up * 1.25, 0, 1) ** R["up_pow"] * open_ * cav
    crest = sstep(R["crest"][0], R["crest"][1], soften(point, R["crest_soft"]))
    finger = 1 - R["k_groove"] * (1 - crest)
    fringe = face * fringe_in
    ends = tip * sstep(-0.25, 0.45, nz) * cav * np.sqrt(big)
    low = sstep(R["low_z"][0], R["low_z"][1], z) * np.clip(down + (1 - fringe_in) * (1 - up), 0, 1)
    fol = BODY * (R["patch"][0] + R["patch"][1] * sstep(-0.6, 0.6, patch)[..., None])
    fol = mix(fol, DEEP, R["k_cav"] * (1 - cav))
    fol = mix(fol, DEEP, R["k_big"] * (1 - big))
    fol = mix(fol, DEEP, R["k_down"] * down)
    fol = mix(fol, DEEP, R["k_low"] * low)
    fol = mix(fol, FACE, R["k_face"] * face)
    light = np.clip(R["k_fringe"] * fringe + R["k_tip"] * ends * (1 - fringe), 0, 1) * finger
    hi = sstep(R["hi"][0], R["hi"][1], light) * (1 - R["k_crest"] + R["k_crest"] * crest)
    fol = mix(fol, mix(LIGHT, HI, hi), light)
    masks = {"face": face, "fringe": fringe, "ends": ends, "tip": tip, "fringe_in": fringe_in, "light": light,
             "hi": hi * light, "crest": crest, "low": low, "open": open_, "dist": np.clip(dist / 0.8, 0, 1)}
    return fol, masks


# ---------------------------------------------------------------- GLB read, splice, compare
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def load(path):
    raw = open(path, "rb").read()
    cl = struct.unpack_from("<I", raw, 12)[0]
    return json.loads(raw[20:20 + cl]), raw[20 + cl + 8:]


def acc(j, b, i):
    a = j["accessors"][i]
    bv = j["bufferViews"][a["bufferView"]]
    n = NC[a["type"]]
    off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(b, np.dtype(CT[a["componentType"]]), a["count"] * n, off).reshape(a["count"], n)


def view_bytes(j, b, i):
    bv = j["bufferViews"][i]
    return b[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]


def image_index(j, name):
    return [k for k, im in enumerate(j["images"]) if im["name"] == name][0]


def splice(j, b, view, data):
    """Replace one buffer view's bytes; later views keep their bytes and move by the (4-aligned) size change."""
    j = json.loads(json.dumps(j))
    bv = j["bufferViews"][view]
    off, old = bv.get("byteOffset", 0), bv["byteLength"]
    old_span = (old + 3) // 4 * 4 if off + (old + 3) // 4 * 4 <= len(b) else len(b) - off
    new_span = (len(data) + 3) // 4 * 4
    nb = b[:off] + data + b"\0" * (new_span - len(data)) + b[off + old_span:]
    bv["byteLength"] = len(data)
    for k, v in enumerate(j["bufferViews"]):
        if k != view and v.get("byteOffset", 0) > off:
            v["byteOffset"] += new_span - old_span
    nb += b"\0" * (-len(nb) % 4)
    j["buffers"][0]["byteLength"] = len(nb)
    return j, nb


def write_glb(path, j, b):
    js = json.dumps(j, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    with open(path, "wb") as fh:
        fh.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(b)))
        fh.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        fh.write(struct.pack("<II", len(b), 0x004E4942) + b)


def raster(uv, idx, n):
    """Texels whose centre lies in a UV triangle, plus one texel around (image rows top down, as the PNG)."""
    m = np.zeros((n, n), bool)
    t = uv[idx.reshape(-1, 3)] * n
    for a, b_, c in t:
        x0, x1 = max(0, int(min(a[0], b_[0], c[0]))), min(n - 1, int(max(a[0], b_[0], c[0])) + 1)
        y0, y1 = max(0, int(min(a[1], b_[1], c[1]))), min(n - 1, int(max(a[1], b_[1], c[1])) + 1)
        dd = (b_[1] - c[1]) * (a[0] - c[0]) + (c[0] - b_[0]) * (a[1] - c[1])
        if abs(dd) < 1e-12:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        l1 = ((b_[1] - c[1]) * (X - c[0]) + (c[0] - b_[0]) * (Y - c[1])) / dd
        l2 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / dd
        m[y0:y1 + 1, x0:x1 + 1] |= (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1)
    p = np.pad(m, 1)
    return sum(p[1 + dy:n + 1 + dy, 1 + dx:n + 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) > 0


def footprint(uv, idx, n, grow):
    """Texels any UV triangle touches (drawn at 4 n with fill and outline, then reduced), grown by `grow` texels.
    With grow 1 this is every texel a bilinear lookup on the surface can read."""
    k = 4
    big = Image.new("1", (n * k, n * k), 0)
    dr = ImageDraw.Draw(big)
    p = uv * (n * k)
    for a, b_, c in idx.reshape(-1, 3):
        dr.polygon([tuple(p[a]), tuple(p[b_]), tuple(p[c])], fill=1, outline=1)
    m = np.asarray(big, bool).reshape(n, k, n, k).any((1, 3))
    for _ in range(grow):
        q = np.pad(m, 1)
        m = sum(q[1 + dy:n + 1 + dy, 1 + dx:n + 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) > 0
    return m


def dilate_paint(a, cov, steps):
    """P005's dilation (each step: uncovered texels with a covered 4-neighbour take the mean of those neighbours),
    applied to the composed colour, without wrapping round the atlas edge."""
    a, cov = a.copy(), cov.copy()
    for _ in range(steps):
        pa, pc = np.pad(a * cov[..., None], ((1, 1), (1, 1), (0, 0))), np.pad(cov, 1).astype(np.float32)
        acc = pa[2:, 1:-1] + pa[:-2, 1:-1] + pa[1:-1, 2:] + pa[1:-1, :-2]
        w = pc[2:, 1:-1] + pc[:-2, 1:-1] + pc[1:-1, 2:] + pc[1:-1, :-2]
        new = (~cov) & (w > 0)
        a[new] = acc[new] / w[new][:, None]
        cov = cov | new
    return a, cov


def png_bytes(arr):
    buf = io.BytesIO()
    Image.fromarray(arr, "RGB").save(buf, "PNG", optimize=False, compress_level=6)
    return buf.getvalue()


sha = lambda b: hashlib.sha256(b).hexdigest()

# ---------------------------------------------------------------- compose, write, check
os.makedirs(OUT, exist_ok=True)
jh, bh = load(HELD)
ia = image_index(jh, "pine_p005_albedo")
held_png = view_bytes(jh, bh, jh["images"][ia]["bufferView"])
held = np.asarray(Image.open(io.BytesIO(held_png)).convert("RGB"))
flip = lambda a: a[::-1]                                     # the dump is bottom row first, the PNG top row first
bark_png, folcov_png, cov_png = flip(is_bark), flip(fol_cov), flip(cov)

ctl = flip(srgb8(compose_p005())).astype(int) - held.astype(int)
ctl = np.abs(ctl)[folcov_png]
control = {"foliage_texels": int(folcov_png.sum()), "max_abs_levels": int(ctl.max()), "mean_abs_levels": round(float(ctl.mean()), 4),
           "share_exact": round(float((ctl.max(1) == 0).mean()), 4)}

fol, masks = compose_pa001()
trunk = [n for n in jh["nodes"] if n.get("name", "").endswith("_Trunk")][0]
pt = jh["meshes"][trunk["mesh"]]["primitives"][0]
t_uv = acc(jh, bh, pt["attributes"]["TEXCOORD_0"]).astype(np.float64)
t_idx = acc(jh, bh, pt["indices"]).ravel().astype(np.int64)
trunk_fp = footprint(t_uv, t_idx, N, 3)                      # every texel the trunk can read, and two more around
hold = bark_png | trunk_fp                                   # never written: P005's texels stay as they are
assert not (hold & folcov_png).any()                         # no foliage coverage texel is held back
# The rule is used on the covered texels only. Round them the composed colour itself is carried out by P005's
# dilation, and the rest of the atlas takes the mean foliage colour. P005 composed from dilated inputs that it had
# smoothed after the dilation, so its ring faded to its dark fill from about 4 texels out; with the new palette that
# fade would be a dark band round every island, which lower mip levels would mix into the island edges.
fol_png = flip(fol)
spread, reach = dilate_paint(fol_png, folcov_png, R["dilate"])
ring_png = reach & ~folcov_png & ~hold                       # the dilation ring round the foliage islands
far = ~reach & ~hold                                         # empty atlas beyond it
fill_lin = fol_png[folcov_png].mean(0)
new = np.where(hold[..., None], held, srgb8(spread))
new[far] = srgb8(fill_lin)                                   # empty fill: the mean foliage colour of this paint
new = np.ascontiguousarray(new)
data = png_bytes(new)
with open(os.path.join(OUT, "pine_p005_pa001_albedo.png"), "wb") as fh:
    fh.write(data)
js, bs = splice(jh, bh, jh["images"][ia]["bufferView"], data)
glb = os.path.join(OUT, "pine_p005_pa001.glb")
write_glb(glb, js, bs)

view = os.environ.get("PA001_VIEW")
if view:
    g = np.repeat((np.clip(flip(masks[view]), 0, 1) * 255).astype(np.uint8)[..., None], 3, 2)
    jv, bvw = splice(jh, bh, jh["images"][ia]["bufferView"], png_bytes(np.ascontiguousarray(g)))
    write_glb(os.path.join(OUT, f"view_{view}.glb"), jv, bvw)

jn, bn = load(glb)
heldchk = {}
for nh, nn in zip(jh["nodes"], jn["nodes"]):
    if "mesh" not in nh:
        continue
    ph, pn = jh["meshes"][nh["mesh"]]["primitives"][0], jn["meshes"][nn["mesh"]]["primitives"][0]
    r = {"triangles": int(jh["accessors"][ph["indices"]]["count"] // 3),
         "indices": bool(np.array_equal(acc(jh, bh, ph["indices"]), acc(jn, bn, pn["indices"])))}
    for k in sorted(ph["attributes"]):
        r[k] = bool(np.array_equal(acc(jh, bh, ph["attributes"][k]), acc(jn, bn, pn["attributes"][k])))
    heldchk[nh["name"]] = r
inorm = image_index(jh, "pine_p005_normal")
nh_png = view_bytes(jh, bh, jh["images"][inorm]["bufferView"])
nn_png = view_bytes(jn, bn, jn["images"][inorm]["bufferView"])
heldchk["normal_map_bytes_equal"] = nh_png == nn_png
heldchk["normal_map_png_sha256"] = {"p005": sha(nh_png), "pa001": sha(nn_png)}
got = np.asarray(Image.open(io.BytesIO(view_bytes(jn, bn, jn["images"][ia]["bufferView"]))).convert("RGB"))
tr = raster(t_uv, t_idx, N)
same = (got == held).all(-1)
heldchk["bark"] = {"trunk_uv_centre_test_plus_1": int(tr.sum()), "trunk_uv_texels_changed": int((tr & ~same).sum()),
                   "trunk_uv_footprint_grown_3": int(trunk_fp.sum()), "trunk_uv_footprint_changed": int((trunk_fp & ~same).sum()),
                   "bark_mask_texels": int(bark_png.sum()), "bark_mask_texels_changed": int((bark_png & ~same).sum()),
                   "held_texels": int(hold.sum()), "held_texels_changed": int((hold & ~same).sum()),
                   "held_texels_outside_bark_mask": int((hold & ~bark_png).sum())}
strip = lambda j: json.dumps({k: v for k, v in j.items() if k not in ("bufferViews", "buffers")}, sort_keys=True)
heldchk["gltf_json_equal_outside_buffer_layout"] = strip(jh) == strip(jn)
heldchk["materials_json_equal"] = json.dumps(jh["materials"], sort_keys=True) == json.dumps(jn["materials"], sort_keys=True)
heldchk["all_held"] = bool(all(all(v for v in heldchk[n["name"]].values()) for n in jh["nodes"] if "mesh" in n)
                           and heldchk["normal_map_bytes_equal"] and heldchk["bark"]["trunk_uv_texels_changed"] == 0
                           and heldchk["bark"]["bark_mask_texels_changed"] == 0
                           and heldchk["bark"]["held_texels_changed"] == 0
                           and heldchk["gltf_json_equal_outside_buffer_layout"])

classes = {"foliage_coverage": folcov_png, "foliage_dilation_ring": ring_png, "empty_fill": far,
           "held_bark_mask_and_trunk_footprint": hold}
assert sum(int(m.sum()) for m in classes.values()) == N * N and not np.any(sum(m.astype(int) for m in classes.values()) != 1)
changed = {"images": {"pine_p005_albedo": {"changed": True, "png_sha256": {"p005": sha(held_png), "pa001": sha(data)},
                                           "png_bytes": {"p005": len(held_png), "pa001": len(data)}},
                      "pine_p005_normal": {"changed": False}},
           "albedo_texels": {k: {"texels": int(m.sum()), "changed": int((m & ~same).sum())} for k, m in classes.items()},
           "albedo_texels_total": int(N * N), "albedo_texels_changed_total": int((~same).sum()),
           "dilation_texels": {"p005": 8, "pa001": R["dilate"]},
           "empty_fill_srgb": {"p005": "%02X%02X%02X" % tuple(int(v) for v in held[0, 0]),
                               "pa001": "%02X%02X%02X" % tuple(int(v) for v in srgb8(fill_lin))}}

lum = lambda a: (a.astype(float) / 255) @ np.array([0.2126, 0.7152, 0.0722])
q = (10, 25, 50, 75, 90, 97)
zt = flip(pos[..., 2])
tiers = [(1.0, 1.5), (1.5, 2.0), (2.0, 2.6), (2.6, 3.1), (3.1, 3.6), (3.6, 4.1), (4.1, 4.6), (4.6, 5.5)]
lt = flip(masks["light"])
by_height = []
for a, b in tiers:
    m = folcov_png & (zt >= a) & (zt < b)
    by_height.append({"z_m": [a, b], "foliage_texels": int(m.sum()),
                      "share_light_over_0.5": round(float((lt[m] > 0.5).mean()), 4),
                      "share_light_over_0.2": round(float((lt[m] > 0.2).mean()), 4),
                      "luma_p50_p90": {"p005": [round(float(v), 3) for v in np.percentile(lum(held[m]), (50, 90))],
                                       "pa001": [round(float(v), 3) for v in np.percentile(lum(got[m]), (50, 90))]}})
stats = {"albedo_luma_percentiles_foliage": {"percentiles": list(q),
                                             "p005": [round(float(v), 3) for v in np.percentile(lum(held[folcov_png]), q)],
                                             "pa001": [round(float(v), 3) for v in np.percentile(lum(got[folcov_png]), q)]},
         "mask_share_over_half_of_foliage_texels": {k: round(float((flip(m)[folcov_png] > 0.5).mean()), 4) for k, m in masks.items()},
         "by_height": by_height}
info = {"asset": "pine_p005_pa001.glb", "sha256": sha(open(glb, "rb").read()), "bytes": os.path.getsize(glb),
        "source": {"asset": "pine_p005.glb", "sha256": sha(open(HELD, "rb").read())},
        "rule": R, "control_p005_rule_from_dump_vs_held_albedo": control, "held": heldchk, "changed": changed, "stats": stats}
with open(os.path.join(OUT, "preservation_pa001.json"), "w") as fh:
    json.dump(info, fh, indent=1)
print(json.dumps({k: info[k] for k in ("sha256", "control_p005_rule_from_dump_vs_held_albedo", "held", "changed", "stats")}, indent=1))
if not heldchk["all_held"]:
    raise SystemExit("held check failed")
