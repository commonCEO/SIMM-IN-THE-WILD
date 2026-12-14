"""ENV-009 WF001 packet manifest (Fable). Plain Python, no Blender. Run from the repo root once the packet is complete:

  python3 wf001_manifest.py <wildflowers_wf001 dir> <sha256 of the second, independent build's GLB>

Writes <dir>/wf001_manifest.json and exits 1 if anything below fails:
  - parts: the GLB's mesh nodes must be exactly WF001_Cream, WF001_Blush, WF001_Gold and WF001_Blue under the root
    WF001, each once (fails on a missing, duplicate or extra part, or a part under another parent), each with the
    one material wf001_wildflowers; the root and the parts carry no transform (identity);
  - the GLB hash must be the one that verify_wf001.json, the material manifest and the frame layout name; the
    geometry check must have run on wildflowers_wf001.glb; the second build's GLB must have the same hash;
  - verify and the geometry check (check_wf001.py: closed shells, positive volume, no shell crossing itself, every
    crossing a joint, every part attached, nothing but stem feet under 2 mm, each piece grounded) must have passed;
    triangles under 10,000 together;
  - each piece 0.30 to 0.55 m across (its larger footprint side) and 0.12 to 0.25 m tall, and 3 to 8 heads;
  - every packet file is listed with its sha256 and size, and every script the packet was made with is listed with
    its sha256 (the scripts folder is ../scripts; the shared checks are in ../../ENV-004/scripts).
Also records pivot and axes, provenance and licence.
"""
import hashlib, json, os, struct, sys

D, SECOND = sys.argv[1], sys.argv[2]
SC = os.path.join(D, "..", "scripts")
SC4 = os.path.join(D, "..", "..", "ENV-004", "scripts")
ROOT = "WF001"
PARTS = ("WF001_Cream", "WF001_Blush", "WF001_Gold", "WF001_Blue")
MAT = "wf001_wildflowers"
SCRIPTS = {"build_wildflowers_wf001.py": SC, "export_glb.py": SC4, "verify_prop.py": SC4, "check_wf001.py": SC,
           "render_wildflowers_wf001.py": SC, "wf001_sheet.py": SC, "wf001_material_manifest.py": SC,
           "wf001_manifest.py": SC}
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
fails = []

glb = os.path.join(D, "wildflowers_wf001.glb")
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
for want in PARTS:
    hits = [i for i in mesh_nodes if names[i] == want]
    if len(hits) != 1:
        fails.append("part %s found %d times" % (want, len(hits)))
        continue
    i = hits[0]
    if i not in root_children:
        fails.append("part %s is not a child of %s" % (want, ROOT))
    got = sorted({j["materials"][q["material"]]["name"] for q in j["meshes"][nodes[i]["mesh"]]["primitives"]})
    if got != [MAT]:
        fails.append("part %s materials %s, expected [%s]" % (want, got, MAT))
    parts[want] = {"materials": got, "mesh": j["meshes"][nodes[i]["mesh"]]["name"]}
extra = [names[i] for i in mesh_nodes if names[i] not in PARTS]
if extra:
    fails.append("extra mesh nodes %s" % extra)
for i in roots + sorted(root_children):
    n = nodes[i]
    if any(k in n for k in ("matrix", "translation", "rotation", "scale")):
        if not (n.get("translation", [0, 0, 0]) == [0, 0, 0] and n.get("rotation", [0, 0, 0, 1]) == [0, 0, 0, 1]
                and n.get("scale", [1, 1, 1]) == [1, 1, 1] and "matrix" not in n):
            fails.append("node %s has a transform" % names[i])
for k in ("cameras", "animations", "skins"):
    if j.get(k):
        fails.append("GLB has %s" % k)
if j.get("extensions", {}).get("KHR_lights_punctual"):
    fails.append("GLB has lights")

ver = json.load(open(os.path.join(D, "verify_wf001.json")))
chk = json.load(open(os.path.join(D, "check_wf001.json")))
lay = json.load(open(os.path.join(D, "renders", "wf001_frame_layout.json")))
mm = json.load(open(os.path.join(D, "wildflowers_wf001_material_manifest.json")))
for what, h in (("verify", ver.get("sha256")), ("material manifest", mm.get("sha256")),
                ("frame layout", lay["glb_sha256"]), ("second build", SECOND)):
    if h != gsha:
        fails.append("%s names another GLB (%s)" % (what, h))
if chk.get("glb") != "wildflowers_wf001.glb":
    fails.append("geometry check ran on %s" % chk.get("glb"))
if ver.get("result") != "PASS":
    fails.append("verify did not pass")
if chk.get("result") != "PASS":
    fails.append("geometry check did not pass: %s" % chk.get("fails"))
if ver["triangles_total"] >= 10000:
    fails.append("triangles %d, not under 10,000" % ver["triangles_total"])
sizes = {}
for p in PARTS:
    s = chk["pieces"][p]["bounds_blender_m"]["size"]
    godot = (s[0], s[2], s[1])
    heads = chk["pieces"][p]["parts"]["head"]
    sizes[p] = {"width_x": godot[0], "height_y": godot[1], "depth_z": godot[2], "heads": heads,
                "codex_aim": "0.30 to 0.55 m across, 0.12 to 0.25 m tall, 3 to 8 readable heads"}
    if not (0.30 <= max(godot[0], godot[2]) <= 0.55 and 0.12 <= godot[1] <= 0.25 and 3 <= heads <= 8):
        fails.append("%s size %s or heads %d outside Codex's aim" % (p, godot, heads))

files = {}
for dp, _, fs in os.walk(D):
    for f in sorted(fs):
        p = os.path.join(dp, f)
        rel = os.path.relpath(p, D)
        if rel == "wf001_manifest.json":
            continue
        files[rel] = {"sha256": sha(p), "bytes": os.path.getsize(p)}
scripts = {k: sha(os.path.join(d, k)) for k, d in SCRIPTS.items()}
geo = chk["pieces"]
out = {"asset": "wildflowers_wf001.glb", "sha256": gsha, "bytes": len(raw), "version": "WF001",
       "answers": "Codex 40f4c12, ENV-009 WF001: one small modular wildflower set (Cream, Blush, Gold, Blue), one "
                  "GLB, one shared opaque material, under 10k triangles",
       "root": ROOT, "parts": parts, "part_count": len(parts),
       "pivot_and_axes": "each piece's pivot at the centre of its own footprint on the ground; glTF Y up, front "
                         "towards +Z (Godot +Z); Blender source Z up, front towards -Y; identity root and part "
                         "transforms, all four pieces at the origin (they overlap in the file, as asked: move them "
                         "apart by translation for a sheet); metres",
       "size_godot_m": sizes, "triangles": ver["triangles_total"],
       "triangles_per_piece": {p: ver["parts"][p]["triangles"] for p in PARTS if p in ver["parts"]},
       "reproducibility": {"first_build_glb_sha256": gsha, "second_build_glb_sha256": SECOND,
                           "identical": SECOND == gsha,
                           "builds": "two separate runs of the builder, each GLB re-exported from its .blend by "
                                     "export_glb.py with -t 1, Blender 3.5.1"},
       "rig": "none (static environment pieces): no rig-preservation evidence applies",
       "provenance": "authored procedurally by Fable (Claude production session) in this repository with Blender "
                     "3.5.1 and numpy; no external models, textures, scans or generators; no paid service; the "
                     "approved painting is read from Codex's branch at run time for measurement and comparison "
                     "only, and is neither copied into this packet nor sent anywhere",
       "licence": "project-owned work made for this repository; no third-party assets inside",
       "checks": {"verify_result": ver.get("result"), "geometry_result": chk.get("result"), "geometry": geo},
       "files": files, "scripts": scripts, "fails": fails, "pass": not fails}
json.dump(out, open(os.path.join(D, "wf001_manifest.json"), "w"), indent=1)
print("MANIFEST", "PASS" if not fails else "FAIL", len(parts), "parts", len(files), "files", len(scripts), "scripts")
for f in fails:
    print("  FAIL", f)
sys.exit(0 if not fails else 1)
