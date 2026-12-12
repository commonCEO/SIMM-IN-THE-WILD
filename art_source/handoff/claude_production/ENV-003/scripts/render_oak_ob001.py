"""ENV-003 OB001 background oak frames (Fable). Blender Cycles renders of exported GLBs. Not Godot frames.

  blender -b --factory-startup --python-exit-code 1 -P render_oak_ob001.py -- <ob001.glb> <ob001_silhouette.glb> <op002.glb> <bk001.glb> <out_dir> [samples] [only]

Cameras, all orthographic (Godot to Blender (x, y, z) -> (x, -z, y)):
  native  39.8 degrees down, looking along Godot -Z: the playable camera's projection as Codex gave it
  comp    35.7 degrees down with 12 degrees of yaw towards +X: the composition view (Codex, e0a3a98)
  low     10 degrees down, from Godot (4, 4, 8) towards (0, 2.4, 0), as in every tree packet

The overlap test is Codex's, in Godot metres: OP002 at the origin; a near neighbour at (-2.2, 0, -0.5) with basis
columns (1.071302, 0, 0.249625), (0, 0.933333, 0), (-0.226932, 0, 0.973911); a further neighbour at
(-2.7, 0, -2.5) with scale (1.0667, 1, 0.9667) and no yaw. Both neighbours are BK001 ("bk" frames) or OB001 ("ob").

Frames (name, size, scale):
  overlap_{clay,color,warm}_native_{bk,ob}   1000 by 680 px at 112.5 px per metre: the overlap test
  overlap_{clay,warm}_comp_{bk,ob}           the same in the composition view
  sil_clay_{native,comp}                     the overlap test with the silhouette build (lobes only) as neighbours
  trio_{clay,color,warm}_native              1200 by 680 px: BK001, OB001 and OP002 from left to right, unscaled,
  trio_{color,clay}_low                      under one camera and one light, nothing in front of any of them
  row_{clay,color,warm}_native               1760 by 620 px: five OB001 3 m apart, turned by 0, 72, 144, 216 and
                                             288 degrees, with slot-like scales
  edge_{clay,color,warm}                     900 by 660 px at 300 px per metre, native direction: the lower front
                                             of one OB001, as it shows where a tree stands at the frame's edge
  foot_{clay,color}                          700 by 420 px at 300 px per metre, native direction: the root flare
  ob001_bark_{color,checker}                 600 by 800 px at 300 px per metre, low direction: trunk, foot and
                                             forks with the delivered bark and with a UV checker in its place
Writes ob001_frame_layout.json: scale, size, the pixel of every tree's pivot and the
box of its foliage on screen (the foliage's vertices projected; other trees may stand in front of part of it).

Stand-ins. Figure: 1.40 m tall with a head 0.27 m in radius on a body 0.25 m in radius (the figure of the OP002
packet), standing 1.2 m in front of OB001's pivot and 0.9 m to its right in the trio frames. Ruler: 2.0 m, bands of 10 cm.

Lights. Neutral (clay, color, sil and bark frames): a white sun of strength pi from the native sun's direction
(rotation (-50, -109, 0), 4.8 degrees wide) and a uniform white ambient of 0.5. Approximate warm (warm frames):
that sun in ffe2b7 at 1.41 times pi, a shadowless fill from rotation (-19, 13, 0) in ffdfb8 at 0.24 times pi,
world a gradient of the native sky colours (top 7b9eae, horizon d2dbca, ground 675c3c, ground horizon adb49b) at
0.64 times 0.75. These are the E054 values, which Codex gave again at e0a3a98.
ASSUMED: a Godot light of energy 1 equals a Blender sun of strength pi, and the sky gradient's shape and colours
(they are E020's). Standard view transform: no Filmic, no adjustments, no SSAO, no SSIL, no fog. Not a prediction
of the Godot frame. One calibration point exists: Codex measured OP002 in Godot at median leaf 597621, 90th
percentile CACC3E and 26.5 % of leaf pixels over luma 150; the same measure on OP002's warm frames of this kind
gave 5B7326, C6C73B and 25.7 %.
"""
import bpy, sys, os, math, json, hashlib
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
GLBO, GLBS, GLB2, GLBK, OUT = argv[0], argv[1], argv[2], argv[3], argv[4]
SAMPLES = int(argv[5]) if len(argv) > 5 else 96
ONLY = [v for v in (argv[6] if len(argv) > 6 else "").split(",") if v]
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


SRC = {"ob": load(GLBO), "sil": load(GLBS), "op2": load(GLB2), "bk": load(GLBK)}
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


NEAR = godot_basis((1.071302, 0, 0.249625), (0, 0.933333, 0), (-0.226932, 0, 0.973911), (-2.2, 0, -0.5))
FAR = godot_basis((1.0667, 0, 0), (0, 1, 0), (0, 0, 0.9667), (-2.7, 0, -2.5))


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


# figure: 1.40 m tall, head 0.27 m in radius, body 0.25 m in radius (the check figure of the OP002 packet)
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

# UV checker for the bark frame: 4 columns by 16 rows per tile, each column its own hue, rows alternate in value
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
bark_mat = next(m for o in SRC["ob"] for m in orig[o.data] if m.name.startswith("oak_ob001_bark"))
bark_tex = next(n for n in bark_mat.node_tree.nodes if n.type == "TEX_IMAGE")
bark_img = bark_tex.image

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
        "low": (g2b(4, 4, 8) - g2b(0, 2.4, 0)).normalized()}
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
    o = next(o for o in ms if o.name.split(".")[0].endswith("_Foliage"))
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
            data.materials[i] = clay if kind == "clay" else m
    bark_tex.image = chk if kind == "checker" else bark_img


def want(name):
    return not ONLY or name in ONLY


def shot(name, kind, trees, fig_at=None, ruler_at=None):
    """trees: (label, source, Blender matrix). Renders the frame and records its layout."""
    layout[name] = {"px_per_m": state["ppm"], "size_px": [state["w"], state["h"]], "view": state["view"],
                    "trees": [{"tree": lab, "source": src, "pivot_px": pixel(m.translation),
                               "pivot_m": [round(v, 3) for v in m.translation],
                               "foliage_box_px": foliage_box(src, m)} for lab, src, m in trees]}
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
    mode("checker" if kind == "checker" else ("clay" if kind == "clay" else "color"))
    light("warm" if kind == "warm" else "neutral")
    sc.render.resolution_x, sc.render.resolution_y = state["w"], state["h"]
    sc.render.resolution_percentage = int(os.environ.get("OB001_RES_PERCENT", "100"))   # a trial value; the packet uses 100
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, state["w"], state["h"], "ortho scale %.4f m" % cam.data.ortho_scale)


I4 = Matrix.Identity(4)
# the overlap test: OP002 with two neighbours, BK001 or OB001 (or the silhouette build)
for view in ("native", "comp"):
    cz = 2.35 / math.cos(math.radians(39.8 if view == "native" else 35.7))
    for src, kinds in (("bk", ("clay", "color", "warm")), ("ob", ("clay", "color", "warm")), ("sil", ("clay",))):
        for kind in kinds:
            if view == "comp" and kind == "color":
                continue
            name = "sil_clay_%s" % view if src == "sil" else "overlap_%s_%s_%s" % (kind, view, src)
            aim(view, -1.75, cz, 1000, 680, NAT)
            shot(name, kind, [("op002", "op2", I4), ("near", src, NEAR), ("far", src, FAR)],
                 ruler_at=Vector((0.2, -2.3, 0)))
# BK001, OB001 and OP002, unscaled, under one camera and one light
TRIO = [("bk001", "bk", Matrix.Translation((-3.2, 0, 0))), ("ob001", "ob", Matrix.Translation((0.55, 0, 0))),
        ("op002", "op2", Matrix.Translation((3.75, 0, 0)))]
for kind, view in (("clay", "native"), ("color", "native"), ("warm", "native"), ("color", "low"), ("clay", "low")):
    aim(view, 0.0, 3.0 if view == "native" else 2.3, 1200, 680, NAT)
    shot("trio_%s_%s" % (kind, view), kind, TRIO, fig_at=Vector((1.45, -1.2, 0)), ruler_at=Vector((0.0, -2.6, 0)))
# a back row: five OB001 3 m apart, each turned and scaled as a slot might
ROW = [(-6.0, 0, 1.0, 1.0, 1.0), (-3.0, 72, 1.10, 0.9333, 1.0), (0.0, 144, 1.0667, 1.0, 0.9667),
       (3.0, 216, 0.95, 1.05, 0.95), (6.0, 288, 1.0, 1.0, 1.0)]
for kind in ("clay", "color", "warm"):
    aim("native", 0.0, 2.75, 1760, 620, NAT)
    shot("row_%s_native" % kind, kind, [("yaw %d" % yaw, "ob", yaw_scale(yaw, sx, sy, sz, (x, 0, 0)))
                                        for x, yaw, sx, sy, sz in ROW])
# the lower front of one OB001, close: what shows where a tree stands at the frame's edge
for kind in ("clay", "color", "warm"):
    aim("native", -0.75, 1.95, 900, 660, 300.0)
    shot("edge_%s" % kind, kind, [("ob001", "ob", I4)])
# the foot as the playable camera sees it, close
for kind in ("clay", "color"):
    aim("native", 0.0, 0.42, 700, 420, 300.0)
    shot("foot_%s" % kind, kind, [("ob001", "ob", I4)])
# trunk, foot and forks, with the bark and with the checker
for kind in ("color", "checker"):
    aim("low", 0.0, 1.25, 600, 800, 300.0)
    shot("ob001_bark_%s" % kind, kind, [("ob001", "ob", I4)])
# the layout covers every frame, whichever were rendered in this run
with open(os.path.join(OUT, "ob001_frame_layout.json"), "w") as fh:
    json.dump({"samples": SAMPLES,
               "glb_sha256": {k: hashlib.sha256(open(p, "rb").read()).hexdigest()
                              for k, p in (("ob001", GLBO), ("silhouette", GLBS), ("op002", GLB2), ("bk001", GLBK))},
               "note": "pivot_px is the pixel of a tree's pivot, x from the left and y from the top; "
                       "foliage_box_px is left, top, right, bottom",
               "near_matrix_blender": [[round(v, 6) for v in row] for row in NEAR],
               "far_matrix_blender": [[round(v, 6) for v in row] for row in FAR], "frames": layout}, fh, indent=1)
