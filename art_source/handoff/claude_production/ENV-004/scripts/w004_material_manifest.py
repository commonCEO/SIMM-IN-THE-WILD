"""ENV-004 W004 material manifest writer (Fable). W003's manifest with names, hashes and the bake method updated; the
materials, palettes, paint constants and PBR values are W003's unchanged.

  python3 w004_material_manifest.py <workbench_w003_dir> <workbench_w004_dir>
"""
import hashlib, json, struct, sys
d3, d4 = sys.argv[1], sys.argv[2]
m = json.load(open(f"{d3}/workbench_w003_material_manifest.json"))
s = json.dumps(m).replace("workbench_w003", "workbench_w004").replace("ENV004_Workbench_W003", "ENV004_Workbench_W004")
m = json.loads(s)
raw = open(f"{d4}/workbench_w004.glb", "rb").read()
j = json.loads(raw[20:20 + struct.unpack_from("<I", raw, 12)[0]])
m["asset"], m["sha256"], m["bytes"] = "workbench_w004.glb", hashlib.sha256(raw).hexdigest(), len(raw)
m["glb_material_names"] = [x["name"] for x in j["materials"]]
m["glb_image_names"] = [x["name"] for x in j["images"]]
m["painted_bake"] = m["painted_bake"].replace("box-softened masks;", "box-softened masks;") + (
    " W004: bakes use margin 0 (W003: 6 px EXTEND), coverage from the material-ID pass, and an 8-texel numpy dilation "
    "over texels no face covers; paint style chosen by the nearest material ID, so dilated margin texels between two "
    "materials are painted, not black. Covered texels take W003's material ID and paint constants unchanged.")
m["w004_bake_correction"] = ("W003's 6 px EXTEND bake margin let parts whose UV islands lie within 6 texels of another "
                             "part's island overwrite that island's rim, in colour and in the baked material ID, so the "
                             "rim took the wrong paint style: wood rims grey (metal style), metal rims cream (cloth style). "
                             "Counts in bake_check_w004.json. W004 corrects only those texels and the margin.")
json.dump(m, open(f"{d4}/workbench_w004_material_manifest.json", "w"), indent=1)
print("MM", m["sha256"][:12])
