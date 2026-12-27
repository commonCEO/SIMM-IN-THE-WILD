"""Manifest of a GLB packet, and a check that refuses a file which no longer matches it.

Write: python3 packet.py write model.glb manifest.json --id "NPC-001 Bronkings B001" [--rig original.glb] [--parts parts.json]
Check: python3 packet.py check model.glb manifest.json     (exit 1 when a named part is missing, double, empty or changed, or a file that belongs to the model)

--rig    compares joints, rest transforms, inverse bind matrices, actions and sockets with the original file, value by value and byte by byte
--parts  the builder's own list of modelled parts; stops when a part is listed twice, is empty, or when the sum differs from the file
Counts and bounds are read from the file and again from a fresh import in Blender (BLENDER names the program).
Bounds are metres in glTF axes: +Y up, +Z towards the front. For skinned meshes they are the rest shape.
extra_files: what lies beside model.glb and belongs to it. That is model_key.png, the light of the key picture (viewer.gd finds it by this name).
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import numpy as np
from clay import BLENDER, read_glb

COMP = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)


def stop(text):
    print('REFUSED:', text)
    sys.exit(1)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def array(j, b, i):
    a = j['accessors'][i]
    v = j['bufferViews'][a['bufferView']]
    d, n = np.dtype(COMP[a['componentType']]), WIDE[a['type']]
    o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    s = v.get('byteStride', d.itemsize * n)
    if s == d.itemsize * n:
        return np.frombuffer(b, d, a['count'] * n, o).reshape(a['count'], n)
    return np.stack([np.frombuffer(b, d, n, o + k * s) for k in range(a['count'])])


def local(n):
    if 'matrix' in n:
        return np.array(n['matrix'], float).reshape(4, 4).T
    x, y, z, w = n.get('rotation', [0, 0, 0, 1])
    m = np.eye(4)
    m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                          [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                          [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(n.get('scale', [1, 1, 1]))
    m[:3, 3] = n.get('translation', [0, 0, 0])
    return m


def parents(j):
    return {c: i for i, n in enumerate(j['nodes']) for c in n.get('children', [])}


def world(j, i, up):
    m = local(j['nodes'][i])
    while i in up:
        i = up[i]
        m = local(j['nodes'][i]) @ m
    return m


def once(names, what):
    twice = sorted({n for n in names if names.count(n) > 1})
    if twice:
        stop(f'{what} listed twice: {", ".join(twice)}')
    return names


def read(path):
    """Everything the manifest says about the file itself."""
    j, b = read_glb(path)
    raw = open(path, 'rb').read()
    up = parents(j)
    names = [n.get('name', '') for n in j['nodes']]
    once(names, 'node')
    parts, other = {}, []
    for i, n in enumerate(j['nodes']):
        if 'mesh' not in n:
            other.append(names[i])
            continue
        m = j['meshes'][n['mesh']]
        tri = vert = 0
        lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
        w = np.eye(4) if 'skin' in n else world(j, i, up)       # a skinned mesh ignores the place of its node
        for p in m['primitives']:
            v = array(j, b, p['attributes']['POSITION']).astype(float)
            t = array(j, b, p['indices']).ravel() if 'indices' in p else np.arange(len(v))
            if len(t) == 0 or t.max() >= len(v):
                stop(f'{names[i]}: empty or broken triangle list')
            v = v[np.unique(t)] @ w[:3, :3].T + w[:3, 3]
            tri += len(t) // 3
            vert += j['accessors'][p['attributes']['POSITION']]['count']
            lo, hi = np.minimum(lo, v.min(0)), np.maximum(hi, v.max(0))
        if tri == 0:
            stop(f'{names[i]}: no triangles')
        parts[names[i]] = dict(triangles=tri, vertices=vert, low=[round(float(x), 4) for x in lo], high=[round(float(x), 4) for x in hi],
                               materials=[j['materials'][p['material']]['name'] for p in m['primitives']],
                               blend_shapes=m.get('extras', {}).get('targetNames', []))
    if not parts:
        stop('no meshes')
    pics = []
    for im in j.get('images', []):
        v = j['bufferViews'][im['bufferView']]
        d = b[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
        import io
        from PIL import Image
        pics.append(dict(name=im.get('name', ''), type=im['mimeType'], size=list(Image.open(io.BytesIO(d)).size), bytes=len(d), sha256=sha(d)))
    acts = {}
    for a in j.get('animations', []):
        t = [array(j, b, s['input']) for s in a['samplers']]
        acts[a['name']] = dict(channels=len(a['channels']), seconds=round(float(max(x.max() for x in t)), 4))
    joints = [[names[k] for k in s['joints']] for s in j.get('skins', [])]
    return dict(file=os.path.basename(path), bytes=len(raw), sha256=sha(raw), triangles=sum(p['triangles'] for p in parts.values()), parts=parts,
                other_nodes=other, joints=joints[0] if joints else [], actions=acts, pictures=pics)


def beside(path, more=()):
    """The files that lie beside the model and belong to it, see extra_files above; more: names to look for as well."""
    d, k = os.path.dirname(path), os.path.splitext(os.path.basename(path))[0] + '_key.png'
    r = {}
    for n in dict.fromkeys([k, *more]):
        if os.path.exists(os.path.join(d, n)):
            raw = open(os.path.join(d, n), 'rb').read()
            r[n] = dict(name=n, bytes=len(raw), sha256=sha(raw))
    return r


def rig(path):
    j, b = read_glb(path)
    names = [n.get('name', '') for n in j['nodes']]
    up = parents(j)
    s = j['skins'][0]
    rest = {names[i]: (names[up[i]] if i in up else None, {k: n[k] for k in ('translation', 'rotation', 'scale', 'matrix') if k in n}, local(n))
            for i, n in enumerate(j['nodes']) if 'mesh' not in n}
    acts = {}
    for a in j.get('animations', []):
        acts[a['name']] = [((names[c['target']['node']], c['target']['path'], a['samplers'][c['sampler']].get('interpolation', 'LINEAR')),
                            array(j, b, a['samplers'][c['sampler']]['input']), array(j, b, a['samplers'][c['sampler']]['output'])) for c in a['channels']]
    return dict(joints=[names[k] for k in s['joints']], rest=rest, inverse=array(j, b, s['inverseBindMatrices']), actions=acts)


def against(original, new):
    """Same rig? Values and bytes, one line for each thing the contract protects."""
    o, n = rig(original), rig(new)
    r = dict(original=os.path.basename(original), original_sha256=sha(open(original, 'rb').read()))
    r['joint_names_and_order'] = o['joints'] == n['joints']
    r['nodes_kept'] = all(k in n['rest'] for k in o['rest'])
    r['parents'] = all(k in n['rest'] and n['rest'][k][0] == v[0] for k, v in o['rest'].items())
    r['rest_transforms_same_numbers'] = all(k in n['rest'] and n['rest'][k][1] == v[1] for k, v in o['rest'].items())
    r['rest_transforms_largest_difference'] = max(float(np.abs(n['rest'][k][2] - v[2]).max()) if k in n['rest'] else 9.0 for k, v in o['rest'].items())
    same = o['inverse'].shape == n['inverse'].shape
    r['inverse_bind_matrices_same_bytes'] = same and o['inverse'].tobytes() == n['inverse'].tobytes()
    r['inverse_bind_matrices_sha256'] = sha(n['inverse'].tobytes())
    r['actions'] = {}
    for k, a in o['actions'].items():
        c = n['actions'].get(k, [])
        ok = [x[0] for x in a] == [x[0] for x in c]
        r['actions'][k] = dict(channels=len(a), same_channels=ok, same_bytes=ok and all(x[1].tobytes() == y[1].tobytes() and x[2].tobytes() == y[2].tobytes() for x, y in zip(a, c)))
    r['extra_actions'] = sorted(set(n['actions']) - set(o['actions']))
    r['sockets'] = {k: dict(parent=v[0], same=k in n['rest'] and n['rest'][k][:2] == v[:2]) for k, v in o['rest'].items() if 'socket' in k}
    r['everything_the_same'] = bool(r['joint_names_and_order'] and r['nodes_kept'] and r['parents'] and r['rest_transforms_same_numbers'] and r['inverse_bind_matrices_same_bytes']
                                    and all(a['same_channels'] and a['same_bytes'] for a in r['actions'].values()) and not r['extra_actions'] and all(s['same'] for s in r['sockets'].values()))
    return r


AGAIN = '''
import bpy, json, sys
import numpy as np
src, out = sys.argv[sys.argv.index('--') + 1:]
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=src)
r = {}
for o in bpy.context.scene.objects:
    if o.type != 'MESH' or o.name.startswith('Icosphere'):
        continue
    m = o.data
    m.calc_loop_triangles()
    v = np.empty(len(m.vertices) * 3)
    m.vertices.foreach_get('co', v)
    w = np.array(o.matrix_world)
    v = v.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]
    v = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)
    k = m.shape_keys
    r[o.name] = dict(triangles=len(m.loop_triangles), vertices=len(m.vertices), low=[round(float(x), 4) for x in v.min(0)], high=[round(float(x), 4) for x in v.max(0)],
                     blend_shapes=[b.name for b in k.key_blocks[1:]] if k else [])
json.dump(dict(program=bpy.app.version_string, bones=sum(len(a.bones) for a in bpy.data.armatures), actions=sorted(a.name for a in bpy.data.actions), parts=r), open(out, 'w'))
'''


def again(path, blender):
    with tempfile.TemporaryDirectory() as t:
        s, o = os.path.join(t, 'again.py'), os.path.join(t, 'again.json')
        open(s, 'w').write(AGAIN)
        r = subprocess.run([blender, '-b', '--factory-startup', '-noaudio', '-P', s, '--', os.path.abspath(path), o], capture_output=True, text=True)
        if not os.path.exists(o):
            stop('Blender could not read the file again: ' + (r.stdout + r.stderr)[-800:])
        return json.load(open(o))


def pairs(p):
    once([k for k, _ in p], 'modelled part')
    return dict(p)


def modelled(path, total):
    d = json.load(open(path), object_pairs_hook=pairs)
    c = d['parts']
    empty = [k for k, v in c.items() if v <= 0]
    if empty:
        stop(f'modelled parts without triangles: {", ".join(empty)}')
    if sum(c.values()) != total:
        stop(f'the modelled parts add up to {sum(c.values())} triangles, the file has {total}')
    return c


def near(a, b, tol=0.0002):
    return all(abs(x - y) <= tol for x, y in zip(a, b))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('do', choices=['write', 'check'])
    ap.add_argument('model')
    ap.add_argument('manifest')
    ap.add_argument('--id', default='')
    ap.add_argument('--rig')
    ap.add_argument('--parts')
    ap.add_argument('--blender', default=BLENDER)
    a = ap.parse_args()
    now = read(a.model)
    if a.do == 'check':
        old = json.load(open(a.manifest), object_pairs_hook=pairs)
        for k in old['parts']:
            if k not in now['parts']:
                stop(f'part missing: {k}')
            for f in ('triangles', 'vertices', 'low', 'high', 'materials', 'blend_shapes'):
                if now['parts'][k][f] != old['parts'][k][f]:
                    stop(f'part changed: {k}, {f} is {now["parts"][k][f]}, the manifest says {old["parts"][k][f]}')
        more = sorted(set(now['parts']) - set(old['parts']))
        if more:
            stop(f'part not in the manifest: {", ".join(more)}')
        for f in ('other_nodes', 'joints', 'actions', 'pictures', 'bytes', 'sha256'):
            if now[f] != old[f]:
                stop(f'{f} differ from the manifest')
        told = {e['name']: e for e in old.get('extra_files', [])}
        here = beside(a.model, told)
        for k, e in told.items():
            if k not in here:
                stop(f'file missing beside the model: {k}')
            if here[k] != e:
                stop(f'file changed: {k} has {here[k]["bytes"]} bytes, sha256 {here[k]["sha256"][:12]}, the manifest says {e["bytes"]} bytes, {e["sha256"][:12]}')
        if set(here) - set(told):
            stop(f'file not in the manifest: {", ".join(sorted(set(here) - set(told)))}')
        print(f'OK: {now["file"]}, {len(now["parts"])} parts, {now["triangles"]} triangles, sha256 {now["sha256"][:12]}', *(f'and {k}, sha256 {e["sha256"][:12]}' for k, e in here.items()))
        return
    m = dict(id=a.id, **now)
    extra = beside(a.model)
    if extra:
        m['extra_files'] = list(extra.values())
    m['axes'] = 'metres, +Y up, +Z towards the front, origin on the ground between the feet'
    if a.parts:
        m['modelled_parts'] = modelled(a.parts, now['triangles'])
    if a.rig:
        m['rig_against_original'] = against(a.rig, a.model)
    r = again(a.model, a.blender)
    for k, p in now['parts'].items():
        q = r['parts'].get(k)
        if q is None:
            stop(f'{k} is not there after a new import')
        if q['triangles'] != p['triangles'] or not near(q['low'], p['low']) or not near(q['high'], p['high']) or q['blend_shapes'] != p['blend_shapes']:
            stop(f'{k} differs after a new import: {q} against {p}')
    if set(r['parts']) != set(now['parts']):
        stop(f'other meshes after a new import: {sorted(set(r["parts"]) - set(now["parts"]))}')
    m['imported_again'] = r
    if a.rig and not m['rig_against_original']['everything_the_same']:
        print('NOTE: the rig is not the same as in the original, see rig_against_original')
    with open(a.manifest, 'w') as f:
        f.write(json.dumps(m, indent=1) + '\n')
    print(f'{a.id}: {now["triangles"]} triangles in {len(now["parts"])} meshes, {now["bytes"]} bytes, sha256 {now["sha256"][:12]}, written {a.manifest}')


if __name__ == '__main__':
    main()
