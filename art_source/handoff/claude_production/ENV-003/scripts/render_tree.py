"""ENV-003 neutral review renders (Fable). Renders the GLB as exported, not the working scene.

  blender -b --factory-startup --python-exit-code 1 -P render_tree.py -- <glb> <out_dir> <prefix> [res] [samples] [box] [views]

views (optional, added for T001): "name:az:el;name:az:el" replaces the three default views below.
box (optional, added for B003): "x0,y0,z0,x1,y1,z1" in Blender metres. Frames the cameras on this fixed box instead
of the model's own bounds, so two models rendered with the same box share exactly the same cameras.

Views (Blender Z-up): front (from -Y, 8 deg up), ref (reference-like game angle, from -Y, 42 deg down),
alt (from +X+Y, 22 deg up). Modes: clay (uniform grey diffuse override) and color (exported materials).
Neutral light: one sun plus a flat grey world, plain grey ground, Standard view transform, no denoise,
no depth of field, no bloom.
"""
import bpy, sys, os, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT, PRE = argv[0], argv[1], argv[2]
RES = int(argv[3]) if len(argv) > 3 else 720
SAMPLES = int(argv[4]) if len(argv) > 4 else 64
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=GLB)
meshes = [o for o in sc.objects if o.type == "MESH"]
pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
if len(argv) > 5:
    b = [float(t) for t in argv[5].split(",")]
    mn, mx = Vector(b[:3]), Vector(b[3:])
ctr = (mn + mx) / 2
rad = (mx - mn).length / 2

sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = False
sc.render.resolution_x = sc.render.resolution_y = RES
sc.render.film_transparent = False
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"

world = bpy.data.worlds.new("neutral")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.44, 0.47, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.55
sc.world = world

sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 2.4
sun.data.angle = math.radians(4)
sun.data.color = (1.0, 0.98, 0.95)
sun.rotation_euler = (math.radians(42), 0, math.radians(-35))
sc.collection.objects.link(sun)

bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
ground = bpy.context.active_object
gm = bpy.data.materials.new("ground")
gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.16, 0.16, 0.16, 1)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
ground.data.materials.append(gm)

clay = bpy.data.materials.new("clay")
clay.use_nodes = True
clay.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.55, 0.55, 0.55, 1)
clay.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
clay.node_tree.nodes["Principled BSDF"].inputs["Specular"].default_value = 0.2

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.lens = 50
sc.collection.objects.link(cam)
sc.camera = cam
fov = 2 * math.atan(18 / 50)

VIEWS = {"front": (-90, 8), "ref": (-90, 42), "alt": (40, 22)}
if len(argv) > 6:   # optional views "name:az:el;..." (added for tent T001: a reference-matched 3/4 angle)
    VIEWS = {n: (float(a_), float(e_)) for n, a_, e_ in (v.split(":") for v in argv[6].split(";"))}
for view, (az, el) in VIEWS.items():
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
    dist = rad / math.sin(fov / 2) * 1.02
    cam.location = ctr + d * dist
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    for mode in ("clay", "color"):
        bpy.context.view_layer.material_override = clay if mode == "clay" else None
        # keep the ground grey in both modes
        sc.render.filepath = os.path.join(OUT, f"{PRE}_{mode}_{view}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDERED", sc.render.filepath)
