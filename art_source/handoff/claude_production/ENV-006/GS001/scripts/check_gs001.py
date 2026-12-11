"""Checks of the GS001 maps. Writes check_gs001.json and exits 1 if a rule fails.

  python3 check_gs001.py <packet_dir>

Rules:
  files      four maps, 2048 by 2048, the expected modes, hashes equal to gs001_build_info.json
  seams      for every map and both directions: the mean step across the wrap (last texel to first texel) must not
             be larger than the largest mean step between two neighbouring columns or rows inside the tile
  normal     unit length within 2 %, z above 0.9, mean x and y within half a level of flat; the normal rebuilt from
             the height map with OpenGL +Y (v up) and periodic differences equals the stored map within 1 level
  roughness  every value between 0.85 and 0.98
  base       no alpha; brightness does not follow the slope (correlation of luma with dh/du and dh/dv under 0.05),
             which is what a baked directional light would cause
"""
import hashlib
import json
import os
import sys

import numpy as np
from PIL import Image

D = sys.argv[1]
info = json.load(open(os.path.join(D, "gs001_build_info.json")))
N = info["size_px"]
PX = info["texel_m"]
out = {"rules": {}, "values": {}}
fails = []


def rule(name, ok, detail):
    out["rules"][name] = {"pass": bool(ok), "detail": detail}
    if not ok:
        fails.append(name)


def load(name):
    return Image.open(os.path.join(D, name))


maps = {"basecolor": ("gs001_basecolor.png", "RGB"), "normal": ("gs001_normal.png", "RGB"),
        "roughness": ("gs001_roughness.png", "L"), "height": ("gs001_height.png", "I;16")}
arr = {}
detail = {}
ok = True
for key, (name, mode) in maps.items():
    im = load(name)
    sha = hashlib.sha256(open(os.path.join(D, name), "rb").read()).hexdigest()
    good = im.size == (N, N) and im.mode == mode and sha == info["files"][name]["sha256"]
    ok &= good
    detail[name] = {"size": list(im.size), "mode": im.mode, "sha256": sha, "matches_build_info": sha == info["files"][name]["sha256"]}
    arr[key] = np.asarray(im).astype(np.float64)
rule("files", ok, detail)

# seams
detail = {}
ok = True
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
rule("seams", ok, detail)

# normal
n = arr["normal"] / 255.0 * 2.0 - 1.0
length = np.linalg.norm(n, axis=-1)
h = info["height_m"]["black"] + arr["height"] / 65535.0 * (info["height_m"]["white"] - info["height_m"]["black"])
dh_du = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) / (2.0 * PX)
dh_dv = (np.roll(h, 1, axis=0) - np.roll(h, -1, axis=0)) / (2.0 * PX)
re = np.stack([-dh_du, -dh_dv, np.ones_like(h)], -1)
re /= np.linalg.norm(re, axis=-1, keepdims=True)
re8 = np.round((re * 0.5 + 0.5) * 255.0)
diff = np.abs(re8 - arr["normal"])
flip = np.stack([-dh_du, dh_dv, np.ones_like(h)], -1)
flip /= np.linalg.norm(flip, axis=-1, keepdims=True)
diff_flip = np.abs(np.round((flip * 0.5 + 0.5) * 255.0) - arr["normal"])
angle = np.degrees(np.arccos(np.clip(n[..., 2] / length, -1, 1)))
mean_xy = [float(arr["normal"][..., 0].mean() - 127.5), float(arr["normal"][..., 1].mean() - 127.5)]
ok = (abs(length - 1).max() <= 0.02 and n[..., 2].min() > 0.9 and max(abs(v) for v in mean_xy) <= 0.5 and diff.max() <= 1)
rule("normal", ok, {"length_min": float(length.min()), "length_max": float(length.max()), "z_min": float(n[..., 2].min()),
                    "mean_x_minus_127.5_levels": mean_xy[0], "mean_y_minus_127.5_levels": mean_xy[1],
                    "rebuilt_from_height_opengl_max_level_difference": float(diff.max()),
                    "rebuilt_with_y_flipped_max_level_difference": float(diff_flip.max()),
                    "rebuilt_with_y_flipped_texels_off_by_more_than_1": int((diff_flip.max(axis=-1) > 1).sum()),
                    "angle_from_flat_deg": {"median": float(np.median(angle)), "p90": float(np.percentile(angle, 90)),
                                            "p99": float(np.percentile(angle, 99)), "max": float(angle.max())}})

# roughness
r = arr["roughness"] / 255.0
rule("roughness", r.min() >= 0.85 and r.max() <= 0.98,
     {"min": float(r.min()), "mean": float(r.mean()), "max": float(r.max()),
      "p5": float(np.percentile(r, 5)), "p95": float(np.percentile(r, 95))})

# base colour
b = arr["basecolor"] / 255.0
lin = np.where(b <= 0.04045, b / 12.92, ((b + 0.055) / 1.055) ** 2.4)
luma = lin @ np.array([0.2126, 0.7152, 0.0722])
mx, mn = b.max(-1), b.min(-1)
sat = (mx - mn) / np.maximum(mx, 1e-9)
hue = 60.0 * (b[..., 1] - b[..., 2]) / np.maximum(mx - mn, 1e-9)          # valid while red is the largest channel
red_largest = bool((b[..., 0] >= b[..., 1]).all() and (b[..., 1] >= b[..., 2]).all())
c_u = float(np.corrcoef(luma.ravel(), dh_du.ravel())[0, 1])
c_v = float(np.corrcoef(luma.ravel(), dh_dv.ravel())[0, 1])
mean_lin = lin.reshape(-1, 3).mean(0)
mean_srgb = np.where(mean_lin <= 0.0031308, mean_lin * 12.92, 1.055 * mean_lin ** (1 / 2.4) - 0.055)
rule("base", load("gs001_basecolor.png").mode == "RGB" and abs(c_u) < 0.05 and abs(c_v) < 0.05,
     {"mean_srgb_hex": "%02X%02X%02X" % tuple(np.round(mean_srgb * 255).astype(int)),
      "linear_luma": {"p1": float(np.percentile(luma, 1)), "p5": float(np.percentile(luma, 5)),
                      "p50": float(np.percentile(luma, 50)), "p95": float(np.percentile(luma, 95)),
                      "p99": float(np.percentile(luma, 99)), "min": float(luma.min()), "max": float(luma.max())},
      "saturation": {"p5": float(np.percentile(sat, 5)), "p50": float(np.percentile(sat, 50)),
                     "p95": float(np.percentile(sat, 95)), "max": float(sat.max())},
      "hue_deg": {"p5": float(np.percentile(hue, 5)), "p50": float(np.percentile(hue, 50)),
                  "p95": float(np.percentile(hue, 95)), "red_then_green_then_blue_everywhere": red_largest},
      "correlation_of_luma_with_dh_du": c_u, "correlation_of_luma_with_dh_dv": c_v})

out["result"] = "PASS" if not fails else "FAIL: " + ", ".join(fails)
json.dump(out, open(os.path.join(D, "check_gs001.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
sys.exit(1 if fails else 0)
