"""ENV-004 tent T006 material manifest (Fable). Plain Python 3; deterministic. Starts from T005's manifest, records
what T006 changed (the colour texture of the outside roof and front panel only), and fills the GLB facts (sha256,
bytes, material and image names, PBR values) from the delivered GLB itself, failing if a material or image is
missing, a PBR value differs, or the check report says anything but PASS.

  python3 t006_material_manifest.py <tent_t005_material_manifest.json> <tent_t006.glb> <tent_t006_build_info.json> <check_t006.json> <out.json>
"""
import sys, json, struct, hashlib, os

M5, GLB, BI, CHK, OUT = sys.argv[1:6]
m = json.load(open(M5))
bi = json.load(open(BI))
ck = json.load(open(CHK))
raw = open(GLB, "rb").read()
clen = struct.unpack_from("<I", raw, 12)[0]
gj = json.loads(raw[20:20 + clen])
PBR = {"tent_canvas": (0.92, 0.0), "tent_wood": (0.82, 0.0), "tent_leaf": (0.62, 0.0)}   # roughness, metallic

m["asset"] = os.path.basename(GLB)
m["sha256"] = hashlib.sha256(raw).hexdigest()
m["bytes"] = len(raw)
m["images"] = {("tent_t006_albedo" if k == "tent_t005_albedo" else k): v for k, v in m["images"].items()}
m["images"]["tent_t005_normal"]["note"] = "T005's normal map, byte-identical PNG (name kept to show it is T005's)"
m["images"]["tent_t006_albedo"]["note"] = ("T005's colour texture with the outside roof and the outside of the front "
                                           "panel repainted (build_tent_t006.py); every other texel is T005's")
for mat in m["materials"].values():
    mat["parts"] = [p.replace("T005", "T006") for p in mat["parts"]]
    mat["baseColorTexture"] = "tent_t006_albedo"
c = bi["constants"]
rs = bi["right_slope"]
lm = rs["luma_multiplier_min_p50_max"]
m["materials"]["tent_canvas"]["paint"] += (
    "; T006 (build_tent_t006.py, multipliers in linear colour on T005's texels, from the delivered geometry only, no "
    "light direction): right slope outside, a warm change towards %s at full sag over the troughs (the sag along the "
    "front edge under the vine and the main trough behind the middle; sag depth %.3f to %.3f m), lightening up to "
    "%.3f on cloth raised above its neighbours, both weighted down the slope by the slope's own sag profile so the "
    "crown and the rail stay as T005 (luma multiplier %.3f to %.3f, median %.3f); front panel outside, up to %.2f of "
    "honey %s and %.2f value in the fold valleys (band-passed depth of the panel), faded towards the rolled inner edge "
    "and the crossing; outside roof and front panel within %.2f m of the ground darkened by up to %.2f towards it "
    "(tint %s), on top of T005's contact darkening"
    % (c["TROUGH_MUL"], c["TROUGH_LO"], c["TROUGH_HI"], c["TENSION_UP"], lm[0], lm[2], lm[1], c["VALLEY_K"], c["HONEY"],
       c["VALLEY_VALUE"], c["HEM_H"], c["HEM_K"], c["HEM_TINT"]))
m["materials"]["tent_wood"]["paint"] += "; T006: texels unchanged from T005"
m["materials"]["tent_leaf"]["paint"] += "; T006: texels unchanged from T005"
t = ck["texels"]
m["atlas_note"] = ("T006 keeps T005's atlas, geometry and normal map byte for byte (check_t006.json: %d of %d buffer "
                   "views identical, the other is the colour texture). In the colour texture %d texels changed: %d on "
                   "outside-roof and front-panel triangles and %d padding texels outside any triangle, at most %d rings "
                   "(4-neighbour steps) from those triangles (per ring: %s). Texels on any other triangle (inside "
                   "faces, back wall, rims, crown, rolled flap, ties, ground sheet, poles, lashings, vine) and the one "
                   "ring around them: 0 changed."
                   % (ck["buffer_views"]["identical"], ck["buffer_views"]["count"], t["changed"],
                      t["changed_on_edit_cover"], t["changed_in_padding"], t["measured_margin_rings"],
                      ", ".join("%s: %d" % kv for kv in t["changed_per_ring"].items())))
m["bake_margin"] = (m["bake_margin"] + " T006: padding grown from the repainted texels for %d rings into texels no "
                    "triangle covers, never onto or next to another island; measured margin %d rings."
                    % (bi["pad_rings"], t["measured_margin_rings"]))

names = [x["name"] for x in gj["materials"]]
imgs = [x.get("name") for x in gj.get("images", [])]
fails = [n for n in PBR if n not in names] + [n for n in m["images"] if n not in imgs]
for x in gj["materials"]:
    pb = x.get("pbrMetallicRoughness", {})
    r, mt = PBR[x["name"]]
    if abs(pb.get("roughnessFactor", 1.0) - r) > 1e-4 or abs(pb.get("metallicFactor", 1.0) - mt) > 1e-4:
        fails.append("pbr " + x["name"])
if ck["result"] != "PASS" or ck["t006_glb_sha256"] != m["sha256"]:
    fails.append("check_t006 not PASS for this GLB")
m["glb_material_names"] = names
m["glb_image_names"] = imgs
if fails:
    sys.exit("MATERIAL MANIFEST FAIL %s" % fails)
with open(OUT, "w") as fh:
    json.dump(m, fh, indent=1)
print("MATERIAL MANIFEST PASS", m["sha256"])
