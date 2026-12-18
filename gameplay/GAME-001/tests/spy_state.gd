extends RefCounted
## TEST DOUBLE. Gives set answers and records every call in order.

var reason_text := ""
var craft_ok := true
var calls: Array = []


func recipe_reason(id: String, _context: Dictionary) -> String:
	calls.append(["recipe_reason", id])
	return reason_text


func can_craft(id: String, _context: Dictionary) -> bool:
	calls.append(["can_craft", id])
	return craft_ok
