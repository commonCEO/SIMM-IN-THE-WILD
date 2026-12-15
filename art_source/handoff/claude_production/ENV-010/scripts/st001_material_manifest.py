"""ENV-010 ST001 material manifest writer (Fable). Run from anywhere after the build: python3 st001_material_manifest.py"""
import json, hashlib, struct, os
os.chdir("/home/user/SIMM-IN-THE-WILD/art_source/handoff/claude_production/ENV-010")
raw = open("pebbles_st001/pebbles_st001.glb", "rb").read()
cl = struct.unpack_from("<I", raw, 12)[0]
j = json.loads(raw[20:20 + cl])
info = json.load(open("pebbles_st001/pebbles_st001_build_info.json"))
pbr = {m["name"]: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in m.get("pbrMetallicRoughness", {}).items()}
       for m in j["materials"]}
P = info["palette_srgb"]
PARTS = ["ST001_A", "ST001_B", "ST001_C"]
m = {"asset": "pebbles_st001.glb", "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
     "images": {"pebbles_st001_albedo": {"size": [info["paint_atlas_px"]] * 2, "colorspace": "sRGB",
                                          "use": "baseColorTexture of the one material, all three pieces"}},
     "materials": {
         "st001_stone": {
             "parts": PARTS, "opaque": True,
             "baseColorTexture": "pebbles_st001_albedo", "normalTexture": "none (smooth vertex normals only)",
             "metallic": 0.0, "roughness": info["roughness"], "specular_blender": info["specular"],
             "source_srgb": {k: "#" + v for k, v in P.items()},
             "paint": ("Weathered grey: the mid colour times a set tone per shell (A 1.0, its satellite 1.04, B 0.80, "
                       "its chips 0.96 and 1.02, C 0.97), a broad soft noise (7 per metre) of 12 % and a finer mottle "
                       "(34 per metre) of 4 %, and a restrained mineral tint (4 per metre, 3.5 %) between a little "
                       "warmer and a little cooler. Steep sides (normal z under 0.3, fading out by 0.8) 60 % towards "
                       "cool (a blue-grey that the warm light turns neutral); faces that look up (normal z 0.5 to "
                       "0.92) 45 % towards light, both scaled by the tone. Faint pale flecks (90 per metre noise over "
                       "0.62) 12 % towards fleck. Chipped edges: where the shell's field Laplacian is 12 to 40 per "
                       "metre (a convex bevel), above 12 to 35 mm and on rims that face up (normal z 0.25 to 0.6), 75 % "
                       "towards chip, varied by the mottle. C's break face (within 1.5 to 6 mm of the break plane) "
                       "85 % towards break. The small chips and the satellite 25 % towards chip. Foot: the lowest "
                       "30 mm of a stone (10 mm of a chip) up to 55 % towards foot. Soft local depth up to 50 % towards "
                       "deep where the short and long AO are low. Floor: no texel darker than 0.9 x deep. No light "
                       "direction or cast shadow is painted.")}},
     "glb_pbr": pbr,
     "note_specular": "The exporter writes KHR_materials_specular from Blender's Specular input; Godot's glTF importer "
                      "may not read that extension. Roughness 0.88 keeps the look matte either way.",
     "painted_bake": ("one unique UV atlas (TEXCOORD_0) over the three pieces (smart UV project 66 degrees, islands "
                      "averaged and packed with margin 0.006), baked with the pieces moved 1.0 m apart along x so "
                      "no piece shades another: Cycles AO 0.03 m and 0.15 m (96 samples each), object-space normal, "
                      "a per-vertex shell index and object position; for each painted texel the convexity and the "
                      "break-plane distance come from the shell's own field; composed in numpy over the painted "
                      "texels, dilated 8 texels into the texels no face covers, stored as sRGB bytes"),
     "paint_coverage": info["paint_coverage"], "uv_overlap_px_1024": info["uv_overlap_px_1024"],
     "emissive": "none", "alpha": "none (opaque)",
     "glb_material_names": [x["name"] for x in j["materials"]], "glb_image_names": [x["name"] for x in j["images"]]}
json.dump(m, open("pebbles_st001/pebbles_st001_material_manifest.json", "w"), indent=1)
print("MM", m["sha256"][:12], pbr)
