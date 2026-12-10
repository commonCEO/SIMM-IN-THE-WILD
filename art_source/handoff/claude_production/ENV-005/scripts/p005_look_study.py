"""ENV-005 pine look study P005-LOOK (Fable): the held P005 with only its foliage albedo repainted.
Proposal evidence, not an asset revision. P005, its builder and its packet are not touched.

What it does. It takes P005's own paint inputs (small AO, large AO, object normal z, position, coverage, bark mask),
as dumped by p006_p005_paint_dump.py from the unchanged P005 builder, composes a new foliage colour from them with a
different paint rule, and writes it into a scratch copy of P005's delivered GLB by replacing the albedo PNG inside
the binary chunk. Mesh buffers, UVs, the normal map and every bark texel are copied as they are. No Blender.

  python3 p005_look_study.py <p005_dump.npz> <pine_p005.glb> <scratch_out_dir> [rule.json]

<p005_dump.npz>: dbg.npz from `blender -t 1 -b --factory-startup -P p006_p005_paint_dump.py -- <scratch dir>`.
[rule.json]: optional overrides of RULE below (used while iterating; the defaults are the study as reported).
Writes <scratch_out_dir>/pine_p005_look.glb, p005_look_albedo.png and p005_look_check.json. The check holds:
  control: P005's own rule recomposed from the dump against the held albedo (shows the dump is P005's paint);
  held:    position, normal, tangent, UV and index buffers of Crown and Trunk, the normal map bytes and every bark
           texel compared between the held GLB and the study GLB (exact equality).
The output directory must be a scratch directory. Nothing this script writes belongs in the repository.
"""
import io, json, os, struct, sys
import numpy as np
from PIL import Image

DUMP, HELD, OUT = sys.argv[1:4]
RULE = {
    # colours (sRGB hex)
    "BODY": "1B3E2A",        # frond body: deep blue-green (P005 2A6150)
    "DEEP": "0B1E14",        # gaps and tier undersides (P005 0B2A27)
    "FACE": "376842",        # open upper faces, a moderate lift (P005 mixed 6A9E57 at 0.50 over every upper face)
    "LIGHT": "4F8550",       # frond ends and the upper outer fringe of each tier: green where the light is partial
    "LIGHT_HI": "8FB864",    # and yellow-green where it is full (P005 tips 4C8C5C at 0.45)
    "hi": [0.45, 0.95],      # light amount over which LIGHT turns into LIGHT_HI
    # body
    "patch": [0.94, 0.10],   # broad tint drift, as P005
    "k_cav": 0.75,           # small AO towards DEEP (P005: gain 0.72 to 1, then 0.65 towards its recess colour)
    "k_big": 0.85,           # large AO towards DEEP (P005 0.60)
    "k_down": 0.70,          # down-facing towards DEEP (P005 0.30)
    # light
    "k_face": 0.60,          # FACE on open upper faces
    "open": [0.55, 0.92],    # large AO range read as open to the sky: the part of a tier the tier above does not cover
    "up_pow": 1.2,
    "k_fringe": 0.88,        # light on the upper outer fringe
    "fringe_tip": [0.22, 0.75],  # how far out on the frond the fringe starts, in the tip term below
    "k_tip": 0.65,           # light on frond ends that do not face down
    "tip": [0.58, 0.97],     # radius against the measured tier envelope read as a frond end
    # ridge rim (P005: A6C66C at 0.40 on pointiness 0.506 to 0.56, mixed over the whole crown): dropped.
    # In its place a wide crest term that only shifts the light's colour inside the lit area, and draws no light
    # or dark of its own: full LIGHT_HI on crests, less of it in the grooves between fingers.
    "k_crest": 0.6,
    "crest": [0.503, 0.545],
    "crest_soft": 6,         # extra 3 x 3 passes on P005's pointiness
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


def tier_envelope():
    """Outer radius of the crown by height, measured on the foliage texels: the 99th percentile of the radius in
    5 cm height bins, then the largest value within 0.35 m of height, then smoothed. A frond end sits near it; a
    frond body higher up on the same frond does not. P005 used one straight cone (1.80 m at 1.25 m to 0 at 5.5 m);
    its tip term is in the dump and is used here only for the control."""
    z, r = pos[..., 2][fol_cov], np.hypot(pos[..., 0], pos[..., 1])[fol_cov]
    edges = np.arange(0.0, HEIGHT + 0.10, 0.05)
    idx = np.clip(np.digitize(z, edges) - 1, 0, len(edges) - 2)
    prof = np.zeros(len(edges) - 1)
    for b in range(len(prof)):
        s = r[idx == b]
        prof[b] = np.percentile(s, 99) if len(s) > 200 else 0.0
    w = 7                                                     # 0.35 m
    pad = np.pad(prof, w, mode="edge")
    prof = np.array([pad[b:b + 2 * w + 1].max() for b in range(len(prof))])
    pad = np.pad(prof, 3, mode="edge")
    prof = np.convolve(pad, np.ones(7) / 7, mode="valid")
    return edges, np.maximum(prof, 0.20)


def compose_study():
    BODY, DEEP, FACE, LIGHT, HI = (lin(R[k]) for k in ("BODY", "DEEP", "FACE", "LIGHT", "LIGHT_HI"))
    edges, prof = tier_envelope()
    zc = np.clip(pos[..., 2], edges[0], edges[-1] - 1e-4)
    env = np.interp(zc, 0.5 * (edges[:-1] + edges[1:]), prof)
    tip = sstep(R["tip"][0], R["tip"][1], np.hypot(pos[..., 0], pos[..., 1]) / env)
    open_ = sstep(R["open"][0], R["open"][1], big)
    face = np.clip(up * 1.25, 0, 1) ** R["up_pow"] * open_ * cav
    fringe = face * sstep(R["fringe_tip"][0], R["fringe_tip"][1], tip)
    ends = tip * sstep(-0.25, 0.45, nz) * cav * np.sqrt(big)
    fol = BODY * (R["patch"][0] + R["patch"][1] * sstep(-0.6, 0.6, patch)[..., None])
    fol = mix(fol, DEEP, R["k_cav"] * (1 - cav))
    fol = mix(fol, DEEP, R["k_big"] * (1 - big))
    fol = mix(fol, DEEP, R["k_down"] * down)
    fol = mix(fol, FACE, R["k_face"] * face)
    light = np.clip(R["k_fringe"] * fringe + R["k_tip"] * ends * (1 - fringe), 0, 1)
    crest = sstep(R["crest"][0], R["crest"][1], soften(point, R["crest_soft"]))
    hi = sstep(R["hi"][0], R["hi"][1], light) * (1 - R["k_crest"] + R["k_crest"] * crest)
    fol = mix(fol, mix(LIGHT, HI, hi), light)
    masks = {"face": face, "fringe": fringe, "ends": ends, "tip": tip, "light": light}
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


# ---------------------------------------------------------------- compose, write, check
os.makedirs(OUT, exist_ok=True)
jh, bh = load(HELD)
ia = image_index(jh, "pine_p005_albedo")
held = np.asarray(Image.open(io.BytesIO(view_bytes(jh, bh, jh["images"][ia]["bufferView"]))).convert("RGB"))
flip = lambda a: a[::-1]                                     # the dump is bottom row first, the PNG top row first
bark_png, folcov_png = flip(is_bark), flip(fol_cov)

ctl = flip(srgb8(compose_p005())).astype(int) - held.astype(int)
ctl = np.abs(ctl)[folcov_png]
control = {"foliage_texels": int(folcov_png.sum()), "max_abs_levels": int(ctl.max()), "mean_abs_levels": round(float(ctl.mean()), 4),
           "share_exact": round(float((ctl.max(1) == 0).mean()), 4)}

fol, masks = compose_study()
far = ~flip(cov) & ~bark_png & (held == held[0, 0]).all(-1)  # atlas background beyond the 8-texel dilation
study = np.where(bark_png[..., None], held, flip(srgb8(fol)))
study[far] = srgb8(lin(R["BODY"]))                           # background: the body colour, not a rule result of empty inputs
buf = io.BytesIO()
Image.fromarray(study, "RGB").save(buf, "PNG")
Image.fromarray(study, "RGB").save(os.path.join(OUT, "p005_look_albedo.png"))
js, bs = splice(jh, bh, jh["images"][ia]["bufferView"], buf.getvalue())
glb = os.path.join(OUT, "pine_p005_look.glb")
write_glb(glb, js, bs)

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
heldchk["normal_map_bytes_equal"] = view_bytes(jh, bh, jh["images"][inorm]["bufferView"]) == view_bytes(jn, bn, jn["images"][inorm]["bufferView"])
new = np.asarray(Image.open(io.BytesIO(view_bytes(jn, bn, jn["images"][ia]["bufferView"]))).convert("RGB"))
trunk = [n for n in jh["nodes"] if n.get("name", "").endswith("_Trunk")][0]
pt = jh["meshes"][trunk["mesh"]]["primitives"][0]
tr = raster(acc(jh, bh, pt["attributes"]["TEXCOORD_0"]).astype(np.float64), acc(jh, bh, pt["indices"]).ravel().astype(np.int64), N)
same = (new == held).all(-1)
heldchk["bark"] = {"trunk_uv_texels_plus_1": int(tr.sum()), "trunk_uv_texels_changed": int((tr & ~same).sum()),
                   "bark_mask_texels": int(bark_png.sum()), "bark_mask_texels_changed": int((bark_png & ~same).sum()),
                   "trunk_uv_texels_outside_bark_mask": int((tr & ~bark_png).sum())}
heldchk["foliage_texels_changed"] = int((folcov_png & ~same).sum())
strip = lambda j: json.dumps({k: v for k, v in j.items() if k not in ("bufferViews", "buffers")}, sort_keys=True)
heldchk["gltf_json_equal_outside_buffer_layout"] = strip(jh) == strip(jn)
heldchk["all_held"] = bool(all(all(v for v in heldchk[n["name"]].values()) for n in jh["nodes"] if "mesh" in n)
                           and heldchk["normal_map_bytes_equal"] and heldchk["bark"]["trunk_uv_texels_changed"] == 0
                           and heldchk["bark"]["bark_mask_texels_changed"] == 0
                           and heldchk["bark"]["trunk_uv_texels_outside_bark_mask"] == 0
                           and heldchk["gltf_json_equal_outside_buffer_layout"])

lum = lambda a: (a.astype(float) / 255) @ np.array([0.2126, 0.7152, 0.0722])
q = (10, 25, 50, 75, 90, 97)
stats = {"albedo_luma_percentiles_foliage": {"percentiles": list(q),
                                             "p005": [round(float(v), 3) for v in np.percentile(lum(held[folcov_png]), q)],
                                             "study": [round(float(v), 3) for v in np.percentile(lum(new[folcov_png]), q)]},
         "mask_share_over_half_of_foliage_texels": {k: round(float((flip(m)[folcov_png] > 0.5).mean()), 4) for k, m in masks.items()},
         "atlas_background_texels_set_to_body": int(far.sum()), "atlas_texels": int(N * N)}
info = {"rule": R, "control_p005_rule_from_dump_vs_held_albedo": control, "held": heldchk, "stats": stats}
with open(os.path.join(OUT, "p005_look_check.json"), "w") as fh:
    json.dump(info, fh, indent=1)
print(json.dumps(info, indent=1))
if not heldchk["all_held"]:
    raise SystemExit("held check failed")
