"""ENV-004 T006 preservation and texel check (Fable). Plain Python 3 with numpy and Pillow; reads the delivered GLBs.

  python3 check_t006.py <tent_t005.glb> <tent_t006.glb> <report.json>

T006 may change only the 2048 colour texture, and in it only the outside roof and the outside of the hanging front
panel plus a padding margin. Fails (exit 1) unless:
  json      asset, extensions, scenes, accessors, meshes, materials, textures and samplers are T005's; the nodes are
            T005's apart from the name (ENV004_Tent_T005* -> ENV004_Tent_T006*); the images are T005's apart from
            the albedo's name; the buffer views keep T005's order, targets and strides
  bytes     every buffer view except the albedo image's is byte-identical to T005's: positions, normals, tangents,
            UVs, indices of every primitive and the embedded 1024 normal map PNG
  albedo    same size and mode as T005's; every changed texel is either covered by an outside-roof or front-panel
            triangle (texel centre inside its UVs) or an uncovered texel within MARGIN rings (4-neighbour steps) of
            one; no changed texel is covered by any other triangle of any primitive or lies in the one ring around
            such a texel
Reports changed texels per ring from the edited islands (the measured margin), per protected class (canvas inside
faces, back wall, rims and crown; rolled flap, ties and ground sheet; poles; lashings; vine) and the colour change
per edited region (median sRGB, luma percentiles, and hue and saturation of the medians, the cream family check).
The texel classes come from build_tent_t006.classify() on T005's geometry, which T006 shares byte for byte.
"""
import sys, os, json, struct, hashlib, io, colorsys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import build_tent_t006 as bt

G5, G6, REP = sys.argv[1], sys.argv[2], sys.argv[3]
MARGIN = 8
R = {"t005_glb_sha256": hashlib.sha256(open(G5, "rb").read()).hexdigest(),
     "t006_glb_sha256": hashlib.sha256(open(G6, "rb").read()).hexdigest(), "margin_rings_allowed": MARGIN}
fails = []
raw5, gj5, bin5 = bt.read_glb(G5)
raw6, gj6, bin6 = bt.read_glb(G6)

# json
for key in ("asset", "extensionsUsed", "scene", "scenes", "accessors", "meshes", "materials", "textures", "samplers"):
    if gj5.get(key) != gj6.get(key):
        fails.append("json " + key + " differs")
n5 = [{**n, "name": n["name"].replace("ENV004_Tent_T005", "ENV004_Tent_T006")} for n in gj5["nodes"]]
if n5 != gj6["nodes"]:
    fails.append("nodes differ beyond the version in the name")
ia = [i for i, im in enumerate(gj5["images"]) if im["name"] == "tent_t005_albedo"][0]
im5 = [dict(im) for im in gj5["images"]]
im5[ia]["name"] = "tent_t006_albedo"
if im5 != gj6["images"]:
    fails.append("images differ beyond the albedo name")
strip = lambda bv: {k: v for k, v in bv.items() if k not in ("byteOffset", "byteLength")}
if [strip(b) for b in gj5["bufferViews"]] != [strip(b) for b in gj6["bufferViews"]]:
    fails.append("buffer view order, targets or strides differ")
R["node_names_t006"] = [n["name"] for n in gj6["nodes"]]
R["image_names_t006"] = [im["name"] for im in gj6["images"]]

# bytes
bva = gj5["images"][ia]["bufferView"]
view = lambda gj, b, i: b[gj["bufferViews"][i].get("byteOffset", 0):gj["bufferViews"][i].get("byteOffset", 0) + gj["bufferViews"][i]["byteLength"]]
same = {i: view(gj5, bin5, i) == view(gj6, bin6, i) for i in range(len(gj5["bufferViews"]))}
R["buffer_views"] = {"count": len(same), "identical": sum(v for i, v in same.items() if i != bva),
                     "albedo_view": bva, "albedo_view_identical": same[bva]}
if not all(v for i, v in same.items() if i != bva):
    fails.append("a buffer view other than the albedo changed: %s" % [i for i, v in same.items() if not v and i != bva])
inm = [i for i, im in enumerate(gj5["images"]) if i != ia][0]
R["normal_map_png_sha256"] = {"t005": hashlib.sha256(view(gj5, bin5, gj5["images"][inm]["bufferView"])).hexdigest(),
                              "t006": hashlib.sha256(view(gj6, bin6, gj6["images"][inm]["bufferView"])).hexdigest()}
R["albedo_png_sha256"] = {"t005": hashlib.sha256(view(gj5, bin5, bva)).hexdigest(),
                          "t006": hashlib.sha256(view(gj6, bin6, bva)).hexdigest()}

# albedo
a5i = Image.open(io.BytesIO(view(gj5, bin5, bva)))
a6i = Image.open(io.BytesIO(view(gj6, bin6, bva)))
R["albedo_mode_size"] = {"t005": [a5i.mode, list(a5i.size)], "t006": [a6i.mode, list(a6i.size)]}
if (a5i.mode, a5i.size) != (a6i.mode, a6i.size):
    fails.append("albedo size or mode differs")
a5, a6 = np.asarray(a5i.convert("RGB")), np.asarray(a6i.convert("RGB"))
changed = np.any(a5 != a6, axis=2)
K = bt.classify(gj5, bin5)
tri, cls, I = K["tri"], K["cls"], K["I"]
EDIT = cls > 0
cover_prot = K["cover_other"] | ((tri >= 0) & ~EDIT)
ring1 = bt.ring_distance(cover_prot, 1) <= 1
dist = bt.ring_distance(EDIT, MARGIN + 8)
gutter = (tri < 0) & ~K["cover_other"]
allowed = EDIT | (gutter & (dist <= MARGIN))
bad = changed & ~allowed
R["texels"] = {"changed": int(changed.sum()), "changed_on_edit_cover": int((changed & EDIT).sum()),
               "changed_in_padding": int((changed & ~EDIT).sum()),
               "changed_not_allowed": int(bad.sum()),
               "changed_on_protected_cover_or_its_ring": int((changed & ring1).sum()),
               "measured_margin_rings": int(dist[changed & ~EDIT].max()) if (changed & ~EDIT).any() else 0,
               "changed_per_ring": {str(r): int((changed & (dist == r)).sum()) for r in range(0, MARGIN + 1)},
               "edit_cover": {"right_roof": int((cls == 1).sum()), "left_roof": int((cls == 2).sum()),
                              "front_panel": int((cls == 3).sum())},
               "edit_cover_changed": {"right_roof": int((changed & (cls == 1)).sum()),
                                      "left_roof": int((changed & (cls == 2)).sum()),
                                      "front_panel": int((changed & (cls == 3)).sum())}}
if bad.any():
    fails.append("%d changed texels outside the edited islands and their %d-ring margin" % (bad.sum(), MARGIN))
if (changed & ring1).any():
    fails.append("%d changed texels on protected cover or its one ring" % (changed & ring1).sum())

# protected classes, each counted from its own coverage
NT_ = len(I)
tail = (tri >= 0) & (tri >= NT_ - bt.KEEP_TAIL)
canvas_other = (tri >= 0) & ~EDIT & ~tail
prot = {"canvas_inside_backwall_rims_crown": canvas_other, "roll_ties_ground_sheet": tail}
for node in gj5["nodes"]:
    if "mesh" not in node or node["name"].endswith("_Canvas"):
        continue
    for p in gj5["meshes"][node["mesh"]]["primitives"]:
        UV = bt.accessor(gj5, bin5, p["attributes"]["TEXCOORD_0"])
        Ip = bt.accessor(gj5, bin5, p["indices"]).ravel().reshape(-1, 3).astype(np.int64)
        t, _ = bt.raster(UV, Ip)
        mat = gj5["materials"][p["material"]]["name"]
        key = {"tent_wood": "poles_wood", "tent_canvas": "poles_lashings", "tent_leaf": "vine"}[mat]
        prot[key] = prot.get(key, np.zeros_like(changed)) | (t >= 0)
R["protected"] = {k: {"covered_texels": int(m.sum()), "changed": int((m & changed).sum()),
                      "changed_within_one_ring": int(((bt.ring_distance(m, 1) <= 1) & changed).sum())}
                  for k, m in prot.items()}
for k, v in R["protected"].items():
    if v["changed"] or v["changed_within_one_ring"]:
        fails.append("protected %s changed" % k)

# colour per edited region
lum = lambda c: 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]
col = {}
for nm, m in (("right_roof", cls == 1), ("left_roof", cls == 2), ("front_panel", cls == 3)):
    e = {}
    for tag, a in (("t005", a5), ("t006", a6)):
        med = np.median(a[m], 0)
        h, l_, s = colorsys.rgb_to_hls(*(med / 255.0))
        e[tag] = {"median_srgb": [int(v) for v in med], "median_hue_deg": round(h * 360, 1),
                  "median_saturation": round(s, 3),
                  "luma_p5_p50_p95": [round(float(v), 1) for v in np.percentile(lum(a[m].astype(float)), [5, 50, 95])]}
    d = np.abs(a6[m].astype(int) - a5[m].astype(int)).max(axis=1)
    e["max_abs_change"] = int(d.max())
    e["changed_share"] = round(float((d > 0).mean()), 4)
    col[nm] = e
    if not (30 <= e["t006"]["median_hue_deg"] <= 50):
        fails.append("%s median hue left the cream family" % nm)
R["colour"] = col
R["result"] = "FAIL" if fails else "PASS"
R["fails"] = fails
with open(REP, "w") as fh:
    json.dump(R, fh, indent=1)
print("CHECK_T006", R["result"], json.dumps({"texels": R["texels"], "protected": R["protected"]})[:1500])
sys.exit(1 if fails else 0)
