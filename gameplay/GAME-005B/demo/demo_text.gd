extends RefCounted
## DEMO ONLY. English beside the browser's Estonian toasts, the preset names and the help
## lines. The toasts and menu text themselves come from production_rules.gd, not from here.

const Rules := preload("res://production_rules.gd")

const TOAST_EN := {
	Rules.MSG_BAG_FULL: "Your bag is full. Make room or use a storage chest.",
	Rules.MSG_NO_FUEL: "Add fuel to the station.",
	Rules.MSG_GOOD_MORNING: "GOOD MORNING!",
	Rules.MSG_MORNING: "A new morning. Everything you carry is still there.",
	Rules.MSG_DAWN: "A new day begins! You survived the night.",
	Rules.MSG_NIGHT: "Night has come. A campfire, a torch and home protect you.",
	Rules.MSG_WELCOME_BACK: "Welcome back, Simm!",
}

const ITEM_EN := {
	"wood": "wood", "stone": "stone", "meat": "game meat", "potato": "potato", "carrot": "carrot", "herbs": "herbs",
	"water": "drinking water", "fish": "fish", "berries": "berries", "magicFlower": "magic flower", "roast": "roast",
	"bakedPotato": "baked potato", "stew": "forest stew", "cookedFish": "cooked fish", "ironOre": "iron ore",
	"iron": "iron bar", "copperOre": "copper ore", "copper": "copper bar", "slab": "stone slab", "sand": "sand",
	"glass": "glass",
}

const PRESETS := [
	["Camp garden", "An empty bed, a cold fire, a cold furnace and a chest. Wood, meat, potato, fish, iron ore and stone in the bag."],
	["Ripe potato", "A potato planted 250 s of world time ago: ripe. Harvest it, or plant again."],
	["Full bag at the fire", "19 stacks of stone and 20 meat, the fire at 50 s: the roast does not fit."],
	["Furnace with skills", "Craft 3, smelter and mason. 3 s of fuel, 4 iron ore, 4 stone, 2 sand, 1 wood."],
	["Room fire", "A fire inside the test room and one outside. Only the outside one burns."],
	["Camp rest by day", "Day 1 at 100 s by the camp rest spot, a carrot growing, a far fire at 200 s."],
	["Fire at 3 s", "3 meat and 1 wood: the first roast takes the fire from 3 s to 0."],
]

const HELP := [
	"BROWSER 0.6 KEYS: WASD / arrows move \u00b7 E act (bed, fire, furnace, camp rest) \u00b7 in a menu: arrows / WASD focus, Enter / Space choose, PageUp / PageDown category, Esc close",
	"BROWSER 0.6 PAD: left stick move \u00b7 A act \u00b7 in a menu: D-pad / stick focus, A choose, LT / RT category, B or Menu close",
	"DEMO ONLY: F1 to F4, F6 to F8 presets \u00b7 F5 save to memory \u00b7 F9 load from memory \u00b7 F10 hearts to 0 \u00b7 F11 +2 wood and meat \u00b7 F12 play 60 s",
]


## English for a browser toast, for the demo panel only.
static func toast_english(text: String) -> String:
	if TOAST_EN.has(text):
		return TOAST_EN[text]
	if text.begins_with(Rules.MSG_MISSING):
		var parts := []
		for part in text.substr(Rules.MSG_MISSING.length()).split(", "):
			var bits := part.split(" ", true, 1)
			var id := _item_for(bits[1] if bits.size() > 1 else "")
			parts.append("%s %s" % [bits[0], ITEM_EN.get(id, bits[1] if bits.size() > 1 else "")])
		return "Missing: " + ", ".join(parts)
	for r in Rules.RECIPES:
		if text == Rules.MSG_DONE % r.name:
			return "%s is ready!" % ITEM_EN.get(r.id, r.id).capitalize()
	return ""


static func _item_for(name: String) -> String:
	for k in Rules.NAMES:
		if Rules.NAMES[k] == name:
			return k
	return ""
