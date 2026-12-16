"""ENV-003 B009 damage test of b009_manifest.py (Fable): each case damages a copy of the packet and expects the
manifest to exit 1 with the named failure and to write neither manifest file. Plain Python with Pillow.

  python3 damage_b009.py <birch_b009 dir>
"""
import json, os, shutil, struct, subprocess, sys, tempfile
from PIL import Image

P = sys.argv[1]
SCR = os.path.dirname(os.path.abspath(__file__))
M = os.path.join(SCR, "b009_manifest.py")
OUTS = ("b009_manifest.json", "birch_b009_material_manifest.json")


def jedit(d, name, fn):
    p = os.path.join(d, name)
    j = json.load(open(p))
    fn(j)
    json.dump(j, open(p, "w"), indent=1)


def glb_edit(d, fn):
    """rewrite the GLB's JSON chunk after fn(json), keeping the binary chunk"""
    p = os.path.join(d, "birch_b009.glb")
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
    ("missing frame", lambda d: os.remove(os.path.join(d, "renders/pair_clay_comp.png")), "missing part renders/pair_clay_comp.png"),
    ("missing sheet", lambda d: os.remove(os.path.join(d, "b009_sheet_fork.png")), "missing part b009_sheet_fork.png"),
    ("missing notes", lambda d: os.remove(os.path.join(d, "B009_NOTES.md")), "missing part B009_NOTES.md"),
    ("missing blend", lambda d: os.remove(os.path.join(d, "birch_b009.blend")), "missing part birch_b009.blend"),
    ("missing bark png", lambda d: os.remove(os.path.join(d, "birch_b009_bark.png")), "missing part birch_b009_bark.png"),
    ("unnamed file", lambda d: open(os.path.join(d, "stray.txt"), "w").write("x"), "without a name"),
    ("doubled bytes", lambda d: shutil.copy(os.path.join(d, "renders/pair_clay_native.png"),
                                             os.path.join(d, "renders/pair_color_native.png")), "same bytes"),
    ("check not PASS", lambda d: jedit(d, "check_b009.json", lambda j: j.update(result="FAIL")), "check_b009.json is not PASS"),
    ("fork rule failed", lambda d: jedit(d, "check_b009.json", lambda j: j["rules"]["closed_above_ground"].update({"pass": False})),
     "check rule closed_above_ground is not PASS"),
    ("verify of another GLB", lambda d: jedit(d, "verify_b009.json", lambda j: j.update(sha256="0" * 64)),
     "verify_b009.json is a report of another GLB"),
    ("frame wrong size", lambda d: Image.open(os.path.join(d, "renders/pair_color_comp.png")).resize((500, 300)).save(
        os.path.join(d, "renders/pair_color_comp.png")), "has size"),
    ("frames of another GLB", lambda d: jedit(d, "renders/b009_frame_layout.json",
                                              lambda j: j["glb_sha256"].update(b009="0" * 64)), "frames are of another GLB"),
    ("checked another B008", lambda d: jedit(d, "check_b009.json", lambda j: j["glb"]["b008"].update(sha256="0" * 64)),
     "another B008"),
    ("not reproducible", lambda d: jedit(d, "reproducibility_b009.json", lambda j: j.update(identical=False)),
     "does not show this GLB built twice"),
    ("bark png swapped", lambda d: Image.new("RGB", (256, 256), (200, 190, 170)).save(os.path.join(d, "birch_b009_bark.png")),
     "names another bark image"),
    ("build info off", lambda d: jedit(d, "birch_b009_build_info.json", lambda j: j.update(wood_triangles=1)),
     "birch_b009_build_info.json counts"),
    ("duplicate part", lambda d: glb_edit(d, rename_node("ENV003_Birch_B009_Foliage", "ENV003_Birch_B009_Trunk")),
     "part ENV003_Birch_B009_Trunk found 2 times"),
    ("missing part", lambda d: glb_edit(d, rename_node("ENV003_Birch_B009_Foliage", "ENV003_Birch_B009_Leaves")),
     "part ENV003_Birch_B009_Foliage found 0 times"),
    ("other material", lambda d: glb_edit(d, lambda j: j["materials"][0].update(name="leaves")), "materials ["),
    ("moved part", lambda d: glb_edit(d, lambda j: [n.update(translation=[0.1, 0, 0]) for n in j["nodes"]
                                                    if n.get("name") == "ENV003_Birch_B009_Trunk"]), "has a transform"),
]
ok = 0
for name, damage, want in cases:
    d = tempfile.mkdtemp(prefix="dmg_", dir=os.path.dirname(os.path.abspath(P)))   # beside the packet: ../scripts resolves
    shutil.rmtree(d)
    shutil.copytree(P, d)
    for o in OUTS:
        if os.path.exists(os.path.join(d, o)):
            os.remove(os.path.join(d, o))
    damage(d)
    r = subprocess.run([sys.executable, M, d], capture_output=True, text=True)
    hit = r.returncode == 1 and want in r.stdout and not any(os.path.exists(os.path.join(d, o)) for o in OUTS)
    ok += hit
    print("%-24s exit %d %s | %s" % (name, r.returncode, "OK" if hit else "MISSED",
                                     (r.stdout.strip() or r.stderr.strip()[-200:]).replace("\n", " / ")[:150]))
    shutil.rmtree(d)
print("DAMAGE %d of %d" % (ok, len(cases)))
sys.exit(0 if ok == len(cases) else 1)
