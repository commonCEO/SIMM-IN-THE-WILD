"""Blender check renders of GU002 beside GU001. These are Blender images under stand-in lights, not Godot.

  blender -b --factory-startup --python-exit-code 1 -P render_gu002.py -- <GU002 dir> <GU001 dir> <out_dir> [samples] [only]

Imports the six delivered GLBs (three of each packet, not the working scenes) and renders with Cycles, Standard view,
no denoiser. The scene, cameras, lights, grounds, stand-in and rulers are those of GU001's render script, so a GU001
frame rendered here is the frame in GU001's own renders folder. Files are named <family>_<frame>.png.
"only" is a comma list of file-name prefixes. Without it the script renders every GU002 frame and, of GU001, the
frames that GU001's packet does not already hold: the height-only patch and the single blade.

Single tufts, one set per variant a, b, c (600 by 450, orthographic, 24 cm frame width = 2500 px per metre):
  tuft_<v>_clay_front / _clay_side / _clay_top   plain grey, neutral light, a 10 cm ruler with 1 cm bands
  tuft_<v>_ref35 / _low                          vertex colours on plain soil, E020 numbers, 35.7 and 10 degrees down
Single blade, the first blade of variant A (600 by 450, 16 cm frame width = 3750 px per metre), plain grey:
  blade_a0_front    seen along the way the blade leans, so its full width faces the camera
  blade_a0_side     seen from the side, so its bend shows
  a 10 cm ruler lies at the root and a second one stands beside the blade

Patch, two layouts of the same 200 places on 2 m by 2 m (50 per square metre), the same variant and yaw at each place:
  patch_...    GU001's density preview: uniform scale 0.75 to 1.25. Places, variants, yaws and scales are GU001's
               gu001_patch_layout.json, made again here by the same seeded procedure and compared with that file.
  patchh_...   the HEIGHT-ONLY test Codex asked for: height scale 0.45, 0.8 or 1.2 (a third of the places each,
               dealt by a fixed seed), horizontal scale 0.7 to 1.2. A plausible test, NOT the camp's native layout.
  ..._ref35_<kind>   1100 by 700, 35.7 degrees down, 212 px per metre
  ..._low_<kind>     1100 by 460, 10 degrees down, 138.5 px per metre (the low camera's 6.5 m frame at 900 px)
  kind: e020 (vertex colours on plain soil), e020_turf (on plain turf green), clay (plain grey tufts and ground,
  neutral light), e020_x2 (35.7 degrees only, 424 px per metre; by default only of the height-only patch),
  mask (35.7 degrees only, tufts white on black)
A 1.35 m stand-in figure and a 2.0 m ruler with 10 cm bands lie beside the patch.
Every run also writes gu002_patch_layouts.json: both layouts.

The tufts cast no shadows in any frame: Codex keeps the grass shadows off natively. They still receive light and are
shaded by their own normals. The stand-in does cast its shadow.

Lights. e020: the numbers Codex recorded on 8 December (sun ffe7bd, energy 1.45, rotation (-43, -40, 0), angular
size 5.5 degrees; ambient energy 0.75). ASSUMED: the ambient colour c7d6cf, a Godot sun of energy 1 equals a Blender
sun of strength pi, no tone curve. neutral: a white sun of strength pi from the same direction and a white ambient
of 0.5. Plain soil: one flat colour, CFB68C, the mean of GS001's base colour. Plain turf: one flat colour, 7A8440,
ASSUMED: Codex's turf colour is not in the dispatch.
"""
import json
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
P2, P1, OUT = (os.path.abspath(a) for a in argv[:3])
SAMPLES = int(argv[3]) if len(argv) > 3 else 128
ONLY = argv[4].split(",") if len(argv) > 4 else None
PACKETS = {"gu001": P1, "gu002": P2}
PPM = 212.0
PATCH_M, PATCH_N, MIN_DIST, SEED = 2.0, 200, 0.085, 7
HEIGHT_FACTORS, XZ_RANGE, SEED_H = (0.45, 0.8, 1.2), (0.7, 1.2), 11
SOIL = (0.6239, 0.4678, 0.2623)           # CFB68C in linear light
TURF = (0.1946, 0.2307, 0.0513)           # 7A8440 in linear light, ASSUMED
BLADE_ROOT, BLADE_AZ = Vector((-0.011, 0.004, 0.0)), math.radians(100)   # first blade of variant A, both packets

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


# the six delivered files
tufts, grass_mats = {}, {}
for fam, packet in PACKETS.items():
    for v in "abc":
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(packet, "grass_tuft_%s_%s.glb" % (fam, v)))
        new = [o for o in bpy.data.objects if o not in before]
        assert len(new) == 1 and new[0].type == "MESH", [o.name for o in new]
        tufts[fam, v] = new[0]
        grass_mats[fam, v] = new[0].data.materials[0]
        new[0].hide_render = True
clay_tuft, clay_ground = flat("clay_tuft", (0.55, 0.55, 0.55), 0.9), flat("clay_ground", (0.33, 0.33, 0.33), 0.9)
soil = flat("plain_soil", SOIL, 0.93)
turf = flat("plain_turf", TURF, 0.97)


def one_blade(obj, column, columns):
    """A copy of obj that keeps only the blade in one UV column."""
    me = obj.data.copy()
    bm = bmesh.new()
    bm.from_mesh(me)
    uvl = bm.loops.layers.uv.active
    dead = [f for f in bm.faces
            if not column / columns <= sum(l[uvl].uv.x for l in f.loops) / len(f.loops) < (column + 1) / columns]
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(obj.name + "_blade", me)
    sc.collection.objects.link(o)
    o.hide_render = True
    return o


blades = {fam: one_blade(tufts[fam, "a"], 0, 8) for fam in PACKETS}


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
ruler_s = make_ruler("ruler_10cm", 10, 0.01, 0.006, 0.003)    # 10 cm, bands of 1 cm, lying
ruler_v = make_ruler("ruler_10cm_up", 10, 0.01, 0.006, 0.006)  # 10 cm, bands of 1 cm, standing

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.clip_end = 400
sc.collection.objects.link(cam)
sc.camera = cam

# ---- the two layouts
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
    s = rng.uniform(0.75, 1.25)
    places.append({"variant": v, "x": x, "y": y, "yaw": yaw, "s": s})
uniform_rows = [{"variant": t["variant"], "x_m": round(t["x"], 4), "y_m": round(t["y"], 4),
                 "yaw_deg": round(math.degrees(t["yaw"]), 2), "scale": round(t["s"], 4)} for t in places]
old = json.load(open(os.path.join(P1, "renders", "gu001_patch_layout.json")))
assert old["tufts"] == uniform_rows, "the uniform layout made here is not GU001's gu001_patch_layout.json"
rng_h = random.Random(SEED_H)
order = list(range(PATCH_N))
rng_h.shuffle(order)
for rank, i in enumerate(order):
    places[i]["height"] = HEIGHT_FACTORS[rank % 3]
for t in places:
    t["xz"] = rng_h.uniform(*XZ_RANGE)
height_rows = [{"variant": t["variant"], "x_m": round(t["x"], 4), "y_m": round(t["y"], 4),
                "yaw_deg": round(math.degrees(t["yaw"]), 2), "height_scale": t["height"],
                "horizontal_scale": round(t["xz"], 4)} for t in places]
counts = {v: sum(t["variant"] == v for t in places) for v in "abc"}
os.makedirs(OUT, exist_ok=True)
json.dump({"what": "the two patch layouts of render_gu002.py, Blender axes (x right, y away, z up); NOT the camp's transforms",
           "patch_m": PATCH_M, "tufts_per_m2": PATCH_N / PATCH_M ** 2, "least_distance_m": MIN_DIST, "seed": SEED,
           "counts": counts,
           "uniform": {"what": "GU001's density preview, equal to GU001/renders/gu001_patch_layout.json",
                       "scale_range": [0.75, 1.25], "mean_scale": round(sum(t["s"] for t in places) / PATCH_N, 4),
                       "tufts": uniform_rows},
           "height_only": {"what": "a plausible test of height-only factors, NOT the native layout",
                           "height_factors": list(HEIGHT_FACTORS), "horizontal_range": list(XZ_RANGE), "seed": SEED_H,
                           "places_per_height_factor": {str(h): sum(t["height"] == h for t in places) for h in HEIGHT_FACTORS},
                           "height_factor_by_variant": {v: {str(h): sum(t["height"] == h and t["variant"] == v for t in places)
                                                            for h in HEIGHT_FACTORS} for v in "abc"},
                           "mean_height_scale": round(sum(t["height"] for t in places) / PATCH_N, 4),
                           "mean_horizontal_scale": round(sum(t["xz"] for t in places) / PATCH_N, 4),
                           "tufts": height_rows}},
          open(os.path.join(OUT, "gu002_patch_layouts.json"), "w"), indent=0)

patches = {}
for fam in PACKETS:
    for lay in ("uni", "hgt"):
        objs = []
        for t in places:
            o = bpy.data.objects.new("patch_%s_%s_%s" % (fam, lay, t["variant"]), tufts[fam, t["variant"]].data)
            o.location = (t["x"], t["y"], 0)
            o.rotation_euler = (0, 0, t["yaw"])
            o.scale = (t["s"], t["s"], t["s"]) if lay == "uni" else (t["xz"], t["xz"], t["height"])
            sc.collection.objects.link(o)
            o.hide_render = True
            objs.append(o)
        patches[fam, lay] = objs
print("PATCH", PATCH_N, "places,", counts)
grass_objects = list(tufts.values()) + list(blades.values()) + [o for objs in patches.values() for o in objs]
for o in grass_objects:
    o.visible_shadow = False
hideable = grass_objects + [body, head] + list(ruler.children) + list(ruler_s.children) + list(ruler_v.children)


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


def dress(kind, floor="soil"):
    """kind e020: vertex colours on a plain ground; clay: grey tufts on grey ground; mask: white on black."""
    clay, mask = kind == "clay", kind == "mask"
    light("neutral" if clay or mask else kind)
    if mask:
        sun.data.energy = 0.0
        bg.inputs[1].default_value = 0.0
    ground.data.materials[0] = mask_black if mask else clay_ground if clay else turf if floor == "turf" else soil
    for (fam, v), t in tufts.items():
        t.data.materials[0] = mask_white if mask else clay_tuft if clay else grass_mats[fam, v]
    for fam, b in blades.items():
        b.data.materials[0] = mask_white if mask else clay_tuft if clay else grass_mats[fam, "a"]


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
    for o in hideable:
        o.hide_render = o not in wanted


def render(name, w, h):
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, w, h, "ortho scale %.4f m" % cam.data.ortho_scale)


def want(name, default):
    return any(name.startswith(p) for p in ONLY) if ONLY else default


CLOSE_DIR = (g2b(4, 11.5, 12) - g2b(0, 2.4, 0)).normalized()     # 35.7 degrees down
LOW_DIR = (g2b(4, 4, 8) - g2b(0, 2.4, 0)).normalized()           # 10 degrees down

# ---- single tufts
TW, TH, TFRAME = 600, 450, 0.24
for fam in PACKETS:
    for v in "abc":
        t = tufts[fam, v]
        views = (("clay_front", Vector((0, -5, 0.07)), Vector((0, 0, 0.07)), "clay"),
                 ("clay_side", Vector((5, 0, 0.07)), Vector((0, 0, 0.07)), "clay"),
                 ("clay_top", Vector((0, 0, 5)), Vector((0, 0, 0)), "clay"),
                 ("ref35", CLOSE_DIR * 5 + Vector((0, 0, 0.03)), Vector((0, 0, 0.03)), "e020"),
                 ("low", LOW_DIR * 5 + Vector((0, 0, 0.06)), Vector((0, 0, 0.06)), "e020"))
        for vn, pos, target, kind in views:
            name = "%s_tuft_%s_%s" % (fam, v, vn)
            if not want(name, fam == "gu002"):
                continue
            cam.data.ortho_scale = TFRAME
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

# ---- single blade: the first blade of variant A
heading = Vector((math.cos(BLADE_AZ), math.sin(BLADE_AZ), 0.0))
across = Vector((-heading.y, heading.x, 0.0))
for fam in PACKETS:
    for vn, back_dir, shift in (("front", -heading, Vector((0, 0, 0))), ("side", across, heading * 0.03)):
        name = "%s_blade_a0_%s" % (fam, vn)
        if not want(name, True):
            continue
        cam.data.ortho_scale = 0.16
        dress("clay")
        target = BLADE_ROOT + shift + Vector((0, 0, 0.052))
        r, near = ground_axes(aim(target + back_dir * 5, target))
        ruler_s.location = BLADE_ROOT + shift + near * 0.03
        ruler_s.rotation_euler = (0, 0, math.atan2(r.y, r.x))
        ruler_v.location = BLADE_ROOT + shift - r * 0.06 + Vector((0, 0, 0.05))
        ruler_v.rotation_euler = (0, -math.pi / 2, math.atan2(r.y, r.x))
        show([blades[fam]] + list(ruler_s.children) + list(ruler_v.children))
        render(name, TW, TH)

# ---- patch
frames = (("ref35", CLOSE_DIR, 1100, 700, PPM, 0.25, (-1.75, 0.3), (0.0, 1.55)),
          ("low", LOW_DIR, 1100, 460, 900 / 6.5, 0.75, (-2.3, 0.0), (0.0, 1.6)))
for fam in PACKETS:
    for lay, tag in (("uni", "patch"), ("hgt", "patchh")):
        patch = patches[fam, lay]
        for view, d, w, h, ppm, cz, fig_at, ruler_at in frames:
            for kind, scale in (("e020", 1), ("e020_turf", 1), ("clay", 1), ("e020_x2", 2), ("mask", 1)):
                name = "%s_%s_%s_%s" % (fam, tag, view, kind)
                if view == "low" and kind in ("e020_x2", "mask"):
                    continue
                if not want(name, (fam == "gu002" or lay == "hgt") and not (lay == "uni" and kind == "e020_x2")):
                    continue
                dress(kind.split("_")[0], "turf" if kind.endswith("turf") else "soil")
                cam.data.ortho_scale = w / ppm
                r, near = ground_axes(aim(d * 60 + Vector((0, 0, cz)), Vector((0, 0, cz))))
                figure.location = r * fig_at[0] + near * fig_at[1]
                ruler.location = r * ruler_at[0] + near * ruler_at[1]
                ruler.rotation_euler = (0, 0, math.atan2(r.y, r.x))
                show(patch if kind == "mask" else patch + [body, head] + list(ruler.children))
                render(name, w * scale, h * scale)
