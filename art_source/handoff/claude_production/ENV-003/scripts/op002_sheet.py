"""ENV-003 OP002 review sheets (Fable). Run from the repo root after render_oak_op002.py:

  python3 op002_sheet.py <oak_op002 dir> <frames dir>

Reads <frames dir>/*.png (all 18 frames of render_oak_op002.py and op002_frame_layout.json) and
<oak_op002 dir>/oak_op002.glb (for the embedded bark image). The approved reference is read from Codex's branch
with `git cat-file` at run time and is not stored here; crops of it appear inside the sheets for comparison.
Writes three sheets into <oak_op002 dir>:
  op002_sheet_views.png      the comparison sheet: the reference's left middle oak beside OP002 in the native
                             projection, the composition view and the low view, in clay and colour, under the
                             neutral and the approximate warm light, with the silhouette study
  op002_sheet_compare.png    OP001 (left) and OP002 (right) under one camera: native projection in colour, warm
                             and clay, and the low view
  op002_sheet_clearance.png  clearance and bark: the wood with the check figure at contact on four sides, the bare
                             trunk and fork with the delivered bark and with a UV checker, the bark image, and the
                             reference's trunk
All frames are Blender renders under stand-in lights. None is a Godot frame.
"""
import io
import json
import os
import struct
import subprocess
import sys

from PIL import Image, ImageDraw

D, R = sys.argv[1], sys.argv[2]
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


def glb_image(name):
    data = open(os.path.join(D, "oak_op002.glb"), "rb").read()
    jl = struct.unpack_from("<I", data, 12)[0]
    gj = json.loads(data[20:20 + jl])
    bin0 = 20 + jl + 8
    for im in gj["images"]:
        if im["name"] == name:
            bv = gj["bufferViews"][im["bufferView"]]
            off = bin0 + bv.get("byteOffset", 0)
            return Image.open(io.BytesIO(data[off:off + bv["byteLength"]])).convert("RGB")
    raise SystemExit("no image %s in the GLB" % name)


def scaled(im, k):
    return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)


layout = json.load(open(os.path.join(R, "op002_frame_layout.json")))
SAMPLES = layout["samples"]
LIGHTS = ("Blender renders of the exported GLBs, %d samples, Standard view. Neutral: white sun of strength pi from the "
          "native sun's direction, white ambient 0.5. Approximate warm: sun ffe2b7 at 1.41 pi, fill ffdfb8 at 0.24 pi "
          "and a sky gradient of the native colours; assumed, not Godot." % SAMPLES)
STAND = ("Stand-ins: two check figures 1.40 m tall (head 0.27 m, body 0.25 m in radius) at contact, 0.579 m from the "
         "pivot; a ridge tent 2.4 m wide, centre 2.5 m right and 1.8 m behind (depth 2.0 m, height 1.5 m ASSUMED); "
         "ruler 2.0 m, bands of 10 cm.")

# ---- views. The reference's oak stands with its trunk's foot at pixel (213, 620) and its crest 492 px above; the
# image cuts its crown on the left. Its own scale is 212 px per metre.
ref_native = scaled(ref.crop((0, 60, 1040, 840)), 112.5 / 212.0)
K_CREST = 338.0 / 492.0
ref_crest = scaled(ref.crop((0, 60, 640, 760)), K_CREST)
views = row_sheet(
    [[("approved reference reduced to 112.5 px per metre (crop 0,60 to 1040,840)", ref_native),
      ("OP002 colour, native projection (39.8 degrees down), neutral light", frame("scene_color_native")),
      ("OP002 colour, native projection, approximate warm light", frame("scene_warm_native"))],
     [("reference oak scaled to OP002's crest height on screen (crop 0,60 to 640,760 at %.3f)" % K_CREST, ref_crest),
      ("OP002 clay, native projection", frame("scene_clay_native")),
      ("silhouette study, clay, native projection", frame("sil_clay_native"))],
     [("OP002 colour, composition view (35.7 degrees down, 12 degrees yaw)", frame("scene_color_comp")),
      ("OP002 clay, composition view", frame("scene_clay_comp")),
      ("silhouette study, clay, composition view", frame("sil_clay_comp"))],
     [("OP002 colour, low view (10 degrees down), neutral light", frame("scene_color_low")),
      ("OP002 colour, low view, approximate warm light", frame("scene_warm_low")),
      ("OP002 clay, low view", frame("scene_clay_low"))]],
    ["ENV-003 OP002 oak beside the approved reference. Every OP002 frame is 900 by 600 px at 112.5 px per metre, the "
     "native camera's scale. The native projection looks along Godot -Z; the composition view's yaw is ASSUMED to "
     "turn towards +X.",
     "OP002 is built to Codex's native envelope (crest 320 to 345 px above the pivot), which is taller against the "
     "player than the reference's oak: about 2.3 against 1.83 player heights on screen. Row 1 shows the reference at "
     "its own scale, row 2 at equal crest height.",
     STAND, LIGHTS])
views.save(os.path.join(D, "op002_sheet_views.png"))

# ---- OP001 beside OP002
compare = row_sheet(
    [[("native projection, colour, neutral light", frame("pair_color_native")),
      ("native projection, colour, approximate warm light", frame("pair_warm_native"))],
     [("native projection, clay", frame("pair_clay_native")),
      ("low view (10 degrees down), colour, neutral light", frame("pair_color_low"))]],
    ["ENV-003 OP001 (left) and OP002 (right) under one orthographic camera at 112.5 px per metre. One check figure "
     "(1.40 m, head 0.27 m in radius) stands at contact to the right of each tree, 0.579 m from its pivot. Ruler 2.0 m.",
     "OP001 forks at about 1 m; OP002 forks above the figure's head and its limbs leave the trunk from 1.44 m.",
     LIGHTS])
compare.save(os.path.join(D, "op002_sheet_compare.png"))

# ---- clearance and bark
kb = 300 / 212.0
ref_trunk = scaled(ref.crop((60, 380, 380, 700)), kb)
tile = glb_image("oak_op002_bark")
tile = scaled(tile, 0.75)
clearance = row_sheet(
    [[("clearance, level camera from the front: check figures at contact right and left", frame("clear_front")),
      ("clearance, level camera from the side: check figures at contact back and front", frame("clear_side"))],
     [("reference trunk enlarged to 300 px per metre", ref_trunk),
      ("OP002 trunk and fork, delivered bark, low view", frame("op002_bark_color")),
      ("the same frame with a UV checker in place of the bark", frame("op002_bark_checker")),
      ("bark image (256 by 1024 px, shown at 0.75)", tile)]],
    ["ENV-003 OP002 clearance and bark at 300 px per metre. Row 1: wood in brown, leaves in grey, and the check "
     "figure (1.40 m tall, head 0.27 m and body 0.25 m in radius) standing 0.579 m from the pivot, where the player's "
     "centre is at contact with the tree's collider.",
     "check_op002.py measures the same clearance all round the tree from the mesh; these two frames show four of the "
     "positions. Below 0.30 m the roots run under the figure's feet, as OP001's do.",
     "Row 2: the bark image runs three times round every ring and once along the wood, from the foot (bottom of the "
     "image) to the twig tips, 4.2 m; it does not repeat along the wood. The checker's ladders show how it lies on "
     "the trunk and limbs.",
     "Neutral light, %d samples, Standard view. Not Godot frames." % SAMPLES])
clearance.save(os.path.join(D, "op002_sheet_clearance.png"))
print("sheets", views.size, compare.size, clearance.size)
