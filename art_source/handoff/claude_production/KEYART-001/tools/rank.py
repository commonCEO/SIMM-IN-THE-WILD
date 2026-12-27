#!/usr/bin/env python3
"""rank.py scene.png painting.png [lines] : where the scene differs most from the painting.

Both pictures are cut into 16 x 10 fields. Each field gets one number: the difference of the mean colour, half the difference of the brightness curve
(5, 25, 50, 75 and 95 percent) and eight times the logarithm of the difference in detail (three bands: 2 to 4, 4 to 8 and 8 to 16 pixels). Fields under
the painted instruments are left out. The sum over all fields says whether a change brought the picture as a whole nearer. Lower is nearer."""
import sys
import numpy as np
from PIL import Image, ImageFilter

HUD = [(20, 10, 510, 130), (1690, 20, 1980, 140), (600, 1080, 1460, 1230)]
BANDS = [(2, 4), (4, 8), (8, 16)]
LIGHT = np.array([0.2126, 0.7152, 0.0722])


def detail(im, k):
    g = im.convert('L')
    return np.asarray(g.filter(ImageFilter.GaussianBlur(k[0]))).astype(float) - np.asarray(g.filter(ImageFilter.GaussianBlur(k[1]))).astype(float)


def main():
    paint = Image.open(sys.argv[2]).convert('RGB')
    scene = Image.open(sys.argv[1]).convert('RGB').resize(paint.size, Image.LANCZOS)
    a, b = (np.asarray(x).astype(float) for x in (paint, scene))
    W, H = paint.size
    D, rows = [(detail(paint, k), detail(scene, k)) for k in BANDS], []
    for j in range(10):
        for i in range(16):
            x0, x1, y0, y1 = i * W // 16, (i + 1) * W // 16, j * H // 10, (j + 1) * H // 10
            if any(x0 < h[2] and x1 > h[0] and y0 < h[3] and y1 > h[1] and (min(x1, h[2]) - max(x0, h[0])) * (min(y1, h[3]) - max(y0, h[1])) > 0.35 * (x1 - x0) * (y1 - y0) for h in HUD):
                continue
            p, q = a[y0:y1, x0:x1].reshape(-1, 3), b[y0:y1, x0:x1].reshape(-1, 3)
            colour = q.mean(0) - p.mean(0)
            curve = np.percentile(q @ LIGHT, [5, 25, 50, 75, 95]) - np.percentile(p @ LIGHT, [5, 25, 50, 75, 95])
            fine = [f[1][y0:y1, x0:x1].std() / max(f[0][y0:y1, x0:x1].std(), 0.8) for f in D]
            rows.append((np.abs(colour).mean() + 0.5 * np.abs(curve).mean() + 8 * np.abs(np.log(fine)).mean(), (x0, y0, x1, y1), colour, curve, fine))
    rows.sort(key=lambda r: -r[0])
    print('sum of all fields %.1f, mean %.2f' % (sum(r[0] for r in rows), np.mean([r[0] for r in rows])))
    for s, box, colour, curve, fine in rows[:int(sys.argv[3]) if len(sys.argv) > 3 else 26]:
        print(f'{s:5.1f} {str(box):26s} colour', *(f'{v:+4.0f}' for v in colour), ' curve', *(f'{v:+4.0f}' for v in curve), ' detail', *(f'{v:4.2f}' for v in fine))


if __name__ == '__main__':
    main()
