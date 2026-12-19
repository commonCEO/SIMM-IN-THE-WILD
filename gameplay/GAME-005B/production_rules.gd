## GAME-005B: browser 0.6 production and farming as portable Godot 4 GDScript.
##
## The garden bed (plant, grow, harvest), the fire and the furnace (wood as
## fuel, cooking and smelting, materials from the bag and nearby chests), the
## menus that drive them with keyboard and controller, and what the clock does
## to crops and fuel: active play, an open menu, resting until morning, the
## dawn, a defeat and a save and reload.
##
## Static functions over one in-memory world Dictionary `w`: the saved `state`
## (src/model.js freshState, only the fields this slice reads or writes), plus
## what the browser keeps in module scope for it (src/game.js:44-53): the pause
## flag, the defeat overlay, the held keys, the pad's previous buttons, the open
## menu, its focus and remembered selections, the aim and the autosave timer.
##
## Each function copies one browser function; the line it copies is named above
## it. Numbers, order of checks and frame order follow 0.6 exactly, including
## the behaviour the README lists as browser findings. Nothing here reads
## files, the scene tree or the clock: the caller passes dt, the pad state and
## the time in milliseconds.
##
## Not in this slice (other GAME items own them): animals, zombies, bats and
## combat (GAME-004D), Nups (GAME-004E), hunger, thirst, heat, eating and bag
## items (GAME-005), the crafting bench and recipe readiness (GAME-001), house
## orders, building and furniture (the next slice). The target choice keeps
## only what this slice needs; GAME-004B has the full one.
##
## Events go to w.log as strings: "save", "sound:<id>", "notify:<text>",
## "jump", "alien", "changeTab", "openMain", "unmodeled:<what>".
extends RefCounted

const TILE := 32
const BASE := Vector2(31 * 32, 29 * 32)            # game.js:27
const DEFEAT_RETURN := Vector2(31 * 32, 29 * 32 + 64)  # game.js:472
const CAMP_REST := Vector2(31 * 32 - 55, 29 * 32 + 6)  # game.js:373
const CAMP_REST_REACH := 35.0                      # game.js:373
const GARDEN_REACH := 42.0                         # game.js:369
const STATION_REACH := 48.0                        # game.js:374 and nearStation game.js:219
const ROOM_REACH := 45.0                           # game.js:621
const ROOM_EXIT := Vector2(6 * 32, 8 * 32)         # game.js:622
const ROOM_EXIT_REACH := 50.0                      # game.js:622
const CHEST_RADIUS := 120.0                        # model.js:129 nearbyChests
const STACK_SIZE := 20                             # model.js:3
const FUEL_PER_WOOD := 120.0                       # game.js:277
const COOK_FUEL := 5.0                             # game.js:267
const COOK_XP := 8                                 # game.js:269
const HARVEST_XP := 10                             # model.js:146
const DAWN_XP := 20                                # game.js:508
const AUTOSAVE_AFTER := 10.0                       # game.js:522
const DAY_LENGTH := 360.0                          # model.js:82
const NIGHT_START := 300.0                         # game.js:508
const DEFEAT_RESTORE_AT := 1.0                     # game.js:472
const DEFEAT_END_AT := 2.7                         # game.js:472
const WALK_SPEED := 105.0                          # game.js:498
const PAD_DEADZONE := 0.18                         # game.js:574
const MENU_STICK := 0.40                           # game.js:556
const MENU_REPEAT_FIRST := 260.0                   # game.js:558
const MENU_REPEAT_NEXT := 85.0                     # game.js:559
const WORLD_W := 192                               # model.js:1
const WORLD_H := 144                               # model.js:1
const ROOM := {"x0": 64, "y0": 64, "x1": 320, "y1": 256}  # the 10 by 7 tile test room, as in GAME-005

## model.js:143, in this order (the garden menu lists them in this order).
const CROPS := {
	"carrot": {"name": "Porgand", "duration": 180, "yield": 3},
	"potato": {"name": "Kartul", "duration": 240, "yield": 4},
	"berries": {"name": "Marjad", "duration": 210, "yield": 3},
	"herbs": {"name": "Ravimtaimed", "duration": 180, "yield": 3},
	"magicFlower": {"name": "V\u00f5lulilled", "duration": 300, "yield": 2},
}
## model.js:27-34, the cook and smelt recipes in source order. None is in
## basicRecipeOrder (game.js:223), so the menu keeps this order.
const RECIPES := [
	{"id": "roast", "name": "K\u00fcpsetatud liha", "cost": {"meat": 1}, "cook": true},
	{"id": "bakedPotato", "name": "K\u00fcpsekartul", "cost": {"potato": 1}, "cook": true},
	{"id": "stew", "name": "Metsahautis", "cost": {"meat": 1, "carrot": 1, "potato": 1, "herbs": 1, "water": 1}, "cook": true},
	{"id": "cookedFish", "name": "K\u00fcpsetatud kala", "cost": {"fish": 1}, "cook": true},
	{"id": "iron", "name": "Rauakang", "cost": {"ironOre": 2}, "smelt": true},
	{"id": "copper", "name": "Vasekang", "cost": {"copperOre": 2}, "smelt": true},
	{"id": "slab", "name": "Kiviplaat", "cost": {"stone": 2}, "smelt": true},
	{"id": "glass", "name": "Klaas", "cost": {"sand": 2}, "smelt": true},
]
## model.js names for the items this slice touches.
const NAMES := {"wood": "Puit", "stone": "Kivi", "meat": "Metsloomaliha", "potato": "Kartul", "carrot": "Porgand",
	"herbs": "Maitsetaim", "water": "Joogivesi", "fish": "Kala", "berries": "Marjad", "magicFlower": "V\u00f5lulill",
	"roast": "K\u00fcpseliha", "bakedPotato": "K\u00fcpsekartul", "stew": "Metsahautis", "cookedFish": "K\u00fcpsetatud kala",
	"ironOre": "Rauamaak", "iron": "Rauakang", "copperOre": "Vasemaak", "copper": "Vasekang", "slab": "Kiviplaat",
	"sand": "Liiv", "glass": "Klaas"}
const ITEMS := ["wood", "stone", "meat", "potato", "carrot", "herbs", "water", "fish", "berries", "magicFlower", "roast",
	"bakedPotato", "stew", "cookedFish", "ironOre", "iron", "copperOre", "copper", "slab", "sand", "glass"]
const FILTERS := ["all", "tools", "supplies"]     # game.js:227 for fire and furnace

const MSG_BAG_FULL := "Seljakott on t\u00e4is. Tee ruumi v\u00f5i kasuta hoiukasti."    # game.js:267, :601
const MSG_NO_FUEL := "Lisa jaama k\u00fctust."                                      # game.js:253
const MSG_MISSING := "Puudu: "                                                 # game.js:254
const MSG_DONE := "%s valmis!"                                                 # game.js:269
const MSG_GOOD_MORNING := "HEA HOMMIK!"                                        # game.js:808
const MSG_MORNING := "Uus hommik. K\u00f5ik asjad on alles."                        # game.js:472
const MSG_DAWN := "Algab uus p\u00e4ev! Elasid \u00f6\u00f6 \u00fcle."                             # game.js:508
const MSG_NIGHT := "\u00d6\u00f6 saabus. L\u00f5ke, t\u00f5rvik ja kodu kaitsevad sind."           # game.js:508
const MSG_WELCOME_BACK := "Tere tagasi, Simm!"                                 # game.js:125
const TXT_PLANT_NOTE := "Vali taim. Seemned on peenraga kaasas ja kastmist pole vaja."  # game.js:602
const TXT_GROW_NOTE := "Kasv j\u00e4tkub m\u00e4ngu ajal. Sulge men\u00fc\u00fc ja tule hiljem tagasi."    # game.js:601
const TXT_HARVEST := "Korista saak"                                            # game.js:601
const TXT_CROP_BUTTON := "%s \u00b7 %d s \u00b7 saak %d"                                 # game.js:602
const TXT_STAGE_RIPE := "Saagik\u00fcps"                                            # game.js:580
const TXT_STAGE_LATE := "Valmimas"
const TXT_STAGE_MID := "Kasvab"
const TXT_STAGE_EARLY := "V\u00f5rsed"
const TXT_TIME_LEFT := " \u00b7 Saagini ~%d min"
const TXT_FUEL_BUTTON := "Lisa 1 puit \u00b7 K\u00fctust: %d s"                          # game.js:277
const TXT_LOCATION := "K\u00fctus ja toiduvalmistamine"                             # game.js:275
const TXT_EMPTY_FILTER := "Selles kategoorias pole retsepte."                  # game.js:279
const TXT_DESCRIPTION := "Valmista see laagri meisterdamislaual."               # game.js:264, the default
const TXT_READY := "Valmis meisterdamiseks"                                    # game.js:259
const TXT_OWNED := "Juba olemas"                                               # game.js:278
const TXT_SEE := "Vaata tingimusi"
const TXT_MAKE := "A \u00b7 Valmista"
const TXT_IN_BAG := "Kotis"                                                    # game.js:259
const TXT_IN_CHEST := "Kastis"
const MENU_TEXT := {                                                           # game.js:287-288
	"garden": ["KASVAB ILMA KASTMATA", "Sinu kastpeenar"],
	"fire": ["L\u00d5KKE \u00c4\u00c4RES", "Soe tuli, hea toit"],
	"furnace": ["MAAGIST METALLIKS", "Sulatusahi"],
}
const HINT_WORKBENCH := "Kang / ristnupud \u00b7 Vali   A \u00b7 Valmista v\u00f5i ehita   LT/RT \u00b7 Kategooria   LB/RB \u00b7 Vaheleht   B \u00b7 Tagasi"  # game.js:338
const HINT_OTHER := "Vasak kang / ristnupud: vali \u00b7 A: kinnita \u00b7 B: tagasi"    # game.js:338


# ---------- state ----------

## model.js:8 freshState, only the fields this slice uses.
static func fresh_state(item_ids: Array = ITEMS) -> Dictionary:
	var inventory := {}
	for id in item_ids:
		inventory[id] = 0
	return {"inventory": inventory, "bagSlots": 20, "skills": {"combat": 0, "craft": 0, "gather": 0, "star": 0},
		"buildings": [], "roomItems": [], "interior": null, "level": 1, "xp": 0, "points": 0, "health": 5,
		"hunger": 100.0, "thirst": 100.0, "day": 1, "time": 0.0, "worldAge": 0.0, "nightsSurvived": 0, "harvested": 0,
		"player": {"x": BASE.x, "y": BASE.y + 64.0, "face": 1, "walk": 0.0}, "inCave": false}


static func new_world(st: Dictionary) -> Dictionary:
	return {"state": st, "started": false, "paused": false, "death": null, "keys": {}, "pad_previous": {},
		"aim": {"x": 1.0, "y": 0.0}, "action_cooldown": 0.0, "autosave": 0.0, "elapsed": 0.0, "log": [],
		"menu_kind": null, "modal_open": false, "content": [], "cache": [], "index": 0, "active": null,
		"selections": {}, "filters": {"fire": "all", "furnace": "all"}, "detail": null, "garden_open": null,
		"menu_direction": null, "menu_repeat_at": 0.0, "stored": null, "save_found": false, "input_mode": "mouse"}


static func _log(w: Dictionary, line: String) -> void:
	w.log.append(line)


static func _notify(w: Dictionary, text: String) -> void:
	_log(w, "notify:" + text)


static func _skill(st: Dictionary, id: String) -> int:
	return int(st.skills.get(id, 0))


static func is_outside(st: Dictionary) -> bool:
	return not st.get("inCave", false) and st.get("interior", null) == null


## model.js:128 sceneBuildings with sameScene (model.js:127).
static func scene_buildings(st: Dictionary) -> Array:
	if st.get("interior", null) == null:
		return st.buildings
	var out := []
	for b in st.roomItems:
		if b.get("room", null) == st.interior.id and int(b.get("level", 0)) == int(st.interior.get("level", 0)):
			out.append(b)
	return out


static func _centre(b: Dictionary) -> Vector2:
	return Vector2((float(b.x) + 0.5) * TILE, (float(b.y) + 0.5) * TILE)


static func _player(st: Dictionary) -> Vector2:
	return Vector2(st.player.x, st.player.y)


static func dist(a: Vector2, b: Vector2) -> float:
	return sqrt((a.x - b.x) * (a.x - b.x) + (a.y - b.y) * (a.y - b.y))


# ---------- bag, chests, XP ----------

## model.js:78 gainXP
static func gain_xp(st: Dictionary, n: int) -> void:
	st.xp = int(st.xp) + n
	while int(st.xp) >= int(st.level) * 35:
		st.xp = int(st.xp) - int(st.level) * 35
		st.level = int(st.level) + 1
		st.points = int(st.points) + 1


## model.js:83 usedSlots
static func used_slots(st: Dictionary) -> int:
	var n := 0
	for k in st.inventory:
		n += int(ceil(float(st.inventory[k]) / STACK_SIZE))
	return n


## model.js:84 addItem: all or nothing; refused when the bag would need more
## slots than it has.
static func add_item(st: Dictionary, id: String, amount: int) -> bool:
	if not st.inventory.has(id) or amount < 0:
		return false
	var old: int = int(st.inventory[id])
	st.inventory[id] = old + amount
	if used_slots(st) > int(st.get("bagSlots", 20)):
		st.inventory[id] = old
		return false
	return true


## model.js:129 nearbyChests: chests of the current scene within 120 px.
static func nearby_chests(st: Dictionary) -> Array:
	var out := []
	for b in scene_buildings(st):
		if b.type == "chest" and dist(_centre(b), _player(st)) <= CHEST_RADIUS:
			out.append(b)
	return out


## model.js:130 availableInventory: the bag plus nearby chests.
static func available_inventory(st: Dictionary) -> Dictionary:
	var inv: Dictionary = st.inventory.duplicate()
	for b in nearby_chests(st):
		var items: Dictionary = b.get("items", {})
		for k in items:
			inv[k] = int(inv.get(k, 0)) + int(items[k])
	return inv


## model.js:76 canPay
static func can_pay(inventory: Dictionary, cost: Dictionary) -> bool:
	for k in cost:
		if int(cost[k]) < 0 or int(inventory.get(k, 0)) < int(cost[k]):
			return false
	return true


## model.js:131 payNearby: the bag first, then each nearby chest in order.
static func pay_nearby(st: Dictionary, cost: Dictionary) -> bool:
	if not can_pay(available_inventory(st), cost):
		return false
	for k in cost:
		var left: int = int(cost[k])
		var own: int = mini(left, int(st.inventory.get(k, 0)))
		st.inventory[k] = int(st.inventory.get(k, 0)) - own
		left -= own
		for b in nearby_chests(st):
			var have: int = int(b.get("items", {}).get(k, 0))
			var n := mini(left, have)
			if n != 0:
				b.items[k] = have - n
				left -= n
	return true


## game.js:217 costFor: the craft skill takes 10% per rank, at least 1 each.
static func cost_for(st: Dictionary, r: Dictionary) -> Dictionary:
	var out := {}
	for k in r.cost:
		out[k] = maxi(1, int(ceil(float(r.cost[k]) * (1.0 - 0.1 * _skill(st, "craft")))))
	return out


## model.js:137 craftItem: pays from the bag and chests, adds the output, and
## puts every item back if the output does not fit.
static func craft_item(st: Dictionary, r: Dictionary, cost: Dictionary) -> bool:
	if not (r.get("cook", false) or r.get("smelt", false)) or not can_pay(available_inventory(st), cost):
		return false
	var inventory: Dictionary = st.inventory.duplicate()
	var chests := nearby_chests(st)
	var backups := []
	for c in chests:
		backups.append(c.get("items", {}).duplicate())
	pay_nearby(st, cost)
	var amount: int = int(r.get("quantity", 1)) * (2 if r.id == "slab" and _skill(st, "mason") > 0 else 1)
	if add_item(st, r.get("output", r.id), amount):
		return true
	st.inventory = inventory
	for i in chests.size():
		chests[i].items = backups[i]
	return false


# ---------- garden ----------

## model.js:144 plantCrop
static func plant_crop(st: Dictionary, bed: Dictionary, crop: String) -> bool:
	if bed.get("crop", null) != null or not CROPS.has(crop):
		return false
	bed.crop = crop
	bed.planted = float(st.worldAge)
	return true


## model.js:145 cropProgress: crops grow on worldAge, not on the clock.
static func crop_progress(st: Dictionary, bed: Dictionary) -> float:
	if bed.get("crop", null) == null:
		return 0.0
	return minf(1.0, maxf(0.0, (float(st.worldAge) - float(bed.planted)) / float(CROPS[bed.crop].duration)))


## model.js:146 harvestCrop: refused before ripe and refused whole when the
## yield needs a slot the bag does not have.
static func harvest_crop(st: Dictionary, bed: Dictionary) -> bool:
	if crop_progress(st, bed) < 1.0:
		return false
	if not add_item(st, bed.crop, int(CROPS[bed.crop].yield)):
		return false
	bed.crop = null
	st.harvested = int(st.harvested) + 1
	gain_xp(st, HARVEST_XP)
	return true


## game.js:580 gardenDescription
static func garden_description(st: Dictionary, bed: Dictionary) -> String:
	var crop: Dictionary = CROPS[bed.crop]
	var progress := crop_progress(st, bed)
	var left := ceilf(maxf(0.0, float(crop.duration) - (float(st.worldAge) - float(bed.planted))))
	var stage := TXT_STAGE_RIPE if progress >= 1.0 else TXT_STAGE_LATE if progress >= 0.66 else TXT_STAGE_MID if progress >= 0.33 else TXT_STAGE_EARLY
	var text := "%s \u00b7 %s \u00b7 %d%%" % [crop.name, stage, int(floor(progress * 100.0))]
	if left != 0.0:
		text += TXT_TIME_LEFT % int(ceil(left / 60.0))
	return text


## game.js:772: the world label over a ripe bed.
static func ripe_label(st: Dictionary, bed: Dictionary) -> bool:
	return bed.get("crop", null) != null and crop_progress(st, bed) >= 1.0


# ---------- fire and furnace ----------

## game.js:219 nearStation: the first station of that type in scene order
## within 48 px, never in a cave.
static func near_station(st: Dictionary, kind: String):
	if st.get("inCave", false):
		return null
	for b in scene_buildings(st):
		if b.type == kind and dist(_player(st), _centre(b)) < STATION_REACH:
			return b
	return null


static func _fuel(b) -> float:
	return 0.0 if b == null else float(b.get("fuel", 0.0))


## game.js:427 missingMaterials
static func missing_materials(st: Dictionary, cost: Dictionary) -> String:
	var inv := available_inventory(st)
	var parts := []
	for k in cost:
		if int(inv.get(k, 0)) < int(cost[k]):
			parts.append("%d %s" % [int(cost[k]) - int(inv.get(k, 0)), NAMES.get(k, k)])
	return ", ".join(parts)


## game.js:247 recipeBlock for the fire and furnace menus. Cook and smelt
## recipes are never owned and need no bench, gear or shore, so the checks
## left are the fuel and then the materials.
static func recipe_block(st: Dictionary, r: Dictionary, kind: String) -> String:
	if not (_fuel(near_station(st, kind)) > 0.0):
		return MSG_NO_FUEL
	var missing := missing_materials(st, cost_for(st, r))
	return MSG_MISSING + missing if missing != "" else ""


static func recipe(id: String) -> Dictionary:
	for r in RECIPES:
		if r.id == id:
			return r
	return {}


## game.js:265-270 activateRecipe for a cook or smelt recipe.
static func activate_recipe(w: Dictionary, r: Dictionary, kind: String) -> void:
	var st: Dictionary = w.state
	var reason := recipe_block(st, r, kind)
	if reason != "":
		_notify(w, reason)
		return
	if not craft_item(st, r, cost_for(st, r)):
		_notify(w, MSG_BAG_FULL)
		return
	var station = near_station(st, kind)
	station.fuel = maxf(0.0, float(station.fuel) - COOK_FUEL)
	gain_xp(st, COOK_XP)
	_log(w, "sound:craft")
	save(w)
	open_menu(w, kind)
	_notify(w, MSG_DONE % r.name)


## game.js:277 the fuel button: one wood from the bag or a nearby chest adds
## 120 s, 240 s with the smelter skill.
static func add_fuel(w: Dictionary, kind: String) -> void:
	var st: Dictionary = w.state
	var station = near_station(st, kind)
	if station != null and pay_nearby(st, {"wood": 1}):
		station.fuel = _fuel(station) + FUEL_PER_WOOD * (2 if _skill(st, "smelter") > 0 else 1)
		save(w)
		open_menu(w, kind)


## game.js:518: only stations in state.buildings burn, so a fire or furnace
## inside a room (state.roomItems) keeps its fuel.
static func burn_fuel(st: Dictionary, dt: float) -> void:
	for b in st.buildings:
		if b.type == "fire" or b.type == "furnace":
			b.fuel = maxf(0.0, _fuel(b) - dt)


# ---------- clock, rest, defeat, save ----------

## model.js:82 advanceTime (drops are not in this slice).
static func advance_time(st: Dictionary, dt: float) -> void:
	st.worldAge = float(st.worldAge) + dt
	st.time = float(st.time) + dt
	while float(st.time) >= DAY_LENGTH:
		st.time = float(st.time) - DAY_LENGTH
		st.day = int(st.day) + 1
	st.hunger = maxf(0.0, float(st.hunger) - dt * 0.045)


## model.js:79 maxHealth. The charm gear (+1) belongs to GAME-005 and is not
## carried here.
static func max_health(st: Dictionary) -> int:
	return 5 + _skill(st, "combat") + (3 if _skill(st, "guardian") > 0 else 0)


## game.js:808 sleepUntilMorning: worldAge jumps to the morning, so crops grow
## by the skipped time; fuel is not burned for it.
static func rest_until_morning(w: Dictionary) -> void:
	var st: Dictionary = w.state
	st.worldAge = float(st.worldAge) + DAY_LENGTH - float(st.time)
	st.day = int(st.day) + 1
	st.time = 0.0
	st.nightsSurvived = int(st.nightsSurvived) + 1
	st.health = max_health(st)
	st.hunger = maxf(25.0, float(st.hunger))
	st.thirst = maxf(50.0, float(st.thirst))
	save(w)
	_notify(w, MSG_GOOD_MORNING)


## game.js:471 beginDeath
static func begin_death(w: Dictionary) -> void:
	w.death = {"time": 0.0, "restored": false}
	w.state.player.walk = 0.0
	w.keys = {}


## game.js:472 updateDeath: at 1 s Simm is back at camp on a new day with the
## clock at 0, but worldAge does not move, so crops and fuel lose nothing and
## gain nothing.
static func update_death(w: Dictionary, dt: float) -> void:
	var st: Dictionary = w.state
	w.death.time = float(w.death.time) + dt
	if float(w.death.time) >= DEFEAT_RESTORE_AT and not w.death.restored:
		w.death.restored = true
		st.player.x = DEFEAT_RETURN.x
		st.player.y = DEFEAT_RETURN.y
		st.inCave = false
		st.interior = null
		st.health = max_health(st)
		st.hunger = 100.0
		st.thirst = 100.0
		st.day = int(st.day) + 1
		st.time = 0.0
		save(w)
	if float(w.death.time) >= DEFEAT_END_AT:
		w.death = null
		_notify(w, MSG_MORNING)


## game.js:124 save: the whole state, beds, crops, fuel and worldAge included.
static func save(w: Dictionary) -> void:
	w.stored = JSON.stringify(w.state, "", false, true)
	_log(w, "save")


## game.js:535 the window blur handler.
static func blur(w: Dictionary) -> void:
	w.keys = {}
	save(w)


## The page reload: game.js:31-43 load the last save over a fresh state, then
## start() (game.js:125). Nothing counts the time between the save and the load.
static func reload_page(w: Dictionary) -> void:
	var saved = JSON.parse_string(w.stored)
	var fresh := fresh_state(w.state.inventory.keys())
	var st := fresh.duplicate(true)
	for k in saved:
		st[k] = saved[k]
	var inventory: Dictionary = fresh.inventory.duplicate()
	for k in saved.inventory:
		inventory[k] = int(saved.inventory[k])
	st.inventory = inventory
	var skills: Dictionary = fresh.skills.duplicate()
	for k in saved.skills:
		skills[k] = int(saved.skills[k])
	st.skills = skills
	for list in [st.buildings, st.roomItems]:
		for b in list:
			for k in ["x", "y", "level"]:
				if b.has(k):
					b[k] = int(b[k])
	for k in ["day", "level", "xp", "points", "nightsSurvived", "harvested", "bagSlots", "health"]:
		st[k] = int(st[k])
	w.state = st
	w.modal_open = false
	w.save_found = true
	w.started = false
	w.paused = false
	w.elapsed = 0.0
	w.keys = {}
	w.action_cooldown = 0.0
	w.autosave = 0.0
	w.pad_previous = {}
	w.menu_kind = null
	w.cache = []
	w.content = []
	w.index = 0
	w.aim = {"x": 1.0, "y": 0.0}
	w.death = null
	w.garden_open = null
	w.selections = {}
	start(w)


## game.js:125 start
static func start(w: Dictionary) -> void:
	w.started = true
	_notify(w, MSG_WELCOME_BACK if w.save_found else "unmodeled:first start")


# ---------- movement and the frame ----------

static func blocked(w: Dictionary, x: float, y: float) -> bool:
	if w.state.get("interior", null) != null:
		return x < ROOM.x0 or x > ROOM.x1 or y < ROOM.y0 or y > ROOM.y1
	return x < 60 or y < 70 or x > WORLD_W * TILE - 38 or y > WORLD_H * TILE - 60


static func _held(w: Dictionary, a: String, b: String) -> bool:
	return bool(w.keys.get(a, false)) or bool(w.keys.get(b, false))


## game.js:491-524 update, the parts this slice owns: the pause and defeat
## returns, walking, the clock with night and dawn, fuel and the autosave.
static func update(w: Dictionary, dt: float, pad: Dictionary) -> void:
	var st: Dictionary = w.state
	w.elapsed = float(w.elapsed) + dt
	if not w.started or w.paused:
		return
	if w.death != null:
		update_death(w, dt)
		return
	if int(st.health) <= 0:
		begin_death(w)
		return
	w.action_cooldown = maxf(0.0, float(w.action_cooldown) - dt)
	var p: Dictionary = st.player
	var dx: float = (1.0 if _held(w, "KeyD", "ArrowRight") else 0.0) - (1.0 if _held(w, "KeyA", "ArrowLeft") else 0.0) + float(pad.x)
	var dy: float = (1.0 if _held(w, "KeyS", "ArrowDown") else 0.0) - (1.0 if _held(w, "KeyW", "ArrowUp") else 0.0) + float(pad.y)
	var n := sqrt(dx * dx + dy * dy)
	if n > 0.0:
		if n > 1.0:
			dx /= n
			dy /= n
		var nx: float = float(p.x) + dx * WALK_SPEED * dt
		var ny: float = float(p.y) + dy * WALK_SPEED * dt
		var old_x: float = p.x
		var old_y: float = p.y
		if not blocked(w, nx, p.y):
			p.x = nx
		if not blocked(w, p.x, ny):
			p.y = ny
		if dist(Vector2(p.x, p.y), Vector2(old_x, old_y)) > 0.001:
			p.walk = float(p.walk) + dt * 10.0
		else:
			p.walk = 0.0
		if dx != 0.0:
			p.face = -1 if dx < 0.0 else 1
		var length := sqrt(dx * dx + dy * dy)
		w.aim = {"x": dx / length, "y": dy / length}
	else:
		p.walk = 0.0
	var was_night: bool = float(st.time) >= NIGHT_START
	advance_time(st, dt)
	if not was_night and float(st.time) >= NIGHT_START:
		_notify(w, MSG_NIGHT)
	if was_night and float(st.time) < NIGHT_START:
		st.nightsSurvived = int(st.nightsSurvived) + 1
		gain_xp(st, DAWN_XP)
		_notify(w, MSG_DAWN)
	burn_fuel(st, dt)
	w.autosave = float(w.autosave) + dt
	if float(w.autosave) > AUTOSAVE_AFTER:
		save(w)
		w.autosave = 0.0


## One browser frame (game.js:882): the pad is read every frame, the world
## only moves while no menu is open.
static func frame(w: Dictionary, dt: float, pad, now_ms: float) -> void:
	var move := read_pad(w, pad, now_ms)
	if not w.paused and w.started:
		update(w, dt, move)


# ---------- interaction ----------

## game.js:361-377 and :619-623 getTarget, cut to the targets of this slice:
## beds, fires and furnaces, the camp rest spot outdoors; fires, furnaces,
## beds and the exit in a room. game.js:354 chooseTarget scores d - dot*4.
static func get_target(w: Dictionary):
	var st: Dictionary = w.state
	var p := _player(st)
	var found := []
	if st.get("interior", null) != null:
		for b in scene_buildings(st):
			var d := dist(p, _centre(b))
			if d < ROOM_REACH and b.type in ["fire", "furnace", "bed"]:
				found.append({"kind": b.type, "pos": _centre(b), "d": d, "ref": b})
		var e := dist(p, ROOM_EXIT)
		if e < ROOM_EXIT_REACH:
			found.append({"kind": "houseExit", "pos": ROOM_EXIT, "d": e, "ref": null})
	elif not st.get("inCave", false):
		for b in st.buildings:
			if b.type == "garden" and dist(p, _centre(b)) < GARDEN_REACH:
				found.append({"kind": "garden", "pos": _centre(b), "d": dist(p, _centre(b)), "ref": b})
		var r := dist(p, CAMP_REST)
		if r < CAMP_REST_REACH:
			found.append({"kind": "campRest", "pos": CAMP_REST, "d": r, "ref": null})
		for b in st.buildings:
			if (b.type == "fire" or b.type == "furnace") and dist(p, _centre(b)) < STATION_REACH:
				found.append({"kind": b.type, "pos": _centre(b), "d": dist(p, _centre(b)), "ref": b})
	if found.is_empty():
		return null
	var best = null
	var best_score := INF
	for c in found:
		var n: float = c.d if c.d != 0.0 else 1.0
		var dot: float = ((c.pos.x - p.x) * float(w.aim.x) + (c.pos.y - p.y) * float(w.aim.y)) / n
		var score: float = c.d - dot * 4.0
		if score < best_score:
			best = c
			best_score = score
	return best


## game.js:379 interact and game.js:625 extraInteract for this slice's targets.
static func interact(w: Dictionary) -> void:
	if not w.started or w.paused or w.death != null or float(w.action_cooldown) > 0.0:
		return
	var t = get_target(w)
	if t == null:
		_log(w, "jump")
		return
	match t.kind:
		"campRest", "bed":
			rest_until_morning(w)
		"garden":
			w.garden_open = t.ref
			open_menu(w, "garden")
		"fire", "furnace":
			open_menu(w, t.kind)
		"houseExit":
			_log(w, "unmodeled:leave house")


# ---------- menus ----------

static func _item(key, id: String, text: String, disabled := false, nav := false, extra := {}) -> Dictionary:
	var it := {"type": "b", "key": key, "id": id, "text": text, "disabled": disabled, "nav": nav}
	it.merge(extra)
	return it


## game.js:600-602 the garden menu content, as items in page order.
static func garden_content(w: Dictionary) -> Array:
	var st: Dictionary = w.state
	var bed: Dictionary = w.garden_open
	var out := []
	if bed.get("crop", null) != null:
		var progress := crop_progress(st, bed)
		out.append({"type": "p", "cls": "build-note", "text": garden_description(st, bed)})
		out.append({"type": "progress", "value": progress})
		out.append(_item(null, "harvestButton", TXT_HARVEST, progress < 1.0, false, {"action": "harvest"}))
		if progress < 1.0:
			out.append({"type": "p", "cls": "build-note", "text": TXT_GROW_NOTE})
	else:
		out.append({"type": "p", "cls": "build-note", "text": TXT_PLANT_NOTE})
		for id in CROPS:
			var c: Dictionary = CROPS[id]
			out.append(_item(id, id, TXT_CROP_BUTTON % [c.name, c.duration, c.yield], false, false, {"action": "plant"}))
	return out


## game.js:272-281 renderWorkbench for the fire and furnace.
static func station_content(w: Dictionary, kind: String) -> Array:
	var st: Dictionary = w.state
	var filter: String = w.filters[kind]
	if not filter in FILTERS:
		filter = "all"
		w.filters[kind] = "all"
	var list := []
	for r in RECIPES:
		var fits: bool = r.get("cook", false) if kind == "fire" else r.get("smelt", false)
		# game.js:226 recipeGroup: cook and smelt recipes are "supplies".
		if fits and (filter == "all" or filter == "supplies"):
			list.append(r)
	var out := [{"type": "p", "cls": "recipe-location", "text": TXT_LOCATION}]
	if list.is_empty():
		# game.js:279 replaces the whole list, the fuel button with it.
		out.append({"type": "p", "cls": "", "text": TXT_EMPTY_FILTER})
		return out
	var station = near_station(st, kind)
	out.append(_item("fuel", "fuelButton", TXT_FUEL_BUTTON % int(ceil(_fuel(station))),
		station == null or int(available_inventory(st).get("wood", 0)) == 0, false, {"action": "fuel"}))
	for r in list:
		var reason := recipe_block(st, r, kind)
		out.append({"type": "r", "key": r.id, "name": r.name, "small": TXT_SEE if reason != "" else TXT_MAKE,
			"indicator": "\u25cb" if reason != "" else "\u25cf", "available": "false" if reason != "" else "true",
			"nav": true, "disabled": false, "action": "recipe"})
	return out


## game.js:257 showRecipeDetail
static func recipe_detail(w: Dictionary, r: Dictionary, kind: String) -> Array:
	var st: Dictionary = w.state
	var inv := available_inventory(st)
	var cost := cost_for(st, r)
	var reason := recipe_block(st, r, kind)
	var out := [{"type": "h3", "text": r.name}, {"type": "p", "cls": "recipe-description", "text": TXT_DESCRIPTION}]
	for k in cost:
		var bag: int = int(st.inventory.get(k, 0))
		var have: int = int(inv.get(k, 0))
		out.append({"type": "m", "span": "%s%s: %d \u00b7 %s: %d" % [NAMES[k], TXT_IN_BAG, bag, TXT_IN_CHEST, have - bag],
			"b": "%d / %d" % [have, int(cost[k])], "cls": "enough" if have >= int(cost[k]) else "missing"})
	out.append({"type": "p", "cls": "recipe-state", "text": reason if reason != "" else TXT_READY})
	out.append({"type": "p", "cls": "recipe-capacity", "text": "%s: %d" % [TXT_IN_BAG, int(st.inventory.get(r.id, 0))]})
	return out


## game.js:161 cacheMenu: focusable buttons are the nav rows and every
## enabled button.
static func _cache(content: Array) -> Array:
	var out := []
	for it in content:
		if (it.type == "b" or it.type == "r") and (it.get("nav", false) or not it.get("disabled", false)):
			out.append(it)
	return out


static func _key_of(it: Dictionary):
	return it.get("key", null)


static func _name_of(it: Dictionary) -> String:
	return str(it.key) if it.get("key", null) != null else str(it.get("id", ""))


## game.js:283-339 openModal for the garden, fire and furnace.
static func open_menu(w: Dictionary, kind: String) -> void:
	if w.death != null:
		return
	if w.menu_kind != null:
		w.selections[w.menu_kind] = _key_of(w.cache[w.index]) if int(w.index) < w.cache.size() else null
	var previous = w.selections.get(kind, null)
	w.paused = true
	w.keys = {}
	w.menu_kind = kind
	w.menu_direction = null
	w.menu_repeat_at = 0.0
	w.content = garden_content(w) if kind == "garden" else station_content(w, kind)
	w.detail = null
	if kind != "garden":
		for it in w.content:
			if it.type == "r":
				w.detail = it.key
				break
	w.modal_open = true
	w.cache = _cache(w.content)
	var keep := -1
	var first_ready := -1
	for i in w.cache.size():
		# game.js:338 keeps the old focus only for a key that is set.
		if keep < 0 and previous != null and previous != "" and _key_of(w.cache[i]) == previous:
			keep = i
		if first_ready < 0 and w.cache[i].get("available", "") == "true":
			first_ready = i
	focus_menu(w, keep if keep >= 0 else first_ready if first_ready >= 0 else 0)


## game.js:164 focusMenu; game.js:190 updateMenuDetail shows the focused
## recipe in the detail panel.
static func focus_menu(w: Dictionary, index: int) -> void:
	if w.cache.is_empty():
		w.active = "close"
		return
	w.index = clampi(index, 0, w.cache.size() - 1)
	var it: Dictionary = w.cache[w.index]
	w.active = _name_of(it)
	if it.type == "r":
		w.detail = it.key


## game.js:132 closeModal
static func close_menu(w: Dictionary) -> void:
	if w.menu_kind != null:
		w.selections[w.menu_kind] = _key_of(w.cache[w.index]) if int(w.index) < w.cache.size() else null
	w.modal_open = false
	w.paused = false
	w.menu_kind = null
	w.cache = []
	w.menu_direction = null


## game.js:173 moveMenu. Every button sits in one column, so up and down step
## through the focusable buttons and left and right find nothing.
static func move_menu(w: Dictionary, dx: int, dy: int) -> void:
	if w.cache.is_empty() or dy == 0:
		return
	var to: int = int(w.index) + (1 if dy > 0 else -1)
	if to >= 0 and to < w.cache.size():
		focus_menu(w, to)


## game.js:189 activateMenu: with nothing focusable the close button has the
## focus, so A or Enter closes the menu.
static func activate_menu(w: Dictionary) -> void:
	if w.cache.is_empty():
		if w.active == "close":
			close_menu(w)
		return
	var it: Dictionary = w.cache[w.index]
	if it.get("disabled", false):
		return
	match it.action:
		"plant":
			plant_crop(w.state, w.garden_open, it.key)
			save(w)
			open_menu(w, "garden")
		"harvest":
			if harvest_crop(w.state, w.garden_open):
				save(w)
				open_menu(w, "garden")
			else:
				_notify(w, MSG_BAG_FULL)
		"fuel":
			add_fuel(w, w.menu_kind)
		"recipe":
			activate_recipe(w, recipe(it.key), w.menu_kind)


## game.js:229 changeRecipeFilter
static func change_filter(w: Dictionary, d: int) -> void:
	var kind = w.menu_kind
	if kind != "fire" and kind != "furnace":
		return
	var i := FILTERS.find(w.filters[kind])
	w.filters[kind] = FILTERS[(i + d + FILTERS.size()) % FILTERS.size()]
	w.selections.erase(kind)
	w.menu_kind = null
	open_menu(w, kind)


# ---------- input ----------

static func _down(pad: Dictionary, i: int) -> bool:
	return i in pad.get("buttons", [])


## game.js:542-576 readPad. Returns the walk vector.
static func read_pad(w: Dictionary, pad, now_ms: float) -> Dictionary:
	if pad == null:
		w.pad_previous = {}
		return {"x": 0.0, "y": 0.0}
	var axes: Array = pad.get("axes", [0, 0, 0, 0])
	var lx := float(axes[0])
	var ly := float(axes[1])
	var prev: Dictionary = w.pad_previous
	var pressed := func(i: int) -> bool: return _down(pad, i) and not prev.get(i, false)
	if w.paused:
		if pressed.call(1) or pressed.call(9):
			close_menu(w)
		else:
			var dir = null
			if _down(pad, 12):
				dir = Vector2i(0, -1)
			elif _down(pad, 13):
				dir = Vector2i(0, 1)
			elif _down(pad, 14):
				dir = Vector2i(-1, 0)
			elif _down(pad, 15):
				dir = Vector2i(1, 0)
			elif maxf(absf(lx), absf(ly)) > MENU_STICK:
				dir = Vector2i(0, int(signf(ly))) if absf(ly) >= absf(lx) else Vector2i(int(signf(lx)), 0)
			var key = null if dir == null else "%d,%d" % [dir.x, dir.y]
			if key != null and key != w.menu_direction:
				move_menu(w, dir.x, dir.y)
				w.menu_repeat_at = now_ms + MENU_REPEAT_FIRST
			elif key != null and now_ms >= float(w.menu_repeat_at):
				move_menu(w, dir.x, dir.y)
				w.menu_repeat_at = now_ms + MENU_REPEAT_NEXT
			w.menu_direction = key
			if key == null:
				w.menu_repeat_at = 0.0
			if pressed.call(0):
				w.input_mode = "pad"
				activate_menu(w)
			if w.menu_kind == "fire" or w.menu_kind == "furnace":
				if pressed.call(6):
					change_filter(w, -1)
				if pressed.call(7):
					change_filter(w, 1)
			if pressed.call(4) or pressed.call(5):
				_log(w, "changeTab")
	elif w.started and w.death == null:
		if pressed.call(0):
			interact(w)
		if pressed.call(1):
			_log(w, "alien")
		for i in [2, 3, 4, 5, 6, 7, 8, 9]:
			if pressed.call(i):
				_log(w, "unmodeled:pad %d" % i)
	var now := {}
	for i in 17:
		now[i] = _down(pad, i)
	w.pad_previous = now
	if absf(lx) > PAD_DEADZONE or absf(ly) > PAD_DEADZONE:
		w.input_mode = "pad"
	return {"x": lx if absf(lx) > PAD_DEADZONE else 0.0, "y": ly if absf(ly) > PAD_DEADZONE else 0.0}


## game.js:525-532 the keydown handler, cut to this slice.
static func key_down(w: Dictionary, code: String, repeat := false) -> void:
	if repeat:
		return
	w.keys[code] = true
	if w.paused:
		if (w.menu_kind == "fire" or w.menu_kind == "furnace") and code in ["PageUp", "PageDown"]:
			change_filter(w, -1 if code == "PageUp" else 1)
			return
		if code in ["BracketLeft", "BracketRight", "Tab"]:
			_log(w, "changeTab")
			return
		if code == "Escape":
			close_menu(w)
		elif code in ["ArrowDown", "KeyS"]:
			move_menu(w, 0, 1)
		elif code in ["ArrowUp", "KeyW"]:
			move_menu(w, 0, -1)
		elif code in ["ArrowLeft", "KeyA"]:
			move_menu(w, -1, 0)
		elif code in ["ArrowRight", "KeyD"]:
			move_menu(w, 1, 0)
		elif code == "Enter" or code == "Space":
			activate_menu(w)
		return
	if code == "Escape":
		_log(w, "unmodeled:pause menu")
		return
	if not w.started or w.death != null:
		return
	if code == "KeyE":
		interact(w)


## game.js:534
static func key_up(w: Dictionary, code: String) -> void:
	w.keys[code] = false


# ---------- what the screen shows ----------

## The open menu in the recorder's shape (browser_production.mjs view()).
static func view(w: Dictionary):
	if not w.modal_open:
		return null
	var out := []
	for it in w.content:
		match it.type:
			"p":
				out.append(["p", it.cls, it.text])
			"progress":
				out.append(["progress", it.value])
			"b":
				out.append(["b", _name_of(it), it.text, 1 if it.disabled else 0])
			"r":
				out.append(["r", it.key, it.name, it.small, it.indicator, it.available])
	if w.detail != null and w.menu_kind != "garden":
		for d in recipe_detail(w, recipe(w.detail), w.menu_kind):
			match d.type:
				"h3":
					out.append(["h3", d.text])
				"p":
					out.append(["p", d.cls, d.text])
				"m":
					out.append(["m", d.span, d.b, d.cls])
	return out


static func menu_info(w: Dictionary) -> Dictionary:
	var names := []
	for it in w.cache:
		names.append(_name_of(it))
	var open: bool = w.modal_open
	var kind = w.menu_kind
	var texts: Array = MENU_TEXT.get(kind, [null, null]) if open else [null, null]
	return {"open": open, "kind": kind, "cache": names, "index": w.index if open and not w.cache.is_empty() else null,
		"active": w.active if open else null, "eyebrow": texts[0], "title": texts[1],
		"hint": (HINT_WORKBENCH if kind == "fire" or kind == "furnace" else HINT_OTHER) if open else null,
		"filter": w.filters[kind] if kind == "fire" or kind == "furnace" else null, "selections": w.selections.duplicate()}
