"""ENV-005 TIP-G001 review sheets (Fable). Deterministic; resize and crop only, from render_tip_gate.py renders of
the baseline (base_*) and candidate (cand_*) made in the same run with the same rig, cameras and clay.

  python3 tip_gate_sheet.py <renders_dir> <out_dir>

Writes:
  tip_gate_g001_matched.png   rows: close (about 35.7 degrees down) and low (about 10 degrees down); columns: baseline
                              and candidate framed on the branch (same orthographic size), then baseline and candidate
                              tip detail (orthographic 0.60 m, same centre).
  tip_gate_g001_gameplay.png  the exact agreed cameras (orthographic 6.5 m, 1000 px, about 154 px/m): the branch
                              cropped at 1:1 for baseline and candidate at both cameras, then the same crops at 3x
                              nearest so the pixels can be seen.
"""
import json, sys
from PIL import Image, ImageDraw

d, out = sys.argv[1], sys.argv[2]
BG, FG, LBL = (28, 28, 28), (230, 230, 230), 22


def tile_row(tiles, T):
    g = Image.new("RGB", (len(tiles) * T, T + LBL), BG)
    dr = ImageDraw.Draw(g)
    for i, (label, im) in enumerate(tiles):
        im = im.resize((T, round(im.size[1] * T / im.size[0])), Image.LANCZOS) if im.size[0] != T else im
        g.paste(im, (i * T, LBL))
        dr.text((i * T + 6, 4), label, fill=FG)
    return g


def stack(rows):
    w = max(r.size[0] for r in rows)
    g = Image.new("RGB", (w, sum(r.size[1] for r in rows)), BG)
    y = 0
    for r in rows:
        g.paste(r, (0, y))
        y += r.size[1]
    return g


def load(name):
    return Image.open(f"{d}/{name}.png").convert("RGB")


T = 600
rows = []
for cam, deg in (("close", "35.7"), ("low", "10")):
    rows.append(tile_row([(f"P004 baseline, {cam} {deg} deg", load(f"base_{cam}")),
                          (f"candidate, {cam} {deg} deg", load(f"cand_{cam}")),
                          (f"P004 baseline, tip detail {cam}", load(f"base_detail_{cam}")),
                          (f"candidate, tip detail {cam}", load(f"cand_detail_{cam}"))], T))
stack(rows).save(f"{out}/tip_gate_g001_matched.png")

vb = json.load(open(f"{d}/base_views.json"))
vc = json.load(open(f"{d}/cand_views.json"))
crops = []
for cam in ("close", "low"):
    x0, y0, x1, y1 = vb["branch_box_px"][f"{cam}_game"]
    assert vc["branch_box_px"][f"{cam}_game"] == [x0, y0, x1, y1]
    box = (x0 - 12, y0 - 12, x1 + 12, y1 + 12)
    for who, pre in (("P004 baseline", "base"), ("candidate", "cand")):
        crops.append((f"{who}, {cam} game 1:1", load(f"{pre}_{cam}_game").crop(box)))
cw = max(c[1].size[0] for c in crops)
ch = max(c[1].size[1] for c in crops)
S = 3
g = Image.new("RGB", (len(crops) * cw * S, LBL + ch + LBL + ch * S), BG)
dr = ImageDraw.Draw(g)
for i, (label, im) in enumerate(crops):
    x = i * cw * S
    g.paste(im, (x, LBL))
    dr.text((x + 4, 4), label, fill=FG)
    g.paste(im.resize((im.size[0] * S, im.size[1] * S), Image.NEAREST), (x, LBL + ch + LBL))
    dr.text((x + 4, LBL + ch + 4), f"same at {S}x nearest", fill=FG)
g.save(f"{out}/tip_gate_g001_gameplay.png")
print("SHEETS", f"{out}/tip_gate_g001_matched.png", f"{out}/tip_gate_g001_gameplay.png")
