"""ENV-005 TIP-G001 clay renders (Fable). Same neutral rig as render_codex_cams.py (one sun, flat grey world, grey
ground, Standard view, no denoise, one clay material on everything) and Codex's two agreed camera directions
(close about 35.7 degrees down, low about 10 degrees down). Framing comes from the BASELINE build info, so baseline
and candidate get identical cameras.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P render_tip_gate.py -- <glb> <baseline_build_info.json> <out_dir> <prefix> [res] [samples]

Writes <prefix>_<view>.png for:
  close, low            agreed directions, orthographic, framed on the branch (1.15 x its projected size)
  close_game, low_game  the exact agreed cameras (target 0, 2.4, 0 Godot, orthographic 6.5 m), 1000 px: gameplay size
  detail_close, detail_low  agreed directions, orthographic 0.60 m, centred on the long spray's tips (mean of their mid and end points)
and <prefix>_views.json with each view's orthographic size and the branch's bounding box in pixels.
"""
import bpy, sys, os, math, json
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, INFO, OUT, PRE = argv[0], argv[1], argv[2], argv[3]
RES = int(argv[4]) if len(argv) > 4 else 1000
SAMPLES = int(argv[5]) if len(argv) > 5 else 96
os.makedirs(OUT, exist_ok=True)
info = json.load(open(INFO))


def g2b(x, y, z):
    return Vector((x, -z, y))


AGREED = {"close": (g2b(4, 11.5, 12), g2b(0, 2.4, 0)), "low": (g2b(4, 4, 8), g2b(0, 2.4, 0))}
bmin, bmax = Vector(info["bounds_blender"]["min"]), Vector(info["bounds_blender"]["max"])
corners = [Vector((x, y, z)) for x in (bmin.x, bmax.x) for y in (bmin.y, bmax.y) for z in (bmin.z, bmax.z)]
ends = [(Vector(l["P2"]) + Vector(l["P3"])) / 2 for l in info["lobes"] if l["spray"] == 0]
tip_c = sum(ends, Vector()) / len(ends)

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
bpy.context.view_layer.material_override = clay

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.clip_end = 200
sc.collection.objects.link(cam)
sc.camera = cam


def aim(direction, target, size):
    cam.location = target - direction * 20.0
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = size


views = {}
for name, (pos, tgt) in AGREED.items():
    dv = (tgt - pos).normalized()
    rot = dv.to_track_quat("-Z", "Y").to_matrix()
    right, upv = rot.col[0], rot.col[1]
    xs = [c.dot(right) for c in corners]
    ys = [c.dot(upv) for c in corners]
    mid = (bmin + bmax) / 2
    size = 1.15 * max(max(xs) - min(xs), max(ys) - min(ys))
    views[name] = (dv, mid, size)
    views[f"{name}_game"] = (dv, tgt, 6.5)
    views[f"detail_{name}"] = (dv, tip_c, 0.60)
from bpy_extras.object_utils import world_to_camera_view
boxes = {}
for view, (dv, tgt, size) in views.items():
    aim(dv, tgt, size)
    bpy.context.view_layer.update()
    pc = [world_to_camera_view(sc, cam, c) for c in corners]
    boxes[view] = [round(min(p.x for p in pc) * RES), round((1 - max(p.y for p in pc)) * RES),
                   round(max(p.x for p in pc) * RES), round((1 - min(p.y for p in pc)) * RES)]
    sc.render.filepath = os.path.join(OUT, f"{PRE}_{view}.png")
    bpy.ops.render.render(write_still=True)
    print("VIEW", view, "ortho", round(size, 3), "target", [round(c, 3) for c in tgt], "box_px", boxes[view])
json.dump({"res": RES, "branch_box_px": boxes, "ortho_m": {v: round(x[2], 4) for v, x in views.items()}},
          open(os.path.join(OUT, f"{PRE}_views.json"), "w"), indent=1)
