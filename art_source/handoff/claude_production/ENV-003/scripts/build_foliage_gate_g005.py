"""ENV-003 foliage gate G005 (Fable): authored cluster templates. Per Codex's G004 review (`d267040`): three
deliberately hand-placed, asymmetric cluster templates of about nine G004 master leaves each, built from the G004
hand proof, with every leaf transform stored explicitly in the TEMPLATES table below (no random placement). One
short back leaf rises from under the top layer (t1, t2), the other back leaves roll down to close the back, shoulder
leaves cross and interlock, front and side leaves roll down, a short tucked leaf closes the underside, and the warm
leaf lies across the upper overlap touching its neighbours. Each leaf roots on one of two or
three sub-roots, not a single centre, to break the radial flower outline. No support volume: the mass comes from the
overlapped leaves. Deterministic.

  blender -b --factory-startup --python-exit-code 1 -P build_foliage_gate_g005.py -- <out_dir> <p0|t1|t2|t3>

p0 rebuilds the G004 hand proof alone (same leaves, same numbers) for side-by-side review; t1, t2, t3 are the new
templates. Blender Z-up metres; +X is the template's lean side, the reference camera looks along +Y. Each GLB is
moved so its lowest point sits at z = 0, with the cluster's main root above the origin. Parts:
  ENV003_GateG005_<ID>            identity root empty
    ENV003_GateG005_<ID>_Foliage   leaves, material oak_foliage
Textures are generated here and embedded. No external files are read. Writes <id>_template.json with the table.
"""
import bpy, bmesh, math, sys, os, json
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
TID = argv[1] if len(argv) > 1 else "t1"
os.makedirs(OUT, exist_ok=True)
NAME = f"ENV003_GateG005_{TID.upper()}"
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
        "note": "lean-heavy lobe: weight to the right and front, crossed shoulder pair, one warm leaf across the cross",
        "roots": {"A": (0.0, 0.0, 0.0), "B": (0.22, -0.04, 0.04), "C": (-0.18, 0.08, 0.0)},
        "leaves": [
            ("C", (0.10, -0.04, 0.06), 92, 20, 0.00, 0.60, 0.90, 0.50, 0.10),      # back, rising from under the cross
            ("B", (0, 0.08, -0.06), 62, -40, -0.15, 0.86, 0.88, 0.40, 0.24),      # back right, rolling down (closes the back)
            ("C", (0, 0, 0), 172, -34, 0.20, 0.86, 0.88, 0.44, 0.22),     # left side, rolling down
            ("B", (0, 0, 0), -8, -32, -0.20, 1.00, 0.88, 0.50, 0.24),     # lean side, long
            ("A", (0, 0, 0), -128, -40, 0.25, 0.90, 0.88, 0.42, 0.24),    # front left, rolling down
            ("B", (0, 0, 0), -62, -42, -0.20, 0.98, 0.90, 0.46, 0.26),    # front right, rolling down
            ("A", (0, -0.06, -0.14), -95, -58, 0.00, 0.74, 0.82, 0.34, 0.14),   # tucked under the front
            ("C", (0, 0, 0.12), -38, -18, 0.10, 0.76, 0.88, 0.56, 0.18),  # shoulder, crosses to the front right
            ("B", (0, 0, 0.12), -148, -20, -0.10, 0.72, 0.88, 0.58, 0.18),  # shoulder, crosses to the front left
            ("A", (0.04, 0.04, 0.22), -25, -14, 0.00, 0.62, 0.92, 0.78, 0.14),  # warm leaf on the cross
        ],
    },
    "t2": {
        "note": "tall back-leaning lobe: narrower, roots stepped up to the back, a long leaf reaching over the top",
        "roots": {"A": (0.0, 0.0, 0.0), "B": (-0.08, 0.14, 0.10), "C": (0.14, -0.06, -0.02)},
        "leaves": [
            ("B", (0.04, -0.08, 0.04), 86, 22, 0.00, 0.62, 0.90, 0.50, 0.10),  # back, rising from under the top leaves
            ("B", (-0.04, 0.04, -0.06), 140, -38, 0.20, 0.84, 0.88, 0.40, 0.24),   # back left, rolling down (closes the back)
            ("C", (0, 0, 0), 15, -28, -0.20, 0.80, 0.86, 0.44, 0.22),
            ("A", (0, 0, 0), -150, -36, 0.20, 0.88, 0.88, 0.44, 0.24),
            ("C", (0, 0, 0), -72, -44, -0.10, 0.88, 0.88, 0.42, 0.26),
            ("A", (-0.04, -0.06, -0.12), -112, -60, 0.00, 0.72, 0.82, 0.32, 0.14),
            ("B", (0, 0, 0.08), -82, -24, 0.15, 0.78, 0.88, 0.58, 0.20),  # long leaf over the top to the front
            ("C", (0, 0, 0.10), 125, 10, -0.20, 0.58, 0.88, 0.56, 0.10),  # crosses it towards the back
            ("B", (0.04, -0.06, 0.20), -40, -12, 0.00, 0.60, 0.92, 0.76, 0.14),  # warm leaf
        ],
    },
    "t3": {
        "note": "low, wide drooping lobe: weight to the left and front, flatter, two warm leaves of different size",
        "roots": {"A": (0.0, 0.0, 0.0), "B": (-0.24, -0.02, -0.02), "C": (0.18, 0.10, 0.02)},
        "leaves": [
            ("C", (0, 0.06, -0.06), 80, -36, 0.00, 0.86, 0.88, 0.40, 0.24),       # back, rolling down (closes the back)
            ("C", (0, 0, 0), 18, -30, -0.20, 0.82, 0.86, 0.44, 0.22),
            ("B", (0, 0, 0), 162, -34, 0.20, 1.02, 0.88, 0.48, 0.26),
            ("B", (0, 0, 0), -148, -44, 0.20, 0.92, 0.88, 0.42, 0.26),
            ("A", (0, 0, 0), -88, -40, 0.00, 0.92, 0.88, 0.44, 0.26),
            ("B", (0.06, -0.06, -0.12), -128, -58, 0.00, 0.72, 0.82, 0.32, 0.14),
            ("C", (0, 0, 0.10), -168, -16, 0.10, 0.86, 0.88, 0.56, 0.20),  # long leaf across the top to the left
            ("A", (0, 0.04, 0.10), 128, 12, -0.10, 0.58, 0.88, 0.54, 0.10),
            ("B", (0.10, 0, 0.16), -62, -16, 0.00, 0.64, 0.92, 0.74, 0.14),   # warm leaf
            ("C", (0, -0.02, 0.14), -28, -20, 0.00, 0.56, 0.90, 0.68, 0.14),  # smaller warm leaf
        ],
    },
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
    tp = TEMPLATES[TID]
    for rid, off, yaw, pitch, roll, lk, wk, lt, dr in tp["leaves"]:
        ax, nr = leaf_axes(yaw, pitch, roll)
        r0 = (Vector(tp["roots"][rid]) + Vector(off)) * LS + ax * (0.06 * LS)
        add_leaf4(fbm, fuv, r0, ax, nr, LS * lk, LS * lk * wk, lt, dr, 0.20)
        leaf_count += 1
    table = tp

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

tag = f"gate_g005_{TID}"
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
info = {"study": "G005", "template": TID, "leaves": leaf_count, "leaf_tris_each": LEAF4_TRIS,
        "foliage_tris": ftris, "total_tris": ftris, "leaf_unit_m": LS}
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, f"{tag}_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
with open(os.path.join(OUT, f"{tag}_template.json"), "w") as fh:
    json.dump(table, fh, indent=1)
