"""Writes gu002_packet_manifest.json from the files in the packet (Fable).

  python3 gu002_manifest.py <GU002 dir> <GU001 dir>

Fails on: a missing GLB, blend or report; a check, verify or blade-table report that is not PASS; a GLB whose sha256
differs between the file, check_gu002.json, its verify report and gu002_build_info.json; a re-export that was not
compared or was not identical; two variants with one node name; a variant whose node, mesh or material name is not
the expected one; a blade whose length or width in check_gu002.json differs from gu002_blade_table.json (two
separate measurements of the same files); a palette, value factor, tip share, root point, azimuth or level count in
gu002_build_info.json that differs from GU001's gu001_build_info.json; a GU001 file that is not the one GU001's own
manifest records (GU001 must stay untouched).
"""
import hashlib
import json
import os
import sys

D, D1 = sys.argv[1], sys.argv[2]


def need(name):
    path = os.path.join(D, name)
    if not os.path.isfile(path):
        raise SystemExit("missing " + name)
    return path


def sha(name):
    data = open(need(name), "rb").read()
    return hashlib.sha256(data).hexdigest(), len(data)


info = json.load(open(need("gu002_build_info.json")))
check = json.load(open(need("check_gu002.json")))
metrics = json.load(open(need("gu002_patch_metrics.json")))
table = json.load(open(need("gu002_blade_table.json")))
old_info = json.load(open(os.path.join(D1, "gu001_build_info.json")))
old_manifest = json.load(open(os.path.join(D1, "gu001_packet_manifest.json")))
if check["result"] != "PASS":
    raise SystemExit("check_gu002.json is not PASS")
if table["result"] != "PASS":
    raise SystemExit("gu002_blade_table.json is not PASS")
# what the builder holds from GU001, table against table
for k in ("palette_srgb_hex", "palette_linear", "tone_by_blade", "roughness", "metallic", "double_sided", "fold", "bend_pow"):
    if info[k] != old_info[k]:
        raise SystemExit("build info: %s differs from GU001's" % k)
held_rows = 0
for key in "ABC":
    a, b = info["variants"][key], old_info["variants"][key]
    if a["roots_cm"] != b["roots_cm"] or len(a["blades"]) != len(b["blades"]):
        raise SystemExit(key + ": root points or blade count differ from GU001's")
    for x, y in zip(a["blades"], b["blades"]):
        if any(x[k] != y[k] for k in ("root", "azimuth_deg", "levels", "tip_share", "tone", "triangles")):
            raise SystemExit("%s blade %d: a held column differs from GU001's" % (key, x["blade"]))
        held_rows += 1
    # GU001 untouched: its file is still the one its own manifest records
    old_name = "grass_tuft_gu001_%s.glb" % key.lower()
    if hashlib.sha256(open(os.path.join(D1, old_name), "rb").read()).hexdigest() != old_manifest["variants"][key]["sha256"]:
        raise SystemExit(old_name + " is not the file GU001's manifest records")
variants, seen = {}, set()
for key in "ABC":
    k = key.lower()
    name = "grass_tuft_gu002_%s.glb" % k
    node = "ENV007_GrassTuft_GU002_" + key
    digest, size = sha(name)
    c = check["files"][name]
    v = json.load(open(need("verify_gu002_%s.json" % k)))
    b = info["variants"][key]
    if v["result"] != "PASS" or c["result"] != "PASS":
        raise SystemExit(name + ": a report is not PASS")
    if not (digest == c["sha256"] == v["sha256"] == b["glb_sha256"]):
        raise SystemExit(name + ": sha256 differs between the file and its reports")
    if not c.get("re_export", {}).get("identical"):
        raise SystemExit(name + ": no identical re-export on record")
    if c["node"]["name"] != node or c["node"]["mesh_name"] != node or c["material"]["name"] != info["material"] or node in seen:
        raise SystemExit(name + ": node, mesh or material name")
    if v["nodes"] != [node] or list(v["parts"]) != [node]:
        raise SystemExit(name + ": the re-imported file does not hold exactly the one part " + node)
    measured = table["variants"][key]["gu002"]
    for x, y in zip(c["blades"]["each"], measured):
        if abs(x["length_cm"] - y["length_cm"]) > 0.011 or abs(x["greatest_full_width_cm"] - y["greatest_full_width_cm"]) > 0.0011:
            raise SystemExit("%s blade %d: the check and the blade table measure different sizes" % (name, x["column"]))
    seen.add(node)
    variants[key] = {
        "file": name, "sha256": digest, "bytes": size, "character": b["character"],
        "node_and_mesh": node, "material": c["material"]["name"],
        "blades": c["blades"]["count"], "triangles_per_blade": c["blades"]["triangles_each"],
        "blade_length_cm": c["blades"]["length_cm_range"],
        "blade_greatest_full_width_cm": c["blades"]["greatest_full_width_cm_range"],
        "blade_length_over_width": c["blades"]["length_over_width_range"],
        "surface_one_side_cm2": c["counts"]["surface_cm2"],
        "held_from_gu001": table["variants"][key]["held_from_gu001"],
        "triangles": c["counts"]["triangles"], "vertices": c["counts"]["vertices"],
        "re_imported": {"triangles": v["parts"][node]["triangles"], "vertices": v["parts"][node]["vertices"],
                        "bounds_godot_yup_m": v["bounds_godot_yup_m"]},
        "height_cm": c["height_cm"], "footprint_cm": c["footprint_cm"], "bounds_m_glb_axes": c["bounds_m"],
        "root_points_cm_glb_axes": c["root_points_cm"],
        "vertex_colour_range": {"darkest_srgb": c["colour"]["darkest_srgb"], "lightest_srgb": c["colour"]["lightest_srgb"],
                                "linear_min": c["colour"]["linear_min"], "linear_max": c["colour"]["linear_max"]},
        "re_export_identical": True,
    }
blend_sha, blend_bytes = sha("gu002_tufts.blend")
manifest = {
    "asset": "ENV-007 GU002 short groundcover grass tufts, three variants of one family; GU001 with slender blades",
    "status": "REVIEW candidate. Blender checks only, not tested in Godot.",
    "revision_of": {
        "packet": "ENV-007 GU001 (untouched; its three GLBs still carry the sha256 of its own manifest)",
        "asked_by": "Codex's native review E049 at 4142f40: GU001 reads as broad-leaf seedlings, not short grass",
        "changed": "blade proportions: greatest full width, width profile along the blade, lean and bend; the places of "
                   "the levels along the blade. Normals, tangents, UV v values at the levels, colours at the levels and "
                   "index arrays follow the new shape; no mesh bytes are kept from GU001.",
        "held": "family and characters, blade counts, root points, each blade's azimuth, number of levels, value factor "
                "and tip share (%d blade rows compared table against table), palette, pigment rule, material values, "
                "linear COLOR_0, UV convention, fold share, pivot, units, axes" % held_rows,
        "material_name": "GU002_Grass. The values are GU001_Grass's; the name is new so that both packets can sit in "
                         "one scene without two different meshes sharing one material name.",
    },
    "blade_shape": {
        "width_profile": info["width_profile"],
        "width_profile_meaning": "[place along the blade from 0 at the root to 1 at the tip, full width as a share of the "
                                 "blade's greatest]; straight lines between the entries",
        "levels_at": info["levels_t"],
        "taper_as_built": {"four_levels": table["variants"]["A"]["gu002"][0]["taper"],
                           "three_levels": table["variants"]["A"]["gu002"][2]["taper"]},
        "measured": table["summary"],
        "fold": "the midrib stands %.2f of the local width off the line between the two edges, as in GU001" % info["fold"],
    },
    "units_and_axes": {
        "unit": "metre",
        "glb": "+Y up, +Z towards the viewer (the front), +X right; one node per file, identity transform, no parent",
        "blender": "+Z up, -Y is the front",
        "pivot": "the origin, on the ground (lowest vertices at y = 0), between the root points",
    },
    "material": {
        "name": info["material"], "same_in_all_three": check["one_material_definition_in_all_three"],
        "metallic": 0.0, "roughness": info["roughness"], "specular": "Blender default 0.5; no specular extension in the GLB",
        "base_color": "factor 1, no texture; the colour comes from COLOR_0",
        "normal_map": "none", "emission": "none", "alpha": "opaque", "double_sided": True,
        "why_double_sided": "a blade is a folded sheet without thickness; a closed blade needs 6 triangles a level instead of 4",
    },
    "vertex_colours": {
        "attribute": "COLOR_0, float RGBA, alpha 1, LINEAR light as glTF defines it (not sRGB encoded)",
        "godot_import": "Codex found at E049 that Godot's import leaves vertex colour as albedo OFF. It has to be enabled "
                        "on the material (vertex_color_use_as_albedo), with the sRGB flag left off.",
        "blender": "colour attribute Col, face corner domain, float; wired to Base Color",
        "palette_srgb_hex": info["palette_srgb_hex"], "palette_linear": info["palette_linear"],
        "rule": "root colour on the ground, body colour from about half way up, tip colour towards the tip on the blades "
                "with a tip share above 0; times one value factor per blade (0.95 to 1.05). As GU001; evaluated "
                "at each vertex's own place along the blade",
        "no_light_baked": "no shadow, occlusion or directional light is in the colours; the root is the darkest tone on "
                          "purpose, at a relative luminance of 0.15 against 0.26 for the body",
    },
    "uv": {
        "attribute": "TEXCOORD_0, for a later shader; there is no texture",
        "convention": "blade i of n takes the column u = (i + 0.1) / n to (i + 0.9) / n (left edge, midrib, right edge); "
                      "in the GLB v = 0 at the root and v = 1 at the tip",
    },
    "variants": variants,
    "triangles_total": check["triangles_total"],
    "editable_source": {
        "generator": "scripts/build_gu002.py (blade tables; no random numbers)",
        "blend": {"file": "gu002_tufts.blend", "sha256": blend_sha, "bytes": blend_bytes,
                  "holds": "the three mesh objects at the origin, one collection each (GU002_A, GU002_B, GU002_C), "
                           "and the material GU002_Grass; no light, camera, collider, script, rig or animation",
                  "note": "a blend file is not byte-reproducible between saves; the three GLBs are"},
        "blender": info["blender"],
    },
    "density_preview": metrics,
    "blade_table": "gu002_blade_table.json: every blade of GU002 and of GU001 measured on the GLBs",
    "provenance": "Built by scripts/build_gu002.py from hand-written blade tables, a revision of GU001's tables. No pixel of "
                  "the approved reference or of any other image was read, copied or projected into the asset. No generator "
                  "service, no purchased or downloaded asset. The palette is GU001's, picked by hand against mean colours "
                  "measured in the reference's lit grass.",
    "licence": "Made in this session for this project. Nothing from a third party is inside, so no outside licence applies.",
    "check": check["result"],
}
json.dump(manifest, open(os.path.join(D, "gu002_packet_manifest.json"), "w"), indent=1)
print("MANIFEST", {k: (v["triangles"], v["sha256"][:12]) for k, v in variants.items()})
