"""ENV-004 W004/W005 colour and separation comparison (Fable). Run from the repo root after render_workbench_w005.py:

  python3 w005_colour_compare.py <workbench_w005 dir> <frames dir>

Writes <workbench_w005 dir>/colour_compare_w005.json. The approved painting is read from Codex's branch with
`git cat-file` at run time and only measured; nothing of it is stored.

Painting. Codex's window x 985 to 1230, y 390 to 605 of the 2048 by 1270 image holds the bench, about 245 px wide
(about 1.75 times its 140 px in the playable view). Hand-placed boxes in that window (PAINT_BOXES, pixels from the
window's top left) sample the lit top, the top's front face, the legs, the dark space under the top, the lower
rail, the vise's side, the lit and shaded cloth, the hammer handle and the sand in front. Medians, sRGB.

Frames. pair_{neutral,warm}_{front,painted}: W004 (left) and W005 (right) under one light at 112.5 px per metre.
mask_{front,painted} labels each pixel with its part and material (render_workbench_w005.py's MASK). Per bench:
  - median sRGB and luma of each part and material, and of the ground in a band in front of the bench;
  - separations, as luma differences in the colour frame (0 to 255):
      top_vs_ground      median top luma minus the lit ground's luma: the median of the brighter half of the ground
                         pixels within 40 px of the bench's pixels (the stand-in sand; its shadow excluded)
      handle_vs_top      hammer handle (Tools wood left of the bench's pivot) against the top within 4 px of it
      tray_vs_top        tray against the top within 4 px of it
      wrench_vs_frame    hanging wrench (Tools metal below the worktop) against the frame within 4 px of it
      metal_side_vs_top  vise against the top within 4 px of it
      joints             plank middles minus plank joints: luma sampled on the top's pixels along the three
                         joints and along the plank middles, both projected from the build's joint positions;
                         only where the mask shows the top at both.
  - frame_under_top: the frame's median luma, and the share of frame pixels under luma 90.
  - top_vs_ground_deltaE: CIE76 colour difference (CIELAB, D65) between the top's and the lit ground's medians,
    because the top can blend into the sand by hue as well as by value.
Positive separations mean the first item is lighter. The painting's values are listed beside them for the same
items where a box samples them. These are Blender renders under stand-in lights (render_workbench_w005.py), not
Godot frames.
"""
import io, json, os, subprocess, sys
import numpy as np
from PIL import Image

PKT, FR = sys.argv[1], sys.argv[2]
REF = "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"
WIN = (985, 390, 1230, 605)
PAINT_BOXES = {"top_lit": (22, 74, 52, 86), "top_front_face": (85, 120, 125, 134), "leg_front": (128, 160, 150, 192),
               "leg_left_end": (18, 112, 40, 150), "under_top_dark": (158, 140, 178, 158), "lower_rail": (100, 150, 118, 160),
               "sand": (8, 188, 40, 212), "vise_side": (184, 110, 198, 132), "cloth_lit": (58, 104, 74, 130),
               "cloth_shadow": (50, 128, 62, 150), "hammer_handle": (66, 66, 86, 80), "tray_front": (165, 50, 195, 70)}
MASK = {"top": "ff0000", "frame": "00ff00", "tray": "0000ff", "tools_wood": "ffff00", "tools_metal": "ff00ff",
        "vise": "00ffff", "cup": "ff8000", "cloth": "8000ff"}


def luma(a):
    a = np.asarray(a, np.float64)
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def hexs(c):
    return "#%02X%02X%02X" % tuple(int(round(v)) for v in c)


def med(px):
    if len(px) == 0:
        return None
    m = np.median(px, axis=0)
    return {"srgb": hexs(m), "luma": round(float(luma(m)), 1), "pixels": int(len(px))}


def to_lab(c):
    c = np.asarray(c, np.float64) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = M @ c / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def near(mask, k):
    g = mask.copy()
    for _ in range(k):
        g = g | np.roll(g, 1, 0) | np.roll(g, -1, 0) | np.roll(g, 1, 1) | np.roll(g, -1, 1)
    return g


raw = subprocess.run(["git", "cat-file", "-p", REF], check=True, capture_output=True).stdout
ref = np.asarray(Image.open(io.BytesIO(raw)).convert("RGB")).astype(np.float64)
win = ref[WIN[1]:WIN[3], WIN[0]:WIN[2]]
painting = {k: med(win[y0:y1, x0:x1].reshape(-1, 3)) for k, (x0, y0, x1, y1) in PAINT_BOXES.items()}
pl = {k: v["luma"] for k, v in painting.items()}
painting_sep = {"top_vs_ground": round(pl["top_lit"] - pl["sand"], 1),
                "top_vs_ground_deltaE": None,     # filled below, after to_lab
                "under_top_vs_top_front": round(pl["under_top_dark"] - pl["top_front_face"], 1),
                "lower_rail_vs_leg": round(pl["lower_rail"] - pl["leg_front"], 1),
                "vise_side_vs_top_front": round(pl["vise_side"] - pl["top_front_face"], 1),
                "cloth_shadow_vs_lit": round(pl["cloth_shadow"] - pl["cloth_lit"], 1)}

box = lambda k: win[PAINT_BOXES[k][1]:PAINT_BOXES[k][3], PAINT_BOXES[k][0]:PAINT_BOXES[k][2]].reshape(-1, 3)
painting_sep["top_vs_ground_deltaE"] = round(float(np.linalg.norm(to_lab(np.median(box("top_lit"), axis=0))
                                                                  - to_lab(np.median(box("sand"), axis=0)))), 1)
lay = json.load(open(os.path.join(FR, "w005_frame_layout.json")))
info = json.load(open(os.path.join(PKT, "workbench_w005_build_info.json")))
SEAMS = info["plank_joints_y"]
TOP_Z = 0.740


def projector(fr, bench):
    """the frame's orthographic projection, fitted to the bench's named points (affine: exact for orthographic)"""
    pts = lay["points_blender_m"]
    pp = lay["frames"][fr]["benches"][bench]["points_px"]
    off = lay["frames"][fr]["benches"][bench]["pivot_px"]
    P = np.array([pts[k] + [1.0] for k in pts])
    Q = np.array([pp[k] for k in pts])
    M, *_ = np.linalg.lstsq(P, Q, rcond=None)
    return M


out = {"painting_window": WIN, "painting_boxes": PAINT_BOXES, "painting": painting, "painting_separations": painting_sep,
       "frames": {}}
for view in ("front", "painted"):
    m = np.asarray(Image.open(os.path.join(FR, "mask_%s.png" % view)).convert("RGB")).astype(np.int16)
    labels = {k: (np.abs(m - np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)])).max(axis=2) < 40) for k, v in MASK.items()}
    anyb = np.zeros(m.shape[:2], bool)
    for v in labels.values():
        anyb |= v
    H, W = m.shape[:2]
    cols = np.arange(W)[None, :] * np.ones((H, 1))
    rows = np.arange(H)[:, None] * np.ones((1, W))
    for light in ("neutral", "warm"):
        fr = "pair_%s_%s" % (light, view)
        img = np.asarray(Image.open(os.path.join(FR, fr + ".png")).convert("RGB")).astype(np.float64)
        L = luma(img)
        res = {}
        benches = lay["frames"][fr]["benches"]
        mid_x = (benches["w004"]["pivot_px"][0] + benches["w005"]["pivot_px"][0]) / 2
        for b in ("w004", "w005"):
            side = cols < mid_x if b == "w004" else cols >= mid_x
            lab = {k: v & side for k, v in labels.items()}
            body = anyb & side
            piv = benches[b]["pivot_px"]
            r = {k: med(img[v]) for k, v in lab.items()}
            gnear = near(body, 40) & ~anyb & side
            gband = gnear & (L >= np.median(L[gnear]))
            r["ground"] = med(img[gband])
            handle = lab["tools_wood"] & (cols < piv[0])
            sep = {}
            sep["top_vs_ground"] = round(float(np.median(L[lab["top"]]) - np.median(L[gband])), 1)
            sep["top_vs_ground_deltaE"] = round(float(np.linalg.norm(to_lab(np.median(img[lab["top"]], axis=0))
                                                                   - to_lab(np.median(img[gband], axis=0)))), 1)
            ring = near(handle, 4) & lab["top"]
            sep["handle_vs_top"] = round(float(np.median(L[handle]) - np.median(L[ring])), 1) if handle.any() and ring.any() else None
            ring = near(lab["tray"], 4) & lab["top"]
            sep["tray_vs_top"] = round(float(np.median(L[lab["tray"]]) - np.median(L[ring])), 1) if ring.any() else None
            M = projector(fr, b)
            top_y = (np.array([0.0, 0.0, TOP_Z, 1.0]) @ M)[1]
            wrench = lab["tools_metal"] & (rows > top_y + 12) & (np.abs(cols - piv[0]) < 50)
            ring = near(wrench, 4) & lab["frame"]
            sep["wrench_vs_frame"] = round(float(np.median(L[wrench]) - np.median(L[ring])), 1) if wrench.any() and ring.any() else None
            ring = near(lab["vise"], 4) & lab["top"]
            sep["vise_vs_top"] = round(float(np.median(L[lab["vise"]]) - np.median(L[ring])), 1) if ring.any() else None
            # joints: sample along the three plank joints and the four plank middles, on top pixels only
            ys = [-0.45] + SEAMS + [0.45]
            mids = [(ys[i] + ys[i + 1]) / 2 for i in range(4)]
            xs = np.linspace(-0.58, 0.58, 240)

            def line(yv):
                v = []
                for x in xs:
                    p = np.array([x, yv, TOP_Z + 0.002, 1.0]) @ M
                    cx, cy = int(round(p[0] - 0.5)), int(round(p[1] - 0.5))
                    if 0 <= cy < H and 0 <= cx < W and lab["top"][cy, cx]:
                        v.append(L[cy, cx])
                return v
            js, ms = sum((line(s) for s in SEAMS), []), sum((line(s) for s in mids), [])
            sep["joints_middle_minus_joint"] = round(float(np.median(ms) - np.median(js)), 1) if js and ms else None
            sep["joint_samples"] = len(js)
            fpx = L[lab["frame"]]
            r["frame_dark_share_under_90"] = round(float((fpx < 90).mean()), 3) if fpx.size else None
            r["separations"] = sep
            res[b] = r
        out["frames"][fr] = res
json.dump(out, open(os.path.join(PKT, "colour_compare_w005.json"), "w"), indent=1)
print(json.dumps({"painting_separations": painting_sep,
                  "frames": {f: {b: v["separations"] for b, v in r.items()} for f, r in out["frames"].items()}}, indent=1))
for f, r in out["frames"].items():
    for b, v in r.items():
        print(f, b, {k: (v[k]["srgb"] if isinstance(v.get(k), dict) else v.get(k)) for k in ("top", "frame", "tray", "tools_wood", "tools_metal", "vise", "cloth", "ground", "frame_dark_share_under_90")})
