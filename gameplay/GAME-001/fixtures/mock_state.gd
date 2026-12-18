extends RefCounted
## FIXTURE ONLY. Not PC code and not PC data.
##
## A small in-memory stand-in for the PC crafting state, so the readiness
## module, the demo and the tests have something realistic to read. The rules
## and messages are copied from browser 0.6 (src/model.js craftItem,
## payNearby, usedSlots, addItem; src/game.js recipeBlock):
## 20 bag slots, stacks of 20, the bag pays first and the nearby chest second,
## a failed craft changes nothing, tools go to ownership and take no bag slot,
## and each cook or smelt burns 5 seconds of station fuel.
##
## context keys used here:
##   near: Array of stations next to Simm ("bench", "fire", "furnace")
##   chest: bool, true when a chest is in range and its items count

const STACK := 20
const FUEL_PER_CRAFT := 5.0

const NAMES := {
	"wood": "Puit", "stone": "Kivi", "herbs": "Maitsetaim", "fiber": "Taimekiud",
	"meat": "Metsloomaliha", "roast": "Küpseliha", "fish": "Kala",
	"cookedFish": "Küpsetatud kala", "carrot": "Porgand", "potato": "Kartul",
	"water": "Joogivesi", "stew": "Metsahautis", "ironOre": "Rauamaak",
	"iron": "Rauakang", "copperOre": "Vasemaak", "copper": "Vasekang",
	"pickaxe": "Kivikirka", "torch": "Tõrvik",
}

const STATION_NAMES := {
	"hand": "käsitsi", "bench": "meisterdamislaud", "fire": "lõke", "furnace": "sulatusahi",
}

## Menu order. Costs and quantities from browser 0.6 src/model.js recipes.
const RECIPES := [
	{"id": "fiber", "name": "Taimekiud", "station": "hand", "cost": {"herbs": 1}, "output": "fiber", "quantity": 3},
	{"id": "pickaxe", "name": "Kivikirka", "station": "bench", "cost": {"wood": 3, "stone": 3, "fiber": 1}, "tool": true},
	{"id": "torch", "name": "Tõrvik", "station": "bench", "cost": {"wood": 2, "fiber": 1}, "tool": true},
	{"id": "roast", "name": "Küpsetatud liha", "station": "fire", "cost": {"meat": 1}, "output": "roast", "quantity": 1},
	{"id": "cookedFish", "name": "Küpsetatud kala", "station": "fire", "cost": {"fish": 1}, "output": "cookedFish", "quantity": 1},
	{"id": "stew", "name": "Metsahautis", "station": "fire", "cost": {"meat": 1, "carrot": 1, "potato": 1, "herbs": 1, "water": 1}, "output": "stew", "quantity": 1},
	{"id": "iron", "name": "Rauakang", "station": "furnace", "cost": {"ironOre": 2}, "output": "iron", "quantity": 1},
	{"id": "copper", "name": "Vasekang", "station": "furnace", "cost": {"copperOre": 2}, "output": "copper", "quantity": 1},
]

var slots := 20
var bag := {}
var chest := {}
var tools: Array = []
var fuel := {"fire": 0.0, "furnace": 0.0}


func recipe_ids() -> Array:
	var ids := []
	for r in RECIPES:
		ids.append(r.id)
	return ids


func recipe(id: String) -> Dictionary:
	for r in RECIPES:
		if r.id == id:
			return r
	return {}


## Same order of checks as browser 0.6 recipeBlock().
func recipe_reason(id: String, context: Dictionary) -> String:
	var r := recipe(id)
	if r.is_empty():
		return "Tundmatu retsept."
	if r.get("tool", false) and tools.has(id):
		return "Juba olemas"
	var near: Array = context.get("near", [])
	var station: String = r.station
	if station == "bench" and not near.has("bench"):
		return "Vajad meisterdamislauda."
	if station == "fire" or station == "furnace":
		if not near.has(station):
			return "Mine jaama kõrvale, et seda kasutada."
		if float(fuel.get(station, 0.0)) <= 0.0:
			return "Lisa jaama kütust."
	var missing := missing_text(r.cost, context)
	if missing != "":
		return "Puudu: " + missing
	return ""


func can_craft(id: String, context: Dictionary) -> bool:
	if recipe_reason(id, context) != "":
		return false
	var r := recipe(id)
	if r.get("tool", false):
		return not tools.has(id)
	var after := bag_after_payment(r.cost, context)
	var out: String = r.output
	after[out] = int(after.get(out, 0)) + int(r.quantity)
	return used_slots(after) <= slots


## Pays and adds the output only when can_craft agrees. Returns false and
## changes nothing otherwise.
func craft(id: String, context: Dictionary) -> bool:
	if not can_craft(id, context):
		return false
	var r := recipe(id)
	var new_chest := _chest_after_payment(r.cost) if context.get("chest", false) else chest
	bag = bag_after_payment(r.cost, context)
	chest = new_chest
	if r.get("tool", false):
		tools.append(id)
	else:
		bag[r.output] = int(bag.get(r.output, 0)) + int(r.quantity)
	if fuel.has(r.station):
		fuel[r.station] = maxf(0.0, float(fuel[r.station]) - FUEL_PER_CRAFT)
	return true


func have(item: String, context: Dictionary) -> int:
	var n := int(bag.get(item, 0))
	if context.get("chest", false):
		n += int(chest.get(item, 0))
	return n


func missing_text(cost: Dictionary, context: Dictionary) -> String:
	var parts := PackedStringArray()
	for item in cost:
		var short := int(cost[item]) - have(item, context)
		if short > 0:
			parts.append("%d %s" % [short, NAMES.get(item, item)])
	return ", ".join(parts)


## The bag as it would be after paying, bag first.
func bag_after_payment(cost: Dictionary, _context: Dictionary) -> Dictionary:
	var after := bag.duplicate(true)
	for item in cost:
		var own := mini(int(cost[item]), int(after.get(item, 0)))
		after[item] = int(after.get(item, 0)) - own
		if after[item] <= 0:
			after.erase(item)
	return after


func _chest_after_payment(cost: Dictionary) -> Dictionary:
	var after := chest.duplicate(true)
	for item in cost:
		var left := int(cost[item]) - mini(int(cost[item]), int(bag.get(item, 0)))
		if left > 0:
			after[item] = int(after.get(item, 0)) - left
			if after[item] <= 0:
				after.erase(item)
	return after


static func used_slots(inventory: Dictionary) -> int:
	var n := 0
	for item in inventory:
		var count := int(inventory[item])
		if count > 0:
			n += ceili(count / float(STACK))
	return n


## Demo helpers. They stand in for things that happen while the menu is open.
func move_to_chest(item: String, amount: int) -> bool:
	if int(bag.get(item, 0)) < amount or amount < 1:
		return false
	bag[item] = int(bag[item]) - amount
	if bag[item] <= 0:
		bag.erase(item)
	chest[item] = int(chest.get(item, 0)) + amount
	return true


func add_found(item: String, amount: int) -> bool:
	var after := bag.duplicate(true)
	after[item] = int(after.get(item, 0)) + amount
	if used_slots(after) > slots:
		return false
	bag = after
	return true


func biggest_item() -> String:
	var best := ""
	for item in bag:
		if best == "" or int(bag[item]) > int(bag[best]):
			best = item
	return best


func snapshot() -> Dictionary:
	return {"slots": slots, "bag": bag.duplicate(true), "chest": chest.duplicate(true),
		"tools": tools.duplicate(), "fuel": fuel.duplicate(true)}
