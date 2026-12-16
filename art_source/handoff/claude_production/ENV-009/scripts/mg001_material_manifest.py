"""ENV-009 MG001 material manifest writer (Fable). Run from anywhere after the build: python3 mg001_material_manifest.py"""
import json, hashlib, struct, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
raw = open("meadow_mg001/meadow_mg001.glb", "rb").read()
cl = struct.unpack_from("<I", raw, 12)[0]
j = json.loads(raw[20:20 + cl])
info = json.load(open("meadow_mg001/meadow_mg001_build_info.json"))
chk = json.load(open("meadow_mg001/check_mg001.json"))
pbr = {m["name"]: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in m.get("pbrMetallicRoughness", {}).items()}
       for m in j["materials"]}
P = info["palette_srgb"]
m = {"asset": "meadow_mg001.glb", "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
     "images": {"meadow_mg001_albedo": {"size": [info["albedo_px"], info["albedo_px"]], "colorspace": "sRGB",
                                        "use": "baseColorTexture of the one material, all three pieces"}},
     "materials": {
         "mg001_grass": {
             "parts": ["MG001_Tuft", "MG001_Crescent", "MG001_Fringe"], "opaque": True, "double_sided": False,
             "baseColorTexture": "meadow_mg001_albedo",
             "normalTexture": "none (custom shading normals in the mesh, bent towards the sky)",
             "metallic": 0.0, "roughness": info["roughness"], "specular_blender": info["specular_blender"],
             "source_srgb": {k: "#" + v for k, v in P.items()},
             "paint": ("16 tone columns, each a vertical gradient from the root (v = 0) to the tip (v = 1): root olive "
                       "(a mix of root and root_cool), then mid_low at 12 %, mid (towards mid_warm on warmer "
                       "columns) at 36 %, high at 66 %, and towards tip (towards tip_warm on warmer columns) at the "
                       "tip, smoothstep between keys. Each column scaled in value 0.88 to 1.08 (darker and cooler "
                       "columns first), a faint 3 % streak along the blade and a 6 % lighter midrib across it. "
                       "Families deep inside a piece and low blades use the darker columns; tall outer blades and "
                       "the Fringe's front tips the lighter ones. Floor: no texel darker than 0.92 x root. No light "
                       "direction, cast shadow or ambient occlusion is painted.")}},
     "albedo_measured": chk.get("albedo"),
     "glb_pbr": pbr,
     "note_specular": "The exporter writes KHR_materials_specular from Blender's Specular input (0.15); Godot's glTF "
                      "importer may not read that extension. Roughness 0.92 keeps the look matte either way.",
     "note_two_sided": "Every blade is two sheets 0.4 mm apart, wound opposite ways, so the material stays "
                       "single-sided (back-face culling on) and opaque and still shows both sides of each blade. "
                       "Turning culling off in Godot is not needed and would draw each blade twice.",
     "note_normals": "Shading normals are 30 % the sheet's own normal and 70 % straight up (at least 0.3 up after "
                     "the fit), exported as glTF NORMAL with TANGENT; both sheets of a blade shade like a surface "
                     "that faces the sky, so there are no dark undersides. A Godot import that recomputes normals "
                     "would lose this.",
     "emissive": "none", "alpha": "none (opaque)",
     "glb_material_names": [x["name"] for x in j["materials"]], "glb_image_names": [x["name"] for x in j["images"]]}
json.dump(m, open("meadow_mg001/meadow_mg001_material_manifest.json", "w"), indent=1)
print("MM", m["sha256"][:12], pbr)
