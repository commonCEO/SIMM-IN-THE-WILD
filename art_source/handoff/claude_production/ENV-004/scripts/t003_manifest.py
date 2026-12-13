"""ENV-004 T003 packet manifest (Fable). Plain Python, no Blender. Run from the repo root once the packet is complete:

  python3 t003_manifest.py <tent_t003 dir>

Writes <dir>/t003_manifest.json and exits 1 if anything below fails:
  - parts: the GLB's mesh nodes must be exactly the three named parts under ENV004_Tent_T003, each once (fails on a
    missing, duplicate or extra part, or a part under another parent), with T002's materials per part;
  - the GLB hash must be the one that verify_t003.json, check_t003.json, the frame layout and the material manifest
    name, and verify, the preservation check and the overlap rule (Canvas/Poles 0, Canvas/Vine 0) must have passed;
  - every packet file is listed with its sha256 and size, and every script the packet was made with is listed with
    its sha256 (the scripts folder is ../scripts).
Also records pivot and axes, provenance and licence.
"""
import hashlib, json, os, struct, sys

D = sys.argv[1]
SC = os.path.join(D, "..", "scripts")
ROOT = "ENV004_Tent_T003"
PARTS = {"Canvas": ["tent_canvas"], "Poles": ["tent_canvas", "tent_wood"], "Vine": ["tent_leaf"]}
SCRIPTS = ["build_tent_t003.py", "t003_paint.py", "export_glb.py", "verify_prop.py", "check_overlaps.py",
           "check_canvas_paint.py", "check_t003.py", "render_tent_t003.py", "t003_sheet.py", "t003_material_manifest.py",
           "t003_manifest.py"]
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
fails = []

glb = os.path.join(D, "tent_t003.glb")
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

ver = json.load(open(os.path.join(D, "verify_t003.json")))
chk = json.load(open(os.path.join(D, "check_t003.json")))
ovl = json.load(open(os.path.join(D, "overlaps_t003.json")))
lay = json.load(open(os.path.join(D, "renders", "t003_frame_layout.json")))
mm = json.load(open(os.path.join(D, "tent_t003_material_manifest.json")))
for what, h in (("verify", ver.get("sha256")), ("material manifest", mm.get("sha256")),
                ("frame layout", lay["glb_sha256"]["t003"]), ("preservation check", chk.get("t003_glb_sha256"))):
    if h != gsha:
        fails.append("%s names another GLB (%s)" % (what, h))
if ver.get("result") != "PASS":
    fails.append("verify did not pass")
if chk.get("result") != "PASS":
    fails.append("preservation check did not pass")
pairs = {k: v["triangle_pairs"] for k, v in ovl["pairs"].items()}
if pairs.get("Canvas/Poles") != 0 or pairs.get("Canvas/Vine") != 0:
    fails.append("canvas intersections %s" % pairs)

files = {}
for dp, _, fs in os.walk(D):
    for f in sorted(fs):
        p = os.path.join(dp, f)
        rel = os.path.relpath(p, D)
        if rel == "t003_manifest.json":
            continue
        files[rel] = {"sha256": sha(p), "bytes": os.path.getsize(p)}
scripts = {s: sha(os.path.join(SC, s)) for s in SCRIPTS}
out = {"asset": "tent_t003.glb", "sha256": gsha, "bytes": len(raw), "version": "T003",
       "answers": "Codex 8aedbbe, one T002 refinement: doorway interior and the right-hand vine",
       "root": ROOT, "parts": parts, "part_count": len(parts),
       "pivot_and_axes": "pivot at the centre of the footprint on the ground (T002's); glTF Y up, entrance towards +Z "
                         "(Godot +Z); Blender source Z up, entrance towards -Y; identity root and part transforms; metres",
       "geometry": "Canvas and Poles: every triangle corner's POSITION and NORMAL bit-identical to T002 "
                   "(check_t003.json); only the vine changed. Counts and bounds from the re-imported GLB in "
                   "verify_t003.json",
       "rig": "none (a static prop): no rig-preservation evidence applies",
       "provenance": "authored procedurally by Fable (Claude production session) in this repository with Blender 3.5.1 "
                     "and numpy; T002's builder with a new vine and a new paint stage; no external models, textures, "
                     "scans or generators; no paid service; the approved painting is read from Codex's branch at run "
                     "time for measurement and comparison only, and is neither copied into this packet nor sent anywhere",
       "licence": "project-owned work made for this repository; no third-party assets inside",
       "checks": {"verify_result": ver.get("result"), "preservation_result": chk.get("result"),
                  "overlap_pairs": pairs,
                  "vine_area_over_doorway_share": chk.get("vine_area_over_doorway_share")},
       "files": files, "scripts": scripts, "fails": fails, "pass": not fails}
json.dump(out, open(os.path.join(D, "t003_manifest.json"), "w"), indent=1)
print("MANIFEST", "PASS" if not fails else "FAIL", len(parts), "parts", len(files), "files", len(scripts), "scripts")
for f in fails:
    print("  FAIL", f)
sys.exit(0 if not fails else 1)
