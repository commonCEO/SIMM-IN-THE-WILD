"""TU001, a short-turf underlay material: one seamless 2048 px tile that spans 2.0 m.

  python3 build_tu001.py <out_dir> [size_px]

Writes tu001_basecolor.png (sRGB, 8 bit RGB), tu001_normal.png (tangent space, OpenGL +Y, 8 bit RGB),
tu001_roughness.png (linear, 8 bit grey), tu001_height.png (linear, 16 bit grey, an optional source input and not a
runtime displacement map) and tu001_build_info.json. The optional size is for quick previews only: the texel stays
0.977 mm and the tile shrinks with the size. The packet is built at 2048.

Everything is drawn by this script from seeded random numbers. No pixel of the approved reference or of any other
image is read. The palette below was picked by hand; see TU001_NOTES.md.

What is drawn, from large to small:
  drift      20 to 50 cm, gentle: tone, hue, blade length
  patches    6 to 20 cm and 2 to 8 cm, subdued: lighter and deeper groups, yellower and cooler groups
  moss       8 to 30 cm zones, about an eighth of the tile: short round dabs in a cooler green, no warm tips
  clumps     about 2.5 cm: every blade belongs to the nearest clump centre and shares its tone, its lean and its
             vigour; a weak clump is thin and lets the infill show; weak clumps gather in 5 to 16 cm areas
  blades     strokes 3 to 12 mm long and 1.6 to 3.8 mm wide, deeper at the root, some with a warmer tip
  infill     the deeper olive ground between the blades, with a faint 4 to 12 mm mottle

How blades overlap: every blade has a height that rises from its root to its tip, on a base that depends on its
layer and on its clump. A blade is drawn only where it is higher than what is already there (a soft depth test), and
colour, height and roughness are written together. The base colour therefore shows the same blade that the height
and the normal describe.

How the tile repeats: every field is periodic over the tile. The noise fields are white noise filtered in the
Fourier domain, which wraps by construction. Clump centres sit on a wrapped grid, and blades are written with
wrapped texel indices.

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

N = int(sys.argv[2]) if len(sys.argv) > 2 else 2048
PX = 2.0 / 2048                                   # metres per texel, fixed
TILE_M = N * PX
SEED = 83
F32 = np.float32

# palette, sRGB hex
BODY = "848E44"                                   # the blades' mean: a subdued yellow-olive
WARM = "8A8C43"                                   # drift and groups towards a yellower olive
COOL = "71843F"                                   # drift and groups towards a cooler green
DEEP = "596D38"                                   # infill between the blades and the blades' roots: deeper, cooler
MOSS = "6C803E"                                   # moss dabs
TIP = "A3A052"                                    # the warmer tip that some blades carry

# colour strengths
K_DRIFT_VALUE = 0.022                             # 20 to 50 cm value drift, one standard deviation, share of the tone
K_PATCH_VALUE = 0.065                             # 6 to 20 cm
K_GROUP_VALUE = 0.055                             # 2 to 8 cm
K_DRIFT_HUE = 0.30                                # how far the 20 to 50 cm drift goes towards WARM or COOL at 2 sigma
K_GROUP_HUE = 0.55                                # the same for the 2 to 8 cm groups
K_CLUMP_VALUE = 0.040                             # one clump against the next, one standard deviation
K_WEDGE = 0.050                                   # across one clump, from its root side to its tip side
K_BLADE_VALUE = 0.030                             # one blade against the next
K_ROOT = 0.45                                     # a blade's root goes this far towards DEEP
K_LAYER = 0.25                                    # the lowest layer goes this far towards DEEP
K_TIP = 0.60                                      # the strongest tip goes this far towards TIP
K_MOSS = 0.60                                     # a blade in a moss zone goes this far towards MOSS
K_INFILL_MOTTLE = 0.05

# shapes
CLUMPS = N * 80 // 2048                           # clump centres per side: one per 25.6 texels, 2.5 cm
LEN_MM = (3.0, 12.0)
WIDTH_MM = (1.6, 3.8)
ASPECT = (0.24, 0.42)                             # width over length
MOSS_LEN_MM = (2.6, 4.6)
MOSS_ASPECT = (0.60, 0.90)
SPREAD = 0.45                                     # a blade's own turn away from its clump's lean, as a vector share
CLUMP_TURN_DEG = 50.0                             # a clump's turn away from the 12 to 45 cm lean field, std
FAN = 0.3                                         # how much blades lean out from their clump centre
WEDGE_LAYER = 0.18                                # blades on a clump's tip side lie this much higher in the layers
COVER = 2.9                                       # blade area drawn, in tile areas, before thinning
THIN_EDGE = 0.55                                  # thinning at clump borders where the gap field allows it
WEAK_SHARE = 0.30                                 # share of clumps that are weak where the weak field is at its top
WEAK_VIGOUR = (0.25, 0.55)

# heights in metres
H_DRIFT = 0.00025                                 # 20 to 50 cm, standard deviation
H_CUSHION = 0.00025                               # a clump's middle stands this far above its border
H_LAYER = 0.00060                                 # the top layer's base stands this far above the lowest
H_BLADE = (0.00020, 0.00050)                      # a blade's tip above its own base
H_INFILL = 0.00004                                # the infill's mottle, standard deviation
DEPTH_SOFT = 0.00005                              # the soft depth test's half width
SMOOTH_PX = 0.75                                  # the height is smoothed by this before the normal is taken

# roughness
R_BASE = 0.955
R_TOP = -0.040                                    # the upper half of a high blade
R_INFILL = 0.020
R_MOSS = 0.012
R_RANGE = (0.90, 0.99)

PITCH, WIN, INNER = 32, 22, 10                    # blades are written in 22 texel windows, one per 32 texel cell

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
    return (f / f.std()).astype(F32)


def smooth(a, sigma_px):
    """A periodic Gaussian blur."""
    g = np.exp(-2.0 * (math.pi * sigma_px / N) ** 2 * (FX[None, :] ** 2 + FX[:, None] ** 2))
    return np.fft.ifft2(np.fft.fft2(a) * g).real


def lin(hexs):
    c = np.array([int(hexs[i:i + 2], 16) for i in (0, 2, 4)], float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).astype(F32)


def enc(c):
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-12) ** (1 / 2.4) - 0.055)


def mix(a, b, w):
    return a + (b - a) * w[..., None]


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main(out):
    os.makedirs(out, exist_ok=True)
    assert N % (2 * PITCH) == 0 and N * 80 % 2048 == 0 and 2 * PITCH - PITCH >= WIN
    drift_v, drift_h = band(1, 0.20, 0.50), band(2, 0.20, 0.50)
    patch_v = band(3, 0.06, 0.20)
    group_v, group_h = band(4, 0.02, 0.08), band(5, 0.02, 0.08)
    moss = sstep(0.55, 1.90, band(6, 0.08, 0.30) + 0.35 * band(7, 0.015, 0.05)).astype(F32)
    lean = np.arctan2(band(8, 0.12, 0.45), band(9, 0.12, 0.45)).astype(F32)
    long_f = band(10, 0.10, 0.40)
    gap = sstep(-0.2, 0.9, band(11, 0.03, 0.10)).astype(F32)      # where clump borders are thin
    mottle = band(12, 0.004, 0.012)
    weak_f = sstep(0.0, 1.2, band(13, 0.05, 0.16))               # weak clumps gather in 5 to 16 cm areas

    # clumps: one centre per cell of a wrapped grid, anywhere in its cell
    rng = np.random.default_rng([SEED, 20])
    cell = N / CLUMPS
    cx = (np.arange(CLUMPS)[None, :] + rng.random((CLUMPS, CLUMPS))) * cell
    cy = (np.arange(CLUMPS)[:, None] + rng.random((CLUMPS, CLUMPS))) * cell
    c_value = np.clip(rng.standard_normal((CLUMPS, CLUMPS)), -2.2, 2.2).astype(F32)
    c_hue = np.clip(rng.standard_normal((CLUMPS, CLUMPS)), -2.0, 2.0).astype(F32)
    c_turn = (rng.standard_normal((CLUMPS, CLUMPS)) * math.radians(CLUMP_TURN_DEG)).astype(F32)
    c_len = rng.uniform(0.82, 1.18, (CLUMPS, CLUMPS)).astype(F32)
    at_centre = weak_f[np.floor(cy).astype(int) % N, np.floor(cx).astype(int) % N]
    weak = rng.random((CLUMPS, CLUMPS)) < WEAK_SHARE * at_centre
    c_vigour = np.where(weak, rng.uniform(*WEAK_VIGOUR, (CLUMPS, CLUMPS)), 1.0).astype(F32)

    def nearest(x, y):
        """For points in texels: the nearest clump's grid index, the vector from its centre, and the distances to
        the nearest and the second nearest centre."""
        gi, gj = np.floor(x / cell).astype(int), np.floor(y / cell).astype(int)
        f1 = np.full(x.shape, 1e9, F32)
        f2 = np.full(x.shape, 1e9, F32)
        bi, bj = np.zeros(x.shape, int), np.zeros(x.shape, int)
        bx, by = np.zeros(x.shape, F32), np.zeros(x.shape, F32)
        for dj in range(-2, 3):
            for di in range(-2, 3):
                i, j = (gi + di) % CLUMPS, (gj + dj) % CLUMPS
                dx = (x - cx[j, i] + N / 2) % N - N / 2
                dy = (y - cy[j, i] + N / 2) % N - N / 2
                d = np.hypot(dx, dy).astype(F32)
                closer = d < f1
                f2 = np.where(closer, f1, np.minimum(f2, d))
                bi, bj = np.where(closer, i, bi), np.where(closer, j, bj)
                bx, by = np.where(closer, dx, bx), np.where(closer, dy, by)
                f1 = np.where(closer, d, f1)
        return bi, bj, bx, by, f1, f2

    L_BODY, L_WARM, L_COOL, L_DEEP, L_MOSS, L_TIP = (lin(h) for h in (BODY, WARM, COOL, DEEP, MOSS, TIP))

    # the infill, drawn first
    tone = 1.0 + K_DRIFT_VALUE * np.clip(drift_v, -2.5, 2.5) + K_PATCH_VALUE * np.clip(patch_v, -2.5, 2.5)
    col = mix(np.broadcast_to(L_DEEP, (N, N, 3)), L_MOSS, (0.35 + 0.35 * moss).astype(F32))
    col = (col * (tone * (1.0 + K_INFILL_MOTTLE * np.clip(mottle, -2.5, 2.5)))[..., None]).astype(F32)
    high = (H_INFILL * mottle).astype(F32)
    top = np.zeros((N, N), F32)                   # 1 on the upper part of a high blade, for the roughness
    seen = np.zeros((N, N), F32)                  # 1 where a blade covers the infill
    mossy = np.zeros((N, N), F32)                 # 1 where the visible blade is a moss dab

    # Blades are written many at a time. One step takes every second cell of a 32 texel grid in both directions and
    # puts one blade anywhere in each of those cells, so the 22 texel windows of one step never touch. Four steps
    # with one shared random shift take the four sets of cells in a random order, so after every four steps each
    # cell has had one blade at a place drawn evenly from the whole cell, and every place of the tile is equally
    # likely. (A first version kept each blade in the middle 10 texels of its cell and left a faint 32 texel
    # lattice in the tile; check_tu001.py now looks for such a lattice.)
    cells = N // PITCH
    half_cells = cells // 2
    per_pass = half_cells * half_cells
    mean_area = 10.0                              # texels, a blade's mean drawn area (measured, see build info)
    passes = 4 * int(round(COVER * N * N / (per_pass * mean_area) / 4.0))
    wy, wx = np.meshgrid(np.arange(WIN), np.arange(WIN), indexing="ij")
    area_sum, drawn = 0.0, 0
    lengths, widths = [], []
    rng = np.random.default_rng([SEED, 30])
    for p in range(passes):
        if p % 4 == 0:
            shift = rng.integers(0, PITCH, 2)
            sets = rng.permutation(4)
        off = (shift[0] + PITCH * (sets[p % 4] % 2), shift[1] + PITCH * (sets[p % 4] // 2))
        grid = np.arange(half_cells) * 2 * PITCH
        mx = (grid[None, :] + rng.random((half_cells, half_cells)) * PITCH + off[0]).ravel() % N
        my = (grid[:, None] + rng.random((half_cells, half_cells)) * PITCH + off[1]).ravel() % N
        ix, iy = np.floor(mx).astype(int), np.floor(my).astype(int)      # the middle's texel, inside the tile
        bi, bj, rx, ry, f1, f2 = nearest(mx, my)
        edge = sstep(0.0, 4.0, (f2 - f1) * 0.5)                   # 0 on a clump border, 1 four texels inside
        m = moss[iy, ix]
        vig = c_vigour[bj, bi] * (1.0 - THIN_EDGE * gap[iy, ix] * (1.0 - edge))
        alive = rng.random(per_pass) < vig * (1.0 - 0.15 * m)

        # direction: the lean field turned by the clump, fanned out from the clump centre, plus the blade's own turn
        ang = lean[iy, ix] + c_turn[bj, bi]
        r = np.maximum(f1, 1e-6)
        fan = FAN * sstep(0.15, 0.6, f1 / (0.5 * cell))
        jit = rng.standard_normal((2, per_pass)) * SPREAD
        dx = np.cos(ang) + fan * rx / r + jit[0]
        dy = np.sin(ang) + fan * ry / r + jit[1]
        dn = np.maximum(np.hypot(dx, dy), 1e-6)
        dx, dy = (dx / dn).astype(F32), (dy / dn).astype(F32)

        # size
        length = (LEN_MM[0] + (LEN_MM[1] - LEN_MM[0]) * rng.beta(1.5, 2.6, per_pass)) \
            * (1.0 + 0.09 * np.clip(long_f[iy, ix], -2.0, 2.0)) * c_len[bj, bi]
        length = np.clip(length, *LEN_MM)
        width = np.clip(length * rng.uniform(*ASPECT, per_pass), *WIDTH_MM)
        is_moss = rng.random(per_pass) < m
        m_len = rng.uniform(*MOSS_LEN_MM, per_pass)
        length = np.where(is_moss, m_len, length)
        width = np.where(is_moss, m_len * rng.uniform(*MOSS_ASPECT, per_pass), width)
        L = (length / (PX * 1000.0)).astype(F32)                  # texels
        W = (width / (PX * 1000.0)).astype(F32)
        curve = (rng.standard_normal(per_pass) * 0.16).astype(F32)
        # where the blade sits in its clump along the clump's lean: -1 the root side, +1 the tip side
        side = np.clip((rx * np.cos(ang) + ry * np.sin(ang)) / (0.5 * cell), -1.2, 1.2).astype(F32)
        z = rng.random(per_pass).astype(F32) ** 0.8               # layer, 0 lowest
        z = np.clip(z + WEDGE_LAYER * side, 0.0, 1.0)
        z = np.where(is_moss, z * 0.70, z)

        # colour of the blade's middle
        hue = np.clip(K_DRIFT_HUE * drift_h[iy, ix] / 2.0 + K_GROUP_HUE * group_h[iy, ix] / 2.0
                      + 0.20 * c_hue[bj, bi] / 2.0, -1.0, 1.0)
        body = mix(np.broadcast_to(L_BODY, (per_pass, 3)), L_WARM, np.clip(hue, 0, 1))
        body = mix(body, L_COOL, np.clip(-hue, 0, 1))
        body = mix(body, L_MOSS, (is_moss * K_MOSS).astype(F32))
        value = (tone[iy, ix] * (1.0 + K_GROUP_VALUE * np.clip(group_v[iy, ix], -2.5, 2.5)
                                 + K_CLUMP_VALUE * c_value[bj, bi] + K_WEDGE * side * ~is_moss
                                 + K_BLADE_VALUE * np.clip(rng.standard_normal(per_pass), -2.0, 2.0)))
        body = mix(body, L_DEEP, (K_LAYER * (1.0 - z)).astype(F32)) * value[:, None].astype(F32)
        root = mix(body, L_DEEP * value[:, None].astype(F32), np.full(per_pass, K_ROOT, F32))
        tipw = (K_TIP * rng.random(per_pass) ** 2.0 * (0.25 + 0.75 * z) * (0.6 + 0.4 * sstep(-0.5, 0.8, side))
                * ~is_moss).astype(F32)
        tip = mix(body, L_TIP * value[:, None].astype(F32), tipw)

        # heights
        base = (H_CUSHION * edge + H_LAYER * z).astype(F32)
        rise = (rng.uniform(*H_BLADE, per_pass) * (0.5 + 0.5 * z)).astype(F32)

        # texels of every window, relative to the blade's middle
        X = (ix[:, None, None] - INNER + wx[None]) - mx[:, None, None]
        Y = (iy[:, None, None] - INNER + wy[None]) - my[:, None, None]
        u = (X * dx[:, None, None] + Y * dy[:, None, None]).astype(F32)
        v = (-X * dy[:, None, None] + Y * dx[:, None, None]).astype(F32)
        Lb, Wb = L[:, None, None], W[:, None, None]
        t = u / Lb + 0.5
        tc = np.clip(t, 0.0, 1.0)
        v = v - curve[:, None, None] * Lb * (tc - 0.5) ** 2 * 4.0 * 0.25
        mb = is_moss[:, None, None]
        shape = np.where(mb, np.sqrt(np.clip(1.0 - (2.0 * tc - 1.0) ** 2, 0.0, 1.0)),
                         (0.55 + 0.45 * sstep(0.0, 0.25, tc)) * (1.0 - 0.75 * sstep(0.30, 1.0, tc)))
        half = 0.5 * Wb * shape
        ends = np.clip(t * Lb + 0.5, 0.0, 1.0) * np.clip((1.0 - t) * Lb + 0.5, 0.0, 1.0)
        cover = (np.clip(half - np.abs(v) + 0.5, 0.0, 1.0) * ends * alive[:, None, None]).astype(F32)
        cross = np.sqrt(np.clip(1.0 - (v / np.maximum(half, 0.5)) ** 2, 0.0, 1.0))
        h = base[:, None, None] + rise[:, None, None] * tc ** 0.7 * (0.35 + 0.65 * cross)
        h = np.where(mb, base[:, None, None] + rise[:, None, None] * 0.6 * cross * shape, h).astype(F32)

        gx = (ix[:, None, None] - INNER + wx[None]) % N
        gy = (iy[:, None, None] - INNER + wy[None]) % N
        a = (cover * sstep(-DEPTH_SOFT, DEPTH_SOFT, h - high[gy, gx])).astype(F32)
        w_root = np.clip(tc / 0.4, 0.0, 1.0)
        w_tip = np.clip((tc - 0.4) / 0.6, 0.0, 1.0) ** 1.5
        c = root[:, None, None, :] + (body - root)[:, None, None, :] * w_root[..., None]
        c = c + (tip - body)[:, None, None, :] * w_tip[..., None]
        col[gy, gx] += (c - col[gy, gx]) * a[..., None]
        high[gy, gx] += (h - high[gy, gx]) * a
        up = np.where(mb, 0.35 * cross * shape, sstep(0.35, 0.9, tc) * sstep(0.35, 0.9, z)[:, None, None]).astype(F32)
        top[gy, gx] += (up - top[gy, gx]) * a
        seen[gy, gx] += (1.0 - seen[gy, gx]) * a
        mossy[gy, gx] += (mb - mossy[gy, gx]) * a
        area_sum += float(cover.sum())
        drawn += int(alive.sum())
        lengths.append(length[alive])
        widths.append(width[alive])

    lengths, widths = np.concatenate(lengths), np.concatenate(widths)
    base8 = np.round(enc(col) * 255.0).astype(np.uint8)

    # height in metres: smoothed a little, then the drift; the stored map and the normal come from this field
    h = smooth(high.astype(np.float64), SMOOTH_PX) + H_DRIFT * drift_v.astype(np.float64)
    h_lo, h_hi = float(h.min()), float(h.max())
    h16 = np.round((h - h_lo) / (h_hi - h_lo) * 65535.0).astype(np.uint16)

    # tangent-space normal, OpenGL convention: +X along u (image right), +Y along v (image up), +Z out of the ground
    dh_du = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) / (2.0 * PX)
    dh_dv = (np.roll(h, 1, axis=0) - np.roll(h, -1, axis=0)) / (2.0 * PX)      # v grows towards row 0
    nrm = np.stack([-dh_du, -dh_dv, np.ones_like(h)], -1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    nrm8 = np.round((nrm * 0.5 + 0.5) * 255.0).astype(np.uint8)

    rough = R_BASE + R_TOP * top + R_INFILL * (1.0 - seen) + R_MOSS * mossy
    rough = np.clip(smooth(rough.astype(np.float64), 0.6), *R_RANGE)
    rough8 = np.round(rough * 255.0).astype(np.uint8)

    files = {}
    for name, arr, mode in (("tu001_basecolor.png", base8, "RGB"), ("tu001_normal.png", nrm8, "RGB"),
                            ("tu001_roughness.png", rough8, "L")):
        path = os.path.join(out, name)
        Image.fromarray(arr, mode).save(path, optimize=True)
        files[name] = {"sha256": sha(path), "bytes": os.path.getsize(path), "mode": mode}
    path = os.path.join(out, "tu001_height.png")
    Image.fromarray(h16).save(path, optimize=True)
    files["tu001_height.png"] = {"sha256": sha(path), "bytes": os.path.getsize(path), "mode": "I;16"}

    slope = np.degrees(np.arctan(np.hypot(dh_du, dh_dv)))
    k9 = np.ones(9) / 9.0
    span = h
    lo9 = np.minimum.reduce([np.roll(span, (i, j), (0, 1)) for i in range(-4, 5) for j in range(-4, 5)])
    hi9 = np.maximum.reduce([np.roll(span, (i, j), (0, 1)) for i in range(-4, 5) for j in range(-4, 5)])
    local = (hi9 - lo9) * 1000.0
    pct = lambda a, q: [float(x) for x in np.percentile(a, q)]
    info = {
        "name": "TU001 short-turf underlay",
        "size_px": N, "tile_span_m": TILE_M, "texel_m": PX, "seed": SEED,
        "python": sys.version.split()[0], "numpy": np.__version__, "pillow": PIL.__version__,
        "files": files,
        "height_m": {"black": h_lo, "white": h_hi, "range_mm": (h_hi - h_lo) * 1000.0},
        "local_height_span_mm_in_9_by_9_texels": dict(zip(("median", "p90", "p99", "max"), pct(local, [50, 90, 99, 100]))),
        "slope_deg": dict(zip(("median", "p90", "p99", "max"), pct(slope, [50, 90, 99, 100]))),
        "blades": {"passes": passes, "places": passes * per_pass, "drawn": drawn,
                   "mean_drawn_area_texels": area_sum / max(drawn, 1),
                   "drawn_area_in_tile_areas": area_sum / (N * N),
                   "length_mm": dict(zip(("min", "p5", "median", "p95", "max"), pct(lengths, [0, 5, 50, 95, 100]))),
                   "width_mm": dict(zip(("min", "p5", "median", "p95", "max"), pct(widths, [0, 5, 50, 95, 100])))},
        "coverage": {"infill_visible_share": float(1.0 - seen.mean()),
                     "infill_more_than_half_visible": float((seen < 0.5).mean()),
                     "moss_zone_share": float((moss > 0.5).mean()), "moss_dab_visible_share": float(mossy.mean()),
                     "weak_clump_share": float(weak.mean()), "clumps": int(CLUMPS * CLUMPS)},
        "roughness": {"min": float(rough.min()), "mean": float(rough.mean()), "max": float(rough.max())},
        "palette_srgb": {"BODY": BODY, "WARM": WARM, "COOL": COOL, "DEEP": DEEP, "MOSS": MOSS, "TIP": TIP},
        "strengths": {"K_DRIFT_VALUE": K_DRIFT_VALUE, "K_PATCH_VALUE": K_PATCH_VALUE, "K_GROUP_VALUE": K_GROUP_VALUE,
                      "K_DRIFT_HUE": K_DRIFT_HUE, "K_GROUP_HUE": K_GROUP_HUE, "K_CLUMP_VALUE": K_CLUMP_VALUE,
                      "K_WEDGE": K_WEDGE, "K_BLADE_VALUE": K_BLADE_VALUE, "K_ROOT": K_ROOT, "K_LAYER": K_LAYER, "K_TIP": K_TIP,
                      "K_MOSS": K_MOSS, "K_INFILL_MOTTLE": K_INFILL_MOTTLE},
        "shapes": {"CLUMPS_PER_SIDE": CLUMPS, "LEN_MM": list(LEN_MM), "WIDTH_MM": list(WIDTH_MM), "ASPECT": list(ASPECT),
                   "MOSS_LEN_MM": list(MOSS_LEN_MM), "MOSS_ASPECT": list(MOSS_ASPECT), "SPREAD": SPREAD,
                   "CLUMP_TURN_DEG": CLUMP_TURN_DEG, "FAN": FAN, "WEDGE_LAYER": WEDGE_LAYER, "COVER": COVER, "THIN_EDGE": THIN_EDGE,
                   "WEAK_SHARE": WEAK_SHARE, "WEAK_VIGOUR": list(WEAK_VIGOUR)},
        "heights_m": {"H_DRIFT": H_DRIFT, "H_CUSHION": H_CUSHION, "H_LAYER": H_LAYER, "H_BLADE": list(H_BLADE),
                      "H_INFILL": H_INFILL, "DEPTH_SOFT": DEPTH_SOFT, "SMOOTH_PX": SMOOTH_PX},
        "roughness_terms": {"R_BASE": R_BASE, "R_TOP": R_TOP, "R_INFILL": R_INFILL, "R_MOSS": R_MOSS,
                            "R_RANGE": list(R_RANGE)},
    }
    with open(os.path.join(out, "tu001_build_info.json"), "w") as f:
        json.dump(info, f, indent=1)
    print(json.dumps({k: info[k] for k in ("height_m", "local_height_span_mm_in_9_by_9_texels", "slope_deg", "blades",
                                           "coverage", "roughness")}, indent=1))
    for name, rec in files.items():
        print(name, rec["bytes"], rec["sha256"])


if __name__ == "__main__":
    main(sys.argv[1])
