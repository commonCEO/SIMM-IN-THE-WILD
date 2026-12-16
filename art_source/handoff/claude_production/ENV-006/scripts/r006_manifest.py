"""ENV-006 R006 packet manifest (Fable). Run when the packet is complete:

  python3 r006_manifest.py <rock_r006 dir>

Writes r006_manifest.json into <dir>: every named part of the packet with its role, size and sha256, and the scripts
that made it. Stops with exit 1, writing nothing, if a named part is missing, if a file in the packet has no name here,
if two parts hold the same bytes, if a report is not PASS, if a report, the material manifest, the frames or the
reproducibility record or the coverage report are of another GLB than the one delivered, if the frames, the coverage
report and the check used another R005 file,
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
    "rock_r006.glb": "the asset: glTF binary, textures embedded",
    "rock_r006.blend": "editable source as the builder saved it",
    "rock_r006_build_info.json": "the builder's own counts, bounds, the fit held from R005, planes, seams, tufts, carpet "
                                 "patches and thickness, and paint coverage",
    "manifest_r006.json": "input of verify_prop.py: root, parts, materials, triangle limit, target bounds",
    "verify_r006.json": "verify_prop.py report on the re-imported GLB",
    "check_r006.json": "check_r006.py report from the GLB files of R006 and R005: parts, budget, envelope against R005, "
                       "the stone preserved from R005 (triangles, positions and normals), materials and embedded "
                       "textures, UVs, normals and tangents, no light direction in the stone albedo, grounded foot; "
                       "and the moss and stone measures of both, reported",
    "coverage_r006.json": "r006_coverage.py report: projected stone and moss pixels of R005 and R006 in the native, "
                          "composition and reverse views at 112.5 and 300 px per metre, moss share overall and in the "
                          "top 40 % of the height",
    "reproducibility_r006.json": "a second build from the script into an empty folder: the same GLB byte for byte",
    "rock_r006_material_manifest.json": "materials, images, paint colours and the changes from R005 "
                                        "(r006_material_manifest.py)",
    "R006_NOTES.md": "notes: what was asked, what was built, measurements, checks, issues, provenance, next action",
    "r006_sheet_views.png": "the comparison sheet: the reference's boulder beside R005 and R006 close up, the play-size "
                            "row at 112.5 px per metre with the reference scaled to it, the same at three times, the "
                            "coverage ID maps with their moss shares, and the pairs in the native, composition, "
                            "reverse, side and low views",
    "r006_sheet_close.png": "R005 and R006 close up in clay, colour and warm light, front and back",
    "renders/r006_frame_layout.json": "scale, size and each rock's pivot pixel in every frame of render_rock_r006.py, "
                                      "the samples and the GLBs' hashes",
}
# The packet holds the frames a review needs on their own; the other frames of render_rock_r006.py are inside the two
# sheets and are not stored a second time. The full set is committed when Codex accepts a version as a baseline.
FRAMES = {
    "pair_color_native": ("essential: R005 and R006 in the native projection (39.8 degrees down), colour, neutral light", (1000, 520)),
    "pair_clay_native": ("essential: the same in clay", (1000, 520)),
    "pair_color_comp": ("essential: alternate view, the composition view (35.7 degrees down, 12 degrees of yaw), colour", (1000, 520)),
    "pair_clay_comp": ("essential: alternate view, clay", (1000, 520)),
    "play_color_native": ("R005 and R006 at play size, 112.5 px per metre, native projection, colour, with a 2 m ruler", (520, 300)),
    "play_color_comp": ("the same in the composition view", (520, 300)),
    "r006_color_close": ("R006 alone at 600 px per metre, composition view, colour", (760, 560)),
}
PARTS.update({"renders/%s.png" % k: v[0] for k, v in FRAMES.items()})
COVER = {}
for r in ("r005", "r006"):
    for v, vn in (("native", "native"), ("comp", "composition"), ("reverse", "reverse")):
        COVER["coverage/%s_%s.png" % (r, v)] = ("ID map of %s in the %s view at 300 px per metre: stone red, moss green" % (r.upper(), vn), (1000, 600))
        COVER["coverage/%s_%s_112.png" % (r, v)] = ("the same at 112.5 px per metre", (375, 225))
PARTS.update({k: v[0] for k, v in COVER.items()})
SCRIPTS = {
    "build_rock_r006.py": "builder: field, mesh, decimation, UVs, bakes and paint; writes the .blend and the build info",
    "../../ENV-004/scripts/export_glb.py": "one-thread GLB export of the saved .blend",
    "../../ENV-004/scripts/verify_prop.py": "re-import verifier",
    "check_r006.py": "R006's own check from the GLB files (self-contained: Python, numpy, PIL)",
    "r006_material_manifest.py": "the material manifest",
    "r006_coverage.py": "projected coverage by part and the ID maps",
    "render_rock_r006.py": "all frames",
    "r006_sheet.py": "the two sheets",
    "r006_manifest.py": "this script",
}
SELF = ("r006_manifest.json",)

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

glb_sha = sha(os.path.join(D, "rock_r006.glb"))
info, ver, chk = load("rock_r006_build_info.json"), load("verify_r006.json"), load("check_r006.json")
lay, rpr, mm = load("renders/r006_frame_layout.json"), load("reproducibility_r006.json"), load("rock_r006_material_manifest.json")
cov = load("coverage_r006.json")["rocks"]
if ver.get("result") != "PASS":
    fails.append("verify_r006.json is not PASS")
if ver.get("sha256") != glb_sha:
    fails.append("verify_r006.json is a report of another GLB")
if chk.get("result") != "PASS":
    fails.append("check_r006.json is not PASS")
if chk.get("glb_sha256") != glb_sha:
    fails.append("check_r006.json is a report of another GLB")
for rule, r in chk.get("rules", {}).items():
    if not r.get("pass"):
        fails.append("check rule %s is not PASS" % rule)
if mm.get("sha256") != glb_sha:
    fails.append("rock_r006_material_manifest.json describes another GLB")
if lay.get("glb_sha256", {}).get("r006") != glb_sha:
    fails.append("renders/r006_frame_layout.json is of another GLB")
if lay.get("glb_sha256", {}).get("r005") != chk.get("r005_glb_sha256"):
    fails.append("the frames used another R005 than the check")
if cov.get("r006", {}).get("glb_sha256") != glb_sha:
    fails.append("coverage_r006.json is of another GLB")
if cov.get("r005", {}).get("glb_sha256") != chk.get("r005_glb_sha256"):
    fails.append("the coverage used another R005 than the check")
if rpr.get("glb_sha256") != glb_sha or rpr.get("second_build_glb_sha256") != glb_sha or not rpr.get("identical"):
    fails.append("reproducibility_r006.json does not show this GLB built twice")
tri = {k: v["triangles"] for k, v in ver["parts"].items()}
built = {k: v["tris"] for k, v in info["parts"].items()}
if tri != built:
    fails.append("rock_r006_build_info.json counts %s triangles; the GLB has %s" % (built, tri))
for k, (role, size) in FRAMES.items():
    im = Image.open(os.path.join(D, "renders", k + ".png"))
    if im.size != size:
        fails.append("renders/%s.png has size %s, not %s" % (k, im.size, size))
for k, (role, size) in COVER.items():
    im = Image.open(os.path.join(D, k))
    if im.size != size:
        fails.append("%s has size %s, not %s" % (k, im.size, size))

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
json.dump({"packet": "ENV-006 rock R006", "glb_sha256": glb_sha, "parts": rows,
           "scripts": [{"script": n, "role": r, "sha256": sha(os.path.join(HERE, n))} for n, r in SCRIPTS.items()]},
          open(os.path.join(D, "r006_manifest.json"), "w"), indent=1)
print("MANIFEST OK", len(rows), "parts,", len(SCRIPTS), "scripts")
