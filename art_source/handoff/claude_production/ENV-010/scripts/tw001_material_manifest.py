"""ENV-010 TW001 material manifest writer (Fable). Run from anywhere after the build: python3 tw001_material_manifest.py"""
import json, hashlib, struct, os
os.chdir("/home/user/SIMM-IN-THE-WILD/art_source/handoff/claude_production/ENV-010")
raw = open("branches_tw001/branches_tw001.glb", "rb").read()
cl = struct.unpack_from("<I", raw, 12)[0]
j = json.loads(raw[20:20 + cl])
info = json.load(open("branches_tw001/branches_tw001_build_info.json"))
pbr = {m["name"]: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in m.get("pbrMetallicRoughness", {}).items()}
       for m in j["materials"]}
P = info["palette_srgb"]
PARTS = ["TW001_A", "TW001_B", "TW001_C"]
m = {"asset": "branches_tw001.glb", "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
     "images": {"branches_tw001_albedo": {"size": [info["paint_atlas_px"]] * 2, "colorspace": "sRGB",
                                          "use": "baseColorTexture of the one material, all three pieces"}},
     "materials": {
         "tw001_branches": {
             "parts": PARTS, "opaque": True,
             "baseColorTexture": "branches_tw001_albedo", "normalTexture": "none (smooth vertex normals only)",
             "metallic": 0.0, "roughness": info["roughness"], "specular_blender": info["specular"],
             "source_srgb": {k: "#" + v for k, v in P.items()},
             "paint": ("Bark: the mid colour, each branch x 0.92 to 1.08 in value, a broad soft noise (6 per metre) of "
                       "20 % and a finer mottle (40 per metre) of 6 %. Towards light: faces that look up "
                       "(0.42 x up^1.3) and the outside of bends (0.55 x bend), together at most 80 %. Ridges: value "
                       "noise squeezed along the branch (120 and 260 per metre), 45 % towards groove in the grooves "
                       "and 18 % towards light on the ridges. Faces that look down 35 % towards dark. Round tips "
                       "(the last 7 % of a branch that is not a stub) up to 35 % towards tip. Knots: a ring 60 % "
                       "towards knot_ring and a core 85 % towards knot, each knot only on its own piece. Breaks: "
                       "the break face in break colour with faint growth rings, a rim 70 % towards break_rim, each "
                       "break only on its own piece. Soft local depth up to 45 % towards deep where the short and "
                       "long AO are low. Floor: no texel darker than 0.9 x deep. No light direction or cast shadow "
                       "is painted.")}},
     "glb_pbr": pbr,
     "note_specular": "The exporter writes KHR_materials_specular from Blender's Specular input; Godot's glTF importer "
                      "may not read that extension. Roughness 0.9 keeps the look matte either way.",
     "painted_bake": ("one unique UV atlas (TEXCOORD_0) over the three pieces (smart UV project 66 degrees, islands "
                      "averaged and packed with margin 0.006), baked with the pieces moved 1.2 m apart along x so "
                      "no piece shades another: Cycles AO 0.03 m and 0.25 m (96 samples each), object-space normal, "
                      "three per-vertex records (place along the branch, kind, per-branch draw; direction; outside of "
                      "a bend, branch, piece) and object position; margin 0 and an 8-texel numpy dilation over texels "
                      "no face covers; composed in numpy and stored as sRGB bytes"),
     "paint_coverage": info["paint_coverage"], "uv_overlap_px_1024": info["uv_overlap_px_1024"],
     "emissive": "none", "alpha": "none (opaque)",
     "glb_material_names": [x["name"] for x in j["materials"]], "glb_image_names": [x["name"] for x in j["images"]]}
json.dump(m, open("branches_tw001/branches_tw001_material_manifest.json", "w"), indent=1)
print("MM", m["sha256"][:12], pbr)
