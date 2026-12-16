"""ENV-009 MG001 short grass frames (Fable). Blender Cycles renders of exported GLBs. Not Godot frames.

  blender -b --factory-startup --python-exit-code 1 -P render_meadow_mg001.py -- <mg001.glb> <r006.glb> <out_dir> [samples] [only]

Cameras, all orthographic (Godot to Blender (x, y, z) -> (x, -z, y)), as Codex named them in the MG001 brief:
  native  39.8 degrees down, looking along Godot -Z: the playable camera's projection
  comp    35.7 degrees down with 12 degrees of yaw towards +X: the composition view
  reverse 39.8 degrees down from the other side (yaw 180)
  side    39.8 degrees down from Godot +X (yaw 90)
  low     about 10 degrees down, the direction from Godot (4, 4, 8) towards (0, 2.4, 0), as in the tree packets

Frames (name, size, scale):
  pieces_{clay,color}_{native,comp,reverse,side}
                                  1100 by 420 px at 600 px per metre (side at 250, where the row runs away from
                                  the camera): the three pieces in a row (Tuft at Godot
                                  x -0.62, Crescent at -0.18, Fringe at +0.47), each at its own origin moved along x
  pieces_{clay,color}_{native,comp}_play   the same row at 112.5 px per metre, 300 by 110 px
  pieces_warm_{native,comp}, pieces_warm_{native,comp}_play   the same row under the approximate warm light
  {tuft,crescent,fringe}_{clay,color}_{comp,reverse}_close   760 by 460 px, one piece alone at 2600 (Tuft), 1350
                                  (Crescent) and 850 (Fringe) px per metre
  set_{clay,color,warm}_{native,comp}   520 by 300 px at 112.5 px per metre, the native scale: a temporary
                                  arrangement round R006 (below), with a 2 m ruler of 10 cm bands in front
  set_{clay,color}_{native,comp,reverse,low}   1000 by 520 px at 300 px per metre, the same arrangement larger
  set_{color,warm}_close          900 by 560 px at 600 px per metre, comp direction, the rock's foot
Writes mg001_frame_layout.json: scale, size and the pixel of every placed piece's pivot.

Temporary arrangement (not in the GLB, not a placement proposal): R006 at the origin; a Crescent in front of the
rock with its open side towards the rock; two Tufts at the rock's foot (front left and right side, one turned); a
Fringe further out in front, its sparse side towards the camera; a second Crescent behind the rock's left shoulder,
turned to face it. Each copy is placed by its own origin, turned about the vertical only, as instances would be.
Staging ground: a stand-in sand albedo c4a46e under the same light, chosen so that the lit ground reads near the
painting's clearing sand (the median of x 700 to 1000, y 700 to 800 is f8d18f lit, d1ad6a near the rock foot); it is
not the game's ground material.

Lights, the OB002 packet's rig as in the R006 frames. Neutral (clay and color frames): a white sun of strength pi from
the native sun's direction (rotation (-50, -109, 0), 4.8 degrees wide) and a uniform white ambient of 0.5.
Approximate warm (warm frames): that sun in ffe2b7 at 1.41 times pi, a shadowless fill from rotation (-19, 13, 0) in
ffdfb8 at 0.24 times pi, world a gradient of the native sky colours at 0.64 times 0.75. ASSUMED: a Godot light of
energy 1 equals a Blender sun of strength pi, and the sky gradient's shape. Standard view transform: no Filmic, no
SSAO, no fog. Not a prediction of the Godot frame.
"""
import bpy, sys, os, math, json, hashlib
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
GLBM, GLBR, OUT = argv[0], argv[1], argv[2]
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


SRC = {}
for o in load(GLBM):
    SRC[o.name.split(".")[0].split("_", 1)[1].lower()] = [o]
SRC["rock"] = load(GLBR)
assert set(SRC) == {"tuft", "crescent", "fringe", "rock"}, list(SRC)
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
ground.data.materials.append(flat("ground_sand", lin("c4a46e"), 0.95))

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


white, black = flat("ruler_white", (0.85, 0.85, 0.85)), flat("ruler_black", (0.03, 0.03, 0.03))
ruler = bpy.data.objects.new("ruler_2m", None)
sc.collection.objects.link(ruler)
for i in range(20):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.95 + 0.1 * i, 0, 0.005))
    b = bpy.context.active_object
    b.scale = (0.1, 0.05, 0.01)
    b.data.materials.append(white if i % 2 == 0 else black)
    b.parent = ruler
ruler_parts = list(ruler.children)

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


def shot(name, kind, rocks, ruler_at=None):
    layout[name] = {"px_per_m": state["ppm"], "size_px": [state["w"], state["h"]], "view": state["view"],
                    "placed": [{"piece": src, "pivot_px": pixel(m.translation),
                                "pivot_blender_m": [round(v, 3) for v in m.translation]} for src, m in rocks]}
    if ONLY and name not in ONLY:
        return
    clear()
    for src, m in rocks:
        place(src, m)
    for o in ruler_parts:
        o.hide_render = ruler_at is None
    if ruler_at is not None:
        ruler.location = ruler_at
    mode("clay" if kind == "clay" else "color")
    light("warm" if kind == "warm" else "neutral")
    sc.render.resolution_x, sc.render.resolution_y = state["w"], state["h"]
    sc.render.resolution_percentage = 100
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, state["w"], state["h"], "ortho scale %.4f m" % cam.data.ortho_scale)


I4 = Matrix.Identity(4)


def at(x, z, yaw_deg=0.0):
    """a copy at Godot (x, 0, z), turned yaw_deg about Godot +Y (towards +X from +Z)"""
    return Matrix.Translation(g2b(x, 0, z)) @ Matrix.Rotation(math.radians(yaw_deg), 4, "Z")


ROW = [("tuft", at(-0.62, 0)), ("crescent", at(-0.18, 0)), ("fringe", at(0.47, 0))]
SET = [("rock", I4), ("crescent", at(0.02, 0.50)), ("tuft", at(-0.42, 0.30, 20)), ("tuft", at(0.47, 0.12, -70)),
       ("fringe", at(0.10, 0.80, 4)), ("crescent", at(-0.52, -0.20, -115))]
for kind in ("clay", "color"):
    for view in ("native", "comp", "reverse", "side"):
        aim(view, -0.05, 0.05, 1100, 420, 600.0 if view != "side" else 250.0)
        shot("pieces_%s_%s" % (kind, view), kind, ROW)
    for view in ("native", "comp"):
        aim(view, -0.05, 0.05, 300, 110, NAT)
        shot("pieces_%s_%s_play" % (kind, view), kind, ROW)
for view in ("native", "comp"):
    aim(view, -0.05, 0.05, 1100, 420, 600.0)
    shot("pieces_warm_%s" % view, "warm", ROW)
    aim(view, -0.05, 0.05, 300, 110, NAT)
    shot("pieces_warm_%s_play" % view, "warm", ROW)
for piece, ppm in (("tuft", 2600.0), ("crescent", 1350.0), ("fringe", 850.0)):
    for kind in ("clay", "color"):
        for view in ("comp", "reverse"):
            aim(view, 0.0, 0.05, 760, 460, ppm)
            shot("%s_%s_%s_close" % (piece, kind, view), kind, [(piece, I4)])
for kind, view in (("clay", "native"), ("color", "native"), ("warm", "native"), ("clay", "comp"), ("color", "comp"),
                   ("warm", "comp")):
    aim(view, 0.0, 0.25, 520, 300, NAT)
    shot("set_%s_%s" % (kind, view), kind, SET, ruler_at=g2b(0, 0, 1.15))
for kind in ("clay", "color"):
    for view in ("native", "comp", "reverse", "low"):
        aim(view, 0.0, 0.22, 1000, 520, 300.0)
        shot("set_%s_%s" % (kind, view) + ("" if view in ("reverse", "low") else "_300"), kind, SET)
for kind in ("color", "warm"):
    aim("comp", 0.0, 0.12, 900, 560, 600.0)
    shot("set_%s_close" % kind, kind, SET)
with open(os.path.join(OUT, "mg001_frame_layout.json"), "w") as fh:
    json.dump({"samples": SAMPLES,
               "glb_sha256": {k: hashlib.sha256(open(p, "rb").read()).hexdigest() for k, p in (("mg001", GLBM), ("r006", GLBR))},
               "note": "pivot_px is the pixel of a placed piece's pivot, x from the left and y from the top",
               "frames": layout}, fh, indent=1)
