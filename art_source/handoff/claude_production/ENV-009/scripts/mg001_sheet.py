"""ENV-009 MG001 sheets and colour measures (Fable). Pillow and numpy, pixel counting only. The approved reference is
read from Codex's branch with `git cat-file` at run time and not copied into this branch; the comparison sheet shows
crops of it.

  python3 mg001_sheet.py <render_dir> <out_dir>

Painting regions (Codex's 5d70a08 ask, full-size painting pixels): rock_foot x 1205-1245 y 665-715 (the small olive
tuft touching the boulder's left foot), meadow x 1340-1480 y 740-820 (the short grass just right of and below the
boulder), lip x 640-1000 y 840-960 and lip_right x 1000-1360 y 820-940 (the broken grassy lip along the bottom of the
clearing), tent x 560-800 y 560-700 (the short grass towards the tent, in the tent's shade). A first rock_foot box
(x 1150-1250, y 690-790) took in a pale pebble and was narrowed.

Measures:
  plant pixels   pixels with g > b + 25 and g >= 0.9 r (green and olive; the sand, the stone, the shadows on the sand
                 and the brown ground are out). Luma 0.2126 r + 0.7152 g + 0.0722 b, sRGB 0-255.
  painting       per region: plant pixels, luma p5/p25/p50/p75/p95, share under luma 40 (near black), median colour
  model          the same over the warm-light frames of the three pieces alone on the stand-in sand
                 (pieces_warm_native, pieces_warm_comp at 600 px per metre, and the two _play frames at 112.5)
Sheets:
  mg001_sheet_comparison.png  painting crops on top (rock foot, lip, tent grass); below, the temporary arrangement at
                              112.5 px per metre (native and comp, warm light; enlarged 3x by nearest neighbour), the
                              comp frame at 300 px per metre and the warm close frame
  mg001_sheet_views.png       the arrangement in clay and colour from native, comp, reverse and low at 300 px per metre
  mg001_sheet_pieces.png      the three pieces in clay and colour from native, comp, reverse and side, and each piece
                              close from the comp and reverse directions in clay and colour
"""
import sys, io, json, subprocess
import numpy as np
from PIL import Image, ImageDraw

RD, OUT = sys.argv[1], sys.argv[2]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
BG, FG, LBL = (28, 28, 28), (230, 230, 230), 24
REGIONS = {"rock_foot": (1205, 665, 1245, 715), "meadow": (1340, 740, 1480, 820), "lip": (640, 840, 1000, 960),
           "lip_right": (1000, 820, 1360, 940), "tent": (560, 560, 800, 700)}


def img(name):
    return Image.open(f"{RD}/{name}.png").convert("RGB")


def luma(a):
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def hexc(c):
    return "".join("%02X" % int(round(v)) for v in c)


def plant(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (g > b + 25) & (g >= 0.9 * r)


def stats(a):
    m = plant(a)
    if not m.any():
        return {"pixels": 0}
    Y = luma(a)[m]
    return {"pixels": int(m.sum()), "luma_p5_25_50_75_95": [round(float(np.percentile(Y, q)), 1) for q in (5, 25, 50, 75, 95)],
            "share_under_40": round(float((Y < 40).mean()), 4), "median_colour": hexc(np.median(a[m], axis=0))}


meas = {"painting": {}, "model_warm": {}}
for k, box in REGIONS.items():
    meas["painting"][k] = stats(np.asarray(ref.crop(box)).astype(np.float64))
for k in ("pieces_warm_native", "pieces_warm_comp", "pieces_warm_native_play", "pieces_warm_comp_play"):
    meas["model_warm"][k] = stats(np.asarray(img(k)).astype(np.float64))


def label(im, text, size=LBL):
    out = Image.new("RGB", (im.width, im.height + size + 8), BG)
    out.paste(im, (0, size + 8))
    ImageDraw.Draw(out).text((6, 4), text, fill=FG)
    return out


def grid(cells, cols, pad=8):
    w = max(c.width for c in cells)
    h = max(c.height for c in cells)
    rows = (len(cells) + cols - 1) // cols
    out = Image.new("RGB", (cols * w + (cols + 1) * pad, rows * h + (rows + 1) * pad), BG)
    for i, c in enumerate(cells):
        out.paste(c, (pad + (i % cols) * (w + pad), pad + (i // cols) * (h + pad)))
    return out


def fit(im, w, h, nearest=False):
    s = min(w / im.width, h / im.height)
    return im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))),
                     Image.NEAREST if nearest else Image.LANCZOS)


# comparison sheet
W, H = 560, 330
top = [label(fit(ref.crop((1130, 560, 1490, 800)), W, H), "painting: boulder and its foot (x 1130-1490, y 560-800)"),
       label(fit(ref.crop((620, 800, 1380, 980)), W, H), "painting: broken grassy lip (x 620-1380, y 800-980)"),
       label(fit(ref.crop((540, 540, 820, 720)), W, H), "painting: short grass towards the tent (x 540-820, y 540-720)")]
# play frames are 520 x 300 at 112.5 px/m; the arrangement sits round the middle
mid = [label(fit(img("set_warm_native").crop((150, 85, 370, 245)), W, H, True),
             "MG001 + R006, play scale 112.5 px/m, native 39.8 down, warm (3x nearest)"),
       label(fit(img("set_warm_comp").crop((150, 85, 370, 245)), W, H, True),
             "MG001 + R006, play scale 112.5 px/m, comp 35.7 down yaw 12, warm (3x nearest)"),
       label(fit(img("set_warm_close"), W, H), "MG001 + R006, 600 px/m, comp, warm")]
low = [label(fit(img("set_clay_native_300"), W, H), "arrangement clay, native, 300 px/m"),
       label(fit(img("set_color_native_300"), W, H), "arrangement colour, native, 300 px/m"),
       label(fit(img("set_color_comp_300"), W, H), "arrangement colour, comp, 300 px/m")]
sheet = grid(top + mid + low, 3)
ImageDraw.Draw(sheet).text((12, sheet.height - 22),
                           "MG001 short grass beside R006 (Fable). Cycles frames of the GLBs on a stand-in sand plane, not "
                           "Godot. Temporary arrangement for review only.", fill=FG)
sheet.save(f"{OUT}/mg001_sheet_comparison.png")

views = []
for view, tag in (("native", "native_300"), ("comp", "comp_300"), ("reverse", "reverse"), ("low", "low")):
    for kind in ("clay", "color"):
        views.append(label(fit(img("set_%s_%s" % (kind, tag)), 700, 364), "%s %s, 300 px/m" % (kind, view)))
grid(views, 2).save(f"{OUT}/mg001_sheet_views.png")

pcs = []
for view in ("native", "comp", "reverse", "side"):
    for kind in ("clay", "color"):
        pcs.append(label(fit(img("pieces_%s_%s" % (kind, view)), 760, 290),
                         "pieces %s %s, %s px/m" % (kind, view, 250 if view == "side" else 600)))
for piece in ("tuft", "crescent", "fringe"):
    for kind in ("clay", "color"):
        for view in ("comp", "reverse"):
            pcs.append(label(fit(img("%s_%s_%s_close" % (piece, kind, view)), 760, 460), "%s %s %s close" % (piece, kind, view)))
top8 = grid(pcs[:8], 4)
closes = grid(pcs[8:], 4)
both = Image.new("RGB", (max(top8.width, closes.width), top8.height + closes.height), BG)
both.paste(top8, (0, 0))
both.paste(closes, (0, top8.height))
both.save(f"{OUT}/mg001_sheet_pieces.png")
json.dump({"definitions": __doc__.split("\n\n", 2)[2].strip(), "measures": meas},
          open(f"{OUT}/mg001_colour_measures.json", "w"), indent=1)
print("SHEETS", json.dumps(meas))
