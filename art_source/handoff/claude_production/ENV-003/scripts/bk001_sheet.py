"""ENV-003 BK001 review sheets (Fable). Deterministic; reads renders on this branch, the BK001 GLB (for its atlas) and
the approved reference, which is read from Codex's branch with `git cat-file` at run time and is not stored here.
Resizes and crops only, no colour, blur or sharpening changes. Run from the repository.

  python3 bk001_sheet.py <oak_o008_dir> <oak_bark_bk001_dir>

Reads  <oak_o008_dir>/renders/codex/o008_{clay,color}_{close,low}.png          (O008 packet, Codex's two cameras, 1000 px)
       <bk001_dir>/renders/codex/bk001_{clay,color}_{close,low}.png            (same script, cameras, light and samples)
       <bk001_dir>/renders/trunk/{o008,bk001}_{clay,color}_{front,ref,alt,back}.png   (same trunk box, views and light)
       <bk001_dir>/oak_bark_bk001.glb                                           (albedo, normal map and trunk UVs)
Writes into <bk001_dir>:
  bk001_codex_cams.png      rows O008 / BK001 at Codex's cameras (close 35.7 degrees down, low alternate), clay and colour
  bk001_gameplay_scale.png  both reference oak crops at 1:1 beside O008 and BK001 at 117 px/m, close and low camera
  bk001_trunk_closeup.png   rows O008 / BK001: the trunk from four sides, clay once and colour four times, same box
  bk001_trunk_reference.png the reference's three trunks (crops, enlarged 3x) beside BK001's trunk (colour, 35.7 degrees)
  bk001_atlas.png           the bark albedo, the normal map, and the albedo with every island border drawn on it
"""
import io, json, struct, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

d8, dk = sys.argv[1], sys.argv[2]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
BG, FG = (28, 28, 28), (230, 230, 230)
CODEX = [("O008 (held working REVIEW)", f"{d8}/renders/codex", "o008"), ("BK001 REVIEW", f"{dk}/renders/codex", "bk001")]
TRUNK = [("O008 (held working REVIEW)", "o008"), ("BK001 REVIEW", "bk001")]


def grid(tiles, cols, tw, th, path):
    rows = (len(tiles) + cols - 1) // cols
    sh = Image.new("RGB", (cols * tw, rows * (th + 22)), BG)
    dr = ImageDraw.Draw(sh)
    for i, (label, im) in enumerate(tiles):
        x, y = (i % cols) * tw, (i // cols) * (th + 22)
        sh.paste(im, (x, y + 22))
        dr.text((x + 6, y + 5), label, fill=FG)
    sh.save(path)


def fit(im, w, h):
    """Scale to fit inside w x h, centred on the sheet's background."""
    k = min(w / im.size[0], h / im.size[1])
    im = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
    p = Image.new("RGB", (w, h), BG)
    p.paste(im, ((w - im.size[0]) // 2, (h - im.size[1]) // 2))
    return p


# Codex's cameras, cropped to the tree (the same crop for every tile)
T = 640
tiles = []
for label, rd, pre in CODEX:
    for mode, view in (("clay", "close"), ("color", "close"), ("clay", "low"), ("color", "low")):
        im = Image.open(f"{rd}/{pre}_{mode}_{view}.png").convert("RGB").crop((180, 150, 820, 790))
        tiles.append((f"{label}: {mode}, Codex {view} camera (crop 640 px of 1000, 1:1)", im))
grid(tiles, 4, T, T, f"{dk}/bk001_codex_cams.png")

# gameplay scale: Codex close camera is 1000 px over 6.5 m = 153.85 px/m; 117 px/m is the oak sheets' scale
k = 117.0 / (1000 / 6.5)
W, H = 520, 580
tiles = [("reference, left oak, 1:1", ref.crop((0, 120, 520, 700)))]
pad = Image.new("RGB", (W, H), BG)
pad.paste(ref.crop((1220, 0, 1740, 400)), (0, 0))
tiles.append(("reference, upper right oak, 1:1", pad))
blank = Image.new("RGB", (W, H), BG)
for view in ("close", "low"):
    if view == "low":
        tiles.append(("", blank))
    for label, rd, pre in CODEX:
        im = Image.open(f"{rd}/{pre}_color_{view}.png").convert("RGB")
        im = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
        cx, cy = im.size[0] // 2, im.size[1] // 2
        tiles.append((f"{label}: Codex {view} camera at 117 px/m",
                      im.crop((cx - W // 2, cy - H // 2, cx + W // 2, cy + H // 2))))
    if view == "low":
        tiles.append(("", blank))
grid(tiles, 4, W, H, f"{dk}/bk001_gameplay_scale.png")

# trunk close-up: the same box and light for both trees
T = 560
tiles = []
for label, pre in TRUNK:
    for mode, view, what in (("clay", "ref", "35.7 degrees down"), ("color", "ref", "35.7 degrees down"), ("color", "front", "front, low"),
                             ("color", "alt", "from the right"), ("color", "back", "from behind")):
        im = Image.open(f"{dk}/renders/trunk/{pre}_{mode}_{view}.png").convert("RGB").resize((T, T), Image.LANCZOS)
        tiles.append((f"{label}: {mode}, trunk {what}", im))
grid(tiles, 5, T, T, f"{dk}/bk001_trunk_closeup.png")

# the reference's trunks beside BK001's
H = 720
tiles = []
for label, box in (("approved reference: left oak trunk (crop, 3x)", (100, 400, 400, 700)),
                   ("approved reference: upper right oak trunk (crop, 3x)", (1340, 140, 1660, 400)),
                   ("approved reference: lower left trunk (crop, 3x)", (0, 910, 300, 1250))):
    c = ref.crop(box)
    tiles.append((label, fit(c.resize((c.size[0] * 3, c.size[1] * 3), Image.LANCZOS), H, H)))
for pre, label in (("o008", "O008"), ("bk001", "BK001")):
    tiles.append((f"{label}: trunk, colour, 35.7 degrees down, neutral rig",
                  fit(Image.open(f"{dk}/renders/trunk/{pre}_color_ref.png").convert("RGB"), H, H)))
grid(tiles, 5, H, H, f"{dk}/bk001_trunk_reference.png")

# atlas: the two maps as stored in the GLB, and the island borders
g = open(f"{dk}/oak_bark_bk001.glb", "rb").read()
cl = struct.unpack_from("<I", g, 12)[0]
j, b = json.loads(g[20:20 + cl]), g[20 + cl + 8:]


def view(i):
    bv = j["bufferViews"][i]
    return b[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]


def acc(i, dt, n):
    a = j["accessors"][i]
    bv = j["bufferViews"][a["bufferView"]]
    return np.frombuffer(b, dt, a["count"] * n, bv.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(a["count"], n)


img = {x["name"]: Image.open(io.BytesIO(view(x["bufferView"]))).convert("RGB") for x in j["images"]}
node = next(n for n in j["nodes"] if n.get("name", "").endswith("_Trunk"))
prim = j["meshes"][node["mesh"]]["primitives"][0]
uv = acc(prim["attributes"]["TEXCOORD_0"], np.float32, 2)
pos = acc(prim["attributes"]["POSITION"], np.float32, 3)
ia = j["accessors"][prim["indices"]]
tri = acc(prim["indices"], {5123: np.uint16, 5125: np.uint32}[ia["componentType"]], 1).reshape(-1, 3)
T = 1024
alb = img["oak_bark_bk001_albedo"].resize((T, T), Image.LANCZOS)
nrm = img["oak_bark_bk001_normal"].resize((T, T), Image.LANCZOS)
wire = alb.copy()
dr = ImageDraw.Draw(wire)
seen = {}
for t in tri:
    for a_, b_ in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
        key = (min(a_, b_), max(a_, b_))
        seen[key] = seen.get(key, 0) + 1
for (a_, b_), n in seen.items():
    if n == 1:                                           # an edge used by one triangle in UV space: an island border
        dr.line([(uv[a_][0] * T, uv[a_][1] * T), (uv[b_][0] * T, uv[b_][1] * T)], fill=(255, 235, 120), width=1)
grid([("oak_bark_bk001_albedo (2048 px, shown at 1024)", alb), ("oak_bark_bk001_normal (2048 px, shown at 1024)", nrm),
      ("albedo with island borders (yellow): 25 islands, one per limb or root", wire)], 3, T, T, f"{dk}/bk001_atlas.png")
print("SHEETS written")
