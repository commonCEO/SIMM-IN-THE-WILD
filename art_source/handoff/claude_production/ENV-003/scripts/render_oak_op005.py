"""ENV-003 OP005 oak frames (Fable). Blender Cycles renders of exported GLBs. Not Godot frames.

  blender -b --factory-startup --python-exit-code 1 -P render_oak_op005.py -- <op005.glb> <op004.glb> <out_dir> [samples] [only]

OP004 and OP005 are rendered one at a time in the same place under the same camera and light, so a frame of one
can be laid over the same frame of the other. Cameras, all orthographic (Godot to Blender (x, y, z) -> (x, -z, y)):
  native   39.8 degrees down, looking along Godot -Z, 112.5 px per metre (Codex's playable projection)
  comp     35.7 degrees down with 12 degrees of yaw towards +X (Codex confirmed the sign at e0a3a98)
  reverse  39.8 degrees down from behind, looking along Godot +Z
  low      10 degrees down, from Godot (4, 4, 8) towards (0, 2.4, 0), as in every tree packet
  front, side  level; the clearance frames only
Frames (name, size, scale):
  {op004,op005}_{clay,color,warm}_{native,comp}   900 by 600 px at 112.5 px per metre, with the stand-ins
  {op004,op005}_{clay,color}_{reverse,low}         the same
  {op004,op005}_{clay,color,warm}_{native,comp}_bare   the same frames without the check figures and the tent
  foot_{op004,op005}_{clay,color,warm}_{native,comp}, foot_{op004,op005}_{clay,color}_{reverse,low}
                                     640 by 640 px at 280 px per metre on the trunk and roots (centre 0.80 m up),
                                     the whole tree shown, no stand-ins: the close-up of the feet and the fork
  wood_{op004,op005}                 600 by 800 px at 300 px per metre, low direction, the trunk alone with its bark
  wood_{op004,op005}_native          the same from the native direction
  clear_{front,side}                 900 by 660 px at 300 px per metre, level: OP005's wood in brown, its leaves in
                                     grey and the check figure at contact on both sides
  legs_{op004,op005}_{front,side}    900 by 420 px at 300 px per metre, level: the wood in brown and the leg and boot
                                     proxy of check_op005.py (ASSUMED sizes, see there) at contact on both sides,
                                     facing the tree
  mask_{op004,op005}_native          900 by 600 px: wood red, foliage green, nothing else, for measuring
Stand-ins, lights and colour management as OP004's render script (render_oak_op004.py): check figure 1.40 m tall
(head 0.27 m, body 0.25 m in radius) at contact, 0.579 m from the pivot; tent stand-in 2.4 m wide, 2.0 m deep and
1.5 m tall (depth and height ASSUMED) centred at Godot (+2.5, 0, -1.8); ruler 2.0 m in bands of 10 cm. Neutral: a
white sun of strength pi from the native sun's direction and a uniform white ambient of 0.5. Approximate warm: the
E054 values (sun ffe2b7 at 1.41 pi, fill ffdfb8 at 0.24 pi, a sky gradient at 0.64 times 0.75). Standard view
transform. Not a prediction of the Godot frame.
"""
import bpy, sys, os, math, json
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
GLB5, GLB4, OUT = argv[0], argv[1], argv[2]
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
    return roots[0], [o for o in new if o.type == "MESH"]


root5, mesh5 = load(GLB5)
root4, mesh4 = load(GLB4)
TREES = {"op005": (root5, mesh5), "op004": (root4, mesh4)}
orig = {o: [s.material for s in o.material_slots] for o in mesh5 + mesh4}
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


# check figure: 1.40 m tall, head 0.27 m in radius, body 0.25 m in radius (the player's capsule radius)
PH, HR, BR, CONTACT = 1.40, 0.27, 0.25, 0.579
pm = flat("standin", (0.22, 0.27, 0.36))
figures, fig_parts = [], []
for k in range(2):
    fg = bpy.data.objects.new("figure_%d" % k, None)
    sc.collection.objects.link(fg)
    bpy.ops.mesh.primitive_cylinder_add(radius=BR, depth=PH - 2 * HR, location=(0, 0, (PH - 2 * HR) / 2))
    b_ = bpy.context.active_object
    bpy.ops.mesh.primitive_uv_sphere_add(radius=HR, location=(0, 0, PH - HR))
    h_ = bpy.context.active_object
    for o in (b_, h_):
        o.data.materials.append(pm)
        for p in o.data.polygons:
            p.use_smooth = True
        o.parent = fg
    figures.append(fg)
    fig_parts += [b_, h_]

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
props = fig_parts + list(ruler.children)

# leg and boot proxy (ASSUMED sizes, the same as check_op005.py): two legs 0.065 m in radius from 0.12 to 0.55 m,
# their axes 0.085 m either side of the figure's axis; a boot under each, 0.10 m wide, 0.26 m long and 0.12 m tall,
# its toe 0.16 m ahead of the leg's axis. The figure faces the tree.
LEG_R, LEG_OFF, LEG_Z, BOOT, TOE = 0.065, 0.085, (0.12, 0.55), (0.10, 0.26, 0.12), 0.16
lm_ = flat("legs", (0.22, 0.27, 0.36))
legs, leg_parts = [], []
for k in range(2):
    lg = bpy.data.objects.new("legs_%d" % k, None)
    sc.collection.objects.link(lg)
    for side in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(radius=LEG_R, depth=LEG_Z[1] - LEG_Z[0],
                                            location=(0, side * LEG_OFF, 0.5 * (LEG_Z[0] + LEG_Z[1])))
        l_ = bpy.context.active_object
        bpy.ops.mesh.primitive_cube_add(size=1, location=(-(TOE - 0.5 * BOOT[1]), side * LEG_OFF, 0.5 * BOOT[2]))
        b_ = bpy.context.active_object
        b_.scale = (BOOT[1], BOOT[0], BOOT[2])
        for o in (l_, b_):
            o.data.materials.append(lm_)
            o.parent = lg
            leg_parts.append(o)
    legs.append(lg)
props += leg_parts

wood_flat, leaf_flat = flat("wood_flat", (0.36, 0.20, 0.09)), flat("leaf_flat", (0.50, 0.52, 0.48))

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
        "low": (g2b(4, 4, 8) - g2b(0, 2.4, 0)).normalized(),
        "front": view_dir(0.0, 0.0), "side": view_dir(0.0, 90.0)}


def aim(d, centre_r, centre_z):
    q = (-d).to_track_quat("-Z", "Y")
    right = q @ Vector((1, 0, 0))
    r = Vector((right.x, right.y, 0)).normalized()
    near = Vector((d.x, d.y, 0)).normalized()
    cam.location = r * centre_r + Vector((0, 0, centre_z)) + d * 60
    cam.rotation_euler = q.to_euler()
    return r, near


red, green = flat("mask_wood", (1.0, 0.0, 0.0)), flat("mask_leaf", (0.0, 1.0, 0.0))
for m_ in (red, green):
    bsdf_ = m_.node_tree.nodes["Principled BSDF"]
    em = m_.node_tree.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = bsdf_.inputs["Base Color"].default_value
    m_.node_tree.links.new(em.outputs[0], m_.node_tree.nodes["Material Output"].inputs[0])


def mode(objs, kind):
    for o in objs:
        for s, m in zip(o.material_slots, orig[o]):
            if kind == "clay":
                s.material = clay
            elif kind == "parts":
                s.material = wood_flat if "bark" in m.name else leaf_flat
            elif kind == "mask":
                s.material = red if "bark" in m.name else green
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
    for o in mesh5 + mesh4 + props + [tent]:
        o.hide_render = o not in objs


def contact(deg):
    a = math.radians(deg)
    return Vector((CONTACT * math.cos(a), CONTACT * math.sin(a), 0))


def face_tree(obj, deg):
    """put a leg proxy at contact at azimuth deg, its toes (local -X) towards the tree"""
    obj.location = contact(deg)
    obj.rotation_euler = (0, 0, math.radians(deg))


layout = {}
NAT = 112.5
tent.location = TENT_AT
ruler.location = Vector((1.0, -1.8, 0))
for t_, (rt, ms) in TREES.items():
    rt.location = (0, 0, 0)

# the slot at the native camera's scale, one tree at a time
JOBS = [(k, v) for v in ("native", "comp") for k in ("clay", "color", "warm")] + \
       [(k, v) for v in ("reverse", "low") for k in ("clay", "color")]
for tree, (rt, ms) in TREES.items():
    for kind, view in JOBS:
        name = "%s_%s_%s" % (tree, kind, view)
        aim(DIRS[view], 1.00 if view != "reverse" else -1.00, 1.60 if view != "low" else 1.75)
        cam.data.ortho_scale = 900 / NAT
        figures[0].location = contact(0)
        figures[1].location = contact(232)
        layout[name] = {"px_per_m": NAT, "tree": [0, 0], "tent_centre": [round(v, 3) for v in tent.location[:2]],
                        "tent_m": [TW, TD, TH], "figures": [[round(v, 3) for v in f.location[:2]] for f in figures]}
        if want(name):
            show(ms + [o for o in props if o not in leg_parts] + [tent])
            mode(ms, "clay" if kind == "clay" else "color")
            light("warm" if kind == "warm" else "neutral")
            render(name, 900, 600)
        if view not in ("native", "comp"):
            continue
        name += "_bare"                 # the same frame without the check figures and the tent: the trunk unhidden
        layout[name] = {"px_per_m": NAT, "tree": [0, 0], "stand_ins": "ruler only"}
        if want(name):
            show(ms + list(ruler.children))
            mode(ms, "clay" if kind == "clay" else "color")
            light("warm" if kind == "warm" else "neutral")
            render(name, 900, 600)
    name = "mask_%s_native" % tree
    aim(DIRS["native"], 1.00, 1.60)
    cam.data.ortho_scale = 900 / NAT
    layout[name] = {"px_per_m": NAT}
    if want(name):
        show(ms)
        mode(ms, "mask")
        light("neutral")
        render(name, 900, 600)
        mode(ms, "color")

# close up on the trunk and roots: the whole tree, no stand-ins, 280 px per metre, centred 0.80 m up the trunk
FOOT_JOBS = [(k, v) for v in ("native", "comp") for k in ("clay", "color", "warm")] + \
            [(k, v) for v in ("reverse", "low") for k in ("clay", "color")]
for tree, (rt, ms) in TREES.items():
    for kind, view in FOOT_JOBS:
        name = "foot_%s_%s_%s" % (tree, kind, view)
        aim(DIRS[view], 0.0, 0.80)
        cam.data.ortho_scale = 640 / 280.0
        layout[name] = {"px_per_m": 280, "centre_blender_m": [0, 0, 0.80]}
        if not want(name):
            continue
        show(ms)
        mode(ms, "clay" if kind == "clay" else "color")
        light("warm" if kind == "warm" else "neutral")
        render(name, 640, 640)

# the wood alone: OP004's and OP005's, same camera and light, from the low and the native direction
for tree, (rt, ms) in TREES.items():
    for suffix, view in (("", "low"), ("_native", "native")):
        name = "wood_%s%s" % (tree, suffix)
        aim(DIRS[view], 0.0, 1.28)
        cam.data.ortho_scale = 600 / 300.0
        layout[name] = {"px_per_m": 300, "view": view}
        if not want(name):
            continue
        show([o for o in ms if any("bark" in m.name for m in orig[o])])
        mode(ms, "color")
        light("neutral")
        render(name, 600, 800)

# clearance: level camera, OP005's wood in brown, its leaves in grey, the check figure at contact on both sides
for view, angs in (("front", (0, 180)), ("side", (90, 270))):
    name = "clear_%s" % view
    aim(DIRS[view], 0.0, 1.02)
    cam.data.ortho_scale = 900 / 300.0
    figures[0].location = contact(angs[0])
    figures[1].location = contact(angs[1])
    layout[name] = {"px_per_m": 300, "figures": [[round(v, 3) for v in f.location[:2]] for f in figures]}
    if not want(name):
        continue
    show(mesh5 + fig_parts)
    mode(mesh5, "parts")
    light("neutral")
    render(name, 900, 660)

# legs and boots: level camera, the wood in brown, the leg and boot proxy at contact on both sides facing the tree
for tree, (rt, ms) in TREES.items():
    for view, angs in (("front", (0, 180)), ("side", (90, 270))):
        name = "legs_%s_%s" % (tree, view)
        aim(DIRS[view], 0.0, 0.40)
        cam.data.ortho_scale = 900 / 300.0
        face_tree(legs[0], angs[0])
        face_tree(legs[1], angs[1])
        layout[name] = {"px_per_m": 300, "legs": [[round(v, 3) for v in g.location[:2]] for g in legs],
                        "assumed": {"leg_radius_m": LEG_R, "leg_offset_m": LEG_OFF, "leg_z_m": list(LEG_Z),
                                    "boot_w_l_h_m": list(BOOT), "toe_ahead_of_leg_m": TOE}}
        if not want(name):
            continue
        show([o for o in ms if any("bark" in m.name for m in orig[o])] + leg_parts)
        mode(ms, "parts")
        light("neutral")
        render(name, 900, 420)
mode(mesh5 + mesh4, "color")

if not ONLY:
    with open(os.path.join(OUT, "op005_frame_layout.json"), "w") as fh:
        json.dump({"samples": SAMPLES, "frames": layout}, fh, indent=1)
