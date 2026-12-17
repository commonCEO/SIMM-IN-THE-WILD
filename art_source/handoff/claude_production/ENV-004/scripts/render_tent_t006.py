"""ENV-004 T005/T006 comparison frames (Fable). Blender Cycles renders of the two exported GLBs. Not Godot frames.

  blender -b --factory-startup --python-exit-code 1 -P render_tent_t006.py -- <t005.glb> <t006.glb> <out_dir> [samples] [only]

Adapted from render_tent_t005.py: the light rig, view transform, ground, native proxy, mask rule and the play
cameras are unchanged. T006 changes only the colour texture, so the frames pair T005 and T006 under three lights
and add close views of the right slope, the front panel and the hem. Each tent is rendered on its own with the same
camera, light and ground, and t006_sheet.py sets the frames side by side.

Cameras, all orthographic (Godot to Blender (x, y, z) -> (x, -z, y)):
  front  39.8 degrees down, looking along Godot -Z: straight at the entrance (the playable camera)
  side   35 degrees down, the camera turned 31 degrees towards Godot +X: the entrance and the right slope
  rear   30 degrees down from straight behind (yaw 180 degrees): the back wall and both slopes
  alt    25 degrees down from the back left (yaw 220 degrees): the back wall and the left slope

Frames (name, size, scale):
  {t005,t006}_{neutral,warm,dim,native_warm,native_dim}_{front,side,rear}
                                       300 by 300 (front, rear) and 360 by 340 (side) px at 112.5 px per metre with
                                       the tent at a uniform scale of 0.875 (98.4 px per model metre)
  {t005,t006}_mask_{front,side}        part masks at the same play scale
  close_slope_{neutral,warm,dim}_{t005,t006}  side camera, 225 px per metre, model scale 1: the right slope
  close_flap_{neutral,warm,dim}_{t005,t006}   front camera, 300 px per metre, model scale 1: the front panel
  close_hem_{neutral,warm}_{t005,t006}        side camera, 300 px per metre, model scale 1: the right hem and the
                                              front panel's hem where they meet the ground
  {t005,t006}_{clay,color}_{side,alt,rear}  760 by 640 px at 225 px per metre, neutral light, model scale 1
Mask frames: each part as a flat colour (MASK), with the canvas and the ridge split into outside and inside by
t003_paint.interior() on face centres and normals (the rule the T003 to T006 paint uses).

Lights (W005 values). Neutral: a white sun of strength pi from the native sun's direction (Godot rotation
(-50, -109, 0), 4.8 degrees wide) and a uniform white ambient of 0.5. Warm: that sun in ffe2b7 at 1.41 x pi, a
shadowless fill from (-19, 13, 0) in ffdfb8 at 0.24 x pi, world a gradient of the native sky colours at 0.64 x 0.75.
Dim (new for T006): the warm rig with the sun at 0.40 x its warm strength and the fill and sky at 0.60 x, a stand-in
for late or overcast light. ASSUMED: a Godot light of energy 1 equals a Blender sun of strength pi. Standard view
transform, no Filmic, no SSAO, no fog. Ground: a stand-in sand albedo d2b48c (not the camp's ground material). The
native_* frames add albedo x ambient as unoccluded emission with no bounces (the T003 native proxy). Cycles traces
real occlusion in the plain frames, which Godot without SSAO or GI does not.
Writes t006_frame_layout.json: per frame, the pixel of the tent's pivot and of named points on it.
"""
import bpy, sys, os, math, json, hashlib
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
GLB5, GLB6, OUT = argv[0], argv[1], argv[2]
SAMPLES = int(argv[3]) if len(argv) > 3 else 96
ONLY = [v for v in (argv[4] if len(argv) > 4 else "").split(",") if v]
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import t003_paint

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
for key, path in (("t005", GLB5), ("t006", GLB6)):
    ROOT[key], SRC[key] = load(path)
orig = {o: [s.material for s in o.material_slots] for ms in SRC.values() for o in ms}
orig_idx = {o: [p.material_index for p in o.data.polygons] for o in orig}
clay = flat("clay", (0.55, 0.55, 0.55))
clay.node_tree.nodes["Principled BSDF"].inputs["Specular"].default_value = 0.2

# mask colours (sRGB, Standard view: emission 1 renders as the colour itself)
MASK = {"canvas_out": "ff0000", "canvas_in": "00ff00", "wood_out": "0000ff", "wood_in": "00ffff",
        "twine": "ffff00", "vine": "ff00ff"}
mask_mats = {k: emit("mask_" + k, lin(v)) for k, v in MASK.items()}
MID = {"tent_canvas": 0.0, "tent_wood": 0.5, "tent_leaf": 1.0}
DIMS = None


def part_of(o):
    return o.name.split(".")[0].rsplit("_", 1)[1]


def face_class(o):
    """Mask class per face: interior() on face centres and normals (object space = Blender space here)."""
    me = o.data
    n = len(me.polygons)
    cen = np.zeros(n * 3)
    nrm = np.zeros(n * 3)
    me.polygons.foreach_get("center", cen)
    me.polygons.foreach_get("normal", nrm)
    mats = [orig[o][i].name.split(".")[0] for i in orig_idx[o]]
    mid = np.array([MID[m] for m in mats])
    inside, _ = t003_paint.interior(cen.reshape(n, 3), nrm.reshape(n, 3), mid, DIMS)
    part = part_of(o)
    out = []
    for k in range(n):
        if part == "Vine":
            out.append("vine")
        elif mats[k] == "tent_wood":
            out.append("wood_in" if inside[k] > 0 else "wood_out")
        elif part == "Poles":
            out.append("twine")
        else:
            out.append("canvas_in" if inside[k] > 0 else "canvas_out")
    return out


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


DIM_SUN, DIM_SKY = 0.40, 0.60


def light(kind):
    if kind in ("warm", "dim"):
        k_sun, k_sky = (DIM_SUN, DIM_SKY) if kind == "dim" else (1.0, 1.0)
        sun.data.color = lin("ffe2b7")
        sun.data.energy = 1.41 * math.pi * k_sun
        fill.data.energy = 0.24 * math.pi * k_sky
        ambient.inputs["Fac"].default_value = 1.0
        bg.inputs[1].default_value = 0.64 * 0.75 * k_sky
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


DIRS = {"front": view_dir(39.8, 0.0), "side": view_dir(35.0, 31.0), "alt": view_dir(25.0, 220.0), "rear": view_dir(30.0, 180.0)}
NAT, FIT = 112.5, 0.875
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


# named points on a tent (Blender metres at model scale, pivot at the origin)
POINTS = {"ridge_front": (0.0, -0.80, 1.43), "doorway_centre": (0.48, -0.80, 0.40), "doorway_floor": (0.45, -0.60, 0.01),
          "right_foot": (1.02, -0.90, 0.05), "vine_canvas_cluster": (0.62, -0.62, 0.62), "right_wall_mid": (0.55, 0.0, 0.70),
          "left_flap": (-0.45, -0.85, 0.45), "sand_right": (1.60, -0.40, 0.0), "rear_right_foot": (1.02, 0.90, 0.05),
          "ridge_right": (0.12, 0.10, 1.38)}


def want(name):
    return not ONLY or name in ONLY


FACE = {}


def native_copy(m, amb):
    """A copy of m that adds albedo x amb as emission: ambient light that nothing occludes, as in Godot without SSAO
    or GI. Used with no bounces, so the sun is the only traced light (direct, with shadows)."""
    n = m.copy()
    nt = n.node_tree
    bsdf = [x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"][0]
    links = [l for l in nt.links if l.to_socket == bsdf.inputs["Base Color"]]
    mul = nt.nodes.new("ShaderNodeVectorMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = amb
    if links:
        nt.links.new(links[0].from_socket, mul.inputs[0])
    else:
        mul.inputs[0].default_value = bsdf.inputs["Base Color"].default_value[:3]
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(mul.outputs[0], em.inputs["Color"])
    add = nt.nodes.new("ShaderNodeAddShader")
    outn = [x for x in nt.nodes if x.type == "OUTPUT_MATERIAL"][0]
    nt.links.new(bsdf.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], outn.inputs["Surface"])
    return n


# unoccluded ambient for the native proxy: neutral is the uniform white 0.5; warm is the native sky's horizon and
# zenith colours averaged (linear) at the warm world strength 0.48. A flat stand-in for Godot's sky ambient.
AMB = {"neutral": (0.5, 0.5, 0.5),
       "warm": tuple(0.48 * 0.5 * (a + b) for a, b in zip(lin("d2dbca"), lin("7b9eae"))),
       "dim": tuple(DIM_SKY * 0.48 * 0.5 * (a + b) for a, b in zip(lin("d2dbca"), lin("7b9eae")))}
NATIVE = {k: {m: native_copy(m, a) for m in {m for ms in orig.values() for m in ms}} for k, a in AMB.items()}
SAND_NATIVE = {k: native_copy(sand, a) for k, a in AMB.items()}


def set_mode(kind):
    native = kind.startswith("native_")
    ground.data.materials[0] = SAND_NATIVE[kind[7:]] if native else sand
    for o, mats in orig.items():
        if kind == "mask":
            if o not in FACE:
                FACE[o] = face_class(o)
            o.data.materials.clear()
            for k in MASK:
                o.data.materials.append(mask_mats[k])
            keys = list(MASK)
            o.data.polygons.foreach_set("material_index", [keys.index(c_) for c_ in FACE[o]])
            continue
        if len(o.data.materials) != len(mats) or any(a is not b for a, b in zip(o.data.materials, mats)):
            o.data.materials.clear()
            for m in mats:
                o.data.materials.append(m)
            o.data.polygons.foreach_set("material_index", orig_idx[o])
        for i, m in enumerate(mats):
            o.material_slots[i].material = clay if kind == "clay" else (NATIVE[kind[7:]][m] if native else m)


def shot(name, kind, key, scale):
    layout[name] = {"px_per_m": state["ppm"], "tent_scale": scale, "size_px": [state["w"], state["h"]],
                    "view": state["view"], "tent": key, "pivot_px": pixel((0, 0, 0)),
                    "points_px": {n: pixel(tuple(c_ * scale for c_ in p)) for n, p in POINTS.items()}}
    if not want(name):
        return
    for k in ROOT:
        for o in SRC[k]:
            o.hide_render = k != key
        ROOT[k].scale = (scale, scale, scale)
    bpy.context.view_layer.update()
    ground.hide_render = kind == "mask"
    back.inputs[0].default_value = (0, 0, 0, 1) if kind == "mask" else (0.03, 0.03, 0.03, 1)
    sc.cycles.max_bounces = 0 if kind.startswith("native_") else 12
    if kind == "mask":
        sc.cycles.samples, sc.render.filter_size = 16, 0.01
        bg.inputs[1].default_value = 0.0
        sun.data.energy = fill.data.energy = 0.0
    else:
        sc.cycles.samples, sc.render.filter_size = SAMPLES, 1.5
        light("warm" if kind.endswith("warm") else "dim" if kind.endswith("dim") else "neutral")
        if kind.startswith("native_"):
            bg.inputs[1].default_value = 0.0
    set_mode(kind if kind in ("clay", "mask") or kind.startswith("native_") else "color")
    sc.render.resolution_x, sc.render.resolution_y = state["w"], state["h"]
    sc.render.resolution_percentage = 100
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, state["w"], state["h"], "ortho scale %.4f m" % cam.data.ortho_scale)


# the frame numbers the T003 paint uses (T006 keeps T005's geometry, so T005's build info gives them)
with open(os.path.join(os.path.dirname(GLB5), "tent_t005_build_info.json")) as fh:
    BI = json.load(fh)
DIMS = BI["paint_dims"]
KEYS = ("t005", "t006")

for view, (w, h) in (("front", (300, 300)), ("side", (360, 340)), ("rear", (300, 300))):
    for key in KEYS:
        for kind in ("neutral", "warm", "dim", "native_warm", "native_dim") + (("mask",) if view != "rear" else ()):
            aim(view, (0.0, 0.0, 0.55 * FIT), w, h, NAT)
            shot("%s_%s_%s" % (key, kind, view), kind, key, FIT)
for key in KEYS:
    for kind in ("neutral", "warm", "dim"):
        aim("side", (0.50, 0.05, 0.62), 640, 600, 225.0)
        shot("close_slope_%s_%s" % (kind, key), kind, key, 1.0)
        aim("front", (-0.38, -0.85, 0.62), 600, 560, 300.0)
        shot("close_flap_%s_%s" % (kind, key), kind, key, 1.0)
    for kind in ("neutral", "warm"):
        aim("side", (0.35, -0.55, 0.20), 640, 360, 300.0)
        shot("close_hem_%s_%s" % (kind, key), kind, key, 1.0)
    for kind in ("clay", "color"):
        for view in ("side", "alt", "rear"):
            aim(view, (0.0, 0.0, 0.60), 760, 640, 225.0)
            shot("%s_%s_%s" % (key, kind, view), kind, key, 1.0)
with open(os.path.join(OUT, "t006_frame_layout.json"), "w") as fh:
    json.dump({"samples": SAMPLES,
               "glb_sha256": {k: hashlib.sha256(open(p, "rb").read()).hexdigest() for k, p in (("t005", GLB5), ("t006", GLB6))},
               "lights": {"dim_sun_share": DIM_SUN, "dim_sky_and_fill_share": DIM_SKY},
               "mask_colours_srgb": MASK, "fit_scale": FIT, "px_per_m": NAT,
               "note": "pixels are x from the left, y from the top; points are at the frame's tent scale",
               "points_blender_m": POINTS, "frames": layout}, fh, indent=1)
