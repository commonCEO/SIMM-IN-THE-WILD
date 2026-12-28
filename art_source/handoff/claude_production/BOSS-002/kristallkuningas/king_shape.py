"""Shapes and colours of Kristallkuningas as distance functions (metres, y up, front +Z, right side x > 0). See build_king.py."""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools'))
import clay as C
from clay import F32, smin, smax, step, lerp, hexc

# ------------------------------------------------ joints of the rest pose (right side; the left side is the mirror picture)
BC, BR = np.array([0, 1.405, 0.0]), np.array([0.735, 0.295, 0.405])          # shoulders and chest
LC, LR = np.array([0, 1.235, 0.0]), np.array([0.47, 0.260, 0.335])          # belly
HC, HR = np.array([0, 2.405, 0.03]), 0.325                                 # head
PALM, UP, COIL, BUTT = 0.10, 0.62, 0.30, 0.72                               # wrist to staff; hand to spring; length of the spring; hand to the foot of the staff
J = dict(root=(0, 0, 0), hips=(0, 1.08, 0), body=(0, 1.22, 0), neck1=(0, 1.66, 0.01), neck2=(0, 1.885, 0.015), head=(0, 2.11, 0.02),
         upper_arm_r=(0.655, 1.48, 0.02), fore_arm_r=(1.065, 1.48, 0.02), hand_r=(1.465, 1.48, 0.02),
         thigh_r=(0.27, 1.08, 0.0), shin_r=(0.32, 0.615, 0.04), foot_r=(0.33, 0.155, -0.01))
J = {k: np.array(v, float) for k, v in J.items()}
J['staff'] = J['hand_r'] + [PALM, 0, 0]
J['spring1'] = J['staff'] + [0, UP, 0]
J['spring2'] = J['spring1'] + [0, COIL / 3, 0]
J['spring3'] = J['spring1'] + [0, COIL * 2 / 3, 0]
J['crystal'] = J['spring1'] + [0, COIL, 0]


def f_body(P):
    d = smin(C.ellipsoid(P, BC, BR), C.ellipsoid(P, LC, LR), 0.13)
    return smin(d, C.ellipsoid(P, (0, 1.62, 0.0), (0.33, 0.10, 0.25)), 0.08)     # a soft slope up to the neck


# ------------------------------------------------ crystals: six sides, a short roof, a blunt tip
def crystal(base, axis, ln, r, kind, turn=0.0, seed=1, roof=0.40, low=0.0, k=0.011):
    """Planes of one crystal. ln: from the base to the tip, r: half width, roof: share of the length that is roof, low: lower roof (free crystal)."""
    a = np.asarray(axis, float)
    a /= np.linalg.norm(a)
    x = np.cross(a, [0.31, 0.11, 0.94] if abs(a[2]) < 0.8 else [0.9, 0.2, 0.1])
    x /= np.linalg.norm(x)
    y = np.cross(a, x)
    rs = np.random.RandomState(seed)
    N, D = [], []
    base = np.asarray(base, float)

    def plane(n, p):
        n = n / np.linalg.norm(n)
        N.append(n), D.append(n @ p)
    for i in range(6):
        w = np.radians(turn + 60 * i + rs.uniform(-7, 7))
        o = x * np.cos(w) + y * np.sin(w)
        ri = r * rs.uniform(0.88, 1.08)
        flare = -0.13 if not low else 0.0                                    # a little wider towards the top
        plane(o + a * flare, base + a * ln * (1 - roof) + o * ri)
        h = ln * (roof + rs.uniform(-0.07, 0.07))
        plane(o * h + a * (ri * 0.74), base + a * (ln - h) + o * ri)
        if low:
            plane(o * low - a * (ri * 0.62), base + a * low + o * ri)
    plane(a + 0.10 * x, base + a * ln * 0.985)
    plane(-a, base)
    return dict(N=np.array(N, F32), D=np.array(D, F32), b=base.astype(F32), a=a.astype(F32), ln=ln, r=r, kind=kind, k=k, seed=seed)


def f_crystal(P, c):
    v = (P @ c['N'].T - c['D']) / c['k']
    m = v.max(1)
    return (c['k'] * (m + np.log(np.exp(np.maximum(v - m[:, None], -40)).sum(1)))).astype(F32)


# kind 0 = lilac, 1 = blue. The right side; the left one is the mirror picture
SIDE = [crystal((0.435, 1.53, -0.09), (0.56, 0.79, -0.22), 0.45, 0.120, 0, 10, 1), crystal((0.555, 1.47, -0.19), (0.72, 0.44, -0.53), 0.46, 0.105, 1, 25, 2),
        crystal((0.350, 1.59, 0.12), (0.48, 0.78, 0.40), 0.210, 0.074, 1, 0, 3), crystal((0.275, 1.48, -0.24), (0.27, 0.66, -0.70), 0.47, 0.118, 0, 40, 4),
        crystal((0.52, 1.33, -0.17), (0.74, 0.02, -0.67), 0.42, 0.100, 0, 15, 5), crystal((0.23, 1.26, -0.24), (0.27, -0.10, -0.95), 0.33, 0.095, 1, 5, 6),
        crystal((0.545, 1.26, 0.04), (0.92, -0.34, 0.16), 0.235, 0.076, 1, 20, 7)]
MID = [crystal((0, 1.52, -0.22), (0, 0.82, -0.57), 0.53, 0.125, 1, 30, 11), crystal((0, 1.33, -0.32), (0, 0.18, -0.98), 0.36, 0.108, 0, 0, 12)]
CB, CL = J['crystal'], 0.52
GEM = [crystal(CB + [0, 0.015, 0], (0.0, 1, 0.0), CL, 0.215, 0, 15, 21, roof=0.40, low=0.155, k=0.017)]


def f_cluster(L):
    def f(P):
        d = np.full(len(P), 9.0, F32)
        for c in L:
            m = np.flatnonzero(((P - c['b'] - c['a'] * (c['ln'] / 2)) ** 2).sum(1) < (c['ln'] / 2 + c['r'] + 0.12) ** 2)
            if len(m):
                d[m] = np.minimum(d[m], f_crystal(P[m], c))
        far = d > 8
        if far.any():
            e = np.min([np.linalg.norm(P[far] - c['b'] - c['a'] * (c['ln'] / 2), axis=1) - c['ln'] / 2 - c['r'] for c in L], axis=0)
            d[far] = e
        return d
    return f


f_side, f_mid, f_gem = f_cluster(SIDE), f_cluster(MID), f_cluster(GEM)

# ------------------------------------------------ neck, head
RING = [(1.685, 0.205, 0.072), (1.762, 0.156, 0.050), (1.835, 0.148, 0.048), (1.907, 0.142, 0.047), (1.978, 0.138, 0.047), (2.048, 0.138, 0.047), (2.118, 0.148, 0.054)]


def f_neck(P):
    d = None
    for i, (y, r, h) in enumerate(RING):
        e = C.ellipsoid(P, (0, y, 0.008 + 0.012 * i / 6), (r, h, r))
        d = e if d is None else smin(d, e, 0.018)
    return smin(d, C.cyl(P, (0, 1.64, 0.01), (0, 2.16, 0.02), 0.104, 0.02), 0.016)


def f_head(P):
    a = C.ellipsoid(P, HC, (0.325, 0.318, 0.312))
    b = C.ellipsoid(P, HC + [0, -0.074, 0.014], (0.322, 0.230, 0.301))        # plump cheeks
    return smin(a, b, 0.05)


# ------------------------------------------------ limbs
def f_limb(a, b, ball, r0, r1):
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = a * 0.42 + b * 0.58

    def f(P):
        d = C.tube(P, [a, m, b], [r0, r0 * 1.14, r1], 0.03)
        return smin(C.sphere(P, a, ball), d, 0.012)
    return f


f_uarm = f_limb(J['upper_arm_r'], J['fore_arm_r'], 0.125, 0.074, 0.070)
f_farm = f_limb(J['fore_arm_r'], J['hand_r'], 0.100, 0.074, 0.070)
f_thigh = f_limb(J['thigh_r'], J['shin_r'], 0.135, 0.090, 0.080)
f_shin = f_limb(J['shin_r'], J['foot_r'], 0.108, 0.082, 0.076)
G0 = J['staff']


def f_hand(P):
    """A plump fist around the staff: palm, three fingers one above the other, a thumb."""
    d = smin(C.sphere(P, J['hand_r'] + [0.01, 0, 0], 0.082), C.ellipsoid(P, G0 + [-0.012, 0, -0.012], (0.080, 0.092, 0.076)), 0.03)
    for y, s in ((-0.066, 0.92), (0.0, 1.0), (0.066, 0.94)):
        d = smin(d, C.ellipsoid(P, G0 + [0.030, y, 0.030], (0.076 * s, 0.040, 0.070 * s), C.rot(0, -35, 0)), 0.010)
    return smin(d, C.cone(P, G0 + [-0.065, 0.045, 0.045], G0 + [0.015, 0.100, 0.075], 0.036, 0.034), 0.010)


TOES = ((-0.118, 0.235, 0.064, -20), (0.004, 0.285, 0.070, 0), (0.126, 0.225, 0.064, 22))
FY = 10


def _foot(P):
    a = J['foot_r']
    c = np.array([a[0], 0.0, 0.0])
    r = C.rot(0, FY, 0)
    s = smin(C.ellipsoid(P, c + [0, 0.045, 0.03], (0.128, 0.110, 0.165), r), C.sphere(P, a, 0.098), 0.05)
    tip = np.full(len(P), 9.0, F32)
    for x, z, k, y in TOES:
        t = c + r @ np.array([x, 0.058, z])
        n = c + r @ np.array([x * 0.42, 0.070, z * 0.32])
        s = smin(s, C.cone(P, n, t, k * 0.80, k), 0.020)
        q = r @ C.rot(0, y, 0) @ np.array([0, 0.25, 1.0])
        tip = np.minimum(tip, C.ellipsoid(P, t + q * 0.036, (0.056, 0.050, 0.052), r @ C.rot(0, y, 0)))
    return smin(s, C.sphere(P, a, 0.092), 0.02), tip


def f_foot(P):
    s, tip = _foot(P)
    return smax(np.minimum(s, tip - 0.006), -P[:, 1], 0.024)


# ------------------------------------------------ staff, spring
def f_staff(P):
    g = G0
    d = C.cone(P, g + [0, -BUTT + 0.06, 0], g + [0, UP - 0.05, 0], 0.034, 0.040)
    d = smin(d, C.ellipsoid(P, g + [0, -BUTT + 0.034, 0], (0.092, 0.050, 0.092)), 0.035)       # a round foot, so that it can stand
    for y, r, h in ((-0.155, 0.056, 0.026), (0.165, 0.056, 0.026), (0.40, 0.052, 0.024)):
        d = smin(d, C.ellipsoid(P, g + [0, y, 0], (r, h, r)), 0.010)
    d = smin(d, C.ellipsoid(P, g + [0, UP - 0.055, 0], (0.080, 0.062, 0.080)), 0.02)
    d = smin(d, C.cyl(P, g + [0, UP - 0.040, 0], g + [0, UP + 0.012, 0], 0.112, 0.018), 0.012)  # the plate under the spring
    return smax(d, -(P[:, 1] - (g[1] - BUTT)), 0.012)


TURNS, C_R, WIRE = 4.0, 0.080, 0.0260
Y0, Y1 = 0.018, COIL - 0.018


def coil(P):
    """Distance to the wire and the share (0 to 1) of the way along it, for each point."""
    q = P - np.asarray(J['spring1'], F32)
    rad = np.hypot(q[:, 0], q[:, 2])
    w = np.arctan2(q[:, 2], q[:, 0]) / (2 * np.pi)
    s = (q[:, 1] - Y0) / (Y1 - Y0) * TURNS
    n = np.round(s - w)
    best, at = np.full(len(P), 9.0, F32), np.zeros(len(P), F32)
    for k in (-1, 0, 1):
        t = np.clip(w + n + k, 0, TURNS)
        wc = 2 * np.pi * t
        c = np.stack([C_R * np.cos(wc), Y0 + (Y1 - Y0) * t / TURNS, C_R * np.sin(wc)], 1)
        d = np.linalg.norm(q - c, axis=1)
        m = d < best
        best[m], at[m] = d[m], (t / TURNS)[m]
    return best.astype(F32), at


def f_spring(P):
    return coil(P)[0] - WIRE


def f_cup(P):
    c = J['crystal']
    d = C.cyl(P, c + [0, -0.012, 0], c + [0, 0.045, 0], 0.112, 0.018)
    return smin(d, C.ellipsoid(P, c + [0, 0.055, 0], (0.135, 0.050, 0.135)), 0.015)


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


EYE_AZ, EYE_EL = 23.5, 13.0
EYE = []
for s in (-1, 1):
    p, d = on_head(s * EYE_AZ, EYE_EL, -0.012)
    EYE.append((p, frame(d)))
E_R = (0.088, 0.102, 0.047)


def f_eyes(P):
    return np.minimum(*[C.ellipsoid(P, p, E_R, R) for p, R in EYE])


def _line(pts, r, out=0.004, left=None):
    """A soft worm on the head, on both sides; left: other places for the left side."""
    q = [on_head(a, e, out)[0] for a, e in pts]
    q2 = q if left is None else [on_head(a, e, out)[0] for a, e in left]
    r = r if isinstance(r, (list, tuple)) else [r] * len(q)

    def f(P):
        M = C.mirror(P)
        if left is None:
            return C.tube(M, q, r, 0.004)
        return np.where(P[:, 0] > 0, C.tube(M, q, r, 0.004), C.tube(M, q2, r, 0.004)).astype(F32)
    return f


def arc(c, w, h, n=9):
    t = np.linspace(-1, 1, n)
    return [(c[0] + w * x, c[1] + h * (1 - x * x)) for x in t]


f_closed = _line(arc((EYE_AZ, 13.5), 13.5, -9.5), 0.0160)
# The brows bend down towards the outside: seen from above and turned by 45 degrees the head lifts the outer end of the far brow, and that must not look like a frown (brows.py measures it)
BROW_P = [(9.5, 47.6), (14.5, 50.0), (20.0, 49.4), (25.5, 46.0), (30.5, 40.6)]
BROW_S = [(9.5, 46.8), (14.5, 48.2), (20.0, 47.0), (25.5, 43.6), (31.0, 38.4)]
f_brow_g = _line(BROW_P, [0.031, 0.036, 0.039, 0.037, 0.030], 0.012, left=[(a, e - 2.5) for a, e in BROW_P])    # proud: thick and high, one a little higher than the other
f_brow_s = _line(BROW_S, [0.026, 0.030, 0.032, 0.030, 0.025], 0.010)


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


M_W = 0.128                                                                 # half the width of the zigzag mouth
CURL = 2.6                                                                 # how much its corners look up


def jag_top(u):
    """The zigzag upper lip as a child draws it, with rounded corners; the ends of the mouth look up."""
    w = np.arcsin(0.72 * np.cos(np.pi * u / 0.0365)) / np.arcsin(0.72)
    return -0.092 + CURL * u * u + 0.0125 * w * step(M_W, M_W * 0.72, np.abs(u))


def jag2(u, v):
    x = np.clip(np.abs(u) / M_W, 0, 1)
    low = -0.092 + CURL * u * u - 0.072 * np.sqrt(np.maximum(1 - x ** 2.4, 0))
    return np.maximum(smax((v - jag_top(u)) * 0.74, (low - v) * 0.85, 0.008), np.abs(u) - M_W)


TEETH_J = [[(-0.060, -0.166), (-0.020, -0.166), (-0.024, -0.134), (-0.056, -0.134)], [(0.020, -0.166), (0.060, -0.166), (0.056, -0.134), (0.024, -0.134)]]
_a = np.linspace(-1, 1, 13)
SMILE = [(0.142 * x, -0.092 + 0.050 * x * x) for x in _a] + [(0.142 * x, -0.092 + 0.050 * x * x - 0.084 * (1 - x * x) ** 0.6) for x in _a[::-1][1:-1]]
TEETH_S = [[(-0.049, -0.070), (-0.006, -0.070), (-0.010, -0.110), (-0.043, -0.110)], [(0.006, -0.070), (0.049, -0.070), (0.043, -0.110), (0.010, -0.110)]]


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
O_C, O_R = (0.0, -0.098), (0.043, 0.053)


def o_dist(P):
    u, v = head_uv(P)
    k = np.hypot((u - O_C[0]) / O_R[0], (v - O_C[1]) / O_R[1])
    return (k - 1) * 0.047


def f_round(P):
    d, h = o_dist(P), f_head(P)
    disc = smax(d, np.abs(h) - 0.007, 0.006)
    return smin(disc, np.hypot(d - 0.008, h) - 0.0165, 0.004)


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


def pal(hot, cool):
    return hot if MODE[0] == 0 else cool


def p_clay(hot, cool, seed=21, amount=0.30):
    def f(P, N):
        if MODE[0] == 2:
            return np.zeros_like(P)
        return shades(P, N, *pal(hot, cool), seed=seed, amount=amount)
    return f


p_limb = p_clay(('17173c', '232456', '373a78'), ('2d3580', '3b4799', '5160b6'))
p_chest = p_clay(('191845', '272561', '3c3d84'), ('34428f', '4456ae', '5b70c6'), 11, 0.34)
KIND = [(('412d86', '6445b0', '8866cc'), ('94549e', 'b274ba', 'd09cd8')), (('1d4490', '3264ba', '5a8ed8'), ('3a948c', '58b4a8', '88d2c6'))]


def p_body(P, N):
    c = p_chest(P, N)
    if MODE[0] == 2:
        return c
    # frost of tiny crystals on the shoulders, and a lighter belly
    f = step(0.18, 0.42, tone(P, 9.0, 77)) * step(0.35, 0.85, N[:, 1])
    c = mix(c, hexc(pal('4a4c9e', '7284d2')), 0.38 * f)
    d = (P - np.asarray(LC + [0, 0.03, 0.33], F32)) / np.array([0.34, 0.21, 0.30], F32)
    return mix(c, hexc(pal('3a3a80', '576bc0')), 0.55 * np.exp(-(d * d).sum(1)))


def p_neck(P, N):
    if MODE[0] == 2:
        return np.zeros_like(P)
    c = p_limb(P, N)
    r = np.hypot(P[:, 0], P[:, 2] - 0.015)
    return mix(c, hexc(pal('121132', '282a6a')), 0.8 * step(0.132, 0.106, r) * step(1.69, 1.74, P[:, 1]))


def p_crystals(L, power=1.0):
    def f(P, N):
        out = np.zeros_like(P)
        D = np.stack([f_crystal(P, c) for c in L], 1)
        w = D.argmin(1)
        for i, c in enumerate(L):
            m = w == i
            if not m.any():
                continue
            q = P[m]
            v = q @ c['N'].T - c['D']
            o = np.sort(v, 1)
            side = v.argmax(1)
            gap = o[:, -1] - o[:, -2]                                           # 0 on an edge between two faces
            edge = np.exp(-(gap / (0.010 + 0.05 * c['r'])) ** 2)
            t = np.clip((q - c['b']) @ c['a'] / c['ln'], 0, 1)
            var = np.random.RandomState(c['seed'] + 50).uniform(-1, 1, len(c['N']))[side]
            hot, cool = KIND[c['kind']]
            if MODE[0] == 2:
                cc = hexc(('a06cf0', '5a8cf4')[c['kind']])
                out[m] = (power * (0.05 + 0.15 * t ** 2 + 0.42 * edge * (0.35 + 0.65 * t)))[:, None] * cc
                continue
            z = 0.30 + 0.55 * t + 0.20 * var + 0.16 * N[m, 1] + (0.30 if MODE[0] == 0 else 0.14) * tone(q, 9.0, 60 + c['seed'])
            dk, md, lt = pal(hot, cool)
            col = mix(np.broadcast_to(hexc(dk), q.shape), hexc(md), step(0.10, 0.55, z))
            col = mix(col, hexc(lt), step(0.50, 1.05, z))
            out[m] = mix(col, hexc(pal(('b094e6', '8ab6f0')[c['kind']], ('e2b8ea', 'b0e8dc')[c['kind']])), 0.62 * edge)
        return out
    return f


p_side, p_mid, p_gem = p_crystals(SIDE), p_crystals(MID), p_crystals(GEM, 1.25)
p_rod = p_clay(('43307e', '5c419c', '7a5cba'), ('7450a4', '8e6abe', 'ac8ad2'), 81, 0.26)
p_toe = p_clay(('5a3a90', '7650ac', '9468c0'), ('b05484', 'cc709c', 'de92b6'), 84, 0.20)
p_cup = p_clay(('2f2262', '40307e', '584498'), ('553f92', '6a52a8', '826abe'), 82, 0.26)
p_wire = p_clay(('43549e', '5e74bc', '8098d6'), ('5a90b4', '78b0c8', '9ccedc'), 83, 0.18)


def p_staff(P, N):
    if MODE[0] == 2:
        return np.zeros_like(P)
    c = p_rod(P, N)
    y = P[:, 1] - G0[1]
    k = np.maximum(step(UP - 0.10, UP - 0.085, y), step(-BUTT + 0.085, -BUTT + 0.070, y))
    for a in (-0.155, 0.165, 0.40):
        k = np.maximum(k, step(0.030, 0.022, np.abs(y - a)))
    return mix(c, p_cup(P, N), k)


def p_foot(P, N):
    if MODE[0] == 2:
        return np.zeros_like(P)
    s, tip = _foot(P)
    return mix(p_limb(P, N), p_toe(P, N), step(0.004, -0.002, tip - 0.006 - s))


def p_head(P, N):
    h = (P[:, 1] - HC[1]) / HR
    u, v = head_uv(P)
    cheek = np.exp(-(((np.abs(u) - 0.198) / 0.052) ** 2 + ((v + 0.030) / 0.040) ** 2))
    if MODE[0] == 2:
        return np.clip(0.035 + 0.02 * h, 0, 1)[:, None] * hexc('a884f0')
    c = shades(P, N, *pal(('5542a0', '6f58ba', '8a72d0'), ('7c62b6', '9478d0', 'ab8ee0')), seed=41, amount=0.26)
    return mix(c, hexc(pal('a452a8', 'c8628e')), 0.55 * cheek)


def p_eyes(P, N):
    out = np.zeros_like(P)
    if MODE[0] == 2:
        return out
    for i, (p, R) in enumerate(EYE):
        m = (P[:, 0] > 0) == (i == 1)
        q = (P[m] - np.asarray(p, F32)) @ np.asarray(R, F32)
        s = -1 if i == 1 else 1
        c = np.broadcast_to(hexc('efe8e2'), q.shape).copy()
        e = np.hypot(q[:, 0] / E_R[0], q[:, 1] / E_R[1])
        c = mix(c, hexc('c3aed2'), 0.75 * step(0.80, 1.0, e))
        x, y = q[:, 0] - s * 0.008, q[:, 1] + 0.004                          # both look a little towards the middle
        r = np.hypot(x, y * 0.94)
        c = mix(c, hexc('27306e'), step(0.0740, 0.0700, r))
        c = mix(c, hexc('4a6ec4'), 0.60 * step(0.0700, 0.0650, r) * step(0.01, -0.055, y))
        c = mix(c, hexc('15132e'), step(0.0605, 0.0555, r))
        c = mix(c, hexc('fffaf4'), step(0.0265, 0.0230, np.hypot(x + 0.024, y - 0.030)))
        c = mix(c, hexc('eef0ff'), 0.8 * step(0.0120, 0.0090, np.hypot(x - 0.024, y + 0.026)))
        out[m] = c
    return out


def p_line(P, N):
    return np.zeros_like(P) if MODE[0] == 2 else np.broadcast_to(hexc(pal('1e163e', '322a66')), P.shape).copy()


p_brow = p_clay(('1b1848', '282462', '3a3880'), ('34327a', '444292', '5a58aa'), 71)


def p_mouth(outline, teeth, tongue=None):
    def f(P, N):
        if MODE[0] == 2:
            return np.zeros_like(P)
        u, v = head_uv(P)
        c = np.broadcast_to(hexc('5a1f3e'), P.shape).copy()
        c = mix(c, hexc('3a142c'), step(-0.045, -0.10, v))
        if tongue:
            t = np.hypot((u - tongue[0]) / tongue[2], (v - tongue[1]) / tongue[3])
            c = mix(c, hexc('d9637a'), step(1.05, 0.92, t))
        for t in teeth:
            c = mix(c, hexc('e8dcc4'), step(0.0145, 0.0105, poly(u, v, t)) * step(0.0065, 0.0020, outline(u, v)))
        return c
    return f


def p_round(P, N):
    if MODE[0] == 2:
        return np.zeros_like(P)
    lip = np.broadcast_to(hexc(pal('6c50ac', '7a5eb0')), P.shape)
    return mix(lip, hexc('3a142c'), step(0.004, -0.003, o_dist(P)))
