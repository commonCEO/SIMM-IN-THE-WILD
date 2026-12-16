"""ENV-009 MG001 damage test of mg001_manifest.py (Fable): each case damages a copy of the packet and expects the
manifest to exit 1 with the named failure and to write no manifest. Plain Python with Pillow.

  python3 damage_mg001.py <meadow_mg001 dir> <second build GLB sha256> <re-export GLB sha256>
"""
import json, os, shutil, struct, subprocess, sys, tempfile
from PIL import Image

P, SECOND, REEX = sys.argv[1], sys.argv[2], sys.argv[3]
SCR = os.path.dirname(os.path.abspath(__file__))
M = os.path.join(SCR, "mg001_manifest.py")


def jedit(d, name, fn):
    p = os.path.join(d, name)
    j = json.load(open(p))
    fn(j)
    json.dump(j, open(p, "w"), indent=1)


def glb_edit(d, fn):
    """rewrite the GLB's JSON chunk after fn(json), keeping the binary chunk"""
    p = os.path.join(d, "meadow_mg001.glb")
    raw = open(p, "rb").read()
    jl = struct.unpack_from("<I", raw, 12)[0]
    j = json.loads(raw[20:20 + jl])
    rest = raw[20 + jl:]
    fn(j)
    js = json.dumps(j, separators=(",", ":")).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    body = struct.pack("<I", len(js)) + b"JSON" + js + rest
    open(p, "wb").write(b"glTF" + struct.pack("<II", 2, 12 + len(body)) + body)


def rename_node(old, new):
    def fn(j):
        for n in j["nodes"]:
            if n.get("name") == old:
                n["name"] = new
    return fn


cases = [
    ("missing frame", lambda d: os.remove(os.path.join(d, "renders/set_clay_comp.png")), "missing part of the packet"),
    ("missing sheet", lambda d: os.remove(os.path.join(d, "mg001_sheet_comparison.png")), "missing part of the packet"),
    ("unnamed file", lambda d: open(os.path.join(d, "stray.txt"), "w").write("x"), "without a name"),
    ("doubled bytes", lambda d: shutil.copy(os.path.join(d, "renders/set_clay_native.png"),
                                             os.path.join(d, "renders/set_color_native.png")), "same bytes"),
    ("check not PASS", lambda d: jedit(d, "check_mg001.json", lambda j: j.update({"pass": False})),
     "geometry check did not pass"),
    ("frame wrong size", lambda d: Image.open(os.path.join(d, "renders/set_color_comp.png")).resize((500, 300)).save(
        os.path.join(d, "renders/set_color_comp.png")), "has size"),
    ("frames of another GLB", lambda d: jedit(d, "renders/mg001_frame_layout.json",
                                              lambda j: j["glb_sha256"].update(mg001="0" * 64)), "frame layout names another GLB"),
    ("duplicate part", lambda d: glb_edit(d, rename_node("MG001_Fringe", "MG001_Tuft")), "MG001_Tuft found 2 times"),
    ("missing part", lambda d: glb_edit(d, rename_node("MG001_Crescent", "MG001_Crescen")), "MG001_Crescent found 0 times"),
    ("extra part", lambda d: glb_edit(d, rename_node("MG001_Fringe", "MG001_Lawn")), "extra mesh nodes"),
    ("other material", lambda d: glb_edit(d, lambda j: j["materials"][0].update(name="grass")), "materials ['grass']"),
    ("moved part", lambda d: glb_edit(d, lambda j: [n.update(translation=[0.1, 0, 0]) for n in j["nodes"]
                                                    if n.get("name") == "MG001_Tuft"]), "has a transform"),
]
ok = 0
for name, damage, want in cases:
    d = tempfile.mkdtemp(prefix="dmg_", dir=os.path.dirname(os.path.abspath(P)))   # beside the packet: ../scripts resolves
    shutil.rmtree(d)
    shutil.copytree(P, d)
    if os.path.exists(os.path.join(d, "mg001_manifest.json")):
        os.remove(os.path.join(d, "mg001_manifest.json"))
    damage(d)
    r = subprocess.run([sys.executable, M, d, SECOND, REEX], capture_output=True, text=True)
    hit = r.returncode == 1 and want in r.stdout and not os.path.exists(os.path.join(d, "mg001_manifest.json"))
    ok += hit
    print("%-24s exit %d %s | %s" % (name, r.returncode, "OK" if hit else "MISSED",
                                     (r.stdout.strip() or r.stderr.strip()[-200:]).replace("\n", " / ")[:150]))
    shutil.rmtree(d)
print("DAMAGE %d of %d" % (ok, len(cases)))
sys.exit(0 if ok == len(cases) else 1)
