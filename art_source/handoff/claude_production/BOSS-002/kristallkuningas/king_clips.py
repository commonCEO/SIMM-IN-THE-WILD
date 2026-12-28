"""Skeleton and motion of Kristallkuningas. Poses are written by hand; arms and legs reach their goals with two-bone IK; every clip is sampled 30 times a second.

A pose is a dictionary. Angles in degrees: x+ leans to the front, y+ turns the front towards +x, z+ leans towards -x.
Hands R (right, x > 0, holds the staff) and L: (middle of the fist, up direction of the fist, where the elbow side should look away from, space).
For R the up direction is the direction of the staff, from the hand to the crystal. Space 'b' = moves with the body (numbers as in the
rest pose), 'w' = stands still in the world. L is written as if it were the right hand (mirror picture).
The staff is a child of hand_r. A pose can let it go (let_go): then it stays where it was in the world.
Spring: st = how many times its own length, bw = which way (world direction) and how many degrees it bends.
"""
import numpy as np
from king_shape import C, J, PALM, UP, COIL, BUTT

PARENT = dict(root=None, hips='root', body='hips', neck1='body', neck2='neck1', head='neck2')
for _s in ('_l', '_r'):
    PARENT.update({'upper_arm' + _s: 'body', 'fore_arm' + _s: 'upper_arm' + _s, 'hand' + _s: 'fore_arm' + _s})
PARENT.update(staff='hand_r', spring1='staff', spring2='spring1', spring3='spring2', crystal='spring3')
for _s in ('_l', '_r'):
    PARENT.update({'thigh' + _s: 'hips', 'shin' + _s: 'thigh' + _s, 'foot' + _s: 'shin' + _s})
BONES = list(PARENT)
FLIP = np.array([-1.0, 1, 1])
REST = {b: (J[b] if b in J else J[b[:-2] + '_r'] * FLIP) for b in BONES}
E = C.rot
V = np.array
ARMS = {'R': ('upper_arm_r', 'fore_arm_r', 'hand_r'), 'L': ('upper_arm_l', 'fore_arm_l', 'hand_l')}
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


def square(M):
    """The nearest clean rotation (columns)."""
    x = unit(M[:, 0])
    y = unit(M[:, 1] - (M[:, 1] @ x) * x)
    return np.stack([x, y, np.cross(x, y)], 1)


def core(p):
    Rh = E(*p['hipr'])
    ph = REST['hips'] + p['hip']
    Rb = Rh @ E(*p['bod'])
    pb = ph + Rh @ (REST['body'] - REST['hips'])
    return Rh, ph, Rb, pb


Z3 = V([0, 0, 0.0])
BASE = dict(hip=Z3, hipr=Z3, bod=Z3, puff=V(1.0), n1=Z3, n2=Z3, hd=Z3, hs=V([1.0, 1, 1]), FR=V([0.0] * 6), FL=V([0.0] * 6), leg=Z3, shr=Z3, shl=Z3, kn=V([0.35, 0.10, 1.0]),
            er=V([0.75, -0.35, -0.60]), el=V([0.75, -0.35, -0.60]), slide=V(0.0), st=V(1.0), bw=Z3, fp=Z3, fr=np.eye(3).ravel(), fw=V(0.0))
# leg, shr, shl: the balls of the legs and shoulders glide over the body; kn, er, el: where knees and elbows point; slide: the staff moves through the hand; fp, fr, fw: a free staff


def pose(base=None, **k):
    """A new pose from another one. F sets both feet."""
    p = dict(base or BASE)
    if 'F' in k:
        v = k.pop('F')
        k.setdefault('FR', v), k.setdefault('FL', v)
    for n, v in k.items():
        if n not in ARMS:
            p[n] = V(v, float)
    Rh, ph, Rb, pb = core(p)
    s = float(p['puff'])
    for n in ARMS:
        if n in k:
            w, d, m, sp = k[n]
            f = FLIP if n == 'L' else V([1.0, 1, 1])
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
    if kind == 'in2':
        return x * x
    if kind == 'out':
        return 1 - (1 - x) ** 3
    if kind == 'bk':                                                            # goes a little too far and comes back
        return 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2
    return x


def seq(t, keys):
    """keys: (time, pose, how to get there). Two poses at the same time = a change that nobody sees (the staff is let go)."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, a, _), (t1, b, how) in zip(keys, keys[1:]):
        if t <= t1 and t1 > t0:
            return blend(a, b, ease(how, (t - t0) / (t1 - t0)))
    return keys[-1][1]


def add(p, **k):
    """Small extra motion on top of a pose. Hands get an offset only."""
    p = dict(p)
    for n, v in k.items():
        if n in ARMS:
            d = V(v, float) * (FLIP if n == 'L' else 1)
            a = p[n]
            p[n] = (a[0] + d, a[1], a[2], a[3] + d, a[4], a[5], a[6])
        elif n in ('puff', 'st'):
            p[n] = p[n] * v
        else:
            p[n] = p[n] + V(v, float)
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


SHARE = V([0.12, 0.42, 0.74, 1.0])                                              # how much of the bend has happened at spring1, 2, 3 and at the crystal


def solve(p):
    """World rotation and place of every bone."""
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
        sd = -1.0 if n == 'L' else 1.0
        w = p[n]
        ws = w[6]
        goal = (pb + Rb @ (s * (w[0] - REST['body']))) * (1 - ws) + w[3] * ws
        u = unit((Rb @ w[1]) * (1 - ws) + w[4] * ws)
        m = unit((Rb @ w[2]) * (1 - ws) + w[5] * ws)
        X[a] = pb + Rb @ (s * (REST[a] + p['sh' + n.lower()] * V([sd, 1, 1]) - REST['body']))
        la, lb = abs(REST[b][0] - REST[a][0]), abs(REST[c][0] - REST[b][0])
        pole = Rb @ (p['e' + n.lower()] * V([sd, 1, 1]))
        h = unit(m - (m @ u) * u)
        for _ in range(4):                                                      # the hand follows the direction of the fore arm as far as the staff allows
            X[b], X[c] = ik(X[a], goal - PALM * h, la, lb, pole, n)
            f = unit(X[c] - X[b]) + 0.45 * m
            h = unit(0.5 * h + 0.5 * unit(f - (f @ u) * u))
        X[b], X[c] = ik(X[a], goal - PALM * h, la, lb, pole, n)
        e = V([sd, 0, 0.0])
        for x, k in ((a, unit(X[b] - X[a])), (b, unit(X[c] - X[b]))):
            R[x] = swing(Rb @ e, k) @ Rb
        R[c] = np.stack([h * sd, u, np.cross(h * sd, u)], 1)
    fw = float(p['fw'])
    X['staff'] = X['hand_r'] + R['hand_r'] @ V([PALM, float(p['slide']), 0])
    R['staff'] = R['hand_r']
    if fw > 0:
        X['staff'] = X['staff'] * (1 - fw) + p['fp'] * fw
        R['staff'] = square(R['staff'] * (1 - fw) + p['fr'].reshape(3, 3) * fw)
    d = R['staff'][:, 1]
    X['spring1'] = X['staff'] + d * UP
    deg = float(np.linalg.norm(p['bw']))
    ax = np.cross(d, p['bw'])
    ax = unit(ax) if np.linalg.norm(ax) > 1e-6 else V([1.0, 0, 0])
    last = None
    for b, f in zip(('spring1', 'spring2', 'spring3', 'crystal'), SHARE):
        if last:
            X[b] = X[last] + R[last][:, 1] * (COIL / 3 * float(p['st']))
        R[b] = about(ax, deg * f) @ R['staff']
        last = b
    for n, (a, b, c) in LEGS.items():
        sd = -1.0 if n[1] == 'L' else 1.0
        o = p[n]
        X[a] = ph + Rh @ (REST[a] + p['leg'] * V([sd, 1, 1]) - REST['hips'])
        la, lb = np.linalg.norm(REST[b] - REST[a]), np.linalg.norm(REST[c] - REST[b])
        X[b], X[c] = ik(X[a], REST[c] + o[:3] * V([sd, 1, 1]), la, lb, p['kn'] * V([sd, 1, 1]), n)
        R[a] = swing(Rh @ unit(REST[b] - REST[a]), unit(X[b] - X[a])) @ Rh
        R[b] = swing(Rh @ unit(REST[c] - REST[b]), unit(X[c] - X[b])) @ Rh
        R[c] = E(o[3], o[4] * sd, o[5] * sd)
    return R, X


def let_go(p, base=None):
    """The same pose with the staff left where it is; with base: another pose with the staff of p."""
    R, X = solve(p)
    q = dict(base or p)
    q['fp'], q['fr'], q['fw'] = X['staff'], R['staff'].ravel(), V(1.0)
    return q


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


CHILD = ['neck1', 'upper_arm_l', 'upper_arm_r']
MOVES = ['hips', 'thigh_l', 'thigh_r', 'upper_arm_l', 'upper_arm_r', 'staff', 'spring2', 'spring3', 'crystal']


def sample(secs, fn, loop):
    n = int(round(secs * 30))
    t = np.linspace(0, secs, n + 1)
    rot, pos = np.zeros((n + 1, len(BONES), 4)), {b: np.zeros((n + 1, 3)) for b in MOVES}
    scl = {b: np.ones((n + 1, 3)) for b in ['body', 'head'] + CHILD}
    for i in range(n + 1):
        p = fn(0.0 if loop and i == n else t[i])
        R, X = solve(p)
        live = np.sin(np.pi * i / n) ** 2                                        # never quite still, so that no importer drops a track
        for k, b in enumerate(BONES):
            M = R[b] if PARENT[b] is None else R[PARENT[b]].T @ R[b]
            q = quat(M)
            rot[i, k] = -q if i and q @ rot[i - 1, k] < 0 else q
        s = float(p['puff']) * (1 + 0.0004 * live)
        for b in MOVES:
            a = PARENT[b]
            pos[b][i] = R[a].T @ (X[b] - X[a]) / (float(p['puff']) if a == 'body' else 1.0) + V([0, 0.0002 * live, 0])
        scl['body'][i] = s
        for b in CHILD:
            scl[b][i] = 1 / s
        scl['head'][i] = p['hs'] * (1 + 0.0004 * live)
    return t, rot, pos, scl


# ------------------------------------------------ poses
TAU = 2 * np.pi
sin, cos = np.sin, np.cos

IDLE = pose(hip=(0, -0.035, 0), bod=(-3, 0, 0), n1=(7, 0, 0), n2=(-3, 0, 0), hd=(-14, 0, 0), F=(0.03, 0, 0.02, 0, 12, 0),
            R=((1.12, 1.26, 0.36), (0.13, 0.98, 0.06), (0.5, 0, 0.9), 'b'), L=((0.60, 1.18, 0.13), (0.25, 0.85, 0.45), (-1.0, -0.2, 0.25), 'b'), el=(1.0, 0.05, -0.35))


def idle(t):
    a = TAU * t / 2.4
    s2 = lambda f: sin(2 * a - f) + sin(f)
    return add(IDLE, hip=(0.032 * sin(a), 0.009 * cos(2 * a) - 0.009, 0), hipr=(0, 0, -1.8 * sin(a)), bod=(0.7 * s2(0.4), 3.0 * sin(a), 0.6 * sin(a)),
               n1=(0.8 * s2(0.8), 0, 2.5 * (sin(a - 0.5) + sin(0.5))), n2=(0, 0, 1.5 * (sin(a - 0.8) + sin(0.8))), hd=(1.6 * s2(1.0), -3.0 * sin(a), 3.0 * (sin(a - 0.9) + sin(0.9))),
               R=(0.010 * sin(a), 0.020 * s2(0.9), 0), bw=(9 * sin(a - 0.6) + 9 * sin(0.6), 0, 5 * s2(1.4)), st=1 + 0.05 * s2(1.7), puff=1 + 0.008 * (1 - cos(2 * a)))


REST0 = idle(0)


def walk(t):
    a = TAU * t
    q = {}
    for k, off in (('FR', 0.0), ('FL', 0.5)):                                      # like a heron: the foot goes high, waits, and is put down with care
        x = (t + off) % 1.0
        if x < 0.5:
            e = ease('io', (x - 0.36) / 0.14)
            z, y, r = 0.22 - 0.88 * x, 0.03 * e, 14 * e
        else:
            e = (x - 0.5) / 0.5
            z, r = -0.22 + 0.44 * ease('io', min(e / 0.86, 1)), 14 * (1 - e) ** 3 + 34 * sin(np.pi * min(e / 0.92, 1)) ** 1.3
            y = 0.03 * (1 - e) ** 3 + 0.33 * sin(np.pi * e ** 0.92) ** 1.1
        q[k] = V([-0.06, y, z, r, 8, 0.0])
    p = pose(IDLE, hip=(0.075 * sin(a), -0.110 + 0.030 * cos(2 * a + 0.4), 0.0), hipr=(7, -6 * cos(a), -5 * sin(a)), bod=(4, 11 * cos(a), 2 * sin(a)),
             n1=(16 + 7 * cos(2 * a - 0.6), 0, 2 * sin(a - 0.5)), n2=(-6 - 3 * cos(2 * a - 0.6), 0, 0), hd=(-34 - 4 * cos(2 * a - 0.6), -5 * cos(a), 4 * sin(a - 0.7)), FR=q['FR'], FL=q['FL'], kn=(0.45, 0.35, 1.0),
             bw=(14 * sin(a - 0.8), 0, 12 * cos(2 * a - 1.2)), st=1 + 0.08 * cos(2 * a - 1.0))
    return add(p, R=(0, 0.035 * cos(2 * a - 0.8), -0.07 * cos(a)), L=(0.03, 0, 0.0))


def shake(p, t, t0, k=1.0):
    """Trembling that grows from t0 on."""
    w = k * ease('io', (t - t0) / 0.25)
    a = TAU * 9 * t
    return add(p, hip=(0.005 * w * sin(a), 0.003 * w * sin(1.31 * a), 0), hd=(0, 0, 1.6 * w * sin(a + 1)), R=(0.010 * w * sin(a), 0.008 * w * cos(a), 0), L=(0.010 * w * cos(a + 1), 0.010 * w * sin(a + 1), 0),
               bw=(5 * w * sin(a - 0.7), 0, 5 * w * cos(a - 0.7)))


# ------------------------------------------------ fan
F_DIP = pose(REST0, hip=(0.02, -0.10, 0), hipr=(4, -10, 0), bod=(4, -12, 0), n1=(8, 6, 0), hd=(-22, 8, 0), R=((0.85, 1.12, 0.62), (0.10, 0.80, 0.45), (0, 0, 1), 'w'), bw=(0, 0, 25))
F_UP = pose(REST0, hip=(0.10, -0.15, -0.04), hipr=(-3, 16, -4), bod=(-3, 28, -9), n1=(5, -16, 4), n2=(0, -14, 3), hd=(-15, -12, 0), FR=(0.12, 0, -0.11, 0, 14, 0), FL=(0.09, 0, 0.06, 0, 2, 0), shr=(-0.02, 0.05, -0.04),
            R=((0.98, 1.62, -0.38), (0.84, 0.32, -0.46), (0.3, 0.3, -1.0), 'w'), L=((0.62, 1.22, 0.98), (0.0, 1.0, -0.25), (0.15, 0, 1), 'w'), el=(0.8, -0.5, 0.1), er=(0.5, -0.7, -0.2), bw=(10, -30, -16))
F_1 = pose(REST0, hip=(0.05, -0.18, 0.06), hipr=(6, 10, 0), bod=(8, 14, 0), n1=(6, -8, 0), n2=(0, -6, 0), hd=(-24, -8, 0), FR=(0.12, 0, -0.08, 0, 12, 0), FL=(0.09, 0, 0.06, 0, 4, 0),
           R=((0.92, 1.08, 0.40), (0.86, -0.20, 0.44), (0.5, 0, 0.8), 'w'), L=((0.90, 1.16, 0.42), (0.1, 1, 0.1), (0.7, 0, 0.6), 'w'), bw=(26, 0, -30), st=1.25)
F_2 = pose(REST0, hip=(0, -0.21, 0.10), hipr=(10, 0, 0), bod=(12, -6, 0), n1=(2, 4, 0), n2=(-4, 4, 0), hd=(-30, 2, 0), F=(0.10, 0, 0.01, 0, 10, 0), shr=(0, 0, 0.10),
           R=((0.32, 0.92, 0.82), (-0.08, -0.34, 0.94), (-0.5, 0.2, 0.8), 'w'), L=((1.05, 1.20, 0.05), (0.2, 1, 0.2), (1.0, 0.2, 0.0), 'w'), bw=(24, 0, 0), st=1.45)
F_3 = pose(F_2, hip=(-0.05, -0.20, 0.08), hipr=(9, -12, 0), bod=(11, -26, 0), n1=(2, 14, 0), n2=(-4, 12, 0), hd=(-28, 12, 0), shr=(-0.04, 0, 0.14),
           R=((-0.16, 0.98, 0.80), (-0.92, -0.26, 0.34), (-0.9, 0.2, 0.3), 'w'), L=((1.02, 1.30, -0.32), (0.1, 1, 0.3), (0.9, 0.3, -0.5), 'w'), bw=(14, 0, 26), st=1.35)
F_4 = pose(F_3, bod=(10, -30, 0), R=((-0.18, 1.06, 0.74), (-0.98, -0.02, 0.10), (-0.9, 0.2, 0.3), 'w'), bw=(-24, 0, -8), st=1.0)


def fan_warn(t):
    return shake(seq(t, [(0, REST0, ''), (0.28, F_DIP, 'io'), (0.85, F_UP, 'bk'), (1.8, F_UP, 'lin')]), t, 0.9)


F_END = fan_warn(1.8)


def fan_hit(t):
    return seq(t, [(0, F_END, ''), (0.065, F_1, 'in2'), (0.12, F_2, 'lin'), (0.22, F_3, 'lin'), (0.32, F_4, 'out'), (0.70, REST0, 'io')])


# ------------------------------------------------ stomp
WIDE = dict(R=((1.40, 1.56, 0.16), (0.16, 0.98, 0.02), (1.0, 0.1, 0.1), 'b'), L=((1.42, 1.62, 0.16), (0.0, 1.0, 0.0), (1.0, 0.1, 0.1), 'b'), er=(0.3, -0.9, -0.3), el=(0.3, -0.9, -0.3))
T_LOW = pose(REST0, hip=(0, -0.40, 0.0), hipr=(5, 0, 0), bod=(3, 0, 0), n1=(8, 0, 0), n2=(0, 0, 0), hd=(-22, 0, 0), F=(0.135, 0, -0.08, 0, 12, 0), kn=(0.95, 0.15, 0.75), **WIDE)
T_UP = pose(T_LOW, hip=(0, -0.30, 0.0), hipr=(2, 0, 0), bod=(0, 0, 0), hd=(-17, 0, 0), **WIDE)
T_END0 = pose(T_LOW, hip=(0, -0.55, 0.0), hipr=(8, 0, 0), bod=(4, 0, 0), n1=(10, 0, 0), hd=(-28, 0, 0), st=0.85, **WIDE)
T_AIR = pose(T_LOW, hip=(0, 0.16, 0.02), hipr=(0, 0, 0), bod=(-3, 0, 0), n1=(2, 0, 0), hd=(-14, 0, 0), F=(0.10, 0.26, -0.02, 24, 18, 0), st=0.75, R=((1.36, 1.68, 0.16), (0.10, 0.99, 0.02), (1, 0.3, 0.1), 'b'), L=((1.36, 1.78, 0.14), (0, 1, 0), (1, 0.4, 0), 'b'))
T_LAND = pose(T_LOW, hip=(0, -0.47, 0.02), hipr=(8, 0, 0), bod=(6, 0, 0), n1=(14, 0, 0), n2=(4, 0, 0), hd=(-34, 0, 0), st=1.35, puff=1.03, R=((1.38, 1.38, 0.18), (0.22, 0.96, 0.10), (1, -0.1, 0.1), 'b'), L=((1.40, 1.36, 0.18), (0, 1, 0), (1, -0.2, 0.1), 'b'))
T_BACK = pose(T_LOW, hip=(0, -0.20, 0.0), hipr=(2, 0, 0), bod=(0, 0, 0), n1=(4, 0, 0), hd=(-14, 0, 0), F=(0.125, 0, -0.06, 0, 12, 0), st=0.9, **WIDE)


def stomp_warn(t):
    return shake(seq(t, [(0, REST0, ''), (0.42, T_LOW, 'io'), (0.66, T_UP, 'io'), (0.98, T_LOW, 'io'), (1.18, T_UP, 'io'), (1.50, T_END0, 'io'), (1.8, T_END0, 'lin')]), t, 1.35, 0.8)


T_END = stomp_warn(1.8)


def stomp_hit(t):
    p = seq(t, [(0, T_END, ''), (0.06, T_AIR, 'out'), (0.12, T_LAND, 'in2'), (0.20, T_LAND, 'lin'), (0.36, T_BACK, 'io'), (0.48, T_LOW, 'io'), (0.8, REST0, 'io')])
    w = np.exp(-5.0 * max(t - 0.12, 0)) * ease('io', (t - 0.10) / 0.04) * (1 - ease('io', (t - 0.55) / 0.25))
    a = TAU * 5.5 * (t - 0.12)
    return add(p, bod=(0, 0, 9 * w * sin(a)), hipr=(0, 0, -4 * w * sin(a)), n1=(0, 0, -12 * w * sin(a - 0.8)), hd=(0, 0, -8 * w * sin(a - 1.6)), puff=1 + 0.05 * w * cos(a), bw=(40 * w * sin(a - 0.6), 0, 25 * w * cos(a)))


# ------------------------------------------------ spring
S_AIM = pose(REST0, hip=(-0.03, -0.17, -0.03), hipr=(5, 8, 0), bod=(3, 8, 0), n1=(6, -7, 0), n2=(0, -7, 0), hd=(-21, -4, 0), FR=(0.125, 0, -0.17, 0, 14, 0), FL=(0.07, 0, 0.08, 0, 2, 0), kn=(0.45, 0.10, 1.0), shr=(-0.03, -0.02, 0.10), shl=(-0.02, 0, 0.08),
             R=((0.42, 1.08, 0.72), (-0.22, -0.07, 0.97), (-0.5, 0.0, 0.6), 'w'), L=((0.80, 1.22, 0.80), (0.0, 1.0, -0.1), (0.3, 0.1, 1), 'w'), er=(1.0, -0.3, -0.5), el=(1.0, -0.4, -0.2))
S_PULL = pose(S_AIM, hip=(-0.03, -0.24, -0.14), hipr=(-2, 14, 0), bod=(-2, 12, 0), n1=(8, -11, 0), n2=(0, -11, 0), hd=(-17, -5, 0), shr=(-0.02, 0, 0.0), st=0.30,
              R=((0.54, 1.12, 0.40), (-0.36, -0.06, 0.93), (-0.4, 0.0, 0.7), 'w'), L=((0.86, 1.36, 0.82), (0.0, 1.0, -0.2), (0.35, 0.2, 1), 'w'))
S_OUT = pose(REST0, hip=(0, -0.30, 0.12), hipr=(13, 0, 0), bod=(12, -8, 0), n1=(0, 6, 0), n2=(-6, 5, 0), hd=(-30, 0, 0), FR=(0.12, 0, -0.12, 0, 12, 0), FL=(0.06, 0, 0.08, 0, 4, 0), kn=(0.6, 0.10, 1.0), shr=(-0.02, -0.02, 0.10),
             R=((0.20, 0.76, 0.84), (-0.085, -0.17, 0.98), (-0.5, -0.1, 0.8), 'w'), L=((1.02, 1.16, -0.22), (0.2, 1.0, 0.1), (0.9, 0.2, -0.5), 'w'), st=4.0, er=(1.0, 0.1, -0.4))
S_BOB = pose(S_OUT, hip=(0, -0.22, 0.05), bod=(6, -4, 0), hd=(-26, 0, 0), R=((0.28, 0.90, 0.74), (-0.10, 0.02, 0.99), (-0.4, 0, 0.8), 'w'), st=0.8)


def spring_warn(t):
    return shake(seq(t, [(0, REST0, ''), (0.42, S_AIM, 'bk'), (0.52, S_AIM, 'lin'), (1.15, S_PULL, 'io'), (1.6, S_PULL, 'lin')]), t, 1.0)


S_END = spring_warn(1.6)


def spring_hit(t):
    p = seq(t, [(0, S_END, ''), (0.12, S_OUT, 'in2'), (0.24, S_OUT, 'lin'), (0.46, S_BOB, 'io'), (0.8, REST0, 'io')])
    w = ease('io', (t - 0.10) / 0.04) * (1 - ease('io', (t - 0.24) / 0.2))
    return add(p, st=1 + 0.05 * w * sin(TAU * 8 * (t - 0.12)), bw=(0, 6 * w * sin(TAU * 7 * (t - 0.12)), 0))


# ------------------------------------------------ rain
R_DIP = pose(REST0, hip=(0, -0.13, 0.02), hipr=(7, 0, 0), bod=(7, 0, 0), n1=(6, 0, 0), hd=(-24, 0, 0), R=((0.86, 0.98, 0.52), (0.06, 1.0, 0.05), (0.3, 0, 1), 'w'), st=0.7)
R_UP = pose(REST0, hip=(-0.05, 0.0, -0.03), hipr=(-4, 0, 3), bod=(-6, 0, 5), n1=(1, 0, -2), n2=(-3, 0, -2), hd=(-13, 0, -4), shr=(-0.05, 0.10, 0), F=(0.06, 0, 0.02, 0, 16, 0),
            R=((0.60, 2.22, -0.32), (-0.05, 0.99, -0.06), (0.1, 1, -0.2), 'w'), L=((1.24, 1.74, 0.22), (-0.35, 0.94, 0.1), (0.9, 0.5, 0.2), 'b'), er=(1.0, -0.2, 0.1), el=(0.4, -0.9, -0.2))
R_THUMP = pose(REST0, hip=(0, -0.22, 0.05), hipr=(12, 0, 0), bod=(12, -6, 0), n1=(2, 4, 0), n2=(-4, 4, 0), hd=(-32, 0, 0), F=(0.10, 0, -0.02, 0, 18, 0), slide=-0.10, st=0.55, shr=(-0.04, 0, 0.06),
               R=((0.37, 0.822, 0.54), (0.0, 1.0, 0.0), (-0.3, 0, 1), 'w'), L=((1.10, 1.24, -0.04), (0.1, 1.0, 0.1), (1, 0.1, -0.1), 'w'))
R_HOP = pose(R_THUMP, hip=(0, -0.14, 0.03), hipr=(8, 0, 0), bod=(8, -4, 0), hd=(-26, 0, 0), st=1.5)


def circle(t):
    w = 34 * ease('io', (t - 0.55) / 0.4)
    a = TAU * 2.0 * (t - 0.55)
    return V([w * cos(a), 0, w * sin(a)]), w / 34


def rain_warn(t):
    p = seq(t, [(0, REST0, ''), (0.28, R_DIP, 'io'), (0.75, R_UP, 'bk'), (2.0, R_UP, 'lin')])
    b, w = circle(t)
    return add(p, bw=b, st=1 + 0.35 * w, R=(-0.0022 * b[0], 0, -0.0022 * b[2]), hd=(0.06 * b[2], 0.10 * b[0], 0))


R_END = rain_warn(2.0)


def rain_hit(t):
    p = seq(t, [(0, R_END, ''), (0.12, R_THUMP, 'in2'), (0.20, R_THUMP, 'lin'), (0.30, R_HOP, 'io'), (0.42, R_THUMP, 'io'), (0.8, REST0, 'io')])
    w = np.exp(-6 * max(t - 0.12, 0)) * ease('io', (t - 0.12) / 0.05) * (1 - ease('io', (t - 0.6) / 0.2))
    return add(p, bw=(30 * w * sin(TAU * 6 * (t - 0.12)), 0, 24 * w * cos(TAU * 6 * (t - 0.12))))


# ------------------------------------------------ hurt, tired
H_BACK = pose(REST0, hip=(0, -0.07, -0.07), hipr=(-7, 0, 0), bod=(-8, 0, 0), n1=(12, 0, 0), n2=(8, 0, 0), hd=(-24, 0, 7), R=((1.28, 1.42, 0.30), (0.30, 0.94, -0.05), (0.8, 0, 0.5), 'b'), L=((1.12, 1.42, 0.42), (0.1, 1, 0.2), (0.6, 0.1, 0.8), 'b'), bw=(20, 0, 34))


def hurt(t):
    return seq(t, [(0, REST0, ''), (0.10, H_BACK, 'out'), (0.35, REST0, 'io')])


def tired(t):
    a = TAU * t / 2.4
    b = 0.5 - 0.5 * cos(a)                                                      # one deep breath: in, out
    c = 0.5 - 0.5 * cos(a - 0.6)
    return pose(BASE, hip=(0.0, -0.480 + 0.020 * b, -0.10), hipr=(29 - b, 0, -2), bod=(29 - 3 * b, 0, -3 + 1.5 * sin(a)), puff=1.0 + 0.045 * b, n1=(47 - 2 * c, 0, 0), n2=(34 - 2 * c, 0, 0),
                hd=(-144 + 7 * c, 0, 6 * sin(a) + 4), F=(0.10, 0, -0.04, 0, 20, 0), kn=(0.8, 0.1, 0.9), slide=-0.22, R=((0.625, 0.94, 0.40), (0.14, 1.0, 0.03), (0.0, 0, 1.0), 'w'), er=(1.0, 0.2, -0.3),
                L=((0.78, 0.40 + 0.03 * c, 0.58), (-0.2, 0.75, 0.6), (0.1, -1.0, 0.35), 'w'), el=(0.9, 0.1, -0.5), st=2.0 + 0.12 * c, bw=(158 + 5 * sin(a), 0, 30))


# ------------------------------------------------ sitting: sleep, sit, give, and the ways there
BY = (0.545, 0.0, 0.35)                                                          # where the foot of the staff stands beside the king
BY_D = unit(V([0.30, 0.95, 0.03]))


def by(h):
    """The hand on the staff that stands beside the king, h metres above its foot."""
    return tuple(V(BY) + BY_D * h), tuple(BY_D)


DOWN = -0.905
SITF = (0.02, 0.015, 0.385, -24, 14, 0)
LEG = (0.03, 0.02, 0.12)
KN = (0.80, 0.62, 0.35)


def sleep(t):
    a = TAU * t / 3.0
    b, c = 0.5 - 0.5 * cos(a), 0.5 - 0.5 * cos(a - 0.5)
    g, d = by(0.86)
    return pose(BASE, hip=(0, -0.73 + 0.015 * b, -0.04), hipr=(4, 0, 0), bod=(13 - 4 * b, 0, 2), puff=1.0 + 0.035 * b, n1=(64 - 4 * c, 0, 0), n2=(48 - 3 * c, 0, 0), hd=(-116 + 5 * c, 0, 12), F=(0.08, 0, 0.055, 0, 24, 0), leg=(0.03, 0, 0.06), kn=(0.85, 0.55, 0.45),
                R=(g, d, (0.6, 0, 0.8), 'w'), slide=-(0.86 - BUTT), er=(1.0, -0.5, -0.4), L=((0.60, 0.60 + 0.02 * b, 0.48), (-0.5, 0.8, 0.3), (-0.3, -0.5, 0.8), 'w'), bw=(50 + 6 * sin(a), 0, 30 + 4 * sin(a)), st=1.1 + 0.05 * c)


STAFF_BY = let_go(sleep(0))
FREE = {k: STAFF_BY[k] for k in ('fp', 'fr', 'fw')}
KNEE = dict(R=((0.655, 0.545, 0.43), (-0.35, 0.90, -0.2), (0.1, -0.6, 0.8), 'w'), L=((0.655, 0.545, 0.43), (-0.35, 0.90, -0.2), (0.1, -0.6, 0.8), 'w'))


def sit(t):
    a = TAU * t / 3.0
    return pose(BASE, hip=(0.0, DOWN, -0.02), hipr=(-3, 0, -1.5 * sin(a)), bod=(1, 0, -2.0 * sin(a)), puff=1.0 + 0.010 * (1 - cos(2 * a)), n1=(6, 0, 6 * sin(a)), n2=(-2, 0, 5 * sin(a)), hd=(-14 + 2.5 * cos(2 * a), 5 * sin(a), 8 * sin(a - 0.4)),
                FR=V(SITF) + V([0, 0, 0, 7 * sin(2 * a), 0, 0]), FL=V(SITF) + V([0, 0, 0, -7 * sin(2 * a), 0, 0]), leg=LEG, kn=KN, **KNEE, **FREE, bw=(10 + 10 * sin(a - 0.5) + 10 * sin(0.5), 0, 5 * sin(2 * a)), st=1.0 + 0.04 * sin(2 * a))


SIT0, SLEEP0, TIRED0 = sit(0), sleep(0), tired(0)
_g, _d = by(0.86)
ON_BY = dict(R=(_g, _d, (0.6, 0, 0.8), 'w'), slide=-(0.86 - BUTT), er=(1.0, -0.5, -0.4))
_g2, _d2 = by(1.05)
ON_HI = dict(R=(_g2, _d2, (0.6, 0, 0.8), 'w'), slide=-(1.05 - BUTT), er=(1.0, -0.5, -0.4))
W_LOOK = pose(SLEEP0, bod=(2, 0, 0), n1=(9, 0, 0), n2=(2, 0, 0), hd=(-24, 0, -5), puff=1.0, bw=(-15, 0, 0), st=0.9, **ON_BY)
W_HALF = pose(REST0, hip=(0, -0.34, 0.02), hipr=(12, 0, 0), bod=(8, 0, 0), n1=(4, 0, 0), n2=(0, 0, 0), hd=(-32, 0, 0), F=(0.08, 0, 0.02, 0, 20, 0), kn=(0.7, 0.3, 0.8), bw=(18, 0, 10), L=((0.74, 0.72, 0.42), (-0.3, 0.9, 0.1), (0.1, -0.6, 0.8), 'w'), **ON_HI)
STRETCH_L = ((1.20, 1.78, 0.10), (-0.3, 0.95, 0.0), (0.9, 0.5, 0.0), 'b')
W_TALL = pose(REST0, hip=(0, 0.0, -0.02), hipr=(-4, 0, 0), bod=(-7, 0, 0), n1=(-3, 0, 0), n2=(-5, 0, 0), hd=(-15, 0, 0), F=(0.04, 0, 0.02, 0, 14, 0), R=((1.18, 1.58, 0.24), (0.30, 0.95, 0.0), (0.9, 0.3, 0.3), 'b'), L=STRETCH_L, el=(0.4, -0.9, -0.2), st=1.25)


def wake(t):
    return seq(t, [(0, SLEEP0, ''), (0.38, W_LOOK, 'bk'), (0.62, W_LOOK, 'lin'), (1.00, W_HALF, 'io'), (1.42, W_TALL, 'bk'), (1.58, W_TALL, 'lin'), (2.0, REST0, 'io')])


C_STAND = pose(REST0, hip=(0, -0.08, 0), F=(0.08, 0, 0.0, 0, 18, 0), n1=(10, 0, 0), hd=(-15, 0, 0))
C_YAWN = pose(REST0, hip=(0, -0.01, -0.03), hipr=(-4, 0, 0), bod=(-8, 0, 0), puff=1.05, n1=(-6, 0, 0), n2=(-8, 0, 0), hd=(-17, 0, 6), hs=(0.98, 1.09, 1.0), F=(0.08, 0, 0.0, 0, 18, 0), R=((1.26, 1.62, 0.16), (0.32, 0.94, 0.0), (0.9, 0.3, 0.2), 'b'), L=STRETCH_L, el=(0.4, -0.9, -0.2), st=1.3)
C_PUT = pose(REST0, hip=(0, -0.38, 0.0), hipr=(12, 6, 0), bod=(6, 6, 0), n1=(6, 2, 0), n2=(0, 2, 0), hd=(-26, 4, 0), F=(0.08, 0, 0.05, 0, 18, 0), kn=(0.7, 0.3, 0.8), L=((0.86, 0.80, 0.40), (-0.2, 0.95, 0.1), (0.3, -0.6, 0.8), 'w'), **ON_HI)
C_FREE = let_go(C_PUT)
C_DROP = pose(SIT0, hip=(0, DOWN - 0.010, 0), bod=(7, 0, 0), puff=1.03, n1=(14, 0, 0), n2=(6, 0, 0), hd=(-22, 0, 0), R=((0.90, 0.80, 0.42), (-0.3, 0.9, 0), (0.5, -0.2, 0.8), 'w'), L=((0.90, 0.80, 0.42), (-0.3, 0.9, 0), (0.5, -0.2, 0.8), 'w'), bw=(-14, 0, 6))
C_BUMP = pose(SIT0, hip=(0, DOWN + 0.045, 0), bod=(-2, 0, 0), n1=(2, 0, 0), hd=(-13, 0, 0), bw=(16, 0, 0), **KNEE)


def cool(t):
    p = seq(t, [(0, TIRED0, ''), (0.60, C_STAND, 'io'), (0.72, C_STAND, 'lin'), (1.12, C_YAWN, 'io'), (1.62, C_YAWN, 'lin'), (2.12, C_PUT, 'io'), (2.12, C_FREE, ''), (2.62, C_DROP, 'in2'), (2.78, C_BUMP, 'io'), (2.96, C_DROP, 'io'), (3.5, SIT0, 'io')])
    return add(p, hd=(0, 0, 2.5 * sin(TAU * 2 * t) * ease('io', (t - 1.1) / 0.2) * (1 - ease('io', (t - 1.45) / 0.2))))


G_IN = pose(SIT0, bod=(-3, 0, 0), n1=(8, 0, 0), hd=(-13, 0, 0), R=((0.27, 0.42, 0.62), (0.3, 0.9, 0.2), (-0.3, 0, 1), 'w'), L=((0.27, 0.42, 0.62), (0.3, 0.9, 0.2), (-0.3, 0, 1), 'w'))
G_OUT = pose(SIT0, hipr=(3, 0, 0), bod=(18, 0, 0), n1=(4, 0, 0), n2=(-4, 0, 0), hd=(-34, 0, 0), shr=(-0.10, -0.04, 0.10), shl=(-0.10, -0.04, 0.10), R=((0.23, 0.36, 0.90), (0.25, 0.95, 0.1), (-0.1, 0, 1), 'w'), L=((0.23, 0.36, 0.90), (0.25, 0.95, 0.1), (-0.1, 0, 1), 'w'))


def give(t):
    return seq(t, [(0, SIT0, ''), (0.38, G_IN, 'io'), (0.80, G_OUT, 'bk'), (1.10, G_OUT, 'lin'), (1.6, SIT0, 'io')])


CLIPS = dict(sleep=(3.0, sleep, True), wake=(2.0, wake, False), idle=(2.4, idle, True), walk=(1.0, walk, True), fan_warn=(1.8, fan_warn, False), fan_hit=(0.7, fan_hit, False), stomp_warn=(1.8, stomp_warn, False), stomp_hit=(0.8, stomp_hit, False),
             spring_warn=(1.6, spring_warn, False), spring_hit=(0.8, spring_hit, False), rain_warn=(2.0, rain_warn, False), rain_hit=(0.8, rain_hit, False),
             hurt=(0.35, hurt, False), tired=(2.4, tired, True), cool=(3.5, cool, False), sit=(3.0, sit, True), give=(1.6, give, False))

if __name__ == '__main__':                                                      # goals out of reach, per clip
    HC = V([0, 0.295, 0.01])
    for name, (secs, fn, loop) in CLIPS.items():
        FAR.clear()
        sample(secs, fn, loop)
        far = {}
        for k, d in FAR:
            far[k] = max(far.get(k, 0), d)
        print(f'{name:11s} out of reach', {k: round(float(v), 3) for k, v in far.items()})
        for t in ((0.12, 0.22) if name.endswith('_hit') else (secs * 0.6,)):
            R, X = solve(fn(t))
            print(f'     {t:.2f} head', np.round(X['head'] + R['head'] @ HC, 2).tolist(), ' crystal', np.round(X['crystal'] + R['crystal'] @ V([0, 0.27, 0]), 2).tolist(), ' staff foot', np.round(X['staff'] - R['staff'][:, 1] * BUTT, 2).tolist())
