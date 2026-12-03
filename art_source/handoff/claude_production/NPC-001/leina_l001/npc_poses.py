import bpy, math, mathutils, sys
out=sys.argv[sys.argv.index("--")+1]
sc=bpy.context.scene; arm=bpy.data.objects["leina_rig"]; body=bpy.data.objects["leina_skinned_character"]
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.device='CPU'; sc.render.resolution_x=sc.render.resolution_y=520
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(0.24,0.24,0.26,1); w.node_tree.nodes["Background"].inputs[1].default_value=0.8
clay=bpy.data.materials.new("clay"); clay.use_nodes=True; clay.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0.55,0.55,0.55,1)
orig=[s.material for s in body.material_slots]
def cam(az,el,tz,d):
    for o in [o for o in sc.objects if o.type in('CAMERA','LIGHT')]: bpy.data.objects.remove(o)
    tgt=mathutils.Vector((0,0,tz)); a=math.radians(az); e=math.radians(el)
    cd=bpy.data.cameras.new("c"); cd.lens=84.7; c=bpy.data.objects.new("c",cd); sc.collection.objects.link(c)
    c.location=tgt+mathutils.Vector((-math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*d; c.rotation_euler=(tgt-c.location).to_track_quat('-Z','Y').to_euler(); sc.camera=c
    for nm,loc,en in (("k",(-2,-3,3.5),900),("f",(3,-2,1.5),300),("b",(1,3,3),400)):
        L=bpy.data.lights.new(nm,'AREA'); L.energy=en; L.size=3; ob=bpy.data.objects.new(nm,L); sc.collection.objects.link(ob); ob.location=loc; ob.rotation_euler=(tgt-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler()
def setmat(m):
    for i,s in enumerate(body.material_slots): s.material = clay if m=="clay" else orig[i]
def rest():
    arm.animation_data.action=None
    for p in arm.pose.bones: p.location=(0,0,0); p.rotation_quaternion=(1,0,0,1*0+1) if False else (1,0,0,0); p.rotation_euler=(0,0,0); p.scale=(1,1,1)
shots=[("front",0,8,0.75,4.6),("q34",30,12,0.75,4.6),("back",180,8,0.75,4.6),("face",25,8,1.25,1.5)]
for m in ("color","clay"):
    setmat(m); rest()
    for n,az,el,tz,d in shots: cam(az,el,tz,d); sc.frame_set(0); sc.render.filepath=f"{out}_{m}_{n}.png"; bpy.ops.render.render(write_still=True)
setmat("color")
for act,frames in (("idle",(0,30,60)),("talk",(0,15,30,45))):
    arm.animation_data.action=bpy.data.actions[act]
    for f in frames: cam(30,10,0.75,4.6); sc.frame_set(f); sc.render.filepath=f"{out}_anim_{act}{f:02d}.png"; bpy.ops.render.render(write_still=True)
