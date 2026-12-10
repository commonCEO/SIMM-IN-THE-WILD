"""ENV-003 O008 exposed-core check (Fable). Plain python3 with PIL and numpy; no Blender.

Counts the pixels in which a hidden volume (a clump core or a lobe interior) is seen, in renders of the marker
preview (`OAK_PREVIEW=cores build_oak_o008.py`, hidden volumes glow magenta, leaves black) made with the same camera
scripts as the packet renders. Crown pixels are counted in the matching clay render of the same preview: everything
above the given row that differs from the backdrop.

  python3 o008_core_check.py <out.json> "<label>=<marker_colour.png>" ...
"""
import json, sys
import numpy as np
from PIL import Image

rep = {}
for arg in sys.argv[2:]:
    label, path = arg.split("=", 1)
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.int32)
    core = (a[..., 0] > 150) & (a[..., 2] > 150) & (a[..., 1] < 90)
    leaf = (a.sum(-1) < 60)                                   # black leaves, lit or not
    n, m = int(core.sum()), int(leaf.sum())
    rep[label] = {"hidden_volume_px": n, "leaf_px": m, "share_of_crown_percent": round(100.0 * n / max(1, n + m), 2)}
    print("CORE_CHECK", label, rep[label])
json.dump(rep, open(sys.argv[1], "w"), indent=1)
