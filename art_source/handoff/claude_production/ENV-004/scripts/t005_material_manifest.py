"""ENV-004 tent T005 material manifest (Fable). Plain Python 3; deterministic. Starts from T004's manifest, records
what T005 changed, and fills the GLB facts (sha256, bytes, material and image names, PBR values) from the delivered
GLB itself, failing if a material or image is missing or a PBR value differs from the builder's.

  python3 t005_material_manifest.py <tent_t004_material_manifest.json> <tent_t005.glb> <tent_t005_build_info.json> <out.json>
"""
import sys, json, struct, hashlib, os

M4, GLB, BI, OUT = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
m = json.load(open(M4))
bi = json.load(open(BI))
raw = open(GLB, "rb").read()
clen = struct.unpack_from("<I", raw, 12)[0]
gj = json.loads(raw[20:20 + clen])
PBR = {"tent_canvas": (0.92, 0.0), "tent_wood": (0.82, 0.0), "tent_leaf": (0.62, 0.0)}   # roughness, metallic

m["asset"] = os.path.basename(GLB)
m["sha256"] = hashlib.sha256(raw).hexdigest()
m["bytes"] = len(raw)
m["images"] = {k.replace("t004", "t005"): v for k, v in m["images"].items()}
for mat in m["materials"].values():
    mat["parts"] = [p.replace("T004", "T005") for p in mat["parts"]]
    mat["baseColorTexture"] = mat["baseColorTexture"].replace("t004", "t005")
    mat["normalTexture"] = mat["normalTexture"].replace("t004", "t005")
m["materials"]["tent_canvas"]["paint"] += ("; T005: the same paint (t003_paint.py, unchanged) baked again on the new "
                                           "canvas cloth, so the warm cavity tint now follows the flap folds, the rolled "
                                           "inner edge and the roof sag; no light direction is painted")
m["materials"]["tent_wood"]["paint"] += "; T005: texels copied from T004"
m["materials"]["tent_leaf"]["paint"] += "; T005: texels copied from T004"
co = bi["composite"]
cu = bi["atlas"]["canvas_uvs_t005"][1]
m["atlas_note"] = ("T005 keeps T004's atlas. The canvas takes T004's UVs per polygon (the builder tags each vertex "
                   "with its T004 source vertex; %d polygons), except the door flap, which has more columns (%d, T004 "
                   "%d) and takes UVs interpolated inside T004's flap islands (%d shell and %d rim polygons). Texels "
                   "within 8 rings of the canvas take the T005 bake (%d at 2048); every other texel, poles, lashings "
                   "and vine included, is copied from tent_t004.glb (sha256 %s, checked; check_t005.json shows 0 pole "
                   "or vine texels changed)." % (cu["polygons_by_tag"], cu["t005_flap_columns"], cu["t004_flap_columns"],
                                                cu["flap_shell_polygons"], cu["flap_rim_polygons"],
                                                co["t005_texels_2048"], co["t004_glb_sha256"]))
m["bake_margin"] = m["bake_margin"].replace("Cross-part UV overlap in the T004 atlas: 0 texels.",
                                            "Cross-part UV overlap in the T005 atlas: %d texels."
                                            % bi["paint_atlas_cross_part_overlap_px_1024"])

names = [x["name"] for x in gj["materials"]]
imgs = [x.get("name") for x in gj.get("images", [])]
fails = [n for n in PBR if n not in names] + [n for n in m["images"] if n not in imgs]
for x in gj["materials"]:
    pb = x.get("pbrMetallicRoughness", {})
    r, mt = PBR[x["name"]]
    if abs(pb.get("roughnessFactor", 1.0) - r) > 1e-4 or abs(pb.get("metallicFactor", 1.0) - mt) > 1e-4:
        fails.append("pbr " + x["name"])
if bi["paint_atlas_cross_part_overlap_px_1024"] != 0:
    fails.append("cross-part UV overlap")
m["glb_material_names"] = names
m["glb_image_names"] = imgs
if fails:
    sys.exit("MATERIAL MANIFEST FAIL %s" % fails)
with open(OUT, "w") as fh:
    json.dump(m, fh, indent=1)
print("MATERIAL MANIFEST PASS", m["sha256"])
