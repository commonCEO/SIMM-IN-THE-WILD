"""ENV-007 BR002 leaf curvature diagnosis (Fable). Plain python3 with numpy; no Blender. Runs each builder's own leaf
code (read from build_berry_bush_br001.py and build_berry_bush_br002.py) at the middle and the ends of its shipped
shape ranges, and reports, per leaf: vertices, triangles, open or degenerate edges, and the angle between neighbouring
faces (dihedral), over the whole closed leaf and over the upper face only. On BR002 the upper-face figures are given
for the blade alone too (the first ring pair, the round petiole under 1.5 cm long, left out).

  python3 br002_leaf_diagnose.py
"""
import math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def leaf_code(path, start, end):
    src = open(path).read()
    ns = {"np": np, "math": math}
    exec("def sstep(e0, e1, x):\n    t = np.clip((x - e0) / (e1 - e0), 0, 1)\n    return t * t * (3 - 2 * t)\n", ns)
    exec(src[src.index(start):src.index(end)], ns)
    return ns


def tris(F):
    T = []
    for f in F:
        T += [(f[0], f[1], f[2])] + ([(f[0], f[2], f[3])] if len(f) == 4 else [])
    return np.array(T)


def dihedrals(V, T):
    P = V[T]
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    a = np.linalg.norm(n, axis=1)
    n = n / np.maximum(a, 1e-12)[:, None]
    E = {}
    for k, t in enumerate(T):
        for i, j in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            E.setdefault((min(i, j), max(i, j)), []).append(k)
    ang = np.array([math.degrees(math.acos(np.clip(np.dot(n[f[0]], n[f[1]]), -1, 1))) for f in E.values() if len(f) == 2])
    return ang, sum(1 for f in E.values() if len(f) != 2), int(np.sum(a < 1e-12))


def report(name, V, F, top=None):
    T = tris(F)
    ang, open_e, deg = dihedrals(V, T)
    line = (f"{name}: {len(V)} verts, {len(T)} tris, open edges {open_e}, degenerate {deg}; whole leaf dihedral median "
            f"{np.median(ang):.1f}, max {ang.max():.0f}")
    if top is not None:
        for label, keep in top:
            Tt = tris([f for f in F if all(i in keep for i in f)])
            a, _, _ = dihedrals(V, Tt)
            line += f"; {label} median {np.median(a):.1f}, 90th pct {np.percentile(a, 90):.1f}, max {a.max():.1f}"
    print(line)


old = leaf_code(HERE + "/build_berry_bush_br001.py", "ROWS = (", "def place(")
new = leaf_code(HERE + "/build_berry_bush_br002.py", "RINGS = {", "def place(")
L = 0.20
print("BR001 (5 x 5 grid; rim shared by top and bottom, so its dihedral is the knife edge)")
for tag, a in (("mid", (0.27, 0.095, -0.02, 0.0, 0.0095)), ("max", (0.36, 0.14, 0.08, 0.30, 0.011)),
               ("min", (0.18, 0.05, -0.12, -0.30, 0.008))):
    V, F = old["leaf_mesh"](L, 0.64 * L, *a)
    nr, top = len(old["ROWS"]), set()
    for i in range(nr - 1):                          # 8 per row: 5 on top, 3 underneath
        top |= {i * 8 + j for j in range(5)}
    top.add((nr - 1) * 8)
    report(f"  {tag}", V, F, [("upper face", top)])
print("BR002 (rings round a lens section, rounded rim)")
for res in ("full", "lite"):
    K = len(new["TOP_S"][res]) + 2 + len(new["BOT_S"][res]) + 2
    nt, nr = len(new["TOP_S"][res]), len(new["RINGS"][res])
    top = {r * K + k for r in range(nr) for k in range(nt)}
    blade = {r * K + k for r in range(1, nr) for k in range(nt)}
    for tag, a, kw in (("mid", (0.22, 0.05, -0.02, 0.0, 0.008), {"curl": 0.30}),
                       ("max", (0.28, 0.07, 0.06, 0.25, 0.009), {"curl": 0.50}),
                       ("min", (0.16, 0.03, -0.20, -0.25, 0.007), {"curl": 0.10})):
        V, F = new["leaf_mesh"](L, 0.70 * L, *a, res=res, **kw)
        report(f"  {res} {tag}", V, F, [("upper face", top), ("upper face, blade only", blade)])
