"""ENV-003 OB001 review sheets (Fable). Run from the repo root after render_oak_ob001.py and ob001_overlap.py:

  python3 ob001_sheet.py <oak_ob001 dir> <frames dir>

Reads <frames dir>/*.png (all 27 frames of render_oak_ob001.py and ob001_frame_layout.json),
<oak_ob001 dir>/overlap/ (ob001_overlap.py's report and ID renders), <oak_ob001 dir>/colour_compare_ob001.json and
<oak_ob001 dir>/oak_ob001.glb (for the embedded bark image). The approved reference is read from Codex's branch
with `git cat-file` at run time and is not stored here; crops of it appear inside the sheets for comparison.
Writes three sheets into <oak_ob001 dir>:
  ob001_sheet_overlap.png  the comparison sheet: Codex's overlap test with BK001 as the two neighbours (left) and
                           with OB001 (right), in the native projection (warm and clay) and the composition view
                           (warm), and the ID renders the overlap numbers were counted on
  ob001_sheet_views.png    the reference's two background oaks beside BK001, OB001 and OP002 under one camera:
                           native projection (warm, neutral, clay) and low view; and the back row of five OB001
                           at five yaws
  ob001_sheet_detail.png   close: the crown's lower front at 300 px per metre, the root flare, the trunk and
                           forks with the delivered bark and with a UV checker, the bark image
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
    data = open(os.path.join(D, "oak_ob001.glb"), "rb").read()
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


layout = json.load(open(os.path.join(R, "ob001_frame_layout.json")))
SAMPLES = layout["samples"]
ov = json.load(open(os.path.join(D, "overlap", "overlap_ob001.json")))["views"]
cc = json.load(open(os.path.join(D, "colour_compare_ob001.json")))["leaf"]
LIGHTS = ("Blender renders of the exported GLBs, %d samples, Standard view. Neutral: white sun of strength pi from the "
          "native sun's direction, white ambient 0.5. Approximate warm: sun ffe2b7 at 1.41 pi, fill ffdfb8 at 0.24 pi "
          "and a sky gradient of the native colours; assumed, not Godot." % SAMPLES)


def ov_line(view):
    b, o = ov[view]["neighbours"]["bk001"], ov[view]["neighbours"]["ob001"]
    return ("%s camera: OP002's foliage still visible %.1f %% with BK001 and %.1f %% with OB001; its upper outline kept "
            "%.1f %% and %.1f %%; neighbours' visible area over OP002's %.2f and %.2f."
            % (view.capitalize(), 100 * b["foliage_visible_share"], 100 * o["foliage_visible_share"],
               100 * b["outline_kept_share"], 100 * o["outline_kept_share"], b["neighbour_over_op002"],
               o["neighbour_over_op002"]))


# ---- the overlap test
ids = [("ID render, %s, %s as neighbours (OP002 foliage green, wood red, neighbours blue)" % (v, k.upper() + "001"),
        scaled(Image.open(os.path.join(D, "overlap", "overlap_id_%s_%s.png" % (v, k))).convert("RGB"), 0.495))
       for v in ("native", "composition") for k in ("bk", "ob")]
ids = [(lab if i == 0 else lab.split(" (")[0], im) for i, (lab, im) in enumerate(ids)]
overlap = row_sheet(
    [[("BK001 as both neighbours, native projection (39.8 degrees down), approximate warm light", frame("overlap_warm_native_bk")),
      ("OB001 as both neighbours, the same camera and light", frame("overlap_warm_native_ob"))],
     [("BK001 as both neighbours, native projection, clay", frame("overlap_clay_native_bk")),
      ("OB001 as both neighbours, native projection, clay", frame("overlap_clay_native_ob"))],
     [("BK001 as both neighbours, composition view (35.7 degrees down, 12 degrees of yaw towards +X), warm", frame("overlap_warm_comp_bk")),
      ("OB001 as both neighbours, composition view, warm", frame("overlap_warm_comp_ob"))],
     ids],
    ["ENV-003 OB001 background oak: Codex's overlap test (e0a3a98). OP002 stands at the origin (right, with the ruler); "
     "a near neighbour at Godot (-2.2, 0, -0.5) and a further one at (-2.7, 0, -2.5), each at the slot's scale and yaw. "
     "Left column: both neighbours are BK001. Right column: both are OB001.",
     "Every frame is 1000 by 680 px at 112.5 px per metre, the native camera's scale. Ruler 2.0 m, bands of 10 cm.",
     ov_line("native"), ov_line("composition"),
     "Counted on ID renders at 225 px per metre (bottom row, reduced); see overlap/overlap_ob001.json. " + LIGHTS])
overlap.save(os.path.join(D, "ob001_sheet_overlap.png"))

# ---- views. The reference's own scale is 212 px per metre.
K = 112.5 / 212.0
ref_ur = scaled(ref.crop((1180, 0, 1780, 400)), K)
ref_ll = scaled(ref.crop((0, 620, 460, 1240)), K)


def leaf_line(who, key):
    r = cc[key]
    return "%s p50 %s, p90 %s, %.1f %% over luminance 150" % (who, r["p50"], r["p90"], 100 * r["share_luminance_over_150"])


views = row_sheet(
    [[("reference, upper right oak, at 112.5 px per metre", ref_ur),
      ("reference, lower left oak", ref_ll),
      ("BK001, OB001, OP002 (left to right), native projection, approximate warm light", frame("trio_warm_native"))],
     [("native projection, neutral light (shown at 0.75)", scaled(frame("trio_color_native"), 0.75)),
      ("native projection, clay (shown at 0.75)", scaled(frame("trio_clay_native"), 0.75))],
     [("low view (10 degrees down), neutral light (shown at 0.75)", scaled(frame("trio_color_low"), 0.75)),
      ("low view, clay (shown at 0.75)", scaled(frame("trio_clay_low"), 0.75))],
     [("back row: five OB001 3 m apart at yaws 0, 72, 144, 216 and 288 degrees with slot-like scales, native projection, warm", frame("row_warm_native"))],
     [("the same row in clay", frame("row_clay_native"))]],
    ["ENV-003 OB001 beside BK001 (the oak now in the 16 background slots, 154,860 triangles) and OP002 (the hero oak), "
     "unscaled, under one orthographic camera at 112.5 px per metre. The figure is 1.40 m tall. Ruler 2.0 m.",
     "Leaf colours in the warm native frame, by the packets' rule (colour_compare_ob001.json): "
     + "; ".join(leaf_line(w, k) for w, k in (("BK001", "bk001, trio_warm_native"), ("OB001", "ob001, trio_warm_native"),
                                             ("OP002", "op002, trio_warm_native"))) + ".",
     "The painting's oaks by the same rule: " + "; ".join(leaf_line(w, k) for w, k in (
         ("upper right", "reference, upper right oak"), ("lower left", "reference, lower left oak"))) + ".",
     "OB001's light is authored without a side: every tree of the row carries the same leaves, turned.",
     LIGHTS])
views.save(os.path.join(D, "ob001_sheet_views.png"))

# ---- detail
ref_foot = scaled(ref.crop((1380, 150, 1660, 400)), 300 / 212.0)
tile = scaled(glb_image("oak_ob001_bark"), 0.75)
detail = row_sheet(
    [[("the crown's lower front at 300 px per metre, native direction, clay", frame("edge_clay")),
      ("the same, approximate warm light", frame("edge_warm"))],
     [("the root flare at 300 px per metre, native direction, clay", frame("foot_clay")),
      ("the same in colour, neutral light", frame("foot_color")),
      ("reference, upper right oak's foot, enlarged to 300 px per metre", ref_foot)],
     [("trunk and forks, delivered bark, low view, 300 px per metre", frame("ob001_bark_color")),
      ("the same frame with a UV checker in place of the bark", frame("ob001_bark_checker")),
      ("bark image (256 by 1024 px, shown at 0.75)", tile)]],
    ["ENV-003 OB001 close. Row 1 is the stress case of a background oak standing at the frame's edge, enlarged 2.67 "
     "times over the native scale: single leaves are five-cornered plates 0.12 to 0.155 m long, grouped on rounded "
     "puffs.",
     "Row 2: the foot is one flare with seven roots as its ridges; check_ob001.py rules that its cross-section at the "
     "ground is one piece. Row 3: the bark image runs three times round every ring and once along the wood, 5.6 m.",
     LIGHTS])
detail.save(os.path.join(D, "ob001_sheet_detail.png"))
print("sheets", overlap.size, views.size, detail.size)
