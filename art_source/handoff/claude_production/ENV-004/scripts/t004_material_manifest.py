"""ENV-004 tent T004 material manifest (Fable). Plain Python 3; deterministic. Starts from T003's manifest, records
what T004 changed, and fills the GLB facts (sha256, bytes, material and image names, PBR values) from the delivered
GLB itself, failing if a material or image is missing or a PBR value differs from the builder's.

  python3 t004_material_manifest.py <tent_t003_material_manifest.json> <tent_t004.glb> <tent_t004_build_info.json> <out.json>
"""
import sys, json, struct, hashlib, os

M3, GLB, BI, OUT = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
m = json.load(open(M3))
bi = json.load(open(BI))
raw = open(GLB, "rb").read()
clen = struct.unpack_from("<I", raw, 12)[0]
gj = json.loads(raw[20:20 + clen])
PBR = {"tent_canvas": (0.92, 0.0), "tent_wood": (0.82, 0.0), "tent_leaf": (0.62, 0.0)}   # roughness, metallic

m["asset"] = os.path.basename(GLB)
m["sha256"] = hashlib.sha256(raw).hexdigest()
m["bytes"] = len(raw)
m["images"] = {k.replace("t003", "t004"): v for k, v in m["images"].items()}
for mat in m["materials"].values():
    mat["parts"] = [p.replace("T003", "T004") for p in mat["parts"]]
    mat["baseColorTexture"] = mat["baseColorTexture"].replace("t003", "t004")
    mat["normalTexture"] = mat["normalTexture"].replace("t003", "t004")
m["materials"]["tent_canvas"]["paint"] += "; T004: unchanged (t003_paint.py)"
m["materials"]["tent_wood"]["paint"] += "; T004: unchanged (t003_paint.py)"
lf = m["materials"]["tent_leaf"]
lf["source_srgb_t003"] = dict(lf["source_srgb"])
lf["source_srgb"]["leaf_turned_tip"] = "#B4C45C"
lf["paint"] += ("; T004: the leaf source albedo blends to a lighter, yellower tip B4C45C over the outer 40 % of each "
                "leaf (weight ((v - 0.60) / 0.40) ^ 1.3 along the leaf, linear), before the T003 paint")
at = bi["atlas"]["vine"]
m["atlas_note"] = ("T004 keeps T003's canvas and pole UVs: the builder reads them from the delivered T003 GLB (sha256 "
                   "checked), so their texels are T003's except where the new leaves add contact shading "
                   "(check_t004.json). Only the vine is unwrapped (T003's smart-project settings, %.1f texels per "
                   "metre at 2048, T003's vine density); its %d islands, cut into %d pieces of at most 96 texels, are "
                   "packed into atlas space at least %d texels from any canvas or pole texel and %d texels apart. "
                   "Atlas cells left free: %.1f %%." % (at["texels_per_m_2048"], at["islands"], at["pieces"],
                                                        at["free_clear_texels"], at["gap_texels"],
                                                        100 * at["free_cells_left_share"]))
m["bake_margin"] = m["bake_margin"].replace("Cross-part UV overlap in the T003 atlas: 0 texels.",
                                            "Cross-part UV overlap in the T004 atlas: %d texels."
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
