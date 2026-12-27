"""Helper for clay.py, run by Blender in the background: `thin` thins each part, `unwrap` lays all parts out in one atlas.
Blender's thinning gives another mesh in every run as soon as it may use several threads, so clay.py starts that step with -t 1."""
import os
import sys
import bpy
import bmesh
import numpy as np
from mathutils.kdtree import KDTree

tmp, job = sys.argv[sys.argv.index('--') + 1:]
d = np.load(os.path.join(tmp, 'in.npz'))
if job == 'unwrap':
    d = {**d, **np.load(os.path.join(tmp, 'thin.npz'))}                      # the thinned V and T; G and K still belong to the full mesh in_V
targets, texel, opt = d['target'], d['texel'], d['opt']
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
objs = []
for i, target in enumerate(targets):
    V, T = d[f'V{i}'], d[f'T{i}']
    me = bpy.data.meshes.new(f'p{i:03d}')
    me.vertices.add(len(V))
    me.vertices.foreach_set('co', V.astype(np.float32).ravel())
    me.loops.add(len(T) * 3)
    me.loops.foreach_set('vertex_index', T.ravel())
    me.polygons.add(len(T))
    me.polygons.foreach_set('loop_start', np.arange(0, len(T) * 3, 3, dtype=np.int32))
    me.polygons.foreach_set('loop_total', np.full(len(T), 3, dtype=np.int32))
    me.update(calc_edges=True)
    ob = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(ob)
    if job == 'thin' and target and len(T) > target:
        m = ob.modifiers.new('d', 'DECIMATE')
        m.ratio = float(target) / len(T)
        m.use_collapse_triangulate = True
        if f'K{i}' in d:                               # a vertex with weight 0 is never merged away
            ob.vertex_groups.new(name='thin').add(np.flatnonzero(~d[f'K{i}']).tolist(), 1.0, 'REPLACE')
            m.vertex_group = 'thin'
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.modifier_apply(modifier='d')
        ob.select_set(False)
    objs.append(ob)


def split(ob, V, G):
    """Cuts the mesh between regions (locks of hair that lie over each other), so that each gets islands of its own. The old vertex numbers stay in 'oi'."""
    kd = KDTree(len(V))
    for k, v in enumerate(V):
        kd.insert(v, k)
    kd.balance()
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    oi = bm.verts.layers.int.new('oi')
    for v in bm.verts:
        v[oi] = v.index
    g = [int(G[kd.find(f.calc_center_median())[1]]) for f in bm.faces]
    for f, k in zip(bm.faces, g):
        f.tag = False
    cut = [e for e in bm.edges if len(e.link_faces) == 2 and g[e.link_faces[0].index] != g[e.link_faces[1].index]]
    bmesh.ops.split_edges(bm, edges=cut)
    bm.to_mesh(ob.data)
    bm.free()


whole = {}
if job == 'thin':
    out = {}
    for i, ob in enumerate(objs):
        me = ob.data
        v, t = np.empty(len(me.vertices) * 3, np.float32), np.empty(len(me.polygons) * 3, np.int32)
        me.vertices.foreach_get('co', v)
        me.loops.foreach_get('vertex_index', t)
        out[f'V{i}'], out[f'T{i}'], out[f'W{i}'] = v.reshape(-1, 3), t.reshape(-1, 3), d[f'V{i}']
    np.savez(os.path.join(tmp, 'thin.npz'), **out)
    sys.exit()
if opt[0]:
    for i, ob in enumerate(objs):
        if f'G{i}' in d:                                          # full mesh W, regions G
            v = np.empty(len(ob.data.vertices) * 3, np.float32)
            ob.data.vertices.foreach_get('co', v)
            whole[i] = v.reshape(-1, 3)
            split(ob, d[f'W{i}'], d[f'G{i}'])
    for ob in objs:
        ob.data.uv_layers.new(name='UVMap')
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=np.radians(opt[2]), island_margin=0.0, area_weight=0.0, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob, s in zip(objs, texel):
        if s != 1.0:
            uv = np.empty(len(ob.data.loops) * 2, np.float32)
            ob.data.uv_layers[0].data.foreach_get('uv', uv)
            ob.data.uv_layers[0].data.foreach_set('uv', uv * float(s))
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=float(opt[1]))
    bpy.ops.object.mode_set(mode='OBJECT')
out = {}
for i, ob in enumerate(objs):
    me = ob.data
    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get('co', v)
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    t = np.empty(n * 3, np.int32)
    l = np.empty(n * 3, np.int32)
    me.loop_triangles.foreach_get('vertices', t)
    me.loop_triangles.foreach_get('loops', l)
    v = v.reshape(-1, 3)
    if i in whole:                                                # back to the uncut mesh; only the texture places stay cut
        oi = np.empty(len(v), np.int32)
        me.attributes['oi'].data.foreach_get('value', oi)
        v, t = whole[i], oi[t]
    out[f'V{i}'], out[f'T{i}'] = v, t.reshape(-1, 3)
    if opt[0]:
        uv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers[0].data.foreach_get('uv', uv)
        out[f'UV{i}'] = uv.reshape(-1, 2)[l]
np.savez(os.path.join(tmp, 'out.npz'), **out)
