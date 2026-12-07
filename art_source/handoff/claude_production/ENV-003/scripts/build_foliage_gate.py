"""ENV-003 foliage construction gate G001 (Fable). One oak branch with three unequal, overlapping foliage sprays,
built two ways on the identical branch, for a like-for-like comparison. Deterministic.

  blender -b --factory-startup --python-exit-code 1 -P build_foliage_gate.py -- <out_dir> <A|B> [seed]

Method A: interconnected irregular support volume (one voxel-remeshed mass for all three sprays, bridged where
          they overlap), its surface integrated with broad dimensional leaves that root into it and flow down
          and out. The volume is the quiet dark interior; leaves carry the lit surface and the silhouette.
Method B: branch-led layered sprays, no volume. Each spray is a fan of twigs on one side of its sub-branch, in an
          upper and a lower layer with a deliberate gap between them; overlapping leaves alternate along each twig
          and droop more towards the tip.

Both use the same branch, spray centres and sizes, leaf model, palette and bark. Blender Z-up metres. The study is
moved so its lowest point sits at z = 0 (it is a study, not a placeable asset). Parts:
  ENV003_GateG001_<M>             identity root empty
    ENV003_GateG001_<M>_Wood       branch, sub-branches and twigs, material oak_bark
    ENV003_GateG001_<M>_Foliage    leaves (and, for A, the support volume), material oak_foliage
Textures are generated here and embedded. No external files are read.
"""
import bpy, bmesh, math, random, sys, os, json, bisect
from mathutils import Vector, Matrix, noise

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
METHOD = argv[1] if len(argv) > 1 else "A"
assert METHOD in ("A", "B")
SEED = int(argv[2]) if len(argv) > 2 else 7
os.makedirs(OUT, exist_ok=True)
NAME = f"ENV003_GateG001_{METHOD}"
UP = Vector((0, 0, 1))
LEAVES_A = 250    # method A leaf cap, set near method B's count so the two cost about the same

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"


def unit(v):
    v = Vector(v)
    return v.normalized() if v.length > 1e-9 else Vector((0, 0, 1))


def perp(v):
    a = Vector((1, 0, 0)) if abs(v.x) < 0.9 else Vector((0, 1, 0))
    return v.cross(a).normalized()


def rotate(v, axis, ang):
    return Matrix.Rotation(ang, 3, unit(axis)) @ v


def bez(p0, c, p1, t):
    return p0 * (1 - t) ** 2 + c * (2 * t * (1 - t)) + p1 * t * t


# ---------------------------------------------------------------- shared branch and sprays (identical for A and B)
srng = random.Random(SEED)          # skeleton stream: same for both methods
B0 = Vector((0.0, 0.0, 0.0))
# spray: centre, radius, flow tilt (direction the spray leans out and down towards), vertical squash
SPRAYS = [
    {"c": Vector((1.18, 0.06, 0.62)), "R": 0.56, "lean": unit((1.0, 0.15, -0.25)), "sq": 0.66},
    {"c": Vector((0.58, -0.38, 0.86)), "R": 0.41, "lean": unit((0.35, -1.0, -0.20)), "sq": 0.70},
    {"c": Vector((0.74, 0.40, 0.30)), "R": 0.31, "lean": unit((0.30, 1.0, -0.45)), "sq": 0.72},
]
# main branch: from the stub out along +X, rising, then the three sub-branches into the back-top of each spray
chains = []   # (points, radii) polylines for the wood


def polyline(p0, c, p1, r0, r1, n, jit=0.012):
    pts, rad = [], []
    for k in range(n + 1):
        t = k / n
        q = bez(p0, c, p1, t)
        if 0 < k < n:
            q += Vector((srng.uniform(-1, 1), srng.uniform(-1, 1), srng.uniform(-1, 1))) * jit
        pts.append(q)
        rad.append(r0 + (r1 - r0) * t)
    return pts, rad


main_end = Vector((1.02, 0.02, 0.48))
main = polyline(B0, Vector((0.45, 0.0, 0.38)), main_end, 0.085, 0.030, 8)
chains.append(main)


def on_main(t):
    k = t * (len(main[0]) - 1)
    i = min(int(k), len(main[0]) - 2)
    f = k - i
    return main[0][i] * (1 - f) + main[0][i + 1] * f, main[1][i] * (1 - f) + main[1][i + 1] * f


for sp, t0 in zip(SPRAYS, (0.92, 0.45, 0.62)):
    # sub-branch enters the spray from behind/below, ending at the spray's flow origin (back-top of the spray)
    sp["origin"] = sp["c"] - sp["lean"] * sp["R"] * 0.45 + UP * sp["R"] * sp["sq"] * 0.35
    p0, r0 = on_main(t0)
    ctrl = (p0 + sp["origin"]) * 0.5 + UP * 0.10
    chains.append(polyline(p0, ctrl, sp["origin"], r0 * 0.75, 0.018, 4))
    sp["base_on_main"] = p0


def spray_shape(sp, u):
    """Point on the spray's outer surface in direction u (unit), with the drooping skirt on its lean side."""
    R, sq = sp["R"], sp["sq"]
    k = 1.0 + 0.14 * noise.noise(sp["c"] * 2.3 + u * 1.9)
    q = Vector((u.x * R, u.y * R, u.z * R * sq)) * k
    hz = Vector((u.x, u.y, 0))
    lean_h = unit(Vector((sp["lean"].x, sp["lean"].y, 0)))
    droop = 0.28 * R * max(0.0, hz.dot(lean_h)) * (0.7 - 0.5 * u.z)
    return sp["c"] + q - UP * droop


# ---------------------------------------------------------------- foliage helpers
rng = random.Random(SEED * 1000 + (11 if METHOD == "A" else 23))
PAL_W, PAL_H = 16, 8
fbm = bmesh.new()
fuv = fbm.loops.layers.uv.new("UVMap")


def pal_uv(col, row):
    col = max(0.0, min(PAL_W - 1.0, col))
    row = max(0.0, min(PAL_H - 1.0, row))
    return ((int(col) + 0.5) / PAL_W, (int(row) + 0.5) / PAL_H)


# Broad leaf with a soft rounded end: 6 outline points, a raised midrib centre (cupped top fan, 6 triangles) and a
# flat underside (4 triangles). Closed; 10 triangles.
OUTLINE = [(0.0, 0.0), (0.25, 0.42), (0.74, 0.46), (1.0, 0.0), (0.74, -0.46), (0.25, -0.42)]   # widest near the tip: blunt, soft end


def add_leaf(base, axis, nrm, L, W, light):
    axis = unit(axis)
    nrm = unit(nrm - axis * nrm.dot(axis))
    side = axis.cross(nrm).normalized()
    vs = []
    for x, y in OUTLINE:
        p = base + axis * (x * L) + side * (y * W) - nrm * (0.18 * W * (abs(y) / 0.44) ** 1.5) \
            - nrm * (0.10 * L * x * x)
        vs.append((fbm.verts.new(p), x))
    top = fbm.verts.new(base + axis * (0.50 * L) + nrm * (0.05 * W))
    col = 2 + light * 13
    n = len(vs)
    for k in range(n):
        a, xa = vs[k]
        b, xb = vs[(k + 1) % n]
        f = fbm.faces.new((a, b, top))
        f.smooth = True
        for lp in f.loops:
            xx = 0.5 if lp.vert is top else (xa if lp.vert is a else xb)
            lp[fuv].uv = pal_uv(col, xx * (PAL_H - 1) + 0.2)
    for tri in ((2, 1, 0), (3, 2, 0), (4, 3, 0), (5, 4, 0)):
        f = fbm.faces.new([vs[t][0] for t in tri])
        f.smooth = True
        for lp, t in zip(f.loops, tri):
            lp[fuv].uv = pal_uv(col - 5, vs[t][1] * (PAL_H - 1) + 0.2)


ALL_C = [sp["c"] for sp in SPRAYS]
ZMIN = min(sp["c"].z - sp["R"] for sp in SPRAYS)
ZMAX = max(sp["c"].z + sp["R"] * sp["sq"] for sp in SPRAYS)


def light_of(q, u_out, sp, depth_dark=0.0):
    """Warm, lit top; cool, dark interior and underside. Not baked scene shadow: a smooth tonal ramp."""
    h = (q.z - ZMIN) / (ZMAX - ZMIN)
    return 0.30 + 0.26 * h + 0.30 * (u_out.z * 0.5 + 0.5) - depth_dark + rng.uniform(-0.05, 0.05)


leaf_count = 0
twig_chains = []
volume_tris = 0

if METHOD == "A":
    # ---- support volume: noisy sub-lumps per spray plus bridges where sprays overlap, voxel-remeshed into one
    #      interconnected mass, then decimated. It sits a little inside the leaf surface.
    vb = bmesh.new()
    lumps = []
    for sp in SPRAYS:
        R = sp["R"]
        lumps.append((sp["c"], R * 0.78, sp["sq"]))
        for j in range(4):
            d = unit(sp["lean"] * 0.8 + Vector((rng.gauss(0, 0.7), rng.gauss(0, 0.7), rng.gauss(0, 0.3))))
            lumps.append((sp["c"] + Vector((d.x, d.y, d.z * sp["sq"])) * R * rng.uniform(0.30, 0.45),
                          R * rng.uniform(0.42, 0.58), sp["sq"]))
    for i in range(len(SPRAYS)):
        for j in range(i + 1, len(SPRAYS)):
            a, b = SPRAYS[i], SPRAYS[j]
            if (a["c"] - b["c"]).length < 1.05 * (a["R"] + b["R"]):
                lumps.append(((a["c"] + b["c"]) * 0.5, 0.42 * min(a["R"], b["R"]), 0.8))
    for c, r, sq in lumps:
        m = bmesh.ops.create_icosphere(vb, subdivisions=2, radius=r)
        for v in m["verts"]:
            u = unit(v.co)
            k = 1.0 + 0.18 * noise.noise(c * 3.0 + u * 2.2)
            v.co = c + Vector((v.co.x, v.co.y, v.co.z * sq)) * k
    vme = bpy.data.meshes.new("vol")
    vb.to_mesh(vme)
    vb.free()
    vol = bpy.data.objects.new("vol", vme)
    scene.collection.objects.link(vol)
    bpy.context.view_layer.objects.active = vol
    vol.select_set(True)
    rm = vol.modifiers.new("remesh", "REMESH")
    rm.mode = "VOXEL"
    rm.voxel_size = 0.035
    bpy.ops.object.modifier_apply(modifier="remesh")
    sm = vol.modifiers.new("smooth", "SMOOTH")
    sm.factor = 0.8
    sm.iterations = 6
    bpy.ops.object.modifier_apply(modifier="smooth")
    dc = vol.modifiers.new("dec", "DECIMATE")
    dc.ratio = 1.0
    nf = len(vol.data.polygons)
    dc.ratio = min(1.0, 520.0 / max(1, nf * 2))   # about 520 triangles for the whole volume
    bpy.ops.object.modifier_apply(modifier="dec")
    bpy.ops.object.select_all(action="DESELECT")

    def nearest_spray(q):
        return min(SPRAYS, key=lambda s: (q - s["c"]).length / s["R"])

    # copy the volume into the foliage bmesh with palette UVs (dark, quiet interior tones)
    vb = bmesh.new()
    vb.from_mesh(vol.data)
    bmesh.ops.triangulate(vb, faces=vb.faces[:])
    vb.normal_update()
    vmap = {}
    for v in vb.verts:
        sp = nearest_spray(v.co)
        vmap[v.index] = fbm.verts.new(v.co - v.normal * 0.05 * sp["R"] / 0.4)   # sits just inside the leaves
    surf = []   # (point, normal, area) for leaf placement
    for f in vb.faces:
        nf = fbm.faces.new([vmap[v.index] for v in f.verts])
        nf.smooth = True
        for lp, v in zip(nf.loops, f.verts):
            sp = nearest_spray(v.co)
            lt = 0.12 + 0.16 * (v.co.z - ZMIN) / (ZMAX - ZMIN) + 0.10 * (v.normal.z * 0.5 + 0.5)
            lp[fuv].uv = pal_uv(2 + lt * 13, 3)
        surf.append((f.calc_center_median(), f.normal.copy(), f.calc_area()))
        volume_tris += 1
    vb.free()
    bpy.data.objects.remove(vol)

    # ---- broad leaves on the volume surface: area-weighted samples with spacing, rooted into the volume
    tot = sum(a for _, _, a in surf)
    cum, acc = [], 0.0
    for _, _, a in surf:
        acc += a
        cum.append(acc)
    placed = []
    tries = 0
    while tries < 6000 and leaf_count < LEAVES_A:
        tries += 1
        k = bisect.bisect_left(cum, rng.random() * tot)
        p, n, _ = surf[min(k, len(surf) - 1)]
        if n.z < -0.55:
            continue                      # underside stays as the dark interior
        sp = nearest_spray(p)
        L = rng.uniform(0.20, 0.29) * (0.85 + 0.25 * max(0.0, n.z))
        if any((p - q).length < 0.36 * L for q in placed):
            continue
        placed.append(p)
        flow = (p - sp["origin"]) + sp["lean"] * 0.25 - UP * 0.35
        flow = unit(flow - n * flow.dot(n))
        flow = unit(rotate(flow, n, rng.gauss(0, 0.30)))
        axis = unit(flow + n * rng.uniform(0.30, 0.60))       # tip lifts off the surface
        base = p - flow * 0.25 * L - n * 0.01
        facing = unit(n + UP * 0.25 + Vector((rng.gauss(0, 0.12), rng.gauss(0, 0.12), 0)))
        add_leaf(base, axis, facing, L, L * rng.uniform(0.62, 0.74), light_of(p, n, sp))
        leaf_count += 1

else:
    # ---- branch-led layered sprays: per spray, twigs fan from the sub-branch tip towards the lean side, in an
    #      upper layer (arching over the top) and a lower layer (shorter, hanging), with a gap between them.
    for sp in SPRAYS:
        R, o, lean = sp["R"], sp["origin"], sp["lean"]
        lean_h = unit(Vector((lean.x, lean.y, 0)))
        side_h = unit(lean_h.cross(UP))
        n_up = 7 if R > 0.5 else (5 if R > 0.35 else 4)
        n_lo = 4 if R > 0.5 else (3 if R > 0.35 else 2)
        for layer, n_tw in ((0, n_up), (1, n_lo)):
            for j in range(n_tw):
                fan = (j / max(1, n_tw - 1) - 0.5) * (2.3 if layer == 0 else 1.8) + rng.gauss(0, 0.12)
                d = unit(lean_h * math.cos(fan) + side_h * math.sin(fan))
                if layer == 0:
                    tip_u = unit(d + UP * rng.uniform(0.05, 0.30))
                    ln = rng.uniform(0.62, 1.00)
                else:
                    tip_u = unit(d - UP * rng.uniform(0.35, 0.60))
                    ln = rng.uniform(0.62, 0.80)
                tip = spray_shape(sp, tip_u)
                tip = o + (tip - o) * ln
                start = o + (UP * 0.04 if layer == 0 else -UP * 0.06)
                ctrl = (start + tip) * 0.5 + UP * (0.16 * R if layer == 0 else 0.02 * R)
                pts = [bez(start, ctrl, tip, t / 4) for t in range(5)]
                twig_chains.append((pts, [0.014, 0.012, 0.010, 0.008, 0.006]))
                # leaves along the twig: alternating, overlapping, drooping more towards the tip
                n_lv = int(round((tip - start).length * 0.6 / 0.050)) + 1
                phase = rng.uniform(0, 2 * math.pi)
                for i in range(n_lv):
                    t = 0.40 + 0.60 * i / max(1, n_lv - 1)     # leaves on the outer part of each twig only
                    q = bez(start, ctrl, tip, t)
                    tdir = unit(bez(start, ctrl, tip, min(1, t + 0.02)) - bez(start, ctrl, tip, max(0, t - 0.02)))
                    # spiral (137.5 deg) around the twig, biased to its upper side so the spray stays one-sided
                    ang = phase + i * math.radians(137.5)
                    s0 = unit(tdir.cross(UP))
                    up0 = unit(s0.cross(tdir))
                    sd = unit(s0 * math.cos(ang) + up0 * (0.6 + 0.4 * math.sin(ang)))
                    axis = unit(tdir * 0.85 + sd * 0.55 - UP * (0.15 + 0.45 * t) * (1.4 if layer else 1.0))
                    out = unit(q - sp["c"])
                    facing = unit(UP * (0.9 if layer == 0 else 0.5) + out * 0.5
                                  + Vector((rng.gauss(0, 0.15), rng.gauss(0, 0.15), 0)))
                    L = rng.uniform(0.19, 0.27) * (1.05 - 0.15 * t)
                    add_leaf(q, axis, facing, L, L * rng.uniform(0.62, 0.74),
                             light_of(q, out, sp, 0.10 if layer else 0.0))
                    leaf_count += 1
                # terminal leaf continues the twig
                add_leaf(tip, unit(tdir - UP * 0.3), unit(UP * 0.8 + unit(tip - sp["c"]) * 0.4), 0.20, 0.13,
                         light_of(tip, unit(tip - sp["c"]), sp, 0.10 if layer else 0.0))
                leaf_count += 1

fme = bpy.data.meshes.new("foliage")
fbm.to_mesh(fme)
fbm.free()
foliage = bpy.data.objects.new(f"{NAME}_Foliage", fme)
scene.collection.objects.link(foliage)

# ---------------------------------------------------------------- wood: tubes with bark UVs
wb = bmesh.new()
wuv = wb.loops.layers.uv.new("UVMap")


def tube(pts, rad, sides):
    prev, ref, vlen = None, None, 0.0
    for k, (pp, r) in enumerate(zip(pts, rad)):
        if k:
            vlen += (pts[k] - pts[k - 1]).length
        tdir = unit(pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)])
        ref = perp(tdir) if ref is None else unit(ref - tdir * ref.dot(tdir))
        sde = tdir.cross(ref)
        if k == len(pts) - 1:
            tipv = wb.verts.new(pp + tdir * r)
            for a in range(sides):
                f = wb.faces.new((prev[a], prev[(a + 1) % sides], tipv))
                f.smooth = True
                for lp, uu in zip(f.loops, (a / sides, (a + 1) / sides, (a + 0.5) / sides)):
                    lp[wuv].uv = (uu, vlen / 0.6)
            break
        ring = [wb.verts.new(pp + (ref * math.cos(2 * math.pi * a / sides) + sde * math.sin(2 * math.pi * a / sides)) * r)
                for a in range(sides)]
        if prev is None:
            f = wb.faces.new(list(reversed(ring)))
            f.smooth = True
            for lp in f.loops:
                lp[wuv].uv = (0.5, 0.0)
        else:
            for a in range(sides):
                f = wb.faces.new((prev[a], prev[(a + 1) % sides], ring[(a + 1) % sides], ring[a]))
                f.smooth = True
                for lp, (uu, vv) in zip(f.loops, ((a / sides, pv), ((a + 1) / sides, pv),
                                                  ((a + 1) / sides, vlen / 0.6), (a / sides, vlen / 0.6))):
                    lp[wuv].uv = (uu, vv)
        prev, pv = ring, vlen / 0.6


for i, (pts, rad) in enumerate(chains):
    tube(pts, rad, 7 if i == 0 else 5)
for pts, rad in twig_chains:
    tube(pts, rad, 4)
wme = bpy.data.meshes.new("wood")
wb.to_mesh(wme)
wb.free()
wood = bpy.data.objects.new(f"{NAME}_Wood", wme)
scene.collection.objects.link(wood)

# ---------------------------------------------------------------- ground the study (lowest point to z = 0)
allz = [v.co.z for o in (wood, foliage) for v in o.data.vertices]
dz = -min(allz)
for o in (wood, foliage):
    o.data.transform(Matrix.Translation((0, 0, dz)))
    o.data.update()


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


# cool dark interior -> warm yellow-green top. Warmer and more saturated than O003; shared by both methods.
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


def bark_fn(x, y):
    u, v = x / 128.0, y / 128.0
    g = 0.0
    for fq, a, ph in ((4, 0.30, 0.3), (9, 0.22, 1.7), (17, 0.14, 2.9)):
        g += a * math.sin(2 * math.pi * (fq * u + 0.15 * math.sin(2 * math.pi * (v + ph * 0.2))) + ph)
    t = max(0.0, min(1.0, 0.5 + 0.42 * g))
    dark, light = hexc("625040"), hexc("947F66")
    return tuple(srgb_to_lin(dark[i] + (light[i] - dark[i]) * t) for i in range(3))


img_pal = make_image("oak_foliage_palette", PAL_W, PAL_H, pal_fn)
img_bark = make_image("oak_bark_grain", 128, 128, bark_fn)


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


wood.data.materials.append(make_mat("oak_bark", img_bark, 0.90, 0.22))
foliage.data.materials.append(make_mat("oak_foliage", img_pal, 0.78, 0.28))

root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
for o in (wood, foliage):
    o.parent = root

tag = f"gate_g001_{METHOD.lower()}"
blend = os.path.join(OUT, f"{tag}.blend")
glb = os.path.join(OUT, f"{tag}.glb")
bpy.ops.object.select_all(action="DESELECT")
for o in (root, wood, foliage):
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True,
                          export_yup=True, export_cameras=False, export_lights=False, export_animations=False,
                          export_extras=False, export_materials="EXPORT", export_texcoords=True,
                          export_normals=True, export_colors=False, export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)

tri = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons)
info = {"study": "G001", "method": METHOD, "seed": SEED, "sprays": len(SPRAYS), "leaves": leaf_count,
        "leaf_tris": leaf_count * 10, "volume_tris": volume_tris, "twigs": len(twig_chains),
        "wood_tris": tri(wood), "foliage_tris": tri(foliage), "total_tris": tri(wood) + tri(foliage)}
print("BUILD_INFO", json.dumps(info))
with open(os.path.join(OUT, f"{tag}_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
