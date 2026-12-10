"""ENV-006 rock R004 review sheets (Fable). Deterministic; resize and crop only. The approved reference is read from
Codex's branch with `git cat-file` at run time and not stored here.

  python3 r004_sheet.py <r004_dir> <r003_dir> <out_dir>

Renders, same rig and cameras for both versions:
  <r004_dir>/renders/r004_{clay,color}_{ref,alt,front,back}.png from ../../ENV-003/scripts/render_tree.py, box
  -0.56,-0.47,0 .. 0.56,0.47,0.6, views ref (-100 az, 36 down), alt (40 az, 22 up), front (-90 az, 8 up),
  back (80 az, 30 down), 1000 px, 128 samples
  <r003_dir>/renders/r003_{clay,color}_{ref,alt,front}.png: R003's committed frames from the same script, box, views,
  size and samples (reused, not re-rendered); <r004_dir>/r003_same_rig/renders/r003_{clay,color}_back.png rendered
  in the R004 run because R003's packet had no back view
  <r004_dir>/renders/codex/r004_{clay,color}_{close,low}.png from ../../ENV-005/scripts/render_codex_cams.py (Codex's
  orthographic close camera, about 35.7 degrees down, and low alternate; size 6.5 m); R003's committed
  <r003_dir>/renders/r003_{clay,color}_{close,low}.png are from the same script (reused)
Writes:
  r004_r003_matched.png       rows ref, alt and back; columns R003 colour, R004 colour, R003 clay, R004 clay.
  r004_reference_compare.png  the reference boulder crop beside R004 colour and clay at the ref view, then alt, front
                              and back.
  r004_codex_cameras.png      R003 and R004 at Codex's close and low cameras, cropped round the rock, 3x nearest.
  r004_gameplay_scale.png     reference crop round the boulder at 1:1 beside R003 and R004 at about 174 px/m from the
                              close camera (1000 px over 6.5 m is 153.8 px/m), then all three at 2x nearest.
"""
import io, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

d, d3, out = sys.argv[1], sys.argv[2], sys.argv[3]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
BG, FG, LBL = (28, 28, 28), (230, 230, 230), 22


def load(path, crop=None):
    im = Image.open(path).convert("RGB")
    return im.crop(crop) if crop else im


def sheet(tiles, cols, T):
    rows = (len(tiles) + cols - 1) // cols
    g = Image.new("RGB", (cols * T, rows * (T + LBL)), BG)
    dr = ImageDraw.Draw(g)
    for i, (label, im) in enumerate(tiles):
        x, y = (i % cols) * T, (i // cols) * (T + LBL)
        w = round(im.size[0] * T / im.size[1])
        im = im.resize((w, T), Image.LANCZOS)
        if w > T:
            im = im.crop(((w - T) // 2, 0, (w - T) // 2 + T, T))
        g.paste(im, (x + (T - im.size[0]) // 2, y + LBL))
        dr.text((x + 6, y + 5), label, fill=FG)
    return g


REF_ROCK = (1185, 560, 1420, 745)            # the boulder beside the smith, right of the camp
R = d + "/renders/r004_"
RC = d + "/renders/codex/r004_"
Q = d3 + "/renders/r003_"                    # R003's committed frames (same rig); its close/low are Codex-camera frames
QB = d + "/r003_same_rig/renders/r003_"      # R003 back view, rendered in the R004 run
W = Image.open(R + "color_ref.png").size[0]
C = (int(W * 0.12), int(W * 0.12), int(W * 0.88), int(W * 0.88))
tiles = []
for v in ("ref", "alt", "back"):
    q = QB if v == "back" else Q
    tiles += [(f"R003 colour {v}", load(q + f"color_{v}.png", C)), (f"R004 colour {v}", load(R + f"color_{v}.png", C)),
              (f"R003 clay {v}", load(q + f"clay_{v}.png", C)), (f"R004 clay {v}", load(R + f"clay_{v}.png", C))]
sheet(tiles, 4, 400).save(f"{out}/r004_r003_matched.png")
tiles = [("approved reference, boulder", ref.crop(REF_ROCK)),
         ("R004 colour ref", load(R + "color_ref.png", C)), ("R004 clay ref", load(R + "clay_ref.png", C)),
         ("R004 colour alt", load(R + "color_alt.png", C)), ("R004 colour front", load(R + "color_front.png", C)),
         ("R004 colour back", load(R + "color_back.png", C))]
sheet(tiles, 3, 420).save(f"{out}/r004_reference_compare.png")

# Codex's cameras: project the rock's centre (Godot (0, 0.25, 0)) into each (orthographic size 6.5 m over 1000 px)
PXM = 1000 / 6.5
tgt = np.array([0.0, 2.4, 0.0])


def centre_px(pos):
    pos = np.array(pos, float)
    f = (tgt - pos) / np.linalg.norm(tgt - pos)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    X = np.array([0.0, 0.25, 0.0]) - tgt
    return 500 + X @ r * PXM, 500 - X @ u * PXM


CAM = {"close": centre_px((4.0, 11.5, 12.0)), "low": centre_px((4.0, 4.0, 8.0))}
tiles = []
for cam in ("close", "low"):
    cx, cy = CAM[cam]
    box = (round(cx) - 120, round(cy) - 110, round(cx) + 120, round(cy) + 90)
    for label, path in (("R003 colour", Q + f"color_{cam}.png"), ("R004 colour", RC + f"color_{cam}.png"),
                        ("R003 clay", Q + f"clay_{cam}.png"), ("R004 clay", RC + f"clay_{cam}.png")):
        tiles.append((f"{label}, Codex {cam} camera", load(path, box)))
tw, th = 240 * 3, 200 * 3
g = Image.new("RGB", (4 * tw, 2 * (th + LBL)), BG)
dr = ImageDraw.Draw(g)
for i, (label, im) in enumerate(tiles):
    x, y = (i % 4) * tw, (i // 4) * (th + LBL)
    g.paste(im.resize((tw, th), Image.NEAREST), (x, y + LBL))
    dr.text((x + 6, y + 5), label + ", 3x nearest", fill=FG)
g.save(f"{out}/r004_codex_cameras.png")

# gameplay scale from the close camera
cx, cy = CAM["close"]
GP = 243 / 1.40                               # reference gameplay scale, px per metre (as the pine packets)
k = GP / PXM
gcrop = ref.crop((1110, 500, 1490, 800))
w, h = gcrop.size
tiles = [("reference 1:1", gcrop)]
for label, path in (("R003", Q + "color_close.png"), ("R004", RC + "color_close.png")):
    im = load(path)
    im = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
    pc = Image.new("RGB", (w, h), (110, 110, 110))
    pc.paste(im, (round(w / 2 - cx * k), round(h / 2 - cy * k)))
    tiles.append((f"{label} {GP:.0f} px/m, close camera", pc))
g = Image.new("RGB", (3 * w * 2, h + 22 + 2 * h + 22), BG)
dr = ImageDraw.Draw(g)
for i, (label, t) in enumerate(tiles):
    g.paste(t, (i * w, 22))
    dr.text((i * w + 6, 5), label, fill=FG)
    g.paste(t.resize((2 * w, 2 * h), Image.NEAREST), (i * 2 * w, h + 44))
    dr.text((i * 2 * w + 6, h + 27), label + ", 2x nearest", fill=FG)
g.save(f"{out}/r004_gameplay_scale.png")
print("SHEETS scale", round(k, 4), "rock px close", round(cx, 1), round(cy, 1), "low", [round(c, 1) for c in CAM["low"]])
