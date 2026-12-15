"""ENV-010 ST001 sheets and colour measures (Fable). Pillow and numpy, pixel counting only. The approved reference is
read from Codex's branch with `git cat-file` at run time and not copied into this branch; the sheets show crops of it.

  python3 st001_sheet.py <render_dir> <out_dir> [check.json]

Painting regions: the small grey stones Codex names in 4a1dc14 near (1210, 780) and (790, 958). Measure boxes are
tight round each stone: path x 1178-1256 y 752-806 (the stone on the path) and grass x 752-850 y 926-990 (the stone in
the grass). Crop boxes for the sheets add a margin: path x 1140-1300 y 720-840, grass x 720-880 y 890-1010.

Scale. Codex measured the game capture at 1440 px wide against the painting's 2048, so painting px x 0.703 equals
capture px at 112.5 px per metre. The comparison rows show the painting crops scaled by 0.703 x 4 = 2.81 and the model
frames (112.5 px/m) at 4x, so sizes compare directly. At that scale the painted stones are about 0.43 m (path) and
0.51 m (grass) wide; Codex asked for 0.34 to 0.43 m pieces.

Measures:
  painting stone pixels  inside a measure box, sRGB 0-255: max - min < 55 (grey), luma > 60, and not green
                         (g > r + 4 and g > b + 20 is green). Luma 0.2126 r + 0.7152 g + 0.0722 b.
  model stone pixels     in the play frames, the pixels the mask frame of the same view marks ffff00
  model ground pixels    in the trio dirt frames, the pixels that are not stone (mask) and not within 3 px of it
  luma p5/p25/p50/p75/p95, median colour (per channel median) as hex.
  warm and native_warm   the two light set-ups of the frames (render_pebbles_st001.py); native_warm is the nearest
                         proxy of the game's look without SSAO.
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
REGIONS = {"path": (1178, 752, 1256, 806), "grass": (752, 926, 850, 990)}
CROPS = {"path": (1140, 720, 1300, 840), "grass": (720, 890, 880, 1010)}
CAPTURE = 0.703
PIECES = ("a", "b", "c")
VIEWS = ("front", "side", "low")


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


def stone_sel(c):
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    green = (g > r + 4) & (g > b + 20)
    return (c.max(-1) - c.min(-1) < 55) & (luma(c) > 60) & ~green


def mask(name):
    a = np.asarray(img(name)).astype(np.int16)
    return (a[..., 0] > 200) & (a[..., 1] > 200) & (a[..., 2] < 60)


def grow(m, k):
    out = m.copy()
    for dy in range(-k, k + 1):
        for dx in range(-k, k + 1):
            out |= np.roll(np.roll(m, dy, 0), dx, 1)
    return out


meas = {"definitions": __doc__.split("Measures:")[1].strip(), "painting": {}, "play": {}, "trio": {}}
A = arr(ref)
for k, (x0, y0, x1, y1) in REGIONS.items():
    c = A[y0:y1, x0:x1]
    m = stone_sel(c)
    ys, xs = np.nonzero(m)
    meas["painting"][k] = {"box_xyxy": [x0, y0, x1, y1], "stone": stats(c, m),
                           "stone_extent_px": [int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)],
                           "stone_width_m_at_capture_scale": round((xs.max() - xs.min() + 1) * CAPTURE / 112.5, 3)}
alls = np.concatenate([A[y0:y1, x0:x1][stone_sel(A[y0:y1, x0:x1])] for x0, y0, x1, y1 in REGIONS.values()])
meas["painting"]["all_stone"] = stats(alls[None], np.ones((1, len(alls)), bool))
for p in PIECES:
    meas["play"][p] = {}
    for v in VIEWS:
        M = mask(f"{p}_mask_{v}")
        row = {"stone_px": int(M.sum())}
        for kind in ("warm", "native_warm"):
            row[kind] = stats(arr(img(f"{p}_{kind}_{v}")), M)
        meas["play"][p][v] = row
for v in VIEWS:
    M = mask(f"trio_dirt_mask_{v}")
    G = ~grow(M, 3)
    row = {"stone_px": int(M.sum())}
    for kind in ("warm", "native_warm"):
        a = arr(img(f"trio_dirt_{kind}_{v}"))
        row[kind] = {"stone": stats(a, M), "ground": stats(a, G)}
    meas["trio"][v] = row
if CHECK:
    ck = json.load(open(CHECK))
    meas["geometry"] = {k: {kk: v[kk] for kk in ("triangles", "shells", "open_edges", "self_crossing_pairs",
                                                  "size_godot_m", "gap_to_stone_m", "main_share", "contact_share",
                                                  "crease_deg")}
                        for k, v in ck["pieces"].items()}
json.dump(meas, open(f"{OUT}/st001_measures.json", "w"), indent=1)


def grid(tiles, cols, tw, th, title=None, fit=True):
    rows = (len(tiles) + cols - 1) // cols
    top = 30 if title else 0
    g = Image.new("RGB", (cols * tw, top + rows * (th + LBL)), BG)
    dr = ImageDraw.Draw(g)
    if title:
        dr.text((8, 9), title, fill=FG)
    for i, (label, im) in enumerate(tiles):
        x, y = (i % cols) * tw, top + (i // cols) * (th + LBL)
        if im is not None:
            s = min(tw / im.size[0], th / im.size[1]) if fit else 1.0
            im = im.resize((max(1, round(im.size[0] * s)), max(1, round(im.size[1] * s))),
                           Image.NEAREST if s >= 2 else Image.LANCZOS)
            g.paste(im, (x + (tw - im.size[0]) // 2, y + LBL + (th - im.size[1]) // 2))
        dr.text((x + 6, y + 5), label, fill=FG)
    return g


def up(im, k):
    return im.resize((im.size[0] * k, im.size[1] * k), Image.NEAREST)


def capture_scale(im, k=4):
    s = CAPTURE * k
    return im.resize((round(im.size[0] * s), round(im.size[1] * s)), Image.LANCZOS)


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


crops = {k: ref.crop(b) for k, b in CROPS.items()}
paint_tiles = [(f"painting {k} x {b[0]}-{b[2]}, y {b[1]}-{b[3]}, x 0.703 x 4 (game capture scale, 4x)",
                capture_scale(crops[k])) for k, b in CROPS.items()]

# 1. comparison sheet (essential frame). Rows 1 and 2 are at the same magnification: the painting at the game
# capture's scale (0.703) times 4, each piece at 112.5 px per metre times 4.
top = grid(paint_tiles, 2, 960, 360, "ST001 against the approved painting (Blender Cycles frames, not Godot). "
           "Rows 1 and 2 at the same scale (112.5 px/m, 4x)", fit=False)
alone = grid([(f"{p.upper()} alone on dirt, native warm front, 112.5 px/m, 4x", up(img(f"{p}_native_warm_front"), 4))
              for p in PIECES], 3, 640, 270, fit=False)
mid = grid([("trio on dirt, warm front, 112.5 px/m, 3x", up(img("trio_dirt_warm_front"), 3)),
            ("trio in grass, native warm front, 112.5 px/m, 3x", up(img("trio_grass_native_warm_front"), 3))],
           2, 960, 340, fit=False)
dets = grid([(f"{p.upper()} warm front, 600 px/m", img(f"detail_{p}_warm_front")) for p in PIECES], 3, 640, 310,
            fit=False)
lines = ["Luma p5/p25/p50/p75/p95 and median colour (selections in st001_measures.json)",
         "painting stone pixels:"]
for k in REGIONS:
    v = meas["painting"][k]
    lines.append(f"  {k:5s} stone {v['stone'].get('luma_p5_25_50_75_95')} {v['stone'].get('median_colour')} "
                 f"({v['stone']['pixels']} px), {v['stone_extent_px'][0]} px wide = {v['stone_width_m_at_capture_scale']} m "
                 f"at the capture scale")
v = meas["painting"]["all_stone"]
lines.append(f"  all   stone {v['luma_p5_25_50_75_95']} {v['median_colour']} ({v['pixels']} px)")
lines.append("model stone pixels, native warm / warm, front and side views, each piece alone on dirt:")
for p in PIECES:
    for vv in ("front", "side"):
        r = meas["play"][p][vv]
        nw, w = r["native_warm"], r["warm"]
        lines.append(f"  {p.upper()} {vv:5s} native warm {nw.get('luma_p5_25_50_75_95')} {nw.get('median_colour')}   "
                     f"warm {w.get('luma_p5_25_50_75_95')} {w.get('median_colour')}   ({r['stone_px']} px)")
for vv in ("front", "side"):
    r = meas["trio"][vv]
    lines.append(f"  trio {vv:5s} ground native warm {r['native_warm']['ground'].get('median_colour')}  "
                 f"warm {r['warm']['ground'].get('median_colour')}   stone native warm {r['native_warm']['stone'].get('median_colour')}")
if CHECK:
    lines.append("geometry (re-imported GLB): triangles, shells, open edges, self-crossing pairs, size (Godot width, height, "
                 "depth), chip gaps, stone share of volume, flat foot share")
    for k, v in meas["geometry"].items():
        s = v["size_godot_m"]
        lines.append(f"  {k}: {v['triangles']} tris, {v['shells']} shells, {v['open_edges']} open, {v['self_crossing_pairs']} "
                     f"crossing, {s['width_x']} x {s['height_z']} x {s['depth_y']} m, gaps {v['gap_to_stone_m']} m, "
                     f"stone {v['main_share']}, foot {v['contact_share']}")
stack([top, alone, mid, dets, text_block(lines, 1920)]).save(f"{OUT}/st001_comparison.png")

# 2. play scale, per piece
tiles = []
for p in PIECES:
    for v in VIEWS:
        for kind in ("warm", "native_warm", "clay", "mask"):
            tiles.append((f"{p.upper()} {kind} {v}, 112.5 px/m, 4x", up(img(f"{p}_{kind}_{v}"), 4)))
grid(tiles, 4, 400, 270, "ST001 pieces alone at play scale (dirt ground; clay frames on grey)").save(f"{OUT}/st001_play.png")

# 3. detail per piece
for p in PIECES:
    tiles = []
    for v in ("front", "reverse", "low"):
        for kind in ("warm", "clay"):
            tiles.append((f"{p.upper()} {kind} {v}, 600 px/m", img(f"detail_{p}_{kind}_{v}")))
    grid(tiles, 2, 440, 300).save(f"{OUT}/st001_detail_{p}.png")

# 4. trio on the three grounds
tiles = []
for gk, kinds in (("clay", ("clay",)), ("dirt", ("warm", "native_warm")), ("grass", ("warm", "native_warm"))):
    for kind in kinds:
        for v in VIEWS:
            tiles.append((f"{gk} {kind} {v}, 112.5 px/m, 3x", up(img(f"trio_{gk}_{kind}_{v}"), 3)))
tiles.append(("painting path, capture scale x 3", crops["path"].resize((round(160 * CAPTURE * 3), round(120 * CAPTURE * 3)), Image.LANCZOS)))
tiles.append(("painting grass, capture scale x 3", crops["grass"].resize((round(160 * CAPTURE * 3), round(120 * CAPTURE * 3)), Image.LANCZOS)))
grid(tiles, 3, 800, 340, "ST001 three pieces on clay, dirt and grass proxies (proxies not in the GLB)").save(
    f"{OUT}/st001_grounds.png")
print("SHEETS_DONE")
