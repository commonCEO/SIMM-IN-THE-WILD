"""Counts in the masks of view.gd (--mask=1 and --mask=2) how much free floor the plants hide from the camera of the game."""
import sys
import numpy as np
from PIL import Image
d = sys.argv[1]
for job in sys.argv[2:]:
    a, b = (np.asarray(Image.open('%s/%s%s.png' % (d, job, t)).convert('RGB')).astype(int) for t in ('_all', '_free'))
    for name, k in (('clearing', 0), ('path', 1)):
        full, seen = b[..., k] > 128, a[..., k] > 128
        lost = full & ~seen
        px = a.shape[0] / 8.0                                  # pixels per metre across; a metre of floor in depth is 0.64 of that
        if not full.any():
            continue
        # in every column of the picture: the longest hidden run, counted from the lower and from the upper border
        low = high = 0
        for x in np.flatnonzero(full.any(0)):
            y = np.flatnonzero(full[:, x])
            l = lost[y, x]
            n = np.argmin(l[::-1]) if not l.all() else len(l)
            m = np.argmin(l) if not l.all() else len(l)
            low, high = max(low, n), max(high, m)
        side = 0
        for y in np.flatnonzero(full.any(1)):
            x = np.flatnonzero(full[y])
            l = lost[y, x]
            side = max(side, np.argmin(l) if not l.all() else 0, np.argmin(l[::-1]) if not l.all() else 0)
        print('%-8s %-8s hidden %.2f %% of the visible floor; at most %.2f m at the lower border, %.2f m at the upper one, %.2f m from a side' % (job, name, 100 * lost.sum() / full.sum(), low / px / .6401, high / px / .6401, side / px))
