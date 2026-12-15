"""ENV-003 B007 birch frames (Fable). Blender Cycles renders of exported GLBs. Not Godot frames.

  blender -b --factory-startup --python-exit-code 1 -P render_birch_b007.py -- <b007.glb> <b006.glb> <out_dir> [samples] [only]

Cameras, all orthographic (Godot to Blender (x, y, z) -> (x, -z, y)), as Codex named them in the B007 brief:
  native  39.8 degrees down, looking along Godot -Z: the playable camera's projection
  comp    35.7 degrees down with 12 degrees of yaw towards +X: the composition view
  reverse 39.8 degrees down from the other side (yaw 180)
  side    39.8 degrees down from Godot +X (yaw 90)
  low     10 degrees down, from Godot (4, 4, 8) towards (0, 2.4, 0), as in every tree packet

Frames (name, size, scale):
  pair_{clay,color,warm}_{native,comp}   1000 by 600 px at 112.5 px per metre, the native scale: B006 on the left
  pair_{clay,color}_{reverse,side,low}   (Godot x -1.6) and B007 on the right (x +1.6) under one camera and light
  {b006,b007}_{clay,color,warm}_comp     760 by 800 px at 212 px per metre, the approved reference's scale, one tree
  {b006,b007}_color_reverse              the same framing from behind
  detail_{color,warm}_{b006,b007}        900 by 660 px at 300 px per metre, comp direction: the crown with its
                                         tips, the two crests and the three low bunches, where B007 changes most
  wood_clay_{b006,b007}                  600 by 800 px at 300 px per metre, low direction, foliage hidden: the wood
                                         proof (the two must match pixel for pixel)
Writes b007_frame_layout.json: scale, size and the pixel of every tree's pivot.

Stand-ins. Figure: 1.40 m tall with a head 0.27 m in radius on a body 0.25 m in radius, 1.2 m in front of and
0.9 m to the right of the right-hand tree's pivot in the pair frames. Ruler: 2.0 m, bands of 10 cm.

Lights, the OB002 packet's rig. Neutral (clay and color frames): a white sun of strength pi from the native sun's
direction (rotation (-50, -109, 0), 4.8 degrees wide) and a uniform white ambient of 0.5. Approximate warm (warm
frames): that sun in ffe2b7 at 1.41 times pi, a shadowless fill from rotation (-19, 13, 0) in ffdfb8 at 0.24 times
pi, world a gradient of the native sky colours (top 7b9eae, horizon d2dbca, ground 675c3c, ground horizon adb49b) at
0.64 times 0.75. ASSUMED: a Godot light of energy 1 equals a Blender sun of strength pi, and the sky gradient's
shape. Standard view transform: no Filmic, no adjustments, no SSAO, no SSIL, no fog. Not a prediction of the Godot
frame.
"""
import bpy, sys, os, math, json, hashlib
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
GLB7, GLB6, OUT = argv[0], argv[1], argv[2]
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


def load(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in new if o.parent is None]
    assert len(roots) == 1, [o.name for o in roots]
    for o in new:
        assert max(abs(o.matrix_world[i][j] - (i == j)) for i in range(4) for j in range(4)) < 1e-6, o.name
    return [o for o in new if o.type == "MESH"]


SRC = {"b007": load(GLB7), "b006": load(GLB6)}
for ms in SRC.values():
    for o in ms:
        o.hide_render = True
orig = {o.data: [s.material for s in o.material_slots] for ms in SRC.values() for o in ms}
clay = flat("clay", (0.55, 0.55, 0.55))
clay.node_tree.nodes["Principled BSDF"].inputs["Specular"].default_value = 0.2
placed = []


def place(kind, matrix):
    out = []
    for o in SRC[kind]:
        c = o.copy()
        c.parent = None
        sc.collection.objects.link(c)
        c.matrix_world = matrix
        c.hide_render = False
        out.append(c)
    placed.extend(out)
    return out


def clear():
    for o in placed:
        bpy.data.objects.remove(o)
    placed.clear()


bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
ground = bpy.context.active_object
ground.data.materials.append(flat("ground", (0.16, 0.16, 0.16), 0.9))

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


PH, HR, BR = 1.40, 0.27, 0.25
pm = flat("standin", (0.22, 0.27, 0.36))
figure = bpy.data.objects.new("figure", None)
sc.collection.objects.link(figure)
bpy.ops.mesh.primitive_cylinder_add(radius=BR, depth=PH - 2 * HR, location=(0, 0, (PH - 2 * HR) / 2))
b_ = bpy.context.active_object
bpy.ops.mesh.primitive_uv_sphere_add(radius=HR, location=(0, 0, PH - HR))
h_ = bpy.context.active_object
for o in (b_, h_):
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
fig_parts, ruler_parts = [b_, h_], list(ruler.children)

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.clip_end = 400
sc.collection.objects.link(cam)
sc.camera = cam


def view_dir(down_deg, yaw_deg):
    """unit vector from the target to the camera: yaw turns the camera from Godot +Z towards +X"""
    a, y = math.radians(down_deg), math.radians(yaw_deg)
    return g2b(math.cos(a) * math.sin(y), math.sin(a), math.cos(a) * math.cos(y)).normalized()


DIRS = {"native": view_dir(39.8, 0.0), "comp": view_dir(35.7, 12.0), "reverse": view_dir(39.8, 180.0),
        "side": view_dir(39.8, 90.0), "low": (g2b(4, 4, 8) - g2b(0, 2.4, 0)).normalized()}
NAT = 112.5
layout = {}
state = {}


def aim(view, centre_r, centre_z, w, h, ppm):
    d = DIRS[view]
    q = (-d).to_track_quat("-Z", "Y")
    right = q @ Vector((1, 0, 0))
    r = Vector((right.x, right.y, 0)).normalized()
    target = r * centre_r + Vector((0, 0, centre_z))
    cam.location = target + d * 60
    cam.rotation_euler = q.to_euler()
    cam.data.ortho_scale = max(w, h) / ppm
    state.update(target=target, right=right, up=q @ Vector((0, 1, 0)), w=w, h=h, ppm=ppm, view=view)


def pixel(p):
    rel = Vector(p) - state["target"]
    return [round(state["w"] / 2 + rel.dot(state["right"]) * state["ppm"], 1),
            round(state["h"] / 2 - rel.dot(state["up"]) * state["ppm"], 1)]


def mode(kind):
    for data, mats in orig.items():
        for i, m in enumerate(mats):
            data.materials[i] = clay if kind == "clay" else m


def is_foliage(o):
    return o.name.split(".")[0].endswith("_Foliage")


def shot(name, kind, trees, fig_at=None, ruler_at=None, wood_only=False):
    layout[name] = {"px_per_m": state["ppm"], "size_px": [state["w"], state["h"]], "view": state["view"],
                    "trees": [{"tree": src, "pivot_px": pixel(m.translation),
                               "pivot_m": [round(v, 3) for v in m.translation]} for src, m in trees]}
    if ONLY and name not in ONLY:
        return
    clear()
    for src, m in trees:
        for o in place(src, m):
            o.hide_render = wood_only and is_foliage(o)
    for o in fig_parts:
        o.hide_render = fig_at is None
    for o in ruler_parts:
        o.hide_render = ruler_at is None
    if fig_at is not None:
        figure.location = fig_at
    if ruler_at is not None:
        ruler.location = ruler_at
    mode("clay" if kind == "clay" else "color")
    light("warm" if kind == "warm" else "neutral")
    sc.render.resolution_x, sc.render.resolution_y = state["w"], state["h"]
    sc.render.resolution_percentage = int(os.environ.get("B007_RES_PERCENT", "100"))   # a trial value; the packet uses 100
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, state["w"], state["h"], "ortho scale %.4f m" % cam.data.ortho_scale)


I4 = Matrix.Identity(4)
PAIR = [("b006", Matrix.Translation(g2b(-1.6, 0, 0))), ("b007", Matrix.Translation(g2b(1.6, 0, 0)))]
for kind, view in (("clay", "native"), ("color", "native"), ("warm", "native"), ("clay", "comp"), ("color", "comp"),
                   ("warm", "comp"), ("clay", "reverse"), ("color", "reverse"), ("clay", "side"), ("color", "side"),
                   ("clay", "low"), ("color", "low")):
    aim(view, 0.0, 2.2 if view != "low" else 1.7, 1000, 600, NAT)
    if view in ("native", "comp"):
        fig, rul = g2b(2.5, 0, 1.2), g2b(0, 0, 1.6)
    elif view == "reverse":
        fig, rul = g2b(-2.5, 0, -1.2), g2b(0, 0, -1.6)
    elif view == "side":
        fig, rul = None, None             # the two trees stand one behind the other from the side; no stand-ins
    else:
        fig, rul = g2b(2.5, 0, 1.2), None
    trees = PAIR if view != "side" else [("b006", Matrix.Translation(g2b(0, 0, 1.6))), ("b007", Matrix.Translation(g2b(0, 0, -1.6)))]
    shot("pair_%s_%s" % (kind, view), kind, trees, fig_at=fig, ruler_at=rul)
# one tree at the approved reference's scale
for src in ("b006", "b007"):
    for kind, view in (("clay", "comp"), ("color", "comp"), ("warm", "comp"), ("color", "reverse")):
        aim(view, 0.0, 1.95, 760, 800, 212.0)
        shot("%s_%s_%s" % (src, kind, view), kind, [(src, I4)])
# the crown, its tips and the low bunches, close
for src in ("b006", "b007"):
    for kind in ("color", "warm"):
        aim("comp", 0.05, 2.05, 900, 660, 300.0)
        shot("detail_%s_%s" % (kind, src), kind, [(src, I4)])
# the wood proof: trunks, roots and forks with the foliage hidden
for src in ("b006", "b007"):
    aim("low", 0.0, 1.25, 600, 800, 300.0)
    shot("wood_clay_%s" % src, "clay", [(src, I4)], wood_only=True)
with open(os.path.join(OUT, "b007_frame_layout.json"), "w") as fh:
    json.dump({"samples": SAMPLES,
               "glb_sha256": {k: hashlib.sha256(open(p, "rb").read()).hexdigest() for k, p in (("b007", GLB7), ("b006", GLB6))},
               "note": "pivot_px is the pixel of a tree's pivot, x from the left and y from the top", "frames": layout},
              fh, indent=1)
