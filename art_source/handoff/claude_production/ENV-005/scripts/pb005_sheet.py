"""ENV-005 PB005 review sheets (Fable). Run from the repo root after render_pine_pb005.py, check_pb005.py and
pb005_colour_compare.py:

  python3 pb005_sheet.py <pine_pb005 dir> <frames dir>

Reads <frames dir>/*.png and pb005_frame_layout.json, and <pine_pb005 dir>/check_pb005.json,
colour_compare_pb005.json and pine_pb005_build_info.json. The approved reference is read from Codex's branch with
`git cat-file` at run time and is not stored here; crops of its right pine appear inside the sheets.
Writes five sheets into <pine_pb005 dir>:
  pb005_sheet_compare.png  the comparison sheet: PB004 and PB005 at the four test transforms in the native
                           projection at 112.5 px per metre, warm and neutral light; the unscaled pair (PB004 left,
                           PB005 right) in the native projection, warm, neutral and clay, and at 35.7 degrees down
                           with yaw 12, warm and clay; the painted pine at the same scale; the measured figures
  pb005_sheet_t_warm.png   PB004 (left) and PB005 (right) at each test transform (rows t1 to t4) from the native
                           view, the comp view, 9 degrees down at yaw +45 and -45 and 19 degrees down at yaw +45
                           and -45 (columns), approximate warm light, half size (56.25 px per metre)
  pb005_sheet_low.png      the unscaled pair at 9 and 19 degrees down, yaw +45 and -45, approximate warm light
  pb005_sheet_detail.png   close up at 225 px per metre: each tree alone from the native direction and from the
                           other side, approximate warm light; the painted pine at the same scale
  pb005_sheet_light.png    where PB005 adds light: in four pair frames, PB004's crown and PB005's crown cut at
                           their pivots, and the luma of PB005 less PB004 in grey (black: no change; white: 60 or
                           more levels lighter). The two trees stand under one orthographic camera and one
                           directional sun, so their images differ by a shift, the added light and the render noise
All frames are Blender renders under stand-in lights. None is a Godot frame. No frame has a figure or ruler.
"""
import io
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

D, R = sys.argv[1], sys.argv[2]
BG, FG, LBL = (28, 28, 28), (230, 230, 230), 22
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
# The painted pine stands about 512 px tall (crest near y 88, foot near y 600 of the 2048 by 1270 image).
# Taken as 2.95 m, that is about 174 px per metre. ASSUMED: that the painted pine is as tall as PB004 and PB005.
REF_PPM = 512 / 2.95
REF_TREE = (1560, 60, 2000, 640)
LUM = np.array([0.2126, 0.7152, 0.0722])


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


def scaled(im, k, how=Image.LANCZOS):
    return im.resize((round(im.width * k), round(im.height * k)), how)


layout = json.load(open(os.path.join(R, "pb005_frame_layout.json")))
SAMPLES = layout["samples"]
chk = json.load(open(os.path.join(D, "check_pb005.json")))
cc = json.load(open(os.path.join(D, "colour_compare_pb005.json")))
info = json.load(open(os.path.join(D, "pine_pb005_build_info.json")))
if not (chk["sha256"] == layout["glb_sha256"]["pb005"] == cc["glb_sha256"]["pb005"]):
    raise SystemExit("the check, the frames and the colour comparison are not of one GLB")
if not (chk["compared_with_sha256"] == layout["glb_sha256"]["pb004"] == cc["glb_sha256"]["pb004"]):
    raise SystemExit("the check, the frames and the colour comparison did not use one PB004")
Q = {k: v["detail"] for k, v in chk["rules"].items()}
LIGHTS = ("Blender renders of the exported GLBs, %d samples, Standard view. Approximate warm: sun ffe2b7 at 1.41 pi "
          "from the native sun's direction, fill ffdfb8 at 0.24 pi and a sky gradient of the native colours; assumed, "
          "not Godot. Neutral: white sun of strength pi, white ambient 0.5. Clay: the neutral light on grey. The sun "
          "does not turn with the camera." % SAMPLES)
TESTS = [dict(t, scale=round(t["godot_scale"][0] / 1.13, 2)) for t in layout["test_transforms"]]
fmt = lambda d: "p10 %.1f, median %.1f, p90 %.1f, %.1f %% over 120" % (d["p10"], d["median"], d["p90"], d["over_120_percent"])
nw = cc["native_window_against_the_painting"]
oc = Q["occlusion"]["by_test"]
shq = Q["shoulders"]


def tests_line():
    return "; ".join("t%d yaw %.2f rad, scale (1.13, 0.97, 1.13) times %.2f" % (i + 1, t["yaw_rad"], t["scale"])
                     for i, t in enumerate(TESTS))


lit = "; ".join("%s %d of %d boughs, %d of %d sprays" % (t, s["boughs_with_light"], s["boughs"], s["sprays_with_light"], s["sprays_not_interior"])
                for t, s in shq["selected"].items())
refgame = scaled(ref.crop(REF_TREE), 112.5 / REF_PPM)
compare = row_sheet(
    [[("PB004 at the four test transforms t1 to t4, native projection (39.8 degrees down), approximate warm light", frame("four_warm_pb004")),
      ("PB005 at the same four transforms, the same camera and light", frame("four_warm_pb005"))],
     [("PB004, neutral light", frame("four_color_pb004")),
      ("PB005, neutral light", frame("four_color_pb005"))],
     [("PB004 (left) and PB005 (right), unscaled and unturned, native projection, approximate warm light", frame("pair_warm_native")),
      ("the same, neutral light", frame("pair_color_native")),
      ("the same, clay: one shape", frame("pair_clay_native"))],
     [("the pair at 35.7 degrees down, yaw 12, approximate warm light", frame("pair_warm_comp")),
      ("the same, clay", frame("pair_clay_comp")),
      ("reference: the right pine at 112.5 px per metre", refgame),
      ("reference at its own scale (about %d px per metre)" % round(REF_PPM), ref.crop(REF_TREE))]],
    ["ENV-005 PB005 colour study beside PB004 under one orthographic camera at 112.5 px per metre, the native camera's "
     "scale, and one sun. Only the crown's place on the palette differs (rule uv_only); geometry, images, materials "
     "and transforms are PB004's. Rows 1 and 2: the four test transforms, 2.9 m apart: " + tests_line() + ".",
     "Rows 3 and 4: both trees unscaled and unturned, 3.3 m apart along the camera's right. No figure or ruler.",
     "Light added to some upward-facing outer shoulders of t2, t3 and t4: %s. Inner greens, t1, t5, the tuft and the "
     "interior sprays keep PB004's paint." % lit,
     "Masked crown luma, window of the crown (colour_compare_pb005.json), native warm pair: painting %s; PB004 %s; "
     "PB005 %s." % (fmt(nw["reference"]), fmt(nw["pb004"]), fmt(nw["pb005"])),
     "Upward less downward faces' light (rule occlusion): PB004 %.3f, PB005 %.3f on all faces; %.3f and %.3f on the "
     "faces a camera sees. Tests: 0.15 (check_pb003.py) and 0.13 (check_pb004.py)."
     % (oc["pb004"]["all_faces"]["upward_less_downward"], oc["pb005"]["all_faces"]["upward_less_downward"],
        oc["pb004"]["faces_seen"]["upward_less_downward"], oc["pb005"]["faces_seen"]["upward_less_downward"]),
     LIGHTS])
compare.save(os.path.join(D, "pb005_sheet_compare.png"))

VIEWS = [("native", "native, 39.8 down"), ("comp", "comp, 35.7 down, yaw 12"), ("d9_y45", "9 down, yaw +45 (Codex's t1 view)"),
         ("d9_y-45", "9 down, yaw -45 (mirrored)"), ("d19_y45", "19 down, yaw +45"), ("d19_y-45", "19 down, yaw -45")]
allv = cc["four_placements_all_six_views_mean"]
t_warm = row_sheet(
    [[("%s %s" % (t, lab), scaled(frame("tpair_warm_%s_%s" % (t, v)), 0.5)) for v, lab in VIEWS] for t in ("t1", "t2", "t3", "t4")],
    ["ENV-005 PB005 at Codex's four test transforms (rows): PB004 left and PB005 right in every frame, each turned and "
     "scaled by the transform. " + tests_line() + ".",
     "Columns: native, comparison and low views. Half size: 56.25 px per metre. Approximate warm light.",
     "Masked whole-crown luma, mean of the 24 cases: PB004 %s; PB005 %s. Window: PB004 %s; PB005 %s."
     % (fmt(allv["pb004_whole_crown"]), fmt(allv["pb005_whole_crown"]), fmt(allv["pb004_window"]), fmt(allv["pb005_window"])),
     LIGHTS])
t_warm.save(os.path.join(D, "pb005_sheet_t_warm.png"))

low = row_sheet(
    [[("PB004 (left) and PB005 (right), 9 degrees down, yaw +45, approximate warm light", frame("pair_warm_d9_y45")),
      ("9 degrees down, yaw -45", frame("pair_warm_d9_y-45"))],
     [("19 degrees down, yaw +45", frame("pair_warm_d19_y45")),
      ("19 degrees down, yaw -45", frame("pair_warm_d19_y-45"))]],
    ["ENV-005 PB005 low views: PB004 left and PB005 right, unscaled and unturned, 3.3 m apart along the camera's right, "
     "112.5 px per metre. Yaw turns the camera from Godot +Z towards +X.",
     LIGHTS])
low.save(os.path.join(D, "pb005_sheet_low.png"))

ref225 = scaled(ref.crop(REF_TREE), 225 / REF_PPM)
detail = row_sheet(
    [[("PB004, native direction, 225 px per metre, approximate warm light", frame("close_warm_pb004_front")),
      ("PB005, native direction", frame("close_warm_pb005_front")),
      ("reference: the right pine at 225 px per metre", ref225)],
     [("PB004 from the other side (yaw 180)", frame("close_warm_pb004_back")),
      ("PB005 from the other side", frame("close_warm_pb005_back"))]],
    ["ENV-005 PB005 close up: each tree alone at the origin, unscaled, at 225 px per metre, twice the native camera's "
     "scale. The painted pine is seen from a lower camera than the game's 39.8 degrees; it is shown for its light, "
     "not as a projection match.",
     LIGHTS])
detail.save(os.path.join(D, "pb005_sheet_detail.png"))


def diff_cells(name, label):
    """PB004's and PB005's crowns cut at their pivots from one pair frame, and PB005's luma less PB004's"""
    lay = layout["frames"][name]
    im = np.asarray(frame(name)).astype(float)
    tr = {t["source"]: t for t in lay["trees"]}
    l, tp, r, b = tr["pb004"]["crown_box_px"]
    px4 = tr["pb004"]["pivot_px"]
    px5 = tr["pb005"]["pivot_px"]
    x0, y0 = int(round(l - 10 - px4[0])), int(round(tp - 10 - px4[1]))
    x1, y1 = int(round(r + 10 - px4[0])), int(round(b + 10 - px4[1]))
    a = im[int(round(px4[1])) + y0:int(round(px4[1])) + y1, int(round(px4[0])) + x0:int(round(px4[0])) + x1]
    c = im[int(round(px5[1])) + y0:int(round(px5[1])) + y1, int(round(px5[0])) + x0:int(round(px5[0])) + x1]
    d = np.clip((c @ LUM - a @ LUM) / 60.0, 0.0, 1.0)
    g = Image.fromarray((d * 255).astype(np.uint8)).convert("RGB")
    return [("%s: PB004" % label, Image.fromarray(a.astype(np.uint8))), ("PB005", Image.fromarray(c.astype(np.uint8))),
            ("PB005 less PB004, luma (white: +60 or more)", g)]


light = row_sheet(
    [diff_cells("pair_warm_native", "native, warm"), diff_cells("pair_warm_comp", "comp, warm"),
     diff_cells("pair_warm_d9_y45", "9 down, yaw +45, warm"), diff_cells("pair_color_native", "native, neutral")],
    ["ENV-005 PB005: where the light was added. Each row cuts PB004 and PB005 out of one pair frame at the same "
     "offset from their pivots (112.5 px per metre). The third cell is PB005's luma less PB004's, 0 to 60 levels as "
     "black to white; the speckle is render noise.",
     "Added light per tier, area-weighted over the tier's faces on the palette's 0 to 1 scale (check_pb005.json): "
     + ", ".join("%s %.3f" % (k, v) for k, v in shq["added_light_by_tier_area_weighted"].items()) + ".",
     LIGHTS])
light.save(os.path.join(D, "pb005_sheet_light.png"))
print("sheets", compare.size, t_warm.size, low.size, detail.size, light.size)
