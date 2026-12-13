"""ENV-004 W004/W005 comparison frames (Fable). Blender Cycles renders of the two exported GLBs. Not Godot frames.

  blender -b --factory-startup --python-exit-code 1 -P render_workbench_w005.py -- <w004.glb> <w005.glb> <out_dir> [samples] [only]

Both benches stand in every pair frame under the same light: W004 on the left, W005 on the right, 1.9 m apart,
unturned, on a plain sand-coloured ground. The light rig, the view transform and the native camera are those of
../../ENV-005/scripts/render_pine_pb002.py, so the frames compare with the tree packets.

Cameras, all orthographic (Godot to Blender (x, y, z) -> (x, -z, y)):
  front    39.8 degrees down, looking along Godot -Z (the bench's front faces the camera): the playable camera
  painted  39.8 degrees down, the camera turned 30 degrees towards Godot -X: the bench's left end and front show, as
           in the painting. The angle is an estimate from the painting, not a measured camera
  alt      25 degrees down from the back right (yaw 140 degrees): the back and right end

Frames (name, size, scale):
  pair_{neutral,warm}_{front,painted}    460 by 240 px at 112.5 px per metre: W004 left, W005 right
  mask_{front,painted}                   the same pair, each part and material as a flat colour (see MASK), for
                                         per-part colour statistics (no light, no ground)
  close_{neutral,warm}_{w004,w005}       720 by 560 px at 450 px per metre, painted angle, one bench
  w005_{clay,color}_{ref,alt}            720 by 600 px at 450 px per metre, neutral light: the painted angle and alt
  w004_{clay,color}_{ref,alt}            the same for W004 (clay is the same mesh: a geometry check by eye)

Lights (render_pine_pb002.py, E054 values). Neutral: a white sun of strength pi from the native sun's direction
(Godot rotation (-50, -109, 0), 4.8 degrees wide) and a uniform white ambient of 0.5. Warm: that sun in ffe2b7 at
1.41 x pi, a shadowless fill from (-19, 13, 0) in ffdfb8 at 0.24 x pi, world a gradient of the native sky colours at
0.64 x 0.75. ASSUMED: a Godot light of energy 1 equals a Blender sun of strength pi. Standard view transform, no
Filmic, no SSAO, no fog. Ground: a stand-in sand albedo d2b48c (not the camp's ground material).
Cycles samples every texture at full resolution and filters per pixel: these frames show the filtered result, not
Godot's mip selection (check_w005_mips.py covers that).
Writes w005_frame_layout.json: per frame, the pixel of each bench's pivot and of named points on it.
"""
import bpy, sys, os, math, json, hashlib
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
GLB4, GLB5, OUT = argv[0], argv[1], argv[2]
SAMPLES = int(argv[3]) if len(argv) > 3 else 96
ONLY = [v for v in (argv[4] if len(argv) > 4 else "").split(",") if v]
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def g2b(x, y, z):
    return Vector((x, -z, y))


def lin(hexs):
    c = [int(hexs[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = False
sc.cycles.seed = 0
sc.cycles.pixel_filter_type = "BLACKMAN_HARRIS"
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
sc.view_settings.exposure = 0.0
sc.view_settings.gamma = 1.0
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"


def flat(name, colour, rough=0.8):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*colour, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = rough
    return m


def emit(name, colour):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (*colour, 1)
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
    return m


def load(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in new if o.parent is None]
    assert len(roots) == 1, [o.name for o in roots]
    for o in new:
        assert max(abs(o.matrix_world[i][j] - (i == j)) for i in range(4) for j in range(4)) < 1e-6, o.name
    return roots[0], [o for o in new if o.type == "MESH"]


ROOT, SRC = {}, {}
for key, path in (("w004", GLB4), ("w005", GLB5)):
    ROOT[key], SRC[key] = load(path)
orig = {o: [s.material for s in o.material_slots] for ms in SRC.values() for o in ms}
clay = flat("clay", (0.55, 0.55, 0.55))
clay.node_tree.nodes["Principled BSDF"].inputs["Specular"].default_value = 0.2

# mask colours per part and material (sRGB, Standard view: emission 1 renders as the colour itself)
MASK = {("Top", "workbench_wood"): "ff0000", ("Frame", "workbench_wood"): "00ff00", ("Tray", "workbench_wood"): "0000ff",
        ("Tools", "workbench_wood"): "ffff00", ("Tools", "workbench_metal"): "ff00ff", ("Vise", "workbench_metal"): "00ffff",
        ("Cup", "workbench_metal"): "ff8000", ("Cloth", "workbench_cloth"): "8000ff"}
mask_mats = {k: emit("mask_%s_%s" % k, lin(v)) for k, v in MASK.items()}
black_e = emit("mask_black", (0, 0, 0))


def part_of(o):
    return o.name.split(".")[0].rsplit("_", 1)[1]


bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
ground = bpy.context.active_object
sand = flat("ground_sand", lin("d2b48c"), 0.9)
ground.data.materials.append(sand)

world = bpy.data.worlds.new("ambient")
world.use_nodes = True
wn = world.node_tree
bg = wn.nodes["Background"]
back = wn.nodes.new("ShaderNodeBackground")
back.inputs[0].default_value = (0.03, 0.03, 0.03, 1)
mixs, path_ = wn.nodes.new("ShaderNodeMixShader"), wn.nodes.new("ShaderNodeLightPath")
wn.links.new(path_.outputs["Is Camera Ray"], mixs.inputs[0])
wn.links.new(bg.outputs[0], mixs.inputs[1])
wn.links.new(back.outputs[0], mixs.inputs[2])
wn.links.new(mixs.outputs[0], wn.nodes["World Output"].inputs[0])
sc.world = world


def math_node(op, a, b=None):
    n = wn.nodes.new("ShaderNodeMath")
    n.operation = op
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            wn.links.new(v, n.inputs[i])
    return n.outputs[0]


def mix_rgb(fac, a, b):
    n = wn.nodes.new("ShaderNodeMixRGB")
    n.blend_type = "MIX"
    if isinstance(fac, (int, float)):
        n.inputs["Fac"].default_value = fac
    else:
        wn.links.new(fac, n.inputs["Fac"])
    for key, v in (("Color1", a), ("Color2", b)):
        if isinstance(v, tuple):
            n.inputs[key].default_value = (*v, 1)
        else:
            wn.links.new(v, n.inputs[key])
    return n


tc = wn.nodes.new("ShaderNodeTexCoord")
sep = wn.nodes.new("ShaderNodeSeparateXYZ")
wn.links.new(tc.outputs["Generated"], sep.inputs[0])
zc = math_node("MAXIMUM", math_node("MINIMUM", sep.outputs["Z"], 1.0), -1.0)
c = math_node("DIVIDE", math_node("ARCSINE", zc), math.pi / 2.0)
up = math_node("SUBTRACT", 1.0, math_node("POWER", math_node("SUBTRACT", 1.0, math_node("MAXIMUM", c, 0.0)), 1.0 / 0.15))
dn = math_node("SUBTRACT", 1.0, math_node("POWER", math_node("SUBTRACT", 1.0, math_node("MAXIMUM", math_node("MULTIPLY", c, -1.0), 0.0)), 1.0 / 0.02))
sky = mix_rgb(up, lin("d2dbca"), lin("7b9eae"))
gnd = mix_rgb(dn, lin("adb49b"), lin("675c3c"))
both = mix_rgb(math_node("GREATER_THAN", sep.outputs["Z"], 0.0), gnd.outputs[0], sky.outputs[0])
ambient = mix_rgb(0.0, (1.0, 1.0, 1.0), both.outputs[0])
wn.links.new(ambient.outputs[0], bg.inputs[0])

sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sc.collection.objects.link(sun)


def godot_dir(rx, ry):
    return Matrix.Rotation(math.radians(ry), 3, "Y") @ Matrix.Rotation(math.radians(rx), 3, "X") @ Vector((0, 0, -1))


sun.rotation_euler = g2b(*godot_dir(-50, -109)).to_track_quat("-Z", "Y").to_euler()
sun.data.angle = math.radians(4.8)
fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "SUN"))
sc.collection.objects.link(fill)
fill.rotation_euler = g2b(*godot_dir(-19, 13)).to_track_quat("-Z", "Y").to_euler()
fill.data.color = lin("ffdfb8")
fill.data.cycles.cast_shadow = False


def light(kind):
    if kind == "warm":
        sun.data.color = lin("ffe2b7")
        sun.data.energy = 1.41 * math.pi
        fill.data.energy = 0.24 * math.pi
        ambient.inputs["Fac"].default_value = 1.0
        bg.inputs[1].default_value = 0.64 * 0.75
    else:
        sun.data.color = (1, 1, 1)
        sun.data.energy = math.pi
        fill.data.energy = 0.0
        ambient.inputs["Fac"].default_value = 0.0
        bg.inputs[1].default_value = 0.5


cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.clip_end = 400
sc.collection.objects.link(cam)
sc.camera = cam


def view_dir(down_deg, yaw_deg):
    """unit vector from the target to the camera: yaw turns the camera from Godot +Z towards +X"""
    a, y = math.radians(down_deg), math.radians(yaw_deg)
    return g2b(math.cos(a) * math.sin(y), math.sin(a), math.cos(a) * math.cos(y)).normalized()


DIRS = {"front": view_dir(39.8, 0.0), "painted": view_dir(39.8, -30.0), "alt": view_dir(25.0, 140.0)}
NAT = 112.5
layout = {}
state = {}


def aim(view, target, w, h, ppm):
    d = DIRS[view]
    q = (-d).to_track_quat("-Z", "Y")
    cam.location = Vector(target) + d * 40
    cam.rotation_euler = q.to_euler()
    cam.data.ortho_scale = max(w, h) / ppm
    state.update(target=Vector(target), right=q @ Vector((1, 0, 0)), up=q @ Vector((0, 1, 0)), w=w, h=h, ppm=ppm, view=view)


def pixel(p):
    rel = Vector(p) - state["target"]
    return [round(state["w"] / 2 + rel.dot(state["right"]) * state["ppm"], 1),
            round(state["h"] / 2 - rel.dot(state["up"]) * state["ppm"], 1)]


# named points on a bench (Blender metres, pivot at the origin), projected into every frame's layout
TOP_Z = 0.740
POINTS = {"top_centre": (0.0, 0.05, TOP_Z), "top_front_edge": (-0.05, -0.45, TOP_Z - 0.02),
          "hammer_handle": (-0.40, -0.03, TOP_Z + 0.04), "tray_front": (0.36, 0.07, TOP_Z + 0.09),
          "apron_front": (0.10, -0.39, 0.535), "stretcher": (0.0, -0.05, 0.18), "leg_front_left": (-0.465, -0.40, 0.30),
          "wrench": (-0.06, -0.43, 0.30), "vise": (0.45, -0.52, 0.66), "cloth_hang": (-0.36, -0.47, 0.55),
          "ground_right": (0.80, -0.20, 0.0)}


def want(name):
    return not ONLY or name in ONLY


def set_mode(kind):
    for o, mats in orig.items():
        for i, m in enumerate(mats):
            if kind == "clay":
                o.material_slots[i].material = clay
            elif kind == "mask":
                o.material_slots[i].material = mask_mats.get((part_of(o), m.name.split(".")[0]), black_e)
            else:
                o.material_slots[i].material = m


def shot(name, kind, benches):
    """benches: (key, Blender x offset). Renders the frame and records its layout."""
    layout[name] = {"px_per_m": state["ppm"], "size_px": [state["w"], state["h"]], "view": state["view"],
                    "benches": {k: {"pivot_px": pixel((x, 0, 0)),
                                    "points_px": {n: pixel((p[0] + x, p[1], p[2])) for n, p in POINTS.items()}}
                                for k, x in benches}}
    if not want(name):
        return
    for k in ROOT:
        ROOT[k].location = (0, 0, 0)
        for o in SRC[k]:
            o.hide_render = True
    for k, x in benches:
        ROOT[k].location = (x, 0, 0)
        for o in SRC[k]:
            o.hide_render = False
    bpy.context.view_layer.update()
    ground.hide_render = kind == "mask"
    back.inputs[0].default_value = (0, 0, 0, 1) if kind == "mask" else (0.03, 0.03, 0.03, 1)
    if kind == "mask":
        sc.cycles.samples, sc.render.filter_size = 16, 0.01
        bg.inputs[1].default_value = 0.0
        sun.data.energy = fill.data.energy = 0.0
    else:
        sc.cycles.samples, sc.render.filter_size = SAMPLES, 1.5
        light("warm" if kind == "warm" else "neutral")
    set_mode("clay" if kind == "clay" else ("mask" if kind == "mask" else "color"))
    sc.render.resolution_x, sc.render.resolution_y = state["w"], state["h"]
    sc.render.resolution_percentage = 100
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, state["w"], state["h"], "ortho scale %.4f m" % cam.data.ortho_scale)


PAIR = [("w004", -0.95), ("w005", 0.95)]
for view in ("front", "painted"):
    for kind in ("neutral", "warm", "mask"):
        aim(view, (0.0, 0.0, 0.45), 460, 240, NAT)
        shot("%s_%s" % ("pair_" + kind if kind != "mask" else "mask", view), kind, PAIR)
for key in ("w004", "w005"):
    for kind in ("neutral", "warm"):
        aim("painted", (0.0, 0.0, 0.50), 720, 560, 450.0)
        shot("close_%s_%s" % (kind, key), kind, [(key, 0.0)])
    for kind in ("clay", "color"):
        for view, name in (("painted", "ref"), ("alt", "alt")):
            aim(view, (0.0, 0.0, 0.50), 720, 600, 450.0)
            shot("%s_%s_%s" % (key, kind, name), kind, [(key, 0.0)])
with open(os.path.join(OUT, "w005_frame_layout.json"), "w") as fh:
    json.dump({"samples": SAMPLES,
               "glb_sha256": {k: hashlib.sha256(open(p, "rb").read()).hexdigest() for k, p in (("w004", GLB4), ("w005", GLB5))},
               "mask_colours_srgb": {"%s/%s" % k: v for k, v in MASK.items()},
               "note": "pixels are x from the left, y from the top; points are on each bench at its own offset",
               "points_blender_m": POINTS, "frames": layout}, fh, indent=1)
