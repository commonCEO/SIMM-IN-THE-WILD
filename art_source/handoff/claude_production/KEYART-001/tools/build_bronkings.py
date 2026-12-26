"""Bronkings, sculpted in code after the approved painting and bound to the original 18-bone rig.

Run: python3 build_bronkings.py <bronkings_original_rig.glb> <out.glb> [--quick]
The joints, skin, inverse bind matrices, idle, talk and sockets are copied byte for byte from the original file.
"""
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
SOCK = np.array([0.3127, 0.7765, 0.0275])

SKIN = hexc('ee9c66')
BLUSH = hexc('d65f36')
SHIRT = hexc('dbb47e')
LEATHER = hexc('4b2715')
LEATHER_D = hexc('411e0c')
TAN = hexc('582a10')
TROUSER = hexc('282018')
BOOT = hexc('30180b')
SOLE = hexc('3f2618')
STEEL = hexc('7b8085')
WOOD = hexc('5e3a24')
BROW = hexc('2a1a13')


def col(P, c):
    return np.repeat(np.asarray(c, F32)[None], len(P), 0)


def mix(a, b, t):
    return a * (1 - t[:, None]) + np.asarray(b, F32) * t[:, None]


def gauss(P, c, r):
    return np.exp(-(((P - np.asarray(c, F32)) / np.asarray(r, F32)) ** 2).sum(1))


# ================================================================ head
HS, HTOP = np.array([1.14, 0.99, 1.07]), np.array([0.0, 1.747, -0.005])      # a round head on a short neck, as painted


def hs(P):
    """World point to the unscaled head space."""
    return (HTOP + (P - HTOP) / HS).astype(F32)


def big(f):
    return lambda P: f(hs(P)) * float(HS.min())


def bigp(f):
    return lambda P, N: f(hs(P), N)


EYE = np.array([0.0575, 1.5830, 0.1165])
EYE_R = np.array([0.0285, 0.0375, 0.0330])
MW = 0.0750                       # half width of the smile
BY = 0.812                        # height of the belt


def mouth_edges(x):
    u = np.clip(np.abs(x) / MW, 0, 1.3)
    return 1.4850 + 0.0240 * u ** 2.0, 1.4560 + 0.0530 * u ** 2.1


def mouth_cut(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    yu, yl = mouth_edges(x)
    d = np.maximum(y - yu, yl - y) * 0.75
    return smax(d, 0.105 - z, 0.01)


def skull(P):
    M = mirror(P)
    d = ellipsoid(M, (0, 1.588, -0.010), (0.148, 0.159, 0.160))
    d = smin(d, ellipsoid(M, (0, 1.474, 0.010), (0.146, 0.101, 0.134)), 0.075)
    d = smin(d, ellipsoid(M, (0, 1.414, 0.056), (0.086, 0.042, 0.064)), 0.055)
    return d


def ear_f(M):
    """Ears that stand out as painted, with a thick rim round a shallow cup."""
    Re = rot(0, 46, -10)
    e = ellipsoid(M, (0.1730, 1.548, -0.004), (0.0215, 0.0650, 0.0510), Re)
    e = smin(e, ellipsoid(M, (0.1590, 1.503, 0.002), (0.0150, 0.0210, 0.0200), Re), 0.015)
    e = smax(e, -ellipsoid(M, (0.1865, 1.553, 0.0165), (0.0125, 0.0375, 0.0235), Re), 0.012)
    return smin(e, ellipsoid(M, (0.1510, 1.533, 0.018), (0.012, 0.014, 0.010)), 0.010)


def head_f(P):
    M = mirror(P)
    d = skull(P)
    d = smin(d, ellipsoid(M, (0.083, 1.507, 0.092), (0.049, 0.039, 0.046)), 0.040)      # cheeks, lifted by the smile
    d = smax(d, -ellipsoid(M, EYE + [0.0, 0.002, 0.043], (0.041, 0.046, 0.030)), 0.024)  # soft eye sockets
    d = smin(d, ellipsoid(M, (0.058, 1.5395, 0.133), (0.034, 0.0120, 0.0150)), 0.016)    # smiling lower lid
    d = smin(d, cone(M, (0, 1.580, 0.140), (0, 1.548, 0.157), 0.008, 0.015), 0.030)      # nose
    d = smin(d, ellipsoid(M, (0, 1.5365, 0.1640), (0.0290, 0.0240, 0.0265)), 0.016)
    d = smin(d, sphere(M, (0.0235, 1.5300, 0.1530), 0.0135), 0.012)
    yu, yl = mouth_edges(P[:, 0])
    s = skull(P)
    lip = np.hypot(np.minimum(np.abs(P[:, 1] - (yl - 0.005)), 1), s - 0.003) - 0.0085
    lip = np.where((np.abs(P[:, 0]) < MW) & (P[:, 2] > 0.05), lip + 0.16 * np.maximum(np.abs(P[:, 0]) - 0.036, 0), 1)
    d = smin(d, lip, 0.016)
    d = smin(d, sphere(M, (0.0890, 1.4960, 0.1130), 0.0120), 0.020)                       # smile cushions
    d = smax(d, -mouth_cut(P), 0.005)
    # neck
    d = smin(d, cone(M, (0, 1.235, -0.014), (0, 1.41, -0.006), 0.096, 0.092), 0.035)
    return smin(d, ear_f(M), 0.014)


def head_paint(P, N):
    M = mirror(P)
    c = col(P, SKIN) * (1 + 0.016 * fbm(P, 22, 2, 3)[:, None])
    c = mix(c, hexc('f4b27c'), 0.7 * step(1.60, 1.72, P[:, 1]))
    c = mix(c, BLUSH, 0.80 * gauss(M, (0.092, 1.510, 0.115), (0.037, 0.029, 0.050)))
    c = mix(c, BLUSH, 0.45 * gauss(M, (0.0, 1.533, 0.190), (0.034, 0.026, 0.034)))
    c = mix(c, hexc('dc6a3a'), 0.56 * step(0.010, 0.001, ear_f(M)) * step(0.138, 0.158, M[:, 0]))
    c = mix(c, hexc('c4703f'), 0.35 * step(1.40, 1.30, P[:, 1]))
    c = mix(c, hexc('c67c4e'), 0.30 * gauss(M, (0.058, 1.612, 0.140), (0.045, 0.016, 0.05)))
    yu, yl = mouth_edges(P[:, 0])
    near = np.maximum(P[:, 1] - yu, yl - P[:, 1])
    lips = step(0.0125, 0.002, np.abs(near)) * step(0.09, 0.11, P[:, 2]) * step(MW + 0.010, MW - 0.002, M[:, 0])
    c = mix(c, hexc('ab4527'), 0.78 * lips)
    c = mix(c, hexc('8f3a20'), 0.35 * gauss(M, (0.0780, 1.4965, 0.130), (0.0060, 0.0070, 0.03)))
    inside = step(0.001, -0.004, near) * step(0.08, 0.10, P[:, 2]) * step(MW + 0.004, MW - 0.004, M[:, 0])
    c = mix(c, hexc('5c1f1a'), inside)
    return c


def teeth_f(P):
    yu, yl = mouth_edges(P[:, 0])
    s = skull(P)
    band = np.abs(s + 0.0115) - 0.0060
    v = np.maximum(P[:, 1] - (yu + 0.006), (yu - 0.0105) - P[:, 1])
    v = np.maximum(v, np.abs(P[:, 0]) - 0.0540)
    return smax(smax(band, v, 0.004), 0.05 - P[:, 2], 0.004)


def tongue_f(P):
    return ellipsoid(P, (0, 1.4530, 0.108), (0.040, 0.014, 0.032))


# ================================================================ clothes
def torso(P):
    M = mirror(P)
    S = M / np.array([1.30, 1.0, 1.0], F32)
    d = cone(S, (0, 1.120, -0.006), (0, 0.862, 0.012), 0.168, 0.187)
    d = smin(d, cone(M, (0.05, 1.262, -0.014), (0.205, 1.176, -0.004), 0.066, 0.076), 0.07)
    return d


SH_A, SH_B = np.array([0.2440, 1.1830, 0.0]), np.array([0.3190, 1.0200, 0.004])
SH_D = (SH_B - SH_A) / np.linalg.norm(SH_B - SH_A)


def folds(P):
    q = P * np.array([9.0, 22.0, 9.0], F32)
    return 0.0045 * noise(q, 1.0, 5) + 0.0025 * noise(q, 2.1, 9)


def shirt_f(P):
    M = mirror(P)
    d = torso(P)
    sl = cone(M, SH_A, SH_B + SH_D * 0.03, 0.079, 0.087)
    along = (M - SH_B.astype(F32)) @ SH_D.astype(F32)
    d = smin(d, sl, 0.045) + folds(P) * step(1.30, 1.22, P[:, 1])
    d = smax(d, np.where(M[:, 0] > 0.20, along, -1), 0.008)                                 # sleeve end
    hole = cone(M, SH_B - SH_D * 0.02, SH_B + SH_D * 0.08, 0.066, 0.070)
    d = smax(d, -hole, 0.006)
    d = smin(d, ring(M, SH_B - SH_D * 0.008, SH_D, 0.0775, 0.0195, 1.75), 0.006)          # rolled cuff
    d = smin(d, ring(M, SH_B - SH_D * 0.046, SH_D, 0.0815, 0.0095, 1.3), 0.006)
    d = smin(d, cone(M, (0, 1.205, -0.010), (0, 1.318, -0.012), 0.142, 0.108), 0.045)      # the shirt rises to the collar
    d = smax(d, P[:, 1] + 0.24 * P[:, 2] - 1.330, 0.010)
    d = smin(d, ring(M, (0, 1.327, -0.0115), (0, 1, 0.24), 0.1055, 0.0155, 1.25), 0.010)  # collar right under the chin
    d = smax(d, -cone(M, (0, 1.330, -0.011), (0, 1.50, -0.011), 0.086, 0.10), 0.006)
    return smax(d, 0.80 - P[:, 1], 0.01)


def shirt_paint(P, N):
    c = col(P, SHIRT) * (1 + 0.030 * fbm(P, 16, 3, 11)[:, None])
    c = mix(c, hexc('b08a58'), 0.40 * step(0.15, -0.6, N[:, 1]))
    M = mirror(P)
    along = (M - SH_B.astype(F32)) @ SH_D.astype(F32)
    cuff = step(-0.042, -0.036, along) * step(0.22, 0.24, M[:, 0])
    c = mix(c, hexc('e6cb9c'), 0.6 * cuff)
    return c


def hips_f(P):
    M = mirror(P)
    d = ellipsoid(M, (0, 0.765, 0.002), (0.222, 0.135, 0.176))
    d = smin(d, cone(M, (0.108, 0.715, 0.0), (0.140, 0.44, 0.008), 0.116, 0.098), 0.035)
    d = smin(d, cone(M, (0.140, 0.44, 0.006), (0.1425, 0.232, -0.0140), 0.100, 0.0985), 0.02)
    d = d + 0.0050 * noise(P * np.array([10, 24, 10], F32), 1.0, 21) * step(0.62, 0.40, P[:, 1])
    d = smax(d, 0.208 - P[:, 1], 0.006)
    return smin(d, ring(M, (0.1425, 0.222, -0.0150), (0, 1, 0), 0.0880, 0.0195, 1.35), 0.006)


def hips_paint(P, N):
    c = col(P, TROUSER) * (1 + 0.06 * fbm(P, 18, 3, 23)[:, None])
    return mix(c, hexc('453d30'), 0.6 * step(0.252, 0.244, P[:, 1]))


TOE = rot(0, 9, 0)
FS = 1.10                         # the painted boots are large


def foot(P):
    M = mirror(P)
    return local(M, (0.1430, 0, -0.004), TOE) / np.array([FS, 1.04, FS], F32)


def boot_q(q):
    d = cone(q, (0, 0.238, -0.012), (0, 0.105, -0.008), 0.0800, 0.0760)
    d = smin(d, ellipsoid(q, (0.004, 0.082, 0.070), (0.076, 0.066, 0.118)), 0.035)
    d = smin(d, ellipsoid(q, (0.006, 0.076, 0.128), (0.079, 0.058, 0.074)), 0.03)
    d = smin(d, ellipsoid(q, (0, 0.066, -0.036), (0.068, 0.062, 0.064)), 0.03)
    d = smin(d, ring(q, (0, 0.232, -0.012), (0, 1, 0), 0.0770, 0.0105, 1.3), 0.006)
    d = smin(d, np.abs(np.maximum(d, np.abs(q[:, 2] - 0.090 - 0.16 * (q[:, 1] - 0.08)) - 0.003)) - 0.0022, 0.004)  # toe seam
    return smax(d, 0.026 - q[:, 1], 0.006)


def boot_f(P):
    return boot_q(foot(P))


def on_boot(x, y, lift):
    z = np.linspace(0.02, 0.24, 441).astype(F32)
    d = boot_q(np.stack([np.full(441, x, F32), np.full(441, y, F32), z], 1)) - lift
    return np.array([x, y, z[np.flatnonzero(d < 0)[-1]]])


def boot_paint(P, N):
    q = foot(P)
    c = col(P, BOOT) * (1 + 0.10 * fbm(P, 20, 3, 31)[:, None])
    c = mix(c, hexc('74431f'), 0.45 * step(0.3, 0.95, N[:, 1]) * step(0.06, 0.13, q[:, 2]))
    c = mix(c, hexc('241107'), 0.8 * step(0.006, 0.002, np.abs(q[:, 2] - 0.090 - 0.16 * (q[:, 1] - 0.08))) * step(0.05, 0.06, q[:, 1]))
    return c


def sole_f(P):
    q = foot(P)
    f2 = np.stack([q[:, 0], np.zeros(len(q), F32), q[:, 2]], 1)
    w = ellipsoid(f2, (0.006, 0, 0.122), (0.0845, 1.0, 0.0860))
    w = smin(w, ellipsoid(f2, (0.004, 0, 0.060), (0.0740, 1.0, 0.1050)), 0.03)
    w = smin(w, ellipsoid(f2, (0, 0, -0.036), (0.0735, 1.0, 0.0700)), 0.03)
    d = smax(w, np.abs(q[:, 1] - 0.0165) - 0.0165, 0.009)
    return smax(d, -smax(np.abs(q[:, 2] + 0.002) - 0.012, q[:, 1] - 0.008, 0.004), 0.003)


LACES = [[on_boot(t * 0.034, y + 0.010 * t * k, 0.0015) for t in (-1.0, -0.55, 0.0, 0.55, 1.0)] for y, k in ((0.142, 1), (0.142, -1), (0.170, 1), (0.170, -1), (0.198, 1), (0.198, -1))]


def laces_f(P):
    q = foot(P)
    d = None
    for c in LACES:
        e = tube(q, c, [0.0046] * 5, 0.002)
        d = e if d is None else np.minimum(d, e)
    return d


# ---- apron
def env(P):
    """Body envelope the apron lies on."""
    M = mirror(P)
    t = torso(P)
    S = M / np.array([1.32, 1.0, 1.0], F32)
    sk = cone(S, (0, 0.830, 0.014), (0, 0.42, 0.034), 0.178, 0.206)
    sk = smax(sk, P[:, 1] - 0.905, 0.05)
    return smin(t, sk, 0.05)


def over(z):
    """How far belts stand off the body: on the shirt at the back, on the apron in front."""
    return 0.0135 + 0.0195 * step(-0.105, -0.045, z)


def bib_half(y):
    return lerp(0.142, 0.205, step(1.13, 0.950, y)) + 0.16 * step(0.866, 0.826, y)


def apron_region(P):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    side = (x - bib_half(y)) * 0.8
    front = (-0.055 - 0.05 * step(0.85, 0.45, y)) - z
    low = (0.422 - 0.018 * np.cos(np.clip(P[:, 0] / 0.29, -1, 1) * np.pi / 2)) - y
    top = y - (1.160 + 0.020 * (x / 0.15) ** 2)
    return smax(smax(side, front, 0.02), smax(low, top, 0.02), 0.03)


def apron_f(P):
    e = env(P) + 0.0035 * noise(P * np.array([13, 5, 13], F32), 1.0, 41) * step(0.95, 0.60, P[:, 1])
    return smax(np.abs(e - 0.0165) - 0.0085, apron_region(P), 0.010)


def dash(s, period, duty):
    f = np.abs(((s / period) % 1.0) - 0.5) * 2
    return step(duty + 0.12, duty - 0.12, f)


def apron_paint(P, N):
    r = apron_region(P)
    c = col(P, LEATHER) * (1 + 0.13 * fbm(P, 9, 3, 43)[:, None] + 0.05 * fbm(P, 60, 2, 44)[:, None])
    c = mix(c, hexc('8a4d2b'), 0.36 * step(0.80, 1.10, P[:, 1]))
    c = mix(c, LEATHER_D, 0.5 * step(0.58, 0.43, P[:, 1]))
    c = mix(c, hexc('b9794a'), 0.65 * step(-0.010, -0.001, r))
    s = P[:, 0] * 1.0 + P[:, 1] * 1.0
    st = step(0.0032, 0.0016, np.abs(r + 0.0215)) * dash(np.where(np.abs(N[:, 0]) > 0.85, P[:, 1], s), 0.0150, 0.55)
    c = mix(c, hexc('d59f63'), 0.85 * st)
    return mix(c, LEATHER_D, 0.45 * step(0.007, 0.003, np.abs(r + 0.0215)) * (1 - st))


def belt_f(P):
    e = env(P)
    y0 = BY + 0.012 * np.abs(P[:, 0]) / 0.25
    return smax(np.abs(e - over(P[:, 2])) - 0.0075, np.abs(P[:, 1] - y0) - 0.0245, 0.008)


def belt_paint(P, N):
    y0 = BY + 0.012 * np.abs(P[:, 0]) / 0.25
    v = np.abs(P[:, 1] - y0)
    c = col(P, hexc('5e321c')) * (1 + 0.10 * fbm(P, 14, 3, 51)[:, None])
    c = mix(c, hexc('8a5030'), 0.7 * step(0.017, 0.023, v))
    ang = np.arctan2(P[:, 0], P[:, 2])
    return mix(c, hexc('c98f58'), 0.8 * step(0.0028, 0.0012, np.abs(v - 0.0150)) * dash(ang, 0.062, 0.55))


def strap_x(P):
    y, z = P[:, 1], P[:, 2]
    f = lerp(0.129, 0.118, step(1.12, 1.25, y))
    b = 0.118 - 0.156 * step(1.25, 0.88, y)
    return np.where(z > 0.0, f, b)


def straps_f(P):
    M = mirror(P)
    s = torso(P)
    x = np.abs(M[:, 0] - strap_x(P))
    x = np.where(P[:, 2] > 0, x, np.minimum(np.abs(P[:, 0] - strap_x(P)), np.abs(-P[:, 0] - strap_x(P))))
    r = smax(x - 0.0260, np.where(P[:, 2] > 0, 1.128, BY + 0.015) - P[:, 1], 0.01)
    return smax(np.abs(s - (0.0110 + 0.0155 * step(1.20, 1.12, P[:, 1]) * (P[:, 2] > 0))) - 0.0075, r * 0.85, 0.007)


def straps_paint(P, N):
    x = np.minimum(np.abs(np.abs(P[:, 0]) - strap_x(P)), np.abs(-np.abs(P[:, 0]) - strap_x(P)))
    c = col(P, hexc('6d3b21')) * (1 + 0.10 * fbm(P, 14, 3, 57)[:, None])
    c = mix(c, hexc('a96f43'), 0.6 * step(0.019, 0.024, x))
    return mix(c, hexc('cf975e'), 0.8 * step(0.0026, 0.0012, np.abs(x - 0.0175)) * dash(P[:, 1] + P[:, 2], 0.0145, 0.55))


def on_apron(x, y, lift=0.025):
    """Point on the apron front at x, y."""
    z = np.linspace(0.05, 0.35, 601).astype(F32)
    d = env(np.stack([np.full(601, x, F32), np.full(601, y, F32), z], 1)) - lift
    return np.array([x, y, z[np.argmin(np.abs(d))]])


def buckles_f(P):
    M = mirror(P)
    c = on_apron(0.128, 1.128, 0.036)
    R = rot(-14, 14, 0)
    q = local(M, c, R)
    d = np.hypot(np.maximum(np.abs(q[:, 0]) - 0.021, np.abs(q[:, 1]) - 0.017), 0) * np.sign(np.maximum(np.abs(q[:, 0]) - 0.021, np.abs(q[:, 1]) - 0.017))
    d = np.hypot(np.abs(d), q[:, 2]) - 0.0052
    return smin(d, cone(q, (0, -0.017, 0.001), (0, 0.017, 0.004), 0.0036, 0.0036), 0.004)


def pouch_region(P, x0, y0, hw, hh, r):
    dx, dy = np.abs(P[:, 0] - x0) - (hw - r), np.abs(P[:, 1] - y0) - (hh - r)
    return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r


PX, PY = -0.082, 0.638


def pouch_f(P):
    e = env(P) - 0.0230
    r = pouch_region(P, PX, PY, 0.096, 0.118, 0.034)
    puff = 0.040 * (1 - np.clip(-r / 0.05, 0, 1) * 0) - 0.010 * step(-0.03, 0.0, r)
    d = smax(smax(e - puff, -0.012 - e, 0.010), r, 0.020)
    rf = pouch_region(P, PX, PY + 0.082, 0.102, 0.050, 0.030)
    flap = smax(smax(e - 0.050, 0.020 - e, 0.006), rf, 0.012)
    d = np.minimum(d, flap)
    return smin(d, ellipsoid(P, on_apron(PX, PY + 0.055, 0.076), (0.011, 0.011, 0.007)), 0.003)


def pouch_paint(P, N):
    r = pouch_region(P, PX, PY, 0.096, 0.118, 0.034)
    rf = pouch_region(P, PX, PY + 0.082, 0.102, 0.050, 0.030)
    c = col(P, TAN) * (1 + 0.11 * fbm(P, 12, 3, 61)[:, None])
    c = mix(c, hexc('84481e'), 0.6 * step(-0.012, -0.002, rf))
    c = mix(c, hexc('4e2810'), 0.5 * step(0.012, 0.0, np.abs(rf)) * step(0.0, -0.006, P[:, 1] - (PY + 0.034)))
    s = P[:, 0] + P[:, 1]
    c = mix(c, hexc('e0b274'), 0.8 * step(0.0030, 0.0014, np.abs(r + 0.013)) * dash(s, 0.0150, 0.55) * step(0.0, 0.004, rf))
    c = mix(c, hexc('e0b274'), 0.8 * step(0.0030, 0.0014, np.abs(rf + 0.011)) * dash(s, 0.0150, 0.55))
    k = on_apron(PX, PY + 0.055, 0.076)
    return mix(c, hexc('c9a24a'), step(0.0135, 0.0120, np.linalg.norm((P - k.astype(F32))[:, :2], axis=1)))


# ---- hand tools in the belt
def spanner(P, a, b, r, ringed):
    a, b = np.asarray(a, float), np.asarray(b, float)
    ax = (b - a) / np.linalg.norm(b - a)
    side = np.cross(ax, [0, 0, 1.0])
    side /= np.linalg.norm(side)
    nrm = np.cross(side, ax)
    q = P - a.astype(F32)
    u, v, w = q @ side.astype(F32), q @ ax.astype(F32), q @ nrm.astype(F32)
    L = np.linalg.norm(b - a)
    q = np.stack([u, v, w], 1)
    d = box(q, (0, L * 0.5, 0), (r * 0.62, L * 0.5, r * 0.42), r * 0.35)
    hd = cyl(q, (0, L, -r * 0.55), (0, L, r * 0.55), r * 1.75, r * 0.35)
    hole = cyl(q, (0, L + (0 if ringed else r * 0.75), -r * 3), (0, L + (0 if ringed else r * 0.75), r * 3), r * 0.85)
    if not ringed:
        hole = np.minimum(hole, box(q, (0, L + r * 1.9, 0), (r * 0.80, r * 1.2, r * 3)))
    return smin(d, smax(hd, -hole, r * 0.2), r * 0.4)


def tools_f(P):
    a, b = on_apron(-0.055, BY, 0.042), on_apron(-0.076, BY + 0.122, 0.062)
    d = spanner(P, a, b, 0.0330, False)
    a, b = on_apron(0.062, BY, 0.042), on_apron(0.082, BY + 0.098, 0.060)
    d = np.minimum(d, spanner(P, a, b, 0.0270, True))
    a, b = on_apron(0.008, BY, 0.038), on_apron(0.004, BY + 0.072, 0.050)
    d = np.minimum(d, spanner(P, a, b, 0.0165, True))
    # pliers hanging from the belt
    p = on_apron(0.112, BY - 0.170, 0.052)
    d1 = tube(P, [p + [-0.005, 0.0, 0.0], p + [-0.036, 0.066, 0.002], p + [-0.018, 0.146, -0.004]], [0.0145, 0.0140, 0.0110], 0.005)
    d2 = tube(P, [p + [0.005, 0.0, 0.0], p + [0.038, 0.066, 0.002], p + [0.024, 0.146, -0.004]], [0.0145, 0.0140, 0.0110], 0.005)
    jaw = np.minimum(cone(P, p + [-0.007, 0, 0], p + [-0.007, -0.094, 0.004], 0.0175, 0.0068), cone(P, p + [0.009, 0, 0], p + [0.008, -0.094, 0.004], 0.0175, 0.0068))
    d3 = smin(jaw, cyl(P, p + [0.001, -0.005, -0.013], p + [0.001, -0.005, 0.020], 0.0215, 0.004), 0.005)
    # second long tool beside it
    p2 = on_apron(0.194, BY - 0.145, 0.046)
    d4 = tube(P, [p2 + [0.0, 0.12, 0], p2 + [0.002, 0.0, 0.004], p2 + [0.004, -0.102, 0.004]], [0.0118, 0.0150, 0.0065], 0.003)
    return np.minimum(np.minimum(d, np.minimum(d1, d2)), np.minimum(d3, d4))


def steel_paint(P, N):
    c = col(P, STEEL) * (1 + 0.06 * fbm(P, 40, 2, 71)[:, None])
    c = mix(c, hexc('c4c8c6'), 0.50 * step(0.2, 0.9, N[:, 1]))
    return mix(c, hexc('43474c'), 0.60 * step(0.1, -0.7, N[:, 1]))


def cloth_f(P):
    a = on_apron(-0.212, 0.690, 0.046)
    d = tube(P, [a + [0.016, 0.030, -0.004], a + [-0.004, -0.040, 0.006], a + [-0.002, -0.110, -0.002]], [0.010, 0.036, 0.016], 0.016)
    return smin(d, tube(P, [a + [0.016, 0.030, -0.004], a + [0.020, 0.062, 0.0]], [0.008, 0.006], 0.002), 0.008)


def cloth_paint(P, N):
    return mix(col(P, hexc('7d9a35')), hexc('a9bf4b'), step(-0.2, 0.8, N[:, 1])) * (1 + 0.05 * fbm(P, 30, 2, 81)[:, None])


# ================================================================ arms, hands, hammer
def arm_f(P, s):
    q = P * np.array([s, 1, 1], F32)
    d = cone(q, (0.3080, 1.085, 0.004), (0.3140, 1.000, 0.002), 0.0620, 0.0620)
    d = smin(d, cone(q, (0.3140, 1.000, 0.002), (0.3130, 0.872, 0.014), 0.0640, 0.0510), 0.02)
    return smin(d, ellipsoid(q, (0.3205, 0.962, 0.006), (0.0650, 0.072, 0.064)), 0.03)


HD = np.array([0.55, 0.22, 0.80])
HD = HD / np.linalg.norm(HD)  # handle direction out of the right hand, as painted


GS = 1.30                         # the painted fists are large
HV = np.array([0, 1.0, 0]) - HD * HD[1]
HV = HV / np.linalg.norm(HV)      # up, towards the forearm
HK = np.cross(HV, HD)             # towards the knuckles, away from the body


def grip_f(P):
    """Right hand closed round the handle, back of the hand away from the body, thumb towards the hammer."""
    Q = (SOCK + (P - SOCK) / GS).astype(F32)

    def at(a, b, d):
        return SOCK + HD * a + HV * b + HK * d
    d = box(Q, at(0.0, 0.036, 0.016), (0.052, 0.033, 0.028), 0.024, np.stack([HD, HV, HK], 1))
    d = smin(d, cone(Q, (0.3130, 0.862, 0.014), at(0.0, 0.050, 0.006), 0.0400, 0.0390), 0.03)
    for o, rr in [(0.0440, 0.0172), (0.0150, 0.0186), (-0.0150, 0.0182), (-0.0445, 0.0162)]:
        f = tube(Q, [at(o, 0.024, 0.034), at(o, -0.018, 0.037), at(o, -0.040, 0.006), at(o, -0.020, -0.030)], [rr * 1.05, rr, rr * 0.96, rr * 0.88], 0.010)
        d = smin(d, f, 0.007)
    th = tube(Q, [at(0.040, 0.048, -0.010), at(0.060, 0.018, -0.030), at(0.044, -0.014, -0.044)], [0.0215, 0.0195, 0.0172], 0.012)
    return smin(d, th, 0.010) * GS


def open_f(P):
    """Left hand: loosely closed, palm to the thigh."""
    q = P * np.array([-1, 1, 1], F32)
    c = np.array([0.3127, 0.800, 0.020])
    q = (c + (q - c - [0, -0.012, 0]) / 1.16).astype(F32)
    d = box(q, c + [0.002, 0.008, 0.0], (0.026, 0.042, 0.047), 0.022, rot(0, 0, 4))
    d = smin(d, cone(q, (0.3130, 0.872, 0.010), c + [0, 0.02, 0.0], 0.0420, 0.036), 0.03)
    for z, L, rr in [(-0.036, 0.060, 0.0156), (-0.0125, 0.071, 0.0172), (0.0125, 0.074, 0.0176), (0.0365, 0.066, 0.0166)]:
        a = c + [0.004, -0.026, z]
        d = smin(d, tube(q, [a, a + [0.006, -L * 0.42, 0.002], a + [-0.014, -L * 0.72, 0.002], a + [-0.040, -L * 0.66, 0.0]], [rr * 1.05, rr, rr * 0.97, rr * 0.90], 0.008), 0.007)
    th = tube(q, [c + [-0.004, 0.022, 0.038], c + [-0.016, -0.016, 0.062], c + [-0.026, -0.046, 0.052]], [0.0205, 0.0185, 0.0160], 0.012)
    return smin(d, th, 0.012) * 1.16


def hand_r(P):
    return smin(arm_f(P, 1), grip_f(P), 0.02)


def hand_l(P):
    return smin(arm_f(P, -1), open_f(P), 0.02)


def arm_paint(P, N):
    c = col(P, SKIN * np.array([0.98, 0.92, 0.87], F32)) * (1 + 0.02 * fbm(P, 20, 2, 91)[:, None])
    c = mix(c, hexc('dd946c'), 0.40 * step(0.86, 0.79, P[:, 1]))
    return mix(c, hexc('dc9169'), 0.25 * step(0.2, -0.8, N[:, 1]))


HA = HV                                # long axis of the hammer head, upright across the handle
HW = np.cross(HA, HD)
HC = SOCK + HD * 0.318
HR = np.stack([HD, HA, HW], 1)
HB = (0.128, 0.242, 0.120)              # half sizes of the hammer head


def hammer_head_f(P):
    q = local(P, HC, HR)
    d = box(q, (0, 0, 0), HB, 0.030)
    r = np.maximum(np.abs(q[:, 0]) - HB[0], np.abs(q[:, 2]) - HB[2])
    neck = r + lerp(0.0000, 0.0065, step(0.186, 0.164, np.abs(q[:, 1])))
    return smax(d, neck, 0.006)


def hammer_head_paint(P, N):
    q = local(P, HC, HR)
    c = col(P, hexc('55514f')) * (1 + 0.09 * fbm(P, 14, 3, 101)[:, None])
    e = np.sort(np.stack([np.abs(q[:, 0]) - HB[0], np.abs(q[:, 1]) - HB[1], np.abs(q[:, 2]) - HB[2]], 1), 1)
    c = mix(c, hexc('b9b2a8'), 0.55 * step(-0.030, -0.012, e[:, 1]))                     # worn edges
    c = mix(c, hexc('544d47'), 0.55 * step(0.0055, 0.0015, np.abs(np.abs(q[:, 1]) - 0.175)))
    scr = step(0.80, 0.92, noise(q * np.array([30, 8, 30], F32), 1.0, 103))
    return mix(c, hexc('b3ada5'), 0.35 * scr)


def handle_f(P):
    d = cone(P, SOCK - HD * 0.215, SOCK + HD * 0.385, 0.0340, 0.0310)
    d = smin(d, sphere(P, SOCK - HD * 0.214, 0.0370), 0.012)
    s = (P - SOCK.astype(F32)) @ HD.astype(F32)
    return d - 0.0016 * step(0.150, 0.145, np.abs(s)) * (0.5 + 0.5 * np.sin(s * 420))


def handle_paint(P, N):
    s = (P - SOCK.astype(F32)) @ HD.astype(F32)
    c = col(P, hexc('7a4623')) * (1 + 0.10 * noise(P * np.array([70, 70, 14], F32), 1.0, 111)[:, None])
    return mix(c, hexc('4b2b1a'), step(0.155, 0.145, np.abs(s)))


def brow_f(P):
    M = mirror(P)
    return tube(M, BROW_LINE, np.interp(np.linspace(0, 1, 9), [0, 0.35, 0.7, 1], [0.0128, 0.0168, 0.0156, 0.0078]), 0.004)


def on_head(x, y, lift):
    z = np.linspace(0.02, 0.22, 801).astype(F32)
    d = head_f(np.stack([np.full(801, x, F32), np.full(801, y, F32), z], 1)) - lift
    return np.array([x, y, z[np.flatnonzero(d < 0)[-1]]])


BROWS = [on_head(0.0270, 1.6455, 0.003), on_head(0.0480, 1.6540, 0.003), on_head(0.0730, 1.6520, 0.003), on_head(0.0980, 1.6330, 0.002)]


BROW_LINE = np.stack([np.polyval(np.polyfit([0, 0.33, 0.67, 1], [b[i] for b in BROWS], 3), np.linspace(0, 1, 9)) for i in range(3)], 1)


def eye_f(P):
    return ellipsoid(mirror(P), EYE, EYE_R)


def eye_paint(P, N):
    """Warm white, dark brown iris, one clear light in each eye towards the sun."""
    s = np.where(P[:, 0] >= 0, 1.0, -1.0)
    q = (P - np.stack([s * EYE[0], np.full(len(P), EYE[1]), np.full(len(P), EYE[2])], 1)) / EYE_R
    q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6)
    x, y = q[:, 0] + s * 0.07, q[:, 1] - 0.02
    front = step(0.0, 0.1, q[:, 2])
    r = np.hypot(x, y * 0.94)
    c = col(P, hexc('fdf3e2'))
    c = mix(c, hexc('c9a486'), 0.50 * step(0.35, 0.90, q[:, 1]))
    c = mix(c, hexc('2c170d'), front * step(0.900, 0.860, r))
    c = mix(c, hexc('7d481f'), front * step(0.74, 0.52, r) * step(0.20, -0.60, y))
    c = mix(c, hexc('100806'), front * step(0.520, 0.470, r))
    hl = np.hypot(x + 0.24, y - 0.30)
    c = mix(c, hexc('ffffff'), front * step(0.205, 0.165, hl))
    hl2 = np.hypot(x - 0.24, y + 0.30)
    return mix(c, hexc('f0c99a'), front * 0.8 * step(0.115, 0.075, hl2))


def flat(h):
    k = hexc(h)
    return lambda P, N: col(P, k)


# ================================================================ parts
A = 0.42
parts = [
    Part('head', big(head_f), (-0.250, 1.15, -0.215), (0.250, 1.77, 0.255), 0.0046 * Q, 10600, bigp(head_paint), texel=1.7),
    Part('eyes', big(eye_f), (-0.115, 1.50, 0.070), (0.115, 1.630, 0.185), 0.0036 * Q, 1300, bigp(eye_paint), texel=3.0, mat='eye'),
    Part('brows', big(brow_f), (-0.140, 1.58, 0.05), (0.140, 1.68, 0.200), 0.0036 * Q, 760, flat('2a1a13'), texel=1.0),
    Part('teeth', big(teeth_f), (-0.090, 1.41, 0.04), (0.090, 1.500, 0.20), 0.0034 * Q, 500, flat('fbf3e4'), texel=1.0),
    Part('tongue', big(tongue_f), (-0.055, 1.40, 0.05), (0.055, 1.47, 0.17), 0.0050 * Q, 160, flat('c4574c'), texel=0.7),
    Part('shirt', shirt_f, (-A, 0.78, -0.24), (A, 1.40, 0.24), 0.0070 * Q, 6400, shirt_paint),
    Part('arm_r', hand_r, (0.19, 0.67, -0.12), (0.43, 1.16, 0.15), 0.0052 * Q, 3500, arm_paint, texel=1.15),
    Part('arm_l', hand_l, (-0.43, 0.66, -0.10), (-0.19, 1.16, 0.13), 0.0052 * Q, 3500, arm_paint, texel=1.15),
    Part('trousers', hips_f, (-0.28, 0.185, -0.22), (0.28, 0.92, 0.22), 0.0070 * Q, 3300, hips_paint, texel=0.85),
    Part('boots', boot_f, (-0.28, 0.01, -0.14), (0.28, 0.28, 0.25), 0.0055 * Q, 3400, boot_paint),
    Part('soles', sole_f, (-0.28, -0.01, -0.14), (0.28, 0.05, 0.26), 0.0050 * Q, 1100, flat('33200f'), texel=0.6),
    Part('laces', laces_f, (-0.24, 0.12, 0.02), (0.24, 0.235, 0.16), 0.0036 * Q, 700, flat('5e3b22'), texel=0.6),
    Part('apron', apron_f, (-0.37, 0.37, -0.15), (0.37, 1.21, 0.31), 0.0062 * Q, 4700, apron_paint, texel=1.2),
    Part('belt', belt_f, (-0.35, 0.76, -0.26), (0.35, 0.87, 0.29), 0.0052 * Q, 1500, belt_paint),
    Part('straps', straps_f, (-0.20, 0.80, -0.27), (0.20, 1.40, 0.26), 0.0052 * Q, 1700, straps_paint),
    Part('buckles', buckles_f, (-0.17, 1.08, 0.12), (0.17, 1.18, 0.27), 0.0030 * Q, 560, steel_paint, mat='steel'),
    Part('pouch', pouch_f, (-0.21, 0.49, 0.10), (0.05, 0.80, 0.35), 0.0048 * Q, 1700, pouch_paint, texel=1.2),
    Part('tools', tools_f, (-0.15, 0.52, 0.10), (0.26, 1.01, 0.34), 0.0036 * Q, 2700, steel_paint, mat='steel'),
    Part('cloth', cloth_f, (-0.28, 0.55, 0.04), (-0.15, 0.75, 0.29), 0.0050 * Q, 360, cloth_paint),
    Part('hammer_head', hammer_head_f, (0.24, 0.52, 0.04), (0.82, 1.20, 0.60), 0.0100 * Q, 900, hammer_head_paint),
    Part('hammer_handle', handle_f, (0.12, 0.64, -0.24), (0.70, 0.99, 0.50), 0.0062 * Q, 700, handle_paint),
]
NAMES = {p.name: p for p in parts}
# parts that must keep hidden faces: eyes stay whole for the blink
build(parts, log=lambda s: print(f'{time.time() - t0:5.1f}s', s))
F = union(parts)
shade(parts, F, reach=0.13, n=14 if QUICK else 26, steps=5, ground=0.0, fine=0.024 if QUICK else 0.011)
for p in parts:
    if p.name in ('eyes', 'teeth'):
        p.ao = 0.55 + 0.45 * p.ao
print(f'{time.time() - t0:5.1f}s occlusion')


# ---------------------------------------------------------------- lids with a blink shape
def lids():
    V0, V1, T, C = [], [], [], []
    na, steps = 15, (0, 0.2, 0.4, 0.6, 0.76, 0.85, 0.905, 1.0)
    ns = len(steps)
    for s in (1, -1):
        base = len(V0)
        for i in range(ns + 1):
            for k in range(na + 1):
                az = np.radians(-82 + 164 * k / na)
                edge0 = 54 - 40 * (abs(az) / np.radians(82)) ** 2.4
                edge1 = -60 + 30 * (abs(az) / np.radians(82)) ** 2.0
                t = steps[min(i, ns - 1)]
                sc = 1.075 if i < ns else 1.0
                for edge, dst in ((edge0, V0), (edge1, V1)):
                    el = np.radians(86 + (edge - 86) * t)
                    p = np.array([np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el)]) * EYE_R * sc
                    dst.append(HTOP + (EYE * [s, 1, 1] + p - HTOP) * HS)
                C.append(i)
        for i in range(ns):
            for k in range(na):
                a = base + i * (na + 1) + k
                b = a + na + 1
                T += [[a, b, a + 1], [a + 1, b, b + 1]]
    V0, V1, T, C = np.array(V0), np.array(V1), np.array(T), np.array(C)
    n = np.zeros_like(V0)
    fn = np.cross(V0[T[:, 1]] - V0[T[:, 0]], V0[T[:, 2]] - V0[T[:, 0]])
    ctr = np.where(V0[T[:, 0], 0] > 0, 1, -1)[:, None] * [1, 0, 0] * EYE * HS + [0, 1, 1] * (HTOP + (EYE - HTOP) * HS)
    flip = ((V0[T].mean(1) - ctr) * fn).sum(1) < 0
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
    uv = np.where(np.repeat(lash, 3)[:, None], spot('brows', (0.05, 1.6440, 0.16)), spot('head', (0.040, 1.632, 0.140))).astype(F32)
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
        neck = step(1.262, 1.340, y + 0.9 * np.maximum(z - 0.055, 0))
        x, y, z = hs(V).T
        yu, yl = mouth_edges(x)
        jw = step(1.500, 1.435, y) * step(0.015, 0.085, z) * step(0.130, 0.080, np.abs(x)) * step(1.33, 1.372, y)
        low = step(0.002, -0.006, y - 0.5 * (yu + yl)) * step(0.08, 0.10, z)
        jw = np.maximum(jw * step(1.480, 1.450, y), low * step(1.33, 1.372, y) * step(0.090, 0.060, np.abs(x)))
        return blend(('chest', 1 - neck), ('head', neck * (1 - jw)), ('jaw', neck * jw))
    if n in ('eyes', 'brows', 'teeth'):
        return blend(('head', one))
    if n == 'tongue':
        return blend(('jaw', one))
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
        return blend(*w, ('upper_arm_l', arm * (x < 0)), ('upper_arm_r', arm * (x > 0)))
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
    # apron, belt, straps, buckles, pouch, tools, cloth follow the body
    yy = np.full(len(V), BY) if n == 'belt' else y
    if n in ('pouch', 'tools', 'cloth'):
        yy = np.full(len(V), 0.76)
    return blend(*spinal(yy))


# ---------------------------------------------------------------- file: rig and actions copied, mesh replaced
size = 1024 if QUICK else 2048
tex = bake(parts, size, tint=(0.60, 0.42, 0.36), strength=0.80, fill=tuple(LEATHER))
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
for m in ('main', 'eye', 'steel'):
    group = [p for p in parts if p.mat == m]
    V = np.concatenate([p.V for p in group])
    N = np.concatenate([p.N for p in group])
    off = np.cumsum([0] + [len(p.V) for p in group])
    T = np.concatenate([p.T + o for p, o in zip(group, off)])
    UV = np.concatenate([p.UV.reshape(-1, 2) for p in group])
    w = [weights(p) for p in group]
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
