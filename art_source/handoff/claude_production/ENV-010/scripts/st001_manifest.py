"""ENV-010 ST001 packet manifest (Fable). Plain Python, no Blender. Run from the repo root once the packet is complete:

  python3 st001_manifest.py <pebbles_st001 dir> <sha256 of the second, independent build's GLB>

Writes <dir>/st001_manifest.json and exits 1 if anything below fails:
  - parts: the GLB's mesh nodes must be exactly ST001_A, ST001_B and ST001_C under the root ST001, each once (fails
    on a missing, duplicate or extra part, or a part under another parent), each with the one material
    st001_stone; the root and the parts carry no transform (identity);
  - the GLB hash must be the one that verify_st001.json, the material manifest and the frame layout name; the
    geometry check must have run on pebbles_st001.glb; the second build's GLB must have the same hash;
  - verify and the geometry check (check_st001.py: the recorded number of closed shells per piece, positive
    volumes, the stone 85 % or more of the volume, no self-crossing, chips 3 to 30 mm from the stone, bounds, every
    shell grounded, a flat foot) must have passed; triangles under 5,000 together;
  - each piece 0.34 to 0.43 m wide (x), 0.12 to 0.18 m tall and 0.21 to 0.31 m deep (Codex 4a1dc14);
  - every packet file is listed with its sha256 and size, and every script the packet was made with is listed with
    its sha256 (the scripts folder is ../scripts; the shared checks are in ../../ENV-004/scripts).
Also records pivot and axes, provenance and licence.
"""
import hashlib, json, os, struct, sys

D, SECOND = sys.argv[1], sys.argv[2]
SC = os.path.join(D, "..", "scripts")
SC4 = os.path.join(D, "..", "..", "ENV-004", "scripts")
ROOT = "ST001"
PARTS = ("ST001_A", "ST001_B", "ST001_C")
MAT = "st001_stone"
SCRIPTS = {"build_pebbles_st001.py": SC, "export_glb.py": SC4, "verify_prop.py": SC4, "check_st001.py": SC,
           "render_pebbles_st001.py": SC, "st001_sheet.py": SC, "st001_material_manifest.py": SC,
           "st001_manifest.py": SC}
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
fails = []

glb = os.path.join(D, "pebbles_st001.glb")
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

ver = json.load(open(os.path.join(D, "verify_st001.json")))
chk = json.load(open(os.path.join(D, "check_st001.json")))
lay = json.load(open(os.path.join(D, "renders", "st001_frame_layout.json")))
mm = json.load(open(os.path.join(D, "pebbles_st001_material_manifest.json")))
for what, h in (("verify", ver.get("sha256")), ("material manifest", mm.get("sha256")),
                ("frame layout", lay["glb_sha256"]), ("second build", SECOND)):
    if h != gsha:
        fails.append("%s names another GLB (%s)" % (what, h))
if chk.get("glb") != "pebbles_st001.glb":
    fails.append("geometry check ran on %s" % chk.get("glb"))
if ver.get("result") != "PASS":
    fails.append("verify did not pass")
if chk.get("result") != "PASS":
    fails.append("geometry check did not pass: %s" % chk.get("fails"))
if ver["triangles_total"] >= 5000:
    fails.append("triangles %d, not under 5,000" % ver["triangles_total"])
sizes = {}
for p in PARTS:
    s = chk["pieces"][p]["size_godot_m"]
    godot = (s["width_x"], s["height_z"], s["depth_y"])
    sizes[p] = {"width_x": godot[0], "height_y": godot[1], "depth_z": godot[2],
                "shells": chk["pieces"][p]["shells"], "gap_to_stone_m": chk["pieces"][p]["gap_to_stone_m"],
                "codex_aim": "0.34 to 0.43 m wide, 0.12 to 0.18 m tall, 0.21 to 0.31 m deep"}
    if not (0.34 <= godot[0] <= 0.43 and 0.12 <= godot[1] <= 0.18 and 0.21 <= godot[2] <= 0.31):
        fails.append("%s size %s outside Codex's aim" % (p, godot))

files = {}
for dp, _, fs in os.walk(D):
    for f in sorted(fs):
        p = os.path.join(dp, f)
        rel = os.path.relpath(p, D)
        if rel == "st001_manifest.json":
            continue
        files[rel] = {"sha256": sha(p), "bytes": os.path.getsize(p)}
scripts = {k: sha(os.path.join(d, k)) for k, d in SCRIPTS.items()}
geo = chk["pieces"]
out = {"asset": "pebbles_st001.glb", "sha256": gsha, "bytes": len(raw), "version": "ST001",
       "answers": "Codex 4a1dc14, ENV-010 ST001: one small modular stone pickup set (A a pitched stone with a "
                  "satellite, B a flatter wedge with two chips, C a compact broken stone with a worn shoulder), one "
                  "GLB, one shared opaque material, under 5k triangles",
       "root": ROOT, "parts": parts, "part_count": len(parts),
       "pivot_and_axes": "each piece's pivot at the centre of its own footprint on the ground, every shell of a "
                         "piece resting at y = 0; glTF Y up, front "
                         "towards +Z (Godot +Z); Blender source Z up, front towards -Y; identity root and part "
                         "transforms, all three pieces at the origin (they overlap in the file, as asked: move "
                         "them apart by translation for a sheet); long side along x; metres",
       "size_godot_m": sizes, "triangles": ver["triangles_total"],
       "triangles_per_piece": {p: ver["parts"][p]["triangles"] for p in PARTS if p in ver["parts"]},
       "reproducibility": {"first_build_glb_sha256": gsha, "second_build_glb_sha256": SECOND,
                           "identical": SECOND == gsha,
                           "builds": "two separate runs of the builder with -t 1, each GLB re-exported from its .blend "
                                     "by export_glb.py with -t 1, Blender 3.5.1"},
       "rig": "none (static environment pieces): no rig-preservation evidence applies",
       "provenance": "authored procedurally by Fable (Claude production session) in this repository with Blender "
                     "3.5.1 and numpy; no external models, textures, scans or generators; no paid service; the "
                     "approved painting is read from Codex's branch at run time for measurement and comparison "
                     "only, and is neither copied into this packet nor sent anywhere",
       "licence": "project-owned work made for this repository; no third-party assets inside",
       "checks": {"verify_result": ver.get("result"), "geometry_result": chk.get("result"), "geometry": geo},
       "files": files, "scripts": scripts, "fails": fails, "pass": not fails}
json.dump(out, open(os.path.join(D, "st001_manifest.json"), "w"), indent=1)
print("MANIFEST", "PASS" if not fails else "FAIL", len(parts), "parts", len(files), "files", len(scripts), "scripts")
for f in fails:
    print("  FAIL", f)
sys.exit(0 if not fails else 1)
