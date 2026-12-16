"""ENV-003 OP005 oak check (Fable). Reads the exported GLB in a fresh Blender scene and rules on what Codex's
review at ab25ce5 asks of the tree. It shares no code with build_oak_op005.py. It is check_op004.py with OP005's
names, the wood measured beside OP004's (the same measures run on OP004's GLB), the foliage compared with OP004's
byte for byte, and new reports on the lower wood.

  blender -b --factory-startup --python-exit-code 1 -P check_op005.py -- <oak_op005.glb> <check_op005.json> <oak_op004.glb> [<oak_op005_build_info.json>]

Rules (exit 1 and result FAIL if any fails). Kept from check_op004.py with the same limits:
  parts, size, trunk, roots, fork, clearance, bark_uv, colours, envelope, tent_gap, wood_seen, budget, tangents
  (see check_op004.py; trunk and roots are OP001's rules, clearance and envelope Codex's).
New for OP005:
  legs         the check figure's legs and boots (a proxy with ASSUMED sizes, as no player mesh is in this
               branch): two legs 0.065 m in radius from 0.12 to 0.55 m, their axes 0.085 m either side of the
               figure's axis; under each a boot 0.10 m wide, 0.26 m long and 0.12 m tall with its toe 0.16 m
               ahead of the leg's axis. The figure stands at contact (axis 0.579 m from the pivot) at any azimuth
               and faces any way, so the legs can come to 0.579 - 0.085 - 0.065 = 0.429 m from the pivot's axis
               and a toe to 0.579 - 0.16 = 0.419 m. Ruled: no wood from 0.12 to 0.55 m lies 0.429 m or more from
               the axis. Reported: the highest wood 0.419 m or more from the axis (what a boot meets), and the
               same for OP004.
  footprint    the roots keep OP004's footprint envelope: the cut at 0.03 m stays within 1.40 m across (OP001's
               rule) and within 0.20 m of OP004's extent on every side; the plan bounds of the wood below 0.30 m
               stay inside the foliage's plan bounds.
  lower_wood   the new wood is one closed surface on the ground: after welding the importer's seam splits, every
               open edge lies at the buried cut (-0.02 m), no edge has more than two triangles, every edge is
               used once in each direction by its two triangles, and no triangle below 1.40 m has its normal
               against its winding. Triangles that cross each other (not neighbours) below 1.40 m: none.
  grain        the bark runs on below the fork: below 1.40 m no edge of the wood is a UV seam (a seam is an edge
               whose two triangles disagree in v, or in u by other than whole tiles, which the image repeats);
               from 1.40 to 1.80 m there are no more seam metres than OP004 has, and fewer whose offset is 2
               texels or more. Below 1.30 m every corner follows the documented convention (u three tiles round
               OP002's trunk axis from the back, v the axis length from the ground over 4.2 m): u within 0.03 tile
               (whole tiles free) at 0.15 m or more from the axis, v within 1 texel. The axis here is the straight
               line through OP002's trunk points; the builder's is a smooth curve through them, so u may differ a
               little. Reported: seam metres by height band, and the bark's texels per metre in its most
               and least stretched direction by part.
  foliage_frozen  OP005's foliage is OP004's: read straight from the two GLB files, the foliage node's
               transform, every vertex attribute (positions, normals, tangents, UVs), its triangle indices,
               its material's factors and the palette image's bytes are byte for byte the same.
  wood_kept    every corner of OP004's wood at 1.39 m or higher is in OP005's wood at the same position and no
               other corner is there (so every branch attachment and bough contact is OP004's); from 1.80 m up
               every (position, UV) pair is OP004's; from 1.50 m up every normal the GLB carries at a corner is
               within 0.1 degrees of OP004's there.
  material     the bark material's factors, alpha mode and sides are OP004's; every node has an identity
               transform; the trunk and foliage keep one primitive each.
Reported and not ruled on: root sections (the top of the wood round the trunk at 0.35, 0.45, 0.55, 0.65 and
0.75 m from the axis, as runs of azimuth), the trunk's width on screen at four heights for both trees, the wood's
radius by height for both trees, the lowest foliage over each quarter of the plan.

The ID render: Cycles, emission only (wood red, foliage green, tent stand-in blue, background black), 1 sample
per pixel, 225 px per metre, orthographic.
"""
import bpy, sys, os, json, math, hashlib, struct
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, REP, GLB4 = argv[0], argv[1], argv[2]
INFO = argv[3] if len(argv) > 3 else None
rules = {}
V_TILE, BW, BH = 4.2, 256, 1024


def rule(name, ok, **detail):
    rules[name] = {"pass": bool(ok), "detail": detail}


def r3(v):
    return round(float(v), 3)


def r4(v):
    return round(float(v), 4)


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def load(path, ver):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    roots_ = [o for o in new if o.parent is None]
    meshes_ = {o.name: o for o in new if o.type == "MESH"}
    tr = meshes_.get("ENV003_Oak_%s_Trunk" % ver)
    fo = meshes_.get("ENV003_Oak_%s_Foliage" % ver)
    mats_ = {n: [s.material.name.split(".")[0] for s in o.material_slots] for n, o in meshes_.items()}
    return roots_, meshes_, tr, fo, mats_


roots, meshes, trunk, fol, mats = load(GLB, "OP005")
ok_parts = (len(roots) == 1 and roots[0].name == "ENV003_Oak_OP005" and len(meshes) == 2 and trunk is not None
            and fol is not None and mats.get(trunk.name if trunk else "") == ["oak_op005_bark"]
            and mats.get(fol.name if fol else "") == ["oak_op005_foliage"])
rule("parts", ok_parts, roots=[o.name for o in roots], meshes=mats)
if not ok_parts:
    json.dump({"glb": os.path.basename(GLB), "result": "FAIL", "rules": rules}, open(REP, "w"), indent=1)
    print("CHECK_OP005 FAIL", {k: v["pass"] for k, v in rules.items()})
    sys.exit(1)
roots4, meshes4, trunk4, fol4, mats4 = load(GLB4, "OP004")
if trunk4 is None or fol4 is None:
    raise SystemExit("the third argument is not OP004's GLB")
for o in meshes4.values():
    o.hide_render = True


def world_verts(o):
    n = len(o.data.vertices)
    a = np.empty(n * 3)
    o.data.vertices.foreach_get("co", a)
    a = a.reshape(n, 3)
    m = np.array(o.matrix_world)
    return a @ m[:3, :3].T + m[:3, 3]


def tri_arrays(o):
    me_ = o.data
    me_.calc_loop_triangles()
    n = len(me_.loop_triangles)
    vi = np.empty(n * 3, dtype=np.int32)
    li = np.empty(n * 3, dtype=np.int32)
    me_.loop_triangles.foreach_get("vertices", vi)
    me_.loop_triangles.foreach_get("loops", li)
    return vi.reshape(n, 3), li.reshape(n, 3)


def loop_uvs(o):
    me_ = o.data
    nl = len(me_.loops)
    a = np.empty(nl * 2)
    me_.uv_layers.active.data.foreach_get("uv", a)
    return a.reshape(nl, 2)


def vertex_normals(o):
    n = len(o.data.vertices)
    a = np.empty(n * 3)
    o.data.vertices.foreach_get("normal", a)
    return a.reshape(n, 3)


# ---------------------------------------------------------------- the measures, run on either tree
CONTACT, HEAD_R, BODY_R, FIG_H = 0.579, 0.27, 0.25, 1.40
HEAD_Z = FIG_H - HEAD_R
LEG_R, LEG_OFF, LEG_Z, BOOT, TOE = 0.065, 0.085, (0.12, 0.55), (0.10, 0.26, 0.12), 0.16
LEG_RHO = CONTACT - LEG_OFF - LEG_R
TOE_RHO = CONTACT - TOE


def measure(tr, fo):
    out = {}
    tv, fv = world_verts(tr), world_verts(fo)
    tvi, tli = tri_arrays(tr)
    key = {}
    weld = np.array([key.setdefault(tuple(np.round(p, 5)), len(key)) for p in tv], dtype=np.int64)
    wvi = weld[tvi]
    p3 = tv[tvi]

    def cut(z):
        parent = {}

        def find(a):
            while parent.setdefault(a, a) != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        pts = {}
        zz = p3[:, :, 2]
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
        res = []
        for g in groups.values():
            g = np.array(g)
            res.append({"x": [float(g[:, 0].min()), float(g[:, 0].max())], "y": [float(g[:, 1].min()), float(g[:, 1].max())]})
        return sorted(res, key=lambda q: q["x"][0])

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
    out["trunk"] = {"ok": trunk_ok, "slices": slices, "width_at_knee_m": [r3(w) for w in kw]}
    foot = cut(0.03)
    fx = [min(q["x"][0] for q in foot), max(q["x"][1] for q in foot)] if foot else [0, 0]
    fy = [min(q["y"][0] for q in foot), max(q["y"][1] for q in foot)] if foot else [0, 0]
    fw = [fx[1] - fx[0], fy[1] - fy[0]]
    out["roots"] = {"ok": all(0.90 <= w <= 1.40 for w in fw) and min(fw) >= 1.7 * max(max(kw), 1e-6),
                    "pieces": len(foot), "across_m": [r3(w) for w in fw], "x_m": [r3(v) for v in fx], "y_m": [r3(v) for v in fy],
                    "over_width_at_knee": [r3(w / max(k, 1e-6)) for w, k in zip(fw, kw)]}
    fork_z = None
    for z in np.arange(1.00, 2.2001, 0.02):
        if len(cut(float(z))) > 1:
            fork_z = float(z)
            break
    high = cut(1.90)
    out["fork"] = {"ok": fork_z is not None and fork_z >= 1.40 and len(high) >= 3,
                   "lowest_height_with_more_than_one_piece_m": None if fork_z is None else round(fork_z, 2),
                   "pieces_at_1_90_m": len(high)}
    # the wood's surface, sampled every 15 mm or closer below 1.75 m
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
    band = (wz >= 0.30) & (wz <= FIG_H)
    aim_band = (wz >= 0.90) & (wz <= FIG_H)
    gap_head = np.hypot(rho - CONTACT, wz - HEAD_Z) - HEAD_R
    body = (wz >= 0.30) & (wz <= HEAD_Z)
    gap_body = np.abs(rho[body] - CONTACT) - BODY_R
    ih = int(gap_head.argmin())
    out_lim = wz[(rho > CONTACT - HEAD_R) & (wz > 0.30)]
    feet = (wz < 0.30) & (np.abs(rho - CONTACT) < BODY_R)
    clr = {"wood_samples": int(len(wp)),
           "wood_max_radius_0_30_to_1_40_m": r4(rho[band].max()), "limit_m": round(CONTACT - HEAD_R, 3),
           "wood_max_radius_0_90_to_1_40_m": r4(rho[aim_band].max()), "aim_m": 0.29,
           "least_gap_to_head_m": r4(gap_head.min()), "least_gap_to_head_at_radius_height_m": [r3(rho[ih]), r3(wz[ih])],
           "least_gap_to_body_above_0_30_m": r4(gap_body.min()),
           "lowest_wood_outside_the_limit_above_0_30_m": r3(out_lim.min()) if len(out_lim) else None,
           "lowest_foliage_m": r3(fv[:, 2].min()),
           "highest_wood_under_the_figure_below_0_30_m": r3(wz[feet].max()) if feet.any() else None}
    clr_ok = (clr["wood_max_radius_0_30_to_1_40_m"] <= CONTACT - HEAD_R and clr["wood_max_radius_0_90_to_1_40_m"] <= 0.29
              and clr["least_gap_to_head_m"] >= 0.02 and clr["least_gap_to_body_above_0_30_m"] >= 0.02
              and clr["lowest_foliage_m"] >= 1.60)
    out["clearance"] = {"ok": clr_ok, **clr}
    leg = (rho >= LEG_RHO) & (wz >= LEG_Z[0]) & (wz <= LEG_Z[1])
    boot = (rho >= TOE_RHO) & (wz <= LEG_Z[1])
    far = (rho >= 0.50) & (wz <= LEG_Z[1])
    out["legs"] = {"ok": not leg.any(), "wood_samples_in_the_leg_zone": int(leg.sum()),
                   "highest_wood_in_the_leg_zone_m": r3(wz[leg].max()) if leg.any() else None,
                   "highest_wood_where_a_boot_reaches_m": r3(wz[boot].max()) if boot.any() else None,
                   "boot_height_m": BOOT[2],
                   "highest_wood_0_50_m_or_more_from_the_axis_m": r3(wz[far].max()) if far.any() else None,
                   "assumed": {"leg_radius_m": LEG_R, "leg_axis_offset_m": LEG_OFF, "leg_from_to_m": list(LEG_Z),
                               "boot_w_l_h_m": list(BOOT), "toe_ahead_of_leg_m": TOE,
                               "nearest_leg_to_axis_m": round(LEG_RHO, 3), "nearest_toe_to_axis_m": round(TOE_RHO, 3)}}
    by_h = []
    for z0 in np.arange(-0.02, 1.40, 0.10):
        m = (wz >= z0) & (wz < z0 + 0.10)
        if m.any():
            by_h.append([round(float(z0), 2), r4(rho[m].max())])
    out["radius_by_height_m"] = by_h
    low_wood = wp[wz < 0.30]
    out["plan_bounds_below_0_30_m"] = {"x": [r3(low_wood[:, 0].min()), r3(low_wood[:, 0].max())],
                                       "y": [r3(low_wood[:, 1].min()), r3(low_wood[:, 1].max())]}
    out["foliage_plan_bounds_m"] = {"x": [r3(fv[:, 0].min()), r3(fv[:, 0].max())], "y": [r3(fv[:, 1].min()), r3(fv[:, 1].max())]}

    # bark UVs (check_op004's measures)
    uvs = loop_uvs(tr)
    t_uv = uvs[tli]
    u_span = t_uv[:, :, 0].max(1) - t_uv[:, :, 0].min(1)
    v_span = t_uv[:, :, 1].max(1) - t_uv[:, :, 1].min(1)
    longest = np.max([np.linalg.norm(p3[:, a] - p3[:, b], axis=1) for a, b in ((0, 1), (1, 2), (2, 0))], axis=0)
    area = 0.5 * np.linalg.norm(np.cross(p3[:, 1] - p3[:, 0], p3[:, 2] - p3[:, 0]), axis=1)
    stretch = v_span / np.maximum(longest / V_TILE, 1e-9)
    bs = {"triangles": int(len(tvi)), "u_span_tiles_median": r4(np.median(u_span)), "u_span_tiles_max": r3(u_span.max()),
          "share_u_span_over_0_80": r4((u_span > 0.80).mean()),
          "area_share_u_span_over_0_80": r4(area[u_span > 0.80].sum() / area.sum()),
          "share_v_stretch_over_1_6": r4((stretch > 1.6).mean())}
    cen = p3.mean(1)
    wide = u_span > 0.80
    under = cen[:, 2] < 1.80
    on_trunk = (cen[:, 2] > 0.30) & (cen[:, 2] < 1.30) & (np.hypot(cen[:, 0], cen[:, 1]) < 0.40)
    bs["wide_triangles_on_trunk_0_30_to_1_30_m"] = int((wide & on_trunk).sum())
    bs["trunk_triangles_0_30_to_1_30_m"] = int(on_trunk.sum())
    bs["area_share_wide_below_1_80_m"] = r4(area[wide & under].sum() / max(area[under].sum(), 1e-9))
    loop_v = np.empty(len(tr.data.loops), dtype=np.int32)
    tr.data.loops.foreach_get("vertex_index", loop_v)
    trho = np.hypot(tv[:, 0], tv[:, 1])
    lm = ((tv[:, 2] > 0.40) & (tv[:, 2] < 1.20) & (trho < 0.40))[loop_v]
    v_fit = round(abs(float(np.polyfit(tv[loop_v[lm], 2], uvs[lm, 1], 1)[0])), 4)
    lr = ((np.abs(tv[:, 2] - 0.8) < 0.06) & (trho < 0.40))[loop_v]
    wrap = r3(uvs[lr, 0].max() - uvs[lr, 0].min())
    want = 1 / V_TILE
    bs.update(v_per_metre_of_height=v_fit, v_per_metre_expected=round(want, 4), u_range_round_a_ring_at_0_8_m=wrap)
    out["bark_uv"] = {"ok": bs["wide_triangles_on_trunk_0_30_to_1_30_m"] == 0 and bs["trunk_triangles_0_30_to_1_30_m"] >= 60
                      and bs["area_share_wide_below_1_80_m"] <= 0.025 and bs["share_u_span_over_0_80"] <= 0.05
                      and bs["area_share_u_span_over_0_80"] <= 0.04 and bs["share_v_stretch_over_1_6"] <= 0.02
                      and want * 0.97 <= v_fit <= want * 1.06 and 2.6 <= wrap <= 3.6, **bs}

    # seams, open edges, winding
    edges = {}
    for t in range(len(tvi)):
        for a, b in ((0, 1), (1, 2), (2, 0)):
            wa, wb = int(wvi[t, a]), int(wvi[t, b])
            edges.setdefault((min(wa, wb), max(wa, wb)), []).append((t, a, b, wa < wb))
    seam_m = {"below_1_40": 0.0, "1_40_to_1_80": 0.0, "above_1_80": 0.0}
    seam_n = {k: 0 for k in seam_m}
    vis_m = {k: 0.0 for k in seam_m}           # seams whose offset is 2 texels or more
    open_z, multi, wind_bad = [], 0, 0
    for (wa, wb), uses in edges.items():
        if len(uses) == 1:
            t, a, b, _ = uses[0]
            open_z.append(max(tv[tvi[t, a], 2], tv[tvi[t, b], 2]))
            continue
        if len(uses) > 2:
            multi += 1
            continue
        (t1, a1, b1, f1), (t2, a2, b2, f2) = uses
        if f1 == f2:
            wind_bad += 1
        uv1 = {int(wvi[t1, a1]): t_uv[t1, a1], int(wvi[t1, b1]): t_uv[t1, b1]}
        uv2 = {int(wvi[t2, a2]): t_uv[t2, a2], int(wvi[t2, b2]): t_uv[t2, b2]}
        seam, offs = False, 0.0
        for w_ in (wa, wb):
            du = uv1[w_][0] - uv2[w_][0]
            du -= round(du)
            dv = uv1[w_][1] - uv2[w_][1]
            if abs(du) > 1e-4 or abs(dv) > 1e-4:
                seam = True
            offs = max(offs, math.hypot(du * BW, dv * BH))
        if seam:
            pa, pb = tv[tvi[t1, a1]], tv[tvi[t1, b1]]
            zm = 0.5 * (pa[2] + pb[2])
            k = "below_1_40" if zm < 1.40 else ("1_40_to_1_80" if zm < 1.80 else "above_1_80")
            seam_m[k] += float(np.linalg.norm(pb - pa))
            seam_n[k] += 1
            if offs >= 2.0:
                vis_m[k] += float(np.linalg.norm(pb - pa))
    open_z = np.array(open_z)
    # normals against winding, below 1.40 m
    vn = vertex_normals(tr)
    fn_ = np.cross(p3[:, 1] - p3[:, 0], p3[:, 2] - p3[:, 0])
    against = ((vn[tvi].mean(1) * fn_).sum(1) <= 0) & (cen[:, 2] < 1.40)
    # crossings: triangles below 1.40 m that intersect a triangle they share no corner with
    low_t = np.nonzero(p3[:, :, 2].min(1) < 1.40)[0]
    bvh = BVHTree.FromPolygons([tuple(map(float, p)) for p in tv], [tuple(map(int, t)) for t in tvi[low_t]])
    cross = [(int(low_t[a]), int(low_t[b])) for a, b in bvh.overlap(bvh) if a < b
             and not set(wvi[low_t[a]].tolist()) & set(wvi[low_t[b]].tolist())]
    out["lower_wood"] = {"ok": (len(open_z) > 0 and float(open_z.max()) <= -0.019 and multi == 0 and wind_bad == 0
                                and int(against.sum()) == 0 and len(cross) == 0),
                         "open_edges": int(len(open_z)), "open_edges_highest_m": r4(open_z.max()) if len(open_z) else None,
                         "edges_with_more_than_two_triangles": multi, "edges_used_twice_the_same_way": wind_bad,
                         "triangles_below_1_40_m_with_normal_against_winding": int(against.sum()),
                         "crossing_triangle_pairs_below_1_40_m": len(cross),
                         "crossings_at_m": [[r3(v) for v in p3[a].mean(0)] for a, b in cross[:12]]}
    # texels per metre, most and least stretched direction, by part
    e1, e2 = p3[:, 1] - p3[:, 0], p3[:, 2] - p3[:, 0]
    n_ = np.cross(e1, e2)
    nl_ = np.linalg.norm(n_, axis=1)
    ok_t = nl_ > 1e-10
    ax = e1 / np.maximum(np.linalg.norm(e1, axis=1), 1e-12)[:, None]
    ay = np.cross(n_ / np.maximum(nl_, 1e-12)[:, None], ax)
    P = np.stack([np.stack([(e1 * ax).sum(1), (e1 * ay).sum(1)], 1), np.stack([(e2 * ax).sum(1), (e2 * ay).sum(1)], 1)], 2)
    Q = np.stack([(t_uv[:, 1] - t_uv[:, 0]) * np.array([BW, BH]), (t_uv[:, 2] - t_uv[:, 0]) * np.array([BW, BH])], 2)
    s_hi, s_lo = np.zeros(len(tvi)), np.zeros(len(tvi))
    good_t = np.nonzero(ok_t & (np.abs(np.linalg.det(P)) > 1e-12))[0]
    J = Q[good_t] @ np.linalg.inv(P[good_t])
    sv = np.linalg.svd(J, compute_uv=False)
    s_hi[good_t], s_lo[good_t] = sv[:, 0], sv[:, 1]
    crho = np.hypot(cen[:, 0], cen[:, 1])
    parts = {"trunk_0_30_to_1_30_m": (cen[:, 2] > 0.30) & (cen[:, 2] < 1.30) & (crho < 0.33),
             "roots_below_0_25_m_beyond_0_35_m": (cen[:, 2] < 0.25) & (crho > 0.35),
             "fork_1_30_to_1_80_m": (cen[:, 2] >= 1.30) & (cen[:, 2] < 1.80),
             "limbs_and_boughs_above_1_80_m": cen[:, 2] >= 1.80}
    tex = {}
    for k, m in parts.items():
        m = m & (s_hi > 0)
        if m.any():
            tex[k] = {"triangles": int(m.sum()), "most_stretched_px_per_m_median": round(float(np.median(s_lo[m])), 1),
                      "least_stretched_px_per_m_median": round(float(np.median(s_hi[m])), 1),
                      "share_under_60_px_per_m_one_way": r4((s_lo[m] < 60).mean())}
    # the documented convention below 1.30 m: u three tiles round OP002's trunk axis from the back (+Y), v the
    # length of that axis from the ground over 4.2 m (the importer's v is the builder's; whole tiles in u are free)
    ax_pts = np.array([(0.000, 0.000, 0.00), (0.006, 0.000, 0.20), (0.020, -0.004, 0.42), (0.034, -0.012, 0.66),
                       (0.016, -0.006, 0.90), (-0.022, 0.008, 1.14), (-0.020, 0.010, 1.32), (0.000, 0.008, 1.44)])
    ax_len = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(ax_pts, axis=0), axis=1))])
    lv_ = np.empty(len(tr.data.loops), dtype=np.int32)
    tr.data.loops.foreach_get("vertex_index", lv_)
    cz = tv[lv_, 2]
    sel = cz < 1.30
    zc = np.maximum(cz[sel], -0.02)
    # the builder's axis is a smooth curve through these points; between them it may stand off the straight line
    # by a few millimetres, so u is held to 0.03 tile (11 degrees at the axis' scale is not reached: see notes)
    ang = np.arctan2(-(tv[lv_[sel], 0] - np.interp(zc, ax_pts[:, 2], ax_pts[:, 0])), tv[lv_[sel], 1] - np.interp(zc, ax_pts[:, 2], ax_pts[:, 1]))
    u_want = (ang / (2 * np.pi)) % 1.0 * 3
    du_c = uvs[sel, 0] - u_want
    du_c = np.abs(du_c - np.round(du_c))
    v_want = np.maximum(0.002, np.interp(zc, ax_pts[:, 2], ax_len)) / V_TILE
    dv_c = np.abs(uvs[sel, 1] - v_want)
    rr_ = np.hypot(tv[lv_[sel], 0] - np.interp(zc, ax_pts[:, 2], ax_pts[:, 0]), tv[lv_[sel], 1] - np.interp(zc, ax_pts[:, 2], ax_pts[:, 1]))
    conv = {"corners_below_1_30_m": int(sel.sum()),
            "largest_u_difference_tiles": r4(du_c.max()) if sel.any() else None,
            "largest_u_difference_tiles_0_15_m_or_more_from_the_axis": r4(du_c[rr_ >= 0.15].max()) if (rr_ >= 0.15).any() else None,
            "largest_v_difference_texels": round(float(dv_c.max()) * BH, 2) if sel.any() else None}
    out["grain"] = {"convention_below_1_30_m": conv,
                    "seam_metres": {k: r3(v) for k, v in seam_m.items()}, "seam_edges": seam_n,
                    "seam_metres_offset_2_texels_or_more": {k: r3(v) for k, v in vis_m.items()},
                    "texels_per_metre": tex, "image_px": [BW, BH]}
    # root sections: the top of the wood round the trunk at five distances from the axis, by runs of azimuth
    bvh_all = BVHTree.FromPolygons([tuple(map(float, p)) for p in tv], [tuple(map(int, t)) for t in tvi])
    sections = {}
    for rr in (0.35, 0.45, 0.55, 0.65, 0.75):
        tops = []
        for k in range(360):
            a_ = math.radians(k)
            hit = bvh_all.ray_cast(Vector((rr * math.cos(a_), rr * math.sin(a_), 1.10)), Vector((0, 0, -1)), 1.2)
            tops.append(hit[0].z if hit[0] is not None else None)
        runs, k0 = [], None
        start = next((k for k in range(360) if tops[k] is None), None)
        if start is None:
            runs = [[0, 359]]
        else:
            for kk in range(1, 361):
                k = (start + kk) % 360
                if tops[k] is not None and k0 is None:
                    k0 = k
                if tops[k] is None and k0 is not None:
                    runs.append([k0, (k - 1) % 360])
                    k0 = None
        rows = []
        for a0, a1 in runs:
            span = (a1 - a0) % 360 + 1
            ks = [(a0 + i) % 360 for i in range(span)]
            hs = [tops[k] for k in ks]
            rows.append({"azimuth_deg": [a0, a1], "arc_m": r3(span * math.pi / 180 * rr), "top_m": r3(max(hs)),
                         "top_at_deg": ks[int(np.argmax(hs))]})
        sections["%.2f" % rr] = rows
    out["root_sections"] = sections
    return out


m5 = measure(trunk, fol)
m4 = measure(trunk4, fol4)
for name in ("trunk", "roots", "fork", "clearance", "bark_uv", "legs", "lower_wood"):
    d5 = dict(m5[name])
    ok = d5.pop("ok")
    d4 = dict(m4[name])
    d4.pop("ok")
    rule(name, ok, **d5, op004=d4)
# footprint: within 1.40 m and within 0.20 m of OP004's cut at 0.03 m on every side; low wood inside the foliage's plan
f5, f4 = m5["roots"], m4["roots"]
grow = {"x_min": r3(f4["x_m"][0] - f5["x_m"][0]), "x_max": r3(f5["x_m"][1] - f4["x_m"][1]),
        "y_min": r3(f4["y_m"][0] - f5["y_m"][0]), "y_max": r3(f5["y_m"][1] - f4["y_m"][1])}
pb, fb = m5["plan_bounds_below_0_30_m"], m5["foliage_plan_bounds_m"]
inside = fb["x"][0] <= pb["x"][0] and pb["x"][1] <= fb["x"][1] and fb["y"][0] <= pb["y"][0] and pb["y"][1] <= fb["y"][1]
rule("footprint", max(f5["across_m"]) <= 1.40 and max(grow.values()) <= 0.20 and inside,
     cut_0_03_m_op005={"x_m": f5["x_m"], "y_m": f5["y_m"], "across_m": f5["across_m"]},
     cut_0_03_m_op004={"x_m": f4["x_m"], "y_m": f4["y_m"], "across_m": f4["across_m"]},
     growth_beyond_op004_m=grow, plan_bounds_below_0_30_m=pb, op004_plan_bounds_below_0_30_m=m4["plan_bounds_below_0_30_m"],
     foliage_plan_bounds_m=fb)
g5, g4 = m5["grain"], m4["grain"]
cv = g5["convention_below_1_30_m"]
rule("grain", g5["seam_edges"]["below_1_40"] == 0 and g5["seam_metres"]["1_40_to_1_80"] <= g4["seam_metres"]["1_40_to_1_80"]
     and cv["largest_u_difference_tiles_0_15_m_or_more_from_the_axis"] <= 0.03 and cv["largest_v_difference_texels"] <= 1.0
     and g5["seam_metres_offset_2_texels_or_more"]["1_40_to_1_80"] < g4["seam_metres_offset_2_texels_or_more"]["1_40_to_1_80"],
     **g5, op004=g4)

# colours: the embedded images, as sRGB bytes
def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float)


def image_bytes(mat_name):
    m = next(m for m in bpy.data.materials if m.name.split(".")[0] == mat_name)
    img = next(n.image for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image)
    w, h = img.size
    return np.round(np.array(img.pixels[:]).reshape(h, w, 4)[:, :, :3] * 255), img.colorspace_settings.name


pal, pal_cs = image_bytes("oak_op005_foliage")
bark, bark_cs = image_bytes("oak_op005_bark")
bark4, _ = image_bytes("oak_op004_bark")
luma = pal @ np.array([0.2126, 0.7152, 0.0722])
dark = pal.reshape(-1, 3)[luma.argmin()]
light = pal.reshape(-1, 3)[luma.argmax()]
bark_mean = bark.reshape(-1, 3).mean(0)
hx = lambda c: "%02X%02X%02X" % tuple(int(round(v)) for v in c)
want_dark = hexc("1A3A1F") * 0.82
want_light = np.minimum(255.0, hexc("D6E450") * np.array([1.06, 1.06, 1.02]) + np.array([0.02 * 255, 0, 0]))
rows_changed = np.nonzero(np.abs(bark - bark4).max(axis=(1, 2)) > 0)[0]        # row 0 is the image's bottom row
col = {"palette_px": [int(pal.shape[1]), int(pal.shape[0])], "palette_colour_space": pal_cs, "bark_colour_space": bark_cs,
       "palette_darkest": hx(dark), "documented_darkest": hx(want_dark),
       "palette_lightest": hx(light), "documented_lightest": hx(want_light),
       "bark_mean": hx(bark_mean), "op004_bark_mean": hx(bark4.reshape(-1, 3).mean(0)), "documented_bark_base": "9A6B3C",
       "bark_rows_changed_from_op004": [int(rows_changed.min()), int(rows_changed.max())] if len(rows_changed) else None,
       "bark_changed_metres_of_wood": [r3(rows_changed.min() / BH * V_TILE), r3((rows_changed.max() + 1) / BH * V_TILE)] if len(rows_changed) else None}
col_ok = (pal_cs == "sRGB" and bark_cs == "sRGB" and np.abs(dark - want_dark).max() <= 3
          and np.abs(light - want_light).max() <= 3 and np.abs(bark_mean - hexc("9A6B3C")).max() <= 12
          and (len(rows_changed) == 0 or (rows_changed.max() + 1) / BH * V_TILE <= 0.55))
if INFO:
    info = json.load(open(INFO))
    rec = info["bark_image"]["mean_hex_8px_grid"]
    m8 = bark[::8, ::8].reshape(-1, 3).mean(0)
    col.update(build_info=os.path.basename(INFO), bark_mean_8px=hx(m8), bark_mean_8px_record=rec)
    col_ok = col_ok and np.abs(m8 - hexc(rec)).max() <= 1.0
rule("colours", col_ok, **col)

# quarters of the plan and the tent stand-in in plan (reported, not ruled on)
tv, fv = world_verts(trunk), world_verts(fol)
allv = np.vstack([tv, fv])
mn, mx = allv.min(0), allv.max(0)
size = mx - mn
rule("size", 3.2 <= mx[2] <= 3.6 and size[0] <= 3.1 and size[1] <= 2.8 and -0.05 <= mn[2] <= 0.02,
     top_m=r3(mx[2]), bounds_min_m=[r3(v) for v in mn], bounds_max_m=[r3(v) for v in mx], size_m=[r3(v) for v in size])
quarters = {}
for name, sel in (("front_left", (fv[:, 0] < 0) & (fv[:, 1] < 0)), ("front_right", (fv[:, 0] >= 0) & (fv[:, 1] < 0)),
                  ("back_left", (fv[:, 0] < 0) & (fv[:, 1] >= 0)), ("back_right", (fv[:, 0] >= 0) & (fv[:, 1] >= 0))):
    quarters[name] = r3(fv[sel, 2].min())
TW, TD, TH, TC = 2.4, 2.0, 1.5, (2.5, 1.8)                                # Blender plan: Godot +2.5 X, -1.8 Z
report = {"lowest_foliage_m_by_quarter_of_plan": quarters, "root_sections_op005": m5["root_sections"],
          "root_sections_op004": m4["root_sections"], "radius_by_height_m_op005": m5["radius_by_height_m"],
          "radius_by_height_m_op004": m4["radius_by_height_m"]}


# ID render in the native projection, one tree at a time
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
for o in (trunk, trunk4):
    o.data.materials.clear()
    o.data.materials.append(id_wood)
for o in (fol, fol4):
    o.data.materials.clear()
    o.data.materials.append(id_leaf)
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


def id_render(show, hide):
    for o in show:
        o.hide_render = False
    for o in hide:
        o.hide_render = True
    tmp = os.path.join(os.path.dirname(os.path.abspath(REP)), "_check_op005_id.png")
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(tmp)
    px_ = np.array(img.pixels[:]).reshape(H, W, 4)[::-1]            # row 0 at the top
    bpy.data.images.remove(img)
    os.remove(tmp)
    return px_[:, :, 0] > 0.5, px_[:, :, 1] > 0.5, px_[:, :, 2] > 0.5


wood, leaf, tentp = id_render([trunk, fol], [trunk4, fol4])
wood4, leaf4, _ = id_render([trunk4, fol4], [trunk, fol])
piv_r, piv_c = H / 2 + MID_UP * PPM, W / 2
lrows = np.nonzero(leaf.any(1))[0]
lcols = np.nonzero(leaf.any(0))[0]
crest = (piv_r - int(lrows[0])) / K
under_px = (piv_r - (int(lrows[-1]) + 1)) / K
width = (int(lcols[-1]) - int(lcols[0]) + 1) / PPM
env = {"projection": "orthographic, 39.8 degrees down, along Godot -Z; px at 112.5 px per metre, above the pivot",
       "foliage_crest_px": round(crest, 1), "crest_target_px": [320, 345],
       "foliage_lowest_px": round(under_px, 1), "lowest_target_px": [95, 115],
       "foliage_width_m": r3(width), "width_target_m": [2.9, 3.1]}
rule("envelope", 320 <= crest <= 345 and 95 <= under_px <= 115 and 2.9 <= width <= 3.1, **env)
widths = {}
for hh in (0.10, 0.20, 0.45, 0.80, 1.10):
    row_ = int(round(piv_r - hh * math.cos(ANG) * PPM))
    widths["%.2f" % hh] = {"op005": r3(wood[row_].sum() / PPM), "op004": r3(wood4[row_].sum() / PPM)}
report["wood_width_on_screen_m_at_height_m"] = widths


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
     overlap_px=int((leaf & tentp).sum()), tent_stand_in_m=[TW, TD, TH], tent_centre_plan_m=list(TC))


def seen_of(wood_, leaf_):
    tree = wood_ | leaf_
    c0, c1 = int(piv_c - 0.20 * PPM), int(piv_c + 0.20 * PPM)
    low_leaf = int(np.nonzero(leaf_[:, c0:c1 + 1].any(1))[0].max())
    return {"wood_share_of_tree_px": round(float(wood_.sum() / tree.sum()), 4),
            "wood_px_at_112_5": round(float(wood_.sum()) / K ** 2, 1),
            "fork_wood_px_at_112_5": round(float(wood_[:low_leaf, c0:c1 + 1].sum()) / K ** 2, 1),
            "arch_wood_px_at_112_5": round(float(wood_[:int(piv_r - 150 * K), int(piv_c + 0.30 * PPM):].sum()) / K ** 2, 1)}


seen, seen4 = seen_of(wood, leaf), seen_of(wood4, leaf4)
rule("wood_seen", seen["wood_share_of_tree_px"] >= 0.06 and seen["fork_wood_px_at_112_5"] >= 150 and seen["arch_wood_px_at_112_5"] >= 100,
     **seen, op004=seen4)

tri = {n: int(sum(len(p.vertices) - 2 for p in o.data.polygons)) for n, o in meshes.items()}
rule("budget", sum(tri.values()) <= 90000, triangles=tri, total=sum(tri.values()), op004_total=65806, limit=90000)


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


def node_record(path, node_name):
    js, bin_ = glb_read(path)
    node = next(n for n in js["nodes"] if n.get("name") == node_name)
    rec = {"transform": {k: node[k] for k in ("matrix", "translation", "rotation", "scale") if k in node}, "attributes": {}}
    mesh = js["meshes"][node["mesh"]]
    rec["primitives"] = len(mesh["primitives"])
    for pi, prim in enumerate(mesh["primitives"]):
        for attr, ai in sorted(prim["attributes"].items()):
            b, acc = accessor_bytes(js, bin_, ai)
            rec["attributes"]["%d/%s" % (pi, attr)] = {"count": acc["count"], "sha256": hashlib.sha256(b).hexdigest()}
        b, acc = accessor_bytes(js, bin_, prim["indices"])
        rec["attributes"]["%d/indices" % pi] = {"count": acc["count"], "sha256": hashlib.sha256(b).hexdigest()}
        mat = js["materials"][prim["material"]]
        pbr = dict(mat.get("pbrMetallicRoughness", {}))
        tex = pbr.pop("baseColorTexture", None)
        rec["material_factors_%d" % pi] = {"pbr": pbr, "double_sided": mat.get("doubleSided", False),
                                           "alpha_mode": mat.get("alphaMode", "OPAQUE"),
                                           "extensions": sorted(mat.get("extensions", {}).keys())}
        if tex is not None:
            img = js["images"][js["textures"][tex["index"]]["source"]]
            bv = js["bufferViews"][img["bufferView"]]
            ib = bin_[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
            rec["image_%d" % pi] = {"mime": img.get("mimeType"), "bytes": len(ib), "sha256": hashlib.sha256(ib).hexdigest()}
    return rec


f5r = node_record(GLB, "ENV003_Oak_OP005_Foliage")
f4r = node_record(GLB4, "ENV003_Oak_OP004_Foliage")
same = {k: f5r[k] == f4r.get(k) for k in f5r}
same_attr = {k: f5r["attributes"][k] == f4r["attributes"].get(k) for k in f5r["attributes"]}
rule("foliage_frozen", all(same.values()) and all(same_attr.values()) and set(f5r["attributes"]) == set(f4r["attributes"])
     and f5r["attributes"]["0/indices"]["count"] == 3 * 58199,
     op004_glb=os.path.basename(GLB4), op004_glb_sha256=hashlib.sha256(open(GLB4, "rb").read()).hexdigest(),
     equal=same, attributes_equal=same_attr, foliage_triangles=f5r["attributes"]["0/indices"]["count"] // 3)

t5r = node_record(GLB, "ENV003_Oak_OP005_Trunk")
t4r = node_record(GLB4, "ENV003_Oak_OP004_Trunk")
js5, bin5 = glb_read(GLB)
ident = all(not any(k in n for k in ("matrix", "translation", "rotation", "scale")) or
            (n.get("translation", [0, 0, 0]) == [0, 0, 0] and n.get("rotation", [0, 0, 0, 1]) == [0, 0, 0, 1]
             and n.get("scale", [1, 1, 1]) == [1, 1, 1] and "matrix" not in n) for n in js5["nodes"])
rule("material", t5r["material_factors_0"] == t4r["material_factors_0"] and ident and t5r["primitives"] == 1 and f5r["primitives"] == 1
     and t5r["transform"] == t4r["transform"],
     bark_factors=t5r["material_factors_0"], op004_bark_factors=t4r["material_factors_0"], identity_transforms=ident,
     nodes=[n.get("name") for n in js5["nodes"]], bark_image=t5r.get("image_0"), op004_bark_image=t4r.get("image_0"))


# the kept wood: corners, UVs and normals of OP004's wood above the new wood
def corner_sets(tr, z_pos, z_uv, z_nrm):
    tv_ = world_verts(tr)
    uv_ = loop_uvs(tr)
    lv = np.empty(len(tr.data.loops), dtype=np.int32)
    tr.data.loops.foreach_get("vertex_index", lv)
    tr.data.calc_normals_split()
    ln_ = np.empty(len(tr.data.loops) * 3)
    tr.data.loops.foreach_get("normal", ln_)          # the GLB's own normals, which the importer keeps per corner
    ln_ = ln_.reshape(-1, 3)
    pos = {tuple(np.round(p, 5)) for p in tv_ if p[2] >= z_pos}
    puv = {tuple(np.round(tv_[v], 5)) + tuple(np.round(uv_[i], 5)) for i, v in enumerate(lv) if tv_[v, 2] >= z_uv}
    pn = {}
    for i, v in enumerate(lv):
        if tv_[v, 2] >= z_nrm:
            pn.setdefault(tuple(np.round(tv_[v], 5)), []).append(ln_[i])
    return pos, puv, pn


def normal_gap(a, b):
    """the largest angle (degrees) between a normal of one tree at a corner and the nearest normal of the other there"""
    worst, missing = 0.0, 0
    for k, ns in a.items():
        if k not in b:
            missing += 1
            continue
        for n in ns:
            worst = max(worst, math.degrees(math.acos(max(-1.0, min(1.0, max(float(np.dot(n, m)) for m in b[k]))))))
    return worst, missing


p5, u5, n5 = corner_sets(trunk, 1.39, 1.80, 1.50)
p4, u4, n4 = corner_sets(trunk4, 1.39, 1.80, 1.50)
ng = max(normal_gap(n5, n4)[0], normal_gap(n4, n5)[0])
nmiss = normal_gap(n5, n4)[1] + normal_gap(n4, n5)[1]
rule("wood_kept", p5 == p4 and u5 == u4 and ng <= 0.1 and nmiss == 0,
     corners_at_1_39_m_or_higher=len(p5), op004_corners=len(p4), missing=len(p4 - p5), extra=len(p5 - p4),
     uv_pairs_at_1_80_m_or_higher=len(u5), uv_pairs_differing=len(u4 ^ u5),
     corners_at_1_50_m_or_higher_compared_for_normals=len(n5), largest_normal_difference_deg=round(ng, 4))

tan_rows = {}
tan_ok = True
for mesh in js5["meshes"]:
    for pi, prim in enumerate(mesh["primitives"]):
        for attr in ("TANGENT", "NORMAL"):
            if attr not in prim["attributes"]:
                tan_ok = False
                continue
            b, acc = accessor_bytes(js5, bin5, prim["attributes"][attr])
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
print("CHECK_OP005", res, {k: v["pass"] for k, v in rules.items()})
sys.exit(0 if res == "PASS" else 1)
