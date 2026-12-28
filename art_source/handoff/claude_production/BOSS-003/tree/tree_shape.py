"""Shapes and colours of the tree boss as distance functions (metres, y up, front +Z, right side x > 0). See build_tree.py."""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools'))
import clay as C
from clay import F32, smin, smax, step, lerp, hexc

# ------------------------------------------------ joints of the rest pose (right side; the left side is the mirror picture)
PALM, UP, BUTT, FORK = 0.10, 0.80, 1.00, 0.50                               # wrist to staff; hand to the fork; hand to the foot of the staff; length of the fork
J = dict(root=(0, 0, 0), hips=(0, 0.86, 0), body=(0, 0.92, 0), head=(0, 1.16, 0), crown=(0, 1.93, -0.02),
         upper_arm_r=(0.33, 1.17, 0.0), fore_arm_r=(0.81, 1.17, 0.0), hand_r=(1.29, 1.17, 0.0),
         thigh_r=(0.20, 0.86, 0.0), shin_r=(0.255, 0.50, 0.05), foot_r=(0.27, 0.17, -0.01))
J = {k: np.array(v, float) for k, v in J.items()}
J['staff'] = J['hand_r'] + [PALM, 0, 0]
VTOP, VLEN = 0.74, 0.60                                                     # the vine that can come loose: from below the fork down to the hand
VT = (0.08, 0.50, 0.92)                                                     # where along the vine its three bones sit
for _i, _t in enumerate(VT):
    J[f'vine{_i + 1}'] = J['staff'] + [0, VTOP - VLEN * _t, 0]


def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-9)


def frame(z, up=(0, 1, 0)):
    z = unit(z)
    x = unit(np.cross(up, z))
    return np.stack([x, np.cross(z, x), z], 1)


# ------------------------------------------------ trunk: body and head in one
FY, FR = 1.56, 0.395                                                        # height of the middle of the face, radius of the trunk there
_y = np.linspace(0.60, 2.20, 321)
_r = np.interp(_y, [0.60, 0.80, 0.88, 0.98, 1.10, 1.22, 1.34, 1.46, 1.58, 1.70, 1.82, 1.94, 2.06, 2.20], [0.30, 0.335, 0.372, 0.396, 0.384, 0.366, 0.378, 0.400, 0.402, 0.384, 0.346, 0.292, 0.25, 0.23])
_k = np.exp(-0.5 * (np.arange(-24, 25) / 8.0) ** 2)
_r = np.convolve(np.pad(_r, 24, mode='edge'), _k / _k.sum(), 'valid')
_s = np.sqrt(1 + np.gradient(_r, _y) ** 2)


def f_trunk0(P):
    """The smooth trunk, without folds, knots and nose: the face lies on it."""
    y = P[:, 1]
    rho = np.hypot(P[:, 0], P[:, 2] / 0.965)
    d = (rho - np.interp(y, _y, _r)) / np.interp(y, _y, _s)
    d = smax(d, 0.765 - y, 0.20)
    return smax(d, y - 2.06, 0.10).astype(F32)


def azim(P):
    return np.arctan2(P[:, 0], P[:, 2])


def face_mask(P):
    """1 on the face, where the bark is smooth."""
    a = np.abs(azim(P))
    return step(1.12, 0.80, a) * step(1.21, 1.31, P[:, 1])


def folds(P, wide=0.50):
    """Soft bark folds that wander up the trunk: 1 in the middle of a fold."""
    a, y = azim(P), P[:, 1]
    w = 13 * a + 0.9 * np.sin(3.3 * y + 1.3 * np.sin(2 * a + 1)) + 0.8 * C.noise(P * np.array([2.6, 1.6, 2.6], F32), 1.0, 5)
    g = step(wide, 1.0, np.cos(w)) * (0.45 + 0.75 * step(-0.45, 0.35, C.noise(P * np.array([4.0, 2.2, 4.0], F32), 1.0, 9)))
    return g * (1 - face_mask(P)) * step(0.80, 0.90, y)


def surf(f, az, y, out=0.0, c=(0, 0)):
    """The place on a shape in the direction az (radians) at the height y, and the normal there."""
    d = np.array([np.sin(az), 0, np.cos(az)])
    o = np.array([c[0], y, c[1]], float)
    lo, hi = 0.02, 0.9
    for _ in range(40):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f((o + d * m)[None].astype(F32))[0] < 0 else (lo, m)
    p = o + d * lo
    n = unit(C.grad(f, p[None].astype(F32), 0.004)[0])
    return p + n * out, n


KNOT = [(-31, 1.03, 0.062), (150, 1.50, 0.078), (98, 1.70, 0.056), (-118, 1.10, 0.066), (-150, 1.74, 0.060), (62, 0.98, 0.044)]      # round knots: angle, height, size
KN_P = [surf(f_trunk0, np.radians(a), y) for a, y, r in KNOT]
NOSE, NOSE_N = surf(f_trunk0, 0.0, FY - 0.055)


def f_trunk(P):
    d = f_trunk0(P) + 0.0135 * folds(P)
    for (a, y, r), (p, n) in zip(KNOT, KN_P):
        R = frame(n)
        d = smin(d, C.ellipsoid(P, p, (r, r * 1.12, r * 0.42), R), 0.020)
        d = smax(d, -C.ellipsoid(P, p + n * r * 0.52, (r * 0.52, r * 0.60, r * 0.26), R), 0.012)
    return smin(d, C.ellipsoid(P, NOSE + NOSE_N * 0.016, (0.058, 0.052, 0.050)), 0.014).astype(F32)


# ------------------------------------------------ crown: plump cushions of big leaves
CUSH = [(0.02, 2.20, 0.27, 0.215), (0.33, 2.18, 0.22, 0.225), (-0.32, 2.19, 0.23, 0.220), (0.58, 2.16, 0.02, 0.255), (-0.59, 2.14, 0.03, 0.250), (0.50, 2.18, -0.30, 0.245), (-0.48, 2.15, -0.31, 0.255), (0.17, 2.13, -0.44, 0.245), (-0.17, 2.18, -0.45, 0.235),
        (0.18, 2.44, 0.23, 0.225), (-0.21, 2.46, 0.21, 0.235), (0.52, 2.43, -0.10, 0.250), (-0.54, 2.42, -0.10, 0.245), (0.32, 2.46, -0.36, 0.235), (-0.08, 2.45, -0.44, 0.235), (-0.38, 2.47, -0.33, 0.225),
        (0.25, 2.65, -0.02, 0.220), (-0.25, 2.66, -0.05, 0.230), (0.01, 2.69, 0.05, 0.215), (0.04, 2.67, -0.23, 0.220)]
RINGS = ((6, 0.14, 0.92, 0.215, 0.98, 1.09), (9, 0.74, 1.50, 0.225, 0.94, 1.04), (10, 1.32, 2.10, 0.235, 0.88, 0.97))      # leaves, from angle, to angle, half width, height at the root and at the tip
MID = np.array([0, 2.30, -0.08])


def leaves():
    """Every cushion: middle, radius, and its leaves as three round cones in a row (points, radii)."""
    out = []
    for i, (x, y, z, r) in enumerate(CUSH):
        g = np.random.RandomState(300 + i)
        c = np.array([x, y, z])
        ax = unit(0.75 * unit(c - MID) + [0, 0.85, 0.10])
        F = frame(ax, (0.2, 0.1, 1.0))                                          # its z is the top of the cushion
        L, ph = [], g.uniform(0, 6.28)
        for n, a0, a1, wide, low, high in RINGS:
            ph += np.pi / n + g.uniform(-0.2, 0.2)
            for k in range(n):
                az, s = ph + 2 * np.pi * (k + g.uniform(-0.16, 0.16)) / n, g.uniform(0.88, 1.12)
                q = []
                for t in (0, 0.36, 0.70, 1.0):
                    po = a0 + (a1 - a0) * t * s
                    e = F @ np.array([np.sin(po) * np.cos(az), np.sin(po) * np.sin(az), np.cos(po)])
                    e = unit(e + np.array([0, -0.26 * t, 0]))                    # its own weight pulls it down
                    q.append(e)
                fat = wide * s ** 0.5 * g.uniform(0.92, 1.08) * np.array([0.62, 0.98, 1.06, 0.80])
                top = lerp(low, high * g.uniform(0.98, 1.03), np.array([0, 0.4, 0.75, 1.0]))
                L.append((c + np.array(q) * ((top - fat) * r)[:, None], fat * r))
        out.append((c.astype(F32), r, L))
    return out


LEAVES = leaves()


def crown_at(P):
    """Distance to the crown; for points close to it also the nearest leaf, how far along the leaf, the gap to the next leaf and the height in its cushion."""
    n = len(P)
    d = C.ellipsoid(P, MID + [0, 0.02, 0.0], (0.58, 0.33, 0.42)).astype(F32)
    one, two, who, along = np.full(n, 9.0, F32), np.full(n, 9.0, F32), np.full(n, -1), np.zeros(n, F32)
    num = 0
    for c, r, L in LEAVES:
        e = np.linalg.norm(P - c, axis=1)
        m = np.flatnonzero(e < r * 1.45)
        far = e - r * 1.03
        far[m] = 9
        d = np.minimum(d, far)
        if not len(m):
            num += len(L)
            continue
        Q = P[m]
        b = (e[m] - 0.88 * r).astype(F32)
        for pts, rad in L:
            q = None
            for k in range(3):
                x = C.cone(Q, pts[k], pts[k + 1], rad[k], rad[k + 1])
                q = x if q is None else np.minimum(q, x)
            b = smin(b, q, 0.013)
            o = one[m]
            new = q < o
            two[m] = np.where(new, o, np.minimum(two[m], q))
            one[m] = np.where(new, q, o)
            ax = pts[3] - pts[0]
            t = np.clip((Q - pts[0]) @ ax / (ax @ ax), 0, 1)
            along[m] = np.where(new, t, along[m])
            who[m] = np.where(new, num, who[m])
            num += 1
        d[m] = smin(d[m], b, 0.010)
    return d.astype(F32), one, two, who, along


def f_crown(P):
    return crown_at(P)[0]


def on_crown(az, el, out=0.0):
    a, e = np.radians(az), np.radians(el)
    d = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)])
    t = np.linspace(1.3, 0.2, 441)
    f = f_crown((MID + d * t[:, None]).astype(F32))
    k = int(np.argmax(f < 0))
    p = MID + d * t[k]
    n = unit(C.grad(f_crown, p[None].astype(F32), 0.03)[0])
    return p + n * out, n


# ------------------------------------------------ limbs like bent branches
def thorn(P, d, base, axis, ln, r=0.036):
    """A blunt, plump cone as on a toy."""
    a = unit(axis)
    return smin(d, C.cone(P, np.asarray(base) + a * 0.01, np.asarray(base) + a * ln, r, 0.0185), 0.016)


TH_U = [((0.13, 0.055, 0.0), (0.25, 1.0, 0.15), 0.082), ((0.27, -0.045, -0.02), (0.2, -0.9, -0.5), 0.078), ((0.34, 0.055, 0.02), (0.35, 0.9, 0.45), 0.076)]
TH_F = [((0.10, -0.04, -0.03), (0.3, -0.8, -0.6), 0.076), ((0.17, 0.05, 0.0), (0.35, 1.0, 0.0), 0.084), ((0.31, 0.035, 0.03), (0.4, 0.7, 0.75), 0.070), ((0.33, -0.045, 0.0), (0.4, -1.0, 0.1), 0.070)]


def _arm(P, a, b, ball, r0, r1, bend, th, only=False):
    m1, m2 = a + (b - a) * 0.34 + bend, a + (b - a) * 0.70 - 0.5 * np.asarray(bend)
    d = C.tube(P, [a, m1, m2, b], [r0, r0 * 1.02, r1 * 0.98, r1], 0.03)
    d = smin(C.sphere(P, a, ball), d, 0.02)
    e = np.full(len(P), 9.0, F32)
    s = d
    for q, x, ln in th:
        q, x = a + np.array(q), unit(x)
        s = thorn(P, s, q, x, ln)
        if only:
            t = (P - q) @ x / ln                                                # how far along the thorn
            e = np.where(np.linalg.norm(P - q - np.outer(t * ln, x), axis=1) < 0.045, np.minimum(e, 1 - t), e)
    return e if only else s


UA = (J['upper_arm_r'], J['fore_arm_r'], 0.105, 0.076, 0.064, np.array([0, 0.022, 0.006]), TH_U)
FA = (J['fore_arm_r'], J['hand_r'], 0.086, 0.066, 0.060, np.array([0, -0.020, 0.004]), TH_F)


def f_uarm(P):
    return _arm(P, *UA)


def f_farm(P):
    return _arm(P, *FA)


G0 = J['staff']


def f_fist(P):
    """The hand that holds the staff: a round palm and three twig fingers round the stick."""
    d = smin(C.sphere(P, J['hand_r'] + [0.005, 0, 0], 0.070), C.ellipsoid(P, G0 + [-0.040, 0, -0.012], (0.062, 0.086, 0.066)), 0.03)
    for y, s, h in ((0.066, 0.95, 0.014), (0.0, 1.0, 0.0), (-0.066, 0.92, -0.014)):
        q = [G0 + np.array(v) * [s, 1, s] for v in ((-0.065, y * 0.8, 0.035), (-0.018, y, 0.078), (0.048, y + h, 0.066), (0.082, y + h, 0.012))]
        d = smin(d, C.tube(P, q, [0.032, 0.031, 0.030, 0.029], 0.01), 0.008)
    return d


def f_open(P):
    """The free hand: three twig fingers, spread and a little bent, with round tips."""
    o = J['hand_r']
    d = smin(C.sphere(P, o + [0.005, 0, 0], 0.070), C.ellipsoid(P, o + [0.065, 0, 0.0], (0.066, 0.074, 0.055)), 0.03)
    for a, b, c in (((0.09, 0.045, 0.0), (0.165, 0.100, 0.018), (0.215, 0.180, 0.045)), ((0.10, 0.0, 0.004), (0.185, 0.012, 0.022), (0.270, 0.018, 0.062)), ((0.08, -0.045, 0.012), (0.140, -0.095, 0.044), (0.185, -0.138, 0.096))):
        d = smin(d, C.tube(P, [o + a, o + b, o + c], [0.038, 0.034, 0.033], 0.012), 0.014)
    return smin(d, C.cone(P, o + [0.150, 0.088, 0.012], o + [0.132, 0.150, 0.008], 0.024, 0.021), 0.012)


def f_thigh(P):
    a, b = J['thigh_r'], J['shin_r']
    m = a * 0.45 + b * 0.55 + [0.016, 0, 0.012]
    return smin(C.sphere(P, a, 0.140), C.tube(P, [a, m, b], [0.112, 0.102, 0.088], 0.03), 0.02)


def f_shin(P):
    a, b = J['shin_r'], J['foot_r']
    m = a * 0.45 + b * 0.55 + [0.010, 0, -0.012]
    d = smin(C.sphere(P, a + [0, 0, 0.006], 0.104), C.tube(P, [a, m, b], [0.088, 0.088, 0.100], 0.03), 0.02)
    return smin(d, C.ellipsoid(P, a + [0.045, 0.004, 0.070], (0.040, 0.044, 0.034)), 0.016)          # a small knot on the knee


FYAW = 8
TOES = ((-24, 0.255, 0.056), (22, 0.275, 0.060), (88, 0.215, 0.054), (178, 0.170, 0.054))      # root toes: direction, reach, thickness


def f_foot(P):
    a = J['foot_r']
    c = np.array([a[0], 0.0, 0.0])
    d = smin(C.sphere(P, a, 0.106), C.ellipsoid(P, c + [0, 0.085, 0.01], (0.118, 0.090, 0.118)), 0.05)
    for w, ln, r in TOES:
        w = np.radians(w + FYAW)
        e = np.array([np.sin(w), 0, np.cos(w)])
        s = np.array([e[2], 0, -e[0]])
        q = [a + [0, 0.010, 0] + e * 0.02, c + e * 0.110 + [0, 0.118, 0], c + e * (ln * 0.72) + s * 0.016 + [0, r * 1.14, 0], c + e * (ln - r * 0.3) + [0, r * 0.90, 0]]
        d = smin(d, C.tube(P, q, [0.070, r * 1.14, r * 1.02, r * 0.88], 0.03), 0.022)
    return smax(d, -P[:, 1], 0.020)


# ------------------------------------------------ staff, fork, vine
KNOB = ((-0.62, 0.054), (0.47, 0.054))
PRONG = [[(0.0, 0.0, 0.0), (0.058, 0.105, 0.012), (0.150, 0.235, 0.022), (0.158, 0.385, 0.010), (0.112, 0.470, 0.0)], [(0.0, 0.0, 0.0), (-0.050, 0.120, -0.012), (-0.138, 0.215, -0.022), (-0.172, 0.340, -0.014), (-0.150, 0.420, 0.0)]]


def f_fork(P):
    o = G0 + [0, UP, 0]
    d = C.sphere(P, o + [0, -0.01, 0], 0.056)
    for q in PRONG:
        d = smin(d, C.tube(P, [o + np.array(v) for v in q], [0.046, 0.045, 0.041, 0.039, 0.046], 0.02), 0.030)
    return smin(d, C.cone(P, o + [0.152, 0.255, 0.022], o + [0.216, 0.312, 0.044], 0.030, 0.027), 0.016)       # a small side twig


def f_staff(P):
    g = G0
    pts = [g + [0, -BUTT + 0.045, 0], g + [0.010, -0.60, 0.006], g + [-0.004, -0.15, 0], g + [0.002, 0.20, 0], g + [-0.008, 0.52, 0.004], g + [0, UP, 0]]
    d = C.tube(P, pts, [0.046, 0.041, 0.040, 0.040, 0.040, 0.045], 0.02)
    for y, r in KNOB:
        d = smin(d, C.ellipsoid(P, g + [0.0, y, 0.004], (r, 0.040, r)), 0.022)
    d = smin(d, C.cone(P, g + [0.02, 0.47, 0.02], g + [0.060, 0.525, 0.062], 0.026, 0.021), 0.014)               # the stump of a twig
    return smin(d, f_fork(P), 0.02)


WIRE = 0.0250


def coil(P, top, ln, turns, rad, start=0.0):
    """Distance to a vine that winds down the staff and the share (0 to 1) of the way along it."""
    q = P - np.asarray(G0, F32)
    w = (np.arctan2(q[:, 2], q[:, 0]) / (2 * np.pi) - start)
    s = (top - q[:, 1]) / ln * turns
    n = np.round(s - w)
    best, at = np.full(len(P), 9.0, F32), np.zeros(len(P), F32)
    for k in (-1, 0, 1):
        t = np.clip(w + n + k, 0, turns)
        c = helix(t / turns, top, ln, turns, rad, start) - G0
        d = np.linalg.norm(q - c, axis=1)
        m = d < best
        best[m], at[m] = d[m], (t / turns)[m]
    return best.astype(F32), at


def helix(t, top, ln, turns, rad, start=0.0):
    t = np.asarray(t, float)
    w = 2 * np.pi * (t * turns + start)
    return np.stack([rad * np.cos(w), top - ln * t, rad * np.sin(w)], -1) + G0


VINE = (VTOP, VLEN, 3.25, 0.062, 0.10)
VLOW = (-0.17, 0.66, 2.5, 0.062, 0.35)


def f_vine(P):
    d, t = coil(P, *VINE)
    d = d - WIRE * (1 - 0.18 * t)
    return smin(d, C.sphere(P, helix(1.0, *VINE), 0.034), 0.012)


def f_vlow(P):
    d, t = coil(P, *VLOW)
    return d - WIRE * (1.05 - 0.25 * t)


# ------------------------------------------------ small things that are made once and set in many places. They grow along +Z, their back is +Y
def f_leaf(P):
    """A plump oval leaf with a soft point, its middle a little hollow."""
    t = np.clip(P[:, 2] / 0.13, 0, 1)
    b = 0.018 * np.sin(np.pi * t) - 0.012 * t
    q = P - np.stack([0 * t, b, 0 * t], 1).astype(F32)
    d = smin(C.ellipsoid(q, (0, 0, 0.066), (0.042, 0.017, 0.062)), C.cone(q, (0, 0, 0.09), (0, 0, 0.132), 0.017, 0.009), 0.024)
    d = smin(d, C.cone(q, (0, 0, -0.006), (0, 0, 0.03), 0.010, 0.012), 0.012)
    return d + 0.004 * np.exp(-(P[:, 0] / 0.008) ** 2) * step(0.0, 0.004, P[:, 1] - b)


def f_acorn(P):
    """Hangs along +Z: the cap at the top (z small), the nut below."""
    nut = smin(C.ellipsoid(P, (0, 0, 0.060), (0.040, 0.040, 0.054)), C.sphere(P, (0, 0, 0.112), 0.010), 0.012)
    cap = smax(C.ellipsoid(P, (0, 0, 0.040), (0.052, 0.052, 0.044)), P[:, 2] - 0.050, 0.012)
    return np.minimum(smin(cap, C.cone(P, (0, 0, -0.022), (0, 0, 0.01), 0.011, 0.012), 0.012), nut)


def f_flower(P):
    """Five plump petals round a button; it looks along +Z."""
    d = C.ellipsoid(P, (0, 0, 0.008), (0.040, 0.040, 0.013))
    for k in range(5):
        a = 2 * np.pi * k / 5 + 0.3
        e = np.array([np.cos(a), np.sin(a), 0])
        d = smin(d, C.ellipsoid(P, e * 0.046 + [0, 0, 0.013], (0.032, 0.031, 0.017), frame([-0.30 * e[0], -0.30 * e[1], 1.0], (-e[1], e[0], 0))), 0.006)
    return smin(d, C.ellipsoid(P, (0, 0, 0.021), (0.021, 0.021, 0.017)), 0.003)


def grow(out, back):
    """Rotation of a small thing: it grows along out, its back looks along back."""
    z = unit(out)
    y = unit(np.asarray(back, float) - (np.asarray(back, float) @ z) * z)
    return np.stack([np.cross(y, z), y, z], 1)


# ------------------------------------------------ face
def face_uv(P):
    return azim(P) * FR, P[:, 1] - FY


def on_face(u, v, out=0.0):
    return surf(f_trunk0, u / FR, FY + v, out)


EYE_U, EYE_V = 0.152, 0.078
E_R = (0.107, 0.122, 0.052)
EYE = []
for s in (-1, 1):
    p, d = on_face(s * EYE_U, EYE_V, -0.012)
    EYE.append((p, frame(d)))


def f_eyes(P):
    return np.minimum(*[C.ellipsoid(P, p, E_R, R) for p, R in EYE])


def _line(pts, r, out=0.004, left=None, lump=0.0):
    """A soft worm on the face, on both sides; left: other places for the left side."""
    q = [on_face(a, e, out)[0] for a, e in pts]
    q2 = q if left is None else [on_face(a, e, out)[0] for a, e in left]
    r = r if isinstance(r, (list, tuple)) else [r] * len(q)

    def f(P):
        M = C.mirror(P)
        d = C.tube(M, q, r, 0.004)
        if left is not None:
            d = np.where(P[:, 0] > 0, d, C.tube(M, q2, r, 0.004))
        return (d - lump * C.noise(P, 34.0, 8) if lump else d).astype(F32)
    return f


def arc(c, w, h, n=9):
    t = np.linspace(-1, 1, n)
    return [(c[0] + w * x, c[1] + h * (1 - x * x)) for x in t]


f_closed = _line(arc((EYE_U, 0.092), 0.088, -0.052), 0.0185)
# Cushions of moss, high and round. The outer ends drop: seen from above and turned by 45 degrees the far brow must not look like a frown (brows.py measures it)
BROW_S = [(0.060, 0.268), (0.098, 0.280), (0.140, 0.275), (0.180, 0.250), (0.212, 0.208)]
BROW_P = [(0.060, 0.274), (0.098, 0.288), (0.140, 0.284), (0.180, 0.258), (0.214, 0.212)]
f_brow_g = _line(BROW_P, [0.032, 0.038, 0.041, 0.038, 0.031], 0.012, left=[(a, e - 0.012) for a, e in BROW_P], lump=0.007)
f_brow_s = _line(BROW_S, [0.029, 0.034, 0.036, 0.034, 0.028], 0.011, left=[(a, e - 0.007) for a, e in BROW_S], lump=0.007)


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


M_W, M_V, CURL = 0.152, -0.172, 2.35                                        # wavy mouth: half its width, height of its middle, how much its corners look up


def jag_top(u):
    """The upper lip: soft waves; the ends of the mouth look up."""
    return M_V + CURL * u * u + 0.0095 * np.cos(np.pi * u / 0.0435) * step(M_W, M_W * 0.70, np.abs(u))


def jag2(u, v):
    x = np.clip(np.abs(u) / M_W, 0, 1)
    low = M_V + CURL * u * u - 0.080 * np.sqrt(np.maximum(1 - x ** 2.4, 0))
    return np.maximum(smax((v - jag_top(u)) * 0.76, (low - v) * 0.85, 0.010), np.abs(u) - M_W)


TEETH_J = [[(-0.052, M_V + 0.03), (-0.010, M_V + 0.03), (-0.015, M_V - 0.016), (-0.047, M_V - 0.016)], [(0.010, M_V + 0.03), (0.052, M_V + 0.03), (0.047, M_V - 0.016), (0.015, M_V - 0.016)]]
_a = np.linspace(-1, 1, 13)
S_V = -0.158
SMILE = [(0.166 * x, S_V + 0.058 * x * x) for x in _a] + [(0.166 * x, S_V + 0.058 * x * x - 0.098 * (1 - x * x) ** 0.6) for x in _a[::-1][1:-1]]
TEETH_S = [[(-0.054, S_V + 0.03), (-0.007, S_V + 0.03), (-0.012, S_V - 0.020), (-0.048, S_V - 0.020)], [(0.007, S_V + 0.03), (0.054, S_V + 0.03), (0.048, S_V - 0.020), (0.012, S_V - 0.020)]]


def f_mouth(outline, teeth, tr=0.012):
    def f(P):
        u, v = face_uv(P)
        h = np.abs(f_trunk0(P))
        o = outline(u, v)
        d = smax(o - 0.008, h - 0.009, 0.008)
        for t in teeth:                                                      # teeth grow out of the lip and never leave the mouth
            d = np.minimum(d, smax(smax(poly(u, v, t) - tr, o - 0.004, 0.006), h - 0.019, 0.012))
        return d
    return f


def smile2(u, v):
    return poly(u, v, SMILE)


f_jag = f_mouth(jag2, TEETH_J)
f_smile = f_mouth(smile2, TEETH_S)
O_C, O_R = (0.0, -0.190), (0.052, 0.059)


def o_dist(P):
    u, v = face_uv(P)
    k = np.hypot((u - O_C[0]) / O_R[0], (v - O_C[1]) / O_R[1])
    return (k - 1) * 0.055


def f_round(P):
    d, h = o_dist(P), f_trunk0(P)
    disc = smax(d, np.abs(h) - 0.007, 0.006)
    return smin(disc, np.hypot(d - 0.008, h) - 0.0175, 0.004)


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


def black(P):
    return np.zeros_like(P)


BARK = (('2e1a16', '4a2a22', '694238'), ('5e422e', '805e3e', '9e7a52'))


def streaks(P, axis, seed):
    """Fine lines along a limb."""
    a = unit(axis)
    q = P - np.outer(P @ a, a) * 0.86
    return C.fbm(q.astype(F32), 26.0, 2, seed)


def p_bark(axis, seed=21, amount=0.30):
    def f(P, N):
        if MODE[0] == 2:
            return black(P)
        c = shades(P, N, *pal(*BARK), seed=seed, amount=amount)
        return mix(c, hexc(pal(BARK[0][0], BARK[1][0])), 0.42 * step(0.12, 0.55, streaks(P, axis, seed + 3)))
    return f


def p_trunk(P, N):
    g = folds(P, 0.40)
    if MODE[0] == 2:
        return (0.34 * step(0.55, 1.0, g))[:, None] * hexc('d2662a')
    F = face_mask(P)
    c = shades(P, N, *pal(*BARK), seed=11, amount=0.30)
    c = mix(c, hexc(pal('38201a', '624426')), 0.38 * (1 - F) * step(0.10, 0.55, streaks(P, (0, 1, 0), 14)))
    c = mix(c, hexc(pal('22120f', '4a321c')), 0.80 * step(0.15, 0.95, g))
    # the face is smooth, warm and a little lighter
    u, v = face_uv(P)
    c = mix(c, hexc(pal('70463a', 'a07c4e')), 0.62 * np.exp(-((u / 0.27) ** 4 + ((v + 0.01) / 0.27) ** 4)))
    cheek = np.exp(-(((np.abs(u) - 0.232) / 0.056) ** 2 + ((v + 0.078) / 0.042) ** 2))
    c = mix(c, hexc(pal('984c44', 'c4705c')), 0.62 * cheek)
    for (a, y, r), (p, n) in zip(KNOT, KN_P):                                   # rings of the knots
        q = np.linalg.norm((P - np.asarray(p, F32)) / [1, 1.12, 1], axis=1) / r
        k = step(1.10, 0.85, q)
        ring = 0.5 + 0.5 * np.cos(2 * np.pi * (q * 2.2))
        c = mix(c, mix(np.broadcast_to(hexc(pal('3e241c', '664626')), P.shape), hexc(pal('744c3e', 'a8824e')), ring), 0.75 * k)
    q = np.linalg.norm((P - np.asarray(NOSE + NOSE_N * 0.016, F32)) / [0.058, 0.052, 0.050], axis=1)
    k = step(1.16, 0.98, q)
    r = np.hypot(P[:, 0] - NOSE[0], (P[:, 1] - NOSE[1]) * 1.1) / 0.058
    c = mix(c, hexc(pal('7e4c3c', 'b0865a')), 0.80 * k)
    return mix(c, hexc(pal('5e362a', '8a6440')), 0.55 * k * step(0.09, 0.04, np.abs(r - 0.50)))


GREEN = (('10241a', '224226', '40602c'), ('2c5a28', '487a34', '6f9a46'))


def scatter(n, seed, lift=0.0):
    """Places all over the crown for blossoms."""
    out, g = [], np.random.RandomState(seed)
    for i in range(n):
        el = np.degrees(np.arcsin(np.clip(-0.12 + 1.10 * (i + 0.5) / n, -1, 1)))
        out.append(on_crown(i * 137.508 + g.uniform(-14, 14), el + g.uniform(-4, 4), lift))
    return out


_painted = []


def painted():
    if not _painted:
        g = np.random.RandomState(5)
        for i, (p, n) in enumerate(scatter(84, 71)):
            _painted.append((p, frame(n, (0.3, 1, 0.2)), g.uniform(0.034, 0.052), i % 5 < 3, g.uniform(0, 6.28)))
    return _painted


def p_crown(P, N):
    if MODE[0] == 2:
        return black(P)
    d, one, two, who, along = crown_at(P)
    var = np.random.RandomState(77).uniform(-1, 1, 1000)[who]
    lay = np.array([0.10] * 6 + [-0.06] * 9 + [-0.26] * 10)[np.maximum(who, 0) % 25]      # the upper leaves of a cushion are lighter
    t = 0.22 + 0.26 * N[:, 1] + 0.42 * along + 0.13 * var + lay + 0.10 * tone(P, 7.0, 31) + 0.10 * step(2.1, 2.8, P[:, 1])
    dk, md, lt = pal(*GREEN)
    c = mix(np.broadcast_to(hexc(dk), P.shape), hexc(md), step(0.0, 0.50, t))
    c = mix(c, hexc(lt), step(0.45, 1.05, t))
    gap = np.where(who < 0, 0, step(0.022, 0.002, two - one))
    c = mix(c, hexc(pal('112414', '264e22')), 0.55 * gap)
    if MODE[0] == 1:
        for p, R, r, pink, w in painted():
            m = np.flatnonzero(((P - np.asarray(p, F32)) ** 2).sum(1) < (r * 1.3) ** 2)
            if not len(m):
                continue
            q = (P[m] - np.asarray(p, F32)) @ np.asarray(R, F32)
            a = np.arctan2(q[:, 1], q[:, 0]) + w
            s = np.hypot(q[:, 0], q[:, 1]) / (r * (0.70 + 0.30 * np.abs(np.cos(2.5 * a)) ** 0.7))
            e = mix(np.broadcast_to(hexc('b05078' if pink else 'b890a0'), q.shape), hexc('cc7e9c' if pink else 'd6cec6'), step(0.35, 0.75, s))
            e = mix(e, hexc('d9a02e'), step(0.34, 0.26, s))
            c[m] = mix(c[m], e, step(1.04, 0.94, s))
    return c


def p_clay(hot, cool, seed=21, amount=0.30):
    def f(P, N):
        return black(P) if MODE[0] == 2 else shades(P, N, *pal(hot, cool), seed=seed, amount=amount)
    return f


p_thorn = p_clay(('664238', '80584a', '987060'), ('866444', 'a07e56', 'ba9a70'), 61, 0.15)


def p_arm(spec, seed):
    b = p_bark((1, 0, 0), seed)

    def f(P, N):
        c = b(P, N)
        if MODE[0] == 2:
            return c
        return mix(c, p_thorn(P, N), step(0.45, 0.10, _arm(P, *spec, only=True)))
    return f


p_hand = p_bark((1, 0, 0), 47)
p_leg = p_bark((0, 1, 0), 51)


def p_foot(P, N):
    """Roots: lighter tips, a breath of moss on top."""
    c = p_bark((0, 1, 0), 53)(P, N)
    if MODE[0] == 2:
        return c
    a = np.hypot(P[:, 0] - J['foot_r'][0], P[:, 2])
    c = mix(c, hexc(pal('6e483c', '9e7a4e')), 0.55 * step(0.16, 0.25, a))
    m = step(0.05, 0.40, tone(P, 11.0, 91)) * step(0.45, 0.85, N[:, 1]) * step(0.23, 0.15, a)
    return mix(c, hexc(pal('3c5428', '7c9650')), 0.55 * m)


p_rod = p_clay(('40291e', '5c4030', '785844'), ('54402c', '705a3e', '8c7452'), 81, 0.26)
p_red = p_clay(('4c2020', '6a2e2a', '844238'), ('7c4a40', '985f54', 'b07a6c'), 82, 0.20)
p_vclay = p_clay(('2c4e22', '446e2c', '688c3c'), ('3c6a2c', '568638', '78a04c'), 83, 0.18)


def p_staff(P, N):
    if MODE[0] == 2:
        return black(P)
    c = mix(p_rod(P, N), hexc(pal('33211a', '5e4632')), 0.45 * step(0.10, 0.55, streaks(P, (0, 1, 0), 85)))
    return mix(c, p_red(P, N), step(0.030, -0.004, f_fork(P)))


def p_vine(P, N):
    if MODE[0] == 2:
        return np.broadcast_to(hexc('8fd04a') * 0.05, P.shape).copy()
    return p_vclay(P, N)


def p_leaf(hot, cool, vein):
    def f(P, N):
        if MODE[0] == 2:
            return black(P)
        dk, md, lt = pal(hot, cool)
        c = mix(np.broadcast_to(hexc(dk), P.shape), hexc(md), step(-0.6, 0.5, N[:, 1]))
        c = mix(c, hexc(lt), 0.8 * step(0.03, 0.13, P[:, 2]))
        return mix(c, hexc(pal(*vein)), 0.55 * step(0.007, 0.003, np.abs(P[:, 0])) * step(0.0, 0.5, N[:, 1]))
    return f


p_green = p_leaf(('26461e', '3c6428', '5c8236'), ('3a6428', '548236', '749c48'), ('648a3c', '8cac5c'))
p_autumn = p_leaf(('5c2018', '7c3020', '964428'), ('84442e', 'a05c40', 'b67654'), ('a85a34', 'c08a64'))


def p_acorn(P, N):
    if MODE[0] == 2:
        return black(P)
    c = mix(np.broadcast_to(hexc(pal('74502c', '907048')), P.shape), hexc(pal('9a7444', 'b4925e')), step(0.05, 0.10, P[:, 2]))
    cap = step(0.0535, 0.0500, P[:, 2])
    w = np.sin(np.arctan2(P[:, 1], P[:, 0]) * 9) * np.sin(P[:, 2] * 260)
    k = mix(np.broadcast_to(hexc(pal('42301f', '6c523a')), P.shape), hexc(pal('5e442e', '8a6c4e')), step(-0.4, 0.4, w))
    return mix(c, k, cap)


def p_flower(petal, deep):
    def f(P, N):
        if MODE[0] == 2:
            return black(P)
        r = np.hypot(P[:, 0], P[:, 1])
        c = mix(np.broadcast_to(hexc(deep), P.shape), hexc(petal), step(0.020, 0.046, r))
        return mix(c, hexc('d9a22e'), step(0.0225, 0.0190, r) * step(0.010, 0.016, P[:, 2]))
    return f


p_pink, p_white = p_flower('cc7e9c', 'b04c78'), p_flower('d6cec6', 'c08c9c')


def p_eyes(P, N):
    out = black(P)
    if MODE[0] == 2:
        return out
    for i, (p, R) in enumerate(EYE):
        m = (P[:, 0] > 0) == (i == 1)
        q = (P[m] - np.asarray(p, F32)) @ np.asarray(R, F32)
        s = -1 if i == 1 else 1
        c = np.broadcast_to(hexc('efe6da'), q.shape).copy()
        e = np.hypot(q[:, 0] / E_R[0], q[:, 1] / E_R[1])
        c = mix(c, hexc('cfae92'), 0.75 * step(0.80, 1.0, e))
        x, y = q[:, 0] - s * 0.010, q[:, 1] + 0.005                          # both look a little towards the middle
        r = np.hypot(x, y * 0.94)
        c = mix(c, hexc('3c5c20'), step(0.0880, 0.0835, r))
        c = mix(c, hexc('86a83a'), 0.70 * step(0.0835, 0.0780, r) * step(0.015, -0.065, y))
        c = mix(c, hexc('2a160e'), step(0.0720, 0.0665, r))
        c = mix(c, hexc('fffaf2'), step(0.0315, 0.0275, np.hypot(x + 0.029, y - 0.036)))
        c = mix(c, hexc('f4f0e0'), 0.8 * step(0.0140, 0.0105, np.hypot(x - 0.029, y + 0.031)))
        out[m] = c
    return out


def p_line(P, N):
    return black(P) if MODE[0] == 2 else np.broadcast_to(hexc(pal('2c120c', '54301a')), P.shape).copy()


p_moss = p_clay(('2e4a22', '46682c', '66843a'), ('3e682a', '5a8438', '7c9e4a'), 71, 0.30)


def p_brow(P, N):
    c = p_moss(P, N)
    return c if MODE[0] == 2 else mix(c, hexc(pal('7e9a48', '98b45c')), 0.5 * step(0.15, 0.5, C.noise(P, 60.0, 12)))


def p_mouth(outline, teeth, tongue=None):
    def f(P, N):
        if MODE[0] == 2:
            return black(P)
        u, v = face_uv(P)
        c = np.broadcast_to(hexc('54261e'), P.shape).copy()
        c = mix(c, hexc('3c1814'), step(M_V + 0.05, M_V - 0.01, v))
        if tongue:
            t = np.hypot((u - tongue[0]) / tongue[2], (v - tongue[1]) / tongue[3])
            c = mix(c, hexc('d8685c'), step(1.05, 0.92, t))
        for t in teeth:
            c = mix(c, hexc('e8dabc'), step(0.0145, 0.0105, poly(u, v, t)) * step(0.0065, 0.0020, outline(u, v)))
        return mix(c, hexc(pal('5c362b', '84623e')), step(-0.0062, -0.0022, outline(u, v)))             # a lip of bark, as on the round mouth
    return f


def p_round(P, N):
    if MODE[0] == 2:
        return black(P)
    lip = np.broadcast_to(hexc(pal('80503f', 'a07a50')), P.shape)
    u, v = face_uv(P)
    c = np.broadcast_to(hexc('3a1512'), P.shape)
    c = mix(c, hexc('a04c48'), step(1.05, 0.88, np.hypot(u / 0.034, (v - O_C[1] + 0.046) / 0.026)))          # the tip of the tongue
    return mix(lip, c, step(0.004, -0.003, o_dist(P)))
