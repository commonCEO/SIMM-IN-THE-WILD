"""ENV-003 OP001 oak frames (Fable). Blender Cycles renders of exported GLBs. Not Godot frames.

  blender -b --factory-startup --python-exit-code 1 -P render_oak_op001.py -- <op001.glb> <silhouette.glb> <bk001.glb> <out_dir> [samples] [only]

Cameras: the two review directions used for every tree packet (Godot to Blender (x, y, z) -> (x, -z, y)):
close = from Godot (4, 11.5, 12) towards (0, 2.4, 0), orthographic, 35.7 degrees down; low = from (4, 4, 8),
10 degrees down; rear = the close view from behind.

Frames (name, size, scale):
  op001_{clay,color,warm}_{close,low}  900 by 760 px at 212 px per metre, the approved reference's scale, with a
  op001_color_rear                     1.35 m stand-in and a 2.0 m ruler
  sil_clay_{close,low}                 900 by 660 px at 112.5 px per metre (the native camera's scale, size 8 on
                                       900 px): the silhouette build (lobes only) beside the 1.35 m stand-in and a
                                       tent stand-in at the slot's relative position
  scene_{clay,color}_{close,low}       the same set-up with the finished tree
  pair_{clay,color}_{close,low}        the BK001 oak (O008 with painted bark) at its source size and OP001 under
                                       one camera at 112.5 px per metre
  op001_bark_{color,checker}           600 by 800 px at 400 px per metre, low direction: the bare trunk close up,
                                       with the delivered bark and with a UV checker in its place

Tent stand-in: a ridge tent 2.4 m wide (the width Codex gave), with an ASSUMED depth of 2.0 m and height of 1.5 m,
its centre 2.5 m to the right of the oak and 1.8 m behind it (Godot +2.5 X, -1.8 Z), as Codex gave.

Lights. Neutral (clay, color, sil, scene, pair and bark frames): a white sun of strength pi from the native sun's
direction as Codex published it at 26dea96 (rotation (-50, -109, 0), 4.8 degrees wide) and a uniform white ambient
of 0.5. Approximate warm (warm frames): that sun in ffe2b7 at 1.41 times pi, a shadowless fill from rotation
(-19, 13, 0) in ffdfb8 at 0.24 times pi, world a gradient of the native sky colours (top 7b9eae, horizon d2dbca,
ground 675c3c, ground horizon adb49b) at 0.64 times 0.75.
ASSUMED: a Godot light of energy 1 equals a Blender sun of strength pi, and the sky gradient's shape and colours
(they are E020's). Standard view transform: no Filmic, no adjustments, no SSAO, no SSIL, no fog. Not a prediction
of the Godot frame.
"""
import bpy, sys, os, math, json
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
GLB5, GLBS, GLB4, OUT = argv[0], argv[1], argv[2], argv[3]
SAMPLES = int(argv[4]) if len(argv) > 4 else 96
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


root5, mesh5 = load(GLB5)
roots_, meshs = load(GLBS)
root4, mesh4 = load(GLB4)
orig = {o: [s.material for s in o.material_slots] for o in mesh5 + mesh4 + meshs}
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


# stand-in figure, 1.35 m, the same build as in ENV-005/scripts/render_pitch_sweep.py
PH = 1.35
HR = 0.21 * PH
pm = flat("standin", (0.22, 0.27, 0.36))
figure = bpy.data.objects.new("figure", None)
sc.collection.objects.link(figure)
bpy.ops.mesh.primitive_cylinder_add(radius=0.15 * PH, depth=PH - 2 * HR, location=(0, 0, (PH - 2 * HR) / 2))
body = bpy.context.active_object
bpy.ops.mesh.primitive_uv_sphere_add(radius=HR, location=(0, 0, PH - HR))
head = bpy.context.active_object
for o in (body, head):
    o.data.materials.append(pm)
    for p in o.data.polygons:
        p.use_smooth = True
    o.parent = figure

white, black = flat("ruler_white", (0.85, 0.85, 0.85)), flat("ruler_black", (0.03, 0.03, 0.03))
ruler = bpy.data.objects.new("ruler_2m", None)
sc.collection.objects.link(ruler)
for i in range(20):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.95 + 0.1 * i, 0, 0.005))
    b = bpy.context.active_object
    b.scale = (0.1, 0.05, 0.01)
    b.data.materials.append(white if i % 2 == 0 else black)
    b.parent = ruler
# tent stand-in: a ridge tent 2.4 m wide, 2.0 m deep and 1.5 m tall (depth and height assumed), ridge front to back
TW, TD, TH = 2.4, 2.0, 1.5
tm = bpy.data.meshes.new("tent")
tm.from_pydata([(-TW / 2, -TD / 2, 0), (TW / 2, -TD / 2, 0), (0, -TD / 2, TH), (-TW / 2, TD / 2, 0), (TW / 2, TD / 2, 0), (0, TD / 2, TH)],
               [], [(0, 1, 2), (4, 3, 5), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)])
tent = bpy.data.objects.new("tent_standin", tm)
sc.collection.objects.link(tent)
tm.materials.append(flat("tent", (0.50, 0.44, 0.34)))
TENT_AT = g2b(2.5, 0, -1.8)
props = [body, head] + list(ruler.children)

# UV checker for the bark frame: 4 columns by 16 rows per tile, each column its own hue, rows alternate in value,
# so a tile reads as four coloured ladders running up the trunk
CW, CH = 256, 1024
chk = bpy.data.images.new("bark_uv_checker", CW, CH, alpha=False)
HUES = [(0.90, 0.35, 0.30), (0.95, 0.80, 0.25), (0.30, 0.70, 0.40), (0.30, 0.50, 0.90)]
px = [0.0] * (CW * CH * 4)
for y in range(CH):
    for x in range(CW):
        col, row = x * 4 // CW, y * 16 // CH
        k = 1.0 if row % 2 == 0 else 0.45
        edge = (x * 4 % CW) < 8 or (y * 16 % CH) < 8
        rgb = (0.02, 0.02, 0.02) if edge else tuple(v * k for v in HUES[col])
        i = (y * CW + x) * 4
        px[i:i + 4] = (*rgb, 1.0)
chk.pixels.foreach_set(px)
bark_mat = next(m for o in mesh5 for m in orig[o] if m.name.startswith("oak_op001_bark"))
bark_tex = next(n for n in bark_mat.node_tree.nodes if n.type == "TEX_IMAGE")
bark_img = bark_tex.image

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.clip_end = 400
sc.collection.objects.link(cam)
sc.camera = cam

DIRS = {"close": (g2b(4, 11.5, 12) - g2b(0, 2.4, 0)).normalized(), "low": (g2b(4, 4, 8) - g2b(0, 2.4, 0)).normalized()}
DIRS["rear"] = Vector((-DIRS["close"].x, -DIRS["close"].y, DIRS["close"].z))


def aim(d, centre_r, centre_z):
    q = (-d).to_track_quat("-Z", "Y")
    right = q @ Vector((1, 0, 0))
    r = Vector((right.x, right.y, 0)).normalized()
    near = Vector((d.x, d.y, 0)).normalized()
    cam.location = r * centre_r + Vector((0, 0, centre_z)) + d * 60
    cam.rotation_euler = q.to_euler()
    return r, near


def mode(objs, kind):
    for o in objs:
        for s, m in zip(o.material_slots, orig[o]):
            s.material = clay if kind == "clay" else m
    bark_tex.image = chk if kind == "checker" else bark_img


def render(name, w, h):
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, w, h, "ortho scale %.4f m" % cam.data.ortho_scale)


def want(name):
    return not ONLY or name in ONLY


def show(objs):
    for o in mesh4 + mesh5 + meshs + props + [tent]:
        o.hide_render = o not in objs


layout = {}
# single tree at the reference's scale
for view in ("close", "low", "rear"):
    for kind in ("clay", "color", "warm"):
        name = "op001_%s_%s" % (kind, view)
        if view == "rear" and kind != "color":
            continue
        r, near = aim(DIRS[view], 0.42, 1.30 if view != "low" else 1.50)
        cam.data.ortho_scale = 900 / 212.0
        root5.location = (0, 0, 0)
        figure.location = r * 2.05 + near * 0.30
        ruler.location = r * 0.30 + near * 1.45
        ruler.rotation_euler = (0, 0, math.atan2(r.y, r.x))
        layout[name] = {"px_per_m": 212, "tree": [0, 0], "figure": [round(v, 3) for v in figure.location[:2]]}
        if not want(name):
            continue
        show(mesh5 + props)
        mode(mesh5, "clay" if kind == "clay" else "color")
        light("warm" if kind == "warm" else "neutral")
        render(name, 900, 760)

# the slot at the native camera's scale: silhouette build and finished tree beside the stand-ins
for tag, meshes, kinds in (("sil", meshs, ("clay",)), ("scene", mesh5, ("clay", "color"))):
    for view in ("close", "low"):
        for kind in kinds:
            name = "%s_%s_%s" % (tag, kind, view)
            r, near = aim(DIRS[view], 1.10, 1.75 if view == "close" else 1.55)
            cam.data.ortho_scale = 900 / 112.5
            root5.location = roots_.location = (0, 0, 0)
            tent.location = TENT_AT
            figure.location = Vector((1.15, -0.85, 0))
            ruler.location = Vector((1.0, -2.1, 0))
            ruler.rotation_euler = (0, 0, 0)
            layout[name] = {"px_per_m": 112.5, "tree": [0, 0], "tent_centre": [round(v, 3) for v in tent.location[:2]],
                            "tent_m": [TW, TD, TH], "figure": [round(v, 3) for v in figure.location[:2]]}
            if not want(name):
                continue
            show(meshes + props + [tent])
            mode(meshes, kind)
            light("neutral")
            render(name, 900, 660)

# the BK001 oak and OP001 under one camera at the native camera's scale
for view in ("close", "low"):
    for kind in ("clay", "color"):
        name = "pair_%s_%s" % (kind, view)
        r, near = aim(DIRS[view], -0.55, 2.40 if view == "close" else 2.25)
        cam.data.ortho_scale = 900 / 112.5
        root4.location = r * -2.45
        root5.location = r * 1.95
        figure.location = r * -0.10 + near * 0.90
        ruler.location = r * 1.95 + near * 1.60
        ruler.rotation_euler = (0, 0, math.atan2(r.y, r.x))
        layout[name] = {"px_per_m": 112.5, "bk001": [round(v, 3) for v in root4.location[:2]],
                        "op001": [round(v, 3) for v in root5.location[:2]],
                        "figure": [round(v, 3) for v in figure.location[:2]]}
        if not want(name):
            continue
        show(mesh4 + mesh5 + props)
        mode(mesh4 + mesh5, kind)
        light("neutral")
        render(name, 900, 660)
root4.location = (0, 0, 0)
root5.location = (0, 0, 0)

# the bare trunk close up: delivered bark and a UV checker in its place
for kind in ("color", "checker"):
    name = "op001_bark_%s" % kind
    r, near = aim(DIRS["low"], 0.0, 0.92)
    cam.data.ortho_scale = 600 / 400.0
    layout[name] = {"px_per_m": 400}
    if not want(name):
        continue
    show(mesh5)
    mode(mesh5, kind)
    light("neutral")
    render(name, 600, 800)
mode(mesh5, "color")

if not ONLY:
    with open(os.path.join(OUT, "op001_frame_layout.json"), "w") as fh:
        json.dump({"samples": SAMPLES, "frames": layout}, fh, indent=1)
