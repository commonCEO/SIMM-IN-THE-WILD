extends RefCounted
## FIXTURE. Hand-made logical terrain for the demo and the tests. It stands in
## for browser heightAt() and blocked() so step_policy.gd can be tried without
## the browser world, Godot world scale or real colliders.
##
## level_rows: one string per row, one digit per cell, the terrain level.
## mark_rows: one string per row, one character per cell:
##   .  free ground
##   w  lake or river water (blocks on foot and in a boat)
##   s  sea water (blocks on foot, the only place a boat may go)
##   #  solid: a prefab, a building or a cave wall
##   t  tree (free to walk through, a "Chop tree" target)
##   b  berry bush (free to walk through, a "Gather berries" target)
## Outside the grid is the map edge.

const Policy := preload("res://step_policy.gd")

var levels: Array = []
var marks: Array = []
var size := Vector2i.ZERO
var height_calls := 0
var obstruction_calls := 0


func _init(level_rows: Array, mark_rows: Array) -> void:
	for row in level_rows:
		var r: Array = []
		for ch in String(row):
			r.append(int(ch))
		levels.append(r)
	for row in mark_rows:
		marks.append(String(row))
	size = Vector2i(String(level_rows[0]).length(), level_rows.size())


static func cell(p: Vector2) -> Vector2i:
	return Vector2i(floori(p.x), floori(p.y))


func inside(c: Vector2i) -> bool:
	return c.x >= 0 and c.y >= 0 and c.x < size.x and c.y < size.y


func level_of(c: Vector2i) -> int:
	return int(levels[c.y][c.x]) if inside(c) else 0


func mark_of(c: Vector2i) -> String:
	return String(marks[c.y][c.x]) if inside(c) else ""


## Injected into step_policy.gd as height_at.
func height_at(p: Vector2) -> int:
	height_calls += 1
	return level_of(cell(p))


## Injected into step_policy.gd as obstruction_at.
func obstruction_at(p: Vector2) -> String:
	obstruction_calls += 1
	var c := cell(p)
	if not inside(c):
		return Policy.O_EDGE
	match mark_of(c):
		"w":
			return Policy.O_WATER
		"s":
			return Policy.O_SEA
		"#":
			return Policy.O_SOLID
	return Policy.O_FREE


## Trees and bushes as resource targets at their cell centres.
func targets() -> Array:
	var out: Array = []
	for y in size.y:
		for x in size.x:
			var m := mark_of(Vector2i(x, y))
			if m == "t" or m == "b":
				out.append({
					"kind": "resource",
					"what": "tree" if m == "t" else "berries",
					"pos": Vector2(x + 0.5, y + 0.5),
				})
	return out


func set_level(c: Vector2i, level: int) -> void:
	levels[c.y][c.x] = level
