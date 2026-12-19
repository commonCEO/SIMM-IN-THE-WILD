## Stand-in terrain for GAME-006. Flat ground from the world edge (game.js:465)
## to the coast at tile 164 (model.js:1 WORLD.seaX); the sea beyond it. A boat
## moves only on the sea and Simm on foot only on land. The snow and forest
## colours follow a rough box, not biomeAt; heights (all 0), cliffs, lakes, the
## cave and solid buildings are not modelled. Shelter is a flag the caller sets.
extends RefCounted

const TILE := 32
const WORLD_W := 192
const WORLD_H := 144
const SEA_X := 164 * 32
const ROOM := [64.0, 64.0, 320.0, 256.0]

var sheltered := false


func water(x: float, _y: float) -> bool:
	return x >= SEA_X


func blocked(w: Dictionary, x: float, y: float, enemy: bool, _in_cave: bool) -> bool:
	if w.state.get("interior", null) != null:
		return x < ROOM[0] or x > ROOM[2] or y < ROOM[1] or y > ROOM[3]
	if x < 60 or y < 70 or x > WORLD_W * TILE - 38 or y > WORLD_H * TILE - 60:
		return true
	if w.state.get("boatId", null) != null and not enemy:
		return not water(x, y)
	return water(x, y)


## Flat: every point is at height 0 (model.js heightAt is not modelled).
func height_at(_x: float, _y: float) -> int:
	return 0


## No solid buildings on the arena (model.js:209 solidBuildingAt is not modelled).
func solid_building_at(_w: Dictionary, _x: float, _y: float) -> bool:
	return false


## For colours only: snow north-east of the camp, the sea, forest elsewhere.
func biome_at(x: float, y: float) -> String:
	if water(x, y):
		return "sea"
	if y < 25 * TILE and x > 44 * TILE:
		return "snow"
	return "forest"


func is_sheltered(_w: Dictionary) -> bool:
	return sheltered
