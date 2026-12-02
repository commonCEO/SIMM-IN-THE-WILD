# ART-005 G001 (user-directed image-to-3D route, 2 Dec 2026): fit Simm's EXISTING SimmRig to the generated body.
#   blender -b --factory-startup <START_HERE_v02.blend> --python rig_fit_g001.py -- <generated .glb> <abs out .blend>
# Keeps SimmRig's 17 bone names, hierarchy, rolls, the idle/walk/gather actions and hand_r_socket unchanged; moves
# only the bones' rest positions to the new body's joints (measured from mesh slices, values below) and skins the
# new mesh with Blender's automatic weights. Deletes the old body, old head and sculpt objects IN MEMORY only and
# saves to a NEW file: the starter is never saved. The user lifted the rig freeze for this on 2 Dec 2026.
import bpy, sys, numpy as np, mathutils
a = sys.argv[sys.argv.index("--") + 1:]; GLB, OUT = a[0], a[1]
assert OUT.endswith(".blend") and OUT.startswith("/") and OUT != bpy.data.filepath
H = 1.40                                     # old Simm's full height (old head top 1.398 m)
for n in ("PROTECTED_BODY", "REFERENCE_FAILED_OLD_HEAD", "SCULPT_BASE_FACE", "SCULPT_BASE_EYE_L", "SCULPT_BASE_EYE_R"):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)
arm = bpy.data.objects["SimmRig"]
before = {b.name: (b.parent.name if b.parent else None) for b in arm.data.bones}
bpy.ops.import_scene.gltf(filepath=GLB)
body = [o for o in bpy.context.selected_objects if o.type == 'MESH'][0]
body.name = "SIMM_G001_BODY"; body.data.name = "SIMM_G001_BODY"
for o in bpy.context.view_layer.objects: o.select_set(False)
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
co = np.empty(len(body.data.vertices) * 3); body.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
s = H / (co[:, 2].max() - co[:, 2].min())
co *= s; co[:, 2] -= co[:, 2].min(); co[:, 0] -= (co[:, 0].max() + co[:, 0].min()) / 2
body.data.vertices.foreach_set("co", co.ravel()); body.data.update()
print("G001 scale", round(s, 4), "bounds", co.min(0).round(3), co.max(0).round(3))
# Joint positions in metres (Blender Z up, front -Y). Old rig convention kept: *_l bones on -X, *_r on +X.
J = {"root": ((0, 0, 0), (0, 0, 0.14)), "hips": ((0, 0, 0.40), (0, 0, 0.52)), "spine": ((0, 0, 0.52), (0, 0, 0.68)),
     "chest": ((0, 0, 0.68), (0, 0, 0.90)), "head": ((0, 0, 0.90), (0, 0, 1.36))}
for sd, sg in (("l", -1), ("r", 1)):
    J[f"upper_arm_{sd}"] = ((sg*0.170, 0.010, 0.800), (sg*0.245, 0.000, 0.610))
    J[f"forearm_{sd}"] = ((sg*0.245, 0.000, 0.610), (sg*0.255, -0.025, 0.460))
    J[f"hand_{sd}"] = ((sg*0.255, -0.025, 0.460), (sg*0.235, -0.045, 0.370))
    J[f"thigh_{sd}"] = ((sg*0.090, 0.000, 0.400), (sg*0.115, -0.005, 0.240))
    J[f"shin_{sd}"] = ((sg*0.115, -0.005, 0.240), (sg*0.125, -0.010, 0.100))
    J[f"foot_{sd}"] = ((sg*0.125, -0.010, 0.100), (sg*0.130, -0.160, 0.040))
for o in bpy.context.view_layer.objects: o.select_set(False)
arm.hide_set(False); arm.hide_select = False
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
inv = arm.matrix_world.inverted()
for eb in arm.data.edit_bones:
    roll = eb.roll; h, t = J[eb.name]
    eb.use_connect = False
    eb.head = inv @ mathutils.Vector(h); eb.tail = inv @ mathutils.Vector(t); eb.roll = roll
bpy.ops.object.mode_set(mode='OBJECT')
assert {b.name: (b.parent.name if b.parent else None) for b in arm.data.bones} == before, "bone hierarchy changed"
# Skin weights. The generated mesh is split into loose pieces at its UV seams, so Blender's heat weighting fails on
# it directly. Weights are computed on a closed voxel-remeshed PROXY copy, then copied to the real mesh by Data
# Transfer (nearest face, interpolated); the proxy is deleted. Geometry, UVs and textures of the body are unchanged.
arm.animation_data_create(); arm.animation_data.action = None
proxy = body.copy(); proxy.data = body.data.copy(); proxy.name = "G001_WEIGHT_PROXY"
bpy.context.scene.collection.objects.link(proxy)
rm = proxy.modifiers.new("remesh", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.006
for o in bpy.context.view_layer.objects: o.select_set(False)
bpy.context.view_layer.objects.active = proxy; proxy.select_set(True)
bpy.ops.object.modifier_apply(modifier="remesh")
print("G001 proxy verts", len(proxy.data.vertices))
proxy.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
pw = np.zeros(len(proxy.data.vertices))
for v in proxy.data.vertices: pw[v.index] = sum(g.weight for g in v.groups)
print("G001 proxy unweighted", int((pw < 1e-4).sum()), "of", len(pw))
for b in arm.data.bones: body.vertex_groups.new(name=b.name)
dt = body.modifiers.new("wt", 'DATA_TRANSFER'); dt.object = proxy; dt.use_vert_data = True
dt.data_types_verts = {'VGROUP_WEIGHTS'}; dt.vert_mapping = 'POLYINTERP_NEAREST'
dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'
for o in bpy.context.view_layer.objects: o.select_set(False)
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.modifier_apply(modifier="wt")
bpy.data.objects.remove(proxy, do_unlink=True)
body.parent = arm; body.matrix_parent_inverse = arm.matrix_world.inverted()
am = body.modifiers.new("SimmRig", 'ARMATURE'); am.object = arm
bpy.ops.object.vertex_group_normalize_all(lock_active=False)
vg = body.vertex_groups; n = len(body.data.vertices)
w = np.zeros(n)
for v in body.data.vertices: w[v.index] = sum(g.weight for g in v.groups)
print("G001 groups", len(vg), "unweighted verts", int((w < 1e-4).sum()), "of", n)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("G001 saved", OUT)
