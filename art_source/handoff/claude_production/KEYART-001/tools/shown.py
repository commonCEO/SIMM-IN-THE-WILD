"""The light that the painting shows on a tree, place by place: a table over the picture (place_light.json, measured by placefit.py), laid on the leaves when the tree is built.

It acts on the half of the tree that looks at the viewer of the painting and fades out towards its sides. The other half keeps the light of the build script.
"""
import json
import os
import sys
import numpy as np
from campose import Cam
from foliage import step


def lay(name, bunch, up=1.0):
    """Changes the places of all leaves of the bunch in the palette: across is the hue, down is the light. up: how much of a gain above one is used."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'place_light.json')
    shown = json.load(open(path)).get(name) if os.path.exists(path) and '--plain' not in sys.argv else None
    if not shown:
        return
    eye, at = Cam(pitch=38.0, fov=22.0, ppm=192.0), shown['place']
    ln, tl, yw, sq = np.radians(at.get('lean', 0)), np.radians(at.get('tilt', 0)), np.radians(at['yaw']), np.array(at.get('squash', [1, 1, 1]))
    M = np.array([[1, 0, 0], [0, np.cos(ln), np.sin(ln)], [0, -np.sin(ln), np.cos(ln)]]) @ np.array([[np.cos(tl), -np.sin(tl), 0], [np.sin(tl), np.cos(tl), 0], [0, 0, 1]]) @ np.diag(sq) \
        @ np.array([[np.cos(yw), 0, np.sin(yw)], [0, 1, 0], [-np.sin(yw), 0, np.cos(yw)]]) * at['scale']                    # as in clearing.gd
    V = np.concatenate(bunch.V)
    px = eye.project(V @ M.T + np.array(at['pos']))
    x0, y0, w, h = shown['box']
    fx, fy = np.clip((px[:, 0] - x0) / 12, 0, w - 1.001), np.clip((px[:, 1] - y0) / 12, 0, h - 1.001)
    ix, iy = fx.astype(int), fy.astype(int)
    fx, fy = fx - ix, fy - iy

    def read(t):
        q = np.reshape(t, (h, w)) / 100
        return (q[iy, ix] * (1 - fx) + q[iy, ix + 1] * fx) * (1 - fy) + (q[iy + 1, ix] * (1 - fx) + q[iy + 1, ix + 1] * fx) * fy
    k = step(-0.10, 0.22, V @ np.array([-np.sin(yw), 0, np.cos(yw)]))
    g = read(shown['light'])
    gain, hue = np.exp(k * np.where(g > 0, up * g, g)), k * read(shown['hue'])
    i = 0
    for uv in bunch.UV:
        n = len(uv)
        uv[:] = np.stack([np.clip(uv[:, 0] + hue[i:i + n], 0, 1), np.clip(uv[:, 1] * gain[i:i + n], 0.02, 0.98)], 1)
        i += n
