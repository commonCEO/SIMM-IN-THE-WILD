"""ENV-003 OP004 oak check (Fable). Reads the exported GLB in a fresh Blender scene and rules on what Codex's
native review at 6465b95 asks of the tree itself. It shares no code with build_oak_op004.py. It is check_op003.py
with OP004's names, the wood compared with OP003's GLB, and the tent gap held at OP003's measure or more.

  blender -b --factory-startup --python-exit-code 1 -P check_op004.py -- <oak_op004.glb> <check_op004.json> <oak_op003.glb> [<oak_op004_build_info.json>]

Rules (exit 1 and result FAIL if any fails):
  parts      one root, a trunk mesh with material oak_op004_bark and a foliage mesh with material
             oak_op004_foliage
  size       top between 3.2 and 3.6 m, bounds in plan at most 3.1 m by 2.8 m, lowest point at the ground
  trunk      one trunk on the ground pivot: at every height from 0.25 to 1.30 m the cut through the wood is one
             closed piece whose middle lies within 0.06 m of the pivot's axis in x and in y; at knee height
             (0.45 m) it is 0.46 to 0.58 m wide in x and in y (OP001's rule; OP001 measures 0.472 by 0.469 m).
  roots      the foot flares as OP001's: the cut at 0.03 m is 0.90 to 1.40 m across in x and in y and at least
             1.7 times the width at knee height
  fork       the trunk divides above the check figure: the lowest height at which the cut through the wood is
             more than one piece is 1.40 m or more, and the cut at 1.90 m is at least 3 pieces
  clearance  the check figure walks all round the tree. The figure is 1.40 m tall with a head 0.27 m in radius
             (a sphere whose top is at 1.40 m) on a body 0.25 m in radius, and its axis stands 0.579 m from the
             pivot, where the player's centre is at contact with the collider (Codex's numbers at e72c8a4).
             Because the figure may stand at any azimuth, the gap from a point of the wood to the nearest figure
             depends only on the point's radius and height. The wood is sampled every 15 mm or closer. Ruled:
               no wood from 0.30 to 1.40 m lies further than 0.309 m from the axis (the head's radius taken as
               a cylinder: the conservative limit);
               no wood from 0.90 to 1.40 m lies further than 0.290 m from the axis (Codex's aim);
               the gap to the head sphere is at least 0.02 m everywhere and the gap to the body above 0.30 m
               is at least 0.02 m;
               no foliage lies below 1.60 m.
             Below 0.30 m the roots run under the figure's feet, as OP001's do; the height of the wood there is
             reported.
  bark_uv    the bark follows the wood. A triangle that spans more than 0.80 bark tiles round the wood smears
             the grain. On the trunk between 0.30 and 1.30 m there is none; on the wood below the crown (below
             1.80 m, roots included) they cover at most 2.5 % of the area; over the whole tree, thin twigs
             inside the crown included, at most 5 % of the triangles and 4 % of the area. At most 2 % of the
             triangles span more than 1.6 times their own longest edge along the wood. Up the trunk from 0.40
             to 1.20 m the v coordinate rises by 1 / 4.2 per metre of height within -3 and +6 %, and u runs
             three times round a ring.
  colours    the textures in the GLB hold the documented colours as sRGB bytes (the OP001 encoding check,
             kept). The palette's darkest and lightest texels lie within 3 of 255 per channel of the documented
             end stops with the documented leaf gain (first stop 1A3A1F at the leaf's base, gain 0.82; last
             stop D6E450 at the leaf's tip, gain 1.06 with 0.02 added to red and 0.04 taken off blue's gain),
             and the bark image's mean lies within 12 of 255 per channel of the documented bark base (9A6B3C).
             With a build info file as third argument every palette texel must equal the builder's record
             within 1 of 255, and the bark's mean on an 8 px grid likewise.
  envelope   the tree fills the envelope Codex measured as closest in the native projection (orthographic,
             39.8 degrees down, looking along Godot -Z, 112.5 px per metre; an ID render at twice that scale,
             heights on screen above the pivot): foliage crest 320 to 345 px, lowest foliage 95 to 115 px,
             foliage 2.9 to 3.1 m wide.
  tent_gap   in that projection the foliage keeps at least 0.107 m of screen distance (OP003's, rounded to the mm;
             Codex at 6465b95: at least the OP003 tent clearance) from a tent stand-in
             2.4 m wide whose centre is 2.5 m right of the oak and 1.8 m behind it (a ridge tent, ridge front to
             back; depth 2.0 m and height 1.5 m ASSUMED)
  wood_seen  in that projection warm wood shows under the crown: at least 6 % of the tree's pixels are wood;
             the fork shows (wood pixels within 0.20 m of the axis above the lowest foliage pixel over the trunk:
             at least 150 px at 112.5 px per metre) and the right limb shows as an arch (wood pixels more than
             0.30 m right of the axis and more than 150 px above the pivot: at least 100 px at 112.5 px per
             metre)
  budget     at most 90,000 triangles (Codex's limit at 6465b95; OP002 62,886, OP003 64,510)
  wood_frozen  OP004's wood is OP003's (which is OP002's): read straight from the two GLB files (not through the importer), the
             trunk node's transform, every vertex attribute of its mesh (positions, normals, tangents, UVs), its
             triangle indices, its material's factors and the bark image's bytes are byte for byte the same. Only
             the names differ.
  tangents   every tangent in the GLB is finite, its x, y and z have a length within 0.001 of 1 and its w is 1
             or -1; every normal is finite with a length within 0.001 of 1 (Codex found a zero tangent in PP002)

The limits of bark_uv, colours (bark mean), tent_gap and wood_seen were set after OP002 was measured. They guard
a later build against losing what this one shows; they are not a standard the look was derived from. The limits of
clearance and envelope are Codex's, given before the tree was built; trunk and roots are OP001's rules.

Reported and not ruled on: the lowest foliage over each quarter of the plan, the plan distance from the tree to
the tent stand-in, the trunk's width on screen 0.45 m up, and the highest wood under the figure's feet.

The ID render: Cycles, emission only (wood red, foliage green, tent stand-in blue, background black), 1 sample
per pixel, 225 px per metre, orthographic.
"""
import bpy, sys, os, json, math, hashlib
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, REP, GLB2 = argv[0], argv[1], argv[2]
INFO = argv[3] if len(argv) > 3 else None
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
trunk = meshes.get("ENV003_Oak_OP004_Trunk")
fol = meshes.get("ENV003_Oak_OP004_Foliage")
mats = {n: [s.material.name.split(".")[0] for s in o.material_slots] for n, o in meshes.items()}
ok_parts = (len(roots) == 1 and roots[0].name == "ENV003_Oak_OP004" and len(meshes) == 2 and trunk is not None
            and fol is not None and mats.get(trunk.name if trunk else "") == ["oak_op004_bark"]
            and mats.get(fol.name if fol else "") == ["oak_op004_foliage"])
rule("parts", ok_parts, roots=[o.name for o in roots], meshes=mats)
if not ok_parts:
    json.dump({"glb": os.path.basename(GLB), "result": "FAIL", "rules": rules}, open(REP, "w"), indent=1)
    print("CHECK_OP004 FAIL", {k: v["pass"] for k, v in rules.items()})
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
rule("size", 3.2 <= mx[2] <= 3.6 and size[0] <= 3.1 and size[1] <= 2.8 and -0.05 <= mn[2] <= 0.02,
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
for z in np.arange(0.25, 1.3001, 0.05):
    c = cut(float(z))
    row = {"z_m": round(float(z), 2), "pieces": len(c)}
    good = len(c) == 1
    if good:
        cx, cy = 0.5 * sum(c[0]["x"]), 0.5 * sum(c[0]["y"])
        row.update(middle_m=[r3(cx), r3(cy)], width_x_m=r3(c[0]["x"][1] - c[0]["x"][0]), width_y_m=r3(c[0]["y"][1] - c[0]["y"][0]))
        good = abs(cx) <= 0.06 and abs(cy) <= 0.06
    trunk_ok &= good
    slices.append(row)
knee = cut(0.45)
kw = [knee[0]["x"][1] - knee[0]["x"][0], knee[0]["y"][1] - knee[0]["y"][0]] if len(knee) == 1 else [0.0, 0.0]
trunk_ok &= all(0.46 <= w <= 0.58 for w in kw)
rule("trunk", trunk_ok, slices=slices, knee_height_m=0.45, width_at_knee_m=[r3(w) for w in kw],
     op001_width_at_knee_m=[0.472, 0.469], player_collision_cylinder_across_m=0.64)

foot = cut(0.03)
fx = [min(q["x"][0] for q in foot), max(q["x"][1] for q in foot)] if foot else [0, 0]
fy = [min(q["y"][0] for q in foot), max(q["y"][1] for q in foot)] if foot else [0, 0]
fw = [fx[1] - fx[0], fy[1] - fy[0]]
rule("roots", all(0.90 <= w <= 1.40 for w in fw) and min(fw) >= 1.7 * max(max(kw), 1e-6), cut_height_m=0.03,
     pieces=len(foot), across_m=[r3(w) for w in fw], op001_across_m=[0.999, 1.053],
     over_width_at_knee=[r3(w / max(k, 1e-6)) for w, k in zip(fw, kw)])

fork_z = None
for z in np.arange(1.00, 2.2001, 0.02):
    if len(cut(float(z))) > 1:
        fork_z = float(z)
        break
high = cut(1.90)
rule("fork", fork_z is not None and fork_z >= 1.40 and len(high) >= 3,
     lowest_height_with_more_than_one_piece_m=None if fork_z is None else round(fork_z, 2),
     pieces_at_1_90_m=len(high), piece_widths_x_at_1_90_m=[r3(q["x"][1] - q["x"][0]) for q in high])

# clearance: sample the wood's surface every 15 mm or closer
CONTACT, HEAD_R, BODY_R, FIG_H = 0.579, 0.27, 0.25, 1.40
HEAD_Z = FIG_H - HEAD_R
p3 = tv[tvi]
samples = [tv]
low_t = np.nonzero(p3[:, :, 2].min(1) < 1.75)[0]
for t in low_t:
    a, b, c = p3[t]
    n = int(math.ceil(max(np.linalg.norm(b - a), np.linalg.norm(c - b), np.linalg.norm(a - c)) / 0.015))
    if n <= 1:
        continue
    i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1), indexing="ij")
    m = (i + j) <= n
    u, v = i[m] / n, j[m] / n
    samples.append(a + np.outer(u, b - a) + np.outer(v, c - a))
wp = np.vstack(samples)
rho, wz = np.hypot(wp[:, 0], wp[:, 1]), wp[:, 2]
band = (wz >= 0.30) & (wz <= FIG_H)
aim_band = (wz >= 0.90) & (wz <= FIG_H)
gap_head = np.hypot(rho - CONTACT, wz - HEAD_Z) - HEAD_R
body = (wz >= 0.30) & (wz <= HEAD_Z)
gap_body = np.abs(rho[body] - CONTACT) - BODY_R
ih = int(gap_head.argmin())
out_lim = wz[(rho > CONTACT - HEAD_R) & (wz > 0.30)]
feet = (wz < 0.30) & (np.abs(rho - CONTACT) < BODY_R)
clr = {"figure": {"height_m": FIG_H, "head_radius_m": HEAD_R, "body_radius_m": BODY_R, "axis_from_pivot_m": CONTACT},
       "wood_samples": int(len(wp)),
       "wood_max_radius_0_30_to_1_40_m": round(float(rho[band].max()), 4), "limit_m": round(CONTACT - HEAD_R, 3),
       "wood_max_radius_0_90_to_1_40_m": round(float(rho[aim_band].max()), 4), "aim_m": 0.29,
       "least_gap_to_head_m": round(float(gap_head.min()), 4),
       "least_gap_to_head_at_radius_height_m": [r3(rho[ih]), r3(wz[ih])],
       "least_gap_to_body_above_0_30_m": round(float(gap_body.min()), 4),
       "lowest_wood_outside_the_limit_above_0_30_m": r3(out_lim.min()) if len(out_lim) else None,
       "lowest_foliage_m": r3(fv[:, 2].min()),
       "highest_wood_under_the_figure_below_0_30_m": r3(wz[feet].max()) if feet.any() else None}
rule("clearance", clr["wood_max_radius_0_30_to_1_40_m"] <= CONTACT - HEAD_R and clr["wood_max_radius_0_90_to_1_40_m"] <= 0.29
     and clr["least_gap_to_head_m"] >= 0.02 and clr["least_gap_to_body_above_0_30_m"] >= 0.02
     and clr["lowest_foliage_m"] >= 1.60, **clr)

# bark UVs
V_TILE = 4.2
me = trunk.data
nl = len(me.loops)
uvs = np.empty(nl * 2)
me.uv_layers.active.data.foreach_get("uv", uvs)
uvs = uvs.reshape(nl, 2)
t_uv = uvs[tli]                                  # (nt, 3, 2); the importer flips v, differences are kept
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
under = cen[:, 2] < 1.80
on_trunk = (cen[:, 2] > 0.30) & (cen[:, 2] < 1.30) & (np.hypot(cen[:, 0], cen[:, 1]) < 0.40)
bs["wide_triangles"] = int(wide.sum())
bs["wide_triangles_above_1_80_m"] = int((wide & ~under).sum())
bs["wide_triangles_on_trunk_0_30_to_1_30_m"] = int((wide & on_trunk).sum())
bs["trunk_triangles_0_30_to_1_30_m"] = int(on_trunk.sum())
bs["area_share_wide_below_1_80_m"] = round(float(area[wide & under].sum() / max(area[under].sum(), 1e-9)), 4)
loop_v = np.empty(nl, dtype=np.int32)
me.loops.foreach_get("vertex_index", loop_v)
trho = np.hypot(tv[:, 0], tv[:, 1])
lm = ((tv[:, 2] > 0.40) & (tv[:, 2] < 1.20) & (trho < 0.40))[loop_v]
v_fit = round(abs(float(np.polyfit(tv[loop_v[lm], 2], uvs[lm, 1], 1)[0])), 4)
lr = ((np.abs(tv[:, 2] - 0.8) < 0.06) & (trho < 0.40))[loop_v]
wrap = r3(uvs[lr, 0].max() - uvs[lr, 0].min())
want = 1 / V_TILE
rule("bark_uv", bs["wide_triangles_on_trunk_0_30_to_1_30_m"] == 0 and bs["trunk_triangles_0_30_to_1_30_m"] >= 60
     and bs["area_share_wide_below_1_80_m"] <= 0.025
     and bs["share_u_span_over_0_80"] <= 0.05 and bs["area_share_u_span_over_0_80"] <= 0.04
     and bs["share_v_stretch_over_1_6"] <= 0.02 and want * 0.97 <= v_fit <= want * 1.06 and 2.6 <= wrap <= 3.6,
     **bs, v_per_metre_of_height=v_fit, v_per_metre_expected=round(want, 4), u_range_round_a_ring_at_0_8_m=wrap)


# colours: the embedded images, as sRGB bytes
def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float)


def image_bytes(mat_name):
    m = next(m for m in bpy.data.materials if m.name.split(".")[0] == mat_name)
    img = next(n.image for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image)
    w, h = img.size
    return np.round(np.array(img.pixels[:]).reshape(h, w, 4)[:, :, :3] * 255), img.colorspace_settings.name


pal, pal_cs = image_bytes("oak_op004_foliage")
bark, bark_cs = image_bytes("oak_op004_bark")
luma = pal @ np.array([0.2126, 0.7152, 0.0722])
dark = pal.reshape(-1, 3)[luma.argmin()]
light = pal.reshape(-1, 3)[luma.argmax()]
bark_mean = bark.reshape(-1, 3).mean(0)
hx = lambda c: "%02X%02X%02X" % tuple(int(round(v)) for v in c)
want_dark = hexc("1A3A1F") * 0.82
want_light = np.minimum(255.0, hexc("D6E450") * np.array([1.06, 1.06, 1.02]) + np.array([0.02 * 255, 0, 0]))
col = {"palette_px": [int(pal.shape[1]), int(pal.shape[0])], "palette_colour_space": pal_cs, "bark_colour_space": bark_cs,
       "palette_darkest": hx(dark), "documented_darkest": hx(want_dark), "documented_first_stop": "1A3A1F",
       "palette_lightest": hx(light), "documented_lightest": hx(want_light), "documented_last_stop": "D6E450",
       "bark_mean": hx(bark_mean), "documented_bark_base": "9A6B3C"}
col_ok = (pal_cs == "sRGB" and bark_cs == "sRGB" and np.abs(dark - want_dark).max() <= 3
          and np.abs(light - want_light).max() <= 3 and np.abs(bark_mean - hexc("9A6B3C")).max() <= 12)
if INFO:
    info = json.load(open(INFO))
    rec = np.array([[hexc(h) for h in row] for row in info["palette_rows_hex"]])
    worst = float(np.abs(rec - pal).max()) if rec.shape == pal.shape else 999.0
    col.update(build_info=os.path.basename(INFO), palette_worst_difference_from_record=worst)
    col_ok = col_ok and worst <= 1.0
rule("colours", col_ok, **col)

# quarters of the plan and the tent stand-in in plan (reported, not ruled on)
quarters = {}
for name, sel in (("front_left", (fv[:, 0] < 0) & (fv[:, 1] < 0)), ("front_right", (fv[:, 0] >= 0) & (fv[:, 1] < 0)),
                  ("back_left", (fv[:, 0] < 0) & (fv[:, 1] >= 0)), ("back_right", (fv[:, 0] >= 0) & (fv[:, 1] >= 0))):
    quarters[name] = r3(fv[sel, 2].min())
TW, TD, TH, TC = 2.4, 2.0, 1.5, (2.5, 1.8)                                # Blender plan: Godot +2.5 X, -1.8 Z
TENT = {"x": [TC[0] - TW / 2, TC[0] + TW / 2], "y": [TC[1] - TD / 2, TC[1] + TD / 2]}
dx = np.maximum(0, np.maximum(TENT["x"][0] - allv[:, 0], allv[:, 0] - TENT["x"][1]))
dy = np.maximum(0, np.maximum(TENT["y"][0] - allv[:, 1], allv[:, 1] - TENT["y"][1]))
report = {"lowest_foliage_m_by_quarter_of_plan": quarters,
          "plan_distance_to_tent_stand_in_m": r3(np.hypot(dx, dy).min()), "tent_stand_in_plan_m": TENT,
          "tent_depth_and_height": "2.0 m and 1.5 m, assumed"}


# ID render in the native projection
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
tm = bpy.data.meshes.new("tent")
tm.from_pydata([(-TW / 2, -TD / 2, 0), (TW / 2, -TD / 2, 0), (0, -TD / 2, TH), (-TW / 2, TD / 2, 0), (TW / 2, TD / 2, 0), (0, TD / 2, TH)],
               [], [(0, 1, 2), (4, 3, 5), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)])
tent = bpy.data.objects.new("tent_standin", tm)
tent.location = (TC[0], TC[1], 0)
sc.collection.objects.link(tent)
tm.materials.append(emit("id_tent", (0, 0, 1)))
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
NAT, K = 112.5, 2
PPM = NAT * K
W, H = 1260, 1080                    # 5.6 m by 4.8 m of screen
MID_UP = 1.70                        # the frame's middle is this many metres of screen above the pivot
sc.render.resolution_x, sc.render.resolution_y = W, H
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.ortho_scale = W / PPM
cam.data.clip_end = 400
sc.collection.objects.link(cam)
sc.camera = cam
ANG = math.radians(39.8)
d = Vector((0, -math.cos(ANG), math.sin(ANG)))       # from the scene towards the camera
up = Vector((0, math.sin(ANG), math.cos(ANG)))       # screen up
cam.location = up * MID_UP + d * 60
cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
tmp = os.path.join(os.path.dirname(os.path.abspath(REP)), "_check_op004_id.png")
sc.render.filepath = tmp
bpy.ops.render.render(write_still=True)
img = bpy.data.images.load(tmp)
px = np.array(img.pixels[:]).reshape(H, W, 4)[::-1]            # row 0 at the top
bpy.data.images.remove(img)
os.remove(tmp)
wood, leaf, tentp = px[:, :, 0] > 0.5, px[:, :, 1] > 0.5, px[:, :, 2] > 0.5
piv_r, piv_c = H / 2 + MID_UP * PPM, W / 2
lrows = np.nonzero(leaf.any(1))[0]
lcols = np.nonzero(leaf.any(0))[0]
crest = (piv_r - int(lrows[0])) / K
under_px = (piv_r - (int(lrows[-1]) + 1)) / K
width = (int(lcols[-1]) - int(lcols[0]) + 1) / PPM
knee_row = int(round(piv_r - 0.45 * math.cos(ANG) * PPM))
env = {"projection": "orthographic, 39.8 degrees down, along Godot -Z; px at 112.5 px per metre, above the pivot",
       "foliage_crest_px": round(crest, 1), "crest_target_px": [320, 345],
       "foliage_lowest_px": round(under_px, 1), "lowest_target_px": [95, 115],
       "foliage_width_m": r3(width), "width_target_m": [2.9, 3.1],
       "foliage_left_of_pivot_m": r3((piv_c - int(lcols[0])) / PPM),
       "foliage_right_of_pivot_m": r3((int(lcols[-1]) + 1 - piv_c) / PPM),
       "crest_right_of_pivot_m": r3((float(np.nonzero(leaf[int(lrows[0]):int(lrows[0]) + 6].any(0))[0].mean()) - piv_c) / PPM)}
report["trunk_width_on_screen_0_45_m_up_m"] = r3(wood[knee_row].sum() / PPM)
rule("envelope", 320 <= crest <= 345 and 95 <= under_px <= 115 and 2.9 <= width <= 3.1, **env)


def edge(mask):
    e = mask.copy()
    e[1:-1, 1:-1] = mask[1:-1, 1:-1] & ~(mask[:-2, 1:-1] & mask[2:, 1:-1] & mask[1:-1, :-2] & mask[1:-1, 2:])
    return np.argwhere(e).astype(np.float32)


le, te = edge(leaf), edge(tentp)
gap = None
if len(te) and len(le):
    best = 1e9
    for i in range(0, len(le), 2000):
        dd = le[i:i + 2000, None, :] - te[None, :, :]
        best = min(best, float(np.sqrt((dd ** 2).sum(2)).min()))
    gap = best / PPM
rule("tent_gap", gap is not None and round(gap, 3) >= 0.107, least_screen_distance_foliage_to_tent_stand_in_m=None if gap is None else r3(gap),
     overlap_px=int((leaf & tentp).sum()), tent_stand_in_m=[TW, TD, TH], tent_centre_plan_m=list(TC),
     note="a stand-in. The delivered tent T002 is 2.23 m wide; Codex places the tent.")

tree = wood | leaf
share = float(wood.sum() / tree.sum())
c0, c1 = int(piv_c - 0.20 * PPM), int(piv_c + 0.20 * PPM)
over_trunk = leaf[:, c0:c1 + 1]
low_leaf_over_trunk = int(np.nonzero(over_trunk.any(1))[0].max())
fork_px = int(wood[:low_leaf_over_trunk, c0:c1 + 1].sum())
arch_px = int(wood[:int(piv_r - 150 * K), int(piv_c + 0.30 * PPM):].sum())
seen = {"wood_share_of_tree_px": round(share, 4),
        "fork_wood_px_at_112_5": round(fork_px / K ** 2, 1), "lowest_leaf_over_trunk_px_above_pivot": round((piv_r - low_leaf_over_trunk) / K, 1),
        "arch_wood_px_at_112_5": round(arch_px / K ** 2, 1)}
rule("wood_seen", share >= 0.06 and fork_px / K ** 2 >= 150 and arch_px / K ** 2 >= 100, **seen)

tri = {n: int(sum(len(p.vertices) - 2 for p in o.data.polygons)) for n, o in meshes.items()}
rule("budget", sum(tri.values()) <= 90000, triangles=tri, total=sum(tri.values()), op002_total=62886, op003_total=64510, limit=90000)


# the GLB files themselves
def glb_read(path):
    import struct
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


def trunk_record(path, node_name):
    js, bin_ = glb_read(path)
    node = next(n for n in js["nodes"] if n.get("name") == node_name)
    rec = {"transform": {k: node[k] for k in ("matrix", "translation", "rotation", "scale") if k in node}, "attributes": {}}
    mesh = js["meshes"][node["mesh"]]
    for pi, prim in enumerate(mesh["primitives"]):
        for attr, ai in sorted(prim["attributes"].items()):
            b, acc = accessor_bytes(js, bin_, ai)
            rec["attributes"]["%d/%s" % (pi, attr)] = {"count": acc["count"], "sha256": hashlib.sha256(b).hexdigest()}
        b, acc = accessor_bytes(js, bin_, prim["indices"])
        rec["attributes"]["%d/indices" % pi] = {"count": acc["count"], "sha256": hashlib.sha256(b).hexdigest()}
        mat = js["materials"][prim["material"]]
        pbr = dict(mat.get("pbrMetallicRoughness", {}))
        tex = pbr.pop("baseColorTexture", None)
        rec["material_factors_%d" % pi] = {"pbr": pbr, "double_sided": mat.get("doubleSided", False)}
        if tex is not None:
            img = js["images"][js["textures"][tex["index"]]["source"]]
            bv = js["bufferViews"][img["bufferView"]]
            ib = bin_[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
            rec["bark_image_%d" % pi] = {"mime": img.get("mimeType"), "bytes": len(ib), "sha256": hashlib.sha256(ib).hexdigest()}
    return rec


r3_ = trunk_record(GLB, "ENV003_Oak_OP004_Trunk")
r2_ = trunk_record(GLB2, "ENV003_Oak_OP003_Trunk")
same = {k: r3_[k] == r2_.get(k) for k in r3_}
same_attr = {k: r3_["attributes"][k] == r2_["attributes"].get(k) for k in r3_["attributes"]}
rule("wood_frozen", all(same.values()) and all(same_attr.values()) and set(r3_["attributes"]) == set(r2_["attributes"]),
     op003_glb=os.path.basename(GLB2), op003_glb_sha256=hashlib.sha256(open(GLB2, "rb").read()).hexdigest(),
     equal=same, attributes_equal=same_attr, op004=r3_)

js3, bin3 = glb_read(GLB)
tan_rows = {}
tan_ok = True
for mesh in js3["meshes"]:
    for pi, prim in enumerate(mesh["primitives"]):
        for attr in ("TANGENT", "NORMAL"):
            if attr not in prim["attributes"]:
                continue
            b, acc = accessor_bytes(js3, bin3, prim["attributes"][attr])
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

res = "PASS" if all(r["pass"] for r in rules.values()) else "FAIL"
json.dump({"glb": os.path.basename(GLB), "sha256": hashlib.sha256(open(GLB, "rb").read()).hexdigest(),
           "result": res, "rules": rules, "reported": report}, open(REP, "w"), indent=1)
print("CHECK_OP004", res, {k: v["pass"] for k, v in rules.items()})
sys.exit(0 if res == "PASS" else 1)
