"""Reads every item GLB back and writes a manifest: triangles, bounds, materials, sha256.

python3 item_manifest.py ../items ../icons ../items/manifest.json
Fails when an expected name is missing, when there is a file nobody asked for, or when a picture is missing.
"""
import hashlib
import json
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def names(path):
    """Names of the builders in a script, in order; a name that is defined twice is an error."""
    s = open(os.path.join(HERE, path)).read()
    n = [a.rstrip('_') for a in re.findall(r'^@item\ndef (\w+)\(', s, re.M)]
    dup = sorted({a for a in n if n.count(a) > 1})
    if dup:
        sys.exit('defined twice in ' + path + ': ' + ', '.join(dup))
    return n


def read(path):
    b = open(path, 'rb').read()
    magic, ver, total = struct.unpack('<4sII', b[:12])
    assert magic == b'glTF' and ver == 2 and total == len(b), path
    n = struct.unpack('<I', b[12:16])[0]
    j = json.loads(b[20:20 + n])
    A = j['accessors']
    tri, lo, hi = 0, [1e9] * 3, [-1e9] * 3
    for m in j['meshes']:
        for p in m['primitives']:
            tri += A[p['indices']]['count'] // 3
            a = A[p['attributes']['POSITION']]
            lo = [min(x, y) for x, y in zip(lo, a['min'])]
            hi = [max(x, y) for x, y in zip(hi, a['max'])]
    return dict(triangles=tri, low=[round(x, 4) for x in lo], high=[round(x, 4) for x in hi], materials=[m['name'] for m in j['materials']],
                bytes=len(b), sha256=hashlib.sha256(b).hexdigest())


if __name__ == '__main__':
    items, icons, out = sys.argv[1:4]
    a, b = names('build_items.py'), names('build_pieces.py')
    both = sorted(set(a) & set(b))
    if both:
        sys.exit('in both scripts: ' + ', '.join(both))
    want = a + b
    have = [f[:-4] for f in os.listdir(items) if f.endswith('.glb')]
    pics = [f[:-4] for f in os.listdir(icons) if f.endswith('.png')]
    miss, extra, nopic = sorted(set(want) - set(have)), sorted(set(have) - set(want)), sorted(set(want) - set(pics))
    if miss or extra or nopic:
        sys.exit(f'missing {miss}, not asked for {extra}, without picture {nopic}')
    m = dict(note='Read back from the GLB files. Metres, +Y up, front to +Z. Tools: grip at the origin. Others: ground at y = 0.',
             items={n: read(os.path.join(items, n + '.glb')) for n in a}, camp_pieces={n: read(os.path.join(items, n + '.glb')) for n in b})
    json.dump(m, open(out, 'w'), indent=1)
    t = [v['triangles'] for g in ('items', 'camp_pieces') for v in m[g].values()]
    print(len(a), 'items,', len(b), 'camp pieces, triangles', min(t), 'to', max(t), 'sum', sum(t))
