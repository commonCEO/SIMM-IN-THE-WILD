"""ENV-007 berry bush BR006 review sheets and image measures (Fable). Deterministic; crop, resize, line drawing and
pixel counting only. The approved reference is read from Codex's branch with `git cat-file` at run time and not
stored here.

  python3 br006_sheet.py <renders_dir> <check_br006.json> <out_dir> [<leaf_contacts.json> [<views.json> [<shells.json>]]]

<views.json> is the output of measure_bush_views.py for the tags br005 and br006; its berry 20 backing, outline
tenths and core and stem pixels are added to the comparison sheet's table and to br006_measures.json. <shells.json>
is the output of check_leaf_shells.py for br005 and br006; its totals are added the same way.

<renders_dir> holds the frames of render_bush_br006.py (BR005 and BR006 under the same rig, Cycles, not Godot).
Writes:
  br006_compare.png       the painted bushes (x 360-725, y 680-935) beside BR005 and BR006 at play scale
                          (112.5 px/m), native warm proxy, front and side, 4x nearest; the BR006 warm detail views;
                          the measures in a table.
  br006_play_scale.png    BR005 and BR006 at 112.5 px/m, front and side, in warm, neutral, both native proxies,
                          clay and mask, 3x nearest, with the painting crop at 1:1 and 3x nearest.
  br006_detail.png        BR005 and BR006 at 600 px/m, front and side, in neutral, warm, clay and mask.
  br006_br005_matched.png BR005 and BR006 packet views (900 px/m), clay and colour, front and alternate.
  br006_low_stalks.png    BR005 and BR006 from the low view (12 degrees down, front), 600 px/m in clay, warm and
                          mask and play size (112.5 px/m, 4x nearest) in warm and clay: the fruit stalks.
  br006_close.png         BR005 and BR006 close views at 2400 px per metre of the crown, the right shoulder and the
                          lowest right berry, front and side, colour and clay (the leaf shells).
  br006_measures.json     the measures below.

Measures:
  blue: pixels with b > max(r, g) + 10 in 8-bit display values; Rec. 709 luma 0.2126 r + 0.7152 g + 0.0722 b; count,
        median and 99th percentile. The threshold 10 is the one that reproduces Codex's figure for the first painted
        bush most closely (82 and 193 in Codex's note; 81.6 and 188.7 here); 0 and 20 are listed for comparison.
  berries (mask frames): berry pixels' height in the bush silhouette (0 at the lowest silhouette pixel, 1 at the
        highest), median and share above half height; spread across and up (standard deviation of berry pixel x and
        y, each over the silhouette width and height); separate berry patches (4-connected, at least 30 px at detail
        scale, 3 px at play scale).
  core: pixels of the hidden inner core (mask ff0000).
  silhouette: intersection over union of the BR005 and BR006 silhouettes in the same frame.
  leaves: luma of leaf pixels (mask 00ff00 in the matching mask frame), 10th, 50th and 90th percentiles, and the share
        under luma 60 (deep shade between sprays). In the painting, leaf pixels are g > b + 40 and g >= 0.9 r inside
        each bush's interior box (left x 380-540, y 690-860; right x 600-720, y 800-930), so that little grass is
        counted.
  clay leaves (dark cups): the same leaf luma in the clay frames (white material, no paint, same rig) at play scale
        and 600 px/m, with the share under luma 40. In clay a leaf darkens only from its shape, its normals and the
        light it gets, so a cup whose skins cross shows here as extra dark leaf pixels.
"""
import io, json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

RD, CHECK, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
CONTACTS = sys.argv[4] if len(sys.argv) > 4 else None
VIEWSJ = sys.argv[5] if len(sys.argv) > 5 else None
SHELLSJ = sys.argv[6] if len(sys.argv) > 6 else None
LOW_RIGHT = "20"                                   # Codex's lowest right berry, Godot (0.249, 0.066, 0.206)
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
BG, FG, LBL = (28, 28, 28), (230, 230, 230), 22
PAINT = (360, 680, 725, 935)                       # the two painted bushes (Codex's crop)
PAINT_L, PAINT_R = (360, 680, 560, 880), (560, 780, 725, 935)
# The painted bushes' top and base rows, read by eye from the crop (for the berry height share only).
PAINT_ROWS = {"left": (683, 867), "right": (770, 930)}
KEYS = ("br005", "br006")
VIEWS = ("front", "side", "low")
VIEWS2 = ("front", "side")                         # the two play cameras (comparison sheet)


def img(name):
    return Image.open(f"{RD}/{name}.png").convert("RGB")


def arr(im):
    return np.asarray(im).astype(np.float64)


def luma(a):
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def blue(a, t=10):
    m = a[..., 2] > np.maximum(a[..., 0], a[..., 1]) + t
    Y = luma(a)[m]
    if not m.any():
        return {"pixels": 0}
    return {"pixels": int(m.sum()), "median": round(float(np.median(Y)), 1), "p99": round(float(np.percentile(Y, 99)), 1)}


def masks(name):
    a = np.asarray(img(name)).astype(np.int16)
    hi, lo = a > 200, a < 60
    return {"leaf": lo[..., 0] & hi[..., 1] & lo[..., 2], "core": hi[..., 0] & lo[..., 1] & lo[..., 2],
            "berry": lo[..., 0] & lo[..., 1] & hi[..., 2], "stem": hi[..., 0] & hi[..., 1] & lo[..., 2],
            "fg": a.sum(axis=2) > 60}


def patches(m, min_px):
    """4-connected patches of a boolean image, sizes of those with at least min_px pixels"""
    lab = np.zeros(m.shape, np.int32)
    sizes = []
    H, W = m.shape
    for y0, x0 in zip(*np.nonzero(m)):
        if lab[y0, x0]:
            continue
        n = len(sizes) + 1
        stack, cnt = [(y0, x0)], 0
        lab[y0, x0] = n
        while stack:
            y, x = stack.pop()
            cnt += 1
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < H and 0 <= xx < W and m[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = n
                    stack.append((yy, xx))
        sizes.append(cnt)
    return sorted([s for s in sizes if s >= min_px], reverse=True)


def berry_layout(M, min_px):
    fg, b = M["fg"], M["berry"]
    ys, xs = np.nonzero(fg)
    top, base, left, right = ys.min(), ys.max(), xs.min(), xs.max()
    by, bx = np.nonzero(b)
    h = (base - by) / (base - top)
    p = patches(b, min_px)
    return {"berry_px": int(b.sum()), "core_px": int(M["core"].sum()), "silhouette_px": int(fg.sum()),
            "height_in_silhouette_median": round(float(np.median(h)), 3),
            "share_above_half_height": round(float((h > 0.5).mean()), 3),
            "spread_across_over_width": round(float(bx.std() / (right - left)), 3),
            "spread_up_over_height": round(float(by.std() / (base - top)), 3),
            "patches": len(p), "patch_px": p}


def leaves(a, M, clay=False):
    Y = luma(a)[M["leaf"]]
    out = {"p10": round(float(np.percentile(Y, 10)), 1), "p50": round(float(np.median(Y)), 1),
           "p90": round(float(np.percentile(Y, 90)), 1), "share_under_60": round(float((Y < 60).mean()), 3)}
    if clay:
        out["share_under_40"] = round(float((Y < 40).mean()), 3)
        out["leaf_px"] = int(Y.size)
    return out


meas = {"definitions": __doc__.split("Measures:")[1].strip(), "painting": {}, "play": {}, "detail": {}}
A = arr(ref)
for tag, box in (("both", PAINT), ("left", PAINT_L), ("right", PAINT_R)):
    c = A[box[1]:box[3], box[0]:box[2]]
    meas["painting"][tag] = {"box_xyxy": list(box), **{f"blue_t{t}": blue(c, t) for t in (0, 10, 20)}}
PAINT_LEAF = {"left": (380, 690, 540, 860), "right": (600, 800, 720, 930)}
for tag, box in PAINT_LEAF.items():
    c = A[box[1]:box[3], box[0]:box[2]]
    m = (c[..., 1] > c[..., 2] + 40) & (c[..., 1] >= 0.9 * c[..., 0])
    Y = luma(c)[m]
    meas["painting"][tag]["leaves"] = {"box_xyxy": list(box), "pixels": int(m.sum()),
                                       "p10": round(float(np.percentile(Y, 10)), 1), "p50": round(float(np.median(Y)), 1),
                                       "p90": round(float(np.percentile(Y, 90)), 1), "share_under_60": round(float((Y < 60).mean()), 3)}
for tag, (top, base) in PAINT_ROWS.items():
    box = PAINT_L if tag == "left" else PAINT_R
    c = A[top:base, box[0]:box[2]]
    m = c[..., 2] > np.maximum(c[..., 0], c[..., 1]) + 10
    ys = np.nonzero(m)[0]
    h = (base - top - ys) / (base - top)
    meas["painting"][tag]["blue_height_in_bush_median"] = round(float(np.median(h)), 3)
    meas["painting"][tag]["blue_share_above_half_height"] = round(float((h > 0.5).mean()), 3)
    meas["painting"][tag]["bush_rows_by_eye"] = [top, base]

for v in VIEWS:
    for k in KEYS:
        M = masks(f"{k}_mask_{v}")
        row = {"berries": berry_layout(M, 3)}
        for kind in ("warm", "native_warm", "neutral", "native_neutral"):
            a = arr(img(f"{k}_{kind}_{v}"))
            row[f"blue_{kind}"] = {f"t{t}": blue(a, t) for t in (0, 10, 20)}
            row[f"leaves_{kind}"] = leaves(a, M)
        row["leaves_clay"] = leaves(arr(img(f"{k}_clay_{v}")), M, clay=True)
        meas["play"][f"{k}_{v}"] = row
        Md = masks(f"detail_mask_{v}_{k}")
        drow = {"berries": berry_layout(Md, 30)}
        for kind in ("warm", "neutral"):
            a = arr(img(f"detail_{kind}_{v}_{k}"))
            drow[f"blue_{kind}"] = {f"t{t}": blue(a, t) for t in (0, 10, 20)}
            drow[f"leaves_{kind}"] = leaves(a, Md)
        drow["leaves_clay"] = leaves(arr(img(f"detail_clay_{v}_{k}")), Md, clay=True)
        meas["detail"][f"{k}_{v}"] = drow
    for scale, pre in (("play", "{k}_mask_" + v), ("detail", "detail_mask_" + v + "_{k}")):
        m2, m3 = (masks(pre.format(k=k))["fg"] for k in KEYS)
        meas[scale][f"silhouette_iou_{v}"] = round(float((m2 & m3).sum() / (m2 | m3).sum()), 3)
meas["geometry"] = {k: v["summary"] for k, v in json.load(open(CHECK))["versions"].items()}
if CONTACTS:
    meas["leaf_contacts"] = {k: {x: r[x] for x in ("contacting_pairs", "leaves_with_contact", "visible_pairs_any_camera",
                                                   "visible_pairs_by_camera", "leaf_components")}
                             for k, r in json.load(open(CONTACTS))["results"].items()}
if VIEWSJ:
    vr = json.load(open(VIEWSJ))["results"]
    meas["ray_views"] = {k: {v: {"lowest_right_berry": vr[k]["views"][v]["berries"].get(LOW_RIGHT),
                                 "width_px": vr[k]["views"][v]["width_px"],
                                 "tenth_widths_bottom_up": [t["width_px_median"] for t in vr[k]["views"][v]["tenths_bottom_up"]],
                                 "tenth_right_px_bottom_up": [t["right_px"] for t in vr[k]["views"][v]["tenths_bottom_up"]],
                                 "core_px": vr[k]["views"][v]["core_px"], "stem_px": vr[k]["views"][v]["stem_px"]}
                             for v in ("front", "side", "low", "alt")} for k in KEYS if k in vr}
if SHELLSJ:
    sr = json.load(open(SHELLSJ))["results"]
    meas["leaf_shells"] = {k: {"totals": sr[k]["totals"], "by_triangle_count": sr[k]["by_triangle_count"]} for k in KEYS if k in sr}
json.dump(meas, open(f"{OUT}/br006_measures.json", "w"), indent=1)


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


P = ref.crop(PAINT)

# 1. play scale
tiles = [("painting x 360-725, y 680-935, 1:1", P), ("painting, 3x nearest", up(P, 3))]
sheet_top = grid(tiles, 2, 1100, 765)
rows = []
for v in VIEWS:
    tiles = []
    for kind in ("warm", "native_warm", "neutral", "native_neutral", "clay", "mask"):
        for k in KEYS:
            tiles.append((f"{k.upper()} {kind} {v}, 112.5 px/m, 3x", up(img(f"{k}_{kind}_{v}"), 3)))
    rows.append(grid(tiles, 4, 450, 390))
H = sheet_top.size[1] + sum(r.size[1] for r in rows)
g = Image.new("RGB", (max(sheet_top.size[0], rows[0].size[0]), H), BG)
y = 0
for part in [sheet_top] + rows:
    g.paste(part, (0, y))
    y += part.size[1]
g.save(f"{OUT}/br006_play_scale.png")

# 2. detail
tiles = []
for kind in ("neutral", "warm", "clay", "mask"):
    for v in VIEWS:
        for k in KEYS:
            tiles.append((f"{k.upper()} {kind} {v}, 600 px/m", img(f"detail_{kind}_{v}_{k}")))
grid(tiles, 4, 560, 480).save(f"{OUT}/br006_detail.png")

# 3. packet views
tiles = []
for kind in ("color", "clay"):
    for v in ("front", "alt"):
        for k in KEYS:
            tiles.append((f"{k.upper()} {kind} {v}, 900 px/m", img(f"{k}_packet_{kind}_{v}")))
grid(tiles, 4, 570, 480).save(f"{OUT}/br006_br005_matched.png")

# 4. comparison sheet
tiles = [("painting (Codex crop), 2x nearest", up(P, 2))]
for v in VIEWS2:
    for k in KEYS:
        tiles.append((f"{k.upper()} native warm {v}, 112.5 px/m, 4x", up(img(f"{k}_native_warm_{v}"), 4)))
tiles += [("BR006 warm detail front, 600 px/m", img("detail_warm_front_br006")),
          ("BR006 warm detail side, 600 px/m", img("detail_warm_side_br006"))]
top = grid(tiles[:1] + tiles[1:3], 3, 730, 520)
mid = grid(tiles[3:5] + tiles[5:6], 3, 730, 520)
low = grid([tiles[6]], 3, 730, 780 if VIEWSJ else 520)    # room for the ray-cast lines


def f(x):
    return "n/a" if x is None else f"{x}"


lines = ["Measures (br006_measures.json; Cycles frames under the same rig, not Godot)", ""]
pb = meas["painting"]
lines.append(f"Blue b > max(r,g)+10, luma median / p99:  painting left {pb['left']['blue_t10']['median']} / "
             f"{pb['left']['blue_t10']['p99']},  right {pb['right']['blue_t10']['median']} / {pb['right']['blue_t10']['p99']}")
for v in VIEWS2:
    s = []
    for k in KEYS:
        b = meas["play"][f"{k}_{v}"]["blue_native_warm"]["t10"]
        s.append(f"{k.upper()} {b.get('median')} / {b.get('p99')}")
    lines.append(f"  native warm play {v}: " + ",  ".join(s))
for v in VIEWS:
    s = []
    for k in KEYS:
        b = meas["detail"][f"{k}_{v}"]["blue_warm"]["t10"]
        s.append(f"{k.upper()} {b.get('median')} / {b.get('p99')}")
    lines.append(f"  warm detail {v}: " + ",  ".join(s))
lines.append("")
lines.append(f"Berry height in silhouette, median (share above half):  painting left "
             f"{pb['left']['blue_height_in_bush_median']} ({pb['left']['blue_share_above_half_height']}), right "
             f"{pb['right']['blue_height_in_bush_median']} ({pb['right']['blue_share_above_half_height']})")
for v in VIEWS:
    s = []
    for k in KEYS:
        b = meas["detail"][f"{k}_{v}"]["berries"]
        s.append(f"{k.upper()} {b['height_in_silhouette_median']} ({b['share_above_half_height']}), across/up "
                 f"{b['spread_across_over_width']}/{b['spread_up_over_height']}, {b['patches']} patches")
    lines.append(f"  detail {v}: " + ";  ".join(s))
for v in VIEWS:
    s = [f"{k.upper()} core {meas['detail'][f'{k}_{v}']['berries']['core_px']} px, berries "
         f"{meas['detail'][f'{k}_{v}']['berries']['berry_px']} px" for k in KEYS]
    lines.append(f"  detail {v}: " + ",  ".join(s) + f",  silhouette IoU {meas['detail'][f'silhouette_iou_{v}']}")
for v in VIEWS:
    s = []
    for k in KEYS:
        L = meas["detail"][f"{k}_{v}"]["leaves_warm"]
        s.append(f"{k.upper()} p10/p50/p90 {L['p10']}/{L['p50']}/{L['p90']}, under 60: {L['share_under_60']}")
    lines.append(f"  leaf luma warm detail {v}: " + ";  ".join(s))
for v in VIEWS:
    s = []
    for k in KEYS:
        L = meas["detail"][f"{k}_{v}"]["leaves_clay"]
        s.append(f"{k.upper()} p10/p50 {L['p10']}/{L['p50']}, under 60/40: {L['share_under_60']}/{L['share_under_40']}")
    lines.append(f"  leaf luma clay detail {v}: " + ";  ".join(s))
G = meas["geometry"]
lines.append("")
for k in KEYS:
    s = G[k]
    su = s["support"]
    lines.append(f"{k.upper()}: {s['triangles_total']} tris, size {s['bounds_blender_m']['size']}, berry height median "
                 f"{s['berry_height_m']['median']} m, leaf/core crossings {s['crossing_pairs']['leaf']}/"
                 f"{s['crossing_pairs']['core']}, min leaf gap {s['leaf_gap_m']['min']} m")
    lines.append(f"   berries on a stalk {su['berries_supported']}/22, stems through another berry "
                 f"{su['berries_with_more_than_one_stem_crossing']}, min gap to other stems {su['gap_to_other_stems_m']['min']} m")
    if CONTACTS and k in meas["leaf_contacts"]:
        c = meas["leaf_contacts"][k]
        lines.append(f"   leaf piercing (welded pieces, cores out): {c['contacting_pairs']} pairs, seen from a review view "
                     f"{c['visible_pairs_any_camera']}")
if SHELLSJ:
    lines.append("")
    lines.append("Leaf shells (check_leaf_shells.py: welded, split by shared edges; crossings between triangles sharing no vertex)")
    for k in KEYS:
        if k in meas["leaf_shells"]:
            t = meas["leaf_shells"][k]["totals"]
            lines.append(f"  {k.upper()}: {t['crossing_shells']} of {t['shells']} shells cross themselves ({t['crossing_pairs']} pairs), "
                         f"{t['negative_volume']} negative volume, {t['open_or_misoriented']} open or misoriented")
if VIEWSJ:
    R = meas["ray_views"]
    lines.append("")
    lines.append("Ray cast at 600 px/m (measure_bush_views.py): lowest right berry (20), share of its pixels within 3 px of a leaf")
    for v in ("front", "side", "low"):
        s = [f"{k.upper()} {R[k][v]['lowest_right_berry']['near_leaf_3px']} of {R[k][v]['lowest_right_berry']['px']} px"
             for k in KEYS if k in R]
        lines.append(f"  {v}: " + ",  ".join(s))
    for k in KEYS:
        if k in R:
            lines.append(f"  {k.upper()} front outline widths by tenth, bottom up: {R[k]['front']['tenth_widths_bottom_up']}")
    for v in ("front", "side", "low", "alt"):
        s = [f"{k.upper()} core {R[k][v]['core_px']} / stem {R[k][v]['stem_px']}" for k in KEYS if k in R]
        lines.append(f"  {v} px: " + ",  ".join(s))
txt = Image.new("RGB", (low.size[0], low.size[1]), BG)
dr = ImageDraw.Draw(txt)
for i, line in enumerate(lines):
    dr.text((12, 12 + i * 17), line, fill=FG)
low.paste(txt.crop((0, 0, 1460, low.size[1])), (730, 0))
g = Image.new("RGB", (top.size[0], top.size[1] + mid.size[1] + low.size[1]), BG)
g.paste(top, (0, 0))
g.paste(mid, (0, top.size[1]))
g.paste(low, (0, top.size[1] + mid.size[1]))
g.save(f"{OUT}/br006_compare.png")

# 5. low view: the fruit stalks
tiles = []
for kind in ("clay", "warm", "mask"):
    for k in KEYS:
        tiles.append((f"{k.upper()} {kind} low (12 deg down), 600 px/m", img(f"detail_{kind}_low_{k}")))
for kind in ("warm", "clay"):
    for k in KEYS:
        tiles.append((f"{k.upper()} {kind} low, 112.5 px/m, 4x", up(img(f"{k}_{kind}_low"), 4)))
grid(tiles, 2, 600, 520).save(f"{OUT}/br006_low_stalks.png")

# 6. close views: the leaf shells
tiles = []
for part in ("crown", "shoulder", "lowberry"):
    for view in ("front", "side"):
        for kind in ("color", "clay"):
            for k in KEYS:
                tiles.append((f"{k.upper()} {kind} {part} {view}, 2400 px/m", img(f"close_{part}_{kind}_{view}_{k}")))
grid(tiles, 4, 480, 400).save(f"{OUT}/br006_close.png")
print("SHEETS", OUT)
for v in VIEWS:
    for k in KEYS:
        print(v, k, json.dumps(meas["detail"][f"{k}_{v}"]["berries"]), meas["play"][f"{k}_{v}"]["blue_native_warm"]["t10"])
