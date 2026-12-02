import bpy, math, mathutils, sys
out=sys.argv[sys.argv.index("--")+1]
sc=bpy.context.scene; arm=bpy.data.objects["SimmRig"]
sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.device='CPU'; sc.render.resolution_x=sc.render.resolution_y=420
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(0.25,0.25,0.27,1)
for o in [o for o in sc.objects if o.type in ('CAMERA','LIGHT')]: bpy.data.objects.remove(o)
tgt=mathutils.Vector((0,0,0.72)); az=math.radians(30); el=math.radians(12); d=4.2
cd=bpy.data.cameras.new("c"); cd.lens=84.7; cam=bpy.data.objects.new("c",cd); sc.collection.objects.link(cam)
cam.location=tgt+mathutils.Vector((-math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)))*d
cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler(); sc.camera=cam
for nm,loc,e in (("k",(-2,-3,3.5),900),("f",(3,-2,1.5),300),("b",(1,3,3),300)):
    L=bpy.data.lights.new(nm,'AREA'); L.energy=e; L.size=3; ob=bpy.data.objects.new(nm,L); sc.collection.objects.link(ob); ob.location=loc
    ob.rotation_euler=(tgt-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler()
shots=[("rest",None,0),("idle",'idle',45),("walk",'walk',0),("walk",'walk',6),("walk",'walk',12),("walk",'walk',18),("gather",'gather',0),("gather",'gather',8),("gather",'gather',14),("gather",'gather',20)]
for i,(lab,act,f) in enumerate(shots):
    arm.animation_data.action = bpy.data.actions[act] if act else None
    if not act:
        for pb in arm.pose.bones: pb.location=(0,0,0); pb.rotation_euler=(0,0,0); pb.rotation_quaternion=(1,0,0,0)
    sc.frame_set(f); sc.render.filepath=f"{out}_{i:02d}_{lab}{f}.png"; bpy.ops.render.render(write_still=True)
