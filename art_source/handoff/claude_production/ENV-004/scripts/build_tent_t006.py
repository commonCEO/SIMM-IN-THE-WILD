"""ENV-004 tent T006 (Fable): an albedo-only repaint of T005's outside roof and hanging front panel.
Plain Python 3 with numpy and Pillow. Deterministic: the same T005 file gives the same bytes.

  python3 build_tent_t006.py <tent_t005.glb> <out_dir>

T005 is a fixed source (sha256 checked against T005_SHA). tent_t006.glb is tent_t005.glb with one buffer view
replaced: the 2048 colour texture (tent_t005_albedo becomes tent_t006_albedo). Every other buffer view (positions,
normals, tangents, UVs, indices and the embedded 1024 normal map) is copied byte for byte; materials, samplers,
textures, accessors and meshes are the same JSON. Only the node names (ENV004_Tent_T005* -> ENV004_Tent_T006*), the
albedo image name and the buffer offsets after the albedo change.

Which texels may change. The canvas primitive is split into its UV islands (triangles that share vertex indices).
  roof   islands of the side canvas whose area-weighted normal faces out of the roof slope (n . outward > 0.5,
         |n_x| > 0.3, |n_y| < 0.6, island centre |y| < 0.78 m): the outside of both slopes. The crown strip over the
         ridge, the slope rims, the inside faces and the back wall fail the rule and are protected.
  front  the one island facing the front (n_y < -0.7, centre y < -0.75 m, area > 0.5 m2) outside the last 3,772
         canvas triangles: the outside of the hanging front panel, including the outside of its rolled inner edge.
  The last 3,772 canvas triangles (the rolled right flap, its two ties and the ground sheet; they are T004's
  vertex for vertex) are never edited.
  Texels whose centre lies inside a roof or front triangle are painted. Texels whose centre lies inside any other
  triangle of any primitive (canvas inside, back wall, rims, crown, roll, ties, ground sheet, poles, lashings,
  vine), and the one ring of texels around those, are protected and keep T005's bytes. Uncovered texels within
  PAD rings (4-neighbour steps) of a painted texel take a padding colour: T005's texel times the painted change
  grown outwards from the painted texels (as the T003 paint grows its margin).

The paint, all in linear colour as multipliers on T005's texel (so T005's grain, cavity tint, leaf contact and
hem contact stay underneath):
  1. Right slope (x > 0): two broad soft warm changes in value from the cloth's own shape. On a 1 cm grid over the
     slope (s down the slope from the ridge line, y along the depth) the outward offset d of the outside surface
     from the straight ridge-to-rail slope is measured from the delivered vertices, with T005's hem flare removed,
     and blurred long down the slope (ACROSS_SIGMA_S) and short across it (ACROSS_SIGMA_Y).
     a. Across the slope (front to back): the mean sag depth of the mid-slope rows (BAND_S). Where the cloth sags
        deeper than TROUGH_LO the colour moves towards TROUGH_MUL (full at TROUGH_HI): a warm change over the sag
        along the front edge, under the vine, and a stronger one over the main trough behind the middle of the
        slope. Cloth raised above its neighbours (the taut fold held by the vine, and the cloth near the back
        frame) is lightened by up to TENSION_UP.
     b. Down the slope: both follow the slope's own sag profile (the mean depth of the rows DOWN_Y, to the power
        DOWN_POWER), which is zero at the ridge line and at the rail, so the change runs along the ridge-to-rail
        tension, fades out under the lighter crown and leaves the hem to step 3.
     No light direction is used: the fields depend only on the cloth's shape.
  2. Front panel: a little honey in the fold valleys. On a 1 cm (x, z) grid the panel's depth y is band-passed
     (VALLEY_SIGMA minus VALLEY_BASE); recessed cloth (the two hollows) takes up to VALLEY_K of honey (HONEY
     multiplier) and a small value drop. Faded out towards the rolled inner edge and under the crossing.
  3. Hem: the last HEM_H of roof and front-panel cloth above the ground is darkened by up to HEM_K towards the
     grass, a little warmer (HEM_TINT), on top of T005's 10 cm contact darkening.
"""
import sys, os, json, struct, hashlib, io
import numpy as np
from PIL import Image
import PIL

T005_SHA = "16d1aad30e132b0943ec943416a5033f936cb4ade699b99213014fdf78ba1b74"
KEEP_TAIL = 3772                       # roll, two ties, ground sheet: T004's last 3,772 canvas triangles
W = 2048
PAD = 8                                # padding rings grown from the painted texels
# slope frame (T005 paint_dims): ridge-line point TP and rail point HP in (|x|, z), outward slope normal NT
TP = np.array([0.054567478597164154, 1.4610666036605835])
HP = np.array([0.949999988079071, 0.0])
NT = np.array([0.8526168465614319, 0.5225366353988647])
FLARE = 0.024                          # T005's hem flare: 0.024 * smooth01((q - 0.80) / 0.20)
GRID = 0.01
ACROSS_SIGMA_S, ACROSS_SIGMA_Y = 0.22, 0.07            # sag field blur: long down the slope, short across it
BAND_S = (0.45, 1.35)                                   # mid-slope rows that give the across-slope depth profile
TROUGH_LO, TROUGH_HI = 0.015, 0.065                     # sag depth (m) where the warm change starts and is full
TROUGH_MUL = np.array([0.955, 0.91, 0.81])              # multiplier at a full trough: about -9 % luma, warmer
RAISED_SIGMA, RAISED_SCALE, TENSION_UP = 0.30, 0.012, 0.035
DOWN_SIGMA, DOWN_Y, DOWN_POWER = 0.10, (-0.40, 0.60), 0.6   # the slope's own sag profile from ridge to rail
VALLEY_SIGMA, VALLEY_BASE, VALLEY_SCALE, VALLEY_K = 0.025, 0.12, 0.020, 0.90
HONEY = np.array([1.00, 0.93, 0.80])
VALLEY_VALUE = 0.04
HEM_H, HEM_K = 0.06, 0.16
HEM_TINT = np.array([0.85, 1.00, 1.15])
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def smooth01(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def read_glb(path):
    raw = open(path, "rb").read()
    assert raw[:4] == b"glTF"
    clen = struct.unpack_from("<I", raw, 12)[0]
    gj = json.loads(raw[20:20 + clen])
    off = 20 + clen
    blen = struct.unpack_from("<I", raw, off)[0]
    assert raw[off + 4:off + 8] == b"BIN\x00"
    return raw, gj, raw[off + 8:off + 8 + blen]


def accessor(gj, binc, i):
    a = gj["accessors"][i]
    bv = gj["bufferViews"][a["bufferView"]]
    n, k, dt = a["count"], NC[a["type"]], np.dtype(CT[a["componentType"]])
    start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    assert bv.get("byteStride", k * dt.itemsize) == k * dt.itemsize
    return np.frombuffer(binc, dtype=dt, count=n * k, offset=start).reshape(n, k)


def to_blender(v):
    """glTF / Godot (x, y, z) -> Blender (x, -z, y)"""
    return np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)


def raster(UV, I, P=None):
    """Texels whose centre lies inside each triangle's UVs (glTF UV: origin top left, row = v * W).
    Returns the triangle id per texel (-1 none) and, with P, the interpolated position."""
    tri = np.full((W, W), -1, np.int32)
    pos = np.zeros((W, W, 3)) if P is not None else None
    uvp = UV.astype(np.float64) * W
    for t, (a, b, c) in enumerate(I):
        ua = uvp[[a, b, c]]
        x0, y0 = np.floor(ua.min(0) - 0.5).astype(int)
        x1, y1 = np.ceil(ua.max(0) - 0.5).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W - 1), min(y1, W - 1)
        if x1 < x0 or y1 < y0:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        (ax, ay), (bx, by), (cx, cy) = ua
        d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(d) < 1e-12:
            continue
        l1 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / d
        l2 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / d
        l3 = 1 - l1 - l2
        m = (l1 >= -1e-9) & (l2 >= -1e-9) & (l3 >= -1e-9)
        if not m.any():
            continue
        yy, xx = (ys[m] - 0.5).astype(int), (xs[m] - 0.5).astype(int)
        tri[yy, xx] = t
        if P is not None:
            pos[yy, xx] = np.stack([l1[m], l2[m], l3[m]], 1) @ P[[a, b, c]]
    return tri, pos


def islands(I, nv):
    """UV islands: triangles joined through shared vertex indices (glTF vertices are split at UV seams)."""
    par = np.arange(nv)

    def find(a):
        r = a
        while par[r] != r:
            r = par[r]
        while par[a] != r:
            par[a], a = r, par[a]
        return r
    for a, b, c in I:
        ra, rb, rc = find(a), find(b), find(c)
        par[rb] = ra
        par[rc] = ra
    roots = np.array([find(v) for v in range(nv)])
    _, comp = np.unique(roots[I[:, 0]], return_inverse=True)
    return comp


def gblur(img, sy, sx=None):
    """separable Gaussian blur, sigmas in grid cells, edge-extended"""
    sx = sy if sx is None else sx
    out = img
    for axis, sig in ((0, sy), (1, sx)):
        r = max(int(3 * sig), 1)
        k = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2)
        k /= k.sum()
        pad = [(0, 0), (0, 0)]
        pad[axis] = (r, r)
        p = np.pad(out, pad, mode="edge")
        out = np.apply_along_axis(lambda m: np.convolve(m, k, mode="valid"), axis, p)
    return out


def grid_field(u, v, val, u0, v0, nu, nv):
    """scatter texel samples onto a GRID-metre grid (mean per cell), then fill empty cells by neighbour averaging"""
    ri = np.clip(np.round((u - u0) / GRID).astype(int), 0, nu - 1)
    ci = np.clip(np.round((v - v0) / GRID).astype(int), 0, nv - 1)
    acc, w = np.zeros((nu, nv)), np.zeros((nu, nv))
    np.add.at(acc, (ri, ci), val)
    np.add.at(w, (ri, ci), 1)
    ok = w > 0
    g = np.where(ok, acc / np.maximum(w, 1), 0.0)
    known = ok.copy()
    while not known.all():
        a, n = np.zeros_like(g), np.zeros_like(g)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a += np.roll(np.where(known, g, 0), (dy, dx), (0, 1))
            n += np.roll(known.astype(float), (dy, dx), (0, 1))
        new = (~known) & (n > 0)
        g[new] = a[new] / n[new]
        known |= new
    return g, ok


def sample(g, u, v, u0, v0):
    """bilinear lookup of a grid field at metres (u, v)"""
    fu, fv = (u - u0) / GRID, (v - v0) / GRID
    i0 = np.clip(np.floor(fu).astype(int), 0, g.shape[0] - 2)
    j0 = np.clip(np.floor(fv).astype(int), 0, g.shape[1] - 2)
    a, b = np.clip(fu - i0, 0, 1), np.clip(fv - j0, 0, 1)
    return (g[i0, j0] * (1 - a) * (1 - b) + g[i0 + 1, j0] * a * (1 - b) + g[i0, j0 + 1] * (1 - a) * b
            + g[i0 + 1, j0 + 1] * a * b)


def srgb_to_lin(c):
    c = c / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin_to_srgb8(c):
    c = np.clip(c, 0, 1)
    s = np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)
    return np.clip(np.round(s * 255), 0, 255).astype(np.uint8)


def grow_mean(a, cov, steps):
    """grow values outwards from cov by 4-neighbour averaging, steps rings (the T003 paint's margin rule)"""
    a = a * cov[..., None]
    cov = cov.copy()
    for _ in range(steps):
        acc = np.zeros_like(a)
        w = np.zeros(cov.shape)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            acc += np.roll(a * cov[..., None], (dy, dx), (0, 1))
            w += np.roll(cov, (dy, dx), (0, 1))
        new = (~cov) & (w > 0)
        a[new] = acc[new] / w[new][:, None]
        cov = cov | new
    return a, cov


def ring_distance(src, limit):
    """4-neighbour ring distance from src (0 on src), up to limit; limit + 1 beyond (np.roll wraps, as the paint)"""
    dist = np.full(src.shape, limit + 1, np.int32)
    dist[src] = 0
    cur = src.copy()
    for r in range(1, limit + 1):
        nb = cur | np.roll(cur, 1, 0) | np.roll(cur, -1, 0) | np.roll(cur, 1, 1) | np.roll(cur, -1, 1)
        dist[nb & ~cur] = r
        cur = nb
    return dist


def classify(gj, binc):
    """Texel classes from the delivered geometry: the canvas triangle and position per texel, coverage by every
    other primitive, the canvas islands and the editable classes (1 right roof, 2 left roof, 3 front panel)."""
    # every primitive's coverage; the canvas primitive with positions
    cover_other = np.zeros((W, W), bool)
    canvas = None
    for node in gj["nodes"]:
        if "mesh" not in node:
            continue
        for p in gj["meshes"][node["mesh"]]["primitives"]:
            UV = accessor(gj, binc, p["attributes"]["TEXCOORD_0"])
            I = accessor(gj, binc, p["indices"]).ravel().reshape(-1, 3).astype(np.int64)
            if node["name"].endswith("_Canvas"):
                assert canvas is None
                P = to_blender(accessor(gj, binc, p["attributes"]["POSITION"]).astype(np.float64))
                canvas = (UV, I, P)
            else:
                t, _ = raster(UV, I)
                cover_other |= t >= 0
    UV, I, P = canvas
    NT_ = len(I)
    tri, pos = raster(UV, I, P)

    # canvas islands and the editable ones
    comp = islands(I, len(P))
    nc = comp.max() + 1
    C = P[I].mean(1)
    fx = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
    A = np.linalg.norm(fx, axis=1) / 2
    cA = np.bincount(comp, A, nc)
    cN = np.stack([np.bincount(comp, fx[:, k], nc) for k in range(3)], 1)
    cN /= np.linalg.norm(cN, axis=1, keepdims=True) + 1e-12
    cC = np.stack([np.bincount(comp, C[:, k] * A, nc) for k in range(3)], 1) / cA[:, None]
    cmax = np.zeros(nc, np.int64)
    np.maximum.at(cmax, comp, np.arange(NT_))
    free = cmax < NT_ - KEEP_TAIL
    side = np.sign(cC[:, 0])
    outward = cN[:, 0] * side * NT[0] + cN[:, 2] * NT[1]
    roof = free & (np.abs(cN[:, 0]) > 0.3) & (outward > 0.5) & (np.abs(cN[:, 1]) < 0.6) & (np.abs(cC[:, 1]) < 0.78)
    front = free & (cN[:, 1] < -0.7) & (cC[:, 1] < -0.75) & (cA > 0.5)
    assert front.sum() == 1, front.sum()
    edit_tri = np.zeros(NT_, np.uint8)                   # 0 protected, 1 right roof, 2 left roof, 3 front panel
    edit_tri[roof[comp] & (side[comp] > 0)] = 1
    edit_tri[roof[comp] & (side[comp] < 0)] = 2
    edit_tri[front[comp]] = 3
    cls = np.where(tri >= 0, edit_tri[np.maximum(tri, 0)], 0)
    cls[tri < 0] = 0
    RR, RL, FR = cls == 1, cls == 2, cls == 3
    return {"tri": tri, "pos": pos, "cover_other": cover_other, "cls": cls, "edit_tri": edit_tri, "comp": comp,
            "roof": roof, "front": front, "side": side, "nc": nc, "I": I}


def main(src, outdir):
    os.makedirs(outdir, exist_ok=True)
    raw, gj, binc = read_glb(src)
    sha5 = hashlib.sha256(raw).hexdigest()
    assert sha5 == T005_SHA, "tent_t005.glb is not the T005 delivery: " + sha5
    imgs = {im["name"]: i for i, im in enumerate(gj["images"])}
    ia = imgs["tent_t005_albedo"]
    bva = gj["images"][ia]["bufferView"]
    bv = gj["bufferViews"][bva]
    alb_png = binc[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
    alb = np.asarray(Image.open(io.BytesIO(alb_png)).convert("RGB"))
    assert alb.shape == (W, W, 3)

    K = classify(gj, binc)
    tri, pos, cover_other, cls, edit_tri = K["tri"], K["pos"], K["cover_other"], K["cls"], K["edit_tri"]
    roof, front, side, nc = K["roof"], K["front"], K["side"], K["nc"]
    RR, RL, FR = cls == 1, cls == 2, cls == 3
    EDIT = RR | RL | FR
    cover_prot = cover_other | ((tri >= 0) & ~EDIT)
    prot_ring = ring_distance(cover_prot, 1) <= 1           # protected coverage and its one ring
    assert not (EDIT & cover_other).any(), "edited texels covered by another primitive"
    edit_hits_ring = EDIT & prot_ring
    EDIT_PAINT = EDIT & ~prot_ring                           # texels next to a protected island keep T005's bytes

    lin = srgb_to_lin(alb.astype(np.float64))
    mul = np.ones((W, W, 3))
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    info = {}

    # 1. right slope
    L = float(np.hypot(*(HP - TP)))
    dv = (HP - TP) / L
    xs, ys, zs = x[RR], y[RR], z[RR]
    s = (xs - TP[0]) * dv[0] + (zs - TP[1]) * dv[1]
    d = (xs - HP[0]) * NT[0] + (zs - HP[1]) * NT[1]
    d0 = d - FLARE * smooth01((np.clip(s / L, 0, 1) - 0.80) / 0.20)
    S0, Y0, NS, NY = -0.10, -0.86, 196, 173
    g, ok = grid_field(s, ys, d0, S0, Y0, NS, NY)
    sv = S0 + np.arange(NS) * GRID
    yv = Y0 + np.arange(NY) * GRID
    # across the slope (front to back): the sag depth profile of the mid-slope rows, from a field blurred long down
    # the slope and short across it; the troughs (the sag along the front edge and the main trough behind the middle)
    # take the warm change, cloth raised above its neighbours (the taut fold the vine holds) is lightened
    gA = gblur(g, ACROSS_SIGMA_S / GRID, ACROSS_SIGMA_Y / GRID)
    rows = (sv >= BAND_S[0]) & (sv <= BAND_S[1])
    depth_y = -gA[rows].mean(0)
    trough_y = smooth01((depth_y - TROUGH_LO) / (TROUGH_HI - TROUGH_LO))
    raised_y = np.clip((gblur(depth_y[None, :], 0.5, RAISED_SIGMA / GRID)[0] - depth_y) / RAISED_SCALE, 0, 1)
    # down the slope: the cloth's own sag profile (zero at the ridge line and at the rail), so the crown stays light
    cols = (yv >= DOWN_Y[0]) & (yv <= DOWN_Y[1])
    down = np.clip(-gblur(g, DOWN_SIGMA / GRID)[:, cols].mean(1), 0, None)
    down_s = (down / down.max()) ** DOWN_POWER
    e_s = np.interp(s, sv, down_s)
    t_tr = np.interp(ys, yv, trough_y) * e_s
    t_te = np.interp(ys, yv, raised_y) * e_s
    m_r = (1 - t_tr[:, None] * (1 - TROUGH_MUL[None, :])) * (1 + TENSION_UP * t_te)[:, None]
    mul[RR] = m_r
    lum_m = m_r @ np.array([0.2126, 0.7152, 0.0722])
    info["right_slope"] = {"texels": int(RR.sum()), "sag_depth_m_p1_p50_p99": [round(float(v), 4) for v in np.percentile(g[ok], [1, 50, 99])],
                           "across_profile_y_m": [round(float(v), 2) for v in yv[::10]],
                           "across_depth_m": [round(float(v), 4) for v in depth_y[::10]],
                           "across_trough": [round(float(v), 3) for v in trough_y[::10]],
                           "across_raised": [round(float(v), 3) for v in raised_y[::10]],
                           "down_profile_s_m": [round(float(v), 2) for v in sv[::10]],
                           "down_weight": [round(float(v), 3) for v in down_s[::10]],
                           "luma_multiplier_min_p50_max": [round(float(lum_m.min()), 4), round(float(np.median(lum_m)), 4), round(float(lum_m.max()), 4)],
                           "trough_share_over_0_5": round(float((t_tr > 0.5).mean()), 4),
                           "lightened_share_over_0_2": round(float((t_te > 0.2).mean()), 4)}

    # 2. front panel fold valleys
    xf, yf, zf = x[FR], y[FR], z[FR]
    X0, Z0, NX, NZ = -1.00, -0.05, 120, 145
    gy, okf = grid_field(xf, zf, yf, X0, Z0, NX, NZ)
    rec = gblur(gy, VALLEY_SIGMA / GRID) - gblur(gy, VALLEY_BASE / GRID)        # + = recessed (further back)
    valley = np.clip(rec / VALLEY_SCALE, 0, 1)
    v_t = sample(valley, xf, zf, X0, Z0)
    # width fraction across the panel at each height: outer edge (lowest x) to inner edge (highest x)
    zb = np.clip(((zf - Z0) / 0.02).astype(int), 0, 80)
    lo = np.full(81, 9.0)
    hi = np.full(81, -9.0)
    np.minimum.at(lo, zb, xf)
    np.maximum.at(hi, zb, xf)
    wfrac = (xf - lo[zb]) / np.maximum(hi[zb] - lo[zb], 1e-3)
    fade = (1 - smooth01((wfrac - 0.84) / 0.08)) * (1 - smooth01((zf - 1.05) / 0.15))
    h = VALLEY_K * v_t * fade
    m_f = (1 - h[:, None] * (1 - HONEY[None, :])) * (1 - VALLEY_VALUE * v_t * fade)[:, None]
    mul[FR] = m_f
    info["front_panel"] = {"texels": int(FR.sum()), "valley_share_over_0_5": round(float((v_t * fade > 0.5).mean()), 4),
                           "honey_amount_max": round(float(h.max()), 4)}

    # 3. hem towards the grass
    HM = EDIT & (z < HEM_H)
    k = HEM_K * (1 - smooth01(z[HM] / HEM_H))
    mul[HM] = mul[HM] * (1 - k[:, None] * HEM_TINT[None, :])
    info["hem"] = {"texels": int(HM.sum()), "height_m": HEM_H, "darkening_max": HEM_K}

    # painted texels, then padding grown from them (only into texels no triangle covers)
    paint = EDIT_PAINT & np.any(np.abs(mul - 1) > 1e-9, axis=2)
    grown, gcov = grow_mean(mul, paint, PAD)
    pad = gcov & ~paint & (tri < 0) & ~cover_other & ~prot_ring
    out = alb.copy()
    new = lin.copy()
    new[paint] = lin[paint] * mul[paint]
    new[pad] = lin[pad] * grown[pad]
    out[paint] = lin_to_srgb8(new[paint])
    out[pad] = lin_to_srgb8(new[pad])
    changed = np.any(out != alb, axis=2)
    dist = ring_distance(EDIT, PAD + 4)
    assert not (changed & cover_prot).any() and not (changed & prot_ring).any()
    info["texels"] = {"edit_covered": int(EDIT.sum()), "edit_next_to_protected_kept": int(edit_hits_ring.sum()),
                      "painted": int(paint.sum()), "padding": int(pad.sum()), "changed": int(changed.sum()),
                      "changed_outside_edit_cover": int((changed & ~EDIT).sum()),
                      "changed_max_ring_from_edit_cover": int(dist[changed].max()),
                      "changed_per_ring": {str(r): int((changed & (dist == r)).sum()) for r in range(0, PAD + 1)},
                      "protected_covered": int(cover_prot.sum())}
    info["islands"] = {"canvas_islands": int(nc), "roof_right": int((roof & (side > 0)).sum()),
                       "roof_left": int((roof & (side < 0)).sum()), "front": int(front.sum()),
                       "triangles": {"right_roof": int((edit_tri == 1).sum()), "left_roof": int((edit_tri == 2).sum()),
                                     "front_panel": int((edit_tri == 3).sum()), "protected": int((edit_tri == 0).sum())}}

    # PNG and GLB
    buf = io.BytesIO()
    Image.fromarray(out, "RGB").save(buf, format="PNG", optimize=False, compress_level=9)
    png = buf.getvalue()
    open(os.path.join(outdir, "tent_t006_albedo.png"), "wb").write(png)
    masks = np.zeros((W, W, 3), np.uint8)
    masks[cover_prot] = (70, 70, 70)
    masks[RR] = (230, 60, 60)
    masks[RL] = (60, 90, 230)
    masks[FR] = (240, 170, 30)
    masks[pad] = (255, 255, 255)
    masks[EDIT & prot_ring] = (0, 200, 0)
    Image.fromarray(masks).save(os.path.join(outdir, "t006_paint_masks.png"), optimize=False, compress_level=9)
    dmap = np.abs(out.astype(np.int16) - alb.astype(np.int16)).max(axis=2)
    Image.fromarray(np.clip(dmap * 8, 0, 255).astype(np.uint8)).save(os.path.join(outdir, "t006_change_x8.png"),
                                                                       optimize=False, compress_level=9)

    gj2 = json.loads(json.dumps(gj))
    for n in gj2["nodes"]:
        n["name"] = n["name"].replace("ENV004_Tent_T005", "ENV004_Tent_T006")
    gj2["images"][ia]["name"] = "tent_t006_albedo"
    order = sorted(range(len(gj["bufferViews"])), key=lambda i: gj["bufferViews"][i].get("byteOffset", 0))
    parts, off = [], 0
    for i in order:
        b = gj["bufferViews"][i]
        data = png if i == bva else binc[b.get("byteOffset", 0):b.get("byteOffset", 0) + b["byteLength"]]
        gap = (-off) % 4
        parts.append(b"\x00" * gap)
        off += gap
        gj2["bufferViews"][i]["byteOffset"] = off
        gj2["bufferViews"][i]["byteLength"] = len(data)
        parts.append(data)
        off += len(data)
    parts.append(b"\x00" * ((-off) % 4))
    bin2 = b"".join(parts)
    gj2["buffers"][0]["byteLength"] = len(bin2)
    js = json.dumps(gj2, separators=(",", ":")).encode()
    js += b" " * ((-len(js)) % 4)
    glb = (b"glTF" + struct.pack("<II", 2, 12 + 8 + len(js) + 8 + len(bin2)) + struct.pack("<I", len(js)) + b"JSON"
           + js + struct.pack("<I", len(bin2)) + b"BIN\x00" + bin2)
    open(os.path.join(outdir, "tent_t006.glb"), "wb").write(glb)
    sha6 = hashlib.sha256(glb).hexdigest()
    lum = lambda c: 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]
    for nm, m in (("right_roof", RR), ("left_roof", RL), ("front_panel", FR)):
        info.setdefault("srgb_median", {})[nm] = {"t005": [int(v) for v in np.median(alb[m], 0)],
                                                  "t006": [int(v) for v in np.median(out[m], 0)]}
        info.setdefault("luma_p5_p50_p95", {})[nm] = {
            "t005": [round(float(v), 1) for v in np.percentile(lum(alb[m].astype(float)), [5, 50, 95])],
            "t006": [round(float(v), 1) for v in np.percentile(lum(out[m].astype(float)), [5, 50, 95])]}
    build = {"version": "T006", "source": {"tent_t005.glb": sha5}, "tent_t006.glb": sha6,
             "albedo_png_sha256": hashlib.sha256(png).hexdigest(), "albedo_png_bytes": len(png),
             "pillow": PIL.__version__, "numpy": np.__version__, "pad_rings": PAD,
             "constants": {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in globals().items()
                           if k.isupper() and isinstance(v, (int, float, str, np.ndarray))},
             **info}
    with open(os.path.join(outdir, "tent_t006_build_info.json"), "w") as fh:
        json.dump(build, fh, indent=1)
    print(json.dumps({k: build[k] for k in ("tent_t006.glb", "texels", "right_slope", "front_panel", "srgb_median")}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
