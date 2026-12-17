"""ENV-004 T005 preservation and paint check (Fable). Plain Python 3 with numpy and Pillow; reads the delivered GLBs.

  python3 check_t005.py <t004.glb> <t005.glb> <report.json>

T005 changes only the canvas (the part ENV004_Tent_T005_Canvas). Fails (exit 1) unless:
  preserved  Poles and Vine: every primitive's triangles are T004's: POSITION, NORMAL and TEXCOORD_0 of every
             triangle corner, in triangle order, are bit-identical (read through the index buffers); accessor bytes
             and TANGENT are reported
  canvas     the canvas keeps T004's material (tent_canvas, one primitive); every T005 canvas triangle without a
             T004 triangle of the same three TEXCOORD_0 corners lies in the door flap zone (so the side canvas, back
             wall, roll, ties and ground sheet keep T004's UVs); the roll, ties and ground sheet triangles also keep
             T004's positions (bit-identical corners)
  texels     albedo (2048) and normal map (1024): every texel that a Poles or Vine triangle covers (texel centre
             inside the triangle's UVs) is byte-identical to T004's, and every texel that differs from T004's lies
             within MARGIN rings (4-neighbour steps) of a texel a canvas triangle covers
  images     the same image sizes and the same material to image wiring as T004
  bounds     T005's overall bounds lie inside T004's (Godot Y-up, from the accessors)
Reports the UV stretch of the matched canvas triangles (texel density T005 / T004, from 3D area at equal UV area)
and the door flap's texel density in T004 and T005.
"""
import sys, json, struct, hashlib, io
import numpy as np
from PIL import Image

T4, T5, REP = sys.argv[1], sys.argv[2], sys.argv[3]
MARGIN = 9
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def read_glb(path):
    raw = open(path, "rb").read()
    clen = struct.unpack_from("<I", raw, 12)[0]
    gj = json.loads(raw[20:20 + clen])
    off = 20 + clen
    blen = struct.unpack_from("<I", raw, off)[0]
    return gj, raw[off + 8:off + 8 + blen], hashlib.sha256(raw).hexdigest()


def accessor(gj, binc, i):
    a = gj["accessors"][i]
    bv = gj["bufferViews"][a["bufferView"]]
    n, k, dt = a["count"], NC[a["type"]], np.dtype(CT[a["componentType"]])
    start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = bv.get("byteStride", 0) or k * dt.itemsize
    assert stride == k * dt.itemsize
    return np.frombuffer(binc, dtype=dt, count=n * k, offset=start).reshape(n, k)


def meshes(gj, binc):
    out = {}
    for node in gj["nodes"]:
        if "mesh" not in node:
            continue
        prims = []
        for p in gj["meshes"][node["mesh"]]["primitives"]:
            at = p["attributes"]
            prims.append({"material": gj["materials"][p["material"]]["name"], "idx": accessor(gj, binc, p["indices"]).ravel(),
                          **{k: accessor(gj, binc, at[k]) for k in ("POSITION", "NORMAL", "TEXCOORD_0", "TANGENT") if k in at},
                          "raw": {k: bytes(accessor(gj, binc, at[k]).tobytes()) for k in at}})
        out[node["name"].rsplit("_", 1)[1]] = prims
    return out


def images(gj, binc):
    out = {}
    for t, im in enumerate(gj["images"]):
        bv = gj["bufferViews"][im["bufferView"]]
        data = binc[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
        out["normal" if "normal" in im["name"] else "albedo"] = np.asarray(Image.open(io.BytesIO(data)).convert("RGB"))
    return out


def wiring(gj):
    w = {}
    for m in gj["materials"]:
        src = lambda ti: gj["images"][gj["textures"][ti]["source"]]["name"].rsplit("_", 1)[1]
        w[m["name"]] = {"base": src(m["pbrMetallicRoughness"]["baseColorTexture"]["index"]),
                        "normal": src(m["normalTexture"]["index"])}
    return w


def raster(uv_tris, n):
    """texels whose centres fall inside any of the triangles (glTF UVs, origin top left)"""
    cov = np.zeros((n, n), dtype=bool)
    for t in uv_tris * n:
        a, b, c = t
        x0, x1 = max(0, int(np.floor(t[:, 0].min()))), min(n - 1, int(np.ceil(t[:, 0].max())))
        y0, y1 = max(0, int(np.floor(t[:, 1].min()))), min(n - 1, int(np.ceil(t[:, 1].max())))
        d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-12:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        l1 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / d
        l2 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / d
        cov[y0:y1 + 1, x0:x1 + 1] |= (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1)
    return cov


def grow(m, rings):
    """4-neighbour rings, wrapping round the image edges as the builder's margins do (np.roll)"""
    m = m.copy()
    for _ in range(rings):
        g = m.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            g |= np.roll(m, (dy, dx), (0, 1))
        m = g
    return m


def tris(p, att):
    return p[att].astype(np.float64)[p["idx"]].reshape(-1, 3, p[att].shape[1])


G = {}
for key, path in (("t004", T4), ("t005", T5)):
    gj, binc, sha = read_glb(path)
    G[key] = {"gj": gj, "m": meshes(gj, binc), "img": images(gj, binc), "sha": sha, "wiring": wiring(gj)}
fails = []
rep = {"glb_sha256": {k: v["sha"] for k, v in G.items()}, "preserved": {}}
m4, m5 = G["t004"]["m"], G["t005"]["m"]

for part in ("Poles", "Vine"):
    p4, p5 = m4.get(part), m5.get(part)
    if p4 is None or p5 is None or len(p4) != len(p5):
        fails.append("%s: missing or different primitive count" % part)
        continue
    for k, (a, b) in enumerate(zip(p4, p5)):
        key = "%s/%d/%s" % (part, k, a["material"])
        r = {"material_same": a["material"] == b["material"], "triangles": [len(a["idx"]) // 3, len(b["idx"]) // 3]}
        same_tri = len(a["idx"]) == len(b["idx"])
        for att in ("POSITION", "NORMAL", "TEXCOORD_0", "TANGENT"):
            ok = same_tri and np.array_equal(a[att][a["idx"]].view(np.uint32), b[att][b["idx"]].view(np.uint32))
            r[att + "_per_corner_bit_identical"] = bool(ok)
            r[att + "_accessor_bytes_identical"] = a["raw"][att] == b["raw"][att]
            if same_tri and not ok:
                r[att + "_per_corner_max_abs_difference"] = float(np.abs(a[att][a["idx"]].astype(np.float64) -
                                                                         b[att][b["idx"]].astype(np.float64)).max())
            if not ok and att != "TANGENT":
                fails.append("%s: %s differs" % (key, att))
        r["indices_bytes_identical"] = a["idx"].tobytes() == b["idx"].tobytes()
        if not r["material_same"]:
            fails.append("%s: material differs" % key)
        rep["preserved"][key] = r

c4, c5 = m4["Canvas"], m5["Canvas"]
if [p["material"] for p in c4] != ["tent_canvas"] or [p["material"] for p in c5] != ["tent_canvas"]:
    fails.append("canvas primitives or material differ from one tent_canvas primitive")
c4, c5 = c4[0], c5[0]
uv4, uv5 = tris(c4, "TEXCOORD_0"), tris(c5, "TEXCOORD_0")
P4, P5 = tris(c4, "POSITION"), tris(c5, "POSITION")
key = lambda t: tuple(sorted(tuple(np.float32(v).tobytes() for v in c) for c in t))
idx4 = {key(t): i for i, t in enumerate(uv4)}
match = np.array([idx4.get(key(t), -1) for t in uv5])
mm = match >= 0
# the door flap: the T005 triangles without T004 UVs, all of which must lie in front of the canvas end left of the
# doorway (Blender y < -0.80, x < 0.20, i.e. Godot z > 0.80); T004's flap: its triangles no T005 triangle matches
cen5, cen4 = P5.mean(1), P4.mean(1)
flap5 = ~mm
used = np.zeros(len(uv4), dtype=bool)
used[match[mm]] = True
flap4 = ~used
unmatched = flap5 & ~((cen5[:, 2] > 0.80) & (cen5[:, 0] < 0.20))


def components(P):
    """connected pieces of a triangle soup, joined where triangles share a corner position (bit-identical)"""
    keys = {}
    corner = np.array([[keys.setdefault(P[t, j].astype(np.float32).tobytes(), len(keys)) for j in range(3)] for t in range(len(P))])
    parent = np.arange(len(keys))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for a, b, c in corner:
        ra, rb, rc = find(a), find(b), find(c)
        parent[rb] = ra
        parent[find(rc)] = ra
    return np.array([find(c[0]) for c in corner])


def roll_ground(P):
    """triangles of the pieces that are the ground sheet (every point below 2 cm), the rolled right flap and its two
    ties (pieces whose points all lie within 8 cm of the roll's axis, from T004's frame numbers in the build info
    paint_dims: CZ 1.42762, TP (0.05457, 1.46107), HP (0.95, 0), YC 0.80)"""
    t = np.linspace(0, 1, 81)
    rz = (1.42762 - 0.145) * (1 - t) + 0.07 * t
    q = np.clip((1.46107 - rz) / 1.46107, 0, 1)
    ax = np.stack([0.05457 + (0.95 - 0.05457) * q - 0.115 - 0.01 * np.sin(np.pi * t),
                   -0.80 + 0.004 - 0.004 * np.sin(np.pi * t), rz], 1)
    comp = components(P)
    out = np.zeros(len(P), dtype=bool)
    pieces = {}
    for c in np.unique(comp):
        sel = comp == c
        Q = P[sel].reshape(-1, 3)
        x, y, z = Q[:, 0], -Q[:, 2], Q[:, 1]                     # Godot Y-up back to Blender (x, y, z)
        d = np.linalg.norm(np.stack([x, y, z], 1)[:, None, :] - ax[None], axis=2).min(1)
        kind = "ground" if z.max() < 0.02 else ("roll_or_tie" if d.max() < 0.08 else None)
        if kind:
            out |= sel
            pieces.setdefault(kind, []).append(int(sel.sum()))
    return out, pieces
pos_same = np.array([m >= 0 and np.array_equal(P5[i].astype(np.float32).view(np.uint32), P4[m].astype(np.float32).view(np.uint32))
                     for i, m in enumerate(match)])
rg, rg_pieces = roll_ground(P5)
rg &= mm
area = lambda P: 0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
uvarea = lambda U: 0.5 * np.abs((U[:, 1, 0] - U[:, 0, 0]) * (U[:, 2, 1] - U[:, 0, 1]) - (U[:, 2, 0] - U[:, 0, 0]) * (U[:, 1, 1] - U[:, 0, 1]))
dens_ratio = np.sqrt(area(P4[match[mm]]) / np.maximum(area(P5[mm]), 1e-12))
d4f = np.sqrt(uvarea(uv4[flap4]) / np.maximum(area(P4[flap4]), 1e-12)) * 2048
d5f = np.sqrt(uvarea(uv5[flap5]) / np.maximum(area(P5[flap5]), 1e-12)) * 2048
rep["canvas"] = {"triangles": [len(uv4), len(uv5)], "door_flap_triangles": [int(flap4.sum()), int(flap5.sum())],
                 "triangles_with_t004_uvs": int(mm.sum()), "triangles_without_outside_flap_zone": int(unmatched.sum()),
                 "roll_ties_ground_triangles": int(rg.sum()), "roll_ties_ground_pieces_triangles": rg_pieces, "roll_ties_ground_positions_identical": int((rg & pos_same).sum()),
                 "matched_triangles_moved": int((mm & ~pos_same).sum()),
                 "uv_stretch_matched_density_ratio_p5_p50_p95": [round(float(np.percentile(dens_ratio, q)), 3) for q in (5, 50, 95)],
                 "uv_stretch_matched_density_ratio_min_max": [round(float(dens_ratio.min()), 3), round(float(dens_ratio.max()), 3)],
                 "door_flap_texels_per_m_2048_p5_p50_p95": {"t004": [round(float(np.percentile(d4f, q)), 1) for q in (5, 50, 95)],
                                                            "t005": [round(float(np.percentile(d5f, q)), 1) for q in (5, 50, 95)]}}
if unmatched.any():
    fails.append("%d canvas triangles outside the door flap zone have no T004 UVs" % unmatched.sum())
if (rg & ~pos_same).any():
    fails.append("%d roll, tie or ground sheet triangles moved" % (rg & ~pos_same).sum())

I4, I5 = G["t004"]["img"], G["t005"]["img"]
rep["texels"] = {}
for name, n in (("albedo", 2048), ("normal", 1024)):
    a, b = I4[name], I5[name]
    if a.shape != b.shape:
        fails.append("%s image size differs" % name)
        continue
    other = raster(np.concatenate([tris(p, "TEXCOORD_0") for part in ("Poles", "Vine") for p in m5[part]]), n)
    canvas = raster(uv5, n)
    diff = (a != b).any(-1)
    near = grow(canvas, MARGIN)
    r = {"size": n, "differing_texels": int(diff.sum()), "differing_on_poles_or_vine_texels": int((diff & other).sum()),
         "differing_outside_canvas_margin": int((diff & ~near).sum()), "canvas_texels": int(canvas.sum()),
         "max_channel_difference_on_canvas_texels": int(np.abs(a.astype(int) - b.astype(int)).max(-1)[canvas].max())}
    rep["texels"][name] = r
    if r["differing_on_poles_or_vine_texels"]:
        fails.append("%s: %d pole or vine texels differ from T004" % (name, r["differing_on_poles_or_vine_texels"]))
    if r["differing_outside_canvas_margin"]:
        fails.append("%s: %d texels outside the canvas margin differ from T004" % (name, r["differing_outside_canvas_margin"]))
w4, w5 = G["t004"]["wiring"], G["t005"]["wiring"]
rep["material_images"] = w5
if w4 != w5:
    fails.append("material to image wiring differs")


def bounds(ms):
    pts = np.concatenate([p["POSITION"] for prims in ms.values() for p in prims])
    return pts.min(0), pts.max(0)


B4, B5 = bounds(m4), bounds(m5)
rep["bounds_godot_yup_m"] = {"t004": [B4[0].round(4).tolist(), B4[1].round(4).tolist()],
                             "t005": [B5[0].round(4).tolist(), B5[1].round(4).tolist()]}
if (B5[0] < B4[0] - 1e-5).any() or (B5[1] > B4[1] + 1e-5).any():
    fails.append("T005 bounds outside T004's")
rep["fails"] = fails
rep["result"] = "PASS" if not fails else "FAIL"
json.dump(rep, open(REP, "w"), indent=1)
print("CHECK_T005", rep["result"], fails, json.dumps(rep["canvas"]), json.dumps(rep["texels"]))
sys.exit(1 if fails else 0)
