"""Leina, sculpted in code after the approved painting and bound to the original 20-bone rig.

Run: python3 build_leina.py <leina_original_rig.glb> <out.glb> [--quick]
The joints, skin, inverse bind matrices, idle, talk and sockets are copied byte for byte from the original file.
"""
import json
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
HIPS, SPINE, CHEST, HEAD = 0.5991, 0.7298, 0.9150, 1.0675
SHOULDER, ELBOW, WRIST = np.array([0.182, 1.0185, 0.0]), np.array([0.2248, 0.8388, 0.0]), np.array([0.2248, 0.7081, 0.015])
KNEE, ANKLE = np.array([0.1065, 0.3704, 0.010]), np.array([0.1092, 0.1743, 0.0])
PONY, PTIP = np.array([0.0, 1.4161, -0.145]), np.array([0.0, 1.2854, -0.190])

SKIN = hexc('ee9272')
BLUSH = hexc('dd5a3c')
HAIR, HAIR_D, HAIR_L = hexc('973c18'), hexc('481405'), hexc('cc7436')
SHIRT = hexc('d8881f')
CREAM = hexc('dcc09a')
CORAL, CORAL_D, CORAL_L = hexc('b04228'), hexc('6e2214'), hexc('c95a38')
OLIVE, OLIVE_L = hexc('35370e'), hexc('727a1e')
GLOVE, CUFF = hexc('bb7844'), hexc('616128')
BOOT = hexc('422817')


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


def ray(f, o, d, lift=0.0, far=0.6, n=1201):
    """Outermost point on o + s d where f is lift."""
    s = np.linspace(0, far, n)
    q = (np.asarray(o, float) + s[:, None] * np.asarray(d, float)).astype(F32)
    i = np.flatnonzero(f(q) < lift)
    return q[i[-1]].astype(float)


# ================================================================ strands of hair
def smooth_line(C, n):
    """n points on a Catmull-Rom curve through C (any number of columns)."""
    C = np.asarray(C, float)
    m = len(C)
    u = np.linspace(0, m - 1, n)
    i = np.minimum(u.astype(int), m - 2)
    f = (u - i)[:, None]
    p0, p1, p2, p3 = C[np.maximum(i - 1, 0)], C[i], C[i + 1], C[np.minimum(i + 2, m - 1)]
    return 0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)


class Lock:
    """A flat strand along a curve: half widths W, half thicknesses H and at every point the direction N of its thin side. tone = (colour, how much of it)."""

    def __init__(self, C, W, H, N, n=14, seed=0, tone=None):
        m = len(C)
        self.C = smooth_line(C, n)
        t = np.linspace(0, 1, n)
        s = np.linspace(0, 1, m)
        self.W = np.interp(t, s, W) if len(W) == m else np.interp(t, np.linspace(0, 1, len(W)), W)
        self.H = np.interp(t, np.linspace(0, 1, len(H)), H)
        T = np.gradient(self.C, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        if callable(N):
            N = np.array([N(c) for c in self.C])
        elif np.ndim(N) == 2:
            N = np.stack([np.interp(t, s, np.asarray(N, float)[:, k]) for k in range(3)], 1)
        else:
            N = np.repeat(np.asarray(N, float)[None], n, 0)
        N = N - T * (N * T).sum(1, keepdims=True)
        self.N = N / np.linalg.norm(N, axis=1, keepdims=True)
        self.S = np.cross(T, self.N)
        self.T = T
        r = np.maximum(self.W, self.H)[:, None]
        self.lo, self.hi = (self.C - r).min(0) - 0.002, (self.C + r).max(0) + 0.002
        self.seed, self.tone = seed, tone
        for k in 'CWHNST':
            setattr(self, k, getattr(self, k).astype(F32))
        self.D = self.C[1:] - self.C[:-1]
        self.L = (self.D ** 2).sum(1)

    def at(self, P, full=False):
        """Distance; with full also the place across (-1..1) and along (0..1)."""
        out_ = np.linalg.norm(np.maximum(np.maximum(self.lo - P, P - self.hi), 0), axis=1).astype(F32) + F32(0.010)
        near = np.flatnonzero(out_ < 0.030)
        X, Y = np.zeros(len(P), F32), np.zeros(len(P), F32)
        if len(near):
            q = P[near].astype(F32)
            best = np.full(len(q), 9.0, F32)
            seg, tt = np.zeros(len(q), int), np.zeros(len(q), F32)
            for k in range(len(self.D)):
                a = q - self.C[k]
                t = np.clip((a @ self.D[k]) / self.L[k], 0, 1)
                e = ((a - t[:, None] * self.D[k]) ** 2).sum(1)
                m = e < best
                best[m], seg[m], tt[m] = e[m], k, t[m]
            w = tt[:, None]

            def mid(A):
                return A[seg] * (1 - tt) + A[seg + 1] * tt if A.ndim == 1 else A[seg] * (1 - w) + A[seg + 1] * w
            r = q - mid(self.C)
            W, H = mid(self.W), mid(self.H)
            a, b, c = (r * mid(self.S)).sum(1), (r * mid(self.N)).sum(1), (r * mid(self.T)).sum(1)
            k0 = np.sqrt((a / W) ** 2 + (b / H) ** 2 + (c / H) ** 2)
            k1 = np.sqrt((a / W ** 2) ** 2 + (b / H ** 2) ** 2 + (c / H ** 2) ** 2)
            out_[near] = np.where(k0 < 1e-4, -H, k0 * (k0 - 1) / np.maximum(k1, 1e-6))
            X[near], Y[near] = a / W, (seg + tt) / len(self.D)
        return (out_, X, Y) if full else out_


def strands_paint(locks, P, N, shade=1.0, soft=0.0011):
    """Every strand in its own tone, softly blended where two meet: streaks along it, a light crest, dark sides where the next one covers it."""
    D = [s.at(P, True) for s in locks]
    low = np.min([d for d, _, _ in D], 0)
    c, w = np.zeros((len(P), 3), F32), np.zeros(len(P), F32)
    for s, (d, x, y) in zip(locks, D):
        i = np.flatnonzero(d - low < 6 * soft)
        if len(i):
            k = np.exp(-(d[i] - low[i]) / soft)
            q = streaks(x[i], y[i], np.full(len(i), s.seed + 1, F32), shade)
            if s.tone:
                q = mix(q, hexc(s.tone[0]) * (0.80 + 0.35 * q.mean(1, keepdims=True) / 0.33), np.full(len(i), s.tone[1], F32))
            c[i] += k[:, None] * q
            w[i] += k
    return c / w[:, None]


def strands_f(locks, P, k):
    d = None
    for s in locks:
        e = s.at(P)
        d = e if d is None else smin(d, e, k)
    return d


def nearest(locks, extra=()):
    """Region numbers for the unwrap: which lock (or extra shape) a point belongs to."""
    return lambda P: np.argmin(np.stack([s.at(P) for s in locks] + [f(P) for f in extra]), 0)


def streaks(X, Y, I, shade=1.0):
    q = np.stack([X * 1.5 + I * 7.31, Y * 1.3 + I * 1.7, I * 3.1], 1)
    a = noise(q, 1.0, 5) * 0.6 + noise(q * np.array([2.6, 1.6, 1.0], F32), 1.0, 9) * 0.4
    c = col(X, HAIR) * (1 + 0.10 * noise(np.stack([I * 5.7, I * 0, I * 0], 1), 1.0, 3)[:, None])
    c = mix(c, HAIR_L, 0.66 * step(-0.30, 0.60, a) * step(1.0, 0.35, np.abs(X)))
    c = mix(c, HAIR_D, 0.42 * step(-0.10, -0.70, a))
    c = mix(c, HAIR_D, 0.62 * shade * step(0.55, 1.0, np.abs(X)))
    return mix(c, hexc('f0ae66'), 0.40 * step(0.60, 1.0, Y) * step(1.0, 0.5, np.abs(X)))


# ================================================================ head
HC = np.array([0.0, 1.262, -0.005])
EYE = np.array([0.0580, 1.2562, 0.1160])
EYE_R = np.array([0.0238, 0.0266, 0.0280])
MW = 0.0600                                                            # half width of the smile
JAW = np.array([1.2235, 0.0200, 0.1200, 0.0867, 0.1243])               # lower face: y, z, half width, half height, half depth
CHIN = np.array([1.1343, 0.0787, 0.0663, 0.0373, 0.0631])
CHEEK = np.array([0.0640, 1.1906, 0.0962, 0.0472, 0.0437, 0.0356])     # x, y, z and the three radii
NOSE = np.array([1.1945, 0.1485, 0.0222, 0.0162, 0.0166])              # y, z and the three radii of the round tip


def smile(x):
    u = np.abs(x) / MW
    return 1.1660 + 0.0175 * np.minimum(u, 1.15) ** 2.0, np.sqrt(np.clip(1 - u ** 2, 0, 1))


def skull(P):
    M = mirror(P)
    d = ellipsoid(M, (0, 1.2860, -0.0120), (0.1480, 0.1450, 0.1540))
    d = smin(d, ellipsoid(M, (0, JAW[0], JAW[1]), tuple(JAW[2:])), 0.050)
    return smin(d, ellipsoid(M, (0, CHIN[0], CHIN[1]), tuple(CHIN[2:])), 0.050)


EAR_C, EAR_R = np.array([0.1318, 1.2010, -0.0030]), np.array([0.0165, 0.0435, 0.0400])


def ear_f(M):
    """The plane of the ear leaves the head towards the back, its bowl looks forward and outward."""
    Re = rot(0, -46, -16)
    n, t = Re[:, 0], Re[:, 2]                                                                      # out of the bowl; along the ear towards the face
    e = ellipsoid(M, EAR_C, EAR_R, Re)
    e = smin(e, ellipsoid(M, EAR_C + [0, -0.0320, 0] + t * 0.0100, (0.0130, 0.0165, 0.0190), Re), 0.014)
    e = smax(e, -ellipsoid(M, EAR_C + [0, 0.0010, 0] + n * 0.0110 + t * 0.0060, (0.0105, 0.0260, 0.0225), Re), 0.010)
    return smin(e, ellipsoid(M, EAR_C + [0, -0.0120, 0] + t * 0.0300, (0.0095, 0.0120, 0.0100), Re), 0.010)


def face_f(P):
    M = mirror(P)
    d = skull(P)
    d = smin(d, ellipsoid(M, tuple(CHEEK[:3]), tuple(CHEEK[3:])), 0.045)                          # cheeks lifted by the smile
    d = smax(d, -ellipsoid(M, EYE + [0.0, 0.001, 0.0430], (0.0420, 0.0430, 0.0290)), 0.024)      # soft eye sockets
    d = smin(d, ellipsoid(M, (0.056, 1.2185, 0.1290), (0.0330, 0.0090, 0.0120)), 0.020)          # smiling lower lid
    d = smin(d, cone(M, (0, 1.224, 0.136), (0, 1.206, 0.146), 0.003, 0.008), 0.026)              # nose
    d = smin(d, ellipsoid(P, (0.0030, NOSE[0], NOSE[1]), tuple(NOSE[2:])), 0.022)
    ym, full = smile(P[:, 0])
    s, front = d, P[:, 2] > 0.05
    line = np.hypot((P[:, 1] - ym) * 0.9, s) - 0.0040 * full ** 0.8 + 0.030 * step(0.50, 1.00, np.abs(P[:, 0]) / MW)                                # the closed mouth is a soft groove
    d = np.where(front, smax(d, -line, 0.010), d)
    low = np.hypot((P[:, 1] - ym + 0.0125) * 0.50, s + 0.004) - 0.0072 * full + 0.020 * step(0.95, 0.20, full)
    return smin(d, np.where(front, low, 1), 0.016)                                               # lower lip and the shade below it


def head_f(P):
    return smin(face_f(P), np.where(P[:, 0] < 0, ear_f(mirror(P)), 1.0), 0.012)                    # the other ear is under the hair


SHO = [0.0300, 1.0133, -0.0080, 0.0959, 0.9907, -0.0030, 0.0380, 0.0570]                            # shoulder line: inner point, outer point, radii


TORSO = [1.18, 0.0920, 0.0900, 0.0030]                                                               # width against depth, radius at the chest and at the waist, shift to the front


def torso(P):
    M = mirror(P)
    S = M / np.array([TORSO[0], 1.0, 1.0], F32)
    d = cone(S, (0, 0.940, TORSO[3] - 0.004), (0, 0.735, TORSO[3] + 0.004), TORSO[1], TORSO[2])
    return smin(d, cone(M, tuple(SHO[:3]), tuple(SHO[3:6]), SHO[6], SHO[7]), 0.050)


STRAP_Y = [0.900, 0.930, 0.948, 0.970, 1.000, 1.028, 1.054, 1.080]
STRAP_X = ([0.0675, 0.0680, 0.0692, 0.0739, 0.0805, 0.0870, 0.0885, 0.0885], [0.0800, 0.0800, 0.0795, 0.0750, 0.0640, 0.0520, 0.0490, 0.0490])      # near and far side
STRAP_W = 0.0180


def strap_x(P):
    """Distance of the straps from the middle, in front and behind."""
    y, z, near = P[:, 1], P[:, 2], P[:, 0] < 0
    f = np.where(near, np.interp(y, STRAP_Y, STRAP_X[0]), np.interp(y, STRAP_Y, STRAP_X[1])).astype(F32)
    b = np.where(near, 0.0840, 0.0580) - np.where(near, 0.062, 0.036) * step(1.02, 0.86, y)
    return lerp(b, f, step(-0.034, 0.018, z)).astype(F32)


def collar(P):
    """Positive where the shirt has ended: between the straps in front, at the neck behind."""
    front = smin(P[:, 1] - 0.932, strap_x(P) - 0.002 - np.abs(P[:, 0]), 0.012)
    return lerp((P[:, 1] - 1.068) * 0.75, front, step(-0.030, 0.030, P[:, 2]))


NECK = [0.0540, 0.0500]


def throat_f(P):
    d = smin(cone(P, (0, 0.995, -0.012), (0, 1.135, -0.002), NECK[0], NECK[1]), torso(P) + 0.0050, 0.036)
    return smax(d, np.maximum(0.905 - P[:, 1], np.abs(P[:, 0]) - 0.104), 0.010)


SL_A, SL_M, SL_B = np.array([0.0980, 0.9800, -0.002]), np.array([0.1416, 0.9461, 0.0005]), np.array([0.2127, 0.8409, 0.0])      # sleeve: at the neck, on the shoulder, at the hem
SL_R = [0.0459, 0.0515, 0.0440]
SL_D = unit([0.1130, -0.1150, 0.0020])


def shirt_f(P):
    M = mirror(P)
    d = torso(P)
    along = (M - SL_B.astype(F32)) @ SL_D.astype(F32)
    d = smin(d, smin(cone(M, SL_A, SL_M, SL_R[0], SL_R[1]), cone(M, SL_M, SL_B + SL_D * 0.03, SL_R[1], SL_R[2]), 0.020), 0.036) + folds(P) * step(1.050, 1.000, P[:, 1])
    d = smax(d, np.where(M[:, 0] > 0.15, along, -1), 0.006)
    d = smax(d, -cone(M, SL_B + SL_D * 0.018, SL_B + SL_D * 0.08, 0.0415, 0.0460), 0.005)           # hollow only as deep as one can look in
    d = smin(d, ring(M, SL_B - SL_D * 0.007, SL_D, 0.0500, 0.0066, 1.7), 0.005)                    # hem of the sleeve
    d = smin(d, cone(M, (0, 1.020, -0.010), (0, 1.078, -0.010), 0.0690, 0.0620) + 0.050 * step(-0.045, 0.012, P[:, 2]), 0.030)          # the collar only stands up behind
    up = collar(P)
    s = d
    d = smax(d, up, 0.005)
    d = smin(d, smax(np.hypot(up + 0.002, s + 0.0005) - 0.0068, np.abs(M[:, 0]) - 0.100, 0.012), 0.005)
    return smax(d, 0.715 - P[:, 1], 0.01)


FRECKLES = [(-0.0440, 1.2050, 0.0016), (-0.0550, 1.1995, 0.0013), (-0.0630, 1.2070, 0.0016), (0.0440, 1.2040, 0.0014), (0.0550, 1.2075, 0.0016), (0.0630, 1.2000, 0.0013)]


def head_paint(P, N):
    """Peach skin that turns orange towards jaw and hair, red cheeks and ears, a warm line for the smile."""
    M = mirror(P)
    c = col(P, SKIN) * (1 + 0.014 * fbm(P, 24, 2, 3)[:, None])
    c = mix(c, hexc('f6b184'), 0.55 * gauss(M, (0.030, 1.290, 0.150), (0.060, 0.040, 0.060)))      # forehead
    c = mix(c, hexc('d5743f'), 0.36 * step(1.152, 1.092, P[:, 1]))                                  # jaw
    c = mix(c, hexc('d0703c'), 0.40 * step(0.024, 0.004, -(cap_edge(P))) * step(1.11, 1.16, P[:, 1]))   # shade of the hair on the skin
    c = mix(c, BLUSH, 0.55 * gauss(M, (0.083, 1.1890, 0.112), (0.036, 0.026, 0.055)))
    c = mix(c, hexc('f9bd92'), 0.55 * gauss(M, (0.060, 1.2090, 0.135), (0.026, 0.011, 0.040)))      # light on the cheek below the eye
    c = mix(c, hexc('e2693f'), 0.42 * gauss(M, (0.0, 1.1830, 0.160), (0.028, 0.0080, 0.026)))        # under the tip of the nose
    c = mix(c, hexc('fcc8a0'), 0.70 * gauss(P, (0.000, 1.1995, 0.172), (0.018, 0.0110, 0.022)))     # light on the nose
    e = ear_f(M)
    c = mix(c, hexc('e06a3c'), 0.62 * step(0.006, -0.002, e) * step(0.140, 0.155, M[:, 0]))
    c = mix(c, hexc('b25428'), 0.70 * step(1.088, 1.048, P[:, 1]))
    c = mix(c, hexc('c9713f'), 0.42 * gauss(M, (0.056, 1.298, 0.135), (0.040, 0.013, 0.05)))        # upper lid
    ym, full = smile(P[:, 0])
    v, front = P[:, 1] - ym, step(0.06, 0.09, P[:, 2])
    line = np.exp(-(v / (0.0020 + 0.0022 * full)) ** 2) * step(MW + 0.006, MW - 0.010, M[:, 0])
    c = mix(c, hexc('d9643c'), 0.62 * front * np.exp(-((v + 0.0010) / 0.0100) ** 2) * step(1.12, 0.70, M[:, 0] / MW))
    c = mix(c, hexc('f3a27c'), 0.55 * front * np.exp(-((v + 0.0125) / 0.0042) ** 2 - (P[:, 0] / 0.026) ** 2))
    c = mix(c, hexc('c4552c'), 0.45 * front * np.exp(-((v + 0.0235) / 0.0048) ** 2 - (P[:, 0] / 0.028) ** 2))
    c = mix(c, hexc('96391c'), 0.82 * front * line)
    c = mix(c, hexc('c25c33'), 0.40 * gauss(M, (MW + 0.0045, 1.1885, 0.120), (0.0090, 0.0090, 0.03)))
    fr = np.zeros(len(P), F32)
    for fx, fy, r in FRECKLES:
        fr = np.maximum(fr, step(r + 0.0007, r - 0.0007, np.hypot(P[:, 0] - fx, P[:, 1] - fy)) * (P[:, 2] > 0.05))
    return mix(c, hexc('bd6236'), 0.40 * fr)


def hp(az, el, lift=0.0):
    """Point on the head in direction (az from the front towards +x, el upwards), lift above the skin."""
    a, e = np.radians([az, el])
    return ray(skull, HC, [np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)], lift, 0.3)


def outward(c):
    return unit(np.asarray(c) - HC)


# ---- hair on the head: combed back to the ponytail
AX = unit(PONY - np.array([0.0, 1.283, -0.012]))
E1 = np.array([1.0, 0, 0])
E2 = np.cross(AX, E1)


def comb(P):
    """Angle round the ponytail and distance from it on the head."""
    q = P - np.array([0.0, 1.283, -0.012], F32)
    q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6)
    return np.arctan2(q @ E1.astype(F32), q @ E2.astype(F32)), np.arccos(np.clip(q @ AX.astype(F32), -1, 1))


def comb_noise(P, R, seed, along=0.9):
    a, t = comb(P)
    a = a + 0.10 * np.sin(t * 3.1)
    return noise(np.stack([np.cos(a) * R, np.sin(a) * R, t * along], 1), 1.0, seed)


HY = [1.02, 1.08, 1.12, 1.16, 1.20, 1.235, 1.28, 1.33, 1.37, 1.40, 1.44]
HZ = [-0.110, -0.092, -0.074, -0.056, -0.034, 0.000, 0.030, 0.055, 0.070, 0.080, 0.090]


# where the swept hair of the front ends towards the back, by height
FY, FZ = [1.16, 1.235, 1.28, 1.33, 1.37, 1.41, 1.45, 1.48], [-0.075, -0.026, -0.006, 0.000, -0.010, -0.030, -0.055, -0.070]


def clumps(s, seed):
    """Broad locks side by side along the number s, each lying on its neighbour: a short rounded edge, then a long gentle slope. Returns the height 0..1 and the lock's own number 0..1."""
    i = np.floor(s)
    f = s - i
    h = np.modf(np.abs(np.sin(i * 12.9898 + seed * 78.233) * 43758.5453))[0].astype(F32)
    return step(0.0, 0.34 + 0.12 * h, f) * (1 - f ** 2.6) ** 0.9, h


def turn_about(P, axis, start):
    """Angle from the axis and the way round it, from the direction start."""
    q = P - HC.astype(F32)
    q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6)
    a = unit(axis)
    x = unit(np.asarray(start) - a * np.dot(start, a))
    y = np.cross(a, x)
    return np.arccos(np.clip(q @ a.astype(F32), -1, 1)), np.arctan2(q @ y.astype(F32), q @ x.astype(F32))


# The hair in front is swept from a parting above the far eye. Its strands run in circles round a point on the cheek, traced from the painting.
PART = 0.036
SWEEP = ((np.array([0.466, -0.441, 0.767]), 1, 74.0, [(-0.4, 5.0), (0.05, -0.5), (0.28, -5.0), (0.55, -11.0), (0.72, -9.5), (0.88, -4.0), (1.04, 0.0), (1.23, 2.4), (1.45, 2.2), (1.60, 1.5), (2.2, 5.0)]),
         (np.array([-0.680, -0.391, 0.619]), -1, 95.5, [(-0.4, 1.0), (0.05, 0.3), (0.19, 1.4), (0.34, 0.8), (0.53, -0.4), (0.70, -2.0), (0.90, -3.0), (1.20, 0.0), (1.8, 6.0)]))
TOP_ = np.array([PART, 1.391, 0.101]) - HC


def swept(P, k):
    """Distance to the hair on one side of the parting, its locks, fine strands, the way along them and the distance from the hairline (positive in the hair)."""
    axis, side, r0, table = SWEEP[k]
    th, al = turn_about(P, axis, TOP_)
    al = al * side
    base = np.radians(r0 + np.interp(al, [a for a, _ in table], [b for _, b in table])).astype(F32)
    R = np.linalg.norm(P - HC.astype(F32), axis=1)
    s = (th - np.radians(r0)) * 0.165 / (0.0350 if k == 0 else 0.0330) + (0.62 if k == 0 else 0.45) * al + 0.16 * np.sin(al * 2.6 + 1.0)
    big, own = clumps(s, 3 + k)
    fine = s * 0.0350 / 0.0046
    tip = np.where(big > 0, big, 0) ** 1.6
    rough = 0.0165 if k else lerp(0.0040, 0.0140, step(0.95, 1.25, al))                            # the hairline over the brow is even, beside the face it runs out in tips
    edge = (th - base) * R + rough * (tip - 0.45) + 0.004 * (own - 0.5) * (rough / 0.0165)
    return th, al, big, own, fine, edge.astype(F32)


def cap_edge(P):
    """Distance from the hairline over the face, negative on the skin."""
    a, b = swept(P, 0)[5], swept(P, 1)[5]
    return np.where(P[:, 0] < PART, a, b)


def full_side(P):
    """The hair on the far side of the parting is fuller: extra thickness, from nothing at the parting to the side of the head."""
    x, y = P[:, 0], P[:, 1]
    return 0.0170 * step(0.020, 0.115, x) * step(1.170, 1.215, y) + 0.0050 * step(1.345, 1.400, y) * step(-0.080, 0.020, x)


def front_f(P):
    s = skull(P)
    out_ = np.full(len(P), 0.05, F32)
    near = np.flatnonzero(s < 0.075)
    q, s = P[near], s[near]
    d = None
    back = q[:, 2] - np.interp(q[:, 1], FY, FZ).astype(F32)                              # the swept hair ends beside the head, behind it the hair is drawn to the tail
    thin = 0.22 + 0.78 * step(0.004, 0.056, back)
    for k in (0, 1):
        th, al, big, own, fine, edge = swept(q, k)
        h = 0.0240 + 0.0056 * big + 0.0045 * (own - 0.5) + full_side(q)
        h = h * thin * (0.30 + 0.70 * step(0.0, 0.026, edge)) - 0.0075 * np.exp(-((q[:, 0] - PART) / 0.0045) ** 2) * step(0.0, 0.05, q[:, 1] - 1.36)
        e = (s - h) * 0.80
        e = smax(e, -edge * 0.85, 0.007)
        e = smax(e, (q[:, 0] - PART) * (1 if k == 0 else -1), 0.0045)
        d = e if d is None else smin(d, e, 0.0015)
    low = np.interp(q[:, 2], [-0.10, -0.04, 0.045, 0.075, 0.095, 0.110, 0.13], [1.300, 1.258, 1.250, 1.247, 1.232, 1.216, 1.200]).astype(F32)          # above the near ear the locks go back
    low = np.where(q[:, 0] > 0, np.interp(q[:, 2], [-0.12, -0.05, 0.02, 0.07, 0.12], [1.170, 1.160, 1.150, 1.168, 1.190]).astype(F32), low)      # the far ear is covered
    d = smax(d, (low - q[:, 1]) * 0.8, 0.012)
    d = smax(d, -back * 0.8, 0.004)
    out_[near] = d
    return out_


def cap_f(P):
    s = skull(P)
    big, own, fine, r = combed(P)
    d = s - 0.0190 - 0.0050 * big - 0.003 * (own - 0.5) - full_side(P)
    edge = P[:, 2] - np.interp(P[:, 1], HY, HZ).astype(F32) - 0.008 * noise(P * np.array([16, 26, 16], F32), 1.0, 25)
    d = smax(d, edge * 0.85, 0.018)
    d = d + 0.0055 * step(0.0050, -0.0040, front_f(P))                                              # stays well below the swept hair where that covers it
    return smax(d, 1.075 - P[:, 1], 0.020)


def combed(P):
    """Locks of the hair that is drawn back to the tail: height, own number, fine strands, way along."""
    a, r = comb(P)
    s = np.mod(a / (2 * np.pi) * 20 + 0.18 * np.sin(r * 3.0), 20)
    big, own = clumps(s, 11)
    return big, own, s * 8.0, r


def hair_colours(P, N, big, fine, own, along):
    """Copper hair: dark where a lock slips under the next, warm middle, golden crest, soft single strands painted along the lock."""
    n = noise(np.stack([fine * 0.55 + own * 37, along * 1.5, own * 11], 1).astype(F32), 1.0, 31)
    m = noise(np.stack([fine * 1.5, along * 2.4, own * 5 + 3], 1).astype(F32), 1.0, 32)
    c = col(P, HAIR) * (1 + 0.05 * fbm(P, 9, 2, 24)[:, None])
    c = mix(c, HAIR_L, 0.50 * step(0.45, 1.0, big + 0.22 * n))
    c = mix(c, HAIR_D, 0.62 * step(0.42, 0.0, big))
    c = mix(c, HAIR_L, 0.50 * step(0.20, 0.70, n) * step(0.10, 0.5, big))
    c = mix(c, HAIR_D, 0.40 * step(-0.20, -0.70, n))
    return c * (1 + 0.13 * m)[:, None] * (0.92 + 0.16 * own)[:, None]


def front_paint(P, N):
    c = np.zeros((len(P), 3), F32)
    L = P[:, 0] < PART
    for k, m in ((0, L), (1, ~L)):
        if m.any():
            th, al, big, own, fine, edge = swept(P[m], k)
            q = hair_colours(P[m], N[m], big, fine, own, al)
            c[m] = mix(q, HAIR_D, 0.42 * step(0.012, 0.001, edge))
    c = mix(c, HAIR_D, 0.70 * np.exp(-((P[:, 0] - PART) / 0.0042) ** 2) * step(1.36, 1.40, P[:, 1]))
    c = mix(c, hexc('2e0803'), 0.96 * gauss(P, (-0.0930, 1.3500, 0.1270), (0.0130, 0.0210, 0.030)))   # shade in the gaps between the wisps
    c = mix(c, hexc('3a0c04'), 0.88 * gauss(P, (-0.0400, 1.4060, 0.1140), (0.0150, 0.0120, 0.030)))
    lit = gauss(P, (-0.080, 1.405, 0.030), (0.060, 0.045, 0.080))
    c = mix(c, hexc('f3c090'), 0.60 * lit)
    return hair_tone(P, c, (0.80, 0.66, 0.60), 1.200, 1.370, 0.0)


def cap_paint(P, N):
    big, own, fine, r = combed(P)
    c = hair_colours(P, N, big, fine, own, r)
    c = mix(c, HAIR_D, 0.45 * step(1.17, 1.09, P[:, 1]))
    c = mix(c, HAIR_D, 0.45 * step(0.075, 0.035, np.linalg.norm(P - PONY.astype(F32), axis=1)))
    c = mix(c, hexc('f3c090'), 0.60 * gauss(P, (-0.080, 1.405, 0.030), (0.060, 0.045, 0.080)))          # the light of the front hair runs on over the cap
    return hair_tone(P, c, (0.80, 0.66, 0.62), 1.180, 1.375, 0.0)


def on(*pts):
    return [hp(*p) if len(p) == 3 else np.asarray(p[0], float) for p in pts]


T_ = [0.0045, 0.0085, 0.0085, 0.0030]                                                             # thickness of a loose lock on the head
FRINGE = [
    # wisps that fall from the parting to the near brow and the edge of the swept hair beside them, traced from the painting
    Lock([[0.0187, 1.4253, 0.1050], [-0.0270, 1.4081, 0.1225], [-0.0607, 1.3819, 0.1315], [-0.0790, 1.3542, 0.1365], [-0.0853, 1.3300, 0.1420]], [.008, .0135, .0155, .0135, .0065], [.005, .0075, .0080, .0065, .0040], outward, 20, 3),
    Lock([[0.0188, 1.4104, 0.1240], [-0.0083, 1.3899, 0.1400], [-0.0263, 1.3673, 0.1465], [-0.0358, 1.3427, 0.1475], [-0.0422, 1.3245, 0.1470]], [.006, .0120, .0140, .0120, .0060], [.005, .0070, .0075, .0060, .0040], outward, 20, 5),
    Lock([[-0.0015, 1.4353, 0.0945], [-0.0436, 1.4204, 0.0955], [-0.0794, 1.3966, 0.1010], [-0.1060, 1.3646, 0.1065], [-0.1251, 1.3274, 0.1112], [-0.1369, 1.2892, 0.1120], [-0.1421, 1.2560, 0.1100]], [.007, .0140, .0175, .0185, .0170, .0130, .0060], [.004, .0060, .0070, .0070, .0065, .0055, .0035], outward, 24, 6),
    # the hair in front of the near ear runs out in a point
    Lock([[-0.1025, 1.3199, 0.1019], [-0.1155, 1.2859, 0.0972], [-0.1252, 1.2511, 0.0882], [-0.1297, 1.2262, 0.0825], [-0.1294, 1.2017, 0.0757]], [.0110, .0125, .0110, .0075, .0030], [.0060, .0075, .0065, .0050, .0025], outward, 18, 11),
    Lock([[-0.1174, 1.3141, 0.0871], [-0.1281, 1.2773, 0.0804], [-0.1333, 1.2446, 0.0711], [-0.1319, 1.2173, 0.0701]], [.0110, .0125, .0100, .0035], [.0060, .0075, .0060, .0025], outward, 16, 12),
    Lock([[-0.1308, 1.3078, 0.0685], [-0.1387, 1.2730, 0.0605], [-0.1409, 1.2503, 0.0546], [-0.1363, 1.2286, 0.0599]], [.0110, .0120, .0090, .0035], [.0060, .0070, .0055, .0025], outward, 16, 13),
    # thin loose strands by the ears
    Lock([[-0.1249, 1.1704, 0.0388], [-0.1349, 1.1419, 0.0428], [-0.1449, 1.1135, 0.0467], [-0.1458, 1.0875, 0.0544], [-0.1390, 1.0709, 0.0629]], [.007, .011, .0115, .009, .002], [.005, .007, .006, .002], outward, 16, 8, ('a8652c', 0.45)),
    Lock([[0.1595, 1.3714, 0.0026], [0.1755, 1.3382, 0.0208], [0.1871, 1.3049, 0.0369], [0.1936, 1.2740, 0.0497], [0.1849, 1.2487, 0.0533]], [.010, .014, .015, .012, .003], [.008, .010, .010, .007, .003], outward, 18, 9),
]


def hair_tone(P, c, dark, lo, hi, pale):
    k = step(lo, hi, P[:, 1])[:, None]
    c = c * (np.asarray(dark, F32) * (1 - k) + k)
    return mix(c, hexc('efc090'), np.broadcast_to(np.asarray(pale, F32), len(P)))


def fringe_f(P):
    return strands_f(FRINGE, P, 0.0045)


def fringe_paint(P, N):
    return hair_tone(P, strands_paint(FRINGE, P, N), (0.84, 0.70, 0.66), 1.235, 1.375, 0.26 * step(1.365, 1.430, P[:, 1]) * step(0.3, 0.9, N[:, 1] - 0.35 * N[:, 0]))


# ---- ponytail: a core and strands round it, some leave it with a curl


TC = np.array([[0.0095, 1.4324, -0.138], [0.0126, 1.4648, -0.1862], [0.0093, 1.458, -0.2495], [0.0115, 1.41, -0.303], [0.0287, 1.3421, -0.3265], [0.0335, 1.2628, -0.3171], [0.0323, 1.1905, -0.3028], [0.0324, 1.1185, -0.2838], [0.0386, 1.0582, -0.2594], [0.0369, 1.0, -0.2459], [0.0288, 0.9493, -0.2428]])
TR = np.array([0.0248, 0.0422, 0.0496, 0.0695, 0.072, 0.0645, 0.0695, 0.0794, 0.0794, 0.0546, 0.0248])
STRANDS = [
    (  # crest
     [[0.0072, 1.458, -0.1342], [-0.0137, 1.4862, -0.1711], [-0.0118, 1.4944, -0.2218], [-0.0209, 1.4808, -0.2707], [-0.0262, 1.4547, -0.3148], [-0.0247, 1.426, -0.3563], [-0.003, 1.3915, -0.3931], [0.0019, 1.3643, -0.4119], [-0.0047, 1.3443, -0.4161]],
     [0.0149, 0.0248, 0.0278, 0.0258, 0.0228, 0.0199, 0.0164, 0.0134, 0.0084], [0.0092, 0.0154, 0.0172, 0.016, 0.0142, 0.0123, 0.0126, 0.0103, 0.0065],
     [[-0.376, 0.531, 0.759], [-0.731, 0.543, 0.413], [-0.556, 0.787, 0.265], [-0.69, 0.713, -0.12], [-0.686, 0.709, -0.163], [-0.84, 0.257, -0.478], [-0.837, 0.269, -0.476], [-0.839, 0.265, -0.476], [-0.878, 0.095, -0.469]], 'cf8038', 0.45),
    (  # upper flick
     [[-0.0045, 1.4441, -0.1492], [-0.0177, 1.4534, -0.1932], [-0.0325, 1.4376, -0.2392], [-0.0395, 1.4093, -0.2822], [-0.033, 1.3733, -0.3198], [-0.0312, 1.3353, -0.3451], [-0.0123, 1.2914, -0.3758], [-0.0089, 1.2583, -0.4055], [-0.0063, 1.2258, -0.4268], [-0.0097, 1.1999, -0.433], [-0.0094, 1.1785, -0.4303]],
     [0.0129, 0.0218, 0.0278, 0.0298, 0.0278, 0.0248, 0.0203, 0.0164, 0.0139, 0.0124, 0.0084], [0.0077, 0.0131, 0.0167, 0.0179, 0.0167, 0.0149, 0.0122, 0.0123, 0.0104, 0.0093, 0.0063],
     [[-0.924, 0.072, 0.375], [-0.895, -0.162, 0.415], [-0.836, -0.042, 0.547], [-0.904, 0.136, 0.405], [-0.977, 0.204, 0.065], [-0.975, -0.037, -0.22], [-0.893, -0.169, -0.418], [-0.887, -0.256, -0.385], [-0.874, 0.029, -0.485], [-0.871, 0.05, -0.489], [-0.864, 0.09, -0.495]], 'd58a40', 0.45),
    (  # middle flick
     [[-0.004, 1.4222, -0.2125], [0.0042, 1.3794, -0.261], [-0.0041, 1.3344, -0.2917], [-0.0183, 1.288, -0.3115], [-0.017, 1.2405, -0.3272], [-0.0165, 1.2054, -0.3347], [-0.0084, 1.1684, -0.3512], [0.0051, 1.1301, -0.3792], [-0.0025, 1.0963, -0.3892], [-0.0083, 1.0717, -0.389], [-0.0079, 1.0556, -0.3838]],
     [0.0149, 0.0238, 0.0268, 0.0268, 0.0258, 0.0228, 0.0199, 0.0169, 0.0144, 0.0119, 0.0079], [0.0089, 0.0143, 0.0161, 0.0161, 0.0155, 0.0137, 0.0119, 0.0127, 0.0108, 0.0089, 0.006],
     [[-0.689, -0.588, 0.424], [-0.542, 0.007, 0.84], [-0.78, 0.161, 0.605], [-0.966, 0.103, 0.236], [-0.987, 0.053, -0.151], [-0.928, 0.005, -0.373], [-0.879, -0.023, -0.476], [-0.874, 0.021, -0.485], [-0.884, -0.063, -0.463], [-0.892, -0.198, -0.406], [-0.892, -0.218, -0.395]], 'c06a28', 0.45),
    (  # lower flick
     [[0.0363, 1.3642, -0.2467], [0.0199, 1.3089, -0.2735], [0.0002, 1.2502, -0.2846], [-0.019, 1.1982, -0.2922], [-0.0251, 1.1493, -0.3068], [-0.025, 1.1047, -0.3181], [-0.0097, 1.0607, -0.3261], [-0.0117, 1.0304, -0.3063], [-0.0101, 1.0075, -0.2836], [0.0007, 0.9811, -0.2788], [0.0107, 0.9505, -0.2935], [-0.0025, 0.928, -0.3046], [-0.0104, 0.9127, -0.3064]],
     [0.0149, 0.0238, 0.0278, 0.0288, 0.0288, 0.0268, 0.0243, 0.0228, 0.0218, 0.0199, 0.0164, 0.0134, 0.0084], [0.0086, 0.0138, 0.0161, 0.0167, 0.0167, 0.0155, 0.0141, 0.0132, 0.0159, 0.0145, 0.012, 0.0098, 0.0062],
     [[-0.383, -0.024, 0.923], [-0.504, 0.196, 0.841], [-0.81, 0.169, 0.562], [-0.961, 0.109, 0.253], [-0.992, 0.023, -0.121], [-0.909, -0.144, -0.39], [-0.892, -0.215, -0.398], [-0.892, -0.258, -0.372], [-0.89, -0.314, -0.332], [-0.888, -0.336, -0.314], [-0.873, -0.442, -0.204], [-0.841, -0.539, -0.049], [-0.82, -0.572, 0.036]], 'a45422', 0.45),
    (  # second end
     [[0.0428, 1.2835, -0.2586], [0.0181, 1.2232, -0.2628], [-0.0067, 1.1657, -0.2668], [-0.026, 1.1147, -0.2667], [-0.0246, 1.0683, -0.2664], [-0.0133, 1.025, -0.2545], [0.0006, 0.9872, -0.2408], [0.0101, 0.9506, -0.2406], [0.0223, 0.9214, -0.2414]],
     [0.0149, 0.0238, 0.0278, 0.0288, 0.0278, 0.0248, 0.0218, 0.0169, 0.0089], [0.0086, 0.0138, 0.0161, 0.0167, 0.0161, 0.0144, 0.0159, 0.0123, 0.0065],
     [[-0.352, 0.18, 0.919], [-0.587, 0.219, 0.779], [-0.849, 0.165, 0.502], [-0.96, 0.073, 0.27], [-0.997, -0.017, 0.07], [-0.999, 0.01, 0.05], [-0.976, 0.114, 0.184], [-0.98, 0.088, 0.181], [-0.743, -0.607, 0.281]], '84441a', 0.45),
    (  # inner
     [[-0.0049, 1.4336, -0.1697], [0.0213, 1.3901, -0.2316], [0.0129, 1.3331, -0.2611], [0.0063, 1.2564, -0.2627], [0.001, 1.1828, -0.2428], [-0.0085, 1.1102, -0.2276], [0.0012, 1.0493, -0.2057], [0.0101, 0.9914, -0.208], [0.0163, 0.9549, -0.2204]],
     [0.0174, 0.0328, 0.0377, 0.0357, 0.0328, 0.0328, 0.0278, 0.0199, 0.0084], [0.0096, 0.018, 0.0207, 0.0197, 0.018, 0.018, 0.0195, 0.0139, 0.0059],
     [[-0.902, -0.423, 0.089], [-0.453, -0.235, 0.86], [-0.36, 0.159, 0.919], [-0.552, 0.223, 0.804], [-0.583, 0.269, 0.767], [-0.728, 0.254, 0.637], [-0.669, 0.137, 0.73], [-0.648, -0.016, 0.762], [-0.602, -0.039, 0.798]], '5a2a0c', 0.55),
    (  # inner by the neck
     [[0.0539, 1.2895, -0.2535], [0.0581, 1.1957, -0.2299], [0.0318, 1.1314, -0.2046], [0.0173, 1.072, -0.1882], [0.0235, 1.0197, -0.1896]],
     [0.0179, 0.0238, 0.0258, 0.0218, 0.0089], [0.0098, 0.0131, 0.0142, 0.0153, 0.0063],
     [[-0.351, 0.175, 0.92], [-0.34, 0.362, 0.868], [-0.339, 0.375, 0.863], [-0.392, 0.181, 0.902], [-0.4, 0.001, 0.917]], '4a200a', 0.6),
    (  # tuft
     [[-0.0193, 1.4821, -0.1981], [0.0073, 1.505, -0.1853], [0.0248, 1.5053, -0.1654], [0.0268, 1.4899, -0.1446]],
     [0.0099, 0.0139, 0.0129, 0.0074], [0.0071, 0.01, 0.0093, 0.0058],
     [[-0.803, 0.476, 0.358], [-0.446, 0.863, 0.237], [-0.346, 0.736, 0.582], [-0.314, 0.455, 0.833]], 'd9a066', 0.55),
]


CAM_T, OUT_T = unit([-0.89, 0.15, 0.43]), unit([-0.36, -0.26, -0.90])                                # at the tail: towards the camera of the key picture, and its outer side
RING = [(20, 0.02, 0.86, 1.00), (58, 0.00, 1.00, 1.08), (96, 0.02, 0.94, 1.05), (135, 0.00, 1.00, 1.10), (172, 0.03, 0.90, 1.05), (212, 0.00, 0.97, 1.10), (250, 0.02, 0.84, 1.05), (288, 0.00, 1.00, 1.10), (326, 0.03, 0.92, 1.05)]


def tail_ring():
    """Long wavy locks side by side round the tail, every one from the tie to its own end. 0 degrees is the outer side, 90 the side of the key picture."""
    n = 60
    C, R = smooth_line(TC, n), smooth_line(TR[:, None], n)[:, 0]
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    A = CAM_T - T * (T @ CAM_T)[:, None]
    A /= np.linalg.norm(A, axis=1, keepdims=True)
    B = np.cross(T, A)
    B *= np.sign((B @ OUT_T).sum())
    out_, g = [], np.linspace(0, 1, n)
    for k, (phi, t0, t1, wide) in enumerate(RING):
        ts = np.linspace(t0, t1, 13)
        at = lambda V: np.stack([np.interp(ts, g, V[:, i]) for i in range(3)], 1)
        c, a, b, d, r = at(C), at(A), at(B), at(T), np.interp(ts, g, R)
        u = np.linspace(0, 1, 13)
        ph = np.radians(phi + (13 * np.sin(2 * np.pi * (1.25 * ts + 0.37 * k)) + 7 * np.sin(2 * np.pi * (2.3 * ts + 0.21 * k))) * step(0.05, 0.25, ts))
        o = b * np.cos(ph)[:, None] + a * np.sin(ph)[:, None]
        curl = 0.55 * np.clip((u - 0.80) / 0.20, 0, 1) ** 1.5                                       # the end turns away from the tail
        P = c + o * (r * (0.66 + 0.07 * np.sin(2 * np.pi * (1.6 * ts + 0.29 * k)) + curl))[:, None]
        w = np.clip(0.40 * r, 0.0085, 0.0300) * wide * np.interp(u, [0, 0.12, 0.68, 0.90, 1], [0.80, 1, 1, 0.62, 0.30])
        out_.append(Lock(P, w, np.maximum(w * 0.62, 0.0045), o, 30, 40 + k))
    return out_


def tail_locks():
    """The locks of the painted tail, traced from the painting, and the ring of long locks under and behind them."""
    L = []

    for k, (C, W, H, N, tone, much) in enumerate(STRANDS):
        L.append(Lock(C, W, H, N, 26, 20 + k, (tone, much)))
    return L + tail_ring()


def tail_mass(P):
    """What fills the space between the locks; hardly seen."""
    r, R, s, t = tail_place(P)
    return (r - R * 0.60) * 0.80


def tail_at(t):
    n = 201
    C, R = smooth_line(TC, n), smooth_line(TR[:, None], n)[:, 0]
    s = np.linspace(0, 1, n)
    return np.array([np.interp(t, s, C[:, k]) for k in range(3)]), np.interp(t, s, R)


def tail_axis(c):
    C = smooth_line(TC, 81)
    return C[np.argmin(np.linalg.norm(C - c, axis=1))]


TAIL_N, TAIL_TW = 7, 0.42                                               # locks round the tail and how far they wind along it


def tail_place(P):
    """Nearest place on the tail's axis: distance, thickness there, lock number and the way along."""
    C, R = smooth_line(TC, 49).astype(F32), smooth_line(TR[:, None], 49)[:, 0].astype(F32)
    best, t = np.full(len(P), 9.0, F32), np.zeros(len(P), F32)
    for k in range(48):
        D = C[k + 1] - C[k]
        f = np.clip(((P - C[k]) @ D) / (D @ D), 0, 1)
        e = ((P - C[k] - f[:, None] * D) ** 2).sum(1)
        m = e < best
        best[m], t[m] = e[m], (k + f[m]) / 48
    g = np.linspace(0, 1, 49)
    c = np.stack([np.interp(t, g, C[:, i]) for i in range(3)], 1).astype(F32)
    T = np.gradient(C, axis=0)
    T = np.stack([np.interp(t, g, T[:, i]) for i in range(3)], 1)
    T = T / np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    X = np.array([1.0, 0, 0]) - T * T[:, :1]
    X = X / np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-9)
    Y = np.cross(T, X)
    o = P - c
    a = np.arctan2((o * Y).sum(1), (o * X).sum(1)) / (2 * np.pi)
    s = a * TAIL_N + TAIL_TW * TAIL_N * t + 0.42 * np.sin(2 * np.pi * 1.25 * t + 0.6) + 0.10 * np.sin(2 * np.pi * 3.1 * t)
    return np.sqrt(best), np.interp(t, g, R).astype(F32), np.mod(s, TAIL_N).astype(F32), t


TAIL = tail_locks()
TIE_C, TIE_A = np.array([0.0, 1.4260, -0.1600]), unit([0, 0.62, -0.78])


def tie_f(P):
    return ring(P, TIE_C, TIE_A, 0.0290, 0.0075, 1.5)


def tail_f(P):
    d = smin(tail_mass(P), strands_f(TAIL, P, 0.0040), 0.004)
    return smin(d, tie_f(P), 0.003)


def tail_group(P):
    """Regions for the unwrap: the locks of the mass, then every curl."""
    r, R, s, t = tail_place(P)
    A = np.stack([tail_mass(P)] + [q.at(P) for q in TAIL] + [tie_f(P)])
    g = np.argmin(A, 0)
    return np.where(g == 0, np.floor(s / 2).astype(int) + 4 * (t * 3).astype(int), 20 + g)


def tail_paint(P, N):
    r, R, s, t = tail_place(P)
    c = strands_paint(TAIL, P, N, shade=0.75)
    c = mix(c, HAIR_D, 0.60 * step(0.0, 0.004, np.stack([q.at(P) for q in TAIL]).min(0)))           # the filling between the locks lies in shade
    c = mix(c, HAIR_D, 0.35 * step(0.080, 0.030, np.linalg.norm(P - PONY.astype(F32), axis=1)))
    c = hair_tone(P, c, (0.74, 0.62, 0.54), 1.020, 1.330, 0.10 * step(0.2, 0.9, N[:, 1]) * step(1.36, 1.46, P[:, 1]))
    n_ = 49
    ax = np.stack([np.interp(t, np.linspace(0, 1, n_), smooth_line(TC, n_)[:, i]) for i in range(3)], 1)
    u = ((P - ax) @ -OUT_T.astype(F32)) / np.maximum(R, 1e-3)                                       # -1 outside, 1 on the side of the head, which lies in shade
    c = mix(c, hexc('3f1c0a'), 0.75 * step(-0.10, 0.75, u) * step(0.05, 0.20, t))
    return mix(c, hexc('4e1c0e'), step(0.0025, 0.0005, tie_f(P)))


# ================================================================ clothes
def folds(P, a=0.0040, b=0.0022):
    q = P * np.array([11.0, 25.0, 11.0], F32)
    return a * noise(q, 1.0, 5) + b * noise(q, 2.1, 9)


def shirt_paint(P, N):
    c = col(P, SHIRT) * (1 + 0.030 * fbm(P, 18, 3, 11)[:, None])
    c = mix(c, hexc('a4620f'), 0.55 * step(0.25, -0.6, N[:, 1]))
    c = mix(c, hexc('9a560d'), 0.45 * step(0.30, 0.95, fbm(P * np.array([10, 7, 10], F32), 1.0, 2, 12)))
    M = mirror(P)
    c = mix(c, hexc('84470a'), 0.62 * step(0.128, 0.084, M[:, 0]) * step(-0.03, 0.03, P[:, 2]) * step(0.990, 0.950, P[:, 1]))
    along = (M - SL_B.astype(F32)) @ SL_D.astype(F32)
    out_ = step(0.165, 0.185, M[:, 0])
    c = mix(c, hexc('f0b43a'), 0.45 * step(-0.022, -0.016, along) * out_)
    c = mix(c, hexc('b87a1c'), 0.55 * step(0.0022, 0.0008, np.abs(along + 0.0185)) * out_)
    band = step(0.013, 0.007, np.abs(collar(P))) * step(0.12, 0.10, M[:, 0]) * step(0.94, 0.955, P[:, 1])
    return mix(c, hexc('f0b43a'), 0.45 * band)




# ---- arms: a wide cream sleeve that turns in the yellow one and hangs down, a thin wrist, a glove
FIST = np.array([0.2248, 0.6060, 0.0230])
SAG = np.array([[-0.0100, 0.0064, 0.0110], [-0.0057, 0.0000, -0.0134]])                           # how the cloth hangs away from the arm: near arm, far arm (x outward)
UR = [0.0280, 0.0412, 0.0375]                                                                      # its radii at the elbow, in the middle, at the end


CUT = [(0.7190, 0.35), (0.7370, 0.0)]                                                              # hem of the near and of the far cream sleeve: height and slope along z


def under_f(P):
    """Cream sleeves: wide, hanging, open at the hem."""
    M = mirror(P)
    near = P[:, 0] < 0
    hang = step(0.860, 0.770, P[:, 1])[:, None]
    M = M - (np.where(near[:, None], SAG[0].astype(F32), SAG[1].astype(F32)) * hang).astype(F32)
    a, b, e = ELBOW, np.array([0.2248, 0.7560, 0.0095]), np.array([0.2248, 0.7000, 0.0150])
    d = smin(cone(M, a - SL_D * 0.045, a, 0.0360, UR[0]), cone(M, a, b, UR[0], UR[1]), 0.012)
    d = smin(d, cone(M, b, e, UR[1], UR[2]), 0.012) + folds(P, 0.0028, 0.0016) * step(0.720, 0.760, P[:, 1])
    end = np.where(near, CUT[0][0] + CUT[0][1] * P[:, 2], CUT[1][0]) - P[:, 1]
    d = d - 0.0016 * step(-0.0190, -0.0160, end)                                                  # the turned-up hem
    d = smax(d, end, 0.0050)
    return smax(d, -smax(d + 0.0085, -end - 0.0260, 0.006), 0.0030)


def under_paint(P, N):
    near = P[:, 0] < 0
    end = np.where(near, CUT[0][0] + CUT[0][1] * P[:, 2], CUT[1][0]) - P[:, 1]
    c = col(P, CREAM) * (1 + 0.025 * fbm(P, 22, 2, 15)[:, None])
    c = mix(c, hexc('a8794e'), 0.50 * np.exp(-((end + 0.0185) / 0.0016) ** 2))
    return mix(c, hexc('b28a60'), 0.45 * step(0.2, -0.7, N[:, 1]))


def wrist_f(P):
    M = mirror(P)
    return cone(M, (0.2248, 0.7950, 0.0050), (0.2248, 0.6620, 0.0190), 0.0205, 0.0170)


GS = 0.86
GZ, GO, GR = 0.93, 0.0005, 0.0225                                                                  # near hand: length along the bar, shift along it, radius of the wrist
HT, HV, HK = np.array([0, 0, 1.0]), np.array([0, 1.0, 0]), np.array([1.0, 0, 0])                    # thumb forward, forearm up, back of the hand away from the body
FAR_FINGERS = [(0.0090, 0.0126), (-0.0140, 0.0132), (-0.0375, 0.0128), (-0.0595, 0.0114)]          # far hand: place along the bar and radius of each finger
FAR_THUMB = [(-0.020, 0.036, 0.004), (-0.022, 0.0170, 0.0400), (-0.0105, -0.0050, 0.0590), (0.0000, -0.0230, 0.0570), (0.0040, -0.0350, 0.0440)]


def hand_q(P):
    """The near glove's own frame: the bar it holds runs along z."""
    M = mirror(P)
    q = (FIST + (M - FIST) / GS).astype(F32)
    return np.stack([q[:, 0], q[:, 1], (FIST[2] + (q[:, 2] - FIST[2] - GO) / GZ).astype(F32)], 1)


def near_glove(P):
    """A closed hand round a bar along z, with a narrow wrist and a short cuff."""
    q = hand_q(P)

    def at(a, b, d):
        return FIST + HT * a + HV * b + HK * d
    d = box(q, at(-0.003, 0.026, 0.012), (0.024, 0.030, 0.043), 0.021)
    d = smin(d, cone(q, at(-0.006, 0.100, -0.002), at(-0.004, 0.054, 0.002), 0.0215, 0.0225), 0.020)
    for o, rr in [(0.0355, 0.0150), (0.0110, 0.0165), (-0.0140, 0.0162), (-0.0385, 0.0146)]:
        f = tube(q, [at(o, 0.024, 0.030), at(o, -0.014, 0.031), at(o, -0.030, 0.006), at(o, -0.014, -0.021)], [rr * 1.05, rr, rr * 0.96, rr * 0.90], 0.009)
        d = smin(d, f, 0.0060)
    th = tube(q, [at(0.012, 0.052, -0.010), at(0.028, 0.022, -0.024), at(0.022, -0.010, -0.034)], [0.0180, 0.0165, 0.0150], 0.010)
    d = smin(d, th, 0.009)
    u, v = q - at(-0.006, 0, -0.003).astype(F32), q[:, 1] - FIST[1]
    cu = np.hypot(u[:, 0], u[:, 2]) - GR - 0.0045 * step(0.090, 0.112, v)                         # the cuff, a little wider at its edge
    cu = smax(smax(cu, v - 0.152, 0.004), 0.072 - v, 0.004)
    return smin(d, cu, 0.004) * GS


def far_glove(P):
    """The raised hand, traced from the painting: the thumb arches over the stem, four fingers close round it, a dark gap between them."""
    q = (P - FIST).astype(F32)
    d = box(q, (0.0100, 0.0120, -0.0160), (0.0160, 0.0290, 0.0400), 0.0155)
    d = smin(d, cone(q, (0.0, 0.0800, 0.0), (0.0040, 0.0320, -0.0060), 0.0200, 0.0230), 0.018)
    fi = None
    for z, r in FAR_FINGERS:
        f = tube(q, [(0.0190, -0.0040, z), (0.0140, -0.0300, z), (-0.0060, -0.0400, z), (-0.0220, -0.0310, z), (-0.0250, -0.0160, z)], [r * 1.05, r, r, r * 0.96, r * 0.88], 0.009)
        fi = f if fi is None else smin(fi, f, 0.0050)
    d = smin(d, fi, 0.0080)
    d = smin(d, tube(q, FAR_THUMB, [0.0165, 0.0155, 0.0145, 0.0135, 0.0118], 0.010), 0.0080)
    cu = np.hypot(q[:, 0] + 0.0010, q[:, 2]) - 0.0225 - 0.0050 * step(0.078, 0.104, q[:, 1])
    cu = smax(smax(cu, q[:, 1] - 0.1520, 0.004), 0.0620 - q[:, 1], 0.004)
    return smin(d, cu, 0.004)


def glove_f(P):
    return np.where(P[:, 0] < 0, near_glove(P), far_glove(P)).astype(F32)


def glove_paint(P, N):
    far = P[:, 0] > 0
    v = np.where(far, (P[:, 1] - FIST[1]) * 1.13, hand_q(P)[:, 1] - FIST[1]).astype(F32)
    c = col(P, hexc('da8244')) * (1 + 0.05 * fbm(P, 34, 3, 17)[:, None])
    c = np.where(far[:, None], c, mix(hexc('d08c3c'), hexc('dcc88e'), step(0.000, 0.040, v)) * (1 + 0.05 * fbm(P, 34, 3, 17)[:, None]))
    c = mix(c, hexc('8f5222'), 0.45 * step(0.1, -0.8, N[:, 1]) * np.where(far, 0.3, 1.0))
    q = P - FIST.astype(F32)
    inner = gauss(q, (0.0, -0.004, 0.0300), (0.030, 0.034, 0.0110))                                # the palm behind the gap between thumb and fingers
    c = mix(c, hexc('4a1c0c'), np.where(far, 0.85 * inner, 0))
    c = np.where(far[:, None], mix(c, CUFF, step(0.0695, 0.0725, v)), mix(c, hexc('c8b878'), step(0.0695, 0.0725, v)))
    c = mix(c, hexc('3a3614'), 0.70 * step(0.118, 0.140, v))                                      # in the shade of the sleeve
    return mix(c, hexc('9a5c2a'), 0.55 * step(0.0018, 0.0006, np.abs(v - 0.0665)))


# ---- dungarees
HEM = [0.2160, 0.0820]                                                                             # height of the trouser hem and how round it is
LEG = [0.0816, 0.0710, 0.0840, 0.0043, -0.0053]                                                    # radii at hip, knee, hem; extra for the near and for the far leg


CREASE = np.array([(0.590, 0.0150), (0.550, 0.0092), (0.525, 0.0042), (0.500, 0.0010), (0.475, 0.0002), (0.450, 0.0016), (0.400, 0.0030)])       # height and place of the near leg's edge


def crease_x(y):
    return np.interp(y, CREASE[::-1, 0], CREASE[::-1, 1])


def hollow(P):
    """0 to 1: the dark hollow between the legs as painted: a hard edge along the near leg, a soft one towards the far leg, pointed at the top."""
    y = P[:, 1]
    t = P[:, 0] - crease_x(y)
    k = step(0.566, 0.510, y)
    return step(-0.0024, 0.0024, t) * np.exp(-(np.maximum(t - 0.0015 - 0.0055 * k, 0) / (0.0030 + 0.0120 * k)) ** 2) * step(0.572, 0.548, y)


def legs(P):
    y0 = P[:, 1]
    M = mirror(P)
    side = step(-0.030, 0.030, P[:, 0]) * (LEG[4] - LEG[3]) + LEG[3]
    d = ellipsoid(M, (0, 0.6420, 0.0), (0.124, 0.1140, 0.100))
    d = smin(d, cone(M, (0.064, 0.600, 0.0), (0.1060, 0.372, 0.008), LEG[0], LEG[1]) - side * step(0.60, 0.50, P[:, 1]), 0.03)
    d = smin(d, cone(M, (0.1060, 0.372, 0.008), (0.1095, 0.216, 0.0020), LEG[1], LEG[2]) - side, 0.02)
    d = smin(d, cone(P, GUSSET[0], GUSSET[1], GUSSET[2], GUSSET[3]), 0.030)                          # the cloth between the thighs, closed down to the painted gap
    t = P[:, 0] - crease_x(y0) - 0.0090
    return d + 0.0110 * np.exp(-(t / np.where(t < 0, 0.0115, 0.0190)) ** 2) * step(0.580, 0.530, y0) * step(-0.01, 0.02, P[:, 2])


GUSSET = ((0.0, 0.590, 0.010), (0.0070, 0.4750, 0.010), 0.0560, 0.0430)


def env(P):
    """The body the belt, bags and pockets lie on."""
    return smin(torso(P) - 0.0125 * step(0.84, 0.76, P[:, 1]), legs(P), 0.022)


def bib_region(P):
    x, y = np.abs(P[:, 0]), P[:, 1]
    f = smax((x - lerp(0.0780, 0.0880, step(0.93, 0.80, y)) - 0.0100 * step(-0.02, 0.05, P[:, 0])) * 0.9, y - 0.9460, 0.014)
    b = smax((x - lerp(0.105, 0.030, np.clip((y - 0.765) / 0.13, 0, 1))) * 0.8, y - 0.885, 0.014)
    return smin(y - 0.768, lerp(b, f, step(-0.030, 0.030, P[:, 2])), 0.035)


PK = (0.0, 0.862, 0.041, 0.036)                                                                   # pocket on the bib: x, y, half width, half height


def frame_d(P, x0, y0, hw, hh, r):
    dx, dy = np.abs(P[:, 0] - x0) - (hw - r), np.abs(P[:, 1] - y0) - (hh - r)
    return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r


PATCH = np.array([-0.0980, 0.3370, 0.0800])


def patch_d(P):
    return np.hypot((P[:, 0] - PATCH[0]) * 1.22, (P[:, 1] - PATCH[1]) * 0.90) - 0.0355 - 0.0012 * np.sin(np.arctan2(P[:, 1] - PATCH[1], P[:, 0] - PATCH[0]) * 5 + 0.6)


TOE = rot(0, 14, 0)
FS = np.array([0.860, 0.850, 0.850], F32)


def foot(P):
    return local(mirror(P), (0.1105, 0, -0.004), TOE) / FS


# ---- boots
BT = [0.0605, 0.0603, 0.0780, 0.0698, 0.1068, 0.0870, 0.0480, 0.0955, 0.0592, 0.0618, 0.0616]      # shaft radii at the top and above the ankle, instep, toe and heel radii


BX = [0.0160, -0.0037, 0.0056, 0.0628, 0.0146, 0.1330, 0.0115, -0.0347]                                   # centres across and along the foot: ankle, instep, toe, heel


def shaft_q(q):
    return cone(q, (0, 0.262, -0.012), (BX[0], 0.105, BX[1]), BT[0], BT[1])


def boot_q(q):
    d = smax(shaft_q(q), np.hypot(q[:, 0], q[:, 2] + 0.012) - lerp(0.0720, 0.0500, step(0.242, 0.266, q[:, 1])), 0.004)      # narrow where it is inside the trousers
    u = np.stack([q[:, 0], np.where(q[:, 1] < 0.066, 0.066 + 0.42 * (q[:, 1] - 0.066), q[:, 1]), q[:, 2]], 1)
    d = smin(d, ellipsoid(u, (BX[2], 0.074, BX[3]), tuple(BT[2:5])), 0.045)
    d = smin(d, ellipsoid(u, (BX[4], 0.066, BX[5]), tuple(BT[5:8])), 0.035)
    d = smin(d, ellipsoid(u, (BX[6], 0.066, BX[7]), tuple(BT[8:11])), 0.035)
    d = d + 0.0035 * np.exp(-((q[:, 1] - 0.128 + 0.25 * q[:, 2]) / 0.010) ** 2) * step(-0.02, 0.05, q[:, 2])      # one soft crease over the instep
    d = d + 0.0022 * np.exp(-((q[:, 1] - 0.156 + 0.10 * q[:, 2]) / 0.008) ** 2)
    return smax(d, 0.016 - q[:, 1], 0.006)


def sole_f(P):
    q = foot(P)
    f2 = np.stack([q[:, 0], np.zeros(len(q), F32), q[:, 2]], 1)
    w = ellipsoid(f2, (BX[4], 0, BX[5]), (BT[5] - 0.0025, 1.0, BT[7] - 0.0020))
    w = smin(w, ellipsoid(f2, (BX[2], 0, BX[3] - 0.003), (BT[2] - 0.0060, 1.0, BT[4] - 0.0120)), 0.03)
    w = smin(w, ellipsoid(f2, (BX[6], 0, BX[7]), (BT[8] - 0.0030, 1.0, BT[10] - 0.0020)), 0.03)
    return smax(w, np.abs(q[:, 1] - 0.0100) - 0.0100, 0.006) * float(FS.min())


def dung_f(P):
    y = P[:, 1]
    low = step(0.360, 0.235, y)
    d = legs(P) + folds(P, 0.0048, 0.0026) * step(0.66, 0.52, y)
    d = d - 0.0026 * low * np.sin((y - 0.17) * 2 * np.pi / 0.040 + 2.2 * noise(P * np.array([9, 4, 9], F32), 1.0, 33))
    d = smin(d, np.where(y < 0.42, shaft_q(foot(P)) * float(FS.min()) - 0.0110, 1.0), 0.020)      # room for the boot all around
    d = smax(d, HEM[0] - y, HEM[1])                                                               # the trousers bulge over the boots
    rg = bib_region(P)
    s = torso(P)
    up = smax(s - 0.0125 - 0.0040 * step(-0.012, -0.008, rg), rg, 0.007)
    pk = frame_d(P, *PK, 0.012)
    up = up - np.where(P[:, 2] > 0, 0.0022 * step(0.0020, -0.0020, pk), 0)
    d = smin(d, up, 0.018)
    pt = patch_d(P)
    return d - np.where(P[:, 2] > 0.02, 0.0030 * step(0.0015, -0.0015, pt), 0)


def dung_paint(P, N):
    x, y, z = P.T
    front = z > 0
    c = col(P, CORAL) * (1 + 0.055 * fbm(P, 12, 3, 41)[:, None])
    c = mix(c, CORAL_L, 0.30 * step(0.1, 0.7, fbm(P, 7, 2, 43)))
    c = mix(c, hexc('8a3a1e'), 0.80 * step(0.765, 0.800, y))                                      # the bib is a little browner, as painted
    rg = bib_region(P)
    s = np.where(np.abs(N[:, 0]) > 0.8, z, x) + y
    c = mix(c, CORAL_D, 0.55 * step(0.0022, 0.0008, np.abs(rg + 0.0135)) * step(0.72, 0.74, y))
    c = mix(c, hexc('d27f4a'), 0.38 * step(0.0020, 0.0008, np.abs(rg + 0.0185)) * dash(s, 0.0115, 0.55) * step(0.775, 0.785, y))
    pk = frame_d(P, *PK, 0.012)
    c = np.where(front[:, None], mix(c, CORAL_D, 0.30 * step(0.0026, 0.0010, np.abs(pk))), c)
    M = mirror(P)
    ax = np.interp(y, [0.2, 0.372, 0.60, 0.72], [0.1095, 0.1060, 0.066, 0.0])
    seam = np.abs(np.arctan2(z - 0.004, M[:, 0] - ax))                                             # seam down the outside of the leg
    c = mix(c, CORAL_D, 0.55 * step(0.030, 0.012, seam) * step(0.70, 0.66, y))
    c = mix(c, CORAL_D, 0.35 * step(0.0030, 0.0010, np.abs(x - 0.010)) * step(0.60, 0.62, y) * step(0.70, 0.68, y) * front)
    c = mix(c, hexc('3c0d04'), 0.92 * hollow(P) * step(0.40, 0.43, y) * step(-0.05, 0.0, z))
    c = mix(c, CORAL_D, 0.42 * step(0.420, 0.210, y))
    inner = step(-0.05, 0.80, -N[:, 0] * np.sign(x)) * step(0.62, 0.52, y)
    c = mix(c, CORAL_D, inner * np.where(x > 0, 0.88, 0.30))                                         # only the far leg is dark on its inner side, as painted
    c = mix(c, hexc('3c1606'), 0.66 * step(0.030, 0.003, bag_f(P)) * front)                          # shade of the bag and of the thigh pocket on the cloth
    q = local(P, PQ_C, PQ_R)
    c = mix(c, hexc('5e1608'), 0.84 * step(0.026, 0.003, pocket_f(P)) * np.maximum(step(PQ_W - 0.016, PQ_W + 0.004, np.abs(q[:, 0])), step(0.018 - PQ_L, -0.006 - PQ_L, q[:, 1])))
    c = mix(c, hexc('d8683f'), 0.35 * step(0.2, 0.9, N[:, 2]) * step(0.36, 0.44, y) * step(0.62, 0.52, y))
    pt = patch_d(P)
    f = (z > 0.02)
    g = mix(col(P, hexc('2f3d1e')) * (1 + 0.08 * fbm(P, 40, 2, 45)[:, None]), hexc('6f8f5c'), 0.8 * step(-0.0080, -0.0260, pt))
    c = np.where((f & (pt < 0.0008))[:, None], g, c)
    ang = np.arctan2(y - PATCH[1], x - PATCH[0]) * 0.030
    return mix(c, hexc('d8a878'), 0.30 * f * step(0.0042, 0.0032, np.abs(pt)) * dash(ang, 0.0125, 0.42))


def straps_f(P):
    s = torso(P)
    x = np.abs(np.abs(P[:, 0]) - strap_x(P))
    r = smax(x - STRAP_W, np.where(P[:, 2] > 0, 0.905, 0.850) - P[:, 1], 0.008)
    return smax(np.abs(s - (0.0085 + 0.0110 * step(0.965, 0.925, P[:, 1]))) - 0.0062, r * 0.85, 0.006)


def straps_paint(P, N):
    x = np.abs(np.abs(P[:, 0]) - strap_x(P))
    c = col(P, hexc('963b22')) * (1 + 0.06 * fbm(P, 14, 3, 57)[:, None])
    c = mix(c, CORAL_D, 0.45 * step(STRAP_W - 0.0045, STRAP_W - 0.0005, x))
    return mix(c, hexc('d27f4a'), 0.50 * step(0.0018, 0.0008, np.abs(x - STRAP_W + 0.0053)) * dash(P[:, 1] + P[:, 2], 0.0115, 0.55))


def front_at(x, y, lift):
    return ray(lambda q: torso(q), [x, y, 0], [0, 0, 1.0], lift, 0.3)


# round buttons at the traced places: dark ones on the ends of the straps, light ones below the near strap and at the side of the bib
BUTTON = [((-0.0750, 0.9331, 0.0950), 0.0128), ((0.0843, 0.9229, 0.0936), 0.0128), ((-0.0690, 0.9095, 0.1003), 0.0092), (tuple(front_at(-0.0775, 0.8175, 0.0185)), 0.0112)]


def buckles_f(P):
    d = None
    for b, r in BUTTON:
        e = ellipsoid(P, b, (r, r, 0.0074))
        e = smax(e, -ellipsoid(P, np.add(b, (0, 0, 0.0125)), (r * 0.62, r * 0.62, 0.0072)), 0.0016)       # a shallow dish with a round rim
        d = e if d is None else np.minimum(d, e)
    b = ray(lambda q: dung_f(q), [0, 0.7700, 0], [np.sin(np.radians(58)), 0, np.cos(np.radians(58))], 0.0020, 0.3)
    return np.minimum(d, ellipsoid(mirror(P), b, (0.0085, 0.0085, 0.0085)))


def brass_paint(P, N):
    light = np.max([step(0.0135, 0.0125, np.linalg.norm(P - np.array(b, F32), axis=1)) for b, r in BUTTON[2:]], 0)
    c = mix(col(P, hexc('4a2413')), hexc('e2cdaa'), light) * (1 + 0.06 * fbm(P, 50, 2, 71)[:, None])
    c = mix(c, hexc('d79a72'), 0.5 * step(0.2, 0.9, N[:, 1]))
    return mix(c, hexc('4a1e12'), 0.6 * step(0.1, -0.7, N[:, 1]))


BY = 0.7470


def belt_f(P):
    e = env(P)
    return smax(smax(e - 0.0095, -0.012 - e, 0.004), np.abs(P[:, 1] - BY) - 0.0135, 0.005)


def stand(az, y, lift):
    """Frame on the body at an angle from the front: place, and axes right, up, out."""
    a = np.radians(az)
    n = np.array([np.sin(a), 0, np.cos(a)])
    return ray(env, [0, y, 0], n, lift, 0.35), np.stack([np.array([np.cos(a), 0, -np.sin(a)]), np.array([0, 1.0, 0]), n], 1)


POUCH = [stand(az, 0.7350, 0.0150) + (s,) for az, s in ((-14, 1.10), (9, 1.18), (32, 1.08), (54, 1.18), (84, 1.08), (125, 1.1), (-150, 1.1))]
PCOL = [hexc(h) for h in ('5a3a18', '3f3f14', '6a4319', '4c3415', '4a4a18', '5a3a18', '3f3f14')]


def pouches_f(P):
    d = None
    for c, R, s in POUCH:
        q = local(P, c, R) / s
        e = box(q, (0, -0.002, 0.004), (0.0205, 0.0290, 0.0130), 0.0090)
        e = smin(e, box(q, (0, 0.0170, 0.0105), (0.0215, 0.0115, 0.0090), 0.0055), 0.002)
        e = np.minimum(e, sphere(q, (0, 0.0090, 0.0200), 0.0034)) * s
        d = e if d is None else np.minimum(d, e)
    return d


def pouches_paint(P, N):
    best, c = np.full(len(P), 9.0, F32), col(P, OLIVE)
    for (o, R, s), k in zip(POUCH, PCOL):
        q = local(P, o, R) / s
        e = np.linalg.norm(q, axis=1)
        m = e < best
        best[m] = e[m]
        h = mix(col(P, k), k * 1.45, 0.55 * step(0.0040, 0.0015, np.abs(q[:, 1] - 0.0065)))
        h = mix(h, hexc('a8843c'), step(0.0050, 0.0040, np.linalg.norm(q - np.array([0, 0.0090, 0.0200], F32), axis=1)))
        c[m] = h[m]
    return c * (1 + 0.10 * fbm(P, 30, 2, 61)[:, None])


def belt_paint(P, N):
    v = np.abs(P[:, 1] - BY)
    c = col(P, hexc('3c2c12')) * (1 + 0.10 * fbm(P, 18, 3, 51)[:, None])
    return mix(c, hexc('7a5f2c'), 0.55 * step(0.0085, 0.0120, v))


# ---- olive bag at the hip
BAG_C, BAG_R = stand(-60, 0.5980, 0.0285)[0] + np.array([0.0085, 0.0184, 0.0]), stand(-42, 0.5980, 0.0285)[1]
BAG_W, BAG_H, BAG_T = 1.22, 1.0, [0.0695, 0.1206, 0.0270]                                       # width, height and the half sizes of the bag
BAG_R = BAG_R @ rot(-5, 0, 0)


def bag_q(P):
    q = local(P, BAG_C, BAG_R)
    w = BAG_W * (1 + 0.12 * step(0.06, -0.09, q[:, 1]))
    return np.stack([q[:, 0] / w, q[:, 1] / BAG_H, q[:, 2] / (1 + 0.35 * step(0.08, -0.06, q[:, 1]))], 1)


def bag_roll(q):
    """A cloth rolled up on the front edge of the bag."""
    return smax(cone(q, (-0.0340, 0.1080, 0.0270), (0.0330, 0.0840, 0.0315), 0.0135, 0.0140), -ellipsoid(q, (-0.0530, 0.1150, 0.0265), (0.0100, 0.0070, 0.0070)), 0.004)


def bag_f(P):
    q = bag_q(P)
    d = smax(box(q, (0, 0, 0), BAG_T, 0.0260), ellipsoid(q, (0, 0.030, 0), (0.0820, 0.1480, 0.0600)), 0.03) + 0.0022 * noise(P * np.array([24, 14, 24], F32), 1.0, 63)
    d = smax(d, q[:, 1] - 0.1010, 0.004)
    d = smin(d, box(q, (0, 0.0900, 0), (0.0600, 0.0090, 0.0285), 0.0080), 0.004)
    d = smax(d, -box(q, (0, 0.1100, 0), (0.0480, 0.0260, 0.0160), 0.010), 0.004)
    return smin(d, bag_roll(q), 0.003)


def bag_paint(P, N):
    q = bag_q(P)
    c = col(P, OLIVE) * (1 + 0.09 * fbm(P, 16, 3, 65)[:, None])
    c = mix(c, hexc('454a12'), 0.5 * step(-0.055, -0.110, q[:, 1]))
    face = step(0.012, 0.018, q[:, 2])
    # a leaf stitched on the front
    u, v = q[:, 0] + 0.0050, q[:, 1] - 0.0330
    leaf = np.hypot(u, 0) - 0.036 * np.sqrt(np.clip(1 - (v / 0.034) ** 2, 0, 1)) * (1 - 0.20 * v / 0.034)
    c = mix(c, OLIVE_L, 0.85 * face * step(0.0020, -0.0010, leaf) * (np.abs(v) < 0.034))
    c = mix(c, hexc('a3a234'), 0.60 * face * step(0.0020, 0.0008, np.abs(u)) * (np.abs(v) < 0.034))
    vein = np.abs(((v - np.abs(u) * 0.8) / 0.016) % 1.0 - 0.5) * 0.016
    c = mix(c, hexc('a3a234'), 0.45 * face * step(0.0016, 0.0006, vein) * step(-0.0015, -0.0030, leaf) * (np.abs(v) < 0.030))
    c = mix(c, hexc('c9c06a'), 0.55 * face * step(0.0018, 0.0008, np.abs(np.abs(u) - 0.0555)) * dash(q[:, 1], 0.0120, 0.55) * step(0.068, 0.064, q[:, 1]))
    c = mix(c, hexc('2e2c0c'), 0.6 * step(0.078, 0.084, q[:, 1]))
    ro = bag_roll(q)
    turn = np.arctan2(q[:, 1] - 0.0958 + 0.358 * q[:, 0], q[:, 2] - 0.0293)
    r = mix(col(P, hexc('b9541a')), hexc('dd8a3a'), 0.75 * step(0.1, 0.9, N[:, 1]))
    r = mix(r, hexc('6e2e0e'), 0.65 * step(-0.1, -0.9, N[:, 1]))
    r = mix(r, hexc('6e2e0e'), 0.55 * step(0.10, 0.04, np.abs(turn + 0.55 + 0.10 * np.sin(q[:, 0] * 60))) * step(0.0, 0.01, q[:, 2] - 0.031))
    c = np.where((ro < 0.0012)[:, None], r, c)
    return np.where(((np.abs(q[:, 0]) < 0.0485) & (np.abs(q[:, 2]) < 0.0165) & (q[:, 1] > 0.082) & (ro > 0.0012))[:, None], hexc('2a1c0c'), c)


BULBS = [(-0.0420, 0.1300, -0.004, 0.0165, 0), (-0.0150, 0.1330, 0.004, 0.0175, 1), (0.0120, 0.1340, -0.004, 0.0180, 0), (0.0370, 0.1290, 0.004, 0.0165, 1), (0.0590, 0.1260, -0.004, 0.0150, 0)]


def bag_things_f(P):
    """Flower bulbs that look out of the bag, one beside the other, with their stalks in the bag."""
    q = bag_q(P)
    d = None
    for x, y, z, r, k in BULBS:
        e = smin(sphere(q, (x, y, z), r), cone(q, (x, y + r * 0.8, z), (x + 0.004, y + r * 1.18, z + 0.002), r * 0.30, r * 0.20), 0.008)
        e = smin(e, cone(q, (x * 0.80, 0.080, 0.0), (x, y, z), r * 0.75, r * 0.85), 0.006)
        d = e if d is None else np.minimum(d, e)
    return d


def bag_things_paint(P, N):
    q = bag_q(P)
    k = np.argmin(np.stack([np.hypot(q[:, 0] - b[0], (q[:, 1] - b[1]) * 0.35) for b in BULBS]), 0)
    c = np.stack([hexc('4a2010'), hexc('6e4a22')])[np.array([b[4] for b in BULBS])[k]].astype(F32)
    c = c * (1 + 0.16 * noise(np.stack([q[:, 0] * 190, q[:, 1] * 24, q[:, 2] * 190], 1), 1.0, 67)[:, None])
    c = mix(c, hexc('94623a'), 0.45 * step(0.1, 0.9, N[:, 1] - 0.4 * N[:, 0]))
    return mix(c, hexc('2e160a'), 0.75 * step(0.122, 0.104, q[:, 1]))


# ---- pocket with herbs on the other thigh
PQ_A = np.radians(6)
PQ_N = np.array([np.sin(PQ_A), 0, np.cos(PQ_A)])
PQ_Y, PQ_W, PQ_L = 0.5000, 0.0540, 0.0800                                                          # height on the leg, half width, half height
PQ_C = ray(legs, [0.1090, PQ_Y, 0.004], PQ_N, 0.0085, 0.2) + np.array([0.0125, -0.0050, 0.0])
PQ_R = np.stack([np.array([np.cos(PQ_A), 0, -np.sin(PQ_A)]), np.array([0, 1.0, 0]), PQ_N], 1)


def pocket_f(P):
    q = local(P, PQ_C, PQ_R)
    bend = q[:, 2] + 5.0 * q[:, 0] ** 2                                                            # follows the round of the leg
    q = np.stack([q[:, 0], q[:, 1], bend], 1)
    d = box(q, (0, -0.004, 0), (PQ_W, PQ_L, 0.0200), 0.0170)
    d = smax(d, np.hypot(np.maximum(np.abs(q[:, 0]) - (PQ_W - 0.034), 0), np.maximum(-q[:, 1] - 0.004 - (PQ_L - 0.034) + 0.008, 0)) - 0.034, 0.012)
    d = smin(d, box(q, (0, 0.0720, 0.002), (PQ_W + 0.0020, 0.0120, 0.0225), 0.0070), 0.003)
    return smax(d, -box(q, (0, 0.0960, 0.001), (PQ_W - 0.0085, 0.0260, 0.0125), 0.006), 0.003)


def pocket_paint(P, N):
    q = local(P, PQ_C, PQ_R)
    c = col(P, hexc('a84726')) * (1 + 0.06 * fbm(P, 14, 3, 73)[:, None])
    c = mix(c, hexc('cf6a3e'), 0.55 * step(0.047, 0.051, q[:, 1]))
    c = mix(c, CORAL_D, 0.5 * step(0.0020, 0.0008, np.abs(q[:, 1] - 0.0475)))
    e = np.maximum(np.abs(q[:, 0]) - PQ_W + 0.0065, 0.0045 - PQ_L - q[:, 1])
    return mix(c, hexc('d27f4a'), 0.55 * step(0.0018, 0.0008, np.abs(e)) * dash(q[:, 0] + q[:, 1], 0.0115, 0.55) * step(0.045, 0.043, q[:, 1]))


HERB = []                                                                                          # a round bunch: leaves in rows round a dark middle
for row, (n_h, up, wide, lh, tilt) in enumerate(((9, 0.092, 0.0420, 0.0230, 66), (8, 0.116, 0.0360, 0.0240, 46), (6, 0.138, 0.0220, 0.0250, 26), (2, 0.156, 0.0080, 0.0260, 10), (1, 0.182, 0.0, 0.0270, 4))):
    for k in range(n_h):
        a = 2 * np.pi * (k + 0.5 * (row % 2)) / n_h + 0.35 * row
        o = np.array([np.cos(a), 0, 0.62 * np.sin(a)])
        t = np.sin(np.radians(tilt)) * unit(o + [1e-6, 0, 0]) + np.cos(np.radians(tilt)) * np.array([0, 1.0, 0])
        side = unit(np.cross(t, unit(o + [1e-6, 0, 0.3])))
        HERB.append((np.array([0, up + 0.004 * np.sin(k * 2.4), 0.002]) + o * wide, np.stack([side, t, np.cross(side, t)], 1), lh * (0.92 + 0.12 * np.sin(k * 3.7 + row))))


def herbs_f(P):
    q = local(P, PQ_C, PQ_R).astype(F32)
    q = np.stack([q[:, 0], q[:, 1], q[:, 2] + 5.0 * q[:, 0] ** 2], 1)
    d = ellipsoid(q, (0, 0.1000, 0.0020), (0.0420, 0.0460, 0.0190))
    for c, R, L in HERB:
        d = smin(d, ellipsoid(q, c, (L * 0.56, L, 0.0058), R), 0.0020)
    return d


def herbs_paint(P, N):
    q = local(P, PQ_C, PQ_R)
    c = col(P, hexc('4c5218')) * (1 + 0.16 * noise(P * 60, 1.0, 75)[:, None])
    c = mix(c, hexc('7f8530'), 0.60 * step(0.0, 0.9, N[:, 1] + 0.3 * N[:, 2]))
    return mix(c, hexc('2c300c'), 0.6 * step(0.112, 0.078, q[:, 1]))


def boot_f(P):
    d = boot_q(foot(P)) * float(FS.min())
    return d - 0.0150 * np.exp(-((P[:, 1] - 0.165) / 0.050) ** 2) * step(0.122, 0.080, P[:, 0]) * (P[:, 0] > 0)          # the shaft of the far boot is wider on its inner side, as painted


def boot_paint(P, N):
    q = foot(P)
    c = col(P, BOOT) * (1 + 0.10 * fbm(P, 22, 3, 31)[:, None])
    c = mix(c, hexc('8c5a3a'), 0.70 * step(0.25, 0.95, N[:, 1]) * step(0.07, 0.15, q[:, 2]))
    c = mix(c, hexc('cf9674'), 0.70 * gauss(np.stack([np.abs(q[:, 0] + 0.012 * np.sign(P[:, 0])), q[:, 1], q[:, 2]], 1), (0.012, 0.106, 0.138), (0.028, 0.022, 0.034)))
    c = mix(c, hexc('22130a'), 0.60 * step(0.050, 0.022, q[:, 1]))
    c = mix(c, hexc('22130a'), 0.62 * step(0.105, 0.200, q[:, 1]))
    c = mix(c, hexc('2a180d'), 0.45 * np.exp(-((q[:, 1] - 0.128 + 0.25 * q[:, 2]) / 0.0065) ** 2) * step(-0.02, 0.05, q[:, 2]))
    return mix(c, hexc('6f4a2c'), 0.30 * step(0.2, 0.9, fbm(P, 60, 2, 32)))


# ================================================================ brows and eyes
def on_head(x, y, lift):
    z = np.linspace(0.02, 0.22, 801).astype(F32)
    d = head_f(np.stack([np.full(801, x, F32), np.full(801, y, F32), z], 1)) - lift
    return np.array([x, y, z[np.flatnonzero(d < 0)[-1]]])


BROW_LINE = smooth_line([on_head(0.0330, 1.3085, 0.0006), on_head(0.0480, 1.3110, 0.0006), on_head(0.0670, 1.3035, 0.0006), on_head(0.0840, 1.2880, 0.0002)], 9)


def brow_f(P):
    return tube(mirror(P), BROW_LINE, np.interp(np.linspace(0, 1, 9), [0, 0.35, 0.7, 1], [0.0044, 0.0070, 0.0062, 0.0028]), 0.003)


def eye_f(P):
    return ellipsoid(mirror(P), EYE, EYE_R)


def eye_paint(P, N):
    """Warm white, brown iris, one clear light in each eye towards the sun."""
    s = np.where(P[:, 0] >= 0, 1.0, -1.0)
    q = (P - np.stack([s * EYE[0], np.full(len(P), EYE[1]), np.full(len(P), EYE[2])], 1)) / EYE_R
    q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6)
    x, y = q[:, 0] + s * 0.03 - 0.055, q[:, 1] + 0.015                                             # both look to the viewer's right
    front = step(0.0, 0.1, q[:, 2])
    r = np.hypot(x, y * 0.94) * 1.13
    c = col(P, hexc('ecdac4'))
    c = mix(c, hexc('c9a486'), 0.45 * step(0.35, 0.90, q[:, 1]))
    c = mix(c, hexc('2a150b'), front * step(1.030, 0.980, r))
    c = mix(c, hexc('5c3014'), front * step(0.93, 0.60, r) * step(0.30, -0.60, y))
    c = mix(c, hexc('140a06'), front * step(0.630, 0.550, r))
    c = mix(c, hexc('ffffff'), front * step(0.225, 0.180, np.hypot(x - 0.26, y - 0.38)))
    c = mix(c, hexc('f6d3a4'), front * 0.9 * step(0.130, 0.085, np.hypot(x + 0.28, y + 0.30)))
    return mix(c, hexc('2e160c'), 0.85 * step(0.74, 0.90, q[:, 1]))                                  # shade of the lashes


def flat(h):
    k = hexc(h)
    return lambda P, N: col(P, k)


# ================================================================ parts
def box_of(locks, pad=0.012):
    return tuple(np.min([s.lo for s in locks], 0) - pad), tuple(np.max([s.hi for s in locks], 0) + pad)


flo, fhi = box_of(FRINGE)
tlo, thi = box_of(TAIL, 0.015)
tlo = tuple(np.minimum(tlo, (-0.14, 0.93, -0.50)))
thi = tuple(np.maximum(thi, (0.12, 1.53, -0.105)))
parts = [
    Part('head', lambda P: smin(head_f(P), throat_f(P), 0.022), (-0.200, 0.925, -0.180), (0.200, 1.440, 0.200), 0.0038 * Q, 7600, head_paint, texel=2.0),
    Part('eyes', eye_f, (-0.097, 1.218, 0.075), (0.097, 1.302, 0.155), 0.0032 * Q, 1100, eye_paint, texel=3.0, mat='eye'),
    Part('brows', brow_f, (-0.110, 1.285, 0.05), (0.110, 1.345, 0.175), 0.0030 * Q, 520, flat('5e2a12'), texel=1.0),
    Part('hair', cap_f, (-0.190, 1.050, -0.205), (0.210, 1.485, 0.150), 0.0046 * Q, 3200, cap_paint, texel=1.3),
    Part('front_hair', front_f, (-0.200, 1.150, -0.140), (0.215, 1.490, 0.190), 0.0038 * Q, 5200, front_paint, texel=1.8, group=lambda P: (P[:, 0] > PART).astype(int)),
    Part('fringe', fringe_f, flo, fhi, 0.0034 * Q, 2200, fringe_paint, texel=1.6, loose=True, group=nearest(FRINGE)),
    Part('ponytail', tail_f, tlo, thi, 0.0044 * Q, 7400, tail_paint, texel=1.3, loose=True, group=tail_group),
    Part('shirt', shirt_f, (-0.300, 0.700, -0.135), (0.300, 1.115, 0.135), 0.0052 * Q, 4300, shirt_paint),
    Part('sleeves', under_f, (-0.290, 0.690, -0.060), (0.290, 0.895, 0.070), 0.0044 * Q, 1500, under_paint, loose=True),
    Part('gloves', glove_f, (-0.290, 0.540, -0.075), (0.290, 0.772, 0.115), 0.0038 * Q, 4200, glove_paint, texel=1.1, loose=True),
    Part('dungarees', dung_f, (-0.215, 0.140, -0.135), (0.215, 0.965, 0.150), 0.0055 * Q, 6400, dung_paint, texel=1.15),
    Part('straps', straps_f, (-0.130, 0.840, -0.130), (0.130, 1.110, 0.140), 0.0042 * Q, 1200, straps_paint),
    Part('buckles', buckles_f, (-0.155, 0.770, 0.010), (0.155, 0.970, 0.155), 0.0026 * Q, 620, brass_paint, mat='metal'),
    Part('belt', belt_f, (-0.175, 0.715, -0.145), (0.175, 0.780, 0.145), 0.0042 * Q, 900, belt_paint),
    Part('pouches', pouches_f, (-0.190, 0.680, -0.170), (0.190, 0.792, 0.180), 0.0034 * Q, 1500, pouches_paint, texel=1.1),
    Part('bag', bag_f, (-0.275, 0.470, -0.010), (0.045, 0.760, 0.225), 0.0044 * Q, 1500, bag_paint, texel=1.3),
    Part('bag_things', bag_things_f, (-0.290, 0.640, -0.030), (0.045, 0.860, 0.240), 0.0036 * Q, 620, bag_things_paint, texel=0.8),
    Part('pocket', pocket_f, (0.030, 0.390, -0.020), (0.250, 0.620, 0.170), 0.0040 * Q, 760, pocket_paint, texel=1.1),
    Part('herbs', herbs_f, (0.010, 0.520, -0.040), (0.290, 0.760, 0.200), 0.0034 * Q, 1900, herbs_paint, texel=0.8),
    Part('boots', boot_f, (-0.270, 0.010, -0.120), (0.270, 0.284, 0.245), 0.0046 * Q, 2700, boot_paint),
    Part('soles', sole_f, (-0.270, -0.010, -0.120), (0.270, 0.042, 0.245), 0.0042 * Q, 900, flat('3a2414'), texel=0.6),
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
shade(parts, F, reach=0.15, n=14 if QUICK else 26, steps=5, ground=0.0, fine=0.022 if QUICK else 0.010)
for p in parts:
    if p.name == 'eyes':
        p.ao = 0.55 + 0.45 * p.ao
    p.strength = 0.55 if p.name in ('head', 'eyes', 'brows') else 1.0                                  # cloth and hair take the deep warm shade of the painting, skin a light one
print(f'{time.time() - t0:5.1f}s occlusion', {p.name: int((~np.isfinite(p.ao)).sum()) for p in parts if not np.isfinite(p.ao).all()})


# ---------------------------------------------------------------- lids with a blink shape
def spot(name, p):
    """Atlas place of the painted point nearest to p."""
    q = NAMES[name]
    t = np.argmin(np.linalg.norm(q.V[q.T].mean(1) - np.asarray(p), axis=1))
    return q.UV.reshape(-1, 3, 2)[t].mean(0)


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
                edge0 = 63 - 45 * (abs(az) / np.radians(82)) ** 2.4
                edge1 = -60 + 30 * (abs(az) / np.radians(82)) ** 2.0
                sc = 1.075 if i < ns else 1.0
                for edge, dst, st in ((edge0, V0, still), (edge1, V1, steps)):
                    el = np.radians(86 + (edge - 86) * st[min(i, ns - 1)])
                    p = np.array([np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el)]) * EYE_R * sc
                    if i == ns - 1:                               # lashes: the edge swings out at the outer corner
                        k_ = max(0.0, np.degrees(az) * s - 38) / 44
                        p = p + np.array([s * 0.0050, 0.0036 if dst is V0 else -0.0020, 0.0026]) * k_ ** 1.5 + np.array([0, 0, 0.0012])
                    dst.append(EYE * [s, 1, 1] + p)
                C.append(i)
        for i in range(ns):
            for k in range(na):
                a = base + i * (na + 1) + k
                b = a + na + 1
                T += [[a, b, a + 1], [a + 1, b, b + 1]]
    V0, V1, T, C = np.array(V0), np.array(V1), np.array(T), np.array(C)
    n, n1 = np.zeros_like(V0), np.zeros_like(V0)
    fn = np.cross(V0[T[:, 1]] - V0[T[:, 0]], V0[T[:, 2]] - V0[T[:, 0]])
    ctr = np.where(V0[T[:, 0], 0] > 0, 1, -1)[:, None] * [1, 0, 0] * EYE + [0, 1, 1] * EYE
    rim = C[T].min(1) >= ns - 1
    flip = np.where(rim, fn @ [0, -0.7, 0.3], ((V0[T].mean(1) - ctr) * fn).sum(1)) < 0
    T[flip] = T[flip][:, ::-1]
    fn[flip] *= -1
    f1 = np.cross(V1[T[:, 1]] - V1[T[:, 0]], V1[T[:, 2]] - V1[T[:, 0]])
    for c in range(3):
        np.add.at(n, T[:, c], fn)
        np.add.at(n1, T[:, c], f1)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    n1 /= np.maximum(np.linalg.norm(n1, axis=1, keepdims=True), 1e-9)
    row = C[T].min(1)
    lash = (row >= ns - 2) | (row == ns - 3)                      # the edge itself and the line that shows when the eye is shut
    uv = np.where(np.repeat(lash, 3)[:, None], LASH, spot('head', (0.060, 1.3000, 0.138))).astype(F32)
    return V0.astype(F32), V1.astype(F32), n.astype(F32), n1.astype(F32), T, uv


# ---------------------------------------------------------------- weights
j, binr = read_glb(src)
J = {j['nodes'][k]['name']: i for i, k in enumerate(j['skins'][0]['joints'])}


def blend(*pairs):
    """pairs of (joint, weight arrays) to JOINTS and WEIGHTS"""
    n = len(pairs[0][1])
    W = np.zeros((n, len(J)))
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
    a = step(SPINE - 0.07, SPINE + 0.07, y)
    b = step(CHEST - 0.09, CHEST + 0.06, y)
    return ('hips', 1 - a), ('spine', a * (1 - b)), ('chest', a * b)


def leg_weights(x, y, hip=True):
    th = step(HIPS + 0.040, HIPS - 0.085, y)
    sh = step(KNEE[1] + 0.055, KNEE[1] - 0.055, y)
    r = step(-0.028, 0.028, x)
    o = [(k, v * (1 - th)) for k, v in spinal(y)]
    for s, k in (('_r', r), ('_l', 1 - r)):
        o += [('thigh' + s, th * (1 - sh) * k), ('shin' + s, th * sh * k)]
    return o


def weights(p):
    V = p.V
    x, y, z = V[:, 0], V[:, 1], V[:, 2]
    one = np.ones(len(V))
    n = p.name
    if n == 'head':
        neck = step(1.040, 1.092, y + 0.9 * np.maximum(z - 0.045, 0) * step(1.045, 1.080, y))
        ym = smile(x)[0]
        jw = step(1.139, 1.104, y) * step(0.020, 0.090, z) * step(0.105, 0.060, np.abs(x)) * step(1.065, 1.090, y)
        low = step(0.004, -0.013, y - ym) * step(0.08, 0.10, z)                      # wider than the mesh is fine, so that the lips stretch evenly
        jw = np.maximum(jw, low * step(1.065, 1.090, y) * step(0.073, 0.048, np.abs(x)))
        return blend(('chest', 1 - neck), ('head', neck * (1 - jw)), ('jaw', neck * jw))
    if n in ('eyes', 'brows', 'hair', 'front_hair', 'fringe'):
        return blend(('head', one))
    if n == 'ponytail':
        t = step(PTIP[1] + 0.075, PTIP[1] - 0.075, y)
        return blend(('pony_base', 1 - t), ('pony_tip', t))
    side = x > 0
    if n in ('sleeves', 'wrists', 'gloves'):
        hand = one if n == 'gloves' else (step(WRIST[1] + 0.022, WRIST[1] - 0.022, y) if n == 'wrists' else 0 * one)
        return blend(('forearm_r', (1 - hand) * side), ('hand_r', hand * side), ('forearm_l', (1 - hand) * ~side), ('hand_l', hand * ~side))
    if n == 'shirt':
        ax = np.abs(x)
        along = (np.stack([ax, y, z], 1) - SL_A) @ SL_D
        arm = step(0.000, 0.090, along) * step(0.084, 0.140, ax)
        fore = 0.42 * step(ELBOW[1] + 0.045, ELBOW[1] - 0.010, y) * arm
        w = [(k, v * (1 - arm)) for k, v in spinal(y)]
        return blend(*w, ('upper_arm_l', (arm - fore) * ~side), ('upper_arm_r', (arm - fore) * side), ('forearm_l', fore * ~side), ('forearm_r', fore * side))
    if n == 'dungarees':
        return blend(*leg_weights(x, y))
    if n in ('pocket', 'herbs'):
        return blend(('thigh_r', one))
    if n in ('boots', 'soles'):
        ft = step(ANKLE[1] + 0.012, ANKLE[1] - 0.048, y)
        o = []
        for s, k in (('_r', side), ('_l', ~side)):
            o += [('shin' + s, (1 - ft) * k), ('foot' + s, ft * k)]
        return blend(*o)
    if n in ('belt', 'pouches'):
        return blend(*spinal(np.full(len(V), BY)))
    if n in ('bag', 'bag_things'):
        t = 0.30 * step(0.66, 0.52, y)
        return blend(('hips', 0.62 * (1 - t)), ('spine', 0.38 * (1 - t)), ('thigh_l', t))
    return blend(*spinal(y))                                       # straps, buckles


# ---------------------------------------------------------------- file: rig and actions copied, mesh replaced
size = 1024 if QUICK else 2048
TOUCH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'touch_leina.json')               # broad touches of colour, measured with touch.py
if os.path.exists(TOUCH) and '--plain' not in sys.argv:
    for n, q in json.load(open(TOUCH)).items():
        for p in parts:
            if p.name == n:
                p.paint = touched(p.paint, q['at'], q['r'])
if '--shape' in sys.argv:
    save_shape(out.replace('.glb', '_shape.npz'), parts, weights, [j['nodes'][k]['name'] for k in j['skins'][0]['joints']])
tex = bake(parts, size, tint=(0.46, 0.30, 0.25), strength=1.0, fill=tuple(HAIR_D))
# a free corner of the atlas becomes the colour of the lashes
used = np.zeros((size, size), bool)
for p in parts:
    u = np.clip((p.UV.reshape(-1, 2) * size).astype(int), 0, size - 1)
    used[u[:, 1], u[:, 0]] = True
free = None
for k in (size // 64, size // 100, size // 170, size // 256):
    free = free or next(((a, b, k) for a in range(size - 2 * k, k, -k) for b in range(size - 2 * k, k, -k) if not used[a - k:a + 2 * k, b - k:b + 2 * k].any()), None)
assert free, 'no room in the atlas for the colour of the lashes'
a, b, k = free
tex[a:a + k, b:b + k] = hexc('3b1a0c')
LASH = np.array([(b + k / 2) / size, (a + k / 2) / size])
print(f'{time.time() - t0:5.1f}s paint', 'lash corner', free)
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
    o = bv.get('byteOffset', 0) + acc.pop('byteOffset', 0)
    n = acc['count'] * {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[acc['type']] * 4
    assert acc['componentType'] == 5126 and not bv.get('byteStride')
    acc['bufferView'] = g.view(binr[o:o + n])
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
ti = g.image(png_bytes(tex), 'leina_basecolor')
mats = dict(main=g.material('Leina_painted', tex=ti, rough=0.86), eye=g.material('Leina_eyes', tex=ti, rough=0.30), metal=g.material('Leina_metal', tex=ti, rough=0.45))
prims, counts = [], {}
for m in ('main', 'eye', 'metal'):
    group = [p for p in parts if p.mat == m]
    if not group:
        continue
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
g.j['nodes'][mesh_node]['mesh'] = g.mesh('Leina_body', prims)
if 'head' in [p.name for p in parts]:
    V0, V1, Nl, Nl1, Tl, Ul = lids()
    lm = g.material('Leina_lids', tex=ti, rough=0.86, two_sided=True)
    jj = np.zeros((len(V0), 4), np.uint8)
    jj[:, 0] = J['head']
    ww = np.zeros((len(V0), 4), F32)
    ww[:, 0] = 1
    lid = g.mesh('Leina_lids', [g.prim(V0, Nl, Tl, lm, uv=Ul, joints=jj, weights=ww, morphs=[(V1 - V0, Nl1 - Nl)])], targets=['blink'])
    parent = next(i for i, n in enumerate(g.j['nodes']) if mesh_node in n.get('children', []))
    g.j['nodes'].append(dict(name='leina_lids', mesh=lid, skin=0))
    g.j['nodes'][parent]['children'].append(len(g.j['nodes']) - 1)
    counts['lids'] = len(Tl)
g.save(out)
json.dump(dict(parts=counts, triangles=sum(counts.values()), texture=size), open(out.replace('.glb', '_parts.json'), 'w'), indent=1)
print(f'{time.time() - t0:5.1f}s', sum(counts.values()), 'triangles', counts)
