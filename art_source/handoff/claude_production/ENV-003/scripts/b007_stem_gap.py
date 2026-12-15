"""ENV-003 B007 stems and gaps (Fable). What shows of the wood, and where the crown is open, in B006 and B007.

  blender -b --factory-startup --python-exit-code 1 -P b007_stem_gap.py -- <birch_b007.glb> <birch_b006.glb> <out_dir> [<birch_b007_build_info.json>]

ID renders (Cycles, emission only: wood red, foliage green, background black; 1 sample per pixel, no filtering),
orthographic, 212 px per metre (the approved reference's scale), 800 by 800 px, aimed at (0, 0, 1.45) m, in Codex's
two views: native (39.8 degrees down) and composition (35.7 degrees down, 12 degrees of yaw). Measured on each:
  wood_by_height     the tree's rows on screen, bottom to top, cut into five bands of equal height; in each the
                     share of the tree's pixels that are wood
  stems              wood pixels left and right of the column midway between the two feet, in the rows from 20 to
                     60 % of the tree's height (the two stems below the crown, where B007 must keep both legible),
                     in square metres of screen
  windows            background inside the tree's outline: background pixels that cannot reach the frame's edge
                     without crossing the tree. Counted if 40 px (0.0009 square metres) or more; their number, total
                     and largest area, and the largest one's box
  top_dip            the deepest notch in the crown's upper outline: over the columns of the foliage, the most that
                     the outline's top falls below the lower of the highest points on its left and on its right, in
                     metres of screen, with the column where it falls (B006's open middle shows here)
  open_in_upper_crown  in the rows from the foliage's top down to 55 % of the tree's height, the background between
                     each row's leftmost and rightmost tree pixel, open to the outside or not: in square metres and as
                     a share of those row spans
  foliage_box        the foliage's box on screen in metres
  wood_ends          with the build info: every trunk, branch and twig end (wood_ends_m, the same in B006 and B007:
                     the wood is the same) projected into the ID render. An end is exposed when its own pixel shows
                     wood, so nothing lies in front of it; covered when it shows foliage. Ends outside the frame or
                     on background are listed as such.
Writes <out_dir>/stem_gap_b007.json and the four ID maps (<out_dir>/stem_gap_<view>_<b006|b007>.png: wood red,
foliage green, windows blue, the top dip's column marked in white). Blender renders, not Godot frames.
"""
import bpy, sys, os, json, math, hashlib
from collections import deque
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB7, GLB6, OUT = argv[0], argv[1], argv[2]
ENDS = json.load(open(argv[3]))["wood_ends_m"] if len(argv) > 3 else {}
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def emit(name, value):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt_ = m.node_tree
    nt_.nodes.clear()
    e = nt_.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*value, 1)
    out = nt_.nodes.new("ShaderNodeOutputMaterial")
    nt_.links.new(e.outputs[0], out.inputs[0])
    return m


id_wood, id_leaf = emit("id_wood", (1, 0, 0)), emit("id_foliage", (0, 1, 0))
TREES = {}
for tag, path in (("b007", GLB7), ("b006", GLB6)):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type == "MESH":
            o.data.materials.clear()
            o.data.materials.append(id_leaf if o.name.endswith("_Foliage") else id_wood)
    TREES[tag] = new

world = bpy.data.worlds.new("black")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
sc.world = world
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 1
sc.cycles.use_denoising = False
sc.cycles.pixel_filter_type = "BOX"
sc.cycles.filter_width = 0.01
sc.view_settings.view_transform = "Standard"
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
PPM, W, H = 212, 800, 800
sc.render.resolution_x, sc.render.resolution_y = W, H
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.ortho_scale = W / PPM
cam.data.clip_end = 400
sc.collection.objects.link(cam)
sc.camera = cam
g2b = lambda x, y, z: Vector((x, -z, y))


def view_dir(down_deg, yaw_deg):
    a, y = math.radians(down_deg), math.radians(yaw_deg)
    return g2b(math.cos(a) * math.sin(y), math.sin(a), math.cos(a) * math.cos(y)).normalized()


VIEWS = {"native": view_dir(39.8, 0.0), "composition": view_dir(35.7, 12.0)}
FEET = (Vector((-0.136, 0, 0)), Vector((0.136, 0, 0)))      # B006's two feet, shared by B007 (the wood is the same)
tmp = os.path.join(OUT, "_stem_gap_id.png")


def outside(bg):
    """background pixels that reach the frame's edge through background"""
    h, w = bg.shape
    seen = np.zeros_like(bg)
    q = deque()
    for y in range(h):
        for x in (0, w - 1):
            if bg[y, x] and not seen[y, x]:
                seen[y, x] = True
                q.append((y, x))
    for x in range(w):
        for y in (0, h - 1):
            if bg[y, x] and not seen[y, x]:
                seen[y, x] = True
                q.append((y, x))
    while q:
        y, x = q.popleft()
        for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= yy < h and 0 <= xx < w and bg[yy, xx] and not seen[yy, xx]:
                seen[yy, xx] = True
                q.append((yy, xx))
    return seen


def components(mask):
    h, w = mask.shape
    lab = np.zeros(mask.shape, dtype=np.int32)
    out, n = [], 0
    for y0, x0 in zip(*np.nonzero(mask)):
        if lab[y0, x0]:
            continue
        n += 1
        lab[y0, x0] = n
        q, pts = deque([(y0, x0)]), []
        while q:
            y, x = q.popleft()
            pts.append((y, x))
            for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = n
                    q.append((yy, xx))
        ys, xs = zip(*pts)
        out.append((len(pts), (min(xs), min(ys), max(xs) + 1, max(ys) + 1), n))
    return out, lab


rep = {"method": "see b007_stem_gap.py", "px_per_m": PPM, "size_px": [W, H],
       "glb_sha256": {"b007": hashlib.sha256(open(GLB7, "rb").read()).hexdigest(),
                      "b006": hashlib.sha256(open(GLB6, "rb").read()).hexdigest()}, "views": {}}
m2 = 1.0 / PPM ** 2
for view, d in VIEWS.items():
    q_ = (-d).to_track_quat("-Z", "Y")
    target = Vector((0, 0, 1.45))
    cam.location = target + d * 60
    cam.rotation_euler = q_.to_euler()
    right, up = q_ @ Vector((1, 0, 0)), q_ @ Vector((0, 1, 0))
    mid_col = int(round(W / 2 + ((FEET[0] + FEET[1]) / 2 - target).dot(right) * PPM))
    rep["views"][view] = {}
    for tag in ("b006", "b007"):
        for t, objs in TREES.items():
            for o in objs:
                o.hide_render = t != tag
        sc.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(tmp)
        px = np.array(img.pixels[:]).reshape(H, W, 4)[::-1]
        bpy.data.images.remove(img)
        wood, leaf = px[:, :, 0] > 0.5, px[:, :, 1] > 0.5
        tree = wood | leaf
        rows = np.nonzero(tree.any(1))[0]
        top, bot = int(rows[0]), int(rows[-1])
        hgt = bot - top + 1
        bands = []
        for b in range(5):
            r0, r1 = bot + 1 - int(round((b + 1) * hgt / 5)), bot + 1 - int(round(b * hgt / 5))
            tp = tree[r0:r1].sum()
            bands.append({"band": "%d to %d %%" % (20 * b, 20 * b + 20),
                          "wood_share_of_tree_px": round(float(wood[r0:r1].sum() / max(tp, 1)), 4)})
        s0, s1 = bot + 1 - int(round(0.60 * hgt)), bot + 1 - int(round(0.20 * hgt))
        stems = {"left_m2": round(float(wood[s0:s1, :mid_col].sum() * m2), 4),
                 "right_m2": round(float(wood[s0:s1, mid_col:].sum() * m2), 4),
                 "foliage_over_them_m2": round(float(leaf[s0:s1].sum() * m2), 4)}
        bg = ~tree
        enclosed = bg & ~outside(bg)
        comps, lab = components(enclosed)
        comps = sorted([c for c in comps if c[0] >= 40], reverse=True)
        keep = np.isin(lab, [c[2] for c in comps])
        windows = {"count": len(comps), "total_m2": round(sum(c[0] for c in comps) * m2, 4),
                   "largest_m2": round(comps[0][0] * m2, 4) if comps else 0.0,
                   "largest_box_px": list(map(int, comps[0][1])) if comps else None,
                   "areas_m2": [round(c[0] * m2, 4) for c in comps[:12]]}
        lcols = np.nonzero(leaf.any(0))[0]
        prof = np.full(W, np.nan)
        for c in range(int(lcols[0]), int(lcols[-1]) + 1):
            r = np.nonzero(tree[:, c])[0]
            if len(r):
                prof[c] = (bot - r[0]) / PPM
        dip, dip_col = 0.0, None
        for c in range(int(lcols[0]), int(lcols[-1]) + 1):
            if np.isnan(prof[c]):
                continue
            lm, rm = np.nanmax(prof[int(lcols[0]):c + 1]), np.nanmax(prof[c:int(lcols[-1]) + 1])
            if min(lm, rm) - prof[c] > dip:
                dip, dip_col = min(lm, rm) - prof[c], c
        lrows = np.nonzero(leaf.any(1))[0]
        u0, u1 = int(lrows[0]), bot + 1 - int(round(0.55 * hgt))      # the upper crown: foliage top to 55 % height
        span_px = open_px = 0
        for r in range(u0, u1):
            c = np.nonzero(tree[r])[0]
            if len(c):
                span_px += int(c[-1] - c[0] + 1)
                open_px += int(bg[r, c[0]:c[-1] + 1].sum())
        ends = {}
        for key, p in sorted(ENDS.items()):
            rel = Vector(p) - target
            ex, ey = int(round(W / 2 + rel.dot(right) * PPM - 0.5)), int(round(H / 2 - rel.dot(up) * PPM - 0.5))
            if not (0 <= ex < W and 0 <= ey < H):
                ends[key] = "outside_frame"
            else:
                ends[key] = "exposed" if wood[ey, ex] else ("covered" if leaf[ey, ex] else "background")
        rep["views"][view][tag] = {
            "open_in_upper_crown": {"m2": round(open_px * m2, 4), "share_of_row_spans": round(open_px / max(span_px, 1), 4)},
            "tree_height_on_screen_m": round(hgt / PPM, 3), "wood_by_height": bands, "stems_20_to_60_pct": stems,
            "windows": windows, "top_dip_m": round(float(dip), 3),
            "top_dip_column_from_mid_m": round((dip_col - mid_col) / PPM, 3) if dip_col is not None else None,
            "foliage_box_m": {"width": round((int(lcols[-1]) - int(lcols[0]) + 1) / PPM, 3),
                              "top_above_bottom": round((bot - int(lrows[0])) / PPM, 3),
                              "lowest_above_bottom": round((bot - int(lrows[-1])) / PPM, 3)}}
        if ENDS:
            rep["views"][view][tag]["wood_ends"] = {"exposed": sorted(k for k, v in ends.items() if v == "exposed"),
                                                     "counts": {s: sum(v == s for v in ends.values()) for s in
                                                                ("exposed", "covered", "background", "outside_frame")},
                                                     "each": ends}
        idm = np.zeros((H, W, 3), dtype=np.uint8)
        idm[wood] = (200, 40, 40)
        idm[leaf] = (60, 170, 60)
        idm[keep] = (40, 90, 230)
        if dip_col is not None:
            r_top = int(bot - prof[dip_col] * PPM)
            idm[max(r_top - int(dip * PPM), 0):r_top, dip_col] = (255, 255, 255)
        flat = idm.reshape(-1, 3)
        im2 = bpy.data.images.new("id_%s_%s" % (view, tag), W, H, alpha=False)
        rgba = np.ones((H, W, 4), dtype=np.float32)
        rgba[:, :, :3] = idm[::-1] / 255.0
        im2.pixels.foreach_set(rgba.ravel())
        im2.filepath_raw = os.path.join(OUT, "stem_gap_%s_%s.png" % (view, tag))
        im2.file_format = "PNG"
        im2.save()
        bpy.data.images.remove(im2)
        print("STEM_GAP", view, tag, json.dumps(rep["views"][view][tag])[:400])
os.remove(tmp)
json.dump(rep, open(os.path.join(OUT, "stem_gap_b007.json"), "w"), indent=1)
