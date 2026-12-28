#!/usr/bin/env python3
"""Slant of the brows as the camera of the game sees them. Plus = the inner end is higher (soft), minus = the inner end is lower (frown). usage: python3 brows.py"""
import numpy as np
import tree_shape as S
import tree_clips as A

p = np.radians(39.8)
UPV, RT = np.array([0, np.cos(p), -np.sin(p)]), np.array([1.0, 0, 0])


def slant(pts, side, clip, t, yaw):
    R, X = A.solve(A.CLIPS[clip][1](t))
    Q = np.array([S.on_face(a * side, e, 0.012)[0] for a, e in pts])
    Q = (Q - A.REST['head']) @ R['head'].T + X['head']
    Q = Q @ A.E(0, yaw, 0).T
    d = Q[0] - Q[-1]                                                            # from the outer end to the inner end
    return np.degrees(np.arctan2(d @ UPV, abs(d @ RT)))


if __name__ == '__main__':
    sets = dict(grumpy=S.BROW_P, soft=S.BROW_S)
    for n, pts in sets.items():
        for clip, t in (('idle', 0.0), ('walk', 0.75), ('roots_warn', 1.3), ('sweep_warn', 1.4), ('vine_warn', 1.3), ('acorns_warn', 1.6), ('tired', 1.2), ('sit', 0.75)):
            print(f'{n:7s}{clip:12s}', '  '.join(f'{y:+d}: left {slant(pts, -1, clip, t, y):+4.0f} right {slant(pts, 1, clip, t, y):+4.0f}' for y in (0, 45, -45)))
