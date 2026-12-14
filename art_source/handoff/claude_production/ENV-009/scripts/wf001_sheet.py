"""ENV-009 WF001 sheets and colour measures (Fable). Pillow and numpy, pixel counting only. The approved reference is
read from Codex's branch with `git cat-file` at run time and not copied into this branch; the sheets show crops of it.

  python3 wf001_sheet.py <render_dir> <out_dir> [check.json]

Painting regions: drift x 470-660 y 135-305 and low drift x 460-600 y 820-990 (Codex's 40f4c12 ask, the loose white
and blush drifts), gold x 1480-1640 y 380-520 (the tiny gold clusters below the rear oak; box chosen by Fable round
the clusters Codex names without coordinates), blue x 1690-1810 y 570-665 (Codex's ask).

Measures:
  painting flower pixels  inside a region, sRGB 0-255: cream heads luma > 150, |r - g| < 30, b > 120 (drift and
                          low drift); blush heads r > g + 8, b > 100, luma > 120 (drift and low drift); gold heads
                          r > 180, g > 150, b < 110, r - b > 90; blue heads b > r + 50, b > g + 10.
                          Luma 0.2126 r + 0.7152 g + 0.0722 b.
  painting leaf pixels    g > b + 25 and g >= 0.9 r.
  model pixels            in the play frames, the pixels the mask frame of the same view marks head (ffff00), stem
                          (ff0000), leaf (00ff00) or bud (00ffff).
  luma p5/p25/p50/p75/p95, median colour (per channel median) as hex.
  warm and native_warm    the two light set-ups of the frames (render_wildflowers_wf001.py); native_warm is the
                          nearest proxy of the game's look without SSAO.
"""
import sys, io, json, subprocess
import numpy as np
from PIL import Image, ImageDraw

RD, OUT = sys.argv[1], sys.argv[2]
CHECK = sys.argv[3] if len(sys.argv) > 3 else None
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
BG, FG, LBL = (28, 28, 28), (230, 230, 230), 22
REGIONS = {"drift": (470, 135, 660, 305), "low_drift": (460, 820, 600, 990), "gold": (1480, 380, 1640, 520),
           "blue": (1690, 570, 1810, 665)}
PIECES = ("cream", "blush", "gold", "blue")
VIEWS = ("front", "side", "back", "alt")


def img(name):
    return Image.open(f"{RD}/{name}.png").convert("RGB")


def arr(im):
    return np.asarray(im).astype(np.float64)


def luma(a):
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def hexc(c):
    return "".join("%02X" % int(round(v)) for v in c)


def stats(a, m):
    if not m.any():
        return {"pixels": 0}
    Y = luma(a)[m]
    return {"pixels": int(m.sum()), "luma_p5_25_50_75_95": [round(float(np.percentile(Y, q)), 1) for q in (5, 25, 50, 75, 95)],
            "median_colour": hexc(np.median(a[m], axis=0))}


SEL = {"cream": lambda r, g, b, Y: (Y > 150) & (np.abs(r - g) < 30) & (b > 120),
       "blush": lambda r, g, b, Y: (r > g + 8) & (b > 100) & (Y > 120),
       "gold": lambda r, g, b, Y: (r > 180) & (g > 150) & (b < 110) & (r - b > 90),
       "blue": lambda r, g, b, Y: (b > r + 50) & (b > g + 10),
       "leaf": lambda r, g, b, Y: (g > b + 25) & (g >= 0.9 * r)}
WHERE = {"cream": ("drift", "low_drift"), "blush": ("drift", "low_drift"), "gold": ("gold",), "blue": ("blue",),
         "leaf": ("drift", "gold", "blue")}


def masks(name):
    a = np.asarray(img(name)).astype(np.int16)
    hi, lo = a > 200, a < 60
    return {"head": hi[..., 0] & hi[..., 1] & lo[..., 2], "stem": hi[..., 0] & lo[..., 1] & lo[..., 2],
            "leaf": lo[..., 0] & hi[..., 1] & lo[..., 2], "bud": lo[..., 0] & hi[..., 1] & hi[..., 2]}


meas = {"definitions": __doc__.split("Measures:")[1].strip(), "painting": {}, "play": {}}
A = arr(ref)
for sel, regs in WHERE.items():
    meas["painting"][sel] = {}
    for k in regs:
        x0, y0, x1, y1 = REGIONS[k]
        c = A[y0:y1, x0:x1]
        m = SEL[sel](c[..., 0], c[..., 1], c[..., 2], luma(c))
        meas["painting"][sel][k] = {"box_xyxy": [x0, y0, x1, y1], "share": round(float(m.mean()), 4), **stats(c, m)}
for p in PIECES:
    meas["play"][p] = {}
    for v in VIEWS:
        M = masks(f"{p}_mask_{v}")
        plant = M["head"] | M["stem"] | M["leaf"] | M["bud"]
        row = {"plant_px": int(plant.sum()), "head_px": int(M["head"].sum()),
               "head_share": round(float(M["head"].sum() / max(plant.sum(), 1)), 3),
               "bud_px": int(M["bud"].sum())}
        for kind in ("warm", "native_warm"):
            a = arr(img(f"{p}_{kind}_{v}"))
            row[kind] = {"heads": stats(a, M["head"]), "leaves": stats(a, M["leaf"]), "plant": stats(a, plant)}
        meas["play"][p][v] = row
if CHECK:
    ck = json.load(open(CHECK))
    meas["geometry"] = {k: {kk: v[kk] for kk in ("triangles", "parts", "open_shells", "negative_volume",
                                                  "self_crossing_shells", "not_attached", "head_size_px_at_112_5",
                                                  "head_diameter_cm", "heads_seen", "bounds_blender_m")}
                        for k, v in ck["pieces"].items()}
json.dump(meas, open(f"{OUT}/wf001_measures.json", "w"), indent=1)


def grid(tiles, cols, tw, th, title=None):
    rows = (len(tiles) + cols - 1) // cols
    top = 30 if title else 0
    g = Image.new("RGB", (cols * tw, top + rows * (th + LBL)), BG)
    dr = ImageDraw.Draw(g)
    if title:
        dr.text((8, 9), title, fill=FG)
    for i, (label, im) in enumerate(tiles):
        x, y = (i % cols) * tw, top + (i // cols) * (th + LBL)
        if im is not None:
            s = min(tw / im.size[0], th / im.size[1])
            im = im.resize((max(1, round(im.size[0] * s)), max(1, round(im.size[1] * s))),
                           Image.NEAREST if s >= 2 else Image.LANCZOS)
            g.paste(im, (x + (tw - im.size[0]) // 2, y + LBL + (th - im.size[1]) // 2))
        dr.text((x + 6, y + 5), label, fill=FG)
    return g


def up(im, k):
    return im.resize((im.size[0] * k, im.size[1] * k), Image.NEAREST)


def stack(parts):
    W = max(p.size[0] for p in parts)
    g = Image.new("RGB", (W, sum(p.size[1] for p in parts)), BG)
    y = 0
    for p in parts:
        g.paste(p, (0, y))
        y += p.size[1]
    return g


def text_block(lines, w):
    g = Image.new("RGB", (w, 16 * len(lines) + 16), BG)
    dr = ImageDraw.Draw(g)
    for i, l in enumerate(lines):
        dr.text((10, 8 + 16 * i), l, fill=FG)
    return g


crops = {k: ref.crop(b) for k, b in REGIONS.items()}
paint_tiles = [(f"painting {k} x {b[0]}-{b[2]}, y {b[1]}-{b[3]}, 2x", up(crops[k], 2)) for k, b in REGIONS.items()]

# 1. comparison sheet (essential frame)
top = grid(paint_tiles, 4, 450, 360, "WF001 against the approved painting (Blender Cycles frames, not Godot)")
mid = grid([("group warm front, 112.5 px/m, 2x", up(img("group_warm_front"), 2)),
            ("group native warm front, 112.5 px/m, 2x", up(img("group_native_warm_front"), 2)),
            ("group warm detail front, 300 px/m", img("group_detail_warm_front"))], 3, 600, 460)
pieces = grid([(f"{p.upper()} native warm front, 112.5 px/m, 4x", up(img(f"{p}_native_warm_front"), 4)) for p in PIECES],
              4, 450, 300)
dets = grid([(f"{p.upper()} warm front, 600 px/m", img(f"detail_{p}_warm_front")) for p in PIECES], 4, 450, 380)
lines = ["Luma p5/p25/p50/p75/p95 and median colour",
         "painting flower pixels (selections in wf001_measures.json):"]
for sel, regs in meas["painting"].items():
    for k, v in regs.items():
        if v.get("pixels"):
            lines.append(f"  {sel:5s} in {k:9s} {v['luma_p5_25_50_75_95']}  {v['median_colour']}  ({v['pixels']} px)")
lines.append("model head pixels, native warm / warm, front and side views:")
for p in PIECES:
    for v in ("front", "side"):
        r = meas["play"][p][v]
        nw, w = r["native_warm"]["heads"], r["warm"]["heads"]
        lines.append(f"  {p:5s} {v:5s} native warm {nw.get('luma_p5_25_50_75_95')} {nw.get('median_colour')}   "
                     f"warm {w.get('luma_p5_25_50_75_95')} {w.get('median_colour')}   head share of plant {r['head_share']}")
lines.append("model leaf pixels, native warm, front:")
for p in PIECES:
    nw = meas["play"][p]["front"]["native_warm"]["leaves"]
    lines.append(f"  {p:5s} {nw.get('luma_p5_25_50_75_95')} {nw.get('median_colour')}")
if CHECK:
    lines.append("geometry (re-imported GLB): triangles, parts, open / negative / self-crossing shells, parts not attached, "
                 "head size across the front camera at 112.5 px/m")
    for k, v in meas["geometry"].items():
        hs = v["head_size_px_at_112_5"]["front"]
        lines.append(f"  {k}: {v['triangles']} tris, {v['parts']}, {v['open_shells']}/{v['negative_volume']}/"
                     f"{v['self_crossing_shells']}, not attached {sum(v['not_attached'].values())}, heads "
                     f"{hs['min']}-{hs['max']} px (median {hs['median']}), size {v['bounds_blender_m']['size']} m (x, y, z)")
stack([top, mid, pieces, dets, text_block(lines, 1800)]).save(f"{OUT}/wf001_comparison.png")

# 2. play scale, per piece
for p in PIECES:
    tiles = []
    for v in VIEWS:
        for kind in ("warm", "native_warm", "clay", "mask"):
            tiles.append((f"{p.upper()} {kind} {v}, 112.5 px/m, 4x", up(img(f"{p}_{kind}_{v}"), 4)))
    grid(tiles, 4, 400, 300).save(f"{OUT}/wf001_play_{p}.png")

# 3. detail, front and rear
for p in PIECES:
    tiles = []
    for kind in ("warm", "clay", "mask"):
        for v in VIEWS:
            tiles.append((f"{p.upper()} {kind} {v}, 600 px/m", img(f"detail_{p}_{kind}_{v}")))
    w, h = img(f"detail_{p}_warm_front").size
    grid(tiles, 4, w, h).save(f"{OUT}/wf001_detail_{p}.png")

# 4. group
tiles = []
for v in ("front", "side"):
    for kind in ("warm", "native_warm", "clay"):
        tiles.append((f"group {kind} {v}, 112.5 px/m, 2x", up(img(f"group_{kind}_{v}"), 2)))
    for kind in ("warm", "clay"):
        tiles.append((f"group detail {kind} {v}, 300 px/m", img(f"group_detail_{kind}_{v}")))
tiles.insert(5, ("painting drift, 2x", up(crops["drift"], 2)))
grid(tiles, 3, 800, 600, "WF001 next to US001 in a proxy meadow (proxies, grass and tree base not in the GLB)").save(
    f"{OUT}/wf001_group.png")
print("SHEETS_DONE")
