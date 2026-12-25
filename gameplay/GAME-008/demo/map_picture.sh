#!/bin/bash
# usage: map_picture.sh out.png     draws the map page's picture at 1240 x 880
D=$(cd "$(dirname "$0")/.." && pwd); OUT=$(realpath -m "$1")
export VK_ICD_FILENAMES=${VK_ICD_FILENAMES:-/usr/share/vulkan/icd.d/lvp_icd.json}
cd "$D" && timeout 300 xvfb-run -a -s "-screen 0 1400x1000x24" "${GODOT:-godot}" --path . --rendering-driver vulkan --rendering-method forward_plus --resolution 1240x880 --audio-driver Dummy res://demo/map_picture.tscn -- --shot="$OUT" --wait=5 2>&1 | grep -E "ERROR|error|saved"
