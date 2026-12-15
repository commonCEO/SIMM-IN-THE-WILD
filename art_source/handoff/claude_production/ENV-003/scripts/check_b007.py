"""ENV-003 B007 birch check (Fable). Reads the exported GLB in a fresh Blender scene, and the GLB files themselves,
and rules on what Codex's B007 brief at ceff052 asks of the tree. It shares no code with build_birch_b007.py.

  blender -b --factory-startup --python-exit-code 1 -P check_b007.py -- <birch_b007.glb> <check_b007.json> <birch_b006.glb> [<birch_b007_build_info.json>]

Rules (exit 1 and result FAIL if any fails):
  parts        one root ENV003_Birch_B007, a trunk mesh with material birch_bark and a foliage mesh with material
               birch_foliage (the two single-surface meshes and two materials of B006); identity transforms
  budget       under 50,000 triangles (the brief)
  size         B006's rule: top between 2.9 and 3.1 m, bounds in plan at most 2.6 m by 2.0 m, lowest point at the
               ground
  near_b006    close to B006's dimensions: width (x) and height within 5 % of B006's, both read from the two GLBs,
               and every side of B007's bounds within B006's bounds grown by 0.05 m. The depth (y) is reported.
  twin, bark_uv  B006's rules on the wood, unchanged (the wood is B006's)
  wood_frozen  B007's wood is B006's: read straight from the two GLB files (not through the importer), the trunk
               node's transform, every vertex attribute of its mesh (positions, normals, tangents, UVs), its
               triangle indices, its material's name and factors and the bark image's bytes are byte for byte the
               same. Only the node and mesh names differ.
  limits       the brief's two limits, read from the GLB's foliage vertices: the lowest is at least 1.08 m up, and
               among those whose native screen height (z cos 39.8 + y sin 39.8, y away from the camera) is 1.6 to
               1.95 m above the pivot (the purple herb's height) the furthest left lies between X -0.97 and -0.90 m
               (Codex: near -0.95). B006 is measured the same way and reported.
  material     the foliage material keeps B006's factors (read from B006's GLB): opaque (no alpha mode, or
               OPAQUE), no emission, metallic 0, the same roughness, not double sided; its base colour is the one
               palette image, and its texels equal B006's palette texels (both decoded from the two GLBs). With the
               build info, every palette texel equals the builder's record within 1 of 255 (the image holds the
               sRGB values as authored).
  tangents     every tangent in the GLB is finite, its x, y and z have a length within 0.001 of 1 and its w is 1 or
               -1; every normal is finite with a length within 0.001 of 1
  wood_seen    pale wood shows in Codex's two views (native: 39.8 degrees down; composition: 35.7 degrees down with
               12 degrees of yaw): in an ID render at each, at least 10 % of the tree's pixels are wood, the highest
               wood pixel lies above 70 % of the tree's height on screen, and at least 25 % of the wood pixels lie
               above the lowest foliage pixel. B006's limits; B006 is measured the same way and reported.

Reported and not ruled on: the foliage's separate masses (groups of touching 0.05 m cells; B006 had 2, the largest
98 % of the cells; B007 is meant to read as the same two cascades).

The ID renders: Cycles, emission only (wood red, foliage green, background black), 1 sample per pixel, 212 px per
metre, orthographic.
"""
import bpy, sys, os, json, math, hashlib, struct
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, REP, GLB6 = argv[0], argv[1], argv[2]
INFO = argv[3] if len(argv) > 3 else None
rules, report = {}, {}


def rule(name, ok, **detail):
    rules[name] = {"pass": bool(ok), "detail": detail}


def r3(v):
    return round(float(v), 3)


def world_verts(o):
    n = len(o.data.vertices)
    a = np.empty(n * 3)
    o.data.vertices.foreach_get("co", a)
    a = a.reshape(n, 3)
    m = np.array(o.matrix_world)
    return a @ m[:3, :3].T + m[:3, 3]


def import_tree(path, stem):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in new if o.parent is None]
    meshes = {o.name: o for o in new if o.type == "MESH"}
    return new, roots, meshes, meshes.get(stem + "_Trunk"), meshes.get(stem + "_Foliage")


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
objs, roots, meshes, trunk, fol = import_tree(GLB, "ENV003_Birch_B007")
mats = {n: [s.material.name.split(".")[0] for s in o.material_slots] for n, o in meshes.items()}
ident = all(max(abs(o.matrix_world[i][j] - (i == j)) for i in range(4) for j in range(4)) < 1e-6 for o in objs)
ok_parts = (len(roots) == 1 and roots[0].name == "ENV003_Birch_B007" and len(meshes) == 2 and trunk is not None
            and fol is not None and mats.get(trunk.name if trunk else "") == ["birch_bark"]
            and mats.get(fol.name if fol else "") == ["birch_foliage"] and ident)
rule("parts", ok_parts, roots=[o.name for o in roots], meshes=mats, identity_transforms=ident)
if not ok_parts:
    json.dump({"glb": os.path.basename(GLB), "result": "FAIL", "rules": rules}, open(REP, "w"), indent=1)
    sys.exit(1)

tri = {n: int(sum(len(p.vertices) - 2 for p in o.data.polygons)) for n, o in meshes.items()}
rule("budget", sum(tri.values()) < 50000, triangles=tri, total=sum(tri.values()))

tv, fv = world_verts(trunk), world_verts(fol)
allv = np.vstack([tv, fv])
mn, mx = allv.min(0), allv.max(0)
size = mx - mn
rule("size", 2.9 <= mx[2] <= 3.1 and size[0] <= 2.6 and size[1] <= 2.0 and -0.05 <= mn[2] <= 0.02,
     top_m=r3(mx[2]), bounds_min_m=[r3(v) for v in mn], bounds_max_m=[r3(v) for v in mx], size_m=[r3(v) for v in size])

# B006, imported beside it, for the size comparison and the wood_seen comparison
objs5, roots5, meshes5, trunk5, fol5 = import_tree(GLB6, "ENV003_Birch_B006")
if trunk5 is None or fol5 is None:
    raise SystemExit("%s is not B006" % GLB6)
allv5 = np.vstack([world_verts(trunk5), world_verts(fol5)])
mn5, mx5 = allv5.min(0), allv5.max(0)
size5 = mx5 - mn5
inside = bool(np.all(mn >= mn5 - 0.05) and np.all(mx <= mx5 + 0.05))
wr, hr = size[0] / size5[0], size[2] / size5[2]
rule("near_b006", 0.95 <= wr <= 1.05 and 0.95 <= hr <= 1.05 and inside,
     width_over_b006=r3(wr), height_over_b006=r3(hr), depth_over_b006_reported=r3(size[1] / size5[1]),
     inside_b006_bounds_grown_by_0_05_m=inside, b006_bounds_min_m=[r3(v) for v in mn5],
     b006_bounds_max_m=[r3(v) for v in mx5], b006_size_m=[r3(v) for v in size5])
fv6 = world_verts(fol5)
VD = math.radians(39.8)


def left_at_herb(v):
    sh = v[:, 2] * math.cos(VD) + v[:, 1] * math.sin(VD)
    band = v[(sh >= 1.6) & (sh <= 1.95)]
    return r3(band[:, 0].min()) if len(band) else None


low7, low6 = r3(fv[:, 2].min()), r3(fv6[:, 2].min())
left7, left6 = left_at_herb(fv), left_at_herb(fv6)
rule("limits", low7 >= 1.08 and left7 is not None and -0.97 <= left7 <= -0.90,
     foliage_lowest_m=low7, left_edge_at_herb_height_m=left7, b006_foliage_lowest_m_reported=low6,
     b006_left_edge_at_herb_height_m_reported=left6)
for o in [o for o in bpy.data.objects if o in objs5]:
    o.hide_render = True


# twin: cuts through the trunk mesh (B006's rule)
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
P3 = tv[tvi]
slices, twin_ok = [], True
for z in np.arange(0.25, 1.0001, 0.05):
    dz = P3[:, :, 2] - z
    spans = []
    for tri_ in P3[(dz.min(1) < 0) & (dz.max(1) > 0)]:
        xs = [a[0] + (z - a[2]) / (b[2] - a[2]) * (b[0] - a[0])
              for a, b in ((tri_[0], tri_[1]), (tri_[1], tri_[2]), (tri_[2], tri_[0])) if (a[2] - z) * (b[2] - z) < 0]
        spans.append((min(xs), max(xs)))
    groups = []
    for lo, hi in sorted(spans):
        if groups and lo <= groups[-1][1] + 1e-6:
            groups[-1][1] = max(groups[-1][1], hi)
        else:
            groups.append([lo, hi])
    row = {"z_m": round(float(z), 2), "groups": len(groups)}
    good = len(groups) == 2
    if good:
        wl, wr_ = groups[0][1] - groups[0][0], groups[1][1] - groups[1][0]
        air = groups[1][0] - groups[0][1]
        row.update(air_m=r3(air), left_width_m=r3(wl), right_width_m=r3(wr_), right_over_left=r3(wr_ / wl))
        good = air >= 0.03 and 1.05 <= wr_ / wl <= 1.40
    twin_ok &= good
    slices.append(row)
rule("twin", twin_ok, slices=slices)

# bark UVs (B006's rule)
me = trunk.data
nl = len(me.loops)
uvs = np.empty(nl * 2)
me.uv_layers.active.data.foreach_get("uv", uvs)
uvs = uvs.reshape(nl, 2)
t_uv = uvs[tli]
p = tv[tvi]
u_span = t_uv[:, :, 0].max(1) - t_uv[:, :, 0].min(1)
v_span = t_uv[:, :, 1].max(1) - t_uv[:, :, 1].min(1)
longest = np.max([np.linalg.norm(p[:, a] - p[:, b], axis=1) for a, b in ((0, 1), (1, 2), (2, 0))], axis=0)
area = 0.5 * np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1)
stretch = v_span / np.maximum(longest / 1.4, 1e-9)
bs = {"triangles": int(len(tvi)), "share_u_span_over_0_55": round(float((u_span > 0.55).mean()), 4),
      "area_share_u_span_over_0_55": round(float(area[u_span > 0.55].sum() / area.sum()), 4),
      "share_v_stretch_over_1_6": round(float((stretch > 1.6).mean()), 4)}
loop_v = np.empty(nl, dtype=np.int32)
me.loops.foreach_get("vertex_index", loop_v)
v_fit, wraps = {}, {}
for side, sel in (("left", tv[:, 0] < 0), ("right", tv[:, 0] > 0)):
    lm = (sel & (tv[:, 2] > 0.30) & (tv[:, 2] < 1.00))[loop_v]
    v_fit[side] = round(abs(float(np.polyfit(tv[loop_v[lm], 2], uvs[lm, 1], 1)[0])), 4)
    lr = (sel & (np.abs(tv[:, 2] - 0.6) < 0.06))[loop_v]
    wraps[side] = r3(uvs[lr, 0].max() - uvs[lr, 0].min())
want = 1 / 1.4
rule("bark_uv", bs["share_u_span_over_0_55"] <= 0.02 and bs["area_share_u_span_over_0_55"] <= 0.01
     and bs["share_v_stretch_over_1_6"] <= 0.01 and all(want * 0.97 <= s_ <= want * 1.06 for s_ in v_fit.values())
     and all(1.8 <= w <= 2.6 for w in wraps.values()), **bs, v_per_metre_of_height=v_fit,
     v_per_metre_expected=round(want, 4), u_range_round_a_ring_at_0_6_m=wraps)


# the GLB files themselves
def glb_read(path):
    raw = open(path, "rb").read()
    jlen = struct.unpack_from("<I", raw, 12)[0]
    js = json.loads(raw[20:20 + jlen])
    blen = struct.unpack_from("<I", raw, 20 + jlen)[0]
    return js, raw[28 + jlen:28 + jlen + blen]


def accessor_bytes(js, bin_, i):
    acc = js["accessors"][i]
    bv = js["bufferViews"][acc["bufferView"]]
    ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[acc["type"]]
    csize = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}[acc["componentType"]]
    elem = ncomp * csize
    stride = bv.get("byteStride", elem)
    start = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    return b"".join(bin_[start + k * stride:start + k * stride + elem] for k in range(acc["count"])), acc


def image_bytes(js, bin_, tex):
    img = js["images"][js["textures"][tex["index"]]["source"]]
    bv = js["bufferViews"][img["bufferView"]]
    return img, bin_[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]


def prim_record(path, node_name):
    js, bin_ = glb_read(path)
    node = next(n for n in js["nodes"] if n.get("name") == node_name)
    rec = {"transform": {k: node[k] for k in ("matrix", "translation", "rotation", "scale") if k in node}, "attributes": {}}
    for pi, prim in enumerate(js["meshes"][node["mesh"]]["primitives"]):
        for attr, ai in sorted(prim["attributes"].items()):
            b, acc = accessor_bytes(js, bin_, ai)
            rec["attributes"]["%d/%s" % (pi, attr)] = {"count": acc["count"], "sha256": hashlib.sha256(b).hexdigest()}
        b, acc = accessor_bytes(js, bin_, prim["indices"])
        rec["attributes"]["%d/indices" % pi] = {"count": acc["count"], "sha256": hashlib.sha256(b).hexdigest()}
        mat = js["materials"][prim["material"]]
        pbr = dict(mat.get("pbrMetallicRoughness", {}))
        tex = pbr.pop("baseColorTexture", None)
        rec["material_%d" % pi] = {"name": mat.get("name"), "pbr": pbr, "double_sided": mat.get("doubleSided", False),
                                   "alpha_mode": mat.get("alphaMode", "OPAQUE"),
                                   "emissive": mat.get("emissiveFactor", [0, 0, 0]),
                                   "emissive_texture": "emissiveTexture" in mat,
                                   "other_keys": sorted(k for k in mat if k not in ("name", "pbrMetallicRoughness",
                                                                                     "doubleSided", "alphaMode",
                                                                                     "emissiveFactor"))}
        if tex is not None:
            img, ib = image_bytes(js, bin_, tex)
            rec["image_%d" % pi] = {"name": img.get("name"), "mime": img.get("mimeType"), "bytes": len(ib),
                                    "sha256": hashlib.sha256(ib).hexdigest()}
    return rec


w6 = prim_record(GLB, "ENV003_Birch_B007_Trunk")
w5 = prim_record(GLB6, "ENV003_Birch_B006_Trunk")
same = {k: w6[k] == w5.get(k) for k in w6}
same_attr = {k: w6["attributes"][k] == w5["attributes"].get(k) for k in w6["attributes"]}
rule("wood_frozen", all(same.values()) and all(same_attr.values()) and set(w6["attributes"]) == set(w5["attributes"]),
     b006_glb=os.path.basename(GLB6), b006_glb_sha256=hashlib.sha256(open(GLB6, "rb").read()).hexdigest(),
     equal=same, attributes_equal=same_attr, b007=w6)

f6 = prim_record(GLB, "ENV003_Birch_B007_Foliage")["material_0"]
f5 = prim_record(GLB6, "ENV003_Birch_B006_Foliage")["material_0"]
mat_ok = (f6 == f5 and f6["alpha_mode"] == "OPAQUE" and not any(f6["emissive"]) and not f6["emissive_texture"]
          and f6["pbr"].get("metallicFactor", 1.0) == 0 and not f6["double_sided"])
js6, bin6 = glb_read(GLB)
fnode = next(n for n in js6["nodes"] if n.get("name") == "ENV003_Birch_B007_Foliage")
fprim = js6["meshes"][fnode["mesh"]]["primitives"][0]
pimg, pbytes = image_bytes(js6, bin6, js6["materials"][fprim["material"]]["pbrMetallicRoughness"]["baseColorTexture"])
tmp_ = os.path.join(os.path.dirname(os.path.abspath(REP)), "_check_b007_palette.png")
open(tmp_, "wb").write(pbytes)
im = bpy.data.images.load(tmp_)
pw_, ph_ = im.size
pal = np.round(np.array(im.pixels[:]).reshape(ph_, pw_, 4)[:, :, :3] * 255)   # Blender's row order: the builder's
bpy.data.images.remove(im)
os.remove(tmp_)
pal_detail = {"image": pimg.get("name"), "size": [pw_, ph_], "png_sha256": hashlib.sha256(pbytes).hexdigest()}
js_6, bin_6 = glb_read(GLB6)
fnode6 = next(n for n in js_6["nodes"] if n.get("name") == "ENV003_Birch_B006_Foliage")
fprim6 = js_6["meshes"][fnode6["mesh"]]["primitives"][0]
pimg6, pbytes6 = image_bytes(js_6, bin_6, js_6["materials"][fprim6["material"]]["pbrMetallicRoughness"]["baseColorTexture"])
open(tmp_, "wb").write(pbytes6)
im = bpy.data.images.load(tmp_)
pal6 = np.round(np.array(im.pixels[:]).reshape(im.size[1], im.size[0], 4)[:, :, :3] * 255)
bpy.data.images.remove(im)
os.remove(tmp_)
pal_same = pal6.shape == pal.shape and bool(np.array_equal(pal6, pal))
pal_detail.update(texels_equal_b006=pal_same, b006_png_sha256=hashlib.sha256(pbytes6).hexdigest())
mat_ok = mat_ok and pal_same
if INFO:
    rows = json.load(open(INFO))["palette_rows_hex"]
    rec = np.array([[[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in row] for row in rows], dtype=float)
    worst = float(np.abs(rec - pal).max()) if rec.shape == pal.shape else 999.0
    pal_detail.update(build_info=os.path.basename(INFO), worst_texel_difference=worst)
    mat_ok = mat_ok and worst <= 1.0
pal_detail.update(darkest="%02X%02X%02X" % tuple(int(v) for v in pal.reshape(-1, 3)[pal.reshape(-1, 3).sum(1).argmin()]),
                  lightest="%02X%02X%02X" % tuple(int(v) for v in pal.reshape(-1, 3)[pal.reshape(-1, 3).sum(1).argmax()]))
rule("material", mat_ok, factors_equal_b006=f6 == f5, b007=f6, b006=f5, palette=pal_detail)

tan_rows, tan_ok = {}, True
for mesh in js6["meshes"]:
    for pi, prim in enumerate(mesh["primitives"]):
        for attr in ("TANGENT", "NORMAL"):
            if attr not in prim["attributes"]:
                continue
            b, acc = accessor_bytes(js6, bin6, prim["attributes"][attr])
            a_ = np.frombuffer(b, dtype="<f4").reshape(acc["count"], 4 if attr == "TANGENT" else 3).astype(np.float64)
            ln = np.linalg.norm(a_[:, :3], axis=1)
            row = {"count": int(acc["count"]), "finite": bool(np.isfinite(a_).all()),
                   "xyz_length_min": round(float(ln.min()), 6), "xyz_length_max": round(float(ln.max()), 6)}
            good = row["finite"] and abs(row["xyz_length_min"] - 1) <= 1e-3 and abs(row["xyz_length_max"] - 1) <= 1e-3
            if attr == "TANGENT":
                row["w_values"] = sorted(set(float(v) for v in np.unique(a_[:, 3])))
                good = good and set(row["w_values"]) <= {1.0, -1.0}
            tan_ok &= good
            tan_rows["%s/%d/%s" % (mesh.get("name"), pi, attr)] = row
rule("tangents", tan_ok, **tan_rows)


# ID renders at Codex's two views, B007 and then B006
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


id_wood, id_leaf = emit("id_wood", (1, 0, 0)), emit("id_foliage", (0, 1, 0))
for o, m in ((trunk, id_wood), (fol, id_leaf), (trunk5, id_wood), (fol5, id_leaf)):
    o.data.materials.clear()
    o.data.materials.append(m)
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


def view_dir(down_deg, yaw_deg):
    a, y = math.radians(down_deg), math.radians(yaw_deg)
    return g2b(math.cos(a) * math.sin(y), math.sin(a), math.cos(a) * math.cos(y)).normalized()


DIRS = {"native": view_dir(39.8, 0.0), "composition": view_dir(35.7, 12.0)}
tmp = os.path.join(os.path.dirname(os.path.abspath(REP)), "_check_b007_id.png")


def seen_at(show, hide):
    for o in hide:
        o.hide_render = True
    for o in show:
        o.hide_render = False
    out = {}
    for view, d in DIRS.items():
        q = (-d).to_track_quat("-Z", "Y")
        cam.location = Vector((0, 0, 1.45)) + d * 60
        cam.rotation_euler = q.to_euler()
        sc.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(tmp)
        px = np.array(img.pixels[:]).reshape(H, W, 4)[::-1]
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
        good = share >= 0.10 and high >= 0.70 and in_crown >= 0.25
        out[view] = {"wood_share_of_tree_px": round(share, 4), "highest_wood_px_as_share_of_height": r3(high),
                     "share_of_wood_px_above_lowest_foliage_px": r3(in_crown), "pass": bool(good)}
    return out


seen6 = seen_at((trunk, fol), (trunk5, fol5))
seen5 = seen_at((trunk5, fol5), (trunk, fol))
os.remove(tmp)
rule("wood_seen", all(v["pass"] for v in seen6.values()), **seen6, b006_reported=seen5)


# B006's crown measure, reported for both
def masses(verts):
    CELL = 0.05
    cells = {tuple(c) for c in np.floor(verts / CELL).astype(int)}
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
    return {"cells": len(cells), "groups": len(groups), "largest_share": r3(groups[0] / len(cells))}


report["foliage_masses_0_05_m_cells"] = {"b007": masses(fv), "b006": masses(world_verts(fol5))}

res = "PASS" if all(r["pass"] for r in rules.values()) else "FAIL"
json.dump({"glb": os.path.basename(GLB), "sha256": hashlib.sha256(open(GLB, "rb").read()).hexdigest(),
           "result": res, "rules": rules, "reported": report}, open(REP, "w"), indent=1)
print("CHECK_B007", res, {k: v["pass"] for k, v in rules.items()})
sys.exit(0 if res == "PASS" else 1)
