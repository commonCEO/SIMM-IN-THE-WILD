## Terrain for replaying browser_rainbow.json: water, height and solid
## buildings answer from what browser 0.6 answered at the same points. A point
## the recording does not hold is reported and counts as water, so a candidate
## computed differently from the browser cannot pass unnoticed.
extends RefCounted

var answers := {}
var misses := []


static func key(x: float, y: float) -> String:
	return "%d,%d" % [int(x), int(y)]


func _init(case_data: Dictionary) -> void:
	answers[key(case_data.player.x, case_data.player.y)] = {"water": case_data.player_water, "height": int(case_data.player_height), "solid": false}
	for c in case_data.candidates:
		answers[key(c.x, c.y)] = {"water": c.water, "height": int(c.height), "solid": c.solid}


func _at(x: float, y: float) -> Dictionary:
	var k := key(x, y)
	if not answers.has(k) or x != floorf(x) or y != floorf(y):
		misses.append(k)
		return {"water": true, "height": -1, "solid": true}
	return answers[k]


func water(x: float, y: float) -> bool:
	return _at(x, y).water


func height_at(x: float, y: float) -> int:
	return _at(x, y).height


func solid_building_at(_w: Dictionary, x: float, y: float) -> bool:
	return _at(x, y).solid
