"""Bronkings, sculpted in code after places and colours measured in the approved painting, bound to the original 18-bone rig.

Run: python3 build_bronkings.py <bronkings_original_rig.glb> <out.glb> [--quick] [--parts a,b]
The joints, skin, inverse bind matrices, idle, talk and sockets are copied byte for byte from the original file.
"""
import os
import sys
import time
import numpy as np
from clay import *
import eyes

src, out = sys.argv[1], sys.argv[2]
QUICK = '--quick' in sys.argv
Q = 1.35 if QUICK else 1.0
CONTACT = 1.0            # soft dark painted where one thing lies on another: behind the tools, below the pocket, under the folded edge of the pocket, in the gap of the left thumb. 0 leaves it out; Part.strength does the same for the baked occlusion
t0 = time.time()

# rig points in rest pose (metres)
HIPS, SPINE, CHEST, HEAD, JAW = 0.7177, 0.8743, 1.0962, 1.2789, 1.4485
ELBOW, WRIST, KNEE, ANKLE = 1.0048, 0.8482, 0.4437, 0.2088
SOCK = np.array([0.3127, 0.7765 - 0.0400, 0.0275])      # middle of the right fist: 4 cm below the rig's socket, which stays inside the hand

SKIN = hexc('ce8766')
SHIRT = hexc('cba07a')
LEATHER, LEATHER_D, LEATHER_L = hexc('361a0d'), hexc('1a0b06'), hexc('6f4022')
TAN = hexc('4a2309')
TROUSER = hexc('17110d')
BOOT = hexc('1e0f08')
STEEL = hexc('35383b')
BROW = hexc('2a140b')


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
    """Region numbers for the unwrap: the skull, front and back of each ear, the inside of the mouth."""
    H = hs(P)
    E = ears(H)
    ear = (ear_f(E) < 0.003) & (skull(H) > 0.004) & (E[:, 0] > 0.140)
    mouth = (np.abs(H[:, 0]) < MW + 0.01) & (np.abs(H[:, 1] - 1.475) < 0.045) & (H[:, 2] > 0.05) & (-head_f(H, True) > 0.0052)
    return np.where(mouth, 9, np.where(ear, 1 + (local(E, EAR_B, EAR_R)[:, 0] > -0.006) + 2 * (P[:, 0] > 0), 0))


def six_sides(P):
    q = head_q(P) / np.array(HB)
    k = np.abs(q).argmax(1)
    return k * 2 + (q[np.arange(len(q)), k] > 0)


def big(f):
    return lambda P: f(hs(P)) * float(HS.min())


def bigp(f):
    return lambda P, N: f(hs(P), N)


EYE_AT, EYE_HALF = (0.0605, 1.5730), (0.0250, 0.0318)      # where the eyes sit and how far their visible edge runs from there
MW, MX = 0.0745, 0.0010            # half width of the smile and how far it is drawn to the far cheek
GAPE = [0.0058, 0.0125, 0.0004]    # the mouth is modelled open and closed afterwards: half height and depth as modelled, half height at rest


def smile(x):
    """Height of the line between the lips, how full the lips are there, and the cosine of its slope."""
    u = np.abs(x - MX) / MW
    return 1.4600 + 0.0310 * np.minimum(u, 1.2) ** 2.0, np.sqrt(np.clip(1 - u ** 2, 0, 1)), 1 / np.sqrt(1 + (0.062 * np.minimum(u, 1.2) / MW) ** 2)


def gape(x):
    """Half height (across the line of the lips) and depth of the open mouth, by the place across."""
    full = smile(x)[1]
    return GAPE[0] * full ** 0.9, GAPE[1] * full ** 0.8


def shut(v, a, rest):
    """Distance from the line between the lips once the mouth, modelled open by a, is closed to rest."""
    w = np.abs(v)
    return np.where(w < a, w * rest / np.maximum(a, 1e-6), w - (a - rest) * (1 - step(0, 0.026, w - a)))


def lips(P):
    """The lips and the edge of the mouth, where every vertex counts."""
    ym, full, c = smile(P[:, 0])
    return (np.abs((P[:, 1] - ym) * c) < 0.0100) & (np.abs(P[:, 0] - MX) < MW + 0.005) & (P[:, 2] > 0.06) & (-head_f(P, True) < 0.0075)


def inside(P):
    """1 inside the open mouth, 0 on the skin."""
    box = (np.abs(P[:, 0] - MX) < MW + 0.012) & (np.abs(P[:, 1] - 1.475) < 0.050) & (P[:, 2] > 0.05)
    return step(0.0004, 0.0020, -head_f(P, True)) * box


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
    d = smin(d, ellipsoid(mirror(P - np.array([0.0135, 0, 0], F32)), (0, 1.4840, 0.0120), (0.1140, 0.0930, 0.1300)), 0.075)
    return smin(d, ellipsoid(mirror(P - np.array([0.0070, 0, 0], F32)), (0, 1.4330, 0.0670), (0.0880, 0.0420, 0.0650)), 0.050)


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


def face_f(P):
    """The head without mouth and ears. The eyes sit on it as domes."""
    M = mirror(P)
    d = skull(P)
    d = smin(d, ellipsoid(M, (0.0700, 1.5080, 0.0960), (0.0440, 0.0380, 0.0420)), 0.050)          # round cheeks
    d = smin(d, ellipsoid(M, (0.0600, 1.6290, 0.1130), (0.0400, 0.0150, 0.0190)), 0.040)          # a soft ridge below the brows
    d = smin(d, ellipsoid(M, (0, 1.4240, 0.1080), (0.0400, 0.0260, 0.0240)), 0.040)               # chin
    d = smax(d, -ellipsoid(M, (0.0600, 1.5700, 0.1800), (0.0420, 0.0480, 0.0330)), 0.040)         # shallow, wide sockets
    d = smin(d, cone(M, (0, 1.5720, 0.1380), (0, 1.5400, 0.1480), 0.0050, 0.0100), 0.030)        # bridge
    return smin(d, ellipsoid(M, (0, 1.5270, 0.1600), (0.0275, 0.0220, 0.0230)), 0.016)           # a round nose


def head_f(P, whole=False):
    d = face_f(P)
    ym, full, c = smile(P[:, 0])
    v, s, front = (P[:, 1] - ym) * c, d, P[:, 2] > 0.04
    a, deep = gape(P[:, 0])
    u = np.abs(P[:, 0] - MX) / MW
    low = np.hypot((v + a + 0.0105) * 0.60, s + 0.004) - 0.0072 + 0.024 * step(0.10, 1.00, u)
    d = smin(d, np.where(front, low, 1), 0.016)                                                    # a small lower lip
    ye = smile(np.array([MX + MW]))[0][0]
    for e in (-1, 1):
        d = d + 0.0022 * gauss(P, (MX + e * (MW + 0.0010), ye, 0.1300), (0.0110, 0.0110, 0.0400))     # a soft dent where the smile ends
    if not whole:
        slot = smax(np.abs(v) - a, -s - deep, 0.003) + 0.030 * step(0.96, 1.06, u)
        d = np.where(front, smax(d, -slot, 0.0036), d)
    return smin(d, ear_f(ears(P)), 0.014)


def head_paint(P, N):
    """One even skin tone, soft red on both cheeks, on the nose and in the ears, and a warm line for the smile. No light and no shade."""
    M = mirror(P)
    c = col(P, SKIN) * (1 + 0.012 * fbm(P, 20, 2, 3)[:, None])
    c = mix(c, hexc('c56f4a'), 0.42 * step(1.565, 1.480, P[:, 1]) * step(1.375, 1.415, P[:, 1]) * step(-0.02, 0.06, P[:, 2]))                 # the lower face is a little warmer
    c = mix(c, hexc('c4583c'), 0.72 * gauss(M, (0.0890, 1.5110, 0.110), (0.031, 0.024, 0.065)))      # cheeks
    c = mix(c, hexc('bf5437'), 0.34 * gauss(M, (0.0760, 1.4860, 0.130), (0.020, 0.020, 0.060)))      # their lower edge, beside the corners of the smile
    c = mix(c, hexc('c45c3f'), 0.46 * gauss(M, (0.0, 1.5200, 0.182), (0.030, 0.022, 0.030)))        # nose
    E = ears(P)
    e = ear_f(E)
    inner = step(0.0330, 0.0130, np.linalg.norm(local(E, EAR_B - [0.004, 0.003, 0.006], EAR_R) * np.array([0.8, 0.66, 1.0], F32), axis=1))
    c = mix(c, hexc('ad3009'), 0.95 * inner * step(0.138, 0.150, E[:, 0]))
    c = mix(c, hexc('c77151'), 0.40 * step(0.016, 0.006, e) * step(0.140, 0.156, E[:, 0]))
    ym, full, cs = smile(P[:, 0])
    v, front, u = (P[:, 1] - ym) * cs, step(0.05, 0.08, P[:, 2]), np.abs(P[:, 0] - MX) / MW
    a = gape(P[:, 0])[0]
    lip = np.abs(v) - a                                                                            # distance from the edge of the lips
    corner = np.hypot(np.abs(P[:, 0] - MX) - MW, P[:, 1] - smile(np.array([MX + MW]))[0][0])
    c = mix(c, hexc('8a3829'), 0.66 * front * np.exp(-(np.maximum(lip - 0.0025, 0) / (0.0055 + 0.0060 * full)) ** 2) * step(1.12, 0.86, u))                      # broad rosy lips with a soft edge
    c = mix(c, hexc('9a3413'), 0.46 * front * np.exp(-(corner / 0.0105) ** 2))                                                                                  # redder where the smile meets the cheeks
    c = mix(c, hexc('ae4e37'), 0.28 * front * step(-0.0010, 0.0020, -(v + a)) * step(0.0150, 0.0060, -(v + a)) * step(0.80, 0.40, u))      # lower lip
    c = mix(c, hexc('8c3c26'), 0.40 * front * np.exp(-(np.maximum(lip, 0) / 0.0026) ** 2) * step(MW + 0.004, MW - 0.010, np.abs(P[:, 0] - MX)))
    deep = -head_f(P, True)
    c = mix(c, hexc('4e1710'), front * step(0.0030, 0.0055, deep) * step(0.0004, -0.0010, lip) * step(0.99, 0.80, u))
    c = mix(c, hexc('b8503f'), 0.85 * front * step(0.0050, 0.0080, deep) * step(-0.0026, -0.0040, v) * step(0.62, 0.40, u))      # tongue
    line, w = shut(P[:, 1] - ym, a / cs, np.minimum(a, GAPE[2]) / cs) * cs, 0.0014 * full ** 0.6 + 0.0014
    ends = np.hypot(np.abs(P[:, 0] - MX) - MW + 0.0010, P[:, 1] - smile(np.array([MX + MW]))[0][0])
    c = mix(c, hexc('682618'), 0.92 * front * step(0.0046, 0.0026, ends) * step(0.0060, 0.0045, deep))                             # round ends
    return mix(c, hexc('682618'), 0.92 * front * step(w + 0.0012, w - 0.0008, line) * step(1.03, 0.97, u) * step(0.0060, 0.0045, deep))      # the smile, drawn where the lips meet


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
    """Cream linen: one colour, the lighter inner side of the rolled cuffs, the seam above them, a few creases on the chest."""
    M = mirror(P)
    c = col(P, SHIRT) * (1 + 0.030 * fbm(P, 16, 3, 11)[:, None])
    al = (sleeves(P) - SH_B.astype(F32)) @ SH_D.astype(F32)
    out_ = step(0.215, 0.235, M[:, 0])
    c = mix(c, hexc('a07c58'), 0.42 * np.exp(-((al + 0.0810) / 0.0055) ** 2) * out_)
    c = mix(c, hexc('dcbd94'), 0.40 * step(-0.074, -0.062, al) * out_)
    band = step(0.018, 0.010, np.abs(above(P))) * step(0.18, 0.16, M[:, 0]) * step(1.19, 1.21, P[:, 1])
    c = mix(c, hexc('b08a62'), 0.32 * step(0.25, -0.75, noise(P * np.array([30, 26, 30], F32), 1.0, 17)) * step(1.17, 1.21, P[:, 1]) * step(0.17, 0.12, M[:, 0]) * (P[:, 2] > 0))      # creases on the chest
    return mix(c, hexc('c9a078'), 0.22 * band)


def hips_f(P):
    M = mirror(P)
    d = ellipsoid(M, (0, 0.765, 0.002), (0.186, 0.135, 0.150))
    M[:, 0] += lerp(0.0100, -0.0030, step(-0.02, 0.02, P[:, 0])) * step(0.62, 0.48, P[:, 1]) * step(0.23, 0.29, P[:, 1])
    d = smin(d, cone(M, (0.104, 0.715, 0.0), (0.140, 0.44, 0.006), 0.107, 0.112), 0.035)
    wide = 0.008 * step(-0.03, 0.05, P[:, 0]) * step(0.50, 0.38, P[:, 1])                            # the painted far leg is the wider one
    d = smin(d, cone(M, (0.140, 0.44, 0.006), (0.1440, 0.250, -0.0100), 0.112, 0.1140) - wide - 0.0060 * step(0.340, 0.265, P[:, 1]), 0.02)
    d = d + 0.0060 * noise(P * np.array([10, 24, 10], F32), 1.0, 21) * step(0.62, 0.40, P[:, 1])
    return smax(d, lerp(0.250, 0.258, step(-0.02, 0.02, P[:, 0])) - P[:, 1], 0.024)


def hips_paint(P, N):
    c = col(P, TROUSER) * (1 + 0.08 * fbm(P, 18, 3, 23)[:, None])
    c = 0.75 * c + 0.25 * hexc('332a1d')
    return mix(c, hexc('120b07'), 0.5 * step(0.275, 0.258, P[:, 1]))


TOE = rot(0, 16, 0)
FS = 1.15                         # the painted boots are large


def foot(P):
    M = mirror(P)
    return local(M, (0.1430, 0, -0.004), TOE) / np.array([FS, 1.04, FS], F32)


def cap_line(q):
    """How far in front of the edge of the toe cap; the edge runs in an arc over the foot."""
    return q[:, 2] - 0.112 - 0.10 * (q[:, 1] - 0.08) + 1.6 * q[:, 0] ** 2


def boot_q(q):
    d = cone(q, (0.004, 0.250, -0.010), (0.002, 0.105, -0.006), 0.0960, 0.0850)
    d = smin(d, ellipsoid(q, (0.003, 0.070, 0.068), (0.0770, 0.0670, 0.1160)), 0.042)
    d = smin(d, ellipsoid(q, (0.004, 0.055, 0.126), (0.0800, 0.0625, 0.0750)), 0.030)
    d = smin(d, ellipsoid(q, (0, 0.054, -0.034), (0.0700, 0.0720, 0.0640)), 0.03)
    d = d - 0.0026 * step(0.0020, 0.0052, cap_line(q))                                            # the toe cap, a second layer of leather
    w = np.sin((q[:, 1] - 0.150 + 0.25 * q[:, 2]) * 105) * step(0.130, 0.150, q[:, 1]) * step(0.215, 0.190, q[:, 1])      # soft creases above the instep
    d = d + 0.0022 * w * step(0.0, 0.05, q[:, 2])
    return smax(d, 0.006 - q[:, 1], 0.014)


def boot_f(P):
    """The near shaft is slim and stands further out, the far one is broad, as painted."""
    q = foot(P)
    t, near = step(0.095, 0.165, q[:, 1]), P[:, 0] < 0
    q[:, 0] = (q[:, 0] - np.where(near, 0.0110, 0.0140) * t) / np.where(near, 1 - 0.10 * t, 1.0)
    return smax(boot_q(q), 0.0150 - q[:, 1], 0.010) + np.where(near, 0.0100, 0.0060) * step(0.232, 0.264, P[:, 1])


def boot_paint(P, N):
    q = foot(P)
    c = col(P, BOOT) * (1 + 0.10 * fbm(P, 20, 3, 31)[:, None])
    e = cap_line(q)
    c = mix(c, hexc('4a2c20'), 0.35 * step(0.02, 0.10, q[:, 2]) * step(0.040, 0.080, q[:, 1]))        # worn lighter over the toes
    c = mix(c, hexc('0f0603'), 0.55 * step(0.040, 0.020, q[:, 1]))
    c = mix(c, hexc('0f0603'), 0.55 * step(0.0035, 0.0005, np.abs(e - 0.0025)) * step(0.030, 0.045, q[:, 1]))      # the edge of the toe cap
    return mix(c, hexc('7a4c2a'), 0.45 * step(0.0016, 0.0007, np.abs(e - 0.0095)) * dash(q[:, 0], 0.0110, 0.55) * step(0.035, 0.050, q[:, 1]))


def sole_f(P):
    """A thick sole that stands out all round, with a heel and a notch before it."""
    q = foot(P)
    f2 = np.stack([q[:, 0], np.zeros(len(q), F32), q[:, 2]], 1)
    w = ellipsoid(f2, (0.004, 0, 0.126), (0.0770, 1.0, 0.0755))
    w = smin(w, ellipsoid(f2, (0.003, 0, 0.060), (0.0700, 1.0, 0.0960)), 0.03)
    w = smin(w, ellipsoid(f2, (0, 0, -0.034), (0.0690, 1.0, 0.0655)), 0.03)
    d = smax(w, np.abs(q[:, 1] - 0.0125) - 0.0125, 0.007)
    return smax(d, -box(q, (0, -0.002, 0.024), (0.12, 0.0110, 0.0190), 0.006), 0.004)


def sole_paint(P, N):
    q = foot(P)
    c = col(P, hexc('412818')) * (1 + 0.08 * fbm(P, 26, 3, 33)[:, None])
    c = mix(c, hexc('22130a'), 0.70 * step(0.0036, 0.0008, np.abs(q[:, 1] - 0.0165)))                 # the welt
    return mix(c, hexc('2a180c'), 0.60 * step(0.006, 0.000, q[:, 1]))


def lace_lines():
    """Three laces across the instep of each boot and a small bow above them, as points on the leather."""
    out_ = []
    for s in (-1, 1):
        def on(x, y, lift, z0=0.02):
            z = np.linspace(z0, 0.24, 441).astype(F32)
            q = np.stack([np.full(441, x, F32), np.full(441, y, F32), z], 1)
            P = (q * np.array([FS, 1.04, FS], F32)) @ TOE.T.astype(F32) + np.array([0.1430, 0, -0.004], F32)
            P[:, 0] *= s
            d = boot_f(P)
            k = np.flatnonzero(d < lift)
            return P[k[-1]].astype(float) if len(k) else None
        for y, w in ((0.1360, 0.0300), (0.1550, 0.0290), (0.1740, 0.0280)):
            out_.append(([on(x, y + 0.004 * np.cos(x / w * 1.5), 0.0030) for x in np.linspace(-w, w, 7)], 0.0058))
        k = on(0.004, 0.1900, 0.0060)
        for e in (-1, 1):
            out_.append(([k, on(0.004 + e * 0.0160, 0.1965, 0.0085), on(0.004 + e * 0.0300, 0.1990, 0.0085)], [0.0040, 0.0088, 0.0076]))      # the loops of the bow, closed drops
            out_.append(([k, on(0.004 + e * 0.0120, 0.1800, 0.0055), on(0.004 + e * 0.0190, 0.1690, 0.0050)], 0.0044))
        out_.append(([k, k], 0.0072))                                                                 # the knot
    return out_


LACES = None


def laces_f(P):
    global LACES
    if LACES is None:
        LACES = lace_lines()
    d = None
    for pts, r in LACES:
        e = tube(P, pts, r if isinstance(r, list) else [r] * len(pts), 0.002) if len(pts) > 2 else np.linalg.norm(P - np.asarray(pts[0], F32), axis=1) - r
        d = e if d is None else np.minimum(d, e)
    return d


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
    """Worn leather: a little lighter at the bib and at the hem, darker only where something lies on it."""
    r = apron_region(P)
    y = P[:, 1]
    c = col(P, LEATHER) * (1 + 0.13 * fbm(P, 9, 3, 43)[:, None] + 0.05 * fbm(P, 60, 2, 44)[:, None])
    c = mix(c, LEATHER_L, 0.40 * step(0.98, 1.20, y))
    c = mix(c, hexc('532c13'), 0.45 * step(0.56, 0.45, y))
    c = mix(c, LEATHER_D, 0.40 * CONTACT * gauss(P * [1, 1, 0], (TX, 0.940, 0), (0.048, 0.085, 1)))     # behind the tools
    c = mix(c, LEATHER_D, 0.40 * CONTACT * gauss(P * [1, 1, 0], (PX + 0.010, PY - PH - 0.012, 0), (0.105, 0.030, 1)))      # below the pocket
    c = mix(c, hexc('6e3c1e'), 0.45 * step(-0.011, -0.002, r))
    s = P[:, 0] + y
    st = step(0.0030, 0.0014, np.abs(r + 0.0195)) * dash(np.where(np.abs(N[:, 0]) > 0.85, y, s), 0.0150, 0.55)
    return mix(c, hexc('8a5830'), 0.30 * st)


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
    c = mix(c, hexc('6e3716'), 0.34 * step(0.013, 0.003, v))
    c = mix(c, LEATHER, step(0.055, 0.130, v) * f)
    s = np.arctan2(P[:, 0], P[:, 2])
    return mix(c, hexc('9a6838'), 0.24 * step(0.0028, 0.0013, np.abs(v - 0.0175)) * dash(s, 0.062, 0.55))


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
    return np.where(z > 0.0, f, b) - 0.024 * (1 - far) * step(0.045, -0.080, z)


def back_straps(P):
    """Distance in width to the nearer of the two straps, which cross on the back."""
    y = P[:, 1]
    k = step(1.340, 0.90, y)
    return np.minimum(np.abs(P[:, 0] - (0.153 - 0.191 * k)), np.abs(P[:, 0] + (0.182 - 0.220 * k) - 0.024 * step(0.045, -0.080, P[:, 2])))


BUCKLE = {-1: on_apron(-0.1420, 1.158, 0.0400), 1: on_apron(0.160, 1.158, 0.0380)}


def under_strap(P):
    """The shirt without its small folds: chest, shoulders and sleeves."""
    M = sleeves(P)
    sl = smin(cone(M, SH_A, SH_B + SH_D * 0.03, 0.0840, 0.0970), ellipsoid(M, 0.52 * SH_A + 0.48 * SH_B + [0.000, 0, 0.004], (0.1090, 0.1300, 0.0990)), 0.030)
    return smin(torso(P), sl, 0.040)


def straps_f(P):
    M = mirror(P)
    s = under_strap(P)
    x = np.abs(M[:, 0] - strap_x(P))
    x = np.where(P[:, 2] > 0, x, back_straps(P))
    r = smax(x - lerp(np.interp(P[:, 1], [1.21, 1.30], [0.0275, 0.0220]), np.interp(P[:, 1], [1.16, 1.21, 1.27, 1.32, 1.36], [0.0290, 0.0335, 0.0370, 0.0310, 0.0255]), step(-0.03, 0.05, P[:, 2])), np.where(P[:, 2] > 0, 1.128, 0.825) - P[:, 1], 0.014)
    return smax(np.abs(s - (0.0060 + 0.0215 * step(1.250, 1.185, P[:, 1]) * (P[:, 2] > 0))) - 0.0082, r * 0.85, 0.008)


def straps_paint(P, N):
    x = np.where(P[:, 2] > 0, np.abs(np.abs(P[:, 0]) - strap_x(P)), back_straps(P))
    c = col(P, hexc('613018')) * (1 + 0.10 * fbm(P, 14, 3, 57)[:, None])
    for e in (-1, 1):
        b = local(P, BUCKLE[e], rot(-8, 18 * e, 0))
        c = mix(c, hexc('3a1c0e'), 0.85 * step(0.003, -0.003, rounded(b[:, 0], b[:, 1], 0.0165, 0.0200, 0.006)) * step(0.04, 0.02, np.abs(b[:, 2])))      # dark inside the buckle
    return mix(c, hexc('4a2210'), 0.40 * step(0.017, 0.025, x))


def buckles_f(P):
    """A square buckle on each strap."""
    d = None
    for e in (-1, 1):
        q = local(P, BUCKLE[e], rot(-8, 18 * e, 0))
        k = np.hypot(rounded(q[:, 0], q[:, 1], 0.0175, 0.0210, 0.0080), q[:, 2]) - 0.0068
        k = smin(k, cone(q, (0.000, 0.019, 0.002), (0.000, -0.012, 0.005), 0.0042, 0.0036), 0.003)
        d = k if d is None else np.minimum(d, k)
    return d


def buckles_paint(P, N):
    return col(P, hexc('94714c')) * (1 + 0.05 * fbm(P, 40, 2, 71)[:, None])                            # dull bronze


# ---- the pocket with a folded edge
def pocket_full(q):
    """How far the pocket stands off the body, by the place on it."""
    return 0.0480 + 0.0130 * np.cos(np.clip((q[:, 1] + 0.030) / 0.115, -1, 1) * np.pi / 2)


def lip_f(P):
    """The leather of the pocket folded over at the top: a broad tan edge that goes round its near side and ends in a flat tab on the far side."""
    q, e = pocket_q(P), env(P)
    far = step(PW - 0.022, PW + 0.012, q[:, 0])
    body = smax(smax(e - lerp(pocket_full(q), 0.0250, far), 0.012 - e, 0.010), np.abs(q[:, 0] - 0.0150) - PW - 0.0150, 0.022)
    y = q[:, 1] - (PH - 0.0165) - 0.0030 * np.sin(q[:, 0] * 38)
    return smax(body - 0.0065, np.abs(y) - lerp(0.0185, 0.0125, far), 0.009)


PEGS = [(-0.0580, 0.0230, 4), (-0.0330, 0.0320, -3), (-0.0060, 0.0260, 5), (0.0210, 0.0350, -4), (0.0480, 0.0270, 3)]      # place along the pocket, how far they look out, tilt


def pegs_f(P):
    """Wooden pegs that stand in the pocket, behind its folded edge."""
    q, d = pocket_q(P), None
    for x, h, t in PEGS:
        z = np.linspace(-0.02, 0.09, 441)
        ln = POCKET_C + np.stack([np.full(441, x), np.full(441, PH - 0.0165), z], 1) @ POCKET_R.T
        z = z[np.flatnonzero(lip_f(ln.astype(F32)) < 0)[-1]] - 0.0185                               # the leather is 5 mm thick there
        up = np.array([np.sin(np.radians(t)), np.cos(np.radians(t)), 0])
        e = cyl(q, np.array([x, PH - 0.040, z]), np.array([x, PH, z]) + up * h, 0.0100, 0.0035)
        d = e if d is None else np.minimum(d, e)
    return d


def pegs_paint(P, N):
    q = pocket_q(P)
    c = col(P, hexc('94602e')) * (1 + 0.08 * noise(q * np.array([160, 30, 160], F32), 1.0, 69)[:, None])
    return mix(c, hexc('5a3218'), 0.60 * step(PH + 0.010, PH - 0.002, q[:, 1]))


def pocket_f(P):
    q, e = pocket_q(P), env(P)
    r = rounded(q[:, 0], q[:, 1], PW, PH, 0.036)
    return smax(smax(e - pocket_full(q), 0.010 - e, 0.010), r, 0.026)


def pocket_paint(P, N):
    q = pocket_q(P)
    c = col(P, TAN) * (1 + 0.10 * fbm(P, 12, 3, 61)[:, None])
    c = mix(c, hexc('5f2a10'), 0.40 * gauss(q * [1, 1, 0], (0, 0, 0), (0.075, 0.080, 1)))               # rubbed lighter in the middle
    c = mix(c, hexc('260e05'), 0.40 * CONTACT * step(PH - 0.034, PH - 0.016, q[:, 1]))               # under the roll
    r = rounded(q[:, 0], q[:, 1], PW, PH, 0.036)
    return mix(c, hexc('8a5830'), 0.22 * step(0.0028, 0.0013, np.abs(r + 0.0150)) * dash(q[:, 0] + q[:, 1], 0.0150, 0.55))


def lip_paint(P, N):
    c = col(P, hexc('8f5c38')) * (1 + 0.06 * fbm(P, 24, 3, 63)[:, None])
    return c


def studs_f(P):
    """Two rivets that hold the folded edge."""
    d = None
    for x in (-0.0640, 0.0640):
        z = np.linspace(-0.02, 0.09, 441)
        ln = POCKET_C + np.stack([np.full(441, x), np.full(441, PH - 0.0165), z], 1) @ POCKET_R.T
        k = ln[np.flatnonzero(lip_f(ln.astype(F32)) < 0.0005)[-1]]
        e = ellipsoid(P, k, (0.0082, 0.0082, 0.0050), POCKET_R)
        d = e if d is None else np.minimum(d, e)
    return d


# ---- hand tools in the band
def chain(P, pts, r, k=0.004):
    return tube(P, pts, r if np.ndim(r) else [r] * len(pts), k)


def _pts(C, lift):
    return [on_apron(x, y, l) for (x, y), l in zip(C, lift)]


SPAN_C = on_apron(-0.0600, 0.9880, 0.0400)                                                       # middle of the round head of the spanner
SPAN_R = rot(-6, -14, 0)
GRIP = _pts([(-0.1020, 0.9150), (-0.1100, 0.8650), (-0.1165, 0.8000)], [0.0380, 0.0360, 0.0330])
SHANK = _pts([(-0.0920, 0.9560), (-0.1000, 0.9220), (-0.1045, 0.8980)], [0.0400, 0.0380, 0.0370])
CHISEL = _pts([(-0.0150, 0.8000), (0.0060, 0.9120)], [0.0350, 0.0390])
MALLET = on_apron(0.1010, 0.9300, 0.0480)                                                        # middle of the head of the small hammer
MALLET_R = rot(-6, 20, 0) @ rot(0, 0, -14)
HAFT = _pts([(0.0900, 0.9280), (0.0845, 0.8850), (0.0810, 0.8450), (0.0790, 0.8050)], [0.0480, 0.0460, 0.0520, 0.0560])
PIV = on_apron(0.1309, 0.6322, 0.046)
ARMS = (([(0.0725, 0.7800), (0.0775, 0.7450), (0.0889, 0.6858), (0.1041, 0.6365)], [(0.1099, 0.6097), (0.1124, 0.5654)]),
        ([(0.1694, 0.8218), (0.1654, 0.7863), (0.1608, 0.7289), (0.1591, 0.6776), (0.1583, 0.6302)], [(0.1594, 0.6037), (0.1637, 0.5590)]))


def spanner_f(P):
    """A broad flat head whose mouth opens down and to the far side, on a short steel shank."""
    q = local(P, SPAN_C, SPAN_R)
    a, b = q[:, 0] * 0.970 + q[:, 1] * 0.243, -q[:, 0] * -0.243 - q[:, 1] * 0.970                    # across the mouth, out of the mouth
    head = rounded(q[:, 0], q[:, 1], 0.0480, 0.0470, 0.0330)
    gap = smax(np.abs(a - 0.0010) - 0.0165, -b - 0.0170, 0.012)
    head = smax(head, -gap, 0.004)
    d = smax(head, np.abs(q[:, 2]) - 0.0095, 0.006)
    return smin(d, chain(P, SHANK, [0.0145, 0.0125, 0.0120]), 0.006)


def chisel_f(P):
    a, b = (np.asarray(p) for p in CHISEL)
    u = unit(b - a)
    q = P - b
    al = q @ u
    x = q @ unit(np.cross(u, [0, 0, 1.0]))
    z = q @ unit(np.cross(unit(np.cross(u, [0, 0, 1.0])), u))
    return smax(smax(np.abs(x) - 0.0125, np.abs(z) - 0.0060, 0.004), smax(al - 0.55 * x, -al - 0.13, 0.003), 0.003)


def mallet_f(P):
    """The steel head of the small hammer with bevelled ends."""
    q = local(P, MALLET, MALLET_R)
    d = box(q, (0, 0, 0), (0.0390, 0.0210, 0.0170), 0.0060)
    return smin(d, box(q, (0.0400, 0, 0), (0.0080, 0.0245, 0.0195), 0.0060), 0.004)


def pliers_f(P):
    """Long pliers in front of the skirt: the arms run almost side by side to a flat joint, two short jaws below it."""
    d = None
    for C, tip in ARMS:
        n = len(C)
        g = chain(P, smooth_line(_pts(C, [0.050] + [0.051] * (n - 2) + [0.052]), 17), np.interp(np.linspace(0, 1, 17), [0, 0.5, 1], [0.0135, 0.0142, 0.0150]))
        jaw = chain(P, [on_apron(*C[-1], 0.052)] + [on_apron(x, y, 0.051) for x, y in tip], [0.0160, 0.0170, 0.0125])
        d = smin(g, jaw, 0.006) if d is None else np.minimum(d, smin(g, jaw, 0.006))
    a, b = on_apron(0.1041, 0.6440, 0.048), on_apron(0.1583, 0.6400, 0.048)
    return smin(d, np.minimum(cone(P, a, b, 0.0165, 0.0165), cone(P, a - [0, 0.028, 0], b - [0, 0.028, 0], 0.0150, 0.0150)), 0.010)


def tools_f(P):
    return np.minimum(np.minimum(spanner_f(P), chisel_f(P)), np.minimum(mallet_f(P), pliers_f(P)))


def steel_paint(P, N):
    c = col(P, STEEL) * (1 + 0.06 * fbm(P, 40, 2, 71)[:, None])
    q = local(P, SPAN_C, SPAN_R)
    c = mix(c, hexc('77716a'), 0.50 * step(0.0060, 0.0085, np.abs(q[:, 2])) * step(0.068, 0.058, np.hypot(q[:, 0], q[:, 1])))      # faces of the spanner, polished by use
    h = local(P, MALLET, MALLET_R)
    c = mix(c, hexc('6c757e'), 0.35 * step(0.070, 0.055, np.abs(h[:, 0])) * step(0.045, 0.030, np.abs(h[:, 1])) * step(0.05, 0.03, np.abs(h[:, 2])))
    b = np.asarray(CHISEL[1])
    c = mix(c, hexc('8d8577'), 0.50 * step(-0.060, -0.030, (P - b) @ unit(b - np.asarray(CHISEL[0]))) * step(0.040, 0.025, np.abs(P[:, 0] - b[0])) * step(0.86, 0.88, P[:, 1]))
    c = mix(c, hexc('857d70'), 0.35 * step(0.05, 0.06, P[:, 0]) * step(0.622, 0.604, P[:, 1]))          # light tips of the pliers
    return mix(c, hexc('241510'), 0.70 * gauss(P * [1, 1, 0], (0.1320, 0.6280, 0), (0.017, 0.034, 1)))    # dark joint


def hafts_f(P):
    """The wooden handles of the spanner and of the small hammer."""
    return np.minimum(chain(P, smooth_line(GRIP, 9), np.interp(np.linspace(0, 1, 9), [0, 0.5, 1], [0.0120, 0.0140, 0.0130])),
                      chain(P, smooth_line(HAFT, 13), np.interp(np.linspace(0, 1, 13), [0, 0.6, 1], [0.0095, 0.0125, 0.0135])))


def hafts_paint(P, N):
    c = col(P, hexc('7a4a2a')) * (1 + 0.09 * noise(P * np.array([170, 26, 170], F32), 1.0, 73)[:, None])
    return mix(c, hexc('5a3218'), 0.45 * step(0.0, 0.03, P[:, 0]) * step(0.860, 0.890, P[:, 1]))


def loop_f(P):
    """The leather loop that holds the pliers: a flat strap that runs over the apron and over both arms."""
    w = smin(env(P) - 0.0230, pliers_f(P) - 0.0050, 0.016)
    y = P[:, 1] - 0.7480 - 0.12 * (P[:, 0] - 0.12)
    return smax(np.abs(w) - 0.0044, smax(np.abs(y) - 0.0140, np.abs(P[:, 0] - 0.1200) - 0.0790, 0.004), 0.003)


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


def grip_frame(P):
    """The right hand's own frame: along the handle to the thumb, up, out of the back of the hand; wrap() goes round the handle."""
    g = HRAD / GS + 0.0120

    def at(a, b, d):
        return SOCK + HT * a + HV * b + HK * d

    def wrap(o, ang, r=g):
        return at(o, r * np.sin(np.radians(ang)), r * np.cos(np.radians(ang)))
    return (SOCK + (P - SOCK) / GS).astype(F32), g, at, wrap


def grip_tubes(P):
    q, g, at, wrap = grip_frame(P)
    return [tube(q, [wrap(o, 52, g - 0.006), wrap(o, 12), wrap(o, -32), wrap(o, -78), wrap(o, -125), wrap(o, -165, g - 0.003)], [rr * 1.02, rr * 1.06, rr * 1.02, rr, rr * 0.96, rr * 0.88], 0.010)
            for o, rr in ((0.0530, 0.0192), (0.0180, 0.0207), (-0.0180, 0.0202), (-0.0530, 0.0182))]


def grip_f(P):
    """Right hand closed round the thick handle, back of the hand away from the body, thumb forward."""
    q, g, at, wrap = grip_frame(P)
    d = box(q, at(0.0, g + 0.004, 0.014), (0.063, 0.027, 0.034), 0.026, np.stack([HT, HV, HK], 1))
    d = smin(d, cone(q, (0.3130, 0.840, 0.014), at(0.0, g + 0.012, 0.004), 0.0350, 0.0390), 0.03)
    fi = None
    for f in grip_tubes(P): fi = f if fi is None else smin(fi, f, 0.0080)
    d = smin(d, fi, 0.0125)
    th = tube(q, [at(0.014, g + 0.018, -0.006), at(0.016, g * 0.70, -g + 0.006), at(0.010, -g * 0.26, -g - 0.002)], [0.0225, 0.0195, 0.0170], 0.012)
    return smin(d, th, 0.008) * GS


FC, FSC, FR = np.array([0.3127, 0.7140, 0.0200]), 1.48, rot(0, -66, 0)


THUMB_GAP = (FC + FR @ (np.array([0.004, -0.060, 0.0430]) * FSC)) * [-1, 1, 1]


OPEN_C = np.array([0.3127, 0.800, 0.020])
OPEN_FINGERS = [(-0.0318, 0.0146, 0.0130), (-0.0124, 0.0160, 0.0034), (0.0076, 0.0163, 0.0000), (0.0268, 0.0154, 0.0044)]      # along the knuckles to the thumb: place, radius, how much higher it ends


def open_frame(P):
    q = P * np.array([-1, 1, 1], F32)
    return (OPEN_C + ((q - FC) @ FR) / FSC).astype(F32)


def open_tubes(q):
    """Fingers of the left hand: over the knuckle, down, and back into the palm."""
    c = OPEN_C
    return [tube(q, [c + [-0.0070, 0.0040, z * 0.92], c + [0.0068, -0.0320, z], c + [0.0105, -0.0620 + up, z], c + [-0.0100, -0.0885 + up, z], c + [-0.0330, -0.0760 + up, z * 0.98], c + [-0.0320, -0.0530 + up, z * 0.96]],
                 [rr * 0.98, rr * 1.07, rr * 1.04, rr, rr * 0.96, rr * 0.88], 0.008) for z, rr, up in OPEN_FINGERS]


def open_f(P):
    """Left hand: a relaxed fist, its back to the front; the thumb hangs beside the forefinger at the body's side, as painted."""
    c, q = OPEN_C, open_frame(P)
    d = cone(q, c + [0, 0.085, 0.002], c + [0, 0.030, 0.001], 0.0350, 0.0300)
    d = smin(d, box(q, c + [-0.0010, -0.0040, -0.0010], (0.0190, 0.0350, 0.0395), 0.0170), 0.020)                    # back of the hand and palm
    f = None
    for t in open_tubes(q): f = t if f is None else smin(f, t, 0.0048)
    d = smin(d, f, 0.0075)
    th = tube(q, [c + [-0.0040, 0.0060, 0.0260], c + [-0.0030, -0.0240, 0.0460], c + [-0.0040, -0.0520, 0.0560], c + [-0.0100, -0.0780, 0.0530]], [0.0185, 0.0162, 0.0146, 0.0126], 0.010)
    return smin(d, th, 0.0055) * FSC


def creases(tubes, deep):
    """1 in the valley between two fingers, 0 on their backs and away from them."""
    e = np.sort(np.stack(tubes), 0)
    return step(0.0056, 0.0008, e[1] - e[0]) * step(deep, 0.35 * deep, e[0])


def hand_r(P):
    return smin(arm_f(P, 1), grip_f(P), 0.02)


def hand_l(P):
    return smin(arm_f(P, -1), open_f(P), 0.02)


def arm_paint(P, N):
    """The skin of the face, a little redder at the hands."""
    c = col(P, SKIN) * (1 + 0.014 * fbm(P, 20, 2, 91)[:, None])
    c = mix(c, hexc('bc6243'), 0.42 * step(0.84, 0.70, P[:, 1]))
    c = mix(c, hexc('8a3c22'), 0.42 * np.where(P[:, 0] < 0, creases(open_tubes(open_frame(P)), 0.0070) * step(-0.022, -0.040, open_frame(P)[:, 1] - OPEN_C[1]), creases(grip_tubes(P), 0.0085)))
    return mix(c, hexc('772e18'), 0.45 * CONTACT * gauss(P, THUMB_GAP, (0.014, 0.034, 0.024)))         # the gap between thumb and fingers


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
    c = col(P, hexc('45444a')) * (1 + 0.09 * fbm(P, 14, 3, 101)[:, None])
    e = np.sort(np.stack([np.abs(q[:, 0]) - HB[0], np.abs(q[:, 1]) - HB[1], np.abs(q[:, 2]) - HB[2]], 1), 1)
    c = mix(c, hexc('85786a'), 0.45 * step(-0.026, -0.010, e[:, 1]))                                  # worn edges
    scr = step(0.80, 0.92, noise(q * np.array([30, 8, 30], F32), 1.0, 103))
    return mix(c, hexc('8b8680'), 0.18 * scr)


HEND = np.array([0.2150, 0.6880, 0.2190])      # lower end of the handle, in front of the apron and beside the pliers


def handle_f(P):
    t = np.linspace(0, 1, 9)[:, None]
    low = (1 - t) ** 2 * SOCK + 2 * t * (1 - t) * (SOCK - HLOW * 0.075) + t * t * HEND
    d = smin(cone(P, SOCK, SOCK + HD * 0.300, HRAD, HRAD * 1.06), tube(P, low, [HRAD] * 8 + [HRAD * 1.02], 0.01), 0.02)
    d = smin(d, cone(P, SOCK + HD * 0.28, SOCK + HD * 0.420, HRAD * 1.04, HRAD * 0.98), 0.01)
    return d + 0.0020 * noise(P * np.array([10, 40, 10], F32), 1.0, 115)


def handle_paint(P, N):
    s = (P - SOCK.astype(F32)) @ HD.astype(F32)
    c = col(P, hexc('53301e')) * (1 + 0.12 * noise(P * np.array([60, 60, 12], F32), 1.0, 111)[:, None])
    return mix(c, hexc('2b2015'), 0.45 * step(-0.030, -0.070, s))                                      # the lower end is darker with use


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
    [(-0.0400, 1.6370, 0.1440), (-0.0550, 1.6410, 0.1393), (-0.0710, 1.6395, 0.1331), (-0.0855, 1.6310, 0.1269), (-0.0960, 1.6180, 0.1170)],
    [(0.0420, 1.6370, 0.1490), (0.0570, 1.6410, 0.1435), (0.0730, 1.6395, 0.1391), (0.0875, 1.6310, 0.1319), (0.0980, 1.6180, 0.1240)])]                       # near and far, as in the painting, a little higher at the inner ends


def brow_line(P):
    r, t = zip(*[along(P, b) for b in BROWS])
    return np.where(P[:, 0] < 0, r[0], r[1]), np.where(P[:, 0] < 0, t[0], t[1])


def brow_f(P):
    """Thick brows, flat on the forehead, high and thick at the nose and falling outwards: kind, also from the game camera 40 degrees above."""
    r, t = brow_line(P)
    s = head_f(P)
    side = np.sqrt(np.maximum(r ** 2 - s ** 2, 0))
    return (np.hypot(side, s * 2.5) - np.interp(t, [0, 0.15, 0.40, 0.75, 1], [0.0150, 0.0170, 0.0163, 0.0130, 0.0080])) * 0.60


def brow_paint(P, N):
    _, t = brow_line(P)
    return mix(col(P, BROW), hexc('43230f'), 0.6 * step(0.35, 1.0, t))


def world(q):
    """A point of the unscaled head space in the world."""
    return HTOP + (np.asarray(q, float) - HTOP) * HS


class Eyes:
    """Two domes on the face, made like Simm's: the iris fills the whole eye, the same lights in both, both look straight ahead."""
    name = 'eyes'
    specs = [eyes.seat(big(face_f), *world([k * EYE_AT[0], EYE_AT[1], 0])[:2], *(np.array(EYE_HALF) * HS[:2]), rest=0.965, na=44, nr=9) for k in (-1, 1)]
    picture = eyes.picture(wide=1.04, pupil=0.52, iris='34180c', glow='8a4c26', spark=0.62, dim=0.70)
    V, N, T, UV = eyes.domes(specs)


def flat(h):
    k = hexc(h)
    return lambda P, N: col(P, k)


# ================================================================ parts
A = 0.47
parts = [
    Part('head', lambda P: smin(big(head_f)(P), throat_f(P), 0.030), (-0.255, 1.18, -0.225), (0.255, 1.84, 0.260), 0.0036 * Q, 12400, bigp(head_paint), texel=2.0, group=head_regions, care=lambda p: lips(hs(p))),
    Part('brows', big(brow_f), (-0.150, 1.58, 0.03), (0.150, 1.70, 0.200), 0.0022 * Q, 1800, bigp(brow_paint), texel=1.4),
    Part('shirt', shirt_f, (-A, 0.78, -0.24), (A, 1.44, 0.25), 0.0070 * Q, 6800, shirt_paint),
    Part('arm_r', hand_r, (0.17, 0.64, -0.15), (0.46, 1.16, 0.18), 0.0046 * Q, 5000, arm_paint, texel=1.15, loose=True),
    Part('arm_l', hand_l, (-0.46, 0.53, -0.13), (-0.17, 1.16, 0.17), 0.0046 * Q, 5000, arm_paint, texel=1.15, loose=True),
    Part('trousers', hips_f, (-0.29, 0.185, -0.22), (0.29, 0.92, 0.22), 0.0070 * Q, 3300, hips_paint, texel=0.85),
    Part('boots', boot_f, (-0.34, 0.00, -0.16), (0.34, 0.30, 0.28), 0.0055 * Q, 3600, boot_paint),
    Part('soles', sole_f, (-0.34, -0.01, -0.18), (0.34, 0.05, 0.30), 0.0045 * Q, 1500, sole_paint, texel=0.8),
    Part('laces', laces_f, (-0.30, 0.10, 0.00), (0.30, 0.24, 0.26), 0.0021 * Q, 2000, flat('6c4520'), texel=0.8),
    Part('apron', leather_f, (-0.38, 0.37, -0.26), (0.38, 1.24, 0.33), 0.0056 * Q, 6900, leather_paint, texel=1.25),
    Part('straps', straps_f, (-0.23, 0.80, -0.27), (0.23, 1.42, 0.27), 0.0052 * Q, 1700, straps_paint),
    Part('buckles', buckles_f, (-0.20, 1.12, 0.10), (0.20, 1.20, 0.28), 0.0028 * Q, 560, buckles_paint, mat='steel'),
    Part('pocket', pocket_f, (-0.31, 0.50, 0.04), (0.05, 0.86, 0.34), 0.0046 * Q, 1900, pocket_paint, texel=1.3),
    Part('lip', lip_f, (-0.31, 0.72, 0.02), (0.10, 0.84, 0.36), 0.0036 * Q, 1000, lip_paint, texel=1.2),
    Part('pegs', pegs_f, (-0.26, 0.74, 0.08), (0.04, 0.88, 0.34), 0.0032 * Q, 500, pegs_paint, texel=0.9),
    Part('studs', studs_f, (-0.27, 0.74, 0.08), (0.02, 0.82, 0.36), 0.0026 * Q, 160, flat('6e5236'), texel=0.6),
    Part('tools', tools_f, (-0.21, 0.52, 0.08), (0.24, 1.08, 0.36), 0.0034 * Q, 3600, steel_paint, mat='steel'),
    Part('hafts', hafts_f, (-0.18, 0.76, 0.08), (0.14, 0.97, 0.36), 0.0034 * Q, 700, hafts_paint, texel=0.9),
    Part('loop', loop_f, (0.02, 0.71, 0.08), (0.22, 0.79, 0.36), 0.0030 * Q, 500, flat('3a1a0a'), texel=0.7, loose=True),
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
    if p.name == 'head':
        p.ao = p.ao * (1 - inside(hs(p.fine.V)))                                                # the paint of the mouth already says how deep it is
    p.strength = 0.55 if p.name in ('head', 'brows', 'arm_l', 'arm_r') else 1.0      # cloth and leather take the deep warm shade of the painting, skin a light one
print(f'{time.time() - t0:5.1f}s occlusion')


# ---------------------------------------------------------------- lids with a blink shape
def beside_eye(i, turn):
    """Atlas place of the skin beside an eye, so that its lid goes on in that colour."""
    e, c = Eyes.specs[i]['edge'], Eyes.specs[i]['c']
    return spot('head', c + (e[int(round((90 - np.degrees(turn)) / 5)) % 72] - c) * 1.22)


def spot(name, p):
    """Atlas place of the painted point nearest to p."""
    q = NAMES[name]
    t = np.argmin(np.linalg.norm(q.V[q.T].mean(1) - np.asarray(p), axis=1))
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
        P[:, 1] = P[:, 1] + (np.sign(v) * shut(v, a, rest) - v) * step(0.05, 0.08, P[:, 2])
        return HTOP + (P - HTOP) * HS
    V = np.asarray(V, float)
    e = 2e-5
    grow = (go(V + [0, e, 0]) - go(V - [0, e, 0]))[:, 1] / (2 * e)
    M = np.asarray(N, float) / np.stack([np.ones(len(V)), np.clip(grow, 0.15, 5), np.ones(len(V))], 1)
    return go(V).astype(F32), (M / np.linalg.norm(M, axis=1, keepdims=True)).astype(F32)


def skin_light(V):
    """Normals of the face as if it had no mouth, and where they hold: lips and mouth take the light of the skin around them."""
    return normals(lambda P: head_f(hs(P), True), V, 0.0020), inside(hs(V))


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
        jw = np.maximum(jw, low * step(1.33, 1.372, y) * step(MW + 0.016, MW - 0.015, ax))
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
    if n in ('boots', 'soles', 'laces'):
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
                p.light = touches(q['at'], q['r'], q.get('lines', ()), grain=0)                      # a layer of its own: the texture of the model holds no light
if '--shape' in sys.argv:
    save_shape(out.replace('.glb', '_shape.npz'), parts + [Eyes], weights, [j['nodes'][k]['name'] for k in j['skins'][0]['joints']])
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
mats = dict(main=g.material('Bronkings_painted', tex=ti, rough=0.86), steel=g.material('Bronkings_steel', tex=ti, rough=0.52))
prims, counts = [], {}
WEIGHTS = {p.name: weights(p) for p in parts}
for p in parts:
    if p.name == 'head':
        relax(p, *settled(p.V, p.N), own=skin_light(p.V))
for m in ('main', 'steel'):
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
par = next(i for i, n in enumerate(g.j['nodes']) if mesh_node in n.get('children', []))
lm = g.material('Bronkings_lids', tex=ti, rough=0.86, two_sided=True)
counts['eyes'], counts['lids'] = eyes.put(g, Eyes.specs, J['head'], 0, par, 'bronkings', Eyes.picture, lids=(lm, beside_eye, spot('brows', world(BROWS[1][5]))),
                                          around=lambda V: normals(lambda P: face_f(hs(P)), V, 0.004))
g.save(out)
json.dump(dict(parts=counts, triangles=sum(counts.values()), texture=size), open(out.replace('.glb', '_parts.json'), 'w'), indent=1)
print(f'{time.time() - t0:5.1f}s', sum(counts.values()), 'triangles', counts)
