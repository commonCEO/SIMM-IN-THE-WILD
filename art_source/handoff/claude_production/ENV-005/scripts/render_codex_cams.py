"""ENV-005 renders at Codex's native pine cameras (Fable, for P002). Same neutral rig as
../../ENV-003/scripts/render_tree.py (one sun, flat grey world, grey ground, Standard view, no denoise), but the two
orthographic cameras Codex gave in c33c2ec, relative to the pine base, converted from Godot Y-up to Blender Z-up
(Godot (x, y, z) = Blender (x, -z, y)):
  close: Godot position (4, 11.5, 12), target (0, 2.4, 0), orthographic size 6.5  -> about 35.7 degrees down
  low:   Godot position (4, 4, 8),     target (0, 2.4, 0), orthographic size 6.5  -> about 10 degrees down
(Codex gave the orthographic size for the close camera; the low one uses the same size.) Square frames, so the
orthographic size is the frame height in metres, as Godot's default keep-height size.

  blender -b --factory-startup --python-exit-code 1 -P render_codex_cams.py -- <glb> <out_dir> <prefix> [res] [samples]
Writes <prefix>_{clay,color}_{close,low}.png.
"""
import bpy, sys, os, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT, PRE = argv[0], argv[1], argv[2]
RES = int(argv[3]) if len(argv) > 3 else 1000
SAMPLES = int(argv[4]) if len(argv) > 4 else 96
ONLY = [v for v in os.environ.get("RENDER_ONLY", "").split(",") if v]   # working aid, e.g. RENDER_ONLY=color_close
os.makedirs(OUT, exist_ok=True)


def g2b(x, y, z):
    return Vector((x, -z, y))


CAMS = {"close": (g2b(4, 11.5, 12), g2b(0, 2.4, 0), 6.5), "low": (g2b(4, 4, 8), g2b(0, 2.4, 0), 6.5)}

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=GLB)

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
clay = bpy.data.materials.new("clay")
clay.use_nodes = True
clay.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.55, 0.55, 0.55, 1)
clay.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
clay.node_tree.nodes["Principled BSDF"].inputs["Specular"].default_value = 0.2

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.clip_end = 200
sc.collection.objects.link(cam)
sc.camera = cam
for view, (pos, tgt, size) in CAMS.items():
    cam.location = pos
    cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = size
    d = tgt - pos
    print("CAM", view, "elevation", round(math.degrees(math.asin(-d.z / d.length)), 2))
    for mode in ("clay", "color"):
        if ONLY and f"{mode}_{view}" not in ONLY:
            continue
        bpy.context.view_layer.material_override = clay if mode == "clay" else None
        sc.render.filepath = os.path.join(OUT, f"{PRE}_{mode}_{view}.png")
        bpy.ops.render.render(write_still=True)
