"""Checks of the TU001 maps. Writes a report and exits 1 if a rule fails.

  python3 check_tu001.py <packet_dir> [report.json]

Reads the four maps and tu001_build_info.json (for the size, the texel and the height map's black and white levels).
The report goes to <packet_dir>/check_tu001.json unless another path is given.

Rules:
  files      four maps, square at the size in the build info, the expected modes, hashes equal to the build info;
             with a missing map, a wrong size or a wrong mode the check stops here and reports FAIL
  seams      for every map and both directions: the mean step across the wrap (last texel to first texel) must not
             be larger than the largest mean step between two neighbouring columns or rows inside the tile
  bands      for every map and both directions: the tile is cut into bands 8 texels wide; the two bands at the
             tile's edges must lie within 4 standard deviations of the mean of all bands (a thin or dense strip
             along an edge fails here even where single steps look normal)
  normal     unit length within 2 %, z above 0.8, mean x and y within half a level of flat; the normal rebuilt from
             the height map with OpenGL +Y (v up) and periodic differences equals the stored map within 1 level
  relief     slope from the height map: 99 % of the texels under 25 degrees, none over 35; height span inside any
             9 by 9 texel window: 99 % under 2 mm
  roughness  every value between 0.90 and 0.99
  base       no alpha; every texel green or yellow-olive (hue 50 to 105 degrees, blue the smallest channel);
             brightness does not follow the slope (correlation of luma with dh/du and dh/dv under 0.05), which is
             what a baked directional light would cause
  direction  no corduroy: the luma gradients of the whole tile have no preferred direction (coherence under 0.10),
             and the median coherence of 25 cm blocks is under 0.35
  lattice    no regular grid hides in the base colour: in the luma spectrum, for every whole number of cycles per
             tile from 4 to a quarter of the size, the strongest single frequency is under 40 times the median of
             the frequencies with that many cycles (chance alone gives about 20 somewhere among 800,000
             frequencies; a lattice left by an early version of the generator stood at 400)
  scales     contrast is spread over scales: the finest step (a texel against its 2 by 2 mean) holds under 30 % of
             the luma variance, and after an 8 by 8 reduction (about the native camera's scale) the relative luma
             contrast is still 4 % or more
"""
import hashlib
import json
import os
import sys

import numpy as np
from PIL import Image

D = sys.argv[1]
REPORT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(D, "check_tu001.json")
info = json.load(open(os.path.join(D, "tu001_build_info.json")))
N = info["size_px"]
PX = info["texel_m"]
out = {"rules": {}}
fails = []


def rule(name, ok, detail):
    out["rules"][name] = {"pass": bool(ok), "detail": detail}
    if not ok:
        fails.append(name)


def pct(a, qs):
    return {("p%g" % q if q not in (0, 100) else ("min" if q == 0 else "max")): float(v)
            for q, v in zip(qs, np.percentile(a, qs))}


maps = {"basecolor": ("tu001_basecolor.png", "RGB"), "normal": ("tu001_normal.png", "RGB"),
        "roughness": ("tu001_roughness.png", "L"), "height": ("tu001_height.png", "I;16")}
arr = {}
detail = {}
ok = True
usable = True
for key, (name, mode) in maps.items():
    if not os.path.isfile(os.path.join(D, name)):
        ok = usable = False
        detail[name] = {"missing": True}
        continue
    im = Image.open(os.path.join(D, name))
    sha = hashlib.sha256(open(os.path.join(D, name), "rb").read()).hexdigest()
    good = im.size == (N, N) and im.mode == mode and sha == info["files"][name]["sha256"]
    ok &= good
    usable &= im.size == (N, N) and im.mode == mode
    detail[name] = {"size": list(im.size), "mode": im.mode, "sha256": sha,
                    "matches_build_info": sha == info["files"][name]["sha256"]}
    arr[key] = np.asarray(im).astype(np.float64)
rule("files", ok, detail)
if not usable:                                    # a missing map, a wrong size or a wrong mode: nothing else can be measured
    out["result"] = "FAIL: files (a map is missing or has the wrong size or mode; the other rules were not run)"
    json.dump(out, open(REPORT, "w"), indent=1)
    print(json.dumps(out, indent=1))
    sys.exit(1)

# seams and bands
detail, detail_b = {}, {}
ok = ok_b = True
BAND = 8
for key, a in arr.items():
    a3 = a if a.ndim == 3 else a[..., None]
    for axis, label in ((1, "columns"), (0, "rows")):
        step = np.abs(np.roll(a3, -1, axis=axis) - a3).mean(axis=(1 - axis, 2))     # step i -> i+1, the last one wraps
        wrap, inside = float(step[-1]), step[:-1]
        good = wrap <= inside.max()
        ok &= good
        detail["%s %s" % (key, label)] = {"wrap_step": wrap, "inside_median": float(np.median(inside)),
                                          "inside_max": float(inside.max()),
                                          "share_of_inside_steps_below_wrap": float((inside < wrap).mean())}
        line = a3.mean(axis=(1 - axis, 2)).reshape(N // BAND, BAND).mean(1)       # one mean per band
        z = (line - line.mean()) / line.std()
        good = abs(z[0]) <= 4.0 and abs(z[-1]) <= 4.0
        ok_b &= good
        detail_b["%s %s" % (key, label)] = {"first_band_sigmas": float(z[0]), "last_band_sigmas": float(z[-1]),
                                            "largest_of_all_bands_sigmas": float(np.abs(z).max())}
rule("seams", ok, detail)
rule("bands", ok_b, detail_b)

# normal
n = arr["normal"] / 255.0 * 2.0 - 1.0
length = np.linalg.norm(n, axis=-1)
h = info["height_m"]["black"] + arr["height"] / 65535.0 * (info["height_m"]["white"] - info["height_m"]["black"])
dh_du = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) / (2.0 * PX)
dh_dv = (np.roll(h, 1, axis=0) - np.roll(h, -1, axis=0)) / (2.0 * PX)
re = np.stack([-dh_du, -dh_dv, np.ones_like(h)], -1)
re /= np.linalg.norm(re, axis=-1, keepdims=True)
diff = np.abs(np.round((re * 0.5 + 0.5) * 255.0) - arr["normal"])
flip = np.stack([-dh_du, dh_dv, np.ones_like(h)], -1)
flip /= np.linalg.norm(flip, axis=-1, keepdims=True)
diff_flip = np.abs(np.round((flip * 0.5 + 0.5) * 255.0) - arr["normal"])
angle = np.degrees(np.arccos(np.clip(n[..., 2] / length, -1, 1)))
mean_xy = [float(arr["normal"][..., 0].mean() - 127.5), float(arr["normal"][..., 1].mean() - 127.5)]
ok = (abs(length - 1).max() <= 0.02 and n[..., 2].min() > 0.8 and max(abs(v) for v in mean_xy) <= 0.5 and diff.max() <= 1)
rule("normal", ok, {"length_min": float(length.min()), "length_max": float(length.max()), "z_min": float(n[..., 2].min()),
                    "mean_x_minus_127.5_levels": mean_xy[0], "mean_y_minus_127.5_levels": mean_xy[1],
                    "rebuilt_from_height_opengl_max_level_difference": float(diff.max()),
                    "rebuilt_from_height_opengl_texels_off_by_1": int((diff.max(axis=-1) == 1).sum()),
                    "rebuilt_with_y_flipped_max_level_difference": float(diff_flip.max()),
                    "rebuilt_with_y_flipped_texels_off_by_more_than_1": int((diff_flip.max(axis=-1) > 1).sum()),
                    "angle_from_flat_deg": pct(angle, [50, 90, 99, 100])})

# relief
slope = np.degrees(np.arctan(np.hypot(dh_du, dh_dv)))
shifts = [np.roll(h, (i, j), (0, 1)) for i in range(-4, 5) for j in range(-4, 5)]
local = (np.maximum.reduce(shifts) - np.minimum.reduce(shifts)) * 1000.0
del shifts
rule("relief", np.percentile(slope, 99) < 25.0 and slope.max() < 35.0 and np.percentile(local, 99) < 2.0,
     {"slope_deg": pct(slope, [50, 90, 99, 100]), "height_span_mm_in_9_by_9_texels": pct(local, [50, 90, 99, 100]),
      "height_range_mm": float((h.max() - h.min()) * 1000.0)})

# roughness
r = arr["roughness"] / 255.0
rule("roughness", r.min() >= 0.90 and r.max() <= 0.99,
     {"min": float(r.min()), "mean": float(r.mean()), "max": float(r.max()), **pct(r, [5, 95])})

# base colour
b = arr["basecolor"] / 255.0
lin = np.where(b <= 0.04045, b / 12.92, ((b + 0.055) / 1.055) ** 2.4)
luma = lin @ np.array([0.2126, 0.7152, 0.0722])
mx, mn = b.max(-1), b.min(-1)
sat = (mx - mn) / np.maximum(mx, 1e-9)
rr, gg, bb = b[..., 0], b[..., 1], b[..., 2]
hue = np.where(rr >= gg, 60.0 * (gg - bb) / np.maximum(mx - mn, 1e-9),          # red largest
               60.0 * (2.0 + (bb - rr) / np.maximum(mx - mn, 1e-9)))            # green largest
blue_least = bool((bb <= rr).all() and (bb <= gg).all())
c_u = float(np.corrcoef(luma.ravel(), dh_du.ravel())[0, 1])
c_v = float(np.corrcoef(luma.ravel(), dh_dv.ravel())[0, 1])
c_h = float(np.corrcoef(luma.ravel(), h.ravel())[0, 1])
mean_lin = lin.reshape(-1, 3).mean(0)
mean_srgb = np.where(mean_lin <= 0.0031308, mean_lin * 12.92, 1.055 * mean_lin ** (1 / 2.4) - 0.055)


def hexs(v):
    return "%02X%02X%02X" % tuple(int(x) for x in np.round(np.asarray(v) * 255))


order = np.argsort(luma.ravel())
flat = b.reshape(-1, 3)
rule("base", Image.open(os.path.join(D, "tu001_basecolor.png")).mode == "RGB" and blue_least
     and hue.min() >= 50.0 and hue.max() <= 105.0 and abs(c_u) < 0.05 and abs(c_v) < 0.05,
     {"mean_srgb_hex": hexs(mean_srgb), "mean_linear": [float(x) for x in mean_lin],
      "darkest_1_percent_mean_hex": hexs(flat[order[:len(order) // 100]].mean(0)),
      "lightest_1_percent_mean_hex": hexs(flat[order[-(len(order) // 100):]].mean(0)),
      "linear_luma": pct(luma, [0, 1, 5, 50, 95, 99, 100]),
      "relative_luma_contrast_std_over_mean": float(luma.std() / luma.mean()),
      "saturation": pct(sat, [5, 50, 95, 100]), "hue_deg": pct(hue, [0, 5, 50, 95, 100]),
      "blue_is_the_smallest_channel_everywhere": blue_least,
      "correlation_of_luma_with_dh_du": c_u, "correlation_of_luma_with_dh_dv": c_v,
      "correlation_of_luma_with_height": c_h,
      "note": "luma follows the height because higher blade parts carry the lighter pigment; it does not follow the "
              "slope's direction, which is what a painted light would do"})

# direction: structure tensor of the luma gradients
gx = (np.roll(luma, -1, 1) - np.roll(luma, 1, 1)) * 0.5
gy = (np.roll(luma, 1, 0) - np.roll(luma, -1, 0)) * 0.5


def coherence(jxx, jyy, jxy):
    root = np.sqrt((jxx - jyy) ** 2 + 4.0 * jxy ** 2)
    return root / np.maximum(jxx + jyy, 1e-30)


whole = float(coherence((gx * gx).mean(), (gy * gy).mean(), (gx * gy).mean()))
B = 256
blocks = lambda a: a.reshape(N // B, B, N // B, B).mean(axis=(1, 3))
block = coherence(blocks(gx * gx), blocks(gy * gy), blocks(gx * gy))
rule("direction", whole < 0.10 and float(np.median(block)) < 0.35,
     {"coherence_of_the_whole_tile": whole, "coherence_of_25_cm_blocks": pct(block, [0, 50, 90, 100]),
      "scale": "0 = no preferred direction, 1 = every gradient along one line"})

# lattice
power = np.abs(np.fft.fft2(luma - luma.mean())) ** 2
fx = np.fft.fftfreq(N) * N
ring = np.rint(np.hypot(fx[None, :], fx[:, None])).astype(int)
peaks = []
for k in range(4, N // 4 + 1):
    sel = ring == k
    v = power[sel]
    i = int(np.argmax(v))
    ys, xs = np.nonzero(sel)
    peaks.append((float(v[i] / np.median(v)), k, int(round(fx[xs[i]])), int(round(fx[ys[i]]))))
peaks.sort(reverse=True)
rule("lattice", peaks[0][0] < 40.0,
     {"strongest_frequencies": [{"times_the_median_of_its_ring": r, "cycles_per_tile": k, "kx": kx, "ky": ky,
                                 "wavelength_texels": N / k} for r, k, kx, ky in peaks[:5]],
      "rings_tested": len(peaks)})
del power

# scales
total = float(luma.var())
levels = {}
cur = luma
size = N
k = 1
while size > 16:
    nxt = cur.reshape(size // 2, 2, size // 2, 2).mean(axis=(1, 3))
    fine = cur - np.repeat(np.repeat(nxt, 2, 0), 2, 1)
    levels["%d to %d texels" % (k, 2 * k)] = float(fine.var() / total)
    cur, size, k = nxt, size // 2, 2 * k
levels["%d texels and more" % k] = float(cur.var() / total)
red = {}
for f in (2, 4, 8, 16):
    s = luma.reshape(N // f, f, N // f, f).mean(axis=(1, 3))
    red["%d by %d" % (f, f)] = float(s.std() / s.mean())
first = list(levels.values())[0]
rule("scales", first < 0.30 and red["8 by 8"] >= 0.04,
     {"share_of_luma_variance_by_step": levels,
      "relative_luma_contrast_at_1_to_1": float(luma.std() / luma.mean()),
      "relative_luma_contrast_after_box_reduction": red,
      "note": "an 8 by 8 reduction is 128 px per metre; the native camera at size 8 on 900 px is 112.5 px per metre, "
              "the approved reference about 212"})

out["result"] = "PASS" if not fails else "FAIL: " + ", ".join(fails)
json.dump(out, open(REPORT, "w"), indent=1)
print(json.dumps(out, indent=1))
sys.exit(1 if fails else 0)
