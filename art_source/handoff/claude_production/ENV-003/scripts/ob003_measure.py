"""ENV-003 OB003 measurements (Fable): the lower wood of OB002 and OB003 side by side, read from the two exported
GLBs. Rules nothing; check_ob003.py rules. Writes one JSON.

  blender -b --factory-startup --python-exit-code 1 -P ob003_measure.py -- <oak_ob003.glb> <oak_ob002.glb> <ob003_measurements.json>

For each tree, every 0.05 m from 0.00 to 1.40 m:
  solid      the wood's solid cross-section on a 5 mm grid (the cut through the mesh is drawn, the outside flooded
             from the border; shells inside the wood do not count): pieces of 40 cells or more, area in square metres,
             the middle of its area, and its outline radius from the pivot's axis in 72 sectors of 5 degrees as most,
             least and mean
  vertices   the furthest wood vertex from the axis between this height and the next
At 0.00 m (the ground) and 0.03 m: the roots, as peaks in the 72-sector outline that stand 0.08 m or more out from
the hollows beside them, with their direction, reach and the angle to the next root; and the footprint at the ground.
Foliage: sha256 of the foliage node's position, normal, tangent, UV and index bytes in both files.
"""
import bpy, sys, json, math, hashlib, struct
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
GLB3, GLB2, OUT = argv[0], argv[1], argv[2]
N72 = 72


def r3(v):
    return round(float(v), 3)


def load(path, stem):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    o = bpy.data.objects["ENV003_Oak_%s_Trunk" % stem]
    me = o.data
    n = len(me.vertices)
    v = np.empty(n * 3)
    me.vertices.foreach_get("co", v)
    v = v.reshape(n, 3)
    m = np.array(o.matrix_world)
    v = v @ m[:3, :3].T + m[:3, 3]
    me.calc_loop_triangles()
    t = np.empty(len(me.loop_triangles) * 3, dtype=np.int32)
    me.loop_triangles.foreach_get("vertices", t)
    return v, t.reshape(-1, 3)


def segments(v, t, z):
    zz = v[t][:, :, 2]
    out = []
    for k in np.nonzero((zz.min(1) < z) & (zz.max(1) > z))[0]:
        ends = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            pa, pb = v[t[k, a]], v[t[k, b]]
            if (pa[2] - z) * (pb[2] - z) < 0:
                ends.append((pa + (z - pa[2]) / (pb[2] - pa[2]) * (pb - pa))[:2])
        if len(ends) == 2:
            out.append(ends)
    return np.array(out)


def solid(v, t, z, cell=0.005, half=1.1):
    seg = segments(v, t, z)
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
    while True:
        grow = outside.copy()
        grow[1:, :] |= outside[:-1, :]
        grow[:-1, :] |= outside[1:, :]
        grow[:, 1:] |= outside[:, :-1]
        grow[:, :-1] |= outside[:, 1:]
        grow &= ~wall
        if (grow == outside).all():
            break
        outside = grow
    wood = ~outside
    label = np.zeros(wood.shape, dtype=np.int32)
    sizes = []
    for r0, c0 in np.argwhere(wood):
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
                    if 0 <= rr < n and 0 <= cc < n and wood[rr, cc] and not label[rr, cc]:
                        label[rr, cc] = len(sizes) + 1
                        stack.append((rr, cc))
        sizes.append(cnt)
    ys, xs = np.nonzero(wood)
    x, y = (xs + 0.5) * cell - half, (ys + 0.5) * cell - half
    rad, az = np.hypot(x, y), np.arctan2(y, x)
    k = ((az + math.pi) / (2 * math.pi) * N72).astype(int) % N72
    prof = np.array([float(rad[k == i].max()) if (k == i).any() else 0.0 for i in range(N72)])
    return {"pieces": sum(1 for c in sizes if c >= 40), "area_m2": len(x) * cell * cell,
            "middle_m": [float(x.mean()), float(y.mean())] if len(x) else [0.0, 0.0], "profile": prof}


def lobes(prof, min_prom=0.08):
    n = len(prof)
    sm = np.array([prof[[(i + d) % n for d in (-1, 0, 1)]].mean() for i in range(n)])
    peaks = []
    for i in range(n):
        if all(sm[i] >= sm[(i + d) % n] for d in (-3, -2, -1, 1, 2, 3)) and not any(abs(i - p) <= 3 or n - abs(i - p) <= 3 for p in peaks):
            peaks.append(i)
    out = []
    for i in peaks:
        lo_l = min(sm[(i - d) % n] for d in range(1, n // 4))
        lo_r = min(sm[(i + d) % n] for d in range(1, n // 4))
        if sm[i] - max(lo_l, lo_r) >= min_prom:
            out.append(i)
    return sorted(out)


def roots_at(s):
    pk = lobes(s["profile"])
    out = []
    for j, i in enumerate(pk):
        nxt = pk[(j + 1) % len(pk)]
        out.append({"direction_deg": r3((i + 0.5) * 360.0 / N72 - 180.0), "reach_m": r3(s["profile"][i]),
                    "angle_to_next_deg": r3(((nxt - i) % N72) * 360.0 / N72) if len(pk) > 1 else 360.0})
    return out


def measure(path, stem):
    v, t = load(path, stem)
    rho = np.hypot(v[:, 0], v[:, 1])
    rows, cache = [], {}
    for z in np.round(np.arange(0.0, 1.4001, 0.05), 2):
        s = solid(v, t, float(z))
        cache[float(z)] = s
        band = (v[:, 2] >= z) & (v[:, 2] < z + 0.05)
        p = s["profile"]
        rows.append({"z_m": float(z), "pieces": s["pieces"], "area_m2": round(s["area_m2"], 4),
                     "middle_m": [r3(c) for c in s["middle_m"]], "outline_most_m": r3(p.max()),
                     "outline_least_m": r3(p.min()), "outline_mean_m": r3(p.mean()),
                     "vertex_most_to_next_m": r3(rho[band].max()) if band.any() else None})
    s03 = solid(v, t, 0.03)
    low = v[:, 2] < 1.0
    return {"wood_triangles": int(len(t)), "wood_max_radius_below_1_m": round(float(rho[low].max()), 4),
            "lowest_wood_m": r3(v[:, 2].min()), "by_height": rows,
            "roots_at_0_03_m": roots_at(s03), "roots_at_0_00_m": roots_at(cache[0.0]),
            "footprint_at_0_00_m": {"pieces": cache[0.0]["pieces"], "area_m2": round(cache[0.0]["area_m2"], 4),
                                    "outline_radius_m_by_sector": [r3(q) for q in cache[0.0]["profile"]]},
            "outline_radius_at_0_03_m_by_sector": [r3(q) for q in s03["profile"]]}


def foliage_bytes(path, node_name):
    raw = open(path, "rb").read()
    jl = struct.unpack_from("<I", raw, 12)[0]
    js = json.loads(raw[20:20 + jl])
    bl = struct.unpack_from("<I", raw, 20 + jl)[0]
    bin_ = raw[28 + jl:28 + jl + bl]

    def acc(i):
        a = js["accessors"][i]
        bv = js["bufferViews"][a["bufferView"]]
        comp = {5126: 4, 5125: 4, 5123: 2, 5121: 1}[a["componentType"]]
        width = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        st = bv.get("byteStride", comp * width)
        off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        return b"".join(bin_[off + k * st: off + k * st + comp * width] for k in range(a["count"]))

    node = next(n for n in js["nodes"] if n.get("name") == node_name)
    out = {}
    for p in js["meshes"][node["mesh"]]["primitives"]:
        for k, i in sorted(p["attributes"].items()):
            out[k] = hashlib.sha256(acc(i)).hexdigest()
        out["indices"] = hashlib.sha256(acc(p["indices"])).hexdigest()
    out["transform"] = {k: node[k] for k in ("translation", "rotation", "scale", "matrix") if k in node}
    return out


m3 = measure(GLB3, "OB003")
m2 = measure(GLB2, "OB002")
f3 = foliage_bytes(GLB3, "ENV003_Oak_OB003_Foliage")
f2 = foliage_bytes(GLB2, "ENV003_Oak_OB002_Foliage")
res = {"ob003": {"glb": GLB3.split("/")[-1], "sha256": hashlib.sha256(open(GLB3, "rb").read()).hexdigest(), **m3},
       "ob002": {"glb": GLB2.split("/")[-1], "sha256": hashlib.sha256(open(GLB2, "rb").read()).hexdigest(), **m2},
       "foliage": {"ob003": f3, "ob002": f2, "identical": f3 == f2},
       "axes": "Blender +Z up as imported (glTF +Y up); pivot at the origin on the ground; sectors run from -180 degrees "
                "(Blender -X) anticlockwise seen from above; Blender +Y is Godot -Z"}
json.dump(res, open(OUT, "w"), indent=1)
print("MEASURED", OUT, "foliage identical", f3 == f2, "roots ob003", len(m3["roots_at_0_03_m"]), "ob002",
      len(m2["roots_at_0_03_m"]))
