"""ENV-004 tent T004 review sheets, view numbers and the visible-doorway gate (Fable). Deterministic; reads the frames
of render_tent_t004.py and the approved reference, read from Codex's branch with `git cat-file` at run time and not
stored here. Resize and crop only.

  python3 t004_sheet.py <frames_dir> <out_dir>

Writes:
  t004_compare.png      the approved painting's tent (x 415 to 760, y 370 to 665) at 1:1, then T002, T003 and T004
                        straight on (39.8 degrees down) and from the side (31 degrees round to the right, 35 degrees
                        down) at 112.5 px per metre, tent at a uniform 0.875: rows neutral, warm, native proxy warm,
                        and the part mask (vine in magenta). Frames 1:1.
  t004_detail.png       the front right foot (450 px per metre) and the right wall with the rear right foot and the
                        ridge (300 px per metre), side camera, T003 and T004, neutral and warm
  t004_clay_color.png   T004 clay and colour from the side and from the back left (alt), 225 px per metre, at half
                        size, with T003's colour frames beside them
  t004_view_stats.json  per tent and view at play size: visible vine pixels (mask magenta: vine behind wood or canvas
                        is not counted), visible doorway pixels (mask canvas_in), the vine's separate pixel groups
                        (8-connected, 12 px or more) with their sizes and centres, and the colour medians of
                        t003_sheet.py (doorway interior, outer canvas, vine green, sand) per light
Fails (exit 1) unless the straight-on visible doorway keeps DOOR_KEEP of T003's pixels.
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
DOOR_KEEP, BLOB_MIN = 0.97, 12
MASK = {"canvas_out": (255, 0, 0), "canvas_in": (0, 255, 0), "wood_out": (0, 0, 255), "wood_in": (0, 255, 255),
        "twine": (255, 255, 0), "vine": (255, 0, 255)}
KEYS, VIEWS = ("t002", "t003", "t004"), ("front", "side")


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


def blobs(sel):
    """8-connected groups of True pixels: (size, centre x, centre y), largest first"""
    h, w = sel.shape
    lab = np.where(sel, np.arange(h * w).reshape(h, w), -1)
    big = h * w + 1
    while True:
        cur = np.where(sel, lab, big)
        pad = np.pad(cur, 1, constant_values=big)
        nb = np.min([pad[1 + dy:1 + dy + h, 1 + dx:1 + dx + w] for dy in (-1, 0, 1) for dx in (-1, 0, 1)], axis=0)
        new = np.where(sel, np.minimum(cur, nb), -1)
        if np.array_equal(new, lab):
            break
        lab = new
    out = []
    for v in np.unique(lab[sel]):
        ys, xs = np.nonzero(lab == v)
        out.append((int(len(xs)), round(float(xs.mean()), 1), round(float(ys.mean()), 1)))
    return sorted(out, reverse=True)


refcrop = ref.crop((415, 370, 760, 665))
rows = [[("approved painting x 415-760, y 370-665, 1:1", refcrop)]]
for kind, lab in (("neutral", "neutral"), ("warm", "warm"), ("native_warm", "native proxy warm"), ("mask", "part mask")):
    rows.append([("%s %s %s" % (k.upper(), v, lab), im("%s_%s_%s" % (k, kind, v))) for v in VIEWS for k in KEYS])
sheet(rows, "ENV-004 T002, T003, T004 at 112.5 px/m, tent at uniform 0.875; front 39.8 deg down, side 31 deg round at "
            "35 deg down (Cycles; native proxy = unoccluded ambient, no bounces; not Godot)").save(
    os.path.join(OUT, "t004_compare.png"))

rows = []
for kind in ("neutral", "warm"):
    rows.append([("%s front right foot %s, 450 px/m" % (k.upper(), kind), im("close_foot_%s_%s" % (kind, k))) for k in ("t003", "t004")])
    rows.append([("%s right wall, rear foot, ridge %s, 300 px/m" % (k.upper(), kind), im("close_right_%s_%s" % (kind, k)))
                 for k in ("t003", "t004")])
sheet(rows, "ENV-004 T003 and T004 details, side camera (31 deg round, 35 deg down), Cycles, not Godot").save(
    os.path.join(OUT, "t004_detail.png"))

rows = []
for v in ("side", "alt"):
    rows.append([("T004 clay %s" % v, im("t004_clay_%s" % v).resize((380, 320), Image.LANCZOS)),
                 ("T004 colour %s" % v, im("t004_color_%s" % v).resize((380, 320), Image.LANCZOS)),
                 ("T003 colour %s" % v, im("t003_color_%s" % v).resize((380, 320), Image.LANCZOS))])
sheet(rows, "ENV-004 T004 clay and colour, 225 px/m shown at half size, neutral light; T003 colour for reference").save(
    os.path.join(OUT, "t004_clay_color.png"))

stats = {"note": "sRGB 0-255 medians; luma Rec.709 on sRGB values; Cycles frames at 112.5 px/m, tent at 0.875, not Godot",
         "blob_min_px": BLOB_MIN, "door_keep": DOOR_KEEP, "views": {}, "colour": {}}
for view in VIEWS:
    for k in KEYS:
        m = np.asarray(im("%s_mask_%s" % (k, view))).astype(int)
        vine = np.abs(m - MASK["vine"]).sum(-1) < 30
        door = np.abs(m - MASK["canvas_in"]).sum(-1) < 30
        bl = [b for b in blobs(vine) if b[0] >= BLOB_MIN]
        stats["views"]["%s_%s" % (k, view)] = {"vine_px": int(vine.sum()), "doorway_px": int(door.sum()),
                                              "vine_groups": len(bl), "vine_groups_px_cx_cy": bl}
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
            stats["colour"]["%s_%s_%s" % (k, kind, view)] = row
V = stats["views"]
keep = V["t004_front"]["doorway_px"] / V["t003_front"]["doorway_px"]
stats["doorway_front_keep"] = round(keep, 4)
stats["result"] = "PASS" if keep >= DOOR_KEEP else "FAIL"
with open(os.path.join(OUT, "t004_view_stats.json"), "w") as fh:
    json.dump(stats, fh, indent=1)
for key, v in V.items():
    print(key, v["vine_px"], v["doorway_px"], v["vine_groups"], v["vine_groups_px_cx_cy"][:6])
print("T004_SHEET", stats["result"], "doorway keep", stats["doorway_front_keep"])
sys.exit(0 if stats["result"] == "PASS" else 1)
