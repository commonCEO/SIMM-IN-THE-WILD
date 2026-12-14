"""ENV-007 BR005: what the review cameras see, by orthographic ray casting a re-imported GLB (no render, no light).

Usage:
  blender -b --factory-startup -P measure_bush_views.py -- <out.json> <tag>=<glb> [<tag>=<glb> ...] [order=<build_info>]

Per view (front 39.8 degrees down; side 31 degrees right, 35 down; low 12 degrees down; alt 25 down from the back
left), at 600 px per metre over a 1.1 m square round (0, 0, 0.3) m, every pixel's ray is cast against all triangles and
the first hit labelled: leaf (Foliage pieces other than the cores), core (the Foliage pieces of 322 triangles), berry k,
stem, or none. Foliage and berry pieces are found by welding vertices at exact positions. Reported:

- berries: per berry (index by nearest centre in build order, read from the build info next to the GLB, or from
  order=<build_info>),
  visible pixels and the share of them within 3 px of a leaf pixel, and within 3 px of a leaf or core pixel (Codex's
  "lowest right berry" test: 1.6 % front for BR004 in Godot);
- silhouette: pixel count, width in px for each tenth of its height, bottom to top, and the right and left edge
  columns of each tenth;
- core and stem pixels;
- the forty leaf pieces with most visible pixels, with their centre and how much of their area faces the camera.
The label maps are saved as .npy next to <out.json> only when MEASURE_NPY is set (debugging; not packet files).
The cameras and pixel grid match render_bush_br004.py (view_dir, to_track_quat).
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ARGV = sys.argv[sys.argv.index("--") + 1:]
OUT = ARGV[0]
PAIRS = [a.split("=", 1) for a in ARGV[1:] if not a.startswith("order=")]
ORDER = ([a[6:] for a in ARGV[1:] if a.startswith("order=")] or [None])[0]
PPM = 600.0
SIZE = 1.1
TARGET = Vector((0.0, 0.0, 0.30))
VIEWS = {"front": (39.8, 0.0), "side": (35.0, 31.0), "low": (12.0, 0.0), "alt": (25.0, 220.0)}


def g2b(x, y, z):
    return Vector((x, -z, y))


def view_dir(down_deg, yaw_deg):
    a, y = math.radians(down_deg), math.radians(yaw_deg)
    return g2b(math.cos(a) * math.sin(y), math.sin(a), math.cos(a) * math.cos(y)).normalized()


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    dg = bpy.context.evaluated_depsgraph_get()
    parts = {}
    for o in bpy.context.scene.objects:
        if o.type != "MESH":
            continue
        key = o.name.split(".")[0].rsplit("_", 1)[1]
        me = o.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        M = o.matrix_world
        V = np.array([tuple(M @ v.co) for v in me.vertices])
        T = np.array([tuple(t.vertices) for t in me.loop_triangles])
        parts[key] = (V, T)
    return parts


def weld_components(V, T):
    key = {}
    vid = np.array([key.setdefault((round(x, 6), round(y, 6), round(z, 6)), len(key)) for x, y, z in V])
    parent = list(range(len(key)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a, b, c in vid[T]:
        ra, rb, rc = find(a), find(b), find(c)
        parent[rb] = ra
        parent[find(rc)] = ra
    roots = np.array([find(vid[t[0]]) for t in T])
    _, comp = np.unique(roots, return_inverse=True)
    return comp


def disc(r):
    k = []
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                k.append((dy, dx))
    return k


def dilate(mask, r):
    out = np.zeros_like(mask)
    H, W = mask.shape
    for dy, dx in disc(r):
        ys, yd = (slice(max(0, dy), H), slice(0, H - max(0, dy))) if dy >= 0 else (slice(0, H + dy), slice(-dy, H))
        xs, xd = (slice(max(0, dx), W), slice(0, W - max(0, dx))) if dx >= 0 else (slice(0, W + dx), slice(-dx, W))
        out[ys, xs] |= mask[yd, xd]
    return out


def measure(path):
    parts = load(path)
    tris, label, comp_all = [], [], []
    info_path = path.replace(".glb", "_build_info.json")
    order = None
    if not os.path.exists(info_path) and ORDER:
        info_path = ORDER
    if os.path.exists(info_path):
        order = np.array([b["centre_blender_m"] for b in json.load(open(info_path))["berries"]])
    Vf, Tf = parts["Foliage"]
    cf = weld_components(Vf, Tf)
    sizes = np.bincount(cf)
    core_ids = set(np.where(sizes == 322)[0].tolist())
    Vb, Tb = parts["Berries"]
    cb = weld_components(Vb, Tb)
    bc = np.array([Vb[Tb[cb == k]].reshape(-1, 3).mean(0) for k in range(cb.max() + 1)])
    if order is not None:
        bmap = [int(np.argmin(np.linalg.norm(order - c, axis=1))) for c in bc]
    else:
        bmap = list(range(len(bc)))
    rows = []                                           # per triangle: (kind, id)
    for t, c in zip(Tf, cf):
        rows.append(("core", int(c)) if int(c) in core_ids else ("leaf", int(c)))
    for t, c in zip(Tb, cb):
        rows.append(("berry", bmap[int(c)]))
    Vs, Ts = parts["Stems"]
    rows += [("stem", 0)] * len(Ts)
    V = np.concatenate([Vf, Vb, Vs])
    T = np.concatenate([Tf, Tb + len(Vf), Ts + len(Vf) + len(Vb)])
    bvh = BVHTree.FromPolygons(V.tolist(), T.tolist(), all_triangles=True)
    TN = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    TA = 0.5 * np.linalg.norm(TN, axis=1)
    TN = TN / np.maximum(1e-12, 2 * TA)[:, None]
    n_px = int(round(SIZE * PPM))
    res = {"glb": path, "views": {}}
    for vname, (down, yaw) in VIEWS.items():
        d = view_dir(down, yaw)
        q = (-d).to_track_quat("-Z", "Y")
        right, up = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0))
        kind = np.zeros((n_px, n_px), np.int8)          # 0 none, 1 leaf, 2 core, 3 berry, 4 stem
        bidx = -np.ones((n_px, n_px), np.int16)
        lidx = -np.ones((n_px, n_px), np.int32)
        tri = -np.ones((n_px, n_px), np.int32)
        origin0 = TARGET + d * 5.0
        for iy in range(n_px):
            for ix in range(n_px):
                o = origin0 + right * ((ix + 0.5 - n_px / 2) / PPM) + up * ((n_px / 2 - iy - 0.5) / PPM)
                hit = bvh.ray_cast(o, -d, 20.0)
                if hit[0] is None:
                    continue
                ti = hit[2]
                k, i = rows[ti]
                tri[iy, ix] = ti
                if k == "leaf":
                    kind[iy, ix] = 1
                    lidx[iy, ix] = i
                elif k == "core":
                    kind[iy, ix] = 2
                elif k == "berry":
                    kind[iy, ix] = 3
                    bidx[iy, ix] = i
                else:
                    kind[iy, ix] = 4
        leaf = kind == 1
        near_leaf = dilate(leaf, 3)
        near_green = dilate(leaf | (kind == 2), 3)
        berries = {}
        for b in sorted(set(bidx[bidx >= 0].tolist())):
            m = bidx == b
            n = int(m.sum())
            berries[b] = {"px": n, "near_leaf_3px": round(float((m & near_leaf).sum()) / n, 4),
                          "near_leaf_or_core_3px": round(float((m & near_green).sum()) / n, 4)}
        sil = kind > 0
        ys = np.where(sil.any(1))[0]
        top, bot = int(ys.min()), int(ys.max())
        tenths = []
        for k in range(10):
            y0 = bot - (k + 1) * (bot - top + 1) / 10.0
            y1 = bot - k * (bot - top + 1) / 10.0
            band = sil[max(0, int(math.ceil(y0))):int(y1) + 1]
            cols = np.where(band.any(0))[0]
            w = [int(r.sum()) for r in band]
            xs = [np.where(r)[0] for r in band if r.any()]
            tenths.append({"width_px_median": float(np.median([x.max() - x.min() + 1 for x in xs])) if xs else 0.0,
                           "left_px": int(cols.min()) if len(cols) else None,
                           "right_px": int(cols.max()) if len(cols) else None})
        comps = {}
        for c in np.unique(lidx[lidx >= 0]):
            m = lidx == c
            tri_c = np.unique(tri[m])
            facing = float(np.abs(TN[tri_c] @ np.array(d)).mean())
            ctr = Vf[Tf[cf == c]].reshape(-1, 3).mean(0)
            comps[int(c)] = {"px": int(m.sum()), "centre_blender_m": ctr.round(3).tolist(),
                             "tris": int(sizes[c]), "mean_facing": round(facing, 3)}
        biggest = sorted(comps.items(), key=lambda kv: -kv[1]["px"])[:40]
        res["views"][vname] = {
            "silhouette_px": int(sil.sum()), "height_px": bot - top + 1,
            "width_px": int(np.where(sil.any(0))[0].ptp() + 1),
            "tenths_bottom_up": tenths,
            "core_px": int((kind == 2).sum()), "stem_px": int((kind == 4).sum()), "leaf_px": int(leaf.sum()),
            "berry_px": int((kind == 3).sum()), "berries": berries,
            "largest_leaf_pieces": [{"piece": k, **v} for k, v in biggest]}
        if os.environ.get("MEASURE_NPY"):         # label maps for debugging only; not part of a packet
            np.save(OUT.replace(".json", "_%s_%s.npy" % (os.path.basename(path).split(".")[0], vname)), kind)
        print("VIEW", os.path.basename(path), vname, res["views"][vname]["silhouette_px"], "core", res["views"][vname]["core_px"])
    return res


out = {"method": __doc__.strip(), "px_per_m": PPM, "results": {}}
for tag, path in PAIRS:
    out["results"][tag] = measure(path)
with open(OUT, "w") as f:
    json.dump(out, f, indent=1)
print("MEASURE_DONE", OUT)
