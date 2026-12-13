"""ENV-005 PB002 framing pine check (Fable). Reads the exported GLB in a fresh Blender scene and rules on what
Codex's dispatches at b27a33d (PB001) and aba0d66 (PB002) ask of the tree itself. It shares no code with
build_pine_pb002.py. It is check_pb001.py with the names changed, the fingers rule added and the 10 cm fringe's
limit raised (see all_sides).

  blender -b --factory-startup --python-exit-code 1 -P check_pb002.py -- <pine_pb002.glb> <check_pb002.json> <pine_pb002_build_info.json> <pine_pp003.glb> <pine_pp001.glb> <pine_pb001.glb>

PP003 is the tree whose palette PB002 keeps. PP001 is the pine that stood at the four framing positions before
PB001: its rings are what "no rigid rings" is measured against. PB001 is the tree PB002 revises: its fingers are
measured the same way and reported.

Rules (exit 1 and result FAIL if any fails):
  parts      one root ENV005_Pine_PB002, a trunk mesh with material pine_pb002_bark and a crown mesh with
             material pine_pb002_foliage (wood and foliage separate); identity transforms; both materials
             opaque; nothing else in the file: no camera, light, skin or animation
  budget     25,000 to 40,000 triangles (Codex)
  size       top between 2.90 and 3.00 m (Codex: about 2.95 m), the crown 1.90 to 2.15 m across in x and in y
             (Codex: 2 m), lowest point of the wood 0.03 to 0.08 m under the ground
  axes       read from the file itself, before any importer touches it: no node carries a rotation, a scale, a
             translation or a matrix (an untransformed root); the height runs along glTF +Y; the pivot is on
             the ground inside the trunk (the wood's cut a millimetre above the ground has wood in all twelve
             sectors of 30 degrees round the origin)
  vectors    read from the file itself: every position, normal and texture coordinate is finite, every normal
             has length 1 within 0.001, no primitive carries tangents and no material has a normal map
             (Codex: no unused tangents)
  same       the palette is PP003's (Codex: "keep your palette"): the palette image and the bark image equal
             PP003's in every pixel as sRGB bytes, and the two materials' factors and extensions equal PP003's.
             The trunk is PP003's as well (positions, normals, texture coordinates and triangles as stored)
  trunk      one trunk on the ground pivot: the wood is one connected piece, and at every height from 0.05 to
             1.00 m the cut through it is one closed loop whose middle lies within 0.03 m of the pivot's axis
  collider   no wood vertex lies further than 0.32 m from the axis (the camp's tree collider), and at 0.35,
             0.45 and 0.55 m the trunk's mean radius is 0.17 to 0.24 m
  shells     the crown is closed pieces: 45 to 70 of them, as many as the builder records (fans, liners and the
             sleeve), every edge of every piece shared by exactly two triangles, every piece facing outwards
  colours    the textures hold the documented colours as sRGB bytes: palette ends 0B2627 and BCD698 within 3 of
             255, bark mean 50341F within 6, every palette texel equal to the builder's record within 1
  no_side    no fixed side key is baked into the paint (Codex). A crown triangle's light is its palette column,
             0 to 1. Over the upward faces the light is taken as a function of where the face stands round the
             trunk, and over the sloping faces as a function of the direction the face looks in; the first
             harmonic of each (a lit side and a dark side opposite it) has an amplitude of at most 0.03. PP003,
             which has a painted key, is measured the same way and reported
  occlusion  local occlusion and a dark interior (Codex): upward faces are at least 0.15 lighter than downward
             ones, and upward faces in the outer quarter of the crown's radius at their height are at least
             0.15 lighter than those in its inner half. Soft: at most 0.5 % of inner edges carry a step over
             0.30, and at most 5 % of the area is lighter than 0.95
  top_down   top-to-bottom variation (Codex): the upward faces of the crown's top third are at least 0.05
             lighter than those of its bottom third
  tuft       a small pointed terminal tuft, lifted in the paint: the crown's greatest radius about its own
             middle is at most 0.06 m from 2.90 m up and 0.12 to 0.22 m at the tuft's rim (2.66 to 2.76 m), it
             does not shrink by more than 0.01 m from one 0.04 m band to the next one down between 2.94 and
             2.70 m, and the upward faces above 2.62 m are at least 0.08 lighter than the other upward faces
  slim_ends  a few slimmer light ends (Codex): 4 to 10 closed pieces below 2.60 m do not reach the trunk (their
             nearest point lies more than 0.15 m from the axis; every other fan starts inside the trunk), as
             many as the builder records; each is at most 0.26 m across and at most 0.70 times as wide as the
             median of the other fans below 2.60 m, and their upward faces are at least 0.08 lighter than the
             other fans' upward faces
  fingers    separate tips with distinct gaps, tapered and rounded, of unequal length and not evenly spaced
             (Codex at aba0d66). Every broad fan (a closed piece below 2.60 m that reaches the trunk) is drawn
             in its end's own frame at 2.5 mm a pixel: across is level and square to the fan's direction round
             the trunk, along runs from the middle of the band 0.25 to 0.30 m in from its farthest point in plan
             to the middle of its last 0.05 m. Every pixel column's reach is read. A tip is a peak of that reach
             at least 0.02 m over the lowest point between it and the next higher peak (its notch). A tip's
             roundness is its width 0.0075 m below its peak over its width 0.02 m below. Ruled: the median fan
             has at least two tips, at least 75 % of the tips have a roundness of 0.80 or less, at least half
             of the neighbouring tips differ in reach by 0.02 m or more, the median spacing variation (the
             standard deviation of the distances from tip to tip over their mean, on fans of three tips or more)
             is at least 0.09, and the median notch is at least 0.03 m. A fan with no point in that band (one
             shorter than about 0.30 m) has no end to measure and counts as a fan without tips. PB001 is
             measured and reported
  no_rings   no rigid rings (Codex). The crown is cut into 12 sectors of 30 degrees and bands 0.05 m deep; in
             each sector the greatest foliage radius by height is the sector's outline. A straight line is
             taken out of every outline, and the outlines are compared pair by pair. On a tree of rigid rings
             they rise and fall together: PP001's mean correlation is reported. PB002's must be at most 0.60
             times PP001's
  all_sides  it reads from all sides (Codex). In the native projection (orthographic, 39.8 degrees down, along
             Godot -Z, an ID render at 225 px per metre) the tree is turned to 0, 90, 180 and 270 degrees and to
             the four test yaws (0.52, 2.77, 1.10 and -0.67 rad). At every yaw the crown's crest lies 245 to
             262 px up at 112.5 px per metre, the crown is 1.85 to 2.20 m wide, its area is within 6 % of the
             mean over the eight, at most 4.0 % of its shape is narrower than 10 cm (the share a disc of 10 cm
             takes off the outline), and it has at most 6 holes of 8 px or more. The PP002, PP003 and PB001
             checks allowed 3.0 %. Codex asked at aba0d66 for separate tapered tips; they are 4 to 6 cm wide
             near their ends, and every one on the outline counts. PB001 measured 1.5 to 2.1 %, the comb study
             1.7 to 2.9 %
  envelope   at yaw 0 in that render: some wood shows (at least 0.3 % of the tree's pixels), and the crown's
             lowest pixel lies 10 to 45 px below the pivot's pixel: the lowest boughs hang in front of the foot

Limits set after the build was measured, so they guard a later build and are not a standard the look was derived
from: no_side (0.03), occlusion (the outer lead of 0.15 and the two soft limits), top_down, tuft, slim_ends (the
widths and the leads), fingers (all five limits, measured on PB002 and set so that the comb study's build fails
three of them), no_rings (the factor 0.60), all_sides (6 % and the 10 cm fringe's 4.0 %), envelope. Budget,
height, spread, the pivot, the axes, no tangents and the palette are Codex's, given before the tree was built;
the 0.32 m collider and the limits of trunk, shells and colours are those of the PP002 and PP003 checks.

Reported and not ruled on: the lowest foliage (PB002's lowest boughs hang at about 0.56 m; a framing pine was not
asked to let a figure pass under it, and Codex handles local fit and any cutaway), the lowest foliage by quarter
of the plan, a figure of 1.35 m and of 1.40 m stood 0.579 m from the axis at 72 places, the light by sector, the
crown's radius by band near the top, the pieces' widths, and every yaw's measures.

The ID render: Cycles, emission only (wood red, crown green, background black), 1 sample per pixel, 225 px per
metre, orthographic.
"""
import bpy, sys, os, json, math, hashlib, struct
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, REP, INFO, REF, RING, PB1 = argv[0], argv[1], argv[2], argv[3], argv[4], argv[5]
STEM = "PB002"
COLLIDER, FIG_D, FIG_H, HEAD_R, BODY_R = 0.32, 0.579, 1.35, 0.27, 0.259
THIN_MAX = 0.04
TEST_YAWS = (0.52, 2.77, 1.10, -0.67)
rules = {}
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()


def rule(name, ok, **detail):
    rules[name] = {"pass": bool(ok), "detail": detail}


def r3(v):
    return round(float(v), 3)


def finish():
    res = "PASS" if all(r["pass"] for r in rules.values()) else "FAIL"
    json.dump({"glb": os.path.basename(GLB), "sha256": sha(GLB),
               "palette_compared_with": os.path.basename(REF), "palette_compared_with_sha256": sha(REF),
               "rings_compared_with": os.path.basename(RING), "rings_compared_with_sha256": sha(RING),
               "fingers_compared_with": os.path.basename(PB1), "fingers_compared_with_sha256": sha(PB1),
               "result": res, "rules": rules, "reported": report}, open(REP, "w"), indent=1)
    print("CHECK_%s" % STEM, res, {k: v["pass"] for k, v in rules.items()})
    sys.exit(0 if res == "PASS" else 1)


def read_glb(path):
    """the file's JSON and its binary chunk"""
    raw = open(path, "rb").read()
    jlen = struct.unpack("<I", raw[12:16])[0]
    b0 = 20 + jlen
    blen = struct.unpack("<I", raw[b0:b0 + 4])[0]
    return json.loads(raw[20:b0]), raw[b0 + 8:b0 + 8 + blen]


def accessor(gj, blob, i):
    a = gj["accessors"][i]
    bv = gj["bufferViews"][a["bufferView"]]
    n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    dt = np.dtype({5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]])
    assert bv.get("byteStride") in (None, n * dt.itemsize), "interleaved buffer view"
    return np.frombuffer(blob, dtype=dt, count=a["count"] * n, offset=bv.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(a["count"], n)


def stored(gj, blob, node_name):
    """a mesh node's arrays as the file stores them: attribute name -> array, and "indices"; primitives joined"""
    node = next(n for n in gj["nodes"] if n.get("name") == node_name)
    out, base = {}, 0
    for prim in gj["meshes"][node["mesh"]]["primitives"]:
        for k, i in prim["attributes"].items():
            out.setdefault(k, []).append(accessor(gj, blob, i))
        out.setdefault("indices", []).append(accessor(gj, blob, prim["indices"]).astype(np.int64) + base)
        base += gj["accessors"][prim["attributes"]["POSITION"]]["count"]
    return {k: np.concatenate(v) for k, v in out.items()}


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    return list(bpy.data.objects)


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


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float)


def image_bytes(mat_name):
    m = next(m for m in bpy.data.materials if m.name.split(".")[0] == mat_name)
    img = next(n.image for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image)
    w, h = img.size
    return np.round(np.array(img.pixels[:]).reshape(h, w, 4)[:, :, :3] * 255), img.colorspace_settings.name


hx = lambda c: "%02X%02X%02X" % tuple(int(round(v)) for v in c)


def clear_measures(cv, cvi, fig_h):
    """the foliage against a figure stood at 72 places, and its lowest height over the ring the figure stands on"""
    pts = np.vstack([cv, cv[cvi].mean(1)])
    deep = []
    for k in range(72):
        a = math.radians(5.0 * k)
        cx, cy = FIG_D * math.cos(a), FIG_D * math.sin(a)
        d = np.hypot(pts[:, 0] - cx, pts[:, 1] - cy)
        body = np.where(pts[:, 2] <= fig_h - HEAD_R, np.minimum(BODY_R - d, (fig_h - HEAD_R) - pts[:, 2] + HEAD_R), -1.0)
        hd = HEAD_R - np.sqrt(d * d + (pts[:, 2] - (fig_h - HEAD_R)) ** 2)
        deep.append(float(max(body.max(), hd.max(), 0.0)))
    pr = np.hypot(pts[:, 0], pts[:, 1])
    ring = (pr >= FIG_D - BODY_R) & (pr <= FIG_D + BODY_R)
    paz = (np.degrees(np.arctan2(pts[:, 1], pts[:, 0])) % 360 // 15).astype(int)
    ring_low = [float(pts[ring & (paz == k), 2].min()) if (ring & (paz == k)).any() else None for k in range(24)]
    return np.array(deep), ring_low


def figure_report(deep):
    return {"deepest_m": r3(deep.max()), "places_with_any": int((deep > 0.0).sum()), "places_with_more_than_0_04_m": int((deep > 0.04).sum()),
            "places_clear": int((deep <= 0.0).sum()), "median_depth_m": r3(np.median(deep))}


def ring_report(ring_low):
    vals = [v for v in ring_low if v is not None]
    if not vals:                                   # no foliage over the ring at all
        return {"ring_m": [r3(FIG_D - BODY_R), r3(FIG_D + BODY_R)], "least": None, "median": None, "greatest": None,
                "by_sector_of_15_deg": [None] * len(ring_low)}
    return {"ring_m": [r3(FIG_D - BODY_R), r3(FIG_D + BODY_R)], "least": r3(min(vals)), "median": r3(np.median(vals)),
            "greatest": r3(max(vals)), "by_sector_of_15_deg": [None if v is None else r3(v) for v in ring_low]}


def quarters_low(cv):
    return {name: r3(cv[sel, 2].min()) if sel.any() else None for name, sel in (
        ("front_left", (cv[:, 0] < 0) & (cv[:, 1] < 0)), ("front_right", (cv[:, 0] >= 0) & (cv[:, 1] < 0)),
        ("back_left", (cv[:, 0] < 0) & (cv[:, 1] >= 0)), ("back_right", (cv[:, 0] >= 0) & (cv[:, 1] >= 0)))}


BANDS = (0.60, 0.90, 1.20, 1.50, 1.80, 2.10, 2.40, 2.70)


def band_widths(cv):
    """the crown's extent along x in bands 0.15 m deep about the heights of BANDS"""
    out = {}
    for z in BANDS:
        sel = np.abs(cv[:, 2] - z) <= 0.075
        out["%.2f" % z] = r3(cv[sel, 0].max() - cv[sel, 0].min()) if sel.any() else 0.0
    return out


def material_response(gj):
    """bark and foliage materials without their names and texture slots: factors and extensions"""
    out = {}
    for m in gj["materials"]:
        role = "bark" if m["name"].endswith("_bark") else "foliage" if m["name"].endswith("_foliage") else m["name"]
        q = json.loads(json.dumps(m))
        q.pop("name", None)
        for tex in ("baseColorTexture", "metallicRoughnessTexture"):
            q.get("pbrMetallicRoughness", {}).pop(tex, None)
        out[role] = q
    return out


def light_measures(cv, cvi, cuv, pal_w):
    """the authored light of a crown: per triangle value, and how it lies round the tree"""
    val = np.clip((cuv[:, :, 0].mean(1) * pal_w - 0.5) / (pal_w - 1), 0.0, 1.0)
    nrm = np.cross(cv[cvi[:, 1]] - cv[cvi[:, 0]], cv[cvi[:, 2]] - cv[cvi[:, 0]])
    area = np.linalg.norm(nrm, axis=1) / 2.0
    nz = nrm[:, 2] / np.maximum(2.0 * area, 1e-12)
    mid = cv[cvi].mean(1)
    up, down = nz > 0.2, nz < -0.2
    wmean = lambda sel: float((val[sel] * area[sel]).sum() / max(area[sel].sum(), 1e-12))

    def harmonic(az, sel):
        """amplitude and direction (degrees) of the first harmonic of the light over an angle"""
        w, v, a = area[sel], val[sel], az[sel]
        m = (w * v).sum() / w.sum()
        c, s = 2 * (w * (v - m) * np.cos(a)).sum() / w.sum(), 2 * (w * (v - m) * np.sin(a)).sum() / w.sum()
        return float(math.hypot(c, s)), float(math.degrees(math.atan2(s, c)) % 360)

    paz = np.arctan2(mid[:, 1], mid[:, 0])
    naz = np.arctan2(nrm[:, 1], nrm[:, 0])
    slope = (nz > 0.2) & (nz < 0.9)
    hp, hn = harmonic(paz, up), harmonic(naz, slope)
    sect = (np.degrees(paz) % 360 // 30).astype(int)
    by_sector = [r3(wmean(up & (sect == k))) for k in range(12)]
    return {"val": val, "area": area, "nz": nz, "mid": mid, "up": up, "down": down, "wmean": wmean,
            "summary": {"by_place_round_the_trunk": {"amplitude": r3(hp[0]), "lightest_towards_deg": round(hp[1], 1)},
                        "by_direction_a_face_looks_in": {"amplitude": r3(hn[0]), "lightest_towards_deg": round(hn[1], 1)},
                        "upward_faces_by_sector_of_30_deg": by_sector,
                        "sector_spread": r3(max(by_sector) - min(by_sector))}}


def ring_measure(cv):
    """how alike the crown's outline is all round: mean correlation of the sectors' outlines, a line taken out"""
    r = np.hypot(cv[:, 0], cv[:, 1])
    z0, z1 = float(cv[:, 2].min()) + 0.05, float(cv[:, 2].max()) - 0.40
    nb = int((z1 - z0) / 0.05)
    band = np.floor((cv[:, 2] - z0) / 0.05).astype(int)
    sect = (np.degrees(np.arctan2(cv[:, 1], cv[:, 0])) % 360 // 30).astype(int)
    prof = np.full((12, nb), np.nan)
    for k in range(12):
        for i in range(nb):
            sel = (sect == k) & (band == i)
            if sel.any():
                prof[k, i] = r[sel].max()
    zc = z0 + 0.05 * (np.arange(nb) + 0.5)
    res = np.full_like(prof, np.nan)
    for k in range(12):
        ok = ~np.isnan(prof[k])
        if ok.sum() >= 6:
            res[k, ok] = prof[k, ok] - np.polyval(np.polyfit(zc[ok], prof[k, ok], 1), zc[ok])
    cors = []
    for a in range(12):
        for b in range(a + 1, 12):
            ok = ~np.isnan(res[a]) & ~np.isnan(res[b])
            if ok.sum() >= 6 and res[a, ok].std() > 1e-9 and res[b, ok].std() > 1e-9:
                cors.append(float(np.corrcoef(res[a, ok], res[b, ok])[0, 1]))
    return {"mean_correlation": r3(np.mean(cors)), "least": r3(min(cors)), "greatest": r3(max(cors)), "pairs": len(cors),
            "bands": nb, "from_m": r3(z0), "to_m": r3(z1), "mean_residual_m": r3(np.nanmean(np.abs(res)))}


report = {}
# ---------------------------------------------------------------- PP003: the palette, the bark and the trunk kept
rgj, rblob = read_glb(REF)
load(REF)
rmesh = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
rcv, rcvi, rcuv = arrays(rmesh["ENV005_Pine_PP003_Crown"])
rpal, _ = image_bytes("pine_pp003_foliage")
rbark, _ = image_bytes("pine_pp003_bark")
rtri = int(sum(len(p.vertices) - 2 for o in rmesh.values() for p in o.data.polygons))
rlight = light_measures(rcv, rcvi, rcuv, rpal.shape[1])["summary"]
rring = ring_measure(rcv)
# ---------------------------------------------------------------- PP001: the rings
load(RING)
pmesh = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
pcv, pcvi, _ = arrays(pmesh["ENV005_Pine_PP001_Crown"])
pring = ring_measure(pcv)
ptri = int(sum(len(p.vertices) - 2 for o in pmesh.values() for p in o.data.polygons))
plow = float(pcv[:, 2].min())

# ---------------------------------------------------------------- PB001: the delivered tree, for the fingers' comparison
load(PB1)
b1mesh = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
b1cv, b1cvi, _ = arrays(b1mesh["ENV005_Pine_PB001_Crown"])
b1cp = pieces(weld(b1cv)[b1cvi])
# ---------------------------------------------------------------- PB002
gj, blob = read_glb(GLB)
extras = {k: len(gj[k]) for k in ("cameras", "skins", "animations") if gj.get(k)}
if gj.get("extensions", {}).get("KHR_lights_punctual"):
    extras["lights"] = len(gj["extensions"]["KHR_lights_punctual"].get("lights", []))
objs = load(GLB)
sc = bpy.context.scene
roots = [o for o in objs if o.parent is None]
meshes = {o.name: o for o in objs if o.type == "MESH"}
trunk = meshes.get("ENV005_Pine_%s_Trunk" % STEM)
crown = meshes.get("ENV005_Pine_%s_Crown" % STEM)
mats = {n: [s.material.name.split(".")[0] for s in o.material_slots] for n, o in meshes.items()}
BARK_MAT, FOL_MAT = "pine_pb002_bark", "pine_pb002_foliage"
ident = all(max(abs(o.matrix_world[i][j] - (i == j)) for i in range(4) for j in range(4)) < 1e-6 for o in objs)
alpha = {m["name"]: m.get("alphaMode", "OPAQUE") for m in gj.get("materials", [])}
ok_parts = (len(roots) == 1 and roots[0].name == "ENV005_Pine_%s" % STEM and len(meshes) == 2 and len(objs) == 3
            and trunk is not None and crown is not None and mats.get(trunk.name if trunk else "") == [BARK_MAT]
            and mats.get(crown.name if crown else "") == [FOL_MAT] and ident and not extras
            and sorted(alpha) == [BARK_MAT, FOL_MAT] and all(v == "OPAQUE" for v in alpha.values()))
rule("parts", ok_parts, roots=[o.name for o in roots], meshes=mats, objects=len(objs), identity_transforms=ident,
     alpha_modes=alpha, cameras_lights_skins_animations=extras)
if not ok_parts:
    finish()
tri = {n: int(sum(len(p.vertices) - 2 for p in o.data.polygons)) for n, o in meshes.items()}
rule("budget", 25000 <= sum(tri.values()) <= 40000, triangles=tri, total=sum(tri.values()), limits=[25000, 40000],
     pp003_total=rtri, pp001_total=ptri)

# axes and vectors, from the file as stored
moved = [n.get("name", "?") for n in gj["nodes"] if any(k in n for k in ("rotation", "scale", "translation", "matrix"))]
st = {n: stored(gj, blob, "ENV005_Pine_%s_%s" % (STEM, n)) for n in ("Trunk", "Crown")}
ally = np.concatenate([st[n]["POSITION"][:, 1] for n in st])
tpos, tidx = st["Trunk"]["POSITION"].astype(float), st["Trunk"]["indices"].reshape(-1, 3)
gcut = []
for t in tidx:                       # the wood's cut a millimetre above the ground plane (glTF y = 0.001)
    for a, b in ((0, 1), (1, 2), (2, 0)):
        pa, pb = tpos[t[a]], tpos[t[b]]
        if (pa[1] - 0.001) * (pb[1] - 0.001) < 0:
            q = pa + (0.001 - pa[1]) / (pb[1] - pa[1]) * (pb - pa)
            gcut.append((q[0], q[2]))
gcut = np.array(gcut) if gcut else np.zeros((0, 2))
gaz = np.degrees(np.arctan2(gcut[:, 1], gcut[:, 0])) % 360 if len(gcut) else np.zeros(0)
sectors_with_wood = int(len(set((gaz // 30).astype(int).tolist())))
rule("axes", not moved and 2.90 <= ally.max() <= 3.00 and -0.08 <= ally.min() <= -0.03 and sectors_with_wood == 12,
     nodes_with_a_transform=moved, greatest_y_m=r3(ally.max()), least_y_m=r3(ally.min()),
     sectors_of_30_deg_with_wood_round_the_origin_at_the_ground=sectors_with_wood,
     least_and_greatest_wood_radius_at_the_ground_m=[r3(np.hypot(gcut[:, 0], gcut[:, 1]).min()), r3(np.hypot(gcut[:, 0], gcut[:, 1]).max())] if len(gcut) else None)

vec = {}
vec_ok = True
for n, a in st.items():
    nl = np.linalg.norm(a["NORMAL"].astype(float), axis=1)
    q = {"vertices": int(len(a["POSITION"])), "positions_finite": bool(np.isfinite(a["POSITION"]).all()),
         "normals_finite": bool(np.isfinite(a["NORMAL"]).all()), "texture_coordinates_finite": bool(np.isfinite(a["TEXCOORD_0"]).all()),
         "normals_off_unit_length": int((np.abs(nl - 1.0) > 1e-3).sum()), "has_tangents": "TANGENT" in a}
    vec[n] = q
    vec_ok = vec_ok and (q["positions_finite"] and q["normals_finite"] and q["texture_coordinates_finite"]
                         and q["normals_off_unit_length"] == 0 and not q["has_tangents"])
vec["materials_with_a_normal_map"] = [m["name"] for m in gj.get("materials", []) if "normalTexture" in m]
rule("vectors", vec_ok and not vec["materials_with_a_normal_map"], **vec)

# same: the palette kept, and the trunk
rst = {n: stored(rgj, rblob, "ENV005_Pine_PP003_%s" % n) for n in ("Trunk", "Crown")}
same = {}
for k in ("POSITION", "NORMAL", "TEXCOORD_0", "indices"):
    a, b = st["Trunk"][k], rst["Trunk"][k]
    same["trunk_" + k.lower() + "_greatest_difference"] = float(np.abs(a.astype(float) - b.astype(float)).max()) if a.shape == b.shape else None
pal, pal_cs = image_bytes(FOL_MAT)
bark, bark_cs = image_bytes(BARK_MAT)
same["palette_px_that_differ"] = int((pal != rpal).any(2).sum()) if pal.shape == rpal.shape else None
same["bark_px_that_differ"] = int((bark != rbark).any(2).sum()) if bark.shape == rbark.shape else None
mr, rmr = material_response(gj), material_response(rgj)
same["materials_equal"] = mr == rmr
same["materials"] = mr
same_ok = (all(same["trunk_" + k + "_greatest_difference"] is not None and same["trunk_" + k + "_greatest_difference"] <= 1e-6
               for k in ("position", "normal", "texcoord_0", "indices"))
           and same["palette_px_that_differ"] == 0 and same["bark_px_that_differ"] == 0 and same["materials_equal"])
rule("same", same_ok, **same)

tv, tvi, tuv = arrays(trunk)
cv, cvi, cuv = arrays(crown)
mn, mx = np.minimum(tv.min(0), cv.min(0)), np.maximum(tv.max(0), cv.max(0))
csize = cv.max(0) - cv.min(0)
rule("size", 2.90 <= mx[2] <= 3.00 and 1.90 <= csize[0] <= 2.15 and 1.90 <= csize[1] <= 2.15 and -0.08 <= tv[:, 2].min() <= -0.03,
     top_m=r3(mx[2]), crown_across_m=[r3(csize[0]), r3(csize[1])], wood_lowest_m=r3(tv[:, 2].min()),
     bounds_min_m=[r3(v) for v in mn], bounds_max_m=[r3(v) for v in mx])

twv = weld(tv)[tvi]
tp = pieces(twv)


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
rule("collider", rad.max() <= COLLIDER and all(0.17 <= v <= 0.24 for v in knee.values()),
     greatest_wood_radius_m=r3(rad.max()), collider_radius_m=COLLIDER, mean_radius_at_knee_m=knee)

# reported: what stands in a figure's way. Not ruled on.
low = float(cv[:, 2].min())
deep, ring_low = clear_measures(cv, cvi, FIG_H)
deep140, _ = clear_measures(cv, cvi, 1.40)
report["lowest_foliage_m"] = {"pb002": r3(low), "pp001": r3(plow), "pp003": r3(rcv[:, 2].min())}
report["lowest_foliage_m_by_quarter_of_plan"] = quarters_low(cv)
report["lowest_foliage_over_the_figures_ring_m"] = ring_report(ring_low)
report["figure_stood_0_579_m_from_the_axis"] = {"of_1_35_m": figure_report(deep), "of_1_40_m": figure_report(deep140),
                                                "note": "not ruled on: a framing pine was not asked to let a figure pass under it"}
report["crown_extent_along_x_by_height_m"] = band_widths(cv)

# shells
cw = weld(cv)
cwv = cw[cvi]
cp = pieces(cwv)
ids = sorted(set(cp.tolist()))
edge_n = {}
for t in cwv:
    for a, b in ((0, 1), (1, 2), (2, 0)):
        k = (min(t[a], t[b]), max(t[a], t[b]))
        edge_n[k] = edge_n.get(k, 0) + 1
bad_edges = sum(1 for n in edge_n.values() if n != 2)
six = np.einsum("ij,ij->i", cv[cvi[:, 0]], np.cross(cv[cvi[:, 1]], cv[cvi[:, 2]])) / 6.0
vol = {pid: float(six[cp == pid].sum()) for pid in ids}
inward = sum(1 for v in vol.values() if v <= 0)
sizes = sorted((int((cp == pid).sum()) for pid in ids), reverse=True)
info = json.load(open(INFO))
recorded = int(info["fan_count"]) + len(info["liners"]) + 1
rule("shells", 45 <= len(ids) <= 70 and len(ids) == recorded and bad_edges == 0 and inward == 0, pieces=len(ids),
     pieces_recorded_by_the_builder=recorded, edges=len(edge_n),
     edges_not_shared_by_two_triangles=bad_edges, pieces_facing_inwards=inward,
     triangles_largest_and_smallest_piece=[sizes[0], sizes[-1]], crown_volume_m3=r3(sum(vol.values())))

# colours: the embedded images, as sRGB bytes
PAL_W = pal.shape[1]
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
rec = np.array([[hexc(h) for h in row] for row in info["palette_rows_hex"]])
worst = float(np.abs(rec - pal).max()) if rec.shape == pal.shape else 999.0
grid = bark[::8, ::8].reshape(-1, 3).mean(0)
gd = float(np.abs(grid - hexc(info["bark_mean_hex_8px_grid"])).max())
col.update(build_info=os.path.basename(INFO), palette_worst_difference_from_record=worst,
           bark_mean_8px_grid=hx(grid), bark_mean_difference_from_record=round(gd, 2))
rule("colours", col_ok and worst <= 1.0 and gd <= 1.0, **col)

# the authored light
LM = light_measures(cv, cvi, cuv, PAL_W)
val, area, nz, cmid, up, down, wmean = LM["val"], LM["area"], LM["nz"], LM["mid"], LM["up"], LM["down"], LM["wmean"]
ls = LM["summary"]
rule("no_side", ls["by_place_round_the_trunk"]["amplitude"] <= 0.03 and ls["by_direction_a_face_looks_in"]["amplitude"] <= 0.03,
     limit=0.03, pb002=ls, pp003_with_its_painted_key=rlight)

# occlusion: the crown's radius by height, then inner and outer faces
zb = np.floor(cmid[:, 2] / 0.10).astype(int)
vzb = np.floor(cv[:, 2] / 0.10).astype(int)
vr = np.hypot(cv[:, 0], cv[:, 1])
Rz = {int(b): float(np.percentile(vr[vzb == b], 97)) for b in set(vzb.tolist())}
rel = np.hypot(cmid[:, 0], cmid[:, 1]) / np.array([max(Rz.get(int(b), 1e-9), 1e-9) for b in zb])
inner, outer = up & (rel < 0.5), up & (rel >= 0.75)
first, big, shared = {}, 0, 0
for t in range(len(cwv)):             # neighbours inside a piece: triangles that share a welded edge
    for a, b in ((0, 1), (1, 2), (2, 0)):
        k = (min(cwv[t, a], cwv[t, b]), max(cwv[t, a], cwv[t, b]))
        if k in first:
            shared += 1
            big += abs(val[t] - val[first[k]]) > 0.30
        else:
            first[k] = t
oc = {"upward_faces": r3(wmean(up)), "downward_faces": r3(wmean(down)), "upward_less_downward": r3(wmean(up) - wmean(down)),
      "upward_faces_in_the_outer_quarter_of_the_radius": r3(wmean(outer)), "upward_faces_in_the_inner_half_of_the_radius": r3(wmean(inner)),
      "outer_less_inner": r3(wmean(outer) - wmean(inner)),
      "area_share_lighter_than_0_95": r3(area[val > 0.95].sum() / area.sum()), "area_share_lighter_than_0_85": r3(area[val > 0.85].sum() / area.sum()),
      "area_share_darker_than_0_10": r3(area[val < 0.10].sum() / area.sum()),
      "edges_compared": int(shared), "edges_with_step_over_0_30": int(big), "share_of_edges_with_step_over_0_30": round(float(big / max(shared, 1)), 5)}
rule("occlusion", oc["upward_less_downward"] >= 0.15 and oc["outer_less_inner"] >= 0.15 and oc["area_share_lighter_than_0_95"] <= 0.05
     and big / max(shared, 1) <= 0.005, **oc)

# top to bottom
c_lo, c_hi = float(cv[:, 2].min()), float(cv[:, 2].max())
third = lambda a, b: wmean(up & (cmid[:, 2] >= c_lo + a * (c_hi - c_lo)) & (cmid[:, 2] < c_lo + b * (c_hi - c_lo) + 1e-9))
td = {"crown_from_to_m": [r3(c_lo), r3(c_hi)], "upward_faces_bottom_third": r3(third(0, 1 / 3)), "upward_faces_middle_third": r3(third(1 / 3, 2 / 3)),
      "upward_faces_top_third": r3(third(2 / 3, 1.0))}
td["top_less_bottom"] = r3(td["upward_faces_top_third"] - td["upward_faces_bottom_third"])
td["upward_faces_by_half_metre"] = {"%.1f to %.1f" % (a, a + 0.5): r3(wmean(up & (cmid[:, 2] >= a) & (cmid[:, 2] < a + 0.5)))
                                    for a in (0.5, 1.0, 1.5, 2.0, 2.5)}
rule("top_down", td["top_less_bottom"] >= 0.05, limit=0.05, **td)

# tuft
bands_top = {}
for i in range(13):
    z1 = 2.94 - 0.04 * i
    sel = (cv[:, 2] <= z1 + 0.04) & (cv[:, 2] > z1) if i else cv[:, 2] > 2.90
    key = "above 2.90" if i == 0 else "%.2f to %.2f" % (z1, z1 + 0.04)
    if sel.any():
        c = cv[sel, :2].mean(0)
        bands_top[key] = r3(np.hypot(cv[sel, 0] - c[0], cv[sel, 1] - c[1]).max())
    else:
        bands_top[key] = 0.0
seq = [bands_top[k] for k in list(bands_top)[:7]]            # from the point down to 2.70 m
rim_sel = (cv[:, 2] >= 2.66) & (cv[:, 2] <= 2.76)
if rim_sel.any():
    rc = cv[rim_sel, :2].mean(0)
    rim_r = float(np.hypot(cv[rim_sel, 0] - rc[0], cv[rim_sel, 1] - rc[1]).max())
else:
    rim_r = 0.0                       # no foliage at the rim's height: the rule fails
tuft_up, rest_up = up & (cmid[:, 2] > 2.62), up & (cmid[:, 2] <= 2.62)
tf = {"greatest_radius_about_the_bands_middle_m": bands_top, "radius_from_2_90_m_up_m": seq[0], "rim_radius_2_66_to_2_76_m": r3(rim_r),
      "greatest_shrink_between_bands_downwards_m": r3(max([a - b for a, b in zip(seq[:-1], seq[1:])] + [0.0])),
      "upward_faces_above_2_62_m": r3(wmean(tuft_up)), "upward_faces_below": r3(wmean(rest_up)),
      "tuft_less_rest": r3(wmean(tuft_up) - wmean(rest_up))}
rule("tuft", seq[0] <= 0.06 and 0.12 <= rim_r <= 0.22 and tf["greatest_shrink_between_bands_downwards_m"] <= 0.01
     and tf["tuft_less_rest"] >= 0.08, **tf)

# slim ends: every closed piece's width across its own direction from the trunk
tri_piece = cp
pw = []
for pid in ids:
    sel = tri_piece == pid
    pts = cv[np.unique(cvi[sel])]
    c = pts[:, :2].mean(0)
    rc_ = float(np.hypot(*c))
    if rc_ < 0.08:                    # a liner or the sleeve: it stands round the axis
        continue
    d = c / rc_
    across = pts[:, 0] * -d[1] + pts[:, 1] * d[0]
    a_up = sel & up
    pw.append({"across_m": float(across.max() - across.min()), "top_m": float(pts[:, 2].max()),
               "nearest_m": float(np.hypot(pts[:, 0], pts[:, 1]).min()),
               "light": float((val[a_up] * area[a_up]).sum() / max(area[a_up].sum(), 1e-12)), "triangles": int(sel.sum())})
low_fans = [q for q in pw if q["top_m"] < 2.60]
slim = [q for q in low_fans if q["nearest_m"] > 0.15]
broad = [q for q in low_fans if q["nearest_m"] <= 0.15]
med = float(np.median([q["across_m"] for q in broad])) if broad else 0.0
sl = {"slim_pieces": len(slim), "recorded_by_the_builder": int(info["slim_ends"]),
      "slim_across_m": sorted(r3(q["across_m"]) for q in slim), "slim_nearest_point_from_axis_m": sorted(r3(q["nearest_m"]) for q in slim),
      "other_fans_median_across_m": r3(med), "other_fans_greatest_nearest_point_m": r3(max(q["nearest_m"] for q in broad)) if broad else None,
      "widest_slim_over_median": r3(max(q["across_m"] for q in slim) / med) if slim and med > 0 else None,
      "slim_light": r3(np.mean([q["light"] for q in slim])) if slim else None,
      "other_fans_light": r3(np.mean([q["light"] for q in broad])) if broad else None,
      "fans_below_2_60_m": len(low_fans), "fans_above": len(pw) - len(low_fans)}
sl["slim_less_others"] = r3(sl["slim_light"] - sl["other_fans_light"]) if slim and broad else None
rule("slim_ends", 4 <= len(slim) <= 10 and len(slim) == sl["recorded_by_the_builder"]
     and all(q["across_m"] <= 0.26 for q in slim) and sl["widest_slim_over_median"] is not None and sl["widest_slim_over_median"] <= 0.70
     and sl["slim_less_others"] is not None and sl["slim_less_others"] >= 0.08, **sl)

# fingers (Codex at aba0d66): separate tips with distinct gaps, tapered and rounded, of unequal length, not spaced
# evenly. Each broad fan (a piece below 2.60 m that reaches the trunk) is seen in its end's own frame: across is
# level and square to the fan's direction round the trunk; along is from the middle of the band 0.25 to 0.30 m in
# from its farthest point (in plan) to the middle of its last 0.05 m, square to across. The fan's triangles within
# 0.40 m of its greatest reach are drawn at FIN_PX a pixel, and every pixel column's reach is read.
FIN_PX, FIN_PROM = 0.0025, 0.02


def end_frame(pts):
    rho = np.hypot(pts[:, 0], pts[:, 1])
    far = pts[rho > rho.max() - 0.30]
    th0 = math.atan2(far[:, 1].mean(), far[:, 0].mean())
    acr = np.array([-math.sin(th0), math.cos(th0), 0.0])
    band = pts[(rho > rho.max() - 0.30) & (rho < rho.max() - 0.25)].mean(0)
    u = pts[rho > rho.max() - 0.05].mean(0) - band
    u -= acr * (u @ acr)
    return band, u / np.linalg.norm(u), acr


def end_profile(v, t):
    """a fan's reach along its end, pixel column by pixel column"""
    c, u, acr = end_frame(v[np.unique(t)])
    if not (np.isfinite(c).all() and np.isfinite(u).all()):
        return None                 # no point 0.25 to 0.30 m in from the farthest: no end to measure
    A, U = (v - c) @ acr, (v - c) @ u
    um = U[t].max()
    t = t[U[t].max(1) > um - 0.40]
    a0, u0 = A[t].min(), um - 0.40
    cols, rows = int(math.ceil((A[t].max() - a0) / FIN_PX)) + 2, int(math.ceil(0.40 / FIN_PX)) + 2
    img = np.zeros((rows, cols), dtype=bool)
    for tri in t:
        xa, ya = (A[tri] - a0) / FIN_PX, (U[tri] - u0) / FIN_PX
        c0, c1 = int(max(math.floor(xa.min()), 0)), int(min(math.ceil(xa.max()), cols - 1))
        r0, r1 = int(max(math.floor(ya.min()), 0)), int(min(math.ceil(ya.max()), rows - 1))
        den = (ya[1] - ya[2]) * (xa[0] - xa[2]) + (xa[2] - xa[1]) * (ya[0] - ya[2])
        if c1 < c0 or r1 < r0 or abs(den) < 1e-12:
            continue
        gx, gy = np.meshgrid(np.arange(c0, c1 + 1) + 0.5, np.arange(r0, r1 + 1) + 0.5)
        l1 = ((ya[1] - ya[2]) * (gx - xa[2]) + (xa[2] - xa[1]) * (gy - ya[2])) / den
        l2 = ((ya[2] - ya[0]) * (gx - xa[2]) + (xa[0] - xa[2]) * (gy - ya[2])) / den
        img[r0:r1 + 1, c0:c1 + 1] |= (l1 >= -1e-9) & (l2 >= -1e-9) & (1.0 - l1 - l2 >= -1e-9)
    filled = img.any(0)
    top = img.shape[0] - 1 - np.argmax(img[::-1], axis=0)
    return np.where(filled, u0 + (top + 0.5) * FIN_PX, -np.inf)


def tips(prof):
    """the peaks of a profile that stand FIN_PROM or more over the lowest point between them and the next higher
    peak (or the profile's end), with their widths 0.0075 and 0.02 m below the peak, within their own stretch"""
    n, out = len(prof), []
    for i in range(n):
        if prof[i] == -np.inf or (i > 0 and prof[i] < prof[i - 1]) or (i < n - 1 and prof[i] <= prof[i + 1]):
            continue
        stretch = []
        for step in (-1, 1):
            j, lo, lj = i, prof[i], i
            while 0 <= j + step < n and prof[j + step] <= prof[i]:
                j += step
                if prof[j] < lo:
                    lo, lj = prof[j], j
            stretch.append((lo, lj))
        if prof[i] - max(stretch[0][0], stretch[1][0]) < FIN_PROM:
            continue

        def width(d):
            a, b = i, i
            while a - 1 >= stretch[0][1] and prof[a - 1] >= prof[i] - d:
                a -= 1
            while b + 1 <= stretch[1][1] and prof[b + 1] >= prof[i] - d:
                b += 1
            return (b - a + 1) * FIN_PX
        out.append({"at": (i + 0.5) * FIN_PX, "reach": float(prof[i]), "notch": float(prof[i] - max(stretch[0][0], stretch[1][0])),
                    "near": width(0.0075), "below": width(0.02)})
    return out


def finger_measures(v, vi, piece_of):
    fans_ = []
    for pid in sorted(set(piece_of.tolist())):
        t = vi[piece_of == pid]
        pts = v[np.unique(t)]
        if np.hypot(*pts[:, :2].mean(0)) < 0.08 or pts[:, 2].max() >= 2.60 or np.hypot(pts[:, 0], pts[:, 1]).min() > 0.15:
            continue
        prof = end_profile(v, t)
        fans_.append([] if prof is None else sorted(tips(prof), key=lambda q: q["at"]))
    every = [q for f in fans_ for q in f]
    ratio = np.array([q["near"] / q["below"] for q in every])
    pairs = [abs(a["reach"] - b["reach"]) for f in fans_ for a, b in zip(f, f[1:])]
    cvs = [float(np.std(np.diff([q["at"] for q in f])) / np.mean(np.diff([q["at"] for q in f]))) for f in fans_ if len(f) >= 3]
    counts = [len(f) for f in fans_] or [0]
    return {"broad_fans": len(fans_), "tips": len(every), "tips_per_fan_least_median_most": [int(min(counts)), float(np.median(counts)), int(max(counts))],
            "fans_with_fewer_than_two_tips": int(sum(1 for c_ in counts if c_ < 2)),
            "tip_width_0_75_cm_below_median_m": r3(np.median([q["near"] for q in every])),
            "tip_width_2_cm_below_median_m": r3(np.median([q["below"] for q in every])),
            "roundness_median": r3(np.median(ratio)), "share_of_tips_rounder_than_0_80": r3((ratio <= 0.80).mean()),
            "notch_median_m": r3(np.median([q["notch"] for q in every])), "share_of_notches_under_3_cm": r3(np.mean([q["notch"] < 0.03 for q in every])),
            "neighbour_reach_difference_median_m": r3(np.median(pairs)), "share_of_neighbours_2_cm_apart_or_more": r3(np.mean(np.array(pairs) >= 0.02)),
            "spacing_variation_median": r3(np.median(cvs)), "fans_with_three_tips_or_more": len(cvs)}


fm = finger_measures(cv, cvi, cp)
fm1 = finger_measures(b1cv, b1cvi, b1cp)
rule("fingers", fm["tips_per_fan_least_median_most"][1] >= 2 and fm["share_of_tips_rounder_than_0_80"] >= 0.75
     and fm["share_of_neighbours_2_cm_apart_or_more"] >= 0.50 and fm["spacing_variation_median"] >= 0.09
     and fm["notch_median_m"] >= 0.03,
     pb002=fm, pb001=fm1, limits={"tips_per_fan_median": 2, "share_rounder_than_0_80": 0.75, "share_of_neighbours_2_cm_apart": 0.50,
                                  "spacing_variation_median": 0.09, "notch_median_m": 0.03})

# no rigid rings
ring = ring_measure(cv)
rule("no_rings", ring["mean_correlation"] <= 0.60 * pring["mean_correlation"], pb002=ring, pp001=pring, pp003=rring,
     limit_share_of_pp001=0.60, pb002_over_pp001=r3(ring["mean_correlation"] / max(pring["mean_correlation"], 1e-9)))

# ID renders in the native projection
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
piv_r, piv_c = H / 2 + MID_UP * PPM, W / 2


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


def silhouette(yaw, name):
    """the tree turned by yaw (radians about the up axis) in the native projection: its measures"""
    roots[0].rotation_mode = "XYZ"
    roots[0].rotation_euler = (0.0, 0.0, yaw)
    tmp = os.path.join(os.path.dirname(os.path.abspath(REP)), "_check_pb002_id.png")
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(tmp)
    px = np.array(img.pixels[:]).reshape(H, W, 4)[::-1]            # row 0 at the top
    bpy.data.images.remove(img)
    os.remove(tmp)
    wood, leaf = px[:, :, 0] > 0.5, px[:, :, 1] > 0.5
    lrows = np.nonzero(leaf.any(1))[0]
    lcols = np.nonzero(leaf.any(0))[0]
    outside = flood(~leaf)
    solid = ~outside                                   # the crown with its holes filled
    holes = ~leaf & ~outside
    lab, nh, hole_px = holes.copy(), 0, []
    while lab.any():                                   # holes: pieces of 8 px or more (4-connected)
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
    thin = round(float(1.0 - opened(solid, int(round(0.05 * PPM))).sum() / solid.sum()), 4)
    return {"yaw": name, "crown_crest_px": round((piv_r - int(lrows[0])) / K, 1),
            "crown_lowest_px": round((piv_r - (int(lrows[-1]) + 1)) / K, 1),
            "crown_width_m": r3((int(lcols[-1]) - int(lcols[0]) + 1) / PPM), "crown_area_m2": r3(solid.sum() / PPM ** 2),
            "wood_share_of_tree_px": round(float(wood.sum() / max((wood | leaf).sum(), 1)), 4),
            "share_of_silhouette_narrower_than_10_cm": thin, "holes_of_8_px_or_more": nh,
            "hole_sizes_px": sorted(hole_px, reverse=True)[:8]}


yaws = [(math.radians(a), "%d deg" % a) for a in (0, 90, 180, 270)] + [(y, "%.2f rad" % y) for y in TEST_YAWS]
sil = [silhouette(y, n) for y, n in yaws]
roots[0].rotation_euler = (0.0, 0.0, 0.0)
mean_area = float(np.mean([q["crown_area_m2"] for q in sil]))
worst_area = max(abs(q["crown_area_m2"] / mean_area - 1.0) for q in sil)
rule("all_sides", all(245 <= q["crown_crest_px"] <= 262 and 1.85 <= q["crown_width_m"] <= 2.20
                      and q["share_of_silhouette_narrower_than_10_cm"] <= THIN_MAX and q["holes_of_8_px_or_more"] <= 6 for q in sil)
     and worst_area <= 0.06,
     projection="orthographic, 39.8 degrees down, along Godot -Z; px at 112.5 px per metre, above the pivot",
     yaws=sil, mean_area_m2=r3(mean_area), greatest_departure_from_mean_area=round(float(worst_area), 4),
     limits={"crest_px": [245, 262], "width_m": [1.85, 2.20], "area_departure": 0.06, "narrower_than_10_cm": THIN_MAX, "holes": 6})
s0 = sil[0]
rule("envelope", s0["wood_share_of_tree_px"] >= 0.003 and -45 <= s0["crown_lowest_px"] <= -10,
     wood_share_of_tree_px=s0["wood_share_of_tree_px"], least_wood_share=0.003, crown_lowest_px=s0["crown_lowest_px"],
     lowest_limits_px=[-45, -10])
finish()
