"""ENV-003 OP007 manifests (Fable). Run from the repo root when the packet is complete:

  python3 op007_manifest.py <oak_op007 dir>

Writes two files into <dir>:
  oak_op007_material_manifest.json  materials, images, counts, bounds and build facts, each read from the GLB,
                                    the build info or the reports
  op007_manifest.json               every named part of the packet with its role, size and sha256, and the
                                    scripts that made it
Stops with exit 1, writing neither file, if a named part is missing or appears twice, if a file in the packet has no
name here, if two parts hold the same bytes, if a report is not PASS or is of another GLB, if the build info does
not describe the delivered GLB (triangle counts) or was not built from OP006's delivered .blend, if the check was not
run against OP006's delivered GLB, if a rule on the kept parts or the limits did not pass (wood_unchanged,
bark_unchanged, palette_unchanged, volumes_kept, budget, bounds, clearance, tent_gap), if the damage tests did not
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
    "oak_op007.glb": "the asset: glTF binary, textures embedded",
    "oak_op007.blend": "editable source as the builder saved it",
    "oak_op007_build_info.json": "the builder's own counts, parameters, bounds, palette and leaf counts",
    "manifest_op007.json": "input of verify_prop.py: root, parts, materials, triangle limit",
    "verify_op007.json": "verify_prop.py report on the re-imported GLB",
    "check_op007.json": "check_op007.py report: parts, transforms, unchanged wood, bark and palette, kept volumes, leaves, triangle count, bounds, clearance, tent gap, fork and openings in the masks",
    "reproducibility_op007.json": "two separate builds and exports and the sha256 of each GLB and build info",
    "damage_op007.json": "damage_op007.py: damaged copies of the GLB and check_op007.py's result on each",
    "op007_measures.json": "op007_sheet.py measures: foliage colour, fine contrast and broad light against OP006 and the painted oak, wood frames, figures from the check",
    "oak_op007_material_manifest.json": "materials, images, counts and bounds (written by this script)",
    "OP007_NOTES.md": "notes: what was asked, what was built, measurements, checks, open points",
    "op007_comparison.png": "essential: comparison sheet: reference, OP006 and OP007 at play size in the front view, the crown x3 beside the reference's oak, warm, clay, 31 degree view",
    "op007_views.png": "OP006 against OP007 from behind and from below, colour and clay",
    "op007_close.png": "close up at 600 px per metre: lowest front cluster (front, leaf profile, below) and left low cluster; colour, warm, clay",
    "renders/op007_frame_layout.json": "where the tree and the stand-ins stand in each frame, and the samples",
}
FRAMES = {}
for tree in ("op006", "op007"):
    T = tree.upper()
    for view, vn in (("front", "front view (play size)"), ("side31", "31 degree view")):
        for kind in ("clay", "color", "warm"):
            FRAMES["%s_%s_%s" % (tree, kind, view)] = ("%s, %s, %s, with stand-ins, 112.5 px per metre" % (T, kind, vn), (900, 600))
        FRAMES["mask_%s_%s" % (tree, view)] = ("%s, %s: wood red, leaves green, volume blue (for the check)" % (T, vn), (900, 600))
    for view, vn in (("reverse", "from behind, with stand-ins"), ("under", "from below, tree alone")):
        for kind in ("clay", "color"):
            FRAMES["%s_%s_%s" % (tree, kind, view)] = ("%s, %s, %s, 112.5 px per metre" % (T, kind, vn), (900, 600))
    for view in ("front", "profile", "left", "under"):
        for kind in ("clay", "color", "warm"):
            FRAMES["close_%s_%s_%s" % (tree, kind, view)] = ("%s, %s, close %s, 600 px per metre" % (T, kind, view), (640, 480))
    FRAMES["wood_%s" % tree] = ("%s's trunk alone with its bark, 300 px per metre" % T, (600, 800))
ESSENTIAL = ("op007_clay_front", "op007_color_front", "op007_clay_side31", "op007_color_side31")
for k, (role, size) in FRAMES.items():
    PARTS["renders/%s.png" % k] = ("essential: " if k in ESSENTIAL else "") + role
SCRIPTS = {
    "build_oak_op007.py": "builder: OP006's wood appended unchanged, OP004's layout and supporting volumes, new leaves; writes the .blend and the build info",
    "build_oak_op004.py": "OP004's builder, the source of the layout, volume, light and palette code copied into build_oak_op007.py (kept for the diff)",
    "../../ENV-004/scripts/export_glb.py": "one-thread GLB export of the saved .blend",
    "../../ENV-004/scripts/verify_prop.py": "re-import verifier",
    "check_op007.py": "OP007's own check (plain Python on the GLB bytes and the mask frames)",
    "damage_op007.py": "damaged copies of the GLB for the check",
    "render_oak_op007.py": "all frames",
    "op007_sheet.py": "measures and the three sheets",
    "op007_manifest.py": "this script",
}
SELF = ("oak_op007_material_manifest.json", "op007_manifest.json")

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

raw = open(os.path.join(D, "oak_op007.glb"), "rb").read()
glb_sha = hashlib.sha256(raw).hexdigest()
info, ver, chk, meas, rep, dmg = (load("oak_op007_build_info.json"), load("verify_op007.json"), load("check_op007.json"),
                                  load("op007_measures.json"), load("reproducibility_op007.json"), load("damage_op007.json"))
for name, r_ in (("verify_op007.json", ver), ("check_op007.json", chk)):
    if r_.get("result") != "PASS":
        fails.append("%s is not PASS" % name)
    if r_.get("sha256") != glb_sha:
        fails.append("%s is a report of another GLB" % name)
tri = {k: v["triangles"] for k, v in ver["parts"].items()}
if (tri.get("ENV003_Oak_OP007_Trunk"), tri.get("ENV003_Oak_OP007_Foliage")) != (info["trunk_tris"], info["foliage_tris"]):
    fails.append("oak_op007_build_info.json counts %d and %d triangles; the GLB has %s" % (info["trunk_tris"], info["foliage_tris"], tri))
op006_blend, op006_glb = os.path.join(D, "..", "oak_op006", "oak_op006.blend"), os.path.join(D, "..", "oak_op006", "oak_op006.glb")
if info["from"]["sha256"] != sha(op006_blend):
    fails.append("the build info's source is not OP006's delivered .blend")
if chk.get("op006_sha256") != sha(op006_glb):
    fails.append("check_op007.json was not run against OP006's delivered GLB")
if chk.get("build_info_sha256") != sha(os.path.join(D, "oak_op007_build_info.json")):
    fails.append("check_op007.json read another build info")
for rule in ("wood_unchanged", "bark_unchanged", "palette_unchanged", "volumes_kept", "budget", "bounds", "clearance", "tent_gap"):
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
    "asset": "oak_op007.glb", "sha256": glb_sha, "bytes": len(raw),
    "revision": "OP007: OP006's oak with new leaves on OP004's crown, after Codex's native review at 5431a4e (rows of flat "
                "rounded scales below the bright crests and on the lower outer lobes). The wood, the bark image, the bark "
                "material, the palette image, the foliage material and the supporting volumes are OP006's, byte for byte "
                "(check rules wood_unchanged, bark_unchanged, palette_unchanged, volumes_kept). OP006 and every other "
                "asset stay as they are.",
    "editable_source": {"file": "oak_op007.blend", "sha256": sha(os.path.join(D, "oak_op007.blend")),
                        "note": "exported on one thread with ../../ENV-004/scripts/export_glb.py it gives this GLB "
                                "byte for byte. A blend file is not byte-reproducible between saves; the GLB is."},
    "builder": {"script": "../scripts/build_oak_op007.py", "from": info["from"], "seed": info["seed"]},
    "reproducibility": rep,
    "nodes": [n["name"] for n in gj["nodes"]],
    "triangles": tri | {"total": ver["triangles_total"], "op006_total": R["budget"]["detail"]["op006"]["total"]},
    "foliage_split": R["budget"]["detail"]["foliage_split"],
    "vertices_gltf": {k: v["vertices"] for k, v in ver["parts"].items()},
    "bounds_blender_zup_m": ver["bounds_blender_zup_m"], "bounds_godot_yup_m": ver["bounds_godot_yup_m"],
    "pivot": "OP002's to OP006's: on the ground under the trunk's foot; identity root; glTF +Y up; front towards Godot +Z; "
             "metres. Two mesh nodes under the root, no transforms (check rules parts and identity).",
    "contains_none_of": ["camera", "light", "collider", "rig", "animation", "script"],
    "leaves": {"build": {k: info[k] for k in ("leaves", "units", "fill_leaves", "overlap_leaves", "edge_leaves",
                                              "leaves_laid_down_near_the_limits", "leaves_left_out", "leaf_tris")},
               "check": R["leaves"]["detail"]},
    "kept": {"wood": R["wood_unchanged"]["detail"], "bark": R["bark_unchanged"]["detail"],
             "palette": R["palette_unchanged"]["detail"], "volumes": R["volumes_kept"]["detail"]},
    "bounds": R["bounds"]["detail"],
    "clearance": R["clearance"]["detail"],
    "tent_gap": R["tent_gap"]["detail"],
    "masks": R["fork_seen"]["detail"]["masks"],
    "parameters": info["params"],
    "materials": {
        "oak_op007_bark": {"parts": ["ENV003_Oak_OP007_Trunk (OP006's wood, unchanged)"], "gltf": mats["oak_op007_bark"],
                           "note": "OP006's bark material and image, renamed; the image bytes and the factors are OP006's."},
        "oak_op007_foliage": {"parts": ["ENV003_Oak_OP007_Foliage (OP006's supporting volumes, first 14,063 triangles, "
                                        "and the new leaves)"],
                              "gltf": mats["oak_op007_foliage"],
                              "note": "OP006's material and 16 by 8 palette image, renamed; bytes and factors unchanged. "
                                      "Column = authored light (1 to 15), row = place along the leaf; glTF v 0.0625 at "
                                      "a leaf's tip and 0.9375 at its root, as OP004 to OP006 (rule leaves). The "
                                      "encoding is described in ../oak_op004/oak_op004_material_manifest.json. Godot's "
                                      "satin shader mixes 41.5 percent local pigment over these UVs (Codex)."}},
    "colour_encoding": "the images hold sRGB values as authored (unchanged from OP004).",
    "images": images,
    "provenance": "Built by the Claude production session with the Blender 3.5.1 scripts named under builder. The wood "
                  "and both materials are OP006's objects, appended from oak_op006.blend; the layout and the supporting "
                  "volumes come from OP004's code with OP004's seed; the leaves are computed by build_oak_op007.py. No "
                  "third-party mesh, texture, scan, generator output or purchased asset is in the file. The approved "
                  "reference was looked at and measured; no pixel of it is in the asset.",
    "licence": "Original work made for this project; it carries the repository's terms and no third-party licence.",
    "reports": {"verify_op007.json": ver["result"], "check_op007.json": chk["result"],
                "damage_op007.json": "%d cases: control passes, %d damaged copies fail" % (len(dmg["cases"]), len(dmg["cases"]) - 1)},
}
json.dump(material_manifest, open(os.path.join(D, "oak_op007_material_manifest.json"), "w"), indent=1)

rows, seen = [], {}
for n, role in PARTS.items():
    if n == "op007_manifest.json":
        continue
    p = os.path.join(D, n)
    h = sha(p)
    if h in seen:
        fails.append("%s and %s hold the same bytes" % (n, seen[h]))
    seen[h] = n
    rows.append({"part": n, "role": role, "bytes": os.path.getsize(p), "sha256": h})
if fails:
    os.remove(os.path.join(D, "oak_op007_material_manifest.json"))
    print("\n".join(fails))
    sys.exit(1)
json.dump({"packet": "ENV-003 oak OP007", "glb_sha256": glb_sha, "parts": rows,
           "scripts": [{"script": n, "role": r, "sha256": sha(os.path.join(HERE, n))} for n, r in SCRIPTS.items()]},
          open(os.path.join(D, "op007_manifest.json"), "w"), indent=1)
print("MANIFEST OK", len(rows), "parts,", len(SCRIPTS), "scripts")
