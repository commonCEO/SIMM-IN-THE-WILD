"""ENV-003 paint-only view (Fable): the base colour of every material as flat emission, at Codex's close camera.

  blender -b --factory-startup --python-exit-code 1 -P render_albedo_close.py -- <glb> <out.png> [res]

No light, no shadow, no normal map: what is left is the paint and which surfaces show. Used with
crown_detail_contrast.py to tell the contrast the paint carries apart from the contrast shape and light add.
Same orthographic camera as ../../ENV-005/scripts/render_codex_cams.py "close" (Godot position (4, 11.5, 12),
target (0, 2.4, 0), size 6.5 m, about 35.7 degrees down). Standard view transform, grey background.
"""
import bpy, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT = argv[0], argv[1]
RES = int(argv[2]) if len(argv) > 2 else 1100


def g2b(x, y, z):
    return Vector((x, -z, y))


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=GLB)
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 12
sc.cycles.use_denoising = False
sc.cycles.seed = 0
sc.render.resolution_x = sc.render.resolution_y = RES
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
world = bpy.data.worlds.new("flat")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.2, 0.2, 0.2, 1)
sc.world = world
for m in bpy.data.materials:
    if not m.use_nodes:
        continue
    nt = m.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    em = nt.nodes.new("ShaderNodeEmission")
    if bsdf and bsdf.inputs["Base Color"].links:
        nt.links.new(bsdf.inputs["Base Color"].links[0].from_socket, em.inputs[0])
    elif bsdf:
        em.inputs[0].default_value = bsdf.inputs["Base Color"].default_value
    nt.links.new(em.outputs[0], out.inputs["Surface"])
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.clip_end = 200
cam.data.ortho_scale = 6.5
sc.collection.objects.link(cam)
sc.camera = cam
pos, tgt = g2b(4, 11.5, 12), g2b(0, 2.4, 0)
cam.location = pos
cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("ALBEDO_RENDERED", OUT)
