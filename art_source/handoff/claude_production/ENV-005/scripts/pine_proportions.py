"""ENV-005 pine proportion measure (Fable): crown and trunk proportions of a pine in an image, in image space.

  python3 pine_proportions.py "<label>=<render.png>" ... "<label>=EYE:<tip_y>,<left_x>,<right_x>,<crown_bottom_y>,<trunk_top_y>,<trunk_base_y>,<trunk_width>"

A render must be on the neutral grey ground of render_codex_cams.py or render_pitch_sweep.py:
  foliage: hue 60 to 200 degrees, saturation over 0.20, value over 0.06; the crown is its bounding box (rows and
           columns with at least 3 such pixels)
  trunk:   hue 5 to 45 degrees, saturation over 0.25, one longest run per row within 0.2 of the crown's width of the
           crown's centre column; the base is the lowest row with a run of at least 6 px
  visible trunk: going up from the base, the rows with a run of at least 6 px, until more than 3 rows in a row have
                 none (above that the foliage covers the trunk); 0 when no trunk row is found
  trunk width:   the median run over the upper 60 % of the visible trunk's rows (above the flared foot)
EYE is for the approved reference, where the ground is green and the measure above cannot separate the crown from
it: the seven numbers are read by eye from an enlargement with pixel rulers and the script only forms the same
ratios from them. The reference itself is never copied into this branch.
All lengths are image pixels; the ratios are what compares across images.
"""
import sys
import numpy as np
from PIL import Image


def hsv(a):
    a = a.astype(np.float32) / 255
    mx, mn = a.max(-1), a.min(-1)
    d = mx - mn
    dd = np.where(d > 1e-6, d, 1)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    h = np.where(mx == r, ((g - b) / dd) % 6, np.where(mx == g, (b - r) / dd + 2, (r - g) / dd + 4)) * 60
    return np.where(d > 1e-6, h, 0), np.where(mx > 0, d / np.maximum(mx, 1e-6), 0), mx


def longest_run(row):
    best, s = 0, None
    for x, v in enumerate(np.append(row, False)):
        if v and s is None:
            s = x
        if not v and s is not None:
            best = max(best, x - s)
            s = None
    return best


def measure(path):
    h, s, v = hsv(np.array(Image.open(path).convert("RGB")))
    fol = (h >= 60) & (h <= 200) & (s > 0.20) & (v > 0.06)
    brown = (h >= 5) & (h <= 45) & (s > 0.25) & (v > 0.06)
    rows = np.where(fol.sum(1) >= 3)[0]
    cols = np.where(fol.sum(0) >= 3)[0]
    tip, bottom, left, right = rows.min(), rows.max(), cols.min(), cols.max()
    width = right - left + 1
    cx = (left + right) // 2
    band = brown[:, int(cx - 0.2 * width):int(cx + 0.2 * width)]
    runs = np.array([longest_run(r) for r in band])
    trunk_rows = np.where(runs >= 6)[0]
    trunk_rows = trunk_rows[trunk_rows > tip]
    if len(trunk_rows) == 0:                          # the crown hides the whole trunk
        return dict(tip=tip, left=left, right=right, bottom=bottom, trunk_top=bottom + 1, base=bottom, trunk_width=0.0)
    base = trunk_rows.max()
    top, miss = base, 0
    for y in range(base, tip, -1):
        if runs[y] >= 6:
            top, miss = y, 0
        else:
            miss += 1
            if miss > 3:
                break
    vis_rows = np.arange(top, base + 1)
    upper = vis_rows[:max(1, int(round(0.6 * len(vis_rows))))]
    tw = float(np.median(runs[upper]))
    return dict(tip=tip, left=left, right=right, bottom=bottom, trunk_top=top, base=base, trunk_width=tw)


def report(label, m):
    width = m["right"] - m["left"] + 1
    whole = m["base"] - m["tip"] + 1
    crown = m["bottom"] - m["tip"] + 1
    vis = m["base"] - m["trunk_top"] + 1
    tw = m["trunk_width"]
    print(f"{label}: crown width {width} px, crown height {crown} px, whole height {whole} px, visible trunk {vis} px, "
          f"trunk width {tw:.0f} px")
    print(f"  whole height / crown width {whole / width:.2f} | crown height / crown width {crown / width:.2f} | "
          f"visible trunk / crown width {vis / width:.2f} | trunk width / crown width {tw / width:.3f} | "
          f"visible trunk in trunk widths {vis / tw if tw else 0:.2f}")


for spec in sys.argv[1:]:
    label, src = spec.split("=", 1)
    if src.startswith("EYE:"):
        tip, left, right, bottom, ttop, base, tw = [float(x) for x in src[4:].split(",")]
        report(label + " (read by eye)", dict(tip=tip, left=left, right=right - 1, bottom=bottom - 1, trunk_top=ttop,
                                              base=base - 1, trunk_width=tw))
    else:
        report(label, measure(src))
