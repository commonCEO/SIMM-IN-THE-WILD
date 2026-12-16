"""ENV-006 R006 projected coverage by part (Fable). Flat ID renders of exported GLBs in Cycles: one sample per pixel
with a box filter, no bounces, emission only: stone red, moss green, background black. Not Godot frames.

  blender -b --factory-startup --python-exit-code 1 -P r006_coverage.py -- <report.json> <maps_dir> <name>=<glb> ...

Views, orthographic, as render_rock_r005.py names them (Godot to Blender (x, y, z) -> (x, -z, y)), each at two
scales: 112.5 px per metre in 375 by 225 px (the native play scale, "views_112_5") and 300 px per metre in 1000 by
600 px ("views"):
  native   39.8 degrees down, looking along Godot -Z (the playable camera's projection)
  comp     35.7 degrees down with 12 degrees of yaw towards +X (the composition view)
  reverse  39.8 degrees down from behind (yaw 180)
For each GLB and view the report gives the rock's pixels by part, the moss share of all rock pixels, and the moss share
in the top 40 % of the rock's projected height (rows from its highest pixel down), as Codex measured R005 at 0ca6819.
Writes one ID map per GLB, view and scale into <maps_dir> (<name>_<view>.png at 300 px/m, <name>_<view>_112.png at
112.5 px/m).
"""
import bpy, sys, os, math, json, hashlib
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
REP, MAPS = argv[0], argv[1]
ITEMS = [a.split("=", 1) for a in argv[2:]]
os.makedirs(MAPS, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 1
sc.cycles.use_denoising = False
sc.cycles.seed = 0
sc.cycles.max_bounces = 0
sc.cycles.pixel_filter_type = "BOX"
sc.cycles.filter_width = 0.01
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
world = bpy.data.worlds.new("black")
world.color = (0, 0, 0)
sc.world = world
SCALES = [("views", 300.0, 1000, 600, ""), ("views_112_5", 112.5, 375, 225, "_112")]
sc.render.resolution_percentage = 100


def idmat(name, c):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*c, 1)
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


ID = {"Stone": idmat("id_stone", (1, 0, 0)), "Moss": idmat("id_moss", (0, 1, 0))}


def g2b(x, y, z):
    return Vector((x, -z, y))


def view_dir(down_deg, yaw_deg):
    a, y = math.radians(down_deg), math.radians(yaw_deg)
    return g2b(math.cos(a) * math.sin(y), math.sin(a), math.cos(a) * math.cos(y)).normalized()


DIRS = {"native": view_dir(39.8, 0.0), "comp": view_dir(35.7, 12.0), "reverse": view_dir(39.8, 180.0)}
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.clip_end = 400
sc.collection.objects.link(cam)
sc.camera = cam

report = {"engine": "Blender Cycles, emission ID colours, 1 sample per pixel, box filter",
          "scales": {k: {"px_per_m": p, "size_px": [w, h]} for k, p, w, h, _ in SCALES},
          "top_band": "top 40 % of the rock's projected height", "rocks": {}}
for name, path in ITEMS:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    parts = {}
    for o in new:
        if o.type != "MESH":
            continue
        part = o.name.rsplit("_", 1)[-1].split(".")[0]
        assert part in ID, o.name
        o.data.materials.clear()
        o.data.materials.append(ID[part])
        parts[part] = parts.get(part, 0) + 1
    assert parts == {"Stone": 1, "Moss": 1}, parts
    out = {"glb": os.path.basename(path), "glb_sha256": hashlib.sha256(open(path, "rb").read()).hexdigest()}
    for key, PPM, W, H, sfx in SCALES:
        out[key] = {}
        sc.render.resolution_x, sc.render.resolution_y = W, H
        cam.data.ortho_scale = max(W, H) / PPM
        for view, d in DIRS.items():
            q = (-d).to_track_quat("-Z", "Y")
            cam.location = Vector((0, 0, 0.25)) + d * 60
            cam.rotation_euler = q.to_euler()
            fp = os.path.join(MAPS, "%s_%s%s.png" % (name, view, sfx))
            sc.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            im = bpy.data.images.load(fp)
            px = np.array(im.pixels[:], np.float32).reshape(H, W, 4)[::-1, :, :3]
            bpy.data.images.remove(im)
            stone = (px[..., 0] > 0.5) & (px[..., 1] < 0.5)
            moss = (px[..., 1] > 0.5) & (px[..., 0] < 0.5)
            rock = stone | moss
            rows = np.where(rock.any(1))[0]
            top, bot = int(rows.min()), int(rows.max())
            cut = top + int(round(0.40 * (bot - top + 1)))
            band = np.zeros_like(rock)
            band[top:cut] = True
            out[key][view] = {"stone_px": int(stone.sum()), "moss_px": int(moss.sum()),
                              "moss_share": round(float(moss.sum() / rock.sum()), 4),
                              "moss_share_top40": round(float((moss & band).sum() / (rock & band).sum()), 4),
                              "height_px": bot - top + 1}
            print("COVER", name, key, view, out[key][view])
    report["rocks"][name] = out
    for o in new:
        bpy.data.objects.remove(o)
json.dump(report, open(REP, "w"), indent=1)
print("COVERAGE written", REP)
