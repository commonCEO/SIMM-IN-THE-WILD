"""ENV-003 B007 review sheets (Fable). Run from the repo root after render_birch_b007.py, b007_stem_gap.py,
birch_cover_pass.py and b007_colour_compare.py:

  python3 b007_sheet.py <birch_b007 dir> <frames dir> <birch_b006 dir>

Reads the frames of render_birch_b007.py from <frames dir>, <birch_b007 dir>/stem_gap/, <birch_b007 dir>/coverage/,
<birch_b007 dir>/colour_compare_b007.json, the palette image inside <birch_b007 dir>/birch_b007.glb and B006's
coverage maps from <birch_b006 dir>/coverage/. The approved reference is read from Codex's branch with
`git cat-file` at run time and is not stored here; a crop of its twin birch appears in the views sheet. Writes three
sheets into <birch_b007 dir>:
  b007_sheet_views.png   the comparison sheet: the reference's twin birch beside B006 and B007 at the reference's
                         scale (composition view), then B006 (left) and B007 (right) under one camera in the native
                         projection, the composition view, the reverse, side and low views, in neutral, warm and clay
  b007_sheet_detail.png  close: the crown, its tips and the low bunches of B006 and B007 at 300 px per metre in neutral and
                         warm light, both trees from behind at the reference's scale, and the wood proof (foliage
                         hidden) of both with their difference
  b007_sheet_cover.png   stems, gaps, silhouette and palette: the ID maps of b007_stem_gap.py (wood red, foliage
                         green, windows blue, the deepest dip of the upper outline white) with their numbers, the
                         coverage maps of B006 and B007, and the leaf colours by percentile of the reference, B006
                         and B007 with B007's palette image
All frames are Blender renders under stand-in lights. None is a Godot frame.
"""
import io
import json
import os
import struct
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

D, R, D5 = sys.argv[1], sys.argv[2], sys.argv[3]
BG, FG, LBL = (28, 28, 28), (230, 230, 230), 22
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")


def row_sheet(rows, header=()):
    W = max(sum(im.width for _, im in r) + 10 * (len(r) + 1) for r in rows)
    H = 8 + 15 * len(header) + sum(max(im.height for _, im in r) + LBL + 10 for r in rows)
    g = Image.new("RGB", (W, H), BG)
    dr = ImageDraw.Draw(g)
    for i, ln in enumerate(header):
        dr.text((10, 6 + 15 * i), ln, fill=FG)
    y = 8 + 15 * len(header)
    for r in rows:
        x = 10
        for label, im in r:
            dr.text((x, y + 4), label, fill=FG)
            g.paste(im, (x, y + LBL))
            x += im.width + 10
        y += max(im.height for _, im in r) + LBL + 10
    return g


def frame(name, d=None):
    return Image.open(os.path.join(d or R, name + ".png")).convert("RGB")


def to_h(im, h):
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


cc = json.load(open(os.path.join(D, "colour_compare_b007.json")))["leaf"]
sg = json.load(open(os.path.join(D, "stem_gap", "stem_gap_b007.json")))["views"]
c6 = json.load(open(os.path.join(D, "coverage", "b007_cover.json")))["views"]
c5 = json.load(open(os.path.join(D5, "coverage", "b006_cover.json")))["views"]


def leaf_line(key, label):
    r = cc[key]
    return "%s: p5 %s  p50 %s  p90 %s  p97 %s  luminance over 150: %.1f %%  r/g %.3f" % (
        label, r["p5"], r["p50"], r["p90"], r["p97"], 100 * r["share_luminance_over_150"], r["mean_r_over_g"])


# ---------------------------------------------------------------- views
crop = ref.crop((1400, 620, 2048, 1270))
H1 = 650
views = row_sheet([
    [("approved reference, twin birch (crop of x 1400-2048, y 620-1270)", crop),
     ("B006, composition view, neutral, 212 px/m", to_h(frame("b006_color_comp"), H1)),
     ("B007, composition view, neutral, 212 px/m", to_h(frame("b007_color_comp"), H1)),
     ("B007, composition view, warm", to_h(frame("b007_warm_comp"), H1))],
    [("native projection (39.8 down), neutral: B006 left, B007 right, 112.5 px/m", frame("pair_color_native")),
     ("native projection, approximate warm light", frame("pair_warm_native"))],
    [("native projection, clay", frame("pair_clay_native")),
     ("composition view (35.7 down, 12 yaw), neutral", frame("pair_color_comp"))],
    [("composition view, warm", frame("pair_warm_comp")),
     ("composition view, clay", frame("pair_clay_comp"))],
    [("reverse (yaw 180), neutral: B007 now on the left", frame("pair_color_reverse")),
     ("reverse, clay", frame("pair_clay_reverse"))],
    [("side (yaw 90), neutral: B006 behind on the right, B007 in front on the left", frame("pair_color_side")),
     ("side, clay", frame("pair_clay_side"))],
    [("low (10 down), neutral", frame("pair_color_low")), ("low, clay", frame("pair_clay_low"))],
], header=("ENV-003 B007 twin birch (Fable): B006's wood and lobe layout, shorter staggered tips, broken domes, low bunches on their branches. Blender Cycles under "
           "stand-in lights, not Godot frames. Stand-in figure 1.40 m, ruler 2.0 m in 10 cm bands.",
           leaf_line("reference, all four windows", "leaf colours, reference (four windows in the birch)"),
           leaf_line("b006, b006_color_comp", "leaf colours, B006, composition view, neutral"),
           leaf_line("b007, b007_color_comp", "leaf colours, B007, composition view, neutral")))
views.save(os.path.join(D, "b007_sheet_views.png"), optimize=True)

# ---------------------------------------------------------------- detail
w5, w6 = np.asarray(frame("wood_clay_b006")).astype(int), np.asarray(frame("wood_clay_b007")).astype(int)
diff = np.abs(w5 - w6).max(2)
ndiff = int((diff > 0).sum())
dimg = Image.fromarray(np.where(diff[:, :, None] > 0, [255, 60, 60], [40, 40, 40]).astype(np.uint8))
detail = row_sheet([
    [("B006, crown and low bunches, neutral, 300 px/m", frame("detail_color_b006")),
     ("B007, crown and low bunches, neutral, 300 px/m", frame("detail_color_b007"))],
    [("B006, warm", frame("detail_warm_b006")), ("B007, warm", frame("detail_warm_b007"))],
    [("B006 from behind, 212 px/m", to_h(frame("b006_color_reverse"), 660)),
     ("B007 from behind", to_h(frame("b007_color_reverse"), 660))],
    [("wood proof, B006 (foliage hidden), 300 px/m", frame("wood_clay_b006")),
     ("wood proof, B007", frame("wood_clay_b007")),
     ("difference: %d of %d pixels differ" % (ndiff, diff.size), dimg)],
], header=("ENV-003 B007 detail (Fable). Blender Cycles under stand-in lights, not Godot frames.",))
detail.save(os.path.join(D, "b007_sheet_detail.png"), optimize=True)


# ---------------------------------------------------------------- stems, gaps, silhouette, palette
def sg_lines(view, tag):
    r = sg[view][tag]
    w, s, o = r["windows"], r["stems_20_to_60_pct"], r["open_in_upper_crown"]
    return ("%s %s: open in the upper crown %.3f m2 (%.1f %% of the row spans); windows %d, %.3f m2, largest %.3f m2"
            % (tag.upper(), view, o["m2"], 100 * o["share_of_row_spans"], w["count"], w["total_m2"], w["largest_m2"]),
            "      stems 20-60 %% of height: left %.3f m2, right %.3f m2; deepest dip in the upper outline %.3f m; "
            "wood share by height band %s" % (s["left_m2"], s["right_m2"], r["top_dip_m"],
                                              " / ".join("%.2f" % b["wood_share_of_tree_px"] for b in r["wood_by_height"])),
            "      wood ends exposed: %d of %d %s" % (r["wood_ends"]["counts"]["exposed"], len(r["wood_ends"]["each"]),
                                                    ", ".join(r["wood_ends"]["exposed"])))


def swatches(key, label):
    r = cc[key]
    im = Image.new("RGB", (6 * 70, 50), BG)
    dr = ImageDraw.Draw(im)
    for i, q in enumerate(("p5", "p25", "p50", "p75", "p90", "p97")):
        h = r[q]
        dr.rectangle((i * 70, 0, i * 70 + 66, 34), fill=tuple(int(h[k:k + 2], 16) for k in (0, 2, 4)))
        dr.text((i * 70 + 2, 36), "%s %s" % (q, h), fill=FG)
    return (label, im)


g = open(os.path.join(D, "birch_b007.glb"), "rb").read()
jl = struct.unpack_from("<I", g, 12)[0]
gj = json.loads(g[20:20 + jl])
b0 = 20 + jl + 8
pimg = next(i for i in gj["images"] if i["name"] == "birch_foliage_palette")
bv = gj["bufferViews"][pimg["bufferView"]]
pal = Image.open(io.BytesIO(g[b0 + bv.get("byteOffset", 0):b0 + bv.get("byteOffset", 0) + bv["byteLength"]])).convert("RGB")
pal = pal.resize((pal.width * 26, pal.height * 10), Image.NEAREST)
SG = 480
lines = ["ENV-003 B007 stems, gaps and palette (Fable). ID renders at 212 px/m (b007_stem_gap.py), shown at 480 px. "
         "Blender renders, not Godot frames."]
for view in ("native", "composition"):
    for tag in ("b006", "b007"):
        lines.extend(sg_lines(view, tag))
cov_line = lambda tag, c: "coverage %s (birch_cover_pass.py, B006's box): core share front %.3f, ref %.3f, alt %.3f; see-through front %.3f, ref %.3f, alt %.3f" % (
    tag, c["front"]["core_share"], c["ref"]["core_share"], c["alt"]["core_share"],
    c["front"]["see_through_share"], c["ref"]["see_through_share"], c["alt"]["see_through_share"])
lines += [cov_line("B006", c5), cov_line("B007", c6)]
cover = row_sheet([
    [("B006, native: wood red, foliage green, windows blue", to_h(frame("stem_gap_native_b006", os.path.join(D, "stem_gap")), SG)),
     ("B007, native", to_h(frame("stem_gap_native_b007", os.path.join(D, "stem_gap")), SG)),
     ("B006, composition", to_h(frame("stem_gap_composition_b006", os.path.join(D, "stem_gap")), SG)),
     ("B007, composition", to_h(frame("stem_gap_composition_b007", os.path.join(D, "stem_gap")), SG))],
    [("B006 coverage, front", to_h(frame("b006_cover_front", os.path.join(D5, "coverage")), SG)),
     ("B007 coverage, front", to_h(frame("b007_cover_front", os.path.join(D, "coverage")), SG)),
     ("B006 coverage, 42 down", to_h(frame("b006_cover_ref", os.path.join(D5, "coverage")), SG)),
     ("B007 coverage, 42 down", to_h(frame("b007_cover_ref", os.path.join(D, "coverage")), SG))],
    [swatches("reference, all four windows", "reference birch, leaf pixels by luminance"),
     swatches("b006, b006_color_comp", "B006, composition, neutral"),
     swatches("b007, b007_color_comp", "B007, composition, neutral")],
    [swatches("b006, b006_warm_comp", "B006, composition, warm"),
     swatches("b007, b007_warm_comp", "B007, composition, warm"),
     ("B007 palette image (16 by 8, columns dark to light, rows leaf base to tip)", pal)],
], header=tuple(lines))
cover.save(os.path.join(D, "b007_sheet_cover.png"), optimize=True)
print("SHEETS", views.size, detail.size, cover.size, "wood pixels differing:", ndiff)
