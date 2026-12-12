"""ENV-003 OP001 review sheets (Fable). Run from the repo root after render_oak_op001.py:

  python3 op001_sheet.py <oak_op001 dir>

Reads <dir>/renders/*.png and <dir>/oak_op001.glb (for the embedded bark image). The approved reference is read
from Codex's branch with `git cat-file` at run time and is not stored here; crops of it appear inside the sheets
for comparison. Writes three sheets into <dir>:
  op001_sheet_views.png     the comparison sheet: reference crop at its own scale, then OP001 at the same scale in
                            both review views, in clay and colour, under the neutral and the approximate warm light
  op001_sheet_gameplay.png  silhouette and gameplay size at the native camera's scale: the reference reduced to
                            that scale, the silhouette study and the finished tree beside the 1.35 m figure and
                            the tent stand-in, and the BK001 baseline beside OP001 under one camera
  op001_sheet_bark.png      the reference's trunk enlarged, OP001's bare trunk with the delivered bark and with a
                            UV checker in its place, and the bark image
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


def tags(im, items):
    for text, xy in items:
        im = tag(im, text, xy)
    return im


def glb_image(name):
    data = open(os.path.join(D, "oak_op001.glb"), "rb").read()
    jl = struct.unpack_from("<I", data, 12)[0]
    gj = json.loads(data[20:20 + jl])
    bin0 = 20 + jl + 8
    for im in gj["images"]:
        if im["name"] == name:
            bv = gj["bufferViews"][im["bufferView"]]
            off = bin0 + bv.get("byteOffset", 0)
            return Image.open(io.BytesIO(data[off:off + bv["byteLength"]])).convert("RGB")
    raise SystemExit("no image %s in the GLB" % name)


layout = json.load(open(os.path.join(R, "op001_frame_layout.json")))
SAMPLES = layout["samples"]
FIG = "1.35 m stand-in"

# ---- views: the comparison sheet. The reference's oak stands with its trunk's foot at pixel (213, 620); the image
# cuts its crown on the left.
ref_oak = ref.crop((0, 60, 640, 720))
views = row_sheet(
    [[("approved reference, its own pixels (crop 0,60 to 640,720; the image cuts the crown on the left)", ref_oak),
      ("OP001 colour, close view (35.7 degrees down), neutral light", tag(frame("op001_color_close"), FIG, (760, 330))),
      ("OP001 clay, close view", tag(frame("op001_clay_close"), FIG, (760, 330)))],
     [("OP001 colour, close view, approximate warm light", frame("op001_warm_close")),
      ("OP001 colour, low view (10 degrees down), neutral light", tag(frame("op001_color_low"), FIG, (760, 330))),
      ("OP001 clay, low view", tag(frame("op001_clay_low"), FIG, (760, 330)))],
     [("OP001 colour, low view, approximate warm light", frame("op001_warm_low")),
      ("OP001 colour, the close view from behind, neutral light", frame("op001_color_rear"))]],
    ["ENV-003 OP001 oak beside the approved reference at the reference's scale: 212 px per metre in every frame "
     "(the reference's player is 269 px tall, the 1.35 m stand-in 261 px). Ruler 2.0 m, bands of 10 cm.",
     "Blender renders of the exported GLB, %d samples, Standard view. Neutral: white sun of strength pi from the "
     "native sun's direction, white ambient 0.5. Approximate warm: sun ffe2b7 at 1.41 pi, fill ffdfb8 at 0.24 pi and "
     "a sky gradient of the native colours; assumed, not Godot." % SAMPLES])
views.save(os.path.join(D, "op001_sheet_views.png"))

# ---- silhouette and gameplay size at the native camera's scale
k = 112.5 / 212.0
box = (0, 60, 1040, 840)
ref_small = ref.crop(box)
ref_small = ref_small.resize((round(ref_small.width * k), round(ref_small.height * k)), Image.LANCZOS)
TENT = "tent stand-in, 2.4 m wide"
slot_close = [(FIG, (430, 560)), (TENT, (560, 205))]
slot_low = [(FIG, (330, 545)), (TENT, (590, 290))]
pair_close = [("BK001", (150, 60)), ("OP001", (640, 230)), (FIG, (400, 600))]
pair_low = [("BK001", (150, 40)), ("OP001", (640, 200)), (FIG, (400, 620))]
game = row_sheet(
    [[("approved reference reduced to 112.5 px per metre (crop 0,60 to 1040,840)", ref_small),
      ("silhouette study, clay, close view (35.7 degrees down)", tags(frame("sil_clay_close"), slot_close)),
      ("silhouette study, clay, low view (10 degrees down)", tags(frame("sil_clay_low"), slot_low))],
     [("OP001 clay, close view", tags(frame("scene_clay_close"), slot_close)),
      ("OP001 colour, close view", tags(frame("scene_color_close"), slot_close)),
      ("OP001 colour, low view", tags(frame("scene_color_low"), slot_low))],
     [("OP001 clay, low view", tags(frame("scene_clay_low"), slot_low)),
      ("baseline and OP001, colour, close view", tags(frame("pair_color_close"), pair_close)),
      ("baseline and OP001, clay, close view", tags(frame("pair_clay_close"), pair_close))],
     [("baseline and OP001, colour, low view", tags(frame("pair_color_low"), pair_low)),
      ("baseline and OP001, clay, low view", tags(frame("pair_clay_low"), pair_low))]],
    ["ENV-003 OP001 at gameplay size: 112.5 px per metre, the native camera's scale (size 8 on 900 px). Rows 1 to 3: "
     "the slot with a 1.35 m figure and a tent stand-in 2.4 m wide whose centre is 2.5 m right of the oak and 1.8 m "
     "behind it (depth 2.0 m and height 1.5 m ASSUMED). Ruler 2.0 m.",
     "Silhouette study: the crown's lobes at full radius on the finished wood. Baseline: the BK001 oak (O008 with "
     "painted bark) at its source size on the left, OP001 on the right, under one orthographic camera.",
     "Blender renders of the exported GLBs, %d samples, neutral light, Standard view. Not Godot frames." % SAMPLES])
game.save(os.path.join(D, "op001_sheet_gameplay.png"))

# ---- bark
kb = 400 / 212.0
ref_trunk = ref.crop((60, 380, 380, 700))
ref_trunk = ref_trunk.resize((round(ref_trunk.width * kb), round(ref_trunk.height * kb)), Image.LANCZOS)
tile = glb_image("oak_op001_bark")
tile = tile.resize((tile.width * 3 // 4, tile.height * 3 // 4), Image.LANCZOS)
bark = row_sheet(
    [[("reference trunk enlarged to 400 px per metre", ref_trunk),
      ("OP001 trunk, delivered bark, low view", frame("op001_bark_color")),
      ("the same frame with a UV checker in place of the bark", frame("op001_bark_checker")),
      ("bark image (256 by 1024 px, shown at 0.75)", tile)]],
    ["ENV-003 OP001 bark at 400 px per metre. The bark image runs three times round every ring and once along the "
     "wood, from the foot (bottom of the image) to the twig tips, 3.2 m; it does not repeat along the wood.",
     "The checker shows how the image lies on the wood: its ladders run up the trunk and each limb without a jump; "
     "the bark changes segment along face edges where a limb leaves the trunk. The roots take the earthy foot of the "
     "image."])
bark.save(os.path.join(D, "op001_sheet_bark.png"))
print("sheets", views.size, game.size, bark.size)
