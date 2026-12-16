"""ENV-009 MG001 packet manifest (Fable). Plain Python, no Blender. Run from the repo root once the packet is complete:

  python3 mg001_manifest.py <meadow_mg001 dir> <sha256 of the second, independent build's GLB> [<sha256 of the
  first build's .blend re-exported by export_glb.py with -t 1>]

Writes <dir>/mg001_manifest.json only if everything below passes; otherwise removes it and exits 1:
  - parts: the GLB's mesh nodes must be exactly MG001_Tuft, MG001_Crescent and MG001_Fringe under the root MG001,
    each once (fails on a missing, duplicate or extra part, or a part under another parent), each with the one
    material mg001_grass; the root and the parts carry no transform (identity);
  - the GLB hash must be the one that verify_mg001.json, the material manifest and the frame layout name; the
    geometry check must have run on meadow_mg001.glb; the second build's GLB must have the same hash;
  - verify and the geometry check (check_mg001.py: parts, budget, size windows, grounded, rooted, no base, two-sided
    twins, normals, material, albedo, crescent open at the back, fringe sparse at the front) must have passed;
    triangles under 6,000 together;
  - each piece inside Codex's size: width within 20 % of the "about" width, height inside the given range (with 5 mm
    of tolerance), and the Crescent's and Fringe's depth within 25 % of the "about" depth;
  - every file the packet needs is there (GLB, .blend, build info, verify, check, material manifest, notes, the frame
    layout, every frame it names, the comparison, views and pieces sheets, the colour measures), each frame at the size the layout gives, no two
    frames with the same bytes, and no file in the packet that is not named here;
  - every packet file is listed with its sha256 and size, and every script the packet was made with is listed with
    its sha256 (the scripts folder is ../scripts; the shared checks are in ../../ENV-004/scripts).
Also records pivot and axes, provenance and licence.
"""
import hashlib, json, os, struct, sys

D, SECOND = sys.argv[1], sys.argv[2]
REEXPORT = sys.argv[3] if len(sys.argv) > 3 else None
SC = os.path.join(D, "..", "scripts")
SC4 = os.path.join(D, "..", "..", "ENV-004", "scripts")
ROOT = "MG001"
PARTS = ("MG001_Tuft", "MG001_Crescent", "MG001_Fringe")
MAT = "mg001_grass"
# Codex 5d70a08: about width, height range, about depth (None where not given)
TARGET = {"MG001_Tuft": (0.20, (0.10, 0.14), None), "MG001_Crescent": (0.45, (0.09, 0.15), 0.22),
          "MG001_Fringe": (0.75, (0.05, 0.11), 0.30)}
SCRIPTS = {"build_meadow_mg001.py": SC, "export_glb.py": SC4, "verify_prop.py": SC4, "check_mg001.py": SC,
           "render_meadow_mg001.py": SC, "mg001_sheet.py": SC, "mg001_material_manifest.py": SC,
           "mg001_manifest.py": SC, "damage_mg001.py": SC}
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
fails = []

glb = os.path.join(D, "meadow_mg001.glb")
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

ver = json.load(open(os.path.join(D, "verify_mg001.json")))
chk = json.load(open(os.path.join(D, "check_mg001.json")))
lay = json.load(open(os.path.join(D, "renders", "mg001_frame_layout.json")))
mm = json.load(open(os.path.join(D, "meadow_mg001_material_manifest.json")))
for what, h in (("verify", ver.get("sha256")), ("material manifest", mm.get("sha256")),
                ("frame layout", lay["glb_sha256"]["mg001"]), ("second build", SECOND)) + ((("re-export", REEXPORT),) if REEXPORT else ()):
    if h != gsha:
        fails.append("%s names another GLB (%s)" % (what, h))
if chk.get("glb") != "meadow_mg001.glb":
    fails.append("geometry check ran on %s" % chk.get("glb"))
if ver.get("result") != "PASS":
    fails.append("verify did not pass")
if not chk.get("pass"):
    fails.append("geometry check did not pass: %s" % [k for k, v in chk["rules"].items() if not v["pass"]])
if ver["triangles_total"] >= 6000:
    fails.append("triangles %d, not under 6,000" % ver["triangles_total"])
sizes = {}
for p in PARTS:
    w, d, h = chk["pieces"][p]["width_depth_height_m"]
    tw, (h0, h1), td = TARGET[p]
    sizes[p] = {"width_x": w, "depth_z": d, "height_y": h, "codex": {"about_width": tw, "height_range": [h0, h1],
                                                                    "about_depth": td},
                "width_ratio": round(w / tw, 3), "depth_ratio": round(d / td, 3) if td else None}
    if abs(w / tw - 1) > 0.2:
        fails.append("%s width %.3f more than 20 %% off %.2f" % (p, w, tw))
    if not (h0 - 0.005 <= h <= h1 + 0.005):
        fails.append("%s height %.3f outside %.2f to %.2f" % (p, h, h0, h1))
    if td and abs(d / td - 1) > 0.25:
        fails.append("%s depth %.3f more than 25 %% off %.2f" % (p, d, td))

NEED = ["meadow_mg001.glb", "meadow_mg001.blend", "meadow_mg001_build_info.json", "manifest_mg001.json",
        "verify_mg001.json", "check_mg001.json", "meadow_mg001_material_manifest.json", "MG001_NOTES.md",
        "renders/mg001_frame_layout.json", "mg001_sheet_comparison.png", "mg001_sheet_views.png",
        "mg001_sheet_pieces.png", "mg001_colour_measures.json"] + ["renders/%s.png" % k for k in lay["frames"]]
ESSENTIAL = ["renders/set_clay_native.png", "renders/set_color_native.png", "renders/set_clay_comp.png",
             "renders/set_color_comp.png", "mg001_sheet_comparison.png"]
for rel in NEED:
    if not os.path.isfile(os.path.join(D, rel)):
        fails.append("missing part of the packet: %s" % rel)
seen_bytes = {}
for k, fr in lay["frames"].items():
    p = os.path.join(D, "renders", k + ".png")
    if not os.path.isfile(p):
        continue
    b = open(p, "rb").read()
    w, h = struct.unpack(">II", b[16:24])
    if [w, h] != fr["size_px"]:
        fails.append("frame %s has size %dx%d, the layout says %s" % (k, w, h, fr["size_px"]))
    hb = hashlib.sha256(b).hexdigest()
    if hb in seen_bytes:
        fails.append("frames %s and %s have the same bytes" % (seen_bytes[hb], k))
    seen_bytes[hb] = k
files = {}
for dp, _, fs in os.walk(D):
    for f in sorted(fs):
        p = os.path.join(dp, f)
        rel = os.path.relpath(p, D)
        if rel == "mg001_manifest.json":
            continue
        if rel not in NEED:
            fails.append("file without a name in the packet: %s" % rel)
        files[rel] = {"sha256": sha(p), "bytes": os.path.getsize(p)}
scripts = {k: sha(os.path.join(d, k)) for k, d in SCRIPTS.items()}
geo = {"rules": chk["rules"], "pieces": chk["pieces"], "albedo": chk.get("albedo")}
out = {"asset": "meadow_mg001.glb", "sha256": gsha, "bytes": len(raw), "version": "MG001",
       "answers": "Codex 5d70a08, ENV-009 MG001: one compact, reusable set of three short grass meshes (Tuft, "
                  "Crescent, Fringe) to anchor the painted boulder and soften bare edges round the clearing, one "
                  "GLB, one shared opaque material mg001_grass, under 6k triangles",
       "root": ROOT, "parts": parts, "part_count": len(parts),
       "pivot_and_axes": "each piece's pivot at the centre of its own footprint on the ground (the middle of its x "
                         "and z bounds, y = 0); glTF Y up, front towards +Z (Godot +Z); the Crescent opens towards "
                         "-Z and the Fringe thins towards +Z; Blender source Z up, front towards -Y; identity root "
                         "and part transforms, all three pieces at the origin (they overlap in the file: move them "
                         "apart by translation for a sheet); metres",
       "essential_frames": ESSENTIAL, "size_godot_m": sizes, "triangles": ver["triangles_total"],
       "triangles_per_piece": {p: ver["parts"][p]["triangles"] for p in PARTS if p in ver["parts"]},
       "reproducibility": {"first_build_glb_sha256": gsha, "second_build_glb_sha256": SECOND,
                           "reexport_from_blend_glb_sha256": REEXPORT,
                           "identical": SECOND == gsha and (REEXPORT is None or REEXPORT == gsha),
                           "builds": "two separate runs of the builder, each writing its GLB directly (no bake, "
                                     "no random state outside the seeded numpy generator), and the first run's "
                                     ".blend re-exported by export_glb.py with -t 1, Blender 3.5.1"},
       "rig": "none (static environment pieces): no rig-preservation evidence applies",
       "provenance": "authored procedurally by Fable (Claude production session) in this repository with Blender "
                     "3.5.1 and numpy; no external models, textures, scans or generators; no paid service; the "
                     "approved painting is read from Codex's branch at run time for measurement and comparison "
                     "only, and is neither copied into this packet nor sent anywhere",
       "licence": "project-owned work made for this repository; no third-party assets inside",
       "checks": {"verify_result": ver.get("result"), "geometry_result": "PASS" if chk.get("pass") else "FAIL",
                  "geometry": geo},
       "files": files, "scripts": scripts, "fails": fails, "pass": not fails}
MAN = os.path.join(D, "mg001_manifest.json")
if not fails:
    json.dump(out, open(MAN, "w"), indent=1)
elif os.path.exists(MAN):
    os.remove(MAN)                      # no manifest stays beside a packet that fails
print("MANIFEST", "PASS" if not fails else "FAIL", len(parts), "parts", len(files), "files", len(scripts), "scripts")
for f in fails:
    print("  FAIL", f)
sys.exit(0 if not fails else 1)
