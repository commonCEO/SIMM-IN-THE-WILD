"""ENV-004 look demo (Fable). Offline Blender preview of the concept lighting that Codex's Godot look pass aims at:
warm low sun with soft shadows, warm sky fill, Filmic, matte response, light glare. It is NOT the game renderer and
proves nothing about Godot; it shows how the same GLB reads under concept-style light versus the neutral review rig.

  blender -b --factory-startup -P look_demo.py -- <glb> <out.png> neutral|concept [az el dist centre_z]

Camera defaults (bench, W003): azimuth -118, elevation 38, distance 3.3 m, aimed at height 0.42 m.
"""
import bpy, sys, math
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT, MODE = argv[0], argv[1], argv[2]
AZ, EL, DIST, CZ = [float(x) for x in argv[3:7]] if len(argv) >= 7 else (-118.0, 38.0, 3.3, 0.42)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=GLB)
sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.cycles.use_denoising = True
sc.render.resolution_x = sc.render.resolution_y = 600
# ground: warm sandy path
bpy.ops.mesh.primitive_plane_add(size=30)
g = bpy.context.active_object
gm = bpy.data.materials.new("g"); gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.42, 0.30, 0.17, 1)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
g.data.materials.append(gm)
w = bpy.data.worlds.new("w"); w.use_nodes = True; sc.world = w
bg = w.node_tree.nodes["Background"]
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
if MODE == "concept":
    # warm low key, big soft shadows, strong warm sky fill (lifted shadows), filmic, graded and bloomed
    bg.inputs[0].default_value = (0.80, 0.72, 0.60, 1); bg.inputs[1].default_value = 0.75
    sun.data.energy = 2.6; sun.data.color = (1.0, 0.80, 0.58); sun.data.angle = math.radians(18)
    sun.rotation_euler = (math.radians(50), 0, math.radians(-150))
    sc.view_settings.view_transform = "Filmic"; sc.view_settings.look = "Medium High Contrast"
    sc.view_settings.exposure = -0.1
    for m in bpy.data.materials:   # softer, more matte response (closer to a lambert-wrap toon setup)
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Specular"].default_value = min(n.inputs["Specular"].default_value, 0.2)
                    n.inputs["Roughness"].default_value = max(n.inputs["Roughness"].default_value, 0.6)
else:
    bg.inputs[0].default_value = (0.42, 0.44, 0.47, 1); bg.inputs[1].default_value = 0.55
    sun.data.energy = 2.4; sun.data.angle = math.radians(4)
    sun.rotation_euler = (math.radians(42), 0, math.radians(-35))
    sc.view_settings.view_transform = "Standard"
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 50
ctr = Vector((0, 0, CZ)); a, e = math.radians(AZ), math.radians(EL)
d = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
cam.location = ctr + d * DIST; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
if MODE == "concept":
    cam.data.dof.use_dof = True; cam.data.dof.focus_distance = DIST; cam.data.dof.aperture_fstop = 0.9
    sc.use_nodes = True; nt = sc.node_tree
    rl = nt.nodes["Render Layers"]; comp = nt.nodes["Composite"]
    gl = nt.nodes.new("CompositorNodeGlare"); gl.glare_type = "FOG_GLOW"; gl.threshold = 0.7; gl.size = 8; gl.mix = -0.75
    hs = nt.nodes.new("CompositorNodeHueSat"); hs.inputs["Saturation"].default_value = 1.08
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"]); nt.links.new(gl.outputs["Image"], hs.inputs["Image"])
    nt.links.new(hs.outputs["Image"], comp.inputs["Image"])
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
