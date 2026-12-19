## Stand-in terrain for GAME-004E, the same shapes as ARENA in browser_nups.mjs.
## blocked() follows game.js:457-462: the house room box (no furniture), the
## cave as one open room with one pillar, the world edge, the boat rule (a boat
## and anything that is not an enemy may only be on sea water), then water.
## Outdoors there is one pond and one strip of sea; the rest is flat forest.
## No solid buildings: the scenarios place only nests, which have no bounds
## (model.js:207), and the home is level 0, so prefabBlocked is false.
extends RefCounted

const POND := [1504.0, 1088.0, 1696.0, 1280.0]
const SEA := [2560.0, 640.0, 2880.0, 1600.0]
const CAVE_ROOM := [64.0, 64.0, 2240.0, 1600.0]
const PILLAR := [1152.0, 768.0, 1216.0, 832.0]
const ROOM := [64.0, 64.0, 320.0, 256.0]  # game.js:458: 2 to 10 by 2 to 8 tiles
const TILE := 32
const WORLD_W := 192
const WORLD_H := 144


static func _inside(r: Array, x: float, y: float) -> bool:
	return x >= r[0] and x < r[2] and y >= r[1] and y < r[3]


func water(x: float, y: float) -> bool:
	return _inside(POND, x, y) or _inside(SEA, x, y)


func biome_at(x: float, y: float) -> String:
	return "sea" if _inside(SEA, x, y) else "forest"


func height_at(_x: float, _y: float) -> int:
	return 0


func dungeon_blocked(x: float, y: float) -> bool:
	return x < CAVE_ROOM[0] or y < CAVE_ROOM[1] or x > CAVE_ROOM[2] or y > CAVE_ROOM[3] or _inside(PILLAR, x, y)


func blocked(w: Dictionary, x: float, y: float, enemy: bool, in_cave: bool) -> bool:
	if w.state.get("interior", null) != null:
		return x < ROOM[0] or x > ROOM[2] or y < ROOM[1] or y > ROOM[3]
	if in_cave:
		return dungeon_blocked(x, y)
	if x < 60 or y < 70 or x > WORLD_W * TILE - 38 or y > WORLD_H * TILE - 60:
		return true
	if w.state.get("boatId", null) != null and not enemy:
		return not water(x, y) or biome_at((floor(x / 32) + 0.5) * 32, (floor(y / 32) + 0.5) * 32) != "sea"
	return water(x, y)
