extends RefCounted
## DEMO ONLY. English beside the browser's Estonian toasts, the preset names and the help
## lines. The toasts and menu text themselves come from house_rules.gd, not from here.

const Rules := preload("res://house_rules.gd")

const TOAST_EN := {
	Rules.MSG_PICK: "Choose a building part.",
	Rules.MSG_CAVE: "You cannot build in the cave.",
	Rules.MSG_FAR: "Too far, move closer.",
	Rules.MSG_ROOM_AREA: "Outside the room's building area.",
	Rules.MSG_OUTDOOR_ONLY: "This part only fits outdoors.",
	Rules.MSG_EDGE: "Outside the building area.",
	Rules.MSG_PLOT: "Keep the house plot and the space in front of the door free.",
	Rules.MSG_HOUSE_THERE: "A finished house is in the way.",
	Rules.MSG_BOAT_SEA: "The boat needs sea water.",
	Rules.MSG_WATER: "There is water here.",
	Rules.MSG_PATH: "Keep the path free.",
	Rules.MSG_TREE: "Remove the tree, stump or stone first.",
	Rules.MSG_TAKEN: "This tile is already taken.",
	Rules.MSG_FLOOR_FIRST: "Lay a floor first.",
	Rules.MSG_ON_SIMM: "Simm is in the way, step aside.",
	Rules.MSG_BEACON: "The star beacon shines!",
	Rules.MSG_WALL_V: "Wall: vertical",
	Rules.MSG_WALL_H: "Wall: horizontal",
	Rules.MSG_BUILD_HELP: "Right stick / D-pad choose the tile. A places. B ends.",
	Rules.MSG_FULLY: "Your home is fully upgraded.",
	Rules.MSG_PLOT_TAKEN: "Something is built on the house plot. Clear it before ordering.",
	Rules.MSG_TO_BRONKINGS: "Take the materials to Bronkings in the camp.",
	Rules.MSG_ORDERED: "Bronkings started work. Ready in three days.",
	Rules.MSG_HOUSE_DONE: "Your house is ready! The door waits south-west of the camp.",
	Rules.MSG_WELCOME_HOME: "Your home. Rest in the bed or furnish the room.",
	Rules.MSG_NEED_CEILINGS: "To go up, fill the 8 by 6 building area with ceilings.",
	Rules.MSG_OWNED: "Already owned",
	Rules.MSG_NEED_BENCH: "You need the crafting bench.",
	Rules.MSG_BASE_TOOL: "Craft the basic tool first.",
	Rules.MSG_SHORE: "Go to the shore of a lake or the sea for water.",
	Rules.MSG_NO_FUEL: "Add fuel to the station.",
	Rules.MSG_BAG_FULL: "Your bag is full. Make room or use a storage chest.",
	Rules.MSG_DOOR_OPEN: "Door open.",
	Rules.MSG_DOOR_CLOSED: "Door closed.",
	Rules.MSG_CAVE_TOOLS: "You need a pickaxe and a torch for the cave.",
	Rules.MSG_GOOD_MORNING: "GOOD MORNING!",
	Rules.MSG_MORNING: "A new morning. Everything you carry is still there.",
	Rules.MSG_DAWN: "A new day begins! You survived the night.",
	Rules.MSG_NIGHT: "Night has come. A campfire, a torch and home protect you.",
	Rules.MSG_WELCOME_BACK: "Welcome back, Simm!",
}

const ITEM_EN := {
	"bone": "bone", "cloth": "cloth", "fang": "fang", "fur": "fur", "frostShard": "frost shard", "trollMoss": "troll moss",
	"gold": "gold", "banana": "banana", "salve": "salve", "wood": "wood", "stone": "stone", "berries": "berries",
	"crystal": "crystal", "star": "star metal", "herbs": "herbs", "meat": "game meat", "roast": "roast", "stew": "forest stew",
	"ironOre": "iron ore", "copperOre": "copper ore", "iron": "iron bar", "copper": "copper bar", "slab": "stone slab",
	"fish": "fish", "cookedFish": "cooked fish", "carrot": "carrot", "potato": "potato", "magicFlower": "magic flower",
	"healPotion": "healing potion", "speedPotion": "speed potion", "peacePotion": "animal friend potion",
	"water": "drinking water", "pearl": "sea pearl", "fiber": "plant fibre", "sand": "sand", "glass": "glass",
	"bakedPotato": "baked potato",
}

const PRESETS := [
	["Camp bench", "At the crafting bench with wood, stone, fibre and herbs: tools, water and the bag."],
	["At Bronkings", "Next to Bronkings with 25 wood, 15 stone and 6 fibre: order the first house."],
	["Order due tonight", "Day 3 at 355 s, the house due on day 4. Wait 5 s or rest at the camp."],
	["Home level 3", "At the door of the finished Tahekodu. Enter, climb two floors, come back."],
	["Building outdoors", "East of the camp with wood, stone and fibre for a fire, a chest, a bed and a table."],
	["Inside the home", "In the level 1 home with wood, fibre, copper, iron and glass for furniture and lamps."],
	["Gear at the bench", "At the bench with iron, copper, fangs, fur and fibre: gear and the charm."],
]

const HELP := [
	"BROWSER 0.6 KEYS: WASD / arrows move \u00b7 E act or place \u00b7 B build menu \u00b7 Q / Space rotate (walls and doors only) \u00b7 Esc ends build mode \u00b7 in a menu: arrows / WASD focus, Enter / Space choose, PageUp / PageDown category, Esc close",
	"BROWSER 0.6 PAD: left stick move \u00b7 A act \u00b7 Y build menu \u00b7 in build mode: D-pad / right stick move the tile, A or RT place, X rotate, B end \u00b7 in a menu: D-pad / stick focus, A choose, LT / RT category, B close",
	"DEMO ONLY: F1 to F4, F6 to F8 presets \u00b7 F5 save to memory \u00b7 F9 load from memory \u00b7 F10 hearts to 0 \u00b7 F11 the craft tab \u00b7 F12 play 60 s",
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
	if text.begins_with(Rules.MSG_ORDER_READY_DAY + " "):
		return "The house is ready on day " + text.substr(Rules.MSG_ORDER_READY_DAY.length() + 1)
	if text.begins_with(Rules.MSG_FLOOR_N):
		return "FLOOR " + text.substr(Rules.MSG_FLOOR_N.length())
	if text.ends_with(Rules.MSG_PLACED):
		return "%s placed. Choose the next tile." % text.substr(0, text.length() - Rules.MSG_PLACED.length())
	if text.ends_with(Rules.MSG_DONE):
		return "%s is ready!" % text.substr(0, text.length() - Rules.MSG_DONE.length())
	return ""


static func _item_for(name: String) -> String:
	for k in Rules.NAMES:
		if Rules.NAMES[k] == name:
			return k
	return ""
