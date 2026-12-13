"""ENV-005 PB001 comb study sheet (Fable). A study, not a delivery. Run from the repo root:

  python3 pb001_comb_study_sheet.py <pine_pb001 dir> <trial frames dir> <trial colour json> <trial check json> <out png>

Puts the delivered PB001 beside one study build whose boughs end in a comb of fingers, with the approved
reference's mid-right pine. The delivered frames are the packet's own (<pine_pb001 dir>/renders). The trial
frames come from render_pine_pb001.py on the study build. The reference is read from Codex's branch with
`git cat-file` at run time and only a crop of it appears in the sheet.
"""
import io
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

P, R, CJ, KJ, OUT = sys.argv[1:6]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
if ref.size != (2048, 1270):
    raise SystemExit("the reference is %s, not 2048 by 1270" % (ref.size,))
CROP = (1570, 60, 1990, 640)
H1 = 720
painted = ref.crop(CROP)
painted = painted.resize((int(round(painted.width * H1 / painted.height)), H1), Image.LANCZOS)

try:
    F, FB = ImageFont.load_default(17), ImageFont.load_default(21)
except TypeError:
    F = FB = ImageFont.load_default()
BG, FG, DIM = (22, 22, 22), (235, 235, 235), (170, 170, 170)

trial = json.load(open(CJ))
own = json.load(open(os.path.join(P, "colour_compare_pb001.json")))
chk = json.load(open(KJ))
own_chk = json.load(open(os.path.join(P, "check_pb001.json")))
lum = lambda h: int(round(0.2126 * int(h[0:2], 16) + 0.7152 * int(h[2:4], 16) + 0.0722 * int(h[4:6], 16)))


def tones(d):
    return ", ".join("p%s %d" % (q, lum(d["p" + q])) for q in ("50", "75", "90", "97")) + \
        ", %.1f %% over 120" % d["over_luminance_120_percent"]


def rules(c):
    r = c["rules"] if "rules" in c else c
    r = {k: v for k, v in r.items() if isinstance(v, dict) and "pass" in v}
    bad = [k for k, v in r.items() if not v["pass"]]
    return len(r) - len(bad), len(r), bad, r


n_ok, n_all, bad, tr = rules(chk)
o_ok, o_all, _, orr = rules(own_chk)
tri = lambda r: r["budget"]["detail"]["total"]
rings = lambda r: r["no_rings"]["detail"]["pb001"]["mean_correlation"]
head = [
    "ENV-005 PB001 comb study. A study in scratch, not a delivery: no GLB of the study build is committed. Blender renders under stand-in lights, not Godot.",
    "Delivered PB001: fans with scalloped lobes on one grid. Study build: the same boughs, tiers, tuft, trunk, palette and bark, but every pad ends in a comb of parallel fingers"
    " with grid lines laid along them, and the paint puts the light on the fingers and holds the pads at mid green.",
    "Triangles: delivered %s, study %s (limit 40,000). check_pb001.py: delivered %d of %d rules, study %d of %d (fails: %s). Ring measure: delivered %.3f, study %.3f, PP001 0.367."
    % (format(tri(orr), ","), format(tri(tr), ","), o_ok, o_all, n_ok, n_all, ", ".join(bad) or "none", rings(orr), rings(tr)),
    "Luminance of the whole crown, warm stand-in light: painted window %s. Delivered %s. Study %s."
    % (tones(trial["reference"]["needles"]), tones(own["frames"]["pair_warm_native"]["pb001"]["needles_whole_crown"]),
       tones(trial["frames"]["pair_warm_native"]["pb001"]["needles_whole_crown"])),
    "Neutral light: delivered %s. Study %s."
    % (tones(own["frames"]["pair_color_native"]["pb001"]["needles_whole_crown"]),
       tones(trial["frames"]["pair_color_native"]["pb001"]["needles_whole_crown"])),
]


def frame(d, name):
    return Image.open(os.path.join(d, name + ".png")).convert("RGB")


PR = os.path.join(P, "renders")
row1 = [("painted pine of the approved reference (crop, enlarged)", painted),
        ("delivered PB001, close, warm", frame(PR, "close_warm_t1")), ("study build, close, warm", frame(R, "close_warm_t1")),
        ("delivered PB001, close, clay", frame(PR, "close_clay_t1")), ("study build, close, clay", frame(R, "close_clay_t1"))]
pairs = [("four test transforms at 112.5 px per metre, warm", "four_warm_pb001"), ("neutral light", "four_color_pb001"),
         ("clay", "four_clay_pb001")]
GAP, LAB = 10, 26
W = max(sum(im.width for _, im in row1) + GAP * (len(row1) - 1), 2 * 1380 + GAP) + 2 * GAP
HEAD = 16 + 26 * len(head)
Hh = HEAD + LAB + H1 + sum(LAB + 480 + GAP for _ in pairs) + 2 * GAP
sheet = Image.new("RGB", (W, Hh), BG)
dr = ImageDraw.Draw(sheet)
for i, line in enumerate(head):
    dr.text((GAP, 8 + 26 * i), line, fill=FG if i == 0 else DIM, font=FB if i == 0 else F)
x, y = GAP, HEAD
for lab, im in row1:
    dr.text((x + 2, y + 3), lab, fill=FG, font=F)
    sheet.paste(im, (x, y + LAB))
    x += im.width + GAP
y += LAB + H1 + GAP
for lab, name in pairs:
    for k, (who, d) in enumerate((("delivered PB001", PR), ("study build", R))):
        im = frame(d, name)
        xx = GAP + k * (1380 + GAP)
        dr.text((xx + 2, y + 3), "%s, %s" % (who, lab), fill=FG, font=F)
        sheet.paste(im, (xx, y + LAB))
    y += LAB + 480 + GAP
sheet.save(OUT)
print("STUDY_SHEET", sheet.size, OUT)
