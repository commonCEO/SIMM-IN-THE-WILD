"""GS001, a clearing soil material: one seamless 2048 px tile that spans 2.0 m.

  python3 build_gs001.py <out_dir>

Writes gs001_basecolor.png (sRGB, 8 bit RGB), gs001_normal.png (tangent space, OpenGL +Y, 8 bit RGB),
gs001_roughness.png (linear, 8 bit grey), gs001_height.png (linear, 16 bit grey, an optional source input and not a
runtime displacement map) and gs001_build_info.json.

Everything is drawn by this script from seeded random numbers. No pixel of the approved reference or of any other
image is read. The palette below was picked by hand from measured mean colours of the reference's lit soil and the
light numbers Codex recorded for its native E020 light; see GS001_NOTES.md.

How the tile repeats: every field is periodic over the tile. The noise fields are white noise filtered in the
Fourier domain, which wraps by construction. Grains and cracks are stamped with wrapped pixel indices.

The parts, from large to small:
  broad      20 to 60 cm tone and height drift
  mid        6 to 20 cm soft tone drift and shallow dimples
  loam       2 to 8 cm darker, slightly raised, soft-edged patches with a faint crumb
  mineral    2 to 8 cm paler, slightly smoother, soft-edged patches
  scuffs     separate soft strokes 0.6 to 3 cm wide and about 10 cm long, in three directions, one direction per area
  grains     1.5 to 6 mm long, sparse, half buried, pale or dark
  cracks     a few short, shallow cracks
There is no noise layer over every pixel. The only relief finer than a centimetre is the crumb inside loam patches,
the grains and the cracks.

Units: 1 UV unit = 2.0 m, 1 texel = 2.0 / 2048 m = 0.9765625 mm. Image row 0 is the top of the image, v = 1.
"""
import hashlib
import json
import math
import os
import sys

import numpy as np
import PIL
from PIL import Image

N = 2048
TILE_M = 2.0
PX = TILE_M / N                                   # metres per texel
SEED = 61

# palette, sRGB hex
BASE = "CFB68C"                                   # mean tone: a restrained warm tan
WARM = "D3B584"                                   # broad drift towards ochre
COOL = "CBB896"                                   # broad drift towards a greyer loam
LOAM = "B79D77"                                   # loam patches
MINERAL = "DECBA6"                                # pale mineral patches
GRAIN_PALE = "E7DBC2"
GRAIN_DARK = "A48B69"
CRACK = "AB916B"

# strengths
K_BROAD_VALUE = 0.024                             # broad value drift, one standard deviation, as a share of the tone
K_MID_VALUE = 0.016                               # the same for the 6 to 20 cm drift
K_BROAD_HUE = 0.45                                # how far the broad drift goes towards WARM or COOL at 2 sigma
K_LOAM = 0.36
K_MINERAL = 0.32
K_SCUFF = 0.024                                   # value change at the middle of a scuff stroke
K_GRAIN_PALE = 0.42
K_GRAIN_DARK = 0.38
K_CRACK = 0.32
PATCH_EDGE = (1.20, 2.50)                         # the soft threshold of a patch, in standard deviations

# heights in metres
H_BROAD = 0.0008                                  # standard deviation
H_DIMPLE = 0.00030                                # standard deviation
H_LOAM = 0.0006                                   # a loam patch stands this far above the ground
H_LOAM_CRUMB = 0.00003                            # standard deviation of the crumb inside loam
H_MINERAL = -0.00015
H_SCUFF = 0.00004                                 # relief at the middle of a scuff stroke
H_GRAIN = 0.18                                    # a grain stands this share of its radius above the ground
H_CRACK_CORE = 0.00045
H_CRACK_SHOULDER = 0.00025

# roughness
R_BASE = 0.93
R_BROAD = 0.010
R_LOAM = 0.035
R_MINERAL = -0.045
R_GRAIN_PALE = -0.055
R_CRACK = 0.030
R_RANGE = (0.86, 0.975)

N_GRAIN = 3600
GRAIN_R_PX = (1.0, 3.0)                           # radius in texels before a 0.75 to 1 factor: 1.5 to 6 mm long
N_CRACK = 4
CRACK_LEN_M = (0.16, 0.42)
CRACK_HALF_PX = (1.6, 2.4)                        # half width in texels: 3.1 to 4.7 mm across
CRACK_SHOULDER = 3.5                              # the soft dip beside a crack, in half widths
SCUFF_DIRS = 3
SCUFF_ACROSS_M = (0.012, 0.060)                   # wavelengths across a stroke
SCUFF_ALONG_M = 0.10                              # a stroke's length
SCUFF_EDGE = (0.7, 1.9)                           # the soft threshold of a stroke, in standard deviations

FX = np.fft.fftfreq(N) * N
K = np.hypot(FX[None, :], FX[:, None])            # cycles per tile
LOGK = np.log(np.maximum(K, 1e-9))


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def band(stream, lo_m, hi_m, soft=0.25):
    """A periodic random field with wavelengths between lo_m and hi_m metres and a standard deviation of 1."""
    rng = np.random.default_rng([SEED, stream])
    spec = np.fft.fft2(rng.standard_normal((N, N)))
    k_lo, k_hi = TILE_M / hi_m, TILE_M / lo_m
    env = sstep(math.log(k_lo) - soft, math.log(k_lo), LOGK) * (1.0 - sstep(math.log(k_hi), math.log(k_hi) + soft, LOGK))
    env = env / np.maximum(K, 1e-9)               # equal power in every octave of the band
    env[0, 0] = 0.0
    f = np.fft.ifft2(spec * env).real
    return f / f.std()


def strokes(stream, theta):
    """A periodic field of soft strokes that run along the direction theta. Standard deviation 1."""
    rng = np.random.default_rng([SEED, stream])
    spec = np.fft.fft2(rng.standard_normal((N, N)))
    along = FX[None, :] * math.cos(theta) + FX[:, None] * math.sin(theta)
    across = np.abs(-FX[None, :] * math.sin(theta) + FX[:, None] * math.cos(theta))
    la = np.log(np.maximum(across, 1e-9))
    k_lo, k_hi = TILE_M / SCUFF_ACROSS_M[1], TILE_M / SCUFF_ACROSS_M[0]
    env = sstep(math.log(k_lo) - 0.25, math.log(k_lo), la) * (1.0 - sstep(math.log(k_hi), math.log(k_hi) + 0.25, la))
    env = env * np.exp(-0.5 * (along / (TILE_M / SCUFF_ALONG_M)) ** 2)
    env[0, 0] = 0.0
    f = np.fft.ifft2(spec * env).real
    return f / f.std()


def scuffs():
    """Separate soft strokes, lighter or darker, in SCUFF_DIRS directions. A place holds one direction at most:
    the one whose area field is clearly the highest there. Returns values between -1 and 1."""
    rng = np.random.default_rng([SEED, 40])
    start = rng.random() * math.pi
    areas = [band(41 + 2 * i, 0.30, 0.90) for i in range(SCUFF_DIRS)]
    total = np.zeros((N, N))
    for i in range(SCUFF_DIRS):
        theta = start + math.pi * i / SCUFF_DIRS + rng.uniform(-0.2, 0.2)
        rest = np.max([a for j, a in enumerate(areas) if j != i], axis=0)
        area = sstep(0.0, 0.6, areas[i] - rest) * sstep(-0.3, 0.7, areas[i])
        f = strokes(42 + 2 * i, theta)
        total += area * (sstep(*SCUFF_EDGE, f) - sstep(*SCUFF_EDGE, -f))      # only the crests and troughs
    return total


def lin(hexs):
    c = np.array([int(hexs[i:i + 2], 16) for i in (0, 2, 4)], float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def enc(c):
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-12) ** (1 / 2.4) - 0.055)


def mix(a, b, w):
    return a + (b - a) * w[..., None]


def window(cx, cy, half):
    xs = np.arange(int(math.floor(cx - half)), int(math.ceil(cx + half)) + 1)
    ys = np.arange(int(math.floor(cy - half)), int(math.ceil(cy + half)) + 1)
    return xs, ys, np.ix_(ys % N, xs % N)


def put_max(field, ix, val):
    field[ix] = np.maximum(field[ix], val)


def grains(density):
    """Sparse half-buried grains. Returns the pale mask, the dark mask and the height in metres."""
    rng = np.random.default_rng([SEED, 20])
    pale = np.zeros((N, N))
    dark = np.zeros((N, N))
    high = np.zeros((N, N))
    done = 0
    while done < N_GRAIN:
        cx, cy = rng.random(2) * N
        if rng.random() > 0.12 + 0.88 * density[int(cy) % N, int(cx) % N]:
            continue
        r = rng.uniform(*GRAIN_R_PX) * rng.uniform(0.75, 1.0)
        a, b = r, r * rng.uniform(0.65, 1.0)
        th = rng.random() * math.pi
        is_pale = rng.random() < 0.58
        level = rng.uniform(0.55, 1.0)
        xs, ys, ix = window(cx, cy, a + 1.5)
        dx, dy = xs[None, :] - cx, ys[:, None] - cy
        u = dx * math.cos(th) + dy * math.sin(th)
        v = -dx * math.sin(th) + dy * math.cos(th)
        d = np.sqrt((u / a) ** 2 + (v / b) ** 2)
        cover = np.clip((1.0 - d) * b + 0.5, 0.0, 1.0) * level        # about one texel of soft edge
        bump = np.clip(1.0 - d * d, 0.0, 1.0) ** 2 * H_GRAIN * (b * PX)
        put_max(pale if is_pale else dark, ix, cover)
        put_max(high, ix, bump)
        done += 1
    return pale, dark, high


def crack_walk(rng, start, heading, length_px):
    """Points every half texel along a crack made of short straight pieces with a turn at every joint."""
    pts = []
    p = np.array(start, float)
    left = length_px
    while left > 0:
        seg = min(left, rng.uniform(30, 80))                          # 3 to 8 cm
        n = max(2, int(seg / 0.5))
        d = np.array([math.cos(heading), math.sin(heading)])
        for i in range(n):
            pts.append(p + d * (seg * i / n))
        p = p + d * seg
        left -= seg
        heading += rng.normal(0.0, math.radians(28))
    return np.array(pts)


def cracks():
    """A few short hairline cracks. Returns the core and the shoulder, both 0 to 1."""
    rng = np.random.default_rng([SEED, 30])
    core = np.zeros((N, N))
    shoulder = np.zeros((N, N))
    lines = []
    for _ in range(N_CRACK):
        start = rng.random(2) * N
        heading = rng.random() * 2 * math.pi
        length = rng.uniform(*CRACK_LEN_M) / PX
        half = rng.uniform(*CRACK_HALF_PX)
        pts = crack_walk(rng, start, heading, length)
        lines.append((pts, half))
        if rng.random() < 0.6:                                        # one side branch
            j = int(rng.uniform(0.3, 0.7) * len(pts))
            away = pts[min(j + 4, len(pts) - 1)] - pts[j]
            side = math.atan2(away[1], away[0]) + rng.choice([-1, 1]) * math.radians(rng.uniform(35, 70))
            lines.append((crack_walk(rng, pts[j], side, length * rng.uniform(0.3, 0.5)), half * 0.8))
    for pts, half in lines:
        wobble = rng.uniform(0.0, 2 * math.pi, 2)
        for i, (cx, cy) in enumerate(pts):
            taper = math.sin(math.pi * (i + 0.5) / len(pts)) ** 0.5
            wide = 1.0 + 0.22 * math.sin(i * 0.045 + wobble[0]) + 0.14 * math.sin(i * 0.13 + wobble[1])
            w = 0.6 + (half * wide - 0.6) * taper
            ws = w * CRACK_SHOULDER
            xs, ys, ix = window(cx, cy, ws + 1)
            d = np.hypot(xs[None, :] - cx, ys[:, None] - cy)
            put_max(core, ix, np.clip(1.0 - d / w, 0.0, 1.0) * taper ** 0.5)
            put_max(shoulder, ix, sstep(0.0, 1.0, 1.0 - d / ws) * taper)
    return core, shoulder, len(lines)


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main(out):
    os.makedirs(out, exist_ok=True)
    broad_a = band(1, 0.20, 0.60)                 # value drift and height
    broad_b = band(2, 0.20, 0.60)                 # hue drift
    cluster = band(3, 0.25, 0.80)                 # where patches gather
    mid = band(4, 0.06, 0.20)                     # soft tone drift and dimples
    ragged = band(5, 0.008, 0.03)                 # frays the patch edges a little
    loam = sstep(*PATCH_EDGE, band(6, 0.04, 0.16) + 0.15 * ragged + 0.45 * cluster)
    mineral = sstep(*PATCH_EDGE, band(7, 0.04, 0.16) - 0.15 * ragged - 0.35 * cluster) * (1.0 - loam)
    crumb = band(8, 0.005, 0.020)
    scuff = scuffs()
    pale, dark, grain_h = grains(sstep(-0.8, 1.2, band(9, 0.10, 0.40)))
    core, shoulder, n_lines = cracks()
    crack = np.clip(0.85 * core ** 0.8 + 0.15 * shoulder, 0.0, 1.0)

    # base colour, composed in linear light
    hue = np.clip(broad_b / 2.0, -1.0, 1.0) * K_BROAD_HUE
    col = mix(np.broadcast_to(lin(BASE), (N, N, 3)), lin(WARM), np.clip(hue, 0, 1))
    col = mix(col, lin(COOL), np.clip(-hue, 0, 1))
    col = col * (1.0 + K_BROAD_VALUE * np.clip(broad_a, -2.5, 2.5) + K_MID_VALUE * np.clip(mid, -2.5, 2.5)
                 + K_SCUFF * scuff)[..., None]
    col = mix(col, lin(LOAM), loam * K_LOAM)
    col = mix(col, lin(MINERAL), mineral * K_MINERAL)
    col = mix(col, lin(GRAIN_DARK), dark * K_GRAIN_DARK)
    col = mix(col, lin(GRAIN_PALE), pale * K_GRAIN_PALE)
    col = mix(col, lin(CRACK), crack * K_CRACK)
    base8 = np.round(enc(col) * 255.0).astype(np.uint8)

    # height in metres
    h = (H_BROAD * broad_a + H_DIMPLE * mid + H_LOAM * loam + H_LOAM_CRUMB * crumb * loam + H_MINERAL * mineral
         + H_SCUFF * scuff + grain_h - H_CRACK_CORE * core - H_CRACK_SHOULDER * shoulder)
    h_lo, h_hi = float(h.min()), float(h.max())
    h16 = np.round((h - h_lo) / (h_hi - h_lo) * 65535.0).astype(np.uint16)

    # tangent-space normal, OpenGL convention: +X along u (image right), +Y along v (image up), +Z out of the ground
    dh_du = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) / (2.0 * PX)
    dh_dv = (np.roll(h, 1, axis=0) - np.roll(h, -1, axis=0)) / (2.0 * PX)      # v grows towards row 0
    nrm = np.stack([-dh_du, -dh_dv, np.ones_like(h)], -1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    nrm8 = np.round((nrm * 0.5 + 0.5) * 255.0).astype(np.uint8)

    # roughness, linear
    rough = (R_BASE + R_BROAD * np.clip(broad_a, -2.5, 2.5) + R_LOAM * loam + R_MINERAL * mineral
             + R_GRAIN_PALE * pale + R_CRACK * crack)
    rough = np.clip(rough, *R_RANGE)
    rough8 = np.round(rough * 255.0).astype(np.uint8)

    files = {}
    for name, arr, mode in (("gs001_basecolor.png", base8, "RGB"), ("gs001_normal.png", nrm8, "RGB"),
                            ("gs001_roughness.png", rough8, "L")):
        path = os.path.join(out, name)
        Image.fromarray(arr, mode).save(path, optimize=True)
        files[name] = {"sha256": sha(path), "bytes": os.path.getsize(path), "mode": mode}
    path = os.path.join(out, "gs001_height.png")
    Image.fromarray(h16).save(path, optimize=True)
    files["gs001_height.png"] = {"sha256": sha(path), "bytes": os.path.getsize(path), "mode": "I;16"}

    slope = np.degrees(np.arctan(np.hypot(dh_du, dh_dv)))
    info = {
        "name": "GS001 clearing soil",
        "size_px": N, "tile_span_m": TILE_M, "texel_m": PX, "seed": SEED,
        "python": sys.version.split()[0], "numpy": np.__version__, "pillow": PIL.__version__,
        "files": files,
        "height_m": {"black": h_lo, "white": h_hi, "range_mm": (h_hi - h_lo) * 1000.0},
        "slope_deg": {"median": float(np.median(slope)), "p90": float(np.percentile(slope, 90)),
                      "p99": float(np.percentile(slope, 99)), "max": float(slope.max())},
        "coverage": {"loam_over_half": float((loam > 0.5).mean()), "mineral_over_half": float((mineral > 0.5).mean()),
                     "grain_pale_over_half": float((pale > 0.5).mean()), "grain_dark_over_half": float((dark > 0.5).mean()),
                     "crack_core_over_half": float((core > 0.5).mean())},
        "counts": {"grains": N_GRAIN, "crack_lines": n_lines},
        "roughness": {"min": float(rough.min()), "mean": float(rough.mean()), "max": float(rough.max())},
        "palette_srgb": {"BASE": BASE, "WARM": WARM, "COOL": COOL, "LOAM": LOAM, "MINERAL": MINERAL,
                         "GRAIN_PALE": GRAIN_PALE, "GRAIN_DARK": GRAIN_DARK, "CRACK": CRACK},
        "strengths": {"K_BROAD_VALUE": K_BROAD_VALUE, "K_MID_VALUE": K_MID_VALUE, "K_BROAD_HUE": K_BROAD_HUE,
                      "K_LOAM": K_LOAM, "K_MINERAL": K_MINERAL, "K_SCUFF": K_SCUFF, "K_GRAIN_PALE": K_GRAIN_PALE,
                      "K_GRAIN_DARK": K_GRAIN_DARK, "K_CRACK": K_CRACK, "PATCH_EDGE": list(PATCH_EDGE)},
        "heights_m": {"H_BROAD": H_BROAD, "H_DIMPLE": H_DIMPLE, "H_LOAM": H_LOAM, "H_LOAM_CRUMB": H_LOAM_CRUMB,
                      "H_MINERAL": H_MINERAL, "H_SCUFF": H_SCUFF, "H_GRAIN_share_of_radius": H_GRAIN,
                      "H_CRACK_CORE": H_CRACK_CORE, "H_CRACK_SHOULDER": H_CRACK_SHOULDER},
        "roughness_terms": {"R_BASE": R_BASE, "R_BROAD": R_BROAD, "R_LOAM": R_LOAM, "R_MINERAL": R_MINERAL,
                            "R_GRAIN_PALE": R_GRAIN_PALE, "R_CRACK": R_CRACK, "R_RANGE": list(R_RANGE)},
        "shapes": {"N_GRAIN": N_GRAIN, "GRAIN_R_PX": list(GRAIN_R_PX), "N_CRACK": N_CRACK,
                   "CRACK_LEN_M": list(CRACK_LEN_M), "CRACK_HALF_PX": list(CRACK_HALF_PX),
                   "CRACK_SHOULDER": CRACK_SHOULDER, "SCUFF_DIRS": SCUFF_DIRS,
                   "SCUFF_ACROSS_M": list(SCUFF_ACROSS_M), "SCUFF_ALONG_M": SCUFF_ALONG_M,
                   "SCUFF_EDGE": list(SCUFF_EDGE)},
    }
    with open(os.path.join(out, "gs001_build_info.json"), "w") as f:
        json.dump(info, f, indent=1)
    print(json.dumps({k: info[k] for k in ("height_m", "slope_deg", "coverage", "roughness")}, indent=1))
    for name, rec in files.items():
        print(name, rec["bytes"], rec["sha256"])


if __name__ == "__main__":
    main(sys.argv[1])
