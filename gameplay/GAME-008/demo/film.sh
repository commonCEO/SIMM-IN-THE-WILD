#!/bin/bash
# Pictures of the running game. usage: film.sh WxH --at=9:a.png,23:b.png [--keys] [--lang=en] ...   (files are placed relative to this folder's parent)
D=$(cd "$(dirname "$0")/.." && pwd); RES=$1; shift
export VK_ICD_FILENAMES=${VK_ICD_FILENAMES:-/usr/share/vulkan/icd.d/lvp_icd.json}
cd "$D" && timeout ${LIMIT:-600} xvfb-run -a -s "-screen 0 2560x1600x24" "${GODOT:-godot}" --path . --rendering-driver vulkan --rendering-method forward_plus --resolution "$RES" --audio-driver Dummy res://demo/film.tscn -- "$@" 2>&1 | grep -v -i "alsa\|xdg\|cursor\|^$\|^Godot\|^Vulkan" | awk '/ERROR/{if(seen[$0]++){skip=1;next}skip=0} /^ +(at:|\[|GDScript)/{if(skip)next} {print}' | head -40
