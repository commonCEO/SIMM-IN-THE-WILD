"""ENV-004 tent T006 review sheets and view numbers (Fable). Deterministic; reads the frames of render_tent_t006.py,
the two albedo atlases and T006's paint masks, and the approved reference, read from Codex's branch with
`git cat-file` at run time and not stored here. Resize and crop only.

  python3 t006_sheet.py <frames_dir> <tent_t005.glb> <t006_dir> <out_dir>

Writes:
  t006_compare.png      the approved painting's tent (x 415 to 760, y 370 to 665) at 1:1, then T005 and T006
                        straight on (39.8 degrees down), from the side (31 degrees round to the right, 35 degrees
                        down) and from behind (30 degrees down) at 112.5 px per metre, tent at a uniform 0.875: rows
                        neutral, warm, dim, native proxy warm, native proxy dim, and the part masks. Frames 1:1.
  t006_detail.png       the right slope from the side camera (225 px per metre) and the front panel straight on
                        (300 px per metre) in neutral, warm and dim light, and the hem from the side camera
                        (300 px per metre) in neutral and warm light, T005 beside T006
  t006_atlas.png        the right-slope and front-panel islands of the 2048 albedo, T005 beside T006, the change map
                        (largest channel difference x 8) and the paint masks (red right roof, blue left roof, orange
                        front panel, white padding, grey protected cover), 1:2
  t006_clay_color.png   T005 and T006 clay and colour from the side, the back left (alt) and behind, 225 px per
                        metre, at half size
  t006_view_stats.json  per tent and view at play size: visible doorway pixels (as t005_sheet.py), and per light the
                        outer canvas colour; for the side view the right slope (outer canvas right of the doorway
                        centre): median colour and luma p10 / p50 / p90, and the spread of its luma after a 9 px box
                        blur (p90 - p10), the broad value change the brief asks for
Fails (exit 1) unless T006's visible doorway equals T005's within DOOR_TOL straight on and from the side (the
geometry is byte-identical, so the masks should be too).
"""
import io, json, os, subprocess, sys, struct
import numpy as np
from PIL import Image, ImageDraw

D, G5, T6, OUT = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
os.makedirs(OUT, exist_ok=True)
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
BG, FG, LBL = (28, 28, 28), (230, 230, 230), 20
DOOR_TOL = 0.01
MASK = {"canvas_out": (255, 0, 0), "canvas_in": (0, 255, 0), "wood_out": (0, 0, 255), "wood_in": (0, 255, 255),
        "twine": (255, 255, 0), "vine": (255, 0, 255)}
KEYS, VIEWS = ("t005", "t006"), ("front", "side")
LIGHTS = ("neutral", "warm", "dim", "native_warm", "native_dim")


def im(name):
    return Image.open(os.path.join(D, name + ".png")).convert("RGB")


def luma(a):
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def hexs(c):
    return "%02X%02X%02X" % tuple(int(round(v)) for v in c)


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


def opened(sel):
    """3 by 3 morphological opening, kept inside sel (t005_sheet.py's doorway rule)"""
    h, w = sel.shape
    pad = np.pad(sel, 1, constant_values=False)
    ero = np.all([pad[1 + dy:1 + dy + h, 1 + dx:1 + dx + w] for dy in (-1, 0, 1) for dx in (-1, 0, 1)], axis=0)
    pad = np.pad(ero, 1, constant_values=False)
    dil = np.any([pad[1 + dy:1 + dy + h, 1 + dx:1 + dx + w] for dy in (-1, 0, 1) for dx in (-1, 0, 1)], axis=0)
    return sel & dil


def box(a, r):
    """box blur of radius r (edge-extended)"""
    p = np.pad(a, r, mode="edge")
    c = np.cumsum(np.cumsum(p, 0), 1)
    c = np.pad(c, ((1, 0), (1, 0)))
    n = 2 * r + 1
    return (c[n:, n:] - c[:-n, n:] - c[n:, :-n] + c[:-n, :-n]) / (n * n)


def glb_albedo(path):
    raw_ = open(path, "rb").read()
    clen = struct.unpack_from("<I", raw_, 12)[0]
    gj = json.loads(raw_[20:20 + clen])
    binc = raw_[20 + clen + 8:]
    imd = [i for i in gj["images"] if i["name"].endswith("_albedo")][0]
    bv = gj["bufferViews"][imd["bufferView"]]
    return Image.open(io.BytesIO(binc[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]])).convert("RGB")


layout = json.load(open(os.path.join(D, "t006_frame_layout.json")))
refcrop = ref.crop((415, 370, 760, 665))
rows = [[("approved painting x 415-760, y 370-665, 1:1", refcrop)]]
for kind in LIGHTS:
    rows.append([("%s %s %s" % (k.upper(), v, kind.replace("native_", "native proxy ")), im("%s_%s_%s" % (k, kind, v)))
                 for v in ("front", "side", "rear") for k in KEYS])
rows.append([("%s %s part mask" % (k.upper(), v), im("%s_mask_%s" % (k, v))) for v in VIEWS for k in KEYS])
sheet(rows, "ENV-004 T005 and T006 at 112.5 px/m, tent at uniform 0.875; front 39.8 deg down, side 31 deg round at "
            "35 deg down, rear 30 deg down; dim = warm rig, sun x 0.40, sky and fill x 0.60 (Cycles; native proxy = "
            "unoccluded ambient, no bounces; not Godot)").save(os.path.join(OUT, "t006_compare.png"))

rows = []
for kind in ("neutral", "warm", "dim"):
    rows.append([("%s right slope, side camera, %s, 225 px/m" % (k.upper(), kind), im("close_slope_%s_%s" % (kind, k))) for k in KEYS])
for kind in ("neutral", "warm", "dim"):
    rows.append([("%s front panel straight on, %s, 300 px/m" % (k.upper(), kind), im("close_flap_%s_%s" % (kind, k))) for k in KEYS])
for kind in ("neutral", "warm"):
    rows.append([("%s hem, side camera, %s, 300 px/m" % (k.upper(), kind), im("close_hem_%s_%s" % (kind, k))) for k in KEYS])
sheet(rows, "ENV-004 T005 and T006 details: right slope, front panel and hem (Cycles, not Godot)").save(
    os.path.join(OUT, "t006_detail.png"))

a5, a6 = glb_albedo(G5), glb_albedo(os.path.join(T6, "tent_t006.glb"))
chg = Image.open(os.path.join(T6, "t006_change_x8.png")).convert("RGB")
msk = Image.open(os.path.join(T6, "t006_paint_masks.png")).convert("RGB")
CROPS = {"right slope island": (0, 1016, 472, 1484), "front panel island": (1290, 550, 1620, 950)}
rows = []
for name, bx in CROPS.items():
    w, h = (bx[2] - bx[0]) // 2, (bx[3] - bx[1]) // 2
    rows.append([("T005 albedo, %s, 1:2" % name, a5.crop(bx).resize((w, h), Image.LANCZOS)),
                 ("T006 albedo, %s, 1:2" % name, a6.crop(bx).resize((w, h), Image.LANCZOS)),
                 ("change x 8", chg.crop(bx).resize((w, h), Image.NEAREST)),
                 ("paint masks", msk.crop(bx).resize((w, h), Image.NEAREST))])
rows.append([("T006 paint masks, whole 2048 atlas at 1:8", msk.resize((256, 256), Image.NEAREST)),
             ("T006 change x 8, whole atlas at 1:8", chg.resize((256, 256), Image.BOX))])
sheet(rows, "ENV-004 T006 colour texture: the edited islands, the change and the masks (red right roof, blue left "
            "roof, orange front panel, white padding, grey protected)").save(os.path.join(OUT, "t006_atlas.png"))

rows = []
for v in ("side", "alt", "rear"):
    rows.append([("%s %s %s" % (k.upper(), kind, v), im("%s_%s_%s" % (k, kind, v)).resize((380, 320), Image.LANCZOS))
                 for kind in ("clay", "color") for k in KEYS])
sheet(rows, "ENV-004 T005 and T006 clay and colour, 225 px/m shown at half size, neutral light").save(
    os.path.join(OUT, "t006_clay_color.png"))

stats = {"note": "sRGB 0-255 medians; luma Rec.709 on sRGB values; Cycles frames at 112.5 px/m, tent at 0.875, not Godot",
         "door_tolerance": DOOR_TOL, "views": {}, "colour": {}, "right_slope_side_view": {}}
for view in VIEWS:
    for k in KEYS:
        m = np.asarray(im("%s_mask_%s" % (k, view))).astype(int)
        inner = np.abs(m - MASK["canvas_in"]).sum(-1) < 30
        outer = np.abs(m - MASK["canvas_out"]).sum(-1) < 30
        stats["views"]["%s_%s" % (k, view)] = {"doorway_px": int(opened(inner).sum()), "inner_canvas_px": int(inner.sum()),
                                              "outer_canvas_px": int(outer.sum())}
        if view == "side":
            dx = layout["frames"]["%s_mask_side" % k]["points_px"]["doorway_centre"][0]
            slope = outer & (np.arange(m.shape[1])[None, :] > dx)
            # keep pixels whose 9 px box is all slope, so the blur does not mix in poles, vine or sand
            core = box(slope.astype(float), 4) > 0.999
        for kind in LIGHTS:
            c = np.asarray(im("%s_%s_%s" % (k, kind, view))).astype(float)
            stats["colour"]["%s_%s_%s" % (k, kind, view)] = {
                "outer_canvas": {"srgb": hexs(np.median(c[outer], axis=0)), "luma": round(float(np.median(luma(c[outer]))), 1)}}
            if view == "side":
                L = luma(c)
                Lb = box(L, 4)
                stats["right_slope_side_view"]["%s_%s" % (k, kind)] = {
                    "px": int(slope.sum()), "core_px": int(core.sum()), "srgb": hexs(np.median(c[slope], axis=0)),
                    "luma_p10_p50_p90": [round(float(v), 1) for v in np.percentile(L[slope], [10, 50, 90])],
                    "broad_luma_spread_p90_p10": round(float(np.percentile(Lb[core], 90) - np.percentile(Lb[core], 10)), 1)}
V = stats["views"]
ratio = {v: round(V["t006_%s" % v]["doorway_px"] / V["t005_%s" % v]["doorway_px"], 4) for v in VIEWS}
stats["doorway_t006_over_t005"] = ratio
stats["masks_identical"] = {v: bool(np.array_equal(np.asarray(im("t005_mask_%s" % v)), np.asarray(im("t006_mask_%s" % v))))
                            for v in VIEWS}
stats["result"] = "PASS" if all(abs(r - 1) <= DOOR_TOL for r in ratio.values()) else "FAIL"
with open(os.path.join(OUT, "t006_view_stats.json"), "w") as fh:
    json.dump(stats, fh, indent=1)
for key, v in stats["right_slope_side_view"].items():
    print(key, v)
print("T006_SHEET", stats["result"], "doorway T006 / T005", ratio, "masks identical", stats["masks_identical"])
sys.exit(0 if stats["result"] == "PASS" else 1)
