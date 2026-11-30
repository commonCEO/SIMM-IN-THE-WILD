# ART-020 guard v2: write the full preservation record of the DELIVERED starter (read only; the .blend is not saved)
# and cross-check the protected parts and held hair against the held v012 source.
#   blender -b --factory-startup simm_hair_starter.blend --python guard_record.py -- <abs held head_candidate_v012.blend> <abs out json>
import bpy, sys, os, re, json, hashlib, shutil, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guard_common import PROTECTED, ROOT, HELD, WORK, object_record, compare
src, out = sys.argv[sys.argv.index("--")+1:][:2]
here = bpy.data.filepath
R = {"guard": "ART-020 guard v2", "starter_sha256": hashlib.sha256(open(here, "rb").read()).hexdigest(),
     "frozen": {n: object_record(bpy.data.objects[n]) for n in PROTECTED + [ROOT, HELD]},
     "work_initial": object_record(bpy.data.objects[WORK])}
# cross-check against the held source: load the same objects from a temporary copy (Blender cannot load from its open file)
tmp = tempfile.mkdtemp(); cp = os.path.join(tmp, "held.blend"); shutil.copy(src, cp)
names = PROTECTED + [ROOT, "SCULPT_HAIR"]
with bpy.data.libraries.load(cp) as (s_, d_): d_.objects = [n for n in s_.objects if n in names]
loaded = {o.name.split(".")[0] if o.name.split(".")[0] in names else o.name: o for o in d_.objects}
def norm(x):    # loading next to the open file renames IDs with a .001 suffix; strip it for the comparison
    if isinstance(x, dict): return {k: norm(v) for k, v in x.items()}
    if isinstance(x, list): return [norm(v) for v in x]
    if isinstance(x, str): return re.sub(r"\.\d{3}$", "", x)
    return x
xc = {}
for n in PROTECTED + [ROOT]:
    a = R["frozen"][n]; b = norm(object_record(loaded[n]))
    diff = compare(b, a)
    xc[n] = diff if diff else "identical to held v012"
b = norm(object_record(loaded["SCULPT_HAIR"]))
xc[HELD] = compare(b, R["frozen"][HELD]) or "identical to held v012 SCULPT_HAIR"
R["cross_check_vs_held_v012"] = xc
R["held_v012_source_sha256"] = hashlib.sha256(open(src, "rb").read()).hexdigest()
json.dump(R, open(out, "w"), indent=1, sort_keys=True)
print("GUARD RECORD", json.dumps(xc)[:2000])
