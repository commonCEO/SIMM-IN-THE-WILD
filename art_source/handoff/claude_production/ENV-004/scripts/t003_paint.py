"""ENV-004 tent T003 paint stage (Fable). Plain numpy; called by build_tent_t003.py after its bakes.

paint(P, dims) -> (srgb, info). P holds the baked passes on the 2048 Paint atlas (Blender row order):
  alb_lin  colour bake (linear)            ao, ao_big  small (0.10 m) and large (0.90 m) AO
  nobj     object-space normal (-1..1)     point, zpos  pointiness (softened) and height
  mid      material ID (0 canvas, 0.5 wood, 1 leaf)   pos  object-space position (metres)
  COV      texels some face covers
dims: the tent's frame numbers from the builder (YC, DEP, TP, HP, CZ, RIDGE_Z, GS_X, GS_Y).

Steps:
 1. T002's painted shading, constants unchanged (STY): cavity, interior AO, edges, up-facing lift, height gradient.
    The canvas keeps T002's soft grain because the colour bake uses T002's canvas texture.
 2. Doorway interior (new). An interior mask from position and normal, the same rule as interior() below: the inner
    face of the side canvas, the inner face of the back wall and of the closed door flap, the ground sheet and the
    underside of the ridge pole inside the tent. Interior texels are multiplied by a warm tint INNER_TINT and a value
    that falls from INNER_FRONT at the doorway to INNER_BACK from DEPTH_RAMP of the depth on, times the large AO
    again (INNER_AO). This is occlusion: no light direction, and the floor and back wall keep their grain and folds.
 3. Contact along the hems (new): canvas within HEM_H of the ground is darkened by up to HEM_K towards the ground, and
    the front strip of the ground sheet behind the closed flap by up to FLAP_K.
 4. Leaves (new): olive to fresh green per leaf (position noise on a LEAF_CELL grid), and light on the outer leaves
    from the large AO and up-facing (OUTER_*), darker inner leaves. Petals and flower centres keep their colour.
 5. The 8-texel margin is grown from the finished paint (as W005), then push-pull beyond it.
"""
import numpy as np

STY = {  # T002's constants: cavity tint, cavity floor, edge strength, edge colour, top lift, underside drop,
         # interior floor, neutral share of the cavity shade, height-gradient strength
    0.0: (np.array([0.94, 0.82, 0.62]), 0.74, 0.22, np.array([1.00, 0.97, 0.90]), 0.06, 0.12, 0.34, 0.15, 0.06),
    0.5: (np.array([0.78, 0.58, 0.44]), 0.50, 0.40, np.array([1.00, 0.82, 0.56]), 0.10, 0.16, 0.45, 0.35, 0.12),
    1.0: (np.array([0.58, 0.72, 0.46]), 0.55, 0.28, np.array([0.95, 1.00, 0.70]), 0.16, 0.20, 0.60, 0.35, 0.12)}
INNER_TINT = np.array([1.00, 0.70, 0.42])
INNER_FRONT, INNER_BACK, DEPTH_RAMP, INNER_AO = 0.50, 0.24, 0.45, 0.5
HEM_H, HEM_K, FLAP_K = 0.10, 0.30, 0.35
LEAF_CELL = 0.045
LEAF_OLIVE, LEAF_FRESH = np.array([1.30, 1.00, 0.45]), np.array([1.00, 1.00, 0.72])
LEAF_VALUE = (0.80, 1.10)
OUTER_LIGHT, OUTER_TINT, INNER_LEAF = 0.30, np.array([1.00, 0.96, 0.70]), 0.78


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def x_at(z, dims):
    TPx, TPz = dims["TP"]
    HPx, HPz = dims["HP"]
    q = np.clip((TPz - z) / (TPz - HPz), 0, 1)
    return TPx + (HPx - TPx) * q


def interior(pos, nrm, mid, dims):
    """Soft interior mask (0..1) from object-space position and normal. Works on texel arrays and face arrays."""
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    nx, ny, nz = nrm[..., 0], nrm[..., 1], nrm[..., 2]
    YC, CZ = dims["YC"], dims["CZ"]
    canvas, wood = np.abs(mid) < 0.2, np.abs(mid - 0.5) < 0.2
    xa = x_at(z, dims)
    in_depth = np.abs(y) <= YC + 0.01
    # side canvas: outward slope normal (sign(x) sin phi, cos phi); on the arc over the ridge, radial from (0, CZ)
    sx = np.where(x >= 0, 1.0, -1.0)
    ox, oz = sx * dims["NT"][0], np.full_like(x, dims["NT"][1])
    arc = z > dims["TP"][1]
    rx, rz = x, z - CZ
    rl = np.maximum(np.hypot(rx, rz), 1e-6)
    ox, oz = np.where(arc, rx / rl, ox), np.where(arc, rz / rl, oz)
    side = canvas & in_depth & (np.abs(x) <= xa + 0.06) & (np.abs(x) >= xa - 0.12) & (z > 0.004) & (nx * ox + nz * oz < -0.2)
    back = canvas & (y > YC - 0.06) & (y < YC + 0.01) & (ny < -0.5) & (np.abs(x) <= xa + 0.01)
    flap = canvas & (y < -YC + 0.01) & (y > -YC - 0.09) & (ny > 0.5) & (x < 0.16)
    ground = canvas & (z < 0.02) & (np.abs(x) <= dims["GS_X"] + 0.01) & (np.abs(y) <= dims["GS_Y"] + 0.01) & (nz > 0.5)
    ridge = wood & in_depth & (np.abs(x) < 0.12) & (z > CZ - 0.12) & (nz < 0.2)
    m = (side | back | flap | ground | ridge).astype(np.float64)
    return m, {"side": side, "back": back, "flap": flap, "ground": ground, "ridge": ridge}


def hash3(ix, iy, iz):
    h = (ix * 73856093) ^ (iy * 19349663) ^ (iz * 83492791)
    h = (h ^ (h >> 13)) * 1274126177
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def vnoise3(p, cell, seed):
    """Value noise on a 3D grid of size cell (trilinear), deterministic."""
    q = p / cell + seed * 17.0
    i0 = np.floor(q).astype(np.int64)
    f = q - i0
    f = f * f * (3 - 2 * f)
    out = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                out = out + w * hash3(i0[..., 0] + dx, i0[..., 1] + dy, i0[..., 2] + dz)
    return out


def grow_mean(a, cov, steps):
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


def luma(c):
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def paint(P, dims):
    alb, ao, ao_big, nobj, point, zpos, mid, pos, COV = (P[k] for k in ("alb_lin", "ao", "ao_big", "nobj", "point",
                                                                         "zpos", "mid", "pos", "COV"))
    alb = alb.astype(np.float64)
    edge = smooth((point - 0.512) / 0.05)
    up = np.clip(nobj[..., 2], 0, 1)
    down = np.clip(-nobj[..., 2], 0, 1)
    zf = np.clip(zpos / 1.8, 0, 1)
    out = np.zeros_like(alb)
    for k_, (ct, floor, es, ec, lift, drop_, inner, neu, zg) in STY.items():
        sel = np.abs(mid - k_) < 0.2
        cav = np.clip(ao, 0, 1) ** 1.4
        shade = floor + (1 - floor) * cav
        big = inner + (1 - inner) * np.clip(ao_big, 0, 1) ** 1.3
        col = alb * (ct + (1 - ct) * shade[..., None]) * shade[..., None] ** neu
        col = col * (ct + (1 - ct) * big[..., None]) * big[..., None] ** 0.6
        col = col * (1 + lift * up[..., None] - drop_ * down[..., None])
        col = col * (1 - zg + zg * zf[..., None])
        hl = np.clip(alb * 1.5 + 0.06, 0, 1) * ec
        col = col * (1 - es * edge[..., None]) + hl * es * edge[..., None]
        out[sel] = col[sel]
    canvas, leafm = np.abs(mid) < 0.2, np.abs(mid - 1.0) < 0.2
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]

    # 2. doorway interior
    m, parts = interior(pos, nobj, mid, dims)
    dd = np.clip((y + dims["YC"]) / dims["DEP"], 0, 1)
    val = INNER_FRONT + (INNER_BACK - INNER_FRONT) * smooth(dd / DEPTH_RAMP)
    val = val * (1 - INNER_AO + INNER_AO * np.clip(ao_big, 0, 1))
    mul = 1 - m[..., None] + m[..., None] * INNER_TINT * val[..., None]
    out = out * mul

    # 3. contact along the hems: canvas near the ground (not the ground sheet), and the ground sheet behind the flap
    hem = canvas & (~parts["ground"]) & (z < HEM_H)
    hk = HEM_K * (1 - smooth(z / HEM_H))
    out = np.where(hem[..., None], out * (1 - hk[..., None] * np.array([0.9, 1.0, 1.1])), out)
    gs = parts["ground"] & (x < 0.16)
    fk = FLAP_K * (1 - smooth((y + dims["GS_Y"]) / 0.14))
    out = np.where(gs[..., None], out * (1 - fk[..., None] * np.array([0.9, 1.0, 1.1])), out)

    # 4. leaves: per-leaf olive to fresh green, light on outer leaves, darker inner leaves; petals excluded
    green = leafm & (alb[..., 1] > alb[..., 0] * 1.08) & (alb[..., 1] > alb[..., 2] * 1.3)
    n1 = vnoise3(pos, LEAF_CELL, 3)
    n2 = vnoise3(pos, LEAF_CELL * 1.3, 7)
    hue = LEAF_OLIVE + (LEAF_FRESH - LEAF_OLIVE) * n1[..., None]
    value = LEAF_VALUE[0] + (LEAF_VALUE[1] - LEAF_VALUE[0]) * n2
    outer = smooth((np.clip(ao_big, 0, 1) - 0.55) / 0.40) * (0.6 + 0.4 * up)
    lc = out * hue * value[..., None]
    lc = lc * (INNER_LEAF + (1 - INNER_LEAF) * smooth(np.clip(ao_big, 0, 1) / 0.7))[..., None]
    lc = lc * (1 + OUTER_LIGHT * outer[..., None] * OUTER_TINT)
    out = np.where(green[..., None], lc, out)

    srgb = to_srgb(out)
    srgb, grown = grow_mean(srgb, COV.astype(bool), 8)
    srgb = np.where(grown[..., None], srgb, pushpull(srgb, grown))

    lum = luma(srgb)
    info = {"texels": {k: int((v & COV).sum()) for k, v in parts.items()},
            "interior_texels": int(((m > 0) & COV).sum()),
            "median_srgb": {k: [int(round(c * 255)) for c in np.median(srgb[v & COV], axis=0)] for k, v in parts.items()
                            if (v & COV).any()},
            "leaf_luma_p10_p50_p90": [round(float(np.percentile(lum[green & COV], q)) * 255, 1) for q in (10, 50, 90)],
            "outer_canvas_median_srgb": [int(round(c * 255)) for c in
                                         np.median(srgb[canvas & COV & (m == 0) & (z > 0.3)], axis=0)]}
    return srgb, info
