import bpy, sys, math, mathutils
a=sys.argv[sys.argv.index("--")+1:]; glb, out, mode = a[0], a[1], a[2]   # mode: color|clay
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
dg=bpy.context.evaluated_depsgraph_get()
pts=[o.matrix_world@mathutils.Vector(c) for o in objs for c in o.bound_box]
mn=mathutils.Vector([min(p[i] for p in pts) for i in range(3)]); mx=mathutils.Vector([max(p[i] for p in pts) for i in range(3)])
print("BOUNDS", tuple(round(v,3) for v in mn), tuple(round(v,3) for v in mx), "tris", sum(len(o.data.polygons) for o in objs))
if mode=="clay":
    m=bpy.data.materials.new("clay"); m.use_nodes=True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0.55,0.55,0.55,1)
    for o in objs:
        o.data.materials.clear(); o.data.materials.append(m)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=48; sc.cycles.device='CPU'
sc.render.resolution_x=sc.render.resolution_y=900; sc.render.film_transparent=False
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(0.22,0.22,0.24,1); w.node_tree.nodes["Background"].inputs[1].default_value=0.8
h=mx.z-mn.z; ctr=(mn+mx)/2
headc=mathutils.Vector((ctr.x,ctr.y,mx.z-0.22*h))
def light(name,loc,e):
    L=bpy.data.lights.new(name,'AREA'); L.energy=e; L.size=3; ob=bpy.data.objects.new(name,L); sc.collection.objects.link(ob); ob.location=loc
    ob.rotation_euler=(headc-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler()
for i,(az,tag,full) in enumerate([(30,"ref",True),(72.3,"alt",True),(30,"refhead",False),(72.3,"althead",False)]):
    for ob in [o for o in sc.objects if o.type in('CAMERA','LIGHT')]: bpy.data.objects.remove(ob)
    target = ctr if full else headc
    d = (h*2.2 if full else h*0.95)
    # front assumed -Y after glTF import; azimuth toward character's right (-X)
    az_r=math.radians(az); el=math.radians(15)
    loc=target+mathutils.Vector((-math.sin(az_r)*math.cos(el), -math.cos(az_r)*math.cos(el), math.sin(el)))*d
    cd=bpy.data.cameras.new("c"); cd.lens=84.7; cam=bpy.data.objects.new("c",cd); sc.collection.objects.link(cam); cam.location=loc
    cam.rotation_euler=(target-loc).to_track_quat('-Z','Y').to_euler(); sc.camera=cam
    light("k",target+mathutils.Vector((-2,-3,3)),600*h*h); light("f",target+mathutils.Vector((3,-2,1)),200*h*h)
    sc.render.filepath=f"{out}_{tag}.png"; bpy.ops.render.render(write_still=True)
