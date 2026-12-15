"""ENV-006 R005 packet manifest (Fable). Run when the packet is complete:

  python3 r005_manifest.py <rock_r005 dir>

Writes r005_manifest.json into <dir>: every named part of the packet with its role, size and sha256, and the scripts
that made it. Stops with exit 1, writing nothing, if a named part is missing, if a file in the packet has no name here,
if two parts hold the same bytes, if a report is not PASS, if a report, the material manifest, the frames or the
reproducibility record are of another GLB than the one delivered, if the frames and the check used another R003 file,
if the build info does not describe the delivered GLB (triangles per part), or if a frame has an unexpected size.
"""
import hashlib
import json
import os
import sys

from PIL import Image

D = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
load = lambda n: json.load(open(os.path.join(D, n)))

PARTS = {
    "rock_r005.glb": "the asset: glTF binary, textures embedded",
    "rock_r005.blend": "editable source as the builder saved it",
    "rock_r005_build_info.json": "the builder's own counts, bounds, fit, planes, seams, clumps and paint coverage",
    "manifest_r005.json": "input of verify_prop.py: root, parts, materials, triangle limit, target bounds",
    "verify_r005.json": "verify_prop.py report on the re-imported GLB",
    "check_r005.json": "check_r005.py report from the GLB files of R005 and R003: parts, budget, envelope against R003, "
                       "materials and embedded textures, UVs, normals and tangents, no light direction in the stone "
                       "albedo, grounded foot; and the moss and stone measures of both, reported",
    "reproducibility_r005.json": "a second build from the script into an empty folder: the same GLB byte for byte",
    "rock_r005_material_manifest.json": "materials, images, paint colours and the changes from R003 "
                                        "(r005_material_manifest.py)",
    "R005_NOTES.md": "notes: what was asked, what was built, measurements, checks, issues, provenance, next action",
    "r005_sheet_views.png": "the comparison sheet: the reference's boulder beside R003 and R005 close up, the play-size "
                            "row at 112.5 px per metre with the reference scaled to it, the same at three times, and "
                            "the pairs in the native, composition, reverse, side and low views",
    "r005_sheet_close.png": "R003 and R005 close up in clay, colour and warm light, front and back",
    "renders/r005_frame_layout.json": "scale, size and each rock's pivot pixel in every frame of render_rock_r005.py, "
                                      "the samples and the GLBs' hashes",
}
# The packet holds the frames a review needs on their own; the other frames of render_rock_r005.py are inside the two
# sheets and are not stored a second time. The full set is committed when Codex accepts a version as a baseline.
FRAMES = {
    "pair_color_native": ("essential: R003 and R005 in the native projection (39.8 degrees down), colour, neutral light", (1000, 520)),
    "pair_clay_native": ("essential: the same in clay", (1000, 520)),
    "pair_color_comp": ("essential: alternate view, the composition view (35.7 degrees down, 12 degrees of yaw), colour", (1000, 520)),
    "pair_clay_comp": ("essential: alternate view, clay", (1000, 520)),
    "play_color_native": ("R003 and R005 at play size, 112.5 px per metre, native projection, colour, with a 1 m ruler", (520, 300)),
    "play_color_comp": ("the same in the composition view", (520, 300)),
    "r005_color_close": ("R005 alone at 600 px per metre, composition view, colour", (760, 560)),
}
PARTS.update({"renders/%s.png" % k: v[0] for k, v in FRAMES.items()})
SCRIPTS = {
    "build_rock_r005.py": "builder: field, mesh, decimation, UVs, bakes and paint; writes the .blend and the build info",
    "../../ENV-004/scripts/export_glb.py": "one-thread GLB export of the saved .blend",
    "../../ENV-004/scripts/verify_prop.py": "re-import verifier",
    "check_r005.py": "R005's own check from the GLB files (self-contained: Python, numpy, PIL)",
    "r005_material_manifest.py": "the material manifest",
    "render_rock_r005.py": "all frames",
    "r005_sheet.py": "the two sheets",
    "r005_manifest.py": "this script",
}
SELF = ("r005_manifest.json",)

fails = []
have = sorted(os.path.relpath(os.path.join(r, f), D) for r, _, fs in os.walk(D) for f in fs)
for n in PARTS:
    if n not in have:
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

glb_sha = sha(os.path.join(D, "rock_r005.glb"))
info, ver, chk = load("rock_r005_build_info.json"), load("verify_r005.json"), load("check_r005.json")
lay, rpr, mm = load("renders/r005_frame_layout.json"), load("reproducibility_r005.json"), load("rock_r005_material_manifest.json")
if ver.get("result") != "PASS":
    fails.append("verify_r005.json is not PASS")
if ver.get("sha256") != glb_sha:
    fails.append("verify_r005.json is a report of another GLB")
if chk.get("result") != "PASS":
    fails.append("check_r005.json is not PASS")
if chk.get("glb_sha256") != glb_sha:
    fails.append("check_r005.json is a report of another GLB")
for rule, r in chk.get("rules", {}).items():
    if not r.get("pass"):
        fails.append("check rule %s is not PASS" % rule)
if mm.get("sha256") != glb_sha:
    fails.append("rock_r005_material_manifest.json describes another GLB")
if lay.get("glb_sha256", {}).get("r005") != glb_sha:
    fails.append("renders/r005_frame_layout.json is of another GLB")
if lay.get("glb_sha256", {}).get("r003") != chk.get("r003_glb_sha256"):
    fails.append("the frames used another R003 than the check")
if rpr.get("glb_sha256") != glb_sha or rpr.get("second_build_glb_sha256") != glb_sha or not rpr.get("identical"):
    fails.append("reproducibility_r005.json does not show this GLB built twice")
tri = {k: v["triangles"] for k, v in ver["parts"].items()}
built = {k: v["tris"] for k, v in info["parts"].items()}
if tri != built:
    fails.append("rock_r005_build_info.json counts %s triangles; the GLB has %s" % (built, tri))
for k, (role, size) in FRAMES.items():
    im = Image.open(os.path.join(D, "renders", k + ".png"))
    if im.size != size:
        fails.append("renders/%s.png has size %s, not %s" % (k, im.size, size))

rows, seen = [], {}
for n, role in PARTS.items():
    p = os.path.join(D, n)
    h = sha(p)
    if h in seen:
        fails.append("%s and %s hold the same bytes" % (n, seen[h]))
    seen[h] = n
    rows.append({"part": n, "role": role, "bytes": os.path.getsize(p), "sha256": h})
if fails:
    print("\n".join(fails))
    sys.exit(1)
json.dump({"packet": "ENV-006 rock R005", "glb_sha256": glb_sha, "parts": rows,
           "scripts": [{"script": n, "role": r, "sha256": sha(os.path.join(HERE, n))} for n, r in SCRIPTS.items()]},
          open(os.path.join(D, "r005_manifest.json"), "w"), indent=1)
print("MANIFEST OK", len(rows), "parts,", len(SCRIPTS), "scripts")
