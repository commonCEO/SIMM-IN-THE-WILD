#!/usr/bin/env python3
"""Builds the tree boss: out/tree.glb, tree_hot.png, tree_cool.png, tree_glow.png. usage: python3 build_tree.py [folder, default out]
Shapes and colours are in tree_shape.py, skeleton and motion in tree_clips.py, the mesh tools in tools/. Fixed seeds, nothing from outside.
"""
import hashlib
import os
import sys
import time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tree_shape as S
import tree_clips as A
from tree_shape import C, J, F32
from clay import Part

T0 = time.time()
SIZE = 1024
RIGHT, BOTH, LEFT = (False,), (False, True), (True,)


def log(*a):
    print(f'{time.time() - T0:6.1f} s', *a, flush=True)


def keep_out(depth):
    return lambda V: S.f_trunk0(V) > -depth


def spots():
    """Where the small things sit: bone (or place along the vine), rotation, place, size."""
    r = np.random.RandomState(9)
    on = dict(leaf=[], autumn=[], acorn=[], pink=[], white=[])
    for spec, ts in ((S.VINE, (0.10, 0.26, 0.42, 0.58, 0.75, 0.90)), (S.VLOW, (0.12, 0.45, 0.80))):
        for i, t in enumerate(ts):
            p = S.helix(t, *spec)
            o = p - S.G0
            o[1] = 0
            o = S.unit(o)
            side = np.cross(o, [0, 1, 0]) * (1 if i % 2 else -1)
            on['leaf'].append((('vine', t) if spec is S.VINE else 'staff', S.grow(o + 0.55 * side + [0, 0.20, 0], [0, 1, 0.15]), p + o * 0.012, r.uniform(0.80, 1.0)))
    p = S.helix(1.0, *S.VINE)                                                    # two leaves at the end, like the tail of a fish
    for s in (-1, 1):
        o = S.unit((p - S.G0) * [1, 0, 1])
        on['leaf'].append((('vine', 1.0), S.grow(o * 0.75 + s * np.cross(o, [0, 1, 0]) + [0, -0.5, 0], o + [0, 0.6, 0]), p, 0.95))
    e = J['fore_arm_r']
    on['leaf'] += [('fore_arm_r', S.grow([0.15, 0.85, 0.50], [-0.4, -0.2, 0.9]), e + [-0.010, 0.060, 0.030], 1.0), ('fore_arm_r', S.grow([-0.55, 0.80, 0.15], [-0.6, 0.5, 0.6]), e + [-0.020, 0.062, 0.010], 0.85),
                   ('fore_arm_l', S.grow([-0.15, 0.85, 0.50], [0.4, -0.2, 0.9]), e * A.FLIP + [0.010, 0.060, 0.030], 1.0), ('fore_arm_l', S.grow([0.55, 0.80, 0.15], [0.6, 0.5, 0.6]), e * A.FLIP + [0.020, 0.062, 0.010], 0.85)]
    f = S.G0 + [0, S.UP, 0]
    on['leaf'].append(('staff', S.grow([0.75, 0.55, 0.25], [-0.3, 0.8, 0.4]), f + [0.200, 0.300, 0.040], 0.80))
    for az, el, up in ((-30, 26, 0.7), (56, 34, 0.8), (-112, 10, 0.6)):
        p, n = S.on_crown(az, el, 0.004)
        x = np.cross(n, [0, 1, 0])
        on['autumn'].append(('crown', S.grow(n * 0.22 + S.unit(x) * 0.55 + [0, -0.75, 0], n + [0, 0.15 * up, 0]), p, 1.30))
    for az, el in ((36, 2), (-58, 8), (128, -2), (-150, 6)):
        p, n = S.on_crown(az, el, 0.004)
        on['acorn'].append(('crown', S.grow(n * 0.42 + [0, -1, 0], n), p, 1.05))
    for i, (p, n) in enumerate(S.scatter(26, 40, -0.004)):
        on['pink' if i % 5 < 3 else 'white'].append(('crown', S.frame(n + [0, 0.12, 0], (0.2, 1, 0.1)), p, r.uniform(0.88, 1.16)))
    for t, k in ((0.18, 'white'), (0.66, 'pink')):
        p = S.helix(t, *S.VINE)
        o = S.unit((p - S.G0) * [1, 0, 1])
        on[k].append((('vine', t), S.frame(o + [0, 0.3, 0]), p + o * 0.014, 0.62))
    return on


def make():
    J = S.J
    P = []

    def add(name, f, lo, hi, h, tris, paint, node, bone, sides=RIGHT, copies=None, **kw):
        p = Part(name, f, lo, hi, h, tris, paint, **kw)
        p.node, p.bone, p.sides, p.copies = node, bone, sides, copies
        P.append(p)
    add('trunk', S.f_trunk, (-0.47, 0.72, -0.46), (0.47, 2.10, 0.50), 0.0115, 6600, S.p_trunk, 'tree_body', 'trunk', loose=True, texel=1.05)
    add('crown', S.f_crown, (-0.92, 1.82, -0.80), (0.92, 2.98, 0.60), 0.0125, 13400, S.p_crown, 'tree_crown', 'crown', loose=True, texel=0.60)

    def limb(name, f, a, c, r, tris, paint, bone, h=0.010, texel=0.7, sides=BOTH):
        lo, hi = np.minimum(a, c) - r, np.maximum(a, c) + r
        add(name, f, lo, hi, h, tris, paint, 'tree_body', bone, sides, loose=True, texel=texel)
    limb('upper_arm', S.f_uarm, J['upper_arm_r'], J['fore_arm_r'], 0.17, 900, S.p_arm(S.UA, 41), 'upper_arm_r')
    limb('fore_arm', S.f_farm, J['fore_arm_r'], J['hand_r'], 0.17, 950, S.p_arm(S.FA, 44), 'fore_arm_r')
    limb('fist', S.f_fist, J['hand_r'], J['staff'], 0.17, 1200, S.p_hand, 'hand_r', 0.0075, 0.75, RIGHT)
    add('open', S.f_open, J['hand_r'] - [0.10, 0.21, 0.12], J['hand_r'] + [0.33, 0.24, 0.16], 0.0075, 1000, S.p_hand, 'tree_body', 'hand_r', LEFT, loose=True, texel=0.75)
    limb('thigh', S.f_thigh, J['thigh_r'], J['shin_r'], 0.17, 620, S.p_leg, 'thigh_r')
    limb('shin', S.f_shin, J['shin_r'], J['foot_r'], 0.15, 700, S.p_leg, 'shin_r')
    add('foot', S.f_foot, (0.02, -0.02, -0.24), (0.56, 0.32, 0.34), 0.0100, 1550, S.p_foot, 'tree_body', 'foot_r', BOTH, loose=True, texel=0.75)
    g = J['staff']
    add('staff', S.f_staff, g - [0.24, S.BUTT + 0.02, 0.12], g + [0.27, S.UP + S.FORK + 0.06, 0.14], 0.0085, 1900, S.p_staff, 'tree_staff', 'staff', loose=True, texel=0.7)
    add('vine', S.f_vine, g + [-0.12, S.VTOP - S.VLEN - 0.05, -0.12], g + [0.12, S.VTOP + 0.05, 0.12], 0.0060, 1900, S.p_vine, 'tree_staff', 'vine', loose=True, texel=0.7)
    add('vine_low', S.f_vlow, g + [-0.12, S.VLOW[0] - S.VLOW[1] - 0.05, -0.12], g + [0.12, S.VLOW[0] + 0.05, 0.12], 0.0060, 1100, S.p_vine, 'tree_staff', 'staff', loose=True, texel=0.6)
    on = spots()

    def small(name, f, lo, hi, tris, paint, node, key, texel=0.9):
        add(name, f, lo, hi, 0.0042, tris, paint, node, None, copies=on[key], loose=True, texel=texel)
    small('leaf', S.f_leaf, (-0.06, -0.04, -0.03), (0.06, 0.05, 0.15), 90, S.p_green, 'tree_staff', 'leaf')
    small('autumn', S.f_leaf, (-0.06, -0.04, -0.03), (0.06, 0.05, 0.15), 130, S.p_autumn, 'tree_crown', 'autumn', 1.3)
    small('acorn', S.f_acorn, (-0.07, -0.07, -0.05), (0.07, 0.07, 0.14), 190, S.p_acorn, 'tree_crown', 'acorn')
    small('flower_pink', S.f_flower, (-0.10, -0.10, -0.02), (0.10, 0.10, 0.06), 104, S.p_pink, 'blossoms', 'pink')
    small('flower_white', S.f_flower, (-0.10, -0.10, -0.02), (0.10, 0.10, 0.06), 104, S.p_white, 'blossoms', 'white')
    main = len(P)
    lo, hi = np.array([-0.37, S.FY - 0.32, 0.10]), np.array([0.37, S.FY + 0.36, 0.50])

    def face(name, f, tris, paint, h=0.006, texel=2.0):
        add(name, f, lo, hi, h, tris, paint, name, 'head', loose=True, texel=texel, keep=keep_out(0.007))
    face('eyes_open', S.f_eyes, 900, S.p_eyes, 0.007, 2.2)
    face('eyes_closed', S.f_closed, 640, S.p_line, 0.0050, 0.8)
    face('brows_grumpy', S.f_brow_g, 800, S.p_brow, 0.006, 1.0)
    face('brows_soft', S.f_brow_s, 800, S.p_brow, 0.006, 1.0)
    face('mouth_jagged', S.f_jag, 1400, S.p_mouth(S.jag2, S.TEETH_J, (0.0, S.M_V - 0.074, 0.050, 0.024)), 0.0047, 1.9)
    face('mouth_round', S.f_round, 640, S.p_round, 0.0047, 1.8)
    face('mouth_smile', S.f_smile, 1000, S.p_mouth(S.smile2, S.TEETH_S, (0.0, S.S_V - 0.088, 0.066, 0.034)), 0.0047, 1.9)
    return P, main


def shape(P, main):
    C.build(P, atlas=SIZE, hide_depth=0.012, margin=0.0032, clean=True, log=log)
    log('meshes done')
    still = [p for p in P[:main] if p.copies is None and p.name not in ('vine', 'vine_low')]
    u = C.union(still)

    def F(Q):
        M = Q.copy()
        M[:, 0] *= -1
        return np.minimum(u(Q), u(M))
    C.shade(still, F, workers=2, reach=0.16, n=14, steps=4)
    for p in P:
        if p not in still:                                                       # the face, the vine and the small things have no baked shade
            p.ao = np.ones(len(p.V), F32)
    log('shade done')


def two(V, a, b, y0, y1):
    """Soft change from bone a (below y0) to bone b (above y1)."""
    t = C.step(y0, y1, V[:, 1])
    W = np.zeros((len(V), 4), F32)
    W[:, 0], W[:, 1] = 1 - t, t
    return np.tile([A.BONES.index(a), A.BONES.index(b), 0, 0], (len(V), 1)), W


def along_vine(t):
    """Along the vine, not by height: so a turn of the vine moves as a whole and stays round when it shoots out."""
    s = np.interp(t, S.VT, (0, 1, 2))
    W = np.stack([np.clip(1 - np.abs(s - i), 0, 1) for i in range(3)] + [np.zeros_like(s)], 1).astype(F32)
    return np.tile([A.BONES.index(n) for n in ('vine1', 'vine2', 'vine3')] + [0], (len(s), 1)), W / W.sum(1, keepdims=True)


def rig(p, left, bone=None, n=None):
    if bone is None:
        if p.bone == 'trunk':
            return two(p.V, 'body', 'head', 1.00, 1.29)
        if p.bone == 'vine':
            return along_vine(S.coil(p.V, *S.VINE)[1])
        bone = p.bone.replace('_r', '_l') if left and p.bone.endswith('_r') else p.bone
    n = n or len(p.V)
    if isinstance(bone, tuple):
        return along_vine(np.full(n, bone[1]))
    jn, w = np.zeros((n, 4), int), np.zeros((n, 4), F32)
    jn[:, 0], w[:, 0] = A.BONES.index(bone), 1
    return jn, w


def write(P, images, path):
    g = C.Glb('build_tree.py')
    mat = g.material('tree', tex=g.image(images[0], 'tree_hot'), rough=0.9)
    rig0 = g.node('Tree')
    ids = {}
    for b in A.BONES:
        par = A.PARENT[b]
        off = A.REST[b] - (A.REST[par] if par else 0)
        ids[b] = g.node(b, ids[par] if par else rig0, translation=[float(x) for x in off])
    ibm = np.tile(np.eye(4, dtype=F32), (len(A.BONES), 1, 1))
    for i, b in enumerate(A.BONES):
        ibm[i, 3, :3] = -A.REST[b]                                             # columns first, as glTF wants
    g.j['skins'] = [dict(name='tree_skin', joints=[ids[b] for b in A.BONES], skeleton=ids['root'], inverseBindMatrices=g.acc(ibm.reshape(-1, 16), 'MAT4', 5126))]
    nodes, count = [], {}
    for p in P:
        if p.node not in nodes:
            nodes.append(p.node)
    for n in nodes:
        V, N, T, U, JN, W, o = [], [], [], [], [], [], 0
        for p in P:
            if p.node != n:
                continue
            for bone, R, at, size in p.copies or ():
                a, w = rig(p, False, bone, len(p.V))
                V.append((p.V * size @ np.asarray(R).T + at).astype(F32)), N.append((p.N @ np.asarray(R).T).astype(F32)), T.append(p.T + o), U.append(p.UV.reshape(-1, 2)), JN.append(a), W.append(w)
                o += len(p.V)
            for left in p.sides if p.copies is None else ():
                s = np.array([-1, 1, 1], F32) if left else np.ones(3, F32)
                t, uv = p.T, p.UV.reshape(-1, 3, 2)
                if left:
                    t, uv = t[:, ::-1], uv[:, ::-1]
                a, w = rig(p, left)
                V.append(p.V * s), N.append(p.N * s), T.append(t + o), U.append(uv.reshape(-1, 2)), JN.append(a), W.append(w)
                o += len(p.V)
        V, N, T, U, JN, W = [np.concatenate(x) for x in (V, N, T, U, JN, W)]
        g.node(n, rig0, mesh=g.mesh(n, [g.prim(V, N, T, mat, uv=U, joints=JN, weights=W)]), skin=0)
        count[n] = len(T)
    g.j['animations'] = []
    for name, (secs, fn, loop) in A.CLIPS.items():
        t, rot, pos, scl = A.sample(secs, fn, loop)
        ti = g.acc(t.astype(F32), 'SCALAR', 5126, bounds=True)
        an = dict(name=name, samplers=[], channels=[])

        def track(b, path, val, typ):
            an['samplers'].append(dict(input=ti, output=g.acc(val.astype(F32), typ, 5126), interpolation='LINEAR'))
            an['channels'].append(dict(sampler=len(an['samplers']) - 1, target=dict(node=ids[b], path=path)))
        for i, b in enumerate(A.BONES):
            if b != 'root':
                track(b, 'rotation', rot[:, i], 'VEC4')
        for b, v in pos.items():
            track(b, 'translation', v, 'VEC3')
        for b, v in scl.items():
            track(b, 'scale', v, 'VEC3')
        g.j['animations'].append(an)
    g.save(path)
    return count


def main():
    out = os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else 'out')
    os.makedirs(out, exist_ok=True)
    P, n = make()
    src = C.section(os.path.join(HERE, 'tree_shape.py'), '# ------------------------------------------------ joints', '# ------------------------------------------------ colours')
    src += C.section(os.path.abspath(__file__), 'def make():', 'def two(') + open(os.path.join(HERE, 'tools', 'clay.py')).read()
    if C.cached(src, P, lambda: shape(P, n)):
        log('meshes made anew')
    im = []
    for m in range(3):
        S.MODE[0] = m
        tint = [(0.42, 0.28, 0.24), (0.66, 0.48, 0.36), (0.6, 0.6, 0.6)][m]
        im.append(C.bake(P, SIZE, tint=tint, strength=0.72 if m < 2 else 0.0, fill=(0, 0, 0) if m == 2 else (0.3, 0.25, 0.12)))
    log('colours done')
    png = [C.png_bytes(i) for i in im]
    for i, name in ((0, 'tree_hot.png'), (1, 'tree_cool.png'), (2, 'tree_glow.png')):
        open(os.path.join(out, name), 'wb').write(png[i])
    path = os.path.join(out, 'tree.glb')
    count = write(P, png, path)
    log('triangles', sum(count.values()), count)
    for f in ('tree.glb', 'tree_cool.png', 'tree_glow.png', 'tree_hot.png'):
        b = open(os.path.join(out, f), 'rb').read()
        log(f, len(b), hashlib.sha256(b).hexdigest())


if __name__ == '__main__':
    main()
