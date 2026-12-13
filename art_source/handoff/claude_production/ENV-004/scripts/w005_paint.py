"""ENV-004 W005 paint composition (Fable). numpy only; imported by build_workbench_w005.py, which passes it the
dilated bake passes of the W004 pipeline. Deterministic: no random numbers.

paint(passes, dims) returns (albedo in sRGB 0..1, ids, info):
  passes  alb_lin  baked base colour (linear RGB), W005 wood texture
          ao       baked AO (world AO distance 0.12 m), softened
          nobj     baked object-space normal (-1..1)
          point    Cycles pointiness, softened (convex > 0.5 > concave)
          zpos     height above the ground (m)
          mid      material id (0 wood, 0.5 metal, 1 cloth)
          pp       position x + 2, y + 2 (m) and 0.1 x part index (1 Top .. 7 Cloth), margin dilated by nearest
          COV      texels the bake covered; COVD: COV grown by the 8-texel margin (the same texels as the margin
                   grow_mean() paints here)
  dims    TOP_Z, TOP_T, LEG, LEG_X, LEG_Y (m) and SEAMS, the y of the three plank joints
  ids     per texel: R part index x 32, G style (0 wood, 1 metal, 2 cloth) x 100 + 20, B 1 where the bake covered
          it (0 everywhere outside COVD), for check_w005_bake.py

Every shading term is local: the AO (0.12 m reach), pointiness, and whether a face points up or down. There is no
light direction in the paint and no outline.
"""
import numpy as np

# wood groups: gain on the baked albedo (linear RGB) and the share of its grain kept (the rest is the group median)
WOOD = {"top": ((1.00, 1.08, 1.10), 1.00), "leg": ((0.80, 0.74, 0.68), 0.90), "tray": ((0.82, 0.75, 0.68), 0.80),
        "rail": ((0.30, 0.23, 0.17), 0.70), "cleat": ((0.30, 0.23, 0.17), 0.70), "handle": ((0.55, 0.40, 0.30), 0.35)}
PLANK = (1.00, 0.91, 1.05, 0.95)          # tone of the four top planks, front to back
STY = {  # cavity tint (linear), cavity floor, AO exponent, edge strength, top lift, underside drop
    0.0: ((0.80, 0.50, 0.32), 0.16, 1.6, 0.65, 0.25, 0.30),
    0.5: ((0.70, 0.76, 0.88), 0.30, 1.4, 0.80, 0.00, 0.00),
    1.0: ((0.88, 0.62, 0.44), 0.42, 1.4, 0.15, 0.06, 0.12)}
AO_OPEN = 1.0                            # AO value taken as fully open (cav = ao / AO_OPEN, clipped)
JOINT = ((0.45, 0.30, 0.20), 0.016, 0.010)   # joint colour factor, outer and inner half-width (m)
METAL_GAIN = 0.50
METAL_VALUE = (0.42, 0.80, 0.20)         # side value, extra for tops (x up^1.2), drop for undersides
METAL_HL = (0.80, 0.82, 0.84)            # worn highlight (linear)
CLOTH_GAIN = (1.00, 0.95, 0.84)
CLOTH_WARM = ((0.80, 0.56, 0.38), 0.45, 0.35)   # warm shadow colour, strength at the bend, in concave folds
EDGE_LIGHT = {0.0: 1.55, 1.0: 1.10}      # rolled-edge colour: the group's base times this


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def grow_mean(a, cov, steps):
    """The builder's dilate() on a colour image: each ring of uncovered texels takes the mean of its covered
    4-neighbours. Covered texels are not changed."""
    a = a * cov[..., None]
    cov = cov.copy()
    for _ in range(steps):
        acc = np.zeros_like(a)
        w = np.zeros(cov.shape, dtype=np.float64)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            acc += np.roll(a * cov[..., None], (dy, dx), (0, 1))
            w += np.roll(cov, (dy, dx), (0, 1))
        new = (~cov) & (w > 0)
        a[new] = acc[new] / w[new][:, None]
        cov = cov | new
    return a, cov


def pushpull(a, valid):
    """Fill texels outside valid from a pyramid of valid-only means (pull), coarsest first (push)."""
    levels = [(a * valid[..., None], valid.astype(np.float64))]
    while levels[-1][1].shape[0] > 1:
        c, w = levels[-1]
        h = c.shape[0] // 2
        levels.append((c.reshape(h, 2, h, 2, 3).sum(axis=(1, 3)), w.reshape(h, 2, h, 2).sum(axis=(1, 3))))
    fill = levels[-1][0] / np.maximum(levels[-1][1], 1e-12)[..., None]
    for c, w in reversed(levels[:-1]):
        upf = np.repeat(np.repeat(fill, 2, 0), 2, 1)
        fill = np.where((w > 0)[..., None], c / np.maximum(w, 1e-12)[..., None], upf)
    return fill


def to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def paint(P, dims):
    alb, ao, nobj, point, zpos, mid, pp, COV, COVD = (P[k] for k in ("alb_lin", "ao", "nobj", "point", "zpos", "mid",
                                                                    "pp", "COV", "COVD"))
    TOP_Z, TOP_T, LEG, LEG_X, LEG_Y, SEAMS = (dims[k] for k in ("TOP_Z", "TOP_T", "LEG", "LEG_X", "LEG_Y", "SEAMS"))
    SEAMS = np.array(sorted(SEAMS))
    edge = smooth((point - 0.515) / 0.05)
    up = np.clip(nobj[..., 2], 0, 1)
    down = np.clip(-nobj[..., 2], 0, 1)
    zf = np.clip(zpos / TOP_Z, 0, 1)
    cav = np.clip(ao / AO_OPEN, 0, 1)
    KEYS = np.array([0.0, 0.5, 1.0])
    near = KEYS[np.abs(mid[..., None] - KEYS).argmin(axis=-1)]   # W004: nearest style
    wood, metal, cloth = near == 0.0, near == 0.5, near == 1.0
    px, py, pidx = pp[..., 0] - 2.0, pp[..., 1] - 2.0, np.rint(pp[..., 2] * 10).astype(int)

    on_leg = (np.abs(np.abs(px) - LEG_X) < LEG / 2 + 0.015) & (np.abs(np.abs(py) - LEG_Y) < LEG / 2 + 0.015)
    under = TOP_Z - TOP_T - 0.004
    G = {"top": wood & (pidx == 1) & (zpos > under), "cleat": wood & (pidx == 1) & (zpos <= under),
         "leg": wood & (pidx == 2) & on_leg, "rail": wood & (pidx == 2) & ~on_leg,
         "tray": wood & (pidx == 3), "handle": wood & (pidx == 4)}
    base = alb * np.array(WOOD["leg"][0])                  # wood texels in no group (margin only): the legs' gain
    for g, sel in G.items():
        gain, keep = WOOD[g]
        med = np.median(alb[sel & COV], axis=0) if (sel & COV).any() else np.zeros(3)
        base[sel] = (np.array(gain) * (med + keep * (alb - med)))[sel]
    top = G["top"]
    plank = np.clip(np.searchsorted(SEAMS, py), 0, 3)
    base[top] = (base * np.array(PLANK)[plank][..., None])[top]
    dj = np.min(np.abs(py[..., None] - SEAMS[None, None, :]), axis=-1)
    jc, jout, jin = JOINT
    joint = smooth((jout - dj) / (jout - jin)) * top * (zpos > TOP_Z - 0.040)
    base[metal] = (alb * METAL_GAIN)[metal]
    base[cloth] = (alb * np.array(CLOTH_GAIN))[cloth]

    out = np.zeros_like(alb)
    for k, (ct, floor, aoe, es, lift, drop) in STY.items():
        sel = near == k
        ct = np.array(ct)
        s = floor + (1 - floor) * cav ** aoe
        col = base * (ct + (1 - ct) * s[..., None]) * s[..., None]
        if k == 0.5:
            sv, tv, dv = METAL_VALUE
            col = col * (sv + tv * up ** 1.2 - dv * down)[..., None]
            ew = edge ** 1.5 * cav ** 2
            hl = np.array(METAL_HL)
        else:
            col = col * (1 + lift * up - drop * down)[..., None]
            ew = edge * cav ** 2 * (1 - joint)
            hl = np.clip(base * EDGE_LIGHT[k] + 0.02, 0, 1)
        col = col * (0.80 + 0.20 * zf[..., None])
        col = col * (1 - es * ew[..., None]) + hl * es * ew[..., None]
        out[sel] = col[sel]
    out = out * (1 - joint[..., None] * (1 - np.array(jc)))
    bend_z = TOP_Z - 0.024                                   # the drape's edge radius R_e is 0.024
    linen = cloth & (px < 0.0)
    bend = np.clip(1 - np.abs(zpos - (bend_z - 0.020)) / 0.045, 0, 1) * linen * (zpos < TOP_Z - 0.004)
    crease = np.clip((0.505 - point) / 0.02, 0, 1) * cloth
    wc, wb, wf = CLOTH_WARM
    out = out * (1 - (wb * bend + wf * crease)[..., None] * (1 - np.array(wc)))
    srgb = to_srgb(out)
    # the margin: 8 rings grown from the finished paint of covered texels (so a mip texel at an island rim averages
    # that island's own colours), then a push-pull fill beyond. Covered texels keep their paint.
    srgb, grown = grow_mean(srgb, COV.astype(bool), 8)
    srgb = np.where(grown[..., None], srgb, pushpull(srgb, grown))

    ids = np.zeros(srgb.shape, np.float32)
    ids[..., 0] = np.clip(pidx, 0, 7) * 32 / 255.0
    ids[..., 1] = (np.rint(near * 2) * 100 + 20) / 255.0
    ids[..., 2] = COV
    ids[~COVD] = 0
    q = lambda sel: [int(round(c * 255)) for c in np.median(srgb[sel & COV], axis=0)] if (sel & COV).any() else None
    info = {"texels": {g: int((sel & COV).sum()) for g, sel in G.items()},
            "median_srgb": dict({g: q(sel) for g, sel in G.items()}, metal=q(metal), cloth=q(cloth), joint=q(joint > 0.5)),
            "ao_open_faces_median": round(float(np.median(ao[COV & (up > 0.9)])), 4)}
    return srgb, ids, info
