"""ENV-009 US001 sheets and colour measures (Fable). Pillow and numpy, pixel counting only. The approved reference is
read from Codex's branch with `git cat-file` at run time and not copied into this branch; the sheets show crops of it.

  python3 us001_sheet.py <render_dir> <out_dir> [check.json]

Painting regions (Codex's b79f6d8 ask): oak x 1240-1580 y 220-420 (greenery by the rear oak), root x 70-360
y 475-680 (round the left root), pine x 1560-1810 y 510-690 (the patch under the right pine).

Measures:
  painting plant pixels  inside a region, pixels with g > b + 25 and g >= 0.9 r (green and olive; trunk, sky, flowers
                         and the brown ground are out). Luma 0.2126 r + 0.7152 g + 0.0722 b, sRGB 0-255.
  model plant pixels     in the play frames, the pixels the mask frame of the same view marks body (ff0000), leaf
                         (00ff00) or blade (ffff00); leaf share, blade share and body share of the plant pixels.
  luma p5/p25/p50/p75/p95 and the share under luma 40 (near black), median colour (per channel median) as hex.
  warm and native_warm   the two light set-ups of the frames (render_understory_us001.py); native_warm is the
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
REGIONS = {"oak": (1240, 220, 1580, 420), "root": (70, 475, 360, 680), "pine": (1560, 510, 1810, 690)}
PIECES = ("bank", "fan", "skirt")
VIEWS = ("front", "side", "alt", "back", "low")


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
            "share_under_40": round(float((Y < 40).mean()), 4), "median_colour": hexc(np.median(a[m], axis=0))}


def masks(name):
    a = np.asarray(img(name)).astype(np.int16)
    hi, lo = a > 200, a < 60
    return {"body": hi[..., 0] & lo[..., 1] & lo[..., 2], "leaf": lo[..., 0] & hi[..., 1] & lo[..., 2],
            "blade": hi[..., 0] & hi[..., 1] & lo[..., 2]}


meas = {"definitions": __doc__.split("Measures:")[1].strip(), "painting": {}, "play": {}}
A = arr(ref)
for k, (x0, y0, x1, y1) in REGIONS.items():
    c = A[y0:y1, x0:x1]
    m = (c[..., 1] > c[..., 2] + 25) & (c[..., 1] >= 0.9 * c[..., 0])
    meas["painting"][k] = {"box_xyxy": [x0, y0, x1, y1], "plant_share": round(float(m.mean()), 3), **stats(c, m)}
for p in PIECES:
    meas["play"][p] = {}
    for v in VIEWS:
        M = masks(f"{p}_mask_{v}")
        plant = M["body"] | M["leaf"] | M["blade"]
        row = {"plant_px": int(plant.sum()),
               "body_share": round(float(M["body"].sum() / max(plant.sum(), 1)), 3),
               "blade_share": round(float(M["blade"].sum() / max(plant.sum(), 1)), 3)}
        for kind in ("warm", "native_warm"):
            a = arr(img(f"{p}_{kind}_{v}"))
            row[kind] = {"plant": stats(a, plant), "leaves_and_blades": stats(a, M["leaf"] | M["blade"]),
                         "body": stats(a, M["body"])}
        meas["play"][p][v] = row
if CHECK:
    ck = json.load(open(CHECK))
    meas["geometry"] = {k: {kk: v[kk] for kk in ("triangles", "leaves", "open_shells", "negative_volume",
                                                  "self_crossing_shells", "floating_leaves", "leaf_volume_cm3",
                                                  "body_seen_from_above", "bounds_blender_m")}
                        | {"leaf_leaf_crossings_seen": v["leaf_leaf_crossings"]["seen_any"],
                           "leaf_root_entries_seen": v["leaf_body_crossings"]["seen_any"]}
                        for k, v in ck["pieces"].items()}
json.dump(meas, open(f"{OUT}/us001_measures.json", "w"), indent=1)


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
paint_tiles = [(f"painting {k} x {b[0]}-{b[2]}, y {b[1]}-{b[3]}, 1:1", crops[k]) for k, b in REGIONS.items()]

# 1. comparison sheet (essential frame)
top = grid(paint_tiles, 3, 600, 260, "US001 against the approved painting (Blender Cycles frames, not Godot)")
mid = grid([("group warm front, 112.5 px/m, 2x", up(img("group_warm_front"), 2)),
            ("group native warm front, 112.5 px/m, 2x", up(img("group_native_warm_front"), 2)),
            ("group warm detail front, 300 px/m", img("group_detail_warm_front"))], 3, 600, 460)
pieces = grid([(f"{p.upper()} native warm front, 112.5 px/m, 3x", up(img(f"{p}_native_warm_front"), 3)) for p in PIECES],
              3, 600, 380)
lines = ["Luma p5/p25/p50/p75/p95, share under 40, median colour",
         "painting plant pixels (g > b + 25, g >= 0.9 r):"]
for k, v in meas["painting"].items():
    lines.append(f"  {k:5s} {v['luma_p5_25_50_75_95']}  under 40 {v['share_under_40']:.3f}  {v['median_colour']}")
lines.append("model plant pixels, native warm / warm, front and side views:")
for p in PIECES:
    for v in ("front", "side"):
        r = meas["play"][p][v]
        nw, w = r["native_warm"]["plant"], r["warm"]["plant"]
        lines.append(f"  {p:5s} {v:5s} native warm {nw['luma_p5_25_50_75_95']} under 40 {nw['share_under_40']:.3f} "
                     f"{nw['median_colour']}   warm {w['luma_p5_25_50_75_95']} {w['median_colour']}   body share {r['body_share']}")
if CHECK:
    lines.append("geometry (re-imported GLB): triangles, leaves, open / negative / self-crossing shells, floating leaves, "
                 "leaf-leaf crossings seen, leaf roots seen entering the body")
    for k, v in meas["geometry"].items():
        lines.append(f"  {k}: {v['triangles']} tris, {v['leaves']} leaves, {v['open_shells']}/{v['negative_volume']}/"
                     f"{v['self_crossing_shells']}, floating {v['floating_leaves']}, crossings seen "
                     f"{v['leaf_leaf_crossings_seen']}, roots seen {v['leaf_root_entries_seen']}, size "
                     f"{v['bounds_blender_m']['size']} m (Blender x, y, z)")
stack([top, mid, pieces, text_block(lines, 1800)]).save(f"{OUT}/us001_comparison.png")

# 2. play scale, per piece
for p in PIECES:
    tiles = []
    for v in VIEWS:
        for kind in ("warm", "native_warm", "neutral", "clay", "mask"):
            tiles.append((f"{p.upper()} {kind} {v}, 112.5 px/m, 3x", up(img(f"{p}_{kind}_{v}"), 3)))
    grid(tiles, 5, 560, 380 if p == "bank" else 320).save(f"{OUT}/us001_play_{p}.png")

# 3. detail
for p in PIECES:
    tiles = []
    for kind in ("warm", "clay", "mask"):
        for v in ("front", "side", "alt"):
            tiles.append((f"{p.upper()} {kind} {v}, 600 px/m", img(f"detail_{p}_{kind}_{v}")))
    w, h = img(f"detail_{p}_warm_front").size
    grid(tiles, 3, w, h).save(f"{OUT}/us001_detail_{p}.png")

# 4. group
tiles = []
for v in ("front", "side"):
    for kind in ("warm", "native_warm", "clay"):
        tiles.append((f"group {kind} {v}, 112.5 px/m, 2x", up(img(f"group_{kind}_{v}"), 2)))
    for kind in ("warm", "clay"):
        tiles.append((f"group detail {kind} {v}, 300 px/m", img(f"group_detail_{kind}_{v}")))
tiles.insert(5, ("painting oak, 1:1", crops["oak"]))
grid(tiles, 3, 800, 600, "US001 round a proxy tree base (proxy not in the GLB)").save(f"{OUT}/us001_group.png")
print("SHEETS_DONE")
