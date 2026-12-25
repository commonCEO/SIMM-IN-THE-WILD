#!/bin/bash
# Draws the clearing to a picture. usage: shot.sh out.png [WxH] [--wait=6] [--plain] [--set=key:value,...]
# GODOT = path of the Godot 4.7 binary. Uses the software Vulkan driver when there is no display.
D=$(cd "$(dirname "$0")" && pwd)
OUT=$(realpath -m "$1"); RES=${2:-2048x1270}; shift; shift
export VK_ICD_FILENAMES=${VK_ICD_FILENAMES:-/usr/share/vulkan/icd.d/lvp_icd.json}
cd "$D" && timeout 500 xvfb-run -a -s "-screen 0 2560x1600x24" "${GODOT:-godot}" --path . --rendering-driver vulkan --rendering-method forward_plus --resolution $RES --audio-driver Dummy --fixed-fps 30 -- --shot="$OUT" "$@" 2>&1 | grep -v -i "alsa\|xdg\|MIT-SHM\|XKEYBOARD\|cursor" | tail -15
