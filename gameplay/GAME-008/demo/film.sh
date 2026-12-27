#!/bin/bash
# Pictures and films of the running game. The files are placed relative to this folder's parent.
#   film.sh WxH --at=9:a.png,23:b.png [--keys] [--lang=en] ...      the robot plays, a picture at these seconds
#   film.sh WxH --view=camp,night --out=folder                      one picture of each prepared situation
#   film.sh WxH --film=folder --from=0 --to=63 --fps=20             every picture of a film
# GODOT names the program. LIMIT is the time in seconds after which it is stopped: 600, for a film 6000.
# VK_ICD_FILENAMES names the Vulkan driver. Without it this script takes the software driver.
D=$(cd "$(dirname "$0")/.." && pwd); RES=$1; shift
export VK_ICD_FILENAMES=${VK_ICD_FILENAMES:-/usr/share/vulkan/icd.d/lvp_icd.json}
cd "$D" || exit 1
MOST=600
for a in "$@"; do
	case $a in
		--film=*) mkdir -p "${a#*=}" || exit 1; MOST=6000;;
		--out=*) mkdir -p "${a#*=}" || exit 1;;
	esac
done
MOST=${LIMIT:-$MOST}
timeout "$MOST" xvfb-run -a -s "-screen 0 2560x1600x24" "${GODOT:-godot}" --path . --rendering-driver vulkan --rendering-method forward_plus --resolution "$RES" --audio-driver Dummy res://demo/film.tscn -- "$@" 2>&1 | grep -v -i "alsa\|xdg\|cursor\|^$\|^Godot\|^Vulkan" | awk '/ERROR/{if(seen[$0]++){skip=1;next}skip=0} /^ +(at:|\[|GDScript)/{if(skip)next} {print}' | head -40
CODE=${PIPESTATUS[0]}
[ "$CODE" = 124 ] && echo "film.sh: stopped by the time limit of $MOST seconds before it was done. LIMIT=seconds sets another one."
exit "$CODE"
