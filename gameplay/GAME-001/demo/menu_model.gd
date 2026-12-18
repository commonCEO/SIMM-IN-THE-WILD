extends RefCounted
## DEMO ONLY. Menu logic for the placeholder crafting menu.
##
## Every row, the details panel and focus moves read one cached reason per
## recipe, filled from readiness.gd in a single refresh. Confirm refreshes
## first, so it always decides on the state at the moment of the press.
## Focus moves never craft. One confirm makes at most one item.

const Readiness := preload("res://readiness.gd")

const CATEGORIES := [
	{"id": "craft", "title": "MEISTERDAMINE", "stations": ["hand", "bench"]},
	{"id": "cook", "title": "TOIDUVALMISTAMINE", "stations": ["fire"]},
	{"id": "smelt", "title": "SULATAMINE", "stations": ["furnace"]},
]

var state
var context: Dictionary
var category := 0
var focus := {"craft": 0, "cook": 0, "smelt": 0}
var reasons := {}
var message := ""
var asks := 0


func _init(p_state, p_context: Dictionary) -> void:
	state = p_state
	context = p_context
	refresh()


func refresh() -> void:
	reasons.clear()
	for id in state.recipe_ids():
		asks += 1
		reasons[id] = Readiness.reason(state, id, context)


func set_context(p_context: Dictionary) -> void:
	context = p_context
	refresh()


func category_id() -> String:
	return CATEGORIES[category].id


func ids() -> Array:
	var stations: Array = CATEGORIES[category].stations
	var out := []
	for id in state.recipe_ids():
		if stations.has(state.recipe(id).station):
			out.append(id)
	return out


func index() -> int:
	var n := ids().size()
	return clampi(int(focus[category_id()]), 0, maxi(0, n - 1))


func selected_id() -> String:
	var list := ids()
	return "" if list.is_empty() else list[index()]


func row(i: int) -> Dictionary:
	var id: String = ids()[i]
	var r: String = reasons.get(id, "")
	return {"id": id, "name": state.recipe(id).name, "reason": r, "ready": r == "", "focused": i == index()}


func details() -> Dictionary:
	var id := selected_id()
	if id == "":
		return {}
	var rec: Dictionary = state.recipe(id)
	var lines := []
	for item in rec.cost:
		var in_bag := int(state.bag.get(item, 0))
		var in_chest := int(state.chest.get(item, 0)) if context.get("chest", false) else 0
		lines.append({"item": item, "name": state.NAMES.get(item, item), "need": int(rec.cost[item]),
			"bag": in_bag, "chest": in_chest, "total": in_bag + in_chest})
	var output := "Tööriist" if rec.get("tool", false) else "%d × %s" % [int(rec.quantity), state.NAMES.get(rec.output, rec.output)]
	var r: String = reasons.get(id, "")
	return {"id": id, "name": rec.name, "station": rec.station, "output": output,
		"lines": lines, "reason": r, "ready": r == ""}


## Moves focus within the current category. Never crafts.
func move(delta: int) -> bool:
	var n := ids().size()
	if n == 0:
		return false
	var i := clampi(index() + delta, 0, n - 1)
	if i == index():
		return false
	focus[category_id()] = i
	message = ""
	return true


func set_focus(i: int) -> bool:
	var n := ids().size()
	if i < 0 or i >= n or i == index():
		return false
	focus[category_id()] = i
	message = ""
	return true


## Keeps each category's own focus.
func switch_category(delta: int) -> void:
	category = wrapi(category + delta, 0, CATEGORIES.size())
	message = ""


## One press, one decision. Blocked recipes explain and pay nothing.
func confirm() -> Dictionary:
	var id := selected_id()
	if id == "":
		return {"id": "", "crafted": false, "reason": ""}
	refresh()
	var r: String = reasons[id]
	if r != "":
		message = r
		return {"id": id, "crafted": false, "reason": r}
	var ok: bool = state.craft(id, context)
	refresh()
	if ok:
		message = "%s valmis!" % state.recipe(id).name
		return {"id": id, "crafted": true, "reason": ""}
	message = Readiness.FULL_BAG
	return {"id": id, "crafted": false, "reason": Readiness.FULL_BAG}
