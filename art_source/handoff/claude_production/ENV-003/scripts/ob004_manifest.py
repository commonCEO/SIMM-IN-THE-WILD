"""ENV-003 OB004 manifests (Fable). Run from the repo root when the packet is complete:

  python3 ob004_manifest.py <oak_ob004 dir>

Writes two files into <dir>:
  oak_ob004_material_manifest.json  materials, images, counts, bounds and build facts, each read from the GLB,
                                    the build info or the reports
  ob004_manifest.json               every named part of the packet with its role, size and sha256, and the
                                    scripts that made it
Stops with exit 1, writing neither file, if a named part is missing or appears twice, if a file in the packet has no
name here, if two parts hold the same bytes, if a report is not PASS or is of another GLB, if the build info does
not describe the delivered GLB (triangle counts) or was not built from OB003's delivered .blend, if the check was not
run against OB003's delivered GLB, if a rule on the kept parts or the limits did not pass (wood_unchanged,
bark_unchanged, palette_unchanged, volumes_kept, budget, bounds, clearance, envelope, any_yaw), if the damage tests did not
come out as expected, if the two recorded builds differ or are not of the delivered GLB, or if a frame has an
unexpected size.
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
    "oak_ob004.glb": "the asset: glTF binary, textures embedded",
    "oak_ob004.blend": "editable source as the builder saved it",
    "oak_ob004_build_info.json": "the builder's own counts, parameters, bounds, palette and leaf counts",
    "manifest_ob004.json": "input of verify_prop.py: root, parts, materials, triangle limit",
    "verify_ob004.json": "verify_prop.py report on the re-imported GLB",
    "check_ob004.json": "check_ob004.py report: parts, transforms, unchanged wood, bark and palette, kept volumes, leaves, triangle counts, bounds, clearance, envelope, any yaw, silhouette, openings and bare volume over eight yaws",
    "reproducibility_ob004.json": "two separate builds and exports and the sha256 of each GLB and build info",
    "damage_ob004.json": "damage_ob004.py: damaged copies of the GLB and check_ob004.py's result on each",
    "ob004_measures.json": "ob004_sheet.py measures: foliage colour, fine contrast and broad light by yaw against OB003 and the painted background oaks, figures from the check",
    "oak_ob004_material_manifest.json": "materials, images, counts and bounds (written by this script)",
    "OB004_NOTES.md": "notes: what was asked, what was built, measurements, checks, open points",
    "ob004_comparison.png": "essential: comparison sheet: OB003 and OB004 at play scale in the native, 31 degree, reverse and low views, colour and warm, OP007 alongside, the painted background oaks",
    "ob004_clay.png": "OB003 and OB004 in clay in the same four views",
    "ob004_yaw.png": "OB003 and OB004 turned every 45 degrees: colour and masks",
    "ob004_close.png": "the cluster low_a at 300 px per metre, native and low, colour, warm and clay, with OP007's front_left cluster",
    "renders/ob004_frame_layout.json": "every frame of render_oak_ob004.py with its view and scale, and the samples",
}
FRAMES = {}
for tree in ("ob003", "ob004"):
    T = tree.upper()
    for view, vn in (("native", "native view, 39.8 down"), ("side31", "31 degree view")):
        for kind in (("clay", "color") if tree == "ob004" else ("color",)):
            FRAMES["%s_%s_%s" % (tree, kind, view)] = ("%s, %s, %s, 112.5 px per metre" % (T, kind, vn), (420, 560))
    for yaw in range(0, 360, 45):
        FRAMES["yaw_%s_mask_%03d" % (tree, yaw)] = ("%s, 39.8 down, yaw %d: wood red, leaves green, volume blue (for the check)" % (T, yaw), (420, 560))
FRAMES["op007_color_side31"] = ("OP007 alone, colour, 31 degree view, 112.5 px per metre, for comparison", (560, 560))
ESSENTIAL = ("ob004_clay_native", "ob004_color_native", "ob004_clay_side31", "ob004_color_side31")
for k, (role, size) in FRAMES.items():
    PARTS["renders/%s.png" % k] = ("essential: " if k in ESSENTIAL else "") + role
SCRIPTS = {
    "build_oak_ob004.py": "builder: OB003's wood and foliage material appended unchanged, OB002's layout and supporting volumes, new leaves; writes the .blend and the build info",
    "build_oak_ob002.py": "OB002's builder, the source of the layout, volume, light and test code copied into build_oak_ob004.py (kept for the diff)",
    "../../ENV-004/scripts/export_glb.py": "one-thread GLB export of the saved .blend",
    "../../ENV-004/scripts/verify_prop.py": "re-import verifier",
    "check_ob004.py": "OB004's own check (plain Python on the GLB bytes and the yaw mask frames)",
    "damage_ob004.py": "damaged copies of the GLB for the check",
    "render_oak_ob004.py": "all frames",
    "ob004_sheet.py": "measures and the four sheets",
    "ob004_manifest.py": "this script",
}
SELF = ("oak_ob004_material_manifest.json", "ob004_manifest.json")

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

raw = open(os.path.join(D, "oak_ob004.glb"), "rb").read()
glb_sha = hashlib.sha256(raw).hexdigest()
info, ver, chk, meas, rep, dmg = (load("oak_ob004_build_info.json"), load("verify_ob004.json"), load("check_ob004.json"),
                                  load("ob004_measures.json"), load("reproducibility_ob004.json"), load("damage_ob004.json"))
for name, r_ in (("verify_ob004.json", ver), ("check_ob004.json", chk)):
    if r_.get("result") != "PASS":
        fails.append("%s is not PASS" % name)
    if r_.get("sha256") != glb_sha:
        fails.append("%s is a report of another GLB" % name)
tri = {k: v["triangles"] for k, v in ver["parts"].items()}
if (tri.get("ENV003_Oak_OB004_Trunk"), tri.get("ENV003_Oak_OB004_Foliage")) != (info["trunk_tris"], info["foliage_tris"]):
    fails.append("oak_ob004_build_info.json counts %d and %d triangles; the GLB has %s" % (info["trunk_tris"], info["foliage_tris"], tri))
ob003_blend, ob003_glb = os.path.join(D, "..", "oak_ob003", "oak_ob003.blend"), os.path.join(D, "..", "oak_ob003", "oak_ob003.glb")
if info["from"]["sha256"] != sha(ob003_blend):
    fails.append("the build info's source is not OB003's delivered .blend")
if chk.get("ob003_sha256") != sha(ob003_glb):
    fails.append("check_ob004.json was not run against OB003's delivered GLB")
if chk.get("build_info_sha256") != sha(os.path.join(D, "oak_ob004_build_info.json")):
    fails.append("check_ob004.json read another build info")
for rule in ("wood_unchanged", "bark_unchanged", "palette_unchanged", "volumes_kept", "budget", "bounds", "clearance", "envelope", "any_yaw"):
    if not chk["rules"].get(rule, {}).get("pass"):
        fails.append("check rule %s did not pass" % rule)
if dmg.get("result") != "PASS" or dmg.get("glb_sha256") != glb_sha:
    fails.append("the damage tests did not pass, or are of another GLB")
if len({b["glb_sha256"] for b in rep["builds"]}) != 1 or rep["builds"][0]["glb_sha256"] != glb_sha \
        or len({b["build_info_sha256"] for b in rep["builds"]}) != 1:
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
material_manifest = {
    "asset": "oak_ob004.glb", "sha256": glb_sha, "bytes": len(raw),
    "revision": "OB004: OB003's background oak with new leaves on OB002's crown, after Codex's native review of OP007 at "
                "4f84fca (at the 31 degree tent view the background oak's foliage reads as rows of round coins beside "
                "OP007). The wood, the bark image, the bark material, the palette image, the foliage material and the "
                "supporting volumes are OB003's, byte for byte (check rules wood_unchanged, bark_unchanged, "
                "palette_unchanged, volumes_kept). OB003 and every other asset stay as they are. One reusable asset; "
                "it repeats on 16 nodes in the scene, with no per-instance copies.",
    "editable_source": {"file": "oak_ob004.blend", "sha256": sha(os.path.join(D, "oak_ob004.blend")),
                        "note": "exported on one thread with ../../ENV-004/scripts/export_glb.py it gives this GLB "
                                "byte for byte. A blend file is not byte-reproducible between saves; the GLB is."},
    "builder": {"script": "../scripts/build_oak_ob004.py", "from": info["from"], "seed": info["seed"]},
    "reproducibility": rep,
    "nodes": [n["name"] for n in gj["nodes"]],
    "triangles": tri | {"total": ver["triangles_total"], "ob003_total": R["budget"]["detail"]["ob003"]["total"]},
    "foliage_split": R["budget"]["detail"]["foliage_split"],
    "vertices_gltf": {k: v["vertices"] for k, v in ver["parts"].items()},
    "bounds_blender_zup_m": ver["bounds_blender_zup_m"], "bounds_godot_yup_m": ver["bounds_godot_yup_m"],
    "pivot": "OB001's to OB003's: on the ground under the trunk's foot; identity root; glTF +Y up; metres. Two mesh "
             "nodes under the root, no transforms (check rules parts and identity). Any yaw: nothing in the build "
             "knows a compass direction (check rule any_yaw and the eight yaw masks).",
    "contains_none_of": ["camera", "light", "collider", "rig", "animation", "script", "alpha", "billboard"],
    "leaves": {"build": {k: info[k] for k in ("leaves", "leaf_kinds", "leaves_with_underside", "leaf_tris_each",
                                              "units", "fill_leaves", "overlap_leaves",
                                              "leaves_laid_down_near_the_limits", "leaves_left_out", "leaf_tris")},
               "check": R["leaves"]["detail"]},
    "kept": {"wood": R["wood_unchanged"]["detail"], "bark": R["bark_unchanged"]["detail"],
             "palette": R["palette_unchanged"]["detail"], "volumes": R["volumes_kept"]["detail"]},
    "bounds": R["bounds"]["detail"],
    "clearance": R["clearance"]["detail"],
    "envelope": R["envelope"]["detail"],
    "any_yaw": R["any_yaw"]["detail"],
    "yaw_masks": {k: R[k]["detail"] for k in ("silhouette", "openings", "bare_volume")},
    "parameters": info["params"],
    "materials": {
        "oak_ob004_bark": {"parts": ["ENV003_Oak_OB004_Trunk (OB003's wood, unchanged)"], "gltf": mats["oak_ob004_bark"],
                           "note": "OB003's bark material and image, renamed; the image bytes and the factors are OB003's."},
        "oak_ob004_foliage": {"parts": ["ENV003_Oak_OB004_Foliage (OB002's supporting volumes, first 4,184 triangles, "
                                        "and the new leaves)"],
                              "gltf": mats["oak_ob004_foliage"],
                              "note": "OB003's (OB002's) material and 16 by 8 palette image, renamed; bytes and factors "
                                      "unchanged. Column = authored light (OB002's integer columns on the leaves), row = "
                                      "place along the leaf; glTF v 0.0625 at a leaf's tip and 0.9375 at its root, as "
                                      "OB002 (rule leaves). Opaque, single-sided, no alpha."}},
    "colour_encoding": "the images hold sRGB values as authored (unchanged from OB002).",
    "images": images,
    "provenance": "Built by the Claude production session with the Blender 3.5.1 scripts named under builder. The wood "
                  "and both materials are OB003's objects, appended from oak_ob003.blend; the layout and the supporting "
                  "volumes come from OB002's code with OB001's seed; the leaves are computed by build_oak_ob004.py "
                  "after OP007's leaf construction. No third-party mesh, texture, scan, generator output or purchased "
                  "asset is in the file. The approved reference was looked at and measured; no pixel of it is in the asset.",
    "licence": "Original work made for this project; it carries the repository's terms and no third-party licence.",
    "reports": {"verify_ob004.json": ver["result"], "check_ob004.json": chk["result"],
                "damage_ob004.json": "%d cases: control passes, %d damaged copies fail" % (len(dmg["cases"]), len(dmg["cases"]) - 1)},
}
json.dump(material_manifest, open(os.path.join(D, "oak_ob004_material_manifest.json"), "w"), indent=1)

rows, seen = [], {}
for n, role in PARTS.items():
    if n == "ob004_manifest.json":
        continue
    p = os.path.join(D, n)
    h = sha(p)
    if h in seen:
        fails.append("%s and %s hold the same bytes" % (n, seen[h]))
    seen[h] = n
    rows.append({"part": n, "role": role, "bytes": os.path.getsize(p), "sha256": h})
if fails:
    os.remove(os.path.join(D, "oak_ob004_material_manifest.json"))
    print("\n".join(fails))
    sys.exit(1)
json.dump({"packet": "ENV-003 background oak OB004", "glb_sha256": glb_sha, "parts": rows,
           "scripts": [{"script": n, "role": r, "sha256": sha(os.path.join(HERE, n))} for n, r in SCRIPTS.items()]},
          open(os.path.join(D, "ob004_manifest.json"), "w"), indent=1)
print("MANIFEST OK", len(rows), "parts,", len(SCRIPTS), "scripts")
