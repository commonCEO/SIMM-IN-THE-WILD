import bpy, numpy as np, sys, mathutils, math
a=sys.argv[sys.argv.index("--")+1:]; GEN, RIG, OUT = a[0], a[1], a[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GEN); body=[o for o in bpy.context.selected_objects if o.type=='MESH'][0]
for o in bpy.context.view_layer.objects: o.select_set(False)
bpy.context.view_layer.objects.active=body; body.select_set(True); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
me=body.data; co=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3)
s=1.5/(co[:,2].max()-co[:,2].min()); co*=s; co[:,2]-=co[:,2].min(); co[:,0]-=(co[:,0].max()+co[:,0].min())/2
me.vertices.foreach_set("co",co.ravel()); me.update()
m=bpy.data.materials.new("clay"); m.use_nodes=True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0.6,0.6,0.6,1); m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value=0.55; m.blend_method='BLEND'
me.materials.clear(); me.materials.append(m)
bpy.ops.import_scene.gltf(filepath=RIG)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for o in [o for o in bpy.data.objects if o.type=='MESH' and o!=body]: bpy.data.objects.remove(o)
red=bpy.data.materials.new("red"); red.use_nodes=True; red.node_tree.nodes["Principled BSDF"].inputs["Emission"].default_value=(1,0,0,1); red.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=5
for b in arm.data.bones:
    h=arm.matrix_world@b.head_local; t=arm.matrix_world@b.tail_local; d=t-h
    bpy.ops.mesh.primitive_cylinder_add(radius=0.006,depth=d.length,location=(h+t)/2); c=bpy.context.object
    c.rotation_euler=d.to_track_quat('Z','Y').to_euler(); c.data.materials.append(red)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.012,location=h); bpy.context.object.data.materials.append(red)
for z in np.arange(0,1.61,0.1):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0.4,z)); g=bpy.context.object; g.scale=(1.2,0.001,0.0015); g.data.materials.append(red)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.render.resolution_x=600; sc.render.resolution_y=700
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes["Background"].inputs[1].default_value=1.0
for name,rot,loc in (("front",(math.pi/2,0,0),(0,-5,0.8)),("side",(math.pi/2,0,math.pi/2),(5,0,0.8))):
    cd=bpy.data.cameras.new(name); cd.type='ORTHO'; cd.ortho_scale=1.75; cam=bpy.data.objects.new(name,cd); sc.collection.objects.link(cam); cam.location=loc; cam.rotation_euler=rot; sc.camera=cam
    sc.render.filepath=f"{OUT}_{name}.png"; bpy.ops.render.render(write_still=True)
