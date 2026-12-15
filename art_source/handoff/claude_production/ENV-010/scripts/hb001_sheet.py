"""ENV-010 HB001 sheets and colour measures (Fable). Pillow and numpy, pixel counting only. The approved reference and
the game's item atlas are read from Codex's branch with `git cat-file` at run time and not copied into this branch;
the sheets show crops of them.

  python3 hb001_sheet.py <render_dir> <out_dir> [check.json]

The painting has no purple herb (no pixel with r > g + 8 and b > g + 8). Crops shown for softness and scale only: the
painting's white and blush flower drift (x 460-600, y 820-990) and the cornflower blue (x 1690-1810, y 570-665), the
regions WF001 follows. Hue source: the game's magic flower icon, cell 10 of assets/art/diorama-items.png (4 x 4 grid),
the same cell the game slices.

Scale. Codex measured the game capture at 1440 px wide against the painting's 2048, so painting px x 0.703 equals
capture px at 112.5 px per metre. Painting crops are shown at 0.703 x 3 next to model frames at 3x.

Measures:
  herb pixels      in the play frames, the pixels the mask frame of the same view marks ffff00
  bloom pixels     herb pixels that read violet-pink: sRGB r > g + 25 and b > g + 12
  bloom share      bloom pixels / herb pixels
  ground ring      pixels 3 to 8 px outside the herb (the dirt or grass next to it)
  luma             0.2126 r + 0.7152 g + 0.0722 b; p5/p25/p50/p75/p95, median colour as hex
  hue              of the median bloom colour, degrees (HSV)
  legibility       in the legibility frames, the violet-pink pixels inside each piece's own pixels: the mask frames
                   legibility_mask_{hb,wf} mark the herbs and the WF001 drifts, and each marked pixel belongs to the
                   nearest pivot of its group. The WF001 drifts should have none, each herb many
"""
import sys, io, json, subprocess, colorsys
import numpy as np
from PIL import Image, ImageDraw

RD, OUT = sys.argv[1], sys.argv[2]
CHECK = sys.argv[3] if len(sys.argv) > 3 else None


def git_img(path):
    raw = subprocess.run(["git", "cat-file", "-p", "origin/codex/simm-art-handoff:" + path], check=True,
                         capture_output=True).stdout
    return Image.open(io.BytesIO(raw))


ref = git_img("art_source/handoff/claude_simm/APPROVED_REFERENCE.png").convert("RGB")
items = git_img("assets/art/diorama-items.png").convert("RGBA")
W_, H_ = items.size
cell = items.crop((round(2 * W_ / 4), round(2 * H_ / 4), round(3 * W_ / 4), round(3 * H_ / 4)))
ca = np.asarray(cell)
ys, xs = np.nonzero(ca[..., 3] > 80)
icon = cell.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
BG, FG, LBL = (28, 28, 28), (230, 230, 230), 22
CROPS = {"white and blush drift": (460, 820, 600, 990), "cornflower blue": (1690, 570, 1810, 665)}
CAPTURE = 0.703
PIECES = ("a", "b", "c")
VIEWS = ("front", "side")
LIGHTS = ("warm_grass", "shade_grass", "warm_dirt", "shade_dirt", "native_warm_grass", "native_shade_grass")
LAY = json.load(open(f"{RD}/hb001_frame_layout.json"))


def img(name):
    return Image.open(f"{RD}/{name}.png").convert("RGB")


def arr(im):
    return np.asarray(im).astype(np.float64)


def luma(a):
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def hexc(c):
    return "".join("%02X" % int(round(v)) for v in c)


def violet(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (r > g + 25) & (b > g + 12)


def stats(a, m):
    if not m.any():
        return {"pixels": 0}
    Y = luma(a)[m]
    med = np.median(a[m], axis=0)
    return {"pixels": int(m.sum()), "luma_p5_25_50_75_95": [round(float(np.percentile(Y, q)), 1) for q in (5, 25, 50, 75, 95)],
            "median_colour": hexc(med), "hue_deg": round(colorsys.rgb_to_hsv(*(med / 255))[0] * 360, 1)}


def mask(name):
    a = np.asarray(img(name)).astype(np.int16)
    return (a[..., 0] > 200) & (a[..., 1] > 200) & (a[..., 2] < 60)


def grow(m, k):
    out = m.copy()
    for dy in range(-k, k + 1):
        for dx in range(-k, k + 1):
            out |= np.roll(np.roll(m, dy, 0), dx, 1)
    return out


meas = {"definitions": __doc__.split("Measures:")[1].strip(), "icon": {}, "play": {}, "legibility": {}}
ia = np.asarray(icon).astype(np.float64)
iv = (ia[..., 3] > 200) & violet(ia[..., :3])
meas["icon"] = {"cell": "assets/art/diorama-items.png cell 10 (icon_magicFlower)", "size_px": list(icon.size),
                "petals": stats(ia[..., :3], iv)}
for p in PIECES:
    meas["play"][p] = {}
    for v in VIEWS:
        M = mask(f"{p}_mask_{v}")
        ring = grow(M, 8) & ~grow(M, 3)
        row = {"herb_px": int(M.sum())}
        for lt in LIGHTS:
            a = arr(img(f"{p}_{lt}_{v}"))
            B = M & violet(a)
            row[lt] = {"bloom": stats(a, B), "bloom_share": round(float(B.sum() / max(M.sum(), 1)), 3),
                       "herb": stats(a, M), "ground_ring": stats(a, ring)}
        meas["play"][p][v] = row
for name, fr in LAY["frames"].items():
    if not name.startswith("legibility_") or name.startswith("legibility_mask_"):
        continue
    view = name.rsplit("_", 1)[1]
    a = arr(img(name))
    V = violet(a)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    row = {}
    for grp in ("hb", "wf"):
        M = mask(f"legibility_mask_{grp}_{view}")
        keys = [k for k in fr["pivot_px"] if (k in PIECES) == (grp == "hb")]
        d = np.stack([(xx - fr["pivot_px"][k][0]) ** 2 + (yy - fr["pivot_px"][k][1]) ** 2 for k in keys])
        own = np.argmin(d, axis=0)
        for i, k in enumerate(keys):
            mk = M & (own == i)
            row[k] = {"piece_px": int(mk.sum()), "violet_px": int((mk & V).sum())}
    meas["legibility"][name] = row
if CHECK:
    ck = json.load(open(CHECK))
    meas["geometry"] = {k: {"triangles": v["triangles"], "parts": v["parts"], "brief": v["brief"],
                            "crown": v["crown"], "blooms_seen": v["heads_seen"],
                            "bloom_size_px_at_112_5": {vv: v["bloom_size_px_at_112_5"][vv]["median"]
                                                       for vv in ("front", "side")}}
                        for k, v in ck["pieces"].items()}
json.dump(meas, open(f"{OUT}/hb001_measures.json", "w"), indent=1)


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


def swatches(pairs, w, h=60):
    g = Image.new("RGB", (w, h + 22), BG)
    dr = ImageDraw.Draw(g)
    sw = w // len(pairs)
    for i, (label, hx) in enumerate(pairs):
        c = tuple(int(hx[j:j + 2], 16) for j in (0, 2, 4))
        dr.rectangle((i * sw + 4, 20, (i + 1) * sw - 4, h + 18), fill=c)
        dr.text((i * sw + 6, 4), f"{label} {hx}", fill=FG)
    return g


icon_bg = Image.new("RGBA", icon.size, (200, 190, 170, 255))
icon_bg.alpha_composite(icon)
icon_bg = icon_bg.convert("RGB")
crops = {k: ref.crop(b) for k, b in CROPS.items()}
ptiles = [(f"painting {k} x {b[0]}-{b[2]}, y {b[1]}-{b[3]}, x 0.703 x 3",
           crops[k].resize((round((b[2] - b[0]) * CAPTURE * 3), round((b[3] - b[1]) * CAPTURE * 3)), Image.LANCZOS))
          for k, b in CROPS.items()]

# 1. comparison sheet (essential frame)
top = grid([("hue source: the game's magic flower icon (diorama-items cell 10)", icon_bg)] + ptiles, 3, 640, 380,
           "HB001 collectible herbs (Blender Cycles frames, not Godot). The painting has no purple herb: crops for "
           "softness and scale only")
pal = swatches([("icon median", meas["icon"]["petals"].get("median_colour", "000000")), ("HB base", "9F48A6"),
                ("HB mid", "BF6AC4"), ("HB end", "D592D8"), ("HB centre", "ECBB4E"), ("WF cream", "EADFC6"),
                ("WF blush", "EBB3AC"), ("WF gold", "E4CA36"), ("WF blue", "4B90F0")], 1920)
leg = grid([("legibility on grass, sun, front, 112.5 px/m, 3x", up(img("legibility_grass_warm_front"), 3)),
            ("legibility on grass, tree shade, front, 112.5 px/m, 3x", up(img("legibility_grass_shade_front"), 3))],
           2, 1040, 340, fit=False)
alone = grid([(f"{p.upper()} {lt.replace('_', ' ')} front, 112.5 px/m, 4x", up(img(f"{p}_{lt}_front"), 4))
              for p in PIECES for lt in ("warm_grass", "shade_grass", "warm_dirt", "shade_dirt")], 4, 480, 310,
             fit=False)
dets = grid([(f"{p.upper()} sun front, 600 px/m", img(f"detail_{p}_warm_front")) for p in PIECES], 3, 640, 330,
            fit=False)
lines = ["Bloom pixels (r > g + 25 and b > g + 12 inside the herb mask): luma p5/p25/p50/p75/p95, median colour, hue, "
         "share of the herb's pixels (hb001_measures.json)",
         f"  icon petals: {meas['icon']['petals'].get('luma_p5_25_50_75_95')} {meas['icon']['petals'].get('median_colour')} "
         f"hue {meas['icon']['petals'].get('hue_deg')}"]
for p in PIECES:
    for lt in ("warm_grass", "shade_grass", "native_warm_grass", "native_shade_grass"):
        r = meas["play"][p]["front"][lt]
        b = r["bloom"]
        lines.append(f"  {p.upper()} front {lt:18s} bloom {b.get('luma_p5_25_50_75_95')} {b.get('median_colour')} "
                     f"hue {b.get('hue_deg')} share {r['bloom_share']}   ground ring {r['ground_ring'].get('median_colour')} "
                     f"luma {r['ground_ring'].get('luma_p5_25_50_75_95', [0, 0, 0])[2]}")
lines.append("Legibility: violet-pink pixels / the piece's own pixels (mask frames), front views")
for name in ("legibility_grass_warm_front", "legibility_grass_shade_front", "legibility_dirt_warm_front",
             "legibility_dirt_shade_front"):
    r = meas["legibility"][name]
    lines.append("  " + name[11:] + ": " + ", ".join(f"{k} {v['violet_px']}/{v['piece_px']}" for k, v in r.items()))
if CHECK:
    lines.append("Geometry (re-imported GLB): triangles, blooms, buds, height, width, bloom diameters, stems' feet "
                 "from the origin, blooms seen at 40 % front")
    for k, v in meas["geometry"].items():
        b = v["brief"]
        lines.append(f"  {k}: {v['triangles']} tris, {b['blooms']} blooms, {b['buds']} buds, {b['height_m']} m tall, "
                     f"{b['width_m']} m wide, blooms {b['bloom_diameter_m_min_max']} m, feet within "
                     f"{v['crown']['max_foot_distance_from_origin_m']} m, seen front {v['blooms_seen']['front']['heads_seen_40pct']}"
                     f"/{b['blooms']}, bloom {v['bloom_size_px_at_112_5']['front']} px at play scale")
stack([top, pal, leg, alone, dets, text_block(lines, 1920)]).save(f"{OUT}/hb001_comparison.png")

# 2. play scale, per herb
tiles = []
for p in PIECES:
    for v in VIEWS:
        for kind in LIGHTS + ("clay", "mask"):
            tiles.append((f"{p.upper()} {kind.replace('_', ' ')} {v}, 4x", up(img(f"{p}_{kind}_{v}"), 4)))
grid(tiles, 8, 400, 300, "HB001 herbs alone at play scale, 112.5 px/m (sun and tree shade, dirt and grass proxies; "
     "clay on grey)").save(f"{OUT}/hb001_play.png")

# 3. detail per herb
for p in PIECES:
    tiles = []
    for v in ("front", "reverse", "low"):
        for kind in ("warm", "shade", "clay"):
            tiles.append((f"{p.upper()} {'sun' if kind == 'warm' else kind} {v}, 600 px/m", img(f"detail_{p}_{kind}_{v}")))
    grid(tiles, 3, 380, 310, f"HB001_{p.upper()} at 600 px/m: front, reverse (35 down from behind), low root "
         "check (8 down)").save(f"{OUT}/hb001_detail_{p}.png")

# 4. legibility beside WF001
tiles = []
for gk in ("grass", "dirt"):
    for kind in ("warm", "shade", "native_warm", "native_shade"):
        for v in VIEWS:
            tiles.append((f"{gk} {kind.replace('_', ' ').replace('warm', 'sun')} {v}, 112.5 px/m, 3x",
                          up(img(f"legibility_{gk}_{kind}_{v}"), 3)))
grid(tiles, 2, 1040, 350, "HB001 beside WF001 at play scale. Left to right: WF cream, HB A, WF blue, HB B, WF gold, "
     "HB C, WF blush").save(f"{OUT}/hb001_legibility.png")
print("SHEETS_DONE")
