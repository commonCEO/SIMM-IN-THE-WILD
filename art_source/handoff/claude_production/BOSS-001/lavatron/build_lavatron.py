#!/usr/bin/env python3
"""Builds Lavatron: out/lavatron.glb, lavatron_cool.png, lavatron_glow.png. usage: python3 build_lavatron.py [folder, default out]
Shapes and colours are in lava_shape.py, skeleton motion in lava_clips.py, the mesh tools in tools/. Fixed seeds, nothing from outside.
"""
import hashlib
import os
import sys
import time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lava_shape as S
import lava_clips as A
from lava_shape import C, J, F32
from clay import Part

T0 = time.time()
SIZE = 1024


def log(*a):
    print(f'{time.time() - T0:6.1f} s', *a, flush=True)


def keep_out(depth):
    return lambda V: S.f_head(V) > -depth


def make():
    b, hc = S.BC, S.HC
    P = []

    def add(name, f, lo, hi, h, tris, paint, node, bone, mirror=False, **kw):
        p = Part(name, f, lo, hi, h, tris, paint, **kw)
        p.node, p.bone, p.mirror = node, bone, mirror
        P.append(p)
    add('body', S.f_body, b - S.BR - 0.03, b + S.BR + 0.03, 0.0115, 9900, S.p_body, 'lava_body', 'body', texel=0.95)
    add('spikes', S.f_spikes, (0.15, 0.45, -0.75), (0.98, 1.72, 0.62), 0.012, 1600, S.p_spike, 'lava_body', 'body', True, texel=0.55)
    add('neck', S.f_neck, (-0.24, 1.30, -0.24), (0.24, 1.93, 0.26), 0.010, 2400, S.p_neck, 'lava_body', 'neck', loose=True, texel=0.7)
    add('head', S.f_head, hc - 0.38, hc + 0.38, 0.013, 2600, S.p_head, 'lava_head', 'head', loose=True, texel=1.25)

    def limb(name, f, a, c, r, tris, paint, node, bone, h=0.010, texel=0.7):
        lo, hi = np.minimum(a, c) - r, np.maximum(a, c) + r
        add(name, f, lo, hi, h, tris, paint, node, bone, True, loose=True, texel=texel)
    limb('upper_arm', S.f_uarm, J['upper_arm_r'], J['fore_arm_r'], 0.17, 900, S.p_limb, 'lava_body', 'upper_arm_r')
    limb('fore_arm', S.f_farm, J['fore_arm_r'], J['blade_r'], 0.15, 900, S.p_limb, 'lava_body', 'fore_arm_r')
    limb('low_arm', S.f_larm, J['low_arm_r'], J['low_fore_r'], 0.15, 700, S.p_limb, 'lava_body', 'low_arm_r')
    limb('low_fore', S.f_lfor, J['low_fore_r'], J['low_blade_r'], 0.13, 700, S.p_limb, 'lava_body', 'low_fore_r')
    o = J['blade_r']
    add('blade', S.f_ubl, o + [-0.13, -0.25, -0.13], o + [0.76, 0.32, 0.13], 0.0105, 2300, S.p_blade(o, S.S_UP), 'lava_blades', 'blade_r', True, loose=True, texel=0.95)
    o = J['low_blade_r']
    add('low_blade', S.f_lbl, o + [-0.11, -0.19, -0.11], o + [0.56, 0.24, 0.11], 0.0085, 1500, S.p_blade(o, S.S_LOW), 'lava_blades', 'low_blade_r', True, loose=True, texel=0.95)
    limb('thigh', S.f_thigh, J['thigh_r'], J['shin_r'], 0.16, 800, S.p_limb, 'lava_body', 'thigh_r')
    limb('shin', S.f_shin, J['shin_r'], J['foot_r'], 0.14, 800, S.p_limb, 'lava_body', 'shin_r')
    add('foot', S.f_foot, (0.08, -0.02, -0.24), (0.54, 0.26, 0.38), 0.010, 1500, S.p_limb, 'lava_body', 'foot_r', True, loose=True, texel=0.7)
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
    face('mouth_smile', S.f_smile, 1000, S.p_mouth(S.smile2, S.TEETH_S, (0.0, -0.172, 0.062, 0.030)), 0.0045, 2.2)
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
    for p in P[main:]:
        p.ao = np.ones(len(p.V), F32)
    log('shade done')


def neck_weights(V):
    y = V[:, 1]
    k = [('body', 1.38), ('neck1', 1.49), ('neck2', 1.72), ('head', 1.86)]       # each bone is full at its height, soft in between
    W = np.zeros((len(V), 4), F32)
    for i in range(3):
        t = C.step(k[i][1], k[i + 1][1], y)
        m = (y >= k[i][1]) & (y < k[i + 1][1])
        W[m, i], W[m, i + 1] = 1 - t[m], t[m]
    W[y < k[0][1], 0] = 1
    W[y >= k[3][1], 3] = 1
    return np.tile([A.BONES.index(n) for n, _ in k], (len(V), 1)), W


def rig(p, left):
    if p.bone == 'neck':
        return neck_weights(p.V)
    b = p.bone.replace('_r', '_l') if left and p.bone.endswith('_r') else p.bone
    jn, w = np.zeros((len(p.V), 4), int), np.zeros((len(p.V), 4), F32)
    jn[:, 0], w[:, 0] = A.BONES.index(b), 1
    return jn, w


def write(P, images, path):
    g = C.Glb('build_lavatron.py')
    mat = g.material('lavatron', tex=g.image(images[0], 'lavatron_hot'), rough=0.9)
    rig0 = g.node('Lavatron')
    ids = {}
    for b in A.BONES:
        par = A.PARENT[b]
        off = A.REST[b] - (A.REST[par] if par else 0)
        ids[b] = g.node(b, ids[par] if par else rig0, translation=[float(x) for x in off])
    ibm = np.tile(np.eye(4, dtype=F32), (len(A.BONES), 1, 1))
    for i, b in enumerate(A.BONES):
        ibm[i, 3, :3] = -A.REST[b]                                             # columns first, as glTF wants
    g.j['skins'] = [dict(name='lavatron_skin', joints=[ids[b] for b in A.BONES], skeleton=ids['root'], inverseBindMatrices=g.acc(ibm.reshape(-1, 16), 'MAT4', 5126))]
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
    src = C.section(os.path.join(HERE, 'lava_shape.py'), '# ------------------------------------------------ joints', '# ------------------------------------------------ colours')
    src += C.section(os.path.abspath(__file__), 'def make():', 'def neck_weights') + open(os.path.join(HERE, 'tools', 'clay.py')).read()
    if C.cached(src, P, lambda: shape(P, n)):
        log('meshes made anew')
    im = []
    for m in range(3):
        S.MODE[0] = m
        tint = [(0.50, 0.30, 0.26), (0.42, 0.44, 0.52), (0.6, 0.6, 0.6)][m]
        im.append(C.bake(P, SIZE, tint=tint, strength=0.72 if m < 2 else 0.0, fill=(0, 0, 0) if m == 2 else (0.3, 0.2, 0.2)))
    log('colours done')
    png = [C.png_bytes(i) for i in im]
    for i, name in ((0, 'lavatron_hot.png'), (1, 'lavatron_cool.png'), (2, 'lavatron_glow.png')):
        open(os.path.join(out, name), 'wb').write(png[i])
    path = os.path.join(out, 'lavatron.glb')
    count = write(P, png, path)
    log('triangles', sum(count.values()), count)
    for f in ('lavatron.glb', 'lavatron_hot.png', 'lavatron_cool.png', 'lavatron_glow.png'):
        b = open(os.path.join(out, f), 'rb').read()
        log(f, len(b), hashlib.sha256(b).hexdigest())


if __name__ == '__main__':
    main()
