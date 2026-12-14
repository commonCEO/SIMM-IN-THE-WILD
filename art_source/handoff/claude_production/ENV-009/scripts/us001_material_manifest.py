"""ENV-009 US001 material manifest writer (Fable). Run from anywhere after the build: python3 us001_material_manifest.py"""
import json, hashlib, struct, os
os.chdir("/home/user/SIMM-IN-THE-WILD/art_source/handoff/claude_production/ENV-009")
raw = open("understory_us001/understory_us001.glb", "rb").read()
cl = struct.unpack_from("<I", raw, 12)[0]
j = json.loads(raw[20:20 + cl])
info = json.load(open("understory_us001/understory_us001_build_info.json"))
pbr = {m["name"]: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in m.get("pbrMetallicRoughness", {}).items()}
       for m in j["materials"]}
P = info["palette_srgb"]
m = {"asset": "understory_us001.glb", "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
     "images": {"understory_us001_albedo": {"size": [2048, 2048], "colorspace": "sRGB",
                                            "use": "baseColorTexture of the one material, all three pieces"}},
     "materials": {
         "us001_understory": {
             "parts": ["US001_Bank", "US001_Fan", "US001_Skirt"], "opaque": True,
             "baseColorTexture": "understory_us001_albedo", "normalTexture": "none (smooth vertex normals only)",
             "metallic": 0.0, "roughness": info["roughness"], "specular_blender": info["specular"],
             "source_srgb": {k: "#" + v for k, v in P.items()} | {"leaf_green_variation": "#7A8C34",
                                                                  "exposed_body_top": "#5E6E2C"},
             "paint": ("Bodies: deep cool green (deep), lifted towards a mix of cool and #5E6E2C where the body "
                       "looks up into the open (object normal up x long AO x short AO), so a body showing between "
                       "leaves reads as shaded leaf mass and not as a hole. Leaves: warm olive (mid), each leaf "
                       "x 0.86 to 1.14 in value and up to 35 % towards a greener olive #7A8C34 (per-leaf draw); a "
                       "broad soft noise (3 per metre) takes up to 8 % off; the first 45 % of each leaf up to 30 % "
                       "towards shade; open faces that look up and sit outside (object normal up, long AO, short AO) "
                       "up to 55 % towards lit; yellow-green tips (tip) on about a quarter of the leaves and half the "
                       "blades, over the last 35 % of the leaf, only where open; faces that look down up to 30 % "
                       "towards shade. Then soft local depth: where the short and long AO are low, up to 50 % towards "
                       "a mix of cool and deep. Floor: no texel darker than 0.92 x deep (no near black). No light "
                       "direction or cast shadow is painted.")}},
     "glb_pbr": pbr,
     "note_specular": "The exporter writes KHR_materials_specular from Blender's Specular input; Godot's glTF importer "
                      "may not read that extension. Roughness 0.88 keeps the look matte either way.",
     "painted_bake": ("one unique UV atlas (TEXCOORD_0) over the three pieces (smart UV project 66 degrees, islands "
                      "averaged and packed with margin 0.004), baked with the pieces moved 3 m apart along x so no "
                      "piece shades another: Cycles AO 0.03 m and 0.25 m (96 samples each), object-space normal, "
                      "a per-vertex record (place along the leaf, per-leaf draw, kind) and object position; margin 0 "
                      "and a 10-texel numpy dilation over texels no face covers; composed in numpy and stored as "
                      "sRGB bytes"),
     "paint_coverage": info["paint_coverage"], "uv_overlap_px_1024": info["uv_overlap_px_1024"],
     "emissive": "none", "alpha": "none (opaque)",
     "glb_material_names": [x["name"] for x in j["materials"]], "glb_image_names": [x["name"] for x in j["images"]]}
json.dump(m, open("understory_us001/understory_us001_material_manifest.json", "w"), indent=1)
print("MM", m["sha256"][:12], pbr)
