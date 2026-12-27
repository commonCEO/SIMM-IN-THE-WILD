"""Fits the pose of a person to places measured in the painting.

    python3 posefit.py leina bones_idle.json rig.glb [--show]

bones_idle.json: written by clearing.gd (--bones=...) for a layout without extra turns. The marks below are places on the model in its rest pose and
the pixel (2048 x 1270) where the painting shows the same place. The result, one quaternion for every bone, goes to poses.json, which layout.py reads.
The rig, its rest pose and its actions are not touched: these are extra turns of one still picture on top of the idle action.
"""
import json, os, struct, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
HD = np.array([0.60, 0.12, -0.80]) / np.linalg.norm([0.60, 0.12, -0.80])      # Bronkings' hammer in the rest pose, from build_bronkings.py
HA = np.array([0, 1.0, 0]) - HD * HD[1]
HA = HA / np.linalg.norm(HA)
HR, HC = np.stack([HD, HA, np.cross(HA, HD)], 1), np.array([0.3127, 0.7365, 0.0275]) + HD * 0.395
# Leina's feet and head are not free here: after the fit they were turned about their joints (degrees in the rest pose: foot_l 10.5, 21.0, -1.2; foot_r 2.1, 0.3, -6.5;
# head 0, 2.6, 0) until the outline of the boots and of the face met the painting. poses.json holds these turns; a new fit keeps them.
# Simm's head is larger than the painted one and stays as it is, so eyes, mouth and chin count and the tips of the hair hardly do. down: metres by which the
# figure is set lower along the line of sight after the fit, so that the soles meet the ground.
MARKS = dict(
    simm=dict(keep=[], down=0.026, free='hips spine chest head thigh_l shin_l foot_l thigh_r shin_r foot_r upper_arm_l forearm_l upper_arm_r forearm_r'.split(), marks=[
        ('head', (-0.0782, 1.0415, 0.1703), (889.5, 597.2), 5), ('head', (0.0762, 1.0419, 0.1709), (912.5, 593.3), 5), ('head', (0, 0.945, 0.205), (903.5, 614.5), 2),
        ('head', (0, 0.877, 0.156), (901.7, 627.5), 2), ('head', (0.0673, 1.4, 0.0235), (900.9, 531.9), 0.5), ('head', (-0.3034, 1.1743, -0.0858), (836.6, 572.5), 0.3),
        ('head', (0.3045, 1.2026, 0.086), (941.7, 562.2), 0.3), ('head', (-0.24, 1.0, 0.0), (856.1, 603.3), 0.3), ('chest', (-0.0605, 0.7326, 0.1431), (895.8, 656.0), 1),
        ('spine', (-0.0757, 0.42, 0.178), (893.8, 712.5), 1.5), ('spine', (0.0757, 0.42, 0.178), (916.0, 706.6), 1.5), ('spine', (-0.17, 0.42, 0.05), (873.7, 710.9), 1),
        ('upper_arm_l', (-0.17, 0.86, 0.0), (869.8, 629.5), 0.7), ('forearm_l', (-0.2425, 0.4627, 0.02), (851.8, 703.0), 1.5), ('forearm_r', (0.2404, 0.463, 0.02), (933.1, 688.9), 1.5),
        ('hand_l', (-0.236, 0.418, 0.053), (857.4, 712.7), 0.7), ('hand_r', (0.237, 0.419, 0.051), (935.4, 703.9), 0.7), ('shin_l', (-0.1135, 0.225, -0.012), (866.5, 748.4), 2),
        ('shin_r', (0.1135, 0.225, -0.012), (908.7, 740.0), 2), ('thigh_l', (-0.11, 0.33, 0.03), (873.2, 730.9), 1), ('thigh_r', (0.11, 0.33, 0.03), (911.3, 725.3), 1),
        ('foot_l', (-0.1602, 0.0136, 0.1844), (877.1, 799.0), 2.5), ('foot_r', (0.1541, 0.0142, 0.1847), (937.8, 788.8), 2.5), ('foot_r', (0.1615, 0.005, -0.0885), (909.0, 775.3), 2)]),
    leina=dict(keep=['hand_r'], free='hips spine chest thigh_l shin_l thigh_r shin_r upper_arm_l forearm_l hand_l upper_arm_r forearm_r hand_r'.split(), marks=[
        ('head', (-0.0565, 1.2600, 0.1450), (733.6, 203.4), 3), ('head', (0.0565, 1.2600, 0.1450), (756, 200.7), 3), ('head', (0, 1.4350, 0.0000), (735, 160), 1),
        ('chest', (-0.1820, 1.0185, 0), (702.5, 250.5), 1.5), ('chest', (0.1820, 1.0185, 0), (767, 247.5), 1.5), ('chest', (0, 0.9400, 0.1050), (742.5, 262.5), 1),
        ('spine', (0, 0.7750, 0.1050), (745, 300), 1), ('hips', (0, 0.7180, 0.1120), (745.5, 308.5), 1.5), ('hips', (0, 0.5450, 0.0300), (742, 345), 1),
        ('thigh_l', (-0.1065, 0.3704, 0.0100), (718, 372), 1), ('thigh_r', (0.1065, 0.3704, 0.0100), (759, 368), 1), ('shin_l', (-0.1095, 0.2160, 0), (714.5, 405), 1), ('shin_r', (0.1095, 0.2160, 0), (760.5, 401), 1),
        ('upper_arm_l', (-0.2248, 0.8388, 0), (695, 282), 2), ('upper_arm_r', (0.2248, 0.8388, 0), (770.5, 284), 2),
        ('forearm_l', (-0.2248, 0.7081, 0.0150), (686, 305.5), 2), ('hand_l', (-0.2248, 0.6060, 0.0230), (679.7, 326.5), 2),
        ('forearm_r', (0.2248, 0.7081, 0.0150), (790.5, 286), 2), ('hand_r', (0.2248, 0.6060, 0.0230), (806, 283.5), 2)]),
    bronkings=dict(keep=[], free='hips spine chest head thigh_l shin_l foot_l thigh_r shin_r foot_r upper_arm_l forearm_l hand_l upper_arm_r forearm_r hand_r'.split(), marks=[
        ('head', (-0.0685, 1.5636, 0.1515), (1422.3, 436), 3), ('head', (0.0685, 1.5636, 0.1515), (1443.6, 434.8), 3), ('head', (0, 1.5127, 0.1830), (1433.5, 444.5), 2),
        ('head', (-0.0738, 1.6325, 0.1470), (1421.3, 424.7), 2), ('head', (0.0738, 1.6325, 0.1470), (1445.8, 424.5), 2), ('head', (0.0086, 1.4194, 0.1557), (1435.5, 460.5), 2), ('head', (-0.0813, 1.4746, 0.1368), (1420.5, 452), 2), ('head', (0.0984, 1.4746, 0.1330), (1447.3, 450.5), 1.5),
        ('head', (-0.1850, 1.5360, 0.0290), (1396.6, 441.5), 2), ('head', (0.1850, 1.5360, 0.0290), (1455.5, 440.5), 2), ('head', (0, 1.7948, -0.0103), (1426, 397.9), 1.5), ('head', (0, 1.7200, -0.0100), (1424.6, 410), (3, 0.5)),
        ('chest', (-0.2540, 1.2040, 0.0000), (1381, 491), 2.5), ('chest', (0.2540, 1.2040, 0.0000), (1456, 496), 2.5), ('chest', (-0.1390, 1.1700, 0.1800), (1407, 505), 0.7), ('chest', (0.1390, 1.1700, 0.1800), (1453.5, 504), 0.7),
        ('chest', (0, 1.2380, 0.1600), (1433, 495), 1.5), ('spine', (-0.2380, 0.9000, 0.0000), (1387, 555), (1.5, 0.2)), ('spine', (0.2380, 0.9000, 0.0000), (1465, 556), (1.5, 0.2)), ('hips', (0, 0.4600, 0.2350), (1431, 630), 1),
        ('hips', (-0.3050, 0.5600, 0.0200), (1378, 604), (1, 0.2)), ('hips', (0.3050, 0.5600, 0.0200), (1475.5, 602), (1, 0.2)),
        ('shin_l', (-0.1430, 0.3000, 0), (1399.5, 641), 1.2), ('shin_l', (-0.1430, 0.2000, 0), (1400.5, 660), 1.2), ('shin_r', (0.1430, 0.3000, 0), (1455.5, 641), 1.2), ('shin_r', (0.1430, 0.2000, 0), (1457.5, 660), 1.2),
        ('foot_r', (0.2090, 0.0400, 0.2230), (1493, 678), 1.2), ('foot_r', (0.1230, 0.0200, -0.0850), (1448, 676), 1), ('foot_l', (-0.2090, 0.0100, 0.2230), (1411, 694), 1.2),
        ('upper_arm_l', (-0.2900, 1.0800, 0.0030), (1371.5, 512), (1.5, 0.3)), ('upper_arm_l', (-0.3180, 0.9440, 0.0100), (1368, 539), 2), ('forearm_l', (-0.3130, 0.8600, 0.0140), (1364, 562), (2.5, 0.6)), ('hand_l', (-0.3127, 0.7300, 0.0200), (1364, 578), (2, 0.8)),
        ('upper_arm_r', (0.2900, 1.0800, 0.0030), (1459, 510), (1.5, 0.3)), ('upper_arm_r', (0.3180, 0.9440, 0.0100), (1470, 535), 2), ('forearm_r', (0.3130, 0.8600, 0.0140), (1490, 554), 1.5), ('hand_r', (0.3127, 0.7365, 0.0275), (1496, 566), 2)]
        + [('hand_r', tuple(HC + HR @ (np.array(s) * [0.108, 0.248, 0.098])), p, 0.6) for s, p in {(-1, 1, 1): (1512, 507), (-1, 1, -1): (1531.5, 513), (1, 1, -1): (1557, 502), (1, 1, 1): (1540, 491), (-1, -1, 1): (1535, 578.5), (-1, -1, -1): (1551.5, 581), (1, -1, -1): (1577, 565)}.items()]),
)


def rotvec(r):
    a = np.linalg.norm(r)
    if a < 1e-9:
        return np.eye(3)
    k = np.asarray(r) / a
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


def quat_of(m):
    w = np.sqrt(max(0, 1 + np.trace(m))) / 2
    v = [np.copysign(np.sqrt(max(0, 1 + 2 * m[i, i] - np.trace(m))) / 2, m[(i + 2) % 3, (i + 1) % 3] - m[(i + 1) % 3, (i + 2) % 3]) for i in range(3)]
    return [round(float(q), 5) for q in (*v, w)]


def from_turn(t):
    if len(t) == 5:
        x, y, z, w = np.array(t[1:]) / np.linalg.norm(t[1:])
        return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
    a, b, c = np.radians(t[1:])
    X = rotvec([a, 0, 0]); Y = rotvec([0, b, 0]); Z = rotvec([0, 0, c])
    return Y @ X @ Z


def rig(path):
    d = open(path, 'rb').read()
    n = struct.unpack('<I', d[12:16])[0]
    j = json.loads(d[20:20 + n])
    par = {c: i for i, q in enumerate(j['nodes']) for c in q.get('children', [])}

    def loc(q):
        m = np.eye(4)
        if 'matrix' in q:
            return np.array(q['matrix'], float).reshape(4, 4).T
        x, y, z, w = q.get('rotation', [0, 0, 0, 1])
        m[:3, :3] = from_turn(['', x, y, z, w]) * np.array(q.get('scale', [1, 1, 1]))
        m[:3, 3] = q.get('translation', [0, 0, 0])
        return m

    def world(i):
        m = loc(j['nodes'][i])
        return world(par[i]) @ m if i in par and i in joints else m
    joints = set(j['skins'][0]['joints'])
    order, out = [], {}
    for i in j['skins'][0]['joints']:
        p = par.get(i)
        out[j['nodes'][i]['name']] = (world(i)[:3, 3], j['nodes'][p]['name'] if p in joints else None)
    while len(order) < len(out):
        order += [k for k, (o, p) in out.items() if k not in order and (p is None or p in order)]
    return order, out


def main(who, idle, glb, show):
    J = json.load(open(HERE + '/../layout.json'))
    item = [i for i in J['items'] if i['asset'] == who][0]
    c = J['camera']
    a = np.radians(c['pitch'])
    C, X, Y, Z, f = np.array(c['pos']), np.array([1, 0, 0.0]), np.array([0, np.cos(a), -np.sin(a)]), np.array([0, np.sin(a), np.cos(a)]), 635 / np.tan(np.radians(c['fov']) / 2)
    B = json.load(open(idle))
    B = B[[k for k in B if who in k.lower()][0]]
    m4 = lambda v: np.vstack([np.array(v).reshape(3, 4), [0, 0, 0, 1]])
    W = m4(B['_place'])
    Wi = np.linalg.inv(W)
    order, bones = rig(glb)
    S = {k: Wi @ m4(B[k]) for k in order}                                       # skinning of the idle pose in the skeleton's space
    spec = MARKS[who]
    now = {t[0]: from_turn(t) for t in item['turn']}
    free = spec['free']

    def pose(v):
        """Skinning matrices for extra turns v (rotation vectors on top of the present turns) and a step on the ground."""
        D, T = {}, {}
        for k in order:
            o, p = bones[k]
            Dp = D[p] if p else np.eye(4)
            r = now.get(k, np.eye(3))
            if k in free:
                i = free.index(k)
                r = rotvec(v[3 * i:3 * i + 3]) @ r
            if k in HAND:                                                       # the hands keep their direction, because the things in them hang straight
                r = HAND[k] @ Dp[:3, :3].T
            T[k] = r
            q = (Dp @ S[k] @ np.append(o, 1))[:3]
            E = np.eye(4)
            E[:3, :3] = r
            E[:3, 3] = q - r @ q
            D[k] = E @ Dp
        step = np.eye(4)
        step[[0, 2], 3] = v[-2:]
        return {k: step @ W @ D[k] @ S[k] for k in order}, T, D
    HAND = {}
    v0 = np.zeros(3 * len(free) + 2)
    _, _, D0 = pose(v0)
    HAND.update({k: D0[k][:3, :3] for k in spec.get('keep', ['hand_l', 'hand_r'])})
    mk = spec['marks']
    aim, w = np.array([m[2] for m in mk], float), np.array([np.broadcast_to(m[3], 2) for m in mk], float)      # one weight, or one across and one up and down (an outline counts only across)

    def shot(v):
        M, _, _ = pose(v)
        q = np.array([(M[b] @ np.append(p, 1))[:3] for b, p, *_ in mk]) - C
        z = -(q @ Z)
        return np.stack([1024 + f * (q @ X) / z, 635 - f * (q @ Y) / z], 1)
    stiff = np.concatenate([[3.2, 1.6, 0.6] if k in ('hips', 'spine', 'chest') else [2.6, 0.7, 0.7] if k[:5] in ('thigh', 'shin_', 'foot_') else [0.7, 0.7, 0.7] if k != 'hand_r' else [0.35, 0.35, 0.35] for k in free]) * 57.3 / 10      # degrees cost as much as pixels, bending the legs costs more
    res = lambda v: np.concatenate([((shot(v) - aim) * w).ravel(), v[:-2] * stiff, v[-2:] * 4])
    v, lam = v0, 1e-2
    r = res(v)
    for _ in range(60):
        A = np.stack([(res(v + 1e-5 * e) - r) / 1e-5 for e in np.eye(len(v))], 1)
        d = np.linalg.solve(A.T @ A + lam * np.eye(len(v)), -A.T @ r)
        n = res(v + d)
        if n @ n < r @ r:
            done = r @ r - n @ n < 1e-6
            v, r, lam = v + d, n, lam / 3
            if done:
                break
        else:
            lam *= 5
    a, b = shot(v0), shot(v)
    print(f'{who}: mean distance of {len(mk)} marks {np.linalg.norm(a - aim, axis=1).mean():.1f} px before, {np.linalg.norm(b - aim, axis=1).mean():.1f} px after; step on the ground {v[-2:].round(3).tolist()} m')
    for m, p, q in zip(mk, a, b):
        print(f'   {m[0]:12s} {str(tuple(np.round(m[1], 3).tolist())):28s} painted {str(m[2]):13s} before {(p - m[2]).round(1)}  after {(q - m[2]).round(1)}')
    _, T, _ = pose(v)
    turns = [[k] + quat_of(T[k]) for k in order if np.degrees(np.arccos(np.clip((np.trace(T[k]) - 1) / 2, -1, 1))) > 0.3]
    for k in free:
        i = free.index(k)
        print(f'   {k:12s} extra turn {np.degrees(v[3 * i:3 * i + 3]).round(1).tolist()}')
    if not show:
        P = HERE + '/poses.json'
        J = json.load(open(P)) if os.path.exists(P) else {}
        at = np.array(item['pos'], float) + [v[-2], 0, v[-1]]
        at = at + (at - C) * spec.get('down', 0) / (C - at)[1]
        J[who] = dict(pos=[round(float(q), 4) for q in at], turn=turns)
        open(P, 'w').write('{\n' + ',\n'.join(f'"{k}": {{"pos": {json.dumps(q["pos"])}, "turn": [\n  ' + ',\n  '.join(json.dumps(t) for t in q['turn']) + ']}' for k, q in J.items()) + '\n}\n')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], '--show' in sys.argv)
