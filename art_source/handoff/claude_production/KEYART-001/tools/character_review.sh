#!/bin/bash
# Review pictures of a character. usage: character_review.sh model.glb out-folder yaw pitch size zoom:height [old.glb]
# reference = from yaw and pitch, alternate = from behind; both in colour and in clay. The yaw turns the camera round the figure, while layout.json
# turns the figure, so the sign is the other one. The painting sees Bronkings from -29 16, Leina from -9 11 and Simm from -40 18.
# faces = eyes open, eyes shut and in the middle of talking, from the front, from the side and from the camera of the game (39.8 degrees
# down); zoom:height is where the head is. TALK names another moment for the third column, for a figure without the action talk.
# comparison = the older version at the left, the new one at the right, from the front and from behind. GODOT names the program.
# Colour pictures use the light and the shader for people (viewer option --people=1), clay pictures do not.
D=$(cd "$(dirname "$0")/.." && pwd); M=$(realpath "$1"); OUT=$(realpath -m "$2"); YAW=$3; PITCH=$4; SIZE=$5; FACE=$6; OLD=$7
mkdir -p "$OUT"; T=$(mktemp -d)
one() { "$D/view.sh" "$T/$1.png" 900x1100 1 -- --glb="$M" --size=$SIZE --ground=studio --views=$2 "${@:3}" > /dev/null; }
one reference_colour $YAW:$PITCH --people=1 &
one reference_clay $YAW:$PITCH --clay=1 &
wait
one alternate_colour 205:12 --people=1 &
one alternate_clay 205:12 --clay=1 &
wait
face() { "$D/view.sh" "$T/face_$1.png" 640x640 3 -- --glb="$M" --people=1 --size=$SIZE --ground=studio --views=0:4:$FACE,32:6:$FACE,20:39.8:$FACE "${@:2}" > /dev/null; }
face 1 --anim=idle@0.4 &
face 2 --anim=idle@0.4 --blend=blink &
face 3 --anim=${TALK:-talk@0.9} &
wait
if [ -n "$OLD" ]; then
  "$D/view.sh" "$T/old.png" 900x1100 2 -- --glb="$(realpath "$OLD")" --people=1 --size=$SIZE --ground=studio --views=$YAW:$PITCH,205:12 > /dev/null &
  "$D/view.sh" "$T/new.png" 900x1100 2 -- --glb="$M" --people=1 --size=$SIZE --ground=studio --views=$YAW:$PITCH,205:12 > /dev/null &
  wait
fi
python3 - "$T" "$OUT" <<'P'
import os, sys
from PIL import Image
t, out = sys.argv[1:]
for n in ('reference_colour', 'reference_clay', 'alternate_colour', 'alternate_clay'):
    Image.open(f'{t}/{n}.png').convert('RGB').save(f'{out}/{n}.jpg', quality=92)
s = Image.new('RGB', (1920, 1920))
for i in range(3):
    p = Image.open(f'{t}/face_{i + 1}.png').convert('RGB')
    for k in range(3):
        s.paste(p.crop((640 * k, 0, 640 * k + 640, 640)), (640 * i, 640 * k))
s.save(out + '/faces.jpg', quality=92)
if os.path.exists(t + '/old.png'):
    a, b = (Image.open(f'{t}/{n}.png').convert('RGB') for n in ('old', 'new'))
    w, h = a.size[0] // 2, a.size[1]
    s = Image.new('RGB', (4 * w, h))
    for i, (p, x) in enumerate(((a, 0), (b, 0), (a, w), (b, w))):
        s.paste(p.crop((x, 0, x + w, h)), (i * w, 0))
    s.resize((2 * w, h // 2), Image.LANCZOS).save(out + '/comparison.jpg', quality=92)
P
rm -rf "$T"; ls "$OUT"
