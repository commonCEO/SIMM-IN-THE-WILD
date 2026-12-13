"""ENV-004 W005 packet manifest (Fable). Plain Python, no Blender. Run from the repo root once the packet is complete:

  python3 w005_manifest.py <workbench_w005 dir>

Writes <dir>/w005_manifest.json and exits 1 if anything below fails:
  - parts: the GLB's mesh nodes must be exactly the seven named parts under ENV004_Workbench_W005, each once (fails on
    a missing, duplicate or extra part, or a part under another parent), with W004's materials per part;
  - the GLB hash must be the one that verify_w005.json, bake_check_w005.json, mips_w005.json, the frame layout and
    the material manifest name, and verify and the bake check must have passed;
  - every packet file is listed with its sha256 and size, and every script the packet was made with is listed with
    its sha256 (the scripts folder is ../scripts).
Also records pivot and axes, provenance and licence.
"""
import hashlib, json, os, struct, sys

D = sys.argv[1]
SC = os.path.join(D, "..", "scripts")
ROOT = "ENV004_Workbench_W005"
PARTS = {"Top": ["workbench_wood"], "Frame": ["workbench_wood"], "Tray": ["workbench_wood"],
         "Tools": ["workbench_wood", "workbench_metal"], "Vise": ["workbench_metal"], "Cup": ["workbench_metal"],
         "Cloth": ["workbench_cloth"]}
SCRIPTS = ["build_workbench_w005.py", "w005_paint.py", "export_glb.py", "verify_prop.py", "check_w005_bake.py",
           "check_w005_mips.py", "check_w005_rims.py", "render_workbench_w005.py", "w005_colour_compare.py", "w005_sheet.py",
           "w005_material_manifest.py", "w005_manifest.py"]
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
fails = []

glb = os.path.join(D, "workbench_w005.glb")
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

ver = json.load(open(os.path.join(D, "verify_w005.json")))
bk = json.load(open(os.path.join(D, "bake_check_w005.json")))
mp = json.load(open(os.path.join(D, "mips_w005.json")))
lay = json.load(open(os.path.join(D, "renders", "w005_frame_layout.json")))
mm = json.load(open(os.path.join(D, "workbench_w005_material_manifest.json")))
rm = json.load(open(os.path.join(D, "rims_w005.json")))
for what, h in (("verify", ver.get("sha256")), ("material manifest", mm.get("sha256")),
                ("frame layout", lay["glb_sha256"]["w005"]),
                ("bake check", hashlib.sha256(open(bk["w005"], "rb").read()).hexdigest() if os.path.exists(bk["w005"]) else None),
                ("mip check", hashlib.sha256(open(mp["w005"], "rb").read()).hexdigest() if os.path.exists(mp["w005"]) else None),
                ("rim study", hashlib.sha256(open(rm["w005"], "rb").read()).hexdigest() if os.path.exists(rm["w005"]) else None)):
    if h != gsha:
        fails.append("%s names another GLB (%s)" % (what, h))
if ver.get("result") != "PASS":
    fails.append("verify did not pass")
if not bk.get("pass"):
    fails.append("bake check did not pass")

files = {}
for dp, _, fs in os.walk(D):
    for f in sorted(fs):
        p = os.path.join(dp, f)
        rel = os.path.relpath(p, D)
        if rel == "w005_manifest.json":
            continue
        files[rel] = {"sha256": sha(p), "bytes": os.path.getsize(p)}
scripts = {s: sha(os.path.join(SC, s)) for s in SCRIPTS}
out = {"asset": "workbench_w005.glb", "sha256": gsha, "bytes": len(raw), "version": "W005",
       "answers": "Codex 0cd7b04, W005 workbench paint: one texture pass on W004",
       "root": ROOT, "parts": parts, "part_count": len(parts),
       "pivot_and_axes": "grounded pivot at the centre of the worktop footprint, on the floor plane (W004's); glTF Y up, "
                         "front towards +Z (Godot +Z); Blender source Z up, front towards -Y; identity root and part "
                         "transforms; metres",
       "geometry": "byte-identical to W004 in POSITION, NORMAL, TANGENT, TEXCOORD_0 and indices of every primitive "
                   "(bake_check_w005.json); counts and bounds from the re-imported GLB in verify_w005.json",
       "rig": "none (a static prop): no rig-preservation evidence applies",
       "provenance": "authored procedurally by Fable (Claude production session) in this repository with Blender 3.5.1 "
                     "and numpy; W004's builder with a new paint stage; no external models, textures, scans or "
                     "generators; no paid service; the approved painting is read from Codex's branch at run time for "
                     "measurement and comparison only, and is neither copied into this packet nor sent anywhere",
       "licence": "project-owned work made for this repository; no third-party assets inside",
       "checks": {"verify_result": ver.get("result"), "bake_check_pass": bk.get("pass"),
                  "bleed_texels": bk["totals"]["bleed_texels_outside_overlaps"],
                  "normal_map_identical_to_w004": bk["preservation"]["normal_image_pixels_identical"]},
       "files": files, "scripts": scripts, "fails": fails, "pass": not fails}
json.dump(out, open(os.path.join(D, "w005_manifest.json"), "w"), indent=1)
print("MANIFEST", "PASS" if not fails else "FAIL", len(parts), "parts", len(files), "files", len(scripts), "scripts")
for f in fails:
    print("  FAIL", f)
sys.exit(0 if not fails else 1)
