"""Camera model shared by the layout, the masks and the Blender previews.

Image space is the approved painting, 2048 x 1270. World space is Godot: x right, y up, z towards the viewer.
"""
import math
import numpy as np

W, H = 2048.0, 1270.0


class Cam:
    def __init__(self, pitch=38.0, fov=22.0, ppm=226.0, anchor=(893.0, 790.0)):
        self.pitch, self.fov, self.ppm = pitch, fov, ppm
        t = math.radians(pitch)
        self.F = np.array([0.0, -math.sin(t), -math.cos(t)])
        self.U = np.array([0.0, math.cos(t), -math.sin(t)])
        self.R = np.array([1.0, 0.0, 0.0])
        self.s = (H / 2) / math.tan(math.radians(fov) / 2)
        D = self.s / ppm
        v = D * self.F + (anchor[0] - W / 2) / self.s * D * self.R - (anchor[1] - H / 2) / self.s * D * self.U
        self.C = -v
        self.D = D

    def project(self, P):
        v = np.asarray(P, float) - self.C
        d = v @ self.F
        return np.stack([W / 2 + (v @ self.R) / d * self.s, H / 2 - (v @ self.U) / d * self.s], -1)

    def depth(self, P):
        return (np.asarray(P, float) - self.C) @ self.F

    def ground(self, px, py, y=0.0):
        d = self.F + (px - W / 2) / self.s * self.R - (py - H / 2) / self.s * self.U
        t = (y - self.C[1]) / d[1]
        return self.C + t * d

    def height_at(self, px, py, foot):
        """World height of the point above `foot` (same x, z) that projects to row py."""
        lo, hi = -1.0, 30.0
        f = np.asarray(foot, float)
        for _ in range(60):
            m = (lo + hi) / 2
            if self.project(f + np.array([0, m, 0]))[1] > py:
                lo = m
            else:
                hi = m
        return (lo + hi) / 2
