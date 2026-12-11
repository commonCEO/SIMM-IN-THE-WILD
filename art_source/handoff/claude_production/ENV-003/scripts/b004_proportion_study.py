"""ENV-003 birch proportion study (Fable): B004's builder run with the size, the trunks and the crown that the
approved reference shows beside a 1.35 m player. Proposal evidence only: it writes into a scratch directory and is
not an asset, not B005 and not a packet. build_birch_b004.py itself is not changed: this script reads its source,
replaces the lines listed in SUBS (each must occur exactly once) and runs the result with the same arguments.

  blender -b --factory-startup --python-exit-code 1 -P b004_proportion_study.py -- <scratch_out_dir> Study 13

study_proportions.png in ../birch_b004_studies/ uses seed 13. BIRCH_SXY and BIRCH_SZ in the environment override
the two fit factors (defaults 0.70 and 0.57). BIRCH_STUDY=2 adds the clump look of study 2 (SUBS2 below; its sheet
study_clumps.png uses seed 23). What study 1 changes from B004, and why (measurements and results are in
../birch_b004_studies/STUDY_NOTES.md):
  size      about 3.0 m tall and 2.4 m wide in place of 5.0 m and 3.0 m: the reference's birch is about 2.1 player
            heights tall and 1.8 wide on screen. Done with the builder's own fit factors (plan 0.70, height 0.57;
            B004 0.857 and 0.995).
  trunks    two trunks from the ground in place of one trunk that forks at 1.25 m, each about 0.27 m thick at
            knee height after the fit (B004: 0.21 m on a tree 1.7 times as tall): the reference shows two white
            trunks, bare for about half the tree's height
  crown     branches start at 2.50 m before the fit (B004 1.45 m), 12 of them (B004 23), they rise 0.30 to 0.60 of
            their length (B004 0.05 to 0.22) and are about twice as thick, so the wood reads between the clumps
  clumps    at most 12 groups of radius 0.34 m before the fit (B004: 40 built, radius 0.27 m), 2 or 3 lobes each,
            rounder (0.95, B004 0.80), kept out of the line of sight to both trunks up to 3.30 m before the fit
  leaves    0.13 to 0.17 m long before the fit (B004 0.15 to 0.19 m), as wide as long (B004 0.70 to 0.82) with a
            rounder outline, cover 1.50 (B004 1.38), 40 % of them on the inner shell (B004 15 %)
  paint     a leaf's light comes from its height on its whole clump (0.90) and hardly from its own facing (0.10;
            B004 0.55 and 0.45, on the lobe), the underside is 1.5 palette steps darker (B004 5), the leaf normals
            scatter less, and the palette runs from olive to lemon yellow, read from the reference's birch
  bark      2 repeats around every ring and 1.4 m per tile along (B004: by girth and 0.7 m), 12 smaller marks
            (B004 18), and the trunk UVs are keyed by vertex position. B004's builder keys them by vertex index
            and then cuts the mesh at the ground, which renumbers the vertices, so its UVs land on other vertices.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "build_birch_b004.py")
SUBS = [
    ("G_R = 0.27        # base group radius", "G_R = 0.34        # base group radius"),
    ("G_SEP = 0.80      # groups closer", "G_SEP = 1.00      # groups closer"),
    ("    n_l = 2 if R < 0.9 * G_R else (3 if R < 1.25 * G_R else 4)", "    n_l = 2 if R < 1.0 * G_R else 3"),
    ("INNER_SHARE = 0.15 ", "INNER_SHARE = 0.40 "),
    ("INNER_DEPTH = 0.66", "INNER_DEPTH = 0.78"),
    ("                        light = 0.30 + 0.16 * hc + srng.uniform(-0.02, 0.02)",
     "                        light = 0.36 + 0.16 * hc + srng.uniform(-0.02, 0.02)"),
    ("G_MAX = 58        # hard cap", "G_MAX = 12        # hard cap"),
    ("VERT = 0.80       # lobes", "VERT = 0.95       # lobes"),
    ("FORK_TOP = 2.75   # no group", "FORK_TOP = 3.60   # no group"),
    ("    if c.y < 0 and -0.15 - R < c.x < 0.55 + R and 0.50 < c.z + 0.90 * c.y < 2.55:",
     "    if c.y < 0 and -0.45 - R < c.x < 0.85 + R and 0.50 < c.z + 0.90 * c.y < 3.30:"),
    ("REACH = 0.74   # B002 used 0.70", "REACH = 0.78   # B002 used 0.70"),
    ("""TRUNK = [(0.00, 0.00, 0.00, 0.21), (0.00, 0.00, 0.16, 0.16), (0.01, 0.00, 0.45, 0.135), (0.02, 0.01, 0.85, 0.125),
         (0.02, 0.01, 1.25, 0.118), (0.00, 0.00, 1.65, 0.108), (-0.04, -0.01, 2.05, 0.098), (-0.08, -0.02, 2.45, 0.088),
         (-0.12, -0.02, 2.85, 0.078), (-0.15, -0.01, 3.25, 0.068), (-0.17, 0.00, 3.65, 0.057),
         (-0.18, 0.01, 4.05, 0.046), (-0.18, 0.02, 4.45, 0.035), (-0.17, 0.03, 4.80, 0.026)]""",
     """TRUNK = [(0.00, 0.00, 0.00, 0.28), (0.00, 0.00, 0.16, 0.22), (-0.01, 0.00, 0.45, 0.200), (-0.03, 0.01, 0.85, 0.195),
         (-0.06, 0.01, 1.25, 0.190), (-0.10, 0.00, 1.65, 0.180), (-0.15, -0.01, 2.05, 0.165), (-0.21, -0.02, 2.45, 0.148),
         (-0.27, -0.02, 2.85, 0.128), (-0.32, -0.01, 3.25, 0.106), (-0.36, 0.00, 3.65, 0.084),
         (-0.39, 0.01, 4.05, 0.064), (-0.41, 0.02, 4.45, 0.046), (-0.42, 0.03, 4.80, 0.032)]"""),
    ("    reps = max(1, round(2 * math.pi * r / 0.45))", "    reps = 2"),
    ("V_TILE = 0.7\n", "V_TILE = 1.4\n"),
    ("        end = p0 + sd * tl + UP * (-tl * rng.uniform(0.25, 0.55))", "        end = p0 + sd * tl + UP * (tl * rng.uniform(-0.15, 0.25))"),
    ("marks = [(mrng.random(), mrng.random(), mrng.uniform(0.10, 0.24), mrng.uniform(0.020, 0.040), mrng.uniform(0.90, 1.0))",
     "marks = [(mrng.random(), mrng.random(), mrng.uniform(0.07, 0.12), mrng.uniform(0.013, 0.022), mrng.uniform(0.90, 1.0))"),
    ("         for _ in range(18)]", "         for _ in range(12)]"),
    ("stem2 = bezier_chain(trunk_ids[4], Vector((0.30, 0.00, 1.80)), Vector((0.50, 0.03, 4.25)), 0.088, 0.024, 7, 0.015)",
     "s2b = add_node((0.34, 0.00, 0.02), 0.26)\n"
     "edges.append((n_base, s2b))\n"
     "stem2 = [s2b] + bezier_chain(s2b, Vector((0.40, 0.00, 1.60)), Vector((0.78, 0.03, 4.40)), 0.21, 0.032, 9, 0.015)"),
    ("Z0, Z1 = 1.45, 4.60", "Z0, Z1 = 2.50, 4.50"),
    ("    z += rng.uniform(0.10, 0.20)", "    z += rng.uniform(0.13, 0.23)"),
    ("    end = p0 + d * L + UP * L * rng.uniform(0.05, 0.22)", "    end = p0 + d * L + UP * L * rng.uniform(0.30, 0.60)"),
    ("    r0 = min(nodes[start][1] * 0.50, 0.011 + 0.017 * L)", "    r0 = min(nodes[start][1] * 0.60, 0.030 + 0.030 * L)"),
    ("    ch = bezier_chain(start, ctrl, end, r0, 0.010, 4)", "    ch = bezier_chain(start, ctrl, end, r0, 0.020, 4)"),
    ("LEAF_L = (0.150, 0.190)", "LEAF_L = (0.130, 0.170)"),
    ("COVER = 1.38 ", "COVER = 1.50 "),
    ("OUTLINE = [(0.0, 0.0), (0.26, 0.40), (0.62, 0.36), (1.0, 0.0), (0.62, -0.36), (0.26, -0.40)]",
     "OUTLINE = [(0.0, 0.0), (0.20, 0.42), (0.66, 0.46), (1.0, 0.0), (0.66, -0.46), (0.20, -0.42)]"),
    ("ax = rotate(tdn, nn, sd * math.radians(srng.uniform(35, 85)))", "ax = rotate(tdn, nn, sd * math.radians(srng.uniform(10, 45)))"),
    ("ax = unit(ax + nn * srng.uniform(0.10, 0.38))", "ax = unit(ax + nn * srng.uniform(0.06, 0.22))"),
    ("add_leaf(base, ax, fn, L, L * srng.uniform(0.70, 0.82), col,", "add_leaf(base, ax, fn, L, L * srng.uniform(0.92, 1.05), col,"),
    ("LOOK_GAIN, LOOK_MID, LOOK_UP, LOOK_DN, LOOK_H = 1.5, 0.56, 0.40, 0.30, 0.18",
     "LOOK_GAIN, LOOK_MID, LOOK_UP, LOOK_DN, LOOK_H = 1.3, 0.62, 0.38, 0.26, 0.10"),
    ("                        hl = max(-1.0, min(1.0, (q - lc).z / (VERT * lr)))",
     "                        hl = max(-1.0, min(1.0, ((q - c).z + 0.35 * R) / (1.2 * R)))"),
    ("                        s_ = max(-1.0, min(1.0, LOOK_GAIN * (0.55 * hl + 0.45 * fn.z)))",
     "                        s_ = max(-1.0, min(1.0, LOOK_GAIN * (0.90 * hl + 0.10 * fn.z)))"),
    ("fn = unit(nn * 0.62 + UP * 0.38 + Vector((srng.gauss(0, 0.18), srng.gauss(0, 0.18), srng.gauss(0, 0.10))))",
     "fn = unit(nn * 0.62 + UP * 0.38 + Vector((srng.gauss(0, 0.07), srng.gauss(0, 0.07), srng.gauss(0, 0.04))))"),
    ("under_col=max(0.0, col - 5))", "under_col=max(0.0, col - 1.5))"),
    ("""stops = [(0.0, hexc("55762F")), (0.25, hexc("7A9A36")), (0.5, hexc("9FB83C")), (0.72, hexc("BCCB46")),
         (0.88, hexc("D0D656")), (1.0, hexc("E2E07E"))]""",
     """stops = [(0.0, hexc("586C24")), (0.25, hexc("849432")), (0.5, hexc("ADBA38")), (0.72, hexc("CFD642")),
         (0.88, hexc("E6E44E")), (1.0, hexc("F2EE74"))]"""),
    # the builder keys the trunk UVs by vertex index and then cuts the mesh at the ground, which renumbers the
    # vertices; keyed by position the UVs stay with their vertices (measured on B004 in the study notes)
    ("    vinfo[v.index] = (u, vv, reps)", "    vinfo[tuple(round(c, 5) for c in v.co)] = (u, vv, reps)"),
    ("        if lp.vert.index in vinfo:", "        if tuple(round(c, 5) for c in lp.vert.co) in vinfo:"),
    ("            u, vv, reps = vinfo[lp.vert.index]", "            u, vv, reps = vinfo[tuple(round(c, 5) for c in lp.vert.co)]"),
    ("sxy, sz = 0.8567986217041825, 0.9948599308382897", 'sxy, sz = float(os.environ.get("BIRCH_SXY", "0.70")), float(os.environ.get("BIRCH_SZ", "0.57"))'),
]
# Study 2, the clump look (BIRCH_STUDY=2): applied to the source after SUBS, so each old string is study 1's line.
SUBS2 = [
    # more clumps of more equal size, further apart, and wood in view higher up
    ("    cands.append((tip + UP * 0.02, d, 1.7))", "    cands.append((tip + UP * 0.02, d, 1.15))"),
    ("G_R = 0.34        # base group radius", "G_R = 0.30        # base group radius"),
    ("G_SEP = 1.00      # groups closer", "G_SEP = 1.20      # groups closer"),
    ("G_MAX = 12        # hard cap", "G_MAX = 18        # hard cap"),
    ("    z += rng.uniform(0.13, 0.23)", "    z += rng.uniform(0.10, 0.18)"),
    ("0.50 < c.z + 0.90 * c.y < 3.30:", "0.50 < c.z + 0.90 * c.y < 3.90:"),
    ("FORK_TOP = 3.60   # no group", "FORK_TOP = 4.20   # no group"),
    # each clump hangs: its lobes run down more than out, are taller than wide, and are leafed nearly all the way
    # under (to 163 degrees from the top; study 1 and B004 stop at 121)
    ("        lc = c + out * (0.42 * R * k) - UP * (0.34 * R * k ** 1.25)", "        lc = c + out * (0.30 * R * k) - UP * (0.55 * R * k ** 1.25)"),
    ("VERT = 0.95       # lobes", "VERT = 1.10       # lobes"),
    ("RIM = 2.12 ", "RIM = 2.85 "),
    ("CAP_MIN = 1.85 ", "CAP_MIN = 2.40 "),
    # fewer dark gaps: five sprays start at each lobe's pole (the builder leaves the pole open), leaves lie flatter,
    # the inner shell is denser, nearer the surface and lighter, and the underside is half a palette step darker
    ("            srng.shuffle(starts)\n",
     "            srng.shuffle(starts)\n"
     "            starts = [polar_dir(0.12, 1.2566 * i + 0.6 * layer) for i in range(5)] + starts   # close the pole\n"),
    ("ax = unit(ax + nn * srng.uniform(0.06, 0.22))", "ax = unit(ax + nn * srng.uniform(0.03, 0.14))"),
    ("INNER_SHARE = 0.40 ", "INNER_SHARE = 0.60 "),
    ("INNER_DEPTH = 0.78", "INNER_DEPTH = 0.86"),
    ("                        light = 0.36 + 0.16 * hc + srng.uniform(-0.02, 0.02)",
     "                        light = 0.46 + 0.16 * hc + srng.uniform(-0.02, 0.02)"),
    ("under_col=max(0.0, col - 1.5))", "under_col=max(0.0, col - 0.5))"),
    ("LOOK_GAIN, LOOK_MID, LOOK_UP, LOOK_DN, LOOK_H = 1.3, 0.62, 0.38, 0.26, 0.10",
     "LOOK_GAIN, LOOK_MID, LOOK_UP, LOOK_DN, LOOK_H = 1.3, 0.68, 0.32, 0.26, 0.10"),
    # wood that carries no clump is dropped, so no bare twig ends stand out of the crown
    ("lobes_all = []\n",
     "def _has(p):\n"
     "    return any((p - g[0]).length < 1.5 * g[2] for g in groups)\n"
     "twigs[:] = [t for t in twigs if _has(nodes[t[0][-1]][0])]\n"
     "_tw_par = {e[0] for e in edges for t in twigs if e[1] == t[0][0]}\n"
     "branches[:] = [b for b in branches if _has(nodes[b[0][-1]][0]) or _has(nodes[b[0][2]][0]) or any(n in _tw_par for n in b[0])]\n"
     "lobes_all = []\n"),
    # bark marks dark brown in place of near black
    ('white, warm, dark = hexc("EAE6DC"), hexc("CFC8BA"), hexc("2C2723")', 'white, warm, dark = hexc("EAE6DC"), hexc("CFC8BA"), hexc("54453A")'),
]
STUDY = os.environ.get("BIRCH_STUDY", "1")
if STUDY not in ("1", "2"):
    raise SystemExit("BIRCH_STUDY must be 1 or 2")
src = open(SRC).read()
for old, new in SUBS + (SUBS2 if STUDY == "2" else []):
    if src.count(old) != 1:
        raise SystemExit(f"expected exactly one occurrence of: {old!r} (found {src.count(old)})")
    src = src.replace(old, new)
exec(compile(src, SRC + " (proportion study)", "exec"), {"__name__": "__main__", "__file__": SRC})
