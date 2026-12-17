"""ENV-004 T006 packet manifest (Fable). Plain Python, no Blender. Run once the packet is complete:

  python3 t006_manifest.py <tent_t006 dir>

Writes <dir>/t006_manifest.json and exits 1 if anything below fails:
  - parts: the GLB's mesh nodes must be exactly the three named parts under ENV004_Tent_T006, each once (fails on a
    missing, duplicate or extra part, or a part under another parent), with T005's materials per part;
  - the GLB hash must be the one that verify_t006.json, check_t006.json, the frame layout, the material manifest and
    both clean builds name (reproducibility_t006.json, which also records that tent_t006.blend re-exported on one
    thread gives the same GLB), and verify, the preservation and texel check, the doorway gate
    (t006_view_stats.json), reproducibility and the overlap rule (Canvas/Poles 0, Canvas/Vine 0) must have passed;
  - every packet file is listed with its sha256 and size, and every script the packet was made with is listed with
    its sha256 (the scripts folder is ../scripts).
Also records pivot and axes, provenance and licence.
"""
import hashlib, json, os, struct, sys

D = sys.argv[1]
SC = os.path.join(D, "..", "scripts")
ROOT = "ENV004_Tent_T006"
PARTS = {"Canvas": ["tent_canvas"], "Poles": ["tent_canvas", "tent_wood"], "Vine": ["tent_leaf"]}
SCRIPTS = ["build_tent_t006.py", "t006_blend.py", "export_glb.py", "verify_prop.py", "check_overlaps.py",
           "check_t006.py", "render_tent_t006.py", "t006_sheet.py", "t006_material_manifest.py", "t006_manifest.py"]
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
fails = []

glb = os.path.join(D, "tent_t006.glb")
raw = open(glb, "rb").read()
gsha = hashlib.sha256(raw).hexdigest()
j = json.loads(raw[20:20 + struct.unpack_from("<I", raw, 12)[0]])
nodes = j["nodes"]
names = [n["name"] for n in nodes]
roots = [i for i in j["scenes"][j.get("scene", 0)]["nodes"]]
if [names[i] for i in roots] != [ROOT]:
    fails.append("scene roots %s, expected [%s]" % ([names[i] for i in roots], ROOT))
root_children = set(nodes[roots[0]].get("children", [])) if roots else set()
mesh_nodes = [i for i, n in enumerate(nodes) if "mesh" in n]
parts = {}
for p, mats in PARTS.items():
    want = "%s_%s" % (ROOT, p)
    hits = [i for i in mesh_nodes if names[i] == want]
    if len(hits) != 1:
        fails.append("part %s found %d times" % (want, len(hits)))
        continue
    i = hits[0]
    if i not in root_children:
        fails.append("part %s is not a child of %s" % (want, ROOT))
    got = sorted({j["materials"][q["material"]]["name"] for q in j["meshes"][nodes[i]["mesh"]]["primitives"]})
    if got != sorted(mats):
        fails.append("part %s materials %s, expected %s" % (want, got, sorted(mats)))
    parts[want] = {"materials": got, "mesh": j["meshes"][nodes[i]["mesh"]]["name"]}
extra = [names[i] for i in mesh_nodes if names[i] not in ["%s_%s" % (ROOT, p) for p in PARTS]]
if extra:
    fails.append("extra mesh nodes %s" % extra)
for k in ("cameras", "animations", "skins"):
    if j.get(k):
        fails.append("GLB has %s" % k)
if j.get("extensions", {}).get("KHR_lights_punctual"):
    fails.append("GLB has lights")

ver = json.load(open(os.path.join(D, "verify_t006.json")))
chk = json.load(open(os.path.join(D, "check_t006.json")))
ovl = json.load(open(os.path.join(D, "overlaps_t006.json")))
lay = json.load(open(os.path.join(D, "renders", "t006_frame_layout.json")))
mm = json.load(open(os.path.join(D, "tent_t006_material_manifest.json")))
vst = json.load(open(os.path.join(D, "t006_view_stats.json")))
rpr = json.load(open(os.path.join(D, "reproducibility_t006.json")))
bi = json.load(open(os.path.join(D, "tent_t006_build_info.json")))
for what, h in (("verify", ver.get("sha256")), ("material manifest", mm.get("sha256")),
                ("frame layout", lay["glb_sha256"]["t006"]), ("check", chk.get("t006_glb_sha256")),
                ("build info", bi.get("tent_t006.glb")), ("reproducibility build a", rpr["build_a"]["glb_sha256"]),
                ("reproducibility build b", rpr["build_b"]["glb_sha256"]),
                ("blend re-export", rpr["blend_reexport_glb_sha256"])):
    if h != gsha:
        fails.append("%s names another GLB (%s)" % (what, h))
if ver.get("result") != "PASS":
    fails.append("verify did not pass")
if chk.get("result") != "PASS":
    fails.append("preservation and texel check did not pass")
if rpr.get("result") != "PASS":
    fails.append("reproducibility did not pass")
if vst.get("result") != "PASS":
    fails.append("doorway gate did not pass")
pairs = {k: v["triangle_pairs"] for k, v in ovl["pairs"].items()}
if pairs.get("Canvas/Poles") != 0 or pairs.get("Canvas/Vine") != 0:
    fails.append("canvas intersections %s" % pairs)

files = {}
for dp, _, fs in os.walk(D):
    for f in sorted(fs):
        p = os.path.join(dp, f)
        rel = os.path.relpath(p, D)
        if rel == "t006_manifest.json":
            continue
        files[rel] = {"sha256": sha(p), "bytes": os.path.getsize(p)}
scripts = {s: sha(os.path.join(SC, s)) for s in SCRIPTS}
t = chk["texels"]
out = {"asset": "tent_t006.glb", "sha256": gsha, "bytes": len(raw), "version": "T006",
       "answers": "Codex b38486e, T006: canvas colour texture only, from T005 as a fixed source: two broad soft warm "
                  "value changes across the right slope following its sag, a little honey in the front fold valleys, "
                  "the last few centimetres of hem slightly darker towards the grass",
       "source": {"tent_t005.glb": bi["source"]["tent_t005.glb"]},
       "root": ROOT, "parts": parts, "part_count": len(parts),
       "pivot_and_axes": "pivot at the centre of the footprint on the ground (T005's); glTF Y up, entrance towards +Z "
                         "(Godot +Z); Blender source Z up, entrance towards -Y; identity root and part transforms; metres",
       "geometry": "byte-identical to T005: %d of %d buffer views identical (every position, normal, tangent, UV and "
                   "index, and the embedded normal map PNG); the other view is the colour texture. Counts and bounds "
                   "from the re-imported GLB in verify_t006.json" % (chk["buffer_views"]["identical"], chk["buffer_views"]["count"]),
       "texels": {"changed": t["changed"], "on_outside_roof_and_front_panel": t["changed_on_edit_cover"],
                  "padding": t["changed_in_padding"], "measured_margin_rings": t["measured_margin_rings"],
                  "protected_changed": {k: v["changed"] for k, v in chk["protected"].items()}},
       "rig": "none (a static prop): no rig-preservation evidence applies",
       "provenance": "authored procedurally by Fable (Claude production session) in this repository with Python 3, "
                     "numpy, Pillow and Blender 3.5.1: a repaint of the delivered T005 colour texture from T005's own "
                     "geometry (sha256 checked); no external models, textures, scans or generators; no paid service; "
                     "the approved painting is read from Codex's branch at run time for comparison only, and is "
                     "neither copied into this packet nor sent anywhere",
       "licence": "project-owned work made for this repository; no third-party assets inside",
       "checks": {"verify_result": ver.get("result"), "check_result": chk.get("result"), "overlap_pairs": pairs,
                  "doorway_t006_over_t005": vst.get("doorway_t006_over_t005"), "masks_identical": vst.get("masks_identical"),
                  "reproducibility": rpr.get("result")},
       "files": files, "scripts": scripts, "fails": fails, "pass": not fails}
json.dump(out, open(os.path.join(D, "t006_manifest.json"), "w"), indent=1)
print("MANIFEST", "PASS" if not fails else "FAIL", len(parts), "parts", len(files), "files", len(scripts), "scripts")
for f in fails:
    print("  FAIL", f)
sys.exit(0 if not fails else 1)
