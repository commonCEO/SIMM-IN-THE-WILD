"""ENV-003 O008 layout-held check (Fable). Plain python3 with numpy; no Blender. Confirms what O008 holds from O007
outside the leaf layout, from the two builders' own sources and metadata:
  the leaf, core, interior and twig mesh code and the whole paint section are text-identical between the builders
  (the preview branch is left out: O008's carries the marker switch used by o008_core_check.py)
  (O008 sets two things in its own compose section that those sections then use: the hidden core's size, CORE_K 0.48
  for O007's 0.60, and the inner tier's share of light, 0.60, multiplied into the light a leaf hands to the paint);
  the lobe table and the clump placement constants are identical;
  every clump's centre and radius is identical in the builder's frame (before the per-axis fit to the held envelope);
  how far each centre moves in the delivered frame because the fit factors differ (reported, not a pass condition).

  python3 o008_layout_check.py <oak_o007_dir> <oak_o008_dir> <out.json>
"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
s7 = open(HERE + "/build_oak_o007.py").read()
s8 = open(HERE + "/build_oak_o008.py").read()
seg = lambda s, a, b: s[s.index(a):s.index(b)]
PB = "# ---------------------------------------------------------------- painted bake"
EX = "bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f\"{BASE}.glb\")"
swap = lambda s: s.replace("O007", "O00X").replace("o007", "o00x").replace("O008", "O00X").replace("o008", "o00x")
same = {
    "mesh code (leaf, ring, blob, tube; def sstep to the crown plan)":
        seg(s7, "def sstep(", "# ---------------------------------------------------------------- crown plan") ==
        seg(s8, "def sstep(", "# ---------------------------------------------------------------- crown plan"),
    "lobe table, constants, profile table, clump placement (crown plan to compose)":
        seg(s7, "# ---------------------------------------------------------------- crown plan", "# ---------------------------------------------------------------- compose") ==
        seg(s8, "# ---------------------------------------------------------------- crown plan", "# ---------------------------------------------------------------- compose"),
    "inner leaves, cores, interiors, fit, twigs, atlas, objects (inner leaves to the preview branch; text only, CORE_K differs by value)":
        swap(seg(s7, "# inner leaves:", "if PREVIEW:")) == swap(seg(s8, "# inner leaves:", "if PREVIEW:")),
    "bakes, paint, materials (painted bake to the export)":
        swap(seg(s7, PB, EX)) == swap(seg(s8, PB, EX)),
}
m7 = json.load(open(sys.argv[1] + "/oak_o007_clumps.json"))
m8 = json.load(open(sys.argv[2] + "/oak_o008_clumps.json"))
c7 = np.array([c["centre"] for c in m7["clumps"]]); c8 = np.array([c["centre"] for c in m8["clumps"]])
r7 = np.array([c["radius"] for c in m7["clumps"]]); r8 = np.array([c["radius"] for c in m8["clumps"]])
f7 = c7 * np.array(m7["fit"]["scale"]) + np.array(m7["fit"]["offset"])
f8 = c8 * np.array(m8["fit"]["scale"]) + np.array(m8["fit"]["offset"])
move = np.linalg.norm(f8 - f7, axis=1)
ang = [float(np.degrees(np.arccos(np.clip(np.dot(a["axis"], b["axis"]), -1, 1)))) for a, b in zip(m7["clumps"], m8["clumps"])]
rep = {"source_sections_identical": same,
       "clumps": [len(c7), len(c8)],
       "centres_identical_in_builder_frame": bool(c7.shape == c8.shape and np.array_equal(c7, c8)),
       "radii_identical": bool(np.array_equal(r7, r8)),
       "lobes_identical": m7["lobes"] == m8["lobes"],
       "fit_o007": m7["fit"], "fit_o008": m8["fit"],
       "centre_move_in_delivered_frame_m": {"max": round(float(move.max()), 4), "mean": round(float(move.mean()), 4),
                                            "per_axis_max": [round(float(v), 4) for v in np.abs(f8 - f7).max(0)]},
       "axis_turn_deg": {"min": round(min(ang), 1), "mean": round(sum(ang) / len(ang), 1), "max": round(max(ang), 1)},
       "axis_up_component_mean": [round(float(np.mean([c["axis"][2] for c in m["clumps"]])), 3) for m in (m7, m8)]}
ok = all(same.values()) and rep["centres_identical_in_builder_frame"] and rep["radii_identical"] and rep["lobes_identical"]
rep["result"] = "PASS" if ok else "FAIL"
json.dump(rep, open(sys.argv[3], "w"), indent=1)
print("LAYOUT_HELD", rep["result"], json.dumps(rep))
sys.exit(0 if ok else 1)
