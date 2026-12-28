#!/usr/bin/env python3
"""A quick look at the poses without Godot: dots on the model, thrown on a small picture. usage: python3 peek.py out.png clip:time[:yaw[:cool]] ...  or strips clip ..."""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw
import check as K
import tree_clips as A
import sheets as H
HERE = os.path.dirname(os.path.abspath(__file__))
RS = np.random.RandomState(1)
SZ = int(os.environ.get('SZ', 230))
pics = [np.asarray(Image.open(os.path.join(H.OUT, f'tree_{n}.png')).convert('RGB'), np.float32) / 255 for n in ('hot', 'cool')]
D = {}
for n, (V, J, w, T, UV, N) in K.mesh.items():
    a = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1) / 2
    m = int(a.sum() * 26000)
    t = RS.choice(len(T), m, p=a / a.sum())
    r = np.sqrt(RS.rand(m))
    s = RS.rand(m)
    D[n] = (T[t], np.stack([1 - r, r * (1 - s), r * s], 1).astype(np.float32), UV, N)


def picture(clip, t, yaw=0, cool=0, high=4.6, aim=(0.1, 1.35, 0.1)):
    f = H.FACES.get(clip, (H.W, H.SOFT, H.R_ if clip.endswith('_warn') else H.J_))
    if yaw is None:
        yaw = 0
    R, X = A.solve(A.CLIPS[clip][1](t))
    Y = A.E(0, float(A.CLIPS[clip][1](t)['spin']) + yaw, 0)
    W = np.zeros((len(K.jo), 4, 4))
    p = A.CLIPS[clip][1](t)
    for i, b in enumerate(K.bone):
        W[i, 3, 3] = 1
        W[i, :3, :3] = Y @ (R[b] * (p['cs'] if b == 'crown' else 1.0))
        W[i, :3, 3] = Y @ X[b]
    pc = np.radians(39.8)
    up, fw = np.array([0, np.cos(pc), -np.sin(pc)]), np.array([0, np.sin(pc), np.cos(pc)])
    im, zb = np.tile(np.array([0.50, 0.40, 0.32], np.float32), (SZ * SZ, 1)), np.full(SZ * SZ, -9e9)
    L = np.array([-0.58, 0.62, 0.52]) / np.linalg.norm([-0.58, 0.62, 0.52])
    for n, (T, B, UV, N) in D.items():
        if not (n.startswith('tree') or n in f or (n == 'blossoms' and cool > 0.5)):
            continue
        V = K.skinned(n, W)
        P = np.einsum('ij,ijk->ik', B, V[T])
        a = V[T]
        g = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])
        g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
        q = P - np.asarray(aim)
        x, y, z = (q[:, 0] / high + 0.5) * SZ, (0.5 - q @ up / high) * SZ, q @ fw
        ok = (x >= 0) & (y >= 0) & (x < SZ) & (y < SZ) & (g @ fw > 0)
        k = (y[ok].astype(int) * SZ + x[ok].astype(int))
        z = z[ok]
        uv = np.einsum('ij,ijk->ik', B[ok], UV[T[ok]])
        c = pics[1 if cool > 0.5 else 0][np.clip((uv[:, 1] * 1024).astype(int), 0, 1023), np.clip((uv[:, 0] * 1024).astype(int), 0, 1023)]
        c = np.clip(c * (0.75 + 1.3 * np.clip(g[ok] @ L * 0.6 + 0.4, 0, 1))[:, None], 0, 1)
        o = np.argsort(z, kind='stable')
        o = o[z[o] > zb[k[o]]]
        im[k[o]], zb[k[o]] = c[o], z[o]
    return Image.fromarray((im.reshape(SZ, SZ, 3) * 255).astype(np.uint8))


if __name__ == '__main__':
    L = []
    if sys.argv[2] == 'strips':
        for c in sys.argv[3:]:
            s, _, loop = A.CLIPS[c]
            L += [(c, s * i / (8 if loop else 7), 0, 1.0 if c in ('sit', 'give') else 0) for i in range(8)]
    else:
        for a in sys.argv[2:]:
            a = a.split(':')
            L.append((a[0], float(a[1]), float(a[2]) if len(a) > 2 else 0, float(a[3]) if len(a) > 3 else 0))
    cols = 8
    S = Image.new('RGB', (SZ * min(cols, len(L)), SZ * ((len(L) + cols - 1) // cols)))
    for i, l in enumerate(L):
        im = picture(*l)
        ImageDraw.Draw(im).text((4, 3), f'{l[0]} {l[1]:.2f} {l[2]:g}', fill=(255, 245, 220))
        S.paste(im, ((i % cols) * SZ, (i // cols) * SZ))
    S.save(sys.argv[1])
