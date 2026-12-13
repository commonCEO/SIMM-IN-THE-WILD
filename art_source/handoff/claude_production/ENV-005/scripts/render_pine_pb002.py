"""ENV-005 PB002 framing pine frames (Fable). Blender Cycles renders of exported GLBs. Not Godot frames.

  blender -b --factory-startup --python-exit-code 1 -P render_pine_pb002.py -- <pb002.glb> <pb001.glb> <out_dir> [samples] [only]

This is render_pine_pb001.py with PB002 in the proposed tree's place and PB001 in the compared tree's place, and
PB001 close at all four test transforms. The cameras, lights, stand-ins and materials are render_pine_pb001.py's
(and render_pine_pp003.py's), so that frames of the three packets compare. PB001 stands at the four framing
positions in Codex's native review (E062); PB002 is its revision.

Cameras, all orthographic (Godot to Blender (x, y, z) -> (x, -z, y)):
  native  39.8 degrees down, looking along Godot -Z, 112.5 px per metre: the playable camera's projection (Codex)
  low     10 degrees down, from Godot (4, 4, 8) towards (0, 2.4, 0), as in every tree packet

The four test transforms (Codex, b27a33d, kept at aba0d66): yaw 0.52, 2.77, 1.10 and -0.67 radians about Godot +Y, with a Godot
scale of (1.13, 0.97, 1.13) times 1.04, 1.10, 0.86 and 0.73. They are called t1 to t4 here. The light does not
turn with a tree: every tree in a frame stands under the one sun.

Frames (name, size, scale):
  pair_{clay,color,warm}_native        1000 by 560 px at 112.5 px per metre. PB001 on the left, PB002 on the right,
                                       3.3 m apart, unscaled and unturned. A figure 1.35 m tall stands between
                                       them and a 2 m ruler lies on the ground in front of it
  pair_{clay,color}_low                the same pair in the low view
  mask_native                          the pair as black shapes on white, without ground, figure or ruler
  four_{clay,color,warm}_{pb002,pb001} 1380 by 480 px at 112.5 px per metre, native: one tree at t1, t2, t3 and t4,
                                       from left to right, 2.9 m apart
  mask_four_{pb002,pb001}              the same four as black shapes
  close_{clay,color,warm}_t{1..4}      640 by 720 px at 225 px per metre, native: PB002 alone at one test transform
  close_{clay,warm}_pb001_t{1..4}      PB001 alone at each test transform under the same camera
  top_{clay,warm}_pb002                560 by 520 px at 600 px per metre, native: PB002's tuft, unscaled and unturned
Writes pb002_frame_layout.json: scale, size, the pixel of every tree's pivot, the box of its crown on screen
(the crown's vertices projected) and the pixel of the figure's foot.

Stand-ins. Figure: 1.35 m tall, a head 0.27 m in radius on a body 0.259 m in radius, as in the PP002 and PP003
frames (Codex measured the real G001 rest mesh at 1.40 m at b86c4a4). Ruler: 2.0 m, bands of 10 cm.

Lights. Neutral (clay and color frames): a white sun of strength pi from the native sun's direction
(rotation (-50, -109, 0), 4.8 degrees wide) and a uniform white ambient of 0.5. Approximate warm (warm frames):
that sun in ffe2b7 at 1.41 times pi, a shadowless fill from rotation (-19, 13, 0) in ffdfb8 at 0.24 times pi,
world a gradient of the native sky colours (top 7b9eae, horizon d2dbca, ground 675c3c, ground horizon adb49b) at
0.64 times 0.75. These are the E054 values.
ASSUMED: a Godot light of energy 1 equals a Blender sun of strength pi, and the sky gradient's shape and colours
(they are E020's). Standard view transform: no Filmic, no adjustments, no SSAO, no SSIL, no fog. Not a prediction
of the Godot frame: on PP002 this stand-in read darker than Codex's Godot capture (16.2 % of the crown's middle
window over luma 120 here, 34.25 % of the whole visible crown there). The frames compare shapes and relative
light between trees, no more.
"""
import bpy, sys, os, math, json, hashlib
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
GLB_B, GLB_P, OUT = argv[0], argv[1], argv[2]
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
    assert max(abs(roots[0].matrix_world[i][j] - (i == j)) for i in range(4) for j in range(4)) < 1e-6
    meshes = [o for o in new if o.type == "MESH"]
    for o in meshes:
        assert max(abs(o.matrix_world[i][j] - (i == j)) for i in range(4) for j in range(4)) < 1e-6, o.name
    return meshes


SRC = {"pb002": load(GLB_B), "pb001": load(GLB_P)}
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

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.clip_end = 400
sc.collection.objects.link(cam)
sc.camera = cam


def view_dir(down_deg, yaw_deg):
    """unit vector from the target to the camera: yaw turns the camera from Godot +Z towards +X"""
    a, y = math.radians(down_deg), math.radians(yaw_deg)
    return g2b(math.cos(a) * math.sin(y), math.sin(a), math.cos(a) * math.cos(y)).normalized()


DIRS = {"native": view_dir(39.8, 0.0), "comp": view_dir(35.7, 12.0),
        "low": (g2b(4, 4, 8) - g2b(0, 2.4, 0)).normalized(), "side": view_dir(0.0, 0.0)}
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
    ground.hide_render = kind == "mask"
    back.inputs[0].default_value = BACK_WHITE if kind == "mask" else BACK_DARK
    mode(kind if kind in ("clay", "mask") else "color")
    light("warm" if kind == "warm" else "neutral")
    sc.render.resolution_x, sc.render.resolution_y = state["w"], state["h"]
    sc.render.resolution_percentage = int(os.environ.get("PB002_RES_PERCENT", "100"))   # a trial value; the packet uses 100
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, state["w"], state["h"], "ortho scale %.4f m" % cam.data.ortho_scale)


I4 = Matrix.Identity(4)
T = lambda x, y=0.0: Matrix.Translation((x, y, 0))
# the four test transforms: yaw in radians about Godot +Y, uniform factor on the Godot scale (1.13, 0.97, 1.13)
TESTS = [("t1", 0.52, 1.04), ("t2", 2.77, 1.10), ("t3", 1.10, 0.86), ("t4", -0.67, 0.73)]
BASE = (1.13, 0.97, 1.13)


def test_matrix(yaw, f, x):
    return yaw_scale(math.degrees(yaw), BASE[0] * f, BASE[1] * f, BASE[2] * f, (x, 0.0, 0.0))


X1, X2 = -1.65, 1.65
PAIR = [("pb001", "pb001", T(X1)), ("pb002", "pb002", T(X2))]
FIG = Vector((0.0, 0.0, 0.0))
for view in ("native", "low"):
    for kind in ("clay", "color", "warm"):
        if view == "low" and kind == "warm":
            continue
        aim(view, 0.0, 2.05 if view != "low" else 1.6, 1000, 560, NAT)
        shot("pair_%s_%s" % (kind, view), kind, PAIR, fig_at=FIG, ruler_at=Vector((0.0, -1.9 if view == "low" else -0.75, 0)))
aim("native", 0.0, 2.05, 1000, 560, NAT)
shot("mask_native", "mask", PAIR)
XS = (-4.35, -1.45, 1.45, 4.35)
for src in ("pb002", "pb001"):
    row = [("%s_%s" % (src, t[0]), src, test_matrix(t[1], t[2], x)) for t, x in zip(TESTS, XS)]
    for kind in ("clay", "color", "warm"):
        aim("native", 0.0, 1.55, 1380, 480, NAT)
        shot("four_%s_%s" % (kind, src), kind, row)
    aim("native", 0.0, 1.55, 1380, 480, NAT)
    shot("mask_four_%s" % src, "mask", row)
for t in TESTS:
    for kind in ("clay", "color", "warm"):
        aim("native", 0.0, 1.62, 640, 720, 225.0)
        shot("close_%s_%s" % (kind, t[0]), kind, [("pb002_" + t[0], "pb002", test_matrix(t[1], t[2], 0.0))])
for kind in ("clay", "warm"):
    for t in TESTS:
        aim("native", 0.0, 1.62, 640, 720, 225.0)
        shot("close_%s_pb001_%s" % (kind, t[0]), kind, [("pb001_" + t[0], "pb001", test_matrix(t[1], t[2], 0.0))])
    aim("native", 0.0, 2.52, 560, 520, 600.0)
    shot("top_%s_pb002" % kind, kind, [("pb002", "pb002", I4)])
# the layout covers every frame, whichever were rendered in this run
with open(os.path.join(OUT, "pb002_frame_layout.json"), "w") as fh:
    json.dump({"samples": SAMPLES,
               "glb_sha256": {k: hashlib.sha256(open(p, "rb").read()).hexdigest()
                              for k, p in (("pb002", GLB_B), ("pb001", GLB_P))},
               "note": "pivot_px is the pixel of a tree's pivot, x from the left and y from the top; "
                       "crown_box_px is left, top, right, bottom; figure_px is the pixel of the figure's foot",
               "test_transforms": [{"name": n, "yaw_rad": y, "godot_scale": [round(v * f, 4) for v in BASE]} for n, y, f in TESTS],
               "figure": {"height_m": PH, "head_radius_m": HR, "body_radius_m": BR},
               "frames": layout}, fh, indent=1)
