# NPC-001 Leina L001: skin the generated body to Leina's ORIGINAL rig without changing it.
#   blender -b --factory-startup --python fit_leina_l001.py -- <leina_original_rig.glb> <generated .glb> <abs out .blend>
# The original GLB is imported as is: armature leina_rig (20 bones), sockets, idle/talk actions. Only its old mesh is
# removed. No bone is moved, rolled or re-parented; no action is edited. The generated mesh is scaled uniformly to the
# authored 1.50 m (feet at z 0, centred in x, front -Y), which a skeleton overlay showed already matches the joints.
# Material: the generator's metallic-roughness map marks skin and cloth partly metallic (up to about 0.6). Outside
# grey, unsaturated texels (the watering can) metallic is set to 0 and roughness raised to at least 0.6. Textures are
# reduced to 2048 px. Weights: heat weighting on a closed voxel proxy, copied by Data Transfer (as for Simm G001).
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; RIG, GEN, OUT = a
assert OUT.startswith("/") and OUT.endswith(".blend")
H = 1.50
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps = 30   # the original animations are keyed at 30 fps; at 24 fps the export resamples and loses keys
bpy.ops.import_scene.gltf(filepath=RIG)
arm = bpy.data.objects["leina_rig"]
for o in [o for o in bpy.data.objects if o.type == 'MESH']: bpy.data.objects.remove(o, do_unlink=True)
for m in list(bpy.data.materials): bpy.data.materials.remove(m)
for im in list(bpy.data.images): bpy.data.images.remove(im)
rest_before = {b.name: (tuple(b.head_local), tuple(b.tail_local), b.matrix_local.copy()) for b in arm.data.bones}
bpy.ops.import_scene.gltf(filepath=GEN)
body = [o for o in bpy.context.selected_objects if o.type == 'MESH'][0]
body.name = body.data.name = "leina_skinned_character"
for o in bpy.context.view_layer.objects: o.select_set(False)
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
co = np.empty(len(body.data.vertices) * 3); body.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
s = H / (co[:, 2].max() - co[:, 2].min()); co *= s; co[:, 2] -= co[:, 2].min(); co[:, 0] -= (co[:, 0].max() + co[:, 0].min()) / 2
body.data.vertices.foreach_set("co", co.ravel()); body.data.update()
print("L001 scale", round(s, 4), "bounds", co.min(0).round(3), co.max(0).round(3))
# --- textures and material fix
base = mr = None
for im in bpy.data.images:
    if im.size[0] > 2048: im.scale(2048, 2048)
    if im.name.endswith("_roughness"): mr = im
    elif im.name.startswith("texture_pbr") and "normal" not in im.name: base = im
if base and mr and tuple(base.size) == tuple(mr.size):
    b = np.array(base.pixels[:]).reshape(-1, 4); m = np.array(mr.pixels[:]).reshape(-1, 4)
    sat = b[:, :3].max(1) - b[:, :3].min(1); lum = b[:, :3].mean(1)
    metal = (sat < 0.08) & (lum > 0.2) & (lum < 0.9)
    print("L001 metal texels", round(float(metal.mean()), 4), "metallic mean before", round(float(m[:, 2].mean()), 3))
    m[~metal, 2] = 0.0; m[~metal, 1] = np.maximum(m[~metal, 1], 0.6)
    mr.pixels[:] = m.ravel(); mr.update(); mr.pack()
    print("L001 metallic mean after", round(float(m[:, 2].mean()), 3), "roughness mean", round(float(m[:, 1].mean()), 3))
for im in bpy.data.images:
    if im.size[0] and not im.packed_file: im.pack()
# --- weights on a closed proxy, copied to the real mesh
proxy = body.copy(); proxy.data = body.data.copy(); proxy.name = "L001_WEIGHT_PROXY"; bpy.context.scene.collection.objects.link(proxy)
rm = proxy.modifiers.new("remesh", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.006
for o in bpy.context.view_layer.objects: o.select_set(False)
bpy.context.view_layer.objects.active = proxy; proxy.select_set(True); bpy.ops.object.modifier_apply(modifier="remesh")
arm.animation_data.action = None
for p in arm.pose.bones: p.location = (0, 0, 0); p.rotation_quaternion = (1, 0, 0, 0); p.rotation_euler = (0, 0, 0); p.scale = (1, 1, 1)
proxy.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
pw = np.array([sum(g.weight for g in v.groups) for v in proxy.data.vertices])
print("L001 proxy verts", len(pw), "unweighted", int((pw < 1e-4).sum()))
for bn in arm.data.bones: body.vertex_groups.new(name=bn.name)
dt = body.modifiers.new("wt", 'DATA_TRANSFER'); dt.object = proxy; dt.use_vert_data = True
dt.data_types_verts = {'VGROUP_WEIGHTS'}; dt.vert_mapping = 'POLYINTERP_NEAREST'; dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'
for o in bpy.context.view_layer.objects: o.select_set(False)
bpy.context.view_layer.objects.active = body; body.select_set(True); bpy.ops.object.modifier_apply(modifier="wt")
bpy.data.objects.remove(proxy, do_unlink=True)
body.parent = arm; body.matrix_parent_inverse = arm.matrix_world.inverted()
am = body.modifiers.new("leina_rig", 'ARMATURE'); am.object = arm
bpy.ops.object.vertex_group_normalize_all(lock_active=False)
w = np.array([sum(g.weight for g in v.groups) for v in body.data.vertices])
print("L001 body verts", len(w), "unweighted", int((w < 1e-4).sum()))
# --- action names as in the original GLB
for act in bpy.data.actions:
    for n in ("idle", "talk"):
        if act.name.startswith(n + "_"): act.name = n
print("L001 actions", sorted(a.name for a in bpy.data.actions))
rest_after = {b.name: (tuple(b.head_local), tuple(b.tail_local), b.matrix_local.copy()) for b in arm.data.bones}
dmax = max(max(abs(x - y) for r1, r2 in zip(rest_before[k][2], rest_after[k][2]) for x, y in zip(r1, r2)) for k in rest_before)
assert set(rest_before) == set(rest_after) and dmax < 1e-9, "rig rest changed"
print("L001 rig rest unchanged, max delta", dmax)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("L001 saved", OUT)
