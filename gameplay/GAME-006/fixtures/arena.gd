## Stand-in terrain for GAME-006. Flat ground from the world edge (game.js:465)
## to the coast at tile 164 (model.js:1 WORLD.seaX); the sea beyond it. A boat
## moves only on the sea and Simm on foot only on land. The snow and forest
## colours follow a rough box, not biomeAt; heights, cliffs, lakes, the cave and
## houses are not modelled. Shelter is a flag the caller sets.
extends RefCounted

const TILE := 32
const WORLD_W := 192
const WORLD_H := 144
const SEA_X := 164 * 32
const ROOM := [64.0, 64.0, 320.0, 256.0]

var sheltered := false


func water(x: float, _y: float) -> bool:
	return x >= SEA_X


func blocked(w: Dictionary, x: float, y: float, _enemy: bool, _in_cave: bool) -> bool:
	if w.state.get("interior", null) != null:
		return x < ROOM[0] or x > ROOM[2] or y < ROOM[1] or y > ROOM[3]
	if x < 60 or y < 70 or x > WORLD_W * TILE - 38 or y > WORLD_H * TILE - 60:
		return true
	if w.state.get("boatId", null) != null:
		return not water(x, y)
	return water(x, y)


## For colours only: snow north-east of the camp, the sea, forest elsewhere.
func biome_at(x: float, y: float) -> String:
	if water(x, y):
		return "sea"
	if y < 25 * TILE and x > 44 * TILE:
		return "snow"
	return "forest"


func is_sheltered(_w: Dictionary) -> bool:
	return sheltered
