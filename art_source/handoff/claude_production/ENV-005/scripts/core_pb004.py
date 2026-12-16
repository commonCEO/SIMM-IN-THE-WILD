"""ENV-005 PB004 framing pine: the visible core and the gaps, case by case (Fable). Blender Cycles ID renders of
exported GLBs. Not Godot frames.

    blender -b --factory-startup --python-exit-code 1 -P core_pb004.py -- <out.json> <frames dir> <label>=<glb> ...

For each GLB, at each of Codex's four test transforms (t1 to t4: yaw about Godot +Y and the Godot scale
(1.13, 0.97, 1.13) times 1.04, 1.10, 0.86 and 0.73) and from six directions (39.8 degrees down along Godot -Z, the
native view; 35.7 down at yaw 12; 9 and 19 down at yaw +45 and -45, the camera turned from Godot +Z towards +X, so
9 down at yaw +45 is Codex's south-west inspection at 7c3f0d5), it renders one orthographic ID frame at 225 px per
metre of the scaled tree: the core red, the rest of the crown green, the trunk blue, the sky black. One sample
through a 0.01 px box filter, so each pixel is one surface and no colours blend. The frame is square, 3.4 m of the
tree's horizontal scale wide, centred 1.52 times the vertical scale above the pivot, as in Codex's view.

The core is the crown's one closed piece whose middle in plan is within 0.08 m of the axis and that stands more than
1.0 m tall (the dark upright piece round the trunk, with the leader). The script stops if there is not exactly one.
Its faces from LEADER_FROM (2.62 m) up are the leader, painted light with the tuft in PB003 and PB004; they count
as crown here, and only the dark body under 2.62 m counts as core.

Per case it reports, all at 225 px per metre of the scaled tree:
  core_px             the pixels where the core is the nearest surface
  core_largest_px     the largest 4-connected patch of them, and its area in square centimetres
  core_share          core_px over the crown's pixels (core and green)
  gaps                the background patches enclosed by the tree (not touching the frame's edge) of 8 px or more:
                      count, total px, share of the crown's pixels and the largest patch
The ID frames are written to the frames dir as id_<label>_<test>_<view>.png. Nothing is averaged: every case is
listed, with the worst case per GLB beside it.
"""
import bpy, bmesh, sys, os, math, json, hashlib
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, FRAMES = argv[0], argv[1]
GLBS = [a.split("=", 1) for a in argv[2:]]
os.makedirs(FRAMES, exist_ok=True)
PPM = 225.0
TESTS = [("t1", 0.52, 1.04), ("t2", 2.77, 1.10), ("t3", 1.10, 0.86), ("t4", -0.67, 0.73)]
BASE = (1.13, 0.97, 1.13)
VIEWS = [("native", 39.8, 0.0), ("comp", 35.7, 12.0), ("d9_y45", 9.0, 45.0), ("d9_y-45", 9.0, -45.0),
         ("d19_y45", 19.0, 45.0), ("d19_y-45", 19.0, -45.0)]
GAP_MIN = 8
LEADER_FROM = 2.62

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def g2b(x, y, z):
    return Vector((x, -z, y))


def emit(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*rgb, 1)
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


ID_CORE, ID_CROWN, ID_WOOD = emit("id_core", (1, 0, 0)), emit("id_crown", (0, 1, 0)), emit("id_wood", (0, 0, 1))


def pieces(o):
    """the closed piece each triangle of the mesh belongs to, by shared vertices"""
    me = o.data
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    vi = np.empty(n * 3, dtype=np.int64)
    me.loop_triangles.foreach_get("vertices", vi)
    vi = vi.reshape(-1, 3)
    parent = np.arange(len(me.vertices))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for a, b, c in vi:
        ra, rb, rc = find(a), find(b), find(c)
        parent[rb] = ra
        parent[find(rc)] = ra
    root = np.array([find(i) for i in range(len(me.vertices))])
    return vi, root[vi[:, 0]]


def load(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in new if o.parent is None]
    assert len(roots) == 1, [o.name for o in roots]
    meshes = [o for o in new if o.type == "MESH"]
    crown = [o for o in meshes if o.name.split(".")[0].endswith("_Crown")]
    trunk = [o for o in meshes if o.name.split(".")[0].endswith("_Trunk")]
    assert len(crown) == 1 and len(trunk) == 1, [o.name for o in meshes]
    crown, trunk = crown[0], trunk[0]
    v = np.empty(len(crown.data.vertices) * 3)
    crown.data.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    vi, piece_of = pieces(crown)
    core = []
    for pid in np.unique(piece_of):
        pts = v[np.unique(vi[piece_of == pid])]
        if np.hypot(*pts[:, :2].mean(0)) < 0.08 and np.ptp(pts[:, 2]) > 1.0:
            core.append(pid)
    assert len(core) == 1, "core pieces: %d" % len(core)
    pidx = np.empty(len(crown.data.loop_triangles), dtype=np.int64)
    crown.data.loop_triangles.foreach_get("polygon_index", pidx)
    mi = np.zeros(len(crown.data.polygons), dtype=np.int64)
    body = np.unique(pidx[piece_of == core[0]])
    cz = np.array([crown.data.polygons[int(p)].center.z for p in body])
    mi[body[cz < LEADER_FROM]] = 1
    crown.data.materials.clear()
    crown.data.materials.append(ID_CROWN)
    crown.data.materials.append(ID_CORE)
    crown.data.polygons.foreach_set("material_index", mi)
    trunk.data.materials.clear()
    trunk.data.materials.append(ID_WOOD)
    pts = v[np.unique(vi[piece_of == core[0]])]
    info = {"core_triangles": int((piece_of == core[0]).sum()), "core_z_m": [round(float(pts[:, 2].min()), 3),
            round(float(pts[:, 2].max()), 3)], "crown_pieces": int(len(np.unique(piece_of)))}
    for o in new:
        o.hide_render = True
    return roots[0], new, info


def godot_basis(cx, cy, cz):
    m = Matrix.Identity(4)
    for col, vv in enumerate((g2b(*cx), -g2b(*cz), g2b(*cy))):
        for row in range(3):
            m[row][col] = vv[row]
    return m


def test_matrix(yaw, f):
    sx, sy, sz = (b * f for b in BASE)
    return godot_basis((sx * math.cos(yaw), 0, -sx * math.sin(yaw)), (0, sy, 0), (sz * math.sin(yaw), 0, sz * math.cos(yaw)))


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
sc.cycles.max_bounces = 0
sc.view_settings.view_transform = "Standard"
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
sc.render.resolution_percentage = 100
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.clip_end = 400
sc.collection.objects.link(cam)
sc.camera = cam


def view_dir(down_deg, yaw_deg):
    a, y = math.radians(down_deg), math.radians(yaw_deg)
    return g2b(math.cos(a) * math.sin(y), math.sin(a), math.cos(a) * math.cos(y)).normalized()


def label(mask):
    """4-connected components of a boolean image: a label per pixel (-1 off the mask), by min-label propagation"""
    h, w = mask.shape
    lab = np.where(mask, np.arange(h * w).reshape(h, w), h * w)
    big = h * w
    while True:
        prev = lab
        m = lab.copy()
        m[1:, :] = np.minimum(m[1:, :], lab[:-1, :])
        m[:-1, :] = np.minimum(m[:-1, :], lab[1:, :])
        m[:, 1:] = np.minimum(m[:, 1:], lab[:, :-1])
        m[:, :-1] = np.minimum(m[:, :-1], lab[:, 1:])
        m = np.where(mask, m, big)
        flat = m.ravel()
        ok = flat < big
        flat[ok] = np.minimum(flat[ok], flat[flat[ok]])      # jump to the label's own label
        lab = flat.reshape(h, w)
        if np.array_equal(lab, prev):
            break
    return np.where(mask, lab, -1)


def sizes(lab):
    ids, counts = np.unique(lab[lab >= 0], return_counts=True)
    return ids, counts


def measure(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    px = np.array(img.pixels[:]).reshape(h, w, 4)[::-1]
    bpy.data.images.remove(img)
    core = (px[:, :, 0] > 0.5) & (px[:, :, 1] < 0.5)
    leaf = (px[:, :, 1] > 0.5) & (px[:, :, 0] < 0.5)
    wood = px[:, :, 2] > 0.5
    tree = core | leaf | wood
    crown = core | leaf
    ids, counts = sizes(label(core))
    largest = int(counts.max()) if len(counts) else 0
    bl = label(~tree)
    edge = set(np.unique(np.concatenate([bl[0], bl[-1], bl[:, 0], bl[:, -1]])).tolist())
    gid, gcount = sizes(bl)
    gaps = [int(c) for g, c in zip(gid, gcount) if g not in edge and c >= GAP_MIN]
    cpx = int(crown.sum())
    return {"crown_px": cpx, "core_px": int(core.sum()), "core_share": round(core.sum() / max(cpx, 1), 4),
            "core_largest_px": largest, "core_largest_cm2": round(largest / PPM ** 2 * 1e4, 1),
            "core_patches": int(len(counts)),
            "gaps": {"count": len(gaps), "px": int(sum(gaps)), "share": round(sum(gaps) / max(cpx, 1), 4),
                     "largest_px": max(gaps) if gaps else 0}}


report = {"ppm": PPM, "tests": [{"name": n, "yaw_rad": y, "godot_scale": [round(b * f, 4) for b in BASE]} for n, y, f in TESTS],
          "views": [{"name": n, "down_deg": d, "yaw_deg": y} for n, d, y in VIEWS], "gap_min_px": GAP_MIN,
          "trees": {}}
for name, path in GLBS:
    root, objs, info = load(path)
    rec = {"glb": os.path.basename(path), "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(), **info,
           "cases": []}
    for o in objs:
        if o.type == "MESH":
            o.hide_render = False
    for tn, yaw, f in TESTS:
        root.matrix_world = test_matrix(yaw, f)
        side = 3.4 * BASE[0] * f
        res = int(round(side * PPM))
        sc.render.resolution_x = sc.render.resolution_y = res
        cam.data.ortho_scale = side
        target = Vector((0, 0, 1.52 * BASE[1] * f))
        for vn, down, vy in VIEWS:
            d = view_dir(down, vy)
            cam.location = target + d * 60
            cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
            fp = os.path.join(FRAMES, "id_%s_%s_%s.png" % (name, tn, vn))
            sc.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            rec["cases"].append({"test": tn, "view": vn, "px": res, **measure(fp)})
    for o in objs:
        o.hide_render = True
    worst = max(rec["cases"], key=lambda c: c["core_largest_px"])
    rec["worst_core_case"] = {"test": worst["test"], "view": worst["view"], "core_largest_cm2": worst["core_largest_cm2"]}
    worst_gap = max(rec["cases"], key=lambda c: c["gaps"]["share"])
    rec["worst_gap_case"] = {"test": worst_gap["test"], "view": worst_gap["view"], "share": worst_gap["gaps"]["share"]}
    report["trees"][name] = rec
    for o in objs:
        bpy.data.objects.remove(o)
json.dump(report, open(OUT, "w"), indent=1)
for name, rec in report["trees"].items():
    print("CORE", name, rec["worst_core_case"], rec["worst_gap_case"])
