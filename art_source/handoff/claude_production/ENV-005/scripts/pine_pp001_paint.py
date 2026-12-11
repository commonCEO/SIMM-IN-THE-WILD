"""ENV-005 pine PP001 foliage paint rule (Fable). numpy only, so that Blender's Python can import it.

build_pine_pp001.py bakes the paint inputs on the new geometry and calls compose() here. The rule is PA001's
(paint_pine_pa001.py: deep blue-green body, darker tier gaps and undersides, one soft green to yellow-green ramp on
the open outer fringe and on frond ends of every tier), with its lengths scaled to a 2.95 m tree and three values
changed after Codex's native read of PA001 (E046: near-black pockets remain, fine finger contrast is strong):
  DEEP    0B2421 (PA001 081C1B): the gap colour is a dark blue-green, not near black
  k_big   0.84 (PA001 0.92), k_down 0.66 (PA001 0.78): gaps and undersides go less far towards DEEP
  k_cav   0.12 (PA001 0.25): the small AO term, which draws the outline of every finger, is turned down
No light direction, no cast shadow, no emission, no projection of the reference. Every term is a property of the
surface point: how open it is (two AO bakes), which way it faces (up, down), how far it is from the crown's own
outer edge in its direction and height, and a broad tint drift.

Inputs (H x W arrays in the Paint atlas, rows bottom up as Blender bakes them):
  ao, ao_big   AO at the small and the large distance, softened
  point        pointiness, softened
  nz           object-space normal z
  pos          object-space position (H x W x 3), metres
  patch        broad tint drift, -1 to 1
  fol_cov      texels a foliage face covers
"""
import numpy as np

RULE = {
    # colours (sRGB hex)
    "BODY": "143A31",        # frond body: deep blue-green
    "DEEP": "0B2421",        # tier gaps and undersides
    "FACE": "235740",        # open upper faces of each tier: a small lift
    "LIGHT": "47885A",       # lit fringe where the light is partial: green
    "LIGHT_HI": "90BA62",    # lit fringe where it is full: yellow-green
    "hi": [0.36, 0.88],      # light amount over which LIGHT turns into LIGHT_HI
    # body
    "patch": [0.94, 0.10],
    "k_cav": 0.12,
    "k_big": 0.84,
    "k_down": 0.66,
    "k_low": 0.50,           # extra towards DEEP under the lowest boughs (down-facing or inner, below low_z)
    "low_z": [1.22, 0.92],   # height range of that term, full at the lower value (PA001 1.55 to 1.15 on a 5.5 m tree)
    # light
    "k_face": 0.32,
    "open": [0.58, 0.94],    # large AO range read as open to the sky
    "up_pow": 1.2,
    "end_m": [0.30, 0.045],  # metres in from the frond end over which the fringe light rises (PA001 0.48 to 0.07)
    "tip_m": [0.14, 0.015],  # metres in from the frond end read as the end itself (PA001 0.22 to 0.02)
    "k_fringe": 0.84,
    "k_tip": 0.60,
    "k_groove": 0.0,
    "k_crest": 0.30,
    "crest": [0.502, 0.540],
    "crest_soft": 6,
    # frond-end measure
    "env_az_bins": 72,       # 5 degree bins
    "env_z_bin": 0.04,
    "env_z_reach": 0.16,     # the longest frond within this height counts as the edge (PA001 0.25)
    "env_min_r": 0.12,
}


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def lin(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def soften(a, n=2):
    for _ in range(n):
        p = np.pad(a, 1, mode="edge")
        a = sum(p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9.0
    return a


def mix(a, b, t):
    t = t[..., None] if t.ndim == 2 else t
    return a * (1 - t) + b * t


def end_distance(pos, fol_cov, height, R):
    """Metres from each texel out to the crown's outer edge in its own direction and height (PA001's measure).
    The edge: 99th percentile of the foliage texels' radius in bins of azimuth and height, the largest value within
    one azimuth bin and env_z_reach of height, then smoothed. Bins with too few texels take the all-round value for
    their height."""
    na, dz, reach = R["env_az_bins"], R["env_z_bin"], R["env_z_reach"]
    x, y, z = (pos[..., k] for k in range(3))
    r, az = np.hypot(x, y), np.arctan2(y, x)
    zf, rf, af = z[fol_cov], r[fol_cov], az[fol_cov]
    nzb = int(np.ceil((height + 0.10) / dz))
    ia = np.clip(((af + np.pi) / (2 * np.pi) * na).astype(int), 0, na - 1)
    ib = np.clip((zf / dz).astype(int), 0, nzb - 1)
    ring = np.zeros(nzb)
    for b in range(nzb):
        s = rf[ib == b]
        ring[b] = np.percentile(s, 99) if len(s) > 200 else 0.0
    tab = np.zeros((na, nzb))
    order = np.lexsort((rf, ib, ia))
    key = (ia * nzb + ib)[order]
    rs = rf[order]
    starts = np.r_[0, np.flatnonzero(np.diff(key)) + 1, len(key)]
    for s0, s1 in zip(starts[:-1], starts[1:]):
        if s1 - s0 >= 40:
            tab[key[s0] // nzb, key[s0] % nzb] = rs[s0 + int(0.99 * (s1 - s0 - 1))]
    w = int(round(reach / dz))
    pz = np.pad(tab, ((0, 0), (w, w)), mode="edge")
    tab = np.max([pz[:, k:k + nzb] for k in range(2 * w + 1)], axis=0)
    tab = np.max([np.roll(tab, k, axis=0) for k in (-1, 0, 1)], axis=0)
    pr = np.pad(ring, w, mode="edge")
    ring = np.array([pr[b:b + 2 * w + 1].max() for b in range(nzb)])
    tab = np.where(tab > 0, tab, ring[None, :])
    for _ in range(2):                                        # smooth: circular in azimuth, edge-padded in height
        t = (np.roll(tab, 1, 0) + tab + np.roll(tab, -1, 0)) / 3
        p = np.pad(t, ((0, 0), (1, 1)), mode="edge")
        tab = (p[:, :-2] + p[:, 1:-1] + p[:, 2:]) / 3
    tab = np.maximum(tab, R["env_min_r"])
    fa = (az + np.pi) / (2 * np.pi) * na - 0.5                # bilinear lookup, circular in azimuth
    fb = np.clip(z / dz - 0.5, 0, nzb - 1.001)
    a0, b0 = np.floor(fa).astype(int), np.floor(fb).astype(int)
    ta, tb = fa - a0, fb - b0
    a0, a1 = a0 % na, (a0 + 1) % na
    env = (tab[a0, b0] * (1 - ta) * (1 - tb) + tab[a1, b0] * ta * (1 - tb)
           + tab[a0, b0 + 1] * (1 - ta) * tb + tab[a1, b0 + 1] * ta * tb)
    return np.clip(env - r, 0, None)


def compose(inp, height, R=None):
    """Linear RGB foliage colour for every texel (H x W x 3), and the masks used (for the build info and previews)."""
    R = RULE if R is None else R
    f32 = lambda k: np.asarray(inp[k], np.float32)
    ao, ao_big, point, nz, pos, patch = (f32(k) for k in ("ao", "ao_big", "point", "nz", "pos", "patch"))
    fol_cov = np.asarray(inp["fol_cov"], bool)
    cav, big = np.clip(ao, 0, 1) ** 1.3, np.clip(ao_big, 0, 1)
    up, down = np.clip(nz, 0, 1), np.clip(-nz, 0, 1)
    BODY, DEEP, FACE, LIGHT, HI = (lin(R[k]) for k in ("BODY", "DEEP", "FACE", "LIGHT", "LIGHT_HI"))
    dist = end_distance(pos, fol_cov, height, R)
    z = pos[..., 2]
    fringe_in = sstep(R["end_m"][0], R["end_m"][1], dist)       # 0 far in on the frond, 1 at its end
    tip = sstep(R["tip_m"][0], R["tip_m"][1], dist)
    open_ = sstep(R["open"][0], R["open"][1], big)
    face = np.clip(up * 1.25, 0, 1) ** R["up_pow"] * open_ * cav
    crest = sstep(R["crest"][0], R["crest"][1], soften(point, R["crest_soft"]))
    finger = 1 - R["k_groove"] * (1 - crest)
    fringe = face * fringe_in
    ends = tip * sstep(-0.25, 0.45, nz) * cav * np.sqrt(big)
    low = sstep(R["low_z"][0], R["low_z"][1], z) * np.clip(down + (1 - fringe_in) * (1 - up), 0, 1)
    fol = BODY * (R["patch"][0] + R["patch"][1] * sstep(-0.6, 0.6, patch)[..., None])
    fol = mix(fol, DEEP, R["k_cav"] * (1 - cav))
    fol = mix(fol, DEEP, R["k_big"] * (1 - big))
    fol = mix(fol, DEEP, R["k_down"] * down)
    fol = mix(fol, DEEP, R["k_low"] * low)
    fol = mix(fol, FACE, R["k_face"] * face)
    light = np.clip(R["k_fringe"] * fringe + R["k_tip"] * ends * (1 - fringe), 0, 1) * finger
    hi = sstep(R["hi"][0], R["hi"][1], light) * (1 - R["k_crest"] + R["k_crest"] * crest)
    fol = mix(fol, mix(LIGHT, HI, hi), light)
    masks = {"light": light, "hi": hi * light, "face": face, "fringe_in": fringe_in, "low": low, "dist": dist}
    return fol, masks
