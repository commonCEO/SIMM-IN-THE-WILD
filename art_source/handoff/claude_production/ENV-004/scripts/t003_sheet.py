"""ENV-004 tent T003 review sheets and colour numbers (Fable). Deterministic; reads the frames of
render_tent_t003.py and the approved reference, read from Codex's branch with `git cat-file` at run time and not
stored here. Resize and crop only.

  python3 t003_sheet.py <frames_dir> <out_dir>

Writes:
  t003_t002_compare.png   the approved painting's tent (x 415 to 760, y 370 to 665) at 1:1, then T002 and T003 straight
                          on and three-quarter (the right wall) at 112.5 px per metre, tent at a uniform 0.875: rows
                          neutral, warm, native proxy warm (Cycles with unoccluded ambient and no bounces, a stand-in
                          for Godot without SSAO or GI). Frames 1:1.
  t003_close.png          the doorway and the front right pole at 450 px per metre, T002 and T003, neutral and warm
  t003_clay_color.png     T002 and T003, clay and colour, three-quarter and alt (back left), 225 px per metre, at half size
  t003_colour_compare.json  per tent, view and light: median sRGB and luma of the doorway interior (mask canvas_in),
                          the outer canvas, the vine's green pixels and the sand; and the painting's doorway, right wall
                          and two leaf boxes (green pixels) from fixed boxes (painting pixels)
"""
import io, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

D, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
BG, FG, LBL = (28, 28, 28), (230, 230, 230), 20
MASK = {"canvas_out": (255, 0, 0), "canvas_in": (0, 255, 0), "wood_out": (0, 0, 255), "wood_in": (0, 255, 255),
        "twine": (255, 255, 0), "vine": (255, 0, 255)}
# painting boxes (x0, y0, x1, y1) in reference pixels
REF_BOX = {"doorway_interior": (560, 520, 585, 585), "right_wall_lit": (635, 560, 655, 580), "ridge_leaves": (605, 430, 630, 450),
           "foot_leaves": (665, 605, 710, 630)}


def im(name):
    return Image.open(os.path.join(D, name + ".png")).convert("RGB")


def luma(a):
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def hexs(c):
    return "%02X%02X%02X" % tuple(int(round(v)) for v in c)


def green(a):
    return (a[..., 1] > a[..., 0] * 0.95) & (a[..., 1] > a[..., 2] * 1.4)


def sheet(cells, title):
    """cells: rows of (label, image or None); every column as wide as its widest cell"""
    ncol = max(len(r) for r in cells)
    cw = [max((c[1].width for r in cells if len(r) > i and r[i][1] is not None for c in [r[i]]), default=0)
          for i in range(ncol)]
    rh = [max(c[1].height for c in r if c[1] is not None) + LBL for r in cells]
    W, H = sum(cw) + 8 * (ncol + 1), sum(rh) + 8 * (len(cells) + 1) + 26
    s = Image.new("RGB", (W, H), BG)
    dr = ImageDraw.Draw(s)
    dr.text((8, 6), title, fill=FG)
    y = 30
    for r, row in enumerate(cells):
        x = 8
        for i, (label, img) in enumerate(row):
            if img is not None:
                dr.text((x, y), label, fill=FG)
                s.paste(img, (x, y + LBL))
            x += cw[i] + 8
        y += rh[r] + 8
    return s


refcrop = ref.crop((415, 370, 760, 665))
rows = [[("approved painting x 415-760, y 370-665, 1:1", refcrop)]]
for kind, lab in (("neutral", "neutral"), ("warm", "warm"), ("native_warm", "native proxy warm")):
    rows.append([("", None)] + [("%s %s %s" % (k.upper(), v, lab), im("%s_%s_%s" % (k, kind, v)))
                                for v in ("front", "tq") for k in ("t002", "t003")])
sheet(rows, "ENV-004 T002 vs T003 at 112.5 px/m, tent at uniform 0.875 (Cycles; native proxy = unoccluded ambient, "
            "no bounces; not Godot)").save(os.path.join(OUT, "t003_t002_compare.png"))

rows = [[("%s %s" % (k.upper(), kind), im("close_%s_%s" % (kind, k))) for k in ("t002", "t003")]
        for kind in ("neutral", "warm")]
sheet(rows, "ENV-004 doorway and front right pole, 450 px/m, three-quarter camera (Cycles, not Godot)").save(
    os.path.join(OUT, "t003_close.png"))

rows = []
for kind in ("clay", "color"):
    for k in ("t002", "t003"):
        rows.append([("%s %s %s" % (k.upper(), kind, v), im("%s_%s_%s" % (k, kind, v)).resize((380, 320), Image.LANCZOS))
                     for v in ("tq", "alt")])
sheet(rows, "ENV-004 T002 and T003, clay and colour, 225 px/m shown at half size, neutral light").save(
    os.path.join(OUT, "t003_clay_color.png"))

stats = {"note": "sRGB 0-255 medians; luma Rec.709 on sRGB values; Cycles frames, not Godot", "frames": {}}
for view in ("front", "tq"):
    for k in ("t002", "t003"):
        m = np.asarray(im("%s_mask_%s" % (k, view))).astype(int)
        for kind in ("neutral", "warm", "native_neutral", "native_warm"):
            c = np.asarray(im("%s_%s_%s" % (k, kind, view))).astype(float)
            row = {}
            for name in ("canvas_in", "canvas_out", "vine"):
                sel = np.abs(m - MASK[name]).sum(-1) < 30
                if name == "vine":
                    sel &= green(c)
                if sel.sum() >= 5:
                    row[{"canvas_in": "doorway_interior", "canvas_out": "outer_canvas", "vine": "vine_green"}[name]] = {
                        "px": int(sel.sum()), "srgb": hexs(np.median(c[sel], axis=0)), "luma": round(float(np.median(luma(c[sel]))), 1)}
            sand = m.sum(-1) < 30
            row["sand"] = {"srgb": hexs(np.median(c[sand], axis=0)), "luma_p75": round(float(np.percentile(luma(c[sand]), 75)), 1)}
            stats["frames"]["%s_%s_%s" % (k, kind, view)] = row
r = np.asarray(ref).astype(float)
stats["painting"] = {}
for name, (x0, y0, x1, y1) in REF_BOX.items():
    a = r[y0:y1, x0:x1].reshape(-1, 3)
    if name.endswith("_leaves"):
        a = a[green(a)]
    stats["painting"][name] = {"box": [x0, y0, x1, y1], "px": int(len(a)), "srgb": hexs(np.median(a, axis=0)),
                               "luma": round(float(np.median(luma(a))), 1)}
with open(os.path.join(OUT, "t003_colour_compare.json"), "w") as fh:
    json.dump(stats, fh, indent=1)
for key in ("t002_native_warm_front", "t003_native_warm_front", "t002_warm_front", "t003_warm_front"):
    print(key, json.dumps(stats["frames"][key]))
print("painting", json.dumps(stats["painting"]))
