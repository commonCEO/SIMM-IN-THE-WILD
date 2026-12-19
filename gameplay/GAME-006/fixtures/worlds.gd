## Worlds for the GAME-006 demo and tests. Each preset is a prepared state,
## declared as such: it is not a save from a played 0.6 game.
extends RefCounted

const Combat := preload("res://combat_rules.gd")
const Region := preload("res://region_rules.gd")
const Arena := preload("res://fixtures/arena.gd")

const CAMP := {"x": 992.0, "y": 992.0}   # where 0.6 puts Simm after a defeat (BASE + 64 px down)
const TOOLS_SET := ["hand", "axe", "pickaxe", "torch"]

## The seven demo starts (keys F1 to F4, F6, F7, F8). Only F6 and F8 turn an
## opt-in switch on: F6 the family placeholders, F8 the pearl kept in the boat.
const PRESETS := [
	{"name": "Karjon's bones from camp", "player": [992, 992], "tool": "axe", "time": 60},
	{"name": "At the first skeleton with one heart", "player": [1440, 430], "tool": "axe", "time": 60, "health": 1},
	{"name": "Back at Karjon with four bones", "player": [1252, 846], "tool": "axe", "time": 60,
		"inventory": {"bone": 4, "ironOre": 2}},
	{"name": "In the boat beside the whale", "player": [5648, 2048], "tool": "hand", "time": 60, "boat": true},
	{"name": "OPT-IN family placeholders near the volcano", "player": [4240, 3480], "tool": "axe", "time": 60,
		"opt_in": true},
	{"name": "A rainbow day at camp (day 10, 89 s)", "player": [992, 992], "tool": "axe", "time": 89, "day": 10},
	{"name": "OPT-IN pearl kept in the boat, full bag beside the whale", "player": [5648, 2048], "tool": "hand",
		"time": 60, "boat": true, "fill": 20, "pearl_recovery": true},
]


static func item_data() -> Dictionary:
	var f := FileAccess.open("res://fixtures/browser_region.json", FileAccess.READ)
	var d = JSON.parse_string(f.get_as_text()) if f != null else null
	if d is Dictionary:
		return {"names": d.names, "ids": d.item_ids}
	return {"names": {}, "ids": []}


## A started world from a setup like the presets above. Keys: player, tool,
## tools, time, day, health, inventory, npcQuests, fill (filler stacks of 20),
## boat (Simm in the boat at tile (175, 64), with its building record), opt_in,
## pearl_recovery, animals ("placed", "none" or an Array of records).
static func make_world(s: Dictionary) -> Dictionary:
	var items := item_data()
	var st := Combat.fresh_state(items.ids)
	var w := Combat.new_world(st, Arena.new(), items.names, items.ids)
	Region.add_region_fields(w)
	st.player = {"x": float(s.player[0]), "y": float(s.player[1]), "face": 1, "walk": 0}
	st.meteorArrived = true
	st.caveDiscovered = true
	st.tools = s.get("tools", TOOLS_SET).duplicate()
	st.gathered.wood = 5
	st.time = s.get("time", 60)
	st.day = s.get("day", 1)
	if s.has("health"):
		st.health = s.health
	for k in s.get("inventory", {}):
		st.inventory[k] = int(s.inventory[k])
	var fillers := ["stone", "meat", "fur", "fang", "cloth", "sand", "gold", "banana", "salve", "roast", "stew",
		"copperOre", "slab", "glass", "trollMoss", "magicFlower", "fiber", "water", "healPotion", "speedPotion"]
	for i in int(s.get("fill", 0)):
		st.inventory[fillers[i]] = 20
	for id in s.get("npcQuests", []):
		st.npcQuests[id] = true
	if s.get("boat", false):
		st.boatId = "boat:175:64"
		st.buildings.append({"type": "boat", "x": 175, "y": 64})
	var animals = s.get("animals", "placed")
	if animals is String and animals == "placed":
		for a in Region.placed_creatures().slice(0, 5):
			w.animals.append(a)
	elif animals is Array:
		for a in animals:
			w.animals.append(a.duplicate(true))
	w.tool = Combat.TOOLS.find(s.get("tool", "axe"))
	Region.apply_family_placeholders(w, s.get("opt_in", false))
	Region.set_pearl_recovery(w, s.get("pearl_recovery", false))
	Combat.start(w)
	w.log.clear()
	return w


static func preset(i: int) -> Dictionary:
	return make_world(PRESETS[i])
