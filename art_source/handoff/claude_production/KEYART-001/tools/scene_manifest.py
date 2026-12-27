"""Reads every model of the scene back from its GLB file and writes a manifest: parts, triangles, bounds, materials, sha256, build command.

python3 scene_manifest.py ../assets ../layout.json ../assets/manifest.json
Counts and bounds come from the stored points and indices, not from the header. Fails when a model of the list is missing, when the layout asks
for a model that is in no list, when a part name appears twice in a model, when an index points past the last point, or when a number is not finite.
"""
import collections
import hashlib
import json
import os
import struct
import sys

import numpy as np

BUILD = dict(oak='build_oak.py ../assets/oak.glb 11 left', oak_low='build_oak.py ../assets/oak_low.glb 23 low', oak_smith='build_oak.py ../assets/oak_smith.glb 31 smith', oak_front='build_oak.py ../assets/oak_front.glb 37 front',
             pine='build_pine.py ../assets/pine.glb 5', pine_tall='build_pine.py ../assets/pine_tall.glb 5 tall 70', pine_front='build_pine.py ../assets/pine_front.glb 5 front', pine_right='build_pine.py ../assets/pine_right.glb 5 right', pine_leina='build_pine.py ../assets/pine_leina.glb 5 leina', pine_back='build_pine.py ../assets/pine_back.glb 5 back', pine_left='build_pine.py ../assets/pine_left.glb 5 left', birch='build_birch.py ../assets/birch.glb 8',
             **{n: f'build_shrubs.py ../assets {n}' for n in ('berry_bush', 'berry_bush_b', 'berry_small', 'mound_a', 'mound_b', 'mound_lime', 'mound_dark', 'bush_left', 'bush_birch', 'bush_soft', 'bush_foot', 'bush_buds')},
             simm_pack='build_simm_pack.py ../assets',
             **{n: f'build_edge.py ../assets {n}' for n in ('edge_bush', 'edge_sapling', 'edge_shrub', 'edge_glade', 'edge_rock', 'edge_mound', 'edge_tuft', 'edge_flowers')},
             **{n: f'build_props.py ../assets {k}' for n, k in dict(flower_mound='mound', tent='tent', bench='bench', boulder='boulder', watering_can='can', daisies='daisies', log_a='logs', log_b='logs', log_c='logs',
                                                                    stone_a='stones', stone_b='stones', stone_c='stones').items()},
             posies='build_posies.py ../assets', root_grass='build_rootgrass.py ../assets', grass_tuft='build_grass.py ../assets', grass_tall='build_grass.py ../assets')
ELSEWHERE = {'simm', 'leina', 'bronkings', 'understory_us001'}                       # copied from their own packets by prepare.sh
KIND = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)


def read(path):
    b = open(path, 'rb').read()
    magic, ver, total = struct.unpack('<4sII', b[:12])
    assert magic == b'glTF' and ver == 2 and total == len(b), path
    n = struct.unpack('<I', b[12:16])[0]
    j, data = json.loads(b[20:20 + n]), b[28 + n:]

    def get(i):
        a = j['accessors'][i]
        v, t, w = j['bufferViews'][a['bufferView']], np.dtype(KIND[a['componentType']]), WIDE[a['type']]
        at, step = v.get('byteOffset', 0) + a.get('byteOffset', 0), v.get('byteStride', 0) or t.itemsize * w
        raw = np.frombuffer(data, np.uint8, count=step * (a['count'] - 1) + t.itemsize * w, offset=at)
        rows = np.lib.stride_tricks.as_strided(raw, (a['count'], t.itemsize * w), (step, 1))
        return np.ascontiguousarray(rows).reshape(-1).view(t).reshape(a['count'], w)

    parts, lo, hi = {}, np.full(3, np.inf), np.full(3, -np.inf)
    todo = [(i, np.zeros(3), np.ones(3)) for i in j['scenes'][j.get('scene', 0)]['nodes']]
    while todo:
        i, at, size = todo.pop(0)
        node = j['nodes'][i]
        if 'rotation' in node or 'matrix' in node:
            sys.exit(f'{path}: node {i} is turned, which this script does not follow')
        at, size = at + size * np.array(node.get('translation', [0, 0, 0])), size * np.array(node.get('scale', [1, 1, 1]))
        todo += [(c, at, size) for c in node.get('children', [])]
        if 'mesh' not in node:
            continue
        name, tri, points, flat = node.get('name', j['meshes'][node['mesh']].get('name', '')), 0, 0, 0
        if name in parts:
            sys.exit(f'{path}: part {name} appears twice')
        kinds = []
        for p in j['meshes'][node['mesh']]['primitives']:
            P, I = get(p['attributes']['POSITION']).astype(float), get(p['indices']).ravel()
            N = get(p['attributes']['NORMAL']).astype(float)
            if not (np.isfinite(P).all() and np.isfinite(N).all()) or I.max() >= len(P) or len(I) % 3:
                sys.exit(f'{path}: part {name} has broken points or indices')
            T = P[I.reshape(-1, 3)] * size + at
            flat += int((np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) < 1e-12).sum())
            tri, points = tri + len(I) // 3, points + len(P)
            lo, hi = np.minimum(lo, T.reshape(-1, 3).min(0)), np.maximum(hi, T.reshape(-1, 3).max(0))
            kinds.append(j['materials'][p['material']]['name'])
        parts[name] = dict(triangles=tri, points=points, without_area=flat, materials=kinds)
    return dict(triangles=sum(p['triangles'] for p in parts.values()), parts=parts, low=[round(float(x), 4) for x in lo], high=[round(float(x), 4) for x in hi],
                bytes=len(b), sha256=hashlib.sha256(b).hexdigest())


if __name__ == '__main__':
    assets, layout, out = sys.argv[1:4]
    use = collections.Counter(i['asset'] for i in json.load(open(layout))['items'])
    unknown = sorted(set(use) - set(BUILD) - ELSEWHERE)
    missing = sorted(n for n in BUILD if not os.path.exists(os.path.join(assets, n + '.glb')))
    if unknown or missing:
        sys.exit(f'in no list {unknown}, missing {missing}')
    m = {n: dict(build=BUILD[n], times_in_the_scene=use[n], **read(os.path.join(assets, n + '.glb'))) for n in BUILD}
    json.dump(dict(note='Read back from the GLB files. Metres, +Y up, front to +Z, ground at y = 0. The watering can and the daisies are held, their grip is at the origin. '
                        'The grass is spread by clearing.gd and is not in the layout.', models=m), open(out, 'w'), indent=1)
    print(len(m), 'models, triangles', min(v['triangles'] for v in m.values()), 'to', max(v['triangles'] for v in m.values()),
          'without area', sum(p['without_area'] for v in m.values() for p in v['parts'].values()))
