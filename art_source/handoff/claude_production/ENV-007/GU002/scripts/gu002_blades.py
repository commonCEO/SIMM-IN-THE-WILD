"""ENV-007 GU002: blade table of GU002 beside GU001, measured on the six delivered GLBs (Fable).

  python3 gu002_blades.py <GU002 dir> <GU001 dir> <out.json>

Plain python3 with numpy; no Blender, and no code shared with the builders or with check_gu002.py.
A blade is a connected piece of the mesh; its index is its UV column. At each level (one value of v) the vertex with
the lowest u is the left edge, the middle one the midrib, the highest the right edge.
Measured per blade:
  length_cm            along the centre line: the mid points between the two edges at each level, then the tip
  full_width_cm        edge to edge at each level; greatest_full_width_cm is the largest of them
  length_over_width    length over the greatest full width
  taper                full width at each level as a share of the greatest, with the level's place along the blade
  lean_deg             of the first and of the last piece of the centre line, from the vertical
Tested, exit 1 if not: what GU002 says it holds from GU001.
  - the same number of blades per variant and of levels per blade;
  - every blade's root at GU001's place (0.01 mm) and its heading at the root within 0.05 degrees of GU001's;
  - every blade's root colour and tip colour equal to GU001's within 0.00002 per component. The pigment rule gives
    the same colour at the root and at the tip when the palette, the blade's value factor and its tip share are held;
  - the material equal apart from its name.
"""
import json
import math
import os
import struct
import sys

import numpy as np

P2, P1, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
SIZE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
COMP = {5121: "B", 5123: "H", 5125: "I", 5126: "f"}


def read(path):
    raw = open(path, "rb").read()
    jl = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20:20 + jl])
    blob = raw[28 + jl:]

    def arr(i):
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        start = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(blob, "<" + COMP[a["componentType"]], a["count"] * SIZE[a["type"]], start).reshape(
            a["count"], SIZE[a["type"]]).astype(np.float64)

    prim = doc["meshes"][0]["primitives"][0]
    at = prim["attributes"]
    material = dict(doc["materials"][0])
    material.pop("name")
    return arr(at["POSITION"]), arr(at["TEXCOORD_0"]), arr(at["COLOR_0"]), arr(prim["indices"]).astype(int).reshape(-1, 3), material


def blades_of(path):
    pos, uv, col, tri, material = read(path)
    parent = list(range(len(pos)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for a, b, c in tri.tolist():
        parent[find(a)] = find(b)
        parent[find(c)] = find(b)
    label = np.array([find(i) for i in range(len(pos))])
    pieces = sorted(set(label.tolist()))
    out = {}
    for piece in pieces:
        vs = np.where(label == piece)[0]
        index = int(math.floor(uv[vs, 0].mean() * len(pieces)))
        v = np.round(uv[vs, 1], 6)
        places = sorted(set(v.tolist()))
        centres, widths = [], []
        for x in places[:-1]:
            lvl = vs[v == x]
            lvl = lvl[np.argsort(uv[lvl, 0])]
            assert len(lvl) == 3, (path, index, x)
            centres.append((pos[lvl[0]] + pos[lvl[2]]) / 2)
            widths.append(float(np.linalg.norm(pos[lvl[2]] - pos[lvl[0]])))
            if x == places[0]:
                across = pos[lvl[2]] - pos[lvl[0]]
                root_colour = col[lvl[0], :3]
        tip = vs[np.argmax(v)]
        centres.append(pos[tip])
        steps = [b - a for a, b in zip(centres, centres[1:])]
        length = float(sum(np.linalg.norm(s) for s in steps))

        def lean(s):
            return round(math.degrees(math.acos(s[1] / np.linalg.norm(s))), 1)

        out[index] = {
            "levels": len(places) - 1, "triangles": int((label[tri[:, 0]] == piece).sum()),
            "length_cm": round(length * 100, 2),
            "full_width_cm": [round(w * 100, 3) for w in widths],
            "greatest_full_width_cm": round(max(widths) * 100, 3),
            "length_over_width": round(length / max(widths), 2),
            "taper": [[x, round(w / max(widths), 3)] for x, w in zip(places[:-1], widths)] + [[1.0, 0.0]],
            "lean_deg": [lean(steps[0]), lean(steps[-1])],
            "tip_height_cm": round(float(pos[tip, 1]) * 100, 2),
            "_root": centres[0], "_across": across, "_root_colour": root_colour, "_tip_colour": col[tip, :3],
        }
    return [out[i] for i in range(len(pieces))], material


table, fails = {}, []
for v in "abc":
    new, mat2 = blades_of(os.path.join(P2, "grass_tuft_gu002_%s.glb" % v))
    old, mat1 = blades_of(os.path.join(P1, "grass_tuft_gu001_%s.glb" % v))
    held = {"blades": len(new) == len(old), "material_apart_from_its_name": mat1 == mat2}
    if len(new) == len(old):
        held["levels_per_blade"] = [a["levels"] for a in new] == [b["levels"] for b in old]
        held["greatest_root_shift_mm"] = round(max(float(np.linalg.norm(a["_root"] - b["_root"])) for a, b in zip(new, old)) * 1000, 4)
        turn = []
        for a, b in zip(new, old):
            ua, ub = a["_across"] / np.linalg.norm(a["_across"]), b["_across"] / np.linalg.norm(b["_across"])
            turn.append(math.degrees(math.acos(min(1.0, float(ua @ ub)))))
        held["greatest_turn_of_heading_at_the_root_deg"] = round(max(turn), 4)
        held["greatest_root_colour_difference"] = round(max(float(np.abs(a["_root_colour"] - b["_root_colour"]).max()) for a, b in zip(new, old)), 7)
        held["greatest_tip_colour_difference"] = round(max(float(np.abs(a["_tip_colour"] - b["_tip_colour"]).max()) for a, b in zip(new, old)), 7)
        ok = (held["levels_per_blade"] and held["material_apart_from_its_name"] and held["greatest_root_shift_mm"] <= 0.01
              and held["greatest_turn_of_heading_at_the_root_deg"] <= 0.05
              and held["greatest_root_colour_difference"] <= 2e-5 and held["greatest_tip_colour_difference"] <= 2e-5)
    else:
        ok = False
    held["result"] = "PASS" if ok else "FAIL"
    if not ok:
        fails.append(v)
    for rows in (new, old):
        for r in rows:
            for k in [k for k in r if k.startswith("_")]:
                del r[k]
    table[v.upper()] = {"held_from_gu001": held, "gu002": new, "gu001": old}


def ranges(rows):
    return {"blades": len(rows),
            "length_cm": [min(r["length_cm"] for r in rows), max(r["length_cm"] for r in rows)],
            "greatest_full_width_cm": [min(r["greatest_full_width_cm"] for r in rows), max(r["greatest_full_width_cm"] for r in rows)],
            "length_over_width": [min(r["length_over_width"] for r in rows), max(r["length_over_width"] for r in rows)]}


summary = {}
for fam in ("gu001", "gu002"):
    rows = [r for v in table.values() for r in v[fam]]
    summary[fam] = {"all_blades": ranges(rows), "blades_with_four_levels": ranges([r for r in rows if r["levels"] == 4]),
                    "blades_with_three_levels": ranges([r for r in rows if r["levels"] == 3])}
out = {"what": "blades of GU002 and GU001 measured on the delivered GLBs; lengths and widths in cm; a taper entry is "
               "[place along the blade, full width as a share of the blade's greatest]",
       "summary": summary, "variants": table, "result": "PASS" if not fails else "FAIL"}
json.dump(out, open(OUT, "w"), indent=1)
print(json.dumps(summary, indent=1))
for v, t in table.items():
    print(v, t["held_from_gu001"])
print("BLADES", out["result"])
sys.exit(0 if not fails else 1)
