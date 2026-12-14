"""ENV-009 US001 frames (Fable). Blender Cycles renders of the exported GLB. Not Godot frames.

  blender -b --factory-startup --python-exit-code 1 -P render_understory_us001.py -- <us001.glb> <out_dir> [samples] [only]

Light rig, view transform and native proxy as the ENV-007 BR006 frames (render_bush_br006.py, from the ENV-004 T004
frames). Ground: a stand-in meadow albedo 838e40, chosen so that under the warm light it renders near the painting's
meadow colour (the median of the pine patch, x 1560-1810, y 510-690, is 949237); not the game's ground material. Each piece is rendered alone at its own origin, then the three together
moved apart along Blender x, then the three placed round a proxy tree base.

Cameras, all orthographic (Godot to Blender (x, y, z) -> (x, -z, y)):
  front  39.8 degrees down, looking along Godot -Z: the playable camera
  side   35 degrees down, the camera turned 31 degrees towards Godot +X
  alt    25 degrees down from the back left (yaw 220 degrees)
  back   25 degrees down from straight behind (yaw 180 degrees)
  low    12 degrees down, from the front

Frames (name, size, scale):
  {bank,fan,skirt}_{neutral,warm,native_warm,clay,mask}_{front,side,alt,back,low}   play size, 112.5 px per metre
  detail_{bank,fan,skirt}_{warm,clay,mask}_{front,side,alt}                         600 px per metre
  set_packet_{clay,color}_{front,alt}       the three pieces moved apart (Bank at x -0.95, Fan at x 0.2, Skirt at
                                            x 1.05 m), 450 px per metre, neutral light
  group_{warm,native_warm,clay}_{front,side}       round the proxy tree base with a second Fan and a second Skirt
                                                   (linked copies, turned), 112.5 px per metre
  group_detail_{warm,clay}_{front,side}            the same, 300 px per metre
Mask frames: body ff0000, leaves 00ff00, blades ffff00, flat emission, no ground. Bodies, leaves and blades are told
apart by connected pieces of the mesh (vertices joined by position): a body has 66 or more vertex positions (the
smallest, a Skirt cluster, has 66), an arched blade 34 or 22 (8 or 5 rings of 4 plus tip and root) and every other
leaf 14, 18 or 22. A Skirt grass blade (5 rings) and a Fan broad leaf (5 rings) both have 22: in the Skirt 22 is a
blade, in the Fan a leaf.
Proxy tree base (not in the GLB): a trunk 0.84 m across with a flared foot and four roots, albedo 8a5a32, in the
group frames only. Pieces placed round it with a turn about the vertical, as a level designer would place instances.
Lights (W005 values). Neutral: a white sun of strength pi from the native sun's direction (Godot rotation
(-50, -109, 0), 4.8 degrees wide) and a uniform white ambient of 0.5. Warm: that sun in ffe2b7 at 1.41 x pi, a
shadowless fill from (-19, 13, 0) in ffdfb8 at 0.24 x pi, world a gradient of the native sky colours at 0.64 x 0.75.
ASSUMED: a Godot light of energy 1 equals a Blender sun of strength pi. Standard view transform, no Filmic, no SSAO,
no fog. The native_* frames add albedo x ambient as unoccluded emission with no bounces (the T003 native proxy).
Writes us001_frame_layout.json: per frame, the pixel of each piece's pivot.
"""
import bpy, sys, os, math, json, hashlib
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT = argv[0], argv[1]
SAMPLES = int(argv[2]) if len(argv) > 2 else 96
ONLY = [v for v in (argv[3] if len(argv) > 3 else "").split(",") if v]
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


before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=GLB)
new = [o for o in bpy.data.objects if o not in before]
roots = [o for o in new if o.parent is None]
assert len(roots) == 1, [o.name for o in roots]
for o in new:
    assert max(abs(o.matrix_world[i][j] - (i == j)) for i in range(4) for j in range(4)) < 1e-6, o.name
PIECES = {"bank": None, "fan": None, "skirt": None}
for o in new:
    if o.type == "MESH":
        PIECES[o.name.split(".")[0].split("_", 1)[1].lower()] = o
assert all(PIECES.values()), PIECES
orig = {o: [s.material for s in o.material_slots] for o in PIECES.values()}
clay = flat("clay", (0.55, 0.55, 0.55))
clay.node_tree.nodes["Principled BSDF"].inputs["Specular"].default_value = 0.2
MASK = {"body": "ff0000", "leaf": "00ff00", "blade": "ffff00"}
mask_mats = {k: emit("mask_" + k, lin(v)) for k, v in MASK.items()}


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
    rts = np.array([find(a) for a in range(len(parent))])
    sizes = np.bincount(rts)
    return [int(sizes[rts[pid[vs[0]]]]) for vs in polys]


def face_class(key, o):
    out = []
    for s in piece_sizes(o):
        if s >= 66:
            out.append("body")
        elif s == 34 or (s == 22 and key == "skirt"):
            out.append("blade")
        else:
            out.append("leaf")
    return out


FACE = {k: face_class(k, o) for k, o in PIECES.items()}
FACE_COUNTS = {k: {c: v.count(c) for c in MASK} for k, v in FACE.items()}
print("FACE_CLASSES", FACE_COUNTS)

bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
ground = bpy.context.active_object
meadow = flat("ground_meadow", lin("838e40"), 0.9)
ground.data.materials.append(meadow)

# proxy tree base: trunk, flared foot, four roots (group frames only)
bark = flat("proxy_bark", lin("8a5a32"), 0.85)
PROXY = []
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.42, depth=1.6, location=(0, 0.0, 0.8))
PROXY.append(bpy.context.active_object)
bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.62, radius2=0.42, depth=0.35, location=(0, 0.0, 0.175))
PROXY.append(bpy.context.active_object)
for az, ln in ((-125, 0.95), (-55, 1.05), (20, 0.9), (115, 0.85)):
    a = math.radians(az)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0,
                                         location=(0.5 * ln * math.cos(a), 0.5 * ln * math.sin(a), 0.0))
    r = bpy.context.active_object
    r.scale = (ln * 0.55, 0.16, 0.17)
    r.rotation_euler = (0, 0, a)
    PROXY.append(r)
for p in PROXY:
    p.data.materials.append(bark)
    bpy.ops.object.select_all(action="DESELECT")
    p.select_set(True)
    bpy.context.view_layer.objects.active = p
    bpy.ops.object.shade_smooth()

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


DIRS = {"front": view_dir(39.8, 0.0), "side": view_dir(35.0, 31.0), "alt": view_dir(25.0, 220.0),
        "back": view_dir(25.0, 180.0), "low": view_dir(12.0, 0.0)}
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
GROUND_NATIVE = {k: native_copy(meadow, a) for k, a in AMB.items()}
BARK_NATIVE = {k: native_copy(bark, a) for k, a in AMB.items()}


def set_mode(kind):
    native = kind.startswith("native_")
    ground.data.materials[0] = GROUND_NATIVE[kind[7:]] if native else meadow
    for p in PROXY:
        p.data.materials[0] = clay if kind == "clay" else (BARK_NATIVE[kind[7:]] if native else bark)
    for key, o in PIECES.items():
        mats = orig[o]
        if kind == "mask":
            o.data.materials.clear()
            for k in MASK:
                o.data.materials.append(mask_mats[k])
            keys = list(MASK)
            o.data.polygons.foreach_set("material_index", [keys.index(c_) for c_ in FACE[key]])
            continue
        if len(o.data.materials) != len(mats) or any(a is not b for a, b in zip(o.data.materials, mats)):
            o.data.materials.clear()
            for m in mats:
                o.data.materials.append(m)
            o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
        for i, m in enumerate(mats):
            o.material_slots[i].material = clay if kind == "clay" else (NATIVE[kind[7:]][m] if native else m)


HOME = {k: (Vector((0, 0, 0)), 0.0) for k in PIECES}
SET = {"bank": (Vector((-0.95, 0, 0)), 0.0), "fan": (Vector((0.2, 0, 0)), 0.0), "skirt": (Vector((1.05, 0, 0)), 0.0)}
# round the proxy tree base: the Bank against the front left of the trunk, the Fan at the front right, the Skirt open
# side towards the trunk round the front right root
GROUP = {"bank": (Vector((-0.78, -0.52, 0)), math.radians(-18)), "fan": (Vector((0.92, -0.38, 0)), math.radians(10)),
         "skirt": (Vector((0.42, -0.98, 0)), math.radians(38))}
# repeats for the group frames only: linked copies (same mesh) of the Fan behind the Bank at the left and of the
# Skirt round the right back root
REPEAT = {"fan_b": ("fan", Vector((-1.05, 0.22, 0)), math.radians(150)),
          "skirt_b": ("skirt", Vector((0.95, 0.32, 0)), math.radians(-62))}
COPIES = {}
for k, (src, loc, rot) in REPEAT.items():
    c_ = PIECES[src].copy()
    sc.collection.objects.link(c_)
    c_.location, c_.rotation_euler, c_.hide_render = loc, (0, 0, rot), True
    COPIES[k] = c_


def arrange(where, show, proxy=False):
    for k, o in PIECES.items():
        loc, rot = where[k]
        o.location = loc
        o.rotation_euler = (0, 0, rot)
        o.hide_render = k not in show
    for p in PROXY + list(COPIES.values()):
        p.hide_render = not proxy
    bpy.context.view_layer.update()


def shot(name, kind, pieces, where):
    layout[name] = {"px_per_m": state["ppm"], "size_px": [state["w"], state["h"]], "view": state["view"],
                    "pieces": list(pieces), "pivot_px": {k: pixel(where[k][0]) for k in pieces}}
    if not want(name):
        return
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


PLAY = {"bank": ((0.0, 0.0, 0.13), 180, 120), "fan": ((0.0, 0.0, 0.14), 110, 100), "skirt": ((0.0, 0.0, 0.06), 130, 80)}
DET = {"bank": ((0.0, 0.0, 0.13), 820, 540), "fan": ((0.0, 0.0, 0.14), 480, 420), "skirt": ((0.0, 0.0, 0.06), 600, 360)}
for key in PIECES:
    arrange(HOME, (key,))
    tgt, w, h = PLAY[key]
    for view in ("front", "side", "alt", "back", "low"):
        for kind in ("neutral", "warm", "native_warm", "clay", "mask"):
            aim(view, tgt, w, h, NAT)
            shot("%s_%s_%s" % (key, kind, view), kind, (key,), HOME)
    tgt, w, h = DET[key]
    for view in ("front", "side", "alt"):
        for kind in ("warm", "clay", "mask"):
            aim(view, tgt, w, h, 600.0)
            shot("detail_%s_%s_%s" % (key, kind, view), kind, (key,), HOME)
arrange(SET, tuple(PIECES))
for kind in ("clay", "color"):
    for view in ("front", "alt"):
        aim(view, (0.05, 0.0, 0.12), 1500, 620, 450.0)
        shot("set_packet_%s_%s" % (kind, view), kind, tuple(PIECES), SET)
arrange(GROUP, tuple(PIECES), proxy=True)
for view in ("front", "side"):
    for kind in ("warm", "native_warm", "clay"):
        aim(view, (0.05, -0.2, 0.3), 300, 230, NAT)
        shot("group_%s_%s" % (kind, view), kind, tuple(PIECES), GROUP)
    for kind in ("warm", "clay"):
        aim(view, (0.05, -0.2, 0.3), 800, 600, 300.0)
        shot("group_detail_%s_%s" % (kind, view), kind, tuple(PIECES), GROUP)
with open(os.path.join(OUT, "us001_frame_layout.json"), "w") as fh:
    json.dump({"samples": SAMPLES, "glb_sha256": hashlib.sha256(open(GLB, "rb").read()).hexdigest(),
               "mask_colours_srgb": MASK, "face_classes": FACE_COUNTS, "px_per_m_play": NAT,
               "set_layout_blender_m": {k: [round(c, 3) for c in v[0]] for k, v in SET.items()},
               "group_layout_blender_m_and_turn_deg": {k: [[round(c, 3) for c in v[0]], round(math.degrees(v[1]), 1)]
                                                       for k, v in GROUP.items()},
               "group_repeats_blender_m_and_turn_deg": {k: [src, [round(c, 3) for c in loc], round(math.degrees(rot), 1)]
                                                        for k, (src, loc, rot) in REPEAT.items()},
               "note": "pixels are x from the left, y from the top",
               "frames": layout}, fh, indent=1)
