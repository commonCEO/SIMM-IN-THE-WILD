"""Simm's backpack as full as in the painting, for the key art scene only: a leather body and a rolled blanket under its flap, laid over the pack of the model.

Run: python3 build_simm_pack.py <folder>
The model of Simm is not touched. The thing is built in the rest pose of the rig (metres) and follows the bone `spine` in the scene.
"""
import json
import os
import sys
import time
from clay import *
from foliage import save_plant, palette

t0, OUT = time.time(), sys.argv[1]
MIDDLE, TO_X, TO_Y = np.array([0, 0.6, -0.18]), np.array([155.0, -17.2, 101.1]), np.array([-19.8, -184.6, -1.3])       # where a place of the pack lies in the picture of the scene
TONES = 'pack_tones.json'            # colour of the leather at places of the painting, measured


def body(P):
    q = np.abs((P - np.array([-0.040, 0.632, -0.225], F32)) / np.array([0.160, 0.110, 0.115], F32))
    k = np.maximum((q ** 2.5).sum(1) ** (1 / 2.5), 1e-4)
    return (k - 1) * 0.110 + 0.0025 * noise(P, 16.0, 5)


def roll(P):
    q = (P - np.array([-0.035, 0.778, -0.205], F32)) / np.array([0.150, 0.050, 0.090], F32)
    k = np.maximum(np.sqrt((q ** 2).sum(1)), 1e-4)
    return (k - 1) * 0.050 + 0.0018 * np.sin(P[:, 0] * 95 + 2.0 * np.sin(P[:, 1] * 60))


def whole(P):
    return smin(body(P), roll(P), 0.010)


def paint(P, N):
    x, y = 866.8 + (P - MIDDLE) @ TO_X, 676.8 + (P - MIDDLE) @ TO_Y
    at = np.array(json.load(open(TONES)))
    w = np.exp(-((x[:, None] - at[:, 0]) ** 2 + (y[:, None] - at[:, 1]) ** 2) / (2 * 3.6 ** 2)) + 1e-9
    c = (w @ at[:, 2:]) / w.sum(1, keepdims=True) / 255
    return (c * (1 + 0.05 * noise(P, 38.0, 3)[:, None])).astype(F32)


part = Part('pack', whole, (-0.23, 0.49, -0.37), (0.15, 0.86, -0.08), 0.0065, 2600, paint, loose=True)
build([part], 512, log=lambda s: print(f'{time.time() - t0:5.1f}s', s))
part.ao = np.ones(len(part.V), F32) if not hasattr(part, 'fine') else None
shade([part], union([part]), reach=0.05, n=12, steps=4)
nt, V = save_plant(os.path.join(OUT, 'simm_pack.glb'), 'simm_pack', None, palette([(0.0, '3a2010', '4a2a14', '5a3418'), (1.0, '3a2010', '4a2a14', '5a3418')]), [part], wood_size=512, wood_tint=(0.6, 0.45, 0.35), strength=0.35)
print(f'{time.time() - t0:5.1f}s {nt} triangles', np.round(V.min(0), 3), np.round(V.max(0), 3))
