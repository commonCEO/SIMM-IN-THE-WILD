"""ENV-003 B007 leaf flow and tip clearance (Fable). Plain Python with numpy; reads the GLB files themselves, not
through Blender, and shares no code with the builder.

  python3 b007_flow.py <birch_b007.glb> <birch_b007_build_info.json> <birch_b006.glb> <birch_b006_build_info.json> <out.json>

For each tree, from its foliage mesh (glTF Y-up turned to Blender Z-up: (x, y, z) -> (x, -z, y), metres):
  leaves       islands of triangles that share vertices. A leaf's top is a fan of 4 triangles round one corner (its
               underside, 2 triangles on corners of their own, is left out); an island of 30 triangles or more is a
               core. A leaf's place is the mean of its top's 5 corners; its axis runs between the two outline
               corners furthest apart.
  free         a leaf whose place lies more than 0.12 m (and, counted apart, 0.25 m) from every core vertex: a leaf
               that hangs or stands out from its group
  ladder       a free leaf with 3 or more other free leaves within 0.035 m sideways and 0.02 to 0.20 m above or
               below it: leaves stacked in one column (B006's tassels). Given as a share of the free leaves.
  chains       free leaves joined when they lie within 0.05 m sideways and 0.12 m in height of each other; each
               chain's height (top to bottom of its leaves' places). Parallel pairs: two chains of 0.20 m or more
               whose middles lie within 0.12 m sideways and whose height ranges overlap by 60 % of the shorter.
  angles       the free leaves' axes, degrees from vertical (0: hanging straight down or standing straight up)
  bunches      the three low bunches (l_low, mid, r_low; centre and radii from the build info, grown by 15 %): the
               smallest hop between leaf places, from 0.03 to 0.30 m, at which the bunch's leaves join the crown's
               highest leaf through other leaves. Small: the bunch reads as part of its branch; large: it floats.
  profile      each cascade (x < 0 left, x >= 0 right): leaf places per 0.10 m band of height from the lowest leaf
               to the highest, and the empty bands between them
  clearance    the lowest foliage vertex; among the vertices whose native screen height (z cos 39.8 + y sin 39.8,
               y away from the camera) is 1.6 to 1.95 m (the purple herb's height) the furthest left; and the
               lowest foliage vertex left of x -0.3 m, between -0.3 and 0.3 m, and right of 0.3 m
"""
import hashlib
import json
import math
import struct
import sys

import numpy as np

GLB7, INFO7, GLB6, INFO6, OUT = sys.argv[1:6]


def glb_foliage(path):
    raw = open(path, "rb").read()
    jl = struct.unpack_from("<I", raw, 12)[0]
    js = json.loads(raw[20:20 + jl])
    b0 = 28 + jl
    node = next(n for n in js["nodes"] if n.get("name", "").endswith("_Foliage"))
    prim = js["meshes"][node["mesh"]]["primitives"][0]

    def acc(i, dt, nc):
        a = js["accessors"][i]
        bv = js["bufferViews"][a["bufferView"]]
        off = b0 + bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(raw, dtype=dt, count=a["count"] * nc, offset=off).reshape(a["count"], nc)

    pos = acc(prim["attributes"]["POSITION"], "<f4", 3).astype(np.float64)
    ia = js["accessors"][prim["indices"]]
    idx = acc(prim["indices"], {5123: "<u2", 5125: "<u4"}[ia["componentType"]], 1).reshape(-1, 3).astype(np.int64)
    pos = np.stack([pos[:, 0], -pos[:, 2], pos[:, 1]], 1)
    return pos, idx, hashlib.sha256(raw).hexdigest()


def islands(nv, tris):
    parent = np.arange(nv)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a, b, c in tris:
        ra, rb, rc = find(a), find(b), find(c)
        parent[rb] = ra
        parent[find(rc)] = ra
    roots = np.array([find(t[0]) for t in tris])
    order = np.argsort(roots, kind="stable")
    cuts = np.nonzero(np.diff(roots[order]))[0] + 1
    return np.split(order, cuts)


def link_components(p, hop, keep=None):
    """components of points joined when closer than hop (a grid of hop-sized cells)"""
    n = len(p)
    parent = np.arange(n)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    cell = np.floor(p / hop).astype(np.int64)
    grid = {}
    for i, c in enumerate(map(tuple, cell)):
        grid.setdefault(c, []).append(i)
    for c, members in grid.items():
        near = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    near.extend(grid.get((c[0] + dx, c[1] + dy, c[2] + dz), ()))
        near = np.array(near)
        for i in members:
            d = np.linalg.norm(p[near] - p[i], axis=1)
            for j in near[d < hop]:
                ri, rj = find(i), find(int(j))
                if ri != rj:
                    parent[rj] = ri
    return np.array([find(i) for i in range(n)])


def pct(a, q):
    return round(float(np.percentile(a, q)), 3) if len(a) else None


def measure(glb, info_path):
    pos, tris, sha = glb_foliage(glb)
    info = json.load(open(info_path))
    groups = {g["group"]: g for g in info["group_list"]}
    isl = islands(len(pos), tris)
    places, axes, core_v = [], [], []
    for ts in isl:
        vs = np.unique(tris[ts])
        if len(ts) >= 30:
            core_v.append(pos[vs])
            continue
        if len(ts) != 4 or len(vs) != 5:
            continue
        cnt = np.bincount(tris[ts].ravel(), minlength=pos.shape[0])[vs]
        hub = vs[np.argmax(cnt)]
        rim = [v for v in vs if v != hub]
        d = np.linalg.norm(pos[rim][:, None] - pos[rim][None], axis=2)
        i, j = np.unravel_index(np.argmax(d), d.shape)
        places.append(pos[vs].mean(0))
        axes.append(pos[rim[j]] - pos[rim[i]])
    P, A = np.array(places), np.array(axes)
    C = np.vstack(core_v)
    dist = np.empty(len(P))
    for k in range(0, len(P), 256):
        dist[k:k + 256] = np.sqrt(((P[k:k + 256, None] - C[None]) ** 2).sum(2)).min(1)
    free = dist > 0.12
    F = P[free]
    # ladders
    dxy = np.sqrt(((F[:, None, :2] - F[None, :, :2]) ** 2).sum(2))
    dz = np.abs(F[:, None, 2] - F[None, :, 2])
    col = (dxy < 0.035) & (dz > 0.02) & (dz < 0.20)
    ladder = col.sum(1) >= 3
    # chains
    link = (dxy < 0.05) & (dz < 0.12)
    parent = np.arange(len(F))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for i, j in zip(*np.nonzero(np.triu(link, 1))):
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[rj] = ri
    lab = np.array([find(i) for i in range(len(F))])
    chains = []
    for r in np.unique(lab):
        m = F[lab == r]
        chains.append((float(m[:, 2].max() - m[:, 2].min()), m[:, :2].mean(0), m[:, 2].min(), m[:, 2].max(), len(m)))
    hts = np.array([c[0] for c in chains])
    long_ = [c for c in chains if c[0] >= 0.20]
    par = 0
    for a in range(len(long_)):
        for b in range(a + 1, len(long_)):
            ca, cb = long_[a], long_[b]
            if np.linalg.norm(ca[1] - cb[1]) < 0.12:
                ov = min(ca[3], cb[3]) - max(ca[2], cb[2])
                if ov > 0.6 * min(ca[0], cb[0]):
                    par += 1
    ang = np.degrees(np.arccos(np.clip(np.abs(A[free][:, 2]) / np.linalg.norm(A[free], axis=1), 0, 1)))
    # bunches
    top = int(np.argmax(P[:, 2]))
    hops = (0.03, 0.04, 0.05, 0.06, 0.08, 0.10, 0.12, 0.15, 0.20, 0.25, 0.30)
    comps = {h: link_components(P, h) for h in hops}
    bunches = {}
    for name in ("l_low", "mid", "r_low"):
        g = groups[name]
        c, rx, rz = np.array(g["centre_m"]), g["rx_m"] * 1.15, g["rz_m"] * 1.15
        rel = P - c
        inb = (rel[:, 0] ** 2 + rel[:, 1] ** 2) / rx ** 2 + rel[:, 2] ** 2 / rz ** 2 < 1
        joined = next((h for h in hops if np.any(comps[h][inb] == comps[h][top])), None)
        bunches[name] = {"leaves_in_bunch": int(inb.sum()), "joins_crown_at_hop_m": joined,
                         "lowest_leaf_m": round(float(P[inb, 2].min()), 3) if inb.any() else None}
    # profile
    prof = {}
    for side, m in (("left", P[:, 0] < 0), ("right", P[:, 0] >= 0)):
        z = P[m, 2]
        edges = np.arange(np.floor(z.min() * 10) / 10, z.max() + 0.1, 0.1)
        h, _ = np.histogram(z, edges)
        prof[side] = {"from_m": round(float(edges[0]), 2), "leaves_per_0_1_m": [int(v) for v in h],
                      "empty_bands": int((h == 0).sum())}
    # clearance
    sh = pos[:, 2] * math.cos(math.radians(39.8)) + pos[:, 1] * math.sin(math.radians(39.8))
    band = pos[(sh >= 1.6) & (sh <= 1.95)]
    clear = {"foliage_lowest_m": round(float(pos[:, 2].min()), 3),
             "left_edge_at_herb_height_m": round(float(band[:, 0].min()), 3),
             "lowest_by_part_m": {k: round(float(pos[m, 2].min()), 3) for k, m in
                                  (("left_of_x_-0.3", pos[:, 0] < -0.3),
                                   ("x_-0.3_to_0.3", (pos[:, 0] >= -0.3) & (pos[:, 0] <= 0.3)),
                                   ("right_of_x_0.3", pos[:, 0] > 0.3))}}
    return {"glb_sha256": sha, "leaves": int(len(P)), "core_vertices": int(len(C)),
            "free_over_0_12_m": int(free.sum()), "free_over_0_25_m": int((dist > 0.25).sum()),
            "free_share": round(float(free.mean()), 4),
            "ladder_share_of_free": round(float(ladder.mean()), 4) if len(F) else None,
            "chains": {"count": len(chains), "height_p50_m": pct(hts, 50), "height_p90_m": pct(hts, 90),
                       "height_max_m": round(float(hts.max()), 3) if len(hts) else None,
                       "over_0_20_m": len(long_), "over_0_30_m": int((hts >= 0.30).sum()), "parallel_pairs": par},
            "free_leaf_angle_from_vertical_deg": {"p10": pct(ang, 10), "p50": pct(ang, 50), "p90": pct(ang, 90),
                                                  "share_under_20": round(float((ang < 20).mean()), 4)},
            "bunches": bunches, "profile": prof, "clearance": clear}


res = {"method": "see b007_flow.py", "b007": measure(GLB7, INFO7), "b006": measure(GLB6, INFO6)}
json.dump(res, open(OUT, "w"), indent=1)
for k in ("b006", "b007"):
    r = res[k]
    print("FLOW", k, json.dumps({x: r[x] for x in ("leaves", "free_over_0_12_m", "free_over_0_25_m",
                                                   "ladder_share_of_free", "chains", "free_leaf_angle_from_vertical_deg",
                                                   "bunches", "clearance")}))
