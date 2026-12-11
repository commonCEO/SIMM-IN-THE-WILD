"""ENV-003 oak proportion measure (Fable): trunk and crown proportions of an oak in an image, in image space.

  python3 oak_proportions.py "<label>=<image or REF>:<box or full>:<x0,x1[,render]>[:<crown_top_y>,<crown_right_x>]" ...

REF reads the approved reference from Codex's branch with git cat-file (never copied into this branch).
box: x0,y0,x1,y1 crop; x0,x1 (in crop coordinates): the columns the trunk may lie in, so that other brown things
(a tent, another tree) stay out. The trunk is found by hue (8 to 42 degrees, saturation over 0.30, value over 0.12),
one longest run per row. "x0,x1,render" is for renders on neutral ground only (in the reference the grass has
these hues): painted moss (hue 42 to 62) counts as trunk in the lower half of the trunk's rows, and a row with
anything coloured within 8 px of either end of the run is left out of the waist, because the crown covers part of
the bole there.
  flare row:    the row with the widest run in the lowest third of the trunk; taken as the ground line at the flare
  bole top:     going up from the flare row, the last row where the run is at least 0.6 of the waist wide and its
                centre stays within 0.45 of the waist of the trunk's axis (above it the limbs split or the crown
                covers the trunk)
  waist:        the narrowest run in the middle three fifths of the rows between the two
  visible bole: flare row minus bole top
Crown: on a render with neutral ground the crown is the green pixels (hue 45 to 150, saturation over 0.25) above the
flare row. In the reference the background is green too, so the crown's top row and right edge are read by eye from an
enlargement and given as the last field; its width is then twice the distance from the trunk's axis to that right
edge (the reference's left oak is cut off by the image's left border).
All lengths are image pixels; the ratios are what compares across images. Both views look down at about the same
angle (the close camera 35.7 degrees; the reference by eye), so a height in the image is a foreshortened height.
"""
import sys, subprocess, io
import numpy as np
from PIL import Image

REF_SPEC = "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"


def load(path):
    if path == "REF":
        return Image.open(io.BytesIO(subprocess.check_output(["git", "cat-file", "-p", REF_SPEC]))).convert("RGB")
    return Image.open(path).convert("RGB")


def hsv(a):
    a = a.astype(np.float32) / 255
    mx, mn = a.max(-1), a.min(-1)
    d = mx - mn
    dd = np.where(d > 1e-6, d, 1)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    h = np.where(mx == r, ((g - b) / dd) % 6, np.where(mx == g, (b - r) / dd + 2, (r - g) / dd + 4)) * 60
    return np.where(d > 1e-6, h, 0), np.where(mx > 0, d / np.maximum(mx, 1e-6), 0), mx


def longest_run(row):
    best, s, cur = (0, 0), None, 0
    for x, v in enumerate(np.append(row, False)):
        if v and s is None:
            s = x
        if not v and s is not None:
            if x - s > best[0]:
                best = (x - s, s)
            s = None
    return best


for spec in sys.argv[1:]:
    label, rest = spec.split("=", 1)
    f = rest.split(":")
    im = load(f[0])
    if f[1] != "full":
        im = im.crop(tuple(int(v) for v in f[1].split(",")))
    a = np.array(im)
    xf = f[2].split(",")
    x0, x1, moss = int(xf[0]), int(xf[1]), "render" in xf[2:]
    h, s, v = hsv(a)
    tr = (h > 8) & (h < 42) & (s > 0.30) & (v > 0.12)
    tr[:, :x0] = False
    tr[:, x1:] = False
    runs = [longest_run(r) for r in tr]
    W = np.array([r[0] for r in runs])
    C = np.array([r[1] + r[0] / 2 for r in runs])
    rows = np.nonzero(W >= 30)[0]
    if moss:
        # painted moss on the roots (hue 42 to 62) counts as trunk in the lower half of the trunk's rows
        tm = tr | ((h >= 42) & (h < 62) & (s > 0.20))
        tm[:, :x0] = False
        tm[:, x1:] = False
        half = (rows.max() + rows[rows > rows.max() - 400].min()) // 2
        for y in range(half, rows.max() + 1):
            n_, s_ = longest_run(tm[y])
            if n_ > W[y]:
                W[y], C[y] = n_, s_ + n_ / 2
    # the trunk is the lowest block of rows with a run; gaps of up to 6 rows are bridged
    lo = rows.max()
    block = [lo]
    for y in rows[::-1][1:]:
        if block[-1] - y > 6:
            break
        block.append(y)
    block = np.array(block[::-1])
    third = block[int(len(block) * 0.67):]
    flare_row = int(third[np.argmax(W[third])])
    flare = int(W[flare_row])
    mid = block[(block < flare_row)]
    axis = float(np.median(C[mid[len(mid) // 3: 2 * len(mid) // 3 + 1]]))
    waist0 = float(np.min(W[mid[len(mid) // 4: 3 * len(mid) // 4 + 1]]))
    top = flare_row
    for y in range(flare_row, -1, -1):
        if W[y] < 0.6 * waist0 or abs(C[y] - axis) > 0.45 * waist0:
            break
        top = y
    span = np.arange(top, flare_row + 1)
    span = span[len(span) // 5: 4 * len(span) // 5 + 1]      # the middle of the bole: not the flare, not the fork
    if moss:
        # on neutral ground a row with anything coloured within 8 px of either end of the run is a row the crown
        # (or its tinted shadow) partly covers; the ground itself is grey
        col_ = (s > 0.25)
        clear = [y for y in span if not (col_[y, max(0, runs[y][1] - 8): runs[y][1]].any()
                                         or col_[y, runs[y][1] + runs[y][0]: runs[y][1] + runs[y][0] + 8].any())]
        span = np.array(clear) if clear else span
    waist_row = int(span[np.argmin(W[span])])
    waist = int(W[waist_row])
    bole = flare_row - top
    if len(f) > 3:
        ctop, cright = (int(v) for v in f[3].split(","))
        cw = 2.0 * (cright - axis)
        how = "by eye, width as twice the right half"
    else:
        hh, ss, _ = hsv(a)
        fol = (hh > 45) & (hh < 150) & (ss > 0.25)
        fol[flare_row:, :] = False
        ys, xs = np.nonzero(fol)
        ctop, cw = int(ys.min()), float(xs.max() - xs.min() + 1)
        how = "green pixels above the flare row"
    crown_h = top - ctop
    total = flare_row - ctop
    print(f"{label}: waist {waist} px (row {waist_row}), flare {flare} px (row {flare_row}), bole top row {top}, "
          f"visible bole {bole} px, crown width {cw:.0f} px, crown top row {ctop} ({how})")
    print(f"  in crown widths: waist {waist / cw:.3f}, flare {flare / cw:.3f}, visible bole {bole / cw:.3f}, "
          f"crown height {crown_h / cw:.3f}, whole height {total / cw:.3f}")
    print(f"  in waists: flare {flare / waist:.2f}, visible bole {bole / waist:.2f}, crown width {cw / waist:.2f}, "
          f"crown height {crown_h / waist:.2f}, whole height {total / waist:.2f}")
    prof = [(d, int(W[flare_row - d])) for d in range(0, bole + 1, max(1, bole // 8))]
    print("  width going up from the flare row, in waists: " + ", ".join(f"{d / waist:.2f}:{w / waist:.2f}" for d, w in prof))
