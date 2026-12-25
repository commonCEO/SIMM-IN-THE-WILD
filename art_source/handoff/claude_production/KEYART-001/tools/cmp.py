"""Side by side with the painting plus region statistics. KEYART_REF=painting.png python3 cmp.py shot.png out.png [x0 y0 x1 y1 in painting px]"""
import os
import sys
import numpy as np
from PIL import Image
W, H = 2048, 1270
ref = Image.open(os.environ['KEYART_REF']).convert('RGB').resize((W, H), Image.LANCZOS)
im = Image.open(sys.argv[1]).convert('RGB').resize((W, H), Image.LANCZOS)
box = tuple(int(v) for v in sys.argv[3:7]) if len(sys.argv) > 6 else (0, 0, W, H)
a, b = ref.crop(box), im.crop(box)
s = min(1000 / a.width, 1.0) if a.width > a.height * 1.0 else min(900 / a.width, 1.0)
if len(sys.argv) > 6:
    s = 980 / a.width
sz = (int(a.width * s), int(a.height * s))
o = Image.new('RGB', (sz[0] * 2 + 12, sz[1]), (20, 20, 20))
o.paste(a.resize(sz, Image.LANCZOS), (0, 0))
o.paste(b.resize(sz, Image.LANCZOS), (sz[0] + 12, 0))
o.save(sys.argv[2])
if len(sys.argv) <= 6:
    R = {'whole': (0, 0, W, H), 'centre': (750, 420, 1300, 900), 'top': (300, 0, 1748, 200), 'left': (0, 200, 420, 1000), 'right': (1700, 200, 2048, 1000), 'bottom': (300, 1090, 1748, 1270)}
    A, B = np.asarray(ref).astype(float), np.asarray(im).astype(float)
    for k, (x0, y0, x1, y1) in R.items():
        p, q = A[y0:y1, x0:x1].reshape(-1, 3), B[y0:y1, x0:x1].reshape(-1, 3)
        l = np.array([0.2126, 0.7152, 0.0722])
        print(f'{k:7s} painting {p.mean(0).round().astype(int)} L {(p @ l).mean():5.1f} sd {(p @ l).std():5.1f}   render {q.mean(0).round().astype(int)} L {(q @ l).mean():5.1f} sd {(q @ l).std():5.1f}')
