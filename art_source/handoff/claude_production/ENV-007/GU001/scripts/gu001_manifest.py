"""Writes gu001_packet_manifest.json from the files in the packet (Fable).

  python3 gu001_manifest.py <packet_dir>

Fails on: a missing GLB, blend or report; a check or verify report that is not PASS; a GLB whose sha256 differs
between the file, check_gu001.json, its verify report and gu001_build_info.json; a re-export that was not compared
or was not identical; two variants with one node name; a variant whose node, mesh or material name is not the
expected one.
"""
import hashlib
import json
import os
import sys

D = sys.argv[1]


def need(name):
    path = os.path.join(D, name)
    if not os.path.isfile(path):
        raise SystemExit("missing " + name)
    return path


def sha(name):
    data = open(need(name), "rb").read()
    return hashlib.sha256(data).hexdigest(), len(data)


info = json.load(open(need("gu001_build_info.json")))
check = json.load(open(need("check_gu001.json")))
metrics = json.load(open(need("gu001_patch_metrics.json")))
if check["result"] != "PASS":
    raise SystemExit("check_gu001.json is not PASS")
variants, seen = {}, set()
for key in "ABC":
    k = key.lower()
    name = "grass_tuft_gu001_%s.glb" % k
    node = "ENV007_GrassTuft_GU001_" + key
    digest, size = sha(name)
    c = check["files"][name]
    v = json.load(open(need("verify_gu001_%s.json" % k)))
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
    seen.add(node)
    variants[key] = {
        "file": name, "sha256": digest, "bytes": size, "character": b["character"],
        "node_and_mesh": node, "material": c["material"]["name"],
        "blades": c["blades"]["count"], "triangles_per_blade": c["blades"]["triangles_each"],
        "triangles": c["counts"]["triangles"], "vertices": c["counts"]["vertices"],
        "re_imported": {"triangles": v["parts"][node]["triangles"], "vertices": v["parts"][node]["vertices"],
                        "bounds_godot_yup_m": v["bounds_godot_yup_m"]},
        "height_cm": c["height_cm"], "footprint_cm": c["footprint_cm"], "bounds_m_glb_axes": c["bounds_m"],
        "root_points_cm_glb_axes": c["root_points_cm"],
        "vertex_colour_range": {"darkest_srgb": c["colour"]["darkest_srgb"], "lightest_srgb": c["colour"]["lightest_srgb"],
                                "linear_min": c["colour"]["linear_min"], "linear_max": c["colour"]["linear_max"]},
        "re_export_identical": True,
    }
blend_sha, blend_bytes = sha("gu001_tufts.blend")
manifest = {
    "asset": "ENV-007 GU001 short groundcover grass tufts, three variants of one family",
    "status": "REVIEW candidate. Blender checks only, not tested in Godot.",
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
        "blender": "colour attribute Col, face corner domain, float; wired to Base Color",
        "palette_srgb_hex": info["palette_srgb_hex"], "palette_linear": info["palette_linear"],
        "rule": "root colour on the ground, body colour from about half way up, tip colour towards the tip on the blades "
                "with a tip share above 0; times one value factor per blade (0.95 to 1.05)",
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
        "generator": "scripts/build_gu001.py (blade tables; no random numbers)",
        "blend": {"file": "gu001_tufts.blend", "sha256": blend_sha, "bytes": blend_bytes,
                  "holds": "the three mesh objects at the origin, one collection each (GU001_A, GU001_B, GU001_C), "
                           "and the material GU001_Grass; no light, camera, collider, script, rig or animation",
                  "note": "a blend file is not byte-reproducible between saves; the three GLBs are"},
        "blender": info["blender"],
    },
    "density_preview": metrics,
    "provenance": "Built by scripts/build_gu001.py from hand-written blade tables. No pixel of the approved reference or "
                  "of any other image was read, copied or projected into the asset. No generator service, no purchased "
                  "or downloaded asset. The palette was picked by hand against mean colours measured in the reference's "
                  "lit grass.",
    "licence": "Made in this session for this project. Nothing from a third party is inside, so no outside licence applies.",
    "check": check["result"],
}
json.dump(manifest, open(os.path.join(D, "gu001_packet_manifest.json"), "w"), indent=1)
print("MANIFEST", {k: (v["triangles"], v["sha256"][:12]) for k, v in variants.items()})
