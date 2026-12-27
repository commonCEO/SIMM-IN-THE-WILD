"""Tones of the fallen branches after the painting. Run: python3 woodfit.py <scene.png> <painting.png> [step]
Reads both pictures (2048 x 1270) along the middle line of every arm, at its upper, middle and lower side, and moves the factors in wood_tones.json
towards the painting. Then build the logs again. The answer of the scene to a changed colour is weaker in red than in blue, so the steps differ."""
import json
import os
import re
import sys

import numpy as np
from PIL import Image, ImageFilter

GAIN, LOW, HIGH = np.array([0.54, 0.78, 1.08]), 0.38, 1.65


def picture(name):
    return np.asarray(Image.open(name).convert('RGB').filter(ImageFilter.GaussianBlur(0.8)), float)


def at(im, x, y):
    i, j = int(x), int(y)
    u, v = x - i, y - j
    return im[j, i] * (1 - u) * (1 - v) + im[j, i + 1] * u * (1 - v) + im[j + 1, i] * (1 - u) * v + im[j + 1, i + 1] * u * v


scene, painting, size = picture(sys.argv[1]), picture(sys.argv[2]), float(sys.argv[3]) if len(sys.argv) > 3 else 0.7
source = open('build_props.py').read()
source = source[source.index('def logs():'):]
tones = json.load(open('wood_tones.json')) if os.path.exists('wood_tones.json') else {}
for name in ('log_a', 'log_b', 'log_c'):
    text = source[source.index(f"wood['{name}']"):]
    text = text[:text.index('[knot(')]
    out, miss = [], []
    for j, arm in enumerate(re.findall(r'arm\(\w, \[(.*?)\], \(', text, re.S)):
        marks = [tuple(map(float, q)) for q in re.findall(r'\(([\d.]+), ([\d.]+), ([\d.]+), ([\d.]+)\)', arm)]
        old = np.array(tones[name][j]) if name in tones else np.ones((len(marks), 3, 3))
        goal = np.array([[at(painting, x, y + s * r) for s in (-0.55, 0.0, 0.55)] for x, y, h, r in marks])
        mine = np.array([[at(scene, x, y + s * r) for s in (-0.55, 0.0, 0.55)] for x, y, h, r in marks])
        miss.append(np.abs(goal - mine).mean())
        new = old * np.exp(np.clip(size * np.log(goal / mine) / GAIN, -0.7, 0.7))
        out.append(np.round(np.clip(new, LOW, HIGH), 3).tolist())
    tones[name] = out
    print(name, 'mean difference of the arms', np.round(miss, 1))
json.dump(tones, open('wood_tones.json', 'w'))
