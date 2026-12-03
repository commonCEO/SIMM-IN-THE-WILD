import bpy, math, mathutils, sys
a=sys.argv[sys.argv.index("--")+1:]; out=a[0]
sc=bpy.context.scene; arm=bpy.data.objects["SimmRig"]
sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.use_denoising=True; sc.render.resolution_x=sc.render.resolution_y=320
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(0.25,0.25,0.27,1)
for o in [o for o in sc.objects if o.type in ('CAMERA','LIGHT')]: bpy.data.objects.remove(o)
tgt=mathutils.Vector((0,0,0.70)); az=math.radians(55); el=math.radians(10); d=4.4
cd=bpy.data.cameras.new("c"); cd.lens=84.7; cam=bpy.data.objects.new("c",cd); sc.collection.objects.link(cam)
cam.location=tgt+mathutils.Vector((-math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)))*d
cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler(); sc.camera=cam
for nm,loc,e in (("k",(-2,-3,3.5),900),("f",(3,-2,1.5),300),("b",(1,3,3),300)):
    L=bpy.data.lights.new(nm,'AREA'); L.energy=e; L.size=3; ob=bpy.data.objects.new(nm,L); sc.collection.objects.link(ob); ob.location=loc
    ob.rotation_euler=(tgt-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler()
i=0
for act,frames in (("walk",range(0,24,2)),("gather",range(0,24,3)),("idle",range(0,90,10))):
    arm.animation_data.action=bpy.data.actions[act]
    for f in frames:
        sc.frame_set(f); sc.render.filepath=f"{out}_{i:03d}_{act}{f:02d}.png"; bpy.ops.render.render(write_still=True); i+=1
