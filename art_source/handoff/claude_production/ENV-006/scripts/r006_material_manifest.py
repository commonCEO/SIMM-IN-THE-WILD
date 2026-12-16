"""ENV-006 R006 material manifest writer (Fable). Run from anywhere after the build: python3 r006_material_manifest.py"""
import json, hashlib, struct, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
raw = open("rock_r006/rock_r006.glb", "rb").read(); cl = struct.unpack_from("<I", raw, 12)[0]; j = json.loads(raw[20:20 + cl])
info = json.load(open("rock_r006/rock_r006_build_info.json"))
CHANGES = ("stone: unchanged, R005's geometry held (the same field, grid, decimation and fit; the check compares the "
           "triangles); the stone paint recipe is R005's, read through new AO bakes because the moss over it changed; "
           "moss: a carpet that follows the stone in place of R005's stacked clumps: a shell whose thickness tapers "
           "over 6 cm from 2 mm at a patch's edge to about 1.3 cm on the sides and 4 cm on the dome (before the fit), "
           "cut by warped patches on the stone's surface; the right shoulder, the front-left shoulder and larger "
           "planes at the back left bare; the diagonal a narrower streak with a break and a short secondary patch; "
           "seam patches on a quarter of the seam segments (R005 about 55 %); the grounded tufts kept, the "
           "front-right foot cushion lower and broken; "
           "paint: the moss's crease darkening 26 % (R005 36 %), short-range AO towards the deep green up to 40 % "
           "(R005 65 %), and the outer 2.5 cm of a patch lifted 25 % towards the mid tone so it has no dark outline; "
           "PBR values as R005.")
m = {"asset": "rock_r006.glb", "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
     "images": {"rock_r006_albedo": {"size": [2048, 2048], "colorspace": "sRGB", "use": "baseColorTexture of both materials"},
                "rock_r006_normal": {"size": [2048, 2048], "colorspace": "Non-Color", "use": "normalTexture of both materials",
                                     "convention": "tangent space, OpenGL +Y (glTF)"}},
     "materials": {
         "rock_stone": {"parts": ["ENV006_Rock_R006_Stone (R005's stone, unchanged: one boulder with 13 soft planes and six seams, and three small grounded stones)"],
                        "baseColorTexture": "rock_r006_albedo", "normalTexture": "rock_r006_normal",
                        "metallic": 0.0, "roughness": 0.88, "specular_blender": 0.22,
                        "paint_srgb": {"warm_grey": "#A39C91", "cool_grey": "#858A8F", "sun_facing": "#D2CBBD",
                                       "reflected_warm": "#A7957C", "cavity": "#54514C", "worn_edge": "#C8C2B5",
                                       "seam": "#45423D"},
                        "paint": "warm and cool grey mixed by broad 3D value noise and by how far the face looks up; faces that look up move up to 65 % towards the light warm grey and are lighter; a warm reflected tint up to 40 % low on steep faces (below about 0.2 m, from the ground, no direction); short-range AO (0.05 m) mixes up to 45 % towards the cavity grey; long-range AO (0.30 m) darkens to 80 % in valleys and at the foot; down-facing 22 % darker; convex edges that see the sky 40 % towards the worn-edge grey; the seams 80 % towards the seam grey. No light direction or cast shadow painted in.",
                        "source_relief": "Blender noise bump on object coordinates (scale 9, 1.5 mm), baked into the normal map: very restrained"},
         "rock_moss": {"parts": ["ENV006_Rock_R006_Moss (a carpet over the stone: the dome and the upper left, the diagonal streak with its break and secondary patch, a tongue at the back; clumps for the seam patches, the grounded tufts and the ground fragments)"],
                       "baseColorTexture": "rock_r006_albedo", "normalTexture": "rock_r006_normal",
                       "metallic": 0.0, "roughness": 0.97, "specular_blender": 0.08,
                       "paint_srgb": {"olive_mid": "#737E2A", "warm_lit": "#C6CA4E", "deep": "#2F3C16"},
                       "paint": "olive mid tone with clump-to-clump value change (3D value noise, about 15 cm, 0.86 to 1.10); the creases of the cushion relief (the field the geometry uses) 26 % towards the deep green and each tuft's base 22 %; faces that look up and are open lift up to 78 % towards the warm yellow-green, most on cushion and tuft tops; steep sides a little deeper; short-range AO mixes up to 40 % towards the deep green; long-range AO darkens to 76 % in valleys; moss in the seams 50 % towards the deep green; the outer 2.5 cm inside a carpet patch's edge 25 % towards the mid tone.",
                       "source_relief": "Blender noise bump on object coordinates (scale 60, 5 mm), baked into the normal map: small lumps, a soft fuzz at play size"}},
     "painted_bake": "one unique UV atlas (TEXCOORD_0) over both parts (smart project 80 degrees per part, islands scaled to their 3D area, packed together); Cycles bakes of this model only: AO 0.05 m (128 samples), AO 0.30 m (96 samples), object-space normal, tangent-space normal, curvature and material id, object position; bakes use margin 0 and an 8-texel numpy dilation over texels no face covers; paint style chosen per texel by the nearest material id; composed in numpy and stored as sRGB bytes.",
     "paint_coverage": info["paint_coverage"], "uv_overlap_px_1024": info["uv_overlap_px_1024"],
     "glb_material_names": [x["name"] for x in j["materials"]], "glb_image_names": [x["name"] for x in j["images"]]}
m["r006_changes_from_r005"] = CHANGES
json.dump(m, open("rock_r006/rock_r006_material_manifest.json", "w"), indent=1)
print("MM", m["sha256"][:12])
