"""ENV-003 BK001 material manifest writer (Fable). Plain python3; reads the two GLBs and the builder's build info.

  python3 bk001_material_manifest.py <oak_bark_bk001_dir> <oak_o008.glb>
"""
import hashlib, json, struct, sys

d, o008 = sys.argv[1], sys.argv[2]


def load(path):
    raw = open(path, "rb").read()
    cl = struct.unpack_from("<I", raw, 12)[0]
    j, b = json.loads(raw[20:20 + cl]), raw[20 + cl + 8:]
    im = {}
    for x in j["images"]:
        bv = j["bufferViews"][x["bufferView"]]
        data = b[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
        w, h = struct.unpack_from(">II", data, 16)                       # PNG IHDR
        im[x["name"]] = {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "size": [w, h], "mime": x["mimeType"]}
    return raw, j, im


raw, j, im = load(f"{d}/oak_bark_bk001.glb")
_, _, im8 = load(o008)
info = json.load(open(f"{d}/oak_bark_bk001_build_info.json"))
mats = {m["name"]: m for m in j["materials"]}
tex_name = lambda t: j["images"][j["textures"][t["index"]]["source"]]["name"]
P, A = info["paint"], info["atlas"]
m = {"asset": "oak_bark_bk001.glb", "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
     "images": {
         "oak_bark_bk001_albedo": dict(im["oak_bark_bk001_albedo"], colorspace="sRGB", use="baseColorTexture of oak_bark_painted",
                                       new_in="BK001"),
         "oak_bark_bk001_normal": dict(im["oak_bark_bk001_normal"], colorspace="Non-Color (linear data)",
                                       use="normalTexture of oak_bark_painted", convention="tangent space, OpenGL +Y (glTF)",
                                       new_in="BK001"),
         "oak_o008_albedo": dict(im["oak_o008_albedo"], colorspace="sRGB", use="baseColorTexture of oak_foliage and oak_twig",
                                 identical_to_o008_bytes=im["oak_o008_albedo"]["sha256"] == im8["oak_o008_albedo"]["sha256"]),
         "oak_o008_normal": dict(im["oak_o008_normal"], colorspace="Non-Color (linear data)",
                                 use="normalTexture of oak_foliage and oak_twig", convention="tangent space, OpenGL +Y (glTF)",
                                 identical_to_o008_bytes=im["oak_o008_normal"]["sha256"] == im8["oak_o008_normal"]["sha256"])},
     "images_removed_from_o008": sorted(set(im8) - set(im)),
     "materials": {
         "oak_bark_painted": {
             "parts": ["ENV003_Oak_BK001_Trunk (trunk, roots, limbs and their twigs: every face of the trunk mesh)"],
             "replaces": "oak_bark and oak_bark_moss of O008 (two tiling materials)",
             "baseColorTexture": tex_name(mats["oak_bark_painted"]["pbrMetallicRoughness"]["baseColorTexture"]),
             "normalTexture": tex_name(mats["oak_bark_painted"]["normalTexture"]),
             "normal_scale": mats["oak_bark_painted"]["normalTexture"].get("scale", 1.0),
             "metallic": mats["oak_bark_painted"]["pbrMetallicRoughness"]["metallicFactor"],
             "roughness": round(mats["oak_bark_painted"]["pbrMetallicRoughness"]["roughnessFactor"], 4),
             "specular_blender": 0.22, "backface_culling": not mats["oak_bark_painted"].get("doubleSided", False),
             "emissive": "none", "occlusion_texture": "none (the gentle occlusion is in the albedo, see paint)",
             "ramp_srgb": {"0.00": "#2E1A0C", "0.28": "#4C2C16", "0.46": "#684022", "0.60": "#7C5330", "0.74": "#986A3A",
                           "0.88": "#B4844E", "1.00": "#C89A62"},
             "moss_srgb": ["#4E5A24", "#5E6A2A", "#78802E"],
             "anchors": "bark #7C5330 and moss #5E6A2A are the two colours Codex named from the reference; they sit in the middle of the two ramps",
             "paint": "one light value per texel, then one colour ramp. Light = 0.63 x broad patches (+-14 %, about 0.5 m, slow noise in "
                      "space) x grooves x fine grain (+-3.5 %) x occlusion (0.66 + 0.34 x AO^1.2) x sky (0.90 + 0.10 x how far the face "
                      "points up) x height shade (limbs 12 % darker from 1.55 m up to 2.7 m). Grooves run along each limb and root: a "
                      "set of lines at fixed turn positions around the limb's skeleton (about one per 0.21 m of girth: 12 on the trunk, "
                      "4 to 6 on a root or main limb, 3 on a twig), each wandering a little and fading in and out along the limb; a "
                      "wide soft shoulder (5.8 cm half-width) that takes 18 % of the light at its centre line, with a narrow middle "
                      "(1.8 cm) that takes a further 28 %; ground between grooves 10 % lighter. Grooves fade out where another limb or root comes within 5 cm, so they do not "
                      "cross a fork, and under moss. A slight warm and cool drift between patches. Moss: an olive wash where the "
                      "surface faces up and is lower than about 0.7 m, broken by noise, with a soft halo; it follows the tops of the "
                      "roots and the trunk's flare, not a band around the base.",
             "baked_light_in_the_albedo": "ambient occlusion of the trunk mesh alone plus a ground plane at its lowest point, 0.45 m "
                                          "reach, 96 samples, softened inside each island; it darkens the forks, the root creases and "
                                          "the contact with the ground by at most 34 %. The crown and twigs were hidden for the bake, so "
                                          "no leaf shape is in the texture. The sky term and the height shade are even terms with no "
                                          "direction. No sun, no cast shadow, no emission.",
             "normal_source": "baked in Blender from the height of the same painted grooves (4.5 mm middle, 3.5 mm shoulder, less on "
                              "thin limbs), the fine grain (0.5 mm) and the moss cushion; no other detail and no geometry is faked. "
                              "Texels tilted over 40 degrees at degenerate corners were replaced by their neighbours.",
             "figures": {"mean_srgb_all_bark": P["mean_srgb_all_bark"], "mean_srgb_open_trunk": P["mean_srgb_open_trunk"],
                         "darkest_srgb": P["darkest_srgb"], "lightest_srgb": P["lightest_srgb"],
                         "moss_share_of_trunk_texels": P["moss_share_of_trunk_texels"],
                         "moss_share_below_0p6m_facing_up": P["moss_share_below_0p6m_facing_up"],
                         "height_range_mm": P["height_range_mm"], "normal_tilt_deg_p50_p95_max": info["normal"]["tilt_deg_p50_p95_max"],
                         "normal_texels_replaced": info["normal_texels_flattened"]}},
         "oak_foliage": {"parts": ["ENV003_Oak_BK001_Foliage"], "note": "O008's material and maps, unchanged (see ../oak_o008/oak_o008_material_manifest.json)"},
         "oak_twig": {"parts": ["ENV003_Oak_BK001_Twigs"], "note": "O008's material and maps, unchanged"}},
     "trunk_atlas": {
         "uv_set": "TEXCOORD_0 (Blender layer bark_atlas); it replaces O008's tiling trunk UVs",
         "layout": "one island per limb of the trunk's skeleton (trunk, 7 roots, 3 main limbs, 3 second limbs, 11 twigs = 25), each "
                   "cut once along its length and unwrapped by angle; the seven roots are separate closed shells set into the trunk "
                   "and each is one island",
         "islands": A["islands"], "coverage_by_area": A["coverage_by_area"], "overlap_texels": A["overlap_texels"],
         "texels_per_metre_p5_p50_p95": A["texel_density_px_per_m"],
         "smallest_gap_between_islands_texels": A["smallest_gap_between_islands_texels"],
         "seam_edges": A["seam_edges"], "dilation_texels": 16,
         "unused_texels": "mean bark colour in the albedo, flat normal in the normal map"},
     "tangents": "the trunk primitive has no TANGENT attribute, as in O008: the trunk mesh has 37 five-sided polygons and Blender's "
                 "exporter writes tangents only for meshes of triangles and quads. The engine has to generate tangents for it from "
                 "the UVs on import (Godot's importer does this when Ensure Tangents is on). Foliage and Twigs carry "
                 "TANGENT as in O008.",
     "provenance": "both bark maps are computed by scripts/build_bark_bk001.py from bakes of this trunk mesh (position, normal, "
                   "occlusion) and the skeleton the O006 builder made the trunk from. No photograph, no projection of the reference, "
                   "no generator and no outside texture.",
     "glb_material_names": [x["name"] for x in j["materials"]], "glb_image_names": [x["name"] for x in j["images"]],
     "glb_extensions": j.get("extensionsUsed", [])}
json.dump(m, open(f"{d}/oak_bark_bk001_material_manifest.json", "w"), indent=1)
print("MM", m["sha256"][:12], m["glb_material_names"], m["glb_image_names"],
      "crown images identical:", m["images"]["oak_o008_albedo"]["identical_to_o008_bytes"], m["images"]["oak_o008_normal"]["identical_to_o008_bytes"])
