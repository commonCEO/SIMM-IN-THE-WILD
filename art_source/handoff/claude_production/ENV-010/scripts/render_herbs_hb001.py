"""ENV-010 HB001 frames (Fable). Blender Cycles renders of the exported GLB. Not Godot frames.

  blender -b --factory-startup --python-exit-code 1 -P render_herbs_hb001.py -- <herbs_hb001.glb> <wildflowers_wf001.glb> <out_dir> [samples] [only]

Light rig, view transform, native proxy, grounds and cameras as the ST001 and TW001 frames. The herbs share one origin
in the GLB; in the frames they are moved apart. WF001 (ENV-009, delivered 14 Dec) is imported for the legibility test
only; it is a frame proxy and is not in the HB001 GLB.

Grounds (frame proxies, not in the GLB, not the game's ground materials):
  clay   a neutral grey plane (0.4), herbs in grey clay
  dirt   a warm dirt plane, albedo bead7c (the ST001 and TW001 frames)
  grass  the dirt plane under a cover of proxy grass blades (thin tapered triangles, 4 to 9 cm, albedo 8e9a3c), with
         a few bare patches

Lights (W005 values). Neutral: a white sun of strength pi from the native sun's direction (Godot rotation
(-50, -109, 0), 4.8 degrees wide) and a uniform white ambient of 0.5. Warm (sun): that sun in ffe2b7 at 1.41 x pi, a
shadowless fill from (-19, 13, 0) in ffdfb8 at 0.24 x pi, world a gradient of the native sky colours at 0.64 x 0.75.
Shade: the warm rig with the sun off (as under a tree canopy that blocks the sun only); fill and sky stay.
ASSUMED: a Godot light of energy 1 equals a Blender sun of strength pi; tree shade blocks the sun and nothing else.
Standard view transform, no Filmic, no SSAO, no fog. Indirect samples clamped at 4 (against single-pixel fireflies
on the petals; the ST001 and TW001 frames did not clamp). The native_* frames add albedo x ambient as unoccluded emission
with no bounces (the T003 native proxy).

Cameras, all orthographic (Godot to Blender (x, y, z) -> (x, -z, y)):
  front    39.8 degrees down, looking along Godot -Z: the playable camera
  side     35 degrees down, the camera turned 31 degrees towards Godot +X
  low      8 degrees down from the front: the root check
  reverse  35 degrees down from straight behind (yaw 180 degrees)
  alt      25 degrees down from the back left (yaw 220 degrees)

Frames:
  {a,b,c}_{kind}_{front,side}                       one herb, 112.5 px/m, 96 x 72: warm_dirt, warm_grass, shade_dirt,
                                                     shade_grass, native_warm_grass, native_shade_grass, clay, mask
  legibility_{grass,dirt}_{warm,shade,native_warm,native_shade}_{front,side}
                                                     the three herbs among the four WF001 drifts, 112.5 px/m
  legibility_mask_{hb,wf}_{front,side}               the same layout, only the herbs (hb) or only WF001 (wf), as masks
  detail_{a,b,c}_{warm,shade,clay}_{front,reverse,low}  one herb, 600 px/m, on dirt (clay ground for clay)
  set_packet_{clay,color}_{front,alt}                the three in a row 0.6 m apart, 450 px/m, neutral light
Mask frames: the herbs in flat emission ffff00, no ground, no grass.
Writes hb001_frame_layout.json: per frame, the pixel of each piece's pivot.
"""
import bpy, sys, os, math, json, hashlib
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, WF, OUT = argv[0], argv[1], argv[2]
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
sc.cycles.sample_clamp_indirect = 4.0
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
assert len(roots) == 1 and roots[0].name == "HB001", [o.name for o in roots]
for o in new:
    assert max(abs(o.matrix_world[i][j] - (i == j)) for i in range(4) for j in range(4)) < 1e-6, o.name
PIECES = {o.name.split(".")[0].split("_", 1)[1].lower(): o for o in new if o.type == "MESH"}
assert sorted(PIECES) == ["a", "b", "c"], PIECES
for o in PIECES.values():
    o.parent = None
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=WF)
wnew = [o for o in bpy.data.objects if o not in before]
WFP = {o.name.split(".")[0].split("_", 1)[1].lower(): o for o in wnew if o.type == "MESH"}
assert sorted(WFP) == ["blue", "blush", "cream", "gold"], WFP
for o in WFP.values():
    o.parent = None
orig = {o: [s.material for s in o.material_slots] for o in list(PIECES.values()) + list(WFP.values())}
clay = flat("clay", (0.55, 0.55, 0.55))
clay.node_tree.nodes["Principled BSDF"].inputs["Specular"].default_value = 0.2
mask_mat = emit("mask", lin("ffff00"))

bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
ground = bpy.context.active_object
dirt = flat("ground_dirt", lin("bead7c"), 0.95)
grey = flat("ground_grey", (0.4, 0.4, 0.4), 0.9)
ground.data.materials.append(dirt)

# proxy grass: thin tapered blades over a 3.2 x 2.0 m area, with bare patches
grass_mat = flat("proxy_grass", lin("8e9a3c"), 0.9)
BARE = [((-0.95, 0.35), 0.22), ((0.35, -0.45), 0.18), ((1.05, -0.05), 0.20)]
rng = np.random.RandomState(7)
gv, gf = [], []
for _ in range(26000):
    x, y = rng.uniform(-1.6, 1.6), rng.uniform(-1.0, 1.0)
    if any((x - cx) ** 2 + (y - cy) ** 2 < r * r for (cx, cy), r in BARE):
        continue
    h = rng.uniform(0.04, 0.09)
    a = rng.uniform(0, 2 * math.pi)
    w = rng.uniform(0.004, 0.007)
    lean = rng.uniform(0.0, 0.5) * h
    la = rng.uniform(0, 2 * math.pi)
    dx, dy = math.cos(a) * w, math.sin(a) * w
    tx, ty = x + math.cos(la) * lean, y + math.sin(la) * lean
    i = len(gv)
    gv += [(x - dx, y - dy, 0.0), (x + dx, y + dy, 0.0), (tx, ty, h)]
    gf.append((i, i + 1, i + 2))
gme = bpy.data.meshes.new("proxy_grass")
gme.from_pydata(gv, [], gf)
gme.materials.append(grass_mat)
grass = bpy.data.objects.new("proxy_grass", gme)
sc.collection.objects.link(grass)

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
    if kind in ("warm", "shade"):
        sun.data.color = lin("ffe2b7")
        sun.data.energy = 1.41 * math.pi if kind == "warm" else 0.0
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


DIRS = {"front": view_dir(39.8, 0.0), "side": view_dir(35.0, 31.0), "low": view_dir(8.0, 0.0),
        "reverse": view_dir(35.0, 180.0), "alt": view_dir(25.0, 220.0)}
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
AMB["shade"] = AMB["warm"]
ALLM = {m for ms in orig.values() for m in ms}
NATIVE = {k: {m: native_copy(m, a) for m in ALLM} for k, a in AMB.items()}
DIRT_NATIVE = {k: native_copy(dirt, a) for k, a in AMB.items()}
GRASS_NATIVE = {k: native_copy(grass_mat, a) for k, a in AMB.items()}


def set_mode(kind, ground_kind):
    native = kind.startswith("native_")
    lk = kind[7:] if native else None
    if ground_kind == "clay":
        ground.data.materials[0] = grey
    else:
        ground.data.materials[0] = DIRT_NATIVE[lk] if native else dirt
    grass.data.materials[0] = GRASS_NATIVE[lk] if native else grass_mat
    for o in list(PIECES.values()) + list(WFP.values()):
        o.data.materials.clear()
        if kind == "mask":
            o.data.materials.append(mask_mat)
            continue
        for m in orig[o]:
            o.data.materials.append(clay if kind == "clay" else (NATIVE[lk][m] if native else m))


HOME = {k: (Vector((0, 0, 0)), 0.0) for k in PIECES}
SET = {"a": (Vector((-0.6, 0, 0)), 0.0), "b": (Vector((0.0, 0, 0)), 0.0), "c": (Vector((0.6, 0, 0)), 0.0)}
# legibility test: the three herbs among the four WF001 drifts, as Codex might scatter them in a meadow edge
LEG = {"cream": (Vector((-1.20, 0.10, 0)), math.radians(10)), "a": (Vector((-0.78, -0.06, 0)), 0.0),
       "blue": (Vector((-0.36, 0.14, 0)), math.radians(-20)), "b": (Vector((0.06, -0.04, 0)), math.radians(12)),
       "gold": (Vector((0.48, 0.16, 0)), math.radians(25)), "c": (Vector((0.88, -0.08, 0)), math.radians(-10)),
       "blush": (Vector((1.26, 0.12, 0)), math.radians(-30))}
OUTSIDE = Vector((40.0, 40.0, -5.0))


def arrange(where, show, grass_on=False):
    for k, o in list(PIECES.items()) + list(WFP.items()):
        loc, rot = where.get(k, (OUTSIDE, 0.0))
        o.location = loc
        o.rotation_euler = (0, 0, rot)
        o.hide_render = k not in show
    grass.hide_render = not grass_on
    bpy.context.view_layer.update()


def shot(name, kind, pieces, where, ground_kind="dirt"):
    layout[name] = {"px_per_m": state["ppm"], "size_px": [state["w"], state["h"]], "view": state["view"],
                    "light": kind, "ground": "none" if kind == "mask" else ground_kind,
                    "pieces": list(pieces), "pivot_px": {k: pixel(where[k][0]) for k in pieces}}
    if not want(name):
        return
    ground.hide_render = kind == "mask"
    grass_was = grass.hide_render
    if kind == "mask":
        grass.hide_render = True
    back.inputs[0].default_value = (0, 0, 0, 1) if kind == "mask" else (0.03, 0.03, 0.03, 1)
    sc.cycles.max_bounces = 0 if kind.startswith("native_") else 12
    if kind == "mask":
        sc.cycles.samples, sc.render.filter_size = 16, 0.01
        bg.inputs[1].default_value = 0.0
        sun.data.energy = fill.data.energy = 0.0
    else:
        sc.cycles.samples, sc.render.filter_size = SAMPLES, 1.5
        base = kind[7:] if kind.startswith("native_") else kind
        light(base if base in ("warm", "shade") else "neutral")
        if kind.startswith("native_"):
            bg.inputs[1].default_value = 0.0
    set_mode(kind if kind in ("clay", "mask") or kind.startswith("native_") else "color", ground_kind)
    sc.render.resolution_x, sc.render.resolution_y = state["w"], state["h"]
    sc.render.resolution_percentage = 100
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    grass.hide_render = grass_was
    print("RENDERED", name, state["w"], state["h"], "ortho scale %.4f m" % cam.data.ortho_scale)


TGT = (0.0, 0.0, 0.19)
for key in PIECES:
    for view in ("front", "side"):
        for kind, gk in (("warm", "dirt"), ("warm", "grass"), ("shade", "dirt"), ("shade", "grass"),
                         ("native_warm", "grass"), ("native_shade", "grass"), ("clay", "clay"), ("mask", "dirt")):
            arrange(HOME, (key,), grass_on=gk == "grass")
            aim(view, TGT, 96, 72, NAT)
            shot("%s_%s_%s" % (key, kind if kind in ("clay", "mask") else kind + "_" + gk, view), kind, (key,), HOME, gk)
    arrange(HOME, (key,))
    for view in ("front", "reverse", "low"):
        for kind in ("warm", "shade", "clay"):
            aim(view, (0.0, 0.0, 0.2), 360, 300, 600.0)
            shot("detail_%s_%s_%s" % (key, kind, view), kind, (key,), HOME, "clay" if kind == "clay" else "dirt")
ALL = tuple(PIECES) + tuple(WFP)
for gk in ("grass", "dirt"):
    arrange(LEG, ALL, grass_on=gk == "grass")
    for view in ("front", "side"):
        for kind in ("warm", "shade", "native_warm", "native_shade"):
            aim(view, (0.03, 0.03, 0.12), 340, 110, NAT)
            shot("legibility_%s_%s_%s" % (gk, kind, view), kind, ALL, LEG, gk)
for view in ("front", "side"):
    for grp, keys in (("hb", tuple(PIECES)), ("wf", tuple(WFP))):
        arrange(LEG, keys)
        aim(view, (0.03, 0.03, 0.12), 340, 110, NAT)
        shot("legibility_mask_%s_%s" % (grp, view), "mask", keys, LEG, "dirt")
arrange(SET, tuple(PIECES))
for kind in ("clay", "color"):
    for view in ("front", "alt"):
        aim(view, (0.0, 0.0, 0.2), 840, 300 if view == "front" else 440, 450.0)
        shot("set_packet_%s_%s" % (kind, view), kind, tuple(PIECES), SET, "clay")
with open(os.path.join(OUT, "hb001_frame_layout.json"), "w") as fh:
    json.dump({"samples": SAMPLES, "glb_sha256": hashlib.sha256(open(GLB, "rb").read()).hexdigest(),
               "wf001_glb_sha256": hashlib.sha256(open(WF, "rb").read()).hexdigest(),
               "px_per_m_play": NAT, "ground_albedo_srgb": {"dirt": "bead7c", "clay": "666666 (0.4 linear)",
                                                             "grass": "8e9a3c"},
               "legibility_layout_blender_m_and_turn_deg": {k: [[round(c, 3) for c in v[0]], round(math.degrees(v[1]), 1)]
                                                            for k, v in LEG.items()},
               "set_layout_blender_m": {k: [round(c, 3) for c in v[0]] for k, v in SET.items()},
               "grass_bare_patches_blender_m": BARE,
               "note": "pixels are x from the left, y from the top",
               "frames": layout}, fh, indent=1)
print("LAYOUT_WRITTEN")
