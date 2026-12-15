"""ENV-010 HB001 packet manifest (Fable). Plain Python, no Blender. Run from the repo root once the packet is complete:

  python3 hb001_manifest.py <herbs_hb001 dir> <sha256 of the second, independent build's GLB>

Writes <dir>/hb001_manifest.json and exits 1 if anything below fails:
  - parts: the GLB's mesh nodes must be exactly HB001_A, HB001_B and HB001_C under the root HB001, each once (fails
    on a missing, duplicate or extra part, or a part under another parent), each with the one material
    hb001_herb; the root and the parts carry no transform (identity);
  - the GLB hash must be the one that verify_hb001.json, the material manifest and the frame layout name; the
    geometry check must have run on herbs_hb001.glb; the second build's GLB must have the same hash;
  - verify and the geometry check (check_hb001.py: closed shells, positive volumes, no self-crossing, only joint
    crossings, every part attached, only stem feet on the ground, stem feet within 1.5 cm of the origin, 5 to 7
    blooms of 0.09 to 0.12 m, 0.35 to 0.43 m tall, 0.32 to 0.43 m wide) must have passed; triangles under 9,000
    together (Codex dd240ec);
  - every packet file is listed with its sha256 and size, and every script the packet was made with is listed with
    its sha256 (the scripts folder is ../scripts; the shared checks are in ../../ENV-004/scripts).
Also records pivot and axes, provenance and licence.
"""
import hashlib, json, os, struct, sys

D, SECOND = sys.argv[1], sys.argv[2]
SC = os.path.join(D, "..", "scripts")
SC4 = os.path.join(D, "..", "..", "ENV-004", "scripts")
ROOT = "HB001"
PARTS = ("HB001_A", "HB001_B", "HB001_C")
MAT = "hb001_herb"
SCRIPTS = {"build_herbs_hb001.py": SC, "export_glb.py": SC4, "verify_prop.py": SC4, "check_hb001.py": SC,
           "render_herbs_hb001.py": SC, "hb001_sheet.py": SC, "hb001_material_manifest.py": SC,
           "hb001_manifest.py": SC}
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
fails = []

glb = os.path.join(D, "herbs_hb001.glb")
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

ver = json.load(open(os.path.join(D, "verify_hb001.json")))
chk = json.load(open(os.path.join(D, "check_hb001.json")))
lay = json.load(open(os.path.join(D, "renders", "hb001_frame_layout.json")))
mm = json.load(open(os.path.join(D, "herbs_hb001_material_manifest.json")))
for what, h in (("verify", ver.get("sha256")), ("material manifest", mm.get("sha256")),
                ("frame layout", lay["glb_sha256"]), ("second build", SECOND)):
    if h != gsha:
        fails.append("%s names another GLB (%s)" % (what, h))
if chk.get("glb") != "herbs_hb001.glb":
    fails.append("geometry check ran on %s" % chk.get("glb"))
if ver.get("result") != "PASS":
    fails.append("verify did not pass")
if chk.get("result") != "PASS":
    fails.append("geometry check did not pass: %s" % chk.get("fails"))
if ver["triangles_total"] >= 9000:
    fails.append("triangles %d, not under 9,000" % ver["triangles_total"])
sizes = {}
for p in PARTS:
    b = chk["pieces"][p]["brief"]
    bb = chk["pieces"][p]["bounds_blender_m"]
    sizes[p] = {"width_x": bb["size"][0], "height_y": bb["size"][2], "depth_z": bb["size"][1],
                "godot_min_xyz": [bb["min"][0], bb["min"][2], -bb["max"][1]],
                "godot_max_xyz": [bb["max"][0], bb["max"][2], -bb["min"][1]],
                "blooms": b["blooms"], "buds": b["buds"], "bloom_diameter_m_min_max": b["bloom_diameter_m_min_max"],
                "codex_aim": "5 to 7 open blooms about 0.09 to 0.12 m across, 0.35 to 0.43 m tall, 0.32 to 0.43 m wide"}
    if not (0.32 <= b["width_m"] <= 0.43 and 0.35 <= b["height_m"] <= 0.43 and 5 <= b["blooms"] <= 7):
        fails.append("%s outside Codex's aim: %s" % (p, b))

files = {}
for dp, _, fs in os.walk(D):
    for f in sorted(fs):
        p = os.path.join(dp, f)
        rel = os.path.relpath(p, D)
        if rel == "hb001_manifest.json":
            continue
        files[rel] = {"sha256": sha(p), "bytes": os.path.getsize(p)}
scripts = {k: sha(os.path.join(d, k)) for k, d in SCRIPTS.items()}
geo = chk["pieces"]
out = {"asset": "herbs_hb001.glb", "sha256": gsha, "bytes": len(raw), "version": "HB001",
       "answers": "Codex dd240ec, ENV-010 HB001: one compact set of three collectible herbs (A a tall arch with a "
                  "bud, B a lower spreading group, C a slightly leaning spray), violet-pink five-petal blooms with "
                  "small warm gold centres over a green leaf rosette, one GLB, one opaque padded atlas, under 9k "
                  "triangles",
       "root": ROOT, "parts": parts, "part_count": len(parts),
       "pivot_and_axes": "each herb's pivot at the centre of its leaf rosette on the ground, where its curved stems "
                         "meet (every stem foot within 1.5 cm of the origin, at y = 0); not a bounding-box centre. glTF "
                         "Y up, front towards +Z (Godot +Z); Blender source Z up, front towards -Y; identity root and "
                         "part transforms, all three herbs at the origin (they overlap in the file, as asked: move "
                         "them apart by translation for a sheet); metres",
       "size_godot_m": sizes, "triangles": ver["triangles_total"],
       "triangles_per_piece": {p: ver["parts"][p]["triangles"] for p in PARTS if p in ver["parts"]},
       "reproducibility": {"first_build_glb_sha256": gsha, "second_build_glb_sha256": SECOND,
                           "identical": SECOND == gsha,
                           "builds": "two separate runs of the builder with -t 1, each GLB re-exported from its .blend "
                                     "by export_glb.py with -t 1, Blender 3.5.1"},
       "rig": "none (static environment pieces): no rig-preservation evidence applies",
       "provenance": "authored procedurally by Fable (Claude production session) in this repository with Blender "
                     "3.5.1 and numpy; no external models, textures, scans or generators; no paid service. The "
                     "approved painting and the game's item atlas (assets/art/diorama-items.png, the magic flower "
                     "icon, petal hue measured) are read from Codex's branch at run time for measurement and "
                     "comparison only, shown as crops on the sheets, and are neither copied into this packet as "
                     "files nor sent anywhere. WF001 (ENV-009, Fable) is imported into the legibility frames only",
       "licence": "project-owned work made for this repository; no third-party assets inside",
       "checks": {"verify_result": ver.get("result"), "geometry_result": chk.get("result"), "geometry": geo},
       "files": files, "scripts": scripts, "fails": fails, "pass": not fails}
json.dump(out, open(os.path.join(D, "hb001_manifest.json"), "w"), indent=1)
print("MANIFEST", "PASS" if not fails else "FAIL", len(parts), "parts", len(files), "files", len(scripts), "scripts")
for f in fails:
    print("  FAIL", f)
sys.exit(0 if not fails else 1)
