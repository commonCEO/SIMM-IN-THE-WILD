"""ENV-003 birch coverage pass (Fable). Flat ID render of a birch GLB: what the camera sees of leaves, support cores,
wood, and see-through holes inside the crown. Works on B003 and B004 alike, so both are measured the same way.

  blender -b --factory-startup --python-exit-code 1 -P birch_cover_pass.py -- <glb> <tag> <out_dir> <box>

Foliage triangles are split into islands (vertices welded at 0.01 mm); an island of 30 or more triangles is a
support core (B003's 36-triangle cores), smaller ones are leaves. Cycles, 1 sample, no filtering, emission only,
900 px, the review cameras of render_tree.py framed on <box>. Crown region = leaf + core + wood pixels closed with a
7 px square kernel; see-through = background pixels inside that region. Writes <tag>_cover.json and ID maps.
"""
import bpy, bmesh, math, os, sys, json
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, TAG, OUT, BOX = argv[0], argv[1], argv[2], [float(x) for x in argv[3].split(",")]
os.makedirs(OUT, exist_ok=True)
RES = 900
VIEWS = {"front": (-90, 8), "ref": (-90, 42), "alt": (40, 22)}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
sc = bpy.context.scene

mat = bpy.data.materials.new("id")
mat.use_nodes = True
nt = mat.node_tree
for nd in list(nt.nodes):
    nt.nodes.remove(nd)
at = nt.nodes.new("ShaderNodeAttribute")
at.attribute_name = "cid"
em = nt.nodes.new("ShaderNodeEmission")
mo = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(at.outputs["Color"], em.inputs["Color"])
nt.links.new(em.outputs["Emission"], mo.inputs["Surface"])

counts = {}
for ob in [o for o in sc.objects if o.type == "MESH"]:
    me = ob.data
    is_fol = ob.name.endswith("_Foliage")
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    col = bm.loops.layers.float_color.new("cid")
    seen = set()
    n_core = n_leaf = 0
    bm.faces.ensure_lookup_table()
    for f0 in bm.faces:
        if f0.index in seen:
            continue
        isl, stack = [], [f0]
        seen.add(f0.index)
        while stack:
            f = stack.pop()
            isl.append(f)
            for v in f.verts:
                for g in v.link_faces:
                    if g.index not in seen:
                        seen.add(g.index)
                        stack.append(g)
        ntri = sum(len(f.verts) - 2 for f in isl)
        c = (0.0, 0.0, 0.25, 1.0)
        if is_fol:
            if ntri >= 30:
                c = (0.0, 0.0, 0.5, 1.0)
                n_core += 1
            else:
                c = (0.0, 0.0, 1.0, 1.0)
                n_leaf += 1
        for f in isl:
            for lp in f.loops:
                lp[col] = c
    bm.to_mesh(me)
    bm.free()
    me.materials.clear()
    me.materials.append(mat)
    if is_fol:
        counts = {"leaf_islands": n_leaf, "core_islands": n_core}

sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 1
sc.cycles.use_adaptive_sampling = False
sc.cycles.use_denoising = False
sc.cycles.filter_width = 0.01
sc.cycles.max_bounces = 0
sc.cycles.seed = 0
sc.render.resolution_x = sc.render.resolution_y = RES
sc.render.image_settings.file_format = "OPEN_EXR"
sc.render.image_settings.color_depth = "32"
mn_, mx_ = Vector(BOX[:3]), Vector(BOX[3:])
ctr, rad = (mn_ + mx_) / 2, (mx_ - mn_).length / 2
fov = 2 * math.atan(18 / 50)


def close(m, r):
    def dil(a):
        o = a.copy()
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                o |= np.roll(np.roll(a, dy, 0), dx, 1)
        return o
    return ~dil(~dil(m))


res = {"glb": os.path.basename(GLB), "box": BOX, "resolution": RES, "foliage": counts, "views": {}}
for view, (az, el) in VIEWS.items():
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
    cam = bpy.data.objects.new("cam_" + view, bpy.data.cameras.new("cam_" + view))
    cam.data.lens = 50
    cam.location = ctr + d * (rad / math.sin(fov / 2) * 1.02)
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam
    path = os.path.join(OUT, f"_c_{TAG}_{view}.exr")
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path)
    arr = np.empty(RES * RES * 4, dtype=np.float32)
    img.pixels.foreach_get(arr)
    bpy.data.images.remove(img)
    os.remove(path)
    b = arr.reshape(RES, RES, 4)[..., 2]
    leaf, core, wood = b > 0.75, (b > 0.4) & (b < 0.6), (b > 0.15) & (b < 0.35)
    crown = close(leaf | core, 7)
    holes = crown & ~(leaf | core | wood)
    st = {"leaf_px": int(leaf.sum()), "core_px": int(core.sum()), "wood_px": int(wood.sum()),
          "crown_region_px": int(crown.sum()), "see_through_px": int(holes.sum())}
    st["core_share"] = round(st["core_px"] / max(1, st["leaf_px"] + st["core_px"]), 4)
    st["see_through_share"] = round(st["see_through_px"] / max(1, st["crown_region_px"]), 4)
    st["wood_in_crown_share"] = round(int((wood & crown).sum()) / max(1, st["crown_region_px"]), 4)
    res["views"][view] = st
    rgb = np.full((RES, RES, 3), 0.12, dtype=np.float32)
    rgb[leaf] = (0.45, 0.70, 0.30)
    rgb[core] = (1.0, 0.0, 1.0)
    rgb[wood] = (0.62, 0.55, 0.45)
    rgb[holes] = (0.95, 0.20, 0.15)
    rgba = np.concatenate([rgb, np.ones((RES, RES, 1), dtype=np.float32)], axis=2)
    tim = bpy.data.images.new(f"m_{view}", RES, RES)
    tim.pixels.foreach_set(rgba.ravel())
    tim.filepath_raw = os.path.join(OUT, f"{TAG}_cover_{view}.png")
    tim.file_format = "PNG"
    tim.save()
print("COVER", TAG, json.dumps({v: (s["core_share"], s["see_through_share"]) for v, s in res["views"].items()}))
with open(os.path.join(OUT, f"{TAG}_cover.json"), "w") as fh:
    json.dump(res, fh, indent=1)
