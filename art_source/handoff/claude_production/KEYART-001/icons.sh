#!/bin/bash
# Renders item pictures. usage: icons.sh <models folder> <out folder> [size, default 160] [--only=a,b]
# Drawn at 640 and reduced with premultiplied alpha, so the edges stay clean on any panel.
D=$(cd "$(dirname "$0")" && pwd)
IN=$(realpath "$1"); OUT=$(realpath -m "$2"); PX=${3:-160}; shift; shift; shift
T=$(mktemp -d); mkdir -p "$OUT"
export VK_ICD_FILENAMES=${VK_ICD_FILENAMES:-/usr/share/vulkan/icd.d/lvp_icd.json}
cd "$D" && timeout 500 xvfb-run -a -s "-screen 0 1280x800x24" "${GODOT:-godot}" --path . --rendering-driver vulkan --rendering-method forward_plus --resolution 320x240 --audio-driver Dummy res://icons.tscn -- --in="$IN" --out="$T" --px=640 "$@" 2>&1 | grep -E "ERROR|error|icons [0-9]" | head -20
python3 - "$T" "$OUT" "$PX" <<'PY'
import sys, glob, os
import numpy as np
from PIL import Image
t, out, px = sys.argv[1], sys.argv[2], int(sys.argv[3])
for f in sorted(glob.glob(t + '/*.png')):
    a = np.asarray(Image.open(f).convert('RGBA')).astype(np.float32) / 255
    a[..., :3] *= a[..., 3:]
    n = 640 // px
    b = a.reshape(px, n, px, n, 4).mean((1, 3)) if 640 % px == 0 else np.stack([np.asarray(Image.fromarray(a[..., k]).resize((px, px), Image.LANCZOS)) for k in range(4)], -1)
    al = np.clip(b[..., 3:], 0, 1)
    c = np.concatenate([np.where(al > 1e-3, b[..., :3] / np.maximum(al, 1e-3), 0), al], -1)
    Image.fromarray((np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(out, os.path.basename(f)), optimize=True)
PY
rm -rf "$T"
