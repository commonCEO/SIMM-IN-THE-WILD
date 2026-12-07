"""ENV-003 foliage gate G005b (Fable): the G005 cluster templates with the four transform corrections Codex approved
in `144ba40`, plus one authored-colour variant of the corrected t1. Every leaf transform is stored explicitly in the
TEMPLATES table below (no random placement); the G005 builder and its outputs are kept unchanged.

Corrections (from the G005 notes' own diagnosis):
  1. t1: the back leaf is shortened (0.60 -> 0.46 of a leaf unit) and lowered under the top outline (no "head").
  2. t2: no height step between sub-roots (no waist); lower and side leaves longer and shallower, so they overlap
     further down the sides; one back-right leaf added to close the back; the back leaf shortened as in t1.
  3. t3: the far-side overhang closed: top leaves towards the far side shortened and lowered, the far-side lower
     leaves lengthened and made shallower.
  4. All: side leaves that turned edge-on are rolled 0.25 to 0.30 rad the other way, so their faces, not their edges,
     make the outline from the reference camera.
Variant t1v: exactly t1's geometry (the build writes a geometry hash to prove it) with a different per-leaf colour
design: several warm upper and shoulder leaves, middle greens through the clump, deep cool greens only in the inner
lower overlap, and a base-to-tip shift inside each leaf. Palette texture and material unchanged; only UVs differ.

  blender -b --factory-startup --python-exit-code 1 -P build_foliage_gate_g005b.py -- <out_dir> <t1|t2|t3|t1v|p0>

Blender Z-up metres; +X is the template's lean side, the reference camera looks along +Y. Each GLB is moved so its
lowest point sits at z = 0, with the cluster's main root above the origin. Parts:
  ENV003_GateG005b_<ID>            identity root empty
    ENV003_GateG005b_<ID>_Foliage   leaves, material oak_foliage
Textures are generated here and embedded. No external files are read. Writes <id>_template.json with the table.
"""
import bpy, bmesh, math, sys, os, json
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
TID = argv[1] if len(argv) > 1 else "t1"
os.makedirs(OUT, exist_ok=True)
NAME = f"ENV003_GateG005b_{TID.upper()}"
UP = Vector((0, 0, 1))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"


def unit(v):
    v = Vector(v)
    return v.normalized() if v.length > 1e-9 else Vector((0, 0, 1))


def rotate(v, axis, ang):
    return Matrix.Rotation(ang, 3, unit(axis)) @ v


PAL_W, PAL_H = 16, 8
fbm = bmesh.new()
fuv = fbm.loops.layers.uv.new("UVMap")


def pal_uv(col, row):
    col = max(0.0, min(PAL_W - 1.0, col))
    row = max(0.0, min(PAL_H - 1.0, row))
    return ((int(col) + 0.5) / PAL_W, (int(row) + 0.5) / PAL_H)


BACK_DARK = 3   # palette columns the underside sits below the top (as G002 to G004)


# ---------------------------------------------------------------- G004 master leaf: rounded blunt outline, convex surface
# Outline: 16 points on a superellipse (exponent 2.6: round, blunt ends, no corners), wider towards the tip (obovate)
# and narrower at the base. Top: a raised centre and two concentric rings (0.55 and 1.0 of the outline), so the
# surface is domed in real geometry; 16 + 32 = 48 triangles. Underside: a shallow lens under the same outline,
# 16 triangles. Closed; 64 triangles. Bends down along its length (droop).
K_OUT = 16
SE_N = 2.6
LEAF4_TRIS = 64
RINGS = [0.55, 1.0]
CEN_U = 0.56


def outline4():
    pts = []
    for k in range(K_OUT):
        t = 2 * math.pi * k / K_OUT
        c, s = math.cos(t), math.sin(t)
        x = 0.5 - 0.5 * math.copysign(abs(c) ** (2 / SE_N), c)        # 0 at the base (t = pi), 1 at the tip (t = 0)
        x = 1.0 - x
        taper = 0.62 + 0.38 * x ** 0.7                                  # narrower base, broad blunt tip
        y = 0.5 * math.copysign(abs(s) ** (2 / SE_N), s) * taper
        pts.append((x, y))
    return pts


OUT4 = outline4()


def add_leaf4(bm, uvl, base, axis, nrm, L, W, light, droop, bulge, colsh=0.0):
    axis = unit(axis)
    nrm = unit(nrm - axis * nrm.dot(axis))
    side = nrm.cross(axis).normalized()
    col = 2 + light * 13

    def place(x, y, h):
        return base + axis * (x * L) + side * (y * W) + nrm * h - nrm * (droop * L * x * x)

    cx = CEN_U
    ctop = bm.verts.new(place(cx, 0.0, bulge * W))
    rings = []
    for s in RINGS:
        ring = []
        for x, y in OUT4:
            px, py = cx + s * (x - cx), s * y
            h = bulge * W * (1.0 - s ** 2.2)                            # convex: high centre, falls to the rim
            ring.append((bm.verts.new(place(px, py, h)), px))
        rings.append(ring)
    cbot = bm.verts.new(place(cx, 0.0, -0.22 * bulge * W))             # shallow lens underside

    def face(vl, dc):
        f = bm.faces.new([v for v, _ in vl])
        f.smooth = True
        for lp, (_, u) in zip(f.loops, vl):
            lp[uvl].uv = pal_uv(col + dc + colsh * (1 - u), u * (PAL_H - 1) + 0.2)
    n = K_OUT
    r0, r1 = rings
    for k in range(n):
        a, b = k, (k + 1) % n
        face(((ctop, cx), r0[b], r0[a]), 0)
        face((r0[a], r0[b], r1[b], r1[a]), 0)
    for k in range(n):
        a, b = k, (k + 1) % n
        face(((cbot, cx), r1[a], r1[b]), -BACK_DARK)



# ---------------------------------------------------------------- templates: every leaf placed by hand
LS = 0.30   # leaf unit in metres (the G004 close-view leaf length); all lengths and roots below are in LS
# Leaf: (sub-root, (dx, dy, dz) from it, yaw deg, pitch deg, roll rad, length, width, light, droop)
#   yaw 0 = +X (lean side), -90 = towards the reference camera; pitch > 0 rises, < 0 rolls down.
#   light is the palette position (0 cool and dark .. 1 warm); width is a fraction of length.
TEMPLATES = {
    "t1": {
        "note": "G005 t1 with the G005b corrections: back leaf shortened and lowered under the top outline; side leaves rolled to show their faces",
        "roots": {"A": (0.0, 0.0, 0.0), "B": (0.22, -0.04, 0.04), "C": (-0.18, 0.08, 0.0)},
        "leaves": [
            ("C", (0.12, -0.08, 0.02), 92, 8, 0.00, 0.46, 0.90, 0.50, 0.10),       # back, short, tucked under the cross (was 0.60 at +20 deg)
            ("B", (0, 0.08, -0.06), 62, -40, -0.15, 0.86, 0.88, 0.40, 0.24),      # back right, rolling down (closes the back)
            ("C", (0, 0, 0), 172, -34, -0.30, 0.86, 0.88, 0.44, 0.22),    # left side, face turned to the front (roll was +0.20)
            ("B", (0, 0, 0), -8, -32, 0.25, 1.00, 0.88, 0.50, 0.24),      # lean side, long, face turned to the front (was -0.20)
            ("A", (0, 0, 0), -128, -40, 0.25, 0.90, 0.88, 0.42, 0.24),    # front left, rolling down
            ("B", (0, 0, 0), -62, -42, -0.20, 0.98, 0.90, 0.46, 0.26),    # front right, rolling down
            ("A", (0, -0.06, -0.14), -95, -58, 0.00, 0.74, 0.82, 0.34, 0.14),   # tucked under the front
            ("C", (0, 0, 0.12), -38, -18, 0.10, 0.76, 0.88, 0.56, 0.18),  # shoulder, crosses to the front right
            ("B", (0, 0, 0.12), -148, -20, -0.10, 0.72, 0.88, 0.58, 0.18),  # shoulder, crosses to the front left
            ("A", (0.04, 0.04, 0.22), -25, -14, 0.00, 0.62, 0.92, 0.78, 0.14),  # warm leaf on the cross
        ],
    },
    "t2": {
        "note": "G005 t2 with the G005b corrections: no height step between sub-roots (no waist), longer and shallower lower leaves, short back leaf, side leaves rolled",
        "roots": {"A": (0.0, 0.0, 0.0), "B": (-0.08, 0.12, 0.0), "C": (0.14, -0.06, -0.02)},
        "leaves": [
            ("B", (0.06, -0.10, 0.04), 86, 10, 0.00, 0.46, 0.90, 0.50, 0.10),  # back, short, under the top leaves (was 0.62 at +22 deg)
            ("B", (-0.04, 0.04, -0.06), 140, -36, 0.20, 0.90, 0.88, 0.40, 0.24),   # back left, rolling down, longer
            ("C", (0, 0.08, -0.04), 62, -38, -0.10, 0.88, 0.88, 0.40, 0.24),   # back right, rolling down: added to close the back
            ("C", (0, 0, 0), 15, -32, 0.30, 0.94, 0.86, 0.44, 0.22),     # right side, longer, face to the front (roll was -0.20)
            ("A", (0, 0, 0), -150, -34, -0.30, 0.96, 0.88, 0.44, 0.24),  # front left, longer, face to the front (was +0.20)
            ("C", (0, 0, 0), -72, -40, -0.10, 0.96, 0.88, 0.42, 0.26),   # front right, longer and shallower
            ("A", (-0.04, -0.06, -0.12), -112, -60, 0.00, 0.72, 0.82, 0.32, 0.14),
            ("B", (0, 0, 0.08), -82, -24, 0.15, 0.70, 0.88, 0.58, 0.20),  # leaf over the top to the front, shorter
            ("C", (0, 0, 0.10), 125, 4, -0.20, 0.56, 0.88, 0.56, 0.10),   # crosses it towards the back
            ("B", (0.04, -0.06, 0.20), -40, -12, 0.00, 0.60, 0.92, 0.76, 0.14),  # warm leaf
        ],
    },
    "t3": {
        "note": "G005 t3 with the G005b corrections: far-side top leaves shortened and lowered, far-side lower leaves lengthened and shallower, side leaves rolled",
        "roots": {"A": (0.0, 0.0, 0.0), "B": (-0.24, -0.02, -0.02), "C": (0.18, 0.10, 0.02)},
        "leaves": [
            ("C", (0, 0.06, -0.06), 80, -36, 0.00, 0.86, 0.88, 0.40, 0.24),       # back, rolling down (closes the back)
            ("C", (0, 0, 0), 18, -30, 0.30, 0.82, 0.86, 0.44, 0.22),     # right side, face to the front (roll was -0.20)
            ("B", (0, 0, 0), 162, -34, -0.30, 1.02, 0.88, 0.48, 0.26),   # left side, face to the front (was +0.20)
            ("B", (0, 0, 0), -148, -36, 0.20, 1.00, 0.88, 0.42, 0.26),   # far-side front left, longer and shallower (was 0.92 at -44)
            ("A", (0, 0, 0), -88, -34, 0.00, 0.96, 0.88, 0.44, 0.26),    # front, longer and shallower (was 0.92 at -40)
            ("B", (0.06, -0.06, -0.12), -128, -58, 0.00, 0.72, 0.82, 0.32, 0.14),
            ("C", (0, 0, 0.10), -168, -24, 0.10, 0.70, 0.88, 0.56, 0.20),  # long leaf across the top, shortened (was 0.86 at -16)
            ("A", (0, 0.04, 0.08), 128, -6, -0.10, 0.52, 0.88, 0.54, 0.10),  # crosses towards the back, lowered (was 0.58 at +12)
            ("B", (0.10, 0, 0.16), -62, -16, 0.00, 0.64, 0.92, 0.74, 0.14),   # warm leaf
            ("C", (0, -0.02, 0.14), -28, -20, 0.00, 0.56, 0.90, 0.68, 0.14),  # smaller warm leaf
        ],
    },
}

# Authored-colour variant (G005b): the EXACT t1 geometry with a different per-leaf colour design. Only the palette
# column each leaf samples changes, plus a base-to-tip shift inside each leaf (the base, which sits inside the clump,
# samples COLSH palette columns cooler than the tip). The palette texture and the material are unchanged.
# Per leaf in t1 order: (light, colsh). Several upper and shoulder leaves warm, middle greens through the clump,
# deep cool greens kept for the inner lower overlap.
VARIANTS = {
    "t1v": {"base": "t1", "colors": [
        (0.72, -2.0),   # back, short: upper middle green
        (0.40, -1.5),   # back right, rolling down: cool lower
        (0.64, -2.0),   # left side: middle green
        (0.80, -2.5),   # lean side, long: warm shoulder
        (0.58, -2.0),   # front left, rolling down: middle green
        (0.66, -2.5),   # front right, rolling down: middle green
        (0.24, 0.0),    # tucked under the front: deep cool
        (0.90, -2.5),   # shoulder: warm
        (0.86, -2.5),   # shoulder: warm
        (0.97, -2.0),   # top leaf on the cross: warmest
    ]},
}

# The G004 hand proof, exactly as built in build_foliage_gate_g004.py (its own entry format), for comparison.
G004_HAND = [(165, 18, 0.00, 0.66, 0.84, 0.42, 0.08, 0.000), (-118, 6, 0.15, 0.80, 0.86, 0.45, 0.12, 0.000),
             (92, -4, -0.25, 0.88, 0.88, 0.47, 0.18, 0.010), (-62, -12, 0.30, 0.96, 0.88, 0.50, 0.22, 0.015),
             (38, -20, -0.30, 1.04, 0.90, 0.52, 0.24, 0.020), (-14, -24, 0.10, 1.00, 0.88, 0.53, 0.26, 0.025),
             (70, 6, -0.35, 0.74, 0.86, 0.58, 0.12, 0.050), (-30, 2, 0.25, 0.70, 0.86, 0.57, 0.14, 0.055),
             (24, 6, -0.10, 0.66, 0.90, 0.76, 0.12, 0.070)]


def leaf_axes(yaw, pitch, roll):
    yv, pv = math.radians(yaw), math.radians(pitch)
    ax = Vector((math.cos(yv) * math.cos(pv), math.sin(yv) * math.cos(pv), math.sin(pv)))
    return ax, rotate(unit(UP - ax * UP.dot(ax)), ax, roll)


leaf_count = 0
table = None
if TID == "p0":
    for yaw, pitch, roll, lk, wk, lt, dr, lift in G004_HAND:
        ax, nr = leaf_axes(yaw, pitch, roll)
        r0 = ax * (0.06 * LS) + UP * (lift * LS * 2.0) + (Vector((0.10 * LS, 0, 0)) if lt > 0.7 else Vector())
        add_leaf4(fbm, fuv, r0, ax, nr, LS * lk, LS * lk * wk, lt, dr, 0.20)
        leaf_count += 1
    table = {"note": "G004 hand proof, rebuilt unchanged", "entries": G004_HAND}
else:
    var = VARIANTS.get(TID)
    tp = TEMPLATES[var["base"] if var else TID]
    for k, (rid, off, yaw, pitch, roll, lk, wk, lt, dr) in enumerate(tp["leaves"]):
        ax, nr = leaf_axes(yaw, pitch, roll)
        r0 = (Vector(tp["roots"][rid]) + Vector(off)) * LS + ax * (0.06 * LS)
        cs = 0.0
        if var:
            lt, cs = var["colors"][k]
        add_leaf4(fbm, fuv, r0, ax, nr, LS * lk, LS * lk * wk, lt, dr, 0.20, cs)
        leaf_count += 1
    table = dict(tp, colour_variant=var) if var else tp

fme = bpy.data.meshes.new("foliage")
fbm.to_mesh(fme)
fbm.free()
foliage = bpy.data.objects.new(f"{NAME}_Foliage", fme)
scene.collection.objects.link(foliage)
dz = -min(v.co.z for v in fme.vertices)
fme.transform(Matrix.Translation((0, 0, dz)))
fme.update()


# ---------------------------------------------------------------- textures and materials
def make_image(name, w, h, fn):
    img = bpy.data.images.new(name, w, h, alpha=False)
    px = [0.0] * (w * h * 4)
    for y in range(h):
        for x in range(w):
            r, g, b = fn(x, y)
            i = (y * w + x) * 4
            px[i:i + 4] = (r, g, b, 1.0)
    img.pixels.foreach_set(px)
    img.update()
    img.pack()
    return img


def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexc(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


# cool dark interior -> warm yellow-green top (the G001 to G004 palette, unchanged).
stops = [(0.0, hexc("2E4322")), (0.22, hexc("41602A")), (0.45, hexc("638A2F")), (0.68, hexc("93AD35")),
         (0.86, hexc("BFC43E")), (1.0, hexc("DCD558"))]


def pal_fn(x, y):
    t = x / (PAL_W - 1)
    for k in range(len(stops) - 1):
        if stops[k][0] <= t <= stops[k + 1][0]:
            a, b = stops[k], stops[k + 1]
            f = (t - a[0]) / (b[0] - a[0])
            c = [a[1][i] * (1 - f) + b[1][i] * f for i in range(3)]
            break
    tip = y / (PAL_H - 1)
    m = 1.02 - 0.05 * tip
    return tuple(srgb_to_lin(min(1.0, v * m)) for v in c)


img_pal = make_image("oak_foliage_palette", PAL_W, PAL_H, pal_fn)


def make_mat(name, img, rough, spec):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Linear"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular"].default_value = spec
    bsdf.inputs["Metallic"].default_value = 0.0
    return m


foliage.data.materials.append(make_mat("oak_foliage", img_pal, 0.78, 0.28))

root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
foliage.parent = root

tag = f"gate_g005b_{TID}"
glb = os.path.join(OUT, f"{tag}.glb")
blend = os.path.join(OUT, f"{tag}.blend")
bpy.ops.object.select_all(action="DESELECT")
for o in (root, foliage):
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True,
                          export_yup=True, export_cameras=False, export_lights=False, export_animations=False,
                          export_extras=False, export_materials="EXPORT", export_texcoords=True,
                          export_normals=True, export_colors=False, export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)

ftris = sum(len(q.vertices) - 2 for q in fme.polygons)
import hashlib
geo = hashlib.sha256(json.dumps([[round(c, 6) for c in v.co] for v in fme.vertices]).encode()).hexdigest()
info = {"study": "G005b", "template": TID, "geometry_sha256": geo, "leaves": leaf_count, "leaf_tris_each": LEAF4_TRIS,
        "foliage_tris": ftris, "total_tris": ftris, "leaf_unit_m": LS}
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, f"{tag}_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
with open(os.path.join(OUT, f"{tag}_template.json"), "w") as fh:
    json.dump(table, fh, indent=1)
