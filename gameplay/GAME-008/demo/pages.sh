#!/bin/bash
# Several pages one after another. usage: pages.sh folder WxH back.png name:args [name:args ...]   (commas in args separate options)
D=$(cd "$(dirname "$0")" && pwd); OUT=$1; RES=$2; BACK=$3; shift 3
for e in "$@"; do "$D/gallery.sh" "$OUT/${e%%:*}.png" "$RES" --back="$BACK" $(echo "${e#*:}" | tr ',' ' '); done
