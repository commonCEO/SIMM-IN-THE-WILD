# ART-020 guard v2 (Codex review 062b5e1): full preservation records for the interactive hair starter.
# A record covers, per object: base-mesh geometry fingerprint and finiteness, local and world matrices, parent and
# parent type, every modifier with ALL its editable settings (levels, render levels, show flags, ...), material slot
# names and links, the per-face material index fingerprint, and every UV layer's name and data fingerprint.
# Floats are rounded to 1e-6 before hashing or comparing.
# v2.1 (Codex review 59e2d8b): raw_matrices() rebuilds the local and world matrices from the raw transform channels
# (location, rotation, scale, their deltas, and the parent inverse). Those channels change the moment a script edits
# them, while matrix_local / matrix_world stay cached until the dependency graph is evaluated.
import bpy, hashlib, math, numpy as np
PROTECTED = ["SCULPT_HEAD", "SCULPT_EYE_L", "SCULPT_EYE_R", "SCULPT_BROWS", "SCULPT_LASHES"]
ROOT, HELD, WORK = "SCULPT_HEAD_ROOT", "SCULPT_HAIR_HELD_CONTROL", "SCULPT_HAIR_WORK"
def _h(*arrays):
    h = hashlib.sha256()
    for a in arrays: h.update(np.ascontiguousarray(a).tobytes())
    return h.hexdigest()
def _r(x): return round(float(x), 6)
def _mat(m): return [[_r(v) for v in row] for row in m]
def _value(v):
    if isinstance(v, float): return _r(v)
    if isinstance(v, (bool, int, str)) or v is None: return v
    if hasattr(v, "name") and hasattr(v, "bl_rna"): return "ID:" + v.name
    try: return [_value(x) for x in v]
    except TypeError: return str(v)
def modifier_settings(m):
    out = {"type": m.type, "name": m.name}
    for p in m.bl_rna.properties:
        if p.identifier in ("rna_type", "name", "type", "is_override_data", "persistent_uid") or p.type == "COLLECTION": continue
        try: out[p.identifier] = _value(getattr(m, p.identifier))
        except Exception as e: out[p.identifier] = "UNREADABLE"
    return out
def mesh_records(me):
    n = len(me.vertices); co = np.empty(n*3, dtype=np.float32); me.vertices.foreach_get("co", co)
    finite = bool(np.isfinite(co).all())
    cor = np.round(np.nan_to_num(co).astype(np.float64), 6).astype(np.float32)
    ix = np.empty(len(me.loops), dtype=np.int32); me.loops.foreach_get("vertex_index", ix)
    st = np.empty(len(me.polygons), dtype=np.int32); me.polygons.foreach_get("loop_total", st)
    mi = np.empty(len(me.polygons), dtype=np.int32); me.polygons.foreach_get("material_index", mi)
    uvs = {}
    for uv in me.uv_layers:
        a = np.empty(len(me.loops)*2, dtype=np.float32); uv.data.foreach_get("uv", a)
        uvs[uv.name] = {"finite": bool(np.isfinite(a).all()), "fingerprint": _h(np.round(np.nan_to_num(a).astype(np.float64), 6).astype(np.float32))}
    return {"vertices": n, "polygons": len(me.polygons), "finite": finite, "geometry": _h(cor, ix, st),
            "material_index": _h(mi), "uv_layers": uvs}
def object_record(o):
    r = {"type": o.type, "parent": o.parent.name if o.parent else None, "parent_type": o.parent_type,
         "matrix_local": _mat(o.matrix_local), "matrix_world": _mat(o.matrix_world),
         "modifiers": [modifier_settings(m) for m in o.modifiers]}
    if o.type == 'MESH':
        r.update(mesh_records(o.data))
        r["material_slots"] = [[s.material.name if s.material else None, s.link] for s in o.material_slots]
    return r
def raw_matrices(o):
    """Local and world matrices computed from raw channels, without dependency graph evaluation. Valid for OBJECT
    parenting without constraints, which the checker requires of every frozen object."""
    local = o.matrix_parent_inverse @ o.matrix_basis      # matrix_basis is rebuilt from the channels on every read
    world = local if o.parent is None else raw_matrices(o.parent)[1] @ local
    return local, world
def matrix_differs(m, rec, tol=2e-6):
    return any(abs(m[i][j] - rec[i][j]) > tol for i in range(4) for j in range(4))
def compare(a, b, path=""):
    """List the differences between two records (nested dicts/lists); floats are already rounded."""
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b: out.append(f"{path}{k}: present in only one record")
            else: out += compare(a[k], b[k], f"{path}{k}.")
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)): out += compare(x, y, f"{path}{i}.")
    elif a != b:
        out.append(f"{path[:-1]}: {a!r} -> {b!r}"[:200])
    return out
