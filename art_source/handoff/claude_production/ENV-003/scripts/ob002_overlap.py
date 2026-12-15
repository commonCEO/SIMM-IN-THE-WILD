"""ENV-003 OB002 overlap measure (Fable). Codex's OB001 overlap test from the OB002 brief (ae431fc), in numbers,
with OP004 in the primary slot.

  blender -b --factory-startup --python-exit-code 1 -P ob002_overlap.py -- <oak_ob002.glb> <oak_ob001.glb> <oak_op004.glb> <out_dir>

The scene, in Godot metres, transforms held fixed as in OB001's test: OP004 at the origin; a near neighbour at
(-2.2, 0, -0.5) with basis columns (1.071302, 0, 0.249625), (0, 0.933333, 0), (-0.226932, 0, 0.973911); a further
neighbour at (-2.7, 0, -2.5) with scale (1.0667, 1, 0.9667) and no yaw. Both neighbours are OB001, then both are
OB002. Two cameras, orthographic: native (39.8 degrees down, along Godot -Z) and composition (35.7 degrees down,
12 degrees of yaw towards +X).

For each camera and each kind of neighbour two ID renders are made at 225 px per metre (Cycles, emission only,
1 sample per pixel): OP004 alone, and OP004 with the two neighbours (OP004's foliage green, its wood red, the
neighbours blue). From them:
  foliage_visible_share     OP004's foliage pixels that still show with the neighbours in place, over its foliage
                            pixels alone
  outline_kept_share        the columns of OP004's crown whose topmost foliage pixel still shows, over all its
                            columns: how much of the upper outline is left
  outline_backed_share      of the 12 pixels (0.053 m) above every kept outline pixel, the share that is a
                            neighbour: how much of the kept outline has another crown right behind it
  neighbour_over_primary    the neighbours' visible pixels over OP004's visible pixels (foliage and wood)
  neighbour_px_above_crest  the neighbours' pixels higher on screen than OP004's highest foliage pixel, in square
                            metres of screen
  neighbour_beyond_primary  the neighbours' visible pixels in columns where OP004 has no pixel, in square metres:
                            how much screen they take beside the main oak, towards the clearing's edge
Writes <out_dir>/overlap_ob002.json and, as evidence, the four ID renders with neighbours
(<out_dir>/overlap_id_<camera>_<ob1|ob2>.png, halved to 112.5 px per metre). Nothing is ruled on: the numbers are
for Codex's judgement in Godot. Blender renders, not Godot frames.
"""
import bpy, sys, os, math, json, hashlib
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
GLB2N, GLB1N, GLBP, OUT = argv[0], argv[1], argv[2], argv[3]
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def g2b(x, y, z):
    return Vector((x, -z, y))


def emit(name, value):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt_ = m.node_tree
    nt_.nodes.clear()
    e = nt_.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*value, 1)
    out = nt_.nodes.new("ShaderNodeOutputMaterial")
    nt_.links.new(e.outputs[0], out.inputs[0])
    return m


RED, GREEN, BLUE = emit("id_wood", (1, 0, 0)), emit("id_foliage", (0, 1, 0)), emit("id_neighbour", (0, 0, 1))


def load(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    meshes = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    for o in meshes:
        assert max(abs(o.matrix_world[i][j] - (i == j)) for i in range(4) for j in range(4)) < 1e-6, o.name
        o.hide_render = True
    return meshes


SRC = {"ob2": load(GLB2N), "op4": load(GLBP), "ob1": load(GLB1N)}
placed = []


def place(kind, matrix, neighbour):
    for o in SRC[kind]:
        c = o.copy()
        c.data = o.data.copy()
        c.parent = None
        sc.collection.objects.link(c)
        c.matrix_world = matrix
        c.hide_render = False
        c.data.materials.clear()
        c.data.materials.append(BLUE if neighbour else (GREEN if o.name.split(".")[0].endswith("_Foliage") else RED))
        placed.append(c)


def clear():
    for o in placed:
        me = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(me)
    placed.clear()


def godot_basis(cx, cy, cz, origin):
    m = Matrix.Identity(4)
    for col, v in enumerate((g2b(*cx), -g2b(*cz), g2b(*cy))):      # Blender x, y, z are Godot x, -z, y
        for row in range(3):
            m[row][col] = v[row]
    m.translation = g2b(*origin)
    return m


NEAR = godot_basis((1.071302, 0, 0.249625), (0, 0.933333, 0), (-0.226932, 0, 0.973911), (-2.2, 0, -0.5))
FAR = godot_basis((1.0667, 0, 0), (0, 1, 0), (0, 0, 0.9667), (-2.7, 0, -2.5))
I4 = Matrix.Identity(4)

world = bpy.data.worlds.new("black")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
sc.world = world
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 1
sc.cycles.use_denoising = False
sc.cycles.pixel_filter_type = "BOX"
sc.cycles.filter_width = 0.01
sc.view_settings.view_transform = "Standard"
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
PPM, W, H = 225.0, 2000, 1600          # 8.9 m by 7.1 m of screen
sc.render.resolution_x, sc.render.resolution_y = W, H
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.ortho_scale = W / PPM
cam.data.clip_end = 400
sc.collection.objects.link(cam)
sc.camera = cam


def view_dir(down_deg, yaw_deg):
    a, y = math.radians(down_deg), math.radians(yaw_deg)
    return g2b(math.cos(a) * math.sin(y), math.sin(a), math.cos(a) * math.cos(y)).normalized()


VIEWS = {"native": (39.8, 0.0), "composition": (35.7, 12.0)}


def aim(view):
    down, yaw = VIEWS[view]
    d = view_dir(down, yaw)
    q = (-d).to_track_quat("-Z", "Y")
    right = q @ Vector((1, 0, 0))
    r = Vector((right.x, right.y, 0)).normalized()
    cam.location = r * -1.75 + Vector((0, 0, 2.7 / math.cos(math.radians(down)))) + d * 60
    cam.rotation_euler = q.to_euler()


def ids(tag):
    tmp = os.path.join(OUT, "_overlap_%s.png" % tag)
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(tmp)
    px = np.array(img.pixels[:]).reshape(H, W, 4)[::-1]            # row 0 at the top
    bpy.data.images.remove(img)
    os.remove(tmp)
    return px[:, :, 0] > 0.5, px[:, :, 1] > 0.5, px[:, :, 2] > 0.5


def save(name, wood, leaf, other):
    """the ID render at half size (112.5 px per metre): each output pixel takes the most common of its four"""
    rgb = np.stack([wood, leaf, other], axis=2).astype(np.float32)
    small = rgb.reshape(H // 2, 2, W // 2, 2, 3).mean(axis=(1, 3))
    out = np.concatenate([small * 0.85, np.ones((H // 2, W // 2, 1), dtype=np.float32)], axis=2)[::-1]
    img = bpy.data.images.new(name, W // 2, H // 2, alpha=False)
    img.pixels.foreach_set(out.astype(np.float32).ravel())
    img.filepath_raw = os.path.join(OUT, name + ".png")
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


rep = {"scene": "OP004 at the origin with two neighbours at the transforms of OB001's test (e0a3a98), held fixed", "px_per_m": PPM,
       "frame_px": [W, H],
       "glb_sha256": {k: hashlib.sha256(open(p, "rb").read()).hexdigest()
                      for k, p in (("ob002", GLB2N), ("op004", GLBP), ("ob001", GLB1N))}, "views": {}}
for view in VIEWS:
    aim(view)
    clear()
    place("op4", I4, False)
    wood0, leaf0, _ = ids("alone")
    cols = np.nonzero(leaf0.any(0))[0]
    own_cols = (leaf0 | wood0).any(0)                                # every column OP004 covers alone
    top = leaf0.argmax(0)                                            # the topmost foliage row of every column
    crest = int(np.nonzero(leaf0.any(1))[0][0])
    rep["views"][view] = {"degrees_down": VIEWS[view][0], "degrees_of_yaw_towards_plus_x": VIEWS[view][1],
                          "op004_alone": {"foliage_px": int(leaf0.sum()), "wood_px": int(wood0.sum()),
                                          "crown_columns": int(len(cols))}, "neighbours": {}}
    for kind in ("ob1", "ob2"):
        clear()
        place("op4", I4, False)
        place(kind, NEAR, True)
        place(kind, FAR, True)
        wood, leaf, other = ids(kind)
        kept = [c for c in cols if leaf[top[c], c]]
        band = np.array([other[max(0, top[c] - 12):top[c], c].mean() for c in kept]) if kept else np.zeros(0)
        row = {"foliage_visible_share": round(float(leaf.sum() / leaf0.sum()), 4),
               "outline_kept_share": round(len(kept) / len(cols), 4),
               "outline_backed_share": round(float(band.mean()), 4) if len(band) else None,
               "neighbour_over_primary": round(float(other.sum() / (leaf.sum() + wood.sum())), 3),
               "neighbour_px_above_crest_m2": round(float(other[:crest].sum() / PPM ** 2), 3),
               "neighbour_visible_m2": round(float(other.sum() / PPM ** 2), 3),
               "op004_visible_m2": round(float((leaf.sum() + wood.sum()) / PPM ** 2), 3),
               "neighbour_beyond_primary_m2": round(float(other[:, ~own_cols].sum() / PPM ** 2), 3)}
        rep["views"][view]["neighbours"]["ob001" if kind == "ob1" else "ob002"] = row
        save("overlap_id_%s_%s" % (view, kind), wood, leaf, other)
        print("OVERLAP", view, kind, json.dumps(row))
json.dump(rep, open(os.path.join(OUT, "overlap_ob002.json"), "w"), indent=1)
