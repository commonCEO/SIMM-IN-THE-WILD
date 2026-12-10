"""ENV-003 BK001 helper (Fable): write the held oak trunk's skeleton to a JSON file.

The held trunk (O006's, unchanged in O007 and O008) was made by a skin modifier over a skeleton of nodes and edges.
This runs the unchanged head of build_oak_o006.py, up to the line where the trunk mesh is made, in memory, and writes
the nodes (position before the envelope fit, radius), the edges, and the fit factors. It builds no mesh and changes no
file of the O006 packet. The BK001 bark builder reads the JSON to know which limb or root a point of the trunk belongs
to and which way that limb runs.

  blender -b --factory-startup --python-exit-code 1 -P bk001_dump_skeleton.py -- build_oak_o006.py <out.json>
"""
import sys, json, os

src_path, out = sys.argv[sys.argv.index("--") + 1:][:2]
src = open(src_path).read()
cut = src.index("# ---------------------------------------------------------------- trunk mesh via skin modifier")
scratch = os.path.join(os.path.dirname(os.path.abspath(out)), "_skeleton_scratch")
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [scratch, "O006", "7"]
g = {"__name__": "__main__", "__file__": src_path}
exec(compile(src[:cut], src_path, "exec"), g)
os.path.isdir(scratch) and not os.listdir(scratch) and os.rmdir(scratch)
doc = {"source": "build_oak_o006.py, seed 7, the code above the trunk mesh section, run unchanged",
       "units": "metres, before the envelope fit; multiply positions by fit to get the delivered trunk's frame",
       "fit": list(g["FIT"]),
       "nodes": [[round(c, 6) for c in p] + [round(r, 6)] for p, r in g["nodes"]],
       "edges": [list(e) for e in g["edges"]],
       "trunk_base": g["n_base"], "fork": g["n_fork"], "root_starts": list(g["ROOT_STARTS"])}
with open(out, "w") as fh:
    json.dump(doc, fh, indent=1)
print("SKELETON", len(doc["nodes"]), "nodes", len(doc["edges"]), "edges")
