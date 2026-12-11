"""Camp size mock sheet (Fable). Evidence only: render previews, no asset.

  python3 camp_size_mock_sheet.py <authored.png> <implied.png> <out.png>

Both inputs come from camp_size_mock.py (same layout, same camera). The sheet stacks them and draws over each the
outlines of where the approved reference shows the same objects. The outlines are boxes read by eye from the
reference at full resolution (2048 by 1270), within about 5 %. No pixel of the reference is stored.
"""
import sys
from PIL import Image, ImageDraw, ImageFont

authored, implied, out = sys.argv[1:4]
REF_W, REF_H = 2048, 1270
PW = 1280
PH = round(PW * REF_H / REF_W)
BG, FG, LINE = (34, 34, 34), (232, 232, 232), (255, 255, 255)
try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
except OSError:
    FONT = ImageFont.load_default()

# label, x0, y0, x1, y1 in reference pixels: the part of the object that the reference frame shows
BOXES = [
    ("oak", 0, 131, 493, 653),
    ("oak", 1233, 24, 1713, 380),
    ("pine", 1593, 83, 1960, 597),
    ("birch", 1407, 673, 1893, 1240),
    ("tent", 429, 376, 744, 653),
    ("workbench", 987, 393, 1229, 600),
    ("boulder", 1224, 593, 1403, 731),
    ("bush", 363, 683, 547, 867),
    ("bush", 563, 780, 720, 933),
    ("player", 837, 531, 949, 800),
]


def text(d, xy, lines, fill=FG):
    x, y = xy
    for ln in lines:
        d.text((x, y), ln, fill=fill, font=FONT)
        y += 17


def panel(path):
    im = Image.open(path).convert("RGB").resize((PW, PH), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    k = PW / REF_W
    for label, x0, y0, x1, y1 in BOXES:
        box = [round(x0 * k), round(y0 * k), round(x1 * k), round(y1 * k)]
        d.rectangle(box, outline=(0, 0, 0), width=4)
        d.rectangle([box[0] + 1, box[1] + 1, box[2] - 1, box[3] - 1], outline=LINE, width=2)
        tw = round(d.textlength("ref " + label, font=FONT)) + 8
        d.rectangle([box[0] + 3, box[1] + 3, box[0] + 3 + tw, box[1] + 21], fill=(0, 0, 0))
        d.text((box[0] + 7, box[1] + 4), "ref " + label, fill=LINE, font=FONT)
    return im


M, HEAD, CAP = 12, 70, 46
sheet = Image.new("RGB", (PW + 2 * M, HEAD + 2 * (PH + CAP) + M), BG)
d = ImageDraw.Draw(sheet)
text(d, (M, 8), [
    "Camp size mock. The held assets stand where the approved reference shows them. Each white outline is where the reference "
    "shows that object (read by eye, within about 5 %).",
    "The yellow figure is a plain 1.35 m stand-in for the player (1.35 m is the height in the game manifest). The frame is sized "
    "so that it stands as tall as the reference's player: 269 of 1270 rows.",
    "Close camera's pitch (35.7 degrees) and azimuth, orthographic. Blender only: flat two-colour ground, neutral light, three "
    "stand-in figures. Not a game scene, not tested in Godot, no asset.",
])
rows = [
    (authored, ["A. Every held asset at its delivered size: oak BK001, pine P005, birch B004, tent T002, workbench W004, rock R003, "
                "berry bush BR002.",
                "The trees are 1.9 times as tall as their outlines and the tent 1.8 to 2 times as large, so the camp the reference "
                "shows does not fit in the frame."]),
    (implied, ["B. The same layout at the sizes the reference implies beside the player: oak trunk study at 0.68, pine proportion "
               "study at 1.0 (both scratch studies, not assets),",
               "birch B004 at 0.65, tent T002 at 0.57, workbench W004 at 0.77, rock R003 at 0.83, berry bush BR002 at 1.0, 0.86 "
               "and 0.53."]),
]
y = HEAD
for path, cap in rows:
    text(d, (M, y), cap)
    sheet.paste(panel(path), (M, y + CAP - 6))
    y += PH + CAP
sheet.save(out)
print("wrote", out, sheet.size)
