"""ENV-003 EC001 encoding study (Fable): sheet and colour table. Run from the repo root:

  python3 ec001_sheet.py <delivered.glb> <study.glb> <delivered frames dir> <study frames dir> <out dir>

<delivered.glb> is birch_b005/birch_b005.glb. <study.glb> is the copy ec001_reencode.py wrote (its two images
sRGB-encoded, nothing else changed). The two frame folders hold b005_color_close, b005_warm_close and b005_bark_color
from render_birch_b005.py, one folder per GLB, same samples. The approved reference is read from Codex's branch with
`git cat-file` at run time and is not stored; crops of it appear inside the sheet.

Writes <out dir>/ec001_sheet.png and <out dir>/ec001_colours.json.

Colour table, method. Texels: darkest, lightest and mean of each embedded image, read from the two GLBs. Frames:
inside one window per image the pixels of a class are sorted by luminance and the mean colour is taken in a band of
6 points round each percentile. Leaf pixels: yellow-green (g > 1.25 b, r > 0.75 g, r + g + b > 150); windows are the
birch crown, reference crop (0, 100, 440, 400) and frame (120, 20, 640, 450). Bark pixels: pale and slightly warm
(least channel over 90, spread under 0.4 of the largest channel, r - b over 0.05 r); windows are the trunks,
reference crop (150, 300, 330, 600) and frame (282, 250, 442, 620); bark is measured in the neutral frame only,
because the warm light tints the grey ground into the class.

Limits. The reference windows also hold lawn, shrubs and blur that pass the rules. The frames are Blender renders
under stand-in lights, not Godot frames. The table says how the two encodings sit against the painting under those
lights, no more.
"""
import io
import json
import os
import struct
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

GLB_D, GLB_S, DIR_D, DIR_S, OUT = sys.argv[1:6]
os.makedirs(OUT, exist_ok=True)
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
REF_BOX = (1400, 620, 2048, 1270)
ref_birch = ref.crop(REF_BOX)
LUM = np.array([0.2126, 0.7152, 0.0722])
HEX = lambda c: "%02X%02X%02X" % tuple(int(round(float(v))) for v in c)


def texels(path):
    data = open(path, "rb").read()
    jl = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20:20 + jl])
    bin0 = 20 + jl + 8
    out = {}
    for im in doc["images"]:
        bv = doc["bufferViews"][im["bufferView"]]
        off = bin0 + bv.get("byteOffset", 0)
        px = np.asarray(Image.open(io.BytesIO(data[off:off + bv["byteLength"]])).convert("RGB")).reshape(-1, 3).astype(float)
        lum = px @ LUM
        out[im["name"]] = {"darkest": HEX(px[lum.argmin()]), "lightest": HEX(px[lum.argmax()]), "mean": HEX(px.mean(0))}
    return out


def classes(im, box, kind):
    px = np.asarray(im.crop(box)).astype(float).reshape(-1, 3)
    r, g, b = px[:, 0], px[:, 1], px[:, 2]
    if kind == "leaf":
        m = (g > 1.25 * b) & (r > 0.75 * g) & (px.sum(1) > 150)
    else:
        m = (px.min(1) > 90) & ((px.max(1) - px.min(1)) < 0.4 * px.max(1)) & ((r - b) > 0.05 * r)
    px = px[m]
    lum = px @ LUM
    out = {"pixels": int(len(px))}
    for q in (10, 25, 50, 75, 90):
        lo, hi = np.percentile(lum, q - 3), np.percentile(lum, q + 3)
        out["p%d" % q] = HEX(px[(lum >= lo) & (lum <= hi)].mean(0))
    return out


def frame(d, name):
    return Image.open(os.path.join(d, name + ".png")).convert("RGB")


LEAF_REF, LEAF_FR = (0, 100, 440, 400), (120, 20, 640, 450)
BARK_REF, BARK_FR = (150, 300, 330, 600), (282, 250, 442, 620)
rep = {"method": "see ec001_sheet.py", "reference_crop": list(REF_BOX),
       "texels": {"as_delivered": texels(GLB_D), "study_srgb_encoded": texels(GLB_S)},
       "authored": {"palette_stops": ["5E7A2A", "86A034", "AEBB3C", "CDD044", "E0DA50", "ECE570"],
                    "bark": {"ivory": "ECE6D8", "warm": "D8CDB8", "band": "CFC6B6", "fleck": "4A3F37"}},
       "leaf": {"reference": classes(ref_birch, LEAF_REF, "leaf")},
       "bark": {"reference": classes(ref_birch, BARK_REF, "bark")}}
for tag, d in (("as_delivered", DIR_D), ("study_srgb_encoded", DIR_S)):
    for light, name in (("neutral", "b005_color_close"), ("warm", "b005_warm_close")):
        rep["leaf"]["%s_%s" % (tag, light)] = classes(frame(d, name), LEAF_FR, "leaf")
    rep["bark"]["%s_neutral" % tag] = classes(frame(d, "b005_color_close"), BARK_FR, "bark")
json.dump(rep, open(os.path.join(OUT, "ec001_colours.json"), "w"), indent=1)
for kind in ("leaf", "bark"):
    for who, row in rep[kind].items():
        print("%-5s %-28s %s" % (kind, who, "  ".join("%s %s" % (k, v) for k, v in row.items())))

# ---- sheet
PAD, LAB, BG, FG = 10, 18, (24, 24, 24), (236, 236, 236)
CUT = (100, 0, 700, 660)                                           # the birch inside the 900 by 760 close frames
ref_trunk = ref.crop((1560, 900, 1730, 1240))
ref_trunk = ref_trunk.resize((round(170 * 400 / 212), round(340 * 400 / 212)), Image.LANCZOS)
rows = [
    [("approved reference, its own pixels (crop %d,%d to %d,%d)" % REF_BOX, ref_birch),
     ("B005 as delivered, neutral light", frame(DIR_D, "b005_color_close").crop(CUT)),
     ("B005, same mesh, colours as authored (study), neutral light", frame(DIR_S, "b005_color_close").crop(CUT))],
    [("approved reference again, for the warm row", ref_birch),
     ("B005 as delivered, approximate warm light", frame(DIR_D, "b005_warm_close").crop(CUT)),
     ("B005, colours as authored (study), approximate warm light", frame(DIR_S, "b005_warm_close").crop(CUT))],
    [("reference trunks enlarged to 400 px per metre", ref_trunk),
     ("bare trunks as delivered, neutral, 400 px per metre", frame(DIR_D, "b005_bark_color")),
     ("bare trunks, colours as authored (study)", frame(DIR_S, "b005_bark_color"))]]
head = ["ENV-003 EC001: what the colour-encoding slip costs on the birch. B005's two images hold linear numbers in "
        "sRGB images (left column of renders).",
        "The study column applies the sRGB curve to those two images and changes nothing else. 212 px per metre in "
        "rows 1 and 2. Blender renders, Standard view, stand-in lights; not Godot frames.",
        "Lightest bark texel: authored ECE6D8, delivered D6CAAF. Lightest palette texel: authored FBEE70 (top stop "
        "ECE570 with the builder's tip gain), delivered F5DA29. A study, not an asset: no GLB is delivered with it."]
W = max(sum(im.width for _, im in row) + PAD * (len(row) + 1) for row in rows)
H = PAD + 16 * len(head) + sum(max(im.height for _, im in row) + LAB + PAD for row in rows) + PAD
sheet = Image.new("RGB", (W, H), BG)
dr = ImageDraw.Draw(sheet)
y = PAD
for line in head:
    dr.text((PAD, y), line, fill=FG)
    y += 16
for row in rows:
    x = PAD
    for label, im in row:
        dr.text((x, y), label, fill=FG)
        sheet.paste(im, (x, y + LAB))
        x += im.width + PAD
    y += max(im.height for _, im in row) + LAB + PAD
sheet.save(os.path.join(OUT, "ec001_sheet.png"), optimize=True)
print("sheet", sheet.size)
