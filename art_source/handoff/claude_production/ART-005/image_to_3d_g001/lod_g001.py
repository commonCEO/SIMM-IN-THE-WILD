# ART-005 G001 lighter game versions. Run on the saved G001 blend (never saved back):
#   blender -b <simm_g001.blend> --python lod_g001.py -- <target triangles> <texture px> <abs out .glb>
# 1. Merges the body's duplicate vertices at UV seams (distance 1e-5; UVs are per corner, so they are kept), so the
#    decimator does not tear the mesh open along seams.
# 2. Collapse-decimates SIMM_G001_BODY to about the target triangle count; skin weights are interpolated by Blender.
# 3. Clears the imported custom normals and shades smooth (auto smooth 60 deg).
# 4. Scales every texture to the given size in memory, then runs export_g001.py unchanged (rig, socket, exactly
#    idle/walk/gather).
import bpy, bmesh, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; TARGET, PX, OUT = int(a[0]), int(a[1]), a[2]
body = bpy.data.objects["SIMM_G001_BODY"]; me = body.data
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(me); bm.free(); me.update()
tris = sum(len(p.vertices) - 2 for p in me.polygons)
for o in bpy.context.view_layer.objects: o.select_set(False)
bpy.context.view_layer.objects.active = body; body.select_set(True)
dec = body.modifiers.new("lod", 'DECIMATE'); dec.decimate_type = 'COLLAPSE'; dec.ratio = min(1.0, TARGET / tris)
bpy.ops.object.modifier_move_to_index(modifier="lod", index=0)
bpy.ops.object.modifier_apply(modifier="lod")
if me.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
me.use_auto_smooth = True; me.auto_smooth_angle = 1.0472
for p in me.polygons: p.use_smooth = True
print("G001LOD", "from", tris, "to", sum(len(p.vertices) - 2 for p in me.polygons), "verts", len(me.vertices))
for im in bpy.data.images:
    if im.size[0] > PX: im.scale(PX, PX)
here = os.path.dirname(os.path.abspath(__file__))
sys.argv = [sys.argv[0], "--", OUT]
exec(compile(open(os.path.join(here, "export_g001.py")).read(), "export_g001.py", "exec"), {"__name__": "__main__", "__file__": os.path.join(here, "export_g001.py")})
