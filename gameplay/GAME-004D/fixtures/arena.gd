## Stand-in terrain for GAME-004D, the same shapes as ARENA in browser_combat.mjs.
## Outside: the browser's world edge (game.js:465) and one pond. Cave: one open
## room with one pillar instead of the dungeon map. House: the 0.6 room box
## without furniture. Everything is forest; shelter is a flag the caller sets.
extends RefCounted

const POND := Rect2(1504, 1088, 192, 192)
const CAVE_ROOM := [64.0, 64.0, 2240.0, 1600.0]
const PILLAR := [1152.0, 768.0, 1216.0, 832.0]
const ROOM := [64.0, 64.0, 320.0, 256.0]
const TILE := 32
const WORLD_W := 192
const WORLD_H := 144

var sheltered := false


func water(x: float, y: float) -> bool:
	return x >= 1504 and x < 1696 and y >= 1088 and y < 1280


func dungeon_blocked(x: float, y: float) -> bool:
	return x < CAVE_ROOM[0] or y < CAVE_ROOM[1] or x > CAVE_ROOM[2] or y > CAVE_ROOM[3] \
		or (x >= PILLAR[0] and x < PILLAR[2] and y >= PILLAR[1] and y < PILLAR[3])


func blocked(w: Dictionary, x: float, y: float, _enemy: bool, in_cave: bool) -> bool:
	if w.state.get("interior", null) != null:
		return x < ROOM[0] or x > ROOM[2] or y < ROOM[1] or y > ROOM[3]
	if in_cave:
		return dungeon_blocked(x, y)
	if x < 60 or y < 70 or x > WORLD_W * TILE - 38 or y > WORLD_H * TILE - 60:
		return true
	return water(x, y)


func biome_at(_x: float, _y: float) -> String:
	return "forest"


func is_sheltered(_w: Dictionary) -> bool:
	return sheltered
