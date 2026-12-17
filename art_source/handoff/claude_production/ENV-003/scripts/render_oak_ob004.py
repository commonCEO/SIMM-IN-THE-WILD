"""ENV-003 OB004 background oak frames (Fable). Blender Cycles renders of exported GLBs. Not Godot frames.

  blender -b --factory-startup --python-exit-code 1 -P render_oak_ob004.py -- <ob004.glb> <ob003.glb> <op007.glb> <out_dir> [samples] [only]

OB003, OB004 and OP007 are rendered one at a time on the same spot under the same camera and light. Cameras, all
orthographic (Godot to Blender (x, y, z) -> (x, -z, y)); yaw turns the camera from Godot +Z towards +X, which is the
same as turning the tree the other way, so the yaw frames stand for rotated copies:
  native   39.8 degrees down, yaw 0 (Codex's playable projection)
  side31   35 degrees down, yaw 31 (the 31 degree tent view)
  reverse  39.8 degrees down, yaw 180
  low      10 degrees down, yaw 0
Frames (name, size, scale):
  {ob003,ob004}_{clay,color,warm}_{native,side31,reverse,low}   420 by 560 px at 112.5 px per metre
  op007_{color,warm}_{native,side31}                            560 by 560 px at 112.5 px per metre, OP007 alone
  yaw_{ob003,ob004}_{color,mask}_{000..315}                     420 by 560 px at 112.5 px per metre, 39.8 degrees
                                     down, every 45 degrees of yaw; mask: wood red, leaves green, the supporting
                                     volume blue (the first 4,184 foliage triangles of both GLBs, which check_ob004.py
                                     finds identical), nothing else
  close_{ob003,ob004}_{clay,color,warm}_{native,low}            640 by 480 px at 300 px per metre: the cluster low_a
                                     (Blender (0.93, 0.37, 2.50), on the right rim in the native view)
  close_op007_{color,warm}_native                               640 by 480 px at 300 px per metre: OP007's front_left
                                     cluster (Blender (-0.68, -0.66, 2.36))
Lights and colour management as render_oak_op007.py: neutral, a white sun of strength pi from the native sun's
direction and a uniform white ambient of 0.5; approximate warm, the E054 values. Standard view transform. A dark
ground plane at z = 0; no stand-ins. Not a prediction of the Godot frame.
"""
import bpy, sys, os, math, json
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
GLB4, GLB3, GLBP, OUT = argv[0], argv[1], argv[2], argv[3]
SAMPLES = int(argv[4]) if len(argv) > 4 else 64
ONLY = [v for v in (argv[5] if len(argv) > 5 else "").split(",") if v]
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


def load(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in new if o.parent is None]
    assert len(roots) == 1, [o.name for o in roots]
    return roots[0], [o for o in new if o.type == "MESH"]



root4, mesh4 = load(GLB4)
root3, mesh3 = load(GLB3)
rootp, meshp = load(GLBP)
VOL = {"ob": 4184, "op": 14063}     # the supporting volume: the first foliage triangles (check_ob004.py, check_op007.py)
for ms, n_vol in ((mesh4, VOL["ob"]), (mesh3, VOL["ob"]), (meshp, VOL["op"])):
    for o in ms:     # a second slot with the same material holds the volume, so a mask can tell it apart
        if any("foliage" in s.material.name for s in o.material_slots):
            o.data.materials.append(o.material_slots[0].material)
            o.data.polygons.foreach_set("material_index", [1 if i < n_vol else 0 for i in range(len(o.data.polygons))])
            o.data.update()
orig = {o: [s.material for s in o.material_slots] for o in mesh4 + mesh3 + meshp}
clay = flat("clay", (0.55, 0.55, 0.55))
clay.node_tree.nodes["Principled BSDF"].inputs["Specular"].default_value = 0.2

bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
ground = bpy.context.active_object
ground.data.materials.append(flat("ground", (0.16, 0.16, 0.16), 0.9))

# world: the ambient lights the scene, the camera sees a plain dark grey behind everything
world = bpy.data.worlds.new("ambient")
world.use_nodes = True
wn = world.node_tree
bg = wn.nodes["Background"]
back = wn.nodes.new("ShaderNodeBackground")
back.inputs[0].default_value = (0.03, 0.03, 0.03, 1)
mixs, path = wn.nodes.new("ShaderNodeMixShader"), wn.nodes.new("ShaderNodeLightPath")
wn.links.new(path.outputs["Is Camera Ray"], mixs.inputs[0])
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
ambient = mix_rgb(0.0, (1.0, 1.0, 1.0), both.outputs[0])         # factor 0: uniform white, 1: the sky gradient
wn.links.new(ambient.outputs[0], bg.inputs[0])

sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sc.collection.objects.link(sun)
def godot_dir(rx, ry):
    """the direction a Godot light with rotation (rx, ry, 0) shines along, in Godot axes"""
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
cam.data.sensor_fit = "HORIZONTAL"     # ortho_scale spans the frame's width, so a 420 by 560 frame is at 112.5 px/m
cam.data.clip_end = 400
sc.collection.objects.link(cam)
sc.camera = cam

def view_dir(down_deg, yaw_deg):
    """unit vector from the target to the camera: yaw turns the camera from Godot +Z towards +X"""
    a, y = math.radians(down_deg), math.radians(yaw_deg)
    return g2b(math.cos(a) * math.sin(y), math.sin(a), math.cos(a) * math.cos(y)).normalized()


DIRS = {"native": view_dir(39.8, 0.0), "side31": view_dir(35.0, 31.0), "reverse": view_dir(39.8, 180.0),
        "low": view_dir(10.0, 0.0)}


def aim(d, centre_r, centre_z):
    q = (-d).to_track_quat("-Z", "Y")
    right = q @ Vector((1, 0, 0))
    r = Vector((right.x, right.y, 0)).normalized()
    near = Vector((d.x, d.y, 0)).normalized()
    cam.location = r * centre_r + Vector((0, 0, centre_z)) + d * 60
    cam.rotation_euler = q.to_euler()
    return r, near


def aim_at(d, target):
    """the camera looks along -d with the target in the middle of the frame"""
    cam.location = target + d * 60
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()


red, green, blue = flat("mask_wood", (1.0, 0.0, 0.0)), flat("mask_leaf", (0.0, 1.0, 0.0)), flat("mask_vol", (0.0, 0.0, 1.0))
for m_ in (red, green, blue):
    bsdf_ = m_.node_tree.nodes["Principled BSDF"]
    em = m_.node_tree.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = bsdf_.inputs["Base Color"].default_value
    m_.node_tree.links.new(em.outputs[0], m_.node_tree.nodes["Material Output"].inputs[0])


def mode(objs, kind):
    for o in objs:
        for si, (s, m) in enumerate(zip(o.material_slots, orig[o])):
            if kind == "clay":
                s.material = clay
            elif kind == "parts":
                s.material = wood_flat if "bark" in m.name else leaf_flat
            elif kind == "mask":
                s.material = red if "bark" in m.name else (blue if si == 1 else green)
            else:
                s.material = m


def render(name, w, h):
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, w, h, "ortho scale %.4f m" % cam.data.ortho_scale)


def want(name):
    return not ONLY or name in ONLY




def show(objs):
    for o in mesh4 + mesh3 + meshp:
        o.hide_render = o not in objs


layout = {}
NAT = 112.5
TREE_W, TREE_H, TREE_MID = 420, 560, 1.95      # px, px, height on the axis at the frame's middle (metres)
for tree, ms in (("ob003", mesh3), ("ob004", mesh4)):
    show(ms)
    for view, d in DIRS.items():
        aim(d, 0.0, TREE_MID)
        cam.data.ortho_scale = TREE_W / NAT
        for kind in ("clay", "color", "warm"):
            name = "%s_%s_%s" % (tree, kind, view)
            if not want(name):
                continue
            mode(ms, "clay" if kind == "clay" else "orig")
            light("warm" if kind == "warm" else "neutral")
            render(name, TREE_W, TREE_H)
            layout[name] = {"view": view, "px_per_m": NAT, "size": [TREE_W, TREE_H]}
    for yaw in range(0, 360, 45):
        d = view_dir(39.8, float(yaw))
        aim(d, 0.0, TREE_MID)
        cam.data.ortho_scale = TREE_W / NAT
        for kind in ("color", "mask"):
            name = "yaw_%s_%s_%03d" % (tree, kind, yaw)
            if not want(name):
                continue
            mode(ms, "mask" if kind == "mask" else "orig")
            light("neutral")
            ground.hide_render = kind == "mask"
            render(name, TREE_W, TREE_H)
            ground.hide_render = False
            layout[name] = {"view": "39.8 down, yaw %d" % yaw, "px_per_m": NAT, "size": [TREE_W, TREE_H]}
    for view in ("native", "low"):
        d = DIRS[view]
        aim_at(d, Vector((0.93, 0.37, 2.50)))
        cam.data.ortho_scale = 640 / 300.0
        for kind in ("clay", "color", "warm"):
            name = "close_%s_%s_%s" % (tree, kind, view)
            if not want(name):
                continue
            mode(ms, "clay" if kind == "clay" else "orig")
            light("warm" if kind == "warm" else "neutral")
            render(name, 640, 480)
            layout[name] = {"view": view + ", cluster low_a", "px_per_m": 300.0, "size": [640, 480]}
show(meshp)
for view in ("native", "side31"):
    aim(DIRS[view], 0.0, 2.10)
    cam.data.ortho_scale = 560 / NAT
    for kind in ("color", "warm"):
        name = "op007_%s_%s" % (kind, view)
        if want(name):
            mode(meshp, "orig")
            light("warm" if kind == "warm" else "neutral")
            render(name, 560, TREE_H)
            layout[name] = {"view": view, "px_per_m": NAT, "size": [560, TREE_H]}
d = DIRS["native"]
aim_at(d, Vector((-0.68, -0.66, 2.36)))
cam.data.ortho_scale = 640 / 300.0
for kind in ("color", "warm"):
    name = "close_op007_%s_native" % kind
    if want(name):
        mode(meshp, "orig")
        light("warm" if kind == "warm" else "neutral")
        render(name, 640, 480)
        layout[name] = {"view": "native, OP007 cluster front_left", "px_per_m": 300.0, "size": [640, 480]}
if not ONLY:
    with open(os.path.join(OUT, "ob004_frame_layout.json"), "w") as fh:
        json.dump({"glb": [os.path.basename(GLB4), os.path.basename(GLB3), os.path.basename(GLBP)], "samples": SAMPLES,
                   "frames": layout}, fh, indent=1)
