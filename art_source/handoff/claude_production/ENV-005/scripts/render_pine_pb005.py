"""ENV-005 PB005 framing pine frames (Fable). Blender Cycles renders of exported GLBs. Not Godot frames.

  blender -b --factory-startup --python-exit-code 1 -P render_pine_pb005.py -- <pb005.glb> <pb004.glb> <out_dir> [samples] [only]

This is render_pine_pb004.py with PB005 in the proposed tree's place and PB004 in the compared tree's place, and
the frames cut to what a colour study needs (PB005's geometry is PB004's). Codex at 3974e03 asks to compare PB004
and PB005 at gameplay scale under the same light at the four placements in native, comparison and low views:
  pair_{clay,color,warm}_native, pair_clay_comp, pair_warm_{comp,d9_y45,d9_y-45,d19_y45,d19_y-45}
      PB004 left, PB005 right, unscaled and unturned, 1.65 m either side of the axis, 1000 by 560 px at 112.5 px
      per metre
  tpair_warm_{t1,t2,t3,t4}_{native,comp,d9_y45,d9_y-45,d19_y45,d19_y-45}
      PB004 left and PB005 right at each test transform, as render_pine_pb004.py's tpair frames
  four_{color,warm}_{pb005,pb004}
      the four test transforms in a row, one tree at a time, 1380 by 480 px
  close_warm_{pb005,pb004}_{front,back}
      one tree at 225 px per metre from the native view and from behind
  crownmask_<frame> for every pair, tpair and four frame above
      the same camera with the crowns black and everything else white (16 samples), for the crown's pixels in
      pb005_colour_compare.py
The cameras, the lights, the ground and the materials are render_pine_pb004.py's (see its text and
render_pine_pb003.py's), so frames of the packets compare. No figure, ruler, collider ring or post in any frame.
Writes pb005_frame_layout.json.

ASSUMED, as in render_pine_pb004.py: a Godot light of energy 1 equals a Blender sun of strength pi, and the sky
gradient's shape and colours. Standard view transform. Not a prediction of the Godot frame. The frames compare
shapes and relative light between trees, no more.
"""
import bpy, sys, os, math, json, hashlib
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
GLB_B, GLB_P, OUT = argv[0], argv[1], argv[2]
SAMPLES = int(argv[3]) if len(argv) > 3 else 96
MASK_SAMPLES = 16          # PB005: the masks are emission only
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
    assert max(abs(roots[0].matrix_world[i][j] - (i == j)) for i in range(4) for j in range(4)) < 1e-6
    meshes = [o for o in new if o.type == "MESH"]
    for o in meshes:
        assert max(abs(o.matrix_world[i][j] - (i == j)) for i in range(4) for j in range(4)) < 1e-6, o.name
    return meshes


SRC = {"pb005": load(GLB_B), "pb004": load(GLB_P)}
for ms in SRC.values():
    for o in ms:
        o.hide_render = True
orig = {o.data: [s.material for s in o.material_slots] for ms in SRC.values() for o in ms}
clay = flat("clay", (0.55, 0.55, 0.55))
clay.node_tree.nodes["Principled BSDF"].inputs["Specular"].default_value = 0.2
placed = []


def place(kind, matrix):
    """one more instance of a loaded tree (the meshes are shared), at a Blender matrix"""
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


def godot_basis(cx, cy, cz, origin):
    """Blender matrix of a Godot transform given by its basis columns and origin"""
    m = Matrix.Identity(4)
    for col, v in enumerate((g2b(*cx), -g2b(*cz), g2b(*cy))):      # Blender x, y, z are Godot x, -z, y
        for row in range(3):
            m[row][col] = v[row]
    m.translation = g2b(*origin)
    return m


def yaw_scale(yaw_deg, sx, sy, sz, at):
    """Blender matrix of a Godot transform: scale (sx, sy up, sz), then yaw about the up axis, then the origin"""
    a = math.radians(yaw_deg)
    return godot_basis((sx * math.cos(a), 0, -sx * math.sin(a)), (0, sy, 0), (sz * math.sin(a), 0, sz * math.cos(a)), at)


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
BACK_DARK, BACK_WHITE = (0.03, 0.03, 0.03, 1), (1.0, 1.0, 1.0, 1)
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


# figure: 1.35 m tall (Codex), body 0.259 m in radius, head 0.27 m in radius: the stand-in of the PP002 and PP003 frames
PH, HR, BR = 1.35, 0.27, 0.259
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

# the camp's collider as a ring on the ground: 0.32 m in radius, 1 cm high
bpy.ops.mesh.primitive_cylinder_add(radius=0.32, depth=0.012, vertices=64, location=(0, 0, 0.006))
ring = bpy.context.active_object
ring.data.materials.append(flat("collider_ring", (0.85, 0.30, 0.10)))
# a post as tall as the figure, 2 cm thick: marks 1.35 m beside a tree
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, PH / 2))
post = bpy.context.active_object
post.scale = (0.02, 0.02, PH)
post.data.materials.append(flat("post", (0.85, 0.85, 0.85)))
black_e = bpy.data.materials.new("mask_black")
black_e.use_nodes = True
black_e.node_tree.nodes.remove(black_e.node_tree.nodes["Principled BSDF"])
em = black_e.node_tree.nodes.new("ShaderNodeEmission")
em.inputs[0].default_value = (0, 0, 0, 1)
black_e.node_tree.links.new(em.outputs[0], black_e.node_tree.nodes["Material Output"].inputs[0])
white_e = bpy.data.materials.new("mask_white")      # PB005: the trunk in the crown masks
white_e.use_nodes = True
white_e.node_tree.nodes.remove(white_e.node_tree.nodes["Principled BSDF"])
em_w = white_e.node_tree.nodes.new("ShaderNodeEmission")
em_w.inputs[0].default_value = (1, 1, 1, 1)
white_e.node_tree.links.new(em_w.outputs[0], white_e.node_tree.nodes["Material Output"].inputs[0])

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.clip_end = 400
sc.collection.objects.link(cam)
sc.camera = cam


def view_dir(down_deg, yaw_deg):
    """unit vector from the target to the camera: yaw turns the camera from Godot +Z towards +X"""
    a, y = math.radians(down_deg), math.radians(yaw_deg)
    return g2b(math.cos(a) * math.sin(y), math.sin(a), math.cos(a) * math.cos(y)).normalized()


DIRS = {"native": view_dir(39.8, 0.0), "comp": view_dir(35.7, 12.0), "back": view_dir(39.8, 180.0),
        "d9_y45": view_dir(9.0, 45.0), "d9_y-45": view_dir(9.0, -45.0), "d19_y45": view_dir(19.0, 45.0),
        "d19_y-45": view_dir(19.0, -45.0), "under_y45": view_dir(9.0, 45.0), "under_y225": view_dir(9.0, 225.0)}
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


FOLIAGE = {}
for kind_, ms in SRC.items():
    o = next(o for o in ms if o.name.split(".")[0].endswith("_Crown"))
    a = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", a)
    FOLIAGE[kind_] = a.reshape(-1, 3)


def foliage_box(src, m):
    """left, top, right, bottom of a placed tree's foliage on screen, in pixels"""
    w = FOLIAGE[src] @ np.array(m.to_3x3()).T + np.array(m.translation) - np.array(state["target"])
    x = state["w"] / 2 + (w @ np.array(state["right"])) * state["ppm"]
    y = state["h"] / 2 - (w @ np.array(state["up"])) * state["ppm"]
    return [round(float(v), 1) for v in (x.min(), y.min(), x.max(), y.max())]


def mode(kind):
    for data, mats in orig.items():
        for i, m in enumerate(mats):
            if kind == "crownmask":      # PB005: the crown black, the trunk white, so the crown's pixels can be told
                data.materials[i] = black_e if "foliage" in m.name else white_e
            else:
                data.materials[i] = clay if kind == "clay" else (black_e if kind == "mask" else m)


def want(name):
    return not ONLY or name in ONLY


def shot(name, kind, trees, fig_at=None, ruler_at=None, ring_at=None, post_at=None):
    """trees: (label, source, Blender matrix). Renders the frame and records its layout."""
    layout[name] = {"px_per_m": state["ppm"], "size_px": [state["w"], state["h"]], "view": state["view"],
                    "figure_px": None if fig_at is None else pixel(fig_at),
                    "trees": [{"tree": lab, "source": src, "pivot_px": pixel(m.translation),
                               "pivot_m": [round(v, 3) for v in m.translation],
                               "crown_box_px": foliage_box(src, m)} for lab, src, m in trees]}
    if not want(name):
        return
    clear()
    for lab, src, m in trees:
        place(src, m)
    for o in fig_parts:
        o.hide_render = fig_at is None
    for o in ruler_parts:
        o.hide_render = ruler_at is None
    if fig_at is not None:
        figure.location = fig_at
    if ruler_at is not None:
        ruler.location = ruler_at
    ring.hide_render = ring_at is None
    post.hide_render = post_at is None
    if ring_at is not None:
        ring.location = Vector(ring_at) + Vector((0, 0, 0.006))
    if post_at is not None:
        post.location = Vector(post_at) + Vector((0, 0, PH / 2))
    ground.hide_render = kind in ("mask", "crownmask")
    back.inputs[0].default_value = BACK_WHITE if kind in ("mask", "crownmask") else BACK_DARK
    mode(kind if kind in ("clay", "mask", "crownmask") else "color")
    sc.cycles.samples = MASK_SAMPLES if kind in ("mask", "crownmask") else SAMPLES
    light("warm" if kind == "warm" else "neutral")
    sc.render.resolution_x, sc.render.resolution_y = state["w"], state["h"]
    sc.render.resolution_percentage = int(os.environ.get("PB005_RES_PERCENT", "100"))   # a trial value; the packet uses 100
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, state["w"], state["h"], "ortho scale %.4f m" % cam.data.ortho_scale)

I4 = Matrix.Identity(4)
# the four test transforms: yaw in radians about Godot +Y, uniform factor on the Godot scale (1.13, 0.97, 1.13)
TESTS = [("t1", 0.52, 1.04), ("t2", 2.77, 1.10), ("t3", 1.10, 0.86), ("t4", -0.67, 0.73)]
BASE = (1.13, 0.97, 1.13)


def test_matrix(yaw, f, x):
    return yaw_scale(math.degrees(yaw), BASE[0] * f, BASE[1] * f, BASE[2] * f, (x, 0.0, 0.0))


def pair():
    """PB004 left and PB005 right, 1.65 m either side of the axis along the camera's right, on the ground"""
    r = Vector((state["right"].x, state["right"].y, 0)).normalized()
    return [("pb004", "pb004", Matrix.Translation(-1.65 * r)), ("pb005", "pb005", Matrix.Translation(1.65 * r))]


def tpair(t):
    """PB004 left and PB005 right at test transform t, 1.65 m times the transform's factor either side of the axis"""
    r = Vector((state["right"].x, state["right"].y, 0)).normalized() * 1.65 * max(t[2], 0.9)
    return [("pb004_" + t[0], "pb004", yaw_scale(math.degrees(t[1]), BASE[0] * t[2], BASE[1] * t[2], BASE[2] * t[2], (-r.x, 0.0, r.y))),
            ("pb005_" + t[0], "pb005", yaw_scale(math.degrees(t[1]), BASE[0] * t[2], BASE[1] * t[2], BASE[2] * t[2], (r.x, 0.0, -r.y)))]


def both(name, kind, trees):
    """a frame and its crown mask under the same camera"""
    shot(name, kind, trees)
    shot("crownmask_" + name, "crownmask", trees)


aim("native", 0.0, 2.05, 1000, 560, NAT)
shot("pair_clay_native", "clay", pair())
both("pair_color_native", "color", pair())
both("pair_warm_native", "warm", pair())
aim("comp", 0.0, 1.9, 1000, 560, NAT)
shot("pair_clay_comp", "clay", pair())
for view in ("comp", "d9_y45", "d9_y-45", "d19_y45", "d19_y-45"):
    aim(view, 0.0, 1.9 if view == "comp" else 1.55, 1000, 560, NAT)
    both("pair_warm_%s" % view, "warm", pair())
for t in TESTS:
    for view in ("native", "comp", "d9_y45", "d9_y-45", "d19_y45", "d19_y-45"):
        aim(view, 0.0, (2.05 if view == "native" else 1.9 if view == "comp" else 1.55) * t[2], 1000, 560, NAT)
        both("tpair_warm_%s_%s" % (t[0], view), "warm", tpair(t))
XS = (-4.35, -1.45, 1.45, 4.35)
for src in ("pb005", "pb004"):
    row = [("%s_%s" % (src, t[0]), src, test_matrix(t[1], t[2], x)) for t, x in zip(TESTS, XS)]
    for kind in ("color", "warm"):
        aim("native", 0.0, 1.55, 1380, 480, NAT)
        both("four_%s_%s" % (kind, src), kind, row)
for src in ("pb005", "pb004"):
    for side, view in (("front", "native"), ("back", "back")):
        aim(view, 0.0, 1.62, 640, 720, 225.0)
        shot("close_warm_%s_%s" % (src, side), "warm", [(src, src, I4)])
# the layout covers every frame, whichever were rendered in this run
with open(os.path.join(OUT, "pb005_frame_layout.json"), "w") as fh:
    json.dump({"samples": SAMPLES, "mask_samples": MASK_SAMPLES,
               "glb_sha256": {k: hashlib.sha256(open(p, "rb").read()).hexdigest()
                              for k, p in (("pb005", GLB_B), ("pb004", GLB_P))},
               "note": "pivot_px is the pixel of a tree's pivot, x from the left and y from the top; "
                       "crown_box_px is left, top, right, bottom. No frame has a figure or ruler",
               "test_transforms": [{"name": n, "yaw_rad": y, "godot_scale": [round(v * f, 4) for v in BASE]} for n, y, f in TESTS],
               "frames": layout}, fh, indent=1)
