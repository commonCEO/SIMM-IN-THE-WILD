"""Skeleton and motion of Lavatron. Poses are written by hand; arms and legs reach their goals with two-bone IK; every clip is sampled 30 times a second.

A pose is a dictionary. Angles in degrees: x+ leans to the front, y+ turns the front towards +x, z+ leans towards -x.
Arms: (wrist, direction of the blade, side the flat face looks to, space). Space 'b' = moves with the body (numbers as in the rest pose),
'w' = stands still in the world. Values are given for the right side (x > 0); the left side is the mirror picture.
"""
import numpy as np
from lava_shape import C, J

PARENT = dict(root=None, hips='root', body='hips', neck1='body', neck2='neck1', head='neck2')
for _s in ('_l', '_r'):
    PARENT.update({'upper_arm' + _s: 'body', 'fore_arm' + _s: 'upper_arm' + _s, 'blade' + _s: 'fore_arm' + _s})
for _s in ('_l', '_r'):
    PARENT.update({'low_arm' + _s: 'body', 'low_fore' + _s: 'low_arm' + _s, 'low_blade' + _s: 'low_fore' + _s})
for _s in ('_l', '_r'):
    PARENT.update({'thigh' + _s: 'hips', 'shin' + _s: 'thigh' + _s, 'foot' + _s: 'shin' + _s})
BONES = list(PARENT)
FLIP = np.array([-1.0, 1, 1])
REST = {b: (J[b] if b in J else J[b[:-2] + '_r'] * FLIP) for b in BONES}
E = C.rot
V = np.array
ARMS = {'UR': ('upper_arm_r', 'fore_arm_r', 'blade_r'), 'UL': ('upper_arm_l', 'fore_arm_l', 'blade_l'),
        'WR': ('low_arm_r', 'low_fore_r', 'low_blade_r'), 'WL': ('low_arm_l', 'low_fore_l', 'low_blade_l')}
LEGS = {'FR': ('thigh_r', 'shin_r', 'foot_r'), 'FL': ('thigh_l', 'shin_l', 'foot_l')}
FAR = []                                                                        # goals that an arm or leg could not reach


def unit(v):
    return v / max(np.linalg.norm(v), 1e-9)


def about(axis, deg):
    a, t = unit(V(axis, float)), np.radians(deg)
    K = V([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


def swing(a, b):
    """Shortest turn from direction a to direction b."""
    v, c = np.cross(a, b), float(a @ b)
    K = V([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / max(1 + c, 1e-6)


def core(p):
    Rh = E(*p['hipr'])
    ph = REST['hips'] + p['hip']
    Rb = Rh @ E(*p['bod'])
    pb = ph + Rh @ (REST['body'] - REST['hips'])
    return Rh, ph, Rb, pb


BASE = dict(hip=V([0, 0, 0.0]), hipr=V([0, 0, 0.0]), bod=V([0, 0, 0.0]), puff=V(1.0), n1=V([0, 0, 0.0]), n2=V([0, 0, 0.0]), hd=V([0, 0, 0.0]), hs=V([1.0, 1, 1]), spin=V(0.0),
            FR=V([0.0] * 6), FL=V([0.0] * 6), leg=V([0, 0, 0.0]), sh=V([0, 0, 0.0]), lift=V([0, 0, 0.0]))      # leg, sh, lift: the balls of the legs, of the upper arms and of the lower right arm glide over the body


def pose(base=None, **k):
    """A new pose from another one. U, W, F set both sides at once; UR, UL, WR, WL, FR, FL one side."""
    p = dict(base or BASE)
    for a, b in (('U', ('UL', 'UR')), ('W', ('WL', 'WR')), ('F', ('FL', 'FR'))):
        if a in k:
            v = k.pop(a)
            for q in b:
                k.setdefault(q, v)
    for n, v in k.items():
        if n not in ARMS:
            p[n] = V(v, float)
    Rh, ph, Rb, pb = core(p)
    s = float(p['puff'])
    for n in ARMS:
        if n in k:
            w, d, m, sp = k[n]
            f = FLIP if n[1] == 'L' else V([1.0, 1, 1])
            w, d, m = V(w, float) * f, unit(V(d, float)) * f, unit(V(m, float)) * f
            if sp == 'b':
                p[n] = (w, d, m, pb + Rb @ (s * (w - REST['body'])), Rb @ d, Rb @ m, 0.0)
            else:
                p[n] = (REST['body'] + Rb.T @ (w - pb) / s, Rb.T @ d, Rb.T @ m, w, d, m, 1.0)
    return p


def blend(a, b, w):
    o = {}
    for k in a:
        o[k] = tuple(x + (y - x) * w for x, y in zip(a[k], b[k])) if k in ARMS else a[k] + (b[k] - a[k]) * w
    return o


def ease(kind, x):
    x = min(max(x, 0.0), 1.0)
    if kind == 'io':
        return x * x * (3 - 2 * x)
    if kind == 'in':
        return x * x * x
    if kind == 'out':
        return 1 - (1 - x) ** 3
    if kind == 'bk':                                                            # goes a little too far and comes back
        return 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2
    return x


def seq(t, keys):
    """keys: (time, pose, how to get there)."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, a, _), (t1, b, how) in zip(keys, keys[1:]):
        if t <= t1:
            return blend(a, b, ease(how, (t - t0) / (t1 - t0)))
    return keys[-1][1]


def add(p, **k):
    """Small extra motion on top of a pose. Arms get an offset of the wrist only."""
    p = dict(p)
    for n, v in k.items():
        for q in {'U': ('UL', 'UR'), 'W': ('WL', 'WR')}.get(n, (n,)):
            if q in ARMS:
                d = V(v, float) * (FLIP if q[1] == 'L' else 1)
                a = p[q]
                p[q] = (a[0] + d, a[1], a[2], a[3] + d * (1 - a[6]), a[4], a[5], a[6])
            elif q in ('puff',):
                p[q] = p[q] * v
            else:
                p[q] = p[q] + V(v, float)
    return p


def ik(a, g, la, lb, pole, name=''):
    d = g - a
    L = np.linalg.norm(d)
    m = (la + lb) * 0.9995
    if L > m:
        FAR.append((name, L - m))
        L = m
    L = max(L, abs(la - lb) + 0.02)
    u = unit(d)
    q = unit(pole - (pole @ u) * u)
    c = (la * la + L * L - lb * lb) / (2 * la * L)
    k = a + la * (c * u + np.sqrt(max(1 - c * c, 0)) * q)
    return k, a + u * L


def solve(p):
    """World rotation of every bone (before the turn of a whole spin) and the place of the hips."""
    Rh, ph, Rb, pb = core(p)
    s = float(p['puff'])
    R = dict(root=np.eye(3), hips=Rh, body=Rb)
    X = dict(root=np.zeros(3), hips=ph, body=pb)
    R['neck1'] = Rb @ E(*p['n1'])
    X['neck1'] = pb + Rb @ (s * (REST['neck1'] - REST['body']))
    R['neck2'] = R['neck1'] @ E(*p['n2'])
    X['neck2'] = X['neck1'] + R['neck1'] @ (REST['neck2'] - REST['neck1'])
    R['head'] = R['neck2'] @ E(*p['hd'])
    X['head'] = X['neck2'] + R['neck2'] @ (REST['head'] - REST['neck2'])
    for n, (a, b, c) in ARMS.items():
        sd = -1.0 if n[1] == 'L' else 1.0
        w = p[n]
        ws = w[6]
        goal = (pb + Rb @ (s * (w[0] - REST['body']))) * (1 - ws) + w[3] * ws
        d = unit((Rb @ w[1]) * (1 - ws) + w[4] * ws)
        m = (Rb @ w[2]) * (1 - ws) + w[5] * ws
        m = unit(m - (m @ d) * d)
        X[a] = pb + Rb @ (s * (REST[a] + (p['sh'] * V([sd, 1, 1]) if n[0] == 'U' else p['lift'] if n == 'WR' else 0) - REST['body']))
        la, lb = abs(REST[b][0] - REST[a][0]), abs(REST[c][0] - REST[b][0])
        X[b], X[c] = ik(X[a], goal, la, lb, Rb @ V([sd * 0.8, 0.25 if n[0] == 'U' else -0.2, -0.75]), n)
        e = V([sd, 0, 0.0])
        for x, u in ((a, unit(X[b] - X[a])), (b, unit(X[c] - X[b]))):
            R[x] = swing(Rb @ e, u) @ Rb
        ax = d * sd
        R[c] = np.stack([ax, np.cross(m, ax), m], 1)
    for n, (a, b, c) in LEGS.items():
        sd = -1.0 if n[1] == 'L' else 1.0
        o = p[n]
        X[a] = ph + Rh @ (REST[a] + p['leg'] * V([sd, 1, 1]) - REST['hips'])
        la, lb = np.linalg.norm(REST[b] - REST[a]), np.linalg.norm(REST[c] - REST[b])
        X[b], X[c] = ik(X[a], REST[c] + o[:3] * V([sd, 1, 1]), la, lb, V([sd * 0.35, 0.10, 1.0]), n)
        R[a] = swing(Rh @ unit(REST[b] - REST[a]), unit(X[b] - X[a])) @ Rh
        R[b] = swing(Rh @ unit(REST[c] - REST[b]), unit(X[c] - X[b])) @ Rh
        R[c] = E(o[3], o[4] * sd, o[5] * sd)
    return R, X


def quat(M):
    m = M
    k = V([1 + m[0, 0] + m[1, 1] + m[2, 2], 1 + m[0, 0] - m[1, 1] - m[2, 2], 1 - m[0, 0] + m[1, 1] - m[2, 2], 1 - m[0, 0] - m[1, 1] + m[2, 2]])
    i = int(np.argmax(k))
    s = 2 * np.sqrt(max(k[i], 1e-12))
    w = [V([s / 4, (m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s]),
         V([(m[2, 1] - m[1, 2]) / s, s / 4, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s]),
         V([(m[0, 2] - m[2, 0]) / s, (m[0, 1] + m[1, 0]) / s, s / 4, (m[1, 2] + m[2, 1]) / s]),
         V([(m[1, 0] - m[0, 1]) / s, (m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, s / 4])][i]
    return unit(w[[1, 2, 3, 0]])


CHILD = ['neck1', 'upper_arm_l', 'upper_arm_r', 'low_arm_l', 'low_arm_r']


def sample(secs, fn, loop):
    n = int(round(secs * 30))
    t = np.linspace(0, secs, n + 1)
    rot, pos = np.zeros((n + 1, len(BONES), 4)), {b: np.zeros((n + 1, 3)) for b in ('hips', 'thigh_l', 'thigh_r', 'upper_arm_l', 'upper_arm_r', 'low_arm_r')}
    scl = {b: np.ones((n + 1, 3)) for b in ['body', 'head'] + CHILD}
    for i in range(n + 1):
        p = fn(0.0 if loop and i == n else t[i])
        R, X = solve(p)
        Y = E(0, float(p['spin']), 0)
        for k, b in enumerate(BONES):
            M = R[b] if PARENT[b] is None else R[PARENT[b]].T @ R[b]
            if b == 'hips':
                M = Y @ M
            q = quat(M)
            rot[i, k] = -q if i and q @ rot[i - 1, k] < 0 else q
        pos['hips'][i] = Y @ X['hips']
        for b, sd in (('thigh_l', -1), ('thigh_r', 1)):                          # sitting down, the legs slide forward under the belly
            pos[b][i] = REST[b] - REST['hips'] + p['leg'] * V([sd, 1, 1]) + V([0, 0.0002 * np.sin(np.pi * i / n) ** 2, 0])
        for b, sd in (('upper_arm_l', -1), ('upper_arm_r', 1)):
            pos[b][i] = REST[b] - REST['body'] + p['sh'] * V([sd, 1, 1]) + V([0, 0.0002 * np.sin(np.pi * i / n) ** 2, 0])
        pos['low_arm_r'][i] = REST['low_arm_r'] - REST['body'] + p['lift'] + V([0, 0.0002 * np.sin(np.pi * i / n) ** 2, 0])
        s = float(p['puff']) * (1 + 0.0004 * np.sin(np.pi * i / n) ** 2)          # never quite still, so that no importer drops the track
        scl['body'][i] = s
        for b in CHILD:
            scl[b][i] = 1 / s
        scl['head'][i] = p['hs'] * (1 + 0.0004 * np.sin(np.pi * i / n) ** 2)
    return t, rot, pos, scl


# ------------------------------------------------ poses
TAU = 2 * np.pi
sin, cos = np.sin, np.cos
FLAT = (0.10, 0.62, 0.78)                                                       # the flat side towards the camera of the game

IDLE = pose(hip=(0, -0.035, 0), bod=(-2, 0, 0), n1=(9, 0, 0), n2=(-3, 0, 0), hd=(-15, 0, 0), F=(0.02, 0, 0.02, 0, 8, 0),
            U=((1.03, 0.97, 0.18), (0.56, -0.76, 0.32), FLAT, 'b'), W=((0.87, 0.61, 0.37), (0.42, -0.22, 0.88), (0.1, 0.95, 0.3), 'b'))


def idle(t):
    a = TAU * t / 2.4
    p = add(IDLE, hip=(0.030 * sin(a), 0.010 * cos(2 * a) - 0.010, 0), hipr=(0, 0, -2.2 * sin(a)), bod=(0.8 * sin(2 * a - 0.4) + 0.8 * sin(0.4), 3.0 * sin(a), 1.2 * sin(a)),
            n1=(0, 0, 2.5 * sin(a - 0.5) + 2.5 * sin(0.5)), hd=(1.5 * sin(2 * a - 0.9) + 1.5 * sin(0.9), -2.0 * sin(a), 4.0 * sin(a - 0.9) + 4.0 * sin(0.9)), puff=1 + 0.010 * (1 - cos(2 * a)))
    for k, s, f in (('UR', 1, 0.9), ('UL', -1, 0.9), ('WR', 1, 1.5), ('WL', -1, 1.5)):
        p = add(p, **{k: (0.012 * s * sin(a), 0.022 * (sin(2 * a - f) + sin(f)), 0.0)})
    return p


REST0 = idle(0)


def walk(t):
    a = TAU * t
    q = {}
    for k, off in (('FR', 0.0), ('FL', 0.5)):
        x = (t + off) % 1.0
        if x < 0.5:
            z, y, r = 0.225 - 0.9 * x, 0.0, 14 * ease('io', (x - 0.32) / 0.18)
            y = 0.03 * ease('io', (x - 0.32) / 0.18)
        else:
            e = (x - 0.5) / 0.5
            z, y, r = -0.225 + 0.45 * ease('io', e), 0.03 * (1 - e) ** 2 + 0.22 * sin(np.pi * min(e * 1.04, 1)) ** 0.9, 14 * (1 - e) ** 2 - 24 * sin(np.pi * e)
        q[k] = V([0.0, y, z, r, 6, 0.0])
    thump = max(0.0, cos(2 * a - 0.55)) ** 3                                        # both steps land hard
    p = pose(IDLE, hip=(0.075 * sin(a - 0.1), -0.075 - 0.035 * thump + 0.030 * sin(2 * a - 1.9), 0.0), hipr=(4, -8 * cos(a), -9 * sin(a - 0.1)), bod=(2 + 3 * thump, 14 * cos(a), 3 * sin(a)),
             n1=(6, 0, 3 * sin(a - 0.5)), hd=(-17 + 4 * cos(2 * a - 1.3), -6 * cos(a), 6 * sin(a - 0.7)), FR=q['FR'], FL=q['FL'], puff=1 + 0.015 * cos(2 * a - 0.4))
    for k, s in (('UR', 1), ('UL', -1)):
        p = add(p, **{k: (0.0, 0.03 * cos(2 * a - 1.5) + 0.02, -0.13 * s * cos(a - 0.2))})
    for k, s in (('WR', 1), ('WL', -1)):
        p = add(p, **{k: (-0.01, 0.025 * cos(2 * a - 1.9), 0.05 * s * cos(a - 0.4))})
    return p


# ------------------------------------------------ slam
S_DIP = pose(REST0, hip=(0, -0.12, 0.02), hipr=(8, 0, 0), bod=(8, 0, 0), n1=(8, 0, 0), hd=(-26, 0, 0), U=((0.98, 0.86, 0.32), (0.40, -0.70, 0.60), FLAT, 'b'))
S_UP = pose(REST0, hip=(0, 0.0, -0.03), hipr=(-6, 0, 0), bod=(-9, 0, 0), n1=(4, 0, 0), n2=(2, 0, 0), hd=(-8, 0, 0), U=((0.83, 1.77, 0.05), (0.30, 0.95, 0.10), (0.0, 0.0, 1.0), 'b'),
            W=((0.86, 0.66, 0.36), (0.62, -0.58, 0.52), (0.0, 0.75, 0.66), 'b'), F=(0.06, 0, 0.02, 0, 14, 0))
S_DOWN = pose(REST0, hip=(0, -0.265, 0.10), hipr=(30, 0, 0), bod=(25, 0, 0), sh=(0.03, -0.10, 0.17), n1=(-14, 0, 0), n2=(-16, 0, 0), hd=(-35, 0, 0), U=((0.56, 0.080, 0.94), (0.10, -0.008, 1.0), (0, 1, 0.008), 'w'),
              W=((0.88, 0.80, 0.02), (0.75, 0.10, -0.60), (0, 1, 0), 'b'), F=(0.08, 0, 0.0, 0, 16, 0))


def shake(p, t, t0, k=1.0):
    """Trembling that grows from t0 on."""
    w = k * ease('io', (t - t0) / 0.25)
    a = TAU * 9 * t
    return add(p, hip=(0.006 * w * sin(a), 0.004 * w * sin(1.31 * a), 0), hd=(0, 0, 2.0 * w * sin(a + 1)), UR=(0.016 * w * sin(a), 0.012 * w * cos(a), 0), UL=(0.016 * w * cos(a + 1), 0.012 * w * sin(a + 1), 0),
               WR=(0.008 * w * cos(a), 0.008 * w * sin(a), 0), WL=(0.008 * w * sin(a), 0.008 * w * cos(a), 0))


def slam_warn(t):
    return shake(seq(t, [(0, REST0, ''), (0.22, S_DIP, 'io'), (0.68, S_UP, 'bk'), (1.6, S_UP, 'lin')]), t, 0.7)


S_END = slam_warn(1.6)


def slam_hit(t):
    p = seq(t, [(0, S_END, ''), (0.12, S_DOWN, 'in'), (0.34, S_DOWN, 'lin'), (0.7, REST0, 'io')])
    b = max(0.0, 1 - abs(t - 0.19) / 0.07)
    return add(p, hip=(0, 0.030 * b, 0), hd=(8 * b, 0, 0), puff=1 + 0.03 * max(0.0, 1 - abs(t - 0.13) / 0.06))


# ------------------------------------------------ spin
P_LOW = pose(REST0, hip=(0, -0.19, 0), hipr=(2, -5, 0), bod=(5, -15, 0), n1=(4, 6, 0), n2=(0, 6, 0), hd=(-16, 8, 0), U=((1.165, 1.31, 0.03), (1.0, 0.12, 0.0), (0, 0.80, 0.60), 'b'),
             W=((1.055, 0.75, 0.16), (1.0, -0.12, 0.05), (0, 0.80, 0.60), 'b'), F=(0.09, 0, 0.0, 0, 18, 0))
P_BACK = pose(P_LOW, hip=(0, -0.21, 0), hipr=(2, -8, 0), bod=(5, -24, 0), n1=(4, 10, 0), n2=(0, 11, 0), hd=(-16, 12, 0), U=((1.165, 1.31, 0.03), (1.0, 0.12, 0.0), (0, 0.80, 0.60), 'b'),
              W=((1.055, 0.75, 0.16), (1.0, -0.12, 0.05), (0, 0.80, 0.60), 'b'))
P_GO = pose(P_LOW, hip=(0, -0.10, 0), hipr=(0, 0, 0), bod=(3, 6, 0), n1=(4, 4, 0), n2=(0, 4, 0), hd=(-15, 6, 0), U=((1.155, 1.27, -0.06), (0.98, 0.05, -0.20), (0, 0.85, 0.50), 'b'),
            W=((1.05, 0.80, 0.08), (0.98, 0.0, -0.20), (0, 0.85, 0.50), 'b'), F=(0.0, 0.0, 0.0, 0, 8, 0))


def spin_warn(t):
    return shake(seq(t, [(0, REST0, ''), (0.55, P_LOW, 'bk'), (1.35, P_BACK, 'io'), (1.8, P_BACK, 'lin')]), t, 1.0, 0.8)


P_END = spin_warn(1.8)


def spin_hit(t):
    p = seq(t, [(0, P_END, ''), (0.16, P_GO, 'io'), (0.56, P_GO, 'lin'), (0.9, REST0, 'io')])
    x = min(max(t / 0.68, 0), 1)
    return add(p, spin=360 * (0.35 * ease('io', x) + 0.65 * ease('out', x) if x < 1 else 1.0), hip=(0, 0.05 * sin(np.pi * min(t / 0.6, 1)), 0))


# ------------------------------------------------ line
L_UP = pose(REST0, hip=(-0.19, -0.02, -0.06), hipr=(-9, 0, 12), bod=(-8, 0, 12), n1=(8, 0, -10), n2=(2, 0, -8), hd=(-8, 0, -8), FR=(0.22, 0.42, 0.24, -30, 20, 0), FL=(0.0, 0, 0.02, 0, 10, 0),
            lift=(0.04, 0.20, 0.02), WR=((0.99, 1.30, 0.22), (0.56, 0.82, 0.08), (0, 0.15, 1.0), 'b'), WL=((0.78, 0.60, 0.40), (-0.2, -0.45, 0.85), (0.2, 0.85, 0.45), 'b'),
            UR=((0.74, 1.00, -0.48), (-0.10, -0.55, -0.80), (1.0, 0.1, 0.0), 'b'), UL=((1.05, 1.02, 0.02), (0.90, -0.42, 0.05), (0.1, 0.4, 0.9), 'b'))
L_DOWN = pose(REST0, lift=(0.02, 0.06, 0.05), hip=(0.02, -0.14, 0.15), hipr=(12, -14, -2), bod=(9, -16, -2), n1=(4, 8, 0), n2=(0, 8, 0), hd=(-32, 12, 0), FR=(0.02, 0, 0.24, 0, 4, 0), FL=(0.02, 0.02, -0.14, 10, 12, 0),
              WR=((0.34, 0.60, 1.10), (-0.10, 0.02, 1.0), (0.1, 1.0, 0.0), 'w'), WL=((0.92, 0.72, 0.02), (0.75, -0.15, -0.60), (0, 1, 0.2), 'b'),
              UR=((1.06, 1.05, -0.22), (0.62, -0.45, -0.60), (0.2, 0.9, 0.3), 'b'), UL=((1.06, 1.05, -0.22), (0.62, -0.45, -0.60), (0.2, 0.9, 0.3), 'b'))


def line_warn(t):
    return shake(seq(t, [(0, REST0, ''), (0.62, L_UP, 'bk'), (1.5, L_UP, 'lin')]), t, 0.8, 0.8)


L_END = line_warn(1.5)


def line_hit(t):
    p = seq(t, [(0, L_END, ''), (0.12, L_DOWN, 'in'), (0.38, L_DOWN, 'lin'), (0.7, REST0, 'io')])
    b = max(0.0, 1 - abs(t - 0.18) / 0.07)
    return add(p, hip=(0, 0.022 * b, 0), hd=(6 * b, 0, 0))


# ------------------------------------------------ drops
def d_full(k):
    return pose(REST0, hip=(0, -0.02, 0.02), hipr=(-4 * k, 0, 0), bod=(-7 * k, 0, 0), puff=1 + 0.23 * k, n1=(-12 * k, 0, 0), n2=(-16 * k, 0, 0), hd=(-14 - 8 * k, 0, 0), hs=(1 + 0.13 * k, 1, 1 + 0.10 * k),
                U=((1.03 - 0.03 * k, 0.97 - 0.06 * k, 0.18 - 0.36 * k), (0.56 - 0.20 * k, -0.80, 0.32 - 0.60 * k), (0.1 + 0.2 * k, 0.50, 0.80), 'b'), W=((0.86 - 0.04 * k, 0.61 + 0.09 * k, 0.37 + 0.07 * k), (0.42 - 0.85 * k, -0.22 + 0.20 * k, 0.88), (0.3, 0.9, 0.2), 'b'), F=(0.07, 0, 0.0, 0, 16, 0))


D1, D2, D3, D4 = d_full(0.35), d_full(0.25), d_full(0.70), d_full(1.0)
D5 = d_full(0.60)
D_SPIT = pose(D4, hip=(0, -0.10, 0.03), puff=0.965, n1=(-8, 0, 0), n2=(-14, 0, 0), hd=(-34, 0, 0), hs=(0.93, 1.13, 0.95), W=((0.80, 0.66, 0.44), (-0.12, 0.10, 1.0), (0.35, 0.93, 0.0), 'b'))
D_SPIT2 = pose(D_SPIT, hip=(0, -0.02, 0.02), puff=1.01, hs=(1, 1, 1), hd=(-24, 0, 0), W=((0.86, 0.64, 0.38), (0.10, -0.05, 1.0), (0.35, 0.93, 0.0), 'b'))


def drops_warn(t):
    p = seq(t, [(0, REST0, ''), (0.40, D1, 'io'), (0.55, D2, 'io'), (0.95, D3, 'io'), (1.10, D5, 'io'), (1.50, D4, 'bk'), (2.0, D4, 'lin')])
    return shake(p, t, 1.4, 0.7)


D_END = drops_warn(2.0)


def drops_hit(t):
    return seq(t, [(0, D_END, ''), (0.12, D_SPIT, 'out'), (0.26, D_SPIT2, 'io'), (0.38, D_SPIT, 'io'), (0.52, D_SPIT2, 'io'), (0.8, REST0, 'io')])


# ------------------------------------------------ hurt, tired
H_BACK = pose(REST0, hip=(0, -0.05, -0.06), hipr=(-6, 0, 0), bod=(-7, 0, 0), n1=(10, 0, 0), n2=(6, 0, 0), hd=(-22, 0, 6), U=((1.08, 1.10, 0.10), (0.75, -0.55, 0.36), FLAT, 'b'),
              W=((0.92, 0.72, 0.32), (0.62, 0.05, 0.78), (0, 1, 0.2), 'b'))


def hurt(t):
    return seq(t, [(0, REST0, ''), (0.10, H_BACK, 'out'), (0.35, REST0, 'io')])


def tired(t):
    a = TAU * t / 2.4
    b = 0.5 - 0.5 * cos(a)                                                      # one deep breath: in, out
    c = 0.5 - 0.5 * cos(a - 0.6)
    return pose(BASE, hip=(0, -0.19 + 0.045 * b, 0.02), hipr=(21 - 2 * b, 0, 0), bod=(24 - 6 * b, 0, 1.5 * sin(a)), puff=1.0 + 0.045 * b, n1=(40 - 5 * c, 0, 0), n2=(28 - 3 * c, 0, 0),
                hd=(-112 + 12 * c, 0, 5 * sin(a) + 3), F=(0.08, 0, 0.0, 0, 16, 0), U=((0.80, 0.585, 0.76), (0.10, -0.95, 0.30), (0.10, 0.35, 0.93), 'w'),
                W=((0.84, 0.36 + 0.03 * c, 0.42), (0.80, -0.38 + 0.05 * c, 0.25), (0.1, 0.8, 0.55), 'w'))


# ------------------------------------------------ sitting: sleep, sit, give, and the ways there
DOWN = -0.388
SITF = (0.09, 0.075, 0.62, -56, 14, 0)
LEG = (0.05, -0.03, 0.24)
SIT_U = ((0.88, 0.315, 0.16), (0.70, -0.27, 0.60), (0.25, 0.90, 0.35), 'w')


def sleep(t):
    a = TAU * t / 3.0
    b, c = 0.5 - 0.5 * cos(a), 0.5 - 0.5 * cos(a - 0.5)
    return pose(BASE, hip=(0, DOWN, 0), hipr=(-4, 0, 0), bod=(8 - 3 * b, 0, 2), puff=1.0 + 0.040 * b, n1=(62 - 3 * c, 0, 0), n2=(46 - 2 * c, 0, 0), hd=(-104 + 4 * c, 0, 13), F=SITF, leg=LEG,
                U=SIT_U, W=((0.74, 0.62, 0.46), (-0.30, -0.10, 0.92), (0.25, 0.95, 0.2), 'b'))


def sit(t):
    a = TAU * t / 3.0
    p = pose(BASE, hip=(0.0, DOWN, 0), hipr=(-4, 0, -1.5 * sin(a)), bod=(2, 0, -2.5 * sin(a)), puff=1.0 + 0.012 * (1 - cos(2 * a)), n1=(6, 0, 7 * sin(a)), n2=(0, 0, 6 * sin(a)), hd=(-15 + 2.5 * cos(2 * a), 5 * sin(a), 9 * sin(a - 0.4)),
             FR=V(SITF) + V([0, 0, 0, 5 * sin(2 * a), 0, 0]), FL=V(SITF) + V([0, 0, 0, -5 * sin(2 * a), 0, 0]), U=SIT_U, leg=LEG,
             W=((0.76, 0.66, 0.42), (-0.05, -0.12, 1.0), (0.2, 0.97, 0.1), 'b'))
    return p


SIT0, SLEEP0, TIRED0 = sit(0), sleep(0), tired(0)
W_LOOK = pose(SLEEP0, bod=(0, 0, 0), n1=(8, 0, 0), n2=(4, 0, 0), hd=(-22, 0, -4), puff=1.0)
STRETCH = dict(U=((1.11, 1.42, 0.0), (0.88, 0.46, -0.05), (0, 0.45, 0.9), 'b'), W=((1.03, 0.92, 0.18), (0.95, 0.28, 0.10), (0, 0.6, 0.8), 'b'))
W_PUSH = pose(REST0, hip=(0, -0.20, 0.10), hipr=(22, 0, 0), bod=(12, 0, 0), n1=(0, 0, 0), n2=(0, 0, 0), hd=(-38, 0, 0), F=(0.07, 0, 0.12, 0, 14, 0), U=((0.95, 0.60, 0.55), (0.55, -0.80, 0.25), FLAT, 'w'),
              W=((0.70, 0.36, 0.66), (0.45, -0.32, 0.85), (0, 1, 0.3), 'w'))
W_WIDE = pose(REST0, hip=(0, -0.01, -0.02), hipr=(-6, 0, 0), bod=(-8, 0, 0), n1=(-4, 0, 0), n2=(-6, 0, 0), hd=(-14, 0, 0), F=(0.05, 0, 0.04, 0, 12, 0), **STRETCH)


def wake(t):
    return seq(t, [(0, SLEEP0, ''), (0.40, W_LOOK, 'bk'), (0.60, W_LOOK, 'lin'), (0.95, W_PUSH, 'io'), (1.35, W_WIDE, 'bk'), (1.60, W_WIDE, 'lin'), (2.0, REST0, 'io')])


C_STAND = pose(REST0, hip=(0, -0.05, 0), F=(0.08, 0, 0.0, 0, 16, 0), n1=(10, 0, 0), hd=(-12, 0, 0))
C_YAWN = pose(REST0, hip=(0, 0.0, -0.03), hipr=(-5, 0, 0), bod=(-8, 0, 0), puff=1.06, n1=(-8, 0, 0), n2=(-10, 0, 0), hd=(-18, 0, 6), hs=(0.98, 1.10, 1.0), F=(0.08, 0, 0.0, 0, 16, 0), **STRETCH)
C_AFTER = pose(C_STAND, hip=(0, -0.08, 0), n1=(14, 0, 0), n2=(6, 0, 0), hd=(-18, 0, 0))
C_DROP = pose(SIT0, hip=(0, DOWN - 0.012, 0), bod=(8, 0, 0), puff=1.03, n1=(16, 0, 0), n2=(8, 0, 0), hd=(-22, 0, 0), U=SIT_U, W=((0.90, 0.78, 0.36), (0.5, 0.2, 0.85), (0, 1, 0), 'b'))
C_BUMP = pose(SIT0, hip=(0, DOWN + 0.045, 0), bod=(-2, 0, 0), n1=(2, 0, 0), hd=(-14, 0, 0), U=SIT_U)
C_LEAN = pose(REST0, hip=(0, -0.16, -0.05), hipr=(10, 0, 0), bod=(6, 0, 0), n1=(6, 0, 0), hd=(-24, 0, 0), F=(0.07, 0, 0.12, 0, 16, 0), U=((1.08, 0.95, 0.12), (0.72, -0.62, 0.30), FLAT, 'b'))


def cool(t):
    p = seq(t, [(0, TIRED0, ''), (0.60, C_STAND, 'io'), (0.75, C_STAND, 'lin'), (1.20, C_YAWN, 'io'), (1.75, C_YAWN, 'lin'), (2.10, C_AFTER, 'io'), (2.42, C_LEAN, 'io'), (2.68, C_DROP, 'in'), (2.84, C_BUMP, 'io'), (3.02, C_DROP, 'io'), (3.5, SIT0, 'io')])
    return add(p, hd=(0, 0, 2.5 * sin(TAU * 2 * t) * ease('io', (t - 1.2) / 0.2) * (1 - ease('io', (t - 1.6) / 0.2))))


G_IN = pose(SIT0, bod=(-4, 0, 0), n1=(8, 0, 0), hd=(-12, 0, 0), W=((0.70, 0.50, 0.46), (-0.62, 0.05, 0.80), (0.1, 1, 0.1), 'w'))
G_OUT = pose(SIT0, hipr=(4, 0, 0), bod=(16, 0, 0), n1=(4, 0, 0), n2=(0, 0, 0), hd=(-34, 0, 0), W=((0.42, 0.50, 0.66), (-0.30, -0.04, 1.0), (0.2, 1, 0.2), 'w'))


def give(t):
    return seq(t, [(0, SIT0, ''), (0.35, G_IN, 'io'), (0.80, G_OUT, 'bk'), (1.10, G_OUT, 'lin'), (1.6, SIT0, 'io')])


CLIPS = dict(sleep=(3.0, sleep, True), wake=(2.0, wake, False), idle=(2.4, idle, True), walk=(1.0, walk, True), slam_warn=(1.6, slam_warn, False), slam_hit=(0.7, slam_hit, False),
             spin_warn=(1.8, spin_warn, False), spin_hit=(0.9, spin_hit, False), line_warn=(1.5, line_warn, False), line_hit=(0.7, line_hit, False), drops_warn=(2.0, drops_warn, False), drops_hit=(0.8, drops_hit, False),
             hurt=(0.35, hurt, False), tired=(2.4, tired, True), cool=(3.5, cool, False), sit=(3.0, sit, True), give=(1.6, give, False))

if __name__ == '__main__':                                                      # goals out of reach, per clip
    for name, (secs, fn, loop) in CLIPS.items():
        FAR.clear()
        sample(secs, fn, loop)
        far = {}
        for k, d in FAR:
            far[k] = max(far.get(k, 0), d)
        print(f'{name:11s}', {k: round(float(v), 3) for k, v in far.items()})
        x = {}
        for b in ('head', 'blade_r', 'low_blade_r'):
            x[b] = np.round(solve(fn(secs * 0.6))[1][b], 2).tolist()
        print('            at 60%', x)
