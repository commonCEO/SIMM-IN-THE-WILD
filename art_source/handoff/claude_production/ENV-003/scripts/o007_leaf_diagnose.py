"""ENV-003 O007 leaf form diagnosis (Fable). Plain python3 with numpy; no Blender. Runs the O007 builder's own leaf
code (read from build_oak_o007.py) at the middle and the ends of its shipped shape ranges and reports, per mesh
density: vertices, triangles, open and degenerate edges, the angle between neighbouring faces (dihedral) over the
whole closed leaf and over the upper face only, and the section: how far the rim sits below the midrib top (the
convex pillow), as a share of the half-width.

  python3 o007_leaf_diagnose.py
"""
import math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(HERE + "/build_oak_o007.py").read()
ns = {"np": np, "math": math}
exec(src[src.index("def sstep("):src.index("def place(")], ns)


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


L = 0.27
print("O007 leaf (rings round a convex lens section, rounded rim, blunt tip); length 0.27 m")
for res, wk in (("full", 0.78), ("lite", 0.80), ("back", 0.82)):
    u0, u1 = ns["SEC"][res]["top_u"]
    for tag, cup, bendk in (("mid", -0.29, 1.0), ("most convex", -0.36, 1.15), ("least convex", -0.22, 0.85)):
        W = wk * L
        V, T, UV = ns["leaf_mesh"](L, W, cup=cup, bend=-0.72 * 0.42 * bendk, twist=0.0, th=0.22 * W, tipup=0.025, res=res)
        ang, open_e, deg = dihedrals(V, T)
        top = np.all((UV[..., 0] >= u0 - 1e-9) & (UV[..., 0] <= u1 + 1e-9), axis=1) & \
            np.all((UV[..., 1] > 0.031) & (UV[..., 1] < 0.999), axis=1) & (UV[..., 1].max(1) < 0.985)
        a2, _, _ = dihedrals(V, T[top])
        hw = 0.5 * W * max(ns["leaf_outline"](t) for t in np.linspace(0, 1, 201))
        print(f"  {res} {tag}: {len(V)} verts, {len(T)} tris, open edges {open_e}, degenerate {deg}; whole leaf dihedral "
              f"median {np.median(ang):.1f}, max {ang.max():.0f}; upper face median {np.median(a2):.1f}, 90th pct "
              f"{np.percentile(a2, 90):.1f}, max {a2.max():.1f}; rim sits {-cup * 100:.0f} % of the half-width below the "
              f"midrib line, thickness at the midrib {0.22 * W * 1000:.0f} mm, widest half-width {hw * 1000:.0f} mm")
