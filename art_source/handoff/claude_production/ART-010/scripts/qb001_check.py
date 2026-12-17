"""ART-010 QB001: measure the six icons against the thresholds declared in coordination/claude_production.md.

Usage: python3 qb001_check.py <packet dir> <reference png> <out json>

Exit 0 when every rule passes, 1 otherwise. Pure numpy and PIL.

Slot model (Codex, cc750bb): slot 68 logical px, texture drawn centred at 72 % of the slot width, a second tinted
shadow copy at (1, 2) px, owned modulation white, locked #9bafa897, bar #14251beb, regular slot #1d2b1ed0,
selected slot #4c4a2c with rim #ffe596. Assumed here: the 2D blend works on sRGB values (Godot 4 2D without HDR),
the shadow copy is black at 35 % alpha times the modulation's alpha, the scene behind the bar is the median colour
of the painting just above its quickbar, the selected rim is 2 px at 49 px. Two minifications are modelled: "area"
(box average of premultiplied texels, close to a mipmapped draw) and "bilinear" (one straight alpha bilinear tap
per pixel, a draw without mipmaps). Luma is Rec. 601 on sRGB values (0.299, 0.587, 0.114).
"""
import hashlib
import json
import os
import re
import struct
import sys
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image

NAMES = ["hand", "axe", "pickaxe", "bow", "torch", "rod"]
SIZE = 256
SLOT_PX = 68.0
DRAW = 0.72
SIZES = [40, 49, 55]
BAR = (0x14, 0x25, 0x1b, 0xeb)
SLOT = (0x1d, 0x2b, 0x1e, 0xd0)
SEL = (0x4c, 0x4a, 0x2c, 0xff)
RIM = (0xff, 0xe5, 0x96, 0xff)
OWNED = (0xff, 0xff, 0xff, 0xff)
LOCKED = (0x9b, 0xaf, 0xa8, 0x97)
LOCKED_ALT = (0xd4, 0xdd, 0xda, 0xc0)
SHADOW_A = 0.35

LIMITS = {
    "margin_long_px": [10, 20], "margin_other_min_px": 10, "centroid_px": 10,
    "owned_min": 90, "locked_min": 35, "opening_disc_texels": 7, "opening_piece_max_texels": 12,
    "light_min": 8, "ring_luma": [20, 90], "dark_texel_min_luma": 12, "weight_ratio": [0.55, 1.8],
}
SVG_ELEMENTS = {"svg", "g", "defs", "path", "linearGradient", "radialGradient", "stop"}
SVG_ATTRS = {"xmlns", "width", "height", "viewBox", "id", "d", "fill", "fill-opacity", "gradientUnits", "x1", "y1",
             "x2", "y2", "cx", "cy", "r", "fx", "fy", "offset", "stop-color", "stop-opacity"}


def luma(rgb):
    return 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]


def over(dst, src_rgb, src_a):
    return src_rgb * src_a[..., None] + dst * (1 - src_a[..., None])


def flat(c):
    return np.array(c[:3], float), c[3] / 255.0


def scene_colour(ref_png):
    im = np.asarray(Image.open(ref_png).convert("RGB")).astype(float)
    h, w = im.shape[:2]
    y0, y1 = int(h * 1050 / 1270), int(h * 1080 / 1270)
    x0, x1 = int(w * 600 / 2048), int(w * 1480 / 2048)
    return np.median(im[y0:y1, x0:x1].reshape(-1, 3), axis=0)


def minify(rgba, n, mode):
    """rgba float 0..1 (256 x 256 x 4) -> n x n x 4 straight alpha."""
    if mode == "area":
        pm = rgba.copy()
        pm[..., :3] *= pm[..., 3:4]
        chans = []
        for c in range(4):
            im = Image.fromarray((pm[..., c] * 1.0).astype(np.float32), "F")
            chans.append(np.asarray(im.resize((n, n), Image.BOX), dtype=float))
        out = np.stack(chans, -1)
        a = out[..., 3:4]
        out[..., :3] = np.where(a > 1e-6, out[..., :3] / np.maximum(a, 1e-6), 0)
        return np.clip(out, 0, 1)
    # bilinear, one tap per pixel centre, straight alpha (the GPU path without mipmaps)
    s = SIZE / n
    c = (np.arange(n) + 0.5) * s - 0.5
    x0 = np.clip(np.floor(c).astype(int), 0, SIZE - 1)
    x1 = np.clip(x0 + 1, 0, SIZE - 1)
    f = c - np.floor(c)
    r0 = rgba[x0][:, x0] * (1 - f)[None, :, None] + rgba[x0][:, x1] * f[None, :, None]
    r1 = rgba[x1][:, x0] * (1 - f)[None, :, None] + rgba[x1][:, x1] * f[None, :, None]
    return r0 * (1 - f)[:, None, None] + r1 * f[:, None, None]


def slot_image(icon, n, mode, mod, state, scene):
    """Composite one slot; returns (rgb float 0..255, icon alpha before modulation, slot luma)."""
    slot = int(round(n / DRAW))
    off = (slot - n) // 2
    img = np.tile(scene, (slot, slot, 1)).astype(float)
    for c in (BAR, SEL if state == "selected" else SLOT):
        rgb, a = flat(c)
        img = over(img, np.tile(rgb, (slot, slot, 1)), np.full((slot, slot), a))
    if state == "selected":
        rim = max(1, int(round(2 * n / 49)))
        m = np.zeros((slot, slot), bool)
        m[:rim], m[-rim:], m[:, :rim], m[:, -rim:] = True, True, True, True
        rgb, a = flat(RIM)
        img[m] = over(img[m][None], rgb[None, None], np.full((1, m.sum()), a))[0]
    empty = float(np.median(luma(img[slot // 2 - 2:slot // 2 + 2, 2:6])))
    small = minify(icon, n, mode)
    mrgb = np.array(mod[:3], float) / 255.0
    ma = mod[3] / 255.0
    sh = np.zeros((slot, slot))
    sh[off + 2:off + 2 + n, off + 1:off + 1 + n] = small[: slot - off - 2, : slot - off - 1, 3][:n, :n]
    img = over(img, np.zeros((slot, slot, 3)), sh * SHADOW_A * ma)
    a = np.zeros((slot, slot))
    rgb = np.zeros((slot, slot, 3))
    a[off:off + n, off:off + n] = small[..., 3]
    rgb[off:off + n, off:off + n] = small[..., :3] * 255.0 * mrgb
    img = over(img, rgb, a * ma)
    return img, a, empty


def contrast(icon, n, mode, mod, scene, state="regular"):
    img, a, empty = slot_image(icon, n, mode, mod, state, scene)
    L = luma(img)
    sel = a >= 0.5
    vals = L[sel]
    edge = (a > 0.05) & (a < 0.5)
    return {"median_diff": round(float(np.median(vals) - empty), 1),
            "bright_quarter_diff": round(float(np.percentile(vals, 75) - empty), 1),
            "edge_median_luma": round(float(np.median(L[edge])), 1) if edge.any() else None,
            "icon_median_luma": round(float(np.median(vals)), 1), "slot_luma": round(empty, 1),
            "pixels": int(sel.sum())}


def disc(d):
    r = d / 2.0
    k = int(np.ceil(r))
    return [(dx, dy) for dy in range(-k, k + 1) for dx in range(-k, k + 1) if dx * dx + dy * dy <= r * r]


def shift(m, dx, dy):
    out = np.zeros_like(m)
    H, W = m.shape
    out[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = m[max(0, -dy):H + min(0, -dy),
                                                                  max(0, -dx):W + min(0, -dx)]
    return out


def opening(m, d):
    offs = disc(d)
    er = np.ones_like(m)
    for dx, dy in offs:
        er &= shift(m, dx, dy)
    di = np.zeros_like(m)
    for dx, dy in offs:
        di |= shift(er, dx, dy)
    return di


def components(m):
    H, W = m.shape
    seen = np.zeros_like(m)
    out = []
    for y, x in zip(*np.nonzero(m)):
        if seen[y, x]:
            continue
        stack = [(y, x)]
        seen[y, x] = True
        ys, xs = [], []
        while stack:
            cy, cx = stack.pop()
            ys.append(cy)
            xs.append(cx)
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < H and 0 <= nx < W and m[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
        out.append({"size": len(ys), "extent": int(max(max(ys) - min(ys), max(xs) - min(xs)) + 1),
                    "at": [int(np.mean(xs)), int(np.mean(ys))]})
    return out


def opening_test(mask, d):
    removed = mask & ~opening(mask, d)
    comps = components(removed)
    longest = max([c["extent"] for c in comps], default=0)
    return longest, comps


def near_edge(mask, r):
    """Texels of mask within r texels (chessboard) of a texel outside it."""
    outside = ~mask
    grown = outside.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            grown |= shift(outside, dx, dy)
    return mask & grown


def png_chunks(path):
    data = open(path, "rb").read()
    pos, kinds = 8, []
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        kinds.append(data[pos + 4:pos + 8].decode("latin1"))
        pos += 12 + ln
    return kinds, data[16:29]


def svg_problems(path):
    text = open(path, encoding="utf-8").read()
    probs = []
    for bad in ("<script", "<text", "<image", "<style", "<filter", "<use", "<foreignObject", "href", "url(http",
                "@import", "<font", "javascript:", "data:"):
        if bad.lower() in text.lower():
            probs.append("contains " + bad)
    try:
        root = ET.fromstring(text)
    except ET.ParseError as e:
        return sorted(set(probs + ["not well-formed XML: %s" % e]))
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        if tag not in SVG_ELEMENTS:
            probs.append("element " + tag)
        for k in el.attrib:
            if k.split("}")[-1] not in SVG_ATTRS:
                probs.append("attribute %s on %s" % (k, tag))
        fill = el.attrib.get("fill", "")
        if fill.startswith("url(") and not re.fullmatch(r"url\(#[A-Za-z0-9_-]+\)", fill):
            probs.append("fill " + fill)
    return sorted(set(probs))


def main():
    pk, ref, out = sys.argv[1], sys.argv[2], sys.argv[3]
    scene = scene_colour(ref)
    rules = {}
    rep = {"limits": LIMITS, "scene_rgb": [round(float(v), 1) for v in scene], "icons": {}}
    icons = {}
    files_ok = []
    for n in NAMES:
        p = os.path.join(pk, "icons", n + ".png")
        kinds, ihdr = png_chunks(p)
        w, h, depth, ctype = struct.unpack(">IIBB", ihdr[:10])
        im = np.asarray(Image.open(p)).astype(float) / 255.0
        icons[n] = im if im.shape == (SIZE, SIZE, 4) else None
        svg = os.path.join(pk, "source", n + ".svg")
        probs = svg_problems(svg) if os.path.exists(svg) else ["missing source"]
        ok = (w, h, depth, ctype) == (256, 256, 8, 6) and "sRGB" in kinds and probs == [] and \
            set(kinds) <= {"IHDR", "sRGB", "IDAT", "IEND"}
        files_ok.append(ok)
        rep["icons"][n] = {"sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(),
                           "png": {"size": [w, h], "bit_depth": depth, "colour_type": ctype, "chunks": kinds},
                           "svg_problems": probs}
    rules["files"] = all(files_ok)

    weights = {}
    res = {k: [] for k in ("margin", "centring", "contrast", "narrow", "light", "contours", "halo")}
    for n in NAMES:
        im = icons[n]
        r = rep["icons"][n]
        if im is None:
            for k in res:
                res[k].append(False)
            r["skipped"] = "not a 256 by 256 RGBA image; no further measures"
            continue
        a = im[..., 3]
        ys, xs = np.nonzero(a > 0)
        x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
        ml, mr, mt, mb = x0, SIZE - 1 - x1, y0, SIZE - 1 - y1
        wide = (x1 - x0) >= (y1 - y0)
        long_m, other_m = ((ml, mr), (mt, mb)) if wide else ((mt, mb), (ml, mr))
        ok = all(LIMITS["margin_long_px"][0] <= v <= LIMITS["margin_long_px"][1] for v in long_m) and \
            all(v >= LIMITS["margin_other_min_px"] for v in other_m)
        res["margin"].append(ok)
        r["alpha_bounds"] = {"x": [x0, x1], "y": [y0, y1], "extent": [x1 - x0 + 1, y1 - y0 + 1],
                             "margins_left_right_top_bottom": [ml, mr, mt, mb],
                             "longest_axis": "x" if wide else "y", "pass": ok}
        yy, xx = np.mgrid[0:SIZE, 0:SIZE]
        tot = a.sum()
        cx, cy = float((a * (xx + 0.5)).sum() / tot), float((a * (yy + 0.5)).sum() / tot)
        ok = abs(cx - 128) <= LIMITS["centroid_px"] and abs(cy - 128) <= LIMITS["centroid_px"]
        res["centring"].append(ok)
        r["centroid"] = {"x": round(cx, 2), "y": round(cy, 2), "pass": ok}
        weights[n] = float(tot)

        c = {}
        for size in SIZES:
            for mode in ("area", "bilinear"):
                for label, mod in (("owned", OWNED), ("locked", LOCKED), ("locked_d4dddac0", LOCKED_ALT)):
                    c["%d_%s_%s" % (size, mode, label)] = contrast(im, size, mode, mod, scene)
                c["%d_%s_selected" % (size, mode)] = contrast(im, size, mode, OWNED, scene, "selected")
        ok = c["49_area_owned"]["median_diff"] >= LIMITS["owned_min"] and \
            c["49_area_locked"]["median_diff"] >= LIMITS["locked_min"]
        res["contrast"].append(ok)
        r["contrast"] = {"rule_49_area_owned": c["49_area_owned"]["median_diff"],
                         "rule_49_area_locked": c["49_area_locked"]["median_diff"],
                         "pass": ok, "all": c}

        mask = a >= 0.5
        longest, comps = opening_test(mask, LIMITS["opening_disc_texels"])
        ok = longest <= LIMITS["opening_piece_max_texels"]
        survive = None
        for d in range(5, 41, 2):
            lg, _ = opening_test(mask, d)
            if lg > LIMITS["opening_piece_max_texels"]:
                break
            survive = d
        res["narrow"].append(ok)
        r["narrow"] = {"disc_texels": LIMITS["opening_disc_texels"], "longest_removed_piece_texels": longest,
                       "removed_pieces": sorted(comps, key=lambda q: -q["extent"])[:5],
                       "largest_disc_passing_texels": survive,
                       "largest_disc_passing_px_at_40": round(survive * 40 / SIZE, 2) if survive else None,
                       "pass": ok}

        opaque = a >= 0.9
        L = luma(im[..., :3] * 255.0)
        tl = opaque & ((xx + 0.5 - cx) + (yy + 0.5 - cy) < 0)
        br = opaque & ((xx + 0.5 - cx) + (yy + 0.5 - cy) > 0)
        lead = float(np.median(L[tl]) - np.median(L[br]))
        ok = lead >= LIMITS["light_min"]
        res["light"].append(ok)
        r["light"] = {"top_left_median": round(float(np.median(L[tl])), 1),
                      "bottom_right_median": round(float(np.median(L[br])), 1), "lead": round(lead, 1), "pass": ok}

        ring = near_edge(a >= 0.5, 3) & opaque
        inner = opaque & ~near_edge(a >= 0.5, 3)
        rm, im_ = float(np.median(L[ring])), float(np.median(L[inner]))
        darkest = float(L[a >= 0.5].min())
        ok = rm < im_ and LIMITS["ring_luma"][0] <= rm <= LIMITS["ring_luma"][1] and \
            darkest >= LIMITS["dark_texel_min_luma"]
        res["contours"].append(ok)
        r["contours"] = {"ring_median_luma": round(rm, 1), "interior_median_luma": round(im_, 1),
                         "darkest_visible_luma": round(darkest, 1), "pass": ok}

        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from qb001_finish import bleed
        raw = (im * 255.0 + 0.5).astype(np.uint8)
        rebled = bleed(np.where((raw[..., 3:4] > 0), raw, 0).astype(np.uint8))
        bled_ok = bool((rebled == raw).all())
        e = c["49_area_owned"]
        edge_ok = e["edge_median_luma"] is None or e["edge_median_luma"] <= e["icon_median_luma"]
        ok = bled_ok and edge_ok
        res["halo"].append(ok)
        r["halo"] = {"alpha0_texels_hold_nearest_colour": bled_ok, "edge_median_luma_49": e["edge_median_luma"],
                     "icon_median_luma_49": e["icon_median_luma"], "pass": ok}

    if len(weights) < len(NAMES):
        rules["weight"] = False
    med = float(np.median(list(weights.values())))
    wr = {n: round(v / med, 3) for n, v in weights.items()}
    rules["weight"] = rules.get("weight", True) and \
        all(LIMITS["weight_ratio"][0] <= v <= LIMITS["weight_ratio"][1] for v in wr.values())
    rep["weight_ratio_to_median"] = wr
    for k, v in res.items():
        rules[k] = all(v)

    # bar mock spacing at 49 px: slot pitch 68 px plus an assumed 8 px gap (the painting's gap over slot ratio)
    gaps = []
    pitch = SLOT_PX + 8
    bounds = []
    for k, n in enumerate(NAMES):
        if icons[n] is None:
            bounds.append((k * pitch, k * pitch + SLOT_PX))
            continue
        sm = minify(icons[n], 49, "area")[..., 3] >= 0.5
        xs = np.nonzero(sm.any(0))[0]
        base = k * pitch + (SLOT_PX - 49) / 2
        bounds.append((base + xs.min(), base + xs.max() + 1))
    for k in range(len(NAMES) - 1):
        gaps.append(round(bounds[k + 1][0] - bounds[k][1], 1))
    rep["bar_mock_gaps_px_49"] = dict(zip(["%s-%s" % (NAMES[k], NAMES[k + 1]) for k in range(5)], gaps))
    rep["rules"] = {k: ("PASS" if v else "FAIL") for k, v in rules.items()}
    rep["result"] = "PASS" if all(rules.values()) else "FAIL"
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(rep, fh, indent=1)
        fh.write("\n")
    print(rep["result"], rep["rules"])
    for n in NAMES:
        r = rep["icons"][n]
        if "skipped" in r:
            print("%-8s skipped: %s" % (n, r["skipped"]))
            continue
        print("%-8s margins %s centroid %.1f,%.1f owned %.1f locked %.1f alt %.1f narrow %s (disc %s) light %.1f "
              "ring %.1f/%.1f dark %.1f" % (
                  n, r["alpha_bounds"]["margins_left_right_top_bottom"], r["centroid"]["x"], r["centroid"]["y"],
                  r["contrast"]["rule_49_area_owned"], r["contrast"]["rule_49_area_locked"],
                  r["contrast"]["all"]["49_area_locked_d4dddac0"]["median_diff"],
                  r["narrow"]["longest_removed_piece_texels"], r["narrow"]["largest_disc_passing_texels"],
                  r["light"]["lead"], r["contours"]["ring_median_luma"], r["contours"]["interior_median_luma"],
                  r["contours"]["darkest_visible_luma"]))
    print("weights", wr, "gaps", rep["bar_mock_gaps_px_49"])
    sys.exit(0 if rep["result"] == "PASS" else 1)


if __name__ == "__main__":
    main()
