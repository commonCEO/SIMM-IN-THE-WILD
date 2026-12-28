"""Skeleton and motion of the tree boss. Poses are written by hand; arms and legs reach their goals with two-bone IK; every clip is sampled 30 times a second.

A pose is a dictionary. Angles in degrees: x+ leans to the front, y+ turns the front towards +x, z+ leans towards -x.
Hands R (right, x > 0, holds the staff) and L: (middle of the hand, up direction of the hand, where the fingers should look to, space).
For R the up direction is the direction of the staff, from the hand to the fork. Space 'b' = moves with the body (numbers as in the
rest pose), 'w' = stands still in the world. L is written as if it were the right hand (mirror picture).
The staff is a child of hand_r. A pose can let it go (let_go): then it stays where it was in the world.
Vine: vw = 0 it winds round the staff, 1 = it is loose, its middle at v2 and its end at v3 (world). spin turns the whole figure about the upright axis.
"""
import numpy as np
from tree_shape import C, J, PALM, UP, BUTT, FORK, FY, FR

PARENT = dict(root=None, hips='root', body='hips', head='body', crown='head')
for _s in ('_l', '_r'):
    PARENT.update({'upper_arm' + _s: 'body', 'fore_arm' + _s: 'upper_arm' + _s, 'hand' + _s: 'fore_arm' + _s})
PARENT.update(staff='hand_r', vine1='staff', vine2='vine1', vine3='vine2')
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
BASE = dict(hip=Z3, hipr=Z3, bod=Z3, puff=V(1.0), hd=Z3, hs=V([1.0, 1, 1]), cr=Z3, cy=Z3, cs=V([1.0, 1, 1]), spin=V(0.0), FR=V([0.0] * 6), FL=V([0.0] * 6), leg=Z3, shr=Z3, shl=Z3, kn=V([0.35, 0.10, 1.0]),
            er=V([0.75, -0.35, -0.60]), el=V([0.75, -0.35, -0.60]), slide=V(0.0), v2=Z3, v3=Z3, vw=V(0.0), fp=Z3, fr=np.eye(3).ravel(), fw=V(0.0))
# leg, shr, shl: the balls of the legs and shoulders glide over the body; kn, er, el: where knees and elbows point; slide: the staff moves through the hand; fp, fr, fw: a free staff
# cr, cy, cs: turn, shift and size of the crown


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
    if a['vw'] == 0 or b['vw'] == 0:                                            # where the vine is still wound up, its loose places mean nothing
        a, b = dict(a), dict(b)
        for k in ('v2', 'v3'):
            if a['vw'] == 0:
                a[k] = b[k]
            elif b['vw'] == 0:
                b[k] = a[k]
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
        elif n in ('puff', 'cs'):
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


def solve(p):
    """World rotation and place of every bone, before the turn of the whole figure (spin)."""
    Rh, ph, Rb, pb = core(p)
    s = float(p['puff'])
    R = dict(root=np.eye(3), hips=Rh, body=Rb)
    X = dict(root=np.zeros(3), hips=ph, body=pb)
    R['head'] = Rb @ E(*p['hd'])
    X['head'] = pb + Rb @ (s * (REST['head'] - REST['body']))
    R['crown'] = R['head'] @ E(*p['cr'])
    X['crown'] = X['head'] + R['head'] @ (REST['crown'] - REST['head'] + p['cy'])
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
    vw = float(p['vw'])
    for b in ('vine1', 'vine2', 'vine3'):
        X[b], R[b] = X['staff'] + R['staff'] @ (REST[b] - REST['staff']), R['staff']
    if vw > 0:
        for b in ('vine2', 'vine3'):
            X[b] = X[b] * (1 - vw) + p[b[0] + b[-1]] * vw
        for b, o in (('vine2', 'vine1'), ('vine3', 'vine2')):                    # each piece turns into the line of the vine
            u, v = -R['staff'][:, 1], unit(X['vine3'] - X[o])
            ax = np.cross(u, v)
            ax = unit(ax) if np.linalg.norm(ax) > 0.02 else R['staff'][:, 0]
            R[b] = about(ax, np.degrees(np.arccos(np.clip(u @ v, -1, 1))) * vw) @ R['staff']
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


CHILD = ['head', 'upper_arm_l', 'upper_arm_r']
MOVES = ['hips', 'thigh_l', 'thigh_r', 'upper_arm_l', 'upper_arm_r', 'crown', 'staff', 'vine2', 'vine3']


def sample(secs, fn, loop):
    n = int(round(secs * 30))
    t = np.linspace(0, secs, n + 1)
    rot, pos = np.zeros((n + 1, len(BONES), 4)), {b: np.zeros((n + 1, 3)) for b in MOVES}
    scl = {b: np.ones((n + 1, 3)) for b in ['body', 'crown'] + CHILD}
    for i in range(n + 1):
        p = fn(0.0 if loop and i == n else t[i])
        R, X = solve(p)
        Y = E(0, float(p['spin']), 0)
        live = np.sin(np.pi * i / n) ** 2                                        # never quite still, so that no importer drops a track
        for k, b in enumerate(BONES):
            M = R[b] if PARENT[b] is None else R[PARENT[b]].T @ R[b]
            q = quat(Y @ M if b == 'hips' else M)
            rot[i, k] = -q if i and q @ rot[i - 1, k] < 0 else q
        s = float(p['puff']) * (1 + 0.0004 * live)
        for b in MOVES:
            a = PARENT[b]
            pos[b][i] = R[a].T @ (X[b] - X[a]) / (float(p['puff']) if a == 'body' else 1.0) + V([0, 0.0002 * live, 0])
        pos['hips'][i] = Y @ pos['hips'][i]
        scl['body'][i] = s
        for b in CHILD:
            scl[b][i] = 1 / s
        scl['head'][i] *= p['hs']
        scl['crown'][i] = p['cs'] * (1 + 0.0004 * live)
    return t, rot, pos, scl


# ------------------------------------------------ poses
TAU = 2 * np.pi
sin, cos = np.sin, np.cos
FACE = V([0, FY - J['head'][1], FR])                                            # middle of the face, seen from the bone head



def stand(x, z, dx, dz, h=1.0, up=0.0, m=(0.6, 0, 0.8)):
    """The staff stands on the ground at (x, z) and leans towards dx, dz; the hand holds it h metres above its foot."""
    d = unit(V([dx, 1.0, dz]))
    return dict(R=(tuple(V([x, up, z]) + d * h), tuple(d), m, 'w'), slide=BUTT - h)


ROD = stand(0.745, -0.03, 0.20, 0.03, m=(0.8, 0, 0.6))
IDLE = pose(hip=(0, -0.030, 0), bod=(-3, 0, 0), hd=(-8, 0, 0), cr=(3, 0, 0), F=(0.02, 0, 0.02, 0, 6, 0),
            L=((0.90, 0.90, 0.30), (-0.25, 0.85, 0.10), (0.75, -0.25, 0.6), 'b'), el=(0.9, 0.15, -0.55), er=(0.9, -0.05, -0.55), **ROD)


def idle(t):
    a = TAU * t / 2.4
    s2 = lambda f: sin(2 * a - f) + sin(f)
    s1 = lambda f: sin(a - f) + sin(f)
    return add(IDLE, hip=(0.030 * sin(a), 0.009 * cos(2 * a) - 0.009, 0), hipr=(0, 0, -2.0 * sin(a)), bod=(0.6 * s2(0.4), 3.0 * sin(a), -1.6 * s1(0.3)), hd=(1.2 * s2(0.9), -2.0 * sin(a), 2.6 * s1(0.8)),
               cr=(0.8 * s2(1.5), 0, 2.6 * s1(1.4)), L=(0.014 * sin(a), 0.026 * s2(1.1), 0), puff=1 + 0.008 * (1 - cos(2 * a)))


REST0 = idle(0)


def walk(t):
    """A heavy waddle: the trunk leans over the standing root, the other one swings round and lands flat."""
    a = TAU * t
    q = {}
    for k, off in (('FR', 0.0), ('FL', 0.5)):
        x = (t + off) % 1.0
        if x < 0.5:
            e = ease('io', (x - 0.36) / 0.14)
            z, y, r, o = 0.17 - 0.68 * x, 0.02 * e, 9 * e, 0.0
        else:
            e = (x - 0.5) / 0.5
            z, y, r, o = -0.17 + 0.34 * ease('io', e), 0.02 * (1 - e) ** 2 + 0.17 * sin(np.pi * min(e * 1.03, 1)) ** 0.9, 9 * (1 - e) ** 2 - 16 * sin(np.pi * e), 0.05 * sin(np.pi * e)
        q[k] = V([o, y, z, r, 6, 0.0])
    thump = max(0.0, cos(2 * a - 0.5)) ** 3
    p = pose(IDLE, hip=(0.085 * sin(a - 0.1), -0.060 - 0.030 * thump + 0.022 * sin(2 * a - 1.9), 0.0), hipr=(3, -9 * cos(a), -8 * sin(a - 0.1)), bod=(1 + 2.5 * thump, 5 * cos(a), -2 * sin(a - 0.3)),
             hd=(-10 + 2.5 * cos(2 * a - 1.3), 3 * cos(a), 6 * sin(a - 0.7)), cr=(3 + 3 * cos(2 * a - 1.7), 0, 7 * sin(a - 1.2)), FR=q['FR'], FL=q['FL'], puff=1 + 0.012 * cos(2 * a - 0.4),
             **stand(0.735, -0.02 + 0.9 * q['FL'][2], 0.20, 0.03 - 0.45 * q['FL'][2], up=0.7 * q['FL'][1], m=(0.8, 0, 0.6)))      # the staff walks with the other foot
    return add(p, L=(0.03, 0.02 * cos(2 * a - 1.2), 0.09 * cos(a)))


def shake(p, t, t0, k=1.0):
    """Trembling that grows from t0 on."""
    w = k * ease('io', (t - t0) / 0.25)
    a = TAU * 8 * t
    return add(p, hip=(0.005 * w * sin(a), 0.003 * w * sin(1.31 * a), 0), hd=(0, 0, 0.8 * w * sin(a + 1)), cr=(0, 0, 2.2 * w * sin(a - 0.5)), R=(0.007 * w * sin(a), 0.006 * w * cos(a), 0), L=(0.008 * w * cos(a + 1), 0.008 * w * sin(a + 1), 0))


# ------------------------------------------------ roots
O_DIP = pose(REST0, hip=(-0.07, -0.13, 0.02), hipr=(5, 0, 5), bod=(4, 0, 2), hd=(-14, 0, -3), F=(0.07, 0, 0.0, 0, 12, 0), kn=(0.7, 0.1, 0.9), L=((0.86, 0.72, 0.36), (-0.2, 0.9, 0.1), (0.5, -0.5, 0.7), 'b'))
O_UP = pose(REST0, hip=(0.17, -0.04, -0.06), hipr=(-6, 6, -15), bod=(-6, 2, -6), hd=(1, -4, 8), cr=(-4, 0, -6), FL=(0.34, 0.60, 0.10, -16, 22, 34), FR=(-0.02, 0, 0.0, 0, 10, 0), kn=(0.9, 0.55, 0.55),
            **stand(0.73, 0.0, 0.38, -0.02), L=((1.16, 1.52, 0.16), (-0.3, 0.9, 0.1), (0.9, 0.6, 0.1), 'b'), el=(0.4, -0.9, -0.2))
O_HIGH = pose(O_UP, hip=(0.19, -0.02, -0.08), hipr=(-8, 7, -19), bod=(-7, 2, -7), FL=(0.36, 0.70, 0.10, -20, 22, 40))
O_SLAM = pose(REST0, hip=(-0.02, -0.25, 0.10), hipr=(12, -8, 0), bod=(9, -6, 0), hd=(-25, 8, 0), cr=(10, 0, 0), FL=(-0.05, 0, 0.27, 0, 0, 0), FR=(0.04, 0.0, -0.12, 0, 10, 0), kn=(0.5, 0.2, 1.0),
              **stand(0.735, 0.0, 0.33, 0.02), L=((0.88, 0.62, 0.34), (-0.1, 0.95, 0.1), (0.7, -0.6, 0.4), 'b'))
O_BACK = pose(O_SLAM, hip=(-0.02, -0.17, 0.07), hipr=(8, -5, 0), bod=(5, -4, 0), hd=(-18, 5, 0), cr=(-6, 0, 0))


def roots_warn(t):
    return shake(seq(t, [(0, REST0, ''), (0.30, O_DIP, 'io'), (0.80, O_UP, 'bk'), (1.40, O_HIGH, 'io'), (1.7, O_HIGH, 'lin')]), t, 0.9)


O_END = roots_warn(1.7)


def roots_hit(t):
    return seq(t, [(0, O_END, ''), (0.12, O_SLAM, 'in2'), (0.20, O_SLAM, 'lin'), (0.34, O_BACK, 'io'), (0.7, REST0, 'io')])


# ------------------------------------------------ sweep
SPAN = dict(slide=0.0, R=((1.40, 1.34, 0.02), (0.30, 0.95, -0.05), (1.0, 0.1, 0.0), 'b'), L=((1.42, 1.38, 0.02), (0.0, 1.0, 0.0), (1.0, 0.05, 0.05), 'b'), er=(0.2, -0.9, -0.4), el=(0.2, -0.9, -0.4), shr=(0.05, 0.02, 0), shl=(0.06, 0.02, 0))
P_OPEN = pose(REST0, hip=(0, -0.12, 0), hipr=(2, -10, 0), bod=(2, -14, 0), hd=(-13, 6, 0), F=(0.09, 0, 0.0, 0, 16, 0), kn=(0.6, 0.1, 1.0), **SPAN)
LAG = dict(SPAN, R=((1.13, 1.36, -0.70), (0.25, 0.95, -0.10), (0.7, 0.1, -0.7), 'b'), L=((1.13, 1.44, 0.72), (0.0, 1.0, 0.0), (0.7, 0.05, 0.7), 'b'))      # the trunk turns away, the arms stay wide: so the pose reads from both sides
P_BACK = pose(P_OPEN, hip=(-0.02, -0.17, 0), hipr=(2, -15, 4), bod=(3, -21, 5), hd=(-15, 14, 0), cr=(3, -10, 6), **LAG)
P_GO = pose(P_OPEN, hip=(0, -0.06, 0), hipr=(0, 4, 0), bod=(0, 8, 0), hd=(-12, 10, 0), cr=(0, -14, 0), F=(0.0, 0.0, 0.0, 0, 8, 0), **SPAN)


def sweep_warn(t):
    return shake(seq(t, [(0, REST0, ''), (0.50, P_OPEN, 'bk'), (1.20, P_BACK, 'io'), (1.8, P_BACK, 'lin')]), t, 1.0)


P_END = sweep_warn(1.8)


def sweep_hit(t):
    p = seq(t, [(0, P_END, ''), (0.16, P_GO, 'io'), (0.52, P_GO, 'lin'), (0.8, REST0, 'io')])
    x = min(max((t - 0.03) / 0.62, 0), 1)
    return add(p, spin=360 * (0.35 * ease('io', x) + 0.65 * ease('out', x) if x < 1 else 1.0), hip=(0, 0.05 * sin(np.pi * min(t / 0.6, 1)), 0))


# ------------------------------------------------ vine
N_DIP = pose(REST0, hip=(0.0, -0.09, 0.02), hipr=(4, -8, 0), bod=(3, -8, 0), hd=(-14, 6, 0), R=((0.80, 1.00, 0.56), (0.05, 0.92, 0.35), (0.2, 0, 1), 'w'))
def rod(x, y, z, d, low):
    """Both hands on the staff, the left one low metres below the right one."""
    d = unit(V(d))
    q = (V([x, y, z]) - d * low) * FLIP
    return dict(slide=0.0, R=((x, y, z), tuple(d), (0.2, 0.7, -0.3), 'w'), L=(tuple(q), tuple(d * FLIP), (-0.9, 0.1, 0.2), 'w'), er=(0.9, -0.5, 0.1), el=(0.55, -0.75, 0.35), shl=(-0.10, 0.02, 0.16))


N_ROD = pose(REST0, hip=(0.05, -0.13, -0.08), hipr=(-5, 14, -5), bod=(-5, 16, -7), hd=(-9, -20, 6), cr=(-4, 0, -5), FR=(0.10, 0, -0.14, 0, 14, 0), FL=(0.07, 0, 0.10, 0, 0, 0), kn=(0.5, 0.1, 1.0), shr=(-0.02, 0.06, -0.02),
             **rod(1.00, 1.46, 0.06, (0.62, 0.56, -0.55), 0.62), vw=1.0, v2=(1.56, 1.62, -0.40), v3=(1.62, 1.16, -0.44))
N_MORE = pose(N_ROD, hip=(0.07, -0.18, -0.13), hipr=(-8, 18, -7), bod=(-7, 18, -9), hd=(-6, -24, 8), **rod(1.04, 1.46, -0.04, (0.72, 0.42, -0.55), 0.62), v2=(1.68, 1.48, -0.48), v3=(1.74, 1.02, -0.50))
N_OUT = pose(REST0, hip=(-0.02, -0.24, 0.12), hipr=(12, -8, 0), bod=(10, -10, 0), hd=(-27, 12, 0), cr=(8, 0, 0), FR=(0.08, 0, -0.12, 0, 12, 0), FL=(0.03, 0, 0.10, 0, 2, 0), kn=(0.6, 0.10, 1.0), shr=(-0.05, -0.02, 0.10),
             R=((0.42, 0.86, 0.80), (-0.20, -0.22, 0.95), (-0.3, -0.1, 0.8), 'w'), er=(1.0, 0.1, -0.4), L=((1.05, 1.06, -0.20), (0.0, 1.0, 0.1), (0.9, 0.2, -0.5), 'w'), vw=1.0, v2=(0.13, 0.26, 2.25), v3=(0.02, 0.17, 3.02))
N_PULL = pose(N_OUT, hip=(-0.01, -0.16, 0.05), hipr=(6, -5, 0), bod=(5, -6, 0), hd=(-20, 8, 0), cr=(-4, 0, 0), R=((0.62, 1.02, 0.62), (0.0, 0.60, 0.80), (0.1, 0, 0.9), 'w'), v2=(0.60, 1.10, 1.35), v3=(0.55, 0.72, 1.55))


def vine_warn(t):
    p = seq(t, [(0, REST0, ''), (0.28, N_DIP, 'io'), (0.80, N_ROD, 'bk'), (1.30, N_MORE, 'io'), (1.6, N_MORE, 'lin')])
    b = ease('io', (t - 0.6) / 0.3)
    a = TAU * 1.6 * (t - 0.6)
    k = 1 - ease('io', (t - 1.30) / 0.25)
    return shake(add(p, v2=(0.03 * b * k * sin(a), 0, 0.03 * b * k * cos(a)), v3=(0.12 * b * k * sin(a - 0.5), 0, 0.10 * b * k * cos(a - 0.5))), t, 1.0)


N_END = vine_warn(1.6)


def vine_hit(t):
    p = seq(t, [(0, N_END, ''), (0.12, N_OUT, 'in2'), (0.24, N_OUT, 'lin'), (0.46, N_PULL, 'io'), (0.8, REST0, 'io')])
    w = ease('io', (t - 0.10) / 0.04) * (1 - ease('io', (t - 0.24) / 0.2))
    return add(p, v2=(0.05 * w * sin(TAU * 6 * (t - 0.12)), 0.03 * w * cos(TAU * 6 * (t - 0.12)), 0), v3=(-0.04 * w * sin(TAU * 6 * (t - 0.12)), 0, 0))


# ------------------------------------------------ acorns
A_LOW = pose(REST0, hip=(0, -0.27, 0.0), hipr=(5, 0, 0), bod=(3, 0, 0), hd=(-14, 0, 0), F=(0.10, 0, -0.02, 0, 16, 0), kn=(0.9, 0.15, 0.8), cy=(0, -0.05, 0),
             **stand(0.735, 0.0, 0.31, 0.02), L=((0.95, 2.00, 0.16), (-0.75, 0.62, 0.0), (0.1, 1.0, 0.2), 'b'), el=(1.0, -0.4, -0.1))
A_DEEP = pose(A_LOW, F=(0.15, 0, -0.02, 0, 22, 0), kn=(1.0, 0.15, 0.6), hip=(0, -0.42, 0.0), hipr=(7, 0, 0), bod=(4, 0, 0), hd=(-17, 0, 0), cy=(0, -0.08, 0), cs=(1.07, 0.90, 1.07), **stand(0.735, 0.0, 0.36, 0.02), L=((0.96, 1.96, 0.16), (-0.75, 0.62, 0.0), (0.1, 1.0, 0.2), 'b'))
A_JUMP = pose(REST0, hip=(0, 0.02, 0.0), hipr=(-3, 0, 0), bod=(-5, 0, 0), hd=(-6, 0, 0), F=(0.09, 0, -0.02, 0, 16, 0), cy=(0, 0.13, 0), cs=(0.95, 1.12, 0.95), puff=0.98, R=((1.12, 1.44, 0.18), (0.16, 0.98, 0.0), (0.8, 0.4, 0.4), 'w'), slide=-0.12,
              L=((1.02, 1.86, 0.08), (-0.4, 0.9, 0.0), (0.4, 1.0, 0.0), 'b'), el=(0.8, -0.6, -0.1))
A_DOWN = pose(A_LOW, hip=(0, -0.17, 0.0), cy=(0, -0.05, 0), cs=(1.06, 0.92, 1.06))


def rock(p, t, k):
    """The crown swings from side to side, the trunk a little against it."""
    a = TAU * 3.4 * t
    return add(p, cr=(2.0 * k * cos(2 * a), 5.0 * k * sin(a), 22.0 * k * sin(a)), cy=(-0.085 * k * sin(a), 0.012 * k * cos(2 * a), 0), hd=(0, 0, -3.5 * k * sin(a)), bod=(0, 0, -2.0 * k * sin(a)), hip=(0.022 * k * sin(a), 0, 0), L=(0.05 * k * sin(a), 0.03 * k * sin(a), 0))


def acorns_warn(t):
    p = seq(t, [(0, REST0, ''), (0.45, A_LOW, 'io'), (1.75, A_DEEP, 'io'), (2.0, A_DEEP, 'lin')])
    return rock(p, t - 0.35, 0.25 * ease('io', (t - 0.30) / 0.3) + 0.75 * ease('lin', (t - 0.55) / 1.1) if t > 0.3 else 0.0)


A_END = acorns_warn(2.0)


def acorns_hit(t):
    p = seq(t, [(0, A_END, ''), (0.12, A_JUMP, 'in2'), (0.18, A_JUMP, 'lin'), (0.34, A_DOWN, 'io'), (0.8, REST0, 'io')])
    w = np.exp(-5 * max(t - 0.12, 0)) * ease('io', (t - 0.12) / 0.06) * (1 - ease('io', (t - 0.6) / 0.2))
    return rock(p, t - 0.12, 0.8 * w)


# ------------------------------------------------ hurt, tired
H_BACK = pose(REST0, hip=(0, -0.06, -0.07), hipr=(-6, 0, 0), bod=(-8, 0, 0), hd=(-6, 0, 6), cr=(-9, 0, 8), cs=(1.05, 0.95, 1.05), R=((1.06, 1.20, 0.22), (0.22, 0.97, -0.03), (0.8, 0, 0.5), 'b'), L=((1.06, 1.30, 0.30), (-0.1, 1, 0.1), (0.8, 0.3, 0.6), 'b'))


def hurt(t):
    return seq(t, [(0, REST0, ''), (0.10, H_BACK, 'out'), (0.35, REST0, 'io')])


def tired(t):
    a = TAU * t / 2.4
    b = 0.5 - 0.5 * cos(a)                                                      # one deep breath: in, out
    c = 0.5 - 0.5 * cos(a - 0.6)
    return pose(BASE, hip=(0.0, -0.350 + 0.016 * b, 0.085), hipr=(20 - b, 0, -1), bod=(20 - 2 * b, 0, -1 + 1.5 * sin(a)), puff=1.0 + 0.035 * b, hd=(-34 + 3 * c, 0, 3 * sin(a) + 3), cr=(-4 + 3 * c, 0, 5 + 2 * sin(a - 0.8)), cy=(0, -0.05, -0.03), F=(0.09, 0, -0.04, 0, 18, 0), kn=(0.8, 0.1, 0.9),
                **stand(0.66, 0.32, 0.13, -0.02, 1.02, m=(0.4, 0, 1.0)), er=(1.0, 0.3, -0.4), L=((0.62, 0.42 + 0.02 * c, 0.42), (-0.1, 0.9, 0.3), (0.1, -1.0, 0.35), 'w'), el=(1.0, 0.1, -0.3))


# ------------------------------------------------ asleep as an old tree; sitting; the ways there
def sleep(t):
    a = TAU * t / 3.0
    b, c = 0.5 - 0.5 * cos(a), 0.5 - 0.5 * cos(a - 0.7)
    return pose(BASE, hip=(0, -0.595 + 0.012 * b, 0.0), hipr=(0, 0, 0), bod=(3 - 1.5 * b, 0, 0.8 * sin(a)), puff=1.0 + 0.030 * b, hd=(5 - 2 * c, 0, 1.2 * sin(a - 0.4)), cr=(4 - 2 * c, 0, 1.5 * sin(a - 0.9)), cy=(0, -0.055 + 0.012 * c, 0), F=(-0.02, 0, 0.05, 0, 30, 0), leg=(0.02, 0.03, 0.04), kn=(1.0, 0.12, 0.25),
                **stand(0.73, -0.04, 0.16, 0.0, m=(0.6, 0.6, 0.1)), er=(1.0, -0.6, 0.0), L=((0.90, 1.72 + 0.02 * b, 0.0), (-0.75, 0.65, 0.0), (0.45, 0.9, 0.1), 'b'), el=(1.0, -0.5, 0.0))


BY = (0.70, 0.0, -0.27)                                                          # where the foot of the staff stands beside the tree
BY_D = unit(V([0.16, 0.99, -0.05]))


def by(h):
    """The hand on the staff that stands beside the tree, h metres above its foot."""
    return tuple(V(BY) + BY_D * h), tuple(BY_D)


DOWN = -0.745
SITF = (0.05, 0.062, 0.42, -34, 12, 0)
LEG = (0.02, 0.06, 0.10)
KN = (0.70, 0.75, 0.30)
_g, _d = by(1.0)
ON_BY = dict(R=(_g, _d, (0.6, 0, 0.8), 'w'), er=(1.0, 0.1, -0.4))
C_PUT = pose(REST0, hip=(0, -0.38, 0.0), hipr=(10, 6, 0), bod=(5, 5, 0), hd=(-16, 2, 0), F=(0.06, 0, 0.03, 0, 16, 0), kn=(0.7, 0.3, 0.8), L=((0.80, 0.62, 0.36), (-0.2, 0.95, 0.1), (0.3, -0.6, 0.8), 'w'), **ON_BY)
C_FREE = let_go(C_PUT)
FREE = {k: C_FREE[k] for k in ('fp', 'fr', 'fw')}
KNEE = dict(R=((0.50, 0.42, 0.42), (-0.30, 0.92, 0.1), (0.1, -0.7, 0.7), 'w'), L=((0.50, 0.42, 0.42), (-0.30, 0.92, 0.1), (0.1, -0.7, 0.7), 'w'), er=(1.0, 0.30, 0.25), el=(1.0, 0.30, 0.25))


def sit(t):
    a = TAU * t / 3.0
    s1 = lambda f: sin(a - f) + sin(f)
    return pose(BASE, hip=(0.0, DOWN, -0.06), hipr=(-4, 0, -1.5 * sin(a)), bod=(0, 0, -1.5 * sin(a)), puff=1.0 + 0.010 * (1 - cos(2 * a)), hd=(-7 + 1.5 * cos(2 * a), 4 * sin(a), 5 * s1(0.4)), cr=(1.5 * cos(2 * a - 0.5), 0, 5 * s1(0.9)),
                FR=V(SITF) + V([0, 0, 0, 8 * sin(2 * a), 0, 0]), FL=V(SITF) + V([0, 0, 0, -8 * sin(2 * a), 0, 0]), leg=LEG, kn=KN, **KNEE, **FREE)


SIT0, SLEEP0, TIRED0 = sit(0), sleep(0), tired(0)
STRETCH_L = ((1.16, 1.86, 0.06), (-0.5, 0.85, 0.0), (0.8, 0.8, 0.0), 'b')
W_LOOK = pose(SLEEP0, bod=(-3, 0, 0), hd=(-7, 0, -4), cr=(-3, 0, -4), cy=(0, 0.0, 0), puff=1.0, cs=(0.97, 1.05, 0.97))
W_HALF = pose(REST0, hip=(0, -0.30, 0.02), hipr=(8, 0, 0), bod=(6, 0, 0), hd=(-18, 0, 0), cr=(6, 0, 0), F=(0.02, 0, 0.0, 0, 18, 0), kn=(0.7, 0.3, 0.8), **stand(0.74, -0.02, 0.20, 0.03), L=((0.86, 0.80, 0.36), (-0.3, 0.9, 0.1), (0.5, -0.4, 0.8), 'b'))
W_TALL = pose(REST0, hip=(0, 0.0, -0.02), hipr=(-3, 0, 0), bod=(-6, 0, 0), hd=(-6, 0, 0), cr=(-4, 0, 0), cy=(0, 0.05, 0), cs=(0.98, 1.05, 0.98), F=(0.05, 0, 0.0, 0, 12, 0), R=((1.14, 1.50, 0.16), (0.30, 0.95, 0.0), (0.9, 0.3, 0.3), 'b'), L=STRETCH_L, el=(0.6, -0.8, -0.1))


def wake(t):
    p = seq(t, [(0, SLEEP0, ''), (0.35, W_LOOK, 'bk'), (0.50, W_LOOK, 'lin'), (0.80, W_HALF, 'io'), (1.18, W_TALL, 'bk'), (1.55, W_TALL, 'lin'), (2.0, REST0, 'io')])
    return rock(p, t - 1.05, 0.75 * ease('io', (t - 1.05) / 0.15) * (1 - ease('io', (t - 1.50) / 0.35)))


C_STAND = pose(REST0, hip=(0, -0.07, 0), F=(0.07, 0, 0.0, 0, 16, 0), hd=(-10, 0, 0))
C_YAWN = pose(REST0, hip=(0, 0.0, -0.03), hipr=(-4, 0, 0), bod=(-7, 0, 0), puff=1.05, hd=(-7, 0, 5), hs=(0.985, 1.05, 1.0), cr=(-6, 0, 4), F=(0.07, 0, 0.0, 0, 16, 0), R=((1.14, 1.52, 0.14), (0.32, 0.94, 0.0), (0.9, 0.3, 0.2), 'b'), L=STRETCH_L, el=(0.6, -0.8, -0.1))
C_DROP = pose(SIT0, hip=(0, DOWN - 0.010, -0.06), bod=(6, 0, 0), puff=1.03, hd=(-13, 0, 0), cr=(8, 0, 0), cy=(0, -0.05, 0), cs=(1.05, 0.93, 1.05), R=((0.78, 0.66, 0.36), (-0.3, 0.9, 0), (0.5, -0.2, 0.8), 'w'), L=((0.78, 0.66, 0.36), (-0.3, 0.9, 0), (0.5, -0.2, 0.8), 'w'))
C_BUMP = pose(SIT0, hip=(0, DOWN + 0.040, -0.06), bod=(-2, 0, 0), hd=(-6, 0, 0), cr=(-5, 0, 0), cy=(0, 0.04, 0), cs=(0.98, 1.05, 0.98), **KNEE)


def cool(t):
    p = seq(t, [(0, TIRED0, ''), (0.60, C_STAND, 'io'), (0.72, C_STAND, 'lin'), (1.12, C_YAWN, 'io'), (1.62, C_YAWN, 'lin'), (2.12, C_PUT, 'io'), (2.12, C_FREE, ''), (2.62, C_DROP, 'in2'), (2.78, C_BUMP, 'io'), (2.96, C_DROP, 'io'), (3.5, SIT0, 'io')])
    w = ease('io', (t - 1.1) / 0.2) * (1 - ease('io', (t - 1.45) / 0.2))
    return add(p, hd=(0, 0, 2.0 * sin(TAU * 2 * t) * w), cr=(0, 0, 4.0 * sin(TAU * 2 * t - 0.8) * w))


G_IN = pose(SIT0, bod=(-2, 0, 0), hd=(-6, 0, 0), R=((0.24, 0.52, 0.62), (0.3, 0.9, 0.2), (-0.3, 0, 1), 'w'), L=((0.24, 0.52, 0.62), (0.3, 0.9, 0.2), (-0.3, 0, 1), 'w'))
G_OUT = pose(SIT0, hipr=(4, 0, 0), bod=(8, 0, 0), hd=(-18, 0, 0), cr=(4, 0, 0), R=((0.22, 0.42, 0.98), (0.25, 0.95, 0.1), (-0.1, 0, 1), 'w'), L=((0.22, 0.42, 0.98), (0.25, 0.95, 0.1), (-0.1, 0, 1), 'w'))


def give(t):
    return seq(t, [(0, SIT0, ''), (0.38, G_IN, 'io'), (0.80, G_OUT, 'bk'), (1.10, G_OUT, 'lin'), (1.6, SIT0, 'io')])


CLIPS = dict(sleep=(3.0, sleep, True), wake=(2.0, wake, False), idle=(2.4, idle, True), walk=(1.0, walk, True), roots_warn=(1.7, roots_warn, False), roots_hit=(0.7, roots_hit, False), sweep_warn=(1.8, sweep_warn, False), sweep_hit=(0.8, sweep_hit, False),
             vine_warn=(1.6, vine_warn, False), vine_hit=(0.8, vine_hit, False), acorns_warn=(2.0, acorns_warn, False), acorns_hit=(0.8, acorns_hit, False),
             hurt=(0.35, hurt, False), tired=(2.4, tired, True), cool=(3.5, cool, False), sit=(3.0, sit, True), give=(1.6, give, False))

if __name__ == '__main__':                                                      # goals out of reach, per clip
    for name, (secs, fn, loop) in CLIPS.items():
        FAR.clear()
        sample(secs, fn, loop)
        far = {}
        for k, d in FAR:
            far[k] = max(far.get(k, 0), d)
        print(f'{name:11s} out of reach', {k: round(float(v), 3) for k, v in far.items()})
        for t in ((0.12, 0.22) if name.endswith('_hit') else (secs * 0.6,)):
            R, X = solve(fn(t))
            print(f'     {t:.2f} face', np.round(X['head'] + R['head'] @ FACE, 2).tolist(), ' fork', np.round(X['staff'] + R['staff'][:, 1] * (UP + FORK), 2).tolist(), ' staff foot', np.round(X['staff'] - R['staff'][:, 1] * BUTT, 2).tolist(), ' vine end', np.round(X['vine3'], 2).tolist())
