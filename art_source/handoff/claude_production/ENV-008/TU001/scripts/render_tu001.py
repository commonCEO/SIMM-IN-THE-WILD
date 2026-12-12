"""Blender check renders of TU001. These are Blender images under stand-in lights, not Godot.

  blender -b --python-exit-code 1 -P render_tu001.py -- <TU001 dir> <GU002 dir> <out_dir> [samples] [only]

Opens <TU001 dir>/tu001_turf.blend and lays its material TU001_Turf on an 80 m ground plane with UV = world XY / 2.0 m,
so the tile repeats every 2.0 m. Imports the three delivered GU002 GLBs unchanged. Cycles, Standard view, no
denoiser. Files are named <ground>_<frame>.png; "only" is a comma list of file-name prefixes.

Grounds
  tu001   the TU001 material
  plain   one flat colour and one roughness: the means of TU001's own base colour and roughness maps, read from
          check_tu001.json. It stands for a floor without texture, so that a pair differs in the texture only.

Frames
  flat_ref35_<light>   2048 by 1270, 35.7 degrees down, 212 px per metre (the approved reference's scale: the 1.35 m
                       stand-in is 261 px tall, the reference's player 269 px). No grass geometry.
  flat_low_neutral     1600 by 900, 10 degrees down, 6.5 m frame height. No grass geometry.
  flat_grazing         1024 by 1024, straight down on 4 m by 4 m (2 by 2 tiles), one sun 12 degrees above the ground.
  patch_ref35_<light>  1100 by 700, 35.7 degrees down, 212 px per metre: 200 GU002 tufts on 2 m by 2 m (50 per
                       square metre). _x2: the same frame at 424 px per metre.
  patch_low_neutral    1100 by 460, 10 degrees down, 138.5 px per metre.
  native_<light>       1440 by 900, 35.7 degrees down, 112.5 px per metre: the scale of Codex's native camera (size 8
                       on 900 px). The patch sits in the middle, flat ground around it.
The patch is GU002's height-only layout: places, variants and yaws of GU001's density preview, height scale 0.45, 0.8
or 1.2, horizontal scale 0.7 to 1.2. It is made here by the same seeded procedure as in GU002/scripts/render_gu002.py
and compared with GU002/renders/gu002_patch_layouts.json; the run stops if one number differs. No tuft moves between
grounds or lights. It is a plausible test and NOT the camp's native layout.
A 1.35 m stand-in figure and a 2.0 m ruler with 10 cm bands (one tile span) lie in every angled frame.
The tufts cast no shadows in any frame: Codex keeps the grass shadows off natively. The stand-in casts its shadow.

Lights
  neutral  a white sun of strength pi from the native sun's direction and a uniform white ambient of 0.5.
  warm     APPROXIMATE, not an engine match. Built from the numbers Codex read from the native Camp on 11 December:
           sun ffe7bd, energy 1.45, rotation (-43, -40, 0), angular size 5.5 degrees; procedural sky top 7b9eae,
           horizon d2dbca, ground bottom 675c3c, ground horizon adb49b, sky energy 0.35, ambient energy 0.75.
           ASSUMED here: a Godot sun of energy 1 equals a Blender sun of strength pi; the sky's shape (the gradient
           below with curves 0.15 and 0.02, Godot's defaults as far as I know them); that the ambient is the sky
           times 0.35 times 0.75. NOT reproduced: the native Filmic tone map (these frames use Blender's Standard
           view, which has no tone curve), the adjustments (contrast and saturation 1.02), SSAO and SSIL.
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
PACKET, GU002, OUT = (os.path.abspath(a) for a in argv[:3])
SAMPLES = int(argv[3]) if len(argv) > 3 else 128
ONLY = argv[4].split(",") if len(argv) > 4 else None
TILE_M = 2.0
PPM = 212.0
PATCH_M, PATCH_N, MIN_DIST, SEED = 2.0, 200, 0.085, 7
HEIGHT_FACTORS, XZ_RANGE, SEED_H = (0.45, 0.8, 1.2), (0.7, 1.2), 11

check = json.load(open(os.path.join(PACKET, "check_tu001.json")))
PLAIN = tuple(check["rules"]["base"]["detail"]["mean_linear"])
PLAIN_ROUGH = check["rules"]["roughness"]["detail"]["mean"]

bpy.ops.wm.open_mainfile(filepath=os.path.join(PACKET, "tu001_turf.blend"))
sc = bpy.context.scene
turf = bpy.data.materials["TU001_Turf"]
bpy.data.objects.remove(bpy.data.objects["TU001_Tile_2m"])


def g2b(x, y, z):
    """Godot (x right, y up, z towards the viewer) to Blender (x right, y away, z up)."""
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


plain = flat("plain_turf", PLAIN, PLAIN_ROUGH)

# the three delivered GU002 files
tufts = {}
for v in "abc":
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(GU002, "grass_tuft_gu002_%s.glb" % v))
    new = [o for o in bpy.data.objects if o not in before]
    assert len(new) == 1 and new[0].type == "MESH", [o.name for o in new]
    tufts[v] = new[0]
    new[0].hide_render = True

# ground: 80 m, UV = world XY / TILE_M
half = 40.0
gm = bpy.data.meshes.new("ground")
gm.from_pydata([(-half, -half, 0), (half, -half, 0), (half, half, 0), (-half, half, 0)], [], [(0, 1, 2, 3)])
uv = gm.uv_layers.new(name="UVMap")
for loop, co in zip(gm.loops, ((-half, -half), (half, -half), (half, half), (-half, half))):
    uv.data[loop.index].uv = (co[0] / TILE_M, co[1] / TILE_M)
gm.materials.append(turf)
ground = bpy.data.objects.new("ground", gm)
sc.collection.objects.link(ground)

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
    wn.links.new(fac, n.inputs["Fac"]) if not isinstance(fac, (int, float)) else setattr(n.inputs["Fac"], "default_value", fac)
    for key, v in (("Color1", a), ("Color2", b)):
        if isinstance(v, tuple):
            n.inputs[key].default_value = (*v, 1)
        else:
            wn.links.new(v, n.inputs[key])
    return n


# the sky as a gradient of the four native colours. c is the direction's height angle as a share of a right angle.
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

# stand-in figure, 1.35 m, the same build as in ENV-005/scripts/render_pitch_sweep.py
PH = 1.35
HR = 0.21 * PH
pm = flat("standin", (0.22, 0.27, 0.36))
figure = bpy.data.objects.new("figure", None)
sc.collection.objects.link(figure)
bpy.ops.mesh.primitive_cylinder_add(radius=0.15 * PH, depth=PH - 2 * HR, location=(0, 0, (PH - 2 * HR) / 2))
body = bpy.context.active_object
bpy.ops.mesh.primitive_uv_sphere_add(radius=HR, location=(0, 0, PH - HR))
head = bpy.context.active_object
for o in (body, head):
    o.data.materials.append(pm)
    for p in o.data.polygons:
        p.use_smooth = True
    o.parent = figure

# ruler: 2.0 m long, 5 cm wide, 1 cm thick, bands of 10 cm
white, black = flat("ruler_white", (0.85, 0.85, 0.85)), flat("ruler_black", (0.03, 0.03, 0.03))
ruler = bpy.data.objects.new("ruler_2m", None)
sc.collection.objects.link(ruler)
for i in range(20):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.95 + 0.1 * i, 0, 0.005))
    b = bpy.context.active_object
    b.scale = (0.1, 0.05, 0.01)
    b.data.materials.append(white if i % 2 == 0 else black)
    b.parent = ruler

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.clip_end = 400
sc.collection.objects.link(cam)
sc.camera = cam

# ---- the patch: GU002's height-only layout, made by the same seeded procedure and compared with GU002's record
rng = random.Random(SEED)
pts = []
while len(pts) < PATCH_N:
    p = (rng.uniform(-PATCH_M / 2, PATCH_M / 2), rng.uniform(-PATCH_M / 2, PATCH_M / 2))
    if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 >= MIN_DIST ** 2 for q in pts):
        pts.append(p)
places = []
for x, y in pts:
    v = rng.choices("abc", weights=(3, 4, 3))[0]
    yaw = rng.uniform(0, 2 * math.pi)
    rng.uniform(0.75, 1.25)                       # the uniform layout's scale: drawn to keep the sequence, not used
    places.append({"variant": v, "x": x, "y": y, "yaw": yaw})
rng_h = random.Random(SEED_H)
order = list(range(PATCH_N))
rng_h.shuffle(order)
for rank, i in enumerate(order):
    places[i]["height"] = HEIGHT_FACTORS[rank % 3]
for t in places:
    t["xz"] = rng_h.uniform(*XZ_RANGE)
rows = [{"variant": t["variant"], "x_m": round(t["x"], 4), "y_m": round(t["y"], 4),
         "yaw_deg": round(math.degrees(t["yaw"]), 2), "height_scale": t["height"],
         "horizontal_scale": round(t["xz"], 4)} for t in places]
record = json.load(open(os.path.join(GU002, "renders", "gu002_patch_layouts.json")))
assert record["height_only"]["tufts"] == rows, "the layout made here is not GU002's height-only layout"
patch = []
for t in places:
    o = bpy.data.objects.new("patch_" + t["variant"], tufts[t["variant"]].data)
    o.location = (t["x"], t["y"], 0)
    o.rotation_euler = (0, 0, t["yaw"])
    o.scale = (t["xz"], t["xz"], t["height"])
    o.visible_shadow = False
    sc.collection.objects.link(o)
    o.hide_render = True
    patch.append(o)
os.makedirs(OUT, exist_ok=True)
json.dump({"what": "the patch of render_tu001.py: GU002's height-only layout, equal to GU002/renders/gu002_patch_layouts.json "
                   "(height_only). Blender axes (x right, y away, z up). A plausible test, NOT the camp's native layout.",
           "patch_m": PATCH_M, "tufts": PATCH_N, "tufts_per_m2": PATCH_N / PATCH_M ** 2,
           "counts": {v: sum(t["variant"] == v for t in places) for v in "abc"},
           "plain_ground": {"linear_rgb": list(PLAIN), "roughness": PLAIN_ROUGH,
                            "what": "the means of TU001's base colour and roughness maps"},
           "tufts_rows": rows},
          open(os.path.join(OUT, "tu001_patch_layout.json"), "w"), indent=0)
print("PATCH", PATCH_N, "places, equal to GU002's height-only layout")
props = [body, head] + list(ruler.children)


def sun_at(elev_deg):
    gd = Matrix.Rotation(math.radians(-40), 3, "Y") @ Matrix.Rotation(math.radians(-elev_deg), 3, "X") @ Vector((0, 0, -1))
    sun.rotation_euler = g2b(*gd).to_track_quat("-Z", "Y").to_euler()
    sun.data.angle = math.radians(5.5)


def light(kind):
    sun_at(43)
    if kind == "warm":
        sun.data.color = lin("ffe7bd")
        sun.data.energy = 1.45 * math.pi
        ambient.inputs["Fac"].default_value = 1.0
        bg.inputs[1].default_value = 0.35 * 0.75
    elif kind == "neutral":
        sun.data.color = (1, 1, 1)
        sun.data.energy = math.pi
        ambient.inputs["Fac"].default_value = 0.0
        bg.inputs[1].default_value = 0.5
    else:                                          # grazing: the native sun's compass direction, 12 degrees up
        sun_at(12)
        sun.data.color = (1, 1, 1)
        sun.data.energy = math.pi * 2.6
        ambient.inputs["Fac"].default_value = 0.0
        bg.inputs[1].default_value = 0.25


def aim(pos, target):
    cam.location = pos
    q = (target - pos).to_track_quat("-Z", "Y")
    cam.rotation_euler = q.to_euler()
    right = q @ Vector((1, 0, 0))
    r = Vector((right.x, right.y, 0)).normalized()
    near = Vector((-r.y, r.x, 0))
    if near.dot(cam.location) < 0:
        near = -near
    return r, near


def show(objs):
    wanted = set(objs)
    for o in props + patch:
        o.hide_render = o not in wanted


def render(name, w, h):
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, w, h, "ortho scale %.4f m" % cam.data.ortho_scale)


def want(name):
    return any(name.startswith(p) for p in ONLY) if ONLY else True


CLOSE_DIR = (g2b(4, 11.5, 12) - g2b(0, 2.4, 0)).normalized()     # 35.7 degrees down
LOW_DIR = (g2b(4, 4, 8) - g2b(0, 2.4, 0)).normalized()           # 10 degrees down
GROUNDS = {"tu001": turf, "plain": plain}

# (frame, grounds, light, direction, width, height, px per metre, camera target height, figure at, ruler at, patch?, scale)
FRAMES = (
    ("flat_ref35_neutral", ("tu001",), "neutral", CLOSE_DIR, 2048, 1270, PPM, 0.0, (-2.6, 0.4), (1.6, 1.9), False, 1),
    ("flat_ref35_warm", ("tu001",), "warm", CLOSE_DIR, 2048, 1270, PPM, 0.0, (-2.6, 0.4), (1.6, 1.9), False, 1),
    ("flat_low_neutral", ("tu001",), "neutral", LOW_DIR, 1600, 900, 900 / 6.5, 1.2, (-2.6, 0.0), (1.8, 2.5), False, 1),
    ("patch_ref35_neutral", ("tu001", "plain"), "neutral", CLOSE_DIR, 1100, 700, PPM, 0.25, (-1.75, 0.3), (0.0, 1.55), True, 1),
    ("patch_ref35_warm", ("tu001", "plain"), "warm", CLOSE_DIR, 1100, 700, PPM, 0.25, (-1.75, 0.3), (0.0, 1.55), True, 1),
    ("patch_ref35_neutral_x2", ("tu001",), "neutral", CLOSE_DIR, 1100, 700, PPM, 0.25, (-1.75, 0.3), (0.0, 1.55), True, 2),
    ("patch_low_neutral", ("tu001", "plain"), "neutral", LOW_DIR, 1100, 460, 900 / 6.5, 0.75, (-2.3, 0.0), (0.0, 1.6), True, 1),
    ("native_neutral", ("tu001", "plain"), "neutral", CLOSE_DIR, 1440, 900, 112.5, 0.0, (-1.75, 0.3), (0.0, 1.55), True, 1),
    ("native_warm", ("tu001",), "warm", CLOSE_DIR, 1440, 900, 112.5, 0.0, (-1.75, 0.3), (0.0, 1.55), True, 1),
)
for frame, grounds, kind, d, w, h, ppm, cz, fig_at, ruler_at, with_patch, scale in FRAMES:
    for gname in grounds:
        name = "%s_%s" % (gname, frame)
        if not want(name):
            continue
        ground.data.materials[0] = GROUNDS[gname]
        light(kind)
        cam.data.ortho_scale = w / ppm
        r, near = aim(d * 120 + Vector((0, 0, cz)), Vector((0, 0, cz)))
        figure.location = r * fig_at[0] + near * fig_at[1]
        ruler.location = r * ruler_at[0] + near * ruler_at[1]
        ruler.rotation_euler = (0, 0, math.atan2(r.y, r.x))
        show(props + (patch if with_patch else []))
        render(name, w * scale, h * scale)

# straight down on 2 by 2 tiles, sun 12 degrees above the ground, no props
if want("tu001_flat_grazing"):
    ground.data.materials[0] = turf
    light("grazing")
    show([])
    cam.data.ortho_scale = 4.0
    cam.location = (0, 0, 50)
    cam.rotation_euler = (0, 0, 0)
    render("tu001_flat_grazing", 1024, 1024)
