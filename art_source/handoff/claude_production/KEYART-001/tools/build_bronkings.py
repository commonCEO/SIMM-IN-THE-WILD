"""Bronkings, sculpted in code after places and colours measured in the approved painting, bound to the original 18-bone rig.

Run: python3 build_bronkings.py <bronkings_original_rig.glb> <out.glb> [--quick] [--parts a,b]
The joints, skin, inverse bind matrices, idle, talk and sockets are copied byte for byte from the original file.
"""
import os
import sys
import time
import numpy as np
from clay import *

src, out = sys.argv[1], sys.argv[2]
QUICK = '--quick' in sys.argv
Q = 1.35 if QUICK else 1.0
t0 = time.time()

# rig points in rest pose (metres)
HIPS, SPINE, CHEST, HEAD, JAW = 0.7177, 0.8743, 1.0962, 1.2789, 1.4485
ELBOW, WRIST, KNEE, ANKLE = 1.0048, 0.8482, 0.4437, 0.2088
SOCK = np.array([0.3127, 0.7765 - 0.0400, 0.0275])      # middle of the right fist: 4 cm below the rig's socket, which stays inside the hand

SKIN = hexc('ee9c6a')
BLUSH = hexc('d9502e')
SHIRT = hexc('cba07a')
LEATHER, LEATHER_D, LEATHER_L = hexc('361a0d'), hexc('1a0b06'), hexc('6f4022')
TAN = hexc('4a2309')
TROUSER = hexc('17110d')
BOOT = hexc('1e0f08')
STEEL = hexc('35383b')
BROW = hexc('1c0b06')


def col(P, c):
    return np.repeat(np.asarray(c, F32)[None], len(P), 0)


def mix(a, b, t):
    return a * (1 - t[:, None]) + np.asarray(b, F32) * t[:, None]


def gauss(P, c, r):
    return np.exp(-(((P - np.asarray(c, F32)) / np.asarray(r, F32)) ** 2).sum(1))


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def dash(s, period, duty):
    f = np.abs(((s / period) % 1.0) - 0.5) * 2
    return step(duty + 0.12, duty - 0.12, f)


SUN = np.array([-0.78, 0.38, 0.50], F32) / np.float32(np.linalg.norm([-0.78, 0.38, 0.50]))      # the painted light comes from the upper left


def shaded(c, N, k, deep, a=-0.35, b=0.60):
    """The painted light and shade: what turns away from the upper left sinks into a deep warm tone."""
    t = 1 - step(a, b, N @ SUN)
    return c * (1 - k * (1 - np.asarray(deep, F32)) * t[:, None])


def smooth_line(C, n):
    """n points on a smooth curve through C (any number of columns)."""
    C = np.asarray(C, float)
    m = len(C)
    u = np.linspace(0, m - 1, n)
    i = np.minimum(u.astype(int), m - 2)
    f = (u - i)[:, None]
    p0, p1, p2, p3 = C[np.maximum(i - 1, 0)], C[i], C[i + 1], C[np.minimum(i + 2, m - 1)]
    return 0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)


def along(P, C):
    """Distance to the line through the points C and the place on it, 0 at the start to 1 at the end."""
    C = np.asarray(C, F32)
    best, at = np.full(len(P), 9.0, F32), np.zeros(len(P), F32)
    for i in range(len(C) - 1):
        d = C[i + 1] - C[i]
        t = np.clip(((P - C[i]) @ d) / (d @ d), 0, 1)
        r = np.linalg.norm(P - C[i] - t[:, None] * d, axis=1)
        m = r < best
        best[m], at[m] = r[m], (i + t[m]) / (len(C) - 1)
    return best, at


# ================================================================ head
HS, HTOP = np.array([1.07, 1.06, 1.05]), np.array([0.0, 1.747, -0.005])      # a round head on a short neck, as painted


def hs(P):
    """World point to the unscaled head space."""
    return (HTOP + (P - HTOP) / HS).astype(F32)


def head_regions(P):
    """Region numbers for the unwrap: the skull, and front and back of each ear."""
    H = hs(P)
    E = ears(H)
    ear = (ear_f(E) < 0.003) & (skull(H) > 0.004) & (E[:, 0] > 0.140)
    return np.where(ear, 1 + (local(E, EAR_B, EAR_R)[:, 0] > -0.006) + 2 * (P[:, 0] > 0), 0)


def six_sides(P):
    q = head_q(P) / np.array(HB)
    k = np.abs(q).argmax(1)
    return k * 2 + (q[np.arange(len(q)), k] > 0)


def big(f):
    return lambda P: f(hs(P)) * float(HS.min())


def bigp(f):
    return lambda P, N: f(hs(P), N)


EYE = np.array([0.0640, 1.5685, 0.1150])
EYE_R = np.array([0.0230, 0.0364, 0.0304])
FAR_X, FAR_W = 0.0625, 1.34       # the far eye sits a little closer to the nose and is a little wider, as painted
MW, MX = 0.0790, 0.0080           # half width of the smile and how far it is drawn to the far cheek
GAPE = [0.0058, 0.0125, 0.0009]    # the mouth is modelled open and closed afterwards: half height and depth as modelled, half height at rest


def eyes(P):
    """Both eyes in the place and size of the near one, mirrored."""
    M = mirror(P)
    M[:, 0] = np.where(P[:, 0] > 0, EYE[0] + (M[:, 0] - FAR_X) / FAR_W, M[:, 0])
    return M


def smile(x):
    """Height of the line between the lips, how full the lips are there, and the cosine of its slope."""
    u = np.abs(x - MX) / MW
    return 1.4545 + 0.0410 * np.minimum(u, 1.2) ** 2.0, np.sqrt(np.clip(1 - u ** 2, 0, 1)), 1 / np.sqrt(1 + (0.082 * np.minimum(u, 1.2) / MW) ** 2)


def gape(x):
    """Half height (across the line of the lips) and depth of the open mouth, by the place across."""
    full = smile(x)[1]
    return GAPE[0] * np.sqrt(full), GAPE[1] * full ** 0.7


def dome(P, c, r, n):
    """An upright egg whose top and bottom are fuller than an ellipsoid's (n = 2 is the ellipsoid)."""
    q = (P - np.array(c, F32)) / np.array(r, F32)
    h, v = np.maximum(np.hypot(q[:, 0], q[:, 2]), 1e-5), np.maximum(np.abs(q[:, 1]), 1e-5)
    k = np.maximum((h ** n + v ** n) ** (1 / n), 1e-4)
    a, b = (h / k) ** (n - 1), (v / k) ** (n - 1)
    g = np.sqrt((a * np.hypot(q[:, 0] / r[0], q[:, 2] / r[2]) / h) ** 2 + (b / r[1]) ** 2)
    return np.where(k > 0.35, (k - 1) / np.maximum(g, 1.0), -0.65 * min(r)).astype(F32)


def skull(P):
    """The skull sits a little to the far side of the face, as painted."""
    d = dome(mirror(P - np.array([0.0090, 0, 0], F32)), (0, 1.6030, -0.0100), (0.1445, 0.1760, 0.1610), 2.3)
    d = smin(d, ellipsoid(mirror(P - np.array([0.0110, 0, 0], F32)), (0, 1.4860, 0.0120), (0.1060, 0.0930, 0.1300)), 0.075)
    return smin(d, ellipsoid(mirror(P - np.array([0.0040, 0, 0], F32)), (0, 1.4320, 0.0680), (0.0740, 0.0400, 0.0640)), 0.050)


def ears(P):
    """Mirrored place for the ears: the near one sits closer to the face, the far one further out."""
    return mirror(P - np.stack([np.where(P[:, 0] > 0.0120, 0.0155, 0.0110), np.zeros(len(P)), np.zeros(len(P))], 1).astype(F32))


EAR_R, EAR_B = rot(0, -74, -8), np.array([0.1728, 1.5480, 0.0245])


def ear_f(M):
    """Round ears that stand out, with a thick rim round a bowl that looks to the front."""
    e = ellipsoid(M, (0.1660, 1.5440, 0.0010), (0.0225, 0.0630, 0.0500), EAR_R)
    e = smin(e, ellipsoid(M, (0.1530, 1.4950, 0.0080), (0.0190, 0.0230, 0.0220), EAR_R), 0.016)
    e = smax(e, -ellipsoid(M, EAR_B, (0.0190, 0.0370, 0.0255), EAR_R), 0.014)
    return smin(e, ellipsoid(M, (0.1430, 1.5240, 0.0210), (0.0120, 0.0140, 0.0110)), 0.010)


def head_f(P, whole=False):
    M = mirror(P)
    d = skull(P)
    d = smin(d, ellipsoid(M, (0.0800, 1.5080, 0.0890), (0.0460, 0.0400, 0.0460)), 0.042)          # cheeks lifted by the smile
    d = smin(d, ellipsoid(M, (0.0610, 1.6270, 0.1130), (0.0400, 0.0150, 0.0200)), 0.034)          # a soft ridge below the brows
    d = smax(d, -ellipsoid(eyes(P), EYE + [0.0040, 0.001, 0.0390], (0.0325, 0.0430, 0.0265)), 0.030)      # soft eye sockets
    d = smin(d, ellipsoid(M, (0.0660, 1.5340, 0.1270), (0.0340, 0.0110, 0.0140)), 0.018)          # smiling lower lid
    d = smin(d, cone(M, (0, 1.5640, 0.1360), (0, 1.5440, 0.1470), 0.0060, 0.0130), 0.036)        # nose: large, round and soft, it starts below the eyes
    d = smin(d, ellipsoid(M, (0, 1.5230, 0.1530), (0.0400, 0.0265, 0.0290)), 0.030)
    d = smin(d, ellipsoid(M, (0.0300, 1.5170, 0.1410), (0.0150, 0.0130, 0.0145)), 0.018)
    ym, full, c = smile(P[:, 0])
    v, s, front = (P[:, 1] - ym) * c, d, P[:, 2] > 0.04
    a, deep = gape(P[:, 0])
    low = np.hypot((v + a + 0.0140) * 0.55, s + 0.004) - 0.0090 * full + 0.022 * step(0.95, 0.20, full)
    d = smin(d, np.where(front, low, 1), 0.018)                                                    # full lower lip and the shade below it
    for e in (-1, 1):
        d = smax(d, -ellipsoid(P, (MX + e * (MW + 0.0050), 1.4975, 0.1400), (0.0095, 0.0180, 0.0140)), 0.016)     # dimples
    if not whole:
        slot = smax(np.abs(v) - a, -s - deep, 0.003) + 0.030 * step(0.96, 1.06, np.abs(P[:, 0] - MX) / MW)
        d = np.where(front, smax(d, -slot, 0.0036), d)
    return smin(d, ear_f(ears(P)), 0.014)


def head_paint(P, N):
    M = mirror(P)
    c = col(P, SKIN) * (1 + 0.016 * fbm(P, 22, 2, 3)[:, None])
    c = shaded(c, N, 0.95, lerp(np.array([0.90, 0.78, 0.86], F32), np.array([1.00, 0.94, 1.02], F32), step(1.590, 1.690, P[:, 1])[:, None]))      # the crown stays light
    c = mix(c, hexc('dc9468'), 0.55 * step(0.0, -0.7, N[:, 2]))                                        # the back of the head, which the painting does not show, keeps the plain skin
    c = mix(c, hexc('fbcf9c'), 0.62 * step(0.15, 0.90, N @ SUN) * step(1.46, 1.58, P[:, 1]))              # pale forehead and temple in the light
    c = mix(c, hexc('e08a4e'), 0.40 * step(1.50, 1.41, P[:, 1]))                                    # warmer towards the jaw
    c = mix(c, hexc('cc5c46'), 0.74 * step(-0.01, 0.07, P[:, 0]) * gauss(P, (0.095, 1.505, 0.095), (0.055, 0.050, 0.090)))      # the far cheek is pink
    c = mix(c, BLUSH, 0.22 * gauss(P, (-0.100, 1.505, 0.100), (0.036, 0.026, 0.060)))
    c = mix(c, hexc('b8503a'), 0.55 * gauss(P, (0.070, 1.4880, 0.130), (0.034, 0.0320, 0.060)))      # and so is the far corner of the mouth
    c = mix(c, hexc('c4604c'), 0.78 * gauss(P, (0.030, 1.4990, 0.150), (0.052, 0.0170, 0.045)))      # the underside of the nose and the upper lip are pink
    c = mix(c, hexc('fbd6ae'), 0.65 * gauss(P, (-0.022, 1.5330, 0.176), (0.040, 0.012, 0.040)))      # light on the nose and across to the near cheek
    c = mix(c, hexc('c0683a'), np.where(P[:, 0] > 0, 0.10, 0.30) * gauss(M, (0.0310, 1.5900, 0.140), (0.0130, 0.0240, 0.050)))      # shade beside the bridge of the nose
    c = mix(c, hexc('c4703a'), 0.42 * gauss(P, (-0.0330, 1.6010, 0.142), (0.0130, 0.0190, 0.040)))      # and below the inner end of the near brow
    E = ears(P)
    e = ear_f(E)
    inner = step(0.0275, 0.0095, np.linalg.norm(local(E, EAR_B - [0.004, 0.003, 0.006], EAR_R) * np.array([0.8, 0.66, 1.0], F32), axis=1))
    c = mix(c, hexc('e58a55'), 0.60 * step(0.016, 0.006, e) * step(0.140, 0.156, E[:, 0]))
    c = mix(c, hexc('ba3a1c'), 0.90 * inner * step(0.138, 0.150, E[:, 0]))
    c = mix(c, hexc('a83c30'), 0.88 * step(0.020, 0.010, e) * step(0.128, 0.146, E[:, 0]) * (P[:, 0] > 0))              # the far ear is red all over
    under = step(0.0015, 0.0110, skull(P)) * step(1.440, 1.400, P[:, 1])                             # everything the jaw overhangs: the neck lies in its shade
    c = mix(c, hexc('8a3614'), under * (0.55 + 0.35 * step(-0.10, 0.03, P[:, 0])) * (0.35 + 0.65 * step(1.285, 1.365, P[:, 1])))
    c = mix(c, hexc('b4602c'), 0.30 * step(1.390, 1.320, P[:, 1]))                                  # neck
    c = mix(c, hexc('ffdcae'), lerp(0.60, 0.30, step(-0.02, 0.02, P[:, 0])) * gauss(M, (0.064, 1.6085, 0.140), (0.026, 0.0080, 0.05)))       # light on the lid between brow and eye
    ym, full, cs = smile(P[:, 0])
    mx = P[:, 0] - MX
    v, front, u = (P[:, 1] - ym) * cs, step(0.05, 0.08, P[:, 2]), np.abs(mx) / MW
    a = gape(P[:, 0])[0]
    lip = np.abs(v) - a                                                                            # distance from the edge of the lips
    c = mix(c, hexc('f4a468'), 0.55 * front * np.exp(-((v - a - 0.0110) / 0.0085) ** 2) * step(0.95, 0.45, u) * step(0.045, -0.015, mx))      # light above the lips on the near side
    t = -(v + a)
    c = mix(c, hexc('9c3f2c'), 0.74 * front * step(-0.0015, 0.0025, t) * step(0.0340 * full + 0.002, 0.0200 * full, t) * step(1.00, 0.60, u))      # full dusky lower lip
    c = mix(c, hexc('9c4a2c'), 0.75 * front * np.exp(-(np.maximum(lip, 0) / 0.0036) ** 2) * step(MW + 0.004, MW - 0.012, np.abs(mx)))      # soft edge of the lips
    deep = -head_f(P, True)
    c = mix(c, hexc('5a1c12'), front * step(0.0012, 0.0040, deep) * step(0.0022, 0.0002, lip) * step(0.98, 0.72, u))
    c = mix(c, hexc('b8503f'), 0.85 * front * step(0.0050, 0.0080, deep) * step(-0.0026, -0.0040, v) * step(0.62, 0.40, u))      # tongue
    for e, k, h, r, x, y in ((-1, 0.80, 'a83a18', 1.05, 0.0000, 1.4815), (1, 0.62, 'a84a2e', 1.0, 0.0, 1.4950)):
        c = mix(c, hexc(h), k * gauss(P, (MX + e * (MW + 0.0010) + x, y, 0.120), (0.0140 * r, 0.0200 * r, 0.05)))
    return c


# ================================================================ clothes
def oval(P, a, front, back, p, z0=0.0):
    """Distance to a wide body with a flat front: half width a, depth in front and behind, corners p (2 is an ellipse)."""
    x, z = np.abs(P[:, 0]), P[:, 2] - z0
    b = np.where(z > 0, front, back)
    z = np.abs(z)
    r = np.maximum(((x / a) ** p + (z / b) ** p) ** (1 / p), 0.25)
    g = r ** (1 - p) * np.hypot((x / a) ** (p - 1) / a, (z / b) ** (p - 1) / b)
    return (r - 1) / np.maximum(g, 1.0)


Y_ = np.array([0.76, 0.86, 0.96, 1.06, 1.14, 1.20, 1.30])


def torso(P):
    """A broad chest with a flat front, strong round shoulders and a full waist."""
    M = mirror(P)
    y = P[:, 1]
    a, b = np.interp(y, Y_, [0.186, 0.190, 0.197, 0.211, 0.208, 0.188, 0.145]), np.interp(y, Y_, [0.157, 0.162, 0.168, 0.171, 0.164, 0.150, 0.115])
    d = oval(P, a, b, np.interp(y, Y_, [0.142, 0.147, 0.157, 0.165, 0.159, 0.146, 0.115]), 2.6)
    d = smax(d, y - 1.288, 0.100)
    Q = M.copy()
    Q[:, 1] += 0.010 * step(0.0, -0.10, P[:, 0])                                                      # the near shoulder lies a little lower
    d = smin(d, cone(Q, (0.055, 1.308, -0.014), (0.214, 1.242, -0.004), 0.066, 0.076), 0.055)
    return smax(d, 0.74 - y, 0.03)


def neckline(P):
    """Height at which the shirt ends: round the back of the neck, in front down to a round point that lies to the far side; the near side runs aslant, the far side is steep."""
    x = P[:, 0] - 0.016
    a = np.sqrt(x * x + 0.022 ** 2) - 0.022
    v = 1.234 + 0.142 * np.where(x < 0, np.minimum(a / 0.140, 1) ** 1.15, np.minimum(a / 0.085, 1) ** 1.5)
    return lerp(1.372, v, step(-0.020, 0.070, P[:, 2]))


def above(P):
    """Distance above the edge of the collar."""
    e = np.array([0.002, 0, 0], F32)
    g = (neckline(P + e) - neckline(P - e)) / 0.004
    return (P[:, 1] - neckline(P)) / np.sqrt(1 + g * g) * 0.92


def throat_f(P):
    """Neck and the bare patch in the open collar, just under the shirt."""
    d = smin(cone(P, (0, 1.245, -0.012), (0, 1.41, 0.002), 0.1010, 0.0950), smax(torso(P) + 0.0040, -above(P) - 0.018, 0.006), 0.030)
    return smax(d, np.maximum(1.195 - P[:, 1], np.abs(P[:, 0]) - 0.140), 0.010)


SH_A, SH_B = np.array([0.2540, 1.2040, 0.0]), np.array([0.3180, 0.9440, 0.0100])
SH_D = unit(SH_B - SH_A)


def folds(P):
    q = P * np.array([9.0, 22.0, 9.0], F32)
    return 0.0045 * noise(q, 1.0, 5) + 0.0025 * noise(q, 2.1, 9)


def sleeves(P):
    """Mirrored place for the sleeves: the near one hangs closer to the body and its cuff is lower at the outer side, the far cuff is higher at the body."""
    M = mirror(P)
    al = (M - SH_B.astype(F32)) @ SH_D.astype(F32)
    near, low = P[:, 0] < 0, step(-0.16, -0.05, al) * step(0.17, 0.24, M[:, 0])
    M[:, 1] += np.where(near, 0.0180 + 0.195 * (M[:, 0] - 0.318), -0.0130 + 0.140 * (M[:, 0] - 0.318)) * low
    M[:, 0] += np.where(near, 0.012 * step(-0.05, -0.13, al), 0)
    return M


def shirt_f(P):
    d = torso(P)
    M = sleeves(P)
    al = (M - SH_B.astype(F32)) @ SH_D.astype(F32)
    sl = smin(cone(M, SH_A, SH_B + SH_D * 0.03, 0.0840, 0.0970), ellipsoid(M, 0.52 * SH_A + 0.48 * SH_B + [0.000, 0, 0.004], (0.1090, 0.1300, 0.0990)), 0.030)      # a full, loose sleeve
    d = smin(d, sl, 0.040) + folds(P) * step(1.36, 1.28, P[:, 1])
    d = smax(d, np.where(M[:, 0] > 0.20, al, -1), 0.008)                                            # sleeve end
    d = smax(d, -cone(M, SH_B - SH_D * 0.02, SH_B + SH_D * 0.08, 0.0790, 0.0830), 0.006)
    q = M - SH_B.astype(F32)
    d = smin(d, rounded(np.linalg.norm(q - np.outer(al, SH_D.astype(F32)), axis=1) - 0.0850 - 0.0030 * noise(P, 22.0, 31) + np.where(P[:, 0] < 0, 0.200, 0.090) * (al + 0.0320), al + 0.0320, 0.0275, 0.0450, 0.0260), 0.004)      # one broad, soft rolled cuff, a little narrower at its open end
    d = smin(d, cone(M, (0, 1.235, -0.012), (0, 1.376, -0.006), 0.130, 0.107), 0.034)               # the shirt rises to the collar
    up = above(P)
    s = d
    d = smax(d, up, 0.006)                                                                            # cut out along the neckline
    d = smin(d, smax(np.hypot(up + 0.004, s + 0.002) - 0.0060 - 0.0030 * noise(P * 34, 1.0, 13), np.abs(M[:, 0]) - 0.16, 0.01), 0.010)      # crumpled cloth round the opening
    return smax(d, 0.80 - P[:, 1], 0.01)


def shirt_paint(P, N):
    M = mirror(P)
    c = col(P, SHIRT) * (1 + 0.030 * fbm(P, 16, 3, 11)[:, None])
    c = mix(c, hexc('efd3ac'), 0.45 * step(0.45, 0.95, N @ SUN))
    far = step(0.16, 0.26, P[:, 0])
    c = shaded(c, N, 0.92, lerp(np.array([0.60, 0.48, 0.38], F32), np.array([0.70, 0.68, 0.72], F32), far[:, None]), -0.25, 0.85)
    c = mix(c, hexc('ecd9c4'), 0.55 * step(-0.55, -0.92, N[:, 0]) * step(-0.21, -0.26, P[:, 0]))
    c = mix(c, hexc('c9b095'), 0.60 * far * step(0.10, 0.75, N[:, 0]))
    c = mix(c, c * np.array([0.72, 0.74, 0.86], F32), step(0.02, 0.20, P[:, 0]))                                              # the far side of the body lies in the shade
    c = mix(c, hexc('8d6340'), 0.62 * step(-0.10, -0.16, P[:, 0]) * step(-0.262, -0.225, P[:, 0]) * step(1.215, 1.120, P[:, 1]))      # the shirt beside the bib lies in the shade of the arm
    c = mix(c, hexc('8a5a34'), 0.42 * gauss(P, (0.02, 1.225, 0.160), (0.150, 0.060, 0.120)))           # shade of the chin
    c = mix(c, hexc('3c2210'), 0.80 * step(0.996, 0.972, P[:, 1]) * step(0.165, 0.185, np.abs(P[:, 0])))      # the gap between cuff and bib
    al = (sleeves(P) - SH_B.astype(F32)) @ SH_D.astype(F32)
    out_ = step(0.215, 0.235, M[:, 0])
    c = mix(c, mix(col(P, hexc('8f6a45')), hexc('84705c'), far), 0.50 * np.exp(-((al + 0.0810) / 0.0065) ** 2) * out_)                    # the line above the cuff
    c = mix(c, hexc('e2c6a0'), 0.30 * step(-0.074, -0.062, al) * out_ * step(0.1, 0.6, N @ SUN))
    band = step(0.018, 0.010, np.abs(above(P))) * step(0.18, 0.16, M[:, 0]) * step(1.19, 1.21, P[:, 1])
    c = mix(c, hexc('b08a62'), 0.45 * step(0.25, -0.75, noise(P * np.array([30, 26, 30], F32), 1.0, 17)) * step(1.17, 1.21, P[:, 1]) * step(0.17, 0.12, M[:, 0]) * (P[:, 2] > 0))      # creases on the chest
    return mix(c, hexc('c9a078'), 0.22 * band)


def hips_f(P):
    M = mirror(P)
    d = ellipsoid(M, (0, 0.765, 0.002), (0.186, 0.135, 0.150))
    M[:, 0] += lerp(0.0100, -0.0030, step(-0.02, 0.02, P[:, 0])) * step(0.62, 0.48, P[:, 1]) * step(0.23, 0.29, P[:, 1])
    d = smin(d, cone(M, (0.104, 0.715, 0.0), (0.140, 0.44, 0.006), 0.107, 0.112), 0.035)
    wide = 0.008 * step(-0.03, 0.05, P[:, 0]) * step(0.50, 0.38, P[:, 1])                            # the painted far leg is the wider one
    d = smin(d, cone(M, (0.140, 0.44, 0.006), (0.1440, 0.250, -0.0100), 0.112, 0.1140) - wide, 0.02)
    d = d + 0.0060 * noise(P * np.array([10, 24, 10], F32), 1.0, 21) * step(0.62, 0.40, P[:, 1])
    return smax(d, lerp(0.250, 0.258, step(-0.02, 0.02, P[:, 0])) - P[:, 1], 0.024)


def hips_paint(P, N):
    c = col(P, TROUSER) * (1 + 0.08 * fbm(P, 18, 3, 23)[:, None])
    c = mix(c, hexc('332a1d'), 0.60 * step(0.0, 0.9, N @ unit([0.5, 0.3, 0.8]).astype(F32)))
    return mix(c, hexc('120b07'), 0.5 * step(0.275, 0.258, P[:, 1]))


TOE = rot(0, 16, 0)
FS = 1.15                         # the painted boots are large


def foot(P):
    M = mirror(P)
    return local(M, (0.1430, 0, -0.004), TOE) / np.array([FS, 1.04, FS], F32)


def boot_q(q):
    d = cone(q, (0.004, 0.250, -0.010), (0.002, 0.105, -0.006), 0.0960, 0.0850)
    d = smin(d, ellipsoid(q, (0.003, 0.070, 0.068), (0.0770, 0.0670, 0.1160)), 0.042)
    d = smin(d, ellipsoid(q, (0.004, 0.055, 0.126), (0.0800, 0.0625, 0.0750)), 0.030)
    d = smin(d, ellipsoid(q, (0, 0.054, -0.034), (0.0700, 0.0720, 0.0640)), 0.03)
    w = np.sin((q[:, 1] - 0.150 + 0.25 * q[:, 2]) * 105) * step(0.130, 0.150, q[:, 1]) * step(0.215, 0.190, q[:, 1])      # soft creases above the instep
    d = d + 0.0022 * w * step(0.0, 0.05, q[:, 2])
    return smax(d, 0.006 - q[:, 1], 0.014)


def boot_f(P):
    """The near shaft is slim and stands further out, the far one is broad, as painted."""
    q = foot(P)
    t, near = step(0.095, 0.165, q[:, 1]), P[:, 0] < 0
    q[:, 0] = (q[:, 0] - np.where(near, 0.0110, 0.0140) * t) / np.where(near, 1 - 0.10 * t, 1.0)
    return boot_q(q)


def boot_paint(P, N):
    q = foot(P)
    c = col(P, BOOT) * (1 + 0.10 * fbm(P, 20, 3, 31)[:, None])
    c = mix(c, hexc('5a4038'), 0.62 * step(0.25, 0.95, N[:, 1]) * step(0.05, 0.12, q[:, 2]))
    c = mix(c, hexc('3f1f12'), 0.50 * step(0.2, 0.9, N[:, 2]) * step(0.16, 0.12, q[:, 1]))
    c = mix(c, hexc('0f0603'), 0.70 * step(0.040, 0.008, q[:, 1]))
    seam = np.abs(q[:, 2] - 0.082 - 0.20 * (q[:, 1] - 0.08))
    return mix(c, hexc('0f0603'), 0.60 * step(0.0045, 0.0015, seam) * step(0.045, 0.060, q[:, 1]))


def sole_f(P):
    q = foot(P)
    f2 = np.stack([q[:, 0], np.zeros(len(q), F32), q[:, 2]], 1)
    w = ellipsoid(f2, (0.004, 0, 0.126), (0.0585, 1.0, 0.0560))
    w = smin(w, ellipsoid(f2, (0.003, 0, 0.060), (0.0530, 1.0, 0.0860)), 0.03)
    w = smin(w, ellipsoid(f2, (0, 0, -0.034), (0.0490, 1.0, 0.0460)), 0.03)
    return smax(w, np.abs(q[:, 1] - 0.0070) - 0.0070, 0.005)


# ---- apron
def env(P):
    """Body envelope the apron lies on."""
    M = mirror(P)
    S = M / np.array([1.34, 1.0, 1.0], F32)
    sk = tube(S, [(0, 0.850, 0.014), (0, 0.540, 0.032), (0, 0.42, 0.034)], [0.1450, 0.1930, 0.2030], 0.03)
    sk = sk - 0.030 * np.exp(-((P[:, 1] - 0.735) / 0.078) ** 2) * step(-0.12, -0.22, P[:, 0])            # fuller at the near hip
    sk = smax(sk, P[:, 1] - 0.905, 0.05)
    return smin(torso(P), sk, 0.025)


BIB_T = 1.191


def bib_half(P):
    """Half width of the bib, traced from the painting: narrow beside the lit sleeve, then a quick sweep out to the belt; the far half reaches round the chest."""
    y = P[:, 1]
    lit = np.interp(y, [0.80, 0.84, 0.88, 0.92, 0.965, 1.006, 1.032, 1.055, 1.08, 1.12, 1.16, BIB_T], [0.40, 0.320, 0.276, 0.244, 0.211, 0.180, 0.159, 0.150, 0.150, 0.154, 0.161, 0.163])
    far = np.interp(y, [0.80, 0.84, 0.88, 0.92, 0.96, 1.00, 1.04, 1.08, 1.12, 1.16, BIB_T], [0.40, 0.335, 0.295, 0.268, 0.252, 0.242, 0.234, 0.227, 0.219, 0.209, 0.196])
    return lerp(lit, far, step(-0.05, 0.05, P[:, 0]))


def apron_region(P):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    side = (x - bib_half(P)) * 0.85
    front = (-0.055 - 0.05 * step(0.85, 0.45, y)) - z
    low = (0.453 - 0.016 * np.cos(np.clip(P[:, 0] / 0.29, -1, 1) * np.pi / 2)) - y
    return smax(smax(side, front, 0.02), smax(low, y - BIB_T, 0.02), 0.024)


def apron_f(P):
    e = env(P) + 0.0045 * noise(P * np.array([13, 4, 13], F32), 1.0, 41) * step(0.95, 0.60, P[:, 1])
    inner = 0.0080 - 0.0160 * step(0.735, 0.800, P[:, 1])                                             # lies on the shirt, hangs free below the belt
    return smax(smax(e - lerp(0.0240, 0.0190, step(0.70, 0.80, P[:, 1])), inner - e, 0.007), apron_region(P), 0.010)


def on_apron(x, y, lift=0.025):
    """Point on the apron front at x, y."""
    z = np.linspace(0.02, 0.36, 681).astype(F32)
    d = env(np.stack([np.full(681, x, F32), np.full(681, y, F32), z], 1)) - lift
    return np.array([x, y, z[np.flatnonzero(d < 0)[-1]]])


def at_side(az, y, lift=0.025):
    """Point on the apron at azimuth az (degrees from the front towards +x) and the direction that leaves it there."""
    o, u = np.array([0, y, 0.03]), np.array([np.sin(np.radians(az)), 0, np.cos(np.radians(az))])
    s = np.linspace(0.05, 0.42, 741)
    d = env((o + s[:, None] * u).astype(F32)) - lift
    return o + s[np.flatnonzero(d < 0)[-1]] * u, u


TX = -0.066                      # middle of the big tongs
PX, PY, PW, PH = -0.1040, 0.6640, 0.0850, 0.1350      # the pocket: middle, half width, half height
PAZ = -20.0
POCKET_C = on_apron(PX, PY, 0.024)
POCKET_R = rot(0, PAZ, 0)


def pocket_q(P):
    return local(P, POCKET_C, POCKET_R)


def rounded(x, y, hw, hh, r):
    dx, dy = np.abs(x) - (hw - r), np.abs(y) - (hh - r)
    return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r


LEAF_C, LEAF_U = at_side(-62, 0.6320, 0.036)


def apron_paint(P, N):
    r = apron_region(P)
    y = P[:, 1]
    c = col(P, LEATHER) * (1 + 0.13 * fbm(P, 9, 3, 43)[:, None] + 0.05 * fbm(P, 60, 2, 44)[:, None])
    c = mix(c, LEATHER_L, 0.62 * step(0.98, 1.20, y))
    c = mix(c, hexc('5e2e15'), 0.50 * step(0.00, -0.17, P[:, 0]) * step(0.94, 1.04, y))                # the lit side of the bib
    c = mix(c, hexc('532c13'), 0.70 * step(0.56, 0.45, y))                                            # the skirt is lighter towards the hem
    c = shaded(c, N, 0.55, (0.62, 0.52, 0.48))
    c = mix(c, LEATHER_D, 0.12 * step(0.08, 0.26, P[:, 0]) * step(0.86, 0.76, y))
    c = mix(c, LEATHER_D, 0.85 * gauss(P * [1, 1, 0], (TX, 0.940, 0), (0.048, 0.085, 1)))               # dark behind the tools
    c = mix(c, LEATHER_D, 0.60 * gauss(P * [1, 1, 0], (0.060, 0.900, 0), (0.090, 0.060, 1)))
    c = mix(c, LEATHER_D, 0.45 * step(-0.10, -0.20, P[:, 0]) * step(1.02, 0.92, y))
    c = mix(c, hexc('0e0402'), 0.65 * gauss(P * [1, 1, 0], (PX + 0.010, PY - PH - 0.012, 0), (0.105, 0.036, 1)))      # shade below the pocket
    c = mix(c, hexc('0e0402'), 0.55 * gauss(P * [1, 1, 0], (0.128, 0.690, 0), (0.075, 0.130, 1)))
    c = mix(c, hexc('6e3c1e'), 0.45 * step(-0.011, -0.002, r))
    s = P[:, 0] + y
    st = step(0.0030, 0.0014, np.abs(r + 0.0195)) * dash(np.where(np.abs(N[:, 0]) > 0.85, y, s), 0.0150, 0.55)
    return mix(c, hexc('7a4a26'), 0.18 * st)


# ---- the pocket band across the waist
def band_top(x):
    """Upper edge of the band: it rises to the lit side, as painted."""
    return np.interp(x, [-0.32, -0.23, -0.15, -0.06, 0.02, 0.13, 0.22, 0.32], [0.905, 0.897, 0.874, 0.851, 0.844, 0.843, 0.850, 0.856])


def band_f(P):
    """The apron folded over at the waist: open at the top where the tools stand, running out into the skirt below; behind it is only a narrow strap."""
    e, z = env(P), P[:, 2]
    f = step(-0.105, -0.045, z)
    top, low = lerp(0.834, band_top(P[:, 0]), f), lerp(0.796, 0.700, f)
    base = 0.0110 + 0.0115 * f
    thick = lerp(0.0100, 0.0185 * step(0.690, 0.840, P[:, 1]) + 0.0010, f)
    side = step(0.090, 0.185, np.abs(P[:, 0])) * f                                                  # room for the tools in front, close to the body at the sides
    base, thick = base * (1 - 0.45 * side), thick * (1 - 0.40 * side)
    return smax(smax(e - base - thick, base - 0.0030 - e, 0.005), smax(P[:, 1] - top, low - P[:, 1], 0.010), 0.008)


def band_paint(P, N):
    f = step(-0.105, -0.045, P[:, 2])
    v = lerp(0.834, band_top(P[:, 0]), f) - P[:, 1]
    c = col(P, hexc('351507')) * (1 + 0.12 * fbm(P, 12, 3, 51)[:, None])
    near = step(0.09, -0.02, P[:, 0])
    c = mix(c, hexc('6e3716'), (0.12 + 0.43 * near) * step(0.013, 0.003, v))
    c = mix(c, LEATHER, step(0.055, 0.130, v) * f)
    c = shaded(c, N, 0.60, (0.62, 0.52, 0.48))
    c = mix(c, LEATHER_D, 0.55 * step(0.06, 0.22, P[:, 0]) * f)
    s = np.arctan2(P[:, 0], P[:, 2])
    return mix(c, hexc('9a6838'), (0.08 + 0.27 * near) * step(0.0028, 0.0013, np.abs(v - 0.0175)) * dash(s, 0.062, 0.55))


def leather_f(P):
    """Apron and band are one piece: the band runs out into the skirt without an edge."""
    return smin(apron_f(P), band_f(P), 0.010 * step(0.870, 0.800, P[:, 1]) + 0.002)


def leather_paint(P, N):
    f = step(-0.105, -0.045, P[:, 2])
    on = step(-0.0010, 0.0010, lerp(0.834, band_top(P[:, 0]), f) - P[:, 1]) * lerp(1.0, step(0.735, 0.790, P[:, 1]), f)
    return mix(apron_paint(P, N), band_paint(P, N), on)


def strap_x(P):
    y, z = P[:, 1], P[:, 2]
    far = step(-0.02, 0.02, P[:, 0])
    f = lerp(np.interp(y, [1.16, 1.19, 1.25, 1.30], [0.141, 0.146, 0.163, 0.182]), np.interp(y, [1.16, 1.19, 1.25, 1.30], [0.154, 0.152, 0.152, 0.153]), far)
    b = lerp(0.182, 0.153, far) - lerp(0.220, 0.191, far) * step(1.340, 0.90, y)
    return np.where(z > 0.0, f, b) - 0.024 * (1 - far) * step(0.012, -0.040, z)


def back_straps(P):
    """Distance in width to the nearer of the two straps, which cross on the back."""
    y = P[:, 1]
    k = step(1.340, 0.90, y)
    return np.minimum(np.abs(P[:, 0] - (0.153 - 0.191 * k)), np.abs(P[:, 0] + (0.182 - 0.220 * k) - 0.024 * step(0.012, -0.040, P[:, 2])))


BUCKLE = {-1: on_apron(-0.1420, 1.158, 0.0400), 1: on_apron(0.160, 1.158, 0.0380)}


def straps_f(P):
    M = mirror(P)
    s = torso(P)
    x = np.abs(M[:, 0] - strap_x(P))
    x = np.where(P[:, 2] > 0, x, back_straps(P))
    r = smax(x - lerp(np.interp(P[:, 1], [1.21, 1.30], [0.0275, 0.0220]), np.interp(P[:, 1], [1.16, 1.21, 1.30], [0.0290, 0.0335, 0.0385]), step(-0.06, 0.02, P[:, 2])), np.where(P[:, 2] > 0, 1.128, 0.825) - P[:, 1], 0.014)
    return smax(np.abs(s - (0.0110 + 0.0165 * step(1.250, 1.185, P[:, 1]) * (P[:, 2] > 0))) - 0.0078, r * 0.85, 0.007)


def straps_paint(P, N):
    x = np.where(P[:, 2] > 0, np.abs(np.abs(P[:, 0]) - strap_x(P)), back_straps(P))
    c = col(P, hexc('5a2912')) * (1 + 0.10 * fbm(P, 14, 3, 57)[:, None])
    c = mix(c, hexc('873b19'), 0.75 * step(0.02, -0.06, P[:, 0]) * step(-0.02, 0.03, P[:, 2]))          # the strap in the light is orange
    c = mix(c, hexc('36211b'), 0.75 * step(0.02, 0.10, P[:, 0]) * step(0.006, -0.012, P[:, 0] - strap_x(P)) * step(1.165, 1.215, P[:, 1]))      # deep shade beside the neck
    b = local(P, BUCKLE[-1], rot(-8, -18, 0))
    c = mix(c, hexc('3a1c0e'), 0.85 * step(0.003, -0.003, rounded(b[:, 0], b[:, 1], 0.0165, 0.0200, 0.006)) * step(0.04, 0.02, np.abs(b[:, 2])))      # dark inside the buckle
    c = mix(c, hexc('c67c48'), 0.40 * step(0.0, -0.05, P[:, 0]) * step(1.200, 1.330, P[:, 1]))
    c = mix(c, c * 0.80, step(0.02, 0.10, P[:, 0]))
    return mix(c, hexc('4a2210'), 0.40 * step(0.017, 0.025, x))


def buckles_f(P):
    """A square buckle on the near strap and the flat end of the far one."""
    q = local(P, BUCKLE[-1], rot(-8, -18, 0))
    d = np.hypot(rounded(q[:, 0], q[:, 1], 0.0175, 0.0210, 0.0080), q[:, 2]) - 0.0068
    d = smin(d, cone(q, (0.000, 0.019, 0.002), (0.000, -0.012, 0.005), 0.0042, 0.0036), 0.003)
    q = local(P, on_apron(0.149, 1.172, 0.0385), rot(-10, 20, 0))
    return np.minimum(d, smax(rounded(q[:, 0], q[:, 1], 0.0140, 0.0500, 0.0090), np.abs(q[:, 2]) - 0.0050, 0.004))


def buckles_paint(P, N):
    c = col(P, hexc('84603e')) * (1 + 0.05 * fbm(P, 40, 2, 71)[:, None])                              # dull bronze
    c = mix(c, hexc('c29a70'), 0.6 * step(0.2, 0.9, N @ SUN))
    return mix(c, hexc('7c4022'), step(0.0, 0.05, P[:, 0]))                                       # the far one lies in the shade


# ---- the pocket with a rolled top
LIP = [on_apron(x, y, l) for x, y, l in ((-0.1905, 0.7362, 0.034), (-0.1895, 0.7790, 0.052), (-0.1660, 0.7995, 0.066), (-0.1227, 0.8000, 0.071), (-0.0550, 0.7970, 0.067), (0.0200, 0.7965, 0.044))]


def lip_f(P):
    """The broad tan edge of the pocket; its near end hangs over the corner."""
    k = np.array([1, 1, 1.7])                                                                     # flat, not round
    return 0.75 * tube((((P - POCKET_C) @ POCKET_R) * k).astype(F32), [((p - POCKET_C) @ POCKET_R) * k for p in LIP], [0.0092, 0.0128, 0.0130, 0.0122, 0.0114, 0.0085], 0.008)


def pocket_f(P):
    q, e = pocket_q(P), env(P)
    r = rounded(q[:, 0], q[:, 1], PW, PH, 0.036)
    full = 0.0480 + 0.0130 * np.cos(np.clip((q[:, 1] + 0.030) / 0.115, -1, 1) * np.pi / 2)
    d = smax(smax(e - full, 0.010 - e, 0.010), r, 0.026)
    return d


def pocket_paint(P, N):
    q = pocket_q(P)
    c = col(P, TAN) * (1 + 0.10 * fbm(P, 12, 3, 61)[:, None])
    c = mix(c, hexc('702f12'), 0.60 * step(0.05, -0.08, q[:, 0]) * step(-0.09, 0.06, q[:, 1]))
    c = mix(c, hexc('2a1005'), 0.55 * step(-0.060, -0.120, q[:, 1]))
    c = mix(c, hexc('260e05'), 0.55 * step(PH - 0.034, PH - 0.016, q[:, 1]))                         # shade under the roll
    r = rounded(q[:, 0], q[:, 1], PW, PH, 0.036)
    c = mix(c, hexc('7a4a22'), 0.12 * step(0.0028, 0.0013, np.abs(r + 0.0150)) * dash(q[:, 0] + q[:, 1], 0.0150, 0.55))
    return c


def lip_paint(P, N):
    q = pocket_q(P)
    c = mix(col(P, hexc('8a5430')), hexc('6a3318'), step(-0.03, 0.10, q[:, 0])) * (1 + 0.06 * fbm(P, 24, 3, 63)[:, None])
    c = mix(c, hexc('b5743f'), 0.55 * step(0.2, 0.9, N[:, 1]) * step(0.10, -0.06, q[:, 0]))
    return mix(c, hexc('4a200c'), 0.55 * step(-0.1, -0.8, N[:, 1]))


STUDS = [POCKET_C + POCKET_R @ np.array([(x - PX) / 0.94, y - PY, 0.040]) for x, y in ((-0.136, 0.7500), (-0.0753, 0.7510))]


def studs_f(P):
    d = None
    for a in STUDS:
        z = np.linspace(-0.09, 0.05, 561)
        ln = a + z[:, None] * (POCKET_R @ np.array([0, 0, 1.0]))
        k = ln[np.flatnonzero(pocket_f(ln.astype(F32)) < 0.001)[-1]]
        e = ellipsoid(P, k, (0.0100, 0.0115, 0.0050), POCKET_R) if a is STUDS[1] else smax(ring(P, k, POCKET_R[:, 2], 0.0195, 0.0062, 1.0), -box(P, k + POCKET_R @ np.array([-0.021, 0.004, 0]), (0.018, 0.018, 0.02), 0.002, POCKET_R), 0.003)      # an open leather loop and a button
        d = e if d is None else np.minimum(d, e)
    return d


# ---- hand tools in the band
def chain(P, pts, r, k=0.004):
    return tube(P, pts, r if np.ndim(r) else [r] * len(pts), k)


def _pts(C, lift):
    return [on_apron(x, y, l) for (x, y), l in zip(C, lift)]


TONG = smooth_line(_pts([(-0.1100, 0.8014), (-0.1035, 0.8907), (-0.0830, 0.9700), (-0.0725, 1.0105), (-0.0540, 1.0265), (-0.0370, 1.0040), (-0.0315, 0.9530), (-0.0450, 0.8808), (-0.0500, 0.8035)], [0.033, 0.036, 0.040, 0.043, 0.044, 0.043, 0.040, 0.036, 0.033]), 33)
HOOK = smooth_line(_pts([(0.036, 0.790), (0.046, 0.852), (0.060, 0.903), (0.083, 0.930), (0.110, 0.936), (0.128, 0.918), (0.134, 0.890)], [0.033, 0.036, 0.040, 0.043, 0.045, 0.045, 0.045]), 21)
ROD = smooth_line(_pts([(-0.0157, 0.8206), (-0.0079, 0.8834), (0.0092, 0.9120), (0.0273, 0.9168), (0.0399, 0.9006), (0.0358, 0.8717)], [0.034, 0.036, 0.039, 0.040, 0.039, 0.034]), 15)
PIV = on_apron(0.1309, 0.6322, 0.046)


def tools_f(P):
    d = chain(P, TONG, 0.0135)
    d = np.minimum(d, chain(P, HOOK, np.interp(np.linspace(0, 1, 21), [0, 0.8, 1], [0.0140, 0.0150, 0.0105])))
    d = np.minimum(d, chain(P, ROD, np.full(15, 0.0088)))
    # long pliers that hang in front of the skirt: the arms run almost side by side to a flat joint, two short jaws below it
    for C, tip in (([(0.0610, 0.8444), (0.0645, 0.8212), (0.0763, 0.7507), (0.0889, 0.6858), (0.1041, 0.6365)], [(0.1099, 0.6097), (0.1124, 0.5654)]), ([(0.1694, 0.8218), (0.1654, 0.7863), (0.1608, 0.7289), (0.1591, 0.6776), (0.1583, 0.6302)], [(0.1594, 0.6037), (0.1637, 0.5590)])):
        g = chain(P, smooth_line(_pts(C, (0.050, 0.051, 0.051, 0.051, 0.052)), 17), np.interp(np.linspace(0, 1, 17), [0, 0.5, 1], [0.0135, 0.0142, 0.0150]))
        jaw = chain(P, [on_apron(*C[-1], 0.052)] + [on_apron(x, y, 0.051) for x, y in tip], [0.0160, 0.0170, 0.0125])
        d = np.minimum(d, smin(g, jaw, 0.006))
    a, b = on_apron(0.1041, 0.6440, 0.048), on_apron(0.1583, 0.6400, 0.048)
    return smin(d, np.minimum(cone(P, a, b, 0.0165, 0.0165), cone(P, a - [0, 0.028, 0], b - [0, 0.028, 0], 0.0150, 0.0150)), 0.010)


def steel_paint(P, N):
    c = col(P, STEEL) * (1 + 0.06 * fbm(P, 40, 2, 71)[:, None])
    sun = N @ SUN
    c = mix(c, hexc('a9a294'), 0.42 * step(0.50, 0.98, sun))
    c = mix(c, hexc('c4bbab'), 0.60 * step(1.000, 1.045, P[:, 1]))
    c = mix(c, hexc('7f8a8c'), 0.45 * step(0.02, 0.06, P[:, 0]) * step(0.930, 0.965, P[:, 1]))
    c = mix(c, hexc('2c190f'), 0.75 * step(0.925, 0.860, P[:, 1]) * step(0.0595, 0.0560, P[:, 0]))      # they darken where they go down behind the leather
    left = step(0.0560, 0.0590, P[:, 0]) * step(0.128, 0.118, P[:, 0]) * step(0.862, 0.856, P[:, 1])
    c = mix(c, hexc('5a4030'), 0.55 * left * step(0.625, 0.660, P[:, 1]))                             # the near arm of the pliers is brown, its end orange
    c = mix(c, hexc('b05a26'), 0.90 * left * step(0.816, 0.824, P[:, 1]))
    c = mix(c, hexc('a39c8c'), 0.40 * step(0.05, 0.06, P[:, 0]) * step(0.622, 0.604, P[:, 1]))          # light tips
    c = mix(c, hexc('241510'), 0.70 * gauss(P * [1, 1, 0], (0.1320, 0.6280, 0), (0.017, 0.034, 1)))       # dark joint
    return mix(c, hexc('171413'), 0.62 * step(0.15, -0.6, sun))


LEAF_N = unit([-0.62, 0.10, 0.78])                                                                # the leaf shows its face to the front
LEAF_R = np.stack([unit(np.cross([0, 1.0, 0], LEAF_N)), unit(np.cross(LEAF_N, np.cross([0, 1.0, 0], LEAF_N))), LEAF_N], 1)


def leaf_f(P):
    """A broad leaf on a stalk that hangs from the band."""
    q = local(P, LEAF_C, LEAF_R)
    w = 0.052 * np.sqrt(np.clip(1 - ((q[:, 1] - 0.004) / 0.068) ** 2, 0, 1)) * (1 - 0.22 * step(0.0, -0.07, q[:, 1]))
    d = ellipsoid(q, (0, 0, 0.004), (0.0400, 0.0560, 0.0180))
    d = smin(d, cone(q, (0, -0.036, 0.002), (0.003, -0.066, -0.004), 0.020, 0.004), 0.016)
    d = d + 0.0020 * np.exp(-(q[:, 0] / 0.0035) ** 2) * step(0, 0.01, w)
    top = at_side(-66, 0.735, 0.030)[0]
    return smin(d, tube(P, [LEAF_C + [0, 0.050, 0.0], 0.5 * (LEAF_C + top) + 0.006 * LEAF_U + [0, 0.02, 0], top], [0.0065, 0.0048, 0.0040], 0.003), 0.008)


def leaf_paint(P, N):
    q = local(P, LEAF_C, LEAF_R)
    c = mix(col(P, hexc('1b2804')), hexc('48540a'), step(-0.05, 0.05, q[:, 1] - 0.5 * q[:, 0]))
    c = mix(c, hexc('7a8420'), 0.22 * np.exp(-(q[:, 0] / 0.0030) ** 2) * step(-0.08, -0.05, q[:, 1]))
    c = mix(c, hexc('2b1c0a'), 0.85 * step(0.060, 0.075, q[:, 1]))                                    # the stalk
    return c * (1 + 0.05 * fbm(P, 30, 2, 81)[:, None])


# ================================================================ arms, hands, hammer
def arm_f(P, s):
    q, k = P * np.array([s, 1, 1], F32), 0.0110 if s > 0 else 0.0040                                          # the painted right forearm is the thinner one
    d = cone(q, (0.2920, 1.050, 0.006), (0.3160, 0.975, 0.008), 0.0460, 0.0660 - k)
    d = smin(d, cone(q, (0.3160, 0.975, 0.008), (0.3130, 0.830, 0.0150), 0.0680 - k, 0.0580 - k), 0.02)
    return smin(d, ellipsoid(q, (0.3190, 0.925, 0.011), (0.0710 - k, 0.070, 0.0690 - k)), 0.03)


HD = unit([0.60, 0.12, -0.80])    # handle direction out of the right hand: to the side and back, as painted
HV = unit(np.array([0, 1.0, 0]) - HD * HD[1])      # up, towards the forearm
HT = -HD                          # the thumb points forward, away from the hammer
HK = np.cross(HV, HT)             # towards the knuckles, away from the body
HRAD = 0.0465                     # the painted handle is as thick as a wrist
HLOW = unit(HD + 0.190 * HV)      # below the hand it hangs a little deeper, as painted
GS = 1.06


def grip_f(P):
    """Right hand closed round the thick handle, back of the hand away from the body, thumb forward."""
    q = (SOCK + (P - SOCK) / GS).astype(F32)
    g = HRAD / GS + 0.0120

    def at(a, b, d):
        return SOCK + HT * a + HV * b + HK * d

    def wrap(o, ang, r=g):
        return at(o, r * np.sin(np.radians(ang)), r * np.cos(np.radians(ang)))
    d = box(q, at(0.0, g + 0.004, 0.012), (0.062, 0.026, 0.031), 0.025, np.stack([HT, HV, HK], 1))
    d = smin(d, cone(q, (0.3130, 0.840, 0.014), at(0.0, g + 0.012, 0.004), 0.0350, 0.0390), 0.03)
    for o, rr in [(0.0530, 0.0190), (0.0180, 0.0205), (-0.0180, 0.0200), (-0.0530, 0.0180)]:
        f = tube(q, [wrap(o, 52), wrap(o, 12), wrap(o, -32), wrap(o, -78), wrap(o, -125), wrap(o, -165, g - 0.003)], [rr * 1.05, rr * 1.04, rr, rr, rr * 0.96, rr * 0.88], 0.010)
        d = smin(d, f, 0.0150)                                                                       # the fingers are hardly parted, as painted
    th = tube(q, [at(0.014, g + 0.018, -0.006), at(0.016, g * 0.70, -g + 0.006), at(0.010, -g * 0.26, -g - 0.002)], [0.0225, 0.0195, 0.0170], 0.012)
    return smin(d, th, 0.010) * GS


FC, FSC, FR = np.array([0.3127, 0.7140, 0.0200]), 1.48, rot(0, -66, 0)


THUMB_GAP = (FC + FR @ (np.array([0.004, -0.054, 0.0420]) * FSC)) * [-1, 1, 1]


def open_f(P):
    """Left hand: loosely closed, its back to the front; the thumb hangs apart from the fingers at the body's side, as painted."""
    c = np.array([0.3127, 0.800, 0.020])
    q = P * np.array([-1, 1, 1], F32)
    q = (c + ((q - FC) @ FR) / FSC).astype(F32)
    d = cone(q, c + [0, 0.085, 0.002], c + [0, 0.034, 0.002], 0.0350, 0.0310)
    f = None
    for z, L, rr in [(-0.0310, 0.068, 0.0152), (-0.0130, 0.084, 0.0162), (0.0060, 0.097, 0.0164), (0.0225, 0.100, 0.0154)]:
        a = c + [0.004, -0.020, z]
        t = tube(q, [c + [-0.001, 0.050, z * 0.30 + 0.002], a, a + [0.006, -L * 0.42, 0.001], a + [-0.014, -L * 0.72, 0.001], a + [-0.040, -L * 0.66, 0.0]], [0.0215, rr * 1.10, rr, rr * 0.97, rr * 0.90], 0.010)      # from the wrist over the knuckle to the curled tip
        f = t if f is None else smin(f, t, 0.011)                                                  # the fingers are hardly parted
    d = smin(d, f, 0.016)
    th = tube(q, [c + [0.000, 0.004, 0.022], c + [-0.002, -0.022, 0.0460], c + [-0.006, -0.052, 0.0590], c + [-0.012, -0.080, 0.0540], c + [-0.017, -0.096, 0.0420]], [0.0170, 0.0145, 0.0130, 0.0122, 0.0112], 0.010)
    d = smin(d, ellipsoid(q, c + [-0.016, -0.054, 0.034], (0.0130, 0.0340, 0.0260)), 0.006)                # the palm behind the gap
    return smin(d, th, 0.009) * FSC


def hand_r(P):
    return smin(arm_f(P, 1), grip_f(P), 0.02)


def hand_l(P):
    return smin(arm_f(P, -1), open_f(P), 0.02)


def arm_paint(P, N):
    c = col(P, hexc('dc8450')) * (1 + 0.02 * fbm(P, 20, 2, 91)[:, None])
    c = mix(c, hexc('f0b87e'), 0.60 * step(0.45, 0.98, N @ SUN))
    c = shaded(c, N, 1.0, (0.86, 0.68, 0.66), -0.45, 0.60)
    c = mix(c, hexc('b05432'), 0.55 * step(0.82, 0.68, P[:, 1]))
    c = mix(c, hexc('5a1c0a'), 0.85 * gauss(P, THUMB_GAP, (0.022, 0.034, 0.030)))                      # the dark gap between thumb and fingers
    return mix(c, hexc('8e3a14'), lerp(0.60, 0.30, step(-0.1, 0.1, P[:, 0])) * step(0.885, 0.935, P[:, 1]))                                 # shade of the sleeve


HA = HV                           # long axis of the hammer head, upright across the handle
HW = np.cross(HA, HD)
HC = SOCK + HD * 0.395
HR = np.stack([HD, HA, HW], 1)
HB = (0.108, 0.248, 0.098)        # half sizes of the hammer head, fitted to its seven painted corners


def head_q(P):
    """Place in the hammer head: it is deeper on the side away from the viewer and reaches lower there, as painted."""
    q = local(P, HC, HR)
    q[:, 2] = np.where(q[:, 2] > 0, q[:, 2] / 1.45, q[:, 2])
    q[:, 1] = np.where(q[:, 1] < 0, q[:, 1] / (1 + 0.20 * np.clip(0.5 + 0.5 * q[:, 2] / HB[2], 0, 1.1)), q[:, 1])
    return q


def hammer_head_f(P):
    q = head_q(P)
    d = box(q, (0, 0, 0), HB, 0.026)
    e = np.maximum(np.abs(q[:, 0]) - HB[0], np.abs(q[:, 2]) - HB[2])
    return smax(d, (e + np.abs(q[:, 1]) - HB[1] + 0.034) * 0.7071, 0.010)                          # broad bevels at both ends


def hammer_head_paint(P, N):
    q = head_q(P)
    n = local(N, (0, 0, 0), HR)
    c = col(P, hexc('3c3c44')) * (1 + 0.09 * fbm(P, 14, 3, 101)[:, None])
    c = mix(c, hexc('3a2918'), 0.88 * step(0.55, 0.85, -n[:, 0]))                                     # the face at the handle is brown, as painted
    c = mix(c, hexc('38372f'), 0.45 * step(0.05, -0.22, q[:, 1]))
    c = mix(c, hexc('87786f'), 0.80 * step(0.55, 0.85, n[:, 1]))
    e = np.sort(np.stack([np.abs(q[:, 0]) - HB[0], np.abs(q[:, 1]) - HB[1], np.abs(q[:, 2]) - HB[2]], 1), 1)
    c = mix(c, hexc('85745c'), 0.45 * step(-0.026, -0.010, e[:, 1]) * step(-0.24, 0.15, q[:, 1]))        # worn edges
    scr = step(0.80, 0.92, noise(q * np.array([30, 8, 30], F32), 1.0, 103))
    return mix(c, hexc('8b8680'), 0.18 * scr)


def handle_f(P):
    d = smin(cone(P, SOCK, SOCK + HD * 0.300, HRAD, HRAD * 1.06), cone(P, SOCK - HLOW * 0.215, SOCK, HRAD * 1.00, HRAD), 0.02)
    d = smin(d, sphere(P, SOCK - HLOW * 0.215, HRAD * 1.04), 0.012)
    d = smin(d, cone(P, SOCK + HD * 0.28, SOCK + HD * 0.420, HRAD * 1.04, HRAD * 0.98), 0.01)
    return d + 0.0020 * noise(P * np.array([10, 40, 10], F32), 1.0, 115)


def handle_paint(P, N):
    s = (P - SOCK.astype(F32)) @ HD.astype(F32)
    c = col(P, hexc('4f2c1c')) * (1 + 0.12 * noise(P * np.array([60, 60, 12], F32), 1.0, 111)[:, None])
    c = mix(c, hexc('8a4a28'), 0.60 * step(0.2, 0.9, N[:, 1]))
    c = mix(c, hexc('160b07'), 0.70 * step(0.2, -0.7, N[:, 1]))
    return mix(c, hexc('2b2015'), 0.80 * step(-0.030, -0.070, s))                                      # the lower end is darker


# ================================================================ brows and eyes
def on_head(x, y, lift):
    z = np.linspace(0.02, 0.22, 801).astype(F32)
    d = head_f(np.stack([np.full(801, x, F32), np.full(801, y, F32), z], 1)) - lift
    return np.array([x, y, z[np.flatnonzero(d < 0)[-1]]])


def snap(p):
    """The nearest place on the face."""
    p = np.array(p, F32)
    for _ in range(12):
        n = np.array([head_f(p + d)[0] - head_f(p - d)[0] for d in 1e-3 * np.eye(3, dtype=F32)[:, None]])
        p = p - (head_f(p)[0] * n / np.linalg.norm(n)).astype(F32)
    return p[0]


BROWS = [smooth_line([snap([q]) for q in line], 11) for line in (
    [(-0.0370, 1.6335, 0.1440), (-0.0538, 1.6383, 0.1393), (-0.0721, 1.6386, 0.1331), (-0.0901, 1.6334, 0.1269), (-0.1030, 1.6215, 0.1119)],
    [(0.0400, 1.6340, 0.1490), (0.0605, 1.6407, 0.1435), (0.0831, 1.6408, 0.1351), (0.1070, 1.6325, 0.1195)])]                       # near and far, traced from the painting


def brow_line(P):
    r, t = zip(*[along(P, b) for b in BROWS])
    return np.where(P[:, 0] < 0, r[0], r[1]), np.where(P[:, 0] < 0, t[0], t[1])


def brow_f(P):
    """Thick brows, flat on the forehead, high at the inner end and falling outwards: strong and kind."""
    r, t = brow_line(P)
    s = head_f(P)
    side = np.sqrt(np.maximum(r ** 2 - s ** 2, 0))
    return (np.hypot(side, s * 1.75) - np.interp(t, [0, 0.18, 0.45, 0.78, 1], [0.0134, 0.0168, 0.0176, 0.0134, 0.0070])) * 0.75


def brow_paint(P, N):
    _, t = brow_line(P)
    c = mix(col(P, BROW), hexc('40200f'), 0.55 * step(0.55, 1.0, t))
    return c * (1 + 0.16 * noise(np.stack([t * 30, P[:, 1] * 160, 0 * t], 1).astype(F32), 1.0, 121)[:, None])


def eye_f(P):
    M = eyes(P)
    y = (M[:, 1] - EYE[1]) / EYE_R[1]
    M = np.stack([EYE[0] + (M[:, 0] - EYE[0]) / (1 - 0.26 * step(0.15, -1.0, y)), M[:, 1], M[:, 2]], 1).astype(F32)      # narrower towards the bottom, as painted
    return ellipsoid(M, EYE, EYE_R) * 0.9


def eye_paint(P, N):
    """Warm white, large dark brown iris, one clear light in each eye towards the sun."""
    s = np.where(P[:, 0] >= 0, 1.0, -1.0)
    q = (eyes(P) - EYE.astype(F32)) / EYE_R
    q[:, 0] *= s
    q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6)
    x, y = q[:, 0], q[:, 1] - 0.02
    front = step(0.0, 0.1, q[:, 2])
    r = np.hypot(x * 1.03, y)
    c = col(P, hexc('ecd3b4'))
    c = mix(c, hexc('a8764e'), 0.60 * step(0.25, 0.85, q[:, 1]))
    c = mix(c, hexc('4a1e0c'), front * step(0.975, 0.925, r))
    c = mix(c, hexc('8e4f2c'), front * step(0.94, 0.66, r) * step(0.22, -0.48, y))                        # the iris glows brown at the bottom
    c = mix(c, hexc('1c0a05'), front * step(0.450, 0.360, np.hypot(x, y - 0.10)))
    c = mix(c, hexc('1c0c07'), 0.9 * front * step(0.50, 0.74, q[:, 1]))                                    # shade of the upper lid
    c = mix(c, hexc('ffe9cf'), front * step(0.040, 0.0, np.hypot(x + 0.24, y - 0.34) - np.where(s > 0, 0.088, 0.078)))
    return mix(c, hexc('b87848'), front * 0.45 * step(0.150, 0.070, np.hypot(x - 0.22, y + 0.44)))


def flat(h):
    k = hexc(h)
    return lambda P, N: col(P, k)


# ================================================================ parts
A = 0.47
parts = [
    Part('head', lambda P: smin(big(head_f)(P), throat_f(P), 0.030), (-0.255, 1.18, -0.225), (0.255, 1.84, 0.260), 0.0036 * Q, 12400, bigp(head_paint), texel=2.0, group=head_regions),
    Part('eyes', big(eye_f), (-0.115, 1.50, 0.060), (0.115, 1.630, 0.185), 0.0036 * Q, 1300, bigp(eye_paint), texel=3.0, mat='eye'),
    Part('brows', big(brow_f), (-0.150, 1.58, 0.03), (0.150, 1.70, 0.200), 0.0034 * Q, 900, bigp(brow_paint), texel=1.4),
    Part('shirt', shirt_f, (-A, 0.78, -0.24), (A, 1.44, 0.25), 0.0070 * Q, 6800, shirt_paint),
    Part('arm_r', hand_r, (0.17, 0.64, -0.15), (0.46, 1.16, 0.18), 0.0052 * Q, 4000, arm_paint, texel=1.15, loose=True),
    Part('arm_l', hand_l, (-0.46, 0.53, -0.13), (-0.17, 1.16, 0.17), 0.0052 * Q, 4000, arm_paint, texel=1.15, loose=True),
    Part('trousers', hips_f, (-0.29, 0.185, -0.22), (0.29, 0.92, 0.22), 0.0070 * Q, 3300, hips_paint, texel=0.85),
    Part('boots', boot_f, (-0.34, 0.00, -0.16), (0.34, 0.30, 0.28), 0.0055 * Q, 3600, boot_paint),
    Part('soles', sole_f, (-0.34, -0.01, -0.16), (0.34, 0.04, 0.28), 0.0045 * Q, 900, flat('1d0f08'), texel=0.6),
    Part('apron', leather_f, (-0.38, 0.37, -0.26), (0.38, 1.24, 0.33), 0.0056 * Q, 6900, leather_paint, texel=1.25),
    Part('straps', straps_f, (-0.23, 0.80, -0.27), (0.23, 1.42, 0.27), 0.0052 * Q, 1700, straps_paint),
    Part('buckles', buckles_f, (-0.20, 1.12, 0.10), (0.20, 1.20, 0.28), 0.0028 * Q, 560, buckles_paint, mat='steel'),
    Part('pocket', pocket_f, (-0.31, 0.50, 0.04), (0.05, 0.86, 0.34), 0.0046 * Q, 1900, pocket_paint, texel=1.3),
    Part('lip', lip_f, (-0.26, 0.70, 0.08), (0.08, 0.86, 0.34), 0.0034 * Q, 700, lip_paint, texel=1.2),
    Part('studs', studs_f, (-0.27, 0.68, 0.08), (-0.03, 0.82, 0.34), 0.0030 * Q, 240, flat('74452a'), texel=0.6),
    Part('tools', tools_f, (-0.21, 0.52, 0.08), (0.24, 1.08, 0.36), 0.0036 * Q, 3200, steel_paint, mat='steel'),
    Part('leaf', leaf_f, (-0.42, 0.52, 0.00), (-0.18, 0.83, 0.28), 0.0040 * Q, 420, leaf_paint),
    Part('hammer_head', hammer_head_f, (0.20, 0.45, -0.66), (0.90, 1.16, 0.06), 0.0100 * Q, 900, hammer_head_paint, loose=True, group=six_sides),
    Part('hammer_handle', handle_f, (0.10, 0.66, -0.46), (0.68, 0.92, 0.26), 0.0064 * Q, 900, handle_paint, loose=True),
]
NAMES = {p.name: p for p in parts}
if '--parts' in sys.argv:                                                                         # look at single parts only
    keep = sys.argv[sys.argv.index('--parts') + 1].split(',')
    parts = [p for p in parts if p.name in keep]
build(parts, log=lambda s: print(f'{time.time() - t0:5.1f}s', s), clean=True)
for p in parts:
    bad = ~np.isfinite(p.N).all(1)
    if bad.any():
        print('no normal:', p.name, int(bad.sum()), np.round(p.V[bad][:3], 4).tolist())
        p.N[bad] = [0, 1, 0]
F = union(parts)
shade(parts, F, reach=0.15, n=14 if QUICK else 26, steps=5, ground=0.0, fine=0.024 if QUICK else 0.011)
for p in parts:
    if p.name == 'eyes':
        p.ao = 0.55 + 0.45 * p.ao
    if p.name == 'head':                                                                          # the teeth stay light
        q = hs(p.fine.V if p.fine else p.V)
        m, _, c = smile(q[:, 0])
        k = step(0.0034, 0.0056, -head_f(q, True)) * step(-0.0010, 0.0004, (q[:, 1] - m) * c) * (q[:, 2] > 0.06) * (np.abs(q[:, 0] - MX) < MW)
        p.ao = p.ao * (1 - k) + 0.95 * k
    p.strength = 0.55 if p.name in ('head', 'eyes', 'brows') else 1.0      # cloth and leather take the deep warm shade of the painting, skin a light one
print(f'{time.time() - t0:5.1f}s occlusion')


# ---------------------------------------------------------------- lids with a blink shape
def lids():
    V0, V1, T, C = [], [], [], []
    na, steps = 15, (0, 0.2, 0.4, 0.6, 0.76, 0.85, 0.905, 1.0)
    still = (0, 0.2, 0.4, 0.6, 0.76, 0.90, 0.90, 1.0)           # open: the strip of the lash line is folded away
    ns = len(steps)
    for s in (1, -1):
        base = len(V0)
        for i in range(ns + 1):
            for k in range(na + 1):
                az = np.radians(-82 + 164 * k / na)
                edge0 = 62 - 44 * (abs(az) / np.radians(82)) ** 2.4
                edge1 = -60 + 30 * (abs(az) / np.radians(82)) ** 2.0
                sc = 1.0 + 0.075 * (1 - (abs(az) / np.radians(82)) ** 5) if i < ns else 1.0      # the corners sink into the skin
                for edge, dst, st, sc in ((edge0, V0, still, 0.94), (edge1, V1, steps, sc)):               # open: tucked inside the eye
                    el = np.radians(86 + (edge - 86) * st[min(i, ns - 1)])
                    p = np.array([np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el)]) * EYE_R * [FAR_W if s > 0 else 1, 1, 1] * sc
                    dst.append(HTOP + ([FAR_X if s > 0 else -EYE[0], EYE[1], EYE[2]] + p - HTOP) * HS)
                C.append(i)
        for i in range(ns):
            for k in range(na):
                a = base + i * (na + 1) + k
                b = a + na + 1
                T += [[a, b, a + 1], [a + 1, b, b + 1]]
    V0, V1, T, C = np.array(V0), np.array(V1), np.array(T), np.array(C)
    n = np.zeros_like(V0)
    fn = np.cross(V0[T[:, 1]] - V0[T[:, 0]], V0[T[:, 2]] - V0[T[:, 0]])
    ctr = np.where(V0[T[:, 0], 0] > 0, FAR_X, -EYE[0])[:, None] * [1, 0, 0] * HS + [0, 1, 1] * (HTOP + (EYE - HTOP) * HS)
    rim = C[T].min(1) >= ns - 1
    flip = np.where(rim, fn @ [0, -0.7, 0.3], ((V0[T].mean(1) - ctr) * fn).sum(1)) < 0
    T[flip] = T[flip][:, ::-1]
    fn[flip] *= -1
    n1 = np.zeros_like(V0)
    f1 = np.cross(V1[T[:, 1]] - V1[T[:, 0]], V1[T[:, 2]] - V1[T[:, 0]])
    for c in range(3):
        np.add.at(n, T[:, c], fn)
        np.add.at(n1, T[:, c], f1)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    n1 /= np.maximum(np.linalg.norm(n1, axis=1, keepdims=True), 1e-9)
    row = C[T].min(1)
    lash = (row >= ns - 1) | (row == ns - 3)  # the edge itself and the line that shows when the eye is shut
    corner = T.reshape(-1)
    skin = {}
    for s in (1, -1):                                             # the lid goes on in the colour of the skin beside and above the eye, column by column
        for k in range(na):
            a = np.radians(-82 + 164 * (k + 0.5) / na)
            skin[s, k] = spot('head', np.array([FAR_X if s > 0 else -EYE[0], EYE[1], EYE[2]]) + EYE_R * [FAR_W if s > 0 else 1, 1, 1] * [1.32 * np.sin(a), 1.32 * np.cos(a), 0.45])
    own = np.array([skin[1 if t < len(T) // 2 else -1, (t % (len(T) // 2)) // 2 % na] for t in range(len(T))])
    uv = np.where(np.repeat(lash, 3)[:, None], spot('brows', BROWS[1][5]), np.repeat(own, 3, axis=0)).astype(F32)
    return V0.astype(F32), V1.astype(F32), n.astype(F32), n1.astype(F32), T, uv


def spot(name, p):
    """Atlas place of the painted point nearest to p (head space)."""
    q = NAMES[name]
    p = HTOP + (np.asarray(p) - HTOP) * HS
    t = np.argmin(np.linalg.norm(q.V[q.T].mean(1) - p, axis=1))
    return q.UV.reshape(-1, 3, 2)[t].mean(0)


# ---------------------------------------------------------------- weights
j, binr = read_glb(src)
J = {j['nodes'][k]['name']: i for i, k in enumerate(j['skins'][0]['joints'])}


def blend(*pairs):
    """pairs of (joint, weight arrays) to JOINTS and WEIGHTS"""
    n = len(pairs[0][1])
    W = np.zeros((n, 18))
    for name, w in pairs:
        W[:, J[name]] += w
    W = np.maximum(W, 0)
    W /= W.sum(1, keepdims=True)
    o = np.argsort(-W, axis=1)[:, :4]
    w = np.take_along_axis(W, o, 1)
    w[w < 0.004] = 0
    w /= w.sum(1, keepdims=True)
    o = np.where(w > 0, o, 0)
    return o.astype(np.uint8), w.astype(F32)


def settled(V, N):
    """The face as it rests: the lips close to a fine line."""
    def go(V):
        P = hs(V).astype(float)
        ym, full, c = smile(P[:, 0])
        a = gape(P[:, 0])[0] / c                                                                       # straight up and down
        v, rest = P[:, 1] - ym, np.minimum(a, GAPE[2] / c)
        w = np.abs(v)
        to = np.where(w < a, w * rest / np.maximum(a, 1e-6), w - (a - rest) * (1 - step(0, 0.026, w - a)))
        P[:, 1] = P[:, 1] + (np.sign(v) * to - v) * step(0.05, 0.08, P[:, 2])
        return HTOP + (P - HTOP) * HS
    V = np.asarray(V, float)
    e = 2e-5
    grow = (go(V + [0, e, 0]) - go(V - [0, e, 0]))[:, 1] / (2 * e)
    M = np.asarray(N, float) / np.stack([np.ones(len(V)), np.clip(grow, 0.15, 5), np.ones(len(V))], 1)
    return go(V).astype(F32), (M / np.linalg.norm(M, axis=1, keepdims=True)).astype(F32)


def spinal(y):
    a = step(SPINE - 0.08, SPINE + 0.08, y)
    b = step(CHEST - 0.10, CHEST + 0.08, y)
    return ('hips', 1 - a), ('spine', a * (1 - b)), ('chest', a * b)


def weights(p):
    V = p.V
    x, y, z = V[:, 0], V[:, 1], V[:, 2]
    one = np.ones(len(V))
    n = p.name
    if n == 'head':
        neck = step(1.262, 1.340, y + 0.9 * np.maximum(z - 0.055, 0) * step(1.300, 1.335, y))
        x, y, z = hs(V).T
        ym = smile(x)[0]
        ax = np.abs(x - MX)
        jw = step(1.432, 1.394, y) * step(0.015, 0.085, z) * step(0.130, 0.080, ax) * step(1.33, 1.372, y)
        k = step(0.0010, 0.0036, gape(x)[0])
        low = step(lerp(0.0095, -0.0006, k), lerp(-0.0095, -0.0050, k), y - ym) * step(0.08, 0.10, z)              # between the lips the step lies inside the mouth; at its corners it is wider than the mesh is fine
        jw = np.maximum(jw, low * step(1.33, 1.372, y) * step(0.095, 0.064, ax))
        return blend(('chest', 1 - neck), ('head', neck * (1 - jw)), ('jaw', neck * jw))
    if n in ('eyes', 'brows'):
        return blend(('head', one))
    if n in ('arm_r', 'arm_l', 'hammer_head', 'hammer_handle'):
        s = '_r' if n != 'arm_l' else '_l'
        if n.startswith('hammer'):
            return blend(('hand_r', one))
        fore = step(ELBOW + 0.045, ELBOW - 0.045, y)
        hand = step(WRIST + 0.032, WRIST - 0.026, y)
        return blend(('upper_arm' + s, 1 - fore), ('forearm' + s, fore * (1 - hand)), ('hand' + s, fore * hand))
    if n == 'shirt':
        ax = np.abs(x)
        along = (np.stack([ax, y, z], 1) - SH_A) @ SH_D
        arm = step(-0.055, 0.075, along + 0.55 * (ax - 0.262)) * step(0.170, 0.262, ax)
        sp = spinal(y)
        w = [(k, v * (1 - arm)) for k, v in sp]
        fore = 0.20 * step(ELBOW + 0.070, ELBOW - 0.050, y) * arm                                       # the wide sleeve hangs from the upper arm
        return blend(*w, ('upper_arm_l', (arm - fore) * (x < 0)), ('upper_arm_r', (arm - fore) * (x > 0)), ('forearm_l', fore * (x < 0)), ('forearm_r', fore * (x > 0)))
    if n in ('trousers',):
        th = step(HIPS + 0.05, HIPS - 0.10, y)
        sh = step(KNEE + 0.06, KNEE - 0.06, y)
        r = step(-0.035, 0.035, x)
        out_ = [('hips', 1 - th)]
        for s, k in (('_r', r), ('_l', 1 - r)):
            out_ += [('thigh' + s, th * (1 - sh) * k), ('shin' + s, th * sh * k)]
        return blend(*out_)
    if n in ('boots', 'soles'):
        ft = step(ANKLE + 0.030, ANKLE - 0.045, y)
        out_ = []
        for s, k in (('_r', x > 0), ('_l', x <= 0)):
            out_ += [('shin' + s, (1 - ft) * k), ('foot' + s, ft * k)]
        return blend(*out_)
    # apron, band, straps, pocket and tools follow the body at their height
    return blend(*spinal(y))


# ---------------------------------------------------------------- file: rig and actions copied, mesh replaced
TOUCH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'touch_bronkings.json')           # broad touches of colour, measured with touch.py
if os.path.exists(TOUCH) and '--plain' not in sys.argv:
    for n, q in json.load(open(TOUCH)).items():
        for p in parts:
            if p.name == n:
                p.light = touches(q['at'], q['r'], q.get('lines', ()))                      # a layer of its own: the texture of the model holds no light
if '--shape' in sys.argv:
    save_shape(out.replace('.glb', '_shape.npz'), parts, weights, [j['nodes'][k]['name'] for k in j['skins'][0]['joints']])
size = 1024 if QUICK else 2048
tex, key = bake(parts, size, tint=(0.46, 0.30, 0.25), strength=1.0, fill=tuple(LEATHER), layer=True)
open(out.replace('.glb', '_key.png'), 'wb').write(png_bytes(key))                                    # the light of the key picture, only for that stance and that hour
print(f'{time.time() - t0:5.1f}s paint')
g = Glb('clay.py (own model), rig and actions from the project file')
keep_acc = [j['skins'][0]['inverseBindMatrices']]
for a in j['animations']:
    for s in a['samplers']:
        keep_acc += [s['input'], s['output']]
remap = {}
for a in keep_acc:
    if a in remap:
        continue
    acc = dict(j['accessors'][a])
    bv = j['bufferViews'][acc['bufferView']]
    raw = binr[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']]
    acc['bufferView'] = g.view(raw)
    g.j['accessors'].append(acc)
    remap[a] = len(g.j['accessors']) - 1
g.j['nodes'] = json.loads(json.dumps(j['nodes']))
g.j['scenes'] = json.loads(json.dumps(j['scenes']))
g.j['skins'] = json.loads(json.dumps(j['skins']))
g.j['skins'][0]['inverseBindMatrices'] = remap[j['skins'][0]['inverseBindMatrices']]
g.j['animations'] = json.loads(json.dumps(j['animations']))
for a in g.j['animations']:
    for s in a['samplers']:
        s['input'], s['output'] = remap[s['input']], remap[s['output']]
ti = g.image(png_bytes(tex), 'bronkings_basecolor')
mats = dict(main=g.material('Bronkings_painted', tex=ti, rough=0.86), eye=g.material('Bronkings_eyes', tex=ti, rough=0.30), steel=g.material('Bronkings_steel', tex=ti, rough=0.52))
prims, counts = [], {}
WEIGHTS = {p.name: weights(p) for p in parts}
for p in parts:
    if p.name == 'head':
        p.V, p.N = settled(p.V, p.N)
for m in ('main', 'eye', 'steel'):
    group = [p for p in parts if p.mat == m]
    if not group:
        continue
    V = np.concatenate([p.V for p in group])
    N = np.concatenate([p.N for p in group])
    off = np.cumsum([0] + [len(p.V) for p in group])
    T = np.concatenate([p.T + o for p, o in zip(group, off)])
    UV = np.concatenate([p.UV.reshape(-1, 2) for p in group])
    w = [WEIGHTS[p.name] for p in group]
    prims.append(g.prim(V, N, T, mats[m], uv=UV, joints=np.concatenate([a for a, _ in w]), weights=np.concatenate([b for _, b in w])))
for p in parts:
    counts[p.name] = len(p.T)
mesh_node = next(i for i, n in enumerate(g.j['nodes']) if 'mesh' in n)
g.j['nodes'][mesh_node]['mesh'] = g.mesh('Bronkings_body', prims)
V0, V1, Nl, Nl1, Tl, Ul = lids()
lm = g.material('Bronkings_lids', tex=ti, rough=0.86, two_sided=True)
jj = np.zeros((len(V0), 4), np.uint8)
jj[:, 0] = J['head']
ww = np.zeros((len(V0), 4), F32)
ww[:, 0] = 1
lid = g.mesh('Bronkings_lids', [g.prim(V0, Nl, Tl, lm, uv=Ul, joints=jj, weights=ww, morphs=[(V1 - V0, Nl1 - Nl)])], targets=['blink'])
par = next(i for i, n in enumerate(g.j['nodes']) if mesh_node in n.get('children', []))
g.j['nodes'].append(dict(name='bronkings_lids', mesh=lid, skin=0))
g.j['nodes'][par]['children'].append(len(g.j['nodes']) - 1)
counts['lids'] = len(Tl)
g.save(out)
json.dump(dict(parts=counts, triangles=sum(counts.values()), texture=size), open(out.replace('.glb', '_parts.json'), 'w'), indent=1)
print(f'{time.time() - t0:5.1f}s', sum(counts.values()), 'triangles', counts)
