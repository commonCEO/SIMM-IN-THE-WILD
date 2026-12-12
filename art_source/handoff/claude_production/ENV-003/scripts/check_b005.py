"""ENV-003 B005 birch check (Fable). Reads the exported GLB in a fresh Blender scene and rules on what the
dispatch at 7366533 asks of the tree itself. It shares no code with build_birch_b005.py.

  blender -b --factory-startup --python-exit-code 1 -P check_b005.py -- <birch_b005.glb> <check_b005.json> [<birch_b004_review.glb>]

Rules (exit 1 and result FAIL if any fails):
  parts      one root, a trunk mesh with material birch_bark and a foliage mesh with material birch_foliage
  size       top between 2.9 and 3.1 m, bounds in plan at most 2.6 m by 2.0 m, lowest point at the ground
  twin       the wood is two trunks with their own feet: at every height from 0.25 to 1.00 m the cut through the
             trunk mesh falls into exactly two groups in x with at least 0.03 m of air between them, and the right
             group is 1.05 to 1.40 times as wide as the left (subtly unequal)
  bark_uv    the bark follows the wood. Triangles that span more than 0.55 bark tiles round the wood (a face of
             a five-sided twig spans 0.40, of an eight-sided trunk ring 0.25) are at most 2 % of the trunk's
             triangles and 1 % of its area: such faces remain only in the crotch where a branch leaves and on
             the closed ends of branches inside the crown. At most 1 % span more than 1.6 times their own
             longest edge along the wood. Along each trunk from 0.30 to
             1.00 m the v coordinate rises by 1 / 1.4 per metre of height within -3 and +6 % (a leaning trunk
             is longer than it is high), and u runs twice round a ring.
  wood_seen  pale wood shows in both review views: in an ID render at each of the two review cameras at least
             10 % of the tree's pixels are wood, the highest wood pixel lies above 70 % of the tree's height on
             screen, and at least 25 % of the wood pixels lie above the lowest foliage pixel
  crown      the foliage is several separate masses in space: its vertices, binned into 0.05 m cells, fall into
             at least 6 groups of touching cells (groups under 1 % of the cells are not counted), and the
             largest group holds at most 70 % of the cells
  budget     at most 45,000 triangles

The limits of bark_uv's smeared share, wood_seen and crown were set after this build was measured. They guard a later build against
losing what this one shows; they are not a standard the look was derived from.

The ID renders: Cycles, emission only (wood red, foliage green, background black), 1 sample per pixel, 212 px per
metre, orthographic, the two review directions of render_birch_b005.py. With a third argument the same bark
measures are taken on B004 and reported under bark_uv as b004 (its tile is 0.7 m along); B004 is not ruled on.
"""
import bpy, sys, os, json, math, hashlib
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, REP = argv[0], argv[1]
GLB4 = argv[2] if len(argv) > 2 else None
rules = {}


def rule(name, ok, **detail):
    rules[name] = {"pass": bool(ok), "detail": detail}


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=GLB)
objs = list(bpy.data.objects)
roots = [o for o in objs if o.parent is None]
meshes = {o.name: o for o in objs if o.type == "MESH"}
trunk = meshes.get("ENV003_Birch_B005_Trunk")
fol = meshes.get("ENV003_Birch_B005_Foliage")
mats = {n: [s.material.name.split(".")[0] for s in o.material_slots] for n, o in meshes.items()}
ok_parts = (len(roots) == 1 and roots[0].name == "ENV003_Birch_B005" and len(meshes) == 2 and trunk is not None
            and fol is not None and mats.get(trunk.name if trunk else "") == ["birch_bark"]
            and mats.get(fol.name if fol else "") == ["birch_foliage"])
rule("parts", ok_parts, roots=[o.name for o in roots], meshes=mats)
if not ok_parts:
    json.dump({"glb": os.path.basename(GLB), "result": "FAIL", "rules": rules}, open(REP, "w"), indent=1)
    sys.exit(1)


def world_verts(o):
    n = len(o.data.vertices)
    a = np.empty(n * 3)
    o.data.vertices.foreach_get("co", a)
    a = a.reshape(n, 3)
    m = np.array(o.matrix_world)
    return a @ m[:3, :3].T + m[:3, 3]


tv, fv = world_verts(trunk), world_verts(fol)
allv = np.vstack([tv, fv])
mn, mx = allv.min(0), allv.max(0)
size = mx - mn
rule("size", 2.9 <= mx[2] <= 3.1 and size[0] <= 2.6 and size[1] <= 2.0 and -0.05 <= mn[2] <= 0.02,
     top_m=round(float(mx[2]), 3), bounds_min_m=[round(float(v), 3) for v in mn],
     bounds_max_m=[round(float(v), 3) for v in mx], size_m=[round(float(v), 3) for v in size])

# twin: cuts through the trunk mesh
def tri_arrays(o):
    me_ = o.data
    me_.calc_loop_triangles()
    n = len(me_.loop_triangles)
    vi = np.empty(n * 3, dtype=np.int32)
    li = np.empty(n * 3, dtype=np.int32)
    me_.loop_triangles.foreach_get("vertices", vi)
    me_.loop_triangles.foreach_get("loops", li)
    return vi.reshape(n, 3), li.reshape(n, 3)


tvi, tli = tri_arrays(trunk)
P3 = tv[tvi]                                    # (nt, 3, 3)
slices, twin_ok = [], True
for z in np.arange(0.25, 1.0001, 0.05):
    dz = P3[:, :, 2] - z
    spans = []
    for tri in P3[(dz.min(1) < 0) & (dz.max(1) > 0)]:
        xs = [a[0] + (z - a[2]) / (b[2] - a[2]) * (b[0] - a[0])
              for a, b in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])) if (a[2] - z) * (b[2] - z) < 0]
        spans.append((min(xs), max(xs)))
    groups = []                                   # the cut's x intervals, merged where they touch
    for lo, hi in sorted(spans):
        if groups and lo <= groups[-1][1] + 1e-6:
            groups[-1][1] = max(groups[-1][1], hi)
        else:
            groups.append([lo, hi])
    row = {"z_m": round(float(z), 2), "groups": len(groups)}
    good = len(groups) == 2
    if good:
        wl, wr = groups[0][1] - groups[0][0], groups[1][1] - groups[1][0]
        air = groups[1][0] - groups[0][1]
        row.update(air_m=round(float(air), 3), left_width_m=round(float(wl), 3), right_width_m=round(float(wr), 3),
                   right_over_left=round(float(wr / wl), 3))
        good = air >= 0.03 and 1.05 <= wr / wl <= 1.40
    twin_ok &= good
    slices.append(row)
rule("twin", twin_ok, slices=slices)

# bark UVs
def bark_stats(o, verts, vi, li, v_tile):
    me_ = o.data
    nl_ = len(me_.loops)
    uvs_ = np.empty(nl_ * 2)
    me_.uv_layers.active.data.foreach_get("uv", uvs_)
    uvs_ = uvs_.reshape(nl_, 2)
    t_uv = uvs_[li]                              # (nt, 3, 2); the importer flips v, differences are kept
    p = verts[vi]
    u_span = t_uv[:, :, 0].max(1) - t_uv[:, :, 0].min(1)
    v_span = t_uv[:, :, 1].max(1) - t_uv[:, :, 1].min(1)
    longest = np.max([np.linalg.norm(p[:, a] - p[:, b], axis=1) for a, b in ((0, 1), (1, 2), (2, 0))], axis=0)
    area = 0.5 * np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1)
    stretch = v_span / np.maximum(longest / v_tile, 1e-9)
    return uvs_, {"triangles": int(len(vi)), "u_span_tiles_median": round(float(np.median(u_span)), 4),
                  "u_span_tiles_p95": round(float(np.percentile(u_span, 95)), 4),
                  "u_span_tiles_max": round(float(u_span.max()), 3),
                  "share_u_span_over_0_55": round(float((u_span > 0.55).mean()), 4),
                  "area_share_u_span_over_0_55": round(float(area[u_span > 0.55].sum() / area.sum()), 4),
                  "v_stretch_median": round(float(np.median(stretch)), 3),
                  "v_stretch_p95": round(float(np.percentile(stretch, 95)), 3),
                  "share_v_stretch_over_1_6": round(float((stretch > 1.6).mean()), 4)}


uvs, bs = bark_stats(trunk, tv, tvi, tli, 1.4)
me = trunk.data
nl = len(me.loops)
loop_v = np.empty(nl, dtype=np.int32)
me.loops.foreach_get("vertex_index", loop_v)
v_fit, wraps = {}, {}
for side, sel in (("left", tv[:, 0] < 0), ("right", tv[:, 0] > 0)):
    lm = (sel & (tv[:, 2] > 0.30) & (tv[:, 2] < 1.00))[loop_v]
    v_fit[side] = round(abs(float(np.polyfit(tv[loop_v[lm], 2], uvs[lm, 1], 1)[0])), 4)
    lr = (sel & (np.abs(tv[:, 2] - 0.6) < 0.06))[loop_v]
    wraps[side] = round(float(uvs[lr, 0].max() - uvs[lr, 0].min()), 3)
want = 1 / 1.4
uv_ok = (bs["share_u_span_over_0_55"] <= 0.02 and bs["area_share_u_span_over_0_55"] <= 0.01
         and bs["share_v_stretch_over_1_6"] <= 0.01
         and all(want * 0.97 <= s_ <= want * 1.06 for s_ in v_fit.values())
         and all(1.8 <= w <= 2.6 for w in wraps.values()))
b4 = None
if GLB4:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=GLB4)
    o4 = next(o for o in bpy.data.objects if o not in before and o.type == "MESH" and o.name.endswith("_Trunk"))
    vi4, li4 = tri_arrays(o4)
    b4 = bark_stats(o4, world_verts(o4), vi4, li4, 0.7)[1]
    for o in [o for o in bpy.data.objects if o not in before]:
        bpy.data.objects.remove(o)
rule("bark_uv", uv_ok, **bs, v_per_metre_of_height=v_fit, v_per_metre_expected=round(want, 4),
     u_range_round_a_ring_at_0_6_m=wraps, b004=b4)

# ID renders at the two review cameras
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


trunk.data.materials.clear()
trunk.data.materials.append(emit("id_wood", (1, 0, 0)))
fol.data.materials.clear()
fol.data.materials.append(emit("id_foliage", (0, 1, 0)))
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
PPM, W, H = 212, 760, 760
sc.render.resolution_x, sc.render.resolution_y = W, H
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.ortho_scale = W / PPM
cam.data.clip_end = 400
sc.collection.objects.link(cam)
sc.camera = cam
g2b = lambda x, y, z: Vector((x, -z, y))
DIRS = {"close": (g2b(4, 11.5, 12) - g2b(0, 2.4, 0)).normalized(), "low": (g2b(4, 4, 8) - g2b(0, 2.4, 0)).normalized()}
tmp = os.path.join(os.path.dirname(os.path.abspath(REP)), "_check_b005_id.png")
seen, seen_ok = {}, True


for view, d in DIRS.items():
    q = (-d).to_track_quat("-Z", "Y")
    cam.location = Vector((0, 0, 1.45)) + d * 60
    cam.rotation_euler = q.to_euler()
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(tmp)
    px = np.array(img.pixels[:]).reshape(H, W, 4)[::-1]            # row 0 at the top
    bpy.data.images.remove(img)
    wood, leaf = px[:, :, 0] > 0.5, px[:, :, 1] > 0.5
    tree = wood | leaf
    rows = np.nonzero(tree.any(1))[0]
    top, bot = int(rows[0]), int(rows[-1])
    wrows = np.nonzero(wood.any(1))[0]
    lrows = np.nonzero(leaf.any(1))[0]
    high = (bot - int(wrows[0])) / (bot - top)
    in_crown = float(wood[:int(lrows[-1]) + 1].sum() / wood.sum())
    share = float(wood.sum() / tree.sum())
    cols = np.nonzero(tree.any(0))[0]
    good = share >= 0.10 and high >= 0.70 and in_crown >= 0.25
    seen_ok &= good
    seen[view] = {"wood_share_of_tree_px": round(share, 4), "highest_wood_px_as_share_of_height": round(float(high), 3),
                  "share_of_wood_px_above_lowest_foliage_px": round(in_crown, 3),
                  "tree_on_screen_m": [round((int(cols[-1]) - int(cols[0]) + 1) / PPM, 3), round((bot - top + 1) / PPM, 3)],
                  "pass": bool(good)}
os.remove(tmp)
rule("wood_seen", seen_ok, **seen)

# crown: groups of touching 0.05 m cells that hold foliage vertices
CELL = 0.05
cells = {tuple(c) for c in np.floor(fv / CELL).astype(int)}
left, groups = set(cells), []
while left:
    stack, n = [left.pop()], 0
    while stack:
        x, y, z = stack.pop()
        n += 1
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    q = (x + dx, y + dy, z + dz)
                    if q in left:
                        left.remove(q)
                        stack.append(q)
    groups.append(n)
groups = sorted([g for g in groups if g >= 0.01 * len(cells)], reverse=True)
rule("crown", len(groups) >= 6 and groups[0] <= 0.70 * len(cells), cell_m=CELL, cells=len(cells),
     groups=len(groups), group_cells=groups, largest_share=round(groups[0] / len(cells), 3))

tri = {n: int(sum(len(p.vertices) - 2 for p in o.data.polygons)) for n, o in meshes.items()}
rule("budget", sum(tri.values()) <= 45000, triangles=tri, total=sum(tri.values()))

res = "PASS" if all(r["pass"] for r in rules.values()) else "FAIL"
json.dump({"glb": os.path.basename(GLB), "sha256": hashlib.sha256(open(GLB, "rb").read()).hexdigest(),
           "result": res, "rules": rules}, open(REP, "w"), indent=1)
print("CHECK_B005", res, {k: v["pass"] for k, v in rules.items()})
sys.exit(0 if res == "PASS" else 1)
