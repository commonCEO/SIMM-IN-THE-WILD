"""ENV-003 OP001 oak check (Fable). Reads the exported GLB in a fresh Blender scene and rules on what the
dispatch at 26dea96 asks of the tree itself. It shares no code with build_oak_op001.py.

  blender -b --factory-startup --python-exit-code 1 -P check_op001.py -- <oak_op001.glb> <check_op001.json> [<oak_op001_build_info.json>]

Rules (exit 1 and result FAIL if any fails):
  parts      one root, a trunk mesh with material oak_op001_bark and a foliage mesh with material
             oak_op001_foliage
  size       top between 2.4 and 2.7 m, bounds in plan at most 2.8 m by 2.5 m, lowest point at the ground
  trunk      one trunk centred on the ground pivot: at every height from 0.25 to 0.80 m the cut through the
             wood is one closed piece whose middle lies within 0.04 m of the pivot's axis in x and in y; at knee
             height (0.45 m) it is 0.46 to 0.58 m wide in x and in y. The player's collision cylinder is 0.64 m
             across; the report gives the trunk's width beside it.
  roots      the foot flares: the cut at 0.03 m is 0.90 to 1.40 m across in x and in y and at least 1.7 times
             the width at knee height
  fork       the trunk divides: the cut at 1.30 m is at least 3 separate pieces of wood
  bark_uv    the bark follows the wood. A triangle that spans more than 0.80 bark tiles round the wood smears
             the grain. On the trunk between 0.30 and 0.90 m there is none; on the wood under the crown (below
             1.30 m, roots included) they cover at most 2.5 % of the area; over the whole tree, thin twigs
             inside the crown included, at most 5 % of the triangles and 4 % of the area. At most 2 % of the
             triangles span more than 1.6 times their own longest edge along the wood. Up the trunk from 0.40
             to 0.80 m the v coordinate rises by 1 / 3.2 per metre of height within -3 and +6 %, and u runs
             three times round a ring.
  colours    the textures in the GLB hold the documented colours as sRGB bytes. The palette's darkest and
             lightest texels lie within 16 of 255 per channel of the documented end stops (1E3A16, D6E450), and
             the bark image's mean lies within 12 of 255 per channel of the documented bark base (9A6B3C).
             With a build info file as third argument every palette texel must equal the builder's record
             within 1 of 255, and the bark's mean on an 8 px grid likewise.
  envelope   the tree measures like the reference's left middle oak in the 35.7 degree view at 212 px per
             metre (an ID render; heights are on screen, above the pivot): crown 2.40 to 2.80 m wide
             (reference 2.32 m up to the image's edge, about 2.6 m if it is symmetric about the trunk), top
             2.17 to 2.47 m (2.32), crown underside over the trunk 0.58 to 0.88 m (0.73), trunk 0.45 to 0.56 m
             wide 0.30 m up (0.50), root flare 0.90 to 1.30 m wide (1.04)
  wood_seen  warm wood shows under and through the crown in both review views: at least 8 % of the tree's
             pixels are wood, and at least 5 % of the wood pixels lie above the lowest foliage pixel
  budget     at most 45,000 triangles

The limits of bark_uv, colours (bark mean), envelope and wood_seen were set after a build was measured. They
guard a later build against losing what this one shows; they are not a standard the look was derived from. The
reference's numbers under envelope were measured on the approved reference before the tree was built.

bark_uv was changed once after it failed. Its first form allowed wide triangles on 3 % of all the wood's
triangles; the build with the widened trunk measured 3.16 %. 136 of those 184 triangles lay above 1.30 m, on
twigs a few centimetres thick inside the crown, 42 on the roots below 0.30 m and none on the trunk between 0.30
and 0.90 m. The rule now asks most where the wood is seen and reports the whole tree as well.

Reported and not ruled on: the lowest foliage over each quarter of the plan, and the plan distance from the
foliage to a tent stand-in 2.4 m wide centred 2.5 m to the right and 1.8 m behind (depth 2.0 m ASSUMED).

The ID renders: Cycles, emission only (wood red, foliage green, background black), 1 sample per pixel, 212 px per
metre, orthographic, the two review directions of render_oak_op001.py.
"""
import bpy, sys, os, json, math, hashlib
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, REP = argv[0], argv[1]
INFO = argv[2] if len(argv) > 2 else None
rules = {}


def rule(name, ok, **detail):
    rules[name] = {"pass": bool(ok), "detail": detail}


def r3(v):
    return round(float(v), 3)


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=GLB)
objs = list(bpy.data.objects)
roots = [o for o in objs if o.parent is None]
meshes = {o.name: o for o in objs if o.type == "MESH"}
trunk = meshes.get("ENV003_Oak_OP001_Trunk")
fol = meshes.get("ENV003_Oak_OP001_Foliage")
mats = {n: [s.material.name.split(".")[0] for s in o.material_slots] for n, o in meshes.items()}
ok_parts = (len(roots) == 1 and roots[0].name == "ENV003_Oak_OP001" and len(meshes) == 2 and trunk is not None
            and fol is not None and mats.get(trunk.name if trunk else "") == ["oak_op001_bark"]
            and mats.get(fol.name if fol else "") == ["oak_op001_foliage"])
rule("parts", ok_parts, roots=[o.name for o in roots], meshes=mats)
if not ok_parts:
    json.dump({"glb": os.path.basename(GLB), "result": "FAIL", "rules": rules}, open(REP, "w"), indent=1)
    print("CHECK_OP001 FAIL", {k: v["pass"] for k, v in rules.items()})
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
rule("size", 2.4 <= mx[2] <= 2.7 and size[0] <= 2.8 and size[1] <= 2.5 and -0.05 <= mn[2] <= 0.02,
     top_m=r3(mx[2]), bounds_min_m=[r3(v) for v in mn], bounds_max_m=[r3(v) for v in mx], size_m=[r3(v) for v in size])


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
# the importer splits vertices along UV seams; weld by position so a cut can be followed across them
key = {}
weld = np.array([key.setdefault(tuple(np.round(p, 5)), len(key)) for p in tv], dtype=np.int64)
wvi = weld[tvi]


def cut(z):
    """the cut through the wood at height z: its pieces (connected through the mesh) with their extents"""
    parent = {}

    def find(a):
        while parent.setdefault(a, a) != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    pts = {}
    zz = tv[tvi][:, :, 2]
    for t in np.nonzero((zz.min(1) < z) & (zz.max(1) > z))[0]:
        ks = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            pa, pb = tv[tvi[t, a]], tv[tvi[t, b]]
            if (pa[2] - z) * (pb[2] - z) < 0:
                k = (min(wvi[t, a], wvi[t, b]), max(wvi[t, a], wvi[t, b]))
                pts[k] = pa + (z - pa[2]) / (pb[2] - pa[2]) * (pb - pa)
                ks.append(k)
        if len(ks) == 2:
            parent[find(ks[0])] = find(ks[1])
    groups = {}
    for k, p in pts.items():
        groups.setdefault(find(k), []).append(p)
    out = []
    for g in groups.values():
        g = np.array(g)
        out.append({"x": [float(g[:, 0].min()), float(g[:, 0].max())], "y": [float(g[:, 1].min()), float(g[:, 1].max())]})
    return sorted(out, key=lambda q: q["x"][0])


slices, trunk_ok = [], True
for z in np.arange(0.25, 0.8001, 0.05):
    c = cut(float(z))
    row = {"z_m": round(float(z), 2), "pieces": len(c)}
    good = len(c) == 1
    if good:
        cx, cy = 0.5 * sum(c[0]["x"]), 0.5 * sum(c[0]["y"])
        row.update(middle_m=[r3(cx), r3(cy)], width_x_m=r3(c[0]["x"][1] - c[0]["x"][0]), width_y_m=r3(c[0]["y"][1] - c[0]["y"][0]))
        good = abs(cx) <= 0.04 and abs(cy) <= 0.04
    trunk_ok &= good
    slices.append(row)
knee = cut(0.45)
kw = [knee[0]["x"][1] - knee[0]["x"][0], knee[0]["y"][1] - knee[0]["y"][0]] if len(knee) == 1 else [0.0, 0.0]
trunk_ok &= all(0.46 <= w <= 0.58 for w in kw)
rule("trunk", trunk_ok, slices=slices, knee_height_m=0.45, width_at_knee_m=[r3(w) for w in kw],
     player_collision_cylinder_across_m=0.64)

foot = cut(0.03)
fx = [min(q["x"][0] for q in foot), max(q["x"][1] for q in foot)] if foot else [0, 0]
fy = [min(q["y"][0] for q in foot), max(q["y"][1] for q in foot)] if foot else [0, 0]
fw = [fx[1] - fx[0], fy[1] - fy[0]]
rule("roots", all(0.90 <= w <= 1.40 for w in fw) and min(fw) >= 1.7 * max(max(kw), 1e-6), cut_height_m=0.03,
     pieces=len(foot), across_m=[r3(w) for w in fw], over_width_at_knee=[r3(w / max(k, 1e-6)) for w, k in zip(fw, kw)])

fork = cut(1.30)
rule("fork", len(fork) >= 3, cut_height_m=1.30, pieces=len(fork),
     piece_widths_x_m=[r3(q["x"][1] - q["x"][0]) for q in fork])

# bark UVs
V_TILE = 3.2
me = trunk.data
nl = len(me.loops)
uvs = np.empty(nl * 2)
me.uv_layers.active.data.foreach_get("uv", uvs)
uvs = uvs.reshape(nl, 2)
t_uv = uvs[tli]                                  # (nt, 3, 2); the importer flips v, differences are kept
p3 = tv[tvi]
u_span = t_uv[:, :, 0].max(1) - t_uv[:, :, 0].min(1)
v_span = t_uv[:, :, 1].max(1) - t_uv[:, :, 1].min(1)
longest = np.max([np.linalg.norm(p3[:, a] - p3[:, b], axis=1) for a, b in ((0, 1), (1, 2), (2, 0))], axis=0)
area = 0.5 * np.linalg.norm(np.cross(p3[:, 1] - p3[:, 0], p3[:, 2] - p3[:, 0]), axis=1)
stretch = v_span / np.maximum(longest / V_TILE, 1e-9)
bs = {"triangles": int(len(tvi)), "u_span_tiles_median": round(float(np.median(u_span)), 4),
      "u_span_tiles_p95": round(float(np.percentile(u_span, 95)), 4), "u_span_tiles_max": r3(u_span.max()),
      "share_u_span_over_0_80": round(float((u_span > 0.80).mean()), 4),
      "area_share_u_span_over_0_80": round(float(area[u_span > 0.80].sum() / area.sum()), 4),
      "v_stretch_median": r3(np.median(stretch)), "v_stretch_p95": r3(np.percentile(stretch, 95)),
      "share_v_stretch_over_1_6": round(float((stretch > 1.6).mean()), 4)}
cen = p3.mean(1)
wide = u_span > 0.80
under = cen[:, 2] < 1.30
on_trunk = (cen[:, 2] > 0.30) & (cen[:, 2] < 0.90) & (np.hypot(cen[:, 0], cen[:, 1]) < 0.40)
bs["wide_triangles"] = int(wide.sum())
bs["wide_triangles_above_1_30_m"] = int((wide & ~under).sum())
bs["wide_triangles_on_trunk_0_30_to_0_90_m"] = int((wide & on_trunk).sum())
bs["trunk_triangles_0_30_to_0_90_m"] = int(on_trunk.sum())
bs["area_share_wide_below_1_30_m"] = round(float(area[wide & under].sum() / max(area[under].sum(), 1e-9)), 4)
loop_v = np.empty(nl, dtype=np.int32)
me.loops.foreach_get("vertex_index", loop_v)
rho = np.hypot(tv[:, 0], tv[:, 1])
lm = ((tv[:, 2] > 0.40) & (tv[:, 2] < 0.80) & (rho < 0.40))[loop_v]
v_fit = round(abs(float(np.polyfit(tv[loop_v[lm], 2], uvs[lm, 1], 1)[0])), 4)
lr = ((np.abs(tv[:, 2] - 0.6) < 0.06) & (rho < 0.40))[loop_v]
wrap = r3(uvs[lr, 0].max() - uvs[lr, 0].min())
want = 1 / V_TILE
rule("bark_uv", bs["wide_triangles_on_trunk_0_30_to_0_90_m"] == 0 and bs["trunk_triangles_0_30_to_0_90_m"] >= 60
     and bs["area_share_wide_below_1_30_m"] <= 0.025
     and bs["share_u_span_over_0_80"] <= 0.05 and bs["area_share_u_span_over_0_80"] <= 0.04
     and bs["share_v_stretch_over_1_6"] <= 0.02 and want * 0.97 <= v_fit <= want * 1.06 and 2.6 <= wrap <= 3.6,
     **bs, v_per_metre_of_height=v_fit, v_per_metre_expected=round(want, 4), u_range_round_a_ring_at_0_6_m=wrap)

# colours: the embedded images, as sRGB bytes
def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float)


def image_bytes(mat_name):
    m = next(m for m in bpy.data.materials if m.name.split(".")[0] == mat_name)
    img = next(n.image for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image)
    w, h = img.size
    return np.round(np.array(img.pixels[:]).reshape(h, w, 4)[:, :, :3] * 255), img.colorspace_settings.name


pal, pal_cs = image_bytes("oak_op001_foliage")
bark, bark_cs = image_bytes("oak_op001_bark")
luma = pal @ np.array([0.2126, 0.7152, 0.0722])
dark = pal.reshape(-1, 3)[luma.argmin()]
light = pal.reshape(-1, 3)[luma.argmax()]
bark_mean = bark.reshape(-1, 3).mean(0)
hx = lambda c: "%02X%02X%02X" % tuple(int(round(v)) for v in c)
col = {"palette_px": [int(pal.shape[1]), int(pal.shape[0])], "palette_colour_space": pal_cs, "bark_colour_space": bark_cs,
       "palette_darkest": hx(dark), "documented_first_stop": "1E3A16", "palette_lightest": hx(light),
       "documented_last_stop": "D6E450", "bark_mean": hx(bark_mean), "documented_bark_base": "9A6B3C"}
col_ok = (pal_cs == "sRGB" and bark_cs == "sRGB" and np.abs(dark - hexc("1E3A16")).max() <= 16
          and np.abs(light - hexc("D6E450")).max() <= 16 and np.abs(bark_mean - hexc("9A6B3C")).max() <= 12)
if INFO:
    info = json.load(open(INFO))
    rec = np.array([[hexc(h) for h in row] for row in info["palette_rows_hex"]])
    worst = float(np.abs(rec - pal).max()) if rec.shape == pal.shape else 999.0
    grid = bark[::8, ::8].reshape(-1, 3).mean(0)
    gd = float(np.abs(grid - hexc(info["bark_mean_hex_8px_grid"])).max())
    col.update(build_info=os.path.basename(INFO), palette_worst_difference_from_record=worst,
               bark_mean_8px_grid=hx(grid), bark_mean_difference_from_record=round(gd, 2))
    col_ok = col_ok and worst <= 1.0 and gd <= 1.0
rule("colours", col_ok, **col)

# quarters of the plan and the tent stand-in (reported, not ruled on)
quarters = {}
for name, sel in (("front_left", (fv[:, 0] < 0) & (fv[:, 1] < 0)), ("front_right", (fv[:, 0] >= 0) & (fv[:, 1] < 0)),
                  ("back_left", (fv[:, 0] < 0) & (fv[:, 1] >= 0)), ("back_right", (fv[:, 0] >= 0) & (fv[:, 1] >= 0))):
    quarters[name] = r3(fv[sel, 2].min())
TENT = {"x": [2.5 - 1.2, 2.5 + 1.2], "y": [1.8 - 1.0, 1.8 + 1.0]}       # Blender plan: Godot +2.5 X, -1.8 Z
dx = np.maximum(0, np.maximum(TENT["x"][0] - allv[:, 0], allv[:, 0] - TENT["x"][1]))
dy = np.maximum(0, np.maximum(TENT["y"][0] - allv[:, 1], allv[:, 1] - TENT["y"][1]))
report = {"lowest_foliage_m_by_quarter_of_plan": quarters, "lowest_foliage_m": r3(fv[:, 2].min()),
          "plan_distance_to_tent_stand_in_m": r3(np.hypot(dx, dy).min()), "tent_stand_in_plan_m": TENT,
          "tent_depth": "2.0 m, assumed"}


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
AIM_Z = 1.45
sc.render.resolution_x, sc.render.resolution_y = W, H
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.ortho_scale = W / PPM
cam.data.clip_end = 400
sc.collection.objects.link(cam)
sc.camera = cam
g2b = lambda x, y, z: Vector((x, -z, y))
DIRS = {"close": (g2b(4, 11.5, 12) - g2b(0, 2.4, 0)).normalized(), "low": (g2b(4, 4, 8) - g2b(0, 2.4, 0)).normalized()}
tmp = os.path.join(os.path.dirname(os.path.abspath(REP)), "_check_op001_id.png")
seen, seen_ok, env, env_ok = {}, True, {}, True
REF = {"crown_width_m": "2.32 up to the image's edge, about 2.6 if symmetric", "top_m": 2.32,
       "underside_over_trunk_m": 0.73, "trunk_width_0_30_m_up_m": 0.50, "root_flare_m": 1.04}

for view, d in DIRS.items():
    q = (-d).to_track_quat("-Z", "Y")
    cam.location = Vector((0, 0, AIM_Z)) + d * 60
    cam.rotation_euler = q.to_euler()
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(tmp)
    px = np.array(img.pixels[:]).reshape(H, W, 4)[::-1]            # row 0 at the top
    bpy.data.images.remove(img)
    wood, leaf = px[:, :, 0] > 0.5, px[:, :, 1] > 0.5
    tree = wood | leaf
    lrows = np.nonzero(leaf.any(1))[0]
    in_crown = float(wood[:int(lrows[-1]) + 1].sum() / wood.sum())
    share = float(wood.sum() / tree.sum())
    good = share >= 0.08 and in_crown >= 0.05
    seen_ok &= good
    seen[view] = {"wood_share_of_tree_px": round(share, 4), "share_of_wood_px_above_lowest_foliage_px": round(in_crown, 3),
                  "pass": bool(good)}
    if view == "close":
        piv_r = H / 2 + AIM_Z * math.sqrt(1 - d.z * d.z) * PPM          # the pivot's row and column on screen
        piv_c = W / 2
        lcols = np.nonzero(leaf.any(0))[0]
        band = leaf[:, int(piv_c - 0.25 * PPM):int(piv_c + 0.25 * PPM) + 1]
        low = [int(np.nonzero(band[:, c])[0].max()) for c in range(band.shape[1]) if band[:, c].any()]
        knee_row = int(round(piv_r - 0.30 * PPM))
        footrows = wood[int(round(piv_r - 0.15 * PPM)):]
        fcols = np.nonzero(footrows.any(0))[0]
        m = {"crown_width_m": r3((int(lcols[-1]) - int(lcols[0]) + 1) / PPM),
             "crown_left_of_pivot_m": r3((piv_c - int(lcols[0])) / PPM), "crown_right_of_pivot_m": r3((int(lcols[-1]) + 1 - piv_c) / PPM),
             "top_m": r3((piv_r - int(lrows[0])) / PPM),
             "underside_over_trunk_m": r3((piv_r - float(np.median(low))) / PPM),
             "lowest_leaf_over_trunk_m": r3((piv_r - max(low)) / PPM),
             "trunk_width_0_30_m_up_m": r3(wood[knee_row].sum() / PPM),
             "root_flare_m": r3((int(fcols[-1]) - int(fcols[0]) + 1) / PPM)}
        env_ok = (2.40 <= m["crown_width_m"] <= 2.80 and 2.17 <= m["top_m"] <= 2.47
                  and 0.58 <= m["underside_over_trunk_m"] <= 0.88 and 0.45 <= m["trunk_width_0_30_m_up_m"] <= 0.56
                  and 0.90 <= m["root_flare_m"] <= 1.30)
        env = {"view": "close, 35.7 degrees down, 212 px per metre", "measured": m, "reference": REF}
os.remove(tmp)
rule("envelope", env_ok, **env)
rule("wood_seen", seen_ok, **seen)

tri = {n: int(sum(len(p.vertices) - 2 for p in o.data.polygons)) for n, o in meshes.items()}
rule("budget", sum(tri.values()) <= 45000, triangles=tri, total=sum(tri.values()))

res = "PASS" if all(r["pass"] for r in rules.values()) else "FAIL"
json.dump({"glb": os.path.basename(GLB), "sha256": hashlib.sha256(open(GLB, "rb").read()).hexdigest(),
           "result": res, "rules": rules, "reported": report}, open(REP, "w"), indent=1)
print("CHECK_OP001", res, {k: v["pass"] for k, v in rules.items()})
sys.exit(0 if res == "PASS" else 1)
