"""ENV-009 MG001 short grass checks (Fable), on the exported GLB as Blender imports it, measured in Godot axes
(x right, y up, z front).

  blender -b --factory-startup --python-exit-code 1 -P check_mg001.py -- <mg001.glb> <report.json>

Per piece, the mesh is split into sheets: connected pieces with vertices joined by position (1e-5 m). Each blade is
two sheets, front and back.
  parts          the root MG001 and exactly MG001_Tuft, MG001_Crescent and MG001_Fringe, with identity transforms
  budget         all triangles together under 6000
  size           width (x), depth (z) and height (y) of each piece inside its window: Tuft 0.17 to 0.23 wide and 0.10
                 to 0.14 tall; Crescent 0.40 to 0.50 wide, 0.18 to 0.27 deep and 0.09 to 0.15 tall; Fringe 0.68 to
                 0.82 wide, 0.22 to 0.34 deep and 0.05 to 0.11 tall
  grounded       the lowest point of each piece at y = 0 (1 mm), nothing below the ground, and the footprint's centre
                 (the middle of the x and z bounds) within 5 mm of the piece's origin
  rooted         every sheet's lowest vertex at y = 0 (1 mm): no floating blade
  no_base        no triangle with all three vertices below 5 mm: no base disk, plate or embedded ground
  two_sided      every sheet has a twin: a sheet with the same number of vertices, each within 0.6 mm of its partner,
                 whose triangles face the other way (mean dot of paired geometric normals below -0.9)
  normals        every exported shading normal is unit length (1e-3) and points up by at least 0.25 (y component)
  material       one material, mg001_grass, on every primitive: opaque, not double-sided, metallic 0, roughness
                 0.85 or more, an embedded PNG base colour texture, no normal, occlusion or emissive texture
  albedo         the embedded image has no near-black texel (no texel with all channels below 40 of 255) and no
                 texel with alpha below 255
  crescent_open  the Crescent's roots bow to the front and leave a mouth at the back: the median z of the middle
                 roots (|x| below 0.06 m) at least 0.04 m in front of the median z of the end roots (|x| above
                 0.12 m), and at most 2 % of all roots in the mouth (|x| below 0.06 m and z behind the end roots'
                 median z)
  fringe_sparse  the Fringe's root density (roots per square metre of its bounds) in its front third is under half
                 the density in its back third
Roots in crescent_open and fringe_sparse are counted once per sheet, so twice per blade; the shares and the ratio
are the same as per blade.
Measures (not rules): blade counts, tip heights (median and 90th percentile), share of tips above the piece's
mid height, root spread, the silhouette area at 39.8 degrees down from the front and from the back (a 2 mm grid of
the projected triangles), and the albedo's root row and tip row medians.
Fails (exit 1) on any rule.
"""
import bpy, sys, json, math, struct
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, REP = argv[0], argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)

NAMES = ["MG001_Tuft", "MG001_Crescent", "MG001_Fringe"]
WIN = {"MG001_Tuft": {"width": (0.17, 0.23), "height": (0.10, 0.14)},
       "MG001_Crescent": {"width": (0.40, 0.50), "depth": (0.18, 0.27), "height": (0.09, 0.15)},
       "MG001_Fringe": {"width": (0.68, 0.82), "depth": (0.22, 0.34), "height": (0.05, 0.11)}}
report = {"glb": GLB.split("/")[-1], "definitions": __doc__.split("\n\n", 2)[2].strip(), "rules": {}, "pieces": {}}
rules = report["rules"]


def rule(name, ok, detail):
    rules[name] = {"pass": bool(ok), "detail": detail}


def godot(P):
    """Blender (x, y, z) to Godot (x, y, z) = (x, z, -y)"""
    return np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1)


objs = {o.name.split(".")[0]: o for o in bpy.context.scene.objects}
meshes = sorted([o.name.split(".")[0] for o in objs.values() if o.type == "MESH"])
roots = [o for o in objs.values() if o.parent is None]
ident = all(max(abs(o.matrix_world[i][j] - (i == j)) for i in range(4) for j in range(4)) < 1e-6 for o in objs.values())
rule("parts", meshes == sorted(NAMES) and len(roots) == 1 and roots[0].name.split(".")[0] == "MG001" and ident,
     {"meshes": meshes, "root": [o.name for o in roots], "identity_transforms": ident,
      "objects": sorted(o.name for o in objs.values())})


def raster_area(Pg, tris, view_yaw, down=39.8, cell=0.002):
    """projected silhouette area (m^2) at down degrees, camera yaw view_yaw from +Z towards +X"""
    a, y = math.radians(down), math.radians(view_yaw)
    d = np.array([math.cos(a) * math.sin(y), math.sin(a), math.cos(a) * math.cos(y)])
    right = np.cross([0, 1, 0], d)
    right /= np.linalg.norm(right)
    up = np.cross(d, right)
    uv = np.stack([Pg @ right, Pg @ up], 1)
    lo = uv.min(0) - cell
    hi = uv.max(0) + cell
    nx, ny = (np.ceil((hi - lo) / cell)).astype(int) + 1
    grid = np.zeros((ny, nx), bool)
    for t in tris:
        p = (uv[t] - lo) / cell
        x0, y0 = np.floor(p.min(0)).astype(int)
        x1, y1 = np.ceil(p.max(0)).astype(int)
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        (ax, ay), (bx, by), (cx, cy) = p
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12:
            continue
        l1 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den
        l2 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / den
        ins = (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1)
        grid[y0:y1 + 1, x0:x1 + 1] |= ins
    return float(grid.sum() * cell * cell)


total_tris = 0
fails_by = {k: [] for k in ("size", "grounded", "rooted", "no_base", "two_sided", "normals")}
ROOTS = {}
for name in NAMES:
    if name not in objs:
        continue
    o = objs[name]
    me = o.data
    me.calc_loop_triangles()
    me.calc_normals_split()
    nv = len(me.vertices)
    co = np.zeros(nv * 3)
    me.vertices.foreach_get("co", co)
    Pb = co.reshape(nv, 3)
    Pg = godot(Pb)
    tris = np.array([t.vertices[:] for t in me.loop_triangles])
    total_tris += len(tris)
    ln = np.zeros(len(me.loops) * 3)
    me.loops.foreach_get("normal", ln)
    Ng = godot(ln.reshape(-1, 3))
    nlen = np.linalg.norm(Ng, axis=1)
    mn, mx = Pg.min(0), Pg.max(0)
    width, height, depth = mx[0] - mn[0], mx[1] - mn[1], mx[2] - mn[2]
    centre = [(mn[0] + mx[0]) / 2, (mn[2] + mx[2]) / 2]
    w = WIN[name]
    size_ok = all(w[k][0] <= v <= w[k][1] for k, v in (("width", width), ("depth", depth), ("height", height)) if k in w)
    if not size_ok:
        fails_by["size"].append(name)
    ground_ok = abs(mn[1]) <= 0.001 and mn[1] >= -1e-6 and max(abs(c) for c in centre) <= 0.005
    if not ground_ok:
        fails_by["grounded"].append(name)
    # sheets by position
    key = np.round(Pg * 1e5).astype(np.int64)
    _, pid = np.unique(key, axis=0, return_inverse=True)
    pid = pid.ravel()
    parent = np.arange(pid.max() + 1)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for t in tris:
        r0 = find(pid[t[0]])
        for v in t[1:]:
            r1 = find(pid[v])
            if r1 != r0:
                parent[r1] = r0
    sheet_v = np.array([find(pid[i]) for i in range(nv)])
    sheets = {}
    for i, s in enumerate(sheet_v):
        sheets.setdefault(int(s), []).append(i)
    sheet_t = {}
    for ti, t in enumerate(tris):
        sheet_t.setdefault(int(sheet_v[t[0]]), []).append(ti)
    low = {s: float(Pg[v, 1].min()) for s, v in sheets.items()}
    floating = [s for s, y in low.items() if y > 0.001]
    if floating:
        fails_by["rooted"].append(name)
    base = int(np.sum(np.all(Pg[tris][:, :, 1] < 0.005, axis=1)))
    if base:
        fails_by["no_base"].append(name)
    # twins: match sheets by vertex count and centroid, then vertex by vertex
    gn = np.cross(Pg[tris[:, 1]] - Pg[tris[:, 0]], Pg[tris[:, 2]] - Pg[tris[:, 0]])
    gn = gn / np.maximum(np.linalg.norm(gn, axis=1, keepdims=True), 1e-12)
    ids = list(sheets)
    cen = np.array([Pg[sheets[s]].mean(0) for s in ids])
    cnt = np.array([len(sheets[s]) for s in ids])
    unmatched, worst_d, worst_dot = [], 0.0, -1.0
    for k, s in enumerate(ids):
        cand = [j for j in np.argsort(np.linalg.norm(cen - cen[k], axis=1))[:6] if j != k and cnt[j] == cnt[k]]
        found = False
        for j in cand:
            A, Bv = Pg[sheets[s]], Pg[sheets[ids[j]]]
            dd = np.linalg.norm(A[:, None, :] - Bv[None, :, :], axis=2)
            dmin = float(dd.min(1).max())
            if dmin > 0.0006:
                continue
            na = gn[sheet_t[s]].mean(0)
            nb = gn[sheet_t[ids[j]]].mean(0)
            # pair triangles by nearest centroid
            ca = Pg[tris[sheet_t[s]]].mean(1)
            cb = Pg[tris[sheet_t[ids[j]]]].mean(1)
            pair = np.linalg.norm(ca[:, None, :] - cb[None, :, :], axis=2).argmin(1)
            dots = float(np.mean(np.sum(gn[sheet_t[s]] * gn[np.array(sheet_t[ids[j]])[pair]], axis=1)))
            if dots < -0.9:
                found = True
                worst_d = max(worst_d, dmin)
                worst_dot = max(worst_dot, dots)
                break
        if not found:
            unmatched.append(s)
    if unmatched:
        fails_by["two_sided"].append(name)
    nrm_ok = bool(np.all(np.abs(nlen - 1) < 1e-3) and Ng[:, 1].min() >= 0.25)
    if not nrm_ok:
        fails_by["normals"].append(name)
    # roots and tips per blade (front sheets only: one of each twin pair, by the lower sheet id)
    root_pts, tip_h = [], []
    for s, vs in sheets.items():
        P = Pg[vs]
        root_pts.append(P[P[:, 1] < 0.001].mean(0))
        tip_h.append(float(P[:, 1].max()))
    root_pts = np.array(root_pts)
    tip_h = np.array(tip_h)
    ROOTS[name] = (root_pts, mn, mx)
    report["pieces"][name] = {
        "triangles": int(len(tris)), "vertices": int(nv), "sheets": len(sheets), "blades": len(sheets) // 2,
        "bounds_godot_m": {"min": [round(float(v), 4) for v in mn], "max": [round(float(v), 4) for v in mx]},
        "width_depth_height_m": [round(float(width), 4), round(float(depth), 4), round(float(height), 4)],
        "footprint_centre_xz_m": [round(float(c), 5) for c in centre], "lowest_y_m": round(float(mn[1]), 6),
        "floating_sheets": len(floating), "base_triangles_below_5mm": base,
        "unmatched_sheets": len(unmatched), "twin_max_vertex_gap_m": round(worst_d, 6),
        "twin_worst_mean_normal_dot": round(worst_dot, 4),
        "normal_length_max_error": round(float(np.abs(nlen - 1).max()), 6),
        "normal_min_up": round(float(Ng[:, 1].min()), 4), "normal_mean_up": round(float(Ng[:, 1].mean()), 4),
        "tip_height_m": {"median": round(float(np.median(tip_h)), 4), "p90": round(float(np.percentile(tip_h, 90)), 4),
                         "max": round(float(tip_h.max()), 4)},
        "share_of_tips_above_mid_height": round(float(np.mean(tip_h > height / 2)), 3),
        "silhouette_m2_39_8_down": {"front": round(raster_area(Pg, tris, 0.0), 5),
                                    "back": round(raster_area(Pg, tris, 180.0), 5)},
        "size_window": {k: list(v) for k, v in w.items()}, "size_ok": bool(size_ok), "grounded_ok": bool(ground_ok)}

rule("budget", total_tris < 6000, {"triangles": total_tris, "limit": 6000})
for k in ("size", "grounded", "rooted", "no_base", "two_sided", "normals"):
    rule(k, not fails_by[k], {"failing_pieces": fails_by[k]})

# crescent open at the back
if "MG001_Crescent" in ROOTS:
    R, mn, mx = ROOTS["MG001_Crescent"]
    mid_z = float(np.median(R[np.abs(R[:, 0]) < 0.06, 2]))
    end_z = float(np.median(R[np.abs(R[:, 0]) > 0.12, 2]))
    mouth = float(np.mean((np.abs(R[:, 0]) < 0.06) & (R[:, 2] < end_z)))
    rule("crescent_open", mid_z - end_z >= 0.04 and mouth <= 0.02,
         {"roots": int(len(R)), "middle_roots_median_z_m": round(mid_z, 4), "end_roots_median_z_m": round(end_z, 4),
          "bow_m": round(mid_z - end_z, 4), "share_of_roots_in_mouth": round(mouth, 4)})
if "MG001_Fringe" in ROOTS:
    R, mn, mx = ROOTS["MG001_Fringe"]
    depth, width = mx[2] - mn[2], mx[0] - mn[0]
    third = depth / 3
    back = float(np.sum(R[:, 2] < mn[2] + third)) / (width * third)
    front = float(np.sum(R[:, 2] > mx[2] - third)) / (width * third)
    rule("fringe_sparse", front < 0.5 * back,
         {"roots_per_m2_back_third": round(back, 1), "roots_per_m2_front_third": round(front, 1),
          "ratio_front_to_back": round(front / back, 3)})

# material, from the GLB's own JSON
raw = open(GLB, "rb").read()
jl = struct.unpack("<I", raw[12:16])[0]
J = json.loads(raw[20:20 + jl])
bin_off = 20 + jl + 8
mats = J.get("materials", [])
prims = [p for m in J["meshes"] for p in m["primitives"]]
m0 = mats[0] if mats else {}
pbr = m0.get("pbrMetallicRoughness", {})
tex_ok = "baseColorTexture" in pbr
img_ok, img = False, None
if tex_ok:
    t = J["textures"][pbr["baseColorTexture"]["index"]]
    im = J["images"][t["source"]]
    img_ok = im.get("mimeType") == "image/png" and "bufferView" in im
    bv = J["bufferViews"][im["bufferView"]]
    png = raw[bin_off + bv.get("byteOffset", 0): bin_off + bv.get("byteOffset", 0) + bv["byteLength"]]
    path = bpy.app.tempdir + "mg001_albedo_check.png"
    open(path, "wb").write(png)
    bimg = bpy.data.images.load(path)
    bimg.colorspace_settings.name = "Non-Color"
    W, H = bimg.size
    px = np.array(bimg.pixels[:]).reshape(H, W, 4)
    img = np.round(px * 255).astype(int)
mat_ok = (len(mats) == 1 and m0.get("name") == "mg001_grass" and all(p.get("material") == 0 for p in prims)
          and m0.get("alphaMode", "OPAQUE") == "OPAQUE" and not m0.get("doubleSided", False)
          and pbr.get("metallicFactor", 1.0) == 0 and pbr.get("roughnessFactor", 1.0) >= 0.85 and tex_ok and img_ok
          and not any(k in m0 for k in ("normalTexture", "occlusionTexture", "emissiveTexture")))
rule("material", mat_ok, {"materials": [m.get("name") for m in mats], "primitives": len(prims),
                          "alphaMode": m0.get("alphaMode", "OPAQUE"), "doubleSided": m0.get("doubleSided", False),
                          "metallicFactor": pbr.get("metallicFactor", 1.0), "roughnessFactor": pbr.get("roughnessFactor"),
                          "base_colour_texture_png_embedded": bool(tex_ok and img_ok),
                          "other_textures": [k for k in ("normalTexture", "occlusionTexture", "emissiveTexture") if k in m0]})
if img is not None:
    rgb = img[:, :, :3]
    dark = int(np.sum(np.all(rgb < 40, axis=2)))
    alpha_low = int(np.sum(img[:, :, 3] < 255))
    rule("albedo", dark == 0 and alpha_low == 0,
         {"size_px": [int(img.shape[1]), int(img.shape[0])], "near_black_texels": dark, "texels_alpha_below_255": alpha_low,
          "darkest_texel_max_channel": int(rgb.max(2).min())})
    # Blender's pixel rows run from the bottom (v = 0, the roots) to the top (v = 1, the tips)
    hexs = lambda c: "%02x%02x%02x" % tuple(int(v) for v in c)
    report["albedo"] = {"root_row_median": hexs(np.median(rgb[2], 0)), "mid_row_median": hexs(np.median(rgb[H // 2], 0)),
                        "tip_row_median": hexs(np.median(rgb[H - 3], 0)),
                        "tip_row_lightest_column": hexs(rgb[H - 3][np.argmax(rgb[H - 3].sum(1))])}
else:
    rule("albedo", False, {"image": "missing"})

report["triangles_total"] = total_tris
report["pass"] = all(r["pass"] for r in rules.values())
json.dump(report, open(REP, "w"), indent=1)
print("CHECK", json.dumps({k: v["pass"] for k, v in rules.items()}), "PASS" if report["pass"] else "FAIL")
sys.exit(0 if report["pass"] else 1)
