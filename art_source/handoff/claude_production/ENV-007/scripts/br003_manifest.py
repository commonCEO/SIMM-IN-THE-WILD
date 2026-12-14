"""ENV-007 BR003 packet manifest (Fable). Plain Python, no Blender. Run from the repo root once the packet is complete:

  python3 br003_manifest.py <berry_bush_br003 dir> <sha256 of the second, independent build's GLB>

Writes <dir>/br003_manifest.json and exits 1 if anything below fails:
  - parts: the GLB's mesh nodes must be exactly the three named parts under ENV007_BerryBush_BR003, each once (fails on
    a missing, duplicate or extra part, or a part under another parent), with BR002's materials per part; the root
    and the parts carry no transform (identity);
  - the GLB hash must be the one that verify_br003.json, the material manifest and the frame layout name, and the
    second build's GLB must have the same hash;
  - verify must have passed; 22 berries; no berry may cross a leaf, the core or a twig (check_br003.json and the
    part overlap check: Berries/Foliage 0, Berries/Stems 0); triangles at most 55,000; bounds inside the
    0.80 x 0.65 x 0.70 m guide (Godot width, height, depth);
  - every packet file is listed with its sha256 and size, and every script the packet was made with is listed with
    its sha256 (the scripts folder is ../scripts; the shared checks are in ../../ENV-004/scripts).
Also records pivot and axes, provenance and licence.
"""
import hashlib, json, os, struct, sys

D, SECOND = sys.argv[1], sys.argv[2]
SC = os.path.join(D, "..", "scripts")
SC4 = os.path.join(D, "..", "..", "ENV-004", "scripts")
ROOT = "ENV007_BerryBush_BR003"
PARTS = {"Stems": ["bush_stem"], "Foliage": ["bush_leaf"], "Berries": ["bush_berry"]}
SCRIPTS = {"build_berry_bush_br003.py": SC, "export_glb.py": SC4, "verify_prop.py": SC4, "check_overlaps.py": SC4,
           "check_br003.py": SC, "render_bush_br003.py": SC, "br003_sheet.py": SC, "br003_material_manifest.py": SC,
           "br003_manifest.py": SC}
GUIDE = (0.80, 0.65, 0.70)
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
fails = []

glb = os.path.join(D, "berry_bush_br003.glb")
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

ver = json.load(open(os.path.join(D, "verify_br003.json")))
chk = json.load(open(os.path.join(D, "check_br003.json")))
ovl = json.load(open(os.path.join(D, "overlaps_br003.json")))
lay = json.load(open(os.path.join(D, "renders", "br003_frame_layout.json")))
mm = json.load(open(os.path.join(D, "berry_bush_br003_material_manifest.json")))
for what, h in (("verify", ver.get("sha256")), ("material manifest", mm.get("sha256")),
                ("frame layout", lay["glb_sha256"]["br003"]), ("second build", SECOND)):
    if h != gsha:
        fails.append("%s names another GLB (%s)" % (what, h))
if ver.get("result") != "PASS":
    fails.append("verify did not pass")
s = chk["versions"]["br003"]["summary"]
if chk["versions"]["br003"]["glb"] != "berry_bush_br003.glb":
    fails.append("fruit check ran on %s" % chk["versions"]["br003"]["glb"])
if s["berries"] != 22:
    fails.append("%d berries, expected 22" % s["berries"])
if any(s["crossing_pairs"].values()):
    fails.append("berry crossings %s" % s["crossing_pairs"])
pairs = {k: v["triangle_pairs"] for k, v in ovl["pairs"].items()}
if pairs.get("Berries/Foliage") != 0 or pairs.get("Berries/Stems") != 0:
    fails.append("berry overlaps %s" % pairs)
if ver["triangles_total"] > 55000:
    fails.append("triangles %d over 55,000" % ver["triangles_total"])
size = ver["bounds_blender_zup_m"]["size"]
godot = (size[0], size[2], size[1])
if any(a > b + 1e-6 for a, b in zip(godot, GUIDE)):
    fails.append("bounds %s outside the guide %s" % (godot, GUIDE))

files = {}
for dp, _, fs in os.walk(D):
    for f in sorted(fs):
        p = os.path.join(dp, f)
        rel = os.path.relpath(p, D)
        if rel == "br003_manifest.json":
            continue
        files[rel] = {"sha256": sha(p), "bytes": os.path.getsize(p)}
scripts = {k: sha(os.path.join(d, k)) for k, d in SCRIPTS.items()}
out = {"asset": "berry_bush_br003.glb", "sha256": gsha, "bytes": len(raw), "version": "BR003",
       "answers": "Codex 41f4659, one BR002 refinement: berries in unequal bunches climbing the shoulders and upper "
                  "front, deeper shade between the domes and sprays, a softer blue highlight, fewer intersections",
       "root": ROOT, "parts": parts, "part_count": len(parts),
       "pivot_and_axes": "pivot at the centre of the footprint on the ground (BR002's); glTF Y up, front towards +Z "
                         "(Godot +Z); Blender source Z up, front towards -Y; identity root and part transforms; metres",
       "size_godot_m": {"width_x": godot[0], "height_y": godot[1], "depth_z": godot[2], "guide": list(GUIDE)},
       "triangles": ver["triangles_total"],
       "reproducibility": {"first_build_glb_sha256": gsha, "second_build_glb_sha256": SECOND,
                           "identical": SECOND == gsha, "builds": "two separate runs, Blender 3.5.1 with -t 1"},
       "rig": "none (a static prop): no rig-preservation evidence applies",
       "provenance": "authored procedurally by Fable (Claude production session) in this repository with Blender 3.5.1 "
                     "and numpy; BR002's builder, leaf section, palette and materials with new berry placement, a core "
                     "cover pass and paint changes; no external models, textures, scans or generators; no paid "
                     "service; the approved painting is read from Codex's branch at run time for measurement and "
                     "comparison only, and is neither copied into this packet nor sent anywhere",
       "licence": "project-owned work made for this repository; no third-party assets inside",
       "checks": {"verify_result": ver.get("result"), "overlap_pairs": pairs,
                  "berries": s["berries"], "berry_crossings": s["crossing_pairs"],
                  "leaf_gap_min_m": s["leaf_gap_m"]["min"], "twig_gap_min_m": s["twig_gap_m"]["min"]},
       "files": files, "scripts": scripts, "fails": fails, "pass": not fails}
json.dump(out, open(os.path.join(D, "br003_manifest.json"), "w"), indent=1)
print("MANIFEST", "PASS" if not fails else "FAIL", len(parts), "parts", len(files), "files", len(scripts), "scripts")
for f in fails:
    print("  FAIL", f)
sys.exit(0 if not fails else 1)
