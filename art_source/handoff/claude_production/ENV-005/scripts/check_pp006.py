"""ENV-005 PP006 camp pine check (Fable). Reads the exported GLB in a fresh Blender scene and rules on what
Codex's dispatch at e5d5585 asks of the tree, against PP005's GLB for clearance, light, hooks and the fans PP006
changes, and against PP003's GLB for what is held (wood, palette, footprint, trunk exposure). It shares no code
with build_pine_pp006.py. The limits marked "declared" were written in coordination/claude_production.md before
the first PP006 build; none was moved after a build was measured.

  blender -b --factory-startup --python-exit-code 1 -P check_pp006.py -- <pine_pp006.glb> <check_pp006.json> <pine_pp006_build_info.json> <pine_pp003.glb> <pine_pp005.glb> <pine_pp005_build_info.json> <check_pp005.json>

check_pp005.json gives PP004's liner pixels in the low view (the liners rule is a share of PP004's, as declared).

Rules (exit 1 and result FAIL if any fails). Unchanged from check_pp005.py with PP006 in PP005's place and PP005
in PP004's: parts, budget (at most 85,000 triangles), axes, vectors (no tangents), same (PP003's trunk mesh, palette
and bark images and both materials, value for value), trunk, collider, foot, colours, size (top 2.92 to 2.98 m),
envelope (crest 245 to 262 px, lowest pixel 5 to 40 px, 1.90 to 2.15 m wide, in the native projection), fringe (at
most 3.0 % of the native shape narrower than 10 cm), shells (55 to 110 closed pieces facing outwards, as many as the
builder records), footprint (no sector of 15 degrees more than 0.005 m beyond PP003's reach, plan box within
PP003's plus 0.005 m), exposure (visible trunk px in each of five views no more than PP003's, trunk px PP003 hides
and this tree shows at most 2 % of PP003's), tips (3 to 5 on every hero fan), backings (at most 1 % of the outline
in the native and composition views). Changed or new, all declared:
  clearance  against PP005, 0.001 m for rounding, the exact ring 0.320 to 0.838 m: the lowest foliage not below
             PP005's; over the ring no sector of 15 degrees lower than PP005's; the 1.35 m figure reaches the foliage
             at none of the 72 places; the 1.40 m figure no deeper than into PP005 at any place
  light      key side lead on upward faces at least 0.080, far side upward faces at most 0.168 (PP004's 0.158 plus
             0.010, PP005's limit kept as a number), upward faces at least 0.15 lighter than downward ones, at most
             15 % of the area lighter than 0.85, at most 0.5 % of inner edges with a step over 0.30
  liners     liner px in the low view at most half of PP004's (from check_pp005.json)
  hooks      PP005's six, none new and none changed
  sweep      on every fan the build info lists as swept (the central front sprays of tiers 1 to 3), the longest tip
             is not the middle one (the tip whose rim point lies nearest the fan's axis) and is at least 1.4 times
             the shortest, by free length beyond the palm's rim
  ends       each swept fan's lowest point, read from the GLB by the build info's triangle counts, no more than
             0.010 m below the same fan's in PP005 (no central drip)

Reported and not ruled on: as check_pp005.py, with PP005's figures beside PP006's; in the side and reverse views,
the newly visible trunk px inside Codex's windows (side: right -0.091 to +0.118 m, up +0.513 to +0.736 m from the
pivot, right = Blender +Y; reverse: right -0.073 to -0.002 m, up +0.451 to +0.513 m, right = Blender -X), for
PP006 and PP005. The warm frame's share over luma 120 (declared at 12.9 % or more) is measured from the warm native
render by pp006_colour_compare.py, not here.

The ID renders: Cycles, emission only (wood red, crown green, crown seen from behind blue, background black),
1 sample per pixel, 225 px per metre, orthographic, 900 by 900 px. The kind renders colour the crown by the build
info's triangle ranges (fans, bell and sleeve green, backings blue, liners magenta, wood red).
"""
import bpy, sys, os, json, math, hashlib, struct
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, REP, INFO, REF, REF4, INFO4, CHECK4 = argv[:7]     # REF: PP003; REF4: PP005; CHECK4: check_pp005.json
STEM = "PP006"
COLLIDER, FIG_D, FIG_H, HEAD_R, BODY_R = 0.32, 0.579, 1.35, 0.27, 0.259
THIN_MAX = 0.03
CLEAR_TOL = 0.001            # metres: rounding, not room to be worse
FOOT_TOL = 0.005             # metres
SHELLS = (55, 110)
NEW_WOOD_MAX = 0.02          # newly visible wood px as a share of PP003's visible wood px, in every view
WOOD_OVER_MAX = 0.0          # visible wood px no more than PP003's, in every view (declared before the build)
KEY_LEAD = 0.080             # the key side's least lead on upward faces (declared; PP003 0.088, PP005 0.061)
FAR_MAX = 0.168             # upward faces on the far side no brighter than this (declared; PP005 0.143)
TOP_LIMITS = (2.92, 2.98)    # metres (declared)
TIPS = (3, 5)                # tips on every hero fan (declared)
BACK_EDGE_MAX = 0.01         # outline px whose nearest surface is a backing, native and composition (declared)
LINER_SHARE_MAX = 0.5        # liner px in the low view as a share of PP004's (declared)
TIP_RATIO = 1.4             # swept fans: the longest tip at least this times the shortest (declared)
END_DROP_MAX = 0.010        # swept fans: lowest point no more than this below PP005's (declared)
HOOKS_MAX = 6                # PP005's six, none new, none changed (declared)
rules = {}


def rule(name, ok, **detail):
    rules[name] = {"pass": bool(ok), "detail": detail}


def r3(v):
    return round(float(v), 3)


def finish():
    res = "PASS" if all(r["pass"] for r in rules.values()) else "FAIL"
    json.dump({"glb": os.path.basename(GLB), "sha256": hashlib.sha256(open(GLB, "rb").read()).hexdigest(),
               "compared_with": os.path.basename(REF), "compared_with_sha256": hashlib.sha256(open(REF, "rb").read()).hexdigest(),
               "also_compared_with": os.path.basename(REF4), "also_compared_with_sha256": hashlib.sha256(open(REF4, "rb").read()).hexdigest(),
               "result": res, "rules": rules, "reported": report}, open(REP, "w"), indent=1)
    print("CHECK_%s" % STEM, res, {k: v["pass"] for k, v in rules.items()})
    sys.exit(0 if res == "PASS" else 1)



def read_glb(path):
    """the file's JSON and its binary chunk"""
    raw = open(path, "rb").read()
    jlen = struct.unpack("<I", raw[12:16])[0]
    b0 = 20 + jlen
    blen = struct.unpack("<I", raw[b0:b0 + 4])[0]
    return json.loads(raw[20:b0]), raw[b0 + 8:b0 + 8 + blen]


def accessor(gj, blob, i):
    a = gj["accessors"][i]
    bv = gj["bufferViews"][a["bufferView"]]
    n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    dt = np.dtype({5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]])
    assert bv.get("byteStride") in (None, n * dt.itemsize), "interleaved buffer view"
    return np.frombuffer(blob, dtype=dt, count=a["count"] * n, offset=bv.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(a["count"], n)


def stored(gj, blob, node_name):
    """a mesh node's arrays as the file stores them: attribute name -> array, and "indices"; primitives joined"""
    node = next(n for n in gj["nodes"] if n.get("name") == node_name)
    out, base = {}, 0
    for prim in gj["meshes"][node["mesh"]]["primitives"]:
        for k, i in prim["attributes"].items():
            out.setdefault(k, []).append(accessor(gj, blob, i))
        out.setdefault("indices", []).append(accessor(gj, blob, prim["indices"]).astype(np.int64) + base)
        base += gj["accessors"][prim["attributes"]["POSITION"]]["count"]
    return {k: np.concatenate(v) for k, v in out.items()}


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    return list(bpy.data.objects)


def arrays(o):
    me = o.data
    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    me.calc_loop_triangles()
    m = len(me.loop_triangles)
    vi = np.empty(m * 3, dtype=np.int32)
    li = np.empty(m * 3, dtype=np.int32)
    me.loop_triangles.foreach_get("vertices", vi)
    me.loop_triangles.foreach_get("loops", li)
    uv = np.empty(len(me.loops) * 2)
    me.uv_layers[0].data.foreach_get("uv", uv)
    return co.reshape(n, 3), vi.reshape(m, 3), uv.reshape(-1, 2)[li.reshape(m, 3)]


def weld(v):
    key = {}
    return np.array([key.setdefault(tuple(np.round(p, 5)), len(key)) for p in v], dtype=np.int64)


def pieces(wvi):
    parent = np.arange(int(wvi.max()) + 1)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for t in wvi:
        a, b, c = find(t[0]), find(t[1]), find(t[2])
        parent[b] = a
        parent[c] = a
    return np.array([find(t[0]) for t in wvi])


def cut(v, vi, z):
    """the cut through a mesh at height z: the points where its edges cross, in plan"""
    out = []
    zz = v[vi][:, :, 2]
    for t in np.nonzero((zz.min(1) < z) & (zz.max(1) > z))[0]:
        for a, b in ((0, 1), (1, 2), (2, 0)):
            pa, pb = v[vi[t, a]], v[vi[t, b]]
            if (pa[2] - z) * (pb[2] - z) < 0:
                out.append((pa + (z - pa[2]) / (pb[2] - pa[2]) * (pb - pa))[:2])
    return np.array(out)


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float)


def image_bytes(mat_name):
    m = next(m for m in bpy.data.materials if m.name.split(".")[0] == mat_name)
    img = next(n.image for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image)
    w, h = img.size
    return np.round(np.array(img.pixels[:]).reshape(h, w, 4)[:, :, :3] * 255), img.colorspace_settings.name


hx = lambda c: "%02X%02X%02X" % tuple(int(round(v)) for v in c)


def clear_measures(cv, cvi, fig_h):
    """the foliage against a figure stood at 72 places, and its lowest height over the ring the figure stands on"""
    pts = np.vstack([cv, cv[cvi].mean(1)])
    deep = []
    for k in range(72):
        a = math.radians(5.0 * k)
        cx, cy = FIG_D * math.cos(a), FIG_D * math.sin(a)
        d = np.hypot(pts[:, 0] - cx, pts[:, 1] - cy)
        body = np.where(pts[:, 2] <= fig_h - HEAD_R, np.minimum(BODY_R - d, (fig_h - HEAD_R) - pts[:, 2] + HEAD_R), -1.0)
        hd = HEAD_R - np.sqrt(d * d + (pts[:, 2] - (fig_h - HEAD_R)) ** 2)
        deep.append(float(max(body.max(), hd.max(), 0.0)))
    pr = np.hypot(pts[:, 0], pts[:, 1])
    ring = (pr >= FIG_D - BODY_R) & (pr <= FIG_D + BODY_R)
    paz = (np.degrees(np.arctan2(pts[:, 1], pts[:, 0])) % 360 // 15).astype(int)
    ring_low = [float(pts[ring & (paz == k), 2].min()) if (ring & (paz == k)).any() else None for k in range(24)]
    return np.array(deep), ring_low


def figure_report(deep):
    return {"deepest_m": r3(deep.max()), "places_with_any": int((deep > 0.0).sum()), "places_with_more_than_0_04_m": int((deep > 0.04).sum()),
            "places_clear": int((deep <= 0.0).sum()), "median_depth_m": r3(np.median(deep))}


def ring_report(ring_low):
    vals = [v for v in ring_low if v is not None]
    if not vals:                                   # no foliage over the ring at all
        return {"ring_m": [r3(FIG_D - BODY_R), r3(FIG_D + BODY_R)], "least": None, "median": None, "greatest": None,
                "by_sector_of_15_deg": [None] * len(ring_low)}
    return {"ring_m": [r3(FIG_D - BODY_R), r3(FIG_D + BODY_R)], "least": r3(min(vals)), "median": r3(np.median(vals)),
            "greatest": r3(max(vals)), "by_sector_of_15_deg": [None if v is None else r3(v) for v in ring_low]}


def quarters_low(cv):
    return {name: r3(cv[sel, 2].min()) if sel.any() else None for name, sel in (
        ("front_left", (cv[:, 0] < 0) & (cv[:, 1] < 0)), ("front_right", (cv[:, 0] >= 0) & (cv[:, 1] < 0)),
        ("back_left", (cv[:, 0] < 0) & (cv[:, 1] >= 0)), ("back_right", (cv[:, 0] >= 0) & (cv[:, 1] >= 0)))}


BANDS = (1.20, 1.50, 1.80, 2.10, 2.40, 2.70)


def band_widths(cv):
    """the crown's extent along x in bands 0.15 m deep about the heights of BANDS"""
    out = {}
    for z in BANDS:
        sel = np.abs(cv[:, 2] - z) <= 0.075
        out["%.2f" % z] = r3(cv[sel, 0].max() - cv[sel, 0].min()) if sel.any() else 0.0
    return out


def material_response(gj):
    """bark and foliage materials without their names and texture slots: factors and extensions"""
    out = {}
    for m in gj["materials"]:
        role = "bark" if m["name"].endswith("_bark") else "foliage" if m["name"].endswith("_foliage") else m["name"]
        q = json.loads(json.dumps(m))
        q.pop("name", None)
        for tex in ("baseColorTexture", "metallicRoughnessTexture"):
            q.get("pbrMetallicRoughness", {}).pop(tex, None)
        out[role] = q
    return out


def plan_reach(c):
    """the crown's greatest distance from the axis in plan, by sector of 15 degrees"""
    az = (np.degrees(np.arctan2(c[:, 1], c[:, 0])) % 360 // 15).astype(int)
    r = np.hypot(c[:, 0], c[:, 1])
    return np.array([r[az == k].max() if (az == k).any() else 0.0 for k in range(24)])


def above(c, ci, z=2.46):
    """the crown above a height: vertices, the area of the triangles whose middle is above it, and the top"""
    t = c[ci]
    a = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2
    sel = t[:, :, 2].mean(1) > z
    return {"height_m": z, "vertices": int((c[:, 2] > z).sum()), "area_m2": r3(a[sel].sum()),
            "share_of_crown_area": round(float(a[sel].sum() / a.sum()), 4), "top_m": r3(c[:, 2].max())}


# ---------------------------------------------------------------- ID renders: wood red, crown green, black behind
VIEW_LIST = ("native", "comp", "side", "reverse", "low")
NAT, K = 112.5, 2
PPM = NAT * K
W, H = 900, 900                      # 4.0 m by 4.0 m of screen
MID_UP = 1.15                        # native: the frame's middle is this many metres of screen above the pivot
ANG = math.radians(39.8)


def view_dir(down_deg, yaw_deg):
    """unit vector from the tree towards the camera, in Blender axes: yaw turns the camera from Godot +Z towards +X"""
    a, y = math.radians(down_deg), math.radians(yaw_deg)
    return Vector((math.cos(a) * math.sin(y), -math.cos(a) * math.cos(y), math.sin(a))).normalized()


def view_frame(name):
    """the direction towards the camera and the point in the frame's middle"""
    if name == "native":
        return view_dir(39.8, 0.0), Vector((0, math.sin(ANG), math.cos(ANG))) * MID_UP
    d = {"comp": view_dir(35.7, 12.0), "side": view_dir(39.8, 90.0), "reverse": view_dir(39.8, 180.0),
         "low": (Vector((4, -8, 4)) - Vector((0, 0, 2.4))).normalized()}[name]
    return d, Vector((0, 0, 1.45))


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


def id_masks(trunk_o, crown_o, tag):
    """the wood, crown and crown-seen-from-behind masks from every view, row 0 at the top. Replaces the two meshes'
    materials."""
    s = bpy.context.scene
    trunk_o.data.materials.clear()
    trunk_o.data.materials.append(emit("id_wood", (1, 0, 0)))
    crown_o.data.materials.clear()
    crown_o.data.materials.append(emit("id_crown", (0, 1, 0)))
    nt_ = crown_o.data.materials[0].node_tree           # a crown face seen from behind is blue, not green
    g, mix = nt_.nodes.new("ShaderNodeNewGeometry"), nt_.nodes.new("ShaderNodeMixRGB")
    mix.inputs[1].default_value, mix.inputs[2].default_value = (0, 1, 0, 1), (0, 0, 1, 1)
    nt_.links.new(g.outputs["Backfacing"], mix.inputs[0])
    nt_.links.new(mix.outputs[0], nt_.nodes["Emission"].inputs[0])
    world = bpy.data.worlds.new("black")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
    s.world = world
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = 1
    s.cycles.use_denoising = False
    s.cycles.pixel_filter_type = "BOX"
    s.cycles.filter_width = 0.01
    s.view_settings.view_transform = "Standard"
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.render.resolution_x, s.render.resolution_y = W, H
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = W / PPM
    cam.data.clip_end = 400
    s.collection.objects.link(cam)
    s.camera = cam
    out = {}
    for name in VIEW_LIST:
        d, mid = view_frame(name)
        cam.location = mid + d * 60
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        tmp = os.path.join(os.path.dirname(os.path.abspath(REP)), "_check_pp006_id_%s_%s.png" % (tag, name))
        s.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(tmp)
        px = np.array(img.pixels[:]).reshape(H, W, 4)[::-1]
        bpy.data.images.remove(img)
        os.remove(tmp)
        out[name] = (px[:, :, 0] > 0.5, (px[:, :, 1] > 0.5) | (px[:, :, 2] > 0.5), px[:, :, 2] > 0.5)
    return out


KIND_VIEWS = ("native", "comp", "low")
KIND_RGB = {"fan": (0, 1, 0), "bell": (0, 1, 0), "sleeve": (0, 1, 0), "backing": (0, 0, 1), "liner": (1, 0, 1)}


def ranges_of(info):
    """the crown's triangles by kind, in stored order: from the build info's ranges, or from PP005's counts"""
    if "crown_triangle_ranges" in info:
        return [(q["kind"], q["from"], q["to"], q["first_triangle_middle_m"]) for q in info["crown_triangle_ranges"]]
    out, t0 = [], 0
    for kd, n in (("fan", info["fan_tris"]), ("backing", info["backing"]["triangles"]), ("bell", info["bell"]["triangles"]),
                  ("liner", info["liner_tris"]), ("sleeve", info["sleeve_tris"])):
        out.append((kd, t0, t0 + n, None))
        t0 += n
    return out


def kind_masks(trunk_o, crown_o, info, tag):
    """the crown's kinds seen from three views: wood, foliage of fans, bell and sleeve, backings, liners. Also how
    far the middle of each kind's first triangle is from the build info's record (metres). None, None when the
    build info's ranges do not cover the crown's triangles: then the kinds cannot be found."""
    me = crown_o.data
    rng_ = ranges_of(info)
    n = len(me.polygons)
    if rng_[-1][2] != n or rng_[0][1] != 0 or any(rng_[i][2] != rng_[i + 1][1] for i in range(len(rng_) - 1)):
        print("CHECK_PP006 the build info's ranges do not cover the crown:", rng_[-1][2], n)
        return None, None
    kinds = list(dict.fromkeys(k for k, _, _, _ in rng_))
    me.materials.clear()
    for k in kinds:
        me.materials.append(emit("kind_" + k, KIND_RGB[k]))
    idx = np.zeros(n, dtype=np.int32)
    off = []
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    for k, a, b, mid in rng_:
        idx[a:b] = kinds.index(k)
        if mid is not None:
            off.append(float(np.linalg.norm(co[list(me.polygons[a].vertices)].mean(0) - np.array(mid))))
    me.polygons.foreach_set("material_index", idx)
    trunk_o.data.materials.clear()
    trunk_o.data.materials.append(emit("kind_wood", (1, 0, 0)))
    s = bpy.context.scene
    cam = s.camera
    out = {}
    for name in KIND_VIEWS:
        d, mid = view_frame(name)
        cam.location = mid + d * 60
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        tmp = os.path.join(os.path.dirname(os.path.abspath(REP)), "_check_pp006_kind_%s_%s.png" % (tag, name))
        s.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(tmp)
        px = np.array(img.pixels[:]).reshape(H, W, 4)[::-1]
        bpy.data.images.remove(img)
        os.remove(tmp)
        r, g, b = px[:, :, 0] > 0.5, px[:, :, 1] > 0.5, px[:, :, 2] > 0.5
        out[name] = {"wood": r & ~g & ~b, "fan": g & ~r & ~b, "backing": b & ~r & ~g, "liner": r & b & ~g}
    return out, (max(off) if off else None)


def outline_share(km):
    """the crown's outline px (foliage px beside a px with no foliage, 4-connected) whose nearest surface is a backing"""
    fol = km["fan"] | km["backing"] | km["liner"]
    pad = np.pad(fol, 1)
    edge = fol & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    return int(edge.sum()), int((edge & km["backing"]).sum())


def light_of(cv_, cvi_, cuv_, pal_w):
    """the palette column of every crown triangle, and its means on upward faces on the key and far sides"""
    val_ = np.clip((cuv_[:, :, 0].mean(1) * pal_w - 0.5) / (pal_w - 1), 0.0, 1.0)
    nrm_ = np.cross(cv_[cvi_[:, 1]] - cv_[cvi_[:, 0]], cv_[cvi_[:, 2]] - cv_[cvi_[:, 0]])
    area_ = np.linalg.norm(nrm_, axis=1) / 2.0
    nz_ = nrm_[:, 2] / np.maximum(2.0 * area_, 1e-12)
    mid_ = cv_[cvi_].mean(1)
    taz_ = np.degrees(np.arctan2(mid_[:, 1], mid_[:, 0])) % 360
    side_ = lambda az0: np.abs((taz_ - az0 + 180) % 360 - 180) <= 60
    wm_ = lambda sel: float((val_[sel] * area_[sel]).sum() / area_[sel].sum())
    up_ = nz_ > 0.2
    return wm_(up_ & side_(221.0)), wm_(up_ & side_(41.0))


report = {}
# ---------------------------------------------------------------- PP005, the base of this revision
info4 = json.load(open(INFO4))
load(REF4)
r4mesh = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
r4cv, r4cvi, r4cuv = arrays(r4mesh["ENV005_Pine_PP005_Crown"])
r4deep, r4ring = clear_measures(r4cv, r4cvi, FIG_H)
r4deep140, _ = clear_measures(r4cv, r4cvi, 1.40)
r4low = float(r4cv[:, 2].min())
r4tri = int(sum(len(p.vertices) - 2 for o in r4mesh.values() for p in o.data.polygons))
r4pal, _ = image_bytes("pine_pp005_foliage")
r4lit, r4far = light_of(r4cv, r4cvi, r4cuv, r4pal.shape[1])
r4masks = id_masks(r4mesh["ENV005_Pine_PP005_Trunk"], r4mesh["ENV005_Pine_PP005_Crown"], "pp005")
r4kinds, _ = kind_masks(r4mesh["ENV005_Pine_PP005_Trunk"], r4mesh["ENV005_Pine_PP005_Crown"], info4, "pp005")

# ---------------------------------------------------------------- PP003, the default tree
rgj, rblob = read_glb(REF)
load(REF)
rmesh = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
rtv, rtvi, _ = arrays(rmesh["ENV005_Pine_PP003_Trunk"])
rcv, rcvi, _ = arrays(rmesh["ENV005_Pine_PP003_Crown"])
rpal, _ = image_bytes("pine_pp003_foliage")
rbark, _ = image_bytes("pine_pp003_bark")
rtri = int(sum(len(p.vertices) - 2 for o in rmesh.values() for p in o.data.polygons))
rdeep, rring = clear_measures(rcv, rcvi, FIG_H)
rdeep140, _ = clear_measures(rcv, rcvi, 1.40)
rlow = float(rcv[:, 2].min())
rsize = rcv.max(0) - rcv.min(0)
rbands = band_widths(rcv)
rmasks = id_masks(rmesh["ENV005_Pine_PP003_Trunk"], rmesh["ENV005_Pine_PP003_Crown"], "pp003")

# ---------------------------------------------------------------- PP006
gj, blob = read_glb(GLB)
extras = {k: len(gj[k]) for k in ("cameras", "skins", "animations") if gj.get(k)}
if gj.get("extensions", {}).get("KHR_lights_punctual"):
    extras["lights"] = len(gj["extensions"]["KHR_lights_punctual"].get("lights", []))
objs = load(GLB)
sc = bpy.context.scene
roots = [o for o in objs if o.parent is None]
meshes = {o.name: o for o in objs if o.type == "MESH"}
trunk = meshes.get("ENV005_Pine_%s_Trunk" % STEM)
crown = meshes.get("ENV005_Pine_%s_Crown" % STEM)
mats = {n: [s.material.name.split(".")[0] for s in o.material_slots] for n, o in meshes.items()}
BARK_MAT, FOL_MAT = "pine_pp006_bark", "pine_pp006_foliage"
ident = all(max(abs(o.matrix_world[i][j] - (i == j)) for i in range(4) for j in range(4)) < 1e-6 for o in objs)
ok_parts = (len(roots) == 1 and roots[0].name == "ENV005_Pine_%s" % STEM and len(meshes) == 2 and len(objs) == 3
            and trunk is not None and crown is not None and mats.get(trunk.name if trunk else "") == [BARK_MAT]
            and mats.get(crown.name if crown else "") == [FOL_MAT] and ident and not extras)
rule("parts", ok_parts, roots=[o.name for o in roots], meshes=mats, objects=len(objs), identity_transforms=ident,
     cameras_lights_skins_animations=extras)
if not ok_parts:
    finish()
tri = {n: int(sum(len(p.vertices) - 2 for p in o.data.polygons)) for n, o in meshes.items()}
rule("budget", 55000 <= sum(tri.values()) <= 85000, triangles=tri, total=sum(tri.values()), pp005_total=r4tri, pp003_total=rtri)

# axes and vectors, from the file as stored
moved = [n.get("name", "?") for n in gj["nodes"] if any(k in n for k in ("rotation", "scale", "translation", "matrix"))]
st = {n: stored(gj, blob, "ENV005_Pine_%s_%s" % (STEM, n)) for n in ("Trunk", "Crown")}
ally = np.concatenate([st[n]["POSITION"][:, 1] for n in st])
tpos, tidx = st["Trunk"]["POSITION"].astype(float), st["Trunk"]["indices"].reshape(-1, 3)
# the wood's cut a millimetre above the ground plane (glTF y = 0.001): does it enclose the origin?
gcut = []
for t in tidx:
    for a, b in ((0, 1), (1, 2), (2, 0)):
        pa, pb = tpos[t[a]], tpos[t[b]]
        if (pa[1] - 0.001) * (pb[1] - 0.001) < 0:
            q = pa + (0.001 - pa[1]) / (pb[1] - pa[1]) * (pb - pa)
            gcut.append((q[0], q[2]))
gcut = np.array(gcut) if gcut else np.zeros((0, 2))
gaz = np.degrees(np.arctan2(gcut[:, 1], gcut[:, 0])) % 360 if len(gcut) else np.zeros(0)
sectors_with_wood = int(len(set((gaz // 30).astype(int).tolist())))
rule("axes", not moved and 2.90 <= ally.max() <= 3.00 and -0.08 <= ally.min() <= -0.03 and sectors_with_wood == 12,
     nodes_with_a_transform=moved, greatest_y_m=r3(ally.max()), least_y_m=r3(ally.min()),
     sectors_of_30_deg_with_wood_round_the_origin_at_the_ground=sectors_with_wood,
     least_and_greatest_wood_radius_at_the_ground_m=[r3(np.hypot(gcut[:, 0], gcut[:, 1]).min()), r3(np.hypot(gcut[:, 0], gcut[:, 1]).max())] if len(gcut) else None)

vec = {}
vec_ok = True
for n, a in st.items():
    nl = np.linalg.norm(a["NORMAL"].astype(float), axis=1)
    q = {"vertices": int(len(a["POSITION"])), "positions_finite": bool(np.isfinite(a["POSITION"]).all()),
         "normals_finite": bool(np.isfinite(a["NORMAL"]).all()), "texture_coordinates_finite": bool(np.isfinite(a["TEXCOORD_0"]).all()),
         "normals_off_unit_length": int((np.abs(nl - 1.0) > 1e-3).sum()), "has_tangents": "TANGENT" in a}
    ok = q["positions_finite"] and q["normals_finite"] and q["texture_coordinates_finite"] and q["normals_off_unit_length"] == 0
    if "TANGENT" in a:
        tg = a["TANGENT"].astype(float)
        tl = np.linalg.norm(tg[:, :3], axis=1)
        dot = np.abs(np.einsum("ij,ij->i", tg[:, :3], a["NORMAL"].astype(float)))
        q.update(tangents_not_finite=int((~np.isfinite(tg).all(1)).sum()), tangents_off_unit_length=int((np.abs(tl - 1.0) > 1e-3).sum()),
                 tangents_of_zero_length=int((tl < 1e-6).sum()), tangents_not_perpendicular=int((dot > 1e-3).sum()),
                 tangent_signs_not_1=int((np.abs(np.abs(tg[:, 3]) - 1.0) > 1e-6).sum()))
        ok = ok and not (q["tangents_not_finite"] or q["tangents_off_unit_length"] or q["tangents_not_perpendicular"] or q["tangent_signs_not_1"])
    vec[n] = q
    vec_ok = vec_ok and ok
rst = {n: stored(rgj, rblob, "ENV005_Pine_PP003_%s" % n) for n in ("Trunk", "Crown")}
rtg = rst["Crown"].get("TANGENT")
vec["pp003_crown_tangents_of_zero_length"] = int((np.linalg.norm(rtg[:, :3].astype(float), axis=1) < 1e-6).sum()) if rtg is not None else None
rule("vectors", vec_ok, **vec)

# same: what Codex asked to keep
same = {}
for k in ("POSITION", "NORMAL", "TEXCOORD_0", "indices"):
    a, b = st["Trunk"][k], rst["Trunk"][k]
    same["trunk_" + k.lower() + "_greatest_difference"] = float(np.abs(a.astype(float) - b.astype(float)).max()) if a.shape == b.shape else None
pal, pal_cs = image_bytes(FOL_MAT)
bark, bark_cs = image_bytes(BARK_MAT)
same["palette_px_that_differ"] = int((pal != rpal).any(2).sum()) if pal.shape == rpal.shape else None
same["bark_px_that_differ"] = int((bark != rbark).any(2).sum()) if bark.shape == rbark.shape else None
mr, rmr = material_response(gj), material_response(rgj)
same["materials_equal"] = mr == rmr
same["materials"] = mr
same_ok = (all(same["trunk_" + k + "_greatest_difference"] is not None and same["trunk_" + k + "_greatest_difference"] <= 1e-6
               for k in ("position", "normal", "texcoord_0", "indices"))
           and same["palette_px_that_differ"] == 0 and same["bark_px_that_differ"] == 0 and same["materials_equal"])
rule("same", same_ok, **same)

tv, tvi, tuv = arrays(trunk)
cv, cvi, cuv = arrays(crown)
mn, mx = np.minimum(tv.min(0), cv.min(0)), np.maximum(tv.max(0), cv.max(0))
csize = cv.max(0) - cv.min(0)
rule("size", TOP_LIMITS[0] <= mx[2] <= TOP_LIMITS[1] and 1.90 <= csize[0] <= 2.15 and 1.90 <= csize[1] <= 2.15 and -0.08 <= tv[:, 2].min() <= -0.03,
     top_m=r3(mx[2]), top_limits_m=list(TOP_LIMITS), crown_across_m=[r3(csize[0]), r3(csize[1])], wood_lowest_m=r3(tv[:, 2].min()),
     bounds_min_m=[r3(v) for v in mn], bounds_max_m=[r3(v) for v in mx], pp003_crown_across_m=[r3(rsize[0]), r3(rsize[1])])

twv = weld(tv)[tvi]
tp = pieces(twv)


def loops_at(z):
    """how many closed loops the wood's cut at height z has (edges followed through the welded mesh)"""
    zz = tv[tvi][:, :, 2]
    link = {}
    for t in np.nonzero((zz.min(1) < z) & (zz.max(1) > z))[0]:
        ks = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            if (tv[tvi[t, a], 2] - z) * (tv[tvi[t, b], 2] - z) < 0:
                ks.append((min(twv[t, a], twv[t, b]), max(twv[t, a], twv[t, b])))
        if len(ks) == 2:
            link.setdefault(ks[0], []).append(ks[1])
            link.setdefault(ks[1], []).append(ks[0])
    seen, n, closed = set(), 0, True
    for k in link:
        if k in seen:
            continue
        n += 1
        stack = [k]
        while stack:
            q = stack.pop()
            if q in seen:
                continue
            seen.add(q)
            closed = closed and len(link[q]) == 2
            stack.extend(link[q])
    return n, closed


heights = [round(0.05 + 0.05 * i, 2) for i in range(20)]
tr = []
for z in heights:
    n, closed = loops_at(z)
    c = cut(tv, tvi, z)
    mid = [(c[:, 0].min() + c[:, 0].max()) / 2, (c[:, 1].min() + c[:, 1].max()) / 2] if len(c) else [9, 9]
    tr.append({"height_m": z, "loops": n, "closed": bool(closed), "middle_m": [r3(mid[0]), r3(mid[1])],
               "mean_radius_m": r3(np.hypot(c[:, 0] - mid[0], c[:, 1] - mid[1]).mean()) if len(c) else 0.0})
ok_trunk = (len(set(tp.tolist())) == 1
            and all(q["loops"] == 1 and q["closed"] and abs(q["middle_m"][0]) <= 0.03 and abs(q["middle_m"][1]) <= 0.03 for q in tr))
rule("trunk", ok_trunk, wood_pieces=len(set(tp.tolist())), cuts=tr)

rad = np.hypot(tv[:, 0], tv[:, 1])
def ring_mean(z):
    """the mean distance from the axis of the wood's cut at height z; 0 where there is no wood"""
    c = cut(tv, tvi, z)
    return float(np.hypot(c[:, 0], c[:, 1]).mean()) if len(c) else 0.0


knee = {("%.2f" % z): r3(ring_mean(z)) for z in (0.35, 0.45, 0.55)}
report["gap_between_bark_and_collider_at_knee_m"] = {k: r3(COLLIDER - v) for k, v in knee.items()}
rule("collider", rad.max() <= COLLIDER and all(0.17 <= v <= 0.24 for v in knee.values()),
     greatest_wood_radius_m=r3(rad.max()), collider_radius_m=COLLIDER, mean_radius_at_knee_m=knee)


def sector_reach(z):
    c = cut(tv, tvi, z)
    if not len(c):
        return np.zeros(24)
    az = (np.degrees(np.arctan2(c[:, 1], c[:, 0])) % 360 // 15).astype(int)
    r = np.hypot(c[:, 0], c[:, 1])
    return np.array([r[az == k].max() if (az == k).any() else 0.0 for k in range(24)])


steps = [0.0, 0.05, 0.12, 0.22, 0.34, 0.45]
reach = np.array([sector_reach(z if z > 0 else 0.001) for z in steps])
falls = bool((np.diff(reach, axis=0) <= 0.003).all())
ring06 = max(ring_mean(0.60), 1e-9)
foot = {"heights_m": steps, "mean_reach_m": [r3(v) for v in reach.mean(1)], "least_reach_at_ground_m": r3(reach[0].min()),
        "greatest_reach_at_ground_m": r3(reach[0].max()), "greatest_over_least_at_ground": r3(reach[0].max() / max(reach[0].min(), 1e-9)),
        "mean_radius_at_0_60_m": r3(ring06), "least_at_ground_over_radius_at_0_60": r3(reach[0].min() / ring06),
        "every_sector_falls_or_holds": falls, "greatest_rise_between_steps_m": r3(np.diff(reach, axis=0).max())}
rule("foot", falls and reach[0].min() >= 1.25 * ring06 and reach[0].max() <= 1.15 * reach[0].min(), **foot)

# clearance
head = (tv[:, 2] >= 0.80) & (tv[:, 2] <= 1.45)
wood_head = float(rad[head].max()) if head.any() else 0.0
cuts_r = {}
for z in [round(0.80 + 0.05 * i, 2) for i in range(14)]:
    c = cut(tv, tvi, z + (1e-6 if z == 0.80 else -1e-6 if z == 1.45 else 0.0))
    cuts_r["%.2f" % z] = r3(np.hypot(c[:, 0], c[:, 1]).max()) if len(c) else 0.0
wood_cut = max(cuts_r.values())
cmid = cv[cvi].mean(1)
low = float(cv[:, 2].min())
deep, ring_low = clear_measures(cv, cvi, FIG_H)
deep140, _ = clear_measures(cv, cvi, 1.40)
report["lowest_foliage_over_the_figures_ring_m"] = {"pp006": ring_report(ring_low), "pp005": ring_report(r4ring), "pp003": ring_report(rring)}
report["lowest_foliage_m_by_quarter_of_plan"] = {"pp006": quarters_low(cv), "pp005": quarters_low(r4cv), "pp003": quarters_low(rcv)}
report["figure_1_35_m_against_pp003"] = {"pp006": figure_report(deep), "pp003": figure_report(rdeep)}
# every tested angle, against PP005: each of the 72 places for both figures, and each sector of 15 degrees over the ring
worse135 = deep - r4deep                           # how much deeper than PP005's at the same place
worse140 = deep140 - r4deep140
sector_drop = [None if a is None or b is None else b - a for a, b in zip(ring_low, r4ring)]       # how far below PP005's
lost = [k for k, (a, b) in enumerate(zip(ring_low, r4ring)) if (a is None) != (b is None)]
worst_drop = max([v for v in sector_drop if v is not None] or [0.0])
vals, rvals = [v for v in ring_low if v is not None], [v for v in r4ring if v is not None]
ring_least = min(vals) if vals else None           # None: no foliage over the ring at all, which fails the rule
rule("clearance", wood_head <= 0.20 and wood_cut <= 0.20 and low >= r4low - CLEAR_TOL and ring_least is not None
     and (deep > 0.0).sum() == 0
     and not lost and worst_drop <= CLEAR_TOL and worse135.max() <= CLEAR_TOL and worse140.max() <= CLEAR_TOL,
     tolerance_m=CLEAR_TOL,
     greatest_wood_radius_0_80_to_1_45_m=r3(wood_head), greatest_wood_radius_in_plane_cuts_m=r3(wood_cut), wood_radius_by_cut_m=cuts_r,
     compared_with="PP005", the_1_35_m_figure_reaches_the_foliage_at_places=int((deep > 0.0).sum()),
     lowest_foliage_m=r3(low), pp005_lowest_foliage_m=r3(r4low), pp003_lowest_foliage_m=r3(rlow),
     lowest_foliage_over_ring_m=None if ring_least is None else r3(ring_least),
     pp005_lowest_foliage_over_ring_m=r3(min(rvals)), greatest_drop_below_pp005_in_a_sector_m=round(float(worst_drop), 4),
     sectors_lower_than_pp005=int(sum(1 for v in sector_drop if v is not None and v > 0.0)),
     sectors_with_foliage_in_one_tree_only=lost,
     figure={"height_m": FIG_H, "distance_m": FIG_D, "body_radius_m": BODY_R, "head_radius_m": HEAD_R, "places": 72},
     pp006=figure_report(deep), pp005=figure_report(r4deep),
     greatest_extra_depth_over_pp005_at_a_place_m=round(float(worse135.max()), 4),
     places_deeper_than_pp005=int((worse135 > 0.0).sum()), places_shallower_than_pp005=int((worse135 < 0.0).sum()),
     figure_1_40_m={"pp006": figure_report(deep140), "pp005": figure_report(r4deep140), "pp003": figure_report(rdeep140),
                    "greatest_extra_depth_over_pp005_at_a_place_m": round(float(worse140.max()), 4),
                    "places_deeper_than_pp005": int((worse140 > 0.0).sum()), "places_shallower_than_pp005": int((worse140 < 0.0).sum()),
                    "depth_by_place_m": [r3(v) for v in deep140], "pp005_depth_by_place_m": [r3(v) for v in r4deep140]},
     depth_by_place_m=[r3(v) for v in deep], pp005_depth_by_place_m=[r3(v) for v in r4deep])

# shells
cw = weld(cv)
cwv = cw[cvi]
cp = pieces(cwv)
ids = sorted(set(cp.tolist()))
edge_n = {}
for t, pid in zip(cwv, cp):
    for a, b in ((0, 1), (1, 2), (2, 0)):
        k = (min(t[a], t[b]), max(t[a], t[b]))
        edge_n[k] = edge_n.get(k, 0) + 1
bad_edges = sum(1 for n in edge_n.values() if n != 2)
vol = {}
six = np.einsum("ij,ij->i", cv[cvi[:, 0]], np.cross(cv[cvi[:, 1]], cv[cvi[:, 2]])) / 6.0
for pid in ids:
    vol[pid] = float(six[cp == pid].sum())
inward = sum(1 for v in vol.values() if v <= 0)
sizes = sorted((int((cp == pid).sum()) for pid in ids), reverse=True)
info = json.load(open(INFO))
recorded = int(info["fan_count"]) + len(info["liners"]) + 1 + int(info["bell"]["pieces"]) + int(info["backing"]["pieces"])
rule("shells", SHELLS[0] <= len(ids) <= SHELLS[1] and len(ids) == recorded and bad_edges == 0 and inward == 0, pieces=len(ids),
     pieces_recorded_by_the_builder=recorded, edges=len(edge_n),
     edges_not_shared_by_two_triangles=bad_edges, pieces_facing_inwards=inward,
     triangles_largest_and_smallest_piece=[sizes[0], sizes[-1]], crown_volume_m3=r3(sum(vol.values())))

# colours: the embedded images, as sRGB bytes
PAL_W = pal.shape[1]
luma = pal @ np.array([0.2126, 0.7152, 0.0722])
dark = pal.reshape(-1, 3)[luma.argmin()]
light = pal.reshape(-1, 3)[luma.argmax()]
bark_mean = bark.reshape(-1, 3).mean(0)
col = {"palette_px": [int(pal.shape[1]), int(pal.shape[0])], "palette_colour_space": pal_cs, "bark_colour_space": bark_cs,
       "palette_darkest": hx(dark), "documented_darkest": "0B2627", "palette_lightest": hx(light),
       "documented_lightest": "BCD698", "bark_px": [int(bark.shape[1]), int(bark.shape[0])], "bark_mean": hx(bark_mean),
       "documented_bark_mean": "50341F"}
col_ok = (pal_cs == "sRGB" and bark_cs == "sRGB" and np.abs(dark - hexc("0B2627")).max() <= 3
          and np.abs(light - hexc("BCD698")).max() <= 3 and np.abs(bark_mean - hexc("50341F")).max() <= 6)
rec = np.array([[hexc(h) for h in row] for row in info["palette_rows_hex"]])
worst = float(np.abs(rec - pal).max()) if rec.shape == pal.shape else 999.0
grid = bark[::8, ::8].reshape(-1, 3).mean(0)
gd = float(np.abs(grid - hexc(info["bark_mean_hex_8px_grid"])).max())
col.update(build_info=os.path.basename(INFO), palette_worst_difference_from_record=worst,
           bark_mean_8px_grid=hx(grid), bark_mean_difference_from_record=round(gd, 2))
rule("colours", col_ok and worst <= 1.0 and gd <= 1.0, **col)

# light: the palette column of every crown triangle
val = np.clip((cuv[:, :, 0].mean(1) * PAL_W - 0.5) / (PAL_W - 1), 0.0, 1.0)
e1, e2 = cv[cvi[:, 1]] - cv[cvi[:, 0]], cv[cvi[:, 2]] - cv[cvi[:, 0]]
nrm = np.cross(e1, e2)
area = np.linalg.norm(nrm, axis=1) / 2.0
nz = nrm[:, 2] / np.maximum(2.0 * area, 1e-12)
taz = np.degrees(np.arctan2(cmid[:, 1], cmid[:, 0])) % 360
KEY_AZ = 221.0
side = lambda az0: np.abs((taz - az0 + 180) % 360 - 180) <= 60
wmean = lambda sel: float((val[sel] * area[sel]).sum() / area[sel].sum())
up, down = nz > 0.2, nz < -0.2
lit, far = wmean(up & side(KEY_AZ)), wmean(up & side(KEY_AZ + 180))
# neighbours inside a piece: triangles that share a welded edge
first, big, shared = {}, 0, 0
for t in range(len(cwv)):
    for a, b in ((0, 1), (1, 2), (2, 0)):
        k = (min(cwv[t, a], cwv[t, b]), max(cwv[t, a], cwv[t, b]))
        if k in first:
            shared += 1
            big += abs(val[t] - val[first[k]]) > 0.30
        else:
            first[k] = t
lt = {"key_side_azimuth_deg": KEY_AZ, "key_side_least_lead": KEY_LEAD, "upward_faces_on_key_side": r3(lit), "upward_faces_on_far_side": r3(far),
      "key_side_less_far_side": r3(lit - far), "upward_faces": r3(wmean(up)), "downward_faces": r3(wmean(down)),
      "upward_less_downward": r3(wmean(up) - wmean(down)), "area_share_lighter_than_0_85": r3(area[val > 0.85].sum() / area.sum()),
      "area_share_darker_than_0_10": r3(area[val < 0.10].sum() / area.sum()),
      "edges_compared": int(shared), "edges_with_step_over_0_30": int(big), "share_of_edges_with_step_over_0_30": round(float(big / max(shared, 1)), 5)}
lt.update(far_side_limit=FAR_MAX, pp005_upward_faces_on_key_side=r3(r4lit), pp005_upward_faces_on_far_side=r3(r4far),
          pp005_key_side_less_far_side=r3(r4lit - r4far))
rule("light", lit - far >= KEY_LEAD and far <= FAR_MAX and wmean(up) - wmean(down) >= 0.15 and lt["area_share_lighter_than_0_85"] <= 0.15
     and big / max(shared, 1) <= 0.005, **lt)

# footprint: within PP003's envelope in plan
reach, rreach = plan_reach(cv), plan_reach(rcv)
over = reach - rreach
cmin, cmax, rmin, rmax = cv.min(0), cv.max(0), rcv.min(0), rcv.max(0)
box_out = float(max((rmin[:2] - cmin[:2]).max(), (cmax[:2] - rmax[:2]).max()))
rule("footprint", over.max() <= FOOT_TOL and box_out <= FOOT_TOL, tolerance_m=FOOT_TOL,
     greatest_reach_beyond_pp003_in_a_sector_m=round(float(over.max()), 4), sectors_beyond_pp003=int((over > 0.0).sum()),
     plan_box_m={"pp006": [[r3(cmin[0]), r3(cmin[1])], [r3(cmax[0]), r3(cmax[1])]], "pp003": [[r3(rmin[0]), r3(rmin[1])], [r3(rmax[0]), r3(rmax[1])]]},
     greatest_overhang_of_the_plan_box_m=round(box_out, 4),
     reach_by_sector_of_15_deg_m={"pp006": [r3(v) for v in reach], "pp003": [r3(v) for v in rreach]})
report["crown_extent_along_x_by_height_m"] = {"pp006": band_widths(cv), "pp005": band_widths(r4cv), "pp003": rbands}
report["crown_above_2_46_m"] = {"pp006": above(cv, cvi), "pp005": above(r4cv, r4cvi), "pp003": above(rcv, rcvi)}

# ID renders from five views; the native one is the projection of the envelope and fringe rules
masks = id_masks(trunk, crown, "pp006")
expo = {}
for name in VIEW_LIST:
    w4, l4, b4 = masks[name]
    w3, l3, b3 = rmasks[name]
    wp, lp, bp = r4masks[name]
    expo[name] = {"pp006_wood_px": int(w4.sum()), "pp005_wood_px": int(wp.sum()), "pp003_wood_px": int(w3.sum()),
                  "wood_px_newly_visible": int((w4 & ~w3).sum()),
                  "wood_px_newly_hidden": int((w3 & ~w4).sum()), "pp006_crown_px": int(l4.sum()), "pp005_crown_px": int(lp.sum()),
                  "pp003_crown_px": int(l3.sum()),
                  "share_newly_visible": round(float((w4 & ~w3).sum() / max(w3.sum(), 1)), 4),
                  "wood_px_over_pp003": round(float(w4.sum() / max(w3.sum(), 1)) - 1.0, 4),
                  "pp005_wood_px_over_pp003": round(float(wp.sum() / max(w3.sum(), 1)) - 1.0, 4)}
    report.setdefault("crown_px_seen_from_behind", {})[name] = {"pp006": int(b4.sum()), "pp005": int(bp.sum()), "pp003": int(b3.sum())}
rule("exposure", all(e["share_newly_visible"] <= NEW_WOOD_MAX and e["pp006_wood_px"] <= e["pp003_wood_px"] for e in expo.values()),
     limit_share_newly_visible=NEW_WOOD_MAX, limit_wood_px_over_pp003=WOOD_OVER_MAX,
     px_per_m=PPM, views={"native": "orthographic, 39.8 degrees down, along Godot -Z", "comp": "35.7 degrees down, yawed 12 degrees towards +X",
                          "side": "39.8 degrees down from Godot +X", "reverse": "39.8 degrees down from Godot -Z",
                          "low": "from Godot (4, 4, 8) towards (0, 2.4, 0)"}, by_view=expo)


def in_window(mask, name, win):
    """mask px whose middle lies inside win = (right0, right1, up0, up1), metres of screen from the pivot"""
    d, mid = view_frame(name)
    U = Vector((0, 0, 1)) - d * d.z
    U.normalize()
    R = (-d).cross(U)
    rows, cols = np.nonzero(mask)
    right = (cols + 0.5 - W / 2) / PPM + mid.dot(R)
    up = (H / 2 - rows - 0.5) / PPM + mid.dot(U)
    return int(((right >= win[0]) & (right <= win[1]) & (up >= win[2]) & (up <= win[3])).sum())


WINDOWS = {"side": (-0.091, 0.118, 0.513, 0.736), "reverse": (-0.073, -0.002, 0.451, 0.513)}     # Codex at e5d5585
report["newly_visible_trunk_px_in_codex_windows"] = {
    name: {"window_right_up_m": list(win),
           "pp006": in_window(masks[name][0] & ~rmasks[name][0], name, win),
           "pp005": in_window(r4masks[name][0] & ~rmasks[name][0], name, win),
           "pp006_newly_visible_in_view": int((masks[name][0] & ~rmasks[name][0]).sum()),
           "pp005_newly_visible_in_view": int((r4masks[name][0] & ~rmasks[name][0]).sum())} for name, win in WINDOWS.items()}
sc = bpy.context.scene
wood, leaf, _ = masks["native"]
piv_r, piv_c = H / 2 + MID_UP * PPM, W / 2
lrows = np.nonzero(leaf.any(1))[0]
lcols = np.nonzero(leaf.any(0))[0]
crest = (piv_r - int(lrows[0])) / K
under_px = (piv_r - (int(lrows[-1]) + 1)) / K
width = (int(lcols[-1]) - int(lcols[0]) + 1) / PPM
share = float(wood.sum() / (wood | leaf).sum())
knee_row = int(round(piv_r - 0.45 * math.cos(ANG) * PPM))
report["trunk_width_on_screen_0_45_m_up_m"] = r3(wood[knee_row].sum() / PPM)
rule("envelope", 245 <= crest <= 262 and 5 <= under_px <= 40 and 1.90 <= width <= 2.15 and share >= 0.02,
     projection="orthographic, 39.8 degrees down, along Godot -Z; px at 112.5 px per metre, above the pivot",
     crown_crest_px=round(crest, 1), crest_limits_px=[245, 262], crown_lowest_px=round(under_px, 1), lowest_limits_px=[5, 40],
     crown_width_m=r3(width), width_limits_m=[1.90, 2.15], crown_left_of_pivot_m=r3((piv_c - int(lcols[0])) / PPM),
     crown_right_of_pivot_m=r3((int(lcols[-1]) + 1 - piv_c) / PPM), wood_share_of_tree_px=round(share, 4))


def flood(free):
    """the cells of `free` that can be reached from the frame's border, 4-connected"""
    out = np.zeros_like(free)
    out[0, :], out[-1, :], out[:, 0], out[:, -1] = free[0, :], free[-1, :], free[:, 0], free[:, -1]
    while True:
        g = out.copy()
        g[1:, :] |= out[:-1, :]
        g[:-1, :] |= out[1:, :]
        g[:, 1:] |= out[:, :-1]
        g[:, :-1] |= out[:, 1:]
        g &= free
        if (g == out).all():
            return out
        out = g


outside = flood(~leaf)
solid = ~outside                                   # the crown with its holes filled
holes = ~leaf & ~outside
# holes: pieces of 8 px or more (4-connected)
lab, nh, hole_px = holes.copy(), 0, []
while lab.any():
    r0, c0 = np.argwhere(lab)[0]
    stack, n = [(r0, c0)], 0
    lab[r0, c0] = False
    while stack:
        r, c = stack.pop()
        n += 1
        for rr, cc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= rr < H and 0 <= cc < W and lab[rr, cc]:
                lab[rr, cc] = False
                stack.append((rr, cc))
    if n >= 8:
        nh += 1
        hole_px.append(n)
pad = np.pad(solid, 1)
outline = int((pad[1:, :] != pad[:-1, :]).sum() + (pad[:, 1:] != pad[:, :-1]).sum())     # pixel edges on the outline
edge = solid & ~(np.roll(solid, 1, 0) & np.roll(solid, -1, 0) & np.roll(solid, 1, 1) & np.roll(solid, -1, 1))
p = np.argwhere(edge)[:, ::-1].astype(float)
p = p[np.lexsort((p[:, 1], p[:, 0]))]


def half(points):
    h = []
    for q in points:
        while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0:
            h.pop()
        h.append(q)
    return h


hull = np.array(half(p)[:-1] + half(p[::-1])[:-1])
hull_len = float(np.linalg.norm(hull - np.roll(hull, -1, 0), axis=1).sum())
# a pixel staircase is 4 / pi times as long as the line it follows, on average over directions
ratio = outline / (4 / math.pi) / hull_len


def opened(mask, r):
    """the mask after a disc of r px has been taken off its edge and put back: what is narrower than the disc goes"""
    offs = [(dy, dx) for dy in range(-r, r + 1) for dx in range(-r, r + 1) if dy * dy + dx * dx <= r * r]
    big = np.pad(mask, r)
    ero = np.ones_like(mask)
    for dy, dx in offs:
        ero &= big[r + dy:r + dy + H, r + dx:r + dx + W]
    big = np.pad(ero, r)
    dil = np.zeros_like(mask)
    for dy, dx in offs:
        dil |= big[r + dy:r + dy + H, r + dx:r + dx + W]
    return dil


thin = {}
for cm in (2, 3, 4, 5, 6):
    r = int(round(cm / 100 * PPM))
    thin[cm] = round(float(1.0 - opened(solid, r).sum() / solid.sum()), 4)
rule("fringe", thin[5] <= THIN_MAX and nh <= 6, share_of_silhouette_narrower_than_10_cm=thin[5], limit=THIN_MAX,
     share_narrower_than_4_cm=thin[2], share_narrower_than_6_cm=thin[3], share_narrower_than_8_cm=thin[4],
     share_narrower_than_12_cm=thin[6], outline_px_edges=outline,
     hull_outline_px=round(hull_len, 1), outline_over_hull=round(ratio, 3), holes_of_8_px_or_more=nh,
     hole_sizes_px=sorted(hole_px, reverse=True)[:12], crown_px=int(leaf.sum()), px_per_m=PPM)

# PP006's own rules: tips, backings, liners, hooks
hero = info.get("hero", {}).get("fans", [])
tip_counts = [h["tips"] for h in hero]
rule("tips", len(hero) >= 1 and all(TIPS[0] <= n <= TIPS[1] for n in tip_counts), limits=list(TIPS),
     hero_tiers=info.get("hero", {}).get("tiers"), hero_azimuth_deg=info.get("hero", {}).get("azimuth_deg"), hero_fans=len(hero),
     tips_on_hero_fans={str(n): tip_counts.count(n) for n in sorted(set(tip_counts))},
     fans_with_tips=info.get("tips", {}).get("fans"), tips_in_all=info.get("tips", {}).get("total"))
kinds, first_off = kind_masks(trunk, crown, info, "pp006")
ranges_cover = kinds is not None
if not ranges_cover:      # the kinds cannot be found: rules backings and liners fail and say why
    kinds = {v: {k: np.zeros((1, 1), dtype=bool) for k in ("wood", "fan", "backing", "liner")} for v in KIND_VIEWS}
edges = {}
for name in ("native", "comp"):
    e5, b5 = outline_share(kinds[name])
    e4, b4_ = outline_share(r4kinds[name])
    edges[name] = {"outline_px": e5, "outline_px_on_a_backing": b5, "share": round(b5 / max(e5, 1), 4),
                   "pp005_outline_px": e4, "pp005_outline_px_on_a_backing": b4_, "pp005_share": round(b4_ / max(e4, 1), 4),
                   "backing_px": int(kinds[name]["backing"].sum()), "pp005_backing_px": int(r4kinds[name]["backing"].sum())}
rule("backings", ranges_cover and first_off is not None and first_off <= 1e-3 and all(e["share"] <= BACK_EDGE_MAX for e in edges.values()),
     limit=BACK_EDGE_MAX, px_per_m=PPM, build_info_ranges_cover_the_crown=ranges_cover,
     kinds_found_where_the_build_info_puts_them_m=None if first_off is None else round(first_off, 6),
     pieces=info["backing"]["pieces"], pp005_pieces=info4["backing"]["pieces"], triangles=info["backing"]["triangles"],
     pp005_triangles=info4["backing"]["triangles"], by_view=edges)
lp5, lp4 = int(kinds["low"]["liner"].sum()), int(r4kinds["low"]["liner"].sum())
lp3 = int(json.load(open(CHECK4))["rules"]["liners"]["detail"]["pp004_liner_px"])        # PP004's, as check_pp005.py measured it
rule("liners", ranges_cover and lp5 <= LINER_SHARE_MAX * lp3, limit_share_of_pp004=LINER_SHARE_MAX, build_info_ranges_cover_the_crown=ranges_cover, view="low: from Godot (4, 4, 8) towards (0, 2.4, 0)",
     liner_px=lp5, pp004_liner_px_from_check_pp005=lp3, share_of_pp004=round(lp5 / max(lp3, 1), 4), pp005_liner_px=lp4, share_of_pp005=round(lp5 / max(lp4, 1), 4),
     liner_px_native={"pp006": int(kinds["native"]["liner"].sum()), "pp005": int(r4kinds["native"]["liner"].sum())},
     liner_px_comp={"pp006": int(kinds["comp"]["liner"].sum()), "pp005": int(r4kinds["comp"]["liner"].sum())})
h5 = {(h["tier"], h["bough"]): h for h in info["hooks"]}
h4 = {(h["tier"], h["bough"]): h for h in info4["hooks"]}
same_hooks = set(h5) == set(h4) and all(h5[k] == h4[k] for k in h5)
rule("hooks", len(h5) <= HOOKS_MAX and same_hooks, limit=HOOKS_MAX, hooks=len(h5), pp005_hooks=len(h4), the_same_as_pp005=same_hooks)

# sweep and ends: the swept fans, by the build info's rows and the GLB's triangles in stored order
def fan_lows(path, inf, node_name):
    gj_, blob_ = read_glb(path)
    node = next(n for n in gj_["nodes"] if n.get("name") == node_name)
    prim = gj_["meshes"][node["mesh"]]["primitives"][0]
    p = accessor(gj_, blob_, prim["attributes"]["POSITION"]).astype(float)
    v = np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)                       # glTF Y up to Blender Z up
    tri = accessor(gj_, blob_, prim["indices"]).reshape(-1, 3).astype(np.int64)
    out, s = [], 0
    for fr in inf["fans"]:                     # a fan the crown has no triangles left for reads as nan and fails rule ends
        t = tri[s:s + fr["triangles"]].ravel()
        out.append(float(v[t, 2].min()) if len(t) else float("nan"))
        s += fr["triangles"]
    return out, s, len(tri)


lows6, used6, all6 = fan_lows(GLB, info, "ENV005_Pine_PP006_Crown")
lows5, used5, all5 = fan_lows(REF4, info4, "ENV005_Pine_PP005_Crown")
swept, tips_ok, ends_ok = [], True, used6 <= all6 and used5 <= all5 and len(info["fans"]) == len(info4["fans"])
for i, fr in enumerate(info["fans"]):
    if "sweep" not in fr:
        continue
    f5 = info4["fans"][i] if i < len(info4["fans"]) else {}
    tp = fr["sweep"]["tips"]
    L = [q["free_length_m"] for q in tp]
    mid = min(range(len(tp)), key=lambda k: abs(tp[k]["rim_deg"]))
    lng = max(range(len(L)), key=lambda k: L[k])
    ratio = max(L) / min(L)
    ok_t = lng != mid and ratio >= TIP_RATIO
    same_fan = (fr["tier"], fr["bough"], fr["azimuth_deg"]) == (f5.get("tier"), f5.get("bough"), f5.get("azimuth_deg"))
    drop = lows5[i] - lows6[i] if i < len(lows5) else float("nan")
    fin = lambda q: None if q != q else round(q, 4)
    ok_e = same_fan and drop <= END_DROP_MAX + 1e-9      # False when either lowest point is nan
    tips_ok &= ok_t
    ends_ok &= ok_e
    swept.append({"fan": i, "tier": fr["tier"], "bough": fr["bough"], "azimuth_deg": fr["azimuth_deg"], "side": fr["sweep"]["side"],
                  "notches": fr["sweep"]["notches"], "free_lengths_m": L, "middle_tip": mid, "longest_tip": lng,
                  "longest_over_shortest": round(ratio, 3), "tips_pass": ok_t, "lowest_m": fin(lows6[i]),
                  "pp005_lowest_m": fin(lows5[i]) if i < len(lows5) else None, "below_pp005_m": fin(drop),
                  "same_fan_in_pp005": same_fan, "ends_pass": ok_e})
rule("sweep", len(swept) > 0 and tips_ok, least_ratio=TIP_RATIO, swept_fans=len(swept),
     least_longest_over_shortest=round(min(q["longest_over_shortest"] for q in swept), 3) if swept else None, fans=swept)
rule("ends", len(swept) > 0 and ends_ok, limit_below_pp005_m=END_DROP_MAX, swept_fans=len(swept),
     greatest_drop_below_pp005_m=max((q["below_pp005_m"] for q in swept if q["below_pp005_m"] is not None), default=None),
     fans_without_a_lowest_point=sum(1 for q in swept if q["below_pp005_m"] is None),
     fan_triangles_counted={"pp006": used6, "pp006_crown": all6, "pp005": used5, "pp005_crown": all5})
finish()
