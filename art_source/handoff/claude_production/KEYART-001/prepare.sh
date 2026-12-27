#!/bin/bash
# Copies the models and textures that live in other packets of this repository into assets/, then imports the project.
# usage: GODOT=/path/to/godot ./prepare.sh
D=$(cd "$(dirname "$0")" && pwd); P=$(cd "$D/.." && pwd)
cp "$P/ART-005/simm_colours_e002/packet/simm_e002_game.glb" "$D/assets/simm.glb"
for n in leina:leina_l004 bronkings:bronkings_b003; do
	cp "$P/NPC-001/${n#*:}/packet/${n#*:}_game.glb" "$D/assets/${n%:*}.glb"
	cp "$P/NPC-001/${n#*:}/packet/${n#*:}_key.png" "$D/assets/${n%:*}_key.png"    # the light of the key picture, see look.gd
done
cp "$P/ENV-009/wildflowers_wf001/wildflowers_wf001.glb" "$D/assets/"
cp "$P/ENV-009/understory_us001/understory_us001.glb" "$P/ENV-010/herbs_hb001/herbs_hb001.glb" "$D/assets/"
cp "$P/ENV-006/GS001/gs001_basecolor.png" "$P/ENV-006/GS001/gs001_normal.png" "$D/assets/"
cp "$P/ENV-008/TU001/tu001_basecolor.png" "$P/ENV-008/TU001/tu001_normal.png" "$D/assets/"
"${GODOT:-godot}" --headless --path "$D" --import
