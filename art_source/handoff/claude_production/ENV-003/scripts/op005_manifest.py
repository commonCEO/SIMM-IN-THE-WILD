"""ENV-003 OP005 manifests (Fable). Run from the repo root when the packet is complete:

  python3 op005_manifest.py <oak_op005 dir>

Writes two files into <dir>:
  oak_op005_material_manifest.json  materials, images, counts, bounds and build facts, each read from the GLB,
                                    the build info or the reports
  op005_manifest.json               every named part of the packet with its role, size and sha256, and the
                                    scripts that made it
Stops with exit 1, writing neither file, if a named part is missing or appears twice, if a file in the packet has no
name here, if two parts hold the same bytes, if a report is not PASS or is of another GLB, if the build info does
not describe the delivered GLB (triangle counts), if the foliage is not OP004's or the wood above the cut is not
OP004's (check rules foliage_frozen and wood_kept), if the damage tests did not come out as recorded (the control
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
    "oak_op005.glb": "the asset: glTF binary, textures embedded",
    "oak_op005.blend": "editable source as the builder saved it",
    "oak_op005_build_info.json": "the builder's own counts, parameters, bark UV and bark image facts",
    "manifest_op005.json": "input of verify_prop.py: root, parts, materials, triangle limit",
    "verify_op005.json": "verify_prop.py report on the re-imported GLB",
    "check_op005.json": "check_op005.py report on the re-imported GLB and OP004's: trunk, roots, fork, clearance, legs, lower wood, grain, frozen foliage, kept wood",
    "reproducibility_op005.json": "two separate builds and exports and the sha256 of each GLB",
    "damage_op005.json": "damage_op005.py copies of the GLB and check_op005.py's result on each",
    "op005_measures.json": "op005_sheet.py measures: wood width on screen, wood colour against the painted trunk, wood frames",
    "oak_op005_material_manifest.json": "materials, images, counts and bounds (written by this script)",
    "OP005_NOTES.md": "notes: what was asked, what was built, measurements, checks, open points",
    "op005_comparison.png": "essential: comparison sheet: reference, OP004 and OP005 at native size, trunk windows x3, warm, clay, composition view",
    "op005_views.png": "OP004 against OP005 with the stand-ins: native, composition view, from behind, low view; colour, clay, warm",
    "op005_foot.png": "trunk and roots at 280 px per metre (shown at 210): OP004 against OP005 in four views",
    "op005_wood_clearance.png": "both trees' wood under one camera and their difference; clearance frames; leg and boot proxy",
    "renders/op005_frame_layout.json": "where the tree and the stand-ins stand in each frame, and the samples",
}
FRAMES = {}
for tree in ("op004", "op005"):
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
FRAMES["clear_front"] = ("OP005 clearance: level camera from the front, check figures at contact right and left", (900, 660))
FRAMES["clear_side"] = ("OP005 clearance: level camera from the side, check figures at contact back and front", (900, 660))
ESSENTIAL = ("op005_clay_native_bare", "op005_color_native_bare", "op005_clay_comp_bare", "op005_color_comp_bare")
for k, (role, size) in FRAMES.items():
    PARTS["renders/%s.png" % k] = ("essential: " if k in ESSENTIAL else "") + role
SCRIPTS = {
    "build_oak_op005.py": "builder: OP004's foliage and upper wood, new lower trunk and roots, bark UVs and bark image; writes the .blend and the build info",
    "build_oak_op002.py": "OP002's builder: the source of the trunk axis and of the bark image function, both copied into build_oak_op005.py",
    "../../ENV-004/scripts/export_glb.py": "one-thread GLB export of the saved .blend",
    "../../ENV-004/scripts/verify_prop.py": "re-import verifier",
    "check_op005.py": "OP005's own check",
    "damage_op005.py": "damaged copies of the GLB for the check",
    "render_oak_op005.py": "all frames",
    "op005_sheet.py": "measures and the four sheets",
    "op005_manifest.py": "this script",
}
SELF = ("oak_op005_material_manifest.json", "op005_manifest.json")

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

raw = open(os.path.join(D, "oak_op005.glb"), "rb").read()
glb_sha = hashlib.sha256(raw).hexdigest()
info, ver, chk, meas, rep, dmg = (load("oak_op005_build_info.json"), load("verify_op005.json"), load("check_op005.json"),
                                  load("op005_measures.json"), load("reproducibility_op005.json"), load("damage_op005.json"))
for name, r_ in (("verify_op005.json", ver), ("check_op005.json", chk)):
    if r_.get("result") != "PASS":
        fails.append("%s is not PASS" % name)
    if r_.get("sha256") != glb_sha:
        fails.append("%s is a report of another GLB" % name)
tri = {k: v["triangles"] for k, v in ver["parts"].items()}
if (tri.get("ENV003_Oak_OP005_Trunk"), tri.get("ENV003_Oak_OP005_Foliage")) != (info["trunk_tris"], info["foliage_tris"]):
    fails.append("oak_op005_build_info.json counts %d and %d triangles; the GLB has %s" % (info["trunk_tris"], info["foliage_tris"], tri))
for rule in ("foliage_frozen", "wood_kept"):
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
    "asset": "oak_op005.glb", "sha256": glb_sha, "bytes": len(raw),
    "revision": "OP005: OP004's oak with a new lower trunk, root flare, roots and bark grain, after Codex's brief at "
                "ab25ce5. The foliage is OP004's (check rule foliage_frozen); the wood whose faces lie at 1.30 m or "
                "higher is OP004's (rule wood_kept: positions, normals and, from 1.80 m up, UVs); the wood below is new. "
                "OP004 and every other asset stay as they are.",
    "editable_source": {"file": "oak_op005.blend", "sha256": sha(os.path.join(D, "oak_op005.blend")),
                        "note": "exported on one thread with ../../ENV-004/scripts/export_glb.py it gives this GLB "
                                "byte for byte. A blend file is not byte-reproducible between saves; the GLB is."},
    "builder": {"script": "../scripts/build_oak_op005.py", "from": info["from"]},
    "reproducibility": rep,
    "nodes": [n["name"] for n in gj["nodes"]],
    "triangles": tri | {"total": ver["triangles_total"]},
    "vertices_gltf": {k: v["vertices"] for k, v in ver["parts"].items()},
    "bounds_blender_zup_m": ver["bounds_blender_zup_m"], "bounds_godot_yup_m": ver["bounds_godot_yup_m"],
    "pivot": "OP002's to OP004's: on the ground under the trunk's foot; identity root; glTF +Y up; front towards Godot +Z; "
             "metres. Collision and placement are as OP004's: the roots reach further (check rule footprint) but stay "
             "under the crown.",
    "contains_none_of": ["camera", "light", "collider", "rig", "animation", "script"],
    "foliage_frozen": R["foliage_frozen"]["detail"],
    "wood_kept": R["wood_kept"]["detail"],
    "lower_wood": {"build": {k: info[k] for k in ("kept_wood", "new_wood", "open_edges", "top_cut")},
                   "check": R["lower_wood"]["detail"]},
    "trunk": {"slices": R["trunk"]["detail"]["slices"], "width_at_knee_m": R["trunk"]["detail"]["width_at_knee_m"],
              "roots": R["roots"]["detail"], "fork": R["fork"]["detail"], "footprint": R["footprint"]["detail"]},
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
        "oak_op005_bark": {"parts": ["ENV003_Oak_OP005_Trunk (OP004's wood from 1.30 m up: trunk, limbs, boughs and twigs; "
                                     "a new trunk, flare and six roots below)"],
                           "gltf": mats["oak_op005_bark"], "image_mean_srgb": col["bark_mean"],
                           "image": info["bark_image"],
                           "note": "OP002's bark image function with a new foot: the earth band at the foot 0.40 over "
                                   "0.06 m (OP004: 0.45 over 0.16 m) and an extra wander of the grain in the lowest "
                                   "0.5 m. Rows 0 to 117 of 1024 change (0 to 0.484 m of wood); with OP004's values the "
                                   "same code gives OP004's image byte for byte."},
        "oak_op005_foliage": {"parts": ["ENV003_Oak_OP005_Foliage (OP004's leaves and supporting volumes, unchanged)"],
                              "gltf": mats["oak_op005_foliage"],
                              "note": "OP004's material and palette image, renamed; geometry, normals, UVs, colours and "
                                      "texels equal to OP004's (rule foliage_frozen). The encoding is described in "
                                      "../oak_op004/oak_op004_material_manifest.json."}},
    "colour_encoding": "the images hold sRGB values as authored (check rule colours, kept from OP001 to OP004).",
    "images": images,
    "provenance": "Built by the Claude production session with the Blender 3.5.1 scripts named under builder. The "
                  "foliage and the upper wood are OP004's objects, appended from oak_op004.blend; the lower trunk and "
                  "roots are computed by build_oak_op005.py from a distance field along OP002's trunk axis; the bark "
                  "image is computed by OP002's function with a new foot. No third-party mesh, texture, scan, generator "
                  "output or purchased asset is in the file. The approved reference was looked at and measured; no pixel "
                  "of it is in the asset.",
    "licence": "Original work made for this project; it carries the repository's terms and no third-party licence.",
    "reports": {"verify_op005.json": ver["result"], "check_op005.json": chk["result"],
                "damage_op005.json": "%d cases: control passes, %d damaged copies fail" % (len(cases), len(cases) - 1)},
}
json.dump(material_manifest, open(os.path.join(D, "oak_op005_material_manifest.json"), "w"), indent=1)

rows, seen = [], {}
for n, role in PARTS.items():
    if n == "op005_manifest.json":
        continue
    p = os.path.join(D, n)
    h = sha(p)
    if h in seen:
        fails.append("%s and %s hold the same bytes" % (n, seen[h]))
    seen[h] = n
    rows.append({"part": n, "role": role, "bytes": os.path.getsize(p), "sha256": h})
if fails:
    os.remove(os.path.join(D, "oak_op005_material_manifest.json"))
    print("\n".join(fails))
    sys.exit(1)
json.dump({"packet": "ENV-003 oak OP005", "glb_sha256": glb_sha, "parts": rows,
           "scripts": [{"script": n, "role": r, "sha256": sha(os.path.join(HERE, n))} for n, r in SCRIPTS.items()]},
          open(os.path.join(D, "op005_manifest.json"), "w"), indent=1)
print("MANIFEST OK", len(rows), "parts,", len(SCRIPTS), "scripts")
