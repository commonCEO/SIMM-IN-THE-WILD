"""ENV-005 P006: what draws the dark and pale bands at P005's terminal ends, and whether P006's paint still has them.
Numbers and one sheet; numpy and PIL only.

  python3 p006_band_check.py <p005_dump.npz> <p006_paint_inputs.npz> <out_dir>

<p005_dump.npz>: from p006_p005_paint_dump.py (P005's paint inputs, the P005 builder otherwise unchanged).
<p006_paint_inputs.npz>: from build_pine_p006.py run with P6_DEBUG=<dir> (its paint inputs, and the same inputs put
through P005's smoothing order).
Tests:
  1. Island bleed (P005): P005 smoothed its inputs across the whole atlas after dilation. On two crops the paint is
     recomposed with smoothing kept inside each UV island; the difference at island edges is the bleed.
  2. Term knock-out (P005): the paint is recomposed with one term switched off at a time; the fall in local
     contrast (mean |L - 7 x 7 texel mean| in sRGB levels, about a 5.6 cm window) at the outer tips shows which
     term draws the light and dark bands there.
  3. P006: the same local contrast at the outer lobes for P005's paint rules on P006's geometry and for P006's.
Writes <out_dir>/p006_band_check.json and <out_dir>/p006_terminal_bands.png (albedo crops at the texels richest in
outer tips, 3x nearest: P005; P006 geometry with P005's rules; P006).
"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw

f5, f6, out = sys.argv[1], sys.argv[2], sys.argv[3]
W7 = 3


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def lin(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def srgb(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4) - 0.055)


def lum(a):
    return (srgb(a) * np.array([0.2126, 0.7152, 0.0722])).sum(-1) * 255


def soften(a, n):
    for _ in range(n):
        p = np.pad(a, 1, mode="edge")
        a = sum(p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9.0
    return a


def labels(c):
    """Connected components (4-neighbour) of a mask by minimum-label propagation (small crops only)."""
    lab = np.where(c, np.arange(c.size, dtype=np.int64).reshape(c.shape) + 1, 0)
    while True:
        m = lab.copy()
        for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)):
            r = np.roll(lab, sh, ax)
            ok = c & (r > 0)
            m = np.where(ok & (r < m), r, m)
        if (m == lab).all():
            return lab
        lab = m


def soften_isl(a, lab, n):
    a = a.copy()
    for _ in range(n):
        acc, w = np.zeros_like(a), np.zeros_like(a)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                same = (np.roll(lab, (dy, dx), (0, 1)) == lab) & (lab > 0)
                acc += np.where(same, np.roll(a, (dy, dx), (0, 1)), 0)
                w += same
        a = np.where(w > 0, acc / np.maximum(w, 1), a)
    return a


def p005_paint(ao, aob, pt, tip, nz, patch=None, off=()):
    """P005's foliage paint (build_pine_p005.py), one term optionally switched off."""
    BODY, TIPC, RECESS, SUN, RIM = lin("2A6150"), lin("4C8C5C"), lin("0B2A27"), lin("6A9E57"), lin("A6C66C")
    convex = sstep(0.506, 0.56, pt)
    up, down = np.clip(nz, 0, 1), np.clip(-nz, 0, 1)
    cav = (np.ones_like(ao) if "small AO" in off else np.clip(ao, 0, 1) ** 1.3)[..., None]
    big = (np.ones_like(ao) if "large AO" in off else np.clip(aob, 0, 1))[..., None]
    t = (np.zeros_like(tip) if "tip lift" in off else tip)[..., None]
    fol = BODY * (1 - 0.45 * t) + TIPC * 0.45 * t
    if patch is not None:
        fol = fol * (0.94 + 0.10 * sstep(-0.6, 0.6, patch)[..., None])
    fol = fol * (0.72 + 0.28 * cav)
    fol = fol * (1 - 0.65 * (1 - cav)) + RECESS * 0.65 * (1 - cav)
    fol = fol * (1 - 0.60 * (1 - big)) + RECESS * 0.60 * (1 - big) * 0.9
    if "down-facing" not in off:
        fol = fol * (1 - 0.30 * down[..., None]) + RECESS * 0.30 * down[..., None]
    if "sky lift" not in off:
        lit = (np.clip(up * 1.25, 0, 1) ** 1.2)[..., None] * big ** 0.8 * cav
        fol = fol * (1 - 0.50 * lit) + SUN * 0.50 * lit
    if "ridge rim (pointiness)" not in off:
        e = (convex * np.clip(0.15 + up, 0, 1))[..., None] * big * cav
        fol = fol * (1 - 0.40 * e) + RIM * 0.40 * e
    return fol


def local_contrast(L, cov, m):
    acc, w = np.zeros_like(L), np.zeros_like(L)
    for dy in range(-W7, W7 + 1):
        for dx in range(-W7, W7 + 1):
            mm = np.roll(cov, (dy, dx), (0, 1))
            acc += np.where(mm, np.roll(L, (dy, dx), (0, 1)), 0)
            w += mm
    d = np.abs(L - acc / np.maximum(w, 1))[m]
    return {"mean": round(float(d.mean()), 2), "p95": round(float(np.percentile(d, 95)), 2)}


def best_crop(mask, w=192, step=32):
    best, at = -1, (0, 0)
    for y in range(0, mask.shape[0] - w + 1, step):
        for x in range(0, mask.shape[1] - w + 1, step):
            n = int(mask[y:y + w, x:x + w].sum())
            if n > best:
                best, at = n, (y, x)
    return at


def tile(rgb_lin, cov, at, w=192, zoom=3):
    y, x = at
    a = (srgb(rgb_lin[y:y + w, x:x + w]) * 255 + 0.5).astype(np.uint8)
    a = np.where(cov[y:y + w, x:x + w, None], a, np.array([70, 70, 70], np.uint8))
    return Image.fromarray(a[::-1]).resize((w * zoom, w * zoom), Image.NEAREST)


res = {"window": "7 x 7 texels", "unit": "sRGB luminance levels (0 to 255)"}
# ------------------------------------------------------------------ P005
z = np.load(f5)
g = lambda k: z[k].astype(np.float32)
cov5, bark5 = z["cov"], z["is_bark"]
ao_r, aob_r, pt_r, ao5, aob5, pt5, tip5, nz5, fol5 = (g(k) for k in ("ao_raw", "ao_big_raw", "point_raw", "ao", "ao_big", "point", "tip", "nz", "fol"))
fo5 = cov5 & ~bark5
dist = np.zeros(cov5.shape, np.int16)
cur = cov5.copy()
for dd in range(1, 9):
    er = cur & np.roll(cur, 1, 0) & np.roll(cur, -1, 0) & np.roll(cur, 1, 1) & np.roll(cur, -1, 1)
    dist[cur & ~er] = dd
    cur = er
dist[cur] = 9
res["p005_foliage_texels"] = int(fo5.sum())
res["p005_share_within_2_texels_of_an_island_edge"] = round(float((fo5 & (dist <= 2)).sum() / fo5.sum()), 3)
bleed = {}
for name, (x0, y0, w) in {"small_islands": (1300, 1500, 384), "mid_islands": (1100, 700, 384)}.items():
    sl = (slice(y0, y0 + w), slice(x0, x0 + w))
    lab = labels(cov5[sl])
    a = p005_paint(ao5[sl], aob5[sl], pt5[sl], tip5[sl], nz5[sl])
    b = p005_paint(soften_isl(ao_r[sl], lab, 2), soften_isl(aob_r[sl], lab, 4), soften_isl(pt_r[sl], lab, 2), tip5[sl], nz5[sl])
    d = np.abs(lum(a) - lum(b))
    k = fo5[sl] & (dist[sl] <= 2)
    bleed[name] = {"islands": int(len(np.unique(lab)) - 1), "edge_texels": int(k.sum()), "mean_change": round(float(d[k].mean()), 2),
                   "p95_change": round(float(np.percentile(d[k], 95)), 2), "max_change": round(float(d[k].max()), 1)}
res["p005_island_bleed_at_edge_texels"] = bleed
tips5 = fo5 & (tip5 > 0.7)
full = lum(p005_paint(ao5, aob5, pt5, tip5, nz5))
base = local_contrast(full, cov5, tips5)
ko = {"all terms": base}
for term in ("ridge rim (pointiness)", "sky lift", "tip lift", "small AO", "large AO", "down-facing"):
    c = local_contrast(lum(p005_paint(ao5, aob5, pt5, tip5, nz5, off=(term,))), cov5, tips5)
    ko["without " + term] = dict(c, mean_change_pct=round(100 * (c["mean"] / base["mean"] - 1)), p95_change_pct=round(100 * (c["p95"] / base["p95"] - 1)))
res["p005_outer_tips"] = {"texels": int(tips5.sum()), "local_contrast": ko,
                          "pointiness_p5_p50_p95": [round(float(v), 3) for v in np.percentile(pt5[tips5], [5, 50, 95])],
                          "rim_window": [0.506, 0.56]}
res["p005_actual_albedo_outer_tips"] = local_contrast(lum(fol5), cov5, tips5)
# ------------------------------------------------------------------ P006
z6 = np.load(f6)
g = lambda k: z6[k].astype(np.float32)
cov6, bark6 = z6["cov"], z6["is_bark"]
tip6, nz6, patch6, fin6 = g("tip"), g("nz"), g("patch"), g("paint_lin")
fo6 = cov6 & ~bark6
tips6 = fo6 & (tip6 > 0.7)
old6 = p005_paint(g("old_ao"), g("old_ao_big"), g("old_point"), tip6, nz6, patch6)
res["p006_outer_lobes"] = {"texels": int(tips6.sum()),
                           "pointiness_p5_p50_p95": [round(float(v), 3) for v in np.percentile(g("point")[tips6], [5, 50, 95])],
                           "local_contrast_p005_rules_on_p006_geometry": local_contrast(lum(old6), cov6, tips6),
                           "local_contrast_p006": local_contrast(lum(fin6), cov6, tips6)}
res["p006_all_foliage"] = {"local_contrast_p005_rules_on_p006_geometry": local_contrast(lum(old6), cov6, fo6),
                           "local_contrast_p006": local_contrast(lum(fin6), cov6, fo6)}
res["p005_all_foliage"] = {"local_contrast": local_contrast(lum(fol5), cov5, fo5)}
json.dump(res, open(f"{out}/p006_band_check.json", "w"), indent=1)
print(json.dumps(res, indent=1))
a5, a6 = best_crop(tips5), best_crop(tips6)
tiles = [("P005 albedo at outer tips (before)", tile(fol5, cov5, a5)), ("P006 geometry, P005 paint rules", tile(old6, cov6, a6)),
         ("P006 albedo at outer lobes (after)", tile(fin6, cov6, a6))]
T = tiles[0][1].size[0]
sh = Image.new("RGB", (3 * T, T + 22), (28, 28, 28))
dr = ImageDraw.Draw(sh)
for i, (label, im) in enumerate(tiles):
    sh.paste(im, (i * T, 22))
    dr.text((i * T + 6, 5), label + ", 3x nearest; grey: no texel", fill=(230, 230, 230))
sh.save(f"{out}/p006_terminal_bands.png")
