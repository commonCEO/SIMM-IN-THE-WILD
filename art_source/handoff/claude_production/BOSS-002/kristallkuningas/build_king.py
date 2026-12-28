#!/usr/bin/env python3
"""Builds Kristallkuningas: out/king.glb, king_cool.png, king_glow.png. usage: python3 build_king.py [folder, default out]
Shapes and colours are in king_shape.py, skeleton motion in king_clips.py, the mesh tools in tools/. Fixed seeds, nothing from outside.
"""
import hashlib
import os
import sys
import time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import king_shape as S
import king_clips as A
from king_shape import C, J, F32
from clay import Part

T0 = time.time()
SIZE = 1024


def log(*a):
    print(f'{time.time() - T0:6.1f} s', *a, flush=True)


def keep_out(depth):
    return lambda V: S.f_head(V) > -depth


def make():
    J, hc = S.J, S.HC
    P = []

    def add(name, f, lo, hi, h, tris, paint, node, bone, mirror=False, **kw):
        p = Part(name, f, lo, hi, h, tris, paint, **kw)
        p.node, p.bone, p.mirror = node, bone, mirror
        P.append(p)
    add('body', S.f_body, (-0.78, 0.86, -0.45), (0.78, 1.70, 0.45), 0.0115, 5200, S.p_body, 'king_body', 'body', texel=0.80)
    add('crystals', S.f_side, (0.18, 1.00, -0.72), (0.98, 2.06, 0.36), 0.0095, 3000, S.p_side, 'king_crystals', 'body', True, texel=0.80)
    add('crystals_mid', S.f_mid, (-0.17, 1.10, -0.76), (0.17, 2.02, 0.10), 0.0095, 1000, S.p_mid, 'king_crystals', 'body', texel=0.80)
    add('neck', S.f_neck, (-0.24, 1.54, -0.24), (0.24, 2.17, 0.26), 0.010, 2600, S.p_neck, 'king_body', 'neck', loose=True, texel=0.7)
    add('head', S.f_head, hc - 0.36, hc + 0.36, 0.0125, 2600, S.p_head, 'king_head', 'head', loose=True, texel=1.25)

    def limb(name, f, a, c, r, tris, paint, bone, h=0.010, texel=0.7):
        lo, hi = np.minimum(a, c) - r, np.maximum(a, c) + r
        add(name, f, lo, hi, h, tris, paint, 'king_body', bone, True, loose=True, texel=texel)
    limb('upper_arm', S.f_uarm, J['upper_arm_r'], J['fore_arm_r'], 0.15, 760, S.p_limb, 'upper_arm_r')
    limb('fore_arm', S.f_farm, J['fore_arm_r'], J['hand_r'], 0.13, 760, S.p_limb, 'fore_arm_r')
    limb('hand', S.f_hand, J['hand_r'], J['staff'], 0.17, 1300, S.p_limb, 'hand_r', 0.0075, 0.8)
    limb('thigh', S.f_thigh, J['thigh_r'], J['shin_r'], 0.16, 860, S.p_limb, 'thigh_r')
    limb('shin', S.f_shin, J['shin_r'], J['foot_r'], 0.14, 860, S.p_limb, 'shin_r')
    add('foot', S.f_foot, (0.10, -0.02, -0.22), (0.62, 0.28, 0.44), 0.0095, 1700, S.p_foot, 'king_body', 'foot_r', True, loose=True, texel=0.75)
    g, q, c = J['staff'], J['spring1'], J['crystal']
    add('staff', S.f_staff, g - [0.15, S.BUTT + 0.02, 0.15], g + [0.15, S.UP + 0.04, 0.15], 0.0085, 1900, S.p_staff, 'king_staff', 'staff', loose=True, texel=0.7)
    add('spring', S.f_spring, q - [0.13, 0.03, 0.13], q + [0.13, S.COIL + 0.03, 0.13], 0.0062, 3000, S.p_wire, 'king_staff', 'spring', loose=True, texel=0.8)
    add('cup', S.f_cup, c - [0.16, 0.04, 0.16], c + [0.16, 0.13, 0.16], 0.0085, 560, S.p_cup, 'king_staff', 'crystal', loose=True, texel=0.6)
    add('gem', S.f_gem, c - [0.28, 0.03, 0.28], c + [0.28, S.CL + 0.06, 0.28], 0.0105, 1000, S.p_gem, 'king_staff', 'crystal', loose=True, texel=0.9)
    main = len(P)
    lo, hi = hc + [-0.30, -0.30, 0.05], hc + [0.30, 0.34, 0.42]

    def face(name, f, tris, paint, h=0.006, texel=2.0):
        add(name, f, lo, hi, h, tris, paint, name, 'head', loose=True, texel=texel, keep=keep_out(0.007))
    face('eyes_open', S.f_eyes, 900, S.p_eyes, 0.007, 2.6)
    face('eyes_closed', S.f_closed, 700, S.p_line, 0.0048, 1.0)
    face('brows_grumpy', S.f_brow_g, 700, S.p_brow, 0.006, 1.2)
    face('brows_soft', S.f_brow_s, 700, S.p_brow, 0.006, 1.2)
    face('mouth_jagged', S.f_jag, 1500, S.p_mouth(S.jag2, S.TEETH_J), 0.0045, 2.2)
    face('mouth_round', S.f_round, 700, S.p_round, 0.0045, 2.0)
    face('mouth_smile', S.f_smile, 1000, S.p_mouth(S.smile2, S.TEETH_S, (0.0, -0.170, 0.058, 0.030)), 0.0045, 2.2)
    return P, main


def shape(P, main):
    C.build(P, atlas=SIZE, hide_depth=0.012, margin=0.0035, clean=True, log=log)
    log('meshes done')
    u = C.union(P[:main])

    def F(Q):
        M = Q.copy()
        M[:, 0] *= -1
        return np.minimum(u(Q), u(M))
    C.shade(P[:main], F, workers=2, reach=0.16, n=14, steps=4)
    for p in P:
        if p in P[main:] or p.name == 'spring':                                  # the spring moves too much for a baked shade
            p.ao = np.ones(len(p.V), F32)
    log('shade done')


def neck_weights(V):
    y = V[:, 1]
    k = [('body', 1.61), ('neck1', 1.72), ('neck2', 1.96), ('head', 2.12)]       # each bone is full at its height, soft in between
    W = np.zeros((len(V), 4), F32)
    for i in range(3):
        t = C.step(k[i][1], k[i + 1][1], y)
        m = (y >= k[i][1]) & (y < k[i + 1][1])
        W[m, i], W[m, i + 1] = 1 - t[m], t[m]
    W[y < k[0][1], 0] = 1
    W[y >= k[3][1], 3] = 1
    return np.tile([A.BONES.index(n) for n, _ in k], (len(V), 1)), W


def spring_weights(V):
    """Along the wire, not by height: so a turn of the wire moves as a whole and stays round when the spring is pulled out to four times its length."""
    t = np.clip((S.coil(V)[1] - 0.10) / 0.80, 0, 1) * 3                          # the first and the last piece of the wire stay on their plates
    W = np.stack([np.clip(1 - np.abs(t - i), 0, 1) for i in range(4)], 1).astype(F32)
    return np.tile([A.BONES.index(n) for n in ('spring1', 'spring2', 'spring3', 'crystal')], (len(V), 1)), W / W.sum(1, keepdims=True)


def rig(p, left):
    if p.bone == 'neck':
        return neck_weights(p.V)
    if p.bone == 'spring':
        return spring_weights(p.V)
    b = p.bone.replace('_r', '_l') if left and p.bone.endswith('_r') else p.bone
    jn, w = np.zeros((len(p.V), 4), int), np.zeros((len(p.V), 4), F32)
    jn[:, 0], w[:, 0] = A.BONES.index(b), 1
    return jn, w


def write(P, images, path):
    g = C.Glb('build_king.py')
    mat = g.material('king', tex=g.image(images[0], 'king_hot'), rough=0.9)
    rig0 = g.node('Kristallkuningas')
    ids = {}
    for b in A.BONES:
        par = A.PARENT[b]
        off = A.REST[b] - (A.REST[par] if par else 0)
        ids[b] = g.node(b, ids[par] if par else rig0, translation=[float(x) for x in off])
    ibm = np.tile(np.eye(4, dtype=F32), (len(A.BONES), 1, 1))
    for i, b in enumerate(A.BONES):
        ibm[i, 3, :3] = -A.REST[b]                                             # columns first, as glTF wants
    g.j['skins'] = [dict(name='king_skin', joints=[ids[b] for b in A.BONES], skeleton=ids['root'], inverseBindMatrices=g.acc(ibm.reshape(-1, 16), 'MAT4', 5126))]
    nodes, count = [], {}
    for p in P:
        if p.node not in nodes:
            nodes.append(p.node)
    for n in nodes:
        V, N, T, U, JN, W, o = [], [], [], [], [], [], 0
        for p in P:
            if p.node != n:
                continue
            for left in ((False, True) if p.mirror else (False,)):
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
    src = C.section(os.path.join(HERE, 'king_shape.py'), '# ------------------------------------------------ joints', '# ------------------------------------------------ colours')
    src += C.section(os.path.abspath(__file__), 'def make():', 'def neck_weights') + open(os.path.join(HERE, 'tools', 'clay.py')).read()
    if C.cached(src, P, lambda: shape(P, n)):
        log('meshes made anew')
    im = []
    for m in range(3):
        S.MODE[0] = m
        tint = [(0.34, 0.30, 0.52), (0.58, 0.52, 0.80), (0.6, 0.6, 0.6)][m]
        im.append(C.bake(P, SIZE, tint=tint, strength=0.72 if m < 2 else 0.0, fill=(0, 0, 0) if m == 2 else (0.2, 0.2, 0.35)))
    log('colours done')
    png = [C.png_bytes(i) for i in im]
    for i, name in ((0, 'king_hot.png'), (1, 'king_cool.png'), (2, 'king_glow.png')):
        open(os.path.join(out, name), 'wb').write(png[i])
    path = os.path.join(out, 'king.glb')
    count = write(P, png, path)
    log('triangles', sum(count.values()), count)
    for f in ('king.glb', 'king_hot.png', 'king_cool.png', 'king_glow.png'):
        b = open(os.path.join(out, f), 'rb').read()
        log(f, len(b), hashlib.sha256(b).hexdigest())


if __name__ == '__main__':
    main()
