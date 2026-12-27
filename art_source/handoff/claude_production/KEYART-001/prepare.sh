#!/bin/bash
# Copies the models and textures that live in other packets of this repository into assets/, then imports the project.
# usage: GODOT=/path/to/godot ./prepare.sh
D=$(cd "$(dirname "$0")" && pwd); P=$(cd "$D/.." && pwd)
cp "$P/ART-005/simm_colours_e002/packet/simm_e002_game.glb" "$D/assets/simm.glb" || exit 1
cp "$P/ART-005/simm_colours_e002/packet/simm_e002_game_key.png" "$D/assets/simm_key.png" || exit 1    # the light of the key picture, see layer.gdshader
for n in leina:leina_l004 bronkings:bronkings_b003; do
	cp "$P/NPC-001/${n#*:}/packet/${n#*:}_game.glb" "$D/assets/${n%:*}.glb" || exit 1
	cp "$P/NPC-001/${n#*:}/packet/${n#*:}_game_key.png" "$D/assets/${n%:*}_key.png" || exit 1    # the light of the key picture, see look.gd
done
cp "$P/ENV-009/understory_us001/understory_us001.glb" "$D/assets/" || exit 1
cp "$P/ENV-006/GS001/gs001_basecolor.png" "$D/assets/" || exit 1
"${GODOT:-godot}" --headless --path "$D" --import
