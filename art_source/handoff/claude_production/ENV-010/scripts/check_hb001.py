"""ENV-010 HB001 geometry checks (Fable), on the exported GLB as Blender imports it (adapted from check_wf001.py).

  blender -b --factory-startup --python-exit-code 1 -P check_hb001.py -- <herbs_hb001.glb> <report.json>

Per herb, the mesh is split into shells: connected pieces with vertices joined by position (1e-5 m). A shell is told
apart by its number of vertex positions: a bud has 17; a bloom 100 or more (122); a leaf 8 x sections + 2; a stem
4 x rings.
  closed        every edge (joined positions) is used by exactly two faces
  volume        signed volume from the face winding; positive means the shell faces out
  self_crossing pairs of triangles of one shell that intersect and share no vertex position (Blender BVH overlap)
  crossings     pairs of triangles of two different shells that intersect, counted by the kinds of the two shells.
                Joints, where one part grows out of another: stem with bloom, stem with bud, stem with stem (a side
                stalk, or two stems in the crown), stem with leaf (a stem leaf, or a rosette leaf in the crown), and
                leaf with leaf only in the crown (every crossing point 3.5 cm or less above the ground). Any other
                crossing (bloom with bloom, leaf or bud; leaf with bud; bud with bud; leaves above the crown) fails.
  inside        a point is inside a shell when a ray from it first meets the shell from within (a face turned away)
  attached      bloom: a stem's end is inside it; bud: it crosses a stem; stem: its foot is on the ground (z = 0) or
                it crosses another stem, and it carries a bloom or a bud; leaf: it crosses a stem, or one of its
                vertices is within 2.5 cm of a stem's foot (a rosette leaf in the crown)
  seen          a joint is seen from a view when a ray from that view's camera direction reaches the midpoint of
                the two triangle centres within 3 mm (front 39.8 down, side 35 down yaw 31, reverse 35 down yaw 180,
                alt 25 down yaw 220, low 8 down)
  bloom size    each bloom's diameter: its larger extent across its own face (principal axes); its extent across
                the camera at 112.5 px per metre, front and side views
  blooms seen   per view, a ray every 2 mm: the blooms with at least 40 % of their own projected area unhidden, and
                the share of the seen bloom area that is the back of a bloom
  ground        lowest point of the herb (stem feet); lowest vertex of anything but stems (2 mm or more)
  crown         every grounded stem foot within 1.5 cm of the origin (the stems meet the rosette at the origin)
  brief         5 to 7 open blooms, diameters 0.09 to 0.12 m (5 mm tolerance), height 0.35 to 0.43 m, width (larger
                horizontal side) 0.32 to 0.43 m
Fails (exit 1) on an open shell, a shell with negative volume, a self-crossing shell, a crossing that is not a joint,
a part that is not attached, a vertex of anything but a stem lower than 2 mm, a lowest point not at z = 0 (0.5 mm),
a stem foot away from the crown, or a brief value outside its range.
"""
import bpy, sys, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, REP = argv[0], argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)


def g2b(x, y, z):
    return Vector((x, -z, y))


def view_dir(down_deg, yaw_deg):
    a, y = math.radians(down_deg), math.radians(yaw_deg)
    return g2b(math.cos(a) * math.sin(y), math.sin(a), math.cos(a) * math.cos(y)).normalized()


VIEWS = {"front": view_dir(39.8, 0.0), "side": view_dir(35.0, 31.0), "reverse": view_dir(35.0, 180.0),
         "alt": view_dir(25.0, 220.0), "low": view_dir(8.0, 0.0)}
JOINTS = {("head", "stem"), ("bud", "stem"), ("stem", "stem"), ("leaf", "stem")}
report = {"glb": GLB.split("/")[-1], "definitions": __doc__.split("\n\n", 2)[2].strip(), "pieces": {}}
fails = []


def kind_of(n):
    if n == 17:
        return "bud"
    if n >= 100:
        return "head"
    if n % 8 == 2:
        return "leaf"
    return "stem"


for o in sorted([o for o in bpy.context.scene.objects if o.type == "MESH"], key=lambda o: o.name):
    me = o.data
    me.calc_loop_triangles()
    co = np.array([(o.matrix_world @ v.co)[:] for v in me.vertices])
    key = np.round(co * 1e5).astype(np.int64)
    _, pid = np.unique(key, axis=0, return_inverse=True)
    pid = pid.ravel()
    npos = pid.max() + 1
    P = np.zeros((npos, 3))
    P[pid] = co
    PL = P.tolist()
    tris = np.array([[pid[i] for i in t.vertices] for t in me.loop_triangles])
    parent = np.arange(npos)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for a, b, c in tris:
        ra = find(a)
        for v in (b, c):
            rv = find(v)
            if rv != ra:
                parent[rv] = ra
    root = np.array([find(a) for a in range(npos)])
    shell_of_tri = root[tris[:, 0]]
    shells = {}
    for ti, s in enumerate(shell_of_tri):
        shells.setdefault(int(s), []).append(ti)
    ids = sorted(shells)
    sizes = {s: int((root == s).sum()) for s in ids}
    kind = {s: kind_of(sizes[s]) for s in ids}
    res = {"triangles": int(len(tris)), "vertex_positions": int(npos),
           "parts": {k: sum(1 for s in ids if kind[s] == k) for k in ("head", "stem", "bud", "leaf")},
           "part_sizes": {}, "open_shells": 0, "negative_volume": 0, "self_crossing_shells": 0,
           "self_crossing_pairs": 0}
    for s in ids:
        kk = f"{kind[s]} {sizes[s]}"
        res["part_sizes"][kk] = res["part_sizes"].get(kk, 0) + 1
    shell_bvh, verts = {}, {}
    vols = {}
    for s in ids:
        T = tris[shells[s]]
        edges = {}
        for a, b, c in T:
            for e in ((a, b), (b, c), (c, a)):
                k = (min(e), max(e))
                edges[k] = edges.get(k, 0) + 1
        if any(v != 2 for v in edges.values()):
            res["open_shells"] += 1
        vol = float(np.einsum("ij,ij->i", P[T[:, 0]], np.cross(P[T[:, 1]], P[T[:, 2]])).sum() / 6.0)
        vols[s] = vol
        if vol <= 0:
            res["negative_volume"] += 1
        bvh = BVHTree.FromPolygons(PL, T.tolist())
        shell_bvh[s] = (bvh, T)
        verts[s] = P[np.unique(T)]
        n = 0
        for i, j in bvh.overlap(bvh):
            if i < j and not (set(T[i]) & set(T[j])):
                n += 1
        if n:
            res["self_crossing_shells"] += 1
            res["self_crossing_pairs"] += n
    res["volume_cm3_min_by_kind"] = {k: round(min(vols[s] for s in ids if kind[s] == k) * 1e6, 4)
                                     for k in ("head", "stem", "bud", "leaf") if any(kind[s] == k for s in ids)}

    whole = BVHTree.FromPolygons(PL, tris.tolist())

    def seen(p):
        out = []
        for name, d in VIEWS.items():
            hit = whole.ray_cast(Vector(p) + d * 5.0, -d)
            if hit[0] is not None and (hit[0] - Vector(p)).length < 0.003:
                out.append(name)
        return out

    def inside(s, p):
        bvh, T = shell_bvh[s]
        for d in (Vector((0.0, 0.0, 1.0)), Vector((0.31, 0.47, 0.83)).normalized()):
            hit = bvh.ray_cast(Vector(p) + d * 1e-6, d)
            if hit[0] is None or hit[1].dot(d) <= 0:
                return False
        return True

    cen = {s: verts[s].mean(0) for s in ids}
    rad = {s: np.linalg.norm(verts[s] - cen[s], axis=1).max() for s in ids}
    cross = {}
    for ai in range(len(ids)):
        for bi in range(ai + 1, len(ids)):
            sa, sb = ids[ai], ids[bi]
            if np.linalg.norm(cen[sa] - cen[sb]) > rad[sa] + rad[sb]:
                continue
            ba, Ta = shell_bvh[sa]
            bb, Tb = shell_bvh[sb]
            pairs = ba.overlap(bb)
            if pairs:
                cross[(sa, sb)] = [(P[Ta[i]].mean(0), P[Tb[j]].mean(0)) for i, j in pairs]
    by_kind = {}
    bad = []
    for (sa, sb), pl in cross.items():
        kp = tuple(sorted((kind[sa], kind[sb])))
        rec = by_kind.setdefault(" with ".join(kp), {"part_pairs": 0, "triangle_pairs": 0, "seen": {v: 0 for v in VIEWS},
                                                     "seen_any": 0, "max_z_m": 0.0})
        rec["part_pairs"] += 1
        rec["triangle_pairs"] += len(pl)
        for ci, cj in pl:
            m = (ci + cj) / 2
            rec["max_z_m"] = round(max(rec["max_z_m"], float(m[2])), 4)
            sv = seen(m)
            for v in sv:
                rec["seen"][v] += 1
            rec["seen_any"] += bool(sv)
        if kp == ("leaf", "leaf") and max(float((ci[2] + cj[2]) / 2) for ci, cj in pl) <= 0.035:
            continue
        if kp not in JOINTS:
            bad.append({"kinds": kp, "triangle_pairs": len(pl), "at_m": [round(float(x), 4) for x in pl[0][0]]})
    res["crossings"] = by_kind
    res["crossings_not_joints"] = bad

    # attachments
    nb = {s: set() for s in ids}
    for (sa, sb) in cross:
        nb[sa].add(sb)
        nb[sb].add(sa)
    stems = [s for s in ids if kind[s] == "stem"]
    feet = {s: verts[s][verts[s][:, 2] < 1e-4] for s in stems}
    grounded = {s: len(feet[s]) > 0 for s in stems}
    all_feet = np.concatenate([f for f in feet.values() if len(f)]) if any(grounded.values()) else np.zeros((0, 3))
    head_stem = {}
    unattached = {"head": 0, "bud": 0, "stem": 0, "leaf": 0}
    for s in ids:
        k = kind[s]
        if k == "head":
            ok = False
            for t in nb[s]:
                if kind[t] != "stem":
                    continue
                Vt = verts[t]
                inner = [v for v in Vt if inside(s, v)]
                if len(inner) >= 3:
                    ok = True
                    head_stem[s] = np.mean(inner, axis=0)
            unattached["head"] += not ok
        elif k == "bud":
            unattached["bud"] += not any(kind[t] == "stem" for t in nb[s])
        elif k == "stem":
            base_ok = grounded[s] or any(kind[t] == "stem" for t in nb[s])
            carries = any(kind[t] in ("head", "bud") for t in nb[s])
            unattached["stem"] += not (base_ok and carries)
        else:
            ok = any(kind[t] == "stem" for t in nb[s])
            if not ok and len(all_feet):
                d = np.linalg.norm(verts[s][:, None, :] - all_feet[None, :, :], axis=2).min()
                ok = d <= 0.025
            unattached["leaf"] += not ok
    res["not_attached"] = unattached
    res["stem_feet_on_ground"] = int(sum(grounded.values()))

    # heads: axis, size across the camera, seen from each view
    heads = [s for s in ids if kind[s] == "head"]
    axis = {}
    for s in heads:
        X = verts[s] - verts[s].mean(0)
        w, U = np.linalg.eigh(X.T @ X)
        a = U[:, 0]
        if s in head_stem and np.dot(verts[s].mean(0) - head_stem[s], a) < 0:
            a = -a
        axis[s] = a
    NAT = 112.5
    size_px = {}
    for vname in ("front", "side"):
        d = np.array(VIEWS[vname][:])
        q = (-VIEWS[vname]).to_track_quat("-Z", "Y")
        right, upv = np.array((q @ Vector((1, 0, 0)))[:]), np.array((q @ Vector((0, 1, 0)))[:])
        px = []
        for s in heads:
            X = verts[s]
            ext = max(np.ptp(X @ right), np.ptp(X @ upv)) * NAT
            px.append(round(float(ext), 2))
        size_px[vname] = {"min": min(px), "median": float(np.median(px)), "max": max(px), "all": sorted(px)}
    res["bloom_size_px_at_112_5"] = size_px
    diam = []
    for s in heads:
        X = verts[s] - verts[s].mean(0)
        w, U = np.linalg.eigh(X.T @ X)
        diam.append(float(max(np.ptp(X @ U[:, 1]), np.ptp(X @ U[:, 2]))))
    res["bloom_diameter_cm"] = sorted(round(d * 100, 2) for d in diam)
    tri_shell = shell_of_tri
    lo, hi = P.min(0), P.max(0)
    seen_heads = {}
    for vname, dv in VIEWS.items():
        d = np.array(dv[:])
        q = (-dv).to_track_quat("-Z", "Y")
        right, upv = np.array((q @ Vector((1, 0, 0)))[:]), np.array((q @ Vector((0, 1, 0)))[:])
        corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
        cr, cu = corners @ right, corners @ upv
        step = 0.002
        area = {s: 0 for s in heads}
        back_area = 0
        head_area = 0
        cx = (lo + hi) / 2
        for a in np.arange(cr.min(), cr.max(), step):
            for b in np.arange(cu.min(), cu.max(), step):
                p0 = cx + (a - cx @ right) * right + (b - cx @ upv) * upv + d * 3.0
                hit = whole.ray_cast(Vector(p0), Vector(-d))
                if hit[0] is None:
                    continue
                s = int(tri_shell[hit[2]])
                if kind[s] != "head":
                    continue
                area[s] += 1
                head_area += 1
                if np.dot(np.array(hit[1][:]), axis[s]) < 0:
                    back_area += 1
        own = {}
        for s in heads:
            X = verts[s]
            hull_px = 0
            pr, pu = X @ right, X @ upv
            for a in np.arange(pr.min(), pr.max(), step):
                for b in np.arange(pu.min(), pu.max(), step):
                    p0 = cx + (a - cx @ right) * right + (b - cx @ upv) * upv + d * 3.0
                    if shell_bvh[s][0].ray_cast(Vector(p0), Vector(-d))[0] is not None:
                        hull_px += 1
            own[s] = hull_px
        n_seen = sum(1 for s in heads if own[s] and area[s] / own[s] >= 0.4)
        seen_heads[vname] = {"heads_seen_40pct": n_seen, "heads": len(heads),
                             "back_share_of_seen_head_area": round(back_area / max(head_area, 1), 3),
                             "head_area_cm2": round(head_area * step * step * 1e4, 2)}
    res["heads_seen"] = seen_heads

    non_stem = np.unique(np.concatenate([tris[shells[s]].ravel() for s in ids if kind[s] != "stem"]))
    res["ground"] = {"min_z_m": round(float(P[:, 2].min()), 5),
                     "non_stem_min_z_m": round(float(P[non_stem, 2].min()), 5),
                     "non_stem_vertices_below_2mm": int((P[non_stem, 2] < 0.002 - 1e-6).sum())}
    res["bounds_blender_m"] = {"min": [round(float(x), 4) for x in lo], "max": [round(float(x), 4) for x in hi],
                               "size": [round(float(x), 4) for x in hi - lo]}
    foot_r = [float(np.linalg.norm(f[:, :2].mean(0))) for f in feet.values() if len(f)]
    res["crown"] = {"grounded_stems": len(foot_r), "max_foot_distance_from_origin_m": round(max(foot_r), 4),
                    "feet_beyond_1_5_cm": sum(1 for r in foot_r if r > 0.015)}
    height, width = float(hi[2] - lo[2]), float(max(hi[0] - lo[0], hi[1] - lo[1]))
    res["brief"] = {"blooms": len(heads), "buds": res["parts"]["bud"], "height_m": round(height, 4),
                    "width_m": round(width, 4), "depth_m": round(float(min(hi[0] - lo[0], hi[1] - lo[1])), 4),
                    "bloom_diameter_m_min_max": [round(min(diam), 4), round(max(diam), 4)]}
    brief_bad = []
    if not 5 <= len(heads) <= 7:
        brief_bad.append(f"blooms {len(heads)}")
    if min(diam) < 0.085 or max(diam) > 0.125:
        brief_bad.append(f"bloom diameter {min(diam):.4f} to {max(diam):.4f}")
    if not 0.35 <= height <= 0.43:
        brief_bad.append(f"height {height:.4f}")
    if not 0.32 <= width <= 0.43:
        brief_bad.append(f"width {width:.4f}")
    res["brief"]["outside_brief"] = brief_bad

    for k, b_ in (("open_shells", res["open_shells"]), ("negative_volume", res["negative_volume"]),
                  ("self_crossing_shells", res["self_crossing_shells"]), ("crossings_not_joints", len(bad)),
                  ("not_attached", sum(unattached.values())),
                  ("non_stem_vertices_below_2mm", res["ground"]["non_stem_vertices_below_2mm"]),
                  ("feet_beyond_1_5_cm", res["crown"]["feet_beyond_1_5_cm"]), ("outside_brief", len(brief_bad))):
        if b_:
            fails.append(f"{o.name} {k} {b_}")
    if abs(res["ground"]["min_z_m"]) > 0.0005:
        fails.append(f"{o.name} min z {res['ground']['min_z_m']}")
    report["pieces"][o.name] = res
    print("CHECK", o.name, json.dumps(res))

report["result"] = "PASS" if not fails else "FAIL"
report["fails"] = fails
json.dump(report, open(REP, "w"), indent=1)
print("CHECK_RESULT", report["result"], fails)
sys.exit(1 if fails else 0)
