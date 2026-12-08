"""ENV-004 part-overlap check (Fable). Imports a workbench GLB and counts intersecting triangle pairs between named
parts (BVH overlap on the re-imported meshes), with the 0.1 m cells where they happen. Contact within a few
millimetres counts as overlap, so a clean pair means real clearance.

  blender -b --factory-startup --python-exit-code 1 -P check_overlaps.py -- <glb> <report.json>
"""
import bpy, sys, json, bmesh
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=argv[0])
obs = {o.name.split("_")[-1]: o for o in bpy.context.scene.objects if o.type == "MESH"}


def mk(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_world)
    bm.faces.ensure_lookup_table()
    return bm, BVHTree.FromBMesh(bm)


M = {k: mk(o) for k, o in sorted(obs.items())}
PAIRS = [("Cup", "Tray"), ("Cup", "Tools"), ("Tools", "Top"), ("Tools", "Cloth"), ("Tools", "Tray"), ("Cloth", "Top"),
         ("Cloth", "Frame"), ("Vise", "Top"), ("Vise", "Frame"), ("Tools", "Frame"), ("Frame", "Top")]
if not all(a in M and b in M for a, b in PAIRS):   # not a workbench (added for tent T001): every pair of parts
    PAIRS = [(a, b) for i, a in enumerate(sorted(M)) for b in sorted(M)[i + 1:]]
rep = {"glb": argv[0].split("/")[-1], "pairs": {}}
for a, b in PAIRS:
    hits = M[a][1].overlap(M[b][1])
    cells = {}
    for i, j in hits:
        c = M[a][0].faces[i].calc_center_median()
        k = f"{round(c.x, 1):+.1f},{round(c.y, 1):+.1f},{round(c.z, 1):+.1f}"
        cells[k] = cells.get(k, 0) + 1
    rep["pairs"][f"{a}/{b}"] = {"triangle_pairs": len(hits), "cells_blender_m": dict(sorted(cells.items()))}
    print("OVERLAP", a, b, len(hits))
json.dump(rep, open(argv[1], "w"), indent=1)
