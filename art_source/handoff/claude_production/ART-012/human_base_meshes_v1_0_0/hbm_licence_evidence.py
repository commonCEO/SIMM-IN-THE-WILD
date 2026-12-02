# ART-012: print the licence evidence held INSIDE a Human Base Meshes bundle .blend, and fingerprint meshes.
#   blender -b --factory-startup <extracted human_base_meshes_bundle.blend> --python hbm_licence_evidence.py
#   blender -b --factory-startup <starter .blend> --python hbm_licence_evidence.py -- SCULPT_BASE
# Prints: every text datablock verbatim, every asset's metadata (licence, author, copyright, catalog), armature and
# action counts, and for meshes whose name contains a filter word (default "head_stylized") a topology hash (loop
# vertex indices + polygon sizes) and a position hash (coordinates rounded to 1e-5), plus their "source" and
# "Character" custom properties. Reads only; saves nothing.
import bpy, sys, hashlib, numpy as np
filt = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["head_stylized"]
def fp(me):
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
    ix = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", ix)
    st = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", st)
    t = hashlib.sha256(ix.tobytes() + st.tobytes()).hexdigest()[:16]
    p = hashlib.sha256(np.round(co.astype(np.float64), 5).astype(np.float32).tobytes()).hexdigest()[:16]
    return len(me.vertices), len(me.polygons), t, p
for t in bpy.data.texts:
    print("TEXT", repr(t.name)); print(t.as_string()); print("END TEXT")
for coll in ("objects", "collections"):
    for idb in getattr(bpy.data, coll):
        a = idb.asset_data
        if a: print("ASSET", coll, repr(idb.name), "license=%r author=%r copyright=%r catalog=%r" % (a.license, a.author, a.copyright, a.catalog_simple_name))
print("ARMATURES", len([o for o in bpy.data.objects if o.type == 'ARMATURE']), "ACTIONS", len(bpy.data.actions))
for o in bpy.data.objects:
    if o.type == 'MESH' and any(k in o.name for k in filt):
        print("MESH", o.name, fp(o.data), {k: str(o[k]) for k in ("source", "Character") if k in o.keys()})
