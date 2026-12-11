"""ENV-007 GU002: the three GU001 grass tufts with slender blades (Fable). Builder.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_gu002.py -- <out_dir>

Writes <out_dir>/gu002_tufts.blend, grass_tuft_gu002_a.glb, grass_tuft_gu002_b.glb, grass_tuft_gu002_c.glb and
gu002_build_info.json. No random numbers: every blade is one row of the tables below, so the same script gives the
same files. Run on one thread (-t 1): Blender computes export tangents on several threads otherwise and the last
bit of some floats then varies from run to run.

What changed against GU001 (Codex's native review E049: GU001 reads as broad-leaf seedlings, not short grass)
  Blade proportions only. A blade is now 0.8 to 1.15 cm wide at its widest against 2.3 to 2.8 cm, on the same 6 to
  11 cm of length. The widest place is at 30 % of the length; from there the width falls without a step to the tip.
  The blades stand more upright at the root and bend over along their length.
What is held from GU001
  The family (A upright bundle, B open spread, C leaning sweep), the blade counts 8, 9 and 9, the root points, each
  blade's place in its fan (azimuth), its number of levels, its value factor and its tip share; the palette and the
  pigment rule; the material values; linear COLOR_0; the UV convention; the folded sheet; the grounded pivot.

What one tuft is
  One mesh object at the origin, also the only node of its GLB. Blender units are metres, +Z up, the front is -Y;
  the exporter writes glTF +Y up, so in Godot the front is +Z. The roots sit on z = 0.
  A tuft is 8 or 9 blades that grow from 2 or 3 root points. A blade is a folded sheet: three vertices across
  (left edge, raised midrib, right edge) at 3 or 4 levels along its length, closed by one tip vertex. That is 10 or
  14 triangles a blade. The sheet has no thickness, so the material is double-sided.
  Smooth shading, plain geometry normals, no custom normals.

Colour (as GU001)
  Linear vertex colours in the colour attribute "Col" (exported as COLOR_0), wired to the base colour. No texture.
  Each vertex: root colour at the ground, body colour from about half way up, and on the blades marked in the table
  a lighter tip colour towards the tip. A per-blade value factor of 0.95 to 1.05 keeps neighbouring blades apart;
  it is not light. The rule is evaluated at each vertex's own place along the blade.

UV (as GU001)
  TEXCOORD_0 is there for a later shader, not for a texture. Blade i of n takes the column u = (i + 0.1) / n to
  (i + 0.9) / n: left edge, midrib in the middle, right edge. In the GLB v is 0 at the root and 1 at the tip.
"""
import hashlib
import json
import math
import os
import sys

import bpy
from mathutils import Vector

OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
os.makedirs(OUT, exist_ok=True)

MATERIAL = "GU002_Grass"            # the GU001 material values under a new name
ROUGHNESS = 0.95
FOLD = 0.16                      # midrib height as a share of the local blade width
BEND_POW = 1.5                   # how late along the blade the bend happens
STEPS = 96                       # integration steps of the centre line
# places of the levels along the blade, as a share of its length; one level sits on the widest place (0.30)
LEVELS = {4: (0.0, 0.30, 0.60, 0.84), 3: (0.0, 0.30, 0.70)}
# width as a share of the blade's greatest full width: widest at 30 % of the length, then a taper without a step
WIDTH = ((0.0, 0.70), (0.30, 1.0), (0.45, 0.88), (0.62, 0.66), (0.80, 0.40), (0.90, 0.24), (1.0, 0.0))
TONE = (1.00, 1.04, 0.95, 1.02, 0.97, 1.05, 0.98, 1.03, 0.96)    # value factor by blade index, as GU001

# palette, sRGB hex; stored on the vertices in linear light
ROOT_HEX, BODY_HEX, TIP_HEX = "5C7640", "8C9044", "B2B05C"

# Per variant: root points (x, y) in cm, then blades as
#   (root index, azimuth deg, length cm, lean at the root deg, lean at the tip deg, greatest width cm, sweep deg,
#    roll deg, levels, tip share)
# Azimuth is counter-clockwise from +X seen from above. Lean is measured from the vertical. Sweep turns the blade's
# heading along its length, roll twists it about its own axis. Tip share 0 keeps the body colour to the tip.
# Root points, azimuths, levels and tip shares are GU001's, blade for blade.
VARIANTS = {
    "A": {
        "node": "ENV007_GrassTuft_GU002_A", "file": "grass_tuft_gu002_a.glb",
        "character": "upright bundle: the tallest, two root points, three blades stand and five arch out",
        "roots": ((-1.1, 0.4), (1.3, -0.6)),
        "blades": (
            (0, 100, 10.2, 6, 40, 1.15, 14, 10, 4, 0.8),
            (0, 165, 9.4, 18, 68, 1.05, -12, -8, 4, 0.3),
            (0, 215, 7.6, 26, 78, 0.90, 10, 8, 3, 0.0),
            (0, 40, 8.2, 14, 60, 1.00, -14, -10, 3, 0.5),
            (1, 330, 9.8, 10, 52, 1.10, 14, 8, 4, 0.6),
            (1, 20, 7.2, 24, 76, 0.90, -10, 6, 3, 0.0),
            (1, 280, 9.0, 20, 72, 1.05, 12, -8, 4, 0.2),
            (1, 235, 6.6, 28, 80, 0.85, -10, 8, 3, 0.0),
        ),
    },
    "B": {
        "node": "ENV007_GrassTuft_GU002_B", "file": "grass_tuft_gu002_b.glb",
        "character": "open spread: low and wide, three fans of 4, 3 and 2 blades, one open side",
        "roots": ((-1.5, -0.3), (1.4, -0.9), (0.5, 1.6)),
        "blades": (
            (0, 150, 7.8, 30, 80, 0.95, -12, 8, 3, 0.2),
            (0, 182, 9.6, 26, 78, 1.10, 12, -8, 4, 0.5),
            (0, 212, 8.4, 30, 82, 1.00, -10, 8, 3, 0.0),
            (0, 240, 6.6, 34, 84, 0.85, 10, -6, 3, 0.0),
            (1, 318, 9.8, 26, 78, 1.10, -14, 8, 4, 0.7),
            (1, 345, 8.0, 30, 80, 0.95, 12, -6, 3, 0.3),
            (1, 290, 7.2, 34, 84, 0.90, 10, 6, 3, 0.0),
            (2, 70, 8.8, 24, 74, 1.00, 14, -8, 3, 0.4),
            (2, 98, 7.4, 8, 40, 0.90, -10, 8, 3, 0.6),
        ),
    },
    "C": {
        "node": "ENV007_GrassTuft_GU002_C", "file": "grass_tuft_gu002_c.glb",
        "character": "leaning sweep: most blades lean one way, two short blades answer on the other side",
        "roots": ((-3.2, 0.3), (-0.8, -1.0)),
        "blades": (
            (0, 5, 11.0, 20, 68, 1.15, 12, 8, 4, 0.7),
            (0, 34, 9.4, 16, 62, 1.05, -12, -8, 4, 0.3),
            (0, -30, 8.6, 26, 78, 0.95, 10, 6, 3, 0.0),
            (0, 74, 7.8, 12, 54, 0.90, -10, -6, 3, 0.5),
            (0, 170, 6.2, 20, 68, 0.80, 10, 6, 3, 0.0),
            (1, -8, 9.2, 28, 80, 1.00, -12, 6, 3, 0.4),
            (1, 22, 7.6, 24, 74, 0.90, 12, -6, 3, 0.0),
            (1, 215, 6.2, 18, 64, 0.80, -10, 6, 3, 0.2),
            (1, -54, 7.4, 30, 82, 0.85, 10, -6, 3, 0.0),
        ),
    },
}


def to_linear(hex6):
    out = []
    for i in (0, 2, 4):
        c = int(hex6[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return Vector(out)


ROOT, BODY, TIP = to_linear(ROOT_HEX), to_linear(BODY_HEX), to_linear(TIP_HEX)


def sstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def width_at(t):
    for (t0, w0), (t1, w1) in zip(WIDTH, WIDTH[1:]):
        if t <= t1:
            return w0 + (w1 - w0) * (t - t0) / (t1 - t0)
    return 0.0


def colour_at(t, tip_share, tone):
    c = ROOT.lerp(BODY, sstep(0.0, 0.55, t))
    c = c.lerp(TIP, tip_share * sstep(0.45, 1.0, t))
    return tuple(round(v * tone, 5) for v in c)


def centre_line(root, az, length, lean0, lean1, sweep):
    """Points, tangents and headings at STEPS + 1 stations of equal arc length."""
    p = Vector((root[0], root[1], 0.0))
    ds = length / STEPS
    pts, tans, heads = [], [], []
    for i in range(STEPS + 1):
        t = i / STEPS
        lean = math.radians(lean0 + (lean1 - lean0) * t ** BEND_POW)
        head = math.radians(az + sweep * t ** 1.5)
        d = Vector((math.sin(lean) * math.cos(head), math.sin(lean) * math.sin(head), math.cos(lean)))
        if i:
            p = p + (prev_d + d) * (0.5 * ds)
        pts.append(p.copy())
        tans.append(d)
        heads.append(head)
        prev_d = d
    return pts, tans, heads


def build_variant(key, spec):
    verts, tris, uvs, cols, rows = [], [], [], [], []
    n = len(spec["blades"])
    for bi, (ri, az, length, lean0, lean1, width, sweep, roll, levels, tip_share) in enumerate(spec["blades"]):
        root = Vector(spec["roots"][ri]) * 0.01
        pts, tans, heads = centre_line(root, az, length * 0.01, lean0, lean1, sweep)
        base = len(verts)
        u0, um, u1 = (bi + 0.1) / n, (bi + 0.5) / n, (bi + 0.9) / n
        tone = TONE[bi]
        for t in LEVELS[levels]:
            k = round(t * STEPS)
            p, tan = pts[k], tans[k]
            side = Vector((-math.sin(heads[k]), math.cos(heads[k]), 0.0))
            up = tan.cross(side)                      # the blade's upper face looks this way
            r = math.radians(roll) * t
            side, up = side * math.cos(r) + up * math.sin(r), up * math.cos(r) - side * math.sin(r)
            w = width * 0.01 * width_at(t)
            c = colour_at(t, tip_share, tone)
            for q, u in ((p - side * (w / 2), u0), (p + up * (FOLD * w), um), (p + side * (w / 2), u1)):
                verts.append(tuple(round(v, 6) for v in q))
                uvs.append((u, 1.0 - t))              # Blender v; the exporter writes 1 - v, so the GLB has v = t
                cols.append(c)
        verts.append(tuple(round(v, 6) for v in pts[STEPS]))
        uvs.append((um, 0.0))
        cols.append(colour_at(1.0, tip_share, tone))
        tip = len(verts) - 1
        for lv in range(levels - 1):
            l0, m0, r0 = base + 3 * lv, base + 3 * lv + 1, base + 3 * lv + 2
            l1, m1, r1 = l0 + 3, m0 + 3, r0 + 3
            tris += [(l0, l1, m1), (l0, m1, m0), (m0, m1, r0), (m1, r1, r0)]
        l0, m0, r0 = base + 3 * (levels - 1), base + 3 * (levels - 1) + 1, base + 3 * (levels - 1) + 2
        tris += [(l0, tip, m0), (m0, tip, r0)]
        # each triangle must face the blade's upper side
        k = round(LEVELS[levels][0] * STEPS)
        for ti in range(len(tris) - ((levels - 1) * 4 + 2), len(tris)):
            a, b, c3 = (Vector(verts[i]) for i in tris[ti])
            mid_t = min(range(STEPS + 1), key=lambda j: (pts[j] - (a + b + c3) / 3).length_squared)
            side = Vector((-math.sin(heads[mid_t]), math.cos(heads[mid_t]), 0.0))
            if (b - a).cross(c3 - a).dot(tans[mid_t].cross(side)) < 0:
                tris[ti] = (tris[ti][0], tris[ti][2], tris[ti][1])
        widths = [round(width * width_at(t), 4) for t in LEVELS[levels]]
        rows.append({"blade": bi, "root": ri, "azimuth_deg": az, "length_cm": length, "lean_root_deg": lean0,
                     "lean_tip_deg": lean1, "width_cm": width, "sweep_deg": sweep, "roll_deg": roll, "levels": levels,
                     "level_places": list(LEVELS[levels]), "full_width_cm_at_levels": widths,
                     "length_over_width": round(length / max(widths), 2),
                     "tip_share": tip_share, "tone": tone, "triangles": (levels - 1) * 4 + 2,
                     "tip_m": [round(v, 5) for v in pts[STEPS]]})

    mesh = bpy.data.meshes.new(spec["node"])
    mesh.from_pydata(verts, [], tris)
    for poly in mesh.polygons:
        poly.use_smooth = True
    mesh.uv_layers.new(name="UVMap")
    mesh.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    # fetch both layers again by name: adding a layer moves the others, and a handle taken before that is stale
    uv, col = mesh.uv_layers["UVMap"], mesh.color_attributes["Col"]
    for loop in mesh.loops:
        uv.data[loop.index].uv = uvs[loop.vertex_index]
        col.data[loop.index].color = (*cols[loop.vertex_index], 1.0)
    mesh.color_attributes.active_color = col
    mesh.color_attributes.render_color_index = 0
    mesh.materials.append(material)
    mesh.validate()
    mesh.update()
    obj = bpy.data.objects.new(spec["node"], mesh)
    coll = bpy.data.collections.new("GU002_" + key)
    bpy.context.scene.collection.children.link(coll)
    coll.objects.link(obj)
    xs, ys, zs = zip(*verts)
    info = {"node": spec["node"], "file": spec["file"], "character": spec["character"],
            "roots_cm": [list(r) for r in spec["roots"]], "blades": rows,
            "triangles": len(tris), "vertices": len(verts),
            "bounds_blender_m": {"min": [min(xs), min(ys), min(zs)], "max": [max(xs), max(ys), max(zs)]},
            "height_cm": round(max(zs) * 100, 2),
            "footprint_cm": {"x": round((max(xs) - min(xs)) * 100, 2), "y": round((max(ys) - min(ys)) * 100, 2),
                             "greatest_radius": round(max(math.hypot(x, y) for x, y in zip(xs, ys)) * 100, 2)},
            "vertex_colours_linear": sorted({c for c in cols})}
    return obj, info


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0

material = bpy.data.materials.new(MATERIAL)
material.use_nodes = True
material.use_backface_culling = False            # double-sided: the blades are sheets
nt = material.node_tree
bsdf = nt.nodes["Principled BSDF"]
bsdf.inputs["Roughness"].default_value = ROUGHNESS
bsdf.inputs["Metallic"].default_value = 0.0
attr = nt.nodes.new("ShaderNodeVertexColor")
attr.layer_name = "Col"
attr.location = (-300, 200)
nt.links.new(attr.outputs["Color"], bsdf.inputs["Base Color"])

info = {"packet": "ENV-007 GU002", "blender": bpy.app.version_string, "material": MATERIAL,
        "roughness": ROUGHNESS, "metallic": 0.0, "double_sided": True, "fold": FOLD, "bend_pow": BEND_POW,
        "levels_t": {str(k): list(v) for k, v in LEVELS.items()}, "width_profile": [list(w) for w in WIDTH],
        "palette_srgb_hex": {"root": ROOT_HEX, "body": BODY_HEX, "tip": TIP_HEX},
        "palette_linear": {"root": [round(v, 5) for v in ROOT], "body": [round(v, 5) for v in BODY],
                           "tip": [round(v, 5) for v in TIP]},
        "tone_by_blade": list(TONE), "variants": {}}
objects = {}
for key, spec in VARIANTS.items():
    objects[key], info["variants"][key] = build_variant(key, spec)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "gu002_tufts.blend"))

for key, obj in objects.items():
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    path = os.path.join(OUT, VARIANTS[key]["file"])
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True,
                              export_yup=True, export_cameras=False, export_lights=False, export_animations=False,
                              export_extras=False, export_materials="EXPORT", export_texcoords=True,
                              export_normals=True, export_tangents=True, export_colors=True, export_skins=False,
                              export_morph=False)
    raw = open(path, "rb").read()
    info["variants"][key]["glb_sha256"] = hashlib.sha256(raw).hexdigest()
    info["variants"][key]["glb_bytes"] = len(raw)
    v = info["variants"][key]
    print("BUILT", key, v["triangles"], "triangles", v["vertices"], "vertices, height", v["height_cm"], "cm, footprint",
          v["footprint_cm"], v["glb_sha256"][:12])

json.dump(info, open(os.path.join(OUT, "gu002_build_info.json"), "w"), indent=1)
