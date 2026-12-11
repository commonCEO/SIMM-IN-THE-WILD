"""ENV-005 pine proportion study (Fable): P005's builder run with the proportions and the size that the approved
reference implies beside a 1.35 m player. Proposal evidence only: it writes into a scratch directory and is not an
asset, not P006 and not a packet. build_pine_p005.py itself is not changed: this script reads its source, replaces
the lines listed in SUBS (each must occur exactly once) and runs the result with the same arguments.

  [PINE_PREVIEW=1] [PINE_GRID=0.008] blender -t 1 -b --python-exit-code 1 -P p005_proportion_study.py -- <scratch_out_dir> [seed]

What changes from P005, and why (the measurements are in ../pine_p005_studies/STUDY_NOTES.md):
  size      height 5.50 m to 2.90 m, base reach 1.80 m to 1.00 m: the reference's pine is about 1.9 player heights
            tall and its crown 1.4 wide
  crown     five tiers at 1.15 to 2.40 m in place of six at 1.60 to 4.34 m, sprays drooping 0.66 to 0.86 of their
            length (P005 0.56 to 0.74), so the crown is 1.13 times as tall as wide on screen at the close camera;
            the top tuft and the leader are moved down with it
  trunk     a column: radius 0.137 m at the foot, 0.118 m at 1.2 m up (P005: 0.182 m and 0.148 m at the same
            heights, under a crown 1.65 times as wide), foot flare 1.24 (P005 1.55), butt ridges 3.5 cm (P005 10 cm)
  lobes     unchanged in metres: sprays, tips and blends keep P005's absolute sizes, so on the smaller crown a
            finger is about twice as thick for the crown's width, which is what the reference shows
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "build_pine_p005.py")
SUBS = [
    ('NAME = "ENV005_Pine_P005"', 'NAME = "ENV005_Pine_ProportionStudy"'),
    ("HEIGHT = 5.50", "HEIGHT = 2.90"),
    ("TRUNK_R0 = 0.17", "TRUNK_R0 = 0.125"),
    ("TRUNK_TOP = 4.75", "TRUNK_TOP = 2.52"),
    ("TRI_CROWN = 96000", "TRI_CROWN = 60000"),
    ("    return TRUNK_R0 * (1 - 0.80 * min(1.0, z / TRUNK_TOP)) + 0.012",
     "    return TRUNK_R0 * (1 - 0.80 * min(1.0, z / TRUNK_TOP) ** 2.2) + 0.012"),
    ("    zs = [-0.02, 0.0, 0.04, 0.09, 0.15, 0.23, 0.33, 0.46, 0.62, 0.82, 1.05, 1.4, 1.9, 2.5, 3.1, 3.7, 4.3, 4.8, TRUNK_TOP]",
     "    zs = [-0.02, 0.0, 0.03, 0.06, 0.10, 0.15, 0.22, 0.30, 0.42, 0.56, 0.75, 1.0, 1.3, 1.6, 1.9, 2.2, 2.4, TRUNK_TOP]"),
    ("            r = trunk_r(zc) * (1 + 0.55 * math.exp(-zc / 0.16))",
     "            r = trunk_r(zc) * (1 + 0.24 * math.exp(-zc / 0.12))"),
    ("                r += 0.10 * s * max(0.0, d) ** 6 * math.exp(-zc / 0.22)",
     "                r += 0.035 * s * max(0.0, d) ** 6 * math.exp(-zc / 0.15)"),
    ("TIER_H = (1.60, 2.24, 2.84, 3.38, 3.88, 4.34)", "TIER_H = (1.15, 1.50, 1.83, 2.13, 2.40)"),
    ("R_BASE, R_TOP = 1.80, 0.52", "R_BASE, R_TOP = 1.00, 0.44"),
    ("        droop = rng.uniform(0.56, 0.74) * (0.85 + 0.15 * (1 - f))",
     "        droop = rng.uniform(0.66, 0.86) * (0.85 + 0.15 * (1 - f))"),
    ("        hh = h + rng.uniform(-0.12, 0.12) * (1.0 if i < 4 else 0.6)",
     "        hh = h + rng.uniform(-0.06, 0.06)"),
    ("    for zr, Lr, nr in ((4.76, 0.50, 4), (5.00, 0.32, 3)):", "    for zr, Lr, nr in ((2.58, 0.30, 4), (2.72, 0.20, 3)):"),
    ("LEAD_MID = np.array([0.025, -0.012, 5.12], np.float32)", "LEAD_MID = np.array([0.025, -0.012, 2.80], np.float32)"),
    ("CORE = [(trunk_axis(1.30), trunk_axis(4.70), trunk_r(1.30) + 0.035, trunk_r(4.70) + 0.035),",
     "CORE = [(trunk_axis(1.00), trunk_axis(2.50), trunk_r(1.00) + 0.035, trunk_r(2.50) + 0.035),"),
    ("        (trunk_axis(4.70), LEAD_MID, trunk_r(4.70) + 0.040, 0.050),",
     "        (trunk_axis(2.50), LEAD_MID, trunk_r(2.50) + 0.040, 0.050),"),
    ('os.path.join(OUT, "pine_p005.glb")', 'os.path.join(OUT, "pine_study.glb")'),          # scratch output names
    ('os.path.join(OUT, "pine_p005.blend")', 'os.path.join(OUT, "pine_study.blend")'),
    ('os.path.join(OUT, "pine_p005_build_info.json")', 'os.path.join(OUT, "pine_study_build_info.json")'),
]
src = open(SRC).read()
for old, new in SUBS:
    if src.count(old) != 1:
        raise SystemExit(f"expected exactly one occurrence of: {old!r} (found {src.count(old)})")
    src = src.replace(old, new)
exec(compile(src, SRC + " (proportion study)", "exec"), {"__name__": "__main__", "__file__": SRC})
