"""ENV-003 B009 background birch frames (Fable). Blender Cycles renders of exported GLBs. Not Godot frames.
render_birch_b008.py's scene, lights and cameras, with B009's frames: B008 against B009 (B009 rebuilds the fork
between 0.95 and 1.89 m and repaints the bark image; everything else is B008's), plus fork and root close-ups.

  blender -b --factory-startup --python-exit-code 1 -P render_birch_b009.py -- <b009.glb> <b008.glb> <out_dir> [samples] [only]

Cameras, all orthographic (Godot to Blender (x, y, z) -> (x, -z, y)):
  native  39.8 degrees down, looking along Godot -Z: the playable camera's projection as Codex gave it
  comp    35.7 degrees down with 12 degrees of yaw towards +X: the composition view
  reverse 39.8 degrees down from the other side (yaw 180)
  east, west  39.8 degrees down with yaw 90 and 270: the two remaining sides
  low     10 degrees down, from Godot (4, 4, 8) towards (0, 2.4, 0), as in every tree packet
  ob045, ob135, ob225, ob315   oblique: 20 degrees down with yaw 45, 135, 225 and 315 (the four corners)

Every frame stands the trees on one flat ground plane in a flat stand-in grass colour (6f7f3e). No figure, no ruler,
no other staging; nothing of the plane is in the GLB. From 20 degrees down the line of sight through the fork meets
the grass about 3.8 m behind it, so a hole would show grass.

Frames (name, size, scale):
  pair_{clay,color,warm}_{native,comp}, pair_{clay,color}_{reverse,low}
                         1000 by 680 px at 112.5 px per metre: B008 (left) and B009 (right), 3.0 m apart, unscaled,
                         under one camera and one light
  close_{clay,color,warm}_native_{b8,b9}, close_color_{comp,reverse,east,west,low}_{b8,b9}
                         720 by 600 px at 300 px per metre: the lower 1.6 m of one tree, foliage hidden
  fork_color_{native,reverse,east,west,low,ob045,ob135,ob225,ob315}_{b8,b9}, fork_clay_{native,ob045,ob315}_{b8,b9}
                         720 by 600 px at 300 px per metre: the fork, 0.5 to 2.5 m, foliage hidden
  root_color_{ob045,ob135,ob225,ob315}_{b8,b9}
                         720 by 600 px at 300 px per metre: the root collar from the four oblique corners
  limbs_color_{native,reverse,low}_{b8,b9}
                         720 by 800 px at 200 px per metre: the wood from 1.1 m to the top, foliage hidden
  wood_{clay,color}_{b8,b9}
                         600 by 1000 px at 200 px per metre from the low direction: all the wood, foliage hidden
  grid_{native,reverse}_{b8,b9}, grid_close_{native,reverse}_{b8,b9}
                         the check grid in place of the bark image through the same texture coordinates: 4 by 4 cells
                         per tile, hue stepping with u, lightness with v, a black line on each tile's border
Writes b009_frame_layout.json.

Lights, as in the B008 packet. Neutral (clay, color and grid frames): a white sun of strength pi from the native
sun's direction (rotation (-50, -109, 0), 4.8 degrees wide) and a uniform white ambient of 0.5. Approximate warm
(warm frames): that sun in ffe2b7 at 1.41 times pi, a shadowless fill from rotation (-19, 13, 0) in ffdfb8 at 0.24
times pi, world a gradient of the native sky colours (top 7b9eae, horizon d2dbca, ground 675c3c, ground horizon
adb49b) at 0.64 times 0.75 (E054's values). ASSUMED: a Godot light of energy 1 equals a Blender sun of strength pi,
and the sky gradient's shape. Standard view transform: no Filmic, no SSAO, no fog. Not a prediction of the Godot frame.
"""
import bpy, sys, os, math, json, hashlib
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
GLB9, GLB8, OUT = argv[0], argv[1], argv[2]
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


SRC = {"b9": load(GLB9), "b8": load(GLB8)}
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
GROUND = {"dark": ground.data.materials[0], "grass": flat("ground_grass", lin("6f7f3e"), 0.95)}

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
cam.data.clip_end = 400
sc.collection.objects.link(cam)
sc.camera = cam


def view_dir(down_deg, yaw_deg):
    """unit vector from the target to the camera: yaw turns the camera from Godot +Z towards +X"""
    a, y = math.radians(down_deg), math.radians(yaw_deg)
    return g2b(math.cos(a) * math.sin(y), math.sin(a), math.cos(a) * math.cos(y)).normalized()


DIRS = {"native": view_dir(39.8, 0.0), "comp": view_dir(35.7, 12.0), "reverse": view_dir(39.8, 180.0),
        "east": view_dir(39.8, 90.0), "west": view_dir(39.8, 270.0),
        "low": (g2b(4, 4, 8) - g2b(0, 2.4, 0)).normalized(),
        "ob045": view_dir(20.0, 45.0), "ob135": view_dir(20.0, 135.0), "ob225": view_dir(20.0, 225.0),
        "ob315": view_dir(20.0, 315.0)}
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


# the check grid: one texture tile is 4 by 4 cells, hue steps with u (red, yellow, green, blue), lightness with v,
# and a black line on the tile's own border; a wrap jump or seam breaks the cells
G = 256
gy, gx = np.mgrid[0:G, 0:G]
hues = np.array([[0.85, 0.25, 0.2], [0.9, 0.8, 0.2], [0.25, 0.7, 0.3], [0.25, 0.4, 0.9]])
cell_u, cell_v = gx // (G // 4), gy // (G // 4)
rgb = hues[cell_u] * (0.45 + 0.18 * cell_v)[..., None]
rgb[((gx % (G // 4)) < 3) | ((gy % (G // 4)) < 3)] *= 0.6
rgb[(gx < 6) | (gy < 6)] = 0.02
grid_img = bpy.data.images.new("check_grid", G, G)
grid_img.pixels.foreach_set(np.concatenate([rgb, np.ones((G, G, 1))], axis=2).astype(np.float32).ravel())
grid = bpy.data.materials.new("uv_grid")
grid.use_nodes = True
gt = grid.node_tree.nodes.new("ShaderNodeTexImage")
gt.image = grid_img
gt.interpolation = "Closest"
grid.node_tree.links.new(gt.outputs["Color"], grid.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
grid.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8


def mode(kind):
    for data, mats in orig.items():
        for i, m in enumerate(mats):
            if kind == "clay":
                data.materials[i] = clay
            elif kind == "grid" and m.name.startswith("birch_bark"):
                data.materials[i] = grid
            else:
                data.materials[i] = m


def is_foliage(o):
    return o.name.split(".")[0].endswith("_Foliage")


def want(name):
    return not ONLY or name in ONLY


def shot(name, kind, trees, wood_only=False, floor="grass"):
    """trees: (label, source, Blender matrix). Renders the frame and records its layout."""
    layout[name] = {"px_per_m": state["ppm"], "size_px": [state["w"], state["h"]], "view": state["view"],
                    "trees": [{"tree": lab, "source": src, "pivot_px": pixel(m.translation),
                               "pivot_m": [round(v, 3) for v in m.translation],
                               "foliage_box_px": foliage_box(src, m)} for lab, src, m in trees]}
    if not want(name):
        return
    clear()
    for lab, src, m in trees:
        for o in place(src, m):
            o.hide_render = wood_only and is_foliage(o)
    mode(kind)
    ground.data.materials[0] = GROUND[floor]
    light("warm" if kind == "warm" else "neutral")
    sc.render.resolution_x, sc.render.resolution_y = state["w"], state["h"]
    sc.render.resolution_percentage = int(os.environ.get("B009_RES_PERCENT", "100"))   # a trial value; the packet uses 100
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, state["w"], state["h"], "ortho scale %.4f m" % cam.data.ortho_scale)


I4 = Matrix.Identity(4)
PAIR = [("b008", "b8", Matrix.Translation((-1.5, 0, 0))), ("b009", "b9", Matrix.Translation((1.5, 0, 0)))]
# B008 and B009 side by side, unscaled, under one camera and one light
for kind, view in (("clay", "native"), ("color", "native"), ("warm", "native"), ("clay", "comp"), ("color", "comp"),
                   ("warm", "comp"), ("clay", "reverse"), ("color", "reverse"), ("clay", "low"), ("color", "low")):
    aim(view, 0.0, 2.6 if view != "low" else 2.3, 1000, 680, NAT)
    shot("pair_%s_%s" % (kind, view), kind, PAIR)
TREES = ("b8", "b9")
# the lower 1.6 m of each, close, from every side
CLOSE = (("clay", "native"), ("color", "native"), ("warm", "native"), ("color", "comp"), ("color", "reverse"),
         ("color", "east"), ("color", "west"), ("color", "low"))
for src in TREES:
    for kind, view in CLOSE:
        aim(view, 0.0, 0.70 if view != "low" else 0.85, 720, 600, 300.0)
        shot("close_%s_%s_%s" % (kind, view, src), kind, [(src, src, I4)], wood_only=True)
# the fork, close, from every side and the four oblique corners
FORK = [("color", v) for v in ("native", "reverse", "east", "west", "low", "ob045", "ob135", "ob225", "ob315")]
FORK += [("clay", v) for v in ("native", "ob045", "ob315")]
for src in TREES:
    for kind, view in FORK:
        aim(view, 0.05, 1.50, 720, 600, 300.0)
        shot("fork_%s_%s_%s" % (kind, view, src), kind, [(src, src, I4)], wood_only=True)
    for view in ("ob045", "ob135", "ob225", "ob315"):
        aim(view, 0.0, 0.45, 720, 600, 300.0)
        shot("root_color_%s_%s" % (view, src), "color", [(src, src, I4)], wood_only=True)
# the limbs, close
for src in TREES:
    for view in ("native", "reverse", "low"):
        aim(view, 0.0, 3.0, 720, 800, 200.0)
        shot("limbs_color_%s_%s" % (view, src), "color", [(src, src, I4)], wood_only=True)
# all the wood from the low direction, and the colour grid through the same texture coordinates
for src in TREES:
    for kind in ("clay", "color"):
        aim("low", 0.0, 2.35, 600, 1000, 200.0)
        shot("wood_%s_%s" % (kind, src), kind, [(src, src, I4)], wood_only=True)
    for view in ("native", "reverse"):
        aim(view, 0.0, 2.35, 600, 1000, 200.0)
        shot("grid_%s_%s" % (view, src), "grid", [(src, src, I4)], wood_only=True)
        aim(view, 0.05, 1.50, 720, 600, 300.0)
        shot("grid_close_%s_%s" % (view, src), "grid", [(src, src, I4)], wood_only=True)
with open(os.path.join(OUT, "b009_frame_layout.json"), "w") as fh:
    json.dump({"samples": SAMPLES,
               "glb_sha256": {k: hashlib.sha256(open(p, "rb").read()).hexdigest() for k, p in (("b009", GLB9), ("b008", GLB8))},
               "note": "pivot_px is the pixel of a tree's pivot, x from the left and y from the top; "
                       "foliage_box_px is left, top, right, bottom", "frames": layout}, fh, indent=1)
