"""ENV-005 PP002 primary camp pine check (Fable). Reads the exported GLB in a fresh Blender scene and rules on what
Codex's dispatch at 528a80e asks of the tree itself. It shares no code with build_pine_pp002.py.

  blender -b --factory-startup --python-exit-code 1 -P check_pp002.py -- <pine_pp002.glb> <check_pp002.json> [<pine_pp002_build_info.json>]

Rules (exit 1 and result FAIL if any fails):
  parts      one root ENV005_Pine_PP002, a trunk mesh with material pine_pp002_bark and a crown mesh with
             material pine_pp002_foliage (wood and foliage separable for canopy fading); identity transforms;
             nothing else in the file: no camera, light, skin or animation
  budget     55,000 to 85,000 triangles (Codex: around or below PP001's 85,064)
  size       top between 2.90 and 3.00 m (Codex: roughly 2.95 m; PP001 2.951 m), the crown 1.90 to 2.15 m across
             in x and in y (Codex's range for the full spread; PP001 1.65 by 1.89 m), lowest point of the wood
             between 0.03 and 0.08 m under the ground
  trunk      one trunk on the ground pivot: the wood is one connected piece, and at every height from 0.05 to
             1.00 m the cut through it is one closed loop whose middle lies within 0.03 m of the pivot's axis
  collider   the wood stays inside the camp's collider and comes nearer to it at knee height than PP001's:
             no wood vertex lies further than 0.32 m from the axis, and at 0.35, 0.45 and 0.55 m the trunk's
             mean radius is 0.17 to 0.24 m (PP001: 0.14 m at 0.54 m)
  foot       the foot widens smoothly into the soil, without prongs. Round the axis in 24 sectors of 15 degrees
             the wood's reach falls or holds at every step up from 0.00 to 0.05, 0.12, 0.22, 0.34 and 0.45 m
             (3 mm of tolerance); at the ground every sector reaches at least 1.25 times the trunk's mean
             radius at 0.60 m, and the longest sector is at most 1.15 times the shortest (PP001's five roots
             reach 0.275 m from a column of 0.14 m)
  clearance  no wood from 0.80 to 1.45 m lies further than 0.20 m from the axis (no head-level wood outside
             the cylinder); no foliage lies below 0.90 m (PP001: 0.84 m). A figure 1.35 m tall (a body 0.259 m
             in radius up to 1.08 m, with a head 0.27 m in radius on it) is stood 0.579 m from the axis at
             72 places round the tree; the foliage's vertices and triangle middles are tested against it.
             Nowhere may foliage reach more than 0.10 m into the figure, and at no more than a third of the
             places more than 0.04 m.
  shells     the crown is a small number of closed pieces: 30 to 50 pieces, every edge of every piece shared by
             exactly two triangles, every piece facing outwards (positive volume)
  colours    the textures in the GLB hold the documented colours as sRGB bytes. The palette's darkest and
             lightest texels lie within 3 of 255 per channel of the documented end stops (0B2627 and BCD698),
             and the bark image's mean lies within 6 of 255 per channel of the documented mean (50341F; the
             base 5F3D24 with its grooves and the darkening up the trunk). With
             a build info file as third argument every palette texel must equal the builder's record within
             1 of 255, and the bark's mean on an 8 px grid likewise.
  light      the authored light is selective and soft. A crown triangle carries its light as the palette column
             of its texture coordinates (0 dark, 1 light). By area: the upward faces (normal more than 0.2 up)
             within 60 degrees of the key light's side (upper left front, azimuth 221 degrees) are at least 0.10
             lighter than those within 60 degrees of the opposite side; the upward faces are at least 0.15
             lighter than the downward ones; at most 15 % of the area is lighter than 0.85. No hot specks and no
             etched seams: across at most 0.5 % of the edges inside a piece do the two triangles differ by more
             than 0.30 of the palette's width.
  envelope   in the native projection (orthographic, 39.8 degrees down, looking along Godot -Z, 112.5 px per
             metre; an ID render at twice that scale, heights on screen above the pivot) the crown's crest lies
             245 to 262 px up, its lowest pixel 5 to 40 px up, it is 1.90 to 2.15 m wide, and at least 2 % of
             the tree's pixels are wood
  fringe     the crown's edge is broad lobes and not a fringe of fingers. In that render the crown's shape
             (holes filled) is opened with a disc 10 cm across: what is narrower than the disc goes. At most
             2.5 % of the shape may go (PP001 loses 5.0 % and fails this rule; the measured build loses 1.1 %),
             and the crown has at most 6 holes of 8 px or more through which something else shows. The shares
             at 4, 6, 8 and 12 cm and the outline's length over its convex hull's are reported.

The limits of collider (the radius band), foot, clearance (the figure), shells (the count), colours (the bark's
mean), light, envelope and fringe were set after a build was measured. They guard a later build against losing what this one shows; they are not a standard
the look was derived from. Budget, height, spread, the 0.32 m collider and the figure's height and distance are
Codex's, given before the tree was built.

With CHECK_STEM=PP001 in the environment the same measures run on PP001's GLB for comparison (its names and
materials differ, its rules are not expected to pass).

Reported and not ruled on: the lowest foliage over each quarter of the plan, the foliage's lowest height over the
ring a figure stands on, the gap between bark and collider at knee height, and the trunk's width on screen.

The ID render: Cycles, emission only (wood red, crown green, background black), 1 sample per pixel, 225 px per
metre, orthographic.
"""
import bpy, sys, os, json, math, hashlib, struct
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, REP = argv[0], argv[1]
INFO = argv[2] if len(argv) > 2 else None
STEM = os.environ.get("CHECK_STEM", "PP002")
OLD = STEM == "PP001"
COLLIDER, FIG_D, FIG_H, HEAD_R, BODY_R = 0.32, 0.579, 1.35, 0.27, 0.259
THIN_MAX = 0.025
rules = {}


def rule(name, ok, **detail):
    rules[name] = {"pass": bool(ok), "detail": detail}


def r3(v):
    return round(float(v), 3)


def finish():
    res = "PASS" if all(r["pass"] for r in rules.values()) else "FAIL"
    json.dump({"glb": os.path.basename(GLB), "sha256": hashlib.sha256(open(GLB, "rb").read()).hexdigest(),
               "result": res, "rules": rules, "reported": report}, open(REP, "w"), indent=1)
    print("CHECK_%s" % STEM, res, {k: v["pass"] for k, v in rules.items()})
    sys.exit(0 if res == "PASS" else 1)


report = {}
raw = open(GLB, "rb").read()
jlen = struct.unpack("<I", raw[12:16])[0]
gj = json.loads(raw[20:20 + jlen])
extras = {k: len(gj[k]) for k in ("cameras", "skins", "animations") if gj.get(k)}
if gj.get("extensions", {}).get("KHR_lights_punctual"):
    extras["lights"] = len(gj["extensions"]["KHR_lights_punctual"].get("lights", []))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=GLB)
objs = list(bpy.data.objects)
roots = [o for o in objs if o.parent is None]
meshes = {o.name: o for o in objs if o.type == "MESH"}
trunk = meshes.get("ENV005_Pine_%s_Trunk" % STEM)
crown = meshes.get("ENV005_Pine_%s_Crown" % STEM)
mats = {n: [s.material.name.split(".")[0] for s in o.material_slots] for n, o in meshes.items()}
BARK_MAT, FOL_MAT = ("pine_bark", "pine_foliage") if OLD else ("pine_pp002_bark", "pine_pp002_foliage")
ident = all(max(abs(o.matrix_world[i][j] - (i == j)) for i in range(4) for j in range(4)) < 1e-6 for o in objs)
ok_parts = (len(roots) == 1 and roots[0].name == "ENV005_Pine_%s" % STEM and len(meshes) == 2 and len(objs) == 3
            and trunk is not None and crown is not None and mats.get(trunk.name if trunk else "") == [BARK_MAT]
            and mats.get(crown.name if crown else "") == [FOL_MAT] and ident and not extras)
rule("parts", ok_parts, roots=[o.name for o in roots], meshes=mats, objects=len(objs), identity_transforms=ident,
     cameras_lights_skins_animations=extras)
if not ok_parts:
    finish()
tri = {n: int(sum(len(p.vertices) - 2 for p in o.data.polygons)) for n, o in meshes.items()}
rule("budget", 55000 <= sum(tri.values()) <= 85000, triangles=tri, total=sum(tri.values()), pp001_total=85064)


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


tv, tvi, tuv = arrays(trunk)
cv, cvi, cuv = arrays(crown)
mn, mx = np.minimum(tv.min(0), cv.min(0)), np.maximum(tv.max(0), cv.max(0))
csize = cv.max(0) - cv.min(0)
rule("size", 2.90 <= mx[2] <= 3.00 and 1.90 <= csize[0] <= 2.15 and 1.90 <= csize[1] <= 2.15 and -0.08 <= tv[:, 2].min() <= -0.03,
     top_m=r3(mx[2]), crown_across_m=[r3(csize[0]), r3(csize[1])], wood_lowest_m=r3(tv[:, 2].min()),
     bounds_min_m=[r3(v) for v in mn], bounds_max_m=[r3(v) for v in mx], pp001_size_m=[1.655, 1.89, 2.951])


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


twv = weld(tv)[tvi]
tp = pieces(twv)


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
     greatest_wood_radius_m=r3(rad.max()), collider_radius_m=COLLIDER, mean_radius_at_knee_m=knee,
     pp001_radius_at_0_54_m=0.14)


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
cmid = cv[cvi].mean(1)
pts = np.vstack([cv, cmid])
low = float(cv[:, 2].min())
deep = []
for k in range(72):
    a = math.radians(5.0 * k)
    cx, cy = FIG_D * math.cos(a), FIG_D * math.sin(a)
    d = np.hypot(pts[:, 0] - cx, pts[:, 1] - cy)
    body = np.where(pts[:, 2] <= FIG_H - HEAD_R, np.minimum(BODY_R - d, (FIG_H - HEAD_R) - pts[:, 2] + HEAD_R), -1.0)
    hd = HEAD_R - np.sqrt(d * d + (pts[:, 2] - (FIG_H - HEAD_R)) ** 2)
    deep.append(float(max(body.max(), hd.max(), 0.0)))
deep = np.array(deep)
pr = np.hypot(pts[:, 0], pts[:, 1])
ring = (pr >= FIG_D - BODY_R) & (pr <= FIG_D + BODY_R)
paz = (np.degrees(np.arctan2(pts[:, 1], pts[:, 0])) % 360 // 15).astype(int)
ring_low = [float(pts[ring & (paz == k), 2].min()) if (ring & (paz == k)).any() else None for k in range(24)]
vals = [v for v in ring_low if v is not None]
report["lowest_foliage_over_the_figures_ring_m"] = {"ring_m": [r3(FIG_D - BODY_R), r3(FIG_D + BODY_R)], "least": r3(min(vals)),
                                                    "median": r3(np.median(vals)), "greatest": r3(max(vals)),
                                                    "by_sector_of_15_deg": [None if v is None else r3(v) for v in ring_low]}
quarters = {}
for name, sel in (("front_left", (cv[:, 0] < 0) & (cv[:, 1] < 0)), ("front_right", (cv[:, 0] >= 0) & (cv[:, 1] < 0)),
                  ("back_left", (cv[:, 0] < 0) & (cv[:, 1] >= 0)), ("back_right", (cv[:, 0] >= 0) & (cv[:, 1] >= 0))):
    quarters[name] = r3(cv[sel, 2].min())
report["lowest_foliage_m_by_quarter_of_plan"] = quarters
rule("clearance", wood_head <= 0.20 and low >= 0.90 and deep.max() <= 0.10 and (deep > 0.04).mean() <= 1 / 3,
     greatest_wood_radius_0_80_to_1_45_m=r3(wood_head), lowest_foliage_m=r3(low), pp001_lowest_foliage_m=0.84,
     figure={"height_m": FIG_H, "distance_m": FIG_D, "body_radius_m": BODY_R, "head_radius_m": HEAD_R, "places": 72},
     foliage_deepest_into_figure_m=r3(deep.max()), places_with_more_than_0_04_m=int((deep > 0.04).sum()),
     places_with_any=int((deep > 0.0).sum()), places_clear=int((deep <= 0.0).sum()),
     median_depth_m=r3(np.median(deep)), depth_by_place_m=[r3(v) for v in deep])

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
rule("shells", 30 <= len(ids) <= 50 and bad_edges == 0 and inward == 0, pieces=len(ids), edges=len(edge_n),
     edges_not_shared_by_two_triangles=bad_edges, pieces_facing_inwards=inward,
     triangles_largest_and_smallest_piece=[sizes[0], sizes[-1]], crown_volume_m3=r3(sum(vol.values())))


# colours: the embedded images, as sRGB bytes
def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float)


def image_bytes(mat_name):
    m = next(m for m in bpy.data.materials if m.name.split(".")[0] == mat_name)
    img = next(n.image for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image)
    w, h = img.size
    return np.round(np.array(img.pixels[:]).reshape(h, w, 4)[:, :, :3] * 255), img.colorspace_settings.name


hx = lambda c: "%02X%02X%02X" % tuple(int(round(v)) for v in c)
pal, pal_cs = image_bytes(FOL_MAT)
bark, bark_cs = image_bytes(BARK_MAT)
PAL_W = pal.shape[1]
if OLD:
    rule("colours", False, note="PP001 carries baked images, not a palette; not measured")
else:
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

# light: the palette column of every crown triangle
if OLD:
    rule("light", False, note="PP001 carries baked images, not a palette; not measured")
else:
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
    lt = {"key_side_azimuth_deg": KEY_AZ, "upward_faces_on_key_side": r3(lit), "upward_faces_on_far_side": r3(far),
          "key_side_less_far_side": r3(lit - far), "upward_faces": r3(wmean(up)), "downward_faces": r3(wmean(down)),
          "upward_less_downward": r3(wmean(up) - wmean(down)), "area_share_lighter_than_0_85": r3(area[val > 0.85].sum() / area.sum()),
          "area_share_darker_than_0_10": r3(area[val < 0.10].sum() / area.sum()),
          "edges_compared": int(shared), "edges_with_step_over_0_30": int(big), "share_of_edges_with_step_over_0_30": round(float(big / max(shared, 1)), 5)}
    rule("light", lit - far >= 0.10 and wmean(up) - wmean(down) >= 0.15 and lt["area_share_lighter_than_0_85"] <= 0.15
         and big / max(shared, 1) <= 0.005, **lt)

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
crown.data.materials.clear()
crown.data.materials.append(emit("id_crown", (0, 1, 0)))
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
W, H = 900, 900                      # 4.0 m by 4.0 m of screen
MID_UP = 1.15                        # the frame's middle is this many metres of screen above the pivot
sc.render.resolution_x, sc.render.resolution_y = W, H
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.ortho_scale = W / PPM
cam.data.clip_end = 400
sc.collection.objects.link(cam)
sc.camera = cam
ANG = math.radians(39.8)
d = Vector((0, -math.cos(ANG), math.sin(ANG)))       # from the scene towards the camera
upv = Vector((0, math.sin(ANG), math.cos(ANG)))      # screen up
cam.location = upv * MID_UP + d * 60
cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
tmp = os.path.join(os.path.dirname(os.path.abspath(REP)), "_check_pp002_id.png")
sc.render.filepath = tmp
bpy.ops.render.render(write_still=True)
img = bpy.data.images.load(tmp)
px = np.array(img.pixels[:]).reshape(H, W, 4)[::-1]            # row 0 at the top
bpy.data.images.remove(img)
os.remove(tmp)
wood, leaf = px[:, :, 0] > 0.5, px[:, :, 1] > 0.5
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
finish()
