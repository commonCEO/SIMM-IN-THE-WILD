"""Pitch sweep (Fable): colour renders of one GLB from the close camera's direction at several pitches.

Same neutral rig, target, azimuth, distance and orthographic size as the close camera in render_codex_cams.py
(Godot position (4, 11.5, 12), target (0, 2.4, 0), orthographic size 6.5, about 35.7 degrees down). Only the angle
below the horizon changes. The question it answers: does a different camera pitch bring a tree's proportions in the
image closer to the approved reference, or do the proportions have to change in the asset.

  blender -b --factory-startup --python-exit-code 1 -P render_pitch_sweep.py -- <glb> <out_dir> <prefix> <pitches> [res] [samples]
<pitches>: comma separated degrees below the horizon, e.g. 20,28,35.7,45,55,65. Writes <prefix>_color_p<pitch>.png.

Two optional environment variables, for the scale check against the reference's characters:
  SWEEP_SCALE=<factor>          scales the imported tree uniformly about its base (a preview of a smaller envelope)
  SWEEP_PROXY=<height>,<offset> adds a plain stand-in figure of that height in metres (a cylinder body and a ball
                                head, no likeness, not an asset) <offset> metres to the camera's right of the tree
"""
import bpy, sys, os, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT, PRE = argv[0], argv[1], argv[2]
PITCHES = [float(v) for v in argv[3].split(",")]
RES = int(argv[4]) if len(argv) > 4 else 1000
SAMPLES = int(argv[5]) if len(argv) > 5 else 96
os.makedirs(OUT, exist_ok=True)


def g2b(x, y, z):
    return Vector((x, -z, y))


POS, TGT, SIZE = g2b(4, 11.5, 12), g2b(0, 2.4, 0), 6.5
D = POS - TGT
DIST = D.length
AZ = math.atan2(D.y, D.x)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=GLB)
SCALE = float(os.environ.get("SWEEP_SCALE", "1"))
if SCALE != 1:
    for o in [o for o in sc.objects if o.parent is None]:
        o.scale = [v * SCALE for v in o.scale]
        o.location = [v * SCALE for v in o.location]
PROXY = [float(v) for v in os.environ["SWEEP_PROXY"].split(",")] if os.environ.get("SWEEP_PROXY") else None

sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = False
sc.cycles.seed = 0
sc.render.resolution_x = sc.render.resolution_y = RES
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

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.clip_end = 200
cam.data.ortho_scale = SIZE
sc.collection.objects.link(cam)
sc.camera = cam
proxy = []
if PROXY:
    ph = PROXY[0]
    pm = bpy.data.materials.new("proxy")
    pm.use_nodes = True
    pm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.80, 0.52, 0.10, 1)
    pm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
    hr = 0.21 * ph                                   # a large head, as the game's characters have
    bpy.ops.mesh.primitive_cylinder_add(radius=0.15 * ph, depth=ph - 2 * hr, location=(0, 0, (ph - 2 * hr) / 2))
    proxy.append(bpy.context.active_object)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=hr, location=(0, 0, ph - hr))
    proxy.append(bpy.context.active_object)
    for o in proxy:
        o.data.materials.append(pm)
        bpy.ops.object.shade_smooth()
for p in PITCHES:
    e = math.radians(p)
    pos = TGT + Vector((math.cos(e) * math.cos(AZ), math.cos(e) * math.sin(AZ), math.sin(e))) * DIST
    cam.location = pos
    cam.rotation_euler = (TGT - pos).to_track_quat("-Z", "Y").to_euler()
    if proxy:
        right = (TGT - pos).to_track_quat("-Z", "Y") @ Vector((1, 0, 0))
        base = Vector((right.x, right.y, 0)).normalized() * PROXY[1]
        proxy[0].location = (base.x, base.y, proxy[0].location.z)
        proxy[1].location = (base.x, base.y, proxy[1].location.z)
    print("CAM pitch", p, "position", [round(v, 3) for v in pos])
    sc.render.filepath = os.path.join(OUT, f"{PRE}_color_p{p:g}.png")
    bpy.ops.render.render(write_still=True)
