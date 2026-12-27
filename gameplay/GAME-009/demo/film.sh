#!/bin/bash
# demo/film.sh <folder> [names, comma separated] [1600x900]     needs a screen (or xvfb-run) and a Vulkan driver
cd "$(dirname "$0")/.." || exit 1
mkdir -p "$1"; O=$(cd "$1" && pwd)
"${GODOT:-godot}" --path . --resolution "${3:-1600x900}" res://demo/film.tscn -- --out="$O" ${2:+--jobs=$2}
