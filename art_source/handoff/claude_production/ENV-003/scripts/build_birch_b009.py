"""ENV-003 birch builder, B009 (Fable): B008's background birch with the fork rebuilt as one rounded crotch and a
repainted bark image. Answers Codex's dispatch at 9d54c5a: grass shows straight through the fork of B004 and B008 (14
exposed edges at 1.3185 to 1.4597 m) and the black marks read as zebra stripes, heavier than the foreground B005 and the
painting. B004, B005, B007, B008 and every other packet stay as they are; this is a new file.
Deterministic: no random numbers outside a seeded generator; the same inputs give the same mesh and image.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_birch_b009.py -- <out_dir> <birch_b004_review.blend> \
      <build_birch_b004.py> <build_birch_b008.py>

What was wrong at the fork. B004's skin modifier did not join the second stem to the trunk: from about 1.36 m to
1.64 m the trunk and the second stem are two tubes running through each other, with their inner walls inside the
wood, and where the hull should have bridged them it left a hole of 14 edges on the front.

How B009 builds it. B008's builder runs first, unchanged (its sha256 is checked): B004's objects with B008's bark
coordinates. Then, on the skinned wood only:
  region     the faces between three clean eight-vertex rings of B004's skin are removed: the trunk ring at 0.95 m,
             the trunk ring at 1.84 m and the second stem's ring at 1.88 m. That is the junction: the hole, the
             two crossing tubes and their inner walls. The three rings and everything outside them stay as they are.
  surface    the new wood is one closed surface, the smooth union of two round tubes along B004's own skeleton (the
             trunk and the second stem), each tube's radius taken from the rings it meets so the new wood starts
             where the old stops. The union is blended over BLEND m, which makes the rounded crotch.
  mesh       twelve-vertex rings rise from the 0.95 m ring to just under the crotch; the last of them divides at the
             front and back notches, and one crotch vertex closes each half into an eight-vertex ring that rises into
             its own stem and meets that stem's ring in quads. Rings are placed on the surface by searching out from
             the axis, then all new vertices are relaxed along the surface and projected back onto it.
  winding    new faces are wound from the existing rings, so each shared edge runs in opposite directions in its two
             faces; the builder checks every edge of the skinned wood for that and stops otherwise.
  normals    all faces are smooth shaded, as B004's; normals come from the faces on export.
  bark       each new face gets coordinates by B008's rule (nearest segment, u round it, v along it, half-tile
             stagger, flat in its own plane where wrapping stretches it). Before mapping anything the builder maps
             every untouched face of the skinned wood by its copy of that rule and stops unless all corners come out
             as B008 left them.
The buried base, cut open at -0.02 m by B004, stays open.

The bark image. B004's image (256 by 256, hard near-black ellipses on about 22 % of the tile) is replaced in the same
material, the same texture node and the same settings by a new 256 by 256 image painted here: warm ivory with faint
streaks and bands, eight soft grey-brown lenticels of broken, uneven outline, three of them with a darker core.
The image is written as a PNG by this script and embedded.

Builds, in Blender Z-up metres, the trunk base at the origin (B004's pivot):
  ENV003_Birch_B009            identity root empty
    ENV003_Birch_B009_Trunk     material birch_bark      (B004's wood with the new junction, B008's bark mapping)
    ENV003_Birch_B009_Foliage   material birch_foliage   (B004's foliage)
Writes birch_b009.blend, birch_b009.glb, birch_b009_bark.png and birch_b009_build_info.json into <out_dir>.
"""
import bpy, bmesh, math, sys, os, json, hashlib, zlib, struct
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if len(argv) < 4:
    raise SystemExit("usage: -- <out_dir> <birch_b004_review.blend> <build_birch_b004.py> <build_birch_b008.py>")
OUT, B004_BLEND, B004_SCRIPT, B008_SCRIPT = (os.path.abspath(a) for a in argv[:4])
os.makedirs(OUT, exist_ok=True)
VER = "B009"
NAME = f"ENV003_Birch_{VER}"
STEM = "birch_b009"
SHA_B008_SCRIPT = "55c02c60f8d28a165deaeb5ff8dc56a6afba6fc976c00ae8682127af4b72737a"
BLEND = 0.035            # m over which the two tubes' union is rounded into the crotch
LOWER_RING = 12          # vertices round the rebuilt trunk below the crotch
STEP = 0.05              # m between new rings
RELAX = 60               # relaxation passes over the new vertices


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


if sha(B008_SCRIPT) != SHA_B008_SCRIPT:
    raise SystemExit("%s is not the B008 builder this builder was written for" % B008_SCRIPT)

# ---------------------------------------------------------------- B008, by B008's own builder (up to its export)
src = open(B008_SCRIPT).read()
cut = src.index("# ---------------------------------------------------------------- save and export")
saved_argv = sys.argv
sys.argv = [saved_argv[0], "--", OUT, B004_BLEND, B004_SCRIPT]
ns = {"__name__": "b008_builder"}
exec(compile(src[:cut], B008_SCRIPT, "exec"), ns)
sys.argv = saved_argv
root, trunk, foliage, me = ns["root"], ns["trunk"], ns["foliage"], ns["me"]
P, R, trunk_ids, stem2 = ns["P"], ns["R"], ns["trunk_ids"], ns["stem2"]
SEGS, CHAINS, frame, sm_rad, reps_of = ns["SEGS"], ns["CHAINS"], ns["frame"], ns["sm_rad"], ns["reps_of"]
bark_uv, stretch, flat_map, STAGGER, unit = ns["bark_uv"], ns["stretch"], ns["flat_map"], ns["STAGGER"], ns["unit"]
skin_chains = ns["skin_chains"]
root.name, trunk.name, foliage.name = NAME, NAME + "_Trunk", NAME + "_Foliage"
trunk.data.name = NAME + "_Trunk"
SKIN_SEGS = [q for q, s in enumerate(SEGS) if s[0] in skin_chains]


def map_face(f):
    """B008's rule for one face of the skinned wood (build_birch_b008.py, the loop before its export)"""
    cen = f.calc_center_median()
    q = min(SKIN_SEGS, key=lambda q: ns["seg_dist"](cen, SEGS[q]))
    reps = reps_of[q]
    us = [bark_uv(lp.vert.co, q) for lp in f.loops]
    mx = max(x[0] for x in us)
    for x in us:
        if mx - x[0] > 0.5 * reps:
            x[0] += reps
    if abs(f.normal.dot(frame[q][0])) > 0.9 or max(x[2] for x in us) < 0.5 * sm_rad[q]:
        return flat_map(f, us, q), "flat"
    far = max(x[2] for x in us)
    off = [x[0] for x in us if x[2] >= 0.35 * far]
    for x in us:
        if x[2] < 0.35 * far:
            x[0] = sum(off) / len(off)
    uv = [[x[0] + STAGGER * x[1], x[1]] for x in us]
    s_wrap = stretch(f, uv)
    if s_wrap > 3.0:
        alt = flat_map(f, us, q)
        if stretch(f, alt) < s_wrap:
            return alt, "junction_flat"
    return uv, "wrapped"


# ---------------------------------------------------------------- the skinned wood and its three rings
bm = bmesh.new()
bm.from_mesh(me)
bm.faces.ensure_lookup_table()
bm.verts.ensure_lookup_table()
uvl = bm.loops.layers.uv["UVMap"]
start = min(bm.faces, key=lambda f: f.calc_center_median().z)
skin = {start}
stack = [start]
while stack:
    f = stack.pop()
    for e in f.edges:
        for g in e.link_faces:
            if g not in skin:
                skin.add(g)
                stack.append(g)
skin_verts = {v for f in skin for v in f.verts}

# B008's coordinates on the skinned wood, recomputed by map_face: they must be B008's exactly
worst = 0.0
for f in skin:
    uv, _ = map_face(f)
    for lp, x in zip(f.loops, uv):
        worst = max(worst, abs(lp[uvl].uv[0] - x[0]), abs(lp[uvl].uv[1] - x[1]))
if worst > 1e-5:
    raise SystemExit("map_face does not reproduce B008's coordinates (largest difference %.3g)" % worst)


def ring_near(a, b, s, rmax, win=0.035):
    """the closed eight-vertex edge ring of the skin whose distance along the axis a->b is near s"""
    A, B = P[a], P[b]
    ax = unit(B - A)
    out = []
    for v in skin_verts:
        t = (v.co - A).dot(ax)
        if abs(t - s) < win and ((v.co - A) - ax * t).length < rmax:
            out.append(v)
    S = set(out)
    if len(out) != 8 or any(sum(1 for e in v.link_edges if e.other_vert(v) in S) != 2 for v in out):
        raise SystemExit("no clean ring at %.3f m along %d->%d" % (s, a, b))
    return out


T = trunk_ids
ring_bot = ring_near(T[3], T[4], 0.104, 0.15)             # the trunk ring at 0.95 m
ring_top_t = ring_near(T[5], T[6], 0.20, 0.13)            # the trunk ring at 1.84 m
ring_top_s = ring_near(stem2[1], stem2[2], 0.17, 0.10)    # the second stem's ring at 1.88 m
ring_edges = set()
for rg in (ring_bot, ring_top_t, ring_top_s):
    S = set(rg)
    ring_edges |= {e for v in rg for e in v.link_edges if e.other_vert(v) in S}

# the junction: the faces above the bottom ring, reached without crossing a ring
z_bot = sum(v.co.z for v in ring_bot) / 8
seed = [f for e in ring_edges for f in e.link_faces if e.verts[0] in ring_bot and f.calc_center_median().z > z_bot]
region = set(seed)
stack = list(seed)
while stack:
    f = stack.pop()
    for e in f.edges:
        if e in ring_edges:
            continue
        for g in e.link_faces:
            if g not in region:
                region.add(g)
                stack.append(g)
open_in_region = [e for f in region for e in f.edges if len(e.link_faces) == 1]
if not region <= skin or any(f.calc_center_median().z > 2.0 or f.calc_center_median().z < 0.9 for f in region):
    raise SystemExit("the junction region leaks past its rings")
removed_tris = sum(len(f.verts) - 2 for f in region)
removed_faces = len(region)
removed_hole_edges = len(open_in_region)
removed_verts = len({v for f in region for v in f.verts} - set(ring_bot) - set(ring_top_t) - set(ring_top_s))
mat_index = next(iter(region)).material_index
bmesh.ops.delete(bm, geom=list(region), context="FACES")


# ---------------------------------------------------------------- the new surface: two tubes' smooth union
def ring_radius(rg, a, b):
    A, B = P[a], P[b]
    ax = unit(B - A)
    rs = [((v.co - A) - ax * (v.co - A).dot(ax)).length for v in rg]
    ts = [(v.co - A).dot(ax) for v in rg]
    return sum(rs) / 8, sum(ts) / 8


def lerp_r(i, j, t):
    return R[i] * (1 - t) + R[j] * t


rb, tb = ring_radius(ring_bot, T[3], T[4])
rt, tt = ring_radius(ring_top_t, T[5], T[6])
rs_, ts_ = ring_radius(ring_top_s, stem2[1], stem2[2])
k_bot = rb / lerp_r(T[3], T[4], tb / (P[T[4]] - P[T[3]]).length)
k_top = rt / lerp_r(T[5], T[6], tt / (P[T[6]] - P[T[5]]).length)
k_stem = rs_ / lerp_r(stem2[1], stem2[2], ts_ / (P[stem2[2]] - P[stem2[1]]).length)
Z_BOT = P[T[3]].z + tb * unit(P[T[4]] - P[T[3]]).z
Z_TOP = P[T[5]].z + tt * unit(P[T[6]] - P[T[5]]).z
Z_STEM_TOP = sum(v.co.z for v in ring_top_s) / 8


def k_trunk(z):
    f = max(0.0, min(1.0, (z - Z_BOT) / (Z_TOP - Z_BOT)))
    return k_bot * (1 - f) + k_top * f


TUBE_T = [T[2], T[3], T[4], T[5], T[6]]
TUBE_S = [T[4], stem2[0], stem2[1], stem2[2]]


def tube(p, ids, kf):
    best = 1e9
    for i, j in zip(ids[:-1], ids[1:]):
        a, b = P[i], P[j]
        ab = b - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
        c = a + ab * t
        d = (p - c).length - kf(c.z) * lerp_r(i, j, t)
        best = min(best, d)
    return best


def field(p):
    a = tube(p, TUBE_T, k_trunk)
    b = tube(p, TUBE_S, lambda z: k_stem)
    h = max(BLEND - abs(a - b), 0.0) / BLEND
    return min(a, b) - h * h * BLEND * 0.25


def grad(p, e=1e-4):
    return Vector(((field(p + Vector((e, 0, 0))) - field(p - Vector((e, 0, 0)))) / (2 * e),
                   (field(p + Vector((0, e, 0))) - field(p - Vector((0, e, 0)))) / (2 * e),
                   (field(p + Vector((0, 0, e))) - field(p - Vector((0, 0, e)))) / (2 * e)))


def project(p):
    for _ in range(6):
        g = grad(p)
        p = p - g * (field(p) / max(g.length_squared, 1e-9))
    return p


def axis_at(ids, z):
    """the point of the polyline ids at height z (both stems rise all the way)"""
    for i, j in zip(ids[:-1], ids[1:]):
        a, b = P[i], P[j]
        if a.z <= z <= b.z or j == ids[-1]:
            t = (z - a.z) / (b.z - a.z)
            return a + (b - a) * t, unit(b - a)
    raise ValueError(z)


def lens_centre(z):
    """the neck of the horizontal section: the point between the two axes where the wood is thinnest"""
    pt, _ = axis_at(TUBE_T, z)
    if z <= P[T[4]].z:
        return pt
    ps, _ = axis_at(TUBE_S, z)
    best = max(range(41), key=lambda k: (field(pt + (ps - pt) * (k / 40)), -k))
    return pt + (ps - pt) * (best / 40)


def surface_along(c, d, reach=0.35):
    """the first point where the ray c + t d leaves the wood"""
    t, step = 0.0, 0.002
    while field(c + d * (t + step)) < 0.0:
        t += step
        if t > reach:
            raise SystemExit("ray did not leave the wood")
    lo, hi = t, t + step
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        if field(c + d * mid) < 0.0:
            lo = mid
        else:
            hi = mid
    return c + d * (0.5 * (lo + hi))


# horizontal frame: e1 from the trunk towards the second stem at the crotch, e2 = up x e1
pt_c, _ = axis_at(TUBE_T, 1.6)
ps_c, _ = axis_at(TUBE_S, 1.6)
e1 = Vector((ps_c.x - pt_c.x, ps_c.y - pt_c.y, 0.0)).normalized()
UP = Vector((0, 0, 1))
e2 = UP.cross(e1)

# the crotch: the highest level at which a horizontal section is still one piece
lo, hi = P[T[4]].z + 0.05, Z_TOP - 0.05
for _ in range(40):
    mid = 0.5 * (lo + hi)
    if field(lens_centre(mid)) < 0.0:
        lo = mid
    else:
        hi = mid
Z_CROTCH = lo
crotch = surface_along(lens_centre(Z_CROTCH) - UP * 0.02, UP)


def ang(v, c, a1, a2):
    d = v - c
    return math.atan2(d.dot(a2), d.dot(a1)) % (2 * math.pi)


# rings below the crotch
z_last = Z_CROTCH - 0.035
n_low = max(2, round((z_last - Z_BOT) / STEP))
low_rings = []
for j in range(1, n_low + 1):
    z = Z_BOT + (z_last - Z_BOT) * j / n_low
    c = lens_centre(z)
    low_rings.append([bm.verts.new(surface_along(c, e1 * math.cos(2 * math.pi * i / LOWER_RING)
                                                 + e2 * math.sin(2 * math.pi * i / LOWER_RING)))
                      for i in range(LOWER_RING)])
L = low_rings[-1]
S_v = bm.verts.new(crotch)
q4 = LOWER_RING // 4                      # the back notch; 3 * q4 is the front notch
half_t = [L[i] for i in range(q4, 3 * q4 + 1)] + [S_v]                                   # trunk side, then crotch
half_s = [L[i % LOWER_RING] for i in range(3 * q4, LOWER_RING + q4 + 1)] + [S_v]         # stem side, then crotch
ang_t = [2 * math.pi * (k + 1) / 8 for k in range(8)]          # the crotch vertex inward (+e1), at 2 pi
ang_s = [math.pi + 2 * math.pi * (k + 1) / 8 for k in range(8)]  # the crotch vertex inward (-e1), at pi + 2 pi


def child_rings(ids, top_ring, angs):
    c_top = sum((v.co for v in top_ring), Vector()) / 8
    z0, z1 = Z_CROTCH + 0.03, c_top.z
    n = max(2, round((z1 - Z_CROTCH) / STEP))
    rings = []
    for j in range(1, n):
        z = z0 + (z1 - z0) * (j - 1) / (n - 1)
        c, ax = axis_at(ids, z)
        a1 = unit(e1 - ax * e1.dot(ax))
        a2 = ax.cross(a1)
        rings.append([bm.verts.new(surface_along(c, a1 * math.cos(a) + a2 * math.sin(a))) for a in angs])
    # the existing ring, turned to line up with the new rings
    c, ax = axis_at(ids, c_top.z)
    a1 = unit(e1 - ax * e1.dot(ax))
    a2 = ax.cross(a1)
    order = sorted(top_ring, key=lambda v: ang(v.co, c, a1, a2))
    if (order[1].co - order[0].co).cross(order[2].co - order[1].co).dot(ax) < 0:
        order.reverse()
    target = [a % (2 * math.pi) for a in angs]

    def cost(sh):
        return sum(min(abs(ang(order[(k + sh) % 8].co, c, a1, a2) - target[k]),
                       2 * math.pi - abs(ang(order[(k + sh) % 8].co, c, a1, a2) - target[k])) for k in range(8))
    sh = min(range(8), key=cost)
    rings.append([order[(k + sh) % 8] for k in range(8)])
    return rings


rings_t = [half_t] + child_rings(TUBE_T[2:], ring_top_t, ang_t)
rings_s = [half_s] + child_rings(TUBE_S, ring_top_s, ang_s)

new_faces = []


def face(vs):
    f = bm.faces.new(vs)
    f.smooth = True
    f.material_index = mat_index
    new_faces.append(f)


# bottom ring (8) to the first twelve-vertex ring: triangles in angular order round the trunk
c0 = sum((v.co for v in ring_bot), Vector()) / 8
bot = sorted(ring_bot, key=lambda v: ang(v.co, c0, e1, e2))
A = [ang(v.co, c0, e1, e2) for v in bot]
first = low_rings[0]
Bn = [2 * math.pi * i / LOWER_RING for i in range(LOWER_RING)]
i = j = 0
while i < 8 or j < LOWER_RING:
    na = A[(i + 1) % 8] + (2 * math.pi if i + 1 >= 8 else 0.0) if i < 8 else 9e9
    nb = Bn[(j + 1) % LOWER_RING] + (2 * math.pi if j + 1 >= LOWER_RING else 0.0) if j < LOWER_RING else 9e9
    if na <= nb:
        face([bot[i % 8], bot[(i + 1) % 8], first[j % LOWER_RING]])
        i += 1
    else:
        face([bot[i % 8], first[(j + 1) % LOWER_RING], first[j % LOWER_RING]])
        j += 1
for r0, r1 in zip(low_rings[:-1], low_rings[1:]):
    for i in range(LOWER_RING):
        face([r0[i], r0[(i + 1) % LOWER_RING], r1[(i + 1) % LOWER_RING], r1[i]])
for rings in (rings_t, rings_s):
    for r0, r1 in zip(rings[:-1], rings[1:]):
        for k in range(8):
            face([r0[k], r0[(k + 1) % 8], r1[(k + 1) % 8], r1[k]])

new_verts = [v for rg in low_rings for v in rg] + [S_v] + [v for rg in rings_t[1:-1] + rings_s[1:-1] for v in rg]

# relax the new vertices along the surface and hold them on it
nbrs = {v: [e.other_vert(v) for e in v.link_edges] for v in new_verts}
for _ in range(RELAX):
    moved = {}
    for v in new_verts:
        avg = sum((w.co for w in nbrs[v]), Vector()) / len(nbrs[v])
        n = unit(grad(v.co))
        d = avg - v.co
        moved[v] = project(v.co + (d - n * d.dot(n)) * 0.5)
    for v, p in moved.items():
        v.co = p

# ---------------------------------------------------------------- checks on the rebuilt wood
bm.normal_update()
flipped = [f for f in new_faces if f.normal.dot(grad(f.calc_center_median())) <= 0.0]
if flipped:
    raise SystemExit("%d new faces face into the wood" % len(flipped))
skin = {f for f in bm.faces if f.is_valid and (f in skin or f in new_faces)}
new_set = set(new_faces)
skin_edges = {e for f in skin for e in f.edges}
open_edges, bad_new, bad_old = [], [], []


def dirn(g, e):
    vs = [l.vert for l in g.loops]
    k = vs.index(e.verts[0])
    return 1 if vs[(k + 1) % len(vs)] == e.verts[1] else -1


for e in skin_edges:
    lf = list(e.link_faces)
    if len(lf) == 1:
        open_edges.append(e)
    elif len(lf) != 2 or dirn(lf[0], e) == dirn(lf[1], e):
        (bad_new if any(g in new_set for g in lf) else bad_old).append(e)
if bad_new:
    raise SystemExit("%d edges at the new junction are not shared by two oppositely wound faces" % len(bad_new))
# B004's own faces whose winding disagrees with a neighbour's: kept (outside the junction) and reported
bad_old_at = sorted([round(c, 3) for c in (e.verts[0].co + e.verts[1].co) / 2] for e in bad_old)
above = [e for e in open_edges if max(v.co.z for v in e.verts) > 0.0]
if above:
    raise SystemExit("%d open edges remain above the ground cut" % len(above))
min_angle = min(min(l.calc_angle() for l in f.loops) for f in new_faces)
new_tris = sum(len(f.verts) - 2 for f in new_faces)
areas = [f.calc_area() for f in new_faces]

# ---------------------------------------------------------------- bark coordinates on the new faces
kinds = {}
for f in new_faces:
    uv, kind = map_face(f)
    kinds[kind] = kinds.get(kind, 0) + 1
    for lp, x in zip(f.loops, uv):
        lp[uvl].uv = (x[0], x[1])
bm.to_mesh(me)
bm.free()
me.update()

# ---------------------------------------------------------------- the bark image
W = 256
rng = np.random.RandomState(9009)
yy, xx = np.mgrid[0:W, 0:W] / W           # y runs along the wood (v), x round it (u)


def per_noise(octaves, amp):
    """periodic smooth noise from integer-frequency waves"""
    n = np.zeros((W, W))
    for fx, fy in octaves:
        for _ in range(2):
            ph1, ph2, a = rng.uniform(0, 2 * np.pi), rng.uniform(0, 2 * np.pi), rng.uniform(0.5, 1.0)
            n += a * np.sin(2 * np.pi * (fx * xx + fy * yy) + ph1) * np.cos(2 * np.pi * fy * yy + ph2)
    n /= np.abs(n).max()
    return n * amp


IVORY = np.array([224.0, 214.0, 192.0])       # sRGB, warm ivory
WARM = np.array([206.0, 190.0, 160.0])        # the warmer, slightly darker streaks
MARK = np.array([108.0, 90.0, 76.0])         # soft grey-brown lenticel
DARK = np.array([74.0, 60.0, 52.0])           # occasional darker accent
streak = 0.5 + per_noise([(3, 0), (5, 1), (7, 0)], 0.5)                 # faint streaks across the bands
band = per_noise([(0, 3), (0, 5), (1, 7)], 1.0)                         # faint bands round the wood
img = IVORY[None, None, :] * (1 - 0.30 * streak[..., None]) + WARM[None, None, :] * 0.30 * streak[..., None]
img *= (1.0 + 0.015 * band)[..., None]

# lenticels: (u, v, half length round the wood, half height, darker core), placed by hand for an even spread.
# Each is two or three overlapping soft ellipses along one line, some with a break between pieces.
LENT = [(0.16, 0.07, 0.105, 0.028, False), (0.60, 0.19, 0.150, 0.036, True), (0.90, 0.33, 0.075, 0.024, False),
        (0.33, 0.45, 0.125, 0.030, False), (0.72, 0.56, 0.090, 0.026, False), (0.07, 0.66, 0.080, 0.024, True),
        (0.48, 0.77, 0.160, 0.038, True), (0.83, 0.91, 0.100, 0.028, False)]
alpha = np.zeros((W, W))
core = np.zeros((W, W))
edge_n = per_noise([(4, 2), (9, 3), (13, 5)], 1.0)
for mu, mv, hl, hh, dark in LENT:
    du = (xx - mu + 0.5) % 1.0 - 0.5
    dv = (yy - mv + 0.5) % 1.0 - 0.5
    n_piece = 2 if hl < 0.095 else 3
    broken = rng.uniform() < 0.6
    xs = list(np.linspace(-hl * 0.35, hl * 0.35, n_piece))
    if broken:                                  # a break: the pieces right of a point move right by a small gap
        at = int(rng.randint(1, n_piece))
        xs = [x + (0.22 * hl if k >= at else -0.05 * hl) for k, x in enumerate(xs)]
    m = np.zeros((W, W))
    big = None
    for k, x0 in enumerate(xs):
        pl = hl * rng.uniform(0.55, 0.75) * (0.8 if broken else 1.0)
        ph = hh * rng.uniform(0.75, 1.0)
        y0 = hh * rng.uniform(-0.3, 0.3)
        r = np.sqrt(((du - x0) / pl) ** 2 + ((dv - y0) / ph) ** 2) * (1 + 0.18 * edge_n)
        piece = np.clip((1.0 - r) / 0.3, 0, 1)                  # full inside r < 0.7, soft to r = 1
        m = np.maximum(m, piece)
        if big is None or ph * pl > big[0]:
            big = (ph * pl, r)
    alpha = np.maximum(alpha, m * rng.uniform(0.78, 0.92))
    if dark:
        core = np.maximum(core, np.clip((0.62 - big[1]) / 0.3, 0, 1))
# soften by one pixel (periodic box blur)
for arr in (alpha, core):
    arr[:] = (arr + np.roll(arr, 1, 0) + np.roll(arr, -1, 0) + np.roll(arr, 1, 1) + np.roll(arr, -1, 1)) / 5
img = img * (1 - alpha[..., None]) + MARK[None, None, :] * alpha[..., None]
img = img * (1 - 0.8 * core[..., None]) + DARK[None, None, :] * 0.8 * core[..., None]
px = np.clip(np.round(img), 0, 255).astype(np.uint8)


def write_png(path, a):
    h, w, _ = a.shape
    raw = b"".join(b"\x00" + a[h - 1 - y].tobytes() for y in range(h))   # Blender's rows run bottom up
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


png = os.path.join(OUT, STEM + "_bark.png")
write_png(png, px)
mat = bpy.data.materials["birch_bark"]
tex = next(n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE")
old = tex.image
new = bpy.data.images.load(png)
new.name = "birch_b009_bark"            # the glTF exporter names a file-backed image after its file
new.colorspace_settings.name = "sRGB"
new.pack()
tex.image = new
bpy.data.images.remove(old)
luma = px.astype(float) @ np.array([0.2126, 0.7152, 0.0722])

# ---------------------------------------------------------------- save and export with B004's own settings
blend = os.path.join(OUT, STEM + ".blend")
glb = os.path.join(OUT, STEM + ".glb")
bpy.ops.object.select_all(action="DESELECT")
for o in (root, trunk, foliage):
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True,
                          export_yup=True, export_cameras=False, export_lights=False, export_animations=False,
                          export_extras=False, export_materials="EXPORT", export_texcoords=True,
                          export_normals=True, export_colors=False, export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)

tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
info = {
    "version": VER,
    "from": {"b008_builder": os.path.basename(B008_SCRIPT), "b008_builder_sha256": SHA_B008_SCRIPT,
             "blend": os.path.basename(B004_BLEND), "skeleton_script": os.path.basename(B004_SCRIPT)},
    "changed": "the wood between the trunk ring at 0.95 m and the rings at 1.84 m (trunk) and 1.88 m (second stem), "
               "and the bark image",
    "wood_triangles": tri(trunk), "foliage_triangles": tri(foliage),
    "junction": {
        "removed_faces": removed_faces, "removed_triangles": removed_tris, "removed_vertices": removed_verts,
        "open_edges_removed": removed_hole_edges,
        "new_faces": len(new_faces), "new_triangles": new_tris,
        "new_vertices": len(new_verts),
        "rings_kept": {"trunk_bottom_z_m": round(Z_BOT, 4), "trunk_top_z_m": round(Z_TOP, 4),
                       "stem_top_z_m": round(Z_STEM_TOP, 4)},
        "ring_radius_m": {"trunk_bottom": round(rb, 4), "trunk_top": round(rt, 4), "stem_top": round(rs_, 4)},
        "crotch_z_m": round(Z_CROTCH, 4), "crotch_point_m": [round(c, 4) for c in crotch],
        "blend_m": BLEND, "lower_ring_vertices": LOWER_RING, "lower_rings": n_low,
        "stem_rings": {"trunk": len(rings_t) - 2, "second_stem": len(rings_s) - 2},
        "relax_passes": RELAX, "smallest_corner_angle_deg": round(math.degrees(min_angle), 2),
        "face_area_cm2": {"min": round(min(areas) * 1e4, 2), "max": round(max(areas) * 1e4, 2)},
        "bark_mapping_of_new_faces": kinds,
    },
    "checks_in_builder": {"b008_coordinates_reproduced_max_diff": worst, "new_faces_facing_into_wood": 0,
                          "junction_edges_not_shared_by_two_opposite_faces": 0,
                          "b004_edges_elsewhere_with_disagreeing_winding": {"count": len(bad_old), "midpoints_m": bad_old_at},
                          "open_edges_above_ground_cut": 0,
                          "open_edges_at_ground_cut": len(open_edges)},
    "bark_image": {"name": "birch_b009_bark", "size": [W, W], "png_sha256": sha(png),
                   "colours_srgb": {"ivory": IVORY.tolist(), "warm": WARM.tolist(), "mark": MARK.tolist(),
                                    "dark": DARK.tolist()},
                   "lenticels": [{"u": l[0], "v": l[1], "half_length": l[2], "half_height": l[3], "darker_core": l[4]}
                                 for l in LENT],
                   "median_srgb": [float(np.median(px[..., i])) for i in range(3)],
                   "share_marked_over_half": round(float((alpha > 0.5).mean()), 4),
                   "share_luma_under_100": round(float((luma < 100).mean()), 4),
                   "share_luma_under_150": round(float((luma < 150).mean()), 4)},
}
json.dump(info, open(os.path.join(OUT, STEM + "_build_info.json"), "w"), indent=1)
print("BUILD_INFO", json.dumps({"wood": info["wood_triangles"], "junction": info["junction"],
                                "bark": {k: info["bark_image"][k] for k in ("median_srgb", "share_marked_over_half",
                                                                           "share_luma_under_100")}}))
