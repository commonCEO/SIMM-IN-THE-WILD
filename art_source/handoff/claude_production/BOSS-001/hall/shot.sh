#!/bin/bash
# shot.sh outdir [args of view.gd]: draws the test scene with the software driver. RES=1600x900
D=$(cd "$(dirname "$0")" && pwd); O=$(realpath -m "$1"); shift; mkdir -p "$O"
cd $D/godot && timeout 400 xvfb-run -a -s "-screen 0 2560x1600x24" $GODOT --path . --rendering-driver vulkan --rendering-method forward_plus --resolution ${RES:-1600x900} --audio-driver Dummy --fixed-fps 30 -- --out="$O" "$@" 2>&1 | grep -v -i "alsa\|xdg\|MIT-SHM\|XKEYBOARD\|cursor\|^$" | tail -20
