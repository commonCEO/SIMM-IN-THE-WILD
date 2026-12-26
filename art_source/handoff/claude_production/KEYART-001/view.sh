#!/bin/bash
# Contact sheet of models. usage: view.sh out.png WxH columns -- --glb=a.glb[,b.glb] --views=yaw:pitch[:zoom[:height]],... [--size=] [--gap=] [--ground=soil|grass|studio|none] [--anim=name@time] [--blend=name] [--clay=1]
D=$(cd "$(dirname "$0")" && pwd)
OUT=$(realpath -m "$1"); RES=$2; COLS=$3; shift 4
T=$(mktemp -d)
export VK_ICD_FILENAMES=${VK_ICD_FILENAMES:-/usr/share/vulkan/icd.d/lvp_icd.json}
cd "$D" && timeout 400 xvfb-run -a -s "-screen 0 2560x1600x24" "${GODOT:-godot}" --path . --rendering-driver vulkan --rendering-method forward_plus --resolution $RES --audio-driver Dummy --fixed-fps 30 res://viewer.tscn -- --out=$T/v "$@" 2>&1 | grep -i "error\|warn\|cannot" | grep -v -i "alsa\|xdg\|MIT-SHM\|XKEYBOARD\|cursor" | head -20
python3 - $T "$OUT" $COLS <<'PY'
import sys, glob, re
from PIL import Image
t, out, cols = sys.argv[1], sys.argv[2], int(sys.argv[3])
fs = sorted(glob.glob(t + '/v_*.png'), key=lambda p: int(re.findall(r'_(\d+)\.png', p)[0]))
ims = [Image.open(f).convert('RGB') for f in fs]
if ims:
    w, h = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    s = Image.new('RGB', (w * cols, h * rows))
    for i, m in enumerate(ims):
        s.paste(m, ((i % cols) * w, (i // cols) * h))
    s.save(out)
    print('sheet', s.size)
PY
rm -rf $T
