"""ENV-003 B005 review sheets (Fable). Run from the repo root after render_birch_b005.py:

  python3 b005_sheet.py <birch_b005 dir>

Reads <dir>/renders/*.png and <dir>/birch_b005.glb (for the embedded bark image). The approved reference is read
from Codex's branch with `git cat-file` at run time and is not stored here; crops of it appear inside the sheets
for comparison. Writes three sheets into <dir>:
  b005_sheet_views.png     the comparison sheet: reference crop at its own scale, then B005 at the same scale in
                           both review views, in clay and colour, under the neutral and the approximate warm light
  b005_sheet_gameplay.png  the reference reduced to the native camera's scale beside B004 and B005 under one
                           camera at that scale, in both review views
  b005_sheet_bark.png      the reference's trunks enlarged, B005's bare trunks with the delivered bark and with a
                           UV checker in its place, and one tile of the bark image
All frames are Blender renders under stand-in lights. None is a Godot frame.
"""
import io
import json
import os
import struct
import subprocess
import sys

from PIL import Image, ImageDraw

D = sys.argv[1]
R = os.path.join(D, "renders")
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


def frame(name):
    return Image.open(os.path.join(R, name + ".png")).convert("RGB")


def tag(im, text, xy):
    """a small label inside a frame, on a dark plate"""
    im = im.copy()
    dr = ImageDraw.Draw(im)
    w = dr.textlength(text)
    dr.rectangle((xy[0] - 3, xy[1] - 2, xy[0] + w + 3, xy[1] + 12), fill=(20, 20, 20))
    dr.text(xy, text, fill=(240, 240, 240))
    return im


def glb_image(name):
    data = open(os.path.join(D, "birch_b005.glb"), "rb").read()
    jl = struct.unpack_from("<I", data, 12)[0]
    gj = json.loads(data[20:20 + jl])
    bin0 = 20 + jl + 8
    for im in gj["images"]:
        if im["name"] == name:
            bv = gj["bufferViews"][im["bufferView"]]
            off = bin0 + bv.get("byteOffset", 0)
            return Image.open(io.BytesIO(data[off:off + bv["byteLength"]])).convert("RGB")
    raise SystemExit("no image %s in the GLB" % name)


layout = json.load(open(os.path.join(R, "b005_frame_layout.json")))
SAMPLES = layout["samples"]
FIG = "1.35 m stand-in"

# ---- views: the comparison sheet
ref_birch = ref.crop((1400, 620, 2048, 1270))                      # the birch at the reference's own 212 px per metre
views = row_sheet(
    [[("approved reference, its own pixels (crop 1400,620 to 2048,1270)", ref_birch),
      ("B005 colour, close view (35.7 degrees down), neutral light", tag(frame("b005_color_close"), FIG, (690, 300))),
      ("B005 clay, close view", tag(frame("b005_clay_close"), FIG, (690, 300)))],
     [("B005 colour, close view, approximate warm light", frame("b005_warm_close")),
      ("B005 colour, low view (10 degrees down), neutral light", tag(frame("b005_color_low"), FIG, (690, 330))),
      ("B005 clay, low view", tag(frame("b005_clay_low"), FIG, (690, 330)))],
     [("B005 colour, low view, approximate warm light", frame("b005_warm_low")),
      ("B005 colour, the close view from behind, neutral light", frame("b005_color_rear"))]],
    ["ENV-003 B005 birch beside the approved reference at the reference's scale: 212 px per metre in every frame "
     "(the reference's player is 269 px tall, the 1.35 m stand-in 261 px). Ruler 2.0 m, bands of 10 cm.",
     "Blender renders of the exported GLB, %d samples, Standard view. Neutral: white sun of strength pi from the "
     "native sun's direction, white ambient 0.5. Approximate warm: sun ffe7bd at 1.45 pi and a sky gradient of the "
     "native colours; assumed, not Godot." % SAMPLES])
views.save(os.path.join(D, "b005_sheet_views.png"))

# ---- gameplay size: reference reduced to the native camera's scale, B004 and B005 under one camera
k = 112.5 / 212.0
box = (1100, 380, 2048, 1270)
ref_small = ref.crop(box)
ref_small = ref_small.resize((round(ref_small.width * k), round(ref_small.height * k)), Image.LANCZOS)
pair = lambda n: tag(tag(tag(frame(n), "B004", (150, 40)), "B005", (640, 40)), FIG, (400, 430))
game = row_sheet(
    [[("approved reference reduced to 112.5 px per metre (crop 1100,380 to 2048,1270)", ref_small),
      ("colour, close view (35.7 degrees down)", pair("pair_color_close")),
      ("clay, close view", pair("pair_clay_close"))],
     [("colour, low view (10 degrees down)", pair("pair_color_low")),
      ("clay, low view", pair("pair_clay_low"))]],
    ["ENV-003 B005 at gameplay size: 112.5 px per metre, the native camera's scale (size 8 on 900 px). B004 on the "
     "left and B005 on the right under one orthographic camera, each in its own orientation; a 1.35 m stand-in "
     "between them; ruler 2.0 m.",
     "Blender renders of the two exported GLBs, %d samples, neutral light, Standard view. Not Godot frames." % SAMPLES])
game.save(os.path.join(D, "b005_sheet_gameplay.png"))

# ---- bark
kb = 400 / 212.0
ref_trunk = ref.crop((1560, 900, 1730, 1240))
ref_trunk = ref_trunk.resize((round(ref_trunk.width * kb), round(ref_trunk.height * kb)), Image.LANCZOS)
tile = glb_image("birch_bark_b005")
tile = tile.resize((tile.width * 3 // 2, tile.height * 3 // 2), Image.LANCZOS)
bark = row_sheet(
    [[("reference trunks enlarged to 400 px per metre", ref_trunk),
      ("B005 trunks, delivered bark, low view", frame("b005_bark_color")),
      ("the same frame with a UV checker in place of the bark", frame("b005_bark_checker")),
      ("bark image, one tile (256 by 512 px, shown at 1.5 times)", tile)]],
    ["ENV-003 B005 bark at 400 px per metre. The bark image tiles twice round every ring and once per 1.4 m along "
     "the wood. Checker: four columns and sixteen rows per tile, each column its own hue, rows alternate light and "
     "dark,",
     "so a row is 8.75 cm of wood and four columns are half a ring. The ladders run up each trunk and each branch "
     "without a jump; the bark changes segment along face edges where a branch leaves a trunk."])
bark.save(os.path.join(D, "b005_sheet_bark.png"))
print("sheets", views.size, game.size, bark.size)
