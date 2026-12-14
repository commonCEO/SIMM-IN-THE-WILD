"""ENV-007 BR005/BR006 comparison frames (Fable). Blender Cycles renders of the two exported GLBs. Not Godot frames.

  blender -b --factory-startup --python-exit-code 1 -P render_bush_br006.py -- <br005.glb> <br006.glb> <out_dir> [samples] [only]

Light rig, view transform, ground and native proxy as the ENV-004 T004 frames (render_tent_t004.py); the cameras are
the two the BR006 dispatch asks for and the low one BR005 added, at the bush's authored scale 1.

Cameras, all orthographic (Godot to Blender (x, y, z) -> (x, -z, y)):
  front  39.8 degrees down, looking along Godot -Z: the front of the bush (the playable camera)
  side   35 degrees down, the camera turned 31 degrees towards Godot +X: the front and the right side
  alt    25 degrees down from the back left (yaw 220 degrees): the back and the left side
  low    12 degrees down, from the front (BR005): under the fruit, for the stalks

Frames (name, size, scale):
  {br005,br006}_{neutral,warm,native_neutral,native_warm,clay,mask}_{front,side,low}
                                       150 by 130 px at 112.5 px per metre (play size)
  detail_{neutral,warm,clay,mask}_{front,side,low}_{br005,br006}
                                       560 by 480 px at 600 px per metre: the whole bush up close
  {br005,br006}_packet_{clay,color}_{front,alt}
                                       760 by 640 px at 900 px per metre, neutral light (packet views; the
                                       'packet' prefix keeps them apart from the play-size clay frames)
  close_{crown,shoulder,lowberry}_{clay,color}_{front,side}_{br005,br006}
                                       480 by 400 px at 2400 px per metre, neutral light (BR006): the crown
                                       (centred on Blender 0.03, 0, 0.55 m), the right shoulder (0.29, -0.02, 0.25)
                                       and the lowest right berry (0.249, -0.206, 0.066), for the leaf shells
Mask frames: leaves 00ff00, the hidden inner core ff0000, berries 0000ff, stems ffff00, flat emission, no ground.
The core is told apart from the leaves by connected pieces of the foliage mesh (vertices joined by position):
every core piece has 163 vertex positions; a leaf has 100, 74 (BR006's small leaves), 68 (BR005's small leaves) or
62; a spray (BR005 on: leaves joined at one base vertex) 99, 73, 67 or 61 per leaf plus one; never 163.

Lights (W005 values). Neutral: a white sun of strength pi from the native sun's direction (Godot rotation
(-50, -109, 0), 4.8 degrees wide) and a uniform white ambient of 0.5. Warm: that sun in ffe2b7 at 1.41 x pi, a
shadowless fill from (-19, 13, 0) in ffdfb8 at 0.24 x pi, world a gradient of the native sky colours at 0.64 x 0.75.
ASSUMED: a Godot light of energy 1 equals a Blender sun of strength pi. Standard view transform, no Filmic, no SSAO,
no fog. Ground: a stand-in sand albedo d2b48c (not the camp's ground material). The native_* frames add albedo x
ambient as unoccluded emission with no bounces (the T003 native proxy). Cycles traces real occlusion in the plain
frames, which Godot without SSAO or GI does not.
Writes br006_frame_layout.json: per frame, the pixel of the bush's pivot.
"""
import bpy, sys, os, math, json, hashlib
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
GLB2, GLB3, OUT = argv[0], argv[1], argv[2]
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
for key, path in (("br005", GLB2), ("br006", GLB3)):
    ROOT[key], SRC[key] = load(path)
orig = {o: [s.material for s in o.material_slots] for ms in SRC.values() for o in ms}
orig_idx = {o: [p.material_index for p in o.data.polygons] for o in orig}
clay = flat("clay", (0.55, 0.55, 0.55))
clay.node_tree.nodes["Principled BSDF"].inputs["Specular"].default_value = 0.2

MASK = {"leaf": "00ff00", "core": "ff0000", "berry": "0000ff", "stem": "ffff00"}
mask_mats = {k: emit("mask_" + k, lin(v)) for k, v in MASK.items()}


def part_of(o):
    return o.name.split(".")[0].rsplit("_", 1)[1]


def piece_sizes(o):
    """Per face: the number of distinct vertex positions in its connected piece (vertices joined by position)."""
    me = o.data
    nv = len(me.vertices)
    co = np.zeros(nv * 3)
    me.vertices.foreach_get("co", co)
    key = np.round(co.reshape(nv, 3) * 1e5).astype(np.int64)
    _, pid = np.unique(key, axis=0, return_inverse=True)
    pid = pid.ravel()
    parent = np.arange(pid.max() + 1)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    polys = [list(p.vertices) for p in me.polygons]
    for vs in polys:
        r0 = find(pid[vs[0]])
        for v in vs[1:]:
            r1 = find(pid[v])
            if r1 != r0:
                parent[r1] = r0
    roots = np.array([find(a) for a in range(len(parent))])
    sizes = np.bincount(roots)
    return [int(sizes[roots[pid[vs[0]]]]) for vs in polys]


FACE = {}


def face_class(o):
    part = part_of(o)
    if part == "Berries":
        return ["berry"] * len(o.data.polygons)
    if part == "Stems":
        return ["stem"] * len(o.data.polygons)
    return ["core" if s == 163 else "leaf" for s in piece_sizes(o)]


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


DIRS = {"front": view_dir(39.8, 0.0), "side": view_dir(35.0, 31.0), "alt": view_dir(25.0, 220.0), "low": view_dir(12.0, 0.0)}
NAT = 112.5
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


def want(name):
    return not ONLY or name in ONLY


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


AMB = {"neutral": (0.5, 0.5, 0.5),
       "warm": tuple(0.48 * 0.5 * (a + b) for a, b in zip(lin("d2dbca"), lin("7b9eae")))}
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


def shot(name, kind, key):
    layout[name] = {"px_per_m": state["ppm"], "size_px": [state["w"], state["h"]], "view": state["view"], "bush": key,
                    "pivot_px": pixel((0, 0, 0))}
    if not want(name):
        return
    for k in ROOT:
        for o in SRC[k]:
            o.hide_render = k != key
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
        light("warm" if kind.endswith("warm") else "neutral")
        if kind.startswith("native_"):
            bg.inputs[1].default_value = 0.0
    set_mode(kind if kind in ("clay", "mask") or kind.startswith("native_") else "color")
    sc.render.resolution_x, sc.render.resolution_y = state["w"], state["h"]
    sc.render.resolution_percentage = 100
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, state["w"], state["h"], "ortho scale %.4f m" % cam.data.ortho_scale)


KEYS = ("br005", "br006")
TARGET = (0.02, 0.0, 0.30)
for view in ("front", "side", "low"):
    for key in KEYS:
        for kind in ("neutral", "warm", "native_neutral", "native_warm", "clay", "mask"):
            aim(view, TARGET, 150, 130, NAT)
            shot("%s_%s_%s" % (key, kind, view), kind, key)
for view in ("front", "side", "low"):
    for key in KEYS:
        for kind in ("neutral", "warm", "clay", "mask"):
            aim(view, TARGET, 560, 480, 600.0)
            shot("detail_%s_%s_%s" % (kind, view, key), kind, key)
for key in KEYS:
    for kind in ("clay", "color"):
        for view in ("front", "alt"):
            aim(view, TARGET, 760, 640, 900.0)
            shot("%s_packet_%s_%s" % (key, kind, view), kind, key)
CLOSE = {"crown": (0.03, 0.0, 0.55), "shoulder": (0.29, -0.02, 0.25), "lowberry": (0.2493, -0.2056, 0.0657)}
for part, tgt in CLOSE.items():
    for view in ("front", "side"):
        for key in KEYS:
            for kind in ("clay", "color"):
                aim(view, tgt, 480, 400, 2400.0)
                shot("close_%s_%s_%s_%s" % (part, kind, view, key), kind, key)
with open(os.path.join(OUT, "br006_frame_layout.json"), "w") as fh:
    json.dump({"samples": SAMPLES,
               "glb_sha256": {k: hashlib.sha256(open(p, "rb").read()).hexdigest() for k, p in (("br005", GLB2), ("br006", GLB3))},
               "mask_colours_srgb": MASK, "px_per_m_play": NAT, "target_blender_m": TARGET,
               "note": "pixels are x from the left, y from the top",
               "frames": layout}, fh, indent=1)
