"""Camp E020 rig mock sheet (Fable). Evidence only: render previews, no asset, no Godot setting, no Godot frame.

  python3 camp_e020_rig_mock_sheet.py <warm_retoned.png> <e020_linear.png> <e020_filmic.png> <out.png>

All three inputs come from camp_size_mock.py with the same arguments and the re-toned oak and pine copies of the
paint mock: the first with MOCK_LIGHT=warm, the other two with MOCK_LIGHT=e020 and MOCK_TONEMAP=linear or filmic.
The sheet stacks them and prints the crown bands and the sand colours of each beside the same measures of the
approved reference. The reference is read from Codex's branch with git at run time, and no pixel of it is stored.
Boxes are in reference pixels (2048 by 1270), picked by eye. The birch boxes differ between the reference and our
frames, because the crowns do not sit in the same place; each lies inside one mass of leaves.
"""
import sys, io, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

warm, lin, film, out = sys.argv[1:5]
REF_W, REF_H = 2048, 1270
PW = 1024
PH = round(PW * REF_H / REF_W)
BG, FG = (34, 34, 34), (232, 232, 232)
try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
except OSError:
    FONT = ImageFont.load_default()
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
W = np.array([0.2126, 0.7152, 0.0722])
POINTS = (0.10, 0.25, 0.50, 0.75, 0.90)
# what, box in the reference, box in our frames
CROWNS = [("oak crown", (70, 200, 400, 400), (70, 200, 400, 400)),
          ("pine crown", (1690, 200, 1890, 440), (1690, 200, 1890, 440)),
          ("birch, one mass", (1650, 710, 1780, 810), (1510, 720, 1620, 820))]
# sand boxes: the reference's, the warm rig's (the light mock's boxes), the e020 rig's (its shadows fall elsewhere)
SAND = {"sun": ([(800, 507, 853, 533), (1093, 747, 1147, 773)], [(1093, 747, 1147, 773)], [(700, 700, 780, 760)]),
        "shadow": ([(1233, 553, 1280, 580), (953, 789, 1013, 808)], [(992, 699, 1045, 725)], [(962, 738, 1028, 764)])}


def bands(im, box):
    k = im.width / REF_W
    a = np.asarray(im.crop(tuple(round(v * k) for v in box))).reshape(-1, 3).astype(float)
    a = a[np.argsort(a @ W)]
    n = len(a)
    return [a[max(0, int((q - 0.04) * n)):int((q + 0.04) * n) + 1].mean(0) for q in POINTS]


def mean(im, boxes):
    k = im.width / REF_W
    return np.concatenate([np.asarray(im.crop(tuple(round(v * k) for v in b))).reshape(-1, 3)
                           for b in boxes]).astype(float).mean(0)


def hexs(c):
    return "#%02X%02X%02X" % tuple(int(round(v)) for v in c)


def lum(c):
    return float(np.asarray(c) @ W)


ims = [("warm rig", Image.open(warm).convert("RGB")), ("E020 numbers, linear", Image.open(lin).convert("RGB")),
       ("E020 numbers, filmic", Image.open(film).convert("RGB"))]
rows = []
for what, rbox, obox in CROWNS:
    r = [("reference", bands(ref, rbox))] + [(n, bands(im, obox)) for n, im in ims]
    rows.append((what, r))
    for n, b in r:
        print("BANDS %-16s %-22s %s  luma %s" % (what, n, " ".join(hexs(c) for c in b),
                                               " ".join("%3d" % round(lum(c)) for c in b)))
sand = []
for i, (n, im) in enumerate([("reference", ref)] + ims):
    sel = 0 if i == 0 else (1 if i == 1 else 2)
    s, sh = mean(im, SAND["sun"][sel]), mean(im, SAND["shadow"][sel])
    sand.append((n, s, sh, lum(sh) / lum(s)))
    print("SAND  %-22s sun %s  shadow %s  shadow over sun %.2f" % (n, hexs(s), hexs(sh), lum(sh) / lum(s)))

M, CAP = 12, 28
TXT = [
    "Camp E020 rig mock. The paint mock's frame (re-toned oak and pine) under three Blender rigs. Same scene, camera "
    "and assets.",
    "A: the warm rig. Its fill is a sky, and the crowns shade themselves from it.",
    "B and C: a rig built from the numbers Codex recorded for its native E020 light: sun ffe7bd at 1.45, rotation "
    "(-43, -40, 0), angular size 5.5,",
    "ambient 0.75 as a flat term with a weak short occlusion. B has no tone curve. C has Godot's filmic curve at "
    "white 1.0.",
    "Assumed, not known: the ambient colour (c7d6cf), the tone curve, the strength of the occlusion. Not a Godot "
    "frame and not compared with one.",
    "The ground is my mock ground. Luma at the 10, 25, 50, 75, 90 % points, reference / A / B / C:",
]
for what, r in rows:
    TXT.append("   %s:  " % what + "  /  ".join(" ".join("%d" % round(lum(c)) for c in b) for _, b in r))
TXT.append("Sand in the sun, sand in shadow, shadow over sun:")
lab = ["reference", "A", "B", "C"]
for i in (0, 2):
    TXT.append("   " + ";   ".join("%s %s %s %.2f" % (lab[j], hexs(sand[j][1]), hexs(sand[j][2]), sand[j][3])
                                   for j in (i, i + 1)))
HEAD = 8 + 16 * len(TXT) + 8
sheet = Image.new("RGB", (PW + 2 * M, HEAD + 3 * (PH + CAP) + M), BG)
d = ImageDraw.Draw(sheet)
for i, ln in enumerate(TXT):
    d.text((M, 8 + 16 * i), ln, fill=FG, font=FONT)
y = HEAD
for cap, (n, im) in zip(("A. Warm rig (the paint mock's panel B).",
                         "B. Rig from the E020 numbers, no tone curve.",
                         "C. Rig from the E020 numbers, filmic curve at white 1.0."), ims):
    d.text((M, y), cap, fill=FG, font=FONT)
    panel = im.resize((PW, PH), Image.LANCZOS)
    pd = ImageDraw.Draw(panel)
    for _, _, obox in CROWNS:
        pd.rectangle(tuple(round(v * PW / REF_W) for v in obox), outline=(255, 255, 255), width=1)
    sheet.paste(panel, (M, y + 18))
    y += PH + CAP
sheet.save(out)
print("wrote", out, sheet.size)
