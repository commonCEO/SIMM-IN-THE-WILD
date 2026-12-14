"""ENV-007 BR005 packet manifest (Fable). Plain Python, no Blender. Run from the repo root once the packet is complete:

  python3 br005_manifest.py <berry_bush_br005 dir> <sha256 of the second, independent build's GLB>

Writes <dir>/br005_manifest.json and exits 1 if anything below fails:
  - parts: the GLB's mesh nodes must be exactly the three named parts under ENV007_BerryBush_BR005, each once (fails on
    a missing, duplicate or extra part, or a part under another parent), with BR004's materials per part; the root
    and the parts carry no transform (identity);
  - the GLB hash must be the one that verify_br005.json, the material manifest and the frame layout name, and the
    second build's GLB must have the same hash;
  - verify must have passed; 22 berries; no berry may cross a leaf or the core (check_br005.json, and the part
    overlap check Berries/Foliage 0); every berry is crossed by exactly one stem piece, its own pedicel inserted into
    its back, and that pedicel is joined through the stems to the ground (Berries/Stems overlaps are those
    insertions); triangles at most 55,000; bounds inside the 0.80 x 0.65 x 0.70 m guide (Godot width, height,
    depth); the leaf contact check (check_leaf_contacts.py) and the ray-cast view measure (measure_bush_views.py,
    with the lowest right berry's backing) ran on this GLB and are recorded;
  - every packet file is listed with its sha256 and size, and every script the packet was made with is listed with
    its sha256 (the scripts folder is ../scripts; the shared checks are in ../../ENV-004/scripts).
Also records pivot and axes, provenance and licence.
"""
import hashlib, json, os, struct, sys

D, SECOND = sys.argv[1], sys.argv[2]
SC = os.path.join(D, "..", "scripts")
SC4 = os.path.join(D, "..", "..", "ENV-004", "scripts")
ROOT = "ENV007_BerryBush_BR005"
PARTS = {"Stems": ["bush_stem"], "Foliage": ["bush_leaf"], "Berries": ["bush_berry"]}
SCRIPTS = {"build_berry_bush_br005.py": SC, "export_glb.py": SC4, "verify_prop.py": SC4, "check_overlaps.py": SC4,
           "check_br005.py": SC, "check_leaf_contacts.py": SC, "measure_bush_views.py": SC, "render_bush_br005.py": SC,
           "br005_sheet.py": SC, "br005_material_manifest.py": SC, "br005_manifest.py": SC}
GUIDE = (0.80, 0.65, 0.70)
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
fails = []

glb = os.path.join(D, "berry_bush_br005.glb")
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

ver = json.load(open(os.path.join(D, "verify_br005.json")))
chk = json.load(open(os.path.join(D, "check_br005.json")))
ovl = json.load(open(os.path.join(D, "overlaps_br005.json")))
lay = json.load(open(os.path.join(D, "renders", "br005_frame_layout.json")))
mm = json.load(open(os.path.join(D, "berry_bush_br005_material_manifest.json")))
for what, h in (("verify", ver.get("sha256")), ("material manifest", mm.get("sha256")),
                ("frame layout", lay["glb_sha256"]["br005"]), ("second build", SECOND)):
    if h != gsha:
        fails.append("%s names another GLB (%s)" % (what, h))
if ver.get("result") != "PASS":
    fails.append("verify did not pass")
s = chk["versions"]["br005"]["summary"]
if chk["versions"]["br005"]["glb"] != "berry_bush_br005.glb":
    fails.append("fruit check ran on %s" % chk["versions"]["br005"]["glb"])
if s["berries"] != 22:
    fails.append("%d berries, expected 22" % s["berries"])
if s["crossing_pairs"]["leaf"] or s["crossing_pairs"]["core"]:
    fails.append("berry crossings %s" % s["crossing_pairs"])
su = s["support"]
if su["berries_supported"] != 22 or su["berries_with_one_stalk"] != 22 or su["berries_with_more_than_one_stem_crossing"]:
    fails.append("stalks %s" % {k: su[k] for k in ("berries_supported", "berries_with_one_stalk",
                                                    "berries_with_more_than_one_stem_crossing")})
pairs = {k: v["triangle_pairs"] for k, v in ovl["pairs"].items()}
if pairs.get("Berries/Foliage") != 0:
    fails.append("berry overlaps %s" % pairs)
vw = json.load(open(os.path.join(D, "views_br005.json")))["results"]
if os.path.basename(vw.get("br005", {}).get("glb", "")) != "berry_bush_br005.glb":
    fails.append("view measure ran on %s" % vw.get("br005", {}).get("glb"))
low_right = {t: {v: vw[t]["views"][v]["berries"].get("20") for v in ("front", "side", "low")} for t in vw}
lc = json.load(open(os.path.join(D, "leaf_contacts_br005.json")))
lcr = lc["results"].get("br005", {})
if os.path.basename(lcr.get("glb", "")) != "berry_bush_br005.glb":
    fails.append("leaf contact check ran on %s" % lcr.get("glb"))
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
        if rel == "br005_manifest.json":
            continue
        files[rel] = {"sha256": sha(p), "bytes": os.path.getsize(p)}
scripts = {k: sha(os.path.join(d, k)) for k, d in SCRIPTS.items()}
out = {"asset": "berry_bush_br005.glb", "sha256": gsha, "bytes": len(raw), "version": "BR005",
       "answers": "Codex fda9629, one focused BR004 refinement: a fan of leaves behind and beside the lowest right "
                  "berry; smaller overlapping oval leaves in the crown and on the shoulders for low, round, uneven "
                  "mounds; exposed core patches covered or recessed; small leaves along visible bare fruit stalks; "
                  "BR004 fruit, stalks, palette, roughness and paint kept",
       "root": ROOT, "parts": parts, "part_count": len(parts),
       "pivot_and_axes": "pivot at the centre of the footprint on the ground (as BR002 and BR004); glTF Y up, front towards +Z "
                         "(Godot +Z); Blender source Z up, front towards -Y; identity root and part transforms; metres",
       "size_godot_m": {"width_x": godot[0], "height_y": godot[1], "depth_z": godot[2], "guide": list(GUIDE)},
       "triangles": ver["triangles_total"],
       "reproducibility": {"first_build_glb_sha256": gsha, "second_build_glb_sha256": SECOND,
                           "identical": SECOND == gsha, "builds": "two separate runs, Blender 3.5.1 with -t 1"},
       "rig": "none (a static prop): no rig-preservation evidence applies",
       "provenance": "authored procedurally by Fable (Claude production session) in this repository with Blender 3.5.1 "
                     "and numpy; BR004's builder, berries, fruit stalks, palette, materials and paint, with local "
                     "BR005 edits (crown and shoulder sprays of smaller oval leaves, a leaf fan behind the lowest "
                     "right berry, leaflets on bare stalks, core patches and a shallow core recess); no external models, textures, scans or generators; no paid "
                     "service; the approved painting is read from Codex's branch at run time for measurement and "
                     "comparison only, and is neither copied into this packet nor sent anywhere",
       "licence": "project-owned work made for this repository; no third-party assets inside",
       "checks": {"verify_result": ver.get("result"), "overlap_pairs": pairs,
                  "berries": s["berries"], "berry_crossings": s["crossing_pairs"],
                  "leaf_gap_min_m": s["leaf_gap_m"]["min"], "stalks": su,
                  "leaf_contacts": {k: lcr.get(k) for k in ("contacting_pairs", "leaves_with_contact",
                                                            "visible_pairs_any_camera", "visible_pairs_by_camera")},
                  "lowest_right_berry_backing": low_right},
       "files": files, "scripts": scripts, "fails": fails, "pass": not fails}
json.dump(out, open(os.path.join(D, "br005_manifest.json"), "w"), indent=1)
print("MANIFEST", "PASS" if not fails else "FAIL", len(parts), "parts", len(files), "files", len(scripts), "scripts")
for f in fails:
    print("  FAIL", f)
sys.exit(0 if not fails else 1)
