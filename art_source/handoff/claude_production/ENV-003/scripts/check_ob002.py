"""ENV-003 OB002 background oak check (Fable). Reads the exported GLB in a fresh Blender scene and rules on what
Codex's dispatch at ae431fc asks of the tree itself. It shares no code with build_oak_ob002.py. OB001's thirteen
rules (check_ob001.py) are kept with OB002's names; size, clearance and envelope are held to OB001's measured
values, and three rules are added: wood_frozen, palette_same and tangents.

  blender -b --factory-startup --python-exit-code 1 -P check_ob002.py -- <oak_ob002.glb> <check_ob002.json> <oak_ob001.glb> [<oak_ob002_build_info.json>]

Rules (exit 1 and result FAIL if any fails):
  parts      one root ENV003_Oak_OB002, a trunk mesh with material oak_ob002_bark and a foliage mesh with
             material oak_ob002_foliage; identity transforms
  budget     25,000 to 40,000 triangles (Codex: near 33,000 and under 40,000 per tree; OB001 has 33,271)
  size       top between 3.78 and 3.86 m, bounds in plan at most 3.05 by 3.10 m (OB001: 3.811 m, 2.99 by 3.075 m),
             lowest point at the ground
  trunk, flare, fork, bark_uv   OB001's rules on the wood, unchanged (the wood is OB001's)
  clearance  no foliage lies below 1.95 m (OB001: 1.98 m), and no wood from 0.90 to 1.40 m lies further than
             0.31 m from the axis
  any_yaw    the authored light knows no side: OB001's measure and limits (8 sectors of 45 degrees at most 0.035
             of the palette's width from the whole crown's mean column; four splits into halves at most 0.02)
  normals    the leaves are shaded as rounded groups: for at least 40 % of the foliage's triangle corners the
             shading normal stands more than 25 degrees from the triangle's own normal
  colours    OB001's encoding check on the embedded images (palette end stops with the leaf gain, bark mean within
             12 of 255 of 8E6238, sRGB); with a build info file every palette texel equals the builder's record
             within 1 of 255
  envelope   in the native projection (orthographic, 39.8 degrees down, 112.5 px per metre; an ID render at twice
             that scale, heights on screen above the pivot) the foliage's crest lies within 8 px of OB001's 342.2 px,
             its lowest pixel within 8 px of OB001's 68.2 px, and its width within 0.08 m of OB001's 2.991 m
  wood_seen  in that projection at least 5 % of the tree's pixels are wood
  wood_frozen  OB002's wood is OB001's: read straight from the two GLB files (not through the importer), the trunk
             node's transform, every vertex attribute of its mesh (positions, normals, tangents, UVs), its
             triangle indices, its material's factors and the bark image's bytes are byte for byte the same. Only
             the names differ.
  palette_same the foliage material's palette image holds the same texels as OB001's (decoded from both GLBs),
             and the two foliage materials have the same factors
  tangents   every tangent in the GLB is finite, its x, y and z have a length within 0.001 of 1 and its w is 1
             or -1; every normal is finite with a length within 0.001 of 1

The limits of size, clearance and envelope hold OB002 to OB001's measured outline: Codex asked to keep OB001's
dimensions. The others are OB001's.

Reported and not ruled on: the lowest foliage over each quarter of the plan, the mean palette column of every
sector, and the trunk's width on screen 0.45 m up.

The ID render: Cycles, emission only (wood red, foliage green, background black), 1 sample per pixel, 225 px per
metre, orthographic.
"""
import bpy, sys, os, json, math, hashlib
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, REP, GLB1 = argv[0], argv[1], argv[2]
INFO = argv[3] if len(argv) > 3 else None
STEM = "OB002"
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
trunk = meshes.get("ENV003_Oak_%s_Trunk" % STEM)
fol = meshes.get("ENV003_Oak_%s_Foliage" % STEM)
mats = {n: [s.material.name.split(".")[0] for s in o.material_slots] for n, o in meshes.items()}
BARK_MAT, FOL_MAT = "oak_%s_bark" % STEM.lower(), "oak_%s_foliage" % STEM.lower()
ident = all(max(abs(o.matrix_world[i][j] - (i == j)) for i in range(4) for j in range(4)) < 1e-6 for o in objs)
ok_parts = (len(roots) == 1 and roots[0].name == "ENV003_Oak_%s" % STEM and len(meshes) == 2 and trunk is not None
            and fol is not None and mats.get(trunk.name if trunk else "") == [BARK_MAT]
            and mats.get(fol.name if fol else "") == [FOL_MAT] and ident)
rule("parts", ok_parts, roots=[o.name for o in roots], meshes=mats, identity_transforms=ident)
if not ok_parts:
    json.dump({"glb": os.path.basename(GLB), "result": "FAIL", "rules": rules}, open(REP, "w"), indent=1)
    print("CHECK_OB002 FAIL", {k: v["pass"] for k, v in rules.items()})
    sys.exit(1)
tri = {n: int(sum(len(p.vertices) - 2 for p in o.data.polygons)) for n, o in meshes.items()}
rule("budget", 25000 <= sum(tri.values()) <= 40000, triangles=tri, total=sum(tri.values()), ob001_total=33271,
     codex_aim=33000, limit=40000)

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
rule("size", 3.78 <= mx[2] <= 3.86 and size[0] <= 3.05 and size[1] <= 3.10 and -0.05 <= mn[2] <= 0.02,
     top_m=r3(mx[2]), bounds_min_m=[r3(v) for v in mn], bounds_max_m=[r3(v) for v in mx], size_m=[r3(v) for v in size],
     ob001_size_m=[2.99, 3.075, 3.831])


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



def cut_segments(z):
    """the cut through the wood at height z as line segments in plan, one per triangle that crosses it"""
    zz = tv[tvi][:, :, 2]
    out = []
    for t in np.nonzero((zz.min(1) < z) & (zz.max(1) > z))[0]:
        ends = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            pa, pb = tv[tvi[t, a]], tv[tvi[t, b]]
            if (pa[2] - z) * (pb[2] - z) < 0:
                ends.append((pa + (z - pa[2]) / (pb[2] - pa[2]) * (pb - pa))[:2])
        if len(ends) == 2:
            out.append(ends)
    return np.array(out)


def solid(z, cell=0.005, half=1.1):
    """the wood's solid cross-section at height z on a grid of 5 mm cells: the cut's segments are drawn, the
    outside is flooded from the border, and what the flood does not reach is wood. Shells that lie inside the
    wood, where trunk and roots pass through each other, do not count. Returns the pieces of 40 cells or more
    (8-connected) and, for every solid cell, its radius from the axis and its azimuth."""
    seg = cut_segments(z)
    n = int(round(2 * half / cell))
    wall = np.zeros((n, n), dtype=bool)
    for p, q in seg:
        k = int(math.ceil(np.linalg.norm(q - p) / (cell * 0.5))) + 1
        ij = np.floor((p + np.linspace(0, 1, k + 1)[:, None] * (q - p) + half) / cell).astype(int)
        ij = ij[(ij >= 0).all(1) & (ij < n).all(1)]
        wall[ij[:, 1], ij[:, 0]] = True
    outside = np.zeros_like(wall)
    outside[0, :] = outside[-1, :] = outside[:, 0] = outside[:, -1] = True
    outside &= ~wall
    while True:                                   # flood through edge neighbours; a drawn wall stops it
        grow = outside.copy()
        grow[1:, :] |= outside[:-1, :]
        grow[:-1, :] |= outside[1:, :]
        grow[:, 1:] |= outside[:, :-1]
        grow[:, :-1] |= outside[:, 1:]
        grow &= ~wall
        if (grow == outside).all():
            break
        outside = grow
    wood_ = ~outside
    label = np.zeros(wood_.shape, dtype=np.int32)
    sizes = []
    for r0, c0 in np.argwhere(wood_):
        if label[r0, c0]:
            continue
        stack, cnt = [(r0, c0)], 0
        label[r0, c0] = len(sizes) + 1
        while stack:
            r_, c_ = stack.pop()
            cnt += 1
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    rr, cc = r_ + dr, c_ + dc
                    if 0 <= rr < n and 0 <= cc < n and wood_[rr, cc] and not label[rr, cc]:
                        label[rr, cc] = len(sizes) + 1
                        stack.append((rr, cc))
        sizes.append(cnt)
    ys, xs = np.nonzero(wood_)
    x, y = (xs + 0.5) * cell - half, (ys + 0.5) * cell - half
    return sum(1 for c in sizes if c >= 40), np.hypot(x, y), np.arctan2(y, x), [float(np.ptp(x)) + cell, float(np.ptp(y)) + cell]


slices, trunk_ok = [], True
for z in np.arange(0.30, 1.2001, 0.05):
    c = cut(float(z))
    row = {"z_m": round(float(z), 2), "pieces": len(c)}
    good = len(c) == 1
    if good:
        cx, cy = 0.5 * sum(c[0]["x"]), 0.5 * sum(c[0]["y"])
        row.update(middle_m=[r3(cx), r3(cy)], width_x_m=r3(c[0]["x"][1] - c[0]["x"][0]), width_y_m=r3(c[0]["y"][1] - c[0]["y"][0]))
        good = abs(cx) <= 0.06 and abs(cy) <= 0.06
    trunk_ok &= good
    slices.append(row)
rule("trunk", trunk_ok, slices=slices)

# the flare: the solid cross-section at several heights, its pieces and its reach in 24 sectors
SECT = 24
prof = {}
for z in (0.03, 0.10, 0.20, 0.35, 0.50, 0.80):
    pieces, rad, az, across = solid(z)
    k = ((az + math.pi) / (2 * math.pi) * SECT).astype(int) % SECT
    per = [float(rad[k == i].max()) if (k == i).any() else 0.0 for i in range(SECT)]
    prof[z] = {"pieces": pieces, "mean": float(np.mean(per)), "least": float(np.min(per)), "most": float(np.max(per)),
               "across": across}
zs = sorted(prof)
ref_r = prof[0.80]["mean"]
flare_ok = (prof[0.03]["pieces"] == 1 and prof[0.10]["pieces"] == 1 and prof[0.03]["least"] >= 1.25 * ref_r
            and prof[0.10]["least"] >= 1.25 * ref_r
            and all(prof[a]["mean"] > prof[b]["mean"] for a, b in zip(zs, zs[1:]))
            and all(1.10 <= w <= 1.60 for w in prof[0.03]["across"]))
rule("flare", flare_ok, sectors=SECT,
     outline_radius_m={"%.2f" % z: {"pieces": prof[z]["pieces"], "mean": r3(prof[z]["mean"]), "least": r3(prof[z]["least"]),
                                    "most": r3(prof[z]["most"])} for z in zs},
     least_radius_at_0_03_over_mean_at_0_80=r3(prof[0.03]["least"] / ref_r),
     least_radius_at_0_10_over_mean_at_0_80=r3(prof[0.10]["least"] / ref_r),
     across_at_0_03_m=[r3(w) for w in prof[0.03]["across"]], bk001_across_at_0_03_m=[1.338, 1.138])

fork_z = None
for z in np.arange(1.00, 2.2001, 0.02):
    if len(cut(float(z))) > 1:
        fork_z = float(z)
        break
high = cut(2.00)
rule("fork", fork_z is not None and fork_z >= 1.40 and len(high) >= 4,
     lowest_height_with_more_than_one_piece_m=None if fork_z is None else round(fork_z, 2),
     pieces_at_2_00_m=len(high), piece_widths_x_at_2_00_m=[r3(q["x"][1] - q["x"][0]) for q in high])

# clearance: sample the wood's surface every 15 mm or closer
p3 = tv[tvi]
samples = [tv]
for t in np.nonzero(p3[:, :, 2].min(1) < 1.75)[0]:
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
band = (wz >= 0.90) & (wz <= 1.40)
clr = {"wood_samples": int(len(wp)), "wood_max_radius_0_90_to_1_40_m": round(float(rho[band].max()), 4), "limit_m": 0.31,
       "lowest_foliage_m": r3(fv[:, 2].min()), "lowest_foliage_limit_m": 1.95, "ob001_lowest_foliage_m": 1.98}
rule("clearance", clr["wood_max_radius_0_90_to_1_40_m"] <= 0.31 and clr["lowest_foliage_m"] >= 1.95, **clr)

# any yaw: the authored light by sector, from the foliage's texture coordinates
fvi, fli = tri_arrays(fol)
fme = fol.data
fnl = len(fme.loops)
fuv = np.empty(fnl * 2)
fme.uv_layers.active.data.foreach_get("uv", fuv)
fuv = fuv.reshape(fnl, 2)
f3 = fv[fvi]
f_area = 0.5 * np.linalg.norm(np.cross(f3[:, 1] - f3[:, 0], f3[:, 2] - f3[:, 0]), axis=1)
f_col = fuv[fli][:, :, 0].mean(1)                # the palette column, 0 to 1: the authored light
f_cen = f3.mean(1)
f_az = np.degrees(np.arctan2(f_cen[:, 1], f_cen[:, 0])) % 360
whole = float((f_col * f_area).sum() / f_area.sum())
sect8 = []
for i in range(8):
    s_ = (f_az >= i * 45) & (f_az < (i + 1) * 45)
    sect8.append(float((f_col[s_] * f_area[s_]).sum() / max(f_area[s_].sum(), 1e-9)))
halves = {}
for name, a0 in (("front_back", 0.0), ("left_right", 90.0), ("diagonal_a", 45.0), ("diagonal_b", 135.0)):
    s_ = ((f_az - a0) % 360) < 180
    halves[name] = abs(float((f_col[s_] * f_area[s_]).sum() / f_area[s_].sum())
                       - float((f_col[~s_] * f_area[~s_]).sum() / f_area[~s_].sum()))
sec_dev = max(abs(v - whole) for v in sect8)
rule("any_yaw", sec_dev <= 0.035 and max(halves.values()) <= 0.02, mean_palette_column=round(whole, 4),
     by_sector_of_45_degrees=[round(v, 4) for v in sect8], greatest_sector_difference=round(sec_dev, 4),
     difference_between_halves={k: round(v, 4) for k, v in halves.items()},
     op002_in_the_same_measure={"greatest_sector_difference": 0.036, "greatest_difference_between_halves": 0.043})

# curved normals: the shading normal of a corner against its triangle's own normal
fme.calc_normals_split()
ln_ = np.empty(fnl * 3)
fme.loops.foreach_get("normal", ln_)
ln_ = ln_.reshape(fnl, 3)[fli]                    # (nt, 3, 3)
fn_ = np.cross(f3[:, 1] - f3[:, 0], f3[:, 2] - f3[:, 0])
fn_ /= np.maximum(np.linalg.norm(fn_, axis=1, keepdims=True), 1e-12)
cosang = np.abs((ln_ * fn_[:, None, :]).sum(2))   # leaves are seen from both faces: the sign carries nothing
ang = np.degrees(np.arccos(np.clip(cosang, 0, 1)))
share25 = float((ang > 25).mean())
rule("normals", share25 >= 0.40, share_of_corners_over_25_degrees=round(share25, 4),
     median_angle_degrees=round(float(np.median(ang)), 1), op002_share=0.6037)

# bark UVs
V_TILE = 5.6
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
on_trunk = (cen[:, 2] > 0.30) & (cen[:, 2] < 1.20) & (np.hypot(cen[:, 0], cen[:, 1]) < 0.42)
bs["wide_triangles"] = int(wide.sum())
bs["wide_triangles_above_1_80_m"] = int((wide & ~under).sum())
bs["wide_triangles_below_0_30_m"] = int((wide & (cen[:, 2] < 0.30)).sum())
bs["wide_triangles_on_trunk_0_30_to_1_20_m"] = int((wide & on_trunk).sum())
bs["trunk_triangles_0_30_to_1_20_m"] = int(on_trunk.sum())
bs["area_share_wide_below_1_80_m"] = round(float(area[wide & under].sum() / max(area[under].sum(), 1e-9)), 4)
loop_v = np.empty(nl, dtype=np.int32)
me.loops.foreach_get("vertex_index", loop_v)
trho = np.hypot(tv[:, 0], tv[:, 1])
lm = ((tv[:, 2] > 0.40) & (tv[:, 2] < 1.10) & (trho < 0.42))[loop_v]
v_fit = round(abs(float(np.polyfit(tv[loop_v[lm], 2], uvs[lm, 1], 1)[0])), 4)
lr = ((np.abs(tv[:, 2] - 0.8) < 0.06) & (trho < 0.42))[loop_v]
wrap = r3(uvs[lr, 0].max() - uvs[lr, 0].min())
want = 1 / V_TILE
rule("bark_uv", bs["wide_triangles_on_trunk_0_30_to_1_20_m"] == 0 and bs["trunk_triangles_0_30_to_1_20_m"] >= 60
     and bs["area_share_wide_below_1_80_m"] <= 0.065
     and bs["share_u_span_over_0_80"] <= 0.055 and bs["area_share_u_span_over_0_80"] <= 0.05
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


pal, pal_cs = image_bytes(FOL_MAT)
bark, bark_cs = image_bytes(BARK_MAT)
luma = pal @ np.array([0.2126, 0.7152, 0.0722])
dark = pal.reshape(-1, 3)[luma.argmin()]
light = pal.reshape(-1, 3)[luma.argmax()]
bark_mean = bark.reshape(-1, 3).mean(0)
hx = lambda c: "%02X%02X%02X" % tuple(int(round(v)) for v in c)
GAIN_TIP, ADD_TIP = np.array([1.06, 1.06, 1.02]), np.array([0.02 * 255, 0, 0])
want_dark = hexc("1A3A1F") * 0.82
want_light = np.minimum(255.0, hexc("BFD044") * GAIN_TIP + ADD_TIP)
op002_light = np.minimum(255.0, hexc("D6E450") * GAIN_TIP + ADD_TIP)
col = {"palette_px": [int(pal.shape[1]), int(pal.shape[0])], "palette_colour_space": pal_cs, "bark_colour_space": bark_cs,
       "palette_darkest": hx(dark), "documented_darkest": hx(want_dark), "documented_first_stop": "1A3A1F",
       "palette_lightest": hx(light), "documented_lightest": hx(want_light), "documented_last_stop": "BFD044",
       "op002_documented_lightest": hx(op002_light), "bark_mean": hx(bark_mean), "documented_bark_base": "8E6238"}
col_ok = (pal_cs == "sRGB" and bark_cs == "sRGB" and np.abs(dark - want_dark).max() <= 3
          and np.abs(light - want_light).max() <= 3 and np.abs(bark_mean - hexc("8E6238")).max() <= 12
          and bool((light < op002_light).all()))
if INFO:
    info = json.load(open(INFO))
    rec = np.array([[hexc(h) for h in row] for row in info["palette_rows_hex"]])
    worst = float(np.abs(rec - pal).max()) if rec.shape == pal.shape else 999.0
    col.update(build_info=os.path.basename(INFO), palette_worst_difference_from_record=worst)
    col_ok = col_ok and worst <= 1.0
rule("colours", col_ok, **col)

quarters = {}
for name, sel in (("front_left", (fv[:, 0] < 0) & (fv[:, 1] < 0)), ("front_right", (fv[:, 0] >= 0) & (fv[:, 1] < 0)),
                  ("back_left", (fv[:, 0] < 0) & (fv[:, 1] >= 0)), ("back_right", (fv[:, 0] >= 0) & (fv[:, 1] >= 0))):
    quarters[name] = r3(fv[sel, 2].min())
report = {"lowest_foliage_m_by_quarter_of_plan": quarters}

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
tmp = os.path.join(os.path.dirname(os.path.abspath(REP)), "_check_ob002_id.png")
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
knee_row = int(round(piv_r - 0.45 * math.cos(ANG) * PPM))
env = {"projection": "orthographic, 39.8 degrees down, along Godot -Z; px at 112.5 px per metre, above the pivot",
       "foliage_crest_px": round(crest, 1), "crest_limits_px": [334.2, 350.2],
       "foliage_lowest_px": round(under_px, 1), "lowest_limits_px": [60.2, 76.2],
       "foliage_width_m": r3(width), "width_limits_m": [2.911, 3.071],
       "foliage_left_of_pivot_m": r3((piv_c - int(lcols[0])) / PPM),
       "foliage_right_of_pivot_m": r3((int(lcols[-1]) + 1 - piv_c) / PPM),
       "ob001": {"foliage_crest_px": 342.2, "foliage_lowest_px": 68.2, "foliage_width_m": 2.991}}
report["trunk_width_on_screen_0_45_m_up_m"] = r3(wood[knee_row].sum() / PPM)
rule("envelope", 334.2 <= crest <= 350.2 and 60.2 <= under_px <= 76.2 and 2.911 <= width <= 3.071, **env)
share = float(wood.sum() / (wood | leaf).sum())
rule("wood_seen", share >= 0.05, wood_share_of_tree_px=round(share, 4))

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


r3_ = trunk_record(GLB, "ENV003_Oak_OB002_Trunk")
r2_ = trunk_record(GLB1, "ENV003_Oak_OB001_Trunk")
same = {k: r3_[k] == r2_.get(k) for k in r3_}
same_attr = {k: r3_["attributes"][k] == r2_["attributes"].get(k) for k in r3_["attributes"]}
rule("wood_frozen", all(same.values()) and all(same_attr.values()) and set(r3_["attributes"]) == set(r2_["attributes"]),
     ob001_glb=os.path.basename(GLB1), ob001_glb_sha256=hashlib.sha256(open(GLB1, "rb").read()).hexdigest(),
     equal=same, attributes_equal=same_attr, ob002=r3_)


def foliage_palette(path, node_name):
    """the foliage material's factors and its palette image, decoded through Blender's image loader"""
    js, bin_ = glb_read(path)
    node = next(n for n in js["nodes"] if n.get("name") == node_name)
    prim = js["meshes"][node["mesh"]]["primitives"][0]
    mat = js["materials"][prim["material"]]
    pbr = dict(mat.get("pbrMetallicRoughness", {}))
    tex = pbr.pop("baseColorTexture")
    img = js["images"][js["textures"][tex["index"]]["source"]]
    bv = js["bufferViews"][img["bufferView"]]
    ib = bin_[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
    tmp_ = os.path.join(os.path.dirname(os.path.abspath(REP)), "_check_ob002_palette.png")
    open(tmp_, "wb").write(ib)
    im = bpy.data.images.load(tmp_)
    w_, h_ = im.size
    pxl = np.round(np.array(im.pixels[:]).reshape(h_, w_, 4)[:, :, :3] * 255)
    bpy.data.images.remove(im)
    os.remove(tmp_)
    return {"pbr": pbr, "double_sided": mat.get("doubleSided", False)}, pxl, hashlib.sha256(ib).hexdigest()


f2, p2, h2 = foliage_palette(GLB, "ENV003_Oak_OB002_Foliage")
f1, p1, h1 = foliage_palette(GLB1, "ENV003_Oak_OB001_Foliage")
pw = float(np.abs(p2 - p1).max()) if p2.shape == p1.shape else 999.0
rule("palette_same", f2 == f1 and pw == 0.0, factors_equal=f2 == f1, ob002_factors=f2, palette_size=list(p2.shape[:2]),
     worst_texel_difference=pw, ob002_png_sha256=h2, ob001_png_sha256=h1)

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
print("CHECK_OB002", res, {k: v["pass"] for k, v in rules.items()})
sys.exit(0 if res == "PASS" else 1)
