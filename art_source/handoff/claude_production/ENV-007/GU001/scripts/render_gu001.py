"""Blender check renders of GU001. These are Blender images under stand-in lights, not Godot.

  blender -b --factory-startup --python-exit-code 1 -P render_gu001.py -- <packet_dir> <out_dir> [samples] [only]

Imports the three delivered GLBs (not the working scene) and renders with Cycles, Standard view, no denoiser.
"only" is a comma list of name prefixes.

Single tufts, one set per variant a, b, c (600 by 450, orthographic, 24 cm frame width = 2500 px per metre):
  tuft_<v>_clay_front / _clay_side / _clay_top   plain grey, neutral light, a 10 cm ruler with 1 cm bands
  tuft_<v>_ref35 / _low                          vertex colours on plain soil, E020 numbers, 35.7 and 10 degrees down

Patch, a density preview (NOT the camp's seeded transforms): 200 tufts on 2 m by 2 m, that is 50 per square metre,
placed by dart throwing with a fixed seed at least 8.5 cm apart, any yaw, uniform scale 0.75 to 1.25, variants
A : B : C = 3 : 4 : 3. A 1.35 m stand-in figure and a 2.0 m ruler with 10 cm bands lie beside it.
  patch_ref35_<light>   1100 by 700, 35.7 degrees down, 212 px per metre (the scale of PP001's reference-scale sheet)
  patch_low_<light>     1100 by 460, 10 degrees down, 138.5 px per metre (the low camera's 6.5 m frame at 900 px)
  patch_ref35_e020_x2   the same view at 424 px per metre
  patch_ref35_e020_shadows   as patch_ref35_e020 but the tufts cast shadows
  patch_<view>_e020_turf     as patch_<view>_e020 on a plain turf-green ground instead of plain soil
  patch_ref35_mask      tufts white on black, no light: the share of the patch's ground the tufts hide in this view
  light: e020, neutral or clay (clay = plain grey tufts and ground under the neutral light)
Every run also writes gu001_patch_layout.json: variant, place, yaw and scale of each of the 200 tufts.

The tufts cast no shadows in any frame except the one named "shadows": Codex keeps the grass shadows off natively.
They still receive light and are shaded by their own normals.

Lights. e020: the numbers Codex recorded on 8 December (sun ffe7bd, energy 1.45, rotation (-43, -40, 0), angular
size 5.5 degrees; ambient energy 0.75). ASSUMED: the ambient colour c7d6cf, a Godot sun of energy 1 equals a Blender
sun of strength pi, no tone curve. neutral: a white sun of strength pi from the same direction and a white ambient
of 0.5. Plain soil: one flat colour, CFB68C, the mean of GS001's base colour. Plain turf: one flat colour, 7A8440,
ASSUMED: Codex's turf colour is not in the dispatch; this one sits a little below the tufts' body colour.
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
PACKET, OUT = os.path.abspath(argv[0]), os.path.abspath(argv[1])
SAMPLES = int(argv[2]) if len(argv) > 2 else 128
ONLY = argv[3].split(",") if len(argv) > 3 else None
PPM = 212.0
PATCH_M, PATCH_N, MIN_DIST, SEED = 2.0, 200, 0.085, 7
SOIL = (0.6239, 0.4678, 0.2623)           # CFB68C in linear light
TURF = (0.1946, 0.2307, 0.0513)           # 7A8440 in linear light, ASSUMED

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def g2b(x, y, z):
    """Godot (x right, y up, z towards the viewer) to Blender (x right, y away, z up)."""
    return Vector((x, -z, y))


sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = False
sc.cycles.seed = 0
sc.cycles.pixel_filter_type = "BLACKMAN_HARRIS"
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"


def flat(name, colour, rough=0.8):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*colour, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = rough
    return m


# the three delivered files
tufts, grass_mats = {}, {}
for v in "abc":
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(PACKET, "grass_tuft_gu001_%s.glb" % v))
    new = [o for o in bpy.data.objects if o not in before]
    assert len(new) == 1 and new[0].type == "MESH", [o.name for o in new]
    tufts[v] = new[0]
    grass_mats[v] = new[0].data.materials[0]
    new[0].hide_render = True
clay_tuft, clay_ground = flat("clay_tuft", (0.55, 0.55, 0.55), 0.9), flat("clay_ground", (0.33, 0.33, 0.33), 0.9)
soil = flat("plain_soil", SOIL, 0.93)
turf = flat("plain_turf", TURF, 0.97)


def glow(name, value):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (value, value, value, 1)
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs[0])
    return m


mask_white, mask_black = glow("mask_white", 1.0), glow("mask_black", 0.0)

half = 40.0
gm = bpy.data.meshes.new("ground")
gm.from_pydata([(-half, -half, 0), (half, -half, 0), (half, half, 0), (-half, half, 0)], [], [(0, 1, 2, 3)])
gm.materials.append(soil)
ground = bpy.data.objects.new("ground", gm)
sc.collection.objects.link(ground)

# world: the ambient lights the scene, the camera sees a plain dark grey behind everything
world = bpy.data.worlds.new("ambient")
world.use_nodes = True
wn = world.node_tree
bg = wn.nodes["Background"]
back = wn.nodes.new("ShaderNodeBackground")
back.inputs[0].default_value = (0.03, 0.03, 0.03, 1)
mix, path = wn.nodes.new("ShaderNodeMixShader"), wn.nodes.new("ShaderNodeLightPath")
wn.links.new(path.outputs["Is Camera Ray"], mix.inputs[0])
wn.links.new(bg.outputs[0], mix.inputs[1])
wn.links.new(back.outputs[0], mix.inputs[2])
wn.links.new(mix.outputs[0], wn.nodes["World Output"].inputs[0])
sc.world = world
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

white, black = flat("ruler_white", (0.85, 0.85, 0.85)), flat("ruler_black", (0.03, 0.03, 0.03))


def make_ruler(name, bands, band_m, wide_m, thick_m):
    r = bpy.data.objects.new(name, None)
    sc.collection.objects.link(r)
    for i in range(bands):
        bpy.ops.mesh.primitive_cube_add(size=1, location=((i - bands / 2 + 0.5) * band_m, 0, thick_m / 2))
        b = bpy.context.active_object
        b.scale = (band_m, wide_m, thick_m)
        b.data.materials.append(white if i % 2 == 0 else black)
        b.parent = r
    return r


ruler = make_ruler("ruler_2m", 20, 0.10, 0.05, 0.01)          # 2.0 m, bands of 10 cm
ruler_s = make_ruler("ruler_10cm", 10, 0.01, 0.006, 0.003)    # 10 cm, bands of 1 cm

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.clip_end = 400
sc.collection.objects.link(cam)
sc.camera = cam

# the patch: linked copies of the three imported meshes
rng = random.Random(SEED)
pts = []
while len(pts) < PATCH_N:
    p = (rng.uniform(-PATCH_M / 2, PATCH_M / 2), rng.uniform(-PATCH_M / 2, PATCH_M / 2))
    if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 >= MIN_DIST ** 2 for q in pts):
        pts.append(p)
patch, layout = [], []
for x, y in pts:
    v = rng.choices("abc", weights=(3, 4, 3))[0]
    o = bpy.data.objects.new("patch_" + v, tufts[v].data)
    o.location = (x, y, 0)
    yaw = rng.uniform(0, 2 * math.pi)
    o.rotation_euler = (0, 0, yaw)
    s = rng.uniform(0.75, 1.25)
    o.scale = (s, s, s)
    sc.collection.objects.link(o)
    patch.append(o)
    layout.append({"variant": v, "x_m": round(x, 4), "y_m": round(y, 4), "yaw_deg": round(math.degrees(yaw), 2), "scale": round(s, 4)})
counts = {v: sum(t["variant"] == v for t in layout) for v in "abc"}
print("PATCH", len(patch), "tufts,", counts)
os.makedirs(OUT, exist_ok=True)
json.dump({"what": "density preview of render_gu001.py, Blender axes (x right, y away, z up); NOT the camp's transforms",
           "patch_m": PATCH_M, "tufts_per_m2": PATCH_N / PATCH_M ** 2, "least_distance_m": MIN_DIST, "seed": SEED,
           "scale_range": [0.75, 1.25], "counts": counts,
           "mean_scale": round(sum(t["scale"] for t in layout) / len(layout), 4), "tufts": layout},
          open(os.path.join(OUT, "gu001_patch_layout.json"), "w"), indent=0)


def sun_dir():
    gd = Matrix.Rotation(math.radians(-40), 3, "Y") @ Matrix.Rotation(math.radians(-43), 3, "X") @ Vector((0, 0, -1))
    sun.rotation_euler = g2b(*gd).to_track_quat("-Z", "Y").to_euler()
    sun.data.angle = math.radians(5.5)


def light(kind):
    sun_dir()
    if kind == "e020":
        sun.data.color = (1.0, 0.799, 0.509)          # ffe7bd in linear light
        sun.data.energy = 1.45 * math.pi
        bg.inputs[0].default_value = (0.571, 0.672, 0.624, 1)       # c7d6cf in linear light, ASSUMED
        bg.inputs[1].default_value = 0.75
    else:
        sun.data.color = (1, 1, 1)
        sun.data.energy = math.pi
        bg.inputs[0].default_value = (1, 1, 1, 1)
        bg.inputs[1].default_value = 0.5


def dress(kind, shadows=False, floor="soil"):
    """kind e020 or neutral: vertex colours on a plain ground; clay: grey tufts on grey ground; mask: white on black."""
    clay, mask = kind == "clay", kind == "mask"
    light("neutral" if clay or mask else kind)
    if mask:
        sun.data.energy = 0.0
        bg.inputs[1].default_value = 0.0
    ground.data.materials[0] = mask_black if mask else clay_ground if clay else turf if floor == "turf" else soil
    for v in "abc":
        tufts[v].data.materials[0] = mask_white if mask else clay_tuft if clay else grass_mats[v]
    for o in list(tufts.values()) + patch:
        o.visible_shadow = shadows


def aim(pos, target):
    cam.location = pos
    q = (target - pos).to_track_quat("-Z", "Y")
    cam.rotation_euler = q.to_euler()
    return q @ Vector((1, 0, 0))


def ground_axes(right):
    r = Vector((right.x, right.y, 0)).normalized()
    near = Vector((-r.y, r.x, 0))
    if near.dot(cam.location) < 0:
        near = -near
    return r, near


def show(objs):
    wanted = set(objs)
    for o in list(tufts.values()) + patch + [body, head] + list(ruler.children) + list(ruler_s.children):
        o.hide_render = o not in wanted


def render(name, w, h):
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.render.filepath = os.path.join(OUT, "gu001_%s.png" % name)
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, w, h, "ortho scale %.4f m" % cam.data.ortho_scale)


def want(name):
    return not ONLY or any(name.startswith(p) for p in ONLY)


os.makedirs(OUT, exist_ok=True)
CLOSE_DIR = (g2b(4, 11.5, 12) - g2b(0, 2.4, 0)).normalized()     # 35.7 degrees down
LOW_DIR = (g2b(4, 4, 8) - g2b(0, 2.4, 0)).normalized()           # 10 degrees down

# ---- single tufts
TW, TH, TFRAME = 600, 450, 0.24
for v in "abc":
    t = tufts[v]
    cam.data.ortho_scale = TFRAME
    views = (("clay_front", Vector((0, -5, 0.07)), Vector((0, 0, 0.07)), "clay"),
             ("clay_side", Vector((5, 0, 0.07)), Vector((0, 0, 0.07)), "clay"),
             ("clay_top", Vector((0, 0, 5)), Vector((0, 0, 0)), "clay"),
             ("ref35", CLOSE_DIR * 5 + Vector((0, 0, 0.03)), Vector((0, 0, 0.03)), "e020"),
             ("low", LOW_DIR * 5 + Vector((0, 0, 0.06)), Vector((0, 0, 0.06)), "e020"))
    for vn, pos, target, kind in views:
        name = "tuft_%s_%s" % (v, vn)
        if not want(name):
            continue
        dress(kind)
        if vn == "clay_top":
            cam.location = pos
            cam.rotation_euler = (0, 0, 0)
            r, near = Vector((1, 0, 0)), Vector((0, -1, 0))
        else:
            r, near = ground_axes(aim(pos, target))
        ruler_s.location = near * 0.085 + r * 0.0
        ruler_s.rotation_euler = (0, 0, math.atan2(r.y, r.x))
        show([t] + list(ruler_s.children))
        render(name, TW, TH)

# ---- patch
frames = (("patch_ref35", CLOSE_DIR, 1100, 700, PPM, 0.25, (-1.75, 0.3), (0.0, 1.55)),
          ("patch_low", LOW_DIR, 1100, 460, 900 / 6.5, 0.75, (-2.3, 0.0), (0.0, 1.6)))
for base, d, w, h, ppm, cz, fig_at, ruler_at in frames:
    for kind, scale, shadows in (("e020", 1, False), ("e020_turf", 1, False), ("neutral", 1, False),
                                 ("clay", 1, False), ("e020_x2", 2, False), ("e020_shadows", 1, True),
                                 ("mask", 1, False)):
        name = "%s_%s" % (base, kind)
        if not want(name) or (base == "patch_low" and kind in ("e020_x2", "e020_shadows", "mask")):
            continue
        dress(kind.split("_")[0], shadows, "turf" if kind.endswith("turf") else "soil")
        cam.data.ortho_scale = w / ppm
        r, near = ground_axes(aim(d * 60 + Vector((0, 0, cz)), Vector((0, 0, cz))))
        figure.location = r * fig_at[0] + near * fig_at[1]
        ruler.location = r * ruler_at[0] + near * ruler_at[1]
        ruler.rotation_euler = (0, 0, math.atan2(r.y, r.x))
        show(patch if kind == "mask" else patch + [body, head] + list(ruler.children))
        render(name, w * scale, h * scale)
