"""Finds texture islands that lie on top of each other in finished files. Run: python3 uv_check.py a.glb [b.glb ...]
Only primitives with a painted picture of their own are looked at; leaves that share a small palette overlap on purpose."""
import io
import sys
import numpy as np
from PIL import Image
from clay import read_glb, raster

NUM = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
DIM = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)


def acc(j, b, i):
    a = j['accessors'][i]
    v = j['bufferViews'][a['bufferView']]
    o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    d, t = DIM[a['type']], NUM[a['componentType']]
    s = v.get('byteStride') or d * np.dtype(t).itemsize
    raw = np.frombuffer(b, np.uint8, (a['count'] - 1) * s + d * np.dtype(t).itemsize, o)
    return np.lib.stride_tricks.as_strided(raw, (a['count'], d * np.dtype(t).itemsize), (s, 1)).copy().view(t).reshape(-1, d)


for f in sys.argv[1:]:
    j, b = read_glb(f)
    per = {}
    for m in j['meshes']:
        for p in m['primitives']:
            tex = j['materials'][p['material']].get('pbrMetallicRoughness', {}).get('baseColorTexture') if 'material' in p else None
            if tex is None or 'TEXCOORD_0' not in p['attributes'] or p.get('targets'):
                continue
            src = j['textures'][tex['index']]['source']
            v = j['bufferViews'][j['images'][src]['bufferView']]
            w, h = Image.open(io.BytesIO(bytes(b[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]))).size
            if w < 256:
                continue
            uv, ix = acc(j, b, p['attributes']['TEXCOORD_0']).astype(float), acc(j, b, p['indices']).reshape(-1).astype(int)
            per.setdefault((src, w), []).append((m.get('name', '?'), uv[ix].reshape(-1, 3, 2)))
    for (src, w), L in per.items():
        UV = np.concatenate([u for _, u in L]).astype(np.float32)
        tid, _ = raster(UV, np.arange(len(UV) * 3).reshape(-1, 3), w)
        won = np.bincount(tid[tid >= 0], minlength=len(UV))
        x, y = UV[:, 1] - UV[:, 0], UV[:, 2] - UV[:, 0]
        area = np.abs(x[:, 0] * y[:, 1] - x[:, 1] * y[:, 0]) * 0.5 * w * w
        lost = np.where(area > 6, np.maximum(area - won - 2 * np.sqrt(area), 0), 0)
        i = np.argsort(-lost)[:2]
        print(f'{f.split("/")[-1]:28s} picture {w:4d} {len(UV):6d} triangles, covered twice {100 * lost.sum() / max(area.sum(), 1):5.2f} percent, largest {lost[i].astype(int).tolist()} texels')
