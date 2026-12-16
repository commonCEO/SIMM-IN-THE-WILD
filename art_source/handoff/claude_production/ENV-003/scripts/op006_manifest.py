"""ENV-003 OP006 manifests (Fable). Run from the repo root when the packet is complete:

  python3 op006_manifest.py <oak_op006 dir>

Writes two files into <dir>:
  oak_op006_material_manifest.json  materials, images, counts, bounds and build facts, each read from the GLB,
                                    the build info or the reports
  op006_manifest.json               every named part of the packet with its role, size and sha256, and the
                                    scripts that made it
Stops with exit 1, writing neither file, if a named part is missing or appears twice, if a file in the packet has no
name here, if two parts hold the same bytes, if a report is not PASS or is of another GLB, if the build info does
not describe the delivered GLB (triangle counts) or was not built with the op006 preset, if the foliage, the bark
image and the material factors are not OP005's or the wood above the cut is not OP004's (check rules foliage_frozen,
material and wood_kept), if a clearance or footprint rule did not pass (tuck, ground_box, toes, roots_unequal,
no_belt), if the zero test (preset op005) is not OP005's delivered GLB, if the damage tests did not come out as recorded (the control
copy is the delivered GLB and passes, every damaged copy fails), if the two recorded builds differ, or if a frame
has an unexpected size.
"""
import hashlib
import io
import json
import os
import struct
import sys

from PIL import Image

D = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
load = lambda n: json.load(open(os.path.join(D, n)))

PARTS = {
    "oak_op006.glb": "the asset: glTF binary, textures embedded",
    "oak_op006.blend": "editable source as the builder saved it",
    "oak_op006_build_info.json": "the builder's own counts, parameters, bark UV and bark image facts",
    "manifest_op006.json": "input of verify_prop.py: root, parts, materials, triangle limit",
    "verify_op006.json": "verify_prop.py report on the re-imported GLB",
    "check_op006.json": "check_op006.py report on the re-imported GLB, OP005's and OP004's: trunk, roots, fork, clearance, tuck under Codex's limits, ground box, toes, unequal roots, no belt, legs, lower wood, grain, frozen foliage, material, kept wood",
    "reproducibility_op006.json": "two separate builds and exports and the sha256 of each GLB, and the zero test with preset op005",
    "damage_op006.json": "damage_op006.py copies of the GLB and check_op006.py's result on each",
    "op006_measures.json": "op006_sheet.py measures: wood width on screen, wood colour against the painted trunk, wood frames",
    "oak_op006_material_manifest.json": "materials, images, counts and bounds (written by this script)",
    "OP006_NOTES.md": "notes: what was asked, what was built, measurements, checks, open points",
    "op006_comparison.png": "essential: comparison sheet: reference, OP005 and OP006 at native size, trunk windows x3, warm, clay, composition view",
    "op006_views.png": "OP005 against OP006 with the stand-ins: native, composition view, from behind, low view; colour, clay, warm",
    "op006_foot.png": "trunk and roots at 280 px per metre (shown at 210): OP005 against OP006 in four views",
    "op006_wood_clearance.png": "both trees' wood under one camera and their difference; clearance frames; leg and boot proxy",
    "renders/op006_frame_layout.json": "where the tree and the stand-ins stand in each frame, and the samples",
}
FRAMES = {}
for tree in ("op005", "op006"):
    T = tree.upper()
    for view in ("native", "comp"):
        for kind in ("clay", "color", "warm"):
            FRAMES["%s_%s_%s" % (tree, kind, view)] = ("%s, %s, %s view, with stand-ins" % (T, kind, view), (900, 600))
            FRAMES["%s_%s_%s_bare" % (tree, kind, view)] = ("%s, %s, %s view, no stand-ins" % (T, kind, view), (900, 600))
    for view in ("reverse", "low"):
        for kind in ("clay", "color"):
            FRAMES["%s_%s_%s" % (tree, kind, view)] = ("%s, %s, %s view, with stand-ins" % (T, kind, view), (900, 600))
    FRAMES["mask_%s_native" % tree] = ("%s, native: wood red, foliage green (for the measures)" % T, (900, 600))
    for view in ("native", "comp"):
        for kind in ("clay", "color", "warm"):
            FRAMES["foot_%s_%s_%s" % (tree, kind, view)] = ("%s, trunk and roots, %s, %s view, 280 px per metre" % (T, kind, view), (640, 640))
    for view in ("reverse", "low"):
        for kind in ("clay", "color"):
            FRAMES["foot_%s_%s_%s" % (tree, kind, view)] = ("%s, trunk and roots, %s, %s view, 280 px per metre" % (T, kind, view), (640, 640))
    FRAMES["wood_%s" % tree] = ("%s's wood alone, low direction, 300 px per metre" % T, (600, 800))
    FRAMES["wood_%s_native" % tree] = ("%s's wood alone, native direction, 300 px per metre" % T, (600, 800))
    for view in ("front", "side"):
        FRAMES["legs_%s_%s" % (tree, view)] = ("%s's wood and the leg and boot proxy (ASSUMED sizes) at contact, level from the %s" % (T, view), (900, 420))
FRAMES["clear_front"] = ("OP006 clearance: level camera from the front, check figures at contact right and left", (900, 660))
FRAMES["clear_side"] = ("OP006 clearance: level camera from the side, check figures at contact back and front", (900, 660))
ESSENTIAL = ("op006_clay_native_bare", "op006_color_native_bare", "op006_clay_comp_bare", "op006_color_comp_bare")
for k, (role, size) in FRAMES.items():
    PARTS["renders/%s.png" % k] = ("essential: " if k in ESSENTIAL else "") + role
SCRIPTS = {
    "build_oak_op006.py": "builder: build_oak_op005.py with an op006 preset (slimmer middle trunk, shorter and lower roots, cut at 1.25 m); OP005's foliage and bark image, OP004's upper wood, new lower trunk and roots; writes the .blend and the build info. With OP006_PRESET=op005 it gives OP005's GLB byte for byte",
    "build_oak_op005.py": "OP005's builder, the base of build_oak_op006.py (kept for the diff)",
    "build_oak_op002.py": "OP002's builder: the source of the trunk axis and of the bark image function, copied into build_oak_op005.py and from there into build_oak_op006.py",
    "../../ENV-004/scripts/export_glb.py": "one-thread GLB export of the saved .blend",
    "../../ENV-004/scripts/verify_prop.py": "re-import verifier",
    "check_op006.py": "OP006's own check",
    "damage_op006.py": "damaged copies of the GLB for the check",
    "render_oak_op006.py": "all frames",
    "op006_sheet.py": "measures and the four sheets",
    "op006_manifest.py": "this script",
}
SELF = ("oak_op006_material_manifest.json", "op006_manifest.json")

fails = []
have = sorted(os.path.relpath(os.path.join(r, f), D) for r, _, fs in os.walk(D) for f in fs)
for n in PARTS:
    if n not in have and n not in SELF:
        fails.append("missing part %s" % n)
for n in have:
    if n not in PARTS and n not in SELF:
        fails.append("file without a name in the manifest: %s" % n)
for n in SCRIPTS:
    if not os.path.isfile(os.path.join(HERE, n)):
        fails.append("missing script %s" % n)
if fails:
    print("\n".join(fails))
    sys.exit(1)

raw = open(os.path.join(D, "oak_op006.glb"), "rb").read()
glb_sha = hashlib.sha256(raw).hexdigest()
info, ver, chk, meas, rep, dmg = (load("oak_op006_build_info.json"), load("verify_op006.json"), load("check_op006.json"),
                                  load("op006_measures.json"), load("reproducibility_op006.json"), load("damage_op006.json"))
for name, r_ in (("verify_op006.json", ver), ("check_op006.json", chk)):
    if r_.get("result") != "PASS":
        fails.append("%s is not PASS" % name)
    if r_.get("sha256") != glb_sha:
        fails.append("%s is a report of another GLB" % name)
tri = {k: v["triangles"] for k, v in ver["parts"].items()}
if (tri.get("ENV003_Oak_OP006_Trunk"), tri.get("ENV003_Oak_OP006_Foliage")) != (info["trunk_tris"], info["foliage_tris"]):
    fails.append("oak_op006_build_info.json counts %d and %d triangles; the GLB has %s" % (info["trunk_tris"], info["foliage_tris"], tri))
if info.get("preset") != "op006":
    fails.append("oak_op006_build_info.json was not built with the op006 preset")
op005_glb = os.path.join(D, "..", "oak_op005", "oak_op005.glb")
if not os.path.isfile(op005_glb) or rep.get("zero_test", {}).get("glb_sha256") != sha(op005_glb):
    fails.append("the zero test (preset op005) is not OP005's delivered GLB")
for rule in ("foliage_frozen", "material", "wood_kept", "tuck", "ground_box", "toes", "roots_unequal", "no_belt"):
    if not chk["rules"].get(rule, {}).get("pass"):
        fails.append("check rule %s did not pass" % rule)
cases = {c["mode"]: c for c in dmg["cases"]}
if cases.get("control", {}).get("glb_sha256") != glb_sha or cases.get("control", {}).get("exit") != 0:
    fails.append("the damage control is not the delivered GLB, or it did not pass")
for m, c in cases.items():
    if m != "control" and (c["exit"] != 1 or not c["rules_failed"]):
        fails.append("damage case %s did not fail" % m)
if len({b["glb_sha256"] for b in rep["builds"]}) != 1 or rep["builds"][0]["glb_sha256"] != glb_sha:
    fails.append("the recorded builds differ, or are not of the delivered GLB")
for k, (role, size) in FRAMES.items():
    im = Image.open(os.path.join(D, "renders", k + ".png"))
    if im.size != size:
        fails.append("renders/%s.png has size %s, not %s" % (k, im.size, size))

jl = struct.unpack_from("<I", raw, 12)[0]
gj = json.loads(raw[20:20 + jl])
bin0 = 20 + jl + 8
images = {}
for im in gj["images"]:
    bv = gj["bufferViews"][im["bufferView"]]
    b = raw[bin0 + bv.get("byteOffset", 0):bin0 + bv.get("byteOffset", 0) + bv["byteLength"]]
    pil = Image.open(io.BytesIO(b))
    images[im["name"]] = {"size": list(pil.size), "mode": pil.mode, "mime": im.get("mimeType"),
                          "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(), "embedded": True}
mats = {}
for m in gj["materials"]:
    pbr = m["pbrMetallicRoughness"]
    tex = gj["textures"][pbr["baseColorTexture"]["index"]]
    mats[m["name"]] = {"baseColorTexture": gj["images"][tex["source"]]["name"],
                       "metallicFactor": pbr.get("metallicFactor", 1.0),
                       "roughnessFactor": round(pbr.get("roughnessFactor", 1.0), 4),
                       "doubleSided": m.get("doubleSided", False),
                       "normalTexture": None, "occlusionTexture": None, "emissive": None,
                       "extensions": m.get("extensions", {})}
R = chk["rules"]
col = R["colours"]["detail"]
material_manifest = {
    "asset": "oak_op006.glb", "sha256": glb_sha, "bytes": len(raw),
    "revision": "OP006: OP005's oak with the middle trunk tucked in under Codex's clearance limits and five of the six "
                "roots shorter and lower, after Codex's brief at ed69bed. The foliage, the bark image and the material "
                "factors are OP005's (check rules foliage_frozen and material); the wood whose faces lie at 1.30 m or "
                "higher is OP004's, as in OP005 (rule wood_kept: positions, normals and, from 1.80 m up, UVs); the wood "
                "below is rebuilt. OP005 and every other asset stay as they are.",
    "editable_source": {"file": "oak_op006.blend", "sha256": sha(os.path.join(D, "oak_op006.blend")),
                        "note": "exported on one thread with ../../ENV-004/scripts/export_glb.py it gives this GLB "
                                "byte for byte. A blend file is not byte-reproducible between saves; the GLB is."},
    "builder": {"script": "../scripts/build_oak_op006.py", "from": info["from"]},
    "reproducibility": rep,
    "nodes": [n["name"] for n in gj["nodes"]],
    "triangles": tri | {"total": ver["triangles_total"]},
    "vertices_gltf": {k: v["vertices"] for k, v in ver["parts"].items()},
    "bounds_blender_zup_m": ver["bounds_blender_zup_m"], "bounds_godot_yup_m": ver["bounds_godot_yup_m"],
    "pivot": "OP002's to OP005's: on the ground under the trunk's foot; identity root; glTF +Y up; front towards Godot +Z; "
             "metres. The wood's section at the ground lies inside OP004's (check rule ground_box), the box Codex "
             "measured its current collider against.",
    "contains_none_of": ["camera", "light", "collider", "rig", "animation", "script"],
    "foliage_frozen": R["foliage_frozen"]["detail"],
    "wood_kept": R["wood_kept"]["detail"],
    "lower_wood": {"build": {k: info[k] for k in ("kept_wood", "new_wood", "open_edges", "top_cut")},
                   "check": R["lower_wood"]["detail"]},
    "trunk": {"slices": R["trunk"]["detail"]["slices"], "width_at_knee_m": R["trunk"]["detail"]["width_at_knee_m"],
              "roots": R["roots"]["detail"], "fork": R["fork"]["detail"], "ground_box": R["ground_box"]["detail"],
              "toes": R["toes"]["detail"], "roots_unequal": R["roots_unequal"]["detail"], "no_belt": R["no_belt"]["detail"]},
    "tuck_under_codex_limits": R["tuck"]["detail"],
    "material_check": R["material"]["detail"],
    "clearance": R["clearance"]["detail"],
    "legs_assumed_proxy": R["legs"]["detail"],
    "grain": R["grain"]["detail"],
    "bark_uv": {"build": info["bark_uv"], "check": R["bark_uv"]["detail"]},
    "envelope_native_projection": R["envelope"]["detail"],
    "tent_gap_native_projection": R["tent_gap"]["detail"],
    "wood_seen_native_projection": R["wood_seen"]["detail"],
    "tangents": R["tangents"]["detail"],
    "reported_not_ruled": chk["reported"],
    "parameters": info["params"],
    "materials": {
        "oak_op006_bark": {"parts": ["ENV003_Oak_OP006_Trunk (OP004's wood from 1.30 m up: trunk, limbs, boughs and twigs; "
                                     "a rebuilt trunk, flare and six roots below)"],
                           "gltf": mats["oak_op006_bark"], "image_mean_srgb": col["bark_mean"],
                           "image": info["bark_image"],
                           "note": "OP005's bark image, unchanged: the same function and values, and the same bytes "
                                   "(check rule material compares the sha256)."},
        "oak_op006_foliage": {"parts": ["ENV003_Oak_OP006_Foliage (OP005's leaves and supporting volumes, unchanged)"],
                              "gltf": mats["oak_op006_foliage"],
                              "note": "OP005's material and palette image, renamed; geometry, normals, UVs, colours and "
                                      "texels equal to OP005's (rule foliage_frozen), which are OP004's. The encoding is "
                                      "described in ../oak_op004/oak_op004_material_manifest.json."}},
    "colour_encoding": "the images hold sRGB values as authored (check rule colours, kept from OP001 to OP006).",
    "images": images,
    "provenance": "Built by the Claude production session with the Blender 3.5.1 scripts named under builder. The "
                  "foliage and the upper wood are OP004's objects, appended from oak_op004.blend as in OP005; the lower "
                  "trunk and roots are computed by build_oak_op006.py from a distance field along OP002's trunk axis; "
                  "the bark image is OP005's, computed by OP002's function with OP005's foot. No third-party mesh, texture, scan, generator "
                  "output or purchased asset is in the file. The approved reference was looked at and measured; no pixel "
                  "of it is in the asset.",
    "licence": "Original work made for this project; it carries the repository's terms and no third-party licence.",
    "reports": {"verify_op006.json": ver["result"], "check_op006.json": chk["result"],
                "damage_op006.json": "%d cases: control passes, %d damaged copies fail" % (len(cases), len(cases) - 1)},
}
json.dump(material_manifest, open(os.path.join(D, "oak_op006_material_manifest.json"), "w"), indent=1)

rows, seen = [], {}
for n, role in PARTS.items():
    if n == "op006_manifest.json":
        continue
    p = os.path.join(D, n)
    h = sha(p)
    if h in seen:
        fails.append("%s and %s hold the same bytes" % (n, seen[h]))
    seen[h] = n
    rows.append({"part": n, "role": role, "bytes": os.path.getsize(p), "sha256": h})
if fails:
    os.remove(os.path.join(D, "oak_op006_material_manifest.json"))
    print("\n".join(fails))
    sys.exit(1)
json.dump({"packet": "ENV-003 oak OP006", "glb_sha256": glb_sha, "parts": rows,
           "scripts": [{"script": n, "role": r, "sha256": sha(os.path.join(HERE, n))} for n, r in SCRIPTS.items()]},
          open(os.path.join(D, "op006_manifest.json"), "w"), indent=1)
print("MANIFEST OK", len(rows), "parts,", len(SCRIPTS), "scripts")
