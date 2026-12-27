"""Shapes and colours of Lavatron as distance functions (metres, y up, front +Z, right side x > 0). See build_lavatron.py."""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools'))
import clay as C
from clay import F32, smin, smax, step, lerp, hexc

# ------------------------------------------------ joints of the rest pose (right side; the left side is the mirror picture)
BC, BR = np.array([0, 0.93, 0.0]), np.array([0.675, 0.52, 0.585])           # body
HC, HR = np.array([0, 2.115, 0.03]), 0.34                                  # head
J = dict(root=(0, 0, 0), hips=(0, 0.60, 0), body=(0, 0.80, 0), neck1=(0, 1.38, 0.01), neck2=(0, 1.60, 0.02), head=(0, 1.81, 0.02),
         upper_arm_r=(0.575, 1.21, 0.03), fore_arm_r=(0.88, 1.21, 0.03), blade_r=(1.18, 1.21, 0.03),
         low_arm_r=(0.60, 0.82, 0.14), low_fore_r=(0.84, 0.82, 0.14), low_blade_r=(1.07, 0.82, 0.14),
         thigh_r=(0.25, 0.60, 0.02), shin_r=(0.285, 0.36, 0.05), foot_r=(0.30, 0.13, 0.01))
J = {k: np.array(v, float) for k, v in J.items()}


# ------------------------------------------------ cracks of the body: zigzag lines by hand, in degrees (round, up); 0 = front, 90 = right
CR = [
    (1.0, 0.6, [(12, 68), (6, 55), (25, 41), (9, 24), (27, 7), (13, -11), (24, -32), (15, -52)]),
    (0.95, 0.5, [(25, 41), (45, 48), (54, 32), (72, 38)]),
    (1.0, 0.6, [(9, 24), (-11, 31), (-23, 16), (-42, 25), (-54, 9), (-47, -8), (-63, -22), (-54, -42)]),
    (0.9, 0.5, [(27, 7), (46, 1), (55, -16), (72, -10), (84, -24)]),
    (0.95, 0.6, [(-36, 67), (-47, 53), (-33, 43), (-42, 25)]),
    (0.8, 0.45, [(13, -11), (-6, -18), (-17, -7), (-31, -19)]),
    (0.9, 0.5, [(-54, 9), (-72, 14), (-82, 2), (-101, 9)]),
    (0.8, 0.5, [(-63, -22), (-84, -16), (-97, -30), (-118, -22)]),
    (1.0, 0.6, [(174, 68), (187, 52), (167, 36), (186, 18), (169, 0), (183, -22), (172, -46)]),
    (0.95, 0.5, [(187, 52), (207, 44), (222, 56), (243, 43), (262, 50)]),
    (0.95, 0.5, [(167, 36), (147, 41), (135, 26), (115, 34)]),
    (0.95, 0.5, [(186, 18), (206, 9), (217, 21), (238, 6), (252, 15)]),
    (0.9, 0.5, [(169, 0), (149, -9), (137, 5), (117, -9), (104, 2)]),
    (0.8, 0.5, [(183, -22), (204, -28), (216, -16), (238, -28)]),
    (0.8, 0.5, [(117, -9), (108, -28), (122, -44)]),
]
WID = 0.037


def _on(az, el, r=0.985):
    a, e = np.radians(az), np.radians(el)
    return BC + BR * r * np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)])


SEG = []
for w0, w1, pts in CR:
    q = [_on(*p) for p in pts]
    n = len(q) - 1
    for i in range(n):
        m = (q[i] + q[i + 1]) / 2                                            # the middle goes onto the ball as well
        d = (m - BC) / BR
        m = BC + (m - BC) / np.linalg.norm(d) * 0.985
        ws = [lerp(w0, w1, max(0, (k / n - 0.45) / 0.55)) * WID for k in (i, i + 0.5, i + 1)]
        SEG += [(q[i], m, ws[0], ws[1]), (m, q[i + 1], ws[1], ws[2])]


def crack(P, flat=False):
    """How far from the nearest crack line, as a share of its half width there (1 = border of the crack). flat: measured along the ball, so that the floor of a crack counts as its middle."""
    best = np.full(len(P), 9.0, F32)
    if flat:
        q = P - np.asarray(BC, F32)
        P = (np.asarray(BC, F32) + q * (0.985 / np.maximum(np.linalg.norm(q / np.asarray(BR, F32), axis=1), 0.2))[:, None]).astype(F32)
    for a, b, wa, wb in SEG:
        a, b = np.asarray(a, F32), np.asarray(b, F32)
        c, r = (a + b) / 2, float(np.linalg.norm(b - a)) / 2 + 0.13
        i = np.flatnonzero(((P - c) ** 2).sum(1) < r * r)
        if not len(i):
            continue
        q = P[i] - a
        t = np.clip(q @ (b - a) / float((b - a) @ (b - a)), 0, 1)
        d = np.linalg.norm(q - t[:, None] * (b - a), axis=1) / (wa + (wb - wa) * t)
        best[i] = np.minimum(best[i], d)
    return best


def f_body(P):
    d = C.ellipsoid(P, BC, BR)
    near = np.abs(d) < 0.12
    g = np.zeros(len(P), F32)
    if near.any():
        g[near] = crack(P[near])
    k = np.where(near, 1 - step(0.45, 1.55, g), 0)
    return (d + 0.036 * k - 0.006 * np.where(near, np.exp(-((g - 1.9) / 0.5) ** 2) * step(1.43, 1.36, P[:, 1]), 0)).astype(F32)


# ------------------------------------------------ spikes, neck, head
SPK = [(56, 48, 0.175, 0.105), (97, 55, 0.205, 0.120), (136, 42, 0.18, 0.108), (61, 10, 0.145, 0.092), (114, 11, 0.175, 0.105), (76, -31, 0.13, 0.088), (110, -29, 0.14, 0.092), (153, 14, 0.15, 0.092)]


def f_spikes(P):
    d = None
    for az, el, ln, r in SPK:
        a = _on(az, el, 0.93)
        n = (a - BC) / (BR * BR)
        n /= np.linalg.norm(n)
        n = n + np.array([0, 0.22, 0])
        n /= np.linalg.norm(n)
        e = C.cone(P, a, a + n * (ln + 0.02), r, 0.056)
        d = e if d is None else np.minimum(d, e)
    return d


RING = [(1.405, 0.232, 0.085), (1.495, 0.175, 0.058), (1.585, 0.165, 0.056), (1.672, 0.158, 0.055), (1.758, 0.155, 0.055), (1.845, 0.165, 0.060)]


def f_neck(P):
    d = None
    for i, (y, r, h) in enumerate(RING):
        e = C.ellipsoid(P, (0, y, 0.01 + 0.012 * i / 5), (r, h, r))
        d = e if d is None else smin(d, e, 0.022)
    return smin(d, C.cyl(P, (0, 1.36, 0.01), (0, 1.88, 0.02), 0.115, 0.02), 0.02)


def f_head(P):
    a = C.ellipsoid(P, HC, (0.342, 0.330, 0.328))
    b = C.ellipsoid(P, HC + [0, -0.080, 0.015], (0.338, 0.238, 0.316))        # plump cheeks
    return smin(a, b, 0.05)


# ------------------------------------------------ limbs
def f_limb(a, b, ball, r0, r1):
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = a * 0.42 + b * 0.58

    def f(P):
        d = C.tube(P, [a, m, b], [r0, r0 * 1.16, r1], 0.03)
        return smin(C.sphere(P, a, ball), d, 0.012)
    return f


f_uarm = f_limb(J['upper_arm_r'], J['fore_arm_r'], 0.140, 0.086, 0.082)
f_farm = f_limb(J['fore_arm_r'], J['blade_r'], 0.118, 0.086, 0.080)
f_larm = f_limb(J['low_arm_r'], J['low_fore_r'], 0.115, 0.068, 0.064)
f_lfor = f_limb(J['low_fore_r'], J['low_blade_r'], 0.094, 0.068, 0.062)
f_thigh = f_limb(J['thigh_r'], J['shin_r'], 0.135, 0.095, 0.085)
f_shin = f_limb(J['shin_r'], J['foot_r'], 0.112, 0.088, 0.080)


def blade2(u, v, s):
    """Outline of a leaf with a blunt tip in the plane, in units of its length s (about 0.64)."""
    v = v - 0.12 * (u / s) ** 2 * s + 0.03 * s
    q = np.stack([u, v, np.zeros_like(u)], 1).astype(F32)
    e = np.hypot((u - 0.545 * s) / 0.405, v / 0.285) / s                          # a plump egg ...
    a = (e - 1) * 0.30 * s
    b = C.cone(q, (0.62 * s, 0, 0), (0.905 * s, 0, 0), 0.215 * s, 0.092 * s)      # ... with a soft tip
    c = C.cone(q, (0.10 * s, 0, 0), (0.36 * s, 0, 0), 0.08 * s, 0.18 * s)
    return smin(smin(a, b, 0.10 * s), c, 0.10 * s), v


def f_blade(o, s, ball, th):
    o = np.asarray(o, float)

    def f(P):
        q = P - np.asarray(o, F32)
        d2, v = blade2(q[:, 0], q[:, 1], s)
        plate = smax(d2, np.abs(q[:, 2]) - th * (1 + 0.25 * step(0.0, 0.16 * s, -d2)), 0.066 * s / 0.64)
        w = q.copy()
        w[:, 1] = v
        rib = C.cone(w, (0, 0, 0), (0.66 * s, 0, 0), 0.078 * s / 0.64, 0.040 * s / 0.64)
        rib = smin(rib, C.sphere(P, o, ball), 0.015)
        return smin(plate, rib, 0.010)
    return f


S_UP, S_LOW = 0.68, 0.49
f_ubl = f_blade(J['blade_r'], S_UP, 0.110, 0.060)
f_lbl = f_blade(J['low_blade_r'], S_LOW, 0.090, 0.048)


def rib_of(P, o, s):
    """Signed distance (metres) to the dark core of a blade, seen from the flat side."""
    q = P - np.asarray(o, F32)
    v = blade2(q[:, 0], q[:, 1], s)[1]
    w = np.stack([q[:, 0], v, np.zeros_like(v)], 1).astype(F32)
    return C.cone(w, (0, 0, 0), (0.66 * s, 0, 0), 0.060 * s / 0.64, 0.026 * s / 0.64)


def f_foot(P):
    a = J['foot_r']
    c = np.array([a[0], 0.0, 0.0])
    q = P - np.asarray(c, F32)
    r = C.rot(0, 10, 0)
    s = C.ellipsoid(P, c + [0, 0.035, 0.05], (0.165, 0.125, 0.225), r)
    for x, z, k in ((-0.095, 0.215, 0.066), (0.012, 0.245, 0.072), (0.112, 0.205, 0.066)):
        t = c + r @ np.array([x, 0.055, z])
        s = smin(s, C.ellipsoid(P, t, (k, k * 0.98, k * 1.2), r), 0.025)
    s = smin(s, C.sphere(P, a, 0.100), 0.04)
    return smax(s, -q[:, 1], 0.028)


# ------------------------------------------------ face
def head_uv(P):
    q = P - np.asarray(HC, F32)
    n = np.maximum(np.linalg.norm(q, axis=1), 1e-6)
    return np.arctan2(q[:, 0], q[:, 2]) * HR, np.arcsin(np.clip(q[:, 1] / n, -1, 1)) * HR


def on_head(az, el, out=0.0):
    a, e = np.radians(az), np.radians(el)
    d = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)])
    lo, hi = 0.1, 0.6
    for _ in range(40):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f_head((HC + d * m)[None].astype(F32))[0] < 0 else (lo, m)
    return HC + d * (lo + out), d


def frame(d):
    z = d / np.linalg.norm(d)
    x = np.cross([0, 1, 0], z)
    x /= np.linalg.norm(x)
    return np.stack([x, np.cross(z, x), z], 1)


EYE_AZ, EYE_EL = 23.5, 14.0
EYE = []
for s in (-1, 1):
    p, d = on_head(s * EYE_AZ, EYE_EL, -0.012)
    EYE.append((p, frame(d)))
E_R = (0.090, 0.104, 0.048)


def f_eyes(P):
    return np.minimum(*[C.ellipsoid(P, p, E_R, R) for p, R in EYE])


def _line(pts, r, out=0.004):
    q = [on_head(a, e, out)[0] for a, e in pts]

    def f(P):
        M = C.mirror(P)
        return C.tube(M, q, r if isinstance(r, (list, tuple)) else [r] * len(q), 0.004)
    return f


def arc(c, w, h, n=9):
    t = np.linspace(-1, 1, n)
    return [(c[0] + w * x, c[1] + h * (1 - x * x)) for x in t]


f_closed = _line(arc((EYE_AZ, 14.5), 13.5, -9.5), 0.0165)
f_brow_g = _line([(12.0, 42.8), (16.5, 44.5), (21.0, 45.0), (25.5, 44.2), (30.0, 42.0)], [0.036, 0.043, 0.046, 0.043, 0.036], 0.014)
f_brow_s = _line([(11.0, 47.0), (15.5, 49.2), (20.5, 49.6), (25.5, 48.2), (30.5, 45.2), (35.0, 41.0)], [0.026, 0.030, 0.032, 0.032, 0.030, 0.025], 0.010)


def poly(u, v, pts):
    """Signed distance to a polygon in the plane."""
    p = np.stack([u, v], 1).astype(F32)
    V = np.asarray(pts, F32)
    d = np.full(len(p), 1e9, F32)
    s = np.ones(len(p), F32)
    for i in range(len(V)):
        a, b = V[i], V[i - 1]
        e, w = b - a, p - a
        k = w - e * np.clip(w @ e / float(e @ e), 0, 1)[:, None]
        d = np.minimum(d, (k * k).sum(1))
        c1, c2, c3 = p[:, 1] >= a[1], p[:, 1] < b[1], e[0] * w[:, 1] > e[1] * w[:, 0]
        s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(d)


M_W = 0.142                                                                 # half the width of the zigzag mouth


def jag_top(u):
    """The zigzag upper lip as a child draws it, with rounded corners; the ends of the mouth look up a little."""
    w = np.arcsin(0.86 * np.cos(np.pi * u / 0.0385)) / np.arcsin(0.86)
    return -0.085 + 1.15 * u * u + 0.0150 * w * step(M_W, M_W * 0.72, np.abs(u))


def jag2(u, v):
    x = np.clip(np.abs(u) / M_W, 0, 1)
    low = -0.085 + 1.15 * u * u - 0.082 * np.sqrt(np.maximum(1 - x ** 2.4, 0))
    return np.maximum(smax((v - jag_top(u)) * 0.74, (low - v) * 0.85, 0.008), np.abs(u) - M_W)


TEETH_J = [[(-0.068, -0.170), (-0.026, -0.170), (-0.030, -0.134), (-0.064, -0.134)], [(0.026, -0.170), (0.068, -0.170), (0.064, -0.134), (0.030, -0.134)]]
_a = np.linspace(-1, 1, 13)
SMILE = [(0.150 * x, -0.092 + 0.050 * x * x) for x in _a] + [(0.150 * x, -0.092 + 0.050 * x * x - 0.088 * (1 - x * x) ** 0.6) for x in _a[::-1][1:-1]]
TEETH_S = [[(-0.052, -0.070), (-0.006, -0.070), (-0.010, -0.112), (-0.046, -0.112)], [(0.006, -0.070), (0.052, -0.070), (0.046, -0.112), (0.010, -0.112)]]


def f_mouth(outline, teeth, tr=0.012):
    def f(P):
        u, v = head_uv(P)
        h = np.abs(f_head(P))
        o = outline(u, v)
        d = smax(o - 0.008, h - 0.009, 0.008)
        for t in teeth:                                                      # teeth grow out of the lip and never leave the mouth
            d = np.minimum(d, smax(smax(poly(u, v, t) - tr, o - 0.004, 0.006), h - 0.018, 0.012))
        return d
    return f


def smile2(u, v):
    return poly(u, v, SMILE)


f_jag = f_mouth(jag2, TEETH_J)
f_smile = f_mouth(smile2, TEETH_S)
O_C, O_R = (0.0, -0.098), (0.046, 0.056)


def o_dist(P):
    u, v = head_uv(P)
    k = np.hypot((u - O_C[0]) / O_R[0], (v - O_C[1]) / O_R[1])
    return (k - 1) * 0.050


def f_round(P):
    d, h = o_dist(P), f_head(P)
    disc = smax(d, np.abs(h) - 0.007, 0.006)
    return smin(disc, np.hypot(d - 0.008, h) - 0.017, 0.004)


# ------------------------------------------------ colours. mode: 0 hot, 1 cool, 2 glow
def mix(a, b, t):
    t = np.asarray(t)[:, None]
    return a * (1 - t) + b * t


def tone(P, s=5.0, seed=3):
    return C.fbm(P, s, 3, seed)


def shades(P, N, dark, mid, light, seed=3, amount=0.35):
    """Soft clay: lighter towards the sky, darker below, with broad mottles."""
    t = 0.5 + 0.42 * N[:, 1] + amount * tone(P, 5.0, seed) + 0.10 * tone(P, 19.0, seed + 5)
    c = mix(np.broadcast_to(hexc(dark), P.shape), hexc(mid), step(0.0, 0.55, t))
    return mix(c, hexc(light), step(0.50, 1.10, t))


MODE = [0]
BLACK = np.zeros(3, F32)


def pal(hot, cool):
    return hot if MODE[0] == 0 else cool


def p_body(P, N):
    g, m = crack(P), crack(P, True)
    if MODE[0] == 2:
        line = np.exp(-(m / 0.19) ** 2) * step(1.0, 0.8, g) * 0.80
        d = (P - np.asarray(BC + [0, -0.02, 0.58], F32)) / np.array([0.42, 0.34, 0.5], F32)
        belly = np.exp(-(d * d).sum(1)) * step(0.8, 1.6, g) * 0.24
        halo = np.exp(-((g - 1.0) / 0.9) ** 2) * 0.10
        return line[:, None] * hexc('ff7e22') + belly[:, None] * hexc('ff6a20') + halo[:, None] * hexc('ff5a18')
    c = shades(P, N, *pal(('6c1213', 'a01e19', 'b8331f'), ('2d3b52', '3f5273', '556b8e')), seed=11)
    c = mix(c, hexc(pal('cd5526', '6d83a4')), 0.50 * np.exp(-((g - 1.55) / 0.34) ** 2) * step(-0.8, 0.3, N[:, 1]))
    c = mix(c, hexc(pal('1a0e0c', '171c26')), 1 - step(0.86, 1.18, g))
    c = mix(c, hexc(pal('a8420f', '222a37')), 0.70 * np.exp(-(m / 0.19) ** 2) * step(1.0, 0.8, g))
    return c


def p_dark(hot, cool, seed=21):
    def f(P, N):
        if MODE[0] == 2:
            return np.zeros_like(P)
        return shades(P, N, *pal(hot, cool), seed=seed, amount=0.30)
    return f


p_limb = p_dark(('1d1615', '302523', '4d3b36'), ('1c222c', '2a3240', '404c5e'))
p_spike = p_dark(('150f0f', '241b1a', '41322e'), ('171c25', '242c39', '3a4557'), 31)


def p_neck(P, N):
    if MODE[0] == 2:
        return np.zeros_like(P)
    c = p_limb(P, N)
    r = np.hypot(P[:, 0], P[:, 2] - 0.015)
    return mix(c, hexc(pal('140e0d', '161b23')), 0.8 * step(0.150, 0.118, r))


def p_head(P, N):
    h = (P[:, 1] - HC[1]) / HR
    u, v = head_uv(P)
    cheek = np.exp(-(((np.abs(u) - 0.205) / 0.055) ** 2 + ((v + 0.030) / 0.042) ** 2))
    if MODE[0] == 2:
        k = 0.10 + 0.06 * tone(P, 5.0, 41) + 0.04 * h
        return np.clip(k, 0, 1)[:, None] * hexc('ff9c2c')
    c = shades(P, N, *pal(('c0701a', 'd99a26', 'e8b440'), ('77654a', '9a8662', 'b29d78')), seed=41, amount=0.30)
    c = mix(c, hexc(pal('cf8020', '8b7755')), 0.45 * step(0.12, 0.42, tone(P, 4.2, 47)))
    return mix(c, hexc(pal('d2602a', 'a56f55')), 0.55 * cheek)


def p_blade(o, s):
    def f(P, N):
        if MODE[0] == 2:
            return np.zeros_like(P)
        q = P - np.asarray(o, F32)
        d2 = blade2(q[:, 0], q[:, 1], s)[0]
        r = rib_of(P, o, s)
        c = shades(P, N, *pal(('6c1213', '9e1d18', 'b5301e'), ('324159', '465b7d', '5f769a')), seed=61, amount=0.36)
        rim = step(-0.050 * s / 0.64, 0.004, d2)
        c = mix(c, hexc(pal('cc5428', '7a90b0')), 0.50 * rim)
        c = mix(c, hexc(pal('5a100c', '2a3548')), 0.55 * step(0.045, 0.010, r))
        r = np.minimum(r, np.linalg.norm(q, axis=1) - (0.126 if s > 0.6 else 0.108))                  # the ball of the wrist is dark like the arm
        return mix(c, p_limb(P, N), step(0.007, -0.005, r))
    return f


def p_eyes(P, N):
    out = np.zeros_like(P)
    if MODE[0] == 2:
        return out
    for i, (p, R) in enumerate(EYE):
        m = (P[:, 0] > 0) == (i == 1)
        q = (P[m] - np.asarray(p, F32)) @ np.asarray(R, F32)
        s = -1 if i == 1 else 1
        c = np.broadcast_to(hexc('efe5d2'), q.shape).copy()
        e = np.hypot(q[:, 0] / E_R[0], q[:, 1] / E_R[1])
        c = mix(c, hexc('d9b98c'), 0.75 * step(0.80, 1.0, e))
        x, y = q[:, 0] - s * 0.009, q[:, 1] + 0.004                          # both look a little towards the middle
        r = np.hypot(x, y * 0.94)
        c = mix(c, hexc('5a3216'), step(0.0750, 0.0710, r))
        c = mix(c, hexc('a8662a'), 0.55 * step(0.0710, 0.0660, r) * step(0.01, -0.055, y))
        c = mix(c, hexc('1c110d'), step(0.0610, 0.0560, r))
        c = mix(c, hexc('fffaf0'), step(0.0265, 0.0230, np.hypot(x + 0.024, y - 0.030)))
        c = mix(c, hexc('fff0d8'), 0.8 * step(0.0120, 0.0090, np.hypot(x - 0.024, y + 0.026)))
        out[m] = c
    return out


def p_line(P, N):
    return np.zeros_like(P) if MODE[0] == 2 else np.broadcast_to(hexc(pal('34180e', '23262e')), P.shape).copy()


p_brow = p_dark(('1d1210', '2f1d17', '432a20'), ('1c222c', '28303c', '364152'), 71)


def p_mouth(outline, teeth, tongue=None):
    def f(P, N):
        if MODE[0] == 2:
            return np.zeros_like(P)
        u, v = head_uv(P)
        c = np.broadcast_to(hexc('571d18'), P.shape).copy()
        c = mix(c, hexc('3a1210'), step(-0.045, -0.10, v))
        if tongue:
            t = np.hypot((u - tongue[0]) / tongue[2], (v - tongue[1]) / tongue[3])
            c = mix(c, hexc('d9634f'), step(1.05, 0.92, t))
        for t in teeth:
            c = mix(c, hexc('e6d6b6'), step(0.0145, 0.0105, poly(u, v, t)) * step(0.0065, 0.0020, outline(u, v)))
        return c
    return f


def p_round(P, N):
    if MODE[0] == 2:
        return np.zeros_like(P)
    d = o_dist(P)
    lip = np.broadcast_to(hexc(pal('c06a1c', '8d7754')), P.shape)
    return mix(lip, hexc('3a1110'), step(0.004, -0.003, d))
