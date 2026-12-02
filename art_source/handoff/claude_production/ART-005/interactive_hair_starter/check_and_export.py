# ART-020 check and (optional) export for the interactive hair starter, guard v2.1 (Codex reviews 062b5e1, 59e2d8b).
#   check only:   blender -b <edited copy>.blend --python check_and_export.py
#   check+export: blender -b <edited copy>.blend --python check_and_export.py -- <abs new .glb path>
#   GUI: open this file in Blender's Text Editor, set OUT below for an export, then Run Script.
# Compares the open file with simm_hair_starter_guard_v2.json (same folder). FROZEN and checked in full:
#   SCULPT_HEAD, SCULPT_EYE_L/R, SCULPT_BROWS, SCULPT_LASHES, SCULPT_HEAD_ROOT, SCULPT_HAIR_HELD_CONTROL:
#   geometry fingerprint, finiteness, local and world matrices, parent and parent type, every modifier with all its
#   settings (levels, render levels, show flags, ...), material slots and links, per-face material indices, UV layers.
# Pending edits (v2.1): a script can change a transform and run this check before Blender re-evaluates, so the cached
#   matrices still show the old values. The check therefore (1) updates the active view layer before reading anything,
#   and (2) independently rebuilds each frozen object's local and world matrices from its raw location, rotation, scale,
#   delta and parent-inverse channels and compares them with the record. Frozen objects must have no constraints,
#   drivers or animation, which (2) relies on and which the starter does not have.
# SCULPT_HAIR_WORK (exactly one) may change geometry, modifiers, UVs and materials, but must stay parented to the root
# with finite vertices and finite UVs.
# On any problem: headless runs exit with code 1; in the GUI the script raises an error (Blender stays open).
# Nothing is written before every check passes. The export holds only SCULPT_HEAD_ROOT > SCULPT_HAIR (the work hair,
# renamed in the file): metres, Y up, modifiers applied, placeholder material, no rig, actions, cameras or lights.
import bpy, sys, os, json, hashlib
OUT = None                                     # GUI use: an absolute path such as r"C:\...\hair_candidate_01.glb"
here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() and os.path.exists(__file__) else bpy.path.abspath("//")
sys.path.insert(0, here)
from guard_common import PROTECTED, ROOT, HELD, WORK, object_record, compare, raw_matrices, matrix_differs
if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 1: OUT = sys.argv[sys.argv.index("--") + 1]
G = json.load(open(os.path.join(here, "simm_hair_starter_guard_v2.json")))
problems = []
bpy.context.view_layer.update()                # (1) evaluate pending edits before any matrix is read
for n, rec in G["frozen"].items():
    o = bpy.data.objects.get(n)
    if o is None: problems.append(n + ": missing"); continue
    diff = compare(rec, object_record(o))
    problems += [f"{n}: {d}" for d in diff[:20]] + ([f"{n}: {len(diff) - 20} more differences"] if len(diff) > 20 else [])
    ad = o.animation_data                      # (2) raw-channel guard, independent of evaluation
    if len(o.constraints) or (ad is not None and (ad.action is not None or len(ad.drivers) or len(ad.nla_tracks))):
        problems.append(f"{n}: has constraints, drivers or animation (not allowed on frozen objects)")
    raw_local, raw_world = raw_matrices(o)
    if matrix_differs(raw_local, rec["matrix_local"]): problems.append(f"{n}: raw transform channels differ from the record (local)")
    if matrix_differs(raw_world, rec["matrix_world"]): problems.append(f"{n}: raw transform channels differ from the record (world)")
works = [o for o in bpy.data.objects if o.name == WORK or o.name.startswith(WORK + ".")]
work = None
if len(works) != 1 or works[0].name != WORK:
    problems.append(f"need exactly one {WORK}, found {[o.name for o in works]}")
else:
    work = works[0]; wr = object_record(work)
    if work.type != 'MESH': problems.append(f"{WORK}: not a mesh")
    else:
        if wr["parent"] != ROOT: problems.append(f"{WORK}: parent is {wr['parent']}, must be {ROOT}")
        if not wr["finite"]: problems.append(f"{WORK}: non-finite vertex coordinates")
        bad_uv = [k for k, v in wr["uv_layers"].items() if not v["finite"]]
        if bad_uv: problems.append(f"{WORK}: non-finite UVs in {bad_uv}")
        if wr["vertices"] == 0: problems.append(f"{WORK}: empty mesh")
rep = {"guard": "v2.1", "protected_unchanged": not problems, "problems": problems}
if work is not None and work.type == 'MESH':
    wr = object_record(work); wi = G["work_initial"]
    rep["work_hair"] = {"vertices": wr["vertices"], "polygons": wr["polygons"], "modifiers": [m["type"] for m in wr["modifiers"]],
                        "changed_from_held": wr["geometry"] != wi["geometry"]}
print("STARTER CHECK", json.dumps(rep))
def fail(msg):
    print("STARTER CHECK FAILED:", msg)
    if bpy.app.background:
        sys.stdout.flush(); sys.exit(1)
    raise RuntimeError(msg)
if problems: fail("; ".join(problems[:5]))
if OUT:
    if not (os.path.isabs(OUT) and OUT.endswith(".glb")) or os.path.exists(OUT) or os.path.exists(OUT[:-4] + "_check.json"):
        fail("OUT must be a new absolute .glb path (and its _check.json must not exist)")
    root = bpy.data.objects[ROOT]; old = work.name; lock = root.hide_select
    work.name = "SCULPT_HAIR"; root.hide_select = False             # locked objects cannot be selected
    try:
        for o in bpy.context.view_layer.objects: o.select_set(False)
        for o in (root, work): o.hide_set(False); o.select_set(True)
        bpy.context.view_layer.objects.active = root
        bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
                                  export_animations=False, export_skins=False, export_cameras=False, export_lights=False,
                                  export_materials='PLACEHOLDER', export_texcoords=True, export_normals=True, export_morph=False, export_extras=False)
    finally:
        work.name = old; root.hide_select = lock
    rep["export"] = {"file": OUT, "sha256": hashlib.sha256(open(OUT, "rb").read()).hexdigest(), "bytes": os.path.getsize(OUT)}
    json.dump(rep, open(OUT[:-4] + "_check.json", "w"), indent=1); print("EXPORTED", json.dumps(rep["export"]))
