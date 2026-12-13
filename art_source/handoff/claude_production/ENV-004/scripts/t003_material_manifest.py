"""ENV-004 tent T003 material manifest (Fable). Plain Python 3; deterministic. Starts from T002's manifest, records
what T003 changed, and fills the GLB facts (sha256, bytes, material and image names, PBR values) from the delivered
GLB itself, failing if a material or image is missing or a PBR value differs from the builder's.

  python3 t003_material_manifest.py <tent_t002_material_manifest.json> <tent_t003.glb> <out.json>
"""
import sys, json, struct, hashlib, os

M2, GLB, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
m = json.load(open(M2))
raw = open(GLB, "rb").read()
clen = struct.unpack_from("<I", raw, 12)[0]
gj = json.loads(raw[20:20 + clen])
PBR = {"tent_canvas": (0.92, 0.0), "tent_wood": (0.82, 0.0), "tent_leaf": (0.62, 0.0)}   # roughness, metallic

m["asset"] = os.path.basename(GLB)
m["sha256"] = hashlib.sha256(raw).hexdigest()
m["bytes"] = len(raw)
m["images"] = {k.replace("t002", "t003"): v for k, v in m["images"].items()}
for mat in m["materials"].values():
    mat["parts"] = [p.replace("T002", "T003") for p in mat["parts"]]
    mat["baseColorTexture"] = mat["baseColorTexture"].replace("t002", "t003")
    mat["normalTexture"] = mat["normalTexture"].replace("t002", "t003")
cv = m["materials"]["tent_canvas"]
cv["paint"] = ("T002's paint unchanged (" + cv["paint"].split("T002: ", 1)[1] + "), then T003 (t003_paint.py): the "
               "interior (inner face of the side canvas, back wall and door flap, ground sheet) multiplied by a warm "
               "tint (1.00, 0.70, 0.42) and a value falling from 0.50 at the doorway to 0.24 from 45 % of the depth "
               "on, times the large AO again (share 0.5); canvas within 0.10 m of the ground darkened by up to 0.30 "
               "towards it; the ground sheet behind the door flap by up to 0.35 over its front 0.14 m. Occlusion "
               "only, no light direction")
cv["source_texture"] = "unchanged from T002 (" + cv["source_texture"].split("T002: ", 1)[1] + ")"
wd = m["materials"]["tent_wood"]
wd["paint"] = wd["paint"] + "; T003: the ridge pole's underside inside the tent gets the interior multiply"
lf = m["materials"]["tent_leaf"]
lf["parts"] = ["ENV004_Tent_T003_Vine (stem, leaves, petals and flower centres)"]
lf["source_srgb"].update({"leaf_base": "#668F2C", "leaf_tip": "#A0B84A", "midrib": "#C8D88A"})
lf["source_srgb_t002"] = {"leaf_base": "#5E9A2E", "leaf_tip": "#94C445", "midrib": "#BEDB7C"}
lf["paint"] = (lf["paint"] + "; T003 on green texels only (petals and flower centres keep their colour): per-leaf "
               "hue from olive (1.30, 1.00, 0.45) to fresh (1.00, 1.00, 0.72) and value 0.80 to 1.10 by position "
               "noise (4.5 and 5.85 cm cells), inner leaves down to 0.78 by the large AO, outer leaves up to +0.30 "
               "towards (1.00, 0.96, 0.70) by large AO and up-facing")
m["painted_bake"] = m["painted_bake"].replace("height; composed", "height, object-space position (T003); composed")
m.pop("bake_margin_t002", None)
m["bake_margin"] = ("as T002: bakes with margin 0, every pass dilated 8 texels over texels no face covers. T003 also "
                    "grows the finished sRGB paint 8 rings into the margin (mean of covered neighbours, as W005) and "
                    "fills beyond it by push-pull. Cross-part UV overlap in the T003 atlas: 0 texels.")
m["atlas_note"] = ("The Paint atlas is re-packed because the vine changed: canvas and pole UVs (TEXCOORD_0) and "
                   "tangents differ from T002; positions, normals and triangles do not (check_t003.json).")

names = [x["name"] for x in gj["materials"]]
imgs = [x.get("name") for x in gj.get("images", [])]
fails = [n for n in PBR if n not in names] + [n for n in m["images"] if n not in imgs]
for x in gj["materials"]:
    pb = x.get("pbrMetallicRoughness", {})
    r, mt = PBR[x["name"]]
    if abs(pb.get("roughnessFactor", 1.0) - r) > 1e-4 or abs(pb.get("metallicFactor", 1.0) - mt) > 1e-4:
        fails.append("pbr " + x["name"])
m["glb_material_names"] = names
m["glb_image_names"] = imgs
if fails:
    sys.exit("MATERIAL MANIFEST FAIL %s" % fails)
with open(OUT, "w") as fh:
    json.dump(m, fh, indent=1)
print("MATERIAL MANIFEST PASS", m["sha256"])
