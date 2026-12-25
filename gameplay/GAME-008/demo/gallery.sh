#!/bin/bash
# One page of the interface as a picture. usage: gallery.sh out.png WxH [--page=bag --state=ready --lang=et --pad ...]
D=$(cd "$(dirname "$0")/.." && pwd); OUT=$(realpath -m "$1"); RES=$2; shift 2
export VK_ICD_FILENAMES=${VK_ICD_FILENAMES:-/usr/share/vulkan/icd.d/lvp_icd.json}
cd "$D" && timeout 100 xvfb-run -a -s "-screen 0 2560x1600x24" "${GODOT:-godot}" --path . --rendering-driver vulkan --rendering-method forward_plus --resolution "$RES" --audio-driver Dummy res://demo/gallery.tscn -- --shot="$OUT" "$@" 2>&1 | grep -E "ERROR|SCRIPT|error|at:" | grep -v -i "alsa\|xdg\|cursor" | head -20
