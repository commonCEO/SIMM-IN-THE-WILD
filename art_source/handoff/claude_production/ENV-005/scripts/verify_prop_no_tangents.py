"""ENV-005 prop GLB verifier for a GLB without tangents (Fable). ../../ENV-004/scripts/verify_prop.py with one rule
changed: a mesh must carry normals and UVs, and need not carry tangents. Why: PP003 is exported without tangents
on Codex's request at b86c4a4 (its materials have no normal map), and the shared verifier fails a mesh without
them. check_pp003.py rules on the vectors themselves. Reads the exported GLB twice: raw JSON/binary, then a fresh
Blender import.

  blender -b --factory-startup --python-exit-code 1 -P verify_prop_no_tangents.py -- <glb> <manifest.json> <report.json>

manifest.json: {"root": name, "parts": {mesh_node_name: material_name or [material names]}, "max_tris": int,
                "target_bounds_m": [x, y, z], "metallic_ok": [material names allowed metallic > 0]}
Fails (exit 1) on: missing or duplicate named parts, wrong material per part, extra mesh nodes, cameras,
lights, animations, skins, non-identity root, external image URIs, triangle budget exceeded,
metallic > 0 on a material not in metallic_ok, a mesh without UVs or normals in the GLB,
or a pivot that is not on the ground (min Z outside [-0.05, 0.02]).
Counts and bounds come from the re-imported GLB, not from the working scene.
"""
import bpy, sys, os, json, struct, hashlib
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, MAN, REP = argv[0], argv[1], argv[2]
man = json.load(open(MAN))
fails = []

raw = open(GLB, "rb").read()
sha = hashlib.sha256(raw).hexdigest()
magic, ver, length = struct.unpack_from("<4sII", raw, 0)
clen, ctype = struct.unpack_from("<I4s", raw, 12)
gj = json.loads(raw[20:20 + clen])

nodes = gj.get("nodes", [])
names = [n.get("name") for n in nodes]
mesh_nodes = [n for n in nodes if "mesh" in n]
for k in ("cameras", "animations", "skins"):
    if gj.get(k):
        fails.append(f"glb has {k}")
if gj.get("extensions", {}).get("KHR_lights_punctual"):
    fails.append("glb has lights")
for img in gj.get("images", []):
    if "uri" in img:
        fails.append(f"external image uri {img['uri']}")
roots = [nodes[i] for i in gj["scenes"][gj.get("scene", 0)]["nodes"]]
if len(roots) != 1 or roots[0].get("name") != man["root"]:
    fails.append(f"scene roots {[r.get('name') for r in roots]} != [{man['root']}]")
else:
    r = roots[0]
    if any(k in r for k in ("matrix", "rotation", "scale")) or any(abs(x) > 1e-9 for x in r.get("translation", [0, 0, 0])):
        fails.append("root transform is not identity")
for part, mat in man["parts"].items():
    c = names.count(part)
    if c != 1:
        fails.append(f"part {part} count {c}")
extra = [n.get("name") for n in mesh_nodes if n.get("name") not in man["parts"]]
if extra:
    fails.append(f"unexpected mesh nodes {extra}")
mats = gj.get("materials", [])
for n in mesh_nodes:
    m = gj["meshes"][n["mesh"]]
    used = sorted({mats[p["material"]]["name"] for p in m["primitives"] if "material" in p})
    want = man["parts"].get(n.get("name"))
    want_l = sorted(want) if isinstance(want, list) else [want]   # a part may list several materials
    if want and used != want_l:
        fails.append(f"{n.get('name')} materials {used} != {want_l}")
for m in mats:
    pbr = m.get("pbrMetallicRoughness", {})
    if pbr.get("metallicFactor", 1.0) > 0 and m["name"] not in man.get("metallic_ok", []):
        fails.append(f"material {m['name']} metallic {pbr.get('metallicFactor', 1.0)}")

for mi, m in enumerate(gj.get("meshes", [])):
    for p in m["primitives"]:
        for a in ("NORMAL", "TEXCOORD_0"):
            if a not in p["attributes"]:
                fails.append(f"mesh {m.get('name')} primitive lacks {a}")

# fresh import
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
per = {}
allv = []
for o in objs:
    me = o.data
    me.calc_loop_triangles()
    vs = [o.matrix_world @ v.co for v in me.vertices]
    allv += vs
    per[o.name] = {"triangles": len(me.loop_triangles), "vertices": len(me.vertices),
                   "materials": [m.name for m in me.materials if m],
                   "uv_layers": len(me.uv_layers)}
mn = Vector((min(v.x for v in allv), min(v.y for v in allv), min(v.z for v in allv)))
mx = Vector((max(v.x for v in allv), max(v.y for v in allv), max(v.z for v in allv)))
tris = sum(p["triangles"] for p in per.values())
if tris > man["max_tris"]:
    fails.append(f"triangles {tris} > {man['max_tris']}")
if not (-0.05 <= mn.z <= 0.02):
    fails.append(f"min z {mn.z:.4f} not at ground")
glb_imgs = {i.get("name") for i in gj.get("images", [])}   # report images stored in the GLB, not importer helpers
imgs = [{"name": i.name, "size": list(i.size)} for i in bpy.data.images if i.name in glb_imgs]

rep = {"glb": os.path.basename(GLB), "sha256": sha, "bytes": len(raw),
       "generator": gj.get("asset", {}).get("generator"),
       "nodes": names, "materials": [m["name"] for m in mats], "textures_embedded": imgs,
       "parts": per, "triangles_total": tris,
       "bounds_blender_zup_m": {"min": [round(c, 4) for c in mn], "max": [round(c, 4) for c in mx],
                                "size": [round(c, 4) for c in (mx - mn)]},
       "target_bounds_m": man.get("target_bounds_m"),
       "bounds_godot_yup_m": {"x": [round(mn.x, 4), round(mx.x, 4)], "y": [round(mn.z, 4), round(mx.z, 4)],
                              "z": [round(-mx.y, 4), round(-mn.y, 4)]},
       "material_pbr": {m["name"]: {k: v for k, v in m.get("pbrMetallicRoughness", {}).items()
                                    if k in ("metallicFactor", "roughnessFactor")} for m in mats},
       "pivot": "centre of the footprint on the ground at origin (glTF +Y up, Blender +Z up); front = Godot +Z",
       "result": "PASS" if not fails else "FAIL", "fails": fails}
json.dump(rep, open(REP, "w"), indent=1)
print("VERIFY", rep["result"], json.dumps(fails))
sys.exit(1 if fails else 0)
